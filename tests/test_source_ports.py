"""Exact-fixture tests for community_ports_protocol + const row ports.

Fixture provenance (docs/SOURCE-INVENTORY.md):
- H5086 packets: captured packets from virtuald/govee-ble-plugs
  tests/test_h5086_power.py (Apache-2.0; encrypted form originally
  haileyok/govee-h5086-homeassistant, MIT).
- AES: FIPS-197 Appendix B vector.
- Fan/H60B0 frames: literal layouts from digital-homesteaders
  ble_codec.py / lasswellt ble_packet.py, checksum byte computed
  by hand-checked XOR (asserted as full literal hex).
- H5083 session: deterministic injected randomness; wrap/unwrap
  round-trip plus checksum-validation behaviour from virtuald
  plugs.py _H5083Session (no captured H5083 packet exists in the
  source repo, so no captured-fixture claim is made).
- H5160 production path: discovery -> const/manifest registration
  -> coordinator/switch wiring text -> three entity keys, using
  existing interfaces.  Source-derived, hardware-unproven.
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
community = load("community_family_protocol")


class AesTests(unittest.TestCase):
    def test_fips197_vector(self):
        key = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
        plain = bytes.fromhex("00112233445566778899aabbccddeeff")
        cipher = bytes.fromhex("69c4e0d86a7b0430d8cdb78070b4c55a")
        self.assertEqual(ports.aes128_ecb_encrypt_block(key, plain), cipher)
        self.assertEqual(ports.aes128_ecb_decrypt_block(key, cipher), plain)

    def test_rc4_known_vector(self):
        # RFC 6229 / classic vector: Key "Key", Plaintext "Plaintext"
        self.assertEqual(
            ports.rc4(b"Key", b"Plaintext").hex(), "bbf316e8d940af0ad3"
        )


class H5086PowerTests(unittest.TestCase):
    # (hex packet, (time_on_s, accum_wh, voltage_v, current_a, power_w, pf))
    KNOWN = [
        ("2e93d26cdde9ceeee2b88c2ad9e8d03368ee4034",
         (2459, 2.9, 119.91, 0.05, 4.26, 68)),
        ("39fbaa1dd8d048759bbf90517748e6e368ee4067",
         (12310, 731.1, 120.05, 0.37, 43.24, 96)),
        ("c85b67fe6b8b434cff7363e21355b7ba68ee40ea",
         (1278, 0.0, 121.83, 0.0, 0.0, 0)),
        ("ee1900585f0000182ec10018000b3f6300000048",
         (22623, 2.4, 119.69, 0.24, 28.79, 99)),
        ("ee190058640000192ec10018000b46630000000b",
         (22628, 2.5, 119.69, 0.24, 28.86, 99)),
    ]

    def test_captured_packets(self):
        for hex_packet, expected in self.KNOWN:
            r = ports.decode_h5086_notification(bytes.fromhex(hex_packet))
            got = (r.time_on_s, r.accum_wh, r.voltage_v, r.current_a,
                   r.power_w, r.power_factor_pct)
            self.assertEqual(got, expected, hex_packet)

    def test_pf_byte_agrees_with_plug_protocol_offsets(self):
        # Plaintext fixture through the older parser: same fields,
        # and PF lives at payload[13] which it did not surface.
        frame = bytes.fromhex("ee1900585f0000182ec10018000b3f6300000048")
        old = plug.parse_electric_frame(frame)
        self.assertEqual(old.power_w, 28.79)
        self.assertEqual(old.energy_kwh, 0.0024)
        self.assertEqual(frame[15], 99)

    def test_rejects(self):
        with self.assertRaises(ports.InvalidPowerPacket):
            ports.decode_h5086_notification(b"\x00" * 19)
        with self.assertRaises(ports.InvalidPowerPacket):
            ports.decode_h5086_notification(b"\x00" * 20)
        bad = bytearray.fromhex("ee1900585f0000182ec10018000b3f6300000048")
        bad[19] ^= 0x01
        with self.assertRaises(ports.InvalidPowerPacket):
            ports.decode_h5086_notification(bytes(bad))


class H5083SessionTests(unittest.TestCase):
    def test_handshake_and_wrap_round_trip(self):
        session = ports.H5083EncryptedSession(_random=lambda n: bytes(n))
        start = session.handshake_frame(1)
        self.assertEqual(len(start), 20)
        # Unwrapping under the static key yields e7 01 + 17 zeros + xor.
        plain = ports.v1_unwrap_frame(start, ports.STATIC_V1_KEY)
        self.assertEqual(plain[:2], b"\xe7\x01")
        self.assertEqual(plain[2:19], bytes(17))
        self.assertEqual(plug.xor_checksum(plain), plain[19])
        # Simulated plug reply carrying a session key at [2:18].
        reply_body = b"\xe7\x01" + bytes(range(16)) + b"\x00"
        reply = ports.v1_wrap_frame(
            reply_body + bytes((plug.xor_checksum(reply_body + b"\x00"),)),
            ports.STATIC_V1_KEY,
        )
        self.assertEqual(session.accept_handshake_reply(reply), bytes(range(16)))
        # Switch frame wrapped under session key unwraps + validates.
        switch = bytes.fromhex("3301110000000000000000000000000000000023")
        wrapped = session.wrap(switch)
        self.assertNotEqual(wrapped, switch)
        self.assertEqual(session.unwrap(wrapped), switch)
        # Garbage does not validate under either key.
        self.assertIsNone(session.unwrap(bytes(20)))
        session.invalidate()
        with self.assertRaises(ValueError):
            session.wrap(switch)

    def test_repr_never_leaks_key(self):
        session = ports.H5083EncryptedSession(session_key=bytes(range(16)))
        self.assertNotIn("000102", repr(session))


class AdvertisementStateTests(unittest.TestCase):
    def test_plug_states(self):
        self.assertEqual(
            ports.plug_advertisement_state("H5080", b"\xec\x00\x01"), (True,))
        self.assertEqual(
            ports.plug_advertisement_state("H5083", b"\xec\x00\x00"), (False,))
        # H5082: bit1=left, bit0=right (reverse of mask bitfield)
        self.assertEqual(
            ports.plug_advertisement_state("H5082", b"\xec\x02"), (True, False))
        self.assertEqual(
            ports.plug_advertisement_state("H5082", b"\xec\x01"), (False, True))
        # H5086 current firmware: ec 00 01 01 01 00 = on (byte 4)
        self.assertEqual(
            ports.plug_advertisement_state(
                "H5086", bytes.fromhex("ec0001010100")), (True,))
        self.assertEqual(
            ports.plug_advertisement_state(
                "H5086", bytes.fromhex("ec0001010000")), (False,))
        self.assertIsNone(ports.plug_advertisement_state("H5086", b"\xec\x00"))
        with self.assertRaises(ValueError):
            ports.plug_advertisement_state("H5160", b"\xec\x00\x01")


class CapturedFrameTests(unittest.TestCase):
    def test_fan_frames(self):
        # 33 16 01 ff ff ff ff, XOR checksum 33^16^01^ff^ff^ff^ff = 24
        self.assertEqual(
            ports.build_fan_oscillation_frame(True).hex(),
            "331601ffffffff00000000000000000000000024")
        self.assertEqual(
            ports.build_fan_oscillation_frame(False).hex(),
            "331600ffffffff00000000000000000000000025")
        # 33 05 01 06 -> checksum 33^05^01^06 = 31
        self.assertEqual(
            ports.build_fan_speed_frame(6).hex(),
            "3305010600000000000000000000000000000031")
        self.assertEqual(ports.build_fan_speed_frame(99)[3], 12)

    def test_h60b0_frames(self):
        # 33 05 2c 01 03 05 -> 33^05^2c^01^03^05 = 1d
        self.assertEqual(
            ports.build_h60b0_ripple_flow_frame(5).hex(),
            "33052c010305000000000000000000000000001d")
        # 33 05 2c 03 03 0a e6 (2790K) -> xor = 33^05^2c^03^03^0a^e6 = f6
        self.assertEqual(
            ports.build_h60b0_ct_frame(2790).hex(),
            "33052c03030ae6000000000000000000000000f6")
        self.assertEqual(ports.build_h60b0_ct_frame(100)[5:7],
                         (2000).to_bytes(2, "big"))
        # 33 30 02 01 -> xor = 00
        self.assertEqual(
            ports.build_h60b0_side_light_frame(True).hex(),
            "3330020100000000000000000000000000000000")


class ConstRowPortTests(unittest.TestCase):
    def test_corrected_models_not_in_legacy_catalogue(self):
        const = (PKG / "const.py").read_text()
        legacy = const.split("_LEGACY_GENERIC_RGB_MODELS = (", 1)[1]
        # Only the two generic tuple literals: the span up to
        # BLE_DISCOVERABLE_MODELS now also contains the worker-a
        # H6181-family profiles, whose command_grammar="H6181"
        # strings would false-positive the H6181 check below.
        legacy = legacy.split("_LEGACY_GENERIC_RGB_MODELS +=", 1)[0]
        for model in ("H6006", "H6181", "H6022", "H60B0", "H7015"):
            self.assertNotIn(f'"{model}"', legacy, model)
            self.assertIn(f'"{model}": ModelProfile(', const, model)
        for model in ("H6135", "H6137"):
            self.assertIn(f'"{model}"', legacy, model)
        # Generic discovery matcher already covers the new rows.
        manifest = (PKG / "manifest.json").read_text()
        self.assertIn('"local_name": "Govee_H*"', manifest)


class H5160ProductionPathTests(unittest.TestCase):
    """discovery -> config registration -> coordinator -> 3 entities.

    Source-derived / hardware-unproven wording is asserted too.
    """

    def test_discovery_to_three_entities(self):
        # Discovery (existing interfaces)
        self.assertEqual(
            plug.plug_model_from_advertisement("Govee_H5160_1234"), "H5160")
        self.assertEqual(
            community.strip_advertisement_match("GVH5161_1234"), "H5161")
        # Registration
        const = (PKG / "const.py").read_text()
        self.assertIn('"H5160", "H5161"', const)  # PLUG_MODELS row
        manifest = (PKG / "manifest.json").read_text()
        self.assertIn("H516*", manifest)
        # Coordinator + switch platform route plugs generically
        coord = (PKG / "appliance_coordinator.py").read_text()
        self.assertIn("PLUG_MODELS", coord)
        self.assertIn("PlugSessionState(model)", coord)
        switch = (PKG / "switch.py").read_text()
        self.assertIn("plug_entity_keys", switch)
        # Three entities, exact frames per outlet
        self.assertEqual(
            plug.plug_entity_keys("H5160"),
            ("outlet_0", "outlet_1", "outlet_2"))
        self.assertEqual(
            plug.plug_entity_keys("H5161"),
            ("outlet_0", "outlet_1", "outlet_2"))
        session = plug.PlugSessionState("H5160")
        self.assertEqual(
            session.switch_write_frame(True, outlet=2).hex(),
            "3301440000000000000000000000000000000076")
        reply = bytes.fromhex("aa010500000000000000000000000000000000ae")
        event = session.apply_frame(reply)
        self.assertEqual(event.switch_states, (True, False, True))

    def test_hardware_unproven_wording(self):
        module = (PKG / "community_family_protocol.py").read_text()
        self.assertIn("Nothing here is hardware-proven", module)
        inventory = (ROOT / "docs" / "SOURCE-INVENTORY.md").read_text()
        self.assertIn("H5160/H5161", inventory)
        self.assertIn("hardware-unproven", inventory)


if __name__ == "__main__":
    unittest.main()
