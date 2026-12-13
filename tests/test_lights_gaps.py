"""Lights-gap wiring: H619Z, H6022 LAN matrix/music, H601F/H1250 zones.

Evidence: Mezzle/govee-bluetooth@fe954d3 (MIT) H619Z 0x15 whole-strip;
dvdavd/govee-lan-ha@74bc6f2 (MIT) H6022 matrix/music; homebridge-govee
#1223/#1333 (MIT) H601F segmented zones / H1250 dead toggles.
Pure modules are loaded by path (const.py cannot import offline, so
its H619Z row is checked by AST, like test_apk_semantics_fixes).
"""

import ast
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


cloud_api = load("cloud_api")
lan_h6022 = load("lan_h6022_protocol")
CONST_TEXT = (PKG / "const.py").read_text()
LAN_COORD_TEXT = (PKG / "lan_coordinator.py").read_text()


def _xor_ok(packet: bytes) -> bool:
    x = 0
    for b in packet:
        x ^= b
    return len(packet) == 20 and x == 0


class H619ZTests(unittest.TestCase):
    def test_explicit_experimental_profile_row(self):
        tree = ast.parse(CONST_TEXT)
        found = None
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                for key, value in zip(node.keys, node.values):
                    if isinstance(key, ast.Constant) and key.value == "H619Z":
                        found = value
        self.assertIsNotNone(found, "H619Z explicit profile row missing")
        kwargs = {kw.arg: ast.unparse(kw.value) for kw in found.keywords}
        self.assertEqual(kwargs["support_quality"], "SupportQuality.EXPERIMENTAL")
        self.assertEqual(kwargs["command_grammar"], "'H617A'")
        self.assertIn("power", kwargs["command_operations"])
        self.assertNotIn("scene", kwargs["command_operations"])
        self.assertEqual(kwargs["supports_color_temperature"], "True")
        self.assertEqual(kwargs["whole_device_mask"], "32767")  # 0x7FFF
        self.assertNotIn("supports_segment_writes", kwargs)
        self.assertNotIn("supports_scenes", kwargs)
        # Not in the catalogue-generic tuples any more / never was.
        self.assertIn("Mezzle/govee-bluetooth", CONST_TEXT)


class H6022LanTests(unittest.TestCase):
    def test_matrix_param_layout(self):
        param = lan_h6022.build_h6022_matrix_param(
            [((255, 0, 0), [0, 1, 131])], level=80, mode=0x00, rate=0x50,
            background=(1, 2, 3), bg_brightness=10)
        self.assertEqual(param[0], 0x41)
        self.assertEqual(param[1:5], bytes([1, 2, 3, 10]))
        self.assertIn(bytes([3, 255, 0, 0, 0, 1, 131]), param)

    def test_matrix_packets_transform_and_selector(self):
        packets = lan_h6022.build_h6022_matrix_packets([((0, 255, 0), [5])])
        self.assertTrue(all(_xor_ok(p) for p in packets))
        self.assertEqual(packets[0][:6],
                         bytes([0xA3, 0x00, 0x01, 0x02, 0x58, 0x5A]))
        self.assertEqual(packets[-1][:5],
                         bytes([0x33, 0x05, 0x04, 8505 & 0xFF, 8505 >> 8]))

    def test_matrix_multi_and_validation(self):
        packets = lan_h6022.build_h6022_matrix_packets_multi([
            {"groups": [((255, 0, 0), [0])]},
            {"groups": [((0, 0, 255), [131])], "mode": 1},
        ])
        self.assertTrue(all(_xor_ok(p) for p in packets))
        with self.assertRaises(ValueError):
            lan_h6022.build_h6022_matrix_packets([((0, 0, 0), [132])])
        with self.assertRaises(ValueError):
            lan_h6022.build_h6022_matrix_packets([((0, 0, 0), [0])], level=101)
        with self.assertRaises(ValueError):
            lan_h6022.build_h6022_matrix_packets([])

    def test_music_packets_exact_shape(self):
        packets = lan_h6022.build_h6022_music_packets(
            lan_h6022.H6022_MUSIC_MODES["Music: Rhythm"], 100)
        self.assertEqual(len(packets), 4)
        self.assertTrue(all(_xor_ok(p) for p in packets))
        self.assertEqual(packets[-1][:5], bytes([0x33, 0x05, 0x13, 0x38, 0x63]))
        self.assertEqual(packets[2][:3], bytes([0xA3, 0x41, 0x38]))
        with self.assertRaises(ValueError):
            lan_h6022.build_h6022_music_packets(0x01)

    def test_coordinator_wiring_is_h6022_gated(self):
        self.assertIn('supports_music_modes', LAN_COORD_TEXT)
        self.assertIn('(self.sku or "").upper() == "H6022"', LAN_COORD_TEXT)
        self.assertIn("async_set_h6022_matrix_scene", LAN_COORD_TEXT)
        self.assertIn("H6022_MUSIC_MODES", LAN_COORD_TEXT)


def _device(sku, caps):
    return cloud_api.CloudDevice(
        sku=sku, device="AA:BB", name=sku,
        device_type="devices.types.light",
        capabilities=[cloud_api.Capability(type=t, instance=i) for t, i in caps],
    )


_BASE_CAPS = [
    ("devices.capabilities.on_off", "powerSwitch"),
    ("devices.capabilities.range", "brightness"),
    ("devices.capabilities.color_setting", "colorRgb"),
    ("devices.capabilities.segment_color_setting", "segmentedBrightness"),
    ("devices.capabilities.segment_color_setting", "segmentedColorRgb"),
]


class ZoneCloudTests(unittest.TestCase):
    def test_h601f_zone_specs(self):
        specs = cloud_api.entity_specs(_device("H601F", _BASE_CAPS))
        zones = [s for s in specs if s.segments is not None]
        self.assertEqual(
            [(s.instance, s.name, s.segments) for s in zones],
            [("mainLightToggle", "Main Light", (6,)),
             ("backgroundLightToggle", "Background Light", (0, 1, 2, 3, 4, 5))],
        )
        self.assertTrue(all(s.platform == "light" for s in zones))

    def test_h601f_no_segmented_caps_no_zones(self):
        specs = cloud_api.entity_specs(_device("H601F", _BASE_CAPS[:3]))
        self.assertFalse([s for s in specs if s.segments is not None])

    def test_h1250_dead_toggles_suppressed_no_zones(self):
        caps = _BASE_CAPS + [
            ("devices.capabilities.toggle", "mainLightToggle"),
            ("devices.capabilities.toggle", "backgroundLightToggle"),
            ("devices.capabilities.toggle", "gradientToggle"),
        ]
        specs = cloud_api.entity_specs(_device("H1250", caps))
        instances = [s.instance for s in specs]
        self.assertNotIn("mainLightToggle", instances)
        self.assertNotIn("backgroundLightToggle", instances)
        self.assertIn("gradientToggle", instances)
        self.assertFalse([s for s in specs if s.segments is not None])

    def test_segmented_write_value_validation(self):
        cap = cloud_api.Capability(
            type="devices.capabilities.segment_color_setting",
            instance="segmentedBrightness")
        self.assertTrue(cloud_api.segmented_write_value_ok(
            cap, {"segment": [6], "brightness": 0}))
        for bad in ({"segment": [16], "brightness": 50},
                    {"segment": [6], "brightness": 101},
                    {"segment": [], "brightness": 50},
                    {"segment": [6, 6], "brightness": 50},
                    {"segment": [6], "rgb": 0},
                    50):
            self.assertFalse(
                cloud_api.segmented_write_value_ok(cap, bad), bad)


if __name__ == "__main__":
    unittest.main()
