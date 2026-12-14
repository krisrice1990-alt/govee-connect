# Govee Connect batch BETA — 82657bd controlled-beta labelling + BK confirmation

Date: 2026-12-13. Worked only in the copy
`~/workspace/govee-review/82657bd-children/beta`
(`cp -a ~/workspace/govee-review/82657bd-fix .../beta`, ownership
warnings ignored). No push, no install, no live Home Assistant, no
real device/valve, no version bump (manifest stays 0.6.8), no stable
claim added anywhere.

Source: uncle's readiness review of 82657bd
(`Govee-Connect-82657bd-Readiness-Review-2026-12-13.md`): verdict
"Not ready for an unrestricted stable release. Suitable for
controlled beta testing on explicitly qualified devices"; BK major
"2" confirmed from 7.6.21 `Category.java:26`
`type_data_roadmap = "2"`, "do not continue listing it as an unknown
assumption".

## Suite

- Baseline: 1359 tests OK (per task/review).
- After changes, in the copy: `python3 -m unittest discover -s tests`
  → **Ran 1359 tests in 15.145s — OK** (same count: BK assertions were
  added inside the existing `test_n3_ota_type_hard_version_parsing`
  method, no new test method).

## BK major "2" — confirmed, inference listing removed

- `custom_components/govee_connect/apk_traced_controllers.py`: the
  OtaType comment no longer calls major "2" = BK an inference /
  "not a supplied constant" / "remaining single-digit major". It now
  cites the confirmation: 7.6.21
  `com/govee/base2home/community/circle/bean/Category.java:26`,
  `type_data_roadmap = "2"` (82657bd readiness review, 2026-12-13),
  and notes OtaType's BK predicate uses that value. The Telink major
  "1" wording is unchanged in substance (corroborated by the earlier
  OtaType trace) — only BK was confirmed by the review.
- Predicate verified present and correct: `OTA_BK_MAJOR = "2"`,
  `parse_ota_type` returns `BK_01` for major "2" + minor "01" (else
  `None`), `is_bk_ota_v1` compares against `BK_01`.
- Test: `2.01.01 -> BK_01` was **not** present (only `2.01.00`); added
  `"2.01.01": "BK_01"` to the parse cases and
  `assertTrue(is_bk_ota_v1("2.01.01"))` with the Category.java:26
  citation, in `tests/test_apk_traced_controllers.py`.
- Grep after edits: no "inferred / needs confirmation / unknown
  assumption" listing for BK remains in code comments, docs or
  registries (`README.md`, `docs/`, `custom_components/`, `tests/`,
  `tools/`). Historical `REPORT-*.md` files in the tree still describe
  the earlier inference (e.g. `REPORT-N3-91650C5.md`,
  `REPORT-91650C5-FIX-2026-12-13.md` "BK major constant
  confirmation") — left untouched as dated history, not current
  listings; coordinator may decide whether to annotate them.

## Controlled-beta labelling audit

Audited `README.md`, `docs/SUPPORT.md` (the only `docs/SUPPORT*`),
manifest, `strings.json`/`translations/en.json`, `hacs.json`,
`.github/workflows/tests.yml`, diagnostics.

Findings: no stable/universal/all-devices/finished claim existed
("Stable ID" in strings is an identifier label, kept). README/SUPPORT
already said beta/incomplete/not-all-products; made the controlled-
beta terms explicit and consistent with the review verdict:

- `README.md`: beta block rewritten as **"Controlled beta — not a
  stable release"** — explicitly qualified devices only (models/
  transports in SUPPORT + coverage matrix, at stated proof tier), not
  universal/finished/all products or functions, experimental and
  catalogue-derived basic profiles labelled not hardware-proven,
  current counts stated (223 evidenced-wired / 369 catalogue-basic /
  15 no-live-local / 607 known SKUs, 608 tokens; wiring counts, not
  works counts), H613E (RGB + 5000 K) the only hardware-verified
  model, physical acceptance not claimed for anything else, gaps stay
  listed. "Version 0.6.8 beta" retained (packaging tests pin it).
- `README.md`: 0.6.8 paragraph now points to current counts; 0.6.7
  paragraph counts (577/576/153/396/27) explicitly labelled as counts
  at 0.6.7; 0.6.5 paragraph pointer fixed from the 0.6.7 paragraph to
  the controlled-beta note + matrix.
- `README.md`: install section renamed "Install with the Marketplace"
  / "open the **Marketplace**" (Marketplace, not HACS, in wording;
  `hacs.json` filename unchanged).
- `docs/SUPPORT.md`: header now "controlled beta, not a stable
  release", explicitly-qualified-devices-only, not
  universal/finished/all-products, experimental/catalogue labels and
  gaps stay visible, physical acceptance not claimed beyond H613E.
- Manifest: name/version/bluetooth matchers only, no description or
  support claim — nothing to change. `hacs.json`: name/render_readme/
  minimum HA only, no claim — unchanged. Strings/translations: no
  beta/stable/universal support claim — unchanged. Diagnostics: no
  counts or support claims — unchanged. CI workflow: no release/beta
  wording — unchanged.
- Accurate claims were not weakened (H613E verification, routing,
  local-only, brand assets, per-model caveats all kept).

## Counts drift vs docs/counts.json (223 / 369 / 607)

- `docs/SUPPORT.md` stale subcounts fixed: experimental profiles
  "55 of the 93 explicit" → **60 of 98**; "374 generic BLE light
  profiles" → **369** (467 total unchanged). Headline
  608/607/223/369/15 already matched counts.json.
- `tools/generate_coverage_matrix.py` had stale hardcoded notes in
  the generated matrix; fixed at the generator source to use the
  computed counts: appliance family-inherited 54 → 58
  (`beyond_power_family_inherited`), reconciliation arithmetic
  153+396+27=576 → 223+369+15=607, light profiles 440 (44+396) →
  467 (98+369), and the H5089 note updated (steady night-light colour
  + wake/sleep toggles are wired experimental per SUPPORT/code, not
  "remain unwired").
- Regenerated in the copy with the existing tool:
  `python3 tools/generate_coverage_matrix.py`
  → "223 evidenced-wired + 369 catalogue-basic + 15 no-live-local =
  607 known SKUs; + 1 alias token = 608 tokens". `docs/counts.json`
  regenerated byte-identical (no drift); `docs/COVERAGE-MATRIX.md`
  changed only in the four stale-note spots above. Coordinator will
  regenerate after merge anyway — same command.
- Not changed, flagged: SUPPORT/inventory "54/57 appliance models"
  and "The 54 appliance models share family serializers" appear to be
  a fans/heaters/etc. subset figure, not the counts.json appliance
  total (61; 58 beyond-power family-inherited) — left as-is rather
  than guess a subset definition. `docs/LOCAL-SUPPORT-INVENTORY.md`
  and `docs/EVIDENCE-LEDGER.md` still carry older 396/440/44 figures
  in dated evidence sections; out of this batch's named audit scope
  (README, SUPPORT*, manifest, strings, hacs.json, diagnostics) —
  coordinator may want a follow-up pass.

## Files changed (6 + this report)

- `README.md`
- `docs/SUPPORT.md`
- `docs/COVERAGE-MATRIX.md` (regenerated)
- `tools/generate_coverage_matrix.py`
- `custom_components/govee_connect/apk_traced_controllers.py`
  (comment only)
- `tests/test_apk_traced_controllers.py` (added BK assertions)
- `REPORT-BETA-82657BD.md` (this file)

`docs/counts.json` regenerated identical. No production behaviour
changed.
