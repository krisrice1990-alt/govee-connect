"""H613E APK-verified brightness/Kelvin fixes + companion-zero regression.

APK trace: Govee Home 7.6.21 build 1119, SkuH613E extends SkuH6138,
Sku.getBrightnessRange() = {6, 254}, Comm converts percent with
NumUtil.calculateProgress (raw = (int)(6 + (p-1) * (251/100.0f))).
Packets below are the independently calculated fixtures from the
2026-12-13 required-fixes document, exercised through the production
builders plus the profile outbound transform (the coordinator's write
path), not an isolated serializer.  No hardware claim.
"""

from __future__ import annotations

import importlib
import struct
import unittest

try:
    from tests import test_effect_clear_production_path as _eff  # noqa: F401
except ImportError:  # pragma: no cover - direct module run
    import test_effect_clear_production_path as _eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
light_commands = importlib.import_module("gcp064.light_commands")
h613e = importlib.import_module("gcp064.h613e_protocol")


def wire(packet: bytes, model: str) -> bytes:
    profile = const.get_profile(model)
    return profile.outbound_transform(packet) if profile.outbound_transform else packet


class H613EBrightnessTests(unittest.TestCase):
    FIXTURES = {
        1: "3304060000000000000000000000000000000031",
        10: "33041c000000000000000000000000000000002b",
        25: "3304420000000000000000000000000000000075",
        50: "33048000000000000000000000000000000000b7",
        75: "3304bf0000000000000000000000000000000088",
        100: "3304fe00000000000000000000000000000000c9",
    }

    def test_production_pipeline_packets(self) -> None:
        for percent, expected in self.FIXTURES.items():
            with self.subTest(percent=percent):
                packet = adapter.build_brightness(percent, "H613E")
                # Semantic packet still carries percent; only the wire
                # transform encodes the register, exactly once.
                self.assertEqual(packet[2], percent)
                self.assertEqual(wire(packet, "H613E").hex(), expected)

    def test_register_formula_matches_java_float32(self) -> None:
        def f32(value: float) -> float:
            return struct.unpack("f", struct.pack("f", value))[0]

        divisor = f32(251 / 100.0)
        for percent in range(1, 101):
            java = int(f32(f32(6) + f32(f32(percent - 1) * divisor)))
            self.assertEqual(h613e.h613e_brightness_register(percent), java, percent)
            self.assertEqual(
                h613e.h613e_brightness_percent(java), percent, percent
            )

    def test_profile_declares_register_range(self) -> None:
        profile = const.get_profile("H613E")
        self.assertEqual(profile.brightness_wire_range, (6, 254))
        self.assertTrue(profile.legacy_0d_arbitrary_kelvin)
        self.assertEqual(profile.color_temp_step_kelvin, 1)

    def test_zero_and_other_frames_pass_through(self) -> None:
        transform = const.get_profile("H613E").outbound_transform
        off = bytes.fromhex("3304000000000000000000000000000000000037")
        self.assertEqual(transform(off), off)
        power = adapter.build_power(True, "H613E")
        self.assertEqual(transform(power), power)

    def test_h600a_brightness_unchanged(self) -> None:
        self.assertEqual(
            adapter.build_brightness(50, "H600A").hex(),
            "3304320000000000000000000000000000000005",
        )
        self.assertIsNone(const.get_profile("H600A").brightness_wire_range)


class H613EKelvinTests(unittest.TestCase):
    def test_non_grid_kelvin_accepted_with_native_bytes(self) -> None:
        for kelvin in (2000, 2001, 4999, 5000, 5001, 8999, 9000):
            with self.subTest(kelvin=kelvin):
                packet = light_commands.build_color_temp(kelvin, "H613E")
                final = wire(packet, "H613E")
                self.assertEqual(final[:3], b"\x33\x05\x0d")
                self.assertEqual(int.from_bytes(final[6:8], "big"), kelvin)
                self.assertEqual(final[8:11], bytes(h613e.kelvin_companion_rgb(kelvin)))
                # Builder and transform agree; no double conversion.
                self.assertEqual(packet, final)

    def test_out_of_range_kelvin_clamps(self) -> None:
        low = wire(light_commands.build_color_temp(1500, "H613E"), "H613E")
        high = wire(light_commands.build_color_temp(9500, "H613E"), "H613E")
        self.assertEqual(int.from_bytes(low[6:8], "big"), 2000)
        self.assertEqual(int.from_bytes(high[6:8], "big"), 9000)

    def test_grid_white_and_rgb_parity_preserved(self) -> None:
        # Pre-fix production bytes for grid white / RGB (baseline
        # bbb4ef89); the fix must not change them.
        self.assertEqual(
            wire(light_commands.build_color_temp(5000, "H613E"), "H613E").hex(),
            "33050dffffff1388ffe4ce00000000000000008a",
        )
        self.assertEqual(
            wire(light_commands.build_color_rgb(255, 0, 0, "H613E"), "H613E").hex(),
            "33050dff000000000000000000000000000000c4",
        )

    def test_companion_helper_matches_wire_off_grid(self) -> None:
        profile = const.get_profile("H613E")
        self.assertEqual(
            light_commands.kelvin_companion_rgb(5001, profile),
            h613e.kelvin_companion_rgb(5001),
        )


class CompanionZeroRegressionTests(unittest.TestCase):
    """Off-grid Kelvin must not silently get a (0, 0, 0) companion."""

    def test_table_companion_models_off_grid(self) -> None:
        for model in ("H6046", "H6097", "H7020", "H7025"):
            with self.subTest(model=model):
                packet = wire(light_commands.build_color_temp(2701, model), model)
                self.assertNotIn(b"\x0a\x8d\x00\x00\x00", packet)
                companion = light_commands.kelvin_companion_rgb(
                    2701, const.get_profile(model)
                )
                self.assertNotEqual(companion, (0, 0, 0))
                self.assertIn(bytes(companion), packet)

    def test_on_grid_companion_still_table(self) -> None:
        for model in ("H6046", "H7020"):
            with self.subTest(model=model):
                self.assertEqual(
                    light_commands.kelvin_companion_rgb(2700, const.get_profile(model)),
                    adapter.table_kelvin_rgb(2700),
                )


if __name__ == "__main__":
    unittest.main()
