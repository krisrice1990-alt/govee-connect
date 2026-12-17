"""APK-traced controller serializers (7.6.21 classes10, batch-queue).

Evidence: the supplied readable traces in
``apk-traces/controllers-7.6.21`` + ``comm-7.6.21``, plus the
f175b9e review supplement (evidence ZIP SHA-256
440be2fb8b92da705eb61c2db65c525c71babb554278d2a1ab088bbc7e7fb91d):
``DiyProtocol``, ``DiyConfig`` (classes11), ``MultipleDiyV3Controller``,
``MultipleDiyInScenesController``, ``AbsNewMusicEffect`` and its
concrete subclasses.  Every builder below names its traced class;
payload layouts are copied from those classes' ``q()``/constructor
byte arrays / ``toBytes()``, and parsers from their
``parseValidBytes`` / ``parseBytes``.  This corrects review N2:
the earlier "missing source" blockers for
``MultiDiyGraffitiController.getCommandType`` (it returns 03),
``DiyProtocol.toBytes``, the V7 controllers and the music effect
serializers were false.  Nothing here invents a per-SKU caller
beyond the traced ``DiyConfig`` goods/model version selection:
no SKU coverage is claimed here -- see :data:`QUEUE_REGISTRY` for
the per-item caller blockers that genuinely remain.  Wiring a
frame into a profile/coordinator requires that exact caller
evidence and is deliberately not done in this module.

Frame shape (``AbsSingleController``): write proType ``0x33``,
read proType ``0xAA``, one command byte, payload zero-padded to
19 bytes, XOR checksum in byte 19.  Read replies carry the valid
bytes from offset 2; write replies report success as
``value[2] == 0``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .omitted_investigation import OMITTED_UNMATCHED_49
from .richer_light_upload_protocol import multi_v1_frames

__all__ = [
    "DIY_CONFIG_ABSGROUPFACTOR_GOODS",
    "DIY_CONFIG_GOODS_RULES",
    "DIY_CONFIG_MODEL_RULES",
    "DIY_CONFIG_UNRESOLVED_GOODS_KEYS",
    "DIY_TEMPLATE_CONTROLLERS",
    "DIY_UPLOAD_ROUTES",
    "MUSIC_EFFECT_CLASSES",
    "MUSIC_EFFECT_CODE_LISTS",
    "NEW_MUSIC_DISPATCH",
    "DiyConfigUnresolvedError",
    "MusicEffectClass",
    "NEW_RGB2TL_BLE_IOT_SKUS",
    "NEW_RGB2TL_SENTINEL_PACT",
    "NEW_RGB2TL_SKUS",
    "QUEUE_REGISTRY",
    "R2A80_SEGMENT_GROUPS",
    "QueueItem",
    "build_auto_time",
    "build_delay_close",
    "build_diy_protocol_upload_frames",
    "build_diy_protocol_upload_frames_for_identity",
    "build_diy_template_frames",
    "build_diy_v7_frames",
    "build_multiple_diy_in_scenes_frames",
    "build_new_music_upload_frames",
    "build_diy_upload_frames",
    "build_energy_saving",
    "build_gradual_change",
    "build_legacy_multi_frames",
    "build_light_indicator",
    "build_logo",
    "build_main_switch",
    "build_multi_music_frames",
    "build_music_companion_frames",
    "build_on_off_memory",
    "build_secret_key_check",
    "build_secret_key_read",
    "build_sleep",
    "build_sync_time",
    "build_volume",
    "build_wake_up",
    "build_without_interrupt",
    "build_worry_free_at_night",
    "dangyang_music_bytes",
    "default_music_colours",
    "diy_config_version",
    "diy_protocol_bytes",
    "diy_protocol_legacy_bytes",
    "diy_v7_ack_index",
    "h6057_music_bytes",
    "multi_v2_frames",
    "music_effect_bytes",
    "only_colours_music_bytes",
    "parse_dangyang_music_bytes",
    "parse_diy_protocol_bytes",
    "parse_h6057_music_bytes",
    "parse_only_colours_music_bytes",
    "reassemble_multi_v2",
    "frame20",
    "is_bk_ota_v1",
    "is_frk_ota_v1",
    "is_new_rgb2tl",
    "is_new_rgb2tl_4_ble_iot",
    "is_telink_ota",
    "parse_ota_type",
    "multi_music_payload",
    "parse_auto_time",
    "parse_delay_close",
    "parse_on_off_memory",
    "parse_secret_key_reply",
    "parse_single_reply",
    "parse_worry_free_at_night",
    "reassemble_legacy_multi_frames",
    "segment_group_for",
]

WRITE = 0x33
READ = 0xAA


def _byte(value: int, name: str) -> int:
    if type(value) is not int or not 0 <= value <= 0xFF:
        raise ValueError(f"{name} must be a byte, got {value!r}")
    return value


def _hour(value: int) -> int:  # AutoTimeController.u clamps 0..23
    if type(value) is not int:
        raise ValueError("hour must be an int")
    return min(max(0, value), 23)


def _minute(value: int) -> int:  # AutoTimeController.v clamps 0..59
    if type(value) is not int:
        raise ValueError("minute must be an int")
    return min(max(0, value), 59)


def frame20(pro_type: int, command: int, payload: bytes = b"") -> bytes:
    """``BleUtils.generate20Bytes(proType, commandType, payload)``."""
    _byte(pro_type, "proType")
    _byte(command, "commandType")
    if len(payload) > 17:
        raise ValueError("single-frame payload exceeds 17 bytes")
    prefix = bytes((pro_type, command)) + bytes(payload)
    prefix += bytes(19 - len(prefix))
    checksum = 0
    for byte in prefix:
        checksum ^= byte
    return prefix + bytes((checksum,))


def _write(command: int, payload: bytes) -> bytes:
    return frame20(WRITE, command, payload)


def _read(command: int, payload: bytes = b"") -> bytes:
    return frame20(READ, command, payload)


def parse_single_reply(frame: bytes, command: int) -> bytes:
    """Validate an ``AbsSingleController`` reply; return valid bytes.

    Read replies: ``AA <command> <valid bytes...>`` (valid bytes
    start at offset 2).  The checksum must XOR to zero over the
    whole 20-byte frame, as with every other frame in this tree.
    """
    if not isinstance(frame, (bytes, bytearray)) or len(frame) != 20:
        raise ValueError("reply must be a 20-byte frame")
    frame = bytes(frame)
    checksum = 0
    for byte in frame:
        checksum ^= byte
    if checksum != 0:
        raise ValueError("reply checksum mismatch")
    if frame[0] != READ or frame[1] != command:
        raise ValueError(
            f"reply is {frame[0]:02X} {frame[1]:02X}, "
            f"expected AA {command:02X}")
    return frame[2:19]


# --- Native settings (single-frame controllers) ---------------------

def build_delay_close(open_: bool, minutes: int) -> bytes:
    """``DelayCloseController`` cmd 11: ``[open, hours, minutes]``.

    ``TimeUtils.getHM(minutes)`` splits total minutes; the read
    form is the bare ``AA 0B`` query (``p()`` returns null).
    """
    if type(minutes) is not int or not 0 <= minutes <= 23 * 60 + 59:
        raise ValueError("delay-close minutes out of byte-split range")
    return _write(11, bytes((1 if open_ else 0, minutes // 60, minutes % 60)))


def parse_delay_close(frame: bytes) -> tuple[bool, int, int]:
    """``(open, set_minutes, remaining_minutes)`` per parseValidBytes.

    Remaining ``0:00`` while open is reported as 1 minute, exactly
    as the traced parser does.
    """
    v = parse_single_reply(frame, 11)
    open_ = v[0] != 0
    set_minutes = v[1] * 60 + v[2]
    remaining = v[3] * 60 + v[4]
    if open_ and remaining == 0:
        remaining = 1
    return open_, set_minutes, remaining


def build_auto_time(group: int, open_: bool, open_hour: int,
                    open_minute: int, close_hour: int,
                    close_minute: int, repeat: int) -> bytes:
    """``AutoTimeController`` cmd 10 (SINGLE_AUTO_TIME).

    Payload ``[open, openH, openM, closeH, closeM, group, repeat]``;
    hours/minutes are clamped exactly as the traced constructor
    clamps them.  Read form: ``AA 0A [group]``.
    """
    return _write(10, bytes((
        1 if open_ else 0, _hour(open_hour), _minute(open_minute),
        _hour(close_hour), _minute(close_minute),
        _byte(group, "auto-time group"), _byte(repeat, "repeat"))))


def parse_auto_time(frame: bytes) -> tuple[int, bool, int, int, int, int, int]:
    """``(group, open, openH, openM, closeH, closeM, repeat)``."""
    v = parse_single_reply(frame, 10)
    return (v[5], v[0] != 0, _hour(v[1]), _minute(v[2]),
            _hour(v[3]), _minute(v[4]), v[6])


def build_energy_saving(open_: bool) -> bytes:
    """``EnergySavingController`` cmd 22: ``[open]``.

    NOTE: cmd 22 is shared with ``LightIndicatorController``
    (VALUE_SETTING_LIGHT_INDICATOR); the payload length is the
    only on-wire distinction, so a caller must know which
    controller the device expects.  Neither is wired to a SKU
    here.
    """
    return _write(22, bytes((1 if open_ else 0,)))


def build_light_indicator(enable: bool, *, forever: bool = False,
                          start: tuple[int, int] | None = None,
                          end: tuple[int, int] | None = None) -> bytes:
    """``LightIndicatorController`` cmd 22.

    Payload ``[enable, startH, startM, endH, endM]``, or
    ``[enable, FF FF FF FF]`` when forever.  See the cmd-22
    sharing note on :func:`build_energy_saving`.
    """
    if forever:
        if start is not None or end is not None:
            raise ValueError("forever light indicator takes no window")
        return _write(22, bytes((1 if enable else 0, 0xFF, 0xFF, 0xFF, 0xFF)))
    if start is None or end is None:
        raise ValueError("light indicator window needs start and end")
    return _write(22, bytes((
        1 if enable else 0, _hour(start[0]), _minute(start[1]),
        _hour(end[0]), _minute(end[1]))))


def build_without_interrupt(open_: int) -> bytes:
    """``WithoutInterruptController`` cmd 53: ``[open]`` (int, raw)."""
    return _write(53, bytes((_byte(open_, "without-interrupt value"),)))


def build_worry_free_at_night(open_: bool, open_hour: int, open_minute: int,
                              close_hour: int, close_minute: int,
                              progress: int, brightness: int) -> bytes:
    """``WorryFreeAtNightBean.o()`` payload under cmd 54.

    The bean layout ``[open, openH, openM, closeH, closeM,
    progress, brightness]`` and the command byte
    (``SINGLE_WORRY_FREE_AT_NIGHT = 54``) are both traced, but no
    controller class for it was supplied, so the proType framing
    follows ``AbsSingleController`` by analogy only.  Treat as
    payload-evidenced, caller-unproven.
    """
    return _write(54, bytes((
        1 if open_ else 0, _byte(open_hour, "open hour"),
        _byte(open_minute, "open minute"), _byte(close_hour, "close hour"),
        _byte(close_minute, "close minute"), _byte(progress, "progress"),
        _byte(brightness, "brightness"))))


def parse_worry_free_at_night(frame: bytes) -> tuple[bool, int, int, int, int, int, int]:
    """``WorryFreeAtNightBean.parseWorryFreeAtNight`` field order."""
    v = parse_single_reply(frame, 54)
    return (v[0] == 1, v[1], v[2], v[3], v[4], v[5], v[6])


def build_volume(volume: int) -> bytes:
    """``VolumeController`` cmd 51: ``[volume]``."""
    return _write(51, bytes((_byte(volume, "volume"),)))


def build_logo(op_type: int, brightness: int = 0,
               rgb: tuple[int, int, int] = (0, 0, 0)) -> bytes:
    """``LogoController`` cmd 0xA6 (value_logo).

    ``op_type != 1`` writes ``[0]`` only; ``op_type == 1`` writes
    ``[1, brightness, R, G, B]``.
    """
    if op_type != 1:
        return _write(0xA6, b"\x00")
    if len(rgb) != 3:
        raise ValueError("logo rgb must be a triple")
    return _write(0xA6, bytes((1, _byte(brightness, "logo brightness"),
                                *(_byte(c, "logo colour") for c in rgb))))


def build_main_switch(open_: int) -> bytes:
    """``MainSwitchController`` cmd 1: ``[open]`` (int, raw)."""
    return _write(1, bytes((_byte(open_, "main-switch value"),)))


def build_sync_time(fields: tuple[int, int, int, int],
                    hour_offset: int, minute_offset: int) -> bytes:
    """``SyncTimeController`` cmd 9.

    Payload ``[f, g, h, i, 1, hourOffset, minuteOffset]``; the
    four leading fields' semantics are set by an unsupplied
    caller, so they are passed through raw and named honestly.
    """
    if len(fields) != 4:
        raise ValueError("sync-time needs its four raw leading fields")
    return _write(9, bytes((*(_byte(f, "sync-time field") for f in fields),
                            1, _byte(hour_offset & 0xFF, "hour offset"),
                            _byte(minute_offset & 0xFF, "minute offset"))))


def build_sleep(fields: tuple[int, int, int, int]) -> bytes:
    """``SleepController`` cmd 17: four raw bytes ``[f, g, h, i]``.

    Reply parses as ``[raw0, hour-ish, minute-ish, raw3]`` in the
    trace; field semantics belong to the unsupplied caller.
    """
    if len(fields) != 4:
        raise ValueError("sleep needs four raw fields")
    return _write(17, bytes(_byte(f, "sleep field") for f in fields))


def build_wake_up(fields: tuple[int, int, int, int, int, int]) -> bytes:
    """``WakeUpController`` cmd 18: six raw bytes; reply clamps
    bytes 2/3 as hour/minute."""
    if len(fields) != 6:
        raise ValueError("wake-up needs six raw fields")
    return _write(18, bytes(_byte(f, "wake-up field") for f in fields))


def build_on_off_memory(value: int, *, command: int = 65,
                        typed: bool = False) -> bytes:
    """``OnOffMemoryController`` / ``Controller4OnOffMemory``.

    Default cmd 65 (SINGLE_ON_OFF_MEMORY); cmd 66 is the H70BX
    variant (SINGLE_ON_OFF_MEMORY_H70BX) -- pass it explicitly,
    it is never inferred.  Plain form ``[open]``; typed form
    ``[2, type]``.  Read form: typed ``AA <cmd> [2]``, plain
    ``AA <cmd>``.
    """
    if command not in (65, 66):
        raise ValueError("on/off memory command is 65 or 66 (H70BX)")
    if typed:
        return _write(command, bytes((2, _byte(value, "memory type"))))
    return _write(command, bytes((_byte(value, "memory value"),)))


def parse_on_off_memory(frame: bytes, *, command: int = 65) -> tuple[bool, int]:
    """``(open, type)`` from ``parseValidBytes``: ``[open, type]``."""
    v = parse_single_reply(frame, command)
    return v[0] != 0, v[1]


def build_gradual_change(on: bool) -> bytes:
    """``GradualChangeBleWifiController``: ``33 A3 [0/1]``.

    Command type is -93 (0xA3) under the single-frame proTypes,
    matching the existing R16D0 ``f_a3=gradual`` frame.  This is
    the serializer R2A80/R2A81 gradual needs; enabling it for a
    SKU still needs that SKU's exact caller/profile evidence.
    """
    return _write(0xA3, bytes((1 if on else 0,)))


# --- Secret-key pairing (H613G/H6192 session step) ------------------

def build_secret_key_read(command: int = 0xB1) -> bytes:
    """``SecretKeyController`` read: ``AA B1`` (SINGLE_READ_SECRET_KEY
    -79).  A caller may override the command byte; the override
    value for any given SKU is not in the supplied traces."""
    return _read(_byte(command, "secret-key read command"))


def build_secret_key_check(token: bytes, command: int = 0xB2) -> bytes:
    """``SecretKeyController`` check: ``33 B2 <token bytes>``
    (SINGLE_CHECK_SECRET_KEY -78; token is the base64-decoded
    secret code, 8 bytes in the traced reply)."""
    if not token or len(token) > 17:
        raise ValueError("secret token must be 1..17 bytes")
    return _write(_byte(command, "secret-key check command"), bytes(token))


def parse_secret_key_reply(frame: bytes, command: int = 0xB1) -> bytes:
    """8-byte token from a reply whose first valid byte is 1.

    Raises on the traced failure shape (first byte != 1).
    """
    v = parse_single_reply(frame, command)
    if v[0] != 1:
        raise ValueError("secret-key reply refused (first byte != 1)")
    return v[1:9]


# --- Device-resident music (no phone audio) -------------------------

def multi_music_payload(sub_mode: int,
                        colours: tuple[tuple[int, int, int], ...]) -> bytes:
    """``MultiMusicController`` payload: ``[subMode, count, RGB...]``.

    The traced constructor refuses an empty colour set (leaves the
    payload null); mirrored here as a hard error.
    """
    if not colours:
        raise ValueError("multi-music needs at least one colour")
    if len(colours) > 0xFF:
        raise ValueError("multi-music colour count exceeds one byte")
    payload = bytearray((_byte(sub_mode, "music sub-mode"), len(colours)))
    for rgb in colours:
        if len(rgb) != 3:
            raise ValueError("music colour must be an RGB triple")
        payload += bytes(_byte(c, "music colour") for c in rgb)
    return bytes(payload)


def build_multi_music_frames(sub_mode: int,
                             colours: tuple[tuple[int, int, int], ...]
                             ) -> tuple[bytes, ...]:
    """Device-resident music upload: A3 multi-frame, command 65.

    ``MultiMusicController extends AbsMultipleControllerV1``
    (proType -93 = A3) via ``MultipleBleBytes.getMultipleWriteBytesV1``.
    Ack is ``value[3] == 0`` on the reply.  Which SKUs/sub-modes a
    caller selects is not in the supplied traces.
    """
    return multi_v1_frames(multi_music_payload(sub_mode, colours), 65)


def multi_v2_frames(payload: bytes, comm_bytes: bytes) -> tuple[bytes, ...]:
    """``MultipleControllerCommV1.makeSendBytesV2(A3, commBytes, payload)``.

    First frame ``A3 00 01 <count> <commBytes...> <payload...>``
    carrying ``15 - len(commBytes)`` payload bytes, then 17-byte
    chunks indexed 1.., always ending with an 0xFF frame carrying
    the last chunk (empty for short payloads).  ``makeSendBytesV1``
    is this with a single comm byte; the V2 controller form passes
    two (command + ``p()``).
    """
    if not isinstance(payload, (bytes, bytearray)):
        raise ValueError("upload payload must be bytes")
    payload = bytes(payload)
    comm_bytes = bytes(comm_bytes)
    if not 1 <= len(comm_bytes) <= 14:
        raise ValueError("comm bytes must be 1..14 bytes")
    for byte in comm_bytes:
        _byte(byte, "comm byte")
    first_capacity = 15 - len(comm_bytes)
    chunks = [payload[first_capacity + i:first_capacity + i + 17]
              for i in range(0, max(0, len(payload) - first_capacity), 17)]
    count = max(2, 1 + len(chunks))
    if count > 0xFF:
        raise ValueError("upload payload exceeds A3 frame-count byte")
    frames = [frame20(0xA3, 0, bytes((1, count)) + comm_bytes
                      + payload[:first_capacity])]
    if not chunks:
        frames.append(frame20(0xA3, 0xFF, b""))
    else:
        frames.extend(frame20(0xA3, i + 1, chunk)
                      for i, chunk in enumerate(chunks[:-1]))
        frames.append(frame20(0xA3, 0xFF, chunks[-1]))
    return tuple(frames)


def reassemble_multi_v2(frames, comm_bytes: bytes) -> bytes:
    """Validate a complete :func:`multi_v2_frames` sequence.

    Returns the payload (final chunk zero-padded, as on the wire).
    """
    frames = tuple(frames)
    comm_bytes = bytes(comm_bytes)
    if len(frames) < 2:
        raise ValueError("not a complete A3 multi-frame upload")
    for frame in frames:
        if len(frame) != 20 or frame[0] != 0xA3:
            raise ValueError("A3 upload frame header mismatch")
        checksum = 0
        for byte in frame:
            checksum ^= byte
        if checksum != 0:
            raise ValueError("A3 upload frame checksum mismatch")
    first = frames[0]
    if (first[1] != 0 or first[2] != 1 or first[3] != len(frames)
            or first[4:4 + len(comm_bytes)] != comm_bytes):
        raise ValueError("A3 upload header does not match comm bytes/count")
    for index, frame in enumerate(frames[1:], 1):
        expected = 0xFF if index == len(frames) - 1 else index
        if frame[1] != expected:
            raise ValueError("A3 upload frame index out of sequence")
    return first[4 + len(comm_bytes):19] + b"".join(
        f[2:19] for f in frames[1:])


def build_music_companion_frames(music_code: int,
                                 effect_bytes: bytes) -> tuple[bytes, ...]:
    """``MultipleController4Music`` companion upload (device-resident).

    The controller extends ``AbsMultipleControllerV2``: command 65,
    ``p()`` is the music code, and
    ``MultipleBleBytes.getMultipleWriteBytesV2`` packetizes with
    **two** comm bytes ``[65, musicCode]`` -- so the first frame is
    ``A3 00 01 <count> 41 <musicCode> <13 payload bytes>``.  (The
    previous single-comm-byte form in this module was wrong.)
    Sensitivity is stored on the controller / reported in the
    result event but is *not* in the wire payload.  Ack is
    ``value[3] == 0`` (``AbsMultipleControllerV2.j``).
    ``music_code`` is taken modulo 256 exactly as the Java
    ``(byte) this.h`` cast does (e.g. -114 -> 0x8E).
    """
    if type(music_code) is not int:
        raise ValueError("music code must be an int")
    if not effect_bytes:
        raise ValueError("music companion effect bytes must not be empty")
    return multi_v2_frames(bytes(effect_bytes),
                           bytes((65, music_code & 0xFF)))


# --- AbsNewMusicEffect concrete serializers (supplement) -------------

def default_music_colours() -> tuple[tuple[int, int, int], ...]:
    """``AbsNewMusicEffect.makeDefColors``: the 7 default colours."""
    return ((255, 0, 0), (255, 127, 0), (255, 255, 0), (0, 255, 0),
            (0, 0, 255), (0, 255, 255), (139, 0, 255))


def _music_colours(colours) -> tuple[tuple[int, int, int], ...]:
    colours = tuple(tuple(c) for c in colours)
    if not colours:
        # AbsNewMusicEffect.isInvalid: empty colours / code 0 invalid.
        raise ValueError("music effect needs at least one colour")
    if len(colours) > 0xFF:
        raise ValueError("music colour count exceeds one byte")
    for rgb in colours:
        if len(rgb) != 3:
            raise ValueError("music colour must be an RGB triple")
        for channel in rgb:
            _byte(channel, "music colour")
    return colours


def _colours_bytes(colours) -> bytes:
    colours = _music_colours(colours)
    return bytes((len(colours),)) + b"".join(bytes(c) for c in colours)


def _parse_colours(data: bytes) -> tuple[tuple[tuple[int, int, int], ...], int]:
    if not data:
        raise ValueError("music effect bytes are empty")
    count = data[0]
    if count == 0 or len(data) < 1 + 3 * count:
        raise ValueError("music colour list does not match its count")
    colours = tuple(tuple(data[1 + 3 * i:4 + 3 * i])  # type: ignore[misc]
                    for i in range(count))
    return colours, 1 + 3 * count


def only_colours_music_bytes(colours) -> bytes:
    """``AbsMusic4OnlyColors4H6078`` / ``...4H705a`` ``toBytes``.

    ``[count, RGB...]``.  Concrete subclasses: H6078 family,
    H705A family, and (via the H705a base) H7033/H7037 classes in
    :data:`MUSIC_EFFECT_CLASSES`.
    """
    return _colours_bytes(colours)


def parse_only_colours_music_bytes(data: bytes):
    """Inverse of :func:`only_colours_music_bytes` (exact length)."""
    colours, at = _parse_colours(bytes(data))
    if at != len(data):
        raise ValueError("only-colours music effect has trailing bytes")
    return colours


def h6057_music_bytes(colours, *, sub_effect: int = 1,
                      dream_effect: int = 0, direction: int = 0) -> bytes:
    """``AbsNewMusicEffect4H6057.toBytes``.

    ``[count, RGB..., subEffect, dreamEffect, direction]``;
    defaults are the traced field defaults (soft=1, dream off,
    direction up=0).  Per-class ``makeDefParams`` overrides are in
    :data:`MUSIC_EFFECT_CLASSES` notes.
    """
    return (_colours_bytes(colours)
            + bytes((_byte(sub_effect, "H6057 sub-effect"),
                     _byte(dream_effect, "H6057 dream effect"),
                     _byte(direction, "H6057 direction"))))


def parse_h6057_music_bytes(data: bytes):
    """``(colours, sub_effect, dream_effect, direction)``."""
    data = bytes(data)
    colours, at = _parse_colours(data)
    if len(data) != at + 3:
        raise ValueError("H6057 music effect must end with 3 field bytes")
    return colours, data[at], data[at + 1], data[at + 2]


def dangyang_music_bytes(colours, *, direction: int = 0,
                         centre: tuple[int, int] = (3, 8),
                         shape: int = 0) -> bytes:
    """``DangYangMusic4H610B.toBytes`` (music code 58, H610B).

    ``[count, RGB..., direction]`` plus ``[x, y, shape]`` only
    when direction is 4 or 5 (``hadCenterPoint``/``hadShape``).
    Defaults are ``makeDefParams``: direction 0, CENTER (3, 8),
    shape 0 (rect).  Note the traced ``parseBytes`` always reads
    the 3 trailing fields, so it cannot parse the short form it
    itself emits for other directions; the parser below accepts
    both emitted forms and says so.
    """
    body = _colours_bytes(colours) + bytes((_byte(direction, "direction"),))
    if direction in (4, 5):
        if len(centre) != 2:
            raise ValueError("DangYang centre must be an (x, y) pair")
        body += bytes((_byte(centre[0], "centre x"),
                       _byte(centre[1], "centre y"),
                       _byte(shape, "shape")))
    return body


def parse_dangyang_music_bytes(data: bytes):
    """``(colours, direction, centre_or_None, shape_or_None)``."""
    data = bytes(data)
    colours, at = _parse_colours(data)
    if len(data) == at + 1:
        direction = data[at]
        if direction in (4, 5):
            raise ValueError("DangYang direction 4/5 requires centre+shape")
        return colours, direction, None, None
    if len(data) == at + 4:
        return colours, data[at], (data[at + 1], data[at + 2]), data[at + 3]
    raise ValueError("DangYang music effect has wrong trailing length")


@dataclass(frozen=True, slots=True)
class MusicEffectClass:
    """One concrete ``AbsNewMusicEffect`` subclass in the supplement."""

    class_name: str
    family: str  # serializer family: only_colours | h6057 | dangyang
    music_code: int  # signed, as getMusicCode() returns it
    default_note: str = ""


#: Every concrete subclass supplied in the f175b9e supplement.
#: Serializer existence is not per-SKU selection proof: which SKU
#: offers which class is decided by caller/catalogue code that was
#: not supplied (see QUEUE_REGISTRY).
MUSIC_EFFECT_CLASSES: tuple[MusicEffectClass, ...] = (
    MusicEffectClass("H6057MusicYueDong", "h6057", 51, "dream_effect=1"),
    MusicEffectClass("H6057MusicJieZou", "h6057", 56, "sub_effect=1"),
    MusicEffectClass("H6057MusicNengLiang", "h6057", 57, "sub_effect=1"),
    MusicEffectClass("H6057MusicPinPu", "h6057", 84, "dream_effect=1"),
    MusicEffectClass("H6057MusicCaiHui", "h6057", 85, "dream_effect=0"),
    MusicEffectClass("H6057MusicGuangBo", "h6057", 99,
                     "dream_effect=1, direction=0"),
    MusicEffectClass("H6057MusicPuGongYing", "h6057", 100,
                     "dream_effect=1, direction=0"),
    MusicEffectClass("YueDongMusic4H6078", "only_colours", 72),
    MusicEffectClass("PinPuMusic4H6078", "only_colours", 84),
    MusicEffectClass("CaiHuiMusic4H6078", "only_colours", 85),
    MusicEffectClass("JiaoTiMusic4H6078", "only_colours", 98),
    MusicEffectClass("LiuShaMusic4H6078", "only_colours", 105),
    MusicEffectClass("CuiCanMusic4H705a", "only_colours", 49),
    MusicEffectClass("LiuYingMusic4H705a", "only_colours", 81),
    MusicEffectClass("TanQiuMusicH7033", "only_colours", 91),
    MusicEffectClass("JianShanMusicH7033", "only_colours", 92),
    MusicEffectClass("ShanShuoMusicH7037", "only_colours", -113),
    MusicEffectClass("ChuanSuoMusicH7037", "only_colours", -114),
    MusicEffectClass("DangYangMusic4H610B", "dangyang", 58,
                     "direction=0, centre=(3,8), shape=0"),
)

#: ``AbsNewMusicEffect`` static code lists (selection leads only).
MUSIC_EFFECT_CODE_LISTS: dict[str, tuple[int, ...]] = {
    "rgb": (48, 49),
    "rgbic": (50, 51, 52, 53, 54, 55),
    "h6062": (50, 52, 53, 55, 68, 69, 70, 71, 72, 49, 48),
    "h6072": (77, 78, 79, 80, 50, 81),
    "h7041": (50, 51),
    "h7033": (89, 72, 90, 91, 92, 93, 52),
    "h705edf": (49, 71, 72, 81, 113),
}

#: ``AbsNewMusicEffect.getLocalNewMusicEffect`` dispatch:
#: music code -> effect class name.  ``None`` serializer means the
#: class itself was not supplied, so its ``toBytes`` is still the
#: exact missing artifact for that code -- not a capture.
NEW_MUSIC_DISPATCH: dict[int, str] = {
    48: "RgbMusicZhanFang", 49: "RgbMusicCuiCan",
    50: "RgbicMusicFenLi", 51: "RgbicMusicYueDong",
    52: "RgbicMusicGangQinJian", 53: "RgbicMusicDuiJi",
    54: "RgbicMusicHaiLang", 55: "RgbicMusicZhouYe",
    68: "RgbMusicRhythmH6062", 83: "LiuGuangMusic",
    114: "RgbMusicRhythmH6079", 115: "RgbMusicChuDong",
    124: "RgbicMusicManYan", 125: "RgbicMusicCaiQiang",
    128: "H61D3MusicWave", 129: "H61D3MusicSoundWave",
    144: "H61D3MusicHuoJv",
    **{code: "RgbMusicOnlyColor" for code in
       (69, 70, 71, 72, 77, 78, 79, 80, 81, 112, 116, 131, 132, 133)},
}


def music_effect_bytes(class_name: str, colours, **fields) -> bytes:
    """Serialize one supplied concrete music class by name.

    Extra keyword fields go to the family serializer (H6057:
    sub_effect/dream_effect/direction; DangYang:
    direction/centre/shape).  Unknown class names are refused:
    their ``toBytes`` was not supplied.
    """
    for entry in MUSIC_EFFECT_CLASSES:
        if entry.class_name == class_name:
            if entry.family == "only_colours":
                if fields:
                    raise ValueError(f"{class_name} takes colours only")
                return only_colours_music_bytes(colours)
            if entry.family == "h6057":
                return h6057_music_bytes(colours, **fields)
            return dangyang_music_bytes(colours, **fields)
    raise ValueError(
        f"{class_name} serializer was not supplied; refusing to guess")


def build_new_music_upload_frames(class_name: str, colours,
                                  **fields) -> tuple[bytes, ...]:
    """Serializer + ``MultipleController4Music`` envelope for a class.

    This is the complete device-resident upload the APK builds
    once a caller has selected the effect class; it does not by
    itself prove any SKU offers that class, and no selector frame
    is added (the selector caller was not supplied).
    """
    for entry in MUSIC_EFFECT_CLASSES:
        if entry.class_name == class_name:
            return build_music_companion_frames(
                entry.music_code,
                music_effect_bytes(class_name, colours, **fields))
    raise ValueError(
        f"{class_name} serializer was not supplied; refusing to guess")


# --- Richer DIY uploads ----------------------------------------------

def build_legacy_multi_frames(payload: bytes, command: int = 2,
                              start_byte: int = 0) -> tuple[bytes, ...]:
    """Legacy A1 packetizer (``MultipleControllerComm``).

    ``AbsMultipleController`` proType is MULTIPLE_WRITE -95 = A1.
    Start ``A1 <cmd> 00 <packCount> <p()>``, then 16-byte chunks
    at positions 1..N (``A1 <cmd> <pos> <chunk>``), end
    ``A1 <cmd> FF``.  ``start_byte`` is the controller's ``p()``
    (default 0).  This is the V0Old envelope; the H705A branch
    itself is owned by the F5 batch and is not touched here.
    """
    if not payload:
        raise ValueError("legacy multi payload must not be empty")
    _byte(command, "legacy multi command")
    _byte(start_byte, "legacy multi start byte")
    packs = (len(payload) + 15) // 16
    if packs > 0xFE:
        raise ValueError("legacy multi payload exceeds pack-count byte")
    frames = [frame20(0xA1, command, bytes((0, packs, start_byte)))]
    for index in range(packs):
        chunk = payload[index * 16:(index + 1) * 16]
        frames.append(frame20(0xA1, command, bytes((index + 1,)) + chunk))
    frames.append(frame20(0xA1, command, b"\xff"))
    return tuple(frames)


def reassemble_legacy_multi_frames(frames, command: int = 2) -> bytes:
    """Validate a complete legacy A1 sequence; return the payload
    (final chunk zero-padded, as on the wire)."""
    frames = tuple(frames)
    if len(frames) < 3:
        raise ValueError("not a complete legacy A1 upload")
    for frame in frames:
        if len(frame) != 20 or frame[0] != 0xA1 or frame[1] != command:
            raise ValueError("legacy A1 frame header mismatch")
        checksum = 0
        for byte in frame:
            checksum ^= byte
        if checksum != 0:
            raise ValueError("legacy A1 frame checksum mismatch")
    packs = frames[0][3]
    if frames[0][2] != 0 or len(frames) != packs + 2:
        raise ValueError("legacy A1 pack count mismatch")
    if frames[-1][2] != 0xFF:
        raise ValueError("legacy A1 end frame missing")
    for index, frame in enumerate(frames[1:-1], 1):
        if frame[2] != index:
            raise ValueError("legacy A1 chunk position out of sequence")
    return b"".join(f[3:19] for f in frames[1:-1])


def _diy_colours(colours) -> tuple[tuple[int, int, int], ...]:
    colours = tuple(tuple(c) for c in colours)
    if len(colours) > 85:
        raise ValueError("DIY RGB byte length exceeds one byte")
    for rgb in colours:
        if len(rgb) != 3:
            raise ValueError("DIY colour must be an RGB triple")
        for channel in rgb:
            _byte(channel, "DIY colour")
    return colours


def _diy_mix(mix_pairs) -> tuple[tuple[int, int], ...]:
    pairs = tuple(tuple(pair) for pair in mix_pairs)
    if len(pairs) > 127:
        raise ValueError("DIY mix-pair byte length exceeds one byte")
    for pair in pairs:
        if len(pair) != 2:
            raise ValueError("DIY mix entry must be a pair")
        for value in pair:
            _byte(value, "DIY mix value")
    return pairs


def diy_protocol_bytes(effect: int, sub_effect: int, speed: int,
                       colours=(), mix_pairs=()) -> bytes:
    """``DiyProtocol.toBytes`` (classes10, supplement).

    ``[effect, subEffect, speed, rgbByteLen, RGB...,
    mixByteLen, mixPairs...]`` -- with the traced quirk that the
    mix-length slot is always allocated: with no mix pairs the
    payload ends in a reserved ``00`` byte (total
    ``5 + 3*len(colours)``), it is not truncated.
    """
    colours = _diy_colours(colours)
    pairs = _diy_mix(mix_pairs)
    body = (bytes((_byte(effect, "DIY effect"),
                   _byte(sub_effect, "DIY sub-effect"),
                   _byte(speed, "DIY speed"), 3 * len(colours)))
            + b"".join(bytes(c) for c in colours)
            + bytes((2 * len(pairs),))
            + b"".join(bytes(pair) for pair in pairs))
    return body


def parse_diy_protocol_bytes(data: bytes):
    """``(effect, sub_effect, speed, colours, mix_pairs)``.

    Accepts the reserved trailing zero mix-length slot exactly as
    ``toBytes`` emits it; a missing slot is refused.
    """
    data = bytes(data)
    if len(data) < 5:
        raise ValueError("DiyProtocol payload too short")
    rgb_len = data[3]
    if rgb_len % 3 or len(data) < 5 + rgb_len:
        raise ValueError("DiyProtocol RGB length invalid")
    colours = tuple(tuple(data[4 + 3 * i:7 + 3 * i])  # type: ignore[misc]
                    for i in range(rgb_len // 3))
    mix_len = data[4 + rgb_len]
    rest = data[5 + rgb_len:]
    if mix_len % 2 or len(rest) != mix_len:
        raise ValueError("DiyProtocol mix length invalid")
    pairs = tuple((rest[2 * i], rest[2 * i + 1])
                  for i in range(mix_len // 2))
    return data[0], data[1], data[2], colours, pairs


def diy_protocol_legacy_bytes(diy_code: int, effect: int,
                              sub_effect: int, speed: int,
                              colours=(), mix_pairs=()) -> bytes:
    """``AbsMultipleController4Diy(DiyProtocol)`` payload (V0Old).

    Same fields as :func:`diy_protocol_bytes` but prefixed with
    the diy code byte: ``[diyCode, effect, subEffect, speed,
    rgbByteLen, RGB..., mixByteLen, pairs...]``, again with the
    reserved zero mix-length slot when there are no pairs.
    """
    return bytes((_byte(diy_code, "DIY code"),)) + diy_protocol_bytes(
        effect, sub_effect, speed, colours, mix_pairs)


# --- DiyConfig version selection (classes11, 91650c5 supplement) ----
#
# DiyConfig.Config.a(info): goods-type map first, then model map,
# else 0.  Version 1 selects DiyControllerNoEventV0Old, anything
# else DiyControllerNoEventV0 (Companion.b/c/d/e).  Identity fields
# are Info4BleIotDevice's, now named from its source: S() is the
# SKU (``model`` here), k() the goods type, F() field ``p`` which
# d1() assigns to BleIotInfo.pactType, E() field ``v`` assigned to
# pactCode, and Z() the hard-version string fed to OtaType.
# The six AbsGroupFactor goods keys omitted before review N3 are
# resolved from AbsGroupFactor.java (B1=136, z1=123, j2=176,
# f11z2=187, f8w2=178, c1=108) and ported below, so both maps are
# now the complete static-init maps: an unlisted goods+model pair
# really does take the APK default 0.  Selection still fails
# closed: when the winning rule needs an identity input the caller
# has not stated (SKU, pact, hard version) and it cannot be
# derived, DiyConfigUnresolvedError is raised instead of returning
# a usable guessed version.

class DiyConfigUnresolvedError(ValueError):
    """DiyConfig selection cannot be resolved from stated identity.

    Distinct from a resolved version: callers must not fall back
    to a guessed envelope when this is raised.
    """


#: No AbsGroupFactor goods keys remain unresolved (review N3);
#: kept exported so callers can assert completeness.
DIY_CONFIG_UNRESOLVED_GOODS_KEYS: tuple[str, ...] = ()

#: AbsGroupFactor constant -> goods type, for the six keys whose
#: values were missing before the 91650c5 supplement.
DIY_CONFIG_ABSGROUPFACTOR_GOODS: dict[str, int] = {
    "B1": 136, "z1": 123, "j2": 176,
    "f11z2": 187, "f8w2": 178, "c1": 108,
}

# NewRgb2TLUtil (classes9): SKU sets plus the sentinel pact pair.
# c = BleUtil.getUnsignedInt((byte)-1, (byte)-1) = 0xFFFF and
# d = BleUtil.getUnsignedByte((byte)-1) = 0xFF.
NEW_RGB2TL_SKUS: frozenset[str] = frozenset(
    ("H613B", "H613D", "H613A", "H613C", "H613E", "H613F"))
NEW_RGB2TL_BLE_IOT_SKUS: frozenset[str] = frozenset(
    ("H615A", "H615B", "H615C", "H615D", "H615E"))
NEW_RGB2TL_SENTINEL_PACT: tuple[int, int] = (0xFFFF, 0xFF)


def is_new_rgb2tl(sku: str | None, pact_type: int | None,
                  pact_code: int | None) -> bool:
    """``NewRgb2TLUtil.isNewRgb2TL(sku, pactType, pactCode)``."""
    return (sku in NEW_RGB2TL_SKUS
            and (pact_type, pact_code) == NEW_RGB2TL_SENTINEL_PACT)


def is_new_rgb2tl_4_ble_iot(sku: str | None, pact_type: int | None,
                            pact_code: int | None) -> bool:
    """``NewRgb2TLUtil.isNewRgb2TL4BleIot(sku, pactType, pactCode)``."""
    return (sku in NEW_RGB2TL_BLE_IOT_SKUS
            and (pact_type, pact_code) == NEW_RGB2TL_SENTINEL_PACT)


# OtaType (classes9) hard-version parsing.  parseHardVersion
# requires a 7-char "a.bb.cc" string; major "3" is FRK (minor
# selects the variant, anything unlisted is FRK_DEF).  The Telink
# and BK majors are Category.type_data_post / type_data_roadmap.
# Both are now supplied constants, not inferences: 7.6.21
# com/govee/base2home/community/circle/bean/Category.java:25-26
# (82657bd readiness evidence) defines type_data_post = "1" and
# type_data_roadmap = "2", so "2.01.01" is BK_01.
OTA_TELINK_MAJOR = "1"
OTA_BK_MAJOR = "2"
OTA_FRK_MAJOR = "3"
_OTA_FRK_MINORS = {
    "01": "FRK_01", "02": "FRK_02", "03": "FRK_03",
    "04": "FRK_AI", "06": "FRK_06", "07": "FRK_O7",
    "08": "FRK_O8",
}
_OTA_FRK_V1 = frozenset(
    ("FRK_01", "FRK_02", "FRK_03", "FRK_06", "FRK_O7", "FRK_O8",
     "FRK_DEF"))


def parse_ota_type(hard_version: str | None) -> str | None:
    """``OtaType.parseHardVersion``: enum name or ``None``.

    ``None``/empty/wrong-length/non-3-part input parses to
    ``None`` exactly as in the APK, so the predicates below are
    simply false for it -- that is resolved, not unresolved.

    Qualification (v0.7.4 review, Batch D): stricter than the APK
    on malformed input.  Java has no digit check and its split
    drops trailing empty parts, so "1.ab.cd" reads Telink and
    "1.02.0." reads 3 parts there; neither is a valid hardware
    identity, so only strict ``d.dd.dd`` ASCII digits qualify
    here and everything else is ``None``.
    """
    if not isinstance(hard_version, str):
        return None
    if re.fullmatch(r"[0-9]\.[0-9]{2}\.[0-9]{2}", hard_version) is None:
        return None
    parts = hard_version.split(".")
    major, minor = parts[0], parts[1]
    if major == OTA_TELINK_MAJOR:
        return "Telink"
    if major == OTA_BK_MAJOR:
        return "BK_01" if minor == "01" else None
    if major != OTA_FRK_MAJOR:
        return None
    return _OTA_FRK_MINORS.get(minor, "FRK_DEF")


def is_telink_ota(hard_version: str | None) -> bool:
    """``OtaType.isTelinkOta(hardVersion)``."""
    return parse_ota_type(hard_version) == "Telink"


def is_frk_ota_v1(hard_version: str | None) -> bool:
    """``OtaType.isFRKOtaV1(hardVersion)`` (FRK_AI excluded)."""
    return parse_ota_type(hard_version) in _OTA_FRK_V1


def is_bk_ota_v1(hard_version: str | None) -> bool:
    """``OtaType.isBKOtaV1(hardVersion)``."""
    return parse_ota_type(hard_version) == "BK_01"


#: goods type -> rule.  Goods 6 is put twice in the APK static
#: init; the second put (H6194/FRK rule) wins, as in a HashMap.
#: The six AbsGroupFactor keys (136/123/176/187/178 modern, 108
#: NewRgb2TL4BleIot) are included -- review N3.
DIY_CONFIG_GOODS_RULES: dict[int, str] = {
    17: "f_eq_10_old_else", 18: "f_eq_10_old_else",
    70: "modern", 73: "modern", 71: "modern", 74: "modern",
    75: "modern", 83: "modern", 204: "modern", 207: "modern",
    234: "modern", 175: "modern", 193: "modern",
    274: "modern", 275: "modern",
    136: "modern",      # AbsGroupFactor.B1 -> t0
    123: "modern",      # AbsGroupFactor.z1 -> x0
    176: "modern",      # AbsGroupFactor.j2 -> z0
    187: "modern",      # AbsGroupFactor.f11z2 -> B0
    178: "modern",      # AbsGroupFactor.f8w2 -> C0
    19: "f_ge_2_modern_else_old", 11: "f_ge_2_modern_else_old",
    21: "f_ge_2_modern_else_old",
    13: "f_le_1_old_else_modern", 24: "f_le_1_old_else_modern",
    25: "f1_e1_old_else_modern", 23: "f1_e1_old_else_modern",
    6: "h6194_frk_modern_else_old",
    2: "frk_or_bk_modern_else_old",
    20: "not_h6001_old_else_modern",
    1: "f_gt_1_modern_else_old",
    40: "new_rgb2tl_ble_iot_old_else_modern",
    108: "new_rgb2tl_ble_iot_old_else_modern",  # AbsGroupFactor.c1 -> S0
    12: "old", 16: "old",
    39: "new_rgb2tl_old_else_modern",
}

#: model -> rule.  The H6138..H6141 list models take the
#: f_eq_10 rule, except H614A/H614B/H614E which are re-put with
#: the Telink rule later in the static init (HashMap overwrite).
DIY_CONFIG_MODEL_RULES: dict[str, str] = {
    **{model: "f_eq_10_old_else" for model in (
        "H6138", "H6139", "H613B", "H613D", "H613A", "H613C",
        "H613E", "H613F", "H6141",
        "H6125", "H6126", "H6127", "H6161", "H6116", "H6145",
        "H6146", "H6147", "H6171", "H6102")},
    **{model: "telink_old_else_modern" for model in (
        "H614A", "H614B", "H614E", "H6109", "H6159", "H6110",
        "H6119")},
    **{model: "old" for model in (
        "H6185", "H6107", "H6105", "H6129", "H6188", "H6160",
        "H6114", "H6113", "H6181", "H6182", "H6104")},
    **{model: "f_ge_2_modern_else_old" for model in (
        "H6163", "H6117", "H61A8")},
}


def _diy_config_rule(rule: str, *, model: str | None,
                     pact_type: int | None, pact_code: int | None,
                     hard_version: str | None,
                     is_telink: bool | None,
                     is_frk: bool | None,
                     is_bk: bool | None,
                     is_new_rgb2tl_value: bool | None,
                     is_new_rgb2tl_ble_iot_value: bool | None) -> int:
    def unresolved(what: str):
        raise DiyConfigUnresolvedError(
            f"DiyConfig rule {rule} needs {what} stated explicitly; "
            "refusing to guess a version")

    def need_pact_type() -> int:
        if pact_type is None:
            unresolved("pactType (Info4BleIotDevice.F())")
        return pact_type  # type: ignore[return-value]

    def ota(explicit: bool | None, predicate, name: str) -> bool:
        derived = (predicate(hard_version)
                   if hard_version is not None else None)
        if explicit is not None and derived is not None \
                and explicit != derived:
            raise DiyConfigUnresolvedError(
                f"DiyConfig {name} stated as {explicit} but hard "
                f"version {hard_version!r} derives {derived}")
        if explicit is not None:
            return explicit
        if derived is not None:
            return derived
        unresolved(f"{name} or the hard version (Z())")

    def new_rgb(explicit: bool | None, skus, predicate,
                name: str) -> bool:
        if explicit is not None:
            return explicit
        if model is None:
            unresolved(f"{name} or the SKU (S())")
        if model not in skus:
            return False  # SKU set decides, pact irrelevant
        if pact_type is None or pact_code is None:
            unresolved(f"{name} or pactType/pactCode (F()/E())")
        return predicate(model, pact_type, pact_code)

    if rule == "modern":
        return 0
    if rule == "old":
        return 1
    if rule == "f_eq_10_old_else":
        return 0 if need_pact_type() == 10 else 1
    if rule == "f_ge_2_modern_else_old":
        return 0 if need_pact_type() >= 2 else 1
    if rule == "f_le_1_old_else_modern":
        return 1 if need_pact_type() <= 1 else 0
    if rule == "f_gt_1_modern_else_old":
        return 0 if need_pact_type() > 1 else 1
    if rule == "f1_e1_old_else_modern":
        if need_pact_type() != 1:
            return 0
        if pact_code is None:
            unresolved("pactCode (Info4BleIotDevice.E())")
        return 1 if pact_code == 1 else 0
    if rule == "telink_old_else_modern":
        return 1 if ota(is_telink, is_telink_ota,
                        "OtaType.isTelinkOta(Z())") else 0
    if rule == "frk_or_bk_modern_else_old":
        # Short-circuit only where the outcome is already decided.
        frk = ota(is_frk, is_frk_ota_v1, "OtaType.isFRKOtaV1(Z())") \
            if (is_frk is not None or hard_version is not None) else None
        if frk:
            return 0
        bk = ota(is_bk, is_bk_ota_v1, "OtaType.isBKOtaV1(Z())") \
            if (is_bk is not None or hard_version is not None) else None
        if bk:
            return 0
        if frk is False and bk is False:
            return 1
        unresolved("OtaType.isFRKOtaV1/isBKOtaV1 or the hard "
                   "version (Z())")
    if rule == "h6194_frk_modern_else_old":
        if model is not None and model != "H6194":
            return 1
        frk = ota(is_frk, is_frk_ota_v1, "OtaType.isFRKOtaV1(Z())") \
            if (is_frk is not None or hard_version is not None) else None
        if frk is False:
            return 1
        if model == "H6194" and frk:
            return 0
        unresolved("the SKU (S()) and OtaType.isFRKOtaV1(Z())")
    if rule == "not_h6001_old_else_modern":
        if model is None:
            unresolved("the SKU (S())")
        return 1 if model != "H6001" else 0
    if rule == "new_rgb2tl_old_else_modern":
        return 1 if new_rgb(is_new_rgb2tl_value, NEW_RGB2TL_SKUS,
                            is_new_rgb2tl,
                            "NewRgb2TLUtil.isNewRgb2TL") else 0
    if rule == "new_rgb2tl_ble_iot_old_else_modern":
        return 1 if new_rgb(is_new_rgb2tl_ble_iot_value,
                            NEW_RGB2TL_BLE_IOT_SKUS,
                            is_new_rgb2tl_4_ble_iot,
                            "NewRgb2TLUtil.isNewRgb2TL4BleIot") else 0
    raise ValueError(f"unknown DiyConfig rule {rule!r}")


def diy_config_version(goods_type: int | None = None,
                       model: str | None = None, *,
                       pact_type: int | None = None,
                       pact_code: int | None = None,
                       hard_version: str | None = None,
                       f_value: int | None = None,
                       e_value: int | None = None,
                       is_telink_ota: bool | None = None,
                       is_frk_ota_v1: bool | None = None,
                       is_bk_ota_v1: bool | None = None,
                       is_new_rgb2tl: bool | None = None,
                       is_new_rgb2tl_ble_iot: bool | None = None) -> int:
    """``DiyConfig.Config.a``: 1 = V0Old envelope, 0 = V0 envelope.

    Goods map wins over model map, exactly as traced; with both
    maps complete (review N3) an unlisted goods+model pair takes
    the APK default 0.  ``model`` is the SKU S(), ``pact_type`` /
    ``pact_code`` are F()/E() (``f_value``/``e_value`` are legacy
    aliases), ``hard_version`` is Z().  Predicate booleans may be
    stated directly or derived from SKU+pact / hard version;
    a stated boolean contradicting the derived one, a missing
    input the winning rule needs, or an unstated SKU when the
    goods type misses (the model map might still win) raises
    :class:`DiyConfigUnresolvedError` -- never a guessed version.
    """
    if goods_type is not None and type(goods_type) is not int:
        raise DiyConfigUnresolvedError(
            f"goods type must be an int, got {goods_type!r}")
    for alias, value, name in ((f_value, pact_type, "pact_type"),
                               (e_value, pact_code, "pact_code")):
        if alias is not None and value is not None and alias != value:
            raise DiyConfigUnresolvedError(
                f"conflicting {name} values {value!r} and {alias!r}")
    if pact_type is None:
        pact_type = f_value
    if pact_code is None:
        pact_code = e_value
    rule = None
    if goods_type is not None:
        rule = DIY_CONFIG_GOODS_RULES.get(goods_type)
    if rule is None:
        if model is None:
            raise DiyConfigUnresolvedError(
                "DiyConfig selection needs the SKU (S()) when the "
                f"goods type {goods_type!r} has no goods rule; "
                "the model map might still select the legacy "
                "envelope, so no version is guessed")
        rule = DIY_CONFIG_MODEL_RULES.get(model)
    if rule is None:
        return 0
    return _diy_config_rule(
        rule, model=model, pact_type=pact_type, pact_code=pact_code,
        hard_version=hard_version, is_telink=is_telink_ota,
        is_frk=is_frk_ota_v1, is_bk=is_bk_ota_v1,
        is_new_rgb2tl_value=is_new_rgb2tl,
        is_new_rgb2tl_ble_iot_value=is_new_rgb2tl_ble_iot)


def build_diy_protocol_upload_frames(version: int, diy_code: int,
                                     effect: int, sub_effect: int,
                                     speed: int, colours=(),
                                     mix_pairs=()) -> tuple[bytes, ...]:
    """``DiyConfig.Companion.b``: DiyProtocol -> V0Old or V0 frames.

    Version 1: legacy A1 packetizer, command 2
    (``MultipleDiyController``), payload prefixed with the diy
    code.  Otherwise: A3 multi-frame, command 4
    (``MultipleDiyControllerV1``), ``DiyProtocol.toBytes`` payload.
    No FE prefix / 120 ms delay here -- those belong to the
    Share0x00/AdvancedMix overloads (Companion.d/e), whose payload
    serializers were not supplied.
    """
    if version == 1:
        payload = diy_protocol_legacy_bytes(
            diy_code, effect, sub_effect, speed, colours, mix_pairs)
        return build_legacy_multi_frames(payload, 2)
    payload = diy_protocol_bytes(effect, sub_effect, speed,
                                 colours, mix_pairs)
    return multi_v1_frames(payload, 4)

def build_diy_protocol_upload_frames_for_identity(
        diy_code: int, effect: int, sub_effect: int, speed: int,
        colours=(), mix_pairs=(), *, goods_type: int | None = None,
        model: str | None = None, pact_type: int | None = None,
        pact_code: int | None = None,
        hard_version: str | None = None) -> tuple[bytes, ...]:
    """Per-SKU selection gate: DiyConfig version, then envelope.

    This is the eligible caller wiring for the selector: the
    envelope is chosen only from stated identity (goods/SKU/
    pact/hard version).  Unresolved selection raises
    :class:`DiyConfigUnresolvedError` and no frames are emitted,
    rather than uploading through a guessed envelope.  It does
    not by itself claim any SKU's DIY caller/session support.
    """
    version = diy_config_version(
        goods_type, model, pact_type=pact_type, pact_code=pact_code,
        hard_version=hard_version)
    return build_diy_protocol_upload_frames(
        version, diy_code, effect, sub_effect, speed, colours,
        mix_pairs)


@dataclass(frozen=True, slots=True)
class DiyUploadRoute:
    """One traced ``DiyControllerNoEventVx`` envelope."""

    controller: str
    packetizer: str  # "legacy_a1" | "multi_v1_a3" | "absent"
    command: int | None
    payload_source: str
    blocker: str = ""


#: Envelopes traced in controllers-7.6.21 + the f175b9e supplement.
#: ``command=None`` now means only that the command byte is chosen
#: by a caller/subclass at runtime (named in ``blocker``) -- the
#: parameterised builders below emit those envelopes once the
#: caller states the choice.  No route is "class not supplied"
#: any more (review N2).
DIY_UPLOAD_ROUTES: tuple[DiyUploadRoute, ...] = (
    DiyUploadRoute("DiyControllerNoEventV0Old", "legacy_a1", 2,
                   "MultipleDiyController; DiyProtocol payload with "
                   "diy-code prefix (diy_protocol_legacy_bytes) or "
                   "caller raw bytes"),
    DiyUploadRoute("DiyControllerNoEventV0", "multi_v1_a3", 4,
                   "MultipleDiyControllerV1; DiyProtocol.toBytes "
                   "(diy_protocol_bytes) or caller raw bytes"),
    DiyUploadRoute("DiyControllerNoEventV1", "multi_v1_a3", 3,
                   "MultiDiyGraffitiController.getCommandType()==3; "
                   "payload is DiyGraffiti.b() effect bytes",
                   "DiyGraffiti payload serializer + per-SKU selection"),
    DiyUploadRoute("DiyControllerNoEventV2", "multi_v1_a3", None,
                   "DiyTemplate.a()/b() -> AbsMultipleControllerV14"
                   "DiyTemplate subclass (see DIY_TEMPLATE_CONTROLLERS)",
                   "DiyTemplate subclass selection for the SKU"),
    DiyUploadRoute("DiyControllerNoEventV3", "multi_v1_a3", 3,
                   "MultiDiyGraffitiControllerV2; DiyGraffitiV2.g() "
                   "painted bytes",
                   "per-SKU selection (payload grammar wired for "
                   "H607C in richer_light_upload_protocol)"),
    DiyUploadRoute("DiyControllerNoEventV3_1", "multi_v1_a3", 87,
                   "MultiDiyGraffitiControllerV3; DiyGraffitiV2.g() "
                   "painted bytes",
                   "per-SKU selection between V3 and V3_1"),
    DiyUploadRoute("DiyControllerNoEventV3_2", "multi_v1_a3", None,
                   "caller-supplied AbsMultipleControllerV14DiyTemplate "
                   "subclass (see DIY_TEMPLATE_CONTROLLERS)",
                   "template subclass selection for the SKU"),
    DiyUploadRoute("DiyControllerNoEventV4", "multi_v1_a3", None,
                   "DiyStudio.e() -> AbsMultipleControllerV14DiyTemplate "
                   "subclass (see DIY_TEMPLATE_CONTROLLERS)",
                   "DiyStudio subclass selection for the SKU"),
    DiyUploadRoute("DiyControllerNoEventV6", "multi_v1_a3", 9,
                   "MultiDiyGraffitiControllerV1; DiyGraffitiV3.a() "
                   "effect bytes",
                   "DiyGraffitiV3 payload serializer + per-SKU selection"),
    DiyUploadRoute("DiyControllerNoEventV7", "multi_v1_a3", None,
                   "MultipleDiyV3Controller (command 91/92) or "
                   "MultipleDiyInScenesController (other command "
                   "bytes); DiySendData effect bytes",
                   "caller-supplied diyCommandType byte for the SKU "
                   "(build_diy_v7_frames)"),
)

#: ``AbsMultipleControllerV14DiyTemplate`` subclasses in the traces:
#: name -> (command, strips_first_payload_byte).  The V2 template
#: controller's ``g()`` drops payload byte 0 before packetizing.
DIY_TEMPLATE_CONTROLLERS: dict[str, tuple[int, bool]] = {
    "MultiDiyTempalteController": (2, False),
    "MultiDiyTempalteControllerV2": (10, True),
    "MultiDiyTempalteController4Rgb": (1, False),
}


def build_diy_upload_frames(controller: str, payload: bytes) -> tuple[bytes, ...]:
    """Frames for a traced DIY envelope with a caller payload.

    Refuses only routes whose command byte is a runtime caller
    choice (use the parameterised builders for those), rather
    than guessing an envelope.
    """
    for route in DIY_UPLOAD_ROUTES:
        if route.controller == controller:
            if route.command is None:
                raise ValueError(
                    f"{controller} command is a caller choice: "
                    f"{route.blocker}")
            if route.packetizer == "legacy_a1":
                return build_legacy_multi_frames(payload, route.command)
            return multi_v1_frames(payload, route.command)
    raise ValueError(f"unknown DIY controller {controller!r}")


def build_diy_template_frames(template_controller: str,
                              payload: bytes) -> tuple[bytes, ...]:
    """V2/V3_2/V4 envelope once the template subclass is stated."""
    if template_controller not in DIY_TEMPLATE_CONTROLLERS:
        raise ValueError(
            f"unknown DIY template controller {template_controller!r}")
    command, strips_first = DIY_TEMPLATE_CONTROLLERS[template_controller]
    payload = bytes(payload)
    if strips_first:
        if not payload:
            raise ValueError(
                "MultiDiyTempalteControllerV2 needs a first byte to strip")
        payload = payload[1:]
    return multi_v1_frames(payload, command)


def diy_v7_ack_index(command: int) -> int:
    """Reply byte that must be 0 for a V7 upload ack.

    Command 91/92 goes through ``MultipleDiyV3Controller``
    (``AbsMultipleControllerV3.j``: ``value[3] == 0``); any other
    command byte goes through ``MultipleDiyInScenesController``
    (``AbsMultipleControllerV1.j`` with default ``q() == 2``:
    ``value[2] == 0``).
    """
    _byte(command, "V7 diy command type")
    return 3 if command in (91, 92) else 2


def build_diy_v7_frames(payload: bytes,
                        command: int) -> tuple[bytes, ...]:
    """``DiyControllerNoEventV7`` envelope for a stated command byte.

    Both branches packetize as A3 ``makeSendBytesV1`` with the
    caller-supplied diyCommandType as the comm byte; they differ
    only in controller class / ack byte (see
    :func:`diy_v7_ack_index`).  Which command byte a SKU uses is
    caller evidence that must be stated, never inferred.
    """
    _byte(command, "V7 diy command type")
    if not payload:
        raise ValueError("V7 effect bytes must not be empty")
    return multi_v1_frames(bytes(payload), command)


def build_multiple_diy_in_scenes_frames(payload_source: str,
                                        payload: bytes
                                        ) -> tuple[bytes, ...]:
    """``MultipleDiyInScenesController`` constructor forms.

    ``payload_source`` names the traced constructor: ``graffiti``
    (DiyGraffiti.b(), command 3), ``graffiti_v3`` (DiyGraffitiV3.a(),
    command 9), ``diy_protocol`` (DiyProtocol.toBytes, command 4)
    or ``raw`` (effect bytes, command 9).  The explicit-command
    constructor is :func:`build_diy_v7_frames`' non-91/92 branch.
    """
    commands = {"graffiti": 3, "graffiti_v3": 9,
                "diy_protocol": 4, "raw": 9}
    if payload_source not in commands:
        raise ValueError(f"unknown InScenes payload source {payload_source!r}")
    if not payload:
        raise ValueError("InScenes effect bytes must not be empty")
    return multi_v1_frames(bytes(payload), commands[payload_source])


# --- R2A80/R2A81 uneven segment groups --------------------------------

#: Exact uneven brightness groups preserved in the omitted row.
R2A80_SEGMENT_GROUPS: tuple[tuple[int, ...], ...] = (
    (0, 1, 2), (3, 4, 5, 6), (7, 8, 9), (10, 11, 12, 13))


def segment_group_for(segment: int) -> int:
    """Group index for an R2A80/R2A81 segment (0..13)."""
    for index, group in enumerate(R2A80_SEGMENT_GROUPS):
        if segment in group:
            return index
    raise ValueError(f"segment {segment!r} outside R2A80/R2A81 0..13")


# --- Remaining-queue registry (groups 2-8) ----------------------------

@dataclass(frozen=True, slots=True)
class QueueItem:
    """One remaining-queue item: done here, or one exact blocker."""

    item: str
    status: str  # "done" | "blocked" | "partial"
    detail: str
    single_artifact: str = ""


QUEUE_REGISTRY: tuple[QueueItem, ...] = (
    # Group 2 -- gateway / RF / camera / plug / climate acquisition.
    # No class for any of these exists in the supplied traces
    # (grep of all 616 files: only H5901 classes match a named SKU).
    QueueItem("H5040/H5041/R5044 gateway", "blocked",
              "no traced sub-device info-read controller; sibling "
              "H5042/H5043/H5044 layouts must not be inherited",
              "BLE capture of app connecting outside pairing: "
              "advertisement, GATT UUIDs, frames, firmware"),
    QueueItem("H5054 leak", "blocked",
              "433 MHz leaf via H5040; cloud-push shape only",
              "H5040 gateway-local capture or SDR/rtl_433 decode"),
    QueueItem("H5023/H5024 contacts/motion", "blocked",
              "433 MHz leaves via H5040, needBle=false",
              "H5040 gateway-local capture reading a bound leaf, "
              "or rtl_433-style RF decode"),
    QueueItem("H5026 camera/motion", "blocked",
              "Wi-Fi camera; no local motion/photo caller traced",
              "LAN capture of app receiving motion/photos locally, "
              "or APK caller naming transport + serializer"),
    QueueItem("H5081 plug", "blocked",
              "no local caller/serializer in evidence; account lane "
              "is not a local route",
              "LAN-API response from a real H5081 (would contradict "
              "manual/wiki; firmware must be recorded)"),
    QueueItem("H5210 climate", "blocked",
              "no advertisement/GATT caller; sibling layouts must "
              "not be inherited by name",
              "raw advertisement + scan-response capture with "
              "displayed temp/humidity/battery + firmware"),
    # Group 3/4 -- meat probes / motion.
    QueueItem("H5192/H5194 local BLE", "blocked",
              "account-AWS pull helpers only; not direct/local BLE",
              "APK direct-BLE caller trace or BLE capture of app "
              "reading probes without account transport"),
    QueueItem("H5129 motion", "blocked",
              "settings wired; motion advertisement layout unproven, "
              "climate payload disputed",
              "advertisement captures across idle/motion/light states "
              "with hardware/firmware versions"),
    # Group 5 -- zones/effects.
    QueueItem("H1250 zones", "blocked",
              "whole-light LAN only; 0x50 payload has no local "
              "transport wrapper/selector/ACK",
              "LAN/BLE capture of app driving zones locally"),
    QueueItem("H1880 zones/effects", "blocked",
              "whole-light LAN (official guide) only; guide documents "
              "no zone/effect commands",
              "advertisement identity + app BLE/LAN session capture "
              "exercising projector zone/effect controls"),
    QueueItem("H601F zones", "blocked",
              "native Matter route; cloud segmentation is not local",
              "Matter commissioning/endpoint dump (confirms Matter "
              "route only; no LAN/BLE route is created)"),
    # Group 6 -- named partial profiles.
    QueueItem("H1162 sync box beyond power", "blocked",
              "power wired; no caller/serializer for group/member/"
              "music/standby/battery in supplied traces",
              "BLE capture of app pairing/controlling H1162"),
    QueueItem("R16D0 walk/tint", "partial",
              "exact (2,1) row + kelvin_tint + gradual already in "
              "r16d0_protocol; richer walk acquisition unproven",
              "AC status capture from a real R16D0 (pact 2,1) "
              "showing walk/tint TLVs beyond color_group/gradual"),
    QueueItem("R2A80/R2A81 gradual", "done",
              "gradual serializer traced here (33 A3); uneven groups "
              "exact in R2A80_SEGMENT_GROUPS; profile wired in "
              "const.py (goods327 pact_h6099, pacts 1,1/2,1, "
              "verified-readback switch; f175b9e queue pass)",
              "none for gradual; segment-brightness semantics "
              "beyond validated groups remain unproven"),
    QueueItem("R2A80/R2A81 scenes/music/status", "blocked",
              "82657bd queue re-check of pact_h6099 Support.java "
              "(investigation packet, old-7.5.30 classes8): goods327 "
              "scenes op set is {0,1,2,3} and isMultiScenesV1 builds "
              "via ScenesM catalogue + ScenesOp.parseSceneV1, but the "
              "goods327 scene catalogue itself is not supplied; "
              "isSupportNewMusicMode is goods273/253 only, so new "
              "device music is negatively evidenced for goods327, "
              "not merely unproven; no wider status grammar traced",
              "ScenesM scene catalogue rows for goods327/R2A80/R2A81 "
              "(single artifact for scenes; music needs a caller "
              "contradicting isSupportNewMusicMode, status needs "
              "the goods327 status grammar)"),
    QueueItem("R6842 Kelvin", "blocked",
              "0d_nocct parse, no CT serializer; generic "
              "MultipleColorTemStripController (A3 cmd 64) takes a "
              "caller-built payload, not a Kelvin layout",
              "exact CT serializer/caller for goods381 h6840"),
    QueueItem("H3010-H3013 beyond power/brightness", "blocked",
              "goods411 static RGB/CT/segment form not in wire map",
              "app-traced static form for goods411"),
    QueueItem("H7106/H7112/H7149 beyond power", "blocked",
              "no appliance classes in supplied traces; H7149 "
              "rhythm write only",
              "exact APK serializer trace per model (dex package "
              "outside the supplied extract)"),
    QueueItem("H613G/H6192 secret-key session", "partial",
              "secret-key read/check frames + reply parser traced "
              "here; light-coordinator session + profile wiring "
              "remain (const/coordinator, parallel-owned)",
              "caller trace naming command-byte override + frame-"
              "encryption version for stringlightv2"),
    # Group 7 -- richer uploads / device music / native settings.
    QueueItem("native settings serializers", "done",
              "delay-close, auto-time, energy-saving, light-"
              "indicator, without-interrupt, worry-free payload, "
              "volume, logo, main-switch, sync-time, sleep, wake, "
              "on/off-memory (65/66), gradual -- byte-exact from "
              "traced controllers; per-SKU caller wiring still "
              "needs the settings caller classes (checked: not in "
              "the f175b9e supplement either)"),
    QueueItem("prompt-tone/guide-light", "blocked",
              "command bytes 55/56 + events traced; no controller "
              "class in traces or f175b9e supplement (checked), "
              "payload layout unknown",
              "PromptTone/GuideLight controller class from the "
              "full APK decompile (single exact artifact)"),
    QueueItem("device-resident music upload", "partial",
              "MultiMusicController payload + A3 cmd65 envelope, "
              "MultipleController4Music V2 two-comm-byte envelope "
              "([65, musicCode]) and all 19 supplied concrete "
              "AbsNewMusicEffect serializers traced here; 17 "
              "effects / 5 SKUs runtime-wired ACK-required "
              "(device_music_protocol); selector/sensitivity "
              "serializer now exact too (SubModeAbsMusic subtype "
              "22 + ModeControllerNoEvent cmd5, frames-only in "
              "device_music_protocol.build_music_selector_frame); "
              "phone audio excluded",
              "caller trace binding SubModeAbsMusic (or another "
              "ISubMode) to a named wired SKU + sensitivity range; "
              "dispatch classes in NEW_MUSIC_DISPATCH still need "
              "their own toBytes classes; no music readback "
              "grammar for the wired SKUs"),
    QueueItem("richer DIY upload envelopes", "partial",
              "legacy A1 + A3 envelopes for V0Old/V0/V1(cmd3)/V3/"
              "V3_1/V6, parameterised V2/V3_2/V4 template and V7 "
              "(91/92 vs InScenes) envelopes, DiyProtocol.toBytes "
              "+ legacy diy-code form, and DiyConfig goods/model "
              "version selection traced here (DIY_UPLOAD_ROUTES); "
              "no SKU coverage claimed",
              "per-SKU controller/command selection caller "
              "(DiyTemplate/DiyStudio/DiySendData producers, "
              "DiyGraffiti/DiyGraffitiV3 payload serializers); "
              "DiyConfig goods/model selection incl. the six "
              "AbsGroupFactor keys and OtaType/NewRgb2TLUtil "
              "predicates is ported and fail-closed (N3) and the "
              "BK major is supplied (Category.type_data_roadmap="
              "\"2\", 82657bd evidence), so selection itself is "
              "no longer the blocker -- the missing piece is the "
              "runtime caller identity (goods/pact/hard-version "
              "per profile) plus producer trace"),
    # Group 8 -- unmatched / generic.
    QueueItem("49 unmatched omitted", "blocked",
              f"{len(OMITTED_UNMATCHED_49)} SKUs with no exact "
              "generated row; none appears in supplied traces",
              "exact goods/pact/class/session evidence per SKU"),
    QueueItem("369 catalogue-derived generic profiles", "blocked",
              "declared path is not full coverage; generic commands "
              "are not exact-SKU APK proof (374 before the five "
              "device-music profiles left the catalogue row)",
              "per-SKU pact qualification + traced caller before "
              "claiming richer coverage"),
)
