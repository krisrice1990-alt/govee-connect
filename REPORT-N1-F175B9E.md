# N1 fix — H5901 queued-close identity hole (f175b9e review)

Local only. No push, install, live HA, or real valve operation.
No public valve entity/service exposed (unchanged). Fake
callbacks only in tests.

## Finding (uncle AI f175b9e review, evidence ZIP SHA256
440be2fb8b92da705eb61c2db65c525c71babb554278d2a1ab088bbc7e7fb91d,
verified; probe in review-output/review_independent.py)

`GoveeGatewayCoordinator.async_h5901_valve` selected the guard
and identity before acquiring the gateway `_lock`, and
revalidated exact enumeration/identity under the lock only
inside `if on:`. A queued opted-in close therefore retargeted
whatever leaf occupied the SNO at execution: leaf-A (type 5,
SNO 7) queued behind the lock, leaf-B substituted at SNO 7,
lock released → returned `close`, one close frame emitted to
leaf-B. `_h5901_known_guard` also looked up by SNO only, so an
offline close carried no expected leaf identity at all.

## Fix (`custom_components/govee_connect/gateway_coordinator.py` only)

- Expected identity is always carried: `_h5901_known_guard`
  now returns `(exact_identity, guard)` where identity is
  (gateway address, gateway model, sno, device type, leaf
  identifier). The offline-close branch requires the slot to
  be positively empty at issue (a slot occupied by a different
  leaf already refuses instead of closing it).
- `enumerated_at_issue` distinguishes the two close cases:
  issued against an enumerated leaf vs issued while the known
  leaf was already unenumerated (offline close).
- Under-lock revalidation now runs for BOTH open and close at
  execution time, against the slot occupant of any type
  (`_h5901_slot_record`):
  - slot holds a different identity (same-type replacement,
    different-type replacement, or changed gateway
    address/model) → refuse, no frame, cached status/freshness
    invalidated + sno unreadable + snapshot published (state
    unknown), guard/pending-open deadline retained;
  - leaf enumerated at issue but removed while queued →
    refuse, no frame, state unknown as above;
  - slot empty and close issued unenumerated → same-identity
    offline close proceeds (telemetry missing/offline/aged
    still exempt, as before);
  - slot holds the exact identity → proceed (open still
    requires fresh online status; close still exempt).
- Write-time backstop: after revalidation the command records
  `_h5901_authorized = (identity, absent_slot_allowed)`,
  cleared in the `finally` with the lock release. The guard
  send callback (`_h5901_check_write_identity`) checks it
  immediately before the frame reaches the transport, so a
  replacement/removal during connect/readback — including the
  guard's fail-safe/retry close — is never written to. (In
  production enumeration changes only under the same lock;
  this is defence in depth.)
- Preserved: default-refuse/opt-in, bounded queue timeout
  (30 s, expiry/cancellation while queued sends nothing),
  persistent per-identity guard and deadline, freshness from
  real acquisition time, fail-safe close, and F1 minutes wire
  semantics (60 s → raw 1, 1800 s → raw 30; non-whole minutes
  refused). No entity/service calls this path.

Residual: identity is only as exact as enumeration; the traced
pair-info parser always yields a 16-byte identifier, so an
empty-identifier record (not producible by that parser) would
be indistinguishable from another empty-identifier leaf at the
same slot. Physical fail-safe/duration behaviour remains
unverified, as before.

## Tests

New `tests/test_h5901_n1_queued_close_identity.py` (13 tests,
fake callbacks, production `async_h5901_valve`):

- queued close, same-type replacement (exact N1 probe) refuses,
  no frame, state unknown, no replacement guard created;
- queued close, different-type replacement refuses;
- queued close, removed leaf refuses, state unknown;
- queued open, replacement refuses, state unknown;
- queued offline close, replacement appears while queued refuses;
- offline close with slot already occupied by other type refuses;
- aged queue: telemetry ages offline past freshness while queued,
  same identity close still closes;
- aged queue: bounded-wait timeout with replacement refuses,
  no frame;
- cancellation while queued close: nothing sent, lock/guard
  reusable, subsequent same-identity close works;
- same-identity offline close preserved (enumerated offline/aged,
  and unenumerated known identity; open wire raw minutes = 30);
- replacement during connect never written (write-time backstop);
- removal during connect never written;
- default-refuse unchanged.

## Suite counts (this copy)

- Baseline before editing: 1307 tests, OK.
- After fix: 1320 tests (1307 + 13 new), OK, 0 skipped.
  `python3 -m unittest discover -s tests`

## Changed files vs `~/workspace/govee-review/f175b9e-fix`

- `custom_components/govee_connect/gateway_coordinator.py` (modified)
- `tests/test_h5901_n1_queued_close_identity.py` (new)
- `REPORT-N1-F175B9E.md` (this file, new)

Patch: `~/workspace/govee-review/f175b9e-children/n1.patch`
(`diff -ruN -x __pycache__ -x .git` vs base; coordinator to merge).
