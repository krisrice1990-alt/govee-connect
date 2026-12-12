"""Batch A+B transport tests: plug auth ordering/reconnect/redaction
and the LAN scene helper end-to-end path.

Offline only: Home Assistant and bleak are stubbed, the BLE client is a
stateful fake that answers (or refuses, or stays silent) per script,
and LAN scenes come from a cached file with the network mocked out.
No hardware claim is made.

Run: python3 -m unittest tests.test_batch_ab_transport -v
"""

import ast
import asyncio
import base64
import json
import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _mod(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module
    return module


class _BleakError(Exception):
    pass


if "bleak" not in sys.modules:
    _mod("bleak", BleakClient=type("BleakClient", (), {}),
         BleakError=_BleakError)
for _name in ("homeassistant", "homeassistant.helpers"):
    if _name not in sys.modules:
        _mod(_name).__path__ = []
if "homeassistant.core" not in sys.modules:
    _mod("homeassistant.core", CALLBACK_TYPE=object,
         callback=lambda fn: fn, HomeAssistant=object)


class _DeviceInfo(dict):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


if "homeassistant.helpers.device_registry" not in sys.modules:
    _mod("homeassistant.helpers.device_registry", DeviceInfo=_DeviceInfo)
if "homeassistant.helpers.event" not in sys.modules:
    _mod("homeassistant.helpers.event",
         async_call_later=lambda hass, delay, cb: (lambda: None))


class _UpdateFailed(Exception):
    pass


class _DataUpdateCoordinator:
    def __init__(self, hass, logger, name=None, update_interval=None):
        self.hass = hass
        self.data = None
        self.last_update_success = True
        self._listeners = []

    def __class_getitem__(cls, item):
        return cls

    def async_set_updated_data(self, data):
        self.data = data
        for cb in list(self._listeners):
            cb()

    def async_add_listener(self, cb):
        self._listeners.append(cb)
        return lambda: self._listeners.remove(cb)

    async def async_shutdown(self):
        pass


if "homeassistant.helpers.update_coordinator" not in sys.modules:
    _mod("homeassistant.helpers.update_coordinator",
         DataUpdateCoordinator=_DataUpdateCoordinator,
         CoordinatorEntity=object, UpdateFailed=_UpdateFailed)

_pkg = sys.modules.get("gc")
if _pkg is None:
    _pkg = _mod("gc")
    _pkg.__path__ = [str(PKG)]


async def _no_connection(hass, address, **kwargs):
    raise _BleakError("no hardware in tests")


if "gc.ble_connection" not in sys.modules:
    _mod("gc.ble_connection", async_establish_ble_connection=_no_connection)

if "gc.const" not in sys.modules:
    _const_tree = ast.parse((PKG / "const.py").read_text())
    _const_values = {}
    for _node in _const_tree.body:
        if isinstance(_node, ast.Assign) and isinstance(
                _node.targets[0], ast.Name) and _node.targets[0].id in (
                "DOMAIN", "ICE_MAKER_MODELS", "KETTLE_TEMPERATURE_MODELS",
                "PLUG_MODELS", "SIMPLE_POWER_APPLIANCE_MODELS"):
            _value = _node.value
            if isinstance(_value, ast.Call):
                _const_values[_node.targets[0].id] = frozenset(
                    ast.literal_eval(_value.args[0]))
            else:
                _const_values[_node.targets[0].id] = ast.literal_eval(_value)
    _mod("gc.const", **_const_values)

import importlib  # noqa: E402

plug = importlib.import_module("gc.plug_protocol")
coord_mod = importlib.import_module("gc.appliance_coordinator")
helper_mod = importlib.import_module("gc.lan_govee_helper")
ptreal = importlib.import_module("gc.lan_ptreal_protocol")
Coordinator = coord_mod.GoveeApplianceCoordinator
PlugAuthenticationError = coord_mod.PlugAuthenticationError
GoveeHelper = helper_mod.GoveeHelper

TOKEN = bytes.fromhex("deadbeef01020304")
OTHER_TOKEN = bytes.fromhex("0102030405060708")


def token_reply(token=TOKEN):
    return plug.build_frame(0xAA, 0xB1, b"\x01" + token)


def auth_ack(success=True):
    return plug.build_frame(0x33, 0xB2, b"\x00" if success else b"\x01")


class FakeServices:
    def get_characteristic(self, uuid):
        return object()


class FakeClient:
    """Captures writes; responder(frame) -> reply frames fed to _notify."""

    def __init__(self, coordinator=None, responder=None):
        self.is_connected = True
        self.writes = []
        self.services = FakeServices()
        self._coordinator = coordinator
        self._responder = responder

    async def write_gatt_char(self, uuid, data, response=False):
        self.writes.append(bytes(data))
        if self._responder is not None:
            for reply in self._responder(bytes(data)) or ():
                self._coordinator._notify(0, bytearray(reply))

    async def start_notify(self, uuid, callback):
        self._notify_callback = callback

    async def disconnect(self):
        self.is_connected = False

    def commands(self):
        return [(frame[0], frame[1]) for frame in self.writes]


def happy_responder(frame):
    if frame[:2] == b"\xaa\xb1":
        return [token_reply()]
    if frame[:2] == b"\x33\xb2":
        return [auth_ack(True)]
    if frame[:2] == b"\xaa\x01":
        return [plug.build_frame(0xAA, 0x01, b"\x01")]
    return []


def make(model="H5086", responder=happy_responder, token=None):
    coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", model)
    client = FakeClient(coordinator, responder)
    coordinator._client = client
    if token is not None:
        coordinator.plug_session.secret_token = token
    return coordinator, client


class PlugAuthTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self._timeout = coord_mod.PLUG_AUTH_TIMEOUT
        coord_mod.PLUG_AUTH_TIMEOUT = 0.2

    def tearDown(self):
        coord_mod.PLUG_AUTH_TIMEOUT = self._timeout

    async def test_acquire_present_then_switch_ordering(self):
        coordinator, client = make()
        await coordinator.async_set_power(True)
        self.assertEqual(
            client.commands(),
            [(0xAA, 0xB1), (0x33, 0xB2), (0x33, 0x01), (0xAA, 0x01)],
        )
        self.assertIs(coordinator.plug_session.authenticated, True)
        self.assertEqual(coordinator.plug_session.secret_token, TOKEN)
        self.assertIs(coordinator.is_on, True)

    async def test_held_token_skips_acquisition(self):
        coordinator, client = make(token=TOKEN)
        await coordinator.async_set_power(True)
        self.assertEqual(
            client.commands(),
            [(0x33, 0xB2), (0x33, 0x01), (0xAA, 0x01)],
        )

    async def test_token_refusal_raises_and_sends_no_switch(self):
        def responder(frame):
            if frame[:2] == b"\xaa\xb1":
                return [plug.build_frame(0xAA, 0xB1, b"\x00" + TOKEN)]
            return []

        coordinator, client = make(responder=responder)
        with self.assertRaises(PlugAuthenticationError):
            await coordinator.async_set_power(True)
        self.assertEqual(client.commands(), [(0xAA, 0xB1)])
        self.assertIsNone(coordinator.plug_session.secret_token)
        self.assertIsNone(coordinator.is_on)

    async def test_token_acquisition_timeout_raises(self):
        coord_mod.PLUG_AUTH_TIMEOUT = 0.05
        coordinator, client = make(responder=lambda frame: [])
        with self.assertRaises(PlugAuthenticationError):
            await coordinator.async_set_power(True)
        self.assertEqual(client.commands(), [(0xAA, 0xB1)])
        self.assertIsNone(coordinator.is_on)

    async def test_missing_token_presentation_raises_without_write(self):
        coordinator, client = make()
        with self.assertRaises(PlugAuthenticationError):
            await coordinator._plug_present_token()
        self.assertEqual(client.writes, [])

    async def test_negative_ack_raises_and_never_re_pairs(self):
        def responder(frame):
            if frame[:2] == b"\x33\xb2":
                return [auth_ack(False)]
            return happy_responder(frame)

        coordinator, client = make(responder=responder, token=TOKEN)
        with self.assertRaises(PlugAuthenticationError):
            await coordinator.async_set_power(True)
        # B2 only: no B1 re-pair, no switch, no optimistic state.
        self.assertEqual(client.commands(), [(0x33, 0xB2)])
        self.assertIs(coordinator.plug_session.authenticated, False)
        self.assertEqual(coordinator.plug_session.secret_token, TOKEN)
        self.assertIsNone(coordinator.is_on)

    async def test_auth_ack_timeout_raises_and_never_re_pairs(self):
        coord_mod.PLUG_AUTH_TIMEOUT = 0.05
        coordinator, client = make(responder=lambda frame: [], token=TOKEN)
        with self.assertRaises(PlugAuthenticationError):
            await coordinator.async_set_power(True)
        self.assertEqual(client.commands(), [(0x33, 0xB2)])
        self.assertIsNone(coordinator.plug_session.authenticated)
        self.assertIsNone(coordinator.is_on)

    async def test_unrelated_frames_do_not_satisfy_auth_wait(self):
        coord_mod.PLUG_AUTH_TIMEOUT = 0.05

        def responder(frame):
            if frame[:2] == b"\x33\xb2":
                return [
                    plug.build_frame(0xAA, 0x01, b"\x01"),      # switch
                    plug.build_frame(0xEE, 0x19, bytes(13)),    # electric
                    plug.build_frame(0x33, 0x01, b"\x00"),      # switch ack
                ]
            return []

        coordinator, client = make(responder=responder, token=TOKEN)
        with self.assertRaises(PlugAuthenticationError):
            await coordinator.async_set_power(True)
        self.assertEqual(client.commands(), [(0x33, 0xB2)])

    async def test_unrelated_then_real_ack_succeeds(self):
        coordinator, client = make(token=TOKEN)

        def responder(frame):
            if frame[:2] == b"\x33\xb2":
                asyncio.get_running_loop().call_later(
                    0.02, coordinator._notify, 0, bytearray(auth_ack(True)))
                return [plug.build_frame(0xAA, 0x01, b"\x00")]
            return happy_responder(frame)

        client._responder = responder
        await coordinator.async_set_power(True)
        self.assertIs(coordinator.plug_session.authenticated, True)
        self.assertEqual(
            client.commands(),
            [(0x33, 0xB2), (0x33, 0x01), (0xAA, 0x01)],
        )

    async def test_stale_ack_and_unsolicited_token_ignored(self):
        coordinator, _client = make(token=TOKEN)
        coordinator._notify(0, bytearray(auth_ack(True)))
        self.assertIsNone(coordinator.plug_session.authenticated)
        coordinator._notify(0, bytearray(token_reply(OTHER_TOKEN)))
        self.assertEqual(coordinator.plug_session.secret_token, TOKEN)

    async def test_orderly_disconnect_requires_new_b2_ack(self):
        coordinator, client = make(token=TOKEN)
        await coordinator.async_set_power(True)
        self.assertIs(coordinator.plug_session.authenticated, True)
        await coordinator._disconnect_locked()
        self.assertIsNone(coordinator.plug_session.authenticated)
        self.assertEqual(coordinator.plug_session.secret_token, TOKEN)

        client2 = FakeClient(coordinator, happy_responder)
        coordinator._client = client2
        await coordinator.async_set_power(False)
        # Fresh presentation on the new connection; no B1 re-pair.
        self.assertEqual(
            client2.commands(),
            [(0x33, 0xB2), (0x33, 0x01), (0xAA, 0x01)],
        )
        self.assertIs(coordinator.plug_session.authenticated, True)

    async def test_unexpected_disconnect_invalidates_auth(self):
        coordinator, client = make(token=TOKEN)
        await coordinator.async_set_power(True)
        coordinator._disconnected_callback(FakeClient())  # stale: ignored
        self.assertIs(coordinator.plug_session.authenticated, True)
        coordinator._disconnected_callback(client)
        self.assertIsNone(coordinator.plug_session.authenticated)
        self.assertIsNone(coordinator._client)
        self.assertEqual(coordinator.plug_session.secret_token, TOKEN)

    async def test_disconnect_mid_auth_fails_waiter(self):
        coordinator, client = make(responder=lambda frame: [], token=TOKEN)
        task = asyncio.create_task(coordinator.async_set_power(True))
        await asyncio.sleep(0.02)
        coordinator._disconnected_callback(client)
        with self.assertRaises(PlugAuthenticationError):
            await task
        self.assertEqual(client.commands(), [(0x33, 0xB2)])

    async def test_new_connection_resets_authentication(self):
        coordinator, client = make(token=TOKEN)
        coordinator.plug_session.authenticated = True
        client.is_connected = False
        new_client = FakeClient(coordinator, happy_responder)
        captured = {}

        async def establish(hass, address, **kwargs):
            captured.update(kwargs)
            return new_client

        with mock.patch.object(
                coord_mod, "async_establish_ble_connection", establish):
            await coordinator._ensure_connected()
        self.assertIsNone(coordinator.plug_session.authenticated)
        self.assertIs(coordinator._client, new_client)
        self.assertEqual(
            captured.get("disconnected_callback"),
            coordinator._disconnected_callback,
        )

    async def test_poll_auth_failure_is_update_failed_no_reads(self):
        def responder(frame):
            if frame[:2] == b"\x33\xb2":
                return [auth_ack(False)]
            return []

        coordinator, client = make(responder=responder, token=TOKEN)
        with self.assertRaises(coord_mod.UpdateFailed):
            await coordinator._async_update_data()
        self.assertEqual(client.commands(), [(0x33, 0xB2)])

    async def test_credential_never_logged(self):
        coordinator, _client = make()  # acquisition logs B1 rx + B2 tx
        with self.assertLogs(coord_mod._LOGGER, level="DEBUG") as logs:
            await coordinator.async_set_power(True)
        text = "\n".join(logs.output)
        self.assertIn("redacted credential frame", text)
        self.assertNotIn(TOKEN.hex(), text)
        self.assertNotIn(TOKEN.hex().upper(), text)
        self.assertNotIn(base64.b64encode(TOKEN).decode(), text)
        self.assertNotIn(TOKEN.decode("latin-1"), text)


API_RESPONSE = {
    "data": {"categories": [{
        "categoryName": "Nature",
        "scenes": [
            {"sceneName": "Forest", "sceneId": 1, "lightEffects": [
                {"sceneCode": 212,
                 "scenceParam": base64.b64encode(b"\x01\x02\x03").decode()}]},
            {"sceneName": "Plain", "sceneId": 2, "lightEffects": [
                {"sceneCode": 8, "scenceParam": ""}]},
            {"sceneName": "NoCode", "sceneId": 3, "lightEffects": [
                {"sceneCode": 0, "scenceParam": ""}]},
        ],
    }]},
}


class LanSceneHelperTests(unittest.TestCase):
    def test_parameterless_scene_kept_with_activation_frame(self):
        scenes = GoveeHelper.parse_api_scene_response("H6199", API_RESPONSE)
        plain = [s for s in scenes if s["scene_name"] == "Plain"]
        self.assertEqual(len(plain), 1)
        frames = [base64.b64decode(c) for c in plain[0]["ptreal_cmds"]]
        self.assertEqual(
            [f.hex() for f in frames],
            ["330504080000000000000000000000000000003a"],
        )

    def test_parameter_scene_frames_exact(self):
        scenes = GoveeHelper.parse_api_scene_response("H6199", API_RESPONSE)
        forest = [s for s in scenes if s["scene_name"] == "Forest"][0]
        frames = [base64.b64decode(c) for c in forest["ptreal_cmds"]]
        self.assertEqual(
            [f.hex() for f in frames],
            ["a3ff010102010203" + "00" * 11 + "5e",
             "330504d4000000000000000000000000000000e6"],
        )

    def test_special_effect_model_gating_preserved(self):
        data = {"data": {"categories": [{
            "categoryName": "Cat",
            "scenes": [{"sceneName": "S", "sceneId": 1, "lightEffects": [{
                "sceneCode": 212,
                "scenceParam": base64.b64encode(b"\x01\x02\x03").decode(),
                "specialEffect": [{
                    "supportSku": ["H6159"],
                    "scenceParam": base64.b64encode(b"\x04\x05\x06").decode(),
                }],
            }]}],
        }]}}
        mine = GoveeHelper.parse_api_scene_response("H6159", data)[0]
        other = GoveeHelper.parse_api_scene_response("H6199", data)[0]
        self.assertEqual(
            base64.b64decode(mine["scence_param"]), b"\x04\x05\x06")
        self.assertEqual(
            base64.b64decode(other["scence_param"]), b"\x01\x02\x03")

    def test_code_zero_scene_unselectable_and_bad_param_skipped(self):
        scenes = GoveeHelper.parse_api_scene_response("H6199", API_RESPONSE)
        nocode = [s for s in scenes if s["scene_name"] == "NoCode"][0]
        self.assertEqual(nocode["ptreal_cmds"], [])
        bad = {"data": {"categories": [{
            "categoryName": "Cat",
            "scenes": [{"sceneName": "Bad", "sceneId": 9, "lightEffects": [
                {"sceneCode": 8, "scenceParam": "not base64!!"}]}],
        }]}}
        self.assertEqual(
            GoveeHelper.parse_api_scene_response("H6199", bad), [])

    def test_cached_scenes_offline_selection_to_sent_bytes(self):
        with tempfile.TemporaryDirectory() as config_dir:
            store = pathlib.Path(config_dir) / ".storage" / "govee_connect"
            store.mkdir(parents=True)
            (store / "H6199.json").write_text(json.dumps(API_RESPONSE))
            with mock.patch.object(
                    helper_mod.requests, "get",
                    side_effect=AssertionError("network used")):
                scenes, effect_map, effect_list = (
                    GoveeHelper.build_model_effect_list("H6199", config_dir))
            self.assertEqual(
                effect_list, ["Nature - Forest", "Nature - Plain"])
            self.assertFalse(any("music" in name.lower()
                                 for name in effect_list))
            # Selection -> the exact LAN datagram the coordinator sends
            # (PtRealMessage with do_checksum=False over these frames).
            entry = scenes[effect_map["Nature - Plain"]]
            frames = ptreal.decode_commands(entry["ptreal_cmds"])
            datagram = ptreal.build_ptreal_envelope(frames)
            self.assertEqual(
                json.loads(datagram),
                {"msg": {"cmd": "ptReal",
                         "data": {"command": entry["ptreal_cmds"]}}},
            )
            self.assertEqual(ptreal.parse_ptreal_envelope(datagram), frames)
            self.assertEqual(frames[0].hex(),
                             "330504080000000000000000000000000000003a")

    def test_flat_cache_parameterless_scene_repaired_offline(self):
        flat = [{
            "category": "Nature", "scene_name": "Plain", "scene_id": 2,
            "scene_code": 8, "scence_param": "", "ptreal_cmds": [],
        }]
        with tempfile.TemporaryDirectory() as config_dir:
            store = pathlib.Path(config_dir) / ".storage" / "govee_connect"
            store.mkdir(parents=True)
            (store / "H6199.json").write_text(json.dumps(flat))
            with mock.patch.object(
                    helper_mod.requests, "get",
                    side_effect=AssertionError("network used")):
                _scenes, effect_map, effect_list = (
                    GoveeHelper.build_model_effect_list("H6199", config_dir))
            self.assertEqual(effect_list, ["Nature - Plain"])
            self.assertIn("Nature - Plain", effect_map)


if __name__ == "__main__":
    unittest.main()
