"""Diagnostics redaction audit tests (offline, no Home Assistant).

diagnostics.py imports Home Assistant, so REDACT_KEYS is read from its AST
and HA's async_redact_data semantics (recursive, key-name match) are
replicated here against payloads shaped like the real entry/coordinator
dicts built in diagnostics.py for cloud, LAN and BLE entries.
"""

import ast
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIAG = ROOT / "custom_components" / "govee_connect" / "diagnostics.py"


def redact_keys() -> set[str]:
    tree = ast.parse(DIAG.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "REDACT_KEYS":
            return {elt.value for elt in node.value.elts}
    raise AssertionError("REDACT_KEYS not found")


def async_redact_data(data, keys):
    """Mirror homeassistant.components.diagnostics.async_redact_data."""
    if isinstance(data, dict):
        return {
            k: "**REDACTED**" if k in keys else async_redact_data(v, keys)
            for k, v in data.items()
        }
    if isinstance(data, list):
        return [async_redact_data(v, keys) for v in data]
    return data


SECRETS = [
    "SECRET-API-KEY",
    "192.168.1.50",
    "AA:BB:CC:DD:EE:FF",
    "entry-uuid-1234",
    "Kitchen strip",
    "deadbeefmarker",
]


def payloads():
    cloud = {
        "entry": {
            "entry_id": "entry-uuid-1234",
            "unique_id": "govee_cloud",
            "data": {"transport": "cloud", "api_key": "SECRET-API-KEY"},
            "options": {"cloud_fallback": False},
        },
        "coordinator": {
            "transport": "Cloud — Govee Developer API",
            "devices": [{"sku": "H6008", "name": "Kitchen strip", "online": True}],
            "skipped_local_duplicates": [
                {"device": "AA:BB:CC:DD:EE:FF", "sku": "H6008", "name": "Kitchen strip"}
            ],
        },
    }
    lan = {
        "entry": {
            "entry_id": "entry-uuid-1234",
            "unique_id": "AABBCCDDEEFF",
            "data": {
                "lan_ip": "192.168.1.50",
                "lan_device_id": "AA:BB:CC:DD:EE:FF",
                "lan_sku": "H6008",
            },
            "options": {},
        },
        "coordinator": {"transport": "Local — LAN (Wi-Fi)", "model": "H6008"},
    }
    ble = {
        "entry": {
            "entry_id": "entry-uuid-1234",
            "unique_id": "AA:BB:CC:DD:EE:FF",
            "data": {"model": "H6008"},
            "options": {},
        },
        "coordinator": {
            "address": "AA:BB:CC:DD:EE:FF",
            "model": "H6008",
            "encryption": {"active": True, "marker_hex": "deadbeefmarker"},
        },
        "active_effect_state": {"config_entry_id": "entry-uuid-1234", "mode": "scene"},
        "effect_deployment_diagnostics": {
            "events": [{"config_entry_id": "entry-uuid-1234", "token": "SECRET-API-KEY"}]
        },
    }
    return {"cloud": cloud, "lan": lan, "ble": ble}


class DiagnosticsRedactionTests(unittest.TestCase):
    def test_no_secret_survives_redaction(self):
        keys = redact_keys()
        for label, payload in payloads().items():
            redacted = {k: async_redact_data(v, keys) for k, v in payload.items()}
            blob = json.dumps(redacted)
            for secret in SECRETS:
                self.assertNotIn(secret, blob, f"{label} leaked {secret!r}")
            self.assertNotIn("AABBCCDDEEFF", blob, f"{label} leaked unique_id")

    def test_non_secret_fields_survive(self):
        keys = redact_keys()
        redacted = async_redact_data(payloads()["lan"], keys)
        self.assertEqual(redacted["entry"]["data"]["lan_sku"], "H6008")
        self.assertEqual(redacted["coordinator"]["model"], "H6008")

    def test_every_diagnostics_section_is_redacted_in_source(self):
        src = DIAG.read_text()
        for section in (
            '"entry": _redacted_entry(entry)',
            '"coordinator": async_redact_data(',
            '"active_effect_state": async_redact_data(',
            '"effect_deployment_diagnostics": async_redact_data(',
        ):
            self.assertIn(section, src)


if __name__ == "__main__":
    unittest.main()
