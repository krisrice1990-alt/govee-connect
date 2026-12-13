"""Exact-fixture tests for sensor_family_protocol / lan_ptreal_protocol.

Offline only.  Fixtures are built byte-by-byte from the APK layouts cited
in the modules; the scene-code vector is the govee2mqtt "Forest" vector
carried in govee-local-api's test_message.py.

Run: python3 -m unittest discover -s tests -v
"""

import base64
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


sensors = load("sensor_family_protocol")
lan = load("lan_ptreal_protocol")

EPOCH = 1700000000
EPOCH_BE = bytes.fromhex("6553f100")
# Packed 21.5 C / 45.0 %RH: 215*1000+450 = 0x03499A.
PACKED_21_5_45 = bytes.fromhex("03499a")


class NewClimateTests(unittest.TestCase):
    def test_h5053_h50_layout(self):
        # temp 21.50 LE, humidity 45.00 LE, battery 90 (H50ThBroadParseImp)
        payload = bytes.fromhex("00660894115a000000")
        reading = sensors.parse_new_climate_advertisement(
            "Govee_H5053_ABCD", {0xEC88: payload}
        )
        self.assertEqual(
            (reading.model, reading.temperature_c, reading.humidity_pct, reading.battery_pct),
            ("H5053", 21.5, 45.0, 90),
        )

    def test_h5053_invalid_marker_and_name_gate(self):
        payload = bytes.fromhex("00ffffffff5a")
        self.assertIsNone(
            sensors.parse_new_climate_advertisement("H5053", {1: payload})
        )
        self.assertIsNone(
            sensors.parse_new_climate_advertisement(
                "Govee_H5051_ABCD", {1: bytes.fromhex("00660894115a")}
            )
        )

    def test_h51_family_models(self):
        for model in ("H5111", "H5171", "H5220"):
            payload = b"\x01\x01" + PACKED_21_5_45 + bytes((90,))
            reading = sensors.parse_new_climate_advertisement(
                f"GV{model}_1234", {1: payload}
            )
            self.assertEqual(
                (reading.model, reading.temperature_c, reading.humidity_pct, reading.battery_pct),
                (model, 21.5, 45.0, 90),
                model,
            )

    def test_h51_error_bit_and_negative_temperature(self):
        # -5.0 C / 30.0 %RH packed with sign bit; battery error bit set.
        payload = b"\x01\x01" + bytes.fromhex("80c47c") + bytes((0x80 | 90,))
        self.assertIsNone(
            sensors.parse_new_climate_advertisement("H5111", {1: payload})
        )
        payload = payload[:5] + bytes((90,))
        reading = sensors.parse_new_climate_advertisement("H5111", {1: payload})
        self.assertEqual((reading.temperature_c, reading.humidity_pct), (-5.0, 30.0))

    def test_r5112_dual_probe(self):
        base = b"\x01\x01" + PACKED_21_5_45 + bytes((90, 0))
        first = sensors.parse_r5112_advertisement("R5112_ABCD", {1: base + b"\x41"})
        self.assertEqual((first.probe, first.humidity_pct), (1, 45.0))
        second = sensors.parse_r5112_advertisement("R5112_ABCD", {1: base + b"\x82"})
        self.assertEqual((second.probe, second.humidity_pct), (2, None))
        self.assertIsNone(
            sensors.parse_r5112_advertisement("H5112_ABCD", {1: base + b"\x41"})
        )

    def test_r5112_dispatched_live(self):
        # 0.6.5: parser existed but was never dispatched.  The live
        # passive path must recognise, parse and merge both probes.
        live = load("sensor_protocol")
        self.assertIn("R5112", live.PASSIVE_SENSOR_MODELS)
        self.assertEqual(
            live.sensor_model_from_ble_name("Govee_R5112_ABCD"), "R5112")
        base = b"\x01\x01" + PACKED_21_5_45 + bytes((90, 0))
        reading = live.parse_passive_sensor_advertisement(
            "R5112_ABCD", {1: base + b"\x41"})
        self.assertEqual(
            (reading.model, reading.probes_c,
             reading.humidity_pct, reading.battery_pct),
            ("R5112", {1: 21.5}, 45.0, 90))
        second = live.parse_passive_sensor_advertisement(
            "R5112_ABCD", {1: base + b"\x82"})
        self.assertEqual((second.model, second.probes_c), ("R5112", {2: 21.5}))
        self.assertIsNone(live.parse_passive_sensor_advertisement(
            "R5112_ABCD", {1: base + b"\x00"}))


def h5107_slot(sno=1, online_battery=0x80 | 90, packed=PACKED_21_5_45, epoch=EPOCH_BE):
    return bytes((sno, 0xF1, online_battery)) + packed + epoch


class H5107Tests(unittest.TestCase):
    def test_slot_exact(self):
        slot = sensors.parse_h5107_slot(h5107_slot())
        self.assertEqual(
            (slot.sno, slot.online, slot.battery_pct, slot.temperature_c,
             slot.humidity_pct, slot.epoch_seconds),
            (1, True, 90, 21.5, 45.0, EPOCH),
        )

    def test_slot_invalid_epoch_and_temp(self):
        slot = sensors.parse_h5107_slot(
            h5107_slot(packed=b"\xff\xff\xff", epoch=b"\x00\x00\x00\x00")
        )
        self.assertEqual(
            (slot.battery_pct, slot.temperature_c, slot.epoch_seconds),
            (None, None, None),
        )
        self.assertIsNone(sensors.parse_h5107_slot(bytes((1, 0x01)) + bytes(8)))

    def test_advertisement_two_slots(self):
        payload = bytes(4) + h5107_slot(1) + h5107_slot(2, 80, bytes.fromhex("80c47c"))
        slots = sensors.parse_h5107_advertisement("GVH5107_ABCD", {1: payload})
        self.assertEqual([s.sno for s in slots], [1, 2])
        self.assertEqual((slots[1].online, slots[1].temperature_c), (False, -5.0))
        self.assertEqual(
            sensors.parse_h5107_advertisement("GVH5108_ABCD", {1: payload}), ()
        )

    def test_scan_record_self_protocol(self):
        # AD: flags, then manufacturer structure carrying company id +
        # 4 header bytes + two slots (+1 trailing byte the APK includes).
        body = b"\x88\xec" + bytes(4) + h5107_slot(1) + h5107_slot(2)
        record = b"\x02\x01\x06" + bytes((len(body) + 1, 0xFF)) + body + b"\x00"
        record = record.ljust(62, b"\x00")
        slots = sensors.parse_h5107_scan_record(record)
        self.assertEqual([s.sno for s in slots], [1, 2])

    def test_status_frame(self):
        # sno1 F1 online|90 packed epoch, gap, signal -60,
        # calibration pair: +12 / -34 raw, flags power-save only.
        cali_value = (12 * 10000 + 34) | (0x40 << 16)
        frame = (
            bytes((1, 0xF1, 0x80 | 90)) + PACKED_21_5_45 + EPOCH_BE
            + b"\x00\x00" + struct.pack("<b", -60)
            + cali_value.to_bytes(3, "big") + bytes((0x80,))
        )
        self.assertEqual(len(frame), 17)
        status = sensors.parse_h5107_status_frame(frame)
        self.assertEqual(
            (status.battery_pct, status.signal, status.power_save,
             status.temperature_calibration_raw, status.humidity_calibration_raw,
             status.temperature_calibration_enabled, status.long_life_enabled),
            (90, -60, True, 12, -34, True, True),
        )

    def test_tracker_stateful_epoch_order(self):
        tracker = sensors.GatewaySubTracker()
        tracker.update([sensors.parse_h5107_slot(h5107_slot(1))])
        older = sensors.parse_h5107_slot(
            h5107_slot(1, packed=bytes.fromhex("80c47c"),
                       epoch=(EPOCH - 60).to_bytes(4, "big"))
        )
        tracker.update([older, sensors.parse_h5107_slot(h5107_slot(2))])
        self.assertEqual(tracker.readings[1].temperature_c, 21.5)
        self.assertEqual(sorted(tracker.readings), [1, 2])
        no_epoch = sensors.parse_h5107_slot(h5107_slot(1, epoch=bytes(4)))
        tracker.update([no_epoch])
        self.assertEqual(tracker.readings[1].epoch_seconds, EPOCH)


class PoolTests(unittest.TestCase):
    def h5109_frame(self):
        return (
            bytes((1, 1, 0, 90, 0x12, 0x34)) + struct.pack("<b", -60)
            + EPOCH_BE + struct.pack("<hh", 2550, 50) + bytes((1, 0))
        )

    def test_h5109_frame_exact(self):
        device = sensors.parse_pool_subdevice_frame(self.h5109_frame())
        self.assertEqual(
            (device.model, device.sno, device.battery_pct, device.software_version,
             device.hardware_version, device.signal, device.temperature_c,
             device.temperature_calibration_c, device.power_save,
             device.temperature_calibration_enabled, device.long_life_enabled),
            ("H5109", 1, 90, "1.2", "3.4", -60, 25.5, 0.5, True, True, True),
        )

    def test_h5310_frame_exact(self):
        # packed: temp 25.0 (650), calibration 0.0 (400), third 50.0 (500)
        frame = (
            bytes((2, 8, 0, 0x80 | 85, 0x21, 0x10)) + struct.pack("<b", -70)
            + EPOCH_BE + bytes.fromhex("8a820c7d") + bytes((0x80 | 0x20 | (2 << 3), 0))
        )
        device = sensors.parse_pool_subdevice_frame(frame)
        self.assertEqual(
            (device.model, device.battery_pct, device.temperature_c,
             device.temperature_calibration_c, device.packed_third_raw,
             device.power_save, device.gateway_warning, device.fahrenheit_open,
             device.close_warning_code),
            ("H5310", 85, 25.0, 0.0, 50.0, True, False, True, 2),
        )

    def test_pool_scan_record_and_sno_gate(self):
        record = (bytes(31) + self.h5109_frame()).ljust(62, b"\x00")
        self.assertEqual(sensors.parse_pool_scan_record(record, sno=1).model, "H5109")
        self.assertIsNone(sensors.parse_pool_scan_record(record, sno=2))
        self.assertIsNone(sensors.parse_pool_scan_record(record[:40]))

    def test_warning_ranges(self):
        frame = bytes((1, 3, 1)) + struct.pack(">hh", 500, 3000)
        warning = sensors.parse_warning_range("H5107", frame, sno=1)
        self.assertEqual(
            (warning.kind, warning.minimum_raw, warning.maximum_raw, warning.enabled),
            ("temperature", 500, 3000, True),
        )
        humidity = sensors.parse_warning_range(
            "H5107", bytes((1, 4, 0)) + struct.pack(">hh", 3000, 8000), sno=1
        )
        self.assertEqual((humidity.kind, humidity.enabled), ("humidity", False))
        pool = sensors.parse_warning_range(
            "H5109", bytes((1, 0, 1)) + struct.pack(">hh", 1000, 3000), sno=1
        )
        self.assertEqual(pool.kind, "temperature")
        # Inverted range and wrong sno are rejected, as in the APK.
        self.assertIsNone(
            sensors.parse_warning_range(
                "H5107", bytes((1, 3, 1)) + struct.pack(">hh", 3000, 500), sno=1
            )
        )
        self.assertIsNone(sensors.parse_warning_range("H5107", frame, sno=9))


class PresenceStatusTests(unittest.TestCase):
    def frame(self, kind, valid):
        return bytes((0xAA, kind)) + bytes(valid).ljust(17, b"\x00") + b"\x00"

    def test_status_frames_stateful_merge(self):
        frames = [
            self.frame(1, bytes((1,)) + struct.pack(">H", 250) + b"\x00\x00\x00"
                       + struct.pack(">i", 123456)),
            self.frame(0x1F, bytes((1,))),
            self.frame(5, bytes((1,)) + struct.pack(">HHH", 300, 60, 10)),
            self.frame(5, bytes((3, 0, 1)) + struct.pack(">HH", 100, 200)),
            self.frame(0x1A, bytes((4, 0, 0, 7))),
        ]
        status = sensors.parse_h5127_status_frames(
            frames, ble_software_version="1.00.10"
        )
        self.assertEqual(status.state_values, (1, 250, 123456))
        self.assertTrue(status.only_identify_human)
        self.assertEqual(
            (status.check_distance, status.no_human_judge_time,
             status.has_human_judge_time, status.target_exclusion_start,
             status.target_exclusion_end, status.radar_sensitivity),
            (300, 60, 10, 100, 200, 7),
        )

    def test_radar_sensitivity_version_gate(self):
        frames = [self.frame(0x1A, bytes((4, 0, 0, 7)))]
        self.assertIsNone(
            sensors.parse_h5127_status_frames(frames).radar_sensitivity
        )
        self.assertIsNone(
            sensors.parse_h5127_status_frames(
                frames, ble_software_version="1.00.09"
            ).radar_sensitivity
        )


class LanFrameTests(unittest.TestCase):
    def test_segment_frame_exact_and_parse(self):
        frame = lan.segment_mask_frame((255, 128, 0), 0b101)
        self.assertEqual(len(frame), 20)
        self.assertEqual(frame[:7], bytes.fromhex("33051501ff8000"))
        self.assertEqual(frame[12:14], b"\x05\x00")
        self.assertTrue(lan.frame_checksum_valid(frame))
        parsed = lan.parse_segment_frame(frame)
        self.assertEqual((parsed.color, parsed.segments), ((255, 128, 0), (0, 2)))
        self.assertEqual(lan.classify_frame(frame), "segment")

    def test_segment_grouping_and_bounds(self):
        frames = lan.build_segment_frames(
            {0: (255, 0, 0), 1: (0, 255, 0), 2: (255, 0, 0)}, 10
        )
        self.assertEqual(len(frames), 2)
        masks = sorted(lan.parse_segment_frame(f).segment_mask for f in frames)
        self.assertEqual(masks, [0b010, 0b101])
        with self.assertRaises(ValueError):
            lan.build_segment_frames({15: (0, 0, 0)}, 15)
        with self.assertRaises(ValueError):
            lan.segment_mask_frame((0, 0, 0), 0x8000)

    def test_scene_frame_exact(self):
        frame = lan.scene_frame(212)
        self.assertEqual(
            frame.hex(), "330504d4000000000000000000000000000000e6"
        )
        self.assertEqual(lan.parse_scene_frame(frame).scene_code, 212)
        self.assertEqual(lan.classify_frame(frame), "scene")

    def test_scene_code_forest_vector(self):
        param = base64.b64decode(
            "AyYAAQAKAgH/GQG0CgoCyBQF//8AAP//////AP//lP8AFAGWAAAAACMAAg8FAgH/FAH7AAAB+goE"
            "BP8AtP8AR///4/8AAAAAAAAAABoAAAABAgH/BQHIFBQC7hQBAP8AAAAAAAAAAA=="
        )
        expected = [
            bytes.fromhex(line)
            for line in (
                "a3 00 01 07 02 03 26 00 01 00 0a 02 01 ff 19 01 b4 0a 0a d9",
                "a3 01 02 c8 14 05 ff ff 00 00 ff ff ff ff ff 00 ff ff 94 12",
                "a3 02 ff 00 14 01 96 00 00 00 00 23 00 02 0f 05 02 01 ff 0a",
                "a3 03 14 01 fb 00 00 01 fa 0a 04 04 ff 00 b4 ff 00 47 ff b3",
                "a3 04 ff e3 ff 00 00 00 00 00 00 00 00 1a 00 00 00 01 02 5d",
                "a3 05 01 ff 05 01 c8 14 14 02 ee 14 01 00 ff 00 00 00 00 92",
                "a3 ff 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5c",
                "33 05 04 d4 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 e6",
            )
        ]
        self.assertEqual(lan.scene_code_frames(212, param), expected)

    def test_scene_code_empty_param_is_single_frame(self):
        self.assertEqual(lan.scene_code_frames(8, b""), [lan.scene_frame(8)])

    def test_scene_param_reassembler_stateful(self):
        param = bytes(range(40))
        frames = lan.scene_code_frames(0x2B96, param)
        reassembler = lan.SceneParamReassembler()
        result = None
        for frame in frames:
            result = reassembler.feed(frame) or result
        code, blob = result
        self.assertEqual(code, 0x2B96)
        self.assertTrue(blob.startswith(param))
        self.assertEqual(set(blob[len(param):]), {0} if len(blob) > len(param) else set())
        # A fresh activation with no parameters still completes.
        self.assertEqual(reassembler.feed(lan.scene_frame(8)), (8, b""))

    def test_music_frames(self):
        frame = lan.music_frame(5, 100)
        self.assertEqual(frame[:5], bytes.fromhex("3305130564"))
        self.assertTrue(lan.frame_checksum_valid(frame))
        self.assertEqual(lan.classify_frame(frame), "music")
        parsed = lan.parse_music_frame(frame)
        self.assertEqual((parsed.mode_id, parsed.sensitivity, parsed.style), (5, 100, None))
        styled = lan.music_frame(3, 80, style=1, color=(10, 20, 30))
        parsed = lan.parse_music_frame(styled)
        self.assertEqual((parsed.style, parsed.color), (1, (10, 20, 30)))

    def test_envelope_base64_and_hex_input_variant(self):
        frame = lan.scene_frame(8)
        datagram = lan.build_ptreal_envelope([frame])
        self.assertEqual(lan.parse_ptreal_envelope(datagram), [frame])
        # Hex is an input form only: it lands on the wire as base64.
        self.assertEqual(
            lan.encode_hex_command(frame.hex()),
            base64.b64encode(frame).decode(),
        )
        self.assertEqual(lan.decode_commands([lan.encode_hex_command(frame.hex())]), [frame])
        with self.assertRaises(ValueError):
            lan.decode_commands(["not base64!!"])
        self.assertIsNone(lan.parse_ptreal_envelope(b'{"msg":{"cmd":"turn","data":{}}}'))

    def test_status_reply_parse(self):
        frame = lan.segment_mask_frame((1, 2, 3), 1)
        datagram = (
            b'{"msg":{"cmd":"status","data":{"pt":"'
            + base64.b64encode(frame) + b'"}}}'
        )
        self.assertEqual(lan.parse_status_reply(datagram), frame)
        self.assertIsNone(lan.parse_status_reply(b'{"msg":{"cmd":"devStatus","data":{}}}'))

    def test_checksum_rejection(self):
        frame = bytearray(lan.scene_frame(8))
        frame[3] ^= 0xFF
        self.assertIsNone(lan.parse_scene_frame(bytes(frame)))
        self.assertEqual(lan.classify_frame(bytes(frame)), "unknown")


if __name__ == "__main__":
    unittest.main()
