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
from dataclasses import dataclass, field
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
# settle (the LAN verifier waits ~1s before its status query).
_VERIFICATION_SETTLE_SECONDS = 1.0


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
    if isinstance(err, PreSendError) or getattr(type(err), "pre_send", False):
        return CommandOutcome.DEFINITELY_NOT_SENT
    return CommandOutcome.UNCERTAIN


def local_adapter(
    route: Route,
    execute: Callable[[RoutedCommand], Any],
    *,
    available: Callable[[], bool] | bool = True,
    supports: Callable[[RoutedCommand], bool] | bool = True,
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
        self._notify()
        return registration

    def unregister_local(self, entry_id: str) -> None:
        if self.locals_by_entry.pop(entry_id, None) is not None:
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
        _coordinator, device, router = merged
        if getattr(device, "online", None) is False:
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
        kelvin = instances.get("colorTemperatureK")
        if isinstance(kelvin, (int, float)) and not isinstance(kelvin, bool):
            projection["kelvin"] = int(kelvin)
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

    def note_local_state(
        self,
        identity: DeviceIdentity,
        values: Mapping[str, Any],
        *,
        route: Route,
        confirmed: bool = False,
        observed_at: float | None = None,
    ) -> dict[str, Any]:
        """Feed a local device report into the projection.

        A report contradicting a settled same-route command
        expectation is delayed-verification failure: it reconciles
        the projection to the reported truth and feeds route health
        (R3).  Returns the per-instance merge results.
        """
        router = self._router_for_identity(identity, create=True)
        assert router is not None
        stamp = time.time() if observed_at is None else observed_at
        results: dict[str, Any] = {}
        verification_failed = False
        for instance, value in values.items():
            if value is None:
                continue
            current = router.state.get(instance)
            result = router.note_state(
                instance,
                value,
                observed_at=stamp,
                source=route,
                confirmed=confirmed,
            )
            results[instance] = result
            if (
                result.accepted_incoming
                and current is not None
                and current.expectation
                and current.source is route
                and current.value != value
                and stamp - current.observed_at >= _VERIFICATION_SETTLE_SECONDS
            ):
                verification_failed = True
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
    ) -> dict[str, Any]:
        """Note a coordinator report, de-duplicated against ``last_noted``.

        Coordinators re-emit unchanged (possibly stale) state; noting
        it with a fresh timestamp would overwrite a cloud command
        expectation and snap the entity back.  A value is noted when
        it changed since the last report, or when it contradicts a
        settled same-route expectation (delayed verification).  The
        caller keeps the returned dict for the next report.
        """
        projection = self.projected_state(identity)
        instances = projection["instances"] if projection else {}
        provenance = projection["provenance"] if projection else {}
        to_note: dict[str, Any] = {}
        for instance, value in values.items():
            if value is None:
                continue
            if instance not in last_noted or last_noted[instance] != value:
                to_note[instance] = value
            elif instances.get(instance) != value:
                entry = provenance.get(instance) or {}
                if (
                    entry.get("expectation")
                    and entry.get("source") == route.value
                    and time.time() - float(entry.get("observed_at") or 0)
                    >= _VERIFICATION_SETTLE_SECONDS
                ):
                    to_note[instance] = value
        if to_note:
            self.note_local_state(
                identity, to_note, route=route, confirmed=confirmed
            )
            last_noted.update(to_note)
        return last_noted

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
) -> None:
    """Feed a local report into the projection (no-op without hass)."""
    if hass is None or not isinstance(getattr(hass, "data", None), dict):
        return
    get_registry(hass).note_local_state(
        identity, values, route=route, confirmed=confirmed,
        observed_at=observed_at,
    )


def cloud_adapter(coordinator: Any, device: Any) -> TransportAdapter:
    """Cloud side of a routed command, via the cloud coordinator."""

    async def _execute(command: RoutedCommand) -> CommandOutcome:
        return await coordinator.async_execute_cloud_command(device, command)

    return TransportAdapter(
        route=Route.CLOUD,
        execute=_execute,
        available=lambda: getattr(device, "online", None) is not False,
        supports=lambda command: coordinator.cloud_supports(device, command),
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
        extra = [
            adapter
            for adapter in adapters[1:]
            if adapter.supports_command(command)
        ]
        if not extra:
            return False
        router = registry._router_for_identity(identity, create=True)
        assert router is not None
        await router.async_execute(command, adapters)
        return True
    coordinator, device, router = merged
    adapters.append(cloud_adapter(coordinator, device))
    await router.async_execute(command, adapters)
    return True


# Re-exported for callers that need the protection window value.
__all__ = [
    "CONFIRMED_STATE_PROTECTION_SECONDS",
    "LocalRegistration",
    "RoutingRegistry",
    "async_dispatch_local",
    "classify_local_exception",
    "cloud_adapter",
    "enforce_not_cloud_only",
    "get_registry",
    "local_adapter",
    "note_local_state",
    "peek_registry",
    "projected_state",
    "subscribe_state",
]
