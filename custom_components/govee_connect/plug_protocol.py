"""Local BLE protocol for Govee smart plugs (H508x family).

Pure protocol code: no Home Assistant imports, no Bluetooth I/O.  A
coordinator/transport layer is expected to own the GATT connection, write
the frames built here to :data:`CHARACTERISTIC_UUID`, and feed notification
values back into the parsers / :class:`PlugSessionState`.

Evidence base (decompiled Govee Home APK in the handoff zip; nothing here
is a hardware claim -- no plug was tested against this code):

* Framing: 20-byte frames ``[proType, commandType, payload..., 0-pad,
  xorChecksum]`` where the checksum is the XOR of bytes 0..18.
  ``dex16-decompiled/.../base2kt/utils/BleUtils.java`` ``p()`` /
  ``v()`` (generate20Bytes / getBCC), reached from
  ``base2light/ble/controller/AbsSingleController.java`` ``f()``/``g()``.
* proType: write ``0x33``, read ``0xAA``
  (``AbsSingleController.getProType()``; ``BleProtocolConstants``
  SINGLE_WRITE=51, SINGLE_READ=-86).  Unsolicited notifications use
  proType ``0xEE`` (``base2light/ble/comm/AbsNotify.java`` ``b()``=-18)
  with a subtype byte at offset 1 and payload from offset 2.
* Read replies carry "valid bytes" at frame[2:19]; write replies signal
  success with frame[2] == 0 (``AbsSingleController.m()``/``t()`` and
  ``AbsControllerNoEvent4Single.onResult()``).
* GATT UUIDs: service ``00010203-0405-0607-0809-0a0b0c0d1910``,
  characteristic ``00010203-0405-0607-0809-0a0b0c0d2b11``
  (``targeted/smali2/com/govee/h5080/ble/BleComm.smali`` and
  ``.../h5086/ble/BleComm.smali`` -- identical for both families).
* No BLE frame encryption was found in either plug package: no
  EncryptWriter/AES/RC4 reference under ``com/govee/h5080`` or
  ``com/govee/h5086``; frames are plain XOR-checksummed.  The only
  gate is the 8-byte secret-key ("auth token") handshake below.
"""

from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass, field

SERVICE_UUID = "00010203-0405-0607-0809-0a0b0c0d1910"
CHARACTERISTIC_UUID = "00010203-0405-0607-0809-0a0b0c0d2b11"
# H5086 chart-data service/characteristic pair (not used by this module;
# recorded so wiring does not confuse it with the control pair above).
# h5086/ble/BleComm.smali isChartData()/isSelfComm(),
# h5086/ble/BleNotifyChartComm.smali.
H5086_CHART_SERVICE_UUID = "494e5445-4c4c-495f-524f-434b535f2015"
H5086_CHART_CHARACTERISTIC_UUID = "494e5445-4c4c-495f-524f-434b535f4857"

FRAME_LENGTH = 20
PRO_WRITE = 0x33
PRO_READ = 0xAA
PRO_NOTIFY = 0xEE

CMD_SWITCH = 0x01
CMD_TOTAL_SWITCH_H5089 = 0x02
CMD_DEVICE_BASIC_INFO_H5086 = 0x07
CMD_INDICATOR_LIGHT = 0x16
CMD_EXCEPTION_STATE_H5086 = 0x17
CMD_ELECTRIC_H5086 = 0x19
CMD_TIME_MONITOR_H5086 = 0x1A
CMD_CHILD_LOCK = 0x1F
CMD_READ_SECRET_KEY = 0xB1
CMD_CHECK_SECRET_KEY = 0xB2
CMD_SPEC = 0xB3
CMD_SYNC_TIME = 0xB5

# Notify subtypes (frame[1] when frame[0] == PRO_NOTIFY).
NOTIFY_WIFI = 0x11
NOTIFY_ELECTRIC_H5086 = 0x19
NOTIFY_READ_ALL_H5086 = 0xAA

SECRET_TOKEN_LENGTH = 8


@dataclass(frozen=True, slots=True)
class PlugCapability:
    """Per-model capability row, with the APK evidence for the row.

    ``verdict`` is one of ``implementable`` (BLE layout fully evidenced),
    ``implementable_matter_gated`` (BLE layout evidenced, but the app may
    divert pairing to Matter), or ``insufficient_evidence`` (do not wire
    local control from this table).
    """

    model: str
    goods_type: int | None
    outlets: int | None
    switch_style: str | None  # "mask" (h5080 pkg) or "plain" (h5086 pkg)
    energy: bool
    verdict: str
    evidence: str


# Model -> goodsType / outlet count:
#   h5080/pact/Support.smali (SKU constants H5080/H5083/H5085/H5082/H5089,
#   getPlugNum(): goods 43->1, 50->2, 90->3, 307->2, else 1;
#   isGoodsTypeH508035(): goods 43 is the H5080/H5083/H5085 group),
#   h5080/pact/V{1,2,3,4}BleIotSkuItem.smali f() = 43/50/90/307,
#   h5080/adjust/AdjustAc.smali A2(): 43->FrameV1, 90->FrameV4 (H5160),
#   307->Frame4H5089, else FrameV2.  BleOpV1/V2/V3/V4 and BleOp4H5089 all
#   construct h5080/ble/controller/SwitchControllerV2 and a
#   base2light SecretKeyController, so the mask switch + secret layouts
#   below apply to every goods type in the h5080 package.
# H5086 is a separate package (h5086/pact/H5086Support.smali,
#   H5086Constants "H5086"/"Smart Plug Pro") with its own controllers.
# H5085 Matter gate: h5080/H5085MatterHelper$init$1.smali intercept():
#   goods 307 -> true, H5083 -> true, H5085 -> true only when the two
#   version pairs satisfy >= "1.00.20" and == "3.01.00" (string compares;
#   which pair is hard/soft is not labelled in that class).
# H5081 appears in no targeted APK package; it is listed only as a
#   cloud switchSingle in homebridge-govee-reference constants.js.
#   That is not BLE evidence, hence insufficient_evidence.
MODEL_CAPABILITIES: dict[str, PlugCapability] = {
    "H5080": PlugCapability(
        "H5080", 43, 1, "mask", False, "implementable",
        "h5080/pact/Support.smali; adjust/v1/BleOpV1.smali",
    ),
    "H5082": PlugCapability(
        "H5082", 50, 2, "mask", False, "implementable",
        "h5080/pact/Support.smali getPlugNum(50)=2; adjust/v2/BleOpV2.smali",
    ),
    "H5083": PlugCapability(
        "H5083", 43, 1, "mask", False, "implementable",
        "h5080/pact/Support.smali; adjust/newdetail/"
        "H5083NewDetailRepository$loadParser$1.smali (switch bit 0); "
        "iot/CmdTurn.smali (same mask byte)",
    ),
    "H5085": PlugCapability(
        "H5085", 43, 1, "mask", False, "implementable_matter_gated",
        "h5080/pact/Support.smali (goods 43 group); "
        "H5085MatterHelper$init$1.smali intercept() version gate",
    ),
    "H5086": PlugCapability(
        "H5086", None, 1, "plain", True, "implementable",
        "h5086/ble/controller/{Switch,Secret,DeviceElectric}Controller"
        ".smali + $Companion parsers; network/entity/ElectricData.smali",
    ),
    "H5089": PlugCapability(
        "H5089", 307, 2, "mask", False, "implementable",
        "h5080/pact/V4BleIotSkuItem.smali f()=307; "
        "adjust/h5089/BleOp4H5089.smali; ble/controller/h5089/"
        "Controller4TotalSwitch.smali (cmd 0x02)",
    ),
    "H5081": PlugCapability(
        "H5081", None, None, None, False, "insufficient_evidence",
        "no com/govee/h5081 (or h5080/h5086) APK reference; cloud-only "
        "reference listing is not BLE evidence",
    ),
}


def capability_for(model: str) -> PlugCapability:
    """Return the capability row for ``model`` (case-insensitive)."""
    try:
        return MODEL_CAPABILITIES[model.upper()]
    except KeyError:
        raise ValueError(f"unknown plug model: {model!r}") from None


def _require_implementable(model: str) -> PlugCapability:
    cap = capability_for(model)
    if cap.verdict == "insufficient_evidence" or cap.switch_style is None:
        raise ValueError(
            f"{cap.model}: local BLE layout not evidenced; refusing to "
            "invent a transport from the model name"
        )
    return cap


# --------------------------------------------------------------------------
# Framing
# --------------------------------------------------------------------------

def xor_checksum(frame_without_checksum: bytes) -> int:
    """XOR of the first 19 bytes (BleUtils.v / BleUtil.getBCC)."""
    value = 0
    for byte in frame_without_checksum[: FRAME_LENGTH - 1]:
        value ^= byte
    return value


def build_frame(pro_type: int, command_type: int, payload: bytes = b"") -> bytes:
    """Build one 20-byte frame: [pro, cmd, payload, zero pad, XOR]."""
    if not 0 <= pro_type <= 0xFF or not 0 <= command_type <= 0xFF:
        raise ValueError("pro_type/command_type must be single bytes")
    if len(payload) > FRAME_LENGTH - 3:
        raise ValueError(
            f"payload too long for a single frame: {len(payload)} > "
            f"{FRAME_LENGTH - 3} (multi-packet writes are out of scope)"
        )
    frame = bytearray(FRAME_LENGTH)
    frame[0] = pro_type
    frame[1] = command_type
    frame[2 : 2 + len(payload)] = payload
    frame[FRAME_LENGTH - 1] = xor_checksum(bytes(frame))
    return bytes(frame)


@dataclass(frozen=True, slots=True)
class PlugFrame:
    pro_type: int
    command_type: int
    payload: bytes  # frame[2:19], zero padding included
    raw: bytes


def parse_frame(frame: bytes, *, verify_checksum: bool = True) -> PlugFrame:
    """Parse and (by default) checksum-verify a 20-byte frame.

    The APK's own notify path does not verify the checksum
    (AbsNotify.parse), so wiring may pass ``verify_checksum=False`` for
    notification values if real hardware proves to differ; request/reply
    matching in the app is by (proType, commandType) only
    (AbsControllerNoEvent4Single.isSameController).
    """
    if len(frame) != FRAME_LENGTH:
        raise ValueError(f"expected {FRAME_LENGTH}-byte frame, got {len(frame)}")
    if verify_checksum and xor_checksum(frame) != frame[FRAME_LENGTH - 1]:
        raise ValueError("frame XOR checksum mismatch")
    return PlugFrame(frame[0], frame[1], bytes(frame[2 : FRAME_LENGTH - 1]),
                     bytes(frame))


def try_parse_frame(frame: bytes, *, verify_checksum: bool = True) -> PlugFrame | None:
    try:
        return parse_frame(frame, verify_checksum=verify_checksum)
    except ValueError:
        return None


def parse_write_ack(frame: bytes, *, verify_checksum: bool = True) -> bool:
    """True when a write reply reports success (frame[2] == 0)."""
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_WRITE:
        raise ValueError(f"not a write reply: pro_type=0x{parsed.pro_type:02x}")
    return parsed.payload[0] == 0


# --------------------------------------------------------------------------
# Secret key (auth token) handshake
#
# Read:  pro=0xAA cmd=0xB1, empty payload.
#        Reply valid bytes: [0x01, token(8 bytes), ...]; any other first
#        byte is a failure.  The app base64-encodes (standard alphabet,
#        no wrap; base2home/util/Encode.java flag 2) the 8 bytes and
#        stores that string per BLE address
#        (h5080/config/SecretKeyConfig.smali saveSecretKey/getSecretKey;
#        h5086 PairViewModel readSecretKey via SecretController$Companion).
# Check: pro=0x33 cmd=0xB2, payload = the raw 8 token bytes; success is
#        the generic write ack (frame[2] == 0).
# Evidence: base2light/ble/controller/SecretKeyController.java
# (SINGLE_READ_SECRET_KEY=-79=0xB1, SINGLE_CHECK_SECRET_KEY=-78=0xB2,
# parseValidBytes requires value[0]==1 and copies value[1:9]; q() is the
# base64-decoded token) and h5086/ble/controller/SecretController.smali
# getCommandType() (write 0xB2 / read 0xB1) + SecretController$Companion
# c() (same [1, token8] parse) / d() (base64-decode then write).
# Pairing therefore *reads* a device-issued token and later *checks* it;
# whether re-pairing rotates the token on H5083 (research claim) is not
# established by these classes -- treat a stored token as replaceable on
# every successful pairing read, and never log it.
# --------------------------------------------------------------------------

def build_read_secret_key_frame() -> bytes:
    return build_frame(PRO_READ, CMD_READ_SECRET_KEY)


def build_check_secret_key_frame(token: bytes | str) -> bytes:
    """Frame that presents a previously read token to the plug."""
    return build_frame(PRO_WRITE, CMD_CHECK_SECRET_KEY, _token_bytes(token))


def _token_bytes(token: bytes | str) -> bytes:
    if isinstance(token, str):
        token = secret_token_from_base64(token)
    token = bytes(token)
    if len(token) != SECRET_TOKEN_LENGTH:
        raise ValueError(
            f"secret token must be {SECRET_TOKEN_LENGTH} bytes, got {len(token)}"
        )
    return token


def secret_token_to_base64(token: bytes) -> str:
    """App storage form of a token (Encode.encryptByBase64, NO_WRAP)."""
    return base64.b64encode(_token_bytes(token)).decode("ascii")


def secret_token_from_base64(text: str) -> bytes:
    try:
        token = base64.b64decode(text.strip(), validate=True)
    except (binascii.Error, ValueError) as err:
        raise ValueError("secret token is not valid base64") from err
    if len(token) != SECRET_TOKEN_LENGTH:
        raise ValueError(
            f"secret token must decode to {SECRET_TOKEN_LENGTH} bytes, "
            f"got {len(token)}"
        )
    return token


def parse_secret_key_response(
    frame: bytes, *, verify_checksum: bool = True
) -> bytes | None:
    """Token from a read-secret reply, or None when the plug refused.

    Mirrors SecretKeyController.parseValidBytes: success requires
    payload[0] == 1, token is payload[1:9].
    """
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_READ or parsed.command_type != CMD_READ_SECRET_KEY:
        raise ValueError("not a read-secret-key reply")
    if parsed.payload[0] != 1:
        return None
    return bytes(parsed.payload[1 : 1 + SECRET_TOKEN_LENGTH])


# --------------------------------------------------------------------------
# Switch
#
# h5080 package (H5080/H5082/H5083/H5085/H5089, goods 43/50/307):
#   cmd 0x01, one payload byte = outlet mask (high nibble) | value bits:
#     outlet 0: 0x10 | (1 if on else 0)   -> 0x11 / 0x10
#     outlet 1: 0x20 | (2 if on else 0)   -> 0x22 / 0x20
#     outlet 2: 0x40 | (4 if on else 0)   -> 0x44 / 0x40
#     all:      0xF0 | (0x0F if on else 0)-> 0xFF / 0xF0
#   (h5080/ble/controller/SwitchControllerV2.smali q(); the same byte is
#   built by h5080/iot/CmdTurn.smali getCmd() for the IoT path.)
#   Read reply / heartbeat payload[0] is a bitfield: bit i = outlet i on
#   (SwitchControllerV2.parseValidBytes and HeartControllerV2, cmd 0x01;
#   newdetail loadParser$1 checks bit 0 only).
#   NOTE: SwitchControllerV2 maps any outlet index other than 0/1/2 to
#   "all"; this module instead requires outlet=None for "all" and raises
#   for out-of-range indexes so wiring bugs cannot switch every outlet.
#
# h5086 package (H5086 only): cmd 0x01, payload byte is plain 1/0, and
#   the read reply is on iff payload[0] == 1
#   (h5086/ble/controller/SwitchController$Companion.smali d()/c()).
#   Do not use the mask byte on H5086 or the plain byte on h5080 models.
# --------------------------------------------------------------------------

_MASK_OUTLETS = {0: (0x10, 0x01), 1: (0x20, 0x02), 2: (0x40, 0x04)}


def mask_switch_byte(on: bool, outlet: int | None = 0) -> int:
    if outlet is None:
        return 0xFF if on else 0xF0
    try:
        mask, value = _MASK_OUTLETS[outlet]
    except KeyError:
        raise ValueError(f"outlet must be 0, 1, 2 or None (all), got {outlet!r}") from None
    return mask | (value if on else 0)


def build_switch_write_frame(model: str, on: bool, outlet: int | None = 0) -> bytes:
    cap = _require_implementable(model)
    if cap.switch_style == "plain":
        if outlet not in (0, None):
            raise ValueError(f"{cap.model} has a single outlet")
        payload = bytes([1 if on else 0])
    else:
        if outlet is not None and cap.outlets is not None and outlet >= cap.outlets:
            raise ValueError(f"{cap.model} has {cap.outlets} outlet(s)")
        payload = bytes([mask_switch_byte(on, outlet)])
    return build_frame(PRO_WRITE, CMD_SWITCH, payload)


def build_switch_read_frame(model: str) -> bytes:
    """Read switch state (also the heartbeat command, cmd 0x01)."""
    _require_implementable(model)
    return build_frame(PRO_READ, CMD_SWITCH)


def parse_switch_frame(
    model: str, frame: bytes, *, verify_checksum: bool = True
) -> tuple[bool, ...]:
    """Outlet states from a cmd-0x01 read/heartbeat reply."""
    cap = _require_implementable(model)
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_READ or parsed.command_type != CMD_SWITCH:
        raise ValueError("not a switch read reply")
    if cap.switch_style == "plain":
        return (parsed.payload[0] == 1,)
    count = cap.outlets or 1
    bits = parsed.payload[0]
    return tuple(bool(bits >> i & 1) for i in range(count))


# --------------------------------------------------------------------------
# H5086 electric (energy/power) reading
#
# Read: pro=0xAA cmd=0x19 (DeviceElectricController.getCommandType()=0x19).
# The same layout arrives unsolicited as notify pro=0xEE subtype=0x19
# (h5086/ble/DeviceStateNotifyParse.smali c()=0x19, e() -> Companion.d()).
# Payload (frame[2:], big-endian unsigned fields -- BleUtil.getSignedInt
# with hFirst=true is big-endian despite the name):
#   [0:3]  runtime raw   / 60    -> runtime (app stores int; raw is
#                                   seconds if the result is minutes --
#                                   unit not labelled in ElectricData)
#   [3:6]  electricUse   / 10000 -> energy (kWh by app UI convention;
#                                   unit string not in the parser)
#   [6:8]  volts         / 100
#   [8:10] amps          / 100
#   [10:13] activePower  / 100   -> watts
# (h5086/ble/controller/DeviceElectricController$Companion.smali d();
# field order runtime/electricUse/volts/amps/activePower from
# h5086/network/entity/ElectricData.smali constructor (IFFFF).)
# There is NO power-factor field in this layout and no powerFactor
# reference in the h5086 package; PF below is derived P/(V*A) only.
# --------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class ElectricReading:
    runtime_raw: int
    runtime_minutes: int
    energy_kwh: float
    voltage_v: float
    current_a: float
    power_w: float

    @property
    def derived_power_factor(self) -> float | None:
        """P/(V*A), derived -- not a wire field. None when V*A == 0."""
        apparent = self.voltage_v * self.current_a
        if apparent <= 0:
            return None
        return min(1.0, self.power_w / apparent)


def build_electric_read_frame() -> bytes:
    return build_frame(PRO_READ, CMD_ELECTRIC_H5086)


def parse_electric_payload(payload: bytes) -> ElectricReading:
    if len(payload) < 13:
        raise ValueError(f"electric payload needs 13 bytes, got {len(payload)}")
    runtime_raw = int.from_bytes(payload[0:3], "big")
    return ElectricReading(
        runtime_raw=runtime_raw,
        runtime_minutes=runtime_raw // 60,
        energy_kwh=int.from_bytes(payload[3:6], "big") / 10_000,
        voltage_v=int.from_bytes(payload[6:8], "big") / 100,
        current_a=int.from_bytes(payload[8:10], "big") / 100,
        power_w=int.from_bytes(payload[10:13], "big") / 100,
    )


def parse_electric_frame(
    frame: bytes, *, verify_checksum: bool = True
) -> ElectricReading:
    """Electric reading from a cmd-0x19 read reply or 0xEE/0x19 notify."""
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if not (
        (parsed.pro_type == PRO_READ and parsed.command_type == CMD_ELECTRIC_H5086)
        or (parsed.pro_type == PRO_NOTIFY
            and parsed.command_type == NOTIFY_ELECTRIC_H5086)
    ):
        raise ValueError("not an electric reply/notification")
    return parse_electric_payload(parsed.payload)


# --------------------------------------------------------------------------
# Notifications and stateful session parsing
# --------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class PlugNotification:
    kind: str  # "electric" | "wifi" | "read_all" | "unknown"
    subtype: int
    payload: bytes
    electric: ElectricReading | None = None
    wifi_connected: bool | None = None


def parse_notify_frame(
    frame: bytes, *, verify_checksum: bool = True
) -> PlugNotification:
    """Parse a pro=0xEE notification.

    Subtypes evidenced: 0x19 electric (H5086 DeviceStateNotifyParse),
    0x11 wifi state, payload[0]==0 means connected (h5080 and h5086
    WifiNotifyParse), 0xAA read-all trigger (H5086 ReadAllNotifyParse,
    no payload fields).  Unknown subtypes are returned, not dropped,
    so wiring can log them.
    """
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_NOTIFY:
        raise ValueError(f"not a notification: pro_type=0x{parsed.pro_type:02x}")
    subtype = parsed.command_type
    if subtype == NOTIFY_ELECTRIC_H5086:
        return PlugNotification(
            "electric", subtype, parsed.payload,
            electric=parse_electric_payload(parsed.payload),
        )
    if subtype == NOTIFY_WIFI:
        return PlugNotification(
            "wifi", subtype, parsed.payload,
            wifi_connected=parsed.payload[0] == 0,
        )
    if subtype == NOTIFY_READ_ALL_H5086:
        return PlugNotification("read_all", subtype, parsed.payload)
    return PlugNotification("unknown", subtype, parsed.payload)


@dataclass(frozen=True, slots=True)
class PlugEvent:
    kind: str
    switch_states: tuple[bool, ...] | None = None
    electric: ElectricReading | None = None
    write_success: bool | None = None
    secret_token_received: bool = False
    wifi_connected: bool | None = None


@dataclass(slots=True)
class PlugSessionState:
    """Stateful parser for one plug connection.

    Feed every notification value to :meth:`apply_frame`.  Switch writes
    are only reflected in ``switch_states`` after a successful write ack
    (or a later read/heartbeat), matching the app's write-result flow;
    a failed ack leaves the previous state untouched.  The secret token
    is held for the check-secret frame but excluded from ``repr`` and
    must never be logged or put in diagnostics.
    """

    model: str
    verify_checksum: bool = True
    switch_states: tuple[bool, ...] | None = None
    electric: ElectricReading | None = None
    wifi_connected: bool | None = None
    authenticated: bool | None = None
    secret_token: bytes | None = field(default=None, repr=False)
    _pending_switch: tuple[bool, int | None] | None = field(
        default=None, repr=False
    )

    def __post_init__(self) -> None:
        self.model = _require_implementable(self.model).model

    # -- outbound helpers -------------------------------------------------
    def read_secret_key_frame(self) -> bytes:
        return build_read_secret_key_frame()

    def check_secret_key_frame(self) -> bytes:
        if self.secret_token is None:
            raise ValueError("no secret token stored for this plug yet")
        return build_check_secret_key_frame(self.secret_token)

    def switch_write_frame(self, on: bool, outlet: int | None = 0) -> bytes:
        frame = build_switch_write_frame(self.model, on, outlet)
        self._pending_switch = (on, outlet)
        return frame

    def switch_read_frame(self) -> bytes:
        return build_switch_read_frame(self.model)

    def electric_read_frame(self) -> bytes:
        if not capability_for(self.model).energy:
            raise ValueError(f"{self.model} has no evidenced energy reading")
        return build_electric_read_frame()

    # -- inbound ----------------------------------------------------------
    def apply_frame(self, frame: bytes) -> PlugEvent:
        parsed = try_parse_frame(frame, verify_checksum=self.verify_checksum)
        if parsed is None:
            return PlugEvent("invalid_frame")

        if parsed.pro_type == PRO_NOTIFY:
            note = parse_notify_frame(
                frame, verify_checksum=self.verify_checksum
            )
            if note.electric is not None:
                self.electric = note.electric
            if note.wifi_connected is not None:
                self.wifi_connected = note.wifi_connected
            return PlugEvent(
                f"notify_{note.kind}",
                electric=note.electric,
                wifi_connected=note.wifi_connected,
            )

        if parsed.pro_type == PRO_READ:
            if parsed.command_type == CMD_SWITCH:
                self.switch_states = parse_switch_frame(
                    self.model, frame, verify_checksum=self.verify_checksum
                )
                self._pending_switch = None
                return PlugEvent("switch_state", switch_states=self.switch_states)
            if parsed.command_type == CMD_READ_SECRET_KEY:
                token = parse_secret_key_response(
                    frame, verify_checksum=self.verify_checksum
                )
                if token is None:
                    return PlugEvent("secret_key_refused")
                self.secret_token = token
                return PlugEvent("secret_key", secret_token_received=True)
            if parsed.command_type == CMD_ELECTRIC_H5086:
                self.electric = parse_electric_payload(parsed.payload)
                return PlugEvent("electric", electric=self.electric)
            return PlugEvent("unknown_read")

        if parsed.pro_type == PRO_WRITE:
            success = parsed.payload[0] == 0
            if parsed.command_type == CMD_CHECK_SECRET_KEY:
                self.authenticated = success
                return PlugEvent("auth_result", write_success=success)
            if parsed.command_type == CMD_SWITCH:
                if success and self._pending_switch is not None:
                    on, outlet = self._pending_switch
                    count = capability_for(self.model).outlets or 1
                    states = list(self.switch_states or (False,) * count)
                    if outlet is None:
                        states = [on] * count
                    elif outlet < count:
                        states[outlet] = on
                    self.switch_states = tuple(states)
                self._pending_switch = None
                return PlugEvent(
                    "switch_write_result",
                    switch_states=self.switch_states,
                    write_success=success,
                )
            return PlugEvent("write_result", write_success=success)

        return PlugEvent("unknown_frame")
