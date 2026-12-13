"""LAN connectivity entity dispatch for Govee Connect."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .appliance_entity import GoveePassiveSensorEntity
from .passive_sensor_coordinator import GoveePassiveSensorCoordinator
from .sensor_family_protocol import (
    FAMILY_SENSOR_MODELS,
    FamilyEntityDescriptor,
    FamilySensorState,
    family_entity_descriptors,
    family_state_value,
)
from .sensor_protocol import EncryptedEventAdvertisement, PresenceAdvertisement, pressure_state


async def async_setup_entry(
    hass: HomeAssistant, config_entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Dispatch LAN connectivity and passive BLE binary sensors."""
    if isinstance(config_entry.runtime_data, GoveePassiveSensorCoordinator):
        coordinator = config_entry.runtime_data
        if coordinator.model in FAMILY_SENSOR_MODELS:
            # H5107/H5109/H5310/H5127 binary fields (online, warning
            # enabled, power save, gateway warning, only-identify-human)
            # are created as their data actually arrives.
            added: set[str] = set()

            def add_family_entities() -> None:
                state = coordinator.data
                new = [
                    GoveeFamilyBinarySensor(coordinator, descriptor)
                    for descriptor in family_entity_descriptors(
                        state if isinstance(state, FamilySensorState) else None
                    )
                    if descriptor.platform == "binary_sensor"
                    and descriptor.unique_suffix not in added
                ]
                for entity in new:
                    added.add(entity.descriptor.unique_suffix)
                if new:
                    async_add_entities(new)

            if coordinator.model == "H5127":
                async_add_entities([GoveePassiveOccupancySensor(coordinator), GoveePassiveMotionSensor(coordinator)])
            add_family_entities()
            config_entry.async_on_unload(
                coordinator.async_add_listener(add_family_entities)
            )
        elif coordinator.model == "H5123":
            async_add_entities([GoveeEncryptedWindowSensor(coordinator)])
        elif coordinator.model == "H5130":
            async_add_entities([GoveeEncryptedPressureSensor(coordinator)])
        return
    from .appliance_coordinator import GoveeApplianceCoordinator

    if isinstance(config_entry.runtime_data, GoveeApplianceCoordinator):
        from .appliance_control_entities import (
            appliance_binary_sensor_entities,
        )

        async_add_entities(
            appliance_binary_sensor_entities(config_entry.runtime_data))
        return
    if "lan_ip" not in config_entry.data:
        return
    from .lan_binary_sensor import async_setup_entry as async_setup_lan_entry

    await async_setup_lan_entry(hass, config_entry, async_add_entities)


class _GoveePassivePresenceSensor(GoveePassiveSensorEntity, BinarySensorEntity):
    def __init__(self, coordinator: GoveePassiveSensorCoordinator, suffix: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_{suffix}"
        self._attr_device_info = coordinator.device_info


class GoveePassiveOccupancySensor(_GoveePassivePresenceSensor):
    _attr_name = "Occupancy"
    _attr_device_class = BinarySensorDeviceClass.OCCUPANCY

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "occupancy")

    @property
    def is_on(self) -> bool | None:
        data = self.coordinator.data
        if isinstance(data, FamilySensorState):
            return data.occupied
        return data.occupied if isinstance(data, PresenceAdvertisement) else None


class GoveePassiveMotionSensor(_GoveePassivePresenceSensor):
    _attr_name = "Motion"
    _attr_device_class = BinarySensorDeviceClass.MOTION

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "motion")

    @property
    def is_on(self) -> bool | None:
        data = self.coordinator.data
        if isinstance(data, FamilySensorState):
            return data.motion
        return data.motion if isinstance(data, PresenceAdvertisement) else None


class GoveeEncryptedWindowSensor(_GoveePassivePresenceSensor):
    _attr_name = "Window"
    _attr_device_class = BinarySensorDeviceClass.WINDOW

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "window")

    @property
    def is_on(self) -> bool | None:
        data = self.coordinator.data
        return data.status == 2 if isinstance(data, EncryptedEventAdvertisement) else None


class GoveeEncryptedPressureSensor(_GoveePassivePresenceSensor):
    """Pressure state from the H5130 encrypted advertisement bitfield."""

    _attr_name = "Presence"
    _attr_device_class = BinarySensorDeviceClass.PRESENCE

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "presence")
        self._pressure: bool | None = None
        self._update_pressure()

    def _update_pressure(self) -> None:
        data = self.coordinator.data
        if isinstance(data, EncryptedEventAdvertisement):
            # Button-only packets (0x10) preserve the previous pressure
            # state instead of falsely publishing false.
            self._pressure = pressure_state(self._pressure, data.status)

    def _handle_coordinator_update(self) -> None:
        self._update_pressure()
        super()._handle_coordinator_update()

    @property
    def is_on(self) -> bool | None:
        return self._pressure if isinstance(self.coordinator.data, EncryptedEventAdvertisement) else None


_BINARY_DEVICE_CLASSES = {
    "connectivity": BinarySensorDeviceClass.CONNECTIVITY,
    "problem": BinarySensorDeviceClass.PROBLEM,
}


class GoveeFamilyBinarySensor(_GoveePassivePresenceSensor):
    """One H5107/H5109/H5310/H5127 binary field, created on arrival."""

    def __init__(
        self, coordinator: GoveePassiveSensorCoordinator, descriptor: FamilyEntityDescriptor
    ) -> None:
        super().__init__(coordinator, descriptor.unique_suffix)
        self.descriptor = descriptor
        self._attr_name = descriptor.name
        if descriptor.device_class in _BINARY_DEVICE_CLASSES:
            self._attr_device_class = _BINARY_DEVICE_CLASSES[descriptor.device_class]
        if descriptor.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool | None:
        data = self.coordinator.data
        value = family_state_value(
            data if isinstance(data, FamilySensorState) else None,
            self.descriptor.value_key,
        )
        return value if isinstance(value, bool) else None
