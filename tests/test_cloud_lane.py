"""Offline tests for the Govee Connect cloud lane and transport labelling.

No Home Assistant, no network, no real API key: the cloud session is mocked.
Run: python3 -m unittest discover -s tests -v
"""

import asyncio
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


cloud = load("cloud_api")
labels = load("transport_label")

LIGHT = {
    "sku": "H6008",
    "device": "AA:BB:CC:DD:EE:FF",
    "deviceName": "Test light",
    "type": "devices.types.light",
    "capabilities": [
        {"type": "devices.capabilities.on_off", "instance": "powerSwitch", "parameters": {"dataType": "ENUM", "options": [{"name": "on", "value": 1}, {"name": "off", "value": 0}]}},
        {"type": "devices.capabilities.range", "instance": "brightness", "parameters": {"dataType": "INTEGER", "range": {"min": 1, "max": 100, "precision": 1}}},
        {"type": "devices.capabilities.color_setting", "instance": "colorRgb", "parameters": {"dataType": "INTEGER", "range": {"min": 0, "max": 16777215, "precision": 1}}},
        {"type": "devices.capabilities.color_setting", "instance": "colorTemperatureK", "parameters": {"dataType": "INTEGER", "range": {"min": 2000, "max": 9000, "precision": 100}}},
        {"type": "devices.capabilities.dynamic_scene", "instance": "lightScene", "parameters": {"dataType": "ENUM", "options": [{"name": "Sunrise", "value": 1}]}},
    ],
}
APPLIANCE = {
    "sku": "H7130",
    "device": "11:22:33:44:55:66",
    "deviceName": "Test heater",
    "type": "devices.types.heater",
    "capabilities": [
        {"type": "devices.capabilities.on_off", "instance": "powerSwitch", "parameters": {}},
        {"type": "devices.capabilities.range", "instance": "targetTemperature", "parameters": {"range": {"min": 5, "max": 35, "precision": 1}}},
        {"type": "devices.capabilities.mode", "instance": "workMode", "parameters": {"options": [{"name": "Low", "value": 1}, {"name": "High", "value": 2}]}},
        {"type": "devices.capabilities.toggle", "instance": "oscillationToggle", "parameters": {}},
        {"type": "devices.capabilities.property", "instance": "sensorTemperature", "parameters": {}},
        {"type": "devices.capabilities.mystery", "instance": "unknownThing", "parameters": {}},
    ],
}


class FakeResponse:
    def __init__(self, status=200, payload=None, headers=None):
        self.status = status
        self._payload = payload or {}
        self.headers = headers or {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def json(self, content_type=None):
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def request(self, method, url, headers=None, json=None):
        self.calls.append((method, url, headers, json))
        return self.responses.pop(0)


class MappingTests(unittest.TestCase):
    def test_parse_devices(self):
        devices = cloud.parse_devices({"code": 200, "data": [LIGHT, APPLIANCE, {"bad": 1}]})
        self.assertEqual([d.sku for d in devices], ["H6008", "H7130"])
        self.assertTrue(devices[0].is_light)
        self.assertFalse(devices[1].is_light)

    def test_light_consumes_light_capabilities(self):
        device = cloud.parse_devices({"data": [LIGHT]})[0]
        specs = cloud.entity_specs(device)
        self.assertEqual([(s.platform, s.instance) for s in specs], [("light", "powerSwitch")])

    def test_appliance_generic_mapping_and_unknown_skipped(self):
        device = cloud.parse_devices({"data": [APPLIANCE]})[0]
        got = {(s.platform, s.instance) for s in cloud.entity_specs(device)}
        self.assertEqual(
            got,
            {
                ("switch", "powerSwitch"),
                ("number", "targetTemperature"),
                ("select", "workMode"),
                ("switch", "oscillationToggle"),
                ("sensor", "sensorTemperature"),
            },
        )

    def test_range_and_options(self):
        device = cloud.parse_devices({"data": [APPLIANCE]})[0]
        self.assertEqual(device.capability("targetTemperature").range, (5.0, 35.0, 1.0))
        mode = device.capability("workMode")
        self.assertEqual(mode.option_names, ["Low", "High"])
        self.assertEqual(mode.option_value("High"), 2)
        self.assertEqual(mode.option_name_for_value(1), "Low")
        with self.assertRaises(ValueError):
            mode.option_value("Nope")

    def test_parse_state(self):
        values, online = cloud.parse_state(
            {"payload": {"online": True, "capabilities": [
                {"instance": "powerSwitch", "state": {"value": 1}},
                {"instance": "workMode", "state": {"value": {"workMode": 2}}},
            ]}}
        )
        self.assertEqual(values["powerSwitch"], 1)
        self.assertTrue(online)
        self.assertEqual(cloud.state_scalar(values["workMode"]), 2)

    def test_value_conversions(self):
        self.assertEqual(cloud.rgb_int_to_tuple(0xFF8000), (255, 128, 0))
        self.assertEqual(cloud.rgb_tuple_to_int((255, 128, 0)), 0xFF8000)
        self.assertEqual(cloud.brightness_pct_to_ha(100), 255)
        self.assertEqual(cloud.brightness_ha_to_pct(255), 100)
        self.assertIsNone(cloud.rgb_int_to_tuple("red"))


class DedupTests(unittest.TestCase):
    def test_normalize_ids(self):
        self.assertEqual(labels.normalize_device_id("aa:bb-cc"), "AABBCC")

    def test_local_wins_by_default(self):
        local = labels.local_device_ids([{"unique_id": "AA:BB:CC:DD:EE:FF", "data": {}}])
        create, skipped = labels.partition_cloud_devices(
            [{"device": "AABBCCDDEEFF"}, {"device": "112233445566"}],
            local,
            cloud_fallback_enabled=False,
        )
        self.assertEqual([d["device"] for d in create], ["112233445566"])
        self.assertEqual(create[0]["transport"], "cloud")
        self.assertEqual(len(skipped), 1)

    def test_fallback_only_when_enabled_and_labelled(self):
        create, skipped = labels.partition_cloud_devices(
            [{"device": "AA:BB:CC:DD:EE:FF"}],
            {"AABBCCDDEEFF"},
            cloud_fallback_enabled=True,
        )
        self.assertEqual(skipped, [])
        self.assertEqual(create[0]["transport"], "cloud_fallback")
        self.assertIn("Cloud fallback", labels.transport_label("cloud_fallback"))

    def test_transport_labels_plain(self):
        self.assertEqual(labels.transport_label("local_lan"), "Local — LAN (Wi-Fi)")
        self.assertIn("only on/off", labels.UNKNOWN_MODEL_EXPLANATION)


class RateLimitTests(unittest.TestCase):
    def test_poll_interval_budget(self):
        self.assertEqual(cloud.poll_interval_seconds(1), 60)
        self.assertEqual(cloud.poll_interval_seconds(10), 120)
        self.assertLessEqual(cloud.poll_interval_seconds(500), 900)

    def test_backoff(self):
        self.assertEqual(cloud.backoff_seconds(0), 30)
        self.assertEqual(cloud.backoff_seconds(2), 120)
        self.assertEqual(cloud.backoff_seconds(0, retry_after=45), 45)
        self.assertLessEqual(cloud.backoff_seconds(99), 900)

    def test_limiter_spaces_calls(self):
        clock = [100.0]
        sleeps = []

        async def fake_sleep(seconds):
            sleeps.append(seconds)
            clock[0] += seconds

        limiter = cloud.RateLimiter(0.55, clock=lambda: clock[0], sleep=fake_sleep)

        async def run():
            await limiter.acquire("dev")
            await limiter.acquire("dev")
            await limiter.acquire("other")

        asyncio.run(run())
        self.assertEqual(len(sleeps), 1)
        self.assertAlmostEqual(sleeps[0], 0.55)


class ClientTests(unittest.TestCase):
    def test_validate_key_with_mocked_api(self):
        session = FakeSession([FakeResponse(200, {"code": 200, "data": [LIGHT]})])
        devices = asyncio.run(cloud.async_validate_api_key(session, " test-key "))
        self.assertEqual(len(devices), 1)
        method, url, headers, _ = session.calls[0]
        self.assertEqual(method, "GET")
        self.assertTrue(url.endswith("/router/api/v1/user/devices"))
        self.assertEqual(headers["Govee-API-Key"], "test-key")

    def test_bad_key_is_auth_error_without_key_in_message(self):
        session = FakeSession([FakeResponse(401, {})])
        with self.assertRaises(cloud.CloudAuthError) as ctx:
            asyncio.run(cloud.async_validate_api_key(session, "secret-key-value"))
        self.assertNotIn("secret-key-value", str(ctx.exception))

    def test_empty_key_rejected_before_request(self):
        with self.assertRaises(cloud.CloudAuthError):
            asyncio.run(cloud.async_validate_api_key(FakeSession([]), "  "))

    def test_rate_limit_error_carries_retry_after(self):
        session = FakeSession([FakeResponse(429, {}, {"Retry-After": "90"})])
        with self.assertRaises(cloud.CloudRateLimitError) as ctx:
            asyncio.run(cloud.async_validate_api_key(session, "k"))
        self.assertEqual(ctx.exception.retry_after, 90.0)

    def test_control_payload_shape(self):
        session = FakeSession([FakeResponse(200, {"code": 200})])
        device = cloud.parse_devices({"data": [APPLIANCE]})[0]
        client = cloud.GoveeCloudClient(session, "k", limiter=cloud.RateLimiter(0))
        asyncio.run(client.async_control(device, device.capability("powerSwitch"), 1))
        _, url, _, body = session.calls[0]
        self.assertTrue(url.endswith("/device/control"))
        self.assertEqual(body["payload"]["capability"]["instance"], "powerSwitch")
        self.assertEqual(body["payload"]["capability"]["value"], 1)

    def test_redact(self):
        out = cloud.redact({"api_key": "x", "nested": [{"device": "AA"}], "sku": "H6008"})
        self.assertEqual(out["api_key"], "**REDACTED**")
        self.assertEqual(out["nested"][0]["device"], "**REDACTED**")
        self.assertEqual(out["sku"], "H6008")


if __name__ == "__main__":
    unittest.main()
