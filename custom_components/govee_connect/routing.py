"""Connection-preference routing, safe fallback, state merge, identity.

Pure helpers (no Home Assistant imports) so the routing rules can be
unit-tested offline and reused by every transport lane.

Product rules implemented here (see docs/ROUTING.md):

* Three connection preferences: ``automatic`` (prefer a healthy local
  route; configured *and* enabled cloud may act as backup),
  ``local_only`` (cloud device-control commands are prohibited), and
  ``cloud_only`` (cloud control is used explicitly).
* Routes are chosen per operation/capability, not per SKU: a candidate
  route only counts when it is available, supports the operation, and
  is not in failure backoff.
* Hysteresis: a working route is kept for a minimum dwell time instead
  of flapping to a marginally preferred route, and a failing route
  backs off exponentially before it is retried.
* Fallback safety: command outcomes are classified as
  definitely-not-sent / rejected / confirmed-applied / uncertain.  An
  uncertain non-idempotent command (appliance start, heating, timer,
  toggle, relative adjustment) must never be blindly resent through
  another transport; idempotent absolute commands may be retried.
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

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

__all__ = [
    "CommandKind",
    "CommandOutcome",
    "ConnectionPreference",
    "DeviceIdentity",
    "IdentityDecision",
    "MergeResult",
    "Operation",
    "RetryDecision",
    "Route",
    "RouteCandidate",
    "RouteDecision",
    "RouteSelector",
    "StateObservation",
    "classify_outcome",
    "cloud_control_permitted",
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
    ``automatic`` permits cloud backup only when cloud is configured
    *and* the user enabled backup; configuring an API key alone does
    not silently turn cloud into a command path.
    """
    pref = parse_preference(preference)
    if pref is ConnectionPreference.LOCAL_ONLY or not cloud_configured:
        return False
    if pref is ConnectionPreference.CLOUD_ONLY:
        return True
    return bool(cloud_backup_enabled)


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
        by_route: dict[Route, RouteCandidate] = {}
        for candidate in candidates:
            # Selector-owned backoff overrides a stale caller snapshot.
            backoff = max(candidate.backoff_until, self.backoff_until(candidate.route))
            by_route[candidate.route] = RouteCandidate(
                route=candidate.route,
                available=candidate.available,
                supports_operation=candidate.supports_operation,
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
    DEFINITELY_NOT_SENT = "definitely_not_sent"
    REJECTED = "rejected"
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
    # Dispatched with no acknowledgement (timeout or silent transport).
    _ = timed_out  # same classification either way; kept for call-site clarity
    return CommandOutcome.UNCERTAIN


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


@dataclass(frozen=True)
class MergeResult:
    observation: StateObservation
    accepted_incoming: bool
    reason: str


def merge_state(
    current: StateObservation | None, incoming: StateObservation
) -> MergeResult:
    """Merge one observation; stale data never overwrites fresher state."""
    if current is None:
        return MergeResult(incoming, True, "No prior state")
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
    # cloud; otherwise keep current so equal data cannot flap.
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
