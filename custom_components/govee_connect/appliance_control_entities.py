"""Mode/setting entities for local Govee appliances.

These are created per model family from the evidenced feature table in
``appliance_coordinator.appliance_features`` -- a model only gets an entity
when its APK package has the exact serializer for it.  Platform modules
(select/number/switch/sensor) add them via the ``appliance_*_entities``
factories below; power/plug/work-status/water-temperature entities stay in
their existing platform modules.

Nothing here is hardware-proven: frames are APK serializer layouts.
"""

from __future__ import annotations

import math
from typing import Any

from bleak.exc import BleakError
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberMode,
)
from homeassistant.components.select import SelectEntity
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

from .appliance_coordinator import (
    FAN_SPEED_MODELS,
    GoveeApplianceCoordinator,
    appliance_features,
    controllable_modes,
)
from .appliance_entity import GoveeApplianceEntity
from .appliance_family_protocol import InsufficientEvidenceError
from .const import DOMAIN
from .routing import (
    CommandKind,
    CommandOutcome,
    DeviceIdentity,
    Operation,
    Route,
    RouteCommandError,
    RoutedCommand,
    routed_commands_match,
)
from .unified_routing import (
    async_dispatch_local,
    get_registry,
    local_adapter,
    peek_registry,
    projected_state,
    subscribe_state,
)


def _identity(coordinator: Any) -> DeviceIdentity:
    return DeviceIdentity(source="bluetooth", identifier=coordinator.address)


async def _dispatch(entity: Any, command: RoutedCommand, local_fn: Any) -> bool:
    """Route via UnifiedDeviceRouter when merged/Cloud only.

    Returns False when the caller should run its direct local path.
    Unsafe kinds (appliance start, heating, timer) are never resent
    via cloud after an uncertain local outcome.  The caller adapter
    claims only the exact captured command -- same operation, kind,
    instance and value, validated against the entity's own
    capability grammar -- and its executor re-validates before
    ``local_fn`` so a mismatched command fails definitely-not-sent
    with zero writes instead of sending the captured closure's
    action under another command's expectation.
    """
    coordinator = entity.coordinator
    captured = command
    entity_supports = getattr(entity, "_routed_command_supported", None)

    def _supports(candidate: RoutedCommand) -> bool:
        if not routed_commands_match(candidate, captured):
            return False
        return entity_supports is None or bool(entity_supports(candidate))

    async def _execute(candidate: RoutedCommand) -> Any:
        if not _supports(candidate):
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                "Appliance control adapter does not implement "
                f"operation {getattr(candidate.operation, 'name', None)!r} "
                f"for instance {candidate.instance!r}",
            )
        return await local_fn()

    adapter = local_adapter(
        Route.BLUETOOTH,
        _execute,
        available=lambda: bool(getattr(coordinator, "last_update_success", True)),
        supports=_supports,
        source_id=getattr(entity, "_adapter_source_id", None),
    )
    try:
        return await async_dispatch_local(
            getattr(entity, "hass", None) or getattr(coordinator, "hass", None),
            _identity(coordinator),
            command,
            adapter,
        )
    except RouteCommandError as err:
        raise HomeAssistantError(str(err)) from err


def _cloud_available(entity: Any) -> bool:
    registry = peek_registry(
        getattr(entity, "hass", None)
        or getattr(entity.coordinator, "hass", None)
    )
    return bool(
        registry is not None
        and registry.cloud_route_usable(_identity(entity.coordinator))
    )

class _ProjectionMixin:
    """Read/subscribe the common state projection (R2).

    The retained local entity shows cloud-command expectations and
    later cloud polls from the projection, not only its coordinator's
    local state.  Coordinator reports are fed back into the
    projection with the family-report generation/receipt/causality
    the coordinator stamped when it decoded the frame (S3): a fresh
    unchanged setting reconciles a cross-route expectation, while a
    cached snapshot re-emission (same generation, or a frame that
    never carried this instance) cannot snap the entity back.  An
    executable capability-qualified adapter for this feature is
    registered under the device identity (R5).  Entity IDs are
    untouched.
    """

    _projection_instance: str = ""
    _projection_operation: str = ""
    _last_noted_local: dict[str, Any]

    @property
    def _adapter_source_id(self) -> tuple[str, str, str]:
        return (
            "appliance-control",
            str(getattr(self.coordinator, "address", "")),
            self._projection_operation,
        )

    def _hass(self) -> Any:
        return getattr(self, "hass", None) or getattr(
            self.coordinator, "hass", None
        )

    def _projection(self) -> Any:
        return projected_state(self._hass(), _identity(self.coordinator))

    def _projected_value(self) -> Any:
        projection = self._projection()
        if not projection:
            return None
        return projection["instances"].get(self._projection_instance)

    def _local_value(self) -> Any:
        raise NotImplementedError

    async def _execute_routed(self, command: RoutedCommand) -> None:
        raise NotImplementedError

    def _value_supported(self, value: Any) -> bool:
        """Whether this feature's executor can send ``value`` exactly."""
        raise NotImplementedError

    def _expected_kind(self, value: Any) -> CommandKind:
        """Safety kind this feature's command must carry for ``value``."""
        raise NotImplementedError

    def _routed_command_supported(self, command: RoutedCommand) -> bool:
        """Exact capability contract for this feature's adapter.

        Operation, safety kind and instance must be this feature's
        own, the value must be one the executor can send exactly
        (select option / number range+step / switch 0-1), and no
        semantic or confirmed-state field the executor would ignore
        may ride along -- otherwise the router could record an
        expectation for an action nobody performed.
        """
        if getattr(command.operation, "name", None) != self._projection_operation:
            return False
        if command.instance != self._projection_instance:
            return False
        if any(
            field is not None
            for field in (
                command.power,
                command.brightness_pct,
                command.rgb,
                command.kelvin,
                command.effect,
            )
        ):
            return False
        if not self._value_supported(command.value):
            return False
        if getattr(command.operation, "kind", None) is not self._expected_kind(
            command.value
        ):
            return False
        try:
            confirmed = dict(command.confirmed_state or {})
        except (TypeError, ValueError):
            return False
        return all(
            instance == self._projection_instance
            and type(value) is type(command.value)
            and value == command.value
            for instance, value in confirmed.items()
        )

    def _require_routed_command(self, command: RoutedCommand) -> None:
        """Executor guard: refuse unsupported commands, zero writes."""
        if not self._routed_command_supported(command):
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                "Appliance control adapter does not implement "
                f"operation {getattr(command.operation, 'name', None)!r} "
                f"for instance {command.instance!r}",
            )

    def _note_local_report(self) -> None:
        hass = self._hass()
        if hass is None:
            return
        registry = peek_registry(hass)
        if registry is None:
            return
        value = self._local_value()
        if value is None:
            return
        if not hasattr(self, "_last_noted_local"):
            self._last_noted_local = {}
        coordinator = self.coordinator
        snapshot = getattr(coordinator, "data", None)
        if not isinstance(snapshot, dict):
            snapshot = {}

        def _field(name: str, default: Any = None) -> Any:
            if name in snapshot:
                return snapshot[name]
            return getattr(coordinator, name, default)

        generation = _field("family_report_generation", 0) or 0
        instances = _field("family_report_instances", ()) or ()
        # Fresh evidence only when the latest decoded family frame
        # actually carried this instance.  Otherwise this is a
        # snapshot publication (optimistic write, unrelated frame,
        # poll timeout): a changed value is still noted, an
        # unchanged cached value is not refreshed as fresh.
        fresh = bool(
            generation and self._projection_instance in instances
        )
        registry.note_local_report(
            _identity(coordinator),
            {self._projection_instance: value},
            route=Route.BLUETOOTH,
            last_noted=self._last_noted_local,
            report_generation=generation if fresh else None,
            report_stream=getattr(
                coordinator, "report_stream_id",
                ("appliance", getattr(coordinator, "address", "")),
            ),
            received_at=_field("family_report_received_at") if fresh else None,
            causal_command_generation=(
                _field("family_report_causal_generation") if fresh else None
            ),
        )

    def _handle_coordinator_update(self) -> None:
        self._note_local_report()
        handler = getattr(super(), "_handle_coordinator_update", None)
        if handler is not None:
            handler()
        else:
            write = getattr(self, "async_write_ha_state", None)
            if write is not None:
                write()

    async def async_added_to_hass(self) -> None:
        added = getattr(super(), "async_added_to_hass", None)
        if added is not None:
            await added()
        self._last_noted_local = {}
        hass = self._hass()
        if hass is None:
            return

        def _projection_changed() -> None:
            write = getattr(self, "async_write_ha_state", None)
            if write is not None:
                write()

        unsubscribe = subscribe_state(
            hass, _identity(self.coordinator), _projection_changed
        )
        adapter = local_adapter(
            Route.BLUETOOTH,
            self._execute_routed,
            available=lambda: bool(
                getattr(self.coordinator, "last_update_success", True)
            ),
            supports=self._routed_command_supported,
            source_id=self._adapter_source_id,
        )
        registry = get_registry(hass)
        registry.register_local_adapter(_identity(self.coordinator), adapter)
        on_remove = getattr(self, "async_on_remove", None)
        if on_remove is not None:
            on_remove(unsubscribe)
            on_remove(
                lambda: registry.unregister_local_adapter(
                    _identity(self.coordinator), adapter
                )
            )
        self._note_local_report()


PARALLEL_UPDATES = 0


def _control_error(err: Exception) -> HomeAssistantError:
    """Surface refusals (gated/unknown state) with their reason intact."""
    if isinstance(err, (InsufficientEvidenceError, ValueError)):
        return HomeAssistantError(str(err))
    return HomeAssistantError(
        translation_domain=DOMAIN, translation_key="device_command_failed")


# --------------------------------------------------------------------------
# Select: operating mode (per-package numbering lives in the protocol)
# --------------------------------------------------------------------------


class GoveeApplianceModeSelect(
    _ProjectionMixin, GoveeApplianceEntity, SelectEntity
):
    """Operating mode; options are only modes with an evidenced write."""

    _projection_instance = "mode"
    _projection_operation = "appliance_mode"

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator, "appliance_mode", "Mode")
        self._attr_options = list(controllable_modes(coordinator.model))

    def _local_value(self) -> str | None:
        state = self.coordinator.mode_state
        if state is not None and state.mode in self._attr_options:
            return state.mode
        return None

    def _value_supported(self, value: Any) -> bool:
        return isinstance(value, str) and value in self._attr_options

    def _expected_kind(self, value: Any) -> CommandKind:
        return CommandKind.APPLIANCE_START

    async def _execute_routed(self, command: RoutedCommand) -> None:
        self._require_routed_command(command)
        await self.coordinator.async_set_mode(str(command.value))

    @property
    def current_option(self) -> str | None:
        projected = self._projected_value()
        if projected in self._attr_options:
            return projected
        return self._local_value()

    @property
    def available(self) -> bool:
        return super().available or _cloud_available(self)

    async def async_select_option(self, option: str) -> None:
        if option not in self._attr_options:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_control_request")
        command = RoutedCommand(
            operation=Operation("appliance_mode", CommandKind.APPLIANCE_START),
            instance="mode",
            value=option,
        )
        if await _dispatch(
            self, command, lambda: self.coordinator.async_set_mode(option)
        ):
            return
        try:
            await self.coordinator.async_set_mode(option)
        except (BleakError, ValueError, TimeoutError) as err:
            raise _control_error(err) from err


class GoveeApplianceOptionSelect(
    _ProjectionMixin, GoveeApplianceEntity, SelectEntity
):
    """Fixed-option bean select (H7133 swing speed / wind area).

    Options are the APK UI labels; values are the wire nibbles
    (speed low/mid/high=1/2/3, wind area all/top/bottom=1/2/3).
    """

    _OPTIONS: dict[str, dict[str, int]] = {
        "swing_speed": {"low": 1, "mid": 2, "high": 3},
        "swing_wind_area": {"all": 1, "top": 2, "bottom": 3},
    }
    _NAMES = {"swing_speed": "Swing Speed",
              "swing_wind_area": "Swing Wind Area"}

    def __init__(self, coordinator: GoveeApplianceCoordinator, key: str) -> None:
        super().__init__(coordinator, f"appliance_select_{key}",
                         self._NAMES[key])
        self._key = key
        self._attr_options = list(self._OPTIONS[key])
        self._projection_instance = key
        self._projection_operation = f"appliance_select_{key}"

    def _local_value(self) -> str | None:
        swing = getattr(self.coordinator, "swing_leaf", None)
        if swing is None:
            return None
        raw = swing.speed if self._key == "swing_speed" else swing.wind_area
        for name, value in self._OPTIONS[self._key].items():
            if value == raw:
                return name
        return None

    def _value_supported(self, value: Any) -> bool:
        return isinstance(value, str) and value in self._OPTIONS[self._key] \
            and getattr(self.coordinator, "swing_leaf", None) is not None

    def _expected_kind(self, value: Any) -> CommandKind:
        return CommandKind.ABSOLUTE

    async def _execute_routed(self, command: RoutedCommand) -> None:
        self._require_routed_command(command)
        await self._set_local(str(command.value))

    @property
    def current_option(self) -> str | None:
        projected = self._projected_value()
        if projected in self._attr_options:
            return projected
        return self._local_value()

    @property
    def available(self) -> bool:
        return super().available or _cloud_available(self)

    async def _set_local(self, option: str) -> None:
        value = self._OPTIONS[self._key][option]
        if self._key == "swing_speed":
            await self.coordinator.async_set_swing_leaf(speed=value)
        else:
            await self.coordinator.async_set_swing_leaf(wind_area=value)

    async def async_select_option(self, option: str) -> None:
        if option not in self._attr_options:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_control_request")
        command = RoutedCommand(
            operation=Operation(f"appliance_select_{self._key}",
                                CommandKind.ABSOLUTE),
            instance=self._key,
            value=option,
        )
        if getattr(self.coordinator, "swing_leaf", None) is None:
            # Unknown compound state: direct path refuses with the
            # reason; no routed expectation is recorded.
            try:
                await self._set_local(option)
            except (BleakError, ValueError, TimeoutError) as err:
                raise _control_error(err) from err
            return
        if await _dispatch(self, command, lambda: self._set_local(option)):
            return
        try:
            await self._set_local(option)
        except (BleakError, ValueError, TimeoutError) as err:
            raise _control_error(err) from err


# --------------------------------------------------------------------------
# Number: gear, targets, durations, timer time, ice size
# --------------------------------------------------------------------------

# key -> (name, min, max, step, unit).  Bounds are presentation only where
# the APK byte range is all that is evidenced (gear/ice size are raw bytes;
# no per-family level count is claimed).
_NUMBER_SPECS: dict[str, tuple[str, float, float, float, str | None]] = {
    "gear": ("Gear", 0, 255, 1, None),
    "auto_humidity": ("Target Humidity", 0, 100, 1, "%"),
    "constant_temperature": ("Constant Temperature Target", 0, 300, 0.5, None),
    "shake_speed": ("Oscillation Speed", 1, 3, 1, None),
    "shake_angle": ("Oscillation Angle", 30, 180, 1, "°"),
    "timer_hour": ("Timer Hour", 0, 23, 1, None),
    "timer_minute": ("Timer Minute", 0, 59, 1, None),
    "delay_minutes": ("Delay Minutes", 0, 1440, 1, "min"),
    "keep_warm_minutes": ("Keep Warm Minutes", 0, 1440, 1, "min"),
    "kettle_temperature": ("Target Temperature", 0, 100, 1, "°C"),
    "ice_size": ("Ice Size", 0, 255, 1, None),
    # Bean numbers (pass 2).  Bounds are the APK UI/wire ranges:
    # fog gear 0..2, custom minutes -1 sentinel/0..1440 (the number
    # offers 0..1440; -1 stays a device-reported unset state),
    # voice volume is a raw byte (no unit/range label in the APK
    # extract), gear-position bounds 1..8, DIY slot temperature is
    # whole degrees C (ModeDiyChild temperatureValue int).
    "custom_fog_level": ("Custom Fog Level", 0, 2, 1, None),
    "custom_fog_minutes": ("Custom Fog Minutes", 0, 1440, 1, "min"),
    "custom_lighting_minutes": ("Custom Lighting Minutes", 0, 1440, 1, "min"),
    "custom_voice_minutes": ("Custom Voice Minutes", 0, 1440, 1, "min"),
    "custom_voice_volume": ("Custom Voice Volume", 0, 255, 1, None),
    "gear_position_low": ("Low Gear Position", 1, 8, 1, None),
    "gear_position_high": ("High Gear Position", 1, 8, 1, None),
    "kettle_diy_1_temperature": ("DIY 1 Temperature", 0, 100, 1, "°C"),
    "kettle_diy_2_temperature": ("DIY 2 Temperature", 0, 100, 1, "°C"),
    "kettle_diy_3_temperature": ("DIY 3 Temperature", 0, 100, 1, "°C"),
    "kettle_diy_4_temperature": ("DIY 4 Temperature", 0, 100, 1, "°C"),
    # H5089 night-light value: the raw signed-byte range of the
    # Controller4NlSwitch int q() payload (Byte.parseByte, -128..127).
    # The APK extract labels no unit or UI range for this value, so the
    # number offers the wire range and no unit rather than inventing one.
    "night_light_value": ("Night Light Value", -128, 127, 1, None),
    # H5089 named wake/sleep schedule fields (traced APK layouts).
    # Brightness fields are raw bytes -- no unit/range label is
    # evidenced, so none is invented.  Unknown fields (extra/
    # repeat/wake_time/close_time/cur_time/RGB/kelvin) get no
    # entity and round-trip unchanged through read-merge-write.
    "night_light_wake_hour": ("Night Light Wake Hour", 0, 23, 1, None),
    "night_light_wake_minute": ("Night Light Wake Minute", 0, 59, 1, None),
    "night_light_wake_end_brightness": (
        "Night Light Wake End Brightness", 0, 255, 1, None),
    "night_light_sleep_start_brightness": (
        "Night Light Sleep Start Brightness", 0, 255, 1, None),
}

_H5089_SCHEDULE_NUMBER_FIELDS = {
    "night_light_wake_hour": (True, "wake_hour"),
    "night_light_wake_minute": (True, "wake_minute"),
    "night_light_wake_end_brightness": (True, "end_brightness"),
    "night_light_sleep_start_brightness": (False, "start_brightness"),
}


class GoveeApplianceNumber(
    _ProjectionMixin, GoveeApplianceEntity, NumberEntity
):
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: GoveeApplianceCoordinator, key: str) -> None:
        name, minimum, maximum, step, unit = _NUMBER_SPECS[key]
        super().__init__(coordinator, f"appliance_number_{key}", name)
        self._key = key
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit
        if key == "auto_humidity":
            self._attr_device_class = NumberDeviceClass.HUMIDITY
        if key in ("constant_temperature", "kettle_temperature") or \
                key.startswith("kettle_diy_"):
            self._attr_device_class = NumberDeviceClass.TEMPERATURE
        if key in _H5089_SCHEDULE_NUMBER_FIELDS:
            self._attr_entity_category = EntityCategory.CONFIG
        # Constant-temperature target and its on/off switch share a
        # key name but not a meaning; keep their projection
        # instances apart (the switch keeps "constant_temperature").
        self._projection_instance = (
            "target_temperature" if key == "constant_temperature" else key
        )
        self._projection_operation = f"appliance_number_{key}"

    def _bean_state_known(self) -> bool:
        """Whether a bean write now can preserve every other field.

        Bean numbers edit one field of a compound payload; until a
        device reply is known the coordinator refuses, so the
        entity must not claim routed support either (H9).
        """
        coord = self.coordinator
        if self._key.startswith("custom_"):
            kind = self._key.split("_")[1]
            return kind in getattr(coord, "h7161_custom", {})
        if self._key.startswith("gear_position_"):
            return getattr(coord, "gear_position", None) is not None
        if self._key.startswith("kettle_diy_"):
            slot = int(self._key.split("_")[2]) - 1
            group = getattr(coord, "kettle_diy", {}).get(slot // 2)
            if group is None:
                return False
            child = group.first if slot % 2 == 0 else group.second
            return child is not None
        return True

    def _pending_only(self) -> bool:
        """True when setting this number now sends zero frames (H9).

        Shake speed/angle while oscillation is off/unknown, and
        delay/keep-warm minutes while that feature is off/unknown,
        only stash a pending value for the next turn-on.  Claiming
        routed support would record a sent expectation for a frame
        nobody sent.
        """
        coord = self.coordinator
        if not self._bean_state_known():
            return True
        if self._key in ("shake_speed", "shake_angle"):
            return coord.shake_on is not True
        if self._key == "delay_minutes":
            return not (coord.delay_start is not None and coord.delay_start.is_on)
        if self._key == "kettle_temperature":
            return getattr(coord, "mode_state", None) is None
        if self._key == "keep_warm_minutes":
            return not (coord.keep_warm is not None and coord.keep_warm.is_keep_warm)
        return False

    def _value_supported(self, value: Any) -> bool:
        if self._pending_only():
            return False
        if type(value) not in (int, float) or not math.isfinite(value):
            return False
        if not self._attr_native_min_value <= value <= self._attr_native_max_value:
            return False
        # The local executor truncates to int for step-1 keys, so a
        # fractional value would send a different number than the
        # expectation records; only on-step values are supported.
        steps = (value - self._attr_native_min_value) / self._attr_native_step
        if not math.isclose(steps, round(steps), rel_tol=0.0, abs_tol=1e-9):
            return False
        if self._key == "gear" and getattr(
            self.coordinator, "model", None
        ) in FAN_SPEED_MODELS:
            # The fan-speed executor clamps gear to 1..12; claiming
            # a value outside that would record an expectation for
            # a different gear than the one sent.
            return 1 <= value <= 12
        return True

    def _expected_kind(self, value: Any) -> CommandKind:
        if self._key in {
            "timer_hour",
            "timer_minute",
            "delay_minutes",
            "keep_warm_minutes",
            "night_light_wake_hour",
            "night_light_wake_minute",
        }:
            return CommandKind.TIMER
        if self._key in {"constant_temperature", "kettle_temperature"}:
            return CommandKind.HEATING
        return CommandKind.ABSOLUTE

    async def _execute_routed(self, command: RoutedCommand) -> None:
        self._require_routed_command(command)
        await self._set_local(float(command.value))

    def _local_value(self) -> float | None:
        coord = self.coordinator
        if self._key == "gear":
            return coord.gear
        if self._key == "auto_humidity":
            return (coord.auto_humidity.target_pct if coord.auto_humidity
                    else coord.pending_auto_humidity_pct)
        if self._key == "constant_temperature":
            return (coord.constant_temp.target_temp_raw / 100
                    if coord.constant_temp else None)
        if self._key == "shake_speed":
            return (coord.shake_state.speed if coord.shake_state
                    else coord.pending_shake_speed)
        if self._key == "shake_angle":
            return (coord.shake_state.angle if coord.shake_state
                    else coord.pending_shake_angle)
        if self._key == "timer_hour":
            return coord.timer_group.hour if coord.timer_group else None
        if self._key == "timer_minute":
            return coord.timer_group.minute if coord.timer_group else None
        if self._key == "delay_minutes":
            return (coord.delay_start.set_minutes if coord.delay_start
                    else coord.pending_delay_minutes)
        if self._key == "keep_warm_minutes":
            return (coord.keep_warm.set_minutes if coord.keep_warm
                    else coord.pending_keep_warm_minutes)
        if self._key == "kettle_temperature":
            return coord.kettle_target_temp_c
        if self._key == "ice_size":
            return coord.ice_size
        if self._key.startswith("custom_"):
            kind = self._key.split("_")[1]
            state = getattr(coord, "h7161_custom", {}).get(kind)
            if state is None:
                return None
            if self._key == "custom_fog_level":
                return state.level
            if self._key == "custom_voice_volume":
                return state.voice_volume
            # -1 is the APK unset sentinel, not a duration to show.
            return state.minutes if state.minutes >= 0 else None
        if self._key == "gear_position_low":
            position = getattr(coord, "gear_position", None)
            return position.low if position else None
        if self._key == "gear_position_high":
            position = getattr(coord, "gear_position", None)
            return position.high if position else None
        if self._key.startswith("kettle_diy_"):
            slot = int(self._key.split("_")[2]) - 1
            group = getattr(coord, "kettle_diy", {}).get(slot // 2)
            if group is None:
                return None
            child = group.first if slot % 2 == 0 else group.second
            return child.temp_c if child is not None else None
        if self._key == "night_light_value":
            # H5089 plug snapshot: NightLightState or None until a
            # night-light read/notify reply arrives.
            night_light = (coord.data or {}).get("plug_night_light")
            return night_light.value if night_light is not None else None
        if self._key in _H5089_SCHEDULE_NUMBER_FIELDS:
            wake, field = _H5089_SCHEDULE_NUMBER_FIELDS[self._key]
            schedule = getattr(
                coord, "plug_night_light_wake" if wake
                else "plug_night_light_sleep", None)
            return schedule.get(field) if schedule else None
        return None

    @property
    def native_value(self) -> float | None:
        projected = self._projected_value()
        if isinstance(projected, (int, float)) and not isinstance(
            projected, bool
        ):
            return float(projected)
        return self._local_value()

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self._key == "constant_temperature" and self.coordinator.constant_temp:
            return {
                "target_is_fahrenheit":
                    self.coordinator.constant_temp.target_is_fahrenheit,
            }
        if self._key.startswith("kettle_diy_"):
            slot = int(self._key.split("_")[2]) - 1
            group = getattr(self.coordinator, "kettle_diy", {}).get(slot // 2)
            child = None
            if group is not None:
                child = group.first if slot % 2 == 0 else group.second
            if child is not None:
                # DIY names are phone-local in the APK, never wire;
                # the id/memory/brew flags are the device state.
                return {"diy_id": child.diy_id, "memory": child.memory,
                        "brew_open": child.brew_open}
        if self._key.startswith("custom_"):
            kind = self._key.split("_")[1]
            state = getattr(self.coordinator, "h7161_custom", {}).get(kind)
            if state is not None:
                attrs: dict[str, Any] = {
                    "leave_seconds": state.leave_seconds}
                if kind == "voice":
                    attrs["voice_code"] = state.voice_code
                return attrs
        return None

    @property
    def available(self) -> bool:
        return super().available or _cloud_available(self)

    async def async_set_native_value(self, value: float) -> None:
        if not self._attr_native_min_value <= value <= self._attr_native_max_value:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_control_request")
        kind = (
            CommandKind.TIMER
            if self._key in {"timer_hour", "timer_minute", "delay_minutes", "keep_warm_minutes",
                             "night_light_wake_hour", "night_light_wake_minute"}
            else CommandKind.HEATING
            if self._key in {"constant_temperature", "kettle_temperature"}
            else CommandKind.ABSOLUTE
        )
        command = RoutedCommand(
            operation=Operation(f"appliance_number_{self._key}", kind),
            instance=self._projection_instance,
            value=int(value) if float(value).is_integer() else value,
        )
        if self._pending_only():
            # Pending stash only: no routed dispatch, no sent
            # expectation.  Cloud only still refuses local stash.
            registry = peek_registry(
                getattr(self, "hass", None)
                or getattr(self.coordinator, "hass", None)
            )
            if registry is not None and registry.preference_for_local(
                _identity(self.coordinator)
            ).value == "cloud_only":
                raise HomeAssistantError(
                    "Cloud only is set for this device, so this "
                    "pending local setting was not stored"
                )
            try:
                await self._set_local(value)
            except (BleakError, ValueError, TimeoutError) as err:
                raise _control_error(err) from err
            return
        if await _dispatch(self, command, lambda: self._set_local(value)):
            return
        try:
            await self._set_local(value)
        except (BleakError, ValueError, TimeoutError) as err:
            raise _control_error(err) from err

    async def _set_local(self, value: float) -> None:
        coord = self.coordinator
        if self._key == "gear":
            await coord.async_set_gear(int(value))
        elif self._key == "auto_humidity":
            await coord.async_set_auto_humidity(int(value))
        elif self._key == "constant_temperature":
            await coord.async_set_constant_temp(target_temp=value)
        elif self._key == "shake_speed":
            coord.pending_shake_speed = int(value)
            if coord.shake_on:
                await coord.async_set_shake(True, speed=int(value))
            else:
                coord.async_set_updated_data(coord.snapshot())
        elif self._key == "shake_angle":
            coord.pending_shake_angle = int(value)
            if coord.shake_on:
                await coord.async_set_shake(True, angle=int(value))
            else:
                coord.async_set_updated_data(coord.snapshot())
        elif self._key == "timer_hour":
            await coord.async_set_timer_group(hour=int(value))
        elif self._key == "timer_minute":
            await coord.async_set_timer_group(minute=int(value))
        elif self._key == "delay_minutes":
            coord.pending_delay_minutes = int(value)
            if coord.delay_start is not None and coord.delay_start.is_on:
                await coord.async_set_delay_start(True, minutes=int(value))
            else:
                coord.async_set_updated_data(coord.snapshot())
        elif self._key == "keep_warm_minutes":
            coord.pending_keep_warm_minutes = int(value)
            if coord.keep_warm is not None and coord.keep_warm.is_keep_warm:
                await coord.async_set_keep_warm(True, minutes=int(value))
            else:
                coord.async_set_updated_data(coord.snapshot())
        elif self._key == "kettle_temperature":
            await coord.async_set_kettle_mode_temp(temp_c=int(value))
        elif self._key == "ice_size":
            await coord.async_set_ice_size(int(value))
        elif self._key == "custom_fog_level":
            await coord.async_set_h7161_custom("fog", level=int(value))
        elif self._key.startswith("custom_") and \
                self._key.endswith("_minutes"):
            await coord.async_set_h7161_custom(
                self._key.split("_")[1], minutes=int(value))
        elif self._key == "custom_voice_volume":
            await coord.async_set_h7161_custom(
                "voice", voice_volume=int(value))
        elif self._key == "gear_position_low":
            await coord.async_set_gear_position(low=int(value))
        elif self._key == "gear_position_high":
            await coord.async_set_gear_position(high=int(value))
        elif self._key.startswith("kettle_diy_"):
            slot = int(self._key.split("_")[2]) - 1
            await coord.async_set_kettle_diy_slot(slot, temp_c=int(value))
        elif self._key == "night_light_value":
            await coord.async_set_plug_night_light_value(int(value))
        elif self._key in _H5089_SCHEDULE_NUMBER_FIELDS:
            wake, field = _H5089_SCHEDULE_NUMBER_FIELDS[self._key]
            await coord.async_set_plug_night_light_schedule_field(
                wake=wake, field=field, value=int(value))


# --------------------------------------------------------------------------
# Switch: child lock, shake, constant temp, timer, delay, keep warm
# --------------------------------------------------------------------------

_SWITCH_NAMES = {
    "child_lock": "Child Lock",
    "shake": "Oscillation",
    "constant_temperature": "Constant Temperature",
    "timer": "Timer",
    "delay_start": "Delay Start",
    "keep_warm": "Keep Warm",
    "custom_lighting": "Custom Lighting",
    "custom_voice": "Custom Voice",
    "swing_leaf": "Swing Leaf",
    "rotate": "Rotate",
    "not_disturb": "Do Not Disturb",
    "indicator_light": "Indicator Light",
    "night_light_wake": "Night Light Wake",
    "night_light_sleep": "Night Light Sleep",
}


class GoveeApplianceControlSwitch(
    _ProjectionMixin, GoveeApplianceEntity, SwitchEntity
):
    def __init__(self, coordinator: GoveeApplianceCoordinator, key: str) -> None:
        super().__init__(coordinator, f"appliance_switch_{key}", _SWITCH_NAMES[key])
        self._key = key
        self._projection_instance = key
        self._projection_operation = f"appliance_switch_{key}"
        if self._key == "child_lock":
            self._attr_entity_category = EntityCategory.CONFIG
        if self._key == "indicator_light":
            self._attr_entity_category = EntityCategory.CONFIG
        if self._key in ("night_light_wake", "night_light_sleep"):
            self._attr_entity_category = EntityCategory.CONFIG

    def _value_supported(self, value: Any) -> bool:
        return type(value) is int and value in (0, 1)

    def _expected_kind(self, value: Any) -> CommandKind:
        if value == 1 and self._key in {"timer", "delay_start", "keep_warm"}:
            return CommandKind.TIMER
        if value == 1 and self._key == "constant_temperature":
            return CommandKind.HEATING
        return CommandKind.ABSOLUTE

    async def _execute_routed(self, command: RoutedCommand) -> None:
        self._require_routed_command(command)
        await self._set_local(bool(command.value))

    def _local_value(self) -> int | None:
        value = self._local_is_on()
        return None if value is None else (1 if value else 0)

    def _local_is_on(self) -> bool | None:
        coord = self.coordinator
        if self._key == "child_lock":
            return coord.child_lock
        if self._key == "shake":
            return coord.shake_on
        if self._key == "constant_temperature":
            return coord.constant_temp.is_open if coord.constant_temp else None
        if self._key == "timer":
            return coord.timer_group.enable if coord.timer_group else None
        if self._key == "delay_start":
            return coord.delay_start.is_on if coord.delay_start else None
        if self._key == "keep_warm":
            return coord.keep_warm.is_keep_warm if coord.keep_warm else None
        if self._key in ("custom_lighting", "custom_voice"):
            kind = self._key.split("_")[1]
            state = getattr(coord, "h7161_custom", {}).get(kind)
            return state.on if state is not None else None
        if self._key == "swing_leaf":
            swing = getattr(coord, "swing_leaf", None)
            return swing.enable if swing is not None else None
        if self._key == "rotate":
            return getattr(coord, "rotate_on", None)
        if self._key == "not_disturb":
            disturb = getattr(coord, "not_disturb", None)
            return disturb.enable if disturb is not None else None
        if self._key == "indicator_light":
            return getattr(coord, "indicator_light", None)
        if self._key in ("night_light_wake", "night_light_sleep"):
            state = getattr(coord, f"plug_{self._key}", None)
            if state is None:
                data = getattr(coord, "data", None) or {}
                state = data.get(f"plug_{self._key}")
            return bool(state["enable"]) if state else None
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self._key == "not_disturb":
            disturb = getattr(self.coordinator, "not_disturb", None)
            if disturb is not None:
                return {
                    "forever": disturb.forever,
                    "start": f"{disturb.start_hour:02d}:"
                             f"{disturb.start_min:02d}",
                    "end": f"{disturb.end_hour:02d}:"
                           f"{disturb.end_min:02d}",
                }
        if self._key in ("custom_lighting", "custom_voice"):
            kind = self._key.split("_")[1]
            state = getattr(self.coordinator, "h7161_custom", {}).get(kind)
            if state is not None:
                return {"minutes": state.minutes,
                        "leave_seconds": state.leave_seconds}
        return None

    @property
    def is_on(self) -> bool | None:
        projected = self._projected_value()
        if isinstance(projected, bool):
            return projected
        if projected in (0, 1):
            return bool(projected)
        return self._local_is_on()

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)

    @property
    def available(self) -> bool:
        return super().available or _cloud_available(self)

    async def _set(self, enabled: bool) -> None:
        if enabled and self._key in {"timer", "delay_start", "keep_warm"}:
            kind = CommandKind.TIMER
        elif enabled and self._key == "constant_temperature":
            kind = CommandKind.HEATING
        else:
            kind = CommandKind.ABSOLUTE
        command = RoutedCommand(
            operation=Operation(f"appliance_switch_{self._key}", kind),
            instance=self._key,
            value=1 if enabled else 0,
        )
        if await _dispatch(self, command, lambda: self._set_local(enabled)):
            return
        try:
            await self._set_local(enabled)
        except (BleakError, ValueError, TimeoutError) as err:
            raise _control_error(err) from err

    async def _set_local(self, enabled: bool) -> None:
        coord = self.coordinator
        if self._key == "child_lock":
            await coord.async_set_child_lock(enabled)
        elif self._key == "shake":
            await coord.async_set_shake(enabled)
        elif self._key == "constant_temperature":
            await coord.async_set_constant_temp(is_open=enabled)
        elif self._key == "timer":
            await coord.async_set_timer_group(enable=enabled)
        elif self._key == "delay_start":
            await coord.async_set_delay_start(enabled)
        elif self._key == "keep_warm":
            await coord.async_set_keep_warm(enabled)
        elif self._key in ("custom_lighting", "custom_voice"):
            await coord.async_set_h7161_custom(
                self._key.split("_")[1], on=enabled)
        elif self._key == "swing_leaf":
            await coord.async_set_swing_leaf(enable=enabled)
        elif self._key == "rotate":
            await coord.async_set_rotate(enabled)
        elif self._key == "not_disturb":
            await coord.async_set_not_disturb(enable=enabled)
        elif self._key == "indicator_light":
            await coord.async_set_indicator_light(enabled)
        elif self._key == "night_light_wake":
            await coord.async_set_plug_night_light_wake_enabled(enabled)
        elif self._key == "night_light_sleep":
            await coord.async_set_plug_night_light_sleep_enabled(enabled)


# --------------------------------------------------------------------------
# Sensor: air quality, filter, equipment status, read-only constant temp,
# current mode where no select is offered
# --------------------------------------------------------------------------


class GoveeApplianceControlSensor(GoveeApplianceEntity, SensorEntity):
    def __init__(self, coordinator: GoveeApplianceCoordinator, key: str) -> None:
        names = {
            "air_quality": "Air Quality",
            "filter": "Filter",
            "equipment_status": "Equipment Status",
            "constant_temperature": "Constant Temperature Target",
            "current_mode": "Current Mode",
            "water_level": "Water Level",
            "water_endurance": "Water Endurance",
            "dehumidifier_auto_stop": "Auto Stop",
            "dehumidifier_dry_seconds": "Dry Time",
        }
        super().__init__(coordinator, f"appliance_sensor_{key}", names[key])
        self._key = key
        if key == "filter":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = ["ok", "replace"]
        if key == "constant_temperature":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
        if key == "water_endurance":
            # enduranceMinute: minutes, no device class claimed.
            self._attr_native_unit_of_measurement = "min"
        if key in ("dehumidifier_auto_stop", "dehumidifier_dry_seconds"):
            self._attr_native_unit_of_measurement = "s"
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> Any:
        coord = self.coordinator
        if self._key == "air_quality":
            if coord.air_quality is not None:
                return coord.air_quality.air_value
            return coord.air_quality_value
        if self._key == "filter":
            if coord.filter_state is None:
                return None
            return "replace" if coord.filter_state.needs_replacement else "ok"
        if self._key == "equipment_status":
            return coord.equipment_status
        if self._key == "constant_temperature":
            return (coord.constant_temp.target_temp_raw / 100
                    if coord.constant_temp else None)
        if self._key == "current_mode":
            return coord.mode_state.mode if coord.mode_state else None
        if self._key == "water_level":
            # Raw waterVield byte: APK drives a progress bar with it
            # and defaults 100, but attaches no unit; none claimed.
            water = getattr(coord, "water_level", None)
            return water.water_vield_raw if water is not None else None
        if self._key == "water_endurance":
            water = getattr(coord, "water_level", None)
            return water.endurance_minutes if water is not None else None
        if self._key == "dehumidifier_auto_stop":
            state = getattr(coord, "dehumidifier_state", None)
            return state.auto_stop_seconds if state is not None else None
        if self._key == "dehumidifier_dry_seconds":
            state = getattr(coord, "dehumidifier_state", None)
            return state.dry_seconds if state is not None else None
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        coord = self.coordinator
        if self._key == "air_quality" and coord.air_quality is not None:
            return {
                "air_status": coord.air_quality.air_status,
                "percent_value": coord.air_quality.percent_value,
            }
        if self._key == "filter" and coord.filter_state is not None:
            return {"filter_values": list(coord.filter_state.values)}
        if self._key == "constant_temperature" and coord.constant_temp:
            return {
                "is_open": coord.constant_temp.is_open,
                "target_is_fahrenheit":
                    coord.constant_temp.target_is_fahrenheit,
            }
        if self._key == "water_level":
            water = getattr(coord, "water_level", None)
            if water is not None:
                # WaterBean.LITTER_WATER=10 low-water threshold.
                return {"low_water": water.water_vield_raw <= 10,
                        "endurance_minutes": water.endurance_minutes}
        return None


# --------------------------------------------------------------------------
# Binary sensor: H7151 device/run state (read-only)
# --------------------------------------------------------------------------

_BINARY_SPECS: dict[str, tuple[str, str, str | None, bool]] = {
    # key -> (name, state source, device class, diagnostic)
    "dehumidifier_dry": ("Dry", "state", None, False),
    "compressor_working": ("Compressor Working", "state", "running", False),
    "fan_working": ("Fan Working", "state", "running", False),
    "water_pipe_connected": ("Water Pipe Connected", "state",
                             "connectivity", False),
    "drainage": ("Drainage", "state", None, False),
    "dehumidifier_clean": ("Clean", "run", None, True),
    "dehumidifier_defrost": ("Defrost", "run", None, True),
    "dehumidifier_auto_mode_off": ("Auto Mode Off", "run", None, True),
    "water_full": ("Water Full", "run", "problem", False),
    "high_temp_protect": ("High Temperature Protection", "run",
                          "problem", True),
    "long_time_protect": ("Long Time Protection", "run", "problem", True),
    "low_temp_protect": ("Low Temperature Protection", "run",
                         "problem", True),
    "coil_error": ("Coil Error", "run", "problem", True),
    "temp_sensor_error": ("Temperature Sensor Error", "run",
                          "problem", True),
    "pipe_error": ("Pipe Error", "run", "problem", True),
    "water_pump_error": ("Water Pump Error", "run", "problem", True),
}
_BINARY_FIELDS = {
    "dehumidifier_dry": "dry",
    "dehumidifier_clean": "clean",
    "dehumidifier_defrost": "defrost",
    "dehumidifier_auto_mode_off": "auto_mode_off",
}
_BINARY_CLASSES = {
    "running": BinarySensorDeviceClass.RUNNING,
    "connectivity": BinarySensorDeviceClass.CONNECTIVITY,
    "problem": BinarySensorDeviceClass.PROBLEM,
}


class GoveeApplianceBinarySensor(GoveeApplianceEntity, BinarySensorEntity):
    """One read-only H7151 DeviceState/RunState boolean."""

    def __init__(self, coordinator: GoveeApplianceCoordinator, key: str) -> None:
        name, source, device_class, diagnostic = _BINARY_SPECS[key]
        super().__init__(coordinator, f"appliance_binary_{key}", name)
        self._key = key
        self._source = source
        if device_class in _BINARY_CLASSES:
            self._attr_device_class = _BINARY_CLASSES[device_class]
        if diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        coord = self.coordinator
        state = getattr(
            coord,
            "dehumidifier_state" if self._source == "state"
            else "dehumidifier_run",
            None,
        )
        if state is None:
            return None
        return bool(getattr(state, _BINARY_FIELDS.get(self._key, self._key)))


def appliance_binary_sensor_entities(
    coordinator: GoveeApplianceCoordinator,
) -> list[GoveeApplianceBinarySensor]:
    if "dehumidifier_state" not in appliance_features(coordinator.model):
        return []
    return [GoveeApplianceBinarySensor(coordinator, key)
            for key in _BINARY_SPECS]


# --------------------------------------------------------------------------
# Per-platform factories (called from select/number/switch/sensor setup)
# --------------------------------------------------------------------------


def appliance_select_entities(
    coordinator: GoveeApplianceCoordinator,
) -> list[Any]:
    entities: list[Any] = []
    if "mode" in appliance_features(coordinator.model):
        entities.append(GoveeApplianceModeSelect(coordinator))
    if "swing_leaf" in appliance_features(coordinator.model):
        entities.append(GoveeApplianceOptionSelect(coordinator, "swing_speed"))
        entities.append(
            GoveeApplianceOptionSelect(coordinator, "swing_wind_area"))
    return entities


def appliance_number_entities(
    coordinator: GoveeApplianceCoordinator,
) -> list[GoveeApplianceNumber]:
    features = appliance_features(coordinator.model)
    keys: list[str] = []
    if "gear" in features:
        keys.append("gear")
    if "auto_humidity" in features:
        keys.append("auto_humidity")
    if "constant_temp" in features:
        keys.append("constant_temperature")
    if coordinator.family is not None \
            and coordinator.family.family == "fan_h7105":
        keys.extend(["shake_speed", "shake_angle"])
    if "timer" in features:
        keys.extend(["timer_hour", "timer_minute"])
    if "delay_start" in features:
        keys.append("delay_minutes")
    if "keep_warm" in features:
        keys.append("keep_warm_minutes")
    if "kettle_mode_temp" in features:
        keys.append("kettle_temperature")
    if "ice_size" in features:
        keys.append("ice_size")
    if "h7161_custom" in features:
        keys.extend([
            "custom_fog_level", "custom_fog_minutes",
            "custom_lighting_minutes", "custom_voice_minutes",
            "custom_voice_volume",
        ])
    if "gear_position" in features:
        keys.extend(["gear_position_low", "gear_position_high"])
    if "kettle_diy" in features:
        keys.extend(f"kettle_diy_{slot}_temperature" for slot in (1, 2, 3, 4))
    if coordinator.model == "H5089":
        # Plug models carry no appliance_features; the H5089
        # night-light value setter + readback are evidenced in
        # plug_protocol (33 1B 01 02 <value>, reply body [1, on, value]).
        keys.append("night_light_value")
        keys.extend(_H5089_SCHEDULE_NUMBER_FIELDS)
    return [GoveeApplianceNumber(coordinator, key) for key in keys]


def appliance_switch_entities(
    coordinator: GoveeApplianceCoordinator,
) -> list[GoveeApplianceControlSwitch]:
    """Extra switches beyond the existing appliance power/plug switch."""
    features = appliance_features(coordinator.model)
    keys: list[str] = []
    if "child_lock" in features:
        keys.append("child_lock")
    if "shake" in features:
        keys.append("shake")
    if "constant_temp" in features:
        keys.append("constant_temperature")
    if "timer" in features:
        keys.append("timer")
    if "delay_start" in features:
        keys.append("delay_start")
    if "keep_warm" in features:
        keys.append("keep_warm")
    if "h7161_custom" in features:
        keys.extend(["custom_lighting", "custom_voice"])
    if "swing_leaf" in features:
        keys.append("swing_leaf")
    if "rotate" in features:
        keys.append("rotate")
    if "not_disturb" in features:
        keys.append("not_disturb")
    if "indicator_light" in features:
        keys.append("indicator_light")
    if coordinator.model == "H5089":
        # Wake/sleep enable toggles; every other payload field is
        # preserved from a fresh device read (experimental).
        keys.extend(["night_light_wake", "night_light_sleep"])
    return [GoveeApplianceControlSwitch(coordinator, key) for key in keys]


def appliance_sensor_entities(
    coordinator: GoveeApplianceCoordinator,
) -> list[GoveeApplianceControlSensor]:
    """Extra sensors beyond work status / water temperature / plug power."""
    features = appliance_features(coordinator.model)
    keys: list[str] = []
    if "air_quality" in features:
        keys.append("air_quality")
    if "filter" in features:
        keys.append("filter")
    if "constant_temp_read" in features:
        keys.append("constant_temperature")
    if "equipment_status" in features and "ice_size" not in features:
        # Ice makers already expose work status from the same cmd 0x19 byte.
        keys.append("equipment_status")
    if "gear" in features and "mode" not in features \
            and coordinator.family is not None \
            and coordinator.family.family == "purifier_h7126":
        keys.append("current_mode")
    if "water_level" in features:
        keys.extend(["water_level", "water_endurance"])
    if "dehumidifier_state" in features:
        keys.extend(["dehumidifier_auto_stop", "dehumidifier_dry_seconds"])
    return [GoveeApplianceControlSensor(coordinator, key) for key in keys]


def appliance_control_entities(
    coordinator: GoveeApplianceCoordinator,
) -> dict[str, list[Any]]:
    """All control entities grouped by platform name."""
    return {
        "select": appliance_select_entities(coordinator),
        "number": appliance_number_entities(coordinator),
        "switch": appliance_switch_entities(coordinator),
        "sensor": appliance_sensor_entities(coordinator),
        "binary_sensor": appliance_binary_sensor_entities(coordinator),
    }
