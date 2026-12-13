"""Regenerate the v0.6.8 device-coverage snapshot from THIS tree.

Batch-3 repair (2026-12-13): the previous builder hardcoded another
checkout's absolute paths (``coverage-0.6.8/work/repo`` etc.) and
asserted the pre-queue registry shape (44 explicit + 396 catalogue,
664 rows), so it could not run against the current tree at all.
This version:

- resolves the repo from its own location (``docs/coverage-v0.6.8/``
  -> repo root is two parents up); ``--repo``/``--out`` override;
- extracts registries fresh from the tree it runs in: light profiles
  (declared + unknown-identity resolution via ``const.device_profile``),
  appliance/plug/sensor/gateway registries, recorded LAN table;
- scope is the APK census (``docs/APK-SCOPE-INVENTORY.csv``, 664
  SKUs) plus H713D, whose exact-SKU reference is the supplemental
  APK ``h7135/pact/Support.java:38`` -- 665 rows, matching the
  remaining-implementation queue;
- CARRIED-FORWARD data, labelled as such in the output: product
  names (the census CSV has none; taken from the previous snapshot
  CSV in the output directory) and installed-dependency LAN feature
  bits + segment counts (govee-local-api is not installed here;
  bits from the tracked hermetic fixture
  ``tests/fixtures/coverage_details_v068_lan_dependency.json``,
  segment counts parsed from the previous snapshot's LAN text).
  A fresh raw-APK re-export / installed-dependency read would
  re-derive both; nothing here re-derives them;
- no HA startup, account, network or device I/O.  Pure modules are
  loaded by file path under a stub package.

``--check`` regenerates in memory and exits non-zero if the CSV/MD
on disk differ (drift detection); it writes nothing.
"""
from __future__ import annotations

import argparse
import ast
import csv
import dataclasses
import io
import json
import pathlib
import re
import sys
import types
from collections import Counter

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
DEFAULT_REPO = SCRIPT_DIR.parents[1]
CSV_NAME = "Govee-v0.6.8-Device-Coverage.csv"
MD_NAME = "Govee-v0.6.8-Device-by-Device-Coverage.md"
SUPPLEMENTAL = {
    # sku: (product_name, apk_asset_evidence) -- exact-SKU reference
    # outside the 7.6.21/7.7.10 asset census.
    "H713D": (
        "H713D heater (exact SKU in supplemental APK Support class)",
        "supplemental older executable:"
        "dex5-decompiled/sources/com/govee/h7135/pact/Support.java:38",
    ),
}
GATEWAY_MODELS = frozenset({"H5042", "H5043", "H5044", "H5151"})
MEAT_BLE_MODELS = frozenset({"H5196", "H5199"})
GATEWAY_LEAF_MODELS = frozenset({"H5058", "H5059", "H5830", "H5109", "H5310"})
# Named teh-hippo richer-profile parity gaps still not ported in full
# (H6138/H6139/H6159/H6182/H7029 left this list when their explicit
# experimental profiles landed; their remaining gaps are row text).
PARITY = frozenset(
    "H1771 H1A43 H1AB2 H6020 H605C H607C H6093 H60B2 H6117 H6127 "
    "H612A H617E H617F H618A H619A H61E5 H705A H70C2 H8604".split()
)
EXTRA = {
    "H60B0": ("onboard music presets; top/side/bottom power; bottom-zone Kelvin; ripple speed",
              "Preset/zone state optimistic; music readback and remaining device-resident custom/palette features unresolved; onboard-microphone music activation/readback untraced"),
    "H6022": ("LAN-only matrix scene services and music presets",
              "Matrix/music physical acceptance not verified here"),
    "H601F": ("conditional CLOUD segmented zones: main 6, ring 0-5; optimistic",
              "Matter-only local route; no Matter transport in tree; cloud zones do not resolve local gap"),
    "H1250": ("", "Local zone/caller route unresolved (ignores LAN ptReal); dead cloud main/background toggles suppressed; do not guess account/AWS frames"),
    "H1880": ("", "APK-listed projector; no exact dedicated local whole-device serializer/caller established; generic row is not proven projector support"),
    "H5081": ("", "AWS-only (Wi-Fi, no BLE radio evidenced); no proven implemented local plug transport/protocol"),
    "H5901": ("SNO gateway status parser wired via H5044; guarded opt-in valve path default-refuse",
              "Physical fail-safe/direct-BLE session unproven; never operated in tests"),
    "H5054": ("", "RF leaf; no direct BLE path established; gateway-local/RF acquisition absent"),
    "H5127": ("occupancy/motion advertisements; pure settings/status grammar separate",
              "Settings/extras acquisition and entity wiring incomplete; do not count pure setters as live controls"),
    "H5129": ("legacy temperature/humidity/battery entities only UNVERIFIED diagnostic; pure motion-settings grammar",
              "APK says Outdoor Motion Sensor: motion acquisition unresolved; climate interpretation not proven; no valid motion coverage claim"),
    "H5107": ("live dual-slot sub-sensor advertisements; gateway status/warning ingest parsers",
              "Gateway status/warning acquisition missing; advertise live subset separately"),
    "H5089": ("two outlets, total switch, night-light on/value (number entity wired), child lock; pure wake/sleep helpers",
              "Steady RGB + wake/sleep wired experimental; Kelvin range/scene payloads unresolved"),
    "H5086": ("energy/current/voltage/power; child lock; indicator not-disturb switch (AA 16 readback-gated); electric notification parsing",
              "Energy/runtime units and real-load readings unverified; power-warning 0x27 write-only, refused"),
    "H7106": ("", "Beyond-power appliance layout insufficient; do not infer sibling controls"),
    "H7112": ("", "Beyond-power appliance layout insufficient; mode bean is not a write serializer"),
    "H7149": ("rhythm write per family path", "Beyond evidenced power/rhythm functions unresolved"),
    "H5210": ("", "7.7.10 resource-listed; no exact local advertisement/GATT parser established"),
    "H5610": ("advertisement parser wired experimental (beta.17 + APK, six probes)", "Hardware acceptance unproven"),
    "R16D0": ("exact pact-(2,1) profile wired experimental (Brady-Woods 1.8.0 row)", "Scenes gated off (no exact catalogue); hardware unproven; not H6076 alias"),
}
for _sku in ("H5040", "H5041", "R5044"):
    EXTRA[_sku] = ("some pure gateway enumeration/read/parse helpers; not a live gateway entry",
                   "Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing")
for _sku in ("H5192", "H5194"):
    EXTRA[_sku] = ("", "AWS IoT ptReal pull route pinned; no AWS IoT account transport in tree; not direct BLE")
for _sku in sorted(MEAT_BLE_MODELS):
    EXTRA[_sku] = ("local BLE meat-probe stack wired experimental (register map, ack+readback)",
                   "Hardware acceptance unproven; advertised identity/session on real firmware")
for _sku in ("H5023", "H5024", "H5026"):
    EXTRA[_sku] = ("", "No proven live local contact/motion acquisition; gateway/RF requirements unresolved; no generic light fallback")
for _sku in sorted(GATEWAY_MODELS):
    EXTRA[_sku] = ("gateway coordinator/entity path present (framing assembler, stale-state invalidation, type-12 unknown fixed 2026-12-13)",
                   "Hardware acquisition unproven; byte-3/single-packet framing form untraced and refused")
for _sku in sorted(GATEWAY_LEAF_MODELS):
    EXTRA[_sku] = ("gateway-mediated leaf path present, not validated acquisition",
                   "Live gateway acquisition hardware-unproven; H5058 type-12 moisture unknown (never false)")


def _load_package(repo: pathlib.Path):
    """Load const + pure protocol modules under a stub package."""
    pkg_dir = repo / "custom_components" / "govee_connect"
    # Stub packages (never execute the integration __init__, which
    # imports HA).  music_semantics imports
    # custom_components.govee_connect.generated_protocol.* by absolute
    # name, so that alias must resolve to this tree too.
    for name, path in (("custom_components", repo / "custom_components"),
                       ("custom_components.govee_connect", pkg_dir)):
        if name not in sys.modules:
            stub = types.ModuleType(name)
            stub.__path__ = [str(path)]
            sys.modules[name] = stub
    # const -> music_semantics -> generated_protocol needs the
    # kaitaistruct runtime at import time; install a minimal double
    # only when the real one is absent (same approach as the tests).
    # The builder reads registries only; it never serializes frames.
    try:
        import kaitaistruct  # noqa: F401
    except ImportError:
        if "kaitaistruct" not in sys.modules:
            double = types.ModuleType("kaitaistruct")
            double.API_VERSION = (0, 11)
            double.__version__ = "0.11-builder-double"
            double.BytesIO = io.BytesIO

            class _Err(Exception):
                pass

            class _Stream:
                def __init__(self, io_):
                    self._io = io_

            double.KaitaiStructError = _Err
            double.ConsistencyError = _Err
            double.ValidationError = _Err
            double.ValidationNotEqualError = _Err
            double.ValidationGreaterThanError = _Err
            double.ValidationLessThanError = _Err
            double.ValidationNotAnyOfError = _Err
            double.ValidationExprError = _Err
            double.KaitaiStream = _Stream
            double.ReadWriteKaitaiStruct = object
            double.KaitaiStruct = object
            sys.modules["kaitaistruct"] = double
    import importlib

    return {name: importlib.import_module(f"custom_components.govee_connect.{name}")
            for name in ("const", "sensor_protocol", "sensor_family_protocol",
                         "appliance_family_protocol", "plug_protocol")}


def _appliance_logic(repo: pathlib.Path, appliance_family):
    """Reimplement appliance_features/controllable_modes from
    appliance_coordinator.py logic over the fresh family table
    (the coordinator itself imports HA and cannot load offline).
    Includes indicator_light (H7121), which the old builder missed.
    """
    pkg_dir = repo / "custom_components" / "govee_connect"
    tree = ast.parse((pkg_dir / "appliance_coordinator.py").read_text())
    consts = {}
    wanted = ("_KETTLE_MODE_TEMP_MODELS", "_AUTO_REFUSED_FAMILIES",
              "_GEAR_ONLY_FAMILIES", "_AUTO_HUMIDITY_MODELS",
              "_CHILD_LOCK_FAMILIES", "_AIR_STATE_FAMILIES", "_TIMER_FAMILIES")
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in wanted:
                value = node.value
                if isinstance(value, ast.Call) and getattr(value.func, "id", "") == "frozenset":
                    value = value.args[0]
                consts[node.targets[0].id] = set(ast.literal_eval(value))
    kettle_temp = consts["_KETTLE_MODE_TEMP_MODELS"]
    auto_refused = consts["_AUTO_REFUSED_FAMILIES"]
    gear_only = consts["_GEAR_ONLY_FAMILIES"]
    auto_hum = consts["_AUTO_HUMIDITY_MODELS"]
    child_lock = consts["_CHILD_LOCK_FAMILIES"]
    air_state = consts["_AIR_STATE_FAMILIES"]
    timer_fams = consts["_TIMER_FAMILIES"]
    insufficient = appliance_family.LocalVerdict.INSUFFICIENT

    def controllable_modes(model, plug_models):
        fam = appliance_family.family_for_model(model)
        if fam is None or fam.mode_write_pro is None:
            return ()
        if fam.family in ("humidifier_h7149", "purifier_h7126"):
            return ()
        if fam.family.startswith("kettle_"):
            return tuple(fam.modes) if model.strip().upper() in kettle_temp else ()
        modes = [m for m in fam.modes
                 if m != "custom" and not (m == "auto" and fam.family in auto_refused)]
        return () if modes == ["gear"] else tuple(modes)

    def appliance_features(model, plug_models):
        model = model.strip().upper()
        fam = appliance_family.family_for_model(model)
        if fam is None or model in plug_models:
            return frozenset()
        if fam.verdict is insufficient and fam.family != "humidifier_h7149":
            return frozenset()
        features = set()
        if "gear" in fam.modes or fam.family in gear_only:
            features.add("gear")
        if controllable_modes(model, plug_models):
            features.add("mode")
        if model in auto_hum:
            features.add("auto_humidity")
        if fam.family in ("heater_h7130", "heater_h7132", "heater_h7135"):
            features.add("constant_temp")
        if fam.family == "heater_h7133":
            features.add("constant_temp_read")
        if fam.family in child_lock:
            features.add("child_lock")
        if fam.family in ("fan_h7111", "fan_h7105"):
            features.add("shake")
        if fam.family in air_state or fam.family == "purifier_h7122":
            features.add("air_quality")
        if "filter_state" in fam.capabilities:
            features.add("filter")
        if "indicator_light" in fam.capabilities:
            features.add("indicator_light")
        if fam.family in timer_fams:
            features.add("timer")
        if fam.family in ("kettle_h7170", "kettle_h7171", "kettle_h7173", "ice_maker_h7172"):
            features.add("delay_start")
        if fam.family in ("kettle_h7170", "kettle_h7171", "kettle_h7173"):
            features.add("keep_warm")
        if model in kettle_temp:
            features.add("kettle_mode_temp")
        if fam.family == "ice_maker_h7172":
            features.add("ice_size")
        if "equipment_status" in fam.capabilities:
            features.add("equipment_status")
        if fam.family == "diffuser_h7161":
            features.add("h7161_custom")
        if fam.family == "heater_h7133":
            features.add("swing_leaf")
        if fam.family == "heater_h7130":
            features.update(("rotate", "not_disturb"))
        if fam.family == "humidifier_h7145":
            features.add("water_level")
        if fam.family == "dehumidifier_h7151":
            features.add("dehumidifier_state")
        if fam.family == "humidifier_h7140":
            features.add("gear_position")
        if model == "H7170":
            features.add("kettle_diy")
        return frozenset(features)

    return controllable_modes, appliance_features


def build_rows(repo: pathlib.Path, carried_csv: pathlib.Path | None):
    mods = _load_package(repo)
    const = mods["const"]
    sensor = mods["sensor_protocol"]
    sensor_family = mods["sensor_family_protocol"]
    appliance_family = mods["appliance_family_protocol"]
    plug = mods["plug_protocol"]
    controllable_modes, appliance_features = _appliance_logic(repo, appliance_family)

    # Census (fresh from tree) + supplemental exact-SKU row.
    members: dict[str, dict[str, set[str]]] = {}
    inv = repo / "docs" / "APK-SCOPE-INVENTORY.csv"
    for row in csv.DictReader(inv.open()):
        for ver in ("7.6.21", "7.7.10"):
            files = {f.strip() for f in row[ver + "_assets"].replace(";", ",").split(",") if f.strip()}
            if files:
                members.setdefault(row["sku"], {})[ver] = files
    assert len(members) == 664, len(members)

    # Carried-forward: product names + LAN segment counts from the
    # previous snapshot CSV; LAN feature bits from the tracked fixture.
    carried: dict[str, dict[str, str]] = {}
    if carried_csv is not None and carried_csv.exists():
        carried = {r["sku"]: r for r in csv.DictReader(carried_csv.open())}
    fixture = json.loads(
        (repo / "tests" / "fixtures" / "coverage_details_v068_lan_dependency.json").read_text())
    lan_bits: dict[str, int | None] = fixture["lan_dependency_features_by_sku"]
    recorded_lan = const.BATCH4_LAN_ROUTED_SKUS

    profiles = const.MODEL_PROFILES
    appliance_models = set(const.APPLIANCE_MODELS)
    plug_models = set(const.PLUG_MODELS)
    field_order = [f.name for f in dataclasses.fields(const.ModelProfile)]

    rows = []
    for sku in sorted(set(members) | set(SUPPLEMENTAL)):
        declared = profiles.get(sku)
        profile = declared
        revision_note = "No additional revision gate identified in profile metadata"
        if declared is not None:
            resolved = const.device_profile(sku, None, None)
            if resolved != declared:
                profile = resolved
                changed = [k for k in field_order
                           if getattr(declared, k) != getattr(resolved, k)]
                revision_note = (
                    "Identity unknown: conservative device_profile used; "
                    "revision-dependent fields=" + ", ".join(changed)
                    + "; eligible variants require actual firmware/hardware/Pact/string identity")
        family = appliance_family.family_for_model(sku)
        boundaries = [v for (model, _k), v in sensor_family.SOURCE_ONLY_BOUNDARIES.items()
                      if model == sku]
        ble, missing, source, kind = [], [], [], []
        if profile is not None:
            quality = profile.support_quality.value
            kind.append("catalogue-basic light" if quality == "catalogue-derived"
                        else f"explicit light profile ({quality})")
            operations = sorted(profile.command_operations or [])
            ble.append("profile-declared light commands: "
                       + (", ".join(operations) if operations
                          else "grammar-default operations (see exact profile flags)"))
            if profile.supports_rgb:
                ble.append("RGB")
            if profile.supports_color_temperature:
                ble.append(f"Kelvin {profile.min_color_temp_kelvin}-{profile.max_color_temp_kelvin}")
            if profile.supports_segment_writes:
                ble.append(f"segment RGB ({profile.segment_count})")
            if profile.supports_segment_brightness:
                ble.append("segment brightness")
            if profile.supports_segment_color_temperature:
                ble.append("segment Kelvin")
            if profile.supports_scenes:
                ble.append("scenes (profile qualified)")
            if profile.music_modes:
                ble.append("music presets: " + ", ".join(profile.music_modes))
            if profile.supports_video_mode:
                ble.append("device video modes: " + ", ".join(profile.video_modes or []))
            if profile.boolean_controls:
                ble.append("settings: " + ", ".join(sorted(profile.boolean_controls)))
            if profile.supports_power_on_behaviour:
                ble.append("power-on behavior")
            if profile.dreamview_operations:
                ble.append("device DreamView: " + ", ".join(sorted(profile.dreamview_operations)))
            if profile.support_qualification:
                ble.append("qualification: " + profile.support_qualification)
            source.append(f"const.MODEL_PROFILES[{sku}]")
            if quality == "catalogue-derived":
                missing.append("Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port")
            elif not profile.status_grammar and not profile.read_domains:
                missing.append("No profile status/read-domain declaration; do not call sent state observed")
            missing.append("Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features")
        if sku in appliance_models:
            kind.append("plug" if sku in plug_models else "appliance")
            if sku in plug_models:
                cap = plug.capability_for(sku)
                ble.append(f"authenticated outlet switching: {cap.outlets} outlet(s); extras="
                           + ", ".join(plug.plug_entity_keys(sku)))
                source.append("plug_protocol.capability_for / plug_entity_keys")
            else:
                ble.append("primary power")
                features = sorted(appliance_features(sku, plug_models))
                if features:
                    ble.append("wired appliance feature selector: " + ", ".join(features))
                modes = controllable_modes(sku, plug_models)
                if modes:
                    ble.append("mode choices: " + ", ".join(modes))
                if sku in const.ICE_MAKER_MODELS:
                    ble.append("ice-maker work status")
                if sku in const.KETTLE_TEMPERATURE_MODELS:
                    ble.append("water temperature")
                if family is not None and family.gates:
                    missing.append("family gate: " + family.gates)
                source.append("appliance_features / controllable_modes / appliance_protocol")
                missing.append("Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance")
            if family is not None:
                source.extend(family.evidence)
        if sku in sensor.PASSIVE_SENSOR_MODELS:
            kind.append("passive sensor")
            if sku in sensor.PASSIVE_CLIMATE_SENSOR_MODELS:
                ble.append("advertisement temperature/humidity/battery"
                           + (" (UNVERIFIED for this SKU)" if sku == "H5129" else ""))
            if sku in sensor.PASSIVE_PROBE_SENSOR_MODELS:
                ble.append(f"{sensor.probe_count(sku)} probe temperatures/high alarms (fields depend on received packets)")
                if sku == "H5198":
                    ble.append("probe low alarms")
                if sku == "H5191":
                    ble.append("ambient temperature")
            if sku in sensor.PASSIVE_ENVIRONMENT_SENSOR_MODELS:
                ble.append("temperature/humidity; " + ("CO2" if sku == "H5140" else "PM2.5"))
            if sku in sensor.PASSIVE_DUAL_PROBE_SENSOR_MODELS:
                ble.append("two probes/humidity/battery, rotating readings")
            if sku in sensor.PASSIVE_SIX_PROBE_SENSOR_MODELS:
                ble.append("six probe temperatures/battery, rotating pairs")
            if sku in sensor.PASSIVE_MULTI_SENSOR_MODELS:
                ble.append("role-keyed local/remote climate readings")
            if sku in sensor.PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS:
                event = {"H5121": "motion event", "H5123": "window binary state",
                         "H5124": "vibration event",
                         "H5130": "pressure binary state and press event"}.get(sku, "button press event")
                ble.append(f"encrypted advertisement {event}; battery")
                missing.append("Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit")
            if sku in sensor.ACTIVE_SCAN_MODELS:
                ble.append("active scan required")
            source.append("sensor_protocol registries; sensor.py/binary_sensor.py/event.py")
            if sku not in ("H5129", "H5109", "H5310"):
                missing.append("Read-only sensor path; no claim of device settings absent explicit settings wiring")
        if sku == "B5178":
            kind.append("passive sensor (advertisement alias of H5178)")
            ble.append("B5178 advertisement/product alias explicitly resolves to H5178 multi-sensor path")
            source.append("sensor_protocol alias resolution")
        if sku in GATEWAY_MODELS:
            kind.append("gateway coordinator (review-blocked: hardware unproven)")
            source.append("gateway_protocol.GATEWAY_MODELS / gateway_coordinator")
        if sku in GATEWAY_LEAF_MODELS:
            kind.append("gateway-mediated leaf (not validated acquisition)")
            source.append("gateway_coordinator leaf paths")
        if sku in EXTRA:
            done, todo = EXTRA[sku]
            if done:
                ble.append(done)
            missing.append(todo)
        if sku in PARITY:
            missing.append("Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity")
        if sku in ("H7101", "H7111"):
            missing.append("Encrypted fan identity/session and oscillation route conflicts still need physical validation")
        if sku in ("H1232", "H1252"):
            missing.append("Experimental masked ceiling writes optimistic; no evidenced segment readback; H1252-only CT/zone switches must not be assigned to H1232")
        if sku in ("H5160", "H5161"):
            missing.append("Pairing/authentication, three outlets, readback, reconnect/proxy/app coexistence need real-device verification")
        if not kind:
            kind.append("no dedicated BLE runtime registry")
            if not ble:
                ble.append("No dedicated BLE light/appliance/passive-sensor path found in runtime registries")
            missing.append("Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof")
        # LAN: installed-dependency bits carried from fixture;
        # recorded develop table fills exact SKUs, labelled.
        bits = lan_bits.get(sku)
        if bits is not None:
            available = ["power/status (controller)"]
            for bit, label in [(1, "RGB"), (2, "Kelvin"), (4, "brightness"),
                               (8, "segments"), (16, "scenes")]:
                if int(bits) & bit:
                    available.append(label)
            match = re.search(r"segment count=(\d+)",
                              carried.get(sku, {}).get("lan_declared", ""))
            seg = match.group(1) if match else "0"
            lantext = ("Declared by dependency (carried-forward bits/segment count): "
                       + ", ".join(available) + f"; segment count={seg}; "
                       "CONDITIONAL on firmware LAN API")
            source.append(f"govee-local-api GOVEE_LIGHT_CAPABILITIES[{sku}] (carried fixture)")
        elif sku in recorded_lan:
            features, segments, kelvin = recorded_lan[sku]
            available = ["power/status (controller)"]
            for bit, label in [(1, "RGB"), (2, "Kelvin"), (4, "brightness"),
                               (8, "segments"), (16, "scenes")]:
                if features & bit:
                    available.append(label)
            lantext = ("Recorded develop-table declaration (govee-local-api "
                       "develop @18aa5338, not installed-dependency proof): "
                       + ", ".join(available) + f"; segment count={segments}; "
                       f"Kelvin {kelvin[0]}-{kelvin[1]}; CONDITIONAL on firmware LAN API")
            source.append("const.BATCH4_LAN_ROUTED_SKUS (recorded develop table)")
        else:
            lantext = "No explicit SKU row in inspected LAN dependency; not proof device lacks LAN"
            missing.append("No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies")
        cloud = ("Unknown per SKU without Developer API capability response; "
                 "generic cloud code is conditional, NOT verified device coverage")
        if sku == "H601F":
            cloud = "Conditional segmented main/ring zones + reported normal light capabilities; no local zone equivalence"
        if sku in ("H5054", "H5058", "H5059", "H5830"):
            cloud = "Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here"
        hardware = ("Historical owner-verified RGB + approximately 5000 K only; "
                    "not every feature/transport/current release" if sku == "H613E"
                    else "Not independently hardware-verified in this project review; community provenance is separate")
        boundary_text = ", ".join(getattr(b, "feature", "") for b in boundaries)
        if boundary_text:
            missing.append("Acquisition boundary keys still registered: " + boundary_text)
        if sku == "H5129":
            bucket = "DISPUTED_SENSOR_MAPPING"
        elif sku in GATEWAY_MODELS:
            bucket = "GATEWAY_IMPLEMENTED_REVIEW_BLOCKED"
        elif sku in GATEWAY_LEAF_MODELS:
            bucket = "GATEWAY_LEAF_IMPLEMENTED_REVIEW_BLOCKED"
        elif sku in MEAT_BLE_MODELS:
            bucket = "WIRED_MEAT_BLE"
        elif sku in appliance_models:
            bucket = "WIRED_PLUG_OR_APPLIANCE"
        elif sku in sensor.PASSIVE_SENSOR_MODELS or sku == "B5178":
            bucket = "WIRED_PASSIVE_SENSOR"
        elif profile is not None:
            bucket = ("CATALOGUE_BASIC_BLE"
                      if profile.support_quality.value == "catalogue-derived"
                      else "EXPLICIT_BLE_LIGHT")
        elif bits is not None:
            bucket = "LAN_DECLARATION_ONLY"
        elif sku in EXTRA and EXTRA[sku][0]:
            bucket = "PURE_GRAMMAR_ONLY"
        else:
            bucket = "NO_DEDICATED_LOCAL_REGISTRY"
        if sku in SUPPLEMENTAL:
            name, evidence = SUPPLEMENTAL[sku]
            versions = "supplemental older executable"
        else:
            name = carried.get(sku, {}).get("product_name") or \
                "Unnamed in extracted category product entries"
            evidence = " | ".join(
                f"{ver}:{','.join(sorted(files))}"
                for ver, files in sorted(members[sku].items()))
            versions = ", ".join(sorted(members[sku]))
        rows.append(dict(
            sku=sku, product_name=name, apk_versions=versions,
            apk_asset_evidence=evidence, implementation_bucket=bucket,
            registry_kind="; ".join(kind), ble_implemented="; ".join(ble),
            revision_gate=revision_note, lan_declared=lantext,
            cloud_coverage=cloud,
            remaining_work="; ".join(dict.fromkeys(missing)),
            hardware_verification=hardware,
            code_evidence=" | ".join(source) or
            "No matching dedicated registry; see source-only boundary/APK assets"))
    assert len(rows) == 665 and len({r["sku"] for r in rows}) == 665
    return rows


def render_csv(rows) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def render_md(rows) -> str:
    counts = Counter(r["implementation_bucket"] for r in rows)
    lines = ["""# Govee v0.6.8 — device-by-device APK-scoped coverage

Regenerated 2026-12-13 (batch 3) from this tree's production registries
joined to the repo APK census (docs/APK-SCOPE-INVENTORY.csv: 664 SKUs)
plus H713D (supplemental APK Support class) = 665 rows.  Product names
and installed-dependency LAN feature bits/segment counts are
CARRIED FORWARD (previous snapshot CSV + tracked hermetic fixture),
labelled in each row; the census file has no product names and
govee-local-api is not installed in this sandbox, so a fresh raw-APK
re-export / installed-dependency read is still needed to re-derive
them.  Recorded develop-table LAN rows (const.BATCH4_LAN_ROUTED_SKUS)
are labelled separately and are not installed-dependency proof.
No account, radio, HA startup or device calls were used.

## Read this first

**No row means fully supported.** Implemented means code is present;
declared means a profile/dependency advertises it; pure/ingest-only
means no complete acquisition path. Complete per-device APK feature
parity has not been certified. A listing is not a protocol proof.
Hardware verification is independent: H613E has historical RGB/white
evidence only. Cloud is optional and not a substitute for local parity.
Phone-only audio/video DSP and app UI/social/editor work are excluded;
on-device microphone modes, stored scenes/palettes and hardware
settings are not excluded merely because the app configures them.

## Implementation buckets (not supported-device totals)

"""]
    lines += [f"- {k}: {v}\n" for k, v in sorted(counts.items())]
    lines += ["\n## Individual devices\n\n"]
    for row in rows:
        lines += [
            f"### {row['sku']} — {row['product_name']}\n\n",
            f"- APK: {row['apk_asset_evidence']}\n",
            f"- Implementation bucket: {row['implementation_bucket']}\n",
            f"- BLE/local code present: {row['ble_implemented']}\n",
            f"- Revision gate: {row['revision_gate']}\n",
            f"- LAN: {row['lan_declared']}\n",
            f"- Cloud: {row['cloud_coverage']}\n",
            f"- Still to finish/establish: {row['remaining_work']}\n",
            f"- Hardware evidence: {row['hardware_verification']}\n",
            f"- Code references: {row['code_evidence']}\n\n",
        ]
    return "".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=pathlib.Path, default=DEFAULT_REPO)
    parser.add_argument("--out", type=pathlib.Path, default=SCRIPT_DIR)
    parser.add_argument("--carried-csv", type=pathlib.Path, default=None,
                        help="previous snapshot CSV for carried names/segment counts "
                             "(default: <out>/" + CSV_NAME + ")")
    parser.add_argument("--check", action="store_true",
                        help="exit non-zero if on-disk CSV/MD differ; write nothing")
    args = parser.parse_args(argv)
    carried = args.carried_csv or (args.out / CSV_NAME)
    rows = build_rows(args.repo, carried)
    csv_text, md_text = render_csv(rows), render_md(rows)
    counts = Counter(r["implementation_bucket"] for r in rows)
    if args.check:
        drift = []
        for name, text in ((CSV_NAME, csv_text), (MD_NAME, md_text)):
            path = args.out / name
            if not path.exists() or path.read_text() != text:
                drift.append(name)
        print(json.dumps({"rows": len(rows), "buckets": dict(sorted(counts.items())),
                          "drift": drift}, indent=2))
        return 1 if drift else 0
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / CSV_NAME).write_text(csv_text)
    (args.out / MD_NAME).write_text(md_text)
    print(json.dumps({"rows": len(rows), "buckets": dict(sorted(counts.items()))},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
