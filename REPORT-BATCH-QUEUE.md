# Batch queue — remaining APK-scoped implementation (groups 2–8)

Base: `~/workspace/govee-review/0c7d74a-fix` (1250 tests) copied to
`~/workspace/govee-review/0c7d74a-children/batch-queue`.
Result: **1266 tests, OK** (`python3 -m unittest discover -s tests`,
15.9s; baseline re-run first: 1250 OK). No push, no install, no live
HA, no valve operation. Parallel-owned files untouched:
`h5901_valve.py`, gateway valve section, `const.py` exact-pact
section, `h5199_*`, `richer_light_upload_protocol.py` H705A branch
(read-only import of its A3 packetizer only).

## Evidence inspected

Review MD (groups 2–8), queue CSV (515 rows), and all supplied
traces: `apk-traces/comm-7.6.21` (43 files),
`controllers-7.6.21` (286), `h5901-older-recovered` (287) = 616
files. Grep of every trace for the named SKUs
(H5040/H5041/R5044/H5054/H5023/H5026/H5081/H5210/H5129/H1162/
H7106/H7112/H7149/R16D0) matches **only H5901 classes** — no caller,
serializer, or session class for any group-2/4/6 named device was
supplied. The traces do contain the generic light controllers,
comm packetizers, music controllers, and secret-key controller;
those are implemented below. Declared path ≠ full coverage;
catalogue-only rows were not promoted; no cloud substitution;
device-resident music in scope, phone audio excluded.

## Done (new code)

`custom_components/govee_connect/apk_traced_controllers.py`
(+ `tests/test_apk_traced_controllers.py`, 16 tests):

- **Native settings serializers/parsers**, byte-exact from traced
  classes: delay-close (cmd 11, incl. traced 0:00→1min quirk),
  auto-time (10, clamped), energy-saving (22), light-indicator
  (22, forever/window; cmd-22 sharing documented, never inferred),
  without-interrupt (53), worry-free-at-night payload (54; bean +
  constant traced, controller class absent — labelled as such),
  volume (51), logo (0xA6), main-switch (1), sync-time (9, raw
  leading fields), sleep (17), wake-up (18), on/off-memory
  (65, and 66 H70BX only when explicitly passed; plain + typed
  `[2,type]` forms), gradual-change (`33 A3 [0/1]`).
- **Secret-key session step** (H613G/H6192): read `AA B1`, check
  `33 B2 <token>`, reply parser (first byte 1 + 8-byte token).
- **Device-resident music**: `MultiMusicController` payload
  `[subMode, count, RGB…]` in A3 cmd-65 frames;
  `MultipleController4Music` companion envelope (A3 cmd 65;
  sensitivity is not on the wire). Removes the previous
  "companion upload absent" envelope blocker.
- **Richer DIY upload envelopes**: legacy A1 packetizer
  (`MultipleControllerComm`: start `[0,count,p()]`, 16-byte
  chunks, `FF` end) + reassembler with corruption rejection;
  `DIY_UPLOAD_ROUTES` registry (V0Old A1 cmd 2; V0 A3 cmd 4;
  V3 cmd 3; V3_1 cmd 87; V6 cmd 9; V1/V2/V3_2/V4/V7 refused with
  exact missing class/command). H705A branch not touched (F5).
- **R2A80/R2A81 uneven groups** exact mapping
  `[[0,1,2],[3,4,5,6],[7,8,9],[10,11,12,13]]` + gradual serializer.
- **`QUEUE_REGISTRY`**: machine-readable per-item done/partial/
  blocked with a single named artifact for every non-done item,
  covering all of groups 2–8 (tested).

No SKU wiring was added: the supplied traces contain no caller
classes, so which SKU selects which controller is unevidenced.
Wiring any frame above into a profile/coordinator without that
caller evidence would be catalogue-only invention.

## Per-item status (groups 2–8)

| Item | Status | Single artifact needed |
|---|---|---|
| H5040/H5041/R5044 gateway | blocked | BLE capture outside pairing: advertisement, GATT UUIDs, frames, firmware |
| H5054 leak | blocked | H5040 gateway-local capture or SDR/rtl_433 decode |
| H5023/H5024 contact/motion | blocked | H5040 capture reading bound leaf, or RF decode |
| H5026 camera/motion | blocked | LAN capture of local motion/photo delivery, or APK caller naming transport+serializer |
| H5081 plug | blocked | LAN-API response from real H5081 (contradicts manual/wiki; record firmware) |
| H5210 climate | blocked | Advertisement + scan-response capture with displayed values + firmware |
| H5192/H5194 local BLE (grp 3) | blocked | Direct-BLE caller trace / capture without account transport |
| H5129 motion | blocked | Advertisement captures idle/motion/light states + firmware |
| H1250 zones | blocked | LAN/BLE capture driving zones locally |
| H1880 zones/effects | blocked | Advertisement + session capture exercising projector controls |
| H601F zones | blocked (Matter) | Matter endpoint dump (confirms Matter only) |
| H1162 beyond power | blocked | BLE capture pairing/controlling H1162 |
| R16D0 walk/tint | partial (existing exact row/tint/gradual) | AC capture from real R16D0 pact (2,1) |
| R2A80/R2A81 gradual/groups | partial (serializer + groups done; const wiring parallel-owned) | Caller evidence goods327 selects gradual controller |
| R6842 Kelvin | blocked | Exact CT serializer/caller for goods381 h6840 |
| H3010–H3013 beyond power/brightness | blocked | App-traced static form for goods411 |
| H7106/H7112/H7149 beyond power | blocked | Exact APK serializer trace per model |
| H613G/H6192 secret-key | partial (frames done; coordinator/profile wiring parallel-owned) | Caller trace: command override + frame-encryption version |
| Native settings | done (serializers); SKU wiring blocked | Per-SKU caller classes |
| Prompt-tone/guide-light | blocked | Controller classes (only cmd 55/56 + events traced) |
| Device-resident music | partial (envelopes done) | `AbsNewMusicEffect.toBytes` + per-SKU sub-mode caller |
| Richer DIY uploads | partial (envelopes done) | `DiyProtocol.toBytes`/graffiti payload + per-SKU selection |
| 49 unmatched omitted | blocked | Exact goods/pact/class/session per SKU (none in traces) |
| 374 catalogue-derived generic | blocked for richer claims | Per-SKU pact qualification + traced caller |

Counts: queue 515 rows = 374 catalogue-derived, 57 experimental
(27 with F3 exact-pact, parallel batch), 64 no-live-route
(incl. 49 unmatched + H613G/H6192 + named group-2 devices).
This batch: 1 new module, 1 new test file, 16 new tests,
1266/1266 green, 0 existing files modified.

## Files

- `custom_components/govee_connect/apk_traced_controllers.py` (new)
- `tests/test_apk_traced_controllers.py` (new)
- `REPORT-BATCH-QUEUE.md` (this file)
- Patch: `~/workspace/govee-review/0c7d74a-fix/patches/batch-queue.patch`
