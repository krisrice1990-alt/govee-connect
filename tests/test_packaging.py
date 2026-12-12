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
import struct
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

    # Brand-asset policy (U3): the four PNGs below are intended release
    # assets at exactly these paths/sizes. They exist in local staging
    # but are absent from the GitHub checkout because the snapshot push
    # route is UTF-8-only and cannot push binary files. README.md and
    # docs/SUPPORT.md state that gap plainly (asserted by
    # test_brand_asset_policy_documented, which always runs), so the
    # skip below can never silently hide it: if the docs stop stating
    # the gap, that test fails instead. When the PNGs are added to
    # GitHub (manual web upload or a normal git push), update the docs
    # and this contract in the same change and verify a fresh checkout
    # and the distributed ZIP/HACS download contain all four files.
    BRAND_IMAGES = {
        "icon.png": (256, 256),
        "icon@2x.png": (512, 512),
        "logo.png": (256, 128),
        "logo@2x.png": (512, 256),
    }
    # Phrases the docs must carry while the gap exists. Keep these in
    # sync with the "Brand images" sections of README.md/SUPPORT.md.
    BRAND_POLICY_PHRASES = (
        "intended release assets",
        "absent from the GitHub checkout",
        "UTF-8-only",
        "loads without them",
        "manual web upload",
        "will not contain them",
    )

    def _assert_brand_policy_documented(self):
        for rel in ("README.md", "docs/SUPPORT.md"):
            # Whitespace-normalized so line wrapping cannot break (or
            # fake) a phrase match.
            text = " ".join((ROOT / rel).read_text().split())
            for name in self.BRAND_IMAGES:
                self.assertIn(
                    f"custom_components/govee_connect/brand/{name}",
                    text,
                    f"{rel} must name the exact brand path for {name}",
                )
            for phrase in self.BRAND_POLICY_PHRASES:
                self.assertIn(
                    phrase,
                    text,
                    f"{rel} must state the brand-asset gap ({phrase!r})",
                )

    def test_brand_asset_policy_documented(self):
        # Always runs, present or absent: the documented packaging
        # contract must match reality, so removing the gap wording
        # (or the assets) without updating the other side fails here
        # rather than letting a skip claim green.
        self._assert_brand_policy_documented()

    def test_brand_images_present(self):
        present = [
            name for name in self.BRAND_IMAGES if (PKG / "brand" / name).is_file()
        ]
        missing = [name for name in self.BRAND_IMAGES if name not in present]
        if missing and present:
            # A partial set is broken packaging, not the known gap:
            # fail, never skip.
            self.fail(
                "partial brand image set in checkout: present "
                f"{present}, missing {missing}; ship all four or none "
                "with the documented gap"
            )
        if missing:
            # All four absent = the documented known gap. Prove the
            # docs state it before skipping, so this skip is truthful
            # and cannot hide an undocumented regression.
            self._assert_brand_policy_documented()
            self.skipTest(
                "brand PNGs absent from the GitHub checkout (known "
                "packaging gap, documented in README.md and "
                "docs/SUPPORT.md: intended release assets that the "
                "UTF-8-only snapshot push cannot push; integration "
                "loads without them): " + ", ".join(missing)
            )
        for name, (width, height) in self.BRAND_IMAGES.items():
            path = PKG / "brand" / name
            data = path.read_bytes()
            self.assertGreater(len(data), 24, name)
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n", name)
            # First chunk must be a 13-byte IHDR carrying the size.
            self.assertEqual(struct.unpack(">I", data[8:12])[0], 13, name)
            self.assertEqual(data[12:16], b"IHDR", name)
            self.assertEqual(
                struct.unpack(">II", data[16:24]), (width, height), name
            )
            self.assertIn(b"IEND", data[-12:], name)


class SceneCataloguePackagingTests(unittest.TestCase):
    """Every declared scene catalogue must exist in the checkout.

    scenes.py loads each profile's catalogue at import time, so a
    scene_catalogue_sku naming a missing file crashes the whole
    integration in Home Assistant, not just that model.  That is
    exactly what H618C did (no H618C.json shipped); offline tests
    stubbed the module and never saw it.  Pure file checks, no HA
    import, so this runs on a clean checkout too.
    """

    def _declared_catalogue_skus(self):
        tree = ast.parse((PKG / "const.py").read_text())
        skus = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.keyword) and node.arg in (
                "scene_catalogue_sku",
                "legacy_scene_catalogue_sku",
            ):
                if isinstance(node.value, ast.Constant) and isinstance(
                    node.value.value, str
                ):
                    skus.add(node.value.value)
        return skus

    def test_every_declared_scene_catalogue_exists(self):
        declared = self._declared_catalogue_skus()
        self.assertTrue(declared, "no scene_catalogue_sku found in const.py")
        catalogue_dir = PKG / "scene_catalogues"
        for sku in sorted(declared):
            path = catalogue_dir / f"{sku}.json"
            self.assertTrue(
                path.is_file(),
                f"scene_catalogue_sku={sku!r} but {path} is missing; "
                "scenes.py would crash on import",
            )
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data.get("schema_version"), 1, sku)
            self.assertEqual(data.get("sku"), sku, sku)

    def test_no_orphan_scene_catalogue_files(self):
        declared = self._declared_catalogue_skus()
        shipped = {
            path.stem for path in (PKG / "scene_catalogues").glob("*.json")
        }
        self.assertEqual(
            shipped - declared,
            set(),
            "catalogue files no profile declares (dead weight or a "
            "profile pointing at the wrong sku)",
        )


if __name__ == "__main__":
    unittest.main()
