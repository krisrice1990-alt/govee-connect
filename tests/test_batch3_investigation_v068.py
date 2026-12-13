"""Batch 3 investigation implementation (2026-12-13).

Richer-light APK upload callers (H1771/H1AB2/H705A/H607C) and
H1250/H1880 effect codecs from the uncle investigation packet.
Exact-frame fixtures are hand-derived from the evidenced layouts;
nothing here is hardware-verified, and unevidenced companion /
transport routes are asserted refused, not invented.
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
zones = importlib.import_module("gcp064.h1250_h1880_effect_protocol")
blocked = importlib.import_module("gcp064.blocked_routes")

RED, GREEN, BLUE = (255, 0, 0), (0, 255, 0), (0, 0, 255)


def frame(prefix_hex: str) -> bytes:
    raw = bytes.fromhex(prefix_hex)
    raw += bytes(19 - len(raw))
    checksum = 0
    for byte in raw:
        checksum ^= byte
    return raw + bytes((checksum,))


class PacketizerTests(unittest.TestCase):
    def test_boundaries(self):
        for length, count in ((0, 2), (1, 2), (14, 2), (15, 2),
                              (31, 2), (32, 3), (48, 3), (49, 4)):
            payload = bytes(range(length))
            frames = rich.multi_v1_frames(payload, 0x58)
            self.assertEqual(len(frames), count, length)
            self.assertEqual(frames[0][:5], bytes((0xA3, 0, 1, count, 0x58)))
            self.assertEqual(frames[-1][1], 0xFF)
            reassembled = rich.reassemble_multi_v1(frames, 0x58)
            self.assertEqual(reassembled[:length], payload)
            self.assertFalse(any(reassembled[length:]))
        with self.assertRaises(ValueError):
            rich.multi_v1_frames(b"x" * 5000, 0x58)
        with self.assertRaises(ValueError):
            rich.reassemble_multi_v1(rich.multi_v1_frames(b"abc", 0x58), 0x04)


class H1771Tests(unittest.TestCase):
    def test_exact_upload_and_default_selector(self):
        effect = rich.H1771Effect(rich.H1771SubEffect(6, 50, (RED, GREEN)))
        tx = rich.build_h1771_upload(effect, goods_type=957)
        # total=22, main=[01 04 32 02 RGB RGB] (10), sub=[01 06 32 02 RGB RGB]
        self.assertEqual(
            tx.payload.hex(),
            "18000a0001043202ff000000ff000a0001063202ff000000ff00")
        self.assertEqual(tx.frames[0], frame(
            "a30001025818000a0001043202ff000000ff"))
        self.assertEqual(tx.selector, frame("33050afe00"))
        self.assertEqual(
            rich.parse_h1771_effect_bytes(b"\x50" + tx.payload, stored=True),
            effect)
        self.assertEqual(
            rich.build_h1771_scene_upload(b"\x50" + tx.payload,
                                          goods_type=957).payload,
            tx.payload)

    def test_all_sub_kinds_round_trip(self):
        cases = [
            rich.H1771SubEffect(k, 50, (RED,), extra=(1,))
            for k in (1, 2, 3, 4, 5)]
        cases += [rich.H1771SubEffect(k, 50, (RED,), extra=(1, 2))
                  for k in (7, 10, 11)]
        cases += [rich.H1771SubEffect(8, 50, (RED,), background=BLUE)]
        cases += [rich.H1771SubEffect(k, 50, (RED,)) for k in (6, 13, 14)]
        cases += [rich.H1771SubEffect(15, 50, brightness=100, kelvin=2700)]
        for sub in cases:
            effect = rich.H1771Effect(sub)
            data = rich.h1771_effect_bytes(effect)
            self.assertEqual(
                rich.parse_h1771_effect_bytes(data, stored=False), effect, sub)
        self.assertEqual(rich.h1771_effect_bytes(rich.H1771Effect(None)).hex(),
                         "040000000000")
        for bad in (rich.H1771SubEffect(9, 50, (RED,)),
                    rich.H1771SubEffect(12, 50, (RED,)),
                    rich.H1771SubEffect(6, 50, ()),
                    rich.H1771SubEffect(15, 50)):
            with self.assertRaises(ValueError):
                rich.h1771_effect_bytes(rich.H1771Effect(bad))
        with self.assertRaises(ValueError):  # goods condition unmet
            rich.build_h1771_upload(rich.H1771Effect(None), goods_type=388)
        with self.assertRaises(ValueError):  # trailing stored bytes
            rich.parse_h1771_effect_bytes(
                b"\x50" + rich.h1771_effect_bytes(rich.H1771Effect(None)) + b"\x00",
                stored=True)


class H1AB2Tests(unittest.TestCase):
    def test_exact_upload(self):
        effect = rich.H1AB2PileEffect(50, 1, True, (RED, BLUE))
        tx = rich.build_h1ab2_upload(effect, goods_type=388)
        self.assertEqual(tx.payload.hex(), "2232010102ff00000000ff")
        self.assertEqual(tx.frames[0], frame("a3000102582232010102ff00000000ff"))
        self.assertEqual(tx.selector, frame("33050afe00"))
        self.assertEqual(
            rich.parse_h1ab2_effect_bytes(b"\x50" + tx.payload, stored=True),
            effect)
        supplied = rich.build_diy_selector(7)
        self.assertEqual(
            rich.build_h1ab2_upload(effect, goods_type=388,
                                    selector=supplied).selector, supplied)
        with self.assertRaises(ValueError):
            rich.build_h1ab2_upload(effect, goods_type=957)
        with self.assertRaises(ValueError):  # >8 colours
            rich.h1ab2_effect_bytes(rich.H1AB2PileEffect(colours=(RED,) * 9))
        with self.assertRaises(ValueError):  # unknown type
            rich.parse_h1ab2_effect_bytes(b"\x50\x21\x32\x01\x00\x01\xff\x00\x00",
                                          stored=True)


class H705ATests(unittest.TestCase):
    def test_share_body_and_version_branch(self):
        effect = rich.H705AShareEffect(0, 0, 50, (RED, GREEN))
        self.assertEqual(rich.h705a_share_bytes(effect).hex(),
                         "00003206ff000000ff00")
        v0 = rich.build_h705a_upload(effect, goods_type=125,
                                     configured_version=0)
        self.assertEqual(v0.frames[0], frame("a30001020400003206ff000000ff00"))
        self.assertIsNone(v0.selector)  # no default selector in caller
        self.assertEqual(v0.delay_ms, 0)
        v1 = rich.build_h705a_upload(effect, goods_type=125,
                                     configured_version=1)
        self.assertEqual(v1.payload.hex(), "fe00003206ff000000ff00")
        self.assertEqual(v1.delay_ms, 120)
        with self.assertRaises(ValueError):  # unknown version refused
            rich.build_h705a_upload(effect, goods_type=125,
                                    configured_version=None)
        direction = rich.H705AShareEffect(0xFF, 1, 50, (RED,),
                                          direction_pairs=((9, 57),))
        data = rich.h705a_share_bytes(direction)
        self.assertEqual(data.hex(), "ff013203ff0000020939")
        self.assertEqual(
            rich.parse_h705a_share_bytes(b"\x00" + data, stored=True), direction)
        with self.assertRaises(ValueError):  # pairs without 0xFF
            rich.h705a_share_bytes(rich.H705AShareEffect(
                0, 0, 50, (RED,), direction_pairs=((9, 57),)))
        with self.assertRaises(ValueError):  # speed range
            rich.h705a_share_bytes(rich.H705AShareEffect(0, 0, 101, (RED,)))


class H607CTests(unittest.TestCase):
    def test_graffiti_upload(self):
        effect = rich.H607CGraffitiEffect(
            diy_code=300, ic_num=144, sub_effect=1, speed=50,
            base_brightness=80, base_colour=BLUE,
            groups=((RED, (0, 1, 2)), (GREEN, (3,))))
        tx = rich.build_h607c_upload(effect, goods_type=209)
        self.assertEqual(
            tx.payload.hex(),
            "0132500000ff0203ff00000001020100ff0003")
        self.assertEqual(tx.frames[0][:5], bytes((0xA3, 0, 1, 2, 0x03)))
        self.assertEqual(tx.selector, frame("33050a2c01"))
        self.assertEqual(
            rich.parse_h607c_graffiti_bytes(tx.payload, diy_code=300,
                                            ic_num=144), effect)
        for kwargs in ({"goods_type": 125},):
            with self.assertRaises(ValueError):
                rich.build_h607c_upload(effect, **kwargs)
        with self.assertRaises(ValueError):  # index outside IC count
            rich.h607c_graffiti_bytes(rich.H607CGraffitiEffect(
                1, 30, 1, 50, 80, BLUE, ((RED, (30,)),)))
        with self.assertRaises(ValueError):  # diy_code 0 invalid in APK
            rich.h607c_graffiti_bytes(rich.H607CGraffitiEffect(
                0, 30, 1, 50, 80, BLUE, ()))


class MusicAndGateTests(unittest.TestCase):
    def test_music_selectors_and_companion_refusal(self):
        self.assertEqual(
            rich.build_music_selector("H1771", 4, 50,
                                      companion_state="already_uploaded"),
            frame("3305130432"))
        self.assertEqual(
            rich.build_music_selector("H1AB2", 3, 50,
                                      companion_state="already_uploaded",
                                      sub_effects=(1, 1), fixed_colour=RED),
            frame("33051303320101ff0000"))
        self.assertEqual(
            rich.build_music_selector("H1AB2", 4, 50,
                                      companion_state="already_uploaded",
                                      sub_effects=(0,)),
            frame("33051304320000"))
        for args in (("H1771", 5), ("H705A", 4), ("H607C", 4)):
            with self.assertRaises(ValueError):
                rich.build_music_selector(*args, 50,
                                          companion_state="already_uploaded")
        with self.assertRaises(ValueError):  # companion upload unevidenced
            rich.build_music_selector("H1771", 4, 50,
                                      companion_state="needs_upload")

    def test_gate_admits_only_evidenced(self):
        tx = rich.build_h1771_upload(rich.H1771Effect(None), goods_type=957)
        profile = const.get_profile("H1771")
        for packet in tx.packets:
            adapter.require_profile_packet(packet, profile)
        music = rich.build_music_selector(
            "H1771", 4, 50, companion_state="already_uploaded")
        adapter.require_profile_packet(music, profile)
        self.assertIsNotNone(adapter.parse_command(music, "H1771",
                                                   profile=profile))
        # Wrong A3 command / unevidenced music mode / other SKU music.
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(
                rich.multi_v1_frames(b"abc", 0x04)[0], profile)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(frame("3305130532"), profile)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(
                music, const.get_profile("H705A"))
        for sku in ("H1771", "H1AB2", "H705A", "H607C"):
            p = const.get_profile(sku)
            self.assertIn("effect_upload", p.command_operations)
            self.assertIn("not hardware-verified", p.support_qualification)
            self.assertIn("batch 3", p.support_qualification)


class H1250Tests(unittest.TestCase):
    def test_exact_codec_and_zones(self):
        effect = zones.H1250Effect(
            (1, 2, 3), 0,
            (zones.H1250Action(8, 50, (1,), (RED,)),),
            (zones.H1250Action(1, 50, (1,), (BLUE,)),))
        data = zones.build_h1250_effect(effect)
        self.assertEqual(
            data.hex(),
            "50160001020300010708320101ff00000107013201010000ff")
        self.assertEqual(zones.parse_h1250_effect(data), effect)
        self.assertEqual(zones.h1250_with_speed(effect, 60).main[0].speed, 60)
        self.assertEqual(
            zones.h1250_recolour(effect, (GREEN,)).sub[0].colours, (GREEN,))

    def test_all_main_and_sub_kinds(self):
        headers = {
            1: (3, 1, 0, 100, 0, 0, 1, 1, 2, 2, 3, 3, 1),
            2: (1, 2, 0, 0, 0, 1, 1, 0, 1),
            3: (1, 1, 0, 100, 5, 6, 1), 4: (1, 1, 0, 100, 5, 6, 0),
            5: (0, 100, 1, 0, 100), 6: (0, 100, 1, 1, 0, 1),
            7: (2, 7, 1), 8: (1,), 9: (1,), 10: (1,),
        }
        for kind, header in headers.items():
            effect = zones.H1250Effect(
                BLUE, 0, (zones.H1250Action(kind, 50, header, (RED,)),),
                tuple(zones.H1250Action(k, 50, (1,), (GREEN,))
                      for k in range(1, 7)))
            self.assertEqual(
                zones.parse_h1250_effect(zones.build_h1250_effect(effect)),
                effect, kind)
        with self.assertRaises(ValueError):  # at least one main record
            zones.build_h1250_effect(zones.H1250Effect(BLUE, 0, ()))
        with self.assertRaises(ValueError):  # unknown kind / bad flag
            zones.h1250_action_bytes(
                zones.H1250Action(11, 50, (1,), (RED,)), main=True)
        with self.assertRaises(ValueError):
            zones.h1250_action_bytes(
                zones.H1250Action(8, 50, (1, 2), (RED,)), main=True)
        with self.assertRaises(ValueError):  # trailing
            zones.parse_h1250_effect(
                zones.build_h1250_effect(zones.H1250Effect(
                    BLUE, 0, (zones.H1250Action(8, 50, (1,), (RED,)),)))
                + b"\x00")

    def test_graffiti_envelope_and_transport_refusal(self):
        self.assertEqual(
            zones.parse_h1250_graffiti_envelope(
                bytes.fromhex("50030020aabb")), bytes.fromhex("aabb"))
        with self.assertRaises(ValueError):
            zones.parse_h1250_graffiti_envelope(bytes.fromhex("50020021aa"))
        data = zones.build_h1250_effect(zones.H1250Effect(
            BLUE, 0, (zones.H1250Action(8, 50, (1,), (RED,)),)))
        with self.assertRaisesRegex(ValueError, "not evidenced"):
            zones.build_zone_transport_frames("H1250", data)


class H1880Tests(unittest.TestCase):
    def test_exact_codec_and_layers(self):
        effect = zones.H1880Effect((zones.H1880Layer(
            1, 0, 1, 0,
            zones.H1880Action(1, 50, (1, 0),
                              zones.CommonColour(0, (RED,)))),))
        data = zones.build_h1880_effect(effect)
        self.assertEqual(data.hex(),
                         "501000010e0100000100013201000001ff0000")
        self.assertEqual(zones.parse_h1880_effect(data), effect)

    def test_all_actions(self):
        actions = [
            zones.H1880Action(1, 50, (1, 0), zones.CommonColour(0, (RED,))),
            zones.H1880Action(2, 50, (1, 0, 100),
                              zones.CommonColour(1, (RED,), (7,))),
            zones.H1880Action(3, 50, (1, 1, 1, 0, 0, 0, 0, 100),
                              zones.CommonColour(0, (RED, GREEN))),
            zones.H1880Action(4, 50, (0, 1), zones.CommonColour(0, ()),
                              zones.CommonColour(0, (BLUE,))),
        ]
        effect = zones.H1880Effect(tuple(
            zones.H1880Layer(1, i, 1, 0, action)
            for i, action in enumerate(actions)))
        self.assertEqual(
            zones.parse_h1880_effect(zones.build_h1880_effect(effect)), effect)
        self.assertEqual(zones.h1880_with_speed(effect, 10).layers[0]
                         .action.speed, 10)
        with self.assertRaises(ValueError):
            zones.build_h1880_effect(zones.H1880Effect(()))
        with self.assertRaises(ValueError):  # unknown action
            zones.build_h1880_effect(zones.H1880Effect((zones.H1880Layer(
                1, 0, 1, 0, zones.H1880Action(5, 50, (),
                                              zones.CommonColour(0, (RED,)))),)))
        with self.assertRaisesRegex(ValueError, "not evidenced"):
            zones.build_zone_transport_frames(
                "H1880", zones.build_h1880_effect(effect))

    def test_blocked_routes_updated_not_removed(self):
        for sku in ("H1250", "H1880"):
            record = blocked.BLOCKED_ROUTE_RECORDS[sku]
            self.assertFalse(record.completed, sku)
            self.assertIn("batch 3", record.evidenced)
            self.assertIn("transport wrapper", record.missing_serializer)


if __name__ == "__main__":
    unittest.main()
