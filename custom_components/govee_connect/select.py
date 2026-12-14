"""Profile-qualified native configuration controls."""

from bleak.exc import BleakError
from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import GoveeBLEConfigEntry
from .const import DOMAIN
from .control_arbiter import ControlIntent, async_control_intent
from .effect_contracts import CapabilityState
from .effect_setup import get_effect_backend
from .entity import GoveeBLEEntity
from .video_applicability import h6199_camera_controls_state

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

_OPTIONS = {
    "strip_direction": ["clockwise", "anticlockwise"],
    "camera_position": ["top", "bottom"],
    "gradient": ["off", "on"],
}


async def async_setup_entry(
    hass: HomeAssistant, entry: GoveeBLEConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    from .cloud_coordinator import GoveeCloudCoordinator
    if isinstance(entry.runtime_data, GoveeCloudCoordinator):
        from .cloud_entities import async_setup_cloud_platform
        async_setup_cloud_platform("select", hass, entry, async_add_entities)
        return
    from .h5199_coordinator import H5199Coordinator
    if isinstance(entry.runtime_data, H5199Coordinator):
        from .h5199_entities import select_entities
        async_add_entities(select_entities(entry.runtime_data))
        return
    from .passive_sensor_coordinator import GoveePassiveSensorCoordinator
    if isinstance(entry.runtime_data, GoveePassiveSensorCoordinator):
        # Batch B (b8061b6 B4): merged formerly-dead second branch.
        # H5129 keeps its preserved unique id (strict-session backed);
        # no other passive model has a settings select (the strict
        # factory returns [] for them, kept as the single source).
        if entry.runtime_data.model == "H5129":
            async_add_entities(
                [GoveeH5129DistanceLevelSelect(entry.runtime_data)]
            )
        else:
            from .sensor_settings_entities import sensor_setting_select_entities
            async_add_entities(sensor_setting_select_entities(entry.runtime_data))
        return
    from .appliance_coordinator import GoveeApplianceCoordinator
    if isinstance(entry.runtime_data, GoveeApplianceCoordinator):
        from .appliance_control_entities import appliance_select_entities
        async_add_entities(appliance_select_entities(entry.runtime_data))
        return
    coordinator = entry.runtime_data
    added = False
    strings_added = False
    power_on_added = False

    def add_qualified() -> None:
        nonlocal added, strings_added, power_on_added
        if not power_on_added and coordinator.profile.supports_power_on_behaviour:
            power_on_added = True
            async_add_entities([GoveeBLEPowerOnBehaviourSelect(entry)])
        if not strings_added and coordinator.profile.configured_string_counts:
            strings_added = True
            async_add_entities([GoveeBLEConfiguredStringsSelect(entry)])
        if (
            coordinator.model == "H6199"
            and not added
            and h6199_camera_controls_state(coordinator.model, coordinator) is CapabilityState.SUPPORTED
        ):
            added = True
            async_add_entities([GoveeBLEControlSelect(entry, key) for key in _OPTIONS])

    add_qualified()
    entry.async_on_unload(coordinator.async_add_listener(add_qualified))
    if coordinator.profile.supports_h60b0_native_frames:
        async_add_entities([GoveeH60B0MusicEffectSelect(entry)])
    if coordinator.profile.device_music_effects:
        async_add_entities([GoveeDeviceMusicEffectSelect(entry)])


class GoveeBLEControlSelect(GoveeBLEEntity, SelectEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_entity_registry_enabled_default = False

    def __init__(self, entry: GoveeBLEConfigEntry, control: str) -> None:
        super().__init__(entry.runtime_data)
        self._entry = entry
        self._control = control
        self._attr_translation_key = control
        self._attr_unique_id = f"{self.coordinator.address.replace(':', '').lower()}_{control}"
        self._attr_device_info = self.coordinator.device_info
        self._attr_options = _OPTIONS[control]

    @property
    def available(self) -> bool:
        return (
            h6199_camera_controls_state(self.coordinator.model, self.coordinator) is CapabilityState.SUPPORTED
            and super().available
        )

    @property
    def current_option(self) -> str | None:
        value = getattr(self.coordinator, self._control)
        return self.options[value] if type(value) is int and value in (0, 1) else None

    async def async_select_option(self, option: str) -> None:
        if option not in self.options:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="invalid_control_request")
        _enforce_not_cloud_only(self, f"H6199 {self._control}")
        async with async_control_intent(self.coordinator, ControlIntent.USER):
            if h6199_camera_controls_state(self.coordinator.model, self.coordinator) is not CapabilityState.SUPPORTED:
                raise ServiceValidationError(translation_domain=DOMAIN, translation_key="invalid_control_request")
            if backend := get_effect_backend(self.hass):
                await backend.preview.async_supersede_device(self._entry.entry_id, reason="home_assistant_control")
            try:
                await self.coordinator.async_set_h6199_control(self._control, self.options.index(option))
            except (BleakError, ValueError, TimeoutError) as err:
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_command_failed") from err


class GoveeBLEConfiguredStringsSelect(GoveeBLEEntity, SelectEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "configured_strings"

    def __init__(self, entry: GoveeBLEConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        self._attr_unique_id = f"{self.coordinator.address.replace(':', '').lower()}_configured_strings"
        self._attr_device_info = self.coordinator.device_info

    @property
    def options(self) -> list[str]:
        return [str(count) for count in self.coordinator.profile.configured_string_counts]

    @property
    def available(self) -> bool:
        return bool(self.options) and super().available

    @property
    def current_option(self) -> str | None:
        count = self.coordinator.configured_strings
        return str(count) if count in self.coordinator.profile.configured_string_counts else None

    async def async_select_option(self, option: str) -> None:
        if option not in self.options:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="invalid_control_request")
        _enforce_not_cloud_only(self, "configured strings")
        try:
            await self.coordinator.async_set_configured_strings(int(option))
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_command_failed") from error


class GoveeBLEPowerOnBehaviourSelect(GoveeBLEEntity, SelectEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "power_on_behaviour"
    _attr_entity_registry_visible_default = False
    _attr_options = ["previous", "on", "off"]

    def __init__(self, entry: GoveeBLEConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        self._attr_unique_id = f"{self.coordinator.address.replace(':', '').lower()}_power_on_behaviour"
        self._attr_device_info = self.coordinator.device_info

    @property
    def available(self) -> bool:
        return self.coordinator.profile.supports_power_on_behaviour and super().available

    @property
    def current_option(self) -> str | None:
        return self.coordinator.power_on_behaviour

    async def async_select_option(self, option: str) -> None:
        if option not in self.options:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="invalid_control_request")
        _enforce_not_cloud_only(self, "power-on behaviour")
        try:
            await self.coordinator.async_set_power_on_behaviour(option)
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_command_failed") from error


class GoveeH60B0MusicEffectSelect(GoveeBLEEntity, SelectEntity):
    """H60B0 onboard music/ripple effect (``33 05 13 <code> 63``).

    The lamp's built-in microphone drives these presets; this is
    not phone-audio music mode.  Custom/palette is excluded
    (inferred, not hardware-replayed).  No readback is evidenced:
    current option is unknown until set from here.
    """

    _attr_name = "Music effect"
    _attr_translation_key = "h60b0_music_effect"

    def __init__(self, entry: GoveeBLEConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        from .community_ports_protocol import H60B0_MUSIC_EFFECTS

        self._attr_options = list(H60B0_MUSIC_EFFECTS)
        self._attr_unique_id = (
            f"{self.coordinator.address.replace(':', '').lower()}"
            "_h60b0_music_effect"
        )
        self._attr_device_info = self.coordinator.device_info

    @property
    def available(self) -> bool:
        return (
            self.coordinator.profile.supports_h60b0_native_frames
            and super().available
        )

    @property
    def current_option(self) -> str | None:
        return getattr(self.coordinator, "h60b0_music_effect", None)

    async def async_select_option(self, option: str) -> None:
        if option not in self.options:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_control_request")
        _enforce_not_cloud_only(self, "H60B0 onboard music effect")
        try:
            await self.coordinator.async_set_h60b0_music_effect(option)
        except (BleakError, ValueError, TimeoutError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed") from err


class GoveeDeviceMusicEffectSelect(GoveeBLEEntity, SelectEntity):
    """Device-resident music effect upload (Queue-A).

    Options are the concrete APK ``AbsNewMusicEffect`` classes
    naming this SKU; selecting one uploads the effect with its
    ``makeDefParams`` defaults and requires the device ACK.
    No selector/sensitivity/readback is evidenced: current
    option is the last ACKed upload, unknown at start.
    """

    _attr_name = "Device music effect"
    _attr_translation_key = "device_music_effect"

    def __init__(self, entry: GoveeBLEConfigEntry) -> None:
        super().__init__(entry.runtime_data)
        self._attr_options = list(self.coordinator.profile.device_music_effects)
        self._attr_unique_id = (
            f"{self.coordinator.address.replace(':', '').lower()}"
            "_device_music_effect"
        )
        self._attr_device_info = self.coordinator.device_info

    @property
    def available(self) -> bool:
        return (
            bool(self.coordinator.profile.device_music_effects)
            and super().available
        )

    @property
    def current_option(self) -> str | None:
        return getattr(self.coordinator, "device_music_effect", None)

    async def async_select_option(self, option: str) -> None:
        if option not in self.options:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_control_request")
        _enforce_not_cloud_only(self, "device-resident music effect")
        try:
            await self.coordinator.async_set_device_music_effect(option)
        except (BleakError, RuntimeError, ValueError, TimeoutError) as err:
            # RuntimeError: the sequence writer's rejected-upload
            # (negative A3/65 ACK) signal -- a device command
            # failure, not an unhandled error (82657bd review).
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed") from err


class GoveeH5129DistanceLevelSelect(SelectEntity):
    """H5129 motion distance/sensitivity level (APK cmd 0x01).

    Levels 0/1/2 map to threshold bytes 0x50/0x28/0x14 in the
    traced grammar; state is read back over GATT, never assumed.
    """

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_name = "Motion distance level"
    _attr_options = ["0", "1", "2"]

    def __init__(self, coordinator) -> None:
        self.coordinator = coordinator
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            "_motion_distance_level"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def extra_state_attributes(self):
        return {"experimental": True, "hardware_proven": False,
                "evidence": "APK-traced frame grammar; state from "
                            "device readback only; motion "
                            "advertisement layout not claimed"}

    @property
    def current_option(self) -> str | None:
        level = self.coordinator.motion_settings.distance_level
        return None if level is None else str(level)

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )
        try:
            await self.coordinator.async_read_h5129_motion_settings()
        except Exception:  # noqa: BLE001 - unknown until a read succeeds
            pass

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set_h5129_distance_level(int(option))
        self.async_write_ha_state()
