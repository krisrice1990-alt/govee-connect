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
    from .routing import DeviceIdentity
    from .unified_routing import enforce_not_cloud_only
    from .routing import RouteCommandError

    hass = getattr(entity, "hass", None) or getattr(entity.coordinator, "hass", None)
    try:
        enforce_not_cloud_only(
            hass,
            DeviceIdentity(source="bluetooth", identifier=entity.coordinator.address),
            feature)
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
    from .h5199_coordinator import H5199Coordinator
    if isinstance(entry.runtime_data, H5199Coordinator):
        from .h5199_entities import number_entities
        async_add_entities(number_entities(entry.runtime_data))
        return
    from .passive_sensor_coordinator import GoveePassiveSensorCoordinator
    if isinstance(entry.runtime_data, GoveePassiveSensorCoordinator):
        from .sensor_settings_entities import sensor_setting_number_entities
        async_add_entities(sensor_setting_number_entities(entry.runtime_data))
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
        async_add_entities([GoveeH60B0RippleFlowSpeed(entry),
                            GoveeH60B0BottomColorTemperature(entry),
                            GoveeH60B0MusicSensitivity(entry)])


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
    """H60B0 TOP-zone ripple flow speed byte (native frame).

    Frame 33 05 2c 01 03 <speed>: zone byte 0x01 = top
    (APK ControlConfig4H60B0.o), not whole-device ripple.  No
    scale or readback layout is evidenced, so the range is the
    byte range and the value is unknown until set from here.
    Unique ID keeps the legacy suffix.
    """

    _attr_name = "Top light ripple flow speed"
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
        _enforce_not_cloud_only(self, "H60B0 top light ripple flow speed")
        try:
            await self.coordinator.async_set_h60b0_ripple_flow(int(value))
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed") from error

class GoveeH60B0BottomColorTemperature(GoveeBLEEntity, NumberEntity):
    """H60B0 BOTTOM-zone colour temperature (native frame).

    Frame 33 05 2c 03 03 <kelvin BE16> is
    getBottomColorTemControlFromKelvin in APK 7.6.21
    ControlConfig4H60B0: bottom zone only.  It was previously
    wired as whole-light colour temperature; the light entity
    no longer claims CT for H60B0.  No readback layout is
    evidenced, so the value is unknown until set from here.
    Range is the builder's evidenced clamp, 2000-9000 K.
    """

    _attr_name = "Bottom light colour temperature"
    _attr_native_min_value = 2000
    _attr_native_max_value = 9000
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "K"

    def __init__(self, entry: GoveeBLEConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        self._attr_unique_id = (
            f"{self.coordinator.address.replace(':', '').lower()}"
            "_h60b0_bottom_color_temperature"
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
        return getattr(self.coordinator, "h60b0_bottom_kelvin", None)

    async def async_set_native_value(self, value: float) -> None:
        if not 2000 <= value <= 9000 or int(value) != value:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_control_request")
        _enforce_not_cloud_only(
            self, "H60B0 bottom light colour temperature")
        try:
            await self.coordinator.async_set_h60b0_bottom_color_temp(
                int(value))
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed") from error


class GoveeH60B0MusicSensitivity(GoveeBLEEntity, NumberEntity):
    """H60B0 onboard-music sensitivity byte (0..99, default 99).

    Re-sends the locally known preset with the new sensitivity;
    refuses (unknown) until a preset has been set from here, so
    no mode is invented.  No readback layout is wired.
    """

    _attr_name = "Music sensitivity"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 0
    _attr_native_max_value = 99
    _attr_native_step = 1

    def __init__(self, entry: GoveeBLEConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        self._attr_unique_id = (
            f"{self.coordinator.address.replace(':', '').lower()}"
            "_h60b0_music_sensitivity"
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
        return getattr(self.coordinator, "h60b0_music_sensitivity", None)

    async def async_set_native_value(self, value: float) -> None:
        if not 0 <= value <= 99 or int(value) != value:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_control_request")
        _enforce_not_cloud_only(self, "H60B0 music sensitivity")
        try:
            await self.coordinator.async_set_h60b0_music_sensitivity(int(value))
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed") from error
