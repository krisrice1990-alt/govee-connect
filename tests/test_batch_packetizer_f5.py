"""Review F5: H705A V0Old legacy A1 packetizer (2026-12-13).

Byte-exact fixtures hand-derived from APK 7.6.21 classes10 traces:
DiyControllerNoEventV0Old -> MultipleDiyController (command 0x02)
-> MultipleBleBytes.getMultipleWriteBytes ->
MultipleControllerComm.makeWriteMultipleBytes, proType
MULTIPLE_WRITE=-95=0xA1, p()=0, 16-byte chunks, separate
start/end packets.  Modern H705A (A3 cmd 0x04) and H607C
(A3 cmd 0x03) fixtures pin the confirmed V1 paths unchanged.
Nothing here is hardware-verified.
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
rich = importlib.import_module("gcp064.richer_light_upload_protocol")

RED, GREEN, BLUE = (255, 0, 0), (0, 255, 0), (0, 0, 255)
START_1 = bytes.fromhex("a1020001000000000000000000000000000000a2")
END = bytes.fromhex("a102ff000000000000000000000000000000005c")


class LegacyPacketizerTests(unittest.TestCase):
    def test_chunk_boundaries_byte_exact(self):
        cases = {
            16: ("a1020001000000000000000000000000000000a2",
                 "a10201000102030405060708090a0b0c0d0e0fa2",
                 "a102ff000000000000000000000000000000005c"),
            17: ("a1020002000000000000000000000000000000a1",
                 "a10201000102030405060708090a0b0c0d0e0fa2",
                 "a1020210000000000000000000000000000000b1",
                 "a102ff000000000000000000000000000000005c"),
            32: ("a1020002000000000000000000000000000000a1",
                 "a10201000102030405060708090a0b0c0d0e0fa2",
                 "a10202101112131415161718191a1b1c1d1e1fa1",
                 "a102ff000000000000000000000000000000005c"),
            33: ("a1020003000000000000000000000000000000a0",
                 "a10201000102030405060708090a0b0c0d0e0fa2",
                 "a10202101112131415161718191a1b1c1d1e1fa1",
                 "a102032000000000000000000000000000000080",
                 "a102ff000000000000000000000000000000005c"),
        }
        for length, expected_hex in cases.items():
            frames = rich.multi_legacy_frames(bytes(range(length)))
            self.assertEqual(frames, tuple(bytes.fromhex(h)
                                           for h in expected_hex), length)
            # Secondary check only: reassembly returns padded payload.
            reassembled = rich.reassemble_multi_legacy(frames)
            self.assertEqual(reassembled[:length], bytes(range(length)))
            self.assertFalse(any(reassembled[length:]))

    def test_refusals(self):
        with self.assertRaises(ValueError):  # empty: APK packs=0 refused
            rich.multi_legacy_frames(b"")
        with self.assertRaises(ValueError):  # pos 0xFF would hit end marker
            rich.multi_legacy_frames(bytes(254 * 16 + 1))
        with self.assertRaises(ValueError):
            rich.multi_legacy_frames("not bytes")  # type: ignore[arg-type]
        # Declared packs disagreeing with the sequence is rejected.
        frames = list(rich.multi_legacy_frames(bytes(range(17))))
        with self.assertRaises(ValueError):
            rich.reassemble_multi_legacy(frames[:-2] + frames[-1:])


class H705ALegacyBranchTests(unittest.TestCase):
    def test_version1_is_a1_command02_byte_exact(self):
        effect = rich.H705AShareEffect(0, 0, 50, (RED, GREEN))
        tx = rich.build_h705a_upload(effect, goods_type=125,
                                     configured_version=1)
        self.assertEqual(tx.command, 0x02)
        self.assertEqual(tx.payload.hex(), "fe00003206ff000000ff00")
        self.assertEqual(tx.delay_ms, 120)
        self.assertIsNone(tx.selector)
        self.assertEqual(tx.frames, (
            START_1,
            bytes.fromhex("a10201fe00003206ff000000ff00000000000068"),
            END,
        ))
        self.assertTrue(all(f[0] == 0xA1 for f in tx.frames))

    def test_version1_direction_pairs_and_scene_form(self):
        effect = rich.H705AShareEffect(0xFF, 1, 50, (RED,),
                                       direction_pairs=((9, 57),))
        tx = rich.build_h705a_upload(effect, goods_type=125,
                                     configured_version=1)
        self.assertEqual(tx.frames, (
            START_1,
            bytes.fromhex("a10201feff013203ff000002093900000000005e"),
            END,
        ))
        stored = b"\x00" + rich.h705a_share_bytes(effect)
        scene = rich.build_h705a_scene_upload(
            stored, goods_type=125, configured_version=1)
        self.assertEqual(scene.frames, tx.frames)

    def test_modern_version_stays_a3_command04(self):
        effect = rich.H705AShareEffect(0, 0, 50, (RED, GREEN))
        for version in (0, 2):
            tx = rich.build_h705a_upload(effect, goods_type=125,
                                         configured_version=version)
            self.assertEqual(tx.command, 0x04)
            self.assertEqual(tx.delay_ms, 0)
            self.assertEqual(tx.frames[0][:5],
                             bytes((0xA3, 0, 1, 2, 0x04)))
            self.assertTrue(all(f[0] == 0xA3 for f in tx.frames))

    def test_h607c_stays_a3_command03(self):
        effect = rich.H607CGraffitiEffect(
            diy_code=300, ic_num=144, sub_effect=1, speed=50,
            base_brightness=80, base_colour=BLUE,
            groups=((RED, (0, 1, 2)), (GREEN, (3,))))
        tx = rich.build_h607c_upload(effect, goods_type=209)
        self.assertEqual(tx.command, 0x03)
        self.assertEqual(tx.frames[0][:5], bytes((0xA3, 0, 1, 2, 0x03)))
        self.assertTrue(all(f[0] == 0xA3 for f in tx.frames))


class LegacyGateTests(unittest.TestCase):
    def test_gate_admits_h705a_legacy_only(self):
        effect = rich.H705AShareEffect(0, 0, 50, (RED, GREEN))
        legacy = rich.build_h705a_upload(effect, goods_type=125,
                                         configured_version=1)
        modern = rich.build_h705a_upload(effect, goods_type=125,
                                         configured_version=0)
        profile = const.get_profile("H705A")
        for packet in legacy.packets + modern.packets:
            adapter.require_profile_packet(packet, profile)
        # A1 legacy frames are not admitted for other grammars.
        for sku in ("H1771", "H1AB2", "H607C"):
            with self.assertRaises(ValueError):
                adapter.require_profile_packet(
                    legacy.frames[0], const.get_profile(sku))
            self.assertFalse(rich.is_evidenced_upload_frame(
                sku, legacy.frames[1]))

    def test_gate_rejects_malformed_legacy_shapes(self):
        def frame(prefix_hex):
            raw = bytes.fromhex(prefix_hex)
            raw += bytes(19 - len(raw))
            checksum = 0
            for byte in raw:
                checksum ^= byte
            return raw + bytes((checksum,))

        for bad in (frame("a1020000"),      # start packs=0
                    frame("a102000101"),    # start p()/pad non-zero
                    frame("a102ff01"),      # end pad non-zero
                    frame("a1040100")):     # wrong legacy command
            self.assertFalse(
                rich.is_evidenced_upload_frame("H705A", bad), bad.hex())
            with self.assertRaises(ValueError):
                adapter.require_profile_packet(
                    bad, const.get_profile("H705A"))


if __name__ == "__main__":
    unittest.main()
