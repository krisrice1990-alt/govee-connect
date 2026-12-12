"""Small local-BLE coordinator for APK-verified Govee appliances."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

from bleak import BleakClient, BleakError
from homeassistant.core import CALLBACK_TYPE, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .appliance_protocol import (
    build_h7172_power_query,
    build_h7172_power_write,
    build_kettle_temperature_query,
    build_standard_power_write,
    parse_h7172_power_reply,
    parse_h7172_work_status,
    parse_kettle_temperature_reply,
)
from .ble_connection import async_establish_ble_connection
from .const import DOMAIN, ICE_MAKER_MODELS, KETTLE_TEMPERATURE_MODELS, PLUG_MODELS
from .plug_protocol import PlugSessionState, capability_for
from .transport import READ_UUID, WRITE_UUID

_LOGGER = logging.getLogger(__name__)

# Appliances do not need the light coordinator's permanent/hold connection
# mode.  Releasing shortly after an operation keeps local control responsive
# without monopolising the device's single BLE central connection.
APPLIANCE_DISCONNECT_DELAY = 15


class GoveeApplianceCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Local Bluetooth control for APK-confirmed Govee appliance families."""

    def __init__(self, hass, address: str, model: str) -> None:
        super().__init__(hass, _LOGGER, name=f"Govee {model} ({address})", update_interval=timedelta(seconds=60))
        self.address = address
        self.model = model
        self.is_on: bool | None = None
        self.work_status: str = "unknown"
        self.temperature_c: float | None = None
        self.plug_session = PlugSessionState(model) if model in PLUG_MODELS else None
        self._plug_reply = asyncio.Event()
        self._client: BleakClient | None = None
        self._lock = asyncio.Lock()
        self._power_reply = asyncio.Event()
        self._temperature_reply = asyncio.Event()
        self._cancel_disconnect: CALLBACK_TYPE | None = None
        self._disconnect_generation = 0

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.address)},
            name=f"Govee {self.model}",
            manufacturer="Govee",
            model=f"{self.model} — Local — Bluetooth",
        )

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            async with self._lock:
                await self._ensure_connected()
                if self.plug_session is not None:
                    await self._plug_authenticate()
                    self._plug_reply.clear()
                    await self._write(self.plug_session.switch_read_frame())
                    if capability_for(self.model).energy:
                        await self._write(self.plug_session.electric_read_frame())
                    try:
                        async with asyncio.timeout(3):
                            await self._plug_reply.wait()
                    except TimeoutError:
                        pass
                    snapshot = self._snapshot()
                    self._reset_disconnect_timer()
                    return snapshot
                self._power_reply.clear()
                await self._write(build_h7172_power_query())
                try:
                    async with asyncio.timeout(3):
                        await self._power_reply.wait()
                except TimeoutError:
                    # The APK permits connection even if a status response is delayed;
                    # retain a prior state rather than inventing one.
                    pass
                if self.model in KETTLE_TEMPERATURE_MODELS:
                    self._temperature_reply.clear()
                    await self._write(build_kettle_temperature_query())
                    try:
                        async with asyncio.timeout(3):
                            await self._temperature_reply.wait()
                    except TimeoutError:
                        pass
                snapshot = self._snapshot()
                self._reset_disconnect_timer()
                return snapshot
        except (BleakError, TimeoutError) as err:
            raise UpdateFailed(f"Unable to read Govee {self.model}: {err}") from err

    async def async_set_power(self, enabled: bool, outlet: int = 0) -> None:
        async with self._lock:
            await self._ensure_connected()
            if self.plug_session is not None:
                await self._plug_authenticate()
                await self._write(self.plug_session.switch_write_frame(enabled, outlet))
                states = list(self.plug_session.switch_states or ())
                while len(states) <= outlet:
                    states.append(False)
                states[outlet] = enabled
                self.plug_session.switch_states = tuple(states)
                self.is_on = states[0] if states else enabled
                self.async_set_updated_data(self._snapshot())
                await self._write(self.plug_session.switch_read_frame())
                self._reset_disconnect_timer()
                return
            self._power_reply.clear()
            packet = (
                build_h7172_power_write(enabled)
                if self.model in ICE_MAKER_MODELS
                else build_standard_power_write(enabled)
            )
            await self._write(packet)
            self.is_on = enabled
            self.async_set_updated_data(self._snapshot())
            # Read back with the exact APK query after an optimistic update.
            await self._write(build_h7172_power_query())
            self._reset_disconnect_timer()

    async def _plug_authenticate(self) -> None:
        """APK secret-key handshake; token held in memory only, never logged."""
        assert self.plug_session is not None
        if self.plug_session.authenticated:
            return
        if self.plug_session.secret_token is None:
            self._plug_reply.clear()
            await self._write(self.plug_session.read_secret_key_frame())
            try:
                async with asyncio.timeout(3):
                    await self._plug_reply.wait()
            except TimeoutError:
                pass
        if self.plug_session.secret_token is not None:
            await self._write(self.plug_session.check_secret_key_frame())

    async def _ensure_connected(self) -> None:
        if self._client is not None and self._client.is_connected:
            return
        self._client = await async_establish_ble_connection(self.hass, self.address)
        if self._client.services.get_characteristic(WRITE_UUID) is None:
            raise BleakError(f"Govee {self.model} has no APK control characteristic")
        if self._client.services.get_characteristic(READ_UUID) is not None:
            await self._client.start_notify(READ_UUID, self._notify)

    async def _write(self, frame: bytes) -> None:
        assert self._client is not None
        _LOGGER.debug("H7172 appliance tx %s: %s", self.address, frame.hex())
        await self._client.write_gatt_char(WRITE_UUID, frame, response=False)

    def _notify(self, _sender: int, data: bytearray) -> None:
        frame = bytes(data)
        if self.plug_session is not None:
            event = self.plug_session.apply_frame(frame)
            if self.plug_session.switch_states:
                self.is_on = self.plug_session.switch_states[0]
            self._plug_reply.set()
            self.async_set_updated_data(self._snapshot())
            return
        _LOGGER.debug("H7172 appliance rx %s: %s", self.address, frame.hex())
        power = parse_h7172_power_reply(frame)
        if power is not None:
            self.is_on = power
            self._power_reply.set()
        status = parse_h7172_work_status(frame)
        if status is not None:
            self.work_status = status
        temperature = parse_kettle_temperature_reply(frame)
        if temperature is not None:
            self.temperature_c = temperature
            self._temperature_reply.set()
        if power is not None or status is not None or temperature is not None:
            self.async_set_updated_data(self._snapshot())

    def _snapshot(self) -> dict[str, Any]:
        electric = self.plug_session.electric if self.plug_session else None
        return {
            "is_on": self.is_on,
            "work_status": self.work_status,
            "temperature_c": self.temperature_c,
            "plug_switch_states": self.plug_session.switch_states if self.plug_session else None,
            "plug_power_w": electric.power_w if electric else None,
            "plug_voltage_v": electric.voltage_v if electric else None,
            "plug_current_a": electric.current_a if electric else None,
            "plug_energy_kwh": electric.energy_kwh if electric else None,
        }

    def _reset_disconnect_timer(self) -> None:
        if self._cancel_disconnect is not None:
            self._cancel_disconnect()
        self._disconnect_generation += 1
        generation = self._disconnect_generation

        @callback
        def _on_timeout(_now) -> None:
            self.hass.async_create_task(self._async_disconnect_if_idle(generation))

        self._cancel_disconnect = async_call_later(self.hass, APPLIANCE_DISCONNECT_DELAY, _on_timeout)

    async def _async_disconnect_if_idle(self, generation: int) -> None:
        async with self._lock:
            if generation != self._disconnect_generation:
                return
            await self._disconnect_locked()

    async def _disconnect_locked(self) -> None:
        if self._cancel_disconnect is not None:
            self._cancel_disconnect()
            self._cancel_disconnect = None
        client = self._client
        self._client = None
        if client is not None and client.is_connected:
            try:
                await client.disconnect()
            except BleakError:
                _LOGGER.debug("Error disconnecting local appliance %s", self.address)

    async def async_shutdown(self) -> None:
        await super().async_shutdown()
        async with self._lock:
            await self._disconnect_locked()
