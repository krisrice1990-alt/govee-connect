"""Unified production routing registry and transport adapters.

One verified physical device gets one entity set (the local one) and
one :class:`~.routing.UnifiedDeviceRouter`.  Local entities dispatch
commands through here; when the device is verified-identical to a
cloud account device (see ``routing.same_device`` -- look-alike ids
never merge), the router may send the command via the cloud adapter
instead, under the per-device connection preference and the safe
fallback rules.  When there is no merged cloud device and the
preference is not Cloud only, dispatch returns ``False`` and the
entity runs its existing direct local path unchanged.

This module is deliberately duck-typed about Home Assistant objects
(``hass.data``, config entries, coordinators) so the production
dispatch path can be exercised offline with fake transports.
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from .const import DOMAIN
from .routing import (
    CommandOutcome,
    ConnectionPreference,
    DeviceIdentity,
    Route,
    RouteCommandError,
    RoutedCommand,
    TransportAdapter,
    UnifiedDeviceRouter,
    identity_key,
    normalize_identifier,
    parse_preference,
)

_LOGGER = logging.getLogger(__name__)

_REGISTRY_KEY = "unified_routing"


def classify_local_exception(err: BaseException) -> CommandOutcome:
    """Classify a local transport failure for safe-fallback decisions.

    Refusals raised before a frame was sent (validation, gated
    features, plug authentication refusal, unreachable-before-connect)
    are definitely-not-sent.  Timeouts and BLE/link failures are
    uncertain: the write may have landed and only the reply was lost,
    so an unsafe command must not be resent via cloud.
    """
    if isinstance(err, RouteCommandError):
        return err.outcome
    name = type(err).__name__
    message = str(err).lower()
    if isinstance(err, (ValueError, TypeError, KeyError)):
        return CommandOutcome.DEFINITELY_NOT_SENT
    if name in {"InsufficientEvidenceError", "PlugAuthenticationError"}:
        return CommandOutcome.DEFINITELY_NOT_SENT
    if "not sent" in message or "unreachable" in message:
        return CommandOutcome.DEFINITELY_NOT_SENT
    return CommandOutcome.UNCERTAIN


def local_adapter(
    route: Route,
    execute: Callable[[RoutedCommand], Awaitable[Any]],
    *,
    available: Callable[[], bool] | bool = True,
    supports: Callable[[RoutedCommand], bool] | bool = True,
) -> TransportAdapter:
    """Wrap a local entity/coordinator command callable as an adapter."""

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
        return CommandOutcome.CONFIRMED_APPLIED

    return TransportAdapter(
        route=route, execute=_execute, available=available, supports=supports
    )


@dataclass
class LocalRegistration:
    entry_id: str
    identity: DeviceIdentity
    route: Route
    preference: Any = None  # raw stored value; None = not set on this entry
    available: Callable[[], bool] | None = None


@dataclass
class RoutingRegistry:
    """Live routing state for every device in this integration."""

    routers: dict[str, UnifiedDeviceRouter] = field(default_factory=dict)
    locals_by_entry: dict[str, LocalRegistration] = field(default_factory=dict)
    cloud_coordinator: Any = None
    _listeners: list[Callable[[], None]] = field(default_factory=list)

    # -- routers ------------------------------------------------------------
    def router_for(
        self, key: str, **defaults: Any
    ) -> UnifiedDeviceRouter:
        router = self.routers.get(key)
        if router is None:
            router = UnifiedDeviceRouter(key=key, **defaults)
            self.routers[key] = router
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

    # -- local entries --------------------------------------------------------
    def register_local(
        self,
        entry_id: str,
        identity: DeviceIdentity,
        route: Route,
        *,
        preference: Any = None,
        available: Callable[[], bool] | None = None,
    ) -> LocalRegistration:
        registration = LocalRegistration(
            entry_id=entry_id,
            identity=identity,
            route=route,
            preference=preference,
            available=available,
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

    def local_preference(self, identity: DeviceIdentity) -> Any:
        for registration in self.locals_by_entry.values():
            if (
                registration.identity.source == identity.source
                and normalize_identifier(registration.identity.identifier)
                == normalize_identifier(identity.identifier)
            ):
                return registration.preference
        return None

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

    Returns ``True`` when the command was handled by the router
    (local or cloud adapter, under the per-device preference).
    Returns ``False`` when there is no merged cloud device and the
    preference is not Cloud only: the caller then runs its existing
    direct local path, byte-for-byte unchanged.  Cloud only with no
    usable cloud route raises instead of silently using local.
    """
    registry = peek_registry(hass)
    if registry is None:
        return False
    merged = registry.merged_cloud_for_local(identity)
    if merged is None:
        if registry.preference_for_local(identity) is (
            ConnectionPreference.CLOUD_ONLY
        ):
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                "Cloud only is set for this device, but no verified "
                "cloud device is available; local control was not used",
            )
        return False
    coordinator, device, router = merged
    adapters = {local.route: local, Route.CLOUD: cloud_adapter(coordinator, device)}
    await router.async_execute(command, adapters)
    return True
