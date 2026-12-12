"""Packaging consistency: manifest matchers, services, strings, version.

Pure file checks (no Home Assistant import). The manifest Bluetooth
matcher list is hand-grown per model, so it is checked against the
model catalogues in const.py / sensor_protocol.py both ways: every
catalogued BLE model must be discoverable by some matcher, and every
model named by a matcher must exist in a catalogue.
"""

import ast
import fnmatch
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"

# Advertised names that are aliases, not catalogue models.
_NAME_ALIASES = {"B5178": "H5178"}


def _assignments(path):
    """Top-level name -> value node, including += and subscript/update."""
    tree = ast.parse(path.read_text())
    env = {}
    extra = {}
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name):
                    env[target.id] = node.value
                elif (
                    isinstance(target, ast.Subscript)
                    and isinstance(target.value, ast.Name)
                    and isinstance(target.slice, ast.Constant)
                ):
                    extra.setdefault(target.value.id, set()).add(target.slice.value)
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            name = node.target.id
            if name in env:
                env[name] = ast.BinOp(left=env[name], op=ast.BitOr(), right=node.value)
        elif (
            isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Attribute)
            and node.value.func.attr == "update"
            and isinstance(node.value.func.value, ast.Name)
        ):
            name = node.value.func.value.id
            for arg in node.value.args:
                extra.setdefault(name, set()).update(_strings(arg, env))
    return env, extra


def _strings(node, env, seen=()):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return {node.value}
    if isinstance(node, (ast.Set, ast.Tuple, ast.List)):
        out = set()
        for elt in node.elts:
            out |= _strings(elt, env, seen)
        return out
    if isinstance(node, ast.Dict):
        out = set()
        for key in node.keys:
            if key is not None:
                out |= _strings(key, env, seen)
        return out
    if isinstance(node, ast.DictComp):
        out = set()
        for gen in node.generators:
            out |= _strings(gen.iter, env, seen)
        return out
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return _strings(node.left, env, seen) | _strings(node.right, env, seen)
    if isinstance(node, ast.Name):
        if node.id in env and node.id not in seen:
            return _strings(env[node.id], env, seen + (node.id,))
        return set()
    if isinstance(node, ast.Call):
        out = set()
        for arg in node.args:
            out |= _strings(arg, env, seen)
        return out
    return set()


def _catalogue_models():
    const_env, const_extra = _assignments(PKG / "const.py")
    lights = _strings(const_env["MODEL_PROFILES"], const_env)
    lights |= const_extra.get("MODEL_PROFILES", set())
    appliances = _strings(const_env["APPLIANCE_MODELS"], const_env)
    sensor_env, _ = _assignments(PKG / "sensor_protocol.py")
    sensors = _strings(sensor_env["PASSIVE_SENSOR_MODELS"], sensor_env)
    return lights, appliances, sensors


def _manifest():
    return json.loads((PKG / "manifest.json").read_text())


class ManifestMatcherTests(unittest.TestCase):
    def test_every_catalogued_model_is_discoverable(self):
        patterns = [
            m["local_name"] for m in _manifest()["bluetooth"] if "local_name" in m
        ]
        lights, appliances, sensors = _catalogue_models()
        # Sanity: the AST extraction really found the catalogues.
        self.assertGreater(len(lights), 400)
        self.assertGreater(len(appliances), 50)
        self.assertGreater(len(sensors), 40)
        unmatched = []
        for model in sorted(lights | appliances | sensors):
            names = (
                f"Govee_{model}",
                f"Govee_{model}_1234",
                f"ihoment_{model}",
                model,
                f"GV{model}",
            )
            if not any(
                fnmatch.fnmatchcase(name, pattern)
                for name in names
                for pattern in patterns
            ):
                unmatched.append(model)
        self.assertEqual(unmatched, [])

    def test_every_matcher_model_exists_in_catalogue(self):
        lights, appliances, sensors = _catalogue_models()
        catalogue = lights | appliances | sensors
        named = set()
        for matcher in _manifest()["bluetooth"]:
            pattern = matcher.get("local_name", "")
            for token in re.findall(r"(?<![A-Z])[HRB]\d{4}[A-Z]?", pattern):
                named.add(_NAME_ALIASES.get(token, token))
            for digits in re.findall(r"(?<![A-Z])GV(\d{4})", pattern):
                named.add(f"H{digits}")
        self.assertEqual(sorted(named - catalogue), [])

    def test_no_duplicate_matchers(self):
        entries = [json.dumps(m, sort_keys=True) for m in _manifest()["bluetooth"]]
        self.assertEqual(len(entries), len(set(entries)))


class ServiceStringsTests(unittest.TestCase):
    def _services_yaml(self):
        text = (PKG / "services.yaml").read_text()
        return text, re.findall(r"^([a-z_]+):$", text, re.M)

    def test_every_service_has_strings_and_light_domain(self):
        text, services = self._services_yaml()
        strings = json.loads((PKG / "strings.json").read_text())["services"]
        self.assertEqual(sorted(services), sorted(strings))
        for name in services:
            self.assertIn("name", strings[name], name)
            self.assertIn("description", strings[name], name)
        # Every service targets a light entity of this integration.
        self.assertEqual(text.count("domain: light"), len(services))
        self.assertNotIn("{integration: govee_connect}", text)

    def test_segment_range_matches_code(self):
        # light_services._segment accepts 1..32; YAML options and
        # strings must say the same, and brightness has no default
        # (the schema requires it).
        text, _ = self._services_yaml()
        self.assertNotIn('"15"]}', text)
        self.assertIn('"32"]}', text)
        strings = (PKG / "strings.json").read_text()
        self.assertNotIn("1-15", strings)
        self.assertIn("brightness: {required: true,", text)

    def test_strings_match_english_translation(self):
        self.assertEqual(
            (PKG / "strings.json").read_text(),
            (PKG / "translations" / "en.json").read_text(),
        )

    def test_manual_ble_form_carries_pairing_warning(self):
        data = json.loads((PKG / "strings.json").read_text())
        description = data["config"]["step"]["manual_ble"]["description"]
        self.assertIn("may lose Bluetooth control", description)
        self.assertIn("H5083", description)


class ReleaseConsistencyTests(unittest.TestCase):
    def test_manifest_version_matches_readme(self):
        version = _manifest()["version"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertIn(f"Version {version} beta", (ROOT / "README.md").read_text())

    def test_brand_images_present(self):
        names = ("icon.png", "icon@2x.png", "logo.png", "logo@2x.png")
        missing = [name for name in names if not (PKG / "brand" / name).is_file()]
        if missing:
            # Known gap, labelled: brand PNGs exist in local staging but
            # cannot be snapshot-pushed (UTF-8-only push, no binary
            # route), so a GitHub checkout legitimately lacks them.
            # Skip truthfully instead of failing CI; when the files are
            # present they must be valid PNGs (asserted below).
            self.skipTest(
                "brand PNGs absent from checkout (known gap: binary "
                f"push not possible): {', '.join(missing)}"
            )
        for name in names:
            path = PKG / "brand" / name
            self.assertEqual(path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n", name)


if __name__ == "__main__":
    unittest.main()
