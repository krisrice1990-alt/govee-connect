"""Cloud-lane coordinator: Govee Developer API, local wins, unified routing.

One verified device, one entity set: when a cloud account device is
verified-identical to a local device (``routing.same_device`` -- a LAN
device id read from the device itself, or an explicit user-confirmed
link; look-alike BLE MACs never merge), its cloud entities are
suppressed and the single local entity set routes commands through
``UnifiedDeviceRouter`` to the local or cloud adapter per operation,
under that device's connection preference:

* ``automatic`` -- local preferred; cloud backup only when the user
  enabled cloud fallback (configuring an API key alone never turns
  cloud into a command path);
* ``local_only`` -- cloud device-control commands for that device are
  prohibited, and a merged device is not cloud-polled either (local
  state is authoritative).  A cloud-*only* device under Local only
  still polls read-only so its entity can show state, but control is
  refused; remove the cloud entry to stop all cloud traffic;
* ``cloud_only`` -- cloud control for *that device only*; other
  devices keep their own setting.  Local is never used as a silent
  fallback for that device.

Preferences are per device (``device_connection_preferences`` in the
cloud entry options, or the local entry's own preference), inheriting
the cloud entry's global ``connection_preference`` -- which is what
existing entries already store, so migration changes no entity or
device unique IDs.  Cloud-only devices keep their existing cloud
entities and IDs; local-only devices are untouched.

State polls merge through ``routing.merge_state`` (via the router's
provenance store), so a delayed stale cloud poll never overwrites a
newer confirmed local result.

Unmerged look-alike duplicates keep the previous local-wins behaviour:
skipped unless cloud fallback is enabled, in which case a separately
labelled cloud fallback entity is created.  That labelled entity is an
explicit target; automatic failover happens only for merged devices.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .cloud_api import (
    Capability,
    CloudApiError,
    CloudAuthError,
    CloudDevice,
    CloudRateLimitError,
    GoveeCloudClient,
    backoff_seconds,
    poll_interval_seconds,
    rgb_tuple_to_int,
)
from .const import CONF_API_KEY, CONF_CLOUD_FALLBACK, CONF_CONNECTION_PREFERENCE, DOMAIN
from .routing import (
    DEVICE_PREFERENCES_OPTION,
    VERIFIED_LINKS_OPTION,
    CommandOutcome,
    ConnectionPreference,
    DeviceIdentity,
    PreSendError,
    Route,
    RouteCommandError,
    RoutedCommand,
    UnifiedDeviceRouter,
    cloud_identity,
    cloud_control_permitted,
    identity_key,
    local_identity,
    normalize_identifier,
    parse_device_preferences,
    parse_preference,
    parse_verified_links,
    resolve_device_preference,
    same_device,
)
from .transport_label import (
    TRANSPORT_CLOUD_FALLBACK,
    TRANSPORT_CLOUD_MERGED,
    local_device_ids,
    reconcile_cloud_devices,
    transport_label,
)
from .unified_routing import peek_registry

_LOGGER = logging.getLogger(__name__)

# How often the account device list is re-fetched (rate-limit aware).
DISCOVERY_REFRESH_SECONDS = 900.0

# Local appliance control keys -> candidate cloud capability instances.
# A command is only supported via cloud when the account device
# actually reports that capability; nothing is guessed.
_CLOUD_INSTANCE_ALIASES: dict[str, tuple[str, ...]] = {
    "power": ("powerSwitch",),
    "target_temperature": ("targetTemperature",),
    "constant_temperature": ("targetTemperature",),
    "kettle_temperature": ("targetTemperature",),
    "auto_humidity": ("targetHumidity",),
    "target_humidity": ("targetHumidity",),
    "shake": ("oscillationToggle",),
    "oscillation": ("oscillationToggle",),
    "child_lock": ("childLock",),
    "gear": ("gear",),
    "mode": ("workMode",),
}


class _PreSendHomeAssistantError(HomeAssistantError, PreSendError):
    """Policy refusal raised before any cloud request is sent (R7).

    Still a HomeAssistantError for the UI, and a PreSendError so the
    router can prove the command was definitely not sent -- by the
    typed marker, not by exception type/text guessing.
    """


def classify_cloud_exception(err: BaseException) -> CommandOutcome:
    """Classify a cloud control failure for safe-fallback decisions.

    Auth/rate-limit/HTTP error responses mean Govee answered and did
    not apply the command: rejected.  A network failure (the client
    wraps it with the original error as ``__cause__``) is uncertain:
    the request may have reached Govee and only the reply was lost.
    A typed pre-send refusal is definitely-not-sent.  Nothing is
    classified from message text (R7).
    """
    if isinstance(err, RouteCommandError):
        return err.outcome
    if isinstance(err, PreSendError):
        return CommandOutcome.DEFINITELY_NOT_SENT
    if isinstance(err, (CloudAuthError, CloudRateLimitError)):
        return CommandOutcome.REJECTED
    if isinstance(err, CloudApiError):
        # cloud_api raises HTTP/code errors with no cause (Govee
        # responded: rejected) and wraps network errors with the
        # transport error as __cause__ (uncertain).
        if err.__cause__ is not None:
            return CommandOutcome.UNCERTAIN
        return CommandOutcome.REJECTED
    return CommandOutcome.UNCERTAIN


class GoveeCloudCoordinator(DataUpdateCoordinator[dict[str, CloudDevice]]):
    """Polls cloud device state inside the published rate limits."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="Govee Connect cloud",
            update_interval=timedelta(seconds=120),
        )
        self.entry = entry
        self.client = GoveeCloudClient(async_get_clientsession(hass), entry.data[CONF_API_KEY])
        # Cloud entities to create (cloud-only + labelled fallback).
        self.devices: dict[str, CloudDevice] = {}
        # Verified-identical to a local device: no cloud entities, the
        # local entity set routes commands here when permitted.
        self.merged_devices: dict[str, CloudDevice] = {}
        self._merged_local: dict[str, DeviceIdentity] = {}
        # Every verified local identity for a merged device (R5): a
        # device can be merged via its LAN id and via a user-confirmed
        # Bluetooth link at the same time.
        self._merged_locals: dict[str, list[DeviceIdentity]] = {}
        self._merged_reason: dict[str, str] = {}
        self.skipped_local_duplicates: list[dict[str, Any]] = []
        self._rate_limit_attempts = 0
        self._backoff_until = 0.0
        self._discovered = False
        self._account_devices: list[CloudDevice] = []
        self._last_partition_key: Any = None
        self._last_discovery = 0.0
        self._new_device_callbacks: list[Callable[[list[CloudDevice]], None]] = []
        self.last_command_route: str | None = None
        self.last_route_reason: str | None = None
        # Routers are shared with the registry so local entities,
        # diagnostics and this coordinator see one live routing state.
        self._routers: dict[str, UnifiedDeviceRouter] = {}

    @property
    def account_devices(self) -> list[CloudDevice]:
        """Every account device, merged or not (options-flow picker)."""
        return list(self._account_devices)

    # -- preferences ---------------------------------------------------------
    @property
    def cloud_fallback_enabled(self) -> bool:
        return bool(self.entry.options.get(CONF_CLOUD_FALLBACK, False))

    @property
    def connection_preference(self) -> ConnectionPreference:
        """Global stored preference; missing (old entries) = automatic."""
        return parse_preference(self.entry.options.get(CONF_CONNECTION_PREFERENCE))

    @property
    def device_preferences(self) -> dict[str, ConnectionPreference]:
        return parse_device_preferences(
            self.entry.options.get(DEVICE_PREFERENCES_OPTION)
        )

    @property
    def verified_links(self) -> dict[str, str]:
        return parse_verified_links(self.entry.options.get(VERIFIED_LINKS_OPTION))

    def preference_for(self, device: CloudDevice) -> ConnectionPreference:
        """One device's preference (per-device, else inherited global)."""
        local_preference = None
        registry = peek_registry(self.hass)
        if registry is not None:
            for local in self._merged_locals.get(
                device.device,
                [self._merged_local[device.device]]
                if device.device in self._merged_local
                else [],
            ):
                local_preference = registry.local_preference(local)
                if local_preference is not None:
                    break
        return resolve_device_preference(
            device_key=device.device,
            device_preferences=self.device_preferences,
            entry_preference=self.entry.options.get(CONF_CONNECTION_PREFERENCE),
            local_preference=local_preference,
        )

    @property
    def effective_cloud_fallback(self) -> bool:
        """Whether labelled cloud copies of local devices are created.

        ``cloud_only`` is explicit cloud use, so local-wins hiding is
        off for unmerged devices.  ``local_only`` never creates cloud
        control copies.  ``automatic`` follows the fallback toggle.
        Merged devices are never copies either way: one entity set.
        """
        preference = self.connection_preference
        if preference is ConnectionPreference.CLOUD_ONLY:
            return True
        if preference is ConnectionPreference.LOCAL_ONLY:
            return False
        return self.cloud_fallback_enabled

    def _fallback_for(self, device: CloudDevice) -> bool:
        preference = self.preference_for(device)
        if preference is ConnectionPreference.CLOUD_ONLY:
            return True
        if preference is ConnectionPreference.LOCAL_ONLY:
            return False
        return self.cloud_fallback_enabled

    def cloud_control_allowed_for(self, device: CloudDevice) -> bool:
        """Whether a cloud control command may be sent to this device."""
        preference = self.preference_for(device)
        if device.device in self.merged_devices:
            # Merged: Automatic backup requires the fallback opt-in.
            return cloud_control_permitted(
                preference,
                cloud_configured=True,
                cloud_backup_enabled=self.cloud_fallback_enabled,
            )
        # Cloud-only / labelled fallback entities are explicit targets.
        return cloud_control_permitted(
            preference, cloud_configured=True, cloud_backup_enabled=True
        )

    @property
    def cloud_control_allowed(self) -> bool:
        """Global view kept for diagnostics/back-compat."""
        return self.connection_preference is not ConnectionPreference.LOCAL_ONLY

    # -- routers / identity ----------------------------------------------------
    def router_for(self, device: CloudDevice) -> UnifiedDeviceRouter:
        key = identity_key(cloud_identity(device.device, device.sku))
        registry = peek_registry(self.hass)
        router = (
            registry.router_for(key)
            if registry is not None
            else self._routers.setdefault(key, UnifiedDeviceRouter(key=key))
        )
        self._routers[key] = router
        router.preference = self.preference_for(device)
        router.cloud_configured = True
        router.cloud_backup_enabled = (
            self.cloud_fallback_enabled
            if device.device in self.merged_devices
            else True
        )
        router.merged = device.device in self.merged_devices
        router.identity_reason = self._merged_reason.get(device.device)
        return router

    def merged_for_local(
        self, identity: DeviceIdentity
    ) -> tuple[CloudDevice, UnifiedDeviceRouter] | None:
        for device_id, locals_ in self._merged_locals.items():
            for local in locals_:
                if (
                    local.source == identity.source
                    and normalize_identifier(local.identifier)
                    == normalize_identifier(identity.identifier)
                ):
                    device = self.merged_devices[device_id]
                    return device, self.router_for(device)
        return None

    def _local_entries(self) -> list[dict[str, Any]]:
        entries = []
        for entry in self.hass.config_entries.async_entries(DOMAIN):
            if entry.entry_id == self.entry.entry_id:
                continue
            entries.append(
                {
                    "unique_id": entry.unique_id,
                    "data": dict(entry.data),
                    "options": dict(entry.options),
                }
            )
        return entries

    def _compute_merged(
        self, local_entries: list[dict[str, Any]]
    ) -> dict[str, list[tuple[DeviceIdentity, str]]]:
        """Verified-identical cloud->local matches, and nothing else.

        Every verified local identity is kept (R5), not just the
        first: LAN-verified and user-linked Bluetooth identities for
        one physical device both merge.
        """
        links = self.verified_links
        locals_: list[tuple[str | None, DeviceIdentity]] = []
        for entry in local_entries:
            identity = local_identity(entry.get("unique_id"), entry.get("data"))
            if identity is not None:
                locals_.append((entry.get("unique_id"), identity))
        merged: dict[str, list[tuple[DeviceIdentity, str]]] = {}
        for device in self._account_devices:
            cloud = cloud_identity(device.device, device.sku)
            linked_unique_id = links.get(normalize_identifier(device.device))
            for unique_id, local in locals_:
                mappings: list[list[tuple[str, str]]] = []
                if linked_unique_id is not None and unique_id == linked_unique_id:
                    mappings.append(
                        [
                            ("cloud", device.device),
                            (local.source, local.identifier),
                        ]
                    )
                decision = same_device(local, cloud, explicit_mappings=mappings)
                if decision.same_device and decision.verified:
                    merged.setdefault(device.device, []).append(
                        (local, decision.reason)
                    )
        return merged

    def routing_diagnostics(self) -> dict[str, Any]:
        """Live active route / fallback reason / preference, secret-free."""
        preference = self.connection_preference
        devices = []
        for device in [*self.devices.values(), *self.merged_devices.values()]:
            router = self.router_for(device)
            diag = router.diagnostics()
            diag["sku"] = device.sku
            diag["transport"] = transport_label(device.transport)
            diag["online"] = device.online
            diag["cloud_control_allowed"] = self.cloud_control_allowed_for(device)
            devices.append(diag)
        return {
            "connection_preference": preference.value,
            "active_route": self.last_command_route,
            "route_reason": self.last_route_reason,
            "fallback_reason": next(
                (d["fallback_reason"] for d in devices if d["fallback_reason"]),
                None,
            ),
            "cloud_control_allowed": self.cloud_control_allowed,
            "cloud_fallback_enabled": self.cloud_fallback_enabled,
            "merged_device_count": len(self.merged_devices),
            "devices": devices,
        }

    def async_note_confirmed_state(
        self,
        device_id: str,
        instance: str,
        value: Any,
        *,
        observed_at: float,
        source: Route = Route.LAN,
    ) -> None:
        """Record a confirmed state so stale cloud polls cannot undo it."""
        device = self.merged_devices.get(device_id) or self.devices.get(device_id)
        if device is None:
            return
        result = self.router_for(device).note_state(
            instance, value, observed_at=observed_at, source=source, confirmed=True
        )
        if result.accepted_incoming:
            device.state[instance] = value

    def device_info(self, device: CloudDevice) -> dr.DeviceInfo:
        return dr.DeviceInfo(
            identifiers={(DOMAIN, f"cloud:{device.device}")},
            name=device.name,
            manufacturer="Govee",
            model=f"{device.sku} — {transport_label(device.transport)}",
            model_id=device.sku,
        )

    def register_new_device_callback(
        self, callback: Callable[[list[CloudDevice]], None]
    ) -> None:
        """Register a platform callback for devices appearing later."""
        self._new_device_callbacks.append(callback)

    # -- partition -------------------------------------------------------------
    def _partition_key(self, local_entries: list[dict[str, Any]]) -> Any:
        return (
            tuple(sorted(local_device_ids(local_entries))),
            tuple(
                sorted(
                    (str(e.get("unique_id")), str(e["options"].get(CONF_CONNECTION_PREFERENCE)))
                    for e in local_entries
                )
            ),
            self.effective_cloud_fallback,
            self.connection_preference,
            tuple(sorted((k, v.value) for k, v in self.device_preferences.items())),
            tuple(sorted(self.verified_links.items())),
            tuple(sorted(d.device for d in self._account_devices)),
        )

    def _apply_partition(self) -> None:
        local_entries = self._local_entries()
        self._last_partition_key = self._partition_key(local_entries)
        merged = self._compute_merged(local_entries)
        self._merged_locals = {
            device_id: [local for local, _r in matches]
            for device_id, matches in merged.items()
        }
        self._merged_local = {
            device_id: matches[0][0] for device_id, matches in merged.items()
        }
        self._merged_reason = {
            device_id: matches[0][1] for device_id, matches in merged.items()
        }
        local_ids = local_device_ids(local_entries)
        create, skipped, added, removed = reconcile_cloud_devices(
            [
                {"device": d.device, "sku": d.sku, "name": d.name}
                for d in self._account_devices
            ],
            local_ids,
            cloud_fallback_enabled=False,
            current_ids=self.devices.keys(),
            verified_merged_ids=merged.keys(),
        )
        by_id = {d.device: d for d in self._account_devices}
        # Per-device fallback: an unmerged look-alike duplicate gets a
        # labelled cloud copy only when that device's preference/toggle
        # allows it; merged devices never get a copy.
        still_skipped: list[dict[str, Any]] = []
        for item in skipped:
            device = by_id[item["device"]]
            if item.get("merged"):
                still_skipped.append(item)
            elif self._fallback_for(device):
                item = dict(item)
                item["transport"] = TRANSPORT_CLOUD_FALLBACK
                create.append(item)
            else:
                still_skipped.append(item)
        create_ids = {item["device"]: item["transport"] for item in create}
        added = [device_id for device_id in create_ids if device_id not in self.devices]
        removed = sorted(set(self.devices) - set(create_ids))
        self.skipped_local_duplicates = still_skipped
        new_devices: dict[str, CloudDevice] = {}
        for device_id, transport in create_ids.items():
            device = self.devices.get(device_id) or by_id[device_id]
            device.transport = transport
            new_devices[device_id] = device
        self.devices = new_devices
        merged_devices: dict[str, CloudDevice] = {}
        for device_id in merged:
            device = self.merged_devices.get(device_id) or by_id[device_id]
            device.transport = TRANSPORT_CLOUD_MERGED
            merged_devices[device_id] = device
        self.merged_devices = merged_devices
        for device in [*self.devices.values(), *self.merged_devices.values()]:
            self.router_for(device)
        self._migrate_local_state_into_merged()
        if removed:
            _LOGGER.info(
                "%d cloud device(s) no longer get separate cloud entities "
                "(merged into the local device, local wins, or left the "
                "account); any existing cloud entities become unavailable",
                len(removed),
            )
        if merged_devices:
            _LOGGER.info(
                "%d cloud device(s) verified-identical to a local device; "
                "merged into the local entity set with routed commands",
                len(merged_devices),
            )
        poll_count = len(self.devices) + len(
            [
                d
                for d in self.merged_devices.values()
                if self.preference_for(d) is not ConnectionPreference.LOCAL_ONLY
            ]
        )
        self.update_interval = timedelta(seconds=poll_interval_seconds(poll_count))
        if added:
            added_devices = [self.devices[device_id] for device_id in added]
            for callback in self._new_device_callbacks:
                callback(added_devices)

    def _migrate_local_state_into_merged(self) -> None:
        """Move pre-merge local reports into the merged projection.

        Local entities may note reports before the cloud merge is
        known (restart order); those land on the local identity's
        router.  Once merged, the retained entity reads the merged
        router, so the observations move with their original
        provenance/timestamps and merge rules decide what wins.
        """
        registry = peek_registry(self.hass)
        if registry is None:
            return
        for device_id, locals_ in self._merged_locals.items():
            device = self.merged_devices.get(device_id)
            if device is None:
                continue
            merged_router = self.router_for(device)
            for local in locals_:
                local_router = registry.routers.get(identity_key(local))
                if local_router is None or local_router is merged_router:
                    continue
                for instance, observation in list(local_router.state.items()):
                    merged_router.note_state(
                        instance,
                        observation.value,
                        observed_at=observation.observed_at,
                        source=observation.source,
                        confirmed=observation.confirmed,
                        expectation=observation.expectation,
                    )
                local_router.state.clear()

    def repartition(self) -> None:
        """Re-run merge/local-wins partition (local entry added/removed)."""
        if self._discovered:
            self._apply_partition()

    async def async_discover(self) -> None:
        """Fetch the account device list and apply local-wins/merge partition."""
        try:
            found = await self.client.async_get_devices()
        except CloudAuthError as err:
            raise ConfigEntryAuthFailed("Govee API key was rejected") from err
        # Preserve state/objects for retained devices across rediscovery.
        existing = {**self.devices, **self.merged_devices}
        self._account_devices = [existing.get(d.device, d) for d in found]
        for fresh, kept in zip(found, self._account_devices):
            if kept is not fresh:
                kept.capabilities = fresh.capabilities
                kept.name = fresh.name
                kept.sku = fresh.sku
        self._discovered = True
        self._last_discovery = time.monotonic()
        self._apply_partition()

    async def _async_update_data(self) -> dict[str, CloudDevice]:
        if time.monotonic() < self._backoff_until:
            raise UpdateFailed("Govee cloud rate limit backoff in effect")
        try:
            if not self._discovered:
                await self.async_discover()
            elif self._partition_key(self._local_entries()) != self._last_partition_key:
                self._apply_partition()
            elif time.monotonic() - self._last_discovery >= DISCOVERY_REFRESH_SECONDS:
                await self.async_discover()
            for device in [*self.devices.values(), *self.merged_devices.values()]:
                if (
                    device.device in self.merged_devices
                    and self.preference_for(device) is ConnectionPreference.LOCAL_ONLY
                ):
                    # Local only merged device: no cloud control and no
                    # cloud polling; local state is authoritative.
                    continue
                requested_at = time.time()
                values, online = await self.client.async_get_state(device)
                if values:
                    router = self.router_for(device)
                    for instance, value in values.items():
                        result = router.note_state(
                            instance,
                            value,
                            observed_at=requested_at,
                            source=Route.CLOUD,
                            confirmed=False,
                        )
                        if result.accepted_incoming:
                            device.state[instance] = value
                if online is not None:
                    device.online = online
        except CloudAuthError as err:
            raise ConfigEntryAuthFailed("Govee API key was rejected") from err
        except CloudRateLimitError as err:
            self._rate_limit_attempts += 1
            wait = backoff_seconds(self._rate_limit_attempts, err.retry_after)
            self._backoff_until = time.monotonic() + wait
            raise UpdateFailed(f"Govee cloud rate limit; backing off {wait:.0f}s") from err
        except CloudApiError as err:
            raise UpdateFailed(str(err)) from err
        self._rate_limit_attempts = 0
        return self.devices

    # -- control ---------------------------------------------------------------
    async def async_control(self, device: CloudDevice, capability: Capability, value: Any) -> None:
        if not self.cloud_control_allowed_for(device):
            self.last_command_route = "none"
            preference = self.preference_for(device)
            self.last_route_reason = (
                "Local only: cloud device control is prohibited"
                if preference is ConnectionPreference.LOCAL_ONLY
                else "Automatic: cloud backup is not enabled for this device"
            )
            _LOGGER.warning("Cloud control blocked by connection preference")
            raise _PreSendHomeAssistantError(
                "Cloud device control is disabled by the connection "
                "preference for this device"
            )
        self.last_command_route = "cloud"
        self.last_route_reason = (
            "Cloud only: cloud control selected explicitly for this device"
            if self.preference_for(device) is ConnectionPreference.CLOUD_ONLY
            else "Cloud backup: local route unavailable or unsupported"
            if device.device in self.merged_devices
            else "Automatic: cloud entity is an explicit target"
        )
        try:
            await self.client.async_control(device, capability, value)
        except CloudAuthError as err:
            raise ConfigEntryAuthFailed("Govee API key was rejected") from err
        device.state[capability.instance] = value
        # HTTP success is acceptance by Govee's cloud, not device
        # confirmation: an explicitly unconfirmed expectation (R3),
        # which a later cloud poll or local report reconciles.
        self.router_for(device).note_state(
            capability.instance,
            value,
            observed_at=time.time(),
            source=Route.CLOUD,
            confirmed=False,
            expectation=True,
        )
        self.async_set_updated_data(self.devices)

    def _command_capabilities(
        self, device: CloudDevice, command: RoutedCommand
    ) -> list[tuple[Capability, Any]] | None:
        """Map a routed command to cloud capability writes, or None."""
        writes: list[tuple[Capability, Any]] = []

        def need(instance: str, value: Any) -> bool:
            capability = device.capability(instance)
            if capability is None:
                return False
            writes.append((capability, value))
            return True

        if command.power is not None and not need("powerSwitch", 1 if command.power else 0):
            return None
        if command.brightness_pct is not None and not need(
            "brightness", max(1, min(100, int(command.brightness_pct)))
        ):
            return None
        if command.rgb is not None and not need("colorRgb", rgb_tuple_to_int(command.rgb)):
            return None
        if command.kelvin is not None and not need(
            "colorTemperatureK", int(command.kelvin)
        ):
            return None
        if command.effect is not None:
            scene = device.capability("lightScene") or device.capability("workMode")
            if scene is None or command.effect not in scene.option_names:
                return None
            writes.append((scene, scene.option_value(command.effect)))
        if command.instance is not None:
            candidates = _CLOUD_INSTANCE_ALIASES.get(
                command.instance, (command.instance,)
            )
            capability = next(
                (device.capability(name) for name in candidates if device.capability(name)),
                None,
            )
            if capability is None:
                return None
            writes.append((capability, command.value))
        return writes or None

    def cloud_supports(self, device: CloudDevice, command: RoutedCommand) -> bool:
        return self._command_capabilities(device, command) is not None

    async def async_execute_cloud_command(
        self, device: CloudDevice, command: RoutedCommand
    ) -> CommandOutcome:
        """Cloud adapter: classified outcome, preference enforced."""
        writes = self._command_capabilities(device, command)
        if writes is None:
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                "Cloud device does not report a capability for this operation",
            )
        for capability, value in writes:
            try:
                await self.async_control(device, capability, value)
            except Exception as err:  # noqa: BLE001 - classified for the router
                raise RouteCommandError(
                    classify_cloud_exception(err), str(err) or type(err).__name__
                ) from err
        # Govee's cloud accepted the request; the device itself has
        # not acknowledged anything (R3).
        return CommandOutcome.SENT_UNCONFIRMED
