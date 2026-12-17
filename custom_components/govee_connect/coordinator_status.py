"""Coordinator status DTOs and semantic parsing."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, cast

from .const import (
    PERCENT_BRIGHTNESS_STATUS_GRAMMARS,
    VIDEO_GRAMMARS,
    WHOLE_BULB_GRAMMARS,
    ModelProfile,
    ReadDomain,
    get_profile,
)
from .generated_protocol_adapter import (
    boolean_control_is_authorized,
    boolean_control_name,
    parse_status_result,
    video_parameters_from_detail,
)
from .h613839_status import GRAMMAR as H613839_GRAMMAR
from .h613839_status import H613839Status, classify_frame as classify_h613839_frame
from .h6181_protocol import H6181ColourMode, H6181Status
from .music_protocol import music_slug_for
from .speculative_grammar_protocol import SpeculativeStatus
from .protocol_core import ProtocolParseRejection, ProtocolParseResult
from .protocol_h6179 import ParsedH6179Status, parse_h6179_status_result
from .scenes import scene_key_for_code

StatusDomain = ReadDomain


_STATUS_DOMAIN_NAMES = {
    "power": StatusDomain.POWER,
    "brightness": StatusDomain.BRIGHTNESS,
    "colormode": StatusDomain.COLOUR_MODE,
    "colour_mode": StatusDomain.COLOUR_MODE,
    "mode": StatusDomain.MODE,
    "fw_version": StatusDomain.FIRMWARE,
    "firmware": StatusDomain.FIRMWARE,
    "hw_version": StatusDomain.HARDWARE,
    "hardware": StatusDomain.HARDWARE,
    "subordinate_20": StatusDomain.SUBORDINATE_20,
    "subordinate_21": StatusDomain.SUBORDINATE_21,
    "display_setting": StatusDomain.DISPLAY_SETTING,
    "relative_brightness": StatusDomain.RELATIVE_BRIGHTNESS,
    "segments": StatusDomain.SEGMENTS,
    "legacy_segments": StatusDomain.SEGMENTS,
    "configured_strings": StatusDomain.CONFIGURED_STRINGS,
    "physical_ic_count": StatusDomain.PHYSICAL_IC_COUNT,
    "installation_direction": StatusDomain.INSTALLATION_DIRECTION,
    "camera_health": StatusDomain.CAMERA_HEALTH,
    "low_blue_light": StatusDomain.LOW_BLUE_LIGHT,
}


@dataclass(frozen=True, slots=True)
class ParsedStatusEnvelope:
    domain: StatusDomain
    raw_domain: int
    payload: bytes
    generated: Any


def decode_status_frame_result(
    frame: bytes,
    model: str = "H617A",
    *,
    profile: ModelProfile | None = None,
    pending_domain: str | None = None,
) -> ProtocolParseResult:
    effective_profile = profile or get_profile(model)
    if effective_profile.status_grammar == H613839_GRAMMAR:
        # Pending-query context is the notification handler's job;
        # a bare decode treats zero value bytes as ACK-shaped, so
        # AA0500/AA0100/AA0400 never decode as fabricated state here.
        kind, status, reason = classify_h613839_frame(frame, pending_domain=pending_domain)
        if kind != "status" or status is None:
            return ProtocolParseResult(
                None,
                "h613839_status",
                ProtocolParseRejection(reason)
                if reason in {item.value for item in ProtocolParseRejection}
                else ProtocolParseRejection.SCHEMA_REJECTED,
            )
        return ProtocolParseResult(
            ParsedStatusEnvelope(
                domain=_STATUS_DOMAIN_NAMES[status.domain],
                raw_domain=frame[1],
                payload=bytes(frame[2:-1]),
                generated=status,
            ),
            "h613839_status",
            None,
        )
    result = (
        parse_h6179_status_result(frame)
        if effective_profile.status_grammar == "H6179"
        else parse_status_result(frame, model, profile=effective_profile)
    )
    if result.parsed is None:
        return result
    generated = result.parsed
    domain = generated.domain
    domain_name = domain if isinstance(domain, str) else getattr(domain, "name", "")
    return ProtocolParseResult(
        ParsedStatusEnvelope(
            domain=_STATUS_DOMAIN_NAMES.get(domain_name, StatusDomain.OTHER),
            raw_domain=frame[1],
            payload=bytes(frame[2:-1]),
            generated=generated,
        ),
        result.parser,
        None,
    )


def decode_status_frame(
    frame: bytes, model: str = "H617A", *, profile: ModelProfile | None = None
) -> ParsedStatusEnvelope | None:
    """Parse one fixed-size status notification with its model-specific Kaitai class."""
    return cast(ParsedStatusEnvelope | None, decode_status_frame_result(frame, model, profile=profile).parsed)


def status_is_authorized(decoded: ParsedStatusEnvelope, profile: ModelProfile) -> bool:
    """Boolean registers have independent authorization, not the catch-all OTHER domain."""
    domain = decoded.generated.domain
    domain_name = domain if isinstance(domain, str) else getattr(domain, "name", "")
    if domain_name == "bar_enable":
        return profile.setting_grammar == "H6046" and bool(profile.boolean_controls)
    if domain_name == "power_off_memory" and profile.setting_grammar == "H6046":
        return False
    if domain_name == "power_on_behaviour":
        return profile.supports_power_on_behaviour
    if decoded.domain is ReadDomain.LOW_BLUE_LIGHT:
        return profile.setting_grammar == "H6072" and profile.supports_low_blue_light
    control = boolean_control_name(domain_name)
    if control is not None:
        return boolean_control_is_authorized(control, profile)
    if decoded.domain is ReadDomain.PHYSICAL_IC_COUNT:
        return profile.can_read(ReadDomain.PHYSICAL_IC_COUNT)
    return profile.command_operations is None or profile.can_read(decoded.domain)


class ParsedMode(Enum):
    """Operating mode from a colour-mode reply."""

    UNKNOWN = auto()
    COLOUR = auto()
    SCENE = auto()
    DIY = auto()
    MUSIC = auto()
    VIDEO = auto()


@dataclass(frozen=True)
class ParsedColorModeResponse:
    mode: ParsedMode = ParsedMode.UNKNOWN
    effect: str | None = None
    scene_code: int | None = None
    diy_code: int | None = None
    music_mode: str | None = None
    video_mode: str | None = None
    video_parameters: dict[str, Any] | None = None
    video_full_screen: bool | None = None
    video_saturation: int | None = None
    video_sound_effects: bool | None = None
    video_sound_effects_softness: int | None = None
    music_sensitivity: int | None = None
    music_calm: bool | None = None
    music_color: tuple[int, int, int] | None = None
    music_color_present: bool = True
    music_fixed_colour: bool | None = None
    music_left_colour: int | None = None
    music_right_colour: int | None = None
    rgb_color: tuple[int, int, int] | None = None
    color_temp_kelvin: int | None = None
    white_brightness: int | None = None
    multi_effect_flag: int | None = None
    left_bar_kelvin: int | None = None
    right_bar_kelvin: int | None = None
    raw_mode: int | None = None


def parse_color_mode(generated: Any, model: str, *, profile: ModelProfile | None = None) -> ParsedColorModeResponse:
    profile = profile or get_profile(model)
    if isinstance(generated, H613839Status):
        if generated.domain != "colour_mode":
            return ParsedColorModeResponse()
        submode = generated.submode
        if submode == 0x04:  # SubModeScenes: signed LE selector
            scene_code = int(generated.scene_code or 0)
            if scene_code < 0:
                raise ValueError("scene selector is negative")
            return ParsedColorModeResponse(
                mode=ParsedMode.SCENE,
                effect=scene_key_for_code(model, scene_code, profile=profile),
                scene_code=scene_code,
            )
        if submode in (0x03, 0x0E):  # music / music params: kind only
            return ParsedColorModeResponse(mode=ParsedMode.MUSIC, raw_mode=submode)
        if submode == 0x0A:  # new DIY: code layout unexcerpted
            return ParsedColorModeResponse(mode=ParsedMode.DIY, raw_mode=submode)
        if submode == 0x0D:  # static: [0D, RGB, kelvin BE, companion]
            kelvin = int(generated.kelvin or 0)
            if kelvin:
                if not profile.min_color_temp_kelvin <= kelvin <= profile.max_color_temp_kelvin:
                    raise ValueError("static Kelvin outside profile range")
                return ParsedColorModeResponse(
                    mode=ParsedMode.COLOUR, color_temp_kelvin=kelvin, raw_mode=submode
                )
            return ParsedColorModeResponse(
                mode=ParsedMode.COLOUR, rgb_color=generated.rgb, raw_mode=submode
            )
        # Mode.parseSubMode fallthrough is SubModeColor, but its body
        # layout is unexcerpted: colour mode, no invented values.
        return ParsedColorModeResponse(mode=ParsedMode.COLOUR, raw_mode=submode)
    if isinstance(generated, H6181Status):
        # Pure-Python H6181 colour-mode reply (worker-a, 2026-12-13).
        # Layouts are h6181_protocol.parse_status_reply's; the raw mode
        # selector is carried as raw_mode (informational — the
        # coordinator compares colour-mode expectations with the detail
        # parse_color_mode returns: None, except DIY which carries the
        # code, as _h6181_expectations does).
        if generated.domain != "colour_mode":
            return ParsedColorModeResponse()
        mode = generated.colour_mode
        if mode == int(H6181ColourMode.scene):
            scene_code = int(generated.scene_id or 0)
            return ParsedColorModeResponse(
                mode=ParsedMode.SCENE,
                effect=scene_key_for_code(model, scene_code, profile=profile),
                scene_code=scene_code,
            )
        if mode == int(H6181ColourMode.diy):
            return ParsedColorModeResponse(mode=ParsedMode.DIY, diy_code=int(generated.diy_code or 0))
        if mode == int(H6181ColourMode.legacy_colour):
            # Mode 0x02 carries a temperature flag, not Kelvin.
            return ParsedColorModeResponse(
                mode=ParsedMode.COLOUR, rgb_color=generated.rgb, raw_mode=mode
            )
        if mode == int(H6181ColourMode.static_colour):
            if generated.kelvin:
                # Hippo static_readback_kelvin_suppresses_rgb: a
                # nonzero Kelvin suppresses the RGB companion.
                return ParsedColorModeResponse(
                    mode=ParsedMode.COLOUR,
                    color_temp_kelvin=int(generated.kelvin),
                    raw_mode=mode,
                )
            return ParsedColorModeResponse(
                mode=ParsedMode.COLOUR, rgb_color=generated.rgb, raw_mode=mode
            )
        if mode == int(H6181ColourMode.legacy_music):
            # Mode 0x03 carries no mode selector: music is active but
            # the mode is unknown, so music_mode stays None. The
            # coordinator records that as music off — a known readback
            # limitation (hippo music_readback_ambiguous, no repo field).
            return ParsedColorModeResponse(
                mode=ParsedMode.MUSIC,
                music_sensitivity=generated.music_sensitivity,
                music_color=generated.music_fixed_colour,
            )
        if mode in (int(H6181ColourMode.music), int(H6181ColourMode.modern_music)):
            code = (
                int(generated.music_mode)
                if generated.music_mode is not None
                else -1
            )
            slug = music_slug_for(model, code, profile=profile)
            if slug not in (profile.readback_music_modes or profile.music_modes):
                raise ValueError("music selector is unsupported for model")
            # 0x13 modern music carries a stored palette colour and an
            # observed style byte, neither interpreted as a fixed colour
            # or calm flag (no value table in the .ksy).
            return ParsedColorModeResponse(
                mode=ParsedMode.MUSIC,
                music_mode=slug,
                music_sensitivity=generated.music_sensitivity,
                music_color=generated.music_fixed_colour
                if mode == int(H6181ColourMode.music)
                else None,
            )
        return ParsedColorModeResponse()
    if isinstance(generated, SpeculativeStatus):
        if generated.domain != "colour_mode":
            return ParsedColorModeResponse()
        if generated.mode_name == "scene":
            scene_code = int(generated.scene_code or 0)
            return ParsedColorModeResponse(
                mode=ParsedMode.SCENE,
                effect=scene_key_for_code(model, scene_code, profile=profile),
                scene_code=scene_code)
        if generated.mode_name == "diy":
            return ParsedColorModeResponse(
                mode=ParsedMode.DIY, diy_code=int(generated.diy_code or 0))
        if generated.mode_name == "music":
            # Music writes are refused (companion upload unwired); a
            # device-side music mode is reported without inventing a
            # slug this profile does not offer.
            return ParsedColorModeResponse(
                mode=ParsedMode.MUSIC,
                music_sensitivity=generated.music_sensitivity)
        if generated.mode_name == "static":
            # Static replies carry flag + Kelvin only; rendered RGB
            # arrives via A5 segment pages, never from the flag byte.
            return ParsedColorModeResponse(
                mode=ParsedMode.COLOUR,
                color_temp_kelvin=generated.kelvin or None,
                raw_mode=generated.colour_mode)
        return ParsedColorModeResponse()
    if profile.status_grammar == "H6179":
        if not isinstance(generated, ParsedH6179Status) or generated.domain != "mode":
            return ParsedColorModeResponse()
        values = generated.values
        mode_name = values.get("mode")
        if mode_name == "static":
            kelvin = int(values["kelvin"])
            if kelvin:
                return ParsedColorModeResponse(
                    mode=ParsedMode.COLOUR,
                    color_temp_kelvin=kelvin,
                    raw_mode=int(values["raw_mode"]),
                )
            red, green, blue = values["rgb"]
            return ParsedColorModeResponse(
                mode=ParsedMode.COLOUR,
                rgb_color=(int(red), int(green), int(blue)),
                raw_mode=int(values["raw_mode"]),
            )
        if mode_name == "scene":
            scene_code = int(values["scene_code"])
            return ParsedColorModeResponse(
                mode=ParsedMode.SCENE,
                effect=scene_key_for_code(model, scene_code, profile=profile),
                scene_code=scene_code,
            )
        if mode_name == "diy":
            return ParsedColorModeResponse(mode=ParsedMode.DIY, diy_code=int(values["diy_code"]))
        if mode_name == "music":
            music_mode = values["music_mode"]
            if music_mode not in profile.music_modes:
                raise ValueError("music selector is unsupported for model")
            colour = values["colour"]
            music_color = None
            if colour is not None:
                red, green, blue = colour
                music_color = (int(red), int(green), int(blue))
            return ParsedColorModeResponse(
                mode=ParsedMode.MUSIC,
                music_mode=music_mode,
                music_sensitivity=int(values["sensitivity"]),
                music_color=music_color,
            )
        return ParsedColorModeResponse()

    body = generated.body
    mode_name = getattr(body.mode, "name", None)
    if mode_name == "legacy_static":
        mode_name = "static"
    if profile.bulk_status_grammar == "H60A" and mode_name == "music":
        return ParsedColorModeResponse(mode=ParsedMode.MUSIC)
    if mode_name == "video" and profile.video_grammar == "H66A0-video":
        detail = body.detail
        source = getattr(detail.source, "name", None)
        if source not in profile.video_modes:
            return ParsedColorModeResponse()
        parameters = video_parameters_from_detail(detail, profile.video_grammar)
        if detail.sound_effects not in (0, 1) or not 0 <= detail.softness <= 100:
            raise ValueError("invalid video sound effects or softness")
        return ParsedColorModeResponse(
            mode=ParsedMode.VIDEO,
            video_mode=source,
            video_parameters=parameters,
            video_saturation=int(detail.saturation)
            if profile.supports_video_saturation and profile.video_saturation_min <= detail.saturation <= 100
            else None,
            video_sound_effects=bool(detail.sound_effects) if profile.supports_video_sound_effects else None,
            video_sound_effects_softness=int(detail.softness) if profile.supports_video_sound_effects else None,
        )
    music_mode = None
    if mode_name == "music":
        detail = getattr(body, "detail", getattr(body, "mode_body", None))
        if detail is None:
            raise ValueError("Music status has no details")
        mode_id = getattr(detail, "mode", getattr(detail, "mode_id", -1))
        music_mode = getattr(mode_id, "name", None)
        if music_mode not in (profile.readback_music_modes or profile.music_modes):
            raise ValueError("music selector is unsupported for model")
        if profile.status_grammar == "H6046":
            music_values: dict[str, Any] = {}
            if detail.is_base:
                music_values["music_fixed_colour"] = bool(detail.has_fixed_colour)
                for bar in ("left", "right"):
                    rgb = getattr(detail, f"{bar}_colour")
                    music_values[f"music_{bar}_colour"] = (int(rgb.red) << 16) | (int(rgb.green) << 8) | int(rgb.blue)
                if detail.has_fixed_colour and music_values["music_left_colour"] == music_values["music_right_colour"]:
                    rgb = detail.left_colour
                    music_values["music_color"] = (int(rgb.red), int(rgb.green), int(rgb.blue))
            return ParsedColorModeResponse(
                mode=ParsedMode.MUSIC,
                music_mode=music_mode,
                music_sensitivity=int(detail.sensitivity),
                music_calm=bool(detail.is_calm) if music_mode == "rhythm" else None,
                music_color_present=bool(detail.is_base),
                **music_values,
            )
    if mode_name in {"static", "static_colour"}:
        detail = getattr(body, "mode_body", getattr(body, "detail", None))
        if detail is None:
            raise ValueError("Static status has no details")
        if profile.status_grammar == "H6046":
            left, right = int(detail.left_kelvin), int(detail.right_kelvin)
            if any(
                value and not profile.min_color_temp_kelvin <= value <= profile.max_color_temp_kelvin
                for value in (left, right)
            ):
                raise ValueError("Bar Kelvin outside profile range")
            return ParsedColorModeResponse(
                mode=ParsedMode.COLOUR,
                color_temp_kelvin=left if left == right and left else None,
                left_bar_kelvin=left,
                right_bar_kelvin=right,
            )
        rgb = getattr(detail, "rgb", None)
        raw_kelvin = getattr(detail, "kelvin", None) or None
        min_kelvin = profile.readback_min_color_temp_kelvin or profile.min_color_temp_kelvin
        if raw_kelvin is not None and not min_kelvin <= int(raw_kelvin) <= profile.max_color_temp_kelvin:
            raise ValueError("static Kelvin outside profile range")
        return ParsedColorModeResponse(
            mode=ParsedMode.COLOUR,
            rgb_color=(int(rgb.red), int(rgb.green), int(rgb.blue))
            if rgb is not None and not (profile.status_grammar in WHOLE_BULB_GRAMMARS and raw_kelvin is not None)
            else None,
            color_temp_kelvin=int(raw_kelvin) if raw_kelvin is not None else None,
            multi_effect_flag=getattr(detail, "sub", None),
        )
    if profile.status_grammar in PERCENT_BRIGHTNESS_STATUS_GRAMMARS or (
        mode_name == "video" and profile.video_grammar in VIDEO_GRAMMARS
    ):
        if mode_name == "video":
            if profile.video_grammar not in VIDEO_GRAMMARS:
                return ParsedColorModeResponse()
            detail = body.detail
            source_name = getattr(detail.source, "name", None)
            region_name = getattr(detail.region, "name", None)
            if source_name not in profile.video_modes or region_name not in {"part", "all"}:
                return ParsedColorModeResponse()
            return ParsedColorModeResponse(
                mode=ParsedMode.VIDEO,
                video_mode=source_name,
                video_full_screen=region_name == "all" if profile.supports_video_capture_region else None,
                # Keep sibling video observations when firmware reports an unqualified saturation.
                video_saturation=(
                    int(detail.saturation)
                    if profile.supports_video_saturation and profile.video_saturation_min <= detail.saturation <= 100
                    else None
                ),
                video_sound_effects=bool(detail.sound_effects) if profile.supports_video_sound_effects else None,
                video_sound_effects_softness=int(detail.softness) if profile.supports_video_sound_effects else None,
            )
        if mode_name == "music":
            detail = body.detail
            if not getattr(detail, "is_legacy", True):
                return ParsedColorModeResponse(
                    mode=ParsedMode.MUSIC,
                    music_mode=music_mode,
                    music_sensitivity=int(detail.sensitivity),
                    music_color_present=False,
                )
            fixed_colour = None
            if detail.has_fixed_colour:
                fixed_colour = (
                    int(detail.fixed_colour.red),
                    int(detail.fixed_colour.green),
                    int(detail.fixed_colour.blue),
                )
            return ParsedColorModeResponse(
                mode=ParsedMode.MUSIC,
                music_mode=music_mode,
                music_sensitivity=int(detail.sensitivity),
                music_calm=bool(detail.is_calm) if music_mode == "rhythm" else None,
                music_color=fixed_colour,
            )
        if mode_name == "scene":
            scene_code = int(body.detail.scene_id)
            return ParsedColorModeResponse(
                mode=ParsedMode.SCENE,
                effect=scene_key_for_code(model, scene_code, profile=profile),
                scene_code=scene_code,
            )
        if mode_name == "diy":
            return ParsedColorModeResponse(mode=ParsedMode.DIY, diy_code=int(body.detail.code))
        return ParsedColorModeResponse()

    if mode_name == "scene":
        detail = getattr(body, "mode_body", getattr(body, "detail", body))
        scene_code = int(detail.scene_id)
        return ParsedColorModeResponse(
            mode=ParsedMode.SCENE,
            effect=scene_key_for_code(model, scene_code, profile=profile),
            scene_code=scene_code,
        )
    if mode_name == "diy":
        detail = getattr(body, "mode_body", getattr(body, "detail", body))
        return ParsedColorModeResponse(mode=ParsedMode.DIY, diy_code=int(detail.code))
    if mode_name == "music":
        detail = body.mode_body
        if not getattr(detail, "is_legacy", True):
            return ParsedColorModeResponse(
                mode=ParsedMode.MUSIC,
                music_mode=music_mode,
                music_sensitivity=int(detail.sensitivity),
                music_color_present=False,
            )
        music_color = None
        if detail.has_fixed_colour:
            music_color = (int(detail.rgb.red), int(detail.rgb.green), int(detail.rgb.blue))
        return ParsedColorModeResponse(
            mode=ParsedMode.MUSIC,
            music_mode=music_mode,
            music_sensitivity=int(detail.sensitivity),
            music_calm=bool(detail.style) if music_mode == "rhythm" and hasattr(detail, "style") else None,
            music_color=music_color,
        )
    return ParsedColorModeResponse()
