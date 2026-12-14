"""H613E's bounded legacy-0D compatibility transform.

The generated H600A whole-bulb grammar has the same 20-byte 0D static
envelope as H613E.  H613E's APK, however, supplies a curve-derived RGB
companion for Kelvin rather than H600A's discrete table, and its
brightness byte is pact-dependent (see below).  This module
changes only those fields and re-signs the frame; it deliberately does
not claim a status or effects grammar for H613E.

APK trace (Govee Home 7.6.21, build 1119, decompiled reference):
``SkuH613E extends SkuH6138`` (com/govee/h613839/sku/SkuH613E.java:4);
``Sku.getBrightnessRange()`` returns ``{6, 254}``
(com/govee/h613839/sku/Sku.java:76-78);
``Comm.makeBrightnessController4BleComm`` converts a percentage with
``NumUtil.calculateProgress(range[1], range[0], percent)``
(classes2 com/govee/h613839/sku/Comm.java:14-17), where
``calculateProgress(max, min, percent)`` is
``(int)(min + ((percent - 1) * (((max - min) + 3) / 100.0f)))``
(com/govee/base2light/util/NumUtil.java:18-23).  For H613E that is
``raw = (int)(6 + (percent - 1) * (251 / 100.0f))`` for percent
1..100.  ``BrightnessController`` (command type 4) serializes that raw
byte with no later rescaling, and readback uses an unsigned byte.
Percentage zero is power-off semantics in Home Assistant and is never
fed into this 1-based conversion.

Correction 2026-12-14 (uncle v0.7.2 review bundle, verified in the
supplied Java): the new-detail brightness interceptor
(Support4StringLightV2, registered in RgbLightApplication) precedes
the legacy/SKU tables.  For goodsType-39 H613A/B/C/D/E/F it selects
percent {1,100} at pact (10,1)/(10,2), 6..254 at the sentinel pact
(65535,255), and 20..254 at ordinary pacts.  6..254 is therefore
the legacy/sentinel branch only, not universal.  device_profile()
branches on the advertised pact; unknown pact keeps the legacy
6..254 transform as a named guess.  No physical test of the new
branches yet.
"""

from __future__ import annotations

import math

from .transport import xor_checksum

#: H613E-family raw brightness register range from the APK (see above).
H613E_BRIGHTNESS_REGISTER_RANGE = (6, 254)


def h613e_brightness_register(percent: int) -> int:
    """Map a 1..100 percentage to the H613E raw register (APK formula)."""
    if type(percent) is not int or not 1 <= percent <= 100:
        raise ValueError("H613E brightness percent must be an integer from 1 to 100")
    # Integer form of (int)(6 + (percent - 1) * (251 / 100.0f)); exact
    # for every percent 1..100 against the Java float32 arithmetic.
    return (600 + (percent - 1) * 251) // 100


def h613e_brightness_percent(raw: int) -> int:
    """Invert a raw register byte with the APK ``calculatePercent`` rule.

    ``(int)(ceil((raw - min) / (((max - min) + 3) / 100.0f)) + 1)``,
    clamped to 1..100.  Only for a future qualified readback; H613E has
    no status grammar today, so nothing calls this on live traffic yet.
    """
    if type(raw) is not int or not 0 <= raw <= 255:
        raise ValueError("H613E brightness register must be an unsigned byte")
    low, high = H613E_BRIGHTNESS_REGISTER_RANGE
    clamped = min(max(raw, low), high)
    percent = math.ceil((clamped - low) / ((high - low + 3) / 100.0)) + 1
    return max(1, min(100, percent))


def kelvin_companion_rgb(kelvin: int) -> tuple[int, int, int]:
    """Return the APK-matching legacy Bk companion colour."""
    temp = max(1000, min(40000, kelvin)) / 100.0
    red = 255 if temp <= 66 else round(329.698727446 * ((temp - 60) ** -0.1332047592))
    green = (
        round(99.4708025861 * math.log(temp) - 161.1195681661)
        if temp <= 66
        else round(288.1221695283 * ((temp - 60) ** -0.0755148492))
    )
    blue = (
        255
        if temp >= 66
        else 0
        if temp <= 19
        else round(138.5177312231 * math.log(temp - 10) - 305.0447927307)
    )
    return tuple(max(0, min(255, value)) for value in (red, green, blue))  # type: ignore[return-value]


def _transform_h613e(packet: bytes, wire_range: tuple[int, int] | None) -> bytes:
    """H613E envelope with a pact-selected brightness wire range.

    ``wire_range=None`` is the APK percent range {1, 100}: the
    brightness byte already carries percent.  Kelvin companion
    handling is identical on every branch.
    """
    if len(packet) != 20:
        return packet
    if packet[:2] == b"\x33\x04" and packet[3:19] == bytes(16):
        percent = packet[2]
        if not 1 <= percent <= 100:
            return packet
        transformed = bytearray(packet)
        if wire_range is not None:
            low, high = wire_range
            transformed[2] = (low * 100 + (percent - 1) * (high - low + 3)) // 100
        transformed[19] = xor_checksum(transformed[:19])
        return bytes(transformed)
    if packet[:3] != b"\x33\x05\x0d" or packet[3:6] != b"\xff\xff\xff":
        return packet
    kelvin = int.from_bytes(packet[6:8], "big")
    if not kelvin:
        return packet
    transformed = bytearray(packet)
    transformed[8:11] = bytes(kelvin_companion_rgb(kelvin))
    transformed[19] = xor_checksum(transformed[:19])
    return bytes(transformed)


def transform_h613e_static_packet(packet: bytes) -> bytes:
    """Legacy/sentinel branch: 6..254 register (see module docstring)."""
    return _transform_h613e(packet, H613E_BRIGHTNESS_REGISTER_RANGE)


def transform_h613e_percent_packet(packet: bytes) -> bytes:
    """Interceptor percent branch (goods39 pact 10/1 or 10/2)."""
    return _transform_h613e(packet, None)


def transform_h613e_register_20_254_packet(packet: bytes) -> bytes:
    """Interceptor ordinary-pact branch: 20..254 register."""
    return _transform_h613e(packet, (20, 254))
