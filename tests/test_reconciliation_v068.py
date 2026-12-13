"""Reconciliation pins for v0.6.8 (READ-FIRST step 5 / R4).

Pins the reconciled coverage arithmetic and the R4 support-claim
labels, so a later catalogue/doc edit that silently re-inflates a
support total or re-labels an unproven model fails here instead.
No hardware claim follows from these tests: they pin documents
and counts, not device behaviour.
"""
import csv
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class ReconciliationTests(unittest.TestCase):
    def test_counts_arithmetic(self):
        counts = json.loads((DOCS / "counts.json").read_text())
        known = counts["known_skus"]["value"]
        self.assertEqual(
            counts["evidenced_wired_live"]["value"]
            + counts["catalogue_derived_basic_lights"]["value"]
            + counts["no_live_local_path"]["value"],
            known,
        )
        self.assertEqual(known, 576)
        self.assertEqual(
            counts["apk_catalogue_reported_only"]["apk_union_skus"], 664
        )
        self.assertEqual(counts["hardware_verified"]["models"], ["H613E"])

    def test_apk_inventory_rows_and_scope(self):
        rows = list(
            csv.DictReader((DOCS / "APK-SCOPE-INVENTORY.csv").open(newline=""))
        )
        skus = {row["sku"] for row in rows}
        self.assertEqual(len(rows), 664)
        self.assertEqual(len(skus), 664)
        self.assertIn("H1880", skus)
        self.assertIn("H5210", skus)
        self.assertNotIn("B5023", skus)

    def test_support_labels_stay_honest(self):
        support = (DOCS / "SUPPORT.md").read_text()
        self.assertIn("One model is hardware-verified", support)
        self.assertIn("H613E (RGB + 5000 K)", support)
        self.assertIn("577 known model tokens", support)
        self.assertIn("183 evidenced-wired live models", support)
        self.assertIn("374 catalogue-derived basic light profiles", support)
        self.assertIn("speculative H6181-family", support)

    def test_reconciliation_docs_exist(self):
        self.assertTrue((DOCS / "COVERAGE-RECONCILIATION-v0.6.8.md").exists())
        self.assertTrue((DOCS / "PARITY-LEDGER-v0.6.8.md").exists())
        ledger = (DOCS / "PARITY-LEDGER-v0.6.8.md").read_text()
        self.assertIn("B5023 is excluded", ledger)
        self.assertIn("unknown", ledger.lower())


if __name__ == "__main__":
    unittest.main()
