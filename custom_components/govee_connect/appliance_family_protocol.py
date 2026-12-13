"""Local BLE frames for Govee appliance families beyond primary power.

Pure module: no Home Assistant imports, no I/O.  Every layout here is taken
from a named decompiled controller/bean in the Govee Home APK evidence
(dex5 ``com.govee.h71xx`` packages, dex18 ``com.govee.base_h71xx``, dex16
``com.govee.base2light.ble.controller``); the inventory in
``inventory-appliances.md`` cites the exact file/class per family.  Nothing
here is inferred from a model name: a model only gets a builder when the APK
package that serves that SKU (its ``Support``/``ApplicationImp`` SKU list)
contains the controller.  Models without that evidence raise
:class:`InsufficientEvidenceError` instead of sending an invented frame.

Envelope (dex16 ``AbsSingleController`` + ``BleUtils.generate20Bytes``):
20 bytes, ``[pro, command, payload..., 0 padding, XOR of bytes 0..18]``.
Reads use pro ``0xAA``; ordinary writes pro ``0x33``; the
``AbsSingelMultiSyncController`` families override the write pro to ``0x3A``
(``BleProtocolConstants.v1()`` in dex18 ``base_h71xx/sku_base``) and their
write replies carry the full body from byte 2, while ordinary write replies
carry a success byte at byte 2 (``AbsSingleController.t()``: ``value[2]==0``)
and any body from byte 3.  Read replies carry the body from byte 2.

This module does not replace ``appliance_protocol.py`` (H7172 ice-maker power
/ work status and kettle temperature stay there); it adds the mode, gear,
humidity, temperature, timer and setting frames those families were missing.
No hardware claim is made: these are APK serializer layouts, unproven on a
physical device until tested against one.
"""

from __future__ import annotations


from dataclasses import dataclass, field
from enum import StrEnum

FRAME_SIZE = 20
PRO_READ = 0xAA
PRO_WRITE = 0x33
PRO_WRITE_SYNC = 0x3A  # BleProtocolConstants.v1() == DiyConstant.W == 58

CMD_POWER = 0x01
CMD_MODE = 0x05  # BleProtocolConstants.d0()
CMD_SETTING = 0x1F  # BleProtocolConstants.D() == 31
CMD_ABNORMAL = 0x17  # BleProtocolConstants.w() == 23
CMD_STATE = 0x19  # BleProtocolConstants.X0()/O() == 25
CMD_TIMER_GROUP = 0x13  # BleProtocolConstants.k1() == 19
CMD_CONSTANT_TEMP = 0x1A  # BleProtocolConstants.E() == 26
CMD_KEEP_WARM = 0x22  # BleProtocolConstants.a0() == 34
CMD_DELAY_START = 0x23  # BleProtocolConstants.I() == 35
CMD_REAL_TIME_TEMP = 0x10  # BleProtocolConstants.P() == 16

# GATT identifiers evidenced in the APK packages (service/write appear in the
# dex5/dex18 h71xx sources; read is the coordinator's existing notify char).
CONTROL_SERVICE_UUID = "00010203-0405-0607-0809-0a0b0c0d1910"
WRITE_UUID = "00010203-0405-0607-0809-0a0b0c0d2b11"
READ_UUID = "00010203-0405-0607-0809-0a0b0c0d2b10"


class LocalVerdict(StrEnum):
    IMPLEMENTABLE = "implementable"
    CLOUD_ONLY = "cloud_only"
    INSUFFICIENT = "insufficient_evidence"


class InsufficientEvidenceError(ValueError):
    # Pure builders raise this before any frame exists: explicit
    # pre-send marker for routing classifiers (R7).
    pre_send = True

    """Raised when no APK-evidenced local layout exists for the request."""


def _xor(data: bytes | bytearray) -> int:
    out = 0
    for byte in data:
        out ^= byte
    return out


def build_frame(pro: int, command: int, payload: bytes = b"") -> bytes:
    """Build one 20-byte XOR-signed frame (``BleUtils.generate20Bytes``)."""
    if not 0 <= pro <= 0xFF or not 0 <= command <= 0xFF:
        raise ValueError("pro/command must be single bytes")
    if len(payload) > FRAME_SIZE - 3:
        raise ValueError("payload does not fit a 20-byte frame")
    frame = bytearray((pro, command))
    frame.extend(payload)
    frame.extend(bytes(FRAME_SIZE - 1 - len(frame)))
    frame.append(_xor(frame))
    return bytes(frame)


def parse_frame(frame: bytes) -> tuple[int, int, bytes] | None:
    """Validate a frame; return ``(pro, command, body-from-byte-2)``."""
    if len(frame) != FRAME_SIZE or _xor(frame[:19]) != frame[19]:
        return None
    return frame[0], frame[1], bytes(frame[2:19])


def write_ack_success(frame: bytes, command: int, pro: int = PRO_WRITE) -> bool | None:
    """Ordinary write reply: pro/command match, byte 2 == 0 means success.

    ``AbsSingleController.t()`` in dex16.  ``None`` when the frame is not a
    reply to this command at all.
    """
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != pro or parsed[1] != command:
        return None
    return frame[2] == 0


def _byte(value: int, name: str) -> int:
    if type(value) is not int or not 0 <= value <= 0xFF:
        raise ValueError(f"{name} must be an int in 0..255")
    return value


def _be16(value: int) -> bytes:
    """``BleUtil.getSignedBytesFor2(value, true)``: big-endian signed 16-bit."""
    if type(value) is not int or not -0x8000 <= value <= 0xFFFF:
        raise ValueError("value does not fit 16 bits")
    return (value & 0xFFFF).to_bytes(2, "big")


def _be16_signed(data: bytes) -> int:
    return int.from_bytes(data[:2], "big", signed=True)


# --------------------------------------------------------------------------
# Capability table.  One row per APK package group; ``models`` are the SKUs
# that package's Support/ApplicationImp lists, not name-pattern guesses.
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class ApplianceFamily:
    family: str
    models: tuple[str, ...]
    apk_package: str
    verdict: LocalVerdict
    mode_write_pro: int | None  # pro byte for CMD_MODE writes, None = no mode write
    modes: dict[str, int] = field(default_factory=dict)
    capabilities: tuple[str, ...] = ()
    evidence: tuple[str, ...] = ()
    gates: str = ""


FAMILIES: tuple[ApplianceFamily, ...] = (
    ApplianceFamily(
        "fan_h7111", ("H7111", "H7101", "H7102"), "com.govee.h7111",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE,
        {"gear": 1, "custom": 2, "auto": 3, "sleep": 5, "natural": 6, "storm": 7},
        ("mode", "gear", "custom", "auto", "shake", "current_mode"),
        ("dex5 h7111/ble/controller/Mode{,Gear,Auto,Custom,Cur,Shake}Controller.java",
         "dex5 h7111/adjust/Mode.java", "dex5 h7111/pact/Support.java (H7101/H7102)"),
    ),
    ApplianceFamily(
        "fan_h7105", ("H7105", "H7103", "H7107"), "com.govee.h7105",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 2, "sleep": 3, "natural": 4, "custom": 5},
        ("mode", "gear", "shake_oscillation", "common_switch_read"),
        ("dex5 h7105/ble/controller/H7105{Mode,Shake}Controller.java",
         "dex5 h7105/adjust/{Mode,ShakeBean}.java",
         "dex5 h7105/pact/Support.java (H7103/H7107)"),
        "Mode byte values differ from h7111 (auto=2, custom=5); do not merge.",
    ),
    ApplianceFamily(
        "fan_h7112", ("H7112",), "com.govee.h7112",
        LocalVerdict.INSUFFICIENT, None,
        {"gear": 1, "auto": 2, "sleep": 3, "natural": 4},
        (),
        ("dex5 h7112/bean/Mode.java", "dex5 h7112/BleSwitchCmdBuilderV1.java"),
        "Mode bean exists but no mode controller serializer in dex5; "
        "write layout unproven, so no builder is offered.",
    ),
    ApplianceFamily(
        "fan_h7106", ("H7106",), "com.govee.h7106",
        LocalVerdict.INSUFFICIENT, None, {}, (),
        ("dex5 h7106/config/H7106TempConfigObject.java",),
        "No BLE controller package in evidence; power-only stays as-is.",
    ),
    ApplianceFamily(
        "purifier_h7121", ("H7121",), "com.govee.h7121",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE, {},
        ("gear", "child_lock", "filter_state", "indicator_light", "night_light"),
        ("dex5 h7121/ble/controller/{Gear,ChildLock,FilterState,IndicatorLight,NightLight}Controller.java",
         "dex5 h7121/BleProtocolConstants.java"),
        "Gear is cmd 0x05 payload [gear] alone, not [mode, gear].",
    ),
    ApplianceFamily(
        "purifier_h7122", ("H7122",), "com.govee.h7122",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE,
        {"gear": 1, "custom": 2, "auto": 3, "sleep": 5},
        ("mode", "air_quality", "child_lock", "filter_state", "timer_group"),
        ("dex5 h7122/ble/controller/{Mode,CustomMode,AirQuality,ChildLock,FilterState,TimerGroupControllerV3}.java",
         "dex5 h7122/adjust/{Mode,ModeInfo}.java"),
        "CustomModeController alone uses the sync pro 0x3A.",
    ),
    ApplianceFamily(
        "purifier_h7120", ("H7120",), "com.govee.h7120",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3, "sleep": 5},
        ("mode", "state_air_quality"),
        ("dex5 h7120/ble/controller/{Mode,StateInfo}Controller.java",
         "dex5 h7120/adjust/{Mode,ModeInfo}.java"),
    ),
    ApplianceFamily(
        "purifier_h7123", ("H7123",), "com.govee.h7123",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3, "sleep": 5},
        ("mode", "state_air_quality"),
        ("dex5 h7123/ble/controller/{Mode,StateInfo}Controller.java",
         "dex5 h7123/adjust/{Mode,ModeInfo}.java"),
    ),
    ApplianceFamily(
        "purifier_h7126", ("H7126", "H7127"), "com.govee.h7126",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "custom": 2, "auto": 3},
        ("gear", "custom", "current_mode", "state"),
        ("dex5 h7126/ble/controller/Mode{Gear,Custom,Cur}Controller.java",
         "dex5 h7126/ble/controller/bean/Mode.java",
         "dex5 h7126/H7126ApplicationImp.java (H7127)"),
    ),
    ApplianceFamily(
        "purifier_h7129", ("H7129", "H7124", "H7128", "H712C"), "com.govee.h7129",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3, "sleep": 5, "turbo": 7},
        ("mode", "current_mode"),
        ("dex5 h7129/ble/controller/ModeController.java",
         "dex5 h7129/bean/{Mode,ModeInfo}.java",
         "dex5 h7129/H7129ApplicationImp.java (H7124/H7128/H712C)",
         "dex5 h7129/pact/Support.java"),
        "Support.java gates some features on hardware+firmware pairs "
        "(e.g. H712C hw 4.01.00/fw>=1.00.12); mode frame itself is shared.",
    ),
    ApplianceFamily(
        "heater_h7130", ("H7130", "H713A"), "com.govee.h7130",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE, {},
        ("gear", "constant_temperature", "child_lock", "rotate",
         "delay_off", "timer_group", "not_disturb", "timer_protected"),
        ("dex5 h7130/ble/controller/{Gear,ConstantTemperature,ChildLock,Rotate,DelayOff,TimerGroup,NotDisturb}Controller.java",
         "dex5 h7130/BleProtocolConstants.java",
         "dex5 h7130/pact/Support.java (H713A)"),
        "Gear is cmd 0x05 payload [gear] alone. Constant-temp V1/V3 share "
        "cmd 0x1A; V3 sets bit7 of the temp high byte for Fahrenheit.",
    ),
    ApplianceFamily(
        "heater_h7132", ("H7132", "H7131", "H713B"), "com.govee.h7132",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3, "fan": 9},
        ("mode", "constant_temperature", "common_switch_read", "timer_protected"),
        ("dex5 h7132/ble/controller/{Mode,ConstantTemperature,CommonSwitch}Controller.java",
         "dex5 h7132/adjust/{Mode,ModeInfo,ModeAuto}.java",
         "dex5 h7132/pact/Support.java (H7131/H713B)"),
        "Auto payload is SKU+firmware gated (Support.t); see "
        "build_heater_auto_write variant parameter.",
    ),
    ApplianceFamily(
        "heater_h7133", ("H7133",), "com.govee.h7133",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3, "fan": 9, "sleep": 5},
        ("mode", "constant_temperature_read", "swing_leaf", "work_status",
         "common_switch_read", "timer_group"),
        ("dex5 h7133/ble/controller/{Mode,ConstantTemperature,SwingLeaf,WorkStatus,CommonSwitch}Controller.java",
         "dex18 base_h71xx/sku_base/protocol/ModeHeater.java",
         "dex5 h7133/adjust/ModeAuto.java"),
        "Auto payload variant is chosen by SKU list in h7135/pact/Support "
        "(H7136/H7137/H7138/H713D/H713E take the new layout).",
    ),
    ApplianceFamily(
        "heater_h7135",
        ("H7135", "H7134", "H7136", "H7137", "H7138", "H713C", "H713D", "H713E"),
        "com.govee.h7135",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3, "fan": 9, "sleep": 5},
        ("mode", "constant_temperature", "common_switch_read", "timer_group",
         "timer_protected"),
        ("dex5 h7135/ble/controller/{Mode,ConstantTemperature,CommonSwitch,TimerGroupController7135}Controller.java",
         "dex5 h7135/adjust/{Mode,ModeInfo,ModeAuto}.java",
         "dex5 h7135/pact/Support.java (SKU list)"),
        "Auto payload is goodsType/protocol gated (Support.F: goods 153 "
        "needs protocol>=1.2; 214/215/222/237/252 always new layout).",
    ),
    ApplianceFamily(
        "humidifier_h7140", ("H7140", "H7146", "H714E"), "com.govee.h7140",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "custom": 2, "auto": 3},
        ("mode", "gear_position"),
        ("dex5 h7140/ble/controller/{H7140Mode,GearPosition}Controller.java",
         "dex5 h7140/model/Mode.java", "dex5 h7140/Support.java (H7146/H714E)"),
    ),
    ApplianceFamily(
        "humidifier_h7141", ("H7141",), "com.govee.h7141",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE,
        {"gear": 1, "custom": 2, "auto": 3},
        ("gear", "auto_humidity", "custom", "current_mode"),
        ("dex5 h7141/ble/controller/Mode{Gear,Auto,Custom,Cur}Controller.java",
         "dex5 h7141/adjust/{Mode,ModeAuto,ModeCustom}.java",
         "dex5 h7141/BleProtocolConstants.java"),
    ),
    ApplianceFamily(
        "humidifier_h7142", ("H7142",), "com.govee.h7142",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE,
        {"gear": 1, "custom": 2, "auto": 3},
        ("gear", "auto_humidity", "custom", "current_mode"),
        ("dex5 h7142/ble/controller/Mode{Gear,Auto,Custom,Cur}Controller.java",
         "dex5 h7142/adjust/{Mode,ModeAuto,ModeCustom}.java"),
    ),
    ApplianceFamily(
        "humidifier_h7143", ("H7143",), "com.govee.h7143",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3},
        ("mode", "common_switch_read"),
        ("dex5 h7143/ble/controller/{H7143Mode,CommonSwitch}Controller.java",
         "dex5 h7143/adjust/{Mode,ModeInfo}.java"),
    ),
    ApplianceFamily(
        "humidifier_h7145", ("H7145", "H7147", "H7148"), "com.govee.h7145",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3},
        ("mode", "common_switch_read", "water_level", "power_read"),
        ("dex5 h7145/ble/controller/{H7145Mode,CommonSwitch,WaterVield,ReadSwitch}Controller.java",
         "dex5 h7145/adjust/{Mode,ModeInfo}.java",
         "dex5 h7145/Support.java (H7147/H7148)"),
    ),
    ApplianceFamily(
        "humidifier_h7149", ("H7149",), "com.govee.h7149",
        LocalVerdict.INSUFFICIENT, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3},
        ("mode_rhythm_write_only",),
        ("dex5 h7149/bean/{Mode,ModeInfo}.java",
         "dex5 h7149/ble/controller/RhythmModeController.java"),
        "Only the rhythm [mode, value] write is in dex5; read/auto "
        "serializers live outside the extracted package, so only that "
        "write is offered (build_mode_value_write).",
    ),
    ApplianceFamily(
        "dehumidifier_h7150", ("H7150",), "com.govee.h7150",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE,
        {"gear": 1, "auto": 3, "dry_clothes": 8},
        ("gear", "auto_humidity", "current_mode", "child_lock"),
        ("dex5 h7150/ble/controller/Mode{Gear,Auto,Cur}Controller.java",
         "dex5 h7150/ble/controller/LockControllerV1.java",
         "dex5 h7150/adjust/{Mode,ModeAuto}.java"),
    ),
    ApplianceFamily(
        "dehumidifier_h7151", ("H7151", "H7152", "H7153"), "com.govee.h7151",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"gear": 1, "auto": 3, "dry_clothes": 8},
        ("gear", "current_mode", "child_lock", "device_status",
         "common_switch_read", "timer_group"),
        ("dex5 h7151/ble/controller/Mode{Gear,Cur,Auto,Child}Controller.java",
         "dex5 h7151/ble/controller/{LockControllerV1,DeviceStatus,CommonSwitch}Controller.java",
         "dex5 h7151/Support.java (H7152/H7153)"),
        "Auto payload is goodsType gated (ModeAuto.e.a(goodsType,...)); "
        "gear/current/lock/status frames are shared. LockControllerV1 pro "
        "depends on a constructor flag (0x33 vs sync 0x3A).",
    ),
    ApplianceFamily(
        "diffuser_h7160", ("H7160",), "com.govee.h7160",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE,
        {"gear": 1, "custom": 2, "auto": 3},
        ("gear", "auto_humidity", "custom", "current_mode"),
        ("dex5 h7160/ble/controller/Mode{Gear,Auto,Custom,Cur}Controller.java",
         "dex5 h7160/adjust/{Mode,ModeAuto,ModeCustom}.java"),
    ),
    ApplianceFamily(
        "diffuser_h7161", ("H7161", "H7162"), "com.govee.h7161",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"custom": 1, "atmosphere": 2},
        ("mode_select", "custom_fog_lighting_voice", "atmosphere_list",
         "uncovering_remind"),
        ("dex5 h7161/ble/controller/{Mode,ModeCustom,AtmosphereList,UncoveringRemind}Controller.java",
         "dex5 h7161/adjust/Mode.java", "dex5 h7161/Support.java (H7162)"),
        "Mode values are custom=1/atmosphere=2, unlike every other family. "
        "Custom fog/lighting/voice payloads are bean-specific; only the "
        "mode-select and query frames are offered here.",
    ),
    ApplianceFamily(
        "kettle_h7170", ("H7170", "H7175"), "com.govee.h7170/h7175",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE,
        {"diy": 1, "green_tea": 2, "oolong_tea": 3, "coffee": 4,
         "red_tea": 5, "slider": 6},
        ("mode_temperature", "keep_warm", "delay_start", "beep",
         "equipment_status", "real_time_temperature"),
        ("dex5 h7170/ble/controller/{ModeCur,KeepWarm,ModeStart,BeepSwitch,EquipmentStatus}Controller.java",
         "dex5 h7175/ble/controller/{Mode,ModeCur,KeepWarm,DefiniteTime}Controller.java",
         "dex5 h7170/adjust/{Mode,KeepWarm,DelayStartInfo}.java"),
        "H7175 mode/keep-warm/delay writes use sync pro 0x3A; H7170 uses "
        "0x33. Pass the model so the right pro is chosen.",
    ),
    ApplianceFamily(
        "kettle_h7171", ("H7171", "H717A"), "com.govee.h7171",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"slider": 1, "mode_m1": 2, "mode_m2": 3, "mode_m3": 4, "mode_m4": 5},
        ("mode", "keep_warm", "delay_start", "beep", "sensor_unit",
         "equipment_status", "real_time_temperature"),
        ("dex5 h7171/ble/controller/{ModeCur,KeepWarm,ModeStart,BeepSwitch,SensorUnit}Controller.java",
         "dex5 h7171/adjust/Mode.java", "dex5 h7171/Support.java (H717A)"),
        "Keep-warm/beep/sensor-unit writes are plain 0x33 in this package; "
        "mode and delay-start writes are sync 0x3A.",
    ),
    ApplianceFamily(
        "kettle_h7173", ("H7173",), "com.govee.h7173",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE_SYNC,
        {"diy": 1, "boil": 2, "tea": 3, "coffee": 4, "seek": 5},
        ("mode_temperature", "keep_warm", "delay_start", "setting_switch",
         "equipment_status", "real_time_temperature"),
        ("dex5 h7173/ble/controller/{ModeWriteTemp,ModeCurWrite,KeepWarm,DefiniteTime,SettingSwitch}Controller.java",
         "dex5 h7173/adjust/{Mode,KeepWarm,DelayStartInfo}.java"),
    ),
    ApplianceFamily(
        "ice_maker_h7172", ("H7172", "H7178", "H717D"), "com.govee.h7172",
        LocalVerdict.IMPLEMENTABLE, PRO_WRITE, {},
        ("ice_size", "delay_start", "base_switch", "equipment_status"),
        ("dex5 h7172/ble/controller/{IceSize,DelayStart,BaseSwitch,EquipmentStatus}Controller.java",
         "dex5 h7172/adjust/{Mode,DelayStartInfo}.java",
         "dex5 h7172/Support.java (H7178/H717D)"),
        "Power/work-status already in appliance_protocol.py; this adds "
        "ice size, delay start and the cmd 0x1F base switches.",
    ),
    ApplianceFamily(
        "accessory_h1162", ("H1162", "H1163", "H1167", "H1168"),
        "com.govee.h1162 (generated route)",
        LocalVerdict.INSUFFICIENT, None, {}, (),
        ("govee-ble-local 1.10.0 generated rows via uncle "
         "investigation 2026-12-13: goods 87/137/182/186, pact "
         "1,1, capabilities power only, f_01 light_nonzero "
         "(H1168 heartbeat variant, f_07_07 signed form)",),
        "Power only via the shared 33 01 frame; controller/"
        "group/music functions have no traced serializer and "
        "stay unimplemented.",
    ),
)

_BY_MODEL: dict[str, ApplianceFamily] = {}
for _fam in FAMILIES:
    for _model in _fam.models:
        if _model in _BY_MODEL:
            raise AssertionError(f"duplicate model {_model}")
        _BY_MODEL[_model] = _fam


def family_for_model(model: str) -> ApplianceFamily | None:
    """Exact SKU lookup only; unknown models stay unproven."""
    return _BY_MODEL.get(model.strip().upper())


def require_family(model: str) -> ApplianceFamily:
    fam = family_for_model(model)
    if fam is None:
        raise InsufficientEvidenceError(
            f"no APK appliance package evidence for {model!r}; "
            "refusing to invent a local frame"
        )
    return fam


def _mode_byte(fam: ApplianceFamily, mode: str) -> int:
    try:
        return fam.modes[mode]
    except KeyError:
        raise InsufficientEvidenceError(
            f"{fam.family} has no evidenced mode {mode!r} "
            f"(known: {sorted(fam.modes)})"
        ) from None


# --------------------------------------------------------------------------
# Mode / gear (cmd 0x05)
# --------------------------------------------------------------------------


# Families whose auto payload is gated/unwrapped: never [auto, 0].
_AUTO_MODE_VALUE_REFUSED_FAMILIES = frozenset({
    "heater_h7132", "heater_h7133", "heater_h7135",
    "humidifier_h7140", "humidifier_h7143", "humidifier_h7145",
    "humidifier_h7149", "dehumidifier_h7151", "purifier_h7126",
})


def build_mode_query(model: str, selector: int = 0) -> bytes:
    """Read current mode: ``AA 05 <selector>``.

    Selector 0 is ModeCurController's current-mode query in the fan,
    purifier, humidifier, dehumidifier and diffuser packages; gear/auto/
    custom selectors are the mode byte itself (ModeGear/Auto/Custom
    controllers' ``p()``).  Families whose read takes no selector
    (heater/purifier ModeController ``p()`` = [mode] or [0]) also accept 0.
    """
    fam = require_family(model)
    if fam.verdict is LocalVerdict.INSUFFICIENT:
        # Includes H7149: only its rhythm write is evidenced, a
        # mode read is not.
        raise InsufficientEvidenceError(f"{fam.family}: mode read unproven")
    selector = _byte(selector, "selector")
    if (fam.family.startswith("kettle_")
            or fam.family == "ice_maker_h7172") and selector != 0:
        # Selector 0 is the evidenced kettle mode-temp readback;
        # a mode-byte selector on cmd 0x05 is not.
        raise InsufficientEvidenceError(
            f"{fam.family}: cmd 0x05 selector {selector} is not "
            "evidenced (only the selector-0 readback is)")
    if selector != 0 and selector not in fam.modes.values():
        raise InsufficientEvidenceError(
            f"{fam.family}: mode query selector {selector} is not "
            "0 or an evidenced mode byte "
            f"{sorted(fam.modes.values())}")
    return build_frame(PRO_READ, CMD_MODE, bytes((selector,)))


def build_mode_value_write(model: str, mode: str, value: int = 0) -> bytes:
    """Write ``<pro> 05 <mode> <value>`` (ModeInfo/RhythmMode serializer).

    This is the exact payload of the RhythmModeControllers and of
    ModeInfo.c/d for gear-like modes (value = gear level, 0 for
    sleep/natural/fan-style modes).  Unevidenced combinations are
    refused rather than sent as a two-byte approximation:
    ``custom`` (schedule/bean payload, dedicated builder), gated
    heater/humidifier/dehumidifier ``auto`` (richer/gated payload),
    auto-humidity ``auto`` (dedicated builder), kettle modes
    (mode-temperature serializer), and any non-gear mode with a
    non-zero value.  H7149/H7126 accept gear only.
    """
    fam = require_family(model)
    model = model.strip().upper()
    if fam.mode_write_pro is None:
        raise InsufficientEvidenceError(f"{fam.family}: mode write unproven")
    mode_byte = _mode_byte(fam, mode)
    value = _byte(value, "value")
    if fam.family in ("humidifier_h7149", "purifier_h7126") and mode != "gear":
        raise InsufficientEvidenceError(
            f"{fam.family}: only the gear/rhythm two-byte write is "
            f"evidenced; {mode!r} payload is unproven")
    if mode == "custom":
        raise InsufficientEvidenceError(
            f"{fam.family}: custom mode needs its schedule/bean "
            "payload (build_custom_mode_write), not [mode, value]")
    if fam.family.startswith("kettle_"):
        raise InsufficientEvidenceError(
            f"{fam.family}: kettle modes need the mode-temperature "
            "serializer (build_kettle_mode_temp_write), not "
            "[mode, value]")
    if mode == "auto" and (
        fam.family in _AUTO_MODE_VALUE_REFUSED_FAMILIES
        or model in _AUTO_HUMIDITY_SIMPLE
        or model in _AUTO_HUMIDITY_H7150
    ):
        raise InsufficientEvidenceError(
            f"{fam.family}: auto payload is gated/richer than "
            "[mode, value]; refusing to guess")
    if mode != "gear" and value != 0:
        raise InsufficientEvidenceError(
            f"{fam.family}: mode {mode!r} carries value 0 in "
            f"evidence, got {value}")
    return build_frame(
        fam.mode_write_pro, CMD_MODE, bytes((mode_byte, value)))


def build_gear_write(model: str, gear: int) -> bytes:
    """Set gear/speed level.

    Most families: ``<pro> 05 01 <gear>``.  H7121 and H7130 gear controllers
    send ``33 05 <gear>`` with no mode byte; that difference is preserved.
    """
    fam = require_family(model)
    gear = _byte(gear, "gear")
    if fam.family in ("purifier_h7121", "heater_h7130"):
        return build_frame(PRO_WRITE, CMD_MODE, bytes((gear,)))
    return build_mode_value_write(model, "gear", gear)


@dataclass(frozen=True)
class ModeState:
    mode: str | None  # None when the byte is not in the family's table
    mode_byte: int
    value: int  # byte after the mode byte (gear level / auto value / 0)
    raw_body: bytes


def parse_mode_reply(frame: bytes, model: str) -> ModeState | None:
    """Parse an ``AA 05`` reply (or sync-pro write echo) for ``model``.

    Handles both body shapes the APK parses: ``[0, mode, value]`` for the
    selector-0 current-mode query and ``[mode, value, ...]`` for a direct
    mode read.  Unknown mode bytes are reported, not coerced to gear the
    way some APK ``Mode.Companion.a`` fallbacks do.
    """
    fam = require_family(model)
    parsed = parse_frame(frame)
    if parsed is None or parsed[1] != CMD_MODE:
        return None
    if parsed[0] not in (PRO_READ, PRO_WRITE_SYNC):
        return None
    body = parsed[2]
    if body[0] == 0 and len(body) >= 3:
        mode_byte, value = body[1], body[2]
    else:
        mode_byte, value = body[0], body[1]
    name = next((k for k, v in fam.modes.items() if v == mode_byte), None)
    return ModeState(name, mode_byte, value, body)


# --------------------------------------------------------------------------
# Auto humidity (humidifiers / diffuser / dehumidifier)
# --------------------------------------------------------------------------

# h7141/h7142/h7160 ModeAuto: [3, target | (auto_close ? 0x80 : 0)]
_AUTO_HUMIDITY_SIMPLE = {"H7141", "H7142", "H7160"}
# h7150 ModeAuto: [3, auto_close, comfortable, BE16(target*100)]
_AUTO_HUMIDITY_H7150 = {"H7150"}


def build_auto_humidity_write(
    model: str, target_pct: int, *, auto_close: bool = False,
    comfortable: bool = False,
) -> bytes:
    """Write auto mode with a target humidity (percent)."""
    fam = require_family(model)
    model = model.strip().upper()
    if type(target_pct) is not int or not 0 <= target_pct <= 100:
        raise ValueError("target_pct must be an int in 0..100")
    if model in _AUTO_HUMIDITY_SIMPLE:
        if comfortable:
            raise InsufficientEvidenceError(
                f"{fam.family}: comfortable flag has no byte in "
                "the simple auto-humidity serializer; refusing to "
                "silently drop it")
        payload = bytes((3, target_pct | (0x80 if auto_close else 0)))
    elif model in _AUTO_HUMIDITY_H7150:
        payload = bytes((3, int(auto_close), int(comfortable))) + _be16(target_pct * 100)
    else:
        raise InsufficientEvidenceError(
            f"{fam.family}: auto-humidity serializer not evidenced "
            "(goodsType-gated or absent); refusing to guess"
        )
    return build_frame(fam.mode_write_pro or PRO_WRITE, CMD_MODE, payload)


@dataclass(frozen=True)
class AutoHumidityState:
    target_pct: int
    auto_close: bool
    comfortable: bool = False


def parse_auto_humidity_reply(frame: bytes, model: str) -> AutoHumidityState | None:
    """Parse the auto-mode body of an ``AA 05`` reply for ``model``."""
    require_family(model)
    model = model.strip().upper()
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_MODE:
        return None
    body = parsed[2]
    if body[0] != 3:
        return None
    if model in _AUTO_HUMIDITY_SIMPLE:
        return AutoHumidityState(body[1] & 0x7F, bool(body[1] & 0x80))
    if model in _AUTO_HUMIDITY_H7150:
        # ModeAutoController passes body[1:] to ModeAuto.d.b: [close, comfort, BE16]
        return AutoHumidityState(
            _be16_signed(body[3:5]) // 100, body[1] == 1, body[2] == 1
        )
    return None


# --------------------------------------------------------------------------
# Custom schedule (ModeCustom: fan/humidifier/diffuser/purifier packages)
# --------------------------------------------------------------------------

_CUSTOM_MODELS = {"H7111", "H7141", "H7142", "H7160", "H7126", "H7140", "H7105"}


@dataclass(frozen=True)
class CustomSegment:
    gear: int
    start: int  # ModeCustomInfo.g, BE16 on the wire
    end: int  # ModeCustomInfo.f, BE16 on the wire (255 = open-ended in defaults)


def build_custom_mode_write(
    model: str, segments: tuple[CustomSegment, ...],
    *, header_high: int = 0, header_low: int = 0,
) -> bytes:
    """Write ``<pro> 05 02 <(high<<4)|low> 3x[gear, BE16 start, BE16 end]``.

    ``ModeCustom.Companion.b`` in the h7111/h7141/h7142/h7160 packages
    (h7126/h7140/h7105 share the bean; h7105's custom mode byte is 5, taken
    from the family table).  The APK always sends three segments.
    """
    fam = require_family(model)
    if model.strip().upper() not in _CUSTOM_MODELS:
        raise InsufficientEvidenceError(f"{fam.family}: custom mode unproven")
    if len(segments) != 3:
        raise ValueError("APK ModeCustom always carries exactly 3 segments")
    if not 0 <= header_high <= 15 or not 0 <= header_low <= 15:
        raise ValueError("custom header nibbles must be 0..15")
    payload = bytearray((_mode_byte(fam, "custom"),
                         (header_high << 4) | header_low))
    for seg in segments:
        payload.append(_byte(seg.gear, "segment gear"))
        payload.extend(_be16(seg.start))
        payload.extend(_be16(seg.end))
    return build_frame(fam.mode_write_pro or PRO_WRITE, CMD_MODE, bytes(payload))


def parse_custom_mode_reply(
    frame: bytes, model: str
) -> tuple[int, int, tuple[CustomSegment, ...]] | None:
    """Parse a custom-mode ``AA 05`` body; returns (high, low, segments)."""
    fam = require_family(model)
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_MODE:
        return None
    body = parsed[2]
    if body[0] != fam.modes.get("custom"):
        return None
    segments = tuple(
        CustomSegment(body[2 + 5 * i],
                      _be16_signed(body[3 + 5 * i:5 + 5 * i]),
                      _be16_signed(body[5 + 5 * i:7 + 5 * i]))
        for i in range(3)
    )
    return body[1] >> 4, body[1] & 15, segments


# --------------------------------------------------------------------------
# Heater constant temperature (cmd 0x1A) and auto mode
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class ConstantTempState:
    is_open: bool
    auto_off_switch: int
    target_temp_raw: int  # hundredths as stored (7900 = 79.00 in APK defaults)
    target_is_fahrenheit: bool
    raw_body: bytes


def build_constant_temp_write(
    model: str, *, is_open: bool, auto_off_switch: int,
    target_temp_raw: int, target_is_fahrenheit: bool = False,
) -> bytes:
    """Write ``33 1A <open> <auto_off> <BE16 target, bit7=F>``.

    ConstantTemperatureController.q in h7132/h7135 (and h7130 V3): the
    Fahrenheit flag is bit 7 of the temperature high byte, masked back out
    on parse.  H7133's controller is read-only in the APK, so it is refused.
    """
    fam = require_family(model)
    if fam.family not in ("heater_h7130", "heater_h7132", "heater_h7135"):
        raise InsufficientEvidenceError(
            f"{fam.family}: constant-temperature write unproven/read-only"
        )
    if auto_off_switch not in (0, 1) or type(auto_off_switch) is not int:
        raise InsufficientEvidenceError(
            "auto_off_switch is a switch byte in evidence (0 or 1), "
            f"got {auto_off_switch!r}")
    if type(target_temp_raw) is not int or not 0 <= target_temp_raw <= 0x7FFF:
        raise ValueError(
            "target_temp_raw must fit 15 bits so the Fahrenheit "
            "flag bit (bit7 of the high byte) cannot corrupt it")
    temp = bytearray(_be16(target_temp_raw))
    if target_is_fahrenheit:
        temp[0] |= 0x80
    payload = bytes((int(is_open), _byte(auto_off_switch, "auto_off_switch"))) + bytes(temp)
    return build_frame(PRO_WRITE, CMD_CONSTANT_TEMP, payload)


def build_constant_temp_query(model: str) -> bytes:
    fam = require_family(model)
    if not fam.family.startswith("heater_"):
        raise InsufficientEvidenceError(f"{fam.family}: no constant-temp read")
    return build_frame(PRO_READ, CMD_CONSTANT_TEMP)


def parse_constant_temp_reply(frame: bytes) -> ConstantTempState | None:
    """Parse ``AA 1A`` body (ConstantTempInfo.Companion.a, h7132)."""
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_CONSTANT_TEMP:
        return None
    body = parsed[2]
    return ConstantTempState(
        is_open=body[0] == 1,
        auto_off_switch=body[1],
        target_temp_raw=_be16_signed(bytes((body[2] & 0x7F, body[3]))),
        target_is_fahrenheit=bool(body[2] & 0x80),
        raw_body=body,
    )


def build_heater_auto_write(
    model: str, *, variant: str, is_auto_off: bool, target_temp_raw: int,
    target_is_fahrenheit: bool = False, range_target: bool = False,
    target_min_raw: int = 0, target_max_raw: int = 0, auto_off_run_mode: int = 3,
) -> bytes:
    """Heater auto mode; ``variant`` selects the APK-gated payload layout.

    The APK chooses by SKU/firmware/goodsType, which this pure module cannot
    know, so the caller must pass the variant it has evidence for:

    * ``"legacy"`` (h7132/h7135 pre-gate): ``[3, auto_off, BE16 target|F-bit]``
    * ``"h7135_new"``: ``[3, auto_off, flags, BE16 target]`` or, when
      ``range_target``, ``[3, auto_off, flags, BE16 min, BE16 max]`` where
      flags = F<<7 | run_mode_bits<<1 | range.
    * ``"h7132_new"``: like h7135_new with two zero bytes after auto_off.
    * ``"h7133_legacy"``: ``[3, flags2, BE16 target|F-bit, BE16 min, BE16 max]``
      flags2 = range<<1 | auto_off.
    * ``"h7133_new"``: same shape as h7135_new.
    """
    fam = require_family(model)
    if fam.family not in ("heater_h7132", "heater_h7133", "heater_h7135"):
        raise InsufficientEvidenceError(f"{fam.family}: heater auto unproven")
    # Variant must belong to the family: a layout name from
    # another heater package is an unevidenced combination, even
    # if the byte shape exists somewhere in the APK.
    _variants_for_family = {
        "heater_h7132": {"legacy", "h7132_new"},
        "heater_h7133": {"h7133_legacy", "h7133_new"},
        "heater_h7135": {"legacy", "h7135_new"},
    }
    if variant not in _variants_for_family[fam.family]:
        raise InsufficientEvidenceError(
            f"{fam.family}: heater auto variant {variant!r} is not "
            f"evidenced for this family "
            f"(known: {sorted(_variants_for_family[fam.family])})")
    if variant == "legacy" and model.strip().upper() in (
            "H7136", "H7137", "H7138", "H713D", "H713E"):
        raise InsufficientEvidenceError(
            f"{model.strip().upper()}: SKU takes the new auto "
            "layout in evidence (h7135 Support list); legacy "
            "refused")
    if range_target and variant == "legacy":
        raise InsufficientEvidenceError(
            "legacy heater auto has no range-target form in evidence")
    if range_target and not is_auto_off and variant != "h7133_legacy":
        raise InsufficientEvidenceError(
            "range target without auto-off has no evidenced form "
            "for this variant; refusing to drop the range")
    if not range_target and variant != "h7133_legacy" and (
            target_min_raw or target_max_raw):
        raise InsufficientEvidenceError(
            "target_min/max supplied without range_target would "
            "be silently dropped; refusing")
    for _raw in (target_temp_raw, target_min_raw, target_max_raw):
        if type(_raw) is not int or not 0 <= _raw <= 0x7FFF:
            raise ValueError(
                "heater auto temperatures must fit 15 bits so "
                "the Fahrenheit flag bit cannot corrupt them")
    mode = _mode_byte(fam, "auto")
    run_bits = {1: 0b01, 2: 0b10, 3: 0b11}.get(auto_off_run_mode)
    if run_bits is None:
        raise ValueError("auto_off_run_mode must be 1, 2 or 3")
    flags = (int(target_is_fahrenheit) << 7) | (run_bits << 1) | int(range_target)
    if variant == "legacy":
        temp = bytearray(_be16(target_temp_raw))
        if target_is_fahrenheit:
            temp[0] |= 0x80
        payload = bytes((mode, int(is_auto_off))) + bytes(temp)
    elif variant in ("h7135_new", "h7133_new"):
        if not is_auto_off:
            payload = bytes((mode, 0, int(target_is_fahrenheit) << 7)) + _be16(target_temp_raw)
        elif range_target:
            payload = (bytes((mode, 1, flags)) + _be16(target_min_raw)
                       + _be16(target_max_raw))
        else:
            payload = bytes((mode, 1, flags)) + _be16(target_temp_raw)
    elif variant == "h7132_new":
        if not is_auto_off:
            payload = (bytes((mode, 0, 0, 0, flags)) + _be16(target_temp_raw))
        elif range_target:
            payload = (bytes((mode, 1, 0, 0, flags)) + _be16(target_min_raw)
                       + _be16(target_max_raw))
        else:
            payload = bytes((mode, 1, 0, 0, flags)) + _be16(target_temp_raw)
    elif variant == "h7133_legacy":
        temp = bytearray(_be16(target_temp_raw))
        if target_is_fahrenheit:
            temp[0] |= 0x80
        payload = (bytes((mode, (int(range_target) << 1) | int(is_auto_off)))
                   + bytes(temp) + _be16(target_min_raw) + _be16(target_max_raw))
    else:
        raise ValueError(f"unknown heater auto variant {variant!r}")
    return build_frame(PRO_WRITE_SYNC, CMD_MODE, payload)


# --------------------------------------------------------------------------
# Settings (cmd 0x1F sub-switches), child lock, oscillation, misc switches
# --------------------------------------------------------------------------


# (family, sub) -> sync pro?  True=0x3A, False=0x33,
# "flag_dependent"=constructor flag (caller must evidence it).
_EVIDENCED_SETTING_SUBS: dict[tuple[str, int], bool | str] = {
    ("fan_h7111", 1): False,          # ModeShakeController
    ("dehumidifier_h7150", 2): False,  # LockControllerV1
    ("dehumidifier_h7151", 2): "flag_dependent",  # LockControllerV1
}


def build_setting_switch_write(
    model: str, sub: int, enabled: bool, *, sync: bool | None = None
) -> bytes:
    """Write ``<pro> 1F <sub> <0|1>``; read with :func:`build_setting_query`.

    Sub-switch controllers: h7173 SettingSwitch, h7170/h7171/h7175
    BeepSwitch, h7175 TempUnitSwitch, h7172 BaseSwitch, h7150/h7151
    LockControllerV1 (sub=2), h7111 ModeShake (sub=1).  The pro byte is
    package-specific: sync (0x3A) for h7173/h7175, plain 0x33 for
    h7170/h7171/h7172/h7111; h7151's lock takes a constructor flag, so pass
    ``sync=`` explicitly there.
    """
    fam = require_family(model)
    model = model.strip().upper()
    sub = _byte(sub, "sub")
    # Only exact (family, sub) pairs with an evidenced sub byte
    # are offered.  Other setting controllers exist in the APK
    # packages (beep/temp-unit/base/setting-switch) but their sub
    # values are not in the recorded evidence, so any other sub
    # -- and a sync= override trying to create a new combination
    # -- is refused instead of guessed.
    if (fam.family, sub) not in _EVIDENCED_SETTING_SUBS:
        raise InsufficientEvidenceError(
            f"{fam.family}: setting sub {sub} is not evidenced "
            f"(known: {sorted(k for k in _EVIDENCED_SETTING_SUBS if k[0] == fam.family)})")
    evidenced = _EVIDENCED_SETTING_SUBS[(fam.family, sub)]
    if sync is not None and evidenced != "flag_dependent" and sync is not evidenced:
        raise InsufficientEvidenceError(
            f"{fam.family} sub {sub}: pro byte is evidenced as "
            f"{'sync 0x3A' if evidenced else 'plain 0x33'}; "
            "sync override refused")
    if sync is None:
        if evidenced == "flag_dependent":
            raise InsufficientEvidenceError(
                f"{fam.family} sub {sub}: pro depends on a "
                "constructor flag; pass sync= only with device "
                "evidence")
        sync = evidenced
    return build_frame(PRO_WRITE_SYNC if sync else PRO_WRITE, CMD_SETTING,
                       bytes((sub, int(enabled))))


def build_setting_query(model: str, sub: int) -> bytes:
    fam = require_family(model)
    sub = _byte(sub, "sub")
    if (fam.family, sub) not in _EVIDENCED_SETTING_SUBS:
        raise InsufficientEvidenceError(
            f"{fam.family}: setting sub {sub} read is not "
            "evidenced; refusing to guess a sub byte")
    return build_frame(PRO_READ, CMD_SETTING, bytes((sub,)))


def parse_setting_reply(frame: bytes, sub: int) -> bool | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_SETTING:
        return None
    if parsed[2][0] != sub:
        return None
    return parsed[2][1] != 0


def build_child_lock_write(model: str, enabled: bool) -> bytes:
    """Child lock: H7121/H7122/H7130 use cmd 0x10 ``[0|1]``;
    H7150/H7151 use the cmd 0x1F sub=2 setting switch."""
    fam = require_family(model)
    if fam.family in ("purifier_h7121", "purifier_h7122", "heater_h7130"):
        return build_frame(PRO_WRITE, 0x10, bytes((int(enabled),)))
    if fam.family in ("dehumidifier_h7150", "dehumidifier_h7151"):
        # LockControllerV1.q = [2, on]; h7151 pro is flag-dependent, and
        # its default constructor path is the plain pro.
        return build_frame(PRO_WRITE, CMD_SETTING, bytes((2, int(enabled))))
    raise InsufficientEvidenceError(f"{fam.family}: child lock unproven")


def parse_child_lock_reply(frame: bytes, model: str) -> bool | None:
    fam = require_family(model)
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ:
        return None
    if fam.family in ("purifier_h7121", "purifier_h7122", "heater_h7130"):
        if parsed[1] != 0x10:
            return None
        return parsed[2][0] != 0
    if fam.family in ("dehumidifier_h7150", "dehumidifier_h7151"):
        return parse_setting_reply(frame, 2)
    return None


def build_child_lock_query(model: str) -> bytes:
    """Read child lock on the same command the write/parse pair uses.

    ``AA 10`` for the cmd-0x10 families, ``AA 1F 02`` for the setting-switch
    families; replies parse with :func:`parse_child_lock_reply`.
    """
    fam = require_family(model)
    if fam.family in ("purifier_h7121", "purifier_h7122", "heater_h7130"):
        return build_frame(PRO_READ, 0x10)
    if fam.family in ("dehumidifier_h7150", "dehumidifier_h7151"):
        return build_frame(PRO_READ, CMD_SETTING, bytes((2,)))
    raise InsufficientEvidenceError(f"{fam.family}: child lock unproven")


def build_shake_write(model: str, enabled: bool) -> bytes:
    """Fan oscillation on/off.

    H7111 ModeShakeController: ``33 1F 01 <0|1>``.  H7105 uses the richer
    cmd 0x1D ShakeBean frame; see :func:`build_h7105_shake_write`.
    """
    fam = require_family(model)
    if fam.family != "fan_h7111":
        raise InsufficientEvidenceError(
            f"{fam.family}: simple shake switch unproven (H7105 has its own frame)"
        )
    return build_frame(PRO_WRITE, CMD_SETTING, bytes((1, int(enabled))))


@dataclass(frozen=True)
class H7105Shake:
    is_switch: bool
    speed: int
    angle: int
    center_axle_angle: float
    symmetry: int
    direction: int = 0


def build_h7105_shake_write(shake: H7105Shake) -> bytes:
    """H7105ShakeController.q, cmd 0x1D.

    On: ``33 1D 01 <speed> <angle> <BE16 centre*10> <symmetry>`` with the
    centre clamped to 90.0 outside (0, 180) exactly as the APK does.
    Off: ``33 1D 00 <direction>``.
    """
    if not shake.is_switch:
        return build_frame(PRO_WRITE, 0x1D,
                           bytes((0, _byte(shake.direction, "direction"))))
    centre = shake.center_axle_angle
    if not 0.0 < centre < 180.0:
        centre = 90.0
    payload = (bytes((1, _byte(shake.speed, "speed"), _byte(shake.angle, "angle")))
               + _be16(int(centre * 10))
               + bytes((_byte(shake.symmetry, "symmetry"),)))
    return build_frame(PRO_WRITE, 0x1D, payload)


def parse_h7105_shake_reply(frame: bytes) -> H7105Shake | None:
    """ShakeBean.Companion.a on an ``AA 1D`` body."""
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != 0x1D:
        return None
    body = parsed[2]
    centre = _be16_signed(body[3:5]) / 10
    symmetry = body[5]
    if centre == 0.0:
        centre, symmetry = 90.0, 0
    elif not 0.0 < centre < 180.0 or (symmetry == 0 and centre != 90.0):
        centre = 90.0
    speed = body[1] if 1 <= body[1] <= 3 else 1
    return H7105Shake(body[0] == 1, speed, max(body[2], 30), centre, symmetry)


def build_shake_query(model: str) -> bytes:
    """Read fan oscillation: H7111 ``AA 1F 01``, H7105 ``AA 1D``."""
    fam = require_family(model)
    if fam.family == "fan_h7111":
        return build_frame(PRO_READ, CMD_SETTING, bytes((1,)))
    if fam.family == "fan_h7105":
        return build_frame(PRO_READ, 0x1D)
    raise InsufficientEvidenceError(f"{fam.family}: shake read unproven")


def parse_shake_reply(frame: bytes, model: str) -> bool | None:
    """Oscillation on/off from an ``AA 1F 01`` (H7111) reply."""
    fam = require_family(model)
    if fam.family != "fan_h7111":
        return None
    return parse_setting_reply(frame, 1)


def build_common_switch_query(model: str) -> bytes:
    """Read cmd 0x1F with no sub byte (CommonSwitchController, read-only).

    Body layout is package-specific; parse with
    :func:`parse_common_switch_reply`.
    """
    fam = require_family(model)
    if "common_switch_read" not in fam.capabilities:
        raise InsufficientEvidenceError(f"{fam.family}: no common-switch read")
    return build_frame(PRO_READ, CMD_SETTING)


def parse_common_switch_reply(frame: bytes, model: str) -> tuple[bool, ...] | None:
    """Boolean fields of the cmd 0x1F common-switch body, per package.

    h7105: (body[1]==1, body[7]==0); h7132/h7135: (body[0]==1, body[1]==1);
    h7133: three bytes body[0..2]==1.  Other packages' field meanings were
    not extracted, so they return ``None`` rather than guessed labels.
    """
    fam = require_family(model)
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_SETTING:
        return None
    body = parsed[2]
    if fam.family == "fan_h7105":
        return body[1] == 1, body[7] == 0
    if fam.family in ("heater_h7132", "heater_h7135"):
        return body[0] == 1, body[1] == 1
    if fam.family == "heater_h7133":
        return body[0] == 1, body[1] == 1, body[2] == 1
    return None


# --------------------------------------------------------------------------
# Purifier state / filter / air quality
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class AirQualityState:
    air_value: int  # BE16 signed, AirQualityInfo.airValue
    air_status: int
    percent_value: int


def build_state_query(model: str) -> bytes:
    """Read cmd 0x19 state (StateInfo/DeviceStatus/EquipmentStatus)."""
    fam = require_family(model)
    if not any(c.startswith(("state", "device_status", "equipment_status"))
               for c in fam.capabilities):
        raise InsufficientEvidenceError(f"{fam.family}: no cmd 0x19 state read")
    return build_frame(PRO_READ, CMD_STATE)


def parse_air_quality_reply(frame: bytes) -> AirQualityState | None:
    """AirQualityInfo.Companion.a: ``[BE16 value, status, percent]``."""
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_STATE:
        return None
    body = parsed[2]
    return AirQualityState(_be16_signed(body[0:2]), body[2], body[3])


def build_filter_query(model: str) -> bytes:
    """Filter state read: H7121 cmd 0x19, H7122 cmd 0x19 (U0=25)."""
    fam = require_family(model)
    if "filter_state" not in fam.capabilities:
        raise InsufficientEvidenceError(f"{fam.family}: filter read unproven")
    return build_frame(PRO_READ, CMD_STATE)


@dataclass(frozen=True)
class FilterState:
    needs_replacement: bool
    values: tuple[int, ...]  # remaining body bytes, package-specific


def parse_filter_reply(frame: bytes, model: str) -> FilterState | None:
    """H7121: body[0]!=0, body[1]; H7122: body[0]!=0, body[1..3]."""
    fam = require_family(model)
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_STATE:
        return None
    body = parsed[2]
    if fam.family == "purifier_h7121":
        return FilterState(body[0] != 0, (body[1],))
    if fam.family == "purifier_h7122":
        return FilterState(body[0] != 0, tuple(body[1:4]))
    return None


def build_air_quality_query(model: str, value: int = 0) -> bytes:
    """H7122 AirQualityController read: ``AA 1C <value>``, reply body[0]."""
    fam = require_family(model)
    if fam.family != "purifier_h7122":
        raise InsufficientEvidenceError(f"{fam.family}: air-quality cmd unproven")
    return build_frame(PRO_READ, 0x1C, bytes((_byte(value, "value"),)))


def parse_air_quality_value_reply(frame: bytes) -> int | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != 0x1C:
        return None
    return parsed[2][0]


def build_indicator_light_write(model: str, enabled: bool) -> bytes:
    """H7121 IndicatorLightController: ``33 16 <1|0>`` (E=22, G=1, F=0)."""
    fam = require_family(model)
    if fam.family != "purifier_h7121":
        raise InsufficientEvidenceError(f"{fam.family}: indicator light unproven")
    return build_frame(PRO_WRITE, 0x16, bytes((int(enabled),)))


def build_night_light_write(model: str, enabled: bool, value: int = 0) -> bytes:
    """H7121 NightLightController: ``33 18 <1|0> <value>`` (w=24)."""
    fam = require_family(model)
    if fam.family != "purifier_h7121":
        raise InsufficientEvidenceError(f"{fam.family}: night light unproven")
    return build_frame(PRO_WRITE, 0x18,
                       bytes((int(enabled), _byte(value, "value"))))


# --------------------------------------------------------------------------
# Timer groups (cmd 0x13), delay off / delay start, keep warm
# --------------------------------------------------------------------------


def enable_and_switch_byte(
    *, enable: bool, open_: bool, night_light: bool = False,
    rewu: bool = False, shake: bool = False,
) -> int:
    """TimerInfoV2.Companion.j: enable<<7 | shake<<3 | rewu<<2 | night<<1 | open."""
    return (int(enable) << 7) | (int(shake) << 3) | (int(rewu) << 2) \
        | (int(night_light) << 1) | int(open_)


@dataclass(frozen=True)
class TimerGroup:
    group: int
    enable: bool
    open_: bool
    hour: int
    minute: int
    repeat: int  # raw weekday bitmask byte, as the APK stores it
    mode: int
    mode_value: int
    night_light: bool = False
    rewu: bool = False
    shake: bool = False


_TIMER_MODELS = {
    "H7122", "H7130", "H713A", "H7133", "H7135", "H7134", "H7136", "H7137",
    "H7138", "H713C", "H713D", "H713E", "H7151", "H7152", "H7153",
}


def build_timer_group_write(model: str, timer: TimerGroup,
                            *, area: int | None = None) -> bytes:
    """Write ``33 13 <group> <enableAndSwitch> <hour> <min> <repeat>
    <mode> <modeValue>`` (TimerGroupController q in h7122/h7130/h7133/
    h7135/h7151).  H7122 appends ``BE16 area``; pass ``area=`` only there.
    """
    fam = require_family(model)
    if model.strip().upper() not in _TIMER_MODELS:
        raise InsufficientEvidenceError(f"{fam.family}: timer group unproven")
    if not 0 <= timer.hour <= 23 or not 0 <= timer.minute <= 59:
        raise ValueError("timer hour/minute out of range")
    # Mode byte must be one the family actually has (gear-only
    # H7130 timer mode is the gear byte 1 in evidence); an
    # arbitrary mode/mode_value pair is an unevidenced combo.
    _timer_modes = set(fam.modes.values()) or {1}
    if timer.mode not in _timer_modes:
        raise InsufficientEvidenceError(
            f"{fam.family}: timer mode {timer.mode} is not an "
            f"evidenced mode byte {sorted(_timer_modes)}")
    if timer.mode != fam.modes.get("gear", 1) and timer.mode_value != 0:
        # Non-gear timer modes carry no evidenced value byte;
        # refuse rather than drop/invent one.
        raise InsufficientEvidenceError(
            f"{fam.family}: timer mode {timer.mode} with "
            f"mode_value {timer.mode_value} is unevidenced")
    payload = bytes((
        _byte(timer.group, "group"),
        enable_and_switch_byte(enable=timer.enable, open_=timer.open_,
                               night_light=timer.night_light,
                               rewu=timer.rewu, shake=timer.shake),
        timer.hour, timer.minute, _byte(timer.repeat, "repeat"),
        _byte(timer.mode, "mode"), _byte(timer.mode_value, "mode_value"),
    ))
    if area is not None:
        if fam.family != "purifier_h7122":
            raise InsufficientEvidenceError("area suffix is H7122-only in evidence")
        payload += _be16(area)
    return build_frame(PRO_WRITE, CMD_TIMER_GROUP, payload)


def build_timer_group_query(model: str, group: int) -> bytes:
    """Read one timer group: ``AA 13 <group>`` (controller ``p()``)."""
    require_family(model)
    if model.strip().upper() not in _TIMER_MODELS:
        raise InsufficientEvidenceError("timer group read unproven for model")
    return build_frame(PRO_READ, CMD_TIMER_GROUP, bytes((_byte(group, "group"),)))


def parse_timer_group_reply(
    frame: bytes, model: str | None = None
) -> TimerGroup | None:
    """TimerInfoV2.Companion.c/d body parse.

    Enable is bit7 and open is bit0 of the enableAndSwitch byte
    (shake/rewu/night bits may accompany open, so open is NOT
    "low nibble == 1" -- that misread enable+shake+open 0x89 as
    closed).  Frames with unused bits 4-6 set, or an out-of-range
    hour/minute, are rejected rather than coerced.  When
    ``model`` is given the timer family and mode byte are also
    validated; without it only the byte shape is checked.
    """
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_TIMER_GROUP:
        return None
    body = parsed[2]
    if body[1] & 0x70 or body[2] > 23 or body[3] > 59:
        return None
    if model is not None:
        fam = family_for_model(model)
        if fam is None or model.strip().upper() not in _TIMER_MODELS:
            return None
        if body[5] not in (set(fam.modes.values()) or {1}):
            return None
    return TimerGroup(
        group=body[0], enable=bool(body[1] & 0x80),
        open_=bool(body[1] & 0x01), hour=body[2], minute=body[3],
        repeat=body[4], mode=body[5], mode_value=body[6],
        night_light=bool(body[1] & 0x02), rewu=bool(body[1] & 0x04),
        shake=bool(body[1] & 0x08),
    )


def build_delay_off_write(model: str, *, enabled: int, minutes: int) -> bytes:
    """H7130 DelayOffController: ``33 11 <flag> <BE16 minutes>``.

    The V1 controller uses cmd 0x26 instead; pass model ``H7130`` only and
    use :func:`build_delay_off_v1_write` for that variant.
    """
    fam = require_family(model)
    if fam.family != "heater_h7130":
        raise InsufficientEvidenceError(f"{fam.family}: delay-off unproven")
    return build_frame(PRO_WRITE, 0x11,
                       bytes((_byte(enabled, "enabled"),)) + _be16(minutes))


def build_delay_off_v1_write(model: str, *, enabled: int, minutes: int) -> bytes:
    fam = require_family(model)
    if fam.family != "heater_h7130":
        raise InsufficientEvidenceError(f"{fam.family}: delay-off V1 unproven")
    return build_frame(PRO_WRITE, 0x26,
                       bytes((_byte(enabled, "enabled"),)) + _be16(minutes))


@dataclass(frozen=True)
class DelayOffState:
    flag: int
    minutes: int
    remaining_seconds: int  # BE24 signed, DelayOffController parse


def parse_delay_off_reply(frame: bytes, *, v1: bool = False) -> DelayOffState | None:
    parsed = parse_frame(frame)
    cmd = 0x26 if v1 else 0x11
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != cmd:
        return None
    body = parsed[2]
    return DelayOffState(body[0], _be16_signed(body[1:3]),
                         int.from_bytes(body[3:6], "big", signed=True))


def build_delay_start_write(
    model: str, *, is_on: bool, set_minutes: int, timestamp: int,
) -> bytes:
    """Delay/definite start: ``<pro> 23 <on> <BE16 setMin> <BE32 timestamp>``.

    DefiniteTime/ModeStart/DelayStart controllers (h7170/h7171/h7173/
    h7175/h7172).  Pro is sync 0x3A except H7170/H7172 (plain 0x33).
    ``timestamp`` is epoch seconds as the APK computes it; the caller owns
    the clock, this module stays pure.
    """
    fam = require_family(model)
    model = model.strip().upper()
    if fam.family not in ("kettle_h7170", "kettle_h7171", "kettle_h7173",
                          "ice_maker_h7172"):
        raise InsufficientEvidenceError(f"{fam.family}: delay start unproven")
    pro = PRO_WRITE if model in ("H7170", "H7172", "H7178", "H717D") else PRO_WRITE_SYNC
    if not 0 <= timestamp <= 0xFFFFFFFF:
        raise ValueError("timestamp must fit 32 bits")
    payload = (bytes((int(is_on),)) + _be16(set_minutes)
               + timestamp.to_bytes(4, "big"))
    return build_frame(pro, CMD_DELAY_START, payload)


@dataclass(frozen=True)
class DelayStartState:
    is_on: bool
    set_minutes: int
    timestamp: int


def parse_delay_start_reply(frame: bytes) -> DelayStartState | None:
    """DelayStartInfo.Companion.a body parse."""
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_DELAY_START:
        return None
    body = parsed[2]
    return DelayStartState(body[0] == 1, _be16_signed(body[1:3]),
                           int.from_bytes(body[3:7], "big", signed=True))


def build_delay_start_query(model: str) -> bytes:
    """Read delay/definite start: ``AA 23`` (reply: DelayStartInfo body)."""
    fam = require_family(model)
    if fam.family not in ("kettle_h7170", "kettle_h7171", "kettle_h7173",
                          "ice_maker_h7172"):
        raise InsufficientEvidenceError(f"{fam.family}: delay start unproven")
    return build_frame(PRO_READ, CMD_DELAY_START)


@dataclass(frozen=True)
class KeepWarmState:
    is_keep_warm: bool
    set_minutes: int
    leave_minutes: int


def build_keep_warm_write(model: str, *, is_keep_warm: bool, set_minutes: int) -> bytes:
    """KeepWarm.Companion.b, cmd 0x22.

    The APK serializer has a quirk: it appends the BE16 set-minutes twice
    and copies all but the last byte, yielding
    ``[on, hi, lo, hi]``.  That exact byte sequence is reproduced here;
    ``leave_minutes`` on parse therefore reads back as ``hi``.
    Pro: sync 0x3A for H7173/H7175, plain 0x33 for H7170/H7171.
    """
    fam = require_family(model)
    model = model.strip().upper()
    if fam.family not in ("kettle_h7170", "kettle_h7171", "kettle_h7173"):
        raise InsufficientEvidenceError(f"{fam.family}: keep warm unproven")
    pro = PRO_WRITE_SYNC if model in ("H7173", "H7175") else PRO_WRITE
    minutes = _be16(set_minutes)
    payload = bytes((int(is_keep_warm), minutes[0], minutes[1], minutes[0]))
    return build_frame(pro, CMD_KEEP_WARM, payload)


def parse_keep_warm_reply(frame: bytes) -> KeepWarmState | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_KEEP_WARM:
        return None
    body = parsed[2]
    return KeepWarmState(body[0] != 0, _be16_signed(body[1:3]), body[3])


def build_keep_warm_query(model: str) -> bytes:
    """Read keep warm: ``AA 22`` (reply parses with parse_keep_warm_reply)."""
    fam = require_family(model)
    if fam.family not in ("kettle_h7170", "kettle_h7171", "kettle_h7173"):
        raise InsufficientEvidenceError(f"{fam.family}: keep warm unproven")
    return build_frame(PRO_READ, CMD_KEEP_WARM)


def build_kettle_mode_temp_write(model: str, mode: str, temp_c: int) -> bytes:
    """Kettle mode + target: ``<pro> 05 <mode> <BE16 temp_c*100>``.

    h7175 ModeController.q / h7173 ModeWriteTempController.q.  H7170/H7171
    mode writes go through ModeInfo beans with different payloads, so they
    are refused here rather than approximated.
    """
    fam = require_family(model)
    model = model.strip().upper()
    if model not in ("H7173", "H7175"):
        raise InsufficientEvidenceError(
            f"{fam.family}: mode-temperature serializer unproven for {model}"
        )
    return build_frame(PRO_WRITE_SYNC, CMD_MODE,
                       bytes((_mode_byte(fam, mode),)) + _be16(temp_c * 100))


def build_ice_size_write(model: str, size_value: int) -> bytes:
    """H7172 IceSizeController: ``33 05 <size>``; reply body[0] is the size."""
    fam = require_family(model)
    if fam.family != "ice_maker_h7172":
        raise InsufficientEvidenceError(f"{fam.family}: ice size unproven")
    return build_frame(PRO_WRITE, CMD_MODE, bytes((_byte(size_value, "size"),)))


def build_ice_size_query(model: str) -> bytes:
    """Read ice size: ``AA 05 00``; reply body[0] is the size value."""
    fam = require_family(model)
    if fam.family != "ice_maker_h7172":
        raise InsufficientEvidenceError(f"{fam.family}: ice size unproven")
    return build_frame(PRO_READ, CMD_MODE, bytes((0,)))


def parse_ice_size_reply(frame: bytes) -> int | None:
    """Ice-size reply body[0] (IceSizeController parse)."""
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_MODE:
        return None
    return parsed[2][0]


def parse_gear_reply(frame: bytes, model: str) -> int | None:
    """Gear level for the gear-only families (H7121/H7130, ``AA 05`` body[0]).

    Their gear frame carries no mode byte, so :func:`parse_mode_reply`
    would misread the level as a mode byte; this is the correct parse.
    """
    fam = require_family(model)
    if fam.family not in ("purifier_h7121", "heater_h7130"):
        return None
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_MODE:
        return None
    return parsed[2][0]


def build_equipment_status_query(model: str) -> bytes:
    """Read cmd 0x19 equipment status (kettle/ice-maker packages)."""
    fam = require_family(model)
    if "equipment_status" not in fam.capabilities:
        raise InsufficientEvidenceError(f"{fam.family}: equipment status unproven")
    return build_frame(PRO_READ, CMD_STATE)


def parse_equipment_status_reply(frame: bytes) -> int | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_STATE:
        return None
    return parsed[2][0]


def build_abnormal_query(model: str) -> bytes:
    """AbnormalInfoController read in most packages: ``AA 17`` body starts
    ``[present, code...]``; field meanings are package-specific, so only
    the raw body is returned by :func:`parse_abnormal_reply`."""
    require_family(model)
    return build_frame(PRO_READ, CMD_ABNORMAL)


def parse_abnormal_reply(frame: bytes) -> bytes | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_ABNORMAL:
        return None
    return parsed[2]


# --------------------------------------------------------------------------
# Stateful session helper: tracks last known mode/gear per model so callers
# (and tests) can verify write-then-read sequences without hardware.
# --------------------------------------------------------------------------


class ApplianceFamilySession:
    """Stateful tracker over the pure builders/parsers for one model."""

    def __init__(self, model: str) -> None:
        self.family = require_family(model)
        self.model = model.strip().upper()
        self.mode_state: ModeState | None = None
        self.pending_write: bytes | None = None
        self.writes_sent = 0
        self.replies_seen = 0

    def gear_write(self, gear: int) -> bytes:
        frame = build_gear_write(self.model, gear)
        self.pending_write = frame
        self.writes_sent += 1
        return frame

    def mode_write(self, mode: str, value: int = 0) -> bytes:
        frame = build_mode_value_write(self.model, mode, value)
        self.pending_write = frame
        self.writes_sent += 1
        return frame

    def mode_query(self, selector: int = 0) -> bytes:
        return build_mode_query(self.model, selector)

    def feed_reply(self, frame: bytes) -> ModeState | None:
        """Feed a notification frame; updates state on a mode reply."""
        state = parse_mode_reply(frame, self.model)
        if state is not None:
            self.mode_state = state
            self.replies_seen += 1
            self.pending_write = None
        return state

    @property
    def current_mode(self) -> str | None:
        return self.mode_state.mode if self.mode_state else None

    @property
    def current_value(self) -> int | None:
        return self.mode_state.value if self.mode_state else None


# --------------------------------------------------------------------------
# Bean/compound payloads traced 2026-12-13 from dex5 controllers.
# Pure builders/parsers only where entity semantics are not yet
# clear; coordinator wiring is a separate, named step.
# --------------------------------------------------------------------------

def _require_family_in(model: str, families: tuple[str, ...], what: str):
    fam = require_family(model)
    if fam.family not in families:
        raise InsufficientEvidenceError(f"{fam.family}: {what} unproven")
    return fam


@dataclass(frozen=True)
class CustomScheduleState:
    """H7161/H7162 custom fog/lighting/voice bean state.

    APK trace (dex5 h7161/ble/controller/model/{BaseCustomModel,
    CustomFog,CustomLighting,CustomVoice}.java): fog ``onOff`` is a
    gear 0..2 (CONS_MAX_FOG=2, CustomFogUI setOnOff(0/1/2)), not a
    boolean; lighting/voice onOff is 0/1.  ``min`` is signed BE16
    minutes, -1 = unset sentinel (BaseCustomModel.Companion.a()
    = getSignedInt(FFFF), CustomFogUI treats <=1440 as a timer);
    leaveSecond is signed BE24.  ``level`` carries the raw onOff
    byte so fog gear 2 is never collapsed to a boolean.
    """

    on: bool
    minutes: int
    leave_seconds: int | None = None
    voice_code: int | None = None
    voice_volume: int | None = None
    level: int = 0


_H7161_SUB = {"fog": 1, "lighting": 2, "voice": 3}


def build_h7161_custom_write(model: str, kind: str, *, on: bool = True,
                             minutes: int, voice_code: int = 1,
                             voice_volume: int = 80,
                             level: int | None = None) -> bytes:
    """ModeCustomController (cmd 0x05, sync pro 0x3A):
    fog ``[01 01 gear minBE16]`` (gear 0..2), lighting
    ``[01 02 on minBE16]``, voice ``[01 03 on code volume minBE16]``.
    ``level`` is the raw onOff byte; ``on`` is the boolean shorthand
    (fog level 1).  Minutes -1 is the APK unset sentinel."""
    _require_family_in(model, ("diffuser_h7161",), "custom bean")
    if kind not in _H7161_SUB:
        raise ValueError(f"kind must be one of {sorted(_H7161_SUB)}")
    if level is None:
        level = 1 if on else 0
    if kind == "fog":
        if type(level) is not int or not 0 <= level <= 2:
            raise ValueError("fog level must be an int in 0..2")
    elif type(level) is not int or level not in (0, 1):
        raise ValueError(f"{kind} onOff must be 0 or 1")
    if type(minutes) is not int or not -1 <= minutes <= 1440:
        raise ValueError("minutes must be -1 (unset) or an int in 0..1440")
    payload = bytes((1, _H7161_SUB[kind], level))
    if kind == "voice":
        payload += bytes((_byte(voice_code, "voice_code"),
                          _byte(voice_volume, "voice_volume")))
    payload += _be16(minutes)
    return build_frame(PRO_WRITE_SYNC, CMD_MODE, payload)


def build_h7161_custom_query(model: str, kind: str) -> bytes:
    """``AA 05 01 <sub>``."""
    _require_family_in(model, ("diffuser_h7161",), "custom bean")
    if kind not in _H7161_SUB:
        raise ValueError(f"kind must be one of {sorted(_H7161_SUB)}")
    return build_frame(PRO_READ, CMD_MODE, bytes((1, _H7161_SUB[kind])))


def parse_h7161_custom_reply(frame: bytes, kind: str) -> CustomScheduleState | None:
    """Reply body ``[01 sub onOff minBE16 leaveBE24]``; voice inserts
    ``[code volume]`` after ``onOff``.  Minutes/leave are signed
    (APK getSignedInt), so the -1 unset sentinel round-trips.

    Sync write echo (ModeCustomController.s/writeResultWithExtInfo
    parses the bean at offset 1): body ``[sub onOff minBE16
    leaveBE24]``.  That form is ambiguous with a mode echo, so
    callers must only accept it for a custom write they just sent
    of exactly this kind -- see the coordinator pending-kind guard.
    """
    if kind not in _H7161_SUB:
        return None
    parsed = parse_frame(frame)
    if parsed is None or parsed[1] != CMD_MODE:
        return None
    body = parsed[2]
    if parsed[0] == PRO_READ:
        if body[0] != 1 or body[1] != _H7161_SUB[kind]:
            return None
        body = body[1:]
    elif parsed[0] == PRO_WRITE_SYNC:
        if body[0] != _H7161_SUB[kind]:
            return None
    else:
        return None
    # body is now [sub, onOff, ...]
    if kind == "voice":
        return CustomScheduleState(
            on=body[1] != 0, level=body[1],
            voice_code=body[2], voice_volume=body[3],
            minutes=int.from_bytes(body[4:6], "big", signed=True),
            leave_seconds=int.from_bytes(body[6:9], "big", signed=True))
    return CustomScheduleState(
        on=body[1] != 0, level=body[1],
        minutes=int.from_bytes(body[2:4], "big", signed=True),
        leave_seconds=int.from_bytes(body[4:7], "big", signed=True))


@dataclass(frozen=True)
class SwingLeafState:
    enable: bool
    speed: int
    wind_area: int


def build_swing_leaf_write(model: str, *, enable: bool, speed: int,
                           wind_area: int) -> bytes:
    """H7133 SwingLeafController cmd 0x2A (DiyConstant.D=42):
    ``[enable, (speed<<4)|wind_area]``, ordinary pro.

    APK trace (dex5 h7133/adjust/component/LayoutSwingLeaf.java +
    dex18 BleProtocolConstants): speed low/mid/high = 1/2/3
    (D1/E1/C1 = T0/U0/V0), wind area all/top/bottom = 1/2/3
    (ivAreaAll==F1=W0=1, ivAreaTop==G1=X0=2, ivAreaBottom==H1=Y0=3).
    Values outside 1..3 have no UI meaning and are refused by the
    coordinator; the builder keeps the raw nibble range."""
    _require_family_in(model, ("heater_h7133",), "swing leaf")
    if not 0 <= speed <= 15 or not 0 <= wind_area <= 15:
        raise ValueError("speed/wind_area are nibbles (0..15)")
    return build_frame(PRO_WRITE, 0x2A,
                       bytes((1 if enable else 0, (speed << 4) | wind_area)))


def build_swing_leaf_query(model: str) -> bytes:
    _require_family_in(model, ("heater_h7133",), "swing leaf")
    return build_frame(PRO_READ, 0x2A)


def parse_swing_leaf_reply(frame: bytes) -> SwingLeafState | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != 0x2A:
        return None
    body = parsed[2]
    return SwingLeafState(body[0] == 1, body[1] >> 4, body[1] & 0x0F)


def build_work_status_query(model: str) -> bytes:
    """H7133 WorkStatusController cmd 0x22; reply body[0]=status.
    Status value meanings are not labelled in the extract, so
    only the raw byte is surfaced."""
    _require_family_in(model, ("heater_h7133",), "work status")
    return build_frame(PRO_READ, 0x22)


def parse_work_status_reply(frame: bytes) -> int | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != 0x22:
        return None
    return parsed[2][0]


def build_rotate_write(model: str, on: bool) -> bytes:
    """H7130/H713A RotateController cmd 0x18: ``[1]``/``[0]``."""
    _require_family_in(model, ("heater_h7130",), "rotate")
    return build_frame(PRO_WRITE, 0x18, bytes((1 if on else 0,)))


def build_rotate_query(model: str) -> bytes:
    _require_family_in(model, ("heater_h7130",), "rotate")
    return build_frame(PRO_READ, 0x18)


def parse_rotate_reply(frame: bytes) -> bool | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != 0x18:
        return None
    return parsed[2][0] != 0


@dataclass(frozen=True)
class NotDisturbState:
    enable: bool
    forever: bool
    start_hour: int
    start_min: int
    end_hour: int
    end_min: int


def build_not_disturb_write(model: str, state: NotDisturbState) -> bytes:
    """H7130 NotDisturbController cmd 0x16:
    ``[enable startH startM endH endM]``; forever form fills
    the four time bytes with 0xFF."""
    _require_family_in(model, ("heater_h7130",), "not-disturb")
    if state.forever:
        payload = bytes((1 if state.enable else 0, 0xFF, 0xFF, 0xFF, 0xFF))
    else:
        for name, value, hi in (
                ("start_hour", state.start_hour, 23),
                ("end_hour", state.end_hour, 23),
                ("start_min", state.start_min, 59),
                ("end_min", state.end_min, 59)):
            if type(value) is not int or not 0 <= value <= hi:
                raise ValueError(f"{name} must be an int in 0..{hi}")
        payload = bytes((1 if state.enable else 0, state.start_hour,
                         state.start_min, state.end_hour, state.end_min))
    return build_frame(PRO_WRITE, 0x16, payload)


def build_not_disturb_query(model: str) -> bytes:
    _require_family_in(model, ("heater_h7130",), "not-disturb")
    return build_frame(PRO_READ, 0x16)


def parse_not_disturb_reply(frame: bytes) -> NotDisturbState | None:
    """Enable iff body[0]==1; forever iff body[1]==0xFF (UI then
    shows 00:00-23:59)."""
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != 0x16:
        return None
    body = parsed[2]
    if body[1] == 0xFF:
        return NotDisturbState(body[0] == 1, True, 0, 0, 23, 59)
    return NotDisturbState(body[0] == 1, False,
                           body[1], body[2], body[3], body[4])


@dataclass(frozen=True)
class WaterLevelState:
    """H7145-family WaterVieldController (cmd 0x22, read-only).

    APK trace (dex5 h7145): WaterBean(waterVield, enduranceMinute);
    CurHeaderUI drives a CapacityView progress bar directly with
    waterVield, defaults it to 100 when absent, and treats
    <=10 (WaterBean.LITTER_WATER) as low water on old H7145
    firmware (Support.m).  No unit string is attached in the
    extract, so the value stays raw with no unit claimed;
    endurance is minutes (formatTimeToHrsMins(enduranceMinute)).
    """

    water_vield_raw: int
    endurance_minutes: int


def build_water_level_query(model: str) -> bytes:
    _require_family_in(model, ("humidifier_h7145",), "water level")
    return build_frame(PRO_READ, 0x22)


def parse_water_level_reply(frame: bytes) -> WaterLevelState | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != 0x22:
        return None
    body = parsed[2]
    return WaterLevelState(body[0], int.from_bytes(body[1:3], "big"))


@dataclass(frozen=True)
class DehumidifierDeviceState:
    auto_stop_seconds: int
    dry: bool
    dry_seconds: int
    compressor_working: bool
    fan_working: bool
    water_pipe_connected: bool
    drainage: bool


def build_dehumidifier_state_query(model: str) -> bytes:
    """H7151-family DeviceStatusController cmd 0x19, read-only."""
    _require_family_in(model, ("dehumidifier_h7151",), "device status")
    return build_frame(PRO_READ, CMD_STATE)


def parse_dehumidifier_state_reply(frame: bytes) -> DehumidifierDeviceState | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_STATE:
        return None
    b = parsed[2]
    return DehumidifierDeviceState(
        auto_stop_seconds=int.from_bytes(b[0:2], "big"),
        dry=b[2] == 1,
        dry_seconds=int.from_bytes(b[3:5], "big"),
        compressor_working=b[5] == 1,
        fan_working=b[6] == 1,
        water_pipe_connected=b[7] == 1,
        drainage=b[8] == 1,
    )


@dataclass(frozen=True)
class DehumidifierRunState:
    clean: bool
    defrost: bool
    auto_mode_off: bool
    water_full: bool
    high_temp_protect: bool
    long_time_protect: bool
    low_temp_protect: bool
    coil_error: bool
    temp_sensor_error: bool
    pipe_error: bool
    water_pump_error: bool


def build_dehumidifier_run_query(model: str) -> bytes:
    """H7151-family AbnormalInfoController read ``AA 17``; the reply
    body is the RunState bean (dex5 h7151/RunState.java Companion.a
    parses 11 boolean bytes in field order)."""
    _require_family_in(model, ("dehumidifier_h7151",), "run state")
    return build_frame(PRO_READ, CMD_ABNORMAL)


def parse_dehumidifier_run_reply(frame: bytes) -> DehumidifierRunState | None:
    """Eleven boolean bytes (RunState bean order) on cmd 0x17."""
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_ABNORMAL:
        return None
    b = parsed[2]
    flags = [b[i] == 1 for i in range(11)]
    return DehumidifierRunState(*flags)


@dataclass(frozen=True)
class GearPositionState:
    """H7140-family gear-position bounds (cmd 0x1C).

    APK trace (dex5 h7140): GearPositionController.parseValidBytes
    posts (flag, body[0], body[1]); BleOpV1.onGearPositionEvent
    logs/stores them as lowGearIndex=body[0], highGearIndex=body[1],
    isHighGear=flag (SkuSp.saveLowGear/saveHighGear);
    MaualGearSettingAc UI bounds: low >= 1, high <= 8, low < high
    (add/minus enable rules), defaults low=1 high=8
    (GearPositionEvent field defaults).  Write is [2,value] for
    the high bound, [1,value] for the low bound
    (CommandOpV1: GearPositionController(isHighGear, gearValue)).
    """

    low: int
    high: int

    @property
    def first(self) -> int:  # pre-trace field name, kept as alias
        return self.low

    @property
    def second(self) -> int:
        return self.high


def build_gear_position_query(model: str) -> bytes:
    _require_family_in(model, ("humidifier_h7140",), "gear position")
    return build_frame(PRO_READ, 0x1C)


def build_gear_position_write(model: str, *, flag: bool, value: int) -> bytes:
    """Write one bound: ``flag`` is isHighGear (True=[2,value] high,
    False=[1,value] low); value is the gear index (UI range 1..8)."""
    _require_family_in(model, ("humidifier_h7140",), "gear position")
    if type(value) is not int or not 1 <= value <= 8:
        raise ValueError("gear position value must be an int in 1..8")
    return build_frame(PRO_WRITE, 0x1C,
                       bytes((2 if flag else 1, value)))


def parse_gear_position_reply(frame: bytes) -> GearPositionState | None:
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != 0x1C:
        return None
    return GearPositionState(parsed[2][0], parsed[2][1])


@dataclass(frozen=True)
class KettleDiyChild:
    """One 4-byte kettle DIY slot child.  Temperature x100 in the
    low 15 bits BE; bit15 = not-memory; then DIY id, brew-open.
    All-0xFF is unset; parser rejects 0xFF in bytes 1..3."""

    temp_c: float
    memory: bool
    diy_id: int
    brew_open: bool

    def to_bytes(self) -> bytes:
        raw = int(round(self.temp_c * 100)) & 0x7FFF
        if not self.memory:
            raw |= 0x8000
        return raw.to_bytes(2, "big") + bytes(
            (_byte(self.diy_id, "diy_id"), 1 if self.brew_open else 0))

    @staticmethod
    def from_bytes(data: bytes) -> "KettleDiyChild | None":
        if len(data) < 4 or data[1] == 0xFF or data[2] == 0xFF or data[3] == 0xFF:
            return None
        raw = int.from_bytes(data[0:2], "big")
        return KettleDiyChild(
            temp_c=(raw & 0x7FFF) / 100, memory=not (raw & 0x8000),
            diy_id=data[2], brew_open=data[3] != 0)


def _kettle_diy_group(model: str, index: int) -> int:
    _require_family_in(model, ("kettle_h7170",), "kettle DIY")
    if model.strip().upper() != "H7170":
        raise InsufficientEvidenceError(
            "kettle DIY serializer traced for H7170 only")
    # BleOpV1 queries exactly DiyModeReadController(0) and (1);
    # ModeDiy stores group1/group2.  No other group is evidenced.
    if type(index) is not int or index not in (0, 1):
        raise ValueError("kettle DIY group index must be 0 or 1")
    return index


def build_kettle_diy_write(model: str, index: int,
                           first: KettleDiyChild | None,
                           second: KettleDiyChild | None) -> bytes:
    """H7170 DIY write cmd 0x05: ``[2 group child1 child2]``
    (10-byte payload).  DIY names are phone-local, never wire.
    A None child is the unset slot: ModeDiyChild.getBytes fills
    0xFF when diyId == -1 (dex5 h7170/adjust/ModeDiyChild.java)."""
    index = _kettle_diy_group(model, index)
    payload = bytes((2, index))
    for child in (first, second):
        payload += b"\xff\xff\xff\xff" if child is None else child.to_bytes()
    return build_frame(PRO_WRITE, CMD_MODE, payload)


def build_kettle_diy_query(model: str, index: int) -> bytes:
    index = _kettle_diy_group(model, index)
    return build_frame(PRO_READ, CMD_MODE, bytes((2, index)))


@dataclass(frozen=True)
class KettleDiyGroup:
    """One DIY group reply: two slots, None = unset (all-0xFF)."""

    group: int
    first: KettleDiyChild | None
    second: KettleDiyChild | None


def parse_kettle_diy_reply(frame: bytes) -> KettleDiyGroup | None:
    """``AA 05 [2 group child1 child2]`` (ModeDiy.Companion.a:
    group = body[1], children from body[2:10]; DiyModeReadController
    passes the whole body).  Selector 2 / group 0..1 only, so a
    current-mode reply ([0, mode, ...]) is never claimed."""
    parsed = parse_frame(frame)
    if parsed is None or parsed[0] != PRO_READ or parsed[1] != CMD_MODE:
        return None
    body = parsed[2]
    if body[0] != 2 or body[1] not in (0, 1):
        return None
    return KettleDiyGroup(
        group=body[1],
        first=KettleDiyChild.from_bytes(body[2:6]),
        second=KettleDiyChild.from_bytes(body[6:10]),
    )


# --------------------------------------------------------------------------
# Revision gates: pure resolvers from explicit identity inputs.
# Unresolved identity always refuses (None) -- never guess a
# variant.  Identity *reads* (goodsType/protocol/firmware frames)
# are not traced, so callers must supply identity from a proven
# source; these functions only encode the evidenced tables.
# --------------------------------------------------------------------------

def resolve_heater_auto_variant(model: str, *, goods_type: int | None = None,
                                protocol: float | None = None) -> str | None:
    """h7135 Support.F: goods 153 needs protocol>=1.2 for the new
    layout; 214/215/222/237/252 always new; H7136/37/38/3D/3E
    take new layout by SKU list.  Anything else: None (refuse)."""
    model = model.strip().upper()
    if model in ("H7136", "H7137", "H7138", "H713D", "H713E"):
        return "new"
    if goods_type in (214, 215, 222, 237, 252):
        return "new"
    if goods_type == 153 and protocol is not None:
        return "new" if protocol >= 1.2 else "old"
    return None


# The resolver above speaks the APK gate language ("new"/"old");
# build_heater_auto_write speaks per-family layout names.  The
# translation is evidenced only for heater_h7135 (Support.F is an
# h7135 table); h7132/h7133 gates are SKU+firmware (Support.t) and
# have no resolver, so they stay None rather than borrowing this map.
_HEATER_AUTO_BUILDER_VARIANTS: dict[str, dict[str, str]] = {
    "heater_h7135": {"new": "h7135_new", "old": "legacy"},
}


def heater_auto_builder_variant(
    model: str, *, goods_type: int | None = None,
    protocol: float | None = None,
) -> str | None:
    """Builder variant for :func:`build_heater_auto_write`, or None.

    Resolves without identity inputs only for the five SKU-list
    models (H7136/H7137/H7138/H713D/H713E -> "h7135_new"); every
    other model needs a goodsType/protocol/firmware identity read
    that is not traced, so it stays unresolved (refuse).
    """
    resolved = resolve_heater_auto_variant(
        model, goods_type=goods_type, protocol=protocol)
    if resolved is None:
        return None
    fam = family_for_model(model)
    if fam is None:
        return None
    table = _HEATER_AUTO_BUILDER_VARIANTS.get(fam.family)
    if table is None:
        return None
    return table.get(resolved)


def resolve_h7151_lock_pro(*, constructor_flag: bool | None = None) -> int | None:
    """LockControllerV1 pro depends on an unobserved constructor
    flag (0x33 vs sync 0x3A); unresolved flag refuses."""
    if constructor_flag is None:
        return None
    return PRO_WRITE_SYNC if constructor_flag else PRO_WRITE


def resolve_h5083_feature_gate(*, hard: int | None = None,
                               soft: int | None = None) -> bool | None:
    """H5083 child-lock/indicator UI gate hard>=10003, soft>=40100.
    Unknown versions refuse (None), they do not pass."""
    if hard is None or soft is None:
        return None
    return hard >= 10003 and soft >= 40100
