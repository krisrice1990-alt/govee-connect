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
* The 0xAC pair-info reply assembler implements the APK-evidenced
  multi-reply framing (review N2): the start frame satisfies
  ``Controller4SubDevicePairInfo4Bind.isSameController`` (pro 0xAC,
  index 0, command byte 5, subtype byte 6), packet metadata sits at
  bytes 2-6, initial data starts at offset 7, continuations carry
  data from offset 2 with increasing indices, and the terminal frame
  has index 0xFF with the start header's final-length field giving
  its data length (the structured family ``SingleReadMultiReplyComm``
  corroborates this shape).  Anything outside that shape — bad
  checksum, wrong command/subtype, unknown metadata, out-of-order or
  duplicate index, length/count mismatch, truncated terminal — is
  rejected, never published as a partial sub-device list.  This is
  still not hardware proof: no real gateway capture has confirmed
  the framing, the byte-3 metadata field, or a single-packet
  transfer, so those stay capture-needed gaps and unknown variants
  are refused rather than guessed.
* The binding-flow reads are the only evidenced reads.  Whether
  repeating them as a steady-state poll is safe on a real gateway is
  unproven on hardware; the coordinator polls them and reports a
  failed poll as unknown rather than inventing data.
* H5901 (sub-device type 5): the gateway status read (AA 04 [sno])
  is evidenced, but the mapping from its reply to the traced
  ``H5901IotStatus`` raw layout is not, so the coordinator sends the
  read and publishes only a diagnostic "reply received,
  uninterpreted" status (sno/type echo + raw hex; no online,
  battery, signal or valve-state field is claimed).  No valve
  write is ever routed through a gateway: no sno-addressed gateway
  valve-write controller is traced, and the traced direct-BLE
  valve frame carries no sno (see ``h5901_valve.py`` for the
  guarded, experimental direct-BLE controller, which no live
  session supplies yet).  The exact fail-safe proof checklist and
  the layout-check verdict live in ``gateway_blocked.py``
  (``H5901_FAIL_SAFE_PROOF``, ``h5901_gateway_reply_layout_check``).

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
    "H5901GatewayStatus",
    "parse_h5901_gateway_status",
    "dispatch_gateway_info_reply",
    "gateway_leak_family_for",
    "GATEWAY_LEAK_FAMILY_TYPES",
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

# Sub-device types each traced leak-report parser actually covers:
# h5043 = H5058 types 12/13 (H5043LeakageParse), h5044 = H5059
# type 2 / H5830 type 4 (H5044LeakageParse).  A leak leaf of any
# other type bound to that gateway has no traced reply layout for
# that gateway and must stay uninterpreted -- feeding it to the
# other family's parser would publish fields at the wrong offsets.
GATEWAY_LEAK_FAMILY_TYPES: dict[str, frozenset[int]] = {
    "h5043": frozenset({12, 13}),
    "h5044": frozenset({2, 4}),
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
        "Advertised BLE name/identity; hardware-capture "
        "confirmation of the APK-shaped 0xAC pair-info framing "
        "(incl. the byte-3 metadata field and any single-packet "
        "form, both refused as unknown until traced); proof the "
        "binding-flow reads "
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
        "Advertised BLE name/identity; hardware-capture "
        "confirmation of the APK-shaped 0xAC pair-info framing "
        "(incl. the byte-3 metadata field and any single-packet "
        "form, both refused as unknown until traced); proof the "
        "binding-flow reads "
        "are safe as a steady-state poll; any session/auth requirement "
        "beyond the plain AbsMustController4Read reads; H5901 "
        "reply-layout mapping; the H5058 type-12 raw leak_status "
        "wet/dry mapping (moisture is unknown/omitted for type 12 "
        "until traced; only the raw status diagnostic is shown).",
        "As H5042, on an H5043 with H5107/H5310/H5058 bound; plus "
        "a type-12 H5058 dry/wet trip capture labelling leak_status.",
    ),
    "H5044": GatewayRemainingGap(
        "H5044",
        "Live gateway entry (manual BLE address + model): GATT session "
        "over the shared base2light UUIDs, sub-device enumeration "
        "(cmd 0x03 count + 0xAC pair info), per-sno info reads "
        "(cmd 0x04) for bound H5059 / H5830 / H5901 sub-devices, with "
        "leak entities for H5059/H5830.",
        "Advertised BLE name/identity; hardware-capture "
        "confirmation of the APK-shaped 0xAC pair-info framing "
        "(incl. the byte-3 metadata field and any single-packet "
        "form, both refused as unknown until traced); proof the "
        "binding-flow reads "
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
    """Reassemble a 0xAC pair-info multi-reply into valid bytes.

    APK-evidenced framing (Govee Home 7.6.21, review N2):

    * Start frame: ``[0xAC, 0x00, packet_count, 0x00, final_length,
      command, subtype, data...]`` — pro 0xAC and index 0 with the
      command at byte 5 and subtype at byte 6 is exactly
      ``Controller4SubDevicePairInfo4Bind.isSameController``; for
      this controller command is 1 and subtype is 0.  Packet
      metadata occupies bytes 2-6 and the first 12 data bytes sit
      at ``frame[7:19]``.
    * Continuation frames: ``[0xAC, index, data...]`` with index
      counting up from 1 and 17 data bytes at ``frame[2:19]``.
    * Terminal frame: ``[0xAC, 0xFF, data...]`` carrying
      ``final_length`` data bytes at ``frame[2:2+final_length]``
      (zero padding after them).  It is the ``packet_count``-th
      frame, so a two-packet transfer is start + terminal.
    * Every frame is 20 bytes with the XOR of bytes 0..18 at
      byte 19.

    The reassembled body is ``[count] + count x 20-byte records``
    and its length must match the header-derived total
    (``12 + 17 * (packet_count - 2) + final_length``) exactly.
    Loss, reorder, duplication, a bad checksum, a wrong
    command/subtype, unknown metadata (nonzero byte 3, a
    single-packet transfer, an out-of-range final length) or a
    count/length mismatch raises :class:`GatewayEnumerationError`:
    a partial or guessed sub-device list is never published.  A
    real enumeration always has at least one record (21 body
    bytes), so a genuine transfer needs at least two packets; the
    coordinator does not request pair info for a zero count.
    """

    _START_DATA = 12        # frame[7:19]
    _CONTINUATION_DATA = 17  # frame[2:19]
    _COMMAND = 1
    _SUBTYPE = 0

    def __init__(self) -> None:
        self._chunks = bytearray()
        self._expected: int | None = None
        self._packet_count: int | None = None
        self._final_length: int | None = None
        self._frames_seen = 0
        self._complete = False

    @staticmethod
    def _check_envelope(frame: bytes) -> None:
        if len(frame) != 20 or frame[0] != 0xAC:
            raise GatewayEnumerationError(
                "pair-info reply frame must be 20 bytes with pro 0xAC"
            )
        checksum = 0
        for byte in frame[:19]:
            checksum ^= byte
        if checksum != frame[19]:
            raise GatewayEnumerationError(
                "pair-info reply frame failed XOR validation"
            )

    def feed(self, frame: bytes) -> bool:
        """Add one notification frame; return True when complete."""
        self._check_envelope(frame)
        if self._complete:
            raise GatewayEnumerationError(
                "pair-info reply continued after completion"
            )
        if self._frames_seen == 0:
            return self._feed_start(frame)
        return self._feed_continuation(frame)

    def _feed_start(self, frame: bytes) -> bool:
        if frame[1] != 0:
            raise GatewayEnumerationError(
                "pair-info reply must start at index 0, got "
                f"index {frame[1]}"
            )
        if frame[5] != self._COMMAND or frame[6] != self._SUBTYPE:
            raise GatewayEnumerationError(
                "pair-info start header command/subtype "
                f"{frame[5]}/{frame[6]} does not correlate with the "
                f"pair-info controller ({self._COMMAND}/{self._SUBTYPE})"
            )
        packet_count, unknown, final_length = frame[2], frame[3], frame[4]
        if unknown != 0:
            raise GatewayEnumerationError(
                "pair-info start header carries unknown metadata "
                f"byte3={unknown}; refusing to guess its meaning"
            )
        if packet_count < 2:
            raise GatewayEnumerationError(
                f"pair-info packet count {packet_count} is not a "
                "traced multi-reply transfer (a single-packet form "
                "is not evidenced)"
            )
        if not 1 <= final_length <= self._CONTINUATION_DATA:
            raise GatewayEnumerationError(
                f"pair-info final length {final_length} is outside "
                f"1..{self._CONTINUATION_DATA}"
            )
        total = (
            self._START_DATA
            + self._CONTINUATION_DATA * (packet_count - 2)
            + final_length
        )
        if total > 1 + 20 * _MAX_PAIR_INFO_RECORDS:
            raise GatewayEnumerationError(
                f"pair-info transfer of {total} bytes exceeds the "
                f"local safety bound for {_MAX_PAIR_INFO_RECORDS} records"
            )
        data = frame[7:19]
        count = data[0]
        if count > _MAX_PAIR_INFO_RECORDS:
            raise GatewayEnumerationError(
                f"pair-info record count {count} exceeds the local "
                f"safety bound {_MAX_PAIR_INFO_RECORDS}"
            )
        if 1 + 20 * count != total:
            raise GatewayEnumerationError(
                f"pair-info header implies {total} reassembled bytes "
                f"but the record count {count} implies "
                f"{1 + 20 * count}; refusing a mismatched transfer"
            )
        self._packet_count = packet_count
        self._final_length = final_length
        self._expected = total
        self._chunks.extend(data)
        self._frames_seen = 1
        return False

    def _feed_continuation(self, frame: bytes) -> bool:
        assert self._packet_count is not None
        assert self._final_length is not None
        is_terminal = self._frames_seen == self._packet_count - 1
        if is_terminal:
            if frame[1] != 0xFF:
                raise GatewayEnumerationError(
                    "pair-info terminal frame must carry index 0xFF, "
                    f"got index {frame[1]} (lost or reordered frame?)"
                )
            data = frame[2 : 2 + self._final_length]
            if any(frame[2 + self._final_length : 19]):
                raise GatewayEnumerationError(
                    "pair-info terminal frame has nonzero padding "
                    "after its final-length data"
                )
        else:
            if frame[1] != self._frames_seen:
                raise GatewayEnumerationError(
                    f"pair-info continuation index {frame[1]} is out "
                    f"of order (expected {self._frames_seen}); lost, "
                    "reordered or duplicate frame"
                )
            data = frame[2:19]
        self._chunks.extend(data)
        self._frames_seen += 1
        if is_terminal:
            if len(self._chunks) != self._expected:
                raise GatewayEnumerationError(
                    "pair-info reassembled length does not match "
                    "the start header"
                )
            self._complete = True
        return self._complete

    @property
    def complete(self) -> bool:
        return self._complete

    @property
    def expected_bytes(self) -> int | None:
        """Header-derived reassembled body length, once started."""
        return self._expected

    def records(self) -> list[GatewaySubDeviceRecord]:
        """Parse the reassembled valid bytes; refuses if incomplete."""
        if not self._complete or self._expected is None:
            raise GatewayEnumerationError(
                "pair-info reply is incomplete; no sub-device list"
            )
        records = parse_gateway_pair_info_records(bytes(self._chunks))
        snos = [record.sno for record in records]
        if len(set(snos)) != len(snos):
            raise GatewayEnumerationError(
                "pair-info enumeration lists a duplicate sno; "
                "no sub-device list was claimed"
            )
        if len(records) * 20 + 1 != self._expected:
            raise GatewayEnumerationError(
                "pair-info records do not fill the reassembled body"
            )
        return records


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
    h5901_status: "H5901GatewayStatus | None" = None


@dataclass(frozen=True, slots=True)
class H5901GatewayStatus:
    """Interpretable part of an H5901 gateway AA 04 status reply.

    Only the shared gateway convention is interpretable: sno at
    valid[0] and device type 5 at valid[1].  Every other byte is
    retained as raw hex evidence; online/battery/signal/valve
    state are unknown (the traced H5901IotStatus layout must not
    be applied -- see gateway_blocked.h5901_gateway_reply_layout_check).
    """

    sno: int
    device_type: int
    raw_valid_hex: str
    interpretation: str = "uninterpreted"
    valve_state: None = None


def parse_h5901_gateway_status(valid: bytes) -> H5901GatewayStatus:
    """Parse the interpretable echo of an H5901 gateway reply."""
    check = h5901_gateway_reply_layout_check(valid)
    if valid[1] != 5:
        raise GatewayReadError(
            f"H5901 gateway status reply type {valid[1]} is not 5"
        )
    return H5901GatewayStatus(
        sno=check.sno_echo,
        device_type=valid[1],
        raw_valid_hex=valid.hex(),
    )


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
    # Every traced gateway AA 04 reply puts sno at valid[0] and the
    # sub-device type at valid[1].  A reply whose type byte does not
    # match the enumerated leaf is not that leaf's reading (stale /
    # reordered / reassigned leaf): refuse it as a failed read so
    # the coordinator invalidates instead of publishing another
    # type's fields under this sno (e.g. an H5310 pool frame for an
    # enumerated H5109, or type-13 contacts for a type-12 H5058
    # whose moisture must stay unknown).
    if valid[1] != device_type:
        raise GatewayReadError(
            f"info-read reply type {valid[1]} does not match the "
            f"enumerated sub-device type {device_type} for sno {sno}"
        )
    if device_type == 241:
        status = parse_h5107_status_frame(valid)
        if status is None:
            raise GatewayReadError("H5107 status frame did not parse")
        return GatewayInfoResult(sno, device_type, sku, "h5107_status",
                                 h5107_status=status)
    if device_type in (1, 8):
        pool = parse_pool_subdevice_frame(valid)
        if pool is None or pool.model != sku or pool.sno != sno:
            raise GatewayReadError("pool frame did not parse")
        return GatewayInfoResult(sno, device_type, sku, "pool", pool=pool)
    family = gateway_leak_family_for(model)
    if (
        device_type in (12, 13, 2, 4)
        and family is not None
        and device_type in GATEWAY_LEAK_FAMILY_TYPES[family]
    ):
        try:
            leak = parse_gateway_leak_frame(frame, gateway_family=family)
        except ValueError as err:
            raise GatewayReadError(f"leak frame did not parse: {err}") from err
        if (
            leak is None
            or leak.sno != sno
            or leak.device_type != device_type
        ):
            raise GatewayReadError("leak frame was not a reading")
        return GatewayInfoResult(sno, device_type, sku, "leak", leak=leak)
    if device_type in (12, 13, 2, 4):
        return GatewayInfoResult(
            sno, device_type, sku, "uninterpreted", raw_valid_bytes=valid,
            uninterpreted_reason=(
                f"no traced leak-report family/layout for sub-device type "
                f"{device_type} on gateway {model} "
                f"(family {family or 'none'} covers types "
                f"{sorted(GATEWAY_LEAK_FAMILY_TYPES.get(family, ()))}); "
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
            h5901_status=parse_h5901_gateway_status(valid),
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
# H5058 type 12 has no traced contact mapping at all (review N4):
# its contacts are None, so no moisture descriptor is created for
# it and the value is unknown (None), never a fabricated dry False.
# The raw ``leak_status`` diagnostic is still exposed.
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
    out: list[GatewayLeakDescriptor] = []
    if gateway_leak_value(reading, ("leak_detected",)) is not None:
        out.append(_leak_binary(f"leak_{reading.sno}_leak", f"{label} Leak",
                                ("leak_detected",), "moisture"))
    out += [
        _leak_sensor(f"leak_{reading.sno}_battery", f"{label} Battery",
                     ("battery_percent",), "battery", "%", measurement=True),
        _leak_sensor(f"leak_{reading.sno}_signal", f"{label} Signal",
                     ("signal",), diagnostic=True),
        _leak_binary(f"leak_{reading.sno}_online", f"{label} Online",
                     ("online",), "connectivity", diagnostic=True),
    ]
    if reading.is_low_battery is not None:
        out.append(_leak_binary(f"leak_{reading.sno}_low_battery",
                                f"{label} Low Battery", ("is_low_battery",),
                                "battery", diagnostic=True))
    out += [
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
        contacts = (reading.up_leak, reading.mid_leak, reading.down_leak)
        if any(contact is True for contact in contacts):
            return True
        if any(contact is None for contact in contacts):
            # Untraced contact mapping (H5058 type 12): unknown,
            # never dry-by-default.
            return None
        return False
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
