"""Offline tests for plug_protocol (H508x BLE smart plugs).

Exact hex fixtures are derived from the APK layouts cited in
plug_protocol.py: 20-byte frames, pro 0x33 write / 0xAA read / 0xEE
notify, XOR checksum in byte 19, mask switch byte (h5080 package),
plain 1/0 switch byte (H5086), secret key cmd 0xB1 read / 0xB2 check
with an 8-byte token, electric cmd 0x19 big-endian fields.
No Home Assistant, no Bluetooth hardware, no network.

Run: python3 -m unittest discover -s tests -v
"""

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


plug = load("plug_protocol")

TOKEN = bytes(range(1, 9))  # 01..08, fixture only -- not a real token
# Electric payload: runtime raw 3600, energy raw 12345, 120.50 V,
# 1.50 A, 180.00 W (big-endian fields, see plug_protocol).
ELECTRIC_PAYLOAD = bytes.fromhex("000e10" "003039" "2f12" "0096" "004650")


def hx(frame):
    return frame.hex()


class FrameTests(unittest.TestCase):
    def test_exact_switch_frames_h5080_mask(self):
        self.assertEqual(
            hx(plug.build_switch_write_frame("H5080", True)),
            "3301110000000000000000000000000000000023",
        )
        self.assertEqual(
            hx(plug.build_switch_write_frame("H5080", False)),
            "3301100000000000000000000000000000000022",
        )

    def test_exact_multi_outlet_and_all_frames(self):
        self.assertEqual(
            hx(plug.build_switch_write_frame("H5082", True, outlet=1)),
            "3301220000000000000000000000000000000010",
        )
        self.assertEqual(
            hx(plug.build_switch_write_frame("H5082", True, outlet=None)),
            "3301ff00000000000000000000000000000000cd",
        )
        self.assertEqual(plug.mask_switch_byte(False, None), 0xF0)
        self.assertEqual(plug.mask_switch_byte(True, 2), 0x44)
        self.assertEqual(plug.mask_switch_byte(False, 2), 0x40)

    def test_exact_h5086_plain_switch_frame_differs_from_mask(self):
        self.assertEqual(
            hx(plug.build_switch_write_frame("H5086", True)),
            "3301010000000000000000000000000000000033",
        )
        self.assertEqual(plug.build_switch_write_frame("H5086", False)[2], 0)

    def test_exact_read_frames(self):
        self.assertEqual(
            hx(plug.build_switch_read_frame("H5083")),
            "aa010000000000000000000000000000000000ab",
        )
        self.assertEqual(
            hx(plug.build_read_secret_key_frame()),
            "aab100000000000000000000000000000000001b",
        )
        self.assertEqual(
            hx(plug.build_electric_read_frame()),
            "aa190000000000000000000000000000000000b3",
        )

    def test_checksum_and_parse_round_trip(self):
        frame = plug.build_frame(0x33, 0x01, b"\x11")
        self.assertEqual(len(frame), 20)
        parsed = plug.parse_frame(frame)
        self.assertEqual((parsed.pro_type, parsed.command_type), (0x33, 0x01))
        self.assertEqual(parsed.payload[0], 0x11)
        bad = bytearray(frame)
        bad[19] ^= 0xFF
        with self.assertRaises(ValueError):
            plug.parse_frame(bytes(bad))
        self.assertIsNone(plug.try_parse_frame(bytes(bad)))
        # Tolerant mode exists for the APK's unverified notify path.
        self.assertIsNotNone(
            plug.try_parse_frame(bytes(bad), verify_checksum=False)
        )
        with self.assertRaises(ValueError):
            plug.parse_frame(b"\x33\x01\x11")
        with self.assertRaises(ValueError):
            plug.build_frame(0x33, 0x01, bytes(18))

    def test_write_ack(self):
        ok = bytes.fromhex("3301000000000000000000000000000000000032")
        fail = bytes.fromhex("3301010000000000000000000000000000000033")
        self.assertTrue(plug.parse_write_ack(ok))
        self.assertFalse(plug.parse_write_ack(fail))


class SecretKeyTests(unittest.TestCase):
    def test_exact_check_frame_and_base64_storage_form(self):
        self.assertEqual(
            hx(plug.build_check_secret_key_frame(TOKEN)),
            "33b2010203040506070800000000000000000089",
        )
        encoded = plug.secret_token_to_base64(TOKEN)
        self.assertEqual(plug.secret_token_from_base64(encoded), TOKEN)
        self.assertEqual(
            plug.build_check_secret_key_frame(encoded),
            plug.build_check_secret_key_frame(TOKEN),
        )

    def test_parse_secret_response(self):
        frame = bytes.fromhex("aab1010102030405060708000000000000000012")
        self.assertEqual(plug.parse_secret_key_response(frame), TOKEN)
        refused = plug.build_frame(0xAA, 0xB1, b"\x00" + TOKEN)
        self.assertIsNone(plug.parse_secret_key_response(refused))
        with self.assertRaises(ValueError):
            plug.parse_secret_key_response(plug.build_switch_read_frame("H5080"))

    def test_token_length_enforced(self):
        with self.assertRaises(ValueError):
            plug.build_check_secret_key_frame(b"\x01\x02")
        with self.assertRaises(ValueError):
            plug.secret_token_from_base64("not base64!!")


class SwitchParseTests(unittest.TestCase):
    def test_mask_bitfield_parse(self):
        frame = bytes.fromhex("aa010500000000000000000000000000000000ae")
        self.assertEqual(plug.parse_switch_frame("H5089", frame), (True, False))
        self.assertEqual(plug.parse_switch_frame("H5080", frame), (True,))

    def test_plain_parse_h5086(self):
        on = plug.build_frame(0xAA, 0x01, b"\x01")
        off = plug.build_frame(0xAA, 0x01, b"\x00")
        # A mask byte must not read as "on" for H5086 (payload == 1 only).
        mask = plug.build_frame(0xAA, 0x01, b"\x11")
        self.assertEqual(plug.parse_switch_frame("H5086", on), (True,))
        self.assertEqual(plug.parse_switch_frame("H5086", off), (False,))
        self.assertEqual(plug.parse_switch_frame("H5086", mask), (False,))

    def test_outlet_validation(self):
        with self.assertRaises(ValueError):
            plug.build_switch_write_frame("H5080", True, outlet=1)
        with self.assertRaises(ValueError):
            plug.build_switch_write_frame("H5082", True, outlet=3)
        with self.assertRaises(ValueError):
            plug.build_switch_write_frame("H5086", True, outlet=1)
        with self.assertRaises(ValueError):
            plug.mask_switch_byte(True, 7)


class ElectricTests(unittest.TestCase):
    def test_exact_reply_and_notify_parse(self):
        reply = bytes.fromhex("aa19000e100030392f1200960046500000000019")
        notify = bytes.fromhex("ee19000e100030392f120096004650000000005d")
        for frame in (reply, notify):
            reading = plug.parse_electric_frame(frame)
            self.assertEqual(reading.runtime_raw, 3600)
            self.assertEqual(reading.runtime_minutes, 60)
            self.assertAlmostEqual(reading.energy_kwh, 1.2345)
            self.assertAlmostEqual(reading.voltage_v, 120.50)
            self.assertAlmostEqual(reading.current_a, 1.50)
            self.assertAlmostEqual(reading.power_w, 180.00)
            # PF is derived P/(V*A), not a wire field.
            self.assertAlmostEqual(
                reading.derived_power_factor, 180.0 / (120.5 * 1.5)
            )

    def test_zero_load_power_factor_is_none(self):
        reading = plug.parse_electric_payload(bytes(13))
        self.assertEqual(reading.power_w, 0.0)
        self.assertIsNone(reading.derived_power_factor)

    def test_short_payload_rejected(self):
        with self.assertRaises(ValueError):
            plug.parse_electric_payload(b"\x00" * 12)


class CapabilityTests(unittest.TestCase):
    def test_table_verdicts(self):
        self.assertEqual(plug.capability_for("h5086").energy, True)
        self.assertEqual(plug.capability_for("H5082").outlets, 2)
        self.assertEqual(plug.capability_for("H5089").goods_type, 307)
        self.assertEqual(
            plug.capability_for("H5085").verdict, "implementable_matter_gated"
        )
        self.assertEqual(
            plug.capability_for("H5081").verdict, "insufficient_evidence"
        )

    def test_insufficient_and_unknown_models_refused(self):
        with self.assertRaises(ValueError):
            plug.build_switch_write_frame("H5081", True)
        with self.assertRaises(ValueError):
            plug.build_switch_write_frame("H9999", True)
        with self.assertRaises(ValueError):
            plug.PlugSessionState("H5081")


class SessionStateTests(unittest.TestCase):
    def test_auth_handshake_flow(self):
        state = plug.PlugSessionState("H5083")
        self.assertEqual(state.read_secret_key_frame(),
                         plug.build_read_secret_key_frame())
        event = state.apply_frame(
            bytes.fromhex("aab1010102030405060708000000000000000012")
        )
        self.assertEqual(event.kind, "secret_key")
        self.assertTrue(event.secret_token_received)
        self.assertNotIn(TOKEN.hex(), repr(state))
        self.assertEqual(
            hx(state.check_secret_key_frame()),
            "33b2010203040506070800000000000000000089",
        )
        ack = plug.build_frame(0x33, 0xB2, b"\x00")
        event = state.apply_frame(ack)
        self.assertEqual(event.kind, "auth_result")
        self.assertTrue(state.authenticated)
        nack = plug.build_frame(0x33, 0xB2, b"\x01")
        state.apply_frame(nack)
        self.assertFalse(state.authenticated)

    def test_secret_refusal_keeps_no_token(self):
        state = plug.PlugSessionState("H5080")
        event = state.apply_frame(plug.build_frame(0xAA, 0xB1, b"\x00" + TOKEN))
        self.assertEqual(event.kind, "secret_key_refused")
        self.assertIsNone(state.secret_token)
        with self.assertRaises(ValueError):
            state.check_secret_key_frame()

    def test_switch_write_applies_only_on_ack(self):
        state = plug.PlugSessionState("H5082")
        state.apply_frame(plug.build_frame(0xAA, 0x01, b"\x01"))
        self.assertEqual(state.switch_states, (True, False))
        state.switch_write_frame(True, outlet=1)
        # Not applied until the plug acks.
        self.assertEqual(state.switch_states, (True, False))
        event = state.apply_frame(plug.build_frame(0x33, 0x01, b"\x01"))
        self.assertFalse(event.write_success)
        self.assertEqual(state.switch_states, (True, False))
        state.switch_write_frame(True, outlet=1)
        event = state.apply_frame(plug.build_frame(0x33, 0x01, b"\x00"))
        self.assertTrue(event.write_success)
        self.assertEqual(state.switch_states, (True, True))
        state.switch_write_frame(False, outlet=None)
        state.apply_frame(plug.build_frame(0x33, 0x01, b"\x00"))
        self.assertEqual(state.switch_states, (False, False))

    def test_read_and_heartbeat_override_pending(self):
        state = plug.PlugSessionState("H5080")
        state.switch_write_frame(True)
        event = state.apply_frame(plug.build_frame(0xAA, 0x01, b"\x00"))
        self.assertEqual(event.kind, "switch_state")
        self.assertEqual(state.switch_states, (False,))

    def test_electric_notify_and_wifi_notify(self):
        state = plug.PlugSessionState("H5086")
        event = state.apply_frame(
            bytes.fromhex("ee19000e100030392f120096004650000000005d")
        )
        self.assertEqual(event.kind, "notify_electric")
        self.assertAlmostEqual(state.electric.power_w, 180.0)
        wifi = plug.build_frame(0xEE, 0x11, b"\x00")
        event = state.apply_frame(wifi)
        self.assertEqual(event.kind, "notify_wifi")
        self.assertTrue(state.wifi_connected)
        wifi_off = plug.build_frame(0xEE, 0x11, b"\x01")
        state.apply_frame(wifi_off)
        self.assertFalse(state.wifi_connected)

    def test_invalid_and_unknown_frames_do_not_corrupt_state(self):
        state = plug.PlugSessionState("H5086")
        state.apply_frame(plug.build_frame(0xAA, 0x01, b"\x01"))
        self.assertEqual(state.switch_states, (True,))
        self.assertEqual(state.apply_frame(b"\x00\x01").kind, "invalid_frame")
        bad = bytearray(plug.build_frame(0xAA, 0x01, b"\x00"))
        bad[19] ^= 0xFF
        self.assertEqual(state.apply_frame(bytes(bad)).kind, "invalid_frame")
        self.assertEqual(state.switch_states, (True,))
        unknown = plug.build_frame(0xEE, 0x7F, b"\x01")
        self.assertEqual(state.apply_frame(unknown).kind, "notify_unknown")
        self.assertEqual(state.switch_states, (True,))

    def test_electric_read_refused_for_non_energy_model(self):
        state = plug.PlugSessionState("H5080")
        with self.assertRaises(ValueError):
            state.electric_read_frame()
        self.assertEqual(
            plug.PlugSessionState("H5086").electric_read_frame(),
            plug.build_electric_read_frame(),
        )


if __name__ == "__main__":
    unittest.main()
