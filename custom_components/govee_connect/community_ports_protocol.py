"""Licensed community ports: pure protocol code, no HA imports, no I/O.

Ports landed 2026-12-12 from real code inspection (see
``docs/SOURCE-INVENTORY.md`` for commits/files read).  Each section
names its source and licence; nothing here is hardware-proven by
*this* project -- the hardware claims are the sources', recorded
with their models/firmware where they stated them.

1. H5086 power notification (encrypted + plaintext ``ee19``), incl.
   the power-factor byte our APK-derived parser did not surface.
   Source: virtuald/govee-ble-plugs@e3fc07b ``h5086_power.py`` /
   ``const.py`` / ``tests/test_h5086_power.py`` (Apache-2.0), itself
   ported from haileyok/govee-h5086-homeassistant (MIT, see
   ``LICENSE.haileyok-MIT``).  Exact packet fixtures in
   ``tests/test_source_ports.py`` are that repo's captured packets.
2. H5083 encrypted plug session (V1 AES-ECB/RC4 wrap + ``e7``
   handshake).  Source: virtuald/govee-ble-plugs@e3fc07b
   ``plugs.py`` ``_H5083Session`` (Apache-2.0, PR #14 gh-MJ).
   This contradicts ``plug_protocol.py``'s "no encryption found in
   the h5080 package" APK reading for H5083 specifically: the
   community implementation is hardware-used, and the same V1
   scheme is independently implemented for fans/lights by
   digital-homesteaders/ha-govee@05b59f3 ``ble_codec.py`` (MIT) and
   borexola/novee2mqtt (MIT).  Wired 0.5.0 into
   ``appliance_coordinator`` for H5083 only (the one model with
   evidenced encrypted-session use; plaintext plug models are
   unchanged): handshake before B1/B2, wrap outbound / unwrap
   inbound, session key invalidated on disconnect, pairing B1
   retried about once a second until the button press answers.
3. Plug advertisement on/off state.  Source: virtuald plugs.py
   ``handle_bluetooth_event`` (Apache-2.0; H5086 byte-4 fix PR #16).
4. Fan oscillation/speed captured frames (H7101/H7111).
   Source: digital-homesteaders/ha-govee@05b59f3 ``ble_codec.py``
   (MIT), captured 2026-11-15.  NOTE disagreement: our APK-derived
   ``appliance_family_protocol.build_shake_write`` sends
   ``33 1F 01 <0|1>``; the capture says ``33 16 <0|1> ff ff ff ff``
   inside a V1 encrypted session and ``0x1F`` appears only as a
   read there.  Re-inspected 2026-12-13: that source DOES
   implement the generic V1 session for H7101/H7111 (two-stage
   e7 handshake under the public app key, session key from reply
   bytes 2..18, AES-ECB+RC4 wrap -- the same scheme as section
   2), and fans advertise on base MAC+1.  Pure helpers for both
   are below (``FanEncryptedSession``, ``fan_advertised_address``
   / ``fan_identity_match``).  Production oscillation wiring is
   still refused: switching H7101/H7111 coordinator traffic to
   the encrypted session would change power/speed transport
   that today goes plaintext, and the capture was not
   independently LAN-replayed; that transport switch needs a
   hardware session test, not a guess.  See
   ``FAN_OSCILLATION_WIRING_REFUSAL``.
5. H60B0 ripple/CT/sub-light switch frames.  Sources:
   lasswellt/govee-homeassistant @1bc6e2f ``api/ble_packet.py``
   (MIT, issue #211 frame table, hardware-verified; see
   LICENSE.lasswellt-MIT) and digital-homesteaders ble_codec
   (MIT, captured + LAN-replayed 2026-11-15; see
   LICENSE.digital-homesteaders-MIT).  Zone scope (APK 7.6.21
   ControlConfig4H60B0): the byte after 0x2C is the zone --
   CT ``33 05 2c 03 ..`` is getBottomColorTemControlFromKelvin
   (BOTTOM zone only, not whole-light CT) and ripple
   ``33 05 2c 01 03 ..`` is method o() (TOP zone only).  Wired
   H60B0 only as labelled zone entities: bottom-zone CT number,
   top-zone ripple flow speed number, and the
   ``33 30 <zone> <0|1>`` sub-light power switches.  The CT
   subtype byte (community 0x03 vs APK default-true 0x01 in
   getBottomColorTemControlFromKelvin$default) is unresolved;
   the captured community byte is kept and not re-labelled.
   NOTE (R1, APK 7.6.21 classes2 com/govee/h60b0): the community
   label "music" for ``33 30 02`` is wrong -- BleProtocolH60B0
   defines sub_switch=0x30 with SUB_SWITCH_TOP=1/SIDE=2/BOTTOM=3,
   and ControlConfig4H60B0.j/k serializes [0x30, subSwitch, on].
   Real music is sub_mode_music=0x13 (under sub_mode=0x05) with
   the captured preset grammar ``33 05 13 <code> 63`` wired as
   a select (Custom/palette excluded, inferred not replayed).
6. H1232/H1252 ceiling zone frames.  Source: lasswellt
   ``api/ble_packet.py`` (MIT, issue #223; reporter-verified
   visually via ptReal on H1232, zone CT verified on H1252 at
   2700/6500 K).  Wired experimental: 17-segment masked colour /
   brightness (both), masked Kelvin + main/ring zone switches
   (H1252 only).  BLE acceptance here is not hardware-proven.

AES-128 below is a small pure-Python implementation written for
this module (the offline test environment has no ``cryptography``
package); it is verified against the captured H5086 fixtures and
the FIPS-197 test vector in the tests.  RC4 is the textbook
algorithm.  The V1 scheme is the vendor's unauthenticated
AES-ECB/RC4 construction, not modern secure messaging; the static
key is an app-global constant, not a per-device secret.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

try:  # package import (Home Assistant)
    from .plug_protocol import build_frame, xor_checksum
except ImportError:  # direct file load (offline tests)
    from plug_protocol import build_frame, xor_checksum  # type: ignore[no-redef]

__all__ = [
    "STATIC_V1_KEY",
    "aes128_ecb_encrypt_block",
    "aes128_ecb_decrypt_block",
    "rc4",
    "v1_wrap_frame",
    "v1_unwrap_frame",
    "H5086PowerReading",
    "InvalidPowerPacket",
    "decode_h5086_notification",
    "H5083EncryptedSession",
    "plug_advertisement_state",
    "build_fan_oscillation_frame",
    "build_fan_speed_frame",
    "build_h60b0_ripple_flow_frame",
    "build_h60b0_ct_frame",
    "build_h60b0_sub_switch_frame",
    "build_h60b0_side_light_frame",
    "H60B0_MUSIC_EFFECTS",
    "build_h60b0_music_effect_frame",
    "parse_h60b0_music_effect_frame",
    "parse_h60b0_music_sensitivity_frame",
    "build_h60b0_power_on_frame",
    "parse_h60b0_source_info",
    "build_h60b0_music_palette_body",
    "parse_h60b0_music_palette_body",
    "H60B0_SUB_SWITCH_TOP",
    "H60B0_SUB_SWITCH_SIDE",
    "H60B0_SUB_SWITCH_BOTTOM",
    "parse_h60b0_ct_frame",
    "is_h60b0_native_frame",
    "CEILING_SEGMENT_COUNT",
    "CEILING_RING_MASK",
    "CEILING_PANEL_MASK",
    "CEILING_WHOLE_MASK",
    "CEILING_ZONE_MAIN",
    "CEILING_ZONE_RING",
    "build_ceiling_segment_color_frame",
    "build_ceiling_segment_brightness_frame",
    "build_ceiling_segment_kelvin_frame",
    "build_ceiling_zone_switch_frame",
    "parse_ceiling_zone_report",
    "parse_ceiling_static_write",
    "is_ceiling_native_frame",
    "H5083_ENCRYPTED_MODELS",
    "H5086_ELECTRIC_MODELS",
    "PLUG_ADVERTISEMENT_STATE_MODELS",
    "FAN_SPEED_MODELS",
    "FAN_OSCILLATION_WIRING_REFUSAL",
    "FAN_ENCRYPTED_MODELS",
    "FanEncryptedSession",
    "fan_advertised_address",
    "fan_base_address",
    "fan_identity_match",
    "build_fan_oscillation_frame_encrypted",
    "plug_advertisement_state_from_manufacturer_data",
]

#: App-global V1 static key ("MakingLifeSmarte").  virtuald const.py
#: notes H5083 uses it only to bootstrap a per-connection session
#: key while H5086 uses it directly for every status frame; the two
#: uses are kept as separate named constants at call sites below.
STATIC_V1_KEY = b"MakingLifeSmarte"
H5086_PSK = STATIC_V1_KEY
H5083_STATIC_KEY = STATIC_V1_KEY

#: Exact model gating for the wired ports.  Nothing here is
#: extrapolated to sibling models: H5083 is the only plug with
#: evidenced encrypted-session use, H5086 the only ee19 electric
#: model, the advertisement layouts exist only for these four,
#: and the captured fan speed steps only for H7101/H7111.
H5083_ENCRYPTED_MODELS = frozenset({"H5083"})
H5086_ELECTRIC_MODELS = frozenset({"H5086"})
PLUG_ADVERTISEMENT_STATE_MODELS = frozenset(
    {"H5080", "H5082", "H5083", "H5086"})
FAN_SPEED_MODELS = frozenset({"H7101", "H7111"})

#: Fan oscillation wiring status (name kept for compatibility).
#: Wired experimental 2026-12-13: H7101/H7111 oscillation tries
#: this V1 encrypted session once per connection and sends the
#: captured 33 16 frame wrapped on handshake success (connection
#: then stays encrypted); handshake timeout/refusal falls back to
#: the APK 33 1F 01 plaintext frame for that connection.  Still
#: hardware-unproven in this project -- settling evidence remains
#: a hardware session capture (e7 handshake, wrapped 33 16
#: on/off, wrapped power/speed + AA 1F readback, model + firmware).
FAN_OSCILLATION_WIRING_REFUSAL = (
    "captured 33 16 oscillation lives inside a V1 encrypted "
    "H7101/H7111 session; wired experimental with per-connection "
    "handshake attempt and APK 33 1F 01 plaintext fallback on "
    "handshake timeout/refusal. Hardware-unproven here: needs a "
    "hardware encrypted-session test on H7101/H7111 (capture: e7 "
    "handshake, wrapped 33 16 on/off, wrapped power/speed + "
    "AA 1F readback on the same session, model + firmware) to "
    "confirm which transport each firmware answers."
)

#: Fans with captured encrypted-session + MAC+1 evidence.
FAN_ENCRYPTED_MODELS = frozenset({"H7101", "H7111"})

# ---------------------------------------------------------------------------
# Pure-Python AES-128 (single block, ECB use only)
# ---------------------------------------------------------------------------

def _gf_mul(a: int, b: int) -> int:
    result = 0
    while b:
        if b & 1:
            result ^= a
        a = ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else a << 1
        b >>= 1
    return result


def _build_sboxes() -> tuple[list[int], list[int]]:
    # Multiplicative inverse in GF(2^8) via exponentiation, then the
    # AES affine transform.  Generated, not copied from a table.
    sbox = [0] * 256
    inv_sbox = [0] * 256
    for value in range(256):
        inverse = 0
        if value:
            inverse = 1
            base, exponent = value, 254
            while exponent:
                if exponent & 1:
                    inverse = _gf_mul(inverse, base)
                base = _gf_mul(base, base)
                exponent >>= 1
        transformed = inverse
        for shift in (1, 2, 3, 4):
            transformed ^= ((inverse << shift) | (inverse >> (8 - shift))) & 0xFF
        sbox[value] = (transformed ^ 0x63) & 0xFF
        inv_sbox[sbox[value]] = value
    return sbox, inv_sbox


_SBOX, _INV_SBOX = _build_sboxes()
_RCON = (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36)


def _expand_key(key: bytes) -> list[list[int]]:
    if len(key) != 16:
        raise ValueError("AES-128 key must be 16 bytes")
    words = [list(key[i : i + 4]) for i in range(0, 16, 4)]
    for i in range(4, 44):
        temp = list(words[i - 1])
        if i % 4 == 0:
            temp = temp[1:] + temp[:1]
            temp = [_SBOX[b] for b in temp]
            temp[0] ^= _RCON[i // 4 - 1]
        words.append([words[i - 4][j] ^ temp[j] for j in range(4)])
    return words


def _add_round_key(state: list[int], words: list[list[int]], round_: int) -> None:
    for column in range(4):
        for row in range(4):
            state[column * 4 + row] ^= words[round_ * 4 + column][row]


def _shift_rows(state: list[int], *, inverse: bool) -> list[int]:
    out = [0] * 16
    for row in range(4):
        for column in range(4):
            source = (column - row) % 4 if inverse else (column + row) % 4
            out[column * 4 + row] = state[source * 4 + row]
    return out


def _mix_columns(state: list[int], *, inverse: bool) -> list[int]:
    factors = (14, 11, 13, 9) if inverse else (2, 3, 1, 1)
    out = [0] * 16
    for column in range(4):
        col = state[column * 4 : column * 4 + 4]
        for row in range(4):
            value = 0
            for k in range(4):
                value ^= _gf_mul(col[k], factors[(k - row) % 4])
            out[column * 4 + row] = value
    return out


def aes128_ecb_encrypt_block(key: bytes, block: bytes) -> bytes:
    if len(block) != 16:
        raise ValueError("AES block must be 16 bytes")
    words = _expand_key(key)
    state = list(block)
    _add_round_key(state, words, 0)
    for round_ in range(1, 10):
        state = [_SBOX[b] for b in state]
        state = _shift_rows(state, inverse=False)
        state = _mix_columns(state, inverse=False)
        _add_round_key(state, words, round_)
    state = [_SBOX[b] for b in state]
    state = _shift_rows(state, inverse=False)
    _add_round_key(state, words, 10)
    return bytes(state)


def aes128_ecb_decrypt_block(key: bytes, block: bytes) -> bytes:
    if len(block) != 16:
        raise ValueError("AES block must be 16 bytes")
    words = _expand_key(key)
    state = list(block)
    _add_round_key(state, words, 10)
    for round_ in range(9, 0, -1):
        state = _shift_rows(state, inverse=True)
        state = [_INV_SBOX[b] for b in state]
        _add_round_key(state, words, round_)
        state = _mix_columns(state, inverse=True)
    state = _shift_rows(state, inverse=True)
    state = [_INV_SBOX[b] for b in state]
    _add_round_key(state, words, 0)
    return bytes(state)


def rc4(key: bytes, data: bytes) -> bytes:
    """Textbook RC4 stream (symmetric)."""
    if not key:
        raise ValueError("RC4 key must not be empty")
    box = list(range(256))
    j = 0
    for i in range(256):
        j = (j + box[i] + key[i % len(key)]) % 256
        box[i], box[j] = box[j], box[i]
    i = j = 0
    out = bytearray()
    for byte in data:
        i = (i + 1) % 256
        j = (j + box[i]) % 256
        box[i], box[j] = box[j], box[i]
        out.append(byte ^ box[(box[i] + box[j]) % 256])
    return bytes(out)


def v1_wrap_frame(frame: bytes, key: bytes) -> bytes:
    """V1 wrap: AES-ECB(bytes[0:16]) + RC4(bytes[16:20]), same key."""
    if len(frame) != 20:
        raise ValueError("V1 frames are 20 bytes")
    return aes128_ecb_encrypt_block(key, frame[:16]) + rc4(key, frame[16:])


def v1_unwrap_frame(frame: bytes, key: bytes) -> bytes:
    if len(frame) != 20:
        raise ValueError("V1 frames are 20 bytes")
    return aes128_ecb_decrypt_block(key, frame[:16]) + rc4(key, frame[16:])


# ---------------------------------------------------------------------------
# 1. H5086 power notification (virtuald/haileyok port)
#
# Plaintext layout (frame bytes):
#   ee 19 <time_on:3B BE s> <accum:3B BE 0.1Wh> <volt:2B BE 0.01V>
#         <amp:2B BE 0.01A> <pow:3B BE 0.01W> <pf_pct:1B> ...
# Encrypted firmware: first 16 bytes AES-ECB under H5086_PSK,
# trailing 4 bytes are a plaintext marker+tag (68 ee 40 xx in the
# captured fixtures) and are not part of the reading.
# Plaintext firmware: normal frame, byte 19 = XOR checksum.
# This settles two gaps in plug_protocol.parse_electric_payload:
# the PF byte at frame[15] (payload[13]) exists on the wire, and
# energy resolution is 0.1 Wh (accum/10 Wh = accum/10000 kWh, the
# same value our kWh field already produced).
# ---------------------------------------------------------------------------

class InvalidPowerPacket(ValueError):
    """A notification that cannot be decoded as an ee19 power record."""


@dataclass(frozen=True, slots=True)
class H5086PowerReading:
    time_on_s: int
    accum_wh: float
    voltage_v: float
    current_a: float
    power_w: float
    power_factor_pct: int


def decode_h5086_notification(raw: bytes) -> H5086PowerReading:
    if len(raw) != 20:
        raise InvalidPowerPacket(f"expected 20-byte packet, got {len(raw)}")
    if raw[0] == 0xEE and raw[1] == 0x19 and xor_checksum(raw) == raw[19]:
        plaintext = raw[:16]
    else:
        plaintext = aes128_ecb_decrypt_block(H5086_PSK, raw[:16])
    if plaintext[0] != 0xEE or plaintext[1] != 0x19:
        raise InvalidPowerPacket(
            f"decrypted header {plaintext[:2].hex()} != ee19; "
            "key wrong or packet corrupt"
        )
    reading = H5086PowerReading(
        time_on_s=int.from_bytes(plaintext[2:5], "big"),
        accum_wh=int.from_bytes(plaintext[5:8], "big") / 10.0,
        voltage_v=int.from_bytes(plaintext[8:10], "big") / 100.0,
        current_a=int.from_bytes(plaintext[10:12], "big") / 100.0,
        power_w=int.from_bytes(plaintext[12:15], "big") / 100.0,
        power_factor_pct=plaintext[15],
    )
    # Plausibility guards from the source: a wrong key or torn
    # packet must not propagate as a reading.
    if not 50.0 <= reading.voltage_v <= 300.0:
        raise InvalidPowerPacket(f"implausible voltage {reading.voltage_v} V")
    if not 0.0 <= reading.current_a <= 20.0:
        raise InvalidPowerPacket(f"implausible current {reading.current_a} A")
    if not 0 <= reading.power_factor_pct <= 100:
        raise InvalidPowerPacket(f"implausible PF {reading.power_factor_pct}%")
    return reading


# ---------------------------------------------------------------------------
# 2. H5083 encrypted plug session (virtuald port, pure framing half)
#
# Handshake: write V1-wrapped [e7 01 <17 random> <xor>] under the
# static key; the reply unwraps under the static key and carries
# the per-connection session key at bytes[2:18]; then write
# V1-wrapped [e7 02 <17 random> <xor>] under the static key.
# Every frame after that (B1/B2 secret, switch, reads) is
# V1-wrapped under the session key.  Inbound: try session key
# first, then static; a candidate is accepted only if its XOR
# checksum validates.  Pairing: send AA B1 (wrapped) about once a
# second until the plug answers AA B1 01 <token>; it answers
# AA B1 00 until its button is pressed -- do not spin.
# ---------------------------------------------------------------------------

@dataclass(slots=True)
class H5083EncryptedSession:
    """Framing state for one H5083 connection (no I/O).

    ``random_bytes`` is injectable for deterministic tests; the
    default is ``os.urandom``.  The session key is excluded from
    repr and must never be logged.
    """

    session_key: bytes | None = None
    _random: object = None

    def __repr__(self) -> str:  # never leak key material
        return f"H5083EncryptedSession(established={self.session_key is not None})"

    def _rand17(self) -> bytes:
        if self._random is not None:
            return bytes(self._random(17))  # type: ignore[operator]
        return os.urandom(17)

    def handshake_frame(self, opcode: int) -> bytes:
        """Wrapped e7 handshake frame (opcode 1=start, 2=finish)."""
        if opcode not in (1, 2):
            raise ValueError("handshake opcode must be 1 or 2")
        body = bytes((0xE7, opcode)) + self._rand17()
        plain = body + bytes((xor_checksum(body + b"\x00"),))
        return v1_wrap_frame(plain, H5083_STATIC_KEY)

    def accept_handshake_reply(self, raw: bytes) -> bytes:
        """Unwrap the e7/01 reply and adopt bytes[2:18] as session key."""
        plain = v1_unwrap_frame(raw, H5083_STATIC_KEY)
        if plain[0] != 0xE7 or xor_checksum(plain) != plain[19]:
            raise ValueError("invalid H5083 handshake reply")
        self.session_key = plain[2:18]
        return self.session_key

    def wrap(self, plain_frame: bytes) -> bytes:
        if self.session_key is None:
            raise ValueError("H5083 session key not established yet")
        return v1_wrap_frame(plain_frame, self.session_key)

    def unwrap(self, raw: bytes) -> bytes | None:
        """Decrypted frame, or None if neither key validates it."""
        keys = ([self.session_key] if self.session_key else []) + [H5083_STATIC_KEY]
        for key in keys:
            plain = v1_unwrap_frame(raw, key)  # type: ignore[arg-type]
            if len(plain) == 20 and xor_checksum(plain) == plain[19]:
                return plain
        return None

    def invalidate(self) -> None:
        """Drop the session key on disconnect; a new connection
        must redo the handshake (the secret token is separate)."""
        self.session_key = None


# ---------------------------------------------------------------------------
# 3. Plug advertisement on/off state (virtuald port)
#
# Manufacturer-data layouts as implemented upstream:
#   H5080/H5083: last byte == 0x01 means on.
#   H5082: last byte bit1 = left outlet, bit0 = right outlet.
#     NOTE the outlet order is the reverse of the mask-switch
#     bitfield (bit i = outlet i) in plug_protocol; upstream
#     port_names order is (Left, Right) = (bit1, bit0).
#   H5086: byte[4] == 0x01 means on (older firmware 5 bytes,
#     current firmware appends a trailing 0x00, so [-1] is wrong).
# Returns None when the data is too short to carry the field.
# ---------------------------------------------------------------------------

def plug_advertisement_state(
    model: str, manufacturer_data: bytes
) -> tuple[bool, ...] | None:
    model = model.strip().upper()
    data = bytes(manufacturer_data)
    if model in ("H5080", "H5083"):
        if not data:
            return None
        return (data[-1] == 0x01,)
    if model == "H5082":
        if not data:
            return None
        return (bool(data[-1] & 0x2), bool(data[-1] & 0x1))
    if model == "H5086":
        if len(data) < 5:
            return None
        return (data[4] == 0x01,)
    raise ValueError(f"no advertisement state layout for {model!r}")


# ---------------------------------------------------------------------------
# 4. Fan frames captured on H7101/H7111 (digital-homesteaders, MIT)
#    Sent inside the V1 encrypted session on those models.
# ---------------------------------------------------------------------------

def build_fan_oscillation_frame(on: bool) -> bytes:
    """``33 16 <0|1> ff ff ff ff`` (captured; see module docstring
    for the disagreement with our APK-derived 33 1F 01 frame)."""
    return build_frame(0x33, 0x16, bytes((int(on), 0xFF, 0xFF, 0xFF, 0xFF)))


class FanEncryptedSession(H5083EncryptedSession):
    """V1 encrypted session for H7101/H7111 fans.

    Same two-stage e7 handshake/wrap as the H5083 session
    (digital-homesteaders ble_codec, MIT): handshake under the
    public app key, session key = decrypted reply bytes 2..18,
    frames AES-128-ECB first 16 bytes + RC4 last 4.  Pure
    framing only; coordinator transport switch is refused
    pending a hardware session test (see refusal above).
    """

    def __repr__(self) -> str:
        return f"FanEncryptedSession(established={self.session_key is not None})"


def build_fan_oscillation_frame_encrypted(
    session: FanEncryptedSession, on: bool
) -> bytes:
    """Captured oscillation frame wrapped in the fan session."""
    return session.wrap(build_fan_oscillation_frame(on))


def _mac_int(address: str) -> int | None:
    parts = address.strip().upper().split(":")
    if len(parts) != 6:
        return None
    try:
        value = 0
        for part in parts:
            if len(part) != 2:
                return None
            value = (value << 8) | int(part, 16)
        return value
    except ValueError:
        return None


def _mac_str(value: int) -> str:
    return ":".join(f"{(value >> shift) & 0xFF:02X}"
                    for shift in (40, 32, 24, 16, 8, 0))


def fan_advertised_address(model: str, base_address: str) -> str | None:
    """Advertised BLE address for a known fan: base MAC + 1.

    Only for FAN_ENCRYPTED_MODELS; other models return the base
    address unchanged.  Connect to the advertised address while
    retaining the base identity.  None on a malformed address.
    """
    value = _mac_int(base_address)
    if value is None:
        return None
    if model.strip().upper() in FAN_ENCRYPTED_MODELS:
        value = (value + 1) & 0xFFFFFFFFFFFF
    return _mac_str(value)


def fan_base_address(model: str, advertised_address: str) -> str | None:
    """Base identity for a known fan's advertised address (MAC - 1).

    Inverse of fan_advertised_address, gated to the same models:
    an unknown model's address is its own identity, unchanged, so
    a neighbouring device is never folded into another identity.
    None on a malformed address.
    """
    value = _mac_int(advertised_address)
    if value is None:
        return None
    if model.strip().upper() in FAN_ENCRYPTED_MODELS:
        value = (value - 1) & 0xFFFFFFFFFFFF
    return _mac_str(value)


def fan_identity_match(model: str, base_address: str,
                       advertised_address: str) -> bool:
    """True only when ``advertised_address`` is exactly the
    expected advertisement address for this known fan identity.
    Adjacent-MAC tolerance is never applied to unknown models,
    so a neighbouring device is never merged by MAC proximity.
    """
    expected = fan_advertised_address(model, base_address)
    if expected is None:
        return False
    seen = _mac_int(advertised_address)
    return seen is not None and _mac_str(seen) == expected


def build_fan_speed_frame(step: int) -> bytes:
    """``33 05 01 <step>``, step clamped 1..12 upstream."""
    return build_frame(0x33, 0x05, bytes((0x01, max(1, min(12, int(step))))))


# ---------------------------------------------------------------------------
# 5. H60B0 frames (lasswellt MIT / digital-homesteaders MIT)
# ---------------------------------------------------------------------------

#: H60B0 zone byte after 0x2C (ControlConfig4H60B0): 1=top, 3=bottom.
H60B0_ZONE_TOP = 0x01
H60B0_ZONE_BOTTOM = 0x03


def build_h60b0_ripple_flow_frame(speed: int) -> bytes:
    """``33 05 2c 01 03 <speed>`` TOP-zone ripple flow speed.

    Zone byte 0x01 = top (ControlConfig4H60B0.o); this is not a
    whole-device or generic ripple control.
    """
    if not 0 <= int(speed) <= 0xFF:
        raise ValueError("speed must be a single byte")
    return build_frame(0x33, 0x05, bytes((0x2C, 0x01, 0x03, int(speed))))


def build_h60b0_ct_frame(kelvin: int) -> bytes:
    """``33 05 2c 03 03 <kelvin BE16>`` BOTTOM-zone CT only.

    APK getBottomColorTemControlFromKelvin serializes
    [05, 2c, 03(bottom), subtype, kelvin BE16]; clamped
    2000-9000.  Never present this as whole-light CT.
    """
    kelvin = max(2000, min(9000, int(kelvin)))
    return build_frame(
        0x33, 0x05, bytes((0x2C, 0x03, 0x03, kelvin >> 8, kelvin & 0xFF))
    )


#: H60B0 sub-light power switches (APK 7.6.21 BleProtocolH60B0:
#: sub_switch=0x30, SUB_SWITCH_TOP=1, SUB_SWITCH_SIDE=2,
#: SUB_SWITCH_BOTTOM=3; ControlConfig4H60B0.j(byte, boolean)
#: serializes [0x30, subSwitch, enabled]).  This is NOT music.
#: Onboard music/ripple is sub_mode_music=0x13 with the captured
#: grammar in build_h60b0_music_effect_frame below.
H60B0_SUB_SWITCH_TOP = 0x01
H60B0_SUB_SWITCH_SIDE = 0x02
H60B0_SUB_SWITCH_BOTTOM = 0x03


def build_h60b0_sub_switch_frame(zone: int, on: bool) -> bytes:
    """``33 30 <zone> <0|1>`` sub-light power (zone 1=top, 2=side, 3=bottom)."""
    if zone not in (H60B0_SUB_SWITCH_TOP, H60B0_SUB_SWITCH_SIDE,
                    H60B0_SUB_SWITCH_BOTTOM):
        raise ValueError(f"H60B0 sub-switch zone must be 1, 2 or 3, got {zone!r}")
    return build_frame(0x33, 0x30, bytes((zone, int(on))))


def build_h60b0_side_light_frame(on: bool) -> bytes:
    """``33 30 02 <0|1>`` side-light power (formerly mislabelled music)."""
    return build_h60b0_sub_switch_frame(H60B0_SUB_SWITCH_SIDE, on)


#: H60B0 onboard music/ripple effects.  APK 7.6.21
#: BleProtocolH60B0: sub_mode=0x05, sub_mode_music=0x13.
#: Captured/LAN-confirmed grammar (digital-homesteaders MIT):
#: ``33 05 13 <code> 63``.  The seven presets work with the
#: select alone; "Custom" (0x30) additionally needs a palette
#: upload whose non-default colours were inferred, not
#: hardware-replayed, so Custom is deliberately excluded.
#: The source also sends 33 30 02 01 first, but APK semantics
#: make that side-light power, not music activation, so it is
#: not sent or labelled as part of this control.
H60B0_MUSIC_EFFECTS: dict[str, int] = {
    "rippling": 0x31,
    "hopping": 0x33,
    "flowing_light": 0x51,
    "luminous": 0x53,
    "bloom": 0x72,
    "rhythm": 0x82,
    "shiny": 0x83,
}


#: Default music sensitivity byte: the previously shipped fixed
#: 0x63 (99).  The speculative H60B0 .ksy names this byte
#: sensitivity; 0..99 is the range other Govee music selectors in
#: this tree use, and the default preserves the exact old frame.
H60B0_MUSIC_SENSITIVITY_DEFAULT = 99


def build_h60b0_music_effect_frame(effect: str, sensitivity: int = 99) -> bytes:
    """``33 05 13 <code> <sensitivity>`` onboard music select.

    Sensitivity defaults to 99 (0x63), byte-identical to the
    previously shipped frame.
    """
    try:
        code = H60B0_MUSIC_EFFECTS[effect]
    except KeyError:
        raise ValueError(
            f"unknown H60B0 music effect {effect!r}; evidenced "
            f"presets: {sorted(H60B0_MUSIC_EFFECTS)} (Custom "
            "palette upload is not hardware-replayed)") from None
    if type(sensitivity) is not int or not 0 <= sensitivity <= 99:
        raise ValueError("H60B0 music sensitivity must be 0..99")
    return build_frame(0x33, 0x05, bytes((0x13, code, sensitivity)))


def parse_h60b0_music_effect_frame(frame: bytes) -> str | None:
    """Effect slug from an exact music-effect frame, else None."""
    parsed = parse_h60b0_music_sensitivity_frame(frame)
    return parsed[0] if parsed is not None else None


def parse_h60b0_music_sensitivity_frame(frame: bytes) -> tuple[str, int] | None:
    """(effect slug, sensitivity) from an exact music frame."""
    frame = bytes(frame)
    if len(frame) != 20 or xor_checksum(frame) != frame[19]:
        return None
    if frame[:3] != bytes((0x33, 0x05, 0x13)) or frame[4] > 99:
        return None
    if any(frame[5:19]):
        return None
    for name, code in H60B0_MUSIC_EFFECTS.items():
        if frame[3] == code:
            return name, frame[4]
    return None


def build_h60b0_power_on_frame(value: str) -> bytes:
    """Pure ``33 41 02 <0=previous|1=on|2=off>`` (speculative .ksy).

    No profile status/read domain is declared for H60B0, so this
    is not wired as a verified entity; it exists so the exact
    layout is pinned and testable without inventing readback.
    """
    states = {"previous": 0, "on": 1, "off": 2}
    if value not in states:
        raise ValueError("power-on behaviour must be previous, on or off")
    return build_frame(0x33, 0x41, bytes((0x02, states[value])))


def parse_h60b0_source_info(body: bytes) -> dict | None:
    """Pure H60B0 source-info flag parse (speculative .ksy).

    High-nibble flags: master 0x80, top 0x40, side 0x20, bottom
    0x10.  Remaining bytes are returned opaque; no status grammar
    is wired from this alone.
    """
    if not isinstance(body, (bytes, bytearray)) or not body:
        return None
    flags = body[0]
    return {
        "master": bool(flags & 0x80), "top": bool(flags & 0x40),
        "side": bool(flags & 0x20), "bottom": bool(flags & 0x10),
        "opaque": bytes(body[1:]),
    }


def build_h60b0_music_palette_body(mode: int, palette, tail: bytes = b"") -> bytes:
    """Pure A3/41 counted-palette body ``41 <mode> <n> <RGB...> <tail>``.

    Not an upload: A3 transport/activation for Custom remains
    unwired and the packet gate refuses upload frames.
    """
    colours = list(palette)
    if type(mode) is not int or not 0 <= mode <= 255:
        raise ValueError("music mode must be a byte")
    if not 1 <= len(colours) <= 8:
        raise ValueError("music palette must carry 1..8 colours")
    if not isinstance(tail, (bytes, bytearray)):
        raise ValueError("music palette tail must be bytes")
    out = bytearray((0x41, mode, len(colours)))
    for colour in colours:
        if len(colour) != 3 or any(
                type(c) is not int or not 0 <= c <= 255 for c in colour):
            raise ValueError("palette colours must be RGB byte triples")
        out.extend(colour)
    return bytes(out) + bytes(tail)


def parse_h60b0_music_palette_body(body: bytes) -> dict | None:
    if not isinstance(body, (bytes, bytearray)) or len(body) < 3 or body[0] != 0x41:
        return None
    count = body[2]
    if not 1 <= count <= 8 or len(body) < 3 + 3 * count:
        return None
    return {"mode": body[1],
            "palette": [tuple(body[3 + 3 * i:6 + 3 * i]) for i in range(count)],
            "tail": bytes(body[3 + 3 * count:])}


def parse_h60b0_ct_frame(frame: bytes) -> int | None:
    """Kelvin from a native H60B0 BOTTOM-zone CT frame, else None.

    Exact shape only: ``33 05 2c 03 03 <kelvin BE16>`` + zero pad +
    XOR checksum, kelvin inside the builder's 2000-9000 clamp.
    """
    frame = bytes(frame)
    if len(frame) != 20 or frame[:5] != bytes((0x33, 0x05, 0x2C, 0x03, 0x03)):
        return None
    if any(frame[7:19]) or xor_checksum(frame) != frame[19]:
        return None
    kelvin = int.from_bytes(frame[5:7], "big")
    return kelvin if 2000 <= kelvin <= 9000 else None


def is_h60b0_native_frame(frame: bytes) -> bool:
    """True for exactly the three wired H60B0 native frame shapes.

    Used by the light packet validator as the model-gated
    allowance for frames the generated H600A grammar cannot parse:
    music effect ``33 05 13 <code> <sensitivity 0..99>``, ripple
    ``33 05 2c 01 03 <speed>``, CT (see
    :func:`parse_h60b0_ct_frame`) and sub-light power
    ``33 30 <1|2|3> <0|1>`` (top/side/bottom; not music -- see
    :func:`build_h60b0_sub_switch_frame`), each zero-padded with a
    valid XOR checksum.  Anything else
    (non-zero padding, bad checksum, other sub-bytes) is refused.
    """
    frame = bytes(frame)
    if len(frame) != 20 or xor_checksum(frame) != frame[19]:
        return False
    if parse_h60b0_ct_frame(frame) is not None:
        return True
    if parse_h60b0_music_effect_frame(frame) is not None:
        return True
    if frame[:5] == bytes((0x33, 0x05, 0x2C, 0x01, 0x03)):
        return not any(frame[6:19])
    if (frame[:2] == bytes((0x33, 0x30))
            and frame[2] in (H60B0_SUB_SWITCH_TOP, H60B0_SUB_SWITCH_SIDE,
                             H60B0_SUB_SWITCH_BOTTOM)
            and frame[3] in (0, 1)):
        return not any(frame[4:19])
    return False


def plug_advertisement_state_from_manufacturer_data(
    model: str,
    manufacturer_data: Mapping[int, bytes],
) -> tuple[bool, ...] | None:
    """Passive on/off state from a plug advertisement, if evidenced.

    Layouts exist only for H5080/H5082/H5083/H5086; any other
    model returns None rather than guessing a byte.  Payloads are
    tried in mapping order; the first long enough to carry the
    state field wins.  H5082's tuple is upstream (left, right)
    order -- the reverse of the mask switch bitfield -- so
    callers must not fold it into outlet readback state without
    that mapping being proven.
    """
    model = model.strip().upper()
    if model not in PLUG_ADVERTISEMENT_STATE_MODELS:
        return None
    for payload in manufacturer_data.values():
        state = plug_advertisement_state(model, bytes(payload))
        if state is not None:
            return state
    return None


# ---------------------------------------------------------------------------
# 6. H1232/H1252 ceiling zone frames (lasswellt MIT, issue #223)
#    Reporter-verified visually on hardware via ptReal in the source;
#    BLE GATT acceptance in this integration is not hardware-proven
#    here.  17 internal segments: bits 0-15 RGBIC ring, bit 16 main
#    panel.  Colour/Kelvin mask is 4-byte LE; brightness mask 3-byte LE.
# ---------------------------------------------------------------------------

CEILING_SEGMENT_COUNT = 17
CEILING_RING_MASK = 0xFFFF
CEILING_PANEL_MASK = 1 << 16
CEILING_WHOLE_MASK = CEILING_RING_MASK | CEILING_PANEL_MASK
CEILING_ZONE_MAIN = 0x00
CEILING_ZONE_RING = 0x01
CEILING_MIN_KELVIN = 2700
CEILING_MAX_KELVIN = 6500


def _ceiling_mask(mask: int) -> int:
    if isinstance(mask, bool) or not isinstance(mask, int) or not 1 <= mask <= CEILING_WHOLE_MASK:
        raise ValueError(f"ceiling segment mask outside 17-segment geometry: {mask!r}")
    return mask


def build_ceiling_segment_color_frame(mask: int, rgb: tuple[int, int, int]) -> bytes:
    """``33 05 15 01 <R> <G> <B> 00*5 <mask LE32>`` (H1232/H1252)."""
    mask = _ceiling_mask(mask)
    if len(rgb) != 3 or any(
        isinstance(c, bool) or not isinstance(c, int) or not 0 <= c <= 255 for c in rgb
    ):
        raise ValueError(f"RGB components must be bytes: {rgb!r}")
    return build_frame(
        0x33, 0x05,
        bytes((0x15, 0x01, *rgb, 0, 0, 0, 0, 0)) + mask.to_bytes(4, "little"),
    )


def build_ceiling_segment_brightness_frame(mask: int, pct: int) -> bytes:
    """``33 05 15 02 <pct 0-100> <mask LE24>`` (H1232/H1252)."""
    mask = _ceiling_mask(mask)
    if isinstance(pct, bool) or not isinstance(pct, int) or not 0 <= pct <= 100:
        raise ValueError(f"ceiling segment brightness pct outside 0-100: {pct!r}")
    return build_frame(
        0x33, 0x05, bytes((0x15, 0x02, pct)) + mask.to_bytes(3, "little")
    )


def build_ceiling_segment_kelvin_frame(
    mask: int, kelvin: int, white_rgb: tuple[int, int, int]
) -> bytes:
    """Zone CT (H1252 verified 2700/6500 K panel+ring in source).

    ``33 05 15 01 FF FF FF <kelvin BE16> <white RGB> <mask LE32>``.
    Kelvin outside 2700-6500 is refused, never silently clamped here;
    callers normalise against the profile range first.
    """
    mask = _ceiling_mask(mask)
    if isinstance(kelvin, bool) or not isinstance(kelvin, int) or not (
        CEILING_MIN_KELVIN <= kelvin <= CEILING_MAX_KELVIN
    ):
        raise ValueError(f"ceiling Kelvin outside 2700-6500: {kelvin!r}")
    if len(white_rgb) != 3 or any(
        isinstance(c, bool) or not isinstance(c, int) or not 0 <= c <= 255
        for c in white_rgb
    ):
        raise ValueError(f"white-point RGB components must be bytes: {white_rgb!r}")
    return build_frame(
        0x33, 0x05,
        bytes((0x15, 0x01, 0xFF, 0xFF, 0xFF))
        + kelvin.to_bytes(2, "big")
        + bytes(white_rgb)
        + mask.to_bytes(4, "little"),
    )


def build_ceiling_zone_switch_frame(zone: int, on: bool) -> bytes:
    """``33 30 <zone> <0|1>`` H1252 only (main=0, ring=1)."""
    if zone not in (CEILING_ZONE_MAIN, CEILING_ZONE_RING):
        raise ValueError(f"ceiling zone must be 0 (main) or 1 (ring), got {zone!r}")
    return build_frame(0x33, 0x30, bytes((zone, int(on))))


def parse_ceiling_zone_report(frame: bytes) -> tuple[bool, bool] | None:
    """``aa 30 <main> <ring>`` report -> (main_on, ring_on), else None.

    Exact shape only; the source evidences this frame in the cloud
    push path, so it is parsed for tests/diagnostics and not claimed
    as a BLE notification layout.
    """
    frame = bytes(frame)
    if len(frame) != 20 or frame[:2] != bytes((0xAA, 0x30)):
        return None
    if frame[2] not in (0, 1) or frame[3] not in (0, 1):
        return None
    if any(frame[4:19]) or xor_checksum(frame) != frame[19]:
        return None
    return bool(frame[2]), bool(frame[3])


@dataclass(frozen=True, slots=True)
class CeilingStaticWrite:
    mask: int
    rgb: tuple[int, int, int] | None = None
    kelvin: int | None = None
    white_rgb: tuple[int, int, int] | None = None
    brightness_pct: int | None = None


def parse_ceiling_static_write(frame: bytes) -> CeilingStaticWrite | None:
    """Parse exactly the wired ceiling colour/Kelvin/brightness shapes."""
    frame = bytes(frame)
    if len(frame) != 20 or xor_checksum(frame) != frame[19]:
        return None
    if frame[:4] == bytes((0x33, 0x05, 0x15, 0x01)):
        if any(frame[16:19]):
            return None
        mask = int.from_bytes(frame[12:16], "little")
        if not 1 <= mask <= CEILING_WHOLE_MASK:
            return None
        rgb = (frame[4], frame[5], frame[6])
        kelvin = int.from_bytes(frame[7:9], "big")
        if rgb == (0xFF, 0xFF, 0xFF) and CEILING_MIN_KELVIN <= kelvin <= CEILING_MAX_KELVIN:
            return CeilingStaticWrite(
                mask=mask, kelvin=kelvin,
                white_rgb=(frame[9], frame[10], frame[11]),
            )
        if any(frame[7:12]):
            return None
        return CeilingStaticWrite(mask=mask, rgb=rgb)
    if frame[:4] == bytes((0x33, 0x05, 0x15, 0x02)):
        if any(frame[8:19]) or frame[4] > 100:
            return None
        mask = int.from_bytes(frame[5:8], "little")
        if not 1 <= mask <= CEILING_WHOLE_MASK:
            return None
        return CeilingStaticWrite(mask=mask, brightness_pct=frame[4])
    return None


def is_ceiling_native_frame(frame: bytes, *, zone_switches: bool) -> bool:
    """True for exactly the wired ceiling shapes (pad+XOR verified)."""
    if parse_ceiling_static_write(frame) is not None:
        return True
    if not zone_switches:
        return False
    frame = bytes(frame)
    return (
        len(frame) == 20
        and xor_checksum(frame) == frame[19]
        and frame[:2] == bytes((0x33, 0x30))
        and frame[2] in (CEILING_ZONE_MAIN, CEILING_ZONE_RING)
        and frame[3] in (0, 1)
        and not any(frame[4:19])
    )
