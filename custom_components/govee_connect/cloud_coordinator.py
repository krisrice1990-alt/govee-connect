"""Cloud-lane coordinator: Govee Developer API, local wins.

One config entry holds the optional API key and every cloud device that
has no local path (plus, only if the user enabled it, cloud fallback
copies of local devices, labelled as such).
"""

from __future__ import annotations

import logging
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
from .transport_label import local_device_ids, partition_cloud_devices, transport_label

_LOGGER = logging.getLogger(__name__)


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

    async def async_discover(self) -> None:
        """Fetch the account device list and apply local-wins de-duplication."""
        try:
            found = await self.client.async_get_devices()
        except CloudAuthError as err:
            raise ConfigEntryAuthFailed("Govee API key was rejected") from err
        local_entries = [
            {"unique_id": e.unique_id, "data": dict(e.data)}
            for e in self.hass.config_entries.async_entries(DOMAIN)
            if e.entry_id != self.entry.entry_id
        ]
        create, skipped = partition_cloud_devices(
            [
                {"device": d.device, "sku": d.sku, "name": d.name}
                for d in found
            ],
            local_device_ids(local_entries),
            cloud_fallback_enabled=self.cloud_fallback_enabled,
        )
        create_ids = {item["device"]: item["transport"] for item in create}
        self.skipped_local_duplicates = skipped
        if skipped:
            _LOGGER.info(
                "%d cloud device(s) skipped because a local device already exists "
                "(local wins; enable cloud fallback in options to add them anyway)",
                len(skipped),
            )
        self.devices = {}
        for device in found:
            if device.device in create_ids:
                device.transport = create_ids[device.device]
                self.devices[device.device] = device
        self._discovered = True
        self.update_interval = timedelta(seconds=poll_interval_seconds(len(self.devices)))

    async def _async_update_data(self) -> dict[str, CloudDevice]:
        import time

        if time.monotonic() < self._backoff_until:
            raise UpdateFailed("Govee cloud rate limit backoff in effect")
        try:
            if not self._discovered:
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
