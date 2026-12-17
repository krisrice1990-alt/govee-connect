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
# The harness's own fallback imports its sibling by top-level name.
sys.path.insert(0, str(ROOT / "tests"))


def _load_test_harness():
    """Load the offline test harness without trusting ``tests``.

    Installed HA environments ship an unrelated third-party ``tests``
    package that shadows this checkout's namespace ``tests`` (no
    ``__init__.py``), so ``import tests.test_effect_...`` fails there
    even though the file is present (v0.7.4 review rerun: 1450 run,
    1 setup error).  Prefer the already-imported/local package module
    when it resolves; otherwise load the harness by file path.  A
    genuinely missing/broken harness still raises -- nothing is
    swallowed.
    """
    try:
        import tests.test_effect_clear_production_path as harness
        return harness
    except ImportError:
        pass
    import importlib.util
    path = ROOT / "tests" / "test_effect_clear_production_path.py"
    spec = importlib.util.spec_from_file_location(
        "test_effect_clear_production_path", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load test harness from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# Reuse the offline test harness that stubs HA/kaitaistruct and loads
# the real modules under its gcp064 package alias.
_eff = _load_test_harness()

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
        # Explicit profiles, legacy family + BrightnessConfig agree.
    "H6138", "H6139", "H6159",
    # Catalogue rows, 6..254.
    "H6110", "H614A",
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
    "H6117", "H6119", "H6125", "H6126", "H614B", "H614E",
    "H6161", "H6163", "H6181",
    "H7017", "H6145", "H6146", "H6147", "H6171", "H6184",
}
# Runtime Telink branch implemented in device_profile() on the
# read hardware version; not "fixed" -- unknown-hardware percent
# is a named guess and the legacy source conflicts on
# non-Telink units.
RUNTIME_BRANCH = {"H6182", "H6127"}
# Interceptor-first pact branch implemented in device_profile()
# (uncle v0.7.2 bundle, verified in supplied Java
# Support4StringLightV2/RgbLightApplication/BrightnessConfig):
# percent for goods {1,40,108} pact (2,1), goods {2,39,68,78}
# pact (10,1)/(10,2), goods 143 pact (1,1); sentinel
# (65535,255) H613A-F/H615A-E and legacy-list SKUs 6-254;
# else 20-254.  Unknown pact keeps static profile (named
# guess); not hardware-verified.  H613G/H6192 eligible in APK
# census but have no local profile.
RUNTIME_PACT_BRANCH = {
    "H6121", "H613A", "H613B", "H613C", "H613D", "H613E",
    "H613F", "H6141", "H6142", "H6154", "H615A", "H615B",
    "H615C", "H615D", "H615E", "H616B", "H6170", "H6178",
    "H6195", "H6196",
}
_RUNTIME_BRANCH_DETAIL = {
    "H6182": (
        "Telink (hw major 1) -> 20/136/254 register at 1/50/100%; "
        "non-Telink/unknown hw -> 1/50/100 percent",
        "unknown-hardware percent is a named guess; legacy fixed "
        "20-254 conflicts on non-Telink units",
    ),
    "H6127": (
        "Telink (hw major 1) -> 6/128/254 register at 1/50/100%; "
        "non-Telink/unknown hw -> 1/50/100 percent",
        "unknown-hardware percent is a named guess; legacy "
        "unconditional 6-254 conflicts on non-Telink units",
    ),
}
# Per-model remaining blocker for every unresolved row (lane C
# recount 2026-12-14, updated for the pact branches implemented
# in the open-list follow-up). H6093 is the Kelvin-grid row.
UNRESOLVED_BLOCKER = {
    "H6001": "proven version-reply grammar + hardware-identity wiring for this catalogue profile (Telink-conditional 20-254/percent)",
    "H6046": "detail-path dispatch trace (pact vs legacy TV-light); identity already wired, not the blocker",
    "H6049": "detail-path dispatch trace (BrightnessConfig percent vs legacy TV-light 20-254); no identity value selects the branch",
    "H6053": "pact branch implemented (pact (1,1) 20-254, else/unknown percent named fallback); residual legacy TV-light always-20-254 vs pact-path dispatch conflict; not hardware-verified",
    "H6054": "pact branch implemented (pact (1,1) 20-254, else/unknown percent named fallback); residual legacy TV-light always-20-254 vs pact-path dispatch conflict; not hardware-verified",
    "H6093": "legacy/projector Kelvin builder or capture proving arbitrary vs 100 K grid",
    "H6102": "proof pact (1,x) equals Telink / pact (10,x) equals non-Telink, or branch on hardware major directly; unknown-pact percent is a guess",
    "H6116": "version-reply grammar + hardware-identity wiring (Telink-conditional 20-254/percent; legacy agrees only on Telink branch)",
    "H6117": "read-domain/status grammar so hardware identity is actually read, then Telink branch (identity fields declared, never queried)",
    "H6119": "version-reply grammar + hardware-identity wiring (Telink-conditional 20-254/percent)",
    "H6125": "reconciliation of runtime pact-(1,x) hw>=1.0.4 20-254 branch against BrightnessConfig + legacy both saying 6-254 for Telink (hw major 1): dispatch trace or source for that branch",
    "H6126": "version-reply grammar + hardware-identity wiring (Telink-conditional 6-254/percent; cannot borrow H6125 identity wiring)",
    "H6145": "hardware-identity read wiring: pactType=1 branch implemented from advertisement; Telink-vs-percent at pactType!=1 undecidable until hw version is read (static 20-254 named guess); not hardware-verified",
    "H6146": "hardware-identity read wiring (goodsType 13 conditional as H6145; pactType=1 branch implemented)",
    "H6147": "hardware-identity read wiring (goodsType 13 conditional as H6145; pactType=1 branch implemented)",
    "H614B": "version-reply grammar + hardware-identity wiring (Telink-conditional 6-254/percent)",
    "H614E": "version-reply grammar + hardware-identity wiring (Telink-conditional 6-254/percent)",
    "H6161": "version-reply grammar + hardware-identity wiring (Telink-conditional 20-254/percent)",
    "H6163": "version-reply grammar + hardware-identity wiring (Telink-conditional 6-254/percent)",
    "H6171": "hardware-identity read wiring (goodsType 13 conditional as H6145; pactType=1 branch implemented)",
    "H6181": "firmware/hardware revision split: threshold separating shipped Mezzle-verified percent dialect (fw 2.03.11) from APK 20-254; verified dialect must stay untouched",
    "H6184": "hardware-identity read wiring (goodsType 11: Telink 20-254, else percent; branch implemented, identity never read so static raw fallback stands); not hardware-verified",
    "H7017": "detail-path dispatch trace (does the pact-detail path serve this SKU at all; BrightnessConfig 20-254, legacy SmartRoom has no brightness op)",
}
# Conversion text where the static sample alone would misstate
# the shipped behaviour (runtime/pact branches).
_UNRESOLVED_CONVERSION = {
    "H6145": "pactType=1 -> 20/136/254; valid Telink hw -> 20/136/254; valid non-Telink hw + pactType!=1 -> 1/50/100 percent; undecidable -> static 20/136/254 named guess at 1/50/100%",
    "H6146": "goodsType 13 conditional as H6145",
    "H6147": "goodsType 13 conditional as H6145",
    "H6171": "goodsType 13 conditional as H6145",
    "H6184": "valid Telink hw -> 20/136/254; valid non-Telink hw -> 1/50/100 percent; identity unread -> static raw fallback at 1/50/100%",
    "H6053": "pact (1,1) -> 20/136/254 register; else/unknown pact -> 1/50/100 percent (static fallback) at 1/50/100%",
    "H6054": "pact (1,1) -> 20/136/254 register; else/unknown pact -> 1/50/100 percent (static fallback) at 1/50/100%",
    "H6102": "static percent 1/50/100; runtime pact (1,1/2) -> 20/136/254 register, pact (10,1/2)/unknown -> percent at 1/50/100%",
    "H6125": "static percent 1/50/100; runtime pact branches encode 6-254/20-254 register or percent by pact+hw/fw at 1/50/100%",
}
# Evidence tiers for rows formerly lumped as "evidence
# unavailable" (lane C recount of the 434: 72 main handler/
# dispatch/capability + 14 fallback-only config + 24 package/
# class-name only + 75 catalogue/constant only + 249 absent
# from the decompile). Presence of evidence is not proof of
# the shipped operation/brightness byte: these rows are
# explicitly not fixed. Model -> (tier, handler, source).
_EVIDENCE_TIER_MODELS = {
    "main": (
        "H5042 H5043 H5044 H5051 H5052 H5053 H5055 H5071 H5072 "
        "H5074 H5075 H5100 H5101 H5102 H5103 H5104 H5105 H5106 "
        "H5107 H5108 H5109 H5110 H5111 H5112 H5121 H5122 H5123 "
        "H5124 H5125 H5126 H5127 H5129 H5130 H5140 H5151 H5160 "
        "H5171 H5174 H5177 H5179 H5181 H5183 H5220 H5310 H5610 "
        "H6003 H6004 H6009 H6010 H601A H601B H6062 H61B1 "
        "H61B5 H61C2 H61C3 H61C5 H61E0 H61E1 H6601 H6603 H6630 "
        "H7078 H70B1 H7101 H7102 H7111 H801A H801D H80B5 R5112"
    ).split(),
    "fallback": (
        "H14A1 H14C2 H61A8 H6075 H612B H612C H612D H612E H612F "
        "H6871 H7045 H7046 H70C9 H7309"
    ).split(),
    "package": (
        "H1270 H1630 H5086 H601E H6063 H6065 H6069 H606A H6095 "
        "H60B3 H6148 H6169 H61A9 H61BE H61D3 H6671 H6800 H6840 "
        "H7061 H7070 H7072 H7086 H70B3 H70B6"
    ).split(),
    "constant": (
        "H1162 H1163 H1167 H1168 H5085 H6088 H608A H608B H608C "
        "H608D H6143 H6144 H6198 H6608 H6609 H6631 H7004 H705B "
        "H705C H706A H706B H706C H70BC H7103 H7105 H7106 H7107 "
        "H7120 H7121 H7122 H7123 H7124 H7126 H7127 H7128 H7129 "
        "H712C H7130 H7131 H7132 H7133 H7134 H7135 H7136 H7137 "
        "H7138 H713B H713C H713D H713E H7140 H7141 H7142 H7143 "
        "H7145 H7146 H7147 H7148 H7149 H714E H7151 H7152 H7153 "
        "H7160 H7161 H7162 H7170 H7171 H7172 H7173 H7175 H7178 "
        "H717A H717D H808A"
    ).split(),
}
_EVIDENCE_TIER_TEXT = {
    "main": (
        "APK main decompile handler/dispatch/capability reference",
        "7.6.21-1119 jadx main: SKU string in code context "
        "(not a bare constant definition or log line); "
        "per-SKU operation not re-traced",
    ),
    "fallback": (
        "APK fallback classes11 config reference",
        "7.6.21-1119 fallback-per-dex classes11 config files "
        "only; brightness range not proven",
    ),
    "package": (
        "APK package/class-name reference",
        "7.6.21-1119 jadx path component names the model; "
        "no SKU string in decompile; operation not re-traced",
    ),
    "constant": (
        "",
        "7.6.21-1119 jadx main catalogue/constant definition "
        "only; per-SKU operation not re-traced",
    ),
}
EVIDENCE_TIER = {
    model: (tier, *_EVIDENCE_TIER_TEXT[tier])
    for tier, models in _EVIDENCE_TIER_MODELS.items()
    for model in models
}


def _evidence_tier_fields(model: str, operation: str):
    """(status, handler, source, blocker) or None if absent tier."""
    entry = EVIDENCE_TIER.get(model)
    if entry is None:
        return None
    tier, handler, source = entry
    if tier == "constant":
        status = (
            "catalogue/constant evidence only; "
            "per-SKU operation not re-traced"
        )
    elif operation == "brightness":
        status = "APK evidence present; brightness range not proven"
    else:
        status = "APK evidence present; per-SKU operation not re-traced"
    return status, handler, source, "per-SKU APK handler trace"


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
    elif model in RUNTIME_PACT_BRANCH:
        status = (
            "runtime pact branch implemented (interceptor-first); "
            "unknown-pact static fallback is a named guess"
        )
        finding = "F-APK-BRIGHTNESS-INTERCEPTOR"
        handler = (
            "Support4StringLightV2 brightness interceptor "
            "(RgbLightApplication registration, BrightnessConfig "
            "delegates first)"
        )
        source = (
            "7.6.21-1119 classes4 Support4StringLightV2.b/M/Q/R/S/T/N; "
            "classes11 BrightnessConfig Companion + DeviceDetailConfig.O; "
            "classes9 NewRgb2TLUtil sentinel (65535,255); "
            "categories.json goodsType; device_profile() branches "
            "on advertised pact"
        )
        conversion = (
            "percent {1,100} / 6-254 / 20-254 by goodsType+pact "
            "(see docs); unknown pact static "
            f"{samples[1]}/{samples[50]}/{samples[100]} at 1/50/100%"
        )
        blocker = (
            "unknown-pact fallback is a named guess; no physical "
            "test of pact branches"
            + ("; state readback/effects still missing"
               if model == "H613E" else "")
        )
        test = "tests/test_v073_correction_20261214.py"
    elif model in RUNTIME_BRANCH:
        status = (
            "runtime Telink branch implemented; "
            "unknown-hardware percent is a named guess"
        )
        finding = "F-APK-BRIGHTNESS-CONDITIONAL"
        handler = "BrightnessConfig SKU map Telink-conditional version"
        source = (
            "7.6.21-1119 BrightnessConfig$Config.smali; "
            "device_profile() branches on read hardware major"
        )
        conversion, blocker = _RUNTIME_BRANCH_DETAIL[model]
        test = "tests/test_deep_recheck_20261214.py"
    elif model in UNRESOLVED_REGISTER:
        status = "unresolved mismatch"
        finding = "F-APK-BRIGHTNESS-CONDITIONAL"
        handler = "BrightnessConfig and/or legacy family caller (conflicting/conditional)"
        source = "7.6.21-1119 BrightnessConfig.java; legacy family Sku/Common callers"
        conversion = _UNRESOLVED_CONVERSION.get(
            model,
            f"unchanged wire byte {samples[1]}/{samples[50]}/{samples[100]} at 1/50/100%",
        )
        blocker = UNRESOLVED_BLOCKER[model]
        test = (
            "tests/test_v073_correction_20261214.py"
            if model in {"H6145", "H6146", "H6147", "H6171", "H6184"}
            else "tests/test_open_list_20261214.py"
            if model in _UNRESOLVED_CONVERSION else ""
        )
    elif (tier_fields := _evidence_tier_fields(model, "brightness")) is not None:
        status, handler, source, blocker = tier_fields
        finding = ""
        conversion = f"percent->{samples[1]}/{samples[50]}/{samples[100]} at 1/50/100%"
        test = ""
    elif model in catalogue:
        status = "no handler/dispatch evidence in decompile"
        finding = ""
        handler = ""
        source = (
            "catalogue-derived basic profile; no handler/dispatch "
            "evidence in the 7.6.21 decompile recount"
        )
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
        "revision_condition": (
            "runtime (hw major)" if model in RUNTIME_BRANCH
            else "runtime (advertised pact)"
            if model in {"H6053", "H6054", "H615D"}
            else "static profile"
        ),
        "transport": "bluetooth",
        "operation": "brightness",
        "assigned_grammar": profile.command_grammar or "",
        "transform": transform,
        "APK_version": (
            "7.6.21"
            if model in FIXED_BRIGHTNESS | UNRESOLVED_REGISTER
            | RUNTIME_BRANCH | RUNTIME_PACT_BRANCH
            or model in EVIDENCE_TIER
            else ""
        ),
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
        blocker = UNRESOLVED_BLOCKER.get(
            model,
            "APK evidence whether this model's Kelvin field is arbitrary or 100 K grid",
        )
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
            tier_fields = _evidence_tier_fields(model, operation)
            if tier_fields is not None:
                status, handler, source, blocker = tier_fields
                apk_version = "7.6.21"
            else:
                status = "no handler/dispatch evidence in decompile"
                handler = ""
                source = (
                    "registry assignment in code; no handler/dispatch "
                    "evidence in the 7.6.21 decompile recount"
                )
                blocker = "per-SKU APK handler trace"
                apk_version = ""
            rows.append({
                "model": model, "revision_condition": "registry entry",
                "transport": "bluetooth", "operation": operation,
                "assigned_grammar": "", "transform": "none",
                "APK_version": apk_version, "APK_handler": handler,
                "source_reference": source,
                "input_units": "", "wire_units": "", "raw_range": "",
                "conversion_rule": "", "advertised_range_step": "",
                "verification_status": status,
                "finding_id": "", "test_reference": "",
                "hardware_status": "not hardware-verified",
                "remaining_blocker": blocker,
            })
    with open(args.out, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
