# Govee Connect — per-family evidence ledger (Batch E)

Date: 2026-12-12. States, per brief §9: **research lead** →
**protocol evidenced** → **implemented** (serializer/parser) →
**transport wired** → **entities wired** → **regression tested** →
**hardware verified**; or **unsupported locally** + reason. A family
is only as strong as its weakest column. **Nothing in this ledger is
hardware-verified by this project** except where a row says so
(H613E only, per `docs/BLE_EVIDENCE.md`).

## APK evidence provenance

- 7.6.21 anchors below are **cited from the brief §7E / review, not
  re-verified in this batch**: the
  `govee-home-7.6.21-1119-decompiled-reference.zip` was not opened
  here. Its SHA-256 per brief is
  `8bf73873b6d359f5d62865d82e80667291c3a04e354aef13024768982905e0d2`;
  hash verification is the coordinator's job before anyone relies on
  the archive. Rows citing 7.6.21 are labelled *(cited)*.
- Implemented layouts in this tree rest on the earlier evidence
  recorded in `docs/LOCAL-SUPPORT-INVENTORY.md`: Govee Home 7.5.30
  serializers/parsers and 7.7.10 catalogue resources from the handoff
  zip, read as data only. Community evidence is recorded in
  `docs/SOURCE-INVENTORY.md`.

7.6.21 navigation anchors *(cited, brief §7E)*, paths relative to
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
| BLE plugs H5080/H5082/H5083/H5085 (mask) | h5080 package, goods 43/50, FrameV1/V2, SwitchControllerV2 + SecretKeyController; B1/B2 *(7.6.21 cited)* | `plug_protocol.py` mask byte, secret handshake; exact fixtures `tests/test_plug_protocol.py` | Per-outlet switch entities; H5083/H5085 Matter-preferred labelling | Implemented, transport+entities wired, regression tested. **Not hardware verified.** Auth ordering/reconnect/redaction = Batch A |
| BLE plug H5086 (plain + electric) | h5086 package, Switch/Secret/DeviceElectric controllers | Plain switch; electric cmd 0x19 BE fields; no PF wire field (derived only, labelled) | Switch + power/voltage/current/energy sensors; energy/runtime units source-derived, unproven | Implemented, wired, regression tested. Not hardware verified |
| BLE plug H5089 (2 outlets + night light) | goods 307, Frame4H5089, SwitchControllerV2 + Secret; Controller4NlSwitch cmd 0x00, Controller4TotalSwitch cmd 0x02, NL wake/sleep 0x29/0x28 — payloads untraced | Mask switch implemented; night-light builder **refuses** | Two switch entities; night-light entity present but unavailable | Switch: implemented/wired/tested, not hardware verified. Night light: **unsupported locally** (payload not evidenced; community RGB night light is account/AWS path) |
| BLE strip H5160/H5161 (3 outlets) | goods 90, FrameV4/BleOpV4, getPlugNum(90)=3, SwitchControllerV2 + Secret (inventory plug section) | `community_family_protocol.py` mask writes/read bitfield + secret reuse; 13 exact-fixture tests | **Not wired**: needs const.PLUG_MODELS, discovery token, manifest matcher, coordinator routing, 3 switch entities | Protocol evidenced, implemented, regression tested. Transport/entities **not** wired. Not hardware verified |
| BLE plug H5081 | No APK BLE package; cloud listing only | Refusal guard | None | **Unsupported locally** — no BLE evidence |
| BLE appliances H710x–H717x (54 models, 25 groups) | Per-package `Support`/`ApplicationImp` SKU lists; AbsSingleController envelope 20 B XOR, pro 0x33/0x3A/0xAA; BleProtocolConstants *(7.6.21 cited)* | `appliance_family_protocol.py` mode/gear/temp/humidity/timer/lock/etc per group; gated variants refuse | Power wired for all; mode-control entities wired 0.3.1 | **Downgraded claim:** shared-envelope + shared family serializer ≠ per-model verified. Each model inherits its group's serializer by APK SKU-list registration only; revision gates (heater auto variant, H7129 hw/fw, H7151 lock pro, H7130 V1/V3) are caller-supplied and unproven. Implemented/wired/tested as families; **no model is individually hardware verified** |
| Appliances H7106/H7112/H7149 | Mode bean/UI only (H7149 rhythm write only) | No builder beyond power (H7149 rhythm write offered) | Power only | Insufficient evidence beyond power; not cloud-substituted |
| Kettles H7170/H7171/H7175 temp; ice makers H7172/H7178/H717D | RealTimeTemController cmd 0x10 signed BE ÷100; ice work status AA 19 | `appliance_protocol.py` + family module | Temperature sensor / work status | Implemented/wired/tested, not hardware verified |
| BLE climate advertisements (H5051–H5220 set) | WidgetTemHumDataOp → IThBroadParse `supportSku()` lists; H50/H51 parsers *(7.6.21 cited)*; Bluetooth-Devices/govee-ble parser corroborates older set | `sensor_protocol.py` + `sensor_family_protocol.py` (H5053 LE hundredths; H5111/H5171/H5220 packed; R5112) | Passive climate entities (°C/%RH/battery) | Implemented, transport (advertisement) + entities wired, regression tested. Not hardware verified |
| H5107 gateway sub-sensors | H5107BroadParseImp two slots offsets 6/16, type 0xF1 *(7.6.21 cited)* | Advertisement slots + status frame + warning ranges parsed | Coordinator/entity wiring done; status/warning via ingest only | Advertisement path wired+tested. Status/warning: implemented+tested, **transport not wired** (no evidenced GATT caller; IoT dispatch traced) |
| Pool H5109/H5310 | ParseUtils4H5109/4H5310, ThSubCons type map; scan-record window bytes 31..47 | 17-byte frame + scan-record parsers; calibration/warning scales raw/unproven | Entities from ingested frames | Implemented+tested, **transport not wired** — unsupported locally end-to-end until a caller (characteristic+frame) is evidenced. Advertisement manufacturer-payload mapping unproven |
| Presence H5127 | Advertisement `ec00…` occupied/motion; status frames `parseIotStatus4Detail`, radar sensitivity fw ≥1.00.10 gate | Advertisement + status-extra parsers | Occupancy/motion wired; extras via ingest only | Advertisement wired+tested. Extras implemented+tested, transport not wired |
| Buttons/events H5121–H5126, H5130 | Encrypted-event advertisement (AES-ECB + CRC16), model id plaintext | `sensor_protocol.py`, dedup + H5130 pressure preservation | Event/binary entities | Implemented/wired/tested, not hardware verified. Button set complete vs catalogue |
| H5129 | APK: Outdoor Motion Sensor, h5121 family, GATT setting cmds 0x01/0x03. Community: 6-byte climate, active scan | Climate parser present (reference-only fixture) | Climate entities (unverified) | **Conflict — research lead.** Neither climate nor motion is proven; needs real advertisement capture. Do not present as proven either way |
| Leak H5054/H5058/H5059/H5830 | Gateway/cloud push shapes only (H5151 sub-devices) | Refusal guards; no parser invented | None locally | **Unsupported locally** — cloud/gateway-only in evidence |
| Probes/environment H5055/H5106/H5112/H5140/H5178/H518x/H5191/H5198 | Advertisement layouts in sensor_protocol; govee-ble corroboration | Parsers + rotating-probe merge/freshness | Passive entities | Implemented/wired/tested, not hardware verified |
| Sensors H5023/H5024/H5026, H5192/H5194/H5196/H5199/H5610, H5210 | Catalogue/classes only, no layout extracted | Refusal guards | None | **Unsupported locally** — insufficient evidence |
| BLE lights, rich explicit (23) | Per-model grammars in const.py + generated parsers; H613E serializer + hardware | Exact fixtures per grammar | Light entities | Implemented/wired/tested. H613E **hardware verified** (RGB + 5000 K). Siblings (H6076/H1A42/H61F5 etc.) experimental, not hardware verified |
| BLE lights, basic explicit (11) + legacy-generic (401) | Legacy `33 05 02` RGB, raw brightness; catalogue equivalence, not per-model wire proof | Power/brightness/static only; scene/music/segment/CT/status refused for generic set | Light entities (basic) | Implemented/wired/tested as basic only. 401-model claim is catalogue-level, **not per-model verified** |
| BLE lights H3001 encrypted, H615B alt-characteristic | Named exceptions in const.py | Dedicated session/characteristic | Light entities | Implemented/wired/tested, not hardware verified |
| BLE lights H1250/H601F zone | Named as needing dedicated work; no layout | Refusal guards | None | **Unsupported locally** — insufficient evidence |
| LAN whole-light | Official LAN UDP JSON (4001/4002/4003), govee-local-api dependency | Scan/devStatus/turn/brightness/colorwc | Light entities; unknown SKU on/off only | Implemented/wired/tested, not hardware verified here. Revision matters |
| LAN ptReal segments/scenes/music | CmdPtReal Base64 frames *(7.6.21 cited)*; govee-local-api message layouts | `lan_ptreal_protocol.py` segment/scene/scene-code/music/envelope; parameter-less scenes included | Scene/segment path wiring = Batch B | Protocol implemented+tested; per-model LAN acceptance gated/unproven; music acceptance insufficient. Raw-hex wire variant not in evidence — not implemented |
| Water timer H5901/H5044, cameras, Matter-only | Gateway/cloud claims; no local layout; Matter via HA Matter integration | Refusal guard (H5901) | None in this integration | **Unsupported locally** in this integration |
| Gateway/Wi-Fi sensor values | Cloud capability reporting only | None local | Cloud entities where reported | **Unsupported locally** — cloud-only, labelled |

## Explicit downgrades

1. **54 appliance models:** "implementable beyond power" means a
   shared family serializer exists and the APK package's SKU list
   registers the model under it. It does **not** mean each model was
   individually traced end-to-end or tested on hardware. Per-model
   state = family state, minus any revision gate the caller cannot
   yet supply.
2. **401 legacy-generic lights:** same downgrade — catalogue
   equivalence for basic power/RGB/brightness only.
3. **H5129 climate readings** may be wrong (motion-sensor conflict).
4. **Pool/status/warning/presence-extra entities** exist from ingested
   exact frames; without a transport caller they are not end-to-end
   local support.
5. **7.6.21 anchors** are cited, not re-verified, in this batch (see
   provenance above). 7.6.21 serializers are not proof the
   phone-installed 7.8.01 build is unchanged (brief §3).
