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
* H5901 (sub-device type 5, via an H5044 gateway): the
  investigation packet (2026-12-13) recovered the real caller --
  ``H5901GWBleManager`` reads status with ``GwReadStatusController``
  (AA 04 [sno]) over the H5044 GATT session (1910/2b11/2b10) and
  parses AA 04 / EE 32 / EE 34 replies with ``H5901Utils.D``, NOT
  the unrelated raw ``H5901IotStatus`` layout.  That parser is
  implemented here (``parse_h5901_gateway_status``): sno/type
  identity guards, ``valid[2] != 0`` is offline/unknown (never
  closed), battery/signal/timestamp/flags/error/remaining and the
  valve-state bit at ``valid[15]`` bit 0.  The SNO-addressed
  gateway write wrapper (``Convert2GWController``: 33 70 [sno] +
  origin frame bytes 1..16) and its EE 71 acknowledgement shape
  are also traced; the wrapper is built here but is sent only
  through the guarded, opt-in, default-refuse valve path in
  ``h5901_valve.py`` / the gateway coordinator -- never by a poll,
  and the EE 71 ack (whose app callback synthesises a zero reply)
  is never treated as valve-state proof.  On a non-H5044 gateway
  the type-5 reply stays uninterpreted: no caller traces that
  route.  The fail-safe proof checklist remains in
  ``gateway_blocked.py`` and stays unproven.
* H5151: legacy-GATT gateway-info acquisition lives in
  ``h5151_protocol.py`` + the gateway coordinator (manual entry,
  read-only compose minus its sync-time write).  Its sub-device
  channel is still untraced: the UUID-list controller writes a
  supplied list, it does not enumerate children.

No write with pro 0x33 is ever produced by a poll in this module
or the gateway coordinator: the factory-flag write, the
leak-volume write and the H5310 close-warn write exist only as
pure builders and are never sent.  The single exception is the
explicitly opted-in guarded H5901 valve command, which the
coordinator validates byte-for-byte as the traced SNO wrapper
before sending.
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
from .apk_trace_protocol import PRO_WRITE, build_frame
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
    "H5901GatewayAck",
    "H5901_GATEWAY_MODEL",
    "H5901_GATEWAY_RESPONSE_TIMEOUT_SECONDS",
    "parse_h5901_gateway_status",
    "build_h5901_gateway_wrapped_frame",
    "build_h5901_gateway_valve_frame",
    "parse_h5901_gateway_ack",
    "H5901Descriptor",
    "h5901_descriptors",
    "h5901_value",
    "dispatch_gateway_info_reply",
    "gateway_leak_family_for",
    "GATEWAY_LEAK_FAMILY_TYPES",
    "GATEWAY_LEAF_QUALIFICATION",
    "gateway_leaf_qualified",
    "gateway_leaf_qualification",
    "gateway_warning_qualified",
    "is_gateway_model",
    "gateway_subdevice_info_request",
    "gateway_subdevice_num_request",
    "gateway_pair_info_request",
    "GatewayLeakDescriptor",
    "gateway_leak_descriptors",
    "gateway_leak_value",
]

# Gateways with evidenced BLE read controllers.  H5042/H5043/H5044
# use the shared base2light transport (1910/2b11/2b10); H5151 uses
# its legacy GATT session (494e5445-...-4857/2011/2012, see
# h5151_protocol.py) and acquires gateway info only -- no traced
# sub-device enumeration/info-read exists for it.  H5040/H5041/R5044
# stay blocked.
GATEWAY_MODELS: frozenset[str] = frozenset(
    {"H5042", "H5043", "H5044", "H5151"}
)

# Leak-report dispatch family per gateway (parse_gateway_leak_frame).
# H5042 has no traced leak family: leak replies from an H5042 gateway
# are refused as uninterpreted rather than guessed as h5043/h5044.
GATEWAY_MODEL_FAMILIES: dict[str, str | None] = {
    "H5042": None,
    "H5043": "h5043",
    "H5044": "h5044",
    "H5151": None,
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

# Traced gateway -> leaf qualification (Queue-B 91650c5).  Each entry
# is the exact APK compose/caller pairing in evidence, not a family
# inference: H5109 via h5042 Compose4ReadH5109, H5107/H5310 via
# h5043 Compose4ReadH5107/Compose4ReadH5310, H5058 via the h5043
# leak parser, H5059/H5830/H5901 via h5044.  A leaf enumerated on a
# gateway with no traced pairing for its type stays uninterpreted
# (same fail-closed rule already applied to leak/H5901), and no
# warning read is sent for an unqualified pairing.  H5040/H5041/
# R5044/H5151 have no qualified sub-device pairing at all.
GATEWAY_LEAF_QUALIFICATION: dict[str, dict[int, str]] = {
    "H5042": {1: "h5042 Compose4ReadH5109 (cmd 0x04 [sno], "
                  "warning cmd 0x08 [sno, 0])"},
    "H5043": {
        241: "h5043 Compose4ReadH5107 (cmd 0x04 [sno], warnings "
             "cmd 0x08 [sno, 3/4])",
        8: "h5043 Compose4ReadH5310 (cmd 0x04 [sno])",
        12: "h5043 H5043LeakageParse (H5058 type 12)",
        13: "h5043 H5043LeakageParse (H5058 type 13)",
    },
    "H5044": {
        2: "h5044 H5044LeakageParse (H5059 type 2)",
        4: "h5044 H5044LeakageParse (H5830 type 4)",
        5: "h5044 H5901GWBleManager/H5901Utils.D (type 5)",
    },
    "H5151": {},
}


def gateway_leaf_qualified(gateway_model: str, device_type: int) -> bool:
    """True only for a traced gateway/leaf-type pairing (above)."""
    return device_type in GATEWAY_LEAF_QUALIFICATION.get(
        (gateway_model or "").strip().upper(), {})


def gateway_leaf_qualification(gateway_model: str, device_type: int) -> str:
    """``traced_pairing`` or ``enumerated_unqualified_pairing``.

    Enumeration by the gateway itself proves the leaf is bound to
    it, and the pool/status parsers are leaf-type layouts, so an
    unqualified pairing still parses -- but it is labelled as such
    everywhere it surfaces, never upgraded to traced evidence.
    Leak/H5901 routes keep their stricter uninterpreted rule
    because their parsers differ by gateway family.
    """
    return ("traced_pairing" if gateway_leaf_qualified(gateway_model, device_type)
            else "enumerated_unqualified_pairing")


def gateway_warning_qualified(gateway_model: str, sku: str | None) -> bool:
    """Warning reads exist only for H5109-on-H5042 / H5107-on-H5043."""
    return ((gateway_model or "").strip().upper(), (sku or "").upper()) in {
        ("H5042", "H5109"), ("H5043", "H5107")}


# Gateway models that stay blocked, with the exact missing evidence
# (mirrors SOURCE_ONLY_BOUNDARIES in sensor_family_protocol.py).
GATEWAY_BLOCKED_MODELS: frozenset[str] = frozenset(
    {"H5040", "H5041", "R5044"}
)

# Leaf models whose live acquisition runs through a gateway entry
# (H5107 status/warning also has its own advertisement path; the
# gateway adds the status/warning frames, not the advertisement).
GATEWAY_MEDIATED_LIVE_MODELS: frozenset[str] = frozenset(
    {"H5058", "H5059", "H5830", "H5109", "H5310"}
)

# Sub-device type -> leaf model for the info-read dispatch below.
# 241 = H5107, 1 = H5109, 8 = H5310, 12/13 = H5058, 2 = H5059,
# 4 = H5830, 5 = H5901 (H5901Utils.D parser via H5044), 3/6/7 = H5112 /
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
        "parser); an H5901 caller on this gateway (the traced "
        "H5901 gateway caller is H5044-only, so a type-5 reply "
        "here stays uninterpreted).",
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
        "beyond the plain AbsMustController4Read reads; an H5901 "
        "caller on this gateway (traced caller is H5044-only); "
        "the H5058 type-12 raw leak_status "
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
        "(cmd 0x04) for bound H5059 / H5830 / H5901 sub-devices, "
        "leak entities for H5059/H5830, and H5901 status entities "
        "from the traced H5901Utils.D parser (AA 04 + EE 32/EE 34). "
        "The traced SNO gateway valve wrapper is sent only through "
        "the guarded opt-in valve path, never by a poll.",
        "Advertised BLE name/identity; hardware-capture "
        "confirmation of the APK-shaped 0xAC pair-info framing "
        "(incl. the byte-3 metadata field and any single-packet "
        "form, both refused as unknown until traced); proof the "
        "binding-flow reads "
        "are safe as a steady-state poll; any session/auth requirement "
        "beyond the plain AbsMustController4Read reads; H5901 "
        "fail-safe valve behaviour proof (power-loss/disconnect "
        "state, duration enforcement) -- the status parser and "
        "wrapper are traced, physical behaviour is not.",
        "As H5042, on an H5044 with H5059/H5830/H5901 bound.",
    ),
    "H5151": GatewayRemainingGap(
        "H5151",
        "Live gateway entry (manual BLE address + model) over the "
        "legacy GATT session (service 494e5445-...-4857, write "
        "...-2011, notify ...-2012): read-only gateway-info "
        "acquisition (indicator cmd 33, software 12, hardware 11, "
        "Wi-Fi software 14, Wi-Fi hardware 13, Wi-Fi MAC 15 -- "
        "Compose4ReadGatewayInfo minus its leading sync-time "
        "WRITE) plus the EE 17 Wi-Fi-connected notify, with "
        "diagnostic entities.  Goods type 65, pact (1,1).",
        "Advertised BLE name/identity; sub-device enumeration and "
        "leak/thermo info-read layout (Controller4SubDeviceUuids "
        "writes a supplied list, it does not enumerate; threshold "
        "lists configure); BleProtocolUtils.parseVersion/"
        "parseWifiMac formatting (version/MAC replies publish as "
        "raw hex); proof the compose reads are safe as a "
        "steady-state poll; any session/auth requirement.",
        "H5151 BLE capture outside binding with bound leak/thermo "
        "sub-devices: advertisement, GATT UUIDs actually used, "
        "frames (incl. any sub-device read), firmware.",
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
    kind: str  # "h5107_status" | "pool" | "leak" | "h5901_status" | "uninterpreted"
    h5107_status: H5107StatusFrame | None = None
    pool: PoolSubDevice | None = None
    leak: LeakSubReading | None = None
    # Raw valid bytes when the reply layout is not traced for this
    # sub-device type/route (H5112/R5112/H5220, unknown types,
    # H5901 on a non-H5044 gateway):
    # retained as evidence of a response, never parsed into a reading.
    raw_valid_bytes: bytes | None = None
    uninterpreted_reason: str | None = None
    h5901_status: "H5901GatewayStatus | None" = None
    # Queue-B: traced_pairing | enumerated_unqualified_pairing
    qualification: str = "enumerated_unqualified_pairing"


# The traced H5901 gateway caller (H5901GWBleManager) runs over an
# H5044 gateway session only; H5901DataManager chooses it when
# gatewayBLE is active and the SNO comes from GatewayInfo.
H5901_GATEWAY_MODEL = "H5044"
# H5901GWBleManager.k installs a 15000 ms response timeout.
H5901_GATEWAY_RESPONSE_TIMEOUT_SECONDS = 15.0


@dataclass(frozen=True, slots=True)
class H5901GatewayStatus:
    """H5901 gateway status parsed by ``H5901Utils.D`` (traced).

    *valid* is the 17 valid bytes (frame[2:19]) of an AA 04 /
    EE 32 / EE 34 reply.  Layout: [0] sno, [1] type 5, [2] online
    iff 0 (nonzero = offline: every other field is unknown, in
    particular the valve is NOT reported closed), [3] battery,
    [6] signal/semaphore (signed byte), [7:11] gateway timestamp
    big-endian unsigned (``H5901Utils.f(bytes, true)``), [11] flag
    bits (0 long-battery-life, 1 device-switch-remind, 2
    flow-exception-alarm, 3 low-power-remind, 4 smart-water),
    [12] error state raw, [13:15] remaining time little-endian
    in **device minutes** -- the same total-minutes value the APK
    writes in the valve frame and renders as MIN / hours+minutes
    (0xFFFF sentinel = unknown), [15] bit0 valve open reported,
    bits1-4 run mode, bit6 gateway-warning enable, bit7
    plan-pause enable, [16] pause duration raw.  Bytes [4]/[5]
    are not read by the APK parser and stay raw-only.

    This is a *reported* state from a fresh reply, never proof of
    physical valve position; ``interpretation`` distinguishes a
    parsed reply from an uninterpreted one (non-H5044 route).
    """

    sno: int
    device_type: int
    raw_valid_hex: str
    interpretation: str = "gateway_status"
    online: bool | None = None
    battery_percent: int | None = None
    signal: int | None = None
    gateway_timestamp: int | None = None
    long_battery_life: bool | None = None
    device_switch_remind: bool | None = None
    flow_exception_alarm: bool | None = None
    low_power_remind: bool | None = None
    smart_water_enable: bool | None = None
    error_state_raw: int | None = None
    remaining_raw: int | None = None
    valve_state: bool | None = None
    run_mode: int | None = None
    gateway_warning_enable: bool | None = None
    plan_pause_enable: bool | None = None
    pause_duration_raw: int | None = None
    experimental: bool = True

    @property
    def valve_open_reported(self) -> bool | None:
        return self.valve_state

    @property
    def remaining_minutes(self) -> int | None:
        """Reported remaining run time in device minutes.

        ``remaining_raw`` is already minutes (the APK's combined
        hours*60+minutes value), never seconds.
        """
        return self.remaining_raw

    @property
    def remaining_seconds(self) -> int | None:
        """Reported remaining run time converted to seconds."""
        if self.remaining_raw is None:
            return None
        return self.remaining_raw * 60


def _signed_byte(value: int) -> int:
    return value - 256 if value > 127 else value


def parse_h5901_gateway_status(
    valid: bytes, *, expected_sno: int | None = None
) -> H5901GatewayStatus:
    """Parse H5901 gateway valid bytes exactly as H5901Utils.D.

    Raises :class:`GatewayReadError` on a wrong length, a sno that
    does not match *expected_sno* (identity guard: another leaf's
    reply is not this leaf's reading), or a type byte other than
    5.  An offline reply (valid[2] != 0) returns ``online=False``
    with every other field None -- offline is unknown, not closed.
    """
    if len(valid) != 17:
        raise GatewayReadError(
            "H5901 gateway status reply valid bytes must be 17 bytes"
        )
    if expected_sno is not None and valid[0] != expected_sno:
        raise GatewayReadError(
            f"H5901 gateway status reply sno {valid[0]} does not "
            f"match expected sno {expected_sno}"
        )
    if valid[1] != 5:
        raise GatewayReadError(
            f"H5901 gateway status reply type {valid[1]} is not 5"
        )
    if valid[2] != 0:
        return H5901GatewayStatus(
            sno=valid[0], device_type=5, raw_valid_hex=valid.hex(),
            online=False,
        )
    flags = valid[11]
    remaining = int.from_bytes(valid[13:15], "little")
    state = valid[15]
    return H5901GatewayStatus(
        sno=valid[0],
        device_type=5,
        raw_valid_hex=valid.hex(),
        online=True,
        battery_percent=valid[3],
        signal=_signed_byte(valid[6]),
        gateway_timestamp=int.from_bytes(valid[7:11], "big"),
        long_battery_life=bool(flags & 0x01),
        device_switch_remind=bool(flags & 0x02),
        flow_exception_alarm=bool(flags & 0x04),
        low_power_remind=bool(flags & 0x08),
        smart_water_enable=bool(flags & 0x10),
        error_state_raw=valid[12],
        remaining_raw=None if remaining == 0xFFFF else remaining,
        valve_state=bool(state & 0x01),
        run_mode=(state & 0x1E) >> 1,
        gateway_warning_enable=bool(state & 0x40),
        plan_pause_enable=bool(state & 0x80),
        pause_duration_raw=valid[16],
    )


def build_h5901_gateway_wrapped_frame(sno: int, origin_frame: bytes) -> bytes:
    """Convert2GWController.t: SNO-addressed gateway write wrapper.

    Copies 16 bytes of the origin controller frame starting at
    offset 1 (origin command + payload/padding), prefixes the
    child SNO and wraps it as write command 0x70 (112):
    ``33 70 [sno] [origin command] [origin payload...]`` + XOR.
    The origin frame must be a valid 20-byte write-pro frame;
    anything else refuses instead of wrapping guessed bytes.
    Building is pure: sending happens only through the guarded
    opt-in valve path, never a poll.
    """
    if not isinstance(sno, int) or isinstance(sno, bool) or not 0 <= sno <= 0xFF:
        raise ValueError(f"H5901 gateway sno must be an int in 0..255, got {sno!r}")
    if len(origin_frame) != 20 or origin_frame[0] != PRO_WRITE:
        raise ValueError(
            "H5901 gateway wrapper origin must be a 20-byte write-pro frame"
        )
    checksum = 0
    for byte in origin_frame[:19]:
        checksum ^= byte
    if checksum != origin_frame[19]:
        raise ValueError("H5901 gateway wrapper origin failed XOR validation")
    return build_frame(PRO_WRITE, 0x70, bytes([sno]) + origin_frame[1:17])


def build_h5901_gateway_valve_frame(
    sno: int, on: bool, duration_minutes: int = 0
) -> bytes:
    """Traced valve toggle (Controller4ToggleValve) SNO-wrapped.

    ``H5901Model`` wraps exactly this controller in
    Convert2GWController.  The wire duration is **device
    minutes** (the APK's combined hours*60+minutes total,
    written little-endian by ``H5901Utils.y``), never seconds:
    raw 1 = one minute, raw 30 = thirty minutes.  Pure builder
    -- see the guarded path.
    """
    from .apk_trace_protocol import build_h5901_valve_frame

    return build_h5901_gateway_wrapped_frame(
        sno, build_h5901_valve_frame(on, duration_minutes=duration_minutes)
    )


@dataclass(frozen=True, slots=True)
class H5901GatewayAck:
    """EE 71 gateway command acknowledgement (identity only).

    ``H5901GWBleManager.i`` checks the SNO and that the echoed
    command matches the origin controller (pro 0x33), then
    synthesises a zero-filled reply for the origin controller.
    That optimistic callback is NOT valve-state proof and is
    never published as one here; fresh AA 04 status is the
    readback.  The multi-command variant echoes 0x36 with a
    result byte and is reported distinctly.
    """

    sno: int
    echoed_command: int
    multi_result: bool | None = None


def parse_h5901_gateway_ack(
    frame: bytes, *, expected_sno: int, origin_command: int
) -> H5901GatewayAck:
    """Validate an EE 71 ack for one single gateway command.

    Stricter than the APK (which does not check the XOR on this
    path): length, EE 71 header, XOR, SNO identity and echoed
    origin command must all match, else GatewayReadError.
    """
    if len(frame) != 20 or frame[0] != 0xEE or frame[1] != 0x71:
        raise GatewayReadError("H5901 gateway ack must be a 20-byte EE 71 frame")
    checksum = 0
    for byte in frame[:19]:
        checksum ^= byte
    if checksum != frame[19]:
        raise GatewayReadError("H5901 gateway ack failed XOR validation")
    valid = frame[2:19]
    if valid[0] != expected_sno:
        raise GatewayReadError(
            f"H5901 gateway ack sno {valid[0]} does not match "
            f"expected sno {expected_sno}"
        )
    if valid[1] == 0x36 and origin_command != 0x36:
        # Multi-command result form, not this single command's ack.
        raise GatewayReadError(
            "H5901 gateway ack is the multi-command (0x36) result "
            "form, not a single-command acknowledgement"
        )
    if valid[1] != origin_command:
        raise GatewayReadError(
            f"H5901 gateway ack echoes command {valid[1]}, not the "
            f"origin command {origin_command}"
        )
    return H5901GatewayAck(sno=valid[0], echoed_command=valid[1])


@dataclass(frozen=True, slots=True)
class H5901Descriptor:
    platform: str  # "sensor" or "binary_sensor"
    unique_suffix: str
    name: str
    value_key: str
    device_class: str | None = None
    unit: str | None = None
    diagnostic: bool = True
    measurement: bool = False


def h5901_descriptors(
    status: H5901GatewayStatus | None,
) -> tuple[H5901Descriptor, ...]:
    """Entity descriptors for one parsed H5901 status.

    Created only from a reply that actually arrived.  An offline
    reply yields only the online binary (False) plus the status
    diagnostic -- battery/valve/etc. stay unknown, never closed.
    """
    if status is None or status.interpretation != "gateway_status":
        return ()
    sno = status.sno
    label = f"H5901 {sno}"
    out = [
        H5901Descriptor(
            "sensor", f"h5901_{sno}_status", f"{label} Status",
            "interpretation",
        ),
        H5901Descriptor(
            "binary_sensor", f"h5901_{sno}_online", f"{label} Online",
            "online", device_class="connectivity",
        ),
    ]
    if status.online:
        out += [
            H5901Descriptor(
                "binary_sensor", f"h5901_{sno}_valve_open",
                f"{label} Valve Open (reported)", "valve_state",
                diagnostic=False,
            ),
            H5901Descriptor(
                "sensor", f"h5901_{sno}_battery", f"{label} Battery",
                "battery_percent", device_class="battery", unit="%",
                diagnostic=False, measurement=True,
            ),
            H5901Descriptor(
                "sensor", f"h5901_{sno}_signal", f"{label} Signal",
                "signal",
            ),
            H5901Descriptor(
                "sensor", f"h5901_{sno}_run_mode", f"{label} Run Mode",
                "run_mode",
            ),
            H5901Descriptor(
                "sensor", f"h5901_{sno}_error_state",
                f"{label} Error State (raw)", "error_state_raw",
            ),
        ]
        if status.remaining_raw is not None:
            # Remaining time is device minutes (same unit as the
            # valve wire duration), not seconds and not unitless.
            out.append(H5901Descriptor(
                "sensor", f"h5901_{sno}_remaining",
                f"{label} Remaining", "remaining_minutes",
                device_class="duration", unit="min", measurement=True,
            ))
        for key, name in (
            ("long_battery_life", "Long Battery Life"),
            ("device_switch_remind", "Device Switch Remind"),
            ("flow_exception_alarm", "Flow Exception Alarm"),
            ("low_power_remind", "Low Power Remind"),
            ("smart_water_enable", "Smart Water Enable"),
            ("gateway_warning_enable", "Gateway Warning Enable"),
            ("plan_pause_enable", "Plan Pause Enable"),
        ):
            out.append(H5901Descriptor(
                "binary_sensor", f"h5901_{sno}_{key}", f"{label} {name}", key,
            ))
    return tuple(out)


def h5901_value(status: H5901GatewayStatus | None, value_key: str):
    """Value for an H5901 descriptor key, or None when unknown."""
    if status is None:
        return None
    return getattr(status, value_key, None)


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
    qual = gateway_leaf_qualification(model, device_type)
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
                                 h5107_status=status, qualification=qual)
    if device_type in (1, 8):
        pool = parse_pool_subdevice_frame(valid)
        if pool is None or pool.model != sku or pool.sno != sno:
            raise GatewayReadError("pool frame did not parse")
        return GatewayInfoResult(sno, device_type, sku, "pool", pool=pool, qualification=qual)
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
        return GatewayInfoResult(sno, device_type, sku, "leak", leak=leak, qualification=qual)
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
            qualification=qual,
        )
    if device_type == 5:
        if model != H5901_GATEWAY_MODEL:
            # The traced H5901 gateway caller runs over H5044 only;
            # on any other gateway this reply has no traced parser
            # route and stays uninterpreted (echo + raw hex only).
            return GatewayInfoResult(
                sno, device_type, sku, "uninterpreted",
                raw_valid_bytes=valid,
                uninterpreted_reason=(
                    f"H5901 gateway status parser (H5901Utils.D) is "
                    f"traced only via the H5044 caller "
                    f"(H5901GWBleManager/H5044GWBleComm); gateway "
                    f"{model} has no traced H5901 route, reply kept "
                    "uninterpreted and no valve is operated"
                ),
                h5901_status=H5901GatewayStatus(
                    sno=sno, device_type=5, raw_valid_hex=valid.hex(),
                    interpretation="uninterpreted",
                ),
                qualification=qual,
            )
        return GatewayInfoResult(
            sno, device_type, sku, "h5901_status",
            h5901_status=parse_h5901_gateway_status(
                valid, expected_sno=sno
            ),
            qualification=qual,
        )
    return GatewayInfoResult(
        sno, device_type, sku, "uninterpreted", raw_valid_bytes=valid,
        uninterpreted_reason=(
            f"sub-device type {device_type} has no traced gateway "
            "info-read layout; reply kept uninterpreted"
        ),
        qualification=qual,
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
