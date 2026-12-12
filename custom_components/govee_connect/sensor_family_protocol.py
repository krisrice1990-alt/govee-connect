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
    "GatewaySubTracker",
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


def _calibration_pair(data: bytes) -> tuple[int, int]:
    """BleUtils.m0: top two bits are the two signs, rest packs two values."""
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
    pair, [16] flags (bit0 temperature-calibration disabled, bit1
    humidity-calibration/long-life disabled, bit7 power-save).  Bytes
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
        humidity_calibration_enabled=not flags & 0x02,
        long_life_enabled=not flags & 0x02,
        power_save=bool(flags & 0x80),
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
            and ble_software_version is not None
            and ble_software_version >= "1.00.10"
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

    def update(
        self, readings: tuple[GatewaySubClimate, ...] | list[GatewaySubClimate]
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
        return dict(self._by_sno)

    @property
    def readings(self) -> dict[int, GatewaySubClimate]:
        return dict(self._by_sno)
