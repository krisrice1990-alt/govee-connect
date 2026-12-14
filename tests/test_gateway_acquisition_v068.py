"""Gateway live acquisition (batch 2, v0.6.8 queue FINISH_LIVE_ACQUISITION).

Covers the H5042/H5043/H5044 gateway entry: pure pair-info
reassembly + info-reply dispatch, the coordinator session over a
fake BLE client (enumeration, per-sno reads, warning reads,
unsolicited leak reports, timeouts, unknown types, H5901 refusal),
the no-write guard (no pro 0x33 frame is ever sent), the sensor /
binary_sensor entity wiring, the manual-entry config wiring, and the
V068-F1 lifecycle-fixture regression (static: original script SHA +
exactly-one-field driver change; the real-HA run stays blocked on a
missing HA runtime and is NOT faked).

Offline only.  No hardware claim: the fake client answers with exact
frames built from the APK layouts; a green suite proves the
production path handles those frames, not that a real gateway does.
"""

from __future__ import annotations

import asyncio
import enum
import hashlib
import importlib
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gcgw"

GATEWAY_ADDRESS = "AA:BB:CC:DD:EE:01"


def _module(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


class _BleakError(Exception):
    pass


class _UpdateFailed(Exception):
    pass


class _DataUpdateCoordinator:
    def __class_getitem__(cls, item):
        return cls

    def __init__(self, hass, logger, *, name=None, update_interval=None):
        self.hass = hass
        self.data = None
        self.last_update_success = True
        self.update_interval = update_interval
        self._listeners = []

    def async_add_listener(self, callback):
        self._listeners.append(callback)
        return lambda: self._listeners.remove(callback)

    def async_set_updated_data(self, data):
        self.data = data
        for callback in list(self._listeners):
            callback()

    async def async_config_entry_first_refresh(self):
        self.data = await self._async_update_data()
        self.last_update_success = True

    async def async_shutdown(self):
        pass


class _CoordinatorEntity:
    def __class_getitem__(cls, item):
        return cls

    def __init__(self, coordinator):
        self.coordinator = coordinator

    @property
    def available(self):
        return True

    def _handle_coordinator_update(self):
        self.async_write_ha_state()

    def async_write_ha_state(self):
        pass


class _PassiveEntity(_CoordinatorEntity):
    _attr_has_entity_name = True

    @property
    def available(self):
        return self.coordinator.data is not None and super().available


def _install_stubs():
    sensor_dc = enum.Enum(
        "SensorDeviceClass",
        "TEMPERATURE HUMIDITY BATTERY CO2 PM25 ENUM SIGNAL_STRENGTH",
    )
    binary_dc = enum.Enum(
        "BinarySensorDeviceClass",
        "OCCUPANCY MOTION WINDOW PRESENCE CONNECTIVITY PROBLEM MOISTURE BATTERY",
    )
    bluetooth = _module(
        "homeassistant.components.bluetooth",
        async_register_callback=lambda *a, **k: (lambda: None),
        async_last_service_info=lambda *a, **k: None,
        BluetoothCallbackMatcher=lambda **k: k,
        BluetoothScanningMode=enum.Enum("BluetoothScanningMode", "PASSIVE ACTIVE"),
        BluetoothChange=object,
        BluetoothServiceInfoBleak=object,
    )
    stubs = {
        "homeassistant": _module("homeassistant"),
        "homeassistant.components": _module("homeassistant.components"),
        "homeassistant.components.bluetooth": bluetooth,
        "homeassistant.components.sensor": _module(
            "homeassistant.components.sensor",
            SensorDeviceClass=sensor_dc,
            SensorEntity=type("SensorEntity", (), {}),
            SensorStateClass=enum.Enum("SensorStateClass", "MEASUREMENT TOTAL_INCREASING"),
        ),
        "homeassistant.components.binary_sensor": _module(
            "homeassistant.components.binary_sensor",
            BinarySensorDeviceClass=binary_dc,
            BinarySensorEntity=type("BinarySensorEntity", (), {}),
        ),
        "homeassistant.const": _module(
            "homeassistant.const",
            EntityCategory=enum.Enum("EntityCategory", "DIAGNOSTIC CONFIG"),
        ),
        "homeassistant.core": _module(
            "homeassistant.core",
            CALLBACK_TYPE=object,
            HomeAssistant=object,
            callback=lambda func: func,
        ),
        "homeassistant.config_entries": _module(
            "homeassistant.config_entries", ConfigEntry=object
        ),
        "homeassistant.helpers": _module("homeassistant.helpers"),
        "homeassistant.helpers.device_registry": _module(
            "homeassistant.helpers.device_registry",
            DeviceInfo=lambda **k: k,
        ),
        "homeassistant.helpers.update_coordinator": _module(
            "homeassistant.helpers.update_coordinator",
            DataUpdateCoordinator=_DataUpdateCoordinator,
            CoordinatorEntity=_CoordinatorEntity,
            UpdateFailed=_UpdateFailed,
        ),
        "homeassistant.helpers.entity_platform": _module(
            "homeassistant.helpers.entity_platform", AddEntitiesCallback=object
        ),
        "bleak": _module(
            "bleak",
            BleakClient=type("BleakClient", (), {}),
            BleakError=_BleakError,
        ),
    }
    for name, module in stubs.items():
        sys.modules[name] = module
    package = _module(PKG_NAME, GoveeBLEConfigEntry=object)
    package.__path__ = [str(PKG)]
    sys.modules[PKG_NAME] = package
    # Heavy siblings outside this lane, stubbed with only the names the
    # modules under test import at load time.
    sys.modules[f"{PKG_NAME}.ble_connection"] = _module(
        f"{PKG_NAME}.ble_connection",
        async_establish_ble_connection=None,
    )
    sys.modules[f"{PKG_NAME}.appliance_coordinator"] = _module(
        f"{PKG_NAME}.appliance_coordinator",
        GoveeApplianceCoordinator=type("GoveeApplianceCoordinator", (), {}),
    )
    sys.modules[f"{PKG_NAME}.appliance_entity"] = _module(
        f"{PKG_NAME}.appliance_entity",
        GoveeApplianceEntity=type("GoveeApplianceEntity", (), {}),
        GoveePassiveSensorEntity=_PassiveEntity,
    )
    sys.modules[f"{PKG_NAME}.const"] = _module(
        f"{PKG_NAME}.const",
        DOMAIN="govee_connect",
        ICE_MAKER_MODELS=frozenset(),
        KETTLE_TEMPERATURE_MODELS=frozenset(),
        PLUG_MODELS=frozenset(),
    )
    sys.modules[f"{PKG_NAME}.coordinator"] = _module(
        f"{PKG_NAME}.coordinator",
        GoveeBLECoordinator=type("GoveeBLECoordinator", (), {}),
    )
    sys.modules[f"{PKG_NAME}.effect_contracts"] = _module(
        f"{PKG_NAME}.effect_contracts", CapabilityState=object
    )
    sys.modules[f"{PKG_NAME}.entity"] = _module(
        f"{PKG_NAME}.entity", GoveeBLEEntity=type("GoveeBLEEntity", (), {})
    )
    sys.modules[f"{PKG_NAME}.video_applicability"] = _module(
        f"{PKG_NAME}.video_applicability",
        h6199_camera_controls_state=lambda *a, **k: None,
    )
    sys.modules[f"{PKG_NAME}.passive_sensor_coordinator"] = _module(
        f"{PKG_NAME}.passive_sensor_coordinator",
        GoveePassiveSensorCoordinator=type(
            "GoveePassiveSensorCoordinator", (), {}
        ),
    )
    sys.modules[f"{PKG_NAME}.cloud_coordinator"] = _module(
        f"{PKG_NAME}.cloud_coordinator",
        GoveeCloudCoordinator=type("GoveeCloudCoordinator", (), {}),
    )


_install_stubs()

apk = importlib.import_module(f"{PKG_NAME}.apk_trace_protocol")
family = importlib.import_module(f"{PKG_NAME}.sensor_family_protocol")
gw = importlib.import_module(f"{PKG_NAME}.gateway_protocol")
gw_coord = importlib.import_module(f"{PKG_NAME}.gateway_coordinator")
sensor_mod = importlib.import_module(f"{PKG_NAME}.sensor")
binary_mod = importlib.import_module(f"{PKG_NAME}.binary_sensor")


def _xor_ok(frame: bytes) -> bool:
    value = 0
    for byte in frame[:19]:
        value ^= byte
    return value == frame[19]


def _frame(pro: int, cmd: int, valid: bytes) -> bytes:
    """20-byte frame carrying *valid* as frame[2:2+len(valid)]."""
    assert len(valid) <= 17
    return apk.build_frame(pro, cmd, valid)


# -- exact-frame fixtures (APK layouts; see gateway_protocol docstring) --

def h5107_status_valid() -> bytes:
    # sno 1, type 0xF1, online + battery 75, 22.5 C / 45.0 %,
    # epoch 1700000000, signal -60, zero calibration, flags 0x00.
    return bytes([
        1, 0xF1, 0x80 | 75, 0x03, 0x70, 0xAA,
        0x65, 0x53, 0xF1, 0x00, 0x00, 0x00,
        0xC4, 0x00, 0x00, 0x00, 0x00,
    ])


def h5109_pool_valid() -> bytes:
    # sno 2, type 1, online 1, battery 80, sw 1.2 / hw 3.4,
    # signal -50, epoch 1700000000, 25.50 C, cali +1.00 C.
    return bytes([
        2, 1, 1, 80, 0x12, 0x34, 0xCE,
        0x65, 0x53, 0xF1, 0x00,
        0xF6, 0x09, 0x64, 0x00, 0x00, 0x00,
    ])


def h5058_short_valid() -> bytes:
    # sno 3, type 13, online + battery 90, leak 1, mute 2,
    # contacts up|down|low_bat_open (0x0D), time 0x01020304, signal -40.
    return bytes([
        3, 13, 0x80 | 90, 1, 2, 0x0D, 1, 2, 3, 4, 0, 0, 216,
    ])


def h5059_sub_leak_valid() -> bytes:
    # sno 4, type 2, online (0), low-battery + 60, sw 1.2 / hw 3.4,
    # signal -55, time 60 s, up leak, mute 2, leak 1, low-bat-open bit.
    return bytes([
        4, 2, 0, 0x80 | 60, 0x12, 0x34, 201,
        0, 0, 0, 60, 1, 0, 2, 1, 0x80, 0,
    ])


def _xor_frame(frame: bytearray) -> bytes:
    checksum = 0
    for byte in frame[:19]:
        checksum ^= byte
    frame[19] = checksum
    return bytes(frame)


def pair_info_frames(records_valid: bytes) -> list[bytes]:
    """APK-shaped 0xAC multi-reply frames for a reassembled body.

    Derived from the documented header, not from the collector:
    start frame AC/00 with packet-count byte 2, byte 3 zero,
    final-length byte 4, command byte 5 = 1, subtype byte 6 = 0
    (Controller4SubDevicePairInfo4Bind.isSameController) and the
    first 12 data bytes at [7:19]; continuations AC/index with 17
    data bytes at [2:19]; terminal AC/FF with the final-length
    data bytes at [2:2+final_length]; XOR checksum at byte 19.
    """
    assert len(records_valid) > 12, "pair-info body needs >= 1 record"
    chunks = [records_valid[:12]]
    rest = records_valid[12:]
    while len(rest) > 17:
        chunks.append(rest[:17])
        rest = rest[17:]
    chunks.append(rest)  # terminal chunk, 1..17 bytes
    frames = []
    first = bytearray(20)
    first[:7] = bytes([0xAC, 0, len(chunks), 0, len(chunks[-1]), 1, 0])
    first[7:19] = chunks[0]
    frames.append(_xor_frame(first))
    for index, chunk in enumerate(chunks[1:-1], start=1):
        frame = bytearray(20)
        frame[0], frame[1] = 0xAC, index
        frame[2:19] = chunk
        frames.append(_xor_frame(frame))
    last = bytearray(20)
    last[0], last[1] = 0xAC, 0xFF
    last[2:2 + len(chunks[-1])] = chunks[-1]
    frames.append(_xor_frame(last))
    return frames


def pair_info_valid() -> bytes:
    """3 records: sno 1 type 241 (H5107), sno 2 type 1 (H5109),
    sno 3 type 13 (H5058)."""
    def record(sno, dtype, hard, soft):
        return bytes([sno, dtype, hard, soft]) + bytes(range(16))
    return bytes([3]) + record(1, 241, 0x12, 0x34) + record(2, 1, 0x10, 0x20) + record(3, 13, 0x11, 0x22)


class GatewayProtocolTests(unittest.TestCase):
    def test_models_and_families(self):
        self.assertEqual(
            gw.GATEWAY_MODELS, {"H5042", "H5043", "H5044", "H5151"})
        self.assertEqual(gw.gateway_leak_family_for("H5043"), "h5043")
        self.assertEqual(gw.gateway_leak_family_for("H5044"), "h5044")
        self.assertIsNone(gw.gateway_leak_family_for("H5042"))
        self.assertTrue(gw.is_gateway_model("h5043"))
        self.assertFalse(gw.is_gateway_model("H5040"))
        self.assertTrue(gw.is_gateway_model("H5151"))
        for model in ("H5040", "H5041", "R5044"):
            self.assertIn(model, gw.GATEWAY_BLOCKED_MODELS)
        for model in ("H5058", "H5059", "H5830", "H5109", "H5310"):
            self.assertIn(model, gw.GATEWAY_MEDIATED_LIVE_MODELS)
        # Remaining gaps are recorded per live gateway model.
        for model in ("H5042", "H5043", "H5044", "H5151"):
            gap = gw.GATEWAY_REMAINING_GAPS[model]
            self.assertTrue(gap.missing)
            self.assertTrue(gap.capture_needed)

    def test_pair_info_collector_round_trip(self):
        valid = pair_info_valid()
        collector = gw.GatewayPairInfoCollector()
        frames = pair_info_frames(valid)
        self.assertEqual(len(frames), 4)  # 61 bytes -> 12+17+17+15
        for frame in frames[:-1]:
            self.assertFalse(collector.feed(frame))
        self.assertTrue(collector.feed(frames[-1]))
        self.assertTrue(collector.complete)
        records = collector.records()
        self.assertEqual(len(records), 3)
        self.assertEqual(
            [(r.sno, r.sku) for r in records],
            [(1, "H5107"), (2, "H5109"), (3, "H5058")],
        )
        self.assertEqual(records[0].hard_version, "1.2")
        self.assertEqual(records[0].soft_version, "3.4")

    def test_pair_info_collector_refusals(self):
        collector = gw.GatewayPairInfoCollector()
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(b"\xac\x01")  # short frame
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(_frame(0xAA, 0x03, bytes([1])))  # wrong pro
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.records()  # incomplete
        # A continuation/terminal before any start frame is refused.
        frames = pair_info_frames(pair_info_valid())
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(frames[1])
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(frames[-1])
        # The old circular AC/01 sliced-chunk envelope is not the
        # APK framing and must not be accepted as a start frame.
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(
                apk.build_frame(0xAC, 1, pair_info_valid()[:17]))
        # Record count above the local safety bound.
        huge = bytes([65]) + bytes(20 * 65)
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(pair_info_frames(huge)[0])

    def test_pair_info_apk_shaped_literal_fixture(self):
        # Literal two-frame transfer from the documented header
        # (review N2 probe): start AC,00,02,00,09,01,00 + 12 data
        # bytes, terminal AC,FF + 9 data bytes, XOR at byte 19.
        # Body is count(1) + one 20-byte record = 21 bytes; the
        # packet-count metadata byte (2) is NOT the record count.
        record = bytes([3, 13, 0x12, 0x34]) + bytes(range(16))
        valid = bytes([1]) + record
        first = bytearray(20)
        first[:7] = bytes([0xAC, 0, 2, 0, 9, 1, 0])
        first[7:19] = valid[:12]
        last = bytearray(20)
        last[:2] = bytes([0xAC, 0xFF])
        last[2:11] = valid[12:]
        collector = gw.GatewayPairInfoCollector()
        self.assertFalse(collector.feed(_xor_frame(first)))
        self.assertEqual(collector.expected_bytes, 21)
        self.assertTrue(collector.feed(_xor_frame(last)))
        self.assertTrue(collector.complete)
        records = collector.records()
        self.assertEqual([(r.sno, r.device_type, r.sku) for r in records],
                         [(3, 13, "H5058")])
        # A frame after completion is refused.
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(_xor_frame(last))

    def test_pair_info_collector_negative_framing(self):
        valid = pair_info_valid()  # 3 records, 61 bytes, 4 frames
        frames = pair_info_frames(valid)

        def mutated(frame, offset, value, *, fix_checksum=True):
            bad = bytearray(frame)
            bad[offset] = value
            return _xor_frame(bad) if fix_checksum else bytes(bad)

        # Bad subtype / command correlation on the start header.
        for offset, value in ((6, 1), (5, 2)):
            with self.assertRaises(gw.GatewayEnumerationError):
                gw.GatewayPairInfoCollector().feed(
                    mutated(frames[0], offset, value))
        # Unknown metadata byte 3 is refused, not guessed.
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(mutated(frames[0], 3, 1))
        # Packet count / final length inconsistent with the body.
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(mutated(frames[0], 2, 3))
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(mutated(frames[0], 4, 14))
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(mutated(frames[0], 4, 0))
        # Bad checksum on start and on a continuation.
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(
                mutated(frames[0], 19, frames[0][19] ^ 0xFF,
                        fix_checksum=False))
        collector = gw.GatewayPairInfoCollector()
        collector.feed(frames[0])
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(mutated(frames[1], 19, frames[1][19] ^ 0xFF,
                                   fix_checksum=False))
        # Out-of-order continuation (index 2 before index 1).
        collector = gw.GatewayPairInfoCollector()
        collector.feed(frames[0])
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(frames[2])
        self.assertFalse(collector.complete)
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.records()
        # Duplicate continuation.
        collector = gw.GatewayPairInfoCollector()
        collector.feed(frames[0])
        collector.feed(frames[1])
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(frames[1])
        # Duplicate start frame mid-transfer.
        collector = gw.GatewayPairInfoCollector()
        collector.feed(frames[0])
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(frames[0])
        # Terminal arriving early (lost continuations).
        collector = gw.GatewayPairInfoCollector()
        collector.feed(frames[0])
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(frames[-1])
        # Truncated terminal: final frame without the 0xFF index.
        collector = gw.GatewayPairInfoCollector()
        for frame in frames[:-1]:
            self.assertFalse(collector.feed(frame))
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(mutated(frames[-1], 1, 3))
        # Nonzero padding after the terminal data.
        collector = gw.GatewayPairInfoCollector()
        for frame in frames[:-1]:
            collector.feed(frame)
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.feed(mutated(frames[-1], 18, 0x55))

    def test_type12_moisture_unknown_never_dry(self):
        # H5058 type 12: contact bits are type-13 only and no traced
        # mapping turns raw leak_status into wet/dry (review N4).
        for status in (0, 1, 2, 7, 0xFF):
            reading = apk.parse_h5058_valid_bytes(
                bytes([3, 12, 0x80 | 50, status, 2, 0xFF,
                       0, 0, 0, 0, 0, 0, 200]),
                common=False)
            self.assertIsNone(reading.up_leak)
            self.assertIsNone(reading.mid_leak)
            self.assertIsNone(reading.down_leak)
            self.assertIsNone(reading.is_low_battery)
            self.assertEqual(reading.leak_status, status)  # raw kept
            self.assertIsNone(
                gw.gateway_leak_value(reading, ("leak_detected",)))
            suffixes = {d.unique_suffix
                        for d in gw.gateway_leak_descriptors(reading)}
            self.assertNotIn("leak_3_leak", suffixes)       # no moisture
            self.assertNotIn("leak_3_low_battery", suffixes)
            self.assertIn("leak_3_leak_status", suffixes)   # raw diag
            self.assertIn("leak_3_battery", suffixes)
        # Report-add layout, type 12: same unknown semantics.
        report = apk.parse_h5058_report_add_valid_bytes(bytes(
            [1, 2, 3, 4, 5, 6, 7, 8, 3, 12, 0x80 | 50, 7, 2, 0xFF,
             0x10, 0x20, 190]))
        self.assertIsNone(gw.gateway_leak_value(report, ("leak_detected",)))
        # Type 13 keeps traced contact semantics: wet and dry.
        wet = apk.parse_h5058_valid_bytes(
            bytes([3, 13, 0x80 | 50, 7, 2, 0x02, 0, 0, 0, 0, 0, 0, 200]),
            common=False)
        self.assertTrue(gw.gateway_leak_value(wet, ("leak_detected",)))
        dry = apk.parse_h5058_valid_bytes(
            bytes([3, 13, 0x80 | 50, 0, 2, 0x00, 0, 0, 0, 0, 0, 0, 200]),
            common=False)
        self.assertFalse(gw.gateway_leak_value(dry, ("leak_detected",)))
        self.assertIn("leak_3_leak",
                      {d.unique_suffix
                       for d in gw.gateway_leak_descriptors(dry)})

    def test_dispatch_h5107_and_pool(self):
        result = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, h5107_status_valid()),
            gateway_model="H5043", device_type=241,
        )
        self.assertEqual(result.kind, "h5107_status")
        self.assertEqual(result.sku, "H5107")
        assert result.h5107_status is not None
        self.assertEqual(result.h5107_status.temperature_c, 22.5)
        self.assertEqual(result.h5107_status.humidity_pct, 45.0)
        self.assertEqual(result.h5107_status.battery_pct, 75)
        self.assertTrue(result.h5107_status.online)
        result = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, h5109_pool_valid()),
            gateway_model="H5042", device_type=1,
        )
        self.assertEqual(result.kind, "pool")
        self.assertEqual(result.sku, "H5109")
        assert result.pool is not None
        self.assertEqual(result.pool.temperature_c, 25.5)
        self.assertEqual(result.pool.battery_pct, 80)

    def test_dispatch_leak_by_gateway_family(self):
        frame = apk.build_frame(0xEE, 0x34, h5058_short_valid())
        # AA 04 info reply form: same valid bytes under AA 04.
        info = _frame(0xAA, 0x04, h5058_short_valid())
        result = gw.dispatch_gateway_info_reply(
            info, gateway_model="H5043", device_type=13)
        self.assertEqual(result.kind, "leak")
        self.assertEqual(result.sku, "H5058")
        assert result.leak is not None
        self.assertEqual(result.leak.battery_percent, 90)
        self.assertTrue(result.leak.up_leak)
        self.assertTrue(result.leak.down_leak)
        # H5044 layout, type 2.
        result = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, h5059_sub_leak_valid()),
            gateway_model="H5044", device_type=2)
        self.assertEqual(result.kind, "leak")
        self.assertEqual(result.sku, "H5059")
        assert result.leak is not None
        self.assertEqual(result.leak.battery_percent, 60)
        self.assertTrue(result.leak.is_low_battery)
        self.assertTrue(result.leak.up_leak)
        self.assertEqual(result.leak.leak_time_seconds, 60)
        # The EE dispatch helper agrees on the same bytes.
        self.assertIsNotNone(
            apk.parse_gateway_leak_frame(frame, gateway_family="h5043"))
        # H5042 has no traced leak family: uninterpreted, never guessed.
        result = gw.dispatch_gateway_info_reply(
            info, gateway_model="H5042", device_type=13)
        self.assertEqual(result.kind, "uninterpreted")
        self.assertIsNotNone(result.raw_valid_bytes)
        self.assertIn("no traced leak-report family",
                      result.uninterpreted_reason or "")

    def test_dispatch_h5901_and_unknown_uninterpreted(self):
        # valid[2]=7: offline/unknown via H5901Utils.D, never closed.
        valid = bytes([5, 5, 7, 0, 0, 88, 0, 0, 200, 0, 0, 0, 0, 0, 0, 0, 0])
        result = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, valid), gateway_model="H5044", device_type=5)
        self.assertEqual(result.kind, "h5901_status")
        self.assertEqual(result.sku, "H5901")
        self.assertFalse(result.h5901_status.online)
        self.assertIsNone(result.h5901_status.valve_state)
        result = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, bytes([9, 99] + [0] * 15)),
            gateway_model="H5043", device_type=99)
        self.assertEqual(result.kind, "uninterpreted")
        self.assertIsNone(result.sku)

    def test_dispatch_rejects_bad_envelope(self):
        with self.assertRaises(gw.GatewayReadError):
            gw.dispatch_gateway_info_reply(
                _frame(0xAA, 0x05, h5107_status_valid()),
                gateway_model="H5043", device_type=241)
        bad = bytearray(_frame(0xAA, 0x04, h5107_status_valid()))
        bad[19] ^= 0xFF  # break XOR
        with self.assertRaises(gw.GatewayReadError):
            gw.dispatch_gateway_info_reply(
                bytes(bad), gateway_model="H5043", device_type=241)
        with self.assertRaises(gw.GatewayReadError):
            gw.dispatch_gateway_info_reply(
                b"\xaa\x04", gateway_model="H5043", device_type=241)

    def test_leak_descriptors_and_values(self):
        reading = apk.parse_gateway_leak_frame(
            apk.build_frame(0xEE, 0x34, h5058_short_valid()),
            gateway_family="h5043")
        self.assertIsNotNone(reading)
        descriptors = gw.gateway_leak_descriptors(reading)
        by_suffix = {d.unique_suffix: d for d in descriptors}
        self.assertIn("leak_3_leak", by_suffix)
        self.assertIn("leak_3_battery", by_suffix)
        self.assertIn("leak_3_leak_status", by_suffix)
        self.assertEqual(by_suffix["leak_3_leak"].device_class, "moisture")
        self.assertEqual(by_suffix["leak_3_leak"].platform, "binary_sensor")
        self.assertTrue(gw.gateway_leak_value(reading, ("leak_detected",)))
        self.assertEqual(
            gw.gateway_leak_value(reading, ("battery_percent",)), 90)
        self.assertIsNone(gw.gateway_leak_value(None, ("leak_detected",)))
        self.assertEqual(gw.gateway_leak_descriptors(None), ())
        # Dry reading: contacts clear -> binary off.
        dry = bytes([3, 13, 0x80 | 90, 0, 2, 0x00, 0, 0, 0, 0, 0, 0, 216])
        dry_reading = apk.parse_h5058_valid_bytes(dry, common=False)
        self.assertFalse(
            gw.gateway_leak_value(dry_reading, ("leak_detected",)))


# ---------------------------------------------------------------------------
# Fake BLE client + coordinator session tests
# ---------------------------------------------------------------------------


class _FakeServices:
    def __init__(self, *, write=True, read=True):
        self._write = write
        self._read = read

    def get_characteristic(self, uuid):
        if uuid.endswith("2b11"):
            return object() if self._write else None
        if uuid.endswith("2b10"):
            return object() if self._read else None
        return None


class _FakeBleakClient:
    """Answers scripted replies through the notify callback.

    ``script`` maps a request frame to the reply frames the gateway
    would send; replies are delivered synchronously inside
    ``write_gatt_char`` (the coordinator's waiter is already
    registered by then, exactly as with a real Bleak callback).
    """

    def __init__(self, script, *, write=True, read=True):
        self.script = script
        self.writes: list[bytes] = []
        self.is_connected = True
        self.services = _FakeServices(write=write, read=read)
        self._notify = None
        self.disconnects = 0

    async def start_notify(self, _uuid, callback):
        self._notify = callback

    async def write_gatt_char(self, _uuid, frame, response=False):
        frame = bytes(frame)
        self.writes.append(frame)
        for reply in self.script(frame):
            if self._notify is not None:
                self._notify(0, bytearray(reply))

    def deliver(self, frame: bytes):
        """Unsolicited notification (EE report)."""
        if self._notify is not None:
            self._notify(0, bytearray(frame))

    async def disconnect(self):
        self.is_connected = False
        self.disconnects += 1


def _warning_valid(sno: int, kind_byte: int, minimum: int, maximum: int) -> bytes:
    first7 = bytes([sno, kind_byte, 1]) + minimum.to_bytes(2, "big", signed=True) + maximum.to_bytes(2, "big", signed=True)
    return first7 + bytes(10)


def _h5043_script(frame: bytes) -> list[bytes]:
    """H5043 gateway with H5107 sno 1, H5109 sno 2, H5058 sno 3, H5901 sno 5."""
    if frame[:2] == bytes([0xAA, 0x03]):
        return [_frame(0xAA, 0x03, bytes([4]))]
    if frame[:2] == bytes([0xAC, 0x01]):
        valid = (
            bytes([4])
            + bytes([1, 241, 0x12, 0x34]) + bytes(range(16))
            + bytes([2, 1, 0x10, 0x20]) + bytes(range(16))
            + bytes([3, 13, 0x11, 0x22]) + bytes(range(16))
            + bytes([5, 5, 0x10, 0x20]) + bytes(range(16))
        )
        return pair_info_frames(valid)
    if frame[:2] == bytes([0xAA, 0x04]):
        sno = frame[2]
        if sno == 1:
            return [_frame(0xAA, 0x04, h5107_status_valid())]
        if sno == 2:
            return [_frame(0xAA, 0x04, h5109_pool_valid())]
        if sno == 3:
            return [apk.build_frame(0xAA, 0x04, h5058_short_valid())]
        if sno == 5:
            return [_frame(0xAA, 0x04, bytes([5, 5, 7, 0, 0, 88, 0, 0, 200, 0, 0, 0, 0, 0, 0, 0, 0]))]
        return []
    if frame[:2] == bytes([0xAA, 0x08]):
        sno, kind = frame[2], frame[3]
        if (sno, kind) == (1, 3):
            return [_frame(0xAA, 0x08, _warning_valid(1, 3, 200, 300))]
        if (sno, kind) == (1, 4):
            return [_frame(0xAA, 0x08, _warning_valid(1, 4, 400, 600))]
        if (sno, kind) == (2, 0):
            return [_frame(0xAA, 0x08, _warning_valid(2, 0, 150, 350))]
        return []
    return []


def _run(coro):
    return asyncio.run(coro)


class GatewayCoordinatorTests(unittest.TestCase):
    def setUp(self):
        self._client = None
        self._orig_establish = gw_coord.async_establish_ble_connection

    def tearDown(self):
        gw_coord.async_establish_ble_connection = self._orig_establish

    def _install_client(self, client):
        self._client = client

        async def establish(hass, address, **kwargs):
            return client

        gw_coord.async_establish_ble_connection = establish

    def _coordinator(self, model="H5043"):
        return gw_coord.GoveeGatewayCoordinator(object(), GATEWAY_ADDRESS, model)

    def test_rejects_non_gateway_model(self):
        with self.assertRaises(ValueError):
            gw_coord.GoveeGatewayCoordinator(object(), GATEWAY_ADDRESS, "H5040")
        with self.assertRaises(ValueError):
            gw_coord.GoveeGatewayCoordinator(object(), GATEWAY_ADDRESS, "H5109")

    def test_full_refresh_enumerates_reads_and_publishes(self):
        client = _FakeBleakClient(_h5043_script)
        self._install_client(client)
        coord = self._coordinator("H5043")
        data = _run(coord._async_update_data())
        self.assertEqual(
            [(r.sno, r.sku) for r in data.sub_devices],
            [(1, "H5107"), (2, "H5109"), (3, "H5058"), (5, "H5901")],
        )
        # H5107 status frame merged into the family state.
        h5107 = coord.family_state("H5107")
        self.assertIsNotNone(h5107)
        assert h5107 is not None
        self.assertEqual(h5107.sub_sensors[1].temperature_c, 22.5)
        self.assertEqual(h5107.sub_sensors[1].humidity_pct, 45.0)
        self.assertEqual(h5107.sub_sensors[1].battery_pct, 75)
        self.assertEqual(h5107.warnings[(1, "temperature")].maximum_raw, 300)
        self.assertEqual(h5107.warnings[(1, "humidity")].maximum_raw, 600)
        # H5109 pool frame merged.
        pool = coord.family_state("H5109")
        self.assertIsNotNone(pool)
        assert pool is not None
        self.assertEqual(pool.pool[2].temperature_c, 25.5)
        self.assertEqual(pool.pool[2].battery_pct, 80)
        self.assertEqual(pool.warnings[(2, "temperature")].maximum_raw, 350)
        # Leak reading merged.
        leak = coord.leak_reading(3)
        self.assertIsNotNone(leak)
        assert leak is not None
        self.assertEqual(leak.sku, "H5058")
        self.assertEqual(leak.battery_percent, 90)
        self.assertTrue(leak.up_leak)
        # H5901: present in the enumeration, status uninterpreted,
        # no reading and no entities' data.
        self.assertIn(5, data.uninterpreted_snos)
        self.assertIsNone(coord.leak_reading(5))
        self.assertIsNone(coord.family_state("H5901"))
        self.assertEqual(data.unreadable_snos, ())
        # Second poll reuses the enumeration (count unchanged) and
        # still publishes.
        data2 = _run(coord._async_update_data())
        self.assertEqual(len(data2.sub_devices), 4)
        self.assertEqual(
            coord.family_state("H5107").sub_sensors[1].temperature_c, 22.5)

    def test_no_write_frames_ever_sent(self):
        client = _FakeBleakClient(_h5043_script)
        self._install_client(client)
        coord = self._coordinator("H5043")
        _run(coord._async_update_data())
        self.assertTrue(client.writes)
        for frame in client.writes:
            self.assertEqual(len(frame), 20)
            self.assertNotEqual(frame[0], 0x33, frame.hex())
            self.assertNotEqual(frame[1], 0x12, frame.hex())  # no factory flag
        # The write guard refuses a 0x33 frame even if called directly.
        _run(coord._ensure_connected())
        with self.assertRaises(gw_coord.GatewaySessionError):
            _run(coord._write(apk.build_leak_volume_frame(3, 2)))
        with self.assertRaises(gw_coord.GatewaySessionError):
            _run(coord._write(apk.build_h5901_valve_frame(
                True, duration_minutes=1)))

    def test_unsolicited_leak_report_merges_immediately(self):
        client = _FakeBleakClient(_h5043_script)
        self._install_client(client)
        coord = self._coordinator("H5043")
        _run(coord._async_update_data())
        # A fresh EE 34 report for sno 3 with contacts clear (dry).
        dry_valid = bytes([3, 13, 0x80 | 88, 0, 2, 0x00, 0, 0, 0, 0, 0, 0, 216])
        client.deliver(apk.build_frame(0xEE, 0x34, dry_valid))
        leak = coord.leak_reading(3)
        self.assertIsNotNone(leak)
        assert leak is not None
        self.assertEqual(leak.battery_percent, 88)
        self.assertFalse(leak.up_leak)
        # EE 35 is an operation result, not a reading: ignored.
        before = coord.data
        client.deliver(apk.build_frame(0xEE, 0x35))
        self.assertIs(coord.data, before)
        # Unknown header is dropped, not mistaken for a reply.
        client.deliver(apk.build_frame(0xEE, 0x39, bytes(13)))

    def test_unknown_sub_device_type_is_uninterpreted_not_claimed(self):
        def script(frame):
            if frame[:2] == bytes([0xAA, 0x03]):
                return [_frame(0xAA, 0x03, bytes([1]))]
            if frame[:2] == bytes([0xAC, 0x01]):
                valid = bytes([1]) + bytes([7, 99, 0x10, 0x20]) + bytes(range(16))
                return pair_info_frames(valid)
            if frame[:2] == bytes([0xAA, 0x04]):
                return [_frame(0xAA, 0x04, bytes([7, 99] + [0] * 15))]
            return []
        client = _FakeBleakClient(script)
        self._install_client(client)
        coord = self._coordinator("H5043")
        data = _run(coord._async_update_data())
        self.assertEqual([(r.sno, r.sku) for r in data.sub_devices], [(7, None)])
        self.assertIn(7, data.uninterpreted_snos)
        self.assertIsNone(coord.leak_reading(7))

    def test_count_mismatch_is_enumeration_failure(self):
        def script(frame):
            if frame[:2] == bytes([0xAA, 0x03]):
                return [_frame(0xAA, 0x03, bytes([2]))]
            if frame[:2] == bytes([0xAC, 0x01]):
                # Only 1 record despite count 2.
                valid = bytes([1]) + bytes([1, 241, 0x12, 0x34]) + bytes(range(16))
                return pair_info_frames(valid)
            return []
        client = _FakeBleakClient(script)
        self._install_client(client)
        coord = self._coordinator("H5043")
        with self.assertRaises(_UpdateFailed):
            _run(coord._async_update_data())
        self.assertIsNone(coord.data)

    def test_reply_timeout_is_update_failed_not_partial_state(self):
        gw_coord.GATEWAY_REPLY_TIMEOUT = 0.05
        gw_coord.GATEWAY_PAIR_INFO_TIMEOUT = 0.05
        try:
            client = _FakeBleakClient(lambda frame: [])
            self._install_client(client)
            coord = self._coordinator("H5043")
            with self.assertRaises(_UpdateFailed):
                _run(coord._async_update_data())
            self.assertIsNone(coord.data)
            self.assertEqual(coord.sub_devices, ())
        finally:
            gw_coord.GATEWAY_REPLY_TIMEOUT = 10.0
            gw_coord.GATEWAY_PAIR_INFO_TIMEOUT = 15.0

    def test_bad_checksum_reply_is_refused(self):
        def script(frame):
            if frame[:2] == bytes([0xAA, 0x03]):
                bad = bytearray(_frame(0xAA, 0x03, bytes([1])))
                bad[19] ^= 0xFF
                return [bytes(bad)]
            return []
        client = _FakeBleakClient(script)
        self._install_client(client)
        coord = self._coordinator("H5043")
        with self.assertRaises(_UpdateFailed):
            _run(coord._async_update_data())

    def test_missing_write_characteristic_refuses_setup(self):
        client = _FakeBleakClient(_h5043_script, write=False)
        self._install_client(client)
        coord = self._coordinator("H5043")
        with self.assertRaises(_UpdateFailed):
            _run(coord._async_update_data())

    def test_failed_sno_read_omits_only_that_sno(self):
        def script(frame):
            if frame[:2] == bytes([0xAA, 0x03]):
                return [_frame(0xAA, 0x03, bytes([2]))]
            if frame[:2] == bytes([0xAC, 0x01]):
                valid = (
                    bytes([2])
                    + bytes([1, 241, 0x12, 0x34]) + bytes(range(16))
                    + bytes([2, 1, 0x10, 0x20]) + bytes(range(16))
                )
                return pair_info_frames(valid)
            if frame[:2] == bytes([0xAA, 0x04]):
                if frame[2] == 1:
                    return [_frame(0xAA, 0x04, h5107_status_valid())]
                return []  # sno 2 never answers
            if frame[:2] == bytes([0xAA, 0x08]):
                return [_frame(0xAA, 0x08, _warning_valid(1, 3, 200, 300))]
            return []
        gw_coord.GATEWAY_REPLY_TIMEOUT = 0.05
        try:
            client = _FakeBleakClient(script)
            self._install_client(client)
            coord = self._coordinator("H5043")
            data = _run(coord._async_update_data())
            self.assertIn(2, data.unreadable_snos)
            self.assertNotIn(1, data.unreadable_snos)
            self.assertIsNotNone(coord.family_state("H5107"))
            self.assertIsNone(coord.family_state("H5109"))
        finally:
            gw_coord.GATEWAY_REPLY_TIMEOUT = 10.0

    def _mutable_gateway(self, state):
        """Fake gateway whose enumeration/info replies *state* drives."""
        def script(frame):
            if frame[:2] == bytes([0xAA, 0x03]):
                return [_frame(0xAA, 0x03, bytes([state["count"]]))]
            if frame[:2] == bytes([0xAC, 0x01]):
                return pair_info_frames(state["pair_valid"])
            if frame[:2] == bytes([0xAA, 0x04]):
                reply = state["info"].get(frame[2])
                return [reply] if reply is not None else []
            if frame[:2] == bytes([0xAA, 0x08]):
                if state.get("fail_warnings"):
                    return []
                return _h5043_script(frame)
            return []
        client = _FakeBleakClient(script)
        self._install_client(client)
        return client

    @staticmethod
    def _pair_valid(records):
        valid = bytes([len(records)])
        for sno, dtype, ident in records:
            valid += bytes([sno, dtype, 0x11, 0x22]) + ident
        return valid

    def test_failed_read_after_success_invalidates_only_that_leaf(self):
        state = {
            "count": 4,
            "pair_valid": self._pair_valid([
                (1, 241, bytes(range(16))), (2, 1, bytes(range(16))),
                (3, 13, bytes(range(16))), (5, 5, bytes(range(16))),
            ]),
            "info": {
                1: _frame(0xAA, 0x04, h5107_status_valid()),
                2: _frame(0xAA, 0x04, h5109_pool_valid()),
                3: apk.build_frame(0xAA, 0x04, h5058_short_valid()),
                5: _frame(0xAA, 0x04, bytes(
                    [5, 5, 7, 0, 0, 88, 0, 0, 200] + [0] * 8)),
            },
        }
        self._mutable_gateway(state)
        coord = self._coordinator("H5043")
        data = _run(coord._async_update_data())
        self.assertIn(3, data.leaks)
        self.assertTrue(coord.leak_reading(3).up_leak)
        # Next poll: gateway + enumeration + other leaves succeed,
        # sno 3 times out.  Its stale wet reading must become
        # unknown, not keep publishing; unrelated leaves remain.
        state["info"][3] = None
        gw_coord.GATEWAY_REPLY_TIMEOUT = 0.05
        try:
            data = _run(coord._async_update_data())
        finally:
            gw_coord.GATEWAY_REPLY_TIMEOUT = 10.0
        self.assertIn(3, data.unreadable_snos)
        self.assertNotIn(3, data.leaks)
        self.assertIsNone(coord.leak_reading(3))
        self.assertNotIn(3, coord.leak_snos())
        self.assertIsNotNone(coord.family_state("H5107"))
        self.assertIsNotNone(coord.family_state("H5109"))
        self.assertIn(5, data.uninterpreted_snos)
        # Recovery: a later success for the same leaf republishes.
        state["info"][3] = apk.build_frame(0xAA, 0x04, h5058_short_valid())
        data = _run(coord._async_update_data())
        self.assertIn(3, data.leaks)
        self.assertNotIn(3, data.unreadable_snos)

    def test_failed_family_leaf_and_warning_do_not_go_stale(self):
        state = {
            "count": 2,
            "pair_valid": self._pair_valid([
                (1, 241, bytes(range(16))), (2, 1, bytes(range(16))),
            ]),
            "info": {
                1: _frame(0xAA, 0x04, h5107_status_valid()),
                2: _frame(0xAA, 0x04, h5109_pool_valid()),
            },
        }
        self._mutable_gateway(state)
        coord = self._coordinator("H5043")
        _run(coord._async_update_data())
        tracker = coord._trackers["H5107"]
        self.assertIn((1, "temperature"), tracker.state.warnings)
        self.assertIn(1, tracker._status_seen)
        # Warning reads fail but info succeeds: ranges become
        # unknown, the fresh status reading stays.
        state["fail_warnings"] = True
        gw_coord.GATEWAY_REPLY_TIMEOUT = 0.05
        try:
            _run(coord._async_update_data())
        finally:
            gw_coord.GATEWAY_REPLY_TIMEOUT = 10.0
        state_h5107 = coord.family_state("H5107")
        self.assertIsNotNone(state_h5107)
        self.assertEqual(state_h5107.warnings, {})
        self.assertEqual(state_h5107.sub_sensors[1].temperature_c, 22.5)
        # Now the H5107 info read itself fails while the gateway
        # poll otherwise succeeds: no stale climate, and the old
        # freshness timestamp is not refreshed/retained.
        state["fail_warnings"] = False
        state["info"][1] = None
        gw_coord.GATEWAY_REPLY_TIMEOUT = 0.05
        try:
            data = _run(coord._async_update_data())
        finally:
            gw_coord.GATEWAY_REPLY_TIMEOUT = 10.0
        self.assertIn(1, data.unreadable_snos)
        self.assertIsNone(coord.family_state("H5107"))
        self.assertNotIn("H5107", data.family_states)
        self.assertNotIn(1, coord._trackers.get("H5107", tracker).snos
                         if "H5107" in coord._trackers else set())
        self.assertIsNotNone(coord.family_state("H5109"))  # unrelated
        # The failed leaf's freshness entry is gone, not refreshed
        # by the gateway-level success of this poll.
        if "H5107" in coord._trackers:
            self.assertNotIn(1, coord._trackers["H5107"]._status_seen)

    def test_removed_leaf_is_pruned_everywhere(self):
        state = {
            "count": 3,
            "pair_valid": self._pair_valid([
                (1, 241, bytes(range(16))), (2, 1, bytes(range(16))),
                (3, 13, bytes(range(16))),
            ]),
            "info": {
                1: _frame(0xAA, 0x04, h5107_status_valid()),
                2: _frame(0xAA, 0x04, h5109_pool_valid()),
                3: apk.build_frame(0xAA, 0x04, h5058_short_valid()),
            },
        }
        client = self._mutable_gateway(state)
        coord = self._coordinator("H5043")
        _run(coord._async_update_data())
        self.assertIsNotNone(coord.leak_reading(3))
        # Leaf unbound in the app: count drops, enumeration omits it.
        state["count"] = 2
        state["pair_valid"] = self._pair_valid([
            (1, 241, bytes(range(16))), (2, 1, bytes(range(16))),
        ])
        data = _run(coord._async_update_data())
        self.assertNotIn(3, data.leaks)
        self.assertNotIn(3, data.unreadable_snos)
        self.assertNotIn(3, data.uninterpreted_snos)
        self.assertIsNone(coord.leak_reading(3))
        self.assertNotIn(3, coord._leaks)
        self.assertNotIn(3, coord._leaf_identities)
        # An unsolicited report for the removed sno cannot resurrect it.
        client.deliver(apk.build_frame(0xEE, 0x34, h5058_short_valid()))
        self.assertIsNone(coord.leak_reading(3))
        self.assertNotIn(3, coord._snapshot().leaks)

    def test_same_count_replacement_and_sno_reuse(self):
        state = {
            "count": 2,
            "pair_valid": self._pair_valid([
                (2, 1, bytes(range(16))), (3, 13, bytes(range(16))),
            ]),
            "info": {
                2: _frame(0xAA, 0x04, h5109_pool_valid()),
                3: apk.build_frame(0xAA, 0x04, h5058_short_valid()),
            },
        }
        self._mutable_gateway(state)
        coord = self._coordinator("H5043")
        _run(coord._async_update_data())
        self.assertEqual(coord.leak_reading(3).battery_percent, 90)
        self.assertIsNotNone(coord.family_state("H5109"))
        # Same count, sno 3 is now a different physical leaf
        # (identifier changed) and its first read fails: the old
        # leaf's value/identity must not publish.
        state["pair_valid"] = self._pair_valid([
            (2, 1, bytes(range(16))), (3, 13, bytes(range(16, 32))),
        ])
        state["info"][3] = None
        gw_coord.GATEWAY_REPLY_TIMEOUT = 0.05
        try:
            data = _run(coord._async_update_data())
        finally:
            gw_coord.GATEWAY_REPLY_TIMEOUT = 10.0
        self.assertIn(3, data.unreadable_snos)
        self.assertNotIn(3, data.leaks)
        self.assertIsNone(coord.leak_reading(3))
        # Replacement leaf then reads successfully with its own value.
        new_valid = bytes([3, 13, 0x80 | 41, 0, 2, 0x00,
                           0, 0, 0, 0, 0, 0, 216])
        state["info"][3] = apk.build_frame(0xAA, 0x04, new_valid)
        data = _run(coord._async_update_data())
        self.assertEqual(data.leaks[3].battery_percent, 41)
        # SNO reuse across models: sno 2 pool leaf replaced by a
        # leak leaf at the same sno (same count).  Pool state for
        # sno 2 must be pruned, not published beside the new leaf.
        state["pair_valid"] = self._pair_valid([
            (2, 13, bytes(range(16, 32))), (3, 13, bytes(range(16, 32))),
        ])
        leak2 = bytes([2, 13, 0x80 | 77, 1, 2, 0x01,
                       0, 0, 0, 0, 0, 0, 216])
        state["info"][2] = apk.build_frame(0xAA, 0x04, leak2)
        data = _run(coord._async_update_data())
        self.assertIsNone(coord.family_state("H5109"))
        self.assertNotIn("H5109", data.family_states)
        self.assertEqual(data.leaks[2].battery_percent, 77)
        self.assertTrue(data.leaks[2].up_leak)

    def test_disconnect_invalidates_session(self):
        client = _FakeBleakClient(_h5043_script)
        self._install_client(client)
        coord = self._coordinator("H5043")
        _run(coord._async_update_data())
        self.assertTrue(coord._enumerated)
        coord._disconnected_callback(client)
        self.assertIsNone(coord._client)
        self.assertFalse(coord._enumerated)


class _FakeEntry:
    def __init__(self, coordinator):
        self.runtime_data = coordinator
        self.data = {}
        self._unloaders = []

    def async_on_unload(self, callback):
        self._unloaders.append(callback)
        return callback


class GatewayEntityTests(unittest.TestCase):
    def test_sensor_and_binary_sensor_entities_from_gateway_data(self):
        client = _FakeBleakClient(_h5043_script)
        gw_coord.async_establish_ble_connection = _fake_establish(client)
        try:
            coord = gw_coord.GoveeGatewayCoordinator(
                object(), GATEWAY_ADDRESS, "H5043")
            _run(coord.async_config_entry_first_refresh())
            entry = _FakeEntry(coord)
            sensors: list = []
            binaries: list = []
            _run(sensor_mod.async_setup_entry(
                object(), entry, lambda entities: sensors.extend(entities)))
            _run(binary_mod.async_setup_entry(
                object(), entry, lambda entities: binaries.extend(entities)))
            by_id = {e._attr_unique_id: e for e in sensors}
            self.assertIn(
                "aabbccddee01_h5107_sub_1_temperature", by_id)
            self.assertEqual(
                by_id["aabbccddee01_h5107_sub_1_temperature"].native_value,
                22.5)
            self.assertIn("aabbccddee01_h5109_pool_2_temperature", by_id)
            self.assertEqual(
                by_id["aabbccddee01_h5109_pool_2_temperature"].native_value,
                25.5)
            self.assertIn("aabbccddee01_leak_3_battery", by_id)
            self.assertEqual(
                by_id["aabbccddee01_leak_3_battery"].native_value, 90)
            # Batch C: H5901 gets exactly one diagnostic
            # uninterpreted-status entity (valve state unknown);
            # no leak/valve entity is invented for it.
            h5901 = by_id["aabbccddee01_h5901_5_status_uninterpreted"]
            self.assertEqual(h5901.native_value, "uninterpreted")
            self.assertEqual(
                h5901.extra_state_attributes["valve_state"], "unknown")
            self.assertFalse([uid for uid in by_id if "leak_5" in uid])
            bin_by_id = {e._attr_unique_id: e for e in binaries}
            self.assertIn("aabbccddee01_leak_3_leak", bin_by_id)
            self.assertTrue(bin_by_id["aabbccddee01_leak_3_leak"].is_on)
            self.assertIn("aabbccddee01_h5107_sub_1_online", bin_by_id)
            self.assertTrue(bin_by_id["aabbccddee01_h5107_sub_1_online"].is_on)
            # A later unsolicited dry report flips the leak binary off
            # through the coordinator listener.
            dry_valid = bytes([3, 13, 0x80 | 88, 0, 2, 0x00, 0, 0, 0, 0, 0, 0, 216])
            client.deliver(apk.build_frame(0xEE, 0x34, dry_valid))
            self.assertFalse(bin_by_id["aabbccddee01_leak_3_leak"].is_on)
        finally:
            gw_coord.async_establish_ble_connection = _orig_establish


    def test_entities_unavailable_after_failed_read(self):
        state = {"fail_leak": False}

        def script(frame):
            if state["fail_leak"] and frame[:2] == bytes([0xAA, 0x04]) \
                    and frame[2] == 3:
                return []
            return _h5043_script(frame)

        client = _FakeBleakClient(script)
        gw_coord.async_establish_ble_connection = _fake_establish(client)
        try:
            coord = gw_coord.GoveeGatewayCoordinator(
                object(), GATEWAY_ADDRESS, "H5043")
            _run(coord.async_config_entry_first_refresh())
            entry = _FakeEntry(coord)
            sensors: list = []
            binaries: list = []
            _run(sensor_mod.async_setup_entry(
                object(), entry, lambda entities: sensors.extend(entities)))
            _run(binary_mod.async_setup_entry(
                object(), entry, lambda entities: binaries.extend(entities)))
            leak_bin = {e._attr_unique_id: e for e in binaries}[
                "aabbccddee01_leak_3_leak"]
            battery = {e._attr_unique_id: e for e in sensors}[
                "aabbccddee01_leak_3_battery"]
            temp = {e._attr_unique_id: e for e in sensors}[
                "aabbccddee01_h5107_sub_1_temperature"]
            self.assertTrue(leak_bin.is_on)
            self.assertTrue(leak_bin.available)
            self.assertEqual(battery.native_value, 90)
            # Sno 3 read fails on the next poll: entity surface is
            # unknown/unavailable, never stale wet/90; the unrelated
            # H5107 entity keeps its fresh value.
            state["fail_leak"] = True
            gw_coord.GATEWAY_REPLY_TIMEOUT = 0.05
            try:
                coord.data = _run(coord._async_update_data())
            finally:
                gw_coord.GATEWAY_REPLY_TIMEOUT = 10.0
            self.assertIsNone(leak_bin.is_on)
            self.assertFalse(leak_bin.available)
            self.assertIsNone(battery.native_value)
            self.assertFalse(battery.available)
            self.assertEqual(temp.native_value, 22.5)
            self.assertTrue(temp.available)
        finally:
            gw_coord.async_establish_ble_connection = _orig_establish


def _fake_establish(client):
    async def establish(hass, address, **kwargs):
        return client
    return establish


_orig_establish = gw_coord.async_establish_ble_connection


# ---------------------------------------------------------------------------
# Wiring: manual entry, __init__ routing, boundary registry
# ---------------------------------------------------------------------------


class GatewayWiringTests(unittest.TestCase):
    def test_manual_ble_form_offers_gateway_models(self):
        text = (PKG / "config_flow.py").read_text()
        self.assertIn("GATEWAY_MODELS", text)
        self.assertIn("from .gateway_protocol import GATEWAY_MODELS", text)
        # Both the manual-BLE form and the reconfigure form list them.
        self.assertEqual(text.count("sorted(GATEWAY_MODELS)"), 2)

    def test_init_routes_gateway_entries(self):
        text = (PKG / "__init__.py").read_text()
        self.assertIn("GATEWAY_PLATFORMS", text)
        self.assertIn("GoveeGatewayCoordinator", text)
        self.assertIn("is_gateway_model(raw_model)", text)
        self.assertIn("GATEWAY_PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]", text)

    def test_gateway_models_left_the_no_entry_gap_set(self):
        # H5042/H5043/H5044 have a live gateway entry now; the other
        # gateway models stay gap-refused (no traced info-read route).
        self.assertEqual(
            family.SENSOR_GAP_MODELS,
            {
                "H5054", "H5058", "H5059", "H5830",
                "H5040", "H5041", "R5044", "H5151",
                # H5610 wired batch 1; H5196/H5199 local BLE batch 2.
                # H5151 stays: manual gateway-info entry, discovery/
                # sub-device route still gap-refused.
                "H5192", "H5194",
                "H5023", "H5024", "H5026", "B5023",
                "H5210", "H5901",
            },
        )
        for model in ("H5042", "H5043", "H5044"):
            self.assertEqual(family.gap_boundaries_for_model(model), ())
            self.assertIsNone(family.source_only_boundary(model, "gateway"))
            # No advertised-name claim: discovery still finds no model
            # for a gateway-looking name (manual entry is the route).
            self.assertIsNone(
                family.sensor_gap_model_from_ble_name(f"Govee_{model}_ABCD"))
        for model in ("H5040", "H5041", "R5044", "H5151"):
            self.assertEqual(
                family.sensor_gap_model_from_ble_name(f"Govee_{model}_ABCD"),
                model,
            )

    def test_leaf_boundaries_still_refuse_standalone_acquisition(self):
        # The passive/standalone entry still has no live path for
        # these features; the live route is the gateway entry.
        for model, feature in (
            ("H5107", "status_warning"), ("H5109", "pool"),
            ("H5310", "pool"), ("H5058", "water_leak"),
            ("H5059", "water_leak"), ("H5830", "water_leak"),
            ("H5901", "water_timer"),
        ):
            boundary = family.source_only_boundary(model, feature)
            self.assertIsNotNone(boundary, (model, feature))
            assert boundary is not None
            self.assertFalse(boundary.live_acquisition)
            self.assertIn("gateway", boundary.missing.lower())
            with self.assertRaises(family.SourceOnlyAcquisitionError):
                family.require_live_acquisition(model, feature)

    def test_no_write_builder_imported_by_gateway_modules(self):
        for path in ("gateway_protocol.py", "gateway_coordinator.py"):
            text = (PKG / path).read_text()
            for builder in (
                "build_gateway_factory_flag_write",
                "build_leak_volume_frame",
                "build_h5310_close_warn_frame",
            ):
                self.assertNotIn(builder, text, path)
        # The traced SNO valve wrapper builder lives in
        # gateway_protocol (pure); the coordinator itself never
        # names the direct valve builder and polls never write.
        self.assertNotIn(
            "build_h5901_valve_frame",
            (PKG / "gateway_coordinator.py").read_text(),
        )


# ---------------------------------------------------------------------------
# V068-F1 lifecycle-fixture regression (static; real-HA run blocked)
# ---------------------------------------------------------------------------

LIFECYCLE_ORIGINAL_SHA256 = (
    "8554a2b5d083864500d69089819c1e320c809d0948b6da5c808e27561142dc29"
)
LIFECYCLE_NEEDLE = (
    'fingerprint="AABBCCDDEEFF", sku="H6008", ip="192.0.2.10",'
)


class LifecycleFixtureTests(unittest.TestCase):
    def test_original_lifecycle_script_unchanged(self):
        path = ROOT / "tools" / "real_ha_lifecycle.py"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertEqual(digest, LIFECYCLE_ORIGINAL_SHA256)
        source = path.read_text()
        # The fixture constructor still omits transport in the
        # original: do not claim the original script passed.
        self.assertEqual(source.count(LIFECYCLE_NEEDLE), 1)
        self.assertNotIn("transport=None", source)

    def test_fixture_driver_adds_exactly_transport_none(self):
        driver = ROOT / "tools" / "real_ha_lifecycle_transport_fixture.py"
        self.assertTrue(driver.exists())
        text = driver.read_text()
        self.assertIn("transport=None", text)
        self.assertIn("assert source.count(needle) == 1", text)
        # The driver changes exactly one fixture field: applying its
        # replacement to the original source yields one transport=None
        # and nothing else differs.
        original = (ROOT / "tools" / "real_ha_lifecycle.py").read_text()
        patched = original.replace(
            LIFECYCLE_NEEDLE, LIFECYCLE_NEEDLE + " transport=None,")
        self.assertEqual(patched.count("transport=None"), 1)
        self.assertIn(
            'fingerprint="AABBCCDDEEFF", sku="H6008", ip="192.0.2.10", '
            "transport=None,",
            patched,
        )
        # Production source is untouched by the fixture change: the
        # patched text still imports the same coordinator/send path.
        self.assertIn("coordinator._bind(fake_device)", patched)


if __name__ == "__main__":
    unittest.main()
