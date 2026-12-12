"""Adapter-contract audit regression tests.

Every production adapter's capability predicate must be exact:
the route selector aggregates same-route candidates, caller and
registered switch/appliance adapters claim only the command their
executor really sends, the cloud adapter validates operation/kind
and every value against the reported capability, nothing claims
support by default, and light reports carry generation/stream/
receipt/token evidence so fresh unchanged reports reconcile
immediately while cache re-emissions and pre-command replies do
not.  Rejected commands assert zero writes at every transport.

Real production adapters/predicates via the S1 harness; LAN/BLE
coordinator report-stamp methods are AST-extracted production
code (their modules need HA/hardware libraries offline).
No hardware claim.

Run: python3 -m unittest tests.test_adapter_audit -v
"""

from __future__ import annotations

import ast
import asyncio
import pathlib
import time
import unittest
from types import SimpleNamespace

try:
    from tests import test_s1_adapter_contract as s1
except ImportError:  # discover -s tests
    import test_s1_adapter_contract as s1  # type: ignore[no-redef]

R = s1.R
Route = R.Route
Outcome = R.CommandOutcome
Pref = R.ConnectionPreference
run = s1.run
command = s1._command
PKG = s1.PKG


def extract_methods(filename: str, class_name: str, names: tuple[str, ...], namespace: dict):
    """Exec real production methods from a class, isolated by AST."""
    tree = ast.parse((PKG / filename).read_text())
    cls = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == class_name
    )
    fns = [
        node for node in cls.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    assert {fn.name for fn in fns} == set(names), (filename, names)
    module = ast.Module(
        body=[
            ast.ImportFrom(
                module="__future__",
                names=[ast.alias(name="annotations")],
                level=0,
            ),
            *fns,
        ],
        type_ignores=[],
    )
    ast.fix_missing_locations(module)
    exec(compile(module, f"{filename}:{class_name}", "exec"), namespace)
    return namespace


class SelectorAggregationTests(unittest.TestCase):
    def decide(self, candidates, *, now=10.0, selector=None):
        selector = selector or R.RouteSelector()
        return selector.decide(
            Pref.LOCAL_ONLY,
            R.Operation("h60b0_side_light"),
            candidates,
            now=now,
        )

    def test_supporting_candidate_not_hidden_by_order(self):
        supporting = R.RouteCandidate(Route.BLUETOOTH, True, True)
        not_supporting = R.RouteCandidate(Route.BLUETOOTH, True, False)
        lan_no = R.RouteCandidate(Route.LAN, True, False)
        for candidates in (
            [supporting, not_supporting, lan_no],
            [not_supporting, supporting, lan_no],
            [lan_no, not_supporting, supporting],
        ):
            with self.subTest(order=[c.supports_operation for c in candidates]):
                self.assertIs(self.decide(candidates).route, Route.BLUETOOTH)

    def test_available_is_any_among_supporting_only(self):
        # Available but non-supporting + supporting but unavailable
        # is not an eligible route.
        decision = self.decide([
            R.RouteCandidate(Route.BLUETOOTH, available=True, supports_operation=False),
            R.RouteCandidate(Route.BLUETOOTH, available=False, supports_operation=True),
        ])
        self.assertIs(decision.route, Route.NONE)
        decision = self.decide([
            R.RouteCandidate(Route.BLUETOOTH, available=False, supports_operation=True),
            R.RouteCandidate(Route.BLUETOOTH, available=True, supports_operation=True),
        ])
        self.assertIs(decision.route, Route.BLUETOOTH)

    def test_backoff_is_min_among_available_supporting(self):
        decision = self.decide([
            R.RouteCandidate(Route.BLUETOOTH, True, True, backoff_until=100.0),
            R.RouteCandidate(Route.BLUETOOTH, True, True, backoff_until=0.0),
            # An unavailable candidate's early backoff must not
            # make the route eligible.
            R.RouteCandidate(Route.LAN, False, True, backoff_until=0.0),
            R.RouteCandidate(Route.LAN, True, True, backoff_until=100.0),
        ], now=10.0)
        self.assertIs(decision.route, Route.BLUETOOTH)
        decision = self.decide([
            R.RouteCandidate(Route.BLUETOOTH, True, True, backoff_until=100.0),
            R.RouteCandidate(Route.BLUETOOTH, True, True, backoff_until=50.0),
        ], now=10.0)
        self.assertIs(decision.route, Route.NONE)
        self.assertIn("backoff", decision.reason)

    def test_selector_backoff_overrides_candidate_snapshot(self):
        selector = R.RouteSelector()
        selector.record_failure(Route.BLUETOOTH, now=10.0)
        candidates = [R.RouteCandidate(Route.BLUETOOTH, True, True, backoff_until=0.0)]
        self.assertIs(
            self.decide(candidates, now=11.0, selector=selector).route,
            Route.NONE,
        )
        self.assertIs(
            self.decide(candidates, now=100.0, selector=selector).route,
            Route.BLUETOOTH,
        )


class RootDefaultTests(s1.S1Fixture):
    def test_nothing_claims_support_by_default(self):
        writes = []

        async def execute(cmd):
            writes.append(cmd)

        for adapter in (
            R.TransportAdapter(route=Route.LAN, execute=execute),
            s1.unified.local_adapter(Route.LAN, execute),
        ):
            self.assertFalse(
                adapter.supports_command(command("light_turn_on", power=True))
            )
            router = self.router()
            with self.assertRaises(R.RouteCommandError) as ctx:
                run(router.async_execute(
                    command("light_turn_on", power=True), [adapter]
                ))
            self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(writes, [])


class SwitchCallerAdapterTests(s1.S1Fixture):
    def capture(self, entity, coro_fn):
        captured = {}
        original = s1.switch_mod.async_dispatch_local

        async def _capture(hass, identity, cmd, adapter):
            captured.update(command=cmd, adapter=adapter)
            return True

        s1.switch_mod.async_dispatch_local = _capture
        try:
            run(coro_fn())
        finally:
            s1.switch_mod.async_dispatch_local = original
        return captured["command"], captured["adapter"]

    def test_sub_light_caller_exact(self):
        adapter = self.capture_sub_light_adapter()
        self.assertIsNotNone(adapter.source_id)
        self.assertTrue(adapter.supports_command(s1.SIDE_OFF()))
        variants = [
            command("h60b0_side_light", instance="h60b0_side_light", value=1),
            command("h60b0_top_light", instance="h60b0_top_light", value=0),
            command("h60b0_side_light", R.CommandKind.TOGGLE,
                    instance="h60b0_side_light", value=0),
            command("h60b0_side_light", instance="h60b0_side_light",
                    value=0, power=True),
            command("h60b0_side_light", instance="h60b0_side_light",
                    value=0, brightness_pct=50),
            command("h60b0_side_light", instance="h60b0_side_light",
                    value=0, confirmed_state={"powerSwitch": 1}),
            command("h60b0_side_light", instance="h60b0_side_light", value=2),
            command("h60b0_side_light", instance="h60b0_side_light", value=False),
            command("unknown", instance="unknown", value=0),
        ]
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertFalse(adapter.supports_command(variant))
                with self.assertRaises(R.RouteCommandError) as ctx:
                    run(adapter.execute(variant))
                self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assert_no_writes()
        run(adapter.execute(s1.SIDE_OFF()))
        self.assertEqual(self.ble_coord.calls, [("BLE:sub_light", 2, False)])

    def test_boolean_control_and_ice_maker_callers_exact(self):
        # Boolean control switch (gradual).
        self.ble_coord.profile.boolean_controls = {"gradual"}
        calls = []

        async def set_boolean(control, enabled):
            calls.append((control, enabled))

        self.ble_coord.async_set_boolean_control = set_boolean
        entry = SimpleNamespace(runtime_data=self.ble_coord)
        entity = s1.switch_mod.GoveeBLEControlSwitch(entry, "gradual")
        entity.hass = self.hass
        captured, adapter = self.capture(entity, entity.async_turn_on)
        self.assertTrue(adapter.supports_command(captured))
        self.assertIsNotNone(adapter.source_id)
        for variant in (
            command("switch_gradual", instance="gradual", value=0),
            command("switch_limit", instance="limit", value=1),
            command("switch_gradual", instance="gradual", value=1,
                    confirmed_state={"gradual": 0}),
        ):
            self.assertFalse(adapter.supports_command(variant))
            with self.assertRaises(R.RouteCommandError):
                run(adapter.execute(variant))
        self.assertEqual(calls, [])

        # Ice maker power: kind is part of the contract.
        coord = SimpleNamespace(
            address=s1.BLE_MAC, model="H7172", device_info={},
            available=True, hass=self.hass, is_on=False,
        )

        async def set_power(enabled):
            calls.append(("power", enabled))

        coord.async_set_power = set_power
        ice = s1.switch_mod.GoveeIceMakerSwitch(coord)
        ice.hass = self.hass
        captured, adapter = self.capture(ice, ice.async_turn_on)
        self.assertTrue(adapter.supports_command(captured))
        for variant in (
            command("appliance_power_on", R.CommandKind.ABSOLUTE, power=True),
            command("appliance_power_off", power=False),
            command("appliance_power_on", R.CommandKind.APPLIANCE_START,
                    power=True, instance="mode", value="auto"),
        ):
            self.assertFalse(adapter.supports_command(variant))
            with self.assertRaises(R.RouteCommandError) as ctx:
                run(adapter.execute(variant))
            self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(calls, [])

    def test_plug_outlet_caller_exact(self):
        coord = SimpleNamespace(
            address=s1.BLE_MAC, model="H5082", device_info={},
            available=True, hass=self.hass, is_on=False, data={},
        )
        calls = []

        async def set_power(enabled, outlet=0):
            calls.append((enabled, outlet))

        coord.async_set_power = set_power
        plug = s1.switch_mod.GoveePlugSwitch(coord, 1)
        plug.hass = self.hass
        captured, adapter = self.capture(plug, plug.async_turn_off)
        self.assertTrue(adapter.supports_command(captured))
        for variant in (
            command("plug_power", instance="outlet_0", value=0),
            command("plug_power", power=False, value=0),
            command("plug_power", instance="outlet_1", value=1),
            command("plug_total_power", instance="plug_total", value=0),
        ):
            self.assertFalse(adapter.supports_command(variant))
            with self.assertRaises(R.RouteCommandError):
                run(adapter.execute(variant))
        self.assertEqual(calls, [])


class BleLightCallerAdapterTests(s1.S1Fixture):
    def test_caller_claims_only_captured_kwargs_command(self):
        captured = {}
        original = s1.light_mod.async_dispatch_local

        async def _capture(hass, identity, cmd, adapter):
            captured.update(command=cmd, adapter=adapter)
            return True

        s1.light_mod.async_dispatch_local = _capture
        try:
            run(self.ble_light.async_turn_on(brightness=128))
        finally:
            s1.light_mod.async_dispatch_local = original
        adapter = captured["adapter"]
        self.assertTrue(adapter.supports_command(captured["command"]))
        # Another valid whole-light command is not what the
        # captured-kwargs closure would send.
        other = command("light_turn_on", power=True, brightness_pct=90)
        self.assertTrue(self.ble_light._ble_supports(other))
        self.assertFalse(adapter.supports_command(other))
        with self.assertRaises(R.RouteCommandError) as ctx:
            run(adapter.execute(other))
        self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(self.ble_writes, [])
        run(adapter.execute(captured["command"]))
        self.assertEqual(
            self.ble_writes, [("BLE:whole_light_on", {"brightness": 128})]
        )


class ApplianceAdapterTests(s1.S1Fixture):
    def test_registered_number_exact(self):
        adapter = self.number_adapter
        valid = command("appliance_number_gear", instance="gear", value=7)
        self.assertTrue(adapter.supports_command(valid))
        variants = [
            command("appliance_number_gear", instance="gear", value=256),
            command("appliance_number_gear", instance="gear", value=-1),
            command("appliance_number_gear", instance="gear", value=3.5),
            command("appliance_number_gear", instance="gear", value="7"),
            command("appliance_number_gear", instance="gear", value=True),
            command("appliance_number_gear", instance="mode", value=7),
            command("appliance_number_ice_size", instance="ice_size", value=7),
            command("appliance_number_gear", R.CommandKind.TIMER,
                    instance="gear", value=7),
            command("appliance_number_gear", instance="gear", value=7, power=True),
            command("appliance_number_gear", instance="gear", value=7,
                    confirmed_state={"gear": 8}),
            command("appliance_number_gear", instance="gear", value=7,
                    confirmed_state={"mode": "auto"}),
        ]
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertFalse(adapter.supports_command(variant))
                with self.assertRaises(R.RouteCommandError) as ctx:
                    run(self.number._execute_routed(variant))
                self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(self.appliance_coord.calls, [])
        run(self.number._execute_routed(valid))
        self.assertEqual(self.appliance_coord.calls, [("BLE:gear", 7)])

    def test_registered_select_exact(self):
        adapter = self.select_adapter
        valid = command(
            "appliance_mode", R.CommandKind.APPLIANCE_START,
            instance="mode", value="manual",
        )
        self.assertTrue(adapter.supports_command(valid))
        variants = [
            command("appliance_mode", R.CommandKind.APPLIANCE_START,
                    instance="mode", value="bogus"),
            command("appliance_mode", R.CommandKind.APPLIANCE_START,
                    instance="mode", value=1),
            command("appliance_mode", instance="mode", value="manual"),
            command("appliance_mode", R.CommandKind.APPLIANCE_START,
                    instance="gear", value="manual"),
            command("appliance_mode", R.CommandKind.APPLIANCE_START,
                    instance="mode", value="manual", effect="x"),
        ]
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertFalse(adapter.supports_command(variant))
                with self.assertRaises(R.RouteCommandError) as ctx:
                    run(self.select._execute_routed(variant))
                self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(self.appliance_coord.calls, [])

    def make_switch(self, key):
        calls = self.appliance_coord.calls
        for name in ("child_lock", "shake", "timer"):
            async def setter(enabled, _name=name):
                calls.append((f"BLE:{_name}", enabled))

            setattr(self.appliance_coord, f"async_set_{name}", setter)
        self.appliance_coord.child_lock = False
        self.appliance_coord.shake_on = False
        self.appliance_coord.timer_group = SimpleNamespace(enable=False)
        entity = s1.appliance_mod.GoveeApplianceControlSwitch(
            self.appliance_coord, key
        )
        entity.hass = self.hass
        run(entity.async_added_to_hass())
        registered = self.registry.local_adapters_for(
            R.DeviceIdentity(source="bluetooth", identifier=s1.BLE_MAC)
        )
        adapter = next(
            a for a in registered if a.source_id == entity._adapter_source_id
        )
        return entity, adapter

    def test_registered_switch_exact_and_kind_by_value(self):
        entity, adapter = self.make_switch("child_lock")
        valid = command(
            "appliance_switch_child_lock", instance="child_lock", value=1
        )
        self.assertTrue(adapter.supports_command(valid))
        variants = [
            command("appliance_switch_child_lock", instance="child_lock", value=2),
            command("appliance_switch_child_lock", instance="child_lock", value=True),
            command("appliance_switch_child_lock", R.CommandKind.TIMER,
                    instance="child_lock", value=1),
            command("appliance_switch_shake", instance="shake", value=1),
            command("appliance_switch_child_lock", instance="child_lock",
                    value=1, confirmed_state={"child_lock": 0}),
        ]
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertFalse(adapter.supports_command(variant))
                with self.assertRaises(R.RouteCommandError) as ctx:
                    run(entity._execute_routed(variant))
                self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(self.appliance_coord.calls, [])

        # Timer switch: TIMER kind only when turning on.
        _timer, timer_adapter = self.make_switch("timer")
        self.assertTrue(timer_adapter.supports_command(command(
            "appliance_switch_timer", R.CommandKind.TIMER,
            instance="timer", value=1,
        )))
        self.assertFalse(timer_adapter.supports_command(command(
            "appliance_switch_timer", instance="timer", value=1,
        )))
        self.assertTrue(timer_adapter.supports_command(command(
            "appliance_switch_timer", instance="timer", value=0,
        )))
        self.assertFalse(timer_adapter.supports_command(command(
            "appliance_switch_timer", R.CommandKind.TIMER,
            instance="timer", value=0,
        )))

    def test_caller_adapter_exact_captured_value(self):
        captured = {}
        original = s1.appliance_mod.async_dispatch_local

        async def _capture(hass, identity, cmd, adapter):
            captured.update(command=cmd, adapter=adapter)
            return True

        s1.appliance_mod.async_dispatch_local = _capture
        try:
            run(self.number.async_set_native_value(7))
        finally:
            s1.appliance_mod.async_dispatch_local = original
        adapter = captured["adapter"]
        self.assertEqual(adapter.source_id, self.number._adapter_source_id)
        self.assertTrue(adapter.supports_command(captured["command"]))
        # A different gear value is a different command than the
        # closure sends, even though the registered adapter could
        # implement it.
        other = command("appliance_number_gear", instance="gear", value=8)
        self.assertTrue(self.number_adapter.supports_command(other))
        self.assertFalse(adapter.supports_command(other))
        with self.assertRaises(R.RouteCommandError) as ctx:
            run(adapter.execute(other))
        self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(self.appliance_coord.calls, [])
        run(adapter.execute(captured["command"]))
        self.assertEqual(self.appliance_coord.calls, [("BLE:gear", 7)])

    def test_fan_gear_clamp_not_claimed(self):
        coord = s1.FakeApplianceCoordinator(self.hass)
        coord.model = "H7111"
        number = s1.appliance_mod.GoveeApplianceNumber(coord, "gear")
        self.assertTrue(number._routed_command_supported(
            command("appliance_number_gear", instance="gear", value=12)
        ))
        self.assertFalse(number._routed_command_supported(
            command("appliance_number_gear", instance="gear", value=13)
        ))


class CloudAdapterTests(s1.S1Fixture):
    def appliance_device(self):
        cap = s1.cloud_coord_mod.Capability
        return s1.cloud_coord_mod.CloudDevice(
            sku="H7130",
            device=s1.BLE_MAC,
            name="Heater",
            device_type="devices.types.heater",
            capabilities=[
                cap("devices.capabilities.on_off", "powerSwitch",
                    {"dataType": "ENUM", "options": [
                        {"name": "on", "value": 1},
                        {"name": "off", "value": 0},
                    ]}),
                cap("devices.capabilities.range", "targetTemperature",
                    {"dataType": "INTEGER",
                     "range": {"min": 5, "max": 35, "precision": 1}}),
                cap("devices.capabilities.mode", "workMode",
                    {"dataType": "ENUM", "options": [
                        {"name": "Low", "value": 1},
                        {"name": "High", "value": 2},
                        {"name": "Auto", "value": 3},
                    ]}),
                cap("devices.capabilities.toggle", "oscillationToggle", {}),
                cap("devices.capabilities.toggle", "childLock", {}),
                cap("devices.capabilities.range", "gear",
                    {"dataType": "INTEGER",
                     "range": {"min": 1, "max": 12, "precision": 1}}),
                cap("devices.capabilities.property", "sensorTemperature", {}),
                cap("devices.capabilities.mystery", "unknownThing", {}),
            ],
        )

    def assert_cloud_rejected(self, device, cmd):
        self.assertFalse(
            self.cloud_coord.cloud_supports(device, cmd), cmd
        )
        before = len(self.session.control_calls)
        with self.assertRaises(R.RouteCommandError) as ctx:
            run(self.cloud_coord.async_execute_cloud_command(device, cmd))
        self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(len(self.session.control_calls), before)

    def test_light_device_whitelist_and_values(self):
        device = self.setup_merged_cloud()
        valid = [
            command("light_turn_on", power=True, brightness_pct=50, kelvin=3000),
            command("light_turn_on", power=True, rgb=(1, 2, 3)),
            command("light_turn_on", power=True, effect="Sunrise"),
            command("light_turn_off", power=False),
            command("cloud_powerSwitch", instance="powerSwitch", value=1),
            command("cloud_lightScene", instance="lightScene", value=1),
            command("cloud_brightness", instance="brightness", value=50),
        ]
        for cmd in valid:
            with self.subTest(cmd=cmd):
                self.assertTrue(self.cloud_coord.cloud_supports(device, cmd))

        invalid = [
            command("power", power=True),
            command("unknown_thing", instance="unknown_thing", value=1),
            command("light_turn_on", R.CommandKind.TOGGLE, power=True),
            command("light_turn_on", power=False),
            command("light_turn_off", power=False, brightness_pct=50),
            command("light_turn_off", power=False, effect="Sunrise"),
            command("light_turn_on", power=True, brightness_pct=0),
            command("light_turn_on", power=True, brightness_pct=101),
            command("light_turn_on", power=True, brightness_pct=50.5),
            command("light_turn_on", power=True, brightness_pct=True),
            command("light_turn_on", power=True, kelvin=1000),
            command("light_turn_on", power=True, kelvin=9000),
            command("light_turn_on", power=True, kelvin=3000.5),
            command("light_turn_on", power=True, rgb=(256, 0, 0)),
            command("light_turn_on", power=True, rgb=(1, 2, 3), kelvin=3000),
            command("light_turn_on", power=True, effect="NoSuchScene"),
            # Duplicate semantic + instance for one capability.
            command("light_turn_on", power=True, brightness_pct=50,
                    instance="brightness", value=50),
            command("cloud_brightness", instance="brightness", value=50,
                    brightness_pct=50),
            command("cloud_powerSwitch", instance="powerSwitch", value=1,
                    power=True),
            # Extra / mismatched confirmed_state.
            command("light_turn_on", power=True, brightness_pct=50,
                    confirmed_state={"brightness": 60}),
            command("light_turn_on", power=True,
                    confirmed_state={"h60b0_side_light": 0}),
            command("cloud_powerSwitch", instance="powerSwitch", value=1,
                    confirmed_state={"powerSwitch": 0}),
            command("cloud_powerSwitch", instance="powerSwitch", value=1,
                    confirmed_state={"brightness": 50}),
            # Instance values vs options/type/range.
            command("cloud_powerSwitch", instance="powerSwitch", value=2),
            command("cloud_powerSwitch", instance="powerSwitch", value=True),
            command("cloud_powerSwitch", instance="powerSwitch", value="1"),
            command("cloud_powerSwitch", R.CommandKind.APPLIANCE_START,
                    instance="powerSwitch", value=1),
            command("cloud_lightScene", instance="lightScene", value=99),
            command("cloud_lightScene", instance="lightScene", value="Sunrise"),
            command("cloud_brightness", instance="brightness", value=0),
            command("cloud_brightness", instance="brightness", value=101),
            command("cloud_brightness", instance="brightness", value=50.5),
            command("cloud_colorTemperatureK",
                    instance="colorTemperatureK", value=1000),
            # No reported capability for these instances.
            command("switch_gradual", instance="gradual", value=1),
            command("h60b0_side_light", instance="h60b0_side_light", value=0),
            command("appliance_number_gear", instance="gear", value=7),
        ]
        for cmd in invalid:
            with self.subTest(cmd=cmd):
                self.assert_cloud_rejected(device, cmd)
        self.assertEqual(self.session.control_calls, [])

    def test_cloud_execute_sends_exact_values_no_clamp(self):
        device = self.setup_merged_cloud()
        outcome = run(self.cloud_coord.async_execute_cloud_command(
            device,
            command("light_turn_on", power=True, brightness_pct=50, kelvin=3000),
        ))
        self.assertIs(outcome, Outcome.SENT_UNCONFIRMED)
        payloads = [call[2]["payload"] for call in self.session.control_calls]
        self.assertEqual(
            [(p["capability"]["instance"], p["capability"]["value"]) for p in payloads],
            [("powerSwitch", 1), ("brightness", 50), ("colorTemperatureK", 3000)],
        )

    def test_appliance_device_aliases_options_and_readonly(self):
        self.setup_merged_cloud()
        device = self.appliance_device()
        valid = [
            command("appliance_power_on", R.CommandKind.APPLIANCE_START, power=True),
            command("appliance_number_kettle_temperature",
                    R.CommandKind.HEATING,
                    instance="kettle_temperature", value=20),
            command("appliance_mode", R.CommandKind.APPLIANCE_START,
                    instance="mode", value="auto"),
            command("appliance_switch_shake", instance="shake", value=1),
            command("appliance_switch_child_lock",
                    instance="child_lock", value=0),
            command("appliance_number_gear", instance="gear", value=7),
            command("cloud_workMode", instance="workMode", value=2),
            command("cloud_targetTemperature", R.CommandKind.HEATING,
                    instance="targetTemperature", value=20),
        ]
        for cmd in valid:
            with self.subTest(cmd=cmd):
                self.assertTrue(self.cloud_coord.cloud_supports(device, cmd))

        invalid = [
            # Range / precision / type vs the reported capability.
            command("appliance_number_kettle_temperature",
                    R.CommandKind.HEATING,
                    instance="kettle_temperature", value=36),
            command("appliance_number_kettle_temperature",
                    R.CommandKind.HEATING,
                    instance="kettle_temperature", value=20.5),
            command("appliance_number_kettle_temperature",
                    instance="kettle_temperature", value=20),
            command("appliance_number_gear", instance="gear", value=13),
            command("appliance_mode", R.CommandKind.APPLIANCE_START,
                    instance="mode", value="bogus"),
            command("appliance_mode", instance="mode", value="auto"),
            command("appliance_switch_shake", instance="shake", value=2),
            command("appliance_switch_shake", instance="shake", value=1,
                    power=True),
            # Read-only / unknown capability suffixes.
            command("cloud_sensorTemperature", R.CommandKind.HEATING,
                    instance="sensorTemperature", value=20),
            command("cloud_unknownThing", instance="unknownThing", value=1),
            command("cloud_workMode", instance="workMode", value="High"),
            command("cloud_workMode", instance="workMode", value=99),
        ]
        for cmd in invalid:
            with self.subTest(cmd=cmd):
                self.assert_cloud_rejected(device, cmd)

        # The constant-temperature switch must never alias to
        # targetTemperature (writing 1 there would set 1 degree),
        # even when the reported range would accept the value.
        wide = self.appliance_device()
        for cap in wide.capabilities:
            if cap.instance == "targetTemperature":
                cap.parameters = {
                    "dataType": "INTEGER",
                    "range": {"min": 0, "max": 300, "precision": 1},
                }
        self.assert_cloud_rejected(wide, command(
            "appliance_switch_constant_temperature",
            R.CommandKind.HEATING,
            instance="constant_temperature", value=1,
        ))
        self.assertTrue(self.cloud_coord.cloud_supports(wide, command(
            "appliance_number_constant_temperature",
            R.CommandKind.HEATING,
            instance="target_temperature", value=20,
        )))

        # Mode name maps through option names to the API value.
        run(self.cloud_coord.async_execute_cloud_command(
            device,
            command("appliance_mode", R.CommandKind.APPLIANCE_START,
                    instance="mode", value="auto"),
        ))
        payload = self.session.control_calls[-1][2]["payload"]
        self.assertEqual(payload["capability"]["instance"], "workMode")
        self.assertEqual(payload["capability"]["value"], 3)


class LightReportWiringTests(s1.S1Fixture):
    def seed_cloud_expectation(self, router, *, observed_at):
        router.note_state(
            "powerSwitch", 1, observed_at=observed_at,
            source=Route.CLOUD, expectation=True,
        )

    def test_lan_fresh_unchanged_reconciles_cache_and_precommand_do_not(self):
        device = self.setup_merged_cloud()
        router = self.cloud_coord.router_for(device)
        hub = self.hub
        hub.report_stream_id = "lan-test-stream"
        hub.report_token = None
        now = time.time()

        hub.report_generation = 1
        hub.report_received_at = now - 30
        hub.report_values = {"powerSwitch": 0}
        self.lan_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.lan_light._identity)["power"],
            False,
        )

        # Fresh unchanged OFF (new generation) after cloud ON:
        # immediate reconciliation, no settle wait.
        self.seed_cloud_expectation(router, observed_at=now - 10)
        hub.report_generation = 2
        hub.report_received_at = now
        self.lan_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.lan_light._identity)["power"],
            False,
        )

        # Cache re-emission of generation 2 must not snap back.
        self.seed_cloud_expectation(router, observed_at=now + 1)
        hub.report_received_at = now + 2
        self.lan_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.lan_light._identity)["power"],
            True,
        )

        # Delayed pre-command reply: token captured before the
        # cloud command, report arrives after it.
        token = self.registry.report_token(self.lan_light._identity, Route.LAN)
        self.seed_cloud_expectation(router, observed_at=now + 3)
        hub.report_generation = 3
        hub.report_received_at = now + 4
        hub.report_token = token
        self.lan_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.lan_light._identity)["power"],
            True,
        )

    def test_lan_no_report_no_feed(self):
        self.setup_merged_cloud()
        self.hub.report_generation = 0
        self.hub.is_on = True
        self.lan_light._note_local_report()
        projection = s1.unified.projected_state(
            self.hass, self.lan_light._identity
        )
        self.assertTrue(
            projection is None or "power" not in projection
        )

    def ble_stamps(self, *, revision=1, received_at=None, token=None):
        coord = self.ble_coord
        coord.brightness_pct = 100
        coord.color_temp_kelvin = None
        coord.color_temp_kelvin_source = "initial"
        coord.rgb_color = (255, 255, 255)
        coord.rgb_color_source = "initial"
        coord.report_stream_id = "ble-test-stream"
        coord._field_revisions = {"is_on": revision}
        coord._field_received_wall_at = {"is_on": received_at or time.time()}
        coord._field_report_values = {"is_on": False}
        coord._field_report_tokens = {"is_on": token}

    def test_ble_fresh_unchanged_reconciles_cache_and_precommand_do_not(self):
        device = self.setup_merged_cloud()
        router = self.cloud_coord.router_for(device)
        now = time.time()
        self.ble_stamps(revision=1, received_at=now - 30)
        self.ble_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.ble_light._identity)["power"],
            False,
        )

        self.seed_cloud_expectation(router, observed_at=now - 10)
        self.ble_stamps(revision=2, received_at=now)
        self.ble_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.ble_light._identity)["power"],
            False,
        )

        # Same revision re-presented: cache, no snap-back.
        self.seed_cloud_expectation(router, observed_at=now + 1)
        self.ble_stamps(revision=2, received_at=now + 2)
        self.ble_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.ble_light._identity)["power"],
            True,
        )

        # Pre-command token: delayed reply cannot undo expectation.
        token = self.registry.report_token(self.ble_light._identity, Route.BLUETOOTH)
        self.seed_cloud_expectation(router, observed_at=now + 3)
        self.ble_stamps(revision=3, received_at=now + 4, token=token)
        self.ble_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.ble_light._identity)["power"],
            True,
        )

    def test_ble_per_field_revisions(self):
        device = self.setup_merged_cloud()
        router = self.cloud_coord.router_for(device)
        now = time.time()
        # Power reported OFF at revision 1; brightness never reported.
        self.ble_stamps(revision=1, received_at=now - 30)
        self.ble_light._note_local_report()
        projection = s1.unified.projected_state(
            self.hass, self.ble_light._identity
        )
        self.assertNotIn("brightness_pct", projection)

        # Cloud brightness expectation; a fresh brightness report
        # reconciles it while the cached power revision does not
        # touch the cloud power expectation.
        router.note_state(
            "brightness", 80, observed_at=now - 10,
            source=Route.CLOUD, expectation=True,
        )
        self.seed_cloud_expectation(router, observed_at=now - 10)
        coord = self.ble_coord
        coord._field_revisions["brightness_pct"] = 1
        coord._field_received_wall_at["brightness_pct"] = now
        coord._field_report_values["brightness_pct"] = 40
        coord._field_report_tokens["brightness_pct"] = None
        self.ble_light._note_local_report()
        projection = s1.unified.projected_state(
            self.hass, self.ble_light._identity
        )
        self.assertEqual(projection["brightness_pct"], 40)
        self.assertIs(projection["power"], True)


class CoordinatorStampTests(s1.S1Fixture):
    """Real coordinator stamp/token methods, AST-extracted."""

    def test_ble_capture_before_query_and_mark_received_stamps(self):
        device = self.setup_merged_cloud()
        router = self.cloud_coord.router_for(device)
        namespace = {
            "__package__": s1.PKG_NAME,
            "time": time,
            "Any": object,
        }
        extract_methods(
            "coordinator.py", "GoveeBLECoordinator",
            ("_capture_report_token", "_mark_received"), namespace,
        )
        coord = SimpleNamespace(
            hass=self.hass,
            address=s1.BLE_MAC,
            is_on=False,
            _domain_revisions={},
            _domain_received_at={},
            _field_revisions={},
            _field_received_at={},
            _field_received_wall_at={},
            _field_report_values={},
            _field_report_tokens={},
            _pending_report_token=None,
            _pending_report_token_expires=0.0,
            _revision_event=SimpleNamespace(set=lambda: None),
        )
        coord._capture_report_token = lambda **kw: namespace[
            "_capture_report_token"
        ](coord, **kw)
        coord._mark_received = lambda domain, *fields: namespace[
            "_mark_received"
        ](coord, domain, *fields)

        # Token captured before the status query; a routed cloud
        # command intervenes; the delayed reply is stamped
        # pre-command and the light caller cannot use it to undo
        # the expectation.
        coord._capture_report_token(expires_at=time.monotonic() + 60)
        now = time.time()
        router.note_state(
            "powerSwitch", 1, observed_at=now,
            source=Route.CLOUD, expectation=True,
        )
        coord._mark_received("power", "is_on")
        self.assertEqual(coord._field_revisions["is_on"], 1)
        self.assertIs(coord._field_report_values["is_on"], False)
        self.assertIsNotNone(coord._field_report_tokens["is_on"])

        self.ble_coord.brightness_pct = 100
        self.ble_coord.color_temp_kelvin = None
        self.ble_coord.color_temp_kelvin_source = "initial"
        self.ble_coord.rgb_color_source = "initial"
        self.ble_coord.report_stream_id = "ble-stamp-stream"
        self.ble_coord._field_revisions = coord._field_revisions
        self.ble_coord._field_received_wall_at = coord._field_received_wall_at
        self.ble_coord._field_report_values = coord._field_report_values
        self.ble_coord._field_report_tokens = coord._field_report_tokens
        self.ble_light._note_local_report()
        self.assertIs(
            s1.unified.projected_state(self.hass, self.ble_light._identity)["power"],
            True,
        )

    def test_lan_token_captured_before_status_query_and_report_stamped(self):
        self.setup_merged_cloud()
        sent = []
        namespace = {
            "__package__": s1.PKG_NAME,
            "time": time,
            "Any": object,
            "callback": lambda fn: fn,
            "DevStatusMessage": object,
            "LAN_LIVENESS_CHECK_INTERVAL": 10,
            "LAN_VERIFY_EXPIRY": 5.0,
        }
        extract_methods(
            "lan_coordinator.py", "GoveeLANCoordinator",
            (
                "_capture_report_token",
                "_send_status_query",
                "_on_device_update",
                "_state_snapshot",
            ),
            namespace,
        )
        hub = SimpleNamespace(
            hass=self.hass,
            sku="H6008",
            _unique_id=s1.LAN_ID,
            device=SimpleNamespace(sku="H6008", ip="192.0.2.10"),
            _available=True,
            _issue_key="issue",
            _segment_count=0,
            segment_colors=[],
            is_on=True,
            brightness_raw=80,
            rgb_color=(1, 2, 3),
            color_temp_kelvin=None,
            report_generation=0,
            report_received_at=None,
            report_stream_id="lan-stamp-stream",
            report_values={},
            report_token=None,
            _pending_report_token=None,
            _pending_report_token_expires=0.0,
        )
        hub._capture_report_token = lambda: namespace["_capture_report_token"](hub)
        hub._send_status_query = lambda: namespace["_send_status_query"](hub)
        hub._send_raw = lambda message: sent.append(
            (message, hub._pending_report_token)
        )
        hub._verify_pending = lambda device: False
        hub._clear_repair_issue = lambda key: None
        hub.async_set_updated_data = lambda data: None
        hub._state_snapshot = lambda: namespace["_state_snapshot"](hub)

        hub._send_status_query()
        # Token existed before the query went out.
        self.assertEqual(len(sent), 1)
        self.assertIsNotNone(sent[0][1])

        device = SimpleNamespace(
            sku="H6008", ip="192.0.2.10", on=False, brightness=40,
            temperature_color=3000, rgb_color=(0, 0, 0),
        )
        namespace["_on_device_update"](hub, device)
        self.assertEqual(hub.report_generation, 1)
        self.assertIsNotNone(hub.report_received_at)
        self.assertIs(hub.report_token, sent[0][1])
        self.assertEqual(
            hub.report_values,
            {"powerSwitch": 0, "brightness": 40, "colorTemperatureK": 3000},
        )
        snapshot = hub._state_snapshot()
        self.assertEqual(snapshot["report_stream_id"], "lan-stamp-stream")
        self.assertEqual(snapshot["report_values"], hub.report_values)


if __name__ == "__main__":
    unittest.main()
