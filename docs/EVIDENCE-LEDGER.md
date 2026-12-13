# Govee Connect — per-family evidence ledger 

Date: 2026-12-12, reconciled 2026-12-13 for 0.6.7. Generated
counts: [COVERAGE-MATRIX.md](COVERAGE-MATRIX.md). States: **research lead** →
**protocol evidenced** → **implemented** (serializer/parser) →
**transport wired** → **entities wired** → **regression tested** →
**hardware verified**; or **unsupported locally** + reason. A family
is only as strong as its weakest column. **Nothing in this ledger is
hardware-verified by this project** except where a row says so
(H613E only, per `docs/BLE_EVIDENCE.md`).

## APK evidence provenance

- 7.6.21 anchors below were originally **cited from a review** (labelled *(cited)*). The sensor rows were then checked
  directly against the hash-verified
  `govee-home-7.6.21-1119-decompiled-reference.zip` (SHA-256
  `8bf73873b6d359f5d62865d82e80667291c3a04e354aef13024768982905e0d2`)
  on 2026-12-12: merged `jadx/sources`, `jadx-per-dex` Java and
  `apktool` smali read as text only, nothing run or installed.
  Gateway compose readers and the H5127/H5129/H5089 absences below
  are from that direct search. (H5089 total/night-light/child-lock
  payloads were later traced 2026-12-13 from targeted older smali
  in the handoff and wired in 0.6.6; the 7.6.21 absence stands.) Text evidence is still not hardware
  proof.
- Implemented layouts in this tree rest on the earlier evidence
  recorded in `docs/LOCAL-SUPPORT-INVENTORY.md`: Govee Home 7.5.30
  serializers/parsers and 7.7.10 catalogue resources, read as data only. Community evidence is recorded in
  `docs/SOURCE-INVENTORY.md`.

7.6.21 navigation anchors *(cited; sensor rows verified by direct text search 2026-12-12)*, paths relative to
`jadx-per-dex/`:

- `classes10/sources/com/govee/base2light/ble/controller/AbsSingleController.java`
  — ordinary read/write pro bytes, payload offsets, success byte.
- Same directory `SecretKeyController.java`, `BleProtocolConstants.java`
  — B1/B2 token grammar, eight-byte payload, auth-result semantics.
- `classes4/sources/com/govee/widget/view/temHumDevice/ble/H50ThBroadParseImp.java`
  — H5053 shared parser list, little-endian hundredths fields.
- Same directory `H51ThBroadParseImp.java` — H5111/H5171/H5220 list,
  packed climate family.
- Same directory `H5107BroadParseImp.java` — two ten-byte slots at
  self-protocol offsets 6/16, device type 0xF1, packed climate fields.
- `classes11/sources/com/govee/base2light/iot/common/CmdPtReal.java`
  — Base64 controller frames in the command list.
- `classes12/sources/com/govee/base_h71xx/sku_base/BleProtocolConstants.java`
  — shared appliance accessors; resolve to numeric fields, never guess
  from accessor letters.

## Ledger

Registration → transport → controller → serializer → parser → HA
conversion, per family. "HA conversion" names where wire values become
entities/units; unproven units are called out.

| Family | Registration / transport / controller evidence | Serializer / parser evidence | HA conversion | State |
|---|---|---|---|---|
| BLE plugs H5080/H5082/H5083/H5085 (mask) | h5080 package, goods 43/50, FrameV1/V2, SwitchControllerV2 + SecretKeyController; B1/B2 *(7.6.21 cited)* | `plug_protocol.py` mask byte, secret handshake; exact fixtures `tests/test_plug_protocol.py` | Per-outlet switch entities; H5083/H5085 Matter-preferred labelling | Implemented, transport+entities wired, regression tested. **Not hardware verified.** Switch writes confirmed by ack/readback (unconfirmed → error + unknown state); missing/refused/rejected credential raises a Repairs prompt, cleared on successful auth |
| BLE plug H5086 (plain + electric) | h5086 package, Switch/Secret/DeviceElectric controllers | Plain switch; electric cmd 0x19 BE fields; power factor is a wire field in the `ee19` notification (byte 15, percent, encrypted or plaintext form — community port, see SOURCE-INVENTORY); the APK package itself names no PF field, and a derived P/(V·A) value also exists, labelled derived | Switch + power/voltage/current/energy sensors; energy/runtime units source-derived, unproven | Implemented, wired, regression tested. Not hardware verified |
| BLE plug H5089 (2 outlets + night light) | goods 307 (present in 7.6.21 `KmpGoodsType`); total/night-light/child-lock classes absent from 7.6.21, traced 2026-12-13 from targeted older smali (`Controller4TotalSwitch` cmd 0x02, `Controller4NlSwitch` cmd **0x1B** correcting earlier 0x00, `Controller4ChildLock` 0x1F) | Mask + total `33 02` + night-light `33 1B 01 01` + child-lock `33 1F 02` builders/parsers, exact fixtures | Outlet + All-outlets + Night light + Child lock switch entities (night-light state unknown until read/notify; colour and wake/sleep not wired, pure grammar only) | Implemented/wired/tested 0.6.6, **not hardware verified** |
| BLE strip H5160/H5161 (3 outlets) | goods 90, FrameV4/BleOpV4, getPlugNum(90)=3, SwitchControllerV2 + Secret (inventory plug section) | Mask writes/read bitfield + secret-key reuse; exact-fixture tests | Wired 0.4.0: discovery, coordinator routing, three outlet switch entities; switch writes ack/readback-confirmed, credential repair prompt as plugs | **Source-derived, hardware-unproven.** Transport+entities wired and regression tested; no real strip has verified discovery/model identification, pairing/token acquisition, B2 auth, each outlet on/off, readback bitfield, ack behaviour, reconnect/re-auth, proxy path, or app-control loss after pairing. Exact owner checks: HARDWARE-TEST.md |
| BLE plug H5081 | No APK BLE package; cloud listing only | Refusal guard | None | **Unsupported locally** — no BLE evidence |
| BLE appliances H710x–H717x (57 models; 54 beyond power, family groups) | Per-package `Support`/`ApplicationImp` SKU lists; AbsSingleController envelope 20 B XOR, pro 0x33/0x3A/0xAA; BleProtocolConstants *(7.6.21 cited)* | `appliance_family_protocol.py` mode/gear/temp/humidity/timer/lock/etc per group; gated variants refuse | Power wired for all; mode-control entities wired 0.3.1; bean/compound entities wired 0.6.6 (H7161 fog/lighting/voice, H7133 swing-leaf, H7130 rotate/not-disturb, H7145 water level, H7151 dehumidifier state, H7140 gear position, H7170 kettle DIY; kettle DIY names/thermometer-bind/timer multi-reply unwrapped) | **Downgraded claim:** shared-envelope + shared family serializer ≠ per-model verified. Each model inherits its group's serializer by APK SKU-list registration only; revision gates (heater auto variant, H7129 hw/fw, H7151 lock pro, H7130 V1/V3) are caller-supplied and unproven. Implemented/wired/tested as families; **no model is individually hardware verified** |
| Appliances H7106/H7112/H7149 | Mode bean/UI only (H7149 rhythm write only) | No builder beyond power (H7149 rhythm write offered) | Power only | Insufficient evidence beyond power; not cloud-substituted |
| Kettles H7170/H7171/H7175 temp; ice makers H7172/H7178/H717D | RealTimeTemController cmd 0x10 signed BE ÷100; ice work status AA 19 | `appliance_protocol.py` + family module | Temperature sensor / work status | Implemented/wired/tested, not hardware verified |
| BLE climate advertisements (H5051–H5220 set) | WidgetTemHumDataOp → IThBroadParse `supportSku()` lists; H50/H51 parsers *(7.6.21 cited)*; Bluetooth-Devices/govee-ble parser corroborates older set | `sensor_protocol.py` + `sensor_family_protocol.py` (H5053 LE hundredths; H5111/H5171/H5220 packed; R5112) | Passive climate entities (°C/%RH/battery) | Implemented, transport (advertisement) + entities wired, regression tested. Not hardware verified |
| H5107 gateway sub-sensors | H5107BroadParseImp two slots offsets 6/16, type 0xF1; 7.6.21 caller found: `com.govee.h5043.ble.controller.Compose4ReadH5107` (read cmd 0x04 payload `[sno]`; warning cmd 0x08 payload `[sno,3]` temp / `[sno,4]` humidity) sent over BLE to the **gateway** during sub-device binding | Advertisement slots + status frame + warning ranges parsed; exact gateway request builders + reply extraction implemented, not wired to transport | Advertisement entities live; status/warning via ingest only | Advertisement wired+tested. Status/warning: implemented+tested, **live acquisition not wired** — no H5042/H5043/H5044 gateway entry/discovery/coordinator here, no GATT UUID literals in the gateway packages, binding-flow read is not proven steady-state polling. Refusal guard + boundary registry in `sensor_family_protocol.py` |
| Pool H5109/H5310 | ParseUtils4H5109/4H5310, ThSubCons type map; scan-record window bytes 31..47; 7.6.21 callers: `com.govee.h5042.ble.controller.Compose4ReadH5109` (cmd 0x04 `[sno]`; warning cmd 0x08 `[sno,0]`) and `com.govee.h5043.ble.controller.Compose4ReadH5310` (cmd 0x04 `[sno]`), both BLE-to-gateway during sub-device binding | 17-byte frame + scan-record parsers; calibration/warning scales raw/unproven; exact gateway request builders implemented, not wired | Entities from ingested frames | Implemented+tested, **live acquisition not wired** — same gateway-entry/GATT/steady-state gaps as H5107. Advertisement manufacturer-payload mapping unproven; settling capture: app reading the sub-sensor through its gateway outside binding (HCI/proxy), gateway model/firmware, GATT UUIDs, notification registration, request/reply frames |
| Presence H5127 | Advertisement `ec00…` occupied/motion; status frames `parseIotStatus4Detail`, radar sensitivity fw ≥1.00.10 gate (earlier evidence). 7.6.21 Java+smali search: **zero** occurrences of `H5127ParseUtils`, `parseIotStatus4Detail`, `onlyIdentifyHuman`, `radarSensitivity`, `checkDistance`, `noHumanJudge`, `BleBroadcast4H5127` | Advertisement + status-extra parsers | Occupancy/motion wired; extras via ingest only | Advertisement wired+tested. Extras: direct-BLE setter grammar traced (`apk_trace_protocol.py`) and wired experimental 2026-12-13 over shared control characteristics with read-first/readback guards; hardware-unproven, no cloud substitution. Settling capture: app opening H5127 settings/detail over Bluetooth (GATT UUIDs, writes, notifications, firmware) |
| Buttons/events H5121–H5126, H5130 | Encrypted-event advertisement (AES-ECB + CRC16), model id plaintext | `sensor_protocol.py`, dedup + H5130 pressure preservation | Event/binary entities | Implemented/wired/tested, not hardware verified. Button set complete vs catalogue |
| H5129 | APK: Outdoor Motion Sensor, h5121 family. 7.6.21 occurrences only in `Constant4L5`, `DgwRouterRuler` (`/h5121/h5129/…` detail route) and `ThDbgwLinkageSupport` trigger list — no climate parser, no motion advertisement layout. Community: 6-byte climate, active scan | Climate parser present (reference-only fixture) | Climate entities renamed "(unverified)", diagnostic category | **Conflict — research lead.** Neither climate nor motion is proven; needs raw advertisement + scan-response capture (name, company IDs, service data, idle/motion/light states, firmware, gateway binding). Do not present as proven either way |
| Leak H5054/H5058/H5059/H5830 | H5054 433 MHz RF leaf (cloud-push shape only); H5058/H5059/H5830 gateway sub-devices | Pure APK sub-device parsers implemented+tested (`apk_trace_protocol.py`, production-unimported); refusal guards for live acquisition | None locally | **Unsupported locally** as a live path — gateway entry/session/acquisition unwired |
| Probes/environment H5055/H5106/H5112/H5140/H5178/H518x/H5191/H5198 | Advertisement layouts in sensor_protocol; govee-ble corroboration | Parsers + rotating-probe merge/freshness | Passive entities | Implemented/wired/tested, not hardware verified |
| Sensors H5023/H5024/H5026, H5192/H5194/H5196/H5199, H5210 | Catalogue/classes only, no layout extracted | Refusal guards | None | **Unsupported locally** — insufficient evidence |
| H5610 | homebridge-govee 11.41.1-beta.17 decoder + APK BcDeviceInfoParseUtil H5610 parser + BbqConstant.j0 scan prefix (investigation batch 1, 2026-12-13) | `h5610_protocol.py` exact 22-byte record / 20-byte HA payload, rotating-pair merge + freshness | Probe temp/high/low, connected/alarm, base battery | Implemented/wired/tested advertisement-only, not hardware verified |
| R16D0 | Brady-Woods govee-ble-local 1.8.0 exact generated row, app_traced, goods 69, pact (2,1) only (investigation batch 1, 2026-12-13) | `r16d0_protocol.py` + pact-gated EXPERIMENTAL profile, AC status burst assembly | Light + segments + gradual switch | Implemented/wired/tested, not hardware verified; scenes gated (no exact catalogue) |
| BLE lights, explicit profiles (44) | Per-model grammars in const.py + generated parsers; H613E serializer + hardware | Exact fixtures per grammar | Light entities | Implemented/wired/tested (36 supported / 6 experimental / 2 source-derived). H613E **hardware verified** (RGB + 5000 K); H6076/H1A42/H61F5 explicit grammars, hardware-unproven; H617F/H618C source-derived siblings. Incl. H619Z experimental, H1232/H1252 ceiling, H3001, H615B |
| BLE lights, legacy-generic (396) | Legacy `33 05 02` RGB, raw brightness; catalogue equivalence, not per-model wire proof | Power/brightness/static only; scene/music/segment/CT/status refused for generic set | Light entities (basic) | Implemented/wired/tested as basic only. 396-model claim is catalogue-level, **not per-model verified**. Total light profiles 440 |
| BLE lights H1250/H601F zone | No BLE zone serializer layout | Refusal guards (BLE); H601F cloud segmented zone wiring | H601F main/background cloud zone lights (optimistic); H1250 none | BLE **unsupported locally**; H601F cloud zones wired, hardware-unproven |
| LAN whole-light | Official LAN UDP JSON (4001/4002/4003), govee-local-api dependency | Scan/devStatus/turn/brightness/colorwc | Light entities; unknown SKU on/off only | Implemented/wired/tested, not hardware verified here. Revision matters |
| LAN ptReal segments/scenes/music | CmdPtReal Base64 frames *(7.6.21 cited)*; govee-local-api message layouts | `lan_ptreal_protocol.py` segment/scene/scene-code/music/envelope; parameter-less scenes included | Scene/segment path wired; scene library **cache-only by default**, downloaded only via the explicit one-shot "Download/refresh scene library now" LAN option; no-cache/corrupt-cache cold start = basic control + scenes unavailable, cached scenes work offline, failed refresh preserves cache | Protocol implemented+tested (offline/no-cache/cached/refresh success+failure fixtures); per-model LAN acceptance gated/unproven; LAN music wired for H6022 only (presets + matrix services); other models' music acceptance insufficient and not exposed. Raw-hex wire variant not in evidence — not implemented |
| Water timer H5901/H5044, cameras, Matter-only | H5901 pure grammar traced (IoT status, direct-BLE reads, valve frame); Matter via HA Matter integration | Pure grammar only (`apk_trace_protocol.py`, production-unimported); boundary registry + refusal guard; valve not operated | None in this integration | **Unsupported locally** live — session/fail-safe proof missing |
| Gateway/Wi-Fi sensor values | Cloud capability reporting only | None local | Cloud entities where reported | **Unsupported locally** — cloud-only, labelled |

| H60B0 | Bottom-zone CT + top-zone ripple + sub-light switches + onboard music preset select (`33 05 13 <code> 63`, built-in mic; Custom excluded) | Builders/parsers + fixtures | Number/switch/select entities; whole-light CT not claimed; music preset no readback | Implemented/wired/tested 0.6.6, not hardware verified |
| H619Z | Mezzle 0x15 whole-strip evidence | Explicit experimental profile | Light entity (power/brightness/static) | Implemented/wired/tested, not hardware verified |

## Explicit downgrades

1. **54 appliance models:** "implementable beyond power" means a
   shared family serializer exists and the APK package's SKU list
   registers the model under it. It does **not** mean each model was
   individually traced end-to-end or tested on hardware. Per-model
   state = family state, minus any revision gate the caller cannot
   yet supply.
2. **396 legacy-generic lights:** same downgrade — catalogue
   equivalence for basic power/RGB/brightness only.
3. **H5129 climate readings** may be wrong (motion-sensor conflict).
4. **Pool/status/warning/presence-extra entities** exist from ingested
   exact frames. The 7.6.21 pool/status/warning caller is
   gateway-BLE during sub-device binding; without a gateway entry,
   GATT UUIDs and steady-state proof they are not end-to-end local
   support, and the integration refuses live acquisition rather than
   guessing a caller.
5. **7.6.21 anchors**: sensor rows verified by direct text search
   2026-12-12; other rows remain cited. 7.6.21 serializers are not
   proof a later phone-installed build is unchanged.
6. **H5160/H5161 strips** are wired but **source-derived and
   hardware-unproven** everywhere; "three outlet entities" is a
   wiring statement, not a works-on-hardware claim.
