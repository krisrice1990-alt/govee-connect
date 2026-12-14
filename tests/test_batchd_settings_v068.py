"""Batch D: settings refusals -- H5127/H5129 setters, fan
oscillation encrypted session, H5089 wake/sleep, refusal audit.

Offline only: HA/bleak stubbed, fake GATT devices reply with exact
frames.  No hardware claim: wired paths are experimental and state
comes only from readbacks, which these tests pin.
"""

import ast
import enum
import importlib
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gc_batchd"


def _mod(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module
    return module


class _BleakError(Exception):
    pass


_mod("bleak", BleakClient=type("BleakClient", (), {}), BleakError=_BleakError)
_mod("bleak.exc", BleakError=_BleakError)
for _name in ("homeassistant", "homeassistant.components",
              "homeassistant.helpers"):
    _mod(_name).__path__ = []
_mod("homeassistant.core", CALLBACK_TYPE=object,
     callback=lambda fn: fn, HomeAssistant=object)
_mod("homeassistant.components.bluetooth",
     async_register_callback=lambda *a, **k: (lambda: None),
     async_last_service_info=lambda *a, **k: None,
     BluetoothCallbackMatcher=lambda **k: k,
     BluetoothScanningMode=enum.Enum("BluetoothScanningMode", "PASSIVE ACTIVE"),
     BluetoothChange=object, BluetoothServiceInfoBleak=object)


class _DeviceInfo(dict):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


_mod("homeassistant.helpers.device_registry", DeviceInfo=_DeviceInfo)
_mod("homeassistant.helpers.event",
     async_call_later=lambda hass, delay, cb: (lambda: None))


class _UpdateFailed(Exception):
    pass


class _DataUpdateCoordinator:
    def __init__(self, hass, logger, name=None, update_interval=None):
        self.hass = hass
        self.data = None
        self.last_update_success = True
        self._listeners = []

    def __class_getitem__(cls, item):
        return cls

    def async_set_updated_data(self, data):
        self.data = data
        for cb in list(self._listeners):
            cb()

    def async_add_listener(self, cb):
        self._listeners.append(cb)
        return lambda: self._listeners.remove(cb)

    async def async_shutdown(self):
        pass


class _CoordinatorEntity:
    def __init__(self, coordinator):
        self.coordinator = coordinator

    def __class_getitem__(cls, item):
        return cls

    @property
    def available(self):
        return True


_mod("homeassistant.helpers.update_coordinator",
     DataUpdateCoordinator=_DataUpdateCoordinator,
     CoordinatorEntity=_CoordinatorEntity, UpdateFailed=_UpdateFailed)


class _NumberMode(enum.StrEnum):
    BOX = "box"
    AUTO = "auto"
    SLIDER = "slider"


_mod("homeassistant.components.number",
     NumberEntity=type("NumberEntity", (), {}), NumberMode=_NumberMode,
     NumberDeviceClass=enum.Enum("NumberDeviceClass", "HUMIDITY TEMPERATURE"))
_mod("homeassistant.components.select",
     SelectEntity=type("SelectEntity", (), {}))
_mod("homeassistant.components.switch",
     SwitchEntity=type("SwitchEntity", (), {}))
_mod("homeassistant.components.binary_sensor",
     BinarySensorEntity=type("BinarySensorEntity", (), {}),
     BinarySensorDeviceClass=enum.Enum(
         "BinarySensorDeviceClass", "RUNNING CONNECTIVITY PROBLEM"))
_mod("homeassistant.components.sensor",
     SensorEntity=type("SensorEntity", (), {}),
     SensorDeviceClass=enum.Enum("SensorDeviceClass", "ENUM TEMPERATURE SIGNAL_STRENGTH"))
_mod("homeassistant.const",
     EntityCategory=enum.Enum("EntityCategory", "CONFIG DIAGNOSTIC"))


class _HomeAssistantError(Exception):
    def __init__(self, *args, translation_domain=None, translation_key=None):
        super().__init__(*args)
        self.translation_key = translation_key


_mod("homeassistant.exceptions", HomeAssistantError=_HomeAssistantError,
     ServiceValidationError=type("ServiceValidationError",
                                 (_HomeAssistantError,), {}))

_pkg = _mod(PKG_NAME)
_pkg.__path__ = [str(PKG)]

# Controllable fake connection establishment for sensor settings.
_FAKE_CLIENT = {"client": None}


async def _establish(hass, address, disconnected_callback=None, model=None):
    return _FAKE_CLIENT["client"]


_mod(f"{PKG_NAME}.ble_connection", async_establish_ble_connection=_establish)
_mod(f"{PKG_NAME}.unified_routing",
     enforce_not_cloud_only=lambda *a, **k: None,
     peek_registry=lambda hass: None,
     async_dispatch_local=lambda *a, **k: _false(),
     get_registry=lambda hass: None,
     local_adapter=lambda *a, **k: None,
     projected_state=lambda *a, **k: None,
     subscribe_state=lambda *a, **k: (lambda: None))


async def _false():
    return False


_const_tree = ast.parse((PKG / "const.py").read_text())
_const_values = {}
for _node in _const_tree.body:
    if isinstance(_node, ast.Assign) and isinstance(
            _node.targets[0], ast.Name) and _node.targets[0].id in (
            "DOMAIN", "ICE_MAKER_MODELS", "KETTLE_TEMPERATURE_MODELS",
            "PLUG_MODELS", "SIMPLE_POWER_APPLIANCE_MODELS"):
        _value = _node.value
        if isinstance(_value, ast.Call):
            _const_values[_node.targets[0].id] = frozenset(
                ast.literal_eval(_value.args[0]))
        else:
            _const_values[_node.targets[0].id] = ast.literal_eval(_value)
_mod(f"{PKG_NAME}.const", **_const_values)

apk = importlib.import_module(f"{PKG_NAME}.apk_trace_protocol")
ports = importlib.import_module(f"{PKG_NAME}.community_ports_protocol")
community = importlib.import_module(f"{PKG_NAME}.community_family_protocol")
passive_mod = importlib.import_module(f"{PKG_NAME}.passive_sensor_coordinator")
settings_ent = importlib.import_module(f"{PKG_NAME}.sensor_settings_entities")
app_coord = importlib.import_module(f"{PKG_NAME}.appliance_coordinator")
app_ent = importlib.import_module(f"{PKG_NAME}.appliance_control_entities")
transport = importlib.import_module(f"{PKG_NAME}.transport")


def frame(pro, cmd, payload=b""):
    return apk.build_frame(pro, cmd, payload)


class FakeSensorClient:
    """H5127/H5129 device: answers reads, applies writes."""

    def __init__(self, *, answer=True, characteristics=True):
        self.is_connected = True
        self.writes = []
        self.answer = answer
        self.characteristics = characteristics
        self._notify = None
        self.only_human = False
        self.radar = 3
        self.config = (10, 20, 30)
        self.te_range = (100, 200)
        self.te_range_valid = True
        self.light = False
        self.distance = 1
        outer = self

        class _Services:
            def get_characteristic(self, uuid):
                return object() if outer.characteristics else None

        self.services = _Services()

    async def start_notify(self, uuid, callback):
        self._notify = callback

    async def disconnect(self):
        self.is_connected = False

    async def write_gatt_char(self, uuid, data, response=False):
        data = bytes(data)
        self.writes.append(data)
        pro, cmd, payload = data[0], data[1], data[2:19]
        if pro == 0x33:  # write: apply, no reply
            if cmd == 0x1F:
                self.only_human = payload[1] == 1
            elif cmd == 0x1A:
                self.radar = payload[1]
            elif cmd == 0x05 and payload[0] == 3:
                self.te_range = tuple(
                    int.from_bytes(payload[o:o + 2], "big")
                    for o in (3, 5))
                self.te_range_valid = payload[2] == 1
            elif cmd == 0x05:
                self.config = tuple(
                    int.from_bytes(payload[o:o + 2], "big")
                    for o in (1, 3, 5))
            elif cmd == 0x03:
                self.light = payload[0] == 1
            elif cmd == 0x01:
                self.distance = payload[3]
            return
        if not self.answer or self._notify is None:
            return
        if cmd == 0x1F:
            reply = frame(0xAA, cmd, bytes([1 if self.only_human else 0]))
        elif cmd == 0x1A:
            reply = frame(0xAA, cmd, bytes([4, 0, 0, self.radar]))
        elif cmd == 0x05 and payload[0] == 3:
            reply = frame(0xAA, cmd, bytes(
                [3, 0, 1 if self.te_range_valid else 0]) + b"".join(
                v.to_bytes(2, "big") for v in self.te_range))
        elif cmd == 0x05:
            reply = frame(0xAA, cmd, bytes([1]) + b"".join(
                v.to_bytes(2, "big") for v in self.config))
        elif cmd == 0x03:
            reply = frame(0xAA, cmd, bytes([1 if self.light else 0]))
        elif cmd == 0x01:
            reply = frame(0xAA, cmd, bytes(
                [apk.H5129_DISTANCE_THRESHOLDS[self.distance],
                 1, 0, self.distance]))
        else:
            return
        self._notify(0, bytearray(reply))


def make_passive(model, client):
    coordinator = passive_mod.GoveePassiveSensorCoordinator(
        object(), "AA:BB:CC:DD:EE:FF", model)
    coordinator.SETTINGS_REPLY_TIMEOUT = 0.05
    _FAKE_CLIENT["client"] = client
    return coordinator


class PureGrammarTests(unittest.TestCase):
    def test_exact_frames_and_strict_refusals(self):
        self.assertEqual(
            apk.build_h5127_radar_sensitivity_write(7)[:4].hex(),
            "331a0407")
        with self.assertRaises(ValueError):
            apk.build_h5127_radar_sensitivity_write(256)
        # Batch 5: config triple is unsigned BE16 (H5127ParseUtils.b).
        apk.build_h5127_config_params_write(0, 0, 32768)
        with self.assertRaises(ValueError):
            apk.build_h5127_config_params_write(0, 0, 65536)
        with self.assertRaises(ValueError):
            apk.build_h5127_config_params_write(0, -1, 0)
        self.assertEqual(apk.parse_h5127_radar_sensitivity(
            bytes([4, 0, 0, 9])), 9)
        with self.assertRaises(ValueError):
            apk.parse_h5127_radar_sensitivity(bytes([3, 0, 0, 9]))
        with self.assertRaises(ValueError):
            apk.parse_h5127_only_identify_human(bytes([2]))
        params = apk.parse_h5127_config_params(
            bytes([1]) + b"".join(
                v.to_bytes(2, "big") for v in (1, 65534, 300)))
        self.assertEqual(
            (params.check_distance, params.no_human_judge_time,
             params.has_human_judge_time), (1, 65534, 300))
        with self.assertRaises(ValueError):
            apk.parse_h5129_light_sensor_switch(bytes([2]))
        with self.assertRaises(ValueError):
            apk.parse_h5129_distance_level(bytes([0x99, 1, 0, 9]))
        with self.assertRaises(ValueError):
            apk.build_h5089_night_light_wake_write(
                enable=1, end_brightness=300, wake_hour=7, wake_minute=0,
                repeat=0, wake_time=0, extra=0, rgb=0)


class SensorSettingsTests(unittest.IsolatedAsyncioTestCase):
    async def test_h5127_setters_readback_state(self):
        client = FakeSensorClient()
        coordinator = make_passive("H5127", client)
        self.assertTrue(
            await coordinator.async_set_h5127_only_identify_human(True))
        self.assertEqual(client.writes[1][:4].hex(), "331f0101")
        self.assertEqual(
            await coordinator.async_set_h5127_radar_sensitivity(42), 42)
        self.assertIn(bytes.fromhex("331a042a"),
                      [w[:4] for w in client.writes])
        # Config merge preserves the other two fields from the read.
        self.assertEqual(
            await coordinator.async_set_h5127_config_param(
                "no_human_judge_time", 99), 99)
        self.assertEqual(client.config, (10, 99, 30))
        self.assertEqual(coordinator.settings_state["check_distance"], 10)
        self.assertFalse(client.is_connected)  # session released

    async def test_h5129_setters(self):
        client = FakeSensorClient()
        coordinator = make_passive("H5129", client)
        self.assertTrue(
            await coordinator.async_set_h5129_light_sensor_switch(True))
        self.assertEqual(
            await coordinator.async_set_h5129_distance_level(2), 2)
        self.assertEqual(client.distance, 2)
        state = await coordinator.async_refresh_sensor_settings()
        self.assertEqual(state["distance_level"], 2)
        self.assertTrue(state["light_sensor_switch"])

    async def test_read_failure_refuses_before_write(self):
        client = FakeSensorClient(answer=False)
        coordinator = make_passive("H5127", client)
        with self.assertRaises(TimeoutError):
            await coordinator.async_set_h5127_only_identify_human(True)
        # Only the read frame was sent; no write reached the device.
        self.assertEqual([w[0] for w in client.writes], [0xAA])
        self.assertEqual(coordinator.settings_state, {})

    async def test_missing_characteristics_refuse_pre_send(self):
        client = FakeSensorClient(characteristics=False)
        coordinator = make_passive("H5129", client)
        with self.assertRaises(ValueError):
            await coordinator.async_set_h5129_distance_level(0)
        self.assertEqual(client.writes, [])

    async def test_wrong_model_refused(self):
        coordinator = make_passive("H5127", FakeSensorClient())
        with self.assertRaises(ValueError):
            await coordinator.async_set_h5129_distance_level(1)

    def test_entities_gated_and_labelled(self):
        h5127 = make_passive("H5127", FakeSensorClient())
        switches = settings_ent.sensor_setting_switch_entities(h5127)
        numbers = settings_ent.sensor_setting_number_entities(h5127)
        self.assertEqual([e._attr_name for e in switches],
                         ["Only Identify Human"])
        self.assertEqual(len(numbers), 6)  # + 2 te-range raw fields
        self.assertTrue(switches[0].extra_state_attributes["experimental"])
        self.assertFalse(
            switches[0].extra_state_attributes["hardware_proven"])
        self.assertIsNone(switches[0].is_on)
        h5129 = make_passive("H5129", FakeSensorClient())
        self.assertEqual(
            [e._attr_name for e in
             settings_ent.sensor_setting_select_entities(h5129)],
            ["Motion Distance Level"])
        other = make_passive("H5075", FakeSensorClient())
        self.assertEqual(settings_ent.sensor_setting_switch_entities(other), [])
        self.assertEqual(settings_ent.sensor_setting_number_entities(other), [])

    async def test_h5127_te_range_merge_and_readback(self):
        client = FakeSensorClient()
        coordinator = make_passive("H5127", client)
        value = await coordinator.async_set_h5127_te_range_field(
            "te_range_field_2", 40000)
        self.assertEqual(value, 40000)
        self.assertEqual(client.te_range, (100, 40000))
        self.assertEqual(coordinator.settings_state["te_range_field_1"], 100)
        self.assertEqual(
            coordinator.settings_state["te_range_field_2"], 40000)
        self.assertTrue(coordinator.settings_state["te_range_valid"])

    async def test_h5127_te_range_invalid_read_refuses_pre_write(self):
        client = FakeSensorClient()
        client.te_range_valid = False
        coordinator = make_passive("H5127", client)
        with self.assertRaises(ValueError):
            await coordinator.async_set_h5127_te_range_field(
                "te_range_field_1", 5)
        # Only the read frame was sent; no write.
        self.assertEqual([w[0] for w in client.writes], [0xAA])
        self.assertEqual(client.te_range, (100, 200))


class FakeFanClient:
    """Encrypted fan: e7 handshake, wrapped frames, AA 1F readback."""

    def __init__(self, coordinator, *, answer_handshake=True):
        self.is_connected = True
        self.writes = []
        self.inner = []
        self._coordinator = coordinator
        self.answer_handshake = answer_handshake
        self.session_key = bytes(range(16, 32))
        self.shake = False

    async def write_gatt_char(self, uuid, data, response=False):
        data = bytes(data)
        self.writes.append(data)
        plain = ports.v1_unwrap_frame(data, ports.STATIC_V1_KEY)
        if plain[0] == 0xE7 and plain[1] == 1:
            if not self.answer_handshake:
                return
            reply_plain = bytes([0xE7, 1]) + self.session_key + b"\x00"
            checksum = 0
            for byte in reply_plain[:19]:
                checksum ^= byte
            reply_plain = reply_plain[:19] + bytes([checksum])
            self._coordinator._notify(0, bytearray(
                ports.v1_wrap_frame(reply_plain, ports.STATIC_V1_KEY)))
            return
        if plain[0] == 0xE7:
            return
        inner = ports.v1_unwrap_frame(data, self.session_key)
        self.inner.append(inner)
        if inner[:2] == bytes([0x33, 0x16]):
            self.shake = inner[2] == 1
        elif inner[:3] == bytes([0xAA, 0x1F, 0x01]):
            reply = frame(0xAA, 0x1F, bytes([1, 1 if self.shake else 0]))
            self._coordinator._notify(0, bytearray(
                ports.v1_wrap_frame(reply, self.session_key)))

    async def disconnect(self):
        self.is_connected = False


def make_appliance(model):
    coordinator = app_coord.GoveeApplianceCoordinator(
        object(), "AA:BB:CC:DD:EE:FF", model)
    return coordinator


class FanOscillationTests(unittest.IsolatedAsyncioTestCase):
    async def test_encrypted_session_sends_captured_frame(self):
        coordinator = make_appliance("H7111")
        client = FakeFanClient(coordinator)
        coordinator._client = client
        await coordinator.async_set_shake(True)
        self.assertEqual(client.inner[0],
                         ports.build_fan_oscillation_frame(True))
        self.assertEqual(client.inner[1][:3], bytes([0xAA, 0x1F, 0x01]))
        self.assertTrue(coordinator.shake_on)
        self.assertTrue(coordinator.snapshot()["fan_encrypted_session"])
        self.assertFalse(coordinator.snapshot()["fan_plaintext_fallback"])

    async def test_handshake_failure_falls_back_plaintext(self):
        coordinator = make_appliance("H7101")
        writes = []

        class PlainClient:
            is_connected = True

            async def write_gatt_char(self, uuid, data, response=False):
                writes.append(bytes(data))

            async def disconnect(self):
                self.is_connected = False

        coordinator._client = PlainClient()
        original = app_coord.FAN_HANDSHAKE_TIMEOUT
        app_coord.FAN_HANDSHAKE_TIMEOUT = 0.01
        try:
            await coordinator.async_set_shake(True)
        finally:
            app_coord.FAN_HANDSHAKE_TIMEOUT = original
        # Handshake attempt, then APK frame + readback plaintext.
        self.assertEqual(writes[1][:4].hex(), "331f0101")
        self.assertEqual(writes[2][:3].hex(), "aa1f01")
        self.assertTrue(coordinator._fan_plaintext_fallback)

    async def test_h7102_never_attempts_encrypted(self):
        coordinator = make_appliance("H7102")
        writes = []

        class PlainClient:
            is_connected = True

            async def write_gatt_char(self, uuid, data, response=False):
                writes.append(bytes(data))

            async def disconnect(self):
                self.is_connected = False

        coordinator._client = PlainClient()
        await coordinator.async_set_shake(True)
        self.assertEqual(writes[0][:4].hex(), "331f0101")
        self.assertIsNone(coordinator._h5083_session)


class FakePlugClient:
    def __init__(self, coordinator, *, answer=True):
        self.is_connected = True
        self.writes = []
        self._coordinator = coordinator
        self.answer = answer
        self.wake = dict(enable=0, end_brightness=80, wake_hour=7,
                         wake_minute=30, repeat=0x7F, wake_time=15,
                         extra=2, rgb=0x112233, kelvin=4000)
        self.sleep = dict(enable=1, start_brightness=60, close_time=30,
                          cur_time=5, extra=1, rgb=0xFF0000, kelvin=0)

    async def write_gatt_char(self, uuid, data, response=False):
        data = bytes(data)
        self.writes.append(data)
        pro, cmd = data[0], data[1]
        if pro == 0x33 and cmd == 0x29:
            self.wake = apk.parse_h5089_night_light_wake(data[2:19])
        elif pro == 0x33 and cmd == 0x28:
            self.sleep = apk.parse_h5089_night_light_sleep(data[2:19])
        elif pro == 0xAA and self.answer and cmd in (0x28, 0x29):
            if cmd == 0x29:
                reply = apk.build_frame(
                    0xAA, cmd,
                    apk.build_h5089_night_light_wake_write(
                        **self.wake)[2:14])
            else:
                reply = apk.build_frame(
                    0xAA, cmd,
                    apk.build_h5089_night_light_sleep_write(
                        **self.sleep)[2:12])
            self._coordinator._notify(0, bytearray(reply))

    async def disconnect(self):
        self.is_connected = False


class H5089WakeSleepTests(unittest.IsolatedAsyncioTestCase):
    def _coordinator(self, client_answer=True):
        coordinator = make_appliance("H5089")
        client = FakePlugClient(coordinator, answer=client_answer)
        coordinator._client = client
        coordinator.plug_session.authenticated = True
        return coordinator, client

    async def test_wake_toggle_preserves_untraced_fields(self):
        coordinator, client = self._coordinator()
        actual = await coordinator.async_set_plug_night_light_wake_enabled(
            True)
        self.assertEqual(actual["enable"], 1)
        self.assertEqual(client.wake["extra"], 2)
        self.assertEqual(client.wake["rgb"], 0x112233)
        self.assertEqual(client.wake["kelvin"], 4000)
        self.assertEqual(client.wake["repeat"], 0x7F)
        self.assertEqual(
            coordinator.plug_night_light_wake["enable"], 1)
        actual = await coordinator.async_set_plug_night_light_sleep_enabled(
            False)
        self.assertEqual(actual["enable"], 0)
        self.assertEqual(client.sleep["extra"], 1)

    async def test_read_failure_refuses_before_write(self):
        coordinator, client = self._coordinator(client_answer=False)
        # Shorten via monkeypatching wait_for timeout path: use a
        # client that never replies and a small timeout by patching
        # asyncio.wait_for is intrusive; instead assert the write
        # list after a cancelled-short wait using wait_for wrapper.
        import asyncio
        original = asyncio.wait_for

        async def fast_wait_for(awaitable, timeout):
            return await original(awaitable, 0.01)

        asyncio.wait_for = fast_wait_for
        try:
            with self.assertRaises(TimeoutError):
                await coordinator.async_set_plug_night_light_wake_enabled(
                    True)
        finally:
            asyncio.wait_for = original
        self.assertEqual([w[0] for w in client.writes], [0xAA])

    def test_entities_and_colour_wired(self):
        coordinator, _ = self._coordinator()
        names = [e._attr_name for e in
                 app_ent.appliance_switch_entities(coordinator)]
        self.assertIn("Night Light Wake", names)
        self.assertIn("Night Light Sleep", names)
        self.assertTrue(hasattr(
            coordinator, "async_set_plug_night_light_colour"))
        self.assertNotIn("H5089_NIGHT_LIGHT_COLOUR", community.REFUSALS)


class RefusalAuditTests(unittest.TestCase):
    def test_remaining_refusals_name_missing_artifact(self):
        for key in ("H5081", "H5129_MOTION", "POOL_GATT_CALLER",
                    "H5054", "H5058", "H5059", "H5830", "H1250",
                    "H601F", "H1880", "H5192", "H5194",
                    "H5210", "H5023", "H5024",  # H5610 wired batch 1
                    "H5026", "H5901"):
            with self.assertRaises(community.InsufficientEvidenceError):
                community.require_evidenced(key)
        self.assertIn("missing artifact",
                      community.REFUSALS["H5023"])
        self.assertIn("advertisement capture",
                      community.REFUSALS["H5129_MOTION"])
        self.assertIn("fail-safe", community.REFUSALS["H5901"])


if __name__ == "__main__":
    unittest.main()
