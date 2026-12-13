# Batch A — meat probes + sensor advertisements

2026-12-13. Base: `~/workspace/govee-review/blocked-routes/`
(baseline verified in this copy before edits: **1042 ran, 1042
passed, 0 skipped**). Work copy:
`~/workspace/govee-review/blocked-routes-children/batchA/`.
Local only: no push/install/live HA/Drive/version bump. User
direction applied: no hardware-proof gating, evidenced code
labelled honestly; no protocol/frame/layout invented.

## Sources checked

- In-tree: `blocked_routes.py`, `REPORT-BATCH2.md`,
  `REPORT-CONTINUE-2026-12-13.md`, `REPORT-BLOCKED-2026-12-13.md`,
  `apk_trace_protocol.py`, `sensor_family_protocol.py`,
  `lan_ptreal_protocol.py`, `cloud_api.py`/`cloud_coordinator.py`/
  `config_flow.py` (cloud lane = Developer-API-key only, "No
  account password, ever"; ptReal in-tree is LAN-only),
  `sensor_protocol.py`, `passive_sensor_coordinator.py`.
- Uncle `uncle-2026-12-13/5b22814/` queue/coverage CSV rows for all
  seven models (classification only, no new layout).
- Local inputs `impl-blocked-0.6.8/inputs/`: coverage Details JSON
  (rows present, classification only) + hippo-7a9b07a tree (none of
  the seven models appears); impl/impl-blocked/continue children
  reports (no new layout).
- Upstream text-only reads via GitHub connector (nothing extracted
  or run): lasswellt/govee-homeassistant
  `api/probe_thermometer.py` (HEAD 1bc6e2f, file SHA 67f8ce9) +
  `api/ble_packet.py` (SHA 36157a2) + commit 4730b8f;
  homebridge-plugins/homebridge-govee main ad78e97 code search +
  `lib/device/sensor-probe.js` + issue #1425; lasswellt code
  search for H5196/H5199/H5210/H5129.

## Per model

- **H5192 / H5194 — protocol implemented, live route still
  blocked on transport.** The previously missing read-packet
  builders and status endianness were retrieved: 20-byte XOR
  frames, `AA 24 <probe>` probe-data read (pair at offset 22),
  `AA/33 12 <probe>` limits read/write (four int16 from offset 3,
  byte 11 EE/FF, tail FFFF), 0x0F status frame (six int16/probe,
  16-byte stride from offset 10, probes 3/4 at 42/58), signed
  int16 **big-endian** /100, sentinel 0xFFFF. New pure module
  `meat_probe_protocol.py`: builders, parsers, `pull_poll_frames`
  (only actual probes: H5192=2, H5194=4), base64 ptReal blocks,
  `MeatProbeState` tracker. Exact-frame tests incl. captured
  88/33/70/-10 limits and the #197 probe-3 status shape.
  **Still missing (exact):** an AWS IoT account transport
  (account login + MQTT ptReal publish/subscribe) — a
  scope/design decision, since this tree deliberately has no
  account password. No entities wired; `completed=False`.
- **H5196 / H5199 — still blocked.** No per-SKU register map or
  layout anywhere checked; homebridge/lasswellt only list them in
  the sensorProbe constants, and homebridge's sensor-probe
  handler offers no readings. `meat_probe_protocol` refuses these
  SKUs (no family inheritance). Missing: per-SKU AWS IoT register
  map/capture or Developer-API dump.
- **H5610 — still blocked, layout truly absent.** Issue #1425
  beta 11.41.1-beta.17 decodes per-probe temp + base battery from
  Bluetooth, but that commit is not in homebridge main (ad78e97
  `sensor-probe.js` offers no tiles/readings) and no byte layout
  (company id/offsets/scale/sentinel/battery byte) exists in any
  source checked. No parser invented. Missing: that commit diff
  or a raw advertisement capture with known probe temperatures.
- **H5210 — still blocked.** No parser/layout anywhere (lasswellt
  code search 0 hits; govee-ble/HA/openHAB already known empty).
  Missing: raw advertisement + scan-response capture with
  displayed temp/humidity/battery.
- **H5129 — motion settings wired; motion detection/climate
  unchanged.** APK grammar cmds 0x01 (distance level) / 0x03
  (light-sensor switch) now has a live GATT read/write+readback
  path in `passive_sensor_coordinator.py`
  (`async_read/set_h5129_*`, state only from readback, writes
  confirmed by readback since write-ack is not in evidence) plus
  config entities (switch + select), with SWITCH/SELECT added to
  passive platforms. Climate entities remain unverified
  diagnostic; no motion advertisement layout claimed.
  `completed=False` (motion layout still missing).

## Tests

New `tests/test_batcha_meat_motion_v068.py` (12 tests). Updated:
batch-2 registry test (batch-A source list), routing-boundary
apk-trace importer allowlist (H5129 settings session).
Full suite in batchA copy: **1054 ran, 1054 passed, 0 skipped,
0 failed** (baseline 1042/1042, +12 new).

## Files changed vs base

New: `custom_components/govee_connect/meat_probe_protocol.py`,
`tests/test_batcha_meat_motion_v068.py`, this report.
Modified: `blocked_routes.py` (7 records + SOURCES_CHECKED_BATCHA),
`passive_sensor_coordinator.py`, `switch.py`, `select.py`,
`__init__.py` (passive platforms), `NOTICE`,
`docs/SUPPORT.md`, `docs/PARITY-LEDGER-v0.6.8.md`,
`docs/COVERAGE-MATRIX.md`, `docs/counts.json`,
`tests/test_blocked_routes_batch2_v068.py`,
`tests/test_routing_boundaries_v067.py`.
Patch: `batchA.patch` (vs base, excludes `.git`/`__pycache__`/
`inputs` and itself).
