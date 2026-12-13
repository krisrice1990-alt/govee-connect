"""Batch-1 grammar port: H1771/H1AB2/H705A/H607C (2026-12-13).

Speculative teh-hippo/ha-govee-led-ble@7a9b07a .ksy grammars ported
pure-Python (speculative_grammar_protocol).  Exact-frame fixtures are
hand-derived from the .ksy layouts (0x33/0xAA envelope, opcode/domain,
17-byte body, XOR checksum of bytes 0..18).  Nothing here is
hardware-proven; profiles stay EXPERIMENTAL with speculative
qualification, and unproven writes are refused.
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
light_commands = importlib.import_module("gcp064.light_commands")
scenes = importlib.import_module("gcp064.scenes")
spec = importlib.import_module("gcp064.speculative_grammar_protocol")
coordinator_status = importlib.import_module("gcp064.coordinator_status")
expectations = importlib.import_module("gcp064.coordinator_expectations")

SKUS = ("H1771", "H1AB2", "H705A", "H607C")


def frame(prefix_hex: str) -> bytes:
    raw = bytes.fromhex(prefix_hex)
    raw += bytes(19 - len(raw))
    checksum = 0
    for byte in raw:
        checksum ^= byte
    return raw + bytes((checksum,))


class ProfileTests(unittest.TestCase):
    def test_registry_and_qualification(self):
        self.assertEqual(const.SPECULATIVE_GRAMMAR_PORT_SKUS, frozenset(SKUS))
        for sku in SKUS:
            with self.subTest(sku=sku):
                profile = const.get_profile(sku)
                self.assertEqual(profile.support_quality,
                                 const.SupportQuality.EXPERIMENTAL)
                self.assertEqual(profile.command_grammar, sku)
                self.assertEqual(profile.status_grammar, sku)
                self.assertIn("speculative", profile.support_qualification)
                self.assertIn("not hardware-verified",
                              profile.support_qualification)
                # Batch 3: APK-traced A3 upload caller wired per SKU;
                # H1771/H1AB2 also evidenced music selectors.
                expected_ops = {"power", "brightness", "static", "scene",
                                "diy", "effect_upload"}
                if sku in ("H1771", "H1AB2"):
                    expected_ops.add("music")
                self.assertEqual(profile.command_operations,
                                 frozenset(expected_ops))
                self.assertFalse(profile.music_modes)
                self.assertEqual(profile.effect_grammar, sku)
                self.assertEqual(profile.diy_upload_transport, "a3")
                # Batch C: gradual only where AA A3 readback exists.
                self.assertEqual(
                    profile.boolean_controls,
                    frozenset() if sku == "H1771" else frozenset({"gradual"}))
                self.assertNotIn(sku, const._LEGACY_GENERIC_RGB_MODELS)
                self.assertNotIn(sku, adapter._COMMAND_ROOTS)
                self.assertNotIn(sku, adapter._STATUS_ROOTS)

    def test_geometry_fields(self):
        h1771, h1ab2, h705a, h607c = (const.get_profile(s) for s in SKUS)
        self.assertEqual((h1771.segment_count, h1771.whole_device_mask), (4, 0xF))
        self.assertEqual((h1ab2.segment_count, h1ab2.physical_ic_capacity,
                          h1ab2.segment_count_capacity), (10, 50, 10))
        self.assertEqual((h705a.segment_count, h705a.segment_count_capacity,
                          h705a.physical_ic_capacity,
                          h705a.segment_count_ic_divisor,
                          h705a.configured_string_ic_count,
                          h705a.supports_ic_refresh), (9, 27, 108, 4, 12, False))
        self.assertEqual(h607c.native_zones, (("pole", 8, 144), ("base", 5, 30)))
        self.assertEqual(h607c.segment_count, 13)
        self.assertFalse(h607c.supports_segment_color_temperature)
        # H607C is not silently mapped to H617A.
        self.assertNotEqual(h607c.command_grammar, "H617A")

    def test_scene_catalogues_and_selector_gating(self):
        counts = {"H1771": 81, "H1AB2": 103, "H705A": 94, "H607C": 104}
        for sku in SKUS:
            with self.subTest(sku=sku):
                entries = scenes.SCENE_ENTRIES[sku]
                self.assertEqual(len(entries), counts[sku])
                profile = const.get_profile(sku)
                self.assertEqual(
                    profile.scene_codes,
                    frozenset(e.code for e in entries if e.scene_type == 0))
                param = next(e for e in entries if e.scene_type != 0)
                packet = adapter.build_scene_activation(
                    sku, param.code,
                    scene_type=param.scene_type if sku != "H1771" else 0,
                    profile=profile)
                with self.assertRaises(ValueError):
                    adapter.require_profile_packet(packet, profile)


class ExactFrameTests(unittest.TestCase):
    def test_power_brightness(self):
        for sku in SKUS:
            profile = const.get_profile(sku)
            self.assertEqual(adapter.build_power(True, sku, profile=profile),
                             frame("330101"))
            self.assertEqual(adapter.build_brightness(50, sku, profile=profile),
                             frame("330432"))
            with self.assertRaises(ValueError):
                adapter.build_brightness(101, sku, profile=profile)

    def test_static_rgb_masks(self):
        expected = {
            "H1771": "33051501ff000000000000000f",
            "H1AB2": "33051501ff00000000000000ff03",
            "H705A": "33051501ff00000000000000ff01",
            "H607C": "33051501ff00000000000000ff1f",
        }
        for sku in SKUS:
            profile = const.get_profile(sku)
            packet = light_commands.build_color_rgb(255, 0, 0, sku, profile=profile)
            self.assertEqual(packet, frame(expected[sku]), sku)
            adapter.require_profile_packet(packet, profile)
            parsed = light_commands.parse_static_write(packet, sku, profile=profile)
            self.assertEqual(parsed.rgb, (255, 0, 0))
            self.assertTrue(parsed.whole_strip)

    def test_static_kelvin_direct_rgb(self):
        # 4000 K companion from the shared table is ffd5a1; H705A direct
        # RGB is black, the others white.
        for sku in SKUS:
            profile = const.get_profile(sku)
            packet = light_commands.build_color_temp(4000, sku, profile=profile)
            direct = "000000" if sku == "H705A" else "ffffff"
            mask = profile.whole_device_mask.to_bytes(
                4 if sku == "H705A" else 2, "little").hex()
            self.assertEqual(packet, frame(f"33051501{direct}0fa0ffd5a1{mask}"), sku)
            adapter.require_profile_packet(packet, profile)

    def test_segment_brightness_and_scene_diy(self):
        for sku in SKUS:
            profile = const.get_profile(sku)
            self.assertEqual(
                adapter.build_segment_brightness(1, 37, sku, profile=profile),
                frame("330515022501"), sku)
            code = sorted(profile.scene_codes)[0]
            packet = adapter.build_scene_activation(sku, code, profile=profile)
            adapter.require_profile_packet(packet, profile)
            diy = adapter.build_diy_activation(7, sku, profile=profile)
            self.assertEqual(diy, frame("33050a0700"), sku)
            adapter.require_profile_packet(diy, profile)
        # H1771 scene selector has no scene-type byte; H1AB2 does.
        with self.assertRaises(ValueError):
            adapter.build_scene_activation("H1771", 22, scene_type=1)
        self.assertEqual(adapter.build_scene_activation("H1AB2", 0, scene_type=0),
                         frame("330504000000"))

    def test_status_queries(self):
        self.assertEqual(adapter.build_power_query("H1771"), frame("aa01"))
        self.assertEqual(adapter.build_colour_mode_query("H607C"), frame("aa0501"))
        self.assertEqual(adapter.build_segment_query(4, "H607C"), frame("aaa504"))
        self.assertEqual(adapter.build_segment_query(7, "H705A"), frame("aaa507"))
        with self.assertRaises(ValueError):
            adapter.build_segment_query(8, "H705A")
        # H1771 grammar names no firmware/hardware domain: refused.
        with self.assertRaises(ValueError):
            adapter.build_firmware_query("H1771")
        self.assertEqual(adapter.build_firmware_query("H1AB2"), frame("aa06"))
        self.assertEqual(adapter.build_hardware_query("H705A"), frame("aa0703"))


class RefusalTests(unittest.TestCase):
    def test_unproven_writes_refused_by_gate(self):
        # Batch C: settings with evidenced readback (gradual
        # H1AB2/H705A/H607C, power-on H1AB2/H607C) and declared
        # pure writes (H705A strings/refresh, H607C zone) now pass
        # the gate -- see test_batchc_b8061b6.py.  Still refused:
        # H1771 settings (no AA readback domain, not declared),
        # H1AB2 limit (ambiguous), music selectors/uploads.
        refused = {
            "H1771": ["33360101", "33410201", "33a301"],
            "H1AB2": ["330e01"],
            "H607C": ["3305130101"],
        }
        for sku, prefixes in refused.items():
            profile = const.get_profile(sku)
            for prefix in prefixes:
                with self.subTest(sku=sku, prefix=prefix):
                    with self.assertRaises(ValueError):
                        adapter.require_profile_packet(frame(prefix), profile)

    def test_music_and_uploads_refused(self):
        for sku in SKUS:
            profile = const.get_profile(sku)
            with self.assertRaises(ValueError):
                adapter.build_music_mode(1, 50, None, False, sku, profile=profile)
            with self.assertRaises(ValueError):
                adapter.require_profile_packet(frame("a3000102"), profile)
            # static_sub 3 page form is named but unwired.
            with self.assertRaises(ValueError):
                adapter.require_profile_packet(frame("33051503" + "32" * 4), profile)

    def test_mask_and_kelvin_bounds(self):
        profile = const.get_profile("H1771")
        with self.assertRaises(ValueError):
            spec.build_static_colour("H1771", 0x10, (1, 2, 3), 0, (0, 0, 0))
        packet = spec.build_static_colour("H1771", 0xF, (255, 255, 255),
                                          11000, (0, 0, 0))
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(packet, profile)
        # H607C partial-mask Kelvin refused (no segment CT declared).
        h607c = const.get_profile("H607C")
        packet = adapter.build_colour_temperature(
            4000, (255, 213, 161), 1, "H607C", profile=h607c)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(packet, h607c)


class StatusParseTests(unittest.TestCase):
    def test_power_brightness_colour_mode(self):
        for sku in SKUS:
            profile = const.get_profile(sku)
            parsed = adapter.parse_status(frame("aa0101"), sku, profile=profile)
            self.assertTrue(parsed.is_on)
            parsed = adapter.parse_status(frame("aa0432"), sku, profile=profile)
            self.assertEqual(parsed.percent, 50)
            self.assertIsNone(adapter.parse_status(frame("aa0465"), sku, profile=profile))
            parsed = adapter.parse_status(frame("aa0515010fa0"), sku, profile=profile)
            self.assertEqual((parsed.mode_name, parsed.kelvin), ("static", 4000))
            mode = coordinator_status.parse_color_mode(parsed, sku, profile=profile)
            self.assertEqual(mode.color_temp_kelvin, 4000)
            self.assertIsNone(mode.rgb_color)

    def test_scene_diy_music_readback(self):
        profile = const.get_profile("H607C")
        parsed = adapter.parse_status(frame("aa05041600"), "H607C", profile=profile)
        self.assertEqual(parsed.scene_code, 22)
        parsed = adapter.parse_status(frame("aa050a07000900"), "H607C", profile=profile)
        self.assertEqual((parsed.diy_code, parsed.diy_companion), (7, 9))
        parsed = adapter.parse_status(frame("aa05130132"), "H607C", profile=profile)
        mode = coordinator_status.parse_color_mode(parsed, "H607C", profile=profile)
        self.assertEqual(mode.mode, coordinator_status.ParsedMode.MUSIC)
        self.assertIsNone(mode.music_mode)  # no slug invented

    def test_segments_ic_and_version(self):
        profile = const.get_profile("H705A")
        # A5 page 1: records (brightness, RGB) x4.
        parsed = adapter.parse_status(
            frame("aaa501" + "64ff0000" + "32" + "00ff00" + "00" * 8),
            "H705A", profile=profile)
        self.assertEqual(parsed.body.group, 1)
        self.assertEqual(parsed.body.num_segments, 4)
        self.assertEqual(parsed.body.segments[0].brightness, 100)
        self.assertEqual(parsed.body.segments[1].colour.green, 255)
        parsed = adapter.parse_status(frame("aa40006c"), "H705A", profile=profile)
        self.assertEqual(adapter.parse_physical_ic_count(parsed), 108)
        parsed = adapter.parse_status(
            frame("aa06" + b"1.00.09\x00".hex()), "H705A", profile=profile)
        self.assertEqual(parsed.version, "1.00.09")
        # H607C hardware selector 8 is device-info, not a version.
        parsed = adapter.parse_status(frame("aa0708"), "H607C",
                                      profile=const.get_profile("H607C"))
        self.assertIsNone(parsed.version)

    def test_ack_and_expectations(self):
        ack = adapter.parse_command_ack_result(
            frame("330500"), "H607C", profile=const.get_profile("H607C"))
        self.assertTrue(ack.parsed.is_success)
        ack = adapter.parse_command_ack_result(
            frame("a3410200"), "H607C", profile=const.get_profile("H607C"))
        self.assertEqual((ack.parsed.mode, ack.parsed.is_success), (2, True))
        profile = const.get_profile("H1AB2")
        packet = light_commands.build_color_rgb(0, 255, 0, "H1AB2", profile=profile)
        self.assertEqual(
            expectations.expectations_from_packet(packet, "H1AB2", profile=profile),
            {"color_mode": (coordinator_status.ParsedMode.COLOUR, None),
             "rgb_color": (0, 255, 0)})


if __name__ == "__main__":
    unittest.main()
