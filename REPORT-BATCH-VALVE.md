# Batch Valve — F1 + F2 H5901 valve safety (0c7d74a review)

Copy: `~/workspace/govee-review/0c7d74a-children/batch-valve`
(baseline snapshot of `0c7d74a-fix`, 1250 tests; baseline committed
locally in the copy only so the patch diffs against the base tree).
Patch: `~/workspace/govee-review/0c7d74a-fix/patches/batch-valve.patch`.
No push, no install, no live HA, no real valve operation — fake
callbacks only. No public valve controls exposed; default-refuse /
explicit opt-in preserved everywhere.

## F1 — wire duration is device minutes, not seconds

- `apk_trace_protocol.build_h5901_valve_frame(on, duration_minutes=0)`:
  explicit device-minute semantics (APK hours*60+minutes total,
  LE16); the old `minutes=/seconds=` parameters are gone. Validates
  int 0..65535 (bool refused); close frame requires duration 0.
- `gateway_protocol.build_h5901_gateway_valve_frame(sno, on,
  duration_minutes=0)`: same semantics through the SNO wrapper.
- `h5901_valve`: limits in both units — `MIN/MAX_OPEN_MINUTES`
  1..30, `MIN/MAX_OPEN_SECONDS` 60..1800. New
  `h5901_duration_minutes(duration_seconds)` converts the
  seconds-facing API deliberately and refuses non-integers,
  out-of-bound, and any non-multiple of 60 (30/59/90/1799 s …)
  before any frame — sub-minute behaviour is never guessed/rounded.
  `async_open` uses it; pending-open deadline is `now +
  duration_seconds`, i.e. the same converted duration the device
  was told. `H5901ValveResult` now carries `duration_minutes`
  (exact wire value) and `reported_remaining_minutes` from the
  gateway readback.
- Readback units: `H5901GatewayStatus.remaining_minutes` /
  `remaining_seconds` (raw is already minutes); the Remaining
  sensor descriptor is now `remaining_minutes`, unit `min`,
  device_class `duration` (was unitless "Remaining (raw)").
  `sensor.py` maps `duration` when the HA enum provides it.
- Golden tests: 60 s -> raw 1 (`3370070101010000` via gateway),
  1800 s -> raw 30, deadline/readback consistency, limits both units.

## F2 — persistent guard, real freshness, bounded queue, offline close

`gateway_coordinator.async_h5901_valve` rewritten:

- Persistent `GuardedH5901Valve` per exact identity
  (gateway address, model, sno, device type, leaf identifier);
  never recreated per call, so pending-open deadline/lock/contact
  survive across commands. Replacement leaf at same sno = new
  guard; old guard/deadline retained.
- Freshness: `_h5901_status_at[sno]` monotonic timestamp stamped
  only on real successful acquisition (poll merge, unsolicited
  EE32/EE34, post-command refresh). Cached status is never
  re-stamped; diagnostic/uninterpreted status gets no stamp.
  Open requires online status aged 0..120 s, revalidated under
  the gateway lock after queueing (identity + age), and the guard
  receives the real acquisition time via
  `record_status_contact(at=...)` and re-checks age at send time.
- Bounded queue: lock acquisition via `asyncio.wait_for`
  (`H5901_VALVE_QUEUE_TIMEOUT_SECONDS = 30`); timeout or
  cancellation while queued sends no frame.
- Safe close: opted-in close for an enumerated type-5 leaf, or a
  known previously-opted-in guard identity even if now
  unenumerated, is attempted despite offline/missing/aged
  telemetry. Unknown identity and missing opt-in still refuse
  (and create no guard).
- Invalidation: uncertain command, read failure, cancellation,
  connect failure, or failed/uninterpreted refresh invalidates
  cached status + freshness + guard contact and marks the sno
  unreadable, publishing a snapshot instead of stale state; the
  pending-open deadline inside the guard is retained.
  `_invalidate_sno` (read failure, prune, identity change,
  disconnect via `_invalidate_all`) likewise drops freshness and
  guard contact, never the deadline.

## Tests

- New `tests/test_h5901_valve_f1_f2.py` (21 tests): minute goldens
  (60->1, 1800->30), both-unit limits, non-whole-minute refusal,
  deadline consistency, remaining-minutes descriptor; coordinator
  repeated-open refused, aged (100000 s) and missing-timestamp
  status refused, offline close, missing-telemetry known-identity
  close, unknown/default refuse, read-failure invalidation,
  cancellation during open (fail-safe close + invalidation),
  cancellation while queued, bounded-queue timeout, concurrent
  opens (exactly one frame), identity-change guard separation,
  connect-failure invalidation, coordinator non-whole duration.
- Updated old-unit tests: `test_apk_trace_protocol`,
  `test_batchc_gateway_valve_v068` (125 s -> 120 s/raw 2; bad
  durations incl. 30/59/90), `test_h5901_failsafe_b8061b6`
  (OPEN_60 = raw 1), `test_investigation_batch4_h5151_h5901`
  (gateway golden `3370070101010000`), `test_gateway_acquisition_v068`.

Results: targeted valve set 67 OK; gateway/sensor set 113 OK;
full suite **1271 tests OK** (1250 baseline + 21 new), 15.6 s.

## Files changed

Production: `apk_trace_protocol.py`, `gateway_protocol.py`,
`h5901_valve.py`, `gateway_coordinator.py`, `sensor.py`
(all under `custom_components/govee_connect/`).
Tests: 5 updated (above) + 1 new. Plus this report.
