# Continue unfinished work — 2026-12-13

Base: GitHub main `54b5ca11478a38d97d99f37ce8fbdca756d6372a`
(fix-all pass), verified via `git ls-remote` before and after;
head did not move. Working copy:
`~/workspace/govee-review/continue-54b5ca11/`. Local only:
no push, install, live HA, household devices, Drive upload,
version bump, or tag. Hardware proof remains H613E only;
house install still not cleared.

Baseline: 1000 ran, 1000 passed, 0 skipped (clean, no `inputs/`).
Merged: **1042 ran, 1042 passed, 0 skipped, 0 failed**
(Python 3.12.3, compileall clean, no `inputs/`).
Counts: evidenced-wired 179 → **183**, catalogue-basic
378 → **374**, no-live-local 19; 183+374+19 = 576 (+1 alias).
Explicit light profiles 62 → 66. `docs/counts.json`,
`docs/COVERAGE-MATRIX.md`, and the `docs/coverage-v0.6.8/`
snapshot regenerated on the merged tree (665 rows;
CATALOGUE_BASIC_BLE 374, EXPLICIT_BLE_LIGHT 66).

Per-batch reports: REPORT-BATCH1.md … REPORT-BATCH4.md in
this tree; patches in `~/workspace/govee-review/continue-children/`.

## 1. Grammar ports H1771 / H1AB2 / H705A / H607C — done (experimental)

New `speculative_grammar_protocol.py` transcribing
teh-hippo@7a9b07a speculative .ksy grammars; profile/coordinator
machinery (`SPECULATIVE_GRAMMAR_PORT_SKUS`, qualification
registry surfaced via config-flow/diagnostics, new ModelProfile
geometry fields with validation); adapter/coordinator wiring;
scene catalogues (81/103/94/104 entries), activation gated to
scene_type-0 selectors. Same honest speculative labelling as
the H6181 family. Refused with exact missing evidence: A3
effect/music companion uploads + music selectors, native
zone/setting writes, H705A configured-strings/refresh-IC
installation writes, H607C DreamView, static_sub-3 page form.
H607C not mapped to H617A; hippo SUPPORTED labels not adopted.
+15 exact-frame/refusal/status tests.

## 2. Pure-grammar 6 + routes — reassessed, nothing newly implementable

Uncle 5b22814 files carry only queue classification for these
models; local inputs (coverage details, hippo tree) checked
text-only, none of the 17 models appears in hippo.
Brady-Woods `spec/devices.yaml` is **not** in local inputs or
the uncle set — R16D0 row still unread, lead only, no alias.
H5610 advertisement byte layout still absent.
New `blocked_routes.py`: machine-readable registry for all 17
(H5040/H5041/H5151/R5044/H5901/H601F, H5610, R16D0,
H5192/H5194/H5196/H5199, H5210, H1880, H5081, H1250, H5129)
with evidenced facts, exact missing
caller/serializer/session/capture, next unblocker, sources
checked, `completed=False`. H5901: six-item fail-safe
checklist only, all unproven, valve never operated.
Stale meat-probe doc rows corrected. +13 tests.

## 3. Remaining Queue sweep + coverage builder — done

All 665 queue rows examined by bucket + audits for
evidenced-but-unwired controls. Newly wired: manual LAN setup
SKU validation (`^[A-Z][0-9A-Z]{4}$`, was `^H[0-9A-F]{4}$`
refusing in-tree H618G/H619Z/R1630/R6871/R707A); probe still
requires device-reported SKU match. Coverage builder fixed
(no hardcoded checkout, no stale 44+396/664 asserts), snapshot
regenerated at 665 rows with carried-forward data labelled
per row, `--check` drift detection test-pinned. Details JSON
not regenerated (not in tree), noted in READ-FIRST. +5 tests.
Catalogue-basic 374 and no-registry 97 remain asset-only —
no exact serializer/caller evidence exists in supplied files.

## 4. Gateway leftovers — identity gaps fixed, rest blocked honestly

Implemented: gateway info-reply type byte must match enumerated
type (else failed read/invalidate — closes H5310-answering-H5109
and type-13-answering-type-12-H5058 moisture leak);
`GATEWAY_LEAK_FAMILY_TYPES` family check incl. unsolicited EE
reports; duplicate-sno enumerations refused; warning replies
must match sno and kind. Byte-3: no field name in supplied
evidence, nonzero stays refused; settling capture recorded
(enumeration ≥13 leaves, body >255 B). Single-packet form
proven structurally impossible for count ≥1. H5040/H5041/
R5044/H5151, H5054 SDR, fan oscillation, H5127 setters,
H5901: blocked records tightened with exact missing
capture/caller/serializer. +9 tests.

Merge notes: batches 1/2/4 applied as patches (counts/matrix
excluded for 2/4, regenerated); batch 3 files copied (patch
prefixes unusable) and its bucket pin updated 378/62 → 374/66
after batch 1. One merged-suite failure from that pin, fixed;
final 1042/1042.

## What remains, and exactly why

- **Captures/hardware:** gateway byte-3 + H5040-family
  caller/serializer/session, H5054 SDR ingest, fan oscillation
  encrypted-session capture, H5127 GATT caller/reply parsers,
  H5129 mapping, meat-probe maps (H5196/H5199), H5210 parser,
  H1880 serializer, H5610 advertisement layout, R16D0
  `spec/devices.yaml` pinned read (not in local inputs).
- **Safety proof:** H5901 valve six-item fail-safe checklist,
  all unproven; no wiring, valve never operated.
- **Transport-bound:** H5192/H5194 AWS-IoT pull, H5081
  AWS-only, H601F Matter-only, H1250 LAN route — no local
  route evidenced.
- **Asset-only remainder:** catalogue-basic 374 +
  no-registry 97 — supplied APK evidence has no exact
  serializer/caller for these; inventing support is refused.
- **Environment:** real-HA unmodified lifecycle (needs Docker
  host or Python ≥3.14.2; box has 3.12.3), GitHub Actions
  Python 3.13 result, hardware acceptance beyond H613E.
- **User decisions:** push this tree (separate yes),
  H6181-family owner qualification, house-install decision
  (still not cleared).

Files changed vs fix-all base: 44 paths (27 modified,
17 new incl. 4 batch reports, this report,
`speculative_grammar_protocol.py`, `blocked_routes.py`,
4 scene catalogues, 4 new test files).
