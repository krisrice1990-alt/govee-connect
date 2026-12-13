"""Queue-B (91650c5): gateway qualification + precise blockers.

New behaviour: every gateway info dispatch and coordinator snapshot
carries traced_pairing vs enumerated_unqualified_pairing, so an
H5109 enumerated on H5043 (or H5310 on H5042/H5044) is never
silently upgraded to traced-caller evidence.  The 49 unmatched
omitted SKUs each carry a category + single unblocking artifact.
Scope families with no evidenced local route stay refused/labelled
exactly as before (no invented protocol, no cloud substitution).
"""

from __future__ import annotations

import importlib
import unittest

try:
    from tests import test_gateway_acquisition_v068 as gwtest
    from tests import test_omitted_triage_v068 as omitted_test
except ImportError:
    import test_gateway_acquisition_v068 as gwtest  # type: ignore[no-redef]
    import test_omitted_triage_v068 as omitted_test  # type: ignore[no-redef]

gw = gwtest.gw
_frame = gwtest._frame
const = omitted_test.const
PKG = gwtest.PKG_NAME
blocked = importlib.import_module(f"{PKG}.blocked_routes")
omitted = importlib.import_module(f"{PKG}.omitted_investigation")
matter = importlib.import_module(f"{PKG}.matter_delegation")
lan_caps = importlib.import_module(f"{PKG}.lan_capabilities")
afp = importlib.import_module(f"{PKG}.appliance_family_protocol")


class GatewayQualificationTests(unittest.TestCase):
    def test_matrix_is_traced_pairings_only(self):
        q = gw.GATEWAY_LEAF_QUALIFICATION
        self.assertEqual(set(q["H5042"]), {1})
        self.assertEqual(set(q["H5043"]), {241, 8, 12, 13})
        self.assertEqual(set(q["H5044"]), {2, 4, 5})
        self.assertEqual(q["H5151"], {})
        for blocked_gw in ("H5040", "H5041", "R5044"):
            self.assertNotIn(blocked_gw, q)
            self.assertFalse(gw.gateway_leaf_qualified(blocked_gw, 1))

    def test_dispatch_stamps_qualification(self):
        traced = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, gwtest.h5109_pool_valid()),
            gateway_model="H5042", device_type=1)
        self.assertEqual(traced.kind, "pool")
        self.assertEqual(traced.qualification, "traced_pairing")
        # Same leaf enumerated on H5043: parses (leaf-type layout,
        # enumeration proves binding) but labelled unqualified.
        unq = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, gwtest.h5109_pool_valid()),
            gateway_model="H5043", device_type=1)
        self.assertEqual(unq.kind, "pool")
        self.assertEqual(unq.qualification,
                         "enumerated_unqualified_pairing")
        status = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, gwtest.h5107_status_valid()),
            gateway_model="H5042", device_type=241)
        self.assertEqual(status.qualification,
                         "enumerated_unqualified_pairing")

    def test_warning_qualification(self):
        self.assertTrue(gw.gateway_warning_qualified("H5042", "H5109"))
        self.assertTrue(gw.gateway_warning_qualified("H5043", "H5107"))
        self.assertFalse(gw.gateway_warning_qualified("H5043", "H5109"))
        self.assertFalse(gw.gateway_warning_qualified("H5044", "H5310"))


class Unmatched49Tests(unittest.TestCase):
    def test_every_unmatched_has_precise_blocker(self):
        self.assertEqual(len(omitted.OMITTED_UNMATCHED_49), 49)
        self.assertEqual(set(omitted.OMITTED_UNMATCHED_49_BLOCKERS),
                         set(omitted.OMITTED_UNMATCHED_49))
        for sku, (category, artifact) in (
                omitted.OMITTED_UNMATCHED_49_BLOCKERS.items()):
            self.assertTrue(category, sku)
            self.assertTrue(artifact, sku)
            self.assertNotIn(sku, const.MODEL_PROFILES, sku)
        self.assertIsNone(omitted.omitted_unmatched_blocker("H613E"))
        self.assertIn("R1250", omitted.omitted_unmatched_blocker("r1250")[1]
                      + omitted.omitted_unmatched_blocker("R1250")[0])


class ScopeBoundaryTests(unittest.TestCase):
    def test_scope_records_precise_and_sources_checked(self):
        self.assertTrue(any("queue-B 91650c5" in s
                            for s in blocked.SOURCES_CHECKED_QUEUEB_91650C5))
        for sku in blocked.QUEUEB_SCOPE:
            if sku in ("H5109", "H5310", "R6842", "H3010", "H3011",
                       "H3012", "H3013", "H7106", "H7112", "H7149"):
                continue  # wired subset / gateway-mediated, see below
            record = blocked.BLOCKED_ROUTE_RECORDS.get(sku)
            self.assertIsNotNone(record, sku)
            self.assertFalse(record.completed, sku)
            self.assertTrue(record.next_unblocker, sku)

    def test_no_invented_local_routes(self):
        for sku in ("H5040", "H5041", "R5044", "H5054", "H5023",
                    "H5024", "H5026", "H5081", "H5210", "H5192",
                    "H5194", "H613G", "H6192", "H601F"):
            self.assertNotIn(sku, const.MODEL_PROFILES, sku)
        # H601F local = Matter delegation only; H5081 not Matter.
        self.assertTrue(matter.matter_delegation_decision(
            "H601F").matter_only_local)
        self.assertFalse(matter.matter_delegation_decision(
            "H5081").matter_only_local)

    def test_partial_subsets_stay_partial(self):
        r6842 = const.MODEL_PROFILES["R6842"]
        self.assertFalse(r6842.supports_color_temperature)
        for sku in ("H3010", "H3011", "H3012", "H3013"):
            profile = const.MODEL_PROFILES[sku]
            self.assertEqual(profile.command_operations,
                             frozenset({"power", "brightness"}), sku)
            self.assertFalse(profile.supports_rgb, sku)
        # H1250/H1880 LAN whole-light only: no segments/zones.
        for sku in ("H1250", "H1880"):
            caps = lan_caps.resolve_lan_capabilities(sku, None, {})
            self.assertEqual(caps.segment_count, 0, sku)
        # Appliance beyond-power stays insufficient except H7149 rhythm.
        fams = {m: f for f in afp.FAMILIES for m in f.models}
        self.assertEqual(fams["H7106"].capabilities, ())
        self.assertEqual(fams["H7112"].capabilities, ())
        self.assertEqual(fams["H7149"].capabilities,
                         ("mode_rhythm_write_only",))


if __name__ == "__main__":
    unittest.main()
