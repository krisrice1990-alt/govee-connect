"""Guarded, opt-in meat-probe pull route over an injected transport.

Final batch B (2026-12-13).  What the evidence in this tree and the
uncle 5b22814 set actually supports, and what it does not:

* SUPPORTED: H5192/H5194 answer read requests over the account AWS
  IoT ptReal channel, payload as base64 blocks in ``op.command``
  (lasswellt, via ``meat_probe_protocol.py``: exact frames,
  registers, big-endian int16/100, sentinel, pull planner, state
  tracker).  ``concat_command_blocks`` joining the blocks of one
  ``op.command`` list into one logical frame is also evidenced
  there, so each request frame is sent as its own ``op.command``
  list and each inbound ``op.command`` list is concatenated before
  parsing -- grouping several request frames into one list is not
  evidenced and is not done.
* UPDATE (investigation batch 2, 2026-12-13): the uncle APK
  investigation traced the account-MQTT bootstrap/session --
  dynamic certificate endpoint, account-topic subscribe,
  per-device publish topic lookup, client-id, TLS 8883, QoS 0,
  keepalive 300, app-owned retry, and the msg envelope -- now
  implemented opt-in/default-off in ``account_mqtt.py`` with an
  injected transport.  What remains missing is a production
  caller: the credential scope/config-flow decision (login uses
  @EncryptDecrypt middleware; no password handling exists here),
  a real mutual-TLS MQTT transport, the per-device topic lookup
  caller, and the ptReal cmdVersion/AbsCmd base fields, which
  the packet does not pin and which are never invented.

This is therefore the defensible skeleton, mirroring
``h5901_valve.GuardedH5901Valve``: the live pull/write route is
coded and unit-tested against a fake transport, behind explicit
opt-in (default refuses everything), and the caller injects an
async ``send_op_command`` callable that owns whatever real account
transport a future scope decision approves.  No production caller
supplies one yet, because supplying one requires exactly the
missing artifacts above plus a decision to take account
credentials in an integration whose cloud lane is deliberately
Developer-API-key only (``config_flow.py``: no account password,
ever).  Until then nothing here opens a session, and no entity is
wired to it; ``blocked_routes`` H5192/H5194 records stay
``completed=False``.

Defensive design (local guards, none claimed as device behaviour):

* Explicit opt-in: ``opted_in=True`` required; default refuses
  poll and limits-write before any frame is built for sending.
* SKU gate: only H5192/H5194 (``meat_probe_protocol.probes_for_sku``
  raises for H5196/H5199/H5610 -- no family inheritance).
* One operation in flight; concurrent poll/write is refused.
* Inbound payloads are accepted only in the evidenced shape
  ``{"op": {"command": [<base64 block>, ...]}}`` (extra keys are
  ignored, never interpreted -- a future transport may carry
  addressing fields this module must not guess at); anything else
  is ignored, returning False, never guessed at.
* Limits write sends the exact evidenced frame, then a limits
  read for the same probe; state stays whatever the tracker last
  parsed -- the write is never optimistically applied.
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .meat_probe_protocol import (
    MeatProbeState,
    ProbeLimits,
    build_limits_read_frame,
    build_limits_write_frame,
    concat_command_blocks,
    encode_frame_base64,
    probes_for_sku,
    pull_poll_frames,
)

__all__ = [
    "MISSING_AWS_IOT_ARTIFACTS",
    "MeatProbeTransportError",
    "MeatProbeRefusedError",
    "MeatProbePollResult",
    "build_op_command_payload",
    "extract_op_command_blocks",
    "GuardedMeatProbeRoute",
]

#: Exact artifacts a real AWS IoT account transport still needs.
#: The bootstrap/session/envelope code now exists in
#: account_mqtt.py (investigation batch 2, fake-tested,
#: opt-in/default-off); what remains is the production caller,
#: the credential-scope decision, and the unpinned ptReal fields.
#: Each must come from a traced capture / pinned-commit source
#: read, never from guessing a plausible-looking value.
MISSING_AWS_IOT_ARTIFACTS: tuple[str, ...] = (
    "a scope decision to accept account credentials at all, "
    "plus config-flow/options/repair UX for that lane (login is "
    "bff-app/v2/account/login with @EncryptDecrypt middleware; "
    "plain password JSON must not be assumed)",
    "a real mutual-TLS MQTT transport + authenticated HTTP "
    "caller to inject into account_mqtt.AccountMqttSession "
    "(bootstrap/session/envelope code exists, fake-tested, "
    "opt-in/default-off; endpoint is account-issued, TLS 8883, "
    "QoS 0, keepalive 300, client AP/{accountId}/a_{uuid})",
    "per-device publish-topic lookup caller "
    "(device/rest/devices/v1/appDeviceTopic) -- topics are "
    "supplied per device, never guessed from the account id",
    "ptReal cmdVersion and AbsCmd base fields for the write "
    "envelope (CmdPtReal.command base64 blocks are traced; "
    "cmdVersion is not pinned by the packet)",
)


class MeatProbeTransportError(RuntimeError):
    """A transport operation was attempted and failed."""


class MeatProbeRefusedError(MeatProbeTransportError):
    """Refused before any frame was sent (opt-in/SKU/concurrency)."""


@dataclass(frozen=True, slots=True)
class MeatProbePollResult:
    """Outcome of one pull cycle (state lives in the tracker)."""

    sku: str
    frames_sent: int
    experimental: bool = True


def build_op_command_payload(frame: bytes) -> dict[str, Any]:
    """Evidenced request shape for one frame: op.command blocks.

    Exactly ``{"op": {"command": [<base64>]}}`` -- no addressing,
    topic or credential field is added, because none is evidenced
    in this tree.  A real transport that needs more must add it
    from its own traced evidence, outside this module.
    """
    return {"op": {"command": [encode_frame_base64(frame)]}}


def extract_op_command_blocks(payload: Any) -> tuple[str, ...] | None:
    """Base64 blocks from an inbound payload, or None if not shaped so.

    Strict about the evidenced part (``op`` mapping, ``command``
    list of strings, non-empty) and silent about everything else:
    extra keys are ignored, never interpreted.
    """
    if not isinstance(payload, Mapping):
        return None
    op = payload.get("op")
    if not isinstance(op, Mapping):
        return None
    command = op.get("command")
    if not isinstance(command, Sequence) or isinstance(
        command, (str, bytes)
    ):
        return None
    blocks = tuple(command)
    if not blocks or any(not isinstance(b, str) for b in blocks):
        return None
    return blocks


class GuardedMeatProbeRoute:
    """Experimental pull route over an injected op.command sender.

    ``send_op_command`` receives one payload dict per request
    frame (see :func:`build_op_command_payload`) and owns all
    real transport concerns.  Inbound replies are fed back via
    :meth:`ingest_payload` / :meth:`ingest_blocks`.
    """

    def __init__(
        self,
        sku: str,
        send_op_command: Callable[[dict[str, Any]], Awaitable[None]],
        *,
        opted_in: bool = False,
    ) -> None:
        self._state = MeatProbeState(sku)  # raises for unevidenced SKUs
        self._send = send_op_command
        self._opted_in = opted_in is True
        self._lock = asyncio.Lock()

    @property
    def sku(self) -> str:
        return self._state.sku

    @property
    def state(self) -> MeatProbeState:
        return self._state

    @property
    def opted_in(self) -> bool:
        return self._opted_in

    def _require_opted_in(self) -> None:
        if not self._opted_in:
            raise MeatProbeRefusedError(
                "meat-probe AWS IoT route is opt-in and default-off; "
                "no frame was sent"
            )

    async def async_poll(self) -> MeatProbePollResult:
        """One pull cycle: probe-data + limits read per actual probe."""
        self._require_opted_in()
        if self._lock.locked():
            raise MeatProbeRefusedError(
                "a meat-probe operation is already in flight"
            )
        async with self._lock:
            frames = pull_poll_frames(self.sku)
            for frame in frames:
                await self._send(build_op_command_payload(frame))
            return MeatProbePollResult(
                sku=self.sku, frames_sent=len(frames)
            )

    async def async_set_limits(
        self, probe: int, limits: ProbeLimits
    ) -> MeatProbePollResult:
        """Write all four limits for one probe, then read them back.

        The write frame is the exact evidenced layout; state is
        updated only when the readback reply is ingested, never
        optimistically.
        """
        self._require_opted_in()
        if probe not in probes_for_sku(self.sku):
            raise MeatProbeRefusedError(
                f"probe {probe} does not exist on {self.sku}"
            )
        if self._lock.locked():
            raise MeatProbeRefusedError(
                "a meat-probe operation is already in flight"
            )
        async with self._lock:
            await self._send(
                build_op_command_payload(
                    build_limits_write_frame(probe, limits)
                )
            )
            await self._send(
                build_op_command_payload(build_limits_read_frame(probe))
            )
            return MeatProbePollResult(sku=self.sku, frames_sent=2)

    def ingest_blocks(self, blocks: Sequence[str]) -> bool:
        """Merge one inbound op.command block list into state."""
        raw = concat_command_blocks(list(blocks))
        if raw is None:
            return False
        return self._state.ingest_frame(raw)

    def ingest_payload(self, payload: Any) -> bool:
        """Merge one inbound payload in the evidenced op shape."""
        blocks = extract_op_command_blocks(payload)
        if blocks is None:
            return False
        return self.ingest_blocks(blocks)
