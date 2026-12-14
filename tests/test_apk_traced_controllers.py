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
    DIY_CONFIG_ABSGROUPFACTOR_GOODS,
    DIY_CONFIG_GOODS_RULES,
    DIY_CONFIG_UNRESOLVED_GOODS_KEYS,
    DIY_CONFIG_MODEL_RULES,
    DIY_TEMPLATE_CONTROLLERS,
    DIY_UPLOAD_ROUTES,
    DiyConfigUnresolvedError,
    NEW_RGB2TL_BLE_IOT_SKUS,
    NEW_RGB2TL_SENTINEL_PACT,
    NEW_RGB2TL_SKUS,
    MUSIC_EFFECT_CLASSES,
    MUSIC_EFFECT_CODE_LISTS,
    NEW_MUSIC_DISPATCH,
    QUEUE_REGISTRY,
    R2A80_SEGMENT_GROUPS,
    build_auto_time,
    build_delay_close,
    build_diy_protocol_upload_frames,
    build_diy_protocol_upload_frames_for_identity,
    build_diy_template_frames,
    build_diy_upload_frames,
    build_diy_v7_frames,
    build_multiple_diy_in_scenes_frames,
    build_new_music_upload_frames,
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
    dangyang_music_bytes,
    default_music_colours,
    diy_config_version,
    diy_protocol_bytes,
    diy_protocol_legacy_bytes,
    diy_v7_ack_index,
    frame20,
    is_bk_ota_v1,
    is_frk_ota_v1,
    is_new_rgb2tl,
    is_new_rgb2tl_4_ble_iot,
    is_telink_ota,
    parse_ota_type,
    h6057_music_bytes,
    multi_v2_frames,
    music_effect_bytes,
    only_colours_music_bytes,
    parse_dangyang_music_bytes,
    parse_diy_protocol_bytes,
    parse_h6057_music_bytes,
    parse_only_colours_music_bytes,
    reassemble_multi_v2,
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
        # V2 packetizer: two comm bytes [65, musicCode], so only
        # 13 payload bytes fit the first frame.
        frames = build_music_companion_frames(85, b"\x01\x02\x03")
        self.assertEqual(frames[0][:6], bytes((0xA3, 0, 1, 2, 65, 85)))
        self.assertEqual(frames[0][6:9], b"\x01\x02\x03")
        with self.assertRaises(ValueError):
            build_music_companion_frames(85, b"")
        # Negative music codes cast to a byte exactly as Java does.
        frames = build_music_companion_frames(-114, b"\x01")
        self.assertEqual(frames[0][5], 0x8E)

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
        # N2: MultiDiyGraffitiController.getCommandType() == 3.
        self.assertEqual(routes["DiyControllerNoEventV1"].command, 3)
        self.assertEqual(routes["DiyControllerNoEventV3"].command, 3)
        self.assertEqual(routes["DiyControllerNoEventV3_1"].command, 87)
        self.assertEqual(routes["DiyControllerNoEventV6"].command, 9)
        frames = build_diy_upload_frames("DiyControllerNoEventV1",
                                         b"\x01\x02\x03")
        self.assertEqual(
            [f.hex() for f in frames],
            ["a3000102030102030000000000000000000000a3",
             "a3ff00000000000000000000000000000000005c"])
        # Runtime-command routes refuse without the caller choice.
        for blocked in ("DiyControllerNoEventV2",
                        "DiyControllerNoEventV3_2",
                        "DiyControllerNoEventV4",
                        "DiyControllerNoEventV7"):
            with self.assertRaises(ValueError):
                build_diy_upload_frames(blocked, b"\x01")
        for route in DIY_UPLOAD_ROUTES:
            self.assertNotIn("not supplied", route.blocker)
            self.assertNotIn("not in traces", route.blocker)


class N2DiyProtocolTests(unittest.TestCase):
    def test_diy_protocol_bytes_golden_and_reserved_slot(self):
        payload = diy_protocol_bytes(1, 2, 50, ((255, 0, 0), (0, 255, 0)))
        self.assertEqual(payload.hex(), "01023206ff000000ff0000")
        # Reserved trailing mix-length slot is present, not truncated.
        self.assertEqual(payload[-1], 0)
        mixed = diy_protocol_bytes(1, 2, 50, ((255, 0, 0),),
                                   ((3, 4), (5, 6)))
        self.assertEqual(mixed.hex(), "01023203ff00000403040506")
        self.assertEqual(
            parse_diy_protocol_bytes(mixed),
            (1, 2, 50, ((255, 0, 0),), ((3, 4), (5, 6))))
        self.assertEqual(
            parse_diy_protocol_bytes(payload),
            (1, 2, 50, ((255, 0, 0), (0, 255, 0)), ()))
        with self.assertRaises(ValueError):
            parse_diy_protocol_bytes(payload[:-1])

    def test_diy_protocol_legacy_prefix_and_upload_branches(self):
        self.assertEqual(
            diy_protocol_legacy_bytes(7, 1, 2, 50, ((255, 0, 0),)).hex(),
            "0701023203ff000000")
        modern = build_diy_protocol_upload_frames(
            0, 7, 1, 2, 50, ((255, 0, 0),))
        self.assertEqual(
            [f.hex() for f in modern],
            ["a30001020401023203ff00000000000000000069",
             "a3ff00000000000000000000000000000000005c"])
        legacy = build_diy_protocol_upload_frames(
            1, 7, 1, 2, 50, ((255, 0, 0),))
        self.assertEqual(
            [f.hex() for f in legacy],
            ["a1020001000000000000000000000000000000a2",
             "a102010701023203ff0000000000000000000068",
             "a102ff000000000000000000000000000000005c"])

    def test_diy_config_version_selection(self):
        self.assertEqual(diy_config_version(12), 1)   # goods: old
        self.assertEqual(diy_config_version(70), 0)   # goods: modern
        # Goods map beats model map.
        self.assertEqual(diy_config_version(70, model="H6185"), 0)
        self.assertEqual(diy_config_version(model="H6185"), 1)
        # H613E list model: F()==10 modern, else old.
        self.assertEqual(diy_config_version(model="H613E", f_value=10), 0)
        self.assertEqual(diy_config_version(model="H613E", f_value=9), 1)
        # H614A re-put with Telink rule, overriding the list rule.
        self.assertEqual(
            diy_config_version(model="H614A", is_telink_ota=True), 1)
        self.assertEqual(
            diy_config_version(model="H614A", is_telink_ota=False), 0)
        # Goods 6 second put wins: H6194 + FRK V1 -> modern.
        self.assertEqual(diy_config_version(
            6, model="H6194", is_frk_ota_v1=True), 0)
        self.assertEqual(diy_config_version(
            6, model="H6194", is_frk_ota_v1=False), 1)
        self.assertEqual(diy_config_version(9999, model="H9999"), 0)
        # Predicate inputs are never guessed.
        with self.assertRaises(ValueError):
            diy_config_version(model="H613E")
        self.assertIn(40, DIY_CONFIG_GOODS_RULES)
        self.assertIn("H613E", DIY_CONFIG_MODEL_RULES)

    def test_n3_six_abs_group_factor_goods_keys(self):
        # AbsGroupFactor B1/z1/j2/f11z2/f8w2 -> modern handlers
        # t0/x0/z0/B0/C0; c1=108 -> S0 NewRgb2TL4BleIot predicate.
        self.assertEqual(DIY_CONFIG_UNRESOLVED_GOODS_KEYS, ())
        self.assertEqual(DIY_CONFIG_ABSGROUPFACTOR_GOODS, {
            "B1": 136, "z1": 123, "j2": 176,
            "f11z2": 187, "f8w2": 178, "c1": 108})
        for goods in (136, 123, 176, 187, 178):
            self.assertEqual(DIY_CONFIG_GOODS_RULES[goods], "modern")
            self.assertEqual(diy_config_version(goods), 0)
            # Goods-over-model conflict: H6185 alone is legacy 1,
            # the goods rule must win and stay modern.
            self.assertEqual(
                diy_config_version(goods, model="H6185"), 0)
        self.assertEqual(
            DIY_CONFIG_GOODS_RULES[108],
            "new_rgb2tl_ble_iot_old_else_modern")
        # The review's independent example, predicate stated.
        self.assertEqual(diy_config_version(
            goods_type=108, is_new_rgb2tl_ble_iot=True), 1)
        self.assertEqual(diy_config_version(
            goods_type=108, is_new_rgb2tl_ble_iot=False), 0)
        # Goods-over-model conflict for 108 both ways.
        self.assertEqual(diy_config_version(
            108, model="H6185", is_new_rgb2tl_ble_iot=False), 0)
        self.assertEqual(diy_config_version(
            108, model="H6102", pact_type=10,
            is_new_rgb2tl_ble_iot=True), 1)

    def test_n3_new_rgb2tl_predicates_from_identity(self):
        sentinel = NEW_RGB2TL_SENTINEL_PACT
        self.assertEqual(sentinel, (65535, 255))
        self.assertEqual(NEW_RGB2TL_SKUS, frozenset(
            ("H613B", "H613D", "H613A", "H613C", "H613E", "H613F")))
        self.assertEqual(NEW_RGB2TL_BLE_IOT_SKUS, frozenset(
            ("H615A", "H615B", "H615C", "H615D", "H615E")))
        for sku in sorted(NEW_RGB2TL_BLE_IOT_SKUS):
            self.assertTrue(is_new_rgb2tl_4_ble_iot(sku, *sentinel))
            self.assertFalse(is_new_rgb2tl(sku, *sentinel))
            # Derived through the selector: goods 108/40 legacy.
            self.assertEqual(diy_config_version(
                108, model=sku, pact_type=65535, pact_code=255), 1)
            self.assertEqual(diy_config_version(
                40, model=sku, pact_type=65535, pact_code=255), 1)
            # Non-sentinel pact -> modern.
            self.assertEqual(diy_config_version(
                108, model=sku, pact_type=2, pact_code=1), 0)
        for sku in sorted(NEW_RGB2TL_SKUS):
            self.assertTrue(is_new_rgb2tl(sku, *sentinel))
            self.assertFalse(is_new_rgb2tl_4_ble_iot(sku, *sentinel))
            self.assertEqual(diy_config_version(
                39, model=sku, pact_type=65535, pact_code=255), 1)
            self.assertEqual(diy_config_version(
                39, model=sku, pact_type=10, pact_code=1), 0)
        # SKU outside the set: false regardless of pact, and the
        # pact need not even be stated.
        self.assertEqual(diy_config_version(108, model="H6185"), 0)
        self.assertEqual(diy_config_version(39, model="H6185"), 0)

    def test_n3_ota_type_hard_version_parsing(self):
        cases = {
            "1.00.00": "Telink", "1.99.99": "Telink",
            "2.01.00": "BK_01", "2.01.01": "BK_01",
            "2.02.00": None,
            "3.01.00": "FRK_01", "3.02.00": "FRK_02",
            "3.03.00": "FRK_03", "3.04.00": "FRK_AI",
            "3.06.00": "FRK_06", "3.07.00": "FRK_O7",
            "3.08.00": "FRK_O8", "3.05.00": "FRK_DEF",
            "3.99.00": "FRK_DEF",
            "4.01.00": None, "": None, None: None,
            "3.1.0": None, "3.01": None, "3010000": None,
        }
        for hard, expected in cases.items():
            self.assertEqual(parse_ota_type(hard), expected, hard)
        self.assertTrue(is_telink_ota("1.02.03"))
        self.assertFalse(is_telink_ota("3.01.00"))
        self.assertTrue(is_bk_ota_v1("2.01.00"))
        # BK major "2" confirmed: 7.6.21 Category.java:26
        # type_data_roadmap = "2" (82657bd readiness review).
        self.assertTrue(is_bk_ota_v1("2.01.01"))
        self.assertFalse(is_bk_ota_v1("2.02.00"))
        for minor in ("01", "02", "03", "06", "07", "08", "05"):
            self.assertTrue(is_frk_ota_v1(f"3.{minor}.00"), minor)
        self.assertFalse(is_frk_ota_v1("3.04.00"))  # FRK_AI
        # Derived through the selector (goods 2 / 6, Telink model).
        self.assertEqual(diy_config_version(
            2, model="H6001", hard_version="3.01.00"), 0)
        self.assertEqual(diy_config_version(
            2, model="H6001", hard_version="2.01.00"), 0)
        self.assertEqual(diy_config_version(
            2, model="H6001", hard_version="1.00.00"), 1)
        self.assertEqual(diy_config_version(
            6, model="H6194", hard_version="3.04.00"), 1)
        self.assertEqual(diy_config_version(
            model="H614A", hard_version="1.00.00"), 1)
        self.assertEqual(diy_config_version(
            model="H614A", hard_version="3.01.00"), 0)

    def test_n3_unresolved_selection_fails_closed(self):
        # No identity at all, and goods-miss without a SKU: the
        # model map might select legacy, so no guessed 0.
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version()
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version(9999)
        # Winning rule needs pact / SKU / hard version unstated.
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version(108, model="H615A")
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version(108)
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version(17, model="H6185")
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version(2, model="H6001")
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version(model="H614A")
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version(20)
        # Stated predicate contradicting the hard version.
        with self.assertRaises(DiyConfigUnresolvedError):
            diy_config_version(model="H614A", hard_version="3.01.00",
                               is_telink_ota=True)
        # It is a ValueError, so existing callers still catch it.
        with self.assertRaises(ValueError):
            diy_config_version(model="H613E")
        # Decided short-circuits stay resolved without extra input.
        self.assertEqual(diy_config_version(25, pact_type=2), 0)
        self.assertEqual(diy_config_version(
            2, model="H6001", is_frk_ota_v1=True), 0)
        self.assertEqual(diy_config_version(6, model="H6001"), 1)
        # Complete maps: unlisted pair is the exact APK default.
        self.assertEqual(diy_config_version(9999, model="H9999"), 0)

    def test_n3_identity_gate_selects_envelope_or_refuses(self):
        legacy = build_diy_protocol_upload_frames_for_identity(
            7, 1, 2, 50, ((255, 0, 0),), goods_type=108,
            model="H615A", pact_type=65535, pact_code=255)
        self.assertEqual(legacy, build_diy_protocol_upload_frames(
            1, 7, 1, 2, 50, ((255, 0, 0),)))
        modern = build_diy_protocol_upload_frames_for_identity(
            7, 1, 2, 50, ((255, 0, 0),), goods_type=136,
            model="H6185")
        self.assertEqual(modern, build_diy_protocol_upload_frames(
            0, 7, 1, 2, 50, ((255, 0, 0),)))
        with self.assertRaises(DiyConfigUnresolvedError):
            build_diy_protocol_upload_frames_for_identity(
                7, 1, 2, 50, goods_type=108, model="H615A")

    def test_template_and_v7_and_in_scenes_envelopes(self):
        self.assertEqual(DIY_TEMPLATE_CONTROLLERS, {
            "MultiDiyTempalteController": (2, False),
            "MultiDiyTempalteControllerV2": (10, True),
            "MultiDiyTempalteController4Rgb": (1, False)})
        frames = build_diy_template_frames(
            "MultiDiyTempalteControllerV2", b"\x09\x01\x02")
        self.assertEqual(frames[0][4], 10)
        self.assertEqual(frames[0][5:7], b"\x01\x02")  # first byte stripped
        with self.assertRaises(ValueError):
            build_diy_template_frames("MultiDiyTempalteControllerV2", b"")
        for command, ack in ((91, 3), (92, 3), (3, 2), (9, 2), (4, 2)):
            self.assertEqual(diy_v7_ack_index(command), ack)
            frames = build_diy_v7_frames(b"\x01", command)
            self.assertEqual(frames[0][4], command)
        for source, command in (("graffiti", 3), ("graffiti_v3", 9),
                                ("diy_protocol", 4), ("raw", 9)):
            frames = build_multiple_diy_in_scenes_frames(source, b"\x01")
            self.assertEqual(frames[0][4], command)
        with self.assertRaises(ValueError):
            build_multiple_diy_in_scenes_frames("unknown", b"\x01")


class N2MusicEffectTests(unittest.TestCase):
    def test_only_colours_and_h6057_serializers(self):
        colours = ((255, 0, 0), (0, 255, 0))
        payload = only_colours_music_bytes(colours)
        self.assertEqual(payload.hex(), "02ff000000ff00")
        self.assertEqual(parse_only_colours_music_bytes(payload), colours)
        payload = h6057_music_bytes(((255, 0, 0),))
        self.assertEqual(payload.hex(), "01ff0000010000")
        self.assertEqual(parse_h6057_music_bytes(payload),
                         (((255, 0, 0),), 1, 0, 0))
        with self.assertRaises(ValueError):
            only_colours_music_bytes(())
        self.assertEqual(len(default_music_colours()), 7)

    def test_dangyang_conditional_trailing_fields(self):
        self.assertEqual(
            dangyang_music_bytes(((255, 0, 0),)).hex(), "01ff000000")
        self.assertEqual(
            dangyang_music_bytes(((255, 0, 0),), direction=4).hex(),
            "01ff000004030800")
        self.assertEqual(
            parse_dangyang_music_bytes(bytes.fromhex("01ff000000")),
            (((255, 0, 0),), 0, None, None))
        self.assertEqual(
            parse_dangyang_music_bytes(bytes.fromhex("01ff000004030800")),
            (((255, 0, 0),), 4, (3, 8), 0))

    def test_companion_packetizer_boundaries_golden(self):
        cases = {
            13: ["a30001024131000102030405060708090a0b0cdc",
                 "a3ff00000000000000000000000000000000005c"],
            14: ["a30001024131000102030405060708090a0b0cdc",
                 "a3ff0d0000000000000000000000000000000051"],
            30: ["a30001024131000102030405060708090a0b0cdc",
                 "a3ff0d0e0f101112131415161718191a1b1c1d51"],
            31: ["a30001034131000102030405060708090a0b0cdd",
                 "a3010d0e0f101112131415161718191a1b1c1daf",
                 "a3ff1e0000000000000000000000000000000042"],
        }
        for size, expected in cases.items():
            frames = build_music_companion_frames(49, bytes(range(size)))
            self.assertEqual([f.hex() for f in frames], expected)
            recovered = reassemble_multi_v2(frames, bytes((65, 49)))
            self.assertEqual(recovered[:size], bytes(range(size)))
        # Single-comm-byte form is makeSendBytesV1.
        frames = multi_v2_frames(b"\x01", bytes((65,)))
        self.assertEqual(frames[0][:6], bytes((0xA3, 0, 1, 2, 65, 1)))

    def test_music_class_registry_and_upload(self):
        self.assertEqual(len(MUSIC_EFFECT_CLASSES), 19)
        by_name = {c.class_name: c for c in MUSIC_EFFECT_CLASSES}
        self.assertEqual(by_name["H6057MusicCaiHui"].music_code, 85)
        self.assertEqual(by_name["ChuanSuoMusicH7037"].music_code, -114)
        self.assertEqual(by_name["DangYangMusic4H610B"].family, "dangyang")
        frames = build_new_music_upload_frames(
            "H6057MusicCaiHui", ((255, 0, 0),), dream_effect=0)
        self.assertEqual(
            [f.hex() for f in frames],
            ["a3000102415501ff00000100000000000000004b",
             "a3ff00000000000000000000000000000000005c"])
        self.assertEqual(
            music_effect_bytes("CuiCanMusic4H705a", ((255, 0, 0),)).hex(),
            "01ff0000")
        with self.assertRaises(ValueError):
            music_effect_bytes("RgbMusicCuiCan", ((255, 0, 0),))
        self.assertEqual(NEW_MUSIC_DISPATCH[49], "RgbMusicCuiCan")
        self.assertEqual(MUSIC_EFFECT_CODE_LISTS["h7033"],
                         (89, 72, 90, 91, 92, 93, 52))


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
        music = items["device-resident music upload"]
        self.assertNotIn("AbsNewMusicEffect.toBytes serializer +",
                         music.single_artifact)
        diy = items["richer DIY upload envelopes"]
        self.assertNotIn("DiyProtocol.toBytes / graffiti",
                         diy.single_artifact)
        for item in QUEUE_REGISTRY:
            self.assertIn(item.status, ("done", "blocked", "partial"))
            if item.status != "done":
                self.assertTrue(item.single_artifact, item.item)


if __name__ == "__main__":
    unittest.main()
