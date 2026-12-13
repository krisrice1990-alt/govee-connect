"""Byte-exact tests for apk_traced_controllers (7.6.21 traces)."""

import importlib
import pathlib
import sys
import types
import unittest

# Load the pure module without executing the HA package __init__.
_PKG = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "govee_connect"
for _name, _path in (("custom_components", _PKG.parent),
                     ("custom_components.govee_connect", _PKG)):
    if _name not in sys.modules:
        _mod = types.ModuleType(_name)
        _mod.__path__ = [str(_path)]
        sys.modules[_name] = _mod
importlib.import_module("custom_components.govee_connect.apk_traced_controllers")

from custom_components.govee_connect.apk_traced_controllers import (
    DIY_UPLOAD_ROUTES,
    QUEUE_REGISTRY,
    R2A80_SEGMENT_GROUPS,
    build_auto_time,
    build_delay_close,
    build_diy_upload_frames,
    build_energy_saving,
    build_gradual_change,
    build_legacy_multi_frames,
    build_light_indicator,
    build_logo,
    build_multi_music_frames,
    build_music_companion_frames,
    build_on_off_memory,
    build_secret_key_check,
    build_secret_key_read,
    build_without_interrupt,
    build_worry_free_at_night,
    frame20,
    multi_music_payload,
    parse_auto_time,
    parse_delay_close,
    parse_on_off_memory,
    parse_secret_key_reply,
    parse_worry_free_at_night,
    reassemble_legacy_multi_frames,
    segment_group_for,
)
from custom_components.govee_connect.omitted_investigation import (
    OMITTED_UNMATCHED_49,
)
from custom_components.govee_connect.richer_light_upload_protocol import (
    reassemble_multi_v1,
)


def _xor_ok(frame):
    value = 0
    for byte in frame:
        value ^= byte
    return value == 0


class NativeSettingsTests(unittest.TestCase):
    def test_frame_shape_and_checksum(self):
        frame = build_without_interrupt(1)
        self.assertEqual(len(frame), 20)
        self.assertEqual(frame[:3], bytes((0x33, 53, 1)))
        self.assertTrue(_xor_ok(frame))
        self.assertFalse(any(frame[3:19]))

    def test_delay_close_split_and_parse(self):
        frame = build_delay_close(True, 90)
        self.assertEqual(frame[1:5], bytes((11, 1, 1, 30)))
        reply = frame20(0xAA, 11, bytes((1, 1, 30, 0, 45)))
        self.assertEqual(parse_delay_close(reply), (True, 90, 45))
        # Traced quirk: open with 0:00 remaining reports 1 minute.
        reply = frame20(0xAA, 11, bytes((1, 1, 30, 0, 0)))
        self.assertEqual(parse_delay_close(reply), (True, 90, 1))
        with self.assertRaises(ValueError):
            build_delay_close(True, 24 * 60)

    def test_auto_time_clamps_and_round_trips(self):
        frame = build_auto_time(2, True, 25, 70, 22, 15, 0x7F)
        self.assertEqual(frame[1:9],
                         bytes((10, 1, 23, 59, 22, 15, 2, 0x7F)))
        reply = frame20(0xAA, 10, bytes((1, 7, 30, 22, 15, 2, 0x7F)))
        self.assertEqual(parse_auto_time(reply),
                         (2, True, 7, 30, 22, 15, 0x7F))

    def test_cmd22_sharing_is_explicit(self):
        self.assertEqual(build_energy_saving(True)[1:4],
                         bytes((22, 1, 0)))
        forever = build_light_indicator(True, forever=True)
        self.assertEqual(forever[1:7], bytes((22, 1, 255, 255, 255, 255)))
        window = build_light_indicator(False, start=(18, 30), end=(23, 0))
        self.assertEqual(window[1:7], bytes((22, 0, 18, 30, 23, 0)))
        with self.assertRaises(ValueError):
            build_light_indicator(True)

    def test_worry_free_round_trip(self):
        frame = build_worry_free_at_night(True, 22, 0, 7, 0, 50, 10)
        self.assertEqual(frame[1:9],
                         bytes((54, 1, 22, 0, 7, 0, 50, 10)))
        reply = frame20(0xAA, 54, frame[2:9])
        self.assertEqual(parse_worry_free_at_night(reply),
                         (True, 22, 0, 7, 0, 50, 10))

    def test_logo_forms(self):
        self.assertEqual(build_logo(0)[1:4], bytes((0xA6, 0, 0)))
        frame = build_logo(1, 80, (255, 0, 16))
        self.assertEqual(frame[1:7], bytes((0xA6, 1, 80, 255, 0, 16)))

    def test_on_off_memory_variants(self):
        self.assertEqual(build_on_off_memory(1)[1:4], bytes((65, 1, 0)))
        self.assertEqual(
            build_on_off_memory(3, command=66, typed=True)[1:4],
            bytes((66, 2, 3)))
        with self.assertRaises(ValueError):
            build_on_off_memory(1, command=64)
        reply = frame20(0xAA, 65, bytes((1, 2)))
        self.assertEqual(parse_on_off_memory(reply), (True, 2))

    def test_gradual_frame(self):
        self.assertEqual(build_gradual_change(True)[:3],
                         bytes((0x33, 0xA3, 1)))
        self.assertEqual(build_gradual_change(False)[:3],
                         bytes((0x33, 0xA3, 0)))

    def test_secret_key_frames_and_reply(self):
        self.assertEqual(build_secret_key_read()[:2], bytes((0xAA, 0xB1)))
        token = bytes(range(1, 9))
        check = build_secret_key_check(token)
        self.assertEqual(check[:2], bytes((0x33, 0xB2)))
        self.assertEqual(check[2:10], token)
        reply = frame20(0xAA, 0xB1, b"\x01" + token)
        self.assertEqual(parse_secret_key_reply(reply), token)
        refused = frame20(0xAA, 0xB1, b"\x00" + token)
        with self.assertRaises(ValueError):
            parse_secret_key_reply(refused)


class MusicAndUploadTests(unittest.TestCase):
    def test_multi_music_payload_and_frames(self):
        payload = multi_music_payload(0x13, ((255, 0, 0), (0, 255, 0)))
        self.assertEqual(payload, bytes((0x13, 2, 255, 0, 0, 0, 255, 0)))
        frames = build_multi_music_frames(0x13, ((255, 0, 0),))
        self.assertTrue(all(f[0] == 0xA3 for f in frames))
        self.assertEqual(frames[0][4], 65)
        self.assertEqual(reassemble_multi_v1(frames, 65)[:5],
                         bytes((0x13, 1, 255, 0, 0)))
        with self.assertRaises(ValueError):
            multi_music_payload(1, ())

    def test_music_companion_envelope(self):
        frames = build_music_companion_frames(b"\x01\x02\x03")
        self.assertEqual(frames[0][:5], bytes((0xA3, 0, 1, 2, 65)))
        with self.assertRaises(ValueError):
            build_music_companion_frames(b"")

    def test_legacy_a1_packetizer_boundaries(self):
        for size in (1, 15, 16, 17, 32, 33):
            payload = bytes(range(size))
            frames = build_legacy_multi_frames(payload)
            packs = (size + 15) // 16
            self.assertEqual(len(frames), packs + 2)
            self.assertEqual(frames[0][:5],
                             bytes((0xA1, 2, 0, packs, 0)))
            self.assertEqual(frames[-1][:3], bytes((0xA1, 2, 0xFF)))
            self.assertTrue(all(_xor_ok(f) for f in frames))
            recovered = reassemble_legacy_multi_frames(frames)
            self.assertEqual(recovered[:size], payload)
            self.assertFalse(any(recovered[size:]))

    def test_legacy_a1_rejects_corruption(self):
        frames = list(build_legacy_multi_frames(b"\x01" * 20))
        frames[1] = bytes((0xA1, 2, 9)) + frames[1][3:]
        with self.assertRaises(ValueError):
            reassemble_legacy_multi_frames(frames)

    def test_diy_routes(self):
        routes = {r.controller: r for r in DIY_UPLOAD_ROUTES}
        self.assertEqual(routes["DiyControllerNoEventV0Old"].command, 2)
        self.assertEqual(routes["DiyControllerNoEventV0"].command, 4)
        self.assertEqual(routes["DiyControllerNoEventV3"].command, 3)
        self.assertEqual(routes["DiyControllerNoEventV6"].command, 9)
        frames = build_diy_upload_frames("DiyControllerNoEventV3", b"\x01")
        self.assertEqual(frames[0][4], 3)
        for blocked in ("DiyControllerNoEventV1", "DiyControllerNoEventV7"):
            with self.assertRaises(ValueError):
                build_diy_upload_frames(blocked, b"\x01")


class QueueRegistryTests(unittest.TestCase):
    def test_r2a80_groups_exact(self):
        self.assertEqual(R2A80_SEGMENT_GROUPS,
                         ((0, 1, 2), (3, 4, 5, 6), (7, 8, 9),
                          (10, 11, 12, 13)))
        self.assertEqual([segment_group_for(s) for s in range(14)],
                         [0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3])
        with self.assertRaises(ValueError):
            segment_group_for(14)

    def test_registry_covers_named_groups_with_single_artifacts(self):
        items = {q.item: q for q in QUEUE_REGISTRY}
        for name in ("H5040/H5041/R5044 gateway", "H5054 leak",
                     "H5023/H5024 contacts/motion", "H5026 camera/motion",
                     "H5081 plug", "H5210 climate", "H5129 motion",
                     "H1250 zones", "H1880 zones/effects",
                     "H1162 sync box beyond power", "R6842 Kelvin",
                     "H7106/H7112/H7149 beyond power",
                     "49 unmatched omitted"):
            self.assertIn(name, items)
            self.assertEqual(items[name].status, "blocked")
            self.assertTrue(items[name].single_artifact)
        self.assertEqual(len(OMITTED_UNMATCHED_49), 49)
        for item in QUEUE_REGISTRY:
            self.assertIn(item.status, ("done", "blocked", "partial"))
            if item.status != "done":
                self.assertTrue(item.single_artifact, item.item)


if __name__ == "__main__":
    unittest.main()
