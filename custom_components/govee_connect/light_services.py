"""Control helpers for the Govee BLE light."""

from collections.abc import Awaitable, Callable
from contextlib import AbstractContextManager
from typing import TYPE_CHECKING, Any

from homeassistant.components.light import ColorMode  # type: ignore[attr-defined]
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import service
from homeassistant.helpers.typing import VolDictType

from .const import DOMAIN
from .control_arbiter import ControlIntent, async_control_intent
from .coordinator import GoveeBLECoordinator
from .dreamview_services import async_register_dreamview_services
from .h6099_controls import (
    async_read_installation_controls,
    async_set_installation_direction,
    installation_direction_value,
)
from .light_commands import (
    build_segment_brightness,
    build_segment_color_temp,
    build_segment_paint,
    scale_segment_groups,
)
from .lan_h6022_protocol import H6022_MATRIX_LED_COUNT, H6022_MATRIX_MODES
from .native_profile_controls import apply_active_video_mode
from .schema_compat import vol

__all__ = ("apply_active_video_mode", "async_register_light_services")


def _segment(value: int | str) -> int:
    """Keep integer-string service inputs without truncating fractional indices."""
    try:
        if isinstance(value, str):
            value = int(value)
        if type(value) is not int or not 1 <= value <= 32:
            raise ValueError("segment indices must be integers from 1 to 32")
    except (TypeError, ValueError) as err:
        raise vol.Invalid(str(err)) from err
    return value


def _rgb_scale(value: int | str) -> int:
    """Accept whole percentages without treating boolean flags as numbers."""
    try:
        if isinstance(value, str):
            value = int(value)
        if type(value) is not int or not 0 <= value <= 100:
            raise ValueError("RGB scale must be an integer from 0 to 100")
    except (TypeError, ValueError) as err:
        raise vol.Invalid(str(err)) from err
    return value


_PERCENTAGE = vol.All(vol.Coerce(int), vol.Range(min=0, max=100))
_SEGMENTS = vol.All([_segment], vol.Length(min=1))
_RGB = vol.All(vol.ExactSequence((cv.byte, cv.byte, cv.byte)), vol.Coerce(tuple))
_PAINT_SEGMENTS_SCHEMA: VolDictType = {
    vol.Optional("rgb_scale", default=100): _rgb_scale,
    vol.Required("groups"): vol.All(
        [
            {
                vol.Required("segments"): _SEGMENTS,
                vol.Required("rgb_color"): _RGB,
            }
        ],
        vol.Length(min=1),
    ),
}
_SET_SEGMENT_COLOR_SCHEMA: VolDictType = {
    vol.Required("segments"): _SEGMENTS,
    vol.Required("color"): _RGB,
}
_SET_SEGMENT_BRIGHTNESS_SCHEMA: VolDictType = {
    vol.Required("segments"): _SEGMENTS,
    vol.Required("brightness"): _PERCENTAGE,
}
_SET_SEGMENT_COLOR_TEMP_SCHEMA: VolDictType = {
    vol.Required("segments"): _SEGMENTS,
    vol.Required("color_temp_kelvin"): vol.All(vol.NotIn([True, False]), vol.Any(str, int), cv.positive_int),
}


def _led_index(value: int | str) -> int:
    """H6022 matrix LED index 0..131 (132 LEDs, dvdavd const.py)."""
    try:
        if isinstance(value, str):
            value = int(value)
        if type(value) is not int or not 0 <= value < H6022_MATRIX_LED_COUNT:
            raise ValueError(
                f"LED indices must be integers from 0 to "
                f"{H6022_MATRIX_LED_COUNT - 1}")
    except (TypeError, ValueError) as err:
        raise vol.Invalid(str(err)) from err
    return value


def _byte_value(name: str, maximum: int = 0xFF):
    def _validate(value: int | str) -> int:
        try:
            if isinstance(value, str):
                value = int(value)
            if type(value) is not int or not 0 <= value <= maximum:
                raise ValueError(f"{name} must be an integer in 0..{maximum}")
        except (TypeError, ValueError) as err:
            raise vol.Invalid(str(err)) from err
        return value

    return _validate


_MATRIX_GROUP = {
    vol.Required("leds"): vol.All([_led_index], vol.Length(min=1)),
    vol.Required("rgb_color"): _RGB,
}
_MATRIX_MODE = vol.In(sorted(H6022_MATRIX_MODES))
_H6022_MATRIX_SCHEMA: VolDictType = {
    vol.Required("groups"): vol.All([_MATRIX_GROUP], vol.Length(min=1)),
    vol.Optional("level", default=100): _byte_value("level", 100),
    vol.Optional("mode", default="twinkle"): _MATRIX_MODE,
    vol.Optional("rate", default=0x50): _byte_value("rate"),
    vol.Optional("background", default=(0, 0, 0)): _RGB,
    vol.Optional("bg_brightness", default=0): _byte_value("bg_brightness", 100),
}
_H6022_MATRIX_MULTI_SCHEMA: VolDictType = {
    vol.Required("blocks"): vol.All(
        [
            {
                vol.Required("groups"): vol.All(
                    [_MATRIX_GROUP], vol.Length(min=1)),
                vol.Optional("level", default=100): _byte_value("level", 100),
                vol.Optional("mode", default="twinkle"): _MATRIX_MODE,
                vol.Optional("rate", default=0x50): _byte_value("rate"),
            }
        ],
        vol.Length(min=1),
    ),
    vol.Optional("background", default=(0, 0, 0)): _RGB,
    vol.Optional("bg_brightness", default=0): _byte_value("bg_brightness", 100),
}


def async_register_light_services(hass: HomeAssistant) -> None:
    """Register light entity services before config entries are loaded."""
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        "set_installation_direction",
        entity_domain=Platform.LIGHT,
        func=async_set_installation_direction,
        schema={vol.Required("value"): installation_direction_value},
    )
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        "read_installation_controls",
        entity_domain=Platform.LIGHT,
        func=async_read_installation_controls,
        schema={},
        supports_response=SupportsResponse.ONLY,
    )
    async_register_dreamview_services(hass)
    # H6022 LAN matrix scenes: registered for every light entity so
    # a wrong target refuses with the SKU/transport reason instead
    # of silently doing nothing; only the LAN H6022 entity sends.
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        "set_h6022_matrix_scene",
        entity_domain=Platform.LIGHT,
        func="async_set_h6022_matrix_scene",
        schema=_H6022_MATRIX_SCHEMA,
    )
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        "set_h6022_matrix_scene_multi",
        entity_domain=Platform.LIGHT,
        func="async_set_h6022_matrix_scene_multi",
        schema=_H6022_MATRIX_MULTI_SCHEMA,
    )
    for name, schema, method in (
        ("swap_light_bars", {}, "async_swap_light_bars"),
        ("paint_segments", _PAINT_SEGMENTS_SCHEMA, "async_paint_segments"),
        ("set_segment_color", _SET_SEGMENT_COLOR_SCHEMA, "async_set_segment_color"),
        ("set_segment_color_temp", _SET_SEGMENT_COLOR_TEMP_SCHEMA, "async_set_segment_color_temp"),
        (
            "set_segment_brightness",
            _SET_SEGMENT_BRIGHTNESS_SCHEMA,
            "async_set_segment_brightness",
        ),
    ):
        service.async_register_platform_entity_service(
            hass,
            DOMAIN,
            name,
            entity_domain=Platform.LIGHT,
            func=method,
            schema=schema,
        )


class _GoveeLightOwner:
    """Typed surface the service mixin relies on from ``GoveeBLELight``."""

    coordinator: GoveeBLECoordinator
    _attr_color_mode: ColorMode | None

    if TYPE_CHECKING:

        def _rollback(self) -> AbstractContextManager[None]: ...

        async def _refresh_with_retry(
            self,
            *,
            expected_on: bool | None = None,
            expected_brightness: int | None = None,
            expected_video_mode: str | None = None,
            expected_video_full_screen: bool | None = None,
            expected_video_saturation: int | None = None,
            expected_video_sound_effects: bool | None = None,
            expected_video_sound_effects_softness: int | None = None,
            retry_command: Callable[[], Awaitable[None]] | None = None,
        ) -> None: ...

        def _notify_state_changed(self) -> None: ...

        async def _async_supersede_preview(self) -> None: ...

        def _require_support(self, service: str, *, supported: bool) -> None: ...


class _GoveeLightServicesMixin(_GoveeLightOwner):
    """Entity-service methods for the Govee BLE light."""

    async def async_set_h6022_matrix_scene(self, **kwargs: Any) -> None:
        raise ServiceValidationError(
            "H6022 matrix scenes are evidenced over LAN only; "
            "this Bluetooth light cannot send them, nothing was sent")

    async def async_set_h6022_matrix_scene_multi(self, **kwargs: Any) -> None:
        raise ServiceValidationError(
            "H6022 matrix scenes are evidenced over LAN only; "
            "this Bluetooth light cannot send them, nothing was sent")

    async def async_swap_light_bars(self) -> None:
        self.coordinator._enforce_not_cloud_only("local Bluetooth swap light bars")
        from .generated_protocol_adapter import build_swap_bars

        self._require_support("swap_light_bars", supported=self.coordinator.profile.setting_grammar == "H6046")
        try:
            build_swap_bars(self.coordinator.profile)
            await self._async_supersede_preview()
            await self.coordinator.async_swap_bars()
        except HomeAssistantError:
            raise
        except Exception as error:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_command_failed") from error
        self._notify_state_changed()

    async def async_paint_segments(self, groups: list[dict[str, Any]], rgb_scale: int = 100) -> None:
        self.coordinator._enforce_not_cloud_only("local Bluetooth segment colour")
        self._require_support(
            "paint_segments",
            supported=self.coordinator.profile.supports_segments and self.coordinator.profile.supports_rgb,
        )
        try:
            resolved = scale_segment_groups(((group["segments"], group["rgb_color"]) for group in groups), rgb_scale)
            # Preflight serialization before disturbing an active preview or claiming user control.
            build_segment_paint(resolved, self.coordinator.model, profile=self.coordinator.profile)
            async with self.coordinator.async_mask_transaction():
                await self._async_supersede_preview()
                async with async_control_intent(self.coordinator, ControlIntent.USER):
                    await self.coordinator.async_paint_segments(resolved)
        except (KeyError, TypeError, ValueError) as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_segments",
            ) from err
        except HomeAssistantError:
            raise
        except Exception as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed",
            ) from err

    async def async_set_segment_color(self, segments: list[int], color: tuple[int, int, int]) -> None:
        group: dict[str, Any] = {"segments": segments, "rgb_color": color}
        await self.async_paint_segments([group])

    async def async_set_segment_color_temp(self, segments: list[int], color_temp_kelvin: int) -> None:
        self.coordinator._enforce_not_cloud_only(
            "local Bluetooth segment colour temperature"
        )
        async with self.coordinator.async_mask_transaction():
            await self._async_set_segment_color_temp(segments, color_temp_kelvin)

    async def _async_set_segment_color_temp(self, segments: list[int], color_temp_kelvin: int) -> None:
        """Verify settled rendering without claiming per-segment Kelvin readback."""
        c = self.coordinator
        self._require_support(
            "set_segment_color_temp",
            supported=(
                c.profile.supports_segments
                and c.profile.supports_color_temperature
                and c.profile.supports_segment_color_temperature
            ),
        )
        try:
            segments = list(segments)
            packet = build_segment_color_temp(segments, color_temp_kelvin, c.model, profile=c.profile)
            await self._async_supersede_preview()
            async with async_control_intent(c, ControlIntent.USER):
                try:
                    await c.async_set_segment_kelvin(packet, requested_kelvin=color_temp_kelvin)
                finally:
                    self._notify_state_changed()
        except (TypeError, ValueError) as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_segments",
            ) from err
        except HomeAssistantError:
            raise
        except Exception as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed",
            ) from err

    async def async_set_segment_brightness(self, segments: list[int], brightness: int) -> None:
        self.coordinator._enforce_not_cloud_only("local Bluetooth segment brightness")
        async with self.coordinator.async_mask_transaction():
            await self._async_set_segment_brightness(segments, brightness)

    async def _async_set_segment_brightness(self, segments: list[int], brightness: int) -> None:
        self._require_support(
            "set_segment_brightness",
            supported=(
                self.coordinator.profile.supports_segments and self.coordinator.profile.supports_segment_brightness
            ),
        )
        try:
            segments = list(segments)
            build_segment_brightness(segments, brightness, self.coordinator.model, profile=self.coordinator.profile)
            await self._async_supersede_preview()
            async with async_control_intent(self.coordinator, ControlIntent.USER):
                await self.coordinator.async_set_segment_brightness(segments, brightness)
                self._notify_state_changed()
        except (TypeError, ValueError) as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_segments",
            ) from err
        except HomeAssistantError:
            raise
        except Exception as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed",
            ) from err
