# Batch C — Richer/settings/zones/H1162/catalogue finish-work (b8061b6)

Local only. No push, no install, no live Home Assistant, no Drive
upload, no valve operation. Base: `b8061b6-fix` (8c1aad42 content,
1115/1115 re-verified before edits). Work copy:
`~/workspace/govee-review/b8061b6-children/batchC/`.

Evidence: uncle b8061b6 review set; local `~/workspace/govee-review/`
text search (deduplicated); teh-hippo/ha-govee-led-ble @7a9b07a (MIT)
speculative `.ksy` text read only (not extracted/run); public
manual/product/PyPI text for H1162/H5089/H60B0/R16D0. Hardware proof
does not gate evidenced experimental code; no frame/layout was
invented and no sibling grammar was assigned by name similarity.

## Suite

- Baseline: 1115 ran, 1115 passed, 0 skipped, 0 failed.
- Final: **1123 ran, 1123 passed, 0 skipped, 0 failed**
  (`python3 -m unittest discover -s tests`, Python 3.12.3).
- New tests: `tests/test_batchc_b8061b6.py` (8 tests). Coverage
  snapshot regenerated with its builder (665 rows, buckets
  unchanged: catalogue-basic 374, explicit 66) so `--check` is
  drift-free.

## Per item

### 1. Richer uploads/settings/revision branches — partly done

Done (exact frames, EXPERIMENTAL/speculative labelling preserved):

- Gradual `33 A3 <0|1>` wired as verified boolean control where
  the SKU grammar names AA A3 readback: H1AB2, H705A, H607C.
  Query `AA A3`, reply flag parsed, packet gate admits only
  declared profiles. H1771 has no AA A3 domain: builder exists
  pure, profile does not declare it, gate refuses.
- Power-on `33 41 02 <0=previous|1=on|2=off>` wired verified
  where AA 41 readback exists: H1AB2, H607C (select entity via
  existing infrastructure; speculative reply shape handled in
  notifications). H1771/H705A refused.
- Pure gate-admitted writes with no readback claim, declared via
  new `ModelProfile.speculative_setting_writes`: H705A configured
  strings `33 0F <1..9>`, H705A refresh-IC `33 42`, H607C zone
  enable `33 30 <0=pole|1=base> <0|1>`. H1771 zone
  `33 36 <source> <0|1>` is a pure builder only (not declared).
- Music palette bodies pure builder/parser
  (`41 <mode> <count 1..8> <RGB...> <opaque tail>`) for the
  speculative four; exact-body tests.

Blocked (single artifacts):

- A3/A1/A4 effect/DIY/music companion upload transport, music
  selectors, DreamView: speculative bodies do not settle
  fragmentation/ACK/activation/default-palette/revision
  semantics. Missing: exact APK caller trace or BLE capture of
  upload+activation per family with firmware/Pact revision.
  Gate still refuses upload frames and music selectors.
- H1AB2 limit `33 0E`: shares gradual flag body in the .ksy;
  semantics ambiguous. Missing: caller trace/capture naming the
  limit field. Still refused.
- Static brightness-all (sub 3), strip calibration, revision
  branches: page/calibration/revision semantics differ per SKU
  and are not qualified. Missing: per-SKU caller trace/capture
  with firmware/Pact/string identity. Still refused.

### 2. H5089 RGB / remaining schedules — partly done

Done: schedule read-merge-write generalised from enable-only to
named fields only, with fresh read, exact preservation of
unknown `extra/repeat/wake_time/close_time/cur_time/RGB/kelvin`,
readback field verification, publish only from readback.
Number entities (config category, raw-byte brightness, no
invented unit): wake hour 0–23, wake minute 0–59, wake end
brightness 0–255, sleep start brightness 0–255. Exact-frame
tests prove only the targeted byte changes and unknown/RGB/
kelvin round-trip.

Blocked: steady RGB and unknown field semantics. Recorded in
`blocked_routes.H5089` (`completed=False`). Missing single
artifact: BLE capture of the app setting at least two known
steady colours (write+reply, firmware) proving channel
order/scaling, plus wake/sleep timer setting for
`extra/repeat/wake_time/close_time/cur_time`. Account/AWS RGB
is not local BLE evidence; no steady-RGB control was exposed.

### 3. H60B0 on-device gaps — partly done

Done: music sensitivity byte wired. Builder
`33 05 13 <code> <sensitivity 0..99>`, default 99 byte-identical
to the shipped `...63` frame; coordinator state + config number
entity that re-sends only a locally known preset and refuses
when no preset is known (no invented mode). Native-frame gate
and parser accept exact sensitivity shapes. Pure layouts pinned:
power-on `33 41 02 <state>`, source-info high-nibble flags
(master/top/side/bottom, rest opaque), counted music palette
body builder/parser.

Blocked: Custom palette live upload/activation and status
readback. Recorded in `blocked_routes.H60B0`. Missing single
artifact: exact H60B0 BLE capture or APK caller trace for
Custom upload/activation and status replies with firmware/Pact
revision. Hippo music-mode naming conflicts with shipped preset
names, so presets were not renamed. State remains optimistic/
unknown until set locally.

### 4. H1250 zones / H1880 zones / R16D0 — blocked, unchanged

No new evidence found. Existing records stand (`completed=False`):

- H1250: whole-light LAN shipped, zones refused. Missing:
  local LAN/BLE capture of the app driving H1250 zones or exact
  APK zone serializer trace with firmware (or explicit
  cloud-only confirmation with class evidence). H1232/H1252
  zone frames not assigned.
- H1880: whole-light LAN shipped from official WLAN guide,
  tri-zone/projector effects refused. Missing: advertisement
  identity + app BLE/LAN session capture exercising projector
  zone/effect controls, or exact APK caller trace.
- R16D0: pact-gated BK lead only, no H6076 alias. Missing:
  pinned-commit text of Brady-Woods `spec/devices.yaml` R16D0
  row, or advertisement + BLE session capture.

### 5. H1162 controller/accessory — blocked, record strengthened

Not a light; no light profile/alias created. Manual/product
evidence recorded: Music Sync Box II, Bluetooth group control
of up to 7 other lights, 22 music modes, one button (short
press standby/on, 3s long press power-off, five short presses
reset), app Bluetooth pairing. Controller functions remain
unimplemented. New machine-readable record
`blocked_routes.H1162`, bucket
`ACCESSORY_FUNCTIONS_UNIMPLEMENTED`, `completed=False`; const
lead updated. Missing single artifact: APK caller trace for
H1162 controller functions or BLE capture of app
pairing/controlling it including advertisement name/hex, GATT
UUIDs, frames/replies for power/standby, music
mode/sensitivity, group/member selection, battery/status,
firmware/hardware versions.

### 6. Catalogue-basic qualification remainder — verified, blocked remainder

374 basic-confirmed generic legacy RGB, 0 newly featured on
BLE, counts/profile invariants re-verified by the full suite
and regenerated coverage snapshot (665 rows). LAN capability
was not copied into BLE profiles; RGBIC membership was not
treated as a segment frame. Remainder recorded as
`blocked_routes.CATALOGUE_BASIC_374` (`completed=False`):
per-SKU/family exact APK serializer/caller trace or BLE
capture showing CT/scenes/music/segments/readback/DreamView
with revision/Pact/firmware. There is no single generic
artifact; unknown capability stays explicit.

## Files changed (vs base)

Production:
- `custom_components/govee_connect/speculative_grammar_protocol.py`
- `custom_components/govee_connect/const.py`
- `custom_components/govee_connect/generated_protocol_adapter.py`
- `custom_components/govee_connect/coordinator_notifications.py`
- `custom_components/govee_connect/appliance_coordinator.py`
- `custom_components/govee_connect/appliance_control_entities.py`
- `custom_components/govee_connect/community_ports_protocol.py`
- `custom_components/govee_connect/coordinator.py`
- `custom_components/govee_connect/number.py`
- `custom_components/govee_connect/blocked_routes.py`

Docs (regenerated coverage snapshot):
- `docs/coverage-v0.6.8/Govee-v0.6.8-Device-Coverage.csv`
- `docs/coverage-v0.6.8/Govee-v0.6.8-Device-by-Device-Coverage.md`

Tests:
- `tests/test_batchc_b8061b6.py` (new, 8 tests)
- `tests/test_grammar_port_batch1.py` (settings now wired where
  readback exists; refusals narrowed to H1771/limit/music)
- `tests/test_blocked_routes_batch2_v068.py` (registry +4 records)
- `tests/test_partial_controls_v068.py` (H5089 number names)
- `REPORT-BATCHC-B8061B6.md` (this file)

Patch: `~/workspace/govee-review/b8061b6-children/batchC.patch`
(diff vs base including untracked files, excluding `.git`,
`__pycache__`, and the patch itself).
