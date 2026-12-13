"""Batch C: gateway + valve family (H5040/H5041/R5044/H5151/H5054/H5901).

Covers what batch C shipped and what it deliberately did not:

* H5901 gateway status: diagnostic uninterpreted status only
  (sno/type echo + raw hex, valve state unknown) from dispatch.
* Guarded experimental direct-BLE valve controller: explicit
  opt-in, unknown-state/duration refusals before any frame,
  exact traced frames, readback envelope verification, timeout
  fail-safe close, never default-on.  No gateway routing: the
  gateway coordinator refuses valve operation (no sno-addressed
  gateway valve-write frame is traced).
* H5040/H5054 cloud push: traced H5054Msg shape parsed verbatim
  with leak state unknown; no push transport exists, no entity.
* H5041/R5044/H5151: still blocked, no alias, no invented frame
  (BleConstants values appear nowhere in local evidence).

Offline only; no hardware claim.  Fake transports record frames;
no real valve is operated.
"""

from __future__ import annotations

import asyncio
import importlib
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"

# Isolated package stub: importing the gateway-acquisition test
# module here would reload its HA stubs early and break class
# identity for later discover-order tests.
import sys
import types

_pkg = types.ModuleType("gcbatchc")
_pkg.__path__ = [str(PKG)]
sys.modules.setdefault("gcbatchc", _pkg)
apk = importlib.import_module("gcbatchc.apk_trace_protocol")
gw = importlib.import_module("gcbatchc.gateway_protocol")
blocked = importlib.import_module("gcbatchc.gateway_blocked")
valve_mod = importlib.import_module("gcbatchc.h5901_valve")
routes = importlib.import_module("gcbatchc.blocked_routes")


def run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()
        asyncio.set_event_loop(None)


def aa04(sno=5, device_type=5):
    valid = bytearray(17)
    valid[0] = sno
    valid[1] = device_type
    valid[2] = 0x11
    return apk.build_frame(0xAA, 0x04, bytes(valid))


class H5901DiagnosticStatusTests(unittest.TestCase):
    def test_dispatch_publishes_echo_only(self):
        frame = aa04()
        result = gw.dispatch_gateway_info_reply(
            frame, gateway_model="H5044", device_type=5)
        # valid[2]=0x11: offline/unknown, never closed.
        self.assertEqual(result.kind, "h5901_status")
        status = result.h5901_status
        self.assertIsNotNone(status)
        self.assertEqual((status.sno, status.device_type), (5, 5))
        self.assertEqual(status.raw_valid_hex, frame[2:19].hex())
        self.assertEqual(status.interpretation, "gateway_status")
        self.assertFalse(status.online)
        self.assertIsNone(status.valve_state)

    def test_parse_rejects_wrong_type_and_length(self):
        valid = bytearray(17)
        valid[0], valid[1] = 5, 2
        with self.assertRaises(gw.GatewayReadError):
            gw.parse_h5901_gateway_status(bytes(valid))
        with self.assertRaises(ValueError):
            gw.parse_h5901_gateway_status(b"\x05\x05")

    def test_sensor_entity_is_diagnostic_and_unknown(self):
        text = (PKG / "sensor.py").read_text()
        self.assertIn("GoveeGatewayH5901Sensor", text)
        self.assertIn("Status (uninterpreted, experimental)", text)
        self.assertIn('"valve_state": "unknown"', text)

    def test_coordinator_refuses_gateway_valve_routing(self):
        # Traced SNO wrapper now wired, but default-refuse/opt-in
        # only; the coordinator never names the direct builder.
        text = (PKG / "gateway_coordinator.py").read_text()
        self.assertIn("async_h5901_valve", text)
        self.assertIn("opted_in: bool = False", text)
        self.assertIn("Convert2GWController", text)
        self.assertNotIn("build_h5901_valve_frame", text)


class GuardedValveTests(unittest.TestCase):
    def _controller(self, *, opted_in=True, reply=None, clock=None):
        sent = []

        async def send(frame):
            sent.append(frame)

        async def read_status(frame):
            sent.append(frame)
            if reply is None:
                return apk.build_frame(0xAA, 1, bytes([0]))
            return reply

        kwargs = {"opted_in": opted_in}
        if clock is not None:
            kwargs["clock"] = clock
        return valve_mod.GuardedH5901Valve(send, read_status, **kwargs), sent

    def test_default_refuses_everything_no_frame_sent(self):
        valve, sent = self._controller(opted_in=False)
        valve.record_status_contact()
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            run(valve.async_open(60))
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            run(valve.async_close())
        self.assertEqual(sent, [])

    def test_open_refused_without_fresh_status(self):
        valve, sent = self._controller()
        with self.assertRaises(valve_mod.H5901ValveRefusedError) as ctx:
            run(valve.async_open(60))
        self.assertIn("unknown", str(ctx.exception))
        self.assertEqual(sent, [])

    def test_open_refused_stale_status_and_bad_duration(self):
        now = [1000.0]
        valve, sent = self._controller(clock=lambda: now[0])
        valve.record_status_contact()
        now[0] += valve_mod.STATUS_FRESHNESS_SECONDS + 1
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            run(valve.async_open(60))
        valve.record_status_contact()
        # 30/59/90: sub-minute or non-whole-minute durations are
        # refused, never rounded (wire unit is device minutes).
        for bad in (0, -1, 30, 59, 90,
                    valve_mod.MAX_OPEN_SECONDS + 60, True, 1.5):
            with self.assertRaises(valve_mod.H5901ValveRefusedError):
                run(valve.async_open(bad))
        self.assertEqual(sent, [])

    def test_open_exact_frame_and_readback(self):
        valve, sent = self._controller()
        valve.record_status_contact()
        result = run(valve.async_open(120))
        # 120 s facing = 2 device minutes on the wire, never 120.
        self.assertEqual(sent[0], apk.build_h5901_valve_frame(
            True, duration_minutes=2))
        self.assertEqual(sent[0][:5], bytes([0x33, 1, 1, 2, 0]))
        self.assertEqual(result.duration_seconds, 120)
        self.assertEqual(result.duration_minutes, 2)
        # Readback is the traced water-status read.
        self.assertEqual(sent[1], apk.build_h5901_read_frame("water_status"))
        self.assertTrue(result.readback_received)
        self.assertIsNone(result.valve_state)
        self.assertTrue(result.experimental)

    def test_second_open_refused_until_close(self):
        valve, sent = self._controller()
        valve.record_status_contact()
        run(valve.async_open(600))
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            run(valve.async_open(60))
        run(valve.async_close())
        self.assertIn(apk.build_h5901_valve_frame(False), sent)
        valve.record_status_contact()
        run(valve.async_open(60))  # allowed after confirmed close

    def test_invalid_readback_sends_fail_safe_close(self):
        valve, sent = self._controller(reply=b"\xaa\x01short")
        valve.record_status_contact()
        with self.assertRaises(valve_mod.H5901ValveError) as ctx:
            run(valve.async_open(60))
        self.assertIn("fail-safe", str(ctx.exception))
        self.assertEqual(sent[-1], apk.build_h5901_valve_frame(False))

    def test_close_always_attempted_when_opted_in(self):
        valve, sent = self._controller()
        # No status contact: close is the safe direction.
        result = run(valve.async_close())
        self.assertEqual(sent[0][:5], bytes([0x33, 1, 0, 0, 0]))
        self.assertIsNone(result.valve_state)


class CloudPushTests(unittest.TestCase):
    def test_h5054_push_preserved_leak_unknown(self):
        push = blocked.parse_h5054_cloud_push({
            "device": "AA:BB", "sku": "H5054",
            "message": "whatever", "warnTime": 123,
        })
        self.assertEqual((push.device, push.sku), ("AA:BB", "H5054"))
        self.assertEqual(push.message, "whatever")
        self.assertEqual(push.warn_time, 123)
        self.assertIsNone(push.leak_state)

    def test_h5054_push_refuses_guessed_shapes(self):
        for bad in (None, [], {}, {"device": "x", "sku": "H5054"},
                    {"device": "x", "sku": "H5058", "message": 1,
                     "warnTime": 2},
                    {"device": "x", "sku": "H5054", "message": 1,
                     "warnTime": 2, "leak": True}):
            with self.assertRaises(ValueError):
                blocked.parse_h5054_cloud_push(bad)


class StillBlockedTests(unittest.TestCase):
    def test_gateway_four_still_blocked_no_alias(self):
        for model in ("H5040", "H5041", "R5044"):
            self.assertFalse(gw.is_gateway_model(model), model)
            self.assertIsNotNone(blocked.gateway_entry_refusal(model))
            record = routes.BLOCKED_ROUTE_RECORDS[model]
            self.assertFalse(record.completed, model)
        # H5151 gateway-info entry wired; sub-device route remains.
        self.assertTrue(gw.is_gateway_model("H5151"))
        self.assertIsNone(blocked.gateway_entry_refusal("H5151"))
        self.assertFalse(routes.BLOCKED_ROUTE_RECORDS["H5151"].completed)
        self.assertIn("NOT protocol evidence",
                      blocked.GATEWAY_BLOCKED_RECORDS["R5044"].evidenced)
        self.assertIn("sub-device",
                      blocked.GATEWAY_BLOCKED_RECORDS["H5151"].unblocker)

    def test_h5901_record_honest_after_batchc(self):
        record = routes.BLOCKED_ROUTE_RECORDS["H5901"]
        self.assertFalse(record.completed)
        self.assertIn("H5901Utils.D", record.evidenced)
        self.assertIn("default-refuse", record.evidenced)
        self.assertIn("hardware", record.next_unblocker)
        for item in blocked.H5901_FAIL_SAFE_PROOF:
            expected = (
                "traced" if item.item == "gateway-reply-mapping"
                else "unproven"
            )
            self.assertEqual(item.status, expected, item.item)


if __name__ == "__main__":
    unittest.main()
