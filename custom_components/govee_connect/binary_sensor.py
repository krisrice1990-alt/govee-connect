"""LAN connectivity entity dispatch for Govee Connect."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .appliance_entity import GoveePassiveSensorEntity
from .gateway_coordinator import GoveeGatewayCoordinator
from .gateway_protocol import (
    GatewayLeakDescriptor,
    H5901Descriptor,
    gateway_leak_descriptors,
    gateway_leak_value,
    h5901_descriptors,
    h5901_value,
)
from .h5151_protocol import H5151Descriptor, h5151_descriptors, h5151_value
from .passive_sensor_coordinator import GoveePassiveSensorCoordinator
from .sensor_family_protocol import (
    FAMILY_SENSOR_MODELS,
    FamilyEntityDescriptor,
    FamilySensorState,
    family_entity_descriptors,
    family_state_value,
)
from .h5610_protocol import H5610Advertisement
from .sensor_protocol import EncryptedEventAdvertisement, PresenceAdvertisement, pressure_state


async def async_setup_entry(
    hass: HomeAssistant, config_entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Dispatch LAN connectivity and passive BLE binary sensors."""
    from .h5199_coordinator import H5199Coordinator
    if isinstance(config_entry.runtime_data, H5199Coordinator):
        from .h5199_entities import binary_sensor_entities
        async_add_entities(binary_sensor_entities(config_entry.runtime_data))
        return
    if isinstance(config_entry.runtime_data, GoveeGatewayCoordinator):
        coordinator = config_entry.runtime_data
        # Gateway sub-device binary fields (leak, online, warning
        # enabled, power save, gateway warning) are created as their
        # data actually arrives over the gateway session.
        added: set[str] = set()

        def add_gateway_entities() -> None:
            data = coordinator.data
            if data is None:
                return
            new: list = []
            for leaf_model, state in sorted(data.family_states.items()):
                for descriptor in family_entity_descriptors(state):
                    if descriptor.platform != "binary_sensor":
                        continue
                    key = f"{leaf_model}:{descriptor.unique_suffix}"
                    if key in added:
                        continue
                    added.add(key)
                    new.append(
                        GoveeGatewayFamilyBinarySensor(
                            coordinator, leaf_model, descriptor
                        )
                    )
            for sno in sorted(data.leaks):
                reading = data.leaks[sno]
                for descriptor in gateway_leak_descriptors(reading):
                    if descriptor.platform != "binary_sensor":
                        continue
                    key = f"leak:{descriptor.unique_suffix}"
                    if key in added:
                        continue
                    added.add(key)
                    new.append(
                        GoveeGatewayLeakBinarySensor(coordinator, sno, descriptor)
                    )
            for sno in sorted(data.h5901_statuses):
                for descriptor in h5901_descriptors(data.h5901_statuses[sno]):
                    if descriptor.platform != "binary_sensor":
                        continue
                    key = f"h5901:{descriptor.unique_suffix}"
                    if key in added:
                        continue
                    added.add(key)
                    new.append(
                        GoveeGatewayH5901BinarySensor(
                            coordinator, sno, descriptor
                        )
                    )
            for descriptor in h5151_descriptors(data.h5151_info):
                if descriptor.platform != "binary_sensor":
                    continue
                key = f"h5151:{descriptor.unique_suffix}"
                if key in added:
                    continue
                added.add(key)
                new.append(
                    GoveeGatewayH5151BinarySensor(coordinator, descriptor)
                )
            if new:
                async_add_entities(new)

        add_gateway_entities()
        config_entry.async_on_unload(
            coordinator.async_add_listener(add_gateway_entities)
        )
        return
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
        elif coordinator.model == "H5610":
            entities = []
            for probe in range(1, 7):
                entities.append(GoveeH5610ProbeConnectedSensor(coordinator, probe))
                entities.append(GoveeH5610ProbeAlarmSensor(coordinator, probe))
            async_add_entities(entities)
        return
    from .appliance_coordinator import GoveeApplianceCoordinator

    if isinstance(config_entry.runtime_data, GoveeApplianceCoordinator):
        from .appliance_control_entities import (
            appliance_binary_sensor_entities,
        )

        async_add_entities(
            appliance_binary_sensor_entities(config_entry.runtime_data))
        return
    from .coordinator import GoveeBLECoordinator

    if isinstance(config_entry.runtime_data, GoveeBLECoordinator):
        # Ordinary BLE lights: one diagnostic actual-GATT-session
        # sensor per entry, stable unique ID, so reloads reuse the
        # same entity instead of duplicating it.
        async_add_entities(
            [GoveeBLEConnectedSensor(config_entry.runtime_data)])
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


class _GoveeH5610ProbeBinarySensor(_GoveePassivePresenceSensor):
    """H5610 probe flag entity (exact beta/APK advertisement layout,
    advertisement-only, not hardware-verified)."""

    def __init__(
        self, coordinator: GoveePassiveSensorCoordinator, probe: int,
        suffix: str, label: str,
    ) -> None:
        super().__init__(coordinator, f"h5610_probe_{probe}_{suffix}")
        self._probe = probe
        self._attr_name = f"Probe {probe} {label}"

    @property
    def _reading(self):
        data = self.coordinator.data
        return data.reading(self._probe) if isinstance(
            data, H5610Advertisement
        ) else None

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "experimental": True,
            "hardware_proven": False,
            "evidence": "homebridge-govee 11.41.1-beta.17 + APK "
                        "H5610 advertisement parser",
        }


class GoveeH5610ProbeConnectedSensor(_GoveeH5610ProbeBinarySensor):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(coordinator, probe, "connected", "Connected")

    @property
    def available(self) -> bool:
        return super().available and self._reading is not None

    @property
    def is_on(self) -> bool | None:
        reading = self._reading
        return reading.connected if reading is not None else None


class GoveeH5610ProbeAlarmSensor(_GoveeH5610ProbeBinarySensor):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(coordinator, probe, "alarm", "Alarm")

    @property
    def available(self) -> bool:
        reading = self._reading
        return (
            super().available
            and reading is not None
            and reading.connected
        )

    @property
    def is_on(self) -> bool | None:
        reading = self._reading
        if reading is None or not reading.connected:
            return None
        return reading.alarm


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
# Moisture exists in real Home Assistant; resolve it defensively so a
# minimal stub enum without MOISTURE still imports this module.
if getattr(BinarySensorDeviceClass, "MOISTURE", None) is not None:
    _BINARY_DEVICE_CLASSES["moisture"] = BinarySensorDeviceClass.MOISTURE
# Battery device class for leak low-battery binaries, same guard.
if getattr(BinarySensorDeviceClass, "BATTERY", None) is not None:
    _BINARY_DEVICE_CLASSES["battery"] = BinarySensorDeviceClass.BATTERY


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


class GoveeGatewayFamilyBinarySensor(_GoveePassivePresenceSensor):
    """One gateway H5107/H5109/H5310 binary field, created on arrival."""

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        leaf_model: str,
        descriptor: FamilyEntityDescriptor,
    ) -> None:
        super().__init__(coordinator, descriptor.unique_suffix)
        self.leaf_model = leaf_model
        self.descriptor = descriptor
        self._attr_name = f"{leaf_model} {descriptor.name}"
        # Leaf-qualified: two leaf models share the gateway address.
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            f"_{leaf_model.lower()}_{descriptor.unique_suffix}"
        )
        if descriptor.device_class in _BINARY_DEVICE_CLASSES:
            self._attr_device_class = _BINARY_DEVICE_CLASSES[descriptor.device_class]
        if descriptor.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self) -> bool:
        # A failed/removed/reassigned leaf is unavailable, not stale.
        return super().available and self.is_on is not None

    @property
    def is_on(self) -> bool | None:
        value = family_state_value(
            self.coordinator.family_state(self.leaf_model),
            self.descriptor.value_key,
        )
        return value if isinstance(value, bool) else None


class GoveeGatewayLeakBinarySensor(_GoveePassivePresenceSensor):
    """One gateway leak sub-device binary field (leak/online/warning)."""

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        sno: int,
        descriptor: GatewayLeakDescriptor,
    ) -> None:
        super().__init__(coordinator, descriptor.unique_suffix)
        self._sno = sno
        self.descriptor = descriptor
        self._attr_name = descriptor.name
        if descriptor.device_class in _BINARY_DEVICE_CLASSES:
            self._attr_device_class = _BINARY_DEVICE_CLASSES[descriptor.device_class]
        if descriptor.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self) -> bool:
        return (
            super().available
            and not self.coordinator.is_unreadable(self._sno)
            and self.coordinator.leak_reading(self._sno) is not None
            and self.is_on is not None
        )

    @property
    def is_on(self) -> bool | None:
        if self.coordinator.is_unreadable(self._sno):
            return None
        value = gateway_leak_value(
            self.coordinator.leak_reading(self._sno),
            self.descriptor.value_key,
        )
        return value if isinstance(value, bool) else None


class GoveeGatewayH5901BinarySensor(_GoveePassivePresenceSensor):
    """One parsed H5901 binary field (online/valve-reported/flags).

    Offline publishes Online=False and no valve entity value:
    offline is unknown, never closed.  A failed/removed leaf is
    unavailable, not stale.
    """

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        sno: int,
        descriptor: H5901Descriptor,
    ) -> None:
        super().__init__(coordinator, descriptor.unique_suffix)
        self._sno = sno
        self.descriptor = descriptor
        self._attr_name = f"{descriptor.name} (experimental)"
        if descriptor.device_class in _BINARY_DEVICE_CLASSES:
            self._attr_device_class = _BINARY_DEVICE_CLASSES[
                descriptor.device_class
            ]
        if descriptor.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self) -> bool:
        return (
            super().available
            and not self.coordinator.is_unreadable(self._sno)
            and self.coordinator.h5901_status(self._sno) is not None
            and self.is_on is not None
        )

    @property
    def is_on(self) -> bool | None:
        if self.coordinator.is_unreadable(self._sno):
            return None
        value = h5901_value(
            self.coordinator.h5901_status(self._sno),
            self.descriptor.value_key,
        )
        return value if isinstance(value, bool) else None


class GoveeGatewayH5151BinarySensor(_GoveePassivePresenceSensor):
    """H5151 indicator / Wi-Fi-connected binary (diagnostic)."""

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        descriptor: H5151Descriptor,
    ) -> None:
        super().__init__(coordinator, descriptor.unique_suffix)
        self.descriptor = descriptor
        self._attr_name = f"{descriptor.name} (experimental)"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if descriptor.value_key == "wifi_connected":
            self._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def available(self) -> bool:
        return super().available and self.is_on is not None

    @property
    def is_on(self) -> bool | None:
        value = h5151_value(
            self.coordinator.h5151_info, self.descriptor.value_key
        )
        return value if isinstance(value, bool) else None


class GoveeBLEConnectedSensor(CoordinatorEntity, BinarySensorEntity):
    """Diagnostic: is an actual GATT session connected right now?

    Separate from Signal Strength (advertisement RSSI) and from
    entity availability/reachability: RSSI is neither a connection
    indicator nor proof of command delivery.  BLE lights normally
    release their session when idle (connection_mode=release), so
    ``off`` after an idle timeout is expected and is *not* device
    unavailability; this entity therefore stays available and
    reports the session truth.  If the session flag cannot be read,
    the state is unknown (``is_on is None``), never fabricated.

    Only ordinary BLE lights (GoveeBLECoordinator, which owns the
    GATT client) get this entity.  LAN/Wi-Fi and cloud transports
    have no BLE GATT session here, passive sensors are
    advertisement-only by design, and gateway leaf sub-devices must
    not inherit the gateway's session -- none of those routes
    fabricate a connected state.
    """

    _attr_has_entity_name = True
    _attr_name = "GATT Connected"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_gatt_connected"
        )
        self._attr_device_info = coordinator.device_info

    def _diagnostics(self) -> dict:
        getter = getattr(self.coordinator, "connection_diagnostics", None)
        if callable(getter):
            snapshot = getter()
            if isinstance(snapshot, dict):
                return snapshot
        return {"connected": None}

    @property
    def available(self) -> bool:
        # Session truth is always reportable; idle-off and unknown
        # are states, not unavailability.
        return True

    @property
    def is_on(self) -> bool | None:
        connected = self._diagnostics().get("connected")
        return connected if isinstance(connected, bool) else None

    @property
    def extra_state_attributes(self) -> dict:
        snapshot = self._diagnostics()
        return {
            "session_type": "actual_gatt",
            "connection_mode": snapshot.get("connection_mode"),
            "last_connected_at": snapshot.get("last_connected_at"),
            "last_disconnected_at": snapshot.get("last_disconnected_at"),
            "last_disconnect_reason": snapshot.get(
                "last_disconnect_reason"),
            "idle_disconnect_is_unavailable": False,
        }

    async def async_added_to_hass(self) -> None:
        added = getattr(super(), "async_added_to_hass", None)
        if added is not None:
            await added()
        subscribe = getattr(
            self.coordinator, "async_add_connection_listener", None)
        if callable(subscribe):
            @callback
            def _on_connection_change() -> None:
                self.async_write_ha_state()

            self.async_on_remove(subscribe(_on_connection_change))

