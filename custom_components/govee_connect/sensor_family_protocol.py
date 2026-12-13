"""Pure parsers for Govee sensor families missing from ``sensor_protocol``.

Evidence is the decompiled Govee Home APK in the handoff zip (read as data;
nothing was run).  Class names below are the exact APK classes each layout
was taken from.  No Home Assistant imports, no transport, no hardware claim:
these functions only decode bytes a caller already received.

Implemented, because the APK gives an exact layout:

* H5053 -- ``com.govee.widget.view.temHumDevice.ble.H50ThBroadParseImp``
  ``supportSku()`` lists H5071/H5051/H5053/H5052/H5074 for one parser.
* H5111 / H5171 / H5220 -- ``...ble.H51ThBroadParseImp.supportSku()`` lists
  them with H5100-H5105/H5108/H5110/H5174/H5177 for one parser.
* R5112 -- ``...ble.H5112ThBroadParseImp.supportSku()`` = H5112, R5112.
* H5107 gateway sub-sensors -- ``...ble.H5107BroadParseImp`` (advertisement,
  two 10-byte slots) and ``com.govee.base2newth.gwsub.BcInfo4Th`` /
  ``Info4ThWithCali`` (10/17-byte valid-bytes frames), device type 0xF1
  (``gwsub.ThSubCons``: 1=H5109, 241=H5107, 8=H5310).
* H5109 / H5310 pool sub-devices -- ``gwsub.ParseUtils4H5109`` /
  ``ParseUtils4H5310`` 17-byte valid-bytes frames, plus the widget
  scan-record form (``...ble.H5109BroadParseImp``: bytes 31..47 of a
  62-byte scan record; ``ParseUtils4H5310.b`` does the same).
* H5107/H5109 warning ranges -- ``gwsub.ParseUtils4H5107`` /
  ``ParseUtils4H5109.b``, dispatched in
  ``com.govee.thnew.ui.op.IotOpManager`` (type 3 = temperature range,
  type 4 = humidity range for H5107; type 0 = temperature for H5109).
* H5127 presence extras -- ``com.govee.h5127.utils.H5127ParseUtils``
  IoT/GATT status frames (``parseIotStatus4Detail``).  The advertisement
  itself is already parsed in ``sensor_protocol``; these are the
  config/status fields behind it, not a new advertisement layout.

Deliberately NOT implemented here (see inventory-sensors-lan.md): leak
detectors H5054/H5058/H5059/H5830 (gateway sub-devices, no BLE
advertisement parser in the APK evidence), H5210 (catalogue only),
H5192/H5194/H5196/H5199/H5610 meat thermometers (no broadcast parser
found), H5023/H5024/H5026 (discontinued, no layout extracted), and any
button model beyond H5122/H5125/H5126/H5130 (none exists in the APK
catalogue; those are already parsed as encrypted events).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
import re
import struct

__all__ = [
    "NEW_CLIMATE_MODELS",
    "FamilyClimateAdvertisement",
    "parse_new_climate_advertisement",
    "DualProbeVariantAdvertisement",
    "parse_r5112_advertisement",
    "GatewaySubClimate",
    "parse_h5107_slot",
    "parse_h5107_advertisement",
    "extract_self_protocol_payload",
    "parse_h5107_scan_record",
    "H5107StatusFrame",
    "parse_h5107_status_frame",
    "PoolSubDevice",
    "parse_pool_subdevice_frame",
    "parse_pool_scan_record",
    "WarningRange",
    "parse_warning_range",
    "PresenceStatus",
    "parse_h5127_status_frames",
    "presence_radar_sensitivity_allowed",
    "GatewaySubTracker",
    "FAMILY_SENSOR_MODELS",
    "SUB_SENSOR_FRESHNESS_SECONDS",
    "FamilySensorState",
    "FamilySensorTracker",
    "FamilyEntityDescriptor",
    "family_entity_descriptors",
    "family_state_value",
    "SourceOnlyBoundary",
    "SOURCE_ONLY_BOUNDARIES",
    "SourceOnlyAcquisitionError",
    "source_only_boundary",
    "require_live_acquisition",
    "SENSOR_GAP_MODELS",
    "gap_boundaries_for_model",
    "sensor_gap_model_from_ble_name",
    "build_gateway_subdevice_info_request",
    "build_gateway_warning_request",
    "extract_gateway_reply_valid_bytes",
]

# ---------------------------------------------------------------------------
# Shared packed temperature/humidity (IThBroadParse.parseThValue /
# BleUtils.parseTemHumBy3Bytes): 3 bytes, top bit = negative temperature,
# remaining 23 bits = temperature_tenths * 1000 + humidity_tenths.
# ---------------------------------------------------------------------------


def _packed_temp_humidity(data: bytes) -> tuple[float, float]:
    value = int.from_bytes(data[:3], "big")
    magnitude = value & 0x7FFFFF
    temperature = (magnitude // 1000) / 10.0
    if value & 0x800000:
        temperature = -temperature
    return temperature, (magnitude % 1000) / 10.0


def _model_in_name(name: str | None, models: frozenset[str]) -> str | None:
    if not name:
        return None
    normalized = name.upper()
    for model in sorted(models):
        if model in normalized:
            return model
    return None


# ---------------------------------------------------------------------------
# H5053 (H50 layout) and H5111/H5171/H5220 (H51 layout)
# ---------------------------------------------------------------------------

_H50_NEW_MODELS = frozenset({"H5053"})
_H51_NEW_MODELS = frozenset({"H5111", "H5171", "H5220"})
NEW_CLIMATE_MODELS = _H50_NEW_MODELS | _H51_NEW_MODELS


@dataclass(frozen=True, slots=True)
class FamilyClimateAdvertisement:
    model: str
    temperature_c: float
    humidity_pct: float
    battery_pct: int


def parse_new_climate_advertisement(
    name: str | None, manufacturer_data: Mapping[int, bytes]
) -> FamilyClimateAdvertisement | None:
    """Decode H5053 / H5111 / H5171 / H5220 advertisements, name-gated.

    H5053 (H50ThBroadParseImp): manufacturer payload offsets are the ones
    that parser reads after the 0x88EC company flag -- temperature
    little-endian int16 hundredths at [1:3], humidity little-endian
    hundredths at [3:5], battery at [5].  The APK reads a 7-byte window
    from a 62-byte scan record, so the exact manufacturer-payload length
    is not stated; at least 6 bytes are required here and the offsets are
    exact.  All-0xFF temperature/humidity is the APK's invalid marker.

    H5111/H5171/H5220 (H51ThBroadParseImp): packed 3-byte
    temperature/humidity at [2:5], battery at [5] with the top bit as the
    error flag, in a 6- or 8-byte payload -- the same offsets/lengths the
    existing parser uses for the other SKUs in that supportSku() list.
    """
    model = _model_in_name(name, NEW_CLIMATE_MODELS)
    if model is None:
        return None
    for payload in manufacturer_data.values():
        if model in _H50_NEW_MODELS:
            if len(payload) < 6 or payload[1:5] == b"\xff\xff\xff\xff":
                continue
            temp_raw, hum_raw = struct.unpack("<hh", payload[1:5])
            temperature, humidity, battery = temp_raw / 100, hum_raw / 100, payload[5]
            error = False
        else:
            if len(payload) not in (6, 8):
                continue
            temperature, humidity = _packed_temp_humidity(payload[2:5])
            battery, error = payload[5] & 0x7F, bool(payload[5] & 0x80)
        if error or not -40 <= temperature <= 100 or not 0 <= humidity <= 100:
            continue
        if not 0 <= battery <= 100:
            continue
        return FamilyClimateAdvertisement(model, temperature, humidity, battery)
    return None


# ---------------------------------------------------------------------------
# R5112 (H5112 dual-probe layout, second SKU in supportSku())
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class DualProbeVariantAdvertisement:
    model: str
    probe: int
    temperature_c: float
    humidity_pct: float | None
    battery_pct: int


def parse_r5112_advertisement(
    name: str | None, manufacturer_data: Mapping[int, bytes]
) -> DualProbeVariantAdvertisement | None:
    """Decode an R5112 advertisement (H5112ThBroadParseImp layout).

    8-byte payload: packed temperature/humidity at [2:5], battery at [5],
    probe selector at [7] whose top two bits are 01 for probe 1 and 10
    for probe 2 (0x41 / 0x82 in the reference parser).  Humidity is only
    meaningful on the probe-1 packet.
    """
    if not name or "R5112" not in name.upper():
        return None
    for payload in manufacturer_data.values():
        if len(payload) != 8:
            continue
        probe = {0x41: 1, 0x82: 2}.get(payload[7])
        if probe is None:
            continue
        temperature, humidity = _packed_temp_humidity(payload[2:5])
        battery, error = payload[5] & 0x7F, bool(payload[5] & 0x80)
        if error or not -40 <= temperature <= 100 or not 0 <= humidity <= 100:
            continue
        return DualProbeVariantAdvertisement(
            "R5112", probe, temperature, humidity if probe == 1 else None, battery
        )
    return None


# ---------------------------------------------------------------------------
# H5107 gateway sub-sensors
# ---------------------------------------------------------------------------

H5107_DEVICE_TYPE = 0xF1  # ThSubCons: 241 -> "H5107"


@dataclass(frozen=True, slots=True)
class GatewaySubClimate:
    """One H5107 sub-sensor slot (BcInfo4Th.Companion.a)."""

    sno: int
    device_type: int
    online: bool
    battery_pct: int | None  # None when the epoch field is invalid (APK: -1)
    temperature_c: float | None  # None on the all-0xFF marker (APK: -10000)
    humidity_pct: float | None
    epoch_seconds: int | None


def parse_h5107_slot(frame: bytes) -> GatewaySubClimate | None:
    """Decode one 10-byte H5107 slot.

    Layout (BcInfo4Th / H5107BroadParseImp.a): [0] sno, [1] device type
    (must be 0xF1), [2] online bit 7 + battery low 7 bits, [3:6] packed
    temperature/humidity, [6:10] big-endian epoch seconds.  An all-0xFF
    or all-zero epoch invalidates battery and epoch in the APK; the
    widget parser drops such a slot entirely, BcInfo4Th keeps it with
    battery -1 -- this parser keeps it with ``None`` fields.
    """
    if len(frame) != 10 or frame == b"\xff" * 10 or frame[1] != H5107_DEVICE_TYPE:
        return None
    if frame[3:6] == b"\xff\xff\xff":
        temperature = humidity = None
    else:
        temperature, humidity = _packed_temp_humidity(frame[3:6])
    epoch_raw = frame[6:10]
    if epoch_raw in (b"\xff\xff\xff\xff", b"\x00\x00\x00\x00"):
        battery = epoch = None
    else:
        battery, epoch = frame[2] & 0x7F, int.from_bytes(epoch_raw, "big")
    return GatewaySubClimate(
        sno=frame[0],
        device_type=frame[1],
        online=bool(frame[2] & 0x80),
        battery_pct=battery,
        temperature_c=temperature,
        humidity_pct=humidity,
        epoch_seconds=epoch,
    )


def parse_h5107_advertisement(
    name: str | None, manufacturer_data: Mapping[int, bytes]
) -> tuple[GatewaySubClimate, ...]:
    """Decode the two sub-sensor slots in an H5107 advertisement.

    H5107BroadParseImp.parse extracts the self-protocol AD value with
    BleUtils.parseScanRecord4SelfProtocols (company id included, so slot
    offsets 6 and 16 there are manufacturer-payload offsets 4 and 14)
    and requires at least 27 bytes there, i.e. a manufacturer payload of
    at least 24 bytes.  Bytes [0:4] of the payload are a header the APK
    does not interpret in this parser.
    """
    if not name or "H5107" not in name.upper():
        return ()
    slots: list[GatewaySubClimate] = []
    for payload in manufacturer_data.values():
        if len(payload) < 24:
            continue
        for offset in (4, 14):
            slot = parse_h5107_slot(payload[offset : offset + 10])
            if slot is not None:
                slots.append(slot)
        if slots:
            break
    return tuple(slots)


def extract_self_protocol_payload(scan_record: bytes) -> bytes | None:
    """BleUtils.parseScanRecord4SelfProtocols, bounds-checked.

    Walks AD structures in the first 62 bytes; the first structure with
    length >= 6 and type 0xFF (manufacturer specific) is returned
    starting at its company id, with the APK's length (which includes
    one byte past the structure -- preserved here so offsets match).
    """
    index = 0
    while index < 62 and index + 1 < len(scan_record):
        length = scan_record[index]
        if length >= 6 and scan_record[index + 1] == 0xFF:
            if len(scan_record) > index + 1 + length:
                return bytes(scan_record[index + 2 : index + 2 + length])
            return None
        if length == 0:
            return None
        index += length + 1
    return None


def parse_h5107_scan_record(scan_record: bytes) -> tuple[GatewaySubClimate, ...]:
    """H5107BroadParseImp.parse on a raw scan record (slots at 6 and 16)."""
    payload = extract_self_protocol_payload(scan_record)
    if payload is None or len(payload) < 27:
        return ()
    slots = [
        slot
        for offset in (6, 16)
        if (slot := parse_h5107_slot(payload[offset : offset + 10])) is not None
    ]
    return tuple(slots)


@dataclass(frozen=True, slots=True)
class H5107StatusFrame:
    """17-byte H5107 valid-bytes frame (Info4ThWithCali.Companion.a)."""

    sno: int
    online: bool
    battery_pct: int | None
    temperature_c: float | None
    humidity_pct: float | None
    epoch_seconds: int | None
    signal: int | None
    temperature_calibration_raw: int | None
    humidity_calibration_raw: int | None
    temperature_calibration_enabled: bool | None
    humidity_calibration_enabled: bool | None
    long_life_enabled: bool | None
    power_save: bool | None
    # APK Info4ThWithCali.gatewayWarning: !statusBitInfo[3]
    # (flags bit 0x08 clear).  None when epoch invalid/unset.
    gateway_warning: bool | None = None


def _calibration_pair(data: bytes) -> tuple[int, int]:
    """BleUtils.n0: top two bits are the two signs, rest packs two values."""
    value = int.from_bytes(
        bytes((data[0] & 0x3F, data[1], data[2])), "big"
    )
    temperature = value // 10000
    humidity = value % 10000
    if data[0] & 0x80:
        temperature = -temperature
    if data[0] & 0x40:
        humidity = -humidity
    return temperature, humidity


def parse_h5107_status_frame(frame: bytes) -> H5107StatusFrame | None:
    """Decode the 17-byte H5107 status frame.

    [0] sno, [1] 0xF1, [2] online+battery, [3:6] packed temp/humidity,
    [6:10] big-endian epoch, [12] signed signal, [13:16] calibration
    pair, [16] flags.  Flag bits (Info4ThWithCali.Companion.a via
    BleUtils.e0, LSB-first statusBitInfo): bit0 (0x01)
    temperature-calibration disabled, bit1 (0x02) long-life
    disabled, bit2 (0x04) humidity-calibration disabled, bit3
    (0x08) gateway-warning clear (gateway_warning = not bit3),
    bit7 (0x80) power-save.  Humidity calibration is bit2, not
    bit1 (the pre-audit code conflated it with long-life).  Bytes
    [10:12] are not read by the APK.  Calibration values are returned
    raw: the APK stores them without a scale this evidence proves.
    When the epoch is invalid the APK leaves every field after it unset.
    """
    if len(frame) != 17 or frame == b"\xff" * 17 or frame[1] != H5107_DEVICE_TYPE:
        return None
    if frame[3:6] == b"\xff\xff\xff":
        temperature = humidity = None
    else:
        temperature, humidity = _packed_temp_humidity(frame[3:6])
    epoch_raw = frame[6:10]
    if epoch_raw in (b"\xff\xff\xff\xff", b"\x00\x00\x00\x00"):
        return H5107StatusFrame(
            frame[0], bool(frame[2] & 0x80), None, temperature, humidity,
            None, None, None, None, None, None, None, None,
        )
    temp_cali, hum_cali = _calibration_pair(frame[13:16])
    flags = frame[16]
    return H5107StatusFrame(
        sno=frame[0],
        online=bool(frame[2] & 0x80),
        battery_pct=frame[2] & 0x7F,
        temperature_c=temperature,
        humidity_pct=humidity,
        epoch_seconds=int.from_bytes(epoch_raw, "big"),
        signal=struct.unpack("<b", frame[12:13])[0],
        temperature_calibration_raw=temp_cali,
        humidity_calibration_raw=hum_cali,
        temperature_calibration_enabled=not flags & 0x01,
        humidity_calibration_enabled=not flags & 0x04,
        long_life_enabled=not flags & 0x02,
        power_save=bool(flags & 0x80),
        gateway_warning=not flags & 0x08,
    )


# ---------------------------------------------------------------------------
# H5109 / H5310 pool sub-devices
# ---------------------------------------------------------------------------

_POOL_DEVICE_TYPES = {1: "H5109", 8: "H5310"}  # ThSubCons


@dataclass(frozen=True, slots=True)
class PoolSubDevice:
    """17-byte H5109/H5310 valid-bytes frame (ParseUtils4H5109/4H5310)."""

    model: str
    sno: int
    online_status: int
    battery_pct: int
    software_version: str
    hardware_version: str
    signal: int
    epoch_seconds: int
    temperature_c: float | None
    temperature_calibration_c: float | None
    power_save: bool
    # H5109 only (byte 16, bits 0/1 inverted):
    temperature_calibration_enabled: bool | None = None
    long_life_enabled: bool | None = None
    # H5310 only (byte 15 bits + packed third value, meaning unproven):
    gateway_warning: bool | None = None
    fahrenheit_open: bool | None = None
    close_warning_code: int | None = None
    packed_third_raw: float | None = None


def parse_pool_subdevice_frame(frame: bytes) -> PoolSubDevice | None:
    """Decode a 17-byte H5109 or H5310 frame, dispatched on device type.

    Shared header: [0] sno, [1] device type (1=H5109, 8=H5310),
    [2] online status, [3] battery (H5310: low 7 bits), [4]/[5]
    software/hardware version nibbles, [6] signed signal,
    [7:11] big-endian epoch seconds.
    H5109: temperature and calibration are little-endian int16
    hundredths at [11:13]/[13:15], power-save at [15]==1, flags at [16].
    H5310: [11:15] little-endian packed word -- temperature
    (bits 0-10)/10-40, calibration (bits 11-21)/10-40, third value
    (bits 22-31)/10, with 2047/1023 as null markers; flags at [15]
    (bit7 power-save, bit6 gateway warning, bit5 fahrenheit,
    bits 4-3 close-warning code).  The APK only applies H5310
    temperature/calibration when the epoch is positive.
    """
    if len(frame) != 17:
        return None
    model = _POOL_DEVICE_TYPES.get(frame[1])
    if model is None:
        return None
    epoch = int.from_bytes(frame[7:11], "big")
    common = dict(
        model=model,
        sno=frame[0],
        online_status=frame[2],
        software_version=f"{frame[4] >> 4}.{frame[4] & 0x0F}",
        hardware_version=f"{frame[5] >> 4}.{frame[5] & 0x0F}",
        signal=struct.unpack("<b", frame[6:7])[0],
        epoch_seconds=epoch,
    )
    if model == "H5109":
        temp_raw, cali_raw = struct.unpack("<hh", frame[11:15])
        return PoolSubDevice(
            **common,
            battery_pct=frame[3],
            temperature_c=temp_raw / 100,
            temperature_calibration_c=cali_raw / 100,
            power_save=frame[15] == 1,
            temperature_calibration_enabled=not frame[16] & 0x01,
            long_life_enabled=not frame[16] & 0x02,
        )
    packed = int.from_bytes(frame[11:15], "little")
    temp_bits, cali_bits, third_bits = packed & 2047, (packed >> 11) & 2047, (packed >> 22) & 1023
    flags = frame[15]
    return PoolSubDevice(
        **common,
        battery_pct=frame[3] & 0x7F,
        temperature_c=(temp_bits / 10 - 40) if epoch > 0 and temp_bits != 2047 else None,
        temperature_calibration_c=(cali_bits / 10 - 40) if epoch > 0 and cali_bits != 2047 else None,
        power_save=bool(flags & 0x80),
        gateway_warning=bool(flags & 0x40),
        fahrenheit_open=bool(flags & 0x20),
        close_warning_code=(flags >> 3) & 0x03,
        packed_third_raw=(third_bits / 10) if third_bits != 1023 else None,
    )


def parse_pool_scan_record(
    scan_record: bytes, *, sno: int | None = None
) -> PoolSubDevice | None:
    """Widget form: frame at bytes 31..47 of a >=62-byte scan record.

    H5109BroadParseImp and ParseUtils4H5310.b both copy exactly that
    window; the latter also requires a self-protocol AD structure and a
    matching sno.  No manufacturer-payload mapping is claimed: the APK
    evidence does not state where this window sits inside the
    manufacturer data a scanner reports.
    """
    if len(scan_record) < 62:
        return None
    frame = scan_record[31:48]
    if sno is not None and frame[0] != sno:
        return None
    return parse_pool_subdevice_frame(frame)


# ---------------------------------------------------------------------------
# Warning ranges (gateway sub-device frames)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class WarningRange:
    model: str
    kind: str  # "temperature" or "humidity"
    minimum_raw: int
    maximum_raw: int
    enabled: bool


def parse_warning_range(model: str, frame: bytes, *, sno: int) -> WarningRange | None:
    """Decode a 7-byte warning-range frame for H5107 or H5109.

    [0] sno (must match), [1] kind (H5107: 3=temperature, 4=humidity;
    H5109: 0=temperature), [2] enabled == 1, [3:5] minimum and [5:7]
    maximum as big-endian int16.  The APK rejects a range whose maximum
    is not greater than its minimum.  Values are raw: the APK stores
    them as temMax/temMin/humMax/humMin integers without a scale this
    evidence proves.
    """
    if len(frame) != 7 or frame[0] != sno:
        return None
    kinds = {"H5107": {3: "temperature", 4: "humidity"}, "H5109": {0: "temperature"}}
    kind = kinds.get(model, {}).get(frame[1])
    if kind is None:
        return None
    minimum, maximum = struct.unpack(">hh", frame[3:7])
    if maximum <= minimum:
        return None
    return WarningRange(model, kind, minimum, maximum, frame[2] == 1)


# ---------------------------------------------------------------------------
# H5127 presence extras (status frames, not the advertisement)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PresenceStatus:
    """Fields H5127ParseUtils.parseIotStatus4Detail extracts."""

    state_values: tuple[int, ...] = ()
    only_identify_human: bool | None = None
    check_distance: int | None = None
    no_human_judge_time: int | None = None
    has_human_judge_time: int | None = None
    target_exclusion_start: int | None = None
    target_exclusion_end: int | None = None
    radar_sensitivity: int | None = None


def _u16be(data: bytes, offset: int) -> int:
    return (data[offset] << 8) | data[offset + 1]


def _version_tuple(version: str | None) -> tuple[int, ...] | None:
    if not version:
        return None
    parts = version.strip().split(".")
    if not parts or not all(part.isdigit() for part in parts):
        return None
    return tuple(int(part) for part in parts)


def presence_radar_sensitivity_allowed(ble_software_version: str | None) -> bool:
    """APK gate: radar sensitivity only on BLE software >= 1.00.10.

    Compared numerically (``1.00.9`` < ``1.00.10``); a missing or
    unparseable version does not pass the gate.
    """
    parsed = _version_tuple(ble_software_version)
    return parsed is not None and parsed >= (1, 0, 10)


def parse_h5127_status_frames(
    frames: list[bytes] | tuple[bytes, ...],
    *,
    ble_software_version: str | None = None,
) -> PresenceStatus:
    """Decode H5127 status frames (20-byte, valid bytes at [2:19]).

    Frame byte [1] selects the field (H5127ParseUtils.e):
    1 = state triple ([valid0], u16be at valid[1:3], int32be at
    valid[6:10]); 0x1F = only-identify-human (valid[0]==1);
    5 with valid[0]==1 = check distance / no-human / has-human judge
    times (u16be at valid[1:3]/[3:5]/[5:7]); 5 with valid[0]==3 and
    valid[2]==1 = target-exclusion start/end (u16be at valid[3:5]/[5:7]);
    0x1A with valid[0]==4 = radar sensitivity at valid[3], gated in the
    APK on BLE software version >= "1.00.10" (pass it to apply the gate;
    without it the field is not decoded).
    """
    state: list[int] = []
    fields: dict[str, object] = {}
    for frame in frames:
        if len(frame) < 19:
            continue
        valid = frame[2:19]
        kind = frame[1]
        if kind == 1:
            state.extend(
                (valid[0], _u16be(valid, 1), int.from_bytes(valid[6:10], "big", signed=True))
            )
        elif kind == 0x1F:
            fields["only_identify_human"] = valid[0] == 1
        elif kind == 5 and valid[0] == 1:
            fields["check_distance"] = _u16be(valid, 1)
            fields["no_human_judge_time"] = _u16be(valid, 3)
            fields["has_human_judge_time"] = _u16be(valid, 5)
        elif kind == 5 and valid[0] == 3 and valid[2] == 1:
            fields["target_exclusion_start"] = _u16be(valid, 3)
            fields["target_exclusion_end"] = _u16be(valid, 5)
        elif (
            kind == 0x1A
            and valid[0] == 4
            and presence_radar_sensitivity_allowed(ble_software_version)
        ):
            fields["radar_sensitivity"] = valid[3]
    return PresenceStatus(state_values=tuple(state), **fields)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Stateful merge for gateway sub-sensors
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class GatewaySubTracker:
    """Retain the newest reading per sub-sensor sno.

    Advertisements repeat and the two H5107 slots rotate which physical
    sub-sensors they carry, so state is keyed by sno.  A reading with an
    older epoch than the retained one for the same sno is ignored; a
    reading without an epoch never replaces one that has it.  This is a
    caller-side merge policy, not a device behaviour claim.
    """

    _by_sno: dict[int, GatewaySubClimate] = field(default_factory=dict)
    _seen: dict[int, float] = field(default_factory=dict)

    def update(
        self,
        readings: tuple[GatewaySubClimate, ...] | list[GatewaySubClimate],
        *,
        now: float | None = None,
        max_age: float = 600.0,
    ) -> dict[int, GatewaySubClimate]:
        for reading in readings:
            previous = self._by_sno.get(reading.sno)
            if previous is not None:
                if reading.epoch_seconds is None and previous.epoch_seconds is not None:
                    continue
                if (
                    reading.epoch_seconds is not None
                    and previous.epoch_seconds is not None
                    and reading.epoch_seconds < previous.epoch_seconds
                ):
                    continue
            self._by_sno[reading.sno] = reading
            if now is not None:
                self._seen[reading.sno] = now
        if now is not None:
            self.prune(now=now, max_age=max_age)
        return dict(self._by_sno)

    def prune(self, *, now: float, max_age: float = 600.0) -> dict[int, GatewaySubClimate]:
        """Drop sub-sensors not seen within *max_age* (caller policy).

        Mirrors the rotating-probe freshness window in
        ``sensor_protocol.merge_probe_advertisements``: a sno absent from
        the current two slots is retained while fresh, then expires
        instead of reporting a stale reading forever.
        """
        for sno, seen in list(self._seen.items()):
            if now - seen > max_age:
                self._seen.pop(sno, None)
                self._by_sno.pop(sno, None)
        return dict(self._by_sno)

    @property
    def readings(self) -> dict[int, GatewaySubClimate]:
        return dict(self._by_sno)

    def remove(self, sno: int) -> None:
        """Drop one sub-sensor immediately (failed/removed leaf)."""
        self._by_sno.pop(sno, None)
        self._seen.pop(sno, None)


# ---------------------------------------------------------------------------
# Coordinator state + entity descriptors for H5107/H5109/H5310/H5127
#
# Pure (no HA imports) so the advertisement -> state -> entity-value path is
# unit-testable offline; passive_sensor_coordinator / sensor /
# binary_sensor are thin HA wrappers over this.
#
# Transport honesty (inventory 1.3/1.5/1.6): only the H5107 two-slot
# advertisement and the H5127 occupancy/motion advertisement have a proven
# manufacturer-payload layout.  H5107 status/warning frames, the pool
# 17-byte frames (scan-record window only; manufacturer-payload mapping
# unproven) and H5127 status frames arrive over GATT/IoT in the APK
# evidence, so they enter here through explicit ingest methods taking the
# exact frames -- no transport is invented and no cloud is used.
# ---------------------------------------------------------------------------

FAMILY_SENSOR_MODELS = frozenset({"H5107", "H5109", "H5310", "H5127"})

# Caller-side freshness for rotating groups (H5107 slots, pool sno),
# mirroring sensor_protocol.PROBE_FRESHNESS_SECONDS for H5184/H5198.
SUB_SENSOR_FRESHNESS_SECONDS = 600.0


@dataclass(frozen=True, slots=True)
class FamilySensorState:
    """Merged state for one H5107/H5109/H5310/H5127 device."""

    model: str
    sub_sensors: dict[int, GatewaySubClimate] = field(default_factory=dict)
    h5107_status: dict[int, H5107StatusFrame] = field(default_factory=dict)
    # (sno, kind) -> range; kind is "temperature" / "humidity".
    warnings: dict[tuple[int, str], WarningRange] = field(default_factory=dict)
    pool: dict[int, PoolSubDevice] = field(default_factory=dict)
    occupied: bool | None = None
    motion: bool | None = None
    presence_status: PresenceStatus | None = None
    ble_software_version: str | None = None


@dataclass(slots=True)
class FamilySensorTracker:
    """Stateful merge: rotating groups never wipe each other.

    Each ingest merges only the group it carries (one sno, one warning
    kind, one presence-status field set) into retained state, following
    the H5184/H5198 rotating-probe pattern.  Sub-sensor/pool readings
    expire after SUB_SENSOR_FRESHNESS_SECONDS without a refresh.
    """

    model: str
    _sub_tracker: GatewaySubTracker = field(default_factory=GatewaySubTracker)
    _status: dict[int, H5107StatusFrame] = field(default_factory=dict)
    _status_seen: dict[int, float] = field(default_factory=dict)
    _warnings: dict[tuple[int, str], WarningRange] = field(default_factory=dict)
    _pool: dict[int, PoolSubDevice] = field(default_factory=dict)
    _pool_seen: dict[int, float] = field(default_factory=dict)
    _occupied: bool | None = None
    _motion: bool | None = None
    _presence_status: PresenceStatus | None = None
    _ble_software_version: str | None = None
    _has_data: bool = False

    def __post_init__(self) -> None:
        self.model = self.model.strip().upper()

    @property
    def state(self) -> FamilySensorState | None:
        if not self._has_data:
            return None
        return FamilySensorState(
            model=self.model,
            sub_sensors=self._sub_tracker.readings,
            h5107_status=dict(self._status),
            warnings=dict(self._warnings),
            pool=dict(self._pool),
            occupied=self._occupied,
            motion=self._motion,
            presence_status=self._presence_status,
            ble_software_version=self._ble_software_version,
        )

    def _expire_status(self, now: float) -> None:
        for sno, seen in list(self._status_seen.items()):
            if now - seen > SUB_SENSOR_FRESHNESS_SECONDS:
                self._status_seen.pop(sno, None)
                self._status.pop(sno, None)

    @property
    def snos(self) -> set[int]:
        """Every sno with retained state in this tracker."""
        out = set(self._sub_tracker.readings)
        out |= set(self._status) | set(self._pool)
        out |= {sno for sno, _kind in self._warnings}
        return out

    def remove_sno(self, sno: int) -> None:
        """Invalidate every retained reading for one sno.

        Used when a gateway leaf's read fails, the leaf is removed
        from the enumeration, or its sno is reassigned to a
        different device: the old value must become unknown, never
        keep publishing as current.  Other snos are untouched and
        no freshness timestamp is refreshed.
        """
        self._sub_tracker.remove(sno)
        self._status.pop(sno, None)
        self._status_seen.pop(sno, None)
        self._pool.pop(sno, None)
        self._pool_seen.pop(sno, None)
        for key in [k for k in self._warnings if k[0] == sno]:
            del self._warnings[key]

    def remove_warning(self, sno: int, kind: str) -> None:
        """Drop one warning range (its read failed; do not go stale)."""
        self._warnings.pop((sno, kind), None)

    def _expire_pool(self, now: float) -> None:
        for sno, seen in list(self._pool_seen.items()):
            if now - seen > SUB_SENSOR_FRESHNESS_SECONDS:
                self._pool_seen.pop(sno, None)
                self._pool.pop(sno, None)

    # -- H5107 -------------------------------------------------------------
    def update_h5107_advertisement(
        self, name: str | None, manufacturer_data: Mapping[int, bytes], *, now: float
    ) -> FamilySensorState | None:
        if self.model != "H5107":
            return None
        slots = parse_h5107_advertisement(name, manufacturer_data)
        if not slots:
            return None
        self._sub_tracker.update(slots, now=now, max_age=SUB_SENSOR_FRESHNESS_SECONDS)
        self._expire_status(now)
        self._has_data = True
        return self.state

    def update_h5107_status_frame(
        self, frame: bytes, *, now: float
    ) -> FamilySensorState | None:
        if self.model != "H5107":
            return None
        status = parse_h5107_status_frame(frame)
        if status is None:
            return None
        previous = self._status.get(status.sno)
        if (
            previous is not None
            and status.epoch_seconds is not None
            and previous.epoch_seconds is not None
            and status.epoch_seconds < previous.epoch_seconds
        ):
            return self.state
        if (
            previous is not None
            and status.epoch_seconds is None
            and previous.epoch_seconds is not None
        ):
            return self.state
        self._status[status.sno] = status
        self._status_seen[status.sno] = now
        self._expire_status(now)
        # A status frame is also a current reading for that sub-sensor.
        self._sub_tracker.update(
            [
                GatewaySubClimate(
                    sno=status.sno,
                    device_type=H5107_DEVICE_TYPE,
                    online=status.online,
                    battery_pct=status.battery_pct,
                    temperature_c=status.temperature_c,
                    humidity_pct=status.humidity_pct,
                    epoch_seconds=status.epoch_seconds,
                )
            ],
            now=now,
            max_age=SUB_SENSOR_FRESHNESS_SECONDS,
        )
        self._has_data = True
        return self.state

    # -- warning ranges (H5107 / H5109) ------------------------------------
    def update_warning_range(
        self, frame: bytes, *, now: float
    ) -> FamilySensorState | None:
        if self.model not in ("H5107", "H5109") or not frame:
            return None
        warning = parse_warning_range(self.model, frame, sno=frame[0])
        if warning is None:
            return None
        # Keyed by (sno, kind): a temperature range never wipes humidity.
        self._warnings[(frame[0], warning.kind)] = warning
        self._has_data = True
        return self.state

    # -- pool (H5109 / H5310) ----------------------------------------------
    def _accept_pool(self, device: PoolSubDevice, *, now: float) -> FamilySensorState | None:
        if device.model != self.model:
            return None
        previous = self._pool.get(device.sno)
        if previous is not None and device.epoch_seconds < previous.epoch_seconds:
            return self.state
        self._pool[device.sno] = device
        self._pool_seen[device.sno] = now
        self._expire_pool(now)
        self._has_data = True
        return self.state

    def update_pool_frame(self, frame: bytes, *, now: float) -> FamilySensorState | None:
        device = parse_pool_subdevice_frame(frame)
        return self._accept_pool(device, now=now) if device is not None else None

    def update_pool_scan_record(
        self, scan_record: bytes, *, now: float, sno: int | None = None
    ) -> FamilySensorState | None:
        device = parse_pool_scan_record(scan_record, sno=sno)
        return self._accept_pool(device, now=now) if device is not None else None

    # -- presence (H5127) ----------------------------------------------------
    def update_presence(self, occupied: bool, motion: bool) -> FamilySensorState | None:
        if self.model != "H5127":
            return None
        self._occupied, self._motion = occupied, motion
        self._has_data = True
        return self.state

    def update_presence_status_frames(
        self,
        frames: list[bytes] | tuple[bytes, ...],
        *,
        ble_software_version: str | None = None,
    ) -> FamilySensorState | None:
        if self.model != "H5127":
            return None
        if ble_software_version is not None:
            self._ble_software_version = ble_software_version
        parsed = parse_h5127_status_frames(
            frames, ble_software_version=self._ble_software_version
        )
        previous = self._presence_status or PresenceStatus()
        # Rotating kinds: only fields this batch carries replace retained
        # ones.  Radar sensitivity is firmware-gated: below the gate (or
        # version unknown) it is cleared, never retained from an earlier
        # batch decoded under a different version claim.
        radar = (
            parsed.radar_sensitivity
            if presence_radar_sensitivity_allowed(self._ble_software_version)
            else None
        )
        if radar is None and parsed.radar_sensitivity is None:
            radar = (
                previous.radar_sensitivity
                if presence_radar_sensitivity_allowed(self._ble_software_version)
                else None
            )
        self._presence_status = PresenceStatus(
            state_values=parsed.state_values or previous.state_values,
            only_identify_human=(
                parsed.only_identify_human
                if parsed.only_identify_human is not None
                else previous.only_identify_human
            ),
            check_distance=(
                parsed.check_distance
                if parsed.check_distance is not None
                else previous.check_distance
            ),
            no_human_judge_time=(
                parsed.no_human_judge_time
                if parsed.no_human_judge_time is not None
                else previous.no_human_judge_time
            ),
            has_human_judge_time=(
                parsed.has_human_judge_time
                if parsed.has_human_judge_time is not None
                else previous.has_human_judge_time
            ),
            target_exclusion_start=(
                parsed.target_exclusion_start
                if parsed.target_exclusion_start is not None
                else previous.target_exclusion_start
            ),
            target_exclusion_end=(
                parsed.target_exclusion_end
                if parsed.target_exclusion_end is not None
                else previous.target_exclusion_end
            ),
            radar_sensitivity=radar,
        )
        self._has_data = True
        return self.state


# ---------------------------------------------------------------------------
# Entity descriptors: what sensor.py / binary_sensor.py create, and the
# value each entity reads.  A descriptor exists only when the underlying
# field has actually been received, so entities appear from real data
# (advertisement or ingested exact frame), never speculatively.
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class FamilyEntityDescriptor:
    platform: str  # "sensor" or "binary_sensor"
    unique_suffix: str
    name: str
    # Path into FamilySensorState, e.g. ("sub", 1, "temperature_c").
    value_key: tuple[object, ...]
    device_class: str | None = None
    unit: str | None = None
    diagnostic: bool = False
    measurement: bool = False


def _sensor(suffix, name, key, device_class=None, unit=None, diagnostic=False, measurement=False):
    return FamilyEntityDescriptor(
        "sensor", suffix, name, key, device_class, unit, diagnostic, measurement
    )


def _binary(suffix, name, key, device_class=None, diagnostic=False):
    return FamilyEntityDescriptor(
        "binary_sensor", suffix, name, key, device_class, None, diagnostic, False
    )


def family_entity_descriptors(
    state: FamilySensorState | None,
) -> tuple[FamilyEntityDescriptor, ...]:
    if state is None:
        return ()
    out: list[FamilyEntityDescriptor] = []
    for sno in sorted(state.sub_sensors):
        label = f"Sub-sensor {sno}"
        out += [
            _sensor(f"sub_{sno}_temperature", f"{label} Temperature",
                    ("sub", sno, "temperature_c"), "temperature", "°C", measurement=True),
            _sensor(f"sub_{sno}_humidity", f"{label} Humidity",
                    ("sub", sno, "humidity_pct"), "humidity", "%", measurement=True),
            _sensor(f"sub_{sno}_battery", f"{label} Battery",
                    ("sub", sno, "battery_pct"), "battery", "%", measurement=True),
            _binary(f"sub_{sno}_online", f"{label} Online",
                    ("sub", sno, "online"), "connectivity", diagnostic=True),
        ]
    for sno in sorted(state.h5107_status):
        label = f"Sub-sensor {sno}"
        out += [
            _sensor(f"sub_{sno}_signal", f"{label} Signal",
                    ("status", sno, "signal"), diagnostic=True),
            _sensor(f"sub_{sno}_temperature_calibration_raw",
                    f"{label} Temperature Calibration (raw)",
                    ("status", sno, "temperature_calibration_raw"), diagnostic=True),
            _sensor(f"sub_{sno}_humidity_calibration_raw",
                    f"{label} Humidity Calibration (raw)",
                    ("status", sno, "humidity_calibration_raw"), diagnostic=True),
            _binary(f"sub_{sno}_power_save", f"{label} Power Save",
                    ("status", sno, "power_save"), diagnostic=True),
            _binary(f"sub_{sno}_temperature_calibration_enabled",
                    f"{label} Temperature Calibration Enabled",
                    ("status", sno, "temperature_calibration_enabled"), diagnostic=True),
            _binary(f"sub_{sno}_humidity_calibration_enabled",
                    f"{label} Humidity Calibration Enabled",
                    ("status", sno, "humidity_calibration_enabled"), diagnostic=True),
            _binary(f"sub_{sno}_long_life_enabled", f"{label} Long Life Enabled",
                    ("status", sno, "long_life_enabled"), diagnostic=True),
            _binary(f"sub_{sno}_gateway_warning", f"{label} Gateway Warning",
                    ("status", sno, "gateway_warning"), "problem",
                    diagnostic=True),
        ]
    for sno, kind in sorted(state.warnings):
        label = f"Sub-sensor {sno}" if state.model == "H5107" else f"Pool {sno}"
        pretty = kind.title()
        # Raw range values: scale unproven in the evidence, so no unit and
        # the name says raw.  The binary is the range's enabled flag --
        # not a claim that the current reading is out of range.
        out += [
            _binary(f"warning_{sno}_{kind}_enabled",
                    f"{label} {pretty} Warning Enabled",
                    ("warning", sno, kind, "enabled"), diagnostic=True),
            _sensor(f"warning_{sno}_{kind}_minimum_raw",
                    f"{label} {pretty} Warning Minimum (raw)",
                    ("warning", sno, kind, "minimum_raw"), diagnostic=True),
            _sensor(f"warning_{sno}_{kind}_maximum_raw",
                    f"{label} {pretty} Warning Maximum (raw)",
                    ("warning", sno, kind, "maximum_raw"), diagnostic=True),
        ]
    for sno in sorted(state.pool):
        device = state.pool[sno]
        label = f"Pool {sno}"
        out += [
            _sensor(f"pool_{sno}_temperature", f"{label} Temperature",
                    ("pool", sno, "temperature_c"), "temperature", "°C", measurement=True),
            _sensor(f"pool_{sno}_battery", f"{label} Battery",
                    ("pool", sno, "battery_pct"), "battery", "%", measurement=True),
            _sensor(f"pool_{sno}_signal", f"{label} Signal",
                    ("pool", sno, "signal"), diagnostic=True),
            _sensor(f"pool_{sno}_temperature_calibration",
                    f"{label} Temperature Calibration",
                    ("pool", sno, "temperature_calibration_c"),
                    "temperature", "°C", diagnostic=True),
            _binary(f"pool_{sno}_power_save", f"{label} Power Save",
                    ("pool", sno, "power_save"), diagnostic=True),
            _sensor(f"pool_{sno}_software_version", f"{label} Software Version",
                    ("pool", sno, "software_version"), diagnostic=True),
            _sensor(f"pool_{sno}_hardware_version", f"{label} Hardware Version",
                    ("pool", sno, "hardware_version"), diagnostic=True),
        ]
        if device.model == "H5109":
            out += [
                _binary(f"pool_{sno}_temperature_calibration_enabled",
                        f"{label} Temperature Calibration Enabled",
                        ("pool", sno, "temperature_calibration_enabled"), diagnostic=True),
                _binary(f"pool_{sno}_long_life_enabled", f"{label} Long Life Enabled",
                        ("pool", sno, "long_life_enabled"), diagnostic=True),
            ]
        else:  # H5310
            out += [
                _binary(f"pool_{sno}_gateway_warning", f"{label} Gateway Warning",
                        ("pool", sno, "gateway_warning"), "problem", diagnostic=True),
                _binary(f"pool_{sno}_fahrenheit_open", f"{label} Fahrenheit",
                        ("pool", sno, "fahrenheit_open"), diagnostic=True),
                _sensor(f"pool_{sno}_close_warning_code",
                        f"{label} Close Warning Code",
                        ("pool", sno, "close_warning_code"), diagnostic=True),
                _sensor(f"pool_{sno}_packed_third_raw",
                        f"{label} Packed Third Value (raw)",
                        ("pool", sno, "packed_third_raw"), diagnostic=True),
            ]
    status = state.presence_status
    if status is not None:
        if status.only_identify_human is not None:
            out.append(_binary("only_identify_human", "Only Identify Human",
                               ("presence", "only_identify_human"), diagnostic=True))
        for field_name, label in (
            ("check_distance", "Check Distance"),
            ("no_human_judge_time", "No-Human Judge Time"),
            ("has_human_judge_time", "Has-Human Judge Time"),
            ("target_exclusion_start", "Target Exclusion Start"),
            ("target_exclusion_end", "Target Exclusion End"),
            # Present only when the firmware gate passed at decode time.
            ("radar_sensitivity", "Radar Sensitivity"),
        ):
            if getattr(status, field_name) is not None:
                out.append(_sensor(field_name, label, ("presence", field_name),
                                   diagnostic=True))
        for index, _value in enumerate(status.state_values):
            out.append(_sensor(f"presence_state_{index + 1}",
                               f"Presence State Value {index + 1}",
                               ("presence_state", index), diagnostic=True))
    return tuple(out)



def family_state_value(state: FamilySensorState | None, value_key: tuple[object, ...]):
    """Value for a descriptor key, or None when absent/expired/unknown."""
    if state is None or not value_key:
        return None
    group = value_key[0]
    if group == "sub" and len(value_key) == 3:
        reading = state.sub_sensors.get(value_key[1])  # type: ignore[arg-type]
        return getattr(reading, value_key[2], None) if reading else None  # type: ignore[arg-type]
    if group == "status" and len(value_key) == 3:
        reading = state.h5107_status.get(value_key[1])  # type: ignore[arg-type]
        return getattr(reading, value_key[2], None) if reading else None  # type: ignore[arg-type]
    if group == "warning" and len(value_key) == 4:
        warning = state.warnings.get((value_key[1], value_key[2]))  # type: ignore[arg-type]
        return getattr(warning, value_key[3], None) if warning else None  # type: ignore[arg-type]
    if group == "pool" and len(value_key) == 3:
        device = state.pool.get(value_key[1])  # type: ignore[arg-type]
        return getattr(device, value_key[2], None) if device else None  # type: ignore[arg-type]
    if group == "presence" and len(value_key) == 2:
        status = state.presence_status
        return getattr(status, value_key[1], None) if status else None  # type: ignore[arg-type]
    if group == "presence_state" and len(value_key) == 2:
        status = state.presence_status
        index = value_key[1]
        if status and isinstance(index, int) and 0 <= index < len(status.state_values):
            return status.state_values[index]
        return None
    return None


# ---------------------------------------------------------------------------
# Source-only boundary registry + evidenced gateway request frames
#
# 7.6.21 text search (jadx-per-dex Java + apktool smali, read as data
# only) settled where the pool/status/warning frames are actually
# elicited in the app -- and it is NOT from the sensor itself:
#
# * ``com.govee.h5043.ble.controller.Compose4ReadH5107`` composes
#   ``Controller4H5107Info`` (read cmd 0x04, payload [sno]) with
#   ``Controller4TemWarning`` / ``Controller4HumWarning`` (read cmd
#   0x08, payload [sno, 3] / [sno, 4]).  Its only callers are the
#   sub-device binding flow
#   (``addsubdevice/configSubDevice/H5107SubDeviceConfigKt``), which
#   sends it over a BLE session to the *gateway*
#   (``GWDeviceInfo.getGwInfo()``), with the sno from the sub-device
#   settings.  ``Compose4ReadH5310`` is the same shape (h5043
#   ``ControllerInfo``, cmd 0x04, [sno]); ``Compose4ReadH5109`` is the
#   h5042-gateway twin (``Controller4SubDeviceInfo4Bind`` cmd 0x04
#   [sno] + ``Controller4TemWarning`` cmd 0x08 [sno, 0]).
# * Frame grammar is the shared one: read pro 0xAA
#   (``AbsControllerNoEvent4Single.getProType``: write 0x33, read
#   -86), 20-byte ``BleUtils.generate20Bytes`` envelope with XOR
#   checksum at [19], reply valid bytes are frame[2:19] (17 bytes;
#   warning parsers read the first 7).
# * No gateway (H5040/H5041/R5044/H5151) config entry, discovery
#   matcher or coordinator exists in this integration, and no GATT
#   service/characteristic UUID literal appears in the
#   h5042/h5043/gwcommon packages (the app's shared BLE manager owns
#   it).  The shared transport UUIDs the gateway controllers use are
#   nevertheless evidenced in BleCommGroup and live in
#   ``transport.py`` (service 00010203-...-1910, write ...-2b11,
#   notify ...-2b10); ``gateway_coordinator.py`` runs the H5042 /
#   H5043 / H5044 gateway session over them (manual address + model
#   entry, because the advertised gateway name is unproven).  The
#   compose readers are binding-flow reads, not a proven steady-state
#   poll, and the 0xAC pair-info continuation framing is confirmed
#   only by the reassembled layout the parser consumes, not by a
#   capture.  Live acquisition still cannot be bolted onto the
#   passive H5107/H5109/H5310 entries, whose BLE address is the
#   sensor/gateway advertisement, not a proven GATT endpoint for
#   these commands: the live route is a gateway entry bound to the
#   same gateway the app bound the leaf to.  The pure request
#   builders below are the evidenced frames the gateway coordinator
#   sends; nothing here opens a connection.
# * H5127 presence extras: ``H5127ParseUtils`` /
#   ``parseIotStatus4Detail`` / ``onlyIdentifyHuman`` /
#   ``radarSensitivity`` do not occur anywhere in the 7.6.21 Java or
#   smali text; the status-frame layout rests on the earlier APK
#   evidence recorded above, and its transport there is IoT.  No
#   local GATT caller is evidenced in either archive.
# * H5129: in 7.6.21 the SKU occurs only in ``Constant4L5``, the
#   ``/h5121/h5129/`` router path and a linkage trigger list with
#   H5121-H5126/H5130 -- no climate parser lists it and no motion
#   advertisement layout is present.  The climate reading stays
#   reference-only and unverified.
# * H5089 night light: ``Controller4NlSwitch`` / ``Frame4H5089`` /
#   ``Controller4TotalSwitch`` do not occur in 7.6.21 text at all;
#   goods type 307 is present (``KmpGoodsType``) and
#   ``SwitchControllerConfig`` covers switch/total only.  The
#   night-light payload remains untraced (see plug_protocol's
#   refusal guard, which is unchanged).
#
# The registry below is the machine-readable form of that boundary:
# callers that want live acquisition must go through
# require_live_acquisition(), which refuses with exactly what is
# missing and what capture would settle it.  Ingest of exact frames
# (FamilySensorTracker / passive coordinator) stays available for a
# future evidenced caller; cloud is never substituted.
# ---------------------------------------------------------------------------


class SourceOnlyAcquisitionError(ValueError):
    """Live local acquisition is not evidenced for this feature."""


@dataclass(frozen=True, slots=True)
class SourceOnlyBoundary:
    model: str
    feature: str
    evidenced: str
    missing: str
    capture_needed: str
    live_acquisition: bool = False


SOURCE_ONLY_BOUNDARIES: dict[tuple[str, str], SourceOnlyBoundary] = {
    ("H5107", "status_warning"): SourceOnlyBoundary(
        "H5107", "status_warning",
        "17-byte status frame + 7-byte warning ranges parsed; 7.6.21 "
        "Compose4ReadH5107 (h5043 gateway BLE, cmd 0x04 [sno] info, "
        "cmd 0x08 [sno, 3/4] warnings) in the sub-device binding flow; "
        "live route exists through a manually-added H5043 gateway "
        "entry (gateway_coordinator.py), not through this passive entry",
        "a bound gateway entry for this passive entry (live acquisition "
        "runs through the gateway entry, never from the sensor "
        "advertisement), the gateway's advertised name (manual entry "
        "only), confirmation of the 0xAC pair-info continuation "
        "framing, and proof the binding-flow read is safe/repeatable "
        "as a steady-state poll",
        "BLE capture (HCI snoop or proxy log) of the app reading an "
        "H5107 sub-sensor through its gateway outside binding: GATT "
        "service/characteristic UUIDs, notification registration, "
        "exact request/reply frames, gateway model + firmware",
    ),
    ("H5109", "pool"): SourceOnlyBoundary(
        "H5109", "pool",
        "17-byte pool frame + scan-record window parsed; 7.6.21 "
        "Compose4ReadH5109 (h5042 gateway BLE, cmd 0x04 [sno], "
        "cmd 0x08 [sno, 0] temperature warning) in the binding flow; "
        "widget scan-record form bytes 31..47; live route exists "
        "through a manually-added H5042 gateway entry "
        "(gateway_coordinator.py), not through this passive entry",
        "a bound gateway entry for this passive entry (live acquisition "
        "runs through the gateway entry), the gateway's advertised "
        "name, confirmation of the 0xAC pair-info continuation "
        "framing, proof the binding-flow read is safe as a "
        "steady-state poll, and the manufacturer-payload mapping of "
        "the scan-record window (which AD structure/company id "
        "carries bytes 31..47 in a scanner-reported advertisement)",
        "gateway BLE capture as for H5107, plus a raw advertisement/"
        "scan-response capture of a standalone H5109 with name, "
        "company ids and full hex so the window can be mapped",
    ),
    ("H5310", "pool"): SourceOnlyBoundary(
        "H5310", "pool",
        "17-byte pool frame parsed; 7.6.21 Compose4ReadH5310 "
        "(h5043 gateway BLE, cmd 0x04 [sno]) in the binding flow; "
        "live route exists through a manually-added H5043 gateway "
        "entry (gateway_coordinator.py), not through this passive entry",
        "a bound gateway entry for this passive entry (live acquisition "
        "runs through the gateway entry), the gateway's advertised "
        "name, confirmation of the 0xAC pair-info continuation "
        "framing, proof the binding-flow read is safe as a "
        "steady-state poll; meaning of the packed third value and "
        "warning scales",
        "gateway BLE capture as for H5107, with the pool sensor's "
        "displayed temperature/warning state recorded alongside",
    ),
    ("H5127", "presence_extras"): SourceOnlyBoundary(
        "H5127", "presence_extras",
        "occupancy/motion advertisement parsed and wired; status-"
        "frame fields parsed from earlier APK evidence "
        "(H5127ParseUtils.parseIotStatus4Detail, IoT dispatch); "
        "direct-BLE setters from targeted smali (radar sensitivity "
        "AA/33 1A [4], only-identify-human 1F, config params 05 "
        "[1]+3x int16be) are wired experimental over the shared "
        "control characteristics with read-first/readback guards "
        "(passive_sensor_coordinator + sensor_settings_entities)",
        "hardware proof that this sensor answers those frames on "
        "the shared characteristics, the radar value UI range/unit, "
        "config-param units, a readable BLE software version for "
        "the radar >= 1.00.10 gate (a successful radar read is the "
        "gate evidence used), and acquisition of the remaining "
        "status fields (state triple, target exclusion) locally",
        "BLE capture of the app opening H5127 settings/detail over "
        "Bluetooth (not Wi-Fi/IoT): GATT UUIDs, writes, notification "
        "frames, firmware version (radar gate is BLE SW >= 1.00.10)",
    ),
    ("H5129", "motion"): SourceOnlyBoundary(
        "H5129", "motion",
        "APK catalogue/router/linkage lists place H5129 in the "
        "H5121 motion family (Outdoor Motion Sensor); motion-"
        "settings grammar (cmd 0x01 distance level, cmd 0x03 "
        "light-sensor switch) is wired experimental with read-"
        "first/readback guards; a community reference parses a "
        "6-byte climate payload reusing the H5075 fixture; 7.6.21 "
        "contains no H5129 advertisement parser or layout",
        "the motion advertisement layout, and proof whether the "
        "climate payload is real or a reference error",
        "raw advertisement + scan-response captures (name, company "
        "ids, service UUIDs/data, full hex, timestamps) across idle, "
        "motion in dark/light, light-sensor on/off, repeated "
        "triggers, with hardware/firmware versions",
    ),
    ("H5089", "night_light_colour"): SourceOnlyBoundary(
        "H5089", "night_light_colour",
        "night-light switch/value traced from targeted smali "
        "(33 1B 01 01 <on> / 01 02 <value>, read AA 1B 01) and "
        "implemented in plug_protocol; wake/sleep 0x29/0x28 "
        "enable toggles wired experimental as read-merge-write "
        "preserving untraced fields; steady RGB colour layout is "
        "not in the extract (lasswellt RGB is account/AWS)",
        "the steady night-light RGB colour payload and the "
        "wake/sleep extra/repeat/wake_time field semantics",
        "BLE capture of the app colouring the H5089 night light "
        "and setting wake/sleep timers: exact write frames + "
        "replies, plug firmware version",
    ),
    # --- sensor/gateway gaps with no live local path (2026-12-13) ---
    # Each entry is the evidenced reason no parser/transport is wired;
    # none of these models may fall through to a catalogue light profile
    # or a guessed advertisement layout (config_flow guards on
    # sensor_gap_model_from_ble_name).
    **{
        (model, "water_leak"): SourceOnlyBoundary(
            model, "water_leak", evidenced, missing, capture,
        )
        for model, evidenced, missing, capture in (
            ("H5054",
             "433 MHz RF-only leaf (rtl_433 protocols 192/231 decode it; "
             "APK com.govee.gateway.push.H5054Msg is a cloud push shape, "
             "needBle-style gateway pairing via H5040); Developer API "
             "lists a bodyAppearedEvent capability that never delivers "
             "leak state (lasswellt research 2026-06-06, homebridge "
             "sensorLeak is account-HTTP only)",
             "any BLE/Wi-Fi radio on the sensor, a Developer-API leak "
             "state, and an account-password/BFF lane (out of scope: "
             "API-key-only cloud rule); local path would need SDR/"
             "rtl_433 hardware this integration does not drive",
             "rtl_433/SDR capture is already decoded upstream; what "
             "would settle an in-integration path is a gateway-local "
             "protocol capture (H5040) or a Developer-API state dump "
             "showing a live leak value"),
            ("H5058",
             "gateway sub-device (APK h5043 Controller4SetVolume4H5058New, "
             "gwsub LeakSubInfo; lasswellt ee34 multiSync decode is "
             "account-MQTT push from the hub, wet bytes [14]/[16]); "
             "live route exists through a manually-added H5043 gateway "
             "entry (gateway_coordinator.py)",
             "a bound H5043 gateway entry for a standalone leaf (live "
             "acquisition runs through the gateway entry), the "
             "gateway's advertised name, confirmation of the 0xAC "
             "pair-info continuation framing, and any BLE advertisement "
             "parser; account MQTT/BFF lane is out of scope",
             "gateway BLE capture outside binding reading a bound "
             "H5058 (GATT UUIDs, request/reply frames, sno, dry/wet "
             "trips, gateway model + firmware)"),
            ("H5059",
             "gateway sub-device behind H5044 (lasswellt issue-87 "
             "diagnostics: BFF sno 0-4, ee34 wet bytes [14]/[16] over "
             "account MQTT; no APK BLE advertisement parser); live "
             "route exists through a manually-added H5044 gateway "
             "entry (gateway_coordinator.py)",
             "a bound H5044 gateway entry for a standalone leaf (live "
             "acquisition runs through the gateway entry), the "
             "gateway's advertised name, and confirmation of the 0xAC "
             "pair-info continuation framing; account MQTT/BFF lane "
             "is out of scope",
             "gateway BLE capture as for H5058, with single-probe trips "
             "to label probe bytes"),
            ("H5830",
             "H5151-family gateway sub-device in APK catalogue/UI "
             "(h5151 leak dialogs, LeakSubInfo fields); no BLE "
             "advertisement parser in 7.6.21; type-4 sub-leak dispatch "
             "exists through a manually-added H5044 gateway entry "
             "(ParseUtils4H5044SubLeak, gateway_coordinator.py)",
             "a bound H5044 gateway entry for the type-4 route, or an "
             "H5151 gateway entry/coordinator, its sub-device channel "
             "layout and sno enumeration for the H5151 route; account "
             "lane out of scope",
             "H5151 gateway BLE capture reading a bound H5830 "
             "(GATT UUIDs, frames, dry/wet/level trips, firmware), or "
             "an H5044 capture showing a bound type-4 sub-device"),
        )
    },
    **{
        (model, "gateway"): SourceOnlyBoundary(
            model, "gateway", evidenced, missing, capture,
        )
        # H5042/H5043/H5044 are NOT here: they have a live gateway
        # entry (gateway_coordinator.py, manual address + model).
        # Their remaining gaps live in
        # gateway_protocol.GATEWAY_REMAINING_GAPS, not in this
        # no-live-path registry.  H5040/H5041/R5044/H5151 stay
        # blocked: no traced sub-device info-read controller.
        for model, evidenced, missing, capture in (
            ("H5040",
             "Wi-Fi gateway for 433 MHz sub-devices (APK com.govee."
             "gateway H5040DeviceModel/SkuH5040, H5023/H5024/H5054 pair "
             "through it, needBle=false on the leaves)",
             "gateway entry/discovery/coordinator, advertised BLE name/"
             "identity, GATT UUIDs, sub-device enumeration and any "
             "steady-state local read; sub-device state reaches the "
             "app via cloud push only in evidence",
             "BLE capture of the app connecting to an H5040 outside "
             "pairing: advertisement name/hex, GATT UUIDs, frames, "
             "firmware"),
            ("H5041",
             "gateway variant (APK gateway H5041MainModel/SkuH5041 only)",
             "as H5040, plus which sub-device families it serves",
             "as H5040, on an H5041"),
            ("R5044",
             "catalogue gateway variant only (inventory-sensors-lan 1.2)",
             "any APK class, advertisement identity or frame evidence "
             "distinct from H5044",
             "advertisement + gateway BLE capture on an R5044"),
            ("H5151",
             "Bluetooth Wi-Fi gateway (APK h5151 BleConstants command "
             "bytes, ble/controller version/MAC/light controllers, "
             "leak/thermo sub-device UI); no sub-device info-read "
             "controller traced",
             "gateway entry/discovery identity, GATT UUIDs, sub-device "
             "enumeration and leak/thermo info-read layout",
             "H5151 BLE capture outside binding with bound leak/thermo "
             "sub-devices: advertisement, GATT UUIDs, frames, firmware"),
        )
    },
    **{
        (model, "meat_probe"): SourceOnlyBoundary(
            model, "meat_probe", evidenced, missing, capture,
        )
        for model, evidenced, missing, capture in (
            ("H5192",
             "2-probe Wi-Fi meat thermometer with base; PULL device: "
             "never volunteers a reading (lasswellt v2026.9.2, "
             "#174/#185, real hardware -- a 10 K change with the app "
             "closed produced zero frames); answers read requests "
             "over account AWS IoT ptReal only (register map in "
             "lasswellt docs/govee-protocol-reference.md §6.8); BFF "
             "lastDeviceData stays {\"online\": false} permanently; "
             "no BLE advertisement layout -- Bluetooth-Devices/"
             "govee-ble parser.py (Ubuntu mirror, blob dec6451f, read "
             "2026-12-13) has no H5192; its BBQ-probe branch covers "
             "H5181-H5185/H5191/H5198 only",
             "an AWS IoT account transport in this tree (none exists: "
             "ptReal here is LAN-only, lan_coordinator.py) plus the "
             "ptReal read-packet builders (build_probe_read_packet / "
             "build_limits_read_packet) and status-frame int16 "
             "endianness from lasswellt api/probe_thermometer.py; "
             "cloud entities only if the Developer API reports known "
             "capabilities (no dump)",
             "already captured upstream (lasswellt #174 fixtures); "
             "in-tree unblock is the AWS IoT transport + packet "
             "builders, not another capture"),
            ("H5194",
             "4-probe sibling of H5192 on the same transport, "
             "registers and checksum (lasswellt 4730b8f, issue #197, "
             "real hardware); PROBE_COUNT_BY_SKU {H5192: 2, H5194: "
             "4}; status frame byte 1 == 0x0F, six int16 per probe, "
             "16 bytes apart, offsets {1: 10, 2: 26}, SENTINEL "
             "0xFFFF, SCALE 100.0, XOR checksum; APK 7.6.21 has UI "
             "resources, no broadcast parser traced; govee-ble has "
             "no H5194 either",
             "as H5192",
             "as H5192, on an H5194"),
            ("H5196",
             "Wi-Fi meat thermometer, catalogue only in evidence; no "
             "broadcast parser, no cloud dump, no register map; "
             "govee-ble has no H5196; same product family as H5192/"
             "H5194 (Wi-Fi base + wireless probes) but no per-SKU "
             "transport proof",
             "per-SKU AWS IoT register map (as lasswellt #174/#197 "
             "did for H5192/H5194) or a Developer-API capability/"
             "state dump",
             "Developer-API dump and/or AWS IoT capture with known "
             "probe temperatures, as lasswellt #174 did for H5192"),
            ("H5199",
             "Wi-Fi meat thermometer (2 probes, Wi-Fi + Bluetooth "
             "base per its manual); APK UI resources only, no "
             "broadcast parser traced, no cloud dump, no register "
             "map; govee-ble has no H5199",
             "as H5196",
             "as H5196, on an H5199"),
            ("H5610",
             "Wi-Fi meat thermometer; readings ARE decoded from its "
             "Bluetooth signal by homebridge-govee (issue #1425, "
             "beta 11.41.1-beta.17: one temperature tile per probe "
             "plus a base battery tile; a probe's tile appears the "
             "first time that probe is plugged in); exact BLE "
             "advertisement byte layout not yet retrieved -- the "
             "homebridge H5610 commit diff was not indexed/retrievable "
             "in this session",
             "the exact BLE advertisement layout (company id, "
             "offsets, scale, battery byte) from the homebridge-govee "
             "H5610 commit (11.41.1-beta.17)",
             "the homebridge-govee H5610 commit diff, or a raw "
             "advertisement capture with known probe temperatures"),
        )
    },
    **{
        (model, "contact_motion"): SourceOnlyBoundary(
            model, "contact_motion", evidenced, missing, capture,
        )
        for model, evidenced, missing, capture in (
            ("H5023",
             "discontinued contact sensor; APK SkuH5023 needBle=false, "
             "pairs through H5040 gateway (433 MHz family)",
             "any BLE advertisement (none: needBle=false), gateway "
             "entry, and a local sub-device read layout",
             "H5040 gateway-local capture, or rtl_433-style RF decode "
             "evidence for this SKU"),
            ("H5024",
             "discontinued motion sensor; APK SkuH5024 needBle=false, "
             "pairs through H5040 gateway",
             "as H5023",
             "as H5023, on an H5024"),
            ("H5026",
             "smart motion sensor/camera; catalogue/UI only in "
             "7.6.21, no layout extracted; batch B b8061b6 public "
             "text: FCC 2AQA6-H5026 Wi-Fi smart motion sensor "
             "(2402-2480 MHz, Wi-Fi DTS report), sold as Wi-Fi "
             "security-cam motion alarm with photo capture -- "
             "transport is Wi-Fi camera, not an evidenced BLE/RF leaf",
             "local motion/photo protocol, session/auth and serializer",
             "LAN capture of the app receiving H5026 motion/photos "
             "locally, or an exact APK caller trace"),
            ("B5023",
             "433 MHz door contact decoded by rtl_433 protocol 192 "
             "alongside H5054; no BLE/cloud path evidenced",
             "SDR/rtl_433 hardware path in this integration (not "
             "driven) or a gateway-local layout",
             "already decoded upstream; in-integration path needs a "
             "gateway-local capture or an SDR ingest design decision"),
        )
    },
    ("H5901", "water_timer"): SourceOnlyBoundary(
        "H5901", "water_timer",
        "pure APK grammar traced (apk_trace_protocol.py): IoT status "
        "parser, direct-BLE read builders, gateway status read and "
        "direct-BLE valve frame. A gateway entry exists "
        "(H5042/H5043/H5044, gateway_coordinator.py); batch C "
        "publishes a diagnostic uninterpreted-status entity from "
        "the AA 04 reply (sno/type echo + raw hex, valve state "
        "unknown) and codes the guarded experimental direct-BLE "
        "valve controller (h5901_valve.py, opt-in, bounded, "
        "readback-verified envelope only) with no live session "
        "supplying it; valve writes through a gateway are "
        "refused (no sno-addressed gateway valve frame traced)",
        "the mapping from the AA 04 gateway status reply to the "
        "traced H5901IotStatus raw layout, a direct-BLE session "
        "proof, a Developer-API capability dump, and fail-safe valve "
        "behaviour proof; the valve must not be operated before "
        "fail-safe behaviour is established (a stuck-open valve floods)",
        "gateway/direct-BLE capture of the app reading H5901 status "
        "outside binding, plus hardware fail-safe evidence (power/"
        "connection loss valve state) before any control wiring",
    ),
    ("H5210", "climate"): SourceOnlyBoundary(
        "H5210", "climate",
        "thermo-hygrometer mini, catalogue only (goods 407); no "
        "parser class in APK evidence and no community BLE parser "
        "(govee-ble supported list has no H5210); verified again "
        "2026-12-13: govee-ble parser.py (Ubuntu mirror, blob "
        "dec6451f) contains no H5210 string, the HA govee_ble "
        "supported-devices list has no H5210, and the openHAB Govee "
        "binding lists no H5210; the device is brand-new -- FCC ID "
        "2A7VD-H5210 granted 2026-11-23 (Smart Thermo-Hygrometer "
        "mini, 2402-2480 MHz)",
        "advertisement layout (company id, offsets, battery/error "
        "byte) -- sibling layouts must not be inherited by name",
        "raw advertisement + scan-response capture with displayed "
        "temperature/humidity/battery and firmware/hardware versions",
    ),
}


def source_only_boundary(model: str, feature: str) -> SourceOnlyBoundary | None:
    return SOURCE_ONLY_BOUNDARIES.get((model.strip().upper(), feature))


def require_live_acquisition(model: str, feature: str) -> None:
    """Refuse live acquisition for a source-only feature, honestly.

    Raises SourceOnlyAcquisitionError naming the evidenced part, the
    missing part and the capture that would settle it.  Returns None
    only when no boundary is registered (the caller then owns its
    own evidence check).
    """
    boundary = source_only_boundary(model, feature)
    if boundary is not None and not boundary.live_acquisition:
        raise SourceOnlyAcquisitionError(
            f"{boundary.model} {boundary.feature}: live local "
            f"acquisition is not evidenced. Evidenced: "
            f"{boundary.evidenced}. Missing: {boundary.missing}. "
            f"Capture that would settle it: {boundary.capture_needed}."
        )


SENSOR_GAP_MODELS = frozenset(
    model for model, _feature in SOURCE_ONLY_BOUNDARIES
) - {"H5089", "H5107", "H5109", "H5310", "H5127", "H5129"}
"""Models that must not get a local entry at all (boundary-registered).

Excluded: H5107/H5127/H5129/H5089 have a live advertisement or switch
path (only the named extra feature is source-only), and H5109/H5310
keep their existing passive entry whose pool frames are ingest-only
-- registered, not live, and labelled as such in SUPPORT.md.
"""


def gap_boundaries_for_model(model: str) -> tuple[SourceOnlyBoundary, ...]:
    """All registered boundaries for one model (empty if none)."""
    wanted = model.strip().upper()
    return tuple(
        boundary
        for (registered, _feature), boundary in sorted(
            SOURCE_ONLY_BOUNDARIES.items()
        )
        if registered == wanted
    )


_GAP_NAME_RE = re.compile(
    r"(?<![0-9A-Z])("
    + "|".join(sorted(SENSOR_GAP_MODELS, key=len, reverse=True))
    + r")(?![0-9A-Z])"
)


def sensor_gap_model_from_ble_name(name: str | None) -> str | None:
    """Gap model named by an advertisement, or None.

    Discovery must refuse these explicitly instead of letting a
    catalogue light profile or a sibling sensor layout claim them.
    """
    if not name:
        return None
    match = _GAP_NAME_RE.search(name.upper())
    return match.group(1) if match else None


def _gateway_frame(command: int, payload: bytes) -> bytes:
    """20-byte read frame: [0xAA, cmd, payload..., 0-pad, XOR]."""
    frame = bytearray(20)
    frame[0] = 0xAA
    frame[1] = command
    frame[2 : 2 + len(payload)] = payload
    checksum = 0
    for byte in frame[:19]:
        checksum ^= byte
    frame[19] = checksum
    return bytes(frame)


def _check_sno(sno: int) -> int:
    if not isinstance(sno, int) or isinstance(sno, bool) or not 0 <= sno <= 0xFF:
        raise ValueError(f"sub-device sno must be one byte, got {sno!r}")
    return sno


def build_gateway_subdevice_info_request(sno: int) -> bytes:
    """Evidenced gateway-BLE info read: cmd 0x04, payload [sno].

    H5107 via h5043 Controller4H5107Info, H5310 via h5043
    ControllerInfo, H5109 via h5042 Controller4SubDeviceInfo4Bind --
    all AbsMustController4Read (read pro 0xAA) in the binding flow.
    The reply's valid bytes (frame[2:19]) are the 17-byte status/
    pool frame the parsers above consume.  Pure builder: the live
    caller is ``gateway_coordinator.GoveeGatewayCoordinator``.
    """
    return _gateway_frame(0x04, bytes([_check_sno(sno)]))


_GATEWAY_WARNING_KINDS = {
    ("H5107", "temperature"): 3,
    ("H5107", "humidity"): 4,
    ("H5109", "temperature"): 0,
}


def build_gateway_warning_request(model: str, sno: int, kind: str) -> bytes:
    """Evidenced gateway-BLE warning-range read: cmd 0x08.

    Payload [sno, kind byte]: H5107 temperature 3 / humidity 4
    (h5043 Controller4TemWarning/HumWarning), H5109 temperature 0
    (h5042 Controller4TemWarning).  Any other model/kind refuses
    rather than guessing a kind byte.  Reply valid bytes' first 7
    are the warning-range frame parse_warning_range consumes.
    """
    kind_byte = _GATEWAY_WARNING_KINDS.get((model.strip().upper(), kind))
    if kind_byte is None:
        raise SourceOnlyAcquisitionError(
            f"{model} {kind} warning: no evidenced gateway warning "
            "kind byte; refusing to guess"
        )
    return _gateway_frame(0x08, bytes([_check_sno(sno), kind_byte]))


def extract_gateway_reply_valid_bytes(
    frame: bytes, *, command: int
) -> bytes | None:
    """Valid bytes (frame[2:19]) of a gateway read reply, or None.

    Validates the 20-byte envelope, read pro 0xAA, the expected
    command byte and the XOR checksum; a frame that fails any check
    is not partially trusted.
    """
    if len(frame) != 20 or frame[0] != 0xAA or frame[1] != command:
        return None
    checksum = 0
    for byte in frame[:19]:
        checksum ^= byte
    if checksum != frame[19]:
        return None
    return bytes(frame[2:19])
