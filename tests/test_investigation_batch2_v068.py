"""Investigation batch 2: H5196/H5199 local BLE + account MQTT.

Exact-frame protocol tests, fake-GATT coordinator session,
entity wiring counts, and fake-transport MQTT bootstrap/session
(opt-in/default-off, redacted credentials).  Offline only;
app-traced, hardware-unverified -- no live claim.
"""

from __future__ import annotations

import asyncio
import enum
import importlib
import json
import pathlib
import struct
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gcbatch2"


def _module(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module
    return module


class _BleakError(Exception):
    pass


class _UpdateFailed(Exception):
    pass


class _Coordinator:
    def __class_getitem__(cls, item):
        return cls

    def __init__(self, hass, logger, *, name=None, update_interval=None):
        self.hass, self.data = hass, None
        self.last_update_success = True
        self.update_interval = update_interval

    def async_set_updated_data(self, data):
        self.data = data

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


def _install_stubs():
    if "homeassistant.core" in sys.modules and getattr(
        sys.modules["homeassistant.core"], "_batch2", False
    ):
        return
    _module("bleak", BleakClient=object, BleakError=_BleakError)
    _module("bleak.backends")
    _module("bleak.backends.device", BLEDevice=object)
    _module(
        "bleak_retry_connector",
        BleakClientWithServiceCache=object,
        clear_cache=lambda *a, **k: None,
        close_stale_connections_by_address=lambda *a, **k: None,
        establish_connection=lambda *a, **k: None,
    )
    _module("homeassistant")
    _module("homeassistant.components")
    _module(
        "homeassistant.components.bluetooth",
        async_last_service_info=lambda *a, **k: None,
        async_register_callback=lambda *a, **k: (lambda: None),
        BluetoothCallbackMatcher=lambda **k: k,
        BluetoothScanningMode=enum.Enum("M", "PASSIVE ACTIVE"),
    )
    core = _module(
        "homeassistant.core", HomeAssistant=object, callback=lambda f: f,
        CALLBACK_TYPE=object, _batch2=True,
    )
    _module(
        "homeassistant.const",
        EntityCategory=enum.Enum("EC", "DIAGNOSTIC CONFIG"),
        UnitOfTemperature=enum.Enum("U", {"CELSIUS": "°C"}),
        Platform=enum.Enum("P", "LIGHT SENSOR SWITCH NUMBER SELECT BINARY_SENSOR EVENT"),
        CONF_ADDRESS="address",
    )
    _module("homeassistant.helpers")
    _module(
        "homeassistant.helpers.device_registry",
        DeviceInfo=lambda **k: k,
    )
    _module(
        "homeassistant.helpers.update_coordinator",
        DataUpdateCoordinator=_Coordinator,
        CoordinatorEntity=_CoordinatorEntity,
        UpdateFailed=_UpdateFailed,
    )
    for platform, names in (
        ("binary_sensor", "BinarySensorEntity"),
        ("number", "NumberEntity"),
        ("select", "SelectEntity"),
        ("sensor", "SensorEntity"),
        ("switch", "SwitchEntity"),
    ):
        attrs = {names: object}
        if platform == "binary_sensor":
            attrs["BinarySensorDeviceClass"] = enum.Enum(
                "BDC", "CONNECTIVITY BATTERY PROBLEM")
        if platform == "number":
            attrs["NumberMode"] = enum.Enum("NM", "BOX SLIDER")
        if platform == "sensor":
            attrs["SensorDeviceClass"] = enum.Enum(
                "SDC", "TEMPERATURE BATTERY")
            attrs["SensorStateClass"] = enum.Enum("SSC", "MEASUREMENT")
        _module(f"homeassistant.components.{platform}", **attrs)
    return core


_install_stubs()
# music_semantics absolute-imports generated_protocol via the real
# package path; stub the parents so the HA-heavy __init__ never runs.
for _name, _path in (
    ("custom_components", ROOT / "custom_components"),
    ("custom_components.govee_connect", PKG),
):
    if _name not in sys.modules:
        _stub = types.ModuleType(_name)
        _stub.__path__ = [str(_path)]
        sys.modules[_name] = _stub
_pkg = types.ModuleType(PKG_NAME)
_pkg.__path__ = [str(PKG)]
sys.modules.setdefault(PKG_NAME, _pkg)
# Coordinator only needs DOMAIN from const; stub it so the test
# does not drag in the generated-protocol/kaitaistruct chain.
_const = types.ModuleType(f"{PKG_NAME}.const")
_const.DOMAIN = "govee_connect"
sys.modules.setdefault(f"{PKG_NAME}.const", _const)
proto = importlib.import_module(f"{PKG_NAME}.h5199_ble_protocol")
mqtt = importlib.import_module(f"{PKG_NAME}.account_mqtt")
coord_mod = importlib.import_module(f"{PKG_NAME}.h5199_coordinator")
entities = importlib.import_module(f"{PKG_NAME}.h5199_entities")
routes = importlib.import_module(f"{PKG_NAME}.blocked_routes")
family = importlib.import_module(f"{PKG_NAME}.sensor_family_protocol")
transport = importlib.import_module(f"{PKG_NAME}.meat_probe_transport")


def run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()
        asyncio.set_event_loop(None)


def heart_frame(model="H5199"):
    body = bytearray(17)
    body[0:2] = b"\x12\x34"
    body[2] = 0b11
    body[3] = 0b1000  # probe2 ambient alarm
    body[4] = 0x80 | 55  # probe1 low battery, 55%
    body[5:7] = struct.pack(">h", 7500)
    body[7:9] = struct.pack(">h", 21000)
    body[9] = 90
    body[10:12] = struct.pack(">h", -1000)
    body[12:14] = b"\xff\xf6"
    return proto.build_frame(0xAA, 0x03, bytes(body))


class ProtocolTests(unittest.TestCase):
    def test_register_map_is_21_csv_rows_plus_preset(self):
        self.assertEqual(len(proto.REGISTER_MAP), 21)
        self.assertEqual(proto.PRESET_REGISTER.command, 0x12)
        commands = [r.command for r in proto.REGISTER_MAP]
        self.assertEqual(len(set(commands)), 21)
        self.assertEqual(proto.GOODS_TYPE_BY_MODEL,
                         {"H5199": 155, "H5196": 169})
        self.assertEqual(proto.PROBE_COUNT_BY_MODEL,
                         {"H5196": 1, "H5199": 2})

    def test_exact_heart_read_frame(self):
        frame = proto.build_read_frame(0x03)
        self.assertEqual(frame.hex(), "aa03" + "00" * 17 + "a9")
        self.assertTrue(proto.verify_checksum(frame))

    def test_heart_parse_signed_alarms_sentinels(self):
        probes = proto.parse_heart_frame(heart_frame(), "H5199")
        self.assertEqual(len(probes), 2)
        self.assertEqual(probes[0].inner_c, 75.0)
        self.assertEqual(probes[0].battery_pct, 55)
        self.assertTrue(probes[0].low_battery)
        self.assertEqual(probes[1].inner_c, -10.0)
        self.assertIsNone(probes[1].ambient_c)  # FFF6 sentinel
        self.assertTrue(probes[1].ambient_alarm)

    def test_h5196_never_surfaces_probe2(self):
        probes = proto.parse_heart_frame(heart_frame(), "H5196")
        self.assertEqual([p.probe for p in probes], [1])
        with self.assertRaises(ValueError):
            proto.build_preset_read_frame("H5196", 2)

    def test_disconnected_battery_not_fake_100(self):
        body = bytearray(17)
        body[2] = 0b01
        body[4] = 0xFF
        body[5:9] = b"\xff\xff\xff\xff"
        (probe,) = proto.parse_heart_body(bytes(body), "H5196")
        self.assertFalse(probe.connected)
        self.assertIsNone(probe.battery_pct)
        self.assertIsNone(probe.inner_c)

    def test_ab_special_and_bad_checksum_refused(self):
        frame = bytearray(heart_frame())
        frame[0] = 0xAB
        self.assertIsNone(proto.parse_heart_frame(bytes(frame), "H5199"))
        bad = bytearray(heart_frame())
        bad[5] ^= 1
        self.assertIsNone(proto.parse_heart_frame(bytes(bad), "H5199"))

    def test_preset_write_exact_and_roundtrip(self):
        preset = proto.Preset(
            probe=1, inner_high_c=63.0, inner_low_c=None,
            ambient_high_c=120.5, ambient_low_c=-5.0,
            food_type_raw=0xFE, food_sub_type=3,
        )
        frame = proto.build_preset_write_frame("H5196", preset)
        self.assertEqual(frame[:2], b"\x33\x12")
        body = proto.extract_body(frame, pro_type=0x33, command=0x12)
        parsed = proto.parse_preset_body(body, "H5196")
        self.assertEqual(parsed, preset)
        self.assertTrue(parsed.temporary_set)

    def test_settings_frames_and_parsers(self):
        self.assertEqual(
            proto.build_temp_unit_write_frame(
                proto.TemperatureUnit.FAHRENHEIT)[2], 1)
        self.assertIs(
            proto.parse_temp_unit_body(bytes(17)),
            proto.TemperatureUnit.CELSIUS)
        self.assertTrue(proto.parse_buzzer_body(b"\x01" + bytes(16)))
        pre = proto.PreWarning(True, 5.5)
        frame = proto.build_pre_warn_write_frame(pre)
        body = proto.extract_body(frame, pro_type=0x33, command=0x0C)
        self.assertEqual(proto.parse_pre_warn_body(body), pre)
        # APK default: 0.0 threshold reads back as 5.0.
        self.assertEqual(
            proto.parse_pre_warn_body(bytes(17)).threshold_c, 5.0)

    def test_sync_time_little_endian_minutes(self):
        frame = proto.build_sync_time_write_frame(1_700_000_000)
        body = proto.extract_body(frame, pro_type=0x33, command=0x0A)
        self.assertEqual(
            struct.unpack_from("<i", body, 0)[0], 1_700_000_000 // 60)

    def test_auto_reduce_write_refused_not_invented(self):
        with self.assertRaises(ValueError):
            proto.build_auto_reduce_write_frame(True, 1, 1)
        parsed = proto.parse_auto_reduce_body(
            bytes([1, 2, 3, 0x01, 0x00]) + bytes(12))
        self.assertEqual(parsed.field_u16, 256)

    def test_connect_sequence_model_override_and_gates(self):
        h5196 = proto.connect_sequence_frames("H5196", epoch_seconds=0)
        h5199 = proto.connect_sequence_frames("H5199", epoch_seconds=0)
        self.assertEqual(h5196[0][1], 0x0A)  # sync time first
        self.assertEqual(
            [f[1] for f in h5196].count(0x12), 1)
        self.assertEqual(
            [f[1] for f in h5199].count(0x12), 2)
        for frames in (h5196, h5199):
            commands = [f[1] for f in frames]
            self.assertNotIn(0x25, commands)  # volume gate
            self.assertNotIn(0x26, commands)  # auto-reduce gate
            self.assertIn(0x07, commands)  # buzzer instead
            for banned in (0x40, 0x41, 0x42, 0x23):
                self.assertNotIn(banned, commands)

    def test_state_ingest_and_name_match(self):
        state = proto.H5199State("H5199")
        self.assertTrue(state.ingest_frame(heart_frame()))
        self.assertEqual(state.probes[1].inner_c, 75.0)
        self.assertFalse(state.ingest_frame(
            proto.build_write_frame(0x07, b"\x01")))
        self.assertEqual(proto.model_from_ble_name("GVH5199_ABC"), "H5199")
        self.assertIsNone(proto.model_from_ble_name("H51990"))


class FakeBleClient:
    def __init__(self, model):
        self.model = model
        self.is_connected = True
        self.written = []
        self._notify = None
        self.buzzer = True

    async def start_notify(self, uuid, callback):
        self.notify_uuid = uuid
        self._notify = callback

    async def stop_notify(self, uuid):
        pass

    async def disconnect(self):
        self.is_connected = False

    def _reply(self, frame):
        pro, cmd = frame[0], frame[1]
        if pro == 0x33:
            if cmd == 0x07:
                self.buzzer = frame[2] == 1
            return proto.build_frame(0x33, cmd, b"\x00")
        if cmd == 0x03:
            return heart_frame(self.model)
        if cmd == 0x07:
            return proto.build_frame(
                0xAA, cmd, bytes([1 if self.buzzer else 0]))
        if cmd == 0x12:
            preset = proto.Preset(probe=frame[2], inner_high_c=60.0)
            write = proto.build_preset_write_frame(self.model, preset)
            body = proto.extract_body(write, pro_type=0x33, command=0x12)
            return proto.build_frame(0xAA, 0x12, body[:12])
        if cmd in (0x04, 0x05, 0x0D, 0x0E):
            return proto.build_frame(0xAA, cmd, b"1.00.70\x00")
        return proto.build_frame(0xAA, cmd, bytes(17))

    async def write_gatt_char(self, uuid, frame, response=False):
        self.written.append(bytes(frame))
        reply = self._reply(bytes(frame))
        self._notify(uuid, bytearray(reply))


class CoordinatorTests(unittest.TestCase):
    def _coordinator(self, model):
        fake = FakeBleClient(model)

        async def factory(address):
            return fake

        coord = coord_mod.H5199Coordinator(
            object(), "AA:BB:CC:DD:EE:02", model,
            client_factory=factory)
        return coord, fake

    def test_poll_connect_sequence_and_entities(self):
        coord, fake = self._coordinator("H5199")
        state = run(coord._async_update_data())
        self.assertEqual(state.probes[1].inner_c, 75.0)
        self.assertEqual(state.versions["ble_soft"], "1.00.70")
        self.assertEqual(fake.notify_uuid, proto.NOTIFY_UUID)
        self.assertEqual(fake.written[0][1], 0x0A)
        self.assertEqual(len(entities.sensor_entities(coord)), 12)
        self.assertEqual(len(entities.binary_sensor_entities(coord)), 8)
        # Second poll: reads only, no sync-time write.
        fake.written.clear()
        run(coord._async_update_data())
        self.assertTrue(all(f[0] == 0xAA for f in fake.written))

    def test_h5196_one_probe_entities(self):
        coord, _fake = self._coordinator("H5196")
        run(coord._async_update_data())
        self.assertEqual(len(entities.sensor_entities(coord)), 8)
        self.assertEqual(len(entities.binary_sensor_entities(coord)), 4)
        self.assertEqual(len(entities.switch_entities(coord)), 2)
        self.assertEqual(len(entities.select_entities(coord)), 1)
        self.assertEqual(len(entities.number_entities(coord)), 1)

    def test_write_ack_readback_not_optimistic(self):
        coord, fake = self._coordinator("H5199")
        run(coord._async_update_data())
        self.assertTrue(coord.state.buzzer_on)
        run(coord.async_set_buzzer(False))
        self.assertFalse(coord.state.buzzer_on)
        self.assertFalse(fake.buzzer)


class FakeMqttTransport:
    def __init__(self):
        self.calls = []

    async def connect(self, settings, cert, key):
        self.calls.append(("connect", settings, cert, key))

    async def subscribe(self, topic, qos):
        self.calls.append(("subscribe", topic, qos))

    async def publish(self, topic, payload, qos):
        self.calls.append(("publish", topic, payload, qos))

    async def disconnect(self):
        self.calls.append(("disconnect",))


def _config():
    return mqtt.AccountMqttConfig(
        account_id=42, account_topic="acct/topic", token="tok-secret",
        certificate_pem="CERT", private_key="KEY",
        endpoint="example-ats.iot.invalid", email="a@example.invalid",
    )


class MqttTests(unittest.TestCase):
    def test_default_off_and_local_only_refuse(self):
        fake = FakeMqttTransport()
        session = mqtt.AccountMqttSession(
            _config(), fake, device_uuid="uuid-1")
        with self.assertRaises(mqtt.AccountMqttRefusedError):
            run(session.async_connect())
        local = mqtt.AccountMqttSession(
            _config(), fake, device_uuid="uuid-1", opted_in=True,
            connection_preference="local_only")
        with self.assertRaises(mqtt.AccountMqttRefusedError):
            run(local.async_connect())
        self.assertEqual(fake.calls, [])

    def test_bootstrap_connect_publish_redacted(self):
        fake = FakeMqttTransport()
        requests = []

        async def http(method, path, body):
            requests.append((method, path, body))
            if path == mqtt.CERTIFICATE_PATH:
                return {"data": {
                    "certificatePem": "CERT2", "privateKey": "KEY2",
                    "endpoint": "issued.iot.invalid"}}
            return {"accountTopic": "acct/new", "A": "x", "B": "y"}

        session = mqtt.AccountMqttSession(
            _config(), fake, device_uuid="uuid-1", http=http,
            opted_in=True)
        config = run(session.async_bootstrap(transaction="t1"))
        self.assertEqual(
            requests,
            [("GET", "app/v1/account/iot/key", None),
             ("POST", "account/rest/account/v1/iot",
              {"transaction": "t1"})])
        self.assertNotIn("KEY2", repr(config))
        self.assertNotIn("tok-secret", repr(config))
        run(session.async_connect())
        kind, settings, cert, key = fake.calls[0]
        self.assertEqual(kind, "connect")
        self.assertEqual(settings.client_id, "AP/42/a_uuid-1")
        self.assertEqual(
            (settings.port, settings.qos,
             settings.keepalive_seconds, settings.auto_reconnect),
            (8883, 0, 300, False))
        self.assertEqual(fake.calls[1], ("subscribe", "acct/new", 0))
        message = mqtt.build_write_message(
            "t2", "acct/new", "ptReal", 1,
            mqtt.build_ptreal_data([b"\xaa\x24\x01"]))
        run(session.async_publish("device/topic", message))
        published = json.loads(fake.calls[2][2])
        self.assertEqual(published["msg"]["type"], 1)
        self.assertEqual(published["msg"]["origin"], 32)
        self.assertEqual(
            published["msg"]["data"]["command"], ["qiQB"])

    def test_envelope_and_inbound_versions(self):
        read = mqtt.build_read_message("t", "acct", "ptReal", 2)
        self.assertEqual(read["msg"]["type"], 0)
        self.assertNotIn("data", read["msg"])
        v0 = mqtt.parse_inbound_message(
            {"msg": json.dumps({
                "sku": "H5192", "device": "d1", "type": 0,
                "cmd": "ptReal", "transaction": "t",
                "cmdVersion": "1", "data": "x"})}, version=0)
        self.assertTrue(v0.is_read)
        self.assertEqual(v0.key, "H5192_d1")
        v2 = mqtt.parse_inbound_message(
            {"sku": "H5199", "cmd": "ptReal", "pactType": 1,
             "pactCode": 2}, version=2)
        self.assertEqual((v2.pact_type, v2.pact_code), (1, 2))
        with self.assertRaises(ValueError):
            mqtt.parse_inbound_message({}, version=3)

    def test_retry_and_resubscribe_caps(self):
        fake = FakeMqttTransport()
        delays = []

        async def sleep(delay):
            delays.append(delay)

        session = mqtt.AccountMqttSession(
            _config(), fake, device_uuid="u", opted_in=True,
            sleep=sleep)
        run(session.async_connect())
        self.assertTrue(run(session.async_handle_disconnected()))
        self.assertEqual(delays, [5.0])
        session.disconnect_attempts = 7
        self.assertFalse(run(session.async_handle_disconnected()))
        session.resubscribe_attempts = 19
        self.assertFalse(run(session.async_handle_subscribe_result(False)))

    def test_certificate_endpoint_must_be_bare_host(self):
        with self.assertRaises(mqtt.AccountMqttError):
            mqtt.parse_certificate_response({"data": {
                "certificatePem": "c", "privateKey": "k",
                "endpoint": "https://evil.invalid/x"}})


class RegistryTests(unittest.TestCase):
    def test_blocked_routes_updated_only_where_wired(self):
        self.assertTrue(routes.BLOCKED_ROUTE_RECORDS["H5196"].completed)
        self.assertTrue(routes.BLOCKED_ROUTE_RECORDS["H5199"].completed)
        self.assertFalse(routes.BLOCKED_ROUTE_RECORDS["H5192"].completed)
        self.assertIn(
            "account_mqtt",
            routes.BLOCKED_ROUTE_RECORDS["H5192"].missing_session)
        self.assertNotIn("H5196", family.SENSOR_GAP_MODELS)
        self.assertNotIn("H5199", family.SENSOR_GAP_MODELS)
        family.require_live_acquisition("H5199", "meat_probe")
        self.assertTrue(any(
            "cmdVersion" in item
            for item in transport.MISSING_AWS_IOT_ARTIFACTS))

    def test_shared_wiring_present(self):
        init = (PKG / "__init__.py").read_text()
        self.assertIn("H5199Coordinator", init)
        self.assertIn("H5199_PLATFORMS", init)
        flow = (PKG / "config_flow.py").read_text()
        self.assertIn("h5199_model_from_ble_name", flow)
        manifest = json.loads((PKG / "manifest.json").read_text())
        names = [e.get("local_name") for e in manifest["bluetooth"]]
        self.assertIn("H5196*", names)
        self.assertIn("H5199*", names)


if __name__ == "__main__":
    unittest.main()
