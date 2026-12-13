"""Local BLE protocol for H5196/H5199 meat-probe thermometers.

Evidence: uncle AI APK investigation 2026-12-13 (READ-FIRST +
Results, section "H5196/H5199: local BLE controller map
recovered"), extracted evidence packet
``H5196-H5199-controller-map.csv`` (21 controllers, SHA-256
03eff6c1... verified against SHA256SUMS.json, all 2937 packet
files verified) and the recovered 7.5.30 sources under
``apk-evidence/recovered-7.5.30/h5199/`` (pact_h5199 package),
cross-checked against the 7.6.21 base classes
(``base2newth.AbsSingleController`` / ``BleThProtocol``) and
``base2home.pact.BleUtil.generate20Bytes``.  Protocol facts are
implemented in original code; no proprietary source is copied.

Wire facts, exactly as evidenced:

* Goods types (pact/Support.java): H5199 -> 155, H5196 -> 169.
  Both models share this dedicated stack; the model override is
  probe count: Vm4OpManager reads preset probe 1 only on H5196
  and probes 1+2 on H5199, so H5196 exposes one probe and H5199
  two.  The heartbeat body always carries two probe slots; the
  second slot is never surfaced for H5196.
* GATT (H5199BleComm / H5199Heart / H5199NotifyComm /
  H5199DataComm): service ``00010203-0405-0607-0809-0a0b0c0d1910``,
  write ``...2b11``, notify/heartbeat ``...2b10``, historical
  data ``...2b12`` (this family uses 2b12 for history, not as a
  protocol-version/encryption characteristic).
* Frame: 20 bytes, byte 0 = proType (0xAA read, 0x33 write,
  0xEE notify), byte 1 = command, payload from byte 2, zero
  padding, byte 19 = XOR of bytes 0..18 (BleUtil.generate20Bytes
  / getBCC).  Read replies correlate on (0xAA, command) and the
  parser receives the 17-byte body after the 2-byte header
  (AbsSingleController.onResult); write replies correlate on
  (0x33, command) with body byte 0 == 0 meaning success
  (``f(value[2] == 0)``).  An 0xAB-prefixed frame takes a
  separate APK path (H5199BleComm.isSelfComm) and is deliberately
  NOT decoded here.  Notify frames (0xEE, command) carry the
  same 17-byte body form (Notify4ProbePair reads bytes17).
* Temperatures are signed big-endian int16 hundredths of a
  degree Celsius; 0xFFFF and 0xFFF6 are unavailable sentinels
  (BbqConstant.E / TemUtil.getTemValue4Bbq).

Register map: the 21 CSV controllers plus Controller4PresetFtTemp
(command 0x12 via BbqBleProtocol.y), which is present in the
recovered sources and in the app connect sequence but absent
from the CSV; it is recorded separately so the CSV count stays
honest.  Inclusion in the map does not authorize sending every
command: pairing/clearing/history/OTA-stop builders exist for
completeness and are never part of a poll (see
``POLL_READ_COMMANDS`` / ``connect_sequence_frames``).

Firmware gates (pact_bbqnew.BbqFucSupport): auto-reduce-brightness
read (``e``) and volume-gear read (``p``) are gated to other SKUs
(H5191/H5192/H5194/H5198/H5055/H5610) -- neither H5196 nor H5199
passes, so the app reads the buzzer switch instead of volume and
does not read auto-reduce on these models.  That override is
preserved: those reads/writes are not polled and their entities
are not created; the builders/parsers remain for the traced
grammar.  The auto-reduce *write* proType is
BleProtocolConstants.v1() (a mutable constant whose traced value
could not be pinned from the packet), so no write frame is
invented for it -- ``build_auto_reduce_write_frame`` refuses.

This is app-traced, hardware-unverified support.  Nothing here
opens a session; ``h5199_coordinator`` owns the GATT session.
"""

from __future__ import annotations

import struct
import time
from dataclasses import dataclass, field
from enum import StrEnum

__all__ = [
    "MODELS",
    "GOODS_TYPE_BY_MODEL",
    "PROBE_COUNT_BY_MODEL",
    "SERVICE_UUID",
    "WRITE_UUID",
    "NOTIFY_UUID",
    "HISTORY_UUID",
    "READ_PRO_TYPE",
    "WRITE_PRO_TYPE",
    "NOTIFY_PRO_TYPE",
    "SPECIAL_PRO_TYPE",
    "Register",
    "REGISTER_MAP",
    "PRESET_REGISTER",
    "POLL_READ_COMMANDS",
    "TemperatureUnit",
    "ProbeState",
    "Preset",
    "AutoReduceBrightness",
    "PreWarning",
    "H5199State",
    "probes_for_model",
    "build_frame",
    "build_read_frame",
    "build_write_frame",
    "verify_checksum",
    "extract_body",
    "parse_heart_body",
    "parse_heart_frame",
    "parse_preset_body",
    "build_preset_read_frame",
    "build_preset_write_frame",
    "build_temp_unit_write_frame",
    "parse_temp_unit_body",
    "build_buzzer_write_frame",
    "parse_buzzer_body",
    "build_pre_warn_write_frame",
    "parse_pre_warn_body",
    "build_volume_write_frame",
    "parse_volume_body",
    "parse_auto_reduce_body",
    "build_auto_reduce_write_frame",
    "build_sync_time_write_frame",
    "parse_remain_time_body",
    "parse_device_id_body",
    "parse_wifi_mac_body",
    "parse_version_body",
    "build_probe_pair_frame",
    "build_break_probe_pair_frame",
    "build_clear_probe_frame",
    "build_stop_send_frame",
    "build_iot_tem_data_frame",
    "build_td_set_probe_id_frame",
    "build_td_time_range_frame",
    "parse_notify_probe_pair_body",
    "connect_sequence_frames",
    "poll_read_frames",
    "model_from_ble_name",
]

MODELS = frozenset({"H5196", "H5199"})
GOODS_TYPE_BY_MODEL: dict[str, int] = {"H5199": 155, "H5196": 169}
# Vm4OpManager.f1/U0: H5196 preset probe 1 only, H5199 probes 1+2.
PROBE_COUNT_BY_MODEL: dict[str, int] = {"H5196": 1, "H5199": 2}

_GATT_PREFIX = "00010203-0405-0607-0809-0a0b0c0d"
SERVICE_UUID = f"{_GATT_PREFIX}1910"
WRITE_UUID = f"{_GATT_PREFIX}2b11"
NOTIFY_UUID = f"{_GATT_PREFIX}2b10"
HISTORY_UUID = f"{_GATT_PREFIX}2b12"

READ_PRO_TYPE = 0xAA
WRITE_PRO_TYPE = 0x33
NOTIFY_PRO_TYPE = 0xEE
SPECIAL_PRO_TYPE = 0xAB  # separate APK path; never decoded here
FRAME_SIZE = 20
BODY_SIZE = 17
_SENTINELS = (0xFFFF, 0xFFF6)


def probes_for_model(model: str) -> tuple[int, ...]:
    """Probe numbers for H5196/H5199; anything else raises."""
    count = PROBE_COUNT_BY_MODEL.get(model.strip().upper())
    if count is None:
        raise ValueError(f"no H5196/H5199 local BLE map for {model!r}")
    return tuple(range(1, count + 1))


def model_from_ble_name(name: str | None) -> str | None:
    """Exact H5196/H5199 token in an advertised name, else None."""
    if not name:
        return None
    upper = name.upper()
    for model in sorted(MODELS):
        idx = upper.find(model)
        while idx != -1:
            before = upper[idx - 1] if idx else ""
            after = upper[idx + len(model)] if idx + len(model) < len(upper) else ""
            # Allow the GV prefix (GVH5199...) but no other
            # alphanumeric run-on (H51990, XH5199 are not matches).
            gv_prefix = upper[:idx].endswith("GV") and (
                idx == 2 or not upper[idx - 3].isalnum()
            )
            if (not before.isalnum() or gv_prefix) and not after.isalnum():
                return model
            idx = upper.find(model, idx + 1)
    return None


@dataclass(frozen=True, slots=True)
class Register:
    """One traced controller: command, direction, APK class."""

    command: int
    controller: str
    base_class: str  # AbsOnlyRead/AbsOnlyWrite/AbsSingleController
    name: str

    @property
    def readable(self) -> bool:
        return self.base_class != "AbsOnlyWriteSingleController"

    @property
    def writable(self) -> bool:
        return self.base_class != "AbsOnlyReadSingleController"


# The 21-row CSV map, verbatim (command, controller, superclass).
REGISTER_MAP: tuple[Register, ...] = (
    Register(0x01, "Controller4DeviceId", "AbsOnlyReadSingleController", "device_id"),
    Register(0x02, "Controller4TempUnit", "AbsSingleController", "temp_unit"),
    Register(0x03, "Controller4Heart", "AbsOnlyReadSingleController", "heart"),
    Register(0x04, "Controller4BleHardVersion", "AbsOnlyReadSingleController", "ble_hard_version"),
    Register(0x05, "Controller4BleSoftVersion", "AbsOnlyReadSingleController", "ble_soft_version"),
    Register(0x07, "Controller4SwitchBuzzer", "AbsSingleController", "buzzer"),
    Register(0x0A, "Controller4SyncTime", "AbsOnlyWriteSingleController", "sync_time"),
    Register(0x0C, "Controller4PreWarn", "AbsSingleController", "pre_warn"),
    Register(0x0D, "Controller4WifiHardVersion", "AbsOnlyReadSingleController", "wifi_hard_version"),
    Register(0x0E, "Controller4WifiSoftVersion", "AbsOnlyReadSingleController", "wifi_soft_version"),
    Register(0x0F, "Controller4WifiMac", "AbsOnlyReadSingleController", "wifi_mac"),
    Register(0x20, "Controller4RemainTime", "AbsOnlyReadSingleController", "remain_time"),
    Register(0x21, "Controller4TdSetProbeId", "AbsOnlyWriteSingleController", "td_set_probe_id"),
    Register(0x22, "Controller4TdTimeRange", "AbsOnlyWriteSingleController", "td_time_range"),
    Register(0x23, "Controller4StopSend", "AbsOnlyWriteSingleController", "stop_send"),
    Register(0x24, "Controller4IotTemData", "AbsOnlyWriteSingleController", "iot_tem_data"),
    Register(0x25, "Controller4VolumeGear", "AbsSingleController", "volume_gear"),
    Register(0x26, "Controller4AutoReduceBr", "AbsSingleController", "auto_reduce_brightness"),
    Register(0x40, "Controller4ClearProbe", "AbsOnlyWriteSingleController", "clear_probe"),
    Register(0x41, "Controller4ProbePair", "AbsOnlyWriteSingleController", "probe_pair"),
    Register(0x42, "Controller4BreakProbePair", "AbsOnlyWriteSingleController", "break_probe_pair"),
)
# Present in recovered sources + connect sequence, absent from CSV.
PRESET_REGISTER = Register(
    0x12, "Controller4PresetFtTemp", "AbsSingleController", "preset"
)
_BY_NAME = {r.name: r for r in REGISTER_MAP + (PRESET_REGISTER,)}

# Reads safe for a steady poll on these models (app connect
# sequence U0 minus the sync-time write, plus heart/remain).
# Volume/auto-reduce excluded by the BbqFucSupport gates above;
# pairing/clear/history/stop writes are never polled.
POLL_READ_COMMANDS: tuple[int, ...] = (
    0x03,  # heart
    0x02,  # temp unit
    0x07,  # buzzer (volume gate does not pass for H5196/H5199)
    0x0C,  # pre-warn
    0x20,  # remain time
)


class TemperatureUnit(StrEnum):
    CELSIUS = "celsius"
    FAHRENHEIT = "fahrenheit"

    @property
    def wire_byte(self) -> int:
        # Controller4TempUnit: ordinal, Celsius=0 else Fahrenheit;
        # parse: byte 0 == 0 -> Celsius, anything else Fahrenheit.
        return 0 if self is TemperatureUnit.CELSIUS else 1


def build_frame(pro_type: int, command: int, payload: bytes = b"") -> bytes:
    """20-byte XOR envelope (BleUtil.generate20Bytes)."""
    if not 0 <= pro_type <= 0xFF or not 0 <= command <= 0xFF:
        raise ValueError("pro_type/command must be single bytes")
    if len(payload) > BODY_SIZE:
        raise ValueError("payload exceeds the 17-byte body")
    frame = bytearray(FRAME_SIZE)
    frame[0] = pro_type
    frame[1] = command
    frame[2 : 2 + len(payload)] = payload
    checksum = 0
    for byte in frame[: FRAME_SIZE - 1]:
        checksum ^= byte
    frame[FRAME_SIZE - 1] = checksum
    return bytes(frame)


def build_read_frame(command: int, payload: bytes = b"") -> bytes:
    return build_frame(READ_PRO_TYPE, command, payload)


def build_write_frame(command: int, payload: bytes = b"") -> bytes:
    return build_frame(WRITE_PRO_TYPE, command, payload)


def verify_checksum(frame: bytes) -> bool:
    if len(frame) != FRAME_SIZE:
        return False
    checksum = 0
    for byte in frame[: FRAME_SIZE - 1]:
        checksum ^= byte
    return checksum == frame[FRAME_SIZE - 1]


def extract_body(frame: bytes, *, pro_type: int, command: int) -> bytes | None:
    """17-byte body of a correlated reply, or None.

    Correlation is (proType, command) exactly as
    AbsSingleController.isSameController; the 0xAB special path
    and bad checksums are refused, never guessed at.
    """
    if len(frame) != FRAME_SIZE or not verify_checksum(frame):
        return None
    if frame[0] != pro_type or frame[1] != command:
        return None
    return frame[2 : 2 + BODY_SIZE]


def _temperature(raw: bytes) -> float | None:
    value = struct.unpack(">H", raw[:2])[0]
    if value in _SENTINELS:
        return None
    return struct.unpack(">h", raw[:2])[0] / 100.0


def _encode_temperature(value: float | None) -> bytes:
    # Preset builder: unset / below -10 C is written 0xFFFF.
    if value is None or value < -10.0:
        return b"\xff\xff"
    return struct.pack(">h", round(float(value) * 100))


@dataclass(frozen=True, slots=True)
class ProbeState:
    probe: int
    connected: bool
    inner_c: float | None
    ambient_c: float | None
    battery_pct: int | None
    low_battery: bool
    inner_alarm: bool
    ambient_alarm: bool


def parse_heart_body(body: bytes, model: str) -> tuple[ProbeState, ...]:
    """Decode the 17-byte Controller4Heart.l body.

    Layout: [0:2] device prefix, [2] connected bits, [3] alarm
    bits (inner1/ambient1/inner2/ambient2), then per probe at
    offset 4/9: battery byte (high bit low-battery, low 7 level,
    0xFF disconnected special case -> battery 100 in the APK,
    connected forced False; surfaced here as battery None so a
    disconnected probe never shows a fake 100%), inner and
    ambient signed BE16/100.  Only the model's own probes are
    returned (H5196: probe 1 only).
    """
    if len(body) != BODY_SIZE:
        raise ValueError("17-byte extracted heart body required")
    probes: list[ProbeState] = []
    for probe in probes_for_model(model):
        offset = 4 + 5 * (probe - 1)
        battery = body[offset]
        disconnected = battery == 0xFF
        level = battery & 0x7F
        connected = (
            bool(body[2] & (1 << (probe - 1)))
            and not disconnected
            and level <= 100
        )
        probes.append(
            ProbeState(
                probe=probe,
                connected=connected,
                inner_c=_temperature(body[offset + 1 : offset + 3]),
                ambient_c=_temperature(body[offset + 3 : offset + 5]),
                battery_pct=None if disconnected or level > 100 else level,
                low_battery=False if disconnected else bool(battery & 0x80),
                inner_alarm=bool(body[3] & (1 << (2 * (probe - 1)))),
                ambient_alarm=bool(body[3] & (2 << (2 * (probe - 1)))),
            )
        )
    return tuple(probes)


def parse_heart_frame(frame: bytes, model: str) -> tuple[ProbeState, ...] | None:
    body = extract_body(frame, pro_type=READ_PRO_TYPE, command=0x03)
    return None if body is None else parse_heart_body(body, model)


@dataclass(frozen=True, slots=True)
class Preset:
    """Controller4PresetFtTemp / H5199Cons layout (12-byte body)."""

    probe: int
    inner_high_c: float | None = None
    inner_low_c: float | None = None
    ambient_high_c: float | None = None
    ambient_low_c: float | None = None
    # Raw food-type byte: 0xFE temporary set, 0xFF none, else the
    # PresetFoodType ordinal (kept raw; names are phone-editor UI).
    food_type_raw: int = 0xFF
    food_sub_type: int = -1

    @property
    def temporary_set(self) -> bool:
        return self.food_type_raw == 0xFE


def _check_probe(model: str, probe: int) -> int:
    if probe not in probes_for_model(model):
        raise ValueError(f"probe {probe} does not exist on {model}")
    return probe


def build_preset_read_frame(model: str, probe: int) -> bytes:
    """AA 12 <probe> (read constructor payload h())."""
    return build_read_frame(0x12, bytes([_check_probe(model, probe)]))


def build_preset_write_frame(model: str, preset: Preset) -> bytes:
    _check_probe(model, preset.probe)
    if not 0 <= preset.food_type_raw <= 0xFF:
        raise ValueError("food_type_raw must be a single byte")
    body = bytearray([preset.probe])
    for value in (
        preset.inner_high_c,
        preset.inner_low_c,
        preset.ambient_high_c,
        preset.ambient_low_c,
    ):
        body += _encode_temperature(value)
    body.append(preset.food_type_raw)
    body += struct.pack(">h", preset.food_sub_type)
    return build_write_frame(0x12, bytes(body))


def parse_preset_body(body: bytes, model: str) -> Preset | None:
    """Parse a preset reply body; probe echo must be the model's."""
    if len(body) < 12 or body[0] not in probes_for_model(model):
        return None
    sub_type = struct.unpack_from(">h", body, 10)[0]
    return Preset(
        probe=body[0],
        inner_high_c=_temperature(body[1:3]),
        inner_low_c=_temperature(body[3:5]),
        ambient_high_c=_temperature(body[5:7]),
        ambient_low_c=_temperature(body[7:9]),
        food_type_raw=body[9],
        food_sub_type=sub_type if sub_type >= 1 else -1,
    )


def build_temp_unit_write_frame(unit: TemperatureUnit) -> bytes:
    return build_write_frame(0x02, bytes([unit.wire_byte]))


def parse_temp_unit_body(body: bytes) -> TemperatureUnit:
    return (
        TemperatureUnit.CELSIUS if body[0] == 0 else TemperatureUnit.FAHRENHEIT
    )


def build_buzzer_write_frame(on: bool) -> bytes:
    return build_write_frame(0x07, bytes([1 if on else 0]))


def parse_buzzer_body(body: bytes) -> bool:
    return body[0] == 1


@dataclass(frozen=True, slots=True)
class PreWarning:
    enabled: bool
    threshold_c: float


def build_pre_warn_write_frame(pre_warn: PreWarning) -> bytes:
    # [enabled, signed BE16 threshold*100]; truncating cast in APK.
    payload = bytes([1 if pre_warn.enabled else 0]) + struct.pack(
        ">h", int(pre_warn.threshold_c * 100)
    )
    return build_write_frame(0x0C, payload)


def parse_pre_warn_body(body: bytes) -> PreWarning:
    # TemUtil.getTemValue; BbqConstant.t0 (0.0) maps to 5.0 default.
    value = _temperature(body[1:3])
    return PreWarning(
        enabled=body[0] != 0,
        threshold_c=5.0 if value in (None, 0.0) else value,
    )


def build_volume_write_frame(gear: int) -> bytes:
    if not 0 <= gear <= 0xFF:
        raise ValueError("volume gear must be a single byte")
    return build_write_frame(0x25, bytes([gear]))


def parse_volume_body(body: bytes) -> int:
    return body[0]


@dataclass(frozen=True, slots=True)
class AutoReduceBrightness:
    enabled: bool
    brightness_raw: int
    time_raw: int
    field_u16: int  # unsigned BE16 at body[3:5], semantics untraced


def parse_auto_reduce_body(body: bytes) -> AutoReduceBrightness:
    return AutoReduceBrightness(
        enabled=body[0] == 1,
        brightness_raw=body[1],
        time_raw=body[2],
        field_u16=struct.unpack_from(">H", body, 3)[0],
    )


def build_auto_reduce_write_frame(*_args: object) -> bytes:
    """Refused: write proType is an unpinned mutable constant.

    Controller4AutoReduceBr.getProType() returns
    BleProtocolConstants.v1() for writes instead of 0x33; the
    packet does not pin that value, so no frame is invented.
    """
    raise ValueError(
        "auto-reduce-brightness write proType (BleProtocolConstants"
        ".v1()) is not pinned by the evidence; refusing to invent it"
    )


def build_sync_time_write_frame(epoch_seconds: int) -> bytes:
    """33 0A + little-endian int32 minutes (getTimeStamp)."""
    minutes = int(epoch_seconds) // 60
    return build_write_frame(0x0A, struct.pack("<i", minutes))


def parse_remain_time_body(body: bytes, model: str) -> dict[int, tuple[int, int]]:
    """Per-probe (hour, minute) raw bytes, model's probes only."""
    return {
        probe: (body[2 * (probe - 1)], body[2 * (probe - 1) + 1])
        for probe in probes_for_model(model)
    }


def parse_device_id_body(body: bytes) -> str:
    """8-byte device id as reversed colon hex (toAddressBytes
    hFirst=false), leading 00:00: stripped as the APK does."""
    address = ":".join(f"{byte:02X}" for byte in reversed(body[:8]))
    return address[6:] if address.startswith("00:00:") else address


def parse_wifi_mac_body(body: bytes) -> str | None:
    """6-byte Wi-Fi MAC, forward colon hex; all-zero is absent."""
    mac = body[:6]
    if not any(mac):
        return None
    return ":".join(f"{byte:02X}" for byte in mac)


def parse_version_body(body: bytes) -> str:
    """NUL-terminated version string (BleUtil.getStrData)."""
    return body.split(b"\x00", 1)[0].decode("utf-8", errors="replace")


def _probe_byte(probe: int) -> bytes:
    if probe not in (1, 2):
        raise ValueError("probe must be 1 or 2")
    return bytes([probe])


def build_probe_pair_frame(probe: int) -> bytes:
    return build_write_frame(0x41, _probe_byte(probe))


def build_break_probe_pair_frame() -> bytes:
    return build_write_frame(0x42)


def build_clear_probe_frame(probe: int) -> bytes:
    return build_write_frame(0x40, _probe_byte(probe))


def build_stop_send_frame() -> bytes:
    """OTA stop-send write (empty payload; i() returns null)."""
    return build_write_frame(0x23)


def build_iot_tem_data_frame(
    probe: int, start_offset: int, field_raw: int, minutes: int
) -> bytes:
    """33 24 [probe, BE16, BE16, BE32 minutes] history request."""
    payload = (
        _probe_byte(probe)
        + struct.pack(">h", start_offset)
        + struct.pack(">h", field_raw)
        + struct.pack(">i", minutes)
    )
    return build_write_frame(0x24, payload)


def build_td_set_probe_id_frame(probe: int) -> bytes:
    return build_write_frame(0x21, _probe_byte(probe))


def build_td_time_range_frame(start_offset: int) -> bytes:
    payload = struct.pack(">h", start_offset) + struct.pack(">h", 0)
    return build_write_frame(0x22, payload)


def parse_notify_probe_pair_body(body: bytes) -> tuple[int, int] | None:
    """EE 41 notify: [flag, probe, signed BE16]; flag 0 = none."""
    if len(body) < 4 or body[0] == 0:
        return None
    return body[1], struct.unpack_from(">h", body, 2)[0]


def connect_sequence_frames(model: str, *, epoch_seconds: int) -> tuple[bytes, ...]:
    """App connect sequence (Vm4OpManager.U0) for H5196/H5199.

    Sync-time write first, BLE/Wi-Fi versions, preset(s) (probe 2
    only on H5199), temp unit, pre-warn, buzzer (volume and
    auto-reduce gates do not pass for these SKUs), then heart.
    """
    frames = [
        build_sync_time_write_frame(epoch_seconds),
        build_read_frame(0x04),
        build_read_frame(0x05),
        build_read_frame(0x0D),
        build_read_frame(0x0E),
        build_preset_read_frame(model, 1),
    ]
    if model.strip().upper() == "H5199":
        frames.append(build_preset_read_frame(model, 2))
    frames += [
        build_read_frame(0x02),
        build_read_frame(0x0C),
        build_read_frame(0x07),
        build_read_frame(0x03),
        build_read_frame(0x20),
    ]
    return tuple(frames)


def poll_read_frames(model: str) -> tuple[bytes, ...]:
    """Steady-state reads: heart/settings/remain + preset(s)."""
    frames = [build_read_frame(cmd) for cmd in POLL_READ_COMMANDS]
    frames += [
        build_preset_read_frame(model, probe)
        for probe in probes_for_model(model)
    ]
    return tuple(frames)


@dataclass(slots=True)
class H5199State:
    """Merged state from correlated reply/notify frames."""

    model: str
    probes: dict[int, ProbeState] = field(default_factory=dict)
    presets: dict[int, Preset] = field(default_factory=dict)
    temp_unit: TemperatureUnit | None = None
    buzzer_on: bool | None = None
    pre_warn: PreWarning | None = None
    remain_time: dict[int, tuple[int, int]] = field(default_factory=dict)
    device_id: str | None = None
    wifi_mac: str | None = None
    versions: dict[str, str] = field(default_factory=dict)
    pair_notify: tuple[int, int] | None = None
    # F4 freshness: monotonic acquisition stamps.  Only a real
    # heartbeat (command 0x03) stamps probe temperatures; settings/
    # version/pair traffic stamps settings only and can never
    # refresh temperature age.
    probe_heartbeat_at: dict[int, float] = field(default_factory=dict)
    settings_at: float | None = None

    #: Three 30 s polls without a heartbeat = stale temperature.
    HEARTBEAT_EXPIRY_SECONDS = 90.0

    def probe_fresh(self, probe: int, *, now: float | None = None) -> bool:
        stamp = self.probe_heartbeat_at.get(probe)
        if stamp is None or probe not in self.probes:
            return False
        age = (time.monotonic() if now is None else now) - stamp
        return 0.0 <= age <= self.HEARTBEAT_EXPIRY_SECONDS

    def settings_fresh(self, *, now: float | None = None) -> bool:
        if self.settings_at is None:
            return False
        age = (time.monotonic() if now is None else now) - self.settings_at
        return 0.0 <= age <= self.HEARTBEAT_EXPIRY_SECONDS

    def expire_stale_probes(
        self, *, now: float | None = None
    ) -> tuple[int, ...]:
        """Drop probes whose heartbeat has expired; return removed."""
        moment = time.monotonic() if now is None else now
        removed = tuple(
            probe for probe in list(self.probes)
            if not self.probe_fresh(probe, now=moment)
        )
        for probe in removed:
            self.probes.pop(probe, None)
            self.probe_heartbeat_at.pop(probe, None)
        return removed

    def invalidate_temperatures(self) -> None:
        """Disconnect/failure: no temperature survives as fresh."""
        self.probes.clear()
        self.probe_heartbeat_at.clear()

    def __post_init__(self) -> None:
        self.model = self.model.strip().upper()
        probes_for_model(self.model)

    def ingest_frame(
        self, frame: bytes, *, now: float | None = None
    ) -> bool:
        """Merge one frame; True if it carried recognised state.

        Write acks (0x33) carry no state and return False; state
        changes only from read replies / notify frames, never
        optimistically from a write.
        """
        if len(frame) != FRAME_SIZE or not verify_checksum(frame):
            return False
        pro_type, command = frame[0], frame[1]
        if pro_type == NOTIFY_PRO_TYPE and command == 0x41:
            body = extract_body(frame, pro_type=pro_type, command=command)
            parsed = parse_notify_probe_pair_body(body) if body else None
            if parsed is None:
                return False
            self.pair_notify = parsed
            self.settings_at = time.monotonic() if now is None else now
            return True
        if pro_type != READ_PRO_TYPE:
            return False
        body = extract_body(frame, pro_type=pro_type, command=command)
        if body is None:
            return False
        moment = time.monotonic() if now is None else now
        if command == 0x03:
            for probe in parse_heart_body(body, self.model):
                self.probes[probe.probe] = probe
                self.probe_heartbeat_at[probe.probe] = moment
        elif command == 0x12:
            preset = parse_preset_body(body, self.model)
            if preset is None:
                return False
            self.presets[preset.probe] = preset
        elif command == 0x02:
            self.temp_unit = parse_temp_unit_body(body)
        elif command == 0x07:
            self.buzzer_on = parse_buzzer_body(body)
        elif command == 0x0C:
            self.pre_warn = parse_pre_warn_body(body)
        elif command == 0x20:
            self.remain_time = parse_remain_time_body(body, self.model)
        elif command == 0x01:
            self.device_id = parse_device_id_body(body)
        elif command == 0x0F:
            self.wifi_mac = parse_wifi_mac_body(body)
        elif command in (0x04, 0x05, 0x0D, 0x0E):
            name = {0x04: "ble_hard", 0x05: "ble_soft",
                    0x0D: "wifi_hard", 0x0E: "wifi_soft"}[command]
            self.versions[name] = parse_version_body(body)
        else:
            return False
        if command != 0x03:
            self.settings_at = moment
        return True
