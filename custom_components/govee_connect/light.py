"""Light entity for HA Govee LED BLE."""

# fmt: off
import logging
from collections.abc import Awaitable, Callable, Generator, Mapping
from contextlib import contextmanager
from copy import copy
from dataclasses import dataclass
from functools import partial
from typing import Any
from uuid import UUID, uuid4

from homeassistant.components.light import (  # type: ignore[attr-defined]
    ATTR_BRIGHTNESS,
    ATTR_COLOR_MODE,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_EFFECT,
    ATTR_FLASH,
    ATTR_RGB_COLOR,
    ATTR_TRANSITION,
    EFFECT_OFF,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import ExtraStoredData, RestoreEntity
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    EFFECT_CATEGORIES,
    EFFECT_CATEGORY_REACTIVE,
    EFFECT_CATEGORY_SCENES,
    EFFECT_CATEGORY_VIDEO,
    EFFECT_FAMILY_MUSIC,
    EFFECT_FAMILY_SCENES,
    EFFECT_FAMILY_VIDEO,
    ModelProfile,
    ReadDomain,
    effect_category_for_content_kind,
    supported_effect_categories,
)
from .control_arbiter import ControlIntent, async_control_intent
from .coordinator import GoveeBLECoordinator
from .coordinator_status import ParsedMode
from .effect_backend import EffectBackend
from .effect_compiler import (
    CompiledMusicProfile,
    CompiledVideoProfile,
    compile_application,
    resolve_diy_code,
    validate_compiled_geometry,
)
from .effect_contracts import CapabilityWorkflow, require_effect_route
from .effect_deployments import DeploymentRecord
from .effect_diagnostics import DiagnosticOutcome, DiagnosticStage
from .effect_domain import EffectValidationError, LibraryItem, effect_content_to_dict
from .effect_names import is_effect_off
from .effect_runtime import (
    active_workspace_matches,
    async_apply_compiled_profile,
    observable_signatures_for_coordinator,
)
from .effect_scenes import scene_default_for
from .effect_selector import (
    EffectSelectorEntry,
    compatible_saved_effects,
    effect_selector_entries,
    normalise_effect_name,
    resolve_effect_selector,
)
from .effect_setup import get_effect_backend
from .effect_storage import (
    EffectNotFoundError,
    EffectVersionConflictError,
    LibrarySnapshot,
)
from .appliance_entity import GoveeApplianceEntity
from .entity import GoveeBLEEntity
from .generated_protocol_adapter import build_brightness, build_power, require_profile_packet
from .light_commands import build_color_rgb, build_color_temp, kelvin_companion_rgb, normalize_kelvin
from .light_services import (
    _GoveeLightServicesMixin,
)
from .music_commands import prepare_music_request
from .music_protocol import music_code_for
from .music_semantics import music_variant
from .native_profile_controls import _send_video_setting, async_require_video_controls, prepare_video_mode
from .native_profile_controls import apply_active_video_mode as apply_active_video_mode
from .native_scenes import build_native_scene_packets
from .routing import (
    CommandKind,
    CommandOutcome,
    DeviceIdentity,
    Operation,
    PreSendError,
    local_identity,
    Route,
    RouteCommandError,
    RoutedCommand,
    routed_commands_match,
)
from .unified_routing import (
    LIGHT_MODE_INSTANCE,
    async_dispatch_local,
    effect_value_mode,
    get_registry,
    local_adapter,
    note_direct_light_mode,
    peek_registry,
    projected_state,
    subscribe_state,
)
from .scenes import MODEL_SCENES
from .video_applicability import (
    CameraUnavailableError,
    requested_video_controls,
    require_video_controls,
    require_video_mode,
    validate_video_request,
    video_mode_controls,
)

# fmt: on

PARALLEL_UPDATES = 1

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class _StaticColorRestoreData(ExtraStoredData):
    color_mode: ColorMode
    rgb_color: tuple[int, int, int] | None = None
    color_temp_kelvin: int | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            ATTR_COLOR_MODE: self.color_mode.value,
            ATTR_RGB_COLOR: list(self.rgb_color) if self.rgb_color is not None else None,
            ATTR_COLOR_TEMP_KELVIN: self.color_temp_kelvin,
        }


def _coerce_rgb(raw: Any) -> tuple[int, int, int] | None:
    if not isinstance(raw, list | tuple) or len(raw) != 3:
        return None
    try:
        red, green, blue = (int(channel) for channel in raw)
    except (TypeError, ValueError):
        return None
    return (
        max(0, min(255, red)),
        max(0, min(255, green)),
        max(0, min(255, blue)),
    )


def _coerce_static_color(
    attributes: Mapping[str, Any],
    profile: ModelProfile,
) -> _StaticColorRestoreData | None:
    raw_mode = attributes.get(ATTR_COLOR_MODE)
    if isinstance(raw_mode, ColorMode):
        restored_mode = raw_mode
    elif isinstance(raw_mode, str):
        try:
            restored_mode = ColorMode(raw_mode)
        except ValueError:
            return None
    else:
        return None
    if restored_mode is ColorMode.RGB:
        if not profile.supports_rgb or (restored_rgb := _coerce_rgb(attributes.get(ATTR_RGB_COLOR))) is None:
            return None
        return _StaticColorRestoreData(restored_mode, rgb_color=restored_rgb)
    if restored_mode is not ColorMode.COLOR_TEMP or not profile.supports_color_temperature:
        return None
    try:
        restored_kelvin = int(attributes[ATTR_COLOR_TEMP_KELVIN])
    except (KeyError, TypeError, ValueError):
        return None
    return _StaticColorRestoreData(
        restored_mode,
        color_temp_kelvin=max(
            profile.min_color_temp_kelvin,
            min(profile.max_color_temp_kelvin, restored_kelvin),
        ),
    )


def _coerce_segment_colors(raw: Any, count: int) -> list[tuple[int, int, int]] | None:
    """Validate a restored ``segment_colors`` attribute into RGB tuples, or None if malformed."""
    if not isinstance(raw, list) or len(raw) != count:
        return None
    colors: list[tuple[int, int, int]] = []
    for item in raw:
        if not isinstance(item, list | tuple) or len(item) != 3:
            return None
        try:
            r, g, b = int(item[0]), int(item[1]), int(item[2])
        except (TypeError, ValueError):
            return None
        colors.append((max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))))
    return colors


def _coerce_segment_brightness(raw: Any, count: int) -> list[int] | None:
    if not isinstance(raw, list | tuple) or len(raw) != count:
        return None
    values: list[int] = []
    for value in raw:
        if not isinstance(value, int) or isinstance(value, bool):
            return None
        values.append(max(0, min(100, value)))
    return values


_STATE_FIELDS = (
    "is_on brightness_pct rgb_color color_temp_kelvin effect video_saturation "
    "rgb_color_source color_temp_kelvin_source "
    "segment_colors video_full_screen video_sound_effects video_sound_effects_softness "
    "white_brightness music_sensitivity "
    "_music_calm music_color diy_code music_mode video_mode"
    " color_mode _scene_code segment_brightness segment_state_source segment_state_observed_at"
    " _segment_groups_observed _segment_query_colors _segment_query_brightness"
).split()



def _light_command(power: bool, kwargs: Mapping[str, Any]) -> RoutedCommand:
    """Normalize HA light-service semantics before routing (T4/H3).

    - Brightness 0 is off, never power-on at 1%: the command
      becomes a turn-off (colour/effect/brightness payload dropped,
      transition kept so a fade-to-off still fades).
    - Turn-off ignores colour/brightness/effect extras instead of
      erroring: off wins, and no expectation is recorded for fields
      nobody will apply.
    - RGB + Kelvin together resolves deterministically to Kelvin
      (the final state the BLE executor would reach applying RGB
      then Kelvin), instead of every adapter rejecting the command.
    - Transition/flash are carried on the command so adapters that
      cannot honour them reject it in their supports predicate
      rather than silently dropping the requested behaviour.
    """
    transition = kwargs.get(ATTR_TRANSITION)
    flash = kwargs.get(ATTR_FLASH)
    raw_brightness = kwargs.get(ATTR_BRIGHTNESS)
    if power and raw_brightness is not None and int(raw_brightness) <= 0:
        power = False
        flash = None
    brightness_pct = None
    if power and raw_brightness is not None:
        brightness_pct = max(1, min(100, round(raw_brightness * 100 / 255)))
    rgb = tuple(kwargs[ATTR_RGB_COLOR]) if ATTR_RGB_COLOR in kwargs else None
    kelvin = (
        int(kwargs[ATTR_COLOR_TEMP_KELVIN])
        if ATTR_COLOR_TEMP_KELVIN in kwargs
        else None
    )
    if rgb is not None and kelvin is not None:
        rgb = None  # Kelvin wins (see docstring)
    effect = str(kwargs[ATTR_EFFECT]) if ATTR_EFFECT in kwargs else None
    confirmed: dict[str, Any] = {"powerSwitch": 1 if power else 0}
    if power:
        if brightness_pct is not None:
            confirmed["brightness"] = brightness_pct
        if rgb is not None:
            confirmed["colorRgb"] = (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]
        if kelvin is not None:
            confirmed["colorTemperatureK"] = kelvin
    return RoutedCommand(
        operation=Operation(
            "light_turn_on" if power else "light_turn_off", CommandKind.ABSOLUTE
        ),
        power=power,
        brightness_pct=brightness_pct if power else None,
        rgb=rgb if power else None,
        kelvin=kelvin if power else None,
        effect=effect if power else None,
        transition=float(transition) if transition is not None else None,
        flash=str(flash) if flash is not None else None,
        confirmed_state=confirmed,
    )

def _whole_light_command_supported(
    command: RoutedCommand,
    *,
    modes: Any,
    effect_supported: Callable[[str], bool],
    kelvin_range: tuple[Any, Any] = (None, None),
    allow_transition: bool = False,
) -> bool:
    """Whitelist contract for the generic whole-light adapters (S1).

    The LAN and Bluetooth light executors implement exactly one
    grammar: ``light_turn_on`` / ``light_turn_off`` (absolute) with
    whole-device power and, on turn-on only, brightness, RGB *or*
    Kelvin, and/or an effect this transport actually offers.  Every
    other semantic operation, every capability-instance command
    (sub-light, boolean control, appliance/plug/number/select/cloud
    instance, unknown instance), and every payload field the
    executor would silently ignore is rejected here, before any
    write, so the router can offer the command to the adapter that
    really implements it -- or fail with zero writes -- instead of
    sending a whole-light power-on and recording the requested
    instance as sent.  ``confirmed_state`` is likewise limited to
    entries that exactly restate a payload field being sent; an
    extra entry would otherwise become a state expectation for an
    operation nobody performed.
    """
    operation = command.operation
    if operation.kind is not CommandKind.ABSOLUTE:
        return False
    if operation.name == "light_turn_on":
        if command.power is not True:
            return False
    elif operation.name == "light_turn_off":
        if command.power is not False:
            return False
        if (
            command.brightness_pct is not None
            or command.rgb is not None
            or command.kelvin is not None
            or command.effect is not None
        ):
            # The turn-off executors send power-off only; extra
            # fields would be ignored, not applied.
            return False
    else:
        return False
    if command.instance is not None or command.value is not None:
        return False
    if getattr(command, "flash", None) is not None:
        # No whole-light executor implements flash; reject rather
        # than silently dropping it (T4).
        return False
    if getattr(command, "transition", None) is not None and not allow_transition:
        return False
    if command.rgb is not None and command.kelvin is not None:
        # Both executors apply RGB *elif* Kelvin.
        return False
    supported_modes = set(modes or ())
    if command.brightness_pct is not None:
        if (
            type(command.brightness_pct) is not int
            or not 1 <= command.brightness_pct <= 100
            or not supported_modes.intersection(
                {ColorMode.BRIGHTNESS, ColorMode.RGB, ColorMode.COLOR_TEMP}
            )
        ):
            return False
    if command.rgb is not None:
        if ColorMode.RGB not in supported_modes:
            return False
        if (
            not isinstance(command.rgb, tuple | list)
            or len(command.rgb) != 3
            or any(
                type(channel) is not int or not 0 <= channel <= 255
                for channel in command.rgb
            )
        ):
            return False
    if command.kelvin is not None:
        if ColorMode.COLOR_TEMP not in supported_modes:
            return False
        if type(command.kelvin) is not int or command.kelvin <= 0:
            return False
        minimum, maximum = kelvin_range
        if type(minimum) is int and command.kelvin < minimum:
            return False
        if type(maximum) is int and command.kelvin > maximum:
            return False
    if command.effect is not None:
        if (
            not isinstance(command.effect, str)
            or not command.effect.strip()
            or not effect_supported(command.effect)
        ):
            return False
    expected: dict[str, Any] = {
        "powerSwitch": 1 if command.power else 0,
    }
    if command.brightness_pct is not None:
        expected["brightness"] = command.brightness_pct
    if command.rgb is not None:
        red, green, blue = command.rgb
        expected["colorRgb"] = (red << 16) | (green << 8) | blue
    if command.kelvin is not None:
        expected["colorTemperatureK"] = command.kelvin
    confirmed = command.confirmed_state or {}
    if not isinstance(confirmed, Mapping):
        return False
    return all(
        instance in expected and expected[instance] == value
        for instance, value in confirmed.items()
    )


def _require_whole_light_command(
    command: RoutedCommand, supports: Callable[[RoutedCommand], bool]
) -> None:
    """Refuse an unsupported routed command before any write (S1).

    Defence in depth behind the supports predicate: a caller-created
    or registry-stored adapter whose executor is invoked directly,
    or whose capability changed between selection and execution,
    must fail as definitely-not-sent (zero writes, no expectation
    recorded, another adapter may still serve the command) rather
    than fall through to a generic whole-light turn-on.
    """
    try:
        supported = bool(supports(command))
    except Exception:  # noqa: BLE001 - a broken probe means unsupported
        _LOGGER.debug(
            "Whole-light supports probe failed for %r",
            getattr(command.operation, "name", command.operation),
            exc_info=True,
        )
        supported = False
    if not supported:
        raise RouteCommandError(
            CommandOutcome.DEFINITELY_NOT_SENT,
            "Whole-light adapter does not implement operation "
            f"{getattr(command.operation, 'name', command.operation)!r}"
            + (
                f" for instance {command.instance!r}"
                if command.instance is not None
                else ""
            ),
        )


def _projection_color_mode(
    projection: Mapping[str, Any] | None, supported: Any
) -> ColorMode | None:
    """Colour mode from projected colour-domain intent/freshness.

    Explicit active colour-domain intent (U2, resolved in the
    projection with provenance) wins over field freshness: a cloud
    poll re-reports the inactive colour field's retained value, and
    that must not flip the retained merged entity's mode.  Freshness
    remains the fallback when no intent is projected.
    """
    if not projection:
        return None
    domain = projection.get("color_domain")
    if (
        domain == "color_temp"
        and projection.get("kelvin") is not None
        and ColorMode.COLOR_TEMP in supported
    ):
        return ColorMode.COLOR_TEMP
    if (
        domain == "rgb"
        and projection.get("rgb") is not None
        and ColorMode.RGB in supported
    ):
        return ColorMode.RGB
    provenance = projection.get("provenance") or {}
    rgb_at = (provenance.get("colorRgb") or {}).get("observed_at")
    kelvin_at = (provenance.get("colorTemperatureK") or {}).get("observed_at")
    if (
        projection.get("kelvin") is not None
        and ColorMode.COLOR_TEMP in supported
        and (rgb_at is None or (kelvin_at is not None and kelvin_at >= rgb_at))
    ):
        return ColorMode.COLOR_TEMP
    if projection.get("rgb") is not None and ColorMode.RGB in supported:
        return ColorMode.RGB
    return None


def _merged_light_mode(
    hass: Any, identity: DeviceIdentity, projection: Mapping[str, Any] | None
) -> str | None:
    """Projected scene/static mode, only for a verified merge (V1).

    Without a merged cloud device the retained local entity is
    the sole truth and a stale projection must not suppress its
    effect; with one, an accepted static command (either route)
    supersedes the historical scene presentation.
    """
    if not projection:
        return None
    registry = peek_registry(hass)
    if registry is None or registry.merged_cloud_for_local(identity) is None:
        return None
    mode = projection.get("light_mode")
    return mode if mode in ("scene", "static") else None


def _projection_mode_expectation(projection: Mapping[str, Any] | None) -> bool:
    if not projection:
        return False
    entry = (projection.get("provenance") or {}).get(LIGHT_MODE_INSTANCE) or {}
    return bool(entry.get("expectation"))


def _subscribe_projection(entity: Any, identity: DeviceIdentity) -> None:
    """Subscribe a retained entity to projection changes (R2)."""
    hass = getattr(entity, "hass", None)
    if hass is None:
        return

    def _changed() -> None:
        write = getattr(entity, "async_write_ha_state", None)
        if write is not None:
            write()

    unsubscribe = subscribe_state(hass, identity, _changed)
    on_remove = getattr(entity, "async_on_remove", None)
    if on_remove is not None:
        on_remove(unsubscribe)


def _routed_lan_light_class() -> type:
    from .lan_light import GoveeLight

    class RoutedLANLight(GoveeLight):  # type: ignore[valid-type,misc]
        """LAN light whose commands route when merged/Cloud only.

        Unique ID and device info are inherited unchanged.  Without a
        merged cloud device, a second local path, or Cloud only, the
        existing LAN entity behaviour, including fades, runs
        untouched.  Routed commands use coordinator-level local calls
        so outcomes can be classified; fades/transitions are not
        applied on that path.  State reads the common projection
        (R2) so cloud commands/polls are visible here, and LAN
        reports (including delayed-verification reverts from the
        coordinator's ``_expect`` check) feed back into it.
        """

        def __init__(self, hub: Any, config_entry: Any) -> None:
            super().__init__(hub, config_entry)
            self._routing_identity = local_identity(
                config_entry.unique_id, config_entry.data
            ) or DeviceIdentity(
                source="lan", identifier=hub.unique_device_id
            )
            self._last_noted_local: dict[str, Any] = {}

        @property
        def _identity(self) -> DeviceIdentity:
            return self._routing_identity

        @property
        def _adapter_source_id(self) -> tuple[str, str]:
            return ("lan-light", self._identity.identifier)

        def _projection(self) -> Mapping[str, Any] | None:
            return projected_state(getattr(self, "hass", None), self._identity)

        @property
        def available(self) -> bool:
            if self._attr_available:
                return True
            registry = peek_registry(getattr(self, "hass", None))
            return bool(
                registry is not None
                and registry.cloud_route_usable(self._identity)
            )

        @property
        def is_on(self) -> bool | None:
            projection = self._projection()
            if projection is not None and "power" in projection:
                return projection["power"]
            return self._attr_is_on

        @property
        def brightness(self) -> int | None:
            projection = self._projection()
            if projection is not None and "brightness_pct" in projection:
                return round(projection["brightness_pct"] * 255 / 100)
            return self._attr_brightness

        @property
        def color_mode(self) -> ColorMode | None:
            mode = _projection_color_mode(
                self._projection(), self._attr_supported_color_modes or set()
            )
            return mode if mode is not None else super().color_mode

        @property
        def rgb_color(self) -> tuple[int, int, int] | None:
            projection = self._projection()
            if (
                projection is not None
                and projection.get("rgb") is not None
                and self.color_mode == ColorMode.RGB
            ):
                return projection["rgb"]
            return self._attr_rgb_color

        @property
        def color_temp_kelvin(self) -> int | None:
            projection = self._projection()
            if (
                projection is not None
                and projection.get("kelvin") is not None
                and self.color_mode == ColorMode.COLOR_TEMP
            ):
                return projection["kelvin"]
            return self._attr_color_temp_kelvin

        @property
        def assumed_state(self) -> bool:
            projection = self._projection()
            if _projection_mode_expectation(projection):
                return True
            if projection is not None and "power" in projection:
                entry = (projection.get("provenance") or {}).get(
                    "powerSwitch"
                ) or {}
                return bool(entry.get("expectation"))
            return False

        @property
        def effect(self) -> str | None:
            # V1: a merged static-mode expectation/report means
            # the historical scene is no longer active, whatever
            # the LAN coordinator last inferred; a merged scene
            # mode presents the projected scene only when this
            # entity actually offers that effect name.
            projection = self._projection()
            mode = _merged_light_mode(
                getattr(self, "hass", None), self._identity, projection
            )
            if mode == "static":
                return EFFECT_OFF if self._attr_effect_list else None
            if mode == "scene" and projection is not None:
                projected = projection.get("effect")
                if projected and projected in (self._attr_effect_list or []):
                    return projected
            return self._attr_effect

        async def async_added_to_hass(self) -> None:
            await super().async_added_to_hass()
            _subscribe_projection(self, self._identity)
            hass = getattr(self, "hass", None)
            if hass is not None:
                registry = get_registry(hass)
                adapter = local_adapter(
                    Route.LAN,
                    self._local_execute,
                    available=lambda: bool(self._coordinator.available),
                    supports=self._lan_supports,
                    source_id=self._adapter_source_id,
                )
                registry.register_local_adapter(self._identity, adapter)
                self.async_on_remove(
                    lambda: registry.unregister_local_adapter(
                        self._identity, adapter
                    )
                )
            self._note_local_report()

        def _handle_coordinator_update(self) -> None:
            super()._handle_coordinator_update()
            self._note_local_report()

        def _note_local_report(self) -> None:
            hub = self._coordinator
            registry = peek_registry(getattr(self, "hass", None))
            if registry is None:
                return
            # Freshness evidence stamped by the LAN coordinator at
            # devStatus decode (S3): generation/stream/receipt and
            # the causality token captured before the status query.
            # No generation means no genuine report yet -- cached or
            # optimistic coordinator state is never fed as fresh.
            # An unchanged fresh report therefore reconciles a
            # cross-route expectation immediately, while a cached
            # snapshot re-emission (same generation) does not.
            generation = getattr(hub, "report_generation", 0) or 0
            if not generation:
                return
            values = getattr(hub, "report_values", None)
            if not values:
                values = {"powerSwitch": 1 if hub.is_on else 0}
                if getattr(hub, "brightness_raw", None):
                    values["brightness"] = int(hub.brightness_raw)
                if getattr(hub, "color_temp_kelvin", None):
                    values["colorTemperatureK"] = int(hub.color_temp_kelvin)
                elif getattr(hub, "rgb_color", None) is not None:
                    red, green, blue = hub.rgb_color
                    values["colorRgb"] = (red << 16) | (green << 8) | blue
            registry.note_local_report(
                self._identity,
                dict(values),
                route=Route.LAN,
                last_noted=self._last_noted_local,
                report_generation=generation,
                report_stream=getattr(
                    hub, "report_stream_id", ("lan", self._identity.identifier)
                ),
                received_at=getattr(hub, "report_received_at", None),
                report_token=getattr(hub, "report_token", None),
            )

        def _lan_supports(self, command: RoutedCommand) -> bool:
            """Capability-qualify the LAN path per operation (R5/S1).

            Whole-light grammar only: instance commands (sub-light,
            boolean/appliance/plug/number/select, unknown) and
            effects the LAN hub does not offer are rejected, never
            turned into a whole-light power-on.
            """

            def _effect_supported(effect: str) -> bool:
                if is_effect_off(effect):
                    # Clear repaints the retained static RGB
                    # colour (see _local_execute); claim it only
                    # where that repaint is a real capability, in
                    # every accepted alias, as on Bluetooth.
                    return ColorMode.RGB in (
                        self._attr_supported_color_modes or set())
                effects = getattr(self._coordinator, "effect_list", None)
                return bool(effects) and effect in effects

            return _whole_light_command_supported(
                command,
                modes=self._attr_supported_color_modes or set(),
                effect_supported=_effect_supported,
                kelvin_range=(
                    getattr(self, "_attr_min_color_temp_kelvin", None),
                    getattr(self, "_attr_max_color_temp_kelvin", None),
                ),
                # The LAN executor honours transition via the
                # entity's software fade path (see _local_execute).
                allow_transition=True,
            )

        async def _local_execute(self, command: RoutedCommand) -> None:
            _require_whole_light_command(command, self._lan_supports)
            hub = self._coordinator
            if getattr(command, "transition", None) is not None:
                # Honour the requested fade through the LAN
                # entity's own transition path instead of dropping
                # it on the routed path (T4).
                kwargs: dict[str, Any] = {
                    ATTR_TRANSITION: command.transition
                }
                if command.power is False:
                    await GoveeLight.async_turn_off(self, **kwargs)
                    return
                if command.brightness_pct is not None:
                    kwargs[ATTR_BRIGHTNESS] = round(
                        command.brightness_pct * 255 / 100
                    )
                if command.rgb is not None:
                    kwargs[ATTR_RGB_COLOR] = command.rgb
                elif command.kelvin is not None:
                    kwargs[ATTR_COLOR_TEMP_KELVIN] = command.kelvin
                if command.effect is not None:
                    kwargs[ATTR_EFFECT] = command.effect
                await GoveeLight.async_turn_on(self, **kwargs)
                return
            if command.power is False:
                await hub.async_turn_off()
                return
            if command.effect is not None and is_effect_off(command.effect):
                # Clear/off: repaint the last solid colour so the
                # pattern is actually cleared, exactly as the
                # direct LAN path does.  The hub scene-apply path
                # has no off entry and must not receive the alias.
                if not hub.is_on:
                    await hub.async_turn_on()
                await self._async_commit_rgb(self._resume_target_rgb())
                self._attr_effect = EFFECT_OFF
            elif command.effect is not None:
                await hub.async_apply_effect(command.effect)
            elif not hub.is_on:
                await hub.async_turn_on()
            if command.brightness_pct is not None:
                await hub.async_set_brightness(
                    round(command.brightness_pct * 255 / 100)
                )
            if command.rgb is not None:
                await hub.async_set_rgb_color(*command.rgb)
            elif command.kelvin is not None:
                await hub.async_set_color_temp(command.kelvin)

        async def _dispatch(self, power: bool, kwargs: dict[str, Any]) -> bool:
            command = _light_command(power, kwargs)
            adapter = local_adapter(
                Route.LAN,
                self._local_execute,
                available=lambda: bool(self._coordinator.available),
                supports=self._lan_supports,
                source_id=self._adapter_source_id,
            )
            try:
                routed = await async_dispatch_local(
                    getattr(self, "hass", None), self._identity, command, adapter
                )
            except RouteCommandError as err:
                raise HomeAssistantError(str(err)) from err
            if routed:
                # The projection expectation (unconfirmed) or confirmed
                # state now drives is_on/brightness/colour; no local
                # optimistic assignment is layered on top.
                self.async_write_ha_state()
            return routed

        async def async_turn_on(self, **kwargs: Any) -> None:
            if not await self._dispatch(True, kwargs):
                if kwargs.get(ATTR_FLASH) is not None:
                    raise HomeAssistantError(
                        "Flash is not supported by this light; "
                        "nothing was sent"
                    )
                await super().async_turn_on(**kwargs)
                # W1: direct LAN clear/static/scene still moves
                # the merged projection's active mode.
                note_direct_light_mode(
                    getattr(self, "hass", None), self._identity,
                    effect_value_mode(kwargs.get(ATTR_EFFECT))
                    if ATTR_EFFECT in kwargs else (
                        "static" if (
                            ATTR_RGB_COLOR in kwargs
                            or ATTR_COLOR_TEMP_KELVIN in kwargs
                        ) else None
                    ),
                    Route.LAN,
                )

        async def async_turn_off(self, **kwargs: Any) -> None:
            if not await self._dispatch(False, kwargs):
                if kwargs.get(ATTR_FLASH) is not None:
                    raise HomeAssistantError(
                        "Flash is not supported by this light; "
                        "nothing was sent"
                    )
                await super().async_turn_off(**kwargs)

    return RoutedLANLight


_RoutedLANLightClass: type | None = None


def _RoutedLANLight(hub: Any, config_entry: Any) -> Any:
    global _RoutedLANLightClass
    if _RoutedLANLightClass is None:
        _RoutedLANLightClass = _routed_lan_light_class()
    return _RoutedLANLightClass(hub, config_entry)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    from .cloud_coordinator import GoveeCloudCoordinator
    if isinstance(config_entry.runtime_data, GoveeCloudCoordinator):
        from .cloud_entities import async_setup_cloud_platform
        async_setup_cloud_platform("light", hass, config_entry, async_add_entities)
        return
    from .appliance_coordinator import GoveeApplianceCoordinator
    if isinstance(config_entry.runtime_data, GoveeApplianceCoordinator):
        # Only the H5089 night light is a light; every other
        # appliance/plug entry gets no light entity.
        if config_entry.runtime_data.model == "H5089":
            async_add_entities(
                [GoveePlugNightLightColour(config_entry.runtime_data)])
        else:
            async_add_entities([])
        return
    if "lan_ip" in config_entry.data:
        from .lan_light import GoveeSegmentLight

        hub = config_entry.runtime_data
        entities: list[Any] = [_RoutedLANLight(hub, config_entry)]
        entities.extend(
            GoveeSegmentLight(hub, index) for index in range(hub.segment_count)
        )
        async_add_entities(entities)
        return
    async_add_entities(
        [
            GoveeBLELight(
                config_entry.runtime_data,
                config_entry_id=config_entry.entry_id,
                effect_backend=get_effect_backend(hass),
            )
        ]
    )


class GoveePlugNightLightColour(GoveeApplianceEntity, LightEntity):
    """H5089 steady night-light RGB (LightRgbController route).

    On/off is the night-light switch state (``33 1B 01 01``);
    colour is the steady RGB frame ``3A 1B 05 0D RR GG BB 0000``
    with state taken only from the ``AA 1B 05`` readback.  The
    night-light value byte has no evidenced unit, so it stays on
    its number entity and is not presented as brightness.  No
    colour-temperature mode is exposed: the frame carries a
    big-endian Kelvin field, but no Kelvin range is evidenced.
    Experimental: app-traced, hardware-unproven.
    """

    _attr_name = "Night light colour"
    _attr_supported_color_modes = {ColorMode.RGB}
    _attr_color_mode = ColorMode.RGB

    def __init__(self, coordinator: Any) -> None:
        super().__init__(coordinator, suffix="plug_night_light_colour")

    @property
    def is_on(self) -> bool | None:
        state = (self.coordinator.data or {}).get("plug_night_light")
        return state.on if state is not None else None

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        colour = (self.coordinator.data or {}).get(
            "plug_night_light_colour")
        return colour.rgb if colour is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        colour = (self.coordinator.data or {}).get(
            "plug_night_light_colour")
        return {
            "experimental": True,
            "hardware_proven": False,
            "submode": colour.submode_name if colour else None,
            "kelvin_readback": colour.kelvin if colour else None,
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        rgb = kwargs.get(ATTR_RGB_COLOR)
        if rgb is not None:
            await self.coordinator.async_set_plug_night_light_colour(
                tuple(int(channel) for channel in rgb))
            if self.is_on is False:
                await self.coordinator.async_set_plug_night_light(True)
        else:
            await self.coordinator.async_set_plug_night_light(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_plug_night_light(False)


class GoveeBLELight(_GoveeLightServicesMixin, GoveeBLEEntity, RestoreEntity, LightEntity):
    _attr_name = None

    def __init__(
        self,
        coordinator: GoveeBLECoordinator,
        *,
        config_entry_id: str | None = None,
        effect_backend: EffectBackend | None = None,
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = coordinator.address.replace(":", "").lower()
        self._attr_device_info = coordinator.device_info
        supported_color_modes = self.supported_color_modes
        self._attr_color_mode = (
            ColorMode.RGB
            if ColorMode.RGB in supported_color_modes
            else ColorMode.COLOR_TEMP
            if ColorMode.COLOR_TEMP in supported_color_modes
            else ColorMode.ONOFF
        )
        self._config_entry_id = config_entry_id
        self._last_noted_local: dict[str, Any] = {}
        self._effect_backend = effect_backend
        self._library_snapshot = (
            effect_backend.application.library_snapshot() if effect_backend is not None else LibrarySnapshot(())
        )

    @contextmanager
    def _rollback(self) -> Generator[None]:
        snap = {f: copy(getattr(self.coordinator, f)) for f in _STATE_FIELDS}
        generation = self.coordinator._profile_generation
        revisions = dict(self.coordinator._field_revisions)
        segment_revision = self.coordinator._domain_revisions.get(ReadDomain.SEGMENTS, 0)
        static_attempts = self.coordinator._static_write_attempts
        mode_snap = self._attr_color_mode
        try:
            yield
        except Exception as err:
            mode_updated = self.coordinator._field_revisions.get("color_mode", 0) != revisions.get("color_mode", 0)
            colour_updated = any(
                self.coordinator._field_revisions.get(field, 0) != revisions.get(field, 0)
                for field in ("rgb_color", "color_temp_kelvin")
            )
            segments_updated = self.coordinator._field_revisions.get("segment_colors", 0) != revisions.get(
                "segment_colors", 0
            )
            segment_page_received = self.coordinator._domain_revisions.get(ReadDomain.SEGMENTS, 0) != segment_revision
            for f, v in snap.items():
                if self.coordinator._static_write_attempts != static_attempts and (
                    f.startswith(("segment_", "_segment_")) or f in {"rgb_color_source", "color_temp_kelvin_source"}
                ):
                    continue
                if self.coordinator._profile_generation != generation:
                    # A newly identified wire family invalidates the old control snapshot.
                    continue
                # Segment pages prove neither mode nor a failed command's optimistic state.
                if f.startswith("_segment_"):
                    if segment_page_received:
                        continue
                elif f.startswith("segment_"):
                    if segments_updated:
                        continue
                elif f not in {"is_on", "brightness_pct"} and mode_updated:
                    continue
                # Complete segment evidence can also clear Kelvin without its own revision.
                if (colour_updated or segments_updated) and f in {
                    "rgb_color",
                    "color_temp_kelvin",
                    "rgb_color_source",
                    "color_temp_kelvin_source",
                }:
                    continue
                field = "music_calm" if f == "_music_calm" else f
                if field in {"is_on", "brightness_pct", "music_calm"} and self.coordinator._field_revisions.get(
                    field, 0
                ) != revisions.get(field, 0):
                    continue
                setattr(self.coordinator, f, v)
            if not mode_updated:
                self._attr_color_mode = mode_snap
            if isinstance(err, (HomeAssistantError, RouteCommandError, PreSendError)):
                # Typed routing outcomes keep their classification:
                # wrapping a definitely-not-sent refusal (Cloud
                # only, pre-send transport failure) as a generic
                # HA error would make the router treat it as
                # uncertain -- no backup route, and a clear/static
                # expectation noted for a command never sent.
                raise
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=f"camera_{err.state}"
                if isinstance(err, CameraUnavailableError)
                else "device_command_failed",
            ) from err

    @property
    def _identity(self) -> DeviceIdentity:
        return DeviceIdentity(
            source="bluetooth", identifier=self.coordinator.address
        )

    @property
    def _adapter_source_id(self) -> tuple[str, str]:
        return ("ble-light", self.coordinator.address)

    def _hass(self) -> Any:
        return getattr(self, "hass", None) or getattr(
            self.coordinator, "hass", None
        )

    def _projection(self) -> Mapping[str, Any] | None:
        return projected_state(self._hass(), self._identity)

    @property
    def available(self) -> bool:
        if super().available:
            return True
        registry = peek_registry(self._hass())
        return bool(
            registry is not None and registry.cloud_route_usable(self._identity)
        )

    @property
    def is_on(self) -> bool | None:
        projection = self._projection()
        if projection is not None and "power" in projection:
            return projection["power"]
        return self.coordinator.is_on

    @property
    def supported_color_modes(self) -> set[ColorMode]:
        profile = self.coordinator.profile
        modes = set()
        if profile.supports_rgb:
            modes.add(ColorMode.RGB)
        if profile.supports_color_temperature:
            modes.add(ColorMode.COLOR_TEMP)
        return modes or {
            ColorMode.BRIGHTNESS
            if profile.can_read(ReadDomain.BRIGHTNESS) or "brightness" in (profile.command_operations or ())
            else ColorMode.ONOFF
        }

    @property
    def assumed_state(self) -> bool:
        projection = self._projection()
        if _projection_mode_expectation(projection):
            return True
        if projection is not None and "power" in projection:
            entry = (projection.get("provenance") or {}).get(
                "powerSwitch"
            ) or {}
            if entry.get("expectation"):
                # Shown from an unconfirmed command expectation, not
                # from a device report.
                return True
        if not self.coordinator.profile.can_read(ReadDomain.POWER):
            return True
        if self.coordinator.profile.status_grammar == "H613839":
            # Readback is wired but unproven on hardware: assumed
            # until a real power reply lands, then confirmed.
            revisions = getattr(self.coordinator, "_field_revisions", {}) or {}
            return not revisions.get("is_on")
        return False

    @property
    def brightness(self) -> int | None:
        if self.supported_color_modes == {ColorMode.ONOFF}:
            return None
        projection = self._projection()
        if projection is not None and "brightness_pct" in projection:
            return round(projection["brightness_pct"] * 255 / 100)
        if self.coordinator.brightness_pct is None:
            return None
        return round(self.coordinator.brightness_pct * 255 / 100)

    @property
    def color_mode(self) -> ColorMode | None:
        coordinator = self.coordinator
        if self.supported_color_modes == {ColorMode.ONOFF}:
            return ColorMode.ONOFF
        if self.supported_color_modes == {ColorMode.BRIGHTNESS}:
            return ColorMode.BRIGHTNESS
        projected_mode = _projection_color_mode(
            self._projection(), self.supported_color_modes
        )
        if projected_mode is not None:
            return projected_mode
        if coordinator.color_mode in (None, ParsedMode.COLOUR):
            if coordinator.color_temp_kelvin is not None and coordinator.color_temp_kelvin_source != "initial":
                return ColorMode.COLOR_TEMP
            if coordinator.rgb_color_source != "initial":
                return ColorMode.RGB
        return self._attr_color_mode if self._attr_color_mode in self.supported_color_modes else ColorMode.RGB

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        if self.color_mode != ColorMode.RGB:
            return None
        projection = self._projection()
        if projection is not None and projection.get("rgb") is not None:
            return projection["rgb"]
        return self.coordinator.rgb_color

    @property
    def min_color_temp_kelvin(self) -> int:
        return self.coordinator.profile.min_color_temp_kelvin

    @property
    def max_color_temp_kelvin(self) -> int:
        return self.coordinator.profile.max_color_temp_kelvin

    @property
    def color_temp_kelvin(self) -> int | None:
        if self.color_mode != ColorMode.COLOR_TEMP:
            return None
        projection = self._projection()
        if projection is not None and projection.get("kelvin") is not None:
            return projection["kelvin"]
        return self.coordinator.color_temp_kelvin

    @property
    def effect(self) -> str | None:
        active_workspace = self._matching_active_workspace()
        if active_workspace is not None:
            return "Custom"
        entries = self._selector_entries(active_custom=False)
        if active_saved := self._active_saved_effect():
            return next(
                (
                    entry.display_label
                    for entry in entries
                    if entry.source == "saved" and entry.item is not None and entry.item.id == active_saved.id
                ),
                EFFECT_OFF,
            )
        # V1: merged static mode supersedes the historical scene
        # presentation (local workspace/saved effects above are
        # separate local applications and keep priority); merged
        # scene mode presents the projected scene only when this
        # entity offers that exact effect name.
        projection = self._projection()
        mode = _merged_light_mode(self._hass(), self._identity, projection)
        if mode == "static":
            return EFFECT_OFF if self.effect_list else None
        active = next(
            (
                entry
                for entry in entries
                if (entry.source == "video" and entry.value == self.coordinator.video_mode)
                or (entry.source == "music" and entry.value == self.coordinator.music_mode)
                or (entry.source == "scene" and entry.value == self.coordinator.effect)
            ),
            None,
        )
        if active is not None:
            return active.display_label
        if mode == "scene" and projection is not None:
            projected = projection.get("effect")
            if projected and projected in self.effect_list:
                return projected
        return EFFECT_OFF if self.effect_list else None

    @property
    def supported_features(self) -> LightEntityFeature:
        return LightEntityFeature.EFFECT if self.effect_list else LightEntityFeature(0)

    @property
    def effect_list(self) -> list[str]:
        if not supported_effect_categories(self.coordinator.model, profile=self.coordinator.profile):
            return []
        active_custom = self._matching_active_workspace() is not None
        entries = self._selector_entries(active_custom=active_custom)
        if not entries and not active_custom and not self._effect_categories:
            return []
        custom = ["Custom"] if active_custom else []
        return [
            EFFECT_OFF,
            *custom,
            *(entry.display_label for entry in entries),
        ]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs: dict[str, Any] = {}
        if (scene_code := self.coordinator.unknown_scene_code) is not None:
            attrs["unknown_scene_code"] = scene_code
        if self.coordinator.profile.supports_segments:
            attrs["segment_colors"] = [list(color) for color in self.coordinator.segment_colors]
            attrs["segment_brightness"] = (
                list(self.coordinator.segment_brightness)
                if self.coordinator.profile.supports_segment_brightness or self.coordinator.segment_brightness_readable
                else None
            )
            attrs["segment_state_source"] = self.coordinator.segment_state_source
        return attrs

    @property
    def extra_restore_state_data(self) -> ExtraStoredData | None:
        if self.color_mode is ColorMode.COLOR_TEMP and self.coordinator.color_temp_kelvin is not None:
            return _StaticColorRestoreData(
                ColorMode.COLOR_TEMP,
                color_temp_kelvin=self.coordinator.color_temp_kelvin,
            )
        if self.color_mode is ColorMode.RGB:
            return _StaticColorRestoreData(ColorMode.RGB, rgb_color=self.coordinator.rgb_color)
        return None

    def _note_local_report(self) -> None:
        coordinator = self.coordinator
        registry = peek_registry(self._hass())
        if registry is None:
            return
        # Per-field freshness evidence from the BLE coordinator
        # (S3): each instance is noted under its own field revision
        # as report generation, with the coordinator's stream id,
        # the field's wall-clock receipt, the value exactly as
        # reported, and the causality token captured before the
        # status query that solicited it.  A field with no revision
        # was never reported -- initial/optimistic coordinator
        # state is not fed as fresh.  An unchanged fresh report
        # reconciles a cross-route expectation immediately; a
        # cached re-emission (same revision) does not.
        revisions = getattr(coordinator, "_field_revisions", None) or {}
        received_wall = getattr(coordinator, "_field_received_wall_at", None) or {}
        report_values = getattr(coordinator, "_field_report_values", None) or {}
        report_tokens = getattr(coordinator, "_field_report_tokens", None) or {}
        stream = getattr(
            coordinator,
            "report_stream_id",
            ("ble", getattr(coordinator, "address", "")),
        )

        def _note(instance: str, field: str, value: Any) -> None:
            generation = revisions.get(field, 0) or 0
            if not generation or value is None:
                return
            registry.note_local_report(
                self._identity,
                {instance: value},
                route=Route.BLUETOOTH,
                last_noted=self._last_noted_local,
                report_generation=generation,
                report_stream=stream,
                received_at=received_wall.get(field),
                report_token=report_tokens.get(field),
            )

        is_on = report_values.get("is_on", coordinator.is_on)
        if isinstance(is_on, bool):
            _note("powerSwitch", "is_on", 1 if is_on else 0)
        # V1: a genuinely reported scene name is scene-mode
        # evidence for the merged projection (change detection in
        # note_local_state decides; a re-report does not flip).
        reported_effect = report_values.get(
            "effect", getattr(coordinator, "effect", None))
        if isinstance(reported_effect, str) and reported_effect:
            _note("effect", "effect", reported_effect)
        brightness = report_values.get(
            "brightness_pct", getattr(coordinator, "brightness_pct", None)
        )
        if type(brightness) is int and 0 <= brightness <= 100:
            _note("brightness", "brightness_pct", brightness)
        kelvin = report_values.get(
            "color_temp_kelvin", coordinator.color_temp_kelvin
        )
        if (
            kelvin is not None
            and coordinator.color_temp_kelvin_source != "initial"
        ):
            _note("colorTemperatureK", "color_temp_kelvin", int(kelvin))
        elif coordinator.rgb_color_source != "initial":
            rgb = report_values.get("rgb_color", coordinator.rgb_color)
            if rgb is not None:
                red, green, blue = rgb
                _note(
                    "colorRgb",
                    "rgb_color",
                    (int(red) << 16) | (int(green) << 8) | int(blue),
                )

    @callback
    def _handle_coordinator_update(self) -> None:
        self._note_local_report()
        if self.coordinator.color_mode is ParsedMode.COLOUR:
            supported = self.supported_color_modes
            if self.coordinator.color_temp_kelvin is not None and ColorMode.COLOR_TEMP in supported:
                self._attr_color_mode = ColorMode.COLOR_TEMP
            elif ColorMode.RGB in supported:
                self._attr_color_mode = ColorMode.RGB
        super()._handle_coordinator_update()

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        _subscribe_projection(self, self._identity)
        hass = self._hass()
        if hass is not None:
            registry = get_registry(hass)
            adapter = local_adapter(
                Route.BLUETOOTH,
                self._execute_routed_command,
                available=lambda: bool(self.coordinator.available),
                supports=self._ble_supports,
                source_id=self._adapter_source_id,
            )
            registry.register_local_adapter(self._identity, adapter)
            self.async_on_remove(
                lambda: registry.unregister_local_adapter(
                    self._identity, adapter
                )
            )
        self._note_local_report()
        if self._effect_backend is not None:
            application = self._effect_backend.application
            self.async_on_remove(
                application.subscribe_library(
                    self._library_updated,
                )
            )
            self._library_updated(application.library_snapshot())
        await self._async_restore_static_color()
        await self._async_restore_segments()
        await self._async_restore_brightness()

    async def _async_restore_brightness(self) -> None:
        coordinator = self.coordinator
        if (
            coordinator.profile.can_read(ReadDomain.BRIGHTNESS)
            or "brightness" not in (coordinator.profile.command_operations or ())
            or coordinator.control_write_attempts
        ):
            return
        if (last_state := await self.async_get_last_state()) is None or coordinator.control_write_attempts:
            return
        value = last_state.attributes.get(ATTR_BRIGHTNESS)
        if type(value) is int and 0 <= value <= 255:
            coordinator.brightness_pct = round(value * 100 / 255)

    def _library_updated(self, snapshot: LibrarySnapshot) -> None:
        self._library_snapshot = snapshot
        self.async_write_ha_state()

    def _active_saved_effect(self) -> LibraryItem | None:
        if self._effect_backend is None or self._config_entry_id is None:
            return None
        observed = self._effect_backend.device_cache.get(self._config_entry_id)
        hint = observed.active_effect if observed is not None else None
        if hint is None or hint.source_kind != "saved_effect" or hint.item_id is None:
            return None
        if self._matching_active_workspace() is not None:
            return None
        if hint.observable_signature not in observable_signatures_for_coordinator(self.coordinator):
            return None
        item = next(
            (
                item
                for item in self._library_snapshot.items
                if item.id == hint.item_id and item.content_hash == hint.content_hash
            ),
            None,
        )
        return item if item is not None and self._saved_effect_visible(item) else None

    def _selector_entries(self, *, active_custom: bool | None = None) -> tuple[EffectSelectorEntry, ...]:
        if active_custom is None:
            active_custom = self._matching_active_workspace() is not None

        def available(content: object) -> bool:
            try:
                validate_video_request(self.coordinator, content, require_confirmation=False)
            except ValueError:
                return False
            return True

        video_modes = self.coordinator.profile.video_modes
        try:
            require_video_mode(self.coordinator.profile, self.coordinator)
        except CameraUnavailableError:
            video_modes = ()
        if self._effect_backend is not None and self._config_entry_id is not None:
            video_modes = tuple(
                mode
                for mode in video_modes
                if (
                    stored := self._effect_backend.template_defaults.get(
                        self._config_entry_id, f"template:video:{mode}"
                    )
                )
                is None
                or stored.model != self.coordinator.model
                or available(stored.content)
            )
        return effect_selector_entries(
            self.coordinator.model,
            self._effect_categories,
            (item for item in self._library_snapshot.items if available(item.content)),
            prefix_effect_names=getattr(self.coordinator, "prefix_effect_names", False) is True,
            always_include_custom_effects=getattr(self.coordinator, "always_include_custom_effects", False) is True,
            active_custom=active_custom,
            native_categories=self._native_selector_categories,
            profile=self.coordinator.profile,
            video_modes=video_modes,
        )

    def _matching_active_workspace(self) -> Any | None:
        if not supported_effect_categories(self.coordinator.model, profile=self.coordinator.profile):
            return None
        if self._effect_backend is None or self._config_entry_id is None:
            return None
        active_workspaces = getattr(self._effect_backend, "active_workspaces", None)
        workspace = active_workspaces.get(self._config_entry_id) if active_workspaces is not None else None
        return workspace if active_workspace_matches(self.coordinator, workspace) else None

    def _saved_effect_visible(self, item: LibraryItem) -> bool:
        content_kind = effect_content_to_dict(item.content).get("kind")
        category = effect_category_for_content_kind(str(content_kind))
        return category is not None and (
            category in self._effect_categories
            or getattr(self.coordinator, "always_include_custom_effects", False) is True
        )

    @property
    def _effect_categories(self) -> frozenset[str]:
        categories = getattr(self.coordinator, "effect_categories", None)
        return (categories if isinstance(categories, frozenset) else frozenset(EFFECT_CATEGORIES)) & frozenset(
            supported_effect_categories(self.coordinator.model, profile=self.coordinator.profile)
        )

    @property
    def _native_selector_categories(self) -> frozenset[str]:
        categories = set(self._effect_categories)
        families = getattr(self.coordinator, "effect_families", None)
        if isinstance(families, frozenset):
            if EFFECT_FAMILY_SCENES not in families:
                categories.discard(EFFECT_CATEGORY_SCENES)
            if EFFECT_FAMILY_MUSIC not in families:
                categories.discard(EFFECT_CATEGORY_REACTIVE)
            if EFFECT_FAMILY_VIDEO not in families:
                categories.discard(EFFECT_CATEGORY_VIDEO)
        return frozenset(categories)

    @property
    def _can_restore_static_color(self) -> bool:
        coordinator = self.coordinator
        return (
            coordinator.color_mode in (None, ParsedMode.COLOUR)
            and coordinator.effect is None
            and coordinator.diy_code is None
            and coordinator.music_mode == "off"
            and coordinator.video_mode == "off"
            and coordinator.segment_state_source != "optimistic"
            and coordinator.rgb_color_source not in {"observed", "optimistic"}
            and coordinator.color_temp_kelvin_source not in {"observed", "optimistic"}
        )

    async def _async_restore_static_color(self) -> None:
        coordinator = self.coordinator
        supports_static_restore = bool(self.supported_color_modes.intersection({ColorMode.RGB, ColorMode.COLOR_TEMP}))
        if not supports_static_restore or not self._can_restore_static_color:
            return
        mode_revision = coordinator._field_revisions.get("color_mode", 0)
        if (last_state := await self.async_get_last_state()) is None:
            return
        if (
            not supports_static_restore
            or not self._can_restore_static_color
            or coordinator._field_revisions.get("color_mode", 0) != mode_revision
            or last_state.attributes.get(ATTR_EFFECT) not in (None, EFFECT_OFF)
        ):
            return
        restored = _coerce_static_color(last_state.attributes, coordinator.profile)
        if restored is None and (extra_data := await self.async_get_last_extra_data()) is not None:
            restored = _coerce_static_color(extra_data.as_dict(), coordinator.profile)
        if (
            restored is None
            or not self._can_restore_static_color
            or coordinator._field_revisions.get("color_mode", 0) != mode_revision
        ):
            return
        restored_mode = restored.color_mode
        restored_rgb = restored.rgb_color
        restored_kelvin = restored.color_temp_kelvin
        if coordinator.segment_state_source == "observed":
            if (
                restored_kelvin is not None
                and coordinator.segment_colors
                and len(set(coordinator.segment_colors)) == 1
                and (
                    (
                        coordinator.profile.segment_kelvin_renders_device_rgb
                        and coordinator.segment_colors[0][0] >= 200
                        and coordinator.segment_colors[0][1] >= 100
                    )
                    or coordinator.segment_colors[0] == kelvin_companion_rgb(restored_kelvin, coordinator.profile)
                )
            ):
                coordinator.color_temp_kelvin = restored_kelvin
                coordinator.color_temp_kelvin_source = "restored"
                self._attr_color_mode = restored_mode
                coordinator.async_set_updated_data(coordinator.data or {})
            else:
                self._attr_color_mode = ColorMode.RGB
            return
        coordinator.install_static_color(rgb=restored_rgb, kelvin=restored_kelvin, source="restored")
        self._attr_color_mode = restored_mode
        coordinator.async_set_updated_data(coordinator.data or {})

    async def _async_restore_segments(self) -> None:
        coordinator = self.coordinator
        count = coordinator.profile.segment_count
        if not count or coordinator.segment_state_source != "initial":
            return
        if not self._can_restore_static_color:
            return
        mode_revision = coordinator._field_revisions.get("color_mode", 0)
        if (last_state := await self.async_get_last_state()) is None:
            return
        if (
            not self._can_restore_static_color
            or coordinator.segment_state_source != "initial"
            or coordinator._field_revisions.get("color_mode", 0) != mode_revision
        ):
            return
        restored = _coerce_segment_colors(last_state.attributes.get("segment_colors"), count)
        brightness = _coerce_segment_brightness(last_state.attributes.get("segment_brightness"), count)
        if restored is None or brightness is None:
            return
        coordinator.mark_segment_state_restored(restored, brightness)
        coordinator.async_set_updated_data(coordinator.data or {})

    async def _refresh_with_retry(
        self,
        *,
        expected_on: bool | None = None,
        expected_brightness: int | None = None,
        expected_rgb_color: tuple[int, int, int] | None = None,
        expected_color_temp_kelvin: int | None = None,
        expected_video_mode: str | None = None,
        expected_video_full_screen: bool | None = None,
        expected_video_saturation: int | None = None,
        expected_video_sound_effects: bool | None = None,
        expected_video_sound_effects_softness: int | None = None,
        retry_command: Callable[[], Awaitable[None]] | None = None,
    ) -> None:
        profile = self.coordinator.profile
        if profile.status_grammar == "H613839":
            # Readback parser is hardware-unverified (F3): a silent
            # or misparsed reply must never fail/retry a command
            # that already reached GATT. Poll readback still runs.
            return
        expectations = {
            field: value
            for field, value, readable in (
                ("expected_on", expected_on, profile.can_read(ReadDomain.POWER)),
                ("expected_brightness", expected_brightness, profile.can_read(ReadDomain.BRIGHTNESS)),
                (
                    "expected_rgb_color",
                    expected_rgb_color,
                    profile.supports_color_mode_readback and profile.static_readback_echoes_color,
                ),
                (
                    "expected_color_temp_kelvin",
                    expected_color_temp_kelvin,
                    profile.supports_color_mode_readback and profile.static_readback_kelvin,
                ),
                ("expected_video_mode", expected_video_mode, profile.supports_color_mode_readback),
                ("expected_video_full_screen", expected_video_full_screen, profile.supports_color_mode_readback),
                ("expected_video_saturation", expected_video_saturation, profile.supports_color_mode_readback),
                ("expected_video_sound_effects", expected_video_sound_effects, profile.supports_color_mode_readback),
                (
                    "expected_video_sound_effects_softness",
                    expected_video_sound_effects_softness,
                    profile.supports_color_mode_readback,
                ),
            )
            if value is not None and readable
        }
        if not expectations:
            return
        confirm = partial(
            self.coordinator.refresh_state,
            **expectations,
        )
        if await confirm():
            return
        if retry_command is not None:
            await retry_command()
        if not await confirm():
            raise RuntimeError(f"Failed to confirm state for {self.coordinator.model}")

    def _notify_state_changed(self) -> None:
        self.async_write_ha_state()
        self.coordinator.async_set_updated_data(self.coordinator.data or {})

    async def _async_supersede_preview(self) -> None:
        preview = getattr(self._effect_backend, "preview", None) if self._effect_backend is not None else None
        if preview is not None and self._config_entry_id is not None:
            await preview.async_supersede_device(
                self._config_entry_id,
                reason="home_assistant_control",
            )

    def _clear_active_workspace(self) -> None:
        active_workspaces = (
            getattr(self._effect_backend, "active_workspaces", None) if self._effect_backend is not None else None
        )
        if active_workspaces is not None and self._config_entry_id is not None:
            active_workspaces.clear(self._config_entry_id)

    def _clear_active_effect_origin(self) -> None:
        if self._effect_backend is not None and self._config_entry_id is not None:
            self._effect_backend.engine.clear_active_origin(self._config_entry_id)

    def _require_support(self, service: str, *, supported: bool) -> None:
        if supported:
            return
        model = self.coordinator.model
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="unsupported_model",
            translation_placeholders={"service": service, "model": model},
        )

    def _compile_template_default(self, template_id: str) -> CompiledMusicProfile | CompiledVideoProfile | None:
        template_defaults = (
            getattr(self._effect_backend, "template_defaults", None) if self._effect_backend is not None else None
        )
        if template_defaults is None or self._config_entry_id is None:
            return None
        stored = template_defaults.get(self._config_entry_id, template_id)
        if stored is None or stored.model != self.coordinator.model:
            return None
        item = LibraryItem.new(template_id, stored.content)
        compiled = compile_application(item, self.coordinator.model, profile=self.coordinator.profile)
        validate_video_request(self.coordinator, item.content, require_confirmation=False)
        if not isinstance(compiled, CompiledMusicProfile | CompiledVideoProfile):
            raise RuntimeError("native selector template default did not compile to a native profile")
        return compiled

    async def _prepare_effect(
        self, effect_name: str, *, video_guards: list[Callable[[], None]] | None = None
    ) -> Callable[[], Awaitable[None]]:
        key = normalise_effect_name(effect_name)
        coordinator = self.coordinator
        if key == EFFECT_OFF:
            # Validate the clear/static serializer now, before any
            # power/brightness write in turn-on: a model whose
            # retained static colour cannot be repainted must fail
            # with zero writes, not after a partial turn-on.
            try:
                self._clear_effect_packet()
            except Exception as exc:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="unsupported_model",
                    translation_placeholders={
                        "service": "effect off",
                        "model": coordinator.model,
                    },
                ) from exc
            return self._async_clear_effect
        try:
            selected = resolve_effect_selector(self._selector_entries(), effect_name)
        except EffectValidationError as exc:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_effect",
                translation_placeholders={"effect": effect_name},
            ) from exc
        if selected is not None and selected.source == "scene":
            require_effect_route(coordinator.model, CapabilityWorkflow.NATIVE_SCENES, profile=coordinator.profile)
            scene = MODEL_SCENES[coordinator.model][selected.value]
            scene_default = (
                scene_default_for(
                    self._effect_backend.scene_defaults,
                    self._config_entry_id,
                    coordinator.model,
                    selected.value,
                    scene,
                )
                if self._effect_backend is not None and self._config_entry_id is not None
                else None
            )
            build_native_scene_packets(
                coordinator.model,
                scene,
                speed_index=scene_default.speed_index if scene_default is not None else None,
                canonical_body=scene_default.canonical_body if scene_default is not None else None,
                profile=coordinator.profile,
            )
            return partial(
                coordinator._async_apply_native_scene_locked,
                selected.value,
                scene_entry=scene,
                speed_index=scene_default.speed_index if scene_default is not None else None,
                canonical_body=scene_default.canonical_body if scene_default is not None else None,
                writer=None,
                verify=False,
                intent=ControlIntent.USER,
            )
        if selected is not None and selected.source == "video":
            compiled = self._compile_template_default(f"template:video:{selected.value}")
            controls = video_mode_controls(coordinator.profile)
            if isinstance(compiled, CompiledVideoProfile):
                controls |= requested_video_controls(compiled)
            await async_require_video_controls(coordinator, controls)
            if compiled is not None:
                if isinstance(compiled, CompiledVideoProfile):
                    controls = requested_video_controls(compiled)
                    _, _, _, retained_guard = prepare_video_mode(
                        coordinator,
                        mode=compiled.mode,
                        requested_values={
                            field: getattr(compiled, field)
                            for field in ("full_screen", "saturation", "sound_effects", "sound_effects_softness")
                            if getattr(compiled, field) is not None
                        },
                    )

                    def check_default() -> None:
                        require_video_controls(coordinator.profile, coordinator, controls)
                        retained_guard()

                    if video_guards is not None:
                        video_guards.append(check_default)
                return partial(
                    async_apply_compiled_profile,
                    coordinator,
                    compiled,
                    on_write=self._clear_active_effect_origin,
                )
            _, _, _, check_retained = prepare_video_mode(coordinator, mode=selected.value, requested_values={})
            if video_guards is not None:
                video_guards.append(check_retained)

            async def apply_video() -> None:
                check_retained()
                await apply_active_video_mode(
                    coordinator,
                    mode=selected.value,
                    requested_values={},
                    on_write=self._clear_active_effect_origin,
                )

            return apply_video
        if selected is not None and selected.source == "music":
            compiled = self._compile_template_default(f"template:music:{selected.value}")
            if compiled is not None:
                if video_guards is not None:
                    video_guards.append(lambda: validate_compiled_geometry(compiled, coordinator.profile))
                return partial(
                    async_apply_compiled_profile,
                    coordinator,
                    compiled,
                    on_write=self._clear_active_effect_origin,
                )
            variant = music_variant(
                coordinator.profile,
                music_code_for(coordinator.model, selected.value, profile=coordinator.profile),
            )
            prepare_music_request(
                coordinator.model,
                selected.value,
                coordinator.music_sensitivity,
                coordinator.music_color
                if coordinator.profile.supports_music_color and (variant is None or variant.supports_fixed_colour)
                else None,
                coordinator.music_calm if variant and variant.supports_style else False,
                {},
                include_parameters=coordinator.profile.music_upload_before_selector
                or bool(variant and variant.supports_style),
                profile=coordinator.profile,
            )
            return partial(
                coordinator.async_select_music_slug, selected.value, on_write=self._clear_active_effect_origin
            )
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="unknown_effect",
            translation_placeholders={"effect": key},
        )

    def _clear_effect_packet(self) -> tuple[bytes, ColorMode]:
        """Static repaint packet that clears an effect, and its mode.

        The retained colour temperature wins when one is known,
        otherwise the retained RGB colour is repainted.  Building
        the packet is pure validation as well as serialisation:
        callers that must fail before any write build it first.
        """
        coordinator = self.coordinator
        if coordinator.color_temp_kelvin is not None:
            return (
                build_color_temp(
                    coordinator.color_temp_kelvin, coordinator.model, profile=coordinator.profile
                ),
                ColorMode.COLOR_TEMP,
            )
        return (
            build_color_rgb(
                *coordinator.rgb_color,
                coordinator.model,
                profile=coordinator.profile,
            ),
            ColorMode.RGB,
        )

    async def _async_clear_effect(self) -> None:
        coordinator = self.coordinator
        async with coordinator.async_mask_transaction():
            with self._rollback():
                packet, self._attr_color_mode = self._clear_effect_packet()
                await coordinator.send_command(packet)

    def _validate_basic_request(self, kwargs: Mapping[str, Any]) -> None:
        profile = self.coordinator.profile
        model = self.coordinator.model
        with self._rollback():
            if ATTR_BRIGHTNESS in kwargs:
                self._require_support("brightness", supported=self.supported_color_modes != {ColorMode.ONOFF})
                pct = max(1, min(100, round(kwargs[ATTR_BRIGHTNESS] * 100 / 255)))
                require_profile_packet(build_brightness(pct, model, profile=profile), profile)
            if ATTR_RGB_COLOR in kwargs:
                red, green, blue = kwargs[ATTR_RGB_COLOR]
                require_profile_packet(build_color_rgb(red, green, blue, model, profile=profile), profile)
            if ATTR_COLOR_TEMP_KELVIN in kwargs:
                require_profile_packet(
                    build_color_temp(kwargs[ATTR_COLOR_TEMP_KELVIN], model, profile=profile), profile
                )

    async def _async_turn_on_local(self, **kwargs: Any) -> None:
        if ATTR_RGB_COLOR in kwargs or ATTR_COLOR_TEMP_KELVIN in kwargs:
            async with self.coordinator.async_mask_transaction():
                await self._async_prepare_turn_on(**kwargs)
        else:
            await self._async_prepare_turn_on(**kwargs)

    def _ble_effect_supported(self, effect: str) -> bool:
        """True only for effects the BLE turn-on path can apply.

        Mirrors ``_async_prepare_turn_on`` resolution: effect-off
        (clear), the active Custom workspace, and selector entries
        (scene/video/music/saved, including their aliases).  An
        unknown or ambiguous effect name is unsupported here, so it
        is rejected before any write instead of being claimed and
        then failing -- or being ignored -- inside turn-on.
        """
        if normalise_effect_name(effect) == EFFECT_OFF:
            # Clear repaints the retained static colour; claim it
            # only when that serializer actually builds for this
            # model/state, so an unsupported clear is rejected
            # before any write instead of failing mid-turn-on.
            try:
                self._clear_effect_packet()
            except Exception:  # noqa: BLE001 - unbuildable means unsupported
                return False
            return True
        if (
            normalise_effect_name(effect) == normalise_effect_name("Custom")
            and self._matching_active_workspace() is not None
        ):
            return True
        try:
            selected = resolve_effect_selector(
                self._selector_entries(), effect
            )
        except EffectValidationError:
            return False
        return selected is not None

    def _ble_supports(self, command: RoutedCommand) -> bool:
        """Capability-qualify the Bluetooth path per operation (R5/S1).

        Whole-light grammar only: instance commands (sub-light,
        boolean/appliance/plug/number/select, unknown) and
        unsupported effects are rejected, never turned into a
        generic whole-light turn-on.
        """
        return _whole_light_command_supported(
            command,
            modes=self.supported_color_modes,
            effect_supported=self._ble_effect_supported,
            kelvin_range=(
                self.min_color_temp_kelvin,
                self.max_color_temp_kelvin,
            ),
        )

    async def _execute_routed_command(self, command: RoutedCommand) -> None:
        """Execute a routed command arriving via another entity/path."""
        _require_whole_light_command(command, self._ble_supports)
        if command.power is False:
            await self._async_turn_off_local()
            return
        kwargs: dict[str, Any] = {}
        if command.brightness_pct is not None:
            kwargs[ATTR_BRIGHTNESS] = round(command.brightness_pct * 255 / 100)
        if command.rgb is not None:
            kwargs[ATTR_RGB_COLOR] = command.rgb
        elif command.kelvin is not None:
            kwargs[ATTR_COLOR_TEMP_KELVIN] = command.kelvin
        if command.effect is not None:
            kwargs[ATTR_EFFECT] = command.effect
        await self._async_turn_on_local(**kwargs)

    async def _dispatch_light(self, power: bool, kwargs: dict[str, Any]) -> bool:
        command = _light_command(power, kwargs)
        captured = command

        def _supports(candidate: RoutedCommand) -> bool:
            # The executor closure sends the captured kwargs, so
            # claim only that exact command (grammar + identity),
            # never a neighbouring valid light command.
            return self._ble_supports(candidate) and routed_commands_match(
                candidate, captured
            )

        async def _execute(candidate: RoutedCommand) -> None:
            if not _supports(candidate):
                raise RouteCommandError(
                    CommandOutcome.DEFINITELY_NOT_SENT,
                    "Bluetooth light adapter does not implement "
                    f"operation {getattr(candidate.operation, 'name', None)!r}",
                )
            if power:
                await self._async_turn_on_local(**kwargs)
            else:
                await self._async_turn_off_local(**kwargs)

        adapter = local_adapter(
            Route.BLUETOOTH,
            _execute,
            available=lambda: bool(self.coordinator.available),
            supports=_supports,
            source_id=self._adapter_source_id,
        )
        try:
            routed = await async_dispatch_local(
                self._hass(), self._identity, command, adapter
            )
        except RouteCommandError as err:
            raise HomeAssistantError(str(err)) from err
        if routed:
            self.async_write_ha_state()
        return routed

    async def async_turn_on(self, **kwargs: Any) -> None:
        if not await self._dispatch_light(True, kwargs):
            if kwargs.get(ATTR_FLASH) is not None:
                raise HomeAssistantError(
                    "Flash is not supported by this light; nothing was sent"
                )
            if kwargs.get(ATTR_TRANSITION):
                raise HomeAssistantError(
                    "Transition is not supported by this Bluetooth "
                    "light; nothing was sent"
                )
            try:
                await self._async_turn_on_local(**kwargs)
            except RouteCommandError as err:
                # Direct (unrouted) boundary: HA callers see an HA
                # error; the typed outcome already did its work
                # inside the executor/rollback path.
                raise HomeAssistantError(str(err)) from err
            # W1: direct BLE clear-effect repaints static colour;
            # note static (not scene) in any merged projection.
            note_direct_light_mode(
                self._hass(), self._identity,
                effect_value_mode(kwargs.get(ATTR_EFFECT))
                if ATTR_EFFECT in kwargs else (
                    "static" if (
                        ATTR_RGB_COLOR in kwargs
                        or ATTR_COLOR_TEMP_KELVIN in kwargs
                    ) else None
                ),
                Route.BLUETOOTH,
            )

    async def _async_prepare_turn_on(self, **kwargs: Any) -> None:
        active_workspace = self._matching_active_workspace()
        if kwargs.get(ATTR_BRIGHTNESS) == 0:
            await self._async_supersede_preview()
            async with async_control_intent(self.coordinator, ControlIntent.USER):
                await self._async_turn_off(clear_workspace_on_success=active_workspace is not None)
            return
        self._validate_basic_request(kwargs)
        custom_requested = (
            ATTR_EFFECT in kwargs
            and normalise_effect_name(str(kwargs[ATTR_EFFECT])) == normalise_effect_name("Custom")
            and active_workspace is not None
        )
        if custom_requested:
            kwargs = {key: value for key, value in kwargs.items() if key != ATTR_EFFECT}
            if not kwargs:
                return
        if ATTR_EFFECT in kwargs and (item := self._saved_effect(str(kwargs[ATTR_EFFECT]))) is not None:
            remaining = {key: value for key, value in kwargs.items() if key != ATTR_EFFECT}
            await self._async_apply_saved_item(
                item,
                turn_on_kwargs=remaining,
            )
            return
        video_guards: list[Callable[[], None]] = []
        prepared_effect = (
            await self._prepare_effect(str(kwargs[ATTR_EFFECT]), video_guards=video_guards)
            if ATTR_EFFECT in kwargs
            else None
        )
        await self._async_supersede_preview()
        clear_workspace = active_workspace is not None and (
            ATTR_RGB_COLOR in kwargs or ATTR_COLOR_TEMP_KELVIN in kwargs or ATTR_EFFECT in kwargs
        )
        async with async_control_intent(
            self.coordinator,
            ControlIntent.USER,
        ):
            await self._async_turn_on(
                clear_workspace_on_success=clear_workspace,
                prepared_effect=prepared_effect,
                video_write_guard=video_guards[0] if video_guards else None,
                **kwargs,
            )

    async def _async_apply_saved_item(
        self,
        item: LibraryItem,
        *,
        operation_id: UUID | None = None,
        turn_on_kwargs: dict[str, Any] | None = None,
        diy_code: int | None = None,
    ) -> DeploymentRecord:
        assert self._effect_backend is not None
        assert self._config_entry_id is not None
        try:
            async with self._effect_backend.application.saved_effect_for_apply(
                str(item.id),
                model=self.coordinator.model,
                expected_version=item.version,
                profile=self.coordinator.profile,
                diy_code=diy_code,
            ) as current:
                compiled = compile_application(
                    current,
                    self.coordinator.model,
                    diy_code=resolve_diy_code(
                        current, diy_code, model=self.coordinator.model, profile=self.coordinator.profile
                    ),
                    profile=self.coordinator.profile,
                )
                if isinstance(compiled, CompiledVideoProfile):
                    await async_require_video_controls(
                        self.coordinator,
                        requested_video_controls(compiled) | video_mode_controls(self.coordinator.profile),
                    )

                def guard() -> None:
                    validate_compiled_geometry(compiled, self.coordinator.profile)
                    validate_video_request(self.coordinator, current.content)

                async with async_control_intent(
                    self.coordinator,
                    ControlIntent.USER,
                ):
                    guard()
                    await self._async_supersede_preview()
                    if turn_on_kwargs is not None:
                        await self._async_turn_on(
                            video_write_guard=guard,
                            **turn_on_kwargs,
                        )
                    guard()
                    kwargs: dict[str, Any] = {
                        "config_entry_id": self._config_entry_id,
                        "updated_at": dt_util.utcnow().isoformat(),
                    }
                    if operation_id is not None:
                        kwargs["operation_id"] = operation_id
                    if diy_code is not None:
                        kwargs["diy_code"] = diy_code
                    return await self._effect_backend.engine.async_apply_saved(
                        self.coordinator,
                        current,
                        **kwargs,
                    )
        except (EffectNotFoundError, EffectVersionConflictError) as exc:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_effect",
                translation_placeholders={"effect": item.name},
            ) from exc
        except HomeAssistantError:
            raise
        except Exception as exc:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="effect_apply_failed",
            ) from exc

    async def async_apply_custom_effect(
        self,
        effect: str | None = None,
        effect_id: str | None = None,
        diy_code: int | None = None,
    ) -> dict[str, Any]:
        self._require_support(
            "apply_custom_effect",
            supported=self.coordinator.profile.supports_custom_effects,
        )
        if self._effect_backend is None or self._config_entry_id is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="effect_storage_unavailable",
            )
        if (effect is None) == (effect_id is None):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_custom_effect",
            )
        operation_id = uuid4()
        self._record_custom_effect_service(
            DiagnosticOutcome.STARTED,
            "apply_request_received",
            operation_id,
        )
        item: LibraryItem | None
        if effect is not None:
            key = normalise_effect_name(effect)
            item = next(
                (
                    candidate
                    for candidate in compatible_saved_effects(
                        self._library_snapshot.items,
                        self.coordinator.model,
                        profile=self.coordinator.profile,
                    )
                    if self._saved_effect_visible(candidate) and normalise_effect_name(candidate.name) == key
                ),
                None,
            )
        else:
            try:
                item = self._effect_backend.application.get_saved_effect(
                    str(UUID(effect_id or "")),
                )
            except (ValueError, EffectNotFoundError):
                item = None
            if item is not None and not self._saved_effect_visible(item):
                item = None
        if item is None:
            self._record_custom_effect_service(
                DiagnosticOutcome.FAILED,
                "invalid_effect",
                operation_id,
            )
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_custom_effect",
            )
        try:
            deployment = await self._async_apply_saved_item(
                item,
                operation_id=operation_id,
                diy_code=diy_code,
            )
        except Exception:
            self._record_custom_effect_service(
                DiagnosticOutcome.FAILED,
                "apply_failed",
                operation_id,
            )
            raise
        self._record_custom_effect_service(
            DiagnosticOutcome.SUCCEEDED,
            "apply_completed",
            operation_id,
        )
        return deployment.to_public_dict()

    def _record_custom_effect_service(
        self,
        outcome: DiagnosticOutcome,
        code: str,
        operation_id: UUID,
    ) -> None:
        diagnostics = getattr(self._effect_backend, "diagnostics", None) if self._effect_backend is not None else None
        if diagnostics is not None:
            diagnostics.record(
                DiagnosticStage.API_SERVICE,
                outcome,
                code,
                correlation_id=str(operation_id),
                config_entry_id=self._config_entry_id,
                operation_id=str(operation_id),
            )

    def _saved_effect(self, effect_name: str) -> LibraryItem | None:
        try:
            selected = resolve_effect_selector(self._selector_entries(), effect_name)
            return selected.item if selected is not None and selected.source == "saved" else None
        except EffectValidationError as exc:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_effect",
                translation_placeholders={"effect": effect_name},
            ) from exc

    async def _async_turn_on(
        self,
        *,
        clear_workspace_on_success: bool = False,
        prepared_effect: Callable[[], Awaitable[None]] | None = None,
        video_write_guard: Callable[[], None] | None = None,
        **kwargs: Any,
    ) -> None:
        self._validate_basic_request(kwargs)

        async def send(packet: bytes) -> None:
            if video_write_guard is None:
                await self.coordinator.send_command(packet)
            else:
                await _send_video_setting(
                    self.coordinator, packet, frozenset(), writer=None, write_guard=video_write_guard
                )

        if ATTR_BRIGHTNESS in kwargs:
            self._require_support("brightness", supported=self.supported_color_modes != {ColorMode.ONOFF})
        if video_write_guard is not None:
            video_write_guard()
        power_on = partial(
            send,
            build_power(True, self.coordinator.model),
        )
        with self._rollback():
            if not self.coordinator.is_on:
                await power_on()
                await self._refresh_with_retry(expected_on=True, retry_command=power_on)
            if ATTR_BRIGHTNESS in kwargs:
                pct = max(1, min(100, round(kwargs[ATTR_BRIGHTNESS] * 100 / 255)))

                async def apply_brightness() -> None:
                    await send(build_brightness(pct, self.coordinator.model))

                await apply_brightness()
                await self._refresh_with_retry(
                    expected_brightness=pct,
                    retry_command=apply_brightness,
                )
            if ATTR_RGB_COLOR in kwargs:
                self._require_support(
                    "RGB colour",
                    supported=ColorMode.RGB in self.supported_color_modes,
                )
                r, g, b = kwargs[ATTR_RGB_COLOR]
                packet = build_color_rgb(
                    r,
                    g,
                    b,
                    self.coordinator.model,
                    profile=self.coordinator.profile,
                )
                # Checkpoint observations received during earlier power/brightness writes.
                with self._rollback():
                    self._attr_color_mode = ColorMode.RGB
                    await send(packet)
                    if self.coordinator.profile.static_readback_echoes_color:
                        await self._refresh_with_retry(
                            expected_rgb_color=(r, g, b),
                            retry_command=partial(send, packet),
                        )
            if ATTR_COLOR_TEMP_KELVIN in kwargs:
                self._require_support(
                    "colour temperature",
                    supported=self.coordinator.profile.supports_color_temperature,
                )
                kelvin = normalize_kelvin(kwargs[ATTR_COLOR_TEMP_KELVIN], self.coordinator.profile)
                _LOGGER.debug(
                    "Kelvin request model=%s requested=%s sent=%s",
                    self.coordinator.model,
                    kwargs[ATTR_COLOR_TEMP_KELVIN],
                    kelvin,
                )
                packet = build_color_temp(kelvin, self.coordinator.model, profile=self.coordinator.profile)
                with self._rollback():
                    self._attr_color_mode = ColorMode.COLOR_TEMP
                    if (
                        self.coordinator.profile.kelvin_companion_uses_table
                        and not self.coordinator.profile.static_readback_kelvin
                        and self.coordinator.profile.supports_segments
                    ):
                        await self.coordinator.async_set_segment_kelvin(
                            packet, requested_kelvin=kwargs[ATTR_COLOR_TEMP_KELVIN]
                        )
                    else:
                        await send(packet)
                    if self.coordinator.profile.static_readback_kelvin:
                        await self._refresh_with_retry(
                            expected_color_temp_kelvin=kelvin,
                            retry_command=partial(send, packet),
                        )
            if prepared_effect is not None:
                await prepared_effect()
        if clear_workspace_on_success:
            self._clear_active_workspace()
        self._notify_state_changed()

    async def async_turn_off(self, **kwargs: Any) -> None:
        if not await self._dispatch_light(False, kwargs):
            if kwargs.get(ATTR_FLASH) is not None:
                raise HomeAssistantError(
                    "Flash is not supported by this light; nothing was sent"
                )
            if kwargs.get(ATTR_TRANSITION):
                raise HomeAssistantError(
                    "Transition is not supported by this Bluetooth "
                    "light; nothing was sent"
                )
            try:
                await self._async_turn_off_local(**kwargs)
            except RouteCommandError as err:
                raise HomeAssistantError(str(err)) from err

    async def _async_turn_off_local(self, **kwargs: Any) -> None:
        clear_workspace = self._matching_active_workspace() is not None
        await self._async_supersede_preview()
        async with async_control_intent(
            self.coordinator,
            ControlIntent.USER,
        ):
            await self._async_turn_off(
                clear_workspace_on_success=clear_workspace,
                **kwargs,
            )

    async def _async_turn_off(
        self,
        *,
        clear_workspace_on_success: bool = False,
        **kwargs: Any,
    ) -> None:
        power_off = partial(
            self.coordinator.send_command,
            build_power(False, self.coordinator.model),
        )
        with self._rollback():
            await power_off()
            await self._refresh_with_retry(expected_on=False, retry_command=power_off)
        if clear_workspace_on_success:
            self._clear_active_workspace()
        self._notify_state_changed()
