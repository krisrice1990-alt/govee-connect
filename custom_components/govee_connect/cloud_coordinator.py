"""Cloud-lane coordinator: Govee Developer API, local wins.

One config entry holds the optional API key and every cloud device that
has no local path (plus, only if the user enabled it, cloud fallback
copies of local devices, labelled as such).

Local-wins is reconciled dynamically, not only at first discovery: the
local entry set is re-checked on every poll (cheap, no API call) and the
account device list is refreshed periodically, so a cloud copy yields
when a local device appears and newly added account devices show up
without a reload. "Cloud fallback" means a separately labelled cloud
entity for a device that also exists locally; it is not automatic
command failover — commands go to whichever entity the user/automation
targets.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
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
)
from .const import CONF_API_KEY, CONF_CLOUD_FALLBACK, DOMAIN
from .transport_label import local_device_ids, reconcile_cloud_devices, transport_label

_LOGGER = logging.getLogger(__name__)

# How often the account device list is re-fetched (rate-limit aware).
DISCOVERY_REFRESH_SECONDS = 900.0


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
        self.devices: dict[str, CloudDevice] = {}
        self.skipped_local_duplicates: list[dict[str, Any]] = []
        self._rate_limit_attempts = 0
        self._backoff_until = 0.0
        self._discovered = False
        self._account_devices: list[CloudDevice] = []
        self._last_local_ids: set[str] | None = None
        self._last_fallback: bool | None = None
        self._last_discovery = 0.0
        # Platform callbacks invoked with newly appearing cloud devices so
        # their entities can be created without a reload.
        self._new_device_callbacks: list[Callable[[list[CloudDevice]], None]] = []

    @property
    def cloud_fallback_enabled(self) -> bool:
        return bool(self.entry.options.get(CONF_CLOUD_FALLBACK, False))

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

    def _current_local_ids(self) -> set[str]:
        return local_device_ids(
            [
                {"unique_id": e.unique_id, "data": dict(e.data)}
                for e in self.hass.config_entries.async_entries(DOMAIN)
                if e.entry_id != self.entry.entry_id
            ]
        )

    def _apply_partition(self) -> None:
        """Re-partition cached account devices against local entries."""
        local_ids = self._current_local_ids()
        self._last_local_ids = local_ids
        self._last_fallback = self.cloud_fallback_enabled
        create, skipped, added, removed = reconcile_cloud_devices(
            [
                {"device": d.device, "sku": d.sku, "name": d.name}
                for d in self._account_devices
            ],
            local_ids,
            cloud_fallback_enabled=self.cloud_fallback_enabled,
            current_ids=self.devices.keys(),
        )
        create_ids = {item["device"]: item["transport"] for item in create}
        self.skipped_local_duplicates = skipped
        by_id = {d.device: d for d in self._account_devices}
        new_devices: dict[str, CloudDevice] = {}
        for device_id, transport in create_ids.items():
            # Preserve the existing object (and its state) for retained
            # devices; only the transport label may change.
            device = self.devices.get(device_id) or by_id[device_id]
            device.transport = transport
            new_devices[device_id] = device
        self.devices = new_devices
        if removed:
            _LOGGER.info(
                "Cloud device(s) %s removed: a local device now exists "
                "(local wins) or the device left the account; their "
                "entities become unavailable",
                ", ".join(removed),
            )
        if skipped:
            _LOGGER.info(
                "%d cloud device(s) skipped because a local device already exists "
                "(local wins; enable cloud fallback in options to add them anyway)",
                len(skipped),
            )
        self.update_interval = timedelta(seconds=poll_interval_seconds(len(self.devices)))
        if added:
            added_devices = [self.devices[device_id] for device_id in added]
            for callback in self._new_device_callbacks:
                callback(added_devices)

    async def async_discover(self) -> None:
        """Fetch the account device list and apply local-wins de-duplication."""
        try:
            found = await self.client.async_get_devices()
        except CloudAuthError as err:
            raise ConfigEntryAuthFailed("Govee API key was rejected") from err
        self._account_devices = found
        self._discovered = True
        self._last_discovery = time.monotonic()
        self._apply_partition()

    async def _async_update_data(self) -> dict[str, CloudDevice]:
        if time.monotonic() < self._backoff_until:
            raise UpdateFailed("Govee cloud rate limit backoff in effect")
        try:
            if not self._discovered:
                await self.async_discover()
            elif (
                self._current_local_ids() != self._last_local_ids
                or self.cloud_fallback_enabled != self._last_fallback
            ):
                # A local entry was added/removed: re-partition from the
                # cached account list immediately, no API call needed.
                self._apply_partition()
            elif time.monotonic() - self._last_discovery >= DISCOVERY_REFRESH_SECONDS:
                # Pick up devices newly added to the Govee account.
                await self.async_discover()
            for device in self.devices.values():
                values, online = await self.client.async_get_state(device)
                if values:
                    device.state.update(values)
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

    async def async_control(self, device: CloudDevice, capability: Capability, value: Any) -> None:
        try:
            await self.client.async_control(device, capability, value)
        except CloudAuthError as err:
            raise ConfigEntryAuthFailed("Govee API key was rejected") from err
        # Optimistic local state; next poll confirms. Cloud state can lag.
        device.state[capability.instance] = value
        self.async_set_updated_data(self.devices)
