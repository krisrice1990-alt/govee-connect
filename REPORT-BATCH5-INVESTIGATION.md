# Batch 5 — Uncle Investigation Implementation Report (2026-12-13)

Local only. No push, no install, no live Home Assistant, no Drive.
Base: `investigation-impl` copy (1145/1145) → this tree.
Result: **1171/1171 tests pass** (`python3 -m unittest discover -s tests`;
1145 base + 26 new). Nothing here is hardware-proven; proof does
not gate per user direction, and every new route is labelled
experimental / hardware-unproven where it surfaces.

## Provenance and licence

Evidence: uncle investigation READ-FIRST + Results MD + 665-row and
82-row CSVs; extracted packet in `investigation-evidence/`.
SHA-256 verified against `SHA256SUMS.json` for every file relied on:
`82-omitted-generated-routes-1.10.0.json`, `82-omitted-SKU-evidence.json`,
`community-generated-device-routes-1.10.0.json`, `protocol_reference.py`,
`test_protocol_reference.py` (reference packet: 23/23 offline tests pass,
run here). Community generated routes are MIT (Brady Woods,
govee-ble-local 1.10.0): licence shipped as
`custom_components/govee_connect/LICENSE.govee-ble-local-MIT` and
attributed in `NOTICE`. APK decompiles were used as private comparison
evidence; protocol facts are implemented in original code, no
proprietary Java copied. No frames were invented.

## 1. H5089 steady RGB — DONE

Trace: `NightLightFragment4Color` → `H5089OpManager.changeLightRgb` →
`ModeColor(rgb, 0)` + `LightRgbController`. Command 0x1B
(`BleProtocol.L`), sync-write pro 0x3A, read pro 0xAA, selector 5
(`LightSubCmd.c`), COLOR submode 13, RGB unswapped/unscaled, Kelvin
big-endian (0000 for steady RGB — the wake/sleep compound controllers'
little-endian Kelvin rule does not apply here).

- Write: `3A 1B 05 0D RR GG BB 00 00` + padding + XOR
  (red `3a1b050dff00000000…`, green `3a1b050d00ff000000…`).
  Optional LightModeInfo extra byte and big-endian Kelvin supported
  in the builder; no Kelvin range claimed, no CT mode exposed.
- Read: `AA 1B 05`; reply body `[5, submode, RGB, Kelvin BE]`.
  Scene/DIY submodes parse by name with no colour claimed; the
  switch body `[1, on, value]` never parses as colour.
- Wired: `plug_protocol` builders/parser/session state,
  `appliance_coordinator.async_set_plug_night_light_colour`
  (authenticated plug session, state only from `AA 1B 05` readback,
  colour read added to the H5089 poll), RGB light entity
  `GoveePlugNightLightColour` (on/off = night-light switch state;
  night-light value byte stays a number, not brightness),
  `Platform.LIGHT` added to appliance platforms (entity only for
  H5089). Refusal `H5089_NIGHT_LIGHT_COLOUR` and the source-only
  boundary removed; blocked record now names only the remaining
  wake/sleep unknown fields + Kelvin range/scene-DIY payloads.

## 2. H5127 raw parser distinctions — DONE

- Config triple is **unsigned** BE16 (`H5127ParseUtils.b`):
  parser, write builder, coordinator range and entity ranges fixed
  from signed -32768..32767 to raw 0..65535. Wire bytes unchanged;
  values >32767 now round-trip, negatives refuse.
- Target-exclusion range (`Controller4TeRange`) wired:
  read `AA 05 03`, write `33 05 03 00 01 <u16be> <u16be>`.
  Read-reply validity is `valid[2]==1` (`H5127ParseUtils.i`);
  0x24-notification validity is `valid[0]==1` (`H5127ParseUtils.g`);
  fields unsigned BE16 at `[3:5]`/`[5:7]`, otherwise `(False,-1,-1)`.
  The two forms are tested as non-interchangeable.
  The APK companion silently zeroes both fields on negative input;
  this builder refuses instead (recorded guard).
- Coordinator: refresh reads te-range; setter merges one field into
  a fresh read, refuses pre-write on invalid readback, verifies by
  readback; settings waiter now matches the echoed selector so a
  stale cmd-5 reply (config `[1]` vs te-range `[3]`) cannot satisfy
  the wrong exchange; 0x24 notifications update state during a
  settings session. Two raw number entities added (6 H5127 numbers).
  No units/semantics invented.

## 3. H5054 alert types — DONE (semantics; transport still blocked)

New pure module `h5054_alert.py` (re-exported from `gateway_blocked`
for existing callers): valid types exactly `Leaked` / `BatteryLow` /
`MsForceBind`; full `Msg`/`H5054Msg` shape parsed with
`isInvalidMsg` rules (type valid, deviceName/message non-empty);
legacy 4-field shape still parses with `alert_type=None`.
Classification is by `type` only — a "dry" message with
`type=Leaked` is a leak alert, a "Leaked" message with
`type=BatteryLow` is not. `leak_state` is always `None`: there is
no dry/recovery type and silence does not mean dry.
`h5054_alert_event()` maps typed pushes to event type + attributes
(provenance `cloud_push`) for a future evidenced transport.
No live entity: local RF/gateway acquisition and a push receiver
remain blocked exactly as recorded; H5054 stays no-live-local.

## 4. Omitted set — 33 exact rows, 30 wired

Registry: `omitted_investigation.py` (per-row goods type, family,
support tier, pacts, capabilities, Kelvin/brightness ranges, segment
geometry, encryption, by-pact/by-firmware overrides, partial notes).
Profiles are explicit `MODEL_PROFILES[...]` assignments in `const.py`
so the coverage generator counts them. All EXPERIMENTAL,
write-only optimistic acquisition (no status grammar claimed),
no scenes (no per-SKU catalogue), no music/effect/gradual.
Pact/firmware preservation in `device_profile`: known pact outside
the row restricts to power/brightness; by-pact Kelvin overrides
(R617G/H617G/R618D pact 1,2 → 2000–9000; R707B/R707C pact 3,1 →
1000–10000); R1401 firmware override (soft ≥ 1.00.15 →
1000–10000); model Kelvin overrides (R14A1 1000–10000,
R14C2 2000–6500). Whole-bulb Kelvin builder now uses the profile's
evidenced range (100 K table grid) instead of hardcoded 2700–6500.
BLE name pattern extended to R/B prefixes (known-model gate prevents
false positives); manifest matchers `Govee_R*`, `Govee_B708*` added.
Advertised-name form itself remains unproven; manual setup works
regardless.

| Group | SKUs | Wiring |
|---|---|---|
| bulblightv3 | R1501 R14C2 R14C0 R14A1 R14C1 R1401 R14B1 H14B1 | whole-bulb H600A RGB+CT; scenes not wired |
| rgbiclight | R617G H617G R618D | H617A, 15 seg, group 4, segment CT off |
| h1741 | **R1741 (modelled, not app-traced)** | H617A, 8 seg, group 3, segment CT off |
| h1162 | H1162 H1163 H1167 H1168 | simple-power appliance, power only |
| h6840 | R6842 | whole-bulb RGB; CT not enabled (0d_nocct) |
| h6609 | R6861 | H617A, 10 seg, segment CT on |
| pact_h6099 | R2A80 R2A81 | H617A static/segments; gradual + uneven groups recorded, not wired; no video/DreamView |
| h7080 | B7080 B7081 B7082 | H617A, 4/8/6 seg; scenes not wired |
| h7020 | H3010 H3011 H3012 H3013 | **power/brightness only** (no f_15_01 static form for goods411) |
| h707a | R707B R707C | H617A, 9/12 seg |
| h3700 | H3700 | H617A, 4 seg, Kelvin 1000–10000 |

Counts: **33 exact = 32 app-traced + 1 modelled (R1741);
30 wired = 29 app-traced + 1 modelled.**
Exact but not wired here (3), still visible/blocked:
R16D0 (R16D0/H5610 owning batch), H613G + H6192
(`secret_key_pairing`; light coordinator has no secret-key B1/B2
session — exact missing evidence recorded, overrides preserved).
**49 unmatched remain visible/blocked exactly** (list in
`omitted_investigation.OMITTED_UNMATCHED_49`; R1250 overlaps the
richer/H1250 batch, left to it). Still-blocked visible set:
52 = 49 + 3. Other batches' modules untouched except shared
registries (blocked_routes H5089/H5054/H1162 records, community
refusals, sensor boundary removal).

### Coverage counts (regenerated, not hand-edited)

`tools/generate_coverage_matrix.py` + device-coverage builder rerun:
evidenced-wired 183 → **213**, explicit light profiles 66 → **92**,
light profiles total 440 → **466**, appliances 57 → **61**
(simple-power 54 → 58), catalogue-basic 374 (unchanged),
no-live-local 19 (unchanged), known SKUs 576 → **606**,
tokens 577 → **607**. Arithmetic: 213 + 374 + 19 = 606.
Device-coverage buckets: EXPLICIT_BLE_LIGHT 92,
WIRED_PLUG_OR_APPLIANCE 69, NO_DEDICATED_LOCAL_REGISTRY 67,
drift-free `--check`.

## Tests

- New `tests/test_batch5_investigation.py` (24 tests): exact H5089
  frames/parser/refusals/entity wiring, H5127 unsigned triple +
  te-range frames/validity-offset distinction, H5054 type
  classification/event mapping, omitted counts/profiles/geometry/
  partial rows/pact+firmware overrides/name resolution.
- `tests/test_batchd_settings_v068.py`: te-range merge/readback and
  invalid-read pre-write refusal coordinator tests (+2).
- Existing expectations updated only where behaviour legitimately
  changed (counts, refusal/boundary removal, unsigned ranges,
  entity counts, still-blocked 82 → 52 with historical 82 retained,
  licence ledger, manifest matchers).
- Full suite: **1171/1171 OK**.

## Files changed (vs base copy)

Production: `__init__.py`, `apk_trace_protocol.py`,
`appliance_coordinator.py`, `appliance_family_protocol.py`,
`blocked_routes.py`, `community_family_protocol.py`, `const.py`,
`gateway_blocked.py`, `generated_protocol_adapter.py`, `light.py`,
`manifest.json`, `passive_sensor_coordinator.py`, `plug_protocol.py`,
`sensor_family_protocol.py`, `sensor_settings_entities.py`,
new `h5054_alert.py`, `omitted_investigation.py`,
`LICENSE.govee-ble-local-MIT`; `NOTICE`.
Docs/generated: `docs/COVERAGE-MATRIX.md`, `docs/counts.json`,
`docs/SUPPORT.md`, `docs/coverage-v0.6.8/` CSV+MD (regenerated),
`tools/generate_coverage_matrix.py` (derivation text).
Tests: new `test_batch5_investigation.py`; updated
`test_apk_semantics_fixes`, `test_apk_trace_protocol`,
`test_appliance_entities`, `test_appliance_family_protocol`,
`test_batch3_queue_v068`, `test_batchc_b8061b6`,
`test_batchd_settings_v068`, `test_blocked_routes_batch2_v068`,
`test_community_family`, `test_coverage_matrix`,
`test_gateway_blocked_v068`, `test_lifecycle_matrix`,
`test_omitted_triage_v068`, `test_partial_controls_v068`,
`test_plug_discovery_matter_card`, `test_reconciliation_v068`,
`test_sensors_scenes_repair`, `test_worker_e_partial_v068`.

## Remaining blocked (exact)

- H5089: wake/sleep unknown-field semantics, steady Kelvin range,
  scene/DIY submode payloads — needs capture.
- H5127: te-range/config units and safe limits untraced — raw only.
- H5054: local acquisition + push transport + dry/recovery source.
- Omitted: R16D0 (owning batch), H613G/H6192 (secret-key session),
  49 unmatched (no exact row), plus per-row partials above
  (scenes, H301x RGB/CT, R6842 CT, R2A80/81 gradual, H1162
  controller functions, status/music routes, R/B advertised names).
