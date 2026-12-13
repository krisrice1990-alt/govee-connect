#!/usr/bin/env python3
"""Regenerate / verify the hermetic evidence fixtures in this directory.

These fixtures exist so that ``tests/test_omitted_triage_v068.py`` runs
in a clean checkout (review finding N1, 2026-12-13): the two
static-evidence tests used to open private, untracked files under
``inputs/`` and were skipped when those files were absent.  The
fixtures are compact, independently derived extracts of the pinned
sources -- not copies of production constants and not manufactured
oracles:

* ``coverage_details_v068_lan_dependency.json`` -- for *every* SKU in
  the pinned v0.6.8 coverage-details JSON (665 SKUs, not just the 82
  under test), the single field the test asserts on,
  ``lan_dependency_features`` (int or null).  Keeping all 665 rows --
  268 of them non-null -- means the fixture cannot be an all-null
  stub tailored to the assertion.
* ``hippo_7a9b07a_sku_tokens.json`` -- for each of the two pinned
  teh-hippo snapshot files, the sorted set of SKU-shaped tokens
  actually present in that file.  A token is any (possibly
  overlapping) substring matching ``[BHR][0-9][0-9A-Z]{3}``, which is
  the shape of every blocked SKU; therefore "blocked SKU not in the
  extracted token set" is exactly equivalent to the original
  "blocked SKU is not a substring of the file" assertion, including
  occurrences embedded in longer identifiers.  Only SKU identifiers
  and SHA-256 hashes are recorded; no upstream code or prose is
  copied.  teh-hippo/ha-govee-led-ble is MIT-licensed
  (Copyright (c) 2024 teh-hippo); the licence text is already kept in
  this repo at ``custom_components/govee_connect/LICENSE.teh-hippo-MIT``
  and credited in ``NOTICE``.

Usage (sources are the pinned originals, wherever they are kept)::

    python3 tests/fixtures/regenerate_fixtures.py \
        --coverage-details /path/to/Govee-v0.6.8-Device-Coverage-Details.json \
        --hippo-dir /path/to/hippo-7a9b07a \
        --extracted-on 2026-12-13

Add ``--check`` to verify the tracked fixtures match a fresh
extraction from the given sources without writing anything (the
``extracted_on`` date is ignored in check mode).  Without
``--extracted-on`` today's date is recorded.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import re
import sys

FIXTURE_DIR = pathlib.Path(__file__).resolve().parent
COVERAGE_FIXTURE = FIXTURE_DIR / "coverage_details_v068_lan_dependency.json"
HIPPO_FIXTURE = FIXTURE_DIR / "hippo_7a9b07a_sku_tokens.json"

COVERAGE_SOURCE_NAME = "Govee-v0.6.8-Device-Coverage-Details.json"
COVERAGE_VERSION = "v0.6.8"
HIPPO_REPO = "teh-hippo/ha-govee-led-ble"
HIPPO_COMMIT = "7a9b07a"
HIPPO_FILES = (
    "custom_components/ha_govee_led_ble/const.py",
    "README.md",
)
# Shape of every blocked SKU (B7080, H14B1, R2A80, ...).  The
# lookahead makes findall report overlapping occurrences, so a SKU
# embedded in a longer identifier is still captured -- matching the
# substring semantics of the original assertion.
SKU_TOKEN_RE = re.compile(r"(?=([BHR][0-9][0-9A-Z]{3}))")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_coverage_fixture(source: pathlib.Path, extracted_on: str) -> dict:
    raw = source.read_bytes()
    details = json.loads(raw)
    if not isinstance(details, dict) or not details:
        raise ValueError(f"{source}: expected a non-empty JSON object keyed by SKU")
    by_sku: dict[str, int | None] = {}
    for sku in sorted(details):
        entry = details[sku]
        if not isinstance(entry, dict) or "lan_dependency_features" not in entry:
            raise ValueError(f"{source}: entry {sku!r} has no lan_dependency_features")
        value = entry["lan_dependency_features"]
        if value is not None and not isinstance(value, int):
            raise ValueError(f"{source}: {sku} lan_dependency_features is {value!r}")
        by_sku[sku] = value
    non_null = sum(1 for value in by_sku.values() if value is not None)
    return {
        "_provenance": {
            "description": (
                "Compact extract of the pinned coverage-details evidence: "
                "the lan_dependency_features field for every SKU in the "
                "source, so tests/test_omitted_triage_v068.py can assert "
                "the 82 still-blocked omitted SKUs record no LAN "
                "dependency without shipping the full source file."
            ),
            "source_file": COVERAGE_SOURCE_NAME,
            "source_sha256": _sha256(raw),
            "source_size_bytes": len(raw),
            "pinned_coverage_version": COVERAGE_VERSION,
            "extracted_on": extracted_on,
            "extraction": (
                "tests/fixtures/regenerate_fixtures.py: parsed the source "
                "JSON and copied each SKU's lan_dependency_features value "
                "(int or null) verbatim, sorted by SKU; no other fields."
            ),
            "sku_count": len(by_sku),
            "non_null_count": non_null,
            "null_count": len(by_sku) - non_null,
        },
        "lan_dependency_features_by_sku": by_sku,
    }


def build_hippo_fixture(hippo_dir: pathlib.Path, extracted_on: str) -> dict:
    files = []
    for relative in HIPPO_FILES:
        path = hippo_dir / relative
        raw = path.read_bytes()
        text = raw.decode("utf-8", errors="ignore")
        tokens = sorted(set(SKU_TOKEN_RE.findall(text)))
        files.append(
            {
                "path": relative,
                "sha256": _sha256(raw),
                "size_bytes": len(raw),
                "sku_token_count": len(tokens),
                "sku_tokens": tokens,
            }
        )
    return {
        "_provenance": {
            "description": (
                "Compact evidence manifest for the pinned teh-hippo "
                "snapshot: the SKU-shaped tokens actually present in each "
                "source file, so tests/test_omitted_triage_v068.py can "
                "assert none of the 82 still-blocked omitted SKUs appears "
                "in the snapshot without shipping the snapshot itself."
            ),
            "source_repo": HIPPO_REPO,
            "source_commit": HIPPO_COMMIT,
            "extracted_on": extracted_on,
            "extraction": (
                "tests/fixtures/regenerate_fixtures.py: for each listed "
                "file, recorded its SHA-256/size and the sorted set of "
                "overlapping substrings matching [BHR][0-9][0-9A-Z]{3} "
                "(the shape of every blocked SKU), so token-set "
                "non-membership is equivalent to the original substring "
                "non-membership assertion."
            ),
            "licence": (
                "MIT, Copyright (c) 2024 teh-hippo. Only SKU identifiers "
                "and file hashes are recorded here; no upstream code or "
                "prose is copied. Licence text: "
                "custom_components/govee_connect/LICENSE.teh-hippo-MIT; "
                "see also NOTICE."
            ),
        },
        "files": files,
    }


def _render(payload: dict) -> str:
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def _without_extracted_on(payload: dict) -> dict:
    clone = json.loads(json.dumps(payload))
    clone.get("_provenance", {}).pop("extracted_on", None)
    return clone


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--coverage-details",
        type=pathlib.Path,
        required=True,
        help=f"path to the pinned {COVERAGE_SOURCE_NAME}",
    )
    parser.add_argument(
        "--hippo-dir",
        type=pathlib.Path,
        required=True,
        help=f"path to the pinned {HIPPO_REPO} snapshot at {HIPPO_COMMIT}",
    )
    parser.add_argument(
        "--extracted-on",
        default=datetime.date.today().isoformat(),
        help="extraction date recorded in provenance (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify tracked fixtures match a fresh extraction; write nothing",
    )
    args = parser.parse_args(argv)

    built = {
        COVERAGE_FIXTURE: build_coverage_fixture(
            args.coverage_details, args.extracted_on
        ),
        HIPPO_FIXTURE: build_hippo_fixture(args.hippo_dir, args.extracted_on),
    }
    if args.check:
        failed = False
        for path, payload in built.items():
            tracked = json.loads(path.read_text())
            if _without_extracted_on(tracked) != _without_extracted_on(payload):
                print(f"MISMATCH: {path} differs from fresh extraction")
                failed = True
            else:
                print(f"OK: {path.name} matches fresh extraction")
        return 1 if failed else 0
    for path, payload in built.items():
        path.write_text(_render(payload))
        print(f"wrote {path} ({path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
