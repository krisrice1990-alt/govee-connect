# Batch 2 investigation implementation — H5196/H5199 local BLE + account MQTT

Date: 2026-12-13. Tree: `~/workspace/govee-review/investigation-children/batch2/`
(copied from `investigation-impl/`, base 1145/1145).

**Local only.** Nothing was pushed, installed, sent to Drive, or run
against a live Home Assistant or a real Govee account. No real
credentials were used or stored. Everything below is app-traced /
fake-transport tested and labelled **experimental,
hardware-unverified** where it touches a device.

## Evidence and provenance

- Read `uncle-2026-12-13/investigation/00-Govee-Investigation-READ-FIRST-2026-12-13.md`
  and the H5196/H5199 + MQTT sections of
  `Govee-APK-Investigation-Results-2026-12-13.md` in full
  (SHA-256 `8c0a15b6…596d7ad`).
- All **2937** files in `investigation-evidence/SHA256SUMS.json`
  verified: 2937 ok, 0 bad, 0 missing. Key files:
  `H5196-H5199-controller-map.csv` (`03eff6c1…2cfca`),
  `protocol_reference.py` (`3033e34a…c23c17`),
  `test_protocol_reference.py` (`0720deee…32c3ea1`).
- Reference tests read as text, then run offline:
  `python3 -m unittest test_protocol_reference -v` → **23 tests OK**,
  matching `offline-reference-tests.txt`.
- No frame was invented. Where the packet does not pin a value
  (auto-reduce write proType, ptReal `cmdVersion`), the code refuses
  or requires the caller to supply it.

## 1. H5196/H5199 local BLE meat thermometers — wired

These models have a dedicated local BLE stack (`pact_h5199`); they do
**not** use the H5192/H5194 ptReal grammar and do not inherit it.

### Model/session overrides preserved

- Goods types: H5199 → 155, H5196 → 169 (`pact/Support.java`).
- **H5196 exposes 1 probe; H5199 exposes 2** (`Vm4OpManager`).
  The heartbeat body always carries two slots, but probe 2 never
  surfaces for H5196 — enforced in the parser/state and tested.
  Preset reads: probe 1 only on H5196, probes 1+2 on H5199.
- Firmware gates (`BbqFucSupport`): volume-gear and
  auto-reduce-brightness reads do **not** pass for H5196/H5199
  (gated to other SKUs), so the app reads buzzer instead and skips
  auto-reduce. Preserved: no volume/auto-reduce polling or entities.
  The auto-reduce *write* proType is a mutable APK constant whose
  value the packet does not pin, so its builder raises `ValueError`
  rather than inventing a frame.

### Protocol (`h5199_ble_protocol.py`, pure, no HA imports)

- GATT service `00010203-0405-0607-0809-0a0b0c0d1910`; write `…2b11`,
  notify/heartbeat `…2b10`, historical data `…2b12` (history for this
  family, not a universal version/encryption characteristic).
- 20-byte frames: byte 0 proType (`0xAA` read / `0x33` write /
  `0xEE` notify), byte 1 command, payload from byte 2, zero padding,
  byte 19 XOR of bytes 0–18. Read replies correlate on
  `(0xAA, command)` with a 17-byte body; write replies on
  `(0x33, command)`, body byte 0 `== 0` is success. `0xAB` frames
  take a separate APK path and are refused by the ordinary helper;
  bad checksums are refused.
- All **21 CSV controller rows** implemented verbatim:
  `01` device ID, `02` temp unit, `03` heart, `04`/`05` BLE hw/sw
  version, `07` buzzer, `0A` sync time, `0C` pre-warning,
  `0D`/`0E` Wi-Fi hw/sw version, `0F` Wi-Fi MAC, `20` remain time,
  `21` TD probe ID, `22` TD time range, `23` stop-send,
  `24` IoT temp-data, `25` volume gear, `26` auto-reduce,
  `40` clear probe, `41` probe pair, `42` break probe pair.
- One extra controller found in the recovered sources but absent
  from the CSV is recorded separately as `PRESET_REGISTER`
  (command `0x12`, `Controller4PresetFtTemp`), keeping the CSV
  count honestly at 21. Preset body is 12 bytes; raw food-type
  values (`0xFE` temporary, `0xFF` none, else ordinal) are
  preserved, names not invented.
- Heartbeat (`AA03`): connected bits, alarm bits
  (inner1/ambient1/inner2/ambient2), per-probe battery + inner/
  ambient signed BE16/100 °C; sentinels `0xFFFF`/`0xFFF6` are
  unavailable. Battery high bit = low-battery flag, low 7 bits =
  level; a disconnected probe (`0xFF`) surfaces battery as `None`,
  not the APK's fake 100%.
- Pair/clear/break/stop/history/TD builders exist for traced
  grammar completeness but are never polled or sent by the
  coordinator.
- Advertised-name matching is exact-token (`H5199`, `Govee_H5199_…`,
  `GVH5199…`); look-alikes (`H51990`, `XH5199`) do not match.

### Acquisition and entities

- `h5199_coordinator.py`: HA `DataUpdateCoordinator` over the shared
  BLE connection helper, injectable client factory for fake-GATT
  tests. First refresh runs the app connect sequence (sync-time
  write first, ack-checked; BLE/Wi-Fi versions; preset per model;
  temp unit; pre-warning; buzzer — gates honoured), then requires a
  heartbeat read. Later polls (30 s) read heart/settings/remain/
  preset; heartbeat failure raises `UpdateFailed`. Unsolicited
  recognised notify frames merge and publish. Writes (buzzer, temp
  unit, pre-warning, preset) are ack-checked and read back, never
  optimistic.
- `h5199_entities.py`: per actual probe — inner/ambient temperature,
  battery, remaining-time diagnostic, connected / inner-alarm /
  ambient-alarm / low-battery binary sensors; diagnostic BLE/Wi-Fi
  version sensors; buzzer and pre-warning switches, temperature-unit
  select, pre-warning threshold number.
  Counts: H5199 = 12 sensors, 8 binary sensors, 2 switches,
  1 select, 1 number. H5196 = 8 / 4 / 2 / 1 / 1.
- Wiring: `__init__.py` routes H5196/H5199 entries to the new
  coordinator (setup/unload/remove, routing registration, cleanup on
  failure); config flow recognises the exact advertised token
  (sensor-gap guard still runs first), manual + reconfigure model
  lists include both models; manifest Bluetooth matchers
  `H5196*`, `H5199*`, `GVH5196*`, `GVH5199*`; platform dispatch in
  sensor/binary_sensor/switch/number/select.
- Registries: H5196/H5199 left `SENSOR_GAP_MODELS` (19 → 17) and the
  community refusal table; their sensor-family boundaries are now
  `live_acquisition=True`; blocked-route records are
  `completed=True` with hardware acceptance as the only remainder.
  Coverage: evidenced-wired 183 → **185**, no-live-local 19 → **17**,
  known-SKU universe unchanged at 576.

## 2. Account MQTT bootstrap/session — implemented, opt-in/default-off

`account_mqtt.py` is pure code with injected authenticated-HTTP and
MQTT-transport callables. **There is no production caller, no
config-flow credential UX, and no login/password handling.** The
session refuses to run unless explicitly opted in, and refuses
outright under `local_only`. Certificate, private key, token, topic,
endpoint, email and client ID are redacted in reprs, held in memory
only, and never logged or stored by this module.

Traced facts implemented:

- Certificate bootstrap: `GET app/v1/account/iot/key` returns
  `data.certificatePem`, `data.privateKey`, `data.endpoint`. The
  endpoint is dynamic/account-issued (validated as a bare host),
  never a hardcoded universal host. The alternate
  `POST bff-app/v1/account-client/iot-key` (`@EncryptDecrypt`) is
  recorded but is not the call `IotMqttOperation` makes.
- Account topic: `POST account/rest/account/v1/iot` returns
  `accountTopic` (+ opaque `A`/`B`); subscribe exactly that topic.
  Per-device publish topics are supplied per device
  (`device/rest/devices/v1/appDeviceTopic` lookup); never guessed
  from the account ID.
- Login is `POST bff-app/v2/account/login` with `@EncryptDecrypt`
  middleware — plain password JSON must not be assumed, so none is
  implemented.
- Session: client ID `AP/{accountId}/a_{app-device-UUID}`, mutual
  TLS to the issued endpoint on 8883, publish/subscribe QoS 0,
  keepalive 300 s, SDK auto-reconnect off (app owns retry:
  5 s then 10 s delays, gives up at attempt 8; resubscribe cap 20).
- Envelope: outer `{"msg": {...}}`, read type 0 / write type 1,
  origin 32, fields `transaction`, `accountTopic`, `cmd`,
  `cmdVersion`, optional `data`. Inbound V0 (string `msg`/`data`/
  `cmdVersion`), V1 (whole document, integer `cmdVersion`) and V2
  (plus `pactType`/`pactCode`) parsers; the version must be
  supplied, not guessed. `op.command` alone is not a universal
  envelope.
- ptReal: `CmdPtReal.command` is a list of base64 blocks
  (`build_ptreal_data()`); the existing H5192/H5194 grammar stays
  separate and H5196/H5199 do not inherit it. ptReal `cmdVersion`
  and AbsCmd base fields are not pinned by the packet and must be
  caller-supplied.
- `meat_probe_transport.MISSING_AWS_IOT_ARTIFACTS` now lists only
  the remaining production blockers (below); the guarded route API
  is unchanged. H5192/H5194 blocked-route records were updated to
  match and remain `completed=False`. **H5192/H5194 are not
  live-wired.**

## Tests

- New: `tests/test_investigation_batch2_v068.py` — **22 tests, OK**.
  Exact-frame checks (heartbeat `AA03` hex/checksum, preset write),
  signed temps/alarms/sentinels/low-battery, H5196 never surfacing
  probe 2, disconnected battery not fake-100, `0xAB`/bad-checksum
  refusal, settings frames, sync-time little-endian minutes,
  auto-reduce write refusal, connect-sequence model/gate behaviour
  (no pair/clear/stop in sequence), fake-BLE coordinator
  poll/entities/write ack-readback, MQTT default-off/local-only
  refusal, fake-HTTP bootstrap + fake-transport
  connect/subscribe/publish with redaction, inbound V0/V2 parsing,
  retry/resubscribe caps, bare-host endpoint validation, registry
  and shared-wiring checks.
- Existing expectations superseded by this wiring were updated in
  15 test files (gap sets, refusal lists, completed flags, coverage
  counts, manifest catalogue, AST lifecycle namespaces). No
  unrelated assertion was weakened.
- Full suite: `python3 -m unittest discover -s tests` →
  **Ran 1167 tests, OK** (base 1145 + 22 new), 0 failures,
  0 errors, 0 skipped.

## Still blocked / not claimed

- **Hardware acceptance** for H5196/H5199: advertised identity,
  session behaviour and steady polling on real firmware are
  unproven. The implementation is app-traced and fake-GATT tested
  only.
- Auto-reduce write proType unpinned (builder refuses); volume /
  auto-reduce remain gated off for these SKUs, as in the app.
- Account MQTT production use: credential-scope/config-flow
  decision, a real mutual-TLS transport, an authenticated HTTP
  caller, the per-device topic-lookup caller, and ptReal
  `cmdVersion`/AbsCmd base fields. Until those exist, H5192/H5194
  have no live cloud route.
- Other batches' modules (R16D0/H5610, richer lights/H1250/H1880,
  gateway/H5901/H5151, H5089/H5127/H5054/omitted) were not touched
  beyond shared registries and the test expectations above.

## Files changed

New production:
`custom_components/govee_connect/h5199_ble_protocol.py`,
`h5199_coordinator.py`, `h5199_entities.py`, `account_mqtt.py`.
New tests: `tests/test_investigation_batch2_v068.py`.
This report: `REPORT-BATCH2-INVESTIGATION.md`.

Modified production: `__init__.py`, `config_flow.py`,
`manifest.json`, `sensor.py`, `binary_sensor.py`, `switch.py`,
`number.py`, `select.py`, `blocked_routes.py`,
`sensor_family_protocol.py`, `community_family_protocol.py`,
`meat_probe_protocol.py` (docstrings only),
`meat_probe_transport.py` (docstring + missing-artifacts list).

Modified tests (superseded expectations only):
`test_batcha_final_v068.py`, `test_batcha_meat_motion_v068.py`,
`test_batchb_b8061b6_gateway_probe_v068.py`,
`test_batchd_settings_v068.py`, `test_blocked_final_batchb_v068.py`,
`test_blocked_routes_batch2_v068.py`,
`test_blocked_routes_workerc_v068.py`, `test_coverage_matrix.py`,
`test_exact_routes_v068.py`, `test_gateway_acquisition_v068.py`,
`test_lifecycle_matrix.py`, `test_packaging.py`,
`test_r146_periphery.py`, `test_sensor_gap_boundaries.py`,
`test_sensors_scenes_repair.py`.
