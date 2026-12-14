#!/usr/bin/env python3
"""Generate the per-model APK verification CSV from the live code.

Offline, read-only w.r.t. the integration.  Enumerates every
implemented light profile (const.MODEL_PROFILES) plus the non-light
registries, exercises the production brightness/Kelvin builders, and
records an honest verification status per model/operation.  A model
being listed is not verification: catalogue-derived rows and rows
whose APK handler was not re-traced in this pass say so.

Usage: python3 tools/generate_apk_verification.py [--out PATH]
"""

from __future__ import annotations

import argparse
import csv
import importlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Reuse the offline test harness that stubs HA/kaitaistruct and loads
# the real modules under its gcp064 package alias.
import tests.test_effect_clear_production_path as _eff  # noqa: E402,F401

const = importlib.import_module("gcp064.const")
adapter = importlib.import_module("gcp064.generated_protocol_adapter")
light_commands = importlib.import_module("gcp064.light_commands")

COLUMNS = [
    "model", "revision_condition", "transport", "operation",
    "assigned_grammar", "transform", "APK_version", "APK_handler",
    "source_reference", "input_units", "wire_units", "raw_range",
    "conversion_rule", "advertised_range_step", "verification_status",
    "finding_id", "test_reference", "hardware_status", "remaining_blocker",
]

# Findings from the 2026-12-13 pass (see docs/APK-VERIFICATION-2026-12-13.md).
# APK 7.6.21 brightness evidence: NumUtil.calculateProgress formula,
# BrightnessConfig per-SKU versions (v0=20..254, v1=percent,
# v2=6..254, v3=40..254) and legacy family ranges.  Only
# unconditional, uncontradicted assignments were encoded.
FIXED_BRIGHTNESS = {
    "H613E",
    # Explicit profiles, legacy family + BrightnessConfig agree.
    "H6138", "H6139", "H613A", "H613B", "H613D", "H6159",
    # Catalogue rows, 6..254.
    "H6110", "H613C", "H613F", "H6141", "H6142", "H614A",
    "H6154", "H6195", "H6196",
    # Catalogue rows, 20..254.
    "H6085", "H6104", "H6105", "H6107", "H6109", "H6113", "H6114",
    "H6118", "H6129", "H6160", "H6165",
    "H6166", "H6185", "H6188", "H6194", "H7308", "H7310",
    "H7311", "H7312", "H7313", "H7315", "H7317", "H7318",
    # Catalogue rows, 40..254 and percent-passthrough.
    "H7001", "H7023", "H6086", "H6089", "H7022", "H7024",
}
FIXED_KELVIN = {"H613E"}
# Deep re-check 2026-12-14: H601C arbitrary Kelvin, zero companion
# off-grid (APK Bytes.A); H6145/H6146/H6147/H6171 goodsType-13
# conditional and H6184 goodsType-11 Telink-conditional reclassified
# from fixed/evidence-unavailable to unresolved.
FIXED_KELVIN_ZERO_COMPANION = {"H601C"}
FIXED_COMPANION = {"H6046", "H6097", "H7020", "H7025"}
UNRESOLVED_KELVIN_GRID = {"H6093"}
# Conditional (Telink/versionHard/pact) or directly conflicting APK
# brightness assignments; wire byte left unchanged on purpose.
UNRESOLVED_REGISTER = {
    "H6001", "H6046", "H6049", "H6053", "H6054", "H6102", "H6116",
    "H6117", "H6119", "H6125", "H6126", "H6127", "H614B", "H614E",
    "H615A", "H615B", "H615C", "H615D", "H6161", "H6163", "H6181",
    "H6182", "H7017", "H6145", "H6146", "H6147", "H6171", "H6184",
}


def _wire(packet: bytes, profile) -> bytes:
    return profile.outbound_transform(packet) if profile.outbound_transform else packet


def _brightness_row(model: str, profile, catalogue: set[str]) -> dict:
    samples = {}
    for percent in (1, 50, 100):
        packet = adapter.build_brightness(percent, model, profile=profile)
        samples[percent] = _wire(packet, profile)[2]
    transform = (
        profile.outbound_transform.__name__ if profile.outbound_transform else "none"
    )
    if model in FIXED_BRIGHTNESS:
        status = "fixed-and-fixture-tested"
        finding = "F-H613E-BRIGHTNESS" if model == "H613E" else "F-APK-BRIGHTNESS-REGISTER"
        handler = (
            "com/govee/h613839/sku/Sku.getBrightnessRange + Comm.makeBrightnessController4BleComm"
            if model == "H613E"
            else "BrightnessConfig per-SKU version and/or legacy family getBrightnessRange/calculateProgress caller"
        )
        source = (
            "7.6.21-1119 Sku.java:76-78; Comm.java:14-17; NumUtil.java:18-23"
            if model == "H613E"
            else "7.6.21-1119 BrightnessConfig$Config.smali clinit: H6110 put twice, v11 const-string L328 x0->z0->y2 v0 then register-reuse put L606-608 h2->Y0->f3 v2 (last wins, 6-254); NumUtil.java:18-24"
            if model == "H6110"
            else "7.6.21-1119 BrightnessConfig.java (per-SKU map); NumUtil.java:18-24; legacy family Sku/Common callers"
        )
        if profile.brightness_wire_range:
            low, high = profile.brightness_wire_range
            conversion = f"raw=(int)({low}+(percent-1)*({high - low + 3}/100.0f))"
        else:
            conversion = "percent passthrough {1,100}"
        blocker = ""
        test = (
            "tests/test_h613e_apk_fixes.py"
            if model == "H613E"
            else "tests/test_apk_brightness_registers.py"
        )
    elif model in UNRESOLVED_REGISTER:
        status = "unresolved mismatch"
        finding = "F-APK-BRIGHTNESS-CONDITIONAL"
        handler = "BrightnessConfig and/or legacy family caller (conflicting/conditional)"
        source = "7.6.21-1119 BrightnessConfig.java; legacy family Sku/Common callers"
        conversion = f"unchanged wire byte {samples[1]}/{samples[50]}/{samples[100]} at 1/50/100%"
        blocker = "revision/Telink/pact identity or path disambiguation for this SKU"
        test = ""
    elif model in catalogue:
        status = "evidence unavailable"
        finding = ""
        handler = ""
        source = "catalogue-derived basic profile; no per-SKU APK trace this pass"
        conversion = f"percent->{samples[1]}/{samples[50]}/{samples[100]} at 1/50/100%"
        blocker = "per-SKU APK handler trace"
        test = ""
    else:
        status = "implementation exercised offline; APK handler not re-traced this pass"
        finding = ""
        handler = ""
        source = "const.py profile assignment"
        conversion = f"percent->{samples[1]}/{samples[50]}/{samples[100]} at 1/50/100%"
        blocker = "per-SKU APK handler trace"
        test = ""
    return {
        "model": model,
        "revision_condition": "static profile",
        "transport": "bluetooth",
        "operation": "brightness",
        "assigned_grammar": profile.command_grammar or "",
        "transform": transform,
        "APK_version": "7.6.21" if model in FIXED_BRIGHTNESS | UNRESOLVED_REGISTER else "",
        "APK_handler": handler,
        "source_reference": source,
        "input_units": "percent 1..100",
        "wire_units": "byte",
        "raw_range": (
            f"{profile.brightness_wire_range[0]}-{profile.brightness_wire_range[1]}"
            if profile.brightness_wire_range else ""
        ),
        "conversion_rule": conversion,
        "advertised_range_step": "1..100 percent",
        "verification_status": status,
        "finding_id": finding,
        "test_reference": test,
        "hardware_status": "hardware-verified (RGB + 5000 K only)" if model == "H613E" else "not hardware-verified",
        "remaining_blocker": blocker,
    }


def _kelvin_row(model: str, profile) -> dict | None:
    if not profile.supports_color_temperature:
        return None
    step = profile.color_temp_step_kelvin
    probe = profile.min_color_temp_kelvin + (1 if step == 1 else 0)
    try:
        packet = light_commands.build_color_temp(probe, model, profile=profile)
        _wire(packet, profile)
        buildable = True
    except Exception:
        buildable = False
    if model in FIXED_KELVIN:
        status, finding = "fixed-and-fixture-tested", "F-H613E-KELVIN"
        blocker, test = "", "tests/test_h613e_apk_fixes.py"
    elif model in FIXED_KELVIN_ZERO_COMPANION:
        status, finding = "fixed-and-fixture-tested", "F-KELVIN-ZERO-COMPANION"
        blocker, test = "", "tests/test_deep_recheck_20261214.py"
    elif model in FIXED_COMPANION:
        status, finding = "fixed-and-fixture-tested", "F-COMPANION-ZERO"
        blocker, test = "", "tests/test_h613e_apk_fixes.py"
    elif model in UNRESOLVED_KELVIN_GRID or not buildable:
        status, finding = "unresolved mismatch", "F-KELVIN-GRID"
        blocker = "APK evidence whether this model's Kelvin field is arbitrary or 100 K grid"
        test = ""
    else:
        status = "implementation exercised offline; APK handler not re-traced this pass"
        finding, blocker, test = "", "per-SKU APK handler trace", ""
    return {
        "model": model,
        "revision_condition": "static profile",
        "transport": "bluetooth",
        "operation": "color_temperature",
        "assigned_grammar": profile.command_grammar or "",
        "transform": profile.outbound_transform.__name__ if profile.outbound_transform else "none",
        "APK_version": "7.6.21" if model in FIXED_KELVIN | FIXED_KELVIN_ZERO_COMPANION else "",
        "APK_handler": "legacy-0D native Kelvin + curve companion" if model in FIXED_KELVIN else "",
        "source_reference": "h613e_protocol.py" if model in FIXED_KELVIN else "const.py profile assignment",
        "input_units": "kelvin",
        "wire_units": "kelvin (big-endian) + companion RGB",
        "raw_range": f"{profile.min_color_temp_kelvin}-{profile.max_color_temp_kelvin}",
        "conversion_rule": "arbitrary integer, curve companion" if model in FIXED_KELVIN else f"step {step} K",
        "advertised_range_step": f"{profile.min_color_temp_kelvin}-{profile.max_color_temp_kelvin} step {step}",
        "verification_status": status,
        "finding_id": finding,
        "test_reference": test,
        "hardware_status": "hardware-verified (RGB + 5000 K only)" if model == "H613E" else "not hardware-verified",
        "remaining_blocker": blocker,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        default=str(ROOT / "docs" / "APK-VERIFICATION-2026-12-13.csv"),
    )
    args = parser.parse_args()
    catalogue = set(getattr(const, "_LEGACY_GENERIC_RGB_MODELS", ()))
    rows = []
    for model in sorted(const.MODEL_PROFILES):
        profile = const.MODEL_PROFILES[model]
        rows.append(_brightness_row(model, profile, catalogue))
        kelvin = _kelvin_row(model, profile)
        if kelvin is not None:
            rows.append(kelvin)
    # Non-light registries: one row per model, honestly marked as not
    # re-traced against the APK in this pass.
    sensor_protocol = importlib.import_module("gcp064.sensor_protocol")
    gateway_protocol = importlib.import_module("gcp064.gateway_protocol")
    registries = [
        ("appliance/plug primary control", const.APPLIANCE_MODELS),
        ("passive advertisement sensors", sensor_protocol.PASSIVE_SENSOR_MODELS),
        ("gateway", gateway_protocol.GATEWAY_MODELS),
        ("meat probe", {"H5196", "H5199"}),
    ]
    seen = set(const.MODEL_PROFILES)
    for operation, models in registries:
        for model in sorted(models):
            if model in seen:
                continue
            seen.add(model)
            rows.append({
                "model": model, "revision_condition": "registry entry",
                "transport": "bluetooth", "operation": operation,
                "assigned_grammar": "", "transform": "none",
                "APK_version": "", "APK_handler": "",
                "source_reference": "registry assignment in code",
                "input_units": "", "wire_units": "", "raw_range": "",
                "conversion_rule": "", "advertised_range_step": "",
                "verification_status": "evidence unavailable",
                "finding_id": "", "test_reference": "",
                "hardware_status": "not hardware-verified",
                "remaining_blocker": "per-SKU APK handler trace",
            })
    with open(args.out, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
