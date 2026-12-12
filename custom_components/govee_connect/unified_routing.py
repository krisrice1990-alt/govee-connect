"""Unified production routing registry and transport adapters.

One verified physical device gets one entity set (the local one) and
one :class:`~.routing.UnifiedDeviceRouter`.  Local entities dispatch
commands through here; when the device is verified-identical to a
cloud account device (see ``routing.same_device`` -- look-alike ids
never merge), the router may send the command via the cloud adapter
instead, under the per-device connection preference and the safe
fallback rules.  Several capability-qualified local adapters (LAN and
Bluetooth) may be registered under the same verified identity and
are all offered to the router before any cloud backup (R5).  When
there is no merged cloud device, no second local path, and the
preference is not Cloud only, dispatch returns ``False`` and the
entity runs its existing direct local path unchanged.

Retained entities read and subscribe to a common per-device state
projection (:func:`projected_state` / :func:`subscribe_state`, R2):
local reports, cloud observations and explicitly unconfirmed command
expectations merged by provenance/freshness in the router, so a
successful cloud command or a later cloud poll is visible on the
retained local entity, and a stale cloud poll never overwrites a
newer confirmed local state.

This module is deliberately duck-typed about Home Assistant objects
(``hass.data``, config entries, coordinators) so the production
dispatch path can be exercised offline with fake transports.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from typing import Any

from .const import DOMAIN
from .routing import (
    CONFIRMED_STATE_PROTECTION_SECONDS,
    CommandOutcome,
    ConnectionPreference,
    DeviceIdentity,
    PreSendError,
    Route,
    RouteCommandError,
    RoutedCommand,
    TransportAdapter,
    UnifiedDeviceRouter,
    identity_key,
    normalize_identifier,
    parse_preference,
    same_device,
)

_LOGGER = logging.getLogger(__name__)

_REGISTRY_KEY = "unified_routing"

# A local report contradicting a same-route command expectation only
# counts as delayed-verification failure once the device had time to
# settle (the LAN verifier waits ~1s before its status query).  The
# same window is the legacy fallback for report callers that supply
# no freshness evidence (S3): an unchanged value contradicting an
# unconfirmed expectation is only believed once settled, while
# callers with report-generation/receipt evidence reconcile at once.
_VERIFICATION_SETTLE_SECONDS = 1.0


@dataclass(frozen=True)
class ReportToken:
    """Causality token captured when a report is requested (S3).

    A coordinator that issues a status query captures a token first;
    the reply is then presented with it.  If a command was routed
    after the token was issued, the reply is causally pre-command
    and cannot undo that command's expectation, however late it
    arrives.  Unsolicited reports need no token: their receipt is
    their evidence.
    """

    route: Route
    command_generation: int
    issued_at: float


# Synthetic router-state instance carrying the explicit active
# colour-domain intent (U2): "rgb" or "color_temp".  The cloud
# coordinator notes it as an unconfirmed expectation when a colour
# command is accepted, and as a report when a poll's change evidence
# identifies the active domain.  It exists because a cloud state
# poll re-reports BOTH colour fields (the inactive one retains its
# last value), so field freshness alone cannot tell which domain is
# active, and tuple truthiness must never be used as the indicator
# (black RGB (0, 0, 0) is a real colour).
COLOR_DOMAIN_INSTANCE = "colorDomain"
COLOR_DOMAIN_BY_INSTANCE = {
    "colorRgb": "rgb",
    "colorTemperatureK": "color_temp",
}

# Synthetic router-state instance carrying the explicit active
# scene/static mode intent (V1): "scene" or "static".  Mirrors the
# colour-domain pattern: the historical ``lightScene`` value is
# retained after a static colour command (no undocumented cloud
# scene-off value is invented or sent), so the retained field alone
# cannot say whether that scene is still active.  Command sites
# note this as an unconfirmed expectation when a scene or static
# colour write is accepted; poll/report reconciliation notes it as
# report evidence only on change/reconcile evidence, never on a
# mere re-report of a retained value.  Brightness/power writes do
# not move it: brightness-only while a scene is active keeps the
# scene active.
LIGHT_MODE_INSTANCE = "lightMode"
SCENE_INSTANCES = ("lightScene", "diyScene", "effect")
STATIC_INSTANCES = ("colorRgb", "colorTemperatureK")
LIGHT_MODE_BY_INSTANCE = {
    **{instance: "scene" for instance in SCENE_INSTANCES},
    **{instance: "static" for instance in STATIC_INSTANCES},
}


# The local effect selector's clear/off sentinel (W1).  Its exact
# spelling/normalisation mirrors effect_selector.EFFECT_OFF +
# normalise_effect_name (strip, strip surrounding quotes, collapse
# whitespace, casefold); it is duplicated here because
# effect_selector imports the effect compiler/catalogue, which this
# duck-typed routing module must not pull in.  An effect operation
# or report carrying this value means "clear the effect, repaint
# static colour" -- the opposite of selecting a scene -- so mode
# classification must key on the value's meaning, never merely on
# an effect string being present.
EFFECT_OFF = "off"
_EFFECT_QUOTE_CHARS = "\"'\u201c\u201d\u2018\u2019"


def normalise_effect_name(effect_name: Any) -> str | None:
    """Normalise an effect name exactly as the selector does."""
    if not isinstance(effect_name, str):
        return None
    stripped = effect_name.strip().strip(_EFFECT_QUOTE_CHARS).strip()
    return " ".join(stripped.split()).casefold()


def is_effect_off(effect_name: Any) -> bool:
    """True only for the clear/off sentinel, in any accepted alias."""
    return normalise_effect_name(effect_name) == EFFECT_OFF


def effect_value_mode(effect_name: Any) -> str | None:
    """Active mode an effect value means: clear -> static, a named
    effect/scene/music/video/custom -> scene (non-static), an
    empty/non-string value -> no mode evidence at all."""
    normalised = normalise_effect_name(effect_name)
    if not normalised:
        return None
    return "static" if normalised == EFFECT_OFF else "scene"


def instance_value_mode(instance: Any, value: Any) -> str | None:
    """Mode evidence for one instance+value pair (W1).

    Every scene/static instance maps by name except ``effect``,
    whose value decides: the off sentinel is static evidence, a
    named effect is scene evidence.
    """
    if instance == "effect":
        return effect_value_mode(value)
    return LIGHT_MODE_BY_INSTANCE.get(instance)


def active_color_domain(
    state: Mapping[str, StateObservation],
) -> tuple[str | None, StateObservation | None, str]:
    """Resolve the active colour domain from router provenance (U2).

    Returns ``(domain, observation, basis)`` where domain is
    ``"rgb"``/``"color_temp"``/None and basis is ``"intent"`` (the
    explicit colour-domain intent noted by the cloud coordinator),
    ``"freshness"`` (the newer of the rgb/kelvin observations; an
    exact tie resolves to colour temperature, matching the retained
    light's historical tie-break) or ``"unknown"``.

    The explicit intent wins while it is at least as fresh as both
    colour observations.  A strictly fresher colour observation --
    a local command/report or an external change the cloud lane did
    not note intent for -- supersedes stale intent by freshness, so
    merged devices stay consistent whichever route last acted.
    Callers still validate that the domain is supported and that a
    value for it is actually known.
    """
    rgb_obs = state.get("colorRgb")
    kelvin_obs = state.get("colorTemperatureK")
    domain_obs = state.get(COLOR_DOMAIN_INSTANCE)
    if domain_obs is not None and domain_obs.value in ("rgb", "color_temp"):
        colour_obs = [o for o in (rgb_obs, kelvin_obs) if o is not None]
        if not colour_obs or domain_obs.observed_at >= max(
            o.observed_at for o in colour_obs
        ):
            return domain_obs.value, domain_obs, "intent"
    if rgb_obs is not None and kelvin_obs is not None:
        if kelvin_obs.observed_at >= rgb_obs.observed_at:
            return "color_temp", kelvin_obs, "freshness"
        return "rgb", rgb_obs, "freshness"
    if kelvin_obs is not None:
        return "color_temp", kelvin_obs, "freshness"
    if rgb_obs is not None:
        return "rgb", rgb_obs, "freshness"
    if domain_obs is not None and domain_obs.value in ("rgb", "color_temp"):
        return domain_obs.value, domain_obs, "intent"
    return None, None, "unknown"


def _newest_observation(
    state: Mapping[str, StateObservation], instances: Any
) -> StateObservation | None:
    observations = [
        state[instance] for instance in instances if instance in state
    ]
    if not observations:
        return None
    return max(observations, key=lambda obs: obs.observed_at)


def active_light_mode(
    state: Mapping[str, StateObservation],
) -> tuple[str | None, StateObservation | None, str]:
    """Resolve active scene/static mode from router provenance (V1).

    Returns ``(mode, observation, basis)`` where mode is
    ``"scene"``/``"static"``/None and basis is ``"intent"`` (the
    explicit mode intent noted by a command site or by poll/report
    change evidence), ``"freshness"`` or ``"unknown"``.

    Explicit intent wins over retained historical fields.  It is
    superseded by freshness only by a strictly fresher opposing
    observation that is itself command intent (an expectation), a
    confirmed observation, or a cloud observation -- cloud polls
    only note a scene/colour field on change/reconcile evidence
    (unchanged retained values are skipped), so a fresher cloud
    field is external-change evidence even when the protection
    window rejected re-noting the mode itself.  The opposing
    observation must also be at least as fresh as the newest
    same-side observation (strictly fresher once the intent is
    report-reconciled, so both sides changing in one poll keeps
    the prior mode).  A fresher local re-report of an unchanged
    colour is *not* superseding evidence: local reports
    re-present the retained colour while a scene runs, and
    genuine local changes update the intent through
    ``note_local_state`` change detection instead.

    With no intent, the strictly fresher side wins by freshness;
    an exact tie (e.g. a first poll reporting both the retained
    scene and the retained colour at once) is honestly unknown,
    never a confident historical scene.
    """
    # W1: an effect observation carrying the off sentinel is
    # static (cleared) evidence, never scene evidence, however
    # fresh it is; a named effect is scene evidence.
    effect_obs = state.get("effect")
    scene_obs = _newest_observation(
        state, [i for i in SCENE_INSTANCES if i != "effect"])
    if effect_obs is not None and effect_value_mode(effect_obs.value) == "scene":
        if scene_obs is None or effect_obs.observed_at > scene_obs.observed_at:
            scene_obs = effect_obs
    static_obs = _newest_observation(state, STATIC_INSTANCES)
    if effect_obs is not None and is_effect_off(effect_obs.value):
        if static_obs is None or effect_obs.observed_at > static_obs.observed_at:
            static_obs = effect_obs
    mode_obs = state.get(LIGHT_MODE_INSTANCE)
    if mode_obs is not None and mode_obs.value in ("scene", "static"):
        opposing = static_obs if mode_obs.value == "scene" else scene_obs
        same_side = scene_obs if mode_obs.value == "scene" else static_obs
        if (
            opposing is not None
            and opposing.observed_at > mode_obs.observed_at
            and (
                same_side is None
                or opposing.observed_at > same_side.observed_at
                or (
                    mode_obs.expectation
                    and opposing.observed_at >= same_side.observed_at
                )
            )
            and (
                opposing.expectation
                or opposing.confirmed
                or opposing.source is Route.CLOUD
            )
        ):
            return (
                "static" if mode_obs.value == "scene" else "scene",
                opposing,
                "freshness",
            )
        return mode_obs.value, mode_obs, "intent"
    if scene_obs is not None and static_obs is not None:
        if scene_obs.observed_at > static_obs.observed_at:
            return "scene", scene_obs, "freshness"
        if static_obs.observed_at > scene_obs.observed_at:
            return "static", static_obs, "freshness"
        return None, None, "unknown"
    if scene_obs is not None:
        return "scene", scene_obs, "freshness"
    if static_obs is not None:
        return "static", static_obs, "freshness"
    return None, None, "unknown"


def note_light_mode(
    router: UnifiedDeviceRouter,
    mode: str,
    *,
    observed_at: float,
    source: Route,
    expectation: bool,
    confirmed: bool = False,
    command_generation: int | None = None,
) -> Any:
    """Note explicit active scene/static mode intent (V1).

    ``expectation=True`` is a command target that was accepted/sent
    but not device-confirmed; ``False`` is report evidence.  The
    historical scene/colour values are retained untouched -- only
    which mode is active changes.  Returns the merge result so
    callers can see a stale/protected note being rejected.
    """
    result = router.note_state(
        LIGHT_MODE_INSTANCE,
        mode,
        observed_at=observed_at,
        source=source,
        confirmed=confirmed,
        expectation=expectation,
        command_generation=command_generation,
    )
    if result.accepted_incoming:
        # The opposite mode's pending expectations are superseded
        # history now; retiring them lets a later external change
        # to that field be recognised instead of rejected as a
        # stale poll contradicting a dead target, and stops an
        # inactive target keeping the entity assumed forever.
        # This covers the synthetic fields too (W2): scene mode
        # retires the colour-domain intent, static mode retires a
        # pending scene/workMode target.  Retirement never
        # promotes the retired target to confirmed and never
        # erases its historical value.  Report-evidence notes
        # retire too: an external scene/static change equally
        # obsoletes the opposing pending target.  A rejected
        # (stale/protected) note retires nothing.
        if mode == "scene":
            opposite = (*STATIC_INSTANCES, COLOR_DOMAIN_INSTANCE)
        else:
            opposite = (*SCENE_INSTANCES, "workMode")
        for instance in opposite:
            router.supersede_expectation(instance)
    return result


def retire_superseded_mode_expectation(router: Any) -> bool:
    """Retire a mode expectation fresher evidence superseded (W2).

    An external change inside the protection window can resolve
    the active mode by freshness while the opposing command
    expectation (``lightMode`` itself, plus the colour-domain
    target when scene wins) is still marked pending; repeated
    unchanged reports then never touch it and the entity stays
    assumed forever.  When the resolver's freshness basis
    contradicts a pending mode expectation, retire that
    expectation -- history retained, nothing promoted to
    confirmed.  Intent-basis resolution retires nothing.
    """
    mode, opposing, basis = active_light_mode(router.state)
    if mode is None or basis != "freshness" or opposing is None:
        return False
    mode_obs = router.state.get(LIGHT_MODE_INSTANCE)
    if mode_obs is None or not mode_obs.expectation:
        return False
    if mode_obs.value == mode:
        return False
    # Replace (not merely unflag) the expectation with the
    # resolved mode as unconfirmed report evidence at the
    # opposing field's timestamp: unflagging alone would let the
    # stale intent win the freshness tie-break again on the next
    # read.  Confirmed stays False -- this is inference from
    # field-change evidence, not a device acknowledgement.
    router.state[LIGHT_MODE_INSTANCE] = replace(
        mode_obs, value=mode, expectation=False, confirmed=False,
        observed_at=opposing.observed_at, source=opposing.source,
    )
    if router.on_state_change is not None:
        router.on_state_change(router)
    retired = True
    if mode == "scene":
        router.supersede_expectation(COLOR_DOMAIN_INSTANCE)
        for instance in STATIC_INSTANCES:
            router.supersede_expectation(instance)
    else:
        for instance in (*SCENE_INSTANCES, "workMode"):
            router.supersede_expectation(instance)
    return retired


def classify_local_exception(err: BaseException) -> CommandOutcome:
    """Classify a local transport failure for safe-fallback decisions.

    R7: exception type/text alone never proves a command was not
    sent.  ``ValueError``/``TypeError``/``KeyError``, messages saying
    "unreachable" or "not sent", and named errors such as a plug
    authentication error are all *uncertain* here, because a compound
    local operation may already have sent a frame before raising.
    Only explicit pre-send evidence is definitely-not-sent: a
    :class:`RouteCommandError` carrying that outcome, or a
    :class:`PreSendError` raised at a proven preflight site.
    """
    if isinstance(err, RouteCommandError):
        return err.outcome
    outcome = getattr(err, "outcome", None)
    if isinstance(outcome, CommandOutcome):
        return outcome  # M9: typed transport outcome (plug negative ack)
    if isinstance(err, PreSendError) or getattr(type(err), "pre_send", False):
        return CommandOutcome.DEFINITELY_NOT_SENT
    return CommandOutcome.UNCERTAIN


def local_adapter(
    route: Route,
    execute: Callable[[RoutedCommand], Any],
    *,
    available: Callable[[], bool] | bool = True,
    # Required in practice: the default claims nothing, so a
    # caller must state the exact capability grammar its
    # executor implements (S1 adapter contract).
    supports: Callable[[RoutedCommand], bool] | bool = False,
    source_id: Any = None,
) -> TransportAdapter:
    """Wrap a local entity/coordinator command callable as an adapter.

    R3: a callable that simply returns (the common ``None`` case) is
    SENT_UNCONFIRMED, never CONFIRMED_APPLIED -- returning normally
    only proves the transport accepted the write.  A callable with
    real acknowledgement/readback proof returns
    ``CommandOutcome.CONFIRMED_APPLIED`` explicitly.
    """

    async def _execute(command: RoutedCommand) -> CommandOutcome:
        try:
            result = await execute(command)
        except RouteCommandError:
            raise
        except Exception as err:  # noqa: BLE001 - classified for the router
            raise RouteCommandError(
                classify_local_exception(err), str(err) or type(err).__name__
            ) from err
        if isinstance(result, CommandOutcome):
            return result
        return CommandOutcome.SENT_UNCONFIRMED

    return TransportAdapter(
        route=route,
        execute=_execute,
        available=available,
        supports=supports,
        source_id=source_id,
    )


@dataclass
class LocalRegistration:
    entry_id: str
    identity: DeviceIdentity
    route: Route
    preference: Any = None  # raw stored value; None = not set on this entry
    available: Callable[[], bool] | None = None
    # Executable capability-qualified adapter for this local path
    # (R5).  ``available``/``supports`` on the adapter decide per
    # operation; registration metadata alone never sends anything.
    adapter: TransportAdapter | None = None


@dataclass
class RoutingRegistry:
    """Live routing state for every device in this integration."""

    routers: dict[str, UnifiedDeviceRouter] = field(default_factory=dict)
    locals_by_entry: dict[str, LocalRegistration] = field(default_factory=dict)
    cloud_coordinator: Any = None
    _listeners: list[Callable[[], None]] = field(default_factory=list)
    # (identity, adapter) pairs registered by entities; several per
    # device are expected (LAN + Bluetooth, per-feature appliance
    # adapters).  Identity is the verified identity the adapter was
    # registered under; look-alike SKU/name matches never collect.
    _adapter_registrations: list[tuple[DeviceIdentity, TransportAdapter]] = field(
        default_factory=list
    )
    # (identity, callback) projection subscribers (R2).  Stored by
    # identity, resolved dynamically, so a subscription made before
    # the cloud merge is known still fires after it.
    _state_subscribers: list[tuple[DeviceIdentity, Callable[[], None]]] = field(
        default_factory=list
    )

    # -- routers ------------------------------------------------------------
    def router_for(
        self, key: str, **defaults: Any
    ) -> UnifiedDeviceRouter:
        router = self.routers.get(key)
        if router is None:
            router = UnifiedDeviceRouter(key=key, **defaults)
            self.routers[key] = router
        router.on_state_change = self._notify_state
        return router

    def add_listener(self, callback: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(callback)

        def _remove() -> None:
            if callback in self._listeners:
                self._listeners.remove(callback)

        return _remove

    def _notify(self) -> None:
        for callback in list(self._listeners):
            try:
                callback()
            except Exception:  # noqa: BLE001 - listeners must not break setup
                _LOGGER.debug("Routing registry listener failed", exc_info=True)

    # -- identity resolution --------------------------------------------------
    def _same_verified_device(
        self, a: DeviceIdentity, b: DeviceIdentity
    ) -> bool:
        """Verified same-device check; SKU/name resemblance never counts."""
        if identity_key(a) == identity_key(b):
            return True
        if same_device(a, b).same_device:
            return True
        merged_a = self.merged_cloud_for_local(a)
        merged_b = self.merged_cloud_for_local(b)
        return (
            merged_a is not None
            and merged_b is not None
            and merged_a[1] is merged_b[1]
        )

    def _router_for_identity(
        self, identity: DeviceIdentity, *, create: bool = False
    ) -> UnifiedDeviceRouter | None:
        merged = self.merged_cloud_for_local(identity)
        if merged is not None:
            return merged[2]
        router = self.routers.get(identity_key(identity))
        if router is not None:
            router.on_state_change = self._notify_state
            return router
        for registration in self.locals_by_entry.values():
            if (
                registration.identity.source == identity.source
                and normalize_identifier(registration.identity.identifier)
                == normalize_identifier(identity.identifier)
            ):
                router = self.routers.get(identity_key(registration.identity))
                if router is not None:
                    router.on_state_change = self._notify_state
                    return router
        if create:
            return self.router_for(identity_key(identity))
        return None

    # -- local entries --------------------------------------------------------
    def register_local(
        self,
        entry_id: str,
        identity: DeviceIdentity,
        route: Route,
        *,
        preference: Any = None,
        available: Callable[[], bool] | None = None,
        adapter: TransportAdapter | None = None,
    ) -> LocalRegistration:
        registration = LocalRegistration(
            entry_id=entry_id,
            identity=identity,
            route=route,
            preference=preference,
            available=available,
            adapter=adapter,
        )
        self.locals_by_entry[entry_id] = registration
        router = self.router_for(identity_key(identity))
        if preference is not None and not router.merged:
            router.preference = parse_preference(preference)
        elif preference is None and not router.merged:
            # Re-registration with the preference removed (options
            # edited back to unset) must not leave the old stored
            # preference enforcing forever (M7 stale enforcement).
            router.preference = parse_preference(None)
        self._notify()
        return registration

    def unregister_local(self, entry_id: str) -> None:
        registration = self.locals_by_entry.pop(entry_id, None)
        if registration is None:
            return
        # Drop this entry's executable adapters too (M7): a removed
        # or unloaded entry must not keep serving commands through
        # a stale adapter registration, and its preference must not
        # keep enforcing for a device that is no longer registered
        # locally.  Adapters belonging to another still-registered
        # entry for the same device are kept.
        still_registered = [
            other
            for other in self.locals_by_entry.values()
            if self._same_verified_device(other.identity, registration.identity)
        ]
        if not still_registered:
            self._adapter_registrations = [
                (identity, adapter)
                for identity, adapter in self._adapter_registrations
                if not self._same_verified_device(
                    identity, registration.identity
                )
            ]
            router = self.routers.get(identity_key(registration.identity))
            if router is not None and not router.merged:
                router.preference = parse_preference(None)
        elif registration.adapter is not None:
            self._adapter_registrations = [
                (identity, adapter)
                for identity, adapter in self._adapter_registrations
                if adapter is not registration.adapter
            ]
        self._notify()

    def local_registrations(self) -> list[LocalRegistration]:
        return list(self.locals_by_entry.values())

    def local_registrations_for(
        self, identity: DeviceIdentity
    ) -> list[LocalRegistration]:
        """Every local registration for the same verified device (R5)."""
        return [
            registration
            for registration in self.locals_by_entry.values()
            if self._same_verified_device(registration.identity, identity)
        ]

    def local_preference(self, identity: DeviceIdentity) -> Any:
        exact = [
            registration
            for registration in self.locals_by_entry.values()
            if registration.identity.source == identity.source
            and normalize_identifier(registration.identity.identifier)
            == normalize_identifier(identity.identifier)
        ]
        for registration in exact:
            if registration.preference is not None:
                return registration.preference
        if exact:
            return None
        for registration in self.local_registrations_for(identity):
            if registration.preference is not None:
                return registration.preference
        return None

    # -- executable local adapters (R5) ---------------------------------------
    def register_local_adapter(
        self, identity: DeviceIdentity, adapter: TransportAdapter
    ) -> TransportAdapter:
        """Register an executable local adapter under a verified identity.

        Re-registering the same ``source_id`` for the same device
        replaces the previous adapter (entity re-added), it does not
        stack duplicates.
        """
        if adapter.source_id is not None:
            self._adapter_registrations = [
                (existing_identity, existing)
                for existing_identity, existing in self._adapter_registrations
                if not (
                    existing.source_id == adapter.source_id
                    and self._same_verified_device(existing_identity, identity)
                )
            ]
        self._adapter_registrations.append((identity, adapter))
        for registration in self.local_registrations_for(identity):
            if registration.route is adapter.route and (
                registration.adapter is None
                or registration.adapter.source_id == adapter.source_id
            ):
                registration.adapter = adapter
        return adapter

    def unregister_local_adapter(
        self, identity: DeviceIdentity, adapter: TransportAdapter
    ) -> None:
        self._adapter_registrations = [
            (existing_identity, existing)
            for existing_identity, existing in self._adapter_registrations
            if existing is not adapter
            and not (
                adapter.source_id is not None
                and existing.source_id == adapter.source_id
                and self._same_verified_device(existing_identity, identity)
            )
        ]
        for registration in self.locals_by_entry.values():
            if registration.adapter is adapter:
                registration.adapter = None

    def local_adapters_for(
        self, identity: DeviceIdentity
    ) -> list[TransportAdapter]:
        """All registered local adapters for the same verified device."""
        adapters: list[TransportAdapter] = []
        seen_ids: set[int] = set()
        seen_sources: set[Any] = set()

        def _add(adapter: TransportAdapter | None) -> None:
            if adapter is None or id(adapter) in seen_ids:
                return
            if adapter.source_id is not None and adapter.source_id in seen_sources:
                return
            seen_ids.add(id(adapter))
            if adapter.source_id is not None:
                seen_sources.add(adapter.source_id)
            adapters.append(adapter)

        for registration in self.local_registrations_for(identity):
            _add(registration.adapter)
        for adapter_identity, adapter in self._adapter_registrations:
            if self._same_verified_device(adapter_identity, identity):
                _add(adapter)
        return adapters

    # -- cloud entry ----------------------------------------------------------
    def register_cloud(self, coordinator: Any) -> None:
        self.cloud_coordinator = coordinator
        self._notify()

    def unregister_cloud(self, coordinator: Any) -> None:
        if self.cloud_coordinator is coordinator:
            self.cloud_coordinator = None
            for router in self.routers.values():
                if router.merged or router.cloud_configured:
                    router.merged = False
                    router.cloud_configured = False
                    router.cloud_backup_enabled = False
                    router.identity_reason = None
                    local_pref = next(
                        (r.preference for r in self.locals_by_entry.values()
                         if identity_key(r.identity) == router.key), None)
                    router.preference = parse_preference(local_pref)
            self._notify()

    def merged_cloud_for_local(
        self, identity: DeviceIdentity
    ) -> tuple[Any, Any, UnifiedDeviceRouter] | None:
        """(cloud coordinator, cloud device, router) if verified-merged."""
        coordinator = self.cloud_coordinator
        if coordinator is None:
            return None
        merged = coordinator.merged_for_local(identity)
        if merged is None:
            return None
        device, router = merged
        router.on_state_change = self._notify_state
        return coordinator, device, router

    def preference_for_local(
        self, identity: DeviceIdentity
    ) -> ConnectionPreference:
        merged = self.merged_cloud_for_local(identity)
        if merged is not None:
            return merged[2].preference
        return parse_preference(self.local_preference(identity))

    def cloud_route_usable(self, identity: DeviceIdentity) -> bool:
        """Whether a merged cloud route could serve a command right now.

        Used for entity availability: a merged entity stays available
        when local is down but an enabled cloud route can take the
        command.  Local only, or Automatic without cloud backup
        enabled, never makes the entity available via cloud.
        """
        merged = self.merged_cloud_for_local(identity)
        if merged is None:
            return False
        coordinator, device, router = merged
        if getattr(device, "online", None) is False:
            return False
        # Availability must not overclaim (M10): a cloud device with
        # no control capability, a coordinator that cannot execute
        # cloud commands, or a cloud route in failure backoff is
        # not a usable route right now, whatever the preference.
        capabilities = getattr(device, "capabilities", None)
        if capabilities is not None and not capabilities:
            return False
        if not callable(getattr(coordinator, "async_execute_cloud_command", None)):
            return False
        if not callable(getattr(coordinator, "cloud_supports", None)):
            return False
        if router.selector.backoff_until(Route.CLOUD) > time.monotonic():
            return False
        if router.preference is ConnectionPreference.CLOUD_ONLY:
            return True
        return (
            router.preference is ConnectionPreference.AUTOMATIC
            and router.cloud_backup_enabled
        )

    # -- state projection (R2) --------------------------------------------------
    def projected_state(
        self, identity: DeviceIdentity
    ) -> Mapping[str, Any] | None:
        """Common per-device state projection, or None if unknown.

        Keys (present only when known): ``power`` (bool),
        ``brightness_pct`` (int), ``rgb`` (tuple), ``kelvin`` (int),
        ``instances`` (raw instance -> value map, e.g. ``powerSwitch``,
        ``child_lock``, ``mode``) and ``provenance`` (instance ->
        {source, confirmed, expectation, observed_at}).  An
        ``expectation`` provenance entry is a command target that has
        not been confirmed by ack/readback/report -- shown, but
        labelled unconfirmed.
        """
        router = self._router_for_identity(identity)
        if router is None or not router.state:
            return None
        instances = {
            instance: observation.value
            for instance, observation in router.state.items()
        }
        # Cloud capability instance names and local appliance keys
        # name the same state differently; expose both spellings,
        # with the fresher observation winning, so retained local
        # entities consume cloud polls and vice versa.
        for cloud_instance, local_instance in (
            ("childLock", "child_lock"),
            ("oscillationToggle", "shake"),
            ("targetTemperature", "target_temperature"),
            ("targetTemperature", "kettle_temperature"),
            ("targetHumidity", "auto_humidity"),
            ("workMode", "mode"),
        ):
            cloud_obs = router.state.get(cloud_instance)
            local_obs = router.state.get(local_instance)
            if cloud_obs is not None and (
                local_obs is None
                or cloud_obs.observed_at >= local_obs.observed_at
            ):
                instances[local_instance] = cloud_obs.value
            elif local_obs is not None:
                instances[cloud_instance] = local_obs.value
        projection: dict[str, Any] = {
            "instances": instances,
            "provenance": {
                instance: {
                    "source": observation.source.value,
                    "confirmed": observation.confirmed,
                    "expectation": observation.expectation,
                    "observed_at": observation.observed_at,
                    "report_generation": observation.report_generation,
                    "command_generation": observation.command_generation,
                }
                for instance, observation in router.state.items()
            },
        }
        power = instances.get("powerSwitch")
        if isinstance(power, bool):
            projection["power"] = power
        elif isinstance(power, (int, float)):
            projection["power"] = bool(power)
        brightness = instances.get("brightness")
        if isinstance(brightness, (int, float)) and not isinstance(
            brightness, bool
        ):
            projection["brightness_pct"] = int(brightness)
        rgb = instances.get("colorRgb")
        if isinstance(rgb, int) and not isinstance(rgb, bool):
            projection["rgb"] = (
                (rgb >> 16) & 0xFF,
                (rgb >> 8) & 0xFF,
                rgb & 0xFF,
            )
        elif isinstance(rgb, (list, tuple)) and len(rgb) == 3:
            projection["rgb"] = tuple(int(channel) for channel in rgb)
        # Active scene/static mode (V1): the historical effect name
        # is only presented as active when scene mode is the
        # resolved active mode.  Static mode presents effect=None
        # (known off, historical scene retained in instances);
        # unknown mode presents no effect rather than confidently
        # calling the historical scene active.
        light_mode, _mode_obs, _mode_basis = active_light_mode(router.state)
        if light_mode is not None:
            projection["light_mode"] = light_mode
        effect = instances.get("effect")
        if (
            light_mode == "scene"
            and isinstance(effect, str)
            and effect
            and not is_effect_off(effect)
        ):
            projection["effect"] = effect
        elif light_mode == "static":
            projection["effect"] = None
        kelvin = instances.get("colorTemperatureK")
        if isinstance(kelvin, (int, float)) and not isinstance(kelvin, bool):
            projection["kelvin"] = int(kelvin)
        # Explicit active colour-domain intent (U2), resolved with
        # its provenance in projection["provenance"]["colorDomain"]
        # when the intent basis won, so retained merged entities do
        # not flip mode on a poll re-reporting the inactive field.
        domain, _domain_obs, _basis = active_color_domain(router.state)
        if domain is not None:
            projection["color_domain"] = domain
        return projection

    def subscribe_state(
        self, identity: DeviceIdentity, callback: Callable[[], None]
    ) -> Callable[[], None]:
        """Call ``callback()`` whenever this device's projection changes."""
        entry = (identity, callback)
        self._state_subscribers.append(entry)

        def _unsubscribe() -> None:
            if entry in self._state_subscribers:
                self._state_subscribers.remove(entry)

        return _unsubscribe

    def _notify_state(self, router: UnifiedDeviceRouter) -> None:
        for identity, callback in list(self._state_subscribers):
            resolved = self._router_for_identity(identity)
            if resolved is router or (
                resolved is None and identity_key(identity) == router.key
            ):
                try:
                    callback()
                except Exception:  # noqa: BLE001 - subscribers must not break routing
                    _LOGGER.debug(
                        "State projection subscriber failed", exc_info=True
                    )

    def command_generation(self, identity: DeviceIdentity) -> int:
        """Current command generation for a device (0 if unknown)."""
        router = self._router_for_identity(identity)
        return router.command_generation if router is not None else 0

    def report_token(
        self, identity: DeviceIdentity, route: Route
    ) -> ReportToken:
        """Capture causality evidence before issuing a status query."""
        return ReportToken(
            route=route,
            command_generation=self.command_generation(identity),
            issued_at=time.time(),
        )

    def note_local_state(
        self,
        identity: DeviceIdentity,
        values: Mapping[str, Any],
        *,
        route: Route,
        confirmed: bool = False,
        observed_at: float | None = None,
        report_generation: int | None = None,
        report_stream: Any = None,
        causal_command_generation: int | None = None,
        report_token: ReportToken | None = None,
    ) -> dict[str, Any]:
        """Feed a genuine local device report into the projection.

        This is the explicit fresh-report path: the caller asserts
        these values came from a device report (decoded notification,
        readback, advertisement), so unchanged values still refresh
        evidence and reconcile cross-route expectations (S3).
        ``report_generation``/``report_stream`` identify the report
        in its coordinator's stream -- re-presenting an ingested
        generation is a cache re-emission and is ignored.
        ``causal_command_generation``/``report_token`` order the
        report against routed commands so a delayed pre-command
        reply stays rejectable.  A report contradicting a settled
        same-route command expectation is delayed-verification
        failure and feeds route health (R3).  Returns the
        per-instance merge results.
        """
        router = self._router_for_identity(identity, create=True)
        assert router is not None
        stamp = time.time() if observed_at is None else observed_at
        causal = causal_command_generation
        if causal is None and report_token is not None:
            causal = report_token.command_generation
        results: dict[str, Any] = {}
        verification_failed = False
        # Scene/static mode evidence (V1) is decided against the
        # state before this report: a changed scene/colour value,
        # a value reconciling a pending expectation, or a first
        # appearance while the other side is unknown.  A mere
        # re-report of the retained colour while a scene runs (or
        # of the historical scene while static) is not evidence
        # and must not flip the active mode.
        prior_state = dict(router.state)
        mode_evidence: set[str] = set()
        for instance, value in values.items():
            if value is None:
                continue
            current = router.state.get(instance)
            if (
                current is not None and current.expectation
                and causal is None and stamp < current.observed_at
                and current.value != value
            ):
                continue  # M8 delayed pre-command report, not fresh truth
            result = router.note_state(
                instance,
                value,
                observed_at=stamp,
                source=route,
                confirmed=confirmed,
                report_generation=report_generation,
                report_stream=report_stream,
                command_generation=causal,
            )
            results[instance] = result
            # W1: classify by value meaning -- an effect report
            # of the off sentinel is static evidence, not scene.
            mode = instance_value_mode(instance, value)
            if mode is not None and result.accepted_incoming:
                prior = prior_state.get(instance)
                other_instances = (
                    STATIC_INSTANCES if mode == "scene" else SCENE_INSTANCES
                )
                if prior is not None and (
                    prior.value != value
                    or (prior.expectation and prior.value == value)
                ):
                    mode_evidence.add(mode)
                elif prior is None and not any(
                    other in prior_state for other in other_instances
                ):
                    mode_evidence.add(mode)
            if (
                result.accepted_incoming
                and current is not None
                and current.expectation
                and current.source is route
                and current.value != value
                and stamp - current.observed_at >= _VERIFICATION_SETTLE_SECONDS
            ):
                verification_failed = True
        if len(mode_evidence) == 1:
            note_light_mode(
                router,
                mode_evidence.pop(),
                observed_at=stamp,
                source=route,
                expectation=False,
                confirmed=confirmed,
                command_generation=causal,
            )
        # Both sides evidencing in one report: order is unknowable,
        # prior mode intent is retained rather than flipped.
        retire_superseded_mode_expectation(router)
        if verification_failed:
            router.note_verification_failure(route, now=time.monotonic())
        return results

    def note_local_report(
        self,
        identity: DeviceIdentity,
        values: Mapping[str, Any],
        *,
        route: Route,
        last_noted: dict[str, Any],
        confirmed: bool = False,
        fresh: bool | None = None,
        report_generation: int | None = None,
        report_stream: Any = None,
        received_at: float | None = None,
        causal_command_generation: int | None = None,
        report_token: ReportToken | None = None,
    ) -> dict[str, Any]:
        """Note a coordinator report with freshness evidence (S3).

        Value equality alone no longer decides staleness.  A report
        is fresh evidence -- noted even when unchanged, refreshing
        provenance, clearing a matching expectation, or reconciling
        a contradicting cross-route expectation (BLE after cloud,
        BLE after LAN) -- when the caller supplies any of: a newer
        ``report_generation`` in its stream, ``fresh=True``, or
        ``confirmed=True`` (an ack/readback assertion).  Cached
        re-emissions do not reconcile: ``fresh=False``, or a report
        generation already ingested for that instance/stream, is
        ignored.  A changed value is always new information.

        Legacy callers that supply no evidence keep a conservative
        fallback: unchanged values are de-duplicated against
        ``last_noted``, except that an unchanged value contradicting
        an unconfirmed command expectation (any route) is believed
        once the expectation has settled -- an unconfirmed target
        must not stay stuck against repeated local truth, while a
        cache re-emission inside the settle window cannot snap the
        entity back.  ``received_at`` is the report receipt time;
        ``causal_command_generation``/``report_token`` mark a report
        captured before a command so it remains rejectable.  The
        caller keeps the returned dict for the next report.
        """
        if fresh is False:
            return last_noted
        router = self._router_for_identity(identity, create=True)
        assert router is not None
        stamp = time.time() if received_at is None else received_at
        fresh_evidence = (
            fresh is True or confirmed or report_generation is not None
        )
        to_note: dict[str, Any] = {}
        for instance, value in values.items():
            if value is None:
                continue
            if report_generation is not None and router.report_generation_seen(
                route, instance, report_generation, report_stream
            ):
                continue  # cached re-emission of an ingested report
            changed = (
                instance not in last_noted or last_noted[instance] != value
            )
            if changed or fresh_evidence:
                to_note[instance] = value
                continue
            current = router.state.get(instance)
            if (
                current is not None
                and current.expectation
                and current.value != value
                and stamp - current.observed_at
                >= _VERIFICATION_SETTLE_SECONDS
            ):
                to_note[instance] = value
        if to_note:
            self.note_local_state(
                identity,
                to_note,
                route=route,
                confirmed=confirmed,
                observed_at=stamp,
                report_generation=report_generation,
                report_stream=report_stream,
                causal_command_generation=causal_command_generation,
                report_token=report_token,
            )
            last_noted.update(to_note)
        return last_noted

    def note_local_unknown(
        self,
        identity: DeviceIdentity,
        instances: Any,
        *,
        route: Route,
        report_generation: int | None = None,
        report_stream: Any = None,
        received_at: float | None = None,
        causal_command_generation: int | None = None,
    ) -> list[str]:
        """Mark instances unknown on fresh uncertain-outcome evidence.

        Clears stuck expectations (S2) so entities show unknown
        rather than an old target; duplicate-generation or
        pre-command evidence cannot clear newer state.  Returns the
        instances actually cleared.
        """
        router = self._router_for_identity(identity, create=True)
        assert router is not None
        stamp = time.time() if received_at is None else received_at
        cleared = []
        for instance in instances:
            if router.clear_state(
                instance,
                observed_at=stamp,
                source=route,
                report_generation=report_generation,
                report_stream=report_stream,
                command_generation=causal_command_generation,
            ):
                cleared.append(instance)
        return cleared

    # -- Cloud only enforcement for secondary controls (R4 boundary) ----------
    def enforce_not_cloud_only(
        self, identity: DeviceIdentity, feature: str
    ) -> None:
        """Refuse a local-only feature under Cloud only, before sending."""
        if self.preference_for_local(identity) is ConnectionPreference.CLOUD_ONLY:
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                f"Cloud only is set for this device, so {feature} was "
                "not sent locally",
            )

    def diagnostics(self) -> list[dict[str, Any]]:
        """Live per-device routing diagnostics (no ids, no secrets)."""
        return [router.diagnostics() for router in self.routers.values()]

    def diagnostics_for_local(
        self, identity: DeviceIdentity
    ) -> dict[str, Any] | None:
        merged = self.merged_cloud_for_local(identity)
        if merged is not None:
            return merged[2].diagnostics()
        router = self.routers.get(identity_key(identity))
        return router.diagnostics() if router is not None else None


def get_registry(hass: Any) -> RoutingRegistry:
    data = hass.data.setdefault(DOMAIN, {})
    registry = data.get(_REGISTRY_KEY)
    if registry is None:
        registry = RoutingRegistry()
        data[_REGISTRY_KEY] = registry
    return registry


def peek_registry(hass: Any) -> RoutingRegistry | None:
    if hass is None:
        return None
    data = getattr(hass, "data", None)
    if not isinstance(data, dict):
        return None
    registry = data.get(DOMAIN, {}).get(_REGISTRY_KEY)
    return registry if isinstance(registry, RoutingRegistry) else None


# -- interface contract for entity consumption (R2/R4) ------------------------


def projected_state(
    hass: Any, identity: DeviceIdentity
) -> Mapping[str, Any] | None:
    """Per-device state projection; see RoutingRegistry.projected_state.

    Includes ``power``: bool when known.  ``None`` when there is no
    registry or nothing is known yet -- callers fall back to their
    coordinator state.
    """
    registry = peek_registry(hass)
    if registry is None:
        return None
    return registry.projected_state(identity)


def subscribe_state(
    hass: Any, identity: DeviceIdentity, callback: Callable[[], None]
) -> Callable[[], None]:
    """Subscribe to projection changes; returns an unsubscribe callable.

    Creates the registry if needed so a subscription made before the
    device's merge/registration is known still fires afterwards.
    """
    if hass is None or not isinstance(getattr(hass, "data", None), dict):
        return lambda: None
    return get_registry(hass).subscribe_state(identity, callback)


def enforce_not_cloud_only(
    hass: Any, identity: DeviceIdentity, feature: str
) -> None:
    """Raise DEFINITELY_NOT_SENT if the device preference is Cloud only.

    No-op otherwise, and no-op when there is no registry (preference
    unknown).  For secondary local-only controls that have no cloud
    equivalent: under Cloud only they must refuse, not send locally.
    """
    registry = peek_registry(hass)
    if registry is None:
        return
    registry.enforce_not_cloud_only(identity, feature)


def note_local_state(
    hass: Any,
    identity: DeviceIdentity,
    values: Mapping[str, Any],
    *,
    route: Route,
    confirmed: bool = False,
    observed_at: float | None = None,
    report_generation: int | None = None,
    report_stream: Any = None,
    causal_command_generation: int | None = None,
    report_token: ReportToken | None = None,
) -> None:
    """Feed a genuine local report into the projection.

    No-op without hass.  See RoutingRegistry.note_local_state for
    the generation/causality evidence contract (S3).
    """
    if hass is None or not isinstance(getattr(hass, "data", None), dict):
        return
    get_registry(hass).note_local_state(
        identity, values, route=route, confirmed=confirmed,
        observed_at=observed_at, report_generation=report_generation,
        report_stream=report_stream,
        causal_command_generation=causal_command_generation,
        report_token=report_token,
    )


def note_local_report(
    hass: Any,
    identity: DeviceIdentity,
    values: Mapping[str, Any],
    *,
    route: Route,
    last_noted: dict[str, Any],
    confirmed: bool = False,
    fresh: bool | None = None,
    report_generation: int | None = None,
    report_stream: Any = None,
    received_at: float | None = None,
    causal_command_generation: int | None = None,
    report_token: ReportToken | None = None,
) -> dict[str, Any]:
    """Note a coordinator report with freshness evidence (S3).

    See RoutingRegistry.note_local_report.  Without hass the
    caller's ``last_noted`` is returned unchanged.
    """
    if hass is None or not isinstance(getattr(hass, "data", None), dict):
        return last_noted
    return get_registry(hass).note_local_report(
        identity, values, route=route, last_noted=last_noted,
        confirmed=confirmed, fresh=fresh,
        report_generation=report_generation,
        report_stream=report_stream, received_at=received_at,
        causal_command_generation=causal_command_generation,
        report_token=report_token,
    )


def note_local_unknown(
    hass: Any,
    identity: DeviceIdentity,
    instances: Any,
    *,
    route: Route,
    report_generation: int | None = None,
    report_stream: Any = None,
    received_at: float | None = None,
    causal_command_generation: int | None = None,
) -> None:
    """Mark instances unknown on uncertain-outcome evidence (S2)."""
    if hass is None or not isinstance(getattr(hass, "data", None), dict):
        return
    get_registry(hass).note_local_unknown(
        identity, instances, route=route,
        report_generation=report_generation,
        report_stream=report_stream, received_at=received_at,
        causal_command_generation=causal_command_generation,
    )


def report_token(
    hass: Any, identity: DeviceIdentity, route: Route
) -> ReportToken | None:
    """Capture a causality token before a status query (S3)."""
    registry = peek_registry(hass)
    if registry is None:
        return None
    return registry.report_token(identity, route)


def cloud_adapter(coordinator: Any, device: Any) -> TransportAdapter:
    """Cloud side of a routed command, via the cloud coordinator."""

    async def _execute(command: RoutedCommand) -> CommandOutcome:
        return await coordinator.async_execute_cloud_command(device, command)

    return TransportAdapter(
        route=Route.CLOUD,
        execute=_execute,
        available=lambda: getattr(device, "online", None) is not False,
        supports=lambda command: coordinator.cloud_supports(device, command),
        source_id=("cloud", str(getattr(device, "device", ""))),
    )


async def async_dispatch_local(
    hass: Any,
    identity: DeviceIdentity,
    command: RoutedCommand,
    local: TransportAdapter,
) -> bool:
    """Route a local entity's command if routing applies.

    Returns ``True`` when the command was handled by the router: all
    applicable registered local paths for the verified device (LAN
    and Bluetooth, R5) are offered before any configured cloud
    backup, under the per-device preference and safe-fallback rules.
    Returns ``False`` when there is no merged cloud device, no second
    local path for this operation, and the preference is not Cloud
    only: the caller then runs its existing direct local path,
    byte-for-byte unchanged.  Cloud only with no usable cloud route
    raises instead of silently using local.
    """
    registry = peek_registry(hass)
    if registry is None:
        return False
    merged = registry.merged_cloud_for_local(identity)
    if merged is None and registry.preference_for_local(identity) is (
        ConnectionPreference.CLOUD_ONLY
    ):
        raise RouteCommandError(
            CommandOutcome.DEFINITELY_NOT_SENT,
            "Cloud only is set for this device, but no verified "
            "cloud device is available; local control was not used",
        )
    adapters: list[TransportAdapter] = [local]
    for adapter in registry.local_adapters_for(identity):
        if adapter is local:
            continue
        if (
            adapter.source_id is not None
            and adapter.source_id == local.source_id
        ):
            continue  # the caller's own registered adapter
        adapters.append(adapter)
    if merged is None:
        # No cloud route: only route when another local path could
        # actually serve this operation (LAN failure -> Bluetooth,
        # Bluetooth-only capability on a LAN-discovered device).
        def _supports(adapter: TransportAdapter) -> bool:
            try:
                return bool(adapter.supports_command(command))
            except Exception:  # noqa: BLE001 - M8 probe crash = unsupported
                return False

        extra = [adapter for adapter in adapters[1:] if _supports(adapter)]
        if not extra:
            return False
        router = registry._router_for_identity(identity, create=True)
        assert router is not None
        try:
            result = await router.async_execute(command, adapters)
        except RouteCommandError as err:
            _note_uncertain_light_mode(router, command, err)
            raise
        _note_command_light_mode(router, command, result)
        return True
    coordinator, device, router = merged
    adapters.append(cloud_adapter(coordinator, device))
    try:
        result = await router.async_execute(command, adapters)
    except RouteCommandError as err:
        _note_uncertain_light_mode(router, command, err)
        raise
    _note_command_light_mode(router, command, result)
    return True


def note_direct_light_mode(
    hass: Any, identity: DeviceIdentity, mode: str | None, route: Route
) -> None:
    """Note mode intent for a direct (unrouted) local command (W1).

    When dispatch finds no second route the entity runs its own
    local path; a merged projection may still exist (e.g. from a
    cloud poll), and without this note a direct clear-effect /
    static / scene command would leave the projection advertising
    the prior mode.  The write was accepted/sent, not device-
    confirmed, so it is an expectation exactly like the routed
    post-dispatch hook.  No registry / no mode is a no-op and
    never creates routing state for a purely local device.
    """
    if mode not in ("scene", "static"):
        return
    registry = peek_registry(hass)
    if registry is None:
        return
    router = registry._router_for_identity(identity)
    if router is None:
        return
    note_light_mode(
        router, mode, observed_at=time.time(), source=route,
        expectation=True,
        command_generation=router.command_generation or None,
    )


def _note_uncertain_light_mode(
    router: Any, command: RoutedCommand, err: RouteCommandError
) -> None:
    """Uncertain outcome: the command may have landed, so its
    scene/static target is an unconfirmed expectation (mirroring
    the router's expected-state noting), never a confirmed mode
    and never silently the prior mode.  Definitely-not-sent and
    rejected outcomes note nothing."""
    if err.outcome is not CommandOutcome.UNCERTAIN:
        return
    _note_command_light_mode(
        router,
        command,
        type("Result", (), {
            "outcome": CommandOutcome.SENT_UNCONFIRMED,
            "decision": router.last_decision,
        })(),
    )


def _note_command_light_mode(router: Any, command: RoutedCommand, result: Any) -> None:
    """Note scene/static mode intent for an accepted routed command.

    Only a command that actually selected a scene or a static
    colour moves the mode; brightness/power-only commands keep
    whatever mode was active.  A failed command never reaches
    here, so it cannot clear a genuinely active scene.  Cloud
    writes already note the mode per accepted write in the cloud
    coordinator; re-noting the same intent here keeps local-route
    commands (whose expected state carries no effect field)
    consistent with cloud-route ones.

    W1: effect semantics are normalised before noting -- the
    clear/off selector (any accepted alias/casing) repaints a
    static frame, so it is static mode, not a scene selection;
    a named effect is scene mode; an empty effect value is no
    evidence.  An instance command likewise classifies by its
    value (``effect`` = off is static).  Unknown effect names
    never reach here: adapter supports predicates reject them
    before any write, so an accepted named effect is a real
    selection, not a guess.
    """
    effect = getattr(command, "effect", None)
    if effect is not None:
        mode = effect_value_mode(effect)
    elif (
        getattr(command, "rgb", None) is not None
        or getattr(command, "kelvin", None) is not None
    ):
        mode = "static"
    else:
        mode = instance_value_mode(
            getattr(command, "instance", None),
            getattr(command, "value", None),
        )
    if mode is None:
        return
    outcome = getattr(result, "outcome", None)
    decision = getattr(result, "decision", None)
    note_light_mode(
        router,
        mode,
        observed_at=time.time(),
        source=getattr(decision, "route", Route.CLOUD),
        expectation=outcome is CommandOutcome.SENT_UNCONFIRMED,
        confirmed=outcome is CommandOutcome.CONFIRMED_APPLIED,
        command_generation=router.command_generation or None,
    )


# Re-exported for callers that need the protection window value.
__all__ = [
    "COLOR_DOMAIN_BY_INSTANCE",
    "COLOR_DOMAIN_INSTANCE",
    "CONFIRMED_STATE_PROTECTION_SECONDS",
    "LIGHT_MODE_BY_INSTANCE",
    "LIGHT_MODE_INSTANCE",
    "LocalRegistration",
    "active_color_domain",
    "active_light_mode",
    "effect_value_mode",
    "instance_value_mode",
    "is_effect_off",
    "note_direct_light_mode",
    "note_light_mode",
    "ReportToken",
    "RoutingRegistry",
    "async_dispatch_local",
    "classify_local_exception",
    "cloud_adapter",
    "enforce_not_cloud_only",
    "get_registry",
    "local_adapter",
    "note_local_report",
    "note_local_state",
    "note_local_unknown",
    "peek_registry",
    "projected_state",
    "retire_superseded_mode_expectation",
    "report_token",
    "subscribe_state",
]
