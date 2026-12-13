"""H1232/H1252 ceiling zone frames (lasswellt issue #223, MIT).

Exact frame prefixes are the source's reporter-verified examples;
BLE acceptance in this integration is not hardware-proven.
"""

import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


load("plug_protocol")
ports = load("community_ports_protocol")


class CeilingFrameTests(unittest.TestCase):
    def test_source_examples_exact(self):
        # Ring + panel green; segments 14-16 + panel red; panel blue.
        frame = ports.build_ceiling_segment_color_frame(0x1FFFF, (0, 255, 0))
        self.assertEqual(frame[:15].hex(" "),
                         "33 05 15 01 00 ff 00 00 00 00 00 00 ff ff 01")
        self.assertEqual(frame[15], 0)  # 4th mask byte
        mask = (0xE0 << 8) | (1 << 16)
        frame = ports.build_ceiling_segment_color_frame(mask, (255, 0, 0))
        self.assertEqual(frame[:15].hex(" "),
                         "33 05 15 01 ff 00 00 00 00 00 00 00 00 e0 01")
        frame = ports.build_ceiling_segment_color_frame(1 << 16, (0, 0, 255))
        self.assertEqual(frame[:15].hex(" "),
                         "33 05 15 01 00 00 ff 00 00 00 00 00 00 00 01")
        frame = ports.build_ceiling_segment_brightness_frame(0xFFFF, 10)
        self.assertEqual(frame[:8].hex(" "), "33 05 15 02 0a ff ff 00")

    def test_kelvin_and_zone_switch(self):
        frame = ports.build_ceiling_segment_kelvin_frame(
            1 << 16, 6500, (255, 255, 255))
        parsed = ports.parse_ceiling_static_write(frame)
        self.assertEqual((parsed.mask, parsed.kelvin), (1 << 16, 6500))
        frame = ports.build_ceiling_segment_kelvin_frame(
            0xFFFF, 2700, (255, 180, 107))
        self.assertEqual(ports.parse_ceiling_static_write(frame).kelvin, 2700)
        self.assertEqual(
            ports.build_ceiling_zone_switch_frame(0, True)[:4],
            bytes((0x33, 0x30, 0, 1)))
        self.assertEqual(
            ports.build_ceiling_zone_switch_frame(1, False)[:4],
            bytes((0x33, 0x30, 1, 0)))

    def test_bounds_refused(self):
        for bad in (0, 1 << 17, -1, True):
            with self.assertRaises(ValueError):
                ports.build_ceiling_segment_color_frame(bad, (1, 2, 3))
        with self.assertRaises(ValueError):
            ports.build_ceiling_segment_brightness_frame(1, 101)
        with self.assertRaises(ValueError):
            ports.build_ceiling_segment_kelvin_frame(1, 2699, (255, 255, 255))
        with self.assertRaises(ValueError):
            ports.build_ceiling_segment_kelvin_frame(1, 6501, (255, 255, 255))
        with self.assertRaises(ValueError):
            ports.build_ceiling_zone_switch_frame(2, True)

    def test_native_gate_exact_shapes_only(self):
        colour = ports.build_ceiling_segment_color_frame(0x1FFFF, (1, 2, 3))
        self.assertTrue(ports.is_ceiling_native_frame(colour, zone_switches=False))
        zone = ports.build_ceiling_zone_switch_frame(1, True)
        self.assertFalse(ports.is_ceiling_native_frame(zone, zone_switches=False))
        self.assertTrue(ports.is_ceiling_native_frame(zone, zone_switches=True))
        broken = bytearray(colour)
        broken[17] = 1  # non-zero pad
        self.assertFalse(
            ports.is_ceiling_native_frame(bytes(broken), zone_switches=True))

    def test_zone_report_parse(self):
        from plug_protocol import build_frame
        frame = build_frame(0xAA, 0x30, bytes((1, 0)))
        self.assertEqual(ports.parse_ceiling_zone_report(frame), (True, False))
        self.assertIsNone(ports.parse_ceiling_zone_report(
            build_frame(0xAA, 0x30, bytes((2, 0)))))

    def test_wiring_source(self):
        const = (PKG / "const.py").read_text()
        self.assertIn("supports_ceiling_zone_frames=True", const)
        self.assertIn("_ceiling_outbound_transform", const)
        self.assertNotIn('"H1232", "H1252"', const)
        switch = (PKG / "switch.py").read_text()
        self.assertIn("class GoveeCeilingZoneSwitch", switch)
        self.assertIn("supports_ceiling_zone_switches", switch)
        segments = (PKG / "coordinator_segments.py").read_text()
        self.assertIn("supports_ceiling_zone_frames", segments)
        self.assertIn("mark_segment_state_optimistic", segments)


if __name__ == "__main__":
    unittest.main()
