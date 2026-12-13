"""Coverage-matrix counts must match the code catalogues (v0.6.6/v0.6.7).

Pins the headline arithmetic behind docs/COVERAGE-MATRIX.md so docs and
code cannot drift apart silently again (the 27/28/29 no-live-local and
439-vs-440 profile drifts are what this guards).

Counting rules: buckets evidenced-wired-live / catalogue-derived-basic /
no-live-local-path are disjoint and sum to the known-SKU total; B5178 is
an advertisement alias token of H5178, not a SKU; catalogue-derived
basic rows are live in code but never counted as supported; LAN/cloud/
Matter have no in-tree SKU list and are not added to SKU totals.  The
APK catalogue denominators (655 in 7.6.21, 662 in 7.7.10, 664 union)
are reported from APK asset evidence that is not in this tree, so they
are asserted only as documented strings, never recounted here.

Offline only: const.py is AST-parsed (importing it pulls in HA), pure
protocol modules are loaded by file path like the other tests.

Run: python3 -m unittest discover -s tests -v
"""

import ast
import collections
import importlib.util
import os
import pathlib
import sys
import unittest

ROOT = pathlib.Path(os.environ.get("GOVEE_STAGING", pathlib.Path(__file__).resolve().parents[1]))
PKG = ROOT / "custom_components" / "govee_connect"


def _load(name):
    spec = importlib.util.spec_from_file_location(f"coverage_matrix_{name}", PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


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


def _const_catalogues():
    """(sets, explicit_profiles, catalogue) from const.py, AST only."""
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
            env[node.target.id] = ast.BinOp(left=env[node.target.id], op=ast.Add(), right=node.value)

    def quality(node, seen=()):
        if isinstance(node, ast.Name):
            return quality(env[node.id], seen + (node.id,)) if node.id not in seen else "EXPERIMENTAL"
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg == "support_quality" and isinstance(kw.value, ast.Attribute):
                    return kw.value.attr
            if getattr(node.func, "id", "") == "replace" and node.args:
                return quality(node.args[0], seen)
        return "EXPERIMENTAL"  # ModelProfile default

    profiles = {}
    mp = env["MODEL_PROFILES"]
    for key, value in zip(mp.keys, mp.values):
        if isinstance(key, ast.Constant):
            profiles[key.value] = quality(value)
    for node in tree.body:
        if (isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript)
                and getattr(node.targets[0].value, "id", "") == "MODEL_PROFILES"
                and isinstance(node.targets[0].slice, ast.Constant)):
            profiles[node.targets[0].slice.value] = quality(node.value)
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple):
            pairs = [ast.literal_eval(elt) for elt in node.iter.elts
                     if isinstance(elt, ast.Tuple)]
            for sku, _ct in pairs:
                profiles[sku] = "EXPERIMENTAL"  # H1232/H1252 ceiling loop

    sets = {name: _strings(env[name], env) for name in (
        "ICE_MAKER_MODELS", "SIMPLE_POWER_APPLIANCE_MODELS", "PLUG_MODELS",
        "_LEGACY_GENERIC_RGB_MODELS", "_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS")}
    sets["_PORTABLE_GENERIC_RGB_MODELS"] = portable
    return sets, profiles, sorted(set(sets["_LEGACY_GENERIC_RGB_MODELS"]))


SETS, PROFILES, CATALOGUE = _const_catalogues()
SENSOR = _load("sensor_protocol")
SENSOR_FAMILY = _load("sensor_family_protocol")
APPLIANCE_FAMILY = _load("appliance_family_protocol")
PLUG = _load("plug_protocol")

EXPLICIT = sorted(PROFILES)
APPLIANCES = sorted(set(SETS["SIMPLE_POWER_APPLIANCE_MODELS"]) | set(SETS["ICE_MAKER_MODELS"]))
PLUGS = sorted(SETS["PLUG_MODELS"])
SENSORS_LIVE = sorted(set(SENSOR.PASSIVE_SENSOR_MODELS) - {"H5109", "H5310"})
# Batch 2 gateway live sets (source of truth: gateway_protocol.py;
# test_gateway_acquisition_v068.py asserts these literals match it).
GATEWAY_MODELS = {"H5042", "H5043", "H5044", "H5151"}  # +H5151 gateway-info (batch 4)
GATEWAY_MEDIATED_LIVE = {"H5058", "H5059", "H5830", "H5109", "H5310"}
GATEWAY_LIVE = sorted(GATEWAY_MODELS | GATEWAY_MEDIATED_LIVE)
# Investigation batch 2: H5196/H5199 local BLE meat thermometers
# (h5199_ble_protocol.py / h5199_coordinator.py, app-traced).
MEAT_PROBE_LIVE = {"H5196", "H5199"}
EVIDENCED_WIRED = sorted(set(EXPLICIT) | set(APPLIANCES) | set(PLUGS)
                         | set(SENSORS_LIVE) | set(GATEWAY_LIVE)
                         | MEAT_PROBE_LIVE)
# Gateway-mediated leaves stay in SENSOR_GAP_MODELS (no entry of their
# own) but are not no-live-local: their live path is a gateway entry.
NO_LIVE_LOCAL = sorted((set(SENSOR_FAMILY.SENSOR_GAP_MODELS) | {
    "H5901", "H5081", "H1250", "H601F", "H1880"})
    - set(GATEWAY_LIVE) - {"B5023"})  # B5023 absent from APK census


class CoverageMatrixCountsTests(unittest.TestCase):
    def test_headline_counts(self):
        self.assertEqual(len(EXPLICIT), 98)
        self.assertEqual(collections.Counter(PROFILES.values()),
                         {"SUPPORTED": 36, "EXPERIMENTAL": 60, "SOURCE_DERIVED": 2})
        self.assertEqual(len(CATALOGUE), 369)
        self.assertEqual(len(SETS["_PORTABLE_GENERIC_RGB_MODELS"]), 54)
        self.assertEqual(len(SETS["_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS"]), 315)
        self.assertEqual(len(EXPLICIT) + len(CATALOGUE), 467)  # light profiles total
        self.assertEqual(len(APPLIANCES), 61)   # 58 simple-power + 3 ice makers
        self.assertEqual(len(PLUGS), 8)
        self.assertEqual(len(SENSOR.PASSIVE_SENSOR_MODELS), 47)
        self.assertEqual(len(SENSORS_LIVE), 45)  # minus pool pair (gateway-live, not own entry)
        self.assertEqual(len(GATEWAY_LIVE), 9)  # 4 gateway entries + 5 mediated leaves
        self.assertEqual(len(EVIDENCED_WIRED), 223)
        self.assertEqual(len(NO_LIVE_LOCAL), 15)

    def test_buckets_disjoint_and_sum_to_known_universe(self):
        buckets = [set(EXPLICIT), set(APPLIANCES), set(PLUGS),
                   set(SENSORS_LIVE), set(GATEWAY_LIVE), MEAT_PROBE_LIVE,
                   set(CATALOGUE),
                   set(NO_LIVE_LOCAL)]
        for i, a in enumerate(buckets):
            for b in buckets[i + 1:]:
                self.assertFalse(a & b, a & b)
        known_skus = set(EVIDENCED_WIRED) | set(CATALOGUE) | set(NO_LIVE_LOCAL)
        self.assertEqual(len(known_skus), 607)
        self.assertEqual(len(known_skus | {"B5178"}), 608)  # + alias token

    def test_no_live_local_exact_list(self):
        # H5151/H5196/H5199/H5610 wired in investigation batches.
        self.assertEqual(NO_LIVE_LOCAL, [
            "H1250", "H1880", "H5023", "H5024", "H5026", "H5040",
            "H5041", "H5054", "H5081", "H5192", "H5194",
            "H5210", "H5901", "H601F", "R5044",
        ])
        self.assertEqual(len(SENSOR_FAMILY.SENSOR_GAP_MODELS), 16)  # H5042/43/44 gateway, H5196/H5199 local BLE, H5610 passive left the gap set; H5151/H5901 stay for discovery
        self.assertEqual(PLUG.MODEL_CAPABILITIES["H5081"].verdict, "insufficient_evidence")

    def test_appliance_family_table_matches_const_sets(self):
        family_models = sorted({m for f in APPLIANCE_FAMILY.FAMILIES for m in f.models})
        self.assertEqual(family_models, APPLIANCES)
        insufficient = sorted(m for f in APPLIANCE_FAMILY.FAMILIES
                              if f.verdict.value != "implementable" for m in f.models)
        self.assertEqual(insufficient, ["H1162", "H1163", "H1167", "H1168",
                                       "H7106", "H7112", "H7149"])

    def test_source_derived_flagged_not_hidden(self):
        self.assertEqual(sorted(s for s, q in PROFILES.items() if q == "SOURCE_DERIVED"),
                         ["H617F", "H618C"])
        self.assertEqual(PLUG.MODEL_CAPABILITIES["H5161"].verdict, "source_derived")

    def test_matrix_doc_headlines_if_present(self):
        doc = ROOT / "docs" / "COVERAGE-MATRIX.md"
        if not doc.exists():
            self.skipTest("docs/COVERAGE-MATRIX.md not integrated yet")
        text = doc.read_text()
        for needle in ("655", "662", "664", "223", "369", "15", "H613E",
                       "catalogue presence is not"):
            self.assertIn(needle.lower(), text.lower(), needle)
        # One row per known SKU in the family tables (feature rows extra).
        for sku in EVIDENCED_WIRED + CATALOGUE + NO_LIVE_LOCAL:
            self.assertIn(f"| {sku} |", text, sku)


if __name__ == "__main__":
    unittest.main()
