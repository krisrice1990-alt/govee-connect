"""Signal-strength diagnostic: tracker policy + registry lookup helper.

Pure-logic tests (no HA runtime): multi-receiver selection, missing
RSSI never becoming zero, stale expiry, write throttling, stable
unique-ID shape is asserted in the entity code review, and the
config-flow device-registry lookup that replaced the deprecated
``registry.devices.values()`` access.
"""

from __future__ import annotations

import importlib
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _load_pure(name):
    # File-path load: registering a custom_components package here
    # would disturb other test modules' alias-package loading.
    spec = importlib.util.spec_from_file_location(
        f"signal_strength_test_{name}", PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


signal_strength = _load_pure("signal_strength")
plug_protocol = _load_pure("plug_protocol")

Tracker = signal_strength.SignalStrengthTracker


class TrackerTests(unittest.TestCase):
    def test_local_and_proxy_strongest_wins_with_source(self) -> None:
        tracker = Tracker()
        self.assertTrue(tracker.ingest(-80, "hci0", now_monotonic=0, now_wall=1000))
        tracker.ingest(-55, "fishy", now_monotonic=1, now_wall=1001)
        tracker.ingest(-70, "spikes", now_monotonic=2, now_wall=1002)
        reading = tracker.selected(3)
        self.assertEqual((reading.rssi_dbm, reading.source), (-55, "fishy"))
        self.assertEqual(
            [(r.source, r.rssi_dbm) for r in tracker.fresh_readings(3)],
            [("fishy", -55), ("spikes", -70), ("hci0", -80)],
        )

    def test_source_change_and_stale_receiver_fallback(self) -> None:
        tracker = Tracker(stale_after=100)
        tracker.ingest(-50, "fishy", now_monotonic=0, now_wall=0)
        tracker.ingest(-75, "hci0", now_monotonic=90, now_wall=90)
        self.assertEqual(tracker.selected(95).source, "fishy")
        # fishy expires; the weaker but fresh receiver takes over.
        reading = tracker.selected(101)
        self.assertEqual((reading.rssi_dbm, reading.source), (-75, "hci0"))

    def test_missing_rssi_never_becomes_zero(self) -> None:
        tracker = Tracker()
        for bad in (None, 0, 5, -128, "x", True):
            self.assertFalse(
                tracker.ingest(bad, "hci0", now_monotonic=0, now_wall=0), bad
            )
        self.assertIsNone(tracker.selected(0))

    def test_negative_values_preserved(self) -> None:
        tracker = Tracker()
        tracker.ingest(-127, "hci0", now_monotonic=0, now_wall=0)
        self.assertEqual(tracker.selected(0).rssi_dbm, -127)

    def test_stale_expiry_to_unavailable(self) -> None:
        tracker = Tracker(stale_after=180)
        self.assertTrue(tracker.ingest(-60, "hci0", now_monotonic=0, now_wall=0))
        # Age-attribute refresh once the write throttle has elapsed.
        self.assertTrue(tracker.check_expiry(100))
        self.assertFalse(tracker.check_expiry(110))
        self.assertIsNotNone(tracker.selected(180))
        # Expiry transition writes once, then stays quiet.
        self.assertTrue(tracker.check_expiry(181))
        self.assertIsNone(tracker.selected(181))
        self.assertFalse(tracker.check_expiry(200))
        # Return from unavailable writes immediately.
        self.assertTrue(tracker.ingest(-61, "hci0", now_monotonic=201, now_wall=201))

    def test_write_throttling(self) -> None:
        tracker = Tracker(write_throttle=30)
        writes = [
            tracker.ingest(-60 - i, "hci0", now_monotonic=i, now_wall=i)
            for i in range(0, 61, 5)
        ]
        # First write, then at most one per 30 s window.
        self.assertEqual(writes, [True, False, False, False, False, False,
                                  True, False, False, False, False, False, True])

    def test_unknown_source_named_not_invented(self) -> None:
        tracker = Tracker()
        tracker.ingest(-60, None, now_monotonic=0, now_wall=0)
        self.assertEqual(tracker.selected(0).source, "unknown")


class _Device:
    def __init__(self, connections, config_entries):
        self.connections = connections
        self.config_entries = config_entries


class _Entry:
    def __init__(self, domain):
        self.domain = domain


class MatterRegistryLookupTests(unittest.TestCase):
    MAC = "aa:bb:cc:dd:ee:ff"

    def _get_entry(self, entries):
        return lambda entry_id: entries.get(entry_id)

    def test_connection_lookup_helper(self) -> None:
        device = _Device({("mac", self.MAC)}, {"e1"})
        registry = types.SimpleNamespace(
            async_get_device_by_connection=lambda conn: device
            if conn == ("mac", self.MAC) else None,
        )
        self.assertTrue(plug_protocol.matter_same_device_in_registry(
            registry, self.MAC.upper(), mac_connection_kind="mac",
            get_entry=self._get_entry({"e1": _Entry("matter")}),
        ))
        self.assertFalse(plug_protocol.matter_same_device_in_registry(
            registry, self.MAC, mac_connection_kind="mac",
            get_entry=self._get_entry({"e1": _Entry("govee_connect")}),
        ))
        self.assertFalse(plug_protocol.matter_same_device_in_registry(
            registry, "11:22:33:44:55:66", mac_connection_kind="mac",
            get_entry=self._get_entry({"e1": _Entry("matter")}),
        ))

    def test_iteration_fallback_without_helper(self) -> None:
        registry = types.SimpleNamespace(devices=[
            _Device({("mac", "11:22:33:44:55:66")}, {"e0"}),
            _Device({("mac", self.MAC)}, {"e1"}),
        ])
        self.assertTrue(plug_protocol.matter_same_device_in_registry(
            registry, self.MAC, mac_connection_kind="mac",
            get_entry=self._get_entry(
                {"e0": _Entry("matter"), "e1": _Entry("matter")}),
        ))

    def test_no_deprecated_devices_values_in_config_flow(self) -> None:
        source = (PKG / "config_flow.py").read_text()
        self.assertNotIn(".devices.values()", source)


if __name__ == "__main__":
    unittest.main()
