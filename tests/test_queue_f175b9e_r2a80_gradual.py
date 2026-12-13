"""f175b9e queue: R2A80/R2A81 gradual wiring (2026-12-13).

Evidence: exact omitted row capability "gradual" (goods327
pact_h6099, pacts (1,1)/(2,1), app-traced generated route) plus
traced GradualChangeBleWifiController (command -93 = 0xA3;
write payload [0/1]; read form parseValidBytes valid[0]).
The switch is experimental/hardware-unproven, exact-pact gated
(F3 restricted profile strips it), and verified by AA A3
readback through the existing boolean-control path.  No other
status domain is claimed: power/brightness replies stay
unauthorized for these profiles.  Uneven segment-brightness
groups [[0,1,2],[3,4,5,6],[7,8,9],[10,11,12,13]] are recorded
on the profile; group size 4 remains a read-page approximation.
"""

from __future__ import annotations

import importlib
import unittest
from dataclasses import replace

try:
    from tests import test_effect_clear_production_path as eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
status = importlib.import_module("gcp064.coordinator_status")

GROUPS = ((0, 1, 2), (3, 4, 5, 6), (7, 8, 9), (10, 11, 12, 13))
# 33 A3 <0/1> zero-padded, XOR checksum; AA A3 query likewise.
GRADUAL_ON = bytes.fromhex("33a301" + "00" * 16 + "91")
GRADUAL_OFF = bytes.fromhex("33a300" + "00" * 16 + "90")
GRADUAL_QUERY = bytes.fromhex("aaa300" + "00" * 16 + "09")


def _frame(head: bytes) -> bytes:
    frame = bytearray(20)
    frame[: len(head)] = head
    checksum = 0
    for byte in frame[:-1]:
        checksum ^= byte
    frame[-1] = checksum
    return bytes(frame)


class R2A80GradualTests(unittest.TestCase):
    def test_profile_wiring_and_groups(self):
        for sku in ("R2A80", "R2A81"):
            for pact in ((1, 1), (2, 1)):
                profile = const.device_profile(sku, *pact)
                self.assertEqual(profile.boolean_controls,
                                 frozenset({"gradual"}), sku)
                self.assertEqual(profile.status_grammar, "H617A", sku)
                # Gradual readback only: no status domains claimed.
                self.assertEqual(profile.read_domains, frozenset(), sku)
                self.assertEqual(profile.segment_brightness_groups,
                                 GROUPS, sku)
                self.assertIn("gradual switch wired experimental",
                              profile.support_qualification, sku)
                self.assertIn("hardware-unproven",
                              profile.support_qualification, sku)

    def test_exact_golden_frames_and_gate(self):
        for sku in ("R2A80", "R2A81"):
            profile = const.device_profile(sku, 1, 1)
            self.assertEqual(
                adapter.build_boolean_control(
                    "gradual", True, sku, profile=profile),
                GRADUAL_ON, sku)
            self.assertEqual(
                adapter.build_boolean_control(
                    "gradual", False, sku, profile=profile),
                GRADUAL_OFF, sku)
            self.assertEqual(
                adapter.build_boolean_control_query(
                    "gradual", sku, profile=profile),
                GRADUAL_QUERY, sku)
            for frame in (GRADUAL_ON, GRADUAL_OFF, GRADUAL_QUERY):
                adapter.require_profile_packet(frame, profile)

    def test_readback_parse_and_other_domains_refused(self):
        for sku in ("R2A80", "R2A81"):
            profile = const.device_profile(sku, 2, 1)
            for value in (0, 1):
                result = status.decode_status_frame_result(
                    _frame(bytes((0xAA, 0xA3, value))), sku,
                    profile=profile)
                self.assertIsNotNone(result.parsed, sku)
                self.assertTrue(
                    status.status_is_authorized(result.parsed, profile),
                    sku)
                self.assertEqual(
                    adapter.parse_boolean_control(
                        result.parsed.generated, sku, profile=profile),
                    {"gradual": bool(value)}, sku)
            # No power/brightness status is claimed for these rows.
            for head in (bytes((0xAA, 0x01, 1)),
                         bytes((0xAA, 0x04, 50))):
                result = status.decode_status_frame_result(
                    _frame(head), sku, profile=profile)
                if result.parsed is not None:
                    self.assertFalse(
                        status.status_is_authorized(
                            result.parsed, profile), sku)

    def test_restricted_pact_strips_gradual(self):
        for sku in ("R2A80", "R2A81"):
            for pact in ((None, None), (1, None), (3, 1)):
                profile = const.device_profile(sku, *pact)
                self.assertEqual(profile.boolean_controls, frozenset())
                self.assertIsNone(profile.status_grammar)
                self.assertEqual(profile.segment_brightness_groups, ())
                with self.assertRaises(ValueError):
                    adapter.build_boolean_control(
                        "gradual", True, sku, profile=profile)
                with self.assertRaises(ValueError):
                    adapter.require_profile_packet(GRADUAL_ON, profile)

    def test_group_partition_validation(self):
        profile = const.device_profile("R2A80", 1, 1)
        with self.assertRaises(ValueError):
            replace(profile, segment_brightness_groups=((0, 1), (2,)))
        with self.assertRaises(ValueError):
            replace(profile,
                    segment_brightness_groups=((0, 1, 2), (3, 4, 5, 6),
                                               (7, 8, 9),
                                               (10, 11, 12, 13, 14)))


if __name__ == "__main__":
    unittest.main()
