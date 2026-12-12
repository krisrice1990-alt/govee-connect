"""Pure LAN ``ptReal`` frame builders/parsers.

Wire format (docs/GOVEE_LAN.md, govee-local-api ``message.py``, and the
APK's IoT ``CmdPtReal`` classes, e.g.
``com.govee.base2light.iot.common.CmdPtReal``): a UDP JSON envelope
``{"msg": {"cmd": "ptReal", "data": {"command": [<base64>, ...]}}}``
where each entry is one 20-byte BLE-style frame, base64-encoded.  The
APK only ever puts base64 on the wire (hex appears in its logs);
govee-local-api's ``HexMessage`` is an input convenience that decodes a
hex string to bytes and then base64-encodes it like everything else --
there is no raw-hex wire variant in this evidence, and none is invented
here.  ``encode_hex_command`` mirrors that input-side variant exactly
(no checksum appended).

Frame families implemented, each with an exact layout in evidence:

* segment colour -- ``33 05 15 01 R G B 00*5 mask_lo mask_hi 00*5 xor``
  (govee-local-api ``SegmentColorMessages`` + ``SEGMENT_CODES`` 15-bit
  mask; the integration's existing ``lan_protocol`` writer).  Segment
  counts in govee-local-api SUPPORTED_DEVICES (272 models) top out at
  15, so the 15-bit mask covers every listed LAN model; no wider
  segment layout is proven for LAN and none is guessed.
* firmware scene -- ``33 05 04 code_lo code_hi 00*14 xor``
  (``SceneMessages`` / ``SceneCodeMessage`` with no parameter blob).
* library scene with parameters -- ``0xA3`` parameter frames followed
  by the activation frame (``SceneCodeMessage``, vector-checked against
  govee2mqtt in its tests).  An empty parameter blob is a single
  activation frame; ``lan_govee_helper`` builds its scene commands
  through this module, so parameter-less scenes are kept, not dropped.
* legacy music -- ``33 05 13 mode sensitivity [style has_colour R G B]
  00... xor`` (docs/GOVEE_BLE.md music frame; the legacy selector shape
  in the integration's generated-protocol adapter).  Which models accept
  it over LAN is a capability question this module does not decide:
  govee-local-api exposes no music call, so callers must gate on their
  own per-model evidence.
* status reply -- ``{"msg": {"cmd": "status", "data": {"pt": <base64>}}}``
  (govee-local-api ``StatusResponse``), parsed back to a frame.

No Home Assistant imports, no sockets, no hardware claim.
"""

from __future__ import annotations

import base64
import binascii
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
import json

__all__ = [
    "FRAME_SIZE",
    "xor_checksum",
    "seal_frame",
    "frame_checksum_valid",
    "encode_commands",
    "decode_commands",
    "encode_hex_command",
    "build_ptreal_envelope",
    "parse_ptreal_envelope",
    "segment_mask_frame",
    "build_segment_frames",
    "parse_segment_frame",
    "SegmentFrame",
    "scene_frame",
    "scene_code_frames",
    "parse_scene_frame",
    "SceneFrame",
    "SceneParamReassembler",
    "music_frame",
    "parse_music_frame",
    "MusicFrame",
    "classify_frame",
    "parse_status_reply",
]

FRAME_SIZE = 20
_PAYLOAD_SIZE = FRAME_SIZE - 1  # last byte is the XOR checksum
_MAX_SEGMENTS = 15


def xor_checksum(frame: bytes) -> int:
    checksum = 0
    for byte in frame:
        checksum ^= byte
    return checksum


def seal_frame(payload: bytes) -> bytes:
    """Pad a <=19-byte payload to 19 bytes and append the XOR checksum."""
    if len(payload) > _PAYLOAD_SIZE:
        raise ValueError(f"ptReal payload is {len(payload)} bytes, max {_PAYLOAD_SIZE}")
    body = bytes(payload).ljust(_PAYLOAD_SIZE, b"\x00")
    return body + bytes((xor_checksum(body),))


def frame_checksum_valid(frame: bytes) -> bool:
    return len(frame) == FRAME_SIZE and xor_checksum(frame[:_PAYLOAD_SIZE]) == frame[-1]


# ---------------------------------------------------------------------------
# Command list encoding (base64 on the wire; hex only as an input form)
# ---------------------------------------------------------------------------


def encode_commands(frames: Iterable[bytes]) -> list[str]:
    """Base64-encode frames exactly as PtRealMessage/CmdPtReal do.

    Frames are encoded as given: callers pass sealed 20-byte frames
    (``do_checksum=False`` in the integration's LAN coordinator), or use
    :func:`seal_frame` first.  Nothing is appended here.
    """
    return [base64.b64encode(bytes(frame)).decode("ascii") for frame in frames]


def decode_commands(commands: Iterable[str]) -> list[bytes]:
    """Decode a ptReal command list, rejecting non-base64 entries."""
    frames: list[bytes] = []
    for command in commands:
        try:
            frames.append(base64.b64decode(command, validate=True))
        except (binascii.Error, ValueError) as err:
            raise ValueError(f"ptReal command is not valid base64: {command!r}") from err
    return frames


def encode_hex_command(hex_command: str) -> str:
    """govee-local-api HexMessage: hex string -> bytes -> base64, no checksum."""
    try:
        raw = bytes.fromhex(hex_command)
    except ValueError as err:
        raise ValueError(f"not a hex command: {hex_command!r}") from err
    return base64.b64encode(raw).decode("ascii")


def build_ptreal_envelope(frames: Iterable[bytes]) -> bytes:
    """The full UDP datagram body for a ptReal command list."""
    envelope = {"msg": {"cmd": "ptReal", "data": {"command": encode_commands(frames)}}}
    return json.dumps(envelope, separators=(",", ":")).encode("utf-8")


def parse_ptreal_envelope(datagram: bytes | str | Mapping) -> list[bytes] | None:
    """Frames from a ptReal envelope, or None if it is not one."""
    try:
        parsed = json.loads(datagram) if isinstance(datagram, (bytes, str)) else datagram
        inner = parsed["msg"]
        if inner["cmd"] != "ptReal":
            return None
        return decode_commands(inner["data"]["command"])
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


# ---------------------------------------------------------------------------
# Segment colour
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SegmentFrame:
    color: tuple[int, int, int]
    segment_mask: int

    @property
    def segments(self) -> tuple[int, ...]:
        """Zero-based segment indexes set in the mask."""
        return tuple(i for i in range(_MAX_SEGMENTS) if self.segment_mask & (1 << i))


def _check_color(color: tuple[int, int, int]) -> tuple[int, int, int]:
    if len(color) != 3 or any(not 0 <= channel <= 255 for channel in color):
        raise ValueError(f"colour channels must be 0-255: {color!r}")
    return tuple(color)  # type: ignore[return-value]


def segment_mask_frame(color: tuple[int, int, int], segment_mask: int) -> bytes:
    """One segment-colour frame painting every segment in the 15-bit mask."""
    red, green, blue = _check_color(color)
    if not 0 < segment_mask <= 0x7FFF:
        raise ValueError("segment mask must set at least one of 15 segments")
    payload = (
        bytes((0x33, 0x05, 0x15, 0x01, red, green, blue))
        + bytes(5)
        + segment_mask.to_bytes(2, "little")
    )
    return seal_frame(payload)


def build_segment_frames(
    colors: Mapping[int, tuple[int, int, int]], segment_count: int
) -> list[bytes]:
    """Group per-segment colours into one frame per distinct colour."""
    if not 1 <= segment_count <= _MAX_SEGMENTS:
        raise ValueError(f"segment count must be 1-{_MAX_SEGMENTS}: {segment_count}")
    masks: dict[tuple[int, int, int], int] = {}
    for index, color in colors.items():
        if not 0 <= index < segment_count:
            raise ValueError(f"segment {index + 1} out of range (1-{segment_count})")
        masks[_check_color(color)] = masks.get(_check_color(color), 0) | (1 << index)
    return [segment_mask_frame(color, mask) for color, mask in masks.items()]


def parse_segment_frame(frame: bytes) -> SegmentFrame | None:
    if len(frame) != FRAME_SIZE or frame[:4] != b"\x33\x05\x15\x01":
        return None
    if not frame_checksum_valid(frame):
        return None
    return SegmentFrame(
        color=(frame[4], frame[5], frame[6]),
        segment_mask=int.from_bytes(frame[12:14], "little"),
    )


# ---------------------------------------------------------------------------
# Scenes
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SceneFrame:
    scene_code: int


def scene_frame(scene_code: int) -> bytes:
    """Firmware-scene activation: 33 05 04 <code little-endian>."""
    if not 0 <= scene_code <= 0xFFFF:
        raise ValueError(f"scene code must be 0-65535: {scene_code}")
    return seal_frame(b"\x33\x05\x04" + scene_code.to_bytes(2, "little"))


def scene_code_frames(scene_code: int, scene_param: bytes = b"") -> list[bytes]:
    """Library scene: 0xA3 parameter frames (if any) + activation frame.

    Parameter stream header is ``a3 00 01 <frame count> 02``; each
    following frame starts ``a3 <index>`` and the last parameter frame's
    index byte is 0xFF.  An empty parameter blob is a single activation
    frame -- identical to :func:`scene_frame`.
    """
    if not scene_param:
        return [scene_frame(scene_code)]
    stream = bytearray(b"\xa3\x00\x01\x00\x02")
    frame_count = 0
    last_index_position = 1
    for byte in scene_param:
        if len(stream) % _PAYLOAD_SIZE == 0:
            frame_count += 1
            stream.append(0xA3)
            last_index_position = len(stream)
            stream.append(frame_count)
        stream.append(byte)
    stream[last_index_position] = 0xFF
    stream[3] = frame_count + 1
    frames = [
        seal_frame(bytes(stream[offset : offset + _PAYLOAD_SIZE]))
        for offset in range(0, len(stream), _PAYLOAD_SIZE)
    ]
    frames.append(scene_frame(scene_code))
    return frames


def parse_scene_frame(frame: bytes) -> SceneFrame | None:
    if len(frame) != FRAME_SIZE or frame[:3] != b"\x33\x05\x04":
        return None
    if not frame_checksum_valid(frame):
        return None
    return SceneFrame(scene_code=int.from_bytes(frame[3:5], "little"))


class SceneParamReassembler:
    """Statefully reassemble a scene parameter blob from 0xA3 frames.

    Feed frames in wire order.  ``feed`` returns the completed
    ``(scene_code, param)`` when the activation frame arrives, else
    None.  A new parameter stream (index 0 or 0xFF first frame) resets
    any partial one; out-of-order or foreign frames are ignored rather
    than corrupting the blob.  Padding zeros in the final parameter
    frame cannot be distinguished from real trailing zeros, so the
    returned blob may carry up to 18 trailing zero bytes -- the same
    ambiguity the wire format itself has.
    """

    def __init__(self) -> None:
        self._param = bytearray()
        self._expected_index: int | None = None
        self._frame_count: int | None = None
        self._complete = False

    def feed(self, frame: bytes) -> tuple[int, bytes] | None:
        if len(frame) != FRAME_SIZE or not frame_checksum_valid(frame):
            return None
        if frame[0] == 0xA3:
            index = frame[1]
            if self._expected_index is None or index in (0, 0xFF) and not self._param:
                # First parameter frame: a3 <0|ff> 01 <count> 02 <data...>
                if frame[2] != 0x01 or frame[4] != 0x02:
                    return None
                self._param = bytearray(frame[5:_PAYLOAD_SIZE])
                self._frame_count = frame[3]
                self._complete = index == 0xFF
                self._expected_index = None if self._complete else 1
                return None
            if self._complete:
                return None
            if index == 0xFF:
                self._param.extend(frame[2:_PAYLOAD_SIZE])
                self._complete = True
                self._expected_index = None
            elif index == self._expected_index:
                self._param.extend(frame[2:_PAYLOAD_SIZE])
                self._expected_index += 1
            return None
        scene = parse_scene_frame(frame)
        if scene is not None:
            param = bytes(self._param) if self._complete or not self._param else bytes(self._param)
            self._param = bytearray()
            self._expected_index = None
            self._frame_count = None
            self._complete = False
            return scene.scene_code, param
        return None


# ---------------------------------------------------------------------------
# Legacy music
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class MusicFrame:
    mode_id: int
    sensitivity: int
    style: int | None = None
    color: tuple[int, int, int] | None = None


def music_frame(
    mode_id: int,
    sensitivity: int = 100,
    *,
    style: int | None = None,
    color: tuple[int, int, int] | None = None,
) -> bytes:
    """Legacy music frame: 33 05 13 <mode> <sensitivity> [style flag RGB].

    The short form is docs/GOVEE_BLE.md's frame; supplying ``style``
    and/or ``color`` emits the legacy selector tail (style byte,
    has-fixed-colour flag, RGB) the generated-protocol adapter builds
    for legacy music selectors.  Mode ids are model-specific (the
    doc's Energic/Rhythm/Spectrum/Rolling are 5/3/4/6 on the models it
    covers) and are not validated against a model here.
    """
    if not 0 <= mode_id <= 255 or not 0 <= sensitivity <= 255:
        raise ValueError("music mode and sensitivity must be single bytes")
    payload = bytearray((0x33, 0x05, 0x13, mode_id, sensitivity))
    if style is not None or color is not None:
        if style is not None and not 0 <= style <= 255:
            raise ValueError("music style must be a single byte")
        payload.append(style or 0)
        payload.append(1 if color is not None else 0)
        if color is not None:
            payload.extend(_check_color(color))
    return seal_frame(bytes(payload))


def parse_music_frame(frame: bytes) -> MusicFrame | None:
    if len(frame) != FRAME_SIZE or frame[:3] != b"\x33\x05\x13":
        return None
    if not frame_checksum_valid(frame):
        return None
    # A tail is present only if bytes 5.. carry anything; the short form
    # is all zeros there, which is also style 0 with no colour.
    if any(frame[5:_PAYLOAD_SIZE]):
        color = (frame[7], frame[8], frame[9]) if frame[6] else None
        return MusicFrame(frame[3], frame[4], style=frame[5], color=color)
    return MusicFrame(frame[3], frame[4])


# ---------------------------------------------------------------------------
# Classification and status replies
# ---------------------------------------------------------------------------


def classify_frame(frame: bytes) -> str:
    """Family name for a 20-byte frame, by its exact header bytes."""
    if len(frame) != FRAME_SIZE:
        return "invalid_length"
    if frame[0] == 0xA3:
        return "scene_param"
    if parse_segment_frame(frame) is not None:
        return "segment"
    if parse_scene_frame(frame) is not None:
        return "scene"
    if parse_music_frame(frame) is not None:
        return "music"
    if frame[:2] == b"\x33\x01":
        return "power"
    if frame[:2] == b"\x33\x04":
        return "brightness"
    if frame[:3] == b"\x33\x05\x02":
        return "color"
    return "unknown"


def parse_status_reply(datagram: bytes | str | Mapping) -> bytes | None:
    """Frame from a LAN ``status`` reply's base64 ``pt`` field, else None."""
    try:
        parsed = json.loads(datagram) if isinstance(datagram, (bytes, str)) else datagram
        inner = parsed["msg"]
        if inner["cmd"] != "status":
            return None
        return base64.b64decode(inner["data"]["pt"], validate=True)
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
