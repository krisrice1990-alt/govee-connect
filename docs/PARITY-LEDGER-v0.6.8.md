# Capability-by-capability parity ledger — v0.6.8

Date: 2026-12-13. Base: v0.6.8 commit `3576df3`.
Rule (READ-FIRST step 5): an entry is listed only where an exact APK
caller/serializer was traced in the supplied APK scope (7.6.21 principal,
7.7.10 resources supplementary). Anything unproven is **unknown**, never
"supported". Hardware-verified remains H613E only (RGB + 5000 K).
Phone-only processing/UI/social/editor features are excluded;
device-executed features are in scope. B5023 is excluded throughout:
absent from the supplied APK asset census, no exact reference.

Status labels: `live-wired` = production transport + entity wiring exists
(hardware-unproven unless stated); `pure-only` = parser/builder exists,
no live acquisition; `unknown` = no exact caller/serializer established.

## Traced and live-wired (hardware-unproven)

| Capability | Exact APK / community trace | Status |
|---|---|---|
| H5089 total switch (all outlets) | `Controller4TotalSwitch.getCommandType` → 2, `q()` boolean byte; builder `33 02 <on>` | live-wired |
| H5089 night-light switch | Night-light controller subcommand 1, constant `0x1B`; `33 1B 01 01 <on>` | live-wired; colour and wake/sleep schedules pure-only, not wired |
| H5089 child lock | `33 1F 02 <on>` (also H5086) | live-wired |
| H60B0 onboard music preset select | `33 05 13 <code> 63`, 7 presets, community-capture-derived; `33 30 02` is side-light power, NOT music | live-wired (BLE select); no readback, unknown until set here |
| H60B0 bottom-zone CT / top-zone ripple / sub-light switches | `BleProtocolH60B0.java`, `ControlConfig4H60B0.java` | live-wired; custom palette unresolved |
| H6022 LAN matrix scenes + music presets | dvdavd captures/builders, LAN ptReal, gated to H6022 only | live-wired (LAN only) |
| H7161 custom voice (volume/code zero) | dex5 `CustomVoice.java` Companion `a` serializes actual `getVoiceVolume()` byte; coordinator preserves explicit 0 (R2 fixed) | live-wired; no physical sound output tested |
| H7161 custom fog, H7133 swing, H7140 gear, H7130 not-disturb, H7145 water level, H7170 DIY | Supplemental dex5 serializers vs shared-family builders | live-wired, gated; identity/revision-gated branches need real identity first |
| H1232/H1252 ceiling segments/zones | Experimental masked builders, H1252 CT 2700–6500 K + main/ring switches | live-wired, optimistic state, no readback claimed |
| H601F cloud zones | Developer API segmented zones (main 6, ring 0–5) | cloud-only; NOT a local zone implementation |
| H5107 advertisement sub-sensors, H5127 occupancy/motion | `H5107BroadParseImp`, `H5127ParseUtils` advertisement parsing | live-wired for the advertised subset only |

## Traced pure grammar only — no live acquisition

| Capability | Exact trace | Missing live work |
|---|---|---|
| H5058 report-add parser | `ParseUtils4H5058` smali method `e` (battery = low 7 bits of [10], R3 fixed) | Live via a manual H5043 gateway entry (`gateway_coordinator.py`); remaining: steady-state poll safety + capture proof |
| H5044 leak sub-device mapping | `ParseUtils4H5044SubLeak` Java | Live via a manual H5044 gateway entry; remaining: steady-state poll safety + capture proof |
| Gateway enumeration | `apk_trace_protocol.py` pure enumeration parsers/builders | Live: `gateway_coordinator.py` enumerates via count + 0xAC pair-info reassembly (`gateway_protocol.GatewayPairInfoCollector`). V068-F4 resolved: the sno-enumeration reply layout is now consumed by `parse_gateway_pair_info_records`, not "untraced". The 0xAC assembler implements the APK start-header predicate (Controller4SubDevicePairInfo4Bind.isSameController) + structured multi-reply framing (metadata bytes 2-6, initial data offset 7, continuations offset 2, terminal 0xFF, final-length) and rejects unknown variants (review N2); failed/removed/reassigned leaves are invalidated/pruned instead of publishing stale state (N3) and H5058 type-12 moisture is unknown/omitted, never dry-by-default (N4). Remaining: hardware-capture confirmation of that framing (incl. byte-3 metadata / any single-packet form), advertised gateway name unproven (manual entry only), steady-state poll safety unproven — live acquisition is still not hardware-validated — all three recorded as machine-readable records in `gateway_blocked.py` (`GATEWAY_UNPROVEN_ASPECTS`); a second 0xAC request builder exists in the grammar (`Message4ReadMatterSubs`, payload [2]) and is production-unimported, still production-unimported |
| H5109/H5310 pool frames | `ParseUtils4H5109` / `ParseUtils4H5310`, 17-byte valid-bytes frames | Live via a manual H5042/H5043/H5044 gateway entry; remaining: entity freshness under real polling + capture proof |
| H5901 water timer | Pure valve/status/read builders | Gateway entry sends the evidenced AA 04 `[sno]` status read but keeps the reply uninterpreted and creates no entities; valve never operated — the only interpretable field is the sno echo (valid[0]); the traced `H5901IotStatus` layout demonstrably misreads gateway valid bytes (sno at raw[2] vs valid[0]), proven by `h5901_gateway_reply_layout_check` in `gateway_blocked.py`. Safe local session + valve close/duration/failure proof still required before any valve wiring: the six-item fail-safe checklist (`H5901_FAIL_SAFE_PROOF`) is all unproven, and `refuse_h5901_valve_write` always refuses |
| H5127 presence extras | `H5127ParseUtils.parseIotStatus4Detail` | Live caller/session not wired |
| H5129 | APK says Outdoor Motion Sensor; climate interpretation unverified | Motion acquisition/classification + capture; do not call it a verified climate sensor |
| H5089 wake/sleep schedules, night-light colour | Pure wake/sleep layouts | Entity/session wiring, RGB semantics, verification |
| H6138 richer layout | Pure scene/music helpers (H6181/H6139 grammars, pact-dependent) | Production profile/parser/entity integration not ported (teh-hippo parity, 24 models) |

## Unknown — no exact caller/serializer established

| Capability | Evidence position |
|---|---|
| H1880 projector | Whole-light LAN only (official WLAN guide, final batch A, 0x07); tri-zone/effects/BLE still no serializer |
| H5210 thermo mini | 7.7.10 resource-listed only — no local advertisement/GATT parser |
| H1250 zones | Local zone/caller route unresolved; dead cloud toggles suppressed; only evidenced zone path is account/AWS frame, out of scope |
| H5054 leak | 433 MHz RF-only leaf (rtl_433 decodes it); no direct BLE path. Blocked record in `gateway_blocked.py` (`GATEWAY_BLOCKED_RECORDS["H5054"]`): the unblocker is an SDR/rtl_433 ingest design decision, or an H5040 gateway-local capture — no SDR capture was performed in this pass |
| H5058/H5059/H5830 leak products | Live via a manual H5042/H5043/H5044 gateway entry (`gateway_coordinator.py`); no own entry, advertised gateway name unproven, capture proof still missing |
| Gateways H5040/H5041/H5042/H5043/H5044/R5044/H5151 | H5042/H5043/H5044 live as manual entries (address + model); H5040/H5041/R5044/H5151 still no entry/discovery/coordinator — no traced sub-device info-read controller for them; discovery identity, session/auth, multi-frame assembly, sub-device identity missing for the blocked four. Each blocked route is now a machine-readable record in `gateway_blocked.py` (`GATEWAY_BLOCKED_RECORDS`, with exact missing evidence + unblocker); R5044's name match to H5044 is recorded there as NOT protocol evidence, no alias registered |
| Meat probes H5192/H5194/H5196/H5199/H5610 | H5192/H5194 AWS IoT ptReal pull only (builders/parsers/pull planner implemented batch A, meat_probe_protocol.py; no AWS IoT account transport here); H5196/H5199 no per-SKU register map; H5610 BLE advertisement route identified (homebridge-govee #1425) but byte layout not retrieved — no parser wired; account-MQTT decoding elsewhere is not direct BLE |
| Batch-2 reassessment (pure-grammar 6 + routes, 2026-12-13) | Uncle 5b22814 files + local inputs re-read text-only: no new caller/serializer/session/capture evidence for H5040/H5041/H5151/R5044/H5901/H601F, H5610, R16D0 (Brady-Woods `spec/devices.yaml` not in local inputs/uncle set — row still unread, no alias), H5192/H5194/H5196/H5199, H5210, H1880, H5081, H1250, H5129; hippo tree contains none of them. Unified machine-readable blocked records with exact missing caller/serializer/session/capture + sources checked in `blocked_routes.py` (`completed=False` for all, test-pinned); blocked ≠ completed, H5901 valve checklist only, never operated |
| Contact/motion H5023/H5024/H5026 | Gateway leaves (`needBle=false`); exact gateway/RF/local evidence missing |
| H5081 plug | APK-listed, no BLE package/reference in checked layers; cloud-only listing is not BLE evidence |
| H7106/H7112/H7149 beyond power | Family models; exact beyond-power functions/identity readers missing |
| H1250/H601F/H1880 local serializers | H1250/H1880 whole-light LAN only; H601F Matter/cloud; zone/effect local serializers still missing |
| teh-hippo richer profiles (24 models incl. H6138) | All 24 in APK union; richer features not ported, current basic/explicit rows kept, not claimed |
