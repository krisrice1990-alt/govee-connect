"""APK-traced pure grammar tests (synthetic fixtures from APK offsets).

No hardware claim: these prove the builders/parsers match the
decompiled Govee Home 7.6.21 / targeted-smali layouts, nothing about
live devices.

Run: python3 -m unittest tests.test_apk_trace_protocol -v
"""

from __future__ import annotations

import importlib.util
import pathlib
import sys
import unittest

_PATH = (
    pathlib.Path(__file__).resolve().parents[1]
    / "custom_components"
    / "govee_connect"
    / "apk_trace_protocol.py"
)
_spec = importlib.util.spec_from_file_location("apk_trace_protocol", _PATH)
assert _spec is not None and _spec.loader is not None
apk = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = apk
_spec.loader.exec_module(apk)


def xor_ok(frame: bytes) -> bool:
    value = 0
    for byte in frame[:19]:
        value ^= byte
    return value == frame[19]


class EnvelopeTest(unittest.TestCase):
    def test_frame_shape_and_checksum(self) -> None:
        frame = apk.build_frame(0x33, 8, bytes([1, 13, 2, 3, 1]))
        self.assertEqual(len(frame), 20)
        self.assertEqual(frame[:7], bytes([0x33, 8, 1, 13, 2, 3, 1]))
        self.assertTrue(xor_ok(frame))

    def test_oversize_payload_refused(self) -> None:
        with self.assertRaises(ValueError):
            apk.build_frame(0x33, 1, bytes(18))


class LeakTest(unittest.TestCase):
    def test_h5058_short_type13_contact_bits(self) -> None:
        # sno 2, type 13, online+battery 0x80|90, leak 1, mute 2,
        # contact: up|down|low_bat_open (bits 0,2,3) = 0x0D,
        # time 0x01020304 BE, unused versions, signal -40.
        valid = bytes(
            [2, 13, 0x80 | 90, 1, 2, 0x0D, 1, 2, 3, 4, 0, 0, 216]
        )
        reading = apk.parse_h5058_valid_bytes(valid, common=False)
        self.assertEqual(reading.sku, "H5058")
        self.assertTrue(reading.online)
        self.assertEqual(reading.battery_percent, 90)
        self.assertTrue(reading.up_leak)
        self.assertFalse(reading.mid_leak)
        self.assertTrue(reading.down_leak)
        self.assertTrue(reading.low_bat_open)
        self.assertTrue(reading.gateway_warning)  # bit4 clear = warning
        self.assertTrue(reading.set_mute_valid)
        self.assertEqual(reading.leak_time_seconds, 0x01020304)
        self.assertEqual(reading.signal, -40)
        self.assertIsNone(reading.soft_version)

    def test_h5058_common_versions(self) -> None:
        valid = bytes([1, 12, 0x80 | 50, 0, 0, 0, 0, 0, 0, 0, 0x12, 0x34, 200])
        reading = apk.parse_h5058_valid_bytes(valid, common=True)
        self.assertEqual(reading.soft_version, "1.2")
        self.assertEqual(reading.hard_version, "3.4")
        self.assertIsNone(reading.low_bat_open)  # type 12: no contact bits

    def test_h5058_report_add_offline_battery_preserved(self) -> None:
        valid = bytes(
            [1, 2, 3, 4, 5, 6, 7, 8, 3, 13, 90, 1, 3, 0x02, 0x10, 0x20, 190]
        )
        reading = apk.parse_h5058_report_add_valid_bytes(valid)
        self.assertFalse(reading.online)
        self.assertEqual(reading.battery_percent, 90)  # low 7 bits, offline too (smali probe)
        self.assertTrue(reading.mid_leak)
        self.assertEqual(reading.device_identifier, "08:07:06:05:04:03:02:01")
        self.assertEqual(reading.soft_version, "1.0")

    def test_h5044_sub_h5830(self) -> None:
        # sno 4 type 4 online(0) low-bat+battery 0x80|40 soft 1.2 hard 3.4
        # signal -50 time 60 up 1 down 0 mute 2 leak 1 bits: low_bat_open
        # + leak_mode bit5, gateway warning bit6 set = no warning.
        valid = bytes(
            [4, 4, 0, 0x80 | 40, 0x12, 0x34, 206, 0, 0, 0, 60, 1, 0, 2, 1,
             0x80 | 0x40 | 0x20, 0]
        )
        reading = apk.parse_h5044_sub_leak_valid_bytes(valid)
        self.assertEqual(reading.sku, "H5830")
        self.assertTrue(reading.online)
        self.assertTrue(reading.is_low_battery)
        self.assertEqual(reading.battery_percent, 40)
        self.assertEqual(reading.leak_mode, 1)
        self.assertFalse(reading.gateway_warning)
        self.assertTrue(reading.up_leak)

    def test_gateway_frame_dispatch(self) -> None:
        valid = bytes([2, 13, 0x80 | 90, 1, 2, 0x01, 0, 0, 0, 5, 0, 0, 216])
        frame = apk.build_frame(0xEE, 0x34, valid)
        reading = apk.parse_gateway_leak_frame(frame, gateway_family="h5043")
        self.assertIsNotNone(reading)
        assert reading is not None
        self.assertEqual(reading.sku, "H5058")
        self.assertIsNone(
            apk.parse_gateway_leak_frame(
                apk.build_frame(0xEE, 0x35), gateway_family="h5043"
            )
        )
        self.assertIsNone(
            apk.parse_gateway_leak_frame(b"\xee\x34", gateway_family="h5043")
        )

    def test_volume_frame(self) -> None:
        frame = apk.build_leak_volume_frame(2, 3)
        self.assertEqual(frame[:7], bytes([0x33, 8, 2, 13, 2, 3, 1]))
        self.assertTrue(xor_ok(frame))
        with self.assertRaises(ValueError):
            apk.build_leak_volume_frame(2, 4)


class GatewayEnumerationTest(unittest.TestCase):
    def test_builders(self) -> None:
        self.assertEqual(apk.build_gateway_factory_flag_read()[:2], b"\xaa\x12")
        self.assertEqual(apk.build_gateway_factory_flag_write()[:2], b"\x33\x12")
        self.assertEqual(apk.build_gateway_sub_device_num_read()[:2], b"\xaa\x03")
        pair = apk.build_gateway_pair_info_request()
        self.assertEqual(pair[:3], bytes([0xAC, 1, 1]))
        self.assertTrue(xor_ok(pair))
        self.assertEqual(apk.build_gateway_matter_subs_request()[:3],
                         bytes([0xAC, 1, 2]))

    def test_pair_records(self) -> None:
        record = bytes([1, 5, 0x12, 0x34]) + bytes(range(16))
        valid = bytes([2]) + record + bytes([2, 2, 0x10, 0x20]) + bytes(16)
        records = apk.parse_gateway_pair_info_records(valid)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0].sku, "H5901")
        self.assertEqual(records[0].hard_version, "1.2")
        self.assertEqual(records[0].soft_version, "3.4")
        self.assertTrue(records[0].identifier.startswith("00:01:02"))
        self.assertEqual(records[1].sku, "H5059")
        # truncated second record dropped
        self.assertEqual(len(apk.parse_gateway_pair_info_records(valid[:30])), 1)


class H5901Test(unittest.TestCase):
    def test_iot_status(self) -> None:
        status = apk.parse_h5901_iot_status(bytes([0, 0, 7, 0, 0, 88, 0, 0, 200]))
        self.assertEqual((status.sno, status.online, status.battery_percent),
                         (7, True, 88))
        self.assertEqual(status.signal, -56)

    def test_valve_duration_little_endian(self) -> None:
        # Wire duration is device MINUTES (APK hours*60+minutes),
        # never seconds: raw 1 = 1 minute, raw 30 = 30 minutes.
        frame = apk.build_h5901_valve_frame(True, duration_minutes=1)
        self.assertEqual(frame[:5], bytes([0x33, 1, 1, 1, 0]))
        frame = apk.build_h5901_valve_frame(True, duration_minutes=30)
        self.assertEqual(frame[:5], bytes([0x33, 1, 1, 30, 0]))
        frame = apk.build_h5901_valve_frame(True, duration_minutes=125)
        self.assertEqual(frame[:5], bytes([0x33, 1, 1, 125, 0]))
        off = apk.build_h5901_valve_frame(False)
        self.assertEqual(off[:5], bytes([0x33, 1, 0, 0, 0]))
        with self.assertRaises(ValueError):
            apk.build_h5901_valve_frame(True, duration_minutes=-1)
        with self.assertRaises(ValueError):
            apk.build_h5901_valve_frame(True, duration_minutes=True)
        with self.assertRaises(ValueError):
            apk.build_h5901_valve_frame(False, duration_minutes=1)

    def test_reads(self) -> None:
        self.assertEqual(apk.build_h5901_read_frame("battery")[:2], b"\xaa\x08")
        self.assertEqual(apk.build_h5901_gateway_status_read(3)[:3],
                         bytes([0xAA, 4, 3]))


class ExtrasTest(unittest.TestCase):
    def test_h5127(self) -> None:
        self.assertEqual(apk.build_h5127_radar_sensitivity_read()[:3],
                         bytes([0xAA, 0x1A, 4]))
        self.assertEqual(apk.build_h5127_radar_sensitivity_write(7)[:4],
                         bytes([0x33, 0x1A, 4, 7]))
        self.assertEqual(apk.build_h5127_only_identify_human_write(True)[:4],
                         bytes([0x33, 0x1F, 1, 1]))
        # Unsigned BE16 triple (batch 5 parser distinction).
        frame = apk.build_h5127_config_params_write(1, 65534, 300)
        self.assertEqual(frame[2:9], bytes([1, 0, 1, 0xFF, 0xFE, 1, 44]))

    def test_h5129(self) -> None:
        self.assertEqual(apk.build_h5129_light_sensor_switch_write(True)[:3],
                         bytes([0x33, 3, 1]))
        self.assertTrue(apk.parse_h5129_light_sensor_switch(bytes([1])))
        self.assertEqual(apk.build_h5129_distance_level_write(0)[2:6],
                         bytes([0x50, 1, 0, 0]))
        self.assertEqual(apk.build_h5129_distance_level_write(2)[2:6],
                         bytes([0x14, 1, 0, 2]))
        reply = apk.parse_h5129_distance_level(bytes([0x28, 1, 0, 9]))
        self.assertEqual(reply.level, 1)
        self.assertEqual(reply.recorded_level, 9)

    def test_h5089_wake_sleep_round_trip(self) -> None:
        frame = apk.build_h5089_night_light_wake_write(
            enable=1, end_brightness=80, wake_hour=7, wake_minute=30,
            repeat=0x7F, wake_time=15, extra=2, rgb=0x112233, kelvin=4000,
        )
        self.assertEqual(frame[:2], bytes([0x33, 0x29]))
        payload = frame[2:14]
        self.assertEqual(payload[:7], bytes([1, 80, 7, 30, 0x7F, 15, 2]))
        self.assertEqual(payload[7:10], bytes([0x11, 0x22, 0x33]))
        self.assertEqual(payload[10:12], (4000).to_bytes(2, "little"))
        parsed = apk.parse_h5089_night_light_wake(payload)
        self.assertEqual(parsed["rgb"], 0x112233)
        self.assertEqual(parsed["wake_hour"], 7)

        sleep = apk.build_h5089_night_light_sleep_write(
            enable=1, start_brightness=60, close_time=30, cur_time=5,
            extra=1, rgb=0xFF0000,
        )
        self.assertEqual(sleep[:2], bytes([0x33, 0x28]))
        parsed_sleep = apk.parse_h5089_night_light_sleep(sleep[2:12])
        self.assertEqual(parsed_sleep["rgb"], 0xFF0000)
        self.assertEqual(parsed_sleep["extra"], 1)


if __name__ == "__main__":
    unittest.main()


class H6138PoolTest(unittest.TestCase):
    def test_close_warn(self) -> None:
        self.assertEqual(apk.build_h5310_close_warn_frame(True)[:5],
                         bytes([0x33, 22, 1, 1, 0]))
        self.assertEqual(apk.build_h5310_close_warn_frame(False)[:5],
                         bytes([0x33, 22, 1, 2, 1]))

    def test_scene_music(self) -> None:
        self.assertEqual(apk.build_h6138_mode_read()[:3], bytes([0xAA, 5, 1]))
        frame = apk.build_h6138_scene_frame(16)
        self.assertEqual(frame[:5], bytes([0x33, 5, 4, 16, 0]))
        self.assertEqual(apk.parse_h6138_scene(frame[2:5]), 16)
        music = apk.build_h6138_music_frame(150, auto_color=False, rgb=0x010203)
        self.assertEqual(music[2:8], bytes([3, 1, 99, 1, 2, 3]))
        parsed = apk.parse_h6138_music(music[2:8])
        self.assertEqual(parsed["sensitivity"], 99)
        self.assertEqual(parsed["rgb"], 0x010203)
        auto = apk.build_h6138_music_frame(10, auto_color=True)
        self.assertEqual(auto[2:5], bytes([3, 0, 10]))
