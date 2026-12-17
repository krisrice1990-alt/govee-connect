"""H613A/B/D/E selector-scene effects (R6), evidence-bounded.

Evidence: APK 7.6.21 h613839 SubModeScenes (submode 04 + LE
two-byte selector), ScenesV0 legacy set {4,5,7,8,9,16,10},
Support.getScenes version-1 server catalogue; Govee public H613E
library (82 scenes: 9 scene_type-0 selector, 73 scene_type-1
param). Only the 9 selector scenes are enabled; param scenes are
gated off (A3 upload unproven for this SKU on disk evidence).
No effect readback claim; untested on the strip.
"""

from __future__ import annotations

import importlib
import unittest

try:
    from tests import test_effect_clear_production_path as _eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as _eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
scenes = importlib.import_module("gcp064.scenes")
native = importlib.import_module("gcp064.native_scenes")
contracts = importlib.import_module("gcp064.effect_contracts")
selector = importlib.import_module("gcp064.effect_selector")

EXPECTED = {
    "Sunrise": 0,
    "Sunset": 1,
    "Movie": 4,
    "Dating": 5,
    "Romantic": 7,
    "Twinkle": 8,
    "Candlelight": 9,
    "Breathe": 10,
    "Energetic": 16,
}


def frame(code: int) -> bytes:
    body = bytes([0x33, 0x05, 0x04, code & 0xFF, (code >> 8) & 0xFF]) + bytes(14)
    check = 0
    for byte in body:
        check ^= byte
    return body + bytes([check])


class H613EEffectsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.profile = const.get_profile("H613E")
        self.entries = scenes.MODEL_SCENES["H613E"]

    def test_catalogue_is_library_82(self) -> None:
        self.assertEqual(len(self.entries), 82)
        types = [entry.scene_type for entry in self.entries.values()]
        self.assertEqual(types.count(0), 9)
        self.assertEqual(types.count(1), 73)

    def test_only_nine_selector_scenes_supported(self) -> None:
        supported = {
            entry.name: entry.code
            for entry in self.entries.values()
            if scenes.scene_supported(entry, self.profile)
        }
        self.assertEqual(supported, EXPECTED)
        self.assertEqual(
            const.supported_effect_categories("H613E", profile=self.profile),
            ("scenes",),
        )

    def test_effect_list_entries(self) -> None:
        entries = selector.effect_selector_entries(
            "H613E",
            frozenset({"scenes"}),
            (),
            prefix_effect_names=False,
            profile=self.profile,
        )
        self.assertEqual(
            sorted(entry.display_label for entry in entries),
            sorted(EXPECTED),
        )
        self.assertTrue(all(entry.source == "scene" for entry in entries))

    def test_packets_byte_exact(self) -> None:
        for name, code in EXPECTED.items():
            entry = self.entries[name.casefold()]
            packets = native.build_native_scene_packets(
                "H613E", entry, profile=self.profile
            )
            self.assertEqual(packets, [frame(code)], name)

    def test_param_scene_gated_off(self) -> None:
        dusk = self.entries["dusk"]
        self.assertEqual((dusk.code, dusk.scene_type), (123, 1))
        self.assertFalse(scenes.scene_supported(dusk, self.profile))
        with self.assertRaises(ValueError):
            native.build_native_scene_packets("H613E", dusk, profile=self.profile)

    def test_route_and_readback_claim(self) -> None:
        self.assertEqual(
            contracts.require_effect_route(
                "H613E",
                contracts.CapabilityWorkflow.NATIVE_SCENES,
                profile=self.profile,
            ),
            "H613839",
        )
        # F3 (batch B): AA01/AA04/AA05 readback wired, hardware-unverified.
        self.assertTrue(self.profile.supports_color_mode_readback)
        self.assertEqual(self.profile.status_grammar, "H613839")
        self.assertEqual(
            {domain.value for domain in self.profile.read_domains},
            {"power", "brightness", "colour_mode"},
        )
        capability = contracts.release_capability(
            "H613E", contracts.CapabilityWorkflow.NATIVE_SCENES
        )
        self.assertIsNotNone(capability)
        self.assertEqual(capability.physical_validation_state.value, "not_validated")
        self.assertEqual(capability.verification_confidence.value, "selection_only")

    def test_pact_profile_keeps_scenes(self) -> None:
        profile = const.device_profile("H613E", pact_type=10, pact_code=1)
        self.assertTrue(profile.supports_scenes)
        self.assertEqual(profile.scene_codes, self.profile.scene_codes)


class H613ABDSelectorEffectsTest(unittest.TestCase):
    """H613A/B/D: own libraries on disk, byte-identical to H613E's
    (sha256 e5585baa...), goodsType 39, SkuH613x extends SkuH6138.
    Same 9 selector scenes; param gated; H613C/F have no library
    on disk and stay without scenes."""

    def test_each_sku_nine_selectors_byte_exact(self) -> None:
        for sku in ("H613A", "H613B", "H613D"):
            profile = const.get_profile(sku)
            entries = scenes.MODEL_SCENES[sku]
            self.assertEqual(len(entries), 82, sku)
            supported = {
                entry.name: entry.code
                for entry in entries.values()
                if scenes.scene_supported(entry, profile)
            }
            self.assertEqual(supported, EXPECTED, sku)
            for name, code in EXPECTED.items():
                packets = native.build_native_scene_packets(
                    sku, entries[name.casefold()], profile=profile
                )
                self.assertEqual(packets, [frame(code)], (sku, name))
            dusk = entries["dusk"]
            self.assertFalse(scenes.scene_supported(dusk, profile), sku)
            with self.assertRaises(ValueError):
                native.build_native_scene_packets(sku, dusk, profile=profile)
            self.assertEqual(
                contracts.require_effect_route(
                    sku,
                    contracts.CapabilityWorkflow.NATIVE_SCENES,
                    profile=profile,
                ),
                "H613839",
                sku,
            )
            capability = contracts.release_capability(
                sku, contracts.CapabilityWorkflow.NATIVE_SCENES
            )
            self.assertIsNotNone(capability, sku)
            self.assertEqual(
                capability.physical_validation_state.value, "not_validated", sku
            )
            self.assertEqual(
                {domain.value for domain in profile.read_domains},
                {"power", "brightness", "colour_mode"},
                sku,
            )
            pact = const.device_profile(sku, pact_type=10, pact_code=1)
            self.assertTrue(pact.supports_scenes, sku)
            self.assertEqual(pact.scene_codes, profile.scene_codes, sku)

    def test_h613c_f_stay_without_scenes(self) -> None:
        for sku in ("H613C", "H613F"):
            profile = const.get_profile(sku)
            self.assertFalse(profile.supports_scenes, sku)
            self.assertIsNone(profile.scene_catalogue_sku, sku)


if __name__ == "__main__":
    unittest.main()
