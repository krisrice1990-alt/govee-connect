# Batch 1 — GRAMMAR-PORT H1771, H1AB2, H705A, H607C

2026-12-13. Base: `~/workspace/govee-review/continue-54b5ca11/`
(head 54b5ca11, baseline 1000/1000). Working copy:
`~/workspace/govee-review/continue-children/batch1/`. Local only:
no push/install/live HA/household devices/Drive upload/version bump.
Hardware proof remains H613E only.

## Result

All four SKUs wired EXPERIMENTAL speculative, same honest labelling
as the H6181 family. Headline counts move 179 → **183**
evidenced-wired, 378 → **374** catalogue-basic, 19 no-live-local
unchanged; 183+374+19 = 576 known SKUs (+1 alias = 577). Explicit
light profiles 62 → 66 (experimental 24 → 28). Full suite:
**1015 ran, 1015 passed, 0 failed** (Python 3.12.3,
`python3 -m unittest discover -s tests`; baseline 1000 + 15 new).
(An intermediate run also showed one failure in
`test_port_wiring.H5083WiringTests`, unrelated to this batch; it
passed standalone and in subsequent full runs.)

## Provenance

teh-hippo/ha-govee-led-ble@7a9b07a (MIT, licence already in tree),
local snapshot `inputs/hippo-7a9b07a/` read as text only:
`tools/ble/kaitai/speculative/h1771_*.ksy`, `h1ab2_*.ksy`,
`h705a_*.ksy`, `h607c_*.ksy`, hippo `const.py` profiles (confirmation
issues 558/621/596/511), and hippo scene catalogues
(H1771 81, H1AB2 103, H705A 94, H607C 104 entries, copied verbatim).
Every grammar is SPECULATIVE/compatibility-hypothesis in hippo
("not confirmed by device traffic"); hippo's SUPPORTED labels were
**not** adopted. No APK serializer trace and no owner traffic
qualifies any of the four in this tree; catalogue membership was not
treated as BLE/LAN proof (H705A/H607C LAN declarations stay in the
LAN dependency table only).

## Machinery built

- New pure module `speculative_grammar_protocol.py`: per-SKU spec
  table (segment capacity, mask width, scene-type/DIY-companion
  fields, named status domains, refused writes), builders/parsers
  for power, percent brightness, 0x15 masked static colour/segment
  brightness, scene selector, DIY selector, status queries/replies
  (power/brightness/colour-mode/firmware/hardware/subordinate/
  physical-IC/segments A5 pages), and command acks (incl. H607C
  A3/41 mode repeat). Unknown domains/modes, out-of-capacity masks
  and >100 percents parse as rejected, never guessed.
- `const.py`: `SPECULATIVE_GRAMMAR_PORT_SKUS` +
  `SPECULATIVE_GRAMMAR_PORT_QUALIFICATION` +
  `SPECULATIVE_SELECTOR_SCENE_CODES` registry (surfaced via the
  existing config-flow/diagnostics `support_qualification` path);
  new `ModelProfile` fields `physical_ic_capacity`,
  `segment_count_capacity`, `segment_count_ic_divisor`,
  `configured_string_ic_count`, `supports_ic_refresh`,
  `native_zones` with validation; four explicit profiles replacing
  the generic rows (removed from the generic tuples:
  portable 59→58, Homebridge-default 319→316).
- Adapter wiring (`generated_protocol_adapter.py`): parse
  status/command/ack, packet gate, power/brightness/static/CT/
  segment-brightness/scene/DIY builders, status/segment queries.
- Coordinator wiring: `coordinator_status.parse_color_mode`
  (static = flag+Kelvin only, RGB from A5 pages; music readback
  reported without inventing a slug), `coordinator_expectations`,
  `coordinator_notifications` (power/brightness/version/IC count;
  H705A live segment geometry derives from observed AA40 IC count
  capped at capacity), `light_commands.parse_static_write`.
- Scene activation gated by `scene_codes` to scene_type-0 selectors
  only (H1771 {22,99}, H1AB2 7 codes, H705A 4, H607C 15); param
  scenes need the unwired A3 companion upload and are refused by
  the packet gate.
- Docs/counts regenerated (`tools/generate_coverage_matrix.py`:
  new `speculative_grammar_port` subcount; `docs/COVERAGE-MATRIX.md`,
  `docs/counts.json`); `docs/SUPPORT.md` and
  `light_family_protocol.py` verdicts updated (four removed from
  `KNOWN_RICHER_EVIDENCE_NOT_PORTED`, generic count 374).
  `docs/coverage-v0.6.8/` snapshot not regenerated (historical).

## Per SKU

- **H1771** (4 segments, mask 0xF, CT 1000–10000 K): done as above.
  Grammar names no firmware/hardware domain, so identity reads are
  refused rather than inferred. Blocked: bulk/settings/effect
  codecs (`h1771_effects.py`), zone-enable (0x36), power-on (0x41),
  gradual (0xA3), music (companion upload), static_sub-3 page form.
  Missing evidence: exact-SKU traffic/APK trace qualifying bulk
  identity/settings and the A3 effect/music bodies.
- **H1AB2** (10 segments, IC capacity 50, CT 1000–10000 K): done;
  subordinate/IC status parsed. Blocked: h1ab2-accumulation effect
  codec, music companion, gradual/limit/power-on writes, inline
  DIY. Missing: A3 accumulation/music body qualification; gradual
  visible semantics unqualified even in hippo.
- **H705A** (9 sections default, capacity 27, IC 36/108, divisor 4,
  configured-string IC 12, CT 2000–9000 K, black Kelvin direct RGB):
  done; geometry grows only from observed AA40 count. Blocked:
  configured-strings write (0x0F) and refresh-IC (0x42) installation
  writes refused (`supports_ic_refresh=False`), music/effect
  companion uploads, gradual. Missing: installation-write
  qualification + readback proof, A3 bodies.
- **H607C** (13 segments, native zones pole 8/144 + base 5/30 as
  data only, CT 2200–6500 K, DIY companion field): done; **not**
  mapped to H617A; segment CT not declared (partial-mask Kelvin
  refused); hardware selector 8 treated as device-info, not a
  version. Blocked: native zone enables, gradual/power-on, DreamView,
  h607c-zoned effect codec, music companion. Missing: native-setting
  and DreamView qualification traffic.

Refused everywhere: A3/A1/A4 uploads, music selectors,
factory/reset/safety writes (none exist in these grammars).

## Files changed

Production: new `speculative_grammar_protocol.py`; `const.py`,
`generated_protocol_adapter.py`, `light_commands.py`,
`coordinator_status.py`, `coordinator_expectations.py`,
`coordinator_notifications.py`, `light_family_protocol.py`;
new scene catalogues `H1771/H1AB2/H705A/H607C.json`.
Tests: new `tests/test_grammar_port_batch1.py` (15 exact-frame/
refusal/status tests); count/verdict pins updated in
`test_apk_semantics_fixes.py`, `test_basic_qualification_v068.py`,
`test_coverage_matrix.py`, `test_h6181_wiring_v068.py`,
`test_light_family_protocol.py`, `test_reconciliation_v068.py`,
`test_richer_profiles_v068.py`.
Docs/tools: `docs/SUPPORT.md`, `docs/COVERAGE-MATRIX.md`,
`docs/counts.json`, `tools/generate_coverage_matrix.py`, this report.

## Still needs user/uncle/hardware

Owner qualification traffic for all four revisions before any
SUPPORTED claim; A3 effect/music companion codec port as its own
batch; H705A installation-write and H607C native-zone/DreamView
qualification; real-HA lifecycle; house-install decision unchanged
(not cleared by this batch).
