"""Reviewer probe regressions (2026-12-13 uncle folder, v0.6.6 probes).

Three reproduced defects, fixed in 0.6.8:
1. H5058 report-add offline battery was zeroed; smali preserves the
   low-7-bit battery field whether online or offline.
2. H7161 custom voice_volume=0 sent wire volume 80 (falsy-or default)
   while optimistic state recorded 0.
3. LAN _send_raw dereferenced controller._transports directly; a
   controller without that private API (version drift) raised
   AttributeError into bind/liveness instead of definitely-not-sent
   (real-HA lifecycle L2 defect).
"""

import ast
import asyncio
import importlib.util
import pathlib
import sys
import types
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


apk = _load("apk_trace_protocol")
family = _load("appliance_family_protocol")


class LeakOfflineBatteryTests(unittest.TestCase):
    def test_offline_battery_field_preserved(self):
        valid = bytearray(17)
        valid[9] = 13
        valid[10] = 50  # offline flag clear, battery field 50
        valid[12] = 2
        reading = apk.parse_h5058_report_add_valid_bytes(bytes(valid))
        self.assertFalse(reading.online)
        self.assertEqual(reading.battery_percent, 50)

    def test_online_battery_field_preserved(self):
        valid = bytearray(17)
        valid[9] = 13
        valid[10] = 0x80 | 50
        reading = apk.parse_h5058_report_add_valid_bytes(bytes(valid))
        self.assertTrue(reading.online)
        self.assertEqual(reading.battery_percent, 50)


class VoiceZeroTests(unittest.TestCase):
    def _run_custom(self, **kwargs):
        tree = ast.parse((PKG / "appliance_coordinator.py").read_text())
        method = next(
            n for n in ast.walk(tree)
            if isinstance(n, ast.AsyncFunctionDef)
            and n.name == "async_set_h7161_custom")
        method.decorator_list = []
        scope = dict(vars(family))
        scope["AppliancePreSendError"] = ValueError
        exec(compile(ast.Module(body=[method], type_ignores=[]),
                     "<production-method>", "exec"), scope)
        sent = []

        async def write(frame, **kw):
            sent.append(frame)
            kw["optimistic"]()

        fake = SimpleNamespace(
            model="H7161", _require=lambda feature: None,
            h7161_custom={"voice": family.CustomScheduleState(
                on=True, minutes=15, voice_code=1, voice_volume=0,
                level=1)},
            _async_write_family=write)
        asyncio.run(scope["async_set_h7161_custom"](fake, "voice", **kwargs))
        return fake, sent

    def test_voice_volume_zero_sent_as_zero(self):
        fake, sent = self._run_custom(voice_volume=0)
        self.assertEqual(sent[0][6], 0)  # wire volume byte
        self.assertEqual(fake.h7161_custom["voice"].voice_volume, 0)

    def test_voice_code_zero_not_defaulted(self):
        fake, sent = self._run_custom(voice_code=0, voice_volume=30)
        self.assertEqual(sent[0][5], 0)  # wire voice code byte
        self.assertEqual(sent[0][6], 30)
        self.assertEqual(fake.h7161_custom["voice"].voice_code, 0)


class LanControllerCompatTests(unittest.TestCase):
    """V066-R1: govee-local-api 3.3.1 has _endpoints, no _transports."""

    @classmethod
    def setUpClass(cls):
        cls.compat = _load("lan_controller_compat")

    def test_331_shaped_controller_sends(self):
        sent = []

        class Controller331:
            def __init__(self):
                self._endpoints = [object()]

            @property
            def protocols(self):
                return [object()]

            def _send_message(self, message, device):
                sent.append((message, device))

        controller = Controller331()
        self.assertFalse(hasattr(controller, "_transports"))
        self.assertTrue(self.compat.controller_ready(controller))
        self.assertTrue(
            self.compat.send_raw_message(controller, "msg", "dev"))
        self.assertEqual(sent, [("msg", "dev")])

    def test_331_not_started_is_not_ready_not_crash(self):
        class Controller331:
            _endpoints = []

            @property
            def protocols(self):
                return []

            def _send_message(self, message, device):  # pragma: no cover
                raise AssertionError("must not send")

        self.assertFalse(self.compat.controller_ready(Controller331()))
        self.assertFalse(
            self.compat.send_raw_message(Controller331(), "m", "d"))

    def test_legacy_shaped_controller_sends(self):
        sent = []
        controller = SimpleNamespace(
            _transports=[object()],
            _send_message=lambda m, d: sent.append((m, d)))
        self.assertTrue(self.compat.send_raw_message(controller, "m", "d"))
        self.assertEqual(sent, [("m", "d")])

    def test_missing_controller_and_missing_send_route(self):
        self.assertFalse(self.compat.controller_ready(None))
        self.assertFalse(self.compat.send_raw_message(None, "m", "d"))
        no_send = SimpleNamespace(protocols=[object()])
        self.assertFalse(self.compat.send_raw_message(no_send, "m", "d"))

    def test_coordinator_uses_adapter_not_private_attr(self):
        source = (PKG / "lan_coordinator.py").read_text()
        self.assertIn("send_raw_message(self.controller, message, device)",
                      source)
        self.assertNotIn("controller._transports", source)
        self.assertNotIn("controller._send_message", source)


if __name__ == "__main__":
    unittest.main()
