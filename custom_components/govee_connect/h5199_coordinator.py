"""Live local-BLE coordinator for H5196/H5199 meat thermometers.

App-traced (uncle APK investigation 2026-12-13; see
``h5199_ble_protocol``), hardware-unverified.  Session: connect
over the family GATT service, subscribe notify ``...2b10``, run
the app connect sequence once (sync-time write first, versions,
preset(s), settings, heart), then poll heart/settings/remain/
preset reads.  Requests are strictly sequential with
(proType, command) correlation, mirroring H5199Heart's queue;
unsolicited notify frames (EE 41 probe-pair) merge immediately.
Writes are ack-checked (body byte 0 == 0) and state is updated
only from the following readback, never optimistically.
Pairing/clear/history/OTA-stop commands are never sent by this
coordinator.  A failed poll raises UpdateFailed and publishes
nothing stale as fresh.
"""

from __future__ import annotations

import asyncio
import logging
import time
from contextlib import suppress
from datetime import timedelta
from typing import Any

from bleak import BleakClient, BleakError
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .ble_connection import async_establish_ble_connection
from .const import DOMAIN
from .h5199_ble_protocol import (
    NOTIFY_UUID,
    READ_PRO_TYPE,
    WRITE_PRO_TYPE,
    WRITE_UUID,
    H5199State,
    PreWarning,
    Preset,
    TemperatureUnit,
    build_buzzer_write_frame,
    build_pre_warn_write_frame,
    build_preset_read_frame,
    build_preset_write_frame,
    build_read_frame,
    build_temp_unit_write_frame,
    connect_sequence_frames,
    extract_body,
    poll_read_frames,
    probes_for_model,
)

_LOGGER = logging.getLogger(__name__)
REPLY_TIMEOUT = 10.0
UPDATE_INTERVAL_SECONDS = 30


class H5199Coordinator(DataUpdateCoordinator[H5199State]):
    """Poll H5196 (1 probe) / H5199 (2 probes) over local BLE."""

    def __init__(
        self,
        hass: HomeAssistant,
        address: str,
        model: str,
        *,
        client_factory: Any = None,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"Govee {model}",
            update_interval=timedelta(seconds=UPDATE_INTERVAL_SECONDS),
        )
        self.address = address
        self.model = model.strip().upper()
        probes_for_model(self.model)  # raises for other models
        self.state = H5199State(self.model)
        self._client: Any = None
        self._client_factory = client_factory
        self._lock = asyncio.Lock()
        self._waiter: asyncio.Future[bytes] | None = None
        self._waiter_key: tuple[int, int] | None = None
        self._connect_sequence_done = False

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.address)},
            name=f"Govee {self.model}",
            manufacturer="Govee",
            model=f"{self.model} — Local — Bluetooth (experimental)",
            sw_version=self.state.versions.get("ble_soft"),
            hw_version=self.state.versions.get("ble_hard"),
        )

    # -- session ---------------------------------------------------
    def _disconnected_callback(self, client: BleakClient) -> None:
        if client is not self._client:
            return
        self._client = None
        self._connect_sequence_done = False
        self.state.invalidate_temperatures()
        if self._waiter is not None and not self._waiter.done():
            self._waiter.set_exception(
                BleakError(f"Govee {self.model} disconnected")
            )

    async def _ensure_connected(self) -> None:
        if self._client is not None and self._client.is_connected:
            return
        self._connect_sequence_done = False
        if self._client_factory is not None:
            self._client = await self._client_factory(self.address)
        else:
            self._client = await async_establish_ble_connection(
                self.hass,
                self.address,
                disconnected_callback=self._disconnected_callback,
                model=self.model,
            )
        await self._client.start_notify(NOTIFY_UUID, self._notify)

    def _notify(self, _sender: Any, data: bytearray) -> None:
        frame = bytes(data)
        if len(frame) >= 2 and self._waiter is not None:
            if (frame[0], frame[1]) == self._waiter_key:
                if not self._waiter.done():
                    self._waiter.set_result(frame)
                return
        # Unsolicited (EE notify / late reply): merge if recognised.
        # F4: only a heartbeat may publish success / revive
        # temperature availability.  Settings/version/pair traffic
        # merges settings freshness only; while the last update
        # failed it must not flip availability back on with stale
        # temperatures.
        if self.state.ingest_frame(frame):
            is_heartbeat = frame[0] == READ_PRO_TYPE and frame[1] == 0x03
            if is_heartbeat or self.last_update_success:
                self.async_set_updated_data(self.state)

    async def _transact(self, frame: bytes) -> bytes:
        """Send one frame, await its correlated reply."""
        await self._ensure_connected()
        loop = asyncio.get_running_loop()
        self._waiter = loop.create_future()
        self._waiter_key = (frame[0], frame[1])
        try:
            await self._client.write_gatt_char(
                WRITE_UUID, frame, response=False
            )
            return await asyncio.wait_for(self._waiter, REPLY_TIMEOUT)
        finally:
            self._waiter = None
            self._waiter_key = None

    async def _read(self, frame: bytes) -> bool:
        reply = await self._transact(frame)
        body = extract_body(
            reply, pro_type=READ_PRO_TYPE, command=frame[1]
        )
        if body is None:
            return False
        return self.state.ingest_frame(reply)

    async def _write_and_readback(
        self, write_frame: bytes, read_frame: bytes
    ) -> None:
        reply = await self._transact(write_frame)
        body = extract_body(
            reply, pro_type=WRITE_PRO_TYPE, command=write_frame[1]
        )
        if body is None or body[0] != 0:
            raise UpdateFailed(
                f"Govee {self.model}: write 0x{write_frame[1]:02X} "
                "was not acknowledged as success"
            )
        if not await self._read(read_frame):
            raise UpdateFailed(
                f"Govee {self.model}: no readback after write "
                f"0x{write_frame[1]:02X}; state left unchanged"
            )
        self.async_set_updated_data(self.state)

    # -- polling ---------------------------------------------------
    async def _async_update_data(self) -> H5199State:
        try:
            async with self._lock:
                await self._ensure_connected()
                if not self._connect_sequence_done:
                    frames = connect_sequence_frames(
                        self.model, epoch_seconds=int(time.time())
                    )
                    for frame in frames:
                        if frame[0] == WRITE_PRO_TYPE:
                            reply = await self._transact(frame)
                            body = extract_body(
                                reply,
                                pro_type=WRITE_PRO_TYPE,
                                command=frame[1],
                            )
                            if body is None or body[0] != 0:
                                raise UpdateFailed(
                                    f"Govee {self.model}: sync-time "
                                    "write not acknowledged"
                                )
                        elif not await self._read(frame):
                            # Version/settings reads may be absent on
                            # some firmware; heart is the gate below.
                            _LOGGER.debug(
                                "Govee %s: no reply to read 0x%02X",
                                self.model, frame[1],
                            )
                    # Heartbeat is the acquisition gate: without it
                    # there is no probe state worth publishing.
                    if not await self._read(build_read_frame(0x03)):
                        raise UpdateFailed(
                            f"Govee {self.model}: heartbeat read failed"
                        )
                    self._connect_sequence_done = True
                else:
                    heart_ok = False
                    for frame in poll_read_frames(self.model):
                        ok = await self._read(frame)
                        if frame[1] == 0x03:
                            heart_ok = ok
                    if not heart_ok:
                        raise UpdateFailed(
                            f"Govee {self.model}: heartbeat read failed"
                        )
                if not self.state.probes:
                    raise UpdateFailed(
                        f"Govee {self.model}: no probe state received"
                    )
                return self.state
        except UpdateFailed:
            self.state.invalidate_temperatures()
            raise
        except Exception as err:
            self.state.invalidate_temperatures()
            raise UpdateFailed(
                f"Unable to read Govee {self.model}: {err}"
            ) from err

    # -- writes (ack + readback; never optimistic) -----------------
    async def async_set_buzzer(self, on: bool) -> None:
        async with self._lock:
            await self._write_and_readback(
                build_buzzer_write_frame(on), build_read_frame(0x07)
            )

    async def async_set_temp_unit(self, unit: TemperatureUnit) -> None:
        async with self._lock:
            await self._write_and_readback(
                build_temp_unit_write_frame(unit), build_read_frame(0x02)
            )

    async def async_set_pre_warn(self, pre_warn: PreWarning) -> None:
        async with self._lock:
            await self._write_and_readback(
                build_pre_warn_write_frame(pre_warn),
                build_read_frame(0x0C),
            )

    async def async_set_preset(self, preset: Preset) -> None:
        async with self._lock:
            await self._write_and_readback(
                build_preset_write_frame(self.model, preset),
                build_preset_read_frame(self.model, preset.probe),
            )

    async def async_shutdown(self) -> None:
        client, self._client = self._client, None
        self._connect_sequence_done = False
        self.state.invalidate_temperatures()
        if client is not None:
            with suppress(Exception):
                await client.stop_notify(NOTIFY_UUID)
            with suppress(Exception):
                await client.disconnect()
        await super().async_shutdown()
