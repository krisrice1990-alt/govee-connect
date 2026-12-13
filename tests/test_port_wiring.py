"""Wiring tests for community_ports_protocol production paths (0.5.0).

Fake BLE clients only; no hardware claim.  Covers: H5083 encrypted
session (handshake before B1/B2, wrap/unwrap, pairing retry,
invalidate on disconnect, plaintext models unchanged), H5086 ee19
electric notifications (encrypted + plaintext + power factor),
plug advertisement passive state, H7101/H7111 fan speed frame,
H60B0 native frame gating, strings/version consistency.

Run: python3 -m unittest tests.test_port_wiring -v
"""

import asyncio
import importlib
import json
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "govee_connect_port_wiring"


def _module(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


class _DataUpdateCoordinator:
    def __class_getitem__(cls, item):
        return cls

    def __init__(self, hass, logger, name=None, update_interval=None):
        self.hass = hass
        self.data = None
        self.last_update_success = True
        self.config_entry = None

    def async_set_updated_data(self, data):
        self.data = data

    async def async_shutdown(self):
        pass


class _BleakError(Exception):
    pass


def _install_stubs():
    stubs = {
        "bleak": _module(
            "bleak",
            BleakClient=type("BleakClient", (), {}),
            BleakError=_BleakError,
        ),
        "homeassistant": _module("homeassistant"),
        "homeassistant.core": _module(
            "homeassistant.core",
            CALLBACK_TYPE=object,
            callback=lambda func: func,
        ),
        "homeassistant.helpers": _module("homeassistant.helpers"),
        "homeassistant.helpers.device_registry": _module(
            "homeassistant.helpers.device_registry",
            DeviceInfo=lambda **kwargs: kwargs,
        ),
        "homeassistant.helpers.event": _module(
            "homeassistant.helpers.event",
            async_call_later=lambda hass, delay, cb: (lambda: None),
        ),
        "homeassistant.helpers.update_coordinator": _module(
            "homeassistant.helpers.update_coordinator",
            DataUpdateCoordinator=_DataUpdateCoordinator,
            UpdateFailed=type("UpdateFailed", (Exception,), {}),
        ),
    }
    package = _module(PKG_NAME)
    package.__path__ = [str(PKG)]
    stubs[PKG_NAME] = package
    stubs[f"{PKG_NAME}.const"] = _module(
        f"{PKG_NAME}.const",
        DOMAIN="govee_connect",
        ICE_MAKER_MODELS=frozenset({"H7172", "H7178", "H717D"}),
        KETTLE_TEMPERATURE_MODELS=frozenset({"H7170", "H7171", "H7175"}),
        PLUG_MODELS=frozenset({
            "H5080", "H5082", "H5083", "H5085", "H5086", "H5089",
            "H5160", "H5161",
        }),
    )

    async def _no_connection(hass, address, **kwargs):
        raise _BleakError("no hardware in tests")

    stubs[f"{PKG_NAME}.ble_connection"] = _module(
        f"{PKG_NAME}.ble_connection",
        async_establish_ble_connection=_no_connection,
    )
    added = [name for name in stubs if name not in sys.modules]
    sys.modules.update(stubs)
    return added


_ADDED = _install_stubs()
plug = importlib.import_module(f"{PKG_NAME}.plug_protocol")
ports = importlib.import_module(f"{PKG_NAME}.community_ports_protocol")
coord_mod = importlib.import_module(f"{PKG_NAME}.appliance_coordinator")
for _name in _ADDED:
    if not _name.startswith(PKG_NAME):
        sys.modules.pop(_name, None)

Coordinator = coord_mod.GoveeApplianceCoordinator
TOKEN = b"12345678"
SESSION_KEY = bytes(range(16))


class FakeClient:
    def __init__(self, coordinator, responder=None):
        self.is_connected = True
        self.writes = []
        self._coordinator = coordinator
        self._responder = responder

    async def write_gatt_char(self, uuid, data, response=False):
        self.writes.append(bytes(data))
        if self._responder is not None:
            for reply in self._responder(bytes(data)) or ():
                self._coordinator._notify(0, bytearray(reply))

    async def disconnect(self):
        self.is_connected = False


def _frame(pro, cmd, payload=b""):
    return plug.build_frame(pro, cmd, payload)


class H5083WiringTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self._saved = (
            coord_mod.H5083_PAIRING_RETRY_INTERVAL,
            coord_mod.H5083_PAIRING_TIMEOUT,
            coord_mod.H5083_HANDSHAKE_TIMEOUT,
        )
        coord_mod.H5083_PAIRING_RETRY_INTERVAL = 0.01
        coord_mod.H5083_PAIRING_TIMEOUT = 2.0
        coord_mod.H5083_HANDSHAKE_TIMEOUT = 0.2

    def tearDown(self):
        (coord_mod.H5083_PAIRING_RETRY_INTERVAL,
         coord_mod.H5083_PAIRING_TIMEOUT,
         coord_mod.H5083_HANDSHAKE_TIMEOUT) = self._saved

    def make_h5083(self, *, refuse_first_b1=True):
        """Coordinator + fake plug speaking the encrypted session."""
        stored = []
        coordinator = Coordinator(
            object(), "AA:BB:CC:DD:EE:FF", "H5083",
            on_plug_token=stored.append)
        plug_side = {"session": None, "b1_count": 0, "plain": []}

        def responder(raw):
            if plug_side["session"] is None:
                plain = ports.v1_unwrap_frame(raw, ports.STATIC_V1_KEY)
                plug_side["plain"].append(plain)
                if plain[:2] == b"\xe7\x01":
                    body = b"\xe7\x01" + SESSION_KEY + b"\x00"
                    reply = body + bytes(
                        (plug.xor_checksum(body + b"\x00"),))
                    return [ports.v1_wrap_frame(reply, ports.STATIC_V1_KEY)]
                if plain[:2] == b"\xe7\x02":
                    plug_side["session"] = ports.H5083EncryptedSession(
                        session_key=SESSION_KEY)
                    return []
                return []
            session = plug_side["session"]
            plain = session.unwrap(raw)
            assert plain is not None, "coordinator sent unwrapped frame"
            plug_side["plain"].append(plain)
            if plain[:2] == b"\xaa\xb1":
                plug_side["b1_count"] += 1
                if refuse_first_b1 and plug_side["b1_count"] == 1:
                    # Button not pressed yet.
                    return [session.wrap(_frame(0xAA, 0xB1, b"\x00" + TOKEN))]
                return [session.wrap(_frame(0xAA, 0xB1, b"\x01" + TOKEN))]
            if plain[:2] == b"\x33\xb2":
                assert TOKEN in plain
                return [session.wrap(_frame(0x33, 0xB2, b"\x00"))]
            if plain[:2] == b"\x33\x01":
                return [session.wrap(_frame(0x33, 0x01, b"\x00"))]
            if plain[:2] == b"\xaa\x01":
                return [session.wrap(_frame(0xAA, 0x01, b"\x01"))]
            return []

        client = FakeClient(coordinator, responder)
        coordinator._client = client
        return coordinator, client, plug_side, stored

    async def test_handshake_pairing_retry_wrap_and_invalidate(self):
        coordinator, client, plug_side, stored = self.make_h5083()
        await coordinator.async_set_power(True)
        plain_cmds = [(f[0], f[1]) for f in plug_side["plain"]]
        # Handshake strictly before B1/B2/switch.
        self.assertEqual(
            plain_cmds[:2], [(0xE7, 0x01), (0xE7, 0x02)])
        self.assertEqual(
            plain_cmds[2:],
            [(0xAA, 0xB1), (0xAA, 0xB1), (0x33, 0xB2),
             (0x33, 0x01), (0xAA, 0x01)])
        # Pairing retried after the AA B1 00 refusal.
        self.assertEqual(plug_side["b1_count"], 2)
        # No plaintext plug frame ever hit the wire.
        for raw in client.writes:
            self.assertNotIn(raw[:2], (b"\xaa\xb1", b"\x33\xb2", b"\x33\x01"))
        self.assertTrue(coordinator.plug_session.authenticated)
        self.assertTrue(coordinator.is_on)
        self.assertEqual(len(stored), 1)  # token persisted via callback
        self.assertIsNotNone(coordinator._h5083_session.session_key)
        # Disconnect invalidates session key + auth proof.
        coordinator._disconnected_callback(client)
        self.assertIsNone(coordinator._h5083_session.session_key)
        self.assertIsNone(coordinator.plug_session.authenticated)

    async def test_handshake_timeout_sends_no_plug_frame(self):
        coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", "H5083")
        coordinator.plug_session.secret_token = TOKEN
        client = FakeClient(coordinator, lambda raw: [])
        coordinator._client = client
        with self.assertRaises(coord_mod.PlugAuthenticationError):
            await coordinator.async_set_power(True)
        self.assertEqual(len(client.writes), 1)  # e7 start only

    async def test_plaintext_model_unchanged(self):
        coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", "H5080")
        coordinator.plug_session.secret_token = TOKEN

        def responder(frame):
            if frame[:2] == b"\x33\xb2":
                return [_frame(0x33, 0xB2, b"\x00")]
            if frame[:2] == b"\x33\x01":
                return [_frame(0x33, 0x01, b"\x00")]
            if frame[:2] == b"\xaa\x01":
                return [_frame(0xAA, 0x01, b"\x01")]
            return []

        client = FakeClient(coordinator, responder)
        coordinator._client = client
        self.assertIsNone(coordinator._h5083_session)
        await coordinator.async_set_power(True)
        self.assertEqual(
            [(f[0], f[1]) for f in client.writes],
            [(0x33, 0xB2), (0x33, 0x01), (0xAA, 0x01)])
        self.assertTrue(coordinator.is_on)


class H5086ElectricWiringTests(unittest.TestCase):
    def make(self):
        coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", "H5086")
        coordinator.plug_session.secret_token = TOKEN
        return coordinator

    def test_encrypted_and_plaintext_ee19_with_pf(self):
        coordinator = self.make()
        encrypted = bytes.fromhex("39fbaa1dd8d048759bbf90517748e6e368ee4067")
        coordinator._notify(0, bytearray(encrypted))
        snap = coordinator.snapshot()
        self.assertEqual(snap["plug_power_w"], 43.24)
        self.assertEqual(snap["plug_voltage_v"], 120.05)
        self.assertEqual(snap["plug_power_factor_pct"], 96)
        self.assertAlmostEqual(snap["plug_energy_kwh"], 0.7311)
        plaintext = bytes.fromhex("ee1900585f0000182ec10018000b3f6300000048")
        coordinator._notify(0, bytearray(plaintext))
        snap = coordinator.snapshot()
        self.assertEqual(snap["plug_power_w"], 28.79)
        self.assertEqual(snap["plug_power_factor_pct"], 99)

    def test_read_reply_has_no_pf_and_garbage_falls_through(self):
        coordinator = self.make()
        # AA 19 read reply: same fields, PF not claimed.
        payload = bytes.fromhex("00585f0000182ec10018000b3f")
        coordinator._notify(0, bytearray(_frame(0xAA, 0x19, payload)))
        snap = coordinator.snapshot()
        self.assertEqual(snap["plug_power_w"], 28.79)
        self.assertIsNone(snap["plug_power_factor_pct"])
        # Garbage frame: no crash, reading retained.
        coordinator._notify(0, bytearray(b"\x00" * 20))
        self.assertEqual(coordinator.snapshot()["plug_power_w"], 28.79)


class AdvertisementStateTests(unittest.TestCase):
    def test_single_outlet_seeds_while_disconnected(self):
        coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", "H5086")
        # H5086 byte[4] == 1 means on (trailing 0x00 firmware form).
        self.assertTrue(coordinator.apply_advertisement_state(
            {0xFFFF: b"\xec\x00\x00\x00\x01\x00"}))
        self.assertTrue(coordinator.is_on)
        self.assertEqual(
            coordinator.snapshot()["plug_advertised_switch_states"],
            (True,))

    def test_h5082_recorded_not_folded_into_outlets(self):
        coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", "H5082")
        self.assertTrue(coordinator.apply_advertisement_state(
            {0xFFFF: b"\xec\x00\x02"}))  # left on, right off
        self.assertEqual(coordinator.advertised_switch_states, (True, False))
        self.assertIsNone(coordinator.plug_session.switch_states)

    def test_unevidenced_model_and_connected_readback_win(self):
        strip = Coordinator(object(), "AA:BB:CC:DD:EE:FF", "H5160")
        self.assertFalse(strip.apply_advertisement_state(
            {0xFFFF: b"\xec\x00\x01"}))
        coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", "H5080")
        coordinator.plug_session.switch_states = (False,)
        coordinator.is_on = False
        coordinator._client = FakeClient(coordinator)
        self.assertTrue(coordinator.apply_advertisement_state(
            {0xFFFF: b"\xec\x00\x01"}))
        self.assertFalse(coordinator.is_on)  # readback not overridden
        self.assertEqual(coordinator.advertised_switch_states, (True,))


class FanSpeedWiringTests(unittest.IsolatedAsyncioTestCase):
    async def test_captured_models_clamp_step(self):
        for model in ("H7101", "H7111"):
            coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", model)
            client = FakeClient(coordinator)
            coordinator._client = client
            await coordinator.async_set_gear(99)
            self.assertEqual(
                client.writes[0], ports.build_fan_speed_frame(12), model)
            self.assertEqual(coordinator.gear, 12)

    async def test_h7102_keeps_apk_gear_frame(self):
        coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", "H7102")
        client = FakeClient(coordinator)
        coordinator._client = client
        await coordinator.async_set_gear(99)
        self.assertEqual(client.writes[0][:4], b"\x33\x05\x01\x63")

    def test_oscillation_refusal_documented_not_sent(self):
        self.assertIn("V1 encrypted", ports.FAN_OSCILLATION_WIRING_REFUSAL)
        source = (PKG / "appliance_coordinator.py").read_text()
        self.assertNotIn("build_fan_oscillation_frame", source)
        self.assertIn("FAN_OSCILLATION_WIRING_REFUSAL", source)


class H60B0WiringTests(unittest.TestCase):
    def test_native_frame_gate_exact_shapes(self):
        for frame in (
            ports.build_h60b0_ripple_flow_frame(5),
            ports.build_h60b0_ct_frame(4000),
            ports.build_h60b0_side_light_frame(True),
            ports.build_h60b0_side_light_frame(False),
        ):
            self.assertTrue(ports.is_h60b0_native_frame(frame), frame.hex())
        tampered = bytearray(ports.build_h60b0_side_light_frame(True))
        tampered[10] = 1
        tampered[19] = plug.xor_checksum(bytes(tampered))
        self.assertFalse(ports.is_h60b0_native_frame(bytes(tampered)))
        self.assertFalse(ports.is_h60b0_native_frame(b"\x33\x01\x01" + b"\x00" * 17))
        self.assertEqual(
            ports.parse_h60b0_ct_frame(ports.build_h60b0_ct_frame(4000)),
            4000)
        self.assertIsNone(
            ports.parse_h60b0_ct_frame(ports.build_h60b0_side_light_frame(True)))

    def test_production_paths_reference_builders(self):
        # const/light imports pull the full catalogue + HA, so the
        # entity-path wiring is asserted at the interface level
        # (same style as the H5160 production-path test).
        const = (PKG / "const.py").read_text()
        self.assertIn("supports_h60b0_native_frames=True", const)
        self.assertIn("supports_color_temperature=True", const)
        light_commands = (PKG / "light_commands.py").read_text()
        self.assertIn("build_h60b0_ct_frame(value)", light_commands)
        validator = (PKG / "generated_protocol_adapter.py").read_text()
        self.assertIn("is_h60b0_native_frame(frame)", validator)
        coordinator = (PKG / "coordinator.py").read_text()
        self.assertIn("async_set_h60b0_ripple_flow", coordinator)
        self.assertIn("async_set_h60b0_side_light", coordinator)
        self.assertIn("GoveeH60B0RippleFlowSpeed",
                      (PKG / "number.py").read_text())
        self.assertIn("GoveeH60B0SubLightSwitch",
                      (PKG / "switch.py").read_text())
        self.assertIn("plug_power_factor_pct",
                      (PKG / "sensor.py").read_text())


class StringsAndVersionTests(unittest.TestCase):
    def test_strings_identical_and_merged_backup_wording(self):
        strings = (PKG / "strings.json").read_bytes()
        en = (PKG / "translations" / "en.json").read_bytes()
        self.assertEqual(strings, en)
        data = json.loads(strings)
        for section in (
            data["config"]["step"]["cloud"]["data_description"],
            data["options"]["step"]["init"]["data_description"],
        ):
            # Two-mode policy: no second fallback toggle field; the
            # preference description carries the backup wording.
            self.assertNotIn("cloud_fallback", section)
            text = section["connection_preference"]
            self.assertIn("local first", text)
            self.assertIn("backup", text)
            self.assertIn("Local only", text)
        options = data["options"]["step"]["init"]
        self.assertIn("device_connection_preferences", options["data"])
        self.assertIn("verified_device_links", options["data"])
        self.assertIn(
            "device_connection_preferences", options["data_description"])
        self.assertIn("verified_device_links", options["data_description"])

    def test_manifest_version_matches_readme(self):
        # Version-agnostic: manifest and README must agree, whatever
        # the current release is. No historical version pin here.
        manifest = json.loads((PKG / "manifest.json").read_text())
        readme = (ROOT / "README.md").read_text()
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        self.assertIn(f"Version {manifest['version']} beta", readme)


if __name__ == "__main__":
    unittest.main()
