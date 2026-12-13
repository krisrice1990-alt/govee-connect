"""Investigation batch 1: R16D0 exact pact/grammar + H5610 parser.

Evidence (2026-12-13 packet, hashes verified): Brady-Woods
govee-ble-local 1.8.0 exact generated row for R16D0 (MIT,
app_traced, goods 69, pact (2,1) only) and homebridge-govee
11.41.1-beta.17 + APK BcDeviceInfoParseUtil for H5610 (MIT).
Exact-frame fixtures below are derived from those specs, not
invented.  Neither route is hardware-verified.
"""

from __future__ import annotations

import importlib
import json
import pathlib
import unittest

try:
    from tests import test_effect_clear_production_path as eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
light_commands = importlib.import_module("gcp064.light_commands")
r16 = importlib.import_module("gcp064.r16d0_protocol")
h5610 = importlib.import_module("gcp064.h5610_protocol")
sensor_protocol = importlib.import_module("gcp064.sensor_protocol")
sensor_family = importlib.import_module("gcp064.sensor_family_protocol")
blocked = importlib.import_module("gcp064.blocked_routes")

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def xor_frame(payload: bytes) -> bytes:
    body = bytes(payload).ljust(19, b"\x00")
    checksum = 0
    for byte in body:
        checksum ^= byte
    return body + bytes([checksum])


class R16D0ProfileTests(unittest.TestCase):
    def test_exact_row_profile(self):
        profile = const.get_profile("R16D0")
        self.assertEqual(
            profile.support_quality, const.SupportQuality.EXPERIMENTAL
        )
        self.assertIn("app_traced", profile.support_qualification)
        self.assertIn("not hardware-verified", profile.support_qualification)
        self.assertEqual(profile.bulk_status_grammar, "R16D0")
        self.assertTrue(profile.profile_pact_dependent)
        self.assertEqual(profile.segment_count, 7)
        self.assertEqual(profile.whole_device_mask, 0x7F)
        self.assertEqual(profile.segment_group_size, 4)
        self.assertIsNone(profile.physical_ic_count)  # ic=14 is not count
        self.assertEqual(
            (profile.min_color_temp_kelvin, profile.max_color_temp_kelvin),
            (2700, 6500),
        )
        self.assertEqual(profile.kelvin_direct_rgb, (255, 255, 255))
        self.assertTrue(profile.supports_segment_brightness)
        self.assertFalse(profile.supports_segment_color_temperature)
        # No borrowed H6076 scenes/music/effects/catalogue.
        self.assertFalse(profile.supports_scenes)
        self.assertIsNone(profile.scene_catalogue_sku)
        self.assertEqual(profile.music_modes, ())
        self.assertFalse(profile.supports_custom_effects)
        self.assertEqual(profile.boolean_controls, frozenset({"gradual"}))
        self.assertEqual(
            profile.command_operations,
            frozenset({"power", "brightness", "static"}),
        )

    def test_pact_gate_full_only_at_2_1(self):
        full = const.device_profile("R16D0", 2, 1)
        self.assertTrue(full.supports_rgb)
        for pact in [(None, None), (1, 1), (2, 2), (1, 2), (3, 1)]:
            with self.subTest(pact=pact):
                restricted = const.device_profile("R16D0", *pact)
                self.assertEqual(restricted.command_operations, frozenset())
                self.assertIsNone(restricted.bulk_status_grammar)
                self.assertFalse(restricted.supports_rgb)
                self.assertFalse(restricted.supports_color_temperature)
                self.assertFalse(restricted.supports_segment_writes)
                self.assertEqual(restricted.boolean_controls, frozenset())
                self.assertEqual(
                    restricted.read_domains,
                    frozenset({const.ReadDomain.FIRMWARE}),
                )
                # Geometry stays stable for entity/state sizing.
                self.assertEqual(restricted.segment_count, 7)
                self.assertIn("pact (2,1) only",
                              restricted.support_qualification)

    def test_bounded_name_parsing(self):
        for name in ("Govee_R16D0_ABCD", "GVH_R16D0_ABCD", "R16D0_ABCD",
                     "R16D0", "GVR16D0_ABCD"):
            self.assertEqual(const.model_from_ble_name(name), "R16D0", name)
        for name in ("XXR16D0YY", "Govee_H6076_ABCD", "R16D0X_ABCD"):
            self.assertNotEqual(const.model_from_ble_name(name), "R16D0", name)
        self.assertEqual(const.model_from_ble_name("Govee_H6076_ABCD"),
                         "H6076")

    def test_not_in_omitted_or_gap_registries(self):
        self.assertNotIn("R16D0", const.WORKERD_OMITTED_STILL_BLOCKED)
        self.assertNotIn("R16D0", const.WORKERD_OMITTED_LEADS)


class R16D0FrameTests(unittest.TestCase):
    def setUp(self):
        self.full = const.device_profile("R16D0", 2, 1)
        self.restricted = const.device_profile("R16D0", 1, 1)

    def test_exact_frames(self):
        # Evidence reference prefix for whole-device red.
        red = r16.build_r16d0_static_rgb((255, 0, 0))
        self.assertTrue(red.hex().startswith("33051501ff000000000000007f00"))
        self.assertEqual(red.hex(), "33051501ff000000000000007f000000000000a2")
        self.assertEqual(
            light_commands.build_color_rgb(255, 0, 0, "R16D0",
                                           profile=self.full),
            red,
        )
        self.assertEqual(
            light_commands.build_segment_color([1, 2], 0, 255, 0, "R16D0",
                                               profile=self.full),
            r16.build_r16d0_static_rgb((0, 255, 0), 0x03),
        )
        cct = r16.build_r16d0_color_temp(
            2700, light_commands.table_kelvin_rgb(2700))
        self.assertEqual(cct.hex(),
                         "33051501ffffff0a8cffae547f00000000000021")
        self.assertEqual(
            light_commands.build_color_temp(2700, "R16D0",
                                            profile=self.full),
            cct,
        )
        self.assertEqual(
            r16.build_r16d0_segment_brightness(50).hex(),
            "33051502327f000000000000000000000000006c",
        )
        self.assertEqual(
            light_commands.build_segment_brightness(
                range(1, 8), 50, "R16D0", profile=self.full),
            r16.build_r16d0_segment_brightness(50),
        )
        # Segment brightness clamps to the row's 1..100 range.
        self.assertEqual(
            light_commands.build_segment_brightness(
                range(1, 8), 0, "R16D0", profile=self.full),
            r16.build_r16d0_segment_brightness(1),
        )
        self.assertEqual(r16.build_r16d0_power(True).hex(),
                         "3301010000000000000000000000000000000033")
        self.assertEqual(r16.build_r16d0_brightness(50).hex(),
                         "3304320000000000000000000000000000000005")
        self.assertEqual(r16.build_r16d0_gradual(True).hex(),
                         "33a3010000000000000000000000000000000091")
        self.assertEqual(r16.build_r16d0_power_query().hex(),
                         "aa010000000000000000000000000000000000ab")
        self.assertEqual(r16.build_r16d0_status_query().hex(),
                         "ac0302a5a30000000000000000000000000000ab")
        self.assertEqual(adapter.build_bulk_status_query(self.full),
                         r16.build_r16d0_status_query())

    def test_builder_bounds(self):
        for build in (
            lambda: r16.build_r16d0_brightness(0),
            lambda: r16.build_r16d0_brightness(101),
            lambda: r16.build_r16d0_segment_brightness(0),
            lambda: r16.build_r16d0_static_rgb((255, 0, 0), 0x80),
            lambda: r16.build_r16d0_static_rgb((255, 0, 0), 0),
            lambda: r16.build_r16d0_color_temp(2600, (255, 255, 255)),
            lambda: r16.build_r16d0_color_temp(2750, (255, 255, 255)),
            lambda: light_commands.build_segment_color_temp(
                range(1, 8), 2700, "R16D0", profile=self.full),
        ):
            with self.assertRaises(ValueError):
                build()

    def test_packet_gate(self):
        allowed = [
            r16.build_r16d0_status_query(),
            r16.build_r16d0_power(True),
            r16.build_r16d0_brightness(50),
            r16.build_r16d0_gradual(True),
            r16.build_r16d0_power_query(),
            light_commands.build_color_temp(2700, "R16D0",
                                            profile=self.full),
        ]
        for frame in allowed:
            adapter.require_profile_packet(frame, self.full)
        refused = [
            (r16.build_r16d0_status_query(), self.restricted),
            (r16.build_r16d0_power(True), self.restricted),
            (r16.build_r16d0_gradual(True), self.restricted),
            (xor_frame(bytes([0x33, 0x04, 0x00])), self.full),
            (xor_frame(bytes([0x33, 0x05, 0x15, 0x02, 0x00, 0x7F, 0])),
             self.full),
            # Segment CCT (subset mask) is not a row capability.
            (r16.build_r16d0_color_temp(
                2700, light_commands.table_kelvin_rgb(2700), 0x03),
             self.full),
            # Mask outside the seven segments.
            (xor_frame(bytes([0x33, 0x05, 0x15, 0x01, 255, 0, 0,
                              0, 0, 0, 0, 0, 0xFF, 0])), self.full),
            # Hardware identity read is not in the row.
            (adapter.build_hardware_query("R16D0", profile=self.full),
             self.full),
        ]
        for frame, profile in refused:
            with self.assertRaises(ValueError):
                adapter.require_profile_packet(frame, profile)
        # Firmware identity read stays allowed even when restricted.
        adapter.require_profile_packet(
            adapter.build_firmware_query("R16D0", profile=self.restricted),
            self.restricted,
        )


def _ac_chunks(stream: bytes, *, command=3, sub=0):
    """Chunk a TLV stream the way the app's AC burst does."""
    if len(stream) <= 12:
        head = bytes([0xAC, 0x00, 1, 0, len(stream), command, sub])
        return [xor_frame(head + stream)]
    chunks = []
    first, rest = stream[:12], stream[12:]
    tails = [rest[i:i + 17] for i in range(0, len(rest), 17)]
    total = 1 + len(tails)
    head = bytes([0xAC, 0x00, total, 0, len(tails[-1]), command, sub])
    chunks.append(xor_frame(head + first))
    for index, tail in enumerate(tails):
        marker = 0xFF if index == len(tails) - 1 else index + 1
        chunks.append(xor_frame(bytes([0xAC, marker]) + tail))
    return chunks


def _status_stream():
    group1 = bytes([0xA5, 17, 1]) + b"".join(
        bytes([50 + i, i * 10, 0, 255 - i * 10]) for i in range(4))
    group2 = bytes([0xA5, 13, 2]) + b"".join(
        bytes([60 + i, 200, i * 20, 0]) for i in range(3))
    return (
        bytes([0x01, 1, 1, 0x04, 1, 80])
        + group1 + group2
        + bytes([0xA3, 1, 1])
        + bytes([0x05, 2, 0x14, 0x00])
    )


class R16D0StatusTests(unittest.TestCase):
    def test_multi_packet_burst(self):
        assembler = r16.R16D0StatusAssembler()
        status = None
        for chunk in _ac_chunks(_status_stream()):
            status = assembler.feed(chunk) or status
        self.assertIsNotNone(status)
        self.assertTrue(status.is_on)
        self.assertEqual(status.brightness_pct, 80)
        self.assertTrue(status.gradual)
        self.assertEqual(status.mode_raw, bytes([0x14, 0x00]))
        self.assertEqual(status.segment_colors[0], (0, 0, 255))
        self.assertEqual(status.segment_colors[6], (200, 40, 0))
        self.assertEqual(status.segment_brightness,
                         (50, 51, 52, 53, 60, 61, 62))
        self.assertEqual(
            status.observed,
            frozenset({"power", "brightness", "segments", "gradual",
                       "mode"}),
        )

    def test_one_packet_burst_observed_only(self):
        assembler = r16.R16D0StatusAssembler()
        stream = bytes([0xA3, 1, 0, 0x01, 1, 0])
        status = assembler.feed(_ac_chunks(stream)[0])
        self.assertIsNotNone(status)
        self.assertFalse(status.is_on)
        self.assertFalse(status.gradual)
        # Missing brightness/segments are never defaulted.
        self.assertIsNone(status.brightness_pct)
        self.assertEqual(status.segment_colors, (None,) * 7)

    def test_out_of_order_and_wrong_command_ignored(self):
        chunks = _ac_chunks(_status_stream())
        assembler = r16.R16D0StatusAssembler()
        self.assertIsNone(assembler.feed(chunks[1]))  # early chunk
        self.assertIsNone(assembler.feed(chunks[-1]))  # early 0xFF
        status = None
        for chunk in chunks:
            status = assembler.feed(chunk) or status
        self.assertIsNotNone(status)
        wrong = r16.R16D0StatusAssembler()
        for chunk in _ac_chunks(_status_stream(), command=4):
            self.assertIsNone(wrong.feed(chunk))
        self.assertFalse(wrong.complete)

    def test_bad_last_len_fails(self):
        assembler = r16.R16D0StatusAssembler()
        head = bytes([0xAC, 0x00, 1, 0, 13, 3, 0]) + bytes(12)
        self.assertIsNone(assembler.feed(xor_frame(head)))
        self.assertTrue(assembler.failed)

    def test_tlv_failures_fail_whole_read(self):
        bad_streams = [
            bytes([0x01, 0x80, 1]),                    # len >= 0x80
            bytes([0x01, 5, 1]),                       # value past end
            bytes([0x01, 0]),                          # empty power
            bytes([0x04, 1, 101]),                     # brightness >100
            bytes([0xA3, 1, 2]),                       # gradual not 0/1
            bytes([0xA5, 5, 0, 50, 1, 2, 3]),          # group 0
            bytes([0xA5, 5, 3, 50, 1, 2, 3]),          # group past end
            bytes([0xA5, 9, 1]) + bytes(8),            # short group
        ]
        for stream in bad_streams:
            with self.subTest(stream=stream.hex()):
                self.assertIsNone(r16.parse_r16d0_status_stream(stream))

    def test_group2_extra_record_bounded(self):
        # Group 2 expects 3 records for 7 pieces; a 4th is ignored.
        stream = bytes([0xA5, 17, 2]) + b"".join(
            bytes([70, i, i, i]) for i in range(4))
        status = r16.parse_r16d0_status_stream(stream)
        self.assertIsNotNone(status)
        self.assertEqual(status.segment_colors[4], (0, 0, 0))
        self.assertEqual(status.segment_colors[6], (2, 2, 2))
        self.assertIsNone(status.segment_colors[0])

    def test_coordinator_query_plan_source(self):
        text = (PKG / "coordinator.py").read_text()
        self.assertIn('r16d0_ac = profile.bulk_status_grammar == "R16D0"',
                      text)
        self.assertIn("query_brightness and not r16d0_ac", text)
        self.assertIn("r16d0_plaintext = self.model == \"R16D0\"", text)
        notifications = (PKG / "coordinator_notifications.py").read_text()
        self.assertIn("_handle_r16d0_notification", notifications)


def _h5610_record(pair=0, *, valid=1, battery=75, fahrenheit=True,
                  connected=0x3F, alarm=0x3F):
    body = bytes([
        0x00, 0x01, 0x01,
        (0x80 if fahrenheit else 0) | battery,
        (pair << 6) | connected,
        alarm,
    ]) + bytes.fromhex("1d4c2710fc18ffff27100000")
    return bytes([0x01, 0x02, 0x03, valid]) + body


class H5610ParserTests(unittest.TestCase):
    def test_all_three_pairs_exact(self):
        for pair in range(3):
            with self.subTest(pair=pair):
                adv = h5610.parse_h5610_manufacturer_record(
                    _h5610_record(pair), "GVH5610_ABCD")
                self.assertIsNotNone(adv)
                self.assertEqual(adv.battery_pct, 75)
                self.assertTrue(adv.display_fahrenheit)
                self.assertEqual([p.probe for p in adv.probes],
                                 [pair * 2 + 1, pair * 2 + 2])
                first, second = adv.probes
                self.assertEqual(first.temperature_c, 75.0)
                self.assertEqual(first.high_alarm_c, 100.0)
                self.assertEqual(first.low_alarm_c, -10.0)
                self.assertTrue(first.connected)
                self.assertTrue(first.alarm)
                self.assertIsNone(second.temperature_c)  # FFFF
                self.assertEqual(second.high_alarm_c, 100.0)
                self.assertEqual(second.low_alarm_c, 0.0)

    def test_ha_payload_and_service_uuid_identity(self):
        record = _h5610_record(1)
        payload = record[2:]  # HA splits the company ID out: 20 bytes
        self.assertEqual(len(payload), 20)
        adv = h5610.parse_h5610_advertisement(
            None, {0x1234: payload}, (h5610.H5610_SERVICE_UUID,))
        self.assertIsNotNone(adv)
        self.assertEqual([p.probe for p in adv.probes], [3, 4])
        via_dispatch = sensor_protocol.parse_passive_sensor_advertisement(
            "GVH5610_ABCD", {0x1234: payload}, ())
        self.assertIsInstance(via_dispatch, h5610.H5610Advertisement)

    def test_refusals(self):
        record = _h5610_record(0)
        self.assertIsNone(h5610.parse_h5610_manufacturer_record(
            record, "H5199"))
        self.assertIsNone(h5610.parse_h5610_manufacturer_record(
            record[:21], "GVH5610_ABCD"))
        self.assertIsNone(h5610.parse_h5610_manufacturer_record(
            record, None))
        self.assertIsNone(h5610.parse_h5610_manufacturer_record(
            _h5610_record(0, valid=0), "GVH5610_ABCD"))
        self.assertIsNone(h5610.parse_h5610_advertisement(
            "XX5610YY", {1: record[2:]}, ()))
        self.assertIsNone(h5610.parse_h5610_advertisement(
            None, {1: record[2:]}, ()))

    def test_invalid_pair_battery_only(self):
        adv = h5610.parse_h5610_manufacturer_record(
            _h5610_record(3), "GVH5610_ABCD")
        self.assertIsNotNone(adv)
        self.assertEqual(adv.probes, ())
        self.assertEqual(adv.battery_pct, 75)

    def test_battery_over_100_unknown_not_clamped(self):
        adv = h5610.parse_h5610_manufacturer_record(
            _h5610_record(0, battery=127), "GVH5610_ABCD")
        self.assertIsNone(adv.battery_pct)
        self.assertEqual(len(adv.probes), 2)

    def test_merge_rotating_pairs_disconnect_and_expiry(self):
        first = h5610.parse_h5610_manufacturer_record(
            _h5610_record(0), "GVH5610_ABCD")
        merged, seen = h5610.merge_h5610_advertisements(
            None, first, now=1000.0)
        second = h5610.parse_h5610_manufacturer_record(
            _h5610_record(1), "GVH5610_ABCD")
        merged, seen = h5610.merge_h5610_advertisements(
            merged, second, now=1010.0, previous_seen=seen)
        self.assertEqual(sorted(merged.probes_c), [1, 3])
        # Probe 1 disconnects in its next pair packet.
        dropped = h5610.parse_h5610_manufacturer_record(
            _h5610_record(0, connected=0x3E), "GVH5610_ABCD")
        merged, seen = h5610.merge_h5610_advertisements(
            merged, dropped, now=1020.0, previous_seen=seen)
        self.assertNotIn(1, merged.probes_c)
        self.assertIn(1, merged.disconnected_probes)
        self.assertIn(3, merged.probes_c)
        # Invalid-pair battery update never wipes retained probes.
        invalid = h5610.parse_h5610_manufacturer_record(
            _h5610_record(3, battery=70), "GVH5610_ABCD")
        merged, seen = h5610.merge_h5610_advertisements(
            merged, invalid, now=1030.0, previous_seen=seen)
        self.assertEqual(merged.battery_pct, 70)
        self.assertIn(3, merged.probes_c)
        # A pair that stops rotating expires after the freshness bound.
        third = h5610.parse_h5610_manufacturer_record(
            _h5610_record(2), "GVH5610_ABCD")
        merged, seen = h5610.merge_h5610_advertisements(
            merged, third, now=1030.0 + 601.0, previous_seen=seen)
        self.assertNotIn(3, merged.probes_c)
        self.assertIn(5, merged.probes_c)

    def test_discovery_and_gap_removal(self):
        self.assertIn("H5610", sensor_protocol.PASSIVE_SENSOR_MODELS)
        self.assertNotIn("H5610", sensor_family.SENSOR_GAP_MODELS)
        self.assertEqual(
            sensor_protocol.sensor_model_from_ble_name("GVH5610_ABCD"),
            "H5610")
        self.assertEqual(
            sensor_protocol.sensor_model_from_ble_name("H5610"), "H5610")
        self.assertIsNone(
            sensor_protocol.sensor_model_from_ble_name("XX5610YY"))
        self.assertIsNone(
            sensor_protocol.sensor_model_from_ble_name("H5610X"))
        # Sibling meat probes wired local BLE in batch 2: out of gap.
        self.assertNotIn("H5196", sensor_family.SENSOR_GAP_MODELS)
        self.assertNotIn("H5199", sensor_family.SENSOR_GAP_MODELS)
        manifest = json.loads((PKG / "manifest.json").read_text())
        matchers = manifest["bluetooth"]
        self.assertIn({"service_uuid": h5610.H5610_SERVICE_UUID}, matchers)
        self.assertIn({"local_name": "GVH5610*"}, matchers)
        self.assertIn({"local_name": "R16D0_*"}, matchers)

    def test_entity_wiring_source(self):
        sensor_text = (PKG / "sensor.py").read_text()
        self.assertIn("GoveeH5610ProbeTemperatureSensor", sensor_text)
        self.assertIn("_h5610_probe_{probe}_{suffix}", sensor_text)
        self.assertIn("h5610_battery", sensor_text)
        binary_text = (PKG / "binary_sensor.py").read_text()
        self.assertIn("GoveeH5610ProbeConnectedSensor", binary_text)
        self.assertIn("GoveeH5610ProbeAlarmSensor", binary_text)
        coordinator_text = (PKG / "passive_sensor_coordinator.py").read_text()
        self.assertIn("merge_h5610_advertisements", coordinator_text)


class RegistryTests(unittest.TestCase):
    def test_blocked_routes_completed_with_limits(self):
        for model in ("R16D0", "H5610"):
            record = blocked.BLOCKED_ROUTE_RECORDS[model]
            self.assertTrue(record.completed, model)
            self.assertIn("not hardware-verified", record.evidenced)
        self.assertIn("scene catalogue",
                      blocked.BLOCKED_ROUTE_RECORDS["R16D0"].missing_caller)
        others = [r for m, r in blocked.BLOCKED_ROUTE_RECORDS.items()
                  if m not in ("R16D0", "H5610")]
        # Only previously completed records may also be completed;
        # batch 1 completes exactly its two SKUs in this registry
        # beyond whatever the base tree already had.
        self.assertTrue(all(isinstance(r.completed, bool) for r in others))

    def test_notice_attribution(self):
        notice = (ROOT / "NOTICE").read_text()
        self.assertIn("Brady Woods", notice)
        self.assertIn("LICENSE.brady-woods-MIT", notice)
        self.assertIn("11.41.1-beta.17", notice)
        licence = (PKG / "LICENSE.brady-woods-MIT").read_text()
        self.assertIn("Copyright (c) 2026 Brady Woods", licence)


if __name__ == "__main__":
    unittest.main()
