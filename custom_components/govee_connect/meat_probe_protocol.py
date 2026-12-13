"""Pure ptReal protocol for H5192/H5194 meat-probe thermometers.

Evidence (text-only read, 2026-12-13; nothing extracted or run):
lasswellt/govee-homeassistant ``api/probe_thermometer.py`` at HEAD
``1bc6e2f`` (file SHA ``67f8ce9``) and ``api/ble_packet.py`` (file
SHA ``36157a2``), reverse-engineered on real H5192 hardware
(#174/#185, firmware 1.00.81) and confirmed on a real H5194
(4730b8f, issue #197, incl. probes 3/4 status offsets and the
limits-write round-trip); register map in that project's
``docs/govee-protocol-reference.md`` section 6.8.  MIT licensed;
see ``LICENSE.lasswellt-MIT`` / NOTICE.

Wire facts implemented exactly as evidenced:

* 20-byte frames, XOR checksum of bytes 0..18 at byte 19, zero
  padding.  Byte 0 = 0xAA read / 0x33 write, byte 1 = register,
  byte 2 = probe number.
* Register 0x24: probe data.  Read ``AA 24 <probe>``; reply carries
  the newest (core, ambient) pair at offset 22.
* Register 0x12: all four alarm limits.  Read ``AA 12 <probe>``;
  frame carries four int16 from offset 3 (core_max, core_min,
  ambient_max, ambient_min), byte 11 = 0xEE when any limit is set
  else 0xFF, bytes 12-13 = FF FF.  Write is the same layout with
  prefix 0x33; an unset limit is the 0xFFFF sentinel.
* Register 0x0F: status frame (byte 1 == 0x0F; byte 0 varies and
  does not identify the frame).  Six int16 per probe on a 16-byte
  stride from offset 10: core, core_max, core_min, ambient,
  ambient_max, ambient_min.  Probes 3/4 at offsets 42/58 confirmed
  on H5194.
* All temperatures are signed int16 **big-endian**, hundredths of
  a degree Celsius (scale 100.0); 0xFFFF is the not-present/unset
  sentinel, checked unsigned before the signed conversion.

These are pull devices: they never volunteer a reading, they only
answer read requests over the account AWS IoT ptReal channel
(payload as base64 blocks in ``op.command``).  This module is the
pure protocol + pull planner + reply state tracker.  It opens no
session: this tree has no AWS IoT account transport (the cloud
lane is Developer-API-key only, no account password by design),
so nothing here is wired to a live transport yet -- see
``blocked_routes.py`` H5192/H5194 records and ``account_mqtt.py``
(traced bootstrap/session, opt-in/default-off, no production
caller yet).  H5196/H5199 are deliberately absent from *this*
grammar: they have their own local BLE stack
(``h5199_ble_protocol.py``) and must not inherit ptReal registers
by family name.  H5610 remains absent (separate batch).
"""

from __future__ import annotations

import base64
import binascii
import struct
from dataclasses import dataclass, field

__all__ = [
    "MEAT_PROBE_MODELS",
    "PROBE_COUNT_BY_SKU",
    "ProbeLimits",
    "ProbeReading",
    "MeatProbeState",
    "probes_for_sku",
    "build_probe_read_frame",
    "build_limits_read_frame",
    "build_limits_write_frame",
    "pull_poll_frames",
    "encode_frame_base64",
    "concat_command_blocks",
    "verify_checksum",
    "parse_status_frame",
    "parse_probe_reading",
    "parse_limits_frame",
]

READ_PREFIX = 0xAA
WRITE_PREFIX = 0x33
REGISTER_PROBE_DATA = 0x24
REGISTER_LIMITS = 0x12
REGISTER_STATUS = 0x0F
SENTINEL = 0xFFFF
SCALE = 100.0
FRAME_SIZE = 20

PROBE_COUNT_BY_SKU: dict[str, int] = {"H5192": 2, "H5194": 4}
MEAT_PROBE_MODELS = frozenset(PROBE_COUNT_BY_SKU)

_STATUS_FIELDS = (
    "core", "core_max", "core_min",
    "ambient", "ambient_max", "ambient_min",
)
_LIMITS_FIELDS = ("core_max", "core_min", "ambient_max", "ambient_min")
_LIMITS_ANY_SET = 0xEE
_LIMITS_NONE_SET = 0xFF


def probes_for_sku(sku: str) -> tuple[int, ...]:
    """Probe numbers for an evidenced SKU; unknown SKUs raise.

    No default is invented: H5196/H5199 use their own local BLE
    map (h5199_ble_protocol) and H5610 is separate; none may
    silently inherit this ptReal grammar.
    """
    count = PROBE_COUNT_BY_SKU.get(sku.strip().upper())
    if count is None:
        raise ValueError(f"no evidenced meat-probe register map for {sku!r}")
    return tuple(range(1, count + 1))


@dataclass(frozen=True, slots=True)
class ProbeLimits:
    """The four alarm limits of one probe, degrees Celsius."""

    core_max: float | None = None
    core_min: float | None = None
    ambient_max: float | None = None
    ambient_min: float | None = None


@dataclass(frozen=True, slots=True)
class ProbeReading:
    """One probe's current core/ambient temperatures (degC)."""

    probe: int
    core_c: float | None
    ambient_c: float | None


def _seal(data: bytes) -> bytes:
    if len(data) > FRAME_SIZE - 1:
        raise ValueError("frame data does not fit the 20-byte envelope")
    frame = bytearray(FRAME_SIZE)
    frame[: len(data)] = data
    checksum = 0
    for byte in frame[: FRAME_SIZE - 1]:
        checksum ^= byte
    frame[FRAME_SIZE - 1] = checksum
    return bytes(frame)


def _check_probe(probe: int) -> int:
    if probe not in (1, 2, 3, 4):
        raise ValueError("probe must be 1..4")
    return probe


def build_probe_read_frame(probe: int) -> bytes:
    """``AA 24 <probe>`` read request for current core/ambient."""
    return _seal(bytes([READ_PREFIX, REGISTER_PROBE_DATA, _check_probe(probe)]))


def build_limits_read_frame(probe: int) -> bytes:
    """``AA 12 <probe>`` read request for the four alarm limits."""
    return _seal(bytes([READ_PREFIX, REGISTER_LIMITS, _check_probe(probe)]))


def build_limits_write_frame(probe: int, limits: ProbeLimits) -> bytes:
    """``33 12 <probe>`` write setting all four limits at once.

    The device has no partial update; a None limit is written as
    the 0xFFFF sentinel (how the device itself reports "no limit").
    Byte 11 is 0xEE when any limit is set, else 0xFF; bytes 12-13
    are FF FF, exactly as captured upstream.
    """
    data = bytearray([WRITE_PREFIX, REGISTER_LIMITS, _check_probe(probe)])
    values = (
        limits.core_max, limits.core_min,
        limits.ambient_max, limits.ambient_min,
    )
    for value in values:
        if value is None:
            data += SENTINEL.to_bytes(2, "big")
        else:
            data += struct.pack(">h", round(float(value) * SCALE))
    data.append(_LIMITS_ANY_SET if any(v is not None for v in values)
                else _LIMITS_NONE_SET)
    data += b"\xff\xff"
    return _seal(bytes(data))


def pull_poll_frames(sku: str) -> tuple[bytes, ...]:
    """One pull cycle: probe-data + limits read per actual probe.

    A 2-probe H5192 is never queried for probes 3/4.  The caller
    (a future AWS IoT account transport) sends these as ptReal
    ``op.command`` base64 blocks and feeds replies to
    :meth:`MeatProbeState.ingest_frame`.
    """
    frames: list[bytes] = []
    for probe in probes_for_sku(sku):
        frames.append(build_probe_read_frame(probe))
        frames.append(build_limits_read_frame(probe))
    return tuple(frames)


def encode_frame_base64(frame: bytes) -> str:
    """Base64 block form used in ptReal ``op.command`` lists."""
    return base64.b64encode(frame).decode("ascii")


def concat_command_blocks(commands: list[str]) -> bytes | None:
    """Join the base64 blocks of an ``op.command`` list into a frame."""
    if not commands:
        return None
    try:
        return b"".join(base64.b64decode(block) for block in commands)
    except (binascii.Error, TypeError, ValueError):
        return None


def verify_checksum(raw: bytes) -> bool:
    """True if the first 20 bytes carry a valid XOR checksum."""
    if len(raw) < FRAME_SIZE:
        return False
    checksum = 0
    for byte in raw[: FRAME_SIZE - 1]:
        checksum ^= byte
    return checksum == raw[FRAME_SIZE - 1]


def _read_temperature(raw: bytes, offset: int) -> float | None:
    if offset + 2 > len(raw):
        return None
    if struct.unpack_from(">H", raw, offset)[0] == SENTINEL:
        return None
    return struct.unpack_from(">h", raw, offset)[0] / SCALE


def parse_status_frame(
    raw: bytes, sku: str | None = None
) -> dict[int, dict[str, float | None]] | None:
    """Decode a 0x0F status frame into per-probe readings+limits.

    Only byte 1 identifies the frame (byte 0 varies: 0x40..0x47,
    0x64 on H5194 observed).  With *sku*, only that model's probes
    are returned; without it, all four slots are decoded with
    bounds checks (a short H5192 frame yields None fields, never
    invented values).
    """
    if len(raw) < 40 or raw[1] != REGISTER_STATUS:
        return None
    probes = probes_for_sku(sku) if sku is not None else (1, 2, 3, 4)
    result: dict[int, dict[str, float | None]] = {}
    for probe in probes:
        base = 10 + 16 * (probe - 1)
        result[probe] = {
            name: _read_temperature(raw, base + 2 * index)
            for index, name in enumerate(_STATUS_FIELDS)
        }
    return result


def parse_probe_reading(raw: bytes) -> ProbeReading | None:
    """Decode a 0x24 frame: probe at byte 2, pair at offset 22."""
    if len(raw) < 26 or raw[1] != REGISTER_PROBE_DATA:
        return None
    probe = raw[2]
    if probe not in (1, 2, 3, 4):
        return None
    return ProbeReading(
        probe=probe,
        core_c=_read_temperature(raw, 22),
        ambient_c=_read_temperature(raw, 24),
    )


def parse_limits_frame(raw: bytes) -> tuple[int, ProbeLimits] | None:
    """Decode a 0x12 frame: probe at byte 2, four int16 from 3."""
    if len(raw) < 11 or raw[1] != REGISTER_LIMITS:
        return None
    probe = raw[2]
    if probe not in (1, 2, 3, 4):
        return None
    values = {
        name: _read_temperature(raw, 3 + 2 * index)
        for index, name in enumerate(_LIMITS_FIELDS)
    }
    return probe, ProbeLimits(**values)


@dataclass(slots=True)
class MeatProbeState:
    """Merged per-probe state from pull replies / status frames.

    Transport-agnostic: a future AWS IoT account transport feeds
    every inbound frame here; unknown/foreign frames are ignored
    (return False) rather than guessed at.
    """

    sku: str
    readings: dict[int, ProbeReading] = field(default_factory=dict)
    limits: dict[int, ProbeLimits] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.sku = self.sku.strip().upper()
        probes_for_sku(self.sku)  # raises for unevidenced SKUs

    def ingest_frame(self, raw: bytes) -> bool:
        """Merge one inbound frame; True if it carried probe data."""
        if len(raw) < 2:
            return False
        if raw[1] == REGISTER_STATUS:
            decoded = parse_status_frame(raw, self.sku)
            if decoded is None:
                return False
            for probe, fields in decoded.items():
                self.readings[probe] = ProbeReading(
                    probe, fields["core"], fields["ambient"]
                )
                self.limits[probe] = ProbeLimits(
                    core_max=fields["core_max"],
                    core_min=fields["core_min"],
                    ambient_max=fields["ambient_max"],
                    ambient_min=fields["ambient_min"],
                )
            return True
        if raw[1] == REGISTER_PROBE_DATA:
            reading = parse_probe_reading(raw)
            if reading is None or reading.probe not in probes_for_sku(self.sku):
                return False
            self.readings[reading.probe] = reading
            return True
        if raw[1] == REGISTER_LIMITS:
            parsed = parse_limits_frame(raw)
            if parsed is None or parsed[0] not in probes_for_sku(self.sku):
                return False
            self.limits[parsed[0]] = parsed[1]
            return True
        return False
