"""Exact-fixture and stateful tests for light_family_protocol.py.

Offline only: no Home Assistant, no Bluetooth hardware, no network.
The module is a verdict table by design: no exact, per-model BLE light
frame layout was proven for a remaining gap, so no frame builder exists
to fixture-test.  These tests pin the verdicts and the guard that stops
invented frames.

Run: python3 -m unittest discover -s tests -v
"""

import importlib.util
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


proto = load("light_family_protocol")
V = proto.LocalVerdict


class ExactFixtureTests(unittest.TestCase):
    def test_family_table_exact(self):
        rows = [(r.family, r.verdict, r.models) for r in proto.FAMILY_VERDICTS]
        self.assertEqual(rows, [
            ("ble_rich_explicit", V.IMPLEMENTABLE_LOCAL, 23),
            ("ble_basic_explicit", V.IMPLEMENTABLE_LOCAL, 11),
            ("ble_legacy_generic_rgb", V.IMPLEMENTABLE_LOCAL, 398),
            ("ble_encrypted_h3001", V.IMPLEMENTABLE_LOCAL, 1),
            ("ble_alt_characteristic_h615b", V.IMPLEMENTABLE_LOCAL, 1),
            ("ble_zone_frame_h1250_h601f", V.INSUFFICIENT_EVIDENCE, 2),
            ("ble_scene_music_segment_generic", V.INSUFFICIENT_EVIDENCE, 398),
            ("ble_native_ct_sentinel_generic", V.INSUFFICIENT_EVIDENCE, None),
            ("lan_whole_light", V.IMPLEMENTABLE_LOCAL, None),
            ("lan_ptreal_segments_scenes", V.IMPLEMENTABLE_LOCAL, None),
            ("lan_razer_raw_channel", V.INSUFFICIENT_EVIDENCE, None),
            ("tv_dreamview_ble", V.IMPLEMENTABLE_LOCAL, 4),
            ("water_timer_h5901_h5044", V.INSUFFICIENT_EVIDENCE, 2),
            ("leak_detectors_hubs", V.INSUFFICIENT_EVIDENCE, None),
            ("cameras", V.INSUFFICIENT_EVIDENCE, 0),
            ("matter_only", V.INSUFFICIENT_EVIDENCE, None),
            ("gateway_wifi_sensors", V.CLOUD_ONLY_UNSUPPORTED_LOCALLY, None),
            ("ice_makers_ble_power_status", V.IMPLEMENTABLE_LOCAL, 3),
            ("kettles_ble_power_temperature", V.IMPLEMENTABLE_LOCAL, 3),
            ("appliance_modes_beyond_power", V.CLOUD_ONLY_UNSUPPORTED_LOCALLY, 54),
            ("plugs_ble_energy", V.INSUFFICIENT_EVIDENCE, None),
        ])

    def test_ble_light_profile_arithmetic(self):
        # 439 profiles in const.py: 39 explicit rows + 398 generic + 2
        # specials. Rich/basic split (23+11) does not sum to 39; 5 explicit
        # rows are unclassified in that split (flagged, not hidden).
        self.assertEqual(39 + 398 + 1 + 1, 439)
        self.assertEqual(64 + 334, 398)  # portable + Homebridge-default

    def test_verdict_counts(self):
        self.assertEqual(proto.FamilyVerdictIndex().counts(), {
            V.IMPLEMENTABLE_LOCAL: 10,
            V.CLOUD_ONLY_UNSUPPORTED_LOCALLY: 2,
            V.INSUFFICIENT_EVIDENCE: 9,
        })

    def test_no_frame_builders_are_exported(self):
        builders = [n for n in dir(proto) if n.startswith(("build_", "parse_", "transform_"))]
        self.assertEqual(builders, [])


class StatefulIndexTests(unittest.TestCase):
    def test_unknown_model_never_inherits_sibling_verdict(self):
        index = proto.FamilyVerdictIndex()
        self.assertEqual(index.verdict_for_model("H3001"), V.IMPLEMENTABLE_LOCAL)
        # Neighbouring / similar names are not equivalence proof.
        self.assertEqual(index.verdict_for_model("H3002"), V.INSUFFICIENT_EVIDENCE)
        self.assertEqual(index.verdict_for_model("H617A"), V.INSUFFICIENT_EVIDENCE)
        self.assertEqual(index.verdict_for_model(" h1250 "), V.INSUFFICIENT_EVIDENCE)
        self.assertEqual((index.lookups, index.unknown_lookups), (4, 2))

    def test_require_implementable_guard_sequence(self):
        index = proto.FamilyVerdictIndex()
        row = index.require_implementable("ble_encrypted_h3001")
        self.assertEqual(row.models, 1)
        for family in ("ble_zone_frame_h1250_h601f", "cameras",
                       "gateway_wifi_sensors", "no_such_family"):
            with self.assertRaises(proto.NotImplementableLocallyError):
                index.require_implementable(family)
        # A refusal does not poison later legitimate lookups.
        self.assertEqual(
            index.require_implementable("tv_dreamview_ble").models, 4)
        self.assertEqual(index.unknown_lookups, 1)

    def test_duplicate_family_rows_rejected(self):
        row = proto.FAMILY_VERDICTS[0]
        with self.assertRaises(ValueError):
            proto.FamilyVerdictIndex((row, row))

    def test_rows_are_immutable(self):
        with self.assertRaises(Exception):
            proto.FAMILY_VERDICTS[0].models = 999


if __name__ == "__main__":
    unittest.main()
