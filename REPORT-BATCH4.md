# Batch 4 — gateway leftovers (2026-12-13)

Base: `~/workspace/govee-review/continue-54b5ca11/` (head 54b5ca11,
baseline re-run in this copy before edits: **1000 ran, 1000 passed**).
Work copy: `~/workspace/govee-review/continue-children/batch4/`.
Local only: no push/install/live HA/household devices/Drive upload/
version bump. No factory/reset writes, no invented protocols, H5901
valve never operated.

Evidence re-read: base `REPORT-FIX-ALL-2026-12-13.md`,
`REPORT-GATEWAY.md`, `REPORT-BLOCKED-2026-12-13.md`; uncle
`5b22814/` Full Review (gateway N2–N4 + batch 3), EXTENSIVE-HANDOFF
(gateway/fan/H5127 sections), gateway probes, Remaining Queue +
Device Coverage CSVs.

Result: **1009 ran, 1009 passed, 0 skipped/failed** (Python 3.12.3,
`python3 -m unittest discover -s tests`; compileall clean).
+9 tests in `tests/test_gateway_batch4_v068.py`. Headline counts
unchanged (179 evidenced-wired + 378 catalogue-basic + 19
no-live-local = 576, +1 alias = 577); `docs/COVERAGE-MATRIX.md` /
`docs/counts.json` regenerated (1009 methods / 55 files). No new
hardware proof; gateway acquisition still not hardware-validated.

## Implemented (mediated-leaf identity re-check found real gaps)

Re-checking H5107/H5109/H5310/H5058/H5059/H5830 after the framing
(N2) and stale-state (N3) fixes found that reply identity was only
half-validated: the coordinator checked the sno echo, but nothing
checked the reply's type byte or gateway-family compatibility, and
warning replies were keyed by their own sno/kind bytes. Fixed, with
exact-frame tests:

- `gateway_protocol.dispatch_gateway_info_reply`: `valid[1]` must
  equal the enumerated sub-device type, else `GatewayReadError`
  (failed read → coordinator invalidates, never publishes). Before:
  an H5310 pool frame answering an enumerated H5109 published as
  H5310 under that sno; a type-13 contact reply answering an
  enumerated type-12 H5058 would have published wet/dry where
  moisture must stay unknown (N4 leak). Pool model/sno and leak
  sno/type are also re-verified after parsing.
- New `GATEWAY_LEAK_FAMILY_TYPES` (h5043 = types 12/13, h5044 =
  types 2/4): a leak leaf outside its gateway family's traced
  parser (e.g. H5059 type 2 on an H5043, H5058 type 13 on an
  H5044) now stays `uninterpreted` instead of being fed to the
  other family's layout and published at wrong offsets. Traced
  combinations unchanged (incl. H5830 type 4 on H5044).
- `GatewayPairInfoCollector.records()`: duplicate-sno enumerations
  refused (sno is the addressing key; a duplicate would silently
  overwrite one leaf with another). Duplicate identifiers are
  *not* refused: placeholder/zero identifiers are not evidenced
  unique.
- `gateway_coordinator._read_warnings`: reply must match the
  requested sno **and** kind (`parse_warning_range`); a mismatched
  reply drops the requested range (unknown, not stale) and cannot
  overwrite another leaf's range. Before, the tracker keyed by the
  frame's own bytes, so a wrong-sno/kind reply published under the
  wrong leaf while the requested leaf's stale range kept showing.
- Unsolicited EE leak reports: additionally require the reading's
  type to be in the gateway family's traced types (same
  wrong-layout hole as dispatch, via the notify path).

## Byte-3 meaning + single-packet form (trace attempt)

No new trace is possible from the supplied evidence, and the record
now says exactly why (`gateway_blocked.GATEWAY_UNPROVEN_ASPECTS
["ac_continuation_framing"]`):

- Byte 3: `SingleReadMultiReplyComm` is cited only for metadata
  bytes 2–6 / offsets / terminal / final-length, with no field name
  for byte 3; the uncle probe header carries byte3=0. The evidence
  does not distinguish reserved-zero from a packet-count high byte
  or a total-length high byte. Nonzero byte 3 stays refused.
  Exact settling capture recorded: enumeration with **>= 13
  sub-devices bound** (body > 255 bytes) — byte3=1 proves a
  total-length high byte, byte3=0 rules that out.
- Single-packet form: **structurally impossible** for a real
  enumeration in one 20-byte frame (body = 1 + 20·count ≥ 21 bytes
  for count ≥ 1, exceeding even 19 data bytes; the start frame
  carries 12), and the coordinator never requests pair info for
  count 0. `packet_count < 2` stays refused — now as a derivation,
  not merely "untraced".

## Still blocked, records tightened (no wiring invented)

- **H5040/H5041/R5044/H5151**: re-checked against uncle 5b22814
  queue/coverage — all `PURE_GRAMMAR_ONLY` catalogue rows there too;
  no caller, serializer, session, GATT UUID or (H5151) BleConstants
  command-byte values/caller in the supplied evidence. Records in
  `gateway_blocked.py` updated with that re-check; exact missing
  capture/caller per model unchanged (BLE capture outside pairing
  + traced sub-device info-read controller; R5044 also needs any
  APK class tying it to H5044 — name match is not evidence, no
  alias registered).
- **H5054 SDR**: uncle queue `NO_DEDICATED_LOCAL_REGISTRY` (RF
  leaf). No SDR/rtl_433 ingest code exists in this tree and none
  was added; no SDR capture performed. Unblocker unchanged:
  SDR/rtl_433 ingest design decision, or H5040 gateway-local
  capture, or a Developer-API dump showing a live leak value.
- **Fan oscillation**: captured `33 16` (H7101/H7111, V1 encrypted
  session) vs APK `33 1F 01` (wired, plaintext) re-checked against
  the handoff fan section — no new capture/caller evidence.
  `FAN_OSCILLATION_WIRING_REFUSAL` now names the exact settling
  capture (e7 handshake, wrapped 33 16 on/off, wrapped power/speed
  + AA 1F readback on the same session, model + firmware).
  Production still sends only `33 1F 01`; the encrypted builder
  stays production-unimported (existing negative tests).
- **H5127 setters**: pure builders exist (radar `1A [4]`,
  only-identify-human `1F`, config params `05 [1]`+3×int16be,
  targeted smali) and stay production-unimported. The
  `presence_extras` boundary record now names them and the exact
  missing pieces: GATT caller/session/notification registration,
  reply parsers, value ranges/units, config-param meanings,
  firmware gates. Settling capture unchanged: app opening H5127
  settings over Bluetooth (UUIDs, writes, notifications, firmware).
- **H5901**: fail-safe checklist only — all 6 items still
  `unproven`, `refuse_h5901_valve_write()` always raises, gateway
  AA 04 reply stays uninterpreted (sno echo only), no valve wiring
  added or operated.

## Files changed vs base

- `custom_components/govee_connect/gateway_protocol.py` (type-echo
  + family-type dispatch, duplicate-sno refusal,
  `GATEWAY_LEAK_FAMILY_TYPES`)
- `custom_components/govee_connect/gateway_coordinator.py`
  (warning sno/kind validation, unsolicited-leak family check)
- `custom_components/govee_connect/gateway_blocked.py` (byte-3 /
  single-packet derivation, H5040-family/H5054 re-check notes)
- `custom_components/govee_connect/sensor_family_protocol.py`
  (H5127 boundary record)
- `custom_components/govee_connect/community_ports_protocol.py`
  (fan refusal capture spec)
- `tests/test_gateway_batch4_v068.py` (new, 9 tests)
- `docs/COVERAGE-MATRIX.md`, `docs/counts.json` (regenerated)
- `REPORT-BATCH4.md` (this file), `batch4.patch`

## Still needs user/uncle/hardware

Gateway BLE captures (framing incl. >=13-leaf byte-3 test,
advertised name, poll safety, H5040/H5041/R5044/H5151 entry
evidence); H5054 SDR design decision or H5040 capture; H7101/H7111
encrypted-session hardware test; H5127 settings BLE capture; H5901
fail-safe proof before any valve wiring; house-install decision —
still NOT cleared.
