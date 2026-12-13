"""Batch B blocked routes: H5081/H601F/H1250/H1880/R16D0 (2026-12-13).

User direction: ship evidenced code labelled honestly, do not gate
on hardware proof (users report back); still invent no protocol,
frame or layout, and no alias by name-match alone.

Outcomes pinned here:
* H5081 AWS-only plug: generic Developer-API path serves it
  capability-gated (switch only when a writable powerSwitch is
  reported), labelled cloud-only, no local claim.
* H601F: cloud segmented zones main 6 / ring 0-5 implemented and
  capability-gated; local route is Matter (HA's integration),
  labelled, no LAN/BLE invented.
* H1250: whole-light LAN (RGB/Kelvin/brightness/scenes, 0x17)
  implemented from the evidenced dependency declaration; segment
  control stripped even when a table rows 17 segments; cloud dead
  toggles stay suppressed, no cloud zones.
* H1880 projector / R16D0: still blocked, exact missing artifact
  recorded, no alias/profile/LAN row registered.
"""

from __future__ import annotations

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
cloud_api = _load("cloud_api")
lan_caps = _load("lan_capabilities")
routes = _load("blocked_routes")
community = _load("community_family_protocol")
CONST_TEXT = (PKG / "const.py").read_text()
CLOUD_ENTITIES_TEXT = (PKG / "cloud_entities.py").read_text()


def _cloud_device(sku, device_type, caps):
    return cloud_api.CloudDevice(
        sku=sku, device="AA:BB", name=sku, device_type=device_type,
        capabilities=[cloud_api.Capability(type=t, instance=i) for t, i in caps],
    )


class H5081CloudOnlyTests(unittest.TestCase):
    def test_switch_only_when_power_switch_reported(self):
        device = _cloud_device("H5081", "devices.types.socket", [
            ("devices.capabilities.on_off", "powerSwitch"),
        ])
        specs = cloud_api.entity_specs(device)
        self.assertEqual(
            [(s.platform, s.instance, s.name, s.segments) for s in specs],
            [("switch", "powerSwitch", None, None)],
        )
        self.assertFalse(device.is_light)

    def test_no_capability_no_entity_never_guessed_from_sku(self):
        device = _cloud_device("H5081", "devices.types.socket", [])
        self.assertEqual(cloud_api.entity_specs(device), [])
        # Duplicated instance is ambiguous: no entity (M4).
        dup = _cloud_device("H5081", "devices.types.socket", [
            ("devices.capabilities.on_off", "powerSwitch"),
            ("devices.capabilities.on_off", "powerSwitch"),
        ])
        self.assertEqual(cloud_api.entity_specs(dup), [])

    def test_labelled_cloud_only_no_local_claim(self):
        note = cloud_api.cloud_only_route_note("h5081")
        self.assertIn("cloud-only", note)
        self.assertIn("no local", note)
        self.assertIn("govee_cloud_only_route", CLOUD_ENTITIES_TEXT)
        record = routes.BLOCKED_ROUTE_RECORDS["H5081"]
        self.assertIn("AWS-only", record.evidenced)
        self.assertIn("capability-gated", record.evidenced)
        self.assertFalse(record.completed)  # local route still blocked
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H5081")
        self.assertNotIn('"H5081"', CONST_TEXT.split("PLUG_MODELS")[1].split("\n")[0])


class H601FCloudZonesMatterTests(unittest.TestCase):
    CAPS = [
        ("devices.capabilities.on_off", "powerSwitch"),
        ("devices.capabilities.range", "brightness"),
        ("devices.capabilities.color_setting", "colorRgb"),
        ("devices.capabilities.segment_color_setting", "segmentedBrightness"),
        ("devices.capabilities.segment_color_setting", "segmentedColorRgb"),
    ]

    def test_zone_specs_exact_main6_ring0to5(self):
        specs = cloud_api.entity_specs(
            _cloud_device("H601F", "devices.types.light", self.CAPS))
        zones = [s for s in specs if s.segments is not None]
        self.assertEqual(
            [(s.platform, s.instance, s.name, s.segments) for s in zones],
            [("light", "mainLightToggle", "Main Light", (6,)),
             ("light", "backgroundLightToggle", "Background Light",
              (0, 1, 2, 3, 4, 5))],
        )

    def test_zones_require_both_segmented_caps(self):
        for caps in (self.CAPS[:3], self.CAPS[:4],
                     [c for c in self.CAPS if c[1] != "segmentedBrightness"]):
            specs = cloud_api.entity_specs(
                _cloud_device("H601F", "devices.types.light", caps))
            self.assertFalse([s for s in specs if s.segments is not None])

    def test_exact_segmented_write_values(self):
        bright = cloud_api.Capability(
            "devices.capabilities.segment_color_setting", "segmentedBrightness")
        color = cloud_api.Capability(
            "devices.capabilities.segment_color_setting", "segmentedColorRgb")
        self.assertTrue(cloud_api.segmented_write_value_ok(
            bright, {"segment": [6], "brightness": 50}))
        self.assertTrue(cloud_api.segmented_write_value_ok(
            bright, {"segment": [0, 1, 2, 3, 4, 5], "brightness": 0}))
        self.assertTrue(cloud_api.segmented_write_value_ok(
            color, {"segment": [6], "rgb": 0xFF0000}))
        for cap, bad in (
            (bright, {"segment": [7], "brightness": 101}),
            (bright, {"segment": [6, 6], "brightness": 50}),
            (color, {"segment": [6], "rgb": 0x1000000}),
            (color, {"segment": [], "rgb": 0}),
        ):
            self.assertFalse(cloud_api.segmented_write_value_ok(cap, bad), bad)

    def test_matter_labelled_no_local_route(self):
        note = cloud_api.cloud_only_route_note("H601F")
        self.assertIn("Matter", note)
        self.assertIn("no LAN/BLE", note)
        record = routes.BLOCKED_ROUTE_RECORDS["H601F"]
        self.assertIn("Matter-only", record.evidenced)
        self.assertIn("not local", record.evidenced)
        self.assertIn("implemented capability-gated", record.evidenced)
        self.assertFalse(record.completed)
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H601F")


class H1250WholeLightLanTests(unittest.TestCase):
    def _assert_whole_light(self, profile):
        self.assertTrue(profile.is_known_model)
        self.assertTrue(profile.supports_rgb)
        self.assertTrue(profile.supports_color_temp)
        self.assertTrue(profile.supports_brightness)
        self.assertTrue(profile.supports_scenes)
        self.assertEqual(profile.segment_count, 0)
        self.assertEqual(
            (profile.min_color_temp_kelvin, profile.max_color_temp_kelvin),
            (2000, 9000),
        )

    def test_recorded_row_resolves_without_installed_table(self):
        profile = lan_caps.resolve_lan_capabilities("H1250", None, {})
        self._assert_whole_light(profile)
        self.assertEqual(
            profile.source, lan_caps.LAN_CAPABILITY_SOURCE_RECORDED_WHOLE_LIGHT)
        self.assertEqual(
            lan_caps.WHOLE_LIGHT_ONLY_LAN_RECORDS["H1250"],
            (0x17, 0, (2000, 9000)),
        )

    def test_installed_segment_row_is_stripped_not_leaked(self):
        # Develop table rows 0x1F / 17 segments; zones are refused
        # (ptReal ignored), so segment control must not surface.
        installed = SimpleNamespace(
            features=0x1F, segments_count=17, temperature_range=(2000, 9000))
        profile = lan_caps.resolve_lan_capabilities("H1250", installed, {})
        self._assert_whole_light(profile)
        self.assertEqual(profile.source, lan_caps.LAN_CAPABILITY_SOURCE_INSTALLED)

    def test_installed_whole_light_row_kept_as_declared(self):
        installed = SimpleNamespace(
            features=0x17, segments_count=0, temperature_range=(2000, 9000))
        self._assert_whole_light(
            lan_caps.resolve_lan_capabilities("h1250", installed, {}))

    def test_other_skus_unaffected(self):
        installed = SimpleNamespace(
            features=0x1F, segments_count=3, temperature_range=(2000, 9000))
        profile = lan_caps.resolve_lan_capabilities("H60B3", installed, {})
        self.assertEqual(profile.segment_count, 3)
        unknown = lan_caps.resolve_lan_capabilities("R16D0", None, {})
        self.assertFalse(unknown.is_known_model)
        self.assertFalse(unknown.supports_rgb)

    def test_cloud_zones_and_dead_toggles_stay_refused(self):
        self.assertNotIn("H1250", cloud_api.SEGMENTED_ZONE_MODELS)
        self.assertEqual(
            cloud_api.DEAD_TOGGLE_INSTANCES["H1250"],
            frozenset({"mainLightToggle", "backgroundLightToggle"}),
        )
        record = routes.BLOCKED_ROUTE_RECORDS["H1250"]
        self.assertIn("implemented batch", record.evidenced)
        self.assertIn("zone", record.missing_caller)
        self.assertFalse(record.completed)  # zones still blocked
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H1250")


class H1880R16D0StillBlockedTests(unittest.TestCase):
    def test_h1880_no_caller_no_row(self):
        # Final batch A: whole-light LAN from Govee's official
        # WLAN guide; zones/effects/BLE still blocked.
        record = routes.BLOCKED_ROUTE_RECORDS["H1880"]
        self.assertFalse(record.completed)
        self.assertIn("official WLAN guide", record.evidenced)
        self.assertIn("batch 3", record.evidenced)  # codec implemented, transport blocked
        self.assertIn("capture", record.next_unblocker)
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H1880")
        self.assertNotIn('"H1880": (0x', CONST_TEXT)
        self.assertIsNone(cloud_api.cloud_only_route_note("H1880"))

    def test_r16d0_lead_only_no_alias(self):
        # Wired investigation batch 1; still no LAN row/alias.
        record = routes.BLOCKED_ROUTE_RECORDS["R16D0"]
        self.assertTrue(record.completed)
        self.assertIn("(2,1)", record.evidenced)
        self.assertIn("scene catalogue", record.missing_caller)
        self.assertNotIn('"R16D0": (0x', CONST_TEXT)  # no LAN row
        self.assertIsNone(cloud_api.cloud_only_route_note("R16D0"))


if __name__ == "__main__":
    unittest.main()
