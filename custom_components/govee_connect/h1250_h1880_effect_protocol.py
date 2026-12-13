"""H1250/H1880 effect codecs (investigation batch 3).

Provenance: uncle AI investigation packet 2026-12-13, Results MD
"H1250/H1880: real effect codecs, bounded transport conclusions"
and apk-evidence classes4 shared/protocol/h1250 + h1880 + common
(KmpCommonColor, KmpAbsDiyProtocol).  Original Python implementing
protocol facts; obfuscated fields keep neutral names -- no physical
meaning is invented for them.  EXPERIMENTAL, not hardware-verified.

What is evidenced: the stored/scene effect payload codecs below
(H1250 goods 370, H1880 goods 402; KmpProtocolHelper dispatch).
What is NOT evidenced: any local transport wrapper, GATT/LAN
session, selector, acknowledgement, or physical zone mapping for
these payloads.  The uncle report is explicit: do not inherit
H1232/H1252 zone frames and do not send raw 0x50 payloads to UDP.
So zone control here means building/parsing the main/sub (H1250)
and layer (H1880) zone records inside the effect payload, plus an
explicit refusal for local zone transport.  Whole-light LAN for
both SKUs is unchanged (lan_capabilities), and blocked_routes
keeps both entries with the serializer now implemented and the
transport/session still missing.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

RGB = tuple[int, int, int]
QUALIFICATION = (
    "experimental: APK effect codec (uncle investigation 2026-12-13), "
    "local zone transport not evidenced, not hardware-verified"
)
GOODS_TYPES = {"H1250": 370, "H1880": 402}


def _byte(value: int, name: str) -> int:
    if type(value) is not int or not 0 <= value <= 0xFF:
        raise ValueError(f"{name} must be a byte 0..255")
    return value


def _rgb(value: RGB, name: str = "rgb") -> bytes:
    if not isinstance(value, tuple) or len(value) != 3:
        raise ValueError(f"{name} must be an RGB tuple")
    return bytes(_byte(c, f"{name} channel") for c in value)


def _colours(values, name: str, *, minimum: int = 1) -> tuple[RGB, ...]:
    colours = tuple(values)
    if not minimum <= len(colours) <= 0xFF:
        raise ValueError(f"{name} must carry {minimum}..255 colours")
    for colour in colours:
        _rgb(colour, name)
    return colours


def _header(values, name: str) -> tuple[int, ...]:
    return tuple(_byte(v, name) for v in values)


def _envelope(body: bytes) -> bytes:
    return b"\x50" + len(body).to_bytes(2, "little") + body


def _unwrap(data: bytes, sku: str) -> bytes:
    if len(data) < 3 or data[0] != 0x50:
        raise ValueError(f"{sku} effect must start with 0x50")
    if int.from_bytes(data[1:3], "little") != len(data) - 3:
        raise ValueError(f"{sku} effect body length mismatch")
    return data[3:]


def zone_transport_refusal(sku: str) -> ValueError:
    return ValueError(
        f"{sku} local zone transport is not evidenced: effect codec "
        "is implemented, but no caller/session/selector/ACK wrapper "
        "for the 0x50 payload was recovered; refusing to send it raw "
        "over LAN/BLE or inherit another SKU's zone frames")


def build_zone_transport_frames(sku: str, effect_bytes: bytes):
    """Always refuses: see module docstring.  Parses first so a
    malformed payload fails as malformed, not as transport."""
    if sku == "H1250":
        parse_h1250_effect(effect_bytes)
    elif sku == "H1880":
        parse_h1880_effect(effect_bytes)
    else:
        raise ValueError(f"unknown SKU {sku}")
    raise zone_transport_refusal(sku)


# --- H1250 ---------------------------------------------------------------
# Main kinds: 1 MianZhuangLiuDong, 2 XianXingLiuDong, 3 ShouSuoKuoSan,
# 4 XuanZhuan, 5 SuiJiHuXi, 6 SuiJiLiuDong, 7 SuiJiJianBian,
# 8 DanRuDanChu, 9 HuXi, 10 ShanShuo.
# Sub kinds: 1 DanRuDanChu, 2 HuXi, 3 ShanShuo, 4 LiuShui,
# 5 CaiHong, 6 PaoMaDeng.  Record = [kind, speed, header..., count, RGB...]
# Header layouts (neutral field names; points are byte pairs):
#  main1: d,e,range0,range1, 4 points, flag            (13 bytes)
#  main2: d,point_count,flag_f, [points if flag_f==0], flag_h, flag_i
#  main3/4: d,e,range0,range1,point_x,point_y,flag     (7 bytes)
#  main5: range_a0,range_a1,flag,range_b0,range_b1     (5 bytes)
#  main6: range0,range1,e,f,g,flag                     (6 bytes)
#  main7: selector(1..4),selected_value,flag           (3 bytes)
#  main8/9/10 and every sub: d                         (1 byte)

_MAIN_HEADER_LEN = {1: 13, 3: 7, 4: 7, 5: 5, 6: 6, 7: 3, 8: 1, 9: 1, 10: 1}
_MAIN_FLAG_AT = {1: (12,), 3: (6,), 4: (6,), 5: (2,), 6: (5,), 7: (2,)}


@dataclass(frozen=True)
class H1250Action:
    kind: int
    speed: int = 50
    header: tuple[int, ...] = (1,)
    colours: tuple[RGB, ...] = ()


def _validate_h1250_header(kind: int, header: tuple[int, ...], *, main: bool) -> None:
    if not main:
        if kind not in range(1, 7):
            raise ValueError(f"unknown H1250 sub-effect kind {kind}")
        if len(header) != 1:
            raise ValueError("H1250 sub-effect header is exactly one byte")
        return
    if kind == 2:
        if len(header) < 5:
            raise ValueError("H1250 XianXingLiuDong header too short")
        point_count, flag_f = header[1], header[2]
        if flag_f not in (0, 1) or header[-2] not in (0, 1) or header[-1] not in (0, 1):
            raise ValueError("H1250 XianXingLiuDong flags must be 0 or 1")
        expected = 5 if flag_f else 5 + 2 * point_count
        if len(header) != expected:
            raise ValueError("H1250 XianXingLiuDong points do not match count/flag")
        return
    if kind not in _MAIN_HEADER_LEN:
        raise ValueError(f"unknown H1250 main-effect kind {kind}")
    if len(header) != _MAIN_HEADER_LEN[kind]:
        raise ValueError(f"H1250 main kind {kind} header must be "
                         f"{_MAIN_HEADER_LEN[kind]} bytes")
    for at in _MAIN_FLAG_AT.get(kind, ()):
        if header[at] not in (0, 1):
            raise ValueError("H1250 flag byte must be 0 or 1")
    if kind == 7 and header[0] not in (1, 2, 3, 4):
        raise ValueError("H1250 SuiJiJianBian selector must be 1..4")


def h1250_action_bytes(action: H1250Action, *, main: bool) -> bytes:
    header = _header(action.header, "H1250 header")
    _validate_h1250_header(action.kind, header, main=main)
    colours = _colours(action.colours, "H1250 colours")
    record = (bytes((_byte(action.kind, "H1250 kind"),
                     _byte(action.speed, "H1250 speed"))) + bytes(header)
              + bytes((len(colours),)) + b"".join(_rgb(c) for c in colours))
    if len(record) > 0xFF:
        raise ValueError("H1250 record exceeds its length byte")
    return record


def _parse_h1250_action(record: bytes, *, main: bool) -> H1250Action:
    if len(record) < 4:
        raise ValueError("H1250 record too short")
    kind, speed = record[0], record[1]
    if main and kind == 2:
        if len(record) < 7:
            raise ValueError("H1250 XianXingLiuDong record too short")
        header_len = 5 if record[4] else 5 + 2 * record[3]
    elif main:
        if kind not in _MAIN_HEADER_LEN:
            raise ValueError(f"unknown H1250 main-effect kind {kind}")
        header_len = _MAIN_HEADER_LEN[kind]
    else:
        if kind not in range(1, 7):
            raise ValueError(f"unknown H1250 sub-effect kind {kind}")
        header_len = 1
    header = tuple(record[2:2 + header_len])
    rest = record[2 + header_len:]
    if len(header) != header_len or not rest:
        raise ValueError("H1250 record truncated")
    count = rest[0]
    if count < 1 or len(rest) != 1 + 3 * count:
        raise ValueError("H1250 colour list does not match its count")
    colours = tuple(tuple(rest[1 + 3 * i:4 + 3 * i]) for i in range(count))  # type: ignore[misc]
    action = H1250Action(kind, speed, header, colours)
    h1250_action_bytes(action, main=main)
    return action


@dataclass(frozen=True)
class H1250Effect:
    """Main-zone and sub-zone records plus base colour/field6."""

    base_colour: RGB
    field6: int
    main: tuple[H1250Action, ...]
    sub: tuple[H1250Action, ...] = ()


def build_h1250_effect(effect: H1250Effect, *, goods_type: int = 370) -> bytes:
    if goods_type != GOODS_TYPES["H1250"]:
        raise ValueError("H1250 codec is evidenced only for goods 370")
    if not effect.main:
        raise ValueError("H1250 effect requires at least one main-zone record")
    if len(effect.main) > 0xFF or len(effect.sub) > 0xFF:
        raise ValueError("H1250 record count exceeds a byte")
    body = _rgb(effect.base_colour, "H1250 base colour")
    body += bytes((_byte(effect.field6, "H1250 field6"), len(effect.main)))
    for action in effect.main:
        record = h1250_action_bytes(action, main=True)
        body += bytes((len(record),)) + record
    body += bytes((len(effect.sub),))
    for action in effect.sub:
        record = h1250_action_bytes(action, main=False)
        body += bytes((len(record),)) + record
    return _envelope(body)


def parse_h1250_effect(data: bytes) -> H1250Effect:
    body = _unwrap(data, "H1250")
    if len(body) < 6:
        raise ValueError("H1250 effect body too short")
    base, field6, at = tuple(body[:3]), body[3], 4
    zones = []
    for main in (True, False):
        if at >= len(body):
            raise ValueError("H1250 record count absent")
        count, at = body[at], at + 1
        if main and count < 1:
            raise ValueError("H1250 effect requires at least one main-zone record")
        actions = []
        for _ in range(count):
            if at >= len(body):
                raise ValueError("H1250 record length absent")
            length = body[at]
            record = body[at + 1:at + 1 + length]
            if len(record) != length:
                raise ValueError("H1250 record truncated")
            actions.append(_parse_h1250_action(record, main=main))
            at += 1 + length
        zones.append(tuple(actions))
    if at != len(body):
        raise ValueError("H1250 effect trailing bytes")
    return H1250Effect(base, field6, zones[0], zones[1])  # type: ignore[arg-type]


def h1250_with_speed(effect: H1250Effect, speed: int) -> H1250Effect:
    _byte(speed, "H1250 speed")
    return replace(effect,
                   main=tuple(replace(a, speed=speed) for a in effect.main),
                   sub=tuple(replace(a, speed=speed) for a in effect.sub))


def h1250_recolour(effect: H1250Effect, colours) -> H1250Effect:
    colours = _colours(colours, "H1250 colours")
    return replace(effect,
                   main=tuple(replace(a, colours=colours) for a in effect.main),
                   sub=tuple(replace(a, colours=colours) for a in effect.sub))


def parse_h1250_graffiti_envelope(data: bytes) -> bytes:
    """Validate ``50 lenLE16 32 body``; return the opaque body.

    The parent graffiti body codec (KmpBaseParamsCommon) is not in
    the packet, so the body is never constructed or interpreted.
    """
    body = _unwrap(data, "H1250 graffiti")
    if not body or body[0] != 32:
        raise ValueError("H1250 graffiti envelope must carry marker 32")
    return body[1:]


# --- H1880 ---------------------------------------------------------------
# Layer = [field0, field_u16le LE16, field3, field4, action, body]
# Actions: 1 JianBian [speed,d,e,colour], 2 HuXi [speed,d,r0,r1,colour],
# 3 LiuDong [speed,flag,e,f,g,h,i,r0,r1,colour],
# 4 CanLan [speed,d,colour1,f,colour2].
# Common colour = [type, count, values]; type 0 = RGB, type 1 = RGB+extra.

@dataclass(frozen=True)
class CommonColour:
    colour_type: int = 0
    colours: tuple[RGB, ...] = ()
    extras: tuple[int, ...] = ()

    def to_bytes(self, *, allow_empty: bool = False) -> bytes:
        if self.colour_type not in (0, 1):
            raise ValueError("common colour type must be 0 or 1")
        colours = _colours(self.colours, "common colours",
                           minimum=0 if allow_empty else 1)
        if self.colour_type == 1:
            if len(self.extras) != len(colours):
                raise ValueError("type-1 common colour needs one extra byte each")
            values = b"".join(_rgb(c) + bytes((_byte(e, "colour extra"),))
                              for c, e in zip(colours, self.extras))
        else:
            if self.extras:
                raise ValueError("type-0 common colour carries no extra bytes")
            values = b"".join(_rgb(c) for c in colours)
        return bytes((self.colour_type, len(colours))) + values

    @classmethod
    def parse(cls, data: bytes, at: int, *, allow_empty: bool = False):
        if at + 2 > len(data):
            raise ValueError("common colour truncated")
        colour_type, count = data[at], data[at + 1]
        if colour_type not in (0, 1):
            raise ValueError("common colour type must be 0 or 1")
        if count < 1 and not allow_empty:
            raise ValueError("common colour must carry at least one colour")
        width = 4 if colour_type == 1 else 3
        raw = data[at + 2:at + 2 + width * count]
        if len(raw) != width * count:
            raise ValueError("common colour values truncated")
        colours = tuple(tuple(raw[width * i:width * i + 3]) for i in range(count))  # type: ignore[misc]
        extras = tuple(raw[width * i + 3] for i in range(count)) if width == 4 else ()
        return cls(colour_type, colours, extras), at + 2 + width * count


@dataclass(frozen=True)
class H1880Action:
    kind: int
    speed: int = 50
    header: tuple[int, ...] = ()
    colour: CommonColour = CommonColour()
    second_colour: CommonColour | None = None


# CanLan header is (d, f), split around colour1 on the wire.
_H1880_HEADER_LEN = {1: 2, 2: 3, 3: 8, 4: 2}


def _h1880_action_bytes(action: H1880Action) -> bytes:
    if action.kind not in _H1880_HEADER_LEN:
        raise ValueError(f"unknown H1880 action kind {action.kind}")
    header = _header(action.header, "H1880 header")
    if len(header) != _H1880_HEADER_LEN[action.kind]:
        raise ValueError(f"H1880 action {action.kind} header must be "
                         f"{_H1880_HEADER_LEN[action.kind]} bytes")
    if action.kind == 3 and header[0] not in (0, 1):
        raise ValueError("H1880 LiuDong flag must be 0 or 1")
    body = bytes((action.kind, _byte(action.speed, "H1880 speed"))) + bytes(header)
    if action.kind == 4:
        if action.second_colour is None:
            raise ValueError("H1880 CanLan needs a second colour list")
        return (bytes((4, _byte(action.speed, "H1880 speed"), header[0]))
                + action.colour.to_bytes(allow_empty=True)
                + bytes((header[1],))
                + action.second_colour.to_bytes())
    if action.second_colour is not None:
        raise ValueError("only H1880 CanLan carries a second colour list")
    return body + action.colour.to_bytes()



def _parse_h1880_action(record: bytes) -> H1880Action:
    # record excludes the layer header; starts at the action byte.
    if len(record) < 2:
        raise ValueError("H1880 action too short")
    kind, speed = record[0], record[1]
    if kind == 4:
        if len(record) < 3:
            raise ValueError("H1880 CanLan truncated")
        colour, at = CommonColour.parse(record, 3, allow_empty=True)
        if at >= len(record):
            raise ValueError("H1880 CanLan f byte absent")
        second, end = CommonColour.parse(record, at + 1)
        if end != len(record):
            raise ValueError("H1880 CanLan trailing bytes")
        return H1880Action(4, speed, (record[2], record[at]), colour, second)
    if kind not in _H1880_HEADER_LEN:
        raise ValueError(f"unknown H1880 action kind {kind}")
    header_len = _H1880_HEADER_LEN[kind]
    header = tuple(record[2:2 + header_len])
    if len(header) != header_len:
        raise ValueError("H1880 action header truncated")
    colour, end = CommonColour.parse(record, 2 + header_len)
    if end != len(record):
        raise ValueError("H1880 action trailing bytes")
    action = H1880Action(kind, speed, header, colour)
    _h1880_action_bytes(action)
    return action


@dataclass(frozen=True)
class H1880Layer:
    """One layer/zone record.  field_u16le's APK default is an
    unresolved constant (SocketClient.l), so it is required."""

    field0: int
    field_u16le: int
    field3: int
    field4: int
    action: H1880Action


@dataclass(frozen=True)
class H1880Effect:
    layers: tuple[H1880Layer, ...]


def build_h1880_effect(effect: H1880Effect, *, goods_type: int = 402) -> bytes:
    if goods_type != GOODS_TYPES["H1880"]:
        raise ValueError("H1880 codec is evidenced only for goods 402")
    if not effect.layers:
        raise ValueError("H1880 effect requires at least one layer")
    if len(effect.layers) > 0xFF:
        raise ValueError("H1880 layer count exceeds a byte")
    body = bytes((len(effect.layers),))
    for layer in effect.layers:
        if type(layer.field_u16le) is not int or not 0 <= layer.field_u16le <= 0xFFFF:
            raise ValueError("H1880 layer field_u16le must fit in a u16")
        record = (bytes((_byte(layer.field0, "H1880 field0"),))
                  + layer.field_u16le.to_bytes(2, "little")
                  + bytes((_byte(layer.field3, "H1880 field3"),
                           _byte(layer.field4, "H1880 field4")))
                  + _h1880_action_bytes(layer.action))
        if len(record) > 0xFF:
            raise ValueError("H1880 layer exceeds its length byte")
        body += bytes((len(record),)) + record
    return _envelope(body)


def parse_h1880_effect(data: bytes) -> H1880Effect:
    body = _unwrap(data, "H1880")
    if not body or body[0] < 1:
        raise ValueError("H1880 effect requires at least one layer")
    count, at, layers = body[0], 1, []
    for _ in range(count):
        if at >= len(body):
            raise ValueError("H1880 layer length absent")
        length = body[at]
        record = body[at + 1:at + 1 + length]
        if len(record) != length or length < 7:
            raise ValueError("H1880 layer truncated")
        layers.append(H1880Layer(
            record[0], int.from_bytes(record[1:3], "little"),
            record[3], record[4], _parse_h1880_action(record[5:])))
        at += 1 + length
    if at != len(body):
        raise ValueError("H1880 effect trailing bytes")
    return H1880Effect(tuple(layers))


def h1880_with_speed(effect: H1880Effect, speed: int) -> H1880Effect:
    _byte(speed, "H1880 speed")
    return H1880Effect(tuple(
        replace(layer, action=replace(layer.action, speed=speed))
        for layer in effect.layers))


def h1880_recolour(effect: H1880Effect, colours) -> H1880Effect:
    colours = _colours(colours, "H1880 colours")
    layers = []
    for layer in effect.layers:
        action = replace(layer.action,
                         colour=replace(layer.action.colour, colours=colours,
                                        extras=tuple(0 for _ in colours)
                                        if layer.action.colour.colour_type == 1
                                        else ()))
        layers.append(replace(layer, action=action))
    return H1880Effect(tuple(layers))
