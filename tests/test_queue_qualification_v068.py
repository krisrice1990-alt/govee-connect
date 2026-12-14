"""Worker-3 queue slice: N5 qualification + implementable queue items.

Covers: speculative H6181-family experimental status/gating, raw
brightness guard, H7029/H7020 per-profile configured counts (incl.
the status-reply validator widening), and LAN capability resolution
from the recorded develop table when the installed dependency does
not row a SKU.  Nothing here is hardware proof.
"""

from __future__ import annotations

import importlib
import importlib.util
import json
import pathlib
import sys
import types
import unittest
from types import SimpleNamespace

if "bleak" not in sys.modules:
    _bleak = types.ModuleType("bleak")
    _bleak.BleakClient = type("BleakClient", (), {})
    sys.modules["bleak"] = _bleak

try:
    from tests import test_effect_clear_production_path as eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
scenes = importlib.import_module("gcp064.scenes")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"

_spec = importlib.util.spec_from_file_location(
    "queue_lan_capabilities", PKG / "lan_capabilities.py"
)
assert _spec is not None and _spec.loader is not None
lan_caps = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = lan_caps
_spec.loader.exec_module(lan_caps)

FAMILY = ("H6138", "H6139", "H6159", "H6182")


def _frame(prefix_hex: str) -> bytes:
    frame = bytes.fromhex(prefix_hex)
    assert len(frame) == 20, prefix_hex
    return frame


# Hand-derived: 33 04 c8 + 16 zeros + XOR(33,04,c8)=ff
BRIGHT_255 = "3304ff" + "00" * 16 + "c8"  # above declared 6..254 register
# aa 04 c8 + 16 zeros + XOR(aa,04,c8)=66
ST_BRIGHT_255 = "aa04ff" + "00" * 16 + "51"
# 0x02 colour-effect (existing fixture shape)
EFFECT_RED = "330502ff000001000000000000000000000000ca"
# Configured strings: 33 0f <count> + 16 zeros + XOR
CFG_1 = "330f01" + "00" * 16 + "3d"
CFG_2 = "330f02" + "00" * 16 + "3e"
CFG_8 = "330f08" + "00" * 16 + "34"
CFG_24 = "330f18" + "00" * 16 + "24"
# Status replies: aa 0f <count> + 16 zeros + XOR
ST_CFG_2 = "aa0f02" + "00" * 16 + "a7"
ST_CFG_8 = "aa0f08" + "00" * 16 + "ad"
ST_CFG_24 = "aa0f18" + "00" * 16 + "bd"


class H6181QualificationTests(unittest.TestCase):
    def test_family_explicitly_experimental_everywhere_in_code(self):
        self.assertEqual(const.SPECULATIVE_H6181_FAMILY_SKUS, frozenset(FAMILY))
        for sku in FAMILY:
            with self.subTest(sku=sku):
                profile = const.MODEL_PROFILES[sku]
                self.assertIs(
                    profile.support_quality, const.SupportQuality.EXPERIMENTAL
                )
                self.assertEqual(
                    profile.support_qualification,
                    const.H6181_FAMILY_QUALIFICATION,
                )
                self.assertIn("speculative", profile.support_qualification)
                self.assertIn("not hardware-verified", profile.support_qualification)
                self.assertEqual(profile.command_grammar, "H6181")
        # The known Mezzle-verified H6181 dialect is not overwritten.
        h6181 = const.MODEL_PROFILES["H6181"]
        self.assertEqual(h6181.command_grammar, "H600A")
        self.assertIs(h6181.support_quality, const.SupportQuality.SUPPORTED)
        self.assertIsNone(h6181.support_qualification)
        self.assertNotIn("H6181", const.SPECULATIVE_H6181_FAMILY_SKUS)

    def test_brightness_out_of_range_refused_not_clamped(self):
        profile = const.MODEL_PROFILES["H6138"]
        for percent in (-1, 101, 200, True):
            with self.subTest(percent=percent):
                with self.assertRaises(ValueError):
                    adapter.build_brightness(percent, "H6138", profile=profile)
        # In-range still exact.
        self.assertEqual(
            adapter.build_brightness(50, "H6138", profile=profile).hex(),
            "330432" + "00" * 16 + "05",
        )
        # Raw register above the declared APK 6..254 range refused
        # at packet gate and parse layers; 200 is a valid register.
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(_frame(BRIGHT_255), profile)
        self.assertIsNone(
            adapter.parse_command(_frame(BRIGHT_255), "H6138", profile=profile)
        )
        self.assertIsNone(
            adapter.parse_status(_frame(ST_BRIGHT_255), "H6138", profile=profile)
        )

    def test_colour_effect_branch_gated_static_still_works(self):
        profile = const.MODEL_PROFILES["H6139"]
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(_frame(EFFECT_RED), profile)
        self.assertIsNone(
            adapter.parse_command(_frame(EFFECT_RED), "H6139", profile=profile)
        )
        # 0x0D static red remains authorised.
        adapter.require_profile_packet(
            _frame("33050dff000000000000000000000000000000c4"), profile
        )

    def test_only_selector_scenes_exposed_param_scenes_gated(self):
        for sku in FAMILY:
            with self.subTest(sku=sku):
                profile = const.MODEL_PROFILES[sku]
                self.assertEqual(
                    profile.scene_codes, const.H6181_SELECTOR_SCENE_CODES
                )
                entries = scenes.SCENE_ENTRIES[sku]
                self.assertEqual(len(entries), 83)
                supported = [
                    e for e in entries if scenes.scene_supported(e, profile)
                ]
                self.assertEqual(
                    sorted(e.code for e in supported),
                    sorted(const.H6181_SELECTOR_SCENE_CODES),
                )
                self.assertTrue(all(e.scene_type == 0 for e in supported))
                param = next(e for e in entries if e.scene_type == 1)
                with self.assertRaises(ValueError):
                    scenes.scene_for_profile(param, profile)
                # Arbitrary selector codes are refused at the packet gate.
                with self.assertRaises(ValueError):
                    adapter.require_profile_packet(
                        _frame("3305042a00000000000000000000000000000018"),
                        profile,
                    )


class H7029ConfiguredCountTests(unittest.TestCase):
    def test_builders_exact_frames_per_profile(self):
        h7020 = const.MODEL_PROFILES["H7020"]
        h7029 = const.MODEL_PROFILES["H7029"]
        self.assertEqual(adapter.build_configured_strings(1, h7020).hex(), CFG_1)
        self.assertEqual(adapter.build_configured_strings(2, h7020).hex(), CFG_2)
        self.assertEqual(adapter.build_configured_strings(8, h7029).hex(), CFG_8)
        self.assertEqual(adapter.build_configured_strings(24, h7029).hex(), CFG_24)
        for count in (8, 16, 23, 24):
            with self.assertRaises(ValueError):
                adapter.build_configured_strings(count, h7020)
        for count in (1, 2):
            with self.assertRaises(ValueError):
                adapter.build_configured_strings(count, h7029)
        self.assertIn("only for this profile", h7029.support_qualification)

    def test_packet_gate_rejects_other_profiles_counts(self):
        h7020 = const.MODEL_PROFILES["H7020"]
        h7029 = const.MODEL_PROFILES["H7029"]
        adapter.require_profile_packet(_frame(CFG_2), h7020)
        adapter.require_profile_packet(_frame(CFG_8), h7029)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(_frame(CFG_8), h7020)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(_frame(CFG_24), h7020)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(_frame(CFG_1), h7029)
        self.assertIsNone(adapter.parse_command(_frame(CFG_8), "H7020", profile=h7020))
        self.assertIsNotNone(
            adapter.parse_command(_frame(CFG_8), "H7029", profile=h7029)
        )

    def test_status_reply_counts_parse_and_stay_per_profile(self):
        h7020 = const.MODEL_PROFILES["H7020"]
        h7029 = const.MODEL_PROFILES["H7029"]
        parsed = adapter.parse_status(_frame(ST_CFG_8), "H7029", profile=h7029)
        self.assertIsNotNone(parsed)
        self.assertEqual(int(parsed.body.count), 8)
        parsed = adapter.parse_status(_frame(ST_CFG_24), "H7029", profile=h7029)
        self.assertEqual(int(parsed.body.count), 24)
        # Same frames are not H7020 state.
        self.assertIsNone(adapter.parse_status(_frame(ST_CFG_8), "H7020", profile=h7020))
        self.assertIsNone(
            adapter.parse_status(_frame(ST_CFG_24), "H7020", profile=h7020)
        )
        parsed = adapter.parse_status(_frame(ST_CFG_2), "H7020", profile=h7020)
        self.assertEqual(int(parsed.body.count), 2)
        self.assertIsNone(adapter.parse_status(_frame(ST_CFG_2), "H7029", profile=h7029))


class LanCapabilityResolutionTests(unittest.TestCase):
    def test_recorded_table_fills_only_exact_skus_with_provenance(self):
        for sku in ("H1310", "H618G", "H61D4", "H7030"):
            with self.subTest(sku=sku):
                profile = lan_caps.resolve_lan_capabilities(
                    sku, None, const.BATCH4_LAN_ROUTED_SKUS
                )
                self.assertTrue(profile.is_known_model)
                self.assertEqual(
                    profile.source, lan_caps.LAN_CAPABILITY_SOURCE_RECORDED
                )
                self.assertTrue(profile.supports_rgb)
                self.assertTrue(profile.supports_color_temp)
                self.assertTrue(profile.supports_brightness)
                self.assertTrue(profile.supports_scenes)
                self.assertEqual(profile.segment_count, 0)
                self.assertEqual(
                    (profile.min_color_temp_kelvin, profile.max_color_temp_kelvin),
                    (2000, 9000),
                )
        segmented = lan_caps.resolve_lan_capabilities(
            "R1630", None, const.BATCH4_LAN_ROUTED_SKUS
        )
        self.assertEqual(segmented.segment_count, 4)

    def test_installed_record_wins_and_unknown_stays_on_off_only(self):
        installed = SimpleNamespace(
            features=0x05, segments_count=0, temperature_range=(2700, 6500)
        )
        profile = lan_caps.resolve_lan_capabilities(
            "H1310", installed, const.BATCH4_LAN_ROUTED_SKUS
        )
        self.assertEqual(profile.source, lan_caps.LAN_CAPABILITY_SOURCE_INSTALLED)
        self.assertFalse(profile.supports_color_temp)
        self.assertFalse(profile.supports_scenes)
        # H1250 left this list in batch B: its recorded whole-light
        # LAN row (0x17) now resolves even without an installed row.
        for sku in ("R16D0", "H9999"):
            with self.subTest(sku=sku):
                profile = lan_caps.resolve_lan_capabilities(
                    sku, None, const.BATCH4_LAN_ROUTED_SKUS
                )
                self.assertFalse(profile.is_known_model)
                self.assertFalse(profile.supports_rgb)
                self.assertFalse(profile.supports_scenes)


class DocsQualificationTests(unittest.TestCase):
    def test_support_and_counts_surface_experimental_status(self):
        support = (ROOT / "docs" / "SUPPORT.md").read_text()
        for sku in FAMILY:
            self.assertIn(sku, support)
        self.assertIn("speculative", support.lower())
        counts = json.loads((ROOT / "docs" / "counts.json").read_text())
        entry = counts["speculative_h6181_family"]
        self.assertEqual(entry["value"], 4)
        self.assertEqual(sorted(entry["models"]), sorted(FAMILY))
        matrix = (ROOT / "docs" / "COVERAGE-MATRIX.md").read_text()
        for sku in FAMILY:
            row = next(
                line for line in matrix.splitlines() if line.startswith(f"| {sku} |")
            )
            self.assertIn("experimental", row.lower())
            self.assertIn("speculative", row.lower())


if __name__ == "__main__":
    unittest.main()
