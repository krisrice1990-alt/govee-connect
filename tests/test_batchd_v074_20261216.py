"""Batch D v0.7.4: test-infra, hardware-parse qualification, queue gate.

Review: Govee-Connect-v0.7.4-Full-Review-2026-12-16.md rerun table,
F6, closure item 4, selector/hardware paragraph.

1. Generator imports must survive a third-party ``tests`` package
   shadowing this checkout's namespace ``tests`` (HA image rerun:
   1450 run, 1 setup error, ModuleNotFoundError in
   tools/generate_apk_verification.py).  Simulated in a subprocess
   by stubbing ``sys.modules['tests']`` with an empty package --
   the failure is reproduced against the old import line in the
   Batch D report, not erased here.
2. Original real-HA lifecycle fixture must carry the public
   ``transport`` attribute the production LAN sender reads
   (controller.py:984 in the review log); corrected upstream in
   tools/real_ha_lifecycle.py, pinned here by AST so the offline
   suite catches a regression without HA.
3. Hardware identity parse: Java ``OtaType.parseHardVersion`` has
   no digit check and its split drops trailing empty parts, so
   "1.ab.cd" is Telink and "1.02.0." is 3 parts in the APK.
   Neither is a valid hardware identity; both Python parsers now
   require strict ``d.dd.dd`` ASCII digits.
4. Queue: the 73 scene_type-1 parameter scenes per H613A/B/D/E
   catalogue stay gated.  The evidence bundle's h613839 sources
   (SubModeScenes, ScenesV0, Support, Mode) prove only the
   selector grammar; the param-upload caller chain
   (ScenesM/RgbScenesV1/ScenesRgb/CategoryV1) is not in the
   supplied evidence, so no upload packet is guessed and
   H613C/F borrow no sibling effects.
"""

from __future__ import annotations

import ast
import importlib
import json
import pathlib
import subprocess
import sys
import textwrap
import unittest

try:
    from tests import test_effect_clear_production_path as _eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as _eff  # type: ignore[no-redef]  # noqa: F401

ROOT = pathlib.Path(__file__).resolve().parents[1]
const = importlib.import_module("gcp064.const")
apk = importlib.import_module("gcp064.apk_traced_controllers")
firmware_version = importlib.import_module("gcp064.firmware_version")
scenes = importlib.import_module("gcp064.scenes")


class GeneratorNamespaceShadowTests(unittest.TestCase):
    def test_generator_loads_when_third_party_tests_shadows(self) -> None:
        # Subprocess: stub sys.modules['tests'] with an empty
        # package (no local __path__), exactly the HA-image shape,
        # then load the generator by file path as
        # test_open_list_20261214._load_generator does.
        script = textwrap.dedent(
            """
            import importlib.util, pathlib, sys, types
            root = pathlib.Path(sys.argv[1])
            shadow = types.ModuleType("tests")
            shadow.__path__ = []  # third-party package, no local files
            sys.modules["tests"] = shadow
            spec = importlib.util.spec_from_file_location(
                "generate_apk_verification_shadow",
                root / "tools" / "generate_apk_verification.py")
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            assert len(module.EVIDENCE_TIER) == 184, len(module.EVIDENCE_TIER)
            print("GENERATOR_SHADOW_OK")
            """
        )
        proc = subprocess.run(
            [sys.executable, "-c", script, str(ROOT)],
            capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("GENERATOR_SHADOW_OK", proc.stdout)


class LifecycleFixtureTransportTests(unittest.TestCase):
    def test_lifecycle_fake_devices_carry_transport(self) -> None:
        tree = ast.parse(
            (ROOT / "tools" / "real_ha_lifecycle.py").read_text())
        fixtures = {}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign):
                continue
            for target in node.targets:
                if (isinstance(target, ast.Name)
                        and target.id in ("fake_device", "wrong")
                        and isinstance(node.value, ast.Call)):
                    fixtures[target.id] = {
                        kw.arg for kw in node.value.keywords}
        self.assertEqual(set(fixtures), {"fake_device", "wrong"})
        for name, keywords in fixtures.items():
            self.assertIn("transport", keywords, name)
            self.assertIn("fingerprint", keywords, name)

    def test_transport_fixture_driver_is_pass_through_now(self) -> None:
        source = (ROOT / "tools"
                  / "real_ha_lifecycle_transport_fixture.py").read_text()
        # Driver must not double-add transport=None (duplicate
        # keyword) against the corrected upstream script.
        self.assertIn('if "transport=None" not in source:', source)


MALFORMED = (
    # Java-accepted, not valid identities:
    "1.ab.cd",   # parseHardVersion -> Telink (no digit check)
    "3.ab.cd",   # parseHardVersion -> FRK_DEF
    "2.01.cd",   # parseHardVersion -> BK_01
    "1.02.0.",   # Java split drops trailing empty -> 3 parts
    "1.02.03.",  # length 8, trailing separator
    ".1.02.3",   # leading separator
    "1..02.3",   # double separator
    "1.02..3",
    "1.2.03",    # short minor
    "1.02.3",    # short patch
    "10.2.03",   # long major
    " 1.02.03",  # whitespace
    "1.02.03 ",
    "1.02.03\n",
    "١.02.03",   # non-ASCII digit
    "1.０２.03",  # fullwidth digits
    "", "1", "1.04", "a.bb.ccc", "3010000",
    None, 10203, b"1.02.03",
)


class HardwareParseQualificationTests(unittest.TestCase):
    def test_malformed_is_undecidable_not_valid(self) -> None:
        for bad in MALFORMED:
            self.assertIsNone(const._is_telink_hardware(bad), repr(bad))
            self.assertIsNone(apk.parse_ota_type(bad), repr(bad))
            self.assertFalse(apk.is_telink_ota(bad), repr(bad))
            self.assertFalse(apk.is_bk_ota_v1(bad), repr(bad))
            self.assertFalse(apk.is_frk_ota_v1(bad), repr(bad))

    def test_valid_digit_identities_unchanged(self) -> None:
        self.assertTrue(const._is_telink_hardware("1.04.03"))
        self.assertTrue(const._is_telink_hardware("1.99.99"))
        self.assertFalse(const._is_telink_hardware("2.01.02"))
        self.assertFalse(const._is_telink_hardware("3.01.02"))
        self.assertFalse(const._is_telink_hardware("3.99.99"))
        self.assertIsNone(const._is_telink_hardware("2.99.99"))
        self.assertIsNone(const._is_telink_hardware("4.01.02"))
        self.assertEqual(apk.parse_ota_type("1.02.03"), "Telink")
        self.assertEqual(apk.parse_ota_type("2.01.01"), "BK_01")
        self.assertEqual(apk.parse_ota_type("3.04.00"), "FRK_AI")
        self.assertEqual(apk.parse_ota_type("3.99.00"), "FRK_DEF")
        self.assertIsNone(apk.parse_ota_type("4.01.00"))

    def test_malformed_telink_does_not_select_register_branch(self) -> None:
        # H6184 goodsType-11 / H6182 / H6127: malformed "Telink"
        # must keep the static/percent fallback, not the register.
        self.assertIs(
            const.device_profile("H6184", 1, 1, hardware="1.ab.cd"),
            const.MODEL_PROFILES["H6184"])
        self.assertIs(
            const.device_profile("H6182", 1, 1, hardware="1.02.0."),
            const.MODEL_PROFILES["H6182"])
        self.assertIs(
            const.device_profile("H6127", 1, 1, hardware="1.ab.cd"),
            const.MODEL_PROFILES["H6127"])

    def test_firmware_version_parse_rejects_malformed(self) -> None:
        parse = firmware_version.FirmwareVersion.parse
        for bad in ("1.02.0.", "1.ab.cd", "1..02.03", ".1.02.03",
                    "1.02.03.", "1.2.3", "", None):
            self.assertIsNone(parse(bad), repr(bad))
        self.assertIsNotNone(parse("1.02.03"))


class ParameterSceneQueueGateTests(unittest.TestCase):
    def test_73_param_scenes_stay_gated_per_sku(self) -> None:
        for model in ("H613A", "H613B", "H613D", "H613E"):
            catalogue = json.loads(
                (ROOT / "custom_components" / "govee_connect"
                 / "scene_catalogues" / f"{model}.json").read_text())
            effects = catalogue["effects"]
            self.assertEqual(len(effects), 82, model)
            self.assertEqual(
                sum(1 for e in effects if e["scene_type"] == 1), 73, model)
            profile = const.get_profile(model)
            self.assertEqual(
                profile.scene_codes,
                frozenset({0, 1, 4, 5, 7, 8, 9, 10, 16}), model)
            entries = scenes.MODEL_SCENES[model]
            supported = [e for e in entries.values()
                         if scenes.scene_supported(e, profile)]
            self.assertEqual(len(supported), 9, model)
            self.assertTrue(
                all(e.scene_type == 0 for e in supported), model)

    def test_h613c_f_borrow_no_sibling_effects(self) -> None:
        for model in ("H613C", "H613F"):
            profile = const.get_profile(model)
            self.assertNotEqual(profile.effect_grammar, "H613839", model)
            self.assertFalse(
                (ROOT / "custom_components" / "govee_connect"
                 / "scene_catalogues" / f"{model}.json").exists(), model)


if __name__ == "__main__":
    unittest.main()
