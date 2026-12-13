# Gateway N2+N3+N4 repair report (2026-12-13)

Worker 2, copy `fix-all-children/gateway/` from clean clone at
`5a72e186` (baseline 982 ran / 980 passed / 2 skipped). Build/fix
only: no push, no install, no live HA/devices, no Drive upload, no
version bump, no valve/heater operation, no factory/reset writes.
`test_omitted_triage` untouched (the 2 pre-existing skips remain for
the hermetic worker).

## Probe verification (before -> after)

The uncle probe script was adapted only for paths plus bleak/HA
stubs (absent in this sandbox) and to print state instead of
asserting the bugs. Before: `complete=False expected_bytes=41`,
type-12 value `False`, stale leak published after failed read and
after removal. After:

```text
APK_SHAPED_PAIR_INFO complete= True expected_bytes= 21 correct_reassembled_size= 21
RECORDS [(3, 13, 'H5058')]
TYPE12_LEAK_VALUE None
TYPE12_DESCRIPTORS ['leak_3_battery', 'leak_3_signal', 'leak_3_online',
                    'leak_3_leak_status', 'leak_3_mute_level',
                    'leak_3_leak_time_seconds']
FAILED_READ sno3_unreadable= True stale_leak_still_published= False
REMOVED_LEAF_STILL_PUBLISHED False
```

## N2 — Pair-info framing: DONE (conservative where untraced)

`GatewayPairInfoCollector` (`gateway_protocol.py`) is now an actual
assembler for the APK-evidenced multi-reply framing, replacing the
`frame[2:19]` concatenation that read packet metadata as the record
count:

- Start frame: `AC,00,packet_count,00,final_length,01,00` + 12 data
  bytes at `[7:19]` (pro/index/command-byte-5/subtype-byte-6 per
  `Controller4SubDevicePairInfo4Bind.isSameController`; metadata
  bytes 2-6, initial data offset 7, continuations offset 2,
  terminal `FF`, final-length field per the corroborating
  `SingleReadMultiReplyComm` family shape).
- Continuations: `AC,index` counting from 1, 17 data bytes at
  `[2:19]`; terminal: `AC,FF` with `final_length` data bytes and
  zero padding, as the `packet_count`-th frame.
- XOR checksum validated on every frame; header-derived total
  (`12 + 17*(packet_count-2) + final_length`) must equal
  `1 + 20*count` exactly; only then are reassembled bytes fed to
  `parse_gateway_pair_info_records`.
- Rejected (enumeration failure, never partial): bad
  command/subtype, unknown nonzero byte-3 metadata, packet count
  < 2, out-of-range final length, count/length mismatch, bad
  checksum, out-of-order/duplicate/early-terminal frames, nonzero
  terminal padding, frames after completion, count above the local
  safety bound.
- The circular AC/01 sliced-chunk test fixture was replaced with
  APK-shaped fixtures derived from the documented header, plus a
  literal two-frame fixture (the review probe bytes) and negative
  tests: bad subtype, bad command, unknown byte 3, packet-count /
  final-length mismatch, bad checksum (start + continuation),
  out-of-order, duplicate continuation, duplicate start,
  early terminal, truncated terminal (missing `FF`), nonzero
  terminal padding.

Missing evidence recorded, not invented: no hardware capture has
confirmed this framing on a real gateway; the byte-3 metadata
field's meaning and any single-packet transfer form are untraced
and are refused as unknown (a real enumeration has >= 1 record =
21 body bytes, so >= 2 packets; the coordinator never requests
pair info for count 0). `gateway_blocked.py`
(`ac_continuation_framing`), `GATEWAY_REMAINING_GAPS`, and
`docs/PARITY-LEDGER-v0.6.8.md` now say exactly this. Live
acquisition is still **not hardware-validated**.

## N3 — Stale leaf state: DONE

`gateway_coordinator.py`, `sensor_family_protocol.py` (tracker
`remove_sno`/`remove_warning`/`snos`), `sensor.py`,
`binary_sensor.py`:

- Failed info read invalidates that sno's prior leak/tracker/
  uninterpreted state and marks it unreadable: published state,
  `leak_reading`/`family_state` accessors, and entity
  value/availability all report unknown/unavailable, never stale
  dry. Unrelated successful leaves keep publishing; no leaf
  timestamp is refreshed by a gateway-only success (the failed
  leaf's freshness entry is removed).
- Enumeration now runs on **every** poll (count alone cannot detect
  a same-count replacement) and retained state is reconciled
  against it before reads: removed leaves are pruned from
  `_leaks`/trackers/`_unreadable`/`_uninterpreted`/identities;
  an sno whose identity (device type + identifier) changed is a
  replacement leaf and its old reading is invalidated before
  re-reading, so SNO reuse cannot expose the old identity/value.
- Gateway-level failure (connect/count/enumeration/disconnect)
  invalidates all leaf state. Failed warning reads drop that
  warning range instead of going stale. Unsolicited EE leak
  reports publish only for a currently enumerated sno of the same
  device type (a removed sno cannot be resurrected). `_snapshot`
  and the accessors additionally filter to current, readable snos
  as defence in depth.
- Gateway family/leak entities override `available` and return
  `None` values for unreadable/pruned leaves.
- Tests: timeout-after-success (+ recovery), failed family leaf +
  failed warnings, removed leaf (+ unsolicited resurrection
  attempt), same-count replacement with failing first read, SNO
  reuse across models (pool -> leak), and the actual entity
  surface (leak binary + battery sensor unavailable/None after a
  failed read while an unrelated H5107 entity stays fresh).

## N4 — H5058 type 12 moisture: DONE (unknown, not traced)

No traced evidence in the available code/docs/inputs maps type-12
raw `leak_status` to wet/dry (`ParseUtils4H5058` applies contact
bits only to type 13), so it is not invented:

- `apk_trace_protocol.LeakSubReading.up/mid/down_leak` and
  `is_low_battery` are `bool | None`; both H5058 parsers (short/
  common and report-add) yield `None` for type 12 (and any
  non-13 type) instead of `False`.
- `gateway_leak_value(("leak_detected",))` returns `True` if any
  contact is wet, `None` if any contact is unknown, else `False`.
- `gateway_leak_descriptors` omits the moisture descriptor (and
  the low-battery descriptor) when the value is unknown; the raw
  `leak_status` diagnostic sensor is still exposed.
- Tests: type 12 with raw status 0/1/2/7/0xFF (value `None`, no
  moisture/low-battery descriptor, raw status retained), report-add
  type 12, and type 13 wet/dry unchanged.

## Verification

- Full suite in this copy: **990 ran, 988 passed, 2 skipped**
  (982 baseline + 8 new gateway tests; the 2 skips are the
  pre-existing hermetic-worker skips). `compileall` clean.
- `docs/COVERAGE-MATRIX.md` offline-test count updated 982 -> 990
  (this copy only; merge may recount). Gateway status wording
  still says hardware-unproven / capture-unproven everywhere; no
  live-acquisition claim added.

## Files changed

- `custom_components/govee_connect/gateway_protocol.py` (N2, N4)
- `custom_components/govee_connect/apk_trace_protocol.py` (N4)
- `custom_components/govee_connect/gateway_coordinator.py` (N3)
- `custom_components/govee_connect/sensor_family_protocol.py` (N3 tracker removal)
- `custom_components/govee_connect/sensor.py`, `binary_sensor.py` (N3 entity availability/value)
- `custom_components/govee_connect/gateway_blocked.py` (honest framing status)
- `tests/test_gateway_acquisition_v068.py` (APK-shaped fixtures + 8 new tests)
- `tests/test_gateway_blocked_v068.py` (updated framing-record expectations)
- `docs/COVERAGE-MATRIX.md` (test count), `docs/PARITY-LEDGER-v0.6.8.md` (gateway status)
- `REPORT-GATEWAY.md` (this file)
