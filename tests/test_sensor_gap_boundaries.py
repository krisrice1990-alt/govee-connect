"""Sensor/gateway gap registry + refusal wiring (2026-12-13).

Every gap model must be boundary-registered with evidenced/missing/
capture text, discovery must refuse no-entry models explicitly, and
the cloud lane must not create a leak entity from the dead
bodyAppearedEvent stub -- while still creating generic property
sensors for Wi-Fi models that report known capabilities.
"""

import importlib.util
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


family = _load("sensor_family_protocol")
cloud = _load("cloud_api")

GAP_MODELS = {
    "H5054", "H5058", "H5059", "H5830",  # leak
    "H5040", "H5041", "R5044", "H5151",  # gateways still blocked
    # H5042/H5043/H5044 left the gap set in batch 2: they have a live
    # gateway entry (gateway_coordinator.py, manual address + model).
    # meat: H5610 wired batch 1, H5196/H5199 local BLE batch 2
    "H5192", "H5194",
    "H5023", "H5024", "H5026", "B5023",  # contact/motion
    "H5210",
    "H5901",  # water timer (boundary registered 0.6.7; valve not operated)
}
FEATURE_ONLY = {"H5107", "H5109", "H5310", "H5127", "H5129"}


class GapRegistryTests(unittest.TestCase):
    def test_every_gap_model_registered_with_blocker_evidence(self):
        for model in GAP_MODELS | FEATURE_ONLY:
            boundaries = family.gap_boundaries_for_model(model)
            self.assertTrue(boundaries, model)
            for boundary in boundaries:
                self.assertFalse(boundary.live_acquisition)
                self.assertTrue(boundary.evidenced, model)
                self.assertTrue(boundary.missing, model)
                self.assertTrue(boundary.capture_needed, model)
                with self.assertRaises(family.SourceOnlyAcquisitionError):
                    family.require_live_acquisition(model, boundary.feature)

    def test_no_entry_set_is_exactly_the_gap_models(self):
        self.assertEqual(family.SENSOR_GAP_MODELS, GAP_MODELS)

    def test_discovery_name_guard(self):
        for model in GAP_MODELS:
            self.assertEqual(
                family.sensor_gap_model_from_ble_name(f"Govee_{model}_ABCD"),
                model,
            )
        # Live gateway models are not gap-refused any more, but their
        # advertised name is still unproven, so no name-based matcher
        # claims them either: manual address + model is the only route.
        for model in ("H5042", "H5043", "H5044"):
            self.assertIsNone(
                family.sensor_gap_model_from_ble_name(f"Govee_{model}_ABCD"))
        # Live/ingest models and look-alikes are not refused.
        for name in ("Govee_H5107_ABCD", "H5109_ABCD", "GVH5127_ABCD",
                     "Govee_H5129_ABCD", "Govee_H5055_ABCD", "H50540",
                     "XH5054", "", None):
            self.assertIsNone(family.sensor_gap_model_from_ble_name(name), name)

    def test_config_flow_wires_the_guard_before_model_matching(self):
        text = (PKG / "config_flow.py").read_text()
        guard = text.index("sensor_gap_model_from_ble_name(name)")
        matching = text.index("model_from_ble_name(name")
        self.assertLess(guard, matching)


def _device(sku, caps):
    return cloud.CloudDevice(
        sku=sku, device="AA:BB", name=sku, device_type="devices.types.sensor",
        capabilities=[
            cloud.Capability(f"devices.capabilities.{suffix}", instance, {})
            for suffix, instance in caps
        ],
    )


class CloudGapTests(unittest.TestCase):
    def test_leak_body_appeared_event_is_dead_stub_no_entity(self):
        for sku in ("H5054", "H5058", "H5059", "H5830"):
            specs = cloud.entity_specs(
                _device(sku, [("event", "bodyAppearedEvent"),
                              ("property", "sensorTemperature")])
            )
            instances = {spec.instance for spec in specs}
            self.assertNotIn("bodyAppearedEvent", instances, sku)
            self.assertIn("sensorTemperature", instances, sku)

    def test_presence_body_appeared_event_still_live(self):
        specs = cloud.entity_specs(
            _device("H5127", [("event", "bodyAppearedEvent")])
        )
        self.assertEqual([spec.instance for spec in specs], ["bodyAppearedEvent"])

    def test_wifi_meat_property_capabilities_get_generic_sensors(self):
        # Conditional path only: entities exist iff the device reports
        # known property grammar (no dump in evidence, no SKU claim).
        for sku in ("H5196", "H5199", "H5610"):
            specs = cloud.entity_specs(
                _device(sku, [("property", "sensorTemperature"),
                              ("property", "sensorHumidity")])
            )
            self.assertEqual(
                {(spec.platform, spec.instance) for spec in specs},
                {("sensor", "sensorTemperature"), ("sensor", "sensorHumidity")},
            )
            self.assertEqual(cloud.entity_specs(_device(sku, [])), [])


if __name__ == "__main__":
    unittest.main()
