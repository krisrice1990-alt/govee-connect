# Queue pass — f175b9e remaining evidenced local work (2026-12-13)

Local only. Base `~/workspace/govee-review/f175b9e-fix/` intact;
work in `~/workspace/govee-review/f175b9e-children/queue/`.
User go-ahead 2026-12-13 18:18 NST. No push/install/live
HA/real device. N1 valve and N2 DIY/music not touched:
`h5901_valve.py`, gateway valve guard, DIY/music controllers
(incl. mixed `apk_traced_controllers.py`) untouched — its
QUEUE_REGISTRY R2A80 line is now stale and should be updated
by the sibling/merge owner, not here.

Baseline verified in copy: **1307/1307 OK**.
After: **1312/1312 OK** (+5 new tests, 0 skipped/failed).
Headline counts unchanged: 218 evidenced-wired + 374
catalogue-basic + 15 no-live-local = 607 known SKUs (+1 alias).
601-with-declared-path / 64-without join unchanged; no new SKU
route, one richer function on two already-wired SKUs. Nothing
here is hardware proof.

Evidence: review + queue CSV (515 rows) + coverage CSV
(665 rows) read; evidence ZIP SHA256
440be2fb…b91d verified, unzipped to /tmp/f175b9e-evidence-queue
(669 files; supplement is DIY/music = sibling-owned).

## Done

### R2A80/R2A81 gradual + uneven segment groups
Evidence: exact omitted row capability `gradual` (goods327
pact_h6099, pacts (1,1)/(2,1), app-traced) + traced
`GradualChangeBleWifiController` in ZIP controllers
(command -93=0xA3, write [0/1], read parseValidBytes valid[0]).

- Profiles: `boolean_controls={"gradual"}`,
  `status_grammar="H617A"` solely for AA A3 readback parsing;
  `read_domains` stays empty — power/brightness status replies
  remain unauthorized (tested). Switch entity auto-created by
  existing `switch.py` qualified-controls path; write verified
  by existing coordinator readback (`async_set_boolean_control`).
- Exact-pact F3 restriction strips gradual/status/groups;
  builder and packet gate refuse under restricted profile.
- New `ModelProfile.segment_brightness_groups` (validated
  partition of 0..segment_count-1) = ((0,1,2),(3,4,5,6),
  (7,8,9),(10,11,12,13)); exposed in diagnostics with
  boolean_controls. Group size 4 remains read-page
  approximation only; no grouping semantics invented.
- Qualification/partial text updated (experimental,
  hardware-unproven, other status/scenes/music not claimed).
- Golden frames: on `33a301…91`, off `33a300…90`,
  query `aaa300…09` (20-byte, XOR). Readback parse both values.
- Coverage regenerated (matrix + coverage-v0.6.8 snapshot,
  drift-free; only R2A80/R2A81 rows + test counts changed).
- Tests: `tests/test_queue_f175b9e_r2a80_gradual.py` (5).

## Still blocked (single exact artifact; sources checked)

Checked for all: full review remaining-work table, queue CSV,
ZIP supplement + controller/comm traces (grep for named SKUs:
no H5109/H5310/H5040/H5129/R2A80 classes), in-tree blocked
registries (`blocked_routes.py`, `omitted_investigation.py`,
`sensor_family_protocol` source-only boundaries).

- H5040/H5041/R5044 gateway; H5054; H5023/H5024; H5026;
  H5081; H5210 — no traced caller/serializer in ZIP.
  Artifact: gateway-local/BLE/LAN capture per model (as
  recorded in blocked_routes) or exact APK caller class.
- H5192/H5194 local BLE — account-AWS helpers only.
  Artifact: APK direct-BLE caller trace or BLE capture.
- H5129 motion — settings wired, motion layout unproven.
  Artifact: advertisement captures across idle/motion/light.
- H5109/H5310 — gateway-mediated acquisition exists; own
  passive entry parser-only. Artifact: standalone scan-response
  capture + supported-gateway session qualification per variant.
- H1250/H1880 zones/effects; H601F zones — no local wrapper/
  selector/ACK; Matter is HA's integration.
  Artifact: local session capture driving zones (H601F: Matter
  endpoint dump; creates no LAN/BLE route).
- H1162 family beyond power (incl. H1168 f_07_07) — no caller.
  Artifact: BLE capture of app pairing/controlling H1162.
- R16D0 walk/tint — exact row + gradual wired already.
  Artifact: AC status capture from real R16D0 (pact 2,1).
- R6842 Kelvin — 0d_nocct, no CT serializer.
  Artifact: exact CT serializer/caller for goods381 h6840.
- H3010–H3013 beyond power/brightness — goods411 static form
  absent. Artifact: app-traced static form for goods411.
- H7106/H7112/H7149 beyond power/rhythm — no appliance classes
  in ZIP. Artifact: exact APK serializer trace per model.
- H613G/H6192 secret-key session — read/check builders exist;
  command override + frame-encryption version unknown; plug
  session must not be inherited. Artifact: caller trace naming
  override + encryption version for stringlightv2.
- Native settings (delay-close/auto-time/energy/indicator/
  without-interrupt/worry-free/volume/logo/main-switch/
  sync-time/sleep/wake/on-off-memory) — serializers traced,
  no per-SKU caller in ZIP, so no entity wiring invented.
  Prompt-tone/guide-light: events only, no controller class.
  Artifact: per-SKU caller class/selection evidence
  (PromptTone/GuideLight controller class for 55/56).
- 49 unmatched omitted + 374 catalogue-derived — asset listing
  is not protocol proof. Artifact: exact goods/pact/class/
  session evidence per SKU.
- R1741 — modelled/not app-traced tier preserved unchanged.

## Changed files
- custom_components/govee_connect/const.py
- custom_components/govee_connect/omitted_investigation.py
- custom_components/govee_connect/diagnostics.py
- tests/test_queue_f175b9e_r2a80_gradual.py (new)
- docs/COVERAGE-MATRIX.md, docs/counts.json (regenerated)
- docs/coverage-v0.6.8/Govee-v0.6.8-Device-Coverage.csv,
  docs/coverage-v0.6.8/Govee-v0.6.8-Device-by-Device-Coverage.md
  (regenerated, drift-free)
- REPORT-QUEUE-F175B9E.md (this file)
Patch: ~/workspace/govee-review/f175b9e-children/queue.patch
