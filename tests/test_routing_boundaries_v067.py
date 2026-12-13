"""v0.6.7 adversarial routing/lifecycle boundary validation.

Gaps not covered by test_unified_routing / test_r4_boundaries /
test_cloud_lane / test_lifecycle_matrix, asserted at the real
request boundaries: the recording fake HTTP session (every cloud
request the production client makes), the local coordinator write
surface, and the production entity dispatch path.  Offline, HA
stubbed via test_unified_routing's harness; no hardware claim.

Run: python3 -m unittest tests.test_routing_boundaries_v067 -v
"""

from __future__ import annotations

import pathlib
import unittest

try:
    from tests import test_unified_routing as t
except ImportError:  # discover -s tests puts tests/ on sys.path
    import test_unified_routing as t  # type: ignore[no-redef]

R = t.R
run = t.run
ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"

OTHER_ID = "AA:AA:BB:BB:CC:CC"


def _merged_heater(options):
    entry = t.ble_entry()
    opts = {R.VERIFIED_LINKS_OPTION: {R.normalize_identifier(t.BLE_MAC): t.BLE_MAC}}
    opts.update(options)
    hass, session, cloud_entry, coord, registry = t.make_cloud(
        devices=[t.heater_device()], local_entries=[entry], options=opts,
        state={t.BLE_MAC: {"powerSwitch": 1}},
    )
    t.register_local(registry, entry, t.Route.BLUETOOTH)
    local = t.FakeLocalCoordinator(hass)
    entity = t.switch_mod.GoveeIceMakerSwitch(local)
    entity.hass = hass
    return hass, session, cloud_entry, coord, registry, local, entity


class PerDeviceOverrideVsGlobalTests(unittest.TestCase):
    """Per-device preference must win over the entry-global one on
    every cloud path (poll, rediscovery, control, scenes), in both
    directions.  Existing mixed-mode coverage only exercised
    global-Automatic + per-device Local-only polling."""

    def test_global_local_only_per_device_cloud_only_serves_only_that_device(self):
        hass, session, _ce, coord, _reg = t.make_cloud(
            devices=[t.light_device(t.CLOUD_ONLY_ID), t.light_device(OTHER_ID)],
            options={
                "connection_preference": "local_only",
                "automatic_cloud_backup": True,
                R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(t.CLOUD_ONLY_ID): "cloud_only",
                },
            },
            state={t.CLOUD_ONLY_ID: {"powerSwitch": 1},
                   OTHER_ID: {"powerSwitch": 0}},
        )
        run(coord.async_discover())  # bounded startup discovery
        self.assertEqual(len(session.calls), 1)
        # Periodic poll: only the Cloud-only override is polled; the
        # inherited Local-only device gets zero cloud reads.
        run(coord._async_update_data())
        polled = [c[2]["payload"]["device"] for c in session.state_calls]
        self.assertEqual(polled, [t.CLOUD_ONLY_ID])
        # Control: override device may use cloud, inherited may not.
        allowed = coord.devices[t.CLOUD_ONLY_ID]
        refused = coord.devices[OTHER_ID]
        run(coord.async_control(allowed, allowed.capabilities[0], 1))
        self.assertEqual(len(session.control_calls), 1)
        with self.assertRaises(Exception):
            run(coord.async_control(refused, refused.capabilities[0], 1))
        self.assertEqual(len(session.control_calls), 1)
        # Scenes download: refused device makes zero requests.
        before = len(session.calls)
        with self.assertRaises(Exception):
            run(coord.async_get_scenes(refused))
        self.assertEqual(len(session.calls), before)

    def test_global_cloud_only_per_device_local_only_zero_cloud_for_that_device(self):
        hass, session, _ce, coord, _reg = t.make_cloud(
            devices=[t.light_device(t.CLOUD_ONLY_ID), t.light_device(OTHER_ID)],
            options={
                "connection_preference": "cloud_only",
                R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(OTHER_ID): "local_only",
                },
            },
            state={t.CLOUD_ONLY_ID: {"powerSwitch": 1},
                   OTHER_ID: {"powerSwitch": 0}},
        )
        run(coord.async_discover())
        run(coord._async_update_data())
        polled = [c[2]["payload"]["device"] for c in session.state_calls]
        self.assertEqual(polled, [t.CLOUD_ONLY_ID])
        refused = coord.devices[OTHER_ID]
        before = len(session.calls)
        with self.assertRaises(Exception):
            run(coord.async_control(refused, refused.capabilities[0], 1))
        with self.assertRaises(Exception):
            run(coord.async_get_scenes(refused))
        self.assertEqual(len(session.calls), before)


class MidOperationModeChangeTests(unittest.TestCase):
    """Preference flipped after setup (options save / reload window)
    must be honoured at the next request boundary, including a flip
    that lands while a local attempt is in flight."""

    def test_flip_to_local_only_before_command_blocks_cloud_backup(self):
        hass, session, cloud_entry, coord, _r, local, entity = _merged_heater(
            {"automatic_cloud_backup": True})
        local.error = R.PreSendError("refused before send")
        run(coord.async_discover())
        cloud_entry.options["connection_preference"] = "local_only"
        with self.assertRaises(Exception):
            run(entity.async_turn_off())
        self.assertEqual(session.control_calls, [])

    def test_flip_to_cloud_only_before_command_skips_local(self):
        hass, session, cloud_entry, coord, _r, local, entity = _merged_heater(
            {"automatic_cloud_backup": True})
        run(coord.async_discover())
        cloud_entry.options["connection_preference"] = "cloud_only"
        run(entity.async_turn_off())
        self.assertEqual(local.power_calls, [])  # zero local writes
        self.assertEqual(len(session.control_calls), 1)

    def test_flip_during_local_attempt_blocks_fallback(self):
        hass, session, cloud_entry, coord, _r, local, entity = _merged_heater(
            {"automatic_cloud_backup": True})
        run(coord.async_discover())

        async def flip_then_refuse(enabled, outlet=0):
            local.power_calls.append((enabled, outlet))
            # User switches to Local only while the local attempt is
            # in flight; the cloud backup must not then fire.
            cloud_entry.options["connection_preference"] = "local_only"
            raise R.PreSendError("refused before send")

        local.async_set_power = flip_then_refuse
        with self.assertRaises(Exception):
            run(entity.async_turn_off())
        self.assertEqual(len(local.power_calls), 1)
        self.assertEqual(session.control_calls, [])


class NoCredentialsAndStartupFailureTests(unittest.TestCase):
    def test_no_cloud_entry_is_pure_local(self):
        # No cloud entry/coordinator at all: Automatic local control
        # works, local failure surfaces, nothing cloud-shaped exists
        # to call.
        entry = t.ble_entry()
        session = t.FakeSession([])
        hass = t.FakeHass([entry], session)
        registry = t.unified.get_registry(hass)
        t.register_local(registry, entry, t.Route.BLUETOOTH)
        local = t.FakeLocalCoordinator(hass)
        entity = t.switch_mod.GoveeIceMakerSwitch(local)
        entity.hass = hass
        run(entity.async_turn_on())
        run(entity.async_turn_off())
        self.assertEqual(local.power_calls, [(True, 0), (False, 0)])
        self.assertIsNone(registry.cloud_coordinator)
        self.assertEqual(session.calls, [])
        local.error = t._BleakError("link down")
        with self.assertRaises(Exception):
            run(entity.async_turn_on())
        self.assertEqual(session.calls, [])

    def test_automatic_startup_auth_failure_local_survives_no_retry_poll(self):
        hass, session, _ce, coord, _r, local, entity = _merged_heater(
            {"automatic_cloud_backup": True})
        orig = session.request
        session.request = lambda m, u, headers=None, json=None: (
            session.calls.append((m, u, json)),
            t.FakeResponse(status=401, payload={"code": 401}),
        )[1]
        with self.assertRaises(Exception):
            run(coord.async_discover())
        self.assertEqual(coord.startup_discovery_status, "failed")
        self.assertFalse(coord.startup_discovery_open)
        session.request = orig
        # Local entry is independent: control still works, and a
        # periodic cloud refresh does not reopen cloud access after
        # the failed startup phase.
        run(entity.async_turn_on())
        self.assertEqual(local.power_calls, [(True, 0)])
        before = len(session.calls)
        run(coord._async_update_data())
        self.assertEqual(len(session.calls), before)


class CloudOnlySecondaryControlTests(unittest.TestCase):
    """Secondary plug controls (night light / child lock / total)
    call the appliance coordinator directly; under Cloud only they
    must refuse before any connect/write, and under Local only the
    local attempt must proceed (no cloud substitute)."""

    def _coordinator(self, preference):
        session = t.FakeSession([])
        hass = t.FakeHass([], session)
        registry = t.unified.get_registry(hass)
        identity = R.DeviceIdentity(source="bluetooth", identifier=t.BLE_MAC)
        registry.register_local(
            "plug-entry", identity, t.Route.BLUETOOTH, preference=preference)
        coord = t.appliance_coord_mod.GoveeApplianceCoordinator(
            hass, t.BLE_MAC, "H5089")
        coord.hass = hass
        calls = {"connect": 0, "write": 0}

        async def fake_connect():
            calls["connect"] += 1
            raise t._BleakError("no hardware in tests")

        async def fake_write(frame):
            calls["write"] += 1

        coord._ensure_connected = fake_connect
        coord._write = fake_write
        return coord, calls, session

    def test_cloud_only_secondary_plug_controls_zero_local(self):
        coord, calls, session = self._coordinator("cloud_only")
        for coro in (
            coord.async_set_plug_night_light(True),
            coord.async_set_plug_child_lock(True),
            coord.async_set_plug_total(True),
            coord.async_set_power(True),
        ):
            with self.assertRaises(Exception):
                run(coro)
        self.assertEqual(calls, {"connect": 0, "write": 0})
        self.assertEqual(session.calls, [])

    def test_local_only_secondary_plug_control_attempts_local(self):
        coord, calls, session = self._coordinator("local_only")
        with self.assertRaises(Exception):
            run(coord.async_set_plug_night_light(True))
        self.assertEqual(calls["connect"], 1)  # local path reached
        self.assertEqual(session.calls, [])


class GatewayGrammarSeparationTests(unittest.TestCase):
    """Pure grammar vs live acquisition separation for the
    gateway/leak/pool/timer set: traced parsers/builders exist and
    are tested, but no production module wires them to a live
    session/entity, and every item carries a registered boundary
    or refusal naming the missing live dependency."""

    def test_apk_trace_grammar_not_wired_live(self):
        import importlib

        grammar = importlib.import_module("gcu.apk_trace_protocol")
        for name in (
            "parse_h5058_valid_bytes", "parse_h5044_sub_leak_valid_bytes",
            "parse_gateway_leak_frame", "build_leak_volume_frame",
            "build_gateway_sub_device_num_read", "parse_gateway_pair_info_records",
            "parse_h5901_iot_status", "build_h5901_gateway_status_read",
        ):
            self.assertTrue(callable(getattr(grammar, name)), name)
        # No production caller: grammar cannot silently become a
        # live gateway session/valve path.
        import re

        for path in PKG.glob("*.py"):
            if path.name == "apk_trace_protocol.py":
                continue
            self.assertIsNone(
                re.search(
                    r"^\s*(from|import)\s+.*apk_trace_protocol",
                    path.read_text(), re.MULTILINE),
                path.name)

    def test_gateway_items_have_registered_live_blockers(self):
        import importlib

        family = importlib.import_module("gcu.sensor_family_protocol")
        for model, feature in (
            ("H5042", "gateway"), ("H5043", "gateway"),
            ("H5044", "gateway"), ("H5054", "water_leak"),
            ("H5058", "water_leak"), ("H5059", "water_leak"),
            ("H5830", "water_leak"), ("H5109", "pool"),
            ("H5310", "pool"), ("H5107", "status_warning"),
        ):
            boundary = family.source_only_boundary(model, feature)
            self.assertIsNotNone(boundary, (model, feature))
            self.assertFalse(boundary.live_acquisition)
            with self.assertRaises(family.SourceOnlyAcquisitionError):
                family.require_live_acquisition(model, feature)

    def test_refusal_texts_match_grammar_reality(self):
        # Refusals must not claim "no local layout" where traced
        # pure grammar exists; the blocker is live acquisition.
        import importlib

        community = importlib.import_module("gcu.community_family_protocol")
        for key in ("H5058", "H5059", "H5830", "H5901"):
            text = community.REFUSALS[key]
            self.assertNotIn("no local layout", text, key)
            self.assertIn("grammar", text, key)


if __name__ == "__main__":
    unittest.main()
