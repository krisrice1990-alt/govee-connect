"""Batch 3 (2026-12-13): remaining-queue sweep slice.

- Manual LAN setup SKU validation: the old ^H[0-9A-F]{4}$ shape
  refused SKUs this tree already rows -- H618G/H619Z (letters past
  F) and recorded develop-table LAN rows R1630/R6871/R707A
  (const.BATCH4_LAN_ROUTED_SKUS).  Every scoped SKU is a letter
  plus four alphanumerics; the probe still requires the answering
  device to report the typed SKU, so widening the shape cannot
  bind an entry to a different device.
- Coverage snapshot builder: runs against this tree (no hardcoded
  checkout), 665 rows, bucket counts matching the remaining queue,
  carried-forward data labelled, --check drift-free.

Nothing here is hardware proof.
"""
from __future__ import annotations

import ast
import csv
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
COV = ROOT / "docs" / "coverage-v0.6.8"


def _valid_manual_sku():
    """Exec only the pure pattern + validator from lan_config_flow
    (the module itself imports HA/voluptuous)."""
    tree = ast.parse((PKG / "lan_config_flow.py").read_text())
    nodes = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(
                node.targets[0], "id", "") == "_SKU_PATTERN":
            nodes.append(node)
        if isinstance(node, ast.FunctionDef) and node.name == "_valid_manual_sku":
            nodes.append(node)
    assert len(nodes) == 2
    namespace = {"re": re}
    exec(compile(ast.Module(body=nodes, type_ignores=[]),
                 "lan_config_flow_extract", "exec"), namespace)
    return namespace["_valid_manual_sku"]


class ManualLanSkuTests(unittest.TestCase):
    def test_recorded_and_past_f_skus_accepted(self):
        valid = _valid_manual_sku()
        for sku in ("H618G", "H619Z", "R1630", "R6871", "R707A",
                    "H1310", "H61D4", "H7030", "h619c", " r1630 "):
            with self.subTest(sku=sku):
                self.assertTrue(valid(sku))

    def test_malformed_skus_still_refused(self):
        valid = _valid_manual_sku()
        for sku in ("banana", "H619", "H619CC", "619C", "H61 9C",
                    "", "H-619C", "12345"):
            with self.subTest(sku=sku):
                self.assertFalse(valid(sku))


class CoverageBuilderTests(unittest.TestCase):
    def test_builder_has_no_hardcoded_checkout_paths(self):
        text = (COV / "build-device-coverage-v0.6.8.py").read_text()
        self.assertNotIn("/home/hatch", text)
        self.assertNotIn("Path('/home", text)

    def test_builder_check_is_drift_free(self):
        result = subprocess.run(
            [sys.executable, str(COV / "build-device-coverage-v0.6.8.py"),
             "--check"],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"rows": 665', result.stdout)
        self.assertIn('"drift": []', result.stdout)

    def test_snapshot_rows_and_buckets(self):
        rows = {r["sku"]: r for r in csv.DictReader(
            (COV / "Govee-v0.6.8-Device-Coverage.csv").open())}
        self.assertEqual(len(rows), 665)
        from collections import Counter
        self.assertEqual(Counter(r["implementation_bucket"]
                                 for r in rows.values()), Counter({
            # Merged investigation batches: explicit 66->93
            # (R16D0 + 26 batch-5 rows), wired passive 43->44
            # (H5610), plug/appliance 65->69 (batch-5 appliances),
            # no-registry 97->65.
            "CATALOGUE_BASIC_BLE": 369, "EXPLICIT_BLE_LIGHT": 98,
            "WIRED_PLUG_OR_APPLIANCE": 69, "WIRED_PASSIVE_SENSOR": 44,
            "DISPUTED_SENSOR_MAPPING": 1,
            "GATEWAY_IMPLEMENTED_REVIEW_BLOCKED": 4, "WIRED_MEAT_BLE": 2,
            "GATEWAY_LEAF_IMPLEMENTED_REVIEW_BLOCKED": 5,
            "PURE_GRAMMAR_ONLY": 5, "LAN_DECLARATION_ONLY": 5,
            "NO_DEDICATED_LOCAL_REGISTRY": 63}))
        # Supplemental exact-SKU row present and wired as appliance.
        self.assertEqual(rows["H713D"]["implementation_bucket"],
                         "WIRED_PLUG_OR_APPLIANCE")
        self.assertIn("Support.java:38", rows["H713D"]["apk_asset_evidence"])
        # Carried-forward LAN data is labelled, recorded table too.
        self.assertIn("carried-forward", rows["H619Z"]["lan_declared"])
        self.assertIn("Recorded develop-table", rows["R1630"]["lan_declared"])
        # Fresh registry extraction: H7121 indicator_light feature and
        # H6138 speculative qualification reach the snapshot.
        self.assertIn("indicator_light", rows["H7121"]["ble_implemented"])
        self.assertIn("speculative", rows["H6138"]["ble_implemented"])
        # Blocked stays blocked, not completed.
        self.assertEqual(rows["H5901"]["implementation_bucket"],
                         "PURE_GRAMMAR_ONLY")
        self.assertIn("fail-safe", rows["H5901"]["remaining_work"])


if __name__ == "__main__":
    unittest.main()
