"""Connection-preference routing, safe fallback, state merge, identity.

Pure helpers (no Home Assistant imports) so the routing rules can be
unit-tested offline and reused by every transport lane.

Product rules implemented here (see docs/ROUTING.md):

* Two primary connection modes plus an advanced override:
  ``automatic`` (default; prefer a healthy local route, configured
  cloud may act as backup with no second fallback toggle),
  ``local_only`` (bounded read-only cloud discovery at startup/reload
  only, then no cloud control, polling or downloads), and
  ``cloud_only`` (advanced compatibility override; cloud control is
  used explicitly).
* Routes are chosen per operation/capability, not per SKU: a candidate
  route only counts when it is available, supports the operation, and
  is not in failure backoff.
* Hysteresis: a working route is kept for a minimum dwell time instead
  of flapping to a marginally preferred route, and a failing route
  backs off exponentially before it is retried.
* Fallback safety: command outcomes are classified as
  definitely-not-sent / rejected / sent-unconfirmed /
  confirmed-applied / uncertain.  Sent-unconfirmed means a transport
  accepted the command but no device acknowledgement/readback proved
  it was applied; it is never recorded as confirmed.  An uncertain
  non-idempotent command (appliance start, heating, timer, toggle,
  relative adjustment) must never be blindly resent through another
  transport; idempotent absolute commands may be retried.
* State provenance: a stale observation (e.g. an old cloud poll) never
  overwrites a newer confirmed state.
* Identity: devices are only treated as the same physical device when
  identifiers are genuinely linked (same source + same id, a matching
  verified id, or an explicit user/verified mapping).  A BLE MAC, a LAN
  device id and a cloud id are *not* assumed interchangeable merely
  because the strings look alike, and model/name matches never merge.

Migration: config entries created before the preference existed have no
``connection_preference`` option; :func:`parse_preference` defaults a
missing or unrecognised value to ``automatic``, which preserves the
previous behaviour (local wins, cloud only where it already was) and
changes no entity or device unique IDs.
"""

from __future__ import annotations

import asyncio
import re
import time
from collections.abc import Awaitable, Callable, Iterable, Mapping
from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import Any

__all__ = [
    "DEVICE_PREFERENCES_OPTION",
    "VERIFIED_LINKS_OPTION",
    "CommandKind",
    "CommandOutcome",
    "ConnectionPreference",
    "DeviceIdentity",
    "IdentityDecision",
    "MergeResult",
    "Operation",
    "PreSendError",
    "RetryDecision",
    "Route",
    "RouteCandidate",
    "RouteDecision",
    "RouteCommandError",
    "RouteSelector",
    "RoutedCommand",
    "routed_commands_match",
    "StateObservation",
    "TransportAdapter",
    "UnifiedDeviceRouter",
    "ExecutionResult",
    "classify_exception",
    "classify_outcome",
    "cloud_identity",
    "identity_key",
    "local_identity",
    "migrate_routing_options",
    "normalize_identifier",
    "parse_device_preferences",
    "parse_verified_links",
    "resolve_device_preference",
    "cloud_control_permitted",
    "cloud_traffic_permitted",
    "resolve_cloud_backup_enabled",
    "automatic_backup_migration_restricted",
    "may_retry_via_other_transport",
    "merge_state",
    "merge_state_dict",
    "parse_preference",
    "same_device",
    "select_route",
]


class ConnectionPreference(StrEnum):
    """User-facing connection preference (stored in entry options)."""

    AUTOMATIC = "automatic"
    LOCAL_ONLY = "local_only"
    CLOUD_ONLY = "cloud_only"


def parse_preference(value: Any) -> ConnectionPreference:
    """Parse a stored preference; missing/invalid means ``automatic``.

    This is the migration path for entries created before the option
    existed: they keep working exactly as before, with no ID changes.
    """
    if isinstance(value, ConnectionPreference):
        return value
    try:
        return ConnectionPreference(str(value).strip().lower())
    except (ValueError, AttributeError):
        return ConnectionPreference.AUTOMATIC


def cloud_control_permitted(
    preference: ConnectionPreference | str | None,
    *,
    cloud_configured: bool,
    cloud_backup_enabled: bool = False,
) -> bool:
    """Whether a cloud *device-control* command may be sent at all.

    ``local_only`` never permits it.  ``cloud_only`` permits it when
    cloud is configured (the user asked for cloud explicitly).
    ``automatic`` permits cloud backup when cloud is configured and
    backup is resolved on by :func:`resolve_cloud_backup_enabled`
    (new entries: selecting Automatic is the authorization; legacy
    entries keep their old fallback toggle until the user confirms
    the new semantics in options).
    """
    pref = parse_preference(preference)
    if pref is ConnectionPreference.LOCAL_ONLY or not cloud_configured:
        return False
    if pref is ConnectionPreference.CLOUD_ONLY:
        return True
    return bool(cloud_backup_enabled)


def resolve_cloud_backup_enabled(options: Mapping[str, Any] | None) -> bool:
    """Whether Automatic may use configured cloud as backup.

    New-semantics entries carry ``automatic_cloud_backup`` (written by
    new cloud setup or an explicit cloud-options save): its value
    decides, and no second fallback toggle exists.  Legacy entries
    without the marker keep their old ``cloud_fallback`` value
    exactly, so an old Automatic + fallback-off installation is
    never silently broadened by an upgrade.
    """
    opts = options or {}
    if "automatic_cloud_backup" in opts:
        return bool(opts.get("automatic_cloud_backup"))
    return bool(opts.get("cloud_fallback", False))


def automatic_backup_migration_restricted(
    options: Mapping[str, Any] | None,
) -> bool:
    """True for a legacy entry whose Automatic backup stays off.

    Such an entry predates the two-mode policy and had cloud fallback
    off (or unset); backup stays off until the user explicitly saves
    the cloud options form, which writes the new-semantics marker.
    """
    opts = options or {}
    return "automatic_cloud_backup" not in opts and not bool(
        opts.get("cloud_fallback", False)
    )


def cloud_traffic_permitted(
    preference: ConnectionPreference | str | None,
    kind: str,
    *,
    startup_discovery_open: bool = False,
) -> bool:
    """Whether one class of cloud traffic may leave the machine.

    ``kind`` is ``discovery`` (read-only account inventory),
    ``state`` (device-state polling), ``control``, ``scenes`` or
    ``download``.  Under ``local_only`` the only permitted cloud
    traffic is read-only discovery while the bounded startup/reload
    discovery phase is open; after it closes every kind is refused,
    including explicit scene-library refreshes.  Automatic and the
    Cloud-only override permit traffic here; Automatic *control*
    additionally requires resolved cloud backup
    (:func:`cloud_control_permitted`).
    """
    pref = parse_preference(preference)
    if pref is not ConnectionPreference.LOCAL_ONLY:
        return True
    return kind == "discovery" and startup_discovery_open


class Route(StrEnum):
    LAN = "lan"
    BLUETOOTH = "bluetooth"
    CLOUD = "cloud"
    NONE = "none"

    @property
    def is_local(self) -> bool:
        return self in (Route.LAN, Route.BLUETOOTH)

    @property
    def label(self) -> str:
        return {
            Route.LAN: "LAN",
            Route.BLUETOOTH: "Bluetooth",
            Route.CLOUD: "Cloud",
            Route.NONE: "None",
        }[self]


# Preferred order among healthy local routes.  Callers may still mark a
# route unsupported/unavailable per operation; order only breaks ties.
_LOCAL_PRIORITY = (Route.LAN, Route.BLUETOOTH)


class CommandKind(StrEnum):
    """Semantic class of a command, deciding idempotency."""

    READ = "read"
    ABSOLUTE = "absolute"  # set power on, set brightness to 50, ...
    TOGGLE = "toggle"
    RELATIVE = "relative"  # brightness +10, temperature up one step
    APPLIANCE_START = "appliance_start"
    HEATING = "heating"
    TIMER = "timer"


_NON_IDEMPOTENT_KINDS = frozenset(
    {
        CommandKind.TOGGLE,
        CommandKind.RELATIVE,
        CommandKind.APPLIANCE_START,
        CommandKind.HEATING,
        CommandKind.TIMER,
    }
)


@dataclass(frozen=True)
class Operation:
    """One user operation routed per capability, not per SKU."""

    name: str
    kind: CommandKind = CommandKind.ABSOLUTE
    idempotent: bool | None = None

    @property
    def is_idempotent(self) -> bool:
        # A non-idempotent kind can never be declared idempotent: that
        # declaration is exactly how an uncertain heater/timer start
        # would get blindly resent through a second transport.
        if self.kind in _NON_IDEMPOTENT_KINDS:
            return False
        if self.idempotent is not None:
            return self.idempotent
        return self.kind in (CommandKind.READ, CommandKind.ABSOLUTE)


@dataclass(frozen=True)
class RouteCandidate:
    """Health/capability snapshot for one route for one operation."""

    route: Route
    available: bool = True
    supports_operation: bool = True
    backoff_until: float = 0.0

    def eligible(self, now: float) -> bool:
        return self.available and self.supports_operation and now >= self.backoff_until

    def ineligibility(self, now: float) -> str:
        if not self.supports_operation:
            return f"{self.route.label} does not support this operation"
        if not self.available:
            return f"{self.route.label} unavailable"
        if now < self.backoff_until:
            return f"{self.route.label} in failure backoff"
        return ""


@dataclass(frozen=True)
class RouteDecision:
    route: Route
    reason: str
    preference: ConnectionPreference
    operation: str
    is_fallback: bool = False

    @property
    def usable(self) -> bool:
        return self.route is not Route.NONE

    def as_diagnostics(self) -> dict[str, Any]:
        """Diagnostics-safe summary (no ids, no secrets)."""
        return {
            "connection_preference": self.preference.value,
            "active_route": self.route.value,
            "route_label": self.route.label,
            "is_cloud_fallback": self.is_fallback,
            "fallback_reason": self.reason if self.is_fallback else None,
            "route_reason": self.reason,
            "operation": self.operation,
        }


@dataclass
class _RouteHealth:
    consecutive_failures: int = 0
    backoff_until: float = 0.0
    last_success_at: float | None = None
    # Transport accepted a command, but the device never confirmed
    # it.  Kept separate from last_success_at on purpose (R3).
    last_sent_at: float | None = None


@dataclass
class RouteSelector:
    """Stateful per-device route selection with hysteresis/backoff.

    One selector per device (or per device+operation group).  Call
    :meth:`record_success` / :meth:`record_failure` with the outcome of
    each command so backoff and dwell reflect reality.
    """

    min_dwell_seconds: float = 30.0
    base_backoff_seconds: float = 5.0
    max_backoff_seconds: float = 300.0
    _health: dict[Route, _RouteHealth] = field(default_factory=dict)
    _current_route: Route | None = None
    _current_since: float = 0.0
    last_decision: RouteDecision | None = None

    # -- health bookkeeping -------------------------------------------------
    def record_success(self, route: Route, *, now: float) -> None:
        health = self._health.setdefault(route, _RouteHealth())
        health.consecutive_failures = 0
        health.backoff_until = 0.0
        health.last_success_at = now

    def record_sent(self, route: Route, *, now: float) -> None:
        """Record a sent-but-unconfirmed command (R3).

        The transport accepted the write, so the route is not put in
        failure backoff; but nothing proved the device applied it, so
        this is not a success: ``last_success_at`` and the failure
        count are left untouched.  A later delayed-verification
        failure still lands via :meth:`record_failure`.
        """
        health = self._health.setdefault(route, _RouteHealth())
        health.backoff_until = 0.0
        health.last_sent_at = now

    def record_failure(self, route: Route, *, now: float) -> float:
        """Register a failure; returns the backoff-until timestamp."""
        health = self._health.setdefault(route, _RouteHealth())
        health.consecutive_failures += 1
        wait = min(
            self.max_backoff_seconds,
            self.base_backoff_seconds * (2 ** (health.consecutive_failures - 1)),
        )
        health.backoff_until = now + wait
        if self._current_route is route:
            # A failed current route loses its dwell protection at once;
            # hysteresis must never pin commands to a broken route.
            self._current_route = None
        return health.backoff_until

    def backoff_until(self, route: Route) -> float:
        health = self._health.get(route)
        return health.backoff_until if health else 0.0

    # -- selection ----------------------------------------------------------
    def decide(
        self,
        preference: ConnectionPreference | str | None,
        operation: Operation,
        candidates: Iterable[RouteCandidate],
        *,
        cloud_configured: bool = False,
        cloud_backup_enabled: bool = False,
        now: float = 0.0,
    ) -> RouteDecision:
        pref = parse_preference(preference)
        # Several capability-qualified adapters may share one route
        # (LAN light + Bluetooth sub-light/number/select, R5): the
        # route is eligible when *any* same-route candidate supports
        # the operation and is available, regardless of candidate
        # order.  Collapsing by overwriting would let a correctly
        # non-supporting adapter (e.g. the generic BLE light) hide a
        # supporting one (the sub-light caller) on the same route.
        grouped: dict[Route, list[RouteCandidate]] = {}
        for candidate in candidates:
            grouped.setdefault(candidate.route, []).append(candidate)
        by_route: dict[Route, RouteCandidate] = {}
        for route, group in grouped.items():
            supporting = [c for c in group if c.supports_operation]
            available_supporting = [c for c in supporting if c.available]
            selector_backoff = self.backoff_until(route)
            if available_supporting:
                # Earliest usable candidate wins; selector-owned
                # backoff overrides a stale caller snapshot for
                # every candidate on the route.
                backoff = min(
                    max(c.backoff_until, selector_backoff)
                    for c in available_supporting
                )
            else:
                backoff = selector_backoff
            by_route[route] = RouteCandidate(
                route=route,
                available=bool(available_supporting),
                supports_operation=bool(supporting),
                backoff_until=backoff,
            )

        def eligible(route: Route) -> RouteCandidate | None:
            candidate = by_route.get(route)
            return candidate if candidate is not None and candidate.eligible(now) else None

        local_eligible = [r for r in _LOCAL_PRIORITY if eligible(r) is not None]
        cloud_candidate = by_route.get(Route.CLOUD)
        cloud_eligible = eligible(Route.CLOUD) is not None
        cloud_allowed = cloud_control_permitted(
            pref,
            cloud_configured=cloud_configured,
            cloud_backup_enabled=cloud_backup_enabled,
        )

        decision: RouteDecision
        if pref is ConnectionPreference.CLOUD_ONLY:
            if cloud_eligible and cloud_allowed:
                decision = RouteDecision(
                    Route.CLOUD,
                    "Cloud only: cloud control selected explicitly",
                    pref,
                    operation.name,
                )
            elif not cloud_configured:
                decision = RouteDecision(
                    Route.NONE,
                    "Cloud only, but cloud is not configured",
                    pref,
                    operation.name,
                )
            else:
                why = cloud_candidate.ineligibility(now) if cloud_candidate else "Cloud unavailable"
                decision = RouteDecision(
                    Route.NONE, f"Cloud only: {why}", pref, operation.name
                )
        elif local_eligible:
            best = local_eligible[0]
            current = self._current_route
            if (
                current is not None
                and current.is_local
                and current in local_eligible
                and current is not best
                and now - self._current_since < self.min_dwell_seconds
            ):
                # Hysteresis: keep the working local route briefly
                # rather than flapping the moment a preferred route
                # reappears; after the dwell, preference wins.
                decision = RouteDecision(
                    current,
                    f"{current.label} (kept: route hysteresis)",
                    pref,
                    operation.name,
                )
            else:
                decision = RouteDecision(best, best.label, pref, operation.name)
        elif pref is ConnectionPreference.LOCAL_ONLY:
            reasons = "; ".join(
                by_route[r].ineligibility(now) for r in _LOCAL_PRIORITY if r in by_route
            )
            decision = RouteDecision(
                Route.NONE,
                "Local only: cloud device control is prohibited"
                + (f" ({reasons})" if reasons else " (no local route)"),
                pref,
                operation.name,
            )
        elif cloud_eligible and cloud_allowed:
            local_reasons = [
                by_route[r].ineligibility(now) for r in _LOCAL_PRIORITY if r in by_route
            ]
            if local_reasons and all(
                "does not support" in reason for reason in local_reasons
            ):
                reason = "Cloud: no local path supports this operation"
            elif local_reasons:
                reason = "Cloud backup: " + "; ".join(local_reasons)
            else:
                reason = "Cloud backup: no local route"
            decision = RouteDecision(
                Route.CLOUD, reason, pref, operation.name, is_fallback=True
            )
        elif cloud_configured and not cloud_backup_enabled:
            decision = RouteDecision(
                Route.NONE,
                "No local route available and cloud backup is not enabled",
                pref,
                operation.name,
            )
        elif not cloud_configured:
            decision = RouteDecision(
                Route.NONE,
                "No local route available and cloud is not configured",
                pref,
                operation.name,
            )
        else:
            why = cloud_candidate.ineligibility(now) if cloud_candidate else "Cloud unavailable"
            decision = RouteDecision(
                Route.NONE,
                f"No local route available; cloud backup unusable ({why})",
                pref,
                operation.name,
            )

        if decision.usable and decision.route is not self._current_route:
            self._current_route = decision.route
            self._current_since = now
        self.last_decision = decision
        return decision


def select_route(
    preference: ConnectionPreference | str | None,
    operation: Operation,
    candidates: Iterable[RouteCandidate],
    *,
    cloud_configured: bool = False,
    cloud_backup_enabled: bool = False,
    now: float = 0.0,
) -> RouteDecision:
    """Stateless one-shot selection (no hysteresis memory).

    Prefer a long-lived :class:`RouteSelector` per device in runtime
    code so backoff/dwell actually accumulate.
    """
    return RouteSelector(min_dwell_seconds=0.0).decide(
        preference,
        operation,
        candidates,
        cloud_configured=cloud_configured,
        cloud_backup_enabled=cloud_backup_enabled,
        now=now,
    )


# ---------------------------------------------------------------------------
# Command outcomes and safe fallback
# ---------------------------------------------------------------------------


class CommandOutcome(StrEnum):
    """Honest outcome of one command attempt (R3).

    ``SENT_UNCONFIRMED`` is the outcome for the common case where a
    transport accepted/sent the command (BLE write accepted, LAN
    datagram sent, cloud HTTP success) but no device acknowledgement
    or matching readback proved the device applied it.  Only an
    explicit ack/readback may return ``CONFIRMED_APPLIED``.
    """

    DEFINITELY_NOT_SENT = "definitely_not_sent"
    REJECTED = "rejected"
    SENT_UNCONFIRMED = "sent_unconfirmed"
    CONFIRMED_APPLIED = "confirmed_applied"
    UNCERTAIN = "uncertain"


def classify_outcome(
    *,
    dispatched: bool,
    acknowledged: bool = False,
    rejected: bool = False,
    timed_out: bool = False,
) -> CommandOutcome:
    """Classify a command attempt from transport evidence.

    A timeout after dispatch is *uncertain*, never "failed": the device
    may have applied the command and only the reply was lost.
    """
    if rejected:
        return CommandOutcome.REJECTED
    if acknowledged:
        return CommandOutcome.CONFIRMED_APPLIED
    if not dispatched:
        return CommandOutcome.DEFINITELY_NOT_SENT
    if timed_out:
        # We waited for a reply and none came: the command may or
        # may not have landed.
        return CommandOutcome.UNCERTAIN
    # Dispatched and the transport accepted it, but the protocol
    # gave no acknowledgement/readback to confirm application.
    return CommandOutcome.SENT_UNCONFIRMED


@dataclass(frozen=True)
class RetryDecision:
    allowed: bool
    reason: str
    requires_readback: bool = False


def may_retry_via_other_transport(
    operation: Operation, outcome: CommandOutcome
) -> RetryDecision:
    """Whether resending through another transport is safe.

    Uncertain non-idempotent commands (appliance start, heating, timer,
    toggle, relative) are never blindly resent: reconcile by state
    readback first.  Idempotent absolute commands may be retried.
    """
    if outcome is CommandOutcome.CONFIRMED_APPLIED:
        return RetryDecision(False, "Already confirmed applied; do not resend")
    if outcome is CommandOutcome.SENT_UNCONFIRMED:
        # The router treats this as terminal (no automatic backup
        # send for a command a transport already accepted).  This
        # answers only whether a resend *would* be safe if a caller
        # later decides one is needed: absolute values yes, unsafe
        # kinds never (the first send may have applied).
        if operation.is_idempotent:
            return RetryDecision(
                True,
                "Sent but unconfirmed; the command is idempotent "
                "(absolute value), so a resend would be safe",
            )
        return RetryDecision(
            False,
            f"Sent but unconfirmed {operation.kind.value} command may "
            "have applied; do not resend via another transport — "
            "reconcile by state readback",
            requires_readback=True,
        )
    if outcome is CommandOutcome.DEFINITELY_NOT_SENT:
        return RetryDecision(True, "Command was definitely not sent")
    if outcome is CommandOutcome.REJECTED:
        return RetryDecision(
            True, "Command was rejected and not applied; another route may be tried"
        )
    # Uncertain.
    if operation.is_idempotent:
        return RetryDecision(
            True,
            "Uncertain outcome, but the command is idempotent (absolute value)",
        )
    return RetryDecision(
        False,
        f"Uncertain outcome for non-idempotent {operation.kind.value} command; "
        "do not blindly resend via another transport — reconcile by state readback",
        requires_readback=True,
    )


# ---------------------------------------------------------------------------
# State freshness / provenance merge
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class StateObservation:
    """A state value with provenance.

    ``observed_at`` is when the state was true/confirmed (monotonic or
    epoch seconds, consistently per caller), not merely when a poll
    response arrived; callers that only know receipt time should say so
    by leaving ``confirmed`` False.
    """

    value: Any
    observed_at: float
    source: Route
    confirmed: bool = False
    # True when this is a command expectation (what we asked the
    # device to become, explicitly unconfirmed), not an observation
    # of what the device reported.  Expectations are shown in the
    # state projection labelled as such (R2/R3).
    expectation: bool = False
    # Generation of the report stream that produced this observation
    # (S3): a coordinator increments it only when a genuine device
    # report is decoded, never when cached state is re-emitted, so an
    # unchanged value with a newer generation is fresh evidence and
    # the same generation re-presented is a cache re-emission.
    # ``None`` means the caller supplied no generation evidence.
    report_generation: int | None = None
    # Command causality (S3): for an expectation/confirmed command
    # result, the generation of that command; for a report, the
    # command generation that was current when the report was
    # captured/requested.  A report whose causal generation predates
    # an expectation's command generation is a delayed pre-command
    # reply and must not undo the expectation, however late it
    # arrives.  ``None`` means causality was not supplied.
    command_generation: int | None = None


@dataclass(frozen=True)
class MergeResult:
    observation: StateObservation
    accepted_incoming: bool
    reason: str


def merge_state(
    current: StateObservation | None,
    incoming: StateObservation,
    *,
    confirmed_protection_seconds: float = 0.0,
) -> MergeResult:
    """Merge one observation; stale data never overwrites fresher state.

    ``confirmed_protection_seconds`` guards the delayed-poll case: a
    cloud poll whose *value* predates a confirmed local result (or a
    command expectation, or a fresh local report) can still arrive
    (and be timestamped) after it.  Within the window an unconfirmed
    cloud observation never overwrites that state, however new its
    receipt timestamp looks; after the window a newer poll wins
    again, so genuine external changes are not masked forever.

    A command expectation is newer user intent, not a stale poll: it
    replaces older state (labelled unconfirmed) but never newer
    state.  A local report contradicting an expectation is device
    truth (delayed verification) and wins by timestamp.

    Command generations (S3) decide causality when wall-clock
    timestamps cannot: a report captured before a command (its
    causal generation predates the expectation's) is rejectable as a
    delayed pre-command reply even if it arrives afterwards, while a
    fresh report captured at/after the command reconciles the
    expectation -- matching it (clearing the expectation) or
    contradicting it (device truth) -- even at an equal timestamp.
    """
    if current is None:
        return MergeResult(incoming, True, "No prior state")
    if incoming.expectation:
        if (
            not current.expectation
            and incoming.command_generation is not None
            and current.command_generation is not None
            and current.command_generation >= incoming.command_generation
            and (
                current.command_generation == incoming.command_generation
                or current.confirmed
            )
        ):
            # A report received during this very command (readback
            # disagreement, ack) is verification evidence; the
            # expectation recorded when the command returns must
            # not overwrite it with the unconfirmed target.
            return MergeResult(
                current, False,
                "Report received during the command already "
                "reconciled this state",
            )
        if (
            incoming.command_generation is not None
            and current.command_generation is not None
            and incoming.command_generation < current.command_generation
            and (current.expectation or current.confirmed)
        ):
            return MergeResult(
                current, False,
                "Stale command expectation from an earlier command "
                "generation ignored",
            )
        if incoming.observed_at >= current.observed_at:
            return MergeResult(
                incoming, True,
                "Command expectation (unconfirmed) replaces older state",
            )
        return MergeResult(
            current, False, "Stale command expectation ignored"
        )
    if current.expectation and incoming.command_generation is not None \
            and current.command_generation is not None:
        if incoming.command_generation < current.command_generation:
            return MergeResult(
                current, False,
                "Delayed pre-command report ignored; it was captured "
                "before the command it would contradict",
            )
        if (incoming.source.is_local or incoming.confirmed) \
                and incoming.observed_at >= current.observed_at:
            # Fresh evidence captured at/after the command: device
            # truth reconciles the unconfirmed expectation in either
            # direction, without waiting for a settling delay and
            # regardless of which route sent the command (S3).  An
            # older receipt timestamp still loses: it may predate
            # the device applying the command.
            return MergeResult(
                incoming, True,
                "Fresh report at/after the command generation "
                "reconciles the expectation",
            )
    if (
        confirmed_protection_seconds > 0
        and incoming.source is Route.CLOUD
        and not incoming.confirmed
        and (
            current.confirmed
            or current.expectation
            or current.source.is_local
        )
        and incoming.observed_at < current.observed_at + confirmed_protection_seconds
        and incoming.value != current.value
    ):
        return MergeResult(
            current,
            False,
            f"Unconfirmed {incoming.source.label} state ignored inside "
            f"the {current.source.label} protection window",
        )
    if incoming.observed_at > current.observed_at:
        return MergeResult(incoming, True, "Incoming state is newer")
    if incoming.observed_at < current.observed_at:
        return MergeResult(
            current,
            False,
            f"Stale {incoming.source.label} state ignored; newer "
            f"{current.source.label} state kept",
        )
    # Same timestamp: confirmed beats unconfirmed, local confirmed beats
    # cloud; otherwise keep current so equal data cannot flap.  A fresh
    # local report (new report generation) still beats an unconfirmed
    # cloud observation at equal time: it is newer evidence, not a
    # cache re-emission (S3).
    if (
        incoming.report_generation is not None
        and incoming.source.is_local
        and current.source is Route.CLOUD
        and not current.confirmed
        and not current.expectation
    ):
        return MergeResult(
            incoming, True, "Fresh local report replaces cloud observation"
        )
    if incoming.confirmed and not current.confirmed:
        return MergeResult(incoming, True, "Confirmed state replaces unconfirmed")
    if (
        incoming.confirmed
        and current.confirmed
        and incoming.source.is_local
        and not current.source.is_local
    ):
        return MergeResult(incoming, True, "Confirmed local state wins at equal time")
    return MergeResult(current, False, "Equal-age state kept (no flap)")


def merge_state_dict(
    current: Mapping[str, StateObservation],
    incoming: Mapping[str, StateObservation],
) -> tuple[dict[str, StateObservation], dict[str, MergeResult]]:
    """Per-key merge; returns (merged, per-key results)."""
    merged = dict(current)
    results: dict[str, MergeResult] = {}
    for key, observation in incoming.items():
        result = merge_state(merged.get(key), observation)
        results[key] = result
        merged[key] = result.observation
    return merged, results


# ---------------------------------------------------------------------------
# Verified identity mapping
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DeviceIdentity:
    """Identifiers seen for a device on one source/transport.

    ``identifier`` is the source-local id (BLE MAC, LAN device id, or
    cloud device id).  ``verified_id`` is an identifier independently
    proven to denote the same physical device across sources (for
    example read from the device itself on two transports, or supplied
    by an explicit verified mapping) — not a look-alike string.
    """

    source: str
    identifier: str
    verified_id: str | None = None
    sku: str | None = None
    name: str | None = None


@dataclass(frozen=True)
class IdentityDecision:
    same_device: bool
    reason: str
    verified: bool = False


def _normalize_id(value: str | None) -> str:
    return re.sub(r"[^0-9A-Za-z]", "", value or "").upper()


def same_device(
    a: DeviceIdentity,
    b: DeviceIdentity,
    *,
    explicit_mappings: Iterable[Iterable[tuple[str, str]]] = (),
) -> IdentityDecision:
    """Decide whether two source identities are one physical device.

    Only genuinely linked identifiers merge.  In particular a BLE MAC
    that textually equals a cloud/LAN id is *not* proof, and matching
    SKU or name is never proof.
    """
    if not _normalize_id(a.identifier) or not _normalize_id(b.identifier):
        return IdentityDecision(False, "Missing identifier; identity not proven")
    if a.source == b.source:
        if _normalize_id(a.identifier) == _normalize_id(b.identifier):
            return IdentityDecision(True, "Same source and identifier", verified=True)
        return IdentityDecision(False, "Different identifiers on the same source")
    # Cross-source: verified id match.
    if a.verified_id and b.verified_id:
        if _normalize_id(a.verified_id) == _normalize_id(b.verified_id):
            return IdentityDecision(True, "Matching verified identifier", verified=True)
        return IdentityDecision(False, "Verified identifiers differ")
    # Cross-source: explicit mapping groups containing both identities.
    wanted = {
        (a.source, _normalize_id(a.identifier)),
        (b.source, _normalize_id(b.identifier)),
    }
    for group in explicit_mappings:
        members = {(source, _normalize_id(identifier)) for source, identifier in group}
        if wanted <= members:
            return IdentityDecision(True, "Explicit verified mapping", verified=True)
    if _normalize_id(a.identifier) == _normalize_id(b.identifier):
        return IdentityDecision(
            False,
            "Identifiers look alike across sources but are not proven "
            "interchangeable (BLE MAC vs LAN id vs cloud id)",
        )
    return IdentityDecision(
        False, "No verified link between identifiers; not merged"
    )


# ---------------------------------------------------------------------------
# Unified production routing: one verified device, one entity set
# ---------------------------------------------------------------------------
#
# The pieces below are the production executor used by the entity command
# paths (light / switch / appliance controls / cloud entities), not a
# parallel model of them.  Adapters are thin wrappers around the real
# transports; the router owns preference enforcement, route selection
# (RouteSelector hysteresis/backoff), outcome classification, safe
# fallback, and state provenance for one verified physical device.

#: Cloud-entry option: {normalized cloud device id: preference value}.
#: A device with no entry here inherits the cloud entry's
#: ``connection_preference`` (the pre-per-device setting), which is the
#: migration path for existing entries.
DEVICE_PREFERENCES_OPTION = "device_connection_preferences"

#: Cloud-entry option: {normalized cloud device id: local entry
#: unique_id}.  A user-confirmed link is an explicit verified mapping
#: for :func:`same_device`; it is how a Bluetooth device (whose BLE MAC
#: is *not* proven interchangeable with a cloud id) is merged.
VERIFIED_LINKS_OPTION = "verified_device_links"

#: How long a confirmed local result is protected from an unconfirmed
#: cloud poll that may carry a pre-command value (see merge_state).
CONFIRMED_STATE_PROTECTION_SECONDS = 120.0


def normalize_identifier(value: Any) -> str:
    """Normalize an identifier for keying (never proof of identity)."""
    return _normalize_id(str(value) if value is not None else "")


def parse_device_preferences(raw: Any) -> dict[str, ConnectionPreference]:
    """Parse the per-device preference map; junk entries are dropped."""
    if not isinstance(raw, Mapping):
        return {}
    parsed: dict[str, ConnectionPreference] = {}
    for key, value in raw.items():
        normalized = normalize_identifier(key)
        if not normalized:
            continue
        try:
            parsed[normalized] = ConnectionPreference(str(value).strip().lower())
        except ValueError:
            continue
    return parsed


def parse_verified_links(raw: Any) -> dict[str, str]:
    """Parse user-confirmed cloud->local links; junk entries dropped.

    One local entry is one physical device, so it may be linked to
    at most one cloud device (T7/H10).  A stored map that links the
    same local unique_id to several cloud devices (written before
    the options flow refused it, or hand-edited) keeps only the
    first association; the conflicting later ones are dropped here
    rather than routing several cloud devices' commands to one
    local device.  The options flow surfaces the conflict to the
    user instead of silently saving it.
    """
    if not isinstance(raw, Mapping):
        return {}
    links: dict[str, str] = {}
    claimed_locals: set[str] = set()
    for key, value in raw.items():
        normalized = normalize_identifier(key)
        if normalized and isinstance(value, str) and value.strip():
            local_key = normalize_identifier(value)
            if local_key in claimed_locals:
                continue
            claimed_locals.add(local_key)
            links[normalized] = value.strip()
    return links


def resolve_device_preference(
    *,
    device_key: str | None = None,
    device_preferences: Mapping[str, ConnectionPreference] | None = None,
    entry_preference: Any = None,
    local_preference: Any = None,
) -> ConnectionPreference:
    """Resolve one device's preference.

    Precedence: explicit per-device setting (cloud-entry device map,
    then the local entry's own setting) over the cloud entry's global
    preference over Automatic.  The global value is exactly what
    existing entries already store, so migration is: every device
    starts on the old per-entry preference until set individually.
    ``local_preference``/``entry_preference`` accept raw stored values;
    ``None`` means "not set" (distinct from an explicit Automatic).
    """
    if device_key and device_preferences:
        explicit = device_preferences.get(normalize_identifier(device_key))
        if explicit is not None:
            return explicit
    if local_preference is not None:
        return parse_preference(local_preference)
    return parse_preference(entry_preference)


def migrate_routing_options(options: Mapping[str, Any]) -> dict[str, Any]:
    """Return options with per-device routing maps present.

    Pure migration helper: existing entity/device unique IDs and the
    stored global preference are untouched; devices without an explicit
    per-device value keep inheriting the global preference.
    """
    migrated = dict(options)
    migrated[DEVICE_PREFERENCES_OPTION] = {
        key: value.value
        for key, value in parse_device_preferences(
            migrated.get(DEVICE_PREFERENCES_OPTION)
        ).items()
    }
    migrated[VERIFIED_LINKS_OPTION] = parse_verified_links(
        migrated.get(VERIFIED_LINKS_OPTION)
    )
    return migrated


def local_identity(
    unique_id: str | None, data: Mapping[str, Any] | None
) -> DeviceIdentity | None:
    """Identity of a local config entry, with honest verification.

    A LAN entry stores ``lan_device_id``: the Govee device id the
    device itself reported in its LAN scan response.  That is the same
    identifier namespace as the cloud account's device id, so it is a
    verified id.  A Bluetooth entry's unique id is a BLE MAC, which is
    *not* proven interchangeable with a cloud/LAN id, so it carries no
    verified id and can only merge via an explicit user-confirmed link.
    """
    data = data or {}
    lan_device_id = data.get("lan_device_id")
    # A LAN entry is a LAN entry even when it was added manually by
    # IP and has no reported device id yet (T2): it must never fall
    # through to a Bluetooth identity, or its registered preference
    # key (bluetooth:...) and its LAN write-guard key diverge and
    # Cloud only is bypassed.  Without a reported fingerprint the
    # identity is explicitly unverified -- keyed by the entry's own
    # unique_id, with no verified_id, so it cannot verified-merge
    # with a cloud device on look-alike strings; only an explicit
    # user-confirmed link (or a fingerprint captured at setup) can
    # merge it.
    is_lan_entry = (
        "lan_ip" in data
        or "lan_device_id" in data
        or "lan_sku" in data
        or (isinstance(unique_id, str) and unique_id.startswith("lan_"))
    )
    if is_lan_entry:
        sku = data.get("lan_sku") if isinstance(data.get("lan_sku"), str) else None
        if isinstance(lan_device_id, str) and normalize_identifier(lan_device_id):
            return DeviceIdentity(
                source="lan",
                identifier=lan_device_id,
                verified_id=lan_device_id,
                sku=sku,
            )
        if unique_id and normalize_identifier(unique_id):
            return DeviceIdentity(
                source="lan", identifier=str(unique_id), sku=sku
            )
        return None
    if unique_id and normalize_identifier(unique_id):
        if normalize_identifier(unique_id).startswith("GOVEECLOUD"):
            return None
        return DeviceIdentity(source="bluetooth", identifier=str(unique_id))
    return None


def cloud_identity(device_id: str, sku: str | None = None) -> DeviceIdentity:
    """Identity of a cloud account device (Govee device-id namespace)."""
    return DeviceIdentity(
        source="cloud", identifier=device_id, verified_id=device_id, sku=sku
    )


def identity_key(identity: DeviceIdentity) -> str:
    """Stable internal router key for a verified device.

    Keyed by the verified id when there is one (so the LAN and cloud
    sides of one device land on the same router), else by
    source+identifier.  Internal only; never logged or shown.
    """
    if identity.verified_id and normalize_identifier(identity.verified_id):
        return f"verified:{normalize_identifier(identity.verified_id)}"
    return f"{identity.source}:{normalize_identifier(identity.identifier)}"


class RouteCommandError(Exception):
    """A command attempt failed with a classified outcome."""

    def __init__(self, outcome: CommandOutcome, message: str) -> None:
        super().__init__(message)
        self.outcome = outcome


class PreSendError(Exception):
    """Typed pre-send marker (R7): nothing was sent, provably.

    Raise this (or a subclass) only at a genuine preflight site where
    the code can prove no frame/write/request for the command has
    left yet -- validation, capability gating, a policy refusal
    checked before dispatch.  Exception type or message text alone
    (``ValueError``, "unreachable", "not sent", ...) never proves a
    compound operation did not already send a frame, so classifiers
    treat everything without this marker (or an explicit
    ``RouteCommandError`` outcome) as uncertain.  Pure protocol
    modules that cannot import this file set ``pre_send = True`` on
    their preflight exception class instead; classifiers honour
    that attribute as the same explicit marker.
    """

    pre_send = True


def classify_exception(
    err: BaseException, *, dispatched: bool | None = None
) -> CommandOutcome:
    """Classify a transport exception conservatively (R7).

    Only explicit pre-send evidence is definitely-not-sent: a
    :class:`RouteCommandError` carrying that outcome, a
    :class:`PreSendError` raised at a proven preflight site, or a
    caller that tracked its own send boundary and passes
    ``dispatched=False``.  Exception type/text alone (ValueError,
    TypeError, KeyError, "unreachable", "not sent", an authentication
    error name) proves nothing about a compound operation that may
    already have sent a frame, so it is uncertain -- which is what
    stops an unsafe command being resent through another transport.
    """
    if isinstance(err, RouteCommandError):
        return err.outcome
    if isinstance(err, PreSendError) or getattr(type(err), "pre_send", False):
        return CommandOutcome.DEFINITELY_NOT_SENT
    if dispatched is False:
        return CommandOutcome.DEFINITELY_NOT_SENT
    return CommandOutcome.UNCERTAIN


@dataclass(frozen=True)
class RoutedCommand:
    """One semantic command both local and cloud adapters understand.

    ``operation`` carries the safety class; the payload fields are the
    absolute target state (power/brightness/colour/effect or a generic
    capability instance+value).  Adapters declare support per command,
    so an operation only one transport can perform routes there (when
    the preference permits) instead of failing on the other.
    """

    operation: Operation
    power: bool | None = None
    brightness_pct: int | None = None
    rgb: tuple[int, int, int] | None = None
    kelvin: int | None = None
    effect: str | None = None
    instance: str | None = None
    value: Any = None
    # Requested HA light semantics that are not target state (T4):
    # carried explicitly so an adapter that cannot honour them
    # rejects the command in its supports predicate instead of
    # silently dropping the transition/flash the user asked for.
    transition: float | None = None
    flash: str | None = None
    # Explicit instance -> target value map for this command.  The
    # name is historical: the router records these as *confirmed*
    # provenance only on CONFIRMED_APPLIED (explicit ack/readback),
    # and as explicitly unconfirmed expectations on
    # SENT_UNCONFIRMED / UNCERTAIN.  See expected_state().
    confirmed_state: Mapping[str, Any] = field(default_factory=dict)

    def expected_state(self) -> dict[str, Any]:
        """Instance -> target value this command asks for.

        Derived from the semantic fields, with ``confirmed_state``
        entries winning.  This is what the state projection shows
        (labelled by outcome) after a routed command.
        """
        state: dict[str, Any] = {}
        if self.power is not None:
            state["powerSwitch"] = 1 if self.power else 0
        if self.brightness_pct is not None:
            state["brightness"] = int(self.brightness_pct)
        if self.rgb is not None:
            red, green, blue = self.rgb
            state["colorRgb"] = (int(red) << 16) | (int(green) << 8) | int(blue)
        if self.kelvin is not None:
            state["colorTemperatureK"] = int(self.kelvin)
        if self.instance is not None:
            state[self.instance] = self.value
        state.update(self.confirmed_state)
        return state


def _exact_value_equal(a: Any, b: Any) -> bool:
    """Type-sensitive equality (``True`` is not ``1``, ``1.0`` is not ``1``)."""
    if type(a) is not type(b):
        # Tuples/lists of channels compare element-wise across the
        # two sequence spellings a caller may use.
        if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
            return len(a) == len(b) and all(
                _exact_value_equal(x, y) for x, y in zip(a, b, strict=True)
            )
        return False
    if isinstance(a, Mapping):
        return a.keys() == b.keys() and all(
            _exact_value_equal(a[key], b[key]) for key in a
        )
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(
            _exact_value_equal(x, y) for x, y in zip(a, b, strict=True)
        )
    return bool(a == b)


def _confirmed_dict(command: RoutedCommand) -> dict[str, Any] | None:
    try:
        return dict(command.confirmed_state or {})
    except (TypeError, ValueError):
        return None


def routed_commands_match(a: RoutedCommand, b: RoutedCommand) -> bool:
    """True when two routed commands are semantically identical.

    Caller-created adapters capture one concrete command and a
    closure that sends exactly that command; their supports
    predicate and executor guard use this to claim *only* the
    captured operation/instance/value/kind (and payload fields),
    never a neighbouring command the closure would not send.
    """
    return (
        getattr(a.operation, "name", None) == getattr(b.operation, "name", None)
        and getattr(a.operation, "kind", None)
        is getattr(b.operation, "kind", None)
        and _exact_value_equal(a.power, b.power)
        and _exact_value_equal(a.brightness_pct, b.brightness_pct)
        and _exact_value_equal(a.rgb, b.rgb)
        and _exact_value_equal(a.kelvin, b.kelvin)
        and _exact_value_equal(a.effect, b.effect)
        and _exact_value_equal(a.instance, b.instance)
        and _exact_value_equal(a.value, b.value)
        and _exact_value_equal(
            getattr(a, "transition", None), getattr(b, "transition", None)
        )
        and _exact_value_equal(
            getattr(a, "flash", None), getattr(b, "flash", None)
        )
        and _exact_value_equal(
            _confirmed_dict(a), _confirmed_dict(b)
        )
    )


@dataclass
class TransportAdapter:
    """One real transport's side of a routed command.

    ``execute`` returns CONFIRMED_APPLIED only when the device
    acknowledged or a matching readback proved application;
    SENT_UNCONFIRMED when the transport accepted the command
    (GATT write accepted, LAN datagram sent, cloud HTTP success)
    without such proof; and raises :class:`RouteCommandError` with
    the classified outcome otherwise.  Returning UNCERTAIN is also
    accepted and is treated exactly like raising it.

    ``source_id`` identifies the concrete adapter instance (entity /
    coordinator / entry) so dispatch can de-duplicate the caller's
    own adapter against the same adapter registered for the device
    (R5), while still offering genuinely different local paths.
    """

    route: Route
    execute: Callable[[RoutedCommand], Awaitable[CommandOutcome]]
    available: Callable[[], bool] | bool = True
    # No adapter claims support by default: a caller that does
    # not state its capability grammar supports nothing, so an
    # unqualified adapter can never swallow a command another
    # adapter really implements (S1 adapter contract).
    supports: Callable[[RoutedCommand], bool] | bool = False
    source_id: Any = None

    def is_available(self) -> bool:
        try:
            return bool(self.available() if callable(self.available) else self.available)
        except Exception:  # noqa: BLE001 - a broken probe means unavailable
            return False

    def supports_command(self, command: RoutedCommand) -> bool:
        try:
            return bool(
                self.supports(command) if callable(self.supports) else self.supports
            )
        except Exception:  # noqa: BLE001 - a broken probe means unsupported
            return False


@dataclass(frozen=True)
class ExecutionResult:
    decision: RouteDecision
    outcome: CommandOutcome
    attempts: tuple[tuple[Route, CommandOutcome], ...]
    fallback_reason: str | None = None


@dataclass
class UnifiedDeviceRouter:
    """Per-verified-device command router + state provenance store."""

    key: str
    preference: ConnectionPreference = ConnectionPreference.AUTOMATIC
    cloud_configured: bool = False
    cloud_backup_enabled: bool = False
    selector: RouteSelector = field(default_factory=RouteSelector)
    state: dict[str, StateObservation] = field(default_factory=dict)
    last_decision: RouteDecision | None = None
    last_outcome: CommandOutcome | None = None
    last_fallback_reason: str | None = None
    last_availability: dict[str, bool] = field(default_factory=dict)
    last_attempts: tuple[tuple[Route, CommandOutcome], ...] = ()
    merged: bool = False
    identity_reason: str | None = None
    # Called after an accepted state change (projection subscribers).
    # Set by the registry; the router itself stays HA-free.
    on_state_change: Callable[["UnifiedDeviceRouter"], None] | None = field(
        default=None, repr=False, compare=False
    )
    # Monotonic per-device command generation (S3): incremented for
    # every routed command attempt and every directly noted command
    # expectation, so reports can be ordered causally against the
    # command they would confirm or contradict.
    command_generation: int = 0
    # Last generation a cloud command actually used.  Routed
    # commands arrive with a fresh generation from async_execute;
    # a direct cloud execute reusing the previous command's
    # generation would make its expectations look like reports
    # from that earlier command and be merge-rejected (V1).
    cloud_command_generation_used: int = 0
    # Highest report generation seen per (route, instance, stream):
    # re-presenting the same generation is a cached coordinator
    # re-emission, not a fresh observation (S3).  The stream id
    # distinguishes coordinator instances (a reload starts a new
    # stream, so its restarted counter is not suppressed).
    _report_generations: dict[tuple[Route, str, Any], int] = field(
        default_factory=dict, repr=False, compare=False
    )
    # Instances cleared as unknown, with the command generation at
    # clear time: the expectation recorded when that same command
    # returns must not resurrect the target over the unknown
    # evidence.  A later command (higher generation) may set state
    # again normally.
    _unknown_markers: dict[str, tuple[int, Route]] = field(
        default_factory=dict, repr=False, compare=False
    )

    # -- state provenance ---------------------------------------------------
    def report_generation_seen(
        self,
        source: Route,
        instance: str,
        report_generation: int,
        report_stream: Any = None,
    ) -> bool:
        """True if this generation was already ingested (cache replay)."""
        seen = self._report_generations.get(
            (source, instance, report_stream)
        )
        return seen is not None and report_generation <= seen

    def _record_report_generation(
        self,
        source: Route,
        instance: str,
        report_generation: int | None,
        report_stream: Any,
    ) -> None:
        if report_generation is None:
            return
        key = (source, instance, report_stream)
        seen = self._report_generations.get(key)
        if seen is None or report_generation > seen:
            self._report_generations[key] = report_generation

    def note_state(
        self,
        instance: str,
        value: Any,
        *,
        observed_at: float,
        source: Route,
        confirmed: bool = False,
        expectation: bool = False,
        report_generation: int | None = None,
        report_stream: Any = None,
        command_generation: int | None = None,
    ) -> MergeResult:
        if expectation and command_generation is None:
            # A directly noted expectation (e.g. a cloud control that
            # bypassed async_execute) is still a new command for
            # causality ordering.
            self.command_generation += 1
            command_generation = self.command_generation
        elif command_generation is not None:
            self.command_generation = max(
                self.command_generation, command_generation
            )
        elif not expectation:
            # Causal horizon at ingest: this report was captured no
            # earlier than the latest command known right now, unless
            # the caller supplied an earlier capture generation.
            command_generation = self.command_generation
        current = self.state.get(instance)
        if expectation and command_generation is not None:
            marker = self._unknown_markers.get(instance)
            if (
                marker is not None
                and marker[1] is source
                and command_generation <= marker[0]
            ):
                return MergeResult(
                    current
                    if current is not None
                    else StateObservation(
                        value, observed_at, source,
                        confirmed=confirmed, expectation=expectation,
                        report_generation=report_generation,
                        command_generation=command_generation,
                    ),
                    False,
                    "Unknown-outcome evidence during the command "
                    "already cleared this state",
                )
        if report_generation is not None and self.report_generation_seen(
            source, instance, report_generation, report_stream
        ):
            return MergeResult(
                current
                if current is not None
                else StateObservation(
                    value, observed_at, source,
                    confirmed=confirmed, expectation=expectation,
                    report_generation=report_generation,
                    command_generation=command_generation,
                ),
                False,
                "Cached report re-emission ignored (report generation "
                "already ingested)",
            )
        self._record_report_generation(
            source, instance, report_generation, report_stream
        )
        result = merge_state(
            current,
            StateObservation(
                value, observed_at, source,
                confirmed=confirmed, expectation=expectation,
                report_generation=report_generation,
                command_generation=command_generation,
            ),
            confirmed_protection_seconds=CONFIRMED_STATE_PROTECTION_SECONDS,
        )
        if result.accepted_incoming or current is not None:
            self.state[instance] = result.observation
        if result.accepted_incoming and not expectation:
            self._unknown_markers.pop(instance, None)
        if result.accepted_incoming and self.on_state_change is not None:
            self.on_state_change(self)
        return result

    def clear_state(
        self,
        instance: str,
        *,
        observed_at: float,
        source: Route,
        report_generation: int | None = None,
        report_stream: Any = None,
        command_generation: int | None = None,
    ) -> bool:
        """Drop a projection entry on fresh evidence it is unknown.

        Used when a device operation ends genuinely uncertain (no
        ack/readback): showing the old target indefinitely would be
        a stuck expectation, so the honest state is unknown until
        the next report.  Pre-command or duplicate-generation
        evidence cannot clear a newer command's state.
        """
        if report_generation is not None and self.report_generation_seen(
            source, instance, report_generation, report_stream
        ):
            return False
        self._record_report_generation(
            source, instance, report_generation, report_stream
        )
        current = self.state.get(instance)
        if current is not None:
            if (
                command_generation is not None
                and current.command_generation is not None
                and command_generation < current.command_generation
            ):
                return False
            if observed_at < current.observed_at:
                return False
            del self.state[instance]
        self._unknown_markers[instance] = (
            self.command_generation
            if command_generation is None
            else max(command_generation, self.command_generation),
            source,
        )
        if current is not None and self.on_state_change is not None:
            self.on_state_change(self)
        return True

    def supersede_expectation(self, instance: str) -> bool:
        """Retire a pending expectation a newer command superseded.

        The value, timestamp and source are retained as history,
        but it is no longer a pending target: a later report
        changing that field is external-change evidence and must
        not be rejected by the protection window as if it were a
        stale poll contradicting a still-pending command (V1:
        scene expectation after a static command, and vice versa).
        It is not promoted to confirmed -- only the expectation
        flag is retired.
        """
        current = self.state.get(instance)
        if current is None or not current.expectation:
            return False
        self.state[instance] = replace(current, expectation=False)
        if self.on_state_change is not None:
            self.on_state_change(self)
        return True

    def state_value(self, instance: str) -> Any:
        observation = self.state.get(instance)
        return observation.value if observation is not None else None

    def note_verification_failure(self, route: Route, *, now: float) -> None:
        """Delayed verification contradicted a sent command (R3).

        A device report arriving after the settle window showed the
        command did not apply.  That is a real route failure (backoff
        applies) even though the original send was only ever recorded
        as sent-unconfirmed, never as confirmed success.
        """
        self.selector.record_failure(route, now=now)
        self.last_fallback_reason = (
            f"Delayed verification failed on {route.label}: the device "
            "reported a different state after the command was sent"
        )

    # -- execution ----------------------------------------------------------
    async def async_execute(
        self,
        command: RoutedCommand,
        adapters: Mapping[Route, TransportAdapter] | Iterable[TransportAdapter],
        *,
        now: float | None = None,
    ) -> ExecutionResult:
        """Execute via the selected route, with safe fallback only.

        ``adapters`` may be a route->adapter mapping (historical) or
        an iterable of adapters, which is how several capability-
        qualified local paths (LAN and Bluetooth, R5) plus cloud are
        offered for one operation.  Preference is enforced by the
        selector on every attempt, so Local only can never fall back
        to cloud and Cloud only can never fall back to local.  An
        uncertain non-idempotent command is never resent through
        another transport.  SENT_UNCONFIRMED is terminal: a transport
        accepted the command, so no backup send happens, but the
        outcome, health and state provenance all stay unconfirmed.
        """
        # One command generation for the whole execution (all
        # fallback attempts are the same user command), assigned
        # before any adapter runs so a report captured during the
        # attempt is causally at/after this command and a report
        # captured before it stays rejectable (S3).
        self.command_generation += 1
        command_generation = self.command_generation
        adapter_list = (
            list(adapters.values())
            if isinstance(adapters, Mapping)
            else list(adapters)
        )
        attempts: list[tuple[Route, CommandOutcome]] = []
        tried: set[int] = set()
        last_error: RouteCommandError | None = None
        while True:
            stamp = time.monotonic() if now is None else now
            untried = [a for a in adapter_list if id(a) not in tried]
            # Probe each adapter exactly once per attempt (M8): the
            # snapshot below is what selection *and* adapter choice
            # use.  Re-probing to find the chosen adapter could
            # crash, flip between the two evaluations, or repeat a
            # probe with side effects.
            probed = [
                (
                    adapter,
                    RouteCandidate(
                        route=adapter.route,
                        available=adapter.is_available(),
                        supports_operation=adapter.supports_command(command),
                    ),
                )
                for adapter in untried
            ]
            candidates = [candidate for _adapter, candidate in probed]
            availability: dict[str, bool] = {}
            for candidate in candidates:
                availability[candidate.route.value] = availability.get(
                    candidate.route.value, False
                ) or bool(candidate.available and candidate.supports_operation)
            for route in {a.route for a in adapter_list if id(a) in tried}:
                availability.setdefault(
                    route.value, self.last_availability.get(route.value, False)
                )
            self.last_availability = availability
            decision = self.selector.decide(
                self.preference,
                command.operation,
                candidates,
                cloud_configured=self.cloud_configured,
                cloud_backup_enabled=self.cloud_backup_enabled,
                now=stamp,
            )
            self.last_decision = decision
            if not decision.usable:
                self.last_attempts = tuple(attempts)
                if last_error is not None:
                    raise last_error
                raise RouteCommandError(
                    CommandOutcome.DEFINITELY_NOT_SENT, decision.reason
                )
            adapter = next(
                a
                for a, candidate in probed
                if candidate.route is decision.route
                and candidate.available
                and candidate.supports_operation
            )
            tried.add(id(adapter))
            try:
                outcome = await adapter.execute(command)
            except RouteCommandError as err:
                outcome, last_error = err.outcome, err
            except asyncio.CancelledError:
                raise
            except Exception as err:  # noqa: BLE001 - classified, then re-raised
                outcome = classify_exception(err)
                last_error = RouteCommandError(
                    outcome, f"{decision.route.label} command failed: {err}"
                )
                last_error.__cause__ = err
            if not isinstance(outcome, CommandOutcome):
                # An adapter that returns nothing proved no ack.
                outcome = CommandOutcome.SENT_UNCONFIRMED
            attempts.append((decision.route, outcome))
            self.last_attempts = tuple(attempts)
            self.last_outcome = outcome
            if outcome in (
                CommandOutcome.CONFIRMED_APPLIED,
                CommandOutcome.SENT_UNCONFIRMED,
            ):
                if outcome is CommandOutcome.CONFIRMED_APPLIED:
                    self.selector.record_success(decision.route, now=stamp)
                else:
                    self.selector.record_sent(decision.route, now=stamp)
                fallback_reason = None
                if len(attempts) > 1:
                    first_route, first_outcome = attempts[0]
                    fallback_reason = (
                        f"{decision.route.label} backup: {first_route.label} "
                        f"attempt outcome was {first_outcome.value}"
                    )
                elif decision.is_fallback:
                    fallback_reason = decision.reason
                self.last_fallback_reason = fallback_reason
                for instance, value in command.expected_state().items():
                    self.note_state(
                        instance,
                        value,
                        observed_at=time.time(),
                        source=decision.route,
                        confirmed=outcome is CommandOutcome.CONFIRMED_APPLIED,
                        expectation=outcome is CommandOutcome.SENT_UNCONFIRMED,
                        command_generation=command_generation,
                    )
                return ExecutionResult(
                    decision=decision,
                    outcome=outcome,
                    attempts=tuple(attempts),
                    fallback_reason=fallback_reason,
                )
            self.selector.record_failure(decision.route, now=stamp)
            if outcome is CommandOutcome.UNCERTAIN:
                # It may have applied: show the target as an explicit
                # unconfirmed expectation until a report reconciles
                # it.  A successful fallback below overwrites this.
                for instance, value in command.expected_state().items():
                    self.note_state(
                        instance,
                        value,
                        observed_at=time.time(),
                        source=decision.route,
                        confirmed=False,
                        expectation=True,
                        command_generation=command_generation,
                    )
            if last_error is None:
                last_error = RouteCommandError(
                    outcome,
                    f"{decision.route.label} command outcome was {outcome.value}",
                )
            retry = may_retry_via_other_transport(command.operation, outcome)
            remaining = [a for a in adapter_list if id(a) not in tried]
            if not retry.allowed or not remaining:
                self.last_fallback_reason = (
                    retry.reason if not retry.allowed else None
                )
                raise last_error
            self.last_fallback_reason = (
                f"Retrying via another transport: {retry.reason}"
            )

    def diagnostics(self) -> dict[str, Any]:
        """Live routing diagnostics (no ids, no secrets)."""
        decision = self.last_decision
        return {
            "connection_preference": self.preference.value,
            "merged_verified_device": self.merged,
            "identity_reason": self.identity_reason,
            "cloud_configured": self.cloud_configured,
            "cloud_backup_enabled": self.cloud_backup_enabled,
            "active_route": decision.route.value if decision else None,
            "route_reason": decision.reason if decision else None,
            "fallback_reason": self.last_fallback_reason,
            "last_outcome": self.last_outcome.value if self.last_outcome else None,
            "last_attempts": [
                {"route": route.value, "outcome": outcome.value}
                for route, outcome in self.last_attempts
            ],
            "route_availability": dict(self.last_availability),
            "command_generation": self.command_generation,
            "state_provenance": {
                instance: {
                    "source": observation.source.value,
                    "confirmed": observation.confirmed,
                    "expectation": observation.expectation,
                    "observed_at": observation.observed_at,
                    "report_generation": observation.report_generation,
                    "command_generation": observation.command_generation,
                }
                for instance, observation in sorted(self.state.items())
            },
        }


def device_option_field(kind: str, device_id: str) -> str:
    """Options-flow field name for one device's routing setting."""
    return f"device_{kind}__{normalize_identifier(device_id)}"


def parse_device_option_fields(
    user_input: Mapping[str, Any],
) -> tuple[dict[str, str], dict[str, str]]:
    """Parse per-device options-flow fields into stored maps.

    ``device_pref__<id>`` values are a preference or ``"default"``
    (inherit the cloud entry preference; stored as no explicit entry).
    ``device_link__<id>`` values are a local entry unique_id the user
    confirmed is the same physical device, or empty for no link.
    """
    preferences: dict[str, str] = {}
    links: dict[str, str] = {}
    for key, value in user_input.items():
        if key.startswith("device_pref__"):
            device_key = key.removeprefix("device_pref__")
            if value and str(value).strip().lower() != "default":
                preferences[device_key] = parse_preference(value).value
        elif key.startswith("device_link__"):
            device_key = key.removeprefix("device_link__")
            if isinstance(value, str) and value.strip():
                links[device_key] = value.strip()
    return preferences, links
