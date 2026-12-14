# APK verification pass — 2026-12-13 (shipped in v0.7.1; deep
re-check 2026-12-14 shipped in v0.7.2)

Base: `bbb4ef89babb981ce9af29aabb5efbea38a318ef` (v0.7.0, manifest
0.7.0). Baseline suite: 1376 tests OK. Shipped as v0.7.1
(`7969ee57`, 1408 tests). Deep re-check 2026-12-14 re-derived the
BrightnessConfig maps from smali and recovered the categories.json
goodsType table: H6145/H6146/H6147/H6171 (goodsType 13 conditional)
and H6184 (goodsType 11 Telink-conditional) reclassified unresolved,
H601C Kelvin fixed (arbitrary integer, zero companion off-grid),
H6182/H6127 Telink runtime branches added (suite 1413 tests). CSV now: 51 fixed /
29 unresolved / 142 offline / 434 evidence unavailable (656 rows). Counts regenerated with
`tools/generate_coverage_matrix.py` and identical to the shipped
`docs/counts.json`: 223 evidenced-wired + 369 catalogue-basic + 15
no-live-local = 607 known SKUs (+1 alias token = 608); APK scope
664 asset-union SKUs + H713D = 665 identifiers. Nothing here is a
hardware claim: H613E (RGB + 5000 K) remains the only
hardware-verified model, per-device experimental labels remain, and
there are no public valve controls. Named caveat from the deep
re-check: the APK's one brightness interceptor (stringlightv2,
pact-conditional) contradicts the shipped H613A/B/D/E 6–254 range
for some pact values; shipped code follows the legacy + SKU-map
evidence and H613E is not reopened, but the conflict is unresolved.
The all-device pass covers Bluetooth brightness/Kelvin only;
LAN/cloud and status/ACK verification remain deferred, and gateway
leaf sub-devices get no signal-strength sensor.

Per-model table: `docs/APK-VERIFICATION-2026-12-13.csv`
(regenerate with `tools/generate_apk_verification.py`). It covers
467 light profiles (brightness for all, colour temperature for the
67 CT profiles) plus appliance/plug, passive-sensor, gateway and
meat-probe registry models. Statuses are honest: a model being
listed is not verification.

## Findings fixed in this pass

### F-H613E-BRIGHTNESS — H613E brightness register (fixed, fixture-tested)
APK 7.6.21: `SkuH613E extends SkuH6138`;
`Sku.getBrightnessRange()` = {6, 254} (Sku.java:76-78);
`Comm.makeBrightnessController4BleComm` converts percent via
`NumUtil.calculateProgress` (Comm.java:14-17, NumUtil.java:18-23):
`raw = (int)(6 + (percent-1) * (251/100.0f))`. The released code sent
the percentage byte (50% → 50, 100% → 100). The outbound transform
now encodes the register (50% → 128, 100% → 254), the profile
declares `brightness_wire_range=(6, 254)`, and the six fixture
packets (1/10/25/50/75/100%) match byte-for-byte through the
production builder + transform. Percent 0 stays power-off semantics.
Tests: `tests/test_h613e_apk_fixes.py`.

### F-H613E-KELVIN — non-100-K Kelvin rejected (fixed, fixture-tested)
H613E advertises a 1 K step but the borrowed H600A builder rejected
non-grid values (`ValueError: H600A Kelvin must use the 100 K grid`
at 2001/5001/8999). H613E now uses its legacy-0D arbitrary-Kelvin
path: native integer Kelvin field, curve-derived companion RGB,
clamped to 2000–9000. Grid white (5000 K) and RGB packets are
byte-identical to baseline.

### F-APK-BRIGHTNESS-REGISTER — per-model brightness units (fixed, fixture-tested)
APK 7.6.21 mining (legacy family callers + central
`BrightnessConfig`): percent domain is 1–100 and every raw register
uses `NumUtil.calculateProgress`:
`raw = (int)(min + (percent-1) * ((max-min+3)/100.0f))`. Ranges are
6–254, 20–254, 40–254 (H7001/H7023 only) or percent passthrough
{1,100}; there is no universal scaler. Encoded where the assignment
is unconditional and uncontradicted (48 models beyond H613E):
explicit H6138/H6139/H613A/H613B/H613D/H6159 at 6–254 (legacy family
and BrightnessConfig agree; H6138/H6139/H6159 readback now decodes
through the declared range), catalogue rows at 6–254 (9), 20–254
(27), 40–254 (2) and percent (4, previously sent as a 0–255 raw
byte). Catalogue support quality is unchanged — a corrected
brightness unit is not per-model wire proof for the rest of the
profile, and the catalogue static envelope is byte-preserved.
Tests: `tests/test_apk_brightness_registers.py`.

### F-COMPANION-ZERO — zero companion RGB off-grid (fixed, fixture-tested)
H6046, H6097, H7020, H7025 (and the H60A6 pact-(1,1) runtime
profile) advertised 1 K steps but got a `(0, 0, 0)` companion RGB
for off-grid Kelvin because the discrete table has no off-grid
entry. Off-grid values now use the curve companion; on-grid values
keep the table companion byte-for-byte.

### Signal-strength diagnostics (new, unit-tested; not hardware-proven)
Every Bluetooth device (light, appliance/plug, passive sensor,
gateway, meat probe) gains a diagnostic Signal Strength sensor:
advertisement RSSI in dBm, `SIGNAL_STRENGTH` / `MEASUREMENT` /
`DIAGNOSTIC`, stable `<address>_signal_strength` unique ID on the
same device entry (existing entity IDs, including
`light.govee_h613e`, are untouched). Receivers are identified in
attributes (`receiver`, `receivers`, `last_seen`, `age_seconds`,
`measurement_type=bluetooth_advertisement`); the reported value is
the strongest receiver heard within 180 s, writes are throttled to
one per 30 s, stale readings expire to unavailable, and missing
RSSI never becomes zero. No GATT connection or control packet is
opened for a reading and no cloud source is used. LAN/Wi-Fi and
cloud devices get no signal sensor: their protocols in this
integration supply no real signal-strength field, and none is
inferred from latency or Bluetooth. Gateway leaf sub-devices have
no advertisement of their own in this integration, so only the
gateway itself gets the sensor. Tests:
`tests/test_signal_strength.py`, `tests/test_sensor_entities.py`.
Live comparison against HA Bluetooth logs on a real device is still
required before claiming it works on hardware.

### Config-flow deprecation (fixed, unit-tested)
`config_flow.py` no longer uses the deprecated
`device_registry.devices.values()` (HA 2027.9 removal); the Matter
same-device check uses `async_get_device_by_connection` with a
supported-iteration fallback (`plug_protocol.matter_same_device_in_registry`).

## Unresolved — named, not silently dropped

- **F-KELVIN-GRID (H601C, H6093):** 1 K advertised step, whole-bulb
  builder rejects non-grid Kelvin. Missing artifact: APK evidence
  whether these models' Kelvin field is arbitrary-integer (like
  H613E) or 100 K grid. Until then their non-grid requests raise
  instead of sending a guessed packet.
- **F-APK-BRIGHTNESS-CONDITIONAL (23 models in the CSV):** APK
  brightness assignment is conditional or directly conflicting, so
  the wire byte was left unchanged rather than guessed. H6182:
  legacy fixed 20–254 vs BrightnessConfig Telink-conditional
  20–254/percent, no Telink identity wired. H6181: APK 20–254 vs
  the Mezzle-verified fw 2.03.11 percent dialect already shipped
  (revision split). H615A/H615B/H615C/H615D: BrightnessConfig
  6–254 vs stringlightv2 legacy 20–254. H7017: config 20–254 but
  legacy SmartRoom has no brightness op. Telink-conditional:
  H6001, H6116, H6119, H6161 (20–254/percent), H6126, H6127, H614B,
  H614E, H6163, H6117 (6–254/percent); H6102/H6125 static rows are
  percent while their runtime pact profiles already encode their
  registers. TV-light path conflict: H6046, H6053, H6049, H6054
  (legacy always 20–254 vs config percent/pact-conditional).
  Missing artifact for each: the revision/Telink/pact identity or
  command-path disambiguation that selects the APK branch.
- **Catalogue-basic 369 models:** 42 rows got an unconditional APK
  brightness unit above; the rest remain catalogue-derived family
  assignments with no per-SKU APK handler trace (BrightnessConfig
  default is percent, but goodsType mapping and per-module
  interceptors are not recovered, so the default was not applied
  blindly). Missing artifact: per-SKU APK dispatch/inheritance
  trace plus goodsType→SKU table. They remain labelled
  catalogue-derived, not supported.
- **Explicit profiles other than the fixed findings:** builders
  exercised offline for every profile (brightness 1/50/100, Kelvin
  probes); APK handlers were not re-traced per SKU in this pass, so
  the CSV says so instead of claiming APK verification.
- **Runtime variants:** H6125/H6102/H6199 pact-dependent profiles
  encode their declared register ranges in their transforms
  (checked); H6102's transform hardcodes (20, 254) instead of
  reading the profile (consistent today, duplicated source of
  truth). H6179 encodes a 20–254 register in its builder without
  declaring `brightness_wire_range`. `brightness_zero_turns_off`
  (H6102, H6117, H607C, R16D0) has no consumer. These are
  consistency traps, not known wrong bytes; left for a follow-up
  with APK evidence rather than guessed at here.
- **Status/ACK borrowing** is recorded in the CSV's grammar columns
  for the static profiles; borrowed status/ACK grammars (e.g.
  H617A status on H6057/H617E/H617F/H70C2/R16D0/R2A80/R2A81) were
  not re-proven against APK dispatch in this pass.

## Family matrix (brightness wire byte at 1/50/100%)

| Transform | Models | Wire byte |
|---|---:|---|
| legacy generic RGB raw | 333 | 2 / 127 / 255 |
| legacy generic register 6–254 (fixed) | 9 catalogue | 6 / 128 / 254 |
| legacy generic register 20–254 (fixed) | 27 catalogue | 20 / 136 / 254 |
| legacy generic register 40–254 (fixed) | 2 catalogue | 40 / 146 / 254 |
| legacy generic percent (fixed) | 4 catalogue | 1 / 50 / 100 |
| ceiling | 2 (H1232, H1252) | 2 / 127 / 255 whole-light; segment percent |
| extended RGB raw | 1 (H6053) | 2 / 127 / 255, unresolved (TV path conflict) |
| legacy 0D raw | 1 (H6005) | 2 / 127 / 255 |
| legacy 0D percent | 16 | 1 / 50 / 100 |
| register 6–254 (fixed) | 7 (H613E, H6138, H6139, H613A, H613B, H613D, H6159) | 6 / 128 / 254 |
| H3001 encrypted static | 1 | 1 / 50 / 100 |
| none (percent grammars) | 62 | 1 / 50 / 100 |
| none (H6182 raw-as-percent) | 1 | 1 / 50 / 100 register, unresolved |
| H6179 builder register | 1 | 20 / 136 / 254 |

No universal scaler was applied; each conversion changed only on
direct per-SKU/family APK evidence, and conditional/conflicting
assignments were left unchanged and listed unresolved above.
