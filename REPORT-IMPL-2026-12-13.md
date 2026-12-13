# Govee Connect — Mandatory Implementation Queue, implementation pass (v0.6.8)

Date: 2026-12-13. Base: `063866a064d042d17f3c3276d1e29efa6a61659f` (manifest
0.6.8, clean tree at start). Working copy: `~/workspace/govee-review/impl-0.6.8/`
(fresh clone, same HEAD). Local only: no push, no GitHub edits, no tag/release,
no install, no live Home Assistant, no household devices operated, no Drive
upload. Original checkouts `checkout-0.6.8/`, `fix-0.6.8/`, `coverage-0.6.8/`
untouched. (Note: `REPORT-2026-12-13.md` at the repo root is the earlier
fix-pass report; this file is the separate implementation-pass report.)

Owner instruction (For Uncle `Govee-v0.6.8-READ-FIRST.md`, pinned head
`3c62cae0`): ADD actual APK-scoped device/capability implementation, not
another audit, count update or docs batch. User approval: "U do this",
2026-12-13.

## 0. Headline result

**Real implementation landed, and the all-device goal is NOT finished.**
Five batches worked in parallel (separate clones, merged here by the
coordinator). Merged full suite: **887 ran, 887 passed, 0 failed**
(Python 3.12.3, `python3 -m unittest discover -s tests`; baseline 764/764,
+123 new tests). Headline counts moved: evidenced-wired live **153 → 175**,
catalogue-derived basic **396 → 382**, no-live-local **27 → 19**; sum still
576 known SKUs (+ B5178 alias token = 577). No hardware proof was added
anywhere; nothing here is hardware-proven or live-tested. The unmodified
real-HA lifecycle script was still not run (§6).

| Work track (Queue CSV) | Rows | This pass |
|---|---:|---|
| PORT_IDENTIFIED_RICHER_PROFILE (Batch 1) | 24 | 4 fully ported, 2 upgraded, 10 partial, 8 blocked |
| FINISH_LIVE_ACQUISITION_OR_CORRECT_MAPPING (Batch 2) | 15 | 8 gateway-live (3 entries + 5 leaves), 1 partial (H5901), rest blocked |
| REVIEW_PARTIAL_CAPABILITIES_AND_SEPARATE_HARDWARE_VALIDATION (Batch 3) | 150 | Named subset worked: 3 newly wired, rest refused/blocked; most of the 150 not individually worked — see §3 |
| IMPLEMENT_EVIDENCED_ROUTE_OR_RECORD_EXACT_BLOCKER (Batch 4) | 13 | 10 LAN routes recorded, 0 alias/Matter-only, 92 blocked incl. all 13 route SKUs' local routes (see §4 — the 10 are LAN-dependency records, not new BLE routes) |
| OMITTED_FROM_UPSTREAM_KNOWN_SET (Batch 4) | 89 | 10 of the 89 recorded as LAN-routed (above); 79 blocked |
| QUALIFY_BASIC_GRAMMAR_AND_PORT_APPLICABLE_APK_FEATURES (Batch 5) | 374 | 374 qualified as basic, 0 newly featured on BLE, 0 blocked-as-qualification |

Merged diff vs base: 56 files changed, +8781/−248 (includes 14 new scene
catalogue JSONs, 2 new protocol modules, 6 new test files).

## 1. Batch 1 — 24 richer profiles (teh-hippo port)

Source: teh-hippo/ha-govee-led-ble `const.py` @ `7a9b07ae2d57` (MIT,
`LICENSE.teh-hippo-MIT` already in repo; research clone in
`inputs/hippo-7a9b07a/`, not shipped). Full per-SKU detail:
`patches/batch1-REPORT.md`.

**Fully ported (4)** — explicit `MODEL_PROFILES` entries, one delimited
block in `const.py:2405`, all hippo-evidenced grammars, scene catalogues
shipped, music variants ported: **H6127, H61E5, H7029, H70C2**.

**Upgraded (2)** — H617E (stays SUPPORTED; +IC 30, +gradual), H617F (stays
SOURCE_DERIVED; +H617F music variants, +gradual, +advanced carrier).

**Partial (10)** — portable base + scenes ported; each names its exact
missing grammar (status/effect/music/setting) and the missing features
stay refused: H1A43, H6020, H60B2, H6117, H612A, H618A, H619A, H605C,
H8604, H6093.

**Blocked (8)** — still catalogue-derived, power/brightness/static only:
H6138, H6139, H6159, H6182 (H6181 family), H1771, H1AB2, H705A, H607C.

Key mapping found (do not repeat the mistake): hippo H6181 ≠ this repo's
H600A — same 0x33 envelope and static body, but H6181 adds mode 0x02
colour_effect and 0x13 music, and its brightness is the revision's raw
register vs H600A's percent 1–100. H6181 got a pure-Python protocol module
(`h6181_protocol.py`, 21 tests) deliberately **not** wired into the
adapter or any profile; remaining step is adapter/root wiring + owner
qualification. Corrections made while porting: H1A43 music is 8 modes not
16; H6093 CT stays 2700–6500 (hippo's 2000–9000 unproven); H7029
configured-string counts widened to {1,2,8,16,23,24} (hand-edit of a
generated file, cited in the report); `SceneSpeed` extended for H6093
`projector_speeds`; H6127 local scene codes come from the catalogue
(0/1/4/5/7/8/9/15). `KNOWN_RICHER_EVIDENCE_NOT_PORTED` updated for
ported SKUs.

Tests: `tests/test_richer_profiles_v068.py` (29) +
`tests/test_h6181_protocol_v068.py` (21) = 50 new, all passing.
Coverage rows updated: explicit profiles 44 → 58, catalogue 396 → 382
(regenerated `docs/COVERAGE-MATRIX.md`, §7).

## 2. Batch 2 — gateway live acquisition + V068-F1 lifecycle fixture

Full detail: `patches/batch2-REPORT.md`. New modules
`gateway_coordinator.py` + `gateway_protocol.py` (25 files changed).

**Went live (read-only gateway paths, hardware-unproven):**
- Gateway entries **H5042 / H5043 / H5044** — manual address + model
  entry only (advertised name unproven, so no advertisement discovery).
  `GoveeGatewayCoordinator`: BLE connect, WRITE-char verify, READ-char
  notify, single-flight request/response, sub-device count re-check every
  60 s poll with re-enumeration only on change, per-sno info + warning
  reads, unsolicited EE leak reports merged, disconnect invalidates
  session. `GatewayPairInfoCollector`: 0xAC reassembly; incomplete
  enumeration fails, never a partial list. Only AA/AC reads are sent;
  any 0x33 write is refused (pinned by test).
- Leaves live via gateway: **H5107** status/warning (type 241; fixture
  22.5 °C / 45.0%), **H5109/H5310** pool (types 1/8; H5109 fixture
  25.5 °C), **H5058** (types 12/13), **H5059** (type 2), **H5830**
  (type 4 via H5044 dispatch). Family + leak entities wired in
  `sensor.py` / `binary_sensor.py`; H5042 leak replies stay
  uninterpreted, never guessed.

**Partial:** H5901 — coordinator sends the evidenced AA 04 `[sno]`
status read but keeps the reply uninterpreted and creates no entities.
Valve never operated; refusal boundary stays.

**Blocked (exact missing evidence in the batch report):** H5040
(Wi-Fi/433 MHz gateway; cloud-push only in evidence), H5041 (model class
only), R5044 (catalogue only), H5151 (no sub-device info-read controller
traced), H5054 (433 MHz RF-only; needs SDR), H5023/H5024/H5026 (no
layout), H5129 (disputed mapping; no motion layout).

Counts: EVIDENCED_WIRED 153 → 161 (before Batch 1's +14), NO_LIVE_LOCAL
27 → 19, `SENSOR_GAP_MODELS` 22 → 19. V068-F4 resolved in the ledger
(implemented parsers + live coordinator distinguished from remaining
gaps: 0xAC continuation framing not APK-traced, advertised name
unproven, steady-state poll safety unproven).

Tests: `tests/test_gateway_acquisition_v068.py` (27 new). Patch verified
to apply cleanly to a fresh checkout of `063866a0` with suite 791 OK
there (before merge).

### V068-F1 lifecycle fixture

Original `tools/real_ha_lifecycle.py` SHA256 verified unchanged
(`8554a2b5…`). Review's fixture driver copied read-only from Drive into
the clone (`tools/real_ha_lifecycle_transport_fixture.py`; inserts
exactly `transport=None`, production untouched). **Both scripts fail in
this sandbox at `ModuleNotFoundError: No module named 'homeassistant'`
(no HA module, no Docker) — the real-HA run remains BLOCKED, not faked;**
a static regression test is included instead. The original unmodified
lifecycle script therefore still has not passed anywhere in this pass.

## 3. Batch 3 — partial device settings/controls

Full detail: `patches/batch3-REPORT.md`. New tests
`tests/test_partial_controls_v068.py` (22 new).

**Newly wired:**
1. **H5089 night-light value** — number entity "Night Light Value"
   (`33 1B 01 02 <value>`, readback body `[1, on, value]`), range
   −128..127 (raw signed-byte range; no unit claimed, none evidenced),
   value read from the plug snapshot. Closes the Queue row's named gap.
2. **H7121 indicator light** — CONFIG switch "Indicator Light"
   (`33 16 <1|0>`, `IndicatorLightController`); no read layout
   evidenced, so state is optimistic/unknown until set. Gated on the
   `indicator_light` family capability (H7121 only).
3. **Heater auto revision gate (coordinator level)** — the resolver
   spoke `"new"`/`"old"` while the builder only accepts `h7135_new`/
   `legacy`, so the variant could never resolve. Added
   `heater_auto_builder_variant()` (h7135 only); H7136/H7137/H7138/
   H713D/H713E now get `"h7135_new"` and `async_set_heater_auto` works
   with an explicit target; all other models still refuse. Deliberately
   **not** exposed in the mode select — the APK auto UI's
   target-temperature source is untraced, so offering it would invent
   a target.

**Stayed refused/blocked:** H5127 setters (pure builders only, no live
GATT caller; passive coordinator is advertisement-only; settling
evidence: BLE capture of the app opening H5127 settings); H5129 motion
(guard retained; no new evidence settles climate vs motion; settling
evidence: raw advertisement/scan-response captures across motion/light
states); H5089 wake/sleep (0x29/0x28) + RGB colour (`extra` field and
repeat/wake_time semantics untraced; no coordinator path; colour payload
not in the APK extract); H60B0 (nothing further wireable; all evidenced
native frames already wired); fan oscillation (`33 16` — refusal
retained: V1 encrypted fan session, handshake not in evidence, disagrees
with APK `33 1F 01`); other revision gates (H7135 goodsType/protocol
identity reads, H7132/H7133 auto, H7151 lock pro flag, H5083 version
gate, H7121 night-light value semantics, H7130 delay-off `0x11` vs
`0x26` variant rule, custom-mode schedules).

**Scope honesty:** Batch 3 worked the named items above. The other
~140 REVIEW_PARTIAL rows were not individually worked in this pass and
remain as they were; they are not claimed done.

## 4. Batch 4 — exact local routes + 89 omitted SKUs

Full detail: `patches/batch4-REPORT.md` (triage table for all 102 SKUs
verified present). New tests `tests/test_exact_routes_v068.py` (12 new).

**Newly recorded local routes (10 SKUs)** — all via the generic
govee-local-api LAN path (dependency table at pinned commit
`18aa5338fe3a`), recorded in one delimited block
`BATCH4_LAN_ROUTED_SKUS` in `const.py` and locked in by tests:
H1310, H618G, H61D4, H7030 (RGB+CT+bright+scenes, 0 seg, 2000–9000 K),
H60B3 (3 seg), H6861, H6871, R6871, R707A (0 seg), R1630 (4 seg).
R1630 corrects the coverage-details JSON, which wrongly said it had no
LAN dependency row. These are dependency-table records, not new BLE
routes — no new BLE transport was evidenced for any of them.

**Alias / Matter-only resolved: 0.** No batch SKU has an exact source
tying it to a wired sibling's pact/grammar/goods-type. Closest leads
recorded as blocked, not wired: R16D0 (Brady-Woods 1.8.0 pact-gated
BK-firmware row in `spec/devices.yaml`, grouped with H6076/H8076) and
H1162 family (Brady-Woods row mentioned) — pact values, support tier
and grammar not retrieved, so no alias registered. (One `browser.open`
on the Brady-Woods repo returned 404; not retried; those two stay leads
cited from PyPI 1.8.0 documentation, not a pinned-commit file read.)

**Blocked: 92 total** (all 13 route SKUs' local routes + 79 omitted).
Commonest blockers: APK asset listing only with no caller/serializer/
session (79 omitted SKUs); no row in the pinned LAN table (same 79); no
BLE advertisement layout/GATT caller for the meat probes (H5192/H5194/
H5196/H5199/H5610 — Kosztyk/lasswellt decoding is MQTT/cloud, not local
BLE) and H5210; gateway/RF-only H5023/H5024/H5026/H5054; H1250 zone
control re-verified still blocked (dead cloud toggles per homebridge
#1333, main panel segment 16 outside cloud range 0–15, LAN ptReal
ignored) despite the dependency table rowing it with 17 segments. H713D
verified already registered (`heater_h7135`), no change. Zero overlap
with Batch 1's 24 SKUs.

## 5. Batch 5 — qualify the 396 catalogue-derived basic profiles

Full detail: `patches/batch5-REPORT.md`. New tests
`tests/test_basic_qualification_v068.py` (12 new).

**Qualified: 374 / 374. Newly featured on BLE: 0. Still-blocked
(qualification): 0.** All 374 Queue QUALIFY rows have byte-identical
declared profiles except `name` — H617A grammar, power/brightness/
static only, RGB, segment_count 0, no CT/music/scenes/status/DreamView.
Cross-checks found nothing richer for any exact SKU: APK scope inventory
reads "APK membership only; not protocol/live-support/hardware proof"
for all 374 (incl. the 31 `rgbic.json` members — catalogue membership,
not a segment frame); teh-hippo 8.0.0-rc.77: 0 of the 374 appear in its
const.py or README table; no scene catalogue ships for any of them.
LAN is a separate transport: govee-local-api declares Kelvin for 223,
scenes for 216, segments for 58 of the 374 — already consumed per SKU by
`lan_coordinator.py:264-277` / `lan_light.py`, so no missing LAN work,
and LAN data was not copied into BLE profiles (no BLE frame evidence
exists for it). Upgrading any SKU would have meant inventing a grammar
on name/catalogue similarity, which is forbidden — 0 new profiles is
the correct, evidence-grounded outcome. Only change: a delimited
comment block in `const.py` recording the qualification + provenance.
Per-SKU hardware acceptance remains unverified for all 396 equally
(separate hardware track, not a qualification blocker).

## 6. What remains blocked / untouched

- **All-device goal: NOT finished.** 8 richer profiles blocked on
  missing grammars (Batch 1 §1); H6181 adapter/root wiring + owner
  qualification open; gateway partial (H5040/H5041/R5044/H5151/H5054,
  0xAC continuation framing, advertised gateway name, steady-state
  poll safety); H5901 valve live wiring (fail-safe proof required,
  never operated); meat probes, H5210, H5081, H1250/H601F/H1880 local
  routes; 79 omitted SKUs with no evidenced route; ~140
  REVIEW_PARTIAL rows not individually worked; fan oscillation and
  H5129 mapping refusals stand pending capture evidence.
- **Real-HA lifecycle: NOT run** (no HA module/Docker in sandbox);
  original script SHA unchanged; fixture-only `transport=None` fix
  staged in `tools/real_ha_lifecycle_transport_fixture.py`.
- **Hardware proof: none added.** H613E only, as before. No SKU is
  claimed working on real hardware.
- **Details JSON (5.4 MB) still not on GitHub** from the earlier push
  (HTTP 413); unrelated to this pass, still local only.
- **No push was made in this pass** (local only, per task limits).
  The merged tree is uncommitted in `~/workspace/govee-review/impl-0.6.8/`.

## 7. Merge notes (coordinator)

- Patches applied in order batch5, batch4, batch3, batch2, then batch1
  (all 5 check-applied cleanly against base individually). Batch 1
  conflicted with batches 2/5 on 3 files; resolved by hand:
  `const.py` (8 hunks, via `patch --fuzz`), `docs/COVERAGE-MATRIX.md`
  (16/17 hunks; hunk #1 hand-merged to the combined counts),
  `tests/test_coverage_matrix.py` (both hunks, rewritten to merged
  counts — see below). `.orig`/`.rej` files removed.
- Integration fixes by the coordinator (all in the merged tree, suite
  re-verified after each): added the 6 batch-1 music-variant names
  (`H6117/H6127/H617F/H618A/H619A/H61E5_MUSIC_VARIANTS`) to the stub
  in `tests/test_exact_routes_v068.py` (batch 4's stub predated batch
  1's const.py imports); updated count pins to merged values in
  `tests/test_coverage_matrix.py` (EXPLICIT 58, EXPERIMENTAL 20,
  CATALOGUE 382, portable 61, homebridge 321, EVIDENCED_WIRED 175,
  NO_LIVE_LOCAL 19) and `tests/test_basic_qualification_v068.py`
  (catalogue 382; richer-remaining 8; family-verdict models 382);
  updated the Batch 5 comment block to note 14 of its 22 richer
  neighbours have since been ported.
- Regenerated `docs/COVERAGE-MATRIX.md` + `docs/counts.json` with
  `tools/generate_coverage_matrix.py` from the merged tree (headline
  175/382/19, arithmetic 175+382+19=576, offline tests 887 methods /
  48 files). Buckets verified disjoint by the suite.
- Batch 1 first attempt produced analysis only (stopped on a runtime
  execution-risk notice on plain git-clone output + a mistaken belief
  the suite needed the Kaitai compiler). Redo dispatched with the
  correction: the suite runs without `kaitaistruct` (coordinator
  verified 764 OK in the base clone), and grammar ports are pure
  Python. Same notice also fired for batches 2/4/5 on benign git
  output; they proceeded under this task's explicit authorization for
  this repo/commit. Nothing was pushed.
- Batch 1 note: `H7020` generated-file validation was hand-widened
  (counts {1,2,8,16,23,24}) per hippo's speculative `.ksy`; no
  `.ksy`/compiler exists in-repo — flagged in `patches/batch1-REPORT.md`
  §8 as a follow-up, not hidden.

## 8. Files

- Merged working copy: `~/workspace/govee-review/impl-0.6.8/` (base
  `063866a0`, uncommitted; full suite 887/887 green).
- This report: `~/workspace/govee-review/impl-0.6.8/REPORT-IMPL-2026-12-13.md`
- Per-batch patches + reports: `~/workspace/govee-review/impl-0.6.8/patches/`
  (`batch{1,2,3,4,5}.patch`, `batch{1,2,3,4,5}-REPORT.md`).
- Per-batch clones: `~/workspace/govee-review/impl-children/batch{1,2,3,4,5}/`
- Inputs: `~/workspace/govee-review/impl-0.6.8/inputs/` (Details JSON,
  by-device MD, hippo-7a9b07a research clone — not shipped).
