# F3 exact-pact fail-open fix (batch-pact, 2026-12-13)

Base: copy of `~/workspace/govee-review/0c7d74a-fix` (1250-test
baseline). No push, no install, no live HA, no hardware claim.

## Finding

`const.device_profile` for the wired `OMITTED_EXACT_33` light rows
returned the full profile for unknown pact (`None`) and retained
generic power/brightness for a known-but-unsupported pact, e.g.
B7080 (evidenced pact `(2,1)` only) admitted
power/brightness/static RGB at `(None,None)` and power/brightness
at `(99,99)`. Additionally the 26 rows were not
`profile_pact_dependent`, so the coordinator never re-resolved
their profile from the advertised pact and started from the full
declared row.

## Fix

- `custom_components/govee_connect/const.py`
  - The 26 wired omitted-investigation light rows are marked
    `profile_pact_dependent=True` (central loop over the registry,
    so a future wired row cannot silently skip the gate).
  - New `EXACT_PACT_ONLY_MODELS` = those 26 + `R16D0`.
  - `device_profile`: full row only at a positively advertised
    supported pact (exact integer tuple in the row's pact list;
    by-pact/firmware Kelvin overrides unchanged, applied only
    after admission). Unknown, partial (one side `None`),
    non-integer or unsupported pact returns
    `_restricted_exact_profile`: geometry/name stable, every write
    capability removed (`command_operations` empty, no
    RGB/CT/segment/scene/music/video/DreamView/boolean/DIY/
    speculative/power-on writes, no read domains), qualification
    text stating the supported pact(s) and preserving the
    evidence tier. This mirrors the R16D0 restricted profile; no
    generic power/brightness sibling fallback is retained for
    these rows because none is evidenced.
  - R1741 stays labelled "modelled, not app-traced" in both full
    and restricted profiles; its experimental opt-in is untouched
    and not reported missing.
- `custom_components/govee_connect/coordinator.py`
  - Coordinator starts no-write restricted for
    `EXACT_PACT_ONLY_MODELS` (previously only H7020 started via
    `device_profile(None, None)`); the advertisement handler's
    `_resolve_device_profile` (now reached because the rows are
    pact-dependent) serves the full row once a supported pact is
    positively advertised, and re-restricts if the pact changes
    to an unsupported one.
  - `_authorization_profile` resolves exact-pact models against
    the currently advertised pact, so a stale full row can never
    authorise a write; the existing per-write
    `require_profile_packet` gate then refuses power/brightness/
    static frames under the restricted profile.
- `custom_components/govee_connect/omitted_investigation.py`
  - Registry docstring updated to the fail-closed admission rule.
- Legacy fallback exceptions retained unchanged: the separately
  evidenced H6046/H6097/H7020 branch still serves
  power/brightness-only for unknown/unsupported pact; those models
  are not in `EXACT_PACT_ONLY_MODELS` (asserted in tests).
- Coverage snapshot regenerated with
  `docs/coverage-v0.6.8/build-device-coverage-v0.6.8.py` (665
  rows, buckets unchanged): the 26 rows now show the conservative
  unknown-identity revision gate instead of full commands at
  unknown identity.

## Scope notes

- All 33 exact rows are covered by the table test: 26 wired
  lights (supported/unknown/partial/unsupported), R16D0 contrast,
  H613G/H6192 exact-but-unwired (no light profile at any pact),
  H1162/H1163/H1167/H1168 power-only appliance rows (no light
  profile; separate appliance path, unchanged by this batch).
- A device whose advertisement never yields a pact now gets a
  no-write light entity for these SKUs until a supported pact is
  advertised. That is the intended fail-closed behaviour; manual
  setup alone no longer admits writes on an exact-only row.

## Tests

- New `tests/test_exact_pact_admission.py` (8 tests, table-driven
  over every exact row; packet-gate refusal of power/brightness
  frames under every restricted identity; R1741 tier; legacy
  exceptions unchanged).
- `tests/test_batch5_investigation.py` pact expectations updated
  from power/brightness fallback to no-write restricted.
- Full suite: **1258 tests, OK** (1250 baseline + 8 new), run
  `python3 -m unittest discover -s tests` in the copy.
- `compileall` clean on changed modules.

## Files changed

- `custom_components/govee_connect/const.py`
- `custom_components/govee_connect/coordinator.py`
- `custom_components/govee_connect/omitted_investigation.py`
- `docs/coverage-v0.6.8/Govee-v0.6.8-Device-Coverage.csv`
- `docs/coverage-v0.6.8/Govee-v0.6.8-Device-by-Device-Coverage.md`
- `tests/test_batch5_investigation.py`
- `tests/test_exact_pact_admission.py` (new)
- `REPORT-BATCH-PACT.md` (new, this file)

Patch: `~/workspace/govee-review/0c7d74a-fix/patches/batch-pact.patch`
(generated from the copy against its local 1250-baseline snapshot
commit, new files intent-to-add; applies to the baseline tree).
