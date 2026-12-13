"""Guarded, experimental H5901 valve controller (direct + gateway).

Batch C (2026-12-13).  User direction: hardware proof is not the
gate ("other people will tell us"); ship evidenced code labelled
honestly.  What the evidence does and does not support:

* SUPPORTED: the direct-BLE valve frame itself is traced
  (``Controller4ToggleValve``, write command 1, on payload
  ``[1] + duration_minutes`` little-endian, off payload
  ``[0, 0, 0]`` -- ``apk_trace_protocol.build_h5901_valve_frame``).
  The wire duration is **device minutes** (the APK combines its
  hours/minutes fields as total minutes), never seconds: raw 1
  is one minute.  This module's seconds-facing API converts
  deliberately and refuses anything that is not a whole number
  of minutes -- sub-minute behaviour is not evidenced and is
  never guessed.
  as are the direct-BLE read builders (water status cmd 1, amount
  cmd 2, flow cmd 3, battery cmd 8) and the gateway AA 04 [sno]
  status read.
* GATEWAY ROUTE (investigation packet 2026-12-13): the
  SNO-addressed gateway wrapper is now traced --
  ``Convert2GWController`` wraps ``Controller4ToggleValve`` as
  33 70 [sno] + origin bytes 1..16, ``H5901Model`` /
  ``H5901DetailActivity`` / ``H5901DataManager`` actually call it,
  and ``H5901GWBleManager.k`` sends it over the H5044 GATT
  session with a 15 s response timeout.  With ``gateway_sno``
  set, this controller sends that exact wrapped frame and its
  readback is a fresh AA 04 [sno] status parsed by
  ``H5901Utils.D``: the reply must be for this sno, online, and
  report the commanded valve bit -- anything else (offline,
  wrong sno, opposite bit, malformed) is a failure and, after an
  open, triggers the fail-safe close.  The EE 71 acknowledgement
  is never used as state proof (the app callback synthesises a
  zero reply).  Still untraced: the H5901's advertised BLE
  identity / direct-BLE session proof and the direct-read reply
  layouts, so direct readback verifies contact only.  A reported
  valve bit is still not proof of physical position.
* DEFAULT REFUSE: gateway mode changes none of the guards below.
  Construction still requires ``opted_in=True``; the coordinator
  additionally requires an enumerated type-5 leaf on an H5044
  gateway with fresh online status, and no HA entity/service
  exposes valve operation.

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
* Duration bound: open duration must be
  ``MIN_OPEN_SECONDS``..``MAX_OPEN_SECONDS`` seconds
  (``MIN_OPEN_MINUTES``..``MAX_OPEN_MINUTES`` device minutes,
  whole minutes only; a local guard, not a traced device
  limit).  The traced frame carries the duration in minutes
  to the device, which is the only enforcement evidenced; the
  local pending-open deadline uses the same converted
  duration, so guard and device agree.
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
``send``/``read_status`` callables.  The gateway coordinator
supplies them for the traced H5044 route (opt-in only, see
``async_h5901_valve``); no direct-BLE session supplies the direct
route yet (identity/GATT untraced).  The fail-safe proof items
in ``gateway_blocked.H5901_FAIL_SAFE_PROOF`` that remain
unproven (physical power-loss/disconnect behaviour, duration
enforcement) are not claimed here.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from .apk_trace_protocol import (
    build_h5901_gateway_status_read,
    build_h5901_read_frame,
    build_h5901_valve_frame,
)
from .gateway_protocol import (
    build_h5901_gateway_valve_frame,
    parse_h5901_gateway_status,
)

__all__ = [
    "MAX_OPEN_MINUTES",
    "MAX_OPEN_SECONDS",
    "MIN_OPEN_MINUTES",
    "MIN_OPEN_SECONDS",
    "h5901_duration_minutes",
    "READBACK_TIMEOUT_SECONDS",
    "SEND_TIMEOUT_SECONDS",
    "STATUS_FRESHNESS_SECONDS",
    "H5901ValveError",
    "H5901ValveRefusedError",
    "H5901ValveResult",
    "GuardedH5901Valve",
]

# Local guards (not traced device limits).  The device wire unit
# is minutes; the seconds-facing bound is the same limit stated
# in seconds, and only whole minutes are accepted.
MAX_OPEN_MINUTES = 30
MAX_OPEN_SECONDS = MAX_OPEN_MINUTES * 60  # 1800 s
MIN_OPEN_MINUTES = 1
MIN_OPEN_SECONDS = MIN_OPEN_MINUTES * 60  # 60 s; no sub-minute guess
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


def h5901_duration_minutes(duration_seconds: int) -> int:
    """Convert a seconds-facing open duration to device minutes.

    Refuses (before any frame) non-integers, durations outside
    ``MIN_OPEN_SECONDS``..``MAX_OPEN_SECONDS``, and any duration
    that is not a whole number of minutes: the APK wire value is
    total minutes and no sub-minute encoding is evidenced, so a
    value like 90 s is never rounded up or down by guessing.
    """
    if (
        not isinstance(duration_seconds, int)
        or isinstance(duration_seconds, bool)
        or not MIN_OPEN_SECONDS <= duration_seconds <= MAX_OPEN_SECONDS
        or duration_seconds % 60 != 0
    ):
        raise H5901ValveRefusedError(
            f"H5901 open duration must be a whole number of "
            f"minutes in {MIN_OPEN_MINUTES}..{MAX_OPEN_MINUTES} "
            f"device minutes ({MIN_OPEN_SECONDS}.."
            f"{MAX_OPEN_SECONDS} seconds, multiples of 60; the "
            f"wire duration is minutes, not seconds), got "
            f"{duration_seconds!r}"
        )
    return duration_seconds // 60


@dataclass(frozen=True, slots=True)
class H5901ValveResult:
    """Outcome of one guarded valve command (state stays unknown)."""

    action: str  # "open" | "close"
    # Seconds-facing duration as requested, and the exact device
    # minutes written on the wire (duration_seconds // 60).
    duration_seconds: int | None
    frame_hex: str
    readback_received: bool
    duration_minutes: int | None = None
    # Reported remaining run time from the fresh gateway status
    # readback, in device minutes (gateway mode only); the same
    # unit as the wire duration, never seconds.
    reported_remaining_minutes: int | None = None
    # Reported valve bit from the fresh gateway status readback
    # (gateway mode only); None on the direct route, where no
    # traced layout reads valve state back.  Reported is not
    # proof of physical position.
    valve_state: bool | None = None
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
    the status read frame it is given and returns the reply frame.
    Direct mode (``gateway_sno=None``) uses the direct-BLE frames;
    gateway mode wraps every valve frame with the traced SNO
    wrapper and reads back AA 04 [sno] gateway status.  Either
    way the default refuses: ``opted_in=True`` is required.
    """

    def __init__(
        self,
        send: Callable[[bytes], Awaitable[None]],
        read_status: Callable[[bytes], Awaitable[bytes]],
        *,
        opted_in: bool = False,
        clock: Callable[[], float] = time.monotonic,
        gateway_sno: int | None = None,
    ) -> None:
        if gateway_sno is not None and (
            not isinstance(gateway_sno, int)
            or isinstance(gateway_sno, bool)
            or not 0 <= gateway_sno <= 0xFF
        ):
            raise ValueError(
                f"gateway_sno must be an int in 0..255, got {gateway_sno!r}"
            )
        self._send = send
        self._read_status = read_status
        self._opted_in = opted_in
        self._gateway_sno = gateway_sno
        self._last_reported_valve_state: bool | None = None
        self._last_reported_remaining_minutes: int | None = None
        self._clock = clock
        self._lock = asyncio.Lock()
        self._last_status_at: float | None = None
        # Deadline (clock time) of the last open command whose close
        # has not been confirmed-sent; None when no open is pending.
        self._open_deadline: float | None = None

    @property
    def opted_in(self) -> bool:
        return self._opted_in

    @property
    def gateway_sno(self) -> int | None:
        return self._gateway_sno

    def _valve_frame(self, on: bool, duration_minutes: int = 0) -> bytes:
        if self._gateway_sno is None:
            return build_h5901_valve_frame(
                on, duration_minutes=duration_minutes
            )
        return build_h5901_gateway_valve_frame(
            self._gateway_sno, on, duration_minutes=duration_minutes
        )

    @property
    def last_status_at(self) -> float | None:
        """Monotonic time of the last real status acquisition."""
        return self._last_status_at

    @property
    def open_deadline(self) -> float | None:
        """Monotonic deadline of a pending open, or None."""
        return self._open_deadline

    def record_status_contact(self, at: float | None = None) -> None:
        """Record a fresh status reply (presence/contact evidence).

        *at* is the monotonic timestamp of the real successful
        status acquisition; it defaults to now for a reply the
        caller has just received.  Callers holding cached status
        must pass the acquisition time, never "now" -- inventing
        freshness for aged status defeats the guard.  This proves
        only that the device answered a status read; it does not
        prove valve state.
        """
        self._last_status_at = self._clock() if at is None else at

    def invalidate_status_contact(self) -> None:
        """Drop recorded contact (uncertain/read failure, removal).

        The pending-open deadline is retained: losing contact
        does not prove an earlier open finished or closed.
        """
        self._last_status_at = None

    def _require_opt_in(self) -> None:
        if not self._opted_in:
            raise H5901ValveRefusedError(
                "H5901 valve control is experimental and requires "
                "explicit opt-in; it is off by default and never "
                "defaults on"
            )

    async def _readback(self, expected_valve_state: bool | None = None) -> bool:
        """Status-read readback: envelope-valid reply or False.

        Direct mode: the water-status reply layout is untraced, so
        only the envelope (20 bytes, pro 0xAA, command 1, XOR) is
        verified -- contact only, never valve state.  Gateway
        mode: the AA 04 [sno] reply must parse via H5901Utils.D
        for this sno, be online, and (when *expected_valve_state*
        is given) report that valve bit; offline/wrong-sno/
        opposite-bit/malformed all return False so the caller's
        fail-safe handling runs.  Timeout returns False; other
        transport/read exceptions and cancellation propagate.
        """
        if self._gateway_sno is not None:
            try:
                reply = await asyncio.wait_for(
                    self._read_status(
                        build_h5901_gateway_status_read(self._gateway_sno)
                    ),
                    READBACK_TIMEOUT_SECONDS,
                )
            except (TimeoutError, asyncio.TimeoutError):
                return False
            if not isinstance(reply, (bytes, bytearray)):
                return False
            frame = bytes(reply)
            if not _envelope_valid(frame, pro=0xAA, command=4):
                return False
            try:
                status = parse_h5901_gateway_status(
                    frame[2:19], expected_sno=self._gateway_sno
                )
            except ValueError:
                return False
            if not status.online:
                return False
            if (
                expected_valve_state is not None
                and status.valve_state is not expected_valve_state
            ):
                return False
            self._last_reported_valve_state = status.valve_state
            self._last_reported_remaining_minutes = (
                status.remaining_minutes
            )
            self.record_status_contact()
            return True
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
                self._send(self._valve_frame(False)),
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
        # Deliberate seconds -> device-minutes conversion; refuses
        # sub-minute / non-multiple-of-60 durations before any
        # frame, so the wire value can never be a seconds count
        # the device would run 60x too long.
        duration_minutes = h5901_duration_minutes(duration_seconds)
        if self._lock.locked():
            raise H5901ValveRefusedError(
                "an H5901 valve command is already in flight"
            )
        async with self._lock:
            now = self._clock()
            if (
                self._last_status_at is None
                or not 0 <= now - self._last_status_at
                <= STATUS_FRESHNESS_SECONDS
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
            frame = self._valve_frame(
                True, duration_minutes=duration_minutes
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
                readback = await self._readback(expected_valve_state=True)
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
                duration_minutes=duration_minutes,
                reported_remaining_minutes=(
                    self._last_reported_remaining_minutes
                    if self._gateway_sno is not None else None
                ),
                valve_state=(
                    self._last_reported_valve_state
                    if self._gateway_sno is not None else None
                ),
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
            frame = self._valve_frame(False)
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
                readback = await self._readback(expected_valve_state=False)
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
                duration_minutes=None,
                reported_remaining_minutes=(
                    self._last_reported_remaining_minutes
                    if self._gateway_sno is not None else None
                ),
                valve_state=(
                    self._last_reported_valve_state
                    if self._gateway_sno is not None else None
                ),
            )
        finally:
            self._lock.release()
