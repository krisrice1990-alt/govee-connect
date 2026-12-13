# Govee v0.6.8 — device-by-device APK-scoped coverage

Pinned integration commit: `3c62cae0e399af7f45f53b7935a1003e6dbaa097` (v0.6.8, manifest 0.6.8).
Regenerated December 13, 2026 from the v0.6.8 production registries joined to the
repo's APK census (docs/APK-SCOPE-INVENTORY.csv: 655 SKUs in 7.6.21, 662 in 7.7.10,
664 union), not README support claims. Product names are carried verbatim from the
v0.6.6 export: the census file has no product names and the raw APK asset trees are
not in this sandbox, so a fresh raw-APK re-export is still needed to re-derive names
and per-version asset file lists from the asset JSONs. LAN declarations use
govee-local-api 3.3.1 as inspected in HA 2026.12.0; the per-SKU LAN feature bits are
carried from the v0.6.6 export because the dependency is not installed in this
sandbox and is unchanged. No account, radio, HA startup or device calls were used
to generate this list.

## Read this first

This lists every one of the **664 unique SKUs** in the supplied 7.6.21/7.7.10 asset census exactly once. Product names are copied from APK category product entries; unnamed retail aliases stay unnamed rather than being guessed. A listing is not a protocol proof. Additional code-only products require an exact supplied APK reference before scope expansion. B5023 is excluded because supplied APK membership is unestablished.

**No row means fully supported.** Implemented means code is present; declared means a profile/dependency advertises it; pure/ingest-only means no complete acquisition path. Complete per-device APK feature parity has not been certified. The honest answer where no serializer/account/hardware evidence exists is UNKNOWN, not a fabricated yes/no. Fields absent from a profile are not assumed to exist in the device, nor assumed permanently unsupported.

Use the CSV to filter by bucket, SKU, missing work or transport. The JSON preserves exact light-profile flags/grammars, appliance family/gates and source-only boundary objects. This Markdown provides the same individual rows for reading.

### What changed vs v0.6.6 (all in code, all verified at v0.6.8 head)

- V066-R1 FIXED: LAN binding/raw-send goes via lan_controller_compat.py; no direct `._transports` dereference in lan_coordinator.py. The 268 LAN rows no longer carry the R1 defect warning. A fresh unmodified real-HA lifecycle re-run is still outstanding as execution proof.
- V066-R2 FIXED: H7161/H7162 explicit voice volume/code zero is preserved (appliance_coordinator.py).
- V066-R3 FIXED: H5058 offline battery parser keeps valid[10] & 0x7F regardless of online status. H5058's blocker is now only live gateway acquisition.
- H6022's "LAN execution blocked by V066-R1" and H5089's "stale support docs" lines are corrected the same way (support docs reconciled in v0.6.7/0.6.8).
- New in v0.6.8 registries: H5901 gains a SOURCE_ONLY_BOUNDARY water_timer row (pure valve grammar; live session still absent). No new dedicated SKU registry expansion: bucket counts are unchanged from v0.6.6.
- Hardware verification is independent: H613E has historical RGB/white evidence; do not infer that all code or current version was retested. Other rows may cite community evidence but were not physically tested here.
- Cloud is optional: per-SKU Developer API support cannot be certified without its actual capability response. It is not a substitute for local device parity. Local-only policy applies to all rows.
- Phone-only audio/video DSP and app UI/social/editor work are excluded. On-device microphone modes, stored scenes/palettes and hardware settings are not excluded merely because the app configures them.

## Implementation buckets (not supported-device totals)

- CATALOGUE_BASIC_BLE: 396
- DISPUTED_SENSOR_MAPPING: 1
- EXPLICIT_BLE_LIGHT: 44
- LAN_DECLARATION_ONLY: 5
- NO_DEDICATED_LOCAL_REGISTRY: 98
- PARSER_INGEST_ONLY: 2
- PURE_GRAMMAR_ONLY: 12
- WIRED_PASSIVE_SENSOR: 42
- WIRED_PLUG_OR_APPLIANCE: 64

## Finish-work instructions

For each row, resolve the explicit remaining work using the supplied APK Java/smali and community sources. For generic/basic or no-registry rows, first identify which APK device functions and transports actually apply; do not blindly assign sibling frames or demand features absent from the hardware. Track exact serializer/caller, live acquisition/entity wiring, fixture tests and physical verification separately. Use shared-family batches. Do not close unknown or blocked items as completed. See the full v0.6.6 review and the v0.6.8 reconciliation note for reproduced defects and evidence logs.

## Individual devices

### B5178 — Indoor Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### B7080 — 4 pcs Rock Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### B7081 — 8 pcs Rock Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### B7082 — 6 pcs Rock Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1141 — Linear Pendant Light

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1161 — Govee Sync

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1162 — Govee Music Sync Box

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1163 — Music Sync Box 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1167 — Light Show Box

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1168 — Sync Box

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1232 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; segment RGB (17); segment brightness
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Experimental masked ceiling writes optimistic; no evidenced segment readback; H1252-only CT/zone switches must not be assigned to H1232; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1232] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H1232]

### H1250 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Local zone/caller route unresolved; dead cloud main/background toggles suppressed; do not guess account/AWS frames; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H1250]

### H1252 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; Kelvin 2700-6500; segment RGB (17); segment brightness; segment Kelvin
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Experimental masked ceiling writes optimistic; no evidenced segment readback; H1252-only CT/zone switches must not be assigned to H1232; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1252]

### H1270 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1270] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H1270]

### H12D0 — Govee Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H12D0]

### H1310 — Govee Ceiling Fan

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H1310]

### H1370 — Govee Ceiling Fan

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1401 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1401] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H1401]

### H14A1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H14A1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H14A1]

### H14B1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H14C0 — Govee Edison Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H14C0] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H14C0]

### H14C1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H14C1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H14C1]

### H14C2 — Edison Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H14C2]

### H1630 — Lantern Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1630] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H1630]

### H16B0 — Floor Lamp 3

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H16B0] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H16B0]

### H16C0 — Floor Lamp 3 Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=7; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H16C0] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H16C0]

### H1741 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1741]

### H1771 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1771]

### H1811 — Projector Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1811]

### H1880 — Galaxy Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: APK-listed projector; no exact dedicated local whole-device serializer/caller established; generic row is not proven projector support; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H1A42 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 1000-10000; segment RGB (5); segment brightness; segment Kelvin; scenes (profile qualified); music presets: rhythm, spectrum, energetic, rolling, splash, spring, ripple, orbit; settings: gradual
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1A42]

### H1A43 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1A43] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H1A43]

### H1A44 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1A44]

### H1A45 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1A45] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H1A45]

### H1AA2 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1AA2]

### H1AA5 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1AA5]

### H1AB1 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1AB1]

### H1AB2 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1AB2]

### H1AB3 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1AB3]

### H1B6A — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1B6A]

### H2800 — Monitor Light Bar

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H2800]

### H2A40 — TV Backlight 3

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H2A40] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H2A40]

### H2A41 — TV Backlight 3

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H2A41] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H2A41]

### H3001 — Solar String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3001]

### H3010 — LED Bulb String Lights

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H3011 — LED Bulb String Lights

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H3012 — LED Bulb String Lights

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H3013 — LED Bulb String Lights

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H30D0 — Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H30D0]

### H30D1 — Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H30D1]

### H3200 — Outdoor Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3200] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H3200]

### H3270 — TriBeam Spotlights

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H3351 — Wall Floodlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3351]

### H3401 —  Outdoor Deck Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3401]

### H3500 — RGBIC Path Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3500] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H3500]

### H3501 — RGBIC Path Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3501] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H3501]

### H3510 — Cylinder Pathway Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3510] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H3510]

### H3511 — Cylinder Pathway Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3511] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H3511]

### H3700 — Classic Wall Light

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H3751 — Wall Light Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3751] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H3751]

### H3810 — Outdoor Laser Light

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H3860 — Projector Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3860]

### H3A51 — Permanent Lights 2 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3A51]

### H3A52 — Permanent Lights 2 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3A52]

### H3A53 — Permanent Lights 2 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3A53]

### H5001 — Smart Switch

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5010 — Smart Body Fat Scale 

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5020 — Smart Jump Rope

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5023 — Contact sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local contact/motion acquisition; gateway/RF requirements unresolved; no generic light fallback; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: contact_motion; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5024 — Motion sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local contact/motion acquisition; gateway/RF requirements unresolved; no generic light fallback; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: contact_motion; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5026 — Smart motion sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local contact/motion acquisition; gateway/RF requirements unresolved; no generic light fallback; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: contact_motion; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5040 — Wi-Fi Smart Gateway

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; use existing APK helpers first; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5041 — Wi-Fi Smart Gateway

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; use existing APK helpers first; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5042 — Wi-Fi Smart Gateway 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; use existing APK helpers first; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5043 — Wi-Fi Smart Gateway 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; use existing APK helpers first; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5044 — Smart Gateway 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; use existing APK helpers first; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5051 — Wi-Fi Thermo-Hygrometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5052 — Thermo-Hygrometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5053 — Wireless Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5054 — Water Leak Detector

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here
- Still to finish/establish: RF leaf; no direct BLE path established; gateway-local/RF acquisition absent, do not promise Developer API leak events; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_leak; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5055 — Bluetooth Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: six probe temperatures/battery, rotating pairs
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5058 — Water Leak Detector 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: pure gateway leak parsers/volume builder, NOT live acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here
- Still to finish/establish: Gateway session/acquisition/entities missing; V066-R3 FIXED in v0.6.8 (offline battery parser keeps valid[10] & 0x7F) -- battery is no longer the blocker; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_leak; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5059 — Water Leak Detector 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: pure gateway leak parser, NOT live acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here
- Still to finish/establish: Live gateway session/acquisition/entities missing; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_leak; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5071 — Wifi thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5072 — Bluetooth thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5074 — Thermo-Hygrometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery; active scan required
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5075 — Indoor thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery; active scan required
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5080 — Smart Plug

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 1 outlet(s); extras=outlet_0
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5081 — Smart Wi-Fi Plug

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven implemented local plug transport/protocol; APK listing does not establish BLE; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5082 — Dual Smart Plug

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 2 outlet(s); extras=outlet_0, outlet_1
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5083 — Circular Smart Plug

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 1 outlet(s); extras=outlet_0
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5085 — Smart Plug Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 1 outlet(s); extras=outlet_0
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5086 — Smart Plug Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 1 outlet(s); extras=outlet_0, child_lock, indicator; energy/current/voltage/power; child lock; indicator light (enable only, preserves polled AA 16 window); electric notification parsing
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Energy/runtime units and real-load readings unverified; power warning (0x27) still unwired (write-only, no readback, v1/v2 form rule and threshold unit unknown); basic info 0x07 / exception 0x17 / time monitor 0x1A have no payload builders traced; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5089 — Smart Outlet Extender

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 2 outlet(s); extras=outlet_0, outlet_1, total, night_light, child_lock; two outlets, total switch, night-light on/value, child lock; pure wake/sleep helpers
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: RGB and wake/sleep live entity wiring incomplete; verify ack/readback/rejections; support docs reconciled in v0.6.7/0.6.8 (night-light/total/child-lock traced); Night-light value coordinator setter exists but no dedicated value number entity found in number.py; do not imply value has a ready-made HA slider; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: night_light_colour; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5100 — Smart Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5101 — Smart Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5102 — Smart Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5103 — Wifi Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5104 — Indoor thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5105 — Thermo-Hygrometer 2s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5106 — Air Quality Monitor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: temperature/humidity; PM2.5
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5107 — Thermo-Hygrometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: live dual-slot sub-sensor advertisements; additional gateway status/warning ingest parsers
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; Gateway status/warning acquisition missing; advertise live subset separately; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: status_warning; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5108 — Smart Thermometer R1

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5109 — Smart Thermometer P1

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PARSER_INGEST_ONLY
- BLE/local code present: pool parsers and ingest entities only; NO proven live acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Live gateway/scan-record acquisition route missing; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: pool; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5110 — Smart Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5111 — Thermometer R1 Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5112 — Thermometer R1 Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: two probes/humidity/battery, rotating readings
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5121 — Motion Sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: encrypted advertisement motion event; battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit; Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5122 — Button Sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: encrypted advertisement button press event; battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit; Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5123 — Door and Window Sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: encrypted advertisement window binary state; battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit; Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5124 — Vibration Sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: encrypted advertisement vibration event; battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit; Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5125 — Button Remote

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: encrypted advertisement button press event; battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit; Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5126 — Button Switch

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: encrypted advertisement button press event; battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit; Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5127 — Presence Sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: occupancy/motion advertisements; pure settings/status grammar separate
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; Settings/extras acquisition and entity wiring incomplete; do not count pure setters as live controls; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: presence_extras; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5129 — Outdoor Motion Sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: DISPUTED_SENSOR_MAPPING
- BLE/local code present: advertisement temperature/humidity/battery (UNVERIFIED for this SKU); active scan required; legacy temperature/humidity/battery entities only UNVERIFIED diagnostic; pure motion-settings grammar
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: APK says Outdoor Motion Sensor: motion acquisition unresolved; climate interpretation not proven; no valid motion coverage claim; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: motion; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5130 — Pressure Sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: encrypted advertisement pressure binary state and press event; battery; active scan required
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit; Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5140 — Smart CO₂ Monitor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: temperature/humidity; CO2
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5151 — Bluetooth WiFi Gateway

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; use existing APK helpers first; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5160 — Smart Outdoor Plug

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 3 outlet(s); extras=outlet_0, outlet_1, outlet_2
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Pairing/authentication, three outlets, readback, reconnect/proxy/app coexistence need real-device verification; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5161 — Smart Power Strip

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 3 outlet(s); extras=outlet_0, outlet_1, outlet_2
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Pairing/authentication, three outlets, readback, reconnect/proxy/app coexistence need real-device verification; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5171 — Smart Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5174 — Smart Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5177 — Smart Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5179 — Wifi Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery; active scan required
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5181 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: 1 probe temperatures/high alarms (fields depend on received packets)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5182 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: 2 probe temperatures/high alarms (fields depend on received packets)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5183 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: 1 probe temperatures/high alarms (fields depend on received packets)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5184 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: 4 probe temperatures/high alarms (fields depend on received packets)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5185 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: 2 probe temperatures/high alarms (fields depend on received packets)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5186 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5191 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: 1 probe temperatures/high alarms (fields depend on received packets); ambient temperature
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5192 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local meat-probe parser/acquisition; inspect exact APK callers; cloud account-MQTT evidence is not direct BLE; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5194 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local meat-probe parser/acquisition; inspect exact APK callers; cloud account-MQTT evidence is not direct BLE; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5196 — Wi-Fi Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local meat-probe parser/acquisition; inspect exact APK callers; cloud account-MQTT evidence is not direct BLE; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5198 — WiFi meat thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: 4 probe temperatures/high alarms (fields depend on received packets); probe low alarms
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5199 — Wi-FiMeat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local meat-probe parser/acquisition; inspect exact APK callers; cloud account-MQTT evidence is not direct BLE; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5210 — Thermo-Hygrometer mini

- APK: 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: 7.7.10 resource-listed; no exact local advertisement/GATT parser established; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: climate; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5220 — Smart Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement temperature/humidity/battery
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5310 — Smart Thermometer P2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PARSER_INGEST_ONLY
- BLE/local code present: pool parsers and ingest entities only; pure warning-close builder
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Live gateway/scan-record acquisition route missing; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: pool; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5610 — Wi-Fi Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local meat-probe parser/acquisition; inspect exact APK callers; cloud account-MQTT evidence is not direct BLE; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5830 — Water Leak Detector 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: pure gateway leak parser, NOT live acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here
- Still to finish/establish: Live gateway session/acquisition/entities missing; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_leak; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5901 — Smart Water Timer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: pure valve/read/gateway-status/IoT grammar, NOT live control
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Live local session/entities absent; prove close/duration/failure safety before wiring valve writes; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_timer; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6001 — LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6001]

### H6002 — Dimmable LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6002]

### H6003 — LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6003]

### H6004 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6004] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6004]

### H6005 — LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6005]

### H6006 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6006] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6006]

### H6008 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6008] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6008]

### H6009 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6009]

### H600A — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, power, scene, static; RGB; Kelvin 2700-6500; scenes (profile qualified)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H600A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H600A]

### H600B — Govee Smart Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H600B]

### H600C — Govee Smart Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H600C]

### H600D — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H600D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H600D]

### H6010 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6010]

### H6011 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6011]

### H6013 — Govee Smart Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6013]

### H601A — Smart LED Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H601A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H601A]

### H601B — Smart LED Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H601B]

### H601C — Smart LED Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, power, scene, static; RGB; Kelvin 2700-6500; scenes (profile qualified)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H601C]

### H601D — Smart LED Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H601D]

### H601E — Govee Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H601E]

### H601F — Govee Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: conditional CLOUD segmented zones: main 6, ring 0-5; optimistic
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Conditional segmented main/ring zones + reported normal light capabilities; no local zone equivalence
- Still to finish/establish: Local zone serializer/caller/transport not implemented; cloud zones do not resolve local gap; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6020 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6020] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6020]

### H6022 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; LAN-only matrix scene services and music presets
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 LAN compat fixed in v0.6.8; matrix/music physical acceptance not verified here; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6022] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6022]

### H6038 — Wall Sconces

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6038] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6038]

### H6039 — Wall Sconces

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=12; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6039] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6039]

### H6042 — RGBIC TV Light Bar 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=5; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6042] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6042]

### H6043 — RGBIC TV Light Bars 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6043] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6043]

### H6046 — RGBIC TV Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, read_domains, setup_required_read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_multi_layered_effects, music_modes, music_variants, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, boolean_controls; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, read_domains, setup_required_read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_multi_layered_effects, music_modes, music_variants, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, boolean_controls; eligible variants require actual firmware/hardware/Pact/string identity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6046] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6046]

### H6047 — Gaming Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6047] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6047]

### H6048 — Gaming Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6048] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6048]

### H6049 — DreamView P1S

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6049]

### H604A — DreamView G1 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H604A]

### H604B — DreamView G1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H604B]

### H604C — DreamView G1S Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H604C]

### H604D — DreamView G1S

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H604D]

### H6050 — RGB Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6050]

### H6051 — Table Lamp Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6051] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6051]

### H6052 — Aura Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6052] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6052]

### H6053 — RGBIC TV Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6053]

### H6054 — DreamView P1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6054]

### H6055 — Portable Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6055]

### H6056 — RGBIC TV Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6056] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6056]

### H6057 — Govee Night Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6057]

### H6058 — Portable Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6058]

### H6059 — Aura Mini

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6059] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6059]

### H605A — TV Backlight Kit

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H605A]

### H605B — DreamView T1 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H605B]

### H605C — RGBIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H605C]

### H605D — Govee Immersion Kit

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H605D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H605D]

### H6061 — Glide Hexa

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6061] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6061]

### H6062 — Govee Glide wall light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6062] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6062]

### H6063 — Gaming Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6063] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6063]

### H6065 — Govee Glide Y Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6065] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6065]

### H6066 — Glide Hexa Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6066] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6066]

### H6067 — Glide Tri

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6067] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6067]

### H6069 — Mini Panel Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, brightness, segments; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6069] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6069]

### H606A — Glide Hexa Ultra

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H606A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H606A]

### H6071 — Smart LED floor lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6071]

### H6072 — RGBICWW Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, music, power, scene, static; scenes (profile qualified); music presets: energetic, rhythm, bounce, hopping, beat, spray; settings: gradual
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=effect_workflows, read_domains, supports_rgb, supports_color_temperature, supports_low_blue_light, kelvin_direct_rgb, supports_advanced_effects, music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, music_params_require_activation, supports_segment_writes, supports_segment_brightness, scene_codes, advanced_diy_selector; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=8; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=effect_workflows, read_domains, supports_rgb, supports_color_temperature, supports_low_blue_light, kelvin_direct_rgb, supports_advanced_effects, music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, music_params_require_activation, supports_segment_writes, supports_segment_brightness, scene_codes, advanced_diy_selector; eligible variants require actual firmware/hardware/Pact/string identity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6072] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6072]

### H6073 — RGB LED Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6073] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6073]

### H6075 — Smart LED floor lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6075]

### H6076 — Floor Lamp Basic

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2700-6500; segment RGB (7); segment brightness; scenes (profile qualified); music presets: energetic, rhythm, bounce, hopping, beat, spray; settings: gradual
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=min_color_temp_kelvin, readback_min_color_temp_kelvin, music_modes, readback_music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, music_params_require_activation; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=7; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=min_color_temp_kelvin, readback_min_color_temp_kelvin, music_modes, readback_music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, music_params_require_activation; eligible variants require actual firmware/hardware/Pact/string identity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6076] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6076]

### H6078 — Cylinder Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6078] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6078]

### H6079 — Floor Lamp Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6079] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6079]

### H607C — Floor Lamp 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=13; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H607C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H607C]

### H6085 — Warm White LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6085]

### H6086 — RGB LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6086]

### H6087 — Fixture Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=12; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6087] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6087]

### H6088 — Cube Wall Sconces

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=6; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6088] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6088]

### H6089 — RGB LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6089]

### H608A — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H608A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H608A]

### H608B — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H608B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H608B]

### H608C — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H608C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H608C]

### H608D — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H608D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H608D]

### H6091 — Smart Galaxy Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6091]

### H6092 — Galaxy Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6092]

### H6093 — Star Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6093] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6093]

### H6094 — Star Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6094] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6094]

### H6095 — Star Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6095] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6095]

### H6097 — TV Backlight 3 Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, dreamview_operations, dreamview_reads, read_domains, setup_required_read_domains, supports_rgb, supports_installation_direction, supports_color_temperature, supports_custom_effects, supports_scenes, supports_video_mode, video_modes, supports_video_capture_region, supports_video_saturation, supports_video_sound_effects, supports_multi_layered_effects, supports_white_balance, supports_white_balance_readback, supports_relative_brightness, supports_blank_screen, supports_black_border, music_modes, music_variants, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, supports_power_on_behaviour; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, dreamview_operations, dreamview_reads, read_domains, setup_required_read_domains, supports_rgb, supports_installation_direction, supports_color_temperature, supports_custom_effects, supports_scenes, supports_video_mode, video_modes, supports_video_capture_region, supports_video_saturation, supports_video_sound_effects, supports_multi_layered_effects, supports_white_balance, supports_white_balance_readback, supports_relative_brightness, supports_blank_screen, supports_black_border, music_modes, music_variants, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, supports_power_on_behaviour; eligible variants require actual firmware/hardware/Pact/string identity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6097]

### H6098 — RGBIC TV Backlight 3S

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6098]

### H6099 — TV Backlight 3 Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2000-9000; segment RGB (14); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny; device video modes: movie, game; device DreamView: delete_group, member_brightness, member_connect, replace_group, same_brightness, saturation, sound, switch_group, video_settings
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6099]

### H609D — Galaxy Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H609D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H609D]

### H60A0 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60A0] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H60A0]

### H60A1 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, power, scene, static; scenes (profile qualified)
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=13; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=; eligible variants require actual firmware/hardware/Pact/string identity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60A1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H60A1]

### H60A4 — Square Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=11; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60A4] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H60A4]

### H60A6 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, power, scene, static; scenes (profile qualified)
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=boolean_controls, supports_power_on_behaviour; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=boolean_controls, supports_power_on_behaviour; eligible variants require actual firmware/hardware/Pact/string identity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60A6] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H60A6]

### H60B0 — Uplighter Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; onboard music presets; top/side/bottom power; bottom-zone Kelvin; ripple speed
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Preset/zone state optimistic; music readback and remaining device-resident custom/palette features unresolved; do not recreate phone audio processing; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60B0] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H60B0]

### H60B1 — Torchiere Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60B1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H60B1]

### H60B2 — Tree Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60B2] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H60B2]

### H60B3 — Uplighter Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60B3]

### H60C1 — Pendant Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60C1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H60C1]

### H6101 — TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6102 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_grammar, read_domains, setup_required_read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_advanced_effects, supports_multi_layered_effects, music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, supports_music_color, static_readback_kelvin, static_readback_zero_kelvin_is_rgb, static_readback_gradual, whole_device_mask, segment_count, segment_group_size, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, advanced_diy_selector, diy_requires_upload_ack, boolean_controls, effect_readback; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_grammar, read_domains, setup_required_read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_advanced_effects, supports_multi_layered_effects, music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, supports_music_color, static_readback_kelvin, static_readback_zero_kelvin_is_rgb, static_readback_gradual, whole_device_mask, segment_count, segment_group_size, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, advanced_diy_selector, diy_requires_upload_ack, boolean_controls, effect_readback; eligible variants require actual firmware/hardware/Pact/string identity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6102]

### H6103 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6104 — TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6104]

### H6105 — TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6105]

### H6107 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6107]

### H6109 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6109]

### H610A — Govee Glide Lively

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H610A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H610A]

### H610B — Glide Music Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H610B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H610B]

### H6110 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6110] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6110]

### H6113 — Car Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6113]

### H6114 — Car Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6114]

### H6116 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6116]

### H6117 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6117] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6117]

### H6118 — Car Led Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6118]

### H6119 — Car Led Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6119]

### H611A — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H611A]

### H611B — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H611Z — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6121 — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6121]

### H6123 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6125 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: power
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=name, command_ack_grammar, command_operations, colour_mode_query_selector, effect_grammar, read_domains, setup_required_read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_advanced_effects, supports_multi_layered_effects, music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, physical_ic_count, supports_music_color, static_readback_kelvin, static_readback_zero_kelvin_is_rgb, static_readback_gradual, whole_device_mask, segment_count, segment_group_size, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, connection_idle_timeout, scene_catalogue_sku, local_scenes, advanced_diy_selector, a1_diy_selector, diy_requires_upload_ack, boolean_controls, effect_readback; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=name, command_ack_grammar, command_operations, colour_mode_query_selector, effect_grammar, read_domains, setup_required_read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_advanced_effects, supports_multi_layered_effects, music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, physical_ic_count, supports_music_color, static_readback_kelvin, static_readback_zero_kelvin_is_rgb, static_readback_gradual, whole_device_mask, segment_count, segment_group_size, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, connection_idle_timeout, scene_catalogue_sku, local_scenes, advanced_diy_selector, a1_diy_selector, diy_requires_upload_ack, boolean_controls, effect_readback; eligible variants require actual firmware/hardware/Pact/string identity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6125]

### H6126 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6126]

### H6127 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6127]

### H6129 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6129]

### H612A — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H612A]

### H612B — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H612B]

### H612C — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H612C]

### H612D — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H612D]

### H612E — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612E]

### H612F — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=5; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612F] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H612F]

### H6135 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6135]

### H6137 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6137]

### H6138 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; pure scene/music/read helpers in apk_trace_protocol (NOT live rich-profile wiring)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Rich profile/status/effect integration and runtime routing still missing; pure helpers are not completion; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6138]

### H6139 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6139]

### H613A — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H613A]

### H613B — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H613B]

### H613C — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H613C]

### H613D — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H613D]

### H613E — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; Kelvin 2000-9000
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Historical owner-verified RGB + approximately 5000 K only; not every feature/transport/current release
- Code references: const.MODEL_PROFILES[H613E]

### H613F — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H613F]

### H613G — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6141 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6141] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6141]

### H6142 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6142]

### H6143 — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6143] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6143]

### H6144 — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6144] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6144]

### H6145 — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6145]

### H6146 — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6146]

### H6147 — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6147]

### H6148 — RGBWW Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6148]

### H6149 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H614A — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H614A]

### H614B — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H614B]

### H614C — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H614C]

### H614E — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H614E]

### H6154 — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6154]

### H6159 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6159] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6159]

### H615A — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H615A]

### H615B — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H615B]

### H615C — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H615C]

### H615D — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H615D]

### H615E — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615E] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H615E]

### H6160 — Smart Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6160]

### H6161 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6161]

### H6163 — Smart Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6163] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6163]

### H6164 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6165 — Rock Light

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6165]

### H6166 — Rock Light

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6166]

### H6167 — RGBIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=12; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6167] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6167]

### H6168 — RGBIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6168] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6168]

### H6169 — RGBIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6169] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6169]

### H616B — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H616B]

### H616C — Outdoor Strip Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H616C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H616C]

### H616D — Outdoor Strip Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H616D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H616D]

### H616E — Outdoor Strip Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H616E] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H616E]

### H6170 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6170]

### H6171 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6171]

### H6172 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; segment RGB (15)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6172] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6172]

### H6173 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6173] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6173]

### H6175 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6175] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6175]

### H6176 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6176] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6176]

### H6178 — TV Backlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6178]

### H6179 — TV Backlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2000-9000; scenes (profile qualified); music presets: mode_0, mode_1
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=supports_custom_effects, supports_multi_layered_effects, diy_upload_transport, boolean_controls, restarting_boolean_controls; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=supports_custom_effects, supports_multi_layered_effects, diy_upload_transport, boolean_controls, restarting_boolean_controls; eligible variants require actual firmware/hardware/Pact/string identity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6179]

### H617A — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617A]

### H617C — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny; settings: gradual
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617C]

### H617E — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617E] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H617E]

### H617F — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617F]

### H617G — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6181 — TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6181]

### H6182 — TV Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6182] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6182]

### H6184 — Car Underglow Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6184]

### H6185 — Car Underglow Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6185]

### H6188 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6188]

### H618A — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H618A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H618A]

### H618C — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H618C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H618C]

### H618E — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H618E] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H618E]

### H618F — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; segment RGB (15)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H618F] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H618F]

### H618G — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H618G]

### H6192 — Motorcycle LED Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6194 — Motorcycle LED Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6194]

### H6195 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6195]

### H6196 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6196]

### H6197 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6198 — DreamView T1S

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6198]

### H6199 — DreamView T1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling; device video modes: movie, game
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=dreamview_operations, dreamview_reads; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=dreamview_operations, dreamview_reads; eligible variants require actual firmware/hardware/Pact/string identity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6199]

### H619A — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H619A]

### H619B — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H619B]

### H619C — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H619C]

### H619D — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H619D]

### H619E — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619E] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H619E]

### H619Z — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; Kelvin 2000-9000
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619Z] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H619Z]

### H61A0 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A0] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61A0]

### H61A1 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61A1]

### H61A2 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A2] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61A2]

### H61A3 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A3] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61A3]

### H61A4 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H61A5 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61A5]

### H61A8 — Outdoor Neon Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A8] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61A8]

### H61A9 — Outdoor Neon Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A9] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61A9]

### H61B1 — RGBICW LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61B1]

### H61B2 — TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B2] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61B2]

### H61B3 — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B3] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61B3]

### H61B5 — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61B5]

### H61B6 — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B6] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61B6]

### H61B8 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B8] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61B8]

### H61B9 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B9] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61B9]

### H61BA — RGBICW LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61BA] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61BA]

### H61BC — RGBICW LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61BC] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61BC]

### H61BE — RGBICW LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61BE] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61BE]

### H61C2 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61C2] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61C2]

### H61C3 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61C3] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61C3]

### H61C5 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61C5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61C5]

### H61D2 — Neon Rope Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61D2]

### H61D3 — Neon Rope Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61D3] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61D3]

### H61D4 — Neon Rope Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61D4]

### H61D5 — Neon Rope Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61D5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61D5]

### H61D6 — Neon Rope Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61D6] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61D6]

### H61E0 — LED Strip Light M1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61E0] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61E0]

### H61E1 — LED Strip Light M1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61E1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61E1]

### H61E5 — COB Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=12; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61E5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61E5]

### H61E6 — COB Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61E6] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61E6]

### H61F2 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=4; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61F2] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61F2]

### H61F5 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2700-6500; segment RGB (10); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny, splash, spring, meteor, ripple, orbit; settings: gradual
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61F5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61F5]

### H61F6 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61F6] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H61F6]

### H6250 — 2-in-1 String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6350 — Net Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6350]

### H6351 — Net Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6351]

### H6601 — AI Gaming Sync Box Kit

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6601]

### H6602 — AI Gaming Sync Box

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6602]

### H6603 — AI Sync Box Kit

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6603]

### H6604 — AI Sync Box strip

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6604]

### H6608 — Gaming Light Kit G1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6608]

### H6609 — Gaming Light Strip G1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6609] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6609]

### H6611 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6630 — Gaming Pixel Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6630] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6630]

### H6631 — Gaming Pixel Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6631] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6631]

### H6640 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=14; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6640] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6640]

### H6641 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=14; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6641] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6641]

### H6660 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6671 — RGBWIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=14; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6671] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6671]

### H6672 — RGBWIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6672] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6672]

### H6690 — TV Backlight 3 Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6690]

### H66A0 — TV Backlight 3 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2700-6500; segment RGB (14); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, splash, spring, painting, beat, windmill, flowing_light; device video modes: movie, game; device DreamView: delete_group, member_brightness, member_connect, replace_group, same_brightness, saturation, sound, switch_group, video_settings
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H66A0]

### H66A1 — TV Backlight 3 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H66A1]

### H6800 — Christmas Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6800] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6800]

### H6810 — Net Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6810] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6810]

### H6811 — Net Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6811] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6811]

### H6820 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6821 — Meteor Shower Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6821]

### H6840 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6840] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6840]

### H6841 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6841] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6841]

### H6842 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6842]

### H6843 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6843]

### H6850 — Govee Ball Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6850]

### H6860 — C9 String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6860] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6860]

### H6861 — C9 String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6861] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6861]

### H6870 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6870] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6870]

### H6871 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6871] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H6871]

### H7001 — String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7001]

### H7002 — String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7002]

### H7004 — Plant Grow Lights

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7004]

### H7005 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7006 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7007 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7008 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7010 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7010]

### H7011 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7011]

### H7012 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7012] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7012]

### H7013 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7013] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7013]

### H7014 — Smart plug

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7015 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; segment RGB (15)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7015]

### H7016 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7016]

### H7017 — Plant Grow Lights

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7017]

### H7019 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7019]

### H7020 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_multi_layered_effects, music_modes, music_variants, configured_string_counts, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, boolean_controls; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_multi_layered_effects, music_modes, music_variants, configured_string_counts, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, boolean_controls; eligible variants require actual firmware/hardware/Pact/string identity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7020] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7020]

### H7021 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7021] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7021]

### H7022 — String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7022]

### H7023 — String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7023]

### H7024 — String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7024]

### H7025 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags in JSON); RGB; Kelvin 2700-6500; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: rhythm, sway, flow, star, twinkle, hopping, rolling, day_and_night, piano_keys, separation
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7025] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7025]

### H7026 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7026] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7026]

### H7027 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7027] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7027]

### H7028 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7028] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7028]

### H7029 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7029]

### H702A — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H702A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H702A]

### H702B — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H702B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H702B]

### H702C — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H702C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H702C]

### H7030 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7030]

### H7031 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7031]

### H7032 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7032]

### H7033 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7033] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7033]

### H7037 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7037] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7037]

### H7038 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7038] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7038]

### H7039 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7039] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7039]

### H703A — Dots String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H703A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H703A]

### H703B — Dots String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H703B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H703B]

### H7040 — Camping lantern

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7040]

### H7041 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7041] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7041]

### H7042 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7042] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7042]

### H7045 — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7045] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7045]

### H7046 — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7046] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7046]

### H7050 — Smart Ground Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7050] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7050]

### H7051 — Smart Ground Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7051] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7051]

### H7052 — Outdoor Ground Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7052] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7052]

### H7053 — Outdoor Ground Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7053] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7053]

### H7055 — RGBIC Path Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7055] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7055]

### H7056 — Pathway Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7056] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7056]

### H7057 — Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7057] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7057]

### H7058 — Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7058] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7058]

### H705A — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H705A]

### H705B — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H705B]

### H705C — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H705C]

### H705D — Permanent Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=9; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H705D]

### H705E — Permanent Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705E] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H705E]

### H705F — Permanent Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705F] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H705F]

### H7060 — Smart Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7060] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7060]

### H7061 — Smart Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7061] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7061]

### H7062 — Smart Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7062] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7062]

### H7063 — Triad Flood Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7063] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7063]

### H7065 — RGBIC Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7065] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7065]

### H7066 — RGBIC Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7066] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7066]

### H7067 — Outdoor Deck Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7067] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7067]

### H7068 — Outdoor Deck Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7068]

### H7069 — Outdoor Deck Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7069]

### H706A — Permanent Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H706A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H706A]

### H706B — Permanent Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H706B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H706B]

### H706C — Permanent Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H706C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H706C]

### H7070 — Projector Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7070] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7070]

### H7071 — Decoration Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7071] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7071]

### H7072 — Lamp Post Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7072] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7072]

### H7073 — Projector Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7073] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7073]

### H7075 — Outdoor Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7075] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7075]

### H7076 — UpDown Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7076] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7076]

### H7078 — Outdoor Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=4; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7078] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7078]

### H707A — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H707A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H707A]

### H707B — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H707B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H707B]

### H707C — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H707C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H707C]

### H7085 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7086 — Garden Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7086] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7086]

### H7087 — Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7087] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7087]

### H7090 — Car Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7090]

### H7092 — Car Underglow Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7092]

### H7093 — Outdoor Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=2; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7093] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7093]

### H7094 — Outdoor Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7094] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H7094]

### H7095 — Car Interior Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7095]

### H70A1 — Outdoor Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70A1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70A1]

### H70A2 — Outdoor Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70A2] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70A2]

### H70A3 — Outdoor Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70A3] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70A3]

### H70B1 — Smart Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70B1]

### H70B3 — Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B3] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70B3]

### H70B4 — Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B4]

### H70B5 — Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70B5]

### H70B6 — Curtain Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B6] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70B6]

### H70B8 — Lightwall

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B8] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70B8]

### H70BC — 400LED Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70BC] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70BC]

### H70C1 — RGBIC String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70C1]

### H70C2 — RGBIC String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C2] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70C2]

### H70C4 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C4] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70C4]

### H70C5 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70C5]

### H70C6 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json | 7.7.10:localSkuComponentConfigs.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H70C7 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C7] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70C7]

### H70C8 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json | 7.7.10:localSkuComponentConfigs.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H70C9 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C9] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70C9]

### H70CB — RGBIC String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70CB]

### H70D1 — Icicle Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70D1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70D1]

### H70D2 — Icicle Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70D2] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70D2]

### H70D3 — Icicle Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70D3] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H70D3]

### H7100 — Smart Tower Fan

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7101 — Smart Tower Fan

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode, shake; mode choices: gear, auto, sleep, natural, storm
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; Encrypted fan identity/session and oscillation route conflicts still need physical validation; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7111/ble/controller/Mode{,Gear,Auto,Custom,Cur,Shake}Controller.java | dex5 h7111/adjust/Mode.java | dex5 h7111/pact/Support.java (H7101/H7102)

### H7102 — Smart Tower Fan

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode, shake; mode choices: gear, auto, sleep, natural, storm
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7111/ble/controller/Mode{,Gear,Auto,Custom,Cur,Shake}Controller.java | dex5 h7111/adjust/Mode.java | dex5 h7111/pact/Support.java (H7101/H7102)

### H7103 — Smart Mini Tower Fan

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode, shake; mode choices: gear, auto, sleep, natural
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Mode byte values differ from h7111 (auto=2, custom=5); do not merge.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7105/ble/controller/H7105{Mode,Shake}Controller.java | dex5 h7105/adjust/{Mode,ShakeBean}.java | dex5 h7105/pact/Support.java (H7103/H7107)

### H7105 — Smart Tower Fan 2 Max

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode, shake; mode choices: gear, auto, sleep, natural
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Mode byte values differ from h7111 (auto=2, custom=5); do not merge.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7105/ble/controller/H7105{Mode,Shake}Controller.java | dex5 h7105/adjust/{Mode,ShakeBean}.java | dex5 h7105/pact/Support.java (H7103/H7107)

### H7106 — Smart Tower Fan 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: No BLE controller package in evidence; power-only stays as-is.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; Beyond-power appliance layout insufficient; do not infer sibling controls; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7106/config/H7106TempConfigObject.java

### H7107 — Smart Tower Fan 2 Max

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode, shake; mode choices: gear, auto, sleep, natural
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Mode byte values differ from h7111 (auto=2, custom=5); do not merge.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7105/ble/controller/H7105{Mode,Shake}Controller.java | dex5 h7105/adjust/{Mode,ShakeBean}.java | dex5 h7105/pact/Support.java (H7103/H7107)

### H7111 — Smart Air Circulator

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode, shake; mode choices: gear, auto, sleep, natural, storm
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; Encrypted fan identity/session and oscillation route conflicts still need physical validation; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7111/ble/controller/Mode{,Gear,Auto,Custom,Cur,Shake}Controller.java | dex5 h7111/adjust/Mode.java | dex5 h7111/pact/Support.java (H7101/H7102)

### H7112 — Air Circulator Fan 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Mode bean exists but no mode controller serializer in dex5; write layout unproven, so no builder is offered.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; Beyond-power appliance layout insufficient; mode bean is not a write serializer; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7112/bean/Mode.java | dex5 h7112/BleSwitchCmdBuilderV1.java

### H7120 — Mini Air Purifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: air_quality, gear, mode; mode choices: gear, auto, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7120/ble/controller/{Mode,StateInfo}Controller.java | dex5 h7120/adjust/{Mode,ModeInfo}.java

### H7121 — Smart Air Purifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: child_lock, filter, gear
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Gear is cmd 0x05 payload [gear] alone, not [mode, gear].; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7121/ble/controller/{Gear,ChildLock,FilterState,IndicatorLight,NightLight}Controller.java | dex5 h7121/BleProtocolConstants.java

### H7122 — Smart Air Purifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: air_quality, child_lock, filter, gear, mode, timer; mode choices: gear, auto, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: CustomModeController alone uses the sync pro 0x3A.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7122/ble/controller/{Mode,CustomMode,AirQuality,ChildLock,FilterState,TimerGroupControllerV3}.java | dex5 h7122/adjust/{Mode,ModeInfo}.java

### H7123 — Smart Pet Air Purifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: air_quality, gear, mode; mode choices: gear, auto, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7123/ble/controller/{Mode,StateInfo}Controller.java | dex5 h7123/adjust/{Mode,ModeInfo}.java

### H7124 — Air Purifier 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode; mode choices: gear, auto, sleep, turbo
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Support.java gates some features on hardware+firmware pairs (e.g. H712C hw 4.01.00/fw>=1.00.12); mode frame itself is shared.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7129/ble/controller/ModeController.java | dex5 h7129/bean/{Mode,ModeInfo}.java | dex5 h7129/H7129ApplicationImp.java (H7124/H7128/H712C) | dex5 h7129/pact/Support.java

### H7126 — Smart Air Purifier

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7126/ble/controller/Mode{Gear,Custom,Cur}Controller.java | dex5 h7126/ble/controller/bean/Mode.java | dex5 h7126/H7126ApplicationImp.java (H7127)

### H7127 — Smart Air Purifier

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7126/ble/controller/Mode{Gear,Custom,Cur}Controller.java | dex5 h7126/ble/controller/bean/Mode.java | dex5 h7126/H7126ApplicationImp.java (H7127)

### H7128 — Air Purifier 2 Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode; mode choices: gear, auto, sleep, turbo
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Support.java gates some features on hardware+firmware pairs (e.g. H712C hw 4.01.00/fw>=1.00.12); mode frame itself is shared.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7129/ble/controller/ModeController.java | dex5 h7129/bean/{Mode,ModeInfo}.java | dex5 h7129/H7129ApplicationImp.java (H7124/H7128/H712C) | dex5 h7129/pact/Support.java

### H7129 — Air Purifier 2 Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode; mode choices: gear, auto, sleep, turbo
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Support.java gates some features on hardware+firmware pairs (e.g. H712C hw 4.01.00/fw>=1.00.12); mode frame itself is shared.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7129/ble/controller/ModeController.java | dex5 h7129/bean/{Mode,ModeInfo}.java | dex5 h7129/H7129ApplicationImp.java (H7124/H7128/H712C) | dex5 h7129/pact/Support.java

### H712C — Air Purifier 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, mode; mode choices: gear, auto, sleep, turbo
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Support.java gates some features on hardware+firmware pairs (e.g. H712C hw 4.01.00/fw>=1.00.12); mode frame itself is shared.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7129/ble/controller/ModeController.java | dex5 h7129/bean/{Mode,ModeInfo}.java | dex5 h7129/H7129ApplicationImp.java (H7124/H7128/H712C) | dex5 h7129/pact/Support.java

### H7130 — Smart Heater

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: child_lock, constant_temp, gear, not_disturb, rotate, timer
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Gear is cmd 0x05 payload [gear] alone. Constant-temp V1/V3 share cmd 0x1A; V3 sets bit7 of the temp high byte for Fahrenheit.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7130/ble/controller/{Gear,ConstantTemperature,ChildLock,Rotate,DelayOff,TimerGroup,NotDisturb}Controller.java | dex5 h7130/BleProtocolConstants.java | dex5 h7130/pact/Support.java (H713A)

### H7131 — Smart Space Heater

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode; mode choices: gear, fan
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is SKU+firmware gated (Support.t); see build_heater_auto_write variant parameter.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7132/ble/controller/{Mode,ConstantTemperature,CommonSwitch}Controller.java | dex5 h7132/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7132/pact/Support.java (H7131/H713B)

### H7132 — Smart Space Heater

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode; mode choices: gear, fan
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is SKU+firmware gated (Support.t); see build_heater_auto_write variant parameter.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7132/ble/controller/{Mode,ConstantTemperature,CommonSwitch}Controller.java | dex5 h7132/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7132/pact/Support.java (H7131/H713B)

### H7133 — Space Heater Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp_read, gear, mode, swing_leaf, timer; mode choices: gear, fan, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload variant is chosen by SKU list in h7135/pact/Support (H7136/H7137/H7138/H713D/H713E take the new layout).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7133/ble/controller/{Mode,ConstantTemperature,SwingLeaf,WorkStatus,CommonSwitch}Controller.java | dex18 base_h71xx/sku_base/protocol/ModeHeater.java | dex5 h7133/adjust/ModeAuto.java

### H7134 — Smart Space Heater Max

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode, timer; mode choices: gear, fan, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType/protocol gated (Support.F: goods 153 needs protocol>=1.2; 214/215/222/237/252 always new layout).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7135/ble/controller/{Mode,ConstantTemperature,CommonSwitch,TimerGroupController7135}Controller.java | dex5 h7135/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7135/pact/Support.java (SKU list)

### H7135 — Heater Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode, timer; mode choices: gear, fan, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType/protocol gated (Support.F: goods 153 needs protocol>=1.2; 214/215/222/237/252 always new layout).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7135/ble/controller/{Mode,ConstantTemperature,CommonSwitch,TimerGroupController7135}Controller.java | dex5 h7135/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7135/pact/Support.java (SKU list)

### H7136 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode, timer; mode choices: gear, fan, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType/protocol gated (Support.F: goods 153 needs protocol>=1.2; 214/215/222/237/252 always new layout).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7135/ble/controller/{Mode,ConstantTemperature,CommonSwitch,TimerGroupController7135}Controller.java | dex5 h7135/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7135/pact/Support.java (SKU list)

### H7137 — Heater 2 Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode, timer; mode choices: gear, fan, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType/protocol gated (Support.F: goods 153 needs protocol>=1.2; 214/215/222/237/252 always new layout).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7135/ble/controller/{Mode,ConstantTemperature,CommonSwitch,TimerGroupController7135}Controller.java | dex5 h7135/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7135/pact/Support.java (SKU list)

### H7138 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode, timer; mode choices: gear, fan, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType/protocol gated (Support.F: goods 153 needs protocol>=1.2; 214/215/222/237/252 always new layout).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7135/ble/controller/{Mode,ConstantTemperature,CommonSwitch,TimerGroupController7135}Controller.java | dex5 h7135/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7135/pact/Support.java (SKU list)

### H713A — Smart Heater

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: child_lock, constant_temp, gear, not_disturb, rotate, timer
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Gear is cmd 0x05 payload [gear] alone. Constant-temp V1/V3 share cmd 0x1A; V3 sets bit7 of the temp high byte for Fahrenheit.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7130/ble/controller/{Gear,ConstantTemperature,ChildLock,Rotate,DelayOff,TimerGroup,NotDisturb}Controller.java | dex5 h7130/BleProtocolConstants.java | dex5 h7130/pact/Support.java (H713A)

### H713B — Smart Space Heater

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode; mode choices: gear, fan
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is SKU+firmware gated (Support.t); see build_heater_auto_write variant parameter.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7132/ble/controller/{Mode,ConstantTemperature,CommonSwitch}Controller.java | dex5 h7132/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7132/pact/Support.java (H7131/H713B)

### H713C — Heater Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode, timer; mode choices: gear, fan, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType/protocol gated (Support.F: goods 153 needs protocol>=1.2; 214/215/222/237/252 always new layout).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7135/ble/controller/{Mode,ConstantTemperature,CommonSwitch,TimerGroupController7135}Controller.java | dex5 h7135/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7135/pact/Support.java (SKU list)

### H713E — Heater 2 Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: constant_temp, gear, mode, timer; mode choices: gear, fan, sleep
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType/protocol gated (Support.F: goods 153 needs protocol>=1.2; 214/215/222/237/252 always new layout).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7135/ble/controller/{Mode,ConstantTemperature,CommonSwitch,TimerGroupController7135}Controller.java | dex5 h7135/adjust/{Mode,ModeInfo,ModeAuto}.java | dex5 h7135/pact/Support.java (SKU list)

### H7140 — Smart Humidifier Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, gear_position
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7140/ble/controller/{H7140Mode,GearPosition}Controller.java | dex5 h7140/model/Mode.java | dex5 h7140/Support.java (H7146/H714E)

### H7141 — Smart Humidifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: auto_humidity, gear, mode; mode choices: gear, auto
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7141/ble/controller/Mode{Gear,Auto,Custom,Cur}Controller.java | dex5 h7141/adjust/{Mode,ModeAuto,ModeCustom}.java | dex5 h7141/BleProtocolConstants.java

### H7142 — Smart Humidifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: auto_humidity, gear, mode; mode choices: gear, auto
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7142/ble/controller/Mode{Gear,Auto,Custom,Cur}Controller.java | dex5 h7142/adjust/{Mode,ModeAuto,ModeCustom}.java

### H7143 — Smart Humidifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7143/ble/controller/{H7143Mode,CommonSwitch}Controller.java | dex5 h7143/adjust/{Mode,ModeInfo}.java

### H7145 — Smart Humidifier 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, water_level
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7145/ble/controller/{H7145Mode,CommonSwitch,WaterVield,ReadSwitch}Controller.java | dex5 h7145/adjust/{Mode,ModeInfo}.java | dex5 h7145/Support.java (H7147/H7148)

### H7146 — Smart Mini Humidifier

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, gear_position
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7140/ble/controller/{H7140Mode,GearPosition}Controller.java | dex5 h7140/model/Mode.java | dex5 h7140/Support.java (H7146/H714E)

### H7147 — Smart Mini Humidifier

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, water_level
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7145/ble/controller/{H7145Mode,CommonSwitch,WaterVield,ReadSwitch}Controller.java | dex5 h7145/adjust/{Mode,ModeInfo}.java | dex5 h7145/Support.java (H7147/H7148)

### H7148 — Smart Humidifier 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, water_level
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7145/ble/controller/{H7145Mode,CommonSwitch,WaterVield,ReadSwitch}Controller.java | dex5 h7145/adjust/{Mode,ModeInfo}.java | dex5 h7145/Support.java (H7147/H7148)

### H7149 — Humidifier 2 Lite (6L)

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear; rhythm write per family path
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Only the rhythm [mode, value] write is in dex5; read/auto serializers live outside the extracted package, so only that write is offered (build_mode_value_write).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; Beyond evidenced power/rhythm functions unresolved; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7149/bean/{Mode,ModeInfo}.java | dex5 h7149/ble/controller/RhythmModeController.java

### H714E — Smart Humidifier Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: gear, gear_position
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7140/ble/controller/{H7140Mode,GearPosition}Controller.java | dex5 h7140/model/Mode.java | dex5 h7140/Support.java (H7146/H714E)

### H7150 — Smart Dehumidifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: auto_humidity, child_lock, gear, mode; mode choices: gear, auto, dry_clothes
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7150/ble/controller/Mode{Gear,Auto,Cur}Controller.java | dex5 h7150/ble/controller/LockControllerV1.java | dex5 h7150/adjust/{Mode,ModeAuto}.java

### H7151 — Smart Dehumidifier Max

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: dehumidifier_state, gear, mode, timer; mode choices: gear, dry_clothes
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType gated (ModeAuto.e.a(goodsType,...)); gear/current/lock/status frames are shared. LockControllerV1 pro depends on a constructor flag (0x33 vs sync 0x3A).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7151/ble/controller/Mode{Gear,Cur,Auto,Child}Controller.java | dex5 h7151/ble/controller/{LockControllerV1,DeviceStatus,CommonSwitch}Controller.java | dex5 h7151/Support.java (H7152/H7153)

### H7152 — Smart Dehumidifier Max

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: dehumidifier_state, gear, mode, timer; mode choices: gear, dry_clothes
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType gated (ModeAuto.e.a(goodsType,...)); gear/current/lock/status frames are shared. LockControllerV1 pro depends on a constructor flag (0x33 vs sync 0x3A).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7151/ble/controller/Mode{Gear,Cur,Auto,Child}Controller.java | dex5 h7151/ble/controller/{LockControllerV1,DeviceStatus,CommonSwitch}Controller.java | dex5 h7151/Support.java (H7152/H7153)

### H7153 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: dehumidifier_state, gear, mode, timer; mode choices: gear, dry_clothes
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Auto payload is goodsType gated (ModeAuto.e.a(goodsType,...)); gear/current/lock/status frames are shared. LockControllerV1 pro depends on a constructor flag (0x33 vs sync 0x3A).; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7151/ble/controller/Mode{Gear,Cur,Auto,Child}Controller.java | dex5 h7151/ble/controller/{LockControllerV1,DeviceStatus,CommonSwitch}Controller.java | dex5 h7151/Support.java (H7152/H7153)

### H7160 — Smart Humidifier

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: auto_humidity, gear, mode; mode choices: gear, auto
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7160/ble/controller/Mode{Gear,Auto,Custom,Cur}Controller.java | dex5 h7160/adjust/{Mode,ModeAuto,ModeCustom}.java

### H7161 — Aroma Diffuser Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: h7161_custom, mode; mode choices: atmosphere
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Mode values are custom=1/atmosphere=2, unlike every other family. Custom fog/lighting/voice payloads are bean-specific; only the mode-select and query frames are offered here.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; V066-R2 FIXED in v0.6.8: explicit voice volume/code zero preserved by appliance_coordinator.py (None filled from known state, else raises rather than inventing a value).; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7161/ble/controller/{Mode,ModeCustom,AtmosphereList,UncoveringRemind}Controller.java | dex5 h7161/adjust/Mode.java | dex5 h7161/Support.java (H7162)

### H7162 — Smart Aroma Diffuser

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: h7161_custom, mode; mode choices: atmosphere
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Mode values are custom=1/atmosphere=2, unlike every other family. Custom fog/lighting/voice payloads are bean-specific; only the mode-select and query frames are offered here.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; V066-R2 FIXED in v0.6.8: explicit voice volume/code zero preserved by appliance_coordinator.py (None filled from known state, else raises rather than inventing a value).; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7161/ble/controller/{Mode,ModeCustom,AtmosphereList,UncoveringRemind}Controller.java | dex5 h7161/adjust/Mode.java | dex5 h7161/Support.java (H7162)

### H7170 — Smart Kettle

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: delay_start, equipment_status, keep_warm, kettle_diy; water temperature
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: H7175 mode/keep-warm/delay writes use sync pro 0x3A; H7170 uses 0x33. Pass the model so the right pro is chosen.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7170/ble/controller/{ModeCur,KeepWarm,ModeStart,BeepSwitch,EquipmentStatus}Controller.java | dex5 h7175/ble/controller/{Mode,ModeCur,KeepWarm,DefiniteTime}Controller.java | dex5 h7170/adjust/{Mode,KeepWarm,DelayStartInfo}.java

### H7171 — Smart Kettle

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: delay_start, equipment_status, keep_warm; water temperature
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Keep-warm/beep/sensor-unit writes are plain 0x33 in this package; mode and delay-start writes are sync 0x3A.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7171/ble/controller/{ModeCur,KeepWarm,ModeStart,BeepSwitch,SensorUnit}Controller.java | dex5 h7171/adjust/Mode.java | dex5 h7171/Support.java (H717A)

### H7172 — Smart Ice Maker

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: delay_start, equipment_status, ice_size; ice-maker work status
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Power/work-status already in appliance_protocol.py; this adds ice size, delay start and the cmd 0x1F base switches.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7172/ble/controller/{IceSize,DelayStart,BaseSwitch,EquipmentStatus}Controller.java | dex5 h7172/adjust/{Mode,DelayStartInfo}.java | dex5 h7172/Support.java (H7178/H717D)

### H7173 — Electric Kettle Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: delay_start, equipment_status, keep_warm, kettle_mode_temp, mode; mode choices: diy, boil, tea, coffee, seek
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7173/ble/controller/{ModeWriteTemp,ModeCurWrite,KeepWarm,DefiniteTime,SettingSwitch}Controller.java | dex5 h7173/adjust/{Mode,KeepWarm,DelayStartInfo}.java

### H7175 — Gooseneck Kettle Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: delay_start, equipment_status, keep_warm, kettle_mode_temp, mode; mode choices: diy, green_tea, oolong_tea, coffee, red_tea, slider; water temperature
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: H7175 mode/keep-warm/delay writes use sync pro 0x3A; H7170 uses 0x33. Pass the model so the right pro is chosen.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7170/ble/controller/{ModeCur,KeepWarm,ModeStart,BeepSwitch,EquipmentStatus}Controller.java | dex5 h7175/ble/controller/{Mode,ModeCur,KeepWarm,DefiniteTime}Controller.java | dex5 h7170/adjust/{Mode,KeepWarm,DelayStartInfo}.java

### H7178 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: delay_start, equipment_status, ice_size; ice-maker work status
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Power/work-status already in appliance_protocol.py; this adds ice size, delay start and the cmd 0x1F base switches.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7172/ble/controller/{IceSize,DelayStart,BaseSwitch,EquipmentStatus}Controller.java | dex5 h7172/adjust/{Mode,DelayStartInfo}.java | dex5 h7172/Support.java (H7178/H717D)

### H717A — Smart Kettle Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: delay_start, equipment_status, keep_warm
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Keep-warm/beep/sensor-unit writes are plain 0x33 in this package; mode and delay-start writes are sync 0x3A.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7171/ble/controller/{ModeCur,KeepWarm,ModeStart,BeepSwitch,SensorUnit}Controller.java | dex5 h7171/adjust/Mode.java | dex5 h7171/Support.java (H717A)

### H717C — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H717D — Smart Ice Maker

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: delay_start, equipment_status, ice_size; ice-maker work status
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Power/work-status already in appliance_protocol.py; this adds ice size, delay start and the cmd 0x1F base switches.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7172/ble/controller/{IceSize,DelayStart,BaseSwitch,EquipmentStatus}Controller.java | dex5 h7172/adjust/{Mode,DelayStartInfo}.java | dex5 h7172/Support.java (H7178/H717D)

### H7180 — Smart Rice Cooker Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7184 — Kitchen Composter

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7205 — Doorbell

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7212 — Baby monitor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7214 — Baby monitor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7308 — Copper Wire Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7308]

### H7309 — Copper Wire Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7309]

### H7310 — Copper Wire Light

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7310]

### H7311 — Copper Wire Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7311]

### H7312 — Copper Wire Light

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7312]

### H7313 — Copper Wire Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7313]

### H7315 — LED Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7315]

### H7316 — Unnamed in extracted category product entries

- APK: 7.6.21:sku_ic.json | 7.7.10:sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H7317 — RGB Copper Wire Lights

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7317]

### H7318 — RGB Copper Wire Lights

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7318]

### H800B — Govee Smart Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H800B]

### H8015 — LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8015] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8015]

### H801A — Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H801A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H801A]

### H801B — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H801B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H801B]

### H801C — Smart LED Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H801C]

### H801D — Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H801D] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H801D]

### H8022 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8022] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8022]

### H8025 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8025] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8025]

### H8026 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8026] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8026]

### H802A — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H802A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H802A]

### H8048 — Gaming Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8048] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8048]

### H8057 — Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8057] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8057]

### H805A — Permanent Lights Elite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H805A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H805A]

### H805B — Permanent Lights Elite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H805B] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H805B]

### H805C — Permanent Lights Elite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=9; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H805C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H805C]

### H805D — Permanent Lights Elite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H805D]

### H8066 — Outdoor Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8066] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8066]

### H8067 — Outdoor Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8067]

### H8069 — Mini Panel Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8069] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8069]

### H806A — Permanent Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H806A]

### H806C — Permanent Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H806C]

### H8072 — RGBICWW Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=8; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8072] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8072]

### H8076 — Floor Lamp Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8076] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8076]

### H807C — Floor Lamp 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H807C] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H807C]

### H808A — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=5; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H808A] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H808A]

### H8098 — RGBIC TV Backlight 3S

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8098]

### H80A1 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=14; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80A1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H80A1]

### H80A4 — Square Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80A4] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H80A4]

### H80B5 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80B5]

### H80C4 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80C4] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H80C4]

### H80C5 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80C5] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H80C5]

### H80D1 — Icicle Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80D1] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H80D1]

### H8102 — Ice Cream Maker

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H8120 — Nugget Ice Maker Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H8121 — Ice Maker 2 Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H8122 — Smart Ice Maker Lite

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H8131 — Smart Ice Maker Max

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H8150 — Clear Ice Cube Maker

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H8604 — Smart AI Sync Box

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8604]

### H8630 — Gaming Pixel Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8630] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8630]

### H8811 — Net Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8811] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8811]

### H8840 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8840] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8840]

### H8841 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency: power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py (public protocols readiness with private fallbacks; no direct ._transports dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run still outstanding as execution proof.
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8841] | govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[H8841]

### R1250 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R1310 — Govee Ceiling Fan

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R1401 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R14A1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R14B1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R14C0 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R14C1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R14C2 — Edison Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R1501 — Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R1630 — Lantern Floor Lamp S

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R16D0 — Floor Lamp Original

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R1741 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R1810 — Star Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R2A80 — TV Backlight 3 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R2A81 — TV Backlight 3 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R3A51 — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R5044 — Smart Gateway 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; use existing APK helpers first; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R5112 — Thermometer R1 Pro

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: two probes/humidity/battery, rotating readings
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### R60B3 — Uplighter Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R617G — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R618D — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R6842 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R6861 — C9 String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R6871 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R707A — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R707B — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### R707C — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

