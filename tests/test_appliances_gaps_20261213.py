"""2026-12-13 plugs/appliances/fans/H60B0 gap batch.

Evidence: targeted smali + dex5 controllers in the handoff zip,
lasswellt/digital-homesteaders MIT grammar.  Offline only; no
hardware proof is claimed anywhere here.
"""
import importlib.util
import pathlib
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


plug = load("plug_protocol")
ports = load("community_ports_protocol")
family = load("appliance_family_protocol")
cloud = load("cloud_api")


def cap(type_, instance, params=None):
    return cloud.Capability(type=type_, instance=instance,
                            parameters=params or {})


class PlugTracedTests(unittest.TestCase):
    def test_h5089_total_and_night_light(self):
        self.assertEqual(plug.build_total_switch_write_frame("H5089", False)[:3].hex(), "330200")
        self.assertEqual(plug.build_night_light_read_frame("H5089")[:3].hex(), "aa1b01")
        self.assertEqual(plug.build_night_light_value_write_frame("H5089", 50)[:5].hex(), "331b010232")
        with self.assertRaises(ValueError):
            plug.build_night_light_value_write_frame("H5089", 128)
        with self.assertRaises(ValueError):
            plug.build_night_light_write_frame("H5080", True)

    def test_night_light_parse_and_session(self):
        frame = plug.build_frame(0xAA, 0x1B, bytes([1, 1, 42]))
        state = plug.parse_night_light_frame("H5089", frame)
        self.assertEqual((state.on, state.value), (True, 42))
        session = plug.PlugSessionState("H5089")
        event = session.apply_frame(plug.build_frame(0xEE, 0x1B, bytes([1, 0, 7])))
        self.assertEqual(event.kind, "notify_night_light")
        self.assertFalse(session.night_light.on)

    def test_child_lock_both_models_h5083_refused(self):
        for model in ("H5086", "H5089"):
            self.assertEqual(plug.build_child_lock_write_frame(model, True)[:4].hex(), "331f0201")
        self.assertEqual(plug.build_child_lock_read_frame("H5089")[:3].hex(), "aa1f02")
        self.assertEqual(plug.build_child_lock_read_frame("H5086")[:2].hex(), "aa1f")
        self.assertTrue(plug.parse_child_lock_frame(
            "H5086", plug.build_frame(0xAA, 0x1F, bytes([2, 1]))))
        with self.assertRaises(ValueError):
            plug.build_child_lock_write_frame("H5083", True)
        self.assertIn("child_lock", plug.plug_entity_keys("H5086"))

    def test_indicator_and_power_warning(self):
        info = plug.IndicatorNotDisturb(True, 22, 0, 7, 30, False)
        frame = plug.build_indicator_not_disturb_write_frame("H5086", info)
        self.assertEqual(frame[:8].hex(), "3316011600071e00")
        reply = plug.build_frame(0xAA, 0x16, frame[2:8])
        self.assertEqual(plug.parse_indicator_not_disturb_frame("H5086", reply), info)
        self.assertEqual(plug.build_power_warning_write_frame("H5086", True, None)[:5].hex(), "332701ffff")
        self.assertEqual(plug.build_power_warning_write_frame("H5086", True, 100, v2=True)[:6].hex(), "332702010064")
        with self.assertRaises(ValueError):
            plug.build_indicator_not_disturb_write_frame("H5089", info)

    def test_h5086_unit_provenance_honest(self):
        self.assertIn("hardware-unproven", plug.ELECTRIC_UNIT_PROVENANCE["energy_kwh"])
        self.assertIn("not a wire field", plug.ELECTRIC_UNIT_PROVENANCE["derived_power_factor"])


class CloudGapTests(unittest.TestCase):
    def specs(self, sku, device_type, caps):
        dev = cloud.CloudDevice(sku=sku, device="AA:BB", name=sku,
                                device_type=device_type, capabilities=caps)
        return {(s.platform, s.instance) for s in cloud.entity_specs(dev)}

    def test_h5081_h5901_cloud_switch_only(self):
        for sku in ("H5081", "H5901"):
            self.assertEqual(
                self.specs(sku, "devices.types.socket",
                           [cap("devices.capabilities.on_off", "powerSwitch")]),
                {("switch", "powerSwitch")})

    def test_h5089_night_light_binds_nightlight_toggle(self):
        caps = [
            cap("devices.capabilities.on_off", "powerSwitch"),
            cap("devices.capabilities.toggle", "nightlightToggle"),
            cap("devices.capabilities.toggle", "socketToggle1"),
            cap("devices.capabilities.toggle", "socketToggle2"),
            cap("devices.capabilities.range", "brightness",
                {"range": {"min": 1, "max": 100, "precision": 1}}),
            cap("devices.capabilities.color_setting", "colorRgb"),
            cap("devices.capabilities.mode", "nightlightScene",
                {"options": [{"name": "Warm", "value": 1}]}),
        ]
        got = self.specs("H5089", "devices.types.socket", caps)
        self.assertIn(("light", "nightlightToggle"), got)
        self.assertNotIn(("light", "powerSwitch"), got)
        self.assertIn(("switch", "powerSwitch"), got)
        self.assertIn(("switch", "socketToggle1"), got)
        self.assertIn(("select", "nightlightScene"), got)
        self.assertNotIn(("number", "brightness"), got)

    def test_h7161_cloud_preset_scene(self):
        caps = [
            cap("devices.capabilities.on_off", "powerSwitch"),
            cap("devices.capabilities.mode", "presetScene",
                {"options": [{"name": f"S{i}", "value": i} for i in range(5)]}),
            cap("devices.capabilities.event", "lackWaterEvent"),
        ]
        got = self.specs("H7161", "devices.types.humidifier", caps)
        self.assertIn(("switch", "powerSwitch"), got)
        self.assertIn(("select", "presetScene"), got)

    def test_cloud_light_entity_uses_spec_instance(self):
        src = (PKG / "cloud_entities.py").read_text()
        self.assertIn("self._power_instance", src)
        self.assertNotIn('require("powerSwitch")', src)


class H60B0MusicTests(unittest.TestCase):
    def test_preset_frames(self):
        frame = ports.build_h60b0_music_effect_frame("rippling")
        self.assertEqual(frame[:5].hex(), "3305133163")
        self.assertEqual(ports.parse_h60b0_music_effect_frame(frame), "rippling")
        self.assertTrue(ports.is_h60b0_native_frame(frame))
        self.assertEqual(len(ports.H60B0_MUSIC_EFFECTS), 7)
        with self.assertRaises(ValueError):
            ports.build_h60b0_music_effect_frame("custom")


class FanTests(unittest.TestCase):
    def test_mac_plus_one_known_fans_only(self):
        self.assertEqual(ports.fan_advertised_address("H7111", "AA:BB:CC:DD:EE:FF"),
                         "AA:BB:CC:DD:EF:00")
        self.assertTrue(ports.fan_identity_match("H7101", "AA:BB:CC:DD:EE:00",
                                                 "AA:BB:CC:DD:EE:01"))
        self.assertFalse(ports.fan_identity_match("H7101", "AA:BB:CC:DD:EE:00",
                                                  "AA:BB:CC:DD:EE:02"))
        # Unknown model: no +1 tolerance, neighbour never merged.
        self.assertFalse(ports.fan_identity_match("H6000", "AA:BB:CC:DD:EE:00",
                                                  "AA:BB:CC:DD:EE:01"))

    def test_encrypted_session_roundtrip(self):
        session = ports.FanEncryptedSession(_random=lambda n: bytes(n))
        handshake = session.handshake_frame(1)
        self.assertEqual(len(handshake), 20)
        # Simulate device reply carrying a session key.
        plain = bytes([0xE7, 1]) + bytes(range(16)) + b"\x00"
        plain = plain[:19] + bytes([plug.xor_checksum(plain)])
        reply = ports.v1_wrap_frame(plain, ports.STATIC_V1_KEY)
        session.accept_handshake_reply(reply)
        wrapped = ports.build_fan_oscillation_frame_encrypted(session, True)
        self.assertEqual(session.unwrap(wrapped),
                         ports.build_fan_oscillation_frame(True))
        self.assertIn("hardware", ports.FAN_OSCILLATION_WIRING_REFUSAL)


class ApplianceBeanTests(unittest.TestCase):
    def test_h7161_custom(self):
        self.assertEqual(family.build_h7161_custom_write(
            "H7162", "fog", on=True, minutes=30)[:7].hex(), "3a05010101001e")
        reply = family.build_frame(0xAA, 5, bytes([1, 2, 0, 0, 15, 0, 0, 9]))
        state = family.parse_h7161_custom_reply(reply, "lighting")
        self.assertEqual((state.on, state.minutes, state.leave_seconds), (False, 15, 9))
        with self.assertRaises(ValueError):
            family.build_h7161_custom_write("H7160", "fog", on=True, minutes=1)

    def test_swing_rotate_not_disturb(self):
        self.assertEqual(family.build_swing_leaf_write(
            "H7133", enable=True, speed=2, wind_area=3)[:4].hex(), "332a0123")
        reply = family.build_frame(0xAA, 0x2A, bytes([1, 0x23]))
        self.assertEqual(family.parse_swing_leaf_reply(reply).speed, 2)
        self.assertEqual(family.build_rotate_write("H713A", True)[:3].hex(), "331801")
        nd = family.NotDisturbState(True, True, 0, 0, 0, 0)
        self.assertEqual(family.build_not_disturb_write("H7130", nd)[:7].hex(),
                         "331601ffffffff")
        parsed = family.parse_not_disturb_reply(
            family.build_frame(0xAA, 0x16, bytes([1, 0xFF, 0xFF, 0xFF, 0xFF])))
        self.assertTrue(parsed.forever)
        self.assertEqual((parsed.end_hour, parsed.end_min), (23, 59))

    def test_water_dehumidifier_gear_kettle(self):
        reply = family.build_frame(0xAA, 0x22, bytes([5, 0, 120]))
        self.assertEqual(family.parse_water_level_reply(reply).endurance_minutes, 120)
        body = bytes([0, 60, 1, 0, 30, 1, 0, 1, 0])
        state = family.parse_dehumidifier_state_reply(
            family.build_frame(0xAA, 0x19, body))
        self.assertEqual((state.auto_stop_seconds, state.dry, state.drainage),
                         (60, True, False))
        run = family.parse_dehumidifier_run_reply(
            family.build_frame(0xAA, 0x17, bytes([0, 0, 0, 1] + [0] * 7)))
        self.assertTrue(run.water_full)
        self.assertEqual(family.build_gear_position_write(
            "H7140", flag=True, value=3)[:4].hex(), "331c0203")
        child = family.KettleDiyChild(80.0, True, 1, True)
        self.assertEqual(family.KettleDiyChild.from_bytes(child.to_bytes()), child)
        self.assertIsNone(family.KettleDiyChild.from_bytes(b"\xff\xff\xff\xff"))
        frame = family.build_kettle_diy_write("H7170", 0, child, child)
        self.assertEqual(frame[2:4].hex(), "0200")
        with self.assertRaises(ValueError):
            family.build_kettle_diy_write("H7175", 0, child, child)

    def test_revision_gates_refuse_unknown(self):
        self.assertIsNone(family.resolve_heater_auto_variant("H7135"))
        self.assertEqual(family.resolve_heater_auto_variant(
            "H7135", goods_type=153, protocol=1.2), "new")
        self.assertEqual(family.resolve_heater_auto_variant(
            "H7135", goods_type=153, protocol=1.1), "old")
        self.assertEqual(family.resolve_heater_auto_variant("H7136"), "new")
        self.assertIsNone(family.resolve_h7151_lock_pro())
        self.assertEqual(family.resolve_h7151_lock_pro(constructor_flag=True), 0x3A)
        self.assertIsNone(family.resolve_h5083_feature_gate(hard=10003))
        self.assertTrue(family.resolve_h5083_feature_gate(hard=10003, soft=40100))
        self.assertFalse(family.resolve_h5083_feature_gate(hard=1, soft=40100))


if __name__ == "__main__":
    unittest.main()
