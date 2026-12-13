# Batch C — gateway + valve (H5040, H5041, R5044, H5151, H5054, H5901)

2026-12-13. Base: `~/workspace/govee-review/blocked-routes/`
(1042/1042 verified in the batchC copy before edits). Work copy:
`~/workspace/govee-review/blocked-routes-children/batchC/`.
Local only: no push/install/live HA/Drive. No real valve operated.
User direction applied: hardware proof is not the gate; evidenced
code shipped labelled experimental/honest. Untraced frames/layouts
still not invented.

## Sources searched before declaring anything blocked

All local evidence under `~/workspace/govee-review/`: base tree
(`blocked_routes.py`, `gateway_blocked.py`, `gateway_protocol.py`,
`gateway_coordinator.py`, `apk_trace_protocol.py`,
`sensor_family_protocol.py` boundaries, REPORT-BATCH2,
REPORT-CONTINUE-2026-12-13, docs/LOCAL-SUPPORT-INVENTORY,
docs/APK-SCOPE-INVENTORY.csv — family C rows are
categories/sku_ic membership only), uncle
`uncle-2026-12-13/5b22814/` (all files: queue/coverage rows are
PURE_GRAMMAR_ONLY / NO_DEDICATED_LOCAL_REGISTRY classification
only, no new caller/serializer/session), uncle Cannot-Do handoff,
and a full-tree text search for BleConstants/H5151/H5054Msg
(every hit is a duplicate of the same records; BleConstants
command-byte values appear nowhere in supplied evidence).

## Per model

- **H5901 — partially fixed (diagnostic live + guarded valve
  controller coded; live valve wiring still blocked).**
  - Status: gateway AA 04 reply now publishes a diagnostic
    sensor entity (`GoveeGatewayH5901Sensor`, created only when
    an enumerated type-5 leaf actually answers): value
    `uninterpreted`, attributes sno/type echo + raw valid hex +
    `valve_state: unknown`, experimental. No online/battery/
    signal/valve field is claimed — the traced H5901IotStatus
    layout demonstrably misreads gateway bytes.
  - Valve: new `h5901_valve.GuardedH5901Valve` — explicit
    opt-in (default refuses everything, never default-on, no
    restore), refusals on unknown/stale status contact and on
    a previous unclosed open, duration bound 1..1800 s (local
    guard), exact traced direct-BLE frames, status-read
    readback envelope verification with timeout, fail-safe
    close on unverified open, close always attempted when
    opted in, valve state always reported unknown.
  - Still blocked, exactly: (1) valve writes **through a
    gateway** stay refused (`gateway_coordinator.async_h5901_valve`)
    because no sno-addressed gateway valve-write frame is
    traced and the direct frame carries no sno — constructing
    one would be invented routing; (2) no live direct-BLE
    session supplies the controller: H5901 advertised identity,
    GATT UUIDs and direct-read reply layouts are untraced, so
    readback can verify envelope only. Unblocker: direct-BLE
    capture (advertisement, GATT, status/valve frames + replies,
    firmware) or a traced gateway valve-write controller. The
    six fail-safe proof items remain unproven, labelled, not
    gated on.
- **H5040 — still blocked (cloud-push checked, parser shipped).**
  Sub-device state is cloud-push only in evidence. Cloud
  machinery here is Developer-API polling only: no push
  receiver, no account/BFF lane, `bodyAppearedEvent` dead stub —
  so cloud-push leaf entities cannot honestly be created. The
  one traced shape (H5054Msg device/sku/message/warnTime) is
  now parsed verbatim by `gateway_blocked.parse_h5054_cloud_push`
  with leak state unknown (message semantics untraced).
  Missing artifact: BLE capture outside pairing tracing a
  sub-device info-read controller, or an evidenced push
  transport + message semantics.
- **H5054 — still blocked (SDR leaf).** 433 MHz RF-only;
  rtl_433 decoding upstream is not an in-integration path; no
  SDR ingest added. Cloud-push parser above applies; no entity.
  Missing: SDR ingest design decision, H5040 gateway-local
  capture, or Developer-API state dump with a live leak value.
- **H5041 — still blocked.** APK main-model/asset listing only;
  sub-device families unknown. Missing: capture tracing an
  info-read controller + identity/GATT/session.
- **R5044 — still blocked, no alias.** Name match to H5044 is
  not protocol evidence; no exact caller found in any local
  source. Missing: R5044 advertisement + BLE capture, or an APK
  class tying it to H5044's read controllers.
- **H5151 — still blocked.** BleConstants values appear nowhere
  in supplied evidence; no frame built. Missing: BLE capture
  with bound leak/thermo sub-devices tracing the info-read
  controller/layout + identity/GATT.

Headline SKU counts unchanged (183 evidenced-wired + 374
catalogue-basic + 19 no-live-local): H5901's diagnostic entity
interprets no reading, so it is not counted as wired support;
parent may recount at merge.

## Tests

New `tests/test_batchc_gateway_valve_v068.py` (15 tests):
diagnostic dispatch echo-only, sensor/coordinator refusal pins,
guarded-valve opt-in/unknown-state/duration refusals with zero
frames sent, exact open/close/readback frames, second-open
refusal, fail-safe close on invalid readback, cloud-push parser
+ guessed-shape refusals, still-blocked/no-alias records.
Updated pins: routing-boundary importer set (+`h5901_valve.py`,
valve builder named only there), gateway entity test (exactly
one H5901 diagnostic entity), counts 1042→1057 methods / 59 files.

Full suite: **1057 ran, 1057 passed, 0 skipped, 0 failed**
(Python 3.12.3, `python3 -m unittest discover -s tests`;
baseline 1042/1042, +15 new). Compileall clean.

## Files changed vs base

New: `custom_components/govee_connect/h5901_valve.py`,
`tests/test_batchc_gateway_valve_v068.py`, this report.
Modified: `gateway_protocol.py`, `gateway_coordinator.py`,
`gateway_blocked.py`, `blocked_routes.py`, `sensor.py`,
`sensor_family_protocol.py`, `docs/SUPPORT.md`,
`docs/COVERAGE-MATRIX.md`, `docs/counts.json`,
`tests/test_gateway_acquisition_v068.py`,
`tests/test_routing_boundaries_v067.py`.
Patch: `batchC.patch` (vs base, excludes `.git`/`__pycache__`/
`inputs` and itself).
