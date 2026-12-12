"""Exact-fixture and stateful tests for appliance_family_protocol.

Offline only: no Home Assistant, no Bluetooth hardware, no network.
Fixtures are the APK serializer byte sequences (20-byte XOR envelope)
reconstructed in inventory-appliances.md.

Run: python3 -m unittest discover -s tests -v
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


afp = load("appliance_family_protocol")


def frame(pro, command, payload=b""):
    """Independent envelope builder for reply fixtures."""
    body = bytearray((pro, command)) + bytearray(payload)
    body.extend(bytes(19 - len(body)))
    checksum = 0
    for byte in body:
        checksum ^= byte
    return bytes(body) + bytes((checksum,))


class CapabilityTableTests(unittest.TestCase):
    def test_every_const_appliance_model_has_a_family_row(self):
        tree = ast.parse((PKG / "const.py").read_text())
        models = set()
        for node in tree.body:
            if isinstance(node, ast.Assign) and getattr(
                node.targets[0], "id", ""
            ) in ("ICE_MAKER_MODELS", "SIMPLE_POWER_APPLIANCE_MODELS"):
                models.update(e.value for e in node.value.args[0].elts)
        self.assertEqual(len(models), 57)
        for model in sorted(models):
            self.assertIsNotNone(afp.family_for_model(model), model)

    def test_unknown_model_is_unproven_not_a_sibling(self):
        self.assertIsNone(afp.family_for_model("H7199"))
        with self.assertRaises(afp.InsufficientEvidenceError):
            afp.build_gear_write("H7199", 1)

    def test_insufficient_families_offer_no_mode_write(self):
        for model in ("H7112", "H7106"):
            with self.assertRaises(afp.InsufficientEvidenceError):
                afp.build_mode_value_write(model, "gear", 1)

    def test_mode_tables_are_not_merged_across_packages(self):
        # H7105 auto=2/custom=5; H7111 auto=3/custom=2 (dex5 Mode.java each).
        self.assertEqual(afp.family_for_model("H7105").modes["auto"], 2)
        self.assertEqual(afp.family_for_model("H7111").modes["auto"], 3)
        self.assertEqual(afp.family_for_model("H7161").modes,
                         {"custom": 1, "atmosphere": 2})


class ExactPacketTests(unittest.TestCase):
    def test_gear_writes(self):
        self.assertEqual(afp.build_gear_write("H7111", 3).hex(),
                         "3305010300000000000000000000000000000034")
        # H7121/H7130 gear has no mode byte.
        self.assertEqual(afp.build_gear_write("H7121", 2).hex(),
                         "3305020000000000000000000000000000000034")
        self.assertEqual(afp.build_gear_write("H7130", 2).hex(),
                         "3305020000000000000000000000000000000034")

    def test_sync_pro_mode_writes(self):
        self.assertEqual(afp.build_mode_value_write("H7105", "auto").hex(),
                         "3a0502000000000000000000000000000000003d")
        self.assertEqual(afp.build_mode_value_write("H7129", "turbo").hex(),
                         "3a05070000000000000000000000000000000038")
        self.assertEqual(afp.build_mode_value_write("H7161", "atmosphere").hex(),
                         "3a0502000000000000000000000000000000003d")
        self.assertEqual(afp.build_mode_value_write("H7111", "sleep").hex(),
                         "3305050000000000000000000000000000000033")

    def test_mode_query(self):
        self.assertEqual(afp.build_mode_query("H7111").hex(),
                         "aa050000000000000000000000000000000000af")

    def test_auto_humidity_writes(self):
        self.assertEqual(
            afp.build_auto_humidity_write("H7141", 60, auto_close=True).hex(),
            "330503bc00000000000000000000000000000089")
        self.assertEqual(
            afp.build_auto_humidity_write(
                "H7150", 50, auto_close=True, comfortable=True).hex(),
            "33050301011388000000000000000000000000ae")
        with self.assertRaises(afp.InsufficientEvidenceError):
            afp.build_auto_humidity_write("H7151", 50)  # goodsType-gated

    def test_custom_mode_write(self):
        segments = (afp.CustomSegment(8, 60, 60), afp.CustomSegment(5, 60, 60),
                    afp.CustomSegment(2, 255, 255))
        self.assertEqual(afp.build_custom_mode_write("H7141", segments).hex(),
                         "3305020008003c003c05003c003c0200ff00ff3b")

    def test_heater_frames(self):
        self.assertEqual(
            afp.build_constant_temp_write(
                "H7135", is_open=True, auto_off_switch=1,
                target_temp_raw=7900, target_is_fahrenheit=True).hex(),
            "331a01019edc000000000000000000000000006b")
        self.assertEqual(
            afp.build_heater_auto_write(
                "H7132", variant="legacy", is_auto_off=True,
                target_temp_raw=7900, target_is_fahrenheit=True).hex(),
            "3a0503019edc000000000000000000000000007f")
        self.assertEqual(
            afp.build_heater_auto_write(
                "H7135", variant="h7135_new", is_auto_off=True,
                target_temp_raw=7900, target_is_fahrenheit=True,
                range_target=True, target_min_raw=7600, target_max_raw=7900,
                auto_off_run_mode=3).hex(),
            "3a050301871db01edc00000000000000000000d5")
        with self.assertRaises(afp.InsufficientEvidenceError):
            afp.build_constant_temp_write(
                "H7133", is_open=True, auto_off_switch=1, target_temp_raw=7900)

    def test_kettle_frames(self):
        self.assertEqual(
            afp.build_keep_warm_write("H7170", is_keep_warm=True,
                                      set_minutes=120).hex(),
            "3322010078000000000000000000000000000068")
        self.assertEqual(
            afp.build_keep_warm_write("H7175", is_keep_warm=True,
                                      set_minutes=120).hex(),
            "3a22010078000000000000000000000000000061")
        self.assertEqual(
            afp.build_kettle_mode_temp_write("H7175", "green_tea", 80).hex(),
            "3a05021f40000000000000000000000000000062")
        self.assertEqual(
            afp.build_delay_start_write(
                "H7170", is_on=True, set_minutes=30,
                timestamp=1700000000).hex(),
            "332301001e6553f10000000000000000000000c8")
        with self.assertRaises(afp.InsufficientEvidenceError):
            afp.build_kettle_mode_temp_write("H7170", "green_tea", 80)

    def test_timer_frames(self):
        timer = afp.TimerGroup(1, True, True, 7, 30, 0x7F, 1, 2)
        self.assertEqual(
            afp.build_timer_group_write("H7122", timer, area=0).hex(),
            "33130181071e7f010200000000000000000000c5")
        timer = afp.TimerGroup(0, True, False, 22, 0, 0x40, 3, 0)
        self.assertEqual(afp.build_timer_group_write("H7135", timer).hex(),
                         "33130080160040030000000000000000000000f5")
        self.assertEqual(
            afp.enable_and_switch_byte(enable=True, open_=True, shake=True),
            0x89)

    def test_setting_and_lock_frames(self):
        self.assertEqual(afp.build_shake_write("H7111", True).hex(),
                         "331f01010000000000000000000000000000002c")
        self.assertEqual(
            afp.build_h7105_shake_write(
                afp.H7105Shake(True, 2, 60, 90.0, 1)).hex(),
            "331d01023c038401000000000000000000000097")
        self.assertEqual(afp.build_child_lock_write("H7121", True).hex(),
                         "3310010000000000000000000000000000000022")
        self.assertEqual(afp.build_child_lock_write("H7150", True).hex(),
                         "331f02010000000000000000000000000000002f")
        self.assertEqual(afp.build_ice_size_write("H7172", 2).hex(),
                         "3305020000000000000000000000000000000034")


class ParserTests(unittest.TestCase):
    def test_mode_reply_selector_and_direct_shapes(self):
        state = afp.parse_mode_reply(frame(0xAA, 0x05, bytes((0, 1, 3))), "H7111")
        self.assertEqual((state.mode, state.value), ("gear", 3))
        state = afp.parse_mode_reply(frame(0xAA, 0x05, bytes((5, 0))), "H7111")
        self.assertEqual((state.mode, state.value), ("sleep", 0))
        # Unknown mode byte is reported, not coerced to gear.
        state = afp.parse_mode_reply(frame(0xAA, 0x05, bytes((0, 42, 1))), "H7111")
        self.assertIsNone(state.mode)
        self.assertEqual(state.mode_byte, 42)

    def test_bad_checksum_and_wrong_command_rejected(self):
        good = frame(0xAA, 0x05, bytes((0, 1, 3)))
        bad = good[:19] + bytes((good[19] ^ 0xFF,))
        self.assertIsNone(afp.parse_mode_reply(bad, "H7111"))
        self.assertIsNone(afp.parse_mode_reply(frame(0xAA, 0x01, b"\x01"), "H7111"))
        self.assertIsNone(afp.parse_frame(b"\xaa\x05"))

    def test_write_ack(self):
        self.assertTrue(afp.write_ack_success(frame(0x33, 0x05, b"\x00"), 0x05))
        self.assertFalse(afp.write_ack_success(frame(0x33, 0x05, b"\x01"), 0x05))
        self.assertIsNone(afp.write_ack_success(frame(0xAA, 0x05, b"\x00"), 0x05))

    def test_auto_humidity_round_trip(self):
        reply = frame(0xAA, 0x05, bytes((3, 0xBC)))
        state = afp.parse_auto_humidity_reply(reply, "H7141")
        self.assertEqual((state.target_pct, state.auto_close), (60, True))
        reply = frame(0xAA, 0x05, bytes((3, 1, 1, 0x13, 0x88)))
        state = afp.parse_auto_humidity_reply(reply, "H7150")
        self.assertEqual((state.target_pct, state.auto_close, state.comfortable),
                         (50, True, True))

    def test_custom_round_trip(self):
        segments = (afp.CustomSegment(8, 60, 60), afp.CustomSegment(5, 60, 60),
                    afp.CustomSegment(2, 255, 255))
        write = afp.build_custom_mode_write("H7141", segments)
        reply = frame(0xAA, 0x05, write[2:19])
        high, low, parsed = afp.parse_custom_mode_reply(reply, "H7141")
        self.assertEqual((high, low, parsed), (0, 0, segments))

    def test_constant_temp_and_keep_warm_parse(self):
        state = afp.parse_constant_temp_reply(
            frame(0xAA, 0x1A, bytes((1, 1, 0x9E, 0xDC))))
        self.assertEqual(
            (state.is_open, state.target_temp_raw, state.target_is_fahrenheit),
            (True, 7900, True))
        state = afp.parse_keep_warm_reply(
            frame(0xAA, 0x22, bytes((1, 0x00, 0x78, 0x00))))
        self.assertEqual((state.is_keep_warm, state.set_minutes), (True, 120))

    def test_timer_air_filter_parsers(self):
        timer = afp.parse_timer_group_reply(
            frame(0xAA, 0x13, bytes((1, 0x81, 7, 30, 0x7F, 1, 2))))
        self.assertEqual((timer.group, timer.enable, timer.open_, timer.hour),
                         (1, True, True, 7))
        air = afp.parse_air_quality_reply(
            frame(0xAA, 0x19, bytes((0x00, 0x7B, 2, 55))))
        self.assertEqual((air.air_value, air.air_status, air.percent_value),
                         (123, 2, 55))
        filt = afp.parse_filter_reply(frame(0xAA, 0x19, bytes((1, 40))), "H7121")
        self.assertEqual((filt.needs_replacement, filt.values), (True, (40,)))

    def test_shake_and_setting_parsers(self):
        shake = afp.parse_h7105_shake_reply(
            frame(0xAA, 0x1D, bytes((1, 2, 60, 0x03, 0x84, 1))))
        self.assertEqual((shake.is_switch, shake.speed, shake.center_axle_angle),
                         (True, 2, 90.0))
        self.assertTrue(afp.parse_setting_reply(
            frame(0xAA, 0x1F, bytes((1, 1))), 1))
        self.assertIsNone(afp.parse_setting_reply(
            frame(0xAA, 0x1F, bytes((2, 1))), 1))
        self.assertEqual(
            afp.parse_common_switch_reply(
                frame(0xAA, 0x1F, bytes((0, 1, 0, 0, 0, 0, 0, 0))), "H7105"),
            (True, True))


class StatefulSessionTests(unittest.TestCase):
    def test_write_query_reply_sequence(self):
        session = afp.ApplianceFamilySession("H7111")
        self.assertIsNone(session.current_mode)
        write = session.gear_write(3)
        self.assertEqual(write.hex(),
                         "3305010300000000000000000000000000000034")
        self.assertEqual(session.pending_write, write)
        self.assertEqual(session.mode_query().hex(),
                         "aa050000000000000000000000000000000000af")
        # Unrelated reply does not clear pending state.
        self.assertIsNone(session.feed_reply(frame(0xAA, 0x01, b"\x01")))
        self.assertIsNotNone(session.pending_write)
        state = session.feed_reply(frame(0xAA, 0x05, bytes((0, 1, 3))))
        self.assertEqual(state.mode, "gear")
        self.assertEqual(session.current_mode, "gear")
        self.assertEqual(session.current_value, 3)
        self.assertIsNone(session.pending_write)
        self.assertEqual((session.writes_sent, session.replies_seen), (1, 1))

    def test_session_mode_change_and_unknown_model(self):
        session = afp.ApplianceFamilySession("H7129")
        session.mode_write("turbo")
        session.feed_reply(frame(0xAA, 0x05, bytes((0, 7, 0))))
        self.assertEqual(session.current_mode, "turbo")
        with self.assertRaises(afp.InsufficientEvidenceError):
            afp.ApplianceFamilySession("H7199")


if __name__ == "__main__":
    unittest.main()
