# Batch 1 investigation implementation — R16D0 + H5610 (2026-12-13)

Local only. No push, no install, no live Home Assistant, no Drive
upload, no valve operation. Base tree `investigation-impl/`
(1145/1145 verified) copied to `investigation-children/batch1/`;
all work is in that tree. Proof/hardware verification did not gate
implementation; both routes are labelled honestly as not
hardware-verified and users report back.

## Done

### R16D0 — exact pact/grammar, profile/coordinator/entity acquisition

Evidence: Brady-Woods `govee-ble-local` **1.8.0** exact generated
row (`R16D0-exact-generated-spec.json`, sha256
`4d1a4d7413d0487612dce650359249a4ae706d4e9761a1c58c68464ddaf837b1`;
sdist sha256
`d93a6514fbc00a85b2464c10fbc4c01d6dc76da1373d10607db65b74d6889f59`),
cross-checked against 1.10.0 (`75a6eb80…`, release comparison
`eade986d…`). MIT, Copyright (c) 2026 Brady Woods — attribution in
`NOTICE`, licence at
`custom_components/govee_connect/LICENSE.brady-woods-MIT`.
33 relied evidence files were hash-verified against
`investigation-evidence/SHA256SUMS.json` (0 mismatches), including
the community source subset, Homebridge beta files and APK
`BcDeviceInfoParseUtil.java` / `BbqConstant.java` /
`BleBroadcastProcessor.java`. The packet's offline reference tests
for this batch (6 tests) were read then run: OK.

Implemented:

- New pure module `r16d0_protocol.py`: pinned row constants
  (straightfloorlamp, goods 69, pact (2,1) only, 7 segments, mask
  `0x7F`, group size 4, CCT 2700–6500 K, brightness 1–100 %),
  exact builders (power, brightness, static RGB, kelvin_tint CCT
  with the `rgb_white` slot, segment brightness, gradual, AA01
  heartbeat, AC status query `AC0302A5A3…`), AC burst assembler
  (app `AbsController4BleSingleSendMultiBack` semantics: in-order
  chunks only, one-packet form, bad `lastLen` fails, wrong
  command/sub ignored) and TLV stream parser (power, brightness,
  raw mode, gradual A3, colour groups A5; len ≥ 0x80 / overrun /
  empty power-brightness-gradual / unplaceable or short group
  fails the whole read; missing fields are never defaulted).
- `const.py`: own EXPERIMENTAL profile (app_traced qualification,
  not an H6076 alias, catalogue `ic=14` not used as segment count,
  no scenes/music/effects, segment brightness yes, segment CCT
  no, gradual boolean, firmware identity read). `device_profile`
  returns the full row **only** at positively advertised pact
  (2,1); unknown/wrong pact — including (1,1), which the app
  serves on a different path — gets a restricted profile (same
  geometry, firmware read only, no operations/capabilities).
  Bounded BLE name parsing (`Govee_R16D0_*`, `GVH_R16D0_*`,
  `R16D0_*`, `GVR16D0_*`, bare `R16D0`); substring never claims it.
  Removed from `WORKERD_OMITTED_STILL_BLOCKED` (82 → 81) and
  `WORKERD_OMITTED_LEADS`; Worker-C provenance updated.
- Coordinator acquisition: AC status read is the acquisition
  (colour groups + gradual, with power/brightness TLVs), AA01 is
  the power heartbeat; AA04/AA05/AA A5/AA A3 are never substituted
  in the query plan. Plaintext session forced (row encryption
  none, account lock false), no connect writes, firmware-only
  identity queries. Bulk-notification handling applies observed
  fields only (power/brightness expected-state checked, segment
  colours/brightness, gradual, uniform-segment whole colour;
  differing segments never invent a whole-device colour; mode
  TLV kept raw, no Kelvin invented from `gradual_14`).
- Packet gate: exact AC query allowed only on the full profile;
  restricted profile, brightness byte 0, segment CCT, mask outside
  the seven segments and hardware query all refused; segment
  brightness builder clamps to the row's 1–100 range.
- Manifest Bluetooth matchers for bounded R16D0 names. Manual
  model list picks R16D0 up from `MODEL_PROFILES` automatically.

Release choice: the **complete 1.8.0 row** is implemented.
1.10.0-only session semantics are deliberately **not** mixed in
and remain not implemented: sync-time connect read,
sleep/wake-with-colour forms, heartbeat re-read, `push_20`
brightness, stock colour page / segment-brightness tint gate.

Still blocked / not claimed:

- Exact R16D0 scene catalogue — scenes stay gated off; the H6076
  catalogue is not borrowed.
- Hardware acceptance (advertisement name/pact, AC burst, segment
  walk) — not gated, users report back.
- Gradual switch entity is created from the profile at platform
  setup; a manual entry created before any advertisement is heard
  starts restricted, so the switch appears only after a reload
  once pact (2,1) is known. Normal discovery hears the
  advertisement first.

### H5610 — exact beta + APK parser, advertisement acquisition, entities

Evidence: `@homebridge-plugins/homebridge-govee@11.41.1-beta.17`
(MIT, Copyright (c) Ben Potter; tarball sha256
`be81c28e5ced0ee78967a03cf7d8d9bd22f9c1887b4a0d9be9265682c505dc1d`,
gitHead `fe6b0ec2263e2d17829755c69a07210c127135c5`;
`decode.js` `7ad4d7a4…`, `validation.js` `7ba632cf…`,
`connection/ble.js` `5d76f7a8…`, `sensor-probe.js` `2f212033…`)
plus APK `pact_bbqnew/pact/BcDeviceInfoParseUtil.java:1387-1459`
and `BbqConstant.j0 = "0201050303561017ff"` (service UUID
`0x1056`, manufacturer AD carrying the 22-byte record).
Attribution in `NOTICE` (existing
`LICENSE.homebridge-govee-MIT`).

Implemented:

- New pure module `h5610_protocol.py`: exact 22-byte manufacturer
  record parser and HA advertisement parser (20-byte payload,
  company ID split out by HA; no company-ID value invented —
  identity is bounded name and/or the `0x1056` service UUID plus
  exact length/layout). Header valid byte < 1 → no update;
  pair index 3 → battery/unit/pact only, no probe update;
  rotating pairs 1–2/3–4/5–6; connected/alarm flags; current/
  high/low signed BE16/100 °C (wire stays Celsius when the
  display flag is Fahrenheit); `FFFF` unavailable; battery
  > 100 reported unknown, never clamped. Merge retains fresh
  other pairs, disconnected slots go unavailable immediately,
  stale pairs expire after 600 s, invalid-pair/header broadcasts
  never wipe retained probes.
- Wiring: `PASSIVE_H5610_SENSOR_MODELS` in `sensor_protocol.py`
  (bounded name guard — a bare `5610` substring never claims it),
  dispatch in `parse_passive_sensor_advertisement`, rotating-pair
  merge in `passive_sensor_coordinator.py`, sensor-gap boundary
  removed from `sensor_family_protocol.py` (H5196/H5199 etc. stay
  gap-refused), config-flow discovery by bounded name and by
  `0x1056` service UUID, manifest matchers (service UUID,
  `GVH5610*`, `H5610_*`). Manual model list picks H5610 up from
  `PASSIVE_SENSOR_MODELS` automatically. Passive scanning (no
  scan-response-only evidence).
- Entities: probe 1–6 temperature, high-alarm and low-alarm
  sensors (diagnostic), base battery sensor; probe 1–6 connected
  and alarm binary sensors. All six slots created up front
  (H5055 pattern), unavailable until reported connected/fresh.
  Stable unique IDs (`…_h5610_probe_<n>_temperature/_high_alarm/
  _low_alarm`, `…_h5610_battery`, `…_h5610_probe_<n>_connected/
  _alarm`). Experimental / not-hardware-proven attributes with
  evidence and display-unit flag.

Still blocked / not claimed: hardware acceptance only.
Advertisement-only — no GATT, cloud or control route is claimed;
meat-probe modules were not touched (`meat.probes_for_sku("H5610")`
still refuses, pinned by existing tests).

## Registries, counts, docs

- `blocked_routes.py`: R16D0 and H5610 records updated to
  `completed=True` with remaining limits named (scene catalogue +
  1.10.0 semantics + hardware acceptance for R16D0; hardware
  acceptance for H5610). All other records unchanged.
- Counts regenerated (`tools/generate_coverage_matrix.py`, with
  R16D0/H5610 provenance rows): evidenced-wired **183 → 185**,
  catalogue-basic 374, no-live-local **19 → 18**, known SKUs
  **576 → 577** (R16D0 newly counted; H5610 moved buckets),
  tokens 577 → 578, explicit light profiles 66 → 67
  (EXPERIMENTAL 28 → 29), light profiles total 440 → 441,
  passive sensors 46 → 47 (live 44 → 45), sensor-gap models
  19 → 18, omitted still-blocked 82 → 81.
  `docs/COVERAGE-MATRIX.md` + `docs/counts.json` regenerated;
  coverage snapshot regenerated
  (`docs/coverage-v0.6.8/build-device-coverage-v0.6.8.py`:
  explicit 67, wired passive 44, no-registry 95, drift-free).
  Coordinator may regenerate matrix/counts at merge.
- `docs/SUPPORT.md` counts + H5610/R16D0 rows;
  `docs/EVIDENCE-LEDGER.md` and `docs/LOCAL-SUPPORT-INVENTORY.md`
  H5610/R16D0 rows. Dated historical ledgers
  (`PARITY-LEDGER-v0.6.8.md`, README headline) left as snapshots.

## Tests

- New `tests/test_batch1_investigation_r16d0_h5610.py`: **24 tests**
  (profile/pact gate, bounded names, exact frames vs adapter
  builders, builder bounds, packet gate, AC burst assembly/TLV
  failures, H5610 all-pairs/HA-payload/refusals/merge-expiry,
  discovery/gap removal, entity wiring, registry/NOTICE pins).
- Existing stale-pin tests updated only where Batch 1 wiring
  changed the premise (counts, gap set, completed records,
  omitted set, licence ledger); unrelated blocked assertions
  preserved.
- Full suite in batch tree: `python3 -m unittest discover -s tests`
  → **Ran 1169 tests, OK** (1145 base + 24 new, 0 failures,
  0 errors, 0 skipped reported).

## Files changed

New: `custom_components/govee_connect/r16d0_protocol.py`,
`custom_components/govee_connect/h5610_protocol.py`,
`custom_components/govee_connect/LICENSE.brady-woods-MIT`,
`tests/test_batch1_investigation_r16d0_h5610.py`,
`REPORT-BATCH1-INVESTIGATION.md`.

Production: `NOTICE`, `binary_sensor.py`, `blocked_routes.py`,
`config_flow.py`, `const.py`, `coordinator.py`,
`coordinator_base.py`, `coordinator_notifications.py`,
`generated_protocol_adapter.py`, `manifest.json`,
`passive_sensor_coordinator.py`, `sensor.py`,
`sensor_family_protocol.py` (H5610 boundary removal only),
`sensor_protocol.py` (all under
`custom_components/govee_connect/` except `NOTICE`).

Docs/tools: `docs/COVERAGE-MATRIX.md`, `docs/counts.json`,
`docs/SUPPORT.md`, `docs/EVIDENCE-LEDGER.md`,
`docs/LOCAL-SUPPORT-INVENTORY.md`,
`docs/coverage-v0.6.8/Govee-v0.6.8-Device-Coverage.csv`,
`docs/coverage-v0.6.8/Govee-v0.6.8-Device-by-Device-Coverage.md`,
`tools/generate_coverage_matrix.py`.

Tests updated: `test_apk_semantics_fixes.py`,
`test_batch3_queue_v068.py`, `test_batcha_final_v068.py`,
`test_batcha_meat_motion_v068.py`,
`test_batchb_b8061b6_gateway_probe_v068.py`,
`test_batchc_b8061b6.py`, `test_blocked_routes_batch2_v068.py`,
`test_blocked_routes_batchb_v068.py`,
`test_blocked_routes_workerc_v068.py`, `test_coverage_matrix.py`,
`test_exact_routes_v068.py`, `test_gateway_acquisition_v068.py`,
`test_lifecycle_matrix.py`, `test_omitted_triage_v068.py`,
`test_reconciliation_v068.py`, `test_sensor_gap_boundaries.py`,
`test_sensors_scenes_repair.py`.

Not touched: meat-probe, H1250/H1880, gateway/H5901,
H5089/H5127/H5054 modules.

## Merge-conflict risks

- `sensor_family_protocol.py`: minimal H5610 boundary deletion —
  the meat-probe batch may edit the same registry area.
- Shared registries/docs/counts/matrix/coverage snapshot and the
  stale-pin test files above: other batches completing SKUs will
  move the same counts; regenerate matrix/counts/snapshot at
  merge and re-pin.
- `community_family_protocol.REFUSALS` still refuses H5610 (left
  untouched as another area's registry; the refusal now only
  covers non-advertisement routes and should be reconciled at
  merge).
- `const.py` Worker-C/omitted registries and `blocked_routes.py`
  records for these two SKUs are Batch 1's to win.
