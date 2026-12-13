"""Experimental H5127/H5129 settings entities.

Frames are traced APK grammar (``apk_trace_protocol``) sent over
the shared Govee control characteristics by
``passive_sensor_coordinator`` with read-first + readback guards.
Nothing here is hardware-proven in this project; entities are
config-category, carry that label in their attributes, and show
unknown until a device readback fills ``settings_state``.
"""

from __future__ import annotations

from typing import Any

from bleak.exc import BleakError
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.components.select import SelectEntity
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.exceptions import HomeAssistantError

from .appliance_entity import GoveePassiveSensorEntity
from .passive_sensor_coordinator import GoveePassiveSensorCoordinator

_ATTRS = {
    "experimental": True,
    "hardware_proven": False,
    "evidence": "APK-traced frame grammar; state from device readback only",
}


class _SettingsEntity(GoveePassiveSensorEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: GoveePassiveSensorCoordinator,
                 key: str, name: str) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_name = name
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            f"_settings_{key}")
        self._attr_device_info = coordinator.device_info

    @property
    def available(self) -> bool:
        # Settings use an on-demand GATT session, so they stay
        # usable while advertisement state is stale/unknown.
        return self.coordinator.last_update_success

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return dict(_ATTRS)

    def _value(self) -> Any:
        return self.coordinator.settings_state.get(self._key)


class GoveeSensorSettingSwitch(_SettingsEntity, SwitchEntity):
    @property
    def is_on(self) -> bool | None:
        value = self._value()
        return value if isinstance(value, bool) else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)

    async def _set(self, on: bool) -> None:
        try:
            if self._key == "only_identify_human":
                await self.coordinator.async_set_h5127_only_identify_human(on)
            elif self._key == "light_sensor_switch":
                await self.coordinator.async_set_h5129_light_sensor_switch(on)
            else:  # pragma: no cover - factory only creates these
                raise ValueError(self._key)
        except (BleakError, ValueError, TimeoutError) as err:
            raise HomeAssistantError(str(err)) from err


class GoveeSensorSettingNumber(_SettingsEntity, NumberEntity):
    _attr_mode = NumberMode.BOX
    _attr_native_step = 1

    def __init__(self, coordinator, key, name, minimum, maximum):
        super().__init__(coordinator, key, name)
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum

    @property
    def native_value(self) -> float | None:
        value = self._value()
        return float(value) if type(value) is int else None

    async def async_set_native_value(self, value: float) -> None:
        if int(value) != value:
            raise HomeAssistantError("setting value must be a whole number")
        try:
            if self._key == "radar_sensitivity":
                await self.coordinator.async_set_h5127_radar_sensitivity(
                    int(value))
            elif self._key.startswith("te_range_"):
                await self.coordinator.async_set_h5127_te_range_field(
                    self._key, int(value))
            else:
                await self.coordinator.async_set_h5127_config_param(
                    self._key, int(value))
        except (BleakError, ValueError, TimeoutError) as err:
            raise HomeAssistantError(str(err)) from err


class GoveeH5129DistanceLevelSelect(_SettingsEntity, SelectEntity):
    _attr_options = ["Level 0", "Level 1", "Level 2"]

    def __init__(self, coordinator):
        super().__init__(coordinator, "distance_level",
                         "Motion Distance Level")

    @property
    def current_option(self) -> str | None:
        value = self._value()
        return f"Level {value}" if value in (0, 1, 2) else None

    async def async_select_option(self, option: str) -> None:
        if option not in self._attr_options:
            raise HomeAssistantError(f"unknown distance level {option!r}")
        try:
            await self.coordinator.async_set_h5129_distance_level(
                int(option.rsplit(" ", 1)[1]))
        except (BleakError, ValueError, TimeoutError) as err:
            raise HomeAssistantError(str(err)) from err


def sensor_setting_switch_entities(coordinator):
    if coordinator.model == "H5127":
        return [GoveeSensorSettingSwitch(
            coordinator, "only_identify_human", "Only Identify Human")]
    if coordinator.model == "H5129":
        return [GoveeSensorSettingSwitch(
            coordinator, "light_sensor_switch", "Light Sensor")]
    return []


def sensor_setting_number_entities(coordinator):
    if coordinator.model != "H5127":
        return []
    # Raw wire ranges only: no unit/UI range is traced for these.
    # Config triple and te-range fields are unsigned BE16
    # (H5127ParseUtils, investigation 2026-12-13).
    return [
        GoveeSensorSettingNumber(
            coordinator, "radar_sensitivity", "Radar Sensitivity", 0, 255),
        GoveeSensorSettingNumber(
            coordinator, "check_distance", "Check Distance (raw)",
            0, 65535),
        GoveeSensorSettingNumber(
            coordinator, "no_human_judge_time",
            "No-Human Judge Time (raw)", 0, 65535),
        GoveeSensorSettingNumber(
            coordinator, "has_human_judge_time",
            "Has-Human Judge Time (raw)", 0, 65535),
        GoveeSensorSettingNumber(
            coordinator, "te_range_field_1",
            "Target Exclusion Range Field 1 (raw)", 0, 65535),
        GoveeSensorSettingNumber(
            coordinator, "te_range_field_2",
            "Target Exclusion Range Field 2 (raw)", 0, 65535),
    ]


def sensor_setting_select_entities(coordinator):
    if coordinator.model != "H5129":
        return []
    return [GoveeH5129DistanceLevelSelect(coordinator)]
