"""Batch A: meat probes H5192/H5194/H5196/H5199/H5610, H5210, H5129.

H5192/H5194: lasswellt probe_thermometer.py read text-only
(2026-12-13) retrieved the builders + big-endian layout that were
missing in-tree; meat_probe_protocol.py implements them with
exact-frame tests.  Live wiring still needs an AWS IoT account
transport (none in-tree; cloud lane is API-key only), so records
stay completed=False.  H5196/H5199/H5610/H5210: layout still
absent in every source checked (incl. homebridge main), no parser
invented.  H5129: motion-settings grammar (cmds 0x01/0x03) wired
to GATT read/write+readback + config entities; climate stays
unverified diagnostic, no motion layout claimed.
"""

from __future__ import annotations

import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


meat = _load("meat_probe_protocol")
routes = _load("blocked_routes")
apk = _load("apk_trace_protocol")


class MeatProbeFrameTests(unittest.TestCase):
    def test_exact_read_frames_and_base64(self):
        self.assertEqual(
            meat.build_probe_read_frame(1).hex(),
            "aa2401" + "00" * 16 + "8f",
        )
        self.assertEqual(
            meat.build_limits_read_frame(1).hex(),
            "aa1201" + "00" * 16 + "b9",
        )
        self.assertEqual(
            meat.encode_frame_base64(meat.build_probe_read_frame(1)),
            "qiQBAAAAAAAAAAAAAAAAAAAAAI8=",
        )
        for frame in meat.pull_poll_frames("H5194"):
            self.assertEqual(len(frame), 20)
            self.assertTrue(meat.verify_checksum(frame))

    def test_pull_poll_only_actual_probes(self):
        self.assertEqual(len(meat.pull_poll_frames("H5192")), 4)
        self.assertEqual(len(meat.pull_poll_frames("H5194")), 8)
        probes = {f[2] for f in meat.pull_poll_frames("H5192")}
        self.assertEqual(probes, {1, 2})

    def test_unevidenced_skus_refused_no_inheritance(self):
        for sku in ("H5196", "H5199", "H5610", "H5210"):
            with self.subTest(sku=sku):
                with self.assertRaises(ValueError):
                    meat.probes_for_sku(sku)
                with self.assertRaises(ValueError):
                    meat.MeatProbeState(sku)

    def test_limits_write_exact_frames(self):
        # Captured values upstream: 88/33 core, 70/-10 ambient.
        self.assertEqual(
            meat.build_limits_write_frame(
                1, meat.ProbeLimits(88, 33, 70, -10)
            ).hex(),
            "33120122600ce41b58fc18eeffff" + "00" * 5 + "c3",
        )
        # All unset: sentinel x4, byte 11 = 0xFF.
        self.assertEqual(
            meat.build_limits_write_frame(2, meat.ProbeLimits()).hex(),
            "331202" + "ff" * 8 + "ff" + "ffff" + "00" * 5 + "dc",
        )

    def test_parse_probe_reading_big_endian_sentinel(self):
        raw = bytearray(30)
        raw[0], raw[1], raw[2] = 0xAA, 0x24, 2
        raw[22:24] = (3400).to_bytes(2, "big", signed=True)   # 34.00
        raw[24:26] = (2600).to_bytes(2, "big", signed=True)   # 26.00
        reading = meat.parse_probe_reading(bytes(raw))
        self.assertEqual((reading.probe, reading.core_c, reading.ambient_c),
                         (2, 34.0, 26.0))
        raw[22:24] = b"\xff\xff"
        self.assertIsNone(meat.parse_probe_reading(bytes(raw)).core_c)
        raw[1] = 0x12
        self.assertIsNone(meat.parse_probe_reading(bytes(raw)))

    def test_parse_limits_frame(self):
        frame = meat.build_limits_write_frame(
            3, meat.ProbeLimits(88, 33, 70, -10)
        )
        probe, limits = meat.parse_limits_frame(frame)
        self.assertEqual(probe, 3)
        self.assertEqual(
            (limits.core_max, limits.core_min,
             limits.ambient_max, limits.ambient_min),
            (88.0, 33.0, 70.0, -10.0),
        )

    def test_parse_status_frame_h5194_probe3(self):
        # Upstream #197 capture shape: only probe 3 seated, 24.00 in
        # core+ambient at offset 42, others all-sentinel, byte0 0x64.
        raw = bytearray(80)
        raw[0], raw[1], raw[7] = 0x64, 0x0F, 0x04
        for base in (10, 26, 42, 58):
            for i in range(6):
                raw[base + 2 * i: base + 2 * i + 2] = b"\xff\xff"
        raw[42:44] = (2400).to_bytes(2, "big", signed=True)
        raw[48:50] = (2400).to_bytes(2, "big", signed=True)
        decoded = meat.parse_status_frame(bytes(raw), "H5194")
        self.assertEqual(decoded[3]["core"], 24.0)
        self.assertEqual(decoded[3]["ambient"], 24.0)
        self.assertIsNone(decoded[1]["core"])
        self.assertEqual(set(meat.parse_status_frame(bytes(raw), "H5192")),
                         {1, 2})
        raw[1] = 0x24
        self.assertIsNone(meat.parse_status_frame(bytes(raw)))

    def test_state_tracker_merges_and_ignores_foreign(self):
        state = meat.MeatProbeState("H5192")
        raw = bytearray(30)
        raw[0], raw[1], raw[2] = 0x33, 0x24, 1
        raw[22:24] = (1000).to_bytes(2, "big", signed=True)
        raw[24:26] = b"\xff\xff"
        self.assertTrue(state.ingest_frame(bytes(raw)))
        self.assertEqual(state.readings[1].core_c, 10.0)
        self.assertFalse(state.ingest_frame(b"\x33\x05\x01"))
        # Probe 3 frame must not land on a 2-probe H5192.
        raw[2] = 3
        self.assertFalse(state.ingest_frame(bytes(raw)))

    def test_concat_command_blocks(self):
        frame = meat.build_probe_read_frame(1)
        blocks = [meat.encode_frame_base64(frame)]
        self.assertEqual(meat.concat_command_blocks(blocks), frame)
        self.assertIsNone(meat.concat_command_blocks([]))
        self.assertIsNone(meat.concat_command_blocks(["!!not-b64!!"]))


class H5129MotionSettingsTests(unittest.TestCase):
    def test_exact_setting_frames(self):
        self.assertEqual(
            apk.build_h5129_light_sensor_switch_read().hex(),
            "aa03" + "00" * 17 + "a9",
        )
        self.assertEqual(
            apk.build_h5129_distance_level_write(1).hex(),
            "330128010001" + "00" * 13 + "1a",
        )
        self.assertTrue(apk.parse_h5129_light_sensor_switch(b"\x01"))
        reply = apk.parse_h5129_distance_level(bytes([0x28, 1, 0, 1]))
        self.assertEqual(reply.level, 1)

    def test_settings_wired_entities_and_platforms(self):
        coord = (PKG / "passive_sensor_coordinator.py").read_text()
        self.assertIn("async_read_h5129_motion_settings", coord)
        self.assertIn("async_set_h5129_light_sensor", coord)
        self.assertIn("async_set_h5129_distance_level", coord)
        self.assertIn("GoveeH5129LightSensorSwitch",
                      (PKG / "switch.py").read_text())
        self.assertIn("GoveeH5129DistanceLevelSelect",
                      (PKG / "select.py").read_text())
        init = (PKG / "__init__.py").read_text()
        self.assertIn(
            "PASSIVE_SENSOR_PLATFORMS = [Platform.BINARY_SENSOR, "
            "Platform.EVENT, Platform.NUMBER, Platform.SELECT, "
            "Platform.SENSOR, "
            "Platform.SWITCH]",
            init,
        )
        # Climate stays unverified diagnostic.
        self.assertIn("(unverified)", (PKG / "sensor.py").read_text())


class BatchARecordTests(unittest.TestCase):
    def test_records_honest_and_not_completed(self):
        for model in ("H5192", "H5194", "H5196", "H5199",
                      "H5610", "H5210", "H5129"):
            record = routes.BLOCKED_ROUTE_RECORDS[model]
            # H5610 completed batch 1; H5196/H5199 local BLE batch 2.
            self.assertEqual(
                record.completed,
                model in ("H5610", "H5196", "H5199"), model)
            expected = (
                routes.SOURCES_CHECKED_INVESTIGATION_BATCH2
                if model in ("H5192", "H5196", "H5199")
                else routes.SOURCES_CHECKED_BATCHA_FINAL
                if model in ("H5610", "H5210")
                else routes.SOURCES_CHECKED_BATCHA
            )
            self.assertEqual(record.sources_checked, expected, model)
        h5192 = routes.BLOCKED_ROUTE_RECORDS["H5192"]
        self.assertIn("MQTT bootstrap/session/envelope", h5192.next_unblocker)
        self.assertIn("account_mqtt", h5192.next_unblocker)
        h5610 = routes.BLOCKED_ROUTE_RECORDS["H5610"]
        self.assertIn("11.41.1-beta.17", h5610.evidenced)
        h5129 = routes.BLOCKED_ROUTE_RECORDS["H5129"]
        self.assertIn("unverified diagnostic", h5129.evidenced)
        self.assertIn("no motion coverage is claimed", h5129.next_unblocker)


if __name__ == "__main__":
    unittest.main()
