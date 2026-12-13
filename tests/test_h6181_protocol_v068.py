"""SPECULATIVE H6181-family protocol (v0.6.8, batch 1).

Frame-level tests for custom_components/govee_connect/h6181_protocol.py,
the pure-Python port of teh-hippo/ha-govee-led-ble@7a9b07a (MIT)
``tools/ble/kaitai/speculative/h6181_*.ksy``,
``h6139_status_reply.ksy``, ``h6159_status_reply.ksy``,
``h6159_wire_write.ksy``, ``h6182_*.ksy``.

Expected frames below are hand-derived from those .ksy layouts (0x33
command envelope or 0xAA status envelope, 17-byte body, XOR checksum
of bytes 0..18), not pasted builder output. The module is NOT wired
into the adapter or any profile; these tests pin the ported layouts
only. Nothing here is hardware-proven.
"""

from __future__ import annotations

import importlib
import unittest

try:
    from tests import test_effect_clear_production_path as eff
except ImportError:  # pragma: no cover - direct module run
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]

h6181 = importlib.import_module("gcp064.h6181_protocol")


class CommandFrameTests(unittest.TestCase):
    def test_power(self):
        self.assertEqual(h6181.build_power(True).hex(), "330101" + "00" * 16 + "33")
        self.assertEqual(h6181.build_power(False).hex(), "330100" + "00" * 16 + "32")

    def test_brightness_is_the_raw_register(self):
        # 0x64 is a register value, NOT a percent; the builder applies no scaling.
        self.assertEqual(
            h6181.build_brightness_register(0x64).hex(), "330464" + "00" * 16 + "53"
        )
        self.assertEqual(
            h6181.build_brightness_register(0xFE).hex(), "3304fe" + "00" * 16 + "c9"
        )

    def test_static_colour(self):
        # RGB + Kelvin BE16 + companion RGB + 8 zero padding bytes.
        self.assertEqual(
            h6181.build_static_colour((255, 0, 0), 2700, (255, 166, 87)).hex(),
            "33050dff00000a8cffa657" + "00" * 8 + "4c",
        )

    def test_colour_effect(self):
        # RGB + temperature flag + companion RGB + 9 zero tail bytes.
        self.assertEqual(
            h6181.build_colour_effect((255, 0, 0), 1, (0, 0, 0)).hex(),
            "330502ff000001000000" + "00" * 9 + "ca",
        )

    def test_scene_and_diy_selectors_are_little_endian(self):
        self.assertEqual(
            h6181.build_scene(12026).hex(), "330504fa2e" + "00" * 14 + "e6"
        )
        self.assertEqual(
            h6181.build_diy(402).hex(), "33050a9201" + "00" * 14 + "af"
        )

    def test_music_palette_and_legacy_forms(self):
        self.assertEqual(
            h6181.build_music(48, 50).hex(), "3305133032" + "00" * 14 + "27"
        )
        self.assertEqual(
            h6181.build_music(0, 80, (255, 0, 0)).hex(),
            "33051300500001ff0000" + "00" * 9 + "8b",
        )

    def test_status_queries(self):
        self.assertEqual(
            h6181.build_status_query(h6181.H6181StatusDomain.power).hex(),
            "aa01" + "00" * 17 + "ab",
        )
        self.assertEqual(
            h6181.build_status_query(h6181.H6181StatusDomain.colour_mode).hex(),
            "aa0501" + "00" * 16 + "ae",
        )
        self.assertEqual(
            h6181.build_status_query(h6181.H6181StatusDomain.hardware).hex(),
            "aa0703" + "00" * 16 + "ae",
        )


class AckTests(unittest.TestCase):
    def test_ordinary_ack_success(self):
        ack = h6181.parse_ack(bytes.fromhex("330100" + "00" * 16 + "32"))
        self.assertIsNotNone(ack)
        self.assertEqual((ack.protocol, ack.opcode, ack.status), (0x33, 0x01, 0))
        self.assertFalse(ack.is_upload)
        self.assertTrue(ack.is_success)

    def test_a3_41_music_ack_reads_status_at_byte_3(self):
        ack = h6181.parse_ack(bytes.fromhex("a3410000" + "00" * 15 + "e2"))
        self.assertIsNotNone(ack)
        self.assertTrue(ack.is_upload)
        self.assertTrue(ack.is_success)
        self.assertEqual(ack.status, 0)

    def test_failed_upload_ack(self):
        ack = h6181.parse_ack(bytes.fromhex("a10201" + "00" * 16 + "a2"))
        self.assertIsNotNone(ack)
        self.assertTrue(ack.is_upload)
        self.assertFalse(ack.is_success)
        self.assertEqual(ack.status, 1)

    def test_bad_frames_are_not_acks(self):
        self.assertIsNone(h6181.parse_ack(bytes.fromhex("330100" + "00" * 16 + "33")))
        self.assertIsNone(h6181.parse_ack(bytes(19)))
        self.assertIsNone(h6181.parse_ack(bytes.fromhex("340100" + "00" * 16 + "35")))


class StatusReplyTests(unittest.TestCase):
    def test_power_and_brightness(self):
        power = h6181.parse_status_reply(
            bytes.fromhex("aa0101" + "00" * 16 + "aa"), "h6181_legacy"
        )
        self.assertIsNotNone(power)
        self.assertEqual((power.domain, power.is_on), ("power", True))
        brightness = h6181.parse_status_reply(
            bytes.fromhex("aa04fe" + "00" * 16 + "50"), "h6181_legacy"
        )
        self.assertEqual(
            (brightness.domain, brightness.brightness_register), ("brightness", 0xFE)
        )

    def test_firmware_version_string(self):
        reply = h6181.parse_status_reply(
            bytes.fromhex("aa06" + "312e30302e3038" + "00" * 10 + "95"), "h6181_legacy"
        )
        self.assertEqual((reply.domain, reply.version), ("firmware", "1.00.08"))

    def test_legacy_colour_mode_uses_temperature_flag(self):
        reply = h6181.parse_status_reply(
            bytes.fromhex("aa050dff000001000000" + "00" * 9 + "5c"), "h6181_legacy"
        )
        self.assertEqual(reply.colour_mode, 0x0D)
        self.assertEqual(reply.rgb, (255, 0, 0))
        self.assertEqual(reply.temperature_flag, 1)
        self.assertEqual(reply.companion_rgb, (0, 0, 0))
        self.assertIsNone(reply.kelvin)

    def test_modern_colour_mode_uses_kelvin(self):
        reply = h6181.parse_status_reply(
            bytes.fromhex("aa050dff00000a8cffa657" + "00" * 8 + "d5"), "h6181_modern"
        )
        self.assertEqual(reply.colour_mode, 0x0D)
        self.assertEqual(reply.rgb, (255, 0, 0))
        self.assertEqual(reply.kelvin, 2700)
        self.assertEqual(reply.companion_rgb, (255, 166, 87))
        self.assertIsNone(reply.temperature_flag)

    def test_revision_split_is_not_guessed(self):
        # The same 0x0D frame parses as flag-body under legacy and as
        # Kelvin-body under modern; the variant, not the frame, decides.
        frame = bytes.fromhex("aa050dff00000a8cffa657" + "00" * 8 + "d5")
        legacy = h6181.parse_status_reply(frame, "h6181_legacy")
        self.assertEqual(legacy.temperature_flag, 0x0A)
        self.assertIsNone(legacy.kelvin)
        modern = h6181.parse_status_reply(frame, "h6181_modern")
        self.assertEqual(modern.kelvin, 2700)

    def test_h6139_timer_reply_stays_opaque(self):
        frame = bytes.fromhex("aa0a010203040500" + "00" * 11 + "a1")
        reply = h6181.parse_status_reply(frame, "h6139")
        self.assertIsNotNone(reply)
        self.assertEqual(reply.domain, "timer")
        self.assertEqual(reply.raw_body, frame[2:19])

    def test_unknown_domain_and_bad_checksum_return_none(self):
        self.assertIsNone(
            h6181.parse_status_reply(bytes.fromhex("aa09" + "00" * 17 + "a3"), "h6181_legacy")
        )
        self.assertIsNone(
            h6181.parse_status_reply(bytes.fromhex("aa0101" + "00" * 16 + "ab"), "h6181_legacy")
        )

    def test_unknown_variant_raises(self):
        with self.assertRaises(ValueError):
            h6181.parse_status_reply(bytes(20), "h600a")

    def test_selector_outside_the_variant_is_refused(self):
        # Mode 0x13 is not in the h6181_legacy colour-mode enum.
        frame = bytes.fromhex("aa05133032" + "00" * 14 + "be")
        self.assertIsNone(h6181.parse_status_reply(frame, "h6181_legacy"))
        self.assertIsNotNone(h6181.parse_status_reply(frame, "h6181_modern"))


class BuilderValidationTests(unittest.TestCase):
    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            h6181.build_brightness_register(256)
        with self.assertRaises(ValueError):
            h6181.build_static_colour((255, 0), 2700, (0, 0, 0))
        with self.assertRaises(ValueError):
            h6181.build_scene(0x10000)
        with self.assertRaises(ValueError):
            h6181.build_music(7, 50)
        with self.assertRaises(ValueError):
            h6181.build_music(48, 50, (255, 0, 0))


if __name__ == "__main__":
    unittest.main()
