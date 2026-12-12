"""Offline tests for connection-preference routing (routing.py).

No Home Assistant, no network: routing.py is pure, and the wiring in
config_flow / cloud_coordinator / diagnostics / const / strings is
checked by source inspection (same style as test_audit_fixes).
"""

import importlib.util
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


routing = load("routing")
R = routing
Pref = R.ConnectionPreference
Route = R.Route

POWER_ON = R.Operation("power_on", R.CommandKind.ABSOLUTE)
TOGGLE = R.Operation("toggle", R.CommandKind.TOGGLE)


def cand(route, **kw):
    return R.RouteCandidate(route, **kw)


ALL_HEALTHY = [cand(Route.LAN), cand(Route.BLUETOOTH), cand(Route.CLOUD)]


class PreferenceTests(unittest.TestCase):
    def test_missing_and_invalid_default_automatic_migration(self):
        # Entries created before the preference existed: no option stored.
        self.assertIs(R.parse_preference(None), Pref.AUTOMATIC)
        self.assertIs(R.parse_preference(""), Pref.AUTOMATIC)
        self.assertIs(R.parse_preference("nonsense"), Pref.AUTOMATIC)
        self.assertIs(R.parse_preference("local_only"), Pref.LOCAL_ONLY)
        self.assertIs(R.parse_preference(" Cloud_Only "), Pref.CLOUD_ONLY)
        self.assertIs(R.parse_preference(Pref.AUTOMATIC), Pref.AUTOMATIC)

    def test_cloud_control_permitted_matrix(self):
        self.assertFalse(
            R.cloud_control_permitted(
                Pref.LOCAL_ONLY, cloud_configured=True, cloud_backup_enabled=True
            )
        )
        self.assertTrue(
            R.cloud_control_permitted(Pref.CLOUD_ONLY, cloud_configured=True)
        )
        self.assertFalse(
            R.cloud_control_permitted(Pref.CLOUD_ONLY, cloud_configured=False)
        )
        # Automatic: configured alone is not enough; backup must be enabled.
        self.assertFalse(
            R.cloud_control_permitted(Pref.AUTOMATIC, cloud_configured=True)
        )
        self.assertTrue(
            R.cloud_control_permitted(
                Pref.AUTOMATIC, cloud_configured=True, cloud_backup_enabled=True
            )
        )
        self.assertFalse(
            R.cloud_control_permitted(
                Pref.AUTOMATIC, cloud_configured=False, cloud_backup_enabled=True
            )
        )


class SelectionTests(unittest.TestCase):
    def test_automatic_prefers_lan_then_bluetooth(self):
        d = R.select_route(Pref.AUTOMATIC, POWER_ON, ALL_HEALTHY,
                           cloud_configured=True, cloud_backup_enabled=True)
        self.assertIs(d.route, Route.LAN)
        self.assertFalse(d.is_fallback)
        d = R.select_route(
            Pref.AUTOMATIC, POWER_ON,
            [cand(Route.LAN, available=False), cand(Route.BLUETOOTH), cand(Route.CLOUD)],
            cloud_configured=True, cloud_backup_enabled=True)
        self.assertIs(d.route, Route.BLUETOOTH)

    def test_automatic_cloud_backup_only_when_configured_and_enabled(self):
        local_down = [cand(Route.LAN, available=False), cand(Route.CLOUD)]
        d = R.select_route(Pref.AUTOMATIC, POWER_ON, local_down,
                           cloud_configured=True, cloud_backup_enabled=True)
        self.assertIs(d.route, Route.CLOUD)
        self.assertTrue(d.is_fallback)
        self.assertIn("Cloud backup: LAN unavailable", d.reason)
        # Configured but backup not enabled: no silent cloud leak.
        d = R.select_route(Pref.AUTOMATIC, POWER_ON, local_down,
                           cloud_configured=True, cloud_backup_enabled=False)
        self.assertIs(d.route, Route.NONE)
        self.assertIn("cloud backup is not enabled", d.reason)
        # Not configured at all.
        d = R.select_route(Pref.AUTOMATIC, POWER_ON, local_down)
        self.assertIs(d.route, Route.NONE)
        self.assertIn("cloud is not configured", d.reason)

    def test_local_only_never_cloud(self):
        d = R.select_route(
            Pref.LOCAL_ONLY, POWER_ON,
            [cand(Route.LAN, available=False), cand(Route.BLUETOOTH, available=False),
             cand(Route.CLOUD)],
            cloud_configured=True, cloud_backup_enabled=True)
        self.assertIs(d.route, Route.NONE)
        self.assertIn("Local only", d.reason)
        d = R.select_route(Pref.LOCAL_ONLY, POWER_ON, ALL_HEALTHY,
                           cloud_configured=True, cloud_backup_enabled=True)
        self.assertIs(d.route, Route.LAN)

    def test_cloud_only_explicit(self):
        d = R.select_route(Pref.CLOUD_ONLY, POWER_ON, ALL_HEALTHY,
                           cloud_configured=True)
        self.assertIs(d.route, Route.CLOUD)
        self.assertIn("Cloud only", d.reason)
        self.assertFalse(d.is_fallback)
        d = R.select_route(Pref.CLOUD_ONLY, POWER_ON, ALL_HEALTHY,
                           cloud_configured=False)
        self.assertIs(d.route, Route.NONE)
        self.assertIn("not configured", d.reason)
        # Cloud only does not silently fall back to local either.
        d = R.select_route(
            Pref.CLOUD_ONLY, POWER_ON,
            [cand(Route.LAN), cand(Route.CLOUD, available=False)],
            cloud_configured=True)
        self.assertIs(d.route, Route.NONE)

    def test_per_operation_capability(self):
        # LAN cannot do this operation, Bluetooth can: choose Bluetooth.
        op = R.Operation("ble_extra", R.CommandKind.ABSOLUTE)
        d = R.select_route(
            Pref.AUTOMATIC, op,
            [cand(Route.LAN, supports_operation=False), cand(Route.BLUETOOTH),
             cand(Route.CLOUD)],
            cloud_configured=True, cloud_backup_enabled=True)
        self.assertIs(d.route, Route.BLUETOOTH)
        # No local path supports it: cloud-only feature, honestly labelled.
        d = R.select_route(
            Pref.AUTOMATIC, op,
            [cand(Route.LAN, supports_operation=False),
             cand(Route.BLUETOOTH, supports_operation=False), cand(Route.CLOUD)],
            cloud_configured=True, cloud_backup_enabled=True)
        self.assertIs(d.route, Route.CLOUD)
        self.assertIn("no local path supports", d.reason)

    def test_diagnostics_shape_secret_free(self):
        d = R.select_route(Pref.AUTOMATIC, POWER_ON,
                           [cand(Route.LAN, available=False), cand(Route.CLOUD)],
                           cloud_configured=True, cloud_backup_enabled=True)
        diag = d.as_diagnostics()
        self.assertEqual(diag["connection_preference"], "automatic")
        self.assertEqual(diag["active_route"], "cloud")
        self.assertTrue(diag["is_cloud_fallback"])
        self.assertIn("LAN unavailable", diag["fallback_reason"])


class HysteresisBackoffTests(unittest.TestCase):
    def test_failure_backoff_exponential_and_recovery(self):
        sel = R.RouteSelector(base_backoff_seconds=5, max_backoff_seconds=12)
        self.assertEqual(sel.record_failure(Route.LAN, now=100.0), 105.0)
        self.assertEqual(sel.record_failure(Route.LAN, now=105.0), 115.0)
        self.assertEqual(sel.record_failure(Route.LAN, now=115.0), 127.0)  # capped
        sel.record_success(Route.LAN, now=200.0)
        self.assertEqual(sel.backoff_until(Route.LAN), 0.0)
        self.assertEqual(sel.record_failure(Route.LAN, now=200.0), 205.0)

    def test_backoff_route_skipped_then_retried(self):
        sel = R.RouteSelector()
        sel.record_failure(Route.LAN, now=0.0)
        d = sel.decide(Pref.AUTOMATIC, POWER_ON, ALL_HEALTHY,
                       cloud_configured=True, cloud_backup_enabled=True, now=1.0)
        self.assertIs(d.route, Route.BLUETOOTH)
        d = sel.decide(Pref.AUTOMATIC, POWER_ON, ALL_HEALTHY,
                       cloud_configured=True, cloud_backup_enabled=True, now=100.0)
        self.assertIs(d.route, Route.LAN)

    def test_hysteresis_keeps_working_route_briefly(self):
        sel = R.RouteSelector(min_dwell_seconds=30)
        # LAN down: Bluetooth chosen.
        d = sel.decide(Pref.AUTOMATIC, POWER_ON,
                       [cand(Route.LAN, available=False), cand(Route.BLUETOOTH)],
                       now=0.0)
        self.assertIs(d.route, Route.BLUETOOTH)
        # LAN reappears 5s later: no flap yet.
        d = sel.decide(Pref.AUTOMATIC, POWER_ON, ALL_HEALTHY, now=5.0)
        self.assertIs(d.route, Route.BLUETOOTH)
        self.assertIn("hysteresis", d.reason)
        # After dwell, preferred LAN wins.
        d = sel.decide(Pref.AUTOMATIC, POWER_ON, ALL_HEALTHY, now=31.0)
        self.assertIs(d.route, Route.LAN)

    def test_failed_current_route_loses_dwell(self):
        sel = R.RouteSelector(min_dwell_seconds=30)
        sel.decide(Pref.AUTOMATIC, POWER_ON,
                   [cand(Route.LAN, available=False), cand(Route.BLUETOOTH)], now=0.0)
        sel.record_failure(Route.BLUETOOTH, now=2.0)
        d = sel.decide(Pref.AUTOMATIC, POWER_ON, ALL_HEALTHY, now=3.0)
        self.assertIs(d.route, Route.LAN)


class OutcomeSafetyTests(unittest.TestCase):
    def test_classification(self):
        self.assertIs(R.classify_outcome(dispatched=False),
                      R.CommandOutcome.DEFINITELY_NOT_SENT)
        self.assertIs(R.classify_outcome(dispatched=True, rejected=True),
                      R.CommandOutcome.REJECTED)
        self.assertIs(R.classify_outcome(dispatched=True, acknowledged=True),
                      R.CommandOutcome.CONFIRMED_APPLIED)
        self.assertIs(R.classify_outcome(dispatched=True, timed_out=True),
                      R.CommandOutcome.UNCERTAIN)
        # R3: dispatched and accepted, but no ack/readback is
        # sent-unconfirmed, never confirmed-applied.
        self.assertIs(R.classify_outcome(dispatched=True),
                      R.CommandOutcome.SENT_UNCONFIRMED)

    def test_uncertain_non_idempotent_never_blindly_resent(self):
        for kind in (R.CommandKind.TOGGLE, R.CommandKind.RELATIVE,
                     R.CommandKind.APPLIANCE_START, R.CommandKind.HEATING,
                     R.CommandKind.TIMER):
            op = R.Operation("op", kind)
            decision = R.may_retry_via_other_transport(
                op, R.CommandOutcome.UNCERTAIN)
            self.assertFalse(decision.allowed, kind)
            self.assertTrue(decision.requires_readback, kind)

    def test_uncertain_idempotent_absolute_may_retry(self):
        decision = R.may_retry_via_other_transport(
            POWER_ON, R.CommandOutcome.UNCERTAIN)
        self.assertTrue(decision.allowed)

    def test_not_sent_and_rejected_may_retry_confirmed_may_not(self):
        self.assertTrue(R.may_retry_via_other_transport(
            TOGGLE, R.CommandOutcome.DEFINITELY_NOT_SENT).allowed)
        self.assertTrue(R.may_retry_via_other_transport(
            TOGGLE, R.CommandOutcome.REJECTED).allowed)
        self.assertFalse(R.may_retry_via_other_transport(
            POWER_ON, R.CommandOutcome.CONFIRMED_APPLIED).allowed)

    def test_non_idempotent_kind_cannot_be_declared_idempotent(self):
        op = R.Operation("start", R.CommandKind.APPLIANCE_START, idempotent=True)
        self.assertFalse(op.is_idempotent)


class StateMergeTests(unittest.TestCase):
    def test_stale_cloud_poll_does_not_overwrite_newer_local(self):
        local = R.StateObservation(True, 200.0, Route.LAN, confirmed=True)
        stale_cloud = R.StateObservation(False, 150.0, Route.CLOUD)
        result = R.merge_state(local, stale_cloud)
        self.assertFalse(result.accepted_incoming)
        self.assertIs(result.observation.value, True)
        self.assertIn("Stale Cloud", result.reason)

    def test_newer_state_wins_and_equal_age_does_not_flap(self):
        current = R.StateObservation(10, 100.0, Route.CLOUD)
        newer = R.StateObservation(20, 101.0, Route.CLOUD)
        self.assertTrue(R.merge_state(current, newer).accepted_incoming)
        equal = R.StateObservation(30, 100.0, Route.CLOUD)
        self.assertFalse(R.merge_state(current, equal).accepted_incoming)
        confirmed = R.StateObservation(40, 100.0, Route.BLUETOOTH, confirmed=True)
        self.assertTrue(R.merge_state(current, confirmed).accepted_incoming)

    def test_merge_dict_per_key(self):
        current = {"power": R.StateObservation(True, 200.0, Route.LAN, confirmed=True)}
        incoming = {
            "power": R.StateObservation(False, 100.0, Route.CLOUD),
            "brightness": R.StateObservation(50, 100.0, Route.CLOUD),
        }
        merged, results = R.merge_state_dict(current, incoming)
        self.assertIs(merged["power"].value, True)
        self.assertEqual(merged["brightness"].value, 50)
        self.assertFalse(results["power"].accepted_incoming)
        self.assertTrue(results["brightness"].accepted_incoming)


class IdentityTests(unittest.TestCase):
    def test_same_source_same_id(self):
        a = R.DeviceIdentity("bluetooth", "AA:BB:CC:DD:EE:FF")
        b = R.DeviceIdentity("bluetooth", "aabbccddeeff")
        self.assertTrue(R.same_device(a, b).same_device)
        c = R.DeviceIdentity("bluetooth", "11:22:33:44:55:66")
        self.assertFalse(R.same_device(a, c).same_device)

    def test_lookalike_ids_across_sources_not_merged(self):
        ble = R.DeviceIdentity("bluetooth", "AA:BB:CC:DD:EE:FF", sku="H6008")
        cloud = R.DeviceIdentity("cloud", "AA:BB:CC:DD:EE:FF", sku="H6008")
        decision = R.same_device(ble, cloud)
        self.assertFalse(decision.same_device)
        self.assertIn("not proven interchangeable", decision.reason)
        lan = R.DeviceIdentity("lan", "AABBCCDDEEFF", sku="H6008", name="Lamp")
        ble_named = R.DeviceIdentity("bluetooth", "AA:BB:CC:DD:EE:FF",
                                     sku="H6008", name="Lamp")
        self.assertFalse(R.same_device(ble_named, lan).same_device)

    def test_verified_id_and_explicit_mapping_merge(self):
        ble = R.DeviceIdentity("bluetooth", "AA:BB:CC:DD:EE:FF",
                               verified_id="serial-123")
        cloud = R.DeviceIdentity("cloud", "cloud-xyz", verified_id="SERIAL123")
        decision = R.same_device(ble, cloud)
        self.assertTrue(decision.same_device)
        self.assertTrue(decision.verified)
        other = R.DeviceIdentity("cloud", "cloud-xyz", verified_id="serial-999")
        self.assertFalse(R.same_device(ble, other).same_device)
        mapped = R.same_device(
            R.DeviceIdentity("lan", "lan-1"),
            R.DeviceIdentity("cloud", "cloud-1"),
            explicit_mappings=[[("lan", "lan-1"), ("cloud", "cloud-1")]],
        )
        self.assertTrue(mapped.same_device)
        self.assertTrue(mapped.verified)

    def test_sku_and_name_alone_never_merge(self):
        a = R.DeviceIdentity("lan", "lan-1", sku="H6008", name="Lamp")
        b = R.DeviceIdentity("cloud", "cloud-1", sku="H6008", name="Lamp")
        self.assertFalse(R.same_device(a, b).same_device)


class SentUnconfirmedTests(unittest.TestCase):
    """R3/R7 pure-routing rules."""

    def test_sent_unconfirmed_retry_safety(self):
        self.assertTrue(R.may_retry_via_other_transport(
            POWER_ON, R.CommandOutcome.SENT_UNCONFIRMED).allowed)
        decision = R.may_retry_via_other_transport(
            R.Operation("start", R.CommandKind.APPLIANCE_START),
            R.CommandOutcome.SENT_UNCONFIRMED)
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_readback)

    def test_classify_exception_type_text_never_not_sent(self):
        class PlugAuthenticationError(Exception):
            pass

        for err in (
            ValueError("x"), TypeError("x"), KeyError("x"),
            Exception("unreachable"), Exception("not sent"),
            PlugAuthenticationError("auth"),
        ):
            self.assertIs(
                R.classify_exception(err), R.CommandOutcome.UNCERTAIN, err)
        self.assertIs(
            R.classify_exception(R.PreSendError("preflight")),
            R.CommandOutcome.DEFINITELY_NOT_SENT)
        self.assertIs(
            R.classify_exception(ValueError("x"), dispatched=False),
            R.CommandOutcome.DEFINITELY_NOT_SENT)

    def test_expectation_merge_rules(self):
        confirmed = R.StateObservation(
            True, 200.0, Route.LAN, confirmed=True)
        expectation = R.StateObservation(
            False, 210.0, Route.CLOUD, expectation=True)
        # Newer command expectation replaces, labelled unconfirmed.
        result = R.merge_state(
            confirmed, expectation, confirmed_protection_seconds=120.0)
        self.assertTrue(result.accepted_incoming)
        self.assertFalse(result.observation.confirmed)
        self.assertTrue(result.observation.expectation)
        # Stale cloud poll inside the window cannot undo it.
        stale_poll = R.StateObservation(True, 220.0, Route.CLOUD)
        result = R.merge_state(
            expectation, stale_poll, confirmed_protection_seconds=120.0)
        self.assertFalse(result.accepted_incoming)
        self.assertIs(result.observation.value, False)
        # A local report contradicting the expectation reconciles.
        report = R.StateObservation(True, 230.0, Route.LAN)
        result = R.merge_state(
            expectation, report, confirmed_protection_seconds=120.0)
        self.assertTrue(result.accepted_incoming)
        # Stale cloud never overwrites newer confirmed local.
        stale = R.StateObservation(False, 150.0, Route.CLOUD)
        result = R.merge_state(
            confirmed, stale, confirmed_protection_seconds=120.0)
        self.assertFalse(result.accepted_incoming)


class WiringTests(unittest.TestCase):
    """Source-level checks that the preference is actually wired in."""

    @classmethod
    def setUpClass(cls):
        cls.const = (PKG / "const.py").read_text()
        cls.flow = (PKG / "config_flow.py").read_text()
        cls.coord = (PKG / "cloud_coordinator.py").read_text()
        cls.diag = (PKG / "diagnostics.py").read_text()

    def test_const_values_match_routing_enum(self):
        self.assertIn('CONF_CONNECTION_PREFERENCE = "connection_preference"', self.const)
        for pref in Pref:
            self.assertIn(f'= "{pref.value}"', self.const)

    def test_options_flow_stores_preference(self):
        self.assertIn("CONF_CONNECTION_PREFERENCE", self.flow)
        self.assertIn("_connection_preference_field", self.flow)
        self.assertIn("CONNECTION_PREFERENCE_AUTOMATIC", self.flow)

    def test_cloud_coordinator_respects_local_only_and_cloud_only(self):
        self.assertIn("connection_preference", self.coord)
        self.assertIn("Local only: cloud device control is prohibited", self.coord)
        self.assertIn("HomeAssistantError", self.coord)
        self.assertIn("effective_cloud_fallback", self.coord)
        self.assertIn("merge_state", self.coord)
        self.assertIn("routing_diagnostics", self.coord)

    def test_diagnostics_reports_routing(self):
        self.assertIn("_routing_diagnostics", self.diag)
        self.assertIn('"routing"', self.diag)

    def test_strings_have_preference(self):
        for name in ("strings.json", "translations/en.json"):
            data = json.loads((PKG / name).read_text())
            self.assertIn(
                "connection_preference",
                data["options"]["step"]["init"]["data"],
            )
            self.assertIn(
                "connection_preference",
                data["config"]["step"]["cloud"]["data"],
            )

    def test_no_unique_id_changes_in_wiring(self):
        # Routing wiring must not rename entities/devices.
        for source in (self.flow, self.coord):
            self.assertNotIn("unique_id=f\"routing", source)
        self.assertIn('identifiers={(DOMAIN, f"cloud:{device.device}")}', self.coord)


if __name__ == "__main__":
    unittest.main()
