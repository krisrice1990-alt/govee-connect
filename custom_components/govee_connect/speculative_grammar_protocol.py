"""SPECULATIVE H1771/H1AB2/H705A/H607C protocol, pure-Python port.

Transcribes candidate frame layouts from teh-hippo/ha-govee-led-ble
@7a9b07a (MIT), ``tools/ble/kaitai/speculative/h1771_*.ksy``,
``h1ab2_*.ksy``, ``h705a_*.ksy`` and ``h607c_*.ksy``.  Every one of
those specs is marked SPECULATIVE / compatibility-hypothesis by hippo
("not confirmed by device traffic", "need qualification").  Nothing
here is hardware-proven; hardware proof in this project remains
H613E only.  Wiring is not qualification: profiles stay EXPERIMENTAL
with an explicit speculative ``support_qualification`` and owner
qualification remains the user's step.

Ported: power, percent brightness, 0x15 masked static colour /
segment brightness, scene selector, DIY selector, status queries and
status replies, command acknowledgements, and the exact native
setting writes the .ksy files name (gradual, power-on, zone/source
enable, H705A configured-strings/refresh-IC).  Only settings with an
evidenced AA readback domain are profile-wired as verified entities
(gradual H1AB2/H705A/H607C; power-on H1AB2/H607C); the rest are pure
builders the packet gate admits only where a profile explicitly
declares them, with no readback claim.  Music palette bodies are
pure builders/parsers only.  Deliberately refused by the packet
gate: A3/A1/A4 effect/DIY/music companion upload transport and
music selectors (activation/default-palette/revision semantics are
not settled by the speculative bodies), H1AB2 limit (opcode shares
the gradual flag body; semantics ambiguous), H607C DreamView, and
any factory/reset/safety write.  Catalogue membership
alone is not BLE/LAN proof; LAN declarations for H705A/H607C stay in
the LAN dependency table and are not copied into these BLE profiles.
"""

from __future__ import annotations

from dataclasses import dataclass, field

FRAME_LENGTH = 20
GRAMMARS = ("H1771", "H1AB2", "H705A", "H607C")


@dataclass(frozen=True)
class GrammarSpec:
    grammar: str
    segment_capacity: int
    mask_bytes: int
    scene_type_field: bool
    diy_companion_field: bool
    status_domains: frozenset[int]
    refused_writes: tuple[str, ...]


# Status domains transcribed per-SKU from the .ksy enums; a domain a
# SKU's grammar does not name is never inferred from a sibling.
SPECS: dict[str, GrammarSpec] = {
    "H1771": GrammarSpec(
        "H1771", 4, 2, False, False,
        frozenset({0x01, 0x04, 0x05, 0xA5}),
        ("effect_upload", "music_upload_transport", "music_selector",
         "bulk_settings", "static_brightness_all"),
    ),
    "H1AB2": GrammarSpec(
        "H1AB2", 10, 2, True, False,
        frozenset({0x01, 0x04, 0x05, 0x06, 0x07, 0x20, 0x21, 0x40,
                   0x41, 0xA3, 0xA5}),
        ("effect_upload", "music_upload_transport", "music_selector",
         "limit", "inline_diy"),
    ),
    "H705A": GrammarSpec(
        "H705A", 27, 4, True, False,
        frozenset({0x01, 0x04, 0x05, 0x06, 0x07, 0x40, 0xA3, 0xA5}),
        ("effect_upload", "music_upload_transport", "music_selector"),
    ),
    "H607C": GrammarSpec(
        "H607C", 13, 2, True, True,
        frozenset({0x01, 0x04, 0x05, 0x06, 0x07, 0x41, 0xA3, 0xA5}),
        ("effect_upload", "music_upload_transport", "music_selector",
         "dreamview"),
    ),
}

DOMAIN_NAMES = {
    0x01: "power", 0x04: "brightness", 0x05: "colour_mode",
    0x06: "firmware", 0x07: "hardware", 0x20: "subordinate_20",
    0x21: "subordinate_21", 0x40: "physical_ic_count",
    0x41: "power_on_behaviour", 0xA3: "multi_effect",
    0xA5: "segments",
}
# Colour-mode codes: 0x15 static on all four; H1771 also names the
# candidate 0x0D static (hw 3.08.01/fw 1.00.09 reports 0x15).
MODE_NAMES = {0x04: "scene", 0x0A: "diy", 0x0D: "static",
              0x13: "music", 0x15: "static"}

# Exact native setting writes named by the speculative .ksy files.
# Presence here is a layout, not profile authorization: the packet
# gate additionally requires the profile to declare the setting
# (boolean_controls / supports_power_on_behaviour /
# speculative_setting_writes), so a sibling layout is never inherited.
SETTING_WRITES: dict[str, frozenset[str]] = {
    "H1771": frozenset({"gradual", "power_on_behaviour", "zone_enable"}),
    "H1AB2": frozenset({"gradual", "power_on_behaviour"}),
    "H705A": frozenset({"gradual", "configured_strings", "refresh_ic"}),
    "H607C": frozenset({"gradual", "power_on_behaviour", "zone_enable"}),
}
ZONE_SOURCES: dict[str, dict[int, str]] = {
    "H1771": {0: "source_0", 1: "source_1"},
    "H607C": {0: "pole", 1: "base"},
}
POWER_ON_STATES = {"previous": 0, "on": 1, "off": 2}


def _xor(frame: bytes) -> int:
    out = 0
    for byte in frame:
        out ^= byte
    return out


def _frame(header: int, second: int, body: bytes) -> bytes:
    if len(body) != 17:
        raise ValueError("body must be 17 bytes")
    prefix = bytes((header, second)) + body
    return prefix + bytes((_xor(prefix),))


def _valid(frame: bytes) -> bool:
    return (isinstance(frame, bytes) and len(frame) == FRAME_LENGTH
            and _xor(frame[:-1]) == frame[-1])


def _byte(value: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 0xFF:
        raise ValueError(f"{name} must be a byte 0..255")
    return value


def _percent(value: int, name: str = "percent") -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
        raise ValueError(f"{name} must be 0..100")
    return value


def _rgb(value: tuple[int, int, int]) -> bytes:
    if len(value) != 3:
        raise ValueError("rgb must be three bytes")
    return bytes(_byte(c, "rgb channel") for c in value)


def _mask(spec: GrammarSpec, mask: int) -> bytes:
    if (isinstance(mask, bool) or not isinstance(mask, int) or mask <= 0
            or mask >> spec.segment_capacity):
        raise ValueError(
            f"{spec.grammar} segment mask outside 1..{spec.segment_capacity} segments")
    return mask.to_bytes(spec.mask_bytes, "little")


def spec_for(grammar: str) -> GrammarSpec:
    try:
        return SPECS[grammar]
    except KeyError:
        raise ValueError(f"no speculative grammar port for {grammar!r}") from None


def build_power(grammar: str, on: bool) -> bytes:
    spec_for(grammar)
    return _frame(0x33, 0x01, bytes((1 if on else 0,)) + bytes(16))


def build_brightness(grammar: str, percent: int) -> bytes:
    spec_for(grammar)
    return _frame(0x33, 0x04, bytes((_percent(percent),)) + bytes(16))


def build_static_colour(grammar: str, mask: int, rgb: tuple[int, int, int],
                        kelvin: int, companion_rgb: tuple[int, int, int]) -> bytes:
    """33 05 15 01 + direct RGB + Kelvin BE16 + companion RGB + mask LE + tail."""
    spec = spec_for(grammar)
    if isinstance(kelvin, bool) or not isinstance(kelvin, int) or not 0 <= kelvin <= 0xFFFF:
        raise ValueError("Kelvin must fit in a big-endian u16")
    body = (bytes((0x15, 0x01)) + _rgb(rgb) + kelvin.to_bytes(2, "big")
            + _rgb(companion_rgb) + _mask(spec, mask))
    return _frame(0x33, 0x05, body + bytes(17 - len(body)))


def build_segment_brightness(grammar: str, mask: int, percent: int) -> bytes:
    """33 05 15 02 + percent + mask LE + tail."""
    spec = spec_for(grammar)
    body = bytes((0x15, 0x02, _percent(percent))) + _mask(spec, mask)
    return _frame(0x33, 0x05, body + bytes(17 - len(body)))


def build_scene(grammar: str, code: int, scene_type: int = 0) -> bytes:
    """33 05 04 + code LE16 (+ scene_type byte where the grammar names it)."""
    spec = spec_for(grammar)
    if isinstance(code, bool) or not isinstance(code, int) or not 0 <= code <= 0xFFFF:
        raise ValueError("scene code must fit in a little-endian u16")
    if not spec.scene_type_field and scene_type:
        raise ValueError(f"{grammar} scene selector has no scene-type field")
    body = bytes((0x04,)) + code.to_bytes(2, "little")
    if spec.scene_type_field:
        body += bytes((_byte(scene_type, "scene_type"),))
    return _frame(0x33, 0x05, body + bytes(17 - len(body)))


def build_diy(grammar: str, code: int, companion: int = 0) -> bytes:
    """33 05 0A + code LE16 (+ H607C companion LE16). Selector only, no upload."""
    spec = spec_for(grammar)
    if isinstance(code, bool) or not isinstance(code, int) or not 0 <= code <= 0xFFFF:
        raise ValueError("DIY code must fit in a little-endian u16")
    if not spec.diy_companion_field and companion:
        raise ValueError(f"{grammar} DIY selector has no companion field")
    body = bytes((0x0A,)) + code.to_bytes(2, "little")
    if spec.diy_companion_field:
        if not 0 <= companion <= 0xFFFF:
            raise ValueError("DIY companion must fit in a little-endian u16")
        body += companion.to_bytes(2, "little")
    return _frame(0x33, 0x05, body + bytes(17 - len(body)))


def _bool_byte(value: bool, name: str) -> int:
    if type(value) is not bool:
        raise ValueError(f"{name} requires a boolean")
    return int(value)


def build_gradual(grammar: str, enabled: bool) -> bytes:
    """``33 A3 <0|1>`` gradual/multi-effect flag, zero padded."""
    spec_for(grammar)
    if "gradual" not in SETTING_WRITES[grammar]:
        raise ValueError(f"{grammar} has no gradual setting layout")
    return _frame(0x33, 0xA3, bytes((_bool_byte(enabled, "gradual"),)) + bytes(16))


def build_power_on_behaviour(grammar: str, value: str) -> bytes:
    """``33 41 02 <0=previous|1=on|2=off>``, zero padded."""
    spec_for(grammar)
    if "power_on_behaviour" not in SETTING_WRITES[grammar]:
        raise ValueError(f"{grammar} has no power-on setting layout")
    if value not in POWER_ON_STATES:
        raise ValueError("power-on behaviour must be previous, on or off")
    return _frame(0x33, 0x41, bytes((0x02, POWER_ON_STATES[value])) + bytes(15))


def build_zone_enable(grammar: str, source: int, enabled: bool) -> bytes:
    """H1771 ``33 36 <source> <0|1>``; H607C ``33 30 <zone> <0|1>``."""
    spec_for(grammar)
    if "zone_enable" not in SETTING_WRITES[grammar]:
        raise ValueError(f"{grammar} has no zone-enable setting layout")
    if type(source) is not int or source not in ZONE_SOURCES[grammar]:
        raise ValueError(f"{grammar} zone source must be one of {sorted(ZONE_SOURCES[grammar])}")
    opcode = 0x36 if grammar == "H1771" else 0x30
    return _frame(0x33, opcode, bytes((source, _bool_byte(enabled, "zone enable"))) + bytes(15))


def build_configured_strings(grammar: str, count: int) -> bytes:
    """H705A ``33 0F <count 1..9>`` installation write, zero padded."""
    spec_for(grammar)
    if "configured_strings" not in SETTING_WRITES[grammar]:
        raise ValueError(f"{grammar} has no configured-strings layout")
    if type(count) is not int or not 1 <= count <= 9:
        raise ValueError("configured string count must be 1..9")
    return _frame(0x33, 0x0F, bytes((count,)) + bytes(16))


def build_refresh_ic(grammar: str) -> bytes:
    """H705A ``33 42`` refresh-IC installation write, zero body."""
    spec_for(grammar)
    if "refresh_ic" not in SETTING_WRITES[grammar]:
        raise ValueError(f"{grammar} has no refresh-IC layout")
    return _frame(0x33, 0x42, bytes(17))


def build_music_palette_body(grammar: str, mode: int, palette, tail: bytes = b"") -> bytes:
    """Pure A3/41 music companion body: ``41 <mode> <count> <RGB...> <tail>``.

    This is the counted-palette body the speculative music .ksy files
    name; it is NOT an upload.  A3 fragmentation/ACK/activation and
    default palette/tail semantics stay unwired (packet gate refuses
    upload frames), so no caller may claim music is wired from this.
    ``tail`` is preserved exactly as supplied; mode-specific tail
    fields are not invented here.
    """
    spec_for(grammar)
    colours = list(palette)
    if not 1 <= len(colours) <= 8:
        raise ValueError("music palette must carry 1..8 colours")
    if not isinstance(tail, (bytes, bytearray)):
        raise ValueError("music palette tail must be bytes")
    return (bytes((0x41, _byte(mode, "music mode"), len(colours)))
            + b"".join(_rgb(tuple(c)) for c in colours) + bytes(tail))


def parse_music_palette_body(grammar: str, body: bytes) -> dict | None:
    """Inverse of build_music_palette_body; tail returned opaque."""
    spec_for(grammar)
    if not isinstance(body, (bytes, bytearray)) or len(body) < 3 or body[0] != 0x41:
        return None
    count = body[2]
    if not 1 <= count <= 8 or len(body) < 3 + 3 * count:
        return None
    palette = [tuple(body[3 + 3 * i:6 + 3 * i]) for i in range(count)]
    return {"mode": body[1], "palette": palette,
            "tail": bytes(body[3 + 3 * count:])}


def build_status_query(grammar: str, domain: str, *, selector: int = 0,
                       segment_group: int | None = None) -> bytes:
    """AA <domain> + body + XOR. Only domains the SKU grammar names."""
    spec = spec_for(grammar)
    code = next((c for c, n in DOMAIN_NAMES.items() if n == domain), None)
    if code is None or code not in spec.status_domains:
        raise ValueError(f"{grammar} has no status-query domain {domain!r}")
    if domain == "segments":
        if segment_group is None:
            raise ValueError("segment query requires a 1-based group")
        pages = (spec.segment_capacity + 3) // 4
        if not 1 <= segment_group <= pages:
            raise ValueError(f"{grammar} segment group must be 1..{pages}")
        body = bytes((segment_group,)) + bytes(16)
    elif domain == "colour_mode":
        body = bytes((_byte(selector, "query selector"),)) + bytes(16)
    elif domain == "hardware":
        body = bytes((3,)) + bytes(16)
    else:
        if selector or segment_group is not None:
            raise ValueError(f"{grammar} {domain} query takes no selector/group")
        body = bytes(17)
    return _frame(0xAA, code, body)


@dataclass(frozen=True)
class SpeculativeCommand:
    grammar: str
    opcode: str            # power | brightness | multi | refused:<name>
    mode: str | None = None  # scene | diy | music | static
    is_on: bool | None = None
    percent: int | None = None
    scene_code: int | None = None
    scene_type: int | None = None
    diy_code: int | None = None
    diy_companion: int | None = None
    static_sub: int | None = None
    rgb: tuple[int, int, int] | None = None
    kelvin: int | None = None
    companion_rgb: tuple[int, int, int] | None = None
    segment_mask: int | None = None
    segment_percent: int | None = None
    music_mode: int | None = None
    music_sensitivity: int | None = None
    setting_value: int | None = None
    zone_source: int | None = None
    raw: bytes = b""


_REFUSED_OPCODES = {
    "H1771": {},
    "H1AB2": {0x0E: "limit"},
    "H705A": {},
    "H607C": {},
}


def parse_command(grammar: str, frame: bytes) -> SpeculativeCommand | None:
    spec = spec_for(grammar)
    if not _valid(frame) or frame[0] != 0x33:
        return None
    opcode = frame[1]
    if opcode in _REFUSED_OPCODES[grammar]:
        return SpeculativeCommand(grammar, f"refused:{_REFUSED_OPCODES[grammar][opcode]}",
                                  raw=frame)
    if opcode == 0x01:
        if frame[2] not in (0, 1):
            return None
        return SpeculativeCommand(grammar, "power", is_on=bool(frame[2]), raw=frame)
    if opcode == 0x04:
        if frame[2] > 100:
            return None
        return SpeculativeCommand(grammar, "brightness", percent=frame[2], raw=frame)
    if opcode == 0xA3 and "gradual" in SETTING_WRITES[grammar]:
        if frame[2] not in (0, 1) or any(frame[3:19]):
            return None
        return SpeculativeCommand(grammar, "gradual", setting_value=frame[2], raw=frame)
    if opcode == 0x41 and "power_on_behaviour" in SETTING_WRITES[grammar]:
        if frame[2] != 0x02 or frame[3] not in (0, 1, 2) or any(frame[4:19]):
            return None
        return SpeculativeCommand(grammar, "power_on_behaviour",
                                  setting_value=frame[3], raw=frame)
    if opcode in (0x30, 0x36) and "zone_enable" in SETTING_WRITES[grammar]:
        expected = 0x36 if grammar == "H1771" else 0x30
        if opcode != expected or frame[2] not in ZONE_SOURCES[grammar] \
                or frame[3] not in (0, 1) or any(frame[4:19]):
            return None
        return SpeculativeCommand(grammar, "zone_enable", zone_source=frame[2],
                                  setting_value=frame[3], raw=frame)
    if opcode == 0x0F and "configured_strings" in SETTING_WRITES[grammar]:
        if not 1 <= frame[2] <= 9 or any(frame[3:19]):
            return None
        return SpeculativeCommand(grammar, "configured_strings",
                                  setting_value=frame[2], raw=frame)
    if opcode == 0x42 and "refresh_ic" in SETTING_WRITES[grammar]:
        if any(frame[2:19]):
            return None
        return SpeculativeCommand(grammar, "refresh_ic", raw=frame)
    if opcode != 0x05:
        return None
    sub = frame[2]
    if sub == 0x04:
        return SpeculativeCommand(
            grammar, "multi", mode="scene",
            scene_code=int.from_bytes(frame[3:5], "little"),
            scene_type=frame[5] if spec.scene_type_field else None, raw=frame)
    if sub == 0x0A:
        return SpeculativeCommand(
            grammar, "multi", mode="diy",
            diy_code=int.from_bytes(frame[3:5], "little"),
            diy_companion=(int.from_bytes(frame[5:7], "little")
                           if spec.diy_companion_field else None), raw=frame)
    if sub == 0x13:
        return SpeculativeCommand(grammar, "multi", mode="music",
                                  music_mode=frame[3], music_sensitivity=frame[4],
                                  raw=frame)
    if sub != 0x15:
        return None
    static_sub = frame[3]
    if static_sub == 1:
        mask_at = 12
        mask = int.from_bytes(frame[mask_at:mask_at + spec.mask_bytes], "little")
        if not mask or mask >> spec.segment_capacity:
            return None
        return SpeculativeCommand(
            grammar, "multi", mode="static", static_sub=1,
            rgb=(frame[4], frame[5], frame[6]),
            kelvin=int.from_bytes(frame[7:9], "big"),
            companion_rgb=(frame[9], frame[10], frame[11]),
            segment_mask=mask, raw=frame)
    if static_sub == 2:
        if frame[4] > 100:
            return None
        mask = int.from_bytes(frame[5:5 + spec.mask_bytes], "little")
        if not mask or mask >> spec.segment_capacity:
            return None
        return SpeculativeCommand(
            grammar, "multi", mode="static", static_sub=2,
            segment_percent=frame[4], segment_mask=mask, raw=frame)
    # static_sub 3 (per-segment brightness page/all) is named by the
    # grammars but not wired: its page semantics differ per SKU and
    # no caller evidence in this tree qualifies it.
    return SpeculativeCommand(grammar, "refused:static_brightness_all",
                              mode="static", static_sub=static_sub, raw=frame)


@dataclass(frozen=True)
class _Rgb:
    red: int
    green: int
    blue: int


@dataclass(frozen=True)
class _SegmentRecord:
    brightness: int
    colour: _Rgb


@dataclass(frozen=True)
class _SegmentPage:
    group: int
    segments: list
    num_segments: int


@dataclass(frozen=True)
class _Body:
    """Kaitai-shaped shim so coordinator segment/IC code can read us."""
    group: int | None = None
    segments: list = field(default_factory=list)
    num_segments: int | None = None
    count: int | None = None
    text: str | None = None


@dataclass(frozen=True)
class SpeculativeStatus:
    grammar: str
    domain: str
    is_on: bool | None = None
    percent: int | None = None
    colour_mode: int | None = None
    mode_name: str | None = None
    scene_code: int | None = None
    diy_code: int | None = None
    diy_companion: int | None = None
    kelvin: int | None = None
    static_flag: int | None = None
    music_mode: int | None = None
    music_sensitivity: int | None = None
    version: str | None = None
    physical_ic_count: int | None = None
    flag: int | None = None
    body: _Body = field(default_factory=_Body)
    raw: bytes = b""


def _version_text(raw: bytes) -> str | None:
    text = raw.split(b"\x00", 1)[0]
    try:
        decoded = text.decode("ascii")
    except UnicodeDecodeError:
        return None
    return decoded or None


def parse_status_reply(grammar: str, frame: bytes,
                       segment_capacity: int | None = None) -> SpeculativeStatus | None:
    spec = spec_for(grammar)
    if not _valid(frame) or frame[0] != 0xAA or frame[1] not in spec.status_domains:
        return None
    domain = DOMAIN_NAMES[frame[1]]
    body = frame[2:19]
    if domain == "power":
        if body[0] not in (0, 1):
            return None
        return SpeculativeStatus(grammar, domain, is_on=bool(body[0]), raw=frame)
    if domain == "brightness":
        if body[0] > 100:
            return None
        return SpeculativeStatus(grammar, domain, percent=body[0], raw=frame)
    if domain == "colour_mode":
        mode = body[0]
        if mode not in MODE_NAMES:
            return None
        if grammar != "H1771" and mode == 0x0D:
            return None
        name = MODE_NAMES[mode]
        if name == "scene":
            return SpeculativeStatus(grammar, domain, colour_mode=mode, mode_name=name,
                                     scene_code=int.from_bytes(body[1:3], "little"),
                                     raw=frame)
        if name == "diy":
            return SpeculativeStatus(
                grammar, domain, colour_mode=mode, mode_name=name,
                diy_code=int.from_bytes(body[1:3], "little"),
                diy_companion=(int.from_bytes(body[3:5], "little")
                               if spec.diy_companion_field else None), raw=frame)
        if name == "music":
            return SpeculativeStatus(grammar, domain, colour_mode=mode, mode_name=name,
                                     music_mode=body[1], music_sensitivity=body[2],
                                     raw=frame)
        # Static: flag/sub byte + Kelvin BE16; rendered RGB comes from
        # A5 segment pages, never invented from the flag byte.
        return SpeculativeStatus(grammar, domain, colour_mode=mode, mode_name=name,
                                 static_flag=body[1],
                                 kelvin=int.from_bytes(body[2:4], "big"), raw=frame)
    if domain in ("firmware", "subordinate_20", "subordinate_21"):
        version = _version_text(body)
        return SpeculativeStatus(grammar, domain, version=version,
                                 body=_Body(text=version), raw=frame)
    if domain == "hardware":
        # H607C selector 8 is device-info (native flags), not a version;
        # only selector 3 carries version text.  Other SKUs use the
        # hw_version_body prefix-03 shape.
        if body[0] != 3:
            return SpeculativeStatus(grammar, domain, flag=body[0], raw=frame)
        version = _version_text(body[1:])
        return SpeculativeStatus(grammar, domain, version=version,
                                 body=_Body(text=version), raw=frame)
    if domain == "physical_ic_count":
        count = int.from_bytes(body[0:2], "big")
        return SpeculativeStatus(grammar, domain, physical_ic_count=count,
                                 body=_Body(count=count), raw=frame)
    if domain in ("power_on_behaviour", "multi_effect"):
        return SpeculativeStatus(grammar, domain, flag=body[0], raw=frame)
    if domain == "segments":
        capacity = segment_capacity or spec.segment_capacity
        group = body[0]
        pages = (capacity + 3) // 4
        if not 1 <= group <= pages:
            return None
        count = min(4, capacity - (group - 1) * 4)
        records = []
        for index in range(count):
            at = 1 + index * 4
            records.append(_SegmentRecord(
                brightness=body[at],
                colour=_Rgb(body[at + 1], body[at + 2], body[at + 3])))
        page = _Body(group=group, segments=records, num_segments=count)
        return SpeculativeStatus(grammar, domain, body=page, raw=frame)
    return None


@dataclass(frozen=True)
class SpeculativeAck:
    grammar: str
    protocol_id: int
    opcode: int
    status: int
    mode: int | None = None
    raw: bytes = b""

    @property
    def is_success(self) -> bool:
        return self.status == 0

    @property
    def is_upload(self) -> bool:
        return self.protocol_id == 0xA3


def parse_ack(grammar: str, frame: bytes) -> SpeculativeAck | None:
    """Zero-success immediately after the command (H607C A3/41 repeats mode)."""
    spec_for(grammar)
    if not _valid(frame) or frame[0] not in (0x33, 0xA3):
        return None
    if grammar == "H607C" and frame[0] == 0xA3 and frame[1] == 0x41:
        return SpeculativeAck(grammar, frame[0], frame[1], frame[3],
                              mode=frame[2], raw=frame)
    return SpeculativeAck(grammar, frame[0], frame[1], frame[2], raw=frame)
