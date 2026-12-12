"""Cloud-lane entities, created from reported capabilities only."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.light import ATTR_BRIGHTNESS, ATTR_COLOR_TEMP_KELVIN, ATTR_EFFECT, ATTR_RGB_COLOR, ColorMode, LightEntity, LightEntityFeature
from homeassistant.components.number import NumberEntity
from homeassistant.components.select import SelectEntity
from homeassistant.components.sensor import SensorEntity
from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .cloud_api import (
    Capability,
    CloudDevice,
    CloudApiError,
    CloudDevice,
    brightness_ha_to_pct,
    brightness_pct_to_ha,
    entity_specs,
    rgb_int_to_tuple,
    rgb_tuple_to_int,
    state_scalar,
)
from .cloud_coordinator import GoveeCloudCoordinator
from .routing import (
    CommandKind,
    Operation,
    Route,
    RouteCommandError,
    RoutedCommand,
)
from .unified_routing import cloud_adapter

_LOGGER = logging.getLogger(__name__)


class _CloudEntity(CoordinatorEntity[GoveeCloudCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: GoveeCloudCoordinator, device: CloudDevice, instance: str, name: str | None) -> None:
        super().__init__(coordinator)
        self._device_id = device.device
        self._instance = instance
        self._attr_name = name
        self._attr_unique_id = f"cloud_{device.device}_{instance}"
        self._attr_device_info = coordinator.device_info(device)

    @property
    def device(self) -> CloudDevice | None:
        return self.coordinator.devices.get(self._device_id)

    @property
    def available(self) -> bool:
        device = self.device
        return super().available and device is not None and device.online is not False

    @property
    def _value(self) -> Any:
        device = self.device
        return device.state.get(self._instance) if device else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        device = self.device
        if device is None:
            return None
        router = self.coordinator.router_for(device)
        return {
            "govee_connection_preference": router.preference.value,
            "govee_active_route": (
                router.last_decision.route.value if router.last_decision else "cloud"
            ),
            "govee_merged_verified_device": router.merged,
        }

    async def _control(self, capability: Capability, value: Any) -> None:
        device = self.device
        if device is None:
            raise HomeAssistantError("Cloud device is no longer available")
        # Route through the per-device router even for cloud-only
        # devices: preference enforcement, outcome classification and
        # live diagnostics are the same code path as merged devices.
        # Merged devices have no cloud entities (one entity set), so
        # this path only serves cloud-only/labelled-fallback devices.
        kind = CommandKind.ABSOLUTE
        instance = capability.instance.lower()
        if "timer" in instance or "delay" in instance:
            kind = CommandKind.TIMER
        elif "temperature" in instance and value not in (0, False):
            kind = CommandKind.HEATING
        elif (
            capability.instance == "powerSwitch"
            and value in (1, True)
            and not device.is_light
        ):
            kind = CommandKind.APPLIANCE_START
        command = RoutedCommand(
            operation=Operation(f"cloud_{capability.instance}", kind),
            instance=capability.instance,
            value=value,
            confirmed_state={capability.instance: value},
        )
        router = self.coordinator.router_for(device)
        try:
            await router.async_execute(
                command, {Route.CLOUD: cloud_adapter(self.coordinator, device)}
            )
        except RouteCommandError as err:
            raise HomeAssistantError(str(err)) from err
        except CloudApiError as err:
            raise HomeAssistantError(str(err)) from err


class GoveeCloudLight(_CloudEntity, LightEntity):
    def __init__(self, coordinator: GoveeCloudCoordinator, device: CloudDevice) -> None:
        super().__init__(coordinator, device, "powerSwitch", None)
        modes: set[ColorMode] = set()
        if device.capability("colorRgb"):
            modes.add(ColorMode.RGB)
        if device.capability("colorTemperatureK"):
            modes.add(ColorMode.COLOR_TEMP)
        if not modes and device.capability("brightness"):
            modes.add(ColorMode.BRIGHTNESS)
        self._attr_supported_color_modes = modes or {ColorMode.ONOFF}
        ct = device.capability("colorTemperatureK")
        if ct and ct.range:
            self._attr_min_color_temp_kelvin = int(ct.range[0])
            self._attr_max_color_temp_kelvin = int(ct.range[1])
        scene = device.capability("lightScene") or device.capability("workMode")
        if scene and scene.option_names:
            self._attr_supported_features = LightEntityFeature.EFFECT
            self._attr_effect_list = scene.option_names
            self._scene_capability = scene
        else:
            self._scene_capability = None

    @property
    def is_on(self) -> bool | None:
        value = self._value
        return bool(value) if isinstance(value, (int, bool)) else None

    @property
    def brightness(self) -> int | None:
        device = self.device
        return brightness_pct_to_ha(device.state.get("brightness")) if device else None

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        device = self.device
        return rgb_int_to_tuple(device.state.get("colorRgb")) if device else None

    @property
    def color_temp_kelvin(self) -> int | None:
        device = self.device
        value = device.state.get("colorTemperatureK") if device else None
        return int(value) if isinstance(value, (int, float)) else None

    @property
    def color_mode(self) -> ColorMode | None:
        if ColorMode.RGB in self._attr_supported_color_modes and self.rgb_color:
            return ColorMode.RGB
        if ColorMode.COLOR_TEMP in self._attr_supported_color_modes and self.color_temp_kelvin:
            return ColorMode.COLOR_TEMP
        return next(iter(self._attr_supported_color_modes), ColorMode.ONOFF)

    @property
    def effect(self) -> str | None:
        if self._scene_capability is None or self.device is None:
            return None
        return self._scene_capability.option_name_for_value(
            state_scalar(self.device.state.get(self._scene_capability.instance))
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        device = self.device
        if device is None:
            raise HomeAssistantError("Cloud device is no longer available")
        if self.is_on is False and (cap := device.capability("powerSwitch")):
            await self._control(cap, 1)
        if ATTR_EFFECT in kwargs and self._scene_capability is not None:
            await self._control(self._scene_capability, self._scene_capability.option_value(kwargs[ATTR_EFFECT]))
            return
        if ATTR_RGB_COLOR in kwargs and (cap := device.capability("colorRgb")):
            await self._control(cap, rgb_tuple_to_int(kwargs[ATTR_RGB_COLOR]))
        elif ATTR_COLOR_TEMP_KELVIN in kwargs and (cap := device.capability("colorTemperatureK")):
            await self._control(cap, int(kwargs[ATTR_COLOR_TEMP_KELVIN]))
        if ATTR_BRIGHTNESS in kwargs and (cap := device.capability("brightness")):
            await self._control(cap, brightness_ha_to_pct(kwargs[ATTR_BRIGHTNESS]))
        if not kwargs and self.is_on is not False and (cap := device.capability("powerSwitch")):
            await self._control(cap, 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        device = self.device
        if device and (cap := device.capability("powerSwitch")):
            await self._control(cap, 0)


class GoveeCloudSwitch(_CloudEntity, SwitchEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        self._capability = spec.capability

    @property
    def is_on(self) -> bool | None:
        value = self._value
        return bool(value) if isinstance(value, (int, bool)) else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._control(self._capability, 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._control(self._capability, 0)


class GoveeCloudNumber(_CloudEntity, NumberEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        self._capability = spec.capability
        minimum, maximum, step = spec.capability.range
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_step = step

    @property
    def native_value(self) -> float | None:
        value = state_scalar(self._value)
        return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None

    async def async_set_native_value(self, value: float) -> None:
        await self._control(self._capability, int(value) if float(value).is_integer() else value)


class GoveeCloudSelect(_CloudEntity, SelectEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        self._capability = spec.capability
        self._attr_options = spec.capability.option_names

    @property
    def current_option(self) -> str | None:
        return self._capability.option_name_for_value(state_scalar(self._value))

    async def async_select_option(self, option: str) -> None:
        await self._control(self._capability, self._capability.option_value(option))


class GoveeCloudSensor(_CloudEntity, SensorEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        if "humidity" in spec.instance.lower() or "battery" in spec.instance.lower():
            self._attr_native_unit_of_measurement = "%"

    @property
    def native_value(self) -> Any:
        value = state_scalar(self._value)
        return value if isinstance(value, (int, float, str)) and not isinstance(value, bool) else None


_PLATFORM_CLASSES = {
    "light": lambda coord, dev, spec: GoveeCloudLight(coord, dev),
    "switch": GoveeCloudSwitch,
    "number": GoveeCloudNumber,
    "select": GoveeCloudSelect,
    "sensor": GoveeCloudSensor,
}


def async_setup_cloud_platform(
    platform: str,
    hass: HomeAssistant,
    entry: Any,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: GoveeCloudCoordinator = entry.runtime_data
    added_keys: set[tuple[str, str]] = set()

    def _entities_for(devices: list[CloudDevice]) -> list[Any]:
        entities = []
        for device in devices:
            for spec in entity_specs(device):
                if spec.platform != platform:
                    continue
                key = (device.device, spec.instance)
                if key in added_keys:
                    continue
                added_keys.add(key)
                entities.append(_PLATFORM_CLASSES[spec.platform](coordinator, device, spec))
        return entities

    async_add_entities(_entities_for(list(coordinator.devices.values())))
    # Devices appearing later (new account device, local entry removed,
    # fallback enabled) get entities without a reload. Devices that yield
    # to a local entry stay registered but become unavailable, because
    # _CloudEntity.available checks coordinator.devices.
    coordinator.register_new_device_callback(
        lambda devices: async_add_entities(_entities_for(devices))
    )
