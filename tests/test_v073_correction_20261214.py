"""v0.7.3 correction fold-in 2026-12-14 (local, unreleased).

Uncle v0.7.2 review bundle, verified in supplied Java:
brightness interceptor (Support4StringLightV2) pact branching
for H613 family + H615A-D and the other interceptor-eligible
profiled SKUs, goodsType-13/11 conditional branches where
identity is decidable, Telink hardware validation, and the
RSSI monotonic-clock + timer-callback fixes.  No hardware
claim: Felicia's H613E pact (10,1) percent branch is source
evidence, not a physical test.
"""

from __future__ import annotations

import importlib
import pathlib
import time
import types
import unittest
from unittest import mock

try:
    from tests import test_effect_clear_production_path as _eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as _eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")

ROOT = pathlib.Path(__file__).resolve().parents[1]


def wire(profile, model):
    out = []
    for p in (1, 50, 100):
        packet = adapter.build_brightness(p, model, profile=profile)
        if profile.outbound_transform is not None:
            packet = profile.outbound_transform(packet)
        out.append(packet[2])
    return out


class InterceptorBranchTests(unittest.TestCase):
    def test_h613e_pact_branches(self):
        # Felicia tuple (10,1): percent. Sentinel: legacy 6-254.
        # Ordinary pact: 20-254. Unknown: static legacy guess.
        self.assertEqual(
            wire(const.device_profile("H613E", 10, 1), "H613E"),
            [1, 50, 100])
        self.assertEqual(
            wire(const.device_profile("H613E", 10, 2), "H613E"),
            [1, 50, 100])
        self.assertEqual(
            wire(const.device_profile("H613E", 65535, 255), "H613E"),
            [6, 128, 254])
        self.assertEqual(
            wire(const.device_profile("H613E", 1, 1), "H613E"),
            [20, 136, 254])
        self.assertEqual(
            wire(const.device_profile("H613E", None, None), "H613E"),
            [6, 128, 254])
        self.assertIsNone(
            const.device_profile("H613E", 10, 1).brightness_wire_range)
        self.assertTrue(
            const.MODEL_PROFILES["H613E"].profile_pact_dependent)

    def test_h613e_kelvin_companion_all_branches(self):
        # Kelvin static frame must keep curve companion on the
        # percent branch too (only brightness byte changes).
        for pact in ((10, 1), (1, 1), (65535, 255), (None, None)):
            profile = const.device_profile("H613E", *pact)
            packet = bytes([0x33, 0x05, 0x0D, 0xFF, 0xFF, 0xFF,
                            0x13, 0x88] + [0] * 11 + [0])
            out = profile.outbound_transform(packet)
            self.assertNotEqual(out[8:11], b"\x00\x00\x00", pact)

    def test_h615_pact_branches(self):
        for model in ("H615A", "H615B", "H615C", "H615D"):
            self.assertEqual(
                wire(const.device_profile(model, 2, 1), model),
                [1, 50, 100], model)
            self.assertEqual(
                wire(const.device_profile(model, 65535, 255), model),
                [6, 128, 254], model)
            self.assertEqual(
                wire(const.device_profile(model, 1, 1), model),
                [20, 136, 254], model)

    def test_other_interceptor_skus(self):
        cases = [
            # goods1: (2,1) percent; legacy-list else 6-254
            ("H6141", (2, 1), [1, 50, 100]),
            ("H6141", (1, 1), [6, 128, 254]),
            ("H6154", (2, 1), [1, 50, 100]),
            # goods1 non-legacy-list: else 20-254
            ("H6121", (2, 1), [1, 50, 100]),
            ("H6121", (1, 1), [20, 136, 254]),
            # goods108 H615E: (2,1) percent, sentinel 6-254, else 20
            ("H615E", (2, 1), [1, 50, 100]),
            ("H615E", (65535, 255), [6, 128, 254]),
            ("H615E", (1, 1), [20, 136, 254]),
            # goods68/78/2: (10,x) percent, else 20 (H6196 legacy 6)
            ("H616B", (10, 1), [1, 50, 100]),
            ("H616B", (1, 1), [20, 136, 254]),
            ("H6178", (10, 2), [1, 50, 100]),
            ("H6170", (10, 1), [1, 50, 100]),
            ("H6196", (10, 1), [1, 50, 100]),
            ("H6196", (1, 1), [6, 128, 254]),
            ("H6195", (2, 1), [1, 50, 100]),
            ("H6195", (1, 1), [6, 128, 254]),
            # H613C/F goods39 like H613E
            ("H613C", (10, 1), [1, 50, 100]),
            ("H613F", (1, 1), [20, 136, 254]),
        ]
        for model, pact, expected in cases:
            self.assertEqual(
                wire(const.device_profile(model, *pact), model),
                expected, (model, pact))
            self.assertTrue(
                const.MODEL_PROFILES[model].profile_pact_dependent, model)

    def test_unknown_pact_keeps_static(self):
        for model in const._INTERCEPTOR_GOODS_TYPE:
            self.assertIs(
                const.device_profile(model, None, None),
                const.MODEL_PROFILES[model], model)


class ConditionalBranchTests(unittest.TestCase):
    def test_goods13(self):
        for model in ("H6145", "H6146", "H6147", "H6171"):
            # pactType=1 decidable from advertisement alone.
            self.assertEqual(
                wire(const.device_profile(model, 1, 7), model),
                [20, 136, 254], model)
            # Valid non-Telink hw + pactType!=1: percent.
            self.assertEqual(
                wire(const.device_profile(
                    model, 2, 1, hardware="2.01.02"), model),
                [1, 50, 100], model)
            # Valid Telink hw: register even at pactType!=1.
            self.assertEqual(
                wire(const.device_profile(
                    model, 2, 1, hardware="1.04.03"), model),
                [20, 136, 254], model)
            # Undecidable: static fallback unchanged.
            self.assertIs(
                const.device_profile(model, 2, 1),
                const.MODEL_PROFILES[model], model)

    def test_h6184(self):
        self.assertEqual(
            wire(const.device_profile(
                "H6184", 1, 1, hardware="1.04.03"), "H6184"),
            [20, 136, 254])
        self.assertEqual(
            wire(const.device_profile(
                "H6184", 1, 1, hardware="2.01.02"), "H6184"),
            [1, 50, 100])
        self.assertIs(
            const.device_profile("H6184", 1, 1),
            const.MODEL_PROFILES["H6184"])

    def test_telink_validation(self):
        self.assertTrue(const._is_telink_hardware("1.04.03"))
        self.assertFalse(const._is_telink_hardware("2.01.02"))
        for bad in (None, "", "1", "1.04", "1.04.033", "a.bb.ccc",
                    "10.4.03"):
            self.assertIsNone(const._is_telink_hardware(bad), bad)
        # APK parseHardVersion branch semantics for valid digit
        # identities: major "1" is Telink; major "2" is BK_01
        # (non-Telink) only at second part "01", else
        # null/undecidable; major "3" is an FRK type (non-Telink)
        # for every second part (FRK_DEF fallback); other majors
        # are null.  Batch D qualification: the APK's missing
        # digit check is not inherited -- malformed identities are
        # undecidable (tests/test_batchd_v074_20261216.py).
        self.assertTrue(const._is_telink_hardware("1.99.99"))
        self.assertIsNone(const._is_telink_hardware("2.99.99"))
        self.assertIsNone(const._is_telink_hardware("2.02.02"))
        self.assertFalse(const._is_telink_hardware("3.01.02"))
        self.assertFalse(const._is_telink_hardware("3.99.99"))
        self.assertIsNone(const._is_telink_hardware("4.01.02"))
        # Undecidable major-2 hw keeps the named-guess fallback,
        # it does not decide percent for goods13/H6184.
        self.assertIs(
            const.device_profile("H6145", 2, 1, hardware="2.99.99"),
            const.MODEL_PROFILES["H6145"])
        self.assertIs(
            const.device_profile("H6184", 1, 1, hardware="2.99.99"),
            const.MODEL_PROFILES["H6184"])
        # Proven non-Telink FRK hw decides percent.
        self.assertEqual(
            wire(const.device_profile(
                "H6184", 1, 1, hardware="3.99.99"), "H6184"),
            [1, 50, 100])
        # Malformed hw no longer proves Telink for H6182.
        self.assertEqual(
            wire(const.device_profile(
                "H6182", None, None, hardware="1"), "H6182"),
            [1, 50, 100])


class RssiClockTests(unittest.TestCase):
    def _tracker_with(self, seen):
        from gcp064.signal_strength import (
            SignalStrengthTracker, monotonic_age)
        tracker = SignalStrengthTracker()
        now = time.monotonic()
        age = monotonic_age(seen, now)
        if age is not None:
            tracker.ingest(-61, "fishy", now_monotonic=now - age,
                           now_wall=time.time() - age)
        return tracker

    def test_monotonic_timestamp_fresh(self):
        tracker = self._tracker_with(time.monotonic())
        reading = tracker.selected(time.monotonic())
        self.assertIsNotNone(reading)
        self.assertEqual(reading.rssi_dbm, -61)
        self.assertAlmostEqual(reading.received_wall, time.time(), delta=5)

    def test_stale_cached_not_fresh(self):
        tracker = self._tracker_with(time.monotonic() - 1000)
        self.assertIsNone(tracker.selected(time.monotonic()))

    def test_future_and_invalid_timestamps(self):
        tracker = self._tracker_with(time.monotonic() + 60)
        self.assertIsNotNone(tracker.selected(time.monotonic()))
        for bad in (None, 0, -5, "x", float("nan"), float("inf"), True):
            tracker = self._tracker_with(bad)
            self.assertIsNone(tracker.selected(time.monotonic()), bad)

    def test_timer_callback_decorated(self):
        source = (ROOT / "custom_components/govee_connect/sensor.py").read_text()
        self.assertIn("@callback\n        def _on_tick", source)
        self.assertIn("@callback\n        def _on_advertisement", source)
        self.assertIn("from homeassistant.core import HomeAssistant, callback",
                      source)
        self.assertIn("monotonic_age(", source)


if __name__ == "__main__":
    unittest.main()
