"""Cloud-lane coordinator: Govee Developer API, local wins, unified routing.

One verified device, one entity set: when a cloud account device is
verified-identical to a local device (``routing.same_device`` -- a LAN
device id read from the device itself, or an explicit user-confirmed
link; look-alike BLE MACs never merge), its cloud entities are
suppressed and the single local entity set routes commands through
``UnifiedDeviceRouter`` to the local or cloud adapter per operation,
under that device's connection preference:

* ``automatic`` (default, local first) -- local preferred; when cloud
  credentials are configured, cloud is the backup with no second
  fallback toggle.  Without credentials it is purely local.  Legacy
  entries that had the old fallback toggle off keep backup off until
  the user explicitly saves the cloud options (conservative
  migration; never silently broadened);
* ``local_only`` -- a bounded, read-only cloud discovery phase at
  startup/reload only (when credentials are configured), then zero
  cloud control, state polling, scene/metadata downloads or periodic
  inventory refresh for Local-only devices, on every path.  A
  cloud-only device discovered at startup is honestly unavailable
  for control, never silently cloud-controlled.  Discovery failure
  does not break local entries;
* ``cloud_only`` -- advanced compatibility override: cloud control
  for *that device only*; other devices keep their own setting.
  Local is never used as a silent fallback for that device.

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
skipped unless cloud backup is resolved on, in which case a separately
labelled cloud fallback entity is created.  That labelled entity is an
explicit target; automatic failover happens only for merged devices.
"""

from __future__ import annotations

import asyncio
import logging
import math
import re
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
    segmented_write_value_ok,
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
from .const import CONF_API_KEY, CONF_CONNECTION_PREFERENCE, DOMAIN
from .routing import (
    DEVICE_PREFERENCES_OPTION,
    VERIFIED_LINKS_OPTION,
    CommandKind,
    CommandOutcome,
    ConnectionPreference,
    DeviceIdentity,
    PreSendError,
    Route,
    RouteCommandError,
    RoutedCommand,
    UnifiedDeviceRouter,
    automatic_backup_migration_restricted,
    cloud_identity,
    cloud_control_permitted,
    cloud_traffic_permitted,
    resolve_cloud_backup_enabled,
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
from .unified_routing import (
    COLOR_DOMAIN_BY_INSTANCE,
    COLOR_DOMAIN_INSTANCE,
    SCENE_INSTANCES,
    active_color_domain,
    active_light_mode,
    note_light_mode,
    peek_registry,
    retire_superseded_mode_expectation,
)

_LOGGER = logging.getLogger(__name__)

# How often the account device list is re-fetched (rate-limit aware).
DISCOVERY_REFRESH_SECONDS = 900.0

# Bounded Local-only startup discovery: one read-only inventory phase
# per startup/reload, closed on success, error, timeout or
# cancellation, and never reopened by commands or refreshes.
STARTUP_DISCOVERY_TIMEOUT_SECONDS = 30.0

# Local appliance control keys -> candidate cloud capability instances.
# A command is only supported via cloud when the account device
# actually reports that capability; nothing is guessed.
# Only aliases a real local producer emits.  In particular the
# constant-temperature *switch* instance is not aliased to
# targetTemperature: writing 0/1 there would set a temperature,
# not toggle constant-temperature mode.  (The number entity's
# projection instance is already "target_temperature".)
_CLOUD_INSTANCE_ALIASES: dict[str, tuple[str, ...]] = {
    "target_temperature": ("targetTemperature",),
    "kettle_temperature": ("targetTemperature",),
    "auto_humidity": ("targetHumidity",),
    "shake": ("oscillationToggle",),
    "child_lock": ("childLock",),
    "gear": ("gear",),
    "mode": ("workMode",),
}

# Exact operation grammar the cloud adapter implements (S1 adapter
# contract).  Every RoutedCommand producer in the integration is
# listed; an operation/kind/shape outside this whitelist is not
# claimed, however plausible its instance looks, because the cloud
# executor would otherwise send a different action than the
# expectation it records.  ``cloud_<instance>`` commands come from
# the cloud entities themselves and are validated against the
# reported capability of exactly that instance.
_BOOLEAN_CONTROLS = frozenset(
    {
        "gradual",
        "limit",
        "power_off_memory",
        "panel_enabled",
        "ring_enabled",
        "left_bar_enabled",
        "right_bar_enabled",
        "low_blue_light",
    }
)
# Appliance number key -> (projection instance, kind, min, max, step),
# mirroring appliance_control_entities._NUMBER_SPECS and its kind
# rules; the cloud write must additionally satisfy the reported
# capability's range/options/type.
_APPLIANCE_NUMBERS: dict[str, tuple[str, CommandKind, float, float, float]] = {
    "gear": ("gear", CommandKind.ABSOLUTE, 0, 255, 1),
    "auto_humidity": ("auto_humidity", CommandKind.ABSOLUTE, 0, 100, 1),
    "constant_temperature": (
        "target_temperature", CommandKind.HEATING, 0, 300, 0.5,
    ),
    "shake_speed": ("shake_speed", CommandKind.ABSOLUTE, 1, 3, 1),
    "shake_angle": ("shake_angle", CommandKind.ABSOLUTE, 30, 180, 1),
    "timer_hour": ("timer_hour", CommandKind.TIMER, 0, 23, 1),
    "timer_minute": ("timer_minute", CommandKind.TIMER, 0, 59, 1),
    "delay_minutes": ("delay_minutes", CommandKind.TIMER, 0, 1440, 1),
    "keep_warm_minutes": (
        "keep_warm_minutes", CommandKind.TIMER, 0, 1440, 1,
    ),
    "kettle_temperature": (
        "kettle_temperature", CommandKind.HEATING, 0, 100, 1,
    ),
    "ice_size": ("ice_size", CommandKind.ABSOLUTE, 0, 255, 1),
}
_APPLIANCE_SWITCHES = frozenset(
    {
        "child_lock",
        "shake",
        "constant_temperature",
        "timer",
        "delay_start",
        "keep_warm",
    }
)
# Capability type suffixes that are writable at all.  Property/event
# capabilities are read-only observations; unknown suffixes are
# never guessed at.
_WRITABLE_SUFFIXES = frozenset(
    {"on_off", "toggle", "range", "mode", "dynamic_scene", "color_setting",
     "segment_color_setting"}
)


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
        self._startup_discovery_open = True
        self.startup_discovery_status = "pending"
        self.startup_discovery_error: str | None = None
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
    def cloud_backup_enabled(self) -> bool:
        """Automatic cloud backup, resolved with conservative migration."""
        return resolve_cloud_backup_enabled(self.entry.options)

    @property
    def cloud_fallback_enabled(self) -> bool:
        """Back-compat alias: resolved Automatic cloud backup."""
        return self.cloud_backup_enabled

    @property
    def automatic_backup_migration_restricted(self) -> bool:
        return automatic_backup_migration_restricted(self.entry.options)

    @property
    def startup_discovery_open(self) -> bool:
        return self._startup_discovery_open

    def _periodic_cloud_reads_allowed(self) -> bool:
        """Periodic inventory/state reads may run at all.

        False when every known account device resolves to Local
        only: after the bounded startup discovery phase there is
        zero periodic cloud traffic.  Per-device preference wins
        over the entry-global one (resolve_device_preference), so a
        Cloud-only/Automatic override under a Local-only entry is
        still polled -- control already honoured the override, and
        polling must not silently disagree.  In a mixed entry,
        reads serve the non-Local-only devices only; Local-only
        devices are individually skipped everywhere.  Before any
        account device is known, the global preference decides.
        """
        if self._account_devices:
            return any(
                self.preference_for(d) is not ConnectionPreference.LOCAL_ONLY
                for d in self._account_devices
            )
        return self.connection_preference is not ConnectionPreference.LOCAL_ONLY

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
        control copies.  ``automatic`` follows resolved cloud backup.
        Merged devices are never copies either way: one entity set.
        """
        preference = self.connection_preference
        if preference is ConnectionPreference.CLOUD_ONLY:
            return True
        if preference is ConnectionPreference.LOCAL_ONLY:
            return False
        return self.cloud_backup_enabled

    def _fallback_for(self, device: CloudDevice) -> bool:
        preference = self.preference_for(device)
        if preference is ConnectionPreference.CLOUD_ONLY:
            return True
        if preference is ConnectionPreference.LOCAL_ONLY:
            return False
        return self.cloud_backup_enabled

    def cloud_control_allowed_for(self, device: CloudDevice) -> bool:
        """Whether a cloud control command may be sent to this device."""
        preference = self.preference_for(device)
        if device.device in self.merged_devices:
            # Merged: Automatic backup requires resolved backup (new
            # entries: Automatic itself; legacy: old toggle until confirmed).
            return cloud_control_permitted(
                preference,
                cloud_configured=True,
                cloud_backup_enabled=self.cloud_backup_enabled,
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
            self.cloud_backup_enabled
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
            "cloud_backup_enabled": self.cloud_backup_enabled,
            "cloud_fallback_enabled": self.cloud_backup_enabled,
            "automatic_backup_migration_restricted": (
                self.automatic_backup_migration_restricted
            ),
            "startup_discovery": {
                "status": self.startup_discovery_status,
                "gate_open": self._startup_discovery_open,
                "error": self.startup_discovery_error,
            },
            "periodic_cloud_reads_allowed": self._periodic_cloud_reads_allowed(),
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
        if callback not in self._new_device_callbacks:
            self._new_device_callbacks.append(callback)

    def unregister_new_device_callback(
        self, callback: Callable[[list[CloudDevice]], None]
    ) -> None:
        """Remove a platform callback (M7 lifecycle: no stacking)."""
        if callback in self._new_device_callbacks:
            self._new_device_callbacks.remove(callback)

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
        poll_count = len(
            [
                d
                for d in [*self.devices.values(), *self.merged_devices.values()]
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
                        report_generation=observation.report_generation,
                        command_generation=observation.command_generation,
                    )
                merged_router.command_generation = max(
                    merged_router.command_generation,
                    local_router.command_generation,
                )
                local_router.state.clear()

    def repartition(self) -> None:
        """Re-run merge/local-wins partition (local entry added/removed)."""
        registry = peek_registry(self.hass)
        if registry is not None and registry.cloud_coordinator is not self:
            return  # unloaded/unregistered: do not resurrect routing (M7)
        if self._discovered:
            self._apply_partition()

    async def async_discover(self) -> None:
        """Fetch the account device list and apply local-wins/merge partition.

        The first call after construction is the bounded startup
        discovery phase: read-only inventory only, time-bounded, and
        the gate closes on success, error, timeout or cancellation.
        Under Local only a startup discovery failure (auth, rate
        limit, offline, timeout) is recorded and swallowed so local
        entries keep loading and controlling; no retry task is left
        behind.  Later calls are periodic inventory refresh and are
        refused (zero cloud traffic) when every device is Local only.
        """
        startup = self._startup_discovery_open and not self._discovered
        if not startup and not self._periodic_cloud_reads_allowed():
            return
        if startup and not cloud_traffic_permitted(
            self.connection_preference,
            "discovery",
            startup_discovery_open=self._startup_discovery_open,
        ):
            self._startup_discovery_open = False
            self.startup_discovery_status = "skipped"
            return
        try:
            if startup:
                try:
                    found = await asyncio.wait_for(
                        self.client.async_get_devices(),
                        timeout=STARTUP_DISCOVERY_TIMEOUT_SECONDS,
                    )
                except TimeoutError as err:
                    raise CloudApiError(
                        "Govee cloud startup discovery timed out"
                    ) from err
            else:
                found = await self.client.async_get_devices()
        except asyncio.CancelledError:
            if startup:
                self.startup_discovery_status = "cancelled"
            raise
        except Exception as err:
            if startup:
                self.startup_discovery_status = "failed"
                self.startup_discovery_error = type(err).__name__
                if (
                    self.connection_preference
                    is ConnectionPreference.LOCAL_ONLY
                ):
                    _LOGGER.warning(
                        "Local-only startup cloud discovery failed (%s); "
                        "local control continues without cloud",
                        type(err).__name__,
                    )
                    return
            if isinstance(err, CloudAuthError):
                raise ConfigEntryAuthFailed(
                    "Govee API key was rejected"
                ) from err
            raise
        finally:
            if startup:
                # The gate always closes, whatever happened above.
                self._startup_discovery_open = False
        if startup:
            self.startup_discovery_status = "ok"
            self.startup_discovery_error = None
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
        if self._discovered and not self._periodic_cloud_reads_allowed():
            # Local only after startup discovery: zero periodic cloud
            # reads.  Local partition changes still apply locally.
            if self._partition_key(self._local_entries()) != self._last_partition_key:
                self._apply_partition()
            return self.devices
        if not self._discovered and not self._startup_discovery_open:
            # Startup discovery already failed/closed (Local only):
            # never reopen cloud access from a periodic refresh.
            return self.devices
        if time.monotonic() < self._backoff_until:
            raise UpdateFailed("Govee cloud rate limit backoff in effect")
        try:
            if not self._discovered:
                await self.async_discover()
            elif self._partition_key(self._local_entries()) != self._last_partition_key:
                self._apply_partition()
            elif time.monotonic() - self._last_discovery >= DISCOVERY_REFRESH_SECONDS:
                await self.async_discover()
            poll_errors: list[Exception] = []
            polled = 0
            for device in [*self.devices.values(), *self.merged_devices.values()]:
                if self.preference_for(device) is ConnectionPreference.LOCAL_ONLY:
                    # Local only: no cloud control and no cloud state
                    # polling after startup discovery, merged or not.
                    # A cloud-only device stays honestly unavailable.
                    continue
                requested_at = time.time()
                # Causality (S3): a poll requested before a command
                # carries pre-command values however late the
                # response lands; capture the generation now.
                router = self.router_for(device)
                causal_generation = router.command_generation
                try:
                    values, online = await self.client.async_get_state(device)
                except (CloudAuthError, CloudRateLimitError):
                    raise  # account-wide: handled below
                except CloudApiError as err:
                    # M5 isolation: one device's error must not fail
                    # every other device's poll or discard their state.
                    poll_errors.append(err)
                    _LOGGER.debug("Cloud state poll failed for one device: %s", err)
                    continue
                polled += 1
                if values:
                    self._note_polled_state(
                        device, router, values,
                        requested_at=requested_at,
                        causal_generation=causal_generation,
                    )
                if online is not None:
                    device.online = online
            if poll_errors and polled == 0:
                raise poll_errors[0]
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

    def _note_color_domain(
        self, router, domain, *, observed_at, expectation,
        command_generation=None,
    ) -> None:
        """Note explicit active colour-domain intent (U2).

        ``expectation=True`` is a command target the cloud accepted
        but the device has not confirmed; ``False`` is report
        evidence.  The historical value in the other domain is
        retained untouched -- only which domain is active changes.
        """
        router.note_state(
            COLOR_DOMAIN_INSTANCE,
            domain,
            observed_at=observed_at,
            source=Route.CLOUD,
            confirmed=False,
            expectation=expectation,
            command_generation=command_generation,
        )

    @staticmethod
    def _scene_instances_for(device) -> tuple[str, ...]:
        """Scene capability instances for this device (V1).

        ``workMode`` is a scene only on a light (the cloud light
        entity's scene fallback); on an appliance it is an
        operating mode and must not move scene/static intent.
        """
        instances = [i for i in SCENE_INSTANCES if i != "effect"]
        if getattr(device, "is_light", False):
            instances.append("workMode")
        return tuple(instances)

    def _note_light_mode(
        self, router, mode, *, observed_at, expectation,
        command_generation=None,
    ) -> None:
        """Note explicit active scene/static mode intent (V1).

        ``expectation=True`` is a command target the cloud
        accepted/sent but the device has not confirmed; ``False``
        is poll report evidence.  The historical scene value is
        retained untouched and no undocumented scene-off value is
        sent -- only which mode is active changes.
        """
        note_light_mode(
            router,
            mode,
            observed_at=observed_at,
            source=Route.CLOUD,
            expectation=expectation,
            command_generation=command_generation,
        )

    def _note_polled_state(
        self, device, router, values, *, requested_at, causal_generation,
    ) -> None:
        """Merge one cloud state poll, with colour-domain (U2) and
        scene/static mode (V1) care.

        A poll re-reports retained fields: both colour fields (the
        inactive one keeps its last value) and the historical
        scene.  Re-noting an unchanged colour/scene field would
        refresh its freshness and flip the active domain/mode to a
        stale retained value, so an unchanged field is only noted
        when it reconciles a pending expectation for that field.
        Intent then follows the change evidence:

        * exactly one colour field changed (and the merge accepted
          it): that colour domain is active -- this is also how an
          external app change is recognised;
        * both colour fields changed in one poll interval: their
          order is unknowable, so prior domain intent is retained
          (re-noted as report evidence) instead of flipping on a
          freshness tie; with no prior intent nothing is noted and
          the deterministic freshness tie-break applies;
        * scene/static mode likewise follows one-sided evidence
          only: a changed scene with no colour change is scene
          mode, a changed colour with no scene change is static
          mode, a confirming poll reconciles the pending mode
          expectation to a report, and evidence for both sides in
          one poll (or a first poll reporting both retained fields
          at once) leaves the prior mode -- or honest unknown --
          in place rather than guessing an order;
        * a field surfacing for the first time while the other
          side is already known is retained-value evidence, not
          proof it just became active;
        * a delayed/stale poll the merge rejects changes neither
          state, domain, nor mode: mode notes carry the poll's
          causal generation, so a pre-command poll cannot undo a
          newer command's mode expectation.
        """
        previous = dict(device.state)
        prior_domain, _obs, _basis = active_color_domain(router.state)
        prior_mode, _mobs, _mbasis = active_light_mode(router.state)
        scene_instances = self._scene_instances_for(device)
        colour_known_before = any(
            instance in previous for instance in COLOR_DOMAIN_BY_INSTANCE
        )
        scene_known_before = any(
            instance in previous for instance in scene_instances
        )
        changed: list[str] = []
        reconciled: list[str] = []
        changed_sides: set[str] = set()
        reconciled_sides: set[str] = set()
        first_sides: set[str] = set()
        for instance, value in values.items():
            is_colour = instance in COLOR_DOMAIN_BY_INSTANCE
            is_scene = instance in scene_instances
            current = router.state.get(instance)
            unchanged = (
                instance in previous
                and type(previous[instance]) is type(value)
                and previous[instance] == value
            )
            if (
                (is_colour or is_scene)
                and unchanged
                and current is not None
                and current.value == value
                and (
                    not current.expectation
                    or (
                        prior_mode is not None
                        and prior_mode != ("scene" if is_scene else "static")
                    )
                )
            ):
                # Mere re-report of a known retained value: no
                # freshness refresh, no domain/mode flip (U2/V1).
                # This includes re-reporting a field whose command
                # expectation a newer opposite-mode command already
                # superseded (scene expectation after a static
                # command): reconciling it would refresh opposing
                # freshness and resurrect the historical mode.
                continue
            if (
                (is_colour or is_scene)
                and instance not in previous
                and current is None
                and (
                    (is_colour and (colour_known_before or scene_known_before))
                    or (is_scene and (scene_known_before or colour_known_before))
                )
            ):
                # A field surfacing for the first time while the
                # other domain/mode side is already known is
                # retained-value evidence, not proof it just became
                # active: record the historical value without
                # refreshing freshness or flipping intent.  A later
                # change to it is change evidence and does flip.
                # (Both sides surfacing together in a first poll
                # fall through and are noted at the same timestamp,
                # which resolves to honest unknown mode.)
                # No translated projection either: noting the
                # historical effect name now would refresh scene
                # freshness and could flip the resolved mode.
                device.state[instance] = value
                continue
            result = router.note_state(
                instance,
                value,
                observed_at=requested_at,
                source=Route.CLOUD,
                confirmed=False,
                command_generation=causal_generation,
            )
            if result.accepted_incoming:
                device.state[instance] = value
                if is_colour or is_scene:
                    side = "scene" if is_scene else "static"
                    if instance in previous and not unchanged:
                        changed_sides.add(side)
                        if is_colour:
                            changed.append(instance)
                    elif (
                        current is not None
                        and current.expectation
                        and current.value == value
                    ):
                        reconciled_sides.add(side)
                        if is_colour:
                            reconciled.append(instance)
                    elif instance not in previous:
                        # First appearance with the other side not
                        # previously known (handled above otherwise):
                        # sole-side evidence, or both sides at once
                        # in a first poll, which cancels to unknown.
                        first_sides.add(side)
                self._note_translated_projection(
                    device, router, instance, value,
                    observed_at=requested_at,
                    command_generation=causal_generation,
                )
        if len(changed) == 1:
            self._note_color_domain(
                router,
                COLOR_DOMAIN_BY_INSTANCE[changed[0]],
                observed_at=requested_at,
                expectation=False,
                command_generation=causal_generation,
            )
        elif len(changed) > 1:
            if prior_domain is not None:
                self._note_color_domain(
                    router,
                    prior_domain,
                    observed_at=requested_at,
                    expectation=False,
                    command_generation=causal_generation,
                )
        elif reconciled:
            domains = {
                COLOR_DOMAIN_BY_INSTANCE[instance] for instance in reconciled
            }
            # One reconciled domain is report evidence for it; both
            # retained values confirming at once only confirms the
            # prior intent, never a flip.
            domain = (
                domains.pop() if len(domains) == 1 else prior_domain
            )
            if domain is not None:
                self._note_color_domain(
                    router,
                    domain,
                    observed_at=requested_at,
                    expectation=False,
                    command_generation=causal_generation,
                )
        # Rank scene/static evidence: a changed value is a newer
        # action than a merely confirming re-report, so one-sided
        # change wins over opposite-side reconciliation; both
        # sides changing in one interval keeps the prior mode
        # (order unknowable); with no change, a confirming poll
        # reconciles the prior mode expectation to a report; a
        # sole first appearance resolves unknown, both together
        # stay unknown.  If the protection window rejects the
        # mode note (external change inside the window after a
        # command expectation), the fresher cloud field
        # observation still resolves the mode by freshness in
        # active_light_mode.  Brightness/power-only polls never
        # move the mode, so brightness while a scene is active
        # keeps the scene active.
        mode_to_note: str | None = None
        if len(changed_sides) == 1:
            mode_to_note = changed_sides.pop()
        elif not changed_sides and prior_mode in reconciled_sides:
            mode_to_note = prior_mode
        elif not changed_sides and len(reconciled_sides) == 1:
            mode_to_note = reconciled_sides.pop()
        elif (
            not changed_sides
            and not reconciled_sides
            and len(first_sides) == 1
        ):
            mode_to_note = first_sides.pop()
        if mode_to_note is not None:
            self._note_light_mode(
                router,
                mode_to_note,
                observed_at=requested_at,
                expectation=False,
                command_generation=causal_generation,
            )
        # W2: if the protection window rejected that mode note
        # but fresher field evidence resolves the opposing mode,
        # retire the superseded pending expectation instead of
        # leaving the entity assumed on unchanged re-polls.
        retire_superseded_mode_expectation(router)

    def _note_translated_projection(
        self, device, router, instance, value, *, observed_at,
        command_generation=None, expectation=False,
    ) -> None:
        """Project cloud scene/mode values under local names (M2).

        A cloud ``lightScene``/``workMode`` option value is not the
        local effect/mode name; only a unique option-name mapping is
        projected as ``effect``/``mode``.  Ambiguous or unknown values
        project nothing rather than assuming cross-transport
        equivalence.
        """
        target = {"lightScene": "effect", "diyScene": "effect",
                  "workMode": "mode"}.get(instance)
        if target is None:
            return
        cap = device.capability(instance)
        if cap is None:
            return
        from .cloud_api import state_scalar

        scalar = state_scalar(value)
        names = [
            str(o["name"]) for o in cap.options
            if o.get("value") == scalar and "name" in o
        ]
        if len(names) != 1:
            return
        router.note_state(
            target, names[0], observed_at=observed_at, source=Route.CLOUD,
            confirmed=False, expectation=expectation,
            command_generation=command_generation,
        )

    # -- control ---------------------------------------------------------------
    async def async_control(
        self, device: CloudDevice, capability: Capability, value: Any,
        *, command_generation: int | None = None,
    ) -> None:
        if not self.cloud_control_allowed_for(device):
            self.last_command_route = "none"
            preference = self.preference_for(device)
            self.last_route_reason = (
                "Local only: cloud device control is prohibited"
                if preference is ConnectionPreference.LOCAL_ONLY
                else "Automatic: cloud backup is off for this legacy entry "
                "until the cloud options are saved to confirm it"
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
        requested_at = time.time()
        try:
            await self.client.async_control(device, capability, value)
        except CloudAuthError as err:
            raise ConfigEntryAuthFailed("Govee API key was rejected") from err
        router = self.router_for(device)
        current = router.state.get(capability.instance)
        if (
            current is not None
            and current.confirmed
            and not current.expectation
            and current.observed_at >= requested_at
        ):
            # M8: a confirmed report that arrived while this request
            # was in flight is newer truth; the unconfirmed
            # expectation must not overwrite it.
            self.async_set_updated_data(self.devices)
            return
        device.state[capability.instance] = value
        # HTTP success is acceptance by Govee's cloud, not device
        # confirmation: an explicitly unconfirmed expectation (R3),
        # which a later cloud poll or local report reconciles.  The
        # routed command's generation is reused (M1: no drift from
        # multi-write commands noting one expectation per write).
        result = router.note_state(
            capability.instance,
            value,
            observed_at=time.time(),
            source=Route.CLOUD,
            confirmed=False,
            expectation=True,
            command_generation=command_generation,
        )
        domain = COLOR_DOMAIN_BY_INSTANCE.get(capability.instance)
        if domain is not None and result.accepted_incoming:
            # U2: a newer colour-domain command expectation
            # supersedes the previous domain's mode, explicitly
            # unconfirmed until a report reconciles it.  A failed
            # command never reaches here, so it cannot flip mode;
            # the other domain's historical value is retained.
            self._note_color_domain(
                router,
                domain,
                observed_at=time.time(),
                expectation=True,
                command_generation=command_generation,
            )
        if result.accepted_incoming:
            # V1: an accepted scene write makes scene the active
            # mode expectation; an accepted static RGB/CT write
            # supersedes a prior scene's active expectation
            # without sending any undocumented scene-off value --
            # the historical lightScene value stays retained.
            # Brightness/power writes move neither.  A failed
            # write raises above and never reaches here, so it
            # cannot clear a genuinely active scene; in a partial
            # multi-write command each accepted write notes its
            # mode in send order, so the last accepted mode write
            # is the honest expectation.
            if capability.instance in self._scene_instances_for(device):
                mode = "scene"
            elif domain is not None:
                mode = "static"
            else:
                mode = None
            if mode is not None:
                self._note_light_mode(
                    router,
                    mode,
                    observed_at=time.time(),
                    expectation=True,
                    command_generation=command_generation,
                )
        self._note_translated_projection(
            device, router, capability.instance, value,
            observed_at=time.time(),
            command_generation=(command_generation if command_generation is not None else router.command_generation), expectation=True,
        )
        self.async_set_updated_data(self.devices)

    async def async_get_scenes(self, device: CloudDevice):
        """Cloud scene catalogue read, policy-guarded at the boundary.

        Under Local only this is a download and is refused with zero
        cloud requests, including explicit refreshes.
        """
        if not cloud_traffic_permitted(
            self.preference_for(device),
            "scenes",
            startup_discovery_open=self._startup_discovery_open,
        ):
            raise _PreSendHomeAssistantError(
                "Local only: cloud scene downloads are prohibited"
            )
        return await self.client.async_get_scenes(device)

    # -- cloud adapter capability contract ----------------------------------
    @staticmethod
    def _capability_write_value(
        capability: Capability,
        value: Any,
        *,
        allow_option_name: bool = False,
    ) -> tuple[bool, Any]:
        """Validate ``value`` against one reported capability.

        Returns ``(True, write_value)`` only when the value can be
        sent exactly as the command expectation records it: option
        membership (type-sensitive), range bounds and precision,
        and the parameter data type are all checked, and nothing is
        clamped or truncated into range.  ``allow_option_name`` is
        for the appliance mode select, whose value is a mode name:
        it maps through the capability's option names to the option
        value the API expects, exactly as the cloud select does.
        """
        if capability.suffix not in _WRITABLE_SUFFIXES:
            return False, None
        data_type = str(capability.parameters.get("dataType") or "").upper()
        options = capability.options
        if options:
            for option in options:
                option_value = option.get("value")
                if type(option_value) is type(value) and option_value == value:
                    return True, value
            if allow_option_name and isinstance(value, str):
                matches = [
                    option.get("value")
                    for option in options
                    if str(option.get("name", "")).casefold()
                    == value.casefold()
                ]
                if len(matches) == 1:
                    return True, matches[0]
            return False, None
        if data_type == "ENUM":
            # An enum capability with no reported options cannot be
            # validated; never guess a value for it.
            return False, None
        value_range = capability.range
        if value_range is not None:
            if type(value) not in (int, float) or not math.isfinite(value):
                return False, None
            if data_type == "INTEGER" and type(value) is not int:
                return False, None
            minimum, maximum, step = value_range
            if not minimum <= value <= maximum:
                return False, None
            steps = (value - minimum) / step
            if not math.isclose(steps, round(steps), rel_tol=0.0, abs_tol=1e-9):
                return False, None
            return True, value
        if capability.suffix in ("on_off", "toggle"):
            # No options/range reported: the only evidenced grammar
            # for these suffixes is the 0/1 the entities send.
            if type(value) is int and value in (0, 1):
                return True, value
            return False, None
        if capability.suffix == "color_setting" and capability.instance == "colorRgb":
            if type(value) is int and 0 <= value <= 0xFFFFFF:
                return True, value
            return False, None
        if capability.suffix == "segment_color_setting":
            return (True, value) if segmented_write_value_ok(capability, value) else (False, None)
        # Range/mode/scene/colour-temperature capabilities without
        # reported bounds or options cannot be validated exactly.
        return False, None

    def _command_capabilities(
        self, device: CloudDevice, command: RoutedCommand
    ) -> list[tuple[Capability, Any]] | None:
        """Map a routed command to cloud capability writes, or None.

        This is both the supports predicate and the executor's
        pre-send validation (they share it, so they cannot drift):
        ``None`` means the command is refused before any cloud
        request, with zero writes.  The operation/kind/shape must
        match the whitelist of commands the integration actually
        produces, every value must satisfy the reported capability
        it would be written to, duplicate instance+semantic fields
        and power-off-plus-brightness/effect combinations are
        rejected, and ``confirmed_state`` may only restate fields
        this command really sends.
        """
        operation = getattr(command, "operation", None)
        name = getattr(operation, "name", None)
        kind = getattr(operation, "kind", None)
        if not isinstance(name, str) or not isinstance(kind, CommandKind):
            return None
        try:
            confirmed = dict(command.confirmed_state or {})
        except (TypeError, ValueError):
            return None

        writes: list[tuple[Capability, Any]] = []
        # Instance -> value this command really sends, for the
        # confirmed_state restatement check.
        sent: dict[str, Any] = {}

        def capability_for(instance: str) -> Capability | None:
            matches = [c for c in device.capabilities if c.instance == instance]
            # A duplicated instance is ambiguous: which capability's
            # grammar applies cannot be proven, so claim neither.
            return matches[0] if len(matches) == 1 else None

        def need(
            instance: str,
            value: Any,
            *,
            sent_instance: str | None = None,
            sent_value: Any = None,
            allow_option_name: bool = False,
        ) -> bool:
            capability = capability_for(instance)
            if capability is None:
                return False
            ok, write_value = self._capability_write_value(
                capability, value, allow_option_name=allow_option_name
            )
            if not ok:
                return False
            if any(existing.instance == instance for existing, _ in writes):
                return False  # duplicate write to one capability
            writes.append((capability, write_value))
            sent[sent_instance or instance] = (
                value if sent_value is None else sent_value
            )
            return True

        def need_instance(
            instance: str,
            value: Any,
            *,
            allow_option_name: bool = False,
        ) -> bool:
            """Write a local instance via its cloud alias, if reported."""
            candidates = _CLOUD_INSTANCE_ALIASES.get(instance, (instance,))
            for candidate in candidates:
                if capability_for(candidate) is not None:
                    return need(
                        candidate,
                        value,
                        sent_instance=instance,
                        allow_option_name=allow_option_name,
                    )
            return False

        def no_semantic() -> bool:
            return all(
                field is None
                for field in (
                    command.power,
                    command.brightness_pct,
                    command.rgb,
                    command.kelvin,
                    command.effect,
                )
            )

        def binary_instance(instance: str) -> bool:
            return (
                no_semantic()
                and command.instance == instance
                and type(command.value) is int
                and command.value in (0, 1)
                and need_instance(instance, command.value)
            )

        def finish() -> list[tuple[Capability, Any]] | None:
            if not writes:
                return None
            # confirmed_state may only restate, exactly, a field
            # this command sends; an extra or mismatched entry
            # would become an expectation for an unsent action.
            for instance, value in confirmed.items():
                if instance not in sent:
                    return None
                if type(sent[instance]) is not type(value) or sent[instance] != value:
                    return None
            return writes

        # -- whole-light commands -------------------------------------
        if name == "light_turn_on":
            if (
                kind is not CommandKind.ABSOLUTE
                or command.power is not True
                or command.instance is not None
                or command.value is not None
            ):
                return None
            if command.rgb is not None and command.kelvin is not None:
                return None  # one would be ignored/last-wins
            if not need("powerSwitch", 1):
                return None
            if command.brightness_pct is not None:
                if type(command.brightness_pct) is not int or not (
                    1 <= command.brightness_pct <= 100
                ):
                    return None
                if not need("brightness", command.brightness_pct):
                    return None
            if command.rgb is not None:
                rgb = command.rgb
                if (
                    not isinstance(rgb, (list, tuple))
                    or len(rgb) != 3
                    or any(
                        type(channel) is not int or not 0 <= channel <= 255
                        for channel in rgb
                    )
                ):
                    return None
                if not need("colorRgb", rgb_tuple_to_int(tuple(rgb))):
                    return None
            if command.kelvin is not None:
                if type(command.kelvin) is not int:
                    return None
                if not need("colorTemperatureK", command.kelvin):
                    return None
            if command.effect is not None:
                if not isinstance(command.effect, str) or not command.effect.strip():
                    return None
                scene = capability_for("lightScene") or capability_for("workMode")
                if scene is None:
                    return None
                # M2: cross-transport effect names are not assumed
                # identical; only an exact match, or a unique
                # case/whitespace-normalized match, may be sent.
                def _norm(name: str) -> str:
                    return " ".join(name.casefold().split())

                matches = [
                    n for n in scene.option_names
                    if n == command.effect or _norm(n) == _norm(command.effect)
                ]
                if len(matches) != 1:
                    return None
                if not need(
                    scene.instance,
                    scene.option_value(matches[0]),
                    sent_instance=scene.instance,
                ):
                    return None
            return finish()
        if name == "light_turn_off":
            if (
                kind is not CommandKind.ABSOLUTE
                or command.power is not False
                or command.instance is not None
                or command.value is not None
                or command.brightness_pct is not None
                or command.rgb is not None
                or command.kelvin is not None
                or command.effect is not None
            ):
                return None
            return finish() if need("powerSwitch", 0) else None

        # -- appliance / plug power ------------------------------------
        if name == "appliance_power_on":
            if (
                kind is not CommandKind.APPLIANCE_START
                or command.power is not True
                or command.instance is not None
                or command.value is not None
                or command.brightness_pct is not None
                or command.rgb is not None
                or command.kelvin is not None
                or command.effect is not None
            ):
                return None
            return finish() if need("powerSwitch", 1) else None
        if name == "appliance_power_off":
            if (
                kind is not CommandKind.ABSOLUTE
                or command.power is not False
                or command.instance is not None
                or command.value is not None
                or command.brightness_pct is not None
                or command.rgb is not None
                or command.kelvin is not None
                or command.effect is not None
            ):
                return None
            return finish() if need("powerSwitch", 0) else None
        if name == "plug_power":
            if kind is not CommandKind.ABSOLUTE or any(
                field is not None
                for field in (
                    command.brightness_pct,
                    command.rgb,
                    command.kelvin,
                    command.effect,
                )
            ):
                return None
            if command.instance is None:
                # Single-outlet plug: whole-device power; the value
                # field restates it and must agree.
                if (
                    type(command.power) is not bool
                    or type(command.value) is not int
                    or command.value != (1 if command.power else 0)
                ):
                    return None
                return finish() if need("powerSwitch", command.value) else None
            # Multi-outlet: per-outlet identity; a whole-device
            # power field would duplicate/invent aggregate state.
            if command.power is not None or not re.fullmatch(
                r"outlet_(0|[1-9]\d*)", command.instance
            ):
                return None
            return finish() if binary_instance(command.instance) else None
        if name == "plug_total_power":
            if kind is not CommandKind.ABSOLUTE:
                return None
            return finish() if binary_instance("plug_total") else None

        # -- boolean / sub-light switches ------------------------------
        if name.startswith("switch_"):
            control = name.removeprefix("switch_")
            if kind is not CommandKind.ABSOLUTE or control not in _BOOLEAN_CONTROLS:
                return None
            return finish() if binary_instance(control) else None
        if name in ("h60b0_top_light", "h60b0_side_light", "h60b0_bottom_light"):
            if kind is not CommandKind.ABSOLUTE:
                return None
            return finish() if binary_instance(name) else None

        # -- appliance mode / number / switch --------------------------
        if name == "appliance_mode":
            if (
                kind is not CommandKind.APPLIANCE_START
                or not no_semantic()
                or command.instance != "mode"
                or not isinstance(command.value, str)
                or not command.value
            ):
                return None
            return (
                finish()
                if need_instance("mode", command.value, allow_option_name=True)
                else None
            )
        if name.startswith("appliance_number_"):
            key = name.removeprefix("appliance_number_")
            spec = _APPLIANCE_NUMBERS.get(key)
            if spec is None:
                return None
            instance, expected_kind, minimum, maximum, step = spec
            value = command.value
            if (
                kind is not expected_kind
                or not no_semantic()
                or command.instance != instance
                or type(value) not in (int, float)
                or not math.isfinite(value)
                or not minimum <= value <= maximum
            ):
                return None
            steps = (value - minimum) / step
            if not math.isclose(steps, round(steps), rel_tol=0.0, abs_tol=1e-9):
                return None
            return finish() if need_instance(instance, value) else None
        if name.startswith("appliance_switch_"):
            key = name.removeprefix("appliance_switch_")
            if key not in _APPLIANCE_SWITCHES:
                return None
            if type(command.value) is not int or command.value not in (0, 1):
                return None
            if command.value == 1 and key in {"timer", "delay_start", "keep_warm"}:
                expected_kind = CommandKind.TIMER
            elif command.value == 1 and key == "constant_temperature":
                expected_kind = CommandKind.HEATING
            else:
                expected_kind = CommandKind.ABSOLUTE
            if kind is not expected_kind:
                return None
            return finish() if binary_instance(key) else None

        # -- cloud entities' own commands ------------------------------
        if name.startswith("cloud_"):
            instance = name.removeprefix("cloud_")
            if (
                not instance
                or not no_semantic()
                or command.instance != instance
                or command.value is None
            ):
                return None
            # Safety kind must match cloud_entities._control's
            # inference for this instance/value/device.
            lowered = instance.lower()
            if "timer" in lowered or "delay" in lowered:
                expected_kind = CommandKind.TIMER
            elif "temperature" in lowered and command.value not in (0, False):
                expected_kind = CommandKind.HEATING
            elif (
                instance == "powerSwitch"
                and command.value in (1, True)
                and not device.is_light
            ):
                expected_kind = CommandKind.APPLIANCE_START
            else:
                expected_kind = CommandKind.ABSOLUTE
            if kind is not expected_kind:
                return None
            # Exact instance only: no alias guessing for a command
            # that already names a cloud capability.
            return finish() if need(instance, command.value) else None

        return None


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
        router = self.router_for(device)
        # Reuse the routed command's generation (M1: one generation
        # for a multi-write command), but never reuse a generation
        # a previous cloud command already used: direct executes
        # bypass async_execute's increment, and a reused generation
        # makes new expectations merge-reject as same-command
        # reports.
        if router.command_generation <= router.cloud_command_generation_used:
            router.command_generation = (
                router.cloud_command_generation_used + 1
            )
        generation = router.command_generation
        router.cloud_command_generation_used = generation
        sent_any = False
        for capability, value in writes:
            try:
                await self.async_control(
                    device, capability, value, command_generation=generation
                )
                sent_any = True
            except Exception as err:  # noqa: BLE001 - classified for the router
                outcome = classify_cloud_exception(err)
                if sent_any:
                    # M1: an earlier write was accepted; classifying
                    # the whole command REJECTED would invite an
                    # unsafe resend of a partially applied command.
                    outcome = CommandOutcome.UNCERTAIN
                raise RouteCommandError(
                    outcome, str(err) or type(err).__name__
                ) from err
        # Govee's cloud accepted the request; the device itself has
        # not acknowledged anything (R3).
        return CommandOutcome.SENT_UNCONFIRMED
