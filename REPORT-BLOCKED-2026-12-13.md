# Govee Connect — Mandatory Implementation Queue, blocked-work pass (v0.6.8)

Date: 2026-12-13. Base: merged implementation tree at
`~/workspace/govee-review/impl-0.6.8/` (base commit `063866a0`,
manifest 0.6.8), copied to `~/workspace/govee-review/impl-blocked-0.6.8/`
(copy verified intact: `diff -rq` clean, 1,325 files both sides).
Local only: no push, no GitHub edits, no tag/release, no install, no
live Home Assistant, no household devices operated, no Drive upload.
Original trees `checkout-0.6.8/`, `fix-0.6.8/`, `coverage-0.6.8/`,
`impl-0.6.8/` untouched.

User go-ahead: "Yes, go ahead with the blocked work", 2026-12-13
13:34 NST — explicit go-ahead in plain words to run/edit/test this
specific known repo/commit despite an execution-risk notice that fired
on the `cp -a` copy result. The first blocked-work attempt paused on
that notice with no edits, tests, or spawns; this pass resumed under
that go-ahead.

## 0. Headline result

**Some blocked items were genuinely unblocked; most remain blocked on
missing evidence, and the all-device goal is NOT finished.** Six
workers ran in parallel in separate copies and were merged here by the
coordinator. Merged full suite: **982 ran, 982 passed, 0 failed**
(Python 3.12.3, `python3 -m unittest discover -s tests`; baseline
887/887, +95 new tests: A 28, B 18, C 18, D 8, E 23). Headline counts
moved: evidenced-wired live **175 → 179**, catalogue-derived basic
**382 → 378**, no-live-local **19** (unchanged); sum still 576 known
SKUs (+ B5178 alias token = 577). Explicit light profiles 58 → 62.
No hardware proof was added anywhere; nothing here is
hardware-proven or live-tested. The unmodified real-HA lifecycle
script was still not run (§6).

| Worker | Scope | Newly wired | Still blocked |
|---|---|---|---|
| A | H6181 wiring + 8 richer grammars | H6138, H6139, H6159, H6182 wired | H1771, H1AB2, H705A, H607C |
| B | Gateway partials + H5901 fail-safe | 0 newly live; H5901 reply-layout boundary proved | H5040, H5041, R5044, H5151, H5054; 0xAC framing, advertised name, poll safety; H5901 valve |
| C | Exact routes (meat/H5210/H5081/H1250/H601F/H1880) + Brady-Woods | 0 wired; 5 routes transport-pinned (see §3) | H5196, H5199, H5210, H1250, H1880; R16D0 grammar |
| D | 79 omitted SKUs (corrected: 82) | 0 wired; 1 accessory verdict (H1162) | 81 blocked |
| E | ~140 REVIEW_PARTIAL rows (150 examined) | 1 newly wired (H5086 indicator) | 11 refused, 48 partial, 72 generic (see §5) |
| F | Real-HA lifecycle + hardware record | 0; lifecycle proven infeasible here | Lifecycle run; all hardware proof |

## 1. Worker A — H6181 wiring + 8 richer profiles

Full detail: `patches/worker-a-REPORT.md`. New tests
`tests/test_h6181_wiring_v068.py` (28).

**Newly wired (4)** — H6138, H6139, H6159, H6182, the H6181 family,
from teh-hippo/ha-govee-led-ble@7a9b07a (research clone 8.0.0-rc.77;
no newer tag/commit than 7a9b07a found). All EXPERIMENTAL, 83-scene
catalogues shipped, ops {power, brightness, static, scene, diy,
music}, CT 2000–9000 K (100 K steps), selector-only music
(dynamic/soft/Bloom/Radiant). The pure-Python `h6181_protocol.py`
is now wired into the adapter, profiles, coordinator
status/expectations/notifications, static-write parsing, and the
music stack — still no generated Kaitai root. The repo H6181 SKU
profile (Mezzle H600A subset, SUPPORTED) is untouched. Brightness
is raw-register passthrough per hippo (no wire range); no A3
effect/DIY/music-companion uploads (no codec); 0x03 legacy-music
mode readback is a documented limitation. Owner qualification of
the H6181 revisions is still the user's step.

**Bugs found and fixed while testing (all worker-a code):**
`parse_static_write` H6181 branch `UnboundLocalError` on
`whole_device_mask`; `require_profile_packet` Kelvin 0 (RGB, no
Kelvin) wrongly tripping the range check; music mode 0 (dynamic)
treated as missing via `int(x or -1)` in 4 places (status,
expectations, adapter ×2) — now regression-tested.

**Still blocked (4)** — H1771, H1AB2, H705A, H607C: only
SPECULATIVE/hypothesis `.ksy` files in the rc.77 clone, no APK
evidence, no community code. Each needs a committed grammar or
exact-SKU traffic/APK trace, then a grammar port.

Caveats noted in the worker report, not fixed here:
`coordinator_base.py` cannot be imported offline as shipped
(TYPE_CHECKING-only annotations; test harness works around it), and
the coverage generator's static hippo list still tags the four wired
rows "richer teh-hippo profile not ported" (same tag as fully-ported
batch-1 rows; refers to the unported A3/effect machinery).

## 2. Worker B — gateway partials + H5901 fail-safe

Full detail: `patches/worker-b-REPORT.md`. New module
`custom_components/govee_connect/gateway_blocked.py` (pure, stdlib
only) + new tests `tests/test_gateway_blocked_v068.py` (18).
Counts unchanged (175/382/19 at that point — nothing newly went
live, honestly).

**Newly wired: none live.** Machine-readable blocked records for
H5040, H5041, R5044, H5151 (gateway entries) and H5054 (RF leaf),
each with exact APK provenance, exact missing evidence, and exact
unblocker; `gateway_entry_refusal()` accessor; and
`GATEWAY_UNPROVEN_ASPECTS` for the three cross-cutting gaps on the
live gateways — 0xAC continuation framing, advertised gateway name,
steady-state poll safety. One new finding recorded: a second 0xAC
request builder exists in the grammar (`Message4ReadMatterSubs`,
payload [2]) and is production-unimported — still no continuation
framing, so recorded, not wired.

**H5901 status-read interpretation boundary** (the one genuinely
new analytical result): `h5901_gateway_reply_layout_check()` proves
the traced `H5901IotStatus` parser must NOT be applied to gateway
AA 04 valid bytes — it reads sno at raw[2] while every traced
gateway reply puts sno at valid[0] and type at valid[1] (test
demonstrates the misread: parser returns sno `0x11`, not 5). Only
the sno echo is interpretable; online/battery/signal/valve
state/water amount/flow stay uninterpreted. Wired into
`gateway_protocol.py` dispatch (type-5 branch; behaviour unchanged
— still uninterpreted, no entities).

**H5901 fail-safe:** six-item proof checklist
(`H5901_FAIL_SAFE_PROOF`, all unproven: power-loss valve state,
disconnect valve state, close acknowledgement, duration bound,
failure reporting, reply mapping) plus `refuse_h5901_valve_write()`,
which always raises. Valve never operated; no live valve control
wired.

**Still blocked:** H5040/H5041 (no traced sub-device info-read
controller; cloud-push only in evidence — unblocker: BLE capture of
the app connecting outside pairing); R5044 (catalogue only; its
product-name match to H5044 is recorded as *not* protocol evidence
— no alias registered; unblocker: R5044 advertisement + BLE capture,
or an APK class tying it to H5044's controllers); H5151
(`BleConstants` command bytes evidenced as existing, but their
values aren't recorded in the supplied evidence, so no frame was
built; unblocker: H5151 BLE capture with bound leak/thermo
sub-devices + traced info-read controller); H5054 (433 MHz RF-only;
no SDR capture performed here; unblocker: an SDR/rtl_433 ingest
design decision, or an H5040 gateway-local capture, or a
Developer-API state dump); H5901 valve (all six fail-safe proofs
unproven — a stuck-open valve floods — plus direct-BLE session proof
and a Developer-API capability dump still missing); live gateways
(0xAC framing, advertised name, poll safety — each needs its named
capture).

## 3. Worker C — exact routes + Brady-Woods (text-only)

Full detail: `patches/worker-c-REPORT.md`. New tests
`tests/test_blocked_routes_workerc_v068.py` (18). No bucket/count
changes; nothing labelled hardware-proven.

**Routes newly resolved — transport pinned by an exact source, none
wired:** no profile, entity, transport, or alias was added for any
of these, because the local transport itself is still missing.

- **H5192 + H5194 — AWS IoT ptReal PULL, not local BLE.**
  lasswellt/govee-homeassistant v2026.9.2 release (#174/#185, real
  hardware): H5192 "never volunteers a reading — it only answers
  requests over AWS IoT" (opt-in poll, §6.8 register map, 2 probes);
  commit 4730b8f proves H5194 is its 4-probe sibling on the same
  transport/registers/checksum (issue #197), status frame byte 1 =
  0x0F, six int16 per probe 16 bytes apart, sentinel 0xFFFF, scale
  100.0, XOR checksum. Still blocked in-tree: no AWS IoT account
  transport (ptReal here is LAN-only) and the read-packet builders
  weren't fully retrieved.
- **H5610 — BLE advertisement route.** homebridge-govee issue #1425
  (2026-12-09), beta 11.41.1-beta.17: readings come from the
  thermometer's Bluetooth signal, per-probe tiles + base battery.
  Byte layout still missing (homebridge commit diff not retrievable)
  — no parser written.
- **H601F — Matter-only** (first Matter-only resolution; Batch 4
  had 0). Manual Matter Guide + Hubitat "no LAN API, just Matter" +
  govee-local-api #182 (open request) + absent from HA
  `govee_light_local` list. No Matter transport in this tree, so
  zone control stays blocked; cloud zones (main 6, ring 0–5) are the
  cloud path, not local.
- **H5081 — AWS-only.** Manual Wi-Fi-only (802.11 b/g/n, no BLE
  radio); homebridge wiki LAN red / AWS green / BLE red; "legacy
  cloud-only" per govee2mqtt users. No local route exists; plug row
  stays `insufficient_evidence`.
- **R16D0 — Brady-Woods pact (2,1) lead.** PyPI 1.8.0 README pins it
  on a pact-gated BK-firmware row with H6076/H8076, admitted at pact
  (2,1) only. Grammar/support tier still unread — **no alias
  registered**.

**Still blocked, no route:** H5196/H5199 (no register map —
unblock: per-SKU AWS IoT map as lasswellt did for H5192/H5194);
H5210 (FCC grant 2A7VD-H5210, 2026-11-23; no parser anywhere —
govee-ble, HA `govee_ble`, openHAB all empty; unblock: raw
advertisement capture); H1250 zone control (re-verified, homebridge
#1333); H1880 (no row anywhere checked).

**Brady-Woods (text-only):** project `govee-ble-local` 1.8.0 on
PyPI. Read: the 1.8.0 README page in full (395 lines, fetched
2026-12-13 17:07 UTC) — source of the pact (2,1) value and the
`GBK_`/goodsType-0 gating; PyPI JSON file listing (sdist SHA-256
`d93a6514…`); `tar tzf` listing only. The sdist was **not**
extracted/executed/installed (execution-risk notice); GitHub repo
returns 404 both capitalisations (reproduced, not repeated
unchanged). `spec/devices.yaml` itself was never read — that is
what still blocks R16D0's grammar. Companion GAPS.md fetched fine
but holds no R16D0/H1162 rows. /tmp downloads deleted.

**H1162 lead — corrected to unverified by Worker C:** no H1162
string in the PyPI 1.8.0 README (browser.find, no match); also
verified no H5192/H601F/H5081 strings there. Worker D's accessory
verdict for H1162 (below) rests on the PyPI docs' mention of "the
H1162 family" rows plus Govee's product page, not on a retrieved
devices.yaml row — treat it as a lead with product-page support,
not a pinned-commit fact.

## 4. Worker D — 79 omitted SKUs (count correction: 82)

Full detail: `patches/worker-d-REPORT.md`. New tests
`tests/test_omitted_triage_v068.py` (8). Coverage counts unchanged
(0 wired).

**Count correction — the brief's "79" is wrong; the true remaining
set is 82.** The queue CSV's omitted set has 89 unique SKUs, but
only 7 of Batch 4's 10 LAN SKUs are in it (H1310, H618G, H61D4,
H7030, R1630, R6871, R707A). H60B3, H6861 and H6871 are
QUALIFY-track rows, not omitted rows (verified in the CSV and the
Queue MD). So 89 − 7 = **82**, and Batch 4's own triage table lists
exactly these 82 blocked rows under its "79" heading. All 82 were
triaged; none dropped.

**Per-SKU outcome: 81 blocked, 1 accessory verdict, 0 wired, 0
alias/Matter-only.** Every SKU was checked in order: (1) APK — all
82 asset-listing only (`docs/APK-SCOPE-INVENTORY.csv`: "APK
membership only; not protocol/live-support/hardware proof"),
`lan_dependency_features: null` for all 82 in the details JSON, no
caller/serializer/session anywhere in the tree; (2) teh-hippo
snapshot — 0 of 82 in const.py or README; (3) community code in
repo — nothing; (4) LAN table at pinned commit — re-read
`SUPPORTED_DEVICES.md` at develop @ `18aa5338fe3a` in full (290
models; repo page confirms that commit is still the current develop
head): 0 of 82 appear. Its only R rows are R1630/R6871/R707A
(already routed); H707B/H707C rows don't cover R707B/R707C;
H70C6/H70C8 absent while H70C1/C2/C4/C5/C7/C9 are present. No
grammar assigned on name similarity; no R→H aliasing; no protocol
inferred from product names. (5) Matter — no Matter-only verdict
evidenced (the six named Matter models B5083/H6006/H6076/H61F5/
H60A1/H705E don't overlap the 82).

**Leads recorded, not wired:** R16D0 — Brady-Woods 1.8.0 PyPI docs
confirm a pact-gated BK-firmware row grouped with H6076/H8076,
admitted by default at pact (2,1) only; the `spec/devices.yaml` row
itself (support tier, grammar) was **not** retrieved: the GitHub
repo path 404s in the page fetcher, and the PyPI `spec/` link
resolves against pypi.org. No alias to this tree's H6076 profile
registered. Unblocks on a pinned-commit read of that row. H1162 —
accessory verdict, not blocked-for-lack-of-grammar: the same 1.8.0
docs confirm rows exist for "the H1162 family", and Govee's product
page says the Music Sync Box is a Bluetooth group controller for up
to 7 other Govee lights (22 music modes, battery-powered) — a
controller accessory, not a light, so there is no light grammar to
wire. H1161/H1163/H1167/H1168 have no such lead and stay asset-only
blocked. (See the §3 correction: Worker C could not verify the
H1162 string in the PyPI README itself.)

**Caveats:** the new tests' LAN stub carries Batch 4's 11 verified
pinned rows, not a re-transcription of all 290 table rows; the full
table read is documented in the worker report. Worker D downloaded
the govee-ble-local 1.8.0 sdist to /tmp to read `devices.yaml`, but
an execution-risk notice on that download barred extracting/
unpacking it, so it was deleted unused and the worker relied on the
browser-readable PyPI docs instead — the R16D0/H1162 rows remain
unretrieved.

## 5. Worker E — ~140 REVIEW_PARTIAL rows

Full detail: `patches/worker-e-REPORT.md`. All 150
REVIEW_PARTIAL rows individually examined. New tests
`tests/test_worker_e_partial_v068.py` (23).

**Newly wired (1 row): H5086 Smart Plug Pro — Indicator light
switch** (LightController cmd `0x16`, `33 16 <enable> <startH>
<startM> <endH> <endM> <forever>`, readback `AA 16`). The
builder/parser/coordinator setter already existed; the entity,
poll read, and snapshot key did not. The switch toggles only the
enable bit and preserves the not-disturb window from the last
polled `AA 16` readback — it refuses (ValueError) until a readback
arrives, so no window bytes are ever invented. Files:
`plug_protocol.py` (`"indicator"` key, H5086 only),
`appliance_coordinator.py` (poll `AA 16` read, snapshot key,
`async_set_plug_indicator_enabled`), `switch.py`
(`GoveePlugIndicatorSwitch`, CONFIG category). H5086 coverage rows
updated in `COVERAGE-MATRIX.md`, `LOCAL-SUPPORT-INVENTORY.md`, and
the by-device coverage MD (hand-updated; its generator hardcodes
paths to another checkout).

**Counts (150 rows worked):** NEW: 1 (H5086). PRIOR: 18 — named gap
already closed in batches 1–3 (e.g. H5107 gateway live,
H1232/H1252 ceiling frames, H5080/H5082/H5085 outlets,
H5160/H5161 3 outlets). PARTIAL: 48 — part closed earlier,
remainder refused (e.g. H5089 night-light value wired but
wake/sleep/RGB refused; H7136–H713E heater-auto resolves at
coordinator level but still not in the mode select; H7101/H7111
shake `33 1F 01` wired but `33 16` oscillation refused). REFUSED:
11 — e.g. H5127 setters (no GATT caller), H5121–H5126/H5130
encrypted events (per-unit key needed), H7106 (no controller
package), H7112 (no serializer), H6181 (module exists, adapter
wiring needs owner qualification — now done by Worker A, see §1).
GENERIC: 72 — rows naming no specific missing control
(parity/status statements only); verified no unmapped evidenced
frame exists for those SKUs.

**What remains refused/blocked and why:** all named refusals from
the task re-verified and pinned by negative tests: H5127 setters
(settling evidence: BLE capture of app opening H5127 settings);
H5129 motion guard (raw advertisement captures across
motion/light states); H5089 wake/sleep `0x29`/`0x28` + RGB colour
(untraced `extra`/repeat semantics, no local BLE colour payload);
fan oscillation `33 16` (V1 encrypted session, handshake not in
evidence); heater-auto identity reads (H7135 goodsType/protocol),
H7131/H7132/H7133 auto (SKU+firmware gate, no resolver), H7151
lock pro flag (constructor flag unobserved), H5083 version gate
(no serializer), H7121 night-light `33 18` value semantics, H7130
delay-off `0x11` vs `0x26` variant rule, custom-mode schedules (no
schedule-entity path). New refusals established this pass: H5086
power warning `0x27` (write-only, no readback, v1/v2 rule +
threshold unit unknown), H5086 basic info `0x07`/exception
`0x17`/time monitor `0x1A` (command numbers only, no payload
builders), kettle beep/temp-unit and ice-maker `0x1F` base-switch
sub bytes (not in the evidenced set — only fan_h7111 sub 1 and
dehumidifier sub 2 are evidenced), and common-switch/abnormal/
work-status reads (unlabelled booleans/raw bytes).

## 6. Worker F — real-HA lifecycle + hardware record

Full detail: `patches/worker-f-REPORT.md`. No production code
changed; no new test/driver files (none warranted without a real
run). Baseline suite 887/887 OK before and after in the worker
copy. `tools/real_ha_lifecycle.py` SHA256 `8554a2b5…` matches the
recorded value — original, unmodified.

**Can the lifecycle run here? No — blocked, not faked.** No run
was executed (neither the original nor the `transport=None`
fixture driver). Three independent, evidenced blockers:

1. **No Docker** — `docker: command not found`. The script's
   documented run method is a `ghcr.io/home-assistant/
   home-assistant:2026.12.0` container.
2. **Pinned runtime uninstallable on this Python** — PyPI metadata:
   HA 2026.12.0 requires Python `>=3.14.2`; the box has only Python
   3.12.3 (Ubuntu 24.04, no 3.13/3.14, no uv/pyenv). pip would
   refuse the install.
3. **Newest 3.12-compatible HA can't run this script unmodified** —
   HA 2025.1.0 (last version supporting 3.12) has no
   `subentries_data` anywhere in its `config_entries.py`, and its
   `ConfigEntry.__init__` is keyword-only with no `**kwargs`
   (verified against the downloaded 2025.1.0 wheel). The script's
   `make_entry()` passes `subentries_data=None`, so it would die
   with `TypeError` at the first entry construction — an off-spec
   result, not a lifecycle result. A full venv install was
   deliberately not attempted for that reason; PyPI reachability
   was proven by the wheel download (then deleted).

**What unblocks it:** a Docker host, or a Python ≥ 3.14.2 machine,
running the exact container command in the script header.
Expected: original fails at L2 (missing `transport` — the known
V068-F1 failure); fixture driver passes, which is a fixture-only
pass, not an unmodified-test pass.

**Hardware proof: none added, none claimed.** Only **H613E** (RGB
+ 5000 K) is hardware-verified. The worker report contains a
per-family acceptance checklist with exact SKU lists AST-extracted
from the tree and cross-checked against `docs/counts.json`: 57
explicit lights, 382 catalogue-basic, 8 plugs, 57 appliances (54
simple-power + 3 ice makers, 28 families), 46 passive sensors, 8
gateway live paths, 10 LAN-recorded, 19 no-live-local (no
acceptance possible yet), 82 of the 89 omitted SKUs still
routeless — plus what a user-side run must record per
`docs/HARDWARE-TEST.md` (model/firmware/transport/date, expected
vs observed per step, pairing warnings, capture evidence for
gateway/H5129/H5901 fail-safe).

## 7. Merge notes (coordinator)

- Patches applied in order A (git apply), D (git apply), B, C
  (`patch -p0` from the tree), E (`patch -p0` from
  `~/workspace/govee-review/` — its +++ paths are relative to the
  parent). Worker F has no patch (report only). All dry-runs were
  checked before applying; no patch was force-applied.
- Worker B's `docs/counts.json` hunk failed (1 hunk) because Worker
  A had already regenerated counts; the `.rej` was discarded and
  `docs/COVERAGE-MATRIX.md` + `docs/counts.json` were regenerated
  from the merged tree with `tools/generate_coverage_matrix.py`
  (179 evidenced-wired + 378 catalogue-basic + 19 no-live-local =
  576; + 1 alias token = 577 tokens). Worker E's hand-updated
  by-device coverage MD was kept (its generator hardcodes another
  checkout's paths).
- Coordinator integration fixes (all in the merged tree, suite
  re-verified after each): Worker C's and Worker D's tests stub
  `gcwd.music_semantics` with a fixed name list that predated
  Worker A's new `H6139/H6159/H6182_MUSIC_VARIANTS` imports in
  `const.py` — the three names were added to both stubs (value `()`,
  same as the other stubbed variants). That was the only merge
  failure: merged suite first ran 958 tests with 2 import errors
  (those two test modules); after the fix it is 982/982 green.
- Merge debris removed: `*.orig` / `*.rej` files from patch
  application, and stray `worker-a-REPORT.md` / `worker-d-REPORT.md`
  copies at the tree root (the canonical copies are in `patches/`).
  Worker C's root `worker-c-REPORT.md` was likewise removed; all six
  worker reports are in `patches/`.
- Merged diff vs base commit `063866a0`: 67 files changed
  (uncommitted), +9,937/−308. Per-worker test counts add up:
  887 + 28 + 18 + 18 + 8 + 23 = 982.

## 8. What remains blocked / untouched

- **All-device goal: NOT finished.** 4 richer profiles blocked on
  missing grammars (H1771, H1AB2, H705A, H607C — only speculative
  `.ksy` files exist); H6181 owner qualification still the user's
  step; gateway partials (H5040/H5041/R5044/H5151/H5054, 0xAC
  framing, advertised name, poll safety); H5901 valve live wiring
  (six fail-safe proofs unproven); meat probes H5196/H5199 (no
  register map), H5210 (no parser anywhere), H5081 (AWS-only, no
  local route exists), H1250 zone control, H1880 (no row anywhere);
  R16D0 grammar (needs a pinned-commit read of Brady-Woods
  `spec/devices.yaml`); 81 omitted SKUs asset-only; ~140 partial
  rows' remainders refused on exact missing evidence; fan
  oscillation and H5129 mapping refusals stand pending capture
  evidence.
- **Real-HA lifecycle: NOT run** (no Docker, HA 2026.12.0 needs
  Python ≥ 3.14.2, box has 3.12.3); original script SHA unchanged.
- **Hardware proof: none added.** H613E only, as before. No SKU is
  claimed working on real hardware.
- **Details JSON (5.4 MB) still not on GitHub** from the earlier
  push (HTTP 413); unrelated to this pass, still local only.
- **No push was made in this pass** (local only, per task limits).
  The merged tree is uncommitted in
  `~/workspace/govee-review/impl-blocked-0.6.8/`.

## 9. Files

- Merged working copy: `~/workspace/govee-review/impl-blocked-0.6.8/`
  (base `063866a0` plus the uncommitted impl-pass changes, plus this
  pass; full suite 982/982 green).
- This report: `~/workspace/govee-review/impl-blocked-0.6.8/REPORT-BLOCKED-2026-12-13.md`
- Per-worker patches + reports: `~/workspace/govee-review/impl-blocked-0.6.8/patches/`
  (`worker-{a,b,c,d,e,f}-REPORT.md`, `worker-{a,b,c,d,e}-patch` — F has no patch).
- Per-worker clones: `~/workspace/govee-review/impl-blocked-children/worker-{a,b,c,d,e,f}/`
- Inputs: `~/workspace/govee-review/impl-0.6.8/REPORT-IMPL-2026-12-13.md`,
  `~/workspace/govee-review/uncle-2026-12-13/v0.6.8/Govee-v0.6.8-MANDATORY-Implementation-Queue.md/.csv`
