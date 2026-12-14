"""Bounded legacy RGB family transforms.

The generated H600A and H617A serializers provide the shared 20-byte command
envelopes. These transforms retain the distinct mode and brightness rules
ported from Homebridge Govee's MIT-licensed device capability table. They do
not establish native-white, effects, or status-readback support.
"""

from __future__ import annotations

from .transport import xor_checksum


def _resign(frame: bytearray) -> bytes:
    frame[19] = xor_checksum(frame[:19])
    return bytes(frame)


def _scale_brightness_to_255(packet: bytes) -> bytes:
    """Convert generated 0..100 brightness to a legacy 0..255 register."""
    if len(packet) != 20 or packet[:2] != b"\x33\x04":
        return packet
    frame = bytearray(packet)
    frame[2] = frame[2] * 255 // 100
    return _resign(frame)


def transform_legacy_0d_raw_brightness(packet: bytes) -> bytes:
    """H6005: 0D RGB envelope with a 0..255 brightness register."""
    return _scale_brightness_to_255(packet)


def transform_legacy_0d_percent_brightness(packet: bytes) -> bytes:
    """0D RGB envelope whose brightness register already carries percent."""
    return packet


def transform_extended_rgb_percent_brightness(packet: bytes) -> bytes:
    """H6053 percent branch: extended static frame and percent byte as-is.

    BrightnessConfig goodsType-23 lambda (APK 7.6.21 smali): pact
    (1,1) is the 20..254 register, every other pact is percent.
    """
    return packet


def transform_extended_rgb_register_20_254_brightness(packet: bytes) -> bytes:
    """H6053 pact-(1,1) branch: extended static, 20..254 register byte."""
    return _brightness_register(packet, 20, 254)


def transform_legacy_generic_rgb_raw_brightness(packet: bytes) -> bytes:
    """Port the portable integration's 02/RGB and raw-level legacy family.

    The shared serializer supplies an H617A-shaped static frame.  This family
    instead uses the older ``33 05 02 RR GG BB`` body and stores brightness as
    an unsigned 0..255 byte. Power frames already share the same envelope.
    """
    if len(packet) == 20 and packet[:3] == b"\x33\x05\x15":
        return _legacy_generic(packet, None)
    return _scale_brightness_to_255(packet)


def _brightness_register(packet: bytes, low: int, high: int) -> bytes:
    """Encode semantic percent 1..100 as an APK raw brightness register.

    Govee Home 7.6.21 NumUtil.calculateProgress(max, min, percent) is
    ``(int)(min + (percent - 1) * ((max - min + 3) / 100.0f))``.
    The integer form below is exact for the evidenced ranges
    (6..254, 20..254, 40..254).  Percent 0 and non-brightness frames
    pass through: 0 keeps power-off semantics, it is not a register.
    """
    if (
        len(packet) != 20
        or packet[:2] != b"\x33\x04"
        or not 1 <= packet[2] <= 100
        or any(packet[3:19])
    ):
        return packet
    frame = bytearray(packet)
    frame[2] = (low * 100 + (packet[2] - 1) * (high - low + 3)) // 100
    return _resign(frame)


def transform_brightness_register_6_254(packet: bytes) -> bytes:
    """APK 6..254 brightness register (e.g. h613839/h6159 families)."""
    return _brightness_register(packet, 6, 254)


def transform_brightness_percent_passthrough(packet: bytes) -> bytes:
    """APK percent range {1, 100}: brightness byte already percent."""
    return packet


def transform_brightness_register_20_254(packet: bytes) -> bytes:
    """APK 20..254 brightness register (BrightnessConfig v0)."""
    return _brightness_register(packet, 20, 254)


def _legacy_generic(packet: bytes, register: tuple[int, int] | None) -> bytes:
    """Legacy-generic static rewrite plus its evidenced brightness unit."""
    if len(packet) == 20 and packet[:3] == b"\x33\x05\x15":
        frame = bytearray(packet)
        red, green, blue = frame[4:7]
        frame[2:19] = bytes((0x02, red, green, blue)) + bytes(13)
        return _resign(frame)
    if register is None:
        # APK percent-passthrough range {1, 100}: brightness byte is
        # already the percent; only the static envelope is rewritten.
        return packet
    return _brightness_register(packet, *register)


def transform_legacy_generic_rgb_register_6_254(packet: bytes) -> bytes:
    return _legacy_generic(packet, (6, 254))


def transform_legacy_generic_rgb_register_20_254(packet: bytes) -> bytes:
    return _legacy_generic(packet, (20, 254))


def transform_legacy_generic_rgb_register_40_254(packet: bytes) -> bytes:
    return _legacy_generic(packet, (40, 254))


def transform_legacy_generic_rgb_percent_brightness(packet: bytes) -> bytes:
    return _legacy_generic(packet, None)


def transform_h3001_encrypted_static(packet: bytes) -> bytes:
    """H3001's encrypted RGBIC static frame has an FF/00 mask tail."""
    if len(packet) == 20 and packet[:4] == b"\x33\x05\x15\x01":
        frame = bytearray(packet)
        frame[13] = 0
        return _resign(frame)
    return packet
