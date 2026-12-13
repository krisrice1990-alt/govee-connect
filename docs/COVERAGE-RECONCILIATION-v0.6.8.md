# Coverage reconciliation — v0.6.6 uncle-folder set vs v0.6.8 head

Date: 2026-12-13. Base: v0.6.8 commit `3576df3a9e499c1733fcf3860cfa795c09926300`.
Source reconciled: For Uncle folder `Govee-v0.6.6-Coverage-READ-FIRST.md`
+ `Govee-v0.6.6-Device-Coverage.csv` (664 rows), pinned to v0.6.6 commit `917d2fe`.
Repo cross-check: `docs/counts.json`, `docs/COVERAGE-MATRIX.md`
(generated, pinned by `tests/test_coverage_matrix.py`), `docs/SUPPORT.md`.

## Headline: bucket counts are unchanged; the R1/R2/R3 text is stale

The v0.6.6 CSV bucket partition, independently recounted from the CSV:

| Bucket | v0.6.6 CSV | v0.6.8 |
|---|---:|---:|
| CATALOGUE_BASIC_BLE | 396 | 396 catalogue-derived basic lights (`counts.json`) |
| EXPLICIT_BLE_LIGHT | 44 | 44 explicit light profiles |
| WIRED_PLUG_OR_APPLIANCE | 64 | 57 appliances + 8 plugs = 65 wired rows in counts.json (see note) |
| WIRED_PASSIVE_SENSOR | 42 | 44 live passive sensors (registered 46 − parser-only pool 2) |
| PURE_GRAMMAR_ONLY | 12 | 12 (unchanged in kind; see below) |
| LAN_DECLARATION_ONLY | 5 | 5 |
| NO_DEDICATED_LOCAL_REGISTRY | 98 | 98 in CSV partition; 27 of the known universe have no live local path |
| PARSER_INGEST_ONLY | 2 | 2 (H5109/H5310) |
| DISPUTED_SENSOR_MAPPING | 1 | 1 (H5129) |
| **Total APK inventory** | **664** | **664 union (655 in 7.6.21, 662 in 7.7.10)** |

Note on the wired rows: the CSV's 64 `WIRED_PLUG_OR_APPLIANCE` rows and
`counts.json`'s 57 appliances + 8 plugs = 65 differ by classification, not
by devices — the counts.json split counts ice makers inside appliances and
counts plugs separately. Known SKUs reconcile exactly:
153 evidenced-wired live + 396 catalogue-basic + 27 no-live-local = 576
known SKUs; + B5178 alias token = 577 tokens. 664 − 576 = 88 APK SKUs
remain outside the known universe (mostly unnamed R* retail variants).

**664 is an inventory partition, not a supported-device total.**
Hardware-verified remains 1 model only: H613E (RGB + 5000 K).

## What is stale in the v0.6.6 set after v0.6.8 (do not treat as current)

- **268 CSV rows** carry `V066-R1` in remaining-work/code-evidence text
  (every relevant LAN row). R1 is fixed in code at v0.6.8:
  `lan_controller_compat.py` + `lan_coordinator.py` `_send_raw` via the
  compat adapter, no direct `._transports` dereference in
  `lan_coordinator.py`. Those 268 warnings are stale.
- **2 rows** mention H7161/voice (V066-R2). R2 is fixed in code at v0.6.8:
  `appliance_coordinator.py` preserves explicit voice volume/code zero.
- **1 row (H5058)** says to fix V066-R3 before integration. R3 is fixed
  in code at v0.6.8: `apk_trace_protocol.py`
  `parse_h5058_report_add_valid_bytes` keeps `valid[10] & 0x7F`
  regardless of online status. The H5058 row's blocker is therefore
  only the still-missing live gateway session/acquisition, not the
  battery parser.
- The READ-FIRST step-1 instruction ("repair R1–R3") is spent.
  Steps 2–6 remain the work list; see `docs/PARITY-LEDGER-v0.6.8.md`
  and the report at `REPORT-2026-12-13.md`.

## What is NOT reconciled away

- No new dedicated SKU registry expansion was found between `917d2fe`
  and `3576df3` (32 files changed in that range; production changes
  were the R1–R3 fixes, LAN compat, routing-override polling, and
  H5901 source-only boundary registration). Bucket counts therefore
  stand as above.
- R4 (stale/inconsistent support claims) is reconciled in v0.6.7/0.6.8
  docs: README 0.6.7 paragraph, `docs/SUPPORT.md` (H5089 wired
  total/night/child-lock; H60B0 onboard music preset select; H1880
  in census, B5023 excluded), `plug_protocol.py` (H5089 night light
  is a working extra), `cloud_api.py` (H60B0 0x13 preset grammar
  wired over BLE, not a cloud capability). Remaining honest
  "untraced" wording in code is for genuinely unproven items
  (gateway sno enumeration reply layout, H5081, meat probes,
  H5129 motion layout) — see the parity ledger.
- The v0.6.6 CSV itself is a pinned snapshot and was not rewritten
  here; regenerate it from v0.6.8 rather than editing its R1/R2/R3
  cells by hand.
