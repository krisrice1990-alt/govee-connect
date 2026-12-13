# Final batch A — R16D0, H5610, H5196/H5199, H5210 (+H1880)

2026-12-13. Base: `~/workspace/govee-review/blocked-routes-final/`
(baseline re-verified in this copy before edits: **1097/1097**).
Work copy: `~/workspace/govee-review/blocked-final-children/batchA/`.
Local only: no push/install/live HA/Drive. Public-source text reads
only (browser search/open + GitHub read tools); nothing third-party
extracted or run; no frame/layout invented; no valve/heater operated.

## Per route

- **H1880 — whole-light LAN implemented (quick-check find).**
  Govee's official WLAN guide
  (https://app-h5.govee.com/user-manual/wlan-guide, read
  2026-12-13) lists "H1880 Govee Tri-Zone Galaxy Light Projector"
  under LAN API Supported Products; the guide's generic commands
  are turn / brightness (1–100) / colorwc (RGB +
  colorTemInKelvin 2000–9000, 0 = RGB only) / devStatus.
  Corroborated by damient/govee-toolkit
  `docs/lan-supported-devices.md` @3110d139 (retrieved 2026-11-30,
  H1880 "listed, not verified"). Implemented as
  `lan_capabilities.WHOLE_LIGHT_ONLY_LAN_RECORDS["H1880"] =
  (0x07, 0, (2000, 9000))` with provenance
  `official_govee_wlan_guide`: RGB/Kelvin/brightness only — no
  scenes bit (guide documents none; an installed dependency row
  cannot add scenes/segments), no tri-zone/effect/BLE grammar.
  Matter cert CSA263W8MAT54456-24 noted as a separate route.
  Counts unchanged (H1250 precedent: whole-light LAN rows stay in
  the 19 no-live-local count). Record stays `completed=False`:
  zones/effects still need a capture/APK caller trace.
- **R16D0 — still blocked.** Brady-Woods govee-ble-local PyPI
  README re-read at latest 1.10.0
  (https://pypi.org/project/govee-ble-local/): still only the
  pact-(2,1) BK-firmware row grouped with H6076/H8076, with
  segment-walk/Kelvin-tint behaviour mentioned for the group; no
  devices.yaml row text (capabilities/segments/Kelvin/support
  tier). GitHub read tools: `get_file_contents
  spec/devices.yaml` on Brady-Woods/govee-ble-local → 404, code
  search R16D0 → 0/incomplete (repo not readable from here).
  FCC filing 2A7VD-H6076AB lists an R16D0 label (Smart Floor Lamp
  Original Midnight) — identity only. Absent from Govee's WLAN
  guide. **Missing artifact:** pinned-commit text of the
  `spec/devices.yaml` R16D0 row, or an advertisement + BLE
  session capture. No H6076 alias registered (its
  scenes/music/effects would be invented for R16D0).
- **H5610 — still blocked.** homebridge-govee issue #1425
  comments (2026-12-11) confirm beta 11.41.1-beta.17 decodes
  per-probe temperature + base battery from the Bluetooth signal,
  but the layout is not in any retrievable text: main/latest
  branch ad78e97 code search finds H5610 only in
  `lib/utils/constants.js` (sensorProbe list) and
  `test/model-snapshot.txt`; no beta branch exists; lasswellt
  @1bc6e2f only copied constants. **Missing artifact:** the
  beta.17 commit diff / `lib/device/sensor-probe.js` text at that
  version, or a raw advertisement capture with known probe
  temperatures. No parser invented.
- **H5196/H5199 — still blocked.** lasswellt/govee-homeassistant
  @1bc6e2f code search: only copied homebridge constants
  (hb_constants.js / hb/constants.js) plus an H5199 quarantine
  test — no register map, no per-SKU transport proof; HA
  govee_ble list has neither. **Missing artifact:** per-SKU AWS
  IoT register map/capture (as lasswellt #174/#197 for
  H5192/H5194) or a Developer-API capability/state dump.
  `meat_probe_protocol` still refuses both SKUs.
- **H5210 — still blocked.** lasswellt code search 0 hits,
  homebridge main code search 0 hits, HA govee_ble supported list
  has no H5210; only the FCC grant 2A7VD-H5210 (2026-11-23).
  **Missing artifact:** raw advertisement + scan-response capture
  with displayed temperature/humidity/battery and
  hardware/firmware versions. No sibling layout inherited.

All six records now carry `SOURCES_CHECKED_BATCHA_FINAL` with the
exact sources/URLs/commits above.

## Tests

New `tests/test_batcha_final_v068.py` (6 tests: H1880 record,
installed-row scene/segment stripping, no BLE profile/alias,
final source lists, R16D0/meat/thermo refusals). Updated pins:
batch-2 registry source-list tuple, batch-A record sources,
batch-B/worker-C H1880 assertions. Full suite in batchA copy:
**1103 ran, 1103 passed, 0 skipped, 0 failed** (baseline
1097/1097, +6 new).

## Files changed vs blocked-routes-final

New: `tests/test_batcha_final_v068.py`, this report.
Modified: `custom_components/govee_connect/lan_capabilities.py`,
`blocked_routes.py`, `community_family_protocol.py`,
`docs/SUPPORT.md`, `docs/COVERAGE-MATRIX.md`,
`docs/PARITY-LEDGER-v0.6.8.md`,
`tests/test_blocked_routes_batch2_v068.py`,
`tests/test_batcha_meat_motion_v068.py`,
`tests/test_blocked_routes_batchb_v068.py`,
`tests/test_blocked_routes_workerc_v068.py`.
Patch: `../batchA.patch` (vs base, excludes `__pycache__`).
