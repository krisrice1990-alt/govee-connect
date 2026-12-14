#!/usr/bin/env python3
"""Generate the Govee Connect APK-backed coverage matrix + counts.

Read-only w.r.t. staging.  No Home Assistant runtime and no network:
``const.py`` is AST-parsed (importing it pulls in HA/kaitaistruct via
music_semantics -> generated_protocol), and the pure protocol modules
(sensor/appliance/plug/light-family/apk-trace) are loaded by file path
exactly as staging tests load them.

Usage:
    python3 tools/generate_coverage_matrix.py [--staging PATH] [--out DIR]

Defaults: staging = $GOVEE_STAGING or the repository root (parent of tools/)
          out     = <staging>/docs
Emits COVERAGE-MATRIX.md and counts.json in --out, prints headline counts.

Counting rules (see COVERAGE-MATRIX.md methodology):
  * A SKU is counted once per bucket; buckets evidenced-wired-live,
    catalogue-derived-basic and no-live-local-path are disjoint and sum
    to the known-SKU total.  B5178 is an advertisement alias of H5178,
    counted as a token, not a SKU.
  * Catalogue presence != local protocol.  Catalogue-derived basic rows
    are never counted as supported/evidenced.
  * APK catalogue denominators (655/662/664, staging-names 573) are
    REPORTED in COVERAGE-AUDIT-2026-12-13.md addendum / README; the APK
    asset SKU lists themselves are not in staging, so those numbers are
    carried as reported-only, not recounted here.
"""
from __future__ import annotations

import argparse
import ast
import collections
import importlib.util
import json
import os
import pathlib
import re
import sys

# ---------------------------------------------------------------- staging load

def load_pure(pkg: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(f"coverage_{name}", pkg / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _strings(node, env):
    """Ordered string literals under a set/tuple/list/frozenset/Name/BinOp node."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, (ast.Set, ast.Tuple, ast.List)):
        return [s for elt in node.elts for s in _strings(elt, env)]
    if isinstance(node, ast.BinOp):
        return _strings(node.left, env) + _strings(node.right, env)
    if isinstance(node, ast.Name):
        return _strings(env[node.id], env) if node.id in env else []
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "frozenset" and node.args:
        return _strings(node.args[0], env)
    return []


def _const(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def parse_const(pkg: pathlib.Path):
    """Return (sets, explicit_profiles, catalogue_models).

    explicit_profiles: sku -> dict of ModelProfile kwargs (AST values;
    non-literal values kept as unparsed source).  Resolves the literal
    MODEL_PROFILES dict, Name references to shared profiles, replace()
    overrides, subscript assignments (H3001/H615B) and the H1232/H1252
    ceiling loop.  Catalogue rows come from the two generic tuples.
    """
    tree = ast.parse((pkg / "const.py").read_text())
    env: dict[str, ast.AST] = {}
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            if isinstance(target, ast.Name):
                env[target.id] = node.value
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            env[node.target.id] = ast.BinOp(left=env[node.target.id], op=ast.Add(), right=node.value)

    sets = {
        name: _strings(env[name], env)
        for name in (
            "ICE_MAKER_MODELS", "KETTLE_TEMPERATURE_MODELS",
            "SIMPLE_POWER_APPLIANCE_MODELS", "PLUG_MODELS",
            "_LEGACY_GENERIC_RGB_MODELS", "_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS",
        )
    }
    # _LEGACY_GENERIC_RGB_MODELS was += homebridge tuple; portable part is the
    # difference.  Recover portable list from the first assignment instead:
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "_LEGACY_GENERIC_RGB_MODELS":
            sets["_PORTABLE_GENERIC_RGB_MODELS"] = _strings(node.value, env)
            break

    def profile_kwargs(node, seen=()):
        """ModelProfile(...) / Name / replace(Name, ...) -> kwargs dict."""
        if isinstance(node, ast.Name):
            if node.id in seen:
                return {}
            return profile_kwargs(env[node.id], seen + (node.id,))
        if isinstance(node, ast.Call):
            fname = getattr(node.func, "id", "")
            base = {}
            if fname == "replace" and node.args:
                base = profile_kwargs(node.args[0], seen)
            elif fname != "ModelProfile":
                return {}
            out = dict(base)
            if node.args and fname == "ModelProfile":
                name = _const(node.args[0])
                if isinstance(name, str):
                    out["name"] = name
            for kw in node.keywords:
                if kw.arg is None:
                    continue
                value = _const(kw.value)
                if value is None and isinstance(kw.value, ast.Attribute):
                    value = kw.value.attr  # e.g. SupportQuality.SUPPORTED
                if value is None:
                    # frozenset({...}) / tuple of names etc: keep readable source
                    strs = _strings(kw.value, env)
                    value = strs if strs else ast.unparse(kw.value)
                out[kw.arg] = value
            return out
        return {}

    profiles: dict[str, dict] = {}
    mp = env["MODEL_PROFILES"]
    for key, value in zip(mp.keys, mp.values):
        if isinstance(key, ast.Constant):
            profiles[key.value] = profile_kwargs(value)
    for node in tree.body:
        # MODEL_PROFILES["H3001"] = ModelProfile(...)
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.targets[0], ast.Subscript)
            and getattr(node.targets[0].value, "id", "") == "MODEL_PROFILES"
            and isinstance(node.targets[0].slice, ast.Constant)
        ):
            profiles[node.targets[0].slice.value] = profile_kwargs(node.value)
        # for _ceiling_model, _ceiling_ct in (("H1232", False), ("H1252", True)):
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple):
            pairs = [_const(elt) for elt in node.iter.elts]
            if pairs and all(isinstance(p, tuple) and len(p) == 2 for p in pairs):
                for stmt in node.body:
                    if isinstance(stmt, ast.Assign) and isinstance(stmt.targets[0], ast.Subscript):
                        for sku, ct in pairs:
                            kw = profile_kwargs(stmt.value)
                            kw["supports_color_temperature"] = ct
                            kw["supports_ceiling_zone_switches"] = ct
                            kw["supports_segment_color_temperature"] = ct
                            profiles[sku] = kw
    catalogue = sets["_LEGACY_GENERIC_RGB_MODELS"]  # portable + homebridge
    return sets, profiles, catalogue


# ------------------------------------------------------------------- constants

# Reported-only APK denominators (COVERAGE-AUDIT-2026-12-13.md addendum,
# Govee-Connect-Cannot-Do-Handoff-2026-12-13.md v0.6.6 update, README).
# The APK asset SKU lists are NOT in staging; do not present as recounted.
APK_REPORTED = {
    "apk_7_6_21_skus": 655,       # categories 626, localSkuComponentConfigs 502, sku_ic 651, union 655
    "apk_7_7_10_skus": 662,
    "apk_union_skus": 664,
    "staging_names_of_7_6_21": 573,
    "apk_unnamed_in_staging": 82,  # mostly R* retail variants
    "apk_7_6_21_named_in_class_path": 281,
    "apk_7_6_21_named_in_string_literal": 557,
    "apk_7_6_21_named_path_or_string": 570,
    "apk_7_6_21_asset_only": 85,
}

HARDWARE_VERIFIED = ["H613E"]  # RGB + 5000 K; docs/BLE_EVIDENCE.md, EVIDENCE-LEDGER
ALIAS_TOKENS = {"B5178": "H5178"}  # advertisement-name alias, not a SKU

# No live local path, beyond sensor_family_protocol.SENSOR_GAP_MODELS (19)
# and the parser-only pool pair.  Each entry: route/blocker summary.
# H5109/H5310 left this dict in batch 2: live via a gateway entry
# (gateway_protocol.GATEWAY_MEDIATED_LIVE_MODELS).
EXTRA_NO_LIVE_LOCAL = {
    "H5901": ("none local; cloud capability unknown", "pure grammar traced (IoT status, direct-BLE reads, valve frame); live session/acquisition unwired, valve not operated; needs fail-safe proof + account dump"),
    "H5081": ("cloud only (listing); no BLE", "no APK BLE package/reference in checked layers; cloud entities only if it reports known grammar"),
    "H1250": ("none local; cloud toggles dead, LAN ptReal ignored", "zone serializer not evidenced; only evidenced zone path is account/AWS (out of scope); dead toggles suppressed"),
    "H601F": ("cloud segmented zones only; no local", "BLE zone serializer not evidenced; main/background wired via cloud caps when both reported (optimistic, no readback)"),
    "H1880": ("none (Matter/research claim only)", "in supplied APK asset census both versions (docs/APK-SCOPE-INVENTORY.csv); no frame/serializer evidence in tree"),
}

# teh-hippo richer-profile parity not ported (cannot-do handoff item 1).
TEH_HIPPO_RICHER_NOT_PORTED = [
    "H1771", "H1A43", "H1AB2", "H6020", "H605C", "H607C", "H6093", "H60B2",
    "H6117", "H6127", "H612A", "H6138", "H6139", "H6159", "H617E", "H617F",
    "H6182", "H618A", "H619A", "H61E5", "H7029", "H705A", "H70C2", "H8604",
]

# N5 qualification: these four explicit profiles run on teh-hippo's
# SPECULATIVE H6181-family .ksy grammar.  They are counted inside
# evidenced-wired/explicit as EXPERIMENTAL wiring only -- never as
# APK-proven or hardware-verified.  Mirrors
# const.SPECULATIVE_H6181_FAMILY_SKUS.
SPECULATIVE_H6181_FAMILY = ["H6138", "H6139", "H6159", "H6182"]
# Batch-1 grammar port: explicit EXPERIMENTAL profiles on teh-hippo
# speculative .ksy grammars (const.SPECULATIVE_GRAMMAR_PORT_SKUS).
SPECULATIVE_GRAMMAR_PORT = ["H1771", "H1AB2", "H705A", "H607C"]

LIGHT_EVIDENCE = ("APK serializers 7.5.30 + 7.7.10 catalogue resources; "
                  "7.6.21 anchors cited (sensor rows direct-checked) — docs/EVIDENCE-LEDGER.md")
SENSOR_EVIDENCE = ("7.6.21 direct-checked advertisement parsers "
                   "(H50/H51ThBroadParseImp etc.) + community corroboration — docs/EVIDENCE-LEDGER.md")


def parse_gateway_sets(pkg: pathlib.Path):
    """Return (gateway_models, gateway_mediated_live) from
    gateway_protocol.py by AST: the module has relative imports, so
    it cannot be loaded by file path like the other pure protocols.
    Batch 2: H5042/H5043/H5044 are live gateway entries; the
    mediated set (leak/pool leaves) has a live path only through one."""
    tree = ast.parse((pkg / "gateway_protocol.py").read_text())
    env: dict[str, ast.AST] = {}
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            if isinstance(target, ast.Name):
                env[target.id] = node.value
    return (
        _strings(env["GATEWAY_MODELS"], env),
        _strings(env["GATEWAY_MEDIATED_LIVE_MODELS"], env),
    )


def light_capabilities(kw: dict) -> str:
    caps = ["power", "brightness"]
    if kw.get("supports_rgb"):
        caps.append("static RGB")
    if kw.get("supports_color_temperature"):
        caps.append("colour-temp")
    if kw.get("supports_h60b0_native_frames"):
        caps.append("zone CT (bottom)/ripple (top)/sub-light switches/music preset select")
    if kw.get("supports_ceiling_zone_frames"):
        caps.append("17-segment masked colour/brightness" +
                    (" + masked Kelvin + main/ring switches" if kw.get("supports_ceiling_zone_switches") else ""))
    if kw.get("supports_scenes") or kw.get("scene_catalogue_sku") or kw.get("local_scenes"):
        caps.append("scenes")
    if kw.get("supports_custom_effects") or kw.get("effect_grammar"):
        caps.append("custom effects/DIY")
    if kw.get("music_modes") or kw.get("music_variants") or kw.get("music_grammar"):
        caps.append("music")
    if kw.get("supports_segment_writes") and not kw.get("supports_ceiling_zone_frames"):
        caps.append(f"segments x{kw.get('segment_count') or '?'}")
    if kw.get("supports_video_mode") or kw.get("video_grammar"):
        caps.append("video/TV-sync")
    if kw.get("dreamview_grammar") or kw.get("dreamview_operations"):
        caps.append("DreamView")
    if kw.get("boolean_controls"):
        caps.append("settings:" + ",".join(kw["boolean_controls"]))
    if kw.get("read_domains"):
        caps.append("status readback")
    if kw.get("encryption_required_version"):
        caps.append(f"encrypted session v{kw['encryption_required_version']}")
    if kw.get("write_characteristic_uuid"):
        caps.append("alt write characteristic")
    return "; ".join(caps)


def esc(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def table(rows, header=("SKU", "Capability", "APK version/path evidence", "Route",
                        "Production wiring", "Tests", "Blocker")):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join("---" for _ in header) + "|"]
    for row in rows:
        out.append("| " + " | ".join(esc(c) for c in row) + " |")
    return "\n".join(out)


# ---------------------------------------------------------------------- build

def build(staging: pathlib.Path):
    pkg = staging / "custom_components" / "govee_connect"
    sets, profiles, catalogue = parse_const(pkg)
    sensor = load_pure(pkg, "sensor_protocol")
    sensor_family = load_pure(pkg, "sensor_family_protocol")
    appliance_family = load_pure(pkg, "appliance_family_protocol")
    plug = load_pure(pkg, "plug_protocol")
    light_family = load_pure(pkg, "light_family_protocol")
    apk_trace = load_pure(pkg, "apk_trace_protocol")

    explicit = sorted(profiles)
    catalogue = sorted(set(catalogue))
    assert not (set(explicit) & set(catalogue)), set(explicit) & set(catalogue)
    quality = collections.Counter(
        str(kw.get("support_quality", "EXPERIMENTAL")).upper() for kw in profiles.values())

    plugs = sorted(sets["PLUG_MODELS"])
    simple = sorted(set(sets["SIMPLE_POWER_APPLIANCE_MODELS"]))
    ice = sorted(sets["ICE_MAKER_MODELS"])
    appliances = sorted(set(simple) | set(ice))          # excl. plugs
    family_models = sorted({m for f in appliance_family.FAMILIES for m in f.models})
    passive = sorted(sensor.PASSIVE_SENSOR_MODELS)
    pool_parser_only = ["H5109", "H5310"]
    sensors_live = sorted(set(passive) - set(pool_parser_only))
    gateway_models, gateway_mediated = parse_gateway_sets(pkg)
    gateway_live = sorted(set(gateway_models) | set(gateway_mediated))
    meat_ble = ["H5196", "H5199"]  # investigation batch 2 local BLE stack

    evidenced_wired = sorted(
        set(explicit) | set(appliances) | set(plugs) | set(sensors_live)
        | set(gateway_live) | set(meat_ble))
    # buckets must be disjoint for the headline arithmetic to mean anything
    buckets = [set(explicit), set(appliances), set(plugs), set(sensors_live),
               set(gateway_live), set(meat_ble), set(catalogue)]
    for i in range(len(buckets)):
        for j in range(i + 1, len(buckets)):
            assert not (buckets[i] & buckets[j]), (i, j, buckets[i] & buckets[j])

    sensor_gap = sorted(sensor_family.SENSOR_GAP_MODELS)
    # B5023: absent from supplied APK asset census -> outside required
    # scope (boundary guard retained in code, not counted here).
    # Gateway-mediated leaves (H5058/H5059/H5830) stay in
    # SENSOR_GAP_MODELS — they have no entry of their own — but are
    # not no-live-local: their live path is a gateway entry.
    no_live_local = sorted(
        (set(sensor_gap) | set(EXTRA_NO_LIVE_LOCAL))
        - set(gateway_live) - {"B5023"})
    assert not (set(no_live_local) & set(evidenced_wired))
    assert not (set(no_live_local) & set(catalogue))

    known_skus = sorted(set(evidenced_wired) | set(catalogue) | set(no_live_local))
    known_tokens = sorted(set(known_skus) | set(ALIAS_TOKENS))

    manifest = json.loads((pkg / "manifest.json").read_text())
    test_files = sorted(p.name for p in (staging / "tests").glob("test_*.py"))
    test_methods = sum(
        len(re.findall(r"^\s*(?:async )?def test", p.read_text(), re.M))
        for p in (staging / "tests").glob("test_*.py"))

    # APK asset census (reviewer-supplied 2026-12-13): verify denominators.
    census = staging / "docs" / "APK-SCOPE-INVENTORY.csv"
    census_counts = None
    if census.exists():
        import csv as _csv
        rows = list(_csv.DictReader(census.open()))
        census_counts = {
            "rows": len(rows),
            "apk_7_6_21_skus": sum(1 for r in rows if r["7.6.21_assets"].strip()),
            "apk_7_7_10_skus": sum(1 for r in rows if r["7.7.10_assets"].strip()),
        }
        assert census_counts == {"rows": 664, "apk_7_6_21_skus": 655,
                                 "apk_7_7_10_skus": 662}, census_counts

    counts = {
        "staging_version": manifest["version"],
        "apk_catalogue_reported_only": {
            **APK_REPORTED,
            "census_verified": census_counts,
            "derivation": "docs/APK-SCOPE-INVENTORY.csv (reviewer asset census "
                          "2026-12-13) recounted by this script: 655 SKUs with "
                          "7.6.21 assets, 662 with 7.7.10, 664 union rows. "
                          "Staging names 573/655, 82 unnamed (mostly R* retail) "
                          "remain reported-only.",
        },
        "known_model_tokens": {"value": len(known_tokens),
            "derivation": "known SKUs + alias token B5178 (advertisement alias of H5178)"},
        "known_skus": {"value": len(known_skus),
            "derivation": "evidenced-wired-live + catalogue-derived-basic + no-live-local; "
                          "named/evidenced universe in staging code + gap registries, "
                          "NOT the 655-SKU APK denominator"},
        "evidenced_wired_live": {"value": len(evidenced_wired),
            "derivation": f"explicit light profiles {len(explicit)} + appliances {len(appliances)} "
                          f"(simple-power {len(simple)} + ice makers {len(ice)}) + plugs {len(plugs)} "
                          f"+ live passive sensors {len(sensors_live)} "
                          f"(registered {len(passive)} - parser-only pool {len(pool_parser_only)}) "
                          f"+ meat-probe local BLE {len(meat_ble)} (H5196/H5199) "
                          f"+ gateway live {len(gateway_live)} (gateway entries "
                          f"{len(gateway_models)} + gateway-mediated leaves {len(gateway_mediated)}); "
                          "includes source-derived, experimental, family-inherited and "
                          "H5129-unverified-diagnostic rows — see matrix caveats"},
        "explicit_light_profiles": {"value": len(explicit),
            "derivation": "const.py MODEL_PROFILES non-catalogue rows (AST): literal dict rows "
                          "+ subscript assignments (incl. 26 batch-5 omitted-investigation "
                          "rows, one modelled R1741) + H1232/H1252 ceiling loop",
            "by_support_quality": dict(sorted(quality.items()))},
        "catalogue_derived_basic_lights": {"value": len(catalogue),
            "derivation": f"const.py _LEGACY_GENERIC_RGB_MODELS = portable "
                          f"{len(sets['_PORTABLE_GENERIC_RGB_MODELS'])} + Homebridge-default "
                          f"{len(sets['_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS'])}; power/brightness/"
                          "static only, catalogue equivalence, not per-model wire proof"},
        "light_profiles_total": {"value": len(explicit) + len(catalogue),
            "derivation": "explicit + catalogue-derived (const.py MODEL_PROFILES at runtime)"},
        "appliances": {"value": len(appliances),
            "derivation": f"SIMPLE_POWER_APPLIANCE_MODELS {len(simple)} + ICE_MAKER_MODELS {len(ice)}; "
                          f"appliance_family_protocol.FAMILIES covers {len(family_models)} models in "
                          f"{len(appliance_family.FAMILIES)} families (same set: {family_models == appliances})",
            "beyond_power_family_inherited": len(appliances) - 3,
            "power_only_beyond_power_insufficient": ["H7106", "H7112", "H7149 (rhythm write only)"]},
        "plugs_wired": {"value": len(plugs), "models": plugs,
            "derivation": "const.py PLUG_MODELS; plug_protocol.MODEL_CAPABILITIES also carries "
                          "H5081 as insufficient_evidence (counted in no-live-local)"},
        "passive_sensors_registered": {"value": len(passive),
            "derivation": "sensor_protocol.PASSIVE_SENSOR_MODELS (all PASSIVE_* sets)",
            "by_set": {name: len(getattr(sensor, name)) for name in sorted(dir(sensor))
                       if name.startswith("PASSIVE_") and name != "PASSIVE_SENSOR_MODELS"}},
        "passive_sensors_live": {"value": len(sensors_live),
            "derivation": "registered - H5109/H5310 (live only via a gateway entry, not their own); includes "
                          "H5129 unverified diagnostic climate and H5107 advertisement slots"},
        "no_live_local_path": {"value": len(no_live_local), "models": no_live_local,
            "derivation": f"sensor_family_protocol.SENSOR_GAP_MODELS {len(sensor_gap)} "
                          "(leak 4, gateways 4 incl. H5151 discovery-only, meat probes 2, contact/motion 4, H5210, H5901) "
                          "+ H5081/H1250/H601F/H1880 - gateway-live H5151/H5058/H5059/H5830 "
                          "- B5023 (absent from supplied APK asset census, boundary guard retained)"},
        "live_local_path_total": {"value": len(evidenced_wired) + len(catalogue),
            "derivation": "evidenced-wired-live + catalogue-derived-basic; catalogue rows are "
                          "live in code but NOT counted as supported"},
        "hardware_verified": {"value": len(HARDWARE_VERIFIED), "models": HARDWARE_VERIFIED,
            "derivation": "H613E RGB + 5000 K only (docs/BLE_EVIDENCE.md, EVIDENCE-LEDGER.md)"},
        "source_derived": {"models": ["H5161", "H617F", "H618C"],
            "derivation": "sibling-inherited profiles without exact-SKU serializer trace; "
                          "counted inside evidenced-wired-live, flagged per row"},
        "speculative_h6181_family": {"value": len(SPECULATIVE_H6181_FAMILY),
            "models": SPECULATIVE_H6181_FAMILY,
            "derivation": "explicit EXPERIMENTAL profiles on teh-hippo speculative "
                          "H6181-family .ksy grammar (const.SPECULATIVE_H6181_FAMILY_SKUS); "
                          "counted inside evidenced-wired/explicit as wiring only, "
                          "not exact-SKU APK proof and not hardware-verified; "
                          "A3 companion uploads unwired, raw brightness range "
                          "unqualified, selector-only scenes/music"},
        "speculative_grammar_port": {"value": len(SPECULATIVE_GRAMMAR_PORT),
            "models": SPECULATIVE_GRAMMAR_PORT,
            "derivation": "explicit EXPERIMENTAL profiles on teh-hippo speculative "
                          ".ksy grammars (const.SPECULATIVE_GRAMMAR_PORT_SKUS); "
                          "counted inside evidenced-wired/explicit as wiring only, "
                          "not exact-SKU APK proof and not hardware-verified; "
                          "effect/music companion uploads, native settings and "
                          "installation writes unwired; selector-only scenes"},
        "teh_hippo_richer_not_ported": {"value": len(TEH_HIPPO_RICHER_NOT_PORTED),
            "models": TEH_HIPPO_RICHER_NOT_PORTED,
            "derivation": "cannot-do handoff item 1; richer features not claimed, current "
                          "basic/explicit rows kept"},
        "known_richer_not_ported_in_code": {
            "models": sorted(light_family.KNOWN_RICHER_EVIDENCE_NOT_PORTED),
            "derivation": "light_family_protocol.KNOWN_RICHER_EVIDENCE_NOT_PORTED"},
        "sensor_boundary_rows": {"value": len(sensor_family.SOURCE_ONLY_BOUNDARIES),
            "derivation": "sensor_family_protocol.SOURCE_ONLY_BOUNDARIES (SKU+feature rows, "
                          "incl. feature-only gaps on otherwise-live SKUs)"},
        "tests": {"test_files": len(test_files), "test_methods": test_methods,
                  "derivation": "staging tests/test_*.py, `(async )?def test` count at generation time (drifts as tests are added); offline, not hardware proof"},
        "arithmetic_check": (
            f"{len(evidenced_wired)} evidenced-wired + {len(catalogue)} catalogue-basic + "
            f"{len(no_live_local)} no-live-local = {len(known_skus)} known SKUs; "
            f"+ {len(ALIAS_TOKENS)} alias token = {len(known_tokens)} tokens"),
    }

    # ------------------------------------------------------------- matrix rows
    sections: list[tuple[str, list[tuple]]] = []

    rows = []
    for sku in explicit:
        kw = profiles[sku]
        q = str(kw.get("support_quality", "EXPERIMENTAL")).lower()
        blocker = "hardware-unproven" if sku not in HARDWARE_VERIFIED else "— (hardware-verified RGB + 5000 K)"
        if q == "source_derived":
            blocker = "source-derived sibling profile, no exact-SKU serializer trace; hardware-unproven"
        elif q == "experimental":
            blocker = "experimental profile; hardware-unproven"
        if sku in SPECULATIVE_GRAMMAR_PORT:
            blocker = ("experimental speculative teh-hippo .ksy grammar port "
                       "(not exact-SKU APK proof); hardware-unproven; effect/music "
                       "companion uploads, native settings and installation "
                       "writes unwired; selector-only scenes")
        elif sku in SPECULATIVE_H6181_FAMILY:
            blocker = ("experimental speculative H6181-family grammar (.ksy, "
                       "not exact-SKU APK proof); hardware-unproven; A3 "
                       "companion uploads unwired; raw brightness range "
                       "unqualified; selector-only scenes/music")
        elif sku == "H7029":
            blocker += ("; configured counts 8/16/23/24 from speculative "
                        "shared H7020 grammar, per-profile only")
        elif sku in TEH_HIPPO_RICHER_NOT_PORTED:
            blocker += "; richer teh-hippo profile not ported"
        evidence = (
            "teh-hippo speculative .ksy grammar port; "
            "not exact-SKU APK serializer proof"
            if sku in SPECULATIVE_H6181_FAMILY or sku in SPECULATIVE_GRAMMAR_PORT
            else "Brady-Woods govee-ble-local 1.8.0 exact generated row "
                 "(app_traced, goods 69, pact (2,1) only); "
                 "r16d0_protocol.py"
            if sku == "R16D0"
            else LIGHT_EVIDENCE
        )
        if sku == "R16D0":
            blocker = ("experimental app-traced profile; hardware-unproven; "
                       "scenes gated off (no exact scene catalogue)")
        rows.append((sku, f"{light_capabilities(kw)} [{q}]",
                     evidence + (f"; grammar {kw['command_grammar']}" if kw.get("command_grammar") else ""),
                     "BLE", "const.py MODEL_PROFILES + coordinator/light entities",
                     "tests/test_lights_gaps.py, test_light_family_protocol.py, test_packaging.py",
                     blocker))
    sections.append((f"Explicit BLE light profiles ({len(rows)}) — evidenced-wired", rows))

    fam_by_model = {m: f for f in appliance_family.FAMILIES for m in f.models}
    rows = []
    for sku in appliances:
        fam = fam_by_model[sku]
        caps = "power" + (("; " + ", ".join(fam.capabilities)) if fam.capabilities else " only")
        if sku in sets["KETTLE_TEMPERATURE_MODELS"]:
            caps += "; real-time temperature read"
        if sku in ice:
            caps += "; work status"
        blocker = ("family-serializer inheritance by APK SKU-list registration, not per-model "
                   "verified; hardware-unproven" + (f"; gate: {fam.gates}" if fam.gates else ""))
        if fam.verdict.value != "implementable":
            blocker = f"beyond-power insufficient evidence ({fam.gates}); power only" + \
                      (" + rhythm write" if sku == "H7149" else "")
        rows.append((sku, caps, f"APK {fam.apk_package}; " + "; ".join(fam.evidence),
                     "BLE", "const.py SIMPLE_POWER/ICE sets + appliance_family_protocol.py FAMILIES "
                            "+ appliance entities",
                     "tests/test_appliance_family_protocol.py, test_appliance_entities.py, "
                     "test_appliances_gaps_20261213.py", blocker))
    sections.append((f"Appliances ({len(rows)}) — evidenced-wired (family inheritance flagged)", rows))

    rows = []
    for sku in plugs:
        cap = plug.MODEL_CAPABILITIES[sku]
        caps = f"{cap.outlets}-outlet switch ({cap.switch_style})"
        if cap.energy:
            caps += "; electric reading (power/voltage/current/energy/PF, units source-derived)"
        if sku == "H5089":
            caps += "; total switch, night-light on/off+value, child lock"
        if sku == "H5083":
            caps += "; encrypted BLE session"
        if sku in plug.CHILD_LOCK_MODELS and sku != "H5089":
            caps += "; child lock"
        blocker = "hardware-unproven"
        if cap.verdict == "source_derived":
            blocker = "source-derived sibling strip, hardware-unproven (discovery/pairing/each outlet unverified)"
        if cap.verdict == "implementable_matter_gated":
            blocker = "Matter-preferred (app version-gated intercept); BLE wired, hardware-unproven"
        rows.append((sku, caps, f"APK {cap.evidence}", "BLE" + (" / Matter-preferred" if sku in plug.MATTER_PREFERRED_PLUG_MODELS else ""),
                     "const.py PLUG_MODELS + plug_protocol.py MODEL_CAPABILITIES + switch entities",
                     "tests/test_plug_protocol.py, test_plug_discovery_matter_card.py", blocker))
    sections.append((f"Plugs / power strips ({len(rows)}) — evidenced-wired", rows))

    sensor_sets = [
        ("climate advertisement (temp/humidity/battery)", sensor.PASSIVE_CLIMATE_SENSOR_MODELS),
        ("meat probe advertisement", sensor.PASSIVE_PROBE_SENSOR_MODELS),
        ("environment advertisement (PM2.5/CO2)", sensor.PASSIVE_ENVIRONMENT_SENSOR_MODELS),
        ("dual-probe advertisement", sensor.PASSIVE_DUAL_PROBE_SENSOR_MODELS),
        ("six-probe advertisement", sensor.PASSIVE_SIX_PROBE_SENSOR_MODELS),
        ("six-probe meat thermometer advertisement (probe temp/high/low, "
         "connected/alarm, base battery)", sensor.PASSIVE_H5610_SENSOR_MODELS),
        ("multi-sensor advertisement", sensor.PASSIVE_MULTI_SENSOR_MODELS),
        ("presence occupancy/motion advertisement", sensor.PASSIVE_PRESENCE_SENSOR_MODELS),
        ("encrypted-event advertisement (motion/window/vibration/buttons/pressure)",
         sensor.PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS),
        ("family advertisement slots (sub-sensors)", sensor.PASSIVE_FAMILY_SENSOR_MODELS),
    ]
    rows = []
    for cap, models in sensor_sets:
        for sku in sorted(models):
            if sku in pool_parser_only:
                continue  # gateway-live, row in the gateway section
            blocker = "hardware-unproven"
            if sku == "H5129":
                blocker = ("UNVERIFIED diagnostic: APK says Outdoor Motion Sensor, community parses "
                           "climate; neither proven — needs raw advertisement capture")
            if sku == "H5107":
                blocker = "advertisement slots live; status/warning live via a gateway entry (see gateway section)"
            if sku == "H5127":
                blocker = "occupancy/motion live; presence extras IoT/source-only (see feature gaps)"
            evidence = (
                "homebridge-govee 11.41.1-beta.17 + APK "
                "BcDeviceInfoParseUtil H5610 parser; h5610_protocol.py"
                if sku == "H5610" else SENSOR_EVIDENCE
            )
            rows.append((sku, cap, evidence, "BLE advertisement",
                         "sensor_protocol.py PASSIVE_* + passive_sensor_coordinator.py",
                         "tests/test_sensor_entities.py, test_sensor_gap_boundaries.py", blocker))
    sections.append((f"Passive BLE sensors live ({len(rows)}) — evidenced-wired", rows))

    # Gateway entries + gateway-mediated leaves (batch 2): the only
    # evidenced-wired SKUs whose live path is a gateway entry, not
    # their own advertisement/profile.  Hardware-unproven throughout.
    rows = []
    gateway_caps = {
        "H5042": "BLE gateway entry (manual address + model); enumerates sub-devices, per-sno reads",
        "H5043": "BLE gateway entry (manual address + model); enumerates sub-devices, per-sno reads",
        "H5044": "BLE gateway entry (manual address + model); enumerates sub-devices, per-sno reads",
        "H5151": "legacy-GATT gateway-info entry (manual address + model); compose reads, no sub-device enumeration",
        "H5058": "water-leak sub-device via gateway (leak contacts + battery)",
        "H5059": "water-leak sub-device via gateway (leak contacts + battery)",
        "H5830": "water-leak sub-device via gateway (leak contacts + battery)",
        "H5109": "pool thermometer sub-device via gateway (temp + warning range)",
        "H5310": "pool thermometer sub-device via gateway (temp)",
    }
    for sku in gateway_live:
        rows.append((sku, gateway_caps[sku],
                     "7.6.21 base2light read controllers (Compose4ReadH5107/H5109/H5310, "
                     "gateway sub-device enumeration) + apk_trace_protocol.py pure parsers",
                     "BLE gateway",
                     "gateway_coordinator.py + gateway_protocol.py",
                     "tests/test_gateway_acquisition_v068.py",
                     "hardware-unproven; advertised gateway name unproven (manual entry only); "
                     "0xAC continuation framing capture-unproven; steady-state poll safety unproven; "
                     "blocked-gateway records + H5901 fail-safe checklist: gateway_blocked.py"
                     + ("; H5901/unknown sub-device types read as uninterpreted, no entities"
                        if sku in gateway_models else "")))
    sections.append((f"Gateway entries + gateway-mediated leaves ({len(rows)}) — evidenced-wired", rows))

    rows = [(sku, "meat thermometer local BLE (register map, ack+readback writes)",
             "uncle APK investigation H5196/H5199 controller map; h5199_ble_protocol.py",
             "BLE GATT 1910/2b11", "h5199_coordinator.py + h5199_entities.py",
             "tests/test_investigation_batch2_v068.py", "experimental; hardware-unverified")
            for sku in meat_ble]
    sections.append((f"Meat-probe local BLE ({len(rows)}) — evidenced-wired", rows))

    rows = [(sku, "basic power/brightness/static colour [catalogue-derived]",
             "portable/Homebridge catalogue equivalence; localSkuComponentConfigs presence is "
             "app-local config, not wire proof (7.7.10 catalogue supplementary)",
             "BLE", "const.py _LEGACY_GENERIC_RGB_MODELS -> MODEL_PROFILES",
             "tests/test_light_family_protocol.py, test_packaging.py",
             "no per-model wire proof; scene/music/segment/CT/status refused"
             + ("; richer teh-hippo layout known, not ported" if sku in TEH_HIPPO_RICHER_NOT_PORTED else ""))
            for sku in catalogue]
    sections.append((f"Catalogue-derived basic lights ({len(rows)}) — live in code, NOT supported/evidenced", rows))

    boundary = sensor_family.SOURCE_ONLY_BOUNDARIES
    rows = []
    for sku in no_live_local:
        feats = [v for (m, _), v in boundary.items() if m == sku]
        if feats:
            v = feats[0]
            rows.append((sku, v.feature, v.evidenced, "none local",
                         "sensor_family_protocol.py SOURCE_ONLY_BOUNDARIES/SENSOR_GAP_MODELS (refusal guard)",
                         "tests/test_sensor_gap_boundaries.py",
                         f"missing: {v.missing}; capture: {v.capture_needed}"))
        else:
            route, blocker = EXTRA_NO_LIVE_LOCAL[sku]
            rows.append((sku, "whole-device local control",
                         "see docs/SUPPORT.md / EVIDENCE-LEDGER.md / cannot-do handoff",
                         route, "refusal guard / boundary registry (no live wiring)",
                         "tests/test_sensor_gap_boundaries.py, test_apk_trace_protocol.py, test_cloud_lane.py",
                         blocker))
    sections.append((f"No live local path ({len(rows)}) — evidenced/catalogued, not locally wired", rows))

    # Feature-only gaps on otherwise-live SKUs + route-level rows (not additive).
    rows = []
    for (sku, feature), v in sorted(boundary.items()):
        if sku in no_live_local:
            continue
        rows.append((sku, feature, v.evidenced, "none local (feature)",
                     "sensor_family_protocol.py SOURCE_ONLY_BOUNDARIES (ingest/refusal only)",
                     "tests/test_sensor_gap_boundaries.py",
                     f"missing: {v.missing}; capture: {v.capture_needed}"))
    rows += [
        ("H7106/H7112", "beyond power (mode/gear)", "APK mode bean/UI only, no controller serializer in extract",
         "none local (feature)", "appliance_family_protocol.py verdict insufficient_evidence",
         "tests/test_appliance_family_protocol.py", "APK trace or hardware capture"),
        ("H7149", "beyond power/rhythm write (read/auto)", "rhythm write in dex5; read/auto outside extract",
         "none local (feature)", "appliance_family_protocol.py", "tests/test_appliance_family_protocol.py",
         "APK serializer trace/capture"),
        ("H5089", "night-light RGB colour; wake/sleep semantics",
         "switch/value traced (33 1B); RGB layout not in extract, lasswellt RGB is account/AWS",
         "none local (feature)", "plug_protocol.py (switch/value only)",
         "tests/test_plug_protocol.py", "BLE capture colouring night light + wake/sleep timers, firmware"),
        ("H60B0", "whole-light CT/music", "bottom-zone CT, top-zone ripple, music preset select wired; "
         "whole-light CT/music not claimed (SUPPORT.md) — README/SUPPORT wording to reconcile",
         "BLE (zone/preset only)", "const.py + community_ports_protocol.py H60B0_MUSIC_EFFECTS",
         "tests/test_community_family.py", "onboard-mic music activation grammar unproven; do not confuse preset select with phone audio"),
        ("H6022", "LAN matrix scenes + music presets", "dvdavd captures/builders, gated H6022 only",
         "LAN ptReal", "lan_h6022_protocol.py + lan_coordinator.py",
         "tests/test_sensor_lan_protocol.py", "per-model/firmware acceptance hardware-unproven; other models' LAN music not exposed"),
        (f"{len(catalogue)} catalogue lights", "scene/music/segment/CT/status",
         "catalogue equivalence does not establish shared semantics",
         "none local (feature)", "const.py command_operations restriction",
         "tests/test_light_family_protocol.py", "per-family serializer evidence + fixtures"),
        ("teh-hippo richer profiles", "full parity (scene/music/effect/status)",
         "upstream teh-hippo profiles need grammars/catalogues/fields this tree lacks; "
         "H1771/H1AB2/H705A/H607C wired experimental speculative (batch 1); A3 effect/music companion uploads unwired",
         "none local (feature)", "current basic/explicit/experimental rows kept",
         "tests/test_light_family_protocol.py", "upstream-core parity batch + per-model hardware reports"),
        ("LAN lights (registry)", "whole-light + ptReal segments/scenes where listed",
         "official LAN UDP JSON; CmdPtReal Base64 frames (7.6.21 cited); external govee-local-api registry (not in tree)",
         "LAN", "lan_coordinator.py + lan_capabilities.py (no in-tree SKU registry)",
         "tests/test_sensor_lan_protocol.py, test_lifecycle_matrix.py",
         "registry size/overlap not countable from staging; unknown SKU on/off only; per-model ptReal acceptance unproven; LAN razer/DreamView not implemented"),
        ("Cloud devices (capability-based)", "entities only from reported capabilities",
         "Developer API capability reporting; no fixed model list, no account dump in evidence for gap models",
         "cloud", "cloud_api.py entity_specs()",
         "tests/test_cloud_lane.py", "API-key only; Bluetooth-only never appears; leak state not delivered; H601F zones optimistic"),
        ("Matter models", "basic control via HA Matter integration",
         "CSA records claimed in research; certification != HA behaviour; revision-dependent",
         "Matter (route only, 0 implemented here)", "setup guidance + plug basic suppression",
         "tests/test_plug_discovery_matter_card.py", "LAN basic suppression / reliable same-device detection not implemented"),
    ]
    sections.append(("Feature-only gaps + route-level rows (overlap SKU rows; NOT additive)", rows))

    return counts, sections, {
        "explicit": explicit, "catalogue": catalogue, "appliances": appliances,
        "plugs": plugs, "sensors_live": sensors_live, "no_live_local": no_live_local,
        "known_skus": known_skus, "evidenced_wired": evidenced_wired,
    }


def render(counts, sections) -> str:
    c = counts
    lines = [
        "# Govee Connect — APK-backed coverage matrix",
        "",
        "Generated by `tools/generate_coverage_matrix.py` from code catalogues; do not hand-edit counts. Regenerate after catalogue changes; `tests/test_coverage_matrix.py` pins the headline arithmetic.",
        "Scope: products in / controlled by the supplied APK evidence (7.6.21 principal,",
        "older code + 7.7.10 resources supplementary). Catalogue presence is not local",
        "protocol evidence. Phone-dependent audio/video and app UI/social/editor workflows",
        "are excluded; device-executed features (e.g. H60B0 onboard mic/music) are in scope.",
        "",
        "## Headline counts",
        "",
        "| Bucket | Count | Basis |",
        "|---|---:|---|",
        f"| APK catalogue SKUs, 7.6.21 assets | {c['apk_catalogue_reported_only']['apk_7_6_21_skus']} | verified by recount of docs/APK-SCOPE-INVENTORY.csv |",
        f"| APK catalogue SKUs, 7.7.10 | {c['apk_catalogue_reported_only']['apk_7_7_10_skus']} | census recount |",
        f"| APK catalogue SKUs, union of accessible versions | {c['apk_catalogue_reported_only']['apk_union_skus']} | census rows |",
        f"| Staging names of 7.6.21 SKUs | {c['apk_catalogue_reported_only']['staging_names_of_7_6_21']} / 655 | reported; {c['apk_catalogue_reported_only']['apk_unnamed_in_staging']} unnamed, mostly R* retail variants — cannot be listed from staging evidence |",
        f"| Known model tokens (named universe) | {c['known_model_tokens']['value']} | {c['known_skus']['value']} SKUs + B5178 alias token |",
        f"| Evidenced-wired live | {c['evidenced_wired_live']['value']} | {c['evidenced_wired_live']['derivation']} |",
        f"| Catalogue-derived basic lights (live, not supported) | {c['catalogue_derived_basic_lights']['value']} | {c['catalogue_derived_basic_lights']['derivation']} |",
        f"| No live local path | {c['no_live_local_path']['value']} | {c['no_live_local_path']['derivation']} |",
        f"| Hardware-verified | {c['hardware_verified']['value']} | H613E only (RGB + 5000 K) |",
        f"| Offline tests | {c['tests']['test_methods']} methods / {c['tests']['test_files']} files | not hardware proof |",
        "",
        f"Arithmetic: {c['arithmetic_check']}.",
        "",
        "## Methodology",
        "",
        "- Keyed by SKU + capability. One row per SKU in the family tables; feature-only",
        "  gaps on otherwise-live SKUs and route-level rows (LAN/cloud/Matter) are separate",
        "  and explicitly non-additive.",
        "- Dedupe: B5178 is an advertisement alias of H5178 (token, not SKU). Retail/R*",
        "  codes are distinct SKUs only where evidenced (R5112 wired, R5044 gap); the 82",
        "  unnamed APK SKUs (mostly R*) are not assumed equivalent to H* siblings.",
        "- SKU totals are not support totals: 655 catalogue SKUs != 655 supported devices.",
        "  Recorded separately per row: catalogue presence, parser/serializer evidence,",
        "  live transport/entity wiring, hardware verification (H613E only).",
        "- No assumed BLE: gateway leaves (leak/contact/motion/pool) are not claimed",
        "  directly acquirable; needBle=false leaves and binding-flow gateway reads are",
        "  not steady-state local support. Pure grammars (leak/gateway/H5901/H5127/H5129/",
        "  H5089 wake-sleep/H6138) do not by themselves create a live path.",
        "- Evidenced-wired includes flagged weaker rows: 3 source-derived (H5161/H617F/",
        "  H618C), experimental light profiles (incl. the 4 speculative H6181-family",
        "  rows H6138/H6139/H6159/H6182, counted as wiring only), "
        f"{c['appliances']['beyond_power_family_inherited']} appliance",
        "  family-inherited models, and H5129 unverified diagnostic climate.",
        "  It is a wiring count, not a works count.",
        "- LAN (external govee-local-api registry), cloud (capability-based) and Matter",
        "  (route to HA, 0 implemented) have no in-tree SKU list and are never added to",
        "  SKU totals (double-counting).",
        "- Sources: staging const.py / sensor_protocol.py / sensor_family_protocol.py /",
        "  appliance_family_protocol.py / plug_protocol.py / light_family_protocol.py /",
        "  apk_trace_protocol.py / lan_capabilities.py; docs/EVIDENCE-LEDGER.md,",
        "  docs/LOCAL-SUPPORT-INVENTORY.md, docs/SUPPORT.md; COVERAGE-AUDIT-2026-12-13.md;",
        "  cannot-do handoff 2026-12-13 (incl. v0.6.6 update).",
        "",
        "## Reconciliation notes",
        "",
        f"- No-live-local is {c['no_live_local_path']['value']} by code "
        f"arithmetic ({c['evidenced_wired_live']['value']} + "
        f"{c['catalogue_derived_basic_lights']['value']} + "
        f"{c['no_live_local_path']['value']} = "
        f"{c['known_skus']['value']} SKUs).",
        "  APK asset census (docs/APK-SCOPE-INVENTORY.csv, reviewer-supplied",
        "  2026-12-13) verifies 655/662/664 and H1880 membership in both",
        "  versions (restored to the required list); B5023 is absent from",
        "  the census and excluded from required counts (guard retained);",
        "  H5210 is in 7.7.10 assets (supplementary) and stays in scope.",
        "- H5089 night-light switch/value + total switch + child lock are wired",
        "  (targeted APK smali trace, cmd 0x1B); steady night-light colour",
        "  and wake/sleep enable toggles are wired experimental",
        "  (read-merge-write, hardware-unproven; see SUPPORT.md).",
        "- H60B0 onboard music preset select is wired (built-in microphone,",
        "  not phone-audio music mode); whole-light colour temperature is",
        "  not claimed (bottom-zone number only).",
        f"- Light profiles total {c['light_profiles_total']['value']} "
        f"({c['explicit_light_profiles']['value']} explicit + "
        f"{c['catalogue_derived_basic_lights']['value']} catalogue-basic).",
        "",
    ]
    for title, rows in sections:
        lines += [f"## {title}", "", table(rows), ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--staging", default=os.environ.get(
        "GOVEE_STAGING", str(pathlib.Path(__file__).resolve().parent.parent)))
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    staging = pathlib.Path(args.staging)
    out = pathlib.Path(args.out) if args.out else staging / "docs"
    out.mkdir(parents=True, exist_ok=True)
    counts, sections, _ = build(staging)
    (out / "counts.json").write_text(json.dumps(counts, indent=2) + "\n")
    (out / "COVERAGE-MATRIX.md").write_text(render(counts, sections))
    print(f"staging {staging} version {counts['staging_version']}")
    print(counts["arithmetic_check"])
    print(f"evidenced-wired {counts['evidenced_wired_live']['value']}  "
          f"catalogue-basic {counts['catalogue_derived_basic_lights']['value']}  "
          f"no-live-local {counts['no_live_local_path']['value']}  "
          f"hardware-verified {counts['hardware_verified']['value']} (H613E)")
    print(f"wrote {out/'COVERAGE-MATRIX.md'} and {out/'counts.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
