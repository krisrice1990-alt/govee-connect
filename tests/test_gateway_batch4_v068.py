"""Batch 4 gateway leftovers (2026-12-13).

Re-check of H5040/H5041/R5044/H5151, byte-3 / single-packet pair-info
form, H5054 SDR, mediated leaves H5107/H5109/H5310/H5058/H5059/H5830
after the framing/stale fixes, fan oscillation + H5127 setters, and
the H5901 fail-safe checklist.  New behaviour pinned here: an info
reply whose type byte does not match the enumerated leaf is a failed
read (never another type's fields under that sno), a leak leaf whose
type is outside its gateway family's traced parser stays
uninterpreted, duplicate-sno enumerations are refused, warning
replies must match the requested sno+kind, and unsolicited leak
reports must match the gateway family's traced types.
"""

from __future__ import annotations

import asyncio
import importlib
import unittest

try:
    from tests import test_gateway_acquisition_v068 as gwtest
except ImportError:  # discover -s tests puts tests/ on sys.path
    import test_gateway_acquisition_v068 as gwtest  # type: ignore[no-redef]

apk = gwtest.apk
family = gwtest.family
gw = gwtest.gw
gw_coord = gwtest.gw_coord
blocked = importlib.import_module(f"{gwtest.PKG_NAME}.gateway_blocked")
ports = importlib.import_module(f"{gwtest.PKG_NAME}.community_ports_protocol")
_frame = gwtest._frame


def _valid(sno: int, dtype: int, rest: bytes = b"") -> bytes:
    body = bytes([sno, dtype]) + rest
    return body + bytes(17 - len(body))


class DispatchIdentityTests(unittest.TestCase):
    def test_reply_type_mismatch_is_failed_read(self):
        # Enumerated H5109 (type 1), reply carries H5310 type 8:
        # must not publish an H5310 pool reading under the H5109 sno.
        h5310 = bytearray(gwtest.h5109_pool_valid())
        h5310[1] = 8
        with self.assertRaises(gw.GatewayReadError):
            gw.dispatch_gateway_info_reply(
                _frame(0xAA, 0x04, bytes(h5310)),
                gateway_model="H5042", device_type=1)
        # Enumerated type-12 H5058 (moisture unknown), reply type 13
        # with contact bits set: must not become a wet/dry reading.
        with self.assertRaises(gw.GatewayReadError):
            gw.dispatch_gateway_info_reply(
                _frame(0xAA, 0x04, gwtest.h5058_short_valid()),
                gateway_model="H5043", device_type=12)
        # H5107 / H5901 / unknown types: same type-echo rule.
        for dtype, valid in (
            (241, _valid(1, 1)),
            (5, _valid(5, 13)),
            (99, _valid(9, 98)),
        ):
            with self.assertRaises(gw.GatewayReadError):
                gw.dispatch_gateway_info_reply(
                    _frame(0xAA, 0x04, valid),
                    gateway_model="H5044", device_type=dtype)

    def test_leak_type_outside_gateway_family_uninterpreted(self):
        # H5059 type 2 enumerated on an H5043 (h5043 parser covers
        # H5058 types 12/13 only): uninterpreted, never H5058-layout
        # fields labelled H5059.  Mirror case on H5044.
        result = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, gwtest.h5059_sub_leak_valid()),
            gateway_model="H5043", device_type=2)
        self.assertEqual(result.kind, "uninterpreted")
        self.assertIsNone(result.leak)
        self.assertIn("no traced leak-report family",
                      result.uninterpreted_reason or "")
        result = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, gwtest.h5058_short_valid()),
            gateway_model="H5044", device_type=13)
        self.assertEqual(result.kind, "uninterpreted")
        self.assertIsNone(result.leak)
        # Traced combinations still parse (H5830 type 4 on H5044).
        h5830 = bytearray(gwtest.h5059_sub_leak_valid())
        h5830[1] = 4
        result = gw.dispatch_gateway_info_reply(
            _frame(0xAA, 0x04, bytes(h5830)),
            gateway_model="H5044", device_type=4)
        self.assertEqual(result.kind, "leak")
        self.assertEqual(result.sku, "H5830")

    def test_duplicate_sno_enumeration_refused(self):
        def record(sno, dtype):
            return bytes([sno, dtype, 0x12, 0x34]) + bytes(range(16))

        valid = bytes([2]) + record(3, 13) + record(3, 12)
        collector = gw.GatewayPairInfoCollector()
        for frame in gwtest.pair_info_frames(valid):
            collector.feed(frame)
        self.assertTrue(collector.complete)
        with self.assertRaises(gw.GatewayEnumerationError):
            collector.records()


class CoordinatorIdentityTests(unittest.TestCase):
    def _coord(self, model="H5043"):
        coord = object.__new__(gw_coord.GoveeGatewayCoordinator)
        coord.model = model
        coord.address = gwtest.GATEWAY_ADDRESS
        coord._trackers = {}
        coord._leaks = {}
        coord._sub_devices = []
        coord._uninterpreted = {}
        coord._unreadable = set()
        coord._leaf_identities = {}
        coord.data = None
        coord._listeners = []
        return coord

    def test_warning_reply_must_match_requested_sno_and_kind(self):
        coord = self._coord()
        record = apk.GatewaySubDeviceRecord(
            1, 241, "H5107", "1.2", "3.4", "id1")
        coord._sub_devices = [record]
        tracker = gw.gateway_family_tracker("H5107")
        coord._trackers["H5107"] = tracker
        # Seed a temperature warning, then answer the temperature
        # read with a humidity reply for sno 1 and a temperature
        # reply for sno 9: neither may publish, and the stale
        # temperature range must drop rather than keep publishing.
        tracker.update_warning_range(
            gwtest._warning_valid(1, 3, 200, 300)[:7], now=0.0)
        self.assertIn((1, "temperature"), tracker.state.warnings)
        replies = [
            _frame(0xAA, 0x08, gwtest._warning_valid(1, 4, 400, 600)),
            _frame(0xAA, 0x08, gwtest._warning_valid(9, 3, 100, 900)),
        ]

        async def fake_request(frame, *, command):
            return replies.pop(0)

        coord._request = fake_request
        asyncio.run(coord._read_warnings(record))
        self.assertEqual(tracker.state.warnings, {})

    def test_unsolicited_leak_family_type_mismatch_dropped(self):
        coord = self._coord("H5043")
        # Type-2 leaf enumerated on H5043; EE 34 report parses under
        # the h5043 layout but type 2 is not an h5043 leak type.
        coord._sub_devices = [apk.GatewaySubDeviceRecord(
            4, 2, "H5059", "1.2", "3.4", "id4")]
        frame = apk.build_frame(
            0xEE, 0x34, gwtest.h5059_sub_leak_valid()[:13])
        coord._handle_unsolicited_leak(frame)
        self.assertEqual(coord._leaks, {})
        # Traced combination still publishes.
        coord._sub_devices = [apk.GatewaySubDeviceRecord(
            3, 13, "H5058", "1.2", "3.4", "id3")]
        coord._handle_unsolicited_leak(
            apk.build_frame(0xEE, 0x34, gwtest.h5058_short_valid()))
        self.assertIn(3, coord._leaks)


class BlockedRecordBatch4Tests(unittest.TestCase):
    def test_byte3_and_single_packet_record(self):
        aspect = blocked.GATEWAY_UNPROVEN_ASPECTS["ac_continuation_framing"]
        self.assertIn(">= 13 sub-devices", aspect.capture_needed)
        self.assertIn("total-length high byte", aspect.missing)
        self.assertIn("structurally impossible", aspect.missing)
        self.assertIn("21 bytes for count >= 1", aspect.missing)
        # Nonzero byte 3 and packet_count < 2 stay refused.
        frames = gwtest.pair_info_frames(gwtest.pair_info_valid())
        bad = bytearray(frames[0])
        bad[3] = 1
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(gwtest._xor_frame(bad))
        bad = bytearray(frames[0])
        bad[2] = 1
        with self.assertRaises(gw.GatewayEnumerationError):
            gw.GatewayPairInfoCollector().feed(gwtest._xor_frame(bad))

    def test_blocked_gateways_rechecked_against_uncle_queue(self):
        for model in ("H5040", "H5041", "R5044"):
            record = blocked.GATEWAY_BLOCKED_RECORDS[model]
            self.assertIn("5b22814", record.unblocker, model)
            self.assertFalse(gw.is_gateway_model(model))
            self.assertIsNotNone(blocked.gateway_entry_refusal(model))
        # H5151 gateway-info wired (investigation batch 4);
        # sub-device route record remains.
        self.assertTrue(gw.is_gateway_model("H5151"))
        self.assertIsNone(blocked.gateway_entry_refusal("H5151"))
        h5054 = blocked.GATEWAY_BLOCKED_RECORDS["H5054"]
        self.assertIn("NO_DEDICATED_LOCAL_REGISTRY", h5054.unblocker)
        self.assertIn("no SDR capture was performed", h5054.unblocker)

    def test_h5127_setters_and_fan_oscillation_wired_experimental(self):
        boundary = family.source_only_boundary("H5127", "presence_extras")
        self.assertIsNotNone(boundary)
        assert boundary is not None
        self.assertFalse(boundary.live_acquisition)
        self.assertIn("wired experimental", boundary.evidenced)
        self.assertIn("hardware proof", boundary.missing)
        self.assertIn("33 16", ports.FAN_OSCILLATION_WIRING_REFUSAL)
        self.assertIn("hardware encrypted-session test",
                      ports.FAN_OSCILLATION_WIRING_REFUSAL)

    def test_h5901_checklist_only_never_operated(self):
        self.assertTrue(all(
            item.status == (
                "traced" if item.item == "gateway-reply-mapping"
                else "unproven"
            )
            for item in blocked.H5901_FAIL_SAFE_PROOF))
        self.assertEqual(len(blocked.H5901_FAIL_SAFE_PROOF), 6)
        with self.assertRaises(blocked.H5901ValveRefused):
            blocked.refuse_h5901_valve_write()


if __name__ == "__main__":
    unittest.main()
