"""Advertisement -> coordinator -> entity tests for H5107/H5109/H5310/H5127.

Offline only.  Minimal Home Assistant stubs let the real
passive_sensor_coordinator / sensor / binary_sensor modules load; heavy
sibling modules (light coordinator, const catalogue) are stubbed because
they are outside this lane.  Packet fixtures are exact bytes from the
layouts in sensor_family_protocol.py / LOCAL-SUPPORT-INVENTORY.md.
Nothing here is a hardware claim.

Run: python3 -m unittest discover -s tests -v
"""

import asyncio
import enum
import importlib
import pathlib
import struct
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "govee_connect_lane_b"


def _module(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


class _DataUpdateCoordinator:
    def __class_getitem__(cls, item):
        return cls

    def __init__(self, hass, logger, *, name=None):
        self.hass = hass
        self.data = None
        self.last_update_success = True
        self._listeners = []

    def async_add_listener(self, callback):
        self._listeners.append(callback)
        return lambda: self._listeners.remove(callback)

    def async_set_updated_data(self, data):
        self.data = data
        for callback in list(self._listeners):
            callback()

    async def async_shutdown(self):
        pass


class _CoordinatorEntity:
    def __class_getitem__(cls, item):
        return cls

    def __init__(self, coordinator):
        self.coordinator = coordinator

    @property
    def available(self):
        return True

    def _handle_coordinator_update(self):
        self.async_write_ha_state()

    def async_write_ha_state(self):
        pass


def _install_stubs():
    """Install HA + heavy-sibling stubs; return sys.modules keys added."""
    sensor_dc = enum.Enum(
        "SensorDeviceClass",
        "TEMPERATURE HUMIDITY BATTERY CO2 PM25 ENUM SIGNAL_STRENGTH",
    )
    binary_dc = enum.Enum(
        "BinarySensorDeviceClass",
        "OCCUPANCY MOTION WINDOW PRESENCE CONNECTIVITY PROBLEM",
    )
    bluetooth = _module(
        "homeassistant.components.bluetooth",
        async_register_callback=lambda *a, **k: (lambda: None),
        async_last_service_info=lambda *a, **k: None,
        BluetoothCallbackMatcher=lambda **k: k,
        BluetoothScanningMode=enum.Enum("BluetoothScanningMode", "PASSIVE ACTIVE"),
        BluetoothChange=object,
        BluetoothServiceInfoBleak=object,
    )
    stubs = {
        "homeassistant": _module("homeassistant"),
        "homeassistant.components": _module("homeassistant.components"),
        "homeassistant.components.bluetooth": bluetooth,
        "homeassistant.components.sensor": _module(
            "homeassistant.components.sensor",
            SensorDeviceClass=sensor_dc,
            SensorEntity=type("SensorEntity", (), {}),
            SensorStateClass=enum.Enum("SensorStateClass", "MEASUREMENT TOTAL_INCREASING"),
        ),
        "homeassistant.components.binary_sensor": _module(
            "homeassistant.components.binary_sensor",
            BinarySensorDeviceClass=binary_dc,
            BinarySensorEntity=type("BinarySensorEntity", (), {}),
        ),
        "homeassistant.const": _module(
            "homeassistant.const",
            EntityCategory=enum.Enum("EntityCategory", "DIAGNOSTIC CONFIG"),
        ),
        "homeassistant.core": _module(
            "homeassistant.core",
            CALLBACK_TYPE=object,
            HomeAssistant=object,
            callback=lambda func: func,
        ),
        "homeassistant.config_entries": _module(
            "homeassistant.config_entries", ConfigEntry=object
        ),
        "homeassistant.helpers": _module("homeassistant.helpers"),
        "homeassistant.helpers.device_registry": _module(
            "homeassistant.helpers.device_registry",
            DeviceInfo=lambda **k: k,
        ),
        "homeassistant.helpers.update_coordinator": _module(
            "homeassistant.helpers.update_coordinator",
            DataUpdateCoordinator=_DataUpdateCoordinator,
            CoordinatorEntity=_CoordinatorEntity,
        ),
        "homeassistant.helpers.entity_platform": _module(
            "homeassistant.helpers.entity_platform", AddEntitiesCallback=object
        ),
    }
    package = _module(PKG_NAME, GoveeBLEConfigEntry=object)
    package.__path__ = [str(PKG)]
    stubs[PKG_NAME] = package
    # Heavy siblings outside this lane, stubbed with only the names the
    # modules under test import at load time.
    stubs[f"{PKG_NAME}.const"] = _module(
        f"{PKG_NAME}.const",
        DOMAIN="govee_connect",
        ICE_MAKER_MODELS=frozenset(),
        KETTLE_TEMPERATURE_MODELS=frozenset(),
        PLUG_MODELS=frozenset(),
    )
    stubs[f"{PKG_NAME}.appliance_coordinator"] = _module(
        f"{PKG_NAME}.appliance_coordinator",
        GoveeApplianceCoordinator=type("GoveeApplianceCoordinator", (), {}),
    )
    # Gateway coordinator is a separate lane (batch 2): this file tests
    # passive entities only, so it stays stubbed here like the
    # appliance coordinator above.
    stubs[f"{PKG_NAME}.gateway_coordinator"] = _module(
        f"{PKG_NAME}.gateway_coordinator",
        GoveeGatewayCoordinator=type("GoveeGatewayCoordinator", (), {}),
    )
    stubs[f"{PKG_NAME}.coordinator"] = _module(
        f"{PKG_NAME}.coordinator",
        GoveeBLECoordinator=type("GoveeBLECoordinator", (), {}),
    )
    stubs[f"{PKG_NAME}.effect_contracts"] = _module(
        f"{PKG_NAME}.effect_contracts",
        CapabilityState=enum.Enum("CapabilityState", "SUPPORTED UNSUPPORTED"),
    )
    stubs[f"{PKG_NAME}.cloud_coordinator"] = _module(
        f"{PKG_NAME}.cloud_coordinator",
        GoveeCloudCoordinator=type("GoveeCloudCoordinator", (), {}),
    )
    stubs[f"{PKG_NAME}.video_applicability"] = _module(
        f"{PKG_NAME}.video_applicability",
        h6199_camera_controls_state=lambda *a: None,
    )
    added = [name for name in stubs if name not in sys.modules]
    sys.modules.update(stubs)
    return added


_ADDED = _install_stubs()
family = importlib.import_module(f"{PKG_NAME}.sensor_family_protocol")
coordinator_mod = importlib.import_module(f"{PKG_NAME}.passive_sensor_coordinator")
sensor_mod = importlib.import_module(f"{PKG_NAME}.sensor")
binary_mod = importlib.import_module(f"{PKG_NAME}.binary_sensor")
for _name in _ADDED:
    if not _name.startswith(PKG_NAME):
        sys.modules.pop(_name, None)

EPOCH = 1700000000
EPOCH_BE = bytes.fromhex("6553f100")
PACKED_21_5_45 = bytes.fromhex("03499a")  # 21.5 C / 45.0 %RH
PACKED_NEG5_30 = bytes.fromhex("80c47c")  # -5.0 C / 30.0 %RH


def h5107_slot(sno=1, online_battery=0x80 | 90, packed=PACKED_21_5_45, epoch=EPOCH_BE):
    return bytes((sno, 0xF1, online_battery)) + packed + epoch


def h5107_advertisement(*slots):
    payload = bytes(4) + b"".join(slots)
    return types.SimpleNamespace(
        name="GVH5107_ABCD",
        manufacturer_data={0xEC88: payload.ljust(24, b"\xff")},
        service_uuids=(),
    )


def h5109_frame(sno=1, epoch=EPOCH_BE):
    return (
        bytes((sno, 1, 0, 90, 0x12, 0x34)) + struct.pack("<b", -60)
        + epoch + struct.pack("<hh", 2550, 50) + bytes((1, 0))
    )


def h5310_frame(sno=2, epoch=EPOCH_BE, flags=0x80 | 0x40 | 0x20 | (2 << 3)):
    # packed word: temp 25.0 (650), calibration 0.0 (400), third 50.0 (500)
    return (
        bytes((sno, 8, 0, 0x80 | 85, 0x21, 0x10)) + struct.pack("<b", -70)
        + epoch + bytes.fromhex("8a820c7d") + bytes((flags, 0))
    )


class FakeEntry:
    def __init__(self, coordinator):
        self.runtime_data = coordinator
        self.unload_callbacks = []

    def async_on_unload(self, callback):
        self.unload_callbacks.append(callback)


class FamilyEntityTestCase(unittest.TestCase):
    def setUp(self, model="H5107"):
        self.coordinator = coordinator_mod.GoveePassiveSensorCoordinator(
            None, "AA:BB:CC:DD:EE:FF", model
        )
        self.entry = FakeEntry(self.coordinator)
        self.sensors = []
        self.binaries = []
        asyncio.run(
            sensor_mod.async_setup_entry(None, self.entry, self.sensors.extend)
        )
        asyncio.run(
            binary_mod.async_setup_entry(None, self.entry, self.binaries.extend)
        )

    def sensor_value(self, suffix):
        for entity in self.sensors:
            if entity._attr_unique_id.endswith("_" + suffix):
                return entity.native_value
        self.fail(f"no sensor entity for {suffix}: "
                  f"{[e._attr_unique_id for e in self.sensors]}")

    def binary_value(self, suffix):
        for entity in self.binaries:
            if entity._attr_unique_id.endswith("_" + suffix):
                return entity.is_on
        self.fail(f"no binary entity for {suffix}: "
                  f"{[e._attr_unique_id for e in self.binaries]}")

    def has_sensor(self, suffix):
        return any(
            e._attr_unique_id.endswith("_" + suffix) for e in self.sensors
        )

    def advertise(self, info):
        self.coordinator._async_on_advertisement(info, None)


class H5107EntityTests(FamilyEntityTestCase):
    def test_entities_created_from_advertisement_two_slots(self):
        self.setUp("H5107")
        # Nothing speculative before any advertisement, apart from
        # the always-present signal-strength diagnostic.
        self.assertEqual(
            [e._attr_unique_id for e in self.sensors],
            ["aabbccddeeff_signal_strength"],
        )
        self.assertEqual(self.binaries, [])
        self.advertise(h5107_advertisement(
            h5107_slot(1), h5107_slot(2, 80, PACKED_NEG5_30)
        ))
        self.assertEqual(self.sensor_value("sub_1_temperature"), 21.5)
        self.assertEqual(self.sensor_value("sub_1_humidity"), 45.0)
        self.assertEqual(self.sensor_value("sub_1_battery"), 90)
        self.assertTrue(self.binary_value("sub_1_online"))
        self.assertEqual(self.sensor_value("sub_2_temperature"), -5.0)
        self.assertEqual(self.sensor_value("sub_2_battery"), 80)
        self.assertFalse(self.binary_value("sub_2_online"))

    def test_rotating_slots_do_not_wipe_each_other(self):
        self.setUp("H5107")
        self.advertise(h5107_advertisement(h5107_slot(1), h5107_slot(2)))
        newer = (EPOCH + 60).to_bytes(4, "big")
        self.advertise(h5107_advertisement(
            h5107_slot(3, packed=PACKED_NEG5_30, epoch=newer),
            h5107_slot(4, epoch=newer),
        ))
        # Sno 1/2 retained while sno 3/4 rotate in.
        self.assertEqual(self.sensor_value("sub_1_temperature"), 21.5)
        self.assertEqual(self.sensor_value("sub_3_temperature"), -5.0)
        self.assertEqual(self.sensor_value("sub_4_temperature"), 21.5)
        # An older-epoch retransmission never replaces the newer reading.
        self.advertise(h5107_advertisement(
            h5107_slot(3, packed=PACKED_21_5_45, epoch=EPOCH_BE),
            h5107_slot(4, epoch=newer),
        ))
        self.assertEqual(self.sensor_value("sub_3_temperature"), -5.0)
        # No duplicate entities on repeated advertisements.
        suffixes = [e._attr_unique_id for e in self.sensors]
        self.assertEqual(len(suffixes), len(set(suffixes)))

    def test_status_and_warning_frames_create_entities(self):
        self.setUp("H5107")
        self.advertise(h5107_advertisement(h5107_slot(1), h5107_slot(2)))
        cali_value = (12 * 10000 + 34) | (0x40 << 16)
        status = (
            bytes((1, 0xF1, 0x80 | 88)) + PACKED_21_5_45 + EPOCH_BE
            + b"\x00\x00" + struct.pack("<b", -60)
            + cali_value.to_bytes(3, "big") + bytes((0x80,))
        )
        self.assertTrue(self.coordinator.ingest_h5107_status_frame(status))
        self.assertEqual(self.sensor_value("sub_1_signal"), -60)
        self.assertEqual(
            self.sensor_value("sub_1_temperature_calibration_raw"), 12
        )
        self.assertEqual(self.sensor_value("sub_1_humidity_calibration_raw"), -34)
        self.assertTrue(self.binary_value("sub_1_power_save"))
        self.assertTrue(self.binary_value("sub_1_long_life_enabled"))
        # Status reading merged, advertisement groups retained.
        self.assertEqual(self.sensor_value("sub_2_temperature"), 21.5)

        temp_warning = bytes((1, 3, 1)) + struct.pack(">hh", 500, 3000)
        hum_warning = bytes((1, 4, 0)) + struct.pack(">hh", 3000, 8000)
        self.assertTrue(self.coordinator.ingest_warning_range(temp_warning))
        self.assertTrue(self.binary_value("warning_1_temperature_enabled"))
        self.assertEqual(
            self.sensor_value("warning_1_temperature_minimum_raw"), 500
        )
        self.assertEqual(
            self.sensor_value("warning_1_temperature_maximum_raw"), 3000
        )
        # Humidity range merges without wiping the temperature range.
        self.assertTrue(self.coordinator.ingest_warning_range(hum_warning))
        self.assertFalse(self.binary_value("warning_1_humidity_enabled"))
        self.assertTrue(self.binary_value("warning_1_temperature_enabled"))
        # Inverted range is rejected, as in the APK.
        self.assertFalse(self.coordinator.ingest_warning_range(
            bytes((1, 3, 1)) + struct.pack(">hh", 3000, 500)
        ))


class PoolEntityTests(FamilyEntityTestCase):
    def test_h5109_frame_and_warning_entities(self):
        self.setUp("H5109")
        self.assertEqual(
            [e._attr_unique_id for e in self.sensors],
            ["aabbccddeeff_signal_strength"],
        )
        self.assertEqual(self.binaries, [])
        # Advertisement alone proves no pool reading: the manufacturer
        # payload mapping is unproven in the inventory, so none is claimed.
        self.advertise(types.SimpleNamespace(
            name="GVH5109_ABCD",
            manufacturer_data={0xEC88: h5109_frame()},
            service_uuids=(),
        ))
        self.assertIsNone(self.coordinator.data)
        self.assertEqual(
            [e._attr_unique_id for e in self.sensors],
            ["aabbccddeeff_signal_strength"],
        )
        self.assertEqual(self.binaries, [])

        self.assertTrue(self.coordinator.ingest_pool_frame(h5109_frame()))
        self.assertEqual(self.sensor_value("pool_1_temperature"), 25.5)
        self.assertEqual(self.sensor_value("pool_1_battery"), 90)
        self.assertEqual(self.sensor_value("pool_1_signal"), -60)
        self.assertEqual(
            self.sensor_value("pool_1_temperature_calibration"), 0.5
        )
        self.assertTrue(self.binary_value("pool_1_power_save"))
        self.assertTrue(self.binary_value("pool_1_long_life_enabled"))
        self.assertEqual(self.sensor_value("pool_1_software_version"), "1.2")
        self.assertEqual(self.sensor_value("pool_1_hardware_version"), "3.4")
        self.assertTrue(self.coordinator.ingest_warning_range(
            bytes((1, 0, 1)) + struct.pack(">hh", 1000, 3000)
        ))
        self.assertTrue(self.binary_value("warning_1_temperature_enabled"))
        self.assertEqual(
            self.sensor_value("warning_1_temperature_maximum_raw"), 3000
        )
        # A frame for the other pool model is not accepted here.
        self.assertFalse(self.coordinator.ingest_pool_frame(h5310_frame()))

    def test_h5310_scan_record_entities_and_epoch_order(self):
        self.setUp("H5310")
        record = (bytes(31) + h5310_frame()).ljust(62, b"\x00")
        self.assertTrue(self.coordinator.ingest_pool_scan_record(record, sno=2))
        self.assertEqual(self.sensor_value("pool_2_temperature"), 25.0)
        self.assertEqual(self.sensor_value("pool_2_battery"), 85)
        self.assertEqual(
            self.sensor_value("pool_2_temperature_calibration"), 0.0
        )
        self.assertEqual(self.sensor_value("pool_2_packed_third_raw"), 50.0)
        self.assertEqual(self.sensor_value("pool_2_close_warning_code"), 2)
        self.assertTrue(self.binary_value("pool_2_gateway_warning"))
        self.assertTrue(self.binary_value("pool_2_fahrenheit_open"))
        self.assertTrue(self.binary_value("pool_2_power_save"))
        # Older-epoch frame does not replace the retained reading.
        older = h5310_frame(epoch=(EPOCH - 60).to_bytes(4, "big"), flags=0)
        self.assertTrue(self.coordinator.ingest_pool_frame(older))
        self.assertTrue(self.binary_value("pool_2_gateway_warning"))


class PresenceEntityTests(FamilyEntityTestCase):
    def status_frame(self, kind, valid):
        return bytes((0xAA, kind)) + bytes(valid).ljust(17, b"\x00") + b"\x00"

    def test_presence_advertisement_and_extras_firmware_gate(self):
        self.setUp("H5127")
        self.advertise(types.SimpleNamespace(
            name="GVH5127_ABCD",
            manufacturer_data={0xEC88: bytes.fromhex("ec0001010111")},
            service_uuids=(),
        ))
        self.assertTrue(self.binary_value("occupancy"))
        self.assertTrue(self.binary_value("motion"))

        frames = [
            self.status_frame(0x1F, bytes((1,))),
            self.status_frame(5, bytes((1,)) + struct.pack(">HHH", 300, 60, 10)),
            self.status_frame(0x1A, bytes((4, 0, 0, 7))),
        ]
        # Below the BLE SW 1.00.10 gate: no radar-sensitivity extra.
        self.assertTrue(self.coordinator.ingest_h5127_status_frames(
            frames, ble_software_version="1.00.9"
        ))
        self.assertFalse(self.has_sensor("radar_sensitivity"))
        self.assertTrue(self.binary_value("only_identify_human"))
        self.assertEqual(self.sensor_value("check_distance"), 300)
        self.assertEqual(self.sensor_value("no_human_judge_time"), 60)
        self.assertEqual(self.sensor_value("has_human_judge_time"), 10)
        # Occupancy retained while status groups merge in.
        self.assertTrue(self.binary_value("occupancy"))

        # Rotating group: exclusion batch must not wipe check distance.
        self.assertTrue(self.coordinator.ingest_h5127_status_frames(
            [self.status_frame(5, bytes((3, 0, 1)) + struct.pack(">HH", 100, 200))],
            ble_software_version="1.00.9",
        ))
        self.assertEqual(self.sensor_value("check_distance"), 300)
        self.assertEqual(self.sensor_value("target_exclusion_start"), 100)
        self.assertEqual(self.sensor_value("target_exclusion_end"), 200)

        # At the gate the radar extra appears.
        self.assertTrue(self.coordinator.ingest_h5127_status_frames(
            [self.status_frame(0x1A, bytes((4, 0, 0, 7)))],
            ble_software_version="1.00.10",
        ))
        self.assertEqual(self.sensor_value("radar_sensitivity"), 7)

    def test_radar_gate_numeric_version_compare(self):
        self.assertFalse(family.presence_radar_sensitivity_allowed("1.00.9"))
        self.assertFalse(family.presence_radar_sensitivity_allowed("1.00.09"))
        self.assertFalse(family.presence_radar_sensitivity_allowed(None))
        self.assertTrue(family.presence_radar_sensitivity_allowed("1.00.10"))
        self.assertTrue(family.presence_radar_sensitivity_allowed("1.00.13"))


class StaleExpiryTests(unittest.TestCase):
    def test_sub_sensor_expires_after_freshness_window(self):
        tracker = family.FamilySensorTracker("H5107")
        payload = bytes(4) + h5107_slot(1) + h5107_slot(2)
        state = tracker.update_h5107_advertisement(
            "GVH5107_ABCD", {1: payload}, now=0.0
        )
        self.assertEqual(sorted(state.sub_sensors), [1, 2])
        later = family.SUB_SENSOR_FRESHNESS_SECONDS + 1
        payload = bytes(4) + h5107_slot(3, epoch=(EPOCH + 60).to_bytes(4, "big"))
        state = tracker.update_h5107_advertisement(
            "GVH5107_ABCD", {1: payload.ljust(24, b"\xff")}, now=later
        )
        self.assertEqual(sorted(state.sub_sensors), [3])
        self.assertIsNone(
            family.family_state_value(state, ("sub", 1, "temperature_c"))
        )

    def test_pool_expires_and_descriptors_follow_state(self):
        tracker = family.FamilySensorTracker("H5109")
        state = tracker.update_pool_frame(h5109_frame(1), now=0.0)
        self.assertIn(
            "pool_1_temperature",
            [d.unique_suffix for d in family.family_entity_descriptors(state)],
        )
        later = family.SUB_SENSOR_FRESHNESS_SECONDS + 1
        state = tracker.update_pool_frame(
            h5109_frame(2, epoch=(EPOCH + 60).to_bytes(4, "big")), now=later
        )
        self.assertEqual(sorted(state.pool), [2])
        self.assertIsNone(
            family.family_state_value(state, ("pool", 1, "temperature_c"))
        )


class SignalStrengthEntityTests(FamilyEntityTestCase):
    """Diagnostic RSSI entity on a passive BLE entry (same device)."""

    def _signal_entity(self):
        matches = [
            e for e in self.sensors
            if e._attr_unique_id.endswith("_signal_strength")
        ]
        self.assertEqual(len(matches), 1)
        return matches[0]

    def test_created_once_with_stable_id_and_classification(self):
        entity = self._signal_entity()
        self.assertEqual(
            entity._attr_unique_id, "aabbccddeeff_signal_strength")
        self.assertEqual(
            entity._attr_device_class.name, "SIGNAL_STRENGTH")
        self.assertEqual(entity._attr_native_unit_of_measurement, "dBm")
        self.assertEqual(entity._attr_entity_category.name, "DIAGNOSTIC")
        self.assertEqual(entity._attr_device_info, self.coordinator.device_info)
        # No advertisement yet: unavailable, never a fabricated zero.
        self.assertFalse(entity.available)
        self.assertIsNone(entity.native_value)

    def test_advertisement_ingest_and_attributes(self):
        import time as _time

        entity = self._signal_entity()
        writes = []
        entity.async_write_ha_state = lambda: writes.append(entity.native_value)
        entity._ingest_service_info(types.SimpleNamespace(
            rssi=-57, source="fishy", time=_time.time()))
        self.assertTrue(entity.available)
        self.assertEqual(entity.native_value, -57)
        attrs = entity.extra_state_attributes
        self.assertEqual(attrs["receiver"], "fishy")
        self.assertEqual(attrs["measurement_type"], "bluetooth_advertisement")
        self.assertEqual(writes, [-57])
        # Missing RSSI does not overwrite or zero the reading.
        entity._ingest_service_info(types.SimpleNamespace(
            rssi=None, source="hci0", time=_time.time()))
        self.assertEqual(entity.native_value, -57)

    def test_async_added_registers_and_unloads_cleanly(self):
        entity = self._signal_entity()
        entity.hass = object()
        removed = []
        entity.async_on_remove = removed.append
        callbacks = {}

        def fake_register(hass, callback, matcher, mode):
            callbacks["advertisement"] = (callback, matcher, mode)
            return lambda: removed.append("advertisement-unsub")

        bluetooth_stub = _module(
            "homeassistant.components.bluetooth",
            async_register_callback=fake_register,
            async_last_service_info=lambda *a, **k: None,
            BluetoothCallbackMatcher=lambda **k: k,
            BluetoothScanningMode=enum.Enum(
                "BluetoothScanningMode", "PASSIVE ACTIVE"),
        )
        event_stub = _module(
            "homeassistant.helpers.event",
            async_track_time_interval=lambda hass, cb, interval: (
                callbacks.__setitem__("tick", cb),
                lambda: removed.append("tick-unsub"),
            )[1],
        )
        saved = {name: sys.modules.get(name) for name in
                 ("homeassistant.components.bluetooth",
                  "homeassistant.helpers.event")}
        sys.modules["homeassistant.components.bluetooth"] = bluetooth_stub
        sys.modules["homeassistant.helpers.event"] = event_stub
        try:
            asyncio.run(entity.async_added_to_hass())
        finally:
            for name, module in saved.items():
                if module is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = module
        # Passive entry: non-connectable matcher for its address.
        _callback, matcher, _mode = callbacks["advertisement"]
        self.assertEqual(matcher["address"], "AA:BB:CC:DD:EE:FF")
        self.assertFalse(matcher["connectable"])
        self.assertIn("tick", callbacks)
        # Both unsubscribes were registered for unload; calling them
        # (what HA does on unload) cleans up without duplicates.
        self.assertEqual(len(removed), 2)
        for unsub in list(removed):
            unsub()
        self.assertEqual(
            sorted(removed[2:]), ["advertisement-unsub", "tick-unsub"])


class GatewayLeafSignalAnnotationTests(unittest.TestCase):
    """Gateway-reported raw Signal: annotation only, IDs unchanged.

    Leaves have no BLE address in the enumeration record, so no
    advertisement-RSSI sensor; the raw Signal diagnostic gets
    measurement_type=gateway_reported, no dBm/device-class claim.
    """

    def _descriptor(self, suffix, value_key):
        return types.SimpleNamespace(
            name="Signal", unique_suffix=suffix, device_class=None,
            unit=None, diagnostic=True, measurement=False,
            value_key=value_key,
        )

    def _coordinator(self):
        return types.SimpleNamespace(
            address="AA:BB:CC:DD:EE:FF", device_info={}, data=object(),
            family_state=lambda model: None,
            leak_reading=lambda sno: None,
            is_unreadable=lambda sno: False,
            h5901_status=lambda sno: types.SimpleNamespace(
                sno=sno, device_type=5, raw_valid_hex="00"),
        )

    def test_gateway_signal_entities_annotated_ids_unchanged(self):
        coord = self._coordinator()
        family = sensor_mod.GoveeGatewayFamilySensor(
            coord, "H5107",
            self._descriptor("sub_1_signal", ("status", 1, "signal")))
        self.assertEqual(
            family._attr_unique_id, "aabbccddeeff_h5107_sub_1_signal")
        self.assertEqual(
            family.extra_state_attributes,
            {"measurement_type": "gateway_reported"})
        leak = sensor_mod.GoveeGatewayLeakSensor(
            coord, 2, self._descriptor("leak_2_signal", ("signal",)))
        self.assertEqual(leak._attr_unique_id, "aabbccddeeff_leak_2_signal")
        self.assertEqual(
            leak.extra_state_attributes,
            {"measurement_type": "gateway_reported"})
        h5901 = sensor_mod.GoveeGatewayH5901FieldSensor(
            coord, 3, self._descriptor("h5901_3_signal", "signal"))
        self.assertEqual(
            h5901._attr_unique_id, "aabbccddeeff_h5901_3_signal")
        self.assertEqual(
            h5901.extra_state_attributes["measurement_type"],
            "gateway_reported")
        # Non-signal gateway fields get no such annotation.
        battery = sensor_mod.GoveeGatewayLeakSensor(
            coord, 2, self._descriptor("leak_2_battery", ("battery",)))
        self.assertIsNone(battery.extra_state_attributes)


if __name__ == "__main__":
    unittest.main()
