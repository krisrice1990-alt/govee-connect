"""Profile-qualified native configuration levels."""

from bleak.exc import BleakError
from homeassistant.components.number import NumberEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import GoveeBLEConfigEntry
from .const import DOMAIN
from .entity import GoveeBLEEntity
from .low_blue_light import Setting

PARALLEL_UPDATES = 0

def _enforce_not_cloud_only(entity, feature: str) -> None:
    """Refuse this local-only control under Cloud only (R4).

    Zero local writes: raised before any coordinator setter runs.
    """
    from .coordinator import enforce_local_command_allowed
    from .routing import RouteCommandError

    hass = getattr(entity, "hass", None) or getattr(entity.coordinator, "hass", None)
    try:
        enforce_local_command_allowed(hass, entity.coordinator.address, feature)
    except RouteCommandError as err:
        raise HomeAssistantError(str(err)) from err



async def async_setup_entry(
    hass: HomeAssistant, entry: GoveeBLEConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    from .cloud_coordinator import GoveeCloudCoordinator
    if isinstance(entry.runtime_data, GoveeCloudCoordinator):
        from .cloud_entities import async_setup_cloud_platform
        async_setup_cloud_platform("number", hass, entry, async_add_entities)
        return
    from .appliance_coordinator import GoveeApplianceCoordinator
    if isinstance(entry.runtime_data, GoveeApplianceCoordinator):
        from .appliance_control_entities import appliance_number_entities
        async_add_entities(appliance_number_entities(entry.runtime_data))
        return
    added = False

    def add_qualified() -> None:
        nonlocal added
        if not added and entry.runtime_data.profile.supports_low_blue_light:
            added = True
            async_add_entities([GoveeBLELowBlueLightLevel(entry)])

    add_qualified()
    entry.async_on_unload(entry.runtime_data.async_add_listener(add_qualified))
    if entry.runtime_data.profile.supports_h60b0_native_frames:
        async_add_entities([GoveeH60B0RippleFlowSpeed(entry)])


class GoveeBLELowBlueLightLevel(GoveeBLEEntity, NumberEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "low_blue_light_level"
    _attr_native_min_value = Setting.State().minimum_level
    _attr_native_max_value = Setting.State().maximum_level
    _attr_native_step = 1

    def __init__(self, entry: GoveeBLEConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        self._attr_unique_id = f"{self.coordinator.address.replace(':', '').lower()}_low_blue_light_level"
        self._attr_device_info = self.coordinator.device_info

    @property
    def available(self) -> bool:
        return self.coordinator.profile.supports_low_blue_light and super().available

    @property
    def native_value(self) -> float | None:
        state = self.coordinator.low_blue_light
        return state.level if state is not None else None

    async def async_set_native_value(self, value: float) -> None:
        if not self.native_min_value <= value <= self.native_max_value or int(value) != value:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="invalid_control_request")
        _enforce_not_cloud_only(self, "low-blue-light level")
        try:
            await self.coordinator.async_set_low_blue_light(level=int(value))
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_command_failed") from error


class GoveeH60B0RippleFlowSpeed(GoveeBLEEntity, NumberEntity):
    """H60B0 ripple flow speed byte (native frame, source-derived).

    The evidenced frame carries one raw speed byte; no scale or
    readback layout is evidenced, so the range is the byte range
    and the value is unknown until set from here.
    """

    _attr_name = "Ripple flow speed"
    _attr_native_min_value = 0
    _attr_native_max_value = 255
    _attr_native_step = 1

    def __init__(self, entry: GoveeBLEConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        self._attr_unique_id = (
            f"{self.coordinator.address.replace(':', '').lower()}"
            "_h60b0_ripple_flow_speed"
        )
        self._attr_device_info = self.coordinator.device_info

    @property
    def available(self) -> bool:
        return (
            self.coordinator.profile.supports_h60b0_native_frames
            and super().available
        )

    @property
    def native_value(self) -> float | None:
        return self.coordinator.h60b0_ripple_speed

    async def async_set_native_value(self, value: float) -> None:
        if not 0 <= value <= 255 or int(value) != value:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_control_request")
        _enforce_not_cloud_only(self, "H60B0 ripple flow speed")
        try:
            await self.coordinator.async_set_h60b0_ripple_flow(int(value))
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed") from error
