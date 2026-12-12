"""R4/R7 integration boundaries (source-level; HA modules not importable offline)."""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def func_source(path, name):
    tree = ast.parse((PKG / path).read_text())
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return ast.get_source_segment((PKG / path).read_text(), node)
    raise AssertionError(f"{name} not found in {path}")


class CloudOnlyBoundaryTests(unittest.TestCase):
    def test_ble_send_command_enforces(self):
        self.assertIn("_enforce_not_cloud_only", func_source("coordinator.py", "send_command"))

    def test_ble_effect_sequence_enforces(self):
        self.assertIn("_enforce_not_cloud_only", func_source("coordinator.py", "async_write_effect_sequence"))

    def test_lan_paced_enforces(self):
        self.assertIn("enforce_not_cloud_only", func_source("lan_coordinator.py", "_paced"))

    def test_appliance_writes_enforce(self):
        self.assertIn("_enforce_not_cloud_only", func_source("appliance_coordinator.py", "_async_write_family"))
        self.assertIn("_enforce_not_cloud_only", func_source("appliance_coordinator.py", "async_set_power"))


class PreSendMarkerTests(unittest.TestCase):
    def test_plug_auth_is_pre_send(self):
        src = (PKG / "appliance_coordinator.py").read_text()
        self.assertIn("class PlugAuthenticationError(PreSendError)", src)

    def test_insufficient_evidence_is_pre_send(self):
        for name in ("appliance_family_protocol.py", "community_family_protocol.py"):
            src = (PKG / name).read_text()
            self.assertIn("class InsufficientEvidenceError(ValueError):", src)
            self.assertIn("pre_send = True", src)


if __name__ == "__main__":
    unittest.main()
