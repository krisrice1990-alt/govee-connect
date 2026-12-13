"""H5151 legacy gateway GATT/constants (pure; no HA imports).

Provenance: uncle investigation packet 2026-12-13 (hashes verified
against SHA256SUMS.json), recovered 7.5.30 ``h5151-transport`` plus
7.6.21 ``h5151/ble/controller``.  Original code implementing the
protocol facts; no proprietary source copied.

Route selection is by actual app caller, not module name:

* The H5151's own session is ``h5151.ble.Ble``/``BleComm`` on the
  legacy service ``494e5445-...-4857``, write ``...-2011``, notify
  ``...-2012``.  ``Vm4Detail`` connects through ``Ble.s`` and then
  runs ``Compose4ReadGatewayInfo``.
* ``h5151.ble.other.GwBleComm`` (service ``...-1910``, write
  ``...-2b11``) is the *other*-gateway route in the same package.
  It is recorded below only so the two sessions are never
  interchanged; this integration does not use it for an H5151.

``Compose4ReadGatewayInfo`` is misleadingly named: it starts with
``Controller4SyncTime`` (a WRITE, command 16) and only then reads
indicator (33), software (12), hardware (11), Wi-Fi software (14),
Wi-Fi hardware (13) and Wi-Fi MAC (15).  The sync-time write -- and
every other write/configure controller (reset, delay-push,
sub-device UUID list, threshold lists, bind) -- is classified here
and is NEVER part of the acquisition poll.  In particular
``Controller4SubDeviceUuids`` writes a caller-supplied list
(count + addresses, multi-write command 4); it does not enumerate
bound children, so no sub-device list is claimed for H5151.

Version/MAC reply formatting (``BleProtocolUtils.parseVersion`` /
``parseWifiMac``) is not in the evidence packet, so those replies
are published as raw valid-byte hex diagnostics, never as an
invented dotted version or MAC string.  The indicator reply is
traced: ``valid[0] == 1`` means on.  The Wi-Fi notify parser is
traced: EE 17 with ``valid[0] == 0`` means Wi-Fi connected.

Hardware-unproven: frames are APK-traced, no real H5151 has
verified the session, polling safety or any reading.
"""

from __future__ import annotations

from dataclasses import dataclass

from .apk_trace_protocol import PRO_READ, PRO_WRITE, build_frame

__all__ = [
    "H5151_SERVICE_UUID",
    "H5151_WRITE_UUID",
    "H5151_NOTIFY_UUID",
    "H5151_OTHER_GATEWAY_SERVICE_UUID",
    "H5151_OTHER_GATEWAY_WRITE_UUID",
    "H5151_GOODS_TYPE",
    "H5151_PACT",
    "H5151_CONSTANTS",
    "H5151_READ_SPECS",
    "H5151_WRITE_COMMANDS_NEVER_POLLED",
    "H5151GatewayInfo",
    "H5151Descriptor",
    "build_h5151_read_frame",
    "build_h5151_heartbeat_frame",
    "parse_h5151_read_reply",
    "parse_h5151_wifi_notify",
    "h5151_descriptors",
    "h5151_value",
]

# Legacy GATT (Ble / BleComm / ThBleComm.g).
H5151_SERVICE_UUID = "494e5445-4c4c-495f-524f-434b535f4857"
H5151_WRITE_UUID = "494e5445-4c4c-495f-524f-434b535f2011"
H5151_NOTIFY_UUID = "494e5445-4c4c-495f-524f-434b535f2012"

# other.GwBleComm: a different gateway's session, NOT the H5151's.
H5151_OTHER_GATEWAY_SERVICE_UUID = "00010203-0405-0607-0809-0a0b0c0d1910"
H5151_OTHER_GATEWAY_WRITE_UUID = "00010203-0405-0607-0809-0a0b0c0d2b11"

# pact/Support (7.6.21): goods type 65, pact (1, 1) only.
H5151_GOODS_TYPE = 65
H5151_PACT = (1, 1)

# BleConstants, exact unsigned values (Java signed bytes converted:
# SINGLE_READ -86 = 0xAA, SINGLE_WRITE 51 = 0x33, MULTIPLE_READ
# -94 = 0xA2, MULTIPLE_WRITE -93 = 0xA3, NOTIFY -18 = 0xEE,
# SINGLE_DEVICE -1 = 0xFF, SINGLE_CHECK_SECRET_KEY -78 = 0xB2,
# SINGLE_READ_SECRET_KEY -79 = 0xB1, SINGLE_SPEC -77 = 0xB3,
# SINGLE_NEW_DELAY -80 = 0xB0, SINGLE_NEW_TIMER -76 = 0xB4).
# These differ from H5199's numbers; there is no universal
# sensor-register table.
H5151_CONSTANTS: dict[str, int] = {
    "DELAY_PUSH_TIME": 21,
    "MULTIPLE_READ": 0xA2,
    "MULTIPLE_SUC": 0,
    "MULTIPLE_WIFI_SETTING": 1,
    "MULTIPLE_WRITE": 0xA3,
    "MULTI_SUB_DEVICE_TH": 5,
    "MULTI_SUB_DEVICE_UUID": 4,
    "NOTIFY": 0xEE,
    "SINGLE_BATTERY": 8,
    "SINGLE_CHECK_SECRET_KEY": 0xB2,
    "SINGLE_DATE_RESET": 17,
    "SINGLE_DEVICE": 0xFF,
    "SINGLE_DEVICE_HARD_VERSION": 11,
    "SINGLE_DEVICE_ID": 1,
    "SINGLE_DEVICE_SOFT_VERSION": 12,
    "SINGLE_HUM_CALI": 6,
    "SINGLE_HUM_RANGE": 3,
    "SINGLE_INDICATOR": 33,
    "SINGLE_LISTENER_PAIR": 15,
    "SINGLE_NEW_DELAY": 0xB0,
    "SINGLE_NEW_TIMER": 0xB4,
    "SINGLE_READ": 0xAA,
    "SINGLE_READ_SECRET_KEY": 0xB1,
    "SINGLE_SPEC": 0xB3,
    "SINGLE_SYNC_TIME": 16,
    "SINGLE_TEM_CALI": 7,
    "SINGLE_TEM_HUM": 10,
    "SINGLE_TEM_RANGE": 4,
    "SINGLE_UPLOAD_RATE": 5,
    "SINGLE_WIFI_HARD": 13,
    "SINGLE_WIFI_MAC": 15,
    "SINGLE_WIFI_SOFT": 14,
    "SINGLE_WIFI_STATUS": 9,
    "SINGLE_WRITE": 0x33,
}

# Read-only acquisition, in Compose4ReadGatewayInfo order with the
# leading sync-time WRITE removed.  name -> command.
H5151_READ_SPECS: tuple[tuple[str, int], ...] = (
    ("indicator", 33),        # Controller4LightSwitch read form
    ("software_version", 12),  # Controller4SoftVersion
    ("hardware_version", 11),  # Controller4HardVersion
    ("wifi_software_version", 14),  # Controller4WifiSoftVersion
    ("wifi_hardware_version", 13),  # Controller4WifiHardVersion
    ("wifi_mac", 15),         # Controller4WifiMac (read, super(false))
)

_READ_COMMANDS = dict(H5151_READ_SPECS)

# Write/configure controllers that must never enter a poll.
# name -> (pro, command, why).  Pure classification; the gateway
# coordinator refuses every non-read pro as defence in depth.
H5151_WRITE_COMMANDS_NEVER_POLLED: dict[str, tuple[int, int, str]] = {
    "sync_time": (PRO_WRITE, 16, "Controller4SyncTime writes the clock; "
                  "Compose4ReadGatewayInfo sends it first despite its name"),
    "indicator_write": (PRO_WRITE, 33, "Controller4LightSwitch write form "
                        "payload [1]/[0]"),
    "data_reset": (PRO_WRITE, 17, "Controller4DataReset payload [0xFF]"),
    "delay_push_time": (PRO_WRITE, 21, "Controller4SbDelayPushTime "
                        "configures sub-device delay"),
    "bind_h5112": (PRO_WRITE, 7, "Controller4H5044BindH5112 binding write"),
    "subdevice_uuid_list": (0xA3, 4, "Controller4SubDeviceUuids multi-write "
                            "of a caller-supplied count+address list; "
                            "does not enumerate children"),
    "threshold_list": (0xA3, 5, "Controller4SubDeviceTemHumRange "
                       "multi-write threshold configuration"),
    "threshold_list_common": (0xFE, 5, "Controller4SubDeviceThRange4Common "
                              "multi-write V2 threshold configuration"),
}

# HeartControllerV2(true): BleComm's heartbeat, read command 1.
# parseValidBytes copies the first 10 valid bytes and, with the
# true flag, publishes no event -- contact evidence only, no field
# is interpreted here.
_HEARTBEAT_COMMAND = 1

# WifiNotifyParse: notify command 17, valid[0] == 0 -> connected.
_WIFI_NOTIFY_COMMAND = 17


@dataclass(frozen=True, slots=True)
class H5151GatewayInfo:
    """One H5151 acquisition result; None = unknown/not received."""

    indicator_on: bool | None = None
    indicator_raw: int | None = None
    software_version_raw_hex: str | None = None
    hardware_version_raw_hex: str | None = None
    wifi_software_version_raw_hex: str | None = None
    wifi_hardware_version_raw_hex: str | None = None
    wifi_mac_raw_hex: str | None = None
    wifi_connected: bool | None = None
    experimental: bool = True

    @property
    def any_reading(self) -> bool:
        return any(
            value is not None
            for value in (
                self.indicator_on,
                self.software_version_raw_hex,
                self.hardware_version_raw_hex,
                self.wifi_software_version_raw_hex,
                self.wifi_hardware_version_raw_hex,
                self.wifi_mac_raw_hex,
                self.wifi_connected,
            )
        )


def build_h5151_read_frame(name: str) -> bytes:
    """Exact AA read frame for one evidenced H5151 read."""
    try:
        command = _READ_COMMANDS[name]
    except KeyError:
        raise ValueError(
            f"{name!r} is not an evidenced H5151 read "
            f"(reads: {sorted(_READ_COMMANDS)}); write/configure "
            "controllers are never polled"
        ) from None
    return build_frame(PRO_READ, command)


def build_h5151_heartbeat_frame() -> bytes:
    """HeartControllerV2 heartbeat read: AA 01."""
    return build_frame(PRO_READ, _HEARTBEAT_COMMAND)


def _valid_bytes(frame: bytes, *, pro: int, command: int) -> bytes:
    if len(frame) != 20 or frame[0] != pro or frame[1] != command:
        raise ValueError(
            f"H5151 reply must be a 20-byte {pro:02x} {command:02x} frame"
        )
    checksum = 0
    for byte in frame[:19]:
        checksum ^= byte
    if checksum != frame[19]:
        raise ValueError("H5151 reply failed XOR validation")
    return frame[2:19]


def parse_h5151_read_reply(name: str, frame: bytes) -> H5151GatewayInfo:
    """Parse one read reply into a single-field info fragment.

    Indicator: ``valid[0] == 1`` is on (Compose4ReadGatewayInfo.x);
    any other byte is off, with the raw byte retained.  Version/MAC
    replies keep their full 17 valid bytes as hex: the APK's
    parseVersion/parseWifiMac formatting is not in evidence, so no
    dotted version or MAC string is invented.
    """
    if name not in _READ_COMMANDS:
        raise ValueError(f"{name!r} is not an evidenced H5151 read")
    valid = _valid_bytes(frame, pro=PRO_READ, command=_READ_COMMANDS[name])
    if name == "indicator":
        return H5151GatewayInfo(
            indicator_on=valid[0] == 1, indicator_raw=valid[0]
        )
    return H5151GatewayInfo(**{f"{name}_raw_hex": valid.hex()})


def parse_h5151_wifi_notify(frame: bytes) -> bool:
    """WifiNotifyParse: EE 17, ``valid[0] == 0`` means connected."""
    valid = _valid_bytes(frame, pro=0xEE, command=_WIFI_NOTIFY_COMMAND)
    return valid[0] == 0


@dataclass(frozen=True, slots=True)
class H5151Descriptor:
    platform: str  # "sensor" or "binary_sensor"
    unique_suffix: str
    name: str
    value_key: str
    diagnostic: bool = True


def h5151_descriptors(
    info: H5151GatewayInfo | None,
) -> tuple[H5151Descriptor, ...]:
    """Entity descriptors for fields that actually arrived."""
    if info is None:
        return ()
    out: list[H5151Descriptor] = []
    if info.indicator_on is not None:
        out.append(H5151Descriptor(
            "binary_sensor", "h5151_indicator", "H5151 Indicator",
            "indicator_on",
        ))
    if info.wifi_connected is not None:
        out.append(H5151Descriptor(
            "binary_sensor", "h5151_wifi_connected",
            "H5151 Wi-Fi Connected", "wifi_connected",
        ))
    for key, label in (
        ("software_version_raw_hex", "Software Version (raw)"),
        ("hardware_version_raw_hex", "Hardware Version (raw)"),
        ("wifi_software_version_raw_hex", "Wi-Fi Software Version (raw)"),
        ("wifi_hardware_version_raw_hex", "Wi-Fi Hardware Version (raw)"),
        ("wifi_mac_raw_hex", "Wi-Fi MAC (raw)"),
    ):
        if getattr(info, key) is not None:
            out.append(H5151Descriptor(
                "sensor", f"h5151_{key}", f"H5151 {label}", key,
            ))
    return tuple(out)


def h5151_value(info: H5151GatewayInfo | None, value_key: str):
    """Value for a descriptor key, or None when unknown."""
    if info is None:
        return None
    return getattr(info, value_key, None)
