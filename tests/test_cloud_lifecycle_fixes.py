"""Slice C audit fixes: cloud/appliance/sensor/lifecycle (H8/H9/M1-M11).

Behavioural, offline, fake transports via the unified-routing harness.
No hardware claim.
"""

from __future__ import annotations

import asyncio
import time
import types
import unittest

try:
    from tests import test_unified_routing as t
except ImportError:
    import test_unified_routing as t  # type: ignore[no-redef]

R = t.R
Route = R.Route
Outcome = R.CommandOutcome
cloud_api = t.cloud_api
unified = t.unified
run = t.run


def device(raw):
    return cloud_api.parse_devices({"data": [raw]})[0]


class CloudGrammarTests(unittest.TestCase):
    def test_brightness_never_rounds_lit_to_zero(self):
        self.assertEqual(cloud_api.brightness_ha_to_pct(1), 1)
        self.assertEqual(cloud_api.brightness_ha_to_pct(0), 0)
        self.assertGreaterEqual(cloud_api.brightness_pct_to_ha(1), 1)
        self.assertEqual(cloud_api.brightness_pct_to_ha(0), 0)

    def test_light_without_power_switch_gets_no_light_entity(self):
        raw = t.light_device()
        raw["capabilities"] = [
            c for c in raw["capabilities"] if c["instance"] != "powerSwitch"
        ]
        specs = cloud_api.entity_specs(device(raw))
        self.assertNotIn("light", [s.platform for s in specs])

    def test_duplicate_instance_and_bad_grammar_skipped(self):
        raw = t.heater_device()
        raw["capabilities"] += [
            dict(raw["capabilities"][0]),  # duplicate powerSwitch
            {"type": "devices.capabilities.toggle", "instance": "weird",
             "parameters": {"options": [{"name": "x", "value": 7}]}},
            {"type": "devices.capabilities.range", "instance": "badRange",
             "parameters": {"range": {"min": 10, "max": 1, "precision": 1}}},
        ]
        instances = {s.instance for s in cloud_api.entity_specs(device(raw))}
        self.assertNotIn("powerSwitch", instances)
        self.assertNotIn("weird", instances)
        self.assertNotIn("badRange", instances)

    def test_api_key_stripped_and_reads_rate_limited(self):
        session = t.FakeSession([t.light_device()])
        client = cloud_api.GoveeCloudClient(session, "  key-123  ")
        acquired = []
        orig = client._limiter.acquire

        async def spy(key):
            acquired.append(key)
            await orig(key)

        client._limiter.acquire = spy
        client._limiter.min_interval = 0
        run(client.async_get_devices())
        self.assertEqual(client._headers["Govee-API-Key"], "key-123")
        self.assertIn("__discovery__", acquired)

    def test_manual_sku_ip_validation(self):
        self.assertEqual(cloud_api.normalize_manual_sku(" h60b0 "), "H60B0")
        self.assertIsNone(cloud_api.normalize_manual_sku("6008"))
        self.assertIsNone(cloud_api.normalize_manual_sku("H60 08"))
        self.assertEqual(cloud_api.validate_manual_ip(" 192.168.1.5 "), "192.168.1.5")
        for bad in ("999.1.1.1", "0.0.0.0", "127.0.0.1", "224.0.0.1", "host"):
            self.assertIsNone(cloud_api.validate_manual_ip(bad), bad)


class CloudLightTests(unittest.TestCase):
    def _light(self, raw=None, state=None):
        hass, session, _e, coord, _r = t.make_cloud(
            devices=[raw or t.light_device()], state=state or {}
        )
        run(coord.async_discover())
        dev = next(iter(coord.devices.values()))
        return session, coord, t.cloud_ent_mod.GoveeCloudLight(coord, dev)

    def test_unknown_state_turn_on_sends_power(self):
        session, _coord, light = self._light()
        self.assertIsNone(light.is_on)
        run(light.async_turn_on())
        self.assertEqual(len(session.control_calls), 1)
        cap = session.control_calls[0][2]["payload"]["capability"]
        self.assertEqual((cap["instance"], cap["value"]), ("powerSwitch", 1))

    def test_missing_capability_raises_before_any_write(self):
        raw = t.light_device()
        raw["capabilities"] = [
            c for c in raw["capabilities"] if c["instance"] != "brightness"
        ]
        session, _coord, light = self._light(raw)
        with self.assertRaises(Exception):
            run(light.async_turn_on(brightness=10))
        self.assertEqual(session.control_calls, [])

    def test_turn_off_without_power_switch_not_fake_success(self):
        session, coord, light = self._light()
        dev = next(iter(coord.devices.values()))
        dev.capabilities = [
            c for c in dev.capabilities if c.instance != "powerSwitch"
        ]
        with self.assertRaises(Exception):
            run(light.async_turn_off())
        self.assertEqual(session.control_calls, [])


class CloudCoordinatorTests(unittest.TestCase):
    def test_poll_isolation_one_device_error(self):
        hass, session, _e, coord, _r = t.make_cloud(
            devices=[t.light_device("AA:AA:AA:AA:AA:01"),
                     t.light_device("AA:AA:AA:AA:AA:02")],
            state={"AA:AA:AA:AA:AA:02": {"powerSwitch": 1}},
        )
        run(coord.async_discover())
        orig = coord.client.async_get_state

        async def flaky(dev):
            if dev.device.endswith("01"):
                raise cloud_api.CloudApiError("boom")
            return await orig(dev)

        coord.client.async_get_state = flaky
        coord.client._limiter.min_interval = 0
        run(coord._async_update_data())
        self.assertEqual(
            coord.devices["AA:AA:AA:AA:AA:02"].state.get("powerSwitch"), 1
        )

    def test_multi_write_partial_failure_is_uncertain(self):
        hass, session, _e, coord, _r = t.make_cloud(devices=[t.light_device()])
        run(coord.async_discover())
        dev = next(iter(coord.devices.values()))
        calls = []

        async def control(device_, capability, value, **kw):
            calls.append(capability.instance)
            if len(calls) == 2:
                raise cloud_api.CloudApiError("rejected")  # no cause = rejected

        coord.async_control = control
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, brightness_pct=50,
        )
        with self.assertRaises(R.RouteCommandError) as ctx:
            run(coord.async_execute_cloud_command(dev, cmd))
        self.assertIs(ctx.exception.outcome, Outcome.UNCERTAIN)

    def test_effect_unique_normalized_match_and_projection(self):
        raw = t.light_device()
        raw["capabilities"].append(
            {"type": "devices.capabilities.dynamic_scene",
             "instance": "lightScene",
             "parameters": {"options": [{"name": "Sun Rise", "value": 3}]}}
        )
        hass, session, _e, coord, _r = t.make_cloud(devices=[raw])
        run(coord.async_discover())
        dev = next(iter(coord.devices.values()))
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, effect="sun  rise",
        )
        self.assertTrue(coord.cloud_supports(dev, cmd))
        router = coord.router_for(dev)
        coord._note_translated_projection(
            dev, router, "lightScene", 3, observed_at=time.time()
        )
        self.assertEqual(router.state["effect"].value, "Sun Rise")


class ApplianceFixTests(unittest.TestCase):
    def test_pending_number_not_supported_and_no_dispatch(self):
        ent_mod = t.appliance_ent_mod
        number = object.__new__(ent_mod.GoveeApplianceNumber)
        number._key = "shake_speed"
        number._attr_native_min_value = 1
        number._attr_native_max_value = 3
        number._attr_native_step = 1
        coord = types.SimpleNamespace(
            shake_on=False, pending_shake_speed=None, hass=None,
            address=t.BLE_MAC,
            async_set_updated_data=lambda data: None,
            snapshot=lambda: {},
        )
        number.coordinator = coord
        self.assertTrue(number._pending_only())
        self.assertFalse(number._value_supported(2))
        run(number.async_set_native_value(2))
        self.assertEqual(coord.pending_shake_speed, 2)

    def test_plug_negative_ack_classified_rejected(self):
        err = t.appliance_coord_mod.PlugSwitchError(
            "rejected", Outcome.REJECTED
        )
        self.assertIs(unified.classify_local_exception(err), Outcome.REJECTED)

    def test_pre_send_validation_marker(self):
        err = t.appliance_coord_mod.AppliancePreSendError("nope")
        self.assertIs(
            unified.classify_local_exception(err), Outcome.DEFINITELY_NOT_SENT
        )


class LifecycleTests(unittest.TestCase):
    def test_unregister_cloud_resets_merged_router(self):
        entry = t.lan_entry()
        hass, session, _e, coord, registry = t.make_cloud(
            devices=[t.light_device()], local_entries=[entry],
            options={"cloud_fallback": True},
        )
        t.register_local(registry, entry)
        run(coord.async_discover())
        router = coord.router_for(coord.merged_devices[t.LAN_ID])
        self.assertTrue(router.merged)
        registry.unregister_cloud(coord)
        self.assertFalse(router.merged)
        self.assertFalse(router.cloud_configured)
        self.assertFalse(router.cloud_backup_enabled)

    def test_delayed_report_does_not_reconcile_expectation(self):
        hass = types.SimpleNamespace(data={})
        registry = unified.get_registry(hass)
        identity = R.DeviceIdentity(source="bluetooth", identifier=t.BLE_MAC)
        router = registry._router_for_identity(identity, create=True)
        now = time.time()
        router.note_state(
            "powerSwitch", 1, observed_at=now, source=Route.CLOUD,
            confirmed=False, expectation=True,
        )
        registry.note_local_state(
            identity, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            observed_at=now - 60,
        )
        self.assertEqual(router.state["powerSwitch"].value, 1)

    def test_boolean_switch_reads_projection(self):
        hass = types.SimpleNamespace(data={})
        registry = unified.get_registry(hass)
        identity = R.DeviceIdentity(source="bluetooth", identifier=t.BLE_MAC)
        router = registry._router_for_identity(identity, create=True)
        router.note_state(
            "gradual", 1, observed_at=time.time(), source=Route.CLOUD,
            confirmed=False, expectation=True,
        )
        switch = object.__new__(t.switch_mod.GoveeBLEControlSwitch)
        switch._control = "gradual"
        switch._projection_instance_name = "gradual"
        switch.hass = hass
        switch.coordinator = types.SimpleNamespace(
            hass=hass, address=t.BLE_MAC,
            boolean_control_state={"gradual": False}, low_blue_light=None,
        )
        self.assertTrue(switch.is_on)


if __name__ == "__main__":
    unittest.main()
