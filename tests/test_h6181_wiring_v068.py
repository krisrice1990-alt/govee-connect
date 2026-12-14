"""Worker-a H6181-family wiring (v0.6.8).

Wires the pure-Python h6181_protocol module into the adapter, profile
and coordinator for H6138, H6139, H6159 and H6182 (teh-hippo
ha-govee-led-ble@7a9b07a, MIT; hippo const.py H6138 L3937, H6139 L3996,
H6159 L4054, H6182 L4335; music_semantics.py H6139 L139, H6159 L164,
H6182 L214; h6181_*.ksy / h6139|h6159|h6182_*_status_reply.ksy).
Nothing here is hardware-proven: every profile is EXPERIMENTAL and
owner qualification of the H6181 revisions is still the user's step.

Exact-frame fixtures below are hand-derived from the .ksy layouts
(0x33 envelope, opcode, 17-byte body, XOR checksum of bytes 0..18),
not pasted builder output; the tests assert the real builders produce
exactly those bytes. The 9000 K companion (d9e1ff) and the 2000/4000 K
companions (ff8d0b / ffd5a1) come from the shared companion-colour
table the adapter itself uses.

Loading follows tests/test_effect_clear_production_path.py: it installs
the minimal kaitaistruct double and the HA stubs, then the real
modules are imported under its gcp064 package alias. The coordinator
notification drive additionally stubs bleak and seeds the four
TYPE_CHECKING-only annotation names coordinator_base.py references,
because that module cannot be imported offline as shipped (its class
annotations name PreModeSnapshot etc., which live behind
TYPE_CHECKING); that is a pre-existing offline-env limitation, not
worker-a code — the same import fails on the baseline tree.
"""

from __future__ import annotations

import importlib
import importlib.util
import pathlib
import sys
import types
import unittest

# bleak is not installed in this sandbox; the coordinator modules import
# it at module level, so stub it before anything gcp064 loads.
if "bleak" not in sys.modules:
    _bleak = types.ModuleType("bleak")

    class _BleakClient:  # pragma: no cover - stub for the offline harness
        pass

    _bleak.BleakClient = _BleakClient
    sys.modules["bleak"] = _bleak

try:
    from tests import test_effect_clear_production_path as eff
except ImportError:  # pragma: no cover - direct module run
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]

# coordinator_notifications pulls h6099_controls, which imports
# ServiceCall from homeassistant.core; the eff HA stub does not define
# it, so add the name before importing the notifications module.
_core_stub = sys.modules.get("homeassistant.core")
if _core_stub is not None and not hasattr(_core_stub, "ServiceCall"):
    _core_stub.ServiceCall = type("ServiceCall", (), {})  # type: ignore[attr-defined]

const = importlib.import_module("gcp064.const")
scenes = importlib.import_module("gcp064.scenes")
light_commands = importlib.import_module("gcp064.light_commands")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
music_protocol = importlib.import_module("gcp064.music_protocol")
music_semantics = importlib.import_module("gcp064.music_semantics")
music_commands = importlib.import_module("gcp064.music_commands")
light_family = importlib.import_module("gcp064.light_family_protocol")
protocol_core = importlib.import_module("gcp064.protocol_core")
h6181 = importlib.import_module("gcp064.h6181_protocol")
coordinator_status = importlib.import_module("gcp064.coordinator_status")
coordinator_expectations = importlib.import_module("gcp064.coordinator_expectations")

# Seed coordinator_base's TYPE_CHECKING-only annotation names, then exec
# it so the notifications mixin can be imported offline (see module
# docstring). Placeholders only satisfy the class annotations; no
# behaviour depends on them.
if "gcp064.coordinator_base" not in sys.modules:
    _base_path = (
        pathlib.Path(__file__).resolve().parents[1]
        / "custom_components"
        / "govee_connect"
        / "coordinator_base.py"
    )
    _spec = importlib.util.spec_from_file_location(
        "gcp064.coordinator_base", _base_path
    )
    assert _spec is not None and _spec.loader is not None
    _base_mod = importlib.util.module_from_spec(_spec)
    for _name in (
        "PreModeSnapshot",
        "LowBlueLightState",
        "GoveeEncryptionSession",
        "BulkStatusCollector",
    ):
        setattr(_base_mod, _name, type(_name, (), {}))
    sys.modules["gcp064.coordinator_base"] = _base_mod
    _spec.loader.exec_module(_base_mod)

notifications = importlib.import_module("gcp064.coordinator_notifications")

SupportQuality = const.SupportQuality
ParsedMode = coordinator_status.ParsedMode
StatusDomain = coordinator_status.StatusDomain


def _frame(hex_text: str) -> bytes:
    frame = bytes.fromhex(hex_text)
    assert len(frame) == 20, hex_text
    return frame


# -- Hand-derived fixtures (see module docstring) --------------------------
POWER_ON = "3301010000000000000000000000000000000033"
POWER_OFF = "3301000000000000000000000000000000000032"
BRIGHT_50 = "3304320000000000000000000000000000000005"
BRIGHT_100 = "3304640000000000000000000000000000000053"
RGB_RED = "33050dff000000000000000000000000000000c4"
CT_4000 = "33050dffffff0fa0ffd5a10000000000000000e0"
CT_2000 = "33050dffffff07d0ff8d0b00000000000000006a"
CT_9000 = "33050dffffff2328d9e1ff000000000000000008"
EFFECT_RED = "330502ff000001000000000000000000000000ca"
SCENE_42 = "3305042a00000000000000000000000000000018"
DIY_7 = "33050a070000000000000000000000000000003b"
MUSIC_DYN = "3305130050000000000000000000000000000075"
MUSIC_DYN_COLOUR = "33051300500001ff00000000000000000000008b"
MUSIC_BLOOM = "3305133050000000000000000000000000000045"
Q_POWER = "aa010000000000000000000000000000000000ab"
Q_BRIGHT = "aa040000000000000000000000000000000000ae"
Q_COLOUR = "aa050100000000000000000000000000000000ae"
Q_FW = "aa060000000000000000000000000000000000ac"
Q_HW = "aa070300000000000000000000000000000000ae"
ST_POWER = "aa010100000000000000000000000000000000aa"
ST_BRIGHT = "aa0480000000000000000000000000000000002e"  # register 128 = 50% on 6..254
ST_RGB = "aa050dff0000000000000000000000000000005d"
ST_CT = "aa050dffffff0fa0ffd5a1000000000000000079"
ST_LEG02 = "aa0502ff00000100000000000000000000000053"
ST_SCENE = "aa050404000000000000000000000000000000af"
ST_DIY = "aa050a07000000000000000000000000000000a2"
ST_MUS0E = "aa050e005001ff0000000000000000000000000f"
ST_MUS13 = "aa05133050500dff00000000000000000000007e"
ST_MUS03 = "aa05030150ff0000000000000000000000000002"
ST_FW = "aa06312e30372e30320000000000000000000098"
ST_HW = "aa0703312e30302e30310000000000000000009e"
ACK_OK = "3301000000000000000000000000000000000032"
ACK_A341 = "a3410000000000000000000000000000000000e2"
ACK_FAIL = "3301010000000000000000000000000000000033"  # == POWER_ON bytes
MUSIC_BAD_MODE = "3305130550000000000000000000000000000070"
CT_1500 = "33050dffffff05dc00000000000000000000001d"
Q_TIMER = "aa0a0000000000000000000000000000000000a0"
UNKNOWN_SELECTOR = "aa050900000000000000000000000000000000a6"

# (model, status grammar, music variant list, local scenes)
FAMILY = (
    (
        "H6138",
        "H6139",
        music_semantics.H6139_MUSIC_VARIANTS,
        {4: "Movie", 5: "Date", 7: "Romantic", 8: "Blink", 9: "Candle",
         16: "Colour cycle", 10: "Breathe"},
        752,
    ),
    (
        "H6139",
        "H6139",
        music_semantics.H6139_MUSIC_VARIANTS,
        {4: "Movie", 5: "Date", 7: "Romantic", 8: "Blink", 9: "Candle",
         16: "Colour cycle", 10: "Breathe"},
        705,
    ),
    (
        "H6159",
        "H6159",
        music_semantics.H6159_MUSIC_VARIANTS,
        {0: "Sunrise", 1: "Sunset", 4: "Movie", 5: "Date", 7: "Romantic",
         8: "Blink", 9: "Candle"},
        636,
    ),
    (
        "H6182",
        "H6182-modern",
        music_semantics.H6182_MUSIC_VARIANTS,
        {4: "Movie", 5: "Date", 9: "Candle", 7: "Romantic", 10: "Breathing",
         8: "Blink", 16: "Energetic"},
        654,
    ),
)


class ProfileTests(unittest.TestCase):
    def test_four_family_profiles(self) -> None:
        for model, status_grammar, _variants, local, issue in FAMILY:
            with self.subTest(model=model):
                profile = const.MODEL_PROFILES[model]
                self.assertEqual(profile.command_grammar, "H6181")
                self.assertEqual(profile.command_ack_grammar, "H6181")
                self.assertEqual(profile.status_grammar, status_grammar)
                self.assertEqual(profile.support_quality, SupportQuality.EXPERIMENTAL)
                self.assertEqual(profile.confirmation_issue, issue)
                self.assertEqual(
                    profile.command_operations,
                    frozenset({"power", "brightness", "static", "scene", "diy", "music"}),
                )
                self.assertEqual(
                    profile.read_domains,
                    frozenset(
                        {
                            const.ReadDomain.POWER,
                            const.ReadDomain.BRIGHTNESS,
                            const.ReadDomain.COLOUR_MODE,
                            const.ReadDomain.FIRMWARE,
                            const.ReadDomain.HARDWARE,
                        }
                    ),
                )
                self.assertEqual(
                    profile.setup_required_read_domains,
                    frozenset({const.ReadDomain.POWER}),
                )
                self.assertEqual(profile.colour_mode_query_selector, 1)
                self.assertTrue(profile.profile_pact_dependent)
                self.assertEqual(
                    profile.profile_identity_fields,
                    frozenset({"fw_version", "hw_version"}),
                )
                self.assertTrue(profile.supports_rgb)
                self.assertTrue(profile.supports_color_temperature)
                self.assertEqual(profile.min_color_temp_kelvin, 2000)
                self.assertEqual(profile.max_color_temp_kelvin, 9000)
                self.assertEqual(profile.color_temp_step_kelvin, 100)
                self.assertEqual(profile.kelvin_direct_rgb, (255, 255, 255))
                self.assertTrue(profile.static_readback_echoes_color)
                self.assertTrue(profile.static_readback_kelvin)
                self.assertTrue(profile.static_readback_zero_kelvin_is_rgb)
                self.assertEqual(profile.whole_device_mask, 1)
                self.assertTrue(profile.supports_scenes)
                self.assertEqual(profile.scene_catalogue_sku, model)
                self.assertEqual(profile.effect_readback, "diy_code_only")
                self.assertEqual(profile.connection_idle_timeout, 3.0)
                self.assertEqual(
                    profile.music_modes,
                    ("dynamic", "soft", "bloom", "radiant"),
                )
                self.assertTrue(profile.supports_music_color)
                self.assertEqual(len(scenes.SCENE_ENTRIES[model]), 83)
                self.assertEqual(dict(profile.local_scenes), local)

    def test_music_variants_transcribed_from_hippo(self) -> None:
        for model, _grammar, variants, _local, _issue in FAMILY:
            with self.subTest(model=model):
                self.assertEqual(
                    [variant.mode_code for variant in variants], [0, 1, 48, 49]
                )
                bloom = next(v for v in variants if v.mode_code == 48)
                radiant = next(v for v in variants if v.mode_code == 49)
                self.assertEqual(bloom.template, bytes.fromhex("3001ff00000a50"))
                self.assertEqual(radiant.template, bytes.fromhex("3101ff000005640a"))
                self.assertFalse(bloom.supports_fixed_colour)
                self.assertFalse(radiant.supports_fixed_colour)
                self.assertTrue(variants[0].supports_fixed_colour)
                self.assertTrue(variants[1].supports_fixed_colour)
                self.assertEqual(bloom.style_companions, (80, 20))
                self.assertEqual(radiant.style_companions, (0x0564, 0x1446))
                self.assertEqual(bloom.palette_bounds, (1, 8))
                self.assertEqual(bloom.layout, "h6181_music_body")
                # The A3 companion layout is NOT ported: the variants only
                # authorize the 0x13 selector, never an upload.
                self.assertNotIn(
                    "h6181_music_body", music_semantics.COMPANION_MUSIC_LAYOUTS
                )

    def test_no_upload_or_effect_wiring(self) -> None:
        for model, _grammar, _variants, _local, _issue in FAMILY:
            with self.subTest(model=model):
                profile = const.MODEL_PROFILES[model]
                self.assertIsNone(profile.effect_grammar)
                self.assertIsNone(profile.diy_upload_transport)
                # APK 7.6.21 qualifies 6..254 for H6138/H6139/H6159;
                # H6182 stays unqualified (Telink-vs-legacy conflict).
                self.assertEqual(
                    profile.brightness_wire_range,
                    None if model == "H6182" else (6, 254),
                )
                self.assertFalse(profile.supports_custom_effects)
                self.assertFalse(profile.music_upload_before_selector)
                self.assertFalse(profile.music_requires_upload_ack)
                self.assertFalse(profile.music_params_require_activation)

    def test_no_longer_generic(self) -> None:
        combined = const._LEGACY_GENERIC_RGB_MODELS
        for model, _grammar, _variants, _local, _issue in FAMILY:
            with self.subTest(model=model):
                self.assertNotIn(model, combined)
                self.assertNotIn(model, const._HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS)
        self.assertEqual(len(combined), 369)
        self.assertEqual(len(const._HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS), 315)

    def test_repo_h6181_sku_untouched(self) -> None:
        profile = const.MODEL_PROFILES["H6181"]
        self.assertEqual(profile.command_grammar, "H600A")
        self.assertEqual(profile.support_quality, SupportQuality.SUPPORTED)
        self.assertEqual(
            profile.command_operations, frozenset({"power", "brightness", "static"})
        )
        self.assertIsNotNone(profile.outbound_transform)

    def test_pure_python_no_generated_roots(self) -> None:
        self.assertNotIn("H6181", adapter._COMMAND_ROOTS)
        self.assertNotIn("H6181", adapter._STATUS_ROOTS)
        self.assertNotIn("H6181", adapter._STATUS_QUERY_ROOTS)
        self.assertEqual(
            protocol_core.H6181_STATUS_VARIANTS,
            {
                "H6181": "h6181_legacy",
                "H6181-modern": "h6181_modern",
                "H6139": "h6139",
                "H6159": "h6159",
                "H6182-legacy": "h6182_legacy",
                "H6182-modern": "h6182_modern",
            },
        )

    def test_grammar_port_four_now_experimental(self) -> None:
        # Batch-1 grammar port (2026-12-13) wired these four
        # experimental speculative; see test_grammar_port_batch1.py.
        for model in ("H1771", "H1AB2", "H705A", "H607C"):
            with self.subTest(model=model):
                profile = const.MODEL_PROFILES[model]
                self.assertEqual(profile.support_quality, SupportQuality.EXPERIMENTAL)
                self.assertEqual(profile.command_grammar, model)
                self.assertNotIn(model, const._LEGACY_GENERIC_RGB_MODELS)

    def test_family_verdicts_no_longer_list_the_four(self) -> None:
        remaining = light_family.KNOWN_RICHER_EVIDENCE_NOT_PORTED
        for model in ("H6138", "H6139", "H6159", "H6182"):
            self.assertNotIn(model, remaining)
        for model in ("H1771", "H1AB2", "H705A", "H607C"):
            self.assertNotIn(model, remaining)


class AdapterBuildTests(unittest.TestCase):
    def setUp(self) -> None:
        self.profile = const.MODEL_PROFILES["H6138"]

    def test_build_power_and_brightness(self) -> None:
        self.assertEqual(
            adapter.build_power(True, "H6138", profile=self.profile).hex(), POWER_ON
        )
        self.assertEqual(
            adapter.build_power(False, "H6138", profile=self.profile).hex(), POWER_OFF
        )
        # Brightness is the raw register: the HA percent passes straight
        # through (hippo sets no wire range), NOT scaled to 0..255.
        self.assertEqual(
            adapter.build_brightness(50, "H6138", profile=self.profile).hex(),
            BRIGHT_50,
        )
        self.assertEqual(
            adapter.build_brightness(100, "H6138", profile=self.profile).hex(),
            BRIGHT_100,
        )
        # N5: out-of-range percent is refused, not clamped into the
        # unqualified raw register.
        with self.assertRaises(ValueError):
            adapter.build_brightness(150, "H6138", profile=self.profile)
        # The repo H6181 SKU (H600A percent grammar) builds the same
        # brightness bytes for a different reason; the grammars differ.
        h6181_profile = const.MODEL_PROFILES["H6181"]
        self.assertEqual(
            adapter.build_brightness(50, "H6181", profile=h6181_profile).hex(),
            BRIGHT_50,
        )

    def test_build_static_rgb_and_kelvin(self) -> None:
        self.assertEqual(
            adapter.build_segment_colour(
                1, 255, 0, 0, "H6138", profile=self.profile
            ).hex(),
            RGB_RED,
        )
        self.assertEqual(
            adapter.build_colour_temperature(
                4000, (255, 255, 255), 1, "H6138", profile=self.profile
            ).hex(),
            CT_4000,
        )
        self.assertEqual(
            adapter.build_colour_temperature(
                2000, (255, 255, 255), 1, "H6138", profile=self.profile
            ).hex(),
            CT_2000,
        )
        self.assertEqual(
            adapter.build_colour_temperature(
                9000, (255, 255, 255), 1, "H6138", profile=self.profile
            ).hex(),
            CT_9000,
        )
        # Whole-device mask only: the family has no segment addressing.
        with self.assertRaises(ValueError):
            adapter.build_segment_colour(2, 255, 0, 0, "H6138", profile=self.profile)
        # Kelvin outside the profile range, or off the 100 K grid, is
        # refused (raw Kelvin, matching the H600A precedent — no clamp).
        with self.assertRaises(ValueError):
            adapter.build_colour_temperature(
                1500, (255, 255, 255), 1, "H6138", profile=self.profile
            )
        with self.assertRaises(ValueError):
            adapter.build_colour_temperature(
                4050, (255, 255, 255), 1, "H6138", profile=self.profile
            )

    def test_build_scene_diy_music(self) -> None:
        self.assertEqual(
            adapter.build_scene_activation("H6138", 42, profile=self.profile).hex(),
            SCENE_42,
        )
        with self.assertRaises(ValueError):
            adapter.build_scene_activation(
                "H6138", 42, 1, profile=self.profile
            )  # music_code
        with self.assertRaises(ValueError):
            adapter.build_scene_activation(
                "H6138", 42, scene_type=1, profile=self.profile
            )
        self.assertEqual(
            adapter.build_diy_activation(7, "H6138", profile=self.profile).hex(),
            DIY_7,
        )
        self.assertEqual(
            adapter.build_music_mode(
                0, 80, None, False, "H6138", profile=self.profile
            ).hex(),
            MUSIC_DYN,
        )
        self.assertEqual(
            adapter.build_music_mode(
                0, 80, (255, 0, 0), False, "H6138", profile=self.profile
            ).hex(),
            MUSIC_DYN_COLOUR,
        )
        self.assertEqual(
            adapter.build_music_mode(
                48, 80, None, False, "H6138", profile=self.profile
            ).hex(),
            MUSIC_BLOOM,
        )
        # Bloom/Radiant carry no fixed colour on the selector.
        with self.assertRaises(ValueError):
            adapter.build_music_mode(
                48, 80, (255, 0, 0), False, "H6138", profile=self.profile
            )
        # No style byte on the selector: calm is refused.
        with self.assertRaises(ValueError):
            adapter.build_music_mode(
                0, 80, None, True, "H6138", profile=self.profile
            )
        with self.assertRaises(ValueError):
            adapter.build_music_mode(
                5, 80, None, False, "H6138", profile=self.profile
            )

    def test_build_status_queries(self) -> None:
        self.assertEqual(
            adapter.build_power_query("H6138", profile=self.profile).hex(), Q_POWER
        )
        self.assertEqual(
            adapter.build_brightness_query("H6138", profile=self.profile).hex(),
            Q_BRIGHT,
        )
        self.assertEqual(
            adapter.build_colour_mode_query("H6138", profile=self.profile).hex(),
            Q_COLOUR,
        )
        self.assertEqual(
            adapter.build_colour_mode_query(
                "H6138", profile=self.profile, selector=1
            ).hex(),
            Q_COLOUR,
        )
        self.assertEqual(
            adapter.build_firmware_query("H6138", profile=self.profile).hex(), Q_FW
        )
        self.assertEqual(
            adapter.build_hardware_query("H6138", profile=self.profile).hex(), Q_HW
        )
        # The timer query builds at the grammar level (AA0A exists in
        # the .ksy), but the profile refuses it as an outbound packet —
        # see test_require_profile_packet.
        self.assertEqual(
            adapter._build_status_query("timer", "H6181").hex(), Q_TIMER
        )
        with self.assertRaises(ValueError):
            adapter._build_status_query("bogus", "H6181")
        with self.assertRaises(ValueError):
            adapter._build_status_query(
                "colour_mode", "H6181", display_setting="x"
            )


class AdapterParseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.profile = const.MODEL_PROFILES["H6138"]

    def _parse_status(self, hex_text: str, model: str = "H6138"):
        result = adapter.parse_status_result(
            _frame(hex_text), model, profile=const.MODEL_PROFILES[model]
        )
        self.assertIsNone(result.rejection, hex_text)
        self.assertEqual(result.parser, "h6181_protocol")
        return result.parsed

    def test_parse_status_replies(self) -> None:
        power = self._parse_status(ST_POWER)
        self.assertEqual(power.domain, "power")
        self.assertTrue(power.is_on)
        bright = self._parse_status(ST_BRIGHT)
        self.assertEqual(bright.domain, "brightness")
        self.assertEqual(bright.brightness_register, 128)
        rgb = self._parse_status(ST_RGB)
        self.assertEqual(rgb.domain, "colour_mode")
        self.assertEqual(rgb.colour_mode, 0x0D)
        self.assertEqual(rgb.rgb, (255, 0, 0))
        self.assertEqual(rgb.kelvin, 0)
        ct = self._parse_status(ST_CT)
        self.assertEqual(ct.colour_mode, 0x0D)
        self.assertEqual(ct.kelvin, 4000)
        self.assertEqual(ct.companion_rgb, (255, 213, 161))
        fw = self._parse_status(ST_FW)
        self.assertEqual(fw.domain, "firmware")
        self.assertEqual(fw.version, "1.07.02")
        hw = self._parse_status(ST_HW)
        self.assertEqual(hw.domain, "hardware")
        self.assertEqual(hw.version, "1.00.01")
        # Static colour parses under every family variant.
        for model in ("H6139", "H6159", "H6182"):
            parsed = self._parse_status(ST_CT, model)
            self.assertEqual(parsed.kelvin, 4000)

    def test_parse_status_rejections(self) -> None:
        bad = bytearray(_frame(ST_POWER))
        bad[-1] ^= 0x01
        result = adapter.parse_status_result(
            bytes(bad), "H6138", profile=self.profile
        )
        self.assertIsNone(result.parsed)
        self.assertEqual(
            result.rejection, protocol_core.ProtocolParseRejection.INVALID_CHECKSUM
        )
        short = adapter.parse_status_result(
            _frame(ST_POWER)[:19], "H6138", profile=self.profile
        )
        self.assertEqual(
            short.rejection, protocol_core.ProtocolParseRejection.INVALID_LENGTH
        )
        unknown = adapter.parse_status_result(
            _frame(UNKNOWN_SELECTOR), "H6138", profile=self.profile
        )
        self.assertEqual(
            unknown.rejection, protocol_core.ProtocolParseRejection.SCHEMA_REJECTED
        )

    def test_parse_commands(self) -> None:
        power = adapter.parse_command_result(
            _frame(POWER_ON), "H6138", profile=self.profile
        ).parsed
        self.assertEqual(power.opcode, "power")
        self.assertTrue(power.is_on)
        bright = adapter.parse_command_result(
            _frame(BRIGHT_50), "H6138", profile=self.profile
        ).parsed
        self.assertEqual(bright.opcode, "brightness")
        self.assertEqual(bright.brightness_register, 50)
        rgb = adapter.parse_command_result(
            _frame(RGB_RED), "H6138", profile=self.profile
        ).parsed
        self.assertEqual(rgb.mode, "static_colour")
        self.assertEqual(rgb.rgb, (255, 0, 0))
        self.assertEqual(rgb.kelvin, 0)
        ct = adapter.parse_command_result(
            _frame(CT_4000), "H6138", profile=self.profile
        ).parsed
        self.assertEqual(ct.mode, "static_colour")
        self.assertEqual(ct.kelvin, 4000)
        self.assertEqual(ct.companion_rgb, (255, 213, 161))
        # N5: the 0x02 colour-effect branch is gated (no revision
        # boundary vs 0x0D static); it no longer parses as authorised.
        effect = adapter.parse_command_result(
            _frame(EFFECT_RED), "H6138", profile=self.profile
        )
        self.assertIsNone(effect.parsed)
        self.assertEqual(
            effect.rejection, protocol_core.ProtocolParseRejection.SEMANTIC_REJECTED
        )
        scene = adapter.parse_command_result(
            _frame(SCENE_42), "H6138", profile=self.profile
        ).parsed
        self.assertEqual(scene.mode, "scene")
        self.assertEqual(scene.scene_id, 42)
        diy = adapter.parse_command_result(
            _frame(DIY_7), "H6138", profile=self.profile
        ).parsed
        self.assertEqual(diy.mode, "diy")
        self.assertEqual(diy.diy_code, 7)
        music = adapter.parse_command_result(
            _frame(MUSIC_BLOOM), "H6138", profile=self.profile
        ).parsed
        self.assertEqual(music.mode, "music")
        self.assertEqual(music.music_mode, 48)
        self.assertEqual(music.music_sensitivity, 80)
        bad_mode = adapter.parse_command_result(
            _frame(MUSIC_BAD_MODE), "H6138", profile=self.profile
        )
        self.assertIsNone(bad_mode.parsed)
        self.assertEqual(
            bad_mode.rejection, protocol_core.ProtocolParseRejection.SCHEMA_REJECTED
        )

    def test_parse_acks(self) -> None:
        ok = adapter.parse_command_ack_result(
            _frame(ACK_OK), "H6138", profile=self.profile
        ).parsed
        self.assertTrue(ok.is_success)
        self.assertFalse(ok.is_upload)
        self.assertEqual(int(ok.opcode), 1)
        upload = adapter.parse_command_ack_result(
            _frame(ACK_A341), "H6138", profile=self.profile
        ).parsed
        self.assertTrue(upload.is_success)
        self.assertTrue(upload.is_upload)
        self.assertEqual(int(upload.opcode), 0x41)
        # A failed ack shares its bytes with the power-on command frame;
        # the parser, not the bytes, decides what it is.
        failed = adapter.parse_command_ack_result(
            _frame(ACK_FAIL), "H6138", profile=self.profile
        ).parsed
        self.assertFalse(failed.is_success)
        as_command = adapter.parse_command_result(
            _frame(ACK_FAIL), "H6138", profile=self.profile
        ).parsed
        self.assertEqual(as_command.opcode, "power")
        self.assertTrue(as_command.is_on)

    def test_require_profile_packet(self) -> None:
        for hex_text in (
            POWER_ON,
            BRIGHT_50,
            RGB_RED,
            CT_4000,
            DIY_7,
            MUSIC_DYN,
            MUSIC_BLOOM,
            Q_POWER,
            Q_COLOUR,
            Q_FW,
            Q_HW,
        ):
            adapter.require_profile_packet(_frame(hex_text), self.profile)
        # SCENE_42: only selector-catalogue codes are authorised.
        for hex_text in (MUSIC_BAD_MODE, CT_1500, ACK_A341, Q_TIMER, SCENE_42, EFFECT_RED):
            with self.assertRaises(ValueError, msg=hex_text):
                adapter.require_profile_packet(_frame(hex_text), self.profile)
        bad = bytearray(_frame(POWER_ON))
        bad[-1] ^= 0x01
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(bytes(bad), self.profile)

    def test_a3_effect_upload_refused(self) -> None:
        with self.assertRaises(Exception):
            adapter.parse_a3_effect_envelope(b"", "H6138", profile=self.profile)
        with self.assertRaises(Exception):
            adapter.upload_ack_subtype([], 0, "H6138", profile=self.profile)


class StaticWriteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.profile = const.MODEL_PROFILES["H6138"]

    def test_parse_static_write(self) -> None:
        rgb = light_commands.parse_static_write(
            _frame(RGB_RED), "H6138", profile=self.profile
        )
        self.assertIsNotNone(rgb)
        assert rgb is not None
        self.assertEqual(rgb.rgb, (255, 0, 0))
        self.assertIsNone(rgb.kelvin)
        ct = light_commands.parse_static_write(
            _frame(CT_4000), "H6138", profile=self.profile
        )
        self.assertIsNotNone(ct)
        assert ct is not None
        self.assertEqual(ct.kelvin, 4000)
        self.assertEqual(ct.kelvin_companion_rgb, (255, 213, 161))
        effect = light_commands.parse_static_write(
            _frame(EFFECT_RED), "H6138", profile=self.profile
        )
        self.assertIsNotNone(effect)
        assert effect is not None
        # Colour-effect carries a temperature flag, not Kelvin.
        self.assertEqual(effect.rgb, (255, 0, 0))
        self.assertIsNone(effect.kelvin)
        bad = bytearray(_frame(RGB_RED))
        bad[-1] ^= 0x01
        self.assertIsNone(
            light_commands.parse_static_write(bytes(bad), "H6138", profile=self.profile)
        )
        self.assertIsNone(
            light_commands.parse_static_write(
                _frame(POWER_ON), "H6138", profile=self.profile
            )
        )


class ExpectationsTests(unittest.TestCase):
    def test_expectations_from_packet(self) -> None:
        profile = const.MODEL_PROFILES["H6138"]
        cases = (
            (POWER_ON, {"is_on": True}),
            (BRIGHT_50, {"brightness_pct": 50}),
            (
                RGB_RED,
                {"color_mode": (ParsedMode.COLOUR, None), "rgb_color": (255, 0, 0)},
            ),
            (
                CT_4000,
                {"color_mode": (ParsedMode.COLOUR, None), "color_temp_kelvin": 4000},
            ),
            (
                SCENE_42,
                {
                    "color_mode": (ParsedMode.SCENE, None),
                    "scene_code": 42,
                    "effect": None,
                    "unknown_scene_code": 42,
                },
            ),
            (
                DIY_7,
                {"color_mode": (ParsedMode.DIY, 7), "effect": None},
            ),
            (
                MUSIC_DYN,
                {
                    "color_mode": (ParsedMode.MUSIC, None),
                    "music_mode": "dynamic",
                    "music_sensitivity": 80,
                    "music_color": None,
                },
            ),
            (
                MUSIC_BLOOM,
                {
                    "color_mode": (ParsedMode.MUSIC, None),
                    "music_mode": "bloom",
                    "music_sensitivity": 80,
                    "music_color": None,
                },
            ),
        )
        for hex_text, expected in cases:
            with self.subTest(frame=hex_text[:8]):
                self.assertEqual(
                    coordinator_expectations.expectations_from_packet(
                        _frame(hex_text), "H6138", profile=profile
                    ),
                    expected,
                )
        # Scene 4 is in the catalogue: the effect key resolves.
        scene4 = coordinator_expectations.expectations_from_packet(
            _frame("3305040400000000000000000000000000000036"),
            "H6138",
            profile=profile,
        )
        self.assertEqual(scene4["effect"], "movie")
        self.assertIsNone(scene4["unknown_scene_code"])


class ColorModeTests(unittest.TestCase):
    def _parsed(self, hex_text: str, model: str = "H6138"):
        return adapter.parse_status_result(
            _frame(hex_text), model, profile=const.MODEL_PROFILES[model]
        ).parsed

    def test_parse_color_mode(self) -> None:
        profile = const.MODEL_PROFILES["H6138"]
        rgb = coordinator_status.parse_color_mode(
            self._parsed(ST_RGB), "H6138", profile=profile
        )
        self.assertEqual(rgb.mode, ParsedMode.COLOUR)
        self.assertEqual(rgb.rgb_color, (255, 0, 0))
        self.assertIsNone(rgb.color_temp_kelvin)
        ct = coordinator_status.parse_color_mode(
            self._parsed(ST_CT), "H6138", profile=profile
        )
        self.assertEqual(ct.mode, ParsedMode.COLOUR)
        self.assertEqual(ct.color_temp_kelvin, 4000)
        # Kelvin suppresses the RGB companion on readback.
        self.assertIsNone(ct.rgb_color)
        leg = coordinator_status.parse_color_mode(
            self._parsed(ST_LEG02), "H6138", profile=profile
        )
        self.assertEqual(leg.mode, ParsedMode.COLOUR)
        self.assertEqual(leg.rgb_color, (255, 0, 0))
        self.assertIsNone(leg.color_temp_kelvin)
        scene = coordinator_status.parse_color_mode(
            self._parsed(ST_SCENE), "H6138", profile=profile
        )
        self.assertEqual(scene.mode, ParsedMode.SCENE)
        self.assertEqual(scene.effect, "movie")
        self.assertEqual(scene.scene_code, 4)
        diy = coordinator_status.parse_color_mode(
            self._parsed(ST_DIY), "H6138", profile=profile
        )
        self.assertEqual(diy.mode, ParsedMode.DIY)
        self.assertEqual(diy.diy_code, 7)
        mus = coordinator_status.parse_color_mode(
            self._parsed(ST_MUS0E), "H6138", profile=profile
        )
        self.assertEqual(mus.mode, ParsedMode.MUSIC)
        self.assertEqual(mus.music_mode, "dynamic")
        self.assertEqual(mus.music_sensitivity, 80)
        self.assertEqual(mus.music_color, (255, 0, 0))
        # Modern music (0x13): bloom reads back, but the stored palette
        # colour and observed style byte are NOT interpreted.
        modern = coordinator_status.parse_color_mode(
            self._parsed(ST_MUS13, "H6182"), "H6182",
            profile=const.MODEL_PROFILES["H6182"],
        )
        self.assertEqual(modern.mode, ParsedMode.MUSIC)
        self.assertEqual(modern.music_mode, "bloom")
        self.assertEqual(modern.music_sensitivity, 80)
        self.assertIsNone(modern.music_color)
        # Legacy music (0x03) carries no mode byte: music is active but
        # the mode is unknown, so music_mode stays None and the
        # coordinator records music off (known readback limitation).
        legacy = coordinator_status.parse_color_mode(
            self._parsed(ST_MUS03), "H6138", profile=profile
        )
        self.assertEqual(legacy.mode, ParsedMode.MUSIC)
        self.assertIsNone(legacy.music_mode)
        self.assertEqual(legacy.music_sensitivity, 80)
        self.assertEqual(legacy.music_color, (255, 0, 0))
        # Non-colour domains report no colour mode.
        power = coordinator_status.parse_color_mode(
            self._parsed(ST_POWER), "H6138", profile=profile
        )
        self.assertEqual(power.mode, ParsedMode.UNKNOWN)

    def test_decode_and_authorization(self) -> None:
        profile = const.MODEL_PROFILES["H6138"]
        cases = (
            (ST_POWER, StatusDomain.POWER),
            (ST_BRIGHT, StatusDomain.BRIGHTNESS),
            (ST_CT, StatusDomain.COLOUR_MODE),
            (ST_FW, StatusDomain.FIRMWARE),
            (ST_HW, StatusDomain.HARDWARE),
        )
        for hex_text, domain in cases:
            with self.subTest(domain=domain):
                decoded = coordinator_status.decode_status_frame_result(
                    _frame(hex_text), "H6138", profile=profile
                )
                self.assertIsNone(decoded.rejection)
                self.assertEqual(decoded.parsed.domain, domain)
                self.assertTrue(
                    coordinator_status.status_is_authorized(decoded.parsed, profile)
                )
        timer = coordinator_status.decode_status_frame_result(
            _frame(Q_TIMER), "H6138", profile=profile
        )
        self.assertIsNotNone(timer.parsed)
        assert timer.parsed is not None
        self.assertEqual(timer.parsed.domain, StatusDomain.OTHER)
        self.assertFalse(
            coordinator_status.status_is_authorized(timer.parsed, profile)
        )


class MusicFlowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.profile = const.MODEL_PROFILES["H6138"]

    def test_selector_only_flow(self) -> None:
        self.assertEqual(
            music_protocol.music_slug_for("H6138", 48), "bloom"
        )
        self.assertEqual(
            music_protocol.music_slug_for("H6138", 0), "dynamic"
        )
        self.assertFalse(
            music_protocol.music_mode_has_parameter_write("H6138", 48)
        )
        self.assertFalse(
            music_protocol.music_mode_has_parameter_write("H6138", 0)
        )
        # The companion-upload codec refuses the H6181 layout outright:
        # there is no parameter write for this family.
        with self.assertRaises(ValueError):
            music_commands.build_music_params(48, {}, None, profile=self.profile)
        # prepare_music_request therefore returns power + selector only,
        # with no companion packets.
        packets = music_commands.prepare_music_request(
            "H6138", "bloom", 80, None, False, {}, profile=self.profile
        )
        self.assertEqual([packet.hex() for packet in packets], [POWER_ON, MUSIC_BLOOM])
        packets = music_commands.prepare_music_request(
            "H6138", "dynamic", 80, (255, 0, 0), False, {}, profile=self.profile
        )
        self.assertEqual(
            [packet.hex() for packet in packets], [POWER_ON, MUSIC_DYN_COLOUR]
        )
        with self.assertRaises(ValueError):
            music_commands.prepare_music_request(
                "H6138", "bloom", 80, None, True, {}, profile=self.profile
            )


class NotificationDriveTests(unittest.TestCase):
    """Drive the real _notify_callback on a fake coordinator.

    The mixin methods are bound unbound to a minimal fake (the concrete
    coordinator needs a live HA config entry), so this proves the
    H6181 branches in _handle_status_notification apply state — power,
    brightness, colour mode, firmware and hardware — instead of raising
    AttributeError on the pure-Python H6181Status shape.
    """

    def _fake(self, model: str = "H6138"):
        profile = const.MODEL_PROFILES[model]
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
        fake._field_revisions = {}
        fake.packets = []
        fake.is_on = None
        fake.brightness_pct = None
        fake.color_mode = ParsedMode.UNKNOWN
        fake._static_rgb_known = False
        fake.rgb_color_source = "initial"
        fake.color_temp_kelvin_source = "initial"
        fake.rgb_color = None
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

        def _record_packet(direction, frame, **kw):
            entry = {"direction": direction, "frame": frame, **kw}
            fake.packets.append(entry)
            return entry

        def _mark_received(domain, *fields):
            fake._field_revisions.setdefault(domain, set()).update(fields)

        fake._record_packet = _record_packet
        fake._mark_received = _mark_received
        fake.async_set_updated_data = lambda data: setattr(fake, "data", data)
        fake._observe_identity_field = lambda field, value: (
            setattr(fake, field, value),
            True,
        )[1]
        fake.identity_fields_confirmed = lambda fields=None: True
        fake._handle_dreamview_notification = lambda frame: False
        mixin = notifications._NotificationMixin
        for name in (
            "_notify_callback",
            "_apply_color_mode_payload",
            "_accept_expected",
            "_accept_expected_values",
            "_handle_bulk_notification",
        ):
            setattr(fake, name, types.MethodType(getattr(mixin, name), fake))
        return fake

    def test_power_brightness_firmware_hardware(self) -> None:
        fake = self._fake()
        fake._notify_callback(None, bytearray(_frame(ST_POWER)))
        self.assertTrue(fake.is_on)
        self.assertIn("is_on", fake._field_revisions[StatusDomain.POWER])
        fake._notify_callback(None, bytearray(_frame(ST_BRIGHT)))
        self.assertEqual(fake.brightness_pct, 50)
        self.assertIn("brightness_pct", fake._field_revisions[StatusDomain.BRIGHTNESS])
        fake._notify_callback(None, bytearray(_frame(ST_FW)))
        self.assertEqual(fake.fw_version, "1.07.02")
        fake._notify_callback(None, bytearray(_frame(ST_HW)))
        self.assertEqual(fake.hw_version, "1.00.01")
        self.assertEqual(fake.packets[-1]["outcome"], "parsed")

    def test_colour_mode_static_rgb_and_kelvin(self) -> None:
        fake = self._fake()
        fake._notify_callback(None, bytearray(_frame(ST_RGB)))
        self.assertEqual(fake.color_mode, ParsedMode.COLOUR)
        self.assertEqual(fake.rgb_color, (255, 0, 0))
        self.assertIsNone(fake.color_temp_kelvin)
        fake._notify_callback(None, bytearray(_frame(ST_CT)))
        self.assertEqual(fake.color_mode, ParsedMode.COLOUR)
        self.assertEqual(fake.color_temp_kelvin, 4000)
        # A Kelvin-only readback does not clear the stored RGB: the
        # coordinator keeps it as last-known knowledge (shared
        # retained-state behaviour; parse_color_mode itself reports
        # rgb None for the Kelvin frame — see ColorModeTests).
        self.assertEqual(fake.rgb_color, (255, 0, 0))

    def test_colour_mode_scene_and_diy(self) -> None:
        fake = self._fake()
        fake._notify_callback(None, bytearray(_frame(ST_SCENE)))
        self.assertEqual(fake.color_mode, ParsedMode.SCENE)
        self.assertEqual(fake.effect, "movie")
        self.assertEqual(fake._scene_code, 4)
        fake._notify_callback(None, bytearray(_frame(ST_DIY)))
        self.assertEqual(fake.color_mode, ParsedMode.DIY)
        self.assertEqual(fake.diy_code, 7)

    def test_colour_mode_music(self) -> None:
        fake = self._fake()
        fake._notify_callback(None, bytearray(_frame(ST_MUS0E)))
        self.assertEqual(fake.color_mode, ParsedMode.MUSIC)
        self.assertEqual(fake.music_mode, "dynamic")
        self.assertEqual(fake.music_sensitivity, 80)
        self.assertEqual(fake.music_color, (255, 0, 0))
        fake2 = self._fake("H6182")
        fake2._notify_callback(None, bytearray(_frame(ST_MUS13)))
        self.assertEqual(fake2.color_mode, ParsedMode.MUSIC)
        self.assertEqual(fake2.music_mode, "bloom")
        self.assertEqual(fake2.music_sensitivity, 80)
        # Legacy music (0x03) has no mode byte: the coordinator records
        # music off and applies no parameters — the unknown-mode branch
        # skips the parameter loop, so sensitivity and fixed colour stay
        # unset (known readback limitation).
        fake3 = self._fake()
        fake3._notify_callback(None, bytearray(_frame(ST_MUS03)))
        self.assertEqual(fake3.color_mode, ParsedMode.MUSIC)
        self.assertEqual(fake3.music_mode, "off")
        self.assertIsNone(fake3.music_sensitivity)
        self.assertIsNone(fake3.music_color)

    def test_command_echo_and_rejections_do_not_apply_state(self) -> None:
        fake = self._fake()
        # The H6181 ack parser is envelope-permissive (any valid-XOR
        # 0x33 frame), so the notification handler consumes 0x33 frames
        # as acks before the command-echo branch: they are recorded as
        # command_ack_parsed and apply no state either way.
        fake._notify_callback(None, bytearray(_frame(POWER_ON)))
        self.assertIsNone(fake.is_on)
        self.assertEqual(fake.packets[-1]["reason"], "command_ack_parsed")
        fake._notify_callback(None, bytearray(_frame(RGB_RED)))
        self.assertIsNone(fake.rgb_color)
        self.assertEqual(fake.packets[-1]["reason"], "command_ack_parsed")
        bad = bytearray(_frame(ST_POWER))
        bad[-1] ^= 0x01
        fake._notify_callback(None, bytes(bad))
        self.assertIsNone(fake.is_on)
        self.assertEqual(fake.packets[-1]["outcome"], "rejected")
        # A brightness register above the declared 6..254 range is
        # rejected, not misread.
        over = bytearray(_frame(ST_BRIGHT))
        over[2] = 255
        over[-1] = 0
        checksum = 0
        for byte in over[:-1]:
            checksum ^= byte
        over[-1] = checksum
        fake._notify_callback(None, bytes(over))
        self.assertIsNone(fake.brightness_pct)
        self.assertEqual(fake.packets[-1]["outcome"], "rejected")
        # Timer is not a readable domain for this profile.
        fake._notify_callback(None, bytearray(_frame(Q_TIMER)))
        self.assertEqual(fake.packets[-1]["outcome"], "rejected")
        self.assertEqual(fake.packets[-1]["reason"], "unsupported_domain")


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
