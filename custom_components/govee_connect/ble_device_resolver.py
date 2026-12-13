"""Resolve BLE devices through Home Assistant."""

from dataclasses import dataclass

import bleak
from bleak import BleakClient
from bleak.backends.device import BLEDevice
from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant

from .community_ports_protocol import fan_advertised_address, fan_identity_match


@dataclass(frozen=True, slots=True)
class BLEDeviceResolution:
    """A device paired with the client class suitable for its source."""

    device: BLEDevice
    client_class: type[BleakClient]


@dataclass(frozen=True, slots=True)
class BLEDeviceResolver:
    """Resolve from Home Assistant's connectable BLE cache.

    Known fans (H7101/H7111, FAN_ENCRYPTED_MODELS) advertise on
    base MAC+1 (digital-homesteaders capture): when the configured
    address is the base identity and nothing answers there, the
    exact +1 advertised address is tried.  The configured address
    remains the identity everywhere else -- unique IDs, routing
    and device registry are untouched, and no other model gets
    adjacent-MAC tolerance, so a neighbouring device is never
    merged by proximity.  An entry already configured with the
    advertised (+1) address resolves exactly as before.
    """

    async def async_resolve(
        self, hass: HomeAssistant, address: str, model: str | None = None
    ) -> BLEDeviceResolution | None:
        device = bluetooth.async_ble_device_from_address(
            hass, address, connectable=True)
        if device is None and model is not None:
            advertised = fan_advertised_address(model, address)
            if (
                advertised is not None
                and advertised != address.strip().upper()
                and fan_identity_match(model, address, advertised)
            ):
                device = bluetooth.async_ble_device_from_address(
                    hass, advertised, connectable=True)
        return None if device is None else BLEDeviceResolution(
            device, bleak.BleakClient)
