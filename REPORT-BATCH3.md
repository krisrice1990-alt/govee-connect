# Batch 3 — Remaining Queue sweep + coverage builder fix

2026-12-13. Base: `~/workspace/govee-review/continue-54b5ca11/`
(head 54b5ca11, baseline verified here **1000/1000**). Work copy:
`~/workspace/govee-review/continue-children/batch3/`; base untouched.
Local only: no push/install/live HA/devices/Drive/version bump.
Avoided batch-1 SKUs (H1771/H1AB2/H705A/H607C) and batch-2/4
gateway/valve items. **Result: 1005 ran, 1005 passed, 0 skipped**
(+5 new tests in `tests/test_batch3_queue_v068.py`).
Headline counts unchanged: 179 evidenced-wired + 378 catalogue-basic
+ 19 no-live-local = 576 (+1 alias = 577). Count/matrix files
**not touched** (`docs/counts.json`, `docs/COVERAGE-MATRIX.md`
still say 1000 methods/54 files — parent regenerates on merge;
no test pins that number). Nothing is hardware proof; H613E only.

## Rows examined

All 665 Remaining-Queue rows by bucket (378 catalogue-basic,
97 no-registry, 65 plug/appliance, 62 explicit, 43 passive,
6 pure-grammar, 5 LAN-only, 5 gateway-leaf, 3 gateway,
1 disputed), cross-checked against this tree's registries, plus
targeted audits for evidenced-but-unwired controls:

- coordinator `async_set_*` with no entity caller (6 found; all
  legitimately internal/service-dispatched except the LAN manual
  entry gap below);
- explicit-profile anomalies (scene catalogue vs `supports_scenes`,
  music modes, segment counts — only H618C, whose catalogue SKU
  resolves via H617C; no gap);
- appliance features vs entity factories (all handled);
  plug entity keys vs switch setup (all handled);
- catalogue-basic uniformity (378 × H617A grammar, RGB only —
  batch-5 qualification stands; LAN CT/scenes/segments are a
  different transport already consumed per SKU by lan_coordinator);
- LAN discovery/config-flow reachability for recorded-table SKUs
  (gap found, fixed below);
- REVIEW_PARTIAL leftovers re-checked against REPORT-BLOCKED §5
  refusals (H5127 setters, H5089 wake/sleep/RGB, fan oscillation,
  heater-auto identity, H5086 power-warning, kettle/ice-maker
  sub-bytes): each still lacks its named serializer/readback/
  capture evidence in tree/uncle files. None re-done, none invented.

## Newly wired (actual code, not documentation)

**Manual LAN setup for recorded/past-F SKUs.**
`lan_config_flow._SKU_PATTERN` was `^H[0-9A-F]{4}$`, refusing
manual IP+model LAN entry for SKUs this tree already rows:
H618G (LAN-declaration-only), H619Z (explicit, LAN-declared), and
recorded develop-table rows R1630/R6871/R707A
(`const.BATCH4_LAN_ROUTED_SKUS`, capability-resolved by
`lan_capabilities.resolve_lan_capabilities` since fix-all — but
unreachable by manual setup; discovery was the only route).
All 665 scoped SKUs are a letter plus four alphanumerics, so the
pattern is now `^[A-Z][0-9A-Z]{4}$`. Safety unchanged: setup
still probes the address and refuses unless the answering device
reports the typed SKU (`lan_model_mismatch`), so widening the
shape cannot bind an entry to a different device. Malformed
input (`banana`, wrong length, embedded space/dash) still refused
before probing. Tests pin both directions. This is session/setup
wiring only — per-model LAN acceptance remains hardware-unverified,
and catalogue alone is not LAN proof for any other SKU.

## Coverage builder fix + snapshot regeneration

`docs/coverage-v0.6.8/build-device-coverage-v0.6.8.py` hardcoded
another checkout (`coverage-0.6.8/work/repo`, uncle dir, output
dir) and asserted the pre-queue shape (44 explicit + 396
catalogue, 664 rows), so it could not run here. Rewritten to:

- resolve repo/out from its own location (`--repo`/`--out`/
  `--carried-csv` overrides; `--check` drift detection, writes
  nothing);
- extract registries fresh from the tree it runs in: declared +
  unknown-identity-resolved light profiles
  (`const.device_profile`), appliance/plug/sensor registries,
  gateway/leaf sets, recorded LAN table, source-only boundaries;
  appliance-feature logic reimplemented from
  `appliance_coordinator.py` (now including H7121
  `indicator_light`, which the old builder missed);
- scope 665 rows (664 census + H713D supplemental Support.java:38),
  bucket counts exactly matching the Remaining Queue
  (378/62/65/43/1/3/5/6/5/97);
- carried-forward data labelled per row: product names (previous
  snapshot CSV) and installed-dependency LAN bits/segment counts
  (tracked hermetic fixture + previous snapshot text), because
  the census has no names and govee-local-api is not installed
  here. Recorded develop-table LAN rows labelled separately,
  not installed-dependency proof. Details JSON not regenerated
  (not in tree; 5.4 MB) — noted in READ-FIRST.

Snapshot regenerated (CSV + by-device MD + READ-FIRST header):
27 bucket changes vs the stale snapshot, all explained — 18
catalogue→explicit (the queue-pass profiles), 3 gateway +
5 leaf pure/ingest→implemented-review-blocked, B5178
no-registry→passive alias; H713D row added. `--check` is
drift-free after regeneration and pinned by test.

## Blocked, with exact missing evidence (not completed)

- Catalogue-basic 378 remainder: asset-listing only; no exact
  caller/serializer in tree/uncle files for CT/scenes/music/
  segments/readback per SKU. Unblocker: exact-SKU APK serializer
  trace or owner capture per family. Grammar-by-similarity refused.
- No-registry 97 (incl. 82 omitted): asset-only, LAN bits null,
  absent from hippo snapshot and pinned LAN table (prior triage
  re-verified against queue CSV). Leads stay leads: R16D0
  (Brady-Woods `spec/devices.yaml` row unread), H1162 accessory.
- LAN-only remainder: H1250 blocked (ignores LAN ptReal, zone
  path account/AWS only); H1310/H618G/H61D4/H7030 capability-
  resolved + now manually set-up-able, hardware acceptance open.
- Pure-grammar 6: gateway/valve/Matter — batch-2/4 territory,
  untouched here; H5901 valve fail-safe still unproven, never
  operated; H601F Matter-only, no Matter transport in tree.
- Partial controls: H5610 advertisement byte layout absent;
  H5129 motion/climate mapping unresolved (raw captures needed);
  H5196/H5199 register maps, H5210 parser, H1880 serializer,
  H5192/H5194 AWS-IoT transport, H5081 AWS-only — all as recorded
  in REPORT-QUEUE.md; no new evidence in uncle 5b22814 files
  changes any of these.
- Real-HA unmodified lifecycle + all hardware acceptance beyond
  H613E: still open (no Docker/Python ≥3.14.2 here).

## Files changed

Production: `custom_components/govee_connect/lan_config_flow.py`
(SKU pattern only). Builder/snapshot:
`docs/coverage-v0.6.8/build-device-coverage-v0.6.8.py` (rewritten),
`Govee-v0.6.8-Device-Coverage.csv`,
`Govee-v0.6.8-Device-by-Device-Coverage.md`,
`Govee-v0.6.8-Coverage-READ-FIRST.md` (header).
Tests: new `tests/test_batch3_queue_v068.py` (5).
This report + `batch3.patch`. No count/matrix files touched.
