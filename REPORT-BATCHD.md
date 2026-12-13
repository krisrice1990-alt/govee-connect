# Batch D — settings refusals (H5127 / H5129 / fan oscillation / REFUSALS)

2026-12-13. Base: `~/workspace/govee-review/blocked-routes/`
(1042/1042 verified in the copy before edits). Work copy:
`~/workspace/govee-review/blocked-routes-children/batchD/`.
Local only: no push/install/live HA/Drive. User direction applied:
hardware proof is not a gate ("other people will tell us"), so
evidenced frames are shipped labelled experimental/hardware-unproven;
frames/layouts with no evidence are still not invented, and no
safety-critical write (H5901 valve) was wired.

**Suite: 1056 ran, 1056 passed, 0 skipped, 0 failed**
(Python 3.12.3, `python3 -m unittest discover -s tests`;
baseline 1042 + 14 new in `tests/test_batchd_settings_v068.py`).
SKU counts unchanged (183 evidenced-wired + 374 catalogue-basic +
19 no-live-local = 576; settings landed on already-wired models);
`docs/counts.json` / `docs/COVERAGE-MATRIX.md` test counts updated
to 1056 methods / 59 files.

Sources checked before declaring anything blocked (text-only):
`blocked_routes.py`, `community_family_protocol.REFUSALS`,
`sensor_family_protocol.py` source-only boundaries,
`appliance_family_protocol.py` (fan), `apk_trace_protocol.py`,
`community_ports_protocol.py`, REPORT-BATCH2.md,
REPORT-CONTINUE-2026-12-13.md, uncle
`uncle-2026-12-13/5b22814/` (all files), local impl inputs
(`impl-blocked-0.6.8/inputs/`: coverage details/md + teh-hippo
7a9b07a tree text search — none of H5127/H5129/H7101/H7111
oscillation appears in hippo), and the in-tree docs
(EVIDENCE-LEDGER / SOURCE-INVENTORY / LOCAL-SUPPORT-INVENTORY).

Coordinate note: batch A also touches the H5129 motion
advertisement. This batch owns only the H5129 motion-**settings**
grammar (cmds 0x01/0x03) and deliberately did **not** edit the
`blocked_routes.py` H5129 record (batch A owns that registry row);
the motion-advertisement dispute remains exactly as recorded there.

## Fixed (wired experimental, readback-guarded)

### H5127 setters — FIXED
Traced direct-BLE grammar already existed pure in
`apk_trace_protocol.py`; the missing piece was a caller. Now:
- Strict builders/parsers: radar sensitivity `33 1A 04 <byte>`
  (out-of-byte refuses instead of masking), only-identify-human
  `33 1F 01 <0|1>`, config params `33 05 01` + 3× int16be;
  reply parsers from the status-frame layouts (radar valid[0]=4,
  value valid[3]; only-human valid[0]∈{0,1}; config valid[0]=1 +
  triple). Unknown reply bytes refuse, never read as off/zero.
- `passive_sensor_coordinator` on-demand GATT settings session
  over the shared control characteristics: refuses pre-send if
  the characteristics are absent, **read-first** (write never
  sent if the current value cannot be read/parsed — that read is
  also the radar firmware-gate evidence available, since the
  entry cannot read BLE SW version), write, readback; state
  published only from readback, mismatch raises with the actual
  value; session disconnects after each transaction. Config
  writes merge one field into a fresh read, preserving the other
  two. Cloud-only preference enforced pre-send.
- Entities (`sensor_settings_entities.py`, config category,
  `experimental: true / hardware_proven: false` attributes,
  unknown until readback): Only Identify Human switch, Radar
  Sensitivity number (raw byte 0–255, no invented unit/range),
  Check Distance / No-Human Judge Time / Has-Human Judge Time
  numbers (raw signed 16-bit). Passive entries now forward
  switch/number/select platforms (empty for non-settings models).

### H5129 motion settings (cmds 0x01/0x03) — FIXED
Same session/guards: light-sensor switch `33 03 <0|1>` and
distance level `33 01 <threshold,1,0,level>` (levels 0/1/2,
thresholds 0x50/0x28/0x14) with strict reply parsers (unknown
switch byte or unknown level refuses). Entities: Light Sensor
switch, Motion Distance Level select. The motion
**advertisement** layout is still missing (batch A / capture) —
climate entities stay unverified diagnostic, no motion coverage
claimed.

### Fan oscillation (V1 encrypted session) — FIXED
Session machinery existed in tree (`FanEncryptedSession` pure
framing + the H5083 coordinator handshake/wrap/unwrap pattern).
H7101/H7111 oscillation now tries the encrypted session once
per connection: handshake success sends the captured
`33 16 <0|1> ff ff ff ff` wrapped, readback `AA 1F 01` wrapped,
and that connection stays encrypted for subsequent
power/mode/poll traffic (unwrap inbound, wrap outbound, key
invalidated on disconnect). Handshake timeout (2 s) or invalid
reply falls back for that connection to the APK `33 1F 01`
plaintext frame — no repeated handshake stalls. H7102 (no
encrypted-session evidence) keeps the APK frame only and never
attempts a handshake. Snapshot exposes
`fan_encrypted_session` / `fan_plaintext_fallback` for user
reports. Still hardware-unproven here; settling capture is
recorded in `FAN_OSCILLATION_WIRING_REFUSAL` (constant name kept
for compatibility, text now describes the experimental wiring).

### H5089 night-light wake/sleep — FIXED (enable toggles)
0x29/0x28 builders/parsers existed pure; now wired as
read-merge-write enable toggles: fresh device read, flip only
`enable`, preserve every untraced field (`extra`, `repeat`,
`wake_time`, RGB, kelvin — kelvin now round-trips through the
parser instead of being zeroed), write, readback, state only
from readback, refuse pre-write if the read does not answer.
Authenticated plug session required. Poll reads wake/sleep so
switch state is known. Entities: Night Light Wake / Night Light
Sleep switches (config category). Strict byte validation
replaced silent masking in the builders.

## Still blocked — exact missing artifact + sources

Every `community_family_protocol.REFUSALS` entry and every
`sensor_family_protocol.SOURCE_ONLY_BOUNDARIES` row was traced
against the sources above. Remaining refusals (registry text
tightened where stale; `require_evidenced` still raises):

- **H5089 steady RGB colour** — missing: BLE capture of the app
  setting steady night-light colour (exact write + reply).
  Wake/sleep RGB fields are preserved, not settable as colour.
- **H5129 motion advertisement** — missing: raw advertisement +
  scan-response captures across idle/motion dark/light,
  light-sensor on/off, repeated triggers, with firmware.
  (Batch A owns the registry row; not edited here.)
- **H5127 remaining status extras** (state triple, target
  exclusion, radar UI range/unit, config units, readable BLE SW
  version) — missing: app settings/detail BLE capture with
  GATT UUIDs/writes/notifications/firmware.
- **POOL_GATT_CALLER (H5107/H5109/H5310)** — live route exists
  via manually-added H5042/H5043/H5044 gateway entry; still
  missing: advertised gateway identity, 0xAC continuation
  framing confirmation, steady-state poll safety proof
  (binding-flow read ≠ proven poll).
- **H5058/H5059/H5830 leak** — live via gateway entry (H5043 /
  H5044 / H5044 type-4); missing: bound gateway entry for a
  standalone leaf, advertised gateway name, 0xAC confirmation;
  H5830 additionally the H5151 gateway route.
- **H5054 leak** — 433 MHz RF-only; missing: H5040 gateway-local
  capture or Developer-API live leak state (SDR decode exists
  upstream, not driven here).
- **H5023/H5024 contact/motion** — needBle=false via H5040;
  missing: H5040 gateway-local read layout/capture or rtl_433
  RF decode per SKU. **H5026** — missing: raw advertisement
  capture idle/motion + pairing-flow transport evidence.
- **H5040/H5041/R5044/H5151 gateways** — missing: traced
  sub-device info-read controller, enumeration/info reply
  layout, advertised identity/GATT UUIDs/session (capture
  outside pairing). R5044 name match to H5044 is not evidence.
- **H5192/H5194 meat probes** — AWS IoT ptReal pull only;
  missing in-tree: AWS IoT account transport + upstream
  read-packet builders/status endianness retrieval.
  **H5196/H5199** — missing: per-SKU register map or
  Developer-API dump. **H5610** — missing: homebridge-govee
  11.41.1-beta.17 advertisement byte layout (commit diff) or
  raw capture with known probe temperatures.
- **H5210** — missing: raw advertisement capture with displayed
  values (no parser anywhere checked).
- **H1880** — missing: any local whole-device caller/serializer
  (absent from every list checked) + session capture.
- **H5081** — Wi-Fi-only/AWS-only in evidence; missing: any
  evidence of a local transport contradicting manual/wiki.
- **H1250 zones** — missing: local zone caller/serializer/
  session capture (LAN ptReal ignored, cloud toggles dead).
- **H601F** — Matter-only local route; missing: Matter
  transport in this tree (scope decision) or LAN/BLE serializer
  evidence (none found).
- **H5901 valve** — safety-critical, deliberately not wired:
  six-item fail-safe checklist all unproven (power-loss/
  disconnect valve state, close ack, duration bound, failure
  reporting, gateway-reply mapping). `refuse_h5901_valve_write`
  still always refuses; valve never operated.

No other REFUSALS/boundary entry had a serializer/caller in the
evidence checked that was not already wired.

## Files changed vs base

New: `custom_components/govee_connect/sensor_settings_entities.py`,
`tests/test_batchd_settings_v068.py`, this report.
Modified: `__init__.py` (passive platforms), `apk_trace_protocol.py`
(strict settings grammar + parsers), `appliance_coordinator.py`
(fan encrypted oscillation + fallback, H5089 wake/sleep),
`appliance_control_entities.py` (wake/sleep switches),
`community_family_protocol.py` + `community_ports_protocol.py` +
`sensor_family_protocol.py` (refusal/boundary text),
`passive_sensor_coordinator.py` (settings GATT session),
`switch.py`/`number.py`/`select.py` (passive settings entities,
H5089 switches), docs (`counts.json`, `COVERAGE-MATRIX.md`,
`SUPPORT.md`, `SOURCE-INVENTORY.md`, `EVIDENCE-LEDGER.md`,
`HARDWARE-TEST.md`), and pinned tests updated to the new wiring
(`test_partial_controls_v068.py`, `test_worker_e_partial_v068.py`,
`test_port_wiring.py`, `test_appliance_entities.py`,
`test_routing_boundaries_v067.py`, `test_gateway_batch4_v068.py`).
Patch: `batchD.patch` (vs base, excludes `.git`/`__pycache__`/
`inputs` and itself).
