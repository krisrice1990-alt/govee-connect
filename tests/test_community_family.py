"""Exact-fixture tests for community_family_protocol (H5160/H5161).

Fixtures are literal hex from the APK mask-switch layout cited in the
module (SwitchControllerV2.q(): outlet0 0x10|on, outlet1 0x20|(on?2:0),
outlet2 0x40|(on?4:0), all 0xF0|(on?0x0F:0); 20-byte frame, XOR
checksum byte 19).  They are NOT produced by feeding the builder back
into its own parser as sole evidence: write fixtures and the read-reply
fixture are independent literals, and refusal guards are asserted.

Run: python3 -m unittest tests.test_community_family -v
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


load("plug_protocol")  # community module's fallback import target
community = load("community_family_protocol")


class StripFrameTests(unittest.TestCase):
    def test_exact_outlet_write_frames(self):
        cases = [
            (True, 0, "3301110000000000000000000000000000000023"),
            (False, 0, "3301100000000000000000000000000000000022"),
            (True, 1, "3301220000000000000000000000000000000010"),
            (True, 2, "3301440000000000000000000000000000000076"),
            (False, 2, "3301400000000000000000000000000000000072"),
            (True, None, "3301ff00000000000000000000000000000000cd"),
            (False, None, "3301f000000000000000000000000000000000c2"),
        ]
        for model in ("H5160", "H5161"):
            for on, outlet, expected in cases:
                frame = community.build_strip_switch_write_frame(model, on, outlet)
                self.assertEqual(frame.hex(), expected, (model, on, outlet))
                self.assertEqual(len(frame), 20)

    def test_exact_read_frame(self):
        self.assertEqual(
            community.build_strip_switch_read_frame("H5160").hex(),
            "aa010000000000000000000000000000000000ab",
        )

    def test_parse_read_reply_bitfield(self):
        # payload[0]=0b101 -> outlets 0 and 2 on, 1 off (literal fixture)
        frame = bytes.fromhex("aa010500000000000000000000000000000000ae")
        self.assertEqual(
            community.parse_strip_switch_frame("H5161", frame),
            (True, False, True),
        )

    def test_parse_rejects_wrong_command_and_bad_checksum(self):
        write = bytes.fromhex("3301110000000000000000000000000000000023")
        with self.assertRaises(ValueError):
            community.parse_strip_switch_frame("H5160", write)
        bad = bytearray.fromhex("aa010500000000000000000000000000000000ae")
        bad[-1] ^= 0xFF
        with self.assertRaises(ValueError):
            community.parse_strip_switch_frame("H5160", bytes(bad))

    def test_out_of_range_outlet_refused_not_all(self):
        with self.assertRaises(ValueError):
            community.build_strip_switch_write_frame("H5160", True, outlet=3)
        with self.assertRaises(ValueError):
            community.build_strip_switch_write_frame("H5160", True, outlet=-1)

    def test_unknown_model_refused(self):
        with self.assertRaises(ValueError):
            community.build_strip_switch_write_frame("H5080", True)
        with self.assertRaises(ValueError):
            community.strip_capability_for("H5162")

    def test_capability_rows(self):
        for model in ("H5160", "H5161"):
            cap = community.strip_capability_for(model.lower())
            self.assertEqual((cap.goods_type, cap.outlets, cap.energy), (90, 3, False))


class StripDiscoveryTests(unittest.TestCase):
    def test_bounded_token_match(self):
        self.assertEqual(community.strip_advertisement_match("Govee_H5160_ABCD"), "H5160")
        self.assertEqual(community.strip_advertisement_match("GVH5161_1234"), "H5161")
        self.assertEqual(community.strip_advertisement_match("ihoment_H5161"), "H5161")

    def test_no_match_for_lookalikes(self):
        for name in (None, "", "Govee_H51601", "XH5160", "Govee_H5080_ABCD", "H5162_x"):
            self.assertIsNone(community.strip_advertisement_match(name), name)


class StripSessionTests(unittest.TestCase):
    def test_state_changes_only_on_read_reply(self):
        session = community.StripSessionState("H5160")
        self.assertIsNone(session.outlets)
        # A write frame fed back must not mark state applied.
        write = bytes.fromhex("3301ff00000000000000000000000000000000cd")
        self.assertEqual(session.apply_frame(write), "ignored")
        self.assertIsNone(session.outlets)
        reply = bytes.fromhex("aa010500000000000000000000000000000000ae")
        self.assertEqual(session.apply_frame(reply), "switch_state")
        self.assertEqual(session.outlets, (True, False, True))

    def test_secret_refusal_recorded(self):
        # AA B1 reply with first payload byte != 1 = refusal; build the
        # literal frame body and fix its XOR byte by hand-checked value:
        # aa b1 00... -> checksum aa^b1 = 1b for the all-zero payload.
        session = community.StripSessionState("H5161")
        frame = bytes.fromhex("aab100000000000000000000000000000000001b")
        self.assertEqual(session.apply_frame(frame), "secret_refused")
        self.assertTrue(session.secret_refused)


class RefusalGuardTests(unittest.TestCase):
    def test_refused_candidates_raise_with_reason(self):
        for key in (
            "H5081", "H5089_NIGHT_LIGHT_COLOUR", "H5129_MOTION", "POOL_GATT_CALLER",
            "H5054", "H5058", "H5059", "H5830", "H1250", "H601F",
            "H5192", "H5210", "H5901",
        ):
            with self.assertRaises(community.InsufficientEvidenceError, msg=key):
                community.require_evidenced(key)

    def test_evidenced_key_does_not_raise(self):
        community.require_evidenced("H5160")  # no refusal row


if __name__ == "__main__":
    unittest.main()
