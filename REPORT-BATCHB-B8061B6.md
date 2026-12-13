# Batch B — Gateway/RF, H5129 motion, probe acquisition (b8061b6)

Base: copy of `b8061b6-fix/` (8c1aad42 content) in
`b8061b6-children/batchB/`, baseline re-verified **1115/1115**.
Review pins b8061b61 (`uncle-2026-12-13/b8061b6/` READ-FIRST, Full
Review, Remaining Queue CSV, Coverage CSV). Local only: no
push/install/live HA/Drive/valve operation. Proof does not gate;
untraced frames/layouts do — none invented, catalogue membership
never treated as BLE/LAN proof. H1880 LAN, meat-probe transport
skeleton and Matter delegation from the base were not redone.

**Suite after: 1124 ran, 1124 passed, 0 skipped, 0 failed**
(`python3 -m unittest discover -s tests`, +9 new).

## Sources checked before declaring anything blocked

- Uncle b8061b6 set: rows for all 13 scope models are
  classification/asset text only — no new caller, serializer,
  session or capture. Full Review §6 items 2–4 and B4 (below).
- Base reports (REPORT-BLOCKED-FINAL, REPORT-BATCHB-FINAL,
  REPORT-BATCHA-FINAL, REPORT-BATCHC gateway/valve, etc.):
  single-artifact blockers, preserved.
- Local evidence text-only: `impl-blocked-0.6.8/inputs/`
  coverage-details JSON + device-by-device MD (asset/classification
  rows; `lan_dependency_features` null for scope models),
  hippo-7a9b07a tree text search (none of the scope models
  appears), whole `govee-review/` text scan (24,011 files; hits
  are copies of the same coverage/uncle material, no capture or
  layout). Nothing third-party extracted or run.
- Public text reads 2026-12-13 (search only): H5610/H5210/H5129/
  H5196/H5199 searches return no advertisement/register layout
  (generic Govee BLE lists omit them); H5040/H5151/H5054 results
  confirm account/BFF warnMessage polling via H5040 and H5151
  15–60 min batch upload, no local gateway session; H5026 FCC
  2AQA6-H5026 is a Wi-Fi smart motion sensor/camera (2402–2480
  MHz, Wi-Fi DTS test report) — transport refined, still no local
  protocol. Recorded in
  `blocked_routes.SOURCES_CHECKED_BATCHB_B8061B6`.

## Done (evidenced, exact-frame/negative tests)

### H5129 — review B4 repair (motion settings; motion decoding still blocked)
The Full Review B4 said the passive coordinator carried an older
H5129 exchange beside the newer strict settings session. Checking
the factories showed worse: `switch.py`/`select.py` each had two
passive-coordinator branches, the second unreachable — so the
strict H5127 settings switch was never added, and the live H5129
entities used the weak path (replies matched by command byte only,
no 20-byte/AA/XOR validation, no settings-policy boundary,
write-then-read in separate sessions, no read-first parse; the old
distance setter was also shadowed by a duplicate definition).

Fixed, preserving completed subsets and entity unique ids
(`_motion_light_sensor`, `_motion_distance_level`):
- Removed `_h5129_exchange`/`_apply_h5129_replies` and the
  duplicate setter. `async_read_h5129_motion_settings` and
  `async_set_h5129_light_sensor` now route through the one strict
  session (`async_refresh_sensor_settings` /
  `async_set_h5129_light_sensor_switch`): policy check
  (`enforce_not_cloud_only`), shared-characteristic refusal
  pre-send, AA/cmd/XOR reply validation, read-first + readback,
  state only from readback.
- `motion_settings` syncs from `settings_state` on refresh and on
  every strict setter, so preserved entities and strict entities
  cannot diverge.
- Merged the dead factory branches: H5129 keeps its preserved
  entities (now strict-backed, labelled experimental /
  hardware_proven=False, "motion advertisement layout not
  claimed"); H5127 strict switch is now reachable; other passive
  models get the strict factory's `[]`.
- Tests pin exact frames (`aa03`/`aa01` reads, `aa03,3303,aa03`
  read-write-readback), policy consultation, bad-XOR reply ignored
  with no write sent, and single factory branch per platform.

Motion *decoding* remains blocked (below); climate stays
unverified diagnostic. Settings ≠ motion coverage.

### RF leaves / H5026 — unified blocked records + H5026 transport refinement
H5023/H5024/H5026/H5054 were boundary-only
(`sensor_family_protocol`) and absent from the unified
`blocked_routes.BLOCKED_ROUTE_RECORDS`. Added all four with
evidenced/missing caller/serializer/session/capture and one exact
unblocker each, `completed=False`, sources =
`SOURCES_CHECKED_BATCHB_B8061B6`. H5026's boundary and record now
state the evidenced Wi-Fi camera transport (FCC 2AQA6-H5026)
instead of "transport unknown", and explicitly refuse registering
it as a BLE motion sensor or RF leaf on catalogue wording.

## Blocked — single exact missing artifact each

| Model | Missing artifact (only this unblocks) |
|---|---|
| H5040 | BLE capture of app connecting outside pairing (advertisement name/hex, GATT UUIDs, frames, firmware), tracing a sub-device info-read controller in the APK |
| H5041 | Same capture, on an H5041 (plus which sub-device families it serves) |
| R5044 | Advertisement + gateway BLE capture on an R5044, or an APK class tying it to the traced H5044 controllers (name match is not evidence; no alias) |
| H5151 | BLE capture outside binding with bound leak/thermo sub-devices, tracing the sub-device info-read controller + reply layout (BleConstants values are not in supplied evidence, so no frame built) |
| H5054 | H5040 gateway-local protocol capture, or Developer-API state dump showing a live leak value — or an explicit SDR/rtl_433 ingest design decision (upstream decode ≠ in-integration path; cloud-push shape already parsed with leak unknown, no push transport) |
| H5023 | H5040 gateway-local capture reading a bound H5023, or rtl_433-style RF decode evidence for this SKU |
| H5024 | Same, on an H5024 with motion trips labelled |
| H5026 | LAN capture of app receiving motion/photos locally, or exact APK caller trace naming transport + serializer |
| H5129 motion | Raw advertisement + scan-response capture set across idle, motion dark/light, light-sensor on/off, repeated triggers, with hardware/firmware versions |
| H5196 | Per-SKU register map (AWS IoT capture with known probe temps, as lasswellt #174 did for H5192) or Developer-API capability/state dump |
| H5199 | Same, on an H5199 |
| H5210 | Raw advertisement + scan-response capture with displayed temp/humidity/battery and hardware/firmware versions |
| H5610 | homebridge-govee 11.41.1-beta.17 commit diff (advertisement layout: company id, per-probe offsets/scale/sentinel, base-battery byte), or raw advertisement capture with known probe temperatures |

No sibling inheritance: H5192/H5194 registers not applied to
H5196/H5199/H5610, H5042/H5043/H5044 gateway layouts not applied
to H5040/H5041/R5044/H5151, climate layouts not applied to
H5210/H5129-motion.

## Changed files (vs base tree)

- `custom_components/govee_connect/passive_sensor_coordinator.py`
  — weak H5129 exchange removed, helpers strict-routed, sync.
- `custom_components/govee_connect/switch.py`, `select.py` —
  dead factory branches merged, experimental labelling.
- `custom_components/govee_connect/blocked_routes.py` —
  H5023/H5024/H5026/H5054 records, `SOURCES_CHECKED_BATCHB_B8061B6`,
  H5129 B4 note.
- `custom_components/govee_connect/sensor_family_protocol.py` —
  H5026 Wi-Fi camera boundary refinement.
- `tests/test_batchb_b8061b6_gateway_probe_v068.py` — new, 9 tests.
- `tests/test_blocked_routes_batch2_v068.py` — expected registry
  set + sources tuple updated for the four new records.
- This report. Patch: `../batchB.patch`.
