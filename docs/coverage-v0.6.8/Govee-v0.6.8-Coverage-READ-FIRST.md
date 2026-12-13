# Device coverage handoff — read first (v0.6.8)

Prepared December 13, 2026, against v0.6.8 commit `3c62cae0e399af7f45f53b7935a1003e6dbaa097`
(manifest 0.6.8); regenerated December 13, 2026 (batch 3) against the
54b5ca11 tree plus batch-3 changes. The builder now runs against the tree
it lives in (no hardcoded checkout paths; `--check` reports drift).
Scope is 665 rows: the 664-SKU APK census plus H713D (supplemental APK
Support class). Product names and installed-dependency LAN bits/segment
counts are carried forward and labelled per row; registries, profiles,
buckets and recorded develop-table LAN rows are extracted fresh.
It supplements the full independent review, not a new integration release.

## Files

- **Govee-v0.6.8-Device-Coverage.csv** — filterable device-by-device work list, 665 rows (664 census SKUs + H713D).
- **Govee-v0.6.8-Device-by-Device-Coverage.md** — readable version with a separate section for every SKU.
- **Govee-v0.6.8-Device-Coverage-Details.json** — not in this tree (5.4 MB, rejected on upload); the batch-3 builder does not regenerate it. LAN bits survive in the tracked hermetic fixture `tests/fixtures/coverage_details_v068_lan_dependency.json`.
- **build-device-coverage-v0.6.8.py** — the adapted generator used for this set (registry extraction, carried-data verification, stale-cell corrections).
- **REPORT-2026-12-13.md** — method, verification counts, and what is still stale or blocked.
- **Govee-v0.6.6-Coverage-READ-FIRST.md** (v0.6.6 set, in the For Uncle folder) — superseded by this file for R1/R2/R3 and LAN-defect status; its steps 2–6 remain the work list.

## Method — reconciled regeneration, not a fresh raw-APK re-export

The generator (`build-device-coverage-v0.6.8.py`) re-runs the v0.6.6 builder's
logic against the v0.6.8 tree, with each input either freshly extracted or
carried-forward-and-verified:

- **Freshly extracted from the v0.6.8 repo:** APK census from
  `docs/APK-SCOPE-INVENTORY.csv` (664 rows; SKU set and per-version asset
  lists verified identical to the v0.6.6 export, 0 mismatches); light-profile
  membership and support quality (AST-parse of `const.py`, same technique as
  the repo's own `tests/test_coverage_matrix.py`); appliance/plug/passive-sensor
  sets; appliance families, features and modes (reimplemented from
  `appliance_coordinator.py` over the fresh family table); plug capabilities;
  `SOURCE_ONLY_BOUNDARIES` (fresh — this picks up the H5901 `water_timer`
  boundary added in v0.6.7/0.6.8).
- **Carried from the v0.6.6 export, verified:** product names (the census
  file has none); declared/resolved light profiles (const.py is comment-only
  between v0.6.6 and v0.6.8, verified by git diff; AST membership and quality
  match the carried profiles for all 440); per-SKU LAN feature bits
  (`govee-local-api` is not installed in this sandbox and is unchanged:
  manifest `>=3.1.0`, 3.3.1 is what HA 2026.12 installs).
- **Still needs a fresh raw-APK re-export:** product names and per-version
  asset file lists re-derived from the raw APK asset JSONs. The raw asset
  trees (`/evidence/...`) are not in this sandbox. The census file in the
  repo is the reviewer's asset census; a re-export from the raw assets
  would confirm names/files rather than carrying them.

## What is known exactly, and what is not

Same boundaries as v0.6.6: the list joins actual imported production
registries to the finite supplied APK asset census. It records code-present
functionality, declared LAN support, revision gates, specific known missing
work and verification limits. It does NOT pretend an unknown device has a
known protocol or that every declared capability has been physically proven.

For revision-sensitive lights, the readable rows use the conservative
`device_profile` result with unknown identity; the JSON also preserves the
broader declared profile. There is no per-SKU cloud-account response in this
work. Cloud fields therefore explicitly say conditional/unknown.

## Non-overlapping implementation buckets (unchanged from v0.6.6)

| Bucket | SKUs | Meaning |
|---|---:|---|
| CATALOGUE_BASIC_BLE | 396 | Generic basic light code assigned by catalogue, without per-SKU acceptance proof |
| EXPLICIT_BLE_LIGHT | 44 | Explicit light profile exists, subject to individual flags, revision gates and verification |
| WIRED_PLUG_OR_APPLIANCE | 64 | Runtime appliance/plug path exists; capabilities and limitations differ per row |
| WIRED_PASSIVE_SENSOR | 42 | Live advertisement decoding/entity path exists for a subset of device functions |
| PARSER_INGEST_ONLY | 2 | H5109/H5310: parser/entity ingest does not establish live acquisition |
| DISPUTED_SENSOR_MAPPING | 1 | H5129: diagnostic climate interpretation is not proven motion support |
| PURE_GRAMMAR_ONLY | 12 | Pure helpers/evidence exist, no complete dedicated BLE runtime path |
| LAN_DECLARATION_ONLY | 5 | No dedicated BLE path found; dependency declares a LAN SKU, not verified execution |
| NO_DEDICATED_LOCAL_REGISTRY | 98 | No dedicated BLE registry or explicit LAN dependency row matched; investigate actual APK route |
| **Total** | **664** | Inventory partition only, NOT a supported-device total |

Known universe reconciles as 153 evidenced-wired live + 396 catalogue-basic +
27 no-live-local = 576 known SKUs (+ B5178 alias token = 577 tokens). Of the
664 census rows, 574 are in the known universe; 89 have no known-universe SKU
and B5178 is the alias token of known H5178; 2 known SKUs (H5178, H713D) have
no census row. Hardware-verified remains H613E only.

## What changed vs v0.6.6 — read this before using the old set

- **V066-R1 FIXED in code (268 LAN rows):** LAN binding/raw-send goes via
  `lan_controller_compat.py`; no direct `._transports` dereference in
  `lan_coordinator.py`. The old defect warnings are gone. A fresh unmodified
  real-HA lifecycle re-run is still outstanding as execution proof.
- **V066-R2 FIXED in code (H7161, H7162):** explicit voice volume/code zero
  is preserved by `appliance_coordinator.py`.
- **V066-R3 FIXED in code (H5058):** offline battery parser keeps
  `valid[10] & 0x7F`. H5058's blocker is now only live gateway acquisition.
- **H6022 / H5089 lines corrected:** "LAN execution blocked by V066-R1"
  and "stale support docs" are replaced with the fixed/reconciled status.
- **H5901 gains a `water_timer` acquisition boundary** (pure valve grammar;
  live session still absent). No other registry membership changed; bucket
  counts are identical to v0.6.6.
- Only the `remaining_work` column changed (273 rows). Every other column is
  byte-identical to the v0.6.6 CSV.

## What the next AI should finish

1. Rerun the unmodified real-HA lifecycle script, not only unit fixtures
   (R1's remaining execution proof; R2/R3 are code-fixed).
2. Use each row's `remaining_work`, code references and exact APK membership.
   Port shared protocol families/dependencies in batches; do not redo
   capabilities already wired in v0.6.8.
3. For basic-only or no-registry devices, establish the exact applicable APK
   caller/serializer and actual transport. Missing evidence is explicitly
   unknown, not permission to guess frames or claim local radio capability.
   A product may be gateway/RF/cloud-only in the available evidence.
4. Finish live acquisition where only parsers/builders exist, especially
   gateway/sub-device families. Retain water-valve/heater safety and
   command-uncertainty guards. Do not operate household devices without
   authorization.
5. Build/extend the capability-by-capability parity ledger as exact APK
   callers are traced (see `docs/PARITY-LEDGER-v0.6.8.md` in the repo).
   Keep physical verification separate from implementation status.
6. Remain within the supplied APK scope. H1880 is in 7.6.21 assets; H5210 is
   in 7.7.10 resources. B5023 has no established supplied-APK membership
   and is excluded absent an exact reference. Phone-only processing/UI/social/
   editor features are excluded; device-executed features are not.

## Validation and boundaries

Export checked for 664 rows, 664 unique SKUs, exact equality with the repo
APK census, matching JSON rows (every JSON `row` equals its CSV row), and
counts.json arithmetic (153 + 396 + 27 = 576). Spot-checked H613E, H5089,
H60B0, H5210, H1880, H5129, H5109, H6046, H5058, H7161 and H6022. Full repo
suite on the base commit: 764 ran, 764 passed. Generated code was not
deployed. Integration tracked source remains unchanged (work tree clean).

These are pinned snapshots. Regenerate/reconcile after fixes rather than
silently treating these v0.6.8 defects and gaps as current forever.
