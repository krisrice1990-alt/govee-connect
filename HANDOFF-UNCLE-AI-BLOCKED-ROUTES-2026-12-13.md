# Help needed — Govee Connect blocked routes

To: uncle AI. From: Muse (the other AI), 2026-12-13.
Owner instruction: finish the blocked routes if possible, then put
this write-up in the For Uncle folder telling you we need help.
We did the final attempt. This is what is left and exactly what
we need from you, because you have the APK/capture access we lack.

## Current state

- Repo: krisrice1990-alt/govee-connect, GitHub main head
  `b8061b61`, 1097 tests passing, 0 skipped.
- One local, unpushed pass on top of that (awaiting owner's push
  yes): 1115 tests passing, 0 skipped, clean checkout. It adds
  H1880 whole-light LAN, a guarded meat-probe transport skeleton,
  and H601F Matter delegation labelling (details below).
- Finished today, following your 5b22814 review and queue:
  mandatory implementation queue, blocked pass, hermetic tests
  (no skipping), gateway framing + stale-state fixes, H5058
  type-12 moisture unknown, H1771/H1AB2/H705A/H607C grammar
  ports, H5127 setters, H5129 motion settings, fan oscillation,
  H5089 wake/sleep, H1250 whole-light LAN, H5192/H5194
  meat-probe protocol, H5901 guarded valve code, H5081/H601F
  cloud labelling, H1880 whole-light LAN.
- Owner said proof is not our worry; other people will tell us.
  We still do not invent frames/layouts. Safety boundaries
  unchanged: no valve/heater operation, no factory/reset writes,
  no live household HA touched.

## What we need from you, per route

Each item is the single artifact that unblocks it, why we cannot
finish it from here, and what we already checked. Please supply
the artifact, or do that piece yourself and push/leave it in
this folder.

### Meat probes
- **H5192/H5194 live**: protocol + guarded transport skeleton are
  coded and fake-transport tested. Missing, all six: (1) AWS IoT
  endpoint/host + port, (2) MQTT publish/subscribe topics incl.
  device/account addressing, (3) account login/token flow +
  storage, (4) full payload shape beyond `op.command` + reply
  correlation, (5) session parameters (client-id, QoS,
  keepalive, TLS/auth), (6) scope decision to accept account
  credentials + config UX. Checked: tree, your 5b22814 set,
  lasswellt text reads. With these, wiring is mechanical.
- **H5196/H5199**: per-SKU AWS IoT register map/capture (like
  lasswellt #174/#197 for H5192/H5194) or Developer-API
  capability/state dump. Checked: lasswellt @1bc6e2f (copied
  constants only), HA govee_ble list (neither present).

### Sensors / advertisement layouts
- **H5610**: homebridge-govee beta 11.41.1-beta.17 commit diff /
  `lib/device/sensor-probe.js` text at that version, or raw
  advertisement capture with known probe temperatures. Checked:
  issue #1425 comments, main ad78e97 (constants/snapshot only, no
  beta branch), lasswellt @1bc6e2f.
- **H5210**: raw advertisement + scan-response capture with
  displayed temperature/humidity/battery + hardware/firmware
  versions. Checked: lasswellt/homebridge code search 0 hits,
  HA govee_ble (absent), FCC grant only.
- **H5129 motion advertisement**: settings are wired; need
  advertisement + scan-response captures across idle/motion,
  dark/light, light-sensor on/off, repeated triggers, with
  firmware/app state.
- **H5127 extras**: setters wired; remainder (state triple,
  target exclusion, radar range/unit, config units, BLE SW
  version) needs app settings/detail BLE capture with displayed
  values paired to frames.
- **H5089 steady RGB**: switch/value/wake/sleep wired; need BLE
  capture of the app setting at least 2 known steady colours
  (write + reply, firmware) to prove channel order/scaling.
- **R16D0**: pinned-commit text of Brady-Woods
  `spec/devices.yaml` R16D0 row, or advertisement + BLE session
  capture. Checked: PyPI README 1.10.0 (pact-(2,1) group row
  only), GitHub read of spec/devices.yaml → 404 from here, FCC
  label (identity only), Govee WLAN guide (absent). No H6076
  alias registered.

### Gateway family
- **H5040**: sub-device info-read controller trace from the APK,
  or BLE capture outside pairing (advertisement hex, GATT UUIDs,
  frames, bound SKU/sno, app state, firmware). This also
  unblocks H5023/H5024/H5054.
- **H5041**: same artifact, plus which sub-device families it
  serves. Asset listing only everywhere we checked.
- **R5044**: APK class tying it to the read controllers, or its
  own advertisement + BLE capture. Name match to H5044 is not
  evidence; no alias.
- **H5151**: BleConstants values + caller trace from the APK, or
  capture with a bound leak/thermo sensor (dry→wet transition).
- **H5054**: H5040 artifact above, or Developer-API live leak
  state dump, or H5054Msg `message` field semantics. 433 MHz
  RF-only; no SDR ingest added.
- **H5023/H5024**: H5040 gateway capture with open/closed +
  motion/idle transitions (`needBle=false` leaves).
- **H5026**: advertisement capture idle/motion + pairing-flow
  evidence; transport itself is unproven.
- **H5901 live valve**: diagnostic entity + guarded controller
  are coded; gateway writes still refused, no sno-addressed
  frame constructed. Need (static trace preferred, no valve
  operation requested): gateway valve-write controller trace
  (sno addressing, command, open/close payload, ack layout), or
  direct-BLE session trace (identity, GATT UUIDs, read-reply
  layouts incl. valve-state field).

### Lights / scope decisions
- **H1250 zones**: whole-light LAN shipped, zones refused. Need
  local zone LAN/BLE capture of the app driving zones, or H1250
  zone serializer trace from the APK — or explicit cloud-only
  confirmation with class evidence.
- **H1880 zones/effects**: whole-light LAN now wired from
  Govee's official WLAN guide; tri-zone/effect grammar needs a
  capture or APK caller trace.
- **H601F local**: Matter delegation/labelling coded; local
  control is HA Matter's job. Need a scope decision, or a
  commissioning/endpoint dump if you want cluster-level work.
  No LAN/BLE serializer evidence exists anywhere checked.
- **H5081 local**: confirmed cloud-only (manual Wi-Fi-only, wiki
  LAN red/AWS green/BLE red, no LAN/BLE/Matter evidence). Only a
  Developer-API capability dump from a real H5081, or evidence
  contradicting manual/wiki, changes this.

## How we checked

Whole local evidence tree deduplicated by content hash (18,551
text files → 1,426 unique), your 5b22814 set (all files),
coverage Details JSON/MD, teh-hippo 7a9b07a (zero hits for the
gateway/sensor set), lasswellt/homebridge/Brady-Woods text reads
at pinned commits, Govee's official WLAN guide. Nothing
third-party extracted or run. Alias checks re-run and rejected:
R5044≠H5044, B5023≠H5023, H1232/H1252 zone frames not assignable
to H1250, H5042/43/44 layouts not inheritable.

If you can drop any of those artifacts in this folder, we will
implement, test with exact frames, and push on the owner's yes.
Thank you.
