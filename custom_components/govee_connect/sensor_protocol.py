"""Passive BLE advertisement decoding for common Govee climate sensors.

The packet formats are corroborated by the Apache-2.0-licensed
``Bluetooth-Devices/govee-ble`` parser (not MIT; see
``LICENSE.bluetooth-devices-Apache-2.0`` and the root NOTICE).  These formats are advertisement-only:
they deliberately do not open a GATT connection or share the controllable
light/appliance transport.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import struct
from collections.abc import Mapping

try:
    from .h5610_protocol import h5610_name_matches, parse_h5610_advertisement
except ImportError:  # loaded by file path in offline tests
    import importlib.util as _ilu
    import pathlib as _pathlib
    import sys as _sys

    _spec = _ilu.spec_from_file_location(
        "h5610_protocol_standalone",
        _pathlib.Path(__file__).with_name("h5610_protocol.py"),
    )
    _h5610 = _ilu.module_from_spec(_spec)
    _sys.modules[_spec.name] = _h5610
    _spec.loader.exec_module(_h5610)
    h5610_name_matches = _h5610.h5610_name_matches
    parse_h5610_advertisement = _h5610.parse_h5610_advertisement



_MODEL_RE = re.compile(r"H[0-9A-F]{4}", re.IGNORECASE)
_PACKED_TEMP_HUMID_BATTERY = struct.Struct("<hHB")
_TEMP_HUMID_6 = frozenset({"H5072", "H5075", "H5129"})
_TEMP_HUMID_7 = frozenset({"H5074"})
_TEMP_HUMID_9 = frozenset({"H5051", "H5052", "H5071"})
_TEMP_HUMID_PACKED = frozenset(
    {"H5100", "H5101", "H5102", "H5103", "H5104", "H5105", "H5108", "H5110", "H5174", "H5177", "H5179"}
)

# APK-derived additions (sensor_family_protocol): H5053 H50ThBroadParseImp,
# H5111/H5171/H5220 H51ThBroadParseImp supportSku lists.
_TEMP_HUMID_FAMILY = frozenset({"H5053", "H5111", "H5171", "H5220"})
PASSIVE_CLIMATE_SENSOR_MODELS = _TEMP_HUMID_6 | _TEMP_HUMID_7 | _TEMP_HUMID_9 | _TEMP_HUMID_PACKED | _TEMP_HUMID_FAMILY
PASSIVE_PROBE_SENSOR_MODELS = frozenset({"H5181", "H5182", "H5183", "H5184", "H5185", "H5191", "H5198"})
PASSIVE_ENVIRONMENT_SENSOR_MODELS = frozenset({"H5106", "H5140"})
# R5112 is the second SKU in H5112ThBroadParseImp.supportSku()
# (sensor_family_protocol.parse_r5112_advertisement); same dual-probe
# advertisement layout, dispatched live like H5112.
PASSIVE_DUAL_PROBE_SENSOR_MODELS = frozenset({"H5112", "R5112"})
PASSIVE_SIX_PROBE_SENSOR_MODELS = frozenset({"H5055"})
# H5610 six-probe thermometer (investigation batch 1): exact
# homebridge-govee 11.41.1-beta.17 + APK advertisement layout in
# h5610_protocol.py; advertisement-only, not hardware-verified.
PASSIVE_H5610_SENSOR_MODELS = frozenset({"H5610"})
PASSIVE_MULTI_SENSOR_MODELS = frozenset({"H5178"})
PASSIVE_PRESENCE_SENSOR_MODELS = frozenset({"H5127"})
PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS = frozenset({"H5121", "H5122", "H5123", "H5124", "H5125", "H5126", "H5130"})
PASSIVE_FAMILY_SENSOR_MODELS = frozenset({"H5107", "H5109", "H5310"})
PASSIVE_SENSOR_MODELS = PASSIVE_CLIMATE_SENSOR_MODELS | PASSIVE_PROBE_SENSOR_MODELS | PASSIVE_ENVIRONMENT_SENSOR_MODELS | PASSIVE_DUAL_PROBE_SENSOR_MODELS | PASSIVE_SIX_PROBE_SENSOR_MODELS | PASSIVE_H5610_SENSOR_MODELS | PASSIVE_MULTI_SENSOR_MODELS | PASSIVE_PRESENCE_SENSOR_MODELS | PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS | PASSIVE_FAMILY_SENSOR_MODELS
# Models whose useful payload arrives in the BLE scan response; these need
# ACTIVE scanning or they may produce no readings at all (code review P2).
ACTIVE_SCAN_MODELS = frozenset({"H5074", "H5075", "H5129", "H5179", "H5130"})

# How long a rotating-probe value is retained while the other probe pair is
# being broadcast, before it is treated as stale and dropped.
PROBE_FRESHNESS_SECONDS = 600.0

_PROBE_COUNT = {"H5181": 1, "H5182": 2, "H5183": 1, "H5184": 4, "H5185": 2, "H5191": 1, "H5198": 4, "H5610": 6}
_FOUR_PROBE_IDS = {1: (1, 2), 65: (1, 2), 129: (1, 2), 193: (1, 2), 2: (3, 4), 66: (3, 4), 130: (3, 4), 194: (3, 4)}


@dataclass(frozen=True, slots=True)
class ClimateAdvertisement:
    """A validated passive sensor reading from one Govee advertisement."""

    model: str
    temperature_c: float
    humidity_pct: float
    battery_pct: int


@dataclass(frozen=True, slots=True)
class ProbeAdvertisement:
    """Temperatures broadcast by a Govee wired-probe sensor.

    Four-probe models (H5184/H5198) alternate probe pairs between packets;
    the coordinator merges consecutive packets with
    :func:`merge_probe_advertisements`. ``disconnected_probes`` names probes
    the latest packet reported as disconnected/unavailable, so a merge
    clears them instead of retaining a stale temperature.
    """

    model: str
    probes_c: dict[int, float]
    ambient_c: float | None = None
    high_alarm_c: dict[int, float] | None = None
    low_alarm_c: dict[int, float] | None = None
    disconnected_probes: frozenset[int] = frozenset()


@dataclass(frozen=True, slots=True)
class EnvironmentAdvertisement:
    """A local air-quality advertisement with common climate fields."""

    model: str
    temperature_c: float
    humidity_pct: float
    co2_ppm: int | None = None
    pm25_ug_m3: int | None = None


@dataclass(frozen=True, slots=True)
class PresenceAdvertisement:
    """Occupancy and motion values from the H5127 passive advertisement."""

    model: str
    occupied: bool
    motion: bool


@dataclass(frozen=True, slots=True)
class DualProbeAdvertisement:
    """One rotating H5112 probe reading; the coordinator merges consecutive packets."""

    model: str
    probes_c: dict[int, float]
    humidity_pct: float | None
    battery_pct: int


@dataclass(frozen=True, slots=True)
class MultiSensorAdvertisement:
    """One H5178 primary/remote climate reading keyed by sensor role."""

    model: str
    readings: dict[str, ClimateAdvertisement]


@dataclass(frozen=True, slots=True)
class SixProbeAdvertisement:
    """One H5055 rotating pair of directly-reported probe temperatures."""

    model: str
    probes_c: dict[int, float]
    battery_pct: int


@dataclass(frozen=True, slots=True)
class EncryptedEventAdvertisement:
    model: str
    battery_pct: int
    status: int
    # Raw on-air manufacturer payload. This is the packet identity: a
    # retransmission repeats it byte-for-byte, while a new button press /
    # motion / vibration action carries a different encrypted payload even
    # when the decoded status and battery are unchanged.
    packet_id: bytes = b""


class EventPacketDeduplicator:
    """Deduplicate encrypted-event retransmissions by packet identity.

    Deduplicating by decoded value (the old behaviour) suppressed every
    repeated identical action indefinitely: two separate presses of the
    same button with unchanged battery decoded identically. Identity-based
    deduplication fires each distinct packet once and drops only exact
    retransmissions of the immediately preceding packet.
    """

    def __init__(self) -> None:
        self._last_packet_id: bytes | None = None

    def is_new(self, reading: EncryptedEventAdvertisement) -> bool:
        """Return True (once) for each distinct packet."""
        if not reading.packet_id:
            # No identity preserved (should not happen from the parser):
            # treat as a new action rather than suppressing it forever.
            return True
        if reading.packet_id == self._last_packet_id:
            return False
        self._last_packet_id = reading.packet_id
        return True


def scanning_mode_for_model(model: str) -> str:
    """Return "active" for scan-response models, else "passive"."""
    return "active" if model in ACTIVE_SCAN_MODELS else "passive"


def pressure_state(previous: bool | None, status: int) -> bool | None:
    """Next H5130 pressure state for an encrypted status byte.

    Status 0x10 is a button-only packet: it carries no pressure update and
    must preserve the previous pressure state instead of publishing false.
    0x11 reports pressure and the button together; 0x01 pressure only;
    0x00 neither.
    """
    if status == 0x10:
        return previous
    return bool(status & 0x01)


def merge_probe_advertisements(
    previous: ProbeAdvertisement | None,
    new: ProbeAdvertisement,
    *,
    now: float,
    previous_seen: Mapping[int, float] | None = None,
    max_age: float = PROBE_FRESHNESS_SECONDS,
) -> tuple[ProbeAdvertisement, dict[int, float]]:
    """Merge a rotating-probe packet into the retained probe state.

    Probes absent from *new* (the other alternating pair) keep their last
    temperature and alarm values while fresh; probes *new* reports as
    disconnected, and probes not seen within *max_age* seconds, are
    dropped. Returns the merged reading and per-probe last-seen times.
    """
    seen = dict(previous_seen or {})
    probes: dict[int, float] = {}
    high: dict[int, float] = {}
    low: dict[int, float] = {}
    if previous is not None and previous.model == new.model:
        for probe, temperature in previous.probes_c.items():
            if probe in new.probes_c or probe in new.disconnected_probes:
                continue
            if now - seen.get(probe, now) > max_age:
                seen.pop(probe, None)
                continue
            probes[probe] = temperature
            if previous.high_alarm_c and probe in previous.high_alarm_c:
                high[probe] = previous.high_alarm_c[probe]
            if previous.low_alarm_c and probe in previous.low_alarm_c:
                low[probe] = previous.low_alarm_c[probe]
    for probe in new.disconnected_probes:
        seen.pop(probe, None)
    probes.update(new.probes_c)
    # Alarm values ride in the same packet as their probe: a probe present
    # without an alarm value has no alarm set, so do not retain an old one.
    high.update(new.high_alarm_c or {})
    low.update(new.low_alarm_c or {})
    for probe in new.probes_c:
        seen[probe] = now
    merged = ProbeAdvertisement(
        new.model,
        probes,
        new.ambient_c if new.ambient_c is not None else (previous.ambient_c if previous else None),
        high or None,
        low or None,
        new.disconnected_probes,
    )
    return merged, seen


def sensor_model_from_ble_name(name: str | None) -> str | None:
    """Return a supported passive-climate model encoded in a local name."""
    if not name:
        return None
    normalized = name.upper()
    if "5610" in normalized:
        # Bounded identity only (GVH5610_ is the evidenced APK
        # normalisation); a bare substring never claims H5610.
        return "H5610" if h5610_name_matches(name) else None
    if "R5112" in normalized:
        return "R5112"
    # The H5140's own reference advertisement is named ``GV5140xxxx``.
    # Unlike the other Govee names it omits the literal model-prefix H.
    if "5140" in normalized:
        return "H5140"
    # H5179 has both ``Govee_H5179`` and compact ``GV5179`` advertisements.
    if "5179" in normalized:
        return "H5179"
    if "5178" in normalized:
        return "H5178"
    for model in PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS:
        if model[1:] in normalized:
            return model
    match = _MODEL_RE.search(normalized)
    if match is None:
        return None
    model = match.group(0)
    return model if model in PASSIVE_SENSOR_MODELS else None


def _decode_packed_temp_humidity(data: bytes) -> tuple[float, float, int, bool]:
    """Decode Govee's 24-bit signed temperature/humidity/battery payload."""
    value = (data[0] << 16) + (data[1] << 8) + data[2]
    temperature = int((value & 0x7FFFFF) / 1000) / 10.0
    if value & 0x800000:
        temperature = -temperature
    humidity = ((value & 0x7FFFFF) % 1000) / 10.0
    return temperature, humidity, data[3] & 0x7F, bool(data[3] & 0x80)


def _decode_temp_humidity(data: bytes) -> tuple[float, float]:
    value = (data[0] << 16) + (data[1] << 8) + data[2]
    temperature = int((value & 0x7FFFFF) / 1000) / 10.0
    if value & 0x800000:
        temperature = -temperature
    return temperature, ((value & 0x7FFFFF) % 1000) / 10.0


def parse_climate_advertisement(name: str | None, manufacturer_data: Mapping[int, bytes]) -> ClimateAdvertisement | None:
    """Parse the common temperature/humidity sensor formats for *name*.

    Matching is model-first.  That avoids treating a same-length Govee light
    advertisement as a climate reading merely because it shares a company id.
    """
    model = sensor_model_from_ble_name(name)
    if model is None:
        return None
    if model in _TEMP_HUMID_FAMILY:
        from .sensor_family_protocol import parse_new_climate_advertisement

        reading = parse_new_climate_advertisement(name, manufacturer_data)
        if reading is None:
            return None
        return ClimateAdvertisement(
            reading.model, reading.temperature_c, reading.humidity_pct, reading.battery_pct
        )
    for payload in manufacturer_data.values():
        if model in _TEMP_HUMID_6 and len(payload) == 6:
            temperature, humidity, battery, error = _decode_packed_temp_humidity(payload[1:5])
        elif model in _TEMP_HUMID_7 and len(payload) == 7:
            temp_raw, humidity_raw, battery = _PACKED_TEMP_HUMID_BATTERY.unpack(payload[1:6])
            temperature, humidity, error = temp_raw / 100, humidity_raw / 100, False
        elif model in _TEMP_HUMID_9 and len(payload) == 9:
            temp_raw, humidity_raw, battery = _PACKED_TEMP_HUMID_BATTERY.unpack(payload[1:6])
            temperature, humidity, error = temp_raw / 100, humidity_raw / 100, False
        elif model == "H5179" and len(payload) == 9:
            temp_raw, humidity_raw, battery = _PACKED_TEMP_HUMID_BATTERY.unpack(payload[4:9])
            temperature, humidity, error = temp_raw / 100, humidity_raw / 100, False
        elif model in _TEMP_HUMID_PACKED and len(payload) in {6, 8}:
            temperature, humidity, battery, error = _decode_packed_temp_humidity(payload[2:6])
        else:
            continue
        if error or not -40 <= temperature <= 100 or not 0 <= humidity <= 100 or not 0 <= battery <= 100:
            continue
        return ClimateAdvertisement(model, temperature, humidity, battery)
    return None


def probe_count(model: str) -> int:
    """Return the maximum number of advertised probes for a supported model."""
    return _PROBE_COUNT[model]


def _probe_temperature(value: int) -> float | None:
    return None if value < 0 else value / 100


def parse_probe_advertisement(name: str | None, manufacturer_data: Mapping[int, bytes]) -> ProbeAdvertisement | None:
    """Decode fixed-layout wired-probe formats (Apache-2.0 reference parser)."""
    model = sensor_model_from_ble_name(name)
    if model not in PASSIVE_PROBE_SENSOR_MODELS:
        return None
    for payload in manufacturer_data.values():
        probes: dict[int, float | None]
        high: dict[int, float | None] = {}
        low: dict[int, float | None] = {}
        if model in {"H5181", "H5183"} and len(payload) == 14:
            first, alarm = struct.unpack(">hh", payload[8:12])
            probes = {1: _probe_temperature(first)}
            high = {1: _probe_temperature(alarm)}
        elif model == "H5182" and len(payload) == 17:
            first, first_alarm, _gap, second, second_alarm = struct.unpack(">hhbhh", payload[8:17])
            probes = {1: _probe_temperature(first), 2: _probe_temperature(second)}
            high = {1: _probe_temperature(first_alarm), 2: _probe_temperature(second_alarm)}
        elif model == "H5185" and len(payload) == 20:
            first, first_alarm, _gap, second, second_alarm = struct.unpack(">hhhhh", payload[8:18])
            probes = {1: _probe_temperature(first), 2: _probe_temperature(second)}
            high = {1: _probe_temperature(first_alarm), 2: _probe_temperature(second_alarm)}
        elif model == "H5191" and len(payload) == 20:
            first, alarm, _gap, ambient = struct.unpack(">hhhh", payload[8:16])
            probes = {1: _probe_temperature(first)}
            high = {1: _probe_temperature(alarm)}
        elif model == "H5184" and len(payload) == 17:
            ids = _FOUR_PROBE_IDS.get(payload[6])
            if ids is None:
                continue
            first, first_alarm, _gap, second, second_alarm = struct.unpack(">hhbhh", payload[8:17])
            probes = {ids[0]: _probe_temperature(first), ids[1]: _probe_temperature(second)}
            high = {ids[0]: _probe_temperature(first_alarm), ids[1]: _probe_temperature(second_alarm)}
        elif model == "H5198" and len(payload) == 20:
            ids = _FOUR_PROBE_IDS.get(payload[6])
            if ids is None:
                continue
            first, first_alarm, first_low, second, second_alarm, second_low = struct.unpack(">hhhhhh", payload[8:20])
            probes = {ids[0]: _probe_temperature(first), ids[1]: _probe_temperature(second)}
            high = {ids[0]: _probe_temperature(first_alarm), ids[1]: _probe_temperature(second_alarm)}
            low = {ids[0]: _probe_temperature(first_low), ids[1]: _probe_temperature(second_low)}
        else:
            continue
        valid = {probe: temperature for probe, temperature in probes.items() if temperature is not None}
        disconnected = frozenset(probe for probe, temperature in probes.items() if temperature is None)
        if valid or disconnected:
            return ProbeAdvertisement(
                model, valid, ambient / 100 if model == "H5191" else None,
                # No alarm for a disconnected probe, even if the packet
                # still carries a stale alarm value for it.
                {probe: alarm for probe, alarm in high.items() if alarm is not None and probe in valid} or None,
                {probe: alarm for probe, alarm in low.items() if alarm is not None and probe in valid} or None,
                disconnected,
            )
    return None


def parse_environment_advertisement(name: str | None, manufacturer_data: Mapping[int, bytes]) -> EnvironmentAdvertisement | None:
    """Decode H5140 CO2 and H5106 PM2.5 advertisements without connecting."""
    model = sensor_model_from_ble_name(name)
    if model not in PASSIVE_ENVIRONMENT_SENSOR_MODELS:
        return None
    for payload in manufacturer_data.values():
        if model == "H5140" and len(payload) == 8:
            temperature, humidity = _decode_temp_humidity(payload[2:5])
            co2 = int.from_bytes(payload[5:7], "big")
            if not payload[7] and -40 <= temperature <= 100 and 0 <= humidity <= 100:
                return EnvironmentAdvertisement(model, temperature, humidity, co2_ppm=co2)
        elif model == "H5106" and len(payload) == 6:
            value = int.from_bytes(payload[2:6], "big")
            magnitude = value & 0x7FFFFFFF
            temperature = int(magnitude / 1_000_000) / 10.0
            if value & 0x80000000:
                temperature = -temperature
            humidity = int((magnitude % 1_000_000) / 1000) / 10.0
            pm25 = magnitude % 1000
            if -40 <= temperature <= 100 and 0 <= humidity <= 100:
                return EnvironmentAdvertisement(model, temperature, humidity, pm25_ug_m3=pm25)
    return None


def parse_presence_advertisement(name: str | None, manufacturer_data: Mapping[int, bytes]) -> PresenceAdvertisement | None:
    model = sensor_model_from_ble_name(name)
    if model != "H5127":
        return None
    for payload in manufacturer_data.values():
        if len(payload) == 6 and payload.startswith((b"\xec\x00\x01\x01", b"\xec\x00\x02\x01")):
            return PresenceAdvertisement(model, payload[4] == 1, payload[5] == 17)
    return None


def parse_dual_probe_advertisement(name: str | None, manufacturer_data: Mapping[int, bytes]) -> DualProbeAdvertisement | None:
    model = sensor_model_from_ble_name(name)
    if model not in PASSIVE_DUAL_PROBE_SENSOR_MODELS:
        return None
    for payload in manufacturer_data.values():
        if len(payload) != 8:
            continue
        probe = 1 if payload[7] == 0x41 else 2 if payload[7] == 0x82 else 0
        if probe == 0:
            continue
        temperature, humidity, battery, error = _decode_packed_temp_humidity(payload[2:6])
        if not error and -40 <= temperature <= 100 and 0 <= humidity <= 100:
            return DualProbeAdvertisement(model, {probe: temperature}, humidity if probe == 1 else None, battery)
    return None


def parse_multi_sensor_advertisement(name: str | None, manufacturer_data: Mapping[int, bytes]) -> MultiSensorAdvertisement | None:
    """Decode an H5178 primary/remote reading from its 9-byte broadcast."""
    if sensor_model_from_ble_name(name) != "H5178":
        return None
    for payload in manufacturer_data.values():
        if len(payload) != 9 or payload[2] not in {0, 1}:
            continue
        temperature, humidity, battery, error = _decode_packed_temp_humidity(payload[3:7])
        if error or not -40 <= temperature <= 100 or not 0 <= humidity <= 100 or not 0 <= battery <= 100:
            continue
        role = "primary" if payload[2] == 0 else "remote"
        return MultiSensorAdvertisement("H5178", {role: ClimateAdvertisement("H5178", temperature, humidity, battery)})
    return None


def parse_six_probe_advertisement(manufacturer_data: Mapping[int, bytes], service_uuids: tuple[str, ...] = ()) -> SixProbeAdvertisement | None:
    """Decode the anonymous H5055 format only when its service UUID confirms it."""
    if "00005550-0000-1000-8000-00805f9b34fb" not in {uuid.lower() for uuid in service_uuids}:
        return None
    pairs = {0: ((1, 0x01), (2, 0x02)), 64: ((3, 0x04), (4, 0x08)), 128: ((5, 0x10), (6, 0x20))}
    for payload in manufacturer_data.values():
        if len(payload) != 20 or (pair := pairs.get(payload[3] & 0xC0)) is None:
            continue
        first, _min_first, _max_first, _gap, second, _min_second, _max_second = struct.unpack("<hhhchhh", payload[5:18])
        values = (first, second)
        probes = {probe: float(values[index]) for index, (probe, flag) in enumerate(pair) if payload[3] & flag and values[index] >= 0}
        if probes:
            return SixProbeAdvertisement("H5055", probes, payload[2] & 0x7F)
    return None


def _crc16(data: bytes) -> int:
    crc = 0x1D0F
    for byte in data:
        for bit in range(7, -1, -1):
            crc = ((crc << 1) ^ (0x1021 if ((crc >> 15) ^ (byte >> bit)) & 1 else 0)) & 0xFFFF
    return crc


def parse_encrypted_event_advertisement(name: str | None, manufacturer_data: Mapping[int, bytes]) -> EncryptedEventAdvertisement | None:
    """Decode the app/reference AES-ECB advertisement used by H512x/H5130."""
    model = sensor_model_from_ble_name(name)
    if model not in PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS:
        return None
    # Imported lazily so the pure parsers/helpers stay importable (and
    # unit-testable) without the cryptography package installed.
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    for payload in manufacturer_data.values():
        if len(payload) != 24 or _crc16(payload[6:22]) != int.from_bytes(payload[22:24], "big"):
            continue
        key = payload[2:6] + bytes(12)
        decryptor = Cipher(algorithms.AES(key[::-1]), modes.ECB()).decryptor()
        decoded = (decryptor.update(payload[6:22][::-1]) + decryptor.finalize())[::-1]
        decoded_model = {3: "H5121", 8: "H5122", 2: "H5123", 9: "H5124", 10: "H5125", 11: "H5126", 13: "H5130"}.get(decoded[2])
        if decoded_model == model:
            return EncryptedEventAdvertisement(model, decoded[4], decoded[5], packet_id=bytes(payload))
    return None


def parse_passive_sensor_advertisement(name: str | None, manufacturer_data: Mapping[int, bytes], service_uuids: tuple[str, ...] = ()):
    """Decode any currently supported advertisement-only Govee sensor family."""
    return (
        parse_h5610_advertisement(name, dict(manufacturer_data), service_uuids)
        or parse_climate_advertisement(name, manufacturer_data)
        or parse_probe_advertisement(name, manufacturer_data)
        or parse_environment_advertisement(name, manufacturer_data)
        or parse_presence_advertisement(name, manufacturer_data)
        or parse_dual_probe_advertisement(name, manufacturer_data)
        or parse_six_probe_advertisement(manufacturer_data, service_uuids)
        or parse_multi_sensor_advertisement(name, manufacturer_data)
        or parse_encrypted_event_advertisement(name, manufacturer_data)
    )
