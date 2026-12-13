# Batch C FINAL — gateway/sensor capture-bound routes, final trace

2026-12-13. Base: `~/workspace/govee-review/blocked-routes-final/`
(head b8061b61, 1097/1097). Work copy:
`~/workspace/govee-review/blocked-final-children/batchC/`.
Local only: no push/install/live HA/Drive. No valve/heater operated,
no factory/reset writes, no frame/layout invented.

Routes traced: H5040/H5041/R5044/H5151, H5054/H5023/H5024/H5026,
H5129 motion advertisement, H5127 status extras, H5089 steady RGB,
H1250 zones, H5901 live valve frame.

## Verdict

**Nothing new became evidenced. No code change.** Every route below
remains blocked on exactly one capture/APK-trace artifact, named
per route in the write-up-ready help-request text (§3) for the uncle
AI, who has APK/capture access we do not. The existing refusals,
diagnostic entities and guarded controller stay exactly as shipped
in the blocked-routes pass (REPORT-BLOCKED-ROUTES-2026-12-13.md,
REPORT-BATCHC.md, REPORT-BATCHD.md, REPORT-BATCHB.md).

## 1. Final trace — sources checked (this pass, fresh)

- Whole `~/workspace/govee-review/` tree, deduplicated by content
  hash: 18,551 text files → 1,426 unique contents (the rest are
  copies of the same trees across impl/fix-all/continue/blocked
  children). Every unique line mentioning any of the 13 models was
  diffed against the lines already in this tree; the novel lines
  are older wordings of the same classifications/refusals (uncle
  v0.6.6 review, Cannot-Do handoff, coverage Details JSON rows,
  batch patches). **No untraced caller, serializer, frame, GATT
  UUID, advertisement layout or BleConstants value appears in any
  of them.** Parallel `blocked-final-children/batchA|batchB` copies
  were excluded (concurrent work, not evidence).
- Uncle `uncle-2026-12-13/5b22814/` — all 7 files read: queue and
  coverage rows for all 13 models are classification only
  (PURE_GRAMMAR_ONLY / NO_DEDICATED_LOCAL_REGISTRY /
  DISPUTED_SENSOR_MAPPING / LAN_DECLARATION_ONLY; H5089/H5127
  WIRED with the same RGB/extras remainder). No new caller,
  serializer, session or capture for any route here. Also the
  wider uncle set (v0.6.6/v0.6.8 reviews, Cannot-Do handoff,
  EXTENSIVE-HANDOFF) via the dedupe sweep above.
- Inputs: `impl-0.6.8/inputs/` + `impl-blocked-0.6.8/inputs/`
  (Device-Coverage-Details.json, Device-by-Device-Coverage.md,
  details068.json) — rows/boundaries for all 13, classification
  and capture-needed text only. **teh-hippo 7a9b07a tree: zero
  hits for all 13 models** (text search, both input copies).
- In-tree: `blocked_routes.py`, `gateway_blocked.py`,
  `gateway_protocol.py`, `gateway_coordinator.py`,
  `h5901_valve.py`, `apk_trace_protocol.py`,
  `sensor_family_protocol.SOURCE_ONLY_BOUNDARIES`,
  `community_family_protocol.REFUSALS`, docs
  (LOCAL-SUPPORT-INVENTORY, APK-SCOPE-INVENTORY.csv — family rows
  are categories/sku_ic membership only, EVIDENCE-LEDGER,
  COVERAGE-MATRIX), REPORT-BATCHA/B/C/D and
  REPORT-BLOCKED-ROUTES-2026-12-13.
- Alias/sibling checks specifically re-run: R5044≠H5044 (name
  match only, no alias), B5023≠H5023 (rtl_433 protocol 192 row is
  B5023/H5054, not H5023), H1232/H1252 ceiling zone frames
  (`33 05 15 …`, `33 30 …`, lasswellt #223) are evidenced for
  those SKUs only and explicitly must not be assigned to H1250,
  H5075 climate fixture ≠ H5129 motion layout, H5042/H5043/H5044
  gateway layouts must not be inherited by H5040/H5041/R5044/H5151.

## 2. Per-route result (one line each)

- **H5040** — still blocked. Cloud-push-only sub-device state;
  H5054Msg shape parsed verbatim, leak unknown, no push transport,
  no entity. Needs gateway-local trace (§3.1).
- **H5041** — still blocked. Main-model/asset listing only;
  sub-device families unknown (§3.2).
- **R5044** — still blocked, no alias to H5044 (§3.3).
- **H5151** — still blocked. BleConstants values appear nowhere in
  supplied evidence; no frame built (§3.4).
- **H5054** — still blocked. 433 MHz RF-only leaf; rtl_433 decode
  upstream is not an in-integration path; no SDR ingest (§3.5).
- **H5023/H5024** — still blocked. `needBle=false` 433 MHz leaves
  via H5040; no BLE advertisement exists to parse (§3.6).
- **H5026** — still blocked. Catalogue/UI only; transport itself
  unproven (§3.7).
- **H5129 motion advertisement** — still blocked (settings cmds
  0x01/0x03 already wired experimental; climate stays unverified
  diagnostic; no motion coverage claimed) (§3.8).
- **H5127 extras** — still blocked for the remainder only (state
  triple, target exclusion, radar UI range/unit, config units,
  readable BLE SW version; setters already wired experimental
  read-first/readback) (§3.9).
- **H5089 steady RGB** — still blocked (switch/value/total +
  wake/sleep toggles wired; steady colour payload untraced;
  lasswellt RGB is account/AWS, not local BLE) (§3.10).
- **H1250 zones** — still blocked (whole-light LAN shipped;
  zones refused; LAN ptReal ignored in evidence, cloud toggles
  dead) (§3.11).
- **H5901 live valve** — still blocked. Diagnostic AA 04 entity +
  guarded direct-BLE controller coded; gateway valve writes
  refused (no sno-addressed frame traced — none constructed);
  no live direct-BLE session (identity/GATT/read-reply layouts
  untraced) (§3.12).

## 3. Write-up-ready help-request text for the uncle AI

Copy from here. Each item is self-contained: what we have, the
single exact artifact needed, what it must contain, and why that
unblocks us. Static APK trace is preferred wherever it can settle
the question; a capture is the fallback. Please do not send
account credentials, and for H5901 do not operate a valve on a
live water supply for this — a static trace settles it.

### 3.1 H5040 gateway (433 MHz sub-devices H5023/H5024/H5054)

We have: APK `com.govee.gateway` H5040DeviceModel/SkuH5040;
leaves pair through it with `needBle=false`; sub-device state
reaches the app via cloud push only in our evidence (the one
traced shape, `com.govee.gateway.push.H5054Msg`
device/sku/message/warnTime, is parsed with leak state unknown —
`message` semantics untraced, and we have no push transport).
We need **one** of:
(a) APK trace: any controller/class that reads sub-device info
from an H5040 **outside pairing** — class name, command byte(s),
request payload construction, reply parser/layout, and the
transport it runs over (BLE GATT UUIDs or LAN), plus the
advertised BLE name/identity if BLE; or
(b) BLE capture of the app connecting to a real H5040 outside
pairing containing: advertisement + scan-response hex, GATT
service/characteristic UUIDs, every write/notification frame in
order, which bound sub-device (SKU + sno/id) each frame concerns,
the app screen state at the time (dry/wet, open/closed, motion),
and gateway + leaf firmware versions.
Why: without a traced info-read controller/layout/identity we
cannot register a gateway entry without inventing the protocol;
the H5042/H5043/H5044 layouts must not be inherited by name.
This one artifact also unblocks H5023/H5024/H5054 local reads.

### 3.2 H5041 gateway

We have: H5041MainModel/SkuH5041 and asset listing only; we do
not even know which sub-device families it serves. We need the
same artifact as H5040 §3.1(a)/(b) for an H5041, **plus** the
list of sub-device SKUs/families the APK binds to H5041 (class
or config evidence). Why: entry, enumeration and entity mapping
all depend on the served families; guessing them would create
wrong entities.

### 3.3 R5044 gateway ("Smart Gateway 1s")

We have: catalogue row only. The product name matches H5044,
which is not protocol evidence, so we register no alias. We need
**one** of: (a) an APK class/config tying R5044 to specific read
controllers (ideally showing whether it reuses the traced H5044
controllers or has its own), or (b) advertisement + BLE capture
on a real R5044 as in §3.1(b). Why: a single class reference
settles whether the existing H5044 path applies; without it,
aliasing by name risks sending H5044 frames to different
hardware.

### 3.4 H5151 Bluetooth Wi-Fi gateway (leak/thermo sub-devices)

We have: APK `h5151` BleConstants command bytes are *named* in
our evidence but their **values appear nowhere** in anything
supplied to us, plus ble/controller version/MAC/light
controllers and leak/thermo sub-device UI (LeakSubInfo fields).
No sub-device info-read controller is traced. We need **one**
of: (a) the BleConstants values themselves with the caller that
sends each one outside binding (class + method + payload
construction + reply parser), or (b) BLE capture outside binding
with a bound leak and/or thermo sub-device containing:
advertisement hex, GATT UUIDs, all frames in order, the bound
sub-device SKU/sno, dry→wet (and temperature) transitions with
timestamps, and firmware versions. Why: named constants without
values cannot become frames; the info-read layout is what turns
a bound H5830-class leaf into a live entity through this gateway.

### 3.5 H5054 water-leak leaf (433 MHz RF-only)

We have: no BLE/Wi-Fi radio on the sensor; rtl_433 protocols
192/231 decode it upstream; Developer-API `bodyAppearedEvent`
never delivers leak state; cloud-push shape parsed, semantics
unknown. We need **one** of: (a) the H5040 gateway-local artifact
in §3.1 (preferred — settles H5023/H5024 too), (b) a
Developer-API capability/state dump from a real account showing
a live leak value changing dry→wet (field names + values, no
credentials), or (c) the H5054Msg `message` field's value set
and semantics from APK trace (what values mean wet vs dry vs
low-battery), which would at least make the push shape
interpretable if a transport is ever added. Why: SDR/rtl_433
ingest is a hardware/design decision for this integration, not
something a capture alone settles; (a)/(b)/(c) are the paths
that fit the existing transports.

### 3.6 H5023 contact / H5024 motion (433 MHz leaves via H5040)

We have: APK SkuH5023/SkuH5024 `needBle=false`, discontinued,
pair through H5040; there is no BLE advertisement to parse.
Note B5023 (rtl_433 protocol 192) is a different SKU and not
evidence for H5023. We need the H5040 artifact in §3.1 with an
H5023 and/or H5024 bound, showing open/closed (H5023) and
motion/idle (H5024) transitions. Why: the gateway-local read
layout is the only evidenced local path; RF decode evidence
per SKU would alternatively need the rtl_433 protocol number +
decoded fields for H5023/H5024 specifically.

### 3.7 H5026 smart motion sensor

We have: catalogue/UI only in APK 7.6.21, discontinued, no
layout; even its transport (BLE advertisement vs gateway leaf)
is unproven. We need: raw advertisement + scan-response capture
across idle/motion (name, company ids, service UUIDs/data, full
hex, timestamps, firmware), **plus** pairing-flow evidence
showing what it pairs with (direct BLE, H5040-class gateway, or
other) — or an APK parser/controller class for H5026. Why:
until the transport is known we cannot choose between a passive
advertisement parser and a gateway sub-device read, and sibling
motion layouts must not be inherited by name.

### 3.8 H5129 outdoor motion sensor — motion advertisement

We have: motion-settings grammar wired experimental (cmd 0x01
distance level, cmd 0x03 light-sensor switch, read-first/
readback); APK 7.6.21 has no H5129 advertisement parser; a
community reference parses a 6-byte climate payload reusing the
H5075 fixture, which conflicts with the motion-sensor identity,
so climate entities are unverified diagnostic only and no
motion coverage is claimed. We need: raw advertisement +
scan-response captures (advertised name, company ids, service
UUIDs/data, full hex, RSSI, timestamps) across **idle, motion
in dark, motion in light, light-sensor switch on/off, and
repeated triggers**, with hardware/firmware versions and the
app's displayed state at each timestamp — or the APK
advertisement parser class/layout for H5129 if one exists in a
newer APK. Why: the idle-vs-motion byte diff across dark/light
is what separates a motion flag from a light-level/climate
payload and settles whether the climate parse is real or a
reference error.

### 3.9 H5127 presence sensor — remaining status extras

We have: occupancy/motion advertisement wired; direct-BLE
setters wired experimental (radar sensitivity `33 1A 04 <byte>`,
only-identify-human `33 1F 01 <0|1>`, config params `33 05 01`
+ 3× int16be, all read-first/readback, raw units, no invented
range); status-frame parser for state triple / target
exclusion / config / radar from earlier APK evidence
(H5127ParseUtils.parseIotStatus4Detail), but those fields are
not acquired locally. Still missing: state-triple and
target-exclusion acquisition, radar UI range/unit, config-param
units, and a readable BLE software version for the radar
≥ 1.00.10 gate. We need: BLE capture of the app opening H5127
settings/detail **over Bluetooth** (not Wi-Fi/IoT) containing
GATT UUIDs, every write + notification frame in order, the
values shown in the app for radar sensitivity / check distance
/ judge times / target exclusion at that moment, and the BLE
software + firmware versions — or APK trace of the
settings/detail read controllers and the UI range/unit mapping
for radar sensitivity and the three config params. Why: the
frames alone give raw numbers; the paired app-displayed values
are what pin units/ranges without inventing them, and the
capture shows which read elicits the state-triple/target-
exclusion frames locally.

### 3.10 H5089 night light — steady RGB colour

We have: night-light switch/value/total traced and wired
(`33 1B 01 01 <on>`, `33 1B 01 02 <value>`, `33 02 <on>`, read
`AA 1B 01`); wake/sleep enable toggles wired as read-merge-
write (0x29/0x28) preserving untraced extra/repeat/RGB/kelvin
fields; the steady RGB payload is not in any extract we hold
(lasswellt RGB is account/AWS, not a local BLE payload). We
need: BLE capture of the app setting a steady night-light
colour — at least two distinct colours (e.g. pure red, then a
mixed colour) plus brightness change if separate — containing
exact write frames + replies, GATT UUIDs, the colour/brightness
chosen in the app, and plug firmware; or APK trace of the
colour controller/serializer. Bonus in the same capture:
setting wake/sleep times/repeat, which would pin the preserved
extra/repeat/wake_time semantics. Why: two known colours are
the minimum to prove channel order/scaling in the payload
instead of guessing it from the wake/sleep RGB fields.

### 3.11 H1250 ceiling light — local zones

We have: whole-light LAN shipped (features 0x17, segment 0,
2000–9000 K, conditional on firmware LAN API); zones refused —
H1250 ignores LAN ptReal in evidence, the main panel is outside
the cloud segment range, cloud main/background toggles are dead
(homebridge-govee #1333). H1232/H1252 zone frames exist in-tree
but are evidenced for those SKUs only and must not be assigned
to H1250. We need **one** of: (a) LAN/BLE capture of the app
driving H1250 zones **locally** (main vs background/ring on/off,
colour, brightness per zone) with transport, exact frames/
messages, app state per step, and firmware; or (b) APK trace
of an H1250-specific zone caller/serializer showing which
transport it uses. If the app only ever drives zones via
account/AWS, please say so explicitly with the class evidence —
that settles it as cloud-only and we will label it as such
instead of leaving it open. Why: dependency segment rows alone
do not prove zone acceptance, and sibling ceiling frames are
not transferable evidence.

### 3.12 H5901 smart water timer — live valve frame

We have: traced direct-BLE valve frame (Controller4ToggleValve,
write cmd 1, on payload `[1] + duration_seconds` LE, off
`[0,0,0]`), direct-BLE read builders (water status cmd 1,
amount cmd 2, flow cmd 3, battery cmd 8), gateway AA 04 [sno]
status read with a diagnostic uninterpreted entity (the traced
H5901IotStatus layout demonstrably misreads gateway bytes), and
a guarded experimental direct-BLE controller (explicit opt-in,
unknown/stale refusal, 1–1800 s local bound, readback timeout
with fail-safe close, valve state always unknown). Blocked
exactly on routing/session evidence: **no sno-addressed gateway
valve-write frame is traced and the direct frame carries no
sno, so gateway valve writes are refused; no live direct-BLE
session exists because advertised identity, GATT UUIDs and
direct-read reply layouts are untraced.** We need **one** of,
static trace strongly preferred — please do not operate a valve
on a live supply for this:
(a) APK trace of a gateway valve-write controller: class name,
how the sno is addressed in the frame, command byte, payload
construction for open (with duration) and close, and the reply/
ack layout; or
(b) APK trace of the direct-BLE session: advertised name/
identity bytes, GATT service/characteristic UUIDs, and the
reply layouts for the status/amount/flow/battery reads
(including which field, if any, reports valve open/closed).
Why: (a) is the only thing that can unblock gateway-routed
writes — constructing a sno-addressed frame ourselves would be
invented routing on a safety-critical device; (b) is the only
thing that can supply the guarded controller with a real
session and a readback that means more than "envelope valid".
The six fail-safe proof items (power-loss/disconnect valve
state, close ack, duration enforcement, failure reporting,
gateway-reply mapping) remain labelled unproven either way;
per the user, other people's reports will settle those — but
untraced routing/session is ours to refuse until evidenced.

## 4. Tests / files

No production or test code changed (nothing became evidenced;
adding pins for unchanged refusals would only churn counts
against the parallel final batches). Full suite in this copy:
**1097 ran, 1097 passed, 0 skipped, 0 failed** (Python 3.12.3,
`python3 -m unittest discover -s tests`), matching the
b8061b61 baseline.

Files changed vs `blocked-routes-final` base: this report only
(`REPORT-BATCHC-FINAL.md`). Patch: `batchC-final.patch`
(report addition; excludes `.git`/`__pycache__`).
