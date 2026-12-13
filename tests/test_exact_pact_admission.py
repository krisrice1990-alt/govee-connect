"""F3 exact-pact admission (2026-12-13 review).

Every OMITTED_EXACT_33 row is table-driven through
supported / unknown / partial / unsupported pact identities:

* 26 wired light rows: full row only at a positively advertised
  supported pact; unknown, partial or unsupported pact gets a
  no-write restricted profile (no generic power/brightness
  sibling fallback), and the packet gate refuses power and
  brightness frames under it.
* R16D0 (wired by its owning batch): same model, contrast row.
* H613G/H6192: exact but unwired (secret-key session missing);
  no light profile is served at any pact.
* H1162/H1163/H1167/H1168: power-only appliance rows, no light
  profile (separate appliance path, not a light row).

R1741 is modelled, not app-traced; its tier label and its
experimental opt-in are separate from pact admission and are
asserted preserved, not reported missing.  Legacy models with
separately evidenced fallbacks (H6046/H6097/H7020
power/brightness branch) are asserted unchanged.
"""

from __future__ import annotations

import importlib
import unittest

try:
    from tests import test_effect_clear_production_path as eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
omitted = importlib.import_module("gcp064.omitted_investigation")

WIRED_LIGHTS = sorted(
    sku for sku, row in omitted.OMITTED_EXACT_33.items()
    if row.wired and sku in const.MODEL_PROFILES)


def assert_restricted(case: unittest.TestCase, profile, sku: str) -> None:
    case.assertEqual(profile.command_operations, frozenset(), sku)
    for field in (
        "supports_rgb", "supports_color_temperature",
        "supports_segment_writes", "supports_segment_brightness",
        "supports_segment_color_temperature",
        "supports_custom_effects", "supports_scenes",
        "supports_advanced_effects", "supports_multi_layered_effects",
        "supports_video_mode", "supports_power_on_behaviour",
        "supports_low_blue_light", "supports_music_color",
    ):
        case.assertFalse(getattr(profile, field), f"{sku}.{field}")
    case.assertEqual(profile.boolean_controls, frozenset(), sku)
    case.assertEqual(profile.music_modes, (), sku)
    case.assertEqual(profile.video_modes, (), sku)
    case.assertEqual(profile.dreamview_operations, frozenset(), sku)
    case.assertEqual(profile.speculative_setting_writes, frozenset(), sku)
    case.assertIsNone(profile.diy_upload_transport, sku)
    case.assertEqual(profile.read_domains, frozenset(), sku)
    case.assertIn("restricted", profile.support_qualification, sku)
    # Geometry stays stable for entity/state sizing.
    declared = const.get_profile(sku)
    case.assertEqual(profile.segment_count, declared.segment_count, sku)
    case.assertEqual(
        profile.whole_device_mask, declared.whole_device_mask, sku)


class ExactPactAdmissionTests(unittest.TestCase):
    def test_table_covers_every_exact_row(self):
        self.assertEqual(len(omitted.OMITTED_EXACT_33), 33)
        self.assertEqual(len(WIRED_LIGHTS), 26)
        self.assertEqual(
            const.EXACT_PACT_ONLY_MODELS,
            frozenset(WIRED_LIGHTS) | {"R16D0"})

    def test_supported_pacts_serve_full_row(self):
        for sku in WIRED_LIGHTS:
            row = omitted.OMITTED_EXACT_33[sku]
            declared = const.get_profile(sku)
            self.assertTrue(declared.profile_pact_dependent, sku)
            for pact in row.pacts:
                with self.subTest(sku=sku, pact=pact):
                    profile = const.device_profile(sku, *pact)
                    self.assertEqual(
                        profile.command_operations,
                        declared.command_operations)
                    self.assertEqual(
                        profile.supports_rgb, declared.supports_rgb)
                    self.assertEqual(
                        profile.supports_color_temperature,
                        declared.supports_color_temperature)
                    self.assertEqual(
                        profile.supports_segment_writes,
                        declared.supports_segment_writes)
                    self.assertNotIn(
                        "restricted", profile.support_qualification)

    def test_unknown_partial_unsupported_pacts_refuse_writes(self):
        for sku in WIRED_LIGHTS:
            row = omitted.OMITTED_EXACT_33[sku]
            first = row.pacts[0]
            identities = {
                "unknown": (None, None),
                "partial_type_only": (first[0], None),
                "partial_code_only": (None, first[1]),
                "unsupported": (99, 99),
                "unsupported_code": (first[0], 99),
                "unsupported_type": (99, first[1]),
            }
            for label, pact in identities.items():
                if pact in row.pacts:
                    continue
                with self.subTest(sku=sku, identity=label, pact=pact):
                    profile = const.device_profile(sku, *pact)
                    assert_restricted(self, profile, sku)
                    # Packet gate refuses generic power/brightness
                    # frames built for the declared row.
                    for frame in (
                        adapter.build_power(True, sku),
                        adapter.build_power(False, sku),
                        adapter.build_brightness(50, sku),
                    ):
                        with self.assertRaises(ValueError):
                            adapter.require_profile_packet(frame, profile)

    def test_review_probe_rows(self):
        # Independent review probes: B7080/R707B/R1501.
        for sku in ("B7080", "R707B", "R1501"):
            for pact in ((None, None), (99, 99)):
                with self.subTest(sku=sku, pact=pact):
                    profile = const.device_profile(sku, *pact)
                    self.assertEqual(profile.command_operations, frozenset())
                    self.assertFalse(profile.supports_rgb)
        self.assertEqual(omitted.OMITTED_EXACT_33["B7080"].pacts, ((2, 1),))
        self.assertTrue(const.device_profile("B7080", 2, 1).supports_rgb)

    def test_r1741_modelled_tier_preserved(self):
        row = omitted.OMITTED_EXACT_33["R1741"]
        self.assertEqual(row.support, "modelled")
        for pact in row.pacts:
            profile = const.device_profile("R1741", *pact)
            self.assertIn(
                "modelled, not app-traced", profile.support_qualification)
            self.assertTrue(profile.command_operations)
        restricted = const.device_profile("R1741", None, None)
        assert_restricted(self, restricted, "R1741")
        self.assertIn(
            "modelled, not app-traced", restricted.support_qualification)

    def test_r16d0_contrast_row(self):
        self.assertTrue(const.device_profile("R16D0", 2, 1).supports_rgb)
        for pact in ((None, None), (1, None), (None, 1), (99, 99), (1, 1)):
            with self.subTest(pact=pact):
                profile = const.device_profile("R16D0", *pact)
                self.assertEqual(profile.command_operations, frozenset())
                self.assertFalse(profile.supports_rgb)

    def test_unwired_and_appliance_rows_serve_no_light_profile(self):
        for sku in ("H613G", "H6192"):
            self.assertFalse(omitted.OMITTED_EXACT_33[sku].wired)
            self.assertNotIn(sku, const.MODEL_PROFILES)
            for pact in omitted.OMITTED_EXACT_33[sku].pacts + ((None, None),):
                profile = const.device_profile(sku, *pact)
                self.assertIsNone(profile.command_grammar, (sku, pact))
                self.assertFalse(profile.supports_rgb, (sku, pact))
        for sku in ("H1162", "H1163", "H1167", "H1168"):
            self.assertIn(sku, const.SIMPLE_POWER_APPLIANCE_MODELS)
            self.assertNotIn(sku, const.MODEL_PROFILES)
            self.assertNotIn(sku, const.EXACT_PACT_ONLY_MODELS)

    def test_legacy_fallback_exceptions_unchanged(self):
        # Separately evidenced legacy branch, not a new exact row:
        # unknown/unsupported pact keeps power/brightness only.
        for sku in ("H6046", "H6097", "H7020"):
            self.assertNotIn(sku, const.EXACT_PACT_ONLY_MODELS)
            for pact in ((None, None), (99, 99)):
                with self.subTest(sku=sku, pact=pact):
                    profile = const.device_profile(sku, *pact)
                    self.assertEqual(
                        profile.command_operations,
                        frozenset({"power", "brightness"}))
                    self.assertFalse(profile.supports_rgb)


if __name__ == "__main__":
    unittest.main()
