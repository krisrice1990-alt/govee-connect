"""H6022 LAN matrix-scene and music packets (pure, no HA imports).

Ported from dvdavd/govee-lan-ha@74bc6f2 (MIT) ``govee_scene.py``
(matrix param builders + H6022 scene-profile transform), ``api.py``
(music-mode packets, BLE-capture-derived) and ``const.py`` (music
mode ids, matrix modes, 132 LEDs, scene code 8505).  Licence notice:
``LICENSE.dvdavd-MIT`` beside this module.

These packets are evidenced for H6022 over LAN ptReal only; callers
must gate on the exact SKU.  No other model is claimed to accept
them, and LAN music generally remains ungated/unexposed elsewhere.
"""

from __future__ import annotations

import base64

H6022_MATRIX_SCENE_CODE = 8505
H6022_MATRIX_LED_COUNT = 132
H6022_MATRIX_MODES: dict[str, int] = {
    "twinkle": 0x00,
    "up": 0x01,
    "down": 0x02,
    "left": 0x03,
    "right": 0x04,
    "up-left": 0x05,
    "up-right": 0x06,
    "down-left": 0x07,
    "down-right": 0x08,
}
# Music visualizer modes discovered from BLE captures (dvdavd const.py).
H6022_MUSIC_MODES: dict[str, int] = {
    "Music: Hopping": 0x33,
    "Music: Rhythm": 0x38,
    "Music: Energic": 0x39,
    "Music: Spectrum": 0x54,
    "Music: Color Painting": 0x55,
    "Music: Light Waves": 0x63,
    "Music: Dandelion": 0x64,
    "Music: Meteor Shower": 0x65,
}
H6022_MUSIC_DEFAULT_SENSITIVITY = 100

Group = tuple[tuple[int, int, int], list[int]]


def _finish(data: list[int]) -> bytes:
    """Pad to 19 bytes and append the XOR checksum (20-byte packet)."""
    if len(data) > 19:
        raise ValueError("packet body exceeds 19 bytes")
    checksum = 0
    for b in data:
        checksum ^= b
    return bytes(data + [0] * (19 - len(data)) + [checksum])


def _byte(value: int, name: str, maximum: int = 0xFF) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= maximum:
        raise ValueError(f"{name} must be an integer in 0..{maximum}, got {value!r}")
    return value


def _rgb(value: tuple[int, int, int], name: str) -> tuple[int, int, int]:
    if len(value) != 3:
        raise ValueError(f"{name} must be an RGB triple")
    return tuple(_byte(c, name) for c in value)  # type: ignore[return-value]


def _groups_bytes(groups: list[Group]) -> bytearray:
    if not groups:
        raise ValueError("at least one matrix group is required")
    data = bytearray()
    for rgb, indices in groups:
        r, g, b = _rgb(rgb, "group colour")
        if not indices or len(indices) > 255:
            raise ValueError("each matrix group needs 1..255 LED indices")
        checked = [
            _byte(i, "LED index", H6022_MATRIX_LED_COUNT - 1) for i in indices
        ]
        data += bytearray([len(checked), r, g, b]) + bytearray(checked)
    return data


def _block_header(gsize: int, num_groups: int) -> bytearray:
    if gsize + 15 > 0xFF or gsize + 1 > 0xFF:
        raise ValueError("matrix group data too large for the one-byte block header")
    return bytearray([gsize + 15, 0x00, 0x03, gsize + 1, 0x00, num_groups])


def build_h6022_matrix_param(
    groups: list[Group],
    *,
    level: int = 100,
    mode: int = 0x00,
    rate: int = 0x50,
    background: tuple[int, int, int] = (0, 0, 0),
    bg_brightness: int = 0x00,
) -> bytes:
    """Single-block H6022 matrix scene param (raw, pre-transform).

    LED indices 0-131 (row = index // 12, col = index % 12); level and
    bg_brightness are 0-100; mode is a direction byte (see
    H6022_MATRIX_MODES); rate is the movement/twinkle cadence byte.
    """
    groups_data = _groups_bytes(groups)
    br, bg, bb = _rgb(background, "background")
    tail = bytearray([
        _byte(rate, "rate"), _byte(level, "level", 100), _byte(mode, "mode"),
        0x00, 0x01, 0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00,
    ])
    main_header = bytearray([
        br, bg, bb, _byte(bg_brightness, "bg_brightness", 100),
        0x00,  # layer (simultaneous)
        0x01,  # block count
    ]) + _block_header(len(groups_data), len(groups))
    return bytes(bytearray([0x41]) + main_header + groups_data + tail)


def build_h6022_matrix_param_multi(
    blocks: list[dict],
    *,
    background: tuple[int, int, int] = (0, 0, 0),
    bg_brightness: int = 0x00,
) -> bytes:
    """Multi-block (layered) H6022 matrix scene param.

    Each block: {'groups': [...], 'rate': 0x50, 'level': 100,
    'mode': 0x00}.  Blocks render in z-order, block 0 topmost.
    """
    if not blocks:
        raise ValueError("at least one block required")
    if len(blocks) > 0xFF:
        raise ValueError("too many matrix blocks")
    rendered: list[tuple[bytearray, bytearray]] = []
    for i, blk in enumerate(blocks):
        gdata = _groups_bytes(blk["groups"])
        tail = bytearray([
            _byte(blk.get("rate", 0x50), "rate"),
            _byte(blk.get("level", 100), "level", 100),
            _byte(blk.get("mode", 0x00), "mode"),
            0x00, i + 1, 0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00,
        ])
        rendered.append((gdata, tail))
    br, bg, bb = _rgb(background, "background")
    first_gdata, _ = rendered[0]
    main_header = bytearray([
        br, bg, bb, _byte(bg_brightness, "bg_brightness", 100),
        0x00, len(blocks),
    ]) + _block_header(len(first_gdata), len(blocks[0]["groups"]))
    data = bytearray([0x41]) + main_header
    for i, (gdata, tail) in enumerate(rendered):
        if i > 0:
            data += _block_header(len(gdata), len(blocks[i]["groups"]))
        data += gdata + tail
    return bytes(data)


def h6022_scene_packets(scene_code: int, scene_param: bytes) -> list[bytes]:
    """Wrap a scene param in H6022 ptReal packets (dvdavd profile).

    H6022 transform: a leading 0x41 becomes 58 5A; a leading 0x00
    becomes 04.  The param is chunked into a3 multi-packets followed
    by the 33 05 04 <code lo> <code hi> selector packet.
    """
    _byte(scene_code, "scene_code", 0xFFFF)
    raw = bytearray(scene_param)
    if raw.startswith(b"\x41"):
        raw = bytearray(b"\x58\x5a") + raw[1:]
    elif raw.startswith(b"\x00"):
        raw = bytearray(b"\x04") + raw[1:]
    else:
        raw = bytearray(b"\x02") + raw
    data: list[int] = [0xA3, 0x00, 0x01, 0x00]
    num_lines = 0
    last_line_marker = 1
    for b in raw:
        if len(data) % 19 == 0:
            num_lines += 1
            data.append(0xA3)
            last_line_marker = len(data)
            data.append(num_lines)
        data.append(b)
    data[last_line_marker] = 0xFF
    data[3] = num_lines + 1
    packets = [_finish(data[i:i + 19]) for i in range(0, len(data), 19)]
    packets.append(_finish([0x33, 0x05, 0x04, scene_code & 0xFF, (scene_code >> 8) & 0xFF]))
    return packets


def build_h6022_matrix_packets(groups: list[Group], **kwargs) -> list[bytes]:
    """Ready-to-send ptReal packets for a single-block matrix scene."""
    return h6022_scene_packets(
        H6022_MATRIX_SCENE_CODE, build_h6022_matrix_param(groups, **kwargs)
    )


def build_h6022_matrix_packets_multi(blocks: list[dict], **kwargs) -> list[bytes]:
    """Ready-to-send ptReal packets for a multi-block matrix scene."""
    return h6022_scene_packets(
        H6022_MATRIX_SCENE_CODE, build_h6022_matrix_param_multi(blocks, **kwargs)
    )


def build_h6022_music_packets(preset_id: int, sensitivity: int = 100) -> list[bytes]:
    """H6022 music-visualizer ptReal packets (dvdavd api.py, BLE captures).

    Only the evidenced preset ids in H6022_MUSIC_MODES are accepted;
    sensitivity is 0-100, scaled to the wire byte as upstream does.
    """
    if preset_id not in H6022_MUSIC_MODES.values():
        raise ValueError(f"unknown H6022 music preset {preset_id!r}")
    _byte(sensitivity, "sensitivity", 100)
    sensitivity_byte = round(sensitivity * 0x63 / 100)
    flag = 0x19 if preset_id == 0x33 else 0x00 if preset_id == 0x65 else 0x01
    return [
        _finish([
            0xA3, 0x00, 0x01, 0x02, 0x41, preset_id, 0x07,
            0xFF, 0x00, 0x00, 0xFF, 0x7F, 0x00, 0xFF,
            0xFF, 0x00, 0x00, 0xFF, 0x00,
        ]),
        _finish([
            0xA3, 0xFF, 0x00, 0x00, 0xFF, 0x00, 0xFF,
            0xFF, 0x8B, 0x00, 0xFF, flag,
        ]),
        _finish([0xA3, 0x41, preset_id]),
        _finish([0x33, 0x05, 0x13, preset_id, sensitivity_byte]),
    ]


def packets_to_base64(packets: list[bytes]) -> list[str]:
    return [base64.b64encode(p).decode() for p in packets]
