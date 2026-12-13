# Batch 4 investigation implementation — H5151 legacy GATT; H5901 SNO gateway

Date: 2026-12-13. Local only: no push, install, live HA, Drive, or
real valve operation. Base copied from `investigation-impl`
(1145 tests) to `investigation-children/batch4`; all work there.

## Evidence verified

- Read READ-FIRST + Results MD (H5151 gateway section, H5901
  section, remaining-limits and required-response sections) in full.
- Extracted evidence hashes: all **2937/2937** files in
  `SHA256SUMS.json` verify; READ-FIRST/Results/CSV hashes match the
  packet copies.
- Reference tests read as text, then run offline: **23/23 pass**
  (`test_protocol_reference.py`, incl. H5901 identity/offline).
- Source read directly: `h5151-transport` (Ble/BleComm/BleConstants/
  HeartControllerV2/other.GwBleComm), 7.6.21 h5151 controllers
  (Compose4ReadGatewayInfo, sync-time, light-switch, versions, MAC,
  UUID-list, threshold lists), `Convert2GWController`,
  `GwReadStatusController`, `Controller4ToggleValve`,
  `H5901GWBleManager` (i/k), `H5901Utils.D/y/f`, `H5044GWBleComm`,
  `H5901BleComm`, `H5901Model` caller.

## H5151 — done (gateway-info acquisition; sub-device route still blocked)

New `h5151_protocol.py` (pure):

- Legacy GATT selected by actual caller (`Vm4Detail` → `Ble.s`):
  service `494e5445-4c4c-495f-524f-434b535f4857`, write `...2011`,
  notify `...2012`. `other.GwBleComm` 1910/2b11 recorded as a
  different gateway's route, never interchanged.
- Goods type 65, pact (1,1). Exact `BleConstants` values
  (AA/33/A2/A3/EE, indicator 33, temp/humidity 10, sync 16,
  UUID-list 4, threshold 5, …).
- Read-only acquisition in compose order **minus the leading
  sync-time WRITE**: indicator 33, software 12, hardware 11,
  Wi-Fi software 14, Wi-Fi hardware 13, Wi-Fi MAC 15; heartbeat
  AA 01 builder (contact only). Write/configure controllers
  (sync-time, indicator-write, reset, delay-push, bind,
  UUID-list multi-write, threshold lists) classified
  never-polled; UUID-list writes a supplied list and does **not**
  enumerate children — no sub-device list claimed.
- Parsers: indicator `valid[0]==1` on (raw retained); EE 17 Wi-Fi
  notify `valid[0]==0` connected; version/MAC replies as raw
  valid-byte hex diagnostics (`parseVersion`/`parseWifiMac`
  formatting not in evidence — no invented dotted version/MAC).
  Envelope/XOR/command malformed replies refused.

Wiring: `H5151` added to `GATEWAY_MODELS` (manual address+model
entry via existing config flow; advertisement discovery still
refuses it), removed from `GATEWAY_BLOCKED_MODELS`. Coordinator
uses legacy UUIDs for H5151 only, polls the reads, rebuilds each
field per poll (failed field = unknown, never stale; all-fail =
UpdateFailed + invalidate), merges EE 17 notify, publishes
diagnostic sensor/binary entities from arrived fields only.
Poll write guard now refuses any non-AA/AC pro.

Remaining H5151 blockers (recorded): sub-device enumeration /
leak-thermo info-read layout, advertised identity, version/MAC
formatting, poll-safety/session proof, hardware capture.

## H5901 — done (status wired; valve guarded opt-in, default-refuse)

`gateway_protocol.py`:

- `parse_h5901_gateway_status` = `H5901Utils.D` exactly: 17 valid
  bytes, sno identity guard (`expected_sno`), type 5,
  `valid[2]!=0` → offline with all other fields unknown (**never
  closed**), battery [3], signal [6] signed, timestamp [7:11]
  big-endian, flags [11] bits 0–4, error [12], remaining [13:15]
  LE with FFFF unknown, valve bit [15] bit0, run mode bits1–4,
  gateway-warning bit6, plan-pause bit7, pause duration [16].
  Bytes [4]/[5] raw-only. Not the IoT offsets.
- `build_h5901_gateway_wrapped_frame` = `Convert2GWController.t`:
  `33 70 [sno]` + origin frame bytes 1..16 + XOR; origin must be
  a valid write-pro frame. `build_h5901_gateway_valve_frame`
  wraps the traced toggle (close `000000`, open flag + duration
  LE16 from `minutes*60+seconds`; no unit meaning inferred).
- `parse_h5901_gateway_ack`: EE 71 with XOR (stricter than APK),
  SNO + echoed-command identity; multi-command 0x36 form refused
  as a single ack. Ack is identity only, never state proof (app
  callback synthesises a zero reply).
- Descriptors: online/valve-reported/battery/signal/run-mode/
  error/remaining/flags; offline yields only status + online.

Coordinator: type-5 AA 04 parsed **only via H5044** (traced
caller `H5901GWBleManager`/`H5044GWBleComm`); other gateways keep
uninterpreted echo+raw. Unsolicited EE 32/EE 34 type-5 reports
merge as status (enumerated identity checked, wrong-sno dropped,
stale invalidation preserved); EE 71 recorded diagnostically,
publishes nothing. Status sensor/binary entities from arrived
replies; failed/removed/reassigned → unavailable/unknown.

Valve: `GuardedH5901Valve(gateway_sno=…)` sends the exact SNO
wrapper; readback is fresh AA 04 [sno] parsed by H5901Utils.D and
must be online + report the commanded bit, else failure →
existing fail-safe close (exception/cancellation/uncertain-send
all preserved). Coordinator `async_h5901_valve(..., opted_in=
False)` **default-refuses**; opt-in additionally requires H5044 +
enumerated type-5 + fresh online status, byte-validates the
wrapper before the single guarded write path, refreshes published
status after, invalidates on refresh failure. No entity/service
exposes valve operation; polls never write. Direct-BLE route
unchanged (contact-only readback, default-refuse).

Registries: `gateway_blocked` H5151 record → `gateway-subdevice`
(entry no longer refused); H5901 `gateway-reply-mapping` proof
item → `traced`, physical items stay `unproven`;
`blocked_routes` H5151/H5901 and `sensor_family_protocol`
boundaries updated to the wired reality with remaining blockers.

## Tests

- New `tests/test_investigation_batch4_h5151_h5901.py`: **18 tests**
  — exact UUIDs/constants/frames, malformed/negative guards,
  offline-not-closed, sentinel, wrapper/ack exact bytes, dispatch
  route split, H5151 poll (legacy UUIDs, no writes, entities,
  partial-failure unknown-not-stale), H5901 poll + EE32/34/71,
  default-refuse + guarded opt-in open/close against scripted
  frames, opposite-bit fail-safe close, registry updates.
- Existing pinned tests updated to the new traced truth (gateway
  acquisition/blocked, batch C, gateway batch4, blocked routes,
  batch B probe, routing boundaries): no assertion weakened
  except where behaviour genuinely changed (H5151 live entry,
  H5901 parsed status, mapping traced).
- Full suite: **1163/1163 pass** (`python3 -m unittest discover
  -s tests`; base 1145 + 18 new).

## Files changed (vs investigation-impl)

Production: `h5151_protocol.py` (new), `gateway_protocol.py`,
`gateway_coordinator.py`, `h5901_valve.py`, `gateway_blocked.py`,
`blocked_routes.py`, `sensor_family_protocol.py` (registry text),
`sensor.py`, `binary_sensor.py`.
Tests: `test_investigation_batch4_h5151_h5901.py` (new) + 7 pinned
test files updated. This report.

## Honest limits / blocked remainder

- No hardware proof for either route; steady-state poll safety,
  advertised identities and session/auth unproven.
- H5151 sub-device acquisition, version/MAC formatting: blocked
  on capture / parser source (above).
- H5901 physical fail-safe (power-loss/disconnect state, duration
  enforcement, close execution beyond EE 71), direct-BLE session,
  EE 37 LastData proto: not wired, recorded.
- Stale comments in `config_flow.py`/`__init__.py` still say
  "H5042/H5043/H5044" gateway models (code is generic via
  `GATEWAY_MODELS`, H5151 included); left untouched as shared
  files outside this batch — parent may tidy on merge.
