# Batch N3 — DiyConfig selector completion (91650c5)

Date: 2026-12-13. Scope: local edit/test only. No push, install,
live HA, or valve work. Baseline tree `91650c5-fix` (1,333 tests)
copied to `91650c5-children/n3/`; copy verified diff-empty before
edits. Evidence: review section N3 plus the supplement sources
`AbsGroupFactor.java`, `Info4BleIotDevice.java`,
`NewRgb2TLUtil.java`, `OtaType.java`, and `DiyConfig.java` itself
(re-extracted from the uncle evidence ZIP after `/tmp` was
cleared mid-batch).

## What was wrong

`diy_config_version` omitted six AbsGroupFactor goods keys, so
goods-first precedence was lost for them and model/default
fallback could silently pick the wrong envelope; e.g.
`diy_config_version(goods_type=108, is_new_rgb2tl_ble_iot=True)`
returned 0 where APK handler S0 returns 1. Unresolved inputs
were documented as "provisional" but still returned a usable
integer.

## Ported (custom_components/govee_connect/apk_traced_controllers.py)

- Six goods keys with exact handlers: B1=136→t0 modern,
  z1=123→x0 modern, j2=176→z0 modern, f11z2=187→B0 modern,
  f8w2=178→C0 modern, c1=108→S0
  `isNewRgb2TL4BleIot ? 1 : 0`. Exposed as
  `DIY_CONFIG_ABSGROUPFACTOR_GOODS`;
  `DIY_CONFIG_UNRESOLVED_GOODS_KEYS` is now `()`.
- Whole-map verification: every goods put (36 keys incl. the
  goods-6 HashMap overwrite) and model put (incl. the
  H6138..H6141 list and H614A/B/E Telink re-put) in
  `DiyConfig.java` was parsed and matched against the Python
  rules; both maps are now complete, so an unlisted
  goods+model pair taking APK default 0 is exact, not a guess.
- Info4BleIotDevice identity named: S()=SKU (`model`), k()=goods,
  F()=field p→`pactType`, E()=field v→`pactCode` (per `d1()`),
  Z()=hard-version string. `diy_config_version` takes
  `pact_type`/`pact_code`/`hard_version` (`f_value`/`e_value`
  kept as aliases; conflicting alias values raise).
- NewRgb2TLUtil: SKU sets H613B/D/A/C/E/F (isNewRgb2TL) and
  H615A–E (isNewRgb2TL4BleIot), sentinel pact
  `(BleUtil.getUnsignedInt(-1,-1), getUnsignedByte(-1)) =
  (65535, 255)`; `is_new_rgb2tl` / `is_new_rgb2tl_4_ble_iot`
  ported and used to derive the predicate from SKU+pact.
- OtaType: `parse_ota_type` (7-char `a.bb.cc`; FRK major 3 with
  minor table 01/02/03/04=FRK_AI/06/07/08, else FRK_DEF),
  `is_telink_ota`, `is_frk_ota_v1` (FRK_AI excluded),
  `is_bk_ota_v1`. Malformed hard versions parse to `None` and
  predicates are false, exactly as the APK — resolved, not
  unresolved.
  - Provenance caveat: the Telink/BK majors are
    `Category.type_data_post` / `type_data_roadmap`, whose
    defining class was not in the supplement. Major "1"=Telink
    is corroborated by this tree's earlier OtaType trace
    (`video_applicability.py`); major "2"=BK is inferred as the
    remaining single-digit major between Telink 1 and FRK 3 in
    enum order. Flagged in code; this is the one inferred
    constant in the batch, not a supplied one.
- Fail closed: `DiyConfigUnresolvedError` (a `ValueError`
  subclass, so existing callers still catch it) is raised —
  instead of returning a usable guessed version — when the
  winning rule needs an unstated SKU/pact/hard-version, when the
  goods type misses and no SKU is stated (the model map might
  still select legacy), or when a stated predicate boolean
  contradicts the hard-version-derived one. Already-decided
  short-circuits (e.g. goods 25 with pactType≠1, goods 2 with
  FRK stated true, goods 6 with a non-H6194 SKU) stay resolved
  without demanding irrelevant inputs.
- Wiring (eligible gate only): new
  `build_diy_protocol_upload_frames_for_identity(...)` selects
  the envelope from stated identity and emits no frames when
  selection is unresolved. No per-SKU caller/session support is
  claimed and no coverage counts change; the QUEUE_REGISTRY
  "richer DIY upload envelopes" blocker text no longer lists
  the resolved AbsGroupFactor/OtaType/NewRgb2TLUtil items.

## Tests (tests/test_apk_traced_controllers.py, +5)

- All six keys golden, incl. goods-over-model conflicts
  (each modern key vs legacy model H6185 → 0; 108 vs H6185/H6102
  both predicate ways) and the review example (108 + predicate
  true → 1, false → 0).
- Predicate true/false derived from identity for every SKU in
  both NewRgb2TL sets, sentinel and non-sentinel pacts, goods
  39/40/108; out-of-set SKU false without pact stated.
- OtaType parse table (Telink/BK/FRK variants/FRK_DEF/FRK_AI/
  malformed) and selector derivation for goods 2/6 and the
  Telink model rule.
- Fail-closed raises: no identity, goods-miss without SKU,
  missing pact/SKU/hard-version for the winning rule,
  predicate-vs-hard-version contradiction; decided
  short-circuits and exact unlisted default still resolve.
- Identity gate emits byte-identical legacy/modern frames vs
  the version-explicit builder and refuses unresolved identity.

## Results

- Targeted: `python3 -m unittest tests.test_apk_traced_controllers`
  — 29 tests OK (was 24).
- Full suite: `python3 -m unittest discover -s tests` —
  **1,338 tests OK** (baseline 1,333 + 5), 0 skipped reported.
- Files changed: `custom_components/govee_connect/apk_traced_controllers.py`,
  `tests/test_apk_traced_controllers.py`, this report.
  Patch: `~/workspace/govee-review/91650c5-children/n3.patch`
  (diff -ruN vs parent tree, excluding .git/__pycache__).

## Remaining boundary

The selector is now source-complete and fail-closed, but it is
still not wired to a live per-SKU DIY caller/session (that
evidence remains the queue item), and the BK hard-version major
"2" is the single inferred constant noted above — worth one
confirmation line from the uncle AI's full decompile
(`Category.type_data_roadmap`) when convenient.
