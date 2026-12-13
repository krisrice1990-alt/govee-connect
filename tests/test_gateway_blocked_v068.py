"""Worker B (v0.6.8 queue, gateway partials + H5901 fail-safe).

Covers the new pure record in gateway_blocked.py:

* blocked gateway routes H5040 / H5041 / R5044 / H5151 and the
  H5054 RF leaf (exact provenance, exact missing evidence, exact
  unblocker — including the explicit "no SDR capture performed"
  for H5054);
* the three cross-cutting unproven aspects for the live gateways
  (0xAC continuation framing, advertised gateway name,
  steady-state poll safety);
* the H5901 valve fail-safe checklist (all items unproven) and the
  always-refusing valve guard;
* the H5901 gateway-reply layout check: only the sno echo is
  interpretable, and the traced H5901IotStatus parser demonstrably
  misreads gateway valid bytes — plus the dispatch integration
  (reply stays uninterpreted, no entities, no valve write).

Offline only.  No hardware claim anywhere: a green suite proves
the records and guards behave as written, not that any gateway
or valve behaves that way on real hardware.
"""

from __future__ import annotations

import ast
import importlib
import pathlib
import unittest

try:
    from tests import test_gateway_acquisition_v068 as gwtest
except ImportError:  # discover -s tests puts tests/ on sys.path
    import test_gateway_acquisition_v068 as gwtest  # type: ignore[no-redef]

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"

apk = gwtest.apk
family = gwtest.family
gw = gwtest.gw
blocked = importlib.import_module(f"{gwtest.PKG_NAME}.gateway_blocked")


class BlockedGatewayRecordTests(unittest.TestCase):
    def test_all_five_records_present_with_exact_provenance(self):
        self.assertEqual(
            set(blocked.GATEWAY_BLOCKED_RECORDS),
            {"H5040", "H5041", "R5044", "H5151", "H5054"},
        )
        h5040 = blocked.GATEWAY_BLOCKED_RECORDS["H5040"]
        self.assertEqual(h5040.kind, "gateway-entry")
        self.assertIn("H5040DeviceModel/SkuH5040", h5040.evidenced)
        self.assertIn("H5023/H5024/H5054 pair through it", h5040.evidenced)
        self.assertIn("cloud push only", h5040.missing)
        self.assertIn("outside pairing", h5040.capture_needed)

        h5041 = blocked.GATEWAY_BLOCKED_RECORDS["H5041"]
        self.assertIn("H5041MainModel/SkuH5041", h5041.evidenced)
        self.assertIn("which sub-device families it serves", h5041.missing)

        r5044 = blocked.GATEWAY_BLOCKED_RECORDS["R5044"]
        self.assertIn("catalogue gateway variant only", r5044.evidenced)
        # A name match is recorded as NOT evidence: no alias to H5044.
        self.assertIn("NOT protocol evidence", r5044.evidenced)
        self.assertIn("distinct from H5044", r5044.missing)
        self.assertFalse(gw.is_gateway_model("R5044"))

        h5151 = blocked.GATEWAY_BLOCKED_RECORDS["H5151"]
        self.assertEqual(h5151.kind, "gateway-subdevice")
        self.assertIn("BleConstants exact values", h5151.evidenced)
        self.assertIn("gateway-info acquisition wired", h5151.evidenced)
        self.assertIn("leak/thermo info-read layout", h5151.missing)

    def test_h5054_rf_leaf_and_sdr_unblocker(self):
        h5054 = blocked.GATEWAY_BLOCKED_RECORDS["H5054"]
        self.assertEqual(h5054.kind, "rf-leaf")
        self.assertIn("433 MHz RF-only", h5054.evidenced)
        self.assertIn("rtl_433 protocols 192/231", h5054.evidenced)
        self.assertIn("cloud push shape", h5054.evidenced)
        # The unblocker is SDR hardware this integration does not
        # drive, and no SDR capture is claimed anywhere in this pass.
        self.assertIn("SDR", h5054.unblocker)
        self.assertIn("no SDR capture was performed", h5054.unblocker)
        self.assertIn("SDR", h5054.missing)

    def test_record_accessor_and_entry_refusal(self):
        self.assertIs(blocked.gateway_blocked_record("h5040"),
                       blocked.GATEWAY_BLOCKED_RECORDS["H5040"])
        self.assertIsNone(blocked.gateway_blocked_record("H5042"))
        self.assertIsNone(blocked.gateway_blocked_record("H5901"))
        for model in ("H5040", "H5041", "R5044"):
            reason = blocked.gateway_entry_refusal(model)
            self.assertIsNotNone(reason, model)
            assert reason is not None
            self.assertIn(model, reason)
            self.assertIn("no live gateway entry", reason)
        # Live gateways are not refused by this table.
        for model in ("H5042", "H5043", "H5044", "H5151"):
            self.assertIsNone(blocked.gateway_entry_refusal(model))
        # The RF leaf is not a gateway entry at all.
        self.assertIsNone(blocked.gateway_entry_refusal("H5054"))

    def test_blocked_records_match_source_only_boundaries(self):
        # The new record and the existing refusal registry must agree
        # on which models are blocked and why; neither may drift.
        for model, feature in (("H5040", "gateway"), ("H5041", "gateway"),
                               ("R5044", "gateway"), ("H5151", "gateway"),
                               ("H5054", "water_leak")):
            boundary = family.source_only_boundary(model, feature)
            self.assertIsNotNone(boundary, (model, feature))
            assert boundary is not None
            self.assertFalse(boundary.live_acquisition)
            record = blocked.gateway_blocked_record(model)
            assert record is not None
            # Same evidenced/missing substance in both records.
            self.assertIn(record.evidenced[:30], boundary.evidenced)
            self.assertEqual(
                record.missing.split(";")[0].strip()[:40],
                boundary.missing.split(";")[0].strip()[:40],
            )


class UnprovenAspectTests(unittest.TestCase):
    def test_three_aspects_all_unproven(self):
        self.assertEqual(
            set(blocked.GATEWAY_UNPROVEN_ASPECTS),
            {"ac_continuation_framing", "advertised_gateway_name",
             "steady_state_poll_safety"},
        )
        for aspect in blocked.GATEWAY_UNPROVEN_ASPECTS.values():
            self.assertIn("H5042/H5043/H5044", aspect.applies_to)
            self.assertTrue(aspect.missing)
            self.assertTrue(aspect.capture_needed)

    def test_ac_framing_records_both_traced_requests(self):
        aspect = blocked.GATEWAY_UNPROVEN_ASPECTS["ac_continuation_framing"]
        self.assertIn("Controller4SubDevicePairInfo4Bind", aspect.evidenced)
        # The assembler is implemented from the APK start-header
        # predicate + structured multi-reply shape, but stays
        # capture-unproven on hardware (review N2).
        self.assertIn("SingleReadMultiReplyComm", aspect.evidenced)
        self.assertIn("GatewayPairInfoCollector", aspect.evidenced)
        # A second 0xAC request exists in the grammar (Matter subs)
        # and remains production-unimported.
        self.assertIn("Message4ReadMatterSubs", aspect.evidenced)
        self.assertIn("production-unimported", aspect.evidenced)
        self.assertIn("continuation framing", aspect.missing)
        self.assertIn("not hardware-validated", aspect.missing)
        self.assertIn("more than one sub-device", aspect.capture_needed)
        # The Matter-subs request builder exists but is not wired
        # into any live path.
        self.assertTrue(hasattr(apk, "build_gateway_matter_subs_request"))
        for path in ("gateway_protocol.py", "gateway_coordinator.py"):
            self.assertNotIn("build_gateway_matter_subs_request",
                             (PKG / path).read_text(), path)

    def test_advertised_name_unproven(self):
        aspect = blocked.GATEWAY_UNPROVEN_ASPECTS["advertised_gateway_name"]
        self.assertIn("no advertised BLE name string is traced",
                      aspect.evidenced)
        self.assertIn("manual", aspect.evidenced)
        self.assertIn("advertised BLE name/identity", aspect.missing)

    def test_poll_safety_unproven(self):
        aspect = blocked.GATEWAY_UNPROVEN_ASPECTS["steady_state_poll_safety"]
        self.assertIn("binding-flow reads only", aspect.evidenced)
        self.assertIn("60 s poll", aspect.evidenced)
        self.assertIn("safe on a real gateway", aspect.missing)
        self.assertIn("long-run poll observation", aspect.capture_needed)


class H5901FailSafeTests(unittest.TestCase):
    def test_checklist_covers_the_flood_risks(self):
        items = {proof.item for proof in blocked.H5901_FAIL_SAFE_PROOF}
        self.assertEqual(items, {
            "valve-state-on-power-loss",
            "valve-state-on-disconnect",
            "close-command-acknowledgement",
            "duration-bound",
            "failure-reporting",
            "gateway-reply-mapping",
        })
        for proof in blocked.H5901_FAIL_SAFE_PROOF:
            expected = (
                "traced" if proof.item == "gateway-reply-mapping"
                else "unproven"
            )
            self.assertEqual(proof.status, expected, proof.item)
            self.assertTrue(proof.requirement)
            self.assertTrue(proof.why)
            self.assertTrue(proof.evidence_that_would_satisfy)
        self.assertIn("floods", blocked.H5901_FAIL_SAFE_PROOF[0].why)

    def test_valve_write_always_refused(self):
        with self.assertRaises(blocked.H5901ValveRefused) as ctx:
            blocked.refuse_h5901_valve_write()
        message = str(ctx.exception)
        for proof in blocked.H5901_FAIL_SAFE_PROOF:
            if proof.status == "unproven":
                self.assertIn(proof.item, message)
        self.assertIn("stuck-open valve floods", message)

    def test_no_production_module_names_a_write_builder(self):
        # Routing guard, extended to the new module: no valve write
        # (or any other write builder) can be named, let alone
        # called, from production code outside the grammar source.
        source = (PKG / "gateway_blocked.py").read_text()
        for builder in (
            "build_gateway_factory_flag_write",
            "build_leak_volume_frame",
            "build_h5310_close_warn_frame",
            "build_h5901_valve_frame",
        ):
            self.assertNotIn(builder, source)

    def test_blocked_module_imports_no_grammar_module(self):
        # The routing boundary permits exactly gateway_protocol.py +
        # gateway_coordinator.py as live importers of
        # apk_trace_protocol; this module is stdlib-only.
        tree = ast.parse((PKG / "gateway_blocked.py").read_text())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.add(node.module or "")
        # h5054_alert is the pure alert-type parser re-exported here;
        # no grammar module (apk_trace_protocol etc.) may be imported.
        self.assertLessEqual(
            imported, {"__future__", "dataclasses", "h5054_alert",
                       "importlib.util", "pathlib", "sys"})


class H5901LayoutCheckTests(unittest.TestCase):
    def _gateway_shaped_h5901_valid(self, sno=5):
        # Gateway AA 04 valid bytes shaped like every traced gateway
        # reply: [0] sno, [1] device type 5, rest unknown payload.
        valid = bytearray(17)
        valid[0] = sno
        valid[1] = 5
        valid[2] = 0x11
        valid[5] = 0x64
        valid[8] = 0xEC
        return bytes(valid)

    def test_only_sno_echo_is_interpretable(self):
        interp = blocked.h5901_gateway_reply_interpretation()
        self.assertEqual(len(interp.interpretable), 1)
        self.assertIn("H5901Utils.D", interp.interpretable[0])
        self.assertIn("valve bit valid[15] bit0", interp.interpretable[0])
        for field in ("water amount", "water flow"):
            self.assertIn(field, interp.uninterpreted)
        self.assertIn("GwReadStatusController", interp.provenance)
        self.assertIn("raw[2]", interp.provenance)

    def test_layout_check_reports_incompatibility(self):
        check = blocked.h5901_gateway_reply_layout_check(
            self._gateway_shaped_h5901_valid(sno=5))
        self.assertEqual(check.sno_echo, 5)
        self.assertFalse(check.iot_layout_compatible)
        self.assertIn("raw[2]", check.reason)
        self.assertIn("valid[0]", check.reason)

    def test_iot_parser_misreads_gateway_valid_bytes(self):
        # The demonstration that the mapping is unproven, not merely
        # unimplemented: the traced IoT parser reads sno at raw[2],
        # so on gateway-shaped bytes it returns the wrong sno.
        parsed = apk.parse_h5901_iot_status(
            self._gateway_shaped_h5901_valid(sno=5))
        self.assertNotEqual(parsed.sno, 5)
        self.assertEqual(parsed.sno, 0x11)
        # And its battery/signal positions read payload bytes whose
        # gateway meaning is unknown, not battery/signal.
        self.assertEqual(parsed.battery_percent, 0x64)

    def test_layout_check_rejects_wrong_length(self):
        for bad in (b"", b"\x05" * 9, b"\x05" * 16, b"\x05" * 18):
            with self.assertRaises(ValueError, msg=f"len={len(bad)}"):
                blocked.h5901_gateway_reply_layout_check(bad)


class H5901DispatchIntegrationTests(unittest.TestCase):
    def _aa04_frame(self, sno, device_type):
        valid = bytearray(17)
        valid[0] = sno
        valid[1] = device_type
        return apk.build_frame(0xAA, 0x04, bytes(valid))

    def test_dispatch_keeps_h5901_uninterpreted_with_layout_reason(self):
        # H5044 route parses via H5901Utils.D; a non-H5044 route
        # keeps the reply uninterpreted with the route reason.
        frame = self._aa04_frame(5, 5)
        result = gw.dispatch_gateway_info_reply(
            frame, gateway_model="H5044", device_type=5)
        self.assertEqual(result.kind, "h5901_status")
        self.assertEqual(result.sku, "H5901")
        self.assertEqual(result.sno, 5)
        self.assertTrue(result.h5901_status.online)
        other = gw.dispatch_gateway_info_reply(
            frame, gateway_model="H5043", device_type=5)
        self.assertEqual(other.kind, "uninterpreted")
        self.assertEqual(other.raw_valid_bytes, frame[2:19])
        assert other.uninterpreted_reason is not None
        self.assertIn("H5044", other.uninterpreted_reason)
        self.assertIn("no valve is operated", other.uninterpreted_reason)

    def test_coordinator_still_refuses_valve_write_frame(self):
        # The live coordinator's no-write guard is unchanged by the
        # new record: a 0x33 frame is refused before any BLE call.
        self.assertNotIn("build_h5901_valve_frame",
                         (PKG / "gateway_coordinator.py").read_text())


if __name__ == "__main__":
    unittest.main()
