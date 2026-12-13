"""Batch 5 uncle-investigation implementation (2026-12-13).

H5089 steady RGB, H5127 raw parser distinctions, H5054 alert
types, omitted-set 33 exact rows (30 wired: 29 app-traced +
R1741 modelled; R16D0 owning batch, H613G/H6192 secret-key
blocked; 49 unmatched visible/blocked exactly).
Exact frames are hand-derived from the traced layouts.
Nothing here is hardware-proven.
"""

from __future__ import annotations

import importlib
import pathlib
import unittest

try:
    from tests import test_effect_clear_production_path as eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
plug = importlib.import_module("gcp064.plug_protocol")
apk = importlib.import_module("gcp064.apk_trace_protocol")
h5054 = importlib.import_module("gcp064.h5054_alert")
omitted = importlib.import_module("gcp064.omitted_investigation")
community = importlib.import_module("gcp064.community_family_protocol")
blocked = importlib.import_module("gcp064.blocked_routes")


def frame(prefix_hex: str) -> bytes:
    raw = bytes.fromhex(prefix_hex)
    raw += bytes(19 - len(raw))
    checksum = 0
    for byte in raw:
        checksum ^= byte
    return raw + bytes((checksum,))


class H5089SteadyRgbTests(unittest.TestCase):
    def test_exact_write_frames_no_swap_no_scaling(self):
        self.assertEqual(
            plug.build_night_light_colour_write_frame("H5089", (255, 0, 0)),
            frame("3a1b050dff00000000"))
        self.assertEqual(
            plug.build_night_light_colour_write_frame("H5089", (0, 255, 0)),
            frame("3a1b050d00ff000000"))
        self.assertEqual(
            plug.build_night_light_colour_write_frame("H5089", (18, 52, 86)),
            frame("3a1b050d1234560000"))

    def test_kelvin_big_endian_and_extra_byte(self):
        self.assertEqual(
            plug.build_night_light_colour_write_frame(
                "H5089", (255, 0, 0), kelvin=4000),
            frame("3a1b050dff00000fa0"))
        self.assertEqual(
            plug.build_night_light_colour_write_frame(
                "H5089", (255, 0, 0), extra=1),
            frame("3a1b05010dff00000000"))

    def test_read_frame_and_parser(self):
        self.assertEqual(plug.build_night_light_colour_read_frame("H5089"),
                         frame("aa1b05"))
        reply = frame("aa1b050d1234560fa0")
        state = plug.parse_night_light_colour_frame("H5089", reply)
        self.assertEqual((state.submode_name, state.rgb, state.kelvin),
                         ("color", (18, 52, 86), 4000))
        session = plug.PlugSessionState("H5089")
        event = session.apply_frame(reply)
        self.assertEqual(event.kind, "night_light_colour_state")
        self.assertEqual(session.night_light_colour.rgb, (18, 52, 86))

    def test_parser_rejects_switch_body_and_other_models(self):
        switch_reply = frame("aa1b0101012a")
        self.assertIsNone(
            plug.parse_night_light_colour_frame("H5089", switch_reply))
        self.assertIsNone(plug.parse_night_light_colour_frame(
            "H5086", frame("aa1b050d1234560000")))
        scene = plug.parse_night_light_colour_frame(
            "H5089", frame("aa1b0513"))
        self.assertEqual((scene.submode_name, scene.rgb), ("scene", None))

    def test_builder_refusals(self):
        for bad in ((256, 0, 0), (-1, 0, 0), (True, 0, 0), (1, 2)):
            with self.assertRaises(ValueError):
                plug.build_night_light_colour_write_frame("H5089", bad)
        with self.assertRaises(ValueError):
            plug.build_night_light_colour_write_frame("H5086", (1, 2, 3))
        with self.assertRaises(ValueError):
            plug.build_night_light_colour_write_frame(
                "H5089", (1, 2, 3), kelvin=65536)

    def test_entity_and_platform_wiring(self):
        pkg = pathlib.Path(__file__).resolve().parents[1] / \
            "custom_components" / "govee_connect"
        light_src = (pkg / "light.py").read_text()
        self.assertIn("class GoveePlugNightLightColour", light_src)
        self.assertIn('config_entry.runtime_data.model == "H5089"',
                      light_src)
        init_src = (pkg / "__init__.py").read_text()
        self.assertIn("APPLIANCE_PLATFORMS = [Platform.BINARY_SENSOR, "
                      "Platform.LIGHT,", init_src)
        coord_src = (pkg / "appliance_coordinator.py").read_text()
        self.assertIn("async_set_plug_night_light_colour", coord_src)
        self.assertIn("build_night_light_colour_read_frame", coord_src)

    def test_refusal_removed_and_entity_keys(self):
        self.assertNotIn("H5089_NIGHT_LIGHT_COLOUR", community.REFUSALS)
        self.assertIn("night_light_colour", plug.plug_entity_keys("H5089"))
        self.assertIn("steady night-light RGB wired",
                      blocked.BLOCKED_ROUTE_RECORDS["H5089"].evidenced)


class H5127ParserTests(unittest.TestCase):
    def test_config_triple_unsigned(self):
        params = apk.parse_h5127_config_params(
            bytes([1, 0x80, 0x00, 0xFF, 0xFF, 0x01, 0x2C]))
        self.assertEqual(
            (params.check_distance, params.no_human_judge_time,
             params.has_human_judge_time), (32768, 65535, 300))
        self.assertEqual(
            apk.build_h5127_config_params_write(0x8000, 0xFFFF, 300),
            frame("3305018000ffff012c"))
        for bad in ((-1, 0, 0), (0, 65536, 0)):
            with self.assertRaises(ValueError):
                apk.build_h5127_config_params_write(*bad)

    def test_te_range_frames(self):
        self.assertEqual(apk.build_h5127_te_range_read(), frame("aa0503"))
        self.assertEqual(apk.build_h5127_te_range_write(0x1234, 0xABCD),
                         frame("33050300011234abcd"))
        with self.assertRaises(ValueError):
            apk.build_h5127_te_range_write(-1, 0)

    def test_te_range_validity_offset_distinction(self):
        read_body = bytes([3, 0, 1, 0x12, 0x34, 0xAB, 0xCD])
        notify_body = bytes([1, 0, 0, 0x12, 0x34, 0xAB, 0xCD])
        self.assertEqual(apk.parse_h5127_te_range_read(read_body),
                         apk.H5127TeRange(True, 0x1234, 0xABCD))
        self.assertEqual(apk.parse_h5127_te_range_notify(notify_body),
                         apk.H5127TeRange(True, 0x1234, 0xABCD))
        # Same bytes are not interchangeable between the two forms.
        self.assertEqual(apk.parse_h5127_te_range_read(notify_body),
                         apk.H5127TeRange(False, -1, -1))
        self.assertEqual(apk.parse_h5127_te_range_notify(read_body),
                         apk.H5127TeRange(False, -1, -1))


class H5054AlertTests(unittest.TestCase):
    def _push(self, alert_type, message="dry / trocken"):
        return h5054.parse_h5054_cloud_push({
            "device": "AA:BB", "sku": "H5054", "deviceName": "Kitchen",
            "type": alert_type, "message": message, "warnTime": 123,
            "gatewayVersionHard": "1.0", "gatewayVersionSoft": "2.0"})

    def test_types_classified_by_type_not_message(self):
        leaked = self._push("Leaked")  # message says dry; type wins
        self.assertTrue(leaked.is_leak_alert)
        self.assertIsNone(leaked.leak_state)
        for alert_type in ("BatteryLow", "MsForceBind"):
            push = self._push(alert_type, message="Leaked! Wasser!")
            self.assertFalse(push.is_leak_alert)
            self.assertIsNone(push.leak_state)

    def test_unknown_and_empty_type_refused(self):
        for bad in ("Dry", "", "leaked", None):
            with self.assertRaises(ValueError):
                self._push(bad)

    def test_invalid_msg_shape_refused(self):
        with self.assertRaises(ValueError):
            h5054.parse_h5054_cloud_push({
                "deviceName": "", "type": "Leaked", "message": "x",
                "warnTime": 1})
        with self.assertRaises(ValueError):
            h5054.parse_h5054_cloud_push({
                "deviceName": "K", "type": "Leaked", "message": "",
                "warnTime": 1})

    def test_legacy_shape_and_event_mapping(self):
        legacy = h5054.parse_h5054_cloud_push({
            "device": "AA", "sku": "H5054", "message": "x",
            "warnTime": 1})
        self.assertIsNone(legacy.alert_type)
        self.assertIsNone(h5054.h5054_alert_event(legacy))
        event_type, attrs = h5054.h5054_alert_event(self._push("Leaked"))
        self.assertEqual(event_type, "leaked")
        self.assertEqual(attrs["provenance"], "cloud_push")
        self.assertIsNone(attrs["leak_state"])


class OmittedRegistryTests(unittest.TestCase):
    def test_counts(self):
        rows = omitted.OMITTED_EXACT_33
        self.assertEqual(len(rows), 33)
        self.assertEqual(sum(r.wired for r in rows.values()), 30)
        self.assertEqual(
            sum(r.wired and r.support == "app_traced"
                for r in rows.values()), 29)
        self.assertEqual(
            [r.sku for r in rows.values() if r.support == "modelled"],
            ["R1741"])
        self.assertEqual(
            sorted(r.sku for r in rows.values() if not r.wired),
            ["H613G", "H6192", "R16D0"])
        self.assertEqual(len(omitted.OMITTED_UNMATCHED_49), 49)
        # R16D0 exact-unwired here but wired by batch 1, so the
        # merged still-blocked set is 51 = 49 + H613G/H6192.
        self.assertEqual(
            const.WORKERD_OMITTED_STILL_BLOCKED,
            omitted.OMITTED_UNMATCHED_49 | {"H613G", "H6192"})
        self.assertEqual(len(const.WORKERD_OMITTED_STILL_BLOCKED), 51)

    def test_wired_light_profiles(self):
        wired_lights = [r.sku for r in omitted.OMITTED_EXACT_33.values()
                        if r.wired and r.family != "h1162"]
        self.assertEqual(len(wired_lights), 26)
        for sku in wired_lights:
            with self.subTest(sku=sku):
                profile = const.get_profile(sku)
                self.assertEqual(profile.support_quality,
                                 const.SupportQuality.EXPERIMENTAL)
                self.assertIn("govee-ble-local 1.10.0",
                              profile.support_qualification)
                self.assertFalse(profile.supports_scenes)
                self.assertFalse(profile.read_domains)
        self.assertIn("modelled, not app-traced",
                      const.get_profile("R1741").support_qualification)

    def test_unwired_rows_have_no_profile(self):
        for sku in ("H613G", "H6192"):
            self.assertNotIn(sku, const.MODEL_PROFILES)
        # R16D0 unwired in this registry, wired by batch 1.
        self.assertIn("R16D0", const.MODEL_PROFILES)
        for sku in omitted.OMITTED_UNMATCHED_49:
            self.assertNotIn(sku, const.MODEL_PROFILES)
            self.assertNotIn(sku, const.APPLIANCE_MODELS)

    def test_h1162_family_power_only_appliance(self):
        for sku in ("H1162", "H1163", "H1167", "H1168"):
            self.assertIn(sku, const.SIMPLE_POWER_APPLIANCE_MODELS)
            self.assertNotIn(sku, const.MODEL_PROFILES)

    def test_segment_geometry_and_masks(self):
        expected = {"R617G": (15, 0x7FFF), "R1741": (8, 0xFF),
                    "R6861": (10, 0x3FF), "R2A80": (14, 0x3FFF),
                    "B7080": (4, 0xF), "B7081": (8, 0xFF),
                    "B7082": (6, 0x3F), "R707B": (9, 0x1FF),
                    "R707C": (12, 0xFFF), "H3700": (4, 0xF)}
        for sku, (count, mask) in expected.items():
            profile = const.get_profile(sku)
            self.assertEqual(
                (profile.segment_count, profile.whole_device_mask),
                (count, mask), sku)
        self.assertFalse(
            const.get_profile("R617G").supports_segment_color_temperature)
        self.assertTrue(
            const.get_profile("H3700").supports_segment_color_temperature)

    def test_partial_rows(self):
        r6842 = const.get_profile("R6842")
        self.assertTrue(r6842.supports_rgb)
        self.assertFalse(r6842.supports_color_temperature)
        for sku in ("H3010", "H3011", "H3012", "H3013"):
            profile = const.get_profile(sku)
            self.assertEqual(profile.command_operations,
                             frozenset({"power", "brightness"}))
            self.assertFalse(profile.supports_rgb)

    def test_pact_restriction_and_kelvin_overrides(self):
        # F3: pact outside the exact row (B7080 evidences (2,1)
        # only) is no-write restricted -- no generic
        # power/brightness fallback.
        restricted = const.device_profile("B7080", 1, 1)
        self.assertFalse(restricted.supports_rgb)
        self.assertEqual(restricted.command_operations, frozenset())
        # By-pact Kelvin overrides.
        self.assertEqual(
            const.device_profile("R617G", 1, 2).max_color_temp_kelvin,
            9000)
        self.assertEqual(
            const.device_profile("R617G", 1, 1).max_color_temp_kelvin,
            6500)
        self.assertEqual(
            const.device_profile("R707B", 3, 1).min_color_temp_kelvin,
            1000)
        # F3: unknown pact is restricted too, never the full row.
        unknown = const.device_profile("B7080", None, None)
        self.assertFalse(unknown.supports_rgb)
        self.assertEqual(unknown.command_operations, frozenset())
        self.assertTrue(const.device_profile("B7080", 2, 1).supports_rgb)

    def test_r1401_firmware_kelvin_override(self):
        base = const.device_profile("R1401", 1, 1, firmware="1.00.14")
        self.assertEqual(
            (base.min_color_temp_kelvin, base.max_color_temp_kelvin),
            (2700, 6500))
        wide = const.device_profile("R1401", 1, 1, firmware="1.00.15")
        self.assertEqual(
            (wide.min_color_temp_kelvin, wide.max_color_temp_kelvin),
            (1000, 10000))

    def test_model_kelvin_overrides_and_whole_bulb_frame(self):
        self.assertEqual(const.get_profile("R14A1").min_color_temp_kelvin,
                         1000)
        self.assertEqual(const.get_profile("R14C2").min_color_temp_kelvin,
                         2000)
        packet = adapter.build_colour_temperature(
            1000, (255, 255, 255), 1, "R14A1")
        self.assertEqual(packet[:3], bytes.fromhex("33050d"))
        with self.assertRaises(ValueError):
            adapter.build_colour_temperature(1000, (255, 255, 255), 1,
                                             "R14C0")

    def test_name_resolution_r_b_prefix(self):
        self.assertEqual(const.model_from_ble_name("Govee_R1501_ABCD"),
                         "R1501")
        self.assertEqual(const.model_from_ble_name("B7080_ABCD"), "B7080")
        self.assertIsNone(const.model_from_ble_name("Govee_R9999_ABCD"))


if __name__ == "__main__":
    unittest.main()
