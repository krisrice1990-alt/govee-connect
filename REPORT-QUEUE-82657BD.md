# Queue batch — 82657bd remaining gaps (2026-12-13)

Tree: copy of `82657bd-fix` at `82657bd-children/queue`
(baseline re-verified **1359 OK** before edits). Result:
**1369 tests, all passing, 0 skipped**
(`python3 -m unittest discover -s tests`), `compileall` clean.
+10 tests (3 R1 routed-switch in `test_s1_adapter_contract`,
7 in new `tests/test_queue_82657bd.py`). No push, install, live
HA, real valve, or public valve controls. APK scope stayed on
the uncle-supplied 7.6.21/7.7.10 material; no newer APK pulled.
Counts unchanged: 223 evidenced-wired + 369 catalogue-basic +
15 no-live-local = 607 known SKUs. Everything below is
experimental/hardware-unproven; no invented catalogue/sibling
protocol, no cloud substitution, phone-audio music excluded.

## Sources checked in full before declaring anything blocked

- 82657bd Readiness Review "Remaining APK-scoped limitations" +
  evidence ZIP (13 files incl. `APK-7.6.21-Category.java`).
- 91650c5 + f175b9e evidence ZIPs extracted whole: apk-supplement
  (DiyConfig/AbsGroupFactor/Info4BleIotDevice/OtaType/
  NewRgb2TLUtil, concrete music classes) and apk-traces
  controllers/comm 7.6.21 (every native-setting controller,
  `SubModeAbsMusic`, `ModeControllerNoEvent`,
  `MusicModeComposeController`, `MultipleController4Music*`).
- Investigation evidence ZIP extracted whole (2938 files:
  classes2–13, recovered-7.5.30, older-targeted/existing,
  source-census) and searched per candidate SKU/term.
- In-tree `QUEUE_REGISTRY` (apk_traced_controllers),
  `blocked_routes`, `BLOCKED_NATIVE_SETTINGS`, and
  REPORT-91650C5-FIX still-blocked list.
- Recorded machine-readably as
  `blocked_routes.SOURCES_CHECKED_QUEUE_82657BD` +
  `QUEUE_82657BD_SCOPE`.

## Done (runtime)

### R1 — H6057 light_switch routed switch (readiness-review defect)
`switch.py._BOOLEAN_CONTROLS` now includes `light_switch`, so
the routed local adapter claims the exact
`switch_light_switch` / instance `light_switch` / value 0|1
grammar (kind ABSOLUTE, no semantic payload, confirmed-state
exact — all pre-existing validation). Profile qualification and
the fresh AA30 readback requirement are untouched. Deliberately
**not** added to the cloud adapter's whitelist
(`cloud_coordinator._BOOLEAN_CONTROLS`): no cloud capability
instance for it is evidenced, so local-only/linked routing can
never substitute a cloud command. Regression tests drive the
public entity `async_turn_on/off` through the actual
UnifiedDeviceRouter in merged-automatic and local-only configs
(local writes only, zero cloud calls) and pin invalid
instance/value/kind shapes as unsupported.

### Device-music negative-ACK error presentation
`GoveeDeviceMusicEffectSelect.async_select_option` now wraps
the sequence writer's `RuntimeError` (rejected A3/65 upload
ACK) into the localized `device_command_failed` HomeAssistantError,
per the readiness review. State-after-ACK behaviour unchanged.

### BK major constant — confirmed, no longer inferred
7.6.21 `Category.java:25-26` in the 82657bd evidence defines
`type_data_post = "1"`, `type_data_roadmap = "2"`;
`apk_traced_controllers` provenance updated (`2.01.01` = BK_01
was already the behaviour). The 91650c5 still-blocked item
"BK major constant confirmation" is closed.

## Done (frames-only, not sent at runtime)

### Music selector / sensitivity serializer
Exact chain traced in 7.6.21 controllers:
`SubModeAbsMusic.getWriteBytes()` =
`[22, effectCode LE16, sensitivity]` (default sensitivity 99),
sent by `ModeControllerNoEvent` (cmd 5, write proType 51) as
`33 05 16 <code LE16> <sensitivity>`, composed
upload-then-selector by `MusicModeComposeController`.
Ported as `device_music_protocol.build_music_selector_frame` /
`parse_music_selector_valid_bytes` with golden + refusal tests.
**Not wired**: the selector sub-mode comes from the
caller-constructed `MultipleController4Music.k`, and no
supplied caller binds `SubModeAbsMusic` to
H6057/H6078/H7033/H7037/H610B or states the sensitivity range.
Single missing artifact: that caller trace (or goods-type
dispatch selecting the sub-mode) for a named SKU. Music
readback for the wired SKUs likewise remains unevidenced;
current option stays last-ACKed-upload.

## Blocked — single exact artifact each (sources above searched)

- **Native settings beyond H6057 light_switch** (15 records in
  `native_light_settings.BLOCKED_NATIVE_SETTINGS`, refined):
  delay-close/auto-time/volume/logo/main-switch/worry-free —
  serializer only, zero caller hits in any packet. Sleep (cmd
  17) / wake (cmd 18): parse consumed by H1771, H705A/H706789,
  H3401 and straightfloorlamp `Info4Detail`, but no write
  caller. On/off-memory: `ControllerOnOffMemory` callers named
  for H61D3, H705A/H706789, H608A, H1771 and straightfloorlamp
  goods 312/377, but that kt class (cmd 65 vs 66, plain-vs-typed
  form per SKU) is not supplied. Energy-saving/light-indicator
  share cmd 22 with different payloads; prompt-tone (55) /
  guide-light (56) controller classes absent; without-interrupt
  only a settings-bean field. Artifact per setting: caller/
  selection trace naming SKU + exact form, or BLE capture
  toggling it on a named SKU.
- **Richer DIY per-SKU selection**: DiyConfig selection itself
  is resolved and fail-closed (N3 + BK above); envelopes exist.
  Missing: runtime caller identity (goods/pact/hard-version per
  profile — profiles carry none) plus
  DiyTemplate/DiyStudio/DiySendData producer trace naming
  SKU→controller/command. Registry text updated to say so.
- **R16D0 interpretation**: unchanged — exact (2,1) profile,
  kelvin_tint, gradual, unknown-TLV retention already wired.
  Artifact: AC status capture from a real R16D0 (pact 2,1)
  showing walk/tint TLVs beyond color_group/gradual. No
  R16D0-named source exists in any packet (0 Java hits).
- **R2A80/R2A81 status/scenes/music**: new registry item.
  pact_h6099 `Support.java` (investigation, old-7.5.30
  classes8) gives goods327 scenes op set {0,1,2,3} via
  `ScenesM` catalogue + `ScenesOp.parseSceneV1`, but the
  goods327 catalogue rows are not supplied — that catalogue is
  the single scenes artifact. New device music is
  **negatively** evidenced for goods327
  (`isSupportNewMusicMode` = goods 273/253 only), not merely
  unproven. Wider status: goods327 status grammar absent.
- **H3010–H3013 beyond power/brightness**: 0 Java hits in all
  packets; only the goods411/h7020 generated row. Artifact:
  app-traced static RGB/CT/segment form for goods411.
- **H7106/H7112/H7149 beyond power**: only
  TimerSupport/ThermometerSupport predicates and an
  `H7106TempConfigObject` reference; no serializer/caller.
  Artifact: exact APK serializer trace per model.
- **R6842 Kelvin**: 0 R6842 hits; `KmpProtocolHelper` dispatches
  goods381/382 to `KmpH6840Protocol`, whose class is absent
  from every packet. Artifact: that class / exact CT
  serializer for goods381.
- **H1162 beyond power**: only rgblight set membership and
  `H1162HintM` hint handling; no caller/serializer/session.
  Artifact: BLE capture of app pairing/controlling H1162, or
  its APK caller trace.
- **Zones (H1250/H1880/H601F)**: H1250/H1880 effect codecs are
  ported (`h1250_h1880_effect_protocol`, transport refusal
  pinned); no local transport wrapper/selector/ACK in any
  packet, raw `50` payload never sent. H601F stays Matter-only.
  Artifact: LAN/BLE capture of app driving zones locally
  (H1250/H1880); Matter endpoint dump (H601F, confirms route
  only).
- **H705A music runtime**: CuiCan 49 / LiuYing 81 stay
  frames-only; speculative-grammar ACK (byte 2) still
  contradicts V2 music ACK (byte 3). Artifact: H705A A3/41 ACK
  layout evidence.
- **Gateway/BLE acquisition** (H5040-family, H5054,
  H5023/H5024/H5026, H5081, H5210, H5192/H5194, H5129 motion,
  H613G/H6192 session/encryption): re-checked against the full
  packets; no new caller/serializer/session appeared. Existing
  single-artifact records in `blocked_routes`/`gateway_blocked`
  stand (capture or exact caller trace per model).
- **49 unmatched + 369 catalogue-basic**: unchanged; per-SKU
  goods/pact/class/session evidence is the artifact. Registry
  label corrected 374→369 (five music profiles left the row).

## Files changed vs 82657bd-fix

Production: `switch.py` (R1), `select.py` (ACK error wrap),
`device_music_protocol.py` (selector frames-only),
`apk_traced_controllers.py` (BK provenance + queue registry),
`native_light_settings.py` (refined blocked records),
`blocked_routes.py` (sources-checked/scope records).
Tests: `test_s1_adapter_contract.py` (+3),
`test_queue_82657bd.py` (new, +7). This report.
No coverage-count, profile, packet-gate or entity-surface
change; all-device goal not declared complete.
