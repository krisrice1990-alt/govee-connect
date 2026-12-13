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

Only the ordinary envelope both hippo grammars and profiles evidence
is ported: power, percent brightness, 0x15 masked static colour /
segment brightness, scene selector, DIY selector, status queries and
status replies, and command acknowledgements.  Deliberately refused
(no builder, packet gate rejects): A3 effect/DIY/music companion
uploads and music selectors (hippo requires an upload before the
selector and this tree has no codec for these families), native
zone/source enables, gradual/limit/power-on settings, H705A
configured-strings and refresh-IC installation writes, H607C
DreamView, and any factory/reset/safety write.  Catalogue membership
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
        ("effect_upload", "music", "zone_enable", "power_on_behaviour",
         "gradual", "bulk_settings", "static_brightness_all"),
    ),
    "H1AB2": GrammarSpec(
        "H1AB2", 10, 2, True, False,
        frozenset({0x01, 0x04, 0x05, 0x06, 0x07, 0x20, 0x21, 0x40,
                   0x41, 0xA3, 0xA5}),
        ("effect_upload", "music", "gradual", "limit",
         "power_on_behaviour", "inline_diy"),
    ),
    "H705A": GrammarSpec(
        "H705A", 27, 4, True, False,
        frozenset({0x01, 0x04, 0x05, 0x06, 0x07, 0x40, 0xA3, 0xA5}),
        ("effect_upload", "music", "configured_strings", "refresh_ic",
         "gradual"),
    ),
    "H607C": GrammarSpec(
        "H607C", 13, 2, True, True,
        frozenset({0x01, 0x04, 0x05, 0x06, 0x07, 0x41, 0xA3, 0xA5}),
        ("effect_upload", "music", "native_zone_enable", "gradual",
         "power_on_behaviour", "dreamview"),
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
    raw: bytes = b""


_REFUSED_OPCODES = {
    "H1771": {0x36: "zone_enable", 0x41: "power_on_behaviour", 0xA3: "gradual"},
    "H1AB2": {0x0E: "limit", 0xA3: "gradual"},
    "H705A": {0x0F: "configured_strings", 0x42: "refresh_ic", 0xA3: "gradual"},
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
