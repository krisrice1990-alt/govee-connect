"""Queue-A (91650c5): native settings / device music / H1162 / R16D0 / R2A80.

Evidence: APK 7.6.21 supplement concrete AbsNewMusicEffect
classes naming their SKU (getMusicCode + makeDefParams defaults),
MultipleController4Music A3/65 upload with ACK value[3]==0,
LightSwitchH6057Controller cmd 48 write/readback.  Everything is
experimental/hardware-unproven; no selector, sensitivity or
music readback is claimed.  H1162 beyond power, H705A music
runtime, richer DIY per-SKU selection and the other native
settings remain blocked on single named artifacts.
"""

from __future__ import annotations

import asyncio
import importlib
import importlib.util
import pathlib
import sys
import types
import unittest

if "bleak" not in sys.modules:
    _bleak = types.ModuleType("bleak")
    _bleak.BleakClient = type("BleakClient", (), {})
    sys.modules["bleak"] = _bleak
    _exc = types.ModuleType("bleak.exc")
    _exc.BleakError = type("BleakError", (Exception,), {})
    sys.modules["bleak.exc"] = _exc
    _bleak.exc = _exc

try:
    from tests import test_effect_clear_production_path as eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
dm = importlib.import_module("gcp064.device_music_protocol")
native = importlib.import_module("gcp064.native_light_settings")
r16 = importlib.import_module("gcp064.r16d0_protocol")
# Seed coordinator_base TYPE_CHECKING-only annotation names (same
# offline-harness pattern as test_h6181_wiring_v068).
if "gcp064.coordinator_base" not in sys.modules:
    _base_path = (
        pathlib.Path(__file__).resolve().parents[1]
        / "custom_components" / "govee_connect" / "coordinator_base.py"
    )
    _spec = importlib.util.spec_from_file_location(
        "gcp064.coordinator_base", _base_path)
    _base_mod = importlib.util.module_from_spec(_spec)
    for _name in ("PreModeSnapshot", "LowBlueLightState",
                  "GoveeEncryptionSession", "BulkStatusCollector",
                  "R16D0StatusAssembler", "ProfileWriter"):
        setattr(_base_mod, _name, type(_name, (), {}))
    sys.modules["gcp064.coordinator_base"] = _base_mod
    _spec.loader.exec_module(_base_mod)

modes = importlib.import_module("gcp064.coordinator_modes")
segments = importlib.import_module("gcp064.coordinator_segments")

# Exact goldens: A3 00 01 02 41 <code> <13 payload bytes> / A3 FF
# <rest>, default colours, class makeDefParams fields, XOR tail.
GOLDENS = {
    ("H6057", "yuedong"): (
        "a3000102413307ff0000ff7f00ffff0000ff0055",
        "a3ff0000ff00ffff8b00ff0101000000000000d7",  # sub=1 dream=1 dir=0
    ),
    ("H6057", "caihui"): (
        "a3000102415507ff0000ff7f00ffff0000ff0033",
        "a3ff0000ff00ffff8b00ff0100000000000000d6",  # dream=0
    ),
    ("H6078", "yuedong"): (
        "a3000102414807ff0000ff7f00ffff0000ff002e",
        "a3ff0000ff00ffff8b00ff0000000000000000d7",
    ),
    ("H7037", "chuansuo"): (  # code -114 -> wire 0x8E
        "a3000102418e07ff0000ff7f00ffff0000ff00e8",
        "a3ff0000ff00ffff8b00ff0000000000000000d7",
    ),
    ("H610B", "dangyang"): (  # direction=0, no centre/shape on wire
        "a3000102413a07ff0000ff7f00ffff0000ff005c",
        "a3ff0000ff00ffff8b00ff0000000000000000d7",
    ),
}


def _frame(head: bytes) -> bytes:
    frame = bytearray(20)
    frame[: len(head)] = head
    checksum = 0
    for byte in frame[:-1]:
        checksum ^= byte
    frame[-1] = checksum
    return bytes(frame)


class DeviceMusicRegistryTests(unittest.TestCase):
    def test_exact_golden_frames(self):
        for (sku, slug), expected in GOLDENS.items():
            frames = dm.build_device_music_frames(dm.device_music_effect(sku, slug))
            self.assertEqual(tuple(f.hex() for f in frames), expected, (sku, slug))

    def test_all_registered_effects_frame_and_gate(self):
        total = 0
        for sku, effects in dm.DEVICE_MUSIC_EFFECTS.items():
            profile = const.get_profile(sku)
            self.assertEqual(
                profile.device_music_effects,
                tuple(e.slug for e in effects), sku)
            self.assertEqual(profile.support_quality.value, "experimental", sku)
            self.assertIn("hardware-unproven", profile.support_qualification, sku)
            for effect in effects:
                total += 1
                frames = dm.build_device_music_frames(effect)
                for frame in frames:
                    adapter.require_profile_packet(frame, profile)
                self.assertEqual(
                    adapter.upload_ack_subtype(
                        frames, len(frames) - 1, sku, profile=profile),
                    65, (sku, effect.slug))
        self.assertEqual(total, 17)

    def test_h6057_dream_defaults_per_class(self):
        dreams = {
            e.slug: dict(e.defaults)["dream_effect"]
            for e in dm.DEVICE_MUSIC_EFFECTS["H6057"]
        }
        self.assertEqual(dreams, {
            "yuedong": 1, "jiezou": 0, "nengliang": 0, "pinpu": 1,
            "caihui": 0, "guangbo": 1, "pugongying": 1,
        })

    def test_wrong_sku_and_unknown_slug_refused(self):
        frames = dm.build_device_music_frames(
            dm.device_music_effect("H6057", "yuedong"))
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(frames[0], const.get_profile("H6078"))
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(frames[0], const.get_profile("H6054"))
        with self.assertRaises(ValueError):
            dm.device_music_effect("H6057", "dangyang")
        with self.assertRaises(ValueError):
            dm.device_music_effect("H705A", "cuican")  # frames-only

    def test_ack_parser(self):
        self.assertTrue(dm.parse_device_music_ack(_frame(bytes((0xA3, 65, 51, 0)))))
        self.assertFalse(dm.parse_device_music_ack(_frame(bytes((0xA3, 65, 51, 1)))))
        self.assertIsNone(dm.parse_device_music_ack(_frame(bytes((0xA3, 66, 51, 0)))))
        self.assertIsNone(dm.parse_device_music_ack(b"\xa3\x41\x33\x00"))


class _FakeModes(modes._ActiveModeMixin):
    def __init__(self, model):
        self.model = model
        self.profile = const.get_profile(model)
        self.device_music_effect = None
        self.music_mode = "off"
        self.effect = "scene"
        self.diy_code = 3
        self.data = {}
        self.sent = None
        self.ack_kwargs = None

    def _enforce_not_cloud_only(self, feature):
        pass

    async def async_write_effect_sequence(self, packets, **kwargs):
        self.sent = packets
        self.ack_kwargs = kwargs
        kwargs["packet_write_guard"](0)

    def async_set_updated_data(self, data):
        self.data = data


class DeviceMusicRuntimeTests(unittest.TestCase):
    def test_upload_ack_required_and_state_after_ack(self):
        fake = _FakeModes("H6057")
        asyncio.run(fake.async_set_device_music_effect("pinpu"))
        self.assertEqual(
            fake.sent,
            dm.build_device_music_frames(dm.device_music_effect("H6057", "pinpu")))
        self.assertTrue(fake.ack_kwargs["require_upload_ack"])
        self.assertEqual(fake.ack_kwargs["upload_ack_index"], len(fake.sent) - 1)
        self.assertEqual(fake.device_music_effect, "pinpu")
        self.assertEqual(fake.music_mode, "pinpu")

    def test_unlisted_effect_refused_before_write(self):
        fake = _FakeModes("H610B")
        with self.assertRaises(ValueError):
            asyncio.run(fake.async_set_device_music_effect("yuedong"))
        self.assertIsNone(fake.sent)
        self.assertIsNone(fake.device_music_effect)


class NativeLightSwitchTests(unittest.TestCase):
    def test_exact_frames_gate_and_readback(self):
        profile = const.get_profile("H6057")
        self.assertEqual(profile.boolean_controls, frozenset({"light_switch"}))
        self.assertEqual(profile.read_domains, frozenset())
        on = adapter.build_boolean_control("light_switch", True, "H6057", profile=profile)
        off = adapter.build_boolean_control("light_switch", False, "H6057", profile=profile)
        query = adapter.build_boolean_control_query("light_switch", "H6057", profile=profile)
        self.assertEqual(on.hex(), "333001" + "00" * 16 + "02")
        self.assertEqual(off.hex(), "333000" + "00" * 16 + "03")
        self.assertEqual(query.hex(), "aa30" + "00" * 17 + "9a")
        for frame in (on, off, query):
            adapter.require_profile_packet(frame, profile)
        # Not admitted on any other profile.
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(on, const.get_profile("H6078"))
        with self.assertRaises(ValueError):
            adapter.build_boolean_control("light_switch", True, "H6078")
        self.assertTrue(native.parse_h6057_light_switch_reply(
            _frame(bytes((0xAA, 0x30, 1)))))
        self.assertFalse(native.parse_h6057_light_switch_reply(
            _frame(bytes((0xAA, 0x30, 0)))))
        self.assertIsNone(native.parse_h6057_light_switch_reply(
            _frame(bytes((0xAA, 0x30, 2)))))

    def test_other_native_settings_blocked_single_artifact(self):
        self.assertEqual(len(native.BLOCKED_NATIVE_SETTINGS), 15)
        for record in native.BLOCKED_NATIVE_SETTINGS:
            self.assertIn("caller", record.single_artifact, record.setting)


class _FakeSegments(segments._SegmentMixin):
    def __init__(self, model, pact=(1, 1)):
        self.model = model
        self.profile = const.device_profile(model, *pact)
        self.segment_colors = [(255, 255, 255)] * self.profile.segment_count
        self.segment_brightness = [100] * self.profile.segment_count
        self.segment_state_source = "initial"
        self.segment_state_observed_at = None
        self._segment_groups_observed = set()
        self._segment_query_colors = None
        self._segment_query_brightness = None
        self.rgb_color_source = "initial"
        self.color_temp_kelvin_source = "initial"
        self.data = {}
        self.sent = []
        from contextlib import asynccontextmanager

        class _Arbiter:
            @asynccontextmanager
            async def hold(self, intent, wait=True):
                yield True

        self._control_arbiter = _Arbiter()

    def _enforce_not_cloud_only(self, feature):
        pass

    async def send_command(self, packet, **kwargs):
        self.sent.append(packet)

    def async_set_updated_data(self, data):
        self.data = data

    async def async_mask_transaction(self):
        raise AssertionError("group API must go through async_set_segment_brightness")


class R2A80GroupBrightnessTests(unittest.TestCase):
    def test_write_only_group_brightness_optimistic_not_raising(self):
        fake = _FakeSegments("R2A80")
        # Bypass mask transaction wrapper (unrelated machinery).
        fake.async_set_segment_brightness = (
            lambda segs, value: fake._async_set_segment_brightness(segs, value))
        asyncio.run(fake.async_set_segment_brightness_group(1, 40))
        self.assertEqual(len(fake.sent), 1)
        self.assertEqual(fake.segment_brightness,
                         [100, 100, 100, 40, 40, 40, 40,
                          100, 100, 100, 100, 100, 100, 100])
        self.assertEqual(fake.segment_state_source, "optimistic")
        self.assertEqual(fake.segment_brightness_group_levels(),
                         (100, 40, 100, 100))
        # Mask carries exactly group 1 segments 3-6 (bits 3..6).
        packet = fake.sent[0]
        self.assertIn(bytes((0b01111000, 0)), packet)

    def test_group_index_refused_and_nonuniform_level_unknown(self):
        fake = _FakeSegments("R2A81", pact=(2, 1))
        with self.assertRaises(ValueError):
            asyncio.run(fake.async_set_segment_brightness_group(4, 40))
        fake.segment_brightness[0] = 10
        self.assertIsNone(fake.segment_brightness_group_levels()[0])

    def test_restricted_pact_has_no_groups(self):
        profile = const.device_profile("R2A80", None, None)
        self.assertEqual(profile.segment_brightness_groups, ())


class R16D0WalkTests(unittest.TestCase):
    def test_unknown_tlvs_and_trailing_retained(self):
        stream = (
            bytes((0x01, 1, 1))                      # power on
            + bytes((0x05, 3, 0xAA, 0xBB, 0xCC))     # mode raw
            + bytes((0xA3, 1, 1))                    # gradual
            + bytes((0x77, 2, 0x10, 0x20))           # unknown TLV
            + b"\x99"                                # trailing byte
        )
        status = r16.parse_r16d0_status_stream(stream)
        self.assertIsNotNone(status)
        self.assertTrue(status.is_on)
        self.assertTrue(status.gradual)
        self.assertEqual(status.mode_raw, bytes((0xAA, 0xBB, 0xCC)))
        self.assertEqual(status.unknown_tlvs, ((0x77, bytes((0x10, 0x20))),))
        self.assertEqual(status.trailing, b"\x99")


class BlockedRemainderTests(unittest.TestCase):
    def test_h1162_and_h705a_boundaries_recorded(self):
        blocked = importlib.import_module("gcp064.blocked_routes")
        record = blocked.BLOCKED_ROUTE_RECORDS["H1162"]
        self.assertIn("capture", record.missing_capture)
        self.assertIn("H705A", dm.FRAMES_ONLY_EFFECTS)
        self.assertNotIn("H705A", dm.DEVICE_MUSIC_EFFECTS)
        # H705A profile gains no device-music claim.
        self.assertEqual(const.get_profile("H705A").device_music_effects, ())


if __name__ == "__main__":
    unittest.main()
