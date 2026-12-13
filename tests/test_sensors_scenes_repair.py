"""Sensors/scenes/repair tests (workstream 3).

Offline only: Home Assistant and bleak are stubbed, the BLE client is
a scripted fake, scene downloads are mocked, and the Repairs issue
registry is a fake.  Covers the source-only sensor boundary registry
+ evidenced gateway request frames, scene catalogue offline/refresh
behaviour, plug missing-token repair signalling, and switch-write
ack/readback confirmation.  No hardware claim is made.

Run: python3 -m unittest tests.test_sensors_scenes_repair -v
"""

import asyncio
import base64
import enum
import importlib
import json
import pathlib
import struct
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "govee_connect_ws3"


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
        self._listeners = []

    def async_set_updated_data(self, data):
        self.data = data
        for callback in list(self._listeners):
            callback()

    def async_add_listener(self, callback):
        self._listeners.append(callback)
        return lambda: self._listeners.remove(callback)

    async def async_shutdown(self):
        pass


class _BleakError(Exception):
    pass


def _install_stubs():
    bluetooth = _module(
        "homeassistant.components.bluetooth",
        async_register_callback=lambda *a, **k: (lambda: None),
        async_last_service_info=lambda *a, **k: None,
        BluetoothCallbackMatcher=lambda **k: k,
        BluetoothScanningMode=enum.Enum(
            "BluetoothScanningMode", "PASSIVE ACTIVE"
        ),
        BluetoothChange=object,
        BluetoothServiceInfoBleak=object,
    )
    stubs = {
        "bleak": _module(
            "bleak",
            BleakClient=type("BleakClient", (), {}),
            BleakError=_BleakError,
        ),
        "homeassistant": _module("homeassistant"),
        "homeassistant.components": _module("homeassistant.components"),
        "homeassistant.components.bluetooth": bluetooth,
        "homeassistant.core": _module(
            "homeassistant.core",
            CALLBACK_TYPE=object,
            HomeAssistant=object,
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
            CoordinatorEntity=object,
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
        KETTLE_TEMPERATURE_MODELS=frozenset({"H7170", "H7171", "H7173"}),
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
family = importlib.import_module(f"{PKG_NAME}.sensor_family_protocol")
passive_mod = importlib.import_module(f"{PKG_NAME}.passive_sensor_coordinator")
helper_mod = importlib.import_module(f"{PKG_NAME}.lan_govee_helper")
plug = importlib.import_module(f"{PKG_NAME}.plug_protocol")
coord_mod = importlib.import_module(f"{PKG_NAME}.appliance_coordinator")
for _name in _ADDED:
    if not _name.startswith(PKG_NAME):
        sys.modules.pop(_name, None)

GoveeHelper = helper_mod.GoveeHelper
Coordinator = coord_mod.GoveeApplianceCoordinator
TOKEN = bytes.fromhex("a1b2c3d4e5f60708")
EPOCH_BE = bytes.fromhex("6553f100")


def _frame(pro, cmd, payload=b""):
    return plug.build_frame(pro, cmd, payload)


def _reply(cmd, valid_bytes):
    """20-byte read reply carrying 17 valid bytes at [2:19]."""
    assert len(valid_bytes) == 17
    return _frame(0xAA, cmd, valid_bytes)


class BoundaryRegistryTests(unittest.TestCase):
    def test_all_source_only_features_registered_and_refused(self):
        expected = {
            ("H5107", "status_warning"),
            ("H5109", "pool"),
            ("H5310", "pool"),
            ("H5127", "presence_extras"),
            ("H5129", "motion"),
            # H5089 night_light_colour left in batch 5: steady RGB wired.
            # Sensor/gateway gaps (2026-12-13): no live local path.
            ("H5054", "water_leak"), ("H5058", "water_leak"),
            ("H5059", "water_leak"), ("H5830", "water_leak"),
            ("H5040", "gateway"), ("H5041", "gateway"),
            # H5042/H5043/H5044 left the boundary registry in batch 2:
            # live gateway entry (see gateway_protocol.GATEWAY_MODELS).
            ("R5044", "gateway"),
            ("H5151", "gateway"),
            ("H5192", "meat_probe"), ("H5194", "meat_probe"),
            # H5610 left the boundary registry in investigation
            # batch 1: exact beta/APK advertisement layout wired.
            # H5196/H5199 stay registered but live (wired set below).
            ("H5023", "contact_motion"), ("H5024", "contact_motion"),
            ("H5026", "contact_motion"), ("B5023", "contact_motion"),
            ("H5210", "climate"),
            ("H5901", "water_timer"),  # registered 0.6.7; valve not operated

        }
        # H5196/H5199 boundaries remain registered as provenance but
        # are live now (local BLE wired, investigation batch 2).
        wired = {("H5196", "meat_probe"), ("H5199", "meat_probe")}
        self.assertEqual(set(family.SOURCE_ONLY_BOUNDARIES), expected | wired)
        for model, feature in wired:
            self.assertTrue(
                family.source_only_boundary(model, feature).live_acquisition)
            family.require_live_acquisition(model, feature)  # no raise
        for model, feature in expected:
            boundary = family.source_only_boundary(model, feature)
            self.assertFalse(boundary.live_acquisition)
            self.assertTrue(boundary.evidenced)
            self.assertTrue(boundary.missing)
            self.assertTrue(boundary.capture_needed)
            with self.assertRaises(family.SourceOnlyAcquisitionError) as ctx:
                family.require_live_acquisition(model, feature)
            message = str(ctx.exception)
            self.assertIn("Missing:", message)
            self.assertIn("Capture that would settle it:", message)

    def test_gateway_info_request_exact_frames(self):
        # AA 04 [sno] + zero pad + XOR (Compose4ReadH5107/H5109/H5310).
        self.assertEqual(
            family.build_gateway_subdevice_info_request(1).hex(),
            "aa0401" + "00" * 16 + "af",
        )
        self.assertEqual(
            family.build_gateway_subdevice_info_request(0).hex(),
            "aa0400" + "00" * 16 + "ae",
        )
        with self.assertRaises(ValueError):
            family.build_gateway_subdevice_info_request(256)
        with self.assertRaises(ValueError):
            family.build_gateway_subdevice_info_request(True)

    def test_gateway_warning_request_kinds_and_refusals(self):
        self.assertEqual(
            family.build_gateway_warning_request(
                "H5107", 1, "temperature").hex(),
            "aa080103" + "00" * 15 + "a0",
        )
        self.assertEqual(
            family.build_gateway_warning_request(
                "H5107", 1, "humidity")[3], 4)
        self.assertEqual(
            family.build_gateway_warning_request(
                "H5109", 2, "temperature").hex(),
            "aa080200" + "00" * 15 + "a0",
        )
        for model, kind in (("H5310", "temperature"),
                            ("H5109", "humidity"),
                            ("H5127", "temperature")):
            with self.assertRaises(family.SourceOnlyAcquisitionError):
                family.build_gateway_warning_request(model, 1, kind)

    def test_gateway_reply_extraction_feeds_existing_parsers(self):
        # H5107 status frame as gateway reply valid bytes.
        status = (
            bytes((1, 0xF1, 0x80 | 90))
            + bytes.fromhex("03499a")  # 21.5 C / 45.0 %RH packed
            + EPOCH_BE + bytes((0, 0))
            + struct.pack("<b", -55)
            + bytes((0, 0, 0)) + bytes((0,))
        )
        self.assertEqual(len(status), 17)
        valid = family.extract_gateway_reply_valid_bytes(
            _reply(0x04, status), command=0x04)
        parsed = family.parse_h5107_status_frame(valid)
        self.assertEqual(parsed.sno, 1)
        self.assertEqual(parsed.temperature_c, 21.5)
        self.assertEqual(parsed.signal, -55)

        # Pool frame likewise.
        pool = (
            bytes((1, 1, 0, 90, 0x12, 0x34))
            + struct.pack("<b", -60) + EPOCH_BE
            + struct.pack("<hh", 2550, 50) + bytes((1, 0))
        )
        valid = family.extract_gateway_reply_valid_bytes(
            _reply(0x04, pool), command=0x04)
        device = family.parse_pool_subdevice_frame(valid)
        self.assertEqual((device.model, device.temperature_c),
                         ("H5109", 25.5))

        # Warning reply: first 7 valid bytes are the range frame.
        warning = bytes((1, 3, 1)) + struct.pack(">hh", 500, 3000)
        valid = family.extract_gateway_reply_valid_bytes(
            _reply(0x08, warning.ljust(17, b"\x00")), command=0x08)
        parsed = family.parse_warning_range("H5107", valid[:7], sno=1)
        self.assertEqual(
            (parsed.kind, parsed.minimum_raw, parsed.maximum_raw,
             parsed.enabled),
            ("temperature", 500, 3000, True),
        )

    def test_gateway_reply_extraction_rejects_bad_frames(self):
        good = _reply(0x04, bytes(17))
        self.assertIsNotNone(
            family.extract_gateway_reply_valid_bytes(good, command=0x04))
        self.assertIsNone(
            family.extract_gateway_reply_valid_bytes(good, command=0x08))
        bad_checksum = good[:-1] + bytes((good[-1] ^ 0xFF,))
        self.assertIsNone(family.extract_gateway_reply_valid_bytes(
            bad_checksum, command=0x04))
        self.assertIsNone(family.extract_gateway_reply_valid_bytes(
            _frame(0x33, 0x04, bytes(17)), command=0x04))
        self.assertIsNone(family.extract_gateway_reply_valid_bytes(
            good[:19], command=0x04))

    def test_passive_coordinator_boundary_and_ingest(self):
        coordinator = passive_mod.GoveePassiveSensorCoordinator(
            None, "AA:BB:CC:DD:EE:FF", "H5109")
        boundary = coordinator.source_only_boundary
        self.assertEqual((boundary.model, boundary.feature),
                         ("H5109", "pool"))
        with self.assertRaises(family.SourceOnlyAcquisitionError):
            coordinator.request_live_acquisition()
        # Exact-frame ingest still works (future gateway caller).
        pool = (
            bytes((1, 1, 0, 90, 0x12, 0x34))
            + struct.pack("<b", -60) + EPOCH_BE
            + struct.pack("<hh", 2550, 50) + bytes((1, 0))
        )
        self.assertTrue(coordinator.ingest_pool_frame(pool))
        self.assertEqual(
            coordinator.data.pool[1].temperature_c, 25.5)


API_RESPONSE = {
    "data": {"categories": [{
        "categoryName": "Nature",
        "scenes": [
            {"sceneName": "Forest", "sceneId": 1, "lightEffects": [
                {"sceneCode": 212,
                 "scenceParam": base64.b64encode(b"\x01\x02\x03").decode()}]},
            {"sceneName": "Plain", "sceneId": 2, "lightEffects": [
                {"sceneCode": 8, "scenceParam": ""}]},
        ],
    }]},
}


def _write_cache(config_dir, model="H6199", data=None, raw=None):
    store = pathlib.Path(config_dir) / ".storage" / "govee_connect"
    store.mkdir(parents=True, exist_ok=True)
    path = store / f"{model}.json"
    path.write_text(raw if raw is not None else json.dumps(data))
    return path


def _no_network():
    return mock.patch.object(
        helper_mod.requests, "get",
        side_effect=AssertionError("network used"))


class SceneCatalogueTests(unittest.TestCase):
    def test_no_cache_offline_is_empty_not_download(self):
        with tempfile.TemporaryDirectory() as config_dir, _no_network():
            scenes, effect_map, effect_list = (
                GoveeHelper.build_model_effect_list("H6199", config_dir))
            self.assertEqual((scenes, effect_map, effect_list), ([], {}, []))
            state = GoveeHelper.scene_catalogue_state("H6199", config_dir)
            self.assertFalse(state.cached)
            self.assertFalse(state.scenes_available)

    def test_cached_offline_works(self):
        with tempfile.TemporaryDirectory() as config_dir:
            _write_cache(config_dir, data=API_RESPONSE)
            with _no_network():
                _scenes, _map, effect_list = (
                    GoveeHelper.build_model_effect_list("H6199", config_dir))
            self.assertEqual(
                effect_list, ["Nature - Forest", "Nature - Plain"])
            state = GoveeHelper.scene_catalogue_state("H6199", config_dir)
            self.assertTrue(state.cached)
            self.assertEqual(state.selectable_count, 2)

    def test_corrupt_or_unrecognised_cache_is_graceful(self):
        for raw in ("{not json", json.dumps({"nope": 1}),
                    json.dumps({"data": {"categories": "x"}})):
            with tempfile.TemporaryDirectory() as config_dir:
                _write_cache(config_dir, raw=raw)
                with _no_network():
                    scenes, _map, effect_list = (
                        GoveeHelper.build_model_effect_list(
                            "H6199", config_dir))
                self.assertEqual((scenes, effect_list), ([], []))

    def _fake_response(self, payload=API_RESPONSE, status_ok=True):
        response = mock.Mock()
        response.text = json.dumps(payload)
        response.json.return_value = payload
        if status_ok:
            response.raise_for_status.return_value = None
        else:
            response.raise_for_status.side_effect = (
                helper_mod.requests.HTTPError("503"))
        return response

    def test_explicit_refresh_downloads_then_cache_works_offline(self):
        with tempfile.TemporaryDirectory() as config_dir:
            with mock.patch.object(
                    helper_mod.requests, "get",
                    return_value=self._fake_response()) as get:
                scenes = GoveeHelper.refresh_model_scenes(
                    "H6199", config_dir)
            get.assert_called_once()
            self.assertIn("app2.govee.com", get.call_args[0][0])
            self.assertEqual(len(scenes), 2)
            with _no_network():
                _s, _m, effect_list = GoveeHelper.build_model_effect_list(
                    "H6199", config_dir)
            self.assertEqual(
                effect_list, ["Nature - Forest", "Nature - Plain"])

    def test_refresh_failure_leaves_existing_cache(self):
        with tempfile.TemporaryDirectory() as config_dir:
            path = _write_cache(config_dir, data=API_RESPONSE)
            before = path.read_text()
            with mock.patch.object(
                    helper_mod.requests, "get",
                    side_effect=helper_mod.requests.ConnectionError("off")):
                with self.assertRaises(
                        helper_mod.requests.ConnectionError):
                    GoveeHelper.refresh_model_scenes("H6199", config_dir)
                # build with refresh=True falls back to cache instead.
                _s, _m, effect_list = GoveeHelper.build_model_effect_list(
                    "H6199", config_dir, refresh=True)
            self.assertEqual(path.read_text(), before)
            self.assertEqual(
                effect_list, ["Nature - Forest", "Nature - Plain"])

    def test_refresh_malformed_body_does_not_poison_cache(self):
        with tempfile.TemporaryDirectory() as config_dir:
            path = _write_cache(config_dir, data=API_RESPONSE)
            before = path.read_text()
            with mock.patch.object(
                    helper_mod.requests, "get",
                    return_value=self._fake_response({"data": {}})):
                with self.assertRaises(ValueError):
                    GoveeHelper.refresh_model_scenes("H6199", config_dir)
            self.assertEqual(path.read_text(), before)

    def test_allow_download_is_explicit_opt_in(self):
        with tempfile.TemporaryDirectory() as config_dir:
            with mock.patch.object(
                    helper_mod.requests, "get",
                    return_value=self._fake_response()) as get:
                scenes = GoveeHelper.load_model_scenes(
                    "H6199", config_dir, allow_download=True)
            get.assert_called_once()
            self.assertEqual(len(scenes), 2)

    def test_model_path_traversal_refused(self):
        with tempfile.TemporaryDirectory() as config_dir, _no_network():
            with self.assertRaises(ValueError):
                GoveeHelper.load_model_scenes("../H6199", config_dir)


class FakeIssueRegistry:
    """Records Repairs issue create/delete calls."""

    class IssueSeverity(enum.Enum):
        WARNING = "warning"
        ERROR = "error"

    def __init__(self):
        self.created = {}
        self.deleted = []

    def async_create_issue(self, hass, domain, issue_id, **kwargs):
        self.created[issue_id] = (domain, kwargs)

    def async_delete_issue(self, hass, domain, issue_id):
        self.deleted.append(issue_id)
        self.created.pop(issue_id, None)


class FakeServices:
    def get_characteristic(self, uuid):
        return object()


class FakeClient:
    def __init__(self, coordinator=None, responder=None):
        self.is_connected = True
        self.writes = []
        self._coordinator = coordinator
        self._responder = responder
        self.services = FakeServices()

    async def write_gatt_char(self, uuid, data, response=False):
        self.writes.append(bytes(data))
        if self._responder is not None:
            for reply in self._responder(bytes(data)) or ():
                self._coordinator._notify(0, bytearray(reply))

    async def start_notify(self, uuid, callback):
        pass

    async def disconnect(self):
        self.is_connected = False

    def commands(self):
        return [(frame[0], frame[1]) for frame in self.writes]


def _token_reply():
    return _frame(0xAA, 0xB1, b"\x01" + TOKEN)


def _auth_ack(success=True):
    return _frame(0x33, 0xB2, b"\x00" if success else b"\x01")


def _switch_ack(success=True):
    return _frame(0x33, 0x01, b"\x00" if success else b"\x01")


def _switch_state(on):
    return _frame(0xAA, 0x01, b"\x01" if on else b"\x00")


class PlugRepairAndSwitchTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.registry = FakeIssueRegistry()
        self._saved = {
            name: sys.modules.get(name)
            for name in (
                "homeassistant", "homeassistant.helpers",
                "homeassistant.helpers.issue_registry",
            )
        }
        helpers = _module("homeassistant.helpers")
        helpers.issue_registry = self.registry
        sys.modules["homeassistant"] = _module("homeassistant")
        sys.modules["homeassistant.helpers"] = helpers
        sys.modules["homeassistant.helpers.issue_registry"] = self.registry
        self._auth_timeout = coord_mod.PLUG_AUTH_TIMEOUT
        self._switch_timeout = coord_mod.PLUG_SWITCH_TIMEOUT
        coord_mod.PLUG_AUTH_TIMEOUT = 0.2
        coord_mod.PLUG_SWITCH_TIMEOUT = 0.2

    def tearDown(self):
        coord_mod.PLUG_AUTH_TIMEOUT = self._auth_timeout
        coord_mod.PLUG_SWITCH_TIMEOUT = self._switch_timeout
        for name, module in self._saved.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module

    def make(self, responder, *, token=TOKEN, model="H5086"):
        coordinator = Coordinator(object(), "AA:BB:CC:DD:EE:FF", model)
        client = FakeClient(coordinator, responder)
        coordinator._client = client
        if token is not None:
            coordinator.plug_session.secret_token = token
        return coordinator, client

    def happy(self, *, switch_replies=(), state=True):
        def responder(frame):
            if frame[:2] == b"\xaa\xb1":
                return [_token_reply()]
            if frame[:2] == b"\x33\xb2":
                return [_auth_ack(True)]
            if frame[:2] == b"\x33\x01":
                return list(switch_replies)
            if frame[:2] == b"\xaa\x01":
                return [_switch_state(state)]
            return []
        return responder

    async def test_missing_token_raises_repair_issue_then_clears(self):
        coordinator, _client = self.make(self.happy(), token=None)
        issue_id = coordinator.plug_repair_issue_id
        self.assertIn(issue_id, self.registry.created)
        _domain, kwargs = self.registry.created[issue_id]
        self.assertEqual(kwargs["translation_key"], "plug_pairing_required")
        self.assertEqual(kwargs["translation_placeholders"]["model"], "H5086")
        self.assertNotIn(TOKEN.hex(), json.dumps(kwargs, default=str))
        await coordinator.async_set_power(True)
        self.assertNotIn(issue_id, self.registry.created)
        self.assertIn(issue_id, self.registry.deleted)

    async def test_token_refusal_raises_repair_issue(self):
        def responder(frame):
            if frame[:2] == b"\xaa\xb1":
                return [_frame(0xAA, 0xB1, b"\x00" + TOKEN)]
            return []

        coordinator, client = self.make(responder, token=None)
        with self.assertRaises(coord_mod.PlugAuthenticationError):
            await coordinator.async_set_power(True)
        self.assertEqual(client.commands(), [(0xAA, 0xB1)])
        issue_id = coordinator.plug_repair_issue_id
        _domain, kwargs = self.registry.created[issue_id]
        self.assertIn("refused", kwargs["translation_placeholders"]["reason"])

    async def test_rejected_credential_raises_repair_issue_no_switch(self):
        def responder(frame):
            if frame[:2] == b"\x33\xb2":
                return [_auth_ack(False)]
            return []

        coordinator, client = self.make(responder)
        with self.assertRaises(coord_mod.PlugAuthenticationError):
            await coordinator.async_set_power(True)
        self.assertEqual(client.commands(), [(0x33, 0xB2)])
        issue_id = coordinator.plug_repair_issue_id
        _domain, kwargs = self.registry.created[issue_id]
        self.assertIn("rejected", kwargs["translation_placeholders"]["reason"])

    async def test_switch_confirmed_by_ack(self):
        coordinator, client = self.make(
            self.happy(switch_replies=[_switch_ack(True)], state=True))
        await coordinator.async_set_power(True)
        self.assertEqual(
            client.commands(),
            [(0x33, 0xB2), (0x33, 0x01), (0xAA, 0x01)],
        )
        self.assertEqual(coordinator.plug_switch_outcome, "confirmed_ack")
        self.assertIs(coordinator.is_on, True)
        self.assertEqual(
            coordinator.snapshot()["plug_switch_outcome"], "confirmed_ack")

    async def test_switch_confirmed_by_readback_without_ack(self):
        coordinator, _client = self.make(self.happy(state=False))
        await coordinator.async_set_power(False)
        self.assertEqual(
            coordinator.plug_switch_outcome, "confirmed_readback")
        self.assertIs(coordinator.is_on, False)

    async def test_switch_negative_ack_rejected_state_kept(self):
        coordinator, _client = self.make(
            self.happy(switch_replies=[_switch_ack(False)], state=False))
        coordinator.plug_session.switch_states = (False,)
        coordinator.is_on = False
        with self.assertRaises(coord_mod.PlugSwitchError):
            await coordinator.async_set_power(True)
        self.assertEqual(coordinator.plug_switch_outcome, "rejected")
        self.assertEqual(coordinator.plug_session.switch_states, (False,))
        self.assertIs(coordinator.is_on, False)

    async def test_switch_timeout_uncertain_state_unknown(self):
        def responder(frame):
            if frame[:2] == b"\x33\xb2":
                return [_auth_ack(True)]
            return []

        coordinator, _client = self.make(responder)
        coordinator.plug_session.switch_states = (False,)
        coordinator.is_on = False
        with self.assertRaises(coord_mod.PlugSwitchError):
            await coordinator.async_set_power(True)
        self.assertEqual(coordinator.plug_switch_outcome, "uncertain")
        self.assertIsNone(coordinator.plug_session.switch_states)
        self.assertIsNone(coordinator.is_on)

    async def test_switch_readback_mismatch_publishes_truth(self):
        # Device answers but shows the opposite state and never acks:
        # published state is the readback, not the request.
        coordinator, _client = self.make(self.happy(state=True))
        await coordinator.async_set_power(False)
        self.assertEqual(
            coordinator.plug_switch_outcome, "readback_mismatch")
        self.assertIs(coordinator.is_on, True)

    async def test_switch_disconnect_uncertain(self):
        coordinator, client = self.make(
            lambda frame: [_auth_ack(True)]
            if frame[:2] == b"\x33\xb2" else [])
        task = asyncio.create_task(coordinator.async_set_power(True))
        await asyncio.sleep(0.05)
        coordinator._disconnected_callback(client)
        with self.assertRaises(coord_mod.PlugSwitchError):
            await task
        self.assertEqual(coordinator.plug_switch_outcome, "uncertain")
        self.assertIsNone(coordinator.is_on)


if __name__ == "__main__":
    unittest.main()
