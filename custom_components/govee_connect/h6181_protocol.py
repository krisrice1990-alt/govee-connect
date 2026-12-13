"""SPECULATIVE H6181-family protocol, pure-Python port.

Transcribes the candidate frame layouts from
teh-hippo/ha-govee-led-ble@7a9b07a (MIT),
``tools/ble/kaitai/speculative/h6181_command_write.ksy``,
``h6181_command_ack.ksy``, ``h6181_status_query.ksy``,
``h6181_status_reply.ksy``, ``h6181_modern_status_reply.ksy``,
``h6139_status_reply.ksy``, ``h6159_status_reply.ksy``,
``h6159_wire_write.ksy``, ``h6182_command_write.ksy``,
``h6182_status_reply.ksy`` and ``h6182_modern_status_reply.ksy``.

Every one of those specs is marked SPECULATIVE by hippo ("awaiting
recorded device traffic", "need owner qualification"). Nothing in this
module is hardware-proven. Since worker-a (2026-12-13) it IS wired
into the adapter (``generated_protocol_adapter``), the profiles for
H6138/H6139/H6159/H6182, status parsing and the coordinator's status
handling — but wiring is not qualification: no owner traffic has
qualified any revision, and no profile here claims hardware proof.
Owner qualification remains the user's step.

Key facts the port preserves, all from the hippo specs above:

* Same 20-byte 0x33 envelope as H600A, but mode 0x02 colour_effect and
  mode 0x13 music exist here and do NOT exist in H600A. Do NOT map
  H6181 to H600A.
* Brightness carries the revision's raw register, NOT a percent 1..100.
  The builder parameter is therefore called ``register``.
* Static colour (mode 0x0D) is RGB + Kelvin BE16 + companion RGB.
  Colour effect (mode 0x02) is RGB + a one-byte temperature flag +
  companion RGB; no hardware/firmware boundary between the two routes
  is established.
* Status readback is revision-split: legacy routes report the
  temperature-flag body for modes 0x02 and 0x0D, while later (Pact)
  routes report Kelvin BE16 for mode 0x0D. Callers must pick the
  variant that matches the device revision; this module does not guess.
* Scene and DIY selectors are little-endian 16-bit values.
* Acknowledgements report zero-success at byte 2, except A3/41 music
  which places the status at byte 3. An acknowledgement is not
  confirmation of the rendered state.
* H6139 timer/sleep/wake schedule replies (AA0A/AA11/AA12) are returned
  with their raw body only; their field order is not interpreted here.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

FRAME_LENGTH = 20
HEADER_COMMAND = 0x33
HEADER_STATUS = 0xAA


class H6181CommandOp(IntEnum):
    power = 0x01
    brightness = 0x04
    mode = 0x05


class H6181ModeSel(IntEnum):
    colour_effect = 0x02
    legacy_music = 0x03  # H6182 legacy onboard music only
    scene = 0x04
    diy = 0x0A
    static_colour = 0x0D
    music = 0x13


class H6181MusicMode(IntEnum):
    dynamic = 0
    soft = 1
    bloom = 48
    radiant = 49


class H6181StatusDomain(IntEnum):
    power = 0x01
    brightness = 0x04
    colour_mode = 0x05
    firmware = 0x06
    hardware = 0x07
    timer = 0x0A
    sleep = 0x11
    wake = 0x12


class H6181ColourMode(IntEnum):
    legacy_colour = 0x02
    legacy_music = 0x03
    scene = 0x04
    diy = 0x0A
    static_colour = 0x0D
    music = 0x0E  # H6159/H6139 onboard music
    modern_music = 0x13


# Status-reply variants. The colour-mode detail layout depends on the
# device revision; the caller selects the variant, the module never
# infers it from a frame.
STATUS_VARIANTS = (
    "h6181_legacy",
    "h6181_modern",
    "h6139",
    "h6159",
    "h6182_legacy",
    "h6182_modern",
)


def _xor_checksum(frame: bytes) -> int:
    checksum = 0
    for byte in frame:
        checksum ^= byte
    return checksum


def _check_byte(value: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 0xFF:
        raise ValueError(f"{name} must be a byte 0..255")
    return value


def _check_rgb(value: tuple[int, int, int], name: str = "rgb") -> tuple[int, int, int]:
    if len(value) != 3:
        raise ValueError(f"{name} must be three bytes")
    return tuple(_check_byte(channel, f"{name} channel") for channel in value)


def _frame(header: int, second: int, body: bytes) -> bytes:
    if len(body) != 17:
        raise ValueError("H6181 body must be 17 bytes")
    prefix = bytes((header, second)) + body
    return prefix + bytes((_xor_checksum(prefix),))


def _mode_frame(sub_mode: int, detail: bytes) -> bytes:
    if len(detail) != 16:
        raise ValueError("H6181 mode detail must be 16 bytes")
    return _frame(HEADER_COMMAND, H6181CommandOp.mode, bytes((sub_mode,)) + detail)


def build_power(on: bool) -> bytes:
    """33 01 <is_on> + 16 zero bytes + XOR checksum."""
    return _frame(
        HEADER_COMMAND, H6181CommandOp.power, bytes((1 if on else 0,)) + bytes(16)
    )


def build_brightness_register(register: int) -> bytes:
    """33 04 <raw register> + 16 zero bytes + XOR checksum.

    The byte is the revision's raw register, NOT a percent. H6182
    Telink hardware uses a 20..254 register; other hardware uses
    percent-like values. No scaling is applied here.
    """
    return _frame(
        HEADER_COMMAND,
        H6181CommandOp.brightness,
        bytes((_check_byte(register, "brightness register"),)) + bytes(16),
    )


def build_static_colour(
    rgb: tuple[int, int, int], kelvin: int, companion_rgb: tuple[int, int, int]
) -> bytes:
    """33 05 0D + RGB + Kelvin BE16 + companion RGB + 8 zeros + XOR."""
    if not 0 <= kelvin <= 0xFFFF:
        raise ValueError("Kelvin must fit in a big-endian u16")
    detail = (
        bytes(_check_rgb(rgb))
        + kelvin.to_bytes(2, "big")
        + bytes(_check_rgb(companion_rgb, "companion_rgb"))
        + bytes(8)
    )
    return _mode_frame(H6181ModeSel.static_colour, detail)


def build_colour_effect(
    rgb: tuple[int, int, int],
    temperature_flag: int,
    companion_rgb: tuple[int, int, int],
) -> bytes:
    """33 05 02 + RGB + temperature flag + companion RGB + 9 zeros + XOR."""
    detail = (
        bytes(_check_rgb(rgb))
        + bytes((_check_byte(temperature_flag, "temperature flag"),))
        + bytes(_check_rgb(companion_rgb, "companion_rgb"))
        + bytes(9)
    )
    return _mode_frame(H6181ModeSel.colour_effect, detail)


def build_scene(selector: int) -> bytes:
    """33 05 04 + selector LE16 + 14 zeros + XOR."""
    if not 0 <= selector <= 0xFFFF:
        raise ValueError("Scene selector must fit in a little-endian u16")
    return _mode_frame(H6181ModeSel.scene, selector.to_bytes(2, "little") + bytes(14))


def build_diy(code: int) -> bytes:
    """33 05 0A + code LE16 + 14 zeros + XOR."""
    if not 0 <= code <= 0xFFFF:
        raise ValueError("DIY code must fit in a little-endian u16")
    return _mode_frame(H6181ModeSel.diy, code.to_bytes(2, "little") + bytes(14))


def build_music(
    mode: int | H6181MusicMode,
    sensitivity: int,
    fixed_colour: tuple[int, int, int] | None = None,
    *,
    reserved: int = 0,
) -> bytes:
    """33 05 13 + music body + XOR.

    Body: mode, sensitivity, then for legacy modes (dynamic 0 / soft 1)
    a reserved byte, a fixed-colour flag, and the fixed RGB when set;
    palette modes (bloom 48 / radiant 49) carry no fixed colour. No
    sensitivity bound is established for mode 0x13 in the hippo spec.
    """
    mode = H6181MusicMode(mode)
    sensitivity = _check_byte(sensitivity, "sensitivity")
    reserved = _check_byte(reserved, "reserved")
    if fixed_colour is not None and mode not in (H6181MusicMode.dynamic, H6181MusicMode.soft):
        raise ValueError("Fixed colour is only evidenced for dynamic/soft music")
    detail = bytes((int(mode), sensitivity))
    if mode in (H6181MusicMode.dynamic, H6181MusicMode.soft):
        detail += bytes((reserved, 1 if fixed_colour is not None else 0))
        if fixed_colour is not None:
            detail += bytes(_check_rgb(fixed_colour, "fixed_colour"))
    return _mode_frame(H6181ModeSel.music, detail + bytes(16 - len(detail)))


def build_status_query(
    domain: int | H6181StatusDomain, *, selector: int | None = None
) -> bytes:
    """AA <domain> + 17-byte body + XOR checksum.

    Colour-mode queries carry selector 01 and hardware queries selector
    03 as the first body byte; all other domains are all-zero bodies.
    """
    domain = H6181StatusDomain(domain)
    if selector is None:
        selector = 1 if domain is H6181StatusDomain.colour_mode else 3 if domain is H6181StatusDomain.hardware else 0
    selector = _check_byte(selector, "query selector")
    body = bytes((selector,)) + bytes(16) if domain in (
        H6181StatusDomain.colour_mode,
        H6181StatusDomain.hardware,
    ) else bytes(17)
    return _frame(HEADER_STATUS, int(domain), body)


@dataclass(frozen=True)
class H6181Command:
    """One decoded 0x33 command frame (worker-a adapter wiring).

    Mirrors the ``h6181_command_write.ksy`` layouts: power body
    (``is_on``), brightness body (raw ``brightness_register``), and
    mode bodies for static_colour (RGB + Kelvin BE16 + companion RGB),
    colour_effect (RGB + temperature flag + companion RGB), scene/diy
    (LE16 selectors) and music (mode + sensitivity + legacy
    fixed-colour fields). ``opcode``/``mode`` are the selector names
    (``"power"``/``"brightness"``/``"mode"`` and
    ``"static_colour"``/``"colour_effect"``/``"scene"``/``"diy"``/
    ``"music"``); ``music_mode`` is the raw mode code (0/1/48/49).
    """

    opcode: str
    is_on: bool | None = None
    brightness_register: int | None = None
    mode: str | None = None
    rgb: tuple[int, int, int] | None = None
    kelvin: int | None = None
    companion_rgb: tuple[int, int, int] | None = None
    temperature_flag: int | None = None
    scene_id: int | None = None
    diy_code: int | None = None
    music_mode: int | None = None
    music_sensitivity: int | None = None
    music_has_fixed_colour: bool | None = None
    music_fixed_colour: tuple[int, int, int] | None = None


def parse_command(frame: bytes) -> H6181Command | None:
    """Parse one 0x33 H6181 command frame; None when it is not one.

    Length, header, XOR checksum, opcode and mode selector are all
    validated; unknown opcodes/selectors return None rather than a
    guessed layout. Power bodies with an ``is_on`` byte outside
    {0, 1} are likewise rejected.
    """
    if len(frame) != FRAME_LENGTH or frame[0] != HEADER_COMMAND:
        return None
    if _xor_checksum(frame[:19]) != frame[19]:
        return None
    try:
        opcode = H6181CommandOp(frame[1])
    except ValueError:
        return None
    body = frame[2:19]
    if opcode is H6181CommandOp.power:
        if body[0] not in (0, 1):
            return None
        return H6181Command(opcode="power", is_on=body[0] == 1)
    if opcode is H6181CommandOp.brightness:
        return H6181Command(opcode="brightness", brightness_register=body[0])
    try:
        mode = H6181ModeSel(body[0])
    except ValueError:
        return None
    detail = body[1:17]
    if mode is H6181ModeSel.static_colour:
        return H6181Command(
            opcode="mode",
            mode="static_colour",
            rgb=tuple(detail[0:3]),
            kelvin=int.from_bytes(detail[3:5], "big"),
            companion_rgb=tuple(detail[5:8]),
        )
    if mode is H6181ModeSel.colour_effect:
        return H6181Command(
            opcode="mode",
            mode="colour_effect",
            rgb=tuple(detail[0:3]),
            temperature_flag=detail[3],
            companion_rgb=tuple(detail[4:7]),
        )
    if mode is H6181ModeSel.scene:
        return H6181Command(opcode="mode", mode="scene", scene_id=int.from_bytes(detail[0:2], "little"))
    if mode is H6181ModeSel.diy:
        return H6181Command(opcode="mode", mode="diy", diy_code=int.from_bytes(detail[0:2], "little"))
    if mode is H6181ModeSel.music:
        try:
            music_mode = H6181MusicMode(detail[0])
        except ValueError:
            return None
        result: dict = {
            "opcode": "mode",
            "mode": "music",
            "music_mode": int(music_mode),
            "music_sensitivity": detail[1],
        }
        if music_mode in (H6181MusicMode.dynamic, H6181MusicMode.soft):
            result["music_has_fixed_colour"] = detail[3] != 0
            if detail[3] != 0:
                result["music_fixed_colour"] = tuple(detail[4:7])
        return H6181Command(**result)
    return None


@dataclass(frozen=True)
class H6181Ack:
    protocol: int
    opcode: int
    status: int
    is_upload: bool = False
    is_success: bool = False


def parse_ack(frame: bytes) -> H6181Ack | None:
    """Parse an H6181 acknowledgement; None when the frame is not one.

    Protocol must be 0x33, 0xA1 or 0xA3. The status is at byte 2,
    except A3/41 music where it is at byte 3. ``is_success`` is
    ``status == 0``; an acknowledgement is not confirmation of the
    rendered state.
    """
    if len(frame) != FRAME_LENGTH or _xor_checksum(frame[:19]) != frame[19]:
        return None
    protocol, opcode = frame[0], frame[1]
    if protocol not in (0x33, 0xA1, 0xA3):
        return None
    if protocol == 0xA3 and opcode == 0x41:
        status = frame[3]
    else:
        status = frame[2]
    return H6181Ack(
        protocol=protocol,
        opcode=opcode,
        status=status,
        is_upload=protocol in (0xA1, 0xA3),
        is_success=status == 0,
    )


@dataclass(frozen=True)
class H6181Status:
    domain: str
    is_on: bool | None = None
    brightness_register: int | None = None
    colour_mode: int | None = None
    rgb: tuple[int, int, int] | None = None
    temperature_flag: int | None = None
    kelvin: int | None = None
    companion_rgb: tuple[int, int, int] | None = None
    scene_id: int | None = None
    diy_code: int | None = None
    music_mode: int | None = None
    music_sensitivity: int | None = None
    music_has_fixed_colour: bool | None = None
    music_fixed_colour: tuple[int, int, int] | None = None
    music_style: int | None = None
    music_stored_colour: tuple[int, int, int] | None = None
    version: str | None = None
    raw_body: bytes = b""


# Colour-mode selectors each revision's spec defines. A selector outside
# the variant's set returns None from parse_status_reply rather than
# being parsed under another revision's layout.
_VARIANT_COLOUR_MODES: dict[str, frozenset[int]] = {
    "h6181_legacy": frozenset({0x02, 0x04, 0x0A, 0x0D}),
    "h6181_modern": frozenset({0x04, 0x0A, 0x0D, 0x13}),
    "h6139": frozenset({0x02, 0x03, 0x04, 0x0A, 0x0D, 0x0E, 0x13}),
    "h6159": frozenset({0x02, 0x03, 0x04, 0x0A, 0x0D, 0x0E, 0x13}),
    "h6182_legacy": frozenset({0x02, 0x03, 0x04, 0x0A, 0x0D}),
    "h6182_modern": frozenset({0x02, 0x04, 0x0A, 0x0D, 0x13}),
}


def _ascii_version(body: bytes, offset: int = 0) -> str:
    text = bytes(body[offset:]).split(b"\x00", 1)[0]
    return text.decode("ascii", "replace")


def _flag_colour(detail: bytes) -> dict:
    return {
        "rgb": tuple(detail[0:3]),
        "temperature_flag": detail[3],
        "companion_rgb": tuple(detail[4:7]),
    }


def _kelvin_colour(detail: bytes) -> dict:
    return {
        "rgb": tuple(detail[0:3]),
        "kelvin": int.from_bytes(detail[3:5], "big"),
        "companion_rgb": tuple(detail[5:8]),
    }


def _legacy_music(detail: bytes) -> dict:
    result: dict = {
        "music_has_fixed_colour": detail[0] != 0,
        "music_sensitivity": detail[1],
    }
    if detail[0] != 0:
        result["music_fixed_colour"] = tuple(detail[2:5])
    return result


def _h6159_music(detail: bytes) -> dict:
    # h6159_wire_write music_body: mode, sensitivity, then for legacy
    # modes (dynamic/soft) a fixed-colour flag and the fixed RGB.
    mode = detail[0]
    result: dict = {"music_mode": mode, "music_sensitivity": detail[1]}
    if mode in (H6181MusicMode.dynamic, H6181MusicMode.soft):
        result["music_has_fixed_colour"] = detail[2] != 0
        if detail[2] != 0:
            result["music_fixed_colour"] = tuple(detail[3:6])
    return result


def _h6181_music(detail: bytes) -> dict:
    # h6181_command_write music_body: mode, sensitivity, then for legacy
    # modes a reserved byte, a fixed-colour flag and the fixed RGB.
    mode = detail[0]
    result: dict = {"music_mode": mode, "music_sensitivity": detail[1]}
    if mode in (H6181MusicMode.dynamic, H6181MusicMode.soft):
        result["music_has_fixed_colour"] = detail[3] != 0
        if detail[3] != 0:
            result["music_fixed_colour"] = tuple(detail[4:7])
    return result


def _modern_music(detail: bytes) -> dict:
    # h6181_modern_status_reply music_body: observed selector (palette
    # 48/49), sensitivity, observed style, colour mode, stored RGB.
    return {
        "music_mode": detail[0],
        "music_sensitivity": detail[1],
        "music_style": detail[2],
        "music_stored_colour": tuple(detail[4:7]),
    }


def parse_status_reply(frame: bytes, variant: str) -> H6181Status | None:
    """Parse one AA status reply under the named revision variant.

    Returns None for a frame that is not a well-formed AA reply for a
    known domain. Unknown colour-mode selectors also return None rather
    than guessing a layout. H6139 timer/sleep/wake replies are returned
    with only ``domain`` and ``raw_body`` set; their fields are not
    interpreted here.
    """
    if variant not in STATUS_VARIANTS:
        raise ValueError(f"Unknown H6181 status variant: {variant!r}")
    if len(frame) != FRAME_LENGTH or frame[0] != HEADER_STATUS:
        return None
    if _xor_checksum(frame[:19]) != frame[19]:
        return None
    try:
        domain = H6181StatusDomain(frame[1])
    except ValueError:
        return None
    body = frame[2:19]
    if domain is H6181StatusDomain.power:
        return H6181Status(domain="power", is_on=body[0] != 0, raw_body=body)
    if domain is H6181StatusDomain.brightness:
        return H6181Status(
            domain="brightness", brightness_register=body[0], raw_body=body
        )
    if domain is H6181StatusDomain.firmware:
        return H6181Status(domain="firmware", version=_ascii_version(body), raw_body=body)
    if domain is H6181StatusDomain.hardware:
        return H6181Status(
            domain="hardware", version=_ascii_version(body, offset=1), raw_body=body
        )
    if domain in (
        H6181StatusDomain.timer,
        H6181StatusDomain.sleep,
        H6181StatusDomain.wake,
    ):
        return H6181Status(domain=domain.name, raw_body=body)
    if domain is not H6181StatusDomain.colour_mode:
        return None
    mode = body[0]
    detail = body[1:17]
    if mode not in _VARIANT_COLOUR_MODES[variant]:
        return None
    try:
        colour_mode = H6181ColourMode(mode)
    except ValueError:
        return None
    base: dict = {"domain": "colour_mode", "colour_mode": int(colour_mode), "raw_body": body}
    if colour_mode is H6181ColourMode.scene:
        return H6181Status(**base, scene_id=int.from_bytes(detail[0:2], "little"))
    if colour_mode is H6181ColourMode.diy:
        return H6181Status(**base, diy_code=int.from_bytes(detail[0:2], "little"))
    if colour_mode is H6181ColourMode.legacy_colour:
        return H6181Status(**base, **_flag_colour(detail))
    if colour_mode is H6181ColourMode.static_colour:
        # Legacy routes report the temperature-flag body for 0x0D;
        # modern routes report Kelvin BE16. H6139/H6159/H6182-modern use
        # Kelvin; every other variant in this module uses the flag body.
        if variant in ("h6181_modern", "h6139", "h6159", "h6182_modern"):
            return H6181Status(**base, **_kelvin_colour(detail))
        return H6181Status(**base, **_flag_colour(detail))
    if colour_mode is H6181ColourMode.legacy_music:
        return H6181Status(**base, **_legacy_music(detail))
    if colour_mode is H6181ColourMode.music:
        # 0x0E is the H6159/H6139 onboard-music body; the H6182-modern
        # 0x13 route is handled under modern_music below.
        return H6181Status(**base, **_h6159_music(detail))
    if colour_mode is H6181ColourMode.modern_music:
        if variant in ("h6181_modern", "h6182_modern"):
            return H6181Status(**base, **_modern_music(detail))
        return H6181Status(**base, **_h6181_music(detail))
    return None
