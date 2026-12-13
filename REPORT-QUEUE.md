# Worker 3 — Experimental profiles + remaining queue (implementable slice)

Date: 2026-12-13. Base: clean clone at `5a72e186` copied to
`~/workspace/govee-review/fix-all-children/queue/`; work only there.
User go-ahead 2026-12-13 14:33 NST ("fix it all / Do all the work he
tells you"). No push, no install, no live HA/devices, no Drive upload,
no version bump, no valve/heater operation, no factory/reset writes,
no invented protocols. Gateway files
(`gateway_protocol.py`/`gateway_coordinator.py`/
`test_omitted_triage_v068.py`) untouched — other workers own those.

Full suite after this slice: **992 ran, 990 passed, 2 skipped**
(the 2 pre-existing skips in `test_omitted_triage_v068.py`), 0 failed.
Baseline was 982 ran / 980 passed / 2 skipped; +10 new tests in
`tests/test_queue_qualification_v068.py`. Headline counts unchanged:
179 evidenced-wired + 378 catalogue-basic + 19 no-live-local = 576
known SKUs (+1 alias token = 577); explicit profiles 62
(24 experimental / 2 source-derived / 36 supported). Nothing here is
hardware proof; H613E remains the only hardware-verified model.

## 1. N5 qualification — H6181 family (H6138/H6139/H6159/H6182)

Provenance: teh-hippo/ha-govee-led-ble@7a9b07a speculative
`h6181_*.ksy` grammars via `h6181_protocol.py`; not exact-SKU APK
serializer traces. Review:
`Govee-Connect-5b22814-Full-Review-2026-12-13.md` N5.

Done:

- Explicit experimental status everywhere it surfaces:
  `const.SPECULATIVE_H6181_FAMILY_SKUS` + `H6181_FAMILY_QUALIFICATION`
  registry; new `ModelProfile.support_qualification` field set on all
  four profiles (and H7029, below); config-flow experimental step now
  shows the qualification text (`strings.json`/`translations/en.json`
  `{qualification}` placeholder); diagnostics emit
  `support_qualification`; `docs/SUPPORT.md` rewritten for these rows
  (was stale: "H6138 keeps a basic catalogue row … not ported", counts
  161/396 → 179/378 with wiring-count caveat); coverage generator
  emits `speculative_h6181_family` in `docs/counts.json` (value 4,
  models, derivation) and per-row matrix evidence/blocker now say
  "experimental speculative H6181-family grammar (.ksy, not exact-SKU
  APK proof)" instead of generic APK-serializer evidence.
- Known working dialect not overwritten: repo H6181 SKU stays
  Mezzle-verified H600A, `SUPPORTED`, no qualification string; pinned
  by test. The speculative grammar is only reachable via the four
  sibling profiles.
- Unsupported branches gated:
  - 0x02 colour-effect command branch refused in
    `require_profile_packet` and semantically rejected in
    `parse_command_result` (no established revision boundary vs
    0x0D static; no builder used it). Readback parsing of legacy
    0x02 status is unchanged.
  - Scene exposure narrowed to the 9 selector (scene_type-0) codes
    per catalogue (`H6181_SELECTOR_SCENE_CODES` as `scene_codes`):
    the other 74 of 83 catalogue entries carry A3 parameter bodies
    and the companion upload is not wired, so they are no longer
    offered as supported scenes and arbitrary selector codes are
    refused at the packet gate.
  - A3/A1/A4 uploads, timer/sleep/wake queries, legacy-music writes
    were already refused; unchanged and still tested.
- Raw brightness guarded/refused if unqualified:
  `build_brightness` for H6181 grammar now raises for percent outside
  0..100 instead of silently clamping into the raw register;
  brightness command registers >100 are refused in
  `require_profile_packet`/`parse_command_result`, and status
  brightness registers >100 are semantically rejected in
  `parse_status_result` instead of being read as a percent. The
  percent-like 0..100 assumption itself remains labelled unqualified
  (H6182 Telink 20..254 not encoded — no wired profile evidences it).

Still blocked (exact missing evidence): exact revision routes
(colour-effect vs 0x0D boundary, Kelvin-vs-flag readback split),
qualified raw brightness register range per revision, A3
effect/music/DIY companion codec + upload ack semantics, legacy
music readback disambiguation, 83-scene catalogue qualification.
Unblocker: owner traffic / exact-SKU APK serializer trace per
revision. No frame was invented for any of these.

## 2. H7029 count validator / shared H7020 parser

Provenance: teh-hippo@7a9b07a speculative `h7020_command_write.ksy`
and `h7020_status_reply.ksy`, both `count valid any-of
[1, 2, 8, 16, 23, 24]` (H7020 = 1/2 strings; H7029 = 8/16/23/24
bulbs), read directly from
`impl-blocked-0.6.8/inputs/hippo-7a9b07a/tools/ble/kaitai/speculative/`.

Done:

- Bug found and fixed: the command-write validator had been widened
  to the union set, but `generated_protocol/h7020_status_reply.py`
  still only accepted {1, 2}, so an H7029 AA0F readback of
  8/16/23/24 was schema-rejected and configured-count confirmation
  could never succeed. Widened `_read`/`_check` to the .ksy union
  set with provenance comments (repo ships no .ksy/Kaitai compiler;
  regeneration from that .ksy produces the same validation).
- Per-profile restrictions preserved and now enforced at every
  layer, not just the builder: `build_configured_strings` (already
  per-profile), `require_profile_packet` (new: a count frame built
  for H7029 was previously authorised for H7020 and vice versa),
  `parse_command_result` and `parse_status_result` (new semantic
  rejection when the count is outside the profile's own
  `configured_string_counts`); coordinator
  `_apply_configured_strings` already refused foreign counts.
- H7029 profile carries `support_qualification` recording the
  speculative shared-grammar provenance and per-profile-only scope.
- Tests prove exact frames (`330f08…34`, `330f18…24`, `aa0f08…ad`,
  `aa0f18…bd`, H7020 `330f02…3e`/`aa0f02…a7`) and that other
  H7020-family profiles do not accept the expanded values unless
  configured (H7020 rejects 8/16/23/24 at builder, packet gate,
  command parse and status parse; H7029 rejects 1/2 likewise).

## 3. Implementable queue slice

Queue buckets (665 rows): 378 catalogue-basic, 62 explicit,
97 no-registry, 6 pure-grammar, 5 LAN-only, 1 disputed, plus
plug/appliance/sensor/gateway rows owned elsewhere.

### Implemented: LAN-declaration-only (4 of 5; H1250 stays blocked)

Evidence: `const.BATCH4_LAN_ROUTED_SKUS` recorded from
govee-local-api develop @ `18aa5338fe3a` SUPPORTED_DEVICES.md
(read 2026-12-13): H1310/H618G/H61D4/H7030 (0x17, 0 segments,
2000–9000 K) plus H60B3/R1630/R6871/H6861/H6871/R707A. The review
noted recording those rows did not add them to the installed
dependency's (3.3.1) runtime table, so on a real install they fell
back to on/off-only.

- `lan_capabilities.resolve_lan_capabilities(sku, installed, recorded)`:
  installed dependency record wins; only when it has no row does the
  recorded develop table fill the exact SKU, labelled
  `source="recorded_develop_table_18aa5338"` (vs
  `"installed_dependency"` / `"unknown"`). No sibling/prefix
  inference; unknown SKUs stay on/off-only.
- `LanCapabilityProfile` gains `supports_scenes` (0x10 bit, previously
  dropped) and `source`; coordinator uses the resolver, exposes
  `lan_capability_source`, entity attributes carry
  `govee_lan_capability_source`.
- Scene gating: LAN effect list / `async_apply_effect` now require
  declared scenes (H6022 music presets excepted), so unknown
  on/off-only SKUs no longer offer/apply scenes.
- H1250 deliberately not in the recorded table and stays blocked
  (ignores LAN ptReal, zone path account/AWS only — homebridge
  #1333); resolver test pins H1250/R16D0/unknown to on/off-only.
- This is capability declaration wiring, not hardware proof:
  per-model LAN acceptance remains unverified.

### Candidates examined and rejected (exact missing evidence)

- H5610 BLE advertisement temperature parser: route pinned
  (homebridge-govee #1425, beta 11.41.1-beta.17, per-probe +
  base battery from BLE signal) but byte layout is not in repo or
  inputs (commit diff not retrievable in prior pass; no layout in
  hippo input tree). Missing: advertisement byte layout or raw
  capture. No parser invented.
- R16D0 grammar: Brady-Woods govee-ble-local 1.8.0 PyPI README
  lead only (pact (2,1) BK row with H6076/H8076); `spec/devices.yaml`
  row (grammar/support tier) not in repo/inputs. Missing: that row
  at a pinned commit or a capture. No alias registered.
- H1771/H1AB2/H705A/H607C richer profiles: hippo input tree does
  contain profiles + speculative .ksy grammars, but porting needs
  generated grammars absent here plus profile fields this tree's
  `ModelProfile` lacks (e.g. H705A `physical_ic_capacity`,
  `segment_count_capacity/divisor`, `configured_string_ic_count`,
  `supports_ic_refresh`; H607C native zones; H1771 bulk/settings/
  effect codecs `h1771_effects.py` etc.) and their effect/music
  companion machinery. That is a multi-module port per family, not
  an honest slice in this pass; they remain catalogue-basic.
  Missing: generated/pure grammar ports + field/coordinator support
  + owner qualification. Not claimed impossible — recorded as the
  next real batch (review Required batch 2).
- Pure-grammar-only (6): H5040/H5041/H5151/R5044 gateway (other
  workers' area; session/framing evidence missing), H5901 valve
  (fail-safe proof missing; valve operation prohibited here),
  H601F (Matter-only; no Matter transport in tree, cloud zones are
  not local). None implementable from local evidence.
- Disputed H5129: motion vs climate advertisement mapping
  unresolved; missing raw captures across motion/light states.
- H5196/H5199/H5210/H1250/H1880/H5081/H5192/H5194: register maps /
  advertisement parser / local serializer / transport missing as
  recorded in `const.WORKER_C_RESOLVED_ROUTES_20261213` and the
  blocked report; H5192/H5194 are AWS-IoT pull (no such transport
  here, read-packet builders not fully retrieved), H5081 AWS-only.
- Catalogue-basic 378 and no-registry 97 (incl. 82 omitted):
  asset-listing only in local evidence; no exact caller/serializer
  in repo/inputs for a further honest slice beyond the LAN rows
  above. Assigning grammars by name similarity was refused, as in
  prior passes.
- Partial settings/controls: re-checked the blocked report's
  refused list (H5127 setters, H5089 wake/sleep/RGB, fan
  oscillation, heater-auto identity, H5086 power-warning, kettle/
  ice-maker sub-bytes, etc.); each still lacks its named serializer/
  readback/capture evidence in repo/inputs. None re-done.

## 4. Counts/docs honesty

- Regenerated with `tools/generate_coverage_matrix.py` (the prior
  passes' tooling): `docs/COVERAGE-MATRIX.md` + `docs/counts.json`.
  Headline arithmetic unchanged (179+378+19=576, +1 alias=577);
  new `speculative_h6181_family` subcount; test count updated by
  generator (992 methods / 54 files).
- `docs/SUPPORT.md` counts/labels corrected to match (179/378,
  experimental/speculative wording); stale "396 catalogue lights" /
  "24 teh-hippo models" feature rows in the generator corrected.
- `tests/test_reconciliation_v068.py` pin updated from the stale
  161 to 179/378 + speculative label; three
  `test_h6181_wiring_v068.py` assertions updated to the new gated
  behaviour (brightness refusal, colour-effect gate, scene-code
  gate) — behaviour change is deliberate N5 gating, recorded here.
- `docs/coverage-v0.6.8/` snapshot set not regenerated: its builder
  hardcodes another checkout's paths (noted in prior passes) and it
  is a dated snapshot; the queue CSV rows for the four SKUs already
  say "NEW experimental … SPECULATIVE community grammar", which
  remains accurate.

## Files changed

Production: `const.py`, `generated_protocol_adapter.py`,
`generated_protocol/h7020_status_reply.py`, `lan_capabilities.py`,
`lan_coordinator.py`, `lan_light.py`, `config_flow.py`,
`diagnostics.py`, `strings.json`, `translations/en.json`.
Docs/tools: `docs/SUPPORT.md`, `docs/COVERAGE-MATRIX.md`,
`docs/counts.json`, `tools/generate_coverage_matrix.py`.
Tests: new `tests/test_queue_qualification_v068.py` (10),
`tests/test_h6181_wiring_v068.py`, `tests/test_reconciliation_v068.py`.
This report: `REPORT-QUEUE.md`.
