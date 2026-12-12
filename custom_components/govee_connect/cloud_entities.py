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
        return (
            super().available
            and device is not None
            and device.online is not False
            and self._live_capability() is not None
        )

    def _live_capability(self) -> Capability | None:
        """The capability as currently reported, reconciled (M4).

        Specs are frozen at creation; rediscovery may change or drop
        a capability.  A dropped/duplicated instance makes the entity
        unavailable and its control refuse, instead of writing a
        stale grammar.  The light's instance is powerSwitch.
        """
        device = self.device
        if device is None:
            return None
        matches = [c for c in device.capabilities if c.instance == self._instance]
        return matches[0] if len(matches) == 1 else None

    def _require_live(self) -> Capability:
        cap = self._live_capability()
        if cap is None:
            raise HomeAssistantError(
                f"Cloud device no longer reports {self._instance}"
            )
        return cap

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
        live = [c for c in device.capabilities if c.instance == capability.instance]
        if len(live) != 1:
            raise HomeAssistantError(
                f"Cloud device no longer reports a single {capability.instance} capability"
            )
        capability = live[0]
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
        # Validate every requested attribute BEFORE any write (H8):
        # a missing capability is an error, never silently ignored
        # after a partial write, and unknown/stale power state still
        # sends powerSwitch (only a known-on light may skip it).
        writes: list[tuple[Capability, Any]] = []
        power = device.capability("powerSwitch")
        if self.is_on is not True:
            if power is None:
                raise HomeAssistantError(
                    "Cloud light does not report a powerSwitch capability"
                )
            writes.append((power, 1))
        if ATTR_EFFECT in kwargs:
            if self._scene_capability is None:
                raise HomeAssistantError(
                    "Cloud light does not report a scene capability"
                )
            try:
                scene_value = self._scene_capability.option_value(kwargs[ATTR_EFFECT])
            except ValueError as err:
                raise HomeAssistantError(str(err)) from err
            writes.append((self._scene_capability, scene_value))
        else:
            if ATTR_RGB_COLOR in kwargs and ATTR_COLOR_TEMP_KELVIN in kwargs:
                raise HomeAssistantError(
                    "RGB colour and colour temperature cannot both be set"
                )
            if ATTR_RGB_COLOR in kwargs:
                cap = device.capability("colorRgb")
                if cap is None:
                    raise HomeAssistantError(
                        "Cloud light does not report a colorRgb capability"
                    )
                writes.append((cap, rgb_tuple_to_int(kwargs[ATTR_RGB_COLOR])))
            elif ATTR_COLOR_TEMP_KELVIN in kwargs:
                cap = device.capability("colorTemperatureK")
                if cap is None:
                    raise HomeAssistantError(
                        "Cloud light does not report a colorTemperatureK capability"
                    )
                writes.append((cap, int(kwargs[ATTR_COLOR_TEMP_KELVIN])))
            if ATTR_BRIGHTNESS in kwargs:
                cap = device.capability("brightness")
                if cap is None:
                    raise HomeAssistantError(
                        "Cloud light does not report a brightness capability"
                    )
                writes.append((cap, brightness_ha_to_pct(kwargs[ATTR_BRIGHTNESS])))
        if not writes:
            # Known-on, nothing else requested: still send powerSwitch
            # rather than fake success with zero writes.
            if power is None:
                raise HomeAssistantError(
                    "Cloud light does not report a powerSwitch capability"
                )
            writes.append((power, 1))
        for cap, value in writes:
            await self._control(cap, value)

    async def async_turn_off(self, **kwargs: Any) -> None:
        device = self.device
        if device is None:
            raise HomeAssistantError("Cloud device is no longer available")
        cap = device.capability("powerSwitch")
        if cap is None:
            # Never fake success (H8).
            raise HomeAssistantError(
                "Cloud light does not report a powerSwitch capability"
            )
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
        await self._control(self._require_live(), 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._control(self._require_live(), 0)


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
        await self._control(self._require_live(), int(value) if float(value).is_integer() else value)


class GoveeCloudSelect(_CloudEntity, SelectEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        self._capability = spec.capability
        self._attr_options = spec.capability.option_names

    @property
    def options(self) -> list[str]:
        cap = self._live_capability()
        return cap.option_names if cap is not None else []

    @property
    def current_option(self) -> str | None:
        cap = self._live_capability() or self._capability
        return cap.option_name_for_value(state_scalar(self._value))

    async def async_select_option(self, option: str) -> None:
        cap = self._require_live()
        await self._control(cap, cap.option_value(option))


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
    def _on_new_devices(devices: list[CloudDevice]) -> None:
        async_add_entities(_entities_for(devices))

    coordinator.register_new_device_callback(_on_new_devices)
    # Lifecycle (M7): platform reload must not stack callbacks on the
    # coordinator; unregister exactly this platform's callback.
    unregister = getattr(coordinator, "unregister_new_device_callback", None)
    if unregister is not None and hasattr(entry, "async_on_unload"):
        entry.async_on_unload(lambda: unregister(_on_new_devices))
