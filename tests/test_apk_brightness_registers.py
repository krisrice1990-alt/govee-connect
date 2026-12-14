"""APK 7.6.21 brightness-register fixes beyond H613E.

Evidence (decompiled 7.6.21-1119): NumUtil.calculateProgress(max,
min, percent) = (int)(min + (percent-1) * ((max-min+3)/100.0f)),
percent domain 1..100.  Ranges are per-SKU/family, never universal:
BrightnessConfig per-SKU versions (v0=20..254, v1=percent,
v2=6..254, v3=40..254) and legacy family getBrightnessRange /
fixed calculateProgress callers.  Only unconditional, uncontradicted
assignments are encoded; conditional/conflicting SKUs (H6182
Telink-vs-legacy, H6181 revision split, H615A-D stringlight-vs-config,
Telink-conditional rows) stay unchanged and are listed unresolved in
docs/APK-VERIFICATION-2026-12-13.md.  No hardware claim.
"""

from __future__ import annotations

import importlib
import unittest

try:
    from tests import test_effect_clear_production_path as _eff  # noqa: F401
except ImportError:  # pragma: no cover - direct module run
    import test_effect_clear_production_path as _eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
light_commands = importlib.import_module("gcp064.light_commands")
protocol_core = importlib.import_module("gcp064.protocol_core")


def wire_brightness(model: str, percent: int) -> bytes:
    profile = const.MODEL_PROFILES[model]
    packet = adapter.build_brightness(percent, model, profile=profile)
    # Semantic packet carries percent; transform encodes exactly once.
    assert packet[2] == percent, (model, percent, packet.hex())
    return profile.outbound_transform(packet) if profile.outbound_transform else packet


def samples(model: str) -> list[int]:
    return [wire_brightness(model, percent)[2] for percent in (1, 50, 100)]


class ExplicitRegisterTests(unittest.TestCase):
    def test_h613839_and_h6159_family_6_254(self) -> None:
        # h613839 Sku.getBrightnessRange {6,254} (H6138/H6139 and
        # SkuH613A/B/D extends SkuH6138); h6159 split + config v2.
        for model in ("H6138", "H6139", "H613A", "H613B", "H613D", "H6159"):
            with self.subTest(model=model):
                self.assertEqual(samples(model), [6, 128, 254])
                self.assertEqual(
                    const.MODEL_PROFILES[model].brightness_wire_range, (6, 254)
                )

    def test_fifty_percent_packet_exact(self) -> None:
        self.assertEqual(
            wire_brightness("H6138", 50).hex(),
            "33048000000000000000000000000000000000b7",
        )

    def test_readback_register_accepted_and_decoded(self) -> None:
        frame = bytearray(20)
        frame[0], frame[1], frame[2] = 0xAA, 0x04, 128
        checksum = 0
        for byte in frame[:19]:
            checksum ^= byte
        frame[19] = checksum
        result = adapter.parse_status_result(
            bytes(frame), "H6138", profile=const.MODEL_PROFILES["H6138"]
        )
        self.assertIsNone(result.rejection)
        self.assertEqual(result.parsed.brightness_register, 128)
        self.assertEqual(protocol_core.decode_wire_brightness(128, (6, 254)), 50)
        # H6182 range unqualified: same register stays refused.
        refused = adapter.parse_status_result(
            bytes(frame), "H6182", profile=const.MODEL_PROFILES["H6182"]
        )
        self.assertIsNone(refused.parsed)

    def test_unresolved_models_unchanged(self) -> None:
        for model in ("H6182", "H6181"):
            with self.subTest(model=model):
                self.assertIsNone(const.MODEL_PROFILES[model].brightness_wire_range)
        self.assertEqual(samples("H6182"), [1, 50, 100])
        self.assertEqual(samples("H6181"), [1, 50, 100])
        # H615B static profile is now the partial-branch
        # 20..254 fallback (sentinel pact branches to 6..254 in
        # device_profile; see test_open_list_20261214.py). It
        # stays unresolved: the claimed pact-(2,1) percent leg
        # is unverified and not implemented.
        self.assertEqual(
            const.MODEL_PROFILES["H615B"].brightness_wire_range, (20, 254)
        )
        self.assertEqual(samples("H615B"), [20, 136, 254])


class CatalogueRegisterTests(unittest.TestCase):
    def test_catalogue_ranges(self) -> None:
        expected = {
            (6, 254): [6, 128, 254],
            (20, 254): [20, 136, 254],
            (40, 254): [40, 146, 254],
        }
        seen = 0
        for model in sorted(const._LEGACY_GENERIC_RGB_MODELS):
            profile = const.MODEL_PROFILES[model]
            if profile.brightness_wire_range is None:
                continue
            seen += 1
            with self.subTest(model=model):
                self.assertEqual(
                    samples(model), expected[profile.brightness_wire_range]
                )
                self.assertEqual(
                    profile.support_quality, const.SupportQuality.CATALOGUE_DERIVED
                )
        # 9 (6..254) + 27 (20..254) + 2 (40..254) unconditional
        # rows, plus H615A/C/D partial-branch 20..254 fallbacks.
        self.assertEqual(seen, 41)

    def test_catalogue_percent_passthrough(self) -> None:
        for model in ("H6086", "H6089", "H7022", "H7024"):
            with self.subTest(model=model):
                self.assertEqual(samples(model), [1, 50, 100])
                self.assertIsNone(
                    const.MODEL_PROFILES[model].brightness_wire_range
                )

    def test_catalogue_static_envelope_preserved(self) -> None:
        # Brightness-unit fix must not change the catalogue 02/RGB
        # static rewrite.
        for model in ("H613C", "H6104", "H7001", "H6086"):
            with self.subTest(model=model):
                profile = const.MODEL_PROFILES[model]
                packet = light_commands.build_color_rgb(
                    255, 0, 0, model, profile=profile
                )
                self.assertEqual(
                    profile.outbound_transform(packet).hex(),
                    "330502ff000000000000000000000000000000cb",
                )

    def test_zero_percent_not_a_register(self) -> None:
        self.assertEqual(wire_brightness("H613C", 0)[2], 0)
        self.assertEqual(wire_brightness("H6138", 0)[2], 0)


if __name__ == "__main__":
    unittest.main()
