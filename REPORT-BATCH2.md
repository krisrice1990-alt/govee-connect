# Batch 2 — PURE-GRAMMAR 6 + ROUTES reassessment

2026-12-13. Base: `~/workspace/govee-review/continue-54b5ca11/`
(head 54b5ca11, baseline verified in the batch2 copy before edits:
**1000 ran, 1000 passed, 0 skipped**). Work copy:
`~/workspace/govee-review/continue-children/batch2/`. Local only:
no push/install/live HA/household devices/Drive upload/version
bump. No valve operated, no safety writes, no invented protocols.
Headline counts unchanged: 179 evidenced-wired + 378
catalogue-basic + 19 no-live-local = 576 (+1 alias token = 577);
hardware-verified remains H613E only.

## Sources checked (text-only)

- Base `REPORT-FIX-ALL-2026-12-13.md`, `REPORT-QUEUE.md`,
  `REPORT-BLOCKED-2026-12-13.md`.
- Uncle `uncle-2026-12-13/5b22814/` all files: READ-FIRST, Full
  Review, EXTENSIVE-HANDOFF, START-HERE brief,
  Remaining-Implementation-Queue.csv, Device-Coverage.csv,
  gateway probe script (read as text; its N2/N3/N4 findings were
  already fixed in the base tree). For every model below, these
  carry only the queue classification / remaining-work text
  already recorded in the tree — no new caller, serializer,
  session or capture evidence.
- Local inputs `impl-blocked-0.6.8/inputs/`:
  `Govee-v0.6.8-Device-Coverage-Details.json` and
  `Govee-v0.6.8-Device-by-Device-Coverage.md` rows for all models
  below (asset/classification evidence only; e.g. H5610's boundary
  there is the stale "as H5196" shorthand, superseded in-tree by
  the homebridge route record), and the teh-hippo 7a9b07a tree
  (text search only, nothing extracted/run: **none** of the models
  below appears in it).
- Brady-Woods `spec/devices.yaml`: **not available** in local
  inputs or the uncle set, so the R16D0 row (grammar/support
  tier) is still unread. Only the previously recorded PyPI 1.8.0
  README lead (pact (2,1) BK row with H6076/H8076) exists; no
  alias registered, third-party code not extracted/run.

## Result: nothing newly implementable; blocked records unified

No model below gained evidence that would honestly wire it, so
nothing was wired. Instead the scattered records are now unified
in one machine-readable registry,
`custom_components/govee_connect/blocked_routes.py`
(pure, stdlib only, imports nothing from the package, opens no
session, builds no frame): 17 records, each with bucket,
evidenced facts, and the **exact missing caller, serializer,
session/transport and capture**, the next unblocker, the sources
checked above, and `completed=False` (test-pinned — blocked ≠
completed). Tests cross-check the registry against
`gateway_blocked.py`, the sensor source-only boundaries and
`community_family_protocol.REFUSALS` so the records cannot drift.

Per model (full text in the registry):

- **Pure-grammar gateway four H5040/H5041/H5151/R5044**: pure
  helpers only; missing traced sub-device info-read controller,
  enumeration/info-read reply layout, advertised identity/GATT
  UUIDs/session. Unblocker: BLE capture outside pairing tracing
  that controller. R5044's name match to H5044 is NOT protocol
  evidence; no alias. (H5151 BleConstants values still not in
  supplied evidence, so no frame built.)
- **H5901 valve**: fail-safe checklist only
  (`H5901_FAIL_SAFE_PROOF`, all six unproven:
  power-loss/disconnect valve state, close acknowledgement,
  duration bound, failure reporting, gateway-reply mapping);
  `refuse_h5901_valve_write()` always refuses; valve never
  operated; gateway status reply stays uninterpreted beyond the
  sno echo.
- **H601F**: Matter-only local route; no LAN/BLE caller or zone
  serializer, no Matter transport in this tree; cloud zones
  (main 6, ring 0–5) are not local. Unblocker is a scope decision
  (HA Matter) or exact LAN/BLE serializer evidence (none found).
- **H5610**: BLE advertisement route identified (homebridge-govee
  #1425, beta 11.41.1-beta.17, per-probe temp + base battery) but
  advertisement byte layout (company id, offsets/scale/sentinel,
  battery byte) still missing — commit diff not in any source
  checked; no parser invented.
- **R16D0**: lead only (above); missing devices.yaml row /
  capture; no H6076 alias.
- **Meat probes**: H5192/H5194 AWS IoT ptReal pull (register map
  known upstream; missing AWS IoT account transport in-tree +
  read-packet builders/endianness retrieval); H5196/H5199 no
  per-SKU register map or proven transport; H5610 as above.
- **H5210**: 7.7.10 resource-listed, FCC 2A7VD-H5210
  2026-11-23, no parser anywhere; missing advertisement layout +
  raw capture with displayed values.
- **H1880**: APK asset listing only, no row anywhere checked;
  missing whole-device caller/serializer/transport + capture.
- **H5081**: AWS-only (Wi-Fi-only manual, LAN red/AWS green/BLE
  red); no local route in evidence; plug row stays
  `insufficient_evidence`.
- **H1250**: LAN declaration only, zones refused (ptReal ignored,
  dead cloud toggles, homebridge #1333); resolver keeps it
  on/off-only; missing local zone caller/serializer/session +
  capture.
- **H5129**: disputed — APK Outdoor Motion Sensor + pure
  motion-settings grammar vs community 6-byte climate reuse of
  the H5075 fixture; climate entities remain unverified
  diagnostic, no motion coverage claimed; missing motion layout
  + capture set across idle/motion/light states.

## Docs

- `docs/SUPPORT.md` meat-probe row corrected (was stale: H5610
  route + H5192/H5194 AWS-IoT pull now stated accurately) with a
  pointer to `blocked_routes.py`.
- `docs/PARITY-LEDGER-v0.6.8.md` meat row corrected + batch-2
  reassessment row.
- `docs/COVERAGE-MATRIX.md` / `docs/counts.json` regenerated
  (test count only: 1013 methods / 55 files; SKU counts
  unchanged).

## Tests

New `tests/test_blocked_routes_batch2_v068.py` (13 tests):
registry completeness/buckets, `completed=False` + exact-field
presence, sources-checked gaps (incl. devices.yaml absent),
consistency with gateway/sensor/community registries, and
per-route pins (H5610 layout, R16D0 no-alias, H5901 checklist +
refusal, H601F Matter-only, H1250/H5081, H5129 disputed).

Full suite in batch2 copy: **1013 ran, 1013 passed, 0 skipped,
0 failed** (Python 3.12.3, `python3 -m unittest discover -s
tests`; baseline 1000/1000, +13 new).

## Files changed vs base

New: `custom_components/govee_connect/blocked_routes.py`,
`tests/test_blocked_routes_batch2_v068.py`, this report.
Modified: `docs/SUPPORT.md`, `docs/PARITY-LEDGER-v0.6.8.md`,
`docs/COVERAGE-MATRIX.md`, `docs/counts.json`.
Patch: `batch2.patch` (vs base, excludes `.git`/`__pycache__`/
`inputs` and itself).
