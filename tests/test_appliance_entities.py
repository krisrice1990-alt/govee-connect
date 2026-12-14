"""Stateful tests for appliance mode entities + coordinator wiring.

Offline only: Home Assistant and bleak are stubbed, the BLE client is a
fake that captures exact frames, and status replies are fed through the
coordinator's real notify handler.  No hardware claim is made.

Run: python3 -m unittest discover -s tests -v
"""

import ast
import asyncio
import enum
import importlib
import pathlib
import sys
import types
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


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
for _name in ("homeassistant", "homeassistant.components", "homeassistant.helpers"):
    _mod(_name).__path__ = []
_mod("homeassistant.core", CALLBACK_TYPE=object,
     callback=lambda fn: fn, HomeAssistant=object)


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


class _NumberDeviceClass(enum.StrEnum):
    HUMIDITY = "humidity"
    TEMPERATURE = "temperature"
    SIGNAL_STRENGTH = "signal_strength"


_mod("homeassistant.components.number",
     NumberEntity=type("NumberEntity", (), {}), NumberMode=_NumberMode,
     NumberDeviceClass=_NumberDeviceClass)
_mod("homeassistant.components.select",
     SelectEntity=type("SelectEntity", (), {}))
_mod("homeassistant.components.switch",
     SwitchEntity=type("SwitchEntity", (), {}))

class _BinarySensorDeviceClass(enum.StrEnum):
    RUNNING = "running"
    CONNECTIVITY = "connectivity"
    PROBLEM = "problem"


_mod("homeassistant.components.binary_sensor",
     BinarySensorEntity=type("BinarySensorEntity", (), {}),
     BinarySensorDeviceClass=_BinarySensorDeviceClass)


class _SensorDeviceClass(enum.StrEnum):
    ENUM = "enum"
    TEMPERATURE = "temperature"


_mod("homeassistant.components.sensor",
     SensorEntity=type("SensorEntity", (), {}),
     SensorDeviceClass=_SensorDeviceClass)


class _EntityCategory(enum.StrEnum):
    CONFIG = "config"
    DIAGNOSTIC = "diagnostic"


_mod("homeassistant.const", EntityCategory=_EntityCategory)


class _HomeAssistantError(Exception):
    def __init__(self, *args, translation_domain=None, translation_key=None):
        super().__init__(*args)
        self.translation_key = translation_key


_mod("homeassistant.exceptions", HomeAssistantError=_HomeAssistantError,
     ServiceValidationError=type(
         "ServiceValidationError", (_HomeAssistantError,), {}))

_pkg = _mod("gc")
_pkg.__path__ = [str(PKG)]


async def _no_connection(hass, address):
    raise _BleakError("no hardware in tests")


_mod("gc.ble_connection", async_establish_ble_connection=_no_connection)
_mod("gc.passive_sensor_coordinator",
     GoveePassiveSensorCoordinator=type("GoveePassiveSensorCoordinator", (), {}))

# const.py pulls in the whole light catalogue; stub it with values parsed
# from the real file so the sets cannot drift from production.
_const_tree = ast.parse((PKG / "const.py").read_text())
_const_values = {}
for _node in _const_tree.body:
    if isinstance(_node, ast.Assign) and isinstance(
            _node.targets[0], ast.Name) and _node.targets[0].id in (
            "DOMAIN", "ICE_MAKER_MODELS", "KETTLE_TEMPERATURE_MODELS",
            "PLUG_MODELS", "SIMPLE_POWER_APPLIANCE_MODELS"):
        _value = _node.value
        if isinstance(_value, ast.Call):  # frozenset({...})
            _const_values[_node.targets[0].id] = frozenset(
                ast.literal_eval(_value.args[0]))
        else:
            _const_values[_node.targets[0].id] = ast.literal_eval(_value)
_mod("gc.const", **_const_values)

afp = importlib.import_module("gc.appliance_family_protocol")
coord_mod = importlib.import_module("gc.appliance_coordinator")
ent_mod = importlib.import_module("gc.appliance_control_entities")
Coordinator = coord_mod.GoveeApplianceCoordinator


def frame(pro, command, payload=b""):
    body = bytearray((pro, command)) + bytearray(payload)
    body.extend(bytes(19 - len(body)))
    checksum = 0
    for byte in body:
        checksum ^= byte
    return bytes(body) + bytes((checksum,))


class FakeClient:
    """Captures writes; optionally answers queries via the notify handler."""

    def __init__(self, coordinator=None, responder=None):
        self.is_connected = True
        self.writes = []
        self._coordinator = coordinator
        self._responder = responder

    async def write_gatt_char(self, uuid, data, response=False):
        self.writes.append(bytes(data))
        if self._responder is not None:
            reply = self._responder(bytes(data))
            if reply is not None:
                self._coordinator._notify(0, bytearray(reply))

    async def disconnect(self):
        self.is_connected = False


def make(model, responder=None):
    coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", model)
    client = FakeClient(coordinator, responder)
    coordinator._client = client
    return coordinator, client


def entity(groups, platform, name):
    for candidate in groups[platform]:
        if candidate._attr_name == name:
            return candidate
    raise AssertionError(f"no {platform} entity named {name!r}: "
                         f"{[e._attr_name for e in groups[platform]]}")


class CreationTests(unittest.TestCase):
    def test_creation_per_family(self):
        expected = {
            # model: (select options or None, number names, switch names, sensor names)
            "H7111": (["gear", "auto", "sleep", "natural", "storm"],
                      ["Gear"], ["Oscillation"], []),
            "H7105": (["gear", "auto", "sleep", "natural"],
                      ["Gear", "Oscillation Speed", "Oscillation Angle"],
                      ["Oscillation"], []),
            "H7121": (None, ["Gear"], ["Child Lock", "Indicator Light"], ["Filter"]),
            "H7122": (["gear", "auto", "sleep"],
                      ["Gear", "Timer Hour", "Timer Minute"],
                      ["Child Lock", "Timer"], ["Air Quality", "Filter"]),
            "H7120": (["gear", "auto", "sleep"], ["Gear"], [], ["Air Quality"]),
            "H7126": (None, ["Gear"], [], ["Current Mode"]),
            "H7129": (["gear", "auto", "sleep", "turbo"], ["Gear"], [], []),
            "H7130": (None, ["Gear", "Constant Temperature Target",
                             "Timer Hour", "Timer Minute"],
                      ["Child Lock", "Constant Temperature", "Timer",
                       "Rotate", "Do Not Disturb"], []),
            "H7132": (["gear", "fan"],
                      ["Gear", "Constant Temperature Target"],
                      ["Constant Temperature"], []),
            "H7133": (["gear", "fan", "sleep"],
                      ["Gear", "Timer Hour", "Timer Minute"],
                      ["Timer", "Swing Leaf"],
                      ["Constant Temperature Target"]),
            "H7135": (["gear", "fan", "sleep"],
                      ["Gear", "Constant Temperature Target",
                       "Timer Hour", "Timer Minute"],
                      ["Constant Temperature", "Timer"], []),
            "H7140": (["gear"],
                      ["Gear", "Low Gear Position", "High Gear Position"],
                      [], []),
            "H7141": (["gear", "auto"], ["Gear", "Target Humidity"], [], []),
            "H7143": (["gear"], ["Gear"], [], []),
            "H7149": (None, ["Gear"], [], []),
            "H7150": (["gear", "auto", "dry_clothes"],
                      ["Gear", "Target Humidity"], ["Child Lock"], []),
            "H7151": (["gear", "dry_clothes"],
                      ["Gear", "Timer Hour", "Timer Minute"], ["Timer"],
                      ["Auto Stop", "Dry Time"]),
            "H7160": (["gear", "auto"], ["Gear", "Target Humidity"], [], []),
            "H7161": (["atmosphere"],
                      ["Custom Fog Level", "Custom Fog Minutes",
                       "Custom Lighting Minutes", "Custom Voice Minutes",
                       "Custom Voice Volume"],
                      ["Custom Lighting", "Custom Voice"], []),
            "H7170": (None, ["Delay Minutes", "Keep Warm Minutes",
                             "DIY 1 Temperature", "DIY 2 Temperature",
                             "DIY 3 Temperature", "DIY 4 Temperature"],
                      ["Delay Start", "Keep Warm"], ["Equipment Status"]),
            "H7171": (None, ["Delay Minutes", "Keep Warm Minutes"],
                      ["Delay Start", "Keep Warm"], ["Equipment Status"]),
            "H7173": (["diy", "boil", "tea", "coffee", "seek"],
                      ["Delay Minutes", "Keep Warm Minutes",
                       "Target Temperature"],
                      ["Delay Start", "Keep Warm"], ["Equipment Status"]),
            "H7175": (["diy", "green_tea", "oolong_tea", "coffee",
                       "red_tea", "slider"],
                      ["Delay Minutes", "Keep Warm Minutes",
                       "Target Temperature"],
                      ["Delay Start", "Keep Warm"], ["Equipment Status"]),
            "H7172": (None, ["Delay Minutes", "Ice Size"],
                      ["Delay Start"], []),
            "H7112": (None, [], [], []),   # insufficient evidence
            "H7106": (None, [], [], []),   # insufficient evidence
            "H5086": (None, [], [], []),   # plug: existing entities only
        }
        # H7140/H7143: gear-only select is suppressed, so no select entity.
        expected["H7140"] = (None,
                             ["Gear", "Low Gear Position",
                              "High Gear Position"], [], [])
        expected["H7143"] = (None, ["Gear"], [], [])
        for model, (options, numbers, switches, sensors) in expected.items():
            coordinator, _ = make(model)
            groups = ent_mod.appliance_control_entities(coordinator)
            if options is None:
                self.assertEqual(groups["select"], [], model)
            else:
                # H7133 also gets swing speed/wind-area selects.
                self.assertEqual(len(groups["select"]),
                                 3 if model == "H7133" else 1, model)
                self.assertEqual(groups["select"][0]._attr_options,
                                 options, model)
            self.assertEqual([e._attr_name for e in groups["number"]],
                             numbers, model)
            self.assertEqual([e._attr_name for e in groups["switch"]],
                             switches, model)
            self.assertEqual([e._attr_name for e in groups["sensor"]],
                             sensors, model)

    def test_every_appliance_model_factory_and_unique_ids(self):
        models = (_const_values["ICE_MAKER_MODELS"]
                  | _const_values["SIMPLE_POWER_APPLIANCE_MODELS"]
                  | _const_values["PLUG_MODELS"])
        self.assertEqual(len(_const_values["ICE_MAKER_MODELS"]
                             | _const_values["SIMPLE_POWER_APPLIANCE_MODELS"]), 61)
        self.assertEqual(len(models), 61 + len(_const_values["PLUG_MODELS"]))
        for model in sorted(models):
            coordinator, _ = make(model)
            groups = ent_mod.appliance_control_entities(coordinator)
            ids = [e._attr_unique_id for v in groups.values() for e in v]
            self.assertEqual(len(ids), len(set(ids)), model)
            for uid in ids:
                self.assertTrue(uid.startswith("aabbccddeeff_"), uid)


class ModeGearTests(unittest.IsolatedAsyncioTestCase):
    async def test_per_package_mode_numbering_frames(self):
        # H7105 auto=2 sync pro; H7111 sleep=5 plain; H7161 atmosphere=2.
        coordinator, client = make("H7105")
        groups = ent_mod.appliance_control_entities(coordinator)
        await groups["select"][0].async_select_option("auto")
        self.assertEqual(client.writes[0].hex(),
                         "3a0502000000000000000000000000000000003d")
        self.assertEqual(groups["select"][0].current_option, "auto")

        coordinator, client = make("H7111")
        groups = ent_mod.appliance_control_entities(coordinator)
        await groups["select"][0].async_select_option("sleep")
        self.assertEqual(client.writes[0].hex(),
                         "3305050000000000000000000000000000000033")
        # Readback query follows the write.
        self.assertEqual(client.writes[1].hex(),
                         "aa050000000000000000000000000000000000af")

        coordinator, client = make("H7161")
        groups = ent_mod.appliance_control_entities(coordinator)
        await groups["select"][0].async_select_option("atmosphere")
        self.assertEqual(client.writes[0][0], 0x3A)
        self.assertEqual(client.writes[0][2], 2)

    async def test_gear_frames_and_state(self):
        coordinator, client = make("H7111")
        groups = ent_mod.appliance_control_entities(coordinator)
        gear = entity(groups, "number", "Gear")
        await gear.async_set_native_value(3)
        self.assertEqual(client.writes[0].hex(),
                         "3305010300000000000000000000000000000034")
        self.assertEqual(gear.native_value, 3)
        self.assertEqual(groups["select"][0].current_option, "gear")

        # Gear-only family: no mode byte.
        coordinator, client = make("H7121")
        groups = ent_mod.appliance_control_entities(coordinator)
        await entity(groups, "number", "Gear").async_set_native_value(2)
        self.assertEqual(client.writes[0].hex(),
                         "3305020000000000000000000000000000000034")
        # Status reply updates gear (body[0], not a mode byte).
        coordinator._notify(0, bytearray(frame(0xAA, 0x05, bytes((4,)))))
        self.assertEqual(coordinator.gear, 4)
        self.assertEqual(coordinator.data["gear"], 4)

    async def test_mode_status_reply_updates_select(self):
        coordinator, _ = make("H7129")
        groups = ent_mod.appliance_control_entities(coordinator)
        coordinator._notify(0, bytearray(frame(0xAA, 0x05, bytes((0, 7, 0)))))
        self.assertEqual(groups["select"][0].current_option, "turbo")
        coordinator._notify(0, bytearray(frame(0xAA, 0x05, bytes((0, 1, 5)))))
        self.assertEqual(coordinator.gear, 5)
        self.assertEqual(groups["select"][0].current_option, "gear")

    async def test_custom_and_unknown_mode_refused(self):
        coordinator, client = make("H7111")
        with self.assertRaises(afp.InsufficientEvidenceError):
            await coordinator.async_set_mode("custom")
        with self.assertRaises(afp.InsufficientEvidenceError):
            await coordinator.async_set_mode("turbo")  # not in H7111 table
        self.assertEqual(client.writes, [])


class AutoHumidityTests(unittest.IsolatedAsyncioTestCase):
    async def test_simple_and_h7150_frames(self):
        coordinator, client = make("H7141")
        coordinator._notify(0, bytearray(frame(0xAA, 0x05, bytes((3, 0xBC)))))
        self.assertEqual(coordinator.auto_humidity.target_pct, 60)
        self.assertTrue(coordinator.auto_humidity.auto_close)
        groups = ent_mod.appliance_control_entities(coordinator)
        await entity(groups, "number", "Target Humidity") \
            .async_set_native_value(55)
        # auto_close preserved from the device reply (55 | 0x80 = 0xB7).
        self.assertEqual(client.writes[0],
                         afp.build_auto_humidity_write(
                             "H7141", 55, auto_close=True))
        self.assertEqual(client.writes[0][3], 0xB7)

        coordinator, client = make("H7150")
        await coordinator.async_set_auto_humidity(
            50, auto_close=True, comfortable=True)
        self.assertEqual(client.writes[0].hex(),
                         "33050301011388000000000000000000000000ae")

    async def test_gated_auto_humidity_refused(self):
        coordinator, client = make("H7151")  # goodsType-gated auto payload
        with self.assertRaises(afp.InsufficientEvidenceError):
            await coordinator.async_set_auto_humidity(50)
        with self.assertRaises(afp.InsufficientEvidenceError):
            await coordinator.async_set_mode("auto")
        self.assertEqual(client.writes, [])


class HeaterTests(unittest.IsolatedAsyncioTestCase):
    async def test_constant_temp_preserves_unit_and_auto_off(self):
        coordinator, client = make("H7135")
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x1A, bytes((1, 1, 0x9E, 0xDC)))))
        self.assertEqual(coordinator.constant_temp.target_temp_raw, 7900)
        self.assertTrue(coordinator.constant_temp.target_is_fahrenheit)
        groups = ent_mod.appliance_control_entities(coordinator)
        number = entity(groups, "number", "Constant Temperature Target")
        self.assertEqual(number.native_value, 79.0)
        await number.async_set_native_value(80)
        self.assertEqual(client.writes[0],
                         afp.build_constant_temp_write(
                             "H7135", is_open=True, auto_off_switch=1,
                             target_temp_raw=8000, target_is_fahrenheit=True))
        switch = entity(groups, "switch", "Constant Temperature")
        self.assertTrue(switch.is_on)
        await switch.async_turn_off()
        self.assertEqual(client.writes[2],
                         afp.build_constant_temp_write(
                             "H7135", is_open=False, auto_off_switch=1,
                             target_temp_raw=8000, target_is_fahrenheit=True))

    async def test_constant_temp_unknown_state_refused(self):
        coordinator, client = make("H7135")
        groups = ent_mod.appliance_control_entities(coordinator)
        with self.assertRaises(_HomeAssistantError):
            await entity(groups, "switch", "Constant Temperature") \
                .async_turn_on()
        self.assertEqual(client.writes, [])

    async def test_h7133_constant_temp_read_only(self):
        coordinator, client = make("H7133")
        groups = ent_mod.appliance_control_entities(coordinator)
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x1A, bytes((1, 0, 0x08, 0x98)))))
        sensor = entity(groups, "sensor", "Constant Temperature Target")
        self.assertEqual(sensor.native_value, 22.0)
        with self.assertRaises(afp.InsufficientEvidenceError):
            await coordinator.async_set_constant_temp(is_open=True)
        self.assertEqual(client.writes, [])

    async def test_gated_heater_auto_refuses_to_guess(self):
        for model in ("H7132", "H7133", "H7135"):
            coordinator, client = make(model)
            groups = ent_mod.appliance_control_entities(coordinator)
            self.assertNotIn("auto", groups["select"][0]._attr_options)
            with self.assertRaises(afp.InsufficientEvidenceError):
                await coordinator.async_set_mode("auto")
            with self.assertRaises(afp.InsufficientEvidenceError):
                await coordinator.async_set_heater_auto(
                    is_auto_off=True, target_temp_raw=7900)
            self.assertEqual(client.writes, [], model)

    async def test_heater_auto_explicit_variant_frame(self):
        coordinator, client = make("H7132")
        await coordinator.async_set_heater_auto(
            variant="legacy", is_auto_off=True, target_temp_raw=7900,
            target_is_fahrenheit=True)
        self.assertEqual(client.writes[0].hex(),
                         "3a0503019edc000000000000000000000000007f")


class LockShakeTests(unittest.IsolatedAsyncioTestCase):
    async def test_child_lock_frames_and_state(self):
        coordinator, client = make("H7121")
        groups = ent_mod.appliance_control_entities(coordinator)
        switch = entity(groups, "switch", "Child Lock")
        await switch.async_turn_on()
        self.assertEqual(client.writes[0].hex(),
                         "3310010000000000000000000000000000000022")
        self.assertTrue(switch.is_on)
        coordinator._notify(0, bytearray(frame(0xAA, 0x10, bytes((0,)))))
        self.assertFalse(switch.is_on)

        coordinator, client = make("H7150")
        await coordinator.async_set_child_lock(True)
        self.assertEqual(client.writes[0].hex(),
                         "331f02010000000000000000000000000000002f")

    async def test_h7151_child_lock_refused_pro_flag(self):
        coordinator, client = make("H7151")
        groups = ent_mod.appliance_control_entities(coordinator)
        self.assertNotIn("Child Lock",
                         [e._attr_name for e in groups["switch"]])
        with self.assertRaises(afp.InsufficientEvidenceError):
            await coordinator.async_set_child_lock(True)
        self.assertEqual(client.writes, [])

    async def test_shake_h7111_and_h7105(self):
        coordinator, client = make("H7111")
        groups = ent_mod.appliance_control_entities(coordinator)
        switch = entity(groups, "switch", "Oscillation")
        await switch.async_turn_on()
        # Encrypted handshake attempted first (no reply from the
        # fake), then plaintext fallback APK frame + readback.
        self.assertEqual(len(client.writes), 3)
        self.assertEqual(client.writes[1].hex(),
                         "331f01010000000000000000000000000000002c")
        self.assertTrue(coordinator._fan_plaintext_fallback)
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x1F, bytes((1, 0)))))
        self.assertFalse(switch.is_on)

        coordinator, client = make("H7105")
        groups = ent_mod.appliance_control_entities(coordinator)
        switch = entity(groups, "switch", "Oscillation")
        # Unknown shake settings: refuse instead of inventing speed/angle.
        with self.assertRaises(_HomeAssistantError):
            await switch.async_turn_on()
        self.assertEqual(client.writes, [])
        await entity(groups, "number", "Oscillation Speed") \
            .async_set_native_value(2)
        await entity(groups, "number", "Oscillation Angle") \
            .async_set_native_value(60)
        self.assertEqual(client.writes, [])  # pending only, no frame yet
        await switch.async_turn_on()
        self.assertEqual(client.writes[0].hex(),
                         "331d01023c038400000000000000000000000096")
        # Device reply updates shake state; off frame is the short form.
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x1D, bytes((1, 3, 90, 0x03, 0x84, 1)))))
        self.assertEqual(coordinator.shake_state.speed, 3)
        await switch.async_turn_off()
        self.assertEqual(client.writes[-2],
                         afp.build_h7105_shake_write(
                             afp.H7105Shake(False, 1, 30, 90.0, 0, 0)))


class AirFilterTests(unittest.IsolatedAsyncioTestCase):
    async def test_air_quality_and_filter_state(self):
        coordinator, _ = make("H7120")
        groups = ent_mod.appliance_control_entities(coordinator)
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x19, bytes((0x00, 0x7B, 2, 55)))))
        sensor = entity(groups, "sensor", "Air Quality")
        self.assertEqual(sensor.native_value, 123)
        self.assertEqual(sensor.extra_state_attributes,
                         {"air_status": 2, "percent_value": 55})

        coordinator, _ = make("H7122")
        groups = ent_mod.appliance_control_entities(coordinator)
        coordinator._notify(0, bytearray(frame(0xAA, 0x1C, bytes((42,)))))
        self.assertEqual(
            entity(groups, "sensor", "Air Quality").native_value, 42)
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x19, bytes((1, 10, 20, 30)))))
        filt = entity(groups, "sensor", "Filter")
        self.assertEqual(filt.native_value, "replace")
        self.assertEqual(filt.extra_state_attributes,
                         {"filter_values": [10, 20, 30]})

        coordinator, _ = make("H7121")
        groups = ent_mod.appliance_control_entities(coordinator)
        coordinator._notify(0, bytearray(frame(0xAA, 0x19, bytes((0, 40)))))
        self.assertEqual(entity(groups, "sensor", "Filter").native_value,
                         "ok")


class TimerDelayTests(unittest.IsolatedAsyncioTestCase):
    async def test_timer_toggle_preserves_schedule(self):
        coordinator, client = make("H7135")
        groups = ent_mod.appliance_control_entities(coordinator)
        switch = entity(groups, "switch", "Timer")
        with self.assertRaises(_HomeAssistantError):
            await switch.async_turn_on()  # unknown schedule: refuse
        self.assertEqual(client.writes, [])
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x13, bytes((0, 0x80, 22, 0, 0x40, 3, 0)))))
        self.assertTrue(switch.is_on)
        await entity(groups, "number", "Timer Hour").async_set_native_value(7)
        self.assertEqual(
            client.writes[0],
            afp.build_timer_group_write(
                "H7135", afp.TimerGroup(0, True, False, 7, 0, 0x40, 3, 0)))
        await switch.async_turn_off()
        self.assertEqual(
            client.writes[2],
            afp.build_timer_group_write(
                "H7135", afp.TimerGroup(0, False, False, 7, 0, 0x40, 3, 0)))

    async def test_delay_start_and_keep_warm(self):
        coordinator, client = make("H7170")
        groups = ent_mod.appliance_control_entities(coordinator)
        # Minutes first (pending), then switch sends the exact frame.
        await entity(groups, "number", "Keep Warm Minutes") \
            .async_set_native_value(120)
        self.assertEqual(client.writes, [])
        await entity(groups, "switch", "Keep Warm").async_turn_on()
        self.assertEqual(client.writes[0].hex(),
                         "3322010078000000000000000000000000000068")
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x22, bytes((1, 0x00, 0x78, 0x00)))))
        self.assertTrue(entity(groups, "switch", "Keep Warm").is_on)

        await coordinator.async_set_delay_start(
            True, minutes=30, timestamp=1700000000)
        self.assertEqual(client.writes[-2].hex(),
                         "332301001e6553f10000000000000000000000c8")
        coordinator._notify(
            0, bytearray(frame(0xAA, 0x23,
                               bytes((1, 0x00, 0x1E, 0x65, 0x53, 0xF1, 0x00)))))
        self.assertTrue(coordinator.delay_start.is_on)
        self.assertEqual(coordinator.delay_start.set_minutes, 30)

    async def test_delay_switch_uses_current_epoch(self):
        coordinator, client = make("H7172")
        groups = ent_mod.appliance_control_entities(coordinator)
        await entity(groups, "number", "Delay Minutes") \
            .async_set_native_value(15)
        with mock.patch.object(coord_mod.time, "time",
                               return_value=1700000000.0):
            await entity(groups, "switch", "Delay Start").async_turn_on()
        self.assertEqual(
            client.writes[0],
            afp.build_delay_start_write(
                "H7172", is_on=True, set_minutes=15, timestamp=1700000000))


class KettleIceTests(unittest.IsolatedAsyncioTestCase):
    async def test_kettle_mode_temp_pending_flow(self):
        coordinator, client = make("H7175")
        groups = ent_mod.appliance_control_entities(coordinator)
        # Mode first with no target: refuse, no frame.
        with self.assertRaises(_HomeAssistantError):
            await groups["select"][0].async_select_option("green_tea")
        self.assertEqual(client.writes, [])
        # Temperature first: pending only.
        await entity(groups, "number", "Target Temperature") \
            .async_set_native_value(80)
        self.assertEqual(client.writes, [])
        await groups["select"][0].async_select_option("green_tea")
        self.assertEqual(client.writes[0].hex(),
                         "3a05021f40000000000000000000000000000062")
        self.assertEqual(groups["select"][0].current_option, "green_tea")
        # Changing temperature now re-sends mode+temperature.
        await entity(groups, "number", "Target Temperature") \
            .async_set_native_value(90)
        self.assertEqual(
            client.writes[2],
            afp.build_kettle_mode_temp_write("H7175", "green_tea", 90))

    async def test_kettle_mode_unproven_models_refused(self):
        for model in ("H7170", "H7171", "H717A"):
            coordinator, client = make(model)
            groups = ent_mod.appliance_control_entities(coordinator)
            self.assertEqual(groups["select"], [], model)
            with self.assertRaises(afp.InsufficientEvidenceError):
                await coordinator.async_set_mode("diy")
            self.assertEqual(client.writes, [], model)

    async def test_ice_size_write_and_state(self):
        coordinator, client = make("H7172")
        groups = ent_mod.appliance_control_entities(coordinator)
        number = entity(groups, "number", "Ice Size")
        await number.async_set_native_value(2)
        self.assertEqual(client.writes[0].hex(),
                         "3305020000000000000000000000000000000034")
        self.assertEqual(number.native_value, 2)
        coordinator._notify(0, bytearray(frame(0xAA, 0x05, bytes((1,)))))
        self.assertEqual(number.native_value, 1)
        # Work status still decodes from cmd 0x19.
        coordinator._notify(0, bytearray(frame(0xAA, 0x19, bytes((1,)))))
        self.assertEqual(coordinator.work_status, "ice_making")


class PollTests(unittest.IsolatedAsyncioTestCase):
    async def test_poll_sends_evidenced_queries_and_folds_replies(self):
        replies = {
            0x01: frame(0xAA, 0x01, bytes((1,))),
            0x05: frame(0xAA, 0x05, bytes((3,))),  # gear-only body[0]
            0x10: frame(0xAA, 0x10, bytes((1,))),
            0x19: frame(0xAA, 0x19, bytes((0, 40))),
        }

        def responder(data):
            if data[0] != 0xAA:
                return None
            return replies.get(data[1])

        coordinator, client = make("H7121", responder=responder)
        snapshot = await coordinator._async_update_data()
        sent = [w.hex() for w in client.writes]
        self.assertEqual(sent[0], frame(0xAA, 0x01).hex())       # power
        self.assertIn(frame(0xAA, 0x05, bytes((0,))).hex(), sent)  # gear
        self.assertIn(frame(0xAA, 0x10).hex(), sent)              # child lock
        self.assertIn(frame(0xAA, 0x19).hex(), sent)              # filter
        self.assertTrue(snapshot["is_on"])
        self.assertEqual(snapshot["gear"], 3)
        self.assertTrue(snapshot["child_lock"])
        self.assertFalse(snapshot["filter_needs_replacement"])

    async def test_insufficient_model_polls_power_only(self):
        coordinator, client = make(
            "H7112",
            responder=lambda data: frame(0xAA, 0x01, bytes((1,)))
            if data[1] == 0x01 else None)
        await coordinator._async_update_data()
        self.assertEqual(len(client.writes), 1)
        self.assertEqual(client.writes[0][1], 0x01)


if __name__ == "__main__":
    unittest.main()
