"""Batch B b8061b6: gateway/RF, H5129 motion, probe acquisition.

Offline only.  Implemented: review B4 repair (weak legacy H5129
exchange removed, helpers routed through the strict settings
session, dead switch/select factory branches merged) and unified
blocked records for the RF leaves/H5026.  Everything else in scope
stays blocked on one named artifact; no frame/layout invented.
"""

import ast
import enum
import importlib
import importlib.util
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gc_batchb_b8061b6"


def _mod(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module
    return module


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


routes = _load("blocked_routes")
gateway_blocked = _load("gateway_blocked")
sensor_family = _load("sensor_family_protocol")
sensor_protocol = _load("sensor_protocol")

# --- HA stubs for the passive coordinator (as in batch D tests) ---
for _name in ("homeassistant", "homeassistant.components",
              "homeassistant.helpers"):
    _mod(_name).__path__ = []
_mod("homeassistant.core", CALLBACK_TYPE=object, HomeAssistant=object,
     callback=lambda fn: fn)
_mod("homeassistant.components.bluetooth",
     async_register_callback=lambda *a, **k: (lambda: None),
     async_last_service_info=lambda *a, **k: None,
     BluetoothCallbackMatcher=lambda **k: k,
     BluetoothScanningMode=enum.Enum("BluetoothScanningMode", "PASSIVE ACTIVE"),
     BluetoothChange=object, BluetoothServiceInfoBleak=object)


class _DeviceInfo(dict):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


_mod("homeassistant.helpers.device_registry", DeviceInfo=_DeviceInfo)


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

    def async_update_listeners(self):
        for cb in list(self._listeners):
            cb()


_mod("homeassistant.helpers.update_coordinator",
     DataUpdateCoordinator=_DataUpdateCoordinator)

_pkg = _mod(PKG_NAME)
_pkg.__path__ = [str(PKG)]
_FAKE_CLIENT = {"client": None}
_POLICY = {"calls": []}


async def _establish(hass, address, disconnected_callback=None, model=None):
    return _FAKE_CLIENT["client"]


_mod(f"{PKG_NAME}.ble_connection", async_establish_ble_connection=_establish)
_mod(f"{PKG_NAME}.unified_routing",
     enforce_not_cloud_only=lambda *a, **k: _POLICY["calls"].append(k))
_mod(f"{PKG_NAME}.routing", DeviceIdentity=lambda **k: k)
_mod(f"{PKG_NAME}.const", DOMAIN="govee_connect")

apk = importlib.import_module(f"{PKG_NAME}.apk_trace_protocol")
passive_mod = importlib.import_module(f"{PKG_NAME}.passive_sensor_coordinator")


class FakeH5129Client:
    def __init__(self, *, corrupt=False, answer=True):
        self.is_connected = True
        self.writes = []
        self.corrupt = corrupt
        self.answer = answer
        self.light = False
        self.distance = 1
        self._notify = None
        outer = self

        class _Services:
            def get_characteristic(self, uuid):
                return object()

        self.services = _Services()

    async def start_notify(self, uuid, callback):
        self._notify = callback

    async def disconnect(self):
        self.is_connected = False

    async def write_gatt_char(self, uuid, data, response=False):
        data = bytes(data)
        self.writes.append(data)
        pro, cmd, payload = data[0], data[1], data[2:19]
        if pro == 0x33:
            if cmd == 0x03:
                self.light = payload[0] == 1
            elif cmd == 0x01:
                self.distance = payload[3]
            return
        if not self.answer or self._notify is None:
            return
        if cmd == 0x03:
            reply = apk.build_frame(0xAA, cmd, bytes([1 if self.light else 0]))
        elif cmd == 0x01:
            reply = apk.build_frame(0xAA, cmd, bytes(
                [apk.H5129_DISTANCE_THRESHOLDS[self.distance],
                 1, 0, self.distance]))
        else:
            return
        if self.corrupt:  # bad XOR: strict session must ignore it
            reply = reply[:19] + bytes([reply[19] ^ 0xFF])
        self._notify(0, bytearray(reply))


def make_h5129(client):
    coordinator = passive_mod.GoveePassiveSensorCoordinator(
        object(), "AA:BB:CC:DD:EE:FF", "H5129")
    coordinator.SETTINGS_REPLY_TIMEOUT = 0.05
    _FAKE_CLIENT["client"] = client
    _POLICY["calls"] = []
    return coordinator


SCOPE = ("H5040", "H5041", "R5044", "H5151", "H5054", "H5023",
         "H5024", "H5026", "H5129", "H5196", "H5199", "H5210", "H5610")


class H5129StrictRoutingTests(unittest.IsolatedAsyncioTestCase):
    def test_weak_exchange_and_duplicate_setter_gone(self):
        text = (PKG / "passive_sensor_coordinator.py").read_text()
        self.assertNotIn("_h5129_exchange", text)
        self.assertNotIn("_apply_h5129_replies", text)
        tree = ast.parse(text)
        names = [node.name for node in ast.walk(tree)
                 if isinstance(node, ast.AsyncFunctionDef)]
        self.assertEqual(names.count("async_set_h5129_distance_level"), 1)
        self.assertEqual(names.count("async_set_h5129_light_sensor"), 1)

    async def test_public_helpers_use_strict_session_and_sync(self):
        client = FakeH5129Client()
        coordinator = make_h5129(client)
        settings = await coordinator.async_read_h5129_motion_settings()
        self.assertEqual((settings.light_sensor_on, settings.distance_level),
                         (False, 1))
        # Exact read frames only, policy boundary consulted.
        self.assertEqual([w[:2].hex() for w in client.writes],
                         ["aa03", "aa01"])
        self.assertTrue(_POLICY["calls"])
        settings = await coordinator.async_set_h5129_light_sensor(True)
        self.assertTrue(settings.light_sensor_on)
        self.assertTrue(client.light)
        # Read-first + write + readback in the strict setter.
        self.assertEqual([w[:2].hex() for w in client.writes[-3:]],
                         ["aa03", "3303", "aa03"])
        self.assertEqual(
            await coordinator.async_set_h5129_distance_level(2), 2)
        self.assertEqual(coordinator.motion_settings.distance_level, 2)
        self.assertEqual(coordinator.settings_state["distance_level"], 2)

    async def test_bad_xor_reply_ignored_no_write(self):
        client = FakeH5129Client(corrupt=True)
        coordinator = make_h5129(client)
        with self.assertRaises(TimeoutError):
            await coordinator.async_set_h5129_light_sensor(True)
        # Only the read-first frame; the write never reached the device.
        self.assertEqual([w[0] for w in client.writes], [0xAA])
        self.assertFalse(client.light)
        self.assertIsNone(coordinator.motion_settings.light_sensor_on)

    def test_factory_dead_branches_merged(self):
        for filename in ("switch.py", "select.py"):
            text = (PKG / filename).read_text()
            self.assertEqual(
                text.count("isinstance(entry.runtime_data, "
                           "GoveePassiveSensorCoordinator)"), 1, filename)
        switch = (PKG / "switch.py").read_text()
        # H5127 strict switch reachable; H5129 preserved entity kept.
        self.assertIn("sensor_setting_switch_entities", switch)
        self.assertIn("_motion_light_sensor", switch)
        select = (PKG / "select.py").read_text()
        self.assertIn("_motion_distance_level", select)
        self.assertIn('"experimental": True', switch)
        self.assertIn('"experimental": True', select)


class BlockedScopeTests(unittest.TestCase):
    def test_every_scope_model_recorded_not_completed(self):
        for model in SCOPE:
            with self.subTest(model=model):
                record = routes.BLOCKED_ROUTE_RECORDS[model]
                # H5610 completed batch 1; H5196/H5199 batch 2.
                self.assertEqual(
                    record.completed,
                    model in ("H5610", "H5196", "H5199"), model)
                self.assertTrue(record.next_unblocker.strip())
                self.assertTrue(record.missing_capture.strip())

    def test_rf_leaf_records_single_artifact(self):
        for model in ("H5023", "H5024", "H5026", "H5054"):
            record = routes.BLOCKED_ROUTE_RECORDS[model]
            self.assertEqual(record.sources_checked,
                             routes.SOURCES_CHECKED_BATCHB_B8061B6, model)
        self.assertIn("needBle=false",
                      routes.BLOCKED_ROUTE_RECORDS["H5023"].evidenced)
        self.assertIn("433 MHz",
                      routes.BLOCKED_ROUTE_RECORDS["H5054"].evidenced)
        self.assertIn("leak state unknown",
                      routes.BLOCKED_ROUTE_RECORDS["H5054"].evidenced)
        h5026 = routes.BLOCKED_ROUTE_RECORDS["H5026"]
        self.assertIn("Wi-Fi", h5026.evidenced)
        self.assertIn("not an", h5026.evidenced)
        boundary = sensor_family.source_only_boundary("H5026", "contact_motion")
        self.assertIn("Wi-Fi camera", boundary.evidenced)
        with self.assertRaises(sensor_family.SourceOnlyAcquisitionError):
            sensor_family.require_live_acquisition("H5026", "contact_motion")

    def test_gateway_four_still_refused_no_alias(self):
        for model in ("H5040", "H5041", "R5044"):
            self.assertIsNotNone(gateway_blocked.gateway_entry_refusal(model))
            boundary = sensor_family.source_only_boundary(model, "gateway")
            self.assertFalse(boundary.live_acquisition)
        # H5151 gateway-info entry wired; sub-device boundary remains.
        self.assertIsNone(gateway_blocked.gateway_entry_refusal("H5151"))
        boundary = sensor_family.source_only_boundary("H5151", "gateway")
        self.assertFalse(boundary.live_acquisition)
        self.assertIn("NOT protocol evidence",
                      routes.BLOCKED_ROUTE_RECORDS["R5044"].evidenced)

    def test_probe_models_no_parser_invented(self):
        for model in ("H5196", "H5199", "H5210"):
            self.assertNotIn(model, sensor_protocol.PASSIVE_SENSOR_MODELS)
        # H5610 parser is exact-evidence wired (batch 1), not invented.
        self.assertIn("H5610", sensor_protocol.PASSIVE_SENSOR_MODELS)
        self.assertTrue(routes.BLOCKED_ROUTE_RECORDS["H5610"].completed)
        self.assertIn("none for the advertisement route",
                      routes.BLOCKED_ROUTE_RECORDS["H5610"].missing_serializer)
        self.assertIn("hardware acceptance",
                      routes.BLOCKED_ROUTE_RECORDS["H5196"].next_unblocker)
        self.assertEqual(routes.BLOCKED_ROUTE_RECORDS["H5210"].next_unblocker,
                         "that capture")

    def test_h5129_motion_still_not_claimed(self):
        record = routes.BLOCKED_ROUTE_RECORDS["H5129"]
        self.assertIn("no motion coverage is claimed", record.next_unblocker)
        self.assertIn("unverified diagnostic", record.evidenced)
        self.assertIn("B4", record.evidenced)


if __name__ == "__main__":
    unittest.main()
