"""APK-traced richer-light upload callers (investigation batch 3).

Provenance: uncle AI investigation packet 2026-12-13 (SHA256SUMS
verified 2937/2937 in this tree's report), Results MD sections
"Four richer light families" and the apk-evidence Java named below.
This is original Python implementing protocol facts; no proprietary
Java is copied.  Everything here is EXPERIMENTAL: an APK caller is
not hardware proof (hardware proof in this project remains H613E),
and profiles keep their speculative-grammar qualification for the
ordinary 0x33/AA routes.

Recovered callers implemented:

* H1771 (goods/effect code 957): ``H1771DiyParse.makeBleController``
  uploads ``toBytes()`` via ``MultiController`` command 0x58, then a
  supplied mode controller or the default DIY selector
  ``33 05 0A FE00``.  ``toBytes()`` is
  ``totalLE16 [mainLenLE16][main][subLenLE16][sub]`` with NO 0x50
  prefix; the stored/scene form parsed by ``parse()`` is
  ``0x50 + toBytes()``.  Sub-effect classes are typed below.
* H1AB2 (goods 388, registered to the H1AB1-named parser in
  ``H1AB1DiyConfig``; effect code 948): same MultiController 0x58 +
  supplied/default 0xFE selector.  The only concrete sub-effect in
  evidence is ``Pile`` (type 34): ``[34, speed, direction, flag,
  colourCount, RGB...]``; stored form is ``0x50 + body``.
* H705A (goods 125): ``DiyProtocolParseShare0x00`` (protocol code
  0x04) body ``[b, c, speed, rgbByteLen, RGB..., (dirByteLen,
  pairs...)]``; stored form prefixes a 0x00 share byte.
  ``DiyConfig.Companion.e`` chooses DiyControllerNoEventV0 vs
  V0Old by configured version: version 1 prepends 0xFE and uses a
  120 ms delay, otherwise V0.  Goods 125 is not in that version map
  in evidence, so the caller must state the configured version
  explicitly -- unknown version is refused, never guessed.
  Packetization is now traced in readable APK 7.6.21 classes10
  (review F5): V0Old -> ``MultipleDiyController`` (command 0x02)
  -> ``MultipleBleBytes.getMultipleWriteBytes`` ->
  ``MultipleControllerComm.makeWriteMultipleBytes``, i.e. the
  legacy A1 (``MULTIPLE_WRITE`` = -95) packetizer below; modern
  V0 -> ``MultipleDiyControllerV1`` (command 0x04) ->
  ``getMultipleWriteBytesV1``, i.e. the A3 multi-frame form.
  No default selector is added by the Share0x00 caller: a supplied
  selector is preserved, absence stays absence.
* H607C (goods 209/376): ``DiyGraffitiV2.g()`` painted body
  ``[subEffect, speed, baseBrightness, baseRGB, groupCount,
  (count, RGB, indices...)...]`` uploaded via
  DiyControllerNoEventV3, then ``ControllerMode`` DIY selector
  ``33 05 0A + diyCodeLE16``.  Packetization is the A3 form above
  with command 0x03, confirmed in APK 7.6.21 classes10:
  ``DiyControllerNoEventV3`` builds ``MultiDiyGraffitiControllerV2``
  (command 0x03) and calls ``getMultipleWriteBytesV1``.

Music: selectors are recovered for H1771
(``H1771MusicMode`` modes 4/174/52/72/81/73, selector
``33 05 13 mode sensitivity``) and H1AB2 (``MusicModeNewH1AB123``
plain and mode-3 / mode-4-6 extended selectors).  The generic
companion envelope (MultipleController4Music, V2 two-comm-byte
form) and 19 concrete effect serializers are now traced in
apk_traced_controllers (f175b9e supplement, review N2), but the
H1771/H1AB2 companion body codecs / effect-class selection are
still not in evidence, so companion upload for these two
grammars is refused here; a selector is built only when the caller states the
companion is already uploaded / selector-only is the caller's
evidenced branch.  H705A/H607C music, DreamView, configured-string
/ IC recalibration and H607C common-effect zone wrapping
(``H607cCommonDiyEffect`` action byte and ColorArray codec are not
in the packet) likewise stay refused, not invented.
"""

from __future__ import annotations

from dataclasses import dataclass

from .transport import fragment_a1_02, reassemble_a1_02

RGB = tuple[int, int, int]

QUALIFICATION = (
    "experimental: APK-traced upload caller (uncle investigation "
    "2026-12-13), not hardware-verified"
)

# A3 command byte per grammar, as evidenced above.
UPLOAD_COMMANDS = {"H1771": 0x58, "H1AB2": 0x58, "H705A": 0x04, "H607C": 0x03}
# Legacy A1 command byte per grammar (H705A V0Old only, review F5).
LEGACY_UPLOAD_COMMANDS = {"H705A": 0x02}
GOODS_TYPES = {"H1771": (957,), "H1AB2": (388,), "H705A": (125,), "H607C": (209, 376)}


def _byte(value: int, name: str) -> int:
    if type(value) is not int or not 0 <= value <= 0xFF:
        raise ValueError(f"{name} must be a byte 0..255")
    return value


def _rgb(value: RGB, name: str = "rgb") -> bytes:
    if not isinstance(value, tuple) or len(value) != 3:
        raise ValueError(f"{name} must be an RGB tuple")
    return bytes(_byte(channel, f"{name} channel") for channel in value)


def _colours(values, name: str, *, minimum: int = 1, maximum: int = 255) -> tuple[RGB, ...]:
    colours = tuple(values)
    if not minimum <= len(colours) <= maximum:
        raise ValueError(f"{name} must carry {minimum}..{maximum} colours")
    for colour in colours:
        _rgb(colour, name)
    return colours


def _frame(header: int, second: int, body: bytes) -> bytes:
    if len(body) > 17:
        raise ValueError("single-frame body exceeds 17 bytes")
    prefix = bytes((header, second)) + body + bytes(17 - len(body))
    checksum = 0
    for byte in prefix:
        checksum ^= byte
    return prefix + bytes((checksum,))


def _valid_frame(frame: bytes) -> bool:
    if not isinstance(frame, bytes) or len(frame) != 20:
        return False
    checksum = 0
    for byte in frame:
        checksum ^= byte
    return checksum == 0


# --- A3 multi-frame packetizer (MultipleControllerCommV1) -----------

def multi_v1_frames(payload: bytes, command: int) -> tuple[bytes, ...]:
    """Exact makeSendBytesV1(A3, command, payload) framing.

    First frame ``A3 00 01 <count> <command> <14 payload bytes>``,
    then 17-byte chunks indexed 1.., always ending with an 0xFF
    frame (carrying the last chunk, or empty for short payloads).
    """
    if not isinstance(payload, (bytes, bytearray)):
        raise ValueError("upload payload must be bytes")
    payload = bytes(payload)
    _byte(command, "upload command")
    chunks = [payload[14 + i:14 + i + 17]
              for i in range(0, max(0, len(payload) - 14), 17)]
    count = max(2, 1 + len(chunks))
    if count > 0xFF:
        raise ValueError("upload payload exceeds A3 frame-count byte")
    frames = [_frame(0xA3, 0, bytes((1, count, command)) + payload[:14])]
    if not chunks:
        frames.append(_frame(0xA3, 0xFF, b""))
    else:
        frames.extend(_frame(0xA3, i + 1, chunk)
                      for i, chunk in enumerate(chunks[:-1]))
        frames.append(_frame(0xA3, 0xFF, chunks[-1]))
    return tuple(frames)


def reassemble_multi_v1(frames, command: int) -> bytes:
    """Validate a complete multi_v1 sequence; return the payload.

    The final chunk is zero-padded on the wire, so the returned
    payload may carry trailing zero padding; callers validate the
    payload's own length fields (every codec below does).
    """
    frames = tuple(frames)
    if len(frames) < 2 or not all(_valid_frame(f) and f[0] == 0xA3 for f in frames):
        raise ValueError("not a complete A3 multi-frame upload")
    first = frames[0]
    if first[1] != 0 or first[2] != 1 or first[3] != len(frames) or first[4] != command:
        raise ValueError("A3 upload header does not match command/count")
    for index, frame in enumerate(frames[1:], 1):
        expected = 0xFF if index == len(frames) - 1 else index
        if frame[1] != expected:
            raise ValueError("A3 upload frame index out of sequence")
    return first[5:19] + b"".join(f[2:19] for f in frames[1:])


# --- A1 legacy packetizer (MultipleControllerComm) ------------------

def multi_legacy_frames(payload: bytes) -> tuple[bytes, ...]:
    """Exact makeWriteMultipleBytes framing for MultipleDiyController.

    APK 7.6.21: proType ``MULTIPLE_WRITE`` (-95 = 0xA1), command
    0x02 (``MultipleDiyController.getCommandType``), ``p()`` = 0
    (``AbsMultipleController`` default, not overridden).  Wire form:
    start ``A1 02 00 <packs> 00`` zero-padded, then ``packs`` data
    frames ``A1 02 <pos 1..packs> <16 payload bytes>`` (last chunk
    zero-padded), then a separate end frame ``A1 02 FF`` padded;
    every frame is 20 bytes with an XOR checksum last.  ``packs``
    counts data frames only: ceil(len/16), so 16 bytes is 1 pack
    and 17 bytes is 2.  This is byte-identical to this repo's
    existing A1 command-02 transport framing, reused here rather
    than duplicated.  Two refusals where the APK would emit an
    ambiguous/degenerate sequence and no evidenced caller goes:
    empty payload (APK packs=0) and >254 packs (position 0xFF
    would collide with the end marker); the H705A payload is
    always non-empty and far below that bound.
    """
    if not isinstance(payload, (bytes, bytearray)):
        raise ValueError("upload payload must be bytes")
    payload = bytes(payload)
    if not payload:
        raise ValueError("legacy A1 upload payload must be non-empty")
    if len(payload) > 254 * 16:
        raise ValueError("legacy A1 upload exceeds 254 data frames")
    return tuple(fragment_a1_02(payload))


def reassemble_multi_legacy(frames) -> bytes:
    """Validate a complete legacy A1 sequence; return padded payload."""
    return reassemble_a1_02(tuple(frames))


@dataclass(frozen=True)
class UploadTransaction:
    """One upload-then-select caller transaction, in wire order."""

    grammar: str
    command: int
    payload: bytes
    frames: tuple[bytes, ...]
    selector: bytes | None
    delay_ms: int = 0
    qualification: str = QUALIFICATION

    @property
    def packets(self) -> tuple[bytes, ...]:
        return self.frames + ((self.selector,) if self.selector else ())


def _check_goods(grammar: str, goods_type: int) -> None:
    if goods_type not in GOODS_TYPES[grammar]:
        raise ValueError(
            f"{grammar} upload caller is evidenced only for goods "
            f"{GOODS_TYPES[grammar]}, not {goods_type!r}")


def build_diy_selector(code: int) -> bytes:
    """``33 05 0A + codeLE16`` zero-padded (ControllerMode ext bytes)."""
    if type(code) is not int or not 0 <= code <= 0xFFFF:
        raise ValueError("DIY code must fit in a little-endian u16")
    return _frame(0x33, 0x05, bytes((0x0A,)) + code.to_bytes(2, "little"))


def _supplied_selector(selector: bytes | None, *, default_code: int | None) -> bytes | None:
    """Preserve a caller-supplied mode controller exactly, or default.

    A supplied selector must be an exact DIY selector frame; anything
    else is refused rather than reinterpreted.
    """
    if selector is None:
        return build_diy_selector(default_code) if default_code is not None else None
    if (not _valid_frame(selector) or selector[:3] != b"\x33\x05\x0a"
            or any(selector[5:19])):
        raise ValueError("supplied selector is not an exact DIY selector frame")
    return selector


# --- H1771 ------------------------------------------------------------

@dataclass(frozen=True)
class H1771SubEffect:
    """One typed H1771 sub-effect (main kinds 1-4, sub kinds below)."""

    kind: int
    speed: int = 50
    colours: tuple[RGB, ...] = ()
    extra: tuple[int, ...] = ()
    background: RGB | None = None
    kelvin: int | None = None
    brightness: int | None = None


_H1771_MAIN_KINDS = {1, 2, 3, 4}
_H1771_SUB_KINDS = {1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 15}


def _h1771_payload(effect: H1771SubEffect, *, main: bool) -> bytes:
    kind = _byte(effect.kind, "H1771 effect kind")
    speed = _byte(effect.speed, "H1771 speed")
    if main and kind == 1 or not main and kind == 15:
        # ColorTem: speed, brightness byte, Kelvin LE16; no colour list.
        if effect.colours or effect.extra or effect.background is not None:
            raise ValueError("H1771 colour-temperature effect carries no colours/extra")
        if effect.brightness is None or effect.kelvin is None:
            raise ValueError("H1771 colour-temperature effect needs brightness and Kelvin")
        if type(effect.kelvin) is not int or not 0 <= effect.kelvin <= 0xFFFF:
            raise ValueError("H1771 Kelvin must fit in a little-endian u16")
        return (bytes((speed, _byte(effect.brightness, "H1771 brightness")))
                + effect.kelvin.to_bytes(2, "little"))
    if effect.kelvin is not None or effect.brightness is not None:
        raise ValueError("H1771 Kelvin/brightness belong only to colour-temperature")
    colours = _colours(effect.colours, "H1771 colours")
    body = bytes((speed,))
    if main:
        if kind not in (2, 3, 4) or effect.extra or effect.background is not None:
            raise ValueError("H1771 main speed-colour effect takes no extra/background")
    elif kind in (1, 2, 3, 4, 5):  # Common: one extra byte
        if len(effect.extra) != 1 or effect.background is not None:
            raise ValueError("H1771 common sub-effect needs exactly one extra byte")
        body += bytes((_byte(effect.extra[0], "H1771 common extra"),))
    elif kind in (7, 10, 11):  # Streamer / DuiJi / Breathe: two extra bytes
        if len(effect.extra) != 2 or effect.background is not None:
            raise ValueError("H1771 streamer/duiji/breathe needs two extra bytes")
        body += bytes(_byte(v, "H1771 extra") for v in effect.extra)
    elif kind == 8:  # BgColor: background RGB
        if effect.extra or effect.background is None:
            raise ValueError("H1771 background sub-effect needs a background colour")
        body += _rgb(effect.background, "H1771 background")
    elif kind in (6, 13, 14):  # SpeedColor
        if effect.extra or effect.background is not None:
            raise ValueError("H1771 speed-colour sub-effect takes no extra/background")
    else:
        raise ValueError(f"unknown H1771 sub-effect kind {kind}")
    return body + bytes((len(colours),)) + b"".join(_rgb(c) for c in colours)


def _parse_h1771_payload(kind: int, payload: bytes, *, main: bool) -> H1771SubEffect:
    if not payload:
        raise ValueError("H1771 effect payload is empty")
    speed = payload[0]
    if main and kind == 1 or not main and kind == 15:
        if len(payload) != 4:
            raise ValueError("H1771 colour-temperature payload must be 4 bytes")
        return H1771SubEffect(kind, speed, brightness=payload[1],
                              kelvin=int.from_bytes(payload[2:4], "little"))
    at = 1
    extra: tuple[int, ...] = ()
    background = None
    if main:
        pass
    elif kind in (1, 2, 3, 4, 5):
        extra, at = (payload[1],), 2
    elif kind in (7, 10, 11):
        extra, at = (payload[1], payload[2]), 3
    elif kind == 8:
        background, at = tuple(payload[1:4]), 4  # type: ignore[assignment]
    elif kind in (6, 13, 14):
        pass
    else:
        raise ValueError(f"unknown H1771 sub-effect kind {kind}")
    if at >= len(payload):
        raise ValueError("H1771 colour count absent")
    count = payload[at]
    raw = payload[at + 1:]
    if count < 1 or len(raw) != 3 * count:
        raise ValueError("H1771 colour list does not match its count")
    colours = tuple(tuple(raw[i:i + 3]) for i in range(0, len(raw), 3))  # type: ignore[misc]
    return H1771SubEffect(kind, speed, colours, extra, background)


@dataclass(frozen=True)
class H1771Effect:
    """Main record is derived from the sub-effect, exactly as k() does."""

    sub: H1771SubEffect | None


def h1771_effect_bytes(effect: H1771Effect) -> bytes:
    """toBytes(): totalLE16 [mainLen][main][subLen][sub], no 0x50."""
    if effect.sub is None:
        main = sub = b""
    else:
        if effect.sub.kind not in _H1771_SUB_KINDS:
            raise ValueError(f"unknown H1771 sub-effect kind {effect.sub.kind}")
        sub = bytes((1, effect.sub.kind)) + _h1771_payload(effect.sub, main=False)
        if effect.sub.kind == 15:
            main = bytes((1, 1)) + _h1771_payload(effect.sub, main=False)
        else:
            colours = _colours(effect.sub.colours, "H1771 colours")
            main = (bytes((1, 4, _byte(effect.sub.speed, "H1771 speed"), len(colours)))
                    + b"".join(_rgb(c) for c in colours))
    body = (len(main).to_bytes(2, "little") + main
            + len(sub).to_bytes(2, "little") + sub)
    return len(body).to_bytes(2, "little") + body


def parse_h1771_effect_bytes(data: bytes, *, stored: bool) -> H1771Effect:
    """Parse toBytes() (stored=False) or the 0x50 stored form."""
    if stored:
        if not data or data[0] != 0x50:
            raise ValueError("H1771 stored effect must start with 0x50")
        data = data[1:]
    if len(data) < 6 or int.from_bytes(data[:2], "little") != len(data) - 2:
        raise ValueError("H1771 effect total length mismatch")
    main_len = int.from_bytes(data[2:4], "little")
    at = 4 + main_len
    if at + 2 > len(data):
        raise ValueError("H1771 main record out of bounds")
    main, sub_len = data[4:at], int.from_bytes(data[at:at + 2], "little")
    sub = data[at + 2:]
    if len(sub) != sub_len:
        raise ValueError("H1771 sub record length mismatch")
    if not main and not sub:
        return H1771Effect(None)
    if len(main) < 2 or main[0] != 1 or main[1] not in _H1771_MAIN_KINDS:
        raise ValueError("H1771 main record header invalid")
    _parse_h1771_payload(main[1], main[2:], main=True)  # validate
    if len(sub) < 2 or sub[0] != 1 or sub[1] not in _H1771_SUB_KINDS:
        raise ValueError("H1771 sub record header invalid")
    parsed_sub = _parse_h1771_payload(sub[1], sub[2:], main=False)
    effect = H1771Effect(parsed_sub)
    if h1771_effect_bytes(effect) != data:
        raise ValueError("H1771 main record is not the derived main record")
    return effect


def build_h1771_upload(effect: H1771Effect, *, goods_type: int,
                       selector: bytes | None = None) -> UploadTransaction:
    _check_goods("H1771", goods_type)
    payload = h1771_effect_bytes(effect)
    return UploadTransaction("H1771", 0x58, payload,
                             multi_v1_frames(payload, 0x58),
                             _supplied_selector(selector, default_code=254))


def build_h1771_scene_upload(stored: bytes, *, goods_type: int,
                             selector: bytes | None = None) -> UploadTransaction:
    """Stored/scene 0x50 form -> the same upload caller (no 0x50 sent)."""
    return build_h1771_upload(parse_h1771_effect_bytes(stored, stored=True),
                              goods_type=goods_type, selector=selector)


# --- H1AB2 --------------------------------------------------------------

@dataclass(frozen=True)
class H1AB2PileEffect:
    speed: int = 50
    direction: int = 1
    flag: bool = False
    colours: tuple[RGB, ...] = ()


def h1ab2_effect_bytes(effect: H1AB2PileEffect) -> bytes:
    if type(effect.flag) is not bool:
        raise ValueError("H1AB2 Pile flag must be a boolean")
    colours = _colours(effect.colours, "H1AB2 colours", maximum=8)
    return (bytes((34, _byte(effect.speed, "H1AB2 speed"),
                   _byte(effect.direction, "H1AB2 direction"),
                   1 if effect.flag else 0, len(colours)))
            + b"".join(_rgb(c) for c in colours))


def parse_h1ab2_effect_bytes(data: bytes, *, stored: bool) -> H1AB2PileEffect:
    if stored:
        if not data or data[0] != 0x50:
            raise ValueError("H1AB2 stored effect must start with 0x50")
        data = data[1:]
    if len(data) < 5 or data[0] != 34:
        raise ValueError("H1AB2 effect must be the type-34 Pile record")
    count = data[4]
    if not 1 <= count <= 8 or len(data) != 5 + 3 * count:
        raise ValueError("H1AB2 colour list does not match its count")
    if data[3] not in (0, 1):
        raise ValueError("H1AB2 Pile flag must be 0 or 1")
    colours = tuple(tuple(data[5 + 3 * i:8 + 3 * i]) for i in range(count))  # type: ignore[misc]
    return H1AB2PileEffect(data[1], data[2], bool(data[3]), colours)


def build_h1ab2_upload(effect: H1AB2PileEffect, *, goods_type: int,
                       selector: bytes | None = None) -> UploadTransaction:
    _check_goods("H1AB2", goods_type)
    payload = h1ab2_effect_bytes(effect)
    return UploadTransaction("H1AB2", 0x58, payload,
                             multi_v1_frames(payload, 0x58),
                             _supplied_selector(selector, default_code=254))


def build_h1ab2_scene_upload(stored: bytes, *, goods_type: int,
                             selector: bytes | None = None) -> UploadTransaction:
    return build_h1ab2_upload(parse_h1ab2_effect_bytes(stored, stored=True),
                              goods_type=goods_type, selector=selector)


# --- H705A Share0x00 ----------------------------------------------------

@dataclass(frozen=True)
class H705AShareEffect:
    param_b: int
    param_c: int
    speed: int = 50
    colours: tuple[RGB, ...] = ()
    direction_pairs: tuple[tuple[int, int], ...] = ()


def h705a_share_bytes(effect: H705AShareEffect) -> bytes:
    colours = _colours(effect.colours, "H705A colours", maximum=8)
    if type(effect.speed) is not int or not 0 <= effect.speed <= 100:
        raise ValueError("H705A speed must be 0..100")
    pairs = tuple(effect.direction_pairs)
    if pairs and effect.param_b != 0xFF:
        raise ValueError("H705A direction pairs require param_b 0xFF")
    if effect.param_b == 0xFF and not pairs:
        raise ValueError("H705A param_b 0xFF requires direction pairs")
    body = (bytes((_byte(effect.param_b, "H705A param_b"),
                   _byte(effect.param_c, "H705A param_c"), effect.speed,
                   3 * len(colours)))
            + b"".join(_rgb(c) for c in colours))
    if pairs:
        flat = bytes(_byte(v, "H705A direction pair") for pair in pairs for v in pair)
        if len(pairs) > 127:
            raise ValueError("H705A direction pair length exceeds a byte")
        body += bytes((len(flat),)) + flat
    return body


def parse_h705a_share_bytes(data: bytes, *, stored: bool) -> H705AShareEffect:
    if stored:
        if not data or data[0] != 0x00:
            raise ValueError("H705A stored Share0x00 effect must start with 0x00")
        data = data[1:]
    if len(data) < 4:
        raise ValueError("H705A Share0x00 body too short")
    rgb_len = data[3]
    if rgb_len == 0 or rgb_len % 3 or rgb_len // 3 > 8 or len(data) < 4 + rgb_len:
        raise ValueError("H705A RGB length invalid")
    colours = tuple(tuple(data[4 + 3 * i:7 + 3 * i])  # type: ignore[misc]
                    for i in range(rgb_len // 3))
    rest = data[4 + rgb_len:]
    pairs: tuple[tuple[int, int], ...] = ()
    if data[0] == 0xFF:
        if not rest or rest[0] == 0 or rest[0] % 2 or len(rest) != 1 + rest[0]:
            raise ValueError("H705A direction pairs do not match their length")
        pairs = tuple((rest[1 + 2 * i], rest[2 + 2 * i])
                      for i in range(rest[0] // 2))
    elif rest:
        raise ValueError("H705A Share0x00 trailing bytes")
    effect = H705AShareEffect(data[0], data[1], data[2], colours, pairs)
    h705a_share_bytes(effect)  # speed/colour validation
    return effect


def build_h705a_upload(effect: H705AShareEffect, *, goods_type: int,
                       configured_version: int | None,
                       selector: bytes | None = None) -> UploadTransaction:
    """Version 1 = V0Old (0xFE, 120 ms, A1 cmd 0x02); else V0 (A3 cmd 0x04).

    ``configured_version`` must be stated: goods 125 has no entry in
    the evidenced version map, so an unknown version is refused
    rather than silently choosing a branch.
    """
    _check_goods("H705A", goods_type)
    if type(configured_version) is not int:
        raise ValueError("H705A configured version must be stated explicitly")
    payload = h705a_share_bytes(effect)
    selector_frame = _supplied_selector(selector, default_code=None)
    if configured_version == 1:
        # V0Old: 0xFE prefix, 120 ms, legacy A1 command-0x02
        # packetizer (review F5) -- not the A3/V1 form.
        payload = b"\xfe" + payload
        return UploadTransaction("H705A", LEGACY_UPLOAD_COMMANDS["H705A"],
                                 payload, multi_legacy_frames(payload),
                                 selector_frame, delay_ms=120)
    # Modern V0: A3 command 0x04 (MultipleDiyControllerV1).
    return UploadTransaction("H705A", 0x04, payload,
                             multi_v1_frames(payload, 0x04),
                             selector_frame)


def build_h705a_scene_upload(stored: bytes, *, goods_type: int,
                             configured_version: int | None,
                             selector: bytes | None = None) -> UploadTransaction:
    return build_h705a_upload(parse_h705a_share_bytes(stored, stored=True),
                              goods_type=goods_type,
                              configured_version=configured_version,
                              selector=selector)


# --- H607C graffiti -------------------------------------------------------

@dataclass(frozen=True)
class H607CGraffitiEffect:
    diy_code: int
    ic_num: int
    sub_effect: int
    speed: int
    base_brightness: int
    base_colour: RGB
    groups: tuple[tuple[RGB, tuple[int, ...]], ...] = ()


def h607c_graffiti_bytes(effect: H607CGraffitiEffect) -> bytes:
    if type(effect.diy_code) is not int or not 1 <= effect.diy_code <= 0xFFFF:
        raise ValueError("H607C DIY code must be 1..65535 (validity check)")
    if type(effect.ic_num) is not int or not 1 <= effect.ic_num <= 174:
        raise ValueError("H607C IC count must be 1..174 (pole 144 + base 30)")
    groups = tuple(effect.groups)
    if len(groups) > 0xFF:
        raise ValueError("H607C graffiti group count exceeds a byte")
    seen: set[int] = set()
    body = (bytes((_byte(effect.sub_effect, "H607C sub-effect"),
                   _byte(effect.speed, "H607C speed"),
                   _byte(effect.base_brightness, "H607C base brightness")))
            + _rgb(effect.base_colour, "H607C base colour")
            + bytes((len(groups),)))
    for colour, indices in groups:
        indices = tuple(indices)
        if not 1 <= len(indices) <= 0xFF:
            raise ValueError("H607C graffiti group must carry 1..255 indices")
        for index in indices:
            if type(index) is not int or not 0 <= index < effect.ic_num:
                raise ValueError("H607C graffiti index outside IC count")
            if index in seen:
                raise ValueError("H607C graffiti index painted twice")
            seen.add(index)
        body += bytes((len(indices),)) + _rgb(colour, "H607C group colour") + bytes(indices)
    return body


def parse_h607c_graffiti_bytes(data: bytes, *, diy_code: int,
                               ic_num: int) -> H607CGraffitiEffect:
    if len(data) < 7:
        raise ValueError("H607C graffiti body too short")
    at, groups = 7, []
    for _ in range(data[6]):
        if at + 4 > len(data):
            raise ValueError("H607C graffiti group truncated")
        count = data[at]
        colour = tuple(data[at + 1:at + 4])
        indices = tuple(data[at + 4:at + 4 + count])
        if count < 1 or len(indices) != count:
            raise ValueError("H607C graffiti indices truncated")
        groups.append((colour, indices))  # type: ignore[arg-type]
        at += 4 + count
    if at != len(data):
        raise ValueError("H607C graffiti trailing bytes")
    effect = H607CGraffitiEffect(diy_code, ic_num, data[0], data[1], data[2],
                                 tuple(data[3:6]), tuple(groups))  # type: ignore[arg-type]
    h607c_graffiti_bytes(effect)
    return effect


def build_h607c_upload(effect: H607CGraffitiEffect, *, goods_type: int,
                       selector: bytes | None = None) -> UploadTransaction:
    _check_goods("H607C", goods_type)
    payload = h607c_graffiti_bytes(effect)
    return UploadTransaction(
        "H607C", 0x03, payload, multi_v1_frames(payload, 0x03),
        _supplied_selector(selector, default_code=effect.diy_code))


# --- Music selectors (companion upload refused) ---------------------------

H1771_MUSIC_MODES = frozenset({4, 174, 52, 72, 81, 73})
H1AB2_MUSIC_MODES = frozenset({3, 4, 5, 6, 7, 48, 49, 50, 51, 53, 55,
                               81, 132, 133, 146, 163})


def _music_selector(ext: bytes) -> bytes:
    return _frame(0x33, 0x05, ext)


def build_music_selector(grammar: str, mode: int, sensitivity: int, *,
                         companion_state: str,
                         sub_effects: tuple[int, ...] = (),
                         fixed_colour: RGB | None = None) -> bytes:
    """Evidenced music selector only; companion upload is refused.

    ``companion_state`` must be ``"already_uploaded"`` (the caller's
    selector-only branch); anything else would need the H1771/H1AB2
    companion body codec, which is not in evidence (the generic
    MultipleController4Music envelope alone does not supply it).
    """
    if companion_state != "already_uploaded":
        raise ValueError(
            "H1771/H1AB2 music companion body codec is not evidenced; "
            "refusing to invent it")
    _byte(sensitivity, "music sensitivity")
    if grammar == "H1771":
        if mode not in H1771_MUSIC_MODES:
            raise ValueError(f"H1771 music mode {mode} is not evidenced")
        if sub_effects or fixed_colour is not None:
            raise ValueError("H1771 music selector carries no extra fields")
        return _music_selector(bytes((0x13, mode, sensitivity)))
    if grammar == "H1AB2":
        if mode not in H1AB2_MUSIC_MODES:
            raise ValueError(f"H1AB2 music mode {mode} is not evidenced")
        if mode == 3:
            if len(sub_effects) != 2:
                raise ValueError("H1AB2 music mode 3 needs two sub-effect bytes")
            ext = bytes((0x13, mode, sensitivity,
                         _byte(sub_effects[0], "sub-effect"),
                         _byte(sub_effects[1], "sub-effect")))
            if sub_effects[1] != 0:
                if fixed_colour is None:
                    raise ValueError("H1AB2 music mode 3 fixed colour required")
                ext += _rgb(fixed_colour, "music fixed colour")
            elif fixed_colour is not None:
                raise ValueError("H1AB2 music mode 3 colour only when flag set")
            return _music_selector(ext)
        if mode in (4, 5, 6):
            if len(sub_effects) != 1:
                raise ValueError("H1AB2 music modes 4-6 need one sub-effect byte")
            ext = bytes((0x13, mode, sensitivity, 0,
                         _byte(sub_effects[0], "sub-effect")))
            if sub_effects[0] != 0:
                if fixed_colour is None:
                    raise ValueError("H1AB2 music fixed colour required")
                ext += _rgb(fixed_colour, "music fixed colour")
            elif fixed_colour is not None:
                raise ValueError("H1AB2 music colour only when flag set")
            return _music_selector(ext)
        if sub_effects or fixed_colour is not None:
            raise ValueError("H1AB2 plain music selector carries no extra fields")
        return _music_selector(bytes((0x13, mode, sensitivity)))
    raise ValueError(f"{grammar} music selector is not evidenced; refusing")


def is_evidenced_music_selector(grammar: str, frame: bytes) -> bool:
    """Gate helper: exact evidenced music selector shape for a grammar."""
    if not _valid_frame(frame) or frame[:3] != b"\x33\x05\x13":
        return False
    mode, sensitivity = frame[3], frame[4]
    try:
        if grammar == "H1771":
            return (mode in H1771_MUSIC_MODES and not any(frame[5:19]))
        if grammar != "H1AB2" or mode not in H1AB2_MUSIC_MODES:
            return False
        if mode == 3:
            return not any(frame[7:19]) if frame[6] == 0 else not any(frame[10:19])
        if mode in (4, 5, 6):
            if frame[5] != 0:
                return False
            return not any(frame[7:19]) if frame[6] == 0 else not any(frame[10:19])
        return not any(frame[5:19])
    except Exception:
        return False


def is_evidenced_upload_frame(grammar: str, frame: bytes) -> bool:
    """Gate helper for one frame of an evidenced upload sequence.

    A3 (all grammars): the start frame must name the grammar's
    command and a plausible count; continuation/terminal frames
    are shape-checked only.  Legacy A1 (H705A V0Old only, review
    F5): ``A1 02`` with start ``00 <packs>=1.. 00`` + zero pad,
    data positions 1..254, or the separate ``FF`` end frame with
    zero pad.  Sequence completeness is validated by
    reassemble_multi_v1 / reassemble_multi_legacy at transaction
    build time, as with this repo's other uploads.
    """
    if grammar not in UPLOAD_COMMANDS or not _valid_frame(frame):
        return False
    if frame[0] == 0xA1:
        if grammar not in LEGACY_UPLOAD_COMMANDS:
            return False
        if frame[1] != LEGACY_UPLOAD_COMMANDS[grammar]:
            return False
        if frame[2] == 0:  # start: packs byte, p()=0, zero pad
            return frame[3] >= 1 and not any(frame[4:19])
        if frame[2] == 0xFF:  # separate end frame, zero pad
            return not any(frame[3:19])
        return True  # data position 1..254
    if frame[0] != 0xA3:
        return False
    if frame[1] == 0:
        return (frame[2] == 1 and frame[3] >= 2
                and frame[4] == UPLOAD_COMMANDS[grammar])
    return True
