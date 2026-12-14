"""Device-resident music upload registry (Queue-A, 2026-12-13).

Evidence: APK 7.6.21 supplement concrete ``AbsNewMusicEffect``
subclasses whose class/package names name their SKU
(``ble/music/h6057/*``, ``h6078/*``, ``h7033/*``, ``h7037/*``,
``DangYangMusic4H610B``), each class's ``getMusicCode()`` and
``makeDefParams()`` default fields, ``AbsNewMusicEffect.makeDefColors``
(the 7 default colours), and the traced
``MultipleController4Music`` upload controller (A3 multi-frame,
command 65, comm bytes ``[65, musicCode]``; ACK is
``AbsMultipleControllerV2.j``: reply ``value[3] == 0``).

Honest boundary: the upload is the complete device-resident
effect the APK builds once a caller selects the class.  The
selector/sensitivity serializer IS now traced exactly
(``SubModeAbsMusic`` subtype 22 + ``ModeControllerNoEvent``
command 5, composed after the upload by
``MusicModeComposeController``; see
:func:`build_music_selector_frame`), but no supplied caller binds
that sub-mode to any of the five wired SKUs -- the compose
controller takes whatever ``ISubMode`` the (unsupplied) caller
put on ``MultipleController4Music`` -- so the selector stays
frames-only and is never sent at runtime.  Sensitivity is not in
the upload payload.  No status readback of the active music
effect is evidenced for these SKUs, so runtime state is "last
effect whose upload the device ACKed", never observed state.
Phone-microphone audio is excluded.  H705A classes (CuiCan 49 / LiuYing 81) are
registered as frames-only in :data:`FRAMES_ONLY_EFFECTS`: its
speculative-grammar ACK parser reads status at byte 2, which
contradicts the V2 music ACK at byte 3, so no runtime path is
claimed for H705A until that single artifact is resolved.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .apk_traced_controllers import (
    build_music_companion_frames,
    frame20,
    dangyang_music_bytes,
    default_music_colours,
    h6057_music_bytes,
    only_colours_music_bytes,
)

__all__ = [
    "DEVICE_MUSIC_EFFECTS",
    "FRAMES_ONLY_EFFECTS",
    "DeviceMusicEffect",
    "build_device_music_frames",
    "build_music_selector_frame",
    "device_music_effect",
    "parse_music_selector_valid_bytes",
    "is_device_music_frame",
    "parse_device_music_ack",
]


@dataclass(frozen=True, slots=True)
class DeviceMusicEffect:
    """One concrete APK music class bound to its named SKU."""

    sku: str
    slug: str
    class_name: str
    music_code: int  # signed, as getMusicCode() returns it
    family: str  # only_colours | h6057 | dangyang
    # Exact makeDefParams() field defaults (not serializer defaults:
    # e.g. H6057 YueDong sets dreamEffect=1 where the family
    # serializer default is 0).
    defaults: tuple[tuple[str, int], ...] = field(default=())

    @property
    def wire_code(self) -> int:
        return self.music_code & 0xFF


def _h6057(slug: str, class_name: str, code: int, dream: int) -> DeviceMusicEffect:
    # AbsNewMusicEffect4H6057 field defaults subEffect=1 (soft),
    # direction=0 (up); makeDefParams overrides dreamEffect per class.
    return DeviceMusicEffect(
        "H6057", slug, class_name, code, "h6057",
        (("sub_effect", 1), ("dream_effect", dream), ("direction", 0)),
    )


def _only(sku: str, slug: str, class_name: str, code: int) -> DeviceMusicEffect:
    return DeviceMusicEffect(sku, slug, class_name, code, "only_colours")


#: Runtime-wired per-SKU effects (catalogue H617A-grammar profiles,
#: whose A3/41 ACK reads status at byte 3, matching the V2 music
#: controller).  Order is the select-entity option order.
DEVICE_MUSIC_EFFECTS: dict[str, tuple[DeviceMusicEffect, ...]] = {
    "H6057": (
        _h6057("yuedong", "H6057MusicYueDong", 51, 1),
        _h6057("jiezou", "H6057MusicJieZou", 56, 0),
        _h6057("nengliang", "H6057MusicNengLiang", 57, 0),
        _h6057("pinpu", "H6057MusicPinPu", 84, 1),
        _h6057("caihui", "H6057MusicCaiHui", 85, 0),
        _h6057("guangbo", "H6057MusicGuangBo", 99, 1),
        _h6057("pugongying", "H6057MusicPuGongYing", 100, 1),
    ),
    "H6078": (
        _only("H6078", "yuedong", "YueDongMusic4H6078", 72),
        _only("H6078", "pinpu", "PinPuMusic4H6078", 84),
        _only("H6078", "caihui", "CaiHuiMusic4H6078", 85),
        _only("H6078", "jiaoti", "JiaoTiMusic4H6078", 98),
        _only("H6078", "liusha", "LiuShaMusic4H6078", 105),
    ),
    "H7033": (
        _only("H7033", "tanqiu", "TanQiuMusicH7033", 91),
        _only("H7033", "jianshan", "JianShanMusicH7033", 92),
    ),
    "H7037": (
        _only("H7037", "shanshuo", "ShanShuoMusicH7037", -113),
        _only("H7037", "chuansuo", "ChuanSuoMusicH7037", -114),
    ),
    "H610B": (
        DeviceMusicEffect(
            "H610B", "dangyang", "DangYangMusic4H610B", 58, "dangyang",
            (("direction", 0),),
        ),
    ),
}

#: Serializer-evidenced but not runtime-wired (see module docstring).
FRAMES_ONLY_EFFECTS: dict[str, tuple[DeviceMusicEffect, ...]] = {
    "H705A": (
        _only("H705A", "cuican", "CuiCanMusic4H705a", 49),
        _only("H705A", "liuying", "LiuYingMusic4H705a", 81),
    ),
}


def device_music_effect(sku: str, slug: str) -> DeviceMusicEffect:
    """Exact registry lookup; unknown SKU/slug is refused, never guessed."""
    for effect in DEVICE_MUSIC_EFFECTS.get(sku, ()):
        if effect.slug == slug:
            return effect
    raise ValueError(f"{sku} has no evidenced device-music effect {slug!r}")


def build_device_music_frames(
    effect: DeviceMusicEffect,
    colours: tuple[tuple[int, int, int], ...] | None = None,
) -> tuple[bytes, ...]:
    """Complete ``MultipleController4Music`` upload for one effect.

    Colours default to ``makeDefColors`` exactly as
    ``makeDefParams`` sets them; field defaults are the class's
    own ``makeDefParams`` values from the registry.
    """
    palette = default_music_colours() if colours is None else colours
    fields = dict(effect.defaults)
    if effect.family == "h6057":
        body = h6057_music_bytes(palette, **fields)
    elif effect.family == "dangyang":
        # makeDefParams: direction=0, centre CENTER (3, 8), shape=0;
        # centre/shape only reach the wire for direction 4/5.
        body = dangyang_music_bytes(palette, **fields)
    elif effect.family == "only_colours":
        if fields:
            raise ValueError(f"{effect.class_name} takes colours only")
        body = only_colours_music_bytes(palette)
    else:  # pragma: no cover - registry is closed
        raise ValueError(f"unknown music family {effect.family!r}")
    return build_music_companion_frames(effect.music_code, body)


def _xor_ok(frame: bytes) -> bool:
    checksum = 0
    for byte in frame:
        checksum ^= byte
    return checksum == 0


def is_device_music_frame(
    frame: bytes, effects: tuple[DeviceMusicEffect, ...]
) -> bool:
    """Packet-gate shape check for one upload frame of ``effects``.

    First frame must be ``A3 00 01 <count> 41 <musicCode> ...``
    with a code the profile declares; continuation frames are
    ``A3 <index|FF> ...`` (they carry no code, so the coordinator
    additionally revalidates the exact frame sequence against the
    registry before writing).  Zero padding/XOR must hold.
    """
    if not effects or len(frame) != 20 or frame[0] != 0xA3 or not _xor_ok(frame):
        return False
    if frame[1] == 0:
        return (
            frame[2] == 1
            and frame[3] >= 2
            and frame[4] == 65
            and frame[5] in {effect.wire_code for effect in effects}
        )
    return frame[1] == 0xFF or 1 <= frame[1] <= 0xFE


def parse_device_music_ack(frame: bytes) -> bool | None:
    """``AbsMultipleControllerV2.j``: success is reply ``value[3] == 0``.

    Returns None for a frame that is not an A3 command-65 upload
    reply at all; byte 2 is not required to echo the music code
    (that echo is unconfirmed for these SKUs).
    """
    if len(frame) != 20 or frame[0] != 0xA3 or frame[1] != 65 or not _xor_ok(frame):
        return None
    return frame[3] == 0


# --- Music selector / sensitivity (frames-only, 82657bd queue) -----
#
# Exact serializer chain in the 7.6.21 controllers trace:
# ``SubModeAbsMusic.getWriteBytes()`` =
# ``[22, effectCode low, effectCode high, sensitivity]``
# (``ByteUtils.getLowHighBytes`` little-endian; sensitivity field
# default 99), sent by ``ModeControllerNoEvent`` (command type 5,
# write proType 51) as ``33 05 16 <code LE16> <sensitivity>``.
# ``MusicModeComposeController`` composes upload-then-selector,
# but the selector sub-mode comes from the caller-constructed
# ``MultipleController4Music.k`` and no supplied caller binds
# ``SubModeAbsMusic`` to H6057/H6078/H7033/H7037/H610B (or states
# the sensitivity UI range), so this is ported frames-only:
# nothing at runtime sends it, and the packet gate does not admit
# it on any profile.  Single missing artifact: the caller trace
# constructing ``MultipleController4Music(sensitivity, effect,
# SubModeAbsMusic)`` (or the goods-type dispatch selecting that
# sub-mode) for a named SKU.

MUSIC_SELECTOR_SUBTYPE = 22  # SubModeAbsMusic.subModeCommandType
MUSIC_SELECTOR_DEFAULT_SENSITIVITY = 99  # SubModeAbsMusic field d


def build_music_selector_frame(
    effect_code: int,
    sensitivity: int = MUSIC_SELECTOR_DEFAULT_SENSITIVITY,
) -> bytes:
    """``33 05 16 <code LE16> <sensitivity>`` (frames-only)."""
    if type(effect_code) is not int or not -0x8000 <= effect_code <= 0xFFFF:
        raise ValueError("music effect code must fit the LE16 selector field")
    if type(sensitivity) is not int or not 0 <= sensitivity <= 0xFF:
        raise ValueError("music sensitivity must be one byte")
    code = effect_code & 0xFFFF
    return frame20(
        0x33, 5,
        bytes((MUSIC_SELECTOR_SUBTYPE, code & 0xFF, code >> 8, sensitivity)),
    )


def parse_music_selector_valid_bytes(
    valid_bytes: bytes,
) -> tuple[int, int] | None:
    """``SubModeAbsMusic.parse``: ``(effectCode LE16, sensitivity)``.

    ``valid_bytes`` is the sub-mode value after the subtype byte,
    exactly as the APK parser indexes it (``[0..1]`` code,
    ``[2]`` sensitivity).  Anything but the exact 3-byte shape is
    refused rather than partially interpreted.
    """
    if len(valid_bytes) != 3:
        return None
    return (valid_bytes[0] | (valid_bytes[1] << 8), valid_bytes[2])
