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
from .plug_protocol import capability_for, plug_entity_keys
from .const import DOMAIN
from .entity import GoveeBLEEntity
from .routing import (
    CommandKind,
    CommandOutcome,
    DeviceIdentity,
    Operation,
    Route,
    RouteCommandError,
    RoutedCommand,
    routed_commands_match,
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


def _projection(entity: Any) -> Any:
    from . import unified_routing

    projected_state = getattr(unified_routing, "projected_state", None)
    if projected_state is None:
        return None
    return projected_state(
        _entity_hass(entity), _identity(entity.coordinator)
    )


def _projected_power(entity: Any) -> bool | None:
    """Reconciled whole-device power from unified routing, if known."""
    state = _projection(entity)
    if state is not None and isinstance(state.get("power"), bool):
        return state["power"]
    return None


def _projected_instance(
    entity: Any, instance: str
) -> tuple[bool | None, dict[str, Any]]:
    """(value, provenance) for one projected instance, if known."""
    state = _projection(entity)
    if not state:
        return None, {}
    value = state.get("instances", {}).get(instance)
    provenance = state.get("provenance", {}).get(instance) or {}
    if isinstance(value, bool):
        return value, provenance
    if isinstance(value, (int, float)):
        return bool(value), provenance
    return None, provenance


def _plug_outlets(coordinator: Any) -> int | None:
    """Outlet count for plug models, else None (not a plug)."""
    try:
        return capability_for(coordinator.model).outlets or 1
    except Exception:  # noqa: BLE001 - non-plug appliance model
        return None


def _enforce_local(entity: Any, feature: str) -> None:
    """Refuse the direct local fallback under Cloud only (R4)."""
    from .routing import DeviceIdentity
    from .unified_routing import enforce_not_cloud_only

    try:
        enforce_not_cloud_only(
            _entity_hass(entity),
            DeviceIdentity(source="bluetooth", identifier=entity.coordinator.address),
            feature)
    except RouteCommandError as err:
        raise HomeAssistantError(str(err)) from err


class _ProjectedPowerMixin:
    """Feed local power reports into, and read, the projection.

    R2 subscription alone left a stuck-projection hole (S2): a
    cloud command expectation stayed authoritative because actual
    local power/outlet reports never entered the common store.
    The appliance coordinator now stamps every decoded power
    report with a generation/receipt/causality and feeds it at
    decode time; this mixin re-presents that stamped report from
    the coordinator snapshot on entity add and on every
    coordinator update.  The registry de-duplicates by generation,
    so the double presentation is harmless, a reload/restart seeds
    from the last genuine report, and a cached snapshot
    re-emission (same generation, or no generation at all) can
    never snap the entity back.  Subscription is removed on
    entity removal so reloads do not stack callbacks.  Entity IDs
    are unchanged.
    """

    _unsubscribe_projected: Any = None
    _last_noted_power: dict[str, Any]

    def _feed_local_power_report(self) -> None:
        coordinator = self.coordinator  # type: ignore[attr-defined]
        registry = peek_registry(_entity_hass(self))
        if registry is None:
            return
        snapshot = getattr(coordinator, "data", None)
        if not isinstance(snapshot, dict):
            snapshot = {}

        def _field(name: str, default: Any = None) -> Any:
            if name in snapshot:
                return snapshot[name]
            return getattr(coordinator, name, default)

        generation = _field("power_report_generation", 0) or 0
        if not generation:
            # No decoded report yet: coordinator state is cache,
            # optimistic, or unknown -- never feed it as fresh.
            return
        if not hasattr(self, "_last_noted_power"):
            self._last_noted_power = {}
        stream = getattr(
            coordinator, "report_stream_id",
            ("appliance", getattr(coordinator, "address", "")),
        )
        received_at = _field("power_report_received_at")
        if _field("power_unknown_generation", 0) == generation:
            outlet = _field("power_unknown_outlet")
            instances = (
                [f"outlet_{outlet}", "plug_total", "powerSwitch"]
                if outlet is not None
                else ["plug_total", "powerSwitch"]
            )
            registry.note_local_unknown(
                _identity(coordinator),
                instances,
                route=Route.BLUETOOTH,
                report_generation=generation,
                report_stream=stream,
                received_at=received_at,
            )
            for instance in instances:
                self._last_noted_power.pop(instance, None)
            return
        values = _field("power_report_values") or {}
        if not values:
            # Coordinator without exact report values: derive from
            # its snapshot, preserving per-outlet identity.
            states = snapshot.get("plug_switch_states")
            outlets = _plug_outlets(coordinator)
            if states:
                values = {
                    f"outlet_{index}": 1 if state else 0
                    for index, state in enumerate(states)
                }
                if outlets == 1:
                    values["powerSwitch"] = values["outlet_0"]
            elif snapshot.get("is_on") is not None:
                values = {
                    "powerSwitch": 1 if snapshot["is_on"] else 0
                }
            elif getattr(coordinator, "is_on", None) is not None:
                values = {
                    "powerSwitch": 1 if coordinator.is_on else 0
                }
        if not values:
            return
        registry.note_local_report(
            _identity(coordinator),
            dict(values),
            route=Route.BLUETOOTH,
            last_noted=self._last_noted_power,
            confirmed=bool(_field("power_report_confirmed", False)),
            report_generation=generation,
            report_stream=stream,
            received_at=received_at,
            causal_command_generation=_field(
                "power_report_causal_generation"
            ),
        )

    def _handle_coordinator_update(self) -> None:
        self._feed_local_power_report()
        handler = getattr(super(), "_handle_coordinator_update", None)
        if handler is not None:
            handler()
        else:
            write = getattr(self, "async_write_ha_state", None)
            if write is not None:
                write()

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()  # type: ignore[misc]
        self._last_noted_power = {}
        from . import unified_routing

        # Seed from the last genuine report (restart/reload order:
        # the coordinator may have decoded it before this entity
        # or the registry existed) before subscribing, so seeding
        # does not write state for an entity still being added.
        self._feed_local_power_report()
        subscribe_state = getattr(unified_routing, "subscribe_state", None)
        if subscribe_state is not None:
            self._unsubscribe_projected = subscribe_state(
                _entity_hass(self),
                _identity(self.coordinator),  # type: ignore[attr-defined]
                lambda *args: self.async_write_ha_state(),  # type: ignore[attr-defined]
            )
            on_remove = getattr(self, "async_on_remove", None)
            if on_remove is not None:
                on_remove(self._unsubscribe_projection)

    def _unsubscribe_projection(self) -> None:
        if self._unsubscribe_projected is not None:
            self._unsubscribe_projected()
            self._unsubscribe_projected = None

    async def async_will_remove_from_hass(self) -> None:
        self._unsubscribe_projection()
        await super().async_will_remove_from_hass()  # type: ignore[misc]


class _ProjectedInstanceMixin(_ProjectedPowerMixin):
    """Boolean/H60B0 switches read+feed the common projection (M3).

    Previously these entities read only coordinator state, so a
    cloud-command expectation/poll never showed and the entity was
    stale forever under Cloud only / merged routing.
    """

    _projection_instance_name: str = ""
    _last_noted_instance: dict[str, Any]

    def _local_instance_value(self) -> bool | None:
        raise NotImplementedError

    def _feed_local_instance_report(self) -> None:
        registry = peek_registry(_entity_hass(self))
        if registry is None:
            return
        value = self._local_instance_value()
        if value is None:
            return
        if not hasattr(self, "_last_noted_instance"):
            self._last_noted_instance = {}
        registry.note_local_report(
            _identity(self.coordinator),  # type: ignore[attr-defined]
            {self._projection_instance_name: 1 if value else 0},
            route=Route.BLUETOOTH,
            last_noted=self._last_noted_instance,
        )

    def _handle_coordinator_update(self) -> None:
        self._feed_local_instance_report()
        super()._handle_coordinator_update()  # type: ignore[misc]

    async def async_added_to_hass(self) -> None:
        self._last_noted_instance = {}
        await super().async_added_to_hass()  # type: ignore[misc]
        self._feed_local_instance_report()

    @property
    def _projected_is_on(self) -> bool | None:
        value, _prov = _projected_instance(self, self._projection_instance_name)
        return value


# Boolean controls the BLE switch entities in this module implement
# (profile boolean_controls plus low_blue_light; see const.py).
_BOOLEAN_CONTROLS = frozenset(
    {
        "gradual",
        "limit",
        "power_off_memory",
        "panel_enabled",
        "ring_enabled",
        "left_bar_enabled",
        "right_bar_enabled",
        "low_blue_light",
        # R1 (82657bd readiness review): H6057 native light_switch
        # (LightSwitchH6057Controller cmd 48, fresh AA30 readback in
        # the coordinator) is a profile boolean control, so the
        # routed local adapter must claim its exact
        # switch_light_switch / instance light_switch / value 0|1
        # grammar; without it unified routing refused a working
        # local control.  Deliberately NOT added to the cloud
        # adapter's whitelist: no cloud capability instance for it
        # is evidenced, and local-only must never send cloud.
        "light_switch",
    }
)


def _switch_command_supported(command: RoutedCommand) -> bool:
    """Exact grammar for every switch command this module sends.

    The caller adapter's closure sends one captured command; this
    whitelist plus an exact match against that captured command is
    its capability contract, so it can never claim a neighbouring
    instance/value/kind (or a payload field the closure would
    ignore) and record an expectation for an action not sent.
    """
    operation = getattr(command, "operation", None)
    name = getattr(operation, "name", None)
    kind = getattr(operation, "kind", None)
    if not isinstance(name, str) or not isinstance(kind, CommandKind):
        return False
    semantic = (
        command.brightness_pct,
        command.rgb,
        command.kelvin,
        command.effect,
    )
    if any(field is not None for field in semantic):
        return False
    confirmed = dict(command.confirmed_state or {})

    def _confirmed_ok(expected: dict[str, Any]) -> bool:
        return all(
            instance in expected
            and type(expected[instance]) is type(value)
            and expected[instance] == value
            for instance, value in confirmed.items()
        )

    def _binary_instance(instance: str) -> bool:
        return (
            command.power is None
            and command.instance == instance
            and type(command.value) is int
            and command.value in (0, 1)
            and _confirmed_ok({instance: command.value})
        )

    if name.startswith("switch_"):
        control = name.removeprefix("switch_")
        return (
            kind is CommandKind.ABSOLUTE
            and control in _BOOLEAN_CONTROLS
            and _binary_instance(control)
        )
    if name in ("h60b0_top_light", "h60b0_side_light", "h60b0_bottom_light"):
        return kind is CommandKind.ABSOLUTE and _binary_instance(name)
    if name == "appliance_power_on":
        return (
            kind is CommandKind.APPLIANCE_START
            and command.power is True
            and command.instance is None
            and command.value is None
            and _confirmed_ok({"powerSwitch": 1})
        )
    if name == "appliance_power_off":
        return (
            kind is CommandKind.ABSOLUTE
            and command.power is False
            and command.instance is None
            and command.value is None
            and _confirmed_ok({"powerSwitch": 0})
        )
    if name == "plug_power":
        if kind is not CommandKind.ABSOLUTE:
            return False
        if command.instance is None:
            # Single-outlet plug: whole-device power, value restates it.
            return (
                type(command.power) is bool
                and type(command.value) is int
                and command.value == (1 if command.power else 0)
                and _confirmed_ok({"powerSwitch": command.value})
            )
        # Multi-outlet: per-outlet identity only, no aggregate power.
        instance = command.instance
        outlet = (
            instance.removeprefix("outlet_")
            if isinstance(instance, str)
            else ""
        )
        return (
            command.power is None
            and outlet.isdigit()
            and str(int(outlet)) == outlet
            and _binary_instance(instance)
        )
    if name == "plug_total_power":
        return kind is CommandKind.ABSOLUTE and _binary_instance("plug_total")
    return False


async def _dispatch(entity: Any, command: RoutedCommand, local_fn: Any) -> bool:
    """Route via UnifiedDeviceRouter when merged/Cloud only.

    Returns False when the caller should run its direct local path
    (no merged cloud device, preference not Cloud only).  The
    caller adapter claims only the exact captured command (same
    operation/instance/value/kind and payload), and its executor
    re-validates before ``local_fn`` so a mismatched command fails
    definitely-not-sent with zero writes instead of sending the
    captured closure's action under another command's expectation.
    """
    coordinator = entity.coordinator
    captured = command

    def _supports(candidate: RoutedCommand) -> bool:
        return _switch_command_supported(candidate) and routed_commands_match(
            candidate, captured
        )

    async def _execute(candidate: RoutedCommand) -> Any:
        if not _supports(candidate):
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                "Switch adapter does not implement operation "
                f"{getattr(candidate.operation, 'name', None)!r} for "
                f"instance {candidate.instance!r}",
            )
        return await local_fn()

    adapter = local_adapter(
        Route.BLUETOOTH,
        _execute,
        available=lambda: bool(
            getattr(coordinator, "available", None)
            if isinstance(getattr(coordinator, "available", None), bool)
            else getattr(coordinator, "last_update_success", True)
        ),
        supports=_supports,
        source_id=(
            "switch",
            str(getattr(coordinator, "address", "")),
            str(getattr(entity, "_attr_unique_id", "") or id(entity)),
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
    from .h5199_coordinator import H5199Coordinator
    if isinstance(entry.runtime_data, H5199Coordinator):
        from .h5199_entities import switch_entities
        async_add_entities(switch_entities(entry.runtime_data))
        return
    from .passive_sensor_coordinator import GoveePassiveSensorCoordinator
    if isinstance(entry.runtime_data, GoveePassiveSensorCoordinator):
        # Batch B (b8061b6 B4): this was two branches, the second
        # unreachable, so the strict H5127 settings switch was never
        # added and H5129 used the weaker legacy exchange.  Now one
        # branch: H5129 keeps its preserved unique id (backed by the
        # strict settings session), H5127 gets the strict settings
        # switch, other passive models have no GATT settings switch.
        if entry.runtime_data.model == "H5129":
            async_add_entities([GoveeH5129LightSensorSwitch(entry.runtime_data)])
        else:
            from .sensor_settings_entities import sensor_setting_switch_entities
            async_add_entities(sensor_setting_switch_entities(entry.runtime_data))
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
                elif key == "child_lock":
                    entities.append(GoveePlugChildLockSwitch(coordinator))
                elif key == "indicator":
                    entities.append(GoveePlugIndicatorSwitch(coordinator))
            if coordinator.model == "H5089":
                from .appliance_control_entities import (
                    appliance_switch_entities)
                entities.extend(
                    e for e in appliance_switch_entities(coordinator)
                    if e._key in ("night_light_wake", "night_light_sleep"))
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
    if entry.runtime_data.profile.supports_ceiling_zone_switches:
        async_add_entities([GoveeCeilingZoneSwitch(entry, zone)
                                for zone in ("main", "ring")])


class GoveeBLEControlSwitch(_ProjectedInstanceMixin, GoveeBLEEntity, SwitchEntity):
    _attr_entity_category: EntityCategory | None = EntityCategory.CONFIG

    def __init__(self, entry: GoveeBLEConfigEntry, control: str) -> None:
        super().__init__(entry.runtime_data)
        self._control = control
        self._projection_instance_name = control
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

    def _local_instance_value(self) -> bool | None:
        if self._control == "low_blue_light":
            state = self.coordinator.low_blue_light
            return state.enabled if state is not None else None
        return self.coordinator.boolean_control_state.get(self._control)

    @property
    def is_on(self) -> bool | None:
        projected = self._projected_is_on
        return projected if projected is not None else self._local_instance_value()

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

    @property
    def assumed_state(self) -> bool:
        # Shown from an unconfirmed command expectation, not from a
        # device report: say so instead of presenting it as truth.
        _value, provenance = _projected_instance(self, "powerSwitch")
        return bool(provenance.get("expectation"))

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
    def _outlets(self) -> int:
        return capability_for(self.coordinator.model).outlets or 1

    def _projected_outlet(self) -> tuple[bool | None, dict[str, Any]]:
        value, provenance = _projected_instance(
            self, f"outlet_{self._outlet}"
        )
        if value is not None:
            return value, provenance
        if self._outlets == 1:
            # Single-outlet plug: whole-device power *is* this
            # outlet, so a cloud aggregate legitimately describes it.
            return _projected_instance(self, "powerSwitch")
        # Multi-outlet: whole-device cloud power must not invent
        # this outlet's individual state (S2).
        return None, {}

    @property
    def is_on(self) -> bool | None:
        projected, _provenance = self._projected_outlet()
        if projected is not None:
            return projected
        states = (self.coordinator.data or {}).get("plug_switch_states")
        if states and self._outlet < len(states):
            return states[self._outlet]
        if self._outlets == 1:
            return self.coordinator.is_on
        return None

    @property
    def assumed_state(self) -> bool:
        _value, provenance = self._projected_outlet()
        return bool(provenance.get("expectation"))

    @property
    def available(self) -> bool:
        return super().available or _cloud_available(self)

    async def _set_power(self, enabled: bool) -> None:
        # Per-outlet identity (S2): only a single-outlet plug maps
        # to whole-device powerSwitch/cloud power.  On a
        # multi-outlet plug every outlet, including outlet 0, is
        # its own instance, so a cloud whole-device write is never
        # substituted for one outlet and the expectation recorded
        # is for that outlet alone.
        single = self._outlets == 1
        command = RoutedCommand(
            operation=Operation("plug_power", CommandKind.ABSOLUTE),
            power=enabled if single else None,
            instance=None if single else f"outlet_{self._outlet}",
            value=1 if enabled else 0,
            confirmed_state=(
                {"powerSwitch": 1 if enabled else 0}
                if single
                else {f"outlet_{self._outlet}": 1 if enabled else 0}
            ),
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
    """All outlets of a multi-outlet plug.

    H5089 uses its evidenced Controller4TotalSwitch frame
    ``33 02 <0|1>`` (payload traced 2026-12-13 from targeted
    smali q()); other multi-outlet plugs use per-outlet mask
    writes.  State is derived: on only when every outlet is on.
    """

    _attr_name = "All outlets"

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._outlets = capability_for(coordinator.model).outlets or 1
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_plug_total"
        self._attr_device_info = coordinator.device_info

    def _derived(self) -> tuple[bool | None, float, bool]:
        """(value, observed_at, expectation) from outlet reports."""
        values = []
        newest = 0.0
        expectation = False
        for index in range(self._outlets):
            value, provenance = _projected_instance(
                self, f"outlet_{index}"
            )
            if value is None:
                return None, 0.0, False
            values.append(value)
            newest = max(
                newest, float(provenance.get("observed_at") or 0)
            )
            expectation = expectation or bool(
                provenance.get("expectation")
            )
        return all(values), newest, expectation

    @property
    def is_on(self) -> bool | None:
        derived, derived_at, _expectation = self._derived()
        total, total_provenance = _projected_instance(self, "plug_total")
        total_at = float(total_provenance.get("observed_at") or 0)
        if total is not None and (
            derived is None or total_at >= derived_at
        ):
            return total
        if derived is not None:
            return derived
        # Whole-device projected power off means the all-outlets
        # state is off; projected on does not prove each outlet.
        # This derives only the aggregate, never individual
        # outlet states.
        if _projected_power(self) is False:
            return False
        states = (self.coordinator.data or {}).get("plug_switch_states")
        if not states or len(states) < self._outlets:
            return None
        return all(states[: self._outlets])

    @property
    def assumed_state(self) -> bool:
        derived, derived_at, derived_expectation = self._derived()
        total, total_provenance = _projected_instance(self, "plug_total")
        total_at = float(total_provenance.get("observed_at") or 0)
        if total is not None and (
            derived is None or total_at >= derived_at
        ):
            return bool(total_provenance.get("expectation"))
        return derived_expectation

    async def _set_all_local(self, enabled: bool) -> None:
        if capability_for(self.coordinator.model).total_switch_cmd is not None:
            await self.coordinator.async_set_plug_total(enabled)
            return
        for outlet in range(self._outlets):
            await self.coordinator.async_set_power(enabled, outlet)

    async def _set_all(self, enabled: bool) -> None:
        command = RoutedCommand(
            operation=Operation("plug_total_power", CommandKind.ABSOLUTE),
            instance="plug_total",
            value=1 if enabled else 0,
            confirmed_state={"plug_total": 1 if enabled else 0},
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
    """H5089 night light: ``33 1B 01 01 <0|1>``, read ``AA 1B 01``.

    Payload traced 2026-12-13 from Controller4NlSwitch smali
    (cmd b0()=0x1B, correcting the earlier 0x00 inventory value).
    State comes from the read reply / Notify4NightLight body
    [1, on, value]; unknown until a reply arrives.
    """

    _attr_name = "Night light"

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_plug_night_light"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool | None:
        state = (self.coordinator.data or {}).get("plug_night_light")
        return state.on if state is not None else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_plug_night_light(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_plug_night_light(False)


class GoveePlugChildLockSwitch(GoveeApplianceEntity, SwitchEntity):
    """Plug child lock ``33 1F 02 <0|1>`` (H5086/H5089 evidenced).

    H5083 is deliberately excluded: no serializer in evidence.
    """

    _attr_name = "Child lock"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_plug_child_lock"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool | None:
        return (self.coordinator.data or {}).get("plug_child_lock")

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_plug_child_lock(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_plug_child_lock(False)


class GoveePlugIndicatorSwitch(GoveeApplianceEntity, SwitchEntity):
    """H5086 indicator light (LightController cmd 0x16).

    Write ``33 16 <enable> <startH> <startM> <endH> <endM> <forever>``,
    read ``AA 16`` (same 6-byte layout).  The switch toggles only the
    enable bit and preserves the not-disturb window from the last
    readback; it stays unknown (and a set refuses) until that
    readback arrives, so no window bytes are ever invented.  H5089
    is excluded: its indicator serializer is not evidenced.
    """

    _attr_name = "Indicator light"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_plug_indicator"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool | None:
        state = (self.coordinator.data or {}).get("plug_indicator_not_disturb")
        return state.enable if state is not None else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_plug_indicator_enabled(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_plug_indicator_enabled(False)


class GoveeH60B0SubLightSwitch(_ProjectedInstanceMixin, GoveeBLEEntity, SwitchEntity):
    """H60B0 top/side/bottom sub-light power switch (R1).

    Frame ``33 30 <zone> <0|1>``: APK 7.6.21 BleProtocolH60B0
    sub_switch=0x30, SUB_SWITCH_TOP=1/SIDE=2/BOTTOM=3.  The side
    switch was previously mislabelled "Music mode"; onboard music
    presets (sub_mode_music=0x13) are a separate select entity.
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
        self._projection_instance_name = f"h60b0_{zone}_light"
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

    def _local_instance_value(self) -> bool | None:
        state = getattr(self.coordinator, f"h60b0_{self._zone}_light_on", None)
        if state is None and self._zone == "side":
            state = getattr(self.coordinator, "h60b0_music_on", None)
        return state

    @property
    def is_on(self) -> bool | None:
        projected = self._projected_is_on
        return projected if projected is not None else self._local_instance_value()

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


class GoveeCeilingZoneSwitch(_ProjectedInstanceMixin, GoveeBLEEntity, SwitchEntity):
    """H1252 main-panel / ring zone power (``33 30 <zone> <0|1>``).

    Lasswellt issue #223 (MIT).  H1232 does not get these switches:
    its zone switching is not evidenced.  No BLE readback layout is
    evidenced (the ``aa 30`` report is cloud-push in the source), so
    state is unknown until set from here, then optimistic.
    """

    _ZONES = {"main": 0, "ring": 1}

    def __init__(self, entry: GoveeBLEConfigEntry, zone: str = "main") -> None:
        super().__init__(entry.runtime_data)
        if zone not in self._ZONES:
            raise ValueError(f"unknown ceiling zone {zone!r}")
        self._zone = zone
        self._projection_instance_name = f"ceiling_{zone}_light"
        self._attr_name = "Main light" if zone == "main" else "Ring light"
        self._attr_translation_key = f"ceiling_{zone}_light"
        self._attr_unique_id = (
            f"{self.coordinator.address.replace(':', '').lower()}"
            f"_ceiling_{zone}_light"
        )
        self._attr_device_info = self.coordinator.device_info

    @property
    def available(self) -> bool:
        return (
            self.coordinator.profile.supports_ceiling_zone_switches
            and (super().available or _cloud_available(self))
        )

    def _local_instance_value(self) -> bool | None:
        return getattr(self.coordinator, f"ceiling_{self._zone}_light_on", None)

    @property
    def is_on(self) -> bool | None:
        projected = self._projected_is_on
        return projected if projected is not None else self._local_instance_value()

    async def _set(self, enabled: bool) -> None:
        zone = self._ZONES[self._zone]
        command = RoutedCommand(
            operation=Operation(f"ceiling_{self._zone}_light", CommandKind.ABSOLUTE),
            instance=f"ceiling_{self._zone}_light",
            value=1 if enabled else 0,
        )
        if await _dispatch(
            self, command,
            lambda: self.coordinator.async_set_ceiling_zone_light(zone, enabled),
        ):
            return
        _enforce_local(self, f"H1252 {self._zone} light")
        try:
            await self.coordinator.async_set_ceiling_zone_light(zone, enabled)
        except (BleakError, ValueError, TimeoutError) as error:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="device_command_failed") from error

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class GoveeH5129LightSensorSwitch(SwitchEntity):
    """H5129 motion light-sensor switch (APK cmd 0x03, config).

    State comes only from a GATT readback of the traced grammar;
    unknown until the first successful read.  This is the motion
    *settings* route -- the disputed climate advertisement stays
    unverified diagnostic and no motion layout is claimed.
    """

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_name = "Motion light sensor"

    def __init__(self, coordinator) -> None:
        self.coordinator = coordinator
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            "_motion_light_sensor"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def extra_state_attributes(self):
        return {"experimental": True, "hardware_proven": False,
                "evidence": "APK-traced frame grammar; state from "
                            "device readback only; motion "
                            "advertisement layout not claimed"}

    @property
    def is_on(self) -> bool | None:
        return self.coordinator.motion_settings.light_sensor_on

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )
        try:
            await self.coordinator.async_read_h5129_motion_settings()
        except Exception:  # noqa: BLE001 - unknown until a read succeeds
            pass

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_h5129_light_sensor(True)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_h5129_light_sensor(False)
        self.async_write_ha_state()
