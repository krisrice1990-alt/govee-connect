"""Batch 3 (v0.6.8): finish partial device settings/controls.

Newly wired here (exact-frame + entity tests):
  * H5089 night-light value number entity (33 1B 01 02 <value>, readback
    body [1, on, value]); wake/sleep (0x29/0x28) and RGB colour stay
    refused -- see the blocked tests below.
  * H7121 indicator light switch (33 16 <1|0>); no read layout is
    evidenced, so state is optimistic (unknown until set).
  * Heater auto revision gate: the SKU-list models H7136/H7137/H7138/
    H713D/H713E now resolve to the "h7135_new" builder variant at
    coordinator init, so async_set_heater_auto is callable with an
    explicit target for them; every other model still refuses.

Unchanged by refusal (negative tests):
  * H5127 settings setters -- pure builders only, no live GATT caller.
  * H5129 motion mapping -- climate-vs-motion dispute unresolved.
  * Fan oscillation (captured 33 16) -- still unwired; APK 33 1F 01
    shake stays the wired oscillation frame.
  * H60B0 -- all evidenced native frames already wired; no music
    readback or custom/palette builder exists.

Offline only: Home Assistant and bleak are stubbed, the BLE client is a
fake that captures exact frames.  No hardware claim is made.

Run: python3 -m unittest discover -s tests -v
"""

import ast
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
plug = importlib.import_module("gc.plug_protocol")
ports = importlib.import_module("gc.community_ports_protocol")
community = importlib.import_module("gc.community_family_protocol")
apk = importlib.import_module("gc.apk_trace_protocol")
Coordinator = coord_mod.GoveeApplianceCoordinator


def _source(relative: str) -> str:
    return (PKG / relative).read_text()


class FakeClient:
    """Captures writes; no replies (family writes are verified by frame)."""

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


def _entity(groups, platform, name):
    for candidate in groups[platform]:
        if candidate._attr_name == name:
            return candidate
    raise AssertionError(
        f"no {platform} entity named {name!r}: "
        f"{[e._attr_name for e in groups[platform]]}")


# ---------------------------------------------------------------------------
# 1. H5089 night-light value number
# ---------------------------------------------------------------------------


class H5089NightLightValueTests(unittest.IsolatedAsyncioTestCase):
    def test_number_entity_created_for_h5089_only(self):
        coordinator, _ = make("H5089")
        groups = ent_mod.appliance_control_entities(coordinator)
        names = [e._attr_name for e in groups["number"]]
        self.assertEqual(names, ["Night Light Value"])
        entity = _entity(groups, "number", "Night Light Value")
        # Raw signed-byte range of the Controller4NlSwitch payload
        # (Byte.parseByte); the APK extract labels no unit or UI range.
        self.assertEqual(entity._attr_native_min_value, -128)
        self.assertEqual(entity._attr_native_max_value, 127)
        self.assertEqual(entity._attr_native_step, 1)
        self.assertIsNone(entity._attr_native_unit_of_measurement)
        self.assertEqual(
            entity._attr_unique_id, "aabbccddeeff_appliance_number_night_light_value")

    def test_other_plug_models_get_no_value_number(self):
        for model in ("H5086", "H5083", "H5080"):
            coordinator, _ = make(model)
            groups = ent_mod.appliance_control_entities(coordinator)
            self.assertEqual(groups["number"], [], model)

    def test_value_reads_from_night_light_snapshot(self):
        coordinator, _ = make("H5089")
        groups = ent_mod.appliance_control_entities(coordinator)
        entity = _entity(groups, "number", "Night Light Value")
        self.assertIsNone(entity.native_value)
        coordinator.data = {
            "plug_night_light": plug.NightLightState(on=True, value=42)}
        self.assertEqual(entity.native_value, 42)
        coordinator.data = {
            "plug_night_light": plug.NightLightState(on=False, value=-5)}
        self.assertEqual(entity.native_value, -5)

    def test_value_frame_is_exact(self):
        # 33 1B 01 02 <value>, 20-byte XOR envelope.
        self.assertEqual(
            plug.build_night_light_value_write_frame("H5089", 42)[:5].hex(),
            "331b01022a")
        self.assertEqual(
            plug.build_night_light_value_write_frame("H5089", -5)[:5].hex(),
            "331b0102fb")
        with self.assertRaises(ValueError):
            plug.build_night_light_value_write_frame("H5089", 128)
        with self.assertRaises(ValueError):
            plug.build_night_light_value_write_frame("H5089", -129)

    async def test_set_routes_to_plug_value_setter(self):
        coordinator, _ = make("H5089")
        groups = ent_mod.appliance_control_entities(coordinator)
        entity = _entity(groups, "number", "Night Light Value")
        coordinator.async_set_plug_night_light_value = mock.AsyncMock()
        await entity._set_local(42)
        coordinator.async_set_plug_night_light_value.assert_awaited_once_with(42)

    def test_wake_sleep_and_colour_still_unwired(self):
        # Wake/sleep need full 0x29/0x28 payloads whose `extra` field and
        # repeat/wake_time semantics were not traced to UI callers, and
        # there is no coordinator read/write path for them; the steady
        # night-light RGB colour payload is not in the APK extract at all
        # (lasswellt RGB is account/AWS, not a local BLE payload).
        coordinator, _ = make("H5089")
        for missing in ("async_set_plug_night_light_wake",
                        "async_set_plug_night_light_sleep",
                        "async_set_plug_night_light_colour",
                        "async_set_plug_night_light_rgb"):
            self.assertFalse(hasattr(coordinator, missing), missing)
        self.assertIn("H5089_NIGHT_LIGHT_COLOUR", community.REFUSALS)
        self.assertIn("untraced", community.REFUSALS["H5089_NIGHT_LIGHT_COLOUR"])


# ---------------------------------------------------------------------------
# 2. H7121 indicator light switch
# ---------------------------------------------------------------------------


class H7121IndicatorLightTests(unittest.IsolatedAsyncioTestCase):
    def test_switch_created_for_h7121_only(self):
        coordinator, _ = make("H7121")
        self.assertIn("indicator_light", coord_mod.appliance_features("H7121"))
        groups = ent_mod.appliance_control_entities(coordinator)
        names = [e._attr_name for e in groups["switch"]]
        self.assertEqual(names, ["Child Lock", "Indicator Light"])
        entity = _entity(groups, "switch", "Indicator Light")
        self.assertIsNone(entity.is_on)  # unknown until set: no read layout
        for model in ("H7122", "H7120", "H7129"):
            other, _ = make(model)
            self.assertNotIn("indicator_light",
                             coord_mod.appliance_features(model))
            other_groups = ent_mod.appliance_control_entities(other)
            self.assertNotIn(
                "Indicator Light",
                [e._attr_name for e in other_groups["switch"]], model)

    async def test_exact_frame_and_optimistic_state(self):
        coordinator, client = make("H7121")
        await coordinator.async_set_indicator_light(True)
        # 33 16 01 + zero padding, XOR checksum 0x33^0x16^0x01 = 0x24.
        self.assertEqual(client.writes, [
            bytes.fromhex("331601" + "00" * 16 + "24")])
        self.assertIs(coordinator.indicator_light, True)
        groups = ent_mod.appliance_control_entities(coordinator)
        self.assertIs(
            _entity(groups, "switch", "Indicator Light").is_on, True)
        await coordinator.async_set_indicator_light(False)
        self.assertEqual(client.writes[1][:3].hex(), "331600")
        self.assertIs(coordinator.indicator_light, False)

    async def test_refused_where_not_evidenced(self):
        coordinator, _ = make("H7122")
        with self.assertRaises(afp.InsufficientEvidenceError):
            await coordinator.async_set_indicator_light(True)

    def test_no_indicator_read_layout_evidenced(self):
        source = _source("appliance_family_protocol.py")
        self.assertNotIn("def build_indicator_light_read", source)
        self.assertNotIn("def parse_indicator_light", source)


# ---------------------------------------------------------------------------
# 3. Heater auto revision gate (SKU-list models only)
# ---------------------------------------------------------------------------


class HeaterAutoVariantTests(unittest.IsolatedAsyncioTestCase):
    def test_builder_variant_translates_resolver(self):
        self.assertEqual(
            afp.heater_auto_builder_variant("H7136"), "h7135_new")
        self.assertEqual(
            afp.heater_auto_builder_variant("H7135", goods_type=214),
            "h7135_new")
        self.assertEqual(
            afp.heater_auto_builder_variant(
                "H7135", goods_type=153, protocol=1.2), "h7135_new")
        self.assertEqual(
            afp.heater_auto_builder_variant(
                "H7135", goods_type=153, protocol=1.1), "legacy")
        self.assertIsNone(afp.heater_auto_builder_variant("H7135"))
        # h7132's gate is SKU+firmware (Support.t), not the h7135
        # goodsType table: no translation is evidenced there.
        self.assertIsNone(
            afp.heater_auto_builder_variant("H7132", goods_type=214))

    def test_variant_resolves_at_init_for_sku_list_models(self):
        for model in ("H7136", "H7137", "H7138", "H713D", "H713E"):
            coordinator, _ = make(model)
            self.assertEqual(
                coordinator.heater_auto_variant, "h7135_new", model)
        for model in ("H7134", "H7135", "H713C", "H7132", "H7133", "H7130"):
            coordinator, _ = make(model)
            self.assertIsNone(coordinator.heater_auto_variant, model)

    async def test_auto_write_now_sends_for_h7136(self):
        coordinator, client = make("H7136")
        await coordinator.async_set_heater_auto(
            is_auto_off=False, target_temp_raw=700)
        self.assertEqual(
            client.writes[0],
            afp.build_heater_auto_write(
                "H7136", variant="h7135_new", is_auto_off=False,
                target_temp_raw=700))
        # Mode readback follows the write.
        self.assertEqual(client.writes[1], afp.build_mode_query("H7136"))

    async def test_auto_still_refuses_without_variant(self):
        coordinator, _ = make("H7135")
        with self.assertRaises(afp.InsufficientEvidenceError):
            await coordinator.async_set_heater_auto(target_temp_raw=700)

    def test_auto_still_not_offered_by_mode_select(self):
        # Select exposure stays blocked: the APK auto UI's target
        # temperature source is not traced, so async_set_mode("auto")
        # has no evidenced target to send for these heaters.
        for model in ("H7136", "H7137", "H7138", "H713D", "H713E"):
            self.assertNotIn("auto", coord_mod.controllable_modes(model))


# ---------------------------------------------------------------------------
# 4. Refusals that stay refused
# ---------------------------------------------------------------------------


class H5127SettingsBlockedTests(unittest.TestCase):
    def test_settings_builders_have_no_live_caller(self):
        # Pure builders exist in apk_trace_protocol; no production
        # coordinator or entity module calls them, because the H5127
        # has no evidenced local transport caller: the passive
        # coordinator is advertisement-only, the status frames arrive
        # over IoT/gateway, and no GATT service/characteristic UUID
        # literal is in the evidence.
        for relative in ("passive_sensor_coordinator.py",
                         "sensor_family_protocol.py",
                         "sensor.py", "binary_sensor.py",
                         "number.py", "switch.py", "select.py"):
            self.assertNotIn("build_h5127_", _source(relative), relative)
        self.assertIn(
            '("H5127", "presence_extras")',
            _source("sensor_family_protocol.py"))

    def test_readback_entities_are_the_wired_half(self):
        # The parsed status fields ARE exposed as read-only diagnostic
        # entities; only the setters are blocked.
        source = _source("sensor_family_protocol.py")
        for field in ("radar_sensitivity", "only_identify_human",
                      "check_distance", "no_human_judge_time",
                      "has_human_judge_time", "target_exclusion_start",
                      "target_exclusion_end"):
            self.assertIn(field, source)


class H5129GuardTests(unittest.TestCase):
    def test_motion_guard_still_stands(self):
        refusal = community.REFUSALS["H5129_MOTION"]
        self.assertIn("Outdoor Motion Sensor", refusal)
        self.assertIn("6-byte climate", refusal)
        self.assertIn("needs a real advertisement capture", refusal)
        # No new exact evidence in the tree settles climate-vs-motion:
        # no H5129 parser/layout exists outside the refusal text and
        # the boundary registry.
        self.assertIn(
            '("H5129", "motion")',
            _source("sensor_family_protocol.py"))
        self.assertNotIn("def parse_h5129_motion", _source("sensor_protocol.py"))
        self.assertNotIn("def build_h5129_motion", _source("apk_trace_protocol.py"))


class FanOscillationRefusalTests(unittest.TestCase):
    def test_captured_frame_still_unwired(self):
        self.assertIn("handshake", ports.FAN_OSCILLATION_WIRING_REFUSAL)
        for relative in ("appliance_coordinator.py",
                         "appliance_control_entities.py",
                         "switch.py", "number.py", "select.py"):
            self.assertNotIn(
                "build_fan_oscillation_frame", _source(relative), relative)
        # The encrypted wrapper is pure framing only; no coordinator
        # holds a fan session.
        self.assertNotIn(
            "FanEncryptedSession", _source("appliance_coordinator.py"))

    def test_apk_shake_frame_stays_wired(self):
        self.assertEqual(
            afp.build_shake_write("H7101", True)[:4].hex(), "331f0101")
        coordinator, _ = make("H7101")
        groups = ent_mod.appliance_control_entities(coordinator)
        self.assertIn(
            "Oscillation",
            [e._attr_name for e in groups["switch"]])


class H60B0RemainingTests(unittest.TestCase):
    def test_no_music_readback_or_custom_builder_exists(self):
        source = _source("community_ports_protocol.py")
        self.assertNotIn("def build_h60b0_music_read", source)
        self.assertNotIn("def build_h60b0_custom", source)
        self.assertNotIn("def build_h60b0_palette", source)

    def test_all_evidenced_native_frames_are_wired(self):
        # Music preset select, top-zone ripple number, bottom-zone CT
        # number, top/side/bottom sub-light switches: the complete set
        # the Details JSON row + community ports evidence for H60B0.
        self.assertIn("GoveeH60B0MusicEffectSelect", _source("select.py"))
        self.assertIn("GoveeH60B0RippleFlowSpeed", _source("number.py"))
        self.assertIn(
            "GoveeH60B0BottomColorTemperature", _source("number.py"))
        self.assertIn("GoveeH60B0SubLightSwitch", _source("switch.py"))
        for builder in ("build_h60b0_music_effect_frame",
                        "build_h60b0_ripple_flow_frame",
                        "build_h60b0_ct_frame",
                        "build_h60b0_sub_switch_frame"):
            self.assertTrue(hasattr(ports, builder), builder)


if __name__ == "__main__":
    unittest.main()
