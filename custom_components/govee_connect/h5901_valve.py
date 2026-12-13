"""Guarded, experimental H5901 valve controller (direct-BLE frame only).

Batch C (2026-12-13).  User direction: hardware proof is not the
gate ("other people will tell us"); ship evidenced code labelled
honestly.  What the evidence does and does not support:

* SUPPORTED: the direct-BLE valve frame itself is traced
  (``Controller4ToggleValve``, write command 1, on payload
  ``[1] + duration_seconds`` little-endian, off payload
  ``[0, 0, 0]`` -- ``apk_trace_protocol.build_h5901_valve_frame``),
  as are the direct-BLE read builders (water status cmd 1, amount
  cmd 2, flow cmd 3, battery cmd 8) and the gateway AA 04 [sno]
  status read.
* NOT SUPPORTED: routing a valve write *through a gateway*.  No
  sno-addressed gateway valve-write controller is traced anywhere
  in the supplied evidence, and the direct frame carries no sno,
  so sending it to an H5042/H5043/H5044 gateway would be invented
  routing.  The gateway coordinator therefore still refuses every
  0x33 frame, and this controller is never given a gateway
  transport.  Also untraced: the H5901's advertised BLE identity,
  a direct-BLE session/GATT proof, and the reply layouts of the
  direct reads -- so readback here verifies only that an
  envelope-valid reply to the status read arrived, never that the
  valve is open or closed.  Valve state is unknown at all times
  in this code and is reported as unknown.

Defensive design (all local guards, none claimed as device
behaviour):

* Explicit opt-in: construction requires ``opted_in=True``; the
  default refuses every operation.  Nothing here defaults on, and
  no state is restored across restarts (a fresh controller knows
  no prior command and refuses to open until fresh status contact
  is recorded).
* Refusals on unknown state: opening requires fresh status
  contact (a status reply recorded within
  ``STATUS_FRESHNESS_SECONDS``) and no earlier open command whose
  close has not been confirmed-sent or whose bounded duration has
  not elapsed.  Closing is always attempted when opted in --
  closing is the safe direction and must not be blocked by
  unknown state.
* Duration bound: open duration must be 1..``MAX_OPEN_SECONDS``
  (a local guard, not a traced device limit; the traced frame
  carries the duration to the device, which is the only
  enforcement evidenced).
* Timeout + fail-safe close: after an open frame, a status-read
  readback must arrive within ``READBACK_TIMEOUT_SECONDS``.  ANY
  failure once an open may have been sent -- readback timeout,
  invalid/malformed reply, a non-timeout transport/read
  exception, an exception or timeout during the open send itself
  (the frame may already have reached the transport, so the
  open is uncertain), or cancellation of the caller -- triggers
  a bounded, cancellation-shielded attempt to send the close
  frame before the failure surfaces.  Cancellation is re-raised
  only after that close attempt finishes.  If the close attempt
  itself fails, both failures are surfaced, the pending-open
  guard is retained until the bounded duration elapses, and
  valve state is reported unknown: sending a close frame is
  never proof the valve closed, just as an envelope-valid status
  reply is contact only, never proof of valve state.
* One command in flight, with defined emergency-close
  concurrency: a second open is refused while a command runs.
  ``async_close`` is never refused for that reason -- closing is
  the safe direction -- it waits a bounded time for the
  in-flight command (whose own fail-safe close runs first) and
  then sends its own close frame; it raises, state unknown, if
  the lock cannot be obtained within that bound.

This module opens no session itself: the caller injects async
``send``/``read_status`` callables for a direct-BLE transport.
No production caller supplies one yet, because no direct-BLE
entry/session for H5901 exists in this tree (identity/GATT
untraced) -- wiring one is the exact remaining step, recorded in
``gateway_blocked.H5901_FAIL_SAFE_PROOF`` and
``blocked_routes.BLOCKED_ROUTE_RECORDS["H5901"]``.  The six
fail-safe proof items remain unproven and are not claimed here.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from .apk_trace_protocol import build_h5901_read_frame, build_h5901_valve_frame

__all__ = [
    "MAX_OPEN_SECONDS",
    "READBACK_TIMEOUT_SECONDS",
    "SEND_TIMEOUT_SECONDS",
    "STATUS_FRESHNESS_SECONDS",
    "H5901ValveError",
    "H5901ValveRefusedError",
    "H5901ValveResult",
    "GuardedH5901Valve",
]

# Local guards (not traced device limits).
MAX_OPEN_SECONDS = 1800  # 30 minutes
READBACK_TIMEOUT_SECONDS = 10.0
# Bound on every single frame send, including the fail-safe
# close, so a hung transport cannot block recovery (or a
# cancellation) forever.  A send that times out is uncertain:
# the frame may already have reached the transport.
SEND_TIMEOUT_SECONDS = 10.0
STATUS_FRESHNESS_SECONDS = 120.0


class H5901ValveError(RuntimeError):
    """A valve command was sent but could not be verified."""


class H5901ValveRefusedError(H5901ValveError):
    """A valve command was refused before any frame was sent."""


@dataclass(frozen=True, slots=True)
class H5901ValveResult:
    """Outcome of one guarded valve command (state stays unknown)."""

    action: str  # "open" | "close"
    duration_seconds: int | None
    frame_hex: str
    readback_received: bool
    # Always None: no traced layout reads valve state back, so the
    # state after any command is unknown, never assumed.
    valve_state: None = None
    experimental: bool = True


def _envelope_valid(frame: bytes, *, pro: int, command: int) -> bool:
    if len(frame) != 20 or frame[0] != pro or frame[1] != command:
        return False
    checksum = 0
    for byte in frame[:19]:
        checksum ^= byte
    return checksum == frame[19]


class GuardedH5901Valve:
    """Experimental guarded valve control over an injected transport.

    ``send`` transmits one 20-byte frame; ``read_status`` transmits
    the traced water-status read frame it is given and returns the
    reply frame.  Both are direct-BLE only -- never a gateway.
    """

    def __init__(
        self,
        send: Callable[[bytes], Awaitable[None]],
        read_status: Callable[[bytes], Awaitable[bytes]],
        *,
        opted_in: bool = False,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._send = send
        self._read_status = read_status
        self._opted_in = opted_in
        self._clock = clock
        self._lock = asyncio.Lock()
        self._last_status_at: float | None = None
        # Deadline (clock time) of the last open command whose close
        # has not been confirmed-sent; None when no open is pending.
        self._open_deadline: float | None = None

    @property
    def opted_in(self) -> bool:
        return self._opted_in

    def record_status_contact(self) -> None:
        """Record a fresh status reply (presence/contact evidence).

        This proves only that the device answered a status read;
        it does not prove valve state, which no traced layout
        exposes.
        """
        self._last_status_at = self._clock()

    def _require_opt_in(self) -> None:
        if not self._opted_in:
            raise H5901ValveRefusedError(
                "H5901 valve control is experimental and requires "
                "explicit opt-in; it is off by default and never "
                "defaults on"
            )

    async def _readback(self) -> bool:
        """Status-read readback: envelope-valid reply or False.

        The water-status reply layout is untraced, so only the
        envelope (20 bytes, pro 0xAA, command 1, XOR) is verified;
        no field is interpreted as valve state.  A valid envelope
        proves contact only, never that the valve is open or
        closed.  Timeout and malformed replies return False;
        other transport/read exceptions and cancellation
        propagate to the caller, whose fail-safe handling owns
        them (they must never escape past an open unhandled).
        """
        try:
            reply = await asyncio.wait_for(
                self._read_status(build_h5901_read_frame("water_status")),
                READBACK_TIMEOUT_SECONDS,
            )
        except (TimeoutError, asyncio.TimeoutError):
            return False
        if isinstance(reply, (bytes, bytearray)) and _envelope_valid(
            bytes(reply), pro=0xAA, command=1
        ):
            self.record_status_contact()
            return True
        return False

    async def _attempt_close_frame(
        self,
    ) -> tuple[BaseException | None, bool]:
        """Best-effort bounded close-frame send, cancellation-shielded.

        Returns ``(error, caller_cancelled)``: ``error`` is None
        only when the close frame send completed -- which proves
        the frame was handed to the transport, never that the
        valve physically closed.  Cancellation of the caller
        while the close is in flight does not abandon the close;
        it is reported via ``caller_cancelled`` so the caller can
        re-raise ``CancelledError`` after bookkeeping.
        """
        task = asyncio.ensure_future(
            asyncio.wait_for(
                self._send(build_h5901_valve_frame(False)),
                SEND_TIMEOUT_SECONDS,
            )
        )
        caller_cancelled = False
        while True:
            try:
                await asyncio.shield(task)
                return None, caller_cancelled
            except asyncio.CancelledError:
                if task.done() and not task.cancelled():
                    # The close task itself finished (with an
                    # error) at the same moment the caller was
                    # cancelled; surface both facts.
                    return task.exception(), True
                caller_cancelled = True
                if task.done():
                    return (
                        asyncio.CancelledError(
                            "fail-safe close send was cancelled"
                        ),
                        True,
                    )
                # Shielded close still running: keep waiting for
                # it (bounded by SEND_TIMEOUT_SECONDS) instead of
                # abandoning a possibly-open valve.
                continue
            except BaseException as exc:  # close send failed/timed out
                return exc, caller_cancelled

    def _note_close_outcome(
        self, exc: BaseException, close_error: BaseException | None
    ) -> None:
        """Attach the fail-safe close outcome to a propagating error."""
        if close_error is None:
            exc.add_note(
                "H5901 fail-safe close frame was sent; valve state "
                "is unknown (a sent close is not proof of closure)"
            )
        else:
            exc.add_note(
                "H5901 fail-safe close attempt FAILED "
                f"({close_error!r}); valve state is unknown and "
                "the pending-open guard is retained until the "
                "bounded duration elapses"
            )

    async def async_open(self, duration_seconds: int) -> H5901ValveResult:
        """Open for a bounded duration, or refuse before sending.

        Once the open send begins the open is treated as
        possibly-sent: any exception, timeout, malformed or
        missing readback, or cancellation attempts a shielded
        fail-safe close before surfacing, and the state is
        reported unknown -- never assumed open or closed.  There
        is no local duration wait to interrupt: the traced frame
        carries the duration to the device, and this method
        returns after readback with the pending-open guard held
        until a close is confirmed-sent or the duration elapses.
        """
        self._require_opt_in()
        if (
            not isinstance(duration_seconds, int)
            or isinstance(duration_seconds, bool)
            or not 1 <= duration_seconds <= MAX_OPEN_SECONDS
        ):
            raise H5901ValveRefusedError(
                f"H5901 open duration must be 1..{MAX_OPEN_SECONDS} "
                f"seconds (local guard), got {duration_seconds!r}"
            )
        if self._lock.locked():
            raise H5901ValveRefusedError(
                "an H5901 valve command is already in flight"
            )
        async with self._lock:
            now = self._clock()
            if (
                self._last_status_at is None
                or now - self._last_status_at > STATUS_FRESHNESS_SECONDS
            ):
                raise H5901ValveRefusedError(
                    "H5901 valve state/contact is unknown: no fresh "
                    "status reply recorded; refusing to open"
                )
            if self._open_deadline is not None and now < self._open_deadline:
                raise H5901ValveRefusedError(
                    "a previous H5901 open command has not been "
                    "closed and its bounded duration has not "
                    "elapsed; refusing to open again"
                )
            frame = build_h5901_valve_frame(
                True, minutes=duration_seconds // 60,
                seconds=duration_seconds % 60,
            )
            # Guard BEFORE sending: if the send raises, times out
            # or is cancelled, the frame may already have reached
            # the transport, so the open is uncertain and the
            # pending-open guard must already be in place.
            self._open_deadline = now + duration_seconds
            try:
                await asyncio.wait_for(
                    self._send(frame), SEND_TIMEOUT_SECONDS
                )
                readback = await self._readback()
            except BaseException as exc:
                close_error, caller_cancelled = (
                    await self._attempt_close_frame()
                )
                # Contact is no longer trustworthy; the next open
                # needs a fresh status reply either way.
                self._last_status_at = None
                if close_error is None:
                    self._open_deadline = None
                if caller_cancelled or not isinstance(exc, Exception):
                    # Cancellation (and KeyboardInterrupt etc.)
                    # re-raises after the close attempt, never
                    # swallowed or converted.
                    if caller_cancelled and isinstance(exc, Exception):
                        cancelled = asyncio.CancelledError(
                            "H5901 open cancelled during fail-safe "
                            "close; valve state is unknown"
                        )
                        cancelled.add_note(
                            f"original open failure: {exc!r}"
                        )
                        self._note_close_outcome(cancelled, close_error)
                        raise cancelled from exc
                    self._note_close_outcome(exc, close_error)
                    raise
                if close_error is None:
                    raise H5901ValveError(
                        "H5901 open may have been sent but failed "
                        f"({exc!r}); a fail-safe close frame was "
                        "sent; valve state is unknown"
                    ) from exc
                raise H5901ValveError(
                    "H5901 open may have been sent but failed "
                    f"({exc!r}) and the fail-safe close attempt "
                    f"also failed ({close_error!r}); valve state "
                    "is unknown and the pending-open guard is "
                    "retained until the bounded duration elapses"
                ) from exc
            if not readback:
                # Fail safe: unverified open -> attempt close now.
                close_error, caller_cancelled = (
                    await self._attempt_close_frame()
                )
                self._last_status_at = None
                if close_error is None:
                    self._open_deadline = None
                if caller_cancelled:
                    cancelled = asyncio.CancelledError(
                        "H5901 open cancelled during fail-safe "
                        "close; valve state is unknown"
                    )
                    self._note_close_outcome(cancelled, close_error)
                    raise cancelled
                if close_error is None:
                    raise H5901ValveError(
                        "H5901 open command sent but no "
                        "envelope-valid status readback arrived "
                        f"within {READBACK_TIMEOUT_SECONDS:.0f}s; "
                        "a close frame was sent fail-safe; valve "
                        "state is unknown"
                    )
                raise H5901ValveError(
                    "H5901 open command sent but no envelope-valid "
                    "status readback arrived within "
                    f"{READBACK_TIMEOUT_SECONDS:.0f}s and the "
                    "fail-safe close attempt also failed "
                    f"({close_error!r}); valve state is unknown "
                    "and the pending-open guard is retained until "
                    "the bounded duration elapses"
                ) from close_error
            return H5901ValveResult(
                action="open",
                duration_seconds=duration_seconds,
                frame_hex=frame.hex(),
                readback_received=True,
            )

    async def async_close(self) -> H5901ValveResult:
        """Close the valve; always attempted when opted in.

        Emergency-close concurrency: unlike a second open, a
        close is never refused because a command is in flight.
        It waits a bounded time for the in-flight command --
        whose own fail-safe close runs first -- then sends its
        own close frame.  If the in-flight command cannot finish
        within that bound, this raises with state unknown rather
        than sending concurrently over an unknown transport.  A
        close send that raises/times out/is cancelled is
        uncertain, so one shielded retry is attempted before the
        failure surfaces.
        """
        self._require_opt_in()
        lock_wait = (
            3 * SEND_TIMEOUT_SECONDS + READBACK_TIMEOUT_SECONDS + 1.0
        )
        try:
            await asyncio.wait_for(self._lock.acquire(), lock_wait)
        except (TimeoutError, asyncio.TimeoutError) as exc:
            raise H5901ValveError(
                "H5901 close could not preempt the in-flight valve "
                f"command within {lock_wait:.0f}s; no close frame "
                "was sent by this call; valve state is unknown"
            ) from exc
        try:
            frame = build_h5901_valve_frame(False)
            try:
                await asyncio.wait_for(
                    self._send(frame), SEND_TIMEOUT_SECONDS
                )
            except BaseException as exc:
                # Uncertain whether the close reached the
                # transport: retry once, shielded (safe
                # direction), before surfacing anything.
                close_error, caller_cancelled = (
                    await self._attempt_close_frame()
                )
                self._last_status_at = None
                if close_error is None:
                    self._open_deadline = None
                if caller_cancelled or not isinstance(exc, Exception):
                    if caller_cancelled and isinstance(exc, Exception):
                        cancelled = asyncio.CancelledError(
                            "H5901 close cancelled during retry; "
                            "valve state is unknown"
                        )
                        cancelled.add_note(
                            f"original close failure: {exc!r}"
                        )
                        self._note_close_outcome(cancelled, close_error)
                        raise cancelled from exc
                    self._note_close_outcome(exc, close_error)
                    raise
                if close_error is None:
                    raise H5901ValveError(
                        "H5901 close send failed "
                        f"({exc!r}) but a retry close frame was "
                        "sent; valve state is unknown"
                    ) from exc
                raise H5901ValveError(
                    "H5901 close send failed "
                    f"({exc!r}) and the retry close attempt also "
                    f"failed ({close_error!r}); valve state is "
                    "unknown"
                ) from exc
            try:
                readback = await self._readback()
            except BaseException as exc:
                # The close frame was confirmed-sent (not proof
                # of closure); contact is untrustworthy now.
                self._open_deadline = None
                self._last_status_at = None
                if not isinstance(exc, Exception):
                    exc.add_note(
                        "H5901 close frame was sent before this "
                        "interruption; valve state is unknown"
                    )
                    raise
                raise H5901ValveError(
                    "H5901 close frame sent but the status "
                    f"readback raised ({exc!r}); valve state is "
                    "unknown"
                ) from exc
            # The close frame was sent; a missing readback does not
            # unsend it, but it is reported honestly and the next
            # open still needs fresh status contact.
            self._open_deadline = None
            if not readback:
                self._last_status_at = None
                raise H5901ValveError(
                    "H5901 close frame sent but no envelope-valid "
                    "status readback arrived; valve state is unknown"
                )
            return H5901ValveResult(
                action="close",
                duration_seconds=None,
                frame_hex=frame.hex(),
                readback_received=True,
            )
        finally:
            self._lock.release()
