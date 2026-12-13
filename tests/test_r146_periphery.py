"""R1/R2-switch/R4/R6 periphery regression tests (v0.5.0 review).

Offline, fake transports/coordinators only; no hardware claim.
Real production modules under test: community_ports_protocol,
routing, unified_routing (registry), switch, number, select.
coordinator.py and __init__.py pull the full HA/catalogue surface,
so their changed functions are AST-extracted and executed against
fakes (same style as test_audit_fixes) -- the code under test is
the production source text, not a copy.

Run: python3 -m unittest tests.test_r146_periphery -v
"""

from __future__ import annotations

import ast
import asyncio
import enum
import importlib
import pathlib
import sys
import types
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gcr146"
MAC = "11:22:33:44:55:66"


def run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def _mod(name, **attrs):
    module = sys.modules.get(name)
    if module is None:
        module = types.ModuleType(name)
        sys.modules[name] = module
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


class _BleakError(Exception):
    pass


_mod("bleak", BleakClient=type("BleakClient", (), {}), BleakError=_BleakError)
_mod("bleak.exc", BleakError=_BleakError)
for _name in ("homeassistant", "homeassistant.components", "homeassistant.helpers"):
    _mod(_name).__path__ = []
_mod("homeassistant.core", CALLBACK_TYPE=object, callback=lambda fn: fn,
     HomeAssistant=object)


class _CoordinatorEntity:
    def __init__(self, coordinator=None):
        self.coordinator = coordinator
        self.hass = getattr(coordinator, "hass", None)
        self.state_writes = 0

    def __class_getitem__(cls, item):
        return cls

    @property
    def available(self):
        return True

    async def async_added_to_hass(self):
        pass

    async def async_will_remove_from_hass(self):
        pass

    def async_write_ha_state(self):
        self.state_writes += 1


_mod("homeassistant.helpers.update_coordinator",
     CoordinatorEntity=_CoordinatorEntity,
     DataUpdateCoordinator=type("DataUpdateCoordinator", (), {}),
     UpdateFailed=type("UpdateFailed", (Exception,), {}))
_mod("homeassistant.helpers.entity_platform", AddEntitiesCallback=object)
_mod("homeassistant.components.switch", SwitchEntity=type("SwitchEntity", (), {}))
_mod("homeassistant.components.number", NumberEntity=type("NumberEntity", (), {}))
class _SelectEntity:
    @property
    def options(self):
        return list(getattr(self, "_attr_options", []))


_mod("homeassistant.components.select", SelectEntity=_SelectEntity)
_mod("homeassistant.const", EntityCategory=enum.StrEnum(
    "EntityCategory", {"CONFIG": "config", "DIAGNOSTIC": "diagnostic"}))


class _HomeAssistantError(Exception):
    def __init__(self, *args, translation_domain=None, translation_key=None):
        super().__init__(*args)
        self.translation_key = translation_key


_mod("homeassistant.exceptions", HomeAssistantError=_HomeAssistantError,
     ServiceValidationError=type("ServiceValidationError", (_HomeAssistantError,), {}))

_pkg = _mod(PKG_NAME)
_pkg.__path__ = [str(PKG)]
_pkg.GoveeBLEConfigEntry = object

# const.py pulls the whole catalogue; stub with values parsed from
# the real file so they cannot drift from production.
_const_values = {}
for _node in ast.parse((PKG / "const.py").read_text()).body:
    if isinstance(_node, ast.Assign) and isinstance(_node.targets[0], ast.Name):
        _name = _node.targets[0].id
        if _name in ("DOMAIN", "CONF_SUPPRESS_BASIC_SWITCH", "ICE_MAKER_MODELS",
                     "PLUG_MODELS"):
            _value = _node.value
            _const_values[_name] = (
                frozenset(ast.literal_eval(_value.args[0]))
                if isinstance(_value, ast.Call) else ast.literal_eval(_value))
_mod(f"{PKG_NAME}.const", **_const_values)


class _BLEEntity(_CoordinatorEntity):
    _attr_has_entity_name = True

    @property
    def available(self):
        return bool(getattr(self.coordinator, "available", True)) and super().available


class _ApplianceEntity(_CoordinatorEntity):
    _attr_has_entity_name = True


_mod(f"{PKG_NAME}.entity", GoveeBLEEntity=_BLEEntity)
_mod(f"{PKG_NAME}.appliance_entity", GoveeApplianceEntity=_ApplianceEntity)
_mod(f"{PKG_NAME}.appliance_coordinator",
     GoveeApplianceCoordinator=type("GoveeApplianceCoordinator", (), {}))
_mod(f"{PKG_NAME}.passive_sensor_coordinator",
     GoveePassiveSensorCoordinator=type("GoveePassiveSensorCoordinator", (), {}))


class _Setting:
    class State:
        minimum_level = 0
        maximum_level = 100


_mod(f"{PKG_NAME}.low_blue_light", Setting=_Setting)


class _CapabilityState(enum.StrEnum):
    SUPPORTED = "supported"
    UNSUPPORTED = "unsupported"


_mod(f"{PKG_NAME}.effect_contracts", CapabilityState=_CapabilityState)
_mod(f"{PKG_NAME}.effect_setup", get_effect_backend=lambda hass: None)
_mod(f"{PKG_NAME}.video_applicability",
     h6199_camera_controls_state=lambda model, coord: _CapabilityState.SUPPORTED)


def _extract(filename, names, namespace=None):
    """Exec named top-level/class functions from production source."""
    tree = ast.parse((PKG / filename).read_text())
    found = {}

    def visit(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                    and child.name in names:
                found[child.name] = child
            visit(child)

    visit(tree)
    missing = set(names) - set(found)
    assert not missing, (filename, missing)
    ns = {"__package__": PKG_NAME, "Any": object}
    ns.update(namespace or {})
    module = ast.Module(body=[found[n] for n in names], type_ignores=[])
    exec(compile(module, str(PKG / filename), "exec"), ns)
    return ns


# Real coordinator enforcement helper, behind a stub coordinator
# module (the full module needs the whole HA/catalogue surface).
_coord_ns = _extract("coordinator.py", ["enforce_local_command_allowed"])
_mod(f"{PKG_NAME}.coordinator",
     GoveeBLECoordinator=type("GoveeBLECoordinator", (), {}),
     enforce_local_command_allowed=_coord_ns["enforce_local_command_allowed"])

ports = importlib.import_module(f"{PKG_NAME}.community_ports_protocol")
routing = importlib.import_module(f"{PKG_NAME}.routing")
unified = importlib.import_module(f"{PKG_NAME}.unified_routing")
switch_mod = importlib.import_module(f"{PKG_NAME}.switch")
number_mod = importlib.import_module(f"{PKG_NAME}.number")
select_mod = importlib.import_module(f"{PKG_NAME}.select")


class FakeHass:
    def __init__(self):
        self.data = {}


def cloud_only_hass():
    hass = FakeHass()
    registry = unified.get_registry(hass)
    registry.register_local(
        "entry-1",
        routing.DeviceIdentity(source="bluetooth", identifier=MAC),
        routing.Route.BLUETOOTH,
        preference="cloud_only",
    )
    return hass


class FakeCoordinator:
    """Recording coordinator double for entity-level tests."""

    def __init__(self, hass=None, model="H60B0"):
        self.hass = hass
        self.address = MAC
        self.model = model
        self.device_info = {}
        self.available = True
        self.last_update_success = True
        self.is_on = False
        self.data = {}
        self.calls = []
        self.profile = SimpleNamespace(
            supports_h60b0_native_frames=True,
            supports_low_blue_light=True,
            supports_power_on_behaviour=True,
            boolean_controls={"gradual"},
            configured_string_counts=(1, 2),
        )
        self.low_blue_light = SimpleNamespace(enabled=True, level=50)
        self.boolean_control_state = {"gradual": False}
        self.configured_strings = 1
        self.power_on_behaviour = "previous"
        self.strip_direction = 0
        self.camera_position = 0
        self.gradient = 0
        self.h60b0_ripple_speed = None
        self.h60b0_top_light_on = None
        self.h60b0_side_light_on = None
        self.h60b0_bottom_light_on = None

    def _record(self, name):
        async def _call(*args, **kwargs):
            self.calls.append((name, args, kwargs))
        return _call

    def __getattr__(self, name):
        if name.startswith("async_set_"):
            return self._record(name)
        raise AttributeError(name)


def entry_for(coordinator):
    return SimpleNamespace(runtime_data=coordinator, entry_id="entry-1",
                           data={}, options={})


class R1H60B0SemanticsTests(unittest.TestCase):
    """APK 7.6.21: sub_switch=0x30, TOP=1/SIDE=2/BOTTOM=3; music=0x13."""

    def test_side_frame_is_side_light_power_not_music(self):
        # 33 30 02 01, xor checksum 33^30^02^01 = 00.
        self.assertEqual(ports.build_h60b0_side_light_frame(True).hex(),
                         "33300201" + "00" * 15 + "00")
        self.assertEqual(ports.build_h60b0_side_light_frame(False)[:4],
                         bytes((0x33, 0x30, 0x02, 0x00)))
        self.assertFalse(hasattr(ports, "build_h60b0_music_frame"))

    def test_top_bottom_exact_zone_values(self):
        self.assertEqual(ports.H60B0_SUB_SWITCH_TOP, 1)
        self.assertEqual(ports.H60B0_SUB_SWITCH_SIDE, 2)
        self.assertEqual(ports.H60B0_SUB_SWITCH_BOTTOM, 3)
        self.assertEqual(ports.build_h60b0_sub_switch_frame(1, True)[:4],
                         bytes((0x33, 0x30, 1, 1)))
        self.assertEqual(ports.build_h60b0_sub_switch_frame(3, False)[:4],
                         bytes((0x33, 0x30, 3, 0)))
        for bad in (0, 4, 0x13):
            with self.assertRaises(ValueError):
                ports.build_h60b0_sub_switch_frame(bad, True)

    def test_native_frame_gate_accepts_zones_rejects_music_byte(self):
        for zone in (1, 2, 3):
            self.assertTrue(ports.is_h60b0_native_frame(
                ports.build_h60b0_sub_switch_frame(zone, True)))
        # A hypothetical 33 13 .. music frame is not an evidenced shape.
        frame = bytearray(20)
        frame[:3] = bytes((0x33, 0x13, 0x01))
        frame[19] = 0x33 ^ 0x13 ^ 0x01
        self.assertFalse(ports.is_h60b0_native_frame(bytes(frame)))

    def test_entity_names_and_stable_side_unique_id(self):
        coord = FakeCoordinator()
        side = switch_mod.GoveeH60B0SubLightSwitch(entry_for(coord), "side")
        top = switch_mod.GoveeH60B0SubLightSwitch(entry_for(coord), "top")
        bottom = switch_mod.GoveeH60B0SubLightSwitch(entry_for(coord), "bottom")
        self.assertEqual(side._attr_name, "Side light")
        self.assertEqual(top._attr_name, "Top light")
        self.assertEqual(bottom._attr_name, "Bottom light")
        # Legacy unique_id kept so the entity registry entry survives.
        self.assertTrue(side._attr_unique_id.endswith("_h60b0_music_mode"))
        self.assertTrue(top._attr_unique_id.endswith("_h60b0_top_light"))
        self.assertTrue(bottom._attr_unique_id.endswith("_h60b0_bottom_light"))
        self.assertFalse(hasattr(switch_mod, "GoveeH60B0MusicSwitch"))

    def test_legacy_state_key_read_as_fallback_only(self):
        coord = FakeCoordinator()
        coord.h60b0_music_on = True
        side = switch_mod.GoveeH60B0SubLightSwitch(entry_for(coord), "side")
        self.assertIs(side.is_on, True)
        coord.h60b0_side_light_on = False
        self.assertIs(side.is_on, False)

    def test_coordinator_setter_sends_frame_and_migrates_state(self):
        ns = _extract("coordinator.py", [
            "_enforce_not_cloud_only", "async_set_h60b0_sub_light",
            "async_set_h60b0_side_light"],
            {"enforce_local_command_allowed":
             _coord_ns["enforce_local_command_allowed"]})
        sent = []

        class Coord:
            hass = FakeHass()
            address = MAC
            model = "H60B0"
            profile = SimpleNamespace(supports_h60b0_native_frames=True)
            data = {}
            h60b0_music_on = True
            h60b0_side_light_on = None
            h60b0_top_light_on = None
            _enforce_not_cloud_only = ns["_enforce_not_cloud_only"]
            async_set_h60b0_sub_light = ns["async_set_h60b0_sub_light"]
            async_set_h60b0_side_light = ns["async_set_h60b0_side_light"]

            async def send_command(self, frame):
                sent.append(frame)

            def async_set_updated_data(self, data):
                self.data = data

        coord = Coord()
        run(coord.async_set_h60b0_side_light(True))
        self.assertEqual(sent, [ports.build_h60b0_side_light_frame(True)])
        self.assertIs(coord.h60b0_side_light_on, True)
        self.assertIsNone(coord.h60b0_music_on)
        run(coord.async_set_h60b0_sub_light(1, False))
        self.assertEqual(sent[-1][:4], bytes((0x33, 0x30, 1, 0)))
        self.assertIs(coord.h60b0_top_light_on, False)


class R2ProjectedSwitchTests(unittest.TestCase):
    def setUp(self):
        self._saved = {name: getattr(unified, name, None)
                       for name in ("projected_state", "subscribe_state")}
        self.projected = {"power": True}
        unified.projected_state = lambda hass, identity: self.projected
        self.subscribers = []

        def subscribe(hass, identity, callback):
            self.subscribers.append(callback)
            return lambda: self.subscribers.remove(callback)

        unified.subscribe_state = subscribe

    def tearDown(self):
        for name, value in self._saved.items():
            if value is None:
                if hasattr(unified, name):
                    delattr(unified, name)
            else:
                setattr(unified, name, value)

    def test_appliance_is_on_reads_projection_then_fallback(self):
        coord = FakeCoordinator(FakeHass(), model="H7172")
        coord.is_on = False
        entity = switch_mod.GoveeIceMakerSwitch(coord)
        self.assertIs(entity.is_on, True)  # cloud projection wins
        self.projected = None
        self.assertIs(entity.is_on, False)  # local fallback
        self.projected = {}
        self.assertIs(entity.is_on, False)  # power unknown -> fallback

    def test_plug_outlet0_projection_outlet1_local_total_off(self):
        # S2 per-outlet identity: whole-device projected power must
        # not invent an individual outlet's state (outlet 0
        # included); per-outlet local state decides each outlet,
        # and aggregate off derives only the total.
        coord = FakeCoordinator(FakeHass(), model="H5089")
        coord.data = {"plug_switch_states": (False, True)}
        coord.is_on = False
        outlet0 = switch_mod.GoveePlugSwitch(coord, 0)
        outlet1 = switch_mod.GoveePlugSwitch(coord, 1)
        total = switch_mod.GoveePlugTotalSwitch(coord)
        self.assertIs(outlet0.is_on, False)  # local per-outlet state
        self.assertIs(outlet1.is_on, True)  # local per-outlet state
        self.projected = {"power": False}
        self.assertIs(outlet0.is_on, False)
        self.assertIs(total.is_on, False)
        self.projected = {"power": True}
        self.assertIs(total.is_on, False)  # outlet0 locally off decides

    def test_subscribe_on_add_unsubscribe_on_remove(self):
        coord = FakeCoordinator(FakeHass(), model="H7172")
        entity = switch_mod.GoveeIceMakerSwitch(coord)
        run(entity.async_added_to_hass())
        self.assertEqual(len(self.subscribers), 1)
        self.subscribers[0]()
        self.assertEqual(entity.state_writes, 1)
        run(entity.async_will_remove_from_hass())
        self.assertEqual(self.subscribers, [])


class R4CloudOnlySecondaryTests(unittest.TestCase):
    """Zero local writes for every touched secondary command."""

    def assert_refused(self, coro_factory, coord):
        with self.assertRaises(Exception):
            run(coro_factory())
        self.assertEqual(coord.calls, [])

    def test_number_controls_refused(self):
        hass = cloud_only_hass()
        coord = FakeCoordinator(hass)
        low_blue = number_mod.GoveeBLELowBlueLightLevel(entry_for(coord))
        low_blue.hass = hass
        self.assert_refused(lambda: low_blue.async_set_native_value(10), coord)
        ripple = number_mod.GoveeH60B0RippleFlowSpeed(entry_for(coord))
        ripple.hass = hass
        self.assert_refused(lambda: ripple.async_set_native_value(5), coord)

    def test_select_controls_refused(self):
        hass = cloud_only_hass()
        coord = FakeCoordinator(hass, model="H6199")
        for control in ("strip_direction", "camera_position", "gradient"):
            entity = select_mod.GoveeBLEControlSelect(entry_for(coord), control)
            entity.hass = hass
            self.assert_refused(
                lambda e=entity: e.async_select_option(e.options[1]), coord)
        strings = select_mod.GoveeBLEConfiguredStringsSelect(entry_for(coord))
        strings.hass = hass
        self.assert_refused(lambda: strings.async_select_option("2"), coord)
        power_on = select_mod.GoveeBLEPowerOnBehaviourSelect(entry_for(coord))
        power_on.hass = hass
        self.assert_refused(lambda: power_on.async_select_option("on"), coord)

    def test_switch_secondary_and_power_refused(self):
        hass = cloud_only_hass()
        coord = FakeCoordinator(hass)
        control = switch_mod.GoveeBLEControlSwitch(entry_for(coord), "gradual")
        control.hass = hass
        self.assert_refused(lambda: control.async_turn_on(), coord)
        side = switch_mod.GoveeH60B0SubLightSwitch(entry_for(coord), "side")
        side.hass = hass
        self.assert_refused(lambda: side.async_turn_on(), coord)

        appliance = FakeCoordinator(hass, model="H7172")
        heater = switch_mod.GoveeIceMakerSwitch(appliance)
        heater.hass = hass
        self.assert_refused(lambda: heater.async_turn_on(), appliance)

        plug_coord = FakeCoordinator(hass, model="H5089")
        plug = switch_mod.GoveePlugSwitch(plug_coord, 0)
        plug.hass = hass
        self.assert_refused(lambda: plug.async_turn_on(), plug_coord)
        total = switch_mod.GoveePlugTotalSwitch(plug_coord)
        total.hass = hass
        self.assert_refused(lambda: total.async_turn_on(), plug_coord)

    def test_coordinator_setters_refused_before_any_write(self):
        names = ["_enforce_not_cloud_only", "async_set_h6199_control",
                 "async_set_configured_strings", "async_set_boolean_control",
                 "async_set_low_blue_light", "async_set_power_on_behaviour",
                 "async_set_h60b0_ripple_flow", "async_set_h60b0_sub_light"]
        ns = _extract("coordinator.py", names,
                      {"enforce_local_command_allowed":
                       _coord_ns["enforce_local_command_allowed"]})
        downstream = []

        class Coord:
            hass = cloud_only_hass()
            address = MAC
            model = "H60B0"
            profile = SimpleNamespace(supports_h60b0_native_frames=True)
            data = {}
            for _n in names:
                locals()[_n] = ns[_n]

            async def send_command(self, frame):
                downstream.append(frame)

            async def _async_set_verified_setting(self, *args):
                downstream.append(args)

            def async_set_updated_data(self, data):
                pass

        coord = Coord()
        attempts = [
            lambda: coord.async_set_h6199_control("gradient", 1),
            lambda: coord.async_set_configured_strings(2),
            lambda: coord.async_set_boolean_control("gradual", True),
            lambda: coord.async_set_low_blue_light(level=10),
            lambda: coord.async_set_power_on_behaviour("on"),
            lambda: coord.async_set_h60b0_ripple_flow(5),
            lambda: coord.async_set_h60b0_sub_light(2, True),
        ]
        for attempt in attempts:
            with self.assertRaises(routing.RouteCommandError) as ctx:
                run(attempt())
            self.assertIs(ctx.exception.outcome,
                          routing.CommandOutcome.DEFINITELY_NOT_SENT)
        self.assertEqual(downstream, [])

    def test_not_cloud_only_still_sends(self):
        hass = FakeHass()  # no registry/preference at all
        coord = FakeCoordinator(hass)
        ripple = number_mod.GoveeH60B0RippleFlowSpeed(entry_for(coord))
        ripple.hass = hass
        run(ripple.async_set_native_value(5))
        self.assertEqual([c[0] for c in coord.calls],
                         ["async_set_h60b0_ripple_flow"])
        power_on = select_mod.GoveeBLEPowerOnBehaviourSelect(entry_for(coord))
        power_on.hass = hass
        run(power_on.async_select_option("on"))
        self.assertEqual(coord.calls[-1][0], "async_set_power_on_behaviour")


class _FakeApplianceCoordinator:
    pass


class _FakePassiveCoordinator:
    pass


class _FakeGatewayCoordinator:
    pass


class _FakeH5199Coordinator:
    pass


class R6FailedUnloadTests(unittest.TestCase):
    """Failed unload preserves routing registration, every branch."""

    def _unload_fn(self, unregistered, panel_updates):
        async def _panel(hass, **kwargs):
            panel_updates.append(True)

        ns = _extract("__init__.py", ["async_unload_entry"], {
            "CONF_TRANSPORT": "transport", "TRANSPORT_CLOUD": "cloud",
            "CONF_LAN_IP": "lan_ip",
            "CLOUD_PLATFORMS": ["cloud"], "LAN_PLATFORMS": ["lan"],
            "APPLIANCE_PLATFORMS": ["appliance"],
            "PASSIVE_SENSOR_PLATFORMS": ["passive"],
            "GATEWAY_PLATFORMS": ["gateway"],
            "H5199_PLATFORMS": ["h5199"],
            "BLE_PLATFORMS": ["ble"],
            "GoveeApplianceCoordinator": _FakeApplianceCoordinator,
            "GoveePassiveSensorCoordinator": _FakePassiveCoordinator,
            "GoveeGatewayCoordinator": _FakeGatewayCoordinator,
            "H5199Coordinator": _FakeH5199Coordinator,
            "get_effect_backend": lambda hass: None,
            "_async_update_editor_panel": _panel,
            "_routing_unregister": lambda hass, entry: unregistered.append(
                entry.entry_id),
            "HomeAssistant": object, "GoveeBLEConfigEntry": object,
        })
        return ns["async_unload_entry"]

    def _run_branch(self, data, runtime_data, unload_ok):
        unregistered, panel, shutdowns = [], [], []

        class Runtime:
            async def async_shutdown(self):
                shutdowns.append("shutdown")

            def cleanup(self):
                shutdowns.append("cleanup")

        if runtime_data is None:
            runtime_data = Runtime()
        else:
            runtime_data.async_shutdown = Runtime().async_shutdown
            runtime_data.cleanup = Runtime().cleanup
        entry = SimpleNamespace(entry_id="e1", data=data,
                                runtime_data=runtime_data)

        class ConfigEntries:
            async def async_unload_platforms(self, entry, platforms):
                return unload_ok

        hass = SimpleNamespace(config_entries=ConfigEntries(), data={})
        result = run(self._unload_fn(unregistered, panel)(hass, entry))
        return result, unregistered, shutdowns

    def test_failed_unload_preserves_registration_all_branches(self):
        branches = [
            ({"transport": "cloud"}, None),
            ({"lan_ip": "192.0.2.1"}, None),
            ({}, _FakeApplianceCoordinator()),
            ({}, _FakePassiveCoordinator()),
            ({}, _FakeH5199Coordinator()),
            ({}, SimpleNamespace()),  # ordinary BLE
        ]
        for data, runtime in branches:
            result, unregistered, shutdowns = self._run_branch(
                data, runtime, unload_ok=False)
            self.assertIs(result, False, data)
            self.assertEqual(unregistered, [], data)
            self.assertEqual(shutdowns, [], data)

    def test_successful_unload_unregisters_all_branches(self):
        branches = [
            ({"transport": "cloud"}, None),
            ({"lan_ip": "192.0.2.1"}, None),
            ({}, _FakeApplianceCoordinator()),
            ({}, _FakePassiveCoordinator()),
            ({}, _FakeH5199Coordinator()),
            ({}, SimpleNamespace()),
        ]
        for data, runtime in branches:
            result, unregistered, _ = self._run_branch(
                data, runtime, unload_ok=True)
            self.assertIs(result, True, data)
            self.assertEqual(unregistered, ["e1"], data)


if __name__ == "__main__":
    unittest.main()
