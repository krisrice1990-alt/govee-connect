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

from typing import Any

from bleak.exc import BleakError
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
    GoveeApplianceCoordinator,
    appliance_features,
    controllable_modes,
)
from .appliance_entity import GoveeApplianceEntity
from .appliance_family_protocol import InsufficientEvidenceError
from .const import DOMAIN
from .routing import (
    CommandKind,
    DeviceIdentity,
    Operation,
    Route,
    RouteCommandError,
    RoutedCommand,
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
    via cloud after an uncertain local outcome.
    """
    coordinator = entity.coordinator
    adapter = local_adapter(
        Route.BLUETOOTH,
        lambda _command: local_fn(),
        available=lambda: bool(getattr(coordinator, "last_update_success", True)),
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
    projection (de-duplicated, so stale re-emissions cannot snap the
    entity back), and an executable capability-qualified adapter for
    this feature is registered under the device identity (R5).
    Entity IDs are untouched.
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

    def _note_local_report(self) -> None:
        hass = self._hass()
        if hass is None or not getattr(
            self.coordinator, "last_update_success", True
        ):
            return
        registry = peek_registry(hass)
        if registry is None:
            return
        value = self._local_value()
        if value is None:
            return
        if not hasattr(self, "_last_noted_local"):
            self._last_noted_local = {}
        registry.note_local_report(
            _identity(self.coordinator),
            {self._projection_instance: value},
            route=Route.BLUETOOTH,
            last_noted=self._last_noted_local,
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
            supports=lambda command: (
                command.operation.name == self._projection_operation
            ),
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

    async def _execute_routed(self, command: RoutedCommand) -> None:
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
        if key in ("constant_temperature", "kettle_temperature"):
            self._attr_device_class = NumberDeviceClass.TEMPERATURE
        # Constant-temperature target and its on/off switch share a
        # key name but not a meaning; keep their projection
        # instances apart (the switch keeps "constant_temperature").
        self._projection_instance = (
            "target_temperature" if key == "constant_temperature" else key
        )
        self._projection_operation = f"appliance_number_{key}"

    async def _execute_routed(self, command: RoutedCommand) -> None:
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
            if self._key in {"timer_hour", "timer_minute", "delay_minutes", "keep_warm_minutes"}
            else CommandKind.HEATING
            if self._key in {"constant_temperature", "kettle_temperature"}
            else CommandKind.ABSOLUTE
        )
        command = RoutedCommand(
            operation=Operation(f"appliance_number_{self._key}", kind),
            instance=self._projection_instance,
            value=int(value) if float(value).is_integer() else value,
        )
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
}


class GoveeApplianceControlSwitch(
    _ProjectionMixin, GoveeApplianceEntity, SwitchEntity
):
    def __init__(self, coordinator: GoveeApplianceCoordinator, key: str) -> None:
        super().__init__(coordinator, f"appliance_switch_{key}", _SWITCH_NAMES[key])
        self._key = key
        self._projection_instance = key
        self._projection_operation = f"appliance_switch_{key}"
        if key == "child_lock":
            self._attr_entity_category = EntityCategory.CONFIG

    async def _execute_routed(self, command: RoutedCommand) -> None:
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
        }
        super().__init__(coordinator, f"appliance_sensor_{key}", names[key])
        self._key = key
        if key == "filter":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = ["ok", "replace"]
        if key == "constant_temperature":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE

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
        return None


# --------------------------------------------------------------------------
# Per-platform factories (called from select/number/switch/sensor setup)
# --------------------------------------------------------------------------


def appliance_select_entities(
    coordinator: GoveeApplianceCoordinator,
) -> list[GoveeApplianceModeSelect]:
    if "mode" in appliance_features(coordinator.model):
        return [GoveeApplianceModeSelect(coordinator)]
    return []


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
    }
