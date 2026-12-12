"""Stateful regression tests for the 2026-12-12 code-review findings.

Offline only: no Home Assistant, no Bluetooth hardware, no network.
The pure helpers under test live in sensor_protocol.py / transport_label.py
precisely so this behaviour can be verified without HA.

Run: python3 -m unittest discover -s tests -v
"""

import importlib.util
import pathlib
import struct
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


proto = load("sensor_protocol")
labels = load("transport_label")


def event_reading(packet_id, status=1, battery=90, model="H5122"):
    return proto.EncryptedEventAdvertisement(model, battery, status, packet_id=packet_id)


class EventDedupTests(unittest.TestCase):
    """P1: identical decoded actions must not be suppressed indefinitely."""

    def test_two_distinct_packets_same_button_both_fire(self):
        dedup = proto.EventPacketDeduplicator()
        first = event_reading(b"\x01" * 24)
        second = event_reading(b"\x02" * 24)  # same status/battery, new packet
        self.assertEqual(
            (first.model, first.battery_pct, first.status),
            (second.model, second.battery_pct, second.status),
        )
        self.assertTrue(dedup.is_new(first))
        self.assertTrue(dedup.is_new(second))

    def test_retransmission_of_one_packet_fires_once(self):
        dedup = proto.EventPacketDeduplicator()
        packet = event_reading(b"\x07" * 24)
        self.assertTrue(dedup.is_new(packet))
        self.assertFalse(dedup.is_new(packet))
        self.assertFalse(dedup.is_new(event_reading(b"\x07" * 24)))

    def test_packet_after_retransmissions_fires_again(self):
        dedup = proto.EventPacketDeduplicator()
        self.assertTrue(dedup.is_new(event_reading(b"a" * 24)))
        self.assertFalse(dedup.is_new(event_reading(b"a" * 24)))
        self.assertTrue(dedup.is_new(event_reading(b"b" * 24)))
        self.assertTrue(dedup.is_new(event_reading(b"a" * 24)))


def probe_packet(model, ids_byte, first, first_alarm, second, second_alarm,
                 first_low=None, second_low=None):
    """Build an H5184 (17-byte) or H5198 (20-byte) manufacturer payload."""
    if model == "H5184":
        payload = bytes(6) + bytes([ids_byte, 0]) + struct.pack(
            ">hhbhh", first, first_alarm, 0, second, second_alarm
        )
    else:
        payload = bytes(6) + bytes([ids_byte, 0]) + struct.pack(
            ">hhhhhh", first, first_alarm, first_low, second, second_alarm, second_low
        )
    return {0xEC88: payload}


class ProbeMergeTests(unittest.TestCase):
    """P1: H5184/H5198 rotating probe pairs must not overwrite each other."""

    def test_alternating_pairs_retain_all_probes_h5184(self):
        first = proto.parse_probe_advertisement(
            "Govee_H5184_1234", probe_packet("H5184", 1, 2000, 3000, 2100, 3100)
        )
        self.assertEqual(first.probes_c, {1: 20.0, 2: 21.0})
        merged, seen = proto.merge_probe_advertisements(None, first, now=100.0)
        second = proto.parse_probe_advertisement(
            "Govee_H5184_1234", probe_packet("H5184", 2, 2200, 3200, 2300, 3300)
        )
        self.assertEqual(second.probes_c, {3: 22.0, 4: 23.0})
        merged, seen = proto.merge_probe_advertisements(
            merged, second, now=105.0, previous_seen=seen
        )
        self.assertEqual(merged.probes_c, {1: 20.0, 2: 21.0, 3: 22.0, 4: 23.0})
        self.assertEqual(
            merged.high_alarm_c, {1: 30.0, 2: 31.0, 3: 32.0, 4: 33.0}
        )
        # Next rotation updates 1/2 and keeps 3/4.
        third = proto.parse_probe_advertisement(
            "Govee_H5184_1234", probe_packet("H5184", 65, 2050, 3000, 2150, 3100)
        )
        merged, seen = proto.merge_probe_advertisements(
            merged, third, now=110.0, previous_seen=seen
        )
        self.assertEqual(merged.probes_c, {1: 20.5, 2: 21.5, 3: 22.0, 4: 23.0})

    def test_alternating_pairs_retain_alarms_h5198(self):
        first = proto.parse_probe_advertisement(
            "Govee_H5198_1234",
            probe_packet("H5198", 1, 2000, 3000, 2100, 3100, 500, 600),
        )
        merged, seen = proto.merge_probe_advertisements(None, first, now=0.0)
        second = proto.parse_probe_advertisement(
            "Govee_H5198_1234",
            probe_packet("H5198", 2, 2200, 3200, 2300, 3300, 700, 800),
        )
        merged, _ = proto.merge_probe_advertisements(
            merged, second, now=5.0, previous_seen=seen
        )
        self.assertEqual(merged.probes_c, {1: 20.0, 2: 21.0, 3: 22.0, 4: 23.0})
        self.assertEqual(merged.low_alarm_c, {1: 5.0, 2: 6.0, 3: 7.0, 4: 8.0})

    def test_disconnected_probe_is_cleared_not_retained(self):
        first = proto.parse_probe_advertisement(
            "Govee_H5184_1234", probe_packet("H5184", 1, 2000, 3000, 2100, 3100)
        )
        merged, seen = proto.merge_probe_advertisements(None, first, now=0.0)
        # Probe 1 disconnected (negative raw value), probe 2 still present.
        update = proto.parse_probe_advertisement(
            "Govee_H5184_1234", probe_packet("H5184", 1, -1, 3000, 2150, 3100)
        )
        self.assertEqual(update.disconnected_probes, frozenset({1}))
        merged, seen = proto.merge_probe_advertisements(
            merged, update, now=5.0, previous_seen=seen
        )
        self.assertEqual(merged.probes_c, {2: 21.5})
        self.assertNotIn(1, merged.high_alarm_c)
        self.assertNotIn(1, seen)

    def test_stale_probe_pair_expires(self):
        first = proto.parse_probe_advertisement(
            "Govee_H5184_1234", probe_packet("H5184", 1, 2000, 3000, 2100, 3100)
        )
        merged, seen = proto.merge_probe_advertisements(None, first, now=0.0)
        second = proto.parse_probe_advertisement(
            "Govee_H5184_1234", probe_packet("H5184", 2, 2200, 3200, 2300, 3300)
        )
        merged, _ = proto.merge_probe_advertisements(
            merged, second, now=proto.PROBE_FRESHNESS_SECONDS + 1, previous_seen=seen
        )
        self.assertEqual(merged.probes_c, {3: 22.0, 4: 23.0})


class PressureStateTests(unittest.TestCase):
    """P2: H5130 button-only packets must not clear pressure."""

    def test_pressure_on_button_only_pressure_off(self):
        state = None
        state = proto.pressure_state(state, 0x01)   # pressure on
        self.assertTrue(state)
        state = proto.pressure_state(state, 0x10)   # button only: preserve
        self.assertTrue(state)
        state = proto.pressure_state(state, 0x00)   # pressure off
        self.assertFalse(state)

    def test_pressure_and_button_together(self):
        self.assertTrue(proto.pressure_state(False, 0x11))
        self.assertTrue(proto.pressure_state(None, 0x11))

    def test_button_only_before_any_pressure_reading_is_unknown(self):
        self.assertIsNone(proto.pressure_state(None, 0x10))


class ScanningModeTests(unittest.TestCase):
    """P2: scan-response models need ACTIVE scanning."""

    def test_active_models(self):
        for model in ("H5074", "H5075", "H5129", "H5179", "H5130"):
            self.assertEqual(proto.scanning_mode_for_model(model), "active", model)

    def test_passive_models(self):
        for model in ("H5072", "H5100", "H5184", "H5121", "H6008"):
            self.assertEqual(proto.scanning_mode_for_model(model), "passive", model)


class CloudReconcileTests(unittest.TestCase):
    """P2: cloud local-wins must reconcile dynamically, not just at setup."""

    DEVICES = [
        {"device": "AA:BB:CC:DD:EE:FF", "sku": "H6008", "name": "Light"},
        {"device": "11:22:33:44:55:66", "sku": "H7130", "name": "Heater"},
    ]

    def test_cloud_copy_yields_when_local_appears(self):
        create, skipped, added, removed = labels.reconcile_cloud_devices(
            self.DEVICES, set(), cloud_fallback_enabled=False, current_ids=[]
        )
        self.assertEqual(len(create), 2)
        self.assertEqual(sorted(added), ["11:22:33:44:55:66", "AA:BB:CC:DD:EE:FF"])
        self.assertEqual(removed, [])

        # Local entry for the light is added later: cloud copy is removed.
        create, skipped, added, removed = labels.reconcile_cloud_devices(
            self.DEVICES,
            {"AABBCCDDEEFF"},
            cloud_fallback_enabled=False,
            current_ids=["AA:BB:CC:DD:EE:FF", "11:22:33:44:55:66"],
        )
        self.assertEqual([d["device"] for d in create], ["11:22:33:44:55:66"])
        self.assertEqual(removed, ["AA:BB:CC:DD:EE:FF"])
        self.assertEqual(added, [])
        self.assertEqual(len(skipped), 1)

    def test_fallback_enabled_keeps_labelled_copy(self):
        create, skipped, added, removed = labels.reconcile_cloud_devices(
            self.DEVICES,
            {"AABBCCDDEEFF"},
            cloud_fallback_enabled=True,
            current_ids=["11:22:33:44:55:66"],
        )
        transports = {d["device"]: d["transport"] for d in create}
        self.assertEqual(transports["AA:BB:CC:DD:EE:FF"], "cloud_fallback")
        self.assertEqual(transports["11:22:33:44:55:66"], "cloud")
        self.assertEqual(added, ["AA:BB:CC:DD:EE:FF"])
        self.assertEqual(removed, [])

    def test_new_account_device_discovered_on_refresh(self):
        create, skipped, added, removed = labels.reconcile_cloud_devices(
            self.DEVICES,
            set(),
            cloud_fallback_enabled=False,
            current_ids=["AA:BB:CC:DD:EE:FF"],
        )
        self.assertEqual(added, ["11:22:33:44:55:66"])
        self.assertEqual(removed, [])

    def test_device_leaving_account_is_removed(self):
        create, skipped, added, removed = labels.reconcile_cloud_devices(
            self.DEVICES[:1],
            set(),
            cloud_fallback_enabled=False,
            current_ids=["AA:BB:CC:DD:EE:FF", "11:22:33:44:55:66"],
        )
        self.assertEqual(removed, ["11:22:33:44:55:66"])


if __name__ == "__main__":
    unittest.main()
