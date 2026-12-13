"""APK-traced controller serializers (7.6.21 classes10, batch-queue).

Evidence: the supplied readable traces in
``apk-traces/controllers-7.6.21`` + ``comm-7.6.21`` (616 files).
Every builder below names its traced class; payload layouts are
copied from those classes' ``q()``/constructor byte arrays, and
parsers from their ``parseValidBytes``.  Nothing here invents a
per-SKU caller: these are the exact generic controller frames the
APK sends once a caller has selected the controller.  Which SKUs
select which controller is *not* in the supplied traces (no caller
classes were supplied), so no SKU is claimed here -- see
:data:`QUEUE_REGISTRY` for the per-item caller blockers.  Wiring a
frame into a profile/coordinator requires that exact caller
evidence and is deliberately not done in this module.

Frame shape (``AbsSingleController``): write proType ``0x33``,
read proType ``0xAA``, one command byte, payload zero-padded to
19 bytes, XOR checksum in byte 19.  Read replies carry the valid
bytes from offset 2; write replies report success as
``value[2] == 0``.
"""

from __future__ import annotations

from dataclasses import dataclass

from .omitted_investigation import OMITTED_UNMATCHED_49
from .richer_light_upload_protocol import multi_v1_frames

__all__ = [
    "DIY_UPLOAD_ROUTES",
    "QUEUE_REGISTRY",
    "R2A80_SEGMENT_GROUPS",
    "QueueItem",
    "build_auto_time",
    "build_delay_close",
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
    "frame20",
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


def build_music_companion_frames(effect_bytes: bytes) -> tuple[bytes, ...]:
    """``MultipleController4Music`` companion upload: A3, command 65.

    The controller wraps caller-supplied ``effect.toBytes()``
    (``AbsNewMusicEffect`` was not supplied, so the effect payload
    serializer remains the blocker for H1771/H1AB2); sensitivity is
    stored on the controller but is *not* in the wire payload.
    This removes the previous "companion upload absent" blocker at
    the envelope level only.
    """
    if not effect_bytes:
        raise ValueError("music companion effect bytes must not be empty")
    return multi_v1_frames(bytes(effect_bytes), 65)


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


@dataclass(frozen=True, slots=True)
class DiyUploadRoute:
    """One traced ``DiyControllerNoEventVx`` envelope."""

    controller: str
    packetizer: str  # "legacy_a1" | "multi_v1_a3" | "absent"
    command: int | None
    payload_source: str
    blocker: str = ""


#: Envelopes traced in controllers-7.6.21.  Payload serializers
#: (DiyProtocol.toBytes, graffiti effect bytes) were not supplied,
#: so every route still needs its exact payload caller per SKU.
DIY_UPLOAD_ROUTES: tuple[DiyUploadRoute, ...] = (
    DiyUploadRoute("DiyControllerNoEventV0Old", "legacy_a1", 2,
                   "MultipleDiyController (AbsMultipleController4Diy)"),
    DiyUploadRoute("DiyControllerNoEventV0", "multi_v1_a3", 4,
                   "MultipleDiyControllerV1"),
    DiyUploadRoute("DiyControllerNoEventV1", "multi_v1_a3", None,
                   "MultiDiyGraffitiController (base command not in traces)",
                   "base MultiDiyGraffitiController.getCommandType body"),
    DiyUploadRoute("DiyControllerNoEventV2", "multi_v1_a3", None,
                   "AbsMultipleControllerV14DiyTemplate subclass",
                   "exact template subclass + command for the SKU"),
    DiyUploadRoute("DiyControllerNoEventV3", "multi_v1_a3", 3,
                   "MultiDiyGraffitiControllerV2"),
    DiyUploadRoute("DiyControllerNoEventV3_1", "multi_v1_a3", 87,
                   "MultiDiyGraffitiControllerV3"),
    DiyUploadRoute("DiyControllerNoEventV3_2", "multi_v1_a3", None,
                   "AbsMultipleControllerV14DiyTemplate",
                   "exact template subclass + command for the SKU"),
    DiyUploadRoute("DiyControllerNoEventV4", "multi_v1_a3", None,
                   "AbsMultipleControllerV14DiyTemplate subclass",
                   "exact template subclass + command for the SKU"),
    DiyUploadRoute("DiyControllerNoEventV6", "multi_v1_a3", 9,
                   "MultiDiyGraffitiControllerV1"),
    DiyUploadRoute("DiyControllerNoEventV7", "absent", None,
                   "MultipleDiyV3Controller / MultipleDiyInScenesController",
                   "MultipleDiyV3Controller class (not supplied)"),
)


def build_diy_upload_frames(controller: str, payload: bytes) -> tuple[bytes, ...]:
    """Frames for a traced DIY envelope with a caller payload.

    Refuses routes whose command/packetizer is not traced, rather
    than guessing an envelope.
    """
    for route in DIY_UPLOAD_ROUTES:
        if route.controller == controller:
            if route.command is None or route.packetizer == "absent":
                raise ValueError(
                    f"{controller} envelope is not fully traced: "
                    f"{route.blocker}")
            if route.packetizer == "legacy_a1":
                return build_legacy_multi_frames(payload, route.command)
            return multi_v1_frames(payload, route.command)
    raise ValueError(f"unknown DIY controller {controller!r}")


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
    QueueItem("R2A80/R2A81 gradual", "partial",
              "gradual serializer traced here (33 A3); uneven groups "
              "exact in R2A80_SEGMENT_GROUPS; profile wiring is in "
              "const.py (parallel F3 batch owns exact-pact section)",
              "exact caller evidence that goods327/pact_h6099 "
              "selects GradualChangeBleWifiController"),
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
              "traced controllers; per-SKU caller wiring blocked "
              "on caller classes (not supplied)"),
    QueueItem("prompt-tone/guide-light", "blocked",
              "command bytes 55/56 + events traced; no controller "
              "class supplied, payload layout unknown",
              "PromptTone/GuideLight controller class from APK"),
    QueueItem("device-resident music upload", "partial",
              "MultiMusicController payload + A3 cmd65 envelope and "
              "MultipleController4Music companion envelope traced "
              "here; phone audio excluded",
              "AbsNewMusicEffect.toBytes serializer + per-SKU "
              "sub-mode caller"),
    QueueItem("richer DIY upload envelopes", "partial",
              "legacy A1 packetizer + V0/V3/V3_1/V6 A3 commands "
              "traced here (DIY_UPLOAD_ROUTES); H705A branch left "
              "to F5 batch",
              "DiyProtocol.toBytes / graffiti payload serializer + "
              "per-SKU controller selection"),
    # Group 8 -- unmatched / generic.
    QueueItem("49 unmatched omitted", "blocked",
              f"{len(OMITTED_UNMATCHED_49)} SKUs with no exact "
              "generated row; none appears in supplied traces",
              "exact goods/pact/class/session evidence per SKU"),
    QueueItem("374 catalogue-derived generic profiles", "blocked",
              "declared path is not full coverage; generic commands "
              "are not exact-SKU APK proof",
              "per-SKU pact qualification + traced caller before "
              "claiming richer coverage"),
)
