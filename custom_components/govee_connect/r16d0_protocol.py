"""R16D0 exact pact/grammar protocol (pure, no Home Assistant).

Evidence (investigation packet 2026-12-13, hashes verified against
``investigation-evidence/SHA256SUMS.json`` / ``INPUT-SHA256.json``):

* Brady-Woods ``govee-ble-local`` 1.8.0 generated row
  (``R16D0-exact-generated-spec.json``, sha256
  4d1a4d7413d0487612dce650359249a4ae706d4e9761a1c58c68464ddaf837b1;
  sdist sha256
  d93a6514fbc00a85b2464c10fbc4c01d6dc76da1373d10607db65b74d6889f59),
  cross-checked against 1.10.0
  (``R16D0-1.10.0-generated-spec.json`` / release comparison).
  MIT, Copyright (c) 2026 Brady Woods -- see NOTICE and
  LICENSE.brady-woods-MIT.  Support tier is ``app_traced``, not
  hardware-verified.
* The row: family ``straightfloorlamp``, goods type 69, admitted
  only at positively advertised pact (2, 1) (``pact_required``;
  the older APK also admits goods 69 at (1, 1) on a path this row
  does not serve, so an unknown or (1, 1) pact must be refused),
  no encryption, no account lock, 7 segments in 4-byte
  colour-group records (``num_per_group=4``), colour scheme
  ``h60a6`` (``f_15_01=kelvin_tint``, ``f_a3=gradual``), CCT
  2700-6500 K, brightness 1-100 %, AC status read of
  ``[color_group, gradual]``, AA01 power heartbeat, no connect
  writes, firmware device-info reads.  Catalogue ``ic=14`` is not
  the segment count; the whole-device mask is ``7F00``.
* Writer shapes from the same source's ``wire/build.py`` and the
  APK ``SubModeColorV2.java:367-420`` (subtype 15, operation 01,
  RGB, optional big-endian Kelvin/tint, then mask); AC burst
  reassembly from ``wire/reassemble.py`` (the app's
  ``AbsController4BleSingleSendMultiBack`` state machine).

Release choice: the complete 1.8.0 row is implemented.  1.10.0
adds session semantics this tree does not evidence/wire
(sync-time connect read, sleep/wake-with-colour forms, heartbeat
re-read, push_20 brightness); those are NOT mixed in and are
listed as not implemented in REPORT-BATCH1-INVESTIGATION.md.
The exact R16D0 scene catalogue is still missing, so scenes stay
gated off -- the H6076 catalogue is never borrowed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

__all__ = [
    "R16D0_MODEL",
    "R16D0_GOODS_TYPE",
    "R16D0_PACT",
    "R16D0_SEGMENT_COUNT",
    "R16D0_WHOLE_MASK",
    "R16D0_SEGMENTS_PER_GROUP",
    "R16D0_MIN_KELVIN",
    "R16D0_MAX_KELVIN",
    "R16D0_STATUS_TYPES",
    "r16d0_name_matches",
    "r16d0_pact_eligible",
    "build_r16d0_power",
    "build_r16d0_brightness",
    "build_r16d0_static_rgb",
    "build_r16d0_color_temp",
    "build_r16d0_segment_brightness",
    "build_r16d0_gradual",
    "build_r16d0_power_query",
    "build_r16d0_status_query",
    "is_r16d0_status_query",
    "R16D0Status",
    "R16D0StatusAssembler",
    "parse_r16d0_status_stream",
]

R16D0_MODEL = "R16D0"
R16D0_GOODS_TYPE = 69
R16D0_PACT = (2, 1)
R16D0_SEGMENT_COUNT = 7
R16D0_WHOLE_MASK = 0x7F
R16D0_SEGMENTS_PER_GROUP = 4
R16D0_MIN_KELVIN = 2700
R16D0_MAX_KELVIN = 6500
# AC status read types, in row order: color_group, gradual.
R16D0_STATUS_TYPES = (0xA5, 0xA3)

_FRAME_LEN = 20

# Bounded discovery identity: no exact advertised R16D0 name is
# evidenced, so only this tree's established Govee name forms with
# a bounded R16D0 token are eligible; a substring never claims it.
_NAME_RE = re.compile(
    r"^(?:GVH_R16D0|Govee_R16D0|ihoment_R16D0|Minger_R16D0|"
    r"GBK_R16D0|GVR16D0|R16D0)(?:_|$)",
    re.IGNORECASE,
)


def r16d0_name_matches(local_name: str | None) -> bool:
    """True only for a bounded R16D0 advertised-name form."""
    return bool(local_name) and _NAME_RE.match(local_name.strip()) is not None


def r16d0_pact_eligible(
    pact_type: int | None, pact_code: int | None
) -> bool:
    """The row serves positively advertised pact (2, 1) only."""
    return (pact_type, pact_code) == R16D0_PACT


def _frame(payload: bytes) -> bytes:
    body = bytes(payload).ljust(_FRAME_LEN - 1, b"\x00")
    checksum = 0
    for byte in body:
        checksum ^= byte
    return body + bytes([checksum])


def _check_mask(mask: int) -> int:
    if (
        isinstance(mask, bool)
        or not isinstance(mask, int)
        or mask == 0
        or mask & ~R16D0_WHOLE_MASK
    ):
        raise ValueError(
            f"R16D0 segment mask must be a non-empty subset of "
            f"0x{R16D0_WHOLE_MASK:02X}, got {mask!r}"
        )
    return mask


def _check_pct(name: str, pct: int) -> int:
    if isinstance(pct, bool) or not isinstance(pct, int) or not 1 <= pct <= 100:
        raise ValueError(f"{name} must be an integer in 1..100, got {pct!r}")
    return pct


def _check_rgb(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    if len(rgb) != 3 or any(
        isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 255
        for v in rgb
    ):
        raise ValueError(f"RGB must be three integers in 0..255, got {rgb!r}")
    return rgb


def build_r16d0_power(on: bool) -> bytes:
    """``33 01 <state>`` (family f_01=light)."""
    return _frame(bytes([0x33, 0x01, 0x01 if on else 0x00]))


def build_r16d0_brightness(pct: int) -> bytes:
    """``33 04 <pct>``; the row's brightness range is 1-100 %."""
    return _frame(bytes([0x33, 0x04, _check_pct("brightness", pct)]))


def build_r16d0_static_rgb(
    rgb: tuple[int, int, int], mask: int = R16D0_WHOLE_MASK
) -> bytes:
    """h60a6 static colour: ``33 05 15 01 R G B 00 00 000000 <mask LE>``.

    Whole-device red is the evidence reference prefix
    ``33051501FF000000000000007F00`` plus padding/XOR.
    """
    red, green, blue = _check_rgb(rgb)
    mask = _check_mask(mask)
    return _frame(
        bytes([0x33, 0x05, 0x15, 0x01, red, green, blue, 0, 0, 0, 0, 0,
               mask & 0xFF, mask >> 8])
    )


def build_r16d0_color_temp(
    kelvin: int,
    tint_rgb: tuple[int, int, int],
    mask: int = R16D0_WHOLE_MASK,
) -> bytes:
    """h60a6 kelvin_tint: white slot, Kelvin BE, tint, mask.

    ``33 05 15 01 FFFFFF <kelvin BE16> <tint RGB> <mask LE>`` --
    the row's default white type is ``rgb_white``.  Kelvin lands
    on the app's 100 K grid inside 2700-6500 K; ``tint_rgb`` is
    the shared companion-colour table value for that Kelvin.
    Segment colour temperature is not a row capability
    (``segment_color_temp=false``): callers must only build this
    for the whole device, which the profile gate enforces.
    """
    if (
        isinstance(kelvin, bool)
        or not isinstance(kelvin, int)
        or not R16D0_MIN_KELVIN <= kelvin <= R16D0_MAX_KELVIN
        or kelvin % 100
    ):
        raise ValueError(
            f"R16D0 Kelvin must be a 100 K step in "
            f"{R16D0_MIN_KELVIN}..{R16D0_MAX_KELVIN}, got {kelvin!r}"
        )
    tint = _check_rgb(tint_rgb)
    mask = _check_mask(mask)
    return _frame(
        bytes([0x33, 0x05, 0x15, 0x01, 0xFF, 0xFF, 0xFF])
        + kelvin.to_bytes(2, "big")
        + bytes(tint)
        + bytes([mask & 0xFF, mask >> 8])
    )


def build_r16d0_segment_brightness(
    pct: int, mask: int = R16D0_WHOLE_MASK
) -> bytes:
    """``33 05 15 02 <pct> <mask LE>``; pct range 1-100."""
    mask = _check_mask(mask)
    return _frame(
        bytes([0x33, 0x05, 0x15, 0x02,
               _check_pct("segment brightness", pct),
               mask & 0xFF, mask >> 8])
    )


def build_r16d0_gradual(on: bool) -> bytes:
    """``33 A3 <0/1>`` (f_a3=gradual)."""
    return _frame(bytes([0x33, 0xA3, 0x01 if on else 0x00]))


def build_r16d0_power_query() -> bytes:
    """AA01 power heartbeat/query."""
    return _frame(bytes([0xAA, 0x01]))


def build_r16d0_status_query() -> bytes:
    """AC status read: ``AC 03 02 A5 A3`` + padding/XOR."""
    return _frame(bytes([0xAC, 0x03, len(R16D0_STATUS_TYPES),
                         *R16D0_STATUS_TYPES]))


def is_r16d0_status_query(frame: bytes) -> bool:
    return bytes(frame) == build_r16d0_status_query()


@dataclass(frozen=True, slots=True)
class R16D0Status:
    """Observed fields from one complete AC status burst.

    Only fields the burst actually carried are set; missing
    power/brightness are never defaulted (the app library's
    success defaults are not copied into HA state).
    """

    is_on: bool | None = None
    brightness_pct: int | None = None
    segment_colors: tuple[tuple[int, int, int] | None, ...] = (
        None,) * R16D0_SEGMENT_COUNT
    segment_brightness: tuple[int | None, ...] = (
        None,) * R16D0_SEGMENT_COUNT
    gradual: bool | None = None
    # Raw 0x05 mode TLV value (gradual_14): kept whole; no colour
    # or Kelvin is invented from its unevidenced byte layout.
    mode_raw: bytes | None = None
    observed: frozenset[str] = frozenset()
    # Queue-A walk retention: unknown TLVs and any trailing
    # 1-2 bytes the app walker stops before, kept verbatim for
    # diagnostics instead of being silently dropped.  Their
    # semantics are not invented.
    unknown_tlvs: tuple[tuple[int, bytes], ...] = ()
    trailing: bytes = b""


def parse_r16d0_status_stream(buf: bytes) -> R16D0Status | None:
    """Parse the joined TLV stream; None fails the whole read.

    Walk: ``[tag][len][value]`` stepped by ``2 + len`` until fewer
    than three bytes remain.  A len byte >= 0x80, a value past the
    end, an empty power/brightness/gradual value, or an
    unplaceable/short colour group fails the whole read, as in
    the app.  An empty mode value is mode-unknown, rest applies.
    """
    is_on: bool | None = None
    brightness: int | None = None
    colors: list[tuple[int, int, int] | None] = [None] * R16D0_SEGMENT_COUNT
    seg_brightness: list[int | None] = [None] * R16D0_SEGMENT_COUNT
    gradual: bool | None = None
    mode_raw: bytes | None = None
    observed: set[str] = set()
    unknown_tlvs: list[tuple[int, bytes]] = []
    pos = 0
    while len(buf) - pos >= 3:
        tag, length = buf[pos], buf[pos + 1]
        if length >= 0x80 or pos + 2 + length > len(buf):
            return None
        value = bytes(buf[pos + 2:pos + 2 + length])
        pos += 2 + length
        if tag == 0x01:  # power: nonzero = on (status walker)
            if not value:
                return None
            is_on = value[0] != 0
            observed.add("power")
        elif tag == 0x04:  # brightness
            if not value or value[0] > 100:
                return None
            brightness = value[0]
            observed.add("brightness")
        elif tag == 0x05:  # mode (gradual_14): raw only
            if value:
                mode_raw = value
                observed.add("mode")
        elif tag == 0xA3:  # gradual: first value byte is the state
            if not value or value[0] not in (0, 1):
                return None
            gradual = bool(value[0])
            observed.add("gradual")
        elif tag == 0xA5:  # colour groups, 4-byte records
            if not value:
                return None
            group = value[0]
            start = (group - 1) * R16D0_SEGMENTS_PER_GROUP
            if group == 0 or start >= R16D0_SEGMENT_COUNT:
                return None
            expected = min(
                R16D0_SEGMENTS_PER_GROUP, R16D0_SEGMENT_COUNT - start
            )
            if len(value) < 1 + expected * 4:
                return None
            for k in range(expected):
                rec = value[1 + k * 4:1 + (k + 1) * 4]
                if rec[0] > 100:
                    return None
                seg_brightness[start + k] = rec[0]
                colors[start + k] = (rec[1], rec[2], rec[3])
            observed.add("segments")
        else:
            # Unknown tags are walked past, as the app's fallback
            # does, but retained verbatim (Queue-A).
            unknown_tlvs.append((tag, value))
    if not observed:
        return None
    return R16D0Status(
        is_on=is_on,
        brightness_pct=brightness,
        segment_colors=tuple(colors),
        segment_brightness=tuple(seg_brightness),
        gradual=gradual,
        mode_raw=mode_raw,
        observed=frozenset(observed),
        unknown_tlvs=tuple(unknown_tlvs),
        trailing=bytes(buf[pos:]),
    )


@dataclass(slots=True)
class R16D0StatusAssembler:
    """The app's AC burst assembly, frame by frame.

    First chunk (index 0x00): ``[AC 00 packets u16le lastLen cmd
    sub <12 data>]`` with cmd/sub matching the status request
    (3/0).  Later chunks carry 17 data bytes at offset 2; the last
    packet (index 0xFF, or ``packets - 1``) carries only
    ``lastLen`` of them.  A one-packet reply has no 0xFF chunk.
    Chunks are taken only in order; duplicates/early/late chunks
    are ignored and only a complete burst is decoded.  A first
    chunk whose lastLen does not fit fails the read at once.
    """

    _chunks: list[bytes] = field(default_factory=list)
    _total: int = -1
    _last_len: int = 0
    _next_index: int = 0
    failed: bool = False
    complete: bool = False

    def reset(self) -> None:
        self._chunks.clear()
        self._total = -1
        self._last_len = 0
        self._next_index = 0
        self.failed = False
        self.complete = False

    def feed(self, frame: bytes) -> R16D0Status | None:
        """Offer one notification; decoded status on completion."""
        frame = bytes(frame)
        if self.failed or self.complete:
            return None
        if len(frame) != _FRAME_LEN or frame[0] != 0xAC:
            return None
        checksum = 0
        for byte in frame:
            checksum ^= byte
        if checksum:
            return None
        index = frame[1]
        if self._next_index == 0:
            if index != 0:
                return None
            total = int.from_bytes(frame[2:4], "little")
            last_len = frame[4]
            fits = (
                1 <= total <= 256
                and (1 <= last_len <= 12 if total == 1
                     else 1 <= last_len <= 17)
            )
            if not fits:
                self.failed = True
                return None
            if frame[5] != 0x03 or frame[6] != 0x00:
                return None
            self._total = total
            self._last_len = last_len
            self._chunks.append(frame)
            if total == 1:
                self.complete = True
                return parse_r16d0_status_stream(frame[7:7 + last_len])
            self._next_index = 1
            return None
        if index == 0:
            return None
        last = self._next_index == self._total - 1
        if index == 0xFF:
            if not last:
                return None
        elif index != self._next_index:
            return None
        self._chunks.append(frame)
        if not last:
            self._next_index += 1
            return None
        self.complete = True
        buf = bytearray(self._chunks[0][7:19])
        for chunk in self._chunks[1:-1]:
            buf += chunk[2:19]
        buf += self._chunks[-1][2:2 + self._last_len]
        return parse_r16d0_status_stream(bytes(buf))
