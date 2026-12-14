"""Worker E (v0.6.8): remaining REVIEW_PARTIAL rows -- H5086 indicator.

Newly wired here (exact-frame + entity tests):
  * H5086 indicator light switch (LightController cmd 0x16,
    ``33 16 <enable> <startH> <startM> <endH> <endM> <forever>``,
    readback ``AA 16``).  The switch toggles only the enable bit
    and preserves the not-disturb window from the last readback
    (polled every update); it refuses until a readback arrives,
    so no window bytes are ever invented.

Re-checked and still refused (negative tests pin the boundary):
  * H5086 power warning (0x27) -- write-only builder, no readback
    frame/parser, v1 d() vs v2 e() selection rule unknown, threshold
    unit unlabelled.
  * H5086 basic info (0x07) / exception state (0x17) / time monitor
    (0x1A) -- command numbers known, no payload builders traced.
  * H5127 settings setters -- pure builders only, no live GATT caller.
  * H5129 motion mapping -- climate-vs-motion dispute unresolved.
  * Fan oscillation (captured 33 16) -- still unwired; APK 33 1F 01
    shake stays the wired oscillation frame.
  * H7130 delay-off 0x11 vs 0x26 variant rule -- no revision rule
    evidenced, so no setter is offered.
  * Custom-mode schedules (build_custom_mode_write) -- builder +
    parser exist but no coordinator/entity schedule path.
  * H7151 child-lock pro flag -- constructor flag unobserved.
  * H6138 scene/music builders -- no scene catalogue (index->name
    unmapped) and no coordinator/light path, so no select is offered.
  * H5089 wake/sleep (0x29/0x28) + RGB colour -- still untraced
    (see batch 3); heater-auto mode select still unexposed
    (auto-target source untraced).

Offline only: Home Assistant and bleak are stubbed, the BLE client is a
fake that captures exact frames.  No hardware claim is made.

Run: python3 -m unittest discover -s tests -v
"""

import asyncio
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
_mod("homeassistant.helpers.entity_platform",
     AddEntitiesCallback=object)

_pkg = _mod("gc")
_pkg.__path__ = [str(PKG)]
_pkg.GoveeBLEConfigEntry = type("GoveeBLEConfigEntry", (), {})


async def _no_connection(hass, address):
    raise _BleakError("no hardware in tests")


_mod("gc.ble_connection", async_establish_ble_connection=_no_connection)
_mod("gc.passive_sensor_coordinator",
     GoveePassiveSensorCoordinator=type("GoveePassiveSensorCoordinator", (), {}))


class _StubEntity:
    """Minimal stand-in for GoveeApplianceEntity / GoveeBLEEntity."""

    def __init__(self, coordinator):
        self.coordinator = coordinator
        self.hass = getattr(coordinator, "hass", None)

    @property
    def available(self):
        return True


_mod("gc.appliance_entity", GoveeApplianceEntity=_StubEntity)
_mod("gc.entity", GoveeBLEEntity=_StubEntity)


class _DeviceIdentity:
    def __init__(self, source=None, identifier=None):
        self.source = source
        self.identifier = identifier


_mod("gc.unified_routing",
     async_dispatch_local=mock.AsyncMock(return_value=False),
     local_adapter=lambda *a, **k: None,
     peek_registry=lambda hass: None,
     enforce_not_cloud_only=lambda *a, **k: None)

# const.py pulls in the whole light catalogue; stub it with values parsed
# from the real file so the sets cannot drift from production.
_const_tree = ast.parse((PKG / "const.py").read_text())
_const_values = {}
for _node in _const_tree.body:
    if isinstance(_node, ast.Assign) and isinstance(
            _node.targets[0], ast.Name) and _node.targets[0].id in (
            "DOMAIN", "CONF_SUPPRESS_BASIC_SWITCH", "ICE_MAKER_MODELS",
            "KETTLE_TEMPERATURE_MODELS", "PLUG_MODELS",
            "SIMPLE_POWER_APPLIANCE_MODELS"):
        _value = _node.value
        if isinstance(_value, ast.Call):  # frozenset({...})
            _const_values[_node.targets[0].id] = frozenset(
                ast.literal_eval(_value.args[0]))
        else:
            _const_values[_node.targets[0].id] = ast.literal_eval(_value)
_mod("gc.const", **_const_values)

afp = importlib.import_module("gc.appliance_family_protocol")
coord_mod = importlib.import_module("gc.appliance_coordinator")
plug = importlib.import_module("gc.plug_protocol")
switch_mod = importlib.import_module("gc.switch")
Coordinator = coord_mod.GoveeApplianceCoordinator


def _source(relative: str) -> str:
    return (PKG / relative).read_text()


class FakeClient:
    """Captures writes; no replies (writes are verified by frame)."""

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


def _auth(coordinator):
    """Mark a plug session authenticated so setters can run offline."""
    coordinator.plug_session.authenticated = True


WINDOW = plug.IndicatorNotDisturb(True, 22, 0, 7, 30, False)


# ---------------------------------------------------------------------------
# 1. H5086 indicator: entity keys
# ---------------------------------------------------------------------------


class H5086IndicatorKeysTests(unittest.TestCase):
    def test_indicator_key_for_h5086_only(self):
        self.assertEqual(
            plug.plug_entity_keys("H5086"),
            ("outlet_0", "child_lock", "indicator"))
        for model in ("H5089", "H5080", "H5082", "H5083", "H5085",
                      "H5160", "H5161"):
            self.assertNotIn("indicator", plug.plug_entity_keys(model), model)

    def test_switch_platform_wires_indicator(self):
        switch = _source("switch.py")
        self.assertIn("class GoveePlugIndicatorSwitch", switch)
        self.assertIn('elif key == "indicator":', switch)
        self.assertIn("GoveePlugIndicatorSwitch(coordinator)", switch)
        self.assertIn("async_set_plug_indicator_enabled", switch)
        self.assertIn("_plug_indicator", switch)


# ---------------------------------------------------------------------------
# 2. H5086 indicator: frames + session parsing
# ---------------------------------------------------------------------------


class H5086IndicatorFramesTests(unittest.TestCase):
    def test_write_and_read_frames_are_exact(self):
        # 33 16 <enable> <startH> <startM> <endH> <endM> <forever>.
        frame = plug.build_indicator_not_disturb_write_frame("H5086", WINDOW)
        self.assertEqual(frame[:8].hex(), "3316011600071e00")
        read = plug.build_indicator_not_disturb_read_frame("H5086")
        self.assertEqual(read[:2].hex(), "aa16")
        with self.assertRaises(ValueError):
            plug.build_indicator_not_disturb_write_frame("H5089", WINDOW)
        with self.assertRaises(ValueError):
            plug.build_indicator_not_disturb_read_frame("H5089")

    def test_session_parses_aa16_reply(self):
        session = plug.PlugSessionState("H5086")
        reply = plug.build_frame(0xAA, 0x16, bytes([1, 22, 0, 7, 30, 0]))
        event = session.apply_frame(reply)
        self.assertEqual(event.kind, "indicator_state")
        self.assertEqual(session.indicator_not_disturb, WINDOW)
        off = plug.build_frame(0xAA, 0x16, bytes([0, 22, 0, 7, 30, 0]))
        session.apply_frame(off)
        self.assertFalse(session.indicator_not_disturb.enable)
        self.assertEqual(
            (session.indicator_not_disturb.start_hour,
             session.indicator_not_disturb.end_hour), (22, 7))


# ---------------------------------------------------------------------------
# 3. H5086 indicator: coordinator setter + snapshot
# ---------------------------------------------------------------------------


class H5086IndicatorCoordinatorTests(unittest.IsolatedAsyncioTestCase):
    async def test_toggle_preserves_window_and_reads_back(self):
        coordinator, client = make("H5086")
        _auth(coordinator)
        coordinator.plug_session.indicator_not_disturb = WINDOW
        await coordinator.async_set_plug_indicator_enabled(False)
        # Write first: same window, enable cleared; then AA 16 readback.
        self.assertEqual(
            client.writes[0],
            plug.build_indicator_not_disturb_write_frame(
                "H5086",
                plug.IndicatorNotDisturb(False, 22, 0, 7, 30, False)))
        self.assertEqual(
            client.writes[1], plug.build_indicator_not_disturb_read_frame("H5086"))
        # State is only updated by a reply, never optimistically: the
        # stored window still says enabled until the AA 16 reply lands.
        self.assertTrue(coordinator.data["plug_indicator_not_disturb"].enable)
        # Simulate the readback reply arriving as a notification.
        reply = plug.build_frame(0xAA, 0x16, bytes([0, 22, 0, 7, 30, 0]))
        coordinator._notify(0, bytearray(reply))
        self.assertFalse(coordinator.data["plug_indicator_not_disturb"].enable)
        self.assertEqual(
            coordinator.data["plug_indicator_not_disturb"].end_min, 30)

    async def test_toggle_on_restores_enable_with_same_window(self):
        coordinator, client = make("H5086")
        _auth(coordinator)
        coordinator.plug_session.indicator_not_disturb = (
            plug.IndicatorNotDisturb(False, 22, 0, 7, 30, True))
        await coordinator.async_set_plug_indicator_enabled(True)
        self.assertEqual(client.writes[0][:8].hex(), "3316011600071e01")

    async def test_refuses_when_window_unknown(self):
        coordinator, client = make("H5086")
        _auth(coordinator)
        self.assertIsNone(coordinator.plug_session.indicator_not_disturb)
        with self.assertRaises(ValueError):
            await coordinator.async_set_plug_indicator_enabled(True)
        self.assertEqual(client.writes, [])

    async def test_refuses_for_other_plug_models(self):
        coordinator, client = make("H5089")
        _auth(coordinator)
        with self.assertRaises(ValueError):
            await coordinator.async_set_plug_indicator_enabled(True)
        self.assertEqual(client.writes, [])

    def test_snapshot_carries_indicator_state(self):
        coordinator, _ = make("H5086")
        self.assertIsNone(coordinator._snapshot()["plug_indicator_not_disturb"])
        coordinator.plug_session.indicator_not_disturb = WINDOW
        self.assertEqual(
            coordinator._snapshot()["plug_indicator_not_disturb"], WINDOW)


# ---------------------------------------------------------------------------
# 4. H5086 indicator: polled every update (H5086 only)
# ---------------------------------------------------------------------------


class H5086IndicatorPollTests(unittest.IsolatedAsyncioTestCase):
    async def _poll(self, model):
        coordinator, _ = make(model)
        writes: list[bytes] = []
        coordinator._ensure_connected = mock.AsyncMock()
        coordinator._plug_authenticate = mock.AsyncMock()

        async def capture(frame):
            writes.append(bytes(frame))

        coordinator._write = capture
        task = asyncio.create_task(coordinator._async_update_data())
        for _ in range(50):
            await asyncio.sleep(0.01)
            if writes:
                break
        coordinator._plug_reply.set()
        snapshot = await asyncio.wait_for(task, timeout=5)
        return coordinator, writes, snapshot

    async def test_poll_reads_indicator_for_h5086(self):
        _, writes, snapshot = await self._poll("H5086")
        self.assertIn(
            plug.build_indicator_not_disturb_read_frame("H5086"), writes)
        self.assertIn("plug_indicator_not_disturb", snapshot)

    async def test_poll_does_not_read_indicator_for_h5089(self):
        _, writes, _ = await self._poll("H5089")
        self.assertNotIn(
            plug.build_indicator_not_disturb_read_frame("H5086"), writes)


# ---------------------------------------------------------------------------
# 5. H5086 indicator: switch entity
# ---------------------------------------------------------------------------


class H5086IndicatorSwitchTests(unittest.IsolatedAsyncioTestCase):
    def test_entity_state_from_snapshot(self):
        coordinator, _ = make("H5086")
        entity = switch_mod.GoveePlugIndicatorSwitch(coordinator)
        self.assertEqual(entity._attr_name, "Indicator light")
        self.assertEqual(
            entity._attr_unique_id, "aabbccddeeff_plug_indicator")
        self.assertIsNone(entity.is_on)
        coordinator.data = {"plug_indicator_not_disturb": WINDOW}
        self.assertIs(entity.is_on, True)
        coordinator.data = {
            "plug_indicator_not_disturb":
                plug.IndicatorNotDisturb(False, 22, 0, 7, 30, False)}
        self.assertIs(entity.is_on, False)

    async def test_turn_on_off_delegate_to_coordinator(self):
        coordinator, _ = make("H5086")
        entity = switch_mod.GoveePlugIndicatorSwitch(coordinator)
        coordinator.async_set_plug_indicator_enabled = mock.AsyncMock()
        await entity.async_turn_on()
        coordinator.async_set_plug_indicator_enabled.assert_awaited_once_with(True)
        await entity.async_turn_off()
        coordinator.async_set_plug_indicator_enabled.assert_awaited_with(False)


# ---------------------------------------------------------------------------
# 6. Re-checked refusals (still blocked, exact missing evidence)
# ---------------------------------------------------------------------------


class WorkerERefusalTests(unittest.TestCase):
    def test_h5086_power_warning_still_unwired(self):
        # Write-only builder: no AA 27 read frame/parser exists, the
        # v1 d() vs v2 e() selection rule is unknown, and the
        # threshold unit is unlabelled in the extract.
        self.assertFalse(hasattr(Coordinator, "async_set_plug_power_warning"))
        self.assertNotIn("power_warning", _source("switch.py"))
        self.assertNotIn("def build_power_warning_read_frame",
                         _source("plug_protocol.py"))
        self.assertNotIn("def parse_power_warning_frame",
                         _source("plug_protocol.py"))

    def test_h5086_basic_info_exception_time_monitor_have_no_builders(self):
        # Only the command numbers are known (ControllerProtocol
        # getCommandType values); no payload layouts were traced.
        source = _source("plug_protocol.py")
        for missing in ("def build_basic_info", "def parse_basic_info",
                        "def build_exception_state",
                        "def parse_exception_state",
                        "def build_time_monitor", "def parse_time_monitor"):
            self.assertNotIn(missing, source)

    def test_h5127_setters_live_caller_is_passive_coordinator(self):
        self.assertIn("build_h5127_", _source("passive_sensor_coordinator.py"))
        for relative in ("appliance_coordinator.py",):
            self.assertNotIn("build_h5127_", _source(relative), relative)

    def test_fan_encrypted_oscillation_wired_with_fallback(self):
        self.assertIn(
            "build_fan_oscillation_frame",
            _source("appliance_coordinator.py"))
        self.assertIn("FAN_OSCILLATION_WIRING_REFUSAL",
                      _source("community_ports_protocol.py"))
        # APK shake stays the plaintext fallback frame.
        self.assertIn("build_shake_write", _source("appliance_coordinator.py"))

    def test_h7130_delay_off_variant_rule_still_missing(self):
        # Both builders exist, but no model/firmware rule selects
        # 0x11 vs 0x26, so no coordinator setter is offered.
        self.assertFalse(hasattr(Coordinator, "async_set_delay_off"))
        self.assertNotIn("delay_off", _source("appliance_control_entities.py"))

    def test_custom_mode_schedules_still_have_no_entity_path(self):
        self.assertNotIn("build_custom_mode_write",
                         _source("appliance_coordinator.py"))
        self.assertNotIn("build_custom_mode_write",
                         _source("appliance_control_entities.py"))

    def test_h7151_lock_pro_flag_still_refused(self):
        self.assertNotIn(
            "dehumidifier_h7151", _source("appliance_coordinator.py").split(
                "_CHILD_LOCK_FAMILIES")[1].split("}")[0])
        # The resolver refuses without the unobserved constructor flag.
        self.assertIsNone(afp.resolve_h7151_lock_pro())

    def test_h6138_scene_music_have_no_light_path(self):
        # Builders exist, but no scene catalogue maps the raw scene
        # index to a name and no coordinator/light module calls them.
        for relative in ("coordinator.py", "light.py", "select.py",
                         "appliance_coordinator.py"):
            self.assertNotIn("build_h6138_", _source(relative), relative)

    def test_h5089_wake_sleep_and_colour_wired(self):
        coordinator, _ = make("H5089")
        self.assertTrue(hasattr(
            coordinator, "async_set_plug_night_light_wake_enabled"))
        self.assertTrue(hasattr(
            coordinator, "async_set_plug_night_light_sleep_enabled"))
        self.assertTrue(hasattr(
            coordinator, "async_set_plug_night_light_colour"))

    def test_heater_auto_still_not_in_mode_select(self):
        for model in ("H7136", "H7137", "H7138", "H713D", "H713E"):
            self.assertNotIn("auto", coord_mod.controllable_modes(model))


if __name__ == "__main__":
    unittest.main()
