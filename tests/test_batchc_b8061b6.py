"""Batch C b8061b6: richer/settings/zones/H1162/catalogue finish-work.

Exact-frame tests for the newly wired speculative settings, H5089
named schedule fields and H60B0 music sensitivity, plus blocked
records for H1162/H5089/H60B0/catalogue-basic remainder.  Nothing
here is hardware-proven; speculative routes stay EXPERIMENTAL.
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
spec = importlib.import_module("gcp064.speculative_grammar_protocol")
ports = importlib.import_module("gcp064.community_ports_protocol")
blocked = importlib.import_module("gcp064.blocked_routes")
apk = importlib.import_module("gcp064.apk_trace_protocol")


def frame(prefix_hex: str) -> bytes:
    raw = bytes.fromhex(prefix_hex)
    raw += bytes(19 - len(raw))
    checksum = 0
    for byte in raw:
        checksum ^= byte
    return raw + bytes((checksum,))


class SpeculativeSettingTests(unittest.TestCase):
    def test_gradual_exact_and_gate(self):
        for sku in ("H1AB2", "H705A", "H607C"):
            profile = const.get_profile(sku)
            self.assertEqual(profile.boolean_controls, frozenset({"gradual"}))
            packet = adapter.build_boolean_control(
                "gradual", True, sku, profile=profile)
            self.assertEqual(packet, frame("33a301"))
            adapter.require_profile_packet(packet, profile)
            query = adapter.build_boolean_control_query(
                "gradual", sku, profile=profile)
            self.assertEqual(query, frame("aaa3"))
            adapter.require_profile_packet(query, profile)
            parsed = adapter.parse_status(frame("aaa301"), sku, profile=profile)
            self.assertEqual(
                adapter.parse_boolean_control(parsed, sku, profile=profile),
                {"gradual": True})
        # H1771 has no AA A3 readback domain: not declared, gate refuses.
        profile = const.get_profile("H1771")
        self.assertFalse(profile.boolean_controls)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(frame("33a301"), profile)
        with self.assertRaises(ValueError):
            adapter.build_boolean_control("gradual", True, "H1771", profile=profile)

    def test_power_on_exact_and_gate(self):
        for sku in ("H1AB2", "H607C"):
            profile = const.get_profile(sku)
            self.assertTrue(profile.supports_power_on_behaviour)
            packet = adapter.build_power_on_behaviour("off", profile)
            self.assertEqual(packet, frame("33410202"))
            adapter.require_profile_packet(packet, profile)
            query = adapter.build_power_on_behaviour_query(profile)
            self.assertEqual(query, frame("aa41"))
            adapter.require_profile_packet(query, profile)
            parsed = adapter.parse_status(frame("aa4102"), sku, profile=profile)
            self.assertEqual((parsed.domain, parsed.flag),
                             ("power_on_behaviour", 2))
        for sku in ("H1771", "H705A"):
            profile = const.get_profile(sku)
            self.assertFalse(profile.supports_power_on_behaviour)
            with self.assertRaises(ValueError):
                adapter.build_power_on_behaviour("off", profile)
            with self.assertRaises(ValueError):
                adapter.require_profile_packet(frame("33410202"), profile)

    def test_pure_declared_writes_gate(self):
        h705a = const.get_profile("H705A")
        self.assertEqual(
            h705a.speculative_setting_writes,
            frozenset({"configured_strings", "refresh_ic"}))
        for packet in (spec.build_configured_strings("H705A", 9),
                       spec.build_refresh_ic("H705A")):
            adapter.require_profile_packet(packet, h705a)
        self.assertEqual(spec.build_configured_strings("H705A", 9),
                         frame("330f09"))
        self.assertEqual(spec.build_refresh_ic("H705A"), frame("3342"))
        with self.assertRaises(ValueError):
            spec.build_configured_strings("H705A", 10)
        h607c = const.get_profile("H607C")
        packet = spec.build_zone_enable("H607C", 1, True)
        self.assertEqual(packet, frame("33300101"))
        adapter.require_profile_packet(packet, h607c)
        # H1771 zone layout exists pure, but profile does not declare it.
        packet = spec.build_zone_enable("H1771", 0, True)
        self.assertEqual(packet, frame("33360001"))
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(
                packet, const.get_profile("H1771"))
        # Sibling layouts are never inherited.
        with self.assertRaises(ValueError):
            spec.build_zone_enable("H705A", 0, True)
        with self.assertRaises(ValueError):
            spec.build_configured_strings("H607C", 3)

    def test_music_palette_body_pure_upload_refused(self):
        body = spec.build_music_palette_body(
            "H705A", 49, [(255, 0, 0), (0, 255, 0)], b"\x01\x02\x03")
        self.assertEqual(body.hex(), "413102ff000000ff00010203")
        self.assertEqual(
            spec.parse_music_palette_body("H705A", body),
            {"mode": 49, "palette": [(255, 0, 0), (0, 255, 0)],
             "tail": b"\x01\x02\x03"})
        with self.assertRaises(ValueError):
            spec.build_music_palette_body("H705A", 49, [])
        # Batch 3: A3 start frame without the grammar's command and
        # unevidenced music selectors still refused by gate; mode 49
        # is an evidenced H1AB2 plain music selector.
        for sku in ("H1771", "H1AB2", "H705A", "H607C"):
            profile = const.get_profile(sku)
            with self.assertRaises(ValueError):
                adapter.require_profile_packet(frame("a3000102"), profile)
            if sku == "H1AB2":
                adapter.require_profile_packet(frame("3305133163"), profile)
            else:
                with self.assertRaises(ValueError):
                    adapter.require_profile_packet(
                        frame("3305133163"), profile)


class H5089ScheduleTests(unittest.TestCase):
    def test_named_fields_preserve_unknown_bytes(self):
        current = {
            "enable": 1, "end_brightness": 80, "wake_hour": 7,
            "wake_minute": 30, "repeat": 0x7F, "wake_time": 15,
            "extra": 0xA5, "rgb": 0x112233, "kelvin": 4000,
        }
        merged = dict(current, wake_hour=8)
        packet = apk.build_h5089_night_light_wake_write(**merged)
        self.assertEqual(packet[:9].hex(), "33290150081e7f0fa5")
        parsed = apk.parse_h5089_night_light_wake(packet[2:19])
        self.assertEqual(parsed, merged)
        sleep = {
            "enable": 0, "start_brightness": 60, "close_time": 9,
            "cur_time": 3, "extra": 0x5A, "rgb": 0x445566,
            "kelvin": 2700,
        }
        packet = apk.build_h5089_night_light_sleep_write(
            **dict(sleep, start_brightness=61))
        self.assertEqual(packet[:7].hex(), "3328003d09035a")
        self.assertEqual(
            apk.parse_h5089_night_light_sleep(packet[2:19]),
            dict(sleep, start_brightness=61))


class H60B0Tests(unittest.TestCase):
    def test_sensitivity_default_preserves_frame(self):
        default = ports.build_h60b0_music_effect_frame("rippling")
        self.assertEqual(default[:5].hex(), "3305133163")
        packet = ports.build_h60b0_music_effect_frame("rippling", 42)
        self.assertEqual(packet[:5].hex(), "330513312a")
        self.assertTrue(ports.is_h60b0_native_frame(packet))
        self.assertEqual(
            ports.parse_h60b0_music_sensitivity_frame(packet),
            ("rippling", 42))
        self.assertEqual(ports.parse_h60b0_music_effect_frame(packet),
                         "rippling")
        with self.assertRaises(ValueError):
            ports.build_h60b0_music_effect_frame("rippling", 100)
        with self.assertRaises(ValueError):
            ports.build_h60b0_music_effect_frame("custom", 42)

    def test_pure_layouts(self):
        self.assertEqual(ports.build_h60b0_power_on_frame("off")[:4].hex(),
                         "33410202")
        self.assertEqual(
            ports.parse_h60b0_source_info(bytes((0xA0, 1, 2))),
            {"master": True, "top": False, "side": True,
             "bottom": False, "opaque": b"\x01\x02"})
        body = ports.build_h60b0_music_palette_body(
            0x30, [(1, 2, 3)], b"\x09")
        self.assertEqual(body.hex(), "41300101020309")
        self.assertEqual(
            ports.parse_h60b0_music_palette_body(body)["palette"],
            [(1, 2, 3)])


class BlockedRemainderTests(unittest.TestCase):
    def test_records_completed_false_exact_artifacts(self):
        for model in ("H1162", "H5089", "H60B0", "CATALOGUE_BASIC_374",
                      "H1250", "H1880", "R16D0"):
            record = blocked.BLOCKED_ROUTE_RECORDS[model]
            # R16D0 completed in investigation batch 1.
            self.assertEqual(record.completed, model == "R16D0", model)
            self.assertTrue(record.missing_capture.strip(), model)
            self.assertTrue(record.next_unblocker.strip(), model)
        h1162 = blocked.BLOCKED_ROUTE_RECORDS["H1162"]
        self.assertEqual(h1162.bucket, "ACCESSORY_FUNCTIONS_UNIMPLEMENTED")
        self.assertIn("NOT a light", h1162.evidenced)
        self.assertIn("up to 7", h1162.evidenced)
        self.assertNotIn("H1162", const.MODEL_PROFILES)
        # Batch 5: power wired, so H1162 left the still-blocked set;
        # controller functions remain the blocked record above.
        self.assertNotIn("H1162", const.WORKERD_OMITTED_STILL_BLOCKED)
        self.assertIn("H1162", const.SIMPLE_POWER_APPLIANCE_MODELS)
        catalogue = blocked.BLOCKED_ROUTE_RECORDS["CATALOGUE_BASIC_374"]
        self.assertIn("369", catalogue.evidenced)
        self.assertIn("0 newly featured", catalogue.evidenced)


if __name__ == "__main__":
    unittest.main()
