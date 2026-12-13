"""Live BLE coordinator for Govee gateways H5042/H5043/H5044/H5151.

A gateway entry is created manually (BLE address + model) because the
gateway's advertised BLE name is unproven — there is no
advertisement-based discovery for these models.  The coordinator
validates the entry by connecting over the shared base2light GATT
transport (``transport.py``: service ...-1910, write ...-2b11,
notify ...-2b10, the same transport the live appliance coordinator
uses) and enumerating the bound sub-devices:

1. Read cmd 0x03 (sub-device count) + pro 0xAC pair info
   (``GatewayPairInfoCollector``) -> sub-device records with sno,
   device type, SKU and identifier.
2. Per sno, read cmd 0x04 [sno] and dispatch the reply by device
   type (``gateway_protocol.dispatch_gateway_info_reply``): H5107
   status frames, H5109/H5310 pool frames, H5058/H5059/H5830 leak
   frames.  H5107/H5109 also get warning-range reads (cmd 0x08).
3. Unsolicited EE 32/EE 34 leak reports arriving on the notify
   characteristic are decoded the same way and merged immediately;
   EE 35 (operation result) is not a reading and is ignored.

Polls are reads only.  The coordinator never writes a pro 0x33
frame from a poll: the factory-flag write, leak-volume write and
H5310 close-warn write are never sent (``_write`` refuses any
non-read pro as defence in depth).  The one exception is the
explicitly opted-in guarded H5901 valve command
(``async_h5901_valve``, default-refuse, no entity/service): the
traced SNO wrapper frame is validated byte-for-byte before the
single guarded write path sends it, with fresh-status readback
and fail-safe close from ``h5901_valve.GuardedH5901Valve``.
The guard is persistent per exact gateway/SNO/leaf identity
(never recreated per call, so a pending-open deadline survives
across commands), status freshness comes from the monotonic
time of the real successful status acquisition (never invented
for cached status), queueing for the gateway lock is bounded,
and an opted-in close for a known identity is attempted even
when telemetry is offline/missing -- closing is the safe
direction, but only for that exact identity: both directions
revalidate gateway/SNO/leaf identity under the lock at
execution (N1), so a queued command never retargets a
replacement leaf at the same sno.  The wire duration is
device minutes; the seconds-facing API converts and refuses
non-whole minutes.

H5151 runs its legacy GATT session (494e5445-...-4857/2011/2012)
and the read-only gateway-info compose (indicator/versions/Wi-Fi
MAC; the compose's leading sync-time WRITE is never sent).  No
sub-device enumeration is claimed for H5151: its UUID-list
controller writes a supplied list, it does not enumerate.

No session/auth step is attempted: none is
evidenced for these controllers, and a gateway that needed one would
fail its reads and report not-ready instead of silently succeeding.

A failed poll never invents data and never republishes stale data
(review N3): a sub-device whose read fails or does not validate has
its prior reading invalidated (unknown/unavailable, not stale dry)
until a later poll succeeds for that same leaf; a leaf removed from
the enumeration, or an sno reassigned to a different device
identity, is pruned from every state dict/tracker before reads run;
unrelated successful leaves keep publishing, and a gateway-only
success never refreshes a leaf's freshness timestamps.  Enumeration
runs on every poll (the count alone cannot detect a same-count
replacement), and a failed count/enumeration invalidates all leaf
state and raises ``UpdateFailed`` so the entry reports not-ready
instead of showing a partial or stale list.

Hardware-unproven: the production path is wired from APK-traced
frames, but no real gateway has verified discovery, enumeration,
steady-state polling or any reading here.  See
``gateway_protocol.GATEWAY_REMAINING_GAPS``.
"""

from __future__ import annotations

import asyncio
import logging
import time
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import timedelta

from bleak import BleakClient, BleakError
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .apk_trace_protocol import (
    GatewaySubDeviceRecord,
    LeakSubReading,
    parse_gateway_leak_frame,
    parse_gateway_sub_device_num,
)
from .ble_connection import async_establish_ble_connection
from .const import DOMAIN
from .gateway_protocol import (
    GATEWAY_MODELS,
    H5901_GATEWAY_MODEL,
    GatewayEnumerationError,
    GatewayInfoResult,
    H5901GatewayStatus,
    GatewayPairInfoCollector,
    GatewayReadError,
    GatewaySessionError,
    GATEWAY_LEAK_FAMILY_TYPES,
    dispatch_gateway_info_reply,
    parse_h5901_gateway_ack,
    parse_h5901_gateway_status,
    gateway_family_tracker,
    gateway_leak_family_for,
    gateway_leaf_qualification,
    gateway_pair_info_request,
    gateway_subdevice_info_request,
    gateway_subdevice_num_request,
    is_gateway_model,
)
from .h5901_valve import (
    STATUS_FRESHNESS_SECONDS as H5901_STATUS_FRESHNESS_SECONDS,
    GuardedH5901Valve,
    h5901_duration_minutes,
)
from .h5151_protocol import (
    H5151_NOTIFY_UUID,
    H5151_READ_SPECS,
    H5151_WRITE_UUID,
    H5151GatewayInfo,
    build_h5151_read_frame,
    parse_h5151_read_reply,
    parse_h5151_wifi_notify,
)
from .sensor_family_protocol import (
    FamilySensorState,
    FamilySensorTracker,
    build_gateway_warning_request,
    extract_gateway_reply_valid_bytes,
    parse_warning_range,
)
from .transport import READ_UUID, WRITE_UUID

_LOGGER = logging.getLogger(__name__)

# Reply wait for one 20-byte read; pair-info collection gets longer
# because it is a multi-frame transfer.
GATEWAY_REPLY_TIMEOUT = 10.0
GATEWAY_PAIR_INFO_TIMEOUT = 15.0
GATEWAY_UPDATE_INTERVAL_SECONDS = 60
# Bounded queue wait for the gateway lock on the guarded H5901
# valve path: a valve command never queues behind a poll (or
# another command) without limit.  On expiry no frame is sent.
H5901_VALVE_QUEUE_TIMEOUT_SECONDS = 30.0

# Warning-range reads evidenced per leaf model: (model, kind).
_WARNING_READS: dict[str, tuple[str, ...]] = {
    "H5107": ("temperature", "humidity"),
    "H5109": ("temperature",),
}


@dataclass(frozen=True, slots=True)
class GatewayCoordinatorData:
    """Published gateway state: only readings that actually arrived."""

    sub_devices: tuple[GatewaySubDeviceRecord, ...] = ()
    # Leaf model -> merged family state (H5107 status/pool/warnings).
    family_states: dict[str, FamilySensorState] = field(default_factory=dict)
    # sno -> latest leak reading.
    leaks: dict[int, LeakSubReading] = field(default_factory=dict)
    # snos whose info read arrived but whose reply layout is untraced
    # (H5901, unknown types): present, status unknown, no entities.
    uninterpreted_snos: tuple[int, ...] = ()
    # snos whose info read failed or did not validate on the last poll.
    unreadable_snos: tuple[int, ...] = ()
    # sno -> parsed H5901 gateway status (H5901Utils.D via H5044;
    # uninterpreted echo only on a non-H5044 route).
    h5901_statuses: dict[int, H5901GatewayStatus] = field(default_factory=dict)
    # H5151 gateway-info acquisition result (None on other models).
    h5151_info: H5151GatewayInfo | None = None
    # sno -> traced_pairing | enumerated_unqualified_pairing
    # (Queue-B gateway qualification; computed from enumeration).
    leaf_qualifications: dict[int, str] = field(default_factory=dict)


class GoveeGatewayCoordinator(DataUpdateCoordinator[GatewayCoordinatorData]):
    """Maintain gateway sub-device state over one BLE GATT session."""

    def __init__(self, hass: HomeAssistant, address: str, model: str) -> None:
        model = model.strip().upper()
        if not is_gateway_model(model):
            raise ValueError(
                f"Govee {model} is not a live gateway model "
                f"(live: {sorted(GATEWAY_MODELS)})"
            )
        super().__init__(
            hass,
            _LOGGER,
            name=f"Govee {model}",
            update_interval=timedelta(seconds=GATEWAY_UPDATE_INTERVAL_SECONDS),
        )
        self.address = address
        self.model = model
        self._client: BleakClient | None = None
        self._lock = asyncio.Lock()
        self._reply_waiter: asyncio.Future[bytes] | None = None
        self._awaited_header: tuple[int, int] | None = None
        self._pair_info: GatewayPairInfoCollector | None = None
        self._pair_info_waiter: asyncio.Future[None] | None = None
        self._trackers: dict[str, FamilySensorTracker] = {}
        self._leaks: dict[int, LeakSubReading] = {}
        self._sub_devices: list[GatewaySubDeviceRecord] = []
        self._enumerated = False
        self._uninterpreted: dict[int, str] = {}
        self._unreadable: set[int] = set()
        self._h5901: dict[int, H5901GatewayStatus] = {}
        # sno -> monotonic time of the real successful status
        # acquisition that produced self._h5901[sno].  Absent =
        # no trustworthy freshness (never invented from cache).
        self._h5901_status_at: dict[int, float] = {}
        # Exact identity (gateway address, model, sno, device
        # type, leaf identifier) -> persistent valve guard.  The
        # guard (pending-open deadline, lock, contact) survives
        # across commands; a replacement leaf at the same sno is
        # a different identity and gets its own guard.
        self._h5901_guards: dict[tuple, GuardedH5901Valve] = {}
        # (exact identity, absent-slot allowed) for the one valve
        # command currently holding the gateway lock, set only
        # after under-lock identity revalidation (N1).  The guard
        # send callback consults it at write time so a leaf
        # replaced/removed after revalidation (e.g. during
        # connect) is never written to.  Absent-slot is allowed
        # only for a same-identity offline close whose leaf was
        # already unenumerated when the command was issued.
        self._h5901_authorized: tuple[tuple, bool] | None = None
        self._h5151_info: H5151GatewayInfo | None = None
        self._h5151_wifi_connected: bool | None = None
        # Last EE 71 ack identity (diagnostic only, never state).
        self._h5901_last_ack: tuple[int, int] | None = None
        # sno -> (device_type, identifier) from the last enumeration;
        # a changed identity at the same sno is a different physical
        # leaf and must not inherit the old leaf's reading.
        self._leaf_identities: dict[int, tuple[int, str]] = {}

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.address)},
            name=f"Govee {self.model}",
            manufacturer="Govee",
            model=f"{self.model} — Local — Bluetooth (gateway)",
        )

    # -- published-state accessors for sensor.py / binary_sensor.py --

    @property
    def sub_devices(self) -> tuple[GatewaySubDeviceRecord, ...]:
        return tuple(self._sub_devices)

    def family_state(self, leaf_model: str) -> FamilySensorState | None:
        tracker = self._trackers.get(leaf_model.strip().upper())
        if tracker is None:
            return None
        return self._filtered_family_state(tracker.state)

    def leak_reading(self, sno: int) -> LeakSubReading | None:
        # Unknown/unavailable for a failed, removed or reassigned
        # leaf: never the stale prior reading.
        if sno in self._unreadable or sno not in self._current_snos():
            return None
        return self._leaks.get(sno)

    def leak_snos(self) -> tuple[int, ...]:
        return tuple(
            sno for sno in sorted(self._leaks)
            if self.leak_reading(sno) is not None
        )

    def h5901_status(self, sno: int) -> H5901GatewayStatus | None:
        """Diagnostic H5901 status for sno, or None (unknown)."""
        if sno in self._unreadable or sno not in self._current_snos():
            return None
        return self._h5901.get(sno)

    @property
    def h5151_info(self) -> H5151GatewayInfo | None:
        """Latest H5151 gateway-info result, or None (unknown)."""
        if self.model != "H5151":
            return None
        return self._snapshot_h5151_info()

    def _snapshot_h5151_info(self) -> H5151GatewayInfo | None:
        info = self._h5151_info
        if info is None and self._h5151_wifi_connected is None:
            return None
        if info is None:
            info = H5151GatewayInfo()
        if info.wifi_connected is None and self._h5151_wifi_connected is not None:
            from dataclasses import replace

            info = replace(info, wifi_connected=self._h5151_wifi_connected)
        return info if info.any_reading else None

    # -- guarded H5901 valve (opt-in only, no entity/service) ---------

    def _h5901_record(self, sno: int):
        """Enumerated type-5 record for sno, or None."""
        return next(
            (r for r in self._sub_devices
             if r.sno == sno and r.device_type == 5),
            None,
        )

    def _h5901_slot_record(self, sno: int):
        """Enumerated record occupying sno, any type, or None.

        N1: a queued valve command must distinguish "slot now
        holds a different leaf (any type)" from "slot is absent";
        looking only for a type-5 record conflates a different-
        type replacement with removal/offline.
        """
        return next(
            (r for r in self._sub_devices if r.sno == sno), None
        )

    def _h5901_identity(self, record) -> tuple:
        """Exact guard identity: gateway + sno + leaf identity."""
        return (
            getattr(self, "address", ""),
            getattr(self, "model", ""),
            record.sno,
            record.device_type,
            getattr(record, "identifier", ""),
        )

    def _h5901_check_write_identity(
        self, identity: tuple, sno: int
    ) -> None:
        """Refuse a valve write whose slot no longer holds identity.

        Write-time backstop for N1, checked in the guard send
        callback immediately before the frame reaches the
        transport (covers replacement/removal during connect or
        readback, and the guard's fail-safe/retry close): a slot
        positively occupied by a different leaf (same or
        different type, or a changed gateway address/model) is
        never written to.  An absent slot is allowed only when
        the in-flight command was authorized as a same-identity
        offline close (leaf already unenumerated at issue);
        removal after issue refuses.
        """
        slot = self._h5901_slot_record(sno)
        if slot is not None:
            if self._h5901_identity(slot) != identity:
                raise GatewaySessionError(
                    f"H5901 valve refused: sno {sno} now holds a "
                    "different leaf identity; refusing to operate "
                    "the replacement; valve state is unknown"
                )
            return
        authorized = getattr(self, "_h5901_authorized", None)
        if (
            authorized is not None
            and authorized[0] == identity
            and not authorized[1]
        ):
            raise GatewaySessionError(
                f"H5901 valve refused: sno {sno} leaf was "
                "removed after the command was issued; "
                "valve state is unknown"
            )

    def _h5901_guard_for(self, identity: tuple, sno: int) -> GuardedH5901Valve:
        """Persistent guard for one exact identity (created once)."""
        self._ensure_state()
        guard = self._h5901_guards.get(identity)
        if guard is None:
            async def _send(frame: bytes) -> None:
                self._h5901_check_write_identity(identity, sno)
                await self._write_guarded_h5901(frame, sno=sno)

            async def _read_status(frame: bytes) -> bytes:
                # frame is the AA 04 [sno] status read built by the
                # guarded controller; await its exact reply.
                return await self._request(frame, command=0x04)

            guard = GuardedH5901Valve(
                _send, _read_status, opted_in=True, gateway_sno=sno
            )
            self._h5901_guards[identity] = guard
        return guard

    def _h5901_known_guard(
        self, sno: int
    ) -> tuple[tuple, GuardedH5901Valve] | None:
        """(Exact identity, guard) most recently opted in for sno.

        N1: the caller must carry the expected leaf identity, not
        just the numeric slot, so a queued offline close can be
        revalidated against the slot's current occupant.
        """
        self._ensure_state()
        for identity in reversed(list(self._h5901_guards)):
            if identity[2] == sno:
                return identity, self._h5901_guards[identity]
        return None

    def _record_h5901_status(
        self, sno: int, status: H5901GatewayStatus
    ) -> None:
        """Publish a status from a real successful acquisition.

        Stamps the monotonic acquisition time; this is the only
        way freshness is established.  Cached status is never
        re-stamped.
        """
        self._ensure_state()
        self._h5901[sno] = status
        self._h5901_status_at[sno] = time.monotonic()
        self._unreadable.discard(sno)
        self._uninterpreted.pop(sno, None)

    async def async_h5901_valve(
        self,
        sno: int,
        *,
        on: bool,
        duration_seconds: int = 0,
        opted_in: bool = False,
    ):
        """Guarded H5901 valve command through an H5044 gateway.

        Default-refuse: without ``opted_in=True`` nothing is sent
        and no guard is created.  The traced caller
        (H5901GWBleManager over H5044GWBleComm, Convert2GWController
        SNO wrapper) is wired only for an enumerated type-5 leaf
        on this H5044 gateway.  ``duration_seconds`` is
        seconds-facing and must be a whole number of minutes
        (60..1800 s = 1..30 device minutes on the wire; the wire
        unit is minutes, never seconds).

        Open additionally requires online status whose real
        acquisition is within the freshness bound, revalidated
        under the gateway lock after a bounded queue wait; aged
        or unknown status refuses before any frame.  Close is
        the safe direction: for a known opted-in identity it is
        attempted despite missing/offline/aged telemetry.  Both
        directions revalidate the exact gateway/SNO/leaf identity
        under the lock at execution time (N1): a replacement leaf
        at the same sno (same or different type) or a leaf
        removed while queued refuses with state unknown and no
        frame, never silently retargeting the slot's new
        occupant; only a same-identity close whose leaf was
        already unenumerated at issue may proceed with the slot
        absent.  The
        guard persists per exact identity, so a second open
        while a previous open is pending is refused by the same
        guard that sent the first.  Any uncertain command or
        read failure invalidates the cached status and its
        freshness; the pending-open deadline is retained inside
        the guard.  No entity or service calls this.
        """
        if not opted_in:
            raise GatewaySessionError(
                "H5901 valve operation through a gateway is refused: "
                "it is experimental, off by default, and requires "
                "explicit opt-in"
            )
        if self.model != H5901_GATEWAY_MODEL:
            raise GatewaySessionError(
                f"H5901 gateway valve route is traced only via "
                f"{H5901_GATEWAY_MODEL} (H5901GWBleManager/"
                f"H5044GWBleComm); gateway {self.model} is refused"
            )
        self._ensure_state()
        if on:
            # Refuse sub-minute/out-of-bound durations before
            # queueing or touching the transport.
            h5901_duration_minutes(duration_seconds)
        record = self._h5901_record(sno)
        # Whether the exact leaf was enumerated at issue.  A
        # close issued against an enumerated leaf must still
        # find that exact leaf at execution; only a close issued
        # while the known leaf was already unenumerated may
        # proceed with the slot absent (offline close).
        enumerated_at_issue = record is not None
        if record is not None:
            identity = self._h5901_identity(record)
            valve = self._h5901_guard_for(identity, sno)
        elif (
            not on
            and self._h5901_slot_record(sno) is None
            and (known := self._h5901_known_guard(sno)) is not None
        ):
            # Known opted-in identity, currently unenumerated
            # (slot positively empty, not occupied by another
            # leaf): the safe close direction is still attempted,
            # carrying the exact expected identity for under-lock
            # revalidation.
            identity, valve = known
        else:
            raise GatewaySessionError(
                f"H5901 valve refused: sno {sno} is not an enumerated "
                "type-5 sub-device on this gateway"
                + (
                    "" if on else
                    " and no same-identity opted-in guard is known "
                    "for an empty slot"
                )
            )
        # Bounded queue for the gateway lock; on expiry (or
        # cancellation while queued) no frame has been sent.
        try:
            await asyncio.wait_for(
                self._lock.acquire(), H5901_VALVE_QUEUE_TIMEOUT_SECONDS
            )
        except (TimeoutError, asyncio.TimeoutError) as exc:
            raise GatewaySessionError(
                "H5901 valve command refused: gateway lock not "
                f"obtained within "
                f"{H5901_VALVE_QUEUE_TIMEOUT_SECONDS:.0f}s; "
                "no frame was sent"
            ) from exc
        try:
            # Revalidate exact identity under the lock for BOTH
            # directions (N1): enumeration may have changed while
            # queued, and a close must never retarget a
            # replacement leaf at the same sno.  A slot occupied
            # by any different identity (same/different type, or
            # changed gateway address/model) refuses; a leaf that
            # was enumerated at issue and has since been removed
            # refuses; only a same-identity offline close issued
            # with the slot already empty may proceed absent.
            # Refusal publishes state unknown, sends no frame,
            # and retains the guard/pending-open deadline.
            slot = self._h5901_slot_record(sno)
            if slot is not None and self._h5901_identity(slot) != identity:
                self._invalidate_sno(sno)
                self._unreadable.add(sno)
                self.async_set_updated_data(self._snapshot())
                raise GatewaySessionError(
                    f"H5901 valve refused: sno {sno} identity "
                    "changed while queued; refusing to operate "
                    "the replacement leaf; no frame was sent; "
                    "valve state is unknown"
                )
            if slot is None and enumerated_at_issue:
                self._invalidate_sno(sno)
                self._unreadable.add(sno)
                self.async_set_updated_data(self._snapshot())
                raise GatewaySessionError(
                    f"H5901 valve refused: sno {sno} identity "
                    "vanished while queued; no frame was sent; "
                    "valve state is unknown"
                )
            # Authorize the write-time identity backstop for this
            # command only (cleared in the finally below).
            self._h5901_authorized = (identity, not enumerated_at_issue)
            if on:
                status = self.h5901_status(sno)
                acquired_at = self._h5901_status_at.get(sno)
                age = (
                    None if acquired_at is None
                    else time.monotonic() - acquired_at
                )
                if (
                    status is None
                    or not status.online
                    or age is None
                    or not 0 <= age <= H5901_STATUS_FRESHNESS_SECONDS
                ):
                    raise GatewaySessionError(
                        "H5901 valve refused: no fresh online "
                        f"gateway status for sno {sno} (status age "
                        f"{'unknown' if age is None else f'{age:.0f}s'}"
                        f", bound "
                        f"{H5901_STATUS_FRESHNESS_SECONDS:.0f}s); "
                        "valve state/contact is unknown"
                    )
                # Freshness from the real acquisition time, never
                # re-stamped to now.  The guard re-checks the age
                # at send time, so a slow connect cannot revive it.
                valve.record_status_contact(at=acquired_at)
            try:
                await self._ensure_connected()
            except BaseException:
                # Contact is untrustworthy; cached status and its
                # freshness die, the guard deadline does not.
                self._invalidate_sno(sno)
                self._unreadable.add(sno)
                self.async_set_updated_data(self._snapshot())
                raise
            try:
                if on:
                    result = await valve.async_open(duration_seconds)
                else:
                    result = await valve.async_close()
            except BaseException:
                # Uncertain command / read failure / cancellation:
                # never keep publishing the pre-command status.
                self._invalidate_sno(sno)
                self._unreadable.add(sno)
                self.async_set_updated_data(self._snapshot())
                raise
            # Refresh the published status from a fresh read so
            # entities never keep a pre-command valve bit; a
            # failed or uninterpreted refresh invalidates instead
            # of going stale.
            try:
                reply = await self._request(
                    gateway_subdevice_info_request(sno), command=0x04
                )
                refreshed = dispatch_gateway_info_reply(
                    reply, gateway_model=self.model, device_type=5
                )
                if (
                    refreshed.h5901_status is not None
                    and refreshed.h5901_status.interpretation
                    == "gateway_status"
                    and refreshed.sno == sno
                ):
                    self._record_h5901_status(
                        sno, refreshed.h5901_status
                    )
                else:
                    self._invalidate_sno(sno)
                    self._unreadable.add(sno)
            except (GatewaySessionError, BleakError):
                self._invalidate_sno(sno)
                self._unreadable.add(sno)
            self.async_set_updated_data(self._snapshot())
            return result
        finally:
            # The write-time authorization dies with the command;
            # the persistent guard/deadline do not.
            authorized = getattr(self, "_h5901_authorized", None)
            if authorized is not None and authorized[0] == identity:
                self._h5901_authorized = None
            self._lock.release()

    def is_unreadable(self, sno: int) -> bool:
        """Whether this sno's last read failed (value is unknown)."""
        return sno in self._unreadable

    # -- per-leaf freshness / identity (review N3) ---------------------

    def _ensure_state(self) -> None:
        """Initialise state dicts if absent (defensive; __init__ sets them)."""
        for name, factory in (
            ("_trackers", dict), ("_leaks", dict),
            ("_sub_devices", list), ("_uninterpreted", dict),
            ("_unreadable", set), ("_leaf_identities", dict),
            ("_h5901", dict), ("_h5901_status_at", dict),
            ("_h5901_guards", dict),
        ):
            if not hasattr(self, name):
                setattr(self, name, factory())

    def _current_snos(self) -> set[int]:
        return {record.sno for record in self._sub_devices}

    def _invalidate_sno(self, sno: int) -> None:
        """Drop every published reading for one sno (unknown now).

        H5901 status freshness and guard contact die with the
        reading; the persistent guard itself (and any
        pending-open deadline) is retained, so invalidation can
        never launder a previous open into a fresh one.
        """
        self._ensure_state()
        self._leaks.pop(sno, None)
        self._uninterpreted.pop(sno, None)
        self._h5901.pop(sno, None)
        self._h5901_status_at.pop(sno, None)
        for identity, guard in self._h5901_guards.items():
            if identity[2] == sno:
                guard.invalidate_status_contact()
        for tracker in self._trackers.values():
            tracker.remove_sno(sno)

    def _invalidate_all(self) -> None:
        """Gateway-level failure: every leaf becomes unknown."""
        self._ensure_state()
        self._h5151_info = None
        self._h5151_wifi_connected = None
        for sno in list(self._current_snos() | set(self._leaks)
                        | set(self._uninterpreted) | set(self._h5901)):
            self._invalidate_sno(sno)
            self._unreadable.add(sno)
        for tracker in self._trackers.values():
            for sno in list(tracker.snos):
                tracker.remove_sno(sno)
                self._unreadable.add(sno)

    def _prune_to_enumeration(self) -> None:
        """Reconcile retained state with the current enumeration.

        Removed snos are pruned from leaks/trackers/unreadable/
        uninterpreted; an sno whose device identity (type +
        identifier) changed is a replacement leaf, so its old
        reading is invalidated before it is read again.  Leaves
        that are unchanged keep their state and timestamps.
        """
        self._ensure_state()
        current = {
            record.sno: (record.device_type, record.identifier)
            for record in self._sub_devices
        }
        known = (
            set(self._leaf_identities) | set(self._leaks)
            | set(self._uninterpreted) | set(self._unreadable)
            | set(self._h5901)
        )
        for tracker in self._trackers.values():
            known |= tracker.snos
        for sno in known - set(current):
            self._invalidate_sno(sno)
            self._unreadable.discard(sno)
            self._leaf_identities.pop(sno, None)
        for sno, identity in current.items():
            previous = self._leaf_identities.get(sno)
            if previous is not None and previous != identity:
                self._invalidate_sno(sno)
                self._unreadable.discard(sno)
            self._leaf_identities[sno] = identity
        # Drop trackers left with no leaf state at all.
        for model in [m for m, tr in self._trackers.items() if not tr.snos]:
            del self._trackers[model]

    def _filtered_family_state(
        self, state: FamilySensorState | None
    ) -> FamilySensorState | None:
        """Family state limited to current, readable snos.

        Defence in depth behind the pruning above: even if a tracker
        somehow retained a removed/unreadable sno, it is not
        published.  Returns None when nothing publishable remains.
        """
        if state is None:
            return None
        allowed = self._current_snos() - self._unreadable
        filtered = FamilySensorState(
            model=state.model,
            sub_sensors={s: v for s, v in state.sub_sensors.items()
                         if s in allowed},
            h5107_status={s: v for s, v in state.h5107_status.items()
                          if s in allowed},
            warnings={k: v for k, v in state.warnings.items()
                      if k[0] in allowed},
            pool={s: v for s, v in state.pool.items() if s in allowed},
            occupied=state.occupied,
            motion=state.motion,
            presence_status=state.presence_status,
            ble_software_version=state.ble_software_version,
        )
        if not (filtered.sub_sensors or filtered.h5107_status
                or filtered.warnings or filtered.pool):
            return None
        return filtered

    # -- session ---------------------------------------------------------

    def _disconnected_callback(self, client: BleakClient) -> None:
        """Unexpected disconnect: session state dies with the connection."""
        if self._client is not client:
            return
        self._client = None
        self._enumerated = False
        for waiter in (self._reply_waiter, self._pair_info_waiter):
            if waiter is not None and not waiter.done():
                waiter.set_exception(
                    GatewaySessionError(
                        f"Govee {self.model}: Bluetooth disconnected "
                        "during a gateway read"
                    )
                )
        self._reply_waiter = None
        self._pair_info_waiter = None
        self._pair_info = None
        self._awaited_header = None
        # Session is gone: leaf readings are unknown, not stale.
        self._invalidate_all()
        _LOGGER.debug("Gateway %s disconnected unexpectedly", self.address)

    @property
    def _write_uuid(self) -> str:
        # H5151's own legacy session; other gateways share the
        # base2light transport.  Never interchanged.
        return H5151_WRITE_UUID if self.model == "H5151" else WRITE_UUID

    @property
    def _notify_uuid(self) -> str:
        return H5151_NOTIFY_UUID if self.model == "H5151" else READ_UUID

    async def _ensure_connected(self) -> None:
        if self._client is not None and self._client.is_connected:
            return
        self._enumerated = False
        self._client = await async_establish_ble_connection(
            self.hass,
            self.address,
            disconnected_callback=self._disconnected_callback,
            model=self.model,
        )
        if self._client.services.get_characteristic(self._write_uuid) is None:
            raise GatewaySessionError(
                f"Govee {self.model} has no APK control characteristic"
            )
        if self._client.services.get_characteristic(self._notify_uuid) is not None:
            await self._client.start_notify(self._notify_uuid, self._notify)
        _LOGGER.debug("Gateway %s connected (model %s)", self.address, self.model)

    async def _write(self, frame: bytes) -> None:
        """Write one evidenced read frame; write pros are refused.

        Defence in depth: polls only ever send read frames (pro
        0xAA / 0xAC pair-info).  Any write/multi-write frame
        (0x33/0xA3/0xFE...) is a bug here, not a gateway
        operation, and must fail loudly instead of reaching the
        device.  The single guarded H5901 valve write has its own
        byte-validated path below.
        """
        assert self._client is not None
        if len(frame) != 20 or frame[0] not in (0xAA, 0xAC):
            raise GatewaySessionError(
                "gateway coordinator refuses to send a write frame; "
                "only evidenced read frames are sent"
            )
        _LOGGER.debug("Gateway tx %s: %s", self.address, frame.hex())
        await self._client.write_gatt_char(
            self._write_uuid, frame, response=False
        )

    async def _write_guarded_h5901(self, frame: bytes, *, sno: int) -> None:
        """Send the one traced SNO-wrapped H5901 valve frame.

        Only ``async_h5901_valve`` (opt-in, known type-5 identity
        on H5044; fresh online status for open, safe-direction
        close exempt) may call this, and only
        with the exact Convert2GWController shape for this sno:
        33 70 [sno] 01 [0/1] ... with a valid XOR.  Anything else
        refuses before touching the transport.
        """
        assert self._client is not None
        checksum = 0
        for byte in frame[:19]:
            checksum ^= byte
        if (
            len(frame) != 20
            or frame[0] != 0x33
            or frame[1] != 0x70
            or frame[2] != sno
            or frame[3] != 0x01
            or frame[4] not in (0, 1)
            or checksum != frame[19]
        ):
            raise GatewaySessionError(
                "guarded H5901 write refused: frame is not the "
                "traced SNO-wrapped valve frame for this sno"
            )
        _LOGGER.debug("Gateway tx %s: %s", self.address, frame.hex())
        await self._client.write_gatt_char(
            self._write_uuid, frame, response=False
        )

    def _notify(self, _sender: int, data: bytearray) -> None:
        frame = bytes(data)
        if len(frame) != 20:
            _LOGGER.debug("Gateway rx %s: short frame dropped", self.address)
            return
        header = (frame[0], frame[1])
        # Awaited read reply: only the exact pro/cmd resolves the
        # waiter; anything else arriving first is not the reply.
        if self._reply_waiter is not None and header == self._awaited_header:
            waiter, self._reply_waiter = self._reply_waiter, None
            self._awaited_header = None
            if not waiter.done():
                waiter.set_result(frame)
            return
        # Pair-info continuation frames.
        if self._pair_info is not None and frame[0] == 0xAC:
            try:
                complete = self._pair_info.feed(frame)
            except GatewayEnumerationError as err:
                self._fail_pair_info(err)
                return
            if complete:
                waiter, self._pair_info_waiter = self._pair_info_waiter, None
                self._pair_info = None
                if waiter is not None and not waiter.done():
                    waiter.set_result(None)
            return
        # H5901 EE 71 command ack: identity recorded for
        # diagnostics only.  The app callback synthesises a zero
        # reply from this; it is never valve-state proof and
        # never resolves a status waiter or publishes a reading.
        if header == (0xEE, 0x71):
            self._handle_h5901_ack(frame)
            return
        # H5151 Wi-Fi notify (EE 17, valid[0]==0 -> connected).
        if self.model == "H5151" and header == (0xEE, 0x11):
            try:
                self._h5151_wifi_connected = parse_h5151_wifi_notify(frame)
            except ValueError:
                _LOGGER.debug(
                    "Gateway rx %s: malformed H5151 wifi notify dropped",
                    self.address)
                return
            self.async_set_updated_data(self._snapshot())
            return
        # Unsolicited H5901 status (EE 32 / EE 34 via H5044,
        # H5901GWBleManager.i -> H5901Utils.D): a type-5 frame for
        # an enumerated leaf is that leaf's status, not a leak.
        if header in ((0xEE, 0x32), (0xEE, 0x34)) and self._handle_unsolicited_h5901(frame):
            return
        # Unsolicited leak reports (EE 32 / EE 34); EE 35 is an
        # operation-result event, not a reading.
        if header in ((0xEE, 0x32), (0xEE, 0x34)):
            self._handle_unsolicited_leak(frame)
            return
        _LOGGER.debug(
            "Gateway rx %s: unmatched frame pro=0x%02x cmd=0x%02x dropped",
            self.address, frame[0], frame[1],
        )

    def _fail_pair_info(self, err: GatewayEnumerationError) -> None:
        collector, self._pair_info = self._pair_info, None
        waiter, self._pair_info_waiter = self._pair_info_waiter, None
        if waiter is not None and not waiter.done():
            waiter.set_exception(err)

    def _handle_h5901_ack(self, frame: bytes) -> None:
        """Record an EE 71 ack identity; publish nothing from it."""
        valid = frame[2:19]
        record = next(
            (r for r in self._sub_devices if r.sno == valid[0]), None
        )
        if (
            self.model != H5901_GATEWAY_MODEL
            or record is None
            or record.device_type != 5
        ):
            _LOGGER.debug(
                "Gateway rx %s: EE71 ack for unenumerated/mismatched "
                "sno=%s dropped", self.address, valid[0])
            return
        try:
            ack = parse_h5901_gateway_ack(
                frame, expected_sno=valid[0], origin_command=valid[1]
            )
        except ValueError:
            _LOGGER.debug(
                "Gateway rx %s: malformed EE71 ack dropped", self.address)
            return
        self._h5901_last_ack = (ack.sno, ack.echoed_command)

    def _handle_unsolicited_h5901(self, frame: bytes) -> bool:
        """Merge an EE 32/EE 34 H5901 status; True if it was one."""
        if self.model != H5901_GATEWAY_MODEL:
            return False
        valid = frame[2:19]
        if valid[1] != 5:
            return False
        checksum = 0
        for byte in frame[:19]:
            checksum ^= byte
        if checksum != frame[19]:
            return True  # malformed H5901 report: dropped, not a leak
        record = next(
            (r for r in self._sub_devices if r.sno == valid[0]), None
        )
        if record is None or record.device_type != 5:
            _LOGGER.debug(
                "Gateway rx %s: H5901 report for unenumerated/"
                "mismatched sno=%s dropped", self.address, valid[0])
            return True
        try:
            status = parse_h5901_gateway_status(
                valid, expected_sno=record.sno
            )
        except ValueError:
            _LOGGER.debug(
                "Gateway rx %s: undecodable H5901 report dropped",
                self.address)
            return True
        self._record_h5901_status(record.sno, status)
        self.async_set_updated_data(self._snapshot())
        return True

    def _handle_unsolicited_leak(self, frame: bytes) -> None:
        family = gateway_leak_family_for(self.model)
        if family is None:
            _LOGGER.debug(
                "Gateway rx %s: leak report dropped (no traced leak "
                "family for %s)", self.address, self.model)
            return
        try:
            reading = parse_gateway_leak_frame(frame, gateway_family=family)
        except ValueError:
            _LOGGER.debug("Gateway rx %s: undecodable leak report dropped",
                          self.address)
            return
        if reading is None:
            return
        # Only a currently enumerated leaf of the same device type
        # may publish: a report for a removed/reassigned sno must
        # not resurrect stale identity or state.
        record = next(
            (r for r in self._sub_devices if r.sno == reading.sno), None
        )
        if (
            record is None
            or record.device_type != reading.device_type
            or reading.device_type
            not in GATEWAY_LEAK_FAMILY_TYPES.get(family, frozenset())
        ):
            _LOGGER.debug(
                "Gateway rx %s: leak report for unenumerated/mismatched "
                "sno=%s type=%s dropped",
                self.address, reading.sno, reading.device_type)
            return
        self._leaks[reading.sno] = reading
        self._unreadable.discard(reading.sno)
        self._uninterpreted.pop(reading.sno, None)
        _LOGGER.debug(
            "Gateway rx %s: unsolicited leak report sno=%s sku=%s",
            self.address, reading.sno, reading.sku)
        self.async_set_updated_data(self._snapshot())

    # -- request/response --------------------------------------------------

    async def _request(
        self, frame: bytes, *, command: int, timeout: float | None = None
    ) -> bytes:
        """Send one read frame and await its exact pro/cmd reply."""
        if timeout is None:
            timeout = GATEWAY_REPLY_TIMEOUT
        if self._reply_waiter is not None:
            raise GatewaySessionError("gateway read already in progress")
        loop = asyncio.get_running_loop()
        waiter: asyncio.Future[bytes] = loop.create_future()
        self._reply_waiter = waiter
        self._awaited_header = (frame[0], command)
        try:
            await self._write(frame)
            return await asyncio.wait_for(waiter, timeout)
        except TimeoutError as err:
            raise GatewayReadError(
                f"Govee {self.model}: timed out waiting for the "
                f"cmd 0x{command:02x} reply; no state was claimed"
            ) from err
        finally:
            if self._reply_waiter is waiter:
                self._reply_waiter = None
                self._awaited_header = None

    async def _request_valid_bytes(self, frame: bytes, *, command: int) -> bytes:
        reply = await self._request(frame, command=command)
        valid = extract_gateway_reply_valid_bytes(reply, command=command)
        if valid is None:
            raise GatewayReadError(
                f"Govee {self.model}: cmd 0x{command:02x} reply failed "
                "envelope/XOR validation"
            )
        return valid

    async def _enumerate(self, count: int) -> list[GatewaySubDeviceRecord]:
        """Pair-info enumeration (step 2) for an already-read count."""
        if count == 0:
            return []
        collector = GatewayPairInfoCollector()
        loop = asyncio.get_running_loop()
        waiter: asyncio.Future[None] = loop.create_future()
        self._pair_info = collector
        self._pair_info_waiter = waiter
        try:
            await self._write(gateway_pair_info_request())
            await asyncio.wait_for(waiter, GATEWAY_PAIR_INFO_TIMEOUT)
        except TimeoutError as err:
            raise GatewayEnumerationError(
                f"Govee {self.model}: timed out waiting for the pair-info "
                f"reply; no sub-device list was claimed"
            ) from err
        finally:
            if self._pair_info is collector:
                self._pair_info = None
            if self._pair_info_waiter is waiter:
                self._pair_info_waiter = None
        records = collector.records()
        if len(records) != count:
            raise GatewayEnumerationError(
                f"Govee {self.model}: pair-info listed {len(records)} "
                f"sub-devices, count said {count}; no list was claimed"
            )
        return records

    # -- per-sno reads -----------------------------------------------------

    async def _read_info(
        self, record: GatewaySubDeviceRecord
    ) -> tuple[GatewayInfoResult, bytes]:
        """One AA 04 info read: parsed result + exact valid bytes.

        The family trackers consume the exact 17 valid bytes, so both
        are returned together; nothing is ever re-encoded from a
        parsed object back into a frame.
        """
        reply = await self._request(
            gateway_subdevice_info_request(record.sno), command=0x04
        )
        valid = extract_gateway_reply_valid_bytes(reply, command=0x04)
        if valid is None:
            raise GatewayReadError(
                f"Govee {self.model}: info reply sno={record.sno} failed "
                "envelope/XOR validation"
            )
        result = dispatch_gateway_info_reply(
            reply, gateway_model=self.model, device_type=record.device_type
        )
        if result.sno != record.sno:
            raise GatewayReadError(
                f"Govee {self.model}: info reply sno {result.sno} does "
                f"not match requested sno {record.sno}"
            )
        return result, valid

    async def _read_warnings(self, record: GatewaySubDeviceRecord) -> None:
        """Warning-range reads evidenced for this leaf model, if any."""
        sku = record.sku
        if sku is None:
            return
        tracker = self._trackers.get(sku)
        if tracker is None:
            return
        for kind in _WARNING_READS.get(sku, ()):
            try:
                reply = await self._request(
                    build_gateway_warning_request(sku, record.sno, kind),
                    command=0x08,
                )
            except (GatewaySessionError, BleakError) as err:
                _LOGGER.debug(
                    "Gateway %s: warning read sno=%s %s failed: %s",
                    self.address, record.sno, kind, err)
                tracker.remove_warning(record.sno, kind)
                continue
            valid = extract_gateway_reply_valid_bytes(reply, command=0x08)
            # The reply must be for the requested sno AND kind: the
            # tracker keys warnings by the frame's own sno/kind
            # bytes, so an unvalidated reply could overwrite another
            # leaf's range while this leaf's stale range kept
            # publishing.  A mismatched/unparseable reply drops the
            # requested range instead (unknown, not stale).
            warning = (
                parse_warning_range(sku, bytes(valid[:7]), sno=record.sno)
                if valid is not None
                else None
            )
            if warning is None or warning.kind != kind:
                _LOGGER.debug(
                    "Gateway %s: warning reply sno=%s %s failed validation",
                    self.address, record.sno, kind)
                tracker.remove_warning(record.sno, kind)
                continue
            tracker.update_warning_range(bytes(valid[:7]), now=time.monotonic())

    def _merge_info(self, result: GatewayInfoResult, valid: bytes) -> None:
        """Merge one info-read result; trackers take exact valid bytes."""
        now = time.monotonic()
        if result.kind == "h5107_status" and result.h5107_status is not None:
            tracker = self._trackers.setdefault(
                "H5107", gateway_family_tracker("H5107")
            )
            tracker.update_h5107_status_frame(valid, now=now)
            self._unreadable.discard(result.sno)
            self._uninterpreted.pop(result.sno, None)
        elif result.kind == "pool" and result.pool is not None:
            tracker = self._trackers.setdefault(
                result.pool.model, gateway_family_tracker(result.pool.model)
            )
            tracker.update_pool_frame(valid, now=now)
            self._unreadable.discard(result.sno)
            self._uninterpreted.pop(result.sno, None)
        elif result.kind == "leak" and result.leak is not None:
            self._leaks[result.sno] = result.leak
            self._unreadable.discard(result.sno)
            self._uninterpreted.pop(result.sno, None)
        elif result.kind == "h5901_status" and result.h5901_status is not None:
            # Real poll acquisition: stamp its monotonic time.
            self._record_h5901_status(result.sno, result.h5901_status)
        elif result.kind == "uninterpreted":
            # Readable but untraced: any prior interpreted reading
            # for this sno is no longer publishable.  An H5901 reply
            # on a non-H5044 route additionally publishes its
            # uninterpreted diagnostic status (echo + raw hex).
            self._invalidate_sno(result.sno)
            self._unreadable.discard(result.sno)
            self._uninterpreted[result.sno] = (
                result.uninterpreted_reason or "reply layout untraced"
            )
            if result.h5901_status is not None:
                # Diagnostic echo only: no freshness stamp, so it
                # can never authorise a valve open.
                self._h5901[result.sno] = result.h5901_status
                self._h5901_status_at.pop(result.sno, None)

    def _snapshot(self) -> GatewayCoordinatorData:
        self._ensure_state()
        current = self._current_snos()
        return GatewayCoordinatorData(
            sub_devices=tuple(self._sub_devices),
            family_states={
                model: state
                for model, tracker in self._trackers.items()
                if (state := self._filtered_family_state(tracker.state))
                is not None
            },
            leaks={
                sno: reading
                for sno, reading in self._leaks.items()
                if sno in current and sno not in self._unreadable
            },
            uninterpreted_snos=tuple(sorted(
                sno for sno in self._uninterpreted if sno in current
            )),
            unreadable_snos=tuple(sorted(
                sno for sno in self._unreadable if sno in current
            )),
            h5901_statuses={
                sno: status
                for sno, status in self._h5901.items()
                if sno in current and sno not in self._unreadable
            },
            h5151_info=(
                self._snapshot_h5151_info()
                if self.model == "H5151" else None
            ),
            leaf_qualifications={
                record.sno: gateway_leaf_qualification(
                    self.model, record.device_type)
                for record in self._sub_devices
            },
        )

    # -- refresh -----------------------------------------------------------

    async def _async_update_data(self) -> GatewayCoordinatorData:
        async with self._lock:
            try:
                await self._ensure_connected()
            except (BleakError, GatewaySessionError) as err:
                self._invalidate_all()
                raise UpdateFailed(f"Govee {self.model}: {err}") from err
            if self.model == "H5151":
                # Legacy gateway-info acquisition only; no
                # sub-device enumeration is traced for H5151.
                try:
                    await self._read_h5151_info()
                except (GatewaySessionError, BleakError) as err:
                    self._invalidate_all()
                    raise UpdateFailed(
                        f"Govee {self.model}: {err}"
                    ) from err
                return self._snapshot()
            try:
                valid = await self._request_valid_bytes(
                    gateway_subdevice_num_request(), command=0x03
                )
                count = parse_gateway_sub_device_num(valid)
            except (GatewaySessionError, BleakError, ValueError) as err:
                # Gateway itself did not answer: every leaf is
                # unknown, never stale-published as current.
                self._invalidate_all()
                raise UpdateFailed(
                    f"Govee {self.model}: sub-device count read failed: {err}"
                ) from err
            try:
                # Enumerate on every poll, not only when the count
                # changes: a same-count replacement (leaf swapped in
                # the app) is otherwise undetectable and the old
                # leaf's reading would keep publishing under its sno.
                self._sub_devices = await self._enumerate(count)
                self._enumerated = True
                self._prune_to_enumeration()
                await self._read_all_sub_devices()
            except GatewaySessionError as err:
                self._invalidate_all()
                raise UpdateFailed(f"Govee {self.model}: {err}") from err
            except BleakError as err:
                self._enumerated = False
                self._invalidate_all()
                raise UpdateFailed(
                    f"Govee {self.model}: Bluetooth error: {err}"
                ) from err
            return self._snapshot()

    async def _read_h5151_info(self) -> None:
        """Read-only H5151 gateway-info compose (no sync-time write).

        Each field is rebuilt from this poll only: a failed or
        malformed read makes that field unknown, never stale.
        Other fields still publish.  If every read fails the
        gateway did not answer and the poll raises.
        """
        from dataclasses import replace

        info = H5151GatewayInfo()
        failures = 0
        for name, command in H5151_READ_SPECS:
            try:
                reply = await self._request(
                    build_h5151_read_frame(name), command=command
                )
                fragment = parse_h5151_read_reply(name, reply)
            except (GatewaySessionError, BleakError, ValueError) as err:
                failures += 1
                _LOGGER.debug(
                    "Gateway %s: H5151 %s read failed: %s",
                    self.address, name, err)
                continue
            for field_name in (
                "indicator_on", "indicator_raw",
                "software_version_raw_hex", "hardware_version_raw_hex",
                "wifi_software_version_raw_hex",
                "wifi_hardware_version_raw_hex", "wifi_mac_raw_hex",
            ):
                value = getattr(fragment, field_name)
                if value is not None:
                    info = replace(info, **{field_name: value})
        if failures == len(H5151_READ_SPECS):
            raise GatewaySessionError(
                "every H5151 gateway-info read failed; no state "
                "was claimed"
            )
        self._h5151_info = info

    async def _read_all_sub_devices(self) -> None:
        """Info (+warning) reads for every enumerated sub-device.

        A failed read invalidates that sno's prior reading (unknown/
        unavailable until a later success for the same leaf); other
        snos still publish and their timestamps are not refreshed by
        this poll's gateway-level success.  Removed/reassigned leaves
        are pruned first.  Uninterpreted replies (H5901, unknown
        types) are recorded, never parsed into a reading.
        """
        self._prune_to_enumeration()
        for record in self._sub_devices:
            try:
                result, valid = await self._read_info(record)
            except (GatewaySessionError, BleakError) as err:
                _LOGGER.debug(
                    "Gateway %s: info read sno=%s failed: %s",
                    self.address, record.sno, err)
                self._invalidate_sno(record.sno)
                self._unreadable.add(record.sno)
                continue
            self._merge_info(result, valid)
            await self._read_warnings(record)

    async def async_shutdown(self) -> None:
        await super().async_shutdown()
        client, self._client = self._client, None
        if client is not None:
            with suppress(Exception):
                await client.disconnect()
