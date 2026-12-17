"""Batch B F3: H613A/B/D/E state readback (v0.7.4 review).

APK evidence: BleReadManager registers Switch/Brightness/Mode
controllers; AbsSingleController AA reads vs 33 writes, write result
frame[2]==0; AbsModeController selector 01; Mode.parseSubMode
dispatch (3/14 music, 4 scenes, 10 DIY, else colour);
SubModeScenes signed LE selector; Bytes.p static 0x0D layout.
Implemented, hardware-unverified: no physical reply has been
observed, so assumed_state drops only after a real power reply.

The notification drive binds the real _NotificationMixin to a fake
coordinator (same offline pattern as test_h6181_wiring_v068; the
concrete coordinator needs a live HA entry) and feeds exact reply
frames through the real _notify_callback. Query frames are asserted
byte-exact and against the adapter packet gate.
"""

from __future__ import annotations

import importlib
import time
import types
import unittest

try:
    from tests import test_h6181_wiring_v068 as _h6181  # noqa: F401
except ImportError:  # pragma: no cover - direct module run
    import test_h6181_wiring_v068 as _h6181  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
scenes = importlib.import_module("gcp064.scenes")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
h613 = importlib.import_module("gcp064.h613839_status")
coordinator_status = importlib.import_module("gcp064.coordinator_status")
notifications = importlib.import_module("gcp064.coordinator_notifications")
ParsedMode = coordinator_status.ParsedMode
StatusDomain = coordinator_status.StatusDomain
ReadDomain = const.ReadDomain


def frame(*body: int) -> bytes:
    raw = bytearray(20)
    raw[: len(body)] = body
    check = 0
    for byte in raw[:19]:
        check ^= byte
    raw[19] = check
    return bytes(raw)


POWER_ON = frame(0xAA, 0x01, 0x01)
POWER_OFF = frame(0xAA, 0x01, 0x00)
BRIGHT_50PCT = frame(0xAA, 0x04, 50)
MODE_SCENE_DATING = frame(0xAA, 0x05, 0x04, 5, 0)
MODE_RGB_RED = frame(0xAA, 0x05, 0x0D, 255, 0, 0, 0, 0)
MODE_KELVIN_5000 = frame(
    0xAA, 0x05, 0x0D, 255, 255, 255, 0x13, 0x88, 255, 228, 206
)
ACK_MODE = frame(0xAA, 0x05, 0x00)


class ProfileWiringTests(unittest.TestCase):
    def test_abde_wired_cf_not(self) -> None:
        for model in ("H613A", "H613B", "H613D", "H613E"):
            profile = const.get_profile(model)
            self.assertEqual(profile.status_grammar, "H613839", model)
            self.assertEqual(
                profile.read_domains,
                frozenset(
                    {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}
                ),
                model,
            )
            self.assertEqual(profile.colour_mode_query_selector, 1, model)
            self.assertTrue(profile.state_readable, model)
            # No setup-required gate: a silent device must not break
            # setup; state stays unknown/assumed instead.
            self.assertEqual(profile.setup_required_read_domains, frozenset(), model)
        for model in ("H613C", "H613F"):
            profile = const.get_profile(model)
            self.assertIsNone(profile.status_grammar, model)
            self.assertEqual(profile.read_domains, frozenset(), model)

    def test_kelvin_readback_only_where_ct_advertised(self) -> None:
        self.assertTrue(const.get_profile("H613E").static_readback_kelvin)
        for model in ("H613A", "H613B", "H613D"):
            self.assertFalse(const.get_profile(model).static_readback_kelvin, model)
            self.assertTrue(
                const.get_profile(model).static_readback_echoes_color, model
            )

    def test_exact_query_frames_and_gates(self) -> None:
        self.assertEqual(
            h613.build_query("power").hex(),
            "aa010000000000000000000000000000000000ab",
        )
        self.assertEqual(
            h613.build_query("brightness").hex(),
            "aa040000000000000000000000000000000000ae",
        )
        # AbsModeController.p() selector 01.
        self.assertEqual(
            h613.build_query("colour_mode").hex(),
            "aa050100000000000000000000000000000000ae",
        )
        for model in ("H613A", "H613B", "H613D", "H613E"):
            profile = const.get_profile(model)
            for domain in ("power", "brightness", "colour_mode"):
                query = h613.build_query(domain)
                h613.require_query(query, profile.read_domains)
                # The generated adapter gate also admits them
                # (defence in depth; batch A owns that validator).
                adapter.require_profile_packet(query, profile)
        with self.assertRaises(ValueError):
            h613.build_query("firmware")
        with self.assertRaises(ValueError):
            h613.require_query(frame(0xAA, 0x06), const.get_profile("H613E").read_domains)

    def test_pact_branches_keep_grammar_and_wire_range(self) -> None:
        cases = {
            (10, 1): None,  # percent (observed Felisha branch)
            (10, 2): None,
            (65535, 255): (6, 254),  # sentinel / legacy
            (1, 1): (20, 254),  # ordinary pact
            (None, None): (6, 254),  # unknown-pact named guess
        }
        for model in ("H613A", "H613B", "H613D", "H613E"):
            for pact, wire_range in cases.items():
                profile = const.device_profile(model, *pact)
                self.assertEqual(profile.status_grammar, "H613839", (model, pact))
                self.assertEqual(profile.brightness_wire_range, wire_range, (model, pact))


class ClassifyTests(unittest.TestCase):
    def test_ack_never_mode_read(self) -> None:
        for pending in (None, "colour_mode", "power"):
            kind, status, reason = h613.classify_frame(ACK_MODE, pending_domain=pending)
            self.assertEqual((kind, status, reason), ("ack", None, "mode_write_ack"))

    def test_zero_byte_needs_pending_context(self) -> None:
        kind, status, _ = h613.classify_frame(POWER_OFF)
        self.assertEqual((kind, status), ("ack", None))
        kind, status, _ = h613.classify_frame(POWER_OFF, pending_domain="power")
        self.assertEqual(kind, "status")
        self.assertFalse(status.is_on)
        # Wrong-domain pending does not qualify a zero byte.
        kind, _, _ = h613.classify_frame(POWER_OFF, pending_domain="brightness")
        self.assertEqual(kind, "ack")

    def test_malformed_truncated_bad_checksum(self) -> None:
        self.assertEqual(h613.classify_frame(POWER_ON[:19])[0], "reject")
        self.assertEqual(h613.classify_frame(POWER_ON + b"\x00")[0], "reject")
        bad = bytearray(POWER_ON)
        bad[-1] ^= 1
        self.assertEqual(
            h613.classify_frame(bytes(bad)), ("reject", None, "invalid_checksum")
        )
        self.assertEqual(
            h613.classify_frame(frame(0xAA, 0x06, 1))[2], "unsupported_domain"
        )
        self.assertEqual(
            h613.classify_frame(frame(0x33, 0x01, 0x01))[0], "reject"
        )

    def test_mode_dispatch_unknowns_not_invented(self) -> None:
        music = h613.parse_status_reply(frame(0xAA, 0x05, 14, 1, 2, 3))
        self.assertEqual(music.submode, 14)
        parsed = coordinator_status.parse_color_mode(
            music, "H613E", profile=const.get_profile("H613E")
        )
        self.assertEqual(parsed.mode, ParsedMode.MUSIC)
        self.assertIsNone(parsed.music_mode)
        diy = h613.parse_status_reply(frame(0xAA, 0x05, 10, 7, 0))
        parsed = coordinator_status.parse_color_mode(
            diy, "H613E", profile=const.get_profile("H613E")
        )
        self.assertEqual(parsed.mode, ParsedMode.DIY)
        self.assertIsNone(parsed.diy_code)
        other = h613.parse_status_reply(frame(0xAA, 0x05, 2, 255, 0, 0, 1))
        parsed = coordinator_status.parse_color_mode(
            other, "H613E", profile=const.get_profile("H613E")
        )
        self.assertEqual(parsed.mode, ParsedMode.COLOUR)
        self.assertIsNone(parsed.rgb_color)
        self.assertIsNone(parsed.color_temp_kelvin)

    def test_static_rgb_and_kelvin(self) -> None:
        profile = const.get_profile("H613E")
        rgb = coordinator_status.parse_color_mode(
            h613.parse_status_reply(MODE_RGB_RED), "H613E", profile=profile
        )
        self.assertEqual((rgb.mode, rgb.rgb_color, rgb.color_temp_kelvin),
                         (ParsedMode.COLOUR, (255, 0, 0), None))
        kelvin = coordinator_status.parse_color_mode(
            h613.parse_status_reply(MODE_KELVIN_5000), "H613E", profile=profile
        )
        self.assertEqual((kelvin.mode, kelvin.rgb_color, kelvin.color_temp_kelvin),
                         (ParsedMode.COLOUR, None, 5000))
        with self.assertRaises(ValueError):
            coordinator_status.parse_color_mode(
                h613.parse_status_reply(
                    frame(0xAA, 0x05, 0x0D, 255, 255, 255, 0x03, 0xE8)
                ),
                "H613E",
                profile=profile,
            )


class NotificationDriveTests(unittest.TestCase):
    """Real _notify_callback on a fake coordinator (offline pattern)."""

    def _fake(self, model="H613E", pact=(10, 1)):
        profile = const.device_profile(model, *pact)
        fake = types.SimpleNamespace()
        fake.profile = profile
        fake.model = model
        fake.address = "AA:BB:CC:DD:EE:FF"
        fake.data = {}
        fake._expected_state = {}
        fake._dreamview_private_write = False
        fake._setting_ack = None
        fake._upload_ack = None
        fake._client = None
        fake._notification_token = object()
        fake._profile_generation = 0
        fake._encryption = None
        fake._last_rx_monotonic = None
        fake._bulk_collector = None
        fake._h613_pending_queries = {}
        fake._field_revisions = {}
        fake.packets = []
        fake.is_on = None
        fake.brightness_pct = None
        fake.color_mode = None
        fake._static_rgb_known = False
        fake.rgb_color_source = "initial"
        fake.color_temp_kelvin_source = "initial"
        fake.rgb_color = (255, 255, 255)
        fake.color_temp_kelvin = None
        fake.scene_name_set = frozenset(
            key
            for key, scene in scenes.MODEL_SCENES.get(
                profile.scene_catalogue_sku or model, {}
            ).items()
            if scenes.scene_supported(scene, profile)
        )
        fake._scene_code = None
        fake.music_mode = "off"
        fake.effect = None
        fake.diy_code = None
        fake.video_mode = "off"
        fake._music_palette = None
        fake._music_body = None
        fake.music_sensitivity = None
        fake.music_color = None
        fake.music_calm = False
        fake.music_fixed_colour = None
        fake.music_left_colour = None
        fake.music_right_colour = None
        fake.white_brightness = None
        fake.left_bar_kelvin = None
        fake.right_bar_kelvin = None
        fake.static_gradual = None
        fake._blank_screen_notification_revision = 0
        fake.fw_version = None
        fake.hw_version = None
        fake.boolean_control_state = {}
        fake.low_blue_light = None

        def _record_packet(direction, data, **kw):
            entry = {"direction": direction, "frame": data, **kw}
            fake.packets.append(entry)
            return entry

        def _mark_received(domain, *fields):
            for field in fields:
                fake._field_revisions[field] = fake._field_revisions.get(field, 0) + 1

        fake._record_packet = _record_packet
        fake._mark_received = _mark_received
        fake.async_set_updated_data = lambda data: setattr(fake, "data", data)
        fake._observe_identity_field = lambda field, value: True
        fake.identity_fields_confirmed = lambda fields=None: True
        fake._handle_dreamview_notification = lambda data: False
        mixin = notifications._NotificationMixin
        for name in (
            "_notify_callback",
            "_apply_color_mode_payload",
            "_accept_expected",
            "_accept_expected_values",
            "_handle_bulk_notification",
            "_arm_h613_pending",
            "_h613_pending_domain",
        ):
            setattr(fake, name, types.MethodType(getattr(mixin, name), fake))
        return fake

    def _arm_all(self, fake, deadline=None):
        deadline = time.monotonic() + 2.0 if deadline is None else deadline
        for domain in ("power", "brightness", "colour_mode"):
            fake._arm_h613_pending(domain, deadline=deadline)

    def test_startup_unknown_then_replies_confirm(self) -> None:
        fake = self._fake()
        self.assertIsNone(fake.is_on)
        self.assertIsNone(fake.brightness_pct)
        self._arm_all(fake)
        fake._notify_callback(None, bytearray(POWER_OFF))
        self.assertIs(fake.is_on, False)
        fake._notify_callback(None, bytearray(BRIGHT_50PCT))
        self.assertEqual(fake.brightness_pct, 50)  # pact 10/1 percent
        fake._notify_callback(None, bytearray(MODE_SCENE_DATING))
        self.assertEqual(fake.color_mode, ParsedMode.SCENE)
        self.assertEqual(fake.effect, "dating")
        self.assertEqual(fake._scene_code, 5)
        self.assertEqual(fake._h613_pending_queries, {})

    def test_external_change_notification(self) -> None:
        fake = self._fake()
        fake.is_on = False
        fake._notify_callback(None, bytearray(POWER_ON))
        self.assertTrue(fake.is_on)
        fake._notify_callback(None, bytearray(MODE_RGB_RED))
        self.assertEqual(fake.color_mode, ParsedMode.COLOUR)
        self.assertEqual(fake.rgb_color, (255, 0, 0))
        self.assertIsNone(fake.effect)
        fake._notify_callback(None, bytearray(MODE_KELVIN_5000))
        self.assertEqual(fake.color_temp_kelvin, 5000)

    def test_ack_and_ambiguous_zero_change_nothing(self) -> None:
        fake = self._fake()
        fake.is_on = True
        fake.effect = "dating"
        fake.color_mode = ParsedMode.SCENE
        fake._notify_callback(None, bytearray(ACK_MODE))
        self.assertEqual(fake.effect, "dating")
        self.assertEqual(fake.packets[-1]["reason"], "mode_write_ack")
        fake._notify_callback(None, bytearray(POWER_OFF))  # no query pending
        self.assertTrue(fake.is_on)
        self.assertIn("ambiguous", fake.packets[-1]["reason"])

    def test_stale_reply_after_deadline_or_generation(self) -> None:
        fake = self._fake()
        fake.is_on = True
        self._arm_all(fake, deadline=time.monotonic() - 1)
        fake._notify_callback(None, bytearray(POWER_OFF))
        self.assertTrue(fake.is_on)  # expired pending: ACK-shaped
        self._arm_all(fake)
        fake._profile_generation += 1  # reconnect / profile change
        fake._notify_callback(None, bytearray(POWER_OFF))
        self.assertTrue(fake.is_on)

    def test_brightness_register_branches(self) -> None:
        # Sentinel pact: 6..254 register, raw 128 -> 50%.
        fake = self._fake(pact=(65535, 255))
        self._arm_all(fake)
        fake._notify_callback(None, bytearray(frame(0xAA, 0x04, 128)))
        self.assertEqual(fake.brightness_pct, 50)
        # Ordinary pact: 20..254 register, raw 136 -> 50%.
        fake = self._fake(pact=(1, 1))
        self._arm_all(fake)
        fake._notify_callback(None, bytearray(frame(0xAA, 0x04, 136)))
        self.assertEqual(fake.brightness_pct, 50)
        # Out-of-range replies rejected, never clamped into state.
        fake = self._fake()
        self._arm_all(fake)
        fake._notify_callback(None, bytearray(frame(0xAA, 0x04, 200)))
        self.assertIsNone(fake.brightness_pct)
        self.assertEqual(fake.packets[-1]["outcome"], "rejected")
        fake = self._fake(pact=(65535, 255))
        self._arm_all(fake)
        fake._notify_callback(None, bytearray(frame(0xAA, 0x04, 255)))
        self.assertIsNone(fake.brightness_pct)

    def test_malformed_frames_change_nothing(self) -> None:
        fake = self._fake()
        fake.is_on = True
        self._arm_all(fake)
        fake._notify_callback(None, bytearray(POWER_OFF[:19]))
        self.assertTrue(fake.is_on)
        bad = bytearray(POWER_OFF)
        bad[-1] ^= 1
        fake._notify_callback(None, bytes(bad))
        self.assertTrue(fake.is_on)
        self.assertEqual(fake.packets[-1]["outcome"], "rejected")

    def test_sibling_models_share_path(self) -> None:
        for model in ("H613A", "H613B", "H613D"):
            fake = self._fake(model=model)
            self._arm_all(fake)
            fake._notify_callback(None, bytearray(POWER_ON))
            fake._notify_callback(None, bytearray(MODE_SCENE_DATING))
            self.assertTrue(fake.is_on, model)
            self.assertEqual(fake.effect, "dating", model)


class SiblingAuditTests(unittest.TestCase):
    """Checklist applied to every light: no fabricated readback."""

    def test_read_domains_always_have_status_grammar(self) -> None:
        for model, profile in const.MODEL_PROFILES.items():
            if profile.read_domains:
                self.assertIsNotNone(profile.status_grammar, model)

    def test_catalogue_rows_stay_assumed(self) -> None:
        # The 400-row H617A catalogue family has no evidenced status
        # grammar in the supplied excerpts: readback stays unwired.
        catalogue = [
            p for p in const.MODEL_PROFILES.values()
            if p.command_grammar == "H617A" and p.status_grammar is None
        ]
        self.assertGreater(len(catalogue), 300)
        for profile in catalogue:
            self.assertEqual(profile.read_domains, frozenset())


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
