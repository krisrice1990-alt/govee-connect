# Govee v0.6.8 — device-by-device APK-scoped coverage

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

- CATALOGUE_BASIC_BLE: 369
- DISPUTED_SENSOR_MAPPING: 1
- EXPLICIT_BLE_LIGHT: 98
- GATEWAY_IMPLEMENTED_REVIEW_BLOCKED: 4
- GATEWAY_LEAF_IMPLEMENTED_REVIEW_BLOCKED: 5
- LAN_DECLARATION_ONLY: 5
- NO_DEDICATED_LOCAL_REGISTRY: 63
- PURE_GRAMMAR_ONLY: 5
- WIRED_MEAT_BLE: 2
- WIRED_PASSIVE_SENSOR: 44
- WIRED_PLUG_OR_APPLIANCE: 69

## Individual devices

### B5178 — Indoor Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: B5178 advertisement/product alias explicitly resolves to H5178 multi-sensor path
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol alias resolution

### B7080 — 4 pcs Rock Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact B7080 row serves positively advertised pact (2,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[B7080]

### B7081 — 8 pcs Rock Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact B7081 row serves positively advertised pact (2,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[B7081]

### B7082 — 6 pcs Rock Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact B7082 row serves positively advertised pact (2,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[B7082]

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
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Power only via the shared 33 01 frame; controller/group/music functions have no traced serializer and stay unimplemented.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | govee-ble-local 1.10.0 generated rows via uncle investigation 2026-12-13: goods 87/137/182/186, pact 1,1, capabilities power only, f_01 light_nonzero (H1168 heartbeat variant, f_07_07 signed form)

### H1163 — Music Sync Box 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Power only via the shared 33 01 frame; controller/group/music functions have no traced serializer and stay unimplemented.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | govee-ble-local 1.10.0 generated rows via uncle investigation 2026-12-13: goods 87/137/182/186, pact 1,1, capabilities power only, f_01 light_nonzero (H1168 heartbeat variant, f_07_07 signed form)

### H1167 — Light Show Box

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Power only via the shared 33 01 frame; controller/group/music functions have no traced serializer and stay unimplemented.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | govee-ble-local 1.10.0 generated rows via uncle investigation 2026-12-13: goods 87/137/182/186, pact 1,1, capabilities power only, f_01 light_nonzero (H1168 heartbeat variant, f_07_07 signed form)

### H1168 — Sync Box

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Power only via the shared 33 01 frame; controller/group/music functions have no traced serializer and stay unimplemented.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | govee-ble-local 1.10.0 generated rows via uncle investigation 2026-12-13: goods 87/137/182/186, pact 1,1, capabilities power only, f_01 light_nonzero (H1168 heartbeat variant, f_07_07 signed form)

### H1232 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; segment RGB (17); segment brightness
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Experimental masked ceiling writes optimistic; no evidenced segment readback; H1252-only CT/zone switches must not be assigned to H1232
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1232] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H1232] (carried fixture)

### H1250 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Local zone/caller route unresolved (ignores LAN ptReal); dead cloud main/background toggles suppressed; do not guess account/AWS frames; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api GOVEE_LIGHT_CAPABILITIES[H1250] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1270] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H1270] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api GOVEE_LIGHT_CAPABILITIES[H1310] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1401] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H1401] (carried fixture)

### H14A1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H14A1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H14A1] (carried fixture)

### H14B1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact H14B1 row serves positively advertised pact (1,1)/(1,2) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H14B1]

### H14C0 — Govee Edison Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H14C0] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H14C0] (carried fixture)

### H14C1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H14C1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H14C1] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1630] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H1630] (carried fixture)

### H16B0 — Floor Lamp 3

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H16B0] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H16B0] (carried fixture)

### H16C0 — Floor Lamp 3 Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=7; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H16C0] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H16C0] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, music, power, scene, static; RGB; Kelvin 1000-10000; segment RGB (4); segment brightness; segment Kelvin; scenes (profile qualified); qualification: experimental: speculative teh-hippo .ksy grammar port (not exact-SKU APK proof, not hardware-verified); ordinary power/brightness/static/scene-selector/DIY-selector/status, plus gradual/power-on verified settings only where the SKU grammar names an AA readback domain (gradual H1AB2/H705A/H607C, power-on H1AB2/H607C); zone/configured/refresh are pure gate-admitted writes with no readback claim; batch 3 (uncle investigation 2026-12-13) wires the APK-traced A3 effect upload caller per SKU (richer_light_upload_protocol; H1771/H1AB2 command 0x58, H705A Share0x00 explicit configured-version branch (modern A3 command 0x04, V0Old legacy A1 command 0x02), H607C graffiti command 0x03) and H1771/H1AB2 evidenced music selectors only -- music companion upload, param-scene companion bodies, DreamView and installation writes remain refused, and no route here is hardware-verified
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 1000-10000; segment RGB (5); segment brightness; segment Kelvin; scenes (profile qualified); music presets: rhythm, spectrum, energetic, rolling, splash, spring, ripple, orbit; settings: gradual
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1A42]

### H1A43 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, music, power, scene, static; RGB; Kelvin 1000-10000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: rhythm, spectrum, energetic, rolling, splash, spring, ripple, orbit
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1A43] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H1A43] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H1A45] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H1A45] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, music, power, scene, static; RGB; Kelvin 1000-10000; segment RGB (10); segment brightness; segment Kelvin; scenes (profile qualified); settings: gradual; power-on behavior; qualification: experimental: speculative teh-hippo .ksy grammar port (not exact-SKU APK proof, not hardware-verified); ordinary power/brightness/static/scene-selector/DIY-selector/status, plus gradual/power-on verified settings only where the SKU grammar names an AA readback domain (gradual H1AB2/H705A/H607C, power-on H1AB2/H607C); zone/configured/refresh are pure gate-admitted writes with no readback claim; batch 3 (uncle investigation 2026-12-13) wires the APK-traced A3 effect upload caller per SKU (richer_light_upload_protocol; H1771/H1AB2 command 0x58, H705A Share0x00 explicit configured-version branch (modern A3 command 0x04, V0Old legacy A1 command 0x02), H607C graffiti command 0x03) and H1771/H1AB2 evidenced music selectors only -- music companion upload, param-scene companion bodies, DreamView and installation writes remain refused, and no route here is hardware-verified
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H2A40] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H2A40] (carried fixture)

### H2A41 — TV Backlight 3

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H2A41] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H2A41] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact H3010 row serves positively advertised pact (1,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3010]

### H3011 — LED Bulb String Lights

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact H3011 row serves positively advertised pact (1,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3011]

### H3012 — LED Bulb String Lights

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact H3012 row serves positively advertised pact (1,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3012]

### H3013 — LED Bulb String Lights

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact H3013 row serves positively advertised pact (1,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3013]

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3200] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H3200] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3500] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H3500] (carried fixture)

### H3501 — RGBIC Path Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3501] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H3501] (carried fixture)

### H3510 — Cylinder Pathway Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3510] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H3510] (carried fixture)

### H3511 — Cylinder Pathway Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3511] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H3511] (carried fixture)

### H3700 — Classic Wall Light

- APK: 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact H3700 row serves positively advertised pact (1,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3700]

### H3751 — Wall Light Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H3751] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H3751] (carried fixture)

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
- Still to finish/establish: No proven live local contact/motion acquisition; gateway/RF requirements unresolved; no generic light fallback; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: contact_motion
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5024 — Motion sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local contact/motion acquisition; gateway/RF requirements unresolved; no generic light fallback; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: contact_motion
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5026 — Smart motion sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No proven live local contact/motion acquisition; gateway/RF requirements unresolved; no generic light fallback; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: contact_motion
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5040 — Wi-Fi Smart Gateway

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5041 — Wi-Fi Smart Gateway

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: some pure gateway enumeration/read/parse helpers; not a live gateway entry
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5042 — Wi-Fi Smart Gateway 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: GATEWAY_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway coordinator/entity path present (framing assembler, stale-state invalidation, type-12 unknown fixed 2026-12-13)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Hardware acquisition unproven; byte-3/single-packet framing form untraced and refused; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: gateway_protocol.GATEWAY_MODELS / gateway_coordinator

### H5043 — Wi-Fi Smart Gateway 2

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: GATEWAY_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway coordinator/entity path present (framing assembler, stale-state invalidation, type-12 unknown fixed 2026-12-13)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Hardware acquisition unproven; byte-3/single-packet framing form untraced and refused; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: gateway_protocol.GATEWAY_MODELS / gateway_coordinator

### H5044 — Smart Gateway 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: GATEWAY_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway coordinator/entity path present (framing assembler, stale-state invalidation, type-12 unknown fixed 2026-12-13)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Hardware acquisition unproven; byte-3/single-packet framing form untraced and refused; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: gateway_protocol.GATEWAY_MODELS / gateway_coordinator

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
- Still to finish/establish: RF leaf; no direct BLE path established; gateway-local/RF acquisition absent; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_leak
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
- Implementation bucket: GATEWAY_LEAF_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway-mediated leaf path present, not validated acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here
- Still to finish/establish: Live gateway acquisition hardware-unproven; H5058 type-12 moisture unknown (never false); No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_leak
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: gateway_coordinator leaf paths

### H5059 — Water Leak Detector 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: GATEWAY_LEAF_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway-mediated leaf path present, not validated acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here
- Still to finish/establish: Live gateway acquisition hardware-unproven; H5058 type-12 moisture unknown (never false); No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_leak
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: gateway_coordinator leaf paths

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
- Still to finish/establish: AWS-only (Wi-Fi, no BLE radio evidenced); no proven implemented local plug transport/protocol; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- BLE/local code present: authenticated outlet switching: 1 outlet(s); extras=outlet_0, child_lock, indicator; energy/current/voltage/power; child lock; indicator not-disturb switch (AA 16 readback-gated); electric notification parsing
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Energy/runtime units and real-load readings unverified; power-warning 0x27 write-only, refused; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: plug_protocol.capability_for / plug_entity_keys

### H5089 — Smart Outlet Extender

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: authenticated outlet switching: 2 outlet(s); extras=outlet_0, outlet_1, total, night_light, night_light_colour, child_lock; two outlets, total switch, night-light on/value (number entity wired), child lock; pure wake/sleep helpers
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Steady RGB + wake/sleep wired experimental; Kelvin range/scene payloads unresolved; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- BLE/local code present: live dual-slot sub-sensor advertisements; gateway status/warning ingest parsers
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; Gateway status/warning acquisition missing; advertise live subset separately; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: status_warning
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
- Implementation bucket: GATEWAY_LEAF_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway-mediated leaf path present, not validated acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Live gateway acquisition hardware-unproven; H5058 type-12 moisture unknown (never false); No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: pool
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py | gateway_coordinator leaf paths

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
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; Settings/extras acquisition and entity wiring incomplete; do not count pure setters as live controls; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: presence_extras
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5129 — Outdoor Motion Sensor

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: DISPUTED_SENSOR_MAPPING
- BLE/local code present: advertisement temperature/humidity/battery (UNVERIFIED for this SKU); active scan required; legacy temperature/humidity/battery entities only UNVERIFIED diagnostic; pure motion-settings grammar
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: APK says Outdoor Motion Sensor: motion acquisition unresolved; climate interpretation not proven; no valid motion coverage claim; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: motion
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
- Implementation bucket: GATEWAY_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway coordinator/entity path present (framing assembler, stale-state invalidation, type-12 unknown fixed 2026-12-13)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Hardware acquisition unproven; byte-3/single-packet framing form untraced and refused; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: gateway_protocol.GATEWAY_MODELS / gateway_coordinator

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
- Still to finish/establish: AWS IoT ptReal pull route pinned; no AWS IoT account transport in tree; not direct BLE; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5194 — Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: AWS IoT ptReal pull route pinned; no AWS IoT account transport in tree; not direct BLE; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5196 — Wi-Fi Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_MEAT_BLE
- BLE/local code present: local BLE meat-probe stack wired experimental (register map, ack+readback)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Hardware acceptance unproven; advertised identity/session on real firmware; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe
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
- Implementation bucket: WIRED_MEAT_BLE
- BLE/local code present: local BLE meat-probe stack wired experimental (register map, ack+readback)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Hardware acceptance unproven; advertised identity/session on real firmware; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: meat_probe
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H5210 — Thermo-Hygrometer mini

- APK: 7.7.10:categories.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: 7.7.10 resource-listed; no exact local advertisement/GATT parser established; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: climate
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
- Implementation bucket: GATEWAY_LEAF_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway-mediated leaf path present, not validated acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Live gateway acquisition hardware-unproven; H5058 type-12 moisture unknown (never false); No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: pool
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py | gateway_coordinator leaf paths

### H5610 — Wi-Fi Meat Thermometer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PASSIVE_SENSOR
- BLE/local code present: advertisement parser wired experimental (beta.17 + APK, six probes)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Read-only sensor path; no claim of device settings absent explicit settings wiring; Hardware acceptance unproven; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: sensor_protocol registries; sensor.py/binary_sensor.py/event.py

### H5830 — Water Leak Detector 1s

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: GATEWAY_LEAF_IMPLEMENTED_REVIEW_BLOCKED
- BLE/local code present: gateway-mediated leaf path present, not validated acquisition
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here
- Still to finish/establish: Live gateway acquisition hardware-unproven; H5058 type-12 moisture unknown (never false); No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_leak
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: gateway_coordinator leaf paths

### H5901 — Smart Water Timer

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: PURE_GRAMMAR_ONLY
- BLE/local code present: SNO gateway status parser wired via H5044; guarded opt-in valve path default-refuse
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Physical fail-safe/direct-BLE session unproven; never operated in tests; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: water_timer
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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6004] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6004] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6006] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6006] (carried fixture)

### H6008 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6008] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6008] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H600A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H600A] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H600D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H600D] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H601A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H601A] (carried fixture)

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
- Still to finish/establish: Matter-only local route; no Matter transport in tree; cloud zones do not resolve local gap; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: No matching dedicated registry; see source-only boundary/APK assets

### H6020 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, scene, static; RGB; Kelvin 2200-6500; segment RGB (6); segment brightness; scenes (profile qualified)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6020] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6020] (carried fixture)

### H6022 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; LAN-only matrix scene services and music presets
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Matrix/music physical acceptance not verified here
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6022] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6022] (carried fixture)

### H6038 — Wall Sconces

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6038] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6038] (carried fixture)

### H6039 — Wall Sconces

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=12; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6039] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6039] (carried fixture)

### H6042 — RGBIC TV Light Bar 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=5; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6042] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6042] (carried fixture)

### H6043 — RGBIC TV Light Bars 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6043] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6043] (carried fixture)

### H6046 — RGBIC TV Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, read_domains, setup_required_read_domains, supports_rgb, supports_color_temperature, supports_custom_effects, supports_scenes, supports_multi_layered_effects, music_modes, music_variants, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, boolean_controls; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6046] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6046] (carried fixture)

### H6047 — Gaming Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6047] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6047] (carried fixture)

### H6048 — Gaming Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6048] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6048] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6051] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6051] (carried fixture)

### H6052 — Aura Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6052] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6052] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6056] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6056] (carried fixture)

### H6057 — Govee Night Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, music, power, static; RGB; settings: light_switch; qualification: experimental: APK-traced device-resident music upload (concrete per-SKU AbsNewMusicEffect classes, A3 command-65 companion, ACK-confirmed); hardware-unproven; no music selector/sensitivity/readback claimed; basic controls keep catalogue grammar only; light_switch from LightSwitchH6057Controller (33 30 / AA 30 verified readback)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6059] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6059] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (14); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling; device video modes: movie, game; device DreamView: delete_group, member_brightness, member_connect, replace_group, same_brightness, saturation, sound, switch_group, video_settings
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H605C]

### H605D — Govee Immersion Kit

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H605D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H605D] (carried fixture)

### H6061 — Glide Hexa

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6061] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6061] (carried fixture)

### H6062 — Govee Glide wall light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6062] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6062] (carried fixture)

### H6063 — Gaming Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6063] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6063] (carried fixture)

### H6065 — Govee Glide Y Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6065] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6065] (carried fixture)

### H6066 — Glide Hexa Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6066] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6066] (carried fixture)

### H6067 — Glide Tri

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6067] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6067] (carried fixture)

### H6069 — Mini Panel Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, brightness, segments; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6069] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6069] (carried fixture)

### H606A — Glide Hexa Ultra

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H606A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H606A] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=8; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6072] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6072] (carried fixture)

### H6073 — RGB LED Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6073] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6073] (carried fixture)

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
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2700-6500; segment RGB (7); segment brightness; scenes (profile qualified); music presets: energetic, rhythm, bounce, hopping, beat, spray; settings: gradual
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=min_color_temp_kelvin, readback_min_color_temp_kelvin, music_modes, readback_music_modes, music_variants, music_upload_before_selector, music_requires_upload_ack, music_params_require_activation; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=7; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6076] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6076] (carried fixture)

### H6078 — Cylinder Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, music, power, static; RGB; qualification: experimental: APK-traced device-resident music upload (concrete per-SKU AbsNewMusicEffect classes, A3 command-65 companion, ACK-confirmed); hardware-unproven; no music selector/sensitivity/readback claimed; basic controls keep catalogue grammar only
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6078] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6078] (carried fixture)

### H6079 — Floor Lamp Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6079] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6079] (carried fixture)

### H607C — Floor Lamp 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, power, scene, static; RGB; Kelvin 2200-6500; segment RGB (13); segment brightness; scenes (profile qualified); settings: gradual; power-on behavior; qualification: experimental: speculative teh-hippo .ksy grammar port (not exact-SKU APK proof, not hardware-verified); ordinary power/brightness/static/scene-selector/DIY-selector/status, plus gradual/power-on verified settings only where the SKU grammar names an AA readback domain (gradual H1AB2/H705A/H607C, power-on H1AB2/H607C); zone/configured/refresh are pure gate-admitted writes with no readback claim; batch 3 (uncle investigation 2026-12-13) wires the APK-traced A3 effect upload caller per SKU (richer_light_upload_protocol; H1771/H1AB2 command 0x58, H705A Share0x00 explicit configured-version branch (modern A3 command 0x04, V0Old legacy A1 command 0x02), H607C graffiti command 0x03) and H1771/H1AB2 evidenced music selectors only -- music companion upload, param-scene companion bodies, DreamView and installation writes remain refused, and no route here is hardware-verified
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=13; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H607C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H607C] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=12; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6087] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6087] (carried fixture)

### H6088 — Cube Wall Sconces

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=6; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6088] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6088] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H608A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H608A] (carried fixture)

### H608B — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H608B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H608B] (carried fixture)

### H608C — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H608C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H608C] (carried fixture)

### H608D — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H608D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H608D] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, scene, static; RGB; Kelvin 2700-6500; scenes (profile qualified)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6093] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6093] (carried fixture)

### H6094 — Star Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6094] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6094] (carried fixture)

### H6095 — Star Light Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6095] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6095] (carried fixture)

### H6097 — TV Backlight 3 Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, dreamview_operations, dreamview_reads, read_domains, setup_required_read_domains, supports_rgb, supports_installation_direction, supports_color_temperature, supports_custom_effects, supports_scenes, supports_video_mode, video_modes, supports_video_capture_region, supports_video_saturation, supports_video_sound_effects, supports_multi_layered_effects, supports_white_balance, supports_white_balance_readback, supports_relative_brightness, supports_blank_screen, supports_black_border, music_modes, music_variants, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, supports_power_on_behaviour; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (14); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny; device video modes: movie, game; device DreamView: delete_group, member_brightness, member_connect, replace_group, same_brightness, saturation, sound, switch_group, video_settings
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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H609D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H609D] (carried fixture)

### H60A0 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60A0] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H60A0] (carried fixture)

### H60A1 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, power, scene, static; scenes (profile qualified)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=13; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60A1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H60A1] (carried fixture)

### H60A4 — Square Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=11; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60A4] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H60A4] (carried fixture)

### H60A6 — Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, power, scene, static; scenes (profile qualified)
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=boolean_controls, supports_power_on_behaviour; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60A6] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H60A6] (carried fixture)

### H60B0 — Uplighter Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; onboard music presets; top/side/bottom power; bottom-zone Kelvin; ripple speed
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Preset/zone state optimistic; music readback and remaining device-resident custom/palette features unresolved; onboard-microphone music activation/readback untraced
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60B0] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H60B0] (carried fixture)

### H60B1 — Torchiere Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60B1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H60B1] (carried fixture)

### H60B2 — Tree Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, scene, static; RGB; Kelvin 2700-6500; segment RGB (3); segment brightness; segment Kelvin; scenes (profile qualified)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60B2] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H60B2] (carried fixture)

### H60B3 — Uplighter Floor Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Recorded develop-table declaration (govee-local-api develop @18aa5338, not installed-dependency proof): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; Kelvin 2000-9000; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60B3] | const.BATCH4_LAN_ROUTED_SKUS (recorded develop table)

### H60C1 — Pendant Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H60C1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H60C1] (carried fixture)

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
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H610A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H610A] (carried fixture)

### H610B — Glide Music Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, music, power, static; RGB; qualification: experimental: APK-traced device-resident music upload (concrete per-SKU AbsNewMusicEffect classes, A3 command-65 companion, ACK-confirmed); hardware-unproven; no music selector/sensitivity/readback claimed; basic controls keep catalogue grammar only
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H610B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H610B] (carried fixture)

### H6110 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6110] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6110] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6117] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6117] (carried fixture)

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
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny; settings: gradual
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2700-6500; segment RGB (10); segment brightness; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H612A] (carried fixture)

### H612B — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H612B] (carried fixture)

### H612C — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H612C] (carried fixture)

### H612D — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H612D] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=5; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H612F] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H612F] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, music, power, scene, static; RGB; Kelvin 2000-9000; scenes (profile qualified); music presets: dynamic, soft, bloom, radiant; qualification: experimental: speculative teh-hippo H6181-family .ksy grammar (not exact-SKU APK proof, not hardware-verified); revision/readback route, raw brightness register range, 83-scene catalogue and selector-only music are unqualified; A3 effect/music companion uploads are not wired
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6138]

### H6139 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, music, power, scene, static; RGB; Kelvin 2000-9000; scenes (profile qualified); music presets: dynamic, soft, bloom, radiant; qualification: experimental: speculative teh-hippo H6181-family .ksy grammar (not exact-SKU APK proof, not hardware-verified); revision/readback route, raw brightness register range, 83-scene catalogue and selector-only music are unqualified; A3 effect/music companion uploads are not wired
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6139]

### H613A — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, scene, static; RGB; scenes (profile qualified)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H613A]

### H613B — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, scene, static; RGB; scenes (profile qualified)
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
- BLE/local code present: profile-declared light commands: brightness, power, scene, static; RGB; scenes (profile qualified)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H613D]

### H613E — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, scene, static; RGB; Kelvin 2000-9000; scenes (profile qualified)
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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6141] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6141] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6143] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6143] (carried fixture)

### H6144 — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6144] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6144] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, music, power, scene, static; RGB; Kelvin 2000-9000; scenes (profile qualified); music presets: dynamic, soft, bloom, radiant; qualification: experimental: speculative teh-hippo H6181-family .ksy grammar (not exact-SKU APK proof, not hardware-verified); revision/readback route, raw brightness register range, 83-scene catalogue and selector-only music are unqualified; A3 effect/music companion uploads are not wired
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6159] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6159] (carried fixture)

### H615A — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H615A] (carried fixture)

### H615B — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H615B] (carried fixture)

### H615C — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H615C] (carried fixture)

### H615D — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H615D] (carried fixture)

### H615E — RGB Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H615E] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H615E] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6163] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6163] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=12; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6167] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6167] (carried fixture)

### H6168 — RGBIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6168] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6168] (carried fixture)

### H6169 — RGBIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6169] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6169] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H616C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H616C] (carried fixture)

### H616D — Outdoor Strip Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H616D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H616D] (carried fixture)

### H616E — Outdoor Strip Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H616E] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H616E] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6172] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6172] (carried fixture)

### H6173 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6173] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6173] (carried fixture)

### H6175 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6175] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6175] (carried fixture)

### H6176 — Outdoor Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6176] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6176] (carried fixture)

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
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; scenes (profile qualified); music presets: mode_0, mode_1
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=supports_custom_effects, supports_multi_layered_effects, diy_upload_transport, boolean_controls, restarting_boolean_controls; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6179]

### H617A — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617A]

### H617C — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny; settings: gradual
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617C]

### H617E — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617E] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H617E] (carried fixture)

### H617F — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617F]

### H617G — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact H617G row serves positively advertised pact (1,1)/(1,2) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H617G]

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, music, power, scene, static; RGB; Kelvin 2000-9000; scenes (profile qualified); music presets: dynamic, soft, bloom, radiant; qualification: experimental: speculative teh-hippo H6181-family .ksy grammar (not exact-SKU APK proof, not hardware-verified); revision/readback route, raw brightness register range, 83-scene catalogue and selector-only music are unqualified; A3 effect/music companion uploads are not wired
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6182] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6182] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H618A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H618A] (carried fixture)

### H618C — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H618C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H618C] (carried fixture)

### H618E — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H618E] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H618E] (carried fixture)

### H618F — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; segment RGB (15)
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H618F] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H618F] (carried fixture)

### H618G — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api GOVEE_LIGHT_CAPABILITIES[H618G] (carried fixture)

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
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling; device video modes: movie, game
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=dreamview_operations, dreamview_reads; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6199]

### H619A — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (10); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H619A] (carried fixture)

### H619B — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H619B] (carried fixture)

### H619C — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H619C] (carried fixture)

### H619D — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H619D] (carried fixture)

### H619E — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619E] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H619E] (carried fixture)

### H619Z — RGBIC Pro Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB; Kelvin 2000-9000
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H619Z] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H619Z] (carried fixture)

### H61A0 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A0] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61A0] (carried fixture)

### H61A1 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61A1] (carried fixture)

### H61A2 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A2] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61A2] (carried fixture)

### H61A3 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A3] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61A3] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61A5] (carried fixture)

### H61A8 — Outdoor Neon Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A8] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61A8] (carried fixture)

### H61A9 — Outdoor Neon Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61A9] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61A9] (carried fixture)

### H61B1 — RGBICW LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61B1] (carried fixture)

### H61B2 — TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B2] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61B2] (carried fixture)

### H61B3 — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B3] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61B3] (carried fixture)

### H61B5 — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61B5] (carried fixture)

### H61B6 — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B6] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61B6] (carried fixture)

### H61B8 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B8] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61B8] (carried fixture)

### H61B9 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61B9] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61B9] (carried fixture)

### H61BA — RGBICW LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61BA] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61BA] (carried fixture)

### H61BC — RGBICW LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61BC] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61BC] (carried fixture)

### H61BE — RGBICW LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61BE] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61BE] (carried fixture)

### H61C2 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61C2] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61C2] (carried fixture)

### H61C3 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61C3] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61C3] (carried fixture)

### H61C5 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61C5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61C5] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61D3] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61D3] (carried fixture)

### H61D4 — Neon Rope Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api GOVEE_LIGHT_CAPABILITIES[H61D4] (carried fixture)

### H61D5 — Neon Rope Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61D5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61D5] (carried fixture)

### H61D6 — Neon Rope Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61D6] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61D6] (carried fixture)

### H61E0 — LED Strip Light M1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61E0] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61E0] (carried fixture)

### H61E1 — LED Strip Light M1

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61E1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61E1] (carried fixture)

### H61E5 — COB Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2700-6500; segment RGB (12); segment brightness; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny; settings: gradual
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=12; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61E5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61E5] (carried fixture)

### H61E6 — COB Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61E6] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61E6] (carried fixture)

### H61F2 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=4; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61F2] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61F2] (carried fixture)

### H61F5 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2700-6500; segment RGB (10); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny, splash, spring, meteor, ripple, orbit; settings: gradual
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61F5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61F5] (carried fixture)

### H61F6 — Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H61F6] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H61F6] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6609] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6609] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6630] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6630] (carried fixture)

### H6631 — Gaming Pixel Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6631] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6631] (carried fixture)

### H6640 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=14; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6640] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6640] (carried fixture)

### H6641 — RGBIC Neon Rope Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=14; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6641] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6641] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=14; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6671] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6671] (carried fixture)

### H6672 — RGBWIC TV Backlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6672] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6672] (carried fixture)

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
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2700-6500; segment RGB (14); segment brightness; segment Kelvin; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, splash, spring, painting, beat, windmill, flowing_light; device video modes: movie, game; device DreamView: delete_group, member_brightness, member_connect, replace_group, same_brightness, saturation, sound, switch_group, video_settings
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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6800] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6800] (carried fixture)

### H6810 — Net Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6810] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6810] (carried fixture)

### H6811 — Net Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6811] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6811] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6840] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6840] (carried fixture)

### H6841 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6841] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6841] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6860] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6860] (carried fixture)

### H6861 — C9 String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6861] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6861] (carried fixture)

### H6870 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6870] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6870] (carried fixture)

### H6871 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H6871] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H6871] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7012] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7012] (carried fixture)

### H7013 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7013] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7013] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7020] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7020] (carried fixture)

### H7021 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7021] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7021] (carried fixture)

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
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2700-6500; segment RGB (15); segment brightness; segment Kelvin; scenes (profile qualified); music presets: rhythm, sway, flow, star, twinkle, hopping, rolling, day_and_night, piano_keys, separation
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7025] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7025] (carried fixture)

### H7026 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7026] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7026] (carried fixture)

### H7027 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7027] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7027] (carried fixture)

### H7028 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7028] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7028] (carried fixture)

### H7029 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, configured_strings, diy, effect_upload, power, scene, static; RGB; Kelvin 2000-9000; segment RGB (8); segment brightness; scenes (profile qualified); qualification: experimental: configured-count values 8/16/23/24 come from the speculative teh-hippo h7020 .ksy grammar shared with H7020; they are authorised only for this profile's configured_string_counts, never family-wide
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7029]

### H702A — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H702A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H702A] (carried fixture)

### H702B — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H702B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H702B] (carried fixture)

### H702C — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H702C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H702C] (carried fixture)

### H7030 — Unnamed in extracted category product entries

- APK: 7.6.21:localSkuComponentConfigs.json,sku_ic.json | 7.7.10:localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: LAN_DECLARATION_ONLY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: govee-local-api GOVEE_LIGHT_CAPABILITIES[H7030] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, music, power, static; RGB; qualification: experimental: APK-traced device-resident music upload (concrete per-SKU AbsNewMusicEffect classes, A3 command-65 companion, ACK-confirmed); hardware-unproven; no music selector/sensitivity/readback claimed; basic controls keep catalogue grammar only
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7033] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7033] (carried fixture)

### H7037 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, music, power, static; RGB; qualification: experimental: APK-traced device-resident music upload (concrete per-SKU AbsNewMusicEffect classes, A3 command-65 companion, ACK-confirmed); hardware-unproven; no music selector/sensitivity/readback claimed; basic controls keep catalogue grammar only
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7037] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7037] (carried fixture)

### H7038 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7038] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7038] (carried fixture)

### H7039 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7039] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7039] (carried fixture)

### H703A — Dots String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H703A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H703A] (carried fixture)

### H703B — Dots String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H703B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H703B] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7041] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7041] (carried fixture)

### H7042 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7042] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7042] (carried fixture)

### H7045 — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7045] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7045] (carried fixture)

### H7046 — String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7046] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7046] (carried fixture)

### H7050 — Smart Ground Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7050] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7050] (carried fixture)

### H7051 — Smart Ground Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7051] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7051] (carried fixture)

### H7052 — Outdoor Ground Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7052] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7052] (carried fixture)

### H7053 — Outdoor Ground Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7053] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7053] (carried fixture)

### H7055 — RGBIC Path Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7055] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7055] (carried fixture)

### H7056 — Pathway Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7056] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7056] (carried fixture)

### H7057 — Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7057] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7057] (carried fixture)

### H7058 — Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7058] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7058] (carried fixture)

### H705A — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: brightness, diy, effect_upload, power, scene, static; RGB; Kelvin 2000-9000; segment RGB (9); segment brightness; segment Kelvin; scenes (profile qualified); settings: gradual; qualification: experimental: speculative teh-hippo .ksy grammar port (not exact-SKU APK proof, not hardware-verified); ordinary power/brightness/static/scene-selector/DIY-selector/status, plus gradual/power-on verified settings only where the SKU grammar names an AA readback domain (gradual H1AB2/H705A/H607C, power-on H1AB2/H607C); zone/configured/refresh are pure gate-admitted writes with no readback claim; batch 3 (uncle investigation 2026-12-13) wires the APK-traced A3 effect upload caller per SKU (richer_light_upload_protocol; H1771/H1AB2 command 0x58, H705A Share0x00 explicit configured-version branch (modern A3 command 0x04, V0Old legacy A1 command 0x02), H607C graffiti command 0x03) and H1771/H1AB2 evidenced music selectors only -- music companion upload, param-scene companion bodies, DreamView and installation writes remain refused, and no route here is hardware-verified
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H705A] (carried fixture)

### H705B — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H705B] (carried fixture)

### H705C — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H705C] (carried fixture)

### H705D — Permanent Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=9; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H705D] (carried fixture)

### H705E — Permanent Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705E] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H705E] (carried fixture)

### H705F — Permanent Lights 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H705F] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H705F] (carried fixture)

### H7060 — Smart Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7060] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7060] (carried fixture)

### H7061 — Smart Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7061] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7061] (carried fixture)

### H7062 — Smart Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7062] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7062] (carried fixture)

### H7063 — Triad Flood Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7063] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7063] (carried fixture)

### H7065 — RGBIC Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7065] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7065] (carried fixture)

### H7066 — RGBIC Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7066] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7066] (carried fixture)

### H7067 — Outdoor Deck Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7067] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7067] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H706A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H706A] (carried fixture)

### H706B — Permanent Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H706B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H706B] (carried fixture)

### H706C — Permanent Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H706C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H706C] (carried fixture)

### H7070 — Projector Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7070] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7070] (carried fixture)

### H7071 — Decoration Projector

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7071] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7071] (carried fixture)

### H7072 — Lamp Post Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7072] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7072] (carried fixture)

### H7073 — Projector Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7073] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7073] (carried fixture)

### H7075 — Outdoor Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7075] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7075] (carried fixture)

### H7076 — UpDown Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7076] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7076] (carried fixture)

### H7078 — Outdoor Wall Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=4; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7078] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7078] (carried fixture)

### H707A — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H707A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H707A] (carried fixture)

### H707B — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H707B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H707B] (carried fixture)

### H707C — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H707C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H707C] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7086] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7086] (carried fixture)

### H7087 — Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7087] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7087] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=2; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7093] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7093] (carried fixture)

### H7094 — Outdoor Spotlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H7094] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H7094] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70A1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70A1] (carried fixture)

### H70A2 — Outdoor Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70A2] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70A2] (carried fixture)

### H70A3 — Outdoor Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=15; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70A3] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70A3] (carried fixture)

### H70B1 — Smart Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70B1] (carried fixture)

### H70B3 — Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B3] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70B3] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=3; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70B5] (carried fixture)

### H70B6 — Curtain Lights Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B6] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70B6] (carried fixture)

### H70B8 — Lightwall

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70B8] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70B8] (carried fixture)

### H70BC — 400LED Curtain Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70BC] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70BC] (carried fixture)

### H70C1 — RGBIC String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70C1] (carried fixture)

### H70C2 — RGBIC String Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,rgbic.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; segment RGB (15); segment brightness; scenes (profile qualified); music presets: energetic, rhythm, spectrum, rolling, separation, hopping, piano_keys, fountain, day_and_night, bloom, shiny
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C2] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70C2] (carried fixture)

### H70C4 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C4] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70C4] (carried fixture)

### H70C5 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70C5] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C7] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70C7] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70C9] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70C9] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70D1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70D1] (carried fixture)

### H70D2 — Icicle Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70D2] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70D2] (carried fixture)

### H70D3 — Icicle Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H70D3] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H70D3] (carried fixture)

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
- BLE/local code present: primary power; wired appliance feature selector: child_lock, filter, gear, indicator_light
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

### H713D — H713D heater (exact SKU in supplemental APK Support class)

- APK: supplemental older executable:dex5-decompiled/sources/com/govee/h7135/pact/Support.java:38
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
- Still to finish/establish: family gate: Mode values are custom=1/atmosphere=2, unlike every other family. Custom fog/lighting/voice payloads are bean-specific; only the mode-select and query frames are offered here.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: appliance_features / controllable_modes / appliance_protocol | dex5 h7161/ble/controller/{Mode,ModeCustom,AtmosphereList,UncoveringRemind}Controller.java | dex5 h7161/adjust/Mode.java | dex5 h7161/Support.java (H7162)

### H7162 — Smart Aroma Diffuser

- APK: 7.6.21:categories.json,sku_ic.json | 7.7.10:categories.json,sku_ic.json
- Implementation bucket: WIRED_PLUG_OR_APPLIANCE
- BLE/local code present: primary power; wired appliance feature selector: h7161_custom, mode; mode choices: atmosphere
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: family gate: Mode values are custom=1/atmosphere=2, unlike every other family. Custom fog/lighting/voice payloads are bean-specific; only the mode-select and query frames are offered here.; Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8015] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8015] (carried fixture)

### H801A — Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H801A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H801A] (carried fixture)

### H801B — Permanent Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H801B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H801B] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H801D] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H801D] (carried fixture)

### H8022 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8022] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8022] (carried fixture)

### H8025 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8025] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8025] (carried fixture)

### H8026 — LED Bulb String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8026] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8026] (carried fixture)

### H802A — RGBIC Strip Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H802A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H802A] (carried fixture)

### H8048 — Gaming Light Bars

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8048] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8048] (carried fixture)

### H8057 — Flood Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8057] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8057] (carried fixture)

### H805A — Permanent Lights Elite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H805A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H805A] (carried fixture)

### H805B — Permanent Lights Elite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H805B] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H805B] (carried fixture)

### H805C — Permanent Lights Elite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=9; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H805C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H805C] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8066] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8066] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8069] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8069] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=8; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8072] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8072] (carried fixture)

### H8076 — Floor Lamp Lite

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8076] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8076] (carried fixture)

### H807C — Floor Lamp 2

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H807C] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H807C] (carried fixture)

### H808A — String Downlights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=5; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H808A] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H808A] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=14; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80A1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H80A1] (carried fixture)

### H80A4 — Square Ceiling Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80A4] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H80A4] (carried fixture)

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
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80C4] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H80C4] (carried fixture)

### H80C5 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=10; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80C5] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H80C5] (carried fixture)

### H80D1 — Icicle Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H80D1] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H80D1] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); RGB; Kelvin 2000-9000; segment RGB (14); segment brightness; segment Kelvin; scenes (profile qualified); device video modes: movie; device DreamView: delete_group, member_brightness, member_connect, replace_group, same_brightness, saturation, sound, switch_group, video_settings
- Revision gate: No additional revision gate identified in profile metadata
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8604]

### H8630 — Gaming Pixel Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8630] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8630] (carried fixture)

### H8811 — Net Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8811] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8811] (carried fixture)

### H8840 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8840] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8840] (carried fixture)

### H8841 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: CATALOGUE_BASIC_BLE
- BLE/local code present: profile-declared light commands: brightness, power, static; RGB
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Declared by dependency (carried-forward bits/segment count): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[H8841] | govee-local-api GOVEE_LIGHT_CAPABILITIES[H8841] (carried fixture)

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R1401 row serves positively advertised pact (1,1)/(3,1)/(3,2) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R1401]

### R14A1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R14A1 row serves positively advertised pact (1,1)/(3,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R14A1]

### R14B1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R14B1 row serves positively advertised pact (1,1)/(1,2) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R14B1]

### R14C0 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R14C0 row serves positively advertised pact (1,1)/(3,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R14C0]

### R14C1 — Smart LED Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R14C1 row serves positively advertised pact (1,1)/(3,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R14C1]

### R14C2 — Edison Bulb

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R14C2 row serves positively advertised pact (1,1)/(3,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R14C2]

### R1501 — Downlight

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R1501 row serves positively advertised pact (1,1)/(2,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R1501]

### R1630 — Lantern Floor Lamp S

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Recorded develop-table declaration (govee-local-api develop @18aa5338, not installed-dependency proof): power/status (controller), RGB, Kelvin, brightness, segments, scenes; segment count=4; Kelvin 2000-9000; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.BATCH4_LAN_ROUTED_SKUS (recorded develop table)

### R16D0 — Floor Lamp Original

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R16D0 row serves positively advertised pact (2,1) only; unknown or (1,1) pact is not served by this row (app_traced, not hardware-verified); exact pact-(2,1) profile wired experimental (Brady-Woods 1.8.0 row)
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, bulk_status_grammar, read_domains, setup_required_read_domains, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, boolean_controls, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; Scenes gated off (no exact catalogue); hardware unproven; not H6076 alias; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R16D0]

### R1741 — Table Lamp

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R1741 row serves positively advertised pact (1,1)/(1,2) only (modelled, not app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R1741]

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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R2A80 row serves positively advertised pact (1,1)/(2,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, status_grammar, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, segment_brightness_groups, supports_segment_color_temperature, scene_codes, boolean_controls, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R2A80]

### R2A81 — TV Backlight 3 Pro

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R2A81 row serves positively advertised pact (1,1)/(2,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, status_grammar, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, segment_brightness_groups, supports_segment_color_temperature, scene_codes, boolean_controls, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R2A81]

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
- Still to finish/establish: Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies; Acquisition boundary keys still registered: gateway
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
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R617G row serves positively advertised pact (1,1)/(1,2) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R617G]

### R618D — RGBIC LED Strip Light

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R618D row serves positively advertised pact (1,1)/(1,2) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R618D]

### R6842 — Cone Tree Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R6842 row serves positively advertised pact (1,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R6842]

### R6861 — C9 String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R6861 row serves positively advertised pact (1,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R6861]

### R6871 — RGBWIC String Lights

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Recorded develop-table declaration (govee-local-api develop @18aa5338, not installed-dependency proof): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; Kelvin 2000-9000; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.BATCH4_LAN_ROUTED_SKUS (recorded develop table)

### R707A — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: NO_DEDICATED_LOCAL_REGISTRY
- BLE/local code present: No dedicated BLE light/appliance/passive-sensor path found in runtime registries
- Revision gate: No additional revision gate identified in profile metadata
- LAN: Recorded develop-table declaration (govee-local-api develop @18aa5338, not installed-dependency proof): power/status (controller), RGB, Kelvin, brightness, scenes; segment count=0; Kelvin 2000-9000; CONDITIONAL on firmware LAN API
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.BATCH4_LAN_ROUTED_SKUS (recorded develop table)

### R707B — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R707B row serves positively advertised pact (1,1)/(2,1)/(3,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R707B]

### R707C — Permanent Lights Prism

- APK: 7.6.21:categories.json,localSkuComponentConfigs.json,sku_ic.json | 7.7.10:categories.json,localSkuComponentConfigs.json,sku_ic.json
- Implementation bucket: EXPLICIT_BLE_LIGHT
- BLE/local code present: profile-declared light commands: grammar-default operations (see exact profile flags); qualification: restricted: the exact R707C row serves positively advertised pact (1,1)/(2,1)/(3,1) only (app-traced); unknown, partial or unsupported pact is not served by this row and no generic power/brightness fallback is evidenced; hardware-unproven
- Revision gate: Identity unknown: conservative device_profile used; revision-dependent fields=command_operations, effect_workflows, supports_rgb, supports_color_temperature, supports_segment_writes, supports_segment_brightness, supports_segment_color_temperature, scene_codes, support_qualification; eligible variants require actual firmware/hardware/Pact/string identity
- LAN: No explicit SKU row in inspected LAN dependency; not proof device lacks LAN
- Cloud: Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage
- Still to finish/establish: No profile status/read-domain declaration; do not call sent state observed; Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features; No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies
- Hardware evidence: Not independently hardware-verified in this project review; community provenance is separate
- Code references: const.MODEL_PROFILES[R707C]

