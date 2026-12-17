# Batch A — F1/F2 white-temperature validation fix (Govee Connect v0.7.4)

Base: `~/workspace/govee-review/v074-fix/` (head e56d4a24, manifest 0.7.4,
baseline suite 1453 tests OK, verified locally before editing).
Work dir: `~/workspace/govee-review/v074-batchA/` (copy of base).
No push, no release, no install, no live HA/device operation.

## Evidence trail

Review: `uncle-2026-12-16/Govee-Connect-v0.7.4-Full-Review-2026-12-16.md`
F1/F2 + "Required closure" item 1. Evidence bundle:
`Kelvin-production-validation.csv` (40 profiles x 6 temperatures = 240 rows,
7 production-validator rejections: H613E 2700/3000/4000/5000/6500 companion,
H613E 5001 and H601C 5001 grid rule), `review_sweep_074.py`,
`review_h613_actual_ha.py`, `h613-actual-ha.log`
(`PRODUCTION_KELVIN_GRID_REJECTED`/`OFFGRID_REJECTED` H613E pact10/1,
scenes/RGB/brightness pass), `h613-original-offgrid-failure.log`
(traceback: entity `async_turn_on(color_temp_kelvin=5001)` -> local router
-> `light._validate_basic_request` -> `require_profile_packet` ->
`parse_static_write` grid rule). Queue/coverage CSVs carry the same
INSTALL BLOCKER text on the H613E row and the 5001 K note on H601C;
no other SKU row claims this defect.

Root cause, traced in production code:

- Builder was already correct. `_build_whole_bulb_static_colour`
  (generated_protocol_adapter.py) emits, per exact profile: H613E
  (`legacy_0d_arbitrary_kelvin`, 2000-9000 K, 1 K step) the APK curve
  companion from `h613e_protocol.kelvin_companion_rgb`; H601C
  (`arbitrary_kelvin_zero_companion`, 2700-6500 K, 1 K step) the table
  companion on-grid and zero off-grid; H600A/H6093 (100 K step) the
  table companion. The H613E outbound transforms (percent pact 10/1,
  10/2; register 6-254 sentinel; register 20-254 ordinary) re-apply
  the same curve companion, so pre/post-transform CT frames agree.
- F1: `require_profile_packet` compared the companion against the
  H600A `_TABLE_KELVIN_RGB` unconditionally for whole-bulb grammars.
  H613E shares the H600A grammar, so its correct curve companion
  (e.g. 5000 K: curve (255,228,206) vs table (255,231,204)) failed.
- F2: `parse_static_write` (light_commands.py) applied
  `(kelvin - 2700) % 100` unconditionally for whole-bulb grammars,
  rejecting the advertised arbitrary-Kelvin profiles at 5001 K.
  `require_profile_packet` calls `parse_static_write` first, and the
  coordinator gate (`_async_write_packet`) and entity pre-validation
  (`_validate_basic_request`) both call `require_profile_packet`, so
  no white frame reached GATT.
- Sibling inconsistency found in audit: `light_commands.kelvin_companion_rgb`
  returned the curve companion for H601C off-grid, contradicting the
  wire policy (zero). APK evidence: `Bytes.A` (7.6.21 classes11,
  `base2light/pact/newdetail/config/fuc/color/Bytes.java`) writes
  0x0D + direct white + Kelvin BE16 and fills the companion only when
  `Constant.getTemColorByKelvin(i)[0] == 1` (table hit), leaving zero
  otherwise. H613E curve policy is documented in `h613e_protocol.py`
  (legacy Bk, SkuH613E extends SkuH6138) and its transform.

## Patch (2 production files, narrowly gated)

`custom_components/govee_connect/generated_protocol_adapter.py`

- New `whole_bulb_kelvin_companion(kelvin, profile)`: single source of
  truth for the expected companion, keyed to the exact selected
  profile — curve for `legacy_0d_arbitrary_kelvin` (H613E only),
  table-or-zero otherwise, zero for Kelvin 0 (RGB frame).
- `require_profile_packet` now compares against that per-profile
  companion instead of the unconditional H600A table. Validation is
  not dropped or weakened: wrong companion still rejected for every
  policy (see negative tests). Error message now names the profile
  (`profile.name`) instead of the shared grammar, which mislabelled
  H613E failures as H600A.
- Builder `_build_whole_bulb_static_colour` uses the same helper;
  emitted bytes are unchanged (verified against pre-existing exact
  fixtures and the sweep).

`custom_components/govee_connect/light_commands.py`

- `parse_static_write`: the 100 K grid rule now binds only
  table-companion profiles; arbitrary-Kelvin profiles
  (`legacy_0d_arbitrary_kelvin` / `arbitrary_kelvin_zero_companion`,
  each exactly one SKU: H613E / H601C) parse any integer Kelvin.
  Range and companion remain enforced by `require_profile_packet`
  against the exact profile; direct-white RGB requirement unchanged.
- `kelvin_companion_rgb`: H601C policy now returns table on-grid /
  zero off-grid, matching the wire (was curve off-grid).

No profile, entity ID, unique ID, manifest, or advertised
range/step changes. No companion stripping, no validation removal,
no generalized scaling.

## Intentional behaviour changes (complete list)

1. H613E white temperature (2000-9000 K, any integer) now passes
   entity validation, the coordinator gate, and reaches GATT.
   Final frames verified byte-exact against the APK curve, e.g.
   5000 K `33050dffffff1388ffe4ce00000000000000008a`,
   5001 K `33050dffffff1389ffe4ce00000000000000008b`,
   2700 K `...0a8cffa757...`, 9000 K `...2328d2dfff...`.
2. H601C arbitrary Kelvin (2700-6500 K) now passes downstream;
   off-grid companion stays zero, on-grid stays table.
3. `kelvin_companion_rgb(5001, H601C)` returns `(0,0,0)` (was curve
   `(255,228,205)`), aligning optimistic/readback comparison with
   the wire companion. H601C-only, off-grid only.
4. Companion-mismatch error message names the profile instead of
   the shared grammar (text only).

Everything else is preserved: RGB packets byte-identical
(H613E red `33050dff000000000000000000000000000000c4`), table-profile
white unchanged, H600A/H6093 off-grid requests still normalize to
the advertised 100 K step, non-CT siblings (H613A/B/D etc.) still
reject Kelvin frames.

## Sibling audit

- Whole-bulb grammars (H600A/H601C): 24 profiles at pact 10/1 audited
  (builder -> gate). Only H600A, H601C, H6093, H613E advertise colour
  temperature; all other 20 reject CT at the builder and a hand-built
  Kelvin frame is rejected by the gate (tested for H613A). RGB
  accepted exactly where `supports_rgb`.
- Other companion/grid patterns left untouched and sweep-verified:
  H6181 grammar (table companion + grid in parser; H6138/H6139/
  H6159/H6182, 100 K step), speculative grammars (builder grid
  check), ceiling zone frames (H1252), H60B0 native CT, H6179,
  H6046/H6099/H6199 mode grammars, H617A-family segment grammars.
- Coordinator consumers of `parse_static_write` (expectations,
  optimistic state, segment state) now receive the parsed arbitrary
  Kelvin instead of an exception; the write gate validates before
  parsing in `_async_write_packet`, so malformed frames still never
  reach optimistic state or GATT. The gate validates the
  pre-transform packet; H613E CT transform is identity on the frame
  (asserted for all four pact branches), so final GATT bytes are the
  validated bytes.

## Tests

New: `tests/test_white_temp_validation_v074.py` (14 tests, no
existing test deleted or weakened).

- Actual entity -> local-only router -> real
  `GoveeBLECoordinator.send_command`/`_async_write_packet` (gate +
  transform) -> recording GATT transport, H613E pact 10/1:
  5000 K and 5001 K byte-exact vs independently restated APK curve;
  boundaries/non-grid 2000/2001/2700/6499/6500/8999/9000;
  white -> RGB -> white; scene selector -> white; all four pact
  transform branches keep the curve companion.
- H601C routed: 5001 K zero companion, 5000 K table companion,
  then RGB.
- Advertised-temperature sweep: 40 profiles x 6 temperatures
  (2700/3000/4000/5000/5001/6500) = 240 cases, builder ->
  `require_profile_packet` -> `parse_static_write` -> outbound
  transform: zero downstream failures (review baseline: 7).
- Negative: wrong companion per policy (table-for-H613E,
  curve-for-H601C off-grid, zero-for-H601C on-grid,
  curve-for-table-profile), table-profile off-grid frame,
  out-of-range Kelvin per profile, bad XOR, non-white direct RGB,
  truncated/empty frames, Kelvin frame on non-CT sibling H613A.

Harness note: the offline suite has no HA/bleak/cryptography; the
test stubs only those third-party surfaces additively and loads
`coordinator*.py` with lazy annotations (HA Python 3.14 semantics
on suite Python 3.12). Production entity/router/coordinator/
serializers/gate/transform are the real code; only the GATT
transport records. This is not a physical-device or real-HA-image
claim — rerunning the review's real-HA probe
(`review_h613_actual_ha.py`) in the HA container is still
recommended before any install decision.

## Results

- Baseline (base copy, before edits): 1453 tests, OK.
- New tests against pre-fix production files (revert check):
  14 run, FAILED (3 failures, 16 subtest errors) — routed white
  rejected, sweep shows the review's 7 downstream failures.
- New tests after fix: 14 run, OK.
- Full suite after fix: **1467 tests, OK** (1453 + 14 new).
- Changed files vs base (`diff -rq`, excluding `.git`/`__pycache__`):
  `generated_protocol_adapter.py`, `light_commands.py`,
  new `tests/test_white_temp_validation_v074.py`, this report.

## Out of scope / unchanged

F3 state readback, F4 RSSI freshness, F5 connection diagnostics,
F6 remaining effects, test-infrastructure namespace/lifecycle
fixtures, and any install/restart decision are untouched.
