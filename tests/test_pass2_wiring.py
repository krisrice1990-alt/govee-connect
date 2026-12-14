"""Pass-2 wiring: H6022 LAN matrix service, appliance bean
coordinator/entity wiring, fan MAC+1 resolver/discovery hook.

Offline only: HA/bleak stubbed, fake BLE client captures frames,
replies fed through the coordinator's real notify handler.
APK evidence paths are cited in appliance_family_protocol.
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


def _mod(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module
    # Pin the parent package attribute too: other test files stub
    # the same HA modules, and `from package import submodule`
    # must see this file's stub regardless of load order.
    if "." in name:
        parent_name, _, child = name.rpartition(".")
        parent = sys.modules.get(parent_name)
        if parent is not None:
            setattr(parent, child, module)
    return module


class _BleakError(Exception):
    pass


_mod("bleak", BleakClient=type("BleakClient", (), {}), BleakError=_BleakError)
_mod("bleak.exc", BleakError=_BleakError)
_mod("bleak.backends.device", BLEDevice=type("BLEDevice", (), {}))
_mod("bleak.backends", device=sys.modules["bleak.backends.device"])
for _name in ("homeassistant", "homeassistant.components",
              "homeassistant.helpers"):
    if _name not in sys.modules:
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
_mod("homeassistant.components.number",
     NumberEntity=type("NumberEntity", (), {}),
     NumberMode=enum.StrEnum("NumberMode", {"BOX": "box", "AUTO": "auto"}),
     NumberDeviceClass=enum.StrEnum(
         "NumberDeviceClass",
         {"HUMIDITY": "humidity", "TEMPERATURE": "temperature"}))
_mod("homeassistant.components.select",
     SelectEntity=type("SelectEntity", (), {}))
_mod("homeassistant.components.switch",
     SwitchEntity=type("SwitchEntity", (), {}))
_mod("homeassistant.components.sensor",
     SensorEntity=type("SensorEntity", (), {}),
     SensorDeviceClass=enum.StrEnum(
         "SensorDeviceClass", {"ENUM": "enum", "TEMPERATURE": "temperature", "SIGNAL_STRENGTH": "signal_strength"}))
_mod("homeassistant.components.binary_sensor",
     BinarySensorEntity=type("BinarySensorEntity", (), {}),
     BinarySensorDeviceClass=enum.StrEnum(
         "BinarySensorDeviceClass",
         {"RUNNING": "running", "CONNECTIVITY": "connectivity",
          "PROBLEM": "problem"}))
_mod("homeassistant.const", EntityCategory=enum.StrEnum(
    "EntityCategory", {"CONFIG": "config", "DIAGNOSTIC": "diagnostic"}))


class _HomeAssistantError(Exception):
    def __init__(self, *args, translation_domain=None, translation_key=None):
        super().__init__(*args)
        self.translation_key = translation_key


_mod("homeassistant.exceptions", HomeAssistantError=_HomeAssistantError,
     ServiceValidationError=type(
         "ServiceValidationError", (_HomeAssistantError,), {}))

# LAN light stubs
_BLE_DEVICES = {}
_mod("homeassistant.components.bluetooth",
     async_ble_device_from_address=lambda hass, address, connectable=True:
     _BLE_DEVICES.get(address.strip().upper()),
     async_last_service_info=lambda hass, address, connectable=True: None)
_mod("homeassistant.components.light",
     ATTR_BRIGHTNESS="brightness", ATTR_COLOR_TEMP_KELVIN="color_temp_kelvin",
     ATTR_EFFECT="effect", ATTR_RGB_COLOR="rgb_color",
     ATTR_TRANSITION="transition", EFFECT_OFF="off",
     LightEntity=type("LightEntity", (), {}))
_mod("homeassistant.components.light.const",
     ColorMode=enum.StrEnum("ColorMode", {"RGB": "rgb", "COLOR_TEMP": "color_temp",
                                          "ONOFF": "onoff",
                                          "BRIGHTNESS": "brightness"}),
     LightEntityFeature=enum.IntFlag("LightEntityFeature",
                                     {"EFFECT": 4, "TRANSITION": 32}))
_mod("homeassistant.helpers.config_validation", byte=int)
_mod("homeassistant.helpers.restore_state",
     RestoreEntity=type("RestoreEntity", (), {}))
_mod("voluptuous")

_pkg = _mod("gc2")
_pkg.__path__ = [str(PKG)]


async def _no_connection(hass, address, **kwargs):
    raise _BleakError("no hardware in tests")


_mod("gc2.ble_connection", async_establish_ble_connection=_no_connection)
_mod("gc2.passive_sensor_coordinator",
     GoveePassiveSensorCoordinator=type("GoveePassiveSensorCoordinator", (), {}))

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
_const_values.update({
    "CONF_FADE": "fade", "CONF_FADE_OFF": "fade_off",
    "CONF_FADE_ON": "fade_on", "CONF_LAN_SKU": "lan_sku",
    "DEFAULT_FADE": 0,
})
_mod("gc2.const", **_const_values)

afp = importlib.import_module("gc2.appliance_family_protocol")
coord_mod = importlib.import_module("gc2.appliance_coordinator")
ent_mod = importlib.import_module("gc2.appliance_control_entities")
ports = importlib.import_module("gc2.community_ports_protocol")
resolver_mod = importlib.import_module("gc2.ble_device_resolver")
# lan_light imports the kelvin curve from light_commands;
# stub that boundary here (real curve fixtures are in
# tests/test_open_list_20261214.py).
_mod("gc2.light_commands", kelvin_to_rgb=lambda kelvin: (255, 240, 220))
lan_light = importlib.import_module("gc2.lan_light")
Coordinator = coord_mod.GoveeApplianceCoordinator


def frame(pro, command, payload=b""):
    body = bytearray((pro, command)) + bytearray(payload)
    body.extend(bytes(19 - len(body)))
    checksum = 0
    for byte in body:
        checksum ^= byte
    return bytes(body) + bytes((checksum,))


class FakeClient:
    def __init__(self, coordinator=None):
        self.is_connected = True
        self.writes = []
        self._coordinator = coordinator

    async def write_gatt_char(self, uuid, data, response=False):
        self.writes.append(bytes(data))

    async def disconnect(self):
        self.is_connected = False


def make(model):
    coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", model)
    client = FakeClient(coordinator)
    coordinator._client = client
    return coordinator, client


def entity(groups, platform, name):
    for candidate in groups[platform]:
        if candidate._attr_name == name:
            return candidate
    raise AssertionError(f"no {platform} entity {name!r}")


def feed(coordinator, pro, command, payload):
    coordinator._notify(0, bytearray(frame(pro, command, payload)))


class H7161CustomTests(unittest.IsolatedAsyncioTestCase):
    async def test_fog_level_reply_write_and_refusal(self):
        coordinator, client = make("H7161")
        groups = ent_mod.appliance_control_entities(coordinator)
        level = entity(groups, "number", "Custom Fog Level")
        # Unknown compound state: refuse, zero frames.
        with self.assertRaises(Exception):
            await level.async_set_native_value(2)
        self.assertEqual(client.writes, [])
        # Reply: fog gear 1, minutes -1 sentinel, leave 30 s.
        feed(coordinator, 0xAA, 0x05,
             bytes([1, 1, 1, 0xFF, 0xFF, 0, 0, 30]))
        self.assertEqual(coordinator.h7161_custom["fog"].level, 1)
        self.assertEqual(coordinator.h7161_custom["fog"].minutes, -1)
        self.assertIsNone(entity(
            groups, "number", "Custom Fog Minutes").native_value)
        await level.async_set_native_value(2)
        # Write preserves minutes=-1; readback query follows.
        self.assertEqual(client.writes[0][:7].hex(), "3a05010102ffff")
        self.assertEqual(client.writes[1][:4].hex(), "aa050101")
        self.assertEqual(level.native_value, 2)

    async def test_voice_switch_preserves_code_volume_minutes(self):
        coordinator, client = make("H7161")
        feed(coordinator, 0xAA, 0x05,
             bytes([1, 3, 0, 4, 55, 0, 45, 0, 0, 0]))
        groups = ent_mod.appliance_control_entities(coordinator)
        voice = entity(groups, "switch", "Custom Voice")
        self.assertFalse(voice.is_on)
        await voice.async_turn_on()
        self.assertEqual(client.writes[0][:9].hex(), "3a050103010437002d")
        self.assertTrue(voice.is_on)

    def test_query_frames_include_custom_kinds(self):
        coordinator, _ = make("H7162")
        queries = [f[:4].hex() for f in coordinator.family_query_frames()]
        for expected in ("aa050101", "aa050102", "aa050103"):
            self.assertIn(expected, queries)


class SwingRotateNotDisturbTests(unittest.IsolatedAsyncioTestCase):
    async def test_swing_selects_and_switch(self):
        coordinator, client = make("H7133")
        groups = ent_mod.appliance_control_entities(coordinator)
        speed = entity(groups, "select", "Swing Speed")
        with self.assertRaises(Exception):
            await speed.async_select_option("high")
        self.assertEqual(client.writes, [])
        feed(coordinator, 0xAA, 0x2A, bytes([1, 0x21]))  # speed2 area1
        self.assertEqual(speed.current_option, "mid")
        self.assertEqual(
            entity(groups, "select", "Swing Wind Area").current_option,
            "all")
        await speed.async_select_option("high")
        self.assertEqual(client.writes[0][:4].hex(), "332a0131")
        await entity(groups, "switch", "Swing Leaf").async_turn_off()
        self.assertEqual(client.writes[2][:4].hex(), "332a0031")

    async def test_rotate_and_not_disturb(self):
        coordinator, client = make("H7130")
        groups = ent_mod.appliance_control_entities(coordinator)
        rotate = entity(groups, "switch", "Rotate")
        await rotate.async_turn_on()
        self.assertEqual(client.writes[0][:3].hex(), "331801")
        disturb = entity(groups, "switch", "Do Not Disturb")
        with self.assertRaises(Exception):
            await disturb.async_turn_on()
        feed(coordinator, 0xAA, 0x16, bytes([0, 22, 30, 7, 0]))
        self.assertFalse(disturb.is_on)
        self.assertEqual(disturb.extra_state_attributes["start"], "22:30")
        await disturb.async_turn_on()
        self.assertEqual(client.writes[-2][:7].hex(), "331601161e0700")


class WaterDehumidifierTests(unittest.TestCase):
    def test_water_level_raw_no_unit(self):
        coordinator, _ = make("H7145")
        groups = ent_mod.appliance_control_entities(coordinator)
        water = entity(groups, "sensor", "Water Level")
        self.assertIsNone(getattr(water, "_attr_native_unit_of_measurement",
                                  None))
        feed(coordinator, 0xAA, 0x22, bytes([8, 0, 90]))
        self.assertEqual(water.native_value, 8)
        self.assertTrue(water.extra_state_attributes["low_water"])
        self.assertEqual(
            entity(groups, "sensor", "Water Endurance").native_value, 90)
        self.assertIn("aa22", [f[:2].hex() for f in
                                coordinator.family_query_frames()])

    def test_dehumidifier_state_and_run_binary_sensors(self):
        coordinator, _ = make("H7151")
        groups = ent_mod.appliance_control_entities(coordinator)
        self.assertEqual(len(groups["binary_sensor"]), 16)
        feed(coordinator, 0xAA, 0x19, bytes([0, 60, 1, 0, 30, 1, 0, 1, 0]))
        self.assertTrue(entity(
            groups, "binary_sensor", "Compressor Working").is_on)
        self.assertFalse(entity(
            groups, "binary_sensor", "Fan Working").is_on)
        self.assertEqual(
            entity(groups, "sensor", "Auto Stop").native_value, 60)
        feed(coordinator, 0xAA, 0x17, bytes([0, 0, 0, 1] + [0] * 7))
        self.assertTrue(entity(
            groups, "binary_sensor", "Water Full").is_on)
        self.assertFalse(entity(
            groups, "binary_sensor", "Coil Error").is_on)
        queries = [f[:2].hex() for f in coordinator.family_query_frames()]
        self.assertIn("aa19", queries)
        self.assertIn("aa17", queries)


class GearPositionTests(unittest.IsolatedAsyncioTestCase):
    async def test_low_high_bounds_and_invariant(self):
        coordinator, client = make("H7140")
        groups = ent_mod.appliance_control_entities(coordinator)
        low = entity(groups, "number", "Low Gear Position")
        with self.assertRaises(Exception):
            await low.async_set_native_value(2)
        feed(coordinator, 0xAA, 0x1C, bytes([1, 8]))
        self.assertEqual(low.native_value, 1)
        self.assertEqual(
            entity(groups, "number", "High Gear Position").native_value, 8)
        await low.async_set_native_value(3)
        self.assertEqual(client.writes[0][:4].hex(), "331c0103")
        # low must stay below high: 8 refused, no frame.
        writes = len(client.writes)
        with self.assertRaises(Exception):
            await low.async_set_native_value(8)
        self.assertEqual(len(client.writes), writes)
        await entity(groups, "number",
                     "High Gear Position").async_set_native_value(5)
        self.assertEqual(client.writes[-2][:4].hex(), "331c0205")


class KettleDiyTests(unittest.IsolatedAsyncioTestCase):
    async def test_slot_edit_preserves_sibling_and_unset(self):
        coordinator, client = make("H7170")
        groups = ent_mod.appliance_control_entities(coordinator)
        diy1 = entity(groups, "number", "DIY 1 Temperature")
        with self.assertRaises(Exception):
            await diy1.async_set_native_value(80)
        child = afp.KettleDiyChild(80.0, True, 1, True)
        reply = afp.build_frame(
            0xAA, 0x05, bytes([2, 0]) + child.to_bytes() + b"\xff" * 4)
        coordinator._notify(0, bytearray(reply))
        self.assertEqual(diy1.native_value, 80.0)
        self.assertEqual(diy1.extra_state_attributes["diy_id"], 1)
        # Unset slot refuses (no diy_id to preserve).
        with self.assertRaises(Exception):
            await entity(groups, "number",
                         "DIY 2 Temperature").async_set_native_value(70)
        await diy1.async_set_native_value(90)
        write = client.writes[0]
        self.assertEqual(write[2:4].hex(), "0200")
        self.assertEqual(write[8:12], b"\xff" * 4)  # sibling stays unset
        self.assertEqual(
            afp.KettleDiyChild.from_bytes(write[4:8]).temp_c, 90.0)
        # H7175 gets no DIY feature/entities.
        other, _ = make("H7175")
        self.assertNotIn("kettle_diy", other.features)

    def test_diy_group_range_refused(self):
        with self.assertRaises(ValueError):
            afp.build_kettle_diy_query("H7170", 2)
        self.assertIsNone(afp.parse_kettle_diy_reply(
            afp.build_frame(0xAA, 0x05, bytes([0, 1, 0]))))


class _FakeLanCoordinator:
    def __init__(self, sku):
        self.sku = sku
        self.calls = []

    async def async_set_h6022_matrix_scene(self, groups, **kwargs):
        self.calls.append(("single", groups, kwargs))

    async def async_set_h6022_matrix_scene_multi(self, blocks, **kwargs):
        self.calls.append(("multi", blocks, kwargs))


def _lan_light(sku):
    light = object.__new__(lan_light.GoveeLight)
    light._coordinator = _FakeLanCoordinator(sku)
    light._device_label = sku
    light._attr_is_on = False
    light._attr_effect = None
    light.async_write_ha_state = lambda: None
    return light


class H6022ServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_lan_h6022_single_and_multi(self):
        light = _lan_light("H6022")
        await light.async_set_h6022_matrix_scene(
            [{"leds": [0, 1], "rgb_color": [255, 0, 0]}],
            level=90, mode="up", rate=40)
        kind, groups, kwargs = light._coordinator.calls[0]
        self.assertEqual(kind, "single")
        self.assertEqual(groups, [((255, 0, 0), [0, 1])])
        self.assertEqual(kwargs["mode"], 0x01)
        self.assertEqual(kwargs["level"], 90)
        await light.async_set_h6022_matrix_scene_multi(
            [{"groups": [{"leds": [5], "rgb_color": [0, 255, 0]}],
              "mode": "down-left"}])
        kind, blocks, _ = light._coordinator.calls[1]
        self.assertEqual(kind, "multi")
        self.assertEqual(blocks[0]["mode"], 0x07)

    async def test_sku_gate_refuses_other_models(self):
        for sku in ("H6020", "H60B0", "", None):
            light = _lan_light(sku)
            with self.assertRaises(Exception):
                await light.async_set_h6022_matrix_scene(
                    [{"leds": [0], "rgb_color": [1, 2, 3]}])
            self.assertEqual(light._coordinator.calls, [])

    def test_service_registration_and_strings(self):
        services = (PKG / "services.yaml").read_text()
        self.assertIn("set_h6022_matrix_scene:", services)
        self.assertIn("set_h6022_matrix_scene_multi:", services)
        light_services = (PKG / "light_services.py").read_text()
        self.assertIn('"set_h6022_matrix_scene"', light_services)
        self.assertIn("_H6022_MATRIX_SCHEMA", light_services)
        self.assertIn("H6022_MATRIX_LED_COUNT", light_services)


class FanMacPlusOneTests(unittest.IsolatedAsyncioTestCase):
    async def test_resolver_exact_first_then_fan_plus_one(self):
        resolver = resolver_mod.BLEDeviceResolver()
        _BLE_DEVICES.clear()
        _BLE_DEVICES["AA:BB:CC:DD:EE:01"] = object()
        # Known fan, base configured: resolves advertised +1.
        resolution = await resolver.async_resolve(
            object(), "AA:BB:CC:DD:EE:00", "H7111")
        self.assertIsNotNone(resolution)
        # Unknown model: neighbour never merged.
        self.assertIsNone(await resolver.async_resolve(
            object(), "AA:BB:CC:DD:EE:00", "H6000"))
        # No model: exact only.
        self.assertIsNone(await resolver.async_resolve(
            object(), "AA:BB:CC:DD:EE:00"))
        # Exact address wins when present.
        exact = object()
        _BLE_DEVICES["AA:BB:CC:DD:EE:00"] = exact
        resolution = await resolver.async_resolve(
            object(), "AA:BB:CC:DD:EE:00", "H7101")
        self.assertIs(resolution.device, exact)
        _BLE_DEVICES.clear()

    def test_base_address_inverse_gated(self):
        self.assertEqual(
            ports.fan_base_address("H7111", "AA:BB:CC:DD:EF:00"),
            "AA:BB:CC:DD:EE:FF")
        self.assertEqual(
            ports.fan_base_address("H6000", "AA:BB:CC:DD:EE:01"),
            "AA:BB:CC:DD:EE:01")
        self.assertIsNone(ports.fan_base_address("H7111", "nope"))

    def test_discovery_counterpart_hook_present(self):
        text = (PKG / "config_flow.py").read_text()
        self.assertIn("_fan_counterpart_configured", text)
        self.assertIn("fan_base_address", text)
        coord = (PKG / "appliance_coordinator.py").read_text()
        self.assertIn("model=self.model", coord)


if __name__ == "__main__":
    unittest.main()
