"""Investigation batch 4: H5151 legacy GATT + H5901 SNO gateway.

Exact-frame tests from the uncle investigation packet 2026-12-13
(recovered 7.5.30 h5151-transport / h5901, 7.6.21 h5151
controllers; hashes verified against SHA256SUMS.json).  Offline
only, fake BLE client: no valve is operated on hardware, and the
guarded valve path is exercised only against scripted frames.
"""

from __future__ import annotations

import asyncio
import enum
import importlib
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gcinv4"
ADDRESS = "AA:BB:CC:DD:EE:02"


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
        pass


class _PassiveEntity(_CoordinatorEntity):
    @property
    def available(self):
        return self.coordinator.data is not None and super().available


def _install_stubs():
    stubs = {
        "homeassistant": _module("homeassistant"),
        "homeassistant.components": _module("homeassistant.components"),
        "homeassistant.components.sensor": _module(
            "homeassistant.components.sensor",
            SensorDeviceClass=enum.Enum(
                "SensorDeviceClass", "TEMPERATURE HUMIDITY BATTERY CO2 PM25 ENUM SIGNAL_STRENGTH"
            ),
            SensorEntity=type("SensorEntity", (), {}),
            SensorStateClass=enum.Enum(
                "SensorStateClass", "MEASUREMENT TOTAL_INCREASING"
            ),
        ),
        "homeassistant.components.binary_sensor": _module(
            "homeassistant.components.binary_sensor",
            BinarySensorDeviceClass=enum.Enum(
                "BinarySensorDeviceClass",
                "OCCUPANCY MOTION WINDOW PRESENCE CONNECTIVITY PROBLEM "
                "MOISTURE BATTERY",
            ),
            BinarySensorEntity=type("BinarySensorEntity", (), {}),
        ),
        "homeassistant.const": _module(
            "homeassistant.const",
            EntityCategory=enum.Enum("EntityCategory", "DIAGNOSTIC CONFIG"),
        ),
        "homeassistant.core": _module(
            "homeassistant.core", HomeAssistant=object,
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
            "homeassistant.helpers.entity_platform",
            AddEntitiesCallback=object,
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
    sys.modules[f"{PKG_NAME}.ble_connection"] = _module(
        f"{PKG_NAME}.ble_connection", async_establish_ble_connection=None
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
        f"{PKG_NAME}.const", DOMAIN="govee_connect",
        ICE_MAKER_MODELS=frozenset(), KETTLE_TEMPERATURE_MODELS=frozenset(),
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
h5151 = importlib.import_module(f"{PKG_NAME}.h5151_protocol")
gw = importlib.import_module(f"{PKG_NAME}.gateway_protocol")
blocked = importlib.import_module(f"{PKG_NAME}.gateway_blocked")
valve_mod = importlib.import_module(f"{PKG_NAME}.h5901_valve")
gw_coord = importlib.import_module(f"{PKG_NAME}.gateway_coordinator")
sensor_mod = importlib.import_module(f"{PKG_NAME}.sensor")
binary_mod = importlib.import_module(f"{PKG_NAME}.binary_sensor")


def _run(coro):
    return asyncio.run(coro)


def h5901_valid(sno=7, *, online=True, valve=True):
    valid = bytearray(17)
    valid[0] = sno
    valid[1] = 5
    valid[2] = 0 if online else 1
    valid[3] = 80
    valid[6] = 0xFC  # signal -4 signed
    valid[7:11] = (1700000000).to_bytes(4, "big")
    valid[11] = 0x15  # long-life + flow alarm + smart water
    valid[12] = 2
    valid[13:15] = (0x1234).to_bytes(2, "little")
    valid[15] = 0xC0 | (3 << 1) | (1 if valve else 0)
    valid[16] = 9
    return bytes(valid)


class H5151ProtocolTests(unittest.TestCase):
    def test_legacy_gatt_and_constants_exact(self):
        self.assertEqual(
            h5151.H5151_SERVICE_UUID,
            "494e5445-4c4c-495f-524f-434b535f4857",
        )
        self.assertTrue(h5151.H5151_WRITE_UUID.endswith("2011"))
        self.assertTrue(h5151.H5151_NOTIFY_UUID.endswith("2012"))
        self.assertTrue(
            h5151.H5151_OTHER_GATEWAY_SERVICE_UUID.endswith("1910")
        )
        self.assertEqual(h5151.H5151_GOODS_TYPE, 65)
        self.assertEqual(h5151.H5151_PACT, (1, 1))
        c = h5151.H5151_CONSTANTS
        self.assertEqual(
            (c["SINGLE_READ"], c["SINGLE_WRITE"], c["MULTIPLE_READ"],
             c["MULTIPLE_WRITE"], c["NOTIFY"]),
            (0xAA, 0x33, 0xA2, 0xA3, 0xEE),
        )
        self.assertEqual(c["SINGLE_INDICATOR"], 33)
        self.assertEqual(c["SINGLE_TEM_HUM"], 10)
        self.assertEqual(c["SINGLE_SYNC_TIME"], 16)
        self.assertEqual(c["MULTI_SUB_DEVICE_UUID"], 4)
        self.assertEqual(c["MULTI_SUB_DEVICE_TH"], 5)

    def test_read_frames_exact_and_writes_never_polled(self):
        self.assertEqual(
            h5151.build_h5151_read_frame("indicator").hex(),
            "aa21" + "00" * 17 + "8b",
        )
        for name, cmd in h5151.H5151_READ_SPECS:
            frame = h5151.build_h5151_read_frame(name)
            self.assertEqual(frame[:2], bytes([0xAA, cmd]))
            self.assertEqual(len(frame), 20)
        self.assertEqual(
            h5151.build_h5151_heartbeat_frame()[:2], bytes([0xAA, 1])
        )
        for name in h5151.H5151_WRITE_COMMANDS_NEVER_POLLED:
            with self.assertRaises(ValueError):
                h5151.build_h5151_read_frame(name)
        # Compose order minus sync-time write.
        self.assertEqual(
            [cmd for _n, cmd in h5151.H5151_READ_SPECS],
            [33, 12, 11, 14, 13, 15],
        )

    def test_parse_replies_and_malformed(self):
        on = apk.build_frame(0xAA, 33, bytes([1]))
        info = h5151.parse_h5151_read_reply("indicator", on)
        self.assertTrue(info.indicator_on)
        self.assertEqual(info.indicator_raw, 1)
        off = h5151.parse_h5151_read_reply(
            "indicator", apk.build_frame(0xAA, 33, bytes([7]))
        )
        self.assertFalse(off.indicator_on)  # APK: ==1 is on, else off
        self.assertEqual(off.indicator_raw, 7)
        ver = h5151.parse_h5151_read_reply(
            "software_version",
            apk.build_frame(0xAA, 12, bytes([0x12, 0x34])),
        )
        self.assertTrue(ver.software_version_raw_hex.startswith("1234"))
        self.assertEqual(len(ver.software_version_raw_hex), 34)
        bad = bytearray(on)
        bad[19] ^= 0xFF
        for frame in (bytes(bad), on[:19],
                      apk.build_frame(0xAA, 12, bytes([1])),
                      apk.build_frame(0x33, 33, bytes([1]))):
            with self.assertRaises(ValueError):
                h5151.parse_h5151_read_reply("indicator", frame)
        self.assertTrue(
            h5151.parse_h5151_wifi_notify(
                apk.build_frame(0xEE, 17, bytes([0]))
            )
        )
        self.assertFalse(
            h5151.parse_h5151_wifi_notify(
                apk.build_frame(0xEE, 17, bytes([1]))
            )
        )
        with self.assertRaises(ValueError):
            h5151.parse_h5151_wifi_notify(
                apk.build_frame(0xEE, 18, bytes([0]))
            )


class H5901ProtocolTests(unittest.TestCase):
    def test_status_parser_exact_fields(self):
        status = gw.parse_h5901_gateway_status(
            h5901_valid(), expected_sno=7
        )
        self.assertTrue(status.online)
        self.assertEqual(status.battery_percent, 80)
        self.assertEqual(status.signal, -4)
        self.assertEqual(status.gateway_timestamp, 1700000000)
        self.assertTrue(status.long_battery_life)
        self.assertFalse(status.device_switch_remind)
        self.assertTrue(status.flow_exception_alarm)
        self.assertTrue(status.smart_water_enable)
        self.assertEqual(status.error_state_raw, 2)
        self.assertEqual(status.remaining_raw, 0x1234)
        self.assertTrue(status.valve_state)
        self.assertTrue(status.valve_open_reported)
        self.assertEqual(status.run_mode, 3)
        self.assertTrue(status.gateway_warning_enable)
        self.assertTrue(status.plan_pause_enable)
        self.assertEqual(status.pause_duration_raw, 9)

    def test_offline_is_unknown_not_closed_and_sentinel(self):
        status = gw.parse_h5901_gateway_status(
            h5901_valid(online=False), expected_sno=7
        )
        self.assertFalse(status.online)
        self.assertIsNone(status.valve_state)
        self.assertIsNone(status.battery_percent)
        valid = bytearray(h5901_valid())
        valid[13:15] = b"\xff\xff"
        self.assertIsNone(
            gw.parse_h5901_gateway_status(bytes(valid)).remaining_raw
        )

    def test_status_identity_and_malformed_guards(self):
        with self.assertRaises(gw.GatewayReadError):
            gw.parse_h5901_gateway_status(h5901_valid(), expected_sno=8)
        bad_type = bytearray(h5901_valid())
        bad_type[1] = 4
        with self.assertRaises(gw.GatewayReadError):
            gw.parse_h5901_gateway_status(bytes(bad_type))
        with self.assertRaises(gw.GatewayReadError):
            gw.parse_h5901_gateway_status(h5901_valid()[:16])
        with self.assertRaises(gw.GatewayReadError):
            gw.parse_h5901_gateway_status(h5901_valid() + b"\x00")

    def test_wrapper_exact_frame(self):
        origin = apk.build_h5901_valve_frame(True, duration_minutes=90)
        wrapped = gw.build_h5901_gateway_wrapped_frame(7, origin)
        # 33 70 [sno] [origin cmd 01] [01] [90 device-minutes LE] pad XOR
        self.assertEqual(wrapped[:8], bytes.fromhex("33700701015a0000"))
        self.assertEqual(wrapped[3:19], origin[1:17])
        checksum = 0
        for byte in wrapped[:19]:
            checksum ^= byte
        self.assertEqual(checksum, wrapped[19])
        close = gw.build_h5901_gateway_valve_frame(7, False)
        self.assertEqual(close[:8], bytes.fromhex("3370070100000000"))
        with self.assertRaises(ValueError):
            gw.build_h5901_gateway_wrapped_frame(256, origin)
        with self.assertRaises(ValueError):
            gw.build_h5901_gateway_wrapped_frame(
                7, apk.build_frame(0xAA, 1)
            )
        bad = bytearray(origin)
        bad[19] ^= 1
        with self.assertRaises(ValueError):
            gw.build_h5901_gateway_wrapped_frame(7, bytes(bad))

    def test_ack_parser_and_multi_form_refusal(self):
        ack = apk.build_frame(0xEE, 0x71, bytes([7, 1]))
        parsed = gw.parse_h5901_gateway_ack(
            ack, expected_sno=7, origin_command=1
        )
        self.assertEqual((parsed.sno, parsed.echoed_command), (7, 1))
        for frame, sno, cmd in (
            (ack, 8, 1),
            (ack, 7, 2),
            (apk.build_frame(0xEE, 0x71, bytes([7, 0x36, 0])), 7, 1),
            (apk.build_frame(0xEE, 0x70, bytes([7, 1])), 7, 1),
        ):
            with self.assertRaises(gw.GatewayReadError):
                gw.parse_h5901_gateway_ack(
                    frame, expected_sno=sno, origin_command=cmd
                )

    def test_dispatch_h5044_parsed_other_gateway_uninterpreted(self):
        frame = apk.build_frame(0xAA, 0x04, h5901_valid())
        result = gw.dispatch_gateway_info_reply(
            frame, gateway_model="H5044", device_type=5
        )
        self.assertEqual(result.kind, "h5901_status")
        self.assertTrue(result.h5901_status.valve_state)
        other = gw.dispatch_gateway_info_reply(
            frame, gateway_model="H5043", device_type=5
        )
        self.assertEqual(other.kind, "uninterpreted")
        self.assertEqual(other.h5901_status.interpretation, "uninterpreted")
        self.assertIsNone(other.h5901_status.valve_state)
        self.assertIn("H5044", other.uninterpreted_reason)

    def test_descriptors_offline_has_no_valve(self):
        online = gw.h5901_descriptors(
            gw.parse_h5901_gateway_status(h5901_valid())
        )
        keys = {d.unique_suffix for d in online}
        self.assertIn("h5901_7_valve_open", keys)
        self.assertIn("h5901_7_battery", keys)
        offline = gw.h5901_descriptors(
            gw.parse_h5901_gateway_status(h5901_valid(online=False))
        )
        self.assertEqual(
            {d.value_key for d in offline}, {"interpretation", "online"}
        )


class _FakeServices:
    def get_characteristic(self, uuid):
        return object()


class _FakeClient:
    def __init__(self, script):
        self.script = script
        self.writes = []
        self.write_uuids = []
        self.notify_uuid = None
        self.is_connected = True
        self.services = _FakeServices()
        self._notify = None

    async def start_notify(self, uuid, callback):
        self.notify_uuid = uuid
        self._notify = callback

    async def write_gatt_char(self, uuid, frame, response=False):
        frame = bytes(frame)
        self.writes.append(frame)
        self.write_uuids.append(uuid)
        for reply in self.script(frame):
            if self._notify is not None:
                self._notify(0, bytearray(reply))

    def deliver(self, frame):
        self._notify(0, bytearray(frame))

    async def disconnect(self):
        self.is_connected = False


def _pair_frames(body):
    chunks = [body[:12]]
    rest = body[12:]
    while len(rest) > 17:
        chunks.append(rest[:17])
        rest = rest[17:]
    chunks.append(rest)

    def xor(frame):
        value = 0
        for byte in frame[:19]:
            value ^= byte
        frame[19] = value
        return bytes(frame)

    frames = []
    first = bytearray(20)
    first[:7] = bytes([0xAC, 0, len(chunks), 0, len(chunks[-1]), 1, 0])
    first[7:19] = chunks[0]
    frames.append(xor(first))
    for index, chunk in enumerate(chunks[1:-1], start=1):
        frame = bytearray(20)
        frame[0], frame[1] = 0xAC, index
        frame[2:19] = chunk
        frames.append(xor(frame))
    last = bytearray(20)
    last[0], last[1] = 0xAC, 0xFF
    last[2:2 + len(chunks[-1])] = chunks[-1]
    frames.append(xor(last))
    return frames


class CoordinatorTests(unittest.TestCase):
    def setUp(self):
        self._orig = gw_coord.async_establish_ble_connection

    def tearDown(self):
        gw_coord.async_establish_ble_connection = self._orig

    def _coord(self, model, script):
        client = _FakeClient(script)

        async def establish(hass, address, **kwargs):
            return client

        gw_coord.async_establish_ble_connection = establish
        return gw_coord.GoveeGatewayCoordinator(
            object(), ADDRESS, model
        ), client

    def test_h5151_poll_legacy_uuids_no_writes_entities(self):
        def script(frame):
            if frame[0] == 0xAA:
                return [apk.build_frame(0xAA, frame[1], bytes([1, 2]))]
            return []

        coord, client = self._coord("H5151", script)
        data = _run(coord._async_update_data())
        self.assertIsNotNone(data.h5151_info)
        self.assertTrue(data.h5151_info.indicator_on)
        self.assertTrue(
            data.h5151_info.software_version_raw_hex.startswith("0102")
        )
        self.assertEqual(
            [f[1] for f in client.writes], [33, 12, 11, 14, 13, 15]
        )
        self.assertTrue(all(f[0] == 0xAA for f in client.writes))
        self.assertTrue(
            all(u.endswith("2011") for u in client.write_uuids)
        )
        self.assertTrue(client.notify_uuid.endswith("2012"))
        # Wi-Fi notify merges; malformed notify dropped.
        client.deliver(apk.build_frame(0xEE, 17, bytes([0])))
        self.assertTrue(coord.h5151_info.wifi_connected)
        bad = bytearray(apk.build_frame(0xEE, 17, bytes([1])))
        bad[19] ^= 1
        client.deliver(bytes(bad))
        self.assertTrue(coord.h5151_info.wifi_connected)
        # Entities from descriptors.
        coord.data = coord._snapshot()
        added = []
        entry = types.SimpleNamespace(
            runtime_data=coord, async_on_unload=lambda cb: None
        )
        _run(sensor_mod.async_setup_entry(
            object(), entry, lambda entities: added.extend(entities)
        ))
        _run(binary_mod.async_setup_entry(
            object(), entry, lambda entities: added.extend(entities)
        ))
        names = {e._attr_name for e in added}
        self.assertTrue(any("Indicator" in n for n in names))
        self.assertTrue(any("Wi-Fi MAC (raw)" in n for n in names))
        self.assertTrue(any("Wi-Fi Connected" in n for n in names))

    def test_h5151_partial_failure_field_unknown_not_stale(self):
        state = {"fail_indicator": False}

        def script(frame):
            if frame[:2] == bytes([0xAA, 33]) and state["fail_indicator"]:
                return []
            return [apk.build_frame(0xAA, frame[1], bytes([1]))]

        coord, _client = self._coord("H5151", script)
        gw_coord.GATEWAY_REPLY_TIMEOUT = 0.05
        try:
            data = _run(coord._async_update_data())
            self.assertTrue(data.h5151_info.indicator_on)
            state["fail_indicator"] = True
            data = _run(coord._async_update_data())
            self.assertIsNone(data.h5151_info.indicator_on)
            self.assertIsNotNone(data.h5151_info.wifi_mac_raw_hex)
        finally:
            gw_coord.GATEWAY_REPLY_TIMEOUT = 10.0

    def _h5044_script(self, valve_state):
        def script(frame):
            if frame[:2] == bytes([0xAA, 0x03]):
                return [apk.build_frame(0xAA, 0x03, bytes([1]))]
            if frame[:2] == bytes([0xAC, 0x01]):
                body = bytes([1, 7, 5, 0x10, 0x20]) + bytes(range(16))
                return _pair_frames(body)
            if frame[:2] == bytes([0xAA, 0x04]):
                return [apk.build_frame(
                    0xAA, 0x04,
                    h5901_valid(valve=valve_state["open"]),
                )]
            if frame[:2] == bytes([0x33, 0x70]):
                valve_state["open"] = frame[4] == 1
                return [apk.build_frame(0xEE, 0x71, bytes([7, 1]))]
            return []

        return script

    def test_h5901_poll_unsolicited_and_entities(self):
        state = {"open": True}
        coord, client = self._coord("H5044", self._h5044_script(state))
        data = _run(coord._async_update_data())
        self.assertEqual(data.uninterpreted_snos, ())
        status = coord.h5901_status(7)
        self.assertTrue(status.online)
        self.assertTrue(status.valve_state)
        self.assertTrue(all(f[0] != 0x33 for f in client.writes))
        # Unsolicited EE34 offline: unknown, not closed.
        client.deliver(apk.build_frame(
            0xEE, 0x34, h5901_valid(online=False)
        ))
        status = coord.h5901_status(7)
        self.assertFalse(status.online)
        self.assertIsNone(status.valve_state)
        # Wrong-sno EE32 dropped.
        client.deliver(apk.build_frame(0xEE, 0x32, h5901_valid(sno=9)))
        self.assertFalse(coord.h5901_status(7).online)
        # EE71 ack recorded, publishes nothing.
        before = coord.data
        client.deliver(apk.build_frame(0xEE, 0x71, bytes([7, 1])))
        self.assertEqual(coord._h5901_last_ack, (7, 1))
        self.assertIs(coord.data, before)
        # Entities.
        coord.data = coord._snapshot()
        added = []
        entry = types.SimpleNamespace(
            runtime_data=coord, async_on_unload=lambda cb: None
        )
        _run(sensor_mod.async_setup_entry(
            object(), entry, lambda entities: added.extend(entities)
        ))
        _run(binary_mod.async_setup_entry(
            object(), entry, lambda entities: added.extend(entities)
        ))
        names = {e._attr_name for e in added}
        self.assertTrue(any("Online" in n for n in names))

    def test_h5901_valve_default_refuse_and_guarded_opt_in(self):
        state = {"open": False}
        coord, client = self._coord("H5044", self._h5044_script(state))
        _run(coord._async_update_data())
        writes_before = len(client.writes)
        with self.assertRaises(gw_coord.GatewaySessionError):
            _run(coord.async_h5901_valve(7, on=True, duration_seconds=60))
        self.assertEqual(len(client.writes), writes_before)
        result = _run(coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True
        ))
        self.assertTrue(result.readback_received)
        self.assertTrue(result.valve_state)
        sent = [f for f in client.writes if f[0] == 0x33]
        self.assertEqual(len(sent), 1)
        # 60 s facing = raw 1 device minute, never raw 60.
        self.assertEqual(sent[0][:8], bytes.fromhex("3370070101010000"))
        self.assertEqual(result.duration_minutes, 1)
        self.assertTrue(coord.h5901_status(7).valve_state)
        result = _run(coord.async_h5901_valve(
            7, on=False, opted_in=True
        ))
        self.assertFalse(result.valve_state)
        self.assertFalse(coord.h5901_status(7).valve_state)

    def test_h5901_valve_wrong_gateway_and_unknown_sno_refuse(self):
        state = {"open": False}
        coord, _client = self._coord("H5043", self._h5044_script(state))
        with self.assertRaises(gw_coord.GatewaySessionError):
            _run(coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True
            ))


class GuardedValveGatewayTests(unittest.TestCase):
    def test_gateway_readback_opposite_bit_fails_safe_close(self):
        sent = []

        async def send(frame):
            sent.append(frame)

        async def read_status(frame):
            self.assertEqual(frame[:3], bytes([0xAA, 0x04, 7]))
            # Reports closed after an open: failure -> close attempt.
            return apk.build_frame(
                0xAA, 0x04, h5901_valid(valve=False)
            )

        valve = valve_mod.GuardedH5901Valve(
            send, read_status, opted_in=True, gateway_sno=7
        )
        valve.record_status_contact()
        with self.assertRaises(valve_mod.H5901ValveError):
            _run(valve.async_open(60))
        self.assertEqual(sent[0][:4], bytes.fromhex("33700701"))
        self.assertEqual(sent[-1][:8], bytes.fromhex("3370070100000000"))

    def test_gateway_default_refuse_preserved(self):
        async def send(frame):  # pragma: no cover - must not run
            raise AssertionError("sent")

        async def read_status(frame):  # pragma: no cover
            raise AssertionError("read")

        valve = valve_mod.GuardedH5901Valve(
            send, read_status, gateway_sno=7
        )
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            _run(valve.async_close())


class RegistryTests(unittest.TestCase):
    def test_blocked_records_updated(self):
        self.assertIn("H5151", gw.GATEWAY_MODELS)
        self.assertNotIn("H5151", gw.GATEWAY_BLOCKED_MODELS)
        self.assertIsNone(blocked.gateway_entry_refusal("H5151"))
        record = blocked.gateway_blocked_record("H5151")
        self.assertEqual(record.kind, "gateway-subdevice")
        proof = {p.item: p for p in blocked.H5901_FAIL_SAFE_PROOF}
        self.assertEqual(proof["gateway-reply-mapping"].status, "traced")
        self.assertEqual(
            proof["valve-state-on-power-loss"].status, "unproven"
        )
        with self.assertRaises(blocked.H5901ValveRefused) as ctx:
            blocked.refuse_h5901_valve_write()
        self.assertNotIn("gateway-reply-mapping", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
