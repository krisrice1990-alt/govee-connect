"""v0.4.0 integration wiring: H5160/H5161 strip, credential persistence."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
CC = ROOT / "custom_components" / "govee_connect"


class StripWiring(unittest.TestCase):
    def test_strip_models_wired(self):
        const = (CC / "const.py").read_text()
        self.assertIn('"H5160"', const)
        self.assertIn('"H5161"', const)
        manifest_text = (CC / "manifest.json").read_text()
        self.assertIn("*H516*", manifest_text)
        # Version-agnostic: a well-formed manifest version, not a pin
        # to the release that wired these models.
        version = json.loads(manifest_text)["version"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")

    def test_discovery_and_entities(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "plug_protocol", CC / "plug_protocol.py")
        mod = importlib.util.module_from_spec(spec)
        import sys; sys.modules['plug_protocol'] = mod
        spec.loader.exec_module(mod)
        self.assertEqual(
            mod.plug_model_from_advertisement("Govee_H5160_1234"), "H5160")
        self.assertEqual(
            mod.plug_model_from_advertisement("GVH5161"), "H5161")
        self.assertEqual(
            mod.plug_entity_keys("H5160"),
            ("outlet_0", "outlet_1", "outlet_2"))
        # bounded token: H51601 must not match
        self.assertIsNone(mod.plug_model_from_advertisement("H51601"))


class CredentialPersistence(unittest.TestCase):
    def test_persistence_and_redaction_wired(self):
        init = (CC / "__init__.py").read_text()
        self.assertIn("plug_secret_token", init)
        diag = (CC / "diagnostics.py").read_text()
        self.assertIn('"plug_secret_token"', diag)
        coord = (CC / "appliance_coordinator.py").read_text()
        self.assertIn("stored_plug_token", coord)
        self.assertIn("on_plug_token", coord)

    def test_pairing_warning_in_config_flow(self):
        flow = (CC / "config_flow.py").read_text()
        self.assertIn("pairing_note", flow)
        self.assertIn("may lose Bluetooth control", flow)


if __name__ == "__main__":
    unittest.main()
