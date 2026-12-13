"""Slice B: APK semantics / models / licences (2026-12-12 audit).

Pins the evidenced fixes only:
- H5089 total switch: cmd 0x02 payload untraced in 7.6.21 (no
  Controller4TotalSwitch class), builder refuses instead of
  sending mask-all or an invented 33 02 <0|1>.
- H60B0: CT frame is bottom-zone, ripple is top-zone; whole-light
  CT is not claimed.
- H5107: humidity-calibration flag is bit2 (0x04), long-life
  bit1 (0x02), gateway warning = not bit3 (0x08).
- Generic lights: 382 catalogue-derived (61+321), 440 total (incl. H619Z explicit);
  sibling rows H5161/H618C/H617F source-derived; H6138 basic-only
  with richer evidence recorded not ported; H1232/H1252 explicit
  experimental ceiling profiles (2026-12-13).
- Appliance builders refuse unevidenced combinations.
- Licences/NOTICE: Bluetooth-Devices is Apache-2.0, not MIT.

Offline only.  Run: python3 -m unittest tests.test_apk_semantics_fixes
"""

import ast
import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def const_ast():
    """const.py cannot import offline (HA package init via
    music_semantics), so recount from its AST like test_packaging."""
    tree = ast.parse((PKG / "const.py").read_text())
    assigns = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name):
            assigns[node.targets[0].id] = node.value
        elif isinstance(node, ast.AnnAssign) \
                and isinstance(node.target, ast.Name) \
                and node.value is not None:
            assigns[node.target.id] = node.value
    return assigns


def _tuple_strings(node):
    return [elt.value for elt in node.elts
            if isinstance(elt, ast.Constant)]


plug = load("plug_protocol")
community = load("community_family_protocol")
ports = load("community_ports_protocol")
sensor_family = load("sensor_family_protocol")
light_family = load("light_family_protocol")
appliance = load("appliance_family_protocol")
CONST = const_ast()
CONST_TEXT = (PKG / "const.py").read_text()


class H5089Tests(unittest.TestCase):
    def test_total_switch_traced_cmd02(self):
        # Payload traced 2026-12-13: Controller4TotalSwitch q()=[on].
        frame = plug.build_total_switch_write_frame("H5089", True)
        self.assertEqual(frame[:3].hex(), "330201")

    def test_night_light_traced_cmd1b(self):
        frame = plug.build_night_light_write_frame("H5089", True)
        self.assertEqual(frame[:5].hex(), "331b010101")

    def test_per_outlet_mask_frames_still_build(self):
        frame = plug.build_switch_write_frame("H5089", True, outlet=0)
        self.assertEqual(frame[:3].hex(), "330111")

    def test_other_mask_plug_total_still_mask_all(self):
        frame = plug.build_total_switch_write_frame("H5082", True)
        self.assertEqual(frame[:3].hex(), "3301ff")

    def test_h5161_source_derived_h5160_implementable(self):
        self.assertEqual(
            plug.MODEL_CAPABILITIES["H5161"].verdict, "source_derived")
        self.assertEqual(
            plug.MODEL_CAPABILITIES["H5160"].verdict, "implementable")
        self.assertEqual(
            community.STRIP_CAPABILITIES["H5161"].verdict,
            "source_derived")
        self.assertEqual(
            community.STRIP_CAPABILITIES["H5160"].verdict,
            "implementable")


class H60B0Tests(unittest.TestCase):
    def test_ct_frame_is_bottom_zone(self):
        frame = ports.build_h60b0_ct_frame(4000)
        self.assertEqual(frame[:5].hex(), "33052c0303")
        self.assertEqual(ports.H60B0_ZONE_BOTTOM, 0x03)
        self.assertEqual(ports.parse_h60b0_ct_frame(frame), 4000)

    def test_ripple_frame_is_top_zone(self):
        frame = ports.build_h60b0_ripple_flow_frame(7)
        self.assertEqual(frame[:6].hex(), "33052c010307")
        self.assertEqual(ports.H60B0_ZONE_TOP, 0x01)

    def test_profile_does_not_claim_whole_light_ct(self):
        block = CONST_TEXT[CONST_TEXT.index('"H60B0"'):]
        block = block[:block.index("\n    ),")]
        self.assertIn("supports_color_temperature=False", block)
        self.assertIn("supports_h60b0_native_frames=True", block)
        self.assertIn("BOTTOM-zone", block)

    def test_number_entities_labelled_by_zone(self):
        text = (PKG / "number.py").read_text()
        self.assertIn("Top light ripple flow speed", text)
        self.assertIn("Bottom light colour temperature", text)
        self.assertIn("_h60b0_bottom_color_temperature", text)
        self.assertIn("_h60b0_ripple_flow_speed", text)  # stable id


def _h5107_frame(flags):
    # 17-byte status body: [0] sno, [1] 0xF1, [2] online+battery,
    # [3:6] packed temp/humidity, [6:10] epoch BE, [12] signal,
    # [13:16] calibration pair, [16] flags.
    body = bytearray(17)
    body[0] = 1
    body[1] = 0xF1
    body[2] = 0x80 | 90
    body[3:6] = bytes((0x02, 0x71, 0x00))
    body[6:10] = (1_700_000_000).to_bytes(4, "big")
    body[12] = 0xC0
    body[16] = flags
    return bytes(body)


class H5107Tests(unittest.TestCase):
    def test_flag_bits_independent(self):
        # All clear: cal/long-life enabled, gateway warning ON
        # (warning = not bit3), power-save off.
        st = sensor_family.parse_h5107_status_frame(_h5107_frame(0x00))
        self.assertTrue(st.temperature_calibration_enabled)
        self.assertTrue(st.humidity_calibration_enabled)
        self.assertTrue(st.long_life_enabled)
        self.assertTrue(st.gateway_warning)
        self.assertFalse(st.power_save)
        # Bit2 only: humidity cal disabled, long-life untouched.
        st = sensor_family.parse_h5107_status_frame(_h5107_frame(0x04))
        self.assertFalse(st.humidity_calibration_enabled)
        self.assertTrue(st.long_life_enabled)
        # Bit1 only: long-life disabled, humidity cal untouched.
        st = sensor_family.parse_h5107_status_frame(_h5107_frame(0x02))
        self.assertFalse(st.long_life_enabled)
        self.assertTrue(st.humidity_calibration_enabled)
        # Bit0 + bit3 + bit7.
        st = sensor_family.parse_h5107_status_frame(_h5107_frame(0x89))
        self.assertFalse(st.temperature_calibration_enabled)
        self.assertFalse(st.gateway_warning)
        self.assertTrue(st.power_save)

    def test_gateway_warning_descriptor_present(self):
        state = sensor_family.FamilySensorState(
            model="H5107",
            h5107_status={1: sensor_family.parse_h5107_status_frame(
                _h5107_frame(0x00))},
        )
        keys = [d.unique_suffix for d in
                sensor_family.family_entity_descriptors(state)]
        self.assertIn("sub_1_gateway_warning", keys)


class GenericLightTests(unittest.TestCase):
    def test_recount_369_generic_467_total(self):
        legacy = _tuple_strings(CONST["_LEGACY_GENERIC_RGB_MODELS"])
        homebridge = _tuple_strings(
            CONST["_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS"])
        self.assertEqual(len(legacy), 54)
        self.assertEqual(len(homebridge), 315)
        generic = set(legacy) | set(homebridge)
        self.assertEqual(len(generic), 369)
        explicit = [k.value for k in CONST["MODEL_PROFILES"].keys
                    if isinstance(k, ast.Constant)]
        self.assertEqual(len(explicit), 40)  # incl. H619Z
        self.assertFalse(set(explicit) & generic)
        # Explicit profiles assigned after the generic update block
        # (MODEL_PROFILES["H..."] = ...): H3001 + H615B specials, the
        # 14 batch-1 teh-hippo ports, the 4 worker-a H6181-family
        # ports, and the 4 batch-1 grammar-port profiles
        # (H1771/H1AB2/H705A/H607C, 2026-12-13).
        tree = ast.parse(CONST_TEXT)
        subscript = {
            node.targets[0].slice.value
            for node in tree.body
            if isinstance(node, ast.Assign)
            and isinstance(node.targets[0], ast.Subscript)
            and getattr(node.targets[0].value, "id", "") == "MODEL_PROFILES"
            and isinstance(node.targets[0].slice, ast.Constant)
        }
        self.assertEqual(subscript, {
            "H3001", "H615B",
            "H6127", "H61E5", "H7029", "H70C2",
            "H1A43", "H6020", "H60B2", "H6117", "H612A",
            "H618A", "H619A", "H605C", "H8604", "H6093",
            "H6138", "H6139", "H6159", "H6182",
            "H1771", "H1AB2", "H705A", "H607C",
            "R16D0",  # investigation batch 1 exact-row profile
            # Batch 5 omitted-investigation rows (26).
            "R1501", "R14C2", "R14C0", "R14A1", "R14C1", "R1401",
            "R14B1", "H14B1", "R6842", "R617G", "H617G", "R618D",
            "R1741", "R6861", "R2A80", "R2A81", "B7080", "B7081",
            "B7082", "R707B", "R707C", "H3700", "H3010", "H3011",
            "H3012", "H3013",
            # Queue-A device-music profiles (5).
            "H6057", "H6078", "H7033", "H7037", "H610B",
        })
        self.assertFalse(subscript & generic)
        # + H1232/H1252 ceiling profiles.
        self.assertEqual(
            len(explicit) + len(generic) + len(subscript) + 2, 467)
        self.assertIn("H6138", subscript)
        for model in ("H6138", "H6139", "H6159", "H6182"):
            self.assertNotIn(model, generic)
        for model in ("H1232", "H1252"):
            self.assertNotIn(model, generic)

    def test_generic_catalogue_derived_not_supported(self):
        self.assertIn(
            'CATALOGUE_DERIVED = "catalogue-derived"', CONST_TEXT)
        self.assertIn('SOURCE_DERIVED = "source-derived"', CONST_TEXT)
        generic_block = CONST_TEXT[
            CONST_TEXT.index("MODEL_PROFILES.update"):]
        generic_block = generic_block[
            :generic_block.index("BLE_DISCOVERABLE_MODELS")]
        self.assertIn(
            "support_quality=SupportQuality.CATALOGUE_DERIVED",
            generic_block)
        self.assertNotIn(
            "support_quality=SupportQuality.SUPPORTED",
            generic_block)

    def test_sibling_profiles_source_derived(self):
        for model, ic in (("H618C", 30), ("H617F", 45)):
            block = CONST_TEXT[CONST_TEXT.index(f'"{model}"'):]
            block = block[:block.index("\n    ),")]
            self.assertIn(
                "support_quality=SupportQuality.SOURCE_DERIVED",
                block, model)
            self.assertIn(f"physical_ic_count={ic}", block, model)
            self.assertIn("confirmation_issue=None", block, model)

    def test_light_family_counts_and_registry(self):
        rows = {r.family: r.models
                for r in light_family.FAMILY_VERDICTS}
        self.assertEqual(rows["ble_legacy_generic_rgb"], 369)
        self.assertEqual(
            rows["ble_scene_music_segment_generic"], 369)
        for model in ("H618C", "H617F", "H5161"):
            self.assertIn(
                model, light_family.KNOWN_RICHER_EVIDENCE_NOT_PORTED)


class ApplianceRefusalTests(unittest.TestCase):
    def assertRefuses(self, fn, *args, **kwargs):
        with self.assertRaises(
                appliance.InsufficientEvidenceError):
            fn(*args, **kwargs)

    def test_mode_value_refusals(self):
        b = appliance.build_mode_value_write
        self.assertRefuses(b, "H7122", "custom", 0)
        self.assertRefuses(b, "H7132", "auto", 0)      # gated heater
        self.assertRefuses(b, "H7141", "auto", 0)      # auto-humidity
        self.assertRefuses(b, "H7173", "boil", 0)      # kettle
        self.assertRefuses(b, "H7149", "auto", 0)      # gear only
        self.assertRefuses(b, "H7126", "sleep", 0)     # gear only
        self.assertRefuses(b, "H7111", "sleep", 3)     # value must be 0
        # Evidenced forms still build.
        self.assertTrue(b("H7105", "auto", 0))
        self.assertTrue(b("H7111", "sleep", 0))
        self.assertTrue(b("H7149", "gear", 1))

    def test_mode_query_refusals(self):
        q = appliance.build_mode_query
        self.assertRefuses(q, "H7149", 0)
        self.assertRefuses(q, "H7122", 99)
        self.assertRefuses(q, "H7173", 2)
        self.assertTrue(q("H7173", 0))  # mode-temp readback
        self.assertTrue(q("H7141", 3))   # auto-humidity selector
        self.assertTrue(q("H7122", 0))

    def test_auto_humidity_comfortable_refused_on_simple(self):
        self.assertRefuses(
            appliance.build_auto_humidity_write, "H7141", 50,
            comfortable=True)
        self.assertTrue(appliance.build_auto_humidity_write(
            "H7141", 50))
        with self.assertRaises(ValueError):
            appliance.build_auto_humidity_write("H7141", True)

    def test_heater_auto_variant_family(self):
        h = appliance.build_heater_auto_write
        kw = dict(is_auto_off=True, target_temp_raw=700)
        self.assertRefuses(h, "H7133", variant="legacy", **kw)
        self.assertRefuses(h, "H7132", variant="h7135_new", **kw)
        self.assertRefuses(h, "H7136", variant="legacy", **kw)
        self.assertRefuses(
            h, "H7132", variant="legacy", range_target=True, **kw)
        self.assertTrue(h("H7132", variant="legacy", **kw))
        self.assertTrue(h(
            "H7135", variant="h7135_new", range_target=True,
            target_min_raw=600, target_max_raw=800, **kw))

    def test_constant_temp_validation(self):
        c = appliance.build_constant_temp_write
        self.assertRefuses(
            c, "H7132", is_open=True, auto_off_switch=2,
            target_temp_raw=700)
        with self.assertRaises(ValueError):
            c("H7132", is_open=True, auto_off_switch=1,
              target_temp_raw=0x8000)
        self.assertTrue(c(
            "H7132", is_open=True, auto_off_switch=1,
            target_temp_raw=700))

    def test_setting_sub_exact_only(self):
        w = appliance.build_setting_switch_write
        q = appliance.build_setting_query
        self.assertTrue(w("H7150", 2, True))          # lock
        self.assertTrue(w("H7111", 1, True))          # shake
        self.assertRefuses(w, "H7150", 5, True)       # unknown sub
        self.assertRefuses(w, "H7173", 2, True)       # no sub evidence
        self.assertRefuses(w, "H7150", 2, True, sync=True)
        self.assertRefuses(w, "H7151", 2, True)       # flag-dependent
        self.assertTrue(w("H7151", 2, True, sync=False))
        self.assertTrue(q("H7150", 2))
        self.assertRefuses(q, "H7150", 9)

    def test_timer_parse_open_bit_and_validation(self):
        def frame(enable, hour=7, minute=30, mode=1):
            body = bytes((1, enable, hour, minute, 0x7F, mode, 2))
            return appliance.build_frame(0xAA, appliance.CMD_TIMER_GROUP, body)

        parsed = appliance.parse_timer_group_reply(frame(0x89))
        self.assertTrue(parsed.enable)
        self.assertTrue(parsed.open_)   # shake bit must not hide open
        self.assertTrue(parsed.shake)
        self.assertIsNone(
            appliance.parse_timer_group_reply(frame(0xC1)))  # unused bit
        self.assertIsNone(
            appliance.parse_timer_group_reply(frame(0x81, hour=24)))
        self.assertIsNone(
            appliance.parse_timer_group_reply(frame(0x81, minute=60)))
        self.assertIsNone(appliance.parse_timer_group_reply(
            frame(0x81, mode=9), model="H7122"))
        self.assertIsNotNone(appliance.parse_timer_group_reply(
            frame(0x81), model="H7122"))

    def test_timer_write_mode_validation(self):
        bad = appliance.TimerGroup(0, True, True, 7, 30, 0x7F, 9, 0)
        self.assertRefuses(
            appliance.build_timer_group_write, "H7122", bad)


class LicenceTests(unittest.TestCase):
    def test_licence_files_and_notice(self):
        cc = PKG
        for name in (
                "LICENSE.bluetooth-devices-Apache-2.0",
                "LICENSE.lasswellt-MIT",
                "LICENSE.digital-homesteaders-MIT",
                "LICENSE.mezzle-MIT",
                "LICENSE.virtuald-Apache-2.0",
                "LICENSE.haileyok-MIT",
                "LICENSE.teh-hippo-MIT"):
            self.assertTrue((cc / name).is_file(), name)
        notice = (ROOT / "NOTICE").read_text()
        for needle in ("Bluetooth-Devices", "Apache",
                       "lasswellt", "digital-homesteaders",
                       "Mezzle", "virtuald", "haileyok",
                       "Laserology", "govee-local-api"):
            self.assertIn(needle, notice)
        self.assertIn("Florian Lagg",
                      (cc / "LICENSE.lasswellt-MIT").read_text())
        self.assertIn(
            "Martin Meredith",
            (cc / "LICENSE.mezzle-MIT").read_text())
        self.assertIn(
            "Digital Homesteaders",
            (cc / "LICENSE.digital-homesteaders-MIT").read_text())

    def test_bluetooth_devices_not_called_mit(self):
        text = (PKG / "sensor_protocol.py").read_text()
        self.assertNotIn("MIT-licensed\n``Bluetooth-Devices", text)
        self.assertNotIn("MIT reference parser", text)
        self.assertIn("Apache-2.0", text)


if __name__ == "__main__":
    unittest.main()
