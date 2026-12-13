"""Pure protocol grammar traced from the decompiled Govee Home APK.

Source: Govee Home 7.6.21-1119 decompiled reference (jadx-per-dex Java)
plus targeted older smali extracts (older H5901/H5127/H5129/H5089
packages that 7.6.21 no longer ships as dedicated packages).  Every
function here is a pure builder/parser: nothing in this module opens a
BLE session, discovers a device, or wires an entity.  APK grammar is
NOT hardware proof; live acquisition (gateway GATT identity, session
behaviour, steady-state polling) remains unproven and is deliberately
not claimed here.

Envelope (``BleUtils.p(pro, cmd, payload)``): 20 bytes, ``[pro, cmd]``,
payload at offset 2, zero padding, XOR of bytes 0..18 at byte 19.
Read pro is 0xAA, write pro is 0x33 (``AbsController(isWrite, ...)``).
Valid bytes of a reply are ``frame[2:19]`` unless a parser below says
otherwise (the gateway leak parsers consume ``frame[2:20]`` /
``frame[2:19]`` exactly as the APK does).
"""

from __future__ import annotations

from dataclasses import dataclass

PRO_READ = 0xAA
PRO_WRITE = 0x33
PRO_GATEWAY_REPORT = 0xEE
PRO_PAIR_INFO = 0xAC


def build_frame(pro: int, command: int, payload: bytes = b"") -> bytes:
    """20-byte XOR envelope, ``BleUtils.p`` semantics."""
    if len(payload) > 17:
        raise ValueError("payload does not fit the 20-byte envelope")
    frame = bytearray(20)
    frame[0] = pro & 0xFF
    frame[1] = command & 0xFF
    frame[2 : 2 + len(payload)] = payload
    checksum = 0
    for byte in frame[:19]:
        checksum ^= byte
    frame[19] = checksum
    return bytes(frame)


def _signed(byte: int) -> int:
    return byte - 256 if byte > 127 else byte


# ---------------------------------------------------------------------------
# Gateway sub-device types (base2newth/gwsub/SubCons.java, 7.6.21)
# ---------------------------------------------------------------------------

SUB_DEVICE_TYPE_SKUS: dict[int, str] = {
    1: "H5109",
    2: "H5059",
    3: "H5112",
    4: "H5830",
    5: "H5901",
    6: "R5112",
    7: "H5220",
    8: "H5310",
    12: "H5058",
    13: "H5058",
    241: "H5107",
}


# ---------------------------------------------------------------------------
# Leak sub-devices H5058 (type 12/13) and H5059/H5830 (type 2/4)
# base2newth/gwsub/ParseUtils4H5058.java
# base2newth/gwsub/ParseUtils4H5044SubLeak.java
# h5043/ble/H5043LeakageParse.java, h5043/ble/H5044LeakageParse.java
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LeakSubReading:
    sno: int
    device_type: int
    sku: str | None
    online: bool
    battery_percent: int
    # None when the layout carries no traced low-battery bit for this
    # device type (H5058 type 12: contact bits are type 13 only).
    # Unknown must never be reported as False ("not low" / "dry").
    is_low_battery: bool | None
    leak_status: int
    mute_level: int  # 0 mute, 1 low, 2 medium, 3 high (LeakSubInfo)
    # None when the wet/dry contact mapping is not traced for this
    # device type (H5058 type 12; ParseUtils4H5058 applies the
    # contact bits only to type 13, and no traced caller maps the
    # type-12 raw leak_status to wet/dry).
    up_leak: bool | None
    mid_leak: bool | None
    down_leak: bool | None
    leak_time_seconds: int | None
    soft_version: str | None
    hard_version: str | None
    signal: int
    low_bat_open: bool | None = None
    gateway_warning: bool | None = None
    set_mute_valid: bool | None = None
    set_bat_low_valid: bool | None = None
    leak_mode: int | None = None  # H5830: 0 water leak, 1 water level
    device_identifier: str | None = None


def _contact_bits(byte: int) -> dict[str, bool]:
    """``ParseUtils4H5058.a`` over ``BleUtils.e0`` (e0[0] is bit 0)."""
    return {
        "up": bool(byte & 0x01),
        "mid": bool(byte & 0x02),
        "down": bool(byte & 0x04),
        "low_bat_open": bool(byte & 0x08),
        "gateway_warning": not bool(byte & 0x10),
        "low_battery": bool(byte & 0x20),
        "set_bat_low_valid": not bool(byte & 0x40),
        "set_mute_valid": not bool(byte & 0x80),
    }


def _nibble_version(byte: int) -> str:
    return f"{byte >> 4}.{byte & 0x0F}"


def parse_h5058_valid_bytes(valid: bytes, *, common: bool) -> LeakSubReading:
    """H5058 common (``c``) / short (``d``) valid-bytes layout.

    [0] sno, [1] device type, [2] online(MSB)+battery(7 bits),
    [3] leak status, [4] mute level, [5] contact bits (type 13 only),
    [6:10] leak time big-endian, common adds [10] soft / [11] hard
    nibble versions, [12] signed signal.  For type 12 the contact
    fields and low-battery are ``None`` (unknown): the raw
    ``leak_status`` is retained, but no traced evidence maps it to
    wet/dry, so it must never be read as dry.
    """
    if len(valid) < 13:
        raise ValueError("H5058 valid bytes need at least 13 bytes")
    device_type = valid[1]
    contact = _contact_bits(valid[5]) if device_type == 13 else None
    return LeakSubReading(
        sno=valid[0],
        device_type=device_type,
        sku=SUB_DEVICE_TYPE_SKUS.get(device_type),
        online=bool(valid[2] & 0x80),
        battery_percent=valid[2] & 0x7F,
        is_low_battery=contact["low_battery"] if contact else None,
        leak_status=valid[3],
        mute_level=valid[4],
        up_leak=contact["up"] if contact else None,
        mid_leak=contact["mid"] if contact else None,
        down_leak=contact["down"] if contact else None,
        leak_time_seconds=int.from_bytes(valid[6:10], "big"),
        soft_version=_nibble_version(valid[10]) if common else None,
        hard_version=_nibble_version(valid[11]) if common else None,
        signal=_signed(valid[12]),
        low_bat_open=contact["low_bat_open"] if contact else None,
        gateway_warning=contact["gateway_warning"] if contact else None,
        set_mute_valid=contact["set_mute_valid"] if contact else None,
        set_bat_low_valid=contact["set_bat_low_valid"] if contact else None,
    )


def parse_h5058_report_add_valid_bytes(valid: bytes) -> LeakSubReading:
    """H5058 report-add layout (``ParseUtils4H5058.e``, EE 32 frames).

    [0:8] identifier (reversed colon hex, ``BleUtils.u0(bytes, false)``),
    [8] sno, [9] device type, [10] online+battery, [11] leak status,
    [12] mute level, [13] contact bits, [14] soft, [15] hard,
    [16] signed signal.  The APK sets leak time to "now"; that is a
    receive timestamp, not device data, so it is left ``None`` here.
    Battery is the low 7 bits of [10] whether online or offline
    (smali-verified 2026-12-13 review probe: offline report with
    battery field 50 yields 50, not 0).
    """
    if len(valid) < 17:
        raise ValueError("H5058 report-add valid bytes need 17 bytes")
    device_type = valid[9]
    online = bool(valid[10] & 0x80)
    contact = _contact_bits(valid[13]) if device_type == 13 else None
    return LeakSubReading(
        sno=valid[8],
        device_type=device_type,
        sku=SUB_DEVICE_TYPE_SKUS.get(device_type),
        online=online,
        battery_percent=valid[10] & 0x7F,
        is_low_battery=contact["low_battery"] if contact else None,
        leak_status=valid[11],
        mute_level=valid[12],
        up_leak=contact["up"] if contact else None,
        mid_leak=contact["mid"] if contact else None,
        down_leak=contact["down"] if contact else None,
        leak_time_seconds=None,
        soft_version=_nibble_version(valid[14]),
        hard_version=_nibble_version(valid[15]),
        signal=_signed(valid[16]),
        low_bat_open=contact["low_bat_open"] if contact else None,
        gateway_warning=contact["gateway_warning"] if contact else None,
        set_mute_valid=contact["set_mute_valid"] if contact else None,
        set_bat_low_valid=contact["set_bat_low_valid"] if contact else None,
        device_identifier=":".join(f"{b:02X}" for b in reversed(valid[0:8])),
    )


def parse_h5044_sub_leak_valid_bytes(valid: bytes) -> LeakSubReading:
    """H5059 (type 2) / H5830 (type 4) 17-byte layout.

    ``ParseUtils4H5044SubLeak``: [0] sno, [1] type, [2] online iff 0,
    [3] low-battery(MSB)+battery(7 bits), [4] soft, [5] hard,
    [6] signed signal, [7:11] leak time big-endian, [11] up leak,
    [12] down leak, [13] mute level, [14] leak status, [15] switch
    bits MSB-first: bit7 low-bat-open, bit6 inverted gateway warning,
    bit5 leak mode (type 4 only).  [16] is unused by the parser.
    """
    if len(valid) < 17:
        raise ValueError("H5044 sub-leak valid bytes need 17 bytes")
    device_type = valid[1]
    bits = valid[15]
    return LeakSubReading(
        sno=valid[0],
        device_type=device_type,
        sku=SUB_DEVICE_TYPE_SKUS.get(device_type),
        online=valid[2] == 0,
        battery_percent=valid[3] & 0x7F,
        is_low_battery=bool(valid[3] & 0x80),
        leak_status=valid[14],
        mute_level=valid[13],
        up_leak=bool(valid[11]),
        mid_leak=False,
        down_leak=bool(valid[12]),
        leak_time_seconds=int.from_bytes(valid[7:11], "big"),
        soft_version=_nibble_version(valid[4]),
        hard_version=_nibble_version(valid[5]),
        signal=_signed(valid[6]),
        low_bat_open=bool(bits & 0x80),
        gateway_warning=not bool(bits & 0x40),
        leak_mode=((bits >> 5) & 1) if device_type == 4 else None,
    )


def parse_gateway_leak_frame(frame: bytes, *, gateway_family: str) -> LeakSubReading | None:
    """Dispatch a 20-byte gateway leak frame as the APK does.

    ``gateway_family="h5043"`` (H5043LeakageParse): EE 34 / AA 04 ->
    H5058 short over ``frame[2:20]``; EE 32 -> H5058 report-add.
    ``gateway_family="h5044"`` (H5044LeakageParse): EE 34 / EE 32 /
    AA 04 -> H5044-sub layout over ``frame[2:19]``.
    EE 35 is an operation-result event, not a reading: returns None.
    Unknown headers return None.  No XOR check: the APK parsers do
    not verify one on this path.
    """
    if len(frame) != 20:
        return None
    header = (frame[0], frame[1])
    if header == (0xEE, 0x35):
        return None
    if gateway_family == "h5043":
        if header in ((0xEE, 0x34), (PRO_READ, 0x04)):
            return parse_h5058_valid_bytes(frame[2:20], common=False)
        if header == (0xEE, 0x32):
            return parse_h5058_report_add_valid_bytes(frame[2:20])
        return None
    if gateway_family == "h5044":
        if header in ((0xEE, 0x34), (0xEE, 0x32), (PRO_READ, 0x04)):
            return parse_h5044_sub_leak_valid_bytes(frame[2:19])
        return None
    raise ValueError(f"unknown gateway family {gateway_family!r}")


def build_leak_volume_frame(sno: int, level: int) -> bytes:
    """H5058 volume write (Controller4SetVolume4H5058New).

    Write command 8, payload ``[sno, 13, 2, level, 1]``; level
    0 mute / 1 low / 2 medium / 3 high.
    """
    if not 0 <= level <= 3:
        raise ValueError("volume level must be 0..3")
    return build_frame(PRO_WRITE, 8, bytes([sno & 0xFF, 13, 2, level, 1]))


# ---------------------------------------------------------------------------
# Gateway sub-device enumeration (h5043/ble/controller, 7.6.21)
# Compose4ReadSubDevices4H5044 + Controller4FactoryFlag (cmd 18) +
# Controller4SubDeviceNum (cmd 3) + Controller4SubDevicePairInfo4Bind
# (0xAC multi-read).  Pure builders/parsers only: the multi-frame
# reassembly and the gateway BLE session itself are not implemented.
# ---------------------------------------------------------------------------


def build_gateway_factory_flag_read() -> bytes:
    return build_frame(PRO_READ, 18)


def build_gateway_factory_flag_write() -> bytes:
    """Factory-flag reset write sent after pair-info enumeration."""
    return build_frame(PRO_WRITE, 18)


def parse_gateway_factory_flag(valid: bytes) -> bool:
    return bool(valid) and valid[0] == 1


def build_gateway_sub_device_num_read() -> bytes:
    return build_frame(PRO_READ, 3)


def parse_gateway_sub_device_num(valid: bytes) -> int:
    if not valid:
        raise ValueError("empty sub-device-num reply")
    return valid[0]


def build_gateway_pair_info_request() -> bytes:
    """0xAC subtype 1 payload [1] (Controller4SubDevicePairInfo4Bind)."""
    return build_frame(PRO_PAIR_INFO, 1, bytes([1]))


def build_gateway_matter_subs_request() -> bytes:
    """0xAC subtype 1 payload [2] (Message4ReadMatterSubs)."""
    return build_frame(PRO_PAIR_INFO, 1, bytes([2]))


@dataclass(frozen=True)
class GatewaySubDeviceRecord:
    sno: int
    device_type: int
    sku: str | None
    hard_version: str
    soft_version: str
    identifier: str


def parse_gateway_pair_info_records(valid: bytes) -> list[GatewaySubDeviceRecord]:
    """Reassembled pair-info valid bytes -> sub-device records.

    [0] record count, then count x 20-byte records: [0] sno,
    [1] device type, [2] hard nibbles, [3] soft nibbles,
    [4:20] identifier forward colon hex (``BleUtils.u0(bytes, true)``).
    Truncated trailing records are dropped, matching the APK loop
    bound; a count larger than the data yields only whole records.
    """
    if not valid:
        return []
    count = valid[0]
    records: list[GatewaySubDeviceRecord] = []
    offset = 1
    for _ in range(count):
        record = valid[offset : offset + 20]
        if len(record) < 20:
            break
        records.append(
            GatewaySubDeviceRecord(
                sno=record[0],
                device_type=record[1],
                sku=SUB_DEVICE_TYPE_SKUS.get(record[1]),
                hard_version=_nibble_version(record[2]),
                soft_version=_nibble_version(record[3]),
                identifier=":".join(f"{b:02X}" for b in record[4:20]),
            )
        )
        offset += 20
    return records


# ---------------------------------------------------------------------------
# H5901 sprinkler (targeted smali com/govee/h5901 + gwcommon IoT handler)
# Direct-BLE read controllers and the valve toggle are pure grammar
# here.  Do NOT wire valve control live without fail-safe/hardware
# proof: a stuck-open valve floods.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class H5901IotStatus:
    sno: int
    online: bool
    battery_percent: int
    signal: int


def parse_h5901_iot_status(raw: bytes) -> H5901IotStatus:
    """gwcommon/H5901IotHandler (sub-device type 5) raw IoT bytes."""
    if len(raw) < 9:
        raise ValueError("H5901 IoT status needs at least 9 bytes")
    return H5901IotStatus(
        sno=raw[2],
        online=raw[4] == 0,
        battery_percent=raw[5],
        signal=_signed(raw[8]),
    )


H5901_READ_COMMANDS = {
    "water_status": 1,  # Controller4ReadWaterStatus
    "amount_water": 2,  # Controller4ReadAmountWater
    "water_flow": 3,  # Controller4ReadWaterFlow
    "battery": 8,  # Controller4ReadBattery
}


def build_h5901_read_frame(name: str) -> bytes:
    return build_frame(PRO_READ, H5901_READ_COMMANDS[name])


def build_h5901_gateway_status_read(sno: int) -> bytes:
    """GwReadStatusController: read command 4, payload [sno]."""
    return build_frame(PRO_READ, 4, bytes([sno & 0xFF]))


def build_h5901_valve_frame(on: bool, duration_minutes: int = 0) -> bytes:
    """Controller4ToggleValve: write command 1.

    The wire duration is **device minutes**, not seconds: the APK
    combines its hours/minutes fields as total minutes
    (``hours * 60 + minutes`` in ``WaterStatusView`` /
    ``Controller4ToggleValve``) and ``H5901Utils.y`` writes that
    total as a 2-byte little-endian value; the APK likewise
    renders raw values under 60 as MIN and larger ones as
    hours/minutes.  So a raw value of 1 means one minute and 30
    means thirty minutes -- writing a seconds count here would
    run the valve 60x too long.  There is no evidenced
    sub-minute encoding, so none is guessed: callers with a
    seconds-facing API must convert deliberately (see
    ``h5901_valve``) and refuse non-multiples of 60.

    On: payload ``[1] + duration_minutes`` little-endian.
    Off: payload ``[0, 0, 0]`` (duration must be 0).
    """
    if (
        not isinstance(duration_minutes, int)
        or isinstance(duration_minutes, bool)
        or not 0 <= duration_minutes <= 0xFFFF
    ):
        raise ValueError(
            "H5901 duration_minutes must be an int in 0..65535 "
            f"(device minutes), got {duration_minutes!r}"
        )
    if not on:
        if duration_minutes != 0:
            raise ValueError(
                "H5901 close frame carries no duration; "
                f"duration_minutes must be 0, got {duration_minutes!r}"
            )
        return build_frame(PRO_WRITE, 1, bytes([0, 0, 0]))
    return build_frame(
        PRO_WRITE, 1, bytes([1]) + duration_minutes.to_bytes(2, "little")
    )


# ---------------------------------------------------------------------------
# H5127 extras (targeted smali com/govee/h5127/ble/controller)
# Direct-BLE function controllers; staging previously recorded these
# as IoT/source-only.  Pure builders only.
# ---------------------------------------------------------------------------


def build_h5127_radar_sensitivity_read() -> bytes:
    """Controller4RadarSensitivity read: command 0x1A, payload [4]."""
    return build_frame(PRO_READ, 0x1A, bytes([4]))


def _settings_byte(value: int, name: str) -> int:
    if type(value) is not int or not 0 <= value <= 0xFF:
        raise ValueError(f"{name} must be an int in 0..255")
    return value


def build_h5127_radar_sensitivity_write(value: int) -> bytes:
    """Write ``33 1A 04 <value>``; value is one raw byte.

    No UI range/unit for the byte is in the traced evidence, so
    out-of-byte values refuse instead of being masked/truncated.
    """
    return build_frame(
        PRO_WRITE, 0x1A, bytes([4, _settings_byte(value, "radar sensitivity")]))


def parse_h5127_radar_sensitivity(valid: bytes) -> int:
    """Radar sensitivity from an ``AA 1A`` reply's valid bytes.

    Layout is the status-frame layout already parsed in
    ``sensor_family_protocol.parse_h5127_status_frames``: valid[0]
    is the selector 4 and the value is valid[3].  Anything else
    refuses -- a reply that does not match is not a readback.
    """
    if len(valid) < 4 or valid[0] != 4:
        raise ValueError("not an H5127 radar-sensitivity reply")
    return valid[3]


def build_h5127_only_identify_human_read() -> bytes:
    """Controller4OnlyIdfHuman read: command 0x1F, no payload."""
    return build_frame(PRO_READ, 0x1F)


def build_h5127_only_identify_human_write(on: bool) -> bytes:
    if type(on) is not bool:
        raise ValueError("only-identify-human must be a bool")
    return build_frame(PRO_WRITE, 0x1F, bytes([1, 1 if on else 0]))


def parse_h5127_only_identify_human(valid: bytes) -> bool:
    """Only-identify-human from an ``AA 1F`` reply: valid[0] in {0, 1}.

    This is the status-frame field (valid[0] == 1 means on); an
    unknown byte refuses instead of reading as off.
    """
    if not valid or valid[0] not in (0, 1):
        raise ValueError("not an H5127 only-identify-human reply")
    return valid[0] == 1


def build_h5127_config_params_read() -> bytes:
    """Controller4ConfigParams read: command 5, payload [1]."""
    return build_frame(PRO_READ, 5, bytes([1]))


@dataclass(frozen=True)
class H5127ConfigParams:
    """Cmd-5 config triple, in wire order.

    The status-frame parser labels these positions check_distance /
    no_human_judge_time / has_human_judge_time.  Investigation
    2026-12-13 (H5127ParseUtils.b): the config triple is three
    UNSIGNED big-endian 16-bit values -- the earlier signed
    reading here was wrong; signedness follows the specific
    parser, and this one is unsigned.  Units are not traced.
    """

    check_distance: int
    no_human_judge_time: int
    has_human_judge_time: int


def build_h5127_config_params_write(a: int, b: int, c: int) -> bytes:
    """Payload [1] + three unsigned 16-bit big-endian values.

    The wire bytes are the same BE16 either way; the range guard
    follows the unsigned parser (H5127ParseUtils.b), so values
    above 32767 are valid raw values and negatives refuse
    instead of wrapping.
    """
    for value in (a, b, c):
        if type(value) is not int or not 0 <= value <= 0xFFFF:
            raise ValueError("config params must be unsigned 16-bit ints")
    payload = bytes([1]) + b"".join(
        value.to_bytes(2, "big") for value in (a, b, c)
    )
    return build_frame(PRO_WRITE, 5, payload)


def parse_h5127_config_params(valid: bytes) -> H5127ConfigParams:
    """Config triple from an ``AA 05`` reply: valid[0] == 1, then
    three big-endian 16-bit values at valid[1:7]."""
    if len(valid) < 7 or valid[0] != 1:
        raise ValueError("not an H5127 config-params reply")
    values = [
        int.from_bytes(valid[offset:offset + 2], "big")
        for offset in (1, 3, 5)
    ]
    return H5127ConfigParams(*values)


@dataclass(frozen=True)
class H5127TeRange:
    """Target-exclusion range raw fields (Controller4TeRange).

    ``valid`` is the device validity flag; when it is false the
    APK parsers return (False, -1, -1) and the field values
    carry no meaning.  No unit or exclusion semantics are
    traced, so the fields stay raw and unnamed beyond position.
    """

    valid: bool
    field_1: int
    field_2: int


def build_h5127_te_range_read() -> bytes:
    """Controller4TeRange read: command 5, payload [3]."""
    return build_frame(PRO_READ, 5, bytes([3]))


def build_h5127_te_range_write(field_1: int, field_2: int) -> bytes:
    """Payload [3, 0, valid=1, field_1 BE16, field_2 BE16].

    The APK companion sets valid=1 only when both inputs are
    >= 0 and silently zeroes both fields otherwise; this
    builder refuses negative/out-of-range inputs instead of
    sending a zeroed range the caller did not ask for.
    """
    for value in (field_1, field_2):
        if type(value) is not int or not 0 <= value <= 0xFFFF:
            raise ValueError(
                "te-range fields must be unsigned 16-bit ints")
    payload = (bytes([3, 0, 1]) + field_1.to_bytes(2, "big")
               + field_2.to_bytes(2, "big"))
    return build_frame(PRO_WRITE, 5, payload)


def parse_h5127_te_range_read(valid: bytes) -> H5127TeRange:
    """TeRange from an ``AA 05`` read reply (H5127ParseUtils.i).

    Validity is valid[2] == 1 (valid[0] is the selector 3);
    fields are unsigned BE16 at valid[3:5] and valid[5:7].
    Anything else is the APK's (False, -1, -1).
    """
    if len(valid) < 7 or valid[0] != 3 or valid[2] != 1:
        return H5127TeRange(False, -1, -1)
    return H5127TeRange(
        True,
        int.from_bytes(valid[3:5], "big"),
        int.from_bytes(valid[5:7], "big"),
    )


def parse_h5127_te_range_notify(valid: bytes) -> H5127TeRange:
    """TeRange from the 0x24 notification (H5127ParseUtils.g).

    Validity is valid[0] == 1 here -- a different offset from
    the read reply; applying one form's validity byte to the
    other misreads the range.  Fields are unsigned BE16 at
    valid[3:5] and valid[5:7]; otherwise (False, -1, -1).
    """
    if len(valid) < 7 or valid[0] != 1:
        return H5127TeRange(False, -1, -1)
    return H5127TeRange(
        True,
        int.from_bytes(valid[3:5], "big"),
        int.from_bytes(valid[5:7], "big"),
    )


# ---------------------------------------------------------------------------
# H5129 motion commands (targeted smali com/govee/h5121/ble/commV1)
# ---------------------------------------------------------------------------


def build_h5129_light_sensor_switch_read() -> bytes:
    """Command4H5129LiSenSwitch read: command 3."""
    return build_frame(PRO_READ, 3)


def build_h5129_light_sensor_switch_write(on: bool) -> bytes:
    if type(on) is not bool:
        raise ValueError("light-sensor switch must be a bool")
    return build_frame(PRO_WRITE, 3, bytes([1 if on else 0]))


def parse_h5129_light_sensor_switch(valid: bytes) -> bool:
    if not valid or valid[0] not in (0, 1):
        raise ValueError("not an H5129 light-sensor switch reply")
    return valid[0] == 1


# level -> sensitivity threshold byte (CommandDistanceLevel4H5129)
H5129_DISTANCE_THRESHOLDS = {0: 0x50, 1: 0x28, 2: 0x14}


def build_h5129_distance_level_read() -> bytes:
    return build_frame(PRO_READ, 1)


def build_h5129_distance_level_write(level: int) -> bytes:
    """Payload [threshold, pulse=1, window=0, level]."""
    if type(level) is not int or level not in H5129_DISTANCE_THRESHOLDS:
        raise ValueError("distance level must be 0, 1 or 2")
    return build_frame(
        PRO_WRITE, 1, bytes([H5129_DISTANCE_THRESHOLDS[level], 1, 0, level])
    )


@dataclass(frozen=True)
class H5129DistanceReply:
    sensitivity_threshold: int
    pulse_count_threshold: int
    window_time: int
    recorded_level: int
    level: int


def parse_h5129_distance_level(valid: bytes) -> H5129DistanceReply:
    if len(valid) < 4:
        raise ValueError("distance-level reply needs 4 valid bytes")
    threshold, pulse, window, recorded = valid[0], valid[1], valid[2], valid[3]
    level = recorded
    if pulse == 1 and window == 0:
        for candidate, byte in H5129_DISTANCE_THRESHOLDS.items():
            if threshold == byte:
                level = candidate
                break
    if level not in H5129_DISTANCE_THRESHOLDS:
        # Neither the recorded level nor the threshold byte names a
        # known level: refuse instead of publishing an invented one.
        raise ValueError(
            f"H5129 distance reply names no known level "
            f"(threshold={threshold}, recorded={recorded})")
    return H5129DistanceReply(threshold, pulse, window, recorded, level)


# ---------------------------------------------------------------------------
# H5089 night-light wake/sleep (targeted smali Controller4NlWakeUp /
# Controller4NlSleep over base2light WakeUpController/SleepController)
# Payloads carry RGB (3-byte big-endian) plus kelvin (2-byte
# little-endian, zero when the colour is not a colour temperature).
# The reply parsers in the APK ignore the kelvin bytes.
# ---------------------------------------------------------------------------


def _rgb_kelvin_tail(rgb: int, kelvin: int | None) -> bytes:
    if type(rgb) is not int or not 0 <= rgb <= 0xFFFFFF:
        raise ValueError("rgb must be an int in 0..0xFFFFFF")
    if kelvin is not None and (type(kelvin) is not int
                               or not 0 <= kelvin <= 0xFFFF):
        raise ValueError("kelvin must be an int in 0..65535 or None")
    tail = rgb.to_bytes(3, "big")
    tail += (kelvin or 0).to_bytes(2, "little")
    return tail


def build_h5089_night_light_wake_read() -> bytes:
    return build_frame(PRO_READ, 0x29)


def build_h5089_night_light_wake_write(
    *,
    enable: int,
    end_brightness: int,
    wake_hour: int,
    wake_minute: int,
    repeat: int,
    wake_time: int,
    extra: int,
    rgb: int,
    kelvin: int | None = None,
) -> bytes:
    """12-byte payload: [enable, endBri, hour, min, repeat, wakeTime,
    extra, RGB(3 BE), kelvin(2 LE)].  ``extra`` is the H5089-specific
    field after wakeTime; its UI meaning was not traced."""
    head = bytes(
        [
            _settings_byte(enable, "enable"),
            _settings_byte(end_brightness, "end_brightness"),
            min(max(_settings_byte(wake_hour, "wake_hour"), 0), 23),
            min(max(_settings_byte(wake_minute, "wake_minute"), 0), 59),
            _settings_byte(repeat, "repeat"),
            _settings_byte(wake_time, "wake_time"),
            _settings_byte(extra, "extra"),
        ]
    )
    return build_frame(PRO_WRITE, 0x29, head + _rgb_kelvin_tail(rgb, kelvin))


def parse_h5089_night_light_wake(valid: bytes) -> dict[str, int]:
    if len(valid) < 10:
        raise ValueError("wake reply needs at least 10 valid bytes")
    return {
        "enable": valid[0],
        "end_brightness": valid[1],
        "wake_hour": min(valid[2], 23),
        "wake_minute": min(valid[3], 59),
        "repeat": valid[4],
        "wake_time": valid[5],
        "extra": valid[6],
        "rgb": int.from_bytes(valid[7:10], "big"),
        # APK reply parser ignores kelvin; kept here so a
        # read-merge-write preserves it instead of zeroing it.
        "kelvin": (int.from_bytes(valid[10:12], "little")
                   if len(valid) >= 12 else 0),
    }


def build_h5089_night_light_sleep_read() -> bytes:
    return build_frame(PRO_READ, 0x28)


def build_h5089_night_light_sleep_write(
    *,
    enable: int,
    start_brightness: int,
    close_time: int,
    cur_time: int,
    extra: int,
    rgb: int,
    kelvin: int | None = None,
) -> bytes:
    """10-byte payload: [enable, startBri, closeTime, curTime, extra,
    RGB(3 BE), kelvin(2 LE)]."""
    head = bytes(
        [
            _settings_byte(enable, "enable"),
            _settings_byte(start_brightness, "start_brightness"),
            _settings_byte(close_time, "close_time"),
            _settings_byte(cur_time, "cur_time"),
            _settings_byte(extra, "extra"),
        ]
    )
    return build_frame(PRO_WRITE, 0x28, head + _rgb_kelvin_tail(rgb, kelvin))


def parse_h5089_night_light_sleep(valid: bytes) -> dict[str, int]:
    if len(valid) < 8:
        raise ValueError("sleep reply needs at least 8 valid bytes")
    return {
        "enable": valid[0],
        "start_brightness": valid[1],
        "close_time": valid[2],
        "cur_time": valid[3],
        "extra": valid[4],
        "rgb": int.from_bytes(valid[5:8], "big"),
        "kelvin": (int.from_bytes(valid[8:10], "little")
                   if len(valid) >= 10 else 0),
    }


# ---------------------------------------------------------------------------
# H5310 pool warning close (base2newth/gwsub/Controller4H5310CloseWarn)
# ---------------------------------------------------------------------------


def build_h5310_close_warn_frame(close: bool) -> bytes:
    """Write command 22, payload [1, 1, 0] to close / [1, 2, 1] to open."""
    return build_frame(PRO_WRITE, 22, bytes([1, 1, 0] if close else [1, 2, 1]))


# ---------------------------------------------------------------------------
# H6138 family mode (h613839/ble Mode/ModeController over
# base2light AbsModeController, command 5).  Staging carries H6138
# only as a legacy generic RGB row; scene/music sub-modes below are
# the APK grammar that row lacks.  Pure builders/parsers only.
# ---------------------------------------------------------------------------


def build_h6138_mode_read() -> bytes:
    """AbsModeController read: command 5, payload [1]."""
    return build_frame(PRO_READ, 5, bytes([1]))


def build_h6138_scene_frame(scene: int) -> bytes:
    """SubModeScenes: payload [4, scene LE16]."""
    return build_frame(PRO_WRITE, 5, bytes([4]) + scene.to_bytes(2, "little"))


def parse_h6138_scene(valid: bytes) -> int:
    """Valid bytes [4, scene LE16]: scene at [1:3]."""
    if len(valid) < 3:
        raise ValueError("scene reply needs 3 valid bytes")
    return int.from_bytes(valid[1:3], "little", signed=True)


def build_h6138_music_frame(
    sensitivity: int, *, auto_color: bool, rgb: int | None = None
) -> bytes:
    """SubModeMusic: payload [3, 0 if auto_color else 1, sensitivity
    clamped 0..99] plus RGB bytes when not auto_color."""
    payload = bytes([3, 0 if auto_color else 1, min(max(sensitivity, 0), 99)])
    if not auto_color:
        if rgb is None:
            raise ValueError("rgb required when auto_color is False")
        payload += (rgb & 0xFFFFFF).to_bytes(3, "big")
    return build_frame(PRO_WRITE, 5, payload)


def parse_h6138_music(valid: bytes) -> dict[str, int | bool | None]:
    """Valid bytes [3, flag, sensitivity, RGB?]."""
    if len(valid) < 3:
        raise ValueError("music reply needs at least 3 valid bytes")
    auto = valid[1] == 0
    return {
        "auto_color": auto,
        "sensitivity": min(valid[2], 99),
        "rgb": None if auto or len(valid) < 6 else int.from_bytes(valid[3:6], "big"),
    }
