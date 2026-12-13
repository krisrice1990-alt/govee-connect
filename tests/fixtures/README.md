# Hermetic evidence fixtures

Tracked, pinned evidence for the static-evidence tests in
`tests/test_omitted_triage_v068.py`, added 2026-12-13 for review
finding N1: those tests previously opened private, untracked files
under `inputs/` (and were skipped when the files were absent), so a
clean checkout could not run them. The fixtures below are compact,
independently derived extracts of the pinned sources — not copies of
the production constants under test, and not manufactured oracles.
Each fixture carries its own `_provenance` block (source, SHA-256,
extraction method and date); `regenerate_fixtures.py` in this
directory re-derives both fixtures from the pinned originals and can
verify the tracked copies with `--check`.

## `coverage_details_v068_lan_dependency.json` (~13 KB)

Extract of `Govee-v0.6.8-Device-Coverage-Details.json`
(SHA-256 `31821be0d44e63a292979e2fcad60262d8924a76017349a37cff94734adf9cef`,
4,722,769 bytes, pinned coverage version v0.6.8). For **every** SKU
in the source (665 SKUs, not just the 82 under test) it records the
single field the test asserts on, `lan_dependency_features`
(int or null): 268 non-null, 397 null. Keeping all 665 rows means
the fixture cannot be an all-null stub tailored to the assertion.
The full source JSON is deliberately not shipped.

## `hippo_7a9b07a_sku_tokens.json` (~3 KB)

Evidence manifest for the pinned teh-hippo snapshot
(`teh-hippo/ha-govee-led-ble` @ `7a9b07a`). For each of the two
source files the original test searched —
`custom_components/ha_govee_led_ble/const.py`
(SHA-256 `389d49d87511079e2deb77cc81858fbac4c3c894f696562d48174b1c85693ec5`)
and `README.md`
(SHA-256 `e4f7de038fd1817e13504bb2bfc5d6d1910edc78ac48cccacf8b03b92c17e000`) —
it records the file's SHA-256/size and the sorted set of SKU-shaped
tokens actually present (48 per file). A token is any possibly
overlapping substring matching `[BHR][0-9][0-9A-Z]{3}`, the shape of
every blocked SKU, so "blocked SKU not in the token set" is exactly
equivalent to the original "blocked SKU is not a substring of the
file" assertion, including occurrences embedded in longer
identifiers.

Licence: teh-hippo/ha-govee-led-ble is MIT-licensed
(Copyright (c) 2024 teh-hippo). Only SKU identifiers and file hashes
are recorded here; no upstream code or prose is copied. The licence
text is already in this repo at
`custom_components/govee_connect/LICENSE.teh-hippo-MIT` and credited
in `NOTICE`, so no new licence file or NOTICE entry is needed for
these identifiers/hashes.

## Regenerating / verifying

```sh
python3 tests/fixtures/regenerate_fixtures.py \
    --coverage-details /path/to/Govee-v0.6.8-Device-Coverage-Details.json \
    --hippo-dir /path/to/hippo-7a9b07a \
    --extracted-on 2026-12-13          # byte-identical regeneration
# or verify the tracked fixtures against the pinned originals:
python3 tests/fixtures/regenerate_fixtures.py \
    --coverage-details /path/to/Govee-v0.6.8-Device-Coverage-Details.json \
    --hippo-dir /path/to/hippo-7a9b07a --check
```

If a pinned source is ever updated, regenerate the fixture in the
same change and update the pinned hashes/counts asserted in
`tests/test_omitted_triage_v068.py` — do not hand-edit fixture rows.
