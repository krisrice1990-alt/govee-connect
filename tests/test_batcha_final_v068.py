"""Final batch A blocked routes (2026-12-13).

Public text reads only; nothing third-party extracted/run.
H1880 whole-light LAN is evidenced by Govee's official WLAN
guide; R16D0/H5610/H5196/H5199/H5210 remain blocked with the
exact artifact named in blocked_routes.py.
"""

import importlib.util
import pathlib
import sys
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


_load("plug_protocol")
routes = _load("blocked_routes")
community = _load("community_family_protocol")
lan_caps = _load("lan_capabilities")
CONST_TEXT = (PKG / "const.py").read_text()


class H1880WholeLightLanTests(unittest.TestCase):
    def test_official_guide_record_no_row_needed(self):
        self.assertEqual(
            lan_caps.WHOLE_LIGHT_ONLY_LAN_RECORDS["H1880"],
            (0x07, 0, (2000, 9000)),
        )
        profile = lan_caps.resolve_lan_capabilities("H1880", None, {})
        self.assertTrue(profile.supports_rgb)
        self.assertTrue(profile.supports_color_temp)
        self.assertTrue(profile.supports_brightness)
        self.assertFalse(profile.supports_scenes)
        self.assertEqual(profile.segment_count, 0)
        self.assertEqual(
            (profile.min_color_temp_kelvin,
             profile.max_color_temp_kelvin),
            (2000, 9000),
        )
        self.assertEqual(
            profile.source,
            lan_caps.LAN_CAPABILITY_SOURCE_OFFICIAL_WLAN_GUIDE,
        )
        self.assertTrue(profile.is_known_model)

    def test_installed_row_cannot_add_scenes_or_segments(self):
        installed = SimpleNamespace(
            features=0x1F, segments_count=3,
            temperature_range=(2000, 9000),
        )
        profile = lan_caps.resolve_lan_capabilities(
            "h1880", installed, {})
        self.assertFalse(profile.supports_scenes)
        self.assertEqual(profile.segment_count, 0)
        self.assertTrue(profile.supports_rgb)

    def test_no_ble_profile_or_alias_invented(self):
        self.assertNotIn('"H1880": ModelProfile', CONST_TEXT)
        self.assertNotIn('"H1880": (0x', CONST_TEXT)
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H1880")
        record = routes.BLOCKED_ROUTE_RECORDS["H1880"]
        self.assertFalse(record.completed)  # zones/effects blocked
        self.assertIn("official WLAN guide", record.evidenced)
        self.assertIn("capture", record.next_unblocker)


class FinalBatchAStillBlockedTests(unittest.TestCase):
    def test_records_carry_final_sources_and_stay_incomplete(self):
        for model in ("R16D0", "H5610", "H5196", "H5199",
                      "H5210", "H1880"):
            record = routes.BLOCKED_ROUTE_RECORDS[model]
            # R16D0/H5610 completed batch 1; H5196/H5199 batch 2.
            wired = model in ("H5196", "H5199")
            self.assertEqual(
                record.completed,
                model in {"R16D0", "H5610", "H5196", "H5199"}, model)
            self.assertEqual(
                record.sources_checked,
                routes.SOURCES_CHECKED_INVESTIGATION_BATCH2 if wired
                else routes.SOURCES_CHECKED_BATCHA_FINAL, model)

    def test_r16d0_no_alias(self):
        # Own pact-gated profile since investigation batch 1;
        # still no LAN row and no H6076 alias.
        self.assertIn('MODEL_PROFILES["R16D0"]', CONST_TEXT)
        self.assertNotIn('"R16D0": (0x', CONST_TEXT)
        self.assertNotIn(
            "R16D0", lan_caps.WHOLE_LIGHT_ONLY_LAN_RECORDS)
        record = routes.BLOCKED_ROUTE_RECORDS["R16D0"]
        self.assertTrue(record.completed)
        self.assertIn("scene catalogue", record.missing_caller)

    def test_meat_and_thermo_layouts_not_invented(self):
        for model in ("H5610", "H5196", "H5199", "H5210"):
            self.assertNotIn(f'"{model}": ModelProfile', CONST_TEXT)
        self.assertTrue(
            routes.BLOCKED_ROUTE_RECORDS["H5610"].completed)
        self.assertIn(
            "hardware acceptance",
            routes.BLOCKED_ROUTE_RECORDS["H5196"].next_unblocker)
        self.assertIn(
            "capture",
            routes.BLOCKED_ROUTE_RECORDS["H5210"].next_unblocker)


if __name__ == "__main__":
    unittest.main()
