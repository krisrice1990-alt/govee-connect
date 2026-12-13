"""Live gateway acquisition protocol (pure; no Home Assistant imports).

This is the production-callable side of the gateway work that
``apk_trace_protocol.py`` and ``sensor_family_protocol.py`` only
describe as pure grammar.  Everything here is still offline-decodable
from the supplied APK evidence (Govee Home 7.6.21, read as data):

* Gateway BLE read controllers: ``h5042`` ``Compose4ReadH5109`` /
  ``Controller4SubDeviceInfo4Bind`` (cmd 0x04 [sno]) +
  ``Controller4TemWarning`` (cmd 0x08 [sno, 0]); ``h5043``
  ``Compose4ReadH5107`` / ``Compose4ReadH5310`` (cmd 0x04 [sno],
  warnings cmd 0x08 [sno, 3/4]).  All extend base2light
  ``AbsMustController4Read`` (read pro 0xAA) and run over the shared
  BLE manager transport (service 00010203-...-1910, write
  ...-2b11, notify ...-2b10 — ``transport.py``), which is the same
  transport the live appliance coordinator already uses.
* Enumeration: ``Controller4SubDeviceNum`` (read cmd 0x03, reply
  valid[0] = count, ``parse_gateway_sub_device_num``) and
  ``Controller4SubDevicePairInfo4Bind`` (pro 0xAC subtype 1 payload
  [1]; reassembled valid bytes are ``[count] + count x 20-byte
  records``, ``parse_gateway_pair_info_records``).
* Leak reports: ``H5043LeakageParse`` (EE 34 / AA 04 -> H5058 short,
  EE 32 -> H5058 report-add) and ``H5044LeakageParse`` (EE 34 / EE 32
  / AA 04 -> H5044 sub-leak), dispatched by
  ``parse_gateway_leak_frame``.

What is NOT claimed here (see ``GATEWAY_REMAINING_GAPS``):

* The gateway's advertised BLE name is unproven, so there is no
  advertisement-based discovery: a gateway entry is created manually
  (BLE address + model H5042/H5043/H5044) and validated by connecting
  and enumerating.  A wrong address/model fails setup; nothing is
  claimed from a name.
* No session/auth step is evidenced in the APK for these controllers
  (plain ``AbsMustController4Read`` reads).  If a gateway required
  pairing/encryption, the read fails and the coordinator reports
  not-ready instead of silently succeeding.  No token/B1/B2 flow is
  attempted: that is plug evidence, not gateway evidence.
* The 0xAC pair-info reply framing is not APK-traced beyond the
  reassembled layout the parser consumes.  ``GatewayPairInfoCollector``
  therefore accepts 0xAC-pro frames in arrival order and stops at the
  count-derived length (``1 + 20 * count`` from the first chunk's
  count byte); that termination rule is derived from the traced
  parser layout, and a capture must still confirm the continuation
  framing.  A collector that never completes is an enumeration
  failure, never a partial sub-device list.
* The binding-flow reads are the only evidenced reads.  Whether
  repeating them as a steady-state poll is safe on a real gateway is
  unproven on hardware; the coordinator polls them and reports a
  failed poll as unknown rather than inventing data.
* H5901 (sub-device type 5): the gateway status read (AA 04 [sno])
  is evidenced, but the mapping from its reply to the traced
  ``H5901IotStatus`` raw layout is not, so the coordinator sends the
  read, keeps the reply uninterpreted, and creates no H5901 entities.
  The valve builder is never called from any live path.  The exact
  fail-safe proof checklist and the layout-check verdict live in
  ``gateway_blocked.py`` (``H5901_FAIL_SAFE_PROOF``,
  ``h5901_gateway_reply_layout_check``).

No write with pro 0x33 is ever produced by this module or by the
gateway coordinator: the factory-flag write, the leak-volume write,
the H5310 close-warn write and the H5901 valve write exist only as
pure builders and are deliberately never sent.
"""

from __future__ import annotations

from dataclasses import dataclass

from .apk_trace_protocol import (
    SUB_DEVICE_TYPE_SKUS,
    GatewaySubDeviceRecord,
    LeakSubReading,
    build_gateway_pair_info_request,
    build_gateway_sub_device_num_read,
    parse_gateway_leak_frame,
    parse_gateway_pair_info_records,
)
from .gateway_blocked import h5901_gateway_reply_layout_check
from .sensor_family_protocol import (
    FamilySensorState,
    FamilySensorTracker,
    H5107StatusFrame,
    PoolSubDevice,
    build_gateway_subdevice_info_request,
    build_gateway_warning_request,
    extract_gateway_reply_valid_bytes,
    parse_h5107_status_frame,
    parse_pool_subdevice_frame,
)

__all__ = [
    "GATEWAY_MODELS",
    "GATEWAY_MODEL_FAMILIES",
    "GATEWAY_BLOCKED_MODELS",
    "GATEWAY_MEDIATED_LIVE_MODELS",
    "GATEWAY_REMAINING_GAPS",
    "GatewaySessionError",
    "GatewayEnumerationError",
    "GatewayReadError",
    "GatewayPairInfoCollector",
    "GatewayInfoResult",
    "dispatch_gateway_info_reply",
    "gateway_leak_family_for",
    "is_gateway_model",
    "gateway_subdevice_info_request",
    "gateway_subdevice_num_request",
    "gateway_pair_info_request",
    "GatewayLeakDescriptor",
    "gateway_leak_descriptors",
    "gateway_leak_value",
]

# Gateways with evidenced BLE read controllers (h5042/h5043 packages,
# needBle=true, shared base2light transport).  H5040/H5041/R5044/H5151
# have no traced sub-device info-read controller and stay blocked.
GATEWAY_MODELS: frozenset[str] = frozenset({"H5042", "H5043", "H5044"})

# Leak-report dispatch family per gateway (parse_gateway_leak_frame).
# H5042 has no traced leak family: leak replies from an H5042 gateway
# are refused as uninterpreted rather than guessed as h5043/h5044.
GATEWAY_MODEL_FAMILIES: dict[str, str | None] = {
    "H5042": None,
    "H5043": "h5043",
    "H5044": "h5044",
}

# Gateway models that stay blocked, with the exact missing evidence
# (mirrors SOURCE_ONLY_BOUNDARIES in sensor_family_protocol.py).
GATEWAY_BLOCKED_MODELS: frozenset[str] = frozenset(
    {"H5040", "H5041", "R5044", "H5151"}
)

# Leaf models whose live acquisition runs through a gateway entry
# (H5107 status/warning also has its own advertisement path; the
# gateway adds the status/warning frames, not the advertisement).
GATEWAY_MEDIATED_LIVE_MODELS: frozenset[str] = frozenset(
    {"H5058", "H5059", "H5830", "H5109", "H5310"}
)

# Sub-device type -> leaf model for the info-read dispatch below.
# 241 = H5107, 1 = H5109, 8 = H5310, 12/13 = H5058, 2 = H5059,
# 4 = H5830, 5 = H5901 (read-only, uninterpreted), 3/6/7 = H5112 /
# R5112 / H5220 (advertisement sensors, no gateway info-read evidence).
_INFO_READ_TYPES: dict[int, str] = {
    241: "H5107",
    1: "H5109",
    8: "H5310",
    12: "H5058",
    13: "H5058",
    2: "H5059",
    4: "H5830",
    5: "H5901",
}

# Local safety bound on the pair-info record count.  This is a local
# guard against a corrupt count byte, not a protocol value: the APK
# parser itself drops truncated trailing records.
_MAX_PAIR_INFO_RECORDS = 64


class GatewaySessionError(ValueError):
    """Gateway BLE session/read failure; no state was claimed."""


class GatewayEnumerationError(GatewaySessionError):
    """Sub-device enumeration did not complete; no sno is trusted."""


class GatewayReadError(GatewaySessionError):
    """One sub-device info/warning read failed or did not validate."""


@dataclass(frozen=True, slots=True)
class GatewayRemainingGap:
    """What is still unproven for a gateway model after this batch."""

    model: str
    evidenced: str
    missing: str
    capture_needed: str


GATEWAY_REMAINING_GAPS: dict[str, GatewayRemainingGap] = {
    "H5042": GatewayRemainingGap(
        "H5042",
        "Live gateway entry (manual BLE address + model): GATT session "
        "over the shared base2light UUIDs, sub-device enumeration "
        "(cmd 0x03 count + 0xAC pair info), per-sno info reads "
        "(cmd 0x04) and warning reads (cmd 0x08) for bound H5107 / "
        "H5109 / H5310 / leak sub-devices, with entities.",
        "Advertised BLE name/identity; confirmation of the 0xAC "
        "pair-info continuation framing; proof the binding-flow reads "
        "are safe as a steady-state poll; any session/auth requirement "
        "beyond the plain AbsMustController4Read reads; the leak-report "
        "dispatch family for this gateway (no traced H5042 leak "
        "parser); H5901 reply-layout mapping.",
        "Gateway BLE capture outside binding: advertisement, GATT "
        "UUIDs actually used, sub-device list + info/warning replies, "
        "firmware; plus a leak-trip capture if a leak leaf is bound.",
    ),
    "H5043": GatewayRemainingGap(
        "H5043",
        "Live gateway entry (manual BLE address + model): GATT session "
        "over the shared base2light UUIDs, sub-device enumeration "
        "(cmd 0x03 count + 0xAC pair info), per-sno info reads "
        "(cmd 0x04) and warning reads (cmd 0x08) for bound H5107 / "
        "H5310 / H5058 sub-devices, with entities.",
        "Advertised BLE name/identity; confirmation of the 0xAC "
        "pair-info continuation framing; proof the binding-flow reads "
        "are safe as a steady-state poll; any session/auth requirement "
        "beyond the plain AbsMustController4Read reads; H5901 "
        "reply-layout mapping.",
        "As H5042, on an H5043 with H5107/H5310/H5058 bound.",
    ),
    "H5044": GatewayRemainingGap(
        "H5044",
        "Live gateway entry (manual BLE address + model): GATT session "
        "over the shared base2light UUIDs, sub-device enumeration "
        "(cmd 0x03 count + 0xAC pair info), per-sno info reads "
        "(cmd 0x04) for bound H5059 / H5830 / H5901 sub-devices, with "
        "leak entities for H5059/H5830.",
        "Advertised BLE name/identity; confirmation of the 0xAC "
        "pair-info continuation framing; proof the binding-flow reads "
        "are safe as a steady-state poll; any session/auth requirement "
        "beyond the plain AbsMustController4Read reads; H5901 "
        "reply-layout mapping and fail-safe valve behaviour proof.",
        "As H5042, on an H5044 with H5059/H5830 bound.",
    ),
}


def is_gateway_model(model: str) -> bool:
    """Return whether *model* has a live gateway entry in this batch."""
    return model.strip().upper() in GATEWAY_MODELS


def gateway_leak_family_for(model: str) -> str | None:
    """Leak-report dispatch family for a gateway model, or None.

    None means no traced leak family exists for that gateway: leak
    frames from it must be refused as uninterpreted, never guessed.
    """
    return GATEWAY_MODEL_FAMILIES.get(model.strip().upper())


def gateway_subdevice_num_request() -> bytes:
    """Evidenced enumeration step 1: read cmd 0x03."""
    return build_gateway_sub_device_num_read()


def gateway_pair_info_request() -> bytes:
    """Evidenced enumeration step 2: pro 0xAC subtype 1 payload [1]."""
    return build_gateway_pair_info_request()


def gateway_subdevice_info_request(sno: int) -> bytes:
    """Evidenced per-sno info read: read cmd 0x04, payload [sno]."""
    return build_gateway_subdevice_info_request(sno)


class GatewayPairInfoCollector:
    """Collect a 0xAC pair-info reply into reassembled valid bytes.

    Each 20-byte notification with pro 0xAC contributes its 17 valid
    bytes (frame[2:19]) in arrival order.  The first chunk's byte 0 is
    the record count, so the transfer is complete once ``1 + 20 *
    count`` valid bytes have arrived; a count of 0 completes with no
    records.  Frames with another pro, short frames, or a count above
    the local safety bound are refused.  The collector never invents
    a terminator: an incomplete transfer is an enumeration failure.
    """

    def __init__(self) -> None:
        self._chunks = bytearray()
        self._expected: int | None = None

    def feed(self, frame: bytes) -> bool:
        """Add one notification frame; return True when complete."""
        if len(frame) != 20 or frame[0] != 0xAC:
            raise GatewayEnumerationError(
                "pair-info reply frame must be 20 bytes with pro 0xAC"
            )
        if self._expected is not None and len(self._chunks) >= self._expected:
            raise GatewayEnumerationError(
                "pair-info reply continued after completion"
            )
        self._chunks.extend(frame[2:19])
        if self._expected is None:
            if not self._chunks:
                raise GatewayEnumerationError("empty pair-info reply")
            count = self._chunks[0]
            if count > _MAX_PAIR_INFO_RECORDS:
                raise GatewayEnumerationError(
                    f"pair-info record count {count} exceeds the local "
                    f"safety bound {_MAX_PAIR_INFO_RECORDS}"
                )
            self._expected = 1 + 20 * count
        return len(self._chunks) >= self._expected

    @property
    def complete(self) -> bool:
        return self._expected is not None and len(self._chunks) >= self._expected

    @property
    def expected_bytes(self) -> int | None:
        return self._expected

    def records(self) -> list[GatewaySubDeviceRecord]:
        """Parse the reassembled valid bytes; refuses if incomplete."""
        if not self.complete:
            raise GatewayEnumerationError(
                "pair-info reply is incomplete; no sub-device list"
            )
        return parse_gateway_pair_info_records(bytes(self._chunks[: self._expected]))


@dataclass(frozen=True, slots=True)
class GatewayInfoResult:
    """Outcome of dispatching one AA 04 info-read reply."""

    sno: int
    device_type: int
    sku: str | None
    kind: str  # "h5107_status" | "pool" | "leak" | "uninterpreted"
    h5107_status: H5107StatusFrame | None = None
    pool: PoolSubDevice | None = None
    leak: LeakSubReading | None = None
    # Raw valid bytes when the reply layout is not traced for this
    # sub-device type (H5901, H5112/R5112/H5220, unknown types):
    # retained as evidence of a response, never parsed into a reading.
    raw_valid_bytes: bytes | None = None
    uninterpreted_reason: str | None = None


def dispatch_gateway_info_reply(
    frame: bytes, *, gateway_model: str, device_type: int
) -> GatewayInfoResult:
    """Dispatch one 20-byte AA 04 info-read reply by sub-device type.

    Raises :class:`GatewayReadError` when the envelope does not
    validate (length, read pro, command, XOR checksum) or the parser
    for the claimed type rejects the bytes.  Unknown or
    uninterpreted types return ``kind="uninterpreted"`` with the raw
    valid bytes instead of raising: a response happened, but no
    reading may be claimed from it.
    """
    if len(frame) != 20 or frame[0] != 0xAA or frame[1] != 0x04:
        raise GatewayReadError(
            "info-read reply must be a 20-byte AA 04 frame"
        )
    valid = extract_gateway_reply_valid_bytes(frame, command=0x04)
    if valid is None:
        raise GatewayReadError("info-read reply failed XOR validation")
    model = gateway_model.strip().upper()
    sku = _INFO_READ_TYPES.get(device_type) or SUB_DEVICE_TYPE_SKUS.get(device_type)
    sno = valid[0]
    if device_type == 241:
        status = parse_h5107_status_frame(valid)
        if status is None:
            raise GatewayReadError("H5107 status frame did not parse")
        return GatewayInfoResult(sno, device_type, sku, "h5107_status",
                                 h5107_status=status)
    if device_type in (1, 8):
        pool = parse_pool_subdevice_frame(valid)
        if pool is None:
            raise GatewayReadError("pool frame did not parse")
        return GatewayInfoResult(sno, device_type, sku, "pool", pool=pool)
    family = gateway_leak_family_for(model)
    if device_type in (12, 13, 2, 4) and family is not None:
        try:
            leak = parse_gateway_leak_frame(frame, gateway_family=family)
        except ValueError as err:
            raise GatewayReadError(f"leak frame did not parse: {err}") from err
        if leak is None:
            raise GatewayReadError("leak frame was not a reading")
        return GatewayInfoResult(sno, device_type, sku, "leak", leak=leak)
    if device_type in (12, 13, 2, 4):
        return GatewayInfoResult(
            sno, device_type, sku, "uninterpreted", raw_valid_bytes=valid,
            uninterpreted_reason=(
                f"no traced leak-report family for gateway {model}; "
                "reply kept uninterpreted"
            ),
        )
    if device_type == 5:
        # The layout check proves the traced H5901IotStatus parser
        # must not be applied to gateway valid bytes (sno lives at
        # raw[2] there, at valid[0] here); the reply stays
        # uninterpreted and no valve is operated.  See
        # gateway_blocked.py for the full fail-safe checklist.
        check = h5901_gateway_reply_layout_check(valid)
        return GatewayInfoResult(
            sno, device_type, sku, "uninterpreted", raw_valid_bytes=valid,
            uninterpreted_reason=(
                "H5901 gateway status reply layout vs the traced "
                "H5901IotStatus raw layout is unproven; reply kept "
                f"uninterpreted and no valve is operated ({check.reason})"
            ),
        )
    return GatewayInfoResult(
        sno, device_type, sku, "uninterpreted", raw_valid_bytes=valid,
        uninterpreted_reason=(
            f"sub-device type {device_type} has no traced gateway "
            "info-read layout; reply kept uninterpreted"
        ),
    )


# ---------------------------------------------------------------------------
# Leak entity descriptors (pure; gateway_coordinator / sensor /
# binary_sensor are thin HA wrappers over these).
#
# A descriptor exists only when its field was actually received, so
# entities appear from real gateway readings, never speculatively.
# The leak binary value is the probe-contact evidence: any of the
# up/mid/down contacts wet (type 13 / H5044 layout).  ``leak_status``
# is a separate status code exposed as a raw diagnostic sensor, not
# the binary: its wet/dry coding is not traced beyond the parsers.
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GatewayLeakDescriptor:
    platform: str  # "sensor" or "binary_sensor"
    unique_suffix: str
    name: str
    # Path into LeakSubReading, e.g. ("battery_percent",).
    value_key: tuple[str, ...]
    device_class: str | None = None
    unit: str | None = None
    diagnostic: bool = False
    measurement: bool = False


def _leak_sensor(suffix, name, key, device_class=None, unit=None,
                 diagnostic=False, measurement=False):
    return GatewayLeakDescriptor(
        "sensor", suffix, name, key, device_class, unit, diagnostic, measurement
    )


def _leak_binary(suffix, name, key, device_class=None, diagnostic=False):
    return GatewayLeakDescriptor(
        "binary_sensor", suffix, name, key, device_class, None, diagnostic, False
    )


def gateway_leak_descriptors(
    reading: LeakSubReading | None,
) -> tuple[GatewayLeakDescriptor, ...]:
    """Descriptors for one received leak sub-device reading."""
    if reading is None:
        return ()
    label = f"Leak {reading.sno}"
    out: list[GatewayLeakDescriptor] = [
        _leak_binary(f"leak_{reading.sno}_leak", f"{label} Leak",
                     ("leak_detected",), "moisture"),
        _leak_sensor(f"leak_{reading.sno}_battery", f"{label} Battery",
                     ("battery_percent",), "battery", "%", measurement=True),
        _leak_sensor(f"leak_{reading.sno}_signal", f"{label} Signal",
                     ("signal",), diagnostic=True),
        _leak_binary(f"leak_{reading.sno}_online", f"{label} Online",
                     ("online",), "connectivity", diagnostic=True),
        _leak_binary(f"leak_{reading.sno}_low_battery",
                     f"{label} Low Battery", ("is_low_battery",),
                     "battery", diagnostic=True),
        _leak_sensor(f"leak_{reading.sno}_leak_status",
                     f"{label} Leak Status (raw)", ("leak_status",),
                     diagnostic=True),
        _leak_sensor(f"leak_{reading.sno}_mute_level",
                     f"{label} Mute Level", ("mute_level",), diagnostic=True),
    ]
    if reading.leak_time_seconds is not None:
        out.append(_leak_sensor(
            f"leak_{reading.sno}_leak_time_seconds",
            f"{label} Leak Time (seconds)", ("leak_time_seconds",),
            diagnostic=True))
    if reading.soft_version is not None:
        out.append(_leak_sensor(
            f"leak_{reading.sno}_software_version",
            f"{label} Software Version", ("soft_version",), diagnostic=True))
    if reading.hard_version is not None:
        out.append(_leak_sensor(
            f"leak_{reading.sno}_hardware_version",
            f"{label} Hardware Version", ("hard_version",), diagnostic=True))
    if reading.gateway_warning is not None:
        out.append(_leak_binary(
            f"leak_{reading.sno}_gateway_warning",
            f"{label} Gateway Warning", ("gateway_warning",),
            "problem", diagnostic=True))
    if reading.leak_mode is not None:
        out.append(_leak_sensor(
            f"leak_{reading.sno}_leak_mode", f"{label} Leak Mode",
            ("leak_mode",), diagnostic=True))
    return tuple(out)


def gateway_leak_value(
    reading: LeakSubReading | None, value_key: tuple[str, ...]
):
    """Value for a leak descriptor key, or None when absent/unknown."""
    if reading is None or not value_key:
        return None
    if value_key == ("leak_detected",):
        return reading.up_leak or reading.mid_leak or reading.down_leak
    return getattr(reading, value_key[0], None)


# ---------------------------------------------------------------------------
# Per-leaf FamilySensorTracker helpers for the gateway coordinator.
# One tracker per leaf model: H5107 status frames, H5109/H5310 pool
# frames and their warning ranges merge into the same FamilySensorState
# shape the passive coordinator already publishes, so sensor.py /
# binary_sensor.py reuse the existing family descriptors.
# ---------------------------------------------------------------------------


def gateway_family_tracker(model: str) -> FamilySensorTracker:
    """A FamilySensorTracker owned by one gateway leaf model."""
    return FamilySensorTracker(model.strip().upper())


def gateway_family_state(
    tracker: FamilySensorTracker | None,
) -> FamilySensorState | None:
    """The tracker's merged state, or None when nothing arrived."""
    return tracker.state if tracker is not None else None
