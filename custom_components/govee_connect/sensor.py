"""Sensor entities, including the Bluetooth signal-strength diagnostic."""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import GoveeBLEConfigEntry
from .appliance_coordinator import GoveeApplianceCoordinator
from .appliance_entity import GoveeApplianceEntity
from .appliance_entity import GoveePassiveSensorEntity
from .const import ICE_MAKER_MODELS, KETTLE_TEMPERATURE_MODELS, PLUG_MODELS
from .coordinator import GoveeBLECoordinator
from .gateway_coordinator import GoveeGatewayCoordinator
from .gateway_protocol import (
    GatewayLeakDescriptor,
    H5901Descriptor,
    gateway_leak_descriptors,
    gateway_leak_value,
    h5901_descriptors,
    h5901_value,
)
from .h5610_protocol import H5610Advertisement
from .h5151_protocol import H5151Descriptor, h5151_descriptors, h5151_value
from .passive_sensor_coordinator import GoveePassiveSensorCoordinator
from .sensor_family_protocol import (
    FAMILY_SENSOR_MODELS,
    FamilyEntityDescriptor,
    FamilySensorState,
    family_entity_descriptors,
    family_state_value,
)
from .sensor_protocol import (
    ClimateAdvertisement,
    DualProbeAdvertisement,
    EncryptedEventAdvertisement,
    EnvironmentAdvertisement,
    MultiSensorAdvertisement,
    PASSIVE_CLIMATE_SENSOR_MODELS,
    PASSIVE_ENVIRONMENT_SENSOR_MODELS,
    PASSIVE_DUAL_PROBE_SENSOR_MODELS,
    PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS,
    PASSIVE_MULTI_SENSOR_MODELS,
    PASSIVE_H5610_SENSOR_MODELS,
    PASSIVE_PROBE_SENSOR_MODELS,
    PASSIVE_SIX_PROBE_SENSOR_MODELS,
    ProbeAdvertisement,
    SixProbeAdvertisement,
    probe_count,
)
from .effect_contracts import CapabilityState
from .signal_strength import SignalStrengthTracker, monotonic_age
from .entity import GoveeBLEEntity
from .video_applicability import h6199_camera_controls_state

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: GoveeBLEConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    from .cloud_coordinator import GoveeCloudCoordinator
    if isinstance(entry.runtime_data, GoveeCloudCoordinator):
        from .cloud_entities import async_setup_cloud_platform
        async_setup_cloud_platform("sensor", hass, entry, async_add_entities)
        return
    coordinator = entry.runtime_data
    from .h5199_coordinator import H5199Coordinator
    if isinstance(coordinator, H5199Coordinator):
        from .h5199_entities import sensor_entities
        async_add_entities(
            [*sensor_entities(coordinator), GoveeSignalStrengthSensor(coordinator)]
        )
        return
    if isinstance(coordinator, GoveeGatewayCoordinator):
        # Gateway sub-device entities are created as their readings
        # actually arrive over the gateway session (H5107 status /
        # H5109-H5310 pool via the family descriptors, H5058/H5059 /
        # H5830 leak via the gateway leak descriptors), one per
        # sub-device/field, never speculatively.  H5901 (via
        # H5044) publishes parsed status entities (H5901Utils.D:
        # online/valve-reported/battery/signal/...; offline means
        # unknown, never closed); on a non-H5044 route it stays a
        # diagnostic uninterpreted entity.  No valve control
        # entity exists.  H5151 publishes gateway-info diagnostics.
        # Unknown types publish no reading and get no entities.
        added: set[str] = set()

        def add_gateway_entities() -> None:
            data = coordinator.data
            if data is None:
                return
            new: list = []
            for leaf_model, state in sorted(data.family_states.items()):
                for descriptor in family_entity_descriptors(state):
                    if descriptor.platform != "sensor":
                        continue
                    key = f"{leaf_model}:{descriptor.unique_suffix}"
                    if key in added:
                        continue
                    added.add(key)
                    new.append(
                        GoveeGatewayFamilySensor(coordinator, leaf_model, descriptor)
                    )
            for sno in sorted(data.leaks):
                reading = data.leaks[sno]
                for descriptor in gateway_leak_descriptors(reading):
                    if descriptor.platform != "sensor":
                        continue
                    key = f"leak:{descriptor.unique_suffix}"
                    if key in added:
                        continue
                    added.add(key)
                    new.append(
                        GoveeGatewayLeakSensor(coordinator, sno, descriptor)
                    )
            for sno in sorted(data.h5901_statuses):
                status = data.h5901_statuses[sno]
                descriptors = [
                    d for d in h5901_descriptors(status)
                    if d.platform == "sensor"
                ]
                if not descriptors:
                    key = f"h5901:{sno}"
                    if key not in added:
                        added.add(key)
                        new.append(GoveeGatewayH5901Sensor(coordinator, sno))
                    continue
                for descriptor in descriptors:
                    key = f"h5901:{descriptor.unique_suffix}"
                    if key in added:
                        continue
                    added.add(key)
                    new.append(
                        GoveeGatewayH5901FieldSensor(
                            coordinator, sno, descriptor
                        )
                    )
            for descriptor in h5151_descriptors(data.h5151_info):
                if descriptor.platform != "sensor":
                    continue
                key = f"h5151:{descriptor.unique_suffix}"
                if key in added:
                    continue
                added.add(key)
                new.append(GoveeGatewayH5151Sensor(coordinator, descriptor))
            if new:
                async_add_entities(new)

        async_add_entities([GoveeSignalStrengthSensor(coordinator)])
        add_gateway_entities()
        entry.async_on_unload(coordinator.async_add_listener(add_gateway_entities))
    elif isinstance(coordinator, GoveePassiveSensorCoordinator):
        async_add_entities([GoveeSignalStrengthSensor(coordinator, connectable=False)])
        if coordinator.model in FAMILY_SENSOR_MODELS:
            # H5107/H5109/H5310/H5127: entities are created as data
            # actually arrives (advertisement slots, ingested exact
            # frames), one per sub-sensor/field, never speculatively.
            added: set[str] = set()

            def add_family_entities() -> None:
                state = coordinator.data
                new = [
                    GoveeFamilySensor(coordinator, descriptor)
                    for descriptor in family_entity_descriptors(
                        state if isinstance(state, FamilySensorState) else None
                    )
                    if descriptor.platform == "sensor"
                    and descriptor.unique_suffix not in added
                ]
                for entity in new:
                    added.add(entity.descriptor.unique_suffix)
                if new:
                    async_add_entities(new)

            add_family_entities()
            entry.async_on_unload(coordinator.async_add_listener(add_family_entities))
        elif coordinator.model in PASSIVE_CLIMATE_SENSOR_MODELS:
            entities = [
                GoveePassiveTemperatureSensor(coordinator),
                GoveePassiveHumiditySensor(coordinator),
                GoveePassiveBatterySensor(coordinator),
            ]
            if coordinator.model == "H5129":
                # H5129 conflict (inventory 1.6): the APK calls it an
                # Outdoor Motion Sensor and no 7.6.21 parser lists it;
                # the climate payload is community-reference-only and
                # may be wrong.  Keep the entities (existing installs
                # keep their IDs) but label them unverified/diagnostic
                # until a real advertisement capture settles it.
                for entity in entities:
                    entity._attr_name = f"{entity._attr_name} (unverified)"
                    entity._attr_entity_category = EntityCategory.DIAGNOSTIC
            async_add_entities(entities)
        elif coordinator.model in PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS:
            async_add_entities([GoveeEncryptedEventBatterySensor(coordinator)])
        elif coordinator.model in PASSIVE_PROBE_SENSOR_MODELS:
            entities = [GoveePassiveProbeTemperatureSensor(coordinator, probe) for probe in range(1, probe_count(coordinator.model) + 1)]
            entities.extend(GoveePassiveProbeHighAlarmSensor(coordinator, probe) for probe in range(1, probe_count(coordinator.model) + 1))
            if coordinator.model == "H5198":
                entities.extend(GoveePassiveProbeLowAlarmSensor(coordinator, probe) for probe in range(1, probe_count(coordinator.model) + 1))
            if coordinator.model == "H5191":
                entities.append(GoveePassiveAmbientTemperatureSensor(coordinator))
            async_add_entities(entities)
        elif coordinator.model in PASSIVE_ENVIRONMENT_SENSOR_MODELS:
            entities = [GoveePassiveTemperatureSensor(coordinator), GoveePassiveHumiditySensor(coordinator)]
            if coordinator.model == "H5140":
                entities.append(GoveePassiveCO2Sensor(coordinator))
            else:
                entities.append(GoveePassivePM25Sensor(coordinator))
            async_add_entities(entities)
        elif coordinator.model in PASSIVE_DUAL_PROBE_SENSOR_MODELS:
            async_add_entities([GoveePassiveDualProbeTemperatureSensor(coordinator, 1), GoveePassiveDualProbeTemperatureSensor(coordinator, 2), GoveePassiveDualProbeHumiditySensor(coordinator), GoveePassiveDualProbeBatterySensor(coordinator)])
        elif coordinator.model in PASSIVE_SIX_PROBE_SENSOR_MODELS:
            async_add_entities([GoveeSixProbeTemperatureSensor(coordinator, probe) for probe in range(1, 7)] + [GoveeSixProbeBatterySensor(coordinator)])
        elif coordinator.model in PASSIVE_H5610_SENSOR_MODELS:
            # All six probe slots up front (H5055 pattern); a slot is
            # unavailable until its rotating pair reports it connected.
            entities = []
            for probe in range(1, 7):
                entities.append(GoveeH5610ProbeTemperatureSensor(coordinator, probe))
                entities.append(GoveeH5610ProbeHighAlarmSensor(coordinator, probe))
                entities.append(GoveeH5610ProbeLowAlarmSensor(coordinator, probe))
            entities.append(GoveeH5610BatterySensor(coordinator))
            async_add_entities(entities)
        elif coordinator.model in PASSIVE_MULTI_SENSOR_MODELS:
            async_add_entities([
                GoveeMultiSensorTemperature(coordinator, role)
                for role in ("primary", "remote")
            ] + [
                GoveeMultiSensorHumidity(coordinator, role)
                for role in ("primary", "remote")
            ] + [
                GoveeMultiSensorBattery(coordinator, role)
                for role in ("primary", "remote")
            ])
        return
    if isinstance(coordinator, GoveeApplianceCoordinator):
        from .appliance_control_entities import appliance_sensor_entities
        entities = appliance_sensor_entities(coordinator)
        if coordinator.model in ICE_MAKER_MODELS:
            entities.append(GoveeIceMakerWorkStatus(coordinator))
        elif coordinator.model in KETTLE_TEMPERATURE_MODELS:
            entities.append(GoveeKettleTemperatureSensor(coordinator))
        elif coordinator.model in PLUG_MODELS and coordinator.model == "H5086":
            entities.extend([
                GoveePlugElectricSensor(coordinator, "plug_power_w", "Power", "W"),
                GoveePlugElectricSensor(coordinator, "plug_voltage_v", "Voltage", "V"),
                GoveePlugElectricSensor(coordinator, "plug_current_a", "Current", "A"),
                GoveePlugElectricSensor(coordinator, "plug_energy_kwh", "Energy", "kWh"),
                # Wire PF percent from the ee19 notification
                # (community decoder); unknown until one arrives.
                GoveePlugElectricSensor(
                    coordinator, "plug_power_factor_pct",
                    "Power Factor", "%"),
            ])
        entities.append(GoveeSignalStrengthSensor(coordinator))
        async_add_entities(entities)
        return
    if not isinstance(coordinator, GoveeBLECoordinator):
        return
    # Every Bluetooth light gets the signal-strength diagnostic;
    # H6199 additionally gets its camera register when qualified.
    async_add_entities([GoveeSignalStrengthSensor(coordinator)])
    if coordinator.model != "H6199":
        return
    added = False

    def add_qualified() -> None:
        nonlocal added
        if not added and h6199_camera_controls_state(coordinator.model, coordinator) is CapabilityState.SUPPORTED:
            added = True
            async_add_entities([GoveeBLECameraStatus(coordinator)])

    add_qualified()
    entry.async_on_unload(coordinator.async_add_listener(add_qualified))


class GoveeSignalStrengthSensor(CoordinatorEntity, SensorEntity):
    """Diagnostic Bluetooth advertisement RSSI for one BLE device.

    Fed only by Home Assistant Bluetooth advertisement callbacks
    (local adapter / ESPHome proxies); no GATT connection or control
    packet is opened for a reading, and no cloud source is used.
    Advertisement RSSI is the receiving scanner's measurement, not
    the RSSI of any GATT connection, and it is neither a connection
    indicator nor proof of command delivery.  Selection, throttling
    and stale expiry live in signal_strength.SignalStrengthTracker.
    LAN/Wi-Fi and cloud devices get no such entity: their protocols
    in this integration supply no real signal-strength field, and
    none is inferred from latency or Bluetooth.  Gateway leaf
    sub-devices likewise get no advertisement-RSSI sensor (no leaf
    BLE address); their gateway-reported raw Signal diagnostic is
    labelled ``measurement_type=gateway_reported``, never dBm.

    Freshness (v0.7.4 review F4): the change-driven
    ``bluetooth.async_register_callback`` does not dispatch identical
    advertisements, so unchanged payloads starved this sensor even
    while the device kept advertising.  Where available we therefore
    use ``bluetooth.async_register_advertisement_callback``
    (evidenced in HA 2026.12.0's habluetooth manager: fires for every
    advertisement, once per scanner, before source arbitration, so
    weaker proxies are still attributed).  The declared minimum HA
    (hacs.json 2026.1.0) predates that evidence, so absence is
    feature-detected: the fallback keeps the change-driven callback
    and refreshes from manager history on the expiry tick, disclosed
    as ``advertisement_callback=change_driven_fallback``.  The
    fallback proves freshness from the winning source's timestamp
    only; it cannot attribute every proxy.  Neither path removes
    stale expiry or invents RSSI.
    """

    _attr_has_entity_name = True
    _attr_name = "Signal Strength"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "dBm"

    def __init__(self, coordinator, *, connectable: bool = True) -> None:
        super().__init__(coordinator)
        self._connectable = connectable
        self._tracker = SignalStrengthTracker()
        # Set in async_added_to_hass once the HA API surface is known.
        self._advertisement_callback_mode = "not_registered"
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_signal_strength"
        )
        self._attr_device_info = coordinator.device_info

    # Signal availability is the tracker's freshness, not the light's:
    # a stale advertisement expires this sensor to unavailable even
    # while other entities retain their last known state.
    @property
    def available(self) -> bool:
        import time

        return self._tracker.selected(time.monotonic()) is not None

    @property
    def native_value(self) -> int | None:
        import time

        reading = self._tracker.selected(time.monotonic())
        return reading.rssi_dbm if reading is not None else None

    @property
    def extra_state_attributes(self) -> dict:
        import time
        from datetime import datetime, timezone

        now = time.monotonic()
        reading = self._tracker.selected(now)
        if reading is None:
            return {
                "measurement_type": "bluetooth_advertisement",
                "advertisement_callback": self._advertisement_callback_mode,
            }
        return {
            "measurement_type": "bluetooth_advertisement",
            "advertisement_callback": self._advertisement_callback_mode,
            "receiver": reading.source,
            "last_seen": datetime.fromtimestamp(
                reading.received_wall, tz=timezone.utc
            ).isoformat(),
            "age_seconds": round(now - reading.received_monotonic, 1),
            "receivers": {
                item.source: item.rssi_dbm
                for item in self._tracker.fresh_readings(now)
            },
        }

    def _handle_coordinator_update(self) -> None:
        # Coordinator refreshes do not carry RSSI; advertisement
        # callbacks and the expiry tick own this entity's writes, so
        # the write throttle cannot be bypassed by light updates.
        return

    @callback
    def _ingest_service_info(self, service_info) -> None:
        import time

        if service_info is None:
            return
        # HA BluetoothServiceInfoBleak.time is MONOTONIC, not
        # Unix wall time (see signal_strength.monotonic_age).
        now_monotonic = time.monotonic()
        age = monotonic_age(
            getattr(service_info, "time", None), now_monotonic)
        if age is None:
            return
        if self._tracker.ingest(
            getattr(service_info, "rssi", None),
            getattr(service_info, "source", None),
            now_monotonic=now_monotonic - age,
            now_wall=time.time() - age,
        ):
            self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        added = getattr(super(), "async_added_to_hass", None)
        if added is not None:
            await added()
        import time
        from datetime import timedelta

        from homeassistant.components import bluetooth
        from homeassistant.helpers.event import async_track_time_interval

        address = self.coordinator.address
        # Seed from HA's last sighting only if it is still fresh; the
        # tracker expires it on the same stale rule as live callbacks.
        self._ingest_service_info(
            bluetooth.async_last_service_info(
                self.hass, address, connectable=self._connectable
            )
        )

        @callback
        def _on_advertisement(service_info, _change=None) -> None:
            # _change is present only on the change-driven fallback;
            # the every-advertisement callback passes one argument.
            self._ingest_service_info(service_info)

        register_every = getattr(
            bluetooth, "async_register_advertisement_callback", None
        )
        if callable(register_every):
            self._advertisement_callback_mode = "every_advertisement"
            self.async_on_remove(
                register_every(self.hass, _on_advertisement, address)
            )
        else:
            # Older HA without the every-advertisement API: keep the
            # change-driven callback and let the tick refresh from
            # manager history (timestamp-true; see _on_tick).
            self._advertisement_callback_mode = "change_driven_fallback"
            self.async_on_remove(
                bluetooth.async_register_callback(
                    self.hass,
                    _on_advertisement,
                    bluetooth.BluetoothCallbackMatcher(
                        address=address, connectable=self._connectable
                    ),
                    bluetooth.BluetoothScanningMode.PASSIVE,
                )
            )

        @callback
        def _on_tick(_now) -> None:
            if self._advertisement_callback_mode == "change_driven_fallback":
                # Identical advertisements never reach the
                # change-driven callback, but manager history keeps
                # the winning source's latest timestamp/RSSI.
                # Ingesting it is timestamp-true: stale history
                # expires on the same rule, nothing is made fresh.
                self._ingest_service_info(
                    bluetooth.async_last_service_info(
                        self.hass, address, connectable=self._connectable
                    )
                )
            if self._tracker.check_expiry(time.monotonic()):
                self.async_write_ha_state()

        self.async_on_remove(
            async_track_time_interval(self.hass, _on_tick, timedelta(seconds=30))
        )


class GoveeBLECameraStatus(GoveeBLEEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_translation_key = "camera_status"
    _attr_options = ["absent", "healthy", "incompatible", "unknown"]

    def __init__(self, coordinator: GoveeBLECoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_camera_status"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> str:
        if h6199_camera_controls_state(self.coordinator.model, self.coordinator) is not CapabilityState.SUPPORTED:
            return "unknown"
        return self.coordinator.camera_status


class GoveeIceMakerWorkStatus(GoveeApplianceEntity, SensorEntity):
    _attr_name = "Work Status"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["idle", "ice_making", "ice_full", "washing", "wash_finished", "scheduled", "unknown"]

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_work_status"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> str:
        return self.coordinator.work_status


class GoveeKettleTemperatureSensor(GoveeApplianceEntity, SensorEntity):
    """Current kettle water temperature from the APK shared BLE controller."""

    _attr_name = "Water Temperature"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: GoveeApplianceCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_water_temperature"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> float | None:
        return self.coordinator.temperature_c


class _GoveePassiveClimateSensor(GoveePassiveSensorEntity, SensorEntity):
    """Common entity plumbing for a passive Govee climate advertisement."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, suffix: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_{suffix}"
        self._attr_device_info = coordinator.device_info


class GoveePassiveTemperatureSensor(_GoveePassiveClimateSensor):
    _attr_name = "Temperature"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "temperature")

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.temperature_c if isinstance(data, (ClimateAdvertisement, EnvironmentAdvertisement)) else None


class GoveePassiveHumiditySensor(_GoveePassiveClimateSensor):
    _attr_name = "Humidity"
    _attr_device_class = SensorDeviceClass.HUMIDITY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "humidity")

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.humidity_pct if isinstance(data, (ClimateAdvertisement, EnvironmentAdvertisement)) else None


class GoveePassiveBatterySensor(_GoveePassiveClimateSensor):
    _attr_name = "Battery"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "battery")

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        return data.battery_pct if isinstance(data, ClimateAdvertisement) else None


class GoveePassiveCO2Sensor(_GoveePassiveClimateSensor):
    _attr_name = "Carbon Dioxide"
    _attr_device_class = SensorDeviceClass.CO2
    _attr_native_unit_of_measurement = "ppm"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "carbon_dioxide")

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        return data.co2_ppm if isinstance(data, EnvironmentAdvertisement) else None


class GoveePassivePM25Sensor(_GoveePassiveClimateSensor):
    _attr_name = "PM2.5"
    _attr_device_class = SensorDeviceClass.PM25
    _attr_native_unit_of_measurement = "µg/m³"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "pm25")

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        return data.pm25_ug_m3 if isinstance(data, EnvironmentAdvertisement) else None


class GoveePassiveProbeTemperatureSensor(GoveePassiveSensorEntity, SensorEntity):
    """One temperature probe reported by a passive Govee probe sensor."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(coordinator)
        self._probe = probe
        self._attr_name = f"Probe {probe} Temperature"
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_probe_{probe}_temperature"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.probes_c.get(self._probe) if isinstance(data, ProbeAdvertisement) else None


class GoveePassiveAmbientTemperatureSensor(GoveePassiveSensorEntity, SensorEntity):
    _attr_name = "Ambient Temperature"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_ambient_temperature"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.ambient_c if isinstance(data, ProbeAdvertisement) else None


class _GoveePassiveProbeAlarmSensor(GoveePassiveSensorEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int, suffix: str) -> None:
        super().__init__(coordinator)
        self._probe = probe
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_probe_{probe}_{suffix}"
        self._attr_device_info = coordinator.device_info


class GoveePassiveProbeHighAlarmSensor(_GoveePassiveProbeAlarmSensor):
    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(coordinator, probe, "high_alarm")
        self._attr_name = f"Probe {probe} High Temperature Alarm"

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.high_alarm_c.get(self._probe) if isinstance(data, ProbeAdvertisement) and data.high_alarm_c else None


class GoveePassiveProbeLowAlarmSensor(_GoveePassiveProbeAlarmSensor):
    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(coordinator, probe, "low_alarm")
        self._attr_name = f"Probe {probe} Low Temperature Alarm"

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.low_alarm_c.get(self._probe) if isinstance(data, ProbeAdvertisement) and data.low_alarm_c else None


class GoveePassiveDualProbeTemperatureSensor(GoveePassiveSensorEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(coordinator)
        self._probe = probe
        self._attr_name = f"Probe {probe} Temperature"
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_dual_probe_{probe}_temperature"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.probes_c.get(self._probe) if isinstance(data, DualProbeAdvertisement) else None


class GoveePassiveDualProbeHumiditySensor(_GoveePassiveClimateSensor):
    _attr_name = "Probe 1 Humidity"
    _attr_device_class = SensorDeviceClass.HUMIDITY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "dual_probe_1_humidity")

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.humidity_pct if isinstance(data, DualProbeAdvertisement) else None


class GoveePassiveDualProbeBatterySensor(_GoveePassiveClimateSensor):
    _attr_name = "Battery"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "dual_probe_battery")

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        return data.battery_pct if isinstance(data, DualProbeAdvertisement) else None


class GoveeSixProbeTemperatureSensor(GoveePassiveSensorEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(coordinator)
        self._probe = probe
        self._attr_name = f"Probe {probe} Temperature"
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_six_probe_{probe}_temperature"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data
        return data.probes_c.get(self._probe) if isinstance(data, SixProbeAdvertisement) else None


class GoveeSixProbeBatterySensor(_GoveePassiveClimateSensor):
    _attr_name = "Battery"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "six_probe_battery")

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        return data.battery_pct if isinstance(data, SixProbeAdvertisement) else None


class _GoveeH5610ProbeSensor(GoveePassiveSensorEntity, SensorEntity):
    """H5610 probe entity: exact beta/APK advertisement layout,
    advertisement-only, not hardware-verified (h5610_protocol)."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"
    _field = "temperature_c"

    def __init__(
        self, coordinator: GoveePassiveSensorCoordinator, probe: int,
        suffix: str, label: str,
    ) -> None:
        super().__init__(coordinator)
        self._probe = probe
        self._attr_name = f"Probe {probe} {label}"
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            f"_h5610_probe_{probe}_{suffix}"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def _reading(self):
        data = self.coordinator.data
        return data.reading(self._probe) if isinstance(
            data, H5610Advertisement
        ) else None

    @property
    def available(self) -> bool:
        reading = self._reading
        return (
            super().available
            and reading is not None
            and reading.connected
            and getattr(reading, self._field) is not None
        )

    @property
    def native_value(self) -> float | None:
        reading = self._reading
        if reading is None or not reading.connected:
            return None
        return getattr(reading, self._field)

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data
        return {
            "experimental": True,
            "hardware_proven": False,
            "evidence": "homebridge-govee 11.41.1-beta.17 + APK "
                        "H5610 advertisement parser; wire values are "
                        "Celsius regardless of the display-unit flag",
            "display_unit": (
                "fahrenheit" if isinstance(data, H5610Advertisement)
                and data.display_fahrenheit else "celsius"
            ),
        }


class GoveeH5610ProbeTemperatureSensor(_GoveeH5610ProbeSensor):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _field = "temperature_c"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(coordinator, probe, "temperature", "Temperature")


class GoveeH5610ProbeHighAlarmSensor(_GoveeH5610ProbeSensor):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _field = "high_alarm_c"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(
            coordinator, probe, "high_alarm", "High Temperature Alarm"
        )


class GoveeH5610ProbeLowAlarmSensor(_GoveeH5610ProbeSensor):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _field = "low_alarm_c"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, probe: int) -> None:
        super().__init__(
            coordinator, probe, "low_alarm", "Low Temperature Alarm"
        )


class GoveeH5610BatterySensor(_GoveePassiveClimateSensor):
    _attr_name = "Base Battery"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "h5610_battery")

    @property
    def available(self) -> bool:
        data = self.coordinator.data
        return (
            super().available
            and isinstance(data, H5610Advertisement)
            and data.battery_pct is not None
        )

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        return data.battery_pct if isinstance(data, H5610Advertisement) else None


class _GoveeMultiSensorEntity(GoveePassiveSensorEntity, SensorEntity):
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, role: str, suffix: str) -> None:
        super().__init__(coordinator)
        self._role = role
        self._attr_name = f"{role.title()} {self._label}"
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_{role}_{suffix}"
        self._attr_device_info = coordinator.device_info

    def _reading(self) -> ClimateAdvertisement | None:
        data = self.coordinator.data
        return data.readings.get(self._role) if isinstance(data, MultiSensorAdvertisement) else None


class GoveeMultiSensorTemperature(_GoveeMultiSensorEntity):
    _label = "Temperature"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = "°C"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, role: str) -> None:
        super().__init__(coordinator, role, "temperature")

    @property
    def native_value(self) -> float | None:
        reading = self._reading()
        return reading.temperature_c if reading else None


class GoveeMultiSensorHumidity(_GoveeMultiSensorEntity):
    _label = "Humidity"
    _attr_device_class = SensorDeviceClass.HUMIDITY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, role: str) -> None:
        super().__init__(coordinator, role, "humidity")

    @property
    def native_value(self) -> float | None:
        reading = self._reading()
        return reading.humidity_pct if reading else None


class GoveeMultiSensorBattery(_GoveeMultiSensorEntity):
    _label = "Battery"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator, role: str) -> None:
        super().__init__(coordinator, role, "battery")

    @property
    def native_value(self) -> int | None:
        reading = self._reading()
        return reading.battery_pct if reading else None


class GoveeEncryptedEventBatterySensor(_GoveePassiveClimateSensor):
    _attr_name = "Battery"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: GoveePassiveSensorCoordinator) -> None:
        super().__init__(coordinator, "encrypted_event_battery")

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        return data.battery_pct if isinstance(data, EncryptedEventAdvertisement) else None


class GoveePlugElectricSensor(GoveeApplianceEntity, SensorEntity):
    """H5086 electric reading (APK layout, source-derived, unproven)."""

    def __init__(self, coordinator, key: str, name: str, unit: str) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_name = name
        self._attr_native_unit_of_measurement = unit
        self._attr_unique_id = f"{coordinator.address.replace(':', '').lower()}_{key}"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self):
        return (self.coordinator.data or {}).get(self._key)


def _is_gateway_signal_descriptor(descriptor) -> bool:
    """Gateway-reported raw Signal byte (unit unproven, not dBm).

    Leaf sub-devices have no BLE address in the enumeration
    record, so they get no advertisement-RSSI sensor; traced
    leaves publish this gateway-reported diagnostic instead.
    Annotation only: no entity/unique ID change, no device
    class or unit promotion.
    """
    value_key = getattr(descriptor, "value_key", None)
    return value_key == "signal" or (
        isinstance(value_key, tuple) and value_key[-1:] == ("signal",)
    )


_SENSOR_DEVICE_CLASSES = {
    "temperature": SensorDeviceClass.TEMPERATURE,
    "humidity": SensorDeviceClass.HUMIDITY,
    "battery": SensorDeviceClass.BATTERY,
}
# H5901 remaining time is device minutes (unit "min").
if hasattr(SensorDeviceClass, "DURATION"):
    _SENSOR_DEVICE_CLASSES["duration"] = SensorDeviceClass.DURATION


class GoveeFamilySensor(GoveePassiveSensorEntity, SensorEntity):
    """One H5107/H5109/H5310/H5127 field, created when its data arrives."""

    def __init__(
        self, coordinator: GoveePassiveSensorCoordinator, descriptor: FamilyEntityDescriptor
    ) -> None:
        super().__init__(coordinator)
        self.descriptor = descriptor
        self._attr_name = descriptor.name
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_{descriptor.unique_suffix}"
        )
        self._attr_device_info = coordinator.device_info
        if descriptor.device_class in _SENSOR_DEVICE_CLASSES:
            self._attr_device_class = _SENSOR_DEVICE_CLASSES[descriptor.device_class]
        if descriptor.unit is not None:
            self._attr_native_unit_of_measurement = descriptor.unit
        if descriptor.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if descriptor.measurement:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self):
        data = self.coordinator.data
        return family_state_value(
            data if isinstance(data, FamilySensorState) else None,
            self.descriptor.value_key,
        )


class GoveeGatewayFamilySensor(GoveePassiveSensorEntity, SensorEntity):
    """One gateway H5107/H5109/H5310 field, created when its data arrives.

    Reads the leaf model's merged family state from the gateway
    coordinator; the descriptor/value-key shape is the same one the
    passive coordinator publishes, so no new value mapping is needed.
    """

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        leaf_model: str,
        descriptor: FamilyEntityDescriptor,
    ) -> None:
        super().__init__(coordinator)
        self.leaf_model = leaf_model
        self.descriptor = descriptor
        self._attr_name = f"{leaf_model} {descriptor.name}"
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            f"_{leaf_model.lower()}_{descriptor.unique_suffix}"
        )
        self._attr_device_info = coordinator.device_info
        if descriptor.device_class in _SENSOR_DEVICE_CLASSES:
            self._attr_device_class = _SENSOR_DEVICE_CLASSES[descriptor.device_class]
        if descriptor.unit is not None:
            self._attr_native_unit_of_measurement = descriptor.unit
        if descriptor.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if descriptor.measurement:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self) -> bool:
        # A failed/removed/reassigned leaf is unavailable, not stale.
        return super().available and self.native_value is not None

    @property
    def native_value(self):
        return family_state_value(
            self.coordinator.family_state(self.leaf_model),
            self.descriptor.value_key,
        )

    @property
    def extra_state_attributes(self):
        if _is_gateway_signal_descriptor(self.descriptor):
            return {"measurement_type": "gateway_reported"}
        return None


class GoveeGatewayLeakSensor(GoveePassiveSensorEntity, SensorEntity):
    """One gateway leak sub-device sensor field (battery/signal/raw)."""

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        sno: int,
        descriptor: GatewayLeakDescriptor,
    ) -> None:
        super().__init__(coordinator)
        self._sno = sno
        self.descriptor = descriptor
        self._attr_name = descriptor.name
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}_{descriptor.unique_suffix}"
        )
        self._attr_device_info = coordinator.device_info
        if descriptor.device_class in _SENSOR_DEVICE_CLASSES:
            self._attr_device_class = _SENSOR_DEVICE_CLASSES[descriptor.device_class]
        if descriptor.unit is not None:
            self._attr_native_unit_of_measurement = descriptor.unit
        if descriptor.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if descriptor.measurement:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self) -> bool:
        return (
            super().available
            and not self.coordinator.is_unreadable(self._sno)
            and self.coordinator.leak_reading(self._sno) is not None
        )

    @property
    def native_value(self):
        if self.coordinator.is_unreadable(self._sno):
            return None
        return gateway_leak_value(
            self.coordinator.leak_reading(self._sno),
            self.descriptor.value_key,
        )

    @property
    def extra_state_attributes(self):
        if _is_gateway_signal_descriptor(self.descriptor):
            return {"measurement_type": "gateway_reported"}
        return None


class GoveeGatewayH5901Sensor(GoveePassiveSensorEntity, SensorEntity):
    """Diagnostic H5901 status on a non-H5044 route: uninterpreted.

    The traced H5901Utils.D parser route is H5044-only, so a
    type-5 reply via another gateway publishes only sno/type echo
    + raw hex; online/battery/signal/valve state are unknown and
    no valve control is offered.
    """

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        sno: int,
    ) -> None:
        super().__init__(coordinator)
        self._sno = sno
        self._attr_name = f"H5901 {sno} Status (uninterpreted, experimental)"
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            f"_h5901_{sno}_status_uninterpreted"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def available(self) -> bool:
        return (
            super().available
            and not self.coordinator.is_unreadable(self._sno)
            and self.coordinator.h5901_status(self._sno) is not None
        )

    @property
    def native_value(self):
        status = self.coordinator.h5901_status(self._sno)
        return status.interpretation if status is not None else None

    @property
    def extra_state_attributes(self):
        status = self.coordinator.h5901_status(self._sno)
        if status is None:
            return None
        return {
            "sno": status.sno,
            "device_type": status.device_type,
            "raw_valid_hex": status.raw_valid_hex,
            "valve_state": "unknown",
            "experimental": True,
        }


class GoveeGatewayH5901FieldSensor(GoveePassiveSensorEntity, SensorEntity):
    """One parsed H5901 gateway-status field (H5901Utils.D).

    Created only when a status reply actually arrived via an
    H5044 gateway.  Offline/failed/removed leaves are unavailable
    with unknown values -- never a stale or fabricated closed.
    """

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        sno: int,
        descriptor: H5901Descriptor,
    ) -> None:
        super().__init__(coordinator)
        self._sno = sno
        self.descriptor = descriptor
        self._attr_name = f"{descriptor.name} (experimental)"
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            f"_{descriptor.unique_suffix}"
        )
        self._attr_device_info = coordinator.device_info
        if descriptor.device_class in _SENSOR_DEVICE_CLASSES:
            self._attr_device_class = _SENSOR_DEVICE_CLASSES[
                descriptor.device_class
            ]
        if descriptor.unit is not None:
            self._attr_native_unit_of_measurement = descriptor.unit
        if descriptor.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if descriptor.measurement:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self) -> bool:
        return (
            super().available
            and not self.coordinator.is_unreadable(self._sno)
            and self.native_value is not None
        )

    @property
    def native_value(self):
        if self.coordinator.is_unreadable(self._sno):
            return None
        return h5901_value(
            self.coordinator.h5901_status(self._sno),
            self.descriptor.value_key,
        )

    @property
    def extra_state_attributes(self):
        status = self.coordinator.h5901_status(self._sno)
        if status is None:
            return None
        attributes = {
            "sno": status.sno,
            "device_type": status.device_type,
            "raw_valid_hex": status.raw_valid_hex,
            "experimental": True,
        }
        if _is_gateway_signal_descriptor(self.descriptor):
            attributes["measurement_type"] = "gateway_reported"
        return attributes


class GoveeGatewayH5151Sensor(GoveePassiveSensorEntity, SensorEntity):
    """One H5151 gateway-info diagnostic (raw version/MAC hex).

    Version/MAC formatting is not in evidence, so the value is
    the raw valid-byte hex, labelled raw -- never an invented
    dotted version or MAC string.
    """

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: GoveeGatewayCoordinator,
        descriptor: H5151Descriptor,
    ) -> None:
        super().__init__(coordinator)
        self.descriptor = descriptor
        self._attr_name = f"{descriptor.name} (experimental)"
        self._attr_unique_id = (
            f"{coordinator.address.replace(':', '').lower()}"
            f"_{descriptor.unique_suffix}"
        )
        self._attr_device_info = coordinator.device_info

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def native_value(self):
        return h5151_value(
            self.coordinator.h5151_info, self.descriptor.value_key
        )
