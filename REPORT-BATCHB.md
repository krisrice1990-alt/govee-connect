# Batch B — cloud/LAN/projector blocked routes (2026-12-13)

Models: H5081, H601F, H1250, H1880, R16D0.
Base: `blocked-routes/` (1042/1042 verified in this copy before edits).
Work tree: `blocked-routes-children/batchB/` only. No push/install/live HA/Drive.
Direction applied: ship evidenced code labelled honestly, no hardware-proof
gate (users report back); no invented protocol/frame/layout, no alias by
name-match alone.

## Sources searched (all local, text-only; nothing third-party extracted/run)

- Tree: `blocked_routes.py`, `cloud_api.py`, `cloud_entities.py`,
  `lan_capabilities.py`, `lan_light.py`, `lan_coordinator.py`,
  `plug_protocol.py`, `community_family_protocol.REFUSALS`, `const.py`
  (WORKER_C_RESOLVED_ROUTES, BATCH4_LAN_ROUTED_SKUS), REPORT-BATCH2.md,
  REPORT-CONTINUE-2026-12-13.md.
- Uncle `uncle-2026-12-13/5b22814/`: READ-FIRST, Full Review,
  EXTENSIVE-HANDOFF, START-HERE brief, Remaining-Implementation-Queue.csv,
  Device-Coverage.csv — per-model rows are classification/asset text only,
  except H1250's dependency declaration (below) and H601F's conditional
  cloud-zone note. No new caller/serializer/session/capture for any model.
- Local inputs `impl-blocked-0.6.8/inputs/`: coverage-details JSON +
  device-by-device coverage MD (rows read for all five; H1250
  `lan_dependency_features=23`, others null), hippo-7a9b07a tree text
  search (none of the five appears).
- Brady-Woods `spec/devices.yaml`: searched all of `~/workspace/govee-review/`
  — not present anywhere. R16D0 row/layout still unread.

## Per model

### H5081 — FIXED (cloud path; local still honestly blocked)
AWS-only plug (Wi-Fi-only manual, homebridge wiki LAN red/AWS green/BLE red).
Verified the generic Developer-API path already serves it capability-gated:
`entity_specs` yields exactly `[switch powerSwitch]` when a writable
powerSwitch is reported on a socket-typed device, nothing when no/duplicate
capability is reported — never guessed from the SKU. Added explicit
labelling: `cloud_api.CLOUD_ONLY_ROUTE_NOTES["H5081"]` +
`cloud_only_route_note()`, surfaced as `govee_cloud_only_route` entity
attribute in `cloud_entities.py` (device info already labels
"Cloud — Govee Developer API"). No local claim; plug row stays
`insufficient_evidence`, community refusal stays.
Still missing (local): any local transport evidence — none exists; a
Developer-API capability dump from a real H5081 account would confirm
which instances it reports.

### H601F — FIXED/VERIFIED (cloud zones; local = Matter, labelled)
Cloud segmented zones were already implemented; verified end-to-end in
code: `SEGMENTED_ZONE_MODELS` main=(6,), ring=(0,1,2,3,4,5)
(homebridge-govee #1223), both segmented caps required exactly once,
`GoveeCloudZoneLight` writes segmentedBrightness/segmentedColorRgb with
exact value validation, optimistic state (no readback claimed). Added
Matter labelling via `CLOUD_ONLY_ROUTE_NOTES["H601F"]` /
`govee_cloud_only_route`: local route is Matter (HA Matter integration),
no LAN/BLE invented. Exact zone/write-value tests added.
Still missing (local): a Matter transport in this tree (out of scope by
design) or any LAN/BLE serializer evidence (none in any source).

### H1250 — FIXED (whole-light LAN; zones still refused)
Evidence: govee-local-api 3.3.1 `GOVEE_LIGHT_CAPABILITIES[H1250]` recorded
in coverage details — features 23 = 0x17 (RGB, Kelvin, brightness, scenes),
segment count=0, "CONDITIONAL on firmware LAN API"; uncle 5b22814 queue
row identical; pinned develop row 0x1F/17 segs/(2000,9000)K.
Two real defects fixed in `lan_capabilities.resolve_lan_capabilities`:
(1) when the installed table lacked the row the resolver kept H1250
on/off-only; (2) when a newer table rowed 17 segments, segment entities
leaked despite zone refusal (LAN ptReal ignored, main panel segment 16
outside cloud range 0-15, dead cloud toggles — homebridge-govee #1333).
Now `WHOLE_LIGHT_ONLY_LAN_RECORDS["H1250"] = (0x17, 0, (2000, 9000))`:
recorded row fills in when installed table has none (provenance
`recorded_whole_light_dependency_row`), and SEGMENT_CONTROL is always
stripped / segment_count forced 0. Cloud zones stay absent, dead toggles
stay suppressed. Firmware LAN acceptance conditional — users report back.
Still missing (zones): LAN/BLE capture of the app driving H1250 zones
locally, with firmware recorded.

### H1880 — STILL BLOCKED (asset-only projector)
Re-searched everything above: APK asset listing only (7.6.21/7.7.10);
uncle/coverage rows asset-only, coverage-details
`lan_dependency_features=null`, hippo no match, in-tree refusal-only, no
LAN/BLE/cloud row anywhere. Nothing wired.
Exact missing artifact: advertisement identity + app BLE/LAN session
capture exercising projector controls (power/brightness/colour/effects),
or an exact APK caller trace naming its transport + serializer.

### R16D0 — STILL BLOCKED (lead only, no alias)
Brady-Woods pact (2,1) BK row grouped H6076/H8076 remains a PyPI-README
lead only; `spec/devices.yaml` is not in any local input (searched whole
govee-review tree), uncle/coverage rows asset-only, hippo no match.
No alias to H6076, no profile/LAN row registered.
Exact missing artifact: pinned-commit text read of the devices.yaml R16D0
row (grammar/support tier), or an R16D0 advertisement + BLE session capture.

## Files changed

- `custom_components/govee_connect/lan_capabilities.py` — H1250 whole-light
  record + segment stripping + provenance label.
- `custom_components/govee_connect/cloud_api.py` — CLOUD_ONLY_ROUTE_NOTES
  (H5081/H601F) + cloud_only_route_note().
- `custom_components/govee_connect/cloud_entities.py` —
  govee_cloud_only_route attribute.
- `custom_components/govee_connect/blocked_routes.py` — records updated for
  all five models (completed stays False: local/zone gaps remain).
- `tests/test_blocked_routes_batchb_v068.py` — new, 14 tests.
- `tests/test_exact_routes_v068.py` — H1250 expectation updated
  (segment_count 17 → 0 + whole-light caps asserted; justified by fix).
- `tests/test_queue_qualification_v068.py` — H1250 removed from
  unknown-SKU list (recorded row now resolves).
- `REPORT-BATCHB.md` (this file), `batchB.patch`.

## Suite

- Baseline in this copy: 1042 tests, OK.
- After: **1056 tests, OK** (1042 + 14 new), `python3 -m unittest discover -s tests`.
