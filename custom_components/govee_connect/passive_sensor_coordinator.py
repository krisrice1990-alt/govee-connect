"""Advertisement coordinator for Govee climate/presence sensors.

Advertisements drive sensor state. H5127/H5129 additionally get an
on-demand experimental GATT settings session: traced APK grammar
over shared control characteristics, state only from device
readback, writes refused when the preceding read does not parse,
disconnect after each transaction.
"""

from __future__ import annotations

import asyncio
import logging
import time
from contextlib import asynccontextmanager, suppress
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.components import bluetooth
from homeassistant.core import CALLBACK_TYPE, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .apk_trace_protocol import (
    build_h5127_config_params_read,
    build_h5127_config_params_write,
    build_h5127_only_identify_human_read,
    build_h5127_only_identify_human_write,
    build_h5127_radar_sensitivity_read,
    build_h5127_radar_sensitivity_write,
    build_h5127_te_range_read,
    build_h5127_te_range_write,
    build_h5129_distance_level_read,
    build_h5129_distance_level_write,
    build_h5129_light_sensor_switch_read,
    build_h5129_light_sensor_switch_write,
    parse_h5127_config_params,
    parse_h5127_only_identify_human,
    parse_h5127_radar_sensitivity,
    parse_h5127_te_range_notify,
    parse_h5127_te_range_read,
    parse_h5129_distance_level,
    parse_h5129_light_sensor_switch,
)
from .const import DOMAIN
from .transport import READ_UUID, WRITE_UUID
from .sensor_family_protocol import (
    FAMILY_SENSOR_MODELS,
    FamilySensorState,
    FamilySensorTracker,
    SourceOnlyBoundary,
    require_live_acquisition,
    source_only_boundary,
)
from .h5610_protocol import H5610Advertisement, merge_h5610_advertisements
from .sensor_protocol import ClimateAdvertisement, DualProbeAdvertisement, EncryptedEventAdvertisement, EnvironmentAdvertisement, MultiSensorAdvertisement, PresenceAdvertisement, ProbeAdvertisement, SixProbeAdvertisement, merge_probe_advertisements, parse_passive_sensor_advertisement, scanning_mode_for_model
from .signal_strength import monotonic_age

_LOGGER = logging.getLogger(__name__)

# M6: advertisement state expires.  Without this a sensor that died
# or left range showed its last reading forever.
STALE_AFTER_SECONDS = 600.0

@dataclass(frozen=True, slots=True)
class H5129MotionSettings:
    """APK-traced H5129 motion settings read back over GATT.

    Grammar: targeted smali ``com/govee/h5121/ble/commV1`` --
    distance/sensitivity level cmd 0x01, light-sensor switch cmd
    0x03 (apk_trace_protocol).  This is the motion-settings route
    only; it says nothing about the disputed climate advertisement
    payload, which stays unverified diagnostic, and no motion
    advertisement layout is claimed.
    """

    light_sensor_on: bool | None = None
    distance_level: int | None = None


PassiveSensorData = (
    ClimateAdvertisement
    | ProbeAdvertisement
    | EnvironmentAdvertisement
    | PresenceAdvertisement
    | DualProbeAdvertisement
    | SixProbeAdvertisement
    | H5610Advertisement
    | MultiSensorAdvertisement
    | EncryptedEventAdvertisement
    | FamilySensorState
    | None
)


class GoveePassiveSensorCoordinator(DataUpdateCoordinator[PassiveSensorData]):
    """Maintain state from BLE advertisements without opening GATT.

    H5107 (two-slot advertisement) and H5127 (occupancy/motion
    advertisement) are decoded straight from advertisements into merged
    ``FamilySensorState``.  H5107 status/warning and H5109/H5310 pool
    frames are elicited in the app only over BLE to a gateway
    (H5042/H5043) during sub-device binding, and H5127 status frames
    only over IoT in the available evidence; the live route for those
    frames is a manually-added H5042/H5043/H5044 gateway entry
    (``gateway_coordinator.GoveeGatewayCoordinator``), not this
    passive entry, so those frames still enter here only through the
    ``ingest_*`` methods below taking the exact frames.  No transport
    is invented here, nothing uses the cloud, and
    ``request_live_acquisition`` refuses with the exact missing
    evidence (sensor_family_protocol.SOURCE_ONLY_BOUNDARIES) for
    the still-unproven acquisition paths.  The H5127/H5129
    *settings* setters below are the exception: traced frames,
    read-first + readback guards, experimental/hardware-unproven.
    """

    def __init__(self, hass, address: str, model: str) -> None:
        super().__init__(hass, _LOGGER, name=f"Govee {model}")
        self.update_interval = timedelta(seconds=60)
        self._last_seen_monotonic: float | None = None
        self.address = address
        self.model = model.strip().upper()
        self._unsubscribe: CALLBACK_TYPE | None = None
        self._probe_seen: dict[int, float] = {}
        self._family_tracker = (
            FamilySensorTracker(self.model) if self.model in FAMILY_SENSOR_MODELS else None
        )
        # H5129 motion settings (GATT read/write, see H5129MotionSettings).
        self.motion_settings = H5129MotionSettings()
        # Experimental H5127/H5129 settings state, filled only from
        # GATT readbacks (never optimistically from a write).
        self.settings_state: dict[str, Any] = {}
        self._settings_lock = asyncio.Lock()
        self._settings_waiter: asyncio.Future[bytes] | None = None
        self._settings_waiter_cmd: int | None = None
        self._settings_waiter_selector: int | None = None

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.address)},
            name=f"Govee {self.model}",
            manufacturer="Govee",
            model=f"{self.model} — Local — Bluetooth",
        )

    async def async_setup(self) -> None:
        self._unsubscribe = bluetooth.async_register_callback(
            self.hass,
            self._async_on_advertisement,
            bluetooth.BluetoothCallbackMatcher(address=self.address, connectable=False),
            # Scan-response models (H5074/H5075/H5129/H5179/H5130) need
            # ACTIVE scanning or their payload never arrives.
            bluetooth.BluetoothScanningMode.ACTIVE
            if scanning_mode_for_model(self.model) == "active"
            else bluetooth.BluetoothScanningMode.PASSIVE,
        )

    @property
    def is_stale(self) -> bool:
        return (
            self._last_seen_monotonic is None
            or time.monotonic() - self._last_seen_monotonic > STALE_AFTER_SECONDS
        )

    async def _async_update_data(self) -> PassiveSensorData:
        info = bluetooth.async_last_service_info(self.hass, self.address, connectable=False)
        if info is not None:
            reading = self._parse(info)
            if reading is not None:
                # Only a fresh advertisement counts; HA may retain
                # last service info long after the device vanished.
                # BluetoothServiceInfoBleak.time is MONOTONIC, not
                # wall time: comparing time.time() to it made this
                # refresh always look stale, so identical payloads
                # (which never reach the change-driven callback)
                # starved the sensor into unavailability while the
                # device kept advertising (v0.7.4 review F4 sibling).
                # An unknown timestamp proves nothing and refreshes
                # nothing; freshness is never fabricated.
                now = time.monotonic()
                age = monotonic_age(getattr(info, "time", None), now)
                if age is not None and age <= STALE_AFTER_SECONDS:
                    self._last_seen_monotonic = now - age
                    return self._merge_reading(reading)
        if self.is_stale:
            return None
        return self.data

    # -- source-only boundary (see class docstring) ---------------------
    _SOURCE_ONLY_FEATURES = {
        "H5107": "status_warning",
        "H5109": "pool",
        "H5310": "pool",
        "H5127": "presence_extras",
        "H5129": "motion",
    }

    @property
    def source_only_boundary(self) -> SourceOnlyBoundary | None:
        """Why this model's extra frames have no live local caller."""
        feature = self._SOURCE_ONLY_FEATURES.get(self.model)
        return source_only_boundary(self.model, feature) if feature else None

    def request_live_acquisition(self) -> None:
        """Refuse live acquisition of source-only frames, honestly.

        Raises SourceOnlyAcquisitionError naming what is evidenced,
        what is missing and what capture would settle it.  This is a
        guard, not a stub: no GATT connection is opened and no cloud
        value is substituted.
        """
        feature = self._SOURCE_ONLY_FEATURES.get(self.model)
        if feature is not None:
            require_live_acquisition(self.model, feature)

    # -- exact-frame ingest (gateway/IoT frames; see class docstring) --
    def _publish_family(self, state: FamilySensorState | None) -> bool:
        if state is None:
            return False
        self._last_seen_monotonic = time.monotonic()
        self.async_set_updated_data(state)
        return True

    def ingest_h5107_status_frame(self, frame: bytes) -> bool:
        """Merge one exact 17-byte H5107 status frame."""
        return self._family_tracker is not None and self._publish_family(
            self._family_tracker.update_h5107_status_frame(frame, now=time.monotonic())
        )

    def ingest_warning_range(self, frame: bytes) -> bool:
        """Merge one exact 7-byte H5107/H5109 warning-range frame."""
        return self._family_tracker is not None and self._publish_family(
            self._family_tracker.update_warning_range(frame, now=time.monotonic())
        )

    def ingest_pool_frame(self, frame: bytes) -> bool:
        """Merge one exact 17-byte H5109/H5310 pool frame."""
        return self._family_tracker is not None and self._publish_family(
            self._family_tracker.update_pool_frame(frame, now=time.monotonic())
        )

    def ingest_pool_scan_record(self, scan_record: bytes, *, sno: int | None = None) -> bool:
        """Merge the pool frame at bytes 31..47 of a >=62-byte scan record."""
        return self._family_tracker is not None and self._publish_family(
            self._family_tracker.update_pool_scan_record(
                scan_record, now=time.monotonic(), sno=sno
            )
        )

    def ingest_h5127_status_frames(
        self, frames, *, ble_software_version: str | None = None
    ) -> bool:
        """Merge exact H5127 status frames (radar sensitivity fw-gated)."""
        return self._family_tracker is not None and self._publish_family(
            self._family_tracker.update_presence_status_frames(
                frames, ble_software_version=ble_software_version
            )
        )

    def _merge_reading(self, reading):
        """Merge rotating/partial packets into retained state."""
        if isinstance(reading, ProbeAdvertisement):
            # H5184/H5198 alternate probe pairs; merge so probes 1/2
            # survive a 3/4 packet (and vice versa), honouring
            # disconnected probes and freshness.
            previous = self.data if isinstance(self.data, ProbeAdvertisement) else None
            reading, self._probe_seen = merge_probe_advertisements(
                previous, reading, now=time.monotonic(), previous_seen=self._probe_seen
            )
        elif isinstance(reading, DualProbeAdvertisement) and isinstance(self.data, DualProbeAdvertisement):
            # Retain the prior rotating-probe value until its next packet.
            reading = DualProbeAdvertisement(
                reading.model,
                {**self.data.probes_c, **reading.probes_c},
                reading.humidity_pct if reading.humidity_pct is not None else self.data.humidity_pct,
                reading.battery_pct,
            )
        elif isinstance(reading, MultiSensorAdvertisement) and isinstance(self.data, MultiSensorAdvertisement):
            reading = MultiSensorAdvertisement(reading.model, {**self.data.readings, **reading.readings})
        elif isinstance(reading, SixProbeAdvertisement) and isinstance(self.data, SixProbeAdvertisement):
            reading = SixProbeAdvertisement(reading.model, {**self.data.probes_c, **reading.probes_c}, reading.battery_pct)
        elif isinstance(reading, H5610Advertisement):
            # Rotating pairs (1-2 / 3-4 / 5-6): retain fresh other
            # pairs, disconnected slots go unavailable at once, and
            # a pair that stops rotating expires after the freshness
            # bound instead of showing stale values as current.
            previous = self.data if isinstance(self.data, H5610Advertisement) else None
            reading, self._probe_seen = merge_h5610_advertisements(
                previous, reading, now=time.monotonic(),
                previous_seen=self._probe_seen,
            )
        return reading

    @callback
    def _async_on_advertisement(
        self, info: bluetooth.BluetoothServiceInfoBleak, _change: bluetooth.BluetoothChange
    ) -> None:
        if reading := self._parse(info):
            self._last_seen_monotonic = time.monotonic()
            self.async_set_updated_data(self._merge_reading(reading))

    def _parse(self, info: bluetooth.BluetoothServiceInfoBleak) -> PassiveSensorData:
        if self._family_tracker is not None:
            # Family models merge into retained state, so a rotating
            # slot/group packet never wipes the groups it does not carry.
            if self.model == "H5107":
                return self._family_tracker.update_h5107_advertisement(
                    info.name, info.manufacturer_data, now=time.monotonic()
                )
            if self.model == "H5127":
                reading = parse_passive_sensor_advertisement(
                    info.name, info.manufacturer_data, tuple(info.service_uuids)
                )
                if isinstance(reading, PresenceAdvertisement) and reading.model == self.model:
                    return self._family_tracker.update_presence(
                        reading.occupied, reading.motion
                    )
                return None
            # H5109/H5310: the evidence proves only the 17-byte frame /
            # scan-record window, not a manufacturer-payload mapping, so
            # advertisements alone yield no pool reading (ingest_* above).
            return None
        reading = parse_passive_sensor_advertisement(info.name, info.manufacturer_data, tuple(info.service_uuids))
        if reading is None or reading.model != self.model:
            return None
        return reading

    # -- H5129 motion settings (APK grammar cmds 0x01/0x03) -------------
    # Batch B (b8061b6 review B4): the older one-shot exchange matched
    # replies by command byte only (no 20-byte/AA/XOR validation, no
    # settings-policy boundary, write-then-read in separate sessions
    # with no read-first parse).  It is removed; the public helpers
    # below route through the one strict settings session
    # (_settings_session/_set_setting: policy check, shared-characteristic
    # refusal pre-send, AA/cmd/XOR reply validation, read-first +
    # readback, state only from readback).  motion_settings is kept in
    # sync from settings_state so the preserved entity unique ids in
    # switch.py/select.py keep working.  This is motion *settings*
    # only; no motion advertisement layout is claimed (see
    # sensor_family_protocol ("H5129", "motion") boundary).

    def _sync_h5129_motion_settings(self) -> H5129MotionSettings:
        if self.model == "H5129":
            self.motion_settings = H5129MotionSettings(
                light_sensor_on=self.settings_state.get(
                    "light_sensor_switch",
                    self.motion_settings.light_sensor_on),
                distance_level=self.settings_state.get(
                    "distance_level",
                    self.motion_settings.distance_level),
            )
        return self.motion_settings

    async def async_read_h5129_motion_settings(self) -> H5129MotionSettings:
        """Read both motion settings back via the strict session."""
        self._require_settings_model("H5129")
        await self.async_refresh_sensor_settings()
        return self._sync_h5129_motion_settings()

    async def async_set_h5129_light_sensor(self, on: bool) -> H5129MotionSettings:
        """Write the light-sensor switch via the strict setter."""
        await self.async_set_h5129_light_sensor_switch(on)
        return self._sync_h5129_motion_settings()

    # -- experimental H5127/H5129 GATT settings -------------------------
    SETTINGS_MODELS = frozenset({"H5127", "H5129"})
    SETTINGS_REPLY_TIMEOUT = 5.0

    def _require_settings_model(self, model: str) -> None:
        if self.model != model:
            raise ValueError(
                f"{self.model}: {model} settings are not evidenced "
                "for this model; refusing to guess")

    def _enforce_settings_local(self, feature: str) -> None:
        # Lazy: routing stack is heavy and advertisement-only
        # entries must not need it at import time.
        from .routing import DeviceIdentity
        from .unified_routing import enforce_not_cloud_only

        enforce_not_cloud_only(
            getattr(self, "hass", None),
            DeviceIdentity(source="bluetooth", identifier=self.address),
            feature)

    def _settings_notify(self, _sender: int, data: bytearray) -> None:
        frame = bytes(data)
        if len(frame) != 20:
            return
        checksum = 0
        for byte in frame[:19]:
            checksum ^= byte
        if checksum != frame[19]:
            return
        # H5127 target-exclusion notification (cmd 0x24): validity
        # at valid[0], unlike the cmd-5 read reply (valid[2]).
        if self.model == "H5127" and frame[0] == 0xEE \
                and frame[1] == 0x24:
            te_range = parse_h5127_te_range_notify(bytes(frame[2:19]))
            if te_range.valid:
                self.settings_state.update({
                    "te_range_valid": True,
                    "te_range_field_1": te_range.field_1,
                    "te_range_field_2": te_range.field_2,
                })
                self._publish_settings()
            return
        waiter = self._settings_waiter
        if waiter is None or waiter.done():
            return
        if frame[0] != 0xAA:
            return
        if frame[1] != self._settings_waiter_cmd:
            return
        # Selector-echoed reads (cmd 5 config [1] vs te-range [3],
        # radar [4]): a stale reply for the other selector must
        # not satisfy this exchange.
        if self._settings_waiter_selector is not None \
                and frame[2] != self._settings_waiter_selector:
            return
        waiter.set_result(bytes(frame[2:19]))

    @asynccontextmanager
    async def _settings_session(self):
        """One short GATT session; refuses pre-send without the
        shared control characteristics (no frame is written)."""
        from .ble_connection import async_establish_ble_connection

        client = await async_establish_ble_connection(
            self.hass, self.address,
            disconnected_callback=lambda _client: None,
            model=self.model,
        )
        try:
            if client.services.get_characteristic(WRITE_UUID) is None \
                    or client.services.get_characteristic(READ_UUID) is None:
                raise ValueError(
                    f"Govee {self.model}: shared control characteristics "
                    "not present; settings frame not sent")
            await client.start_notify(READ_UUID, self._settings_notify)
            yield client
        finally:
            self._settings_waiter = None
            self._settings_waiter_cmd = None
            self._settings_waiter_selector = None
            with suppress(Exception):
                await client.disconnect()

    async def _settings_exchange(self, client, frame: bytes) -> bytes:
        """Write a read frame, return the matching reply valid bytes."""
        waiter: asyncio.Future[bytes] = (
            asyncio.get_running_loop().create_future())
        self._settings_waiter = waiter
        self._settings_waiter_cmd = frame[1]
        # Read frames with a payload byte echo it as valid[0].
        self._settings_waiter_selector = (
            frame[2] if frame[0] == 0xAA and any(frame[2:19]) else None)
        try:
            await client.write_gatt_char(WRITE_UUID, frame, response=False)
            return await asyncio.wait_for(
                waiter, self.SETTINGS_REPLY_TIMEOUT)
        except TimeoutError:
            raise TimeoutError(
                f"Govee {self.model}: no settings reply to cmd "
                f"0x{frame[1]:02x}") from None
        finally:
            if self._settings_waiter is waiter:
                self._settings_waiter = None
                self._settings_waiter_cmd = None
                self._settings_waiter_selector = None

    async def _settings_write(self, client, frame: bytes) -> None:
        await client.write_gatt_char(WRITE_UUID, frame, response=False)

    def _publish_settings(self) -> None:
        # Data object is advertisement state; re-publish it so
        # settings entities refresh without inventing sensor data.
        self.async_set_updated_data(self.data)

    async def _set_setting(self, *, read_frame, parse, write_frame,
                           key, requested, feature):
        """Read-first, write, readback; state only from readback."""
        self._enforce_settings_local(feature)
        async with self._settings_lock:
            async with self._settings_session() as client:
                # Refusal-on-unknown: if the current value cannot be
                # read and parsed, the write is never sent.
                parse(await self._settings_exchange(client, read_frame))
                await self._settings_write(client, write_frame)
                actual = parse(
                    await self._settings_exchange(client, read_frame))
            self.settings_state[key] = actual
            self._sync_h5129_motion_settings()
            self._publish_settings()
            if actual != requested:
                raise ValueError(
                    f"Govee {self.model}: {feature} readback is "
                    f"{actual!r}, not requested {requested!r}")
            return actual

    async def async_refresh_sensor_settings(self) -> dict[str, Any]:
        """Read every evidenced setting for this model (no writes)."""
        if self.model not in self.SETTINGS_MODELS:
            raise ValueError(
                f"{self.model}: no evidenced settings grammar")
        self._enforce_settings_local("sensor settings read")
        async with self._settings_lock:
            async with self._settings_session() as client:
                if self.model == "H5127":
                    self.settings_state["only_identify_human"] = (
                        parse_h5127_only_identify_human(
                            await self._settings_exchange(
                                client,
                                build_h5127_only_identify_human_read())))
                    self.settings_state["radar_sensitivity"] = (
                        parse_h5127_radar_sensitivity(
                            await self._settings_exchange(
                                client,
                                build_h5127_radar_sensitivity_read())))
                    params = parse_h5127_config_params(
                        await self._settings_exchange(
                            client, build_h5127_config_params_read()))
                    self.settings_state.update({
                        "check_distance": params.check_distance,
                        "no_human_judge_time": params.no_human_judge_time,
                        "has_human_judge_time": params.has_human_judge_time,
                    })
                    te_range = parse_h5127_te_range_read(
                        await self._settings_exchange(
                            client, build_h5127_te_range_read()))
                    self.settings_state.update({
                        "te_range_valid": te_range.valid,
                        "te_range_field_1": (
                            te_range.field_1 if te_range.valid else None),
                        "te_range_field_2": (
                            te_range.field_2 if te_range.valid else None),
                    })
                else:
                    self.settings_state["light_sensor_switch"] = (
                        parse_h5129_light_sensor_switch(
                            await self._settings_exchange(
                                client,
                                build_h5129_light_sensor_switch_read())))
                    reply = parse_h5129_distance_level(
                        await self._settings_exchange(
                            client, build_h5129_distance_level_read()))
                    self.settings_state["distance_level"] = reply.level
            self._sync_h5129_motion_settings()
            self._publish_settings()
            return dict(self.settings_state)

    async def async_set_h5127_only_identify_human(self, on: bool) -> bool:
        self._require_settings_model("H5127")
        return await self._set_setting(
            read_frame=build_h5127_only_identify_human_read(),
            parse=parse_h5127_only_identify_human,
            write_frame=build_h5127_only_identify_human_write(on),
            key="only_identify_human", requested=on,
            feature="H5127 only-identify-human")

    async def async_set_h5127_radar_sensitivity(self, value: int) -> int:
        self._require_settings_model("H5127")
        # A successful read first is also the firmware-gate evidence
        # available here (APK gates the UI on BLE SW >= 1.00.10,
        # which this entry cannot read); no reply, no write.
        return await self._set_setting(
            read_frame=build_h5127_radar_sensitivity_read(),
            parse=parse_h5127_radar_sensitivity,
            write_frame=build_h5127_radar_sensitivity_write(value),
            key="radar_sensitivity", requested=value,
            feature="H5127 radar sensitivity")

    async def async_set_h5127_config_param(
            self, field: str, value: int) -> int:
        """Merge one config field into a fresh read, write, readback.

        The other two fields are preserved from the device reply;
        if that read does not parse, nothing is written.
        """
        self._require_settings_model("H5127")
        fields = ("check_distance", "no_human_judge_time",
                  "has_human_judge_time")
        if field not in fields:
            raise ValueError(f"unknown H5127 config field {field!r}")
        if type(value) is not int or not 0 <= value <= 0xFFFF:
            raise ValueError("config value must be an unsigned 16-bit int")
        self._enforce_settings_local("H5127 config params")
        async with self._settings_lock:
            async with self._settings_session() as client:
                current = parse_h5127_config_params(
                    await self._settings_exchange(
                        client, build_h5127_config_params_read()))
                merged = {
                    "check_distance": current.check_distance,
                    "no_human_judge_time": current.no_human_judge_time,
                    "has_human_judge_time": current.has_human_judge_time,
                }
                merged[field] = value
                await self._settings_write(
                    client, build_h5127_config_params_write(
                        merged["check_distance"],
                        merged["no_human_judge_time"],
                        merged["has_human_judge_time"]))
                actual = parse_h5127_config_params(
                    await self._settings_exchange(
                        client, build_h5127_config_params_read()))
            self.settings_state.update({
                "check_distance": actual.check_distance,
                "no_human_judge_time": actual.no_human_judge_time,
                "has_human_judge_time": actual.has_human_judge_time,
            })
            self._publish_settings()
            actual_value = getattr(actual, field)
            if actual_value != value:
                raise ValueError(
                    f"Govee H5127: {field} readback is "
                    f"{actual_value!r}, not requested {value!r}")
            return actual_value

    async def async_set_h5127_te_range_field(
            self, field: str, value: int) -> int:
        """Merge one te-range field into a fresh read, write, readback.

        Refuses pre-write when the device reports the range
        invalid (valid flag false): merging into (False, -1, -1)
        would invent the other field.  Raw values only; no unit
        or exclusion semantics are claimed.
        """
        self._require_settings_model("H5127")
        if field not in ("te_range_field_1", "te_range_field_2"):
            raise ValueError(f"unknown H5127 te-range field {field!r}")
        if type(value) is not int or not 0 <= value <= 0xFFFF:
            raise ValueError(
                "te-range value must be an unsigned 16-bit int")
        self._enforce_settings_local("H5127 target-exclusion range")
        async with self._settings_lock:
            async with self._settings_session() as client:
                current = parse_h5127_te_range_read(
                    await self._settings_exchange(
                        client, build_h5127_te_range_read()))
                if not current.valid:
                    raise ValueError(
                        "Govee H5127: target-exclusion range readback "
                        "is invalid; refusing to merge into unknown "
                        "fields, nothing written")
                merged = {
                    "te_range_field_1": current.field_1,
                    "te_range_field_2": current.field_2,
                }
                merged[field] = value
                await self._settings_write(
                    client, build_h5127_te_range_write(
                        merged["te_range_field_1"],
                        merged["te_range_field_2"]))
                actual = parse_h5127_te_range_read(
                    await self._settings_exchange(
                        client, build_h5127_te_range_read()))
            self.settings_state.update({
                "te_range_valid": actual.valid,
                "te_range_field_1": (
                    actual.field_1 if actual.valid else None),
                "te_range_field_2": (
                    actual.field_2 if actual.valid else None),
            })
            self._publish_settings()
            actual_value = getattr(actual, field.removeprefix("te_range_"))
            if not actual.valid or actual_value != value:
                raise ValueError(
                    f"Govee H5127: {field} readback is "
                    f"{actual!r}, not requested {value!r}")
            return actual_value

    async def async_set_h5129_light_sensor_switch(self, on: bool) -> bool:
        self._require_settings_model("H5129")
        return await self._set_setting(
            read_frame=build_h5129_light_sensor_switch_read(),
            parse=parse_h5129_light_sensor_switch,
            write_frame=build_h5129_light_sensor_switch_write(on),
            key="light_sensor_switch", requested=on,
            feature="H5129 light-sensor switch")

    async def async_set_h5129_distance_level(self, level: int) -> int:
        self._require_settings_model("H5129")
        return await self._set_setting(
            read_frame=build_h5129_distance_level_read(),
            parse=lambda valid: parse_h5129_distance_level(valid).level,
            write_frame=build_h5129_distance_level_write(level),
            key="distance_level", requested=level,
            feature="H5129 distance level")

    async def async_shutdown(self) -> None:
        await super().async_shutdown()
        if self._unsubscribe is not None:
            self._unsubscribe()
            self._unsubscribe = None
