"""Batch C (v0.7.4 review F4/F5): RSSI freshness + GATT diagnostics.

F4 reproduction: HA's change-driven ``async_register_callback`` does
not dispatch identical advertisements (habluetooth manager identical
short-circuit), so an RSSI sensor fed only by it starves while the
device keeps advertising.  These tests simulate that manager
contract with a fake Bluetooth registry: every advertisement reaches
``async_register_advertisement_callback`` subscribers (per scanner,
before arbitration), while change-driven subscribers only see payload
changes.  Identical payloads with advancing monotonic timestamps and
changing RSSI must keep the sensor fresh beyond 180 s, multi-proxy
attribution must survive, and expiry must still happen after packets
cease.  The older-HA fallback (no every-advertisement API) must be
disclosed and refresh from manager history on the tick.

F5: a diagnostic actual-GATT-connected binary sensor for ordinary BLE
lights, separate from RSSI/reachability; idle disconnect is off, not
unavailable; unknown session state is unknown, never fabricated.

Offline only; nothing here is a hardware claim.
"""

from __future__ import annotations

import asyncio
import enum
import importlib
import pathlib
import sys
import time
import types
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "govee_connect_batchc"
ADDRESS = "AA:BB:CC:DD:EE:FF"


def _module(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


class _DataUpdateCoordinator:
    def __class_getitem__(cls, item):
        return cls

    def __init__(self, hass, logger, *, name=None, update_interval=None):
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
        self.hass = None
        self.writes = 0
        self._remove_callbacks = []

    @property
    def available(self):
        return True

    def _handle_coordinator_update(self):
        self.async_write_ha_state()

    def async_write_ha_state(self):
        self.writes += 1

    def async_on_remove(self, callback):
        self._remove_callbacks.append(callback)

    async def async_added_to_hass(self):
        pass

    def simulate_unload(self):
        for callback in list(self._remove_callbacks):
            callback()
        self._remove_callbacks.clear()


class FakeBluetooth:
    """Simulates the habluetooth manager dispatch contract.

    Every advertisement goes to per-address advertisement callbacks
    (once per scanner, before arbitration/history).  Change-driven
    callbacks only fire when the payload key changes.  Manager
    history (``async_last_service_info``) keeps the winning source's
    latest sighting.
    """

    def __init__(self, *, every_advertisement=True):
        self.advertisement_callbacks = {}
        self.change_callbacks = {}
        self.last_info = None
        self._last_payload = None
        self.module = _module(
            "homeassistant.components.bluetooth",
            async_register_callback=self._register_change,
            async_last_service_info=lambda hass, address, connectable=True:
                self.last_info,
            BluetoothCallbackMatcher=lambda **k: k,
            BluetoothScanningMode=enum.Enum(
                "BluetoothScanningMode", "PASSIVE ACTIVE"),
            BluetoothChange=object,
            BluetoothServiceInfoBleak=object,
        )
        if every_advertisement:
            self.module.async_register_advertisement_callback = (
                self._register_advertisement)

    def _register_advertisement(self, hass, callback, address):
        callbacks = self.advertisement_callbacks.setdefault(address, set())
        callbacks.add(callback)
        return lambda: callbacks.discard(callback)

    def _register_change(self, hass, callback, matcher, mode):
        address = matcher["address"]
        callbacks = self.change_callbacks.setdefault(address, set())
        callbacks.add(callback)
        return lambda: callbacks.discard(callback)

    def receive(self, info, *, payload="identical", winner=True):
        for callback in list(
                self.advertisement_callbacks.get(ADDRESS, ())):
            callback(info)
        if winner:
            self.last_info = info
        if payload != self._last_payload:
            self._last_payload = payload
            for callback in list(self.change_callbacks.get(ADDRESS, ())):
                callback(info, None)


def _install_stubs():
    sensor_dc = enum.Enum(
        "SensorDeviceClass",
        "TEMPERATURE HUMIDITY BATTERY CO2 PM25 ENUM SIGNAL_STRENGTH DURATION",
    )
    binary_dc = enum.Enum(
        "BinarySensorDeviceClass",
        "OCCUPANCY MOTION WINDOW PRESENCE CONNECTIVITY PROBLEM MOISTURE BATTERY",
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
            SensorStateClass=enum.Enum(
                "SensorStateClass", "MEASUREMENT TOTAL_INCREASING"),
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
            "homeassistant.config_entries", ConfigEntry=object),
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
            "homeassistant.helpers.entity_platform",
            AddEntitiesCallback=object),
        "homeassistant.helpers.event": _module(
            "homeassistant.helpers.event",
            async_track_time_interval=lambda hass, cb, interval: (
                lambda: None),
        ),
    }
    package = _module(PKG_NAME, GoveeBLEConfigEntry=object)
    package.__path__ = [str(PKG)]
    stubs[PKG_NAME] = package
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
    stubs[f"{PKG_NAME}.h5199_coordinator"] = _module(
        f"{PKG_NAME}.h5199_coordinator",
        H5199Coordinator=type("H5199Coordinator", (), {}),
    )
    stubs[f"{PKG_NAME}.video_applicability"] = _module(
        f"{PKG_NAME}.video_applicability",
        h6199_camera_controls_state=lambda *a: None,
    )
    added = [name for name in stubs if name not in sys.modules]
    sys.modules.update(stubs)
    return added


_ADDED = _install_stubs()
passive_mod = importlib.import_module(f"{PKG_NAME}.passive_sensor_coordinator")
sensor_mod = importlib.import_module(f"{PKG_NAME}.sensor")
binary_mod = importlib.import_module(f"{PKG_NAME}.binary_sensor")
coordinator_stub = sys.modules[f"{PKG_NAME}.coordinator"]
for _name in _ADDED:
    if not _name.startswith(PKG_NAME):
        sys.modules.pop(_name, None)


class FakeClock:
    def __init__(self, start=10_000.0):
        self.now = start

    def monotonic(self):
        return self.now

    def wall(self):
        return 1_700_000_000.0 + (self.now - 10_000.0)


def _info(clock, rssi, source):
    return types.SimpleNamespace(
        address=ADDRESS, rssi=rssi, source=source, time=clock.now,
        name="Govee_H613E", manufacturer_data={}, service_data={},
        service_uuids=(), connectable=True,
    )


class SignalFreshnessTests(unittest.TestCase):
    def _entity(self, fake_bluetooth, clock):
        coordinator = types.SimpleNamespace(
            address=ADDRESS, device_info={"identifiers": {("x", ADDRESS)}})
        entity = sensor_mod.GoveeSignalStrengthSensor(coordinator)
        entity.hass = object()
        self.tick = {}
        event_stub = _module(
            "homeassistant.helpers.event",
            async_track_time_interval=lambda hass, cb, interval: (
                self.tick.__setitem__("cb", cb), lambda: None)[1],
        )
        saved = {name: sys.modules.get(name) for name in (
            "homeassistant", "homeassistant.components",
            "homeassistant.components.bluetooth", "homeassistant.helpers",
            "homeassistant.helpers.event")}
        components = _module("homeassistant.components",
                             bluetooth=fake_bluetooth.module)
        helpers = _module("homeassistant.helpers", event=event_stub)
        sys.modules["homeassistant"] = _module(
            "homeassistant", components=components, helpers=helpers)
        sys.modules["homeassistant.components"] = components
        sys.modules["homeassistant.components.bluetooth"] = fake_bluetooth.module
        sys.modules["homeassistant.helpers"] = helpers
        sys.modules["homeassistant.helpers.event"] = event_stub
        try:
            with mock.patch.object(time, "monotonic", clock.monotonic), \
                    mock.patch.object(time, "time", clock.wall):
                asyncio.run(entity.async_added_to_hass())
        finally:
            for name, module in saved.items():
                if module is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = module
        return entity

    def test_identical_advertisements_stay_fresh_beyond_180s(self):
        """F4 starvation reproduction: unchanged payload, changing RSSI."""
        clock = FakeClock()
        fake = FakeBluetooth(every_advertisement=True)
        entity = self._entity(fake, clock)
        self.assertEqual(entity._attr_unique_id,
                         "aabbccddeeff_signal_strength")
        with mock.patch.object(time, "monotonic", clock.monotonic), \
                mock.patch.object(time, "time", clock.wall):
            # Identical payload every 60 s for 10 minutes; only the
            # timestamp/RSSI change, alternating two proxies.  The
            # weaker proxy never wins manager arbitration.
            for step in range(11):
                clock.now = 10_000.0 + step * 60
                fake.receive(_info(clock, -70 + step, "hci0"))
                fake.receive(_info(clock, -85, "proxy-weak"), winner=False)
                self.tick["cb"](None)
                self.assertTrue(entity.available, f"step {step}")
            self.assertEqual(entity.native_value, -60)
            attrs = entity.extra_state_attributes
            self.assertEqual(attrs["receiver"], "hci0")
            self.assertEqual(attrs["receivers"],
                             {"hci0": -60, "proxy-weak": -85})
            self.assertEqual(attrs["advertisement_callback"],
                             "every_advertisement")
            # Packets cease: stale expiry still happens, no invented RSSI.
            clock.now += 181
            self.tick["cb"](None)
            self.assertFalse(entity.available)
            self.assertIsNone(entity.native_value)

    def test_unload_unsubscribes_advertisement_callback(self):
        clock = FakeClock()
        fake = FakeBluetooth(every_advertisement=True)
        entity = self._entity(fake, clock)
        with mock.patch.object(time, "monotonic", clock.monotonic), \
                mock.patch.object(time, "time", clock.wall):
            fake.receive(_info(clock, -60, "hci0"))
            self.assertEqual(entity.native_value, -60)
            entity.simulate_unload()
            self.assertEqual(fake.advertisement_callbacks[ADDRESS], set())
            clock.now += 60
            fake.receive(_info(clock, -40, "hci0"))
            # No post-unload ingestion.
            self.assertEqual(entity.native_value, -60)

    def test_fallback_without_every_advertisement_api_is_honest(self):
        """Older HA: change-driven callback + tick refresh from history."""
        clock = FakeClock()
        fake = FakeBluetooth(every_advertisement=False)
        entity = self._entity(fake, clock)
        with mock.patch.object(time, "monotonic", clock.monotonic), \
                mock.patch.object(time, "time", clock.wall):
            for step in range(8):
                clock.now = 10_000.0 + step * 60
                # Identical payload: change callback starves, but the
                # manager history timestamp advances; tick refreshes.
                fake.receive(_info(clock, -66, "hci0"))
                self.tick["cb"](None)
                self.assertTrue(entity.available, f"step {step}")
            self.assertEqual(entity.native_value, -66)
            self.assertEqual(
                entity.extra_state_attributes["advertisement_callback"],
                "change_driven_fallback")
            clock.now += 181
            self.tick["cb"](None)
            self.assertFalse(entity.available)
            self.assertIsNone(entity.native_value)

    def test_out_of_order_packet_does_not_regress_reading(self):
        clock = FakeClock()
        fake = FakeBluetooth(every_advertisement=True)
        entity = self._entity(fake, clock)
        with mock.patch.object(time, "monotonic", clock.monotonic), \
                mock.patch.object(time, "time", clock.wall):
            fake.receive(_info(clock, -55, "hci0"))
            older = _info(clock, -90, "hci0")
            older.time = clock.now - 30
            fake.receive(older)
            self.assertEqual(entity.native_value, -55)
            clock.now += 170
            self.assertTrue(entity.available)


class PassivePollFreshnessTests(unittest.TestCase):
    """Sibling: passive poll compared wall time to monotonic stamps."""

    def test_poll_refresh_uses_monotonic_manager_timestamp(self):
        clock = FakeClock()
        fake = FakeBluetooth(every_advertisement=True)
        coordinator = passive_mod.GoveePassiveSensorCoordinator(
            None, ADDRESS, "H5075")
        reading = types.SimpleNamespace(model="H5075")
        coordinator._parse = lambda info: reading
        coordinator.data = reading
        coordinator._last_seen_monotonic = clock.now - 700  # stale
        fake.last_info = _info(clock, -60, "hci0")
        saved = sys.modules.get("homeassistant.components.bluetooth")
        # passive module bound bluetooth at import; patch its reference.
        original = passive_mod.bluetooth
        passive_mod.bluetooth = fake.module
        try:
            with mock.patch.object(time, "monotonic", clock.monotonic):
                result = asyncio.run(coordinator._async_update_data())
        finally:
            passive_mod.bluetooth = original
            if saved is not None:
                sys.modules["homeassistant.components.bluetooth"] = saved
        self.assertIs(result, reading)
        self.assertFalse(coordinator.is_stale)

    def test_poll_does_not_fabricate_freshness_from_stale_history(self):
        clock = FakeClock()
        fake = FakeBluetooth(every_advertisement=True)
        coordinator = passive_mod.GoveePassiveSensorCoordinator(
            None, ADDRESS, "H5075")
        reading = types.SimpleNamespace(model="H5075")
        coordinator._parse = lambda info: reading
        coordinator.data = reading
        coordinator._last_seen_monotonic = clock.now - 700
        stale = _info(clock, -60, "hci0")
        stale.time = clock.now - 700
        fake.last_info = stale
        original = passive_mod.bluetooth
        passive_mod.bluetooth = fake.module
        try:
            with mock.patch.object(time, "monotonic", clock.monotonic):
                result = asyncio.run(coordinator._async_update_data())
        finally:
            passive_mod.bluetooth = original
        self.assertIsNone(result)


class ConnectionDiagnosticsTests(unittest.TestCase):
    def _tracker(self):
        module = importlib.import_module(f"{PKG_NAME}.connection_diagnostics")
        return module.GATTConnectionState()

    def test_session_truth_unknown_and_idle_semantics(self):
        tracker = self._tracker()
        # No client owned: known disconnected (idle), not unknown.
        self.assertIs(tracker.connected(None), False)
        self.assertIs(tracker.connected(
            types.SimpleNamespace(is_connected=True)), True)
        self.assertIs(tracker.connected(
            types.SimpleNamespace(is_connected=False)), False)
        # Client without a usable flag: explicit unknown.
        self.assertIsNone(tracker.connected(types.SimpleNamespace()))
        self.assertIsNone(tracker.connected(
            types.SimpleNamespace(is_connected="yes")))

        class Exploding:
            @property
            def is_connected(self):
                raise RuntimeError("boom")

        self.assertIsNone(tracker.connected(Exploding()))

    def test_listener_notify_dedupes_and_unsubscribes(self):
        tracker = self._tracker()
        seen = []
        unsub = tracker.async_add_listener(lambda: seen.append(1))
        client = types.SimpleNamespace(is_connected=True)
        tracker.note_connected("2026-12-16T18:00:00-03:30")
        tracker.notify(client)
        tracker.notify(client)  # no change: no duplicate write
        self.assertEqual(len(seen), 1)
        tracker.note_disconnected(
            "idle_timeout", "2026-12-16T18:05:00-03:30")
        tracker.notify(None)
        self.assertEqual(len(seen), 2)
        snapshot = tracker.snapshot(None, connection_mode="release")
        self.assertIs(snapshot["connected"], False)
        self.assertEqual(snapshot["last_disconnect_reason"], "idle_timeout")
        self.assertEqual(snapshot["connection_mode"], "release")
        unsub()
        tracker.note_connected("2026-12-16T18:06:00-03:30")
        tracker.notify(client)
        self.assertEqual(len(seen), 2)


class ConnectedEntityTests(unittest.TestCase):
    def _coordinator(self):
        module = importlib.import_module(f"{PKG_NAME}.connection_diagnostics")
        tracker = module.GATTConnectionState()
        coordinator = coordinator_stub.GoveeBLECoordinator()
        coordinator.address = ADDRESS
        coordinator.device_info = {"identifiers": {("x", ADDRESS)}}
        coordinator.model = "H613E"
        coordinator.connection_mode = "release"
        coordinator._client = None
        coordinator._connection_state = tracker
        coordinator.connection_diagnostics = lambda: tracker.snapshot(
            coordinator._client, connection_mode="release")
        coordinator.async_add_connection_listener = (
            tracker.async_add_listener)
        return coordinator, tracker

    def _setup(self, coordinator):
        entry = types.SimpleNamespace(
            runtime_data=coordinator, data={},
            async_on_unload=lambda cb: None)
        entities = []
        asyncio.run(binary_mod.async_setup_entry(
            None, entry, entities.extend))
        return entities

    def test_setup_once_stable_unique_id_no_duplicate_on_reload(self):
        coordinator, _tracker = self._coordinator()
        first = self._setup(coordinator)
        second = self._setup(coordinator)  # reload: same single entity id
        self.assertEqual([e._attr_unique_id for e in first],
                         ["aabbccddeeff_gatt_connected"])
        self.assertEqual([e._attr_unique_id for e in second],
                         ["aabbccddeeff_gatt_connected"])

    def test_idle_disconnect_is_off_not_unavailable(self):
        coordinator, tracker = self._coordinator()
        (entity,) = self._setup(coordinator)
        entity.hass = object()
        asyncio.run(entity.async_added_to_hass())
        # Never connected / idle-released: off, but available.
        self.assertTrue(entity.available)
        self.assertIs(entity.is_on, False)
        coordinator._client = types.SimpleNamespace(is_connected=True)
        tracker.note_connected("2026-12-16T18:00:00-03:30")
        tracker.notify(coordinator._client)
        self.assertIs(entity.is_on, True)
        self.assertGreaterEqual(entity.writes, 1)
        coordinator._client = None
        tracker.note_disconnected(
            "idle_timeout", "2026-12-16T18:05:00-03:30")
        tracker.notify(None)
        self.assertTrue(entity.available)
        self.assertIs(entity.is_on, False)
        attrs = entity.extra_state_attributes
        self.assertEqual(attrs["last_disconnect_reason"], "idle_timeout")
        self.assertEqual(attrs["session_type"], "actual_gatt")
        entity.simulate_unload()
        writes = entity.writes
        coordinator._client = types.SimpleNamespace(is_connected=True)
        tracker.note_connected("2026-12-16T18:06:00-03:30")
        tracker.notify(coordinator._client)
        self.assertEqual(entity.writes, writes)

    def test_unknown_session_state_is_unknown_not_fabricated(self):
        coordinator, _tracker = self._coordinator()
        coordinator._client = types.SimpleNamespace()  # no is_connected
        (entity,) = self._setup(coordinator)
        self.assertTrue(entity.available)
        self.assertIsNone(entity.is_on)


if __name__ == "__main__":
    unittest.main()
