"""Entities for H5196/H5199 local-BLE meat thermometers.

App-traced, hardware-unverified; names carry no proof claim and
diagnostic entities are labelled as such.  H5196 gets probe 1
only, H5199 probes 1-2 (model override in h5199_ble_protocol).
Volume/auto-reduce entities are deliberately absent: their
BbqFucSupport firmware gates do not pass for these SKUs.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.components.select import SelectEntity
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory, UnitOfTemperature
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .h5199_ble_protocol import PreWarning, TemperatureUnit, probes_for_model
from .h5199_coordinator import H5199Coordinator


class _Base(CoordinatorEntity[H5199Coordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: H5199Coordinator, suffix: str,
                 name: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_{suffix}"
        )
        self._attr_device_info = coordinator.device_info
        self._attr_name = name

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and super().available


class _ProbeSensor(_Base, SensorEntity):
    def __init__(self, coordinator, probe: int, kind: str) -> None:
        labels = {
            "inner": f"Probe {probe} inner temperature",
            "ambient": f"Probe {probe} ambient temperature",
            "battery": f"Probe {probe} battery",
            "remain": f"Probe {probe} remaining time",
        }
        super().__init__(coordinator, f"probe{probe}_{kind}", labels[kind])
        self._probe, self._kind = probe, kind
        if kind in ("inner", "ambient"):
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif kind == "battery":
            self._attr_device_class = SensorDeviceClass.BATTERY
            self._attr_native_unit_of_measurement = "%"
            self._attr_state_class = SensorStateClass.MEASUREMENT
        else:
            self._attr_native_unit_of_measurement = "min"
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> float | int | None:
        state = self.coordinator.state
        if self._kind == "remain":
            remain = state.remain_time.get(self._probe)
            return None if remain is None else remain[0] * 60 + remain[1]
        if not state.probe_fresh(self._probe):
            return None
        probe = state.probes.get(self._probe)
        if probe is None or not probe.connected:
            return None
        return {
            "inner": probe.inner_c,
            "ambient": probe.ambient_c,
            "battery": probe.battery_pct,
        }[self._kind]


class _VersionSensor(_Base, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key: str, name: str) -> None:
        super().__init__(coordinator, f"{key}_version", name)
        self._key = key

    @property
    def native_value(self) -> str | None:
        return self.coordinator.state.versions.get(self._key) or None


class _ProbeBinary(_Base, BinarySensorEntity):
    def __init__(self, coordinator, probe: int, kind: str) -> None:
        labels = {
            "connected": f"Probe {probe} connected",
            "inner_alarm": f"Probe {probe} inner alarm",
            "ambient_alarm": f"Probe {probe} ambient alarm",
            "low_battery": f"Probe {probe} low battery",
        }
        super().__init__(coordinator, f"probe{probe}_{kind}", labels[kind])
        self._probe, self._kind = probe, kind
        if kind == "connected":
            self._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
        elif kind == "low_battery":
            self._attr_device_class = BinarySensorDeviceClass.BATTERY
        else:
            self._attr_device_class = BinarySensorDeviceClass.PROBLEM

    @property
    def is_on(self) -> bool | None:
        if not self.coordinator.state.probe_fresh(self._probe):
            return None
        probe = self.coordinator.state.probes.get(self._probe)
        if probe is None:
            return None
        return getattr(probe, self._kind)


class _BuzzerSwitch(_Base, SwitchEntity):
    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "buzzer", "Buzzer")

    @property
    def is_on(self) -> bool | None:
        return self.coordinator.state.buzzer_on

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_buzzer(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_buzzer(False)


class _PreWarnSwitch(_Base, SwitchEntity):
    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "pre_warning", "Pre-warning")

    @property
    def is_on(self) -> bool | None:
        pre = self.coordinator.state.pre_warn
        return None if pre is None else pre.enabled

    async def _set(self, enabled: bool) -> None:
        pre = self.coordinator.state.pre_warn
        await self.coordinator.async_set_pre_warn(
            PreWarning(enabled, pre.threshold_c if pre else 5.0)
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class _TempUnitSelect(_Base, SelectEntity):
    _attr_options = [unit.value for unit in TemperatureUnit]

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "temperature_unit", "Temperature unit")

    @property
    def current_option(self) -> str | None:
        unit = self.coordinator.state.temp_unit
        return None if unit is None else unit.value

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set_temp_unit(TemperatureUnit(option))


class _PreWarnThreshold(_Base, NumberEntity):
    _attr_native_min_value = -50.0
    _attr_native_max_value = 300.0
    _attr_native_step = 0.5
    _attr_mode = NumberMode.BOX
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    def __init__(self, coordinator) -> None:
        super().__init__(
            coordinator, "pre_warning_threshold", "Pre-warning threshold"
        )

    @property
    def native_value(self) -> float | None:
        pre = self.coordinator.state.pre_warn
        return None if pre is None else pre.threshold_c

    async def async_set_native_value(self, value: float) -> None:
        pre = self.coordinator.state.pre_warn
        await self.coordinator.async_set_pre_warn(
            PreWarning(pre.enabled if pre else False, value)
        )


def sensor_entities(coordinator: H5199Coordinator) -> list[SensorEntity]:
    entities: list[SensorEntity] = []
    for probe in probes_for_model(coordinator.model):
        entities += [
            _ProbeSensor(coordinator, probe, kind)
            for kind in ("inner", "ambient", "battery", "remain")
        ]
    entities += [
        _VersionSensor(coordinator, "ble_soft", "BLE software version"),
        _VersionSensor(coordinator, "ble_hard", "BLE hardware version"),
        _VersionSensor(coordinator, "wifi_soft", "Wi-Fi software version"),
        _VersionSensor(coordinator, "wifi_hard", "Wi-Fi hardware version"),
    ]
    return entities


def binary_sensor_entities(
    coordinator: H5199Coordinator,
) -> list[BinarySensorEntity]:
    return [
        _ProbeBinary(coordinator, probe, kind)
        for probe in probes_for_model(coordinator.model)
        for kind in (
            "connected", "inner_alarm", "ambient_alarm", "low_battery"
        )
    ]


def switch_entities(coordinator: H5199Coordinator) -> list[SwitchEntity]:
    return [_BuzzerSwitch(coordinator), _PreWarnSwitch(coordinator)]


def select_entities(coordinator: H5199Coordinator) -> list[SelectEntity]:
    return [_TempUnitSelect(coordinator)]


def number_entities(coordinator: H5199Coordinator) -> list[NumberEntity]:
    return [_PreWarnThreshold(coordinator)]
