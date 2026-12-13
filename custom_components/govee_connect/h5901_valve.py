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
  readback must arrive within ``READBACK_TIMEOUT_SECONDS``; on
  timeout or an invalid reply the controller immediately attempts
  the close frame before raising.
* One command in flight: concurrent operations are refused.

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
    "STATUS_FRESHNESS_SECONDS",
    "H5901ValveError",
    "H5901ValveRefusedError",
    "H5901ValveResult",
    "GuardedH5901Valve",
]

# Local guards (not traced device limits).
MAX_OPEN_SECONDS = 1800  # 30 minutes
READBACK_TIMEOUT_SECONDS = 10.0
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
        no field is interpreted as valve state.
        """
        try:
            reply = await asyncio.wait_for(
                self._read_status(build_h5901_read_frame("water_status")),
                READBACK_TIMEOUT_SECONDS,
            )
        except (TimeoutError, asyncio.TimeoutError):
            return False
        if _envelope_valid(reply, pro=0xAA, command=1):
            self.record_status_contact()
            return True
        return False

    async def async_open(self, duration_seconds: int) -> H5901ValveResult:
        """Open for a bounded duration, or refuse before sending."""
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
            await self._send(frame)
            self._open_deadline = now + duration_seconds
            if not await self._readback():
                # Fail safe: unverified open -> attempt close now.
                await self._send(build_h5901_valve_frame(False))
                self._open_deadline = None
                raise H5901ValveError(
                    "H5901 open command sent but no envelope-valid "
                    "status readback arrived within "
                    f"{READBACK_TIMEOUT_SECONDS:.0f}s; a close frame "
                    "was sent fail-safe; valve state is unknown"
                )
            return H5901ValveResult(
                action="open",
                duration_seconds=duration_seconds,
                frame_hex=frame.hex(),
                readback_received=True,
            )

    async def async_close(self) -> H5901ValveResult:
        """Close the valve; always attempted when opted in."""
        self._require_opt_in()
        if self._lock.locked():
            raise H5901ValveRefusedError(
                "an H5901 valve command is already in flight"
            )
        async with self._lock:
            frame = build_h5901_valve_frame(False)
            await self._send(frame)
            readback = await self._readback()
            # The close frame was sent; a missing readback does not
            # unsend it, but it is reported honestly and the next
            # open still needs fresh status contact.
            self._open_deadline = None
            if not readback:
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
