"""Profile-qualified boolean device settings with fresh readback."""

from typing import Any

from bleak.exc import BleakError
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import GoveeBLEConfigEntry
from .appliance_coordinator import GoveeApplianceCoordinator
from .appliance_entity import GoveeApplianceEntity
from .const import CONF_SUPPRESS_BASIC_SWITCH, ICE_MAKER_MODELS, PLUG_MODELS
from .plug_protocol import build_night_light_write_frame, capability_for, plug_entity_keys
from .const import DOMAIN
from .entity import GoveeBLEEntity
from .routing import (
    CommandKind,
    DeviceIdentity,
    Operation,
    Route,
    RouteCommandError,
    RoutedCommand,
)
from .unified_routing import async_dispatch_local, local_adapter, peek_registry


def _identity(coordinator: Any) -> DeviceIdentity:
    return DeviceIdentity(source="bluetooth", identifier=coordinator.address)


def _cloud_available(entity: Any) -> bool:
    registry = peek_registry(
        getattr(entity, "hass", None) or getattr(entity.coordinator, "hass", None)
    )
    return bool(
        registry is not None
        and registry.cloud_route_usable(_identity(entity.coordinator))
    )


def _entity_hass(entity: Any) -> Any:
    return getattr(entity, "hass", None) or getattr(entity.coordinator, "hass", None)


def _projected_power(entity: Any) -> bool | None:
    """Reconciled per-device power from unified routing (R2), if known."""
    from . import unified_routing

    projected_state = getattr(unified_routing, "projected_state", None)
    if projected_state is None:
        return None
    state = projected_state(_entity_hass(entity), _identity(entity.coordinator))
    if state is not None and isinstance(state.get("power"), bool):
        return state["power"]
    return None


def _enforce_local(entity: Any, feature: str) -> None:
    """Refuse the direct local fallback under Cloud only (R4)."""
    from .coordinator import enforce_local_command_allowed

    try:
        enforce_local_command_allowed(
            _entity_hass(entity), entity.coordinator.address, feature)
    except RouteCommandError as err:
        raise HomeAssistantError(str(err)) from err


class _ProjectedPowerMixin:
    """Subscribe retained switches to the reconciled state (R2).

    Cloud-routed commands and later cloud polls update the common
    projection; without this subscription the retained local entity
    kept showing its stale local value.  Entity IDs are unchanged.
    """

    _unsubscribe_projected: Any = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()  # type: ignore[misc]
        from . import unified_routing

        subscribe_state = getattr(unified_routing, "subscribe_state", None)
        if subscribe_state is not None:
            self._unsubscribe_projected = subscribe_state(
                _entity_hass(self),
                _identity(self.coordinator),  # type: ignore[attr-defined]
                lambda *args: self.async_write_ha_state(),  # type: ignore[attr-defined]
            )

    async def async_will_remove_from_hass(self) -> None:
        if self._unsubscribe_projected is not None:
            self._unsubscribe_projected()
            self._unsubscribe_projected = None
        await super().async_will_remove_from_hass()  # type: ignore[misc]


async def _dispatch(entity: Any, command: RoutedCommand, local_fn: Any) -> bool:
    """Route via UnifiedDeviceRouter when merged/Cloud only.

    Returns False when the caller should run its direct local path
    (no merged cloud device, preference not Cloud only).
    """
    coordinator = entity.coordinator
    adapter = local_adapter(
        Route.BLUETOOTH,
        lambda _command: local_fn(),
        available=lambda: bool(
            getattr(coordinator, "available", None)
            if isinstance(getattr(coordinator, "available", None), bool)
            else getattr(coordinator, "last_update_success", True)
        ),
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

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GoveeBLEConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    from .cloud_coordinator import GoveeCloudCoordinator
    if isinstance(entry.runtime_data, GoveeCloudCoordinator):
        from .cloud_entities import async_setup_cloud_platform
        async_setup_cloud_platform("switch", hass, entry, async_add_entities)
        return
    if isinstance(entry.runtime_data, GoveeApplianceCoordinator):
        coordinator = entry.runtime_data
        if coordinator.model in PLUG_MODELS:
            # Matter de-duplication: when the same device is already in
            # HA via Matter, basic on/off stays with Matter and this
            # entry adds only working extras (sensor platform), so no
            # duplicate basic switch entities are created here.
            suppress_basic = bool(entry.data.get(CONF_SUPPRESS_BASIC_SWITCH))
            entities: list[SwitchEntity] = []
            for key in plug_entity_keys(coordinator.model):
                if key.startswith("outlet_"):
                    if not suppress_basic:
                        entities.append(GoveePlugSwitch(coordinator, int(key.removeprefix("outlet_"))))
                elif key == "total":
                    if not suppress_basic:
                        entities.append(GoveePlugTotalSwitch(coordinator))
                elif key == "night_light":
                    entities.append(GoveePlugNightLightSwitch(coordinator))
            async_add_entities(entities)
        else:
            from .appliance_control_entities import appliance_switch_entities
            async_add_entities([GoveeIceMakerSwitch(coordinator),
                                *appliance_switch_entities(coordinator)])
        return
    added: set[str] = set()

    def add_qualified() -> None:
        profile = entry.runtime_data.profile
        controls = (
            profile.boolean_controls | ({"low_blue_light"} if profile.supports_low_blue_light else set())
        ) - added
        if controls:
            added.update(controls)
            async_add_entities([GoveeBLEControlSwitch(entry, control) for control in sorted(controls)])

    add_qualified()
    entry.async_on_unload(entry.runtime_data.async_add_listener(add_qualified))
    if entry.runtime_data.profile.supports_h60b0_native_frames:
        async_add_entities([GoveeH60B0SubLightSwitch(entry, zone)
                                for zone in ("top", "side", "bottom")])


class GoveeBLEControlSwitch(GoveeBLEEntity, SwitchEntity):
    _attr_entity_category: EntityCategory | None = EntityCategory.CONFIG

    def __init__(self, entry: GoveeBLEConfigEntry, control: str) -> None:
        super().__init__(entry.runtime_data)
        self._control = control
        self._attr_translation_key = control
        self._attr_unique_id = f"{self.coordinator.address.replace(':', '').lower()}_{control}"
        self._attr_device_info = self.coordinator.device_info
        if control in {"panel_enabled", "ring_enabled", "left_bar_enabled", "right_bar_enabled"}:
            self._attr_entity_category = None
            self._attr_entity_registry_visible_default = False

    @property
    def available(self) -> bool:
        supported = (
            self.coordinator.profile.supports_low_blue_light
            if self._control == "low_blue_light"
            else self._control in self.coordinator.profile.boolean_controls
        )
        return supported and (super().available or _cloud_available(self))

    @property
    def is_on(self) -> bool | None:
        if self._control == "low_blue_light":
            state = self.coordinator.low_blue_light
            return state.enabled if state is not None else None
        return self.coordinator.boolean_control_state.get(self._control)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)

    async def _set_local(self, enabled: bool) -> None:
        if self._control == "low_blue_light":
            await self.coordinator.async_set_low_blue_light(enabled=enabled)
        else:
            await self.coordinator.async_set_boolean_control(self._control, enabled)

    async def _set(self, enabled: bool) -> None:
        command = RoutedCommand(
            operation=Operation(f"switch_{self._control}", CommandKind.ABSOLUTE),
            instance=self._control,
            value=1 if enabled else 0,
            confirmed_state={self._control: 1 if enabled else 0},
        )
        if await _dispatch(self, command, lambda: self._set_local(enabled)):
            return
        _enforce_local(self, self._control)
        try:
            await self._set_local(enabled)
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_command_failed") from error


class GoveeIceMakerSwitch(_ProjectedPowerMixin, GoveeApplianceEntity, SwitchEntity):
    """Start/cancel ice making for APK-confirmed H7172-family appliances."""

    _attr_name = "Ice Maker"

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_name = {
            "H7111": "Fan",
            "H7121": "Air Purifier",
        }.get(coordinator.model, "Ice Maker" if coordinator.model in ICE_MAKER_MODELS else "Power")
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_appliance_power"
        self._attr_device_info = coordinator.device_info

    @property
    def available(self) -> bool:
        return super().available or _cloud_available(self)

    @property
    def is_on(self) -> bool | None:
        projected = _projected_power(self)
        return projected if projected is not None else self.coordinator.is_on

    async def _set_power(self, enabled: bool) -> None:
        # Turning an appliance on is a start: an uncertain outcome
        # must never be resent via cloud.  Turning off is absolute.
        command = RoutedCommand(
            operation=Operation(
                "appliance_power_on" if enabled else "appliance_power_off",
                CommandKind.APPLIANCE_START if enabled else CommandKind.ABSOLUTE,
            ),
            power=enabled,
            confirmed_state={"powerSwitch": 1 if enabled else 0},
        )
        if not await _dispatch(
            self, command, lambda: self.coordinator.async_set_power(enabled)
        ):
            _enforce_local(self, "appliance power")
            await self.coordinator.async_set_power(enabled)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set_power(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set_power(False)


class GoveePlugSwitch(_ProjectedPowerMixin, GoveeApplianceEntity, SwitchEntity):
    """One outlet of a BLE smart plug (APK layout, source-derived)."""

    def __init__(self, coordinator: GoveeApplianceCoordinator, outlet: int) -> None:
        super().__init__(coordinator)
        self._outlet = outlet
        outlets = capability_for(coordinator.model).outlets or 1
        self._attr_name = "Plug" if outlets == 1 else f"Outlet {outlet + 1}"
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_plug_outlet_{outlet}"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool | None:
        if self._outlet == 0:
            projected = _projected_power(self)
            if projected is not None:
                return projected
        states = (self.coordinator.data or {}).get("plug_switch_states")
        if states and self._outlet < len(states):
            return states[self._outlet]
        return self.coordinator.is_on if self._outlet == 0 else None

    @property
    def available(self) -> bool:
        return super().available or _cloud_available(self)

    async def _set_power(self, enabled: bool) -> None:
        command = RoutedCommand(
            operation=Operation("plug_power", CommandKind.ABSOLUTE),
            power=enabled if self._outlet == 0 else None,
            instance=None if self._outlet == 0 else f"outlet_{self._outlet}",
            value=1 if enabled else 0,
            confirmed_state={"powerSwitch": 1 if enabled else 0}
            if self._outlet == 0
            else {},
        )
        if not await _dispatch(
            self,
            command,
            lambda: self.coordinator.async_set_power(enabled, self._outlet),
        ):
            _enforce_local(self, "plug power")
            await self.coordinator.async_set_power(enabled, self._outlet)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set_power(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set_power(False)


class GoveePlugTotalSwitch(_ProjectedPowerMixin, GoveeApplianceEntity, SwitchEntity):
    """All outlets of a multi-outlet plug (H5089; also H5082-capable).

    Uses only evidenced frames: per-outlet mask writes on cmd 0x01 via
    the coordinator (the same bytes plug_protocol's
    build_total_switch_write_frame covers with the mask "all" value).
    The H5089 Controller4TotalSwitch cmd 0x02 payload is untraced and
    is never sent.  State is derived: on only when every outlet is on.
    """

    _attr_name = "All outlets"

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._outlets = capability_for(coordinator.model).outlets or 1
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_plug_total"
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool | None:
        # Whole-device projected power off means every outlet is
        # off; projected on does not prove each outlet, so the
        # per-outlet local derivation still decides that case.
        if _projected_power(self) is False:
            return False
        states = (self.coordinator.data or {}).get("plug_switch_states")
        if not states or len(states) < self._outlets:
            return None
        return all(states[: self._outlets])

    async def _set_all_local(self, enabled: bool) -> None:
        for outlet in range(self._outlets):
            await self.coordinator.async_set_power(enabled, outlet)

    async def _set_all(self, enabled: bool) -> None:
        command = RoutedCommand(
            operation=Operation("plug_total_power", CommandKind.ABSOLUTE),
            instance="plug_total",
            value=1 if enabled else 0,
        )
        if not await _dispatch(
            self, command, lambda: self._set_all_local(enabled)
        ):
            _enforce_local(self, "plug power")
            await self._set_all_local(enabled)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set_all(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set_all(False)


class GoveePlugNightLightSwitch(GoveeApplianceEntity, SwitchEntity):
    """H5089 night light: present but unavailable, honestly.

    Controller4NlSwitch evidences cmd 0x00 only; its payload layout was
    not traced, so no frame is ever sent for this entity
    (plug_protocol.build_night_light_write_frame refuses).  It is
    disabled by default and unavailable if enabled, until a payload
    layout is traced from APK evidence or a hardware capture.
    """

    _attr_name = "Night light"
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_plug_night_light"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def available(self) -> bool:
        return False

    @property
    def is_on(self) -> bool | None:
        return None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._refuse(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._refuse(False)

    async def _refuse(self, on: bool) -> None:
        try:
            build_night_light_write_frame(self.coordinator.model, on)
        except ValueError as error:
            raise HomeAssistantError(str(error)) from error




class GoveeH60B0SubLightSwitch(GoveeBLEEntity, SwitchEntity):
    """H60B0 top/side/bottom sub-light power switch (R1).

    Frame ``33 30 <zone> <0|1>``: APK 7.6.21 BleProtocolH60B0
    sub_switch=0x30, SUB_SWITCH_TOP=1/SIDE=2/BOTTOM=3.  The side
    switch was previously mislabelled "Music mode"; real music
    (sub_mode_music=0x13) has no established payload grammar in
    the decompiled reference, so no music entity is exposed.
    No readback layout is evidenced, so state is unknown until
    set from here.  Routed like other BLE control switches when
    the device is merged/Cloud only.
    """

    _ZONES = {"top": 1, "side": 2, "bottom": 3}

    def __init__(self, entry: GoveeBLEConfigEntry, zone: str = "side") -> None:
        super().__init__(entry.runtime_data)
        if zone not in self._ZONES:
            raise ValueError(f"unknown H60B0 sub-light zone {zone!r}")
        self._zone = zone
        self._attr_name = f"{zone.capitalize()} light"
        self._attr_translation_key = f"h60b0_{zone}_light"
        # unique_id: the side switch keeps the legacy
        # "_h60b0_music_mode" suffix so the existing entity
        # registry entry (entity_id, name customisations,
        # automations) survives the rename; only its displayed
        # name/meaning is corrected.  Top/bottom are new entities.
        suffix = "_h60b0_music_mode" if zone == "side" else f"_h60b0_{zone}_light"
        self._attr_unique_id = (
            f"{self.coordinator.address.replace(':', '').lower()}{suffix}"
        )
        self._attr_device_info = self.coordinator.device_info

    @property
    def available(self) -> bool:
        return (
            self.coordinator.profile.supports_h60b0_native_frames
            and (super().available or _cloud_available(self))
        )

    @property
    def is_on(self) -> bool | None:
        state = getattr(self.coordinator, f"h60b0_{self._zone}_light_on", None)
        if state is None and self._zone == "side":
            # Legacy mislabelled state key, read as fallback only.
            state = getattr(self.coordinator, "h60b0_music_on", None)
        return state

    async def _set(self, enabled: bool) -> None:
        zone = self._ZONES[self._zone]
        command = RoutedCommand(
            operation=Operation(f"h60b0_{self._zone}_light", CommandKind.ABSOLUTE),
            instance=f"h60b0_{self._zone}_light",
            value=1 if enabled else 0,
        )
        if await _dispatch(
            self, command,
            lambda: self.coordinator.async_set_h60b0_sub_light(zone, enabled),
        ):
            return
        _enforce_local(self, f"H60B0 {self._zone} light")
        try:
            await self.coordinator.async_set_h60b0_sub_light(zone, enabled)
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed") from error

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)
