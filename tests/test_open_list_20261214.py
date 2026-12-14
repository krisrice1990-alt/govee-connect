"""Open-list follow-up 2026-12-14 (local, unreleased).

Lane A pact branches (H6053/H6054 proven in BrightnessConfig
smali; H615A-D partial -- sentinel/else only, claimed
pact-(2,1) percent leg unverified and not implemented),
lane C generator evidence tiers, lane D traps (H6102
single-source wire range, brightness_zero_turns_off deleted,
H6179 range left undeclared), lane E LAN kelvin curve surface.
No hardware claim.
"""

from __future__ import annotations

import collections
import csv
import importlib
import importlib.util
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

try:
    from tests import test_effect_clear_production_path as _eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as _eff  # type: ignore[no-redef]  # noqa: F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
light_commands = importlib.import_module("gcp064.light_commands")
lan_protocol = importlib.import_module("gcp064.lan_protocol")

ROOT = pathlib.Path(__file__).resolve().parents[1]


def wire_samples(profile, model: str) -> list[int]:
    samples = []
    for percent in (1, 50, 100):
        packet = adapter.build_brightness(percent, model, profile=profile)
        final = (
            profile.outbound_transform(packet)
            if profile.outbound_transform else packet
        )
        samples.append(final[2])
    return samples


class H6053H6054PactBranchTests(unittest.TestCase):
    def test_pact_1_1_register_else_percent(self) -> None:
        for model in ("H6053", "H6054"):
            with self.subTest(model=model):
                register = const.device_profile(model, 1, 1)
                self.assertEqual(register.brightness_wire_range, (20, 254))
                self.assertEqual(
                    wire_samples(register, model), [20, 136, 254])
                for pact in ((2, 1), (0, 0), (-1, -1), (65535, 255),
                             (1, 2), (10, 1)):
                    percent = const.device_profile(model, *pact)
                    # Percent branch declares wire_range None.
                    self.assertIsNone(percent.brightness_wire_range, pact)
                    self.assertEqual(
                        wire_samples(percent, model), [1, 50, 100], pact)

    def test_unknown_pact_percent_fallback_named(self) -> None:
        for model in ("H6053", "H6054"):
            for pact in ((None, None), (None, 1), (1, None)):
                with self.subTest(model=model, pact=pact):
                    profile = const.device_profile(model, *pact)
                    self.assertIsNone(profile.brightness_wire_range)
                    self.assertEqual(
                        wire_samples(profile, model), [1, 50, 100])

    def test_static_profile_is_percent_fallback_pact_dependent(self) -> None:
        for model in ("H6053", "H6054"):
            with self.subTest(model=model):
                static = const.get_profile(model)
                self.assertTrue(static.profile_pact_dependent)
                self.assertIsNone(static.brightness_wire_range)
                self.assertEqual(wire_samples(static, model), [1, 50, 100])
                # Catalogue quality unchanged for H6054.
                if model == "H6054":
                    self.assertEqual(
                        static.support_quality,
                        const.SupportQuality.CATALOGUE_DERIVED,
                    )

    def test_static_envelopes_unchanged(self) -> None:
        # H6053 extended 33 05 15 01 envelope preserved in both
        # branches; H6054 legacy-generic 33 05 02 rewrite kept.
        for pact in ((1, 1), (2, 1), (None, None)):
            profile = const.device_profile("H6053", *pact)
            packet = light_commands.build_color_rgb(
                255, 0, 0, "H6053", profile=profile)
            self.assertEqual(
                profile.outbound_transform(packet).hex(),
                "33051501ff00000000000000ff7f00000000005d", pact)
            profile = const.device_profile("H6054", *pact)
            packet = light_commands.build_color_rgb(
                255, 0, 0, "H6054", profile=profile)
            self.assertEqual(
                profile.outbound_transform(packet).hex(),
                "330502ff000000000000000000000000000000cb", pact)


class H615PartialPactBranchTests(unittest.TestCase):
    """Partial: sentinel -> 6..254, else/unknown -> 20..254.

    The claimed pact-(2,1) percent leg is unverified (the
    brightness-interceptor implementation is absent from the
    extracted APK evidence) and must NOT be implemented here:
    (2,1) gets the 20..254 fallback, labelled partial.
    """

    MODELS = ("H615A", "H615B", "H615C", "H615D")

    def test_sentinel_register_6_254(self) -> None:
        for model in self.MODELS:
            with self.subTest(model=model):
                profile = const.device_profile(model, 65535, 255)
                self.assertEqual(profile.brightness_wire_range, (6, 254))
                self.assertEqual(wire_samples(profile, model), [6, 128, 254])

    def test_else_and_unknown_fallback_20_254(self) -> None:
        for model in self.MODELS:
            for pact in ((1, 1), (0, 0), (-1, -1), (10, 1),
                         (None, None), (None, 255), (65535, None)):
                with self.subTest(model=model, pact=pact):
                    profile = const.device_profile(model, *pact)
                    self.assertEqual(
                        profile.brightness_wire_range, (20, 254))
                    self.assertEqual(
                        wire_samples(profile, model), [20, 136, 254])

    def test_pact_2_1_percent_leg_implemented_v073(self) -> None:
        for model in self.MODELS:
            with self.subTest(model=model):
                # v0.7.3 correction: interceptor evidence supplied,
                # pact-(2,1) percent leg now implemented.
                profile = const.device_profile(model, 2, 1)
                self.assertIsNone(profile.brightness_wire_range)
                self.assertEqual(wire_samples(profile, model), [1, 50, 100])

    def test_static_fallback_pact_dependent(self) -> None:
        for model in self.MODELS:
            with self.subTest(model=model):
                static = const.get_profile(model)
                self.assertTrue(static.profile_pact_dependent)
                self.assertEqual(static.brightness_wire_range, (20, 254))
                self.assertEqual(wire_samples(static, model), [20, 136, 254])
        # H615B alternate write characteristic survives both branches.
        for pact in ((65535, 255), (2, 1), (None, None)):
            profile = const.device_profile("H615B", *pact)
            self.assertEqual(
                profile.write_characteristic_uuid,
                "00010203-0405-0607-0809-0a0b0c0d2b10", pact)


class H6102SingleSourceTests(unittest.TestCase):
    def test_declared_range_is_transform_range_no_byte_change(self) -> None:
        h6102 = importlib.import_module("gcp064.h6102_capabilities")
        for pact_code in (1, 2):
            resolution = h6102.resolve_h6102_capabilities(
                pact_type=1, pact_code=pact_code)
            profile = resolution.profile
            self.assertEqual(
                profile.brightness_wire_range, h6102._H6102_WIRE_RANGE)
            self.assertEqual(profile.brightness_wire_range, (20, 254))
            self.assertEqual(
                wire_samples(profile, "H6102"), [20, 136, 254])


class TrapTests(unittest.TestCase):
    def test_brightness_zero_turns_off_field_deleted(self) -> None:
        # Zero consumers in production or tests; field + setters
        # deleted rather than wired to an invented zero packet.
        self.assertFalse(
            hasattr(const.ModelProfile("x"), "brightness_zero_turns_off"))

    def test_h6179_wire_range_left_undeclared(self) -> None:
        # Builder encodes 20..254, status parser already decodes
        # to percent: declaring the range would fail validation
        # and, with a dummy transform, double-decode readback.
        profile = const.get_profile("H6179")
        self.assertIsNone(profile.brightness_wire_range)
        self.assertIsNone(profile.outbound_transform)


class LanKelvinCurveSurfaceTests(unittest.TestCase):
    def test_real_curve_fixtures(self) -> None:
        # F1: lan_light uses this existing light_commands curve;
        # lan_protocol.GoveeBLE has no kelvin_to_rgb member.
        self.assertFalse(hasattr(lan_protocol.GoveeBLE, "kelvin_to_rgb"))
        expected = {
            2000: (255, 136, 13),
            2700: (255, 166, 87),
            4000: (255, 205, 166),
            6500: (255, 254, 250),
            9000: (209, 222, 255),
        }
        for kelvin, rgb in expected.items():
            with self.subTest(kelvin=kelvin):
                self.assertEqual(light_commands.kelvin_to_rgb(kelvin), rgb)

    def test_lan_light_imports_curve_not_goveeble_member(self) -> None:
        source = (
            ROOT / "custom_components" / "govee_connect" / "lan_light.py"
        ).read_text()
        self.assertIn("from .light_commands import kelvin_to_rgb", source)
        self.assertNotIn("GoveeBLE.kelvin_to_rgb", source)


def _load_generator():
    spec = importlib.util.spec_from_file_location(
        "generate_apk_verification_open_list",
        ROOT / "tools" / "generate_apk_verification.py",
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class GeneratorTierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gen = _load_generator()

    def test_tier_partition_counts(self) -> None:
        gen = self.gen
        counts = collections.Counter(
            tier for tier, _h, _s in gen.EVIDENCE_TIER.values())
        self.assertEqual(
            counts,
            {"main": 71, "fallback": 14, "package": 24, "constant": 75})
        self.assertEqual(len(gen.EVIDENCE_TIER), 184)
        # Tiers never overlap fixed/runtime/unresolved rows.
        self.assertFalse(
            set(gen.EVIDENCE_TIER)
            & (gen.FIXED_BRIGHTNESS | gen.RUNTIME_BRANCH
               | gen.RUNTIME_PACT_BRANCH | gen.UNRESOLVED_REGISTER))

    def test_runtime_branch_and_blockers(self) -> None:
        gen = self.gen
        self.assertEqual(gen.RUNTIME_BRANCH, {"H6182", "H6127"})
        self.assertFalse(gen.RUNTIME_BRANCH & gen.UNRESOLVED_REGISTER)
        # Every unresolved brightness row + H6093 Kelvin row has
        # its own blocker text.
        self.assertEqual(
            set(gen.UNRESOLVED_BLOCKER),
            gen.UNRESOLVED_REGISTER | {"H6093"})
        for model in ("H6053", "H6054"):
            self.assertIn("pact branch implemented",
                          gen.UNRESOLVED_BLOCKER[model])
        # H615A-D moved to runtime pact branch in v0.7.3 correction.
        self.assertTrue(
            {"H615A", "H615B", "H615C", "H615D"}
            <= gen.RUNTIME_PACT_BRANCH)
        self.assertFalse(gen.RUNTIME_PACT_BRANCH & gen.UNRESOLVED_REGISTER)
        self.assertFalse(gen.RUNTIME_PACT_BRANCH & gen.FIXED_BRIGHTNESS)

    def test_generated_csv_counts(self) -> None:
        # 40 fixed / 22 runtime-branch / 23 unresolved / 142
        # offline / 109 evidence-present / 75 constant-only /
        # 245 no-decompile-evidence = 656 (v0.7.3 correction).
        with tempfile.TemporaryDirectory() as tmp:
            out = str(pathlib.Path(tmp) / "out.csv")
            with mock.patch.object(
                    sys, "argv", ["generate_apk_verification.py",
                                  "--out", out]):
                self.assertEqual(self.gen.main(), 0)
            with open(out, newline="") as handle:
                rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 656)
        counts = collections.Counter(
            row["verification_status"] for row in rows)
        evidence_present = sum(
            count for status, count in counts.items()
            if status.startswith("APK evidence present"))
        self.assertEqual(evidence_present, 109)
        self.assertEqual(counts["fixed-and-fixture-tested"], 40)
        self.assertEqual(
            counts["runtime Telink branch implemented; "
                   "unknown-hardware percent is a named guess"], 2)
        self.assertEqual(
            counts["runtime pact branch implemented "
                   "(interceptor-first); unknown-pact static "
                   "fallback is a named guess"], 20)
        self.assertEqual(counts["unresolved mismatch"], 23)
        self.assertEqual(
            counts["implementation exercised offline; "
                   "APK handler not re-traced this pass"], 142)
        self.assertEqual(
            counts["catalogue/constant evidence only; "
                   "per-SKU operation not re-traced"], 75)
        self.assertEqual(
            counts["no handler/dispatch evidence in decompile"], 245)
        self.assertEqual(sum(counts.values()), 656)


if __name__ == "__main__":
    unittest.main()
