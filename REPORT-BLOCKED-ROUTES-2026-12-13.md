# Blocked routes pass — 2026-12-13

User: "Can you fix the block roots too or what man?" + "you don't
need to worry about any of the proof. Other people will tell us."
Proof did not gate implementation; evidenced code shipped labelled
experimental where applicable. No invented frames/layouts, no real
valve/heater operated, no factory/reset writes. Local only: no
push (separate yes), no install/live HA/Drive.

Base: copy of continue-54b5ca11 tree, baseline re-verified
1042/1042. Four parallel family batches (REPORT-BATCHA/B/C/D.md),
merged with hand-resolved conflicts in passive_sensor_coordinator
(settings_state dead-code merge bug caught by tests and fixed),
__init__ passive platforms (NUMBER added), routing-boundary pins,
SUPPORT H5901 row; counts/matrix regenerated.

**Merged suite, clean-checkout context (no inputs/): 1097 ran,
1097 passed, 0 skipped, 0 failed** (baseline 1042, +55 new tests).
Counts unchanged: 183 evidenced-wired + 374 catalogue-basic + 19
no-live-local = 576 (+1 alias); no SKU count claimed for
protocol-only/diagnostic/cloud-labelled work below.

## Fixed / wired this pass

- **H5127 setters** — only-identify-human, radar sensitivity,
  config params: strict builders/parsers, read-first GATT session,
  readback-only state, config-category entities, experimental.
- **H5129 motion settings** — light-sensor switch (cmd 0x03) +
  distance level (cmd 0x01), GATT read/write+readback, switch/select
  entities. Climate stays unverified diagnostic; motion
  advertisement layout still missing (below).
- **Fan oscillation H7101/H7111** — V1 encrypted session attempted
  once per connection (captured frame wrapped, readback, encrypted
  traffic thereafter), plaintext APK fallback on handshake failure,
  snapshot flags for user reports. H7102 never attempts encrypted.
- **H5089 wake/sleep** — enable toggles read-merge-write preserving
  untraced fields, readback-only state, switch entities.
- **H1250 whole-light LAN** — RGB/Kelvin/brightness/scenes
  (features 0x17, segment 0, 2000–9000K) from dependency-table
  evidence; segment leak defect fixed; zones still refused.
- **H5081 cloud plug** — Developer-API capability-gated powerSwitch
  verified + explicit cloud-only labelling attribute; no local claim.
- **H601F cloud zones** — main 6 / ring 0–5 verified in code +
  Matter local-route labelling; no LAN/BLE invented.
- **H5192/H5194 meat-probe protocol** — builders/parsers retrieved
  text-only from lasswellt (HEAD 1bc6e2f): exact frames, big-endian
  int16/100, sentinel, pull poll frames, state tracker, exact-frame
  tests. Live route still needs AWS IoT account transport (below);
  no entities wired yet.
- **H5901** — gateway AA04 reply now a diagnostic sensor entity
  (uninterpreted, valve_state unknown, experimental);
  GuardedH5901Valve coded defensively: opt-in default-refuse,
  unknown/stale refusal, 1–1800s bound, exact traced direct-BLE
  frames, readback timeout + fail-safe close. Gateway valve writes
  still refused (no sno-addressed frame traced — constructing one
  would be invented routing); no live direct-BLE session yet.
- **H5040/H5054 cloud-push shape** — traced H5054Msg parsed
  verbatim, leak state unknown, no entity (no push transport).

## Still blocked — single exact missing artifact each

Sources checked across batches: blocked_routes registry, uncle
5b22814 set (all files), impl-blocked inputs (coverage Details
JSON/MD, hippo 7a9b07a text search), in-tree APK traces/protocols,
lasswellt + homebridge text reads via GitHub connector (batch A),
whole ~/workspace/govee-review/ tree search (batch B/C). Nothing
third-party extracted/run.

- H5192/H5194 live: AWS IoT account transport (login + MQTT
  ptReal) — scope decision; in-tree cloud is Developer-API-key only.
- H5196/H5199: per-SKU register map / AWS capture / API dump.
- H5610: homebridge beta 11.41.1-beta.17 commit diff (not in main
  ad78e97) or raw advertisement capture with known probe temps.
- H5210: raw advertisement + scan-response capture with displayed
  temp/humidity/battery + firmware.
- H5129 motion advertisement: raw captures idle/motion dark/light.
- H5127 status extras/units: app settings BLE capture.
- H5089 steady RGB: BLE capture of app setting steady colour.
- H1880: advertisement identity + app BLE/LAN session capture, or
  exact APK caller trace. Asset listing only everywhere checked.
- R16D0: pinned-commit text read of Brady-Woods spec/devices.yaml
  row (not present anywhere locally), or adv + BLE session capture.
- H5040/H5041/R5044/H5151: BLE capture outside pairing tracing
  sub-device info-read controller/layout/identity/GATT. R5044 name
  match to H5044 is not evidence; no alias.
- H5054/H5023/H5024: H5040 gateway-local capture / SDR design
  decision / Developer-API live leak state. H5026: adv capture +
  pairing transport evidence.
- H5901 live valve: direct-BLE capture (advertisement/GATT/frames
  + replies/firmware) or traced gateway valve-write controller.
- H1250 zones: LAN/BLE capture of app driving zones locally.
- H601F local: Matter transport/scope decision (HA Matter), or
  LAN/BLE serializer evidence (none anywhere).
- H5081 local: any local-transport evidence (manual/wiki say none).

## Files changed vs continue base

New: meat_probe_protocol.py, h5901_valve.py,
sensor_settings_entities.py, 4 batch test files, REPORT-BATCHA–D.md,
this report. Modified: 19 production modules, 6 docs + counts/
matrix regenerated, 10 test pin files, NOTICE. Full list via
diff against continue-54b5ca11.
