"""Batch 1 richer light profiles (v0.6.8).

Ports the 24 teh-hippo/ha-govee-led-ble@7a9b07a (MIT) richer light
profiles into govee-connect: 4 fully portable (H6127, H61E5, H7029,
H70C2), 2 existing-profile upgrades (H617E, H617F), 10 partial ports
(H1A43, H6020, H60B2, H6117, H612A, H618A, H619A, H605C, H8604, H6093)
and 8 blocked on missing grammars (H6138, H6139, H6159, H6182, H1771,
H1AB2, H705A, H607C). Worker-a (2026-12-13) has since wired the
H6181-family four (H6138/H6139/H6159/H6182) via the pure-Python
h6181_protocol module; batch-1 grammar port (2026-12-13) has since
wired the last 4 (H1771, H1AB2, H705A, H607C) experimental speculative
via speculative_grammar_protocol (test_grammar_port_batch1.py).

Evidence rule: only features hippo evidences for the exact SKU are
ported. Nothing here is hardware-proven. Exact-frame fixtures below
are hand-derived from the Kaitai layouts in the repo's generated
protocol modules (0x33 envelope, opcode, 17-byte body, XOR checksum
of bytes 0..18), not pasted builder output; the tests assert the real
builders produce exactly those bytes.

Loading follows tests/test_effect_clear_production_path.py: it installs
the minimal kaitaistruct double and the HA stubs, then the real
const / scenes / light_commands / generated_protocol_adapter /
music_protocol / light_family_protocol modules are imported under its
gcp064 package alias.
"""

from __future__ import annotations

import importlib
import unittest

try:
    from tests import test_effect_clear_production_path as eff
except ImportError:  # pragma: no cover - direct module run
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]

const = importlib.import_module("gcp064.const")
scenes = importlib.import_module("gcp064.scenes")
light_commands = importlib.import_module("gcp064.light_commands")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
music_protocol = importlib.import_module("gcp064.music_protocol")
music_semantics = importlib.import_module("gcp064.music_semantics")
light_family = importlib.import_module("gcp064.light_family_protocol")
protocol_core = importlib.import_module("gcp064.protocol_core")

SupportQuality = const.SupportQuality


def P(model: str):  # noqa: N802 - short profile accessor, repo test style
    return const.get_profile(model)


# sku -> (command, status, effect, music, quality, issue, segments,
#         group, ct_min, ct_max, supports_ct, catalogue, pact, mask, ic,
#         music_mode_count, music_variant_count)
PROFILE_EXPECTATIONS = {
    "H6127": ("H617A", "H6125", "H617A", None, "experimental", 634, 15, 3, 2000, 9000, True, "H6127", True, 0x7FFF, 50, 11, 11),
    "H61E5": ("H617A", "H61F5", "H617A", "H61F5", "experimental", 731, 12, 4, 2700, 6500, True, "H61E5", True, 0x0FFF, 36, 11, 11),
    "H7029": ("H7020", "H7020", "H617A", None, "experimental", 777, 8, 3, 2000, 9000, True, "H7029", True, 0xFF, None, 0, 0),
    "H70C2": ("H617A", "H617A", "H617A", None, "experimental", 795, 15, 3, 2000, 9000, False, "H70C2", False, 0x7FFF, 200, 11, 11),
    "H1A43": ("H617A", None, "H617A", "H1A42", "experimental", 835, 15, 4, 1000, 10000, True, "H1A43", False, 0x7FFF, 20, 8, 8),
    "H6020": ("H617A", None, None, None, "experimental", 839, 6, 3, 2200, 6500, True, "H6020", False, 0x3F, None, 0, 0),
    "H60B2": ("H617A", None, None, None, "experimental", 603, 3, 3, 2700, 6500, True, "H60B2", False, 0x7, 3, 0, 0),
    "H6117": ("H617A", None, "H617A", None, "experimental", 537, 15, 3, 2000, 9000, True, "H6117", True, 0x7FFF, 50, 11, 11),
    "H612A": ("H617A", None, "H617A", None, "experimental", 687, 10, 4, 2700, 6500, True, "H612A", True, 0x03FF, 20, 11, 11),
    "H618A": ("H617A", None, "H617A", None, "experimental", 690, 15, 3, 2000, 9000, True, "H618A", True, 0x7FFF, 15, 11, 11),
    "H619A": ("H617A", None, "H617A", None, "experimental", 567, 10, 3, 2000, 9000, True, "H619A", False, 0x03FF, 20, 11, 11),
    "H605C": ("H6099", None, "H617A", "H6199", "experimental", 571, 14, 4, 2000, 9000, True, "H605C", True, 0x3FFF, None, 4, 4),
    "H8604": ("H6099", None, "H6099", None, "experimental", 688, 14, 4, 2000, 9000, True, "H8604", True, 0x3FFF, 90, 0, 0),
    "H6093": ("H600A", None, None, None, "experimental", 623, 0, 0, 2700, 6500, True, "H6093", False, 0x1, None, 0, 0),
}

# sku -> number of scene-catalogue entries the repo loader yields.
SCENE_COUNTS = {
    "H6127": 240, "H61E5": 155, "H7029": 80, "H70C2": 131,
    "H1A43": 161, "H6020": 107, "H60B2": 88, "H6117": 240,
    "H612A": 240, "H618A": 83, "H619A": 240, "H605C": 240,
    "H8604": 240, "H6093": 55,
}

BLOCKED = ("H1771", "H1AB2", "H705A", "H607C")


class ProfileResolutionTests(unittest.TestCase):
    def test_ported_profiles_resolve(self):
        for sku, expected in PROFILE_EXPECTATIONS.items():
            with self.subTest(sku=sku):
                (cmd, status, effect, music, quality, issue, segments,
                 group, ct_min, ct_max, supports_ct, catalogue, pact,
                 mask, ic, mode_count, variant_count) = expected
                profile = P(sku)
                self.assertEqual(profile.command_grammar, cmd, sku)
                self.assertEqual(profile.status_grammar, status, sku)
                self.assertEqual(profile.effect_grammar, effect, sku)
                self.assertEqual(profile.music_grammar, music, sku)
                self.assertEqual(profile.support_quality, SupportQuality(quality), sku)
                self.assertEqual(profile.confirmation_issue, issue, sku)
                self.assertEqual(profile.segment_count, segments, sku)
                self.assertEqual(profile.segment_group_size, group, sku)
                self.assertEqual(profile.min_color_temp_kelvin, ct_min, sku)
                self.assertEqual(profile.max_color_temp_kelvin, ct_max, sku)
                self.assertEqual(profile.supports_color_temperature, supports_ct, sku)
                self.assertEqual(profile.scene_catalogue_sku, catalogue, sku)
                self.assertEqual(profile.profile_pact_dependent, pact, sku)
                self.assertEqual(profile.whole_device_mask, mask, sku)
                self.assertEqual(profile.physical_ic_count, ic, sku)
                self.assertEqual(len(profile.music_modes), mode_count, sku)
                self.assertEqual(len(profile.music_variants or ()), variant_count, sku)
                self.assertEqual(profile.supports_music_mode, mode_count > 0, sku)

    def test_h617e_stays_supported_with_ic_and_gradual(self):
        profile = P("H617E")
        self.assertEqual(profile.support_quality, SupportQuality.SUPPORTED)
        self.assertEqual(profile.physical_ic_count, 30)
        self.assertTrue(profile.static_readback_gradual)
        self.assertEqual(profile.scene_catalogue_sku, "H617E")

    def test_h617f_stays_source_derived_with_deltas(self):
        profile = P("H617F")
        self.assertEqual(profile.support_quality, SupportQuality.SOURCE_DERIVED)
        self.assertIsNone(profile.confirmation_issue)
        self.assertEqual(profile.physical_ic_count, 45)
        self.assertTrue(profile.static_readback_gradual)
        self.assertEqual(profile.advanced_scene_carrier, (29884, 41599))
        self.assertEqual(len(profile.music_variants or ()), 11)
        # music_grammar stays None: music_protocol resolves via
        # command_grammar ("H617A"), the same effective path as H612A.
        self.assertIsNone(profile.music_grammar)

    def test_grammar_port_profiles_are_experimental(self):
        for sku in BLOCKED:
            with self.subTest(sku=sku):
                profile = P(sku)
                self.assertEqual(profile.support_quality, SupportQuality.EXPERIMENTAL)
                self.assertEqual(profile.command_grammar, sku)
                self.assertEqual(profile.status_grammar, sku)
                self.assertEqual(profile.scene_catalogue_sku, sku)
                self.assertIn("speculative", profile.support_qualification)

    def test_h6181_is_not_mapped_to_hippo_h6181(self):
        # Hippo H6181 (mode 0x02 colour_effect, 0x13 music, raw-register
        # brightness) is NOT this repo's H600A profile: the repo's H6181
        # SKU keeps the H600A mapping, while the H6181-family grammar
        # itself is pure-Python (H6181_STATUS_VARIANTS) with no
        # generated Kaitai root.
        self.assertEqual(P("H6181").command_grammar, "H600A")
        self.assertNotIn("H6181", adapter._COMMAND_ROOTS)
        self.assertNotIn("H6181", adapter._STATUS_ROOTS)

    def test_known_richer_evidence_tracks_blocked_only(self):
        known = light_family.KNOWN_RICHER_EVIDENCE_NOT_PORTED
        for sku in BLOCKED:
            self.assertNotIn(sku, known, sku)
        for sku in PROFILE_EXPECTATIONS:
            self.assertNotIn(sku, known, sku)


class SceneCatalogueTests(unittest.TestCase):
    def test_catalogues_load_with_expected_counts(self):
        for sku, count in SCENE_COUNTS.items():
            with self.subTest(sku=sku):
                self.assertEqual(len(scenes.SCENE_ENTRIES[sku]), count, sku)

    def test_h6127_catalogue_carries_the_local_scenes(self):
        entries = {entry.code: entry for entry in scenes.SCENE_ENTRIES["H6127"]}
        expected = {
            0: "Sunrise", 1: "Sunset", 4: "Movie", 5: "Dating",
            7: "Romantic", 8: "Twinkle", 9: "Candlelight", 15: "Snow flake",
        }
        for code, name in expected.items():
            with self.subTest(code=code):
                self.assertEqual(entries[code].name, name)
                self.assertEqual(entries[code].scene_type, 0)

    def test_h1a43_excluded_scenes_are_refused(self):
        profile = P("H1A43")
        entries = {entry.code: entry for entry in scenes.SCENE_ENTRIES["H1A43"]}
        self.assertEqual(len(profile.scene_codes), 159)
        for code in (42, 43):
            with self.subTest(code=code):
                self.assertIn(code, entries)
                self.assertNotIn(code, profile.scene_codes)
                self.assertFalse(scenes.scene_supported(entries[code], profile))
                with self.assertRaises(ValueError):
                    scenes.scene_for_profile(entries[code], profile)

    def test_h6093_projector_speeds_load(self):
        entries = [
            entry for entry in scenes.SCENE_ENTRIES["H6093"]
            if entry.speed is not None and entry.speed.projector_speeds
        ]
        self.assertEqual(len(entries), 37)
        speed = entries[0].speed
        self.assertEqual(speed.option_count, 3)
        self.assertEqual(speed.default_index, 0)
        self.assertEqual(
            speed.projector_speeds[0],
            ((("aurora", (1, 40, 55)), ("stars", (50, 50))),),
        )


class ExactFrameTests(unittest.TestCase):
    def test_h617a_power_and_brightness(self):
        profile = P("H6127")
        self.assertEqual(
            adapter.build_power(True, "H6127", profile=profile).hex(),
            "330101" + "00" * 16 + "33",
        )
        self.assertEqual(
            adapter.build_brightness(50, "H6127", profile=profile).hex(),
            "330432" + "00" * 16 + "05",
        )

    def test_h617a_static_rgb_whole_and_segment(self):
        profile = P("H6127")
        self.assertEqual(
            light_commands.build_color_rgb(255, 0, 0, "H6127", profile=profile).hex(),
            "33051501ff00000000000000ff7f00000000005d",
        )
        self.assertEqual(
            light_commands.build_segment_color((1,), 255, 0, 0, "H6127", profile=profile).hex(),
            "33051501ff0000000000000001000000000000dc",
        )
        self.assertEqual(
            adapter.build_segment_brightness(0x0001, 50, "H6127", profile=profile).hex(),
            "33051502320100" + "00" * 12 + "12",
        )

    def test_h617a_colour_temperature(self):
        # H61E5: direct RGB is the zero sentinel, kelvin 2700 BE, preview is
        # kelvin_to_rgb(2700) = (255, 166, 87), mask 0x0FFF.
        profile = P("H61E5")
        self.assertEqual(
            light_commands.build_color_temp(2700, "H61E5", profile=profile).hex(),
            "330515010000000a8cffa657ff0f00000000005a",
        )

    def test_h7020_static_and_configured_strings(self):
        profile = P("H7029")
        self.assertEqual(
            light_commands.build_color_rgb(255, 0, 0, "H7029", profile=profile).hex(),
            "33051501ff00000000000000ff00000000000022",
        )
        self.assertEqual(
            adapter.build_configured_strings(8, profile).hex(),
            "330f08" + "00" * 16 + "34",
        )
        self.assertEqual(
            adapter.build_configured_strings(24, profile).hex(),
            "330f18" + "00" * 16 + "24",
        )
        self.assertEqual(
            adapter.build_configured_strings_query(profile).hex(),
            "aa0f" + "00" * 17 + "a5",
        )

    def test_h6099_static(self):
        profile = P("H605C")
        self.assertEqual(
            light_commands.build_color_rgb(255, 0, 0, "H605C", profile=profile).hex(),
            "33051501ff00000000000000ff3f00000000001d",
        )

    def test_h600a_static_and_colour_temperature(self):
        profile = P("H6093")
        self.assertEqual(
            light_commands.build_color_rgb(255, 0, 0, "H6093", profile=profile).hex(),
            "33050dff000000000000000000000000000000c4",
        )
        # Direct RGB is white, kelvin 2700 BE, companion is the repo table
        # value ff ae 54, 8 zero padding bytes.
        self.assertEqual(
            light_commands.build_color_temp(2700, "H6093", profile=profile).hex(),
            "33050dffffff0a8cffae54000000000000000047",
        )

    def test_h617a_scene_activation(self):
        self.assertEqual(
            adapter.build_scene_activation("H6127", 16182, scene_type=2, profile=P("H6127")).hex(),
            "330504363f02" + "00" * 13 + "39",
        )
        self.assertEqual(
            adapter.build_scene_activation("H1A43", 12026, scene_type=2, profile=P("H1A43")).hex(),
            "330504fa2e02" + "00" * 13 + "e4",
        )

    def test_h6127_power_query_and_reply_round_trip(self):
        profile = P("H6127")
        self.assertEqual(
            adapter.build_power_query("H6127", profile=profile).hex(),
            "aa01" + "00" * 17 + "ab",
        )
        reply = bytes.fromhex("aa0101" + "00" * 16 + "aa")
        self.assertEqual(adapter.parse_status(reply, "H6127", profile=profile).body.is_on, 1)
        parsed = light_commands.parse_static_write(
            light_commands.build_color_rgb(255, 0, 0, "H6127", profile=profile),
            "H6127", profile=profile,
        )
        self.assertIsNotNone(parsed)
        # operation is the H617A static sub-code: 1 = static colour.
        self.assertEqual(parsed.operation, 1)
        self.assertEqual(parsed.rgb, (255, 0, 0))
        self.assertEqual(parsed.segment_mask, 0x7FFF)


class MusicTests(unittest.TestCase):
    def test_music_mode_codes_resolve(self):
        cases = (
            ("H6127", "bloom", 48), ("H61E5", "day_and_night", 55),
            ("H1A43", "splash", 132), ("H605C", "energetic", 5),
            ("H70C2", "bloom", 48), ("H6117", "bloom", 48),
            ("H612A", "bloom", 48), ("H618A", "bloom", 48),
            ("H619A", "bloom", 48), ("H617F", "bloom", 48),
        )
        for model, slug, code in cases:
            with self.subTest(model=model, slug=slug):
                profile = P(model)
                self.assertEqual(
                    music_protocol.music_code_for(model, slug, profile=profile), code
                )
                self.assertIsNotNone(music_semantics.music_variant(profile, code))

    def test_every_music_mode_has_a_variant(self):
        for sku in PROFILE_EXPECTATIONS:
            profile = P(sku)
            for slug in profile.music_modes:
                with self.subTest(sku=sku, slug=slug):
                    code = music_protocol.music_code_for(sku, slug, profile=profile)
                    self.assertIsNotNone(music_semantics.music_variant(profile, code))


class NegativeTests(unittest.TestCase):
    def test_music_refused_where_hippo_evidences_none(self):
        for sku in ("H7029", "H6020", "H60B2", "H8604", "H6093"):
            with self.subTest(sku=sku):
                self.assertFalse(P(sku).supports_music_mode)
                with self.assertRaises(ValueError):
                    music_protocol.music_code_for(sku, "rhythm", profile=P(sku))

    def test_h61e5_has_no_splash_and_h1a43_has_no_wider_modes(self):
        # Repo H61F5 codebook has splash/spring/meteor/ripple/orbit; hippo
        # evidences only its first 11 modes for H61E5. Repo H1A42 codebook
        # has only 8 modes; hippo's wider piano_keys/bloom/separation set
        # needs the H1A42 music-write grammar widened first.
        with self.assertRaises(ValueError):
            music_protocol.music_code_for("H61E5", "splash", profile=P("H61E5"))
        with self.assertRaises(ValueError):
            music_protocol.music_code_for("H1A43", "separation", profile=P("H1A43"))

    def test_h70c2_colour_temperature_refused(self):
        with self.assertRaises(ValueError):
            light_commands.build_color_temp(2700, "H70C2", profile=P("H70C2"))

    def test_h6093_kelvin_stays_2700_6500(self):
        # Hippo claims 2000..9000 for H6093, unproven; the H600A static
        # parser evidences 2700..6500 in 100 K steps, so the builder clamps.
        profile = P("H6093")
        self.assertEqual(
            light_commands.build_color_temp(2000, "H6093", profile=profile),
            light_commands.build_color_temp(2700, "H6093", profile=profile),
        )
        self.assertEqual(
            light_commands.build_color_temp(9000, "H6093", profile=profile),
            light_commands.build_color_temp(6500, "H6093", profile=profile),
        )

    def test_status_refused_where_status_grammar_is_missing(self):
        reply = bytes.fromhex("aa0101" + "00" * 16 + "aa")
        for sku in ("H1A43", "H6020", "H60B2", "H6117", "H612A", "H618A", "H619A", "H605C", "H8604", "H6093"):
            with self.subTest(sku=sku):
                profile = P(sku)
                self.assertIsNone(profile.status_grammar)
                result = adapter.parse_status_result(reply, sku, profile=profile)
                self.assertIsNone(result.parsed)
                self.assertEqual(
                    result.rejection, protocol_core.ProtocolParseRejection.UNSUPPORTED_MODEL
                )

    def test_h1a43_excluded_scene_frame_refused(self):
        frame = bytes.fromhex("3305042a0002" + "00" * 13 + "1a")
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(frame, P("H1A43"))
        frame43 = bytes.fromhex("3305042b0002" + "00" * 13 + "1b")
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(frame43, P("H1A43"))

    def test_power_on_behaviour_refused_without_setting_grammar(self):
        for sku in ("H612A", "H8604", "H60B2"):
            with self.subTest(sku=sku):
                with self.assertRaises(ValueError):
                    adapter.build_power_on_behaviour("off", P(sku))

    def test_h6020_and_h6093_effect_sides_refused(self):
        h6020 = P("H6020")
        self.assertIsNone(h6020.effect_grammar)
        self.assertNotIn("effect_upload", h6020.command_operations)
        self.assertNotIn("music", h6020.command_operations)
        h6093 = P("H6093")
        self.assertIsNone(h6093.effect_grammar)
        self.assertNotIn("music", h6093.command_operations)
        self.assertNotIn("projector", h6093.command_operations)

    def test_h7020_configured_string_counts_stay_bounded(self):
        # Hippo's widened valid set is [1, 2, 8, 16, 23, 24]; 7 is in none.
        with self.assertRaises(ValueError):
            adapter.build_configured_strings(7, P("H7029"))
        # The pre-existing H7020 one/two-string counts still build.
        self.assertEqual(
            adapter.build_configured_strings(2, P("H7020")).hex(),
            "330f02" + "00" * 16 + "3e",
        )


if __name__ == "__main__":
    unittest.main()
