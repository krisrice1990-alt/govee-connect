"""Common entity base for local Govee appliances."""

from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .appliance_coordinator import GoveeApplianceCoordinator
from .passive_sensor_coordinator import GoveePassiveSensorCoordinator


class GoveeApplianceEntity(CoordinatorEntity[GoveeApplianceCoordinator]):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: GoveeApplianceCoordinator,
        suffix: str | None = None,
        name: str | None = None,
    ) -> None:
        super().__init__(coordinator)
        if suffix is not None:
            self._attr_unique_id = (
                f"{coordinator.address.replace(':', '').lower()}_{suffix}"
            )
            self._attr_device_info = coordinator.device_info
        if name is not None:
            self._attr_name = name

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and super().available


class GoveePassiveSensorEntity(CoordinatorEntity[GoveePassiveSensorCoordinator]):
    """Base entity whose availability follows fresh passive advertisements."""

    _attr_has_entity_name = True

    @property
    def available(self) -> bool:
        return self.coordinator.data is not None and super().available
