# Batch A — H5901 fail-safe bug fix (b8061b6 review B1)

Local only. No push, no install, no live Home Assistant, no Drive.
No real valve operated; fake send/read callbacks only. The helper
stays unwired and default-refuse; gateway valve writes stay refused
(no sno-addressed gateway valve frame is traced, none invented).

## Bug (uncle review B1)

`GuardedH5901Valve._readback` caught only `TimeoutError`. After
`async_open` sent the open frame, a non-timeout read exception
(e.g. `OSError`) escaped before the fail-safe close branch, leaving
only the open frame sent (`3301013c00`). Cancellation and an
exception during the open send itself had no recovery either, and
`async_close` refused outright while an open was in flight.

## Fix — `custom_components/govee_connect/h5901_valve.py`

Once the open send begins, the open is treated as possibly-sent
(the pending-open deadline guard is now set *before* sending).
Every failure from that point attempts a bounded
(`SEND_TIMEOUT_SECONDS = 10.0`, new local guard), cancellation-
shielded fail-safe close before surfacing:

- readback non-timeout exception, timeout, invalid/malformed reply
  (including non-bytes replies, now rejected instead of raising);
- exception or timeout during the open send itself (uncertain send);
- caller cancellation during send, readback, or during the
  fail-safe close itself — the shielded close runs to completion,
  then `CancelledError` re-raises (with a note recording the close
  outcome); cancellation is never swallowed or converted.

Outcomes are honest about unknown state:

- Close frame sent: pending-open guard cleared, status contact
  invalidated (next open needs a fresh status reply), error chained
  from the original failure, message states valve state is unknown.
  A sent close is not proof of closure; an envelope-valid status
  reply is contact only, not proof of valve state (unchanged).
- Close attempt also fails: both failures surfaced in one
  `H5901ValveError` (chained from the original), pending-open guard
  retained until the bounded duration elapses, contact invalidated,
  state unknown — never assumed open or closed.

`async_close` (emergency-close concurrency, now defined): never
refused because a command is in flight; it waits a bounded time
(`3*SEND + READBACK + 1`s) for the in-flight command — whose own
fail-safe close runs first — then sends its own close frame; it
raises with state unknown if the lock cannot be obtained in that
bound rather than sending concurrently over an unknown transport.
A close send that raises/times out/is cancelled is uncertain, so
one shielded retry close is attempted before surfacing; a readback
exception after a confirmed-sent close is wrapped in
`H5901ValveError` (previously escaped raw), state unknown.

Preserved: explicit opt-in / default-refuse, 1..1800s duration
bound, fresh-status requirement, second-open refusal, exact traced
frames, gateway writes refused, no production caller added.

Note on "duration wait": there is no local duration-wait await in
this helper — the traced frame carries the duration to the device
and `async_open` returns after readback with the pending-open guard
held. All await points that exist (open send, readback, fail-safe
close, close send/readback, lock wait) are covered above; a caller
waiting out the duration and then closing goes through the fixed
`async_close` paths.

## Tests — `tests/test_h5901_failsafe_b8061b6.py` (13 new)

Uncle probe reproduction (read `OSError` → frames
`[open, read, close]`, chained cause, unknown state, contact
invalidated), readback timeout still fail-safe, malformed replies
(`None`/str/short/int), uncertain open send (exception and
timeout), cancellation during readback / during open send / during
the fail-safe close itself (close completes, then `CancelledError`),
close failure surfaced with guard retained until duration elapses
(fake clock), close-while-open not refused (frame sequence
`[open, read, fail-safe close, explicit close, read]`), close
read-exception wrapping, close-send retry, default-refuse sends
nothing.

## Results (this copy, Python 3.12.3)

- Targeted: `python3 -m unittest tests.test_h5901_failsafe_b8061b6
  tests.test_batchc_gateway_valve_v068` — **28 tests, OK**
  (13 new + 15 existing Batch C gateway/valve).
- Full suite: `python3 -m unittest discover -s tests` —
  **1128 tests, OK** (1115 baseline + 13 new, 0 failures/skips
  reported).

## Files changed vs base `b8061b6-fix/`

- Modified: `custom_components/govee_connect/h5901_valve.py`
- Added: `tests/test_h5901_failsafe_b8061b6.py`
- Added: `REPORT-BATCHA-B8061B6.md` (this file)

Patch: `~/workspace/govee-review/b8061b6-children/batchA.patch`
(base-relative, verified to apply to a fresh copy of the base
tree's affected paths).
