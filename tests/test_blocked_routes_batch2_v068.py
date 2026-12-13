"""Batch 2 reassessment: pure-grammar 6 + routes (2026-12-13).

Uncle 5b22814 files and local inputs were re-read text-only; they
contain no new caller/serializer/session/capture evidence for
these models (Brady-Woods spec/devices.yaml is not in local inputs
or the uncle set, so R16D0's grammar row is still unread), and the
hippo tree contains none of them.  Nothing became implementable,
so these tests pin the unified blocked records in
``blocked_routes.py``: every model present, ``completed`` False,
exact missing caller/serializer/session/capture named, sources
checked recorded, and consistency with the per-area registries
(gateway_blocked, sensor source-only boundaries, community
REFUSALS).  Blocked is not completed; the H5901 valve is never
operated (fail-safe checklist only).
"""

from __future__ import annotations

import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


_load("plug_protocol")  # community_family_protocol's fallback import
routes = _load("blocked_routes")
gateway_blocked = _load("gateway_blocked")
sensor_family = _load("sensor_family_protocol")
community = _load("community_family_protocol")

EXPECTED = {
    "H5040", "H5041", "H5151", "R5044", "H5901", "H601F",
    "H5192", "H5194", "H5196", "H5199", "H5610",
    "R16D0", "H5210", "H1880", "H5081", "H1250", "H5129",
    # Batch B b8061b6: RF leaves/H5026 were boundary-only, now in
    # the unified registry with single-artifact unblockers.
    "H5023", "H5024", "H5026", "H5054",
    # Batch C b8061b6 remainder records.
    "H1162", "H5089", "H60B0", "CATALOGUE_BASIC_374",
}


class BlockedRouteRegistryTests(unittest.TestCase):
    def test_exactly_the_reassessed_models(self):
        self.assertEqual(set(routes.BLOCKED_ROUTE_RECORDS), EXPECTED)
        self.assertEqual(
            set(routes.PURE_GRAMMAR_SIX),
            {"H5040", "H5041", "H5151", "R5044", "H5901", "H601F"},
        )
        for model in routes.PURE_GRAMMAR_SIX:
            self.assertEqual(
                routes.BLOCKED_ROUTE_RECORDS[model].bucket,
                "PURE_GRAMMAR_ONLY",
            )

    def test_blocked_is_not_completed_and_fields_are_exact(self):
        for model, record in routes.BLOCKED_ROUTE_RECORDS.items():
            with self.subTest(model=model):
                self.assertFalse(record.completed)
                self.assertEqual(record.model, model)
                for field in (
                    record.evidenced, record.missing_caller,
                    record.missing_serializer, record.missing_session,
                    record.missing_capture, record.next_unblocker,
                ):
                    self.assertTrue(field.strip(), model)
                # Batch A models carry the extended source list.
                self.assertIn(
                    record.sources_checked,
                    (routes.SOURCES_CHECKED_BATCH2,
                     routes.SOURCES_CHECKED_BATCHA,
                     routes.SOURCES_CHECKED_BATCHA_FINAL,
                     routes.SOURCES_CHECKED_BATCHB_B8061B6,
                     routes.SOURCES_CHECKED_BATCHC_B8061B6),
                )

    def test_sources_checked_name_the_gaps(self):
        joined = " ".join(routes.SOURCES_CHECKED_BATCH2)
        self.assertIn("5b22814", joined)
        self.assertIn("hippo-7a9b07a", joined)
        self.assertIn("none of these models appears", joined)
        # Brady-Woods spec row was NOT available/read.
        self.assertIn("spec/devices.yaml: not present", joined)

    def test_accessor(self):
        self.assertIs(
            routes.blocked_route_record("h5610"),
            routes.BLOCKED_ROUTE_RECORDS["H5610"],
        )
        self.assertIsNone(routes.blocked_route_record("H613E"))


class ConsistencyWithPerAreaRegistriesTests(unittest.TestCase):
    def test_gateway_four_match_gateway_blocked(self):
        for model in ("H5040", "H5041", "H5151", "R5044"):
            with self.subTest(model=model):
                self.assertIn(model, gateway_blocked.GATEWAY_BLOCKED_RECORDS)
                self.assertIsNotNone(
                    gateway_blocked.gateway_entry_refusal(model)
                )
        self.assertIn(
            "NOT protocol evidence",
            routes.BLOCKED_ROUTE_RECORDS["R5044"].evidenced,
        )

    def test_sensor_boundaries_still_refuse(self):
        for model, feature in (
            ("H5192", "meat_probe"), ("H5194", "meat_probe"),
            ("H5196", "meat_probe"), ("H5199", "meat_probe"),
            ("H5610", "meat_probe"), ("H5210", "climate"),
            ("H5129", "motion"), ("H5901", "water_timer"),
        ):
            with self.subTest(model=model):
                boundary = sensor_family.source_only_boundary(model, feature)
                self.assertIsNotNone(boundary)
                self.assertFalse(boundary.live_acquisition)
                with self.assertRaises(
                    sensor_family.SourceOnlyAcquisitionError
                ):
                    sensor_family.require_live_acquisition(model, feature)

    def test_community_refusals_still_refuse(self):
        for key in (
            "H5081", "H601F", "H1880", "H5192", "H5194", "H5196",
            "H5199", "H5610", "H5210", "H1250", "H5901", "H5129_MOTION",
        ):
            with self.subTest(key=key):
                with self.assertRaises(community.InsufficientEvidenceError):
                    community.require_evidenced(key)


class SpecificRouteTests(unittest.TestCase):
    def test_h5610_layout_still_missing_no_parser_claimed(self):
        record = routes.BLOCKED_ROUTE_RECORDS["H5610"]
        self.assertIn("11.41.1-beta.17", record.evidenced)
        self.assertIn("company id", record.missing_serializer)
        self.assertIn("known probe temperatures", record.missing_capture)

    def test_r16d0_lead_only_no_alias(self):
        record = routes.BLOCKED_ROUTE_RECORDS["R16D0"]
        self.assertIn("(2,1)", record.evidenced)
        self.assertIn("devices.yaml", record.missing_caller)
        self.assertIn("no alias", record.next_unblocker)
        const_text = (PKG / "const.py").read_text()
        self.assertIn('"R16D0"', const_text)  # lead/blocked records only
        self.assertNotIn('"R16D0": (0x', const_text)  # no LAN row

    def test_h5901_fail_safe_checklist_only_never_operated(self):
        self.assertTrue(gateway_blocked.H5901_FAIL_SAFE_PROOF)
        for item in gateway_blocked.H5901_FAIL_SAFE_PROOF:
            self.assertEqual(item.status, "unproven", item.item)
        with self.assertRaises(gateway_blocked.H5901ValveRefused):
            gateway_blocked.refuse_h5901_valve_write()
        record = routes.BLOCKED_ROUTE_RECORDS["H5901"]
        self.assertIn("never operated", record.next_unblocker)

    def test_h601f_matter_only_cloud_zones_not_local(self):
        record = routes.BLOCKED_ROUTE_RECORDS["H601F"]
        self.assertIn("Matter-only", record.evidenced)
        self.assertIn("not local", record.evidenced)
        self.assertIn("Matter transport", record.missing_session)

    def test_h1250_and_h5081_not_local(self):
        self.assertIn(
            "on/off-only", routes.BLOCKED_ROUTE_RECORDS["H1250"].evidenced
        )
        self.assertIn(
            "AWS-only", routes.BLOCKED_ROUTE_RECORDS["H5081"].evidenced
        )

    def test_h5129_disputed_not_verified_climate_or_motion(self):
        record = routes.BLOCKED_ROUTE_RECORDS["H5129"]
        self.assertEqual(record.bucket, "DISPUTED_SENSOR_MAPPING")
        self.assertIn("unverified diagnostic", record.evidenced)
        self.assertIn("no motion coverage is claimed", record.next_unblocker)


if __name__ == "__main__":
    unittest.main()
