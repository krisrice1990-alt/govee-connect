"""H613A/B/D/E current-state readback grammar (APK 7.6.21 h613839).

Evidence trail (Govee Home 7.6.21-1119 excerpts supplied with the
v0.7.4 review; paths under ``evidence/review-output/APK-7.6.21-evidence``):

- ``h613839/adjust/BleReadManager.f()`` (classes2) registers the read
  controllers for this family: ``SwitchController``,
  ``BrightnessController`` and h613839 ``ModeController`` (plus
  identity/timer controllers this module does not claim).
  ``BleReadManager.g()`` returns a fresh ``ModeController``.
- ``base2light/ble/controller/AbsSingleController``: read proType is
  ``0xAA`` (-86), write proType is ``0x33`` (51); frames are
  ``BleUtils.generate20Bytes(proType, commandType, payload)``.  A read
  reply's valid bytes are ``frame[2:19]``; a write result is
  ``frame[2] == 0`` (success) with payload from ``frame[3]``.  That is
  why ``AA 05 00 ...`` is a mode-write ACK, never a mode read, and why
  ``AA 01 00`` / ``AA 04 00`` are ambiguous without pending-query
  context (switch/brightness write ACK vs power-off / zero reply).
- ``SwitchController`` command type 1, ``parseValidBytes``:
  ``valid[0] != 0`` is on.  ``BrightnessController`` command type 4,
  ``parseValidBytes``: unsigned ``valid[0]`` is the raw brightness
  byte (percent or pact-selected register; decoding lives with the
  profile, not here).
- ``AbsModeController`` command type 5; its read payload ``p()`` is
  ``{1}`` (query selector 01, so the query is ``AA 05 01 ...``), and
  ``parseValidBytes`` hands the valid bytes to ``AbsMode.parse``.
- ``h613839/ble/Mode.parseSubMode`` dispatch on the submode byte:
  3 = music, 14 = music params, 4 = scenes, 10 = new DIY, anything
  else = ``SubModeColor``.  ``SubModeScenes.parse`` reads the scene
  code as a signed little-endian short from the two bytes after the
  submode byte, mirroring its write bytes ``{4, code_lo, code_hi}``.
- Static colour body ``0x0D``: the write payload layout is evidenced
  by ``Bytes.p``/``Bytes.A`` (classes11 pact new-detail colour
  config): ``[13, R, G, B, kelvin_hi, kelvin_lo, companion R, G, B]``
  with Kelvin big-endian (``getSignedBytesFor2(kelvin, true)``), and
  by this repo's shipped H613E static frames.  ``SubModeColor.parse``
  itself is NOT in the supplied excerpts, so the read-side symmetry
  of that layout is implemented but explicitly hardware-unverified;
  unknown submodes report colour mode with no invented RGB/Kelvin,
  and music/DIY submodes report the mode kind with no invented
  slug/code (their parse bodies are likewise not excerpted).

Revision qualification: ``h613839/sku/Sku.supportSku`` admits
H6138/H6139 unconditionally and H613A-F only at the sentinel pact
(65535, 255) via ``NewRgb2TLUtil.isNewRgb2TL``; ordinary pacts
(e.g. the observed H613E pact 10/1) route through the pact
new-detail path whose read controllers are not in the excerpts.
This module is therefore wired only for H613A/B/D/E (the models
whose command/effect profiles are already qualified in this repo),
brightness decoding follows the pact-selected profile wire range,
and every branch stays implemented-unverified until a physical
reply is observed.  H613C/F share the family evidence but their
repo profiles are unqualified catalogue rows, so readback is not
wired for them.  Firmware/hardware identity reads are not claimed:
``SoftVersionController``/``HardVersionController`` command types
are not in the excerpts.
"""

from __future__ import annotations

from dataclasses import dataclass

from .transport import xor_checksum

GRAMMAR = "H613839"
MODELS = frozenset({"H613A", "H613B", "H613D", "H613E"})

PRO_READ = 0xAA
CMD_SWITCH = 0x01
CMD_BRIGHTNESS = 0x04
CMD_MODE = 0x05
MODE_QUERY_SELECTOR = 0x01

SUBMODE_MUSIC = 0x03
SUBMODE_SCENES = 0x04
SUBMODE_DIY = 0x0A
SUBMODE_MUSIC_PARAMS = 0x0E
SUBMODE_STATIC = 0x0D

_DOMAIN_BY_COMMAND = {
    CMD_SWITCH: "power",
    CMD_BRIGHTNESS: "brightness",
    CMD_MODE: "colour_mode",
}
_COMMAND_BY_DOMAIN = {domain: command for command, domain in _DOMAIN_BY_COMMAND.items()}


@dataclass(frozen=True, slots=True)
class H613839Status:
    """One parsed read reply; unknown fields stay None, never invented."""

    domain: str
    is_on: bool | None = None
    brightness_register: int | None = None
    submode: int | None = None
    rgb: tuple[int, int, int] | None = None
    kelvin: int | None = None
    companion_rgb: tuple[int, int, int] | None = None
    scene_code: int | None = None
    raw_body: bytes = b""


def build_query(domain: str) -> bytes:
    """Exact AA query frame for one read domain (selector 01 for mode)."""
    try:
        command = _COMMAND_BY_DOMAIN[domain]
    except KeyError:
        raise ValueError(f"unknown H613839 read domain {domain!r}") from None
    frame = bytearray(20)
    frame[0] = PRO_READ
    frame[1] = command
    if command == CMD_MODE:
        frame[2] = MODE_QUERY_SELECTOR
    frame[19] = xor_checksum(frame[:19])
    return bytes(frame)


def _envelope_ok(frame: bytes) -> bool:
    return (
        len(frame) == 20
        and frame[0] == PRO_READ
        and frame[1] in _DOMAIN_BY_COMMAND
        and xor_checksum(frame[:19]) == frame[19]
    )


def classify_frame(
    frame: bytes, *, pending_domain: str | None = None
) -> tuple[str, H613839Status | None, str]:
    """Classify one inbound frame as ``ack``, ``status`` or ``reject``.

    ``pending_domain`` is the domain of the query currently awaiting
    a reply on this connection (generation/deadline checked by the
    caller).  Without it, a zero value byte is a write ACK, not
    state: ``AA 05 00`` always, ``AA 01 00``/``AA 04 00`` unless the
    matching query is pending.  Non-zero replies are unambiguous
    device reports and are accepted as notifications even when no
    query is pending (external change), subject to the caller's
    expectation guards.
    """
    if len(frame) != 20:
        return "reject", None, "invalid_length"
    if frame[0] != PRO_READ or frame[1] not in _DOMAIN_BY_COMMAND:
        return "reject", None, "unsupported_domain"
    if xor_checksum(frame[:19]) != frame[19]:
        return "reject", None, "invalid_checksum"
    domain = _DOMAIN_BY_COMMAND[frame[1]]
    value = frame[2]
    if domain == "colour_mode" and value == 0:
        # AA0500: AbsSingleController write result (frame[2]==0),
        # never a mode read; submode 0 is not a Mode dispatch value.
        return "ack", None, "mode_write_ack"
    if value == 0 and pending_domain != domain:
        return "ack", None, f"{domain}_write_ack_or_ambiguous_zero"
    body = bytes(frame[2:19])
    if domain == "power":
        return "status", H613839Status(domain, is_on=value != 0, raw_body=body), "status_parsed"
    if domain == "brightness":
        return (
            "status",
            H613839Status(domain, brightness_register=value, raw_body=body),
            "status_parsed",
        )
    # Colour mode: valid[0] is the submode byte (Mode.parseSubMode).
    submode = value
    if submode == SUBMODE_SCENES:
        code = body[1] | (body[2] << 8)
        if code >= 0x8000:
            code -= 0x10000
        return (
            "status",
            H613839Status(domain, submode=submode, scene_code=code, raw_body=body),
            "status_parsed",
        )
    if submode == SUBMODE_STATIC:
        rgb = (body[1], body[2], body[3])
        kelvin = (body[4] << 8) | body[5]
        companion = (body[6], body[7], body[8])
        return (
            "status",
            H613839Status(
                domain,
                submode=submode,
                rgb=rgb,
                kelvin=kelvin,
                companion_rgb=companion,
                raw_body=body,
            ),
            "status_parsed",
        )
    # Music (3/14), DIY (10) and any other SubModeColor fallthrough:
    # the mode kind is evidenced, the body layout is not excerpted.
    return "status", H613839Status(domain, submode=submode, raw_body=body), "status_parsed"


def parse_status_reply(
    frame: bytes, *, pending_domain: str | None = None
) -> H613839Status | None:
    """Parsed status, or None for ACK-shaped/malformed frames."""
    kind, status, _reason = classify_frame(frame, pending_domain=pending_domain)
    return status if kind == "status" else None


def require_query(frame: bytes, read_domains: object) -> None:
    """Packet gate for outbound queries: exact frame, authorised domain.

    Used instead of the generated adapter's validator for this
    grammar so the AA query shapes stay owned by the APK evidence
    above, not by a sibling family's schema.
    """
    allowed = {getattr(domain, "value", domain) for domain in read_domains}  # type: ignore[union-attr]
    for domain in allowed:
        if domain in _COMMAND_BY_DOMAIN and frame == build_query(str(domain)):
            return
    raise ValueError("packet is not an authorised H613839 status query")
