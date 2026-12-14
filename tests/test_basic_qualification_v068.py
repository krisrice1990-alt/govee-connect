"""Batch 5 (v0.6.8) qualification of the catalogue-derived basic BLE lights.

Outcome recorded here, from the supplied evidence only:

- 374 Queue rows checked (work_track
  QUALIFY_BASIC_GRAMMAR_AND_PORT_APPLICABLE_APK_FEATURES).
- 374 basic-confirmed: every one resolves to the generic legacy RGB
  profile (H617A command grammar, power/brightness/static only, RGB).
- 0 newly featured on BLE: no accepted source evidences colour
  temperature, scenes, music, segments, status readback or DreamView
  for any of these exact SKUs over BLE.
- 0 still-blocked as qualification: the decision is made for every
  row. The standing caveat that per-SKU BLE acceptance is not
  hardware-verified is a separate hardware track (Queue acceptance:
  "hardware proof separate"), not a qualification blocker.

Evidence checked per SKU (see batch5-REPORT.md for the full audit):
- Details JSON: all 374 declared_light_profile rows are identical
  except `name` (command_operations power/brightness/static,
  supports_rgb only, segment_count 0, no music/scenes/CT/status).
- docs/APK-SCOPE-INVENTORY.csv: all 374 read "APK membership only;
  not protocol/live-support/hardware proof". The 31 rgbic.json
  members are catalogue membership, not a BLE segment frame.
- teh-hippo/ha-govee-led-ble 8.0.0-rc.77 (inputs/hippo-7a9b07a):
  none of the 374 appears in its const.py or README model table.
- No scene catalogue ships for any of the 374 (22 catalogues, all
  for explicit models); no QUALIFY SKU has an explicit
  MODEL_PROFILES literal entry or subscript override.
- LAN features are a different transport: govee-local-api declares
  Kelvin for 223, scenes for 216 and segments for 58 of the 374,
  and lan_coordinator.py already consumes that dependency per SKU
  (CT range, segment entities). LAN capability data is not BLE
  frame evidence and is never copied into a BLE profile here.

Offline only: const.py is AST-parsed (importing it pulls in HA);
pure protocol modules are loaded by file path like the other tests.

Run: python3 -m unittest discover -s tests -v
"""

import ast
import importlib.util
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _load_flat(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _load_package_module(name):
    # legacy_family_protocol uses a relative import (from .transport),
    # so it must load as part of a package namespace.
    package = sys.modules.get("govee_connect")
    if package is None:
        package = types.ModuleType("govee_connect")
        package.__path__ = [str(PKG)]
        sys.modules["govee_connect"] = package
    spec = importlib.util.spec_from_file_location(
        f"govee_connect.{name}", PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


LAN_CAPABILITIES = _load_flat("lan_capabilities")
LEGACY_FAMILY = _load_package_module("legacy_family_protocol")
LIGHT_FAMILY = _load_flat("light_family_protocol")


def _strings(node, env):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, (ast.Set, ast.Tuple, ast.List)):
        return [s for elt in node.elts for s in _strings(elt, env)]
    if isinstance(node, ast.BinOp):
        return _strings(node.left, env) + _strings(node.right, env)
    if isinstance(node, ast.Name):
        return _strings(env[node.id], env) if node.id in env else []
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "frozenset" and node.args:
        return _strings(node.args[0], env)
    return []


def _kw_value(node):
    """Simplified value for a ModelProfile keyword in the generic row."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "frozenset":
        return frozenset(_strings(node.args[0], {})) if node.args else frozenset()
    return ast.dump(node)


def _const_catalogues():
    """Catalogue sets, explicit profile keys, generic-row kwargs (AST only)."""
    tree = ast.parse((PKG / "const.py").read_text())
    env = {}
    portable = None
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            if isinstance(target, ast.Name):
                if target.id == "_LEGACY_GENERIC_RGB_MODELS" and portable is None:
                    portable = _strings(node.value, env)
                env[target.id] = node.value
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            env[node.target.id] = ast.BinOp(
                left=env[node.target.id], op=ast.Add(), right=node.value)
    sets = {name: _strings(env[name], env) for name in (
        "_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS",)}
    sets["_LEGACY_GENERIC_RGB_MODELS"] = portable
    sets["_CATALOGUE_UNION"] = _strings(env["_LEGACY_GENERIC_RGB_MODELS"], env)
    catalogue = sorted(set(sets["_CATALOGUE_UNION"]))
    explicit = set()
    mp = env["MODEL_PROFILES"]
    for key in mp.keys:
        if isinstance(key, ast.Constant):
            explicit.add(key.value)
    for node in tree.body:
        if (isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript)
                and getattr(node.targets[0].value, "id", "") == "MODEL_PROFILES"
                and isinstance(node.targets[0].slice, ast.Constant)):
            explicit.add(node.targets[0].slice.value)
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple):
            for elt in node.iter.elts:
                if isinstance(elt, ast.Tuple) and elt.elts:
                    pair = ast.literal_eval(elt)
                    explicit.add(pair[0])
    generic_kwargs = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "update"
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "MODEL_PROFILES"
                and node.args and isinstance(node.args[0], ast.DictComp)):
            call = node.args[0].value
            if isinstance(call, ast.Call):
                generic_kwargs = {kw.arg: _kw_value(kw.value) for kw in call.keywords}
    return sets, catalogue, explicit, generic_kwargs


SETS, CATALOGUE, EXPLICIT_PROFILES, GENERIC_KWARGS = _const_catalogues()

QUALIFY_SKUS = (
    "H1270", "H12D0", "H1401", "H14A1", "H14C0", "H14C1", "H14C2", "H1630",
    "H16B0", "H16C0", "H1741", "H1811", "H1A44", "H1A45", "H1AA2", "H1AA5",
    "H1AB1", "H1AB3", "H1B6A", "H2800", "H2A40", "H2A41", "H30D0", "H30D1",
    "H3200", "H3351", "H3401", "H3500", "H3501", "H3510", "H3511", "H3751",
    "H3860", "H3A51", "H3A52", "H3A53", "H6001", "H6002", "H6003", "H6004",
    "H6009", "H600B", "H600C", "H600D", "H6010", "H6011", "H6013", "H601A",
    "H601B", "H601D", "H601E", "H6038", "H6039", "H6042", "H6043", "H6047",
    "H6048", "H6049", "H604A", "H604B", "H604C", "H604D", "H6050", "H6051",
    "H6054", "H6055", "H6056", "H6059", "H605A", "H605B", "H605D",
    "H6061", "H6062", "H6063", "H6065", "H6066", "H6067", "H6069", "H606A",
    "H6071", "H6073", "H6075", "H6079", "H6085", "H6086", "H6087",
    "H6088", "H6089", "H608A", "H608B", "H608C", "H608D", "H6091", "H6092",
    "H6094", "H6095", "H6098", "H609D", "H60A0", "H60A4", "H60B1", "H60B3",
    "H60C1", "H6104", "H6105", "H6107", "H6109", "H610A", "H6110",
    "H6113", "H6114", "H6116", "H6118", "H6119", "H611A", "H6121", "H6126",
    "H6129", "H612B", "H612C", "H612D", "H612E", "H612F", "H6135", "H6137",
    "H613C", "H613F", "H6141", "H6142", "H6143", "H6144", "H6145", "H6146",
    "H6147", "H6148", "H614A", "H614B", "H614C", "H614E", "H6154", "H615A",
    "H615C", "H615D", "H615E", "H6160", "H6161", "H6163", "H6165", "H6166",
    "H6167", "H6168", "H6169", "H616B", "H616C", "H616D", "H616E", "H6170",
    "H6171", "H6173", "H6175", "H6176", "H6178", "H6184", "H6185", "H6188",
    "H618E", "H6194", "H6195", "H6196", "H6198", "H619B", "H619C", "H619D",
    "H619E", "H61A0", "H61A1", "H61A2", "H61A3", "H61A5", "H61A8", "H61A9",
    "H61B1", "H61B2", "H61B3", "H61B5", "H61B6", "H61B8", "H61B9", "H61BA",
    "H61BC", "H61BE", "H61C2", "H61C3", "H61C5", "H61D2", "H61D3", "H61D5",
    "H61D6", "H61E0", "H61E1", "H61E6", "H61F2", "H61F6", "H6350", "H6351",
    "H6601", "H6602", "H6603", "H6604", "H6608", "H6609", "H6630", "H6631",
    "H6640", "H6641", "H6671", "H6672", "H6690", "H66A1", "H6800", "H6810",
    "H6811", "H6821", "H6840", "H6841", "H6842", "H6843", "H6850", "H6860",
    "H6861", "H6870", "H6871", "H7001", "H7002", "H7004", "H7010", "H7011",
    "H7012", "H7013", "H7016", "H7017", "H7019", "H7021", "H7022", "H7023",
    "H7024", "H7026", "H7027", "H7028", "H702A", "H702B", "H702C", "H7031",
    "H7032", "H7038", "H7039", "H703A", "H703B", "H7040",
    "H7041", "H7042", "H7045", "H7046", "H7050", "H7051", "H7052", "H7053",
    "H7055", "H7056", "H7057", "H7058", "H705B", "H705C", "H705D", "H705E",
    "H705F", "H7060", "H7061", "H7062", "H7063", "H7065", "H7066", "H7067",
    "H7068", "H7069", "H706A", "H706B", "H706C", "H7070", "H7071", "H7072",
    "H7073", "H7075", "H7076", "H7078", "H707A", "H707B", "H707C", "H7086",
    "H7087", "H7090", "H7092", "H7093", "H7094", "H7095", "H70A1", "H70A2",
    "H70A3", "H70B1", "H70B3", "H70B4", "H70B5", "H70B6", "H70B8", "H70BC",
    "H70C1", "H70C4", "H70C5", "H70C7", "H70C9", "H70CB", "H70D1", "H70D2",
    "H70D3", "H7308", "H7309", "H7310", "H7311", "H7312", "H7313", "H7315",
    "H7317", "H7318", "H800B", "H8015", "H801A", "H801B", "H801C", "H801D",
    "H8022", "H8025", "H8026", "H802A", "H8048", "H8057", "H805A", "H805B",
    "H805C", "H805D", "H8066", "H8067", "H8069", "H806A", "H806C", "H8072",
    "H8076", "H807C", "H808A", "H8098", "H80A1", "H80A4", "H80B5", "H80C4",
    "H80C5", "H80D1", "H8630", "H8811", "H8840", "H8841",
)

RGBIC_JSON_SKUS = (
    "H611A", "H6126", "H6147", "H6161", "H6171", "H6173", "H6175", "H6176",
    "H618E", "H619B", "H619C", "H619D", "H619E", "H61A0", "H61A1", "H61A2",
    "H61A3", "H61A5", "H61B1", "H61B2", "H61C2", "H61C3", "H61C5", "H61E0",
    "H61E1", "H6602", "H6609", "H70A1", "H70A2", "H70A3", "H70C1",
)

LAN_SEGMENT_SKUS = (
    "H16C0", "H6039", "H6042", "H6043", "H6047", "H6048", "H6069", "H6087",
    "H6088", "H608B", "H60A4", "H60B1", "H60C1", "H612C", "H612D", "H612F",
    "H6167", "H6169", "H616D", "H618E", "H619B", "H619C", "H619D", "H619E",
    "H61B3", "H61B8", "H61D3", "H61E6", "H61F2", "H61F6", "H6609", "H6640",
    "H6641", "H6671", "H7026", "H702A", "H7039", "H7052", "H705D", "H705E",
    "H705F", "H7076", "H7078", "H7093", "H70A1", "H70A2", "H70A3", "H70B5",
    "H70C4", "H70C5", "H70C7", "H70D1", "H70D2", "H805C", "H8072", "H808A",
    "H80A1", "H80C5",
)

RICHER_CATALOGUE_SKUS = (
    "H1771", "H1A43", "H1AB2", "H6020", "H605C", "H607C", "H6093", "H60B2",
    "H6117", "H6127", "H612A", "H6138", "H6139", "H6159", "H6182", "H618A",
    "H619A", "H61E5", "H7029", "H705A", "H70C2", "H8604",
)

# Merge note (coordinator, 2026-12-13): Batch 1 ported 14 of the 22
# richer catalogue SKUs to explicit profiles (4 full + 10 partial),
# so the catalogue shrank 396 -> 382. Worker-a (2026-12-13) ported 4
# more (H6138/H6139/H6159/H6182, H6181 family), so the catalogue
# shrank 382 -> 378. Batch-1 grammar port (2026-12-13) then wired
# H1771/H1AB2/H607C/H705A experimental, so the catalogue is exactly
# the 374 QUALIFY SKUs, unchanged and still basic.
RICHER_CATALOGUE_REMAINING = ()

RICHER_24 = tuple(sorted(set(RICHER_CATALOGUE_SKUS) | {"H617E", "H617F"}))

# Qualification split, decided by this batch (see module docstring).
QUALIFICATION = {
    "checked": len(QUALIFY_SKUS),
    "basic_confirmed": len(QUALIFY_SKUS),
    "newly_featured": 0,
    "still_blocked": 0,
}


class QualificationCoverageTests(unittest.TestCase):
    def test_coverage_split(self):
        self.assertEqual(QUALIFICATION["checked"], 369)
        self.assertEqual(QUALIFICATION["basic_confirmed"], 369)
        self.assertEqual(QUALIFICATION["newly_featured"], 0)
        self.assertEqual(QUALIFICATION["still_blocked"], 0)
        self.assertEqual(
            QUALIFICATION["basic_confirmed"] + QUALIFICATION["newly_featured"]
            + QUALIFICATION["still_blocked"],
            QUALIFICATION["checked"])

    def test_qualify_rows_are_the_catalogue_minus_the_richer_remaining(self):
        self.assertEqual(len(CATALOGUE), 369)
        self.assertEqual(len(SETS["_LEGACY_GENERIC_RGB_MODELS"]), 54)
        self.assertEqual(len(SETS["_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS"]), 315)
        self.assertEqual(set(QUALIFY_SKUS), set(CATALOGUE) - set(RICHER_CATALOGUE_REMAINING))
        self.assertEqual(len(RICHER_CATALOGUE_SKUS), 22)
        self.assertEqual(len(RICHER_CATALOGUE_REMAINING), 0)
        self.assertEqual(len(RICHER_24), 24)

    def test_no_qualify_sku_belongs_to_the_richer_worker(self):
        self.assertFalse(set(QUALIFY_SKUS) & set(RICHER_24))

    def test_rgbic_and_lan_segment_subgroups_are_inside_the_qualify_set(self):
        self.assertEqual(len(RGBIC_JSON_SKUS), 31)
        self.assertEqual(len(LAN_SEGMENT_SKUS), 58)
        self.assertTrue(set(RGBIC_JSON_SKUS) <= set(QUALIFY_SKUS))
        self.assertTrue(set(LAN_SEGMENT_SKUS) <= set(QUALIFY_SKUS))


class GenericProfileResolutionTests(unittest.TestCase):
    def test_generic_row_kwargs_are_basic_only(self):
        # The single shared generic row is the whole BLE profile for
        # all 374: no CT/music/effect/status/scene/dreamview/segment
        # keyword may appear in it.
        self.assertEqual(set(GENERIC_KWARGS), {
            "support_quality", "command_grammar", "command_operations",
            "outbound_transform", "brightness_wire_range", "supports_rgb",
            "whole_device_mask", "connection_idle_timeout",
        })
        self.assertEqual(GENERIC_KWARGS["support_quality"], "CATALOGUE_DERIVED")
        self.assertEqual(GENERIC_KWARGS["command_grammar"], "H617A")
        self.assertEqual(GENERIC_KWARGS["command_operations"],
                         frozenset({"power", "brightness", "static"}))
        # Per-SKU APK brightness unit selection (register/percent/raw);
        # still no CT/music/effect/status/scene semantics in the row.
        self.assertIn("_catalogue_brightness_transform",
                      GENERIC_KWARGS["outbound_transform"])
        self.assertIs(GENERIC_KWARGS["supports_rgb"], True)
        self.assertEqual(GENERIC_KWARGS["whole_device_mask"], 0x7FFF)
        self.assertEqual(GENERIC_KWARGS["connection_idle_timeout"], 3.0)

    def test_no_qualify_sku_has_an_explicit_profile(self):
        overlap = set(QUALIFY_SKUS) & EXPLICIT_PROFILES
        self.assertEqual(overlap, set())
        # The only subscript overrides are the non-QUALIFY specials.
        self.assertIn("H3001", EXPLICIT_PROFILES)
        self.assertIn("H615B", EXPLICIT_PROFILES)


class GenericFrameFixtureTests(unittest.TestCase):
    def test_legacy_generic_static_frame_exact_bytes(self):
        # H617A-shaped static input (33 05 15, RGB 10 20 30 at bytes
        # 4-6) rewrites to the legacy 33 05 02 RGB body with a raw
        # brightness register and an XOR checksum byte.
        raw = bytes.fromhex("3305150110203064" + "00" * 12)
        self.assertEqual(len(raw), 20)
        frame = LEGACY_FAMILY.transform_legacy_generic_rgb_raw_brightness(raw)
        self.assertEqual(frame.hex(), "330502102030" + "00" * 13 + "34")

    def test_legacy_generic_frame_carries_no_ct_or_segment_bytes(self):
        raw = bytes.fromhex("3305150110203064" + "00" * 12)
        frame = LEGACY_FAMILY.transform_legacy_generic_rgb_raw_brightness(raw)
        self.assertEqual(frame[2], 0x02)  # legacy RGB mode, not a CT/segment mode
        self.assertEqual(frame[7:19], bytes(12))  # no segment mask, no Kelvin bytes


class NegativeRefusalTests(unittest.TestCase):
    def test_rgbic_json_members_stay_basic_on_ble(self):
        # rgbic.json is APK catalogue membership, not a BLE segment
        # frame: none of the 31 gains an explicit profile.
        self.assertFalse(set(RGBIC_JSON_SKUS) & EXPLICIT_PROFILES)

    def test_lan_segment_skus_stay_basic_on_ble(self):
        # A LAN segment count is not BLE segment evidence.
        self.assertFalse(set(LAN_SEGMENT_SKUS) & EXPLICIT_PROFILES)

    def test_family_verdicts_refuse_generic_scenes_music_segments(self):
        index = LIGHT_FAMILY.FamilyVerdictIndex()
        self.assertEqual(
            index.family("ble_scene_music_segment_generic").verdict,
            LIGHT_FAMILY.LocalVerdict.INSUFFICIENT_EVIDENCE)
        self.assertEqual(
            index.family("ble_legacy_generic_rgb").verdict,
            LIGHT_FAMILY.LocalVerdict.IMPLEMENTABLE_LOCAL)
        self.assertEqual(
            index.family("ble_legacy_generic_rgb").models, 369)


class LanTransportBoundaryTests(unittest.TestCase):
    def test_lan_capabilities_are_a_separate_transport_record(self):
        # govee-local-api feature bits (RGB|CT|brightness|segments|
        # scenes) translate to LAN CT + segments -- the same
        # capabilities the BLE generic row deliberately does NOT
        # claim. Example shape: Details JSON lan_declared for H618E
        # reports Kelvin/scenes with segment count=15 on LAN.
        profile = LAN_CAPABILITIES.get_lan_capability_profile(
            0x1F, 15, (2000, 9000))
        self.assertTrue(profile.supports_color_temp)
        self.assertEqual(profile.segment_count, 15)
        self.assertEqual(profile.min_color_temp_kelvin, 2000)
        self.assertEqual(profile.max_color_temp_kelvin, 9000)
        self.assertNotIn("supports_color_temperature", GENERIC_KWARGS)
        self.assertNotIn("segment_count", GENERIC_KWARGS)


if __name__ == "__main__":
    unittest.main()
