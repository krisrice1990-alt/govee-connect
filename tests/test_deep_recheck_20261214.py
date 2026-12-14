"""Deep APK re-check 2026-12-14 fixes (local, unreleased).

Evidence: Govee Home 7.6.21-1119 decompile + smali
BrightnessConfig$Config (lambda mapping scripted), categories.json
goodsType table (626 SKU pairs), KelvinConfig/Bytes.A chain.
No hardware claim.
"""

from __future__ import annotations

import importlib
import unittest

try:
    from tests import test_effect_clear_production_path as _eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as _eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
light_commands = importlib.import_module("gcp064.light_commands")


def wire_brightness(profile, model: str, percent: int) -> int:
    packet = adapter.build_brightness(percent, model, profile=profile)
    final = profile.outbound_transform(packet) if profile.outbound_transform else packet
    return final[2]


class H601CKelvinTests(unittest.TestCase):
    def test_off_grid_kelvin_zero_companion(self) -> None:
        # APK Bytes.A: kelvin big-endian integer, companion RGB only
        # on a 100 K table hit, else (0,0,0).
        for kelvin in (2701, 4999, 5001, 6499):
            with self.subTest(kelvin=kelvin):
                packet = light_commands.build_color_temp(kelvin, "H601C")
                self.assertEqual(int.from_bytes(packet[6:8], "big"), kelvin)
                self.assertEqual(packet[8:11], b"\x00\x00\x00")

    def test_on_grid_companion_unchanged(self) -> None:
        packet = light_commands.build_color_temp(5000, "H601C")
        self.assertNotEqual(packet[8:11], b"\x00\x00\x00")

    def test_h6093_advertises_grid_step(self) -> None:
        self.assertEqual(const.get_profile("H6093").color_temp_step_kelvin, 100)
        # Builder silently rounds off-grid to the table grid; the
        # 100 K advertised step is what stops HA requesting it.
        self.assertEqual(
            light_commands.build_color_temp(5001, "H6093"),
            light_commands.build_color_temp(5000, "H6093"),
        )


class TelinkRuntimeBranchTests(unittest.TestCase):
    def test_h6182_telink_register_else_percent(self) -> None:
        # APK C2 final: return isTelinkOta xor 1; v0=[20,254],
        # v1=[1,100]. Telink -> register, non-Telink -> percent.
        telink = const.device_profile("H6182", None, None, hardware="1.02.03")
        self.assertEqual(telink.brightness_wire_range, (20, 254))
        self.assertEqual(
            [wire_brightness(telink, "H6182", p) for p in (1, 50, 100)],
            [20, 136, 254],
        )
        other = const.device_profile("H6182", None, None, hardware="2.00.01")
        self.assertIsNone(other.brightness_wire_range)
        self.assertEqual(
            [wire_brightness(other, "H6182", p) for p in (1, 50, 100)],
            [1, 50, 100],
        )
        # Unknown hardware: percent fallback is a named guess.
        unknown = const.device_profile("H6182", None, None)
        self.assertIsNone(unknown.brightness_wire_range)

    def test_h6127_telink_register_else_percent(self) -> None:
        telink = const.device_profile("H6127", None, None, hardware="1.00.01")
        self.assertEqual(telink.brightness_wire_range, (6, 254))
        self.assertEqual(
            [wire_brightness(telink, "H6127", p) for p in (1, 50, 100)],
            [6, 128, 254],
        )
        other = const.device_profile("H6127", None, None, hardware="3.01.01")
        self.assertIsNone(other.brightness_wire_range)
        self.assertEqual(
            [wire_brightness(other, "H6127", p) for p in (1, 50, 100)],
            [1, 50, 100],
        )


if __name__ == "__main__":
    unittest.main()
