"""Live BLE coordinator for Govee gateways H5042/H5043/H5044.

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

Reads only.  The coordinator never writes a pro 0x33 frame: the
factory-flag write, leak-volume write, H5310 close-warn write and
H5901 valve write are never sent (``_write`` refuses any 0x33 frame
as defence in depth, and the fake-client tests assert no 0x33 frame
was ever written).  No session/auth step is attempted: none is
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
    GatewayEnumerationError,
    GatewayInfoResult,
    H5901GatewayStatus,
    GatewayPairInfoCollector,
    GatewayReadError,
    GatewaySessionError,
    GATEWAY_LEAK_FAMILY_TYPES,
    dispatch_gateway_info_reply,
    gateway_family_tracker,
    gateway_leak_family_for,
    gateway_pair_info_request,
    gateway_subdevice_info_request,
    gateway_subdevice_num_request,
    is_gateway_model,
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
    # sno -> H5901 diagnostic status (reply received, uninterpreted;
    # sno/type echo + raw hex only, valve state unknown).
    h5901_statuses: dict[int, H5901GatewayStatus] = field(default_factory=dict)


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

    async def async_h5901_valve(self, *args: object, **kwargs: object) -> None:
        """Refuse valve operation through a gateway (batch C).

        No sno-addressed gateway valve-write controller is traced
        in the supplied evidence and the traced direct-BLE valve
        frame carries no sno, so routing it through this gateway
        would be invented protocol.  The guarded experimental
        direct-BLE controller lives in h5901_valve.py; no live
        direct session supplies it yet (H5901 identity/GATT and
        read-reply layouts are untraced).
        """
        raise GatewaySessionError(
            "H5901 valve operation through a gateway is refused: "
            "no sno-addressed gateway valve-write frame is traced "
            "in the supplied evidence; the traced valve frame is "
            "direct-BLE only (see h5901_valve.py, experimental, "
            "explicit opt-in, valve state unknown)"
        )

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
            ("_h5901", dict),
        ):
            if not hasattr(self, name):
                setattr(self, name, factory())

    def _current_snos(self) -> set[int]:
        return {record.sno for record in self._sub_devices}

    def _invalidate_sno(self, sno: int) -> None:
        """Drop every published reading for one sno (unknown now)."""
        self._ensure_state()
        self._leaks.pop(sno, None)
        self._uninterpreted.pop(sno, None)
        self._h5901.pop(sno, None)
        for tracker in self._trackers.values():
            tracker.remove_sno(sno)

    def _invalidate_all(self) -> None:
        """Gateway-level failure: every leaf becomes unknown."""
        self._ensure_state()
        for sno in list(self._current_snos() | set(self._leaks)
                        | set(self._uninterpreted)):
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
        if self._client.services.get_characteristic(WRITE_UUID) is None:
            raise GatewaySessionError(
                f"Govee {self.model} has no APK control characteristic"
            )
        if self._client.services.get_characteristic(READ_UUID) is not None:
            await self._client.start_notify(READ_UUID, self._notify)
        _LOGGER.debug("Gateway %s connected (model %s)", self.address, self.model)

    async def _write(self, frame: bytes) -> None:
        """Write one evidenced read frame; 0x33 writes are refused.

        Defence in depth: this coordinator only ever sends read
        frames (pro 0xAA / 0xAC).  Any write-pro frame is a bug, not
        a gateway operation, and must fail loudly instead of reaching
        the device.
        """
        assert self._client is not None
        if len(frame) != 20 or frame[0] == 0x33:
            raise GatewaySessionError(
                "gateway coordinator refuses to send a write frame; "
                "only evidenced read frames are sent"
            )
        _LOGGER.debug("Gateway tx %s: %s", self.address, frame.hex())
        await self._client.write_gatt_char(WRITE_UUID, frame, response=False)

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
        elif result.kind == "uninterpreted":
            # Readable but untraced: any prior interpreted reading
            # for this sno is no longer publishable.  An H5901 reply
            # additionally publishes its diagnostic status (echo +
            # raw hex only; no field is interpreted).
            self._invalidate_sno(result.sno)
            self._unreadable.discard(result.sno)
            self._uninterpreted[result.sno] = (
                result.uninterpreted_reason or "reply layout untraced"
            )
            if result.h5901_status is not None:
                self._h5901[result.sno] = result.h5901_status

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
        )

    # -- refresh -----------------------------------------------------------

    async def _async_update_data(self) -> GatewayCoordinatorData:
        async with self._lock:
            try:
                await self._ensure_connected()
            except (BleakError, GatewaySessionError) as err:
                self._invalidate_all()
                raise UpdateFailed(f"Govee {self.model}: {err}") from err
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
