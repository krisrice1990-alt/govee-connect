# Govee Connect — missing local support inventory

Date: 2026-12-12. Version 0.5.0 beta. Update 0.5.0: unified
routing (verified-identity merge into one entity set, per-device
Automatic/Local only/Cloud only preference, verified Bluetooth
link picker, uncertain outcomes never blindly resent — see
docs/ROUTING.md); community ports wired, each gated to exactly
the evidenced models (H5083 encrypted session, H5086 ee19
electric incl. power factor, plug advertisement state,
H7101/H7111 fan speed, H60B0 native CT/ripple/sub-light switches (frame previously mislabelled music; corrected 0.5.1, real music payload not established) — see
docs/SOURCE-INVENTORY.md; fan oscillation's captured frame is
deliberately not sent, reason recorded there); scene library
download is explicit one-shot only. All of it is offline-tested
with fake transports and **hardware-unproven**. Update 0.4.0: plug auth
ordering/reconnect invalidation/secret-log redaction fixed with
stateful tests; LAN scene encoder wired into the real helper
(parameter-less scenes kept); H5160/H5161 strips wired
(**source-derived, hardware-unproven** — exact checks in
docs/HARDWARE-TEST.md); routing preferences + safe-fallback engine
added (docs/ROUTING.md); per-family evidence states now in
docs/EVIDENCE-LEDGER.md and community sources in
docs/SOURCE-INVENTORY.md. Scene library is cache-only by default,
downloaded only via the explicit one-shot LAN option; plug switch
writes are ack/readback-confirmed and a missing/refused credential
raises a Repairs prompt (docs/PAIRING.md). 7.6.21 decompiled
reference archive SHA-256 verified; sensor text searched directly
2026-12-12 (merged jadx, per-dex Java, apktool smali; read-only).
Pool/status/warning caller found but **gateway-bound** (below);
H5127 extras, H5129 and H5089 night light remain labelled gaps — no
evidenced local caller/payload, none invented. Owner direction: Bluetooth first,
then local Wi-Fi/LAN where a real local path exists. Cloud is not a
substitute for missing local support; cloud-only paths are labelled
**unsupported locally**. No protocol equivalence is inferred from a model
name or app asset alone. **Nothing here is hardware-proven**; layouts are
source-derived from Govee Home decompiled evidence (7.5.30 serializers,
7.7.10 catalogue resources) in the handoff zip, read as data only —
nothing from the zip was run or installed.

## Summary by verdict

| Family | Verdict summary |
|---|---|
| BLE plugs H5080/H5082/H5083/H5089 | Implementable local switch (wired: per-outlet switch entities, secret-key handshake) |
| BLE plug H5086 | Implementable local switch + electric reading (wired: switch + power/voltage/current/energy/power-factor sensors; ee19 notifications decode encrypted or plaintext; units source-derived, unproven) |
| BLE plug H5085 | Implementable layout, wired 0.3.1 (discovery + switch); Matter-preferred in app (version-gated intercept), labelled as such; BLE acceptance on a Matter-paired unit unproven |
| BLE plug H5081 | Insufficient evidence (no APK BLE package) — unsupported locally |
| BLE appliances H710x–H717x | 54/57 models in 25 family groups implementable beyond power (mode/gear/temp/humidity/timer/lock/etc in `appliance_family_protocol.py`); H7106/H7112/H7149 insufficient beyond power (H7149 rhythm write only). Entity wiring for mode controls done 0.3.1 (`appliance_control_entities.py`); gated variants refuse rather than guess |
| BLE climate sensors | Added H5053, H5111, H5171, H5220 advertisement parsing (wired into passive climate entities) |
| BLE gateway/pool/presence | H5107 advertisement sub-sensor slots + H5127 occupancy/motion live; H5109/H5310 pool, H5107 status/warning, H5127 extras parsers + ingest tested. 7.6.21 caller for pool/status/warning is BLE **to an H5042/H5043/H5044 gateway** during sub-device binding (`Compose4ReadH5107/H5109/H5310`, read cmd 0x04 `[sno]`, warning cmd 0x08); no gateway entry/discovery/coordinator or GATT UUID evidence here, so live acquisition is refused by guard, not invented; H5127 extras IoT/source-only |
| Buttons | Complete: H5122/H5125/H5126 + H5130 already parsed; no other button SKU in evidence |
| Leak H5054/H5058/H5059/H5830 | Cloud/gateway-only in evidence — **unsupported locally**, no layout invented |
| LAN ptReal | Envelope/segment/scene/music layouts implemented (`lan_ptreal_protocol.py`), incl. parameter-less library scenes; scene library cache-only by default with explicit one-shot download/refresh option, no-cache/corrupt-cache cold start graceful, cached scenes offline, failed refresh preserves cache; per-model acceptance still gated/unproven; raw-hex wire variant not present in APK — not implemented |
| BLE lights | No remaining gap with exact per-model layout not already implemented; H1250/H601F zone, generic-401 scene/music/segment/CT: insufficient evidence, guard refuses invented frames (`light_family_protocol.py`) |
| Water timer H5901/H5044, cameras, Matter-only | Insufficient evidence / use HA Matter — unsupported locally in this integration |
| Gateway/Wi-Fi sensors (cloud values) | Cloud-only — unsupported locally |

Counts: plugs 6 implementable wired (H5085 Matter-preferred) + 1 insufficient;
appliances 25/28 groups implementable, 3 models insufficient beyond
power; sensors 4 climate models wired + H5107/H5127 advertisement wiring live, H5109/H5310/H5107-status/H5127-extras ingest-only (gateway-bound/IoT caller, see summary);
lights/rest 21 family rows: 10 implementable (already), 2 cloud-only,
9 insufficient (rows overlap; plug/appliance rows superseded by the
plug/appliance sections below).


---

# Section: BLE plugs

# Govee smart plugs (H508x) — local BLE inventory

Evidence: decompiled Govee Home APK in the supplied handoff archive
(`govee-ai-handoff-complete.zip`), read as data only
(nothing run or installed). Primary sources are
`govee-apk-evidence/targeted/smali2/com/govee/h5080/` (437 files),
`.../h5086/` (415 files), and the shared base classes in
`govee-apk-evidence/dex16-decompiled/sources/com/govee/{base2light,base2kt,base2home}/`.
Reference projects in the zip were used only to corroborate outlet
counts. **No layout below is hardware-proven**; decompile evidence only.
Implementation: `custom_components/govee_connect/plug_protocol.py`
(pure, no HA imports) + `tests/test_plug_protocol.py` (24 tests).

## Shared transport (all models below except H5081)

- GATT service `00010203-0405-0607-0809-0a0b0c0d1910`, characteristic
  `00010203-0405-0607-0809-0a0b0c0d2b11` — identical in
  `h5080/ble/BleComm.smali` and `h5086/ble/BleComm.smali`
  (also `BleMultiComm` in both packages). H5086 additionally has a
  chart-data pair `494e5445-4c4c-495f-524f-434b535f2015` /
  `..._4857` (`h5086/ble/BleComm.smali` `isChartData`/`isSelfComm`);
  not needed for switch/energy.
- Frame: 20 bytes `[proType, commandType, payload…, 0-pad, XOR]`,
  checksum = XOR of bytes 0–18
  (`dex16 …/base2kt/utils/BleUtils.java` `p()`/`v()`, via
  `base2light/ble/controller/AbsSingleController.java` `f()`/`g()`).
  Research claim "20-byte frames, XOR checksum" **verified**.
- proType: write `0x33`, read `0xAA`
  (`AbsSingleController.getProType()`; `BleProtocolConstants`
  SINGLE_WRITE=51, SINGLE_READ=−86). Notifications: proType `0xEE`,
  subtype at byte 1, payload from byte 2
  (`base2light/ble/comm/AbsNotify.java`, `AbsNotifyParse.java`).
- Read replies: valid bytes at frame[2:19]. Write replies: success iff
  frame[2] == 0 (`AbsSingleController.m()`/`t()`,
  `AbsControllerNoEvent4Single.onResult()`). Reply matching in the app
  is by (proType, commandType) only; the notify path does **not**
  verify the checksum — `plug_protocol` verifies by default and offers
  `verify_checksum=False` if hardware proves otherwise.
- **Encryption: none on the BLE frames.** No EncryptWriter/AES/RC4
  reference exists under `com/govee/h5080` or `com/govee/h5086`
  (the AES-ECB+RC4 handshake from research belongs to newer lights,
  not these plugs). The only gate is the secret-key handshake:
  - Read token: `AA B1` + zeros. Reply payload `[0x01, token(8B), …]`;
    first byte ≠ 1 = refusal. App stores standard base64 (no wrap) of
    the 8 bytes per BLE address
    (`base2light/ble/controller/SecretKeyController.java`
    `parseValidBytes`; `h5080/config/SecretKeyConfig.smali`;
    `h5086/ble/controller/SecretController$Companion.smali` `c()`;
    `base2home/util/Encode.java` flag 2).
  - Present token: `33 B2` + raw 8 token bytes; generic write ack
    (`SecretKeyController.q()`; `SecretController.smali`
    `getCommandType()` write 0xB2 / read 0xB1;
    `SecretController$Companion.d()`).
  - Every BleOp (`BleOpV1/V2/V3/V4`, `BleOp4H5089`) builds a
    `SecretKeyController` from the stored token and returns null when
    none is stored, so wiring must obtain/store a token at pairing
    (read `AA B1` while the plug is in pairing mode) and present it
    (`33 B2`) after connecting, before switch writes. Whether
    re-pairing rotates the token on H5083 (research claim "pairing
    issues new auth key") is **not** established by these classes —
    treat the stored token as replaceable on each successful pairing
    read, and never log it (the APK itself logs it in places; do not
    copy that).
- Heartbeat/state poll: read cmd `0x01` doubles as heartbeat
  (`h5080/ble/controller/HeartControllerV2.smali`,
  `base2light …/HeartController.java` cmd 1).

## Per model

### H5080 — implementable (BLE switch, 1 outlet)
- Call path: goodsType 43 → `adjust/AdjustAc.smali` `A2()` FrameV1 →
  `adjust/v1/BleOpV1.smali` → `ble/controller/SwitchControllerV2` +
  `SecretKeyController`. SKU/goods mapping:
  `h5080/pact/Support.smali`, `pact/V1BleIotSkuItem.smali` f()=43,
  `Support.getPlugNum(43)=1`, `isOldH5080()` (soft version ≤ 10024
  parse) only affects timer UI paths found, not switch/auth.
- Switch write `33 01 11…23` on / `33 01 10…22` off (mask byte,
  below). Read `AA 01`; reply payload[0] bit 0 = on.
- No energy layout in the h5080 package. Do not expose power sensors.

### H5082 — implementable (BLE switch, 2 outlets)
- goodsType 50 (`V2BleIotSkuItem` f()=50, `getPlugNum(50)=2`) →
  FrameV2/`adjust/v2/BleOpV2.smali`, same `SwitchControllerV2` +
  secret flow. Outlet 0 mask `0x10/0x11`, outlet 1 `0x20/0x22`,
  all `0xF0/0xFF`; read reply bits 0–1.
- Corroborated as double-outlet by homebridge reference
  (`switchDouble: [H5082, H5089]`), cloud-side only.

### H5083 — implementable (BLE switch, 1 outlet; Matter-intercepted in app)
- Same goodsType 43 group as H5080 (`Support.isGoodsTypeH508035`),
  FrameV1/BleOpV1 path, plus a newer detail UI:
  `adjust/newdetail/H5083NewDetailRepository$loadParser$1.smali`
  parses switch as payload bit 0, and `h5080/iot/CmdTurn.smali`
  builds the identical mask byte for the IoT path. Switch/auth
  layouts are therefore evidenced twice, independently.
- Revision gate: `H5085MatterHelper$init$1.smali` `intercept()`
  returns true for H5083 unconditionally (MatterInterceptor), so the
  app may steer pairing to Matter. That does not remove the BLE
  layout, but wiring should expect Matter to be the app's preferred
  local path and must not assume a plug paired via Matter still
  accepts BLE secret reads — unproven either way.
- `Support.supportLockAndLightIndicator("H5083", …)` gates child
  lock/indicator UI on hard ≥ 10003 and soft ≥ 40100 (parsed
  versions); cmd `0x1F` child lock / `0x16` indicator exist in
  `ble/BleConstants.smali` but payloads were not traced — not
  implemented.

### H5085 — implementable over BLE, Matter-gated (1 outlet)
- In the goodsType 43 group (`Support.smali` SKU constants;
  `add/PairAcV1.smali` H5085 pairing image; `BleBroadcastProcessor`
  H5085 name), so the FrameV1 mask-switch + secret layout applies by
  the same call path as H5080/H5083 — this is a shared-code-path
  conclusion, not model-name equivalence.
- Gate: `H5085MatterHelper$init$1.intercept()` returns true only when
  both version pairs satisfy ≥ `"1.00.20"` (string compare) and
  == `"3.01.00"`; the class does not label which pair is hard/soft.
  Below that gate the app does not intercept for Matter.
- Verdict: wire BLE switch only behind the same pairing flow as
  H5080; prefer HA Matter where available. Energy: none evidenced.

### H5086 — implementable (BLE switch + energy, 1 outlet) — separate package
- Call path: `h5086/pact/H5086Support.smali` /
  `H5086BleIotSkuItem.smali`; `ble/Ble.smali` → `ble/BleComm.smali`
  (same UUIDs as above); controllers in `h5086/ble/controller/`.
  Pairing reads the secret via `add/PairViewModel.smali`
  (`SecretController$Companion.b()` read / `.d()` check).
- Switch is **plain**, not mask: write `33 01 01…33` on /
  `33 01 00…32` off; read reply on iff payload[0] == 1
  (`SwitchController$Companion.smali` `d()`/`c()`, cmd 0x01).
  Sending the h5080 mask byte `0x11` would read back as off.
- Energy: read `AA 19`, also unsolicited notify `EE 19`
  (`DeviceElectricController.smali` cmd 0x19;
  `ble/DeviceStateNotifyParse.smali` subtype 0x19). Payload
  big-endian (`BleUtil.getSignedInt(hFirst=true)`):
  `[0:3]` runtime raw ÷60, `[3:6]` electricUse ÷10000,
  `[6:8]` volts ÷100, `[8:10]` amps ÷100, `[10:13]` activePower ÷100
  (`DeviceElectricController$Companion.d()`; field order
  runtime/electricUse/volts/amps/activePower in
  `network/entity/ElectricData.smali`). Fixture: payload
  `000e10 003039 2f12 0096 004650` → 60 (min), 1.2345, 120.50 V,
  1.50 A, 180.00 W.
- **Power factor: no wire field.** No `powerFactor` reference in the
  h5086 package; research PF claim is not verified in the APK.
  `plug_protocol` exposes only derived `P/(V·A)`, labelled as such.
- Units caveat: volts/amps/watts follow the field names; energy
  (kWh) and runtime (minutes, raw = seconds) units are not labelled
  in the parser — confirm against a real plug/app UI before naming
  HA sensors `total_increasing` kWh.
- Other evidenced cmds (not implemented): basic info `0x07`,
  indicator `0x16`, exception state `0x17`, time monitor `0x1A`,
  child lock `0x1F`, power warning `0x27`
  (`ble/controller/ControllerProtocol.smali` + controller
  `getCommandType()` values). Notify subtypes: wifi `0x11`
  (payload[0]==0 = connected, `WifiNotifyParse`), read-all `0xAA`
  (`ReadAllNotifyParse`).

### H5089 — implementable (BLE switch, 2 outlets + night light)
- goodsType 307 (`V4BleIotSkuItem` f()=307, `getPlugNum(307)=2`) →
  Frame4H5089/`adjust/h5089/BleOp4H5089.smali`, which still uses
  `SwitchControllerV2` (mask byte) + `SecretKeyController`.
  Matter intercept returns true for goods 307 unconditionally.
- Extra controllers named in earlier evidence but payloads not
  traced/not implemented: total switch cmd `0x02`
  (`Controller4TotalSwitch`), night-light switch cmd `0x00`
  (`Controller4NlSwitch`), child lock `0x1F`, NL wake/sleep
  `0x29`/`0x28`. Per-outlet mask writes cover the switch entities;
  do not invent the total-switch or night-light payload. 7.6.21
  Java+smali text search (2026-12-12) found **no**
  `Controller4NlSwitch`, `Frame4H5089` or `Controller4TotalSwitch`
  (goods type 307 is present in `KmpGoodsType`); night light stays
  unavailable/refused until a BLE capture of the app toggling it
  over Bluetooth settles the payload.

### H5081 — insufficient evidence (do not wire local)
- No `com/govee/h5081` package and no H5081 string in the targeted
  h5080/h5086 smali. It appears only as a cloud `switchSingle` in
  homebridge-govee-reference `lib/utils/constants.js`. Cloud listing
  ≠ BLE layout; `plug_protocol` refuses it. Needs APK evidence from a
  build that contains it, or a hardware capture.

### H5160/H5161 strips — wired, source-derived, hardware-unproven
H5160/H5161 (goodsType 90, 3 outlets, FrameV4/BleOpV4) share the
mask-switch + secret layout and are wired in 0.4.0 with three outlet
switch entities, ack/readback-confirmed writes and the credential
repair prompt. That is a wiring statement only: discovery/model
identification, pairing/token acquisition, B2 auth, each outlet
on/off, readback bitfield, ack behaviour, reconnect/re-auth,
Bluetooth-proxy path and app-control loss after pairing are all
**hardware-unproven** until a real strip passes docs/HARDWARE-TEST.md.

## Mask switch byte (h5080 package models)

`SwitchControllerV2.q()` / `iot/CmdTurn.getCmd()`:
outlet 0 `0x10|on`, outlet 1 `0x20|(on?2:0)`, outlet 2
`0x40|(on?4:0)`, all `0xF0|(on?0x0F:0)`. The APK maps any other
outlet index to "all"; `plug_protocol` requires `outlet=None` for
all and raises otherwise. Read/heartbeat reply payload[0] is a
bitfield, bit i = outlet i (`SwitchControllerV2.parseValidBytes`,
`HeartControllerV2`).

## What wiring entities still needs (not in this deliverable)

1. GATT transport: connect to service/characteristic above, enable
   notifications, serialize request/reply by (proType, commandType),
   heartbeat-poll cmd `0x01` (and cmd `0x19` on H5086, or rely on
   `EE 19` notifies — cadence unproven).
2. Pairing/config flow: read secret (`AA B1`) during pairing, store
   base64 token in the config entry (never log/diagnostics), present
   it (`33 B2`) on each connect before writes; handle refusal by
   re-pairing, not by retrying writes. Warn that pairing may steal
   BLE control from the Govee app (research note, unproven here).
3. Entities: one switch per outlet (H5082/H5089: two), H5086 sensors
   voltage/current/power/energy(+derived PF only if labelled
   derived), availability from connection + heartbeat, not from
   cloud. No LAN API for plugs was found; cloud must not be presented
   as the local path.
4. Discovery: model identification from advertisements was not traced
   in this pass (`add/BleBroadcastProcessor.smali` checks goodsType +
   protocol via `Support.supportPact`); wiring needs that mapping
   before auto-discovery can name a model — do not guess from the
   advertised name alone.
5. Hardware proof: every layout above needs one real plug per family
   (mask vs plain switch especially) before claiming support.

---

# Section: BLE appliances

# Govee Connect — BLE appliance family inventory (H710x–H717x)

Date: 2026-12-12. Scope: fans H710x/H711x, purifiers H712x, heaters H713x,
humidifiers H714x, dehumidifiers H715x, diffusers H716x, kettles/ice makers
H717x — everything in `const.py` `APPLIANCE_MODELS` (57 models: 54
simple-power + 3 ice makers) beyond the existing power-only support.

Deliverable code: `custom_components/govee_connect/appliance_family_protocol.py`
(pure, no HA imports) + `tests/test_appliance_family_protocol.py` (23 tests,
exact packet fixtures + stateful session tests, all passing offline).
`appliance_protocol.py` is untouched. Nothing here is hardware-proven; every
layout is an APK serializer layout, and no equivalence is inferred from a
model name alone — a model only appears under a family when that APK
package's own `Support`/`ApplicationImp` SKU list names it.

Evidence: the supplied handoff archive (`govee-ai-handoff-complete.zip`), read as data only
(decompiled Java text viewed in place; nothing run, installed, or checked
out; no git in any extracted tree). Paths below are inside the zip under
`govee-apk-evidence/`: dex5 = `dex5-decompiled/sources/com/govee/…`,
dex18 = `dex18-decompiled/sources/com/govee/…`,
dex16 = `dex16-decompiled/sources/com/govee/…`.

## Current state vs APK

Current (`appliance_protocol.py` + `appliance_coordinator.py` +
`appliance_entity.py`, switch/sensor entities): primary power write
`33 01 <0|1>` (ice makers `33 01 01 01`/`33 01 00`), power read `AA 01`,
ice-maker work status `AA 19`, kettle real-time temperature `AA 10`
(H7170/H7171/H7175 only). Coordinator polls power (+kettle temp) every 60 s,
disconnects 15 s after use, writes without response on the write
characteristic and notifies on the read characteristic.

APK: every family below additionally has a mode controller (cmd `0x05`) and
most have gear/auto/custom, setting sub-switches (cmd `0x1F`), abnormal-info
(cmd `0x17`), state/equipment status (cmd `0x19`), and several have timer
groups (cmd `0x13`), constant-temperature (cmd `0x1A`), keep-warm
(cmd `0x22`) or delay-start (cmd `0x23`) controllers. Those are what the new
module implements, per family, only where the serializer is exact.

## Call path, envelope, UUIDs, encryption

Call path in the APK: UI/ViewModel → per-package `ble/controller/*Controller`
(extends dex16 `base2light/ble/controller/AbsSingleController`, or
`AbsSingelMultiSyncController` / `AbsOnlyReadSingleController` /
`AbsOnlyWriteSingleController`) → `getValue()` = `BleUtils.generate20Bytes(
getProType(), getCommandType(), q())` for writes, `…(p())` for reads →
shared BLE connection writes the 20-byte frame; replies are matched by
(pro, command) in `AbsController.isSameController` and parsed by
`parseValidBytes(body)` where body = frame bytes 2..18 for reads.

Envelope: 20 bytes `[pro, command, payload…, zero padding, XOR(0..18)]`
(dex16 `base2kt/utils/BleUtils.java` `Companion.p`, BCC = `v()`).
Pro bytes: read `0xAA`; ordinary write `0x33`; sync write `0x3A`
(`BleProtocolConstants.v1()` in dex18 `base_h71xx/sku_base/
BleProtocolConstants.java`, = field `e` = `DiyConstant.W` = 58; read pro
`O0()` = `BleThProtocol.a` = −86 = `0xAA`). Which controllers use sync is
per-package and recorded in the capability table — it is not uniform.
Ordinary write replies: byte 2 == 0 means success
(`AbsSingleController.t()`), body from byte 3. Sync write replies carry the
full body from byte 2 (`AbsSingelMultiSyncController.m()`), i.e. the device
echoes the new state; `parse_mode_reply` accepts both `AA 05` and `3A 05`.

UUIDs: service `00010203-0405-0607-0809-0a0b0c0d1910` and write
`…2b11` appear throughout the dex5/dex18 h71xx sources; read/notify
`…2b10` is the coordinator's existing characteristic. No appliance package
in dex5/dex18 references an encryption/secret-key controller (searched:
no `encrypt|secretKey` in h71xx `ble/` sources); the `…2b12` characteristic
in dex16 is OTA (`base2light/ble/ota/OtaManager.java`), not appliance
control. So: no encryption gate evidenced for these families — plain
20-byte frames on the existing characteristics. (Absence in the extracted
packages is not proof for unextracted firmware revisions; see Uncertainties.)

Constants: most packages use dex18 `base_h71xx/sku_base/
BleProtocolConstants.java` (obfuscated getter chains, resolved by following
field initialisers: mode cmd `d0()`=5, setting `D()`=31, abnormal `w()`=23,
state `X0()`/`O()`=25, timer `k1()`=19, constant-temp `E()`=26, keep-warm
`a0()`=34, delay `I()`=35, real-time-temp `P()`=16, gear `o0()`=1, custom
`k0()`=2, auto `f0()`=3, sleep `B0()`=5, natural `w0()`=6, storm/turbo
`H0()`/`I0()`=7, dry-clothes `m0()`=8, fan `n0()`=9). Three packages carry
their own constants class and were resolved separately: dex5
`h7121/BleProtocolConstants.java`, `h7130/BleProtocolConstants.java`,
`h7141/BleProtocolConstants.java`. Using the base table for those three
gives wrong command bytes — the module encodes the per-package values.

## Implemented layouts (exact APK serializers)

| Layout | Frame | Evidence (file/class) |
|---|---|---|
| Mode/gear write | `<33\|3A> 05 <mode> <value>` | `ModeInfo.Companion.c/d`, `RhythmModeController.q` per package |
| Gear-only write (H7121, H7130) | `33 05 <gear>` | dex5 `h7121/ble/controller/GearController.java`, `h7130/ble/controller/GearController.java` |
| Current-mode read | `AA 05 00` → body `[0, mode, value]`; gear/auto/custom read `AA 05 <mode>` | `ModeCurController.p`, `ModeGear/Auto/CustomController.p` |
| Auto humidity, simple | `33 05 03 <pct \| autoClose<<7>` | dex5 `h7141/h7142/h7160` `ModeAutoController.q` + `adjust/ModeAuto.java` |
| Auto humidity, H7150 | `33 05 03 <close> <comfort> <BE16 pct*100>` | dex5 `h7150/adjust/ModeAuto.java` `Companion.a/b` |
| Custom schedule | `<pro> 05 02 <(hi<<4)\|lo> 3×[gear, BE16, BE16]` | `adjust/ModeCustom.java` `Companion.b` (h7111/h7141/h7142/h7160; bean shared h7126/h7140, h7105 custom=5) |
| Heater constant temp | `33 1A <open> <autoOff> <BE16 target, bit7=F>`; read `AA 1A` | dex5 `h7132/h7135/ble/controller/ConstantTemperatureController.java`, `h7132/adjust/bean/ConstantTempInfo.java` |
| Heater auto (gated variants) | see module docstring | dex5 `h7132/h7133/h7135/adjust/ModeAuto.java` `Companion.a/b` |
| Setting sub-switch | `<33\|3A> 1F <sub> <0\|1>`, read `AA 1F <sub>` | `SettingSwitch/BeepSwitch/TempUnitSwitch/BaseSwitch/LockControllerV1/ModeShakeController` |
| Child lock | `33 10 <0\|1>` (H7121/H7122/H7130); `33 1F 02 <0\|1>` (H7150/H7151) | respective `ChildLockController.java` / `LockControllerV1.java` |
| Fan shake H7111 / H7105 | `33 1F 01 <0\|1>` / `33 1D 01 <speed> <angle> <BE16 centre*10> <sym>` , off `33 1D 00 <dir>` | dex5 `h7111/ble/controller/ModeShakeController.java`, `h7105/ble/controller/H7105ShakeController.java` + `adjust/ShakeBean.java` |
| Common-switch read | `AA 1F` → package-specific booleans | `CommonSwitchController.parseValidBytes` (h7105/h7132/h7133/h7135 parsed; others raw) |
| Air-quality state | `AA 19` → `[BE16 value, status, percent]` | dex18 `base_h71xx/sku_base/adjust/component/bean/AirQualityInfo.java` |
| Filter state | `AA 19` → H7121 `[flag, v]`, H7122 `[flag, v1, v2, v3]` | dex5 `h7121/h7122/ble/controller/FilterStateController.java` |
| Air-quality value H7122 | `AA 1C <v>` → body[0] | dex5 `h7122/ble/controller/AirQualityController.java` |
| Indicator / night light H7121 | `33 16 <0\|1>` / `33 18 <0\|1> <v>` | dex5 `h7121/ble/controller/{IndicatorLight,NightLight}Controller.java` |
| Timer group | `33 13 <group> <enableAndSwitch> <hh> <mm> <repeat> <mode> <modeValue>` (+`BE16 area` H7122 only); read `AA 13 <group>` | `TimerGroupController*.q/p`; dex18 `base_h71xx/…/bean/TimerInfoV2.java` (`Companion.j` bit packing, `Companion.c` parse) |
| Delay off H7130 | `33 11 <flag> <BE16 min>` (V1: cmd `0x26`); reply adds BE24 remaining s | dex5 `h7130/ble/controller/DelayOffController{,V1}.java` |
| Delay/definite start | `<33\|3A> 23 <on> <BE16 setMin> <BE32 epoch>` | `DefiniteTime/ModeStart/DelayStartController.q`, `adjust/DelayStartInfo.java` |
| Keep warm | `<33\|3A> 22 <on> <hi> <lo> <hi>` (APK serializer quirk, reproduced exactly) | `adjust/KeepWarm.java` `Companion.b` (h7170/h7171/h7173/h7175) |
| Kettle mode+temp | `3A 05 <mode> <BE16 °C*100>` (H7173/H7175 only) | dex5 `h7175/ble/controller/ModeController.java`, `h7173/ble/controller/ModeWriteTempController.java` |
| Ice size | `33 05 <size>` | dex5 `h7172/ble/controller/IceSizeController.java` |
| Equipment status / abnormal | `AA 19` body[0] / `AA 17` raw body | `EquipmentStatusController.java`, `AbnormalInfoController.java` per package |

## Per-family verdicts

Verdict key: **implementable** = exact local serializer(s) in evidence and
implemented in the new module; **insufficient_evidence** = no exact local
layout in the extracted packages (power-only remains; cloud is not treated
as a substitute); no family is labelled cloud-only, because every family
here has at least the existing local power frame.

### Fans
- **fan_h7111** (H7111, H7101, H7102) — implementable. Modes gear1/custom2/
  auto3/sleep5/natural6/storm7, pro `0x33`. Evidence: dex5
  `h7111/ble/controller/Mode{,Gear,Auto,Custom,Cur,Shake}Controller.java`,
  `h7111/adjust/Mode.java`, SKU sharing `h7111/pact/Support.java`.
- **fan_h7105** (H7105, H7103, H7107) — implementable. Modes gear1/auto2/
  sleep3/natural4/custom5 (different numbering!), mode pro `0x3A`, shake
  cmd `0x1D` pro `0x33`, common-switch read. Evidence: dex5
  `h7105/ble/controller/H7105{Mode,Shake}Controller.java`,
  `h7105/adjust/{Mode,ShakeBean}.java`, `h7105/pact/Support.java`.
- **fan_h7112** (H7112) — insufficient_evidence beyond power. Mode bean
  exists (gear1/auto2/sleep3/natural4, dex5 `h7112/bean/Mode.java`) but no
  mode controller serializer in dex5 (`h7112/BleSwitchCmdBuilderV1.java` is
  switch-only in the extract). No builder offered.
- **fan_h7106** (H7106) — insufficient_evidence beyond power. Only config/
  UI classes in dex5 (`h7106/config/H7106TempConfigObject.java`); no BLE
  controller package.

### Purifiers
- **purifier_h7121** (H7121) — implementable: gear (no mode byte), child
  lock, filter, indicator, night light. Own constants class. Evidence:
  dex5 `h7121/ble/controller/*.java`, `h7121/BleProtocolConstants.java`.
- **purifier_h7122** (H7122) — implementable: modes gear1/custom2/auto3/
  sleep5 (mode pro `0x33`, custom controller alone sync `0x3A`), air
  quality cmd `0x1C`, child lock, filter, timer group with area suffix.
- **purifier_h7120** (H7120) / **purifier_h7123** (H7123) — implementable:
  modes gear1/auto3/sleep5, pro `0x3A`, 4-byte mode payload
  `[mode, value, 0, 0]`, air-quality state cmd `0x19`.
- **purifier_h7126** (H7126, H7127) — implementable: gear/custom sync
  `0x3A`, current-mode read, state cmd `0x19` (body[5] only in extract).
  H7127 sharing: dex5 `h7126/H7126ApplicationImp.java`.
- **purifier_h7129** (H7129, H7124, H7128, H712C) — implementable: modes
  gear1/auto3/sleep5/turbo7, pro `0x3A`. Gate: dex5 `h7129/pact/Support.java`
  conditions some features on hardware+firmware pairs (H7124 hw 4.01.00/
  fw ≥1.00.22 or hw 4.01.01/fw ≥1.00.02; H7128 hw 1.04.01/fw ≥1.00.24;
  H712C hw 4.01.00/fw ≥1.00.12) — the mode frame itself is shared, but
  feature availability per revision is not established here.

### Heaters
- **heater_h7130** (H7130, H713A) — implementable: gear-only cmd `0x05`,
  constant temp cmd `0x1A` (V1/V3, F-bit), child lock, rotate cmd `0x18`
  (layout in controller, not wrapped), delay off, timer group, not-disturb
  cmd `0x16` (layout in controller, not wrapped), timer-protected read.
  Own constants class. H713A sharing: dex5 `h7130/pact/Support.java`.
- **heater_h7132** (H7132, H7131, H713B) — implementable: modes gear1/auto3/
  fan9 pro `0x3A`, constant temp, common-switch, timer-protected. Auto
  payload gated by SKU+firmware (`h7132/pact/Support.java` `t()`); module
  takes an explicit `variant=` instead of guessing.
- **heater_h7133** (H7133) — implementable: modes gear1/auto3/fan9/sleep5
  (dex18 `base_h71xx/sku_base/protocol/ModeHeater.java`), swing-leaf cmd
  `0x2A` and work-status cmd `0x22` layouts exist in controllers (not
  wrapped), constant-temp controller is read-only in the APK (write
  refused), timer group. Auto variant chosen by SKU list in
  `h7135/pact/Support.java` (H7136/H7137/H7138/H713D/H713E = new layout).
- **heater_h7135** (H7135, H7134, H7136, H7137, H7138, H713C, H713D, H713E)
  — implementable: same modes as H7133, constant temp write, timer group.
  Auto gated by goodsType/protocol (`h7135/pact/Support.java` `F()`:
  goods 153 needs protocol ≥1.2; goods 214/215/222/237/252 always new;
  153/166/174/179 are the other registered goods types). SKU list:
  `h7135/pact/Support.java` fields b–j.

### Humidifiers
- **humidifier_h7140** (H7140, H7146, H714E) — implementable: modes
  gear1/custom2/auto3 pro `0x3A`, gear-position cmd `0x1C`. Sharing:
  dex5 `h7140/Support.java`, `h7140/H7140ApplicationImp.java` (H714E,
  goods 259).
- **humidifier_h7141** (H7141) / **humidifier_h7142** (H7142) —
  implementable: gear/auto-humidity/custom/current, pro `0x33`. H7141 has
  its own constants class (same resolved values for these commands).
- **humidifier_h7143** (H7143) / **humidifier_h7145** (H7145, H7147, H7148)
  — implementable: modes gear1/auto3 pro `0x3A`, common-switch read;
  H7145 adds water-level cmd `0x22` read and power read cmd `0x01`.
  Auto payload inside ModeInfo bean (not separately wrapped).
- **humidifier_h7149** (H7149) — insufficient_evidence except the rhythm
  mode write: only `RhythmModeController` (`3A 05 <mode> <value>`,
  gear1/auto3) and mode beans are in dex5; read/auto serializers are
  outside the extract. Module offers only `build_mode_value_write`.

### Dehumidifiers
- **dehumidifier_h7150** (H7150) — implementable: gear, auto-humidity
  (5-byte form), current, child lock via setting sub=2, pro `0x33`.
  Modes gear1/auto3/dry_clothes8.
- **dehumidifier_h7151** (H7151, H7152, H7153) — implementable: gear sync
  `0x3A`, current read, child lock, device status cmd `0x19`,
  common-switch, timer group. Auto payload is goodsType-gated
  (`ModeAuto.e.a(goodsType, …)`) and is not offered; lock pro depends on a
  `LockControllerV1` constructor flag (`0x33` vs `0x3A`) — module defaults
  to the plain-pro constructor path and documents the flag. Sharing:
  dex5 `h7151/Support.java`.

### Diffusers
- **diffuser_h7160** (H7160) — implementable: gear/auto-humidity/custom/
  current, pro `0x33`, modes gear1/custom2/auto3.
- **diffuser_h7161** (H7161, H7162) — implementable for mode select:
  custom1/atmosphere2 (unique numbering), pro `0x3A`, atmosphere-list and
  uncovering-remind queries. Custom fog/lighting/voice payloads are
  bean-specific (`ModeCustomController` + `CustomFog/CustomLighting/
  CustomVoice` beans) and are not wrapped; H7162 sharing and its
  lighting/voice restrictions: dex5 `h7161/Support.java`,
  `h7161/adjust/component/ModeCustomUI.java`.

### Kettles / ice makers (beyond existing power + temperature)
- **kettle_h7170** (H7170, H7175) — implementable: modes diy1/green_tea2/
  oolong3/coffee4/red_tea5/slider6; keep-warm, delay-start, beep,
  equipment status. Pro split: H7175 sync `0x3A` for mode/keep-warm/delay,
  H7170 plain `0x33`. Mode+temperature write only evidenced for H7175
  (and H7173); H7170's ModeInfo-bean mode write is not approximated.
- **kettle_h7171** (H7171, H717A) — implementable: modes slider1/m1=2/m2=3/
  m3=4/m4=5, keep-warm/beep/sensor-unit plain `0x33`, mode/delay sync
  `0x3A`. H717A sharing: dex5 `h7171/Support.java`.
- **kettle_h7173** (H7173) — implementable: modes diy1/boil2/tea3/coffee4/
  seek5, mode+temperature, keep-warm, delay-start, setting switches, all
  sync `0x3A` writes.
- **ice_maker_h7172** (H7172, H7178, H717D) — implementable additions:
  ice size cmd `0x05`, delay start cmd `0x23` plain `0x33`, base switches
  cmd `0x1F`, equipment status. Power/work-status already existed.
  Sharing: dex5 `h7172/Support.java`.

## Counts

- 57/57 `APPLIANCE_MODELS` have a capability-table row (28 family groups).
- 25 groups implementable (54 models), 3 groups insufficient beyond power
  or rhythm-write-only (H7106, H7112, H7149 — H7149 still gets its rhythm
  write). No group is cloud-only: local power already exists for all.
- New module: ~40 builders/parsers + stateful session; 23 tests passing
  (`python3 -m unittest tests.test_appliance_family_protocol`).

## Uncertainties / not wrapped

- No hardware proof for any frame here; pro-byte split (`0x33` vs `0x3A`)
  and sync-echo replies especially need a real-device check per family
  before entities are exposed.
- Revision gates that the pure module cannot decide: heater auto variant
  (SKU/firmware/goodsType/protocol), H7129 feature gates, H7151 auto
  goodsType, H7151 lock pro flag, H7130 constant-temp V1 vs V3 and
  delay-off V1 (cmd `0x11` vs `0x26`) selection. Callers must supply these
  from device identity (goodsType/protocol/firmware reads) — not modelled
  here, and deliberately not guessed from SKU alone where the APK gates on
  more than SKU.
- Bean payloads not wrapped (layouts exist in evidence, wrapping is
  mechanical follow-up): H7161 custom fog/lighting/voice, H7133 swing-leaf,
  H7130 not-disturb/rotate/thermometer-bind, H7140 gear-position write,
  H7145 water-level parse, dehumidifier device-state/run-state beans,
  kettle DIY-mode name payloads (10-byte `0xFF`-padded), timer multi-reply
  lists, chart/history reads.
- Common-switch body field meanings only parsed where the controller names
  them (h7105/h7132/h7133/h7135); other packages return raw/`None`.
- Abnormal-info (cmd `0x17`) field meanings are package-specific; only the
  query + raw body are offered.
- Encryption: none evidenced in the extracted appliance packages, but
  unextracted dex/revisions could differ; a device that ignores plain
  frames or requires the `…2b12` characteristic would falsify this.
- Evidence was read from the zip in place as text; no extracted copy was
  written under `evidence-extract/` and nothing from the zip was executed.

---

# Section: BLE sensors/buttons + LAN ptReal

# Govee Connect — BLE sensors/buttons + LAN ptReal inventory

Date: 2026-12-12. Scope: missing LOCAL support only. Bluetooth first, then
LAN. Cloud is not counted as a substitute, no transport was invented, no
equivalence was taken from a model name alone, and nothing here is a
hardware claim — every layout below is from code evidence and the new
parsers are offline-tested only.

Evidence handling: the handoff zip
(`govee-ai-handoff-complete.zip`) failed an execution-risk
check, so nothing was extracted to
`evidence-extract/sensors-lan/`, run, installed, or opened in an editor.
Its text (decompiled Java/smali, reference projects) was read in memory
only. APK classes are cited by exact name; the decompiled dexes in the
zip are from Govee Home 7.5.30 (`old-7.5.30-dex`, `targeted/` smali),
while `current-7.7.10` contributed resources only
(`assets/categories.json`, `assets/sku_ic.json`). Reference projects
corroborate, APK is primary.

Delivered (disjoint files only):

- `custom_components/govee_connect/sensor_family_protocol.py` — pure, no HA imports
- `custom_components/govee_connect/lan_ptreal_protocol.py` — pure, no HA imports
- `tests/test_sensor_lan_protocol.py` — 27 tests, exact fixtures + stateful
- this inventory

Update 0.3.1: wiring done — H5107/H5109/H5310 registered in
`PASSIVE_FAMILY_SENSOR_MODELS`, passive coordinator merges family
state, sensor/binary_sensor entities are created as data arrives.
Pool/status/warning/presence-extra frames arrive over GATT/IoT in the
evidence, so those entities appear from ingested exact frames; a live
GATT/IoT transport caller is still needed and not invented.

---

## 1. BLE sensors and buttons

### 1.1 Current coverage (`sensor_protocol.py`, 489 lines)

Passive advertisement parsing, model-gated by BLE name, manufacturer
payload only (H5055 also service-UUID gated):

| Family | Models | Layout |
|---|---|---|
| Climate 6-byte packed | H5072 H5075 H5129 | packed temp/hum [1:4], battery+error [4] |
| Climate 7-byte LE | H5074 | `<hHB` at [1:6] |
| Climate 9-byte LE | H5051 H5052 H5071 | `<hHB` at [1:6] |
| Climate packed | H5100–H5105 H5108 H5110 H5174 H5177 H5179 | packed at [2:5] (H5179: `<hHB` at [4:9]) |
| Probe | H5181–H5185 H5191 H5198 | BE int16 probes/alarms from [8] |
| Environment | H5106 (PM2.5), H5140 (CO2) | packed variants |
| Dual probe | H5112 | packed [2:5], probe byte [7] 0x41/0x82 |
| Six probe | H5055 | service UUID `00005550-…-00805f9b34fb`, rotating pairs |
| Multi | H5178 | packed [3:6], role byte [2] |
| Presence | H5127 | 6-byte `ec00 01/02 01 <occupied> <motion==17>` |
| Encrypted event | H5121 H5122 H5123 H5124 H5125 H5126 H5130 | 24-byte AES-ECB + CRC16, model id in plaintext |

Active-scan models: H5074 H5075 H5129 H5179 H5130. Buttons today:
H5122 (1), H5125 (6), H5126 (2), H5130 (1 + pressure) — matching
`govee-ble-sensors-reference/src/govee_ble/parser.py` `_MODEL_DB`, which
contains no model the integration does not already parse.

### 1.2 APK catalogue vs current (`categories.json`, 7.7.10)

Sensor/controller SKUs in the H50xx–H58xx range, with verdicts.
"Implementable" = exact layout in APK evidence, parser delivered.
"Cloud/gateway-only" = the APK evidence shows the device reporting
through a gateway/IoT path with no local advertisement layout.
"Insufficient" = catalogue/name only, no layout extracted.

| SKU | APK name | Current | Verdict |
|---|---|---|---|
| H5023 | Contact sensor (discontinued) | — | Insufficient: classes exist (`com.govee.h502324`) but no advertisement layout extracted |
| H5024 | Motion sensor (discontinued) | — | Insufficient, same family |
| H5026 | Smart motion sensor (discontinued) | — | Insufficient: `com.govee.h5026` present, layout not extracted |
| H5040/H5041/H5042/H5043/H5044/R5044 | Wi-Fi Smart Gateway / 1s / 2 | — | Gateway, not a sensor; sub-device frames below are its payload |
| H5051/H5052 | Thermo-hygrometer | parsed | — |
| **H5053** | Wireless Thermo-Hygrometer (discontinued) | **missing** | **Implementable — delivered** |
| **H5054** | Water Leak Detector | missing | Cloud/gateway-only in evidence (see 1.4) |
| H5055 | Bluetooth Meat Thermometer (6-probe) | parsed | Not a leak detector |
| **H5058** | Water Leak Detector 2 | missing | Cloud/gateway-only in evidence |
| **H5059** | Water Leak Detector 1s | missing | Cloud/gateway-only in evidence |
| H5071/H5072/H5074/H5075 | Thermo-hygrometer | parsed | — |
| H5100–H5106 | Thermo / air quality | parsed | — |
| **H5107** | Smart Thermo-Hygrometer 3 Lite | **missing** | **Implementable — delivered** (gateway sub-sensors in its advertisement) |
| H5108 | Smart Thermometer R1 | parsed | — |
| **H5109** | Smart Thermometer P1 (pool) | **missing** | **Implementable — delivered** (17-byte frame + scan-record form) |
| H5110 | Thermo-hygrometer | parsed | — |
| **H5111** | Smart Thermometer R1 Lite | **missing** | **Implementable — delivered** |
| H5112/R5112 | Smart Thermometer R1 Pro | H5112 parsed, **R5112 name missing** | **Implementable — delivered** (R5112) |
| H5121–H5127, H5130 | Motion/button/window/vibration/presence/pressure | parsed | Buttons complete; H5127 extras delivered (1.5) |
| H5129 | Outdoor Motion Sensor | parsed **as climate** | **Conflict — see 1.6** |
| H5140 | Smart CO2 Monitor | parsed | — |
| H5151 | Bluetooth WiFi Gateway | — | Gateway; leak/thermo sub-devices report through it |
| H5171 | Portable Thermo-Hygrometer | **missing** | **Implementable — delivered** |
| H5174/H5177/H5178/B5178/H5179 | Thermo-hygrometer | parsed (B5178 name contains 5178) | — |
| H5181–H5185, H5191, H5198 | Meat thermometer | parsed | — |
| H5192/H5194 | Wireless Meat Thermometer 2/4-probe | missing | Insufficient: no class/broadcast parser in evidence (goods types 282/314) |
| H5196/H5199 | Wi-Fi Meat Thermometer | missing | Insufficient, same |
| H5210 | Thermo-Hygrometer mini | missing | Insufficient: catalogue only (goods type 407), no parser class |
| **H5220** | Smart Thermo-Hygrometer 3 Plus | **missing** | **Implementable — delivered** |
| **H5310** | Smart Thermometer P2 (pool) | **missing** | **Implementable — delivered** (17-byte frame + scan-record form) |
| H5610 | Wi-Fi Meat Thermometer | missing | Insufficient: catalogue only |
| **H5830** | Water Leak Detector 1s + cable | missing | Cloud/gateway-only in evidence |
| H5901 | Smart water timer | — | Out of family (controller, gateway) |

### 1.3 Delivered sensor parsers (`sensor_family_protocol.py`)

Call path in the APK for the advertisement parsers:
`WidgetTemHumDataOp` (`com.govee.widget.view.temHumDevice.provider`)
dispatches by SKU to `IThBroadParse` implementations in
`com.govee.widget.view.temHumDevice.ble`, each declaring `supportSku()`.
That list — not model-name similarity — is the equivalence evidence.

| Parser | Models | Gate | Layout (manufacturer payload unless stated) |
|---|---|---|---|
| `parse_new_climate_advertisement` | H5053 | name contains H5053 | `H50ThBroadParseImp`: temp LE int16 hundredths [1:3], humidity LE hundredths [3:5], battery [5]; all-0xFF invalid. APK reads a 7-byte window after the 0x88EC company flag in a 62-byte scan record, so payload length is not stated — ≥6 required, offsets exact |
| `parse_new_climate_advertisement` | H5111 H5171 H5220 | name | `H51ThBroadParseImp`: packed temp/hum [2:5], battery+error [5], length 6 or 8 (same offsets/lengths as the other SKUs in that `supportSku()` list) |
| `parse_r5112_advertisement` | R5112 | name contains R5112 | `H5112ThBroadParseImp` (supportSku H5112, R5112): packed [2:5], battery [5], probe byte [7] 0x41/0x82, humidity probe-1 only |
| `parse_h5107_slot` | H5107 sub | 10-byte frame, type byte 0xF1 | `BcInfo4Th`/`H5107BroadParseImp.a`: [0] sno, [1] 0xF1, [2] online bit7 + battery low7, [3:6] packed temp/hum, [6:10] BE epoch; all-FF/zero epoch ⇒ battery/epoch unknown |
| `parse_h5107_advertisement` | H5107 | name, payload ≥24 | Two slots at payload [4:14] and [14:24] (APK offsets 6/16 in the self-protocol AD value, company id included); header [0:4] uninterpreted |
| `parse_h5107_scan_record` + `extract_self_protocol_payload` | H5107 | raw scan record | `BleUtils.parseScanRecord4SelfProtocols` (first AD len≥6 type 0xFF) then slots at 6/16, ≥27 bytes |
| `parse_h5107_status_frame` | H5107 | 17-byte valid-bytes, [1]=0xF1 | `Info4ThWithCali`: slot fields + signal [12], calibration pair [13:16] (`BleUtils.n0`, returned raw — scale unproven), flags [16] bit0/1 inverted enables, bit7 power-save |
| `parse_pool_subdevice_frame` | H5109 H5310 | 17-byte frame, [1]=1/8 | `ParseUtils4H5109`/`4H5310`, `ThSubCons` type map 1=H5109, 241=H5107, 8=H5310. Shared header sno/type/online/battery/version nibbles/signal/BE epoch. H5109 temp+calibration LE int16 hundredths [11:15], power-save [15], flags [16]. H5310 battery low7, packed LE word [11:15] (temp bits0-10, calibration bits11-21, third bits22-31; /10, −40 offset, 2047/1023 null), flags [15] |
| `parse_pool_scan_record` | H5109 H5310 | ≥62-byte scan record, optional sno | Frame at bytes 31..47 (`H5109BroadParseImp`, `ParseUtils4H5310.b`). No manufacturer-payload mapping is claimed — evidence does not state it |
| `parse_warning_range` | H5107 H5109 | 7-byte frame, sno match | `ParseUtils4H5107`/`4H5109.b`, dispatched in `thnew.ui.op.IotOpManager`: [1] kind (H5107 3=temp, 4=humidity; H5109 0=temp), [2] enabled, [3:5]/[5:7] BE int16 min/max, max>min required. Raw values, scale unproven |
| `parse_h5127_status_frames` | H5127 | 20-byte status frames | `h5127.utils.H5127ParseUtils.parseIotStatus4Detail`: kind at [1], valid bytes [2:19]; state triple, only-identify-human, check distance + judge times, target exclusion, radar sensitivity (BLE SW ≥ 1.00.10 gate) |
| `GatewaySubTracker` | H5107 | — | Stateful merge by sno; older-epoch and epoch-less readings never replace a newer retained reading (caller policy, not a device claim) |

Packed temperature/humidity (`IThBroadParse.parseThValue`,
`BleUtils.parseTemHumBy3Bytes`): 3 bytes big-endian, top bit = negative,
rest = temp_tenths×1000 + humidity_tenths.

**Gateway caller (7.6.21, searched 2026-12-12):** the status/pool/
warning frames above are elicited over BLE **to a gateway**, during
sub-device binding — `com.govee.h5043.ble.controller.Compose4ReadH5107`
(cmd 0x04 `[sno]`; warning cmd 0x08 `[sno,3]`/`[sno,4]`),
`com.govee.h5042.ble.controller.Compose4ReadH5109` (cmd 0x04 `[sno]`;
warning cmd 0x08 `[sno,0]`), `com.govee.h5043.ble.controller.
Compose4ReadH5310` (cmd 0x04 `[sno]`). Envelope: read pro 0xAA,
20-byte zero-padded XOR frame, reply valid bytes at [2:19]. Exact
request builders + reply extraction are implemented in
`sensor_family_protocol.py` and fixture-tested, but **not wired to
transport**: this integration has no H5042/H5043/H5044 gateway entry,
discovery or coordinator; no GATT service/characteristic UUID
literals exist in the h5042/h5043/gwcommon/gateway packages (shared
app BLE manager); binding-flow reads are not proven steady-state
polling; bound-sub-sensor sno enumeration is unavailable. Live
acquisition is refused via the `SOURCE_ONLY_BOUNDARIES` registry.
Settling capture: app reading a sub-sensor through its gateway
outside binding (HCI/proxy), gateway model/firmware, GATT UUIDs,
notification registration, exact request/reply frames.

### 1.4 Leak detectors — cloud/gateway-only in this evidence

H5054, H5058, H5059, H5830 have no BLE advertisement parser in the APK
evidence. What exists: H5054 under `com.govee.gateway` (push message
`gateway.push.H5054Msg`: device/sku/message/warnTime — a cloud push
shape, not a local layout), and H5058/H5059/H5830 under
`com.govee.h5151` (the Bluetooth WiFi Gateway family) as gateway
sub-devices with detail/setting UI. H5055 is a meat thermometer, not a
leak detector. Verdict: **not implementable locally from this
evidence**; a gateway-local protocol would need its own evidence pass
(the H5151/H504x sub-device channel), and cloud push is not a local
substitute. No parser was invented for them.

### 1.5 Buttons and presence

Buttons are complete: the catalogue's Remote Button group is exactly
H5122/H5125/H5126, plus H5130's button bit — all already parsed via the
encrypted-event advertisement, with button counts 1/6/2/1 corroborated
by `govee-ble` `_MODEL_DB`. No other button SKU exists in the catalogue.

H5127 advertisement is already parsed (occupied/motion). The APK gate
is stricter than the current parser: `h5127.pact.BleBroadcast4H5127`
requires scan hex starting `0201050c09`, pact type 1 code 3, and name
prefix `GVH5127`. The current parser gates on name + 6-byte prefix
`ec00 01/02 01`, which the reference parser also accepts (firmware
1.00.13 changed company id 0x8803→0x8843 and prefix byte). Delivered
extras are the status-frame fields behind the advertisement (1.3);
they arrive over GATT/IoT, so wiring them needs a connection path the
passive coordinator does not have — parser only, no transport claim.
7.6.21 Java+smali search (2026-12-12) found zero occurrences of
`H5127ParseUtils`, `parseIotStatus4Detail`, `onlyIdentifyHuman`,
`radarSensitivity`, `checkDistance`, `noHumanJudge` or
`BleBroadcast4H5127`; the status-extra parser rests on earlier APK
evidence and IoT dispatch. Settling capture: app opening H5127
settings/detail over Bluetooth (GATT UUIDs, writes, notifications,
firmware; radar sensitivity gate BLE software ≥ 1.00.10).

### 1.6 Uncertainties and conflicts

- **H5129 conflict**: current code and `govee-ble` parse H5129 as a
  6-byte climate sensor (reference fixture: name `GVH5129_ABCD`, EC88
  payload). The APK catalogue calls H5129 an Outdoor Motion Sensor and
  its code lives in the H5121 motion family
  (`com.govee.h5121.config.h5129`, sensitivity settings, CR123A). No
  motion advertisement layout was extracted, and the climate layout is
  reference-only. **Needs capture, not resolved (0.3.1 re-check):** APK
  7.7.10 catalogue goodsType 206, `h5121/config/h5129/H5129Config`
  "Outdoor Motion Sensor" 2xCR123A, GATT setting commands distance-level
  cmd 0x01 / light-sensor cmd 0x03; no APK temperature/humidity parser
  lists H5129 (`H5072_75ThBroadParseImp.supportSku()` = H5072/H5075
  only); no broadcast parser, model id, or byte layout for motion
  exists in the evidence, and the reference climate fixture reuses the
  H5075 payload byte-for-byte. Code unchanged. Needs a real H5129
  advertisement capture (active + passive; name, manufacturer company
  ids + raw hex, service UUIDs/data, scan-response hex, timestamps)
  across idle, motion-in-dark, motion-in-light with light sensor on/off,
  repeated triggers, plus hardware/firmware versions and gateway
  binding state. 7.6.21 occurrences are only `Constant4L5`,
  `DgwRouterRuler` (`/h5121/h5129/…` detail route) and
  `ThDbgwLinkageSupport` trigger list — no climate parser and no
  motion advertisement layout. Climate entities are now renamed
  "(unverified)" and placed in the diagnostic category; readings may
  still be wrong. Do not present H5129 as a proven climate or motion
  sensor.
- H5053 payload length and H5111/H5171/H5220 payload lengths are not
  stated by the widget parsers (scan-record windows); offsets are exact.
- H5109/H5310 manufacturer-payload mapping is unproven; only the
  17-byte frame and the scan-record window are delivered.
- Calibration/warning raw values: scales unproven, returned raw.
- H5310 packed third value: meaning unproven, returned as
  `packed_third_raw`.
- `getSignedIntV2`/`getUnsignedInt` byte order is inferred from call
  sites (BE for warning ranges and u16 fields, LE for H5109
  temperature) consistent with `BleUtils` definitions in evidence;
  `com.govee.base2home.pact.BleUtil` itself was not in the decompiled
  set.

---

## 2. LAN ptReal

### 2.1 Current coverage

- Transport: UDP JSON envelope, scan 4001 / replies 4002 / commands 4003,
  multicast `239.255.255.250` (docs/GOVEE_LAN.md).
- Segments: `lan_protocol.GoveeBLE.build_segment_packets` — legacy
  15-bit mask frame `33 05 15 01 R G B 00*5 maskLE`, grouped by colour,
  sent as one `PtRealMessage(..., do_checksum=False)` datagram.
- Scenes: `lan_govee_helper.GoveeHelper.build_ptreal_cmds` — 0xA3
  parameter frames + `33 05 04` activation, from the cached scene
  library; parameter-less scenes are kept (activation only). The
  library is **cache-only by default**: startup/local control never
  download; the explicit one-shot "Download/refresh scene library
  now" LAN option downloads once (internet) and caches atomically.
  No cache or a corrupt cache = basic control works, scenes
  unavailable, no crash/hang; cached scenes work offline; a failed
  or malformed refresh leaves the previous cache untouched.
- Music: `supports_music_modes` is False on LAN; no music frame builder.
- No ptReal parser, no status-reply (`pt`) parser, no hex input form.
- Capabilities come from govee-local-api (272 models in
  SUPPORTED_DEVICES; segment counts 2–15, 73 models with segments,
  16 with no firmware scenes).

### 2.2 Evidence

- govee-local-api `message.py`: `PtRealMessage` (base64 command list,
  optional XOR checksum append), `HexMessage` (hex string → bytes →
  base64, **no checksum**), `SegmentColorMessages`, `SceneMessages`,
  `SceneCodeMessage` (parameter frames + activation; empty param =
  single activation frame), `StatusResponse` (`data.pt` base64).
- govee-local-api `light_capabilities.py`: `SEGMENT_CODES` 15-bit mask,
  `SCENE_CODES` firmware scenes, per-model scenes from
  `model_scenes.json` (firmware scenes only, single-byte codes).
- APK: every `CmdPtReal` variant (e.g.
  `com.govee.base2light.iot.common.CmdPtReal`,
  `com.govee.bulblightv3.iot.CmdPtReal`,
  `com.govee.base2newth.gwsub.CmdPtReal`) base64-encodes 20-byte frames
  into `{"cmd":"ptReal","command":[...]}` for the IoT path; hex appears
  only in log lines (`bytesToHexString`). **No raw-hex wire variant
  exists in this evidence** — the "base64 on some models, raw hex on
  others" note in APK-SOURCES.md is not corroborated by the APK or
  govee-local-api; hex is an input form only.
- Music frame: docs/GOVEE_BLE.md `33 05 13 <mode> <sensitivity>`
  (Energic 5, Rhythm 3, Spectrum 4, Rolling 6 on covered models) and
  the legacy selector tail (style, has-colour, RGB) in the
  integration's generated-protocol adapter. govee-local-api exposes no
  music call, so per-model LAN acceptance is unproven.

### 2.3 Delivered (`lan_ptreal_protocol.py`)

| Function | Layout / behaviour |
|---|---|
| `seal_frame`, `xor_checksum`, `frame_checksum_valid` | 19-byte payload + XOR checksum = 20-byte frame |
| `encode_commands` / `decode_commands` | Base64 command list, strict decode |
| `encode_hex_command` | HexMessage semantics: hex → bytes → base64, no checksum appended |
| `build_ptreal_envelope` / `parse_ptreal_envelope` | Full `{"msg":{"cmd":"ptReal","data":{"command":[…]}}}` datagram |
| `segment_mask_frame`, `build_segment_frames`, `parse_segment_frame` | `33 05 15 01 R G B 00*5 mask_lo mask_hi 00*5 xor`; grouped by colour; mask ≤15 segments (covers every SUPPORTED_DEVICES model; no wider LAN layout proven) |
| `scene_frame`, `parse_scene_frame` | `33 05 04 code_lo code_hi 00*14 xor` — firmware scenes, incl. parameter-less library scenes (kept by the helper) |
| `scene_code_frames` | 0xA3 parameter frames (`a3 00 01 <count> 02 …`, last index 0xFF) + activation; empty param = single frame. Matches the govee2mqtt Forest vector in govee-local-api tests byte-for-byte |
| `SceneParamReassembler` | Stateful inverse: feed frames in wire order, returns `(scene_code, param)` on activation; trailing-zero padding ambiguity documented |
| `music_frame`, `parse_music_frame` | `33 05 13 mode sensitivity [style flag R G B]`; caller must gate per model (LAN acceptance unproven) |
| `classify_frame` | segment / scene / scene_param / music / power / brightness / color / unknown, checksum-checked |
| `parse_status_reply` | `status` reply `data.pt` base64 → frame |

### 2.4 Verdicts and uncertainties

- Segment, firmware scene, library scene, envelope, hex-input, and
  status-reply layouts: **implementable, delivered, fixture-tested**.
- Music over LAN: frame layout exact, **model acceptance insufficient**
  in evidence — builder delivered with that gate stated, not wired.
- Raw-hex wire variant: **not present** in APK or govee-local-api
  evidence; not implemented as a wire form.
- Segment counts above 15 over LAN: no layout in evidence; the 15-bit
  mask is the proven ceiling.
- DIY/graffiti ptReal payloads (APK `CmdPtReal.getDiyCmdPt*` etc.) are
  effect-compiler territory owned by other workstreams; not duplicated
  here.

---

## 3. Counts

- Sensor models newly parseable: H5053, H5111, H5171, H5220, R5112
  (advertisements); H5107 (advertisement slots + status + warnings);
  H5109, H5310 (frames/scan record + H5109 warnings); H5127 status
  extras. 9 model families, 13 parser entry points + 1 stateful tracker.
- Sensor verdicts: implementable 9 families delivered; cloud/gateway-only
  4 leak models; insufficient H5023/H5024/H5026, H5192/H5194/H5196/
  H5199/H5610, H5210; 1 conflict (H5129).
- LAN: 6 frame families delivered (segment, firmware scene, library
  scene + reassembly, music, envelope/hex, status reply).
- Tests: 27 new, all passing; existing `test_review_fixes.py` untouched.
- Nothing pushed, no other files edited, no hardware tested.

---

# Section: BLE lights + remaining families

# Govee Connect — inventory of remaining families + BLE light gaps

Date: 2026-12-12. Scope: inventory only, plus
`light_family_protocol.py` / `tests/test_light_family_protocol.py`.
Nothing here is a hardware claim: per `docs/SUPPORT.md`, nothing in the
matrix is hardware-proven by this project yet. Cloud is never treated as
a substitute for local; cloud-only rows are labelled unsupported locally.
No equivalence is inferred from a model name alone.

## Evidence used, and one blocker

Read: `custom_components/govee_connect/const.py` (catalogue),
`protocol_core.py`, `legacy_family_protocol.py`, `lan_capabilities.py`,
`appliance_protocol.py`, `sensor_protocol.py`, `cloud_api.py`,
`docs/BLE_EVIDENCE.md`, `docs/SUPPORT.md`, `docs/GOVEE_BLE.md`,
`docs/GOVEE_LAN.md`, `WORLD-RESEARCH.md`.

**Blocker:** the evidence zip
(`govee-ai-handoff-complete.zip`) failed an execution-risk
check in this run, so it was **not extracted or unpacked** and
`localSkuComponentConfigs.json` / decompiled serializers inside it were
not read. `evidence-extract/lights-inventory/` was created but left
empty. Verdicts below therefore rest only on the readable tree above;
any gap whose exact APK layout might exist only inside that zip is
`insufficient_evidence` here until a human approves processing it.
Even when read, presence in `localSkuComponentConfigs.json` is
app-local SKU configuration, **not wire proof** (`docs/BLE_EVIDENCE.md`
rule 4: it does not show a SKU accepts another SKU's packet grammar).

## Headline counts

21 family rows (feature-gap rows overlap model rows; not additive):

| Verdict | Families |
|---|---|
| implementable_local (already implemented in tree) | 10 |
| cloud_only_unsupported_locally | 2 |
| insufficient_evidence | 9 |

BLE light catalogue in `const.py`: **437 profiles** = 23 richer explicit
+ 11 basic explicit + 401 legacy-generic (63 portable-list + 338
Homebridge-default) + H3001 + H615B. (The "~535 H-models" figure spans
lights + 38 passive BLE sensors + 57 appliance models, with overlaps.)
Passive BLE sensors: 38 models (18 climate, 7 probe, 2 environment,
1 dual-probe, 1 six-probe, 1 multi, 1 presence, 7 encrypted-event).
Appliances: 54 simple-power + 3 ice-maker models (kettles overlap).

**Implemented gaps in this change: none — deliberately.** No remaining
BLE light gap had an exact, per-model wire layout in the readable
evidence that is not already implemented. `light_family_protocol.py`
is therefore a pure verdict table + guard (`require_implementable`
raises rather than letting invented frames be sent), with exact-fixture
and stateful tests.

## Per-family inventory

| Family | Models | Current implementation | APK / other evidence | Verdict |
|---|---:|---|---|---|
| BLE rich explicit lights | 23 | Explicit command/status/effect/music grammars in `const.py` + generated parsers via `protocol_core.py` (H600A, H601C, H6046, H6072, H6076, H6097, H6099, H6102, H6125, H617A/C/E/F, H6179, H618C, H6199, H66A0, H7020, H7025, H1A42, H61F5, H60A1, H60A6…) | H613E-style serializer evidence for some; H6076/H1A42/H61F5 experimental per BLE_EVIDENCE; siblings experimental | implementable_local (already) |
| BLE basic explicit lights | 11 | Power/brightness/static only (H6005, H6008, H6052, H6053, H6058, H613A/B/D/E, H6172, H618F); transforms in `legacy_family_protocol.py` | H613E verified (APK `SubModeColor4Bk` + hardware); others basic-family port | implementable_local (basic only) |
| BLE legacy-generic RGB | 401 | Legacy `33 05 02 RR GG BB`, raw 0–255 brightness; power/RGB/brightness only, no readback/CT/scene/segment claim | Portable + Homebridge catalogues; localSku presence is not wire proof | implementable_local (basic only) |
| BLE encrypted H3001 | 1 | `encryption_required_version=2`, FF/00 mask-tail transform, encryption session in coordinator | Named encrypted exception in `const.py`; already dedicated | implementable_local (already) |
| BLE alt-characteristic H615B | 1 | Alternate write characteristic in profile, generic transform | Named exception; already dedicated | implementable_local (already) |
| BLE zone-frame H1250/H601F | 2 | **Not in catalogue** | Named in `const.py` comment as needing dedicated work; no layout in readable tree | insufficient_evidence |
| BLE scene/music/segment for generic 401 | 401 (overlap) | Not exposed; profiles restrict to power/brightness/static | Sources explicitly do not establish shared scene/music/segment/CT/status semantics | insufficient_evidence |
| BLE native-CT sentinel (generic) | ? | Kelvin→RGB approximation only | `GOVEE_BLE.md` §8 secondary sketch; byte index ambiguous (text vs frame), no per-model proof | insufficient_evidence |
| LAN whole-light | registry-sized | Official LAN JSON (scan/devStatus/turn/brightness/colorwc) via `govee-local-api>=3.1.0`; unknown SKU added on/off only | Official WLAN guide; 272 HA-core models counted in research; revision matters (H6008/H600D same-SKU divergence) | implementable_local |
| LAN ptReal segments/scenes | per-model | Segment paint + scene ptReal in `lan_coordinator.py`, optimistic state (no LAN segment readback) | Undocumented; acceptance model/firmware-specific; H60A6 ignores LAN ptReal, needs encrypted BLE for zones/scenes | implementable_local (per-model gated only) |
| LAN razer/raw DreamView channel | ? | Not implemented | Research: sometimes works where ptReal doesn't (H6840 partial); no exact per-model gate in tree | insufficient_evidence |
| TV / DreamView (BLE) | 4 | H6097/H6099/H66A0/H6199 video modes, DreamView group ops/reads, camera-health read domain (colour-sensing camera, not a camera entity) | Grammars in tree; H6199 revision/pact gating present | implementable_local (already) |
| Water timer H5901 (+H5044 gateway) | 2 | No profile, no frames; cloud capability mapping would only surface what API reports | Sold now; BLE-direct claim only; cloud capability unproven — needs real account dump; valve fail-safe complaints noted in research | insufficient_evidence |
| Leak detectors / hubs | ? | No local path; no leak entity promised | H5054 leak state does not reach Developer API (community-proven); older 433 MHz family sniffable via rtl_433 claim, encoding/gateway path unsolved | insufficient_evidence (not even cloud-proven) |
| Cameras | 0 found | No camera platform; TV colour cameras are sensing inputs only | No proven Govee security/IP camera, RTSP or ONVIF found in research | insufficient_evidence |
| Matter-only models | hundreds of records (research claim: 269 CSA records) | Not re-implemented; SUPPORT.md routes basic control to HA Matter, extras via LAN/cloud | Certification ≠ HA behaviour; same SKU differs by hw/fw revision; detect actual presence, never infer by SKU | insufficient_evidence (in this integration; use HA Matter) |
| Gateway / Wi-Fi sensors | ? | BLE passive sensors local (38 models); gateway/Wi-Fi values only via cloud capability entities where reported | Developer API sensor properties patchy/slow; pool H5109 cloud claim only | cloud_only_unsupported_locally |
| Ice makers (cloud aspects) | 3 | BLE power query/write + work-status (`AA 19`) in `appliance_protocol.py` for H7172/H7178/H717D; fuller features only if cloud reports them | APK `com.govee.h7172` reconstruction; H717D Matter on/off certified, HA unproven; cloud capability dump still needed | implementable_local (power/status; rest cloud) |
| Kettles (cloud aspects) | 3 (+H717A/H7173 power-only) | BLE power + temperature read (`AA 10`, signed BE ÷100) for H7170/H7171/H7175 | APK `RealTimeTemController` shared by the three modules; modes/presets not local-proven | implementable_local (power/temp; rest cloud) |
| Appliance modes beyond power | 54 | Shared `33 01 <0\|1>` SwitchController power only; modes/sensors/interlocks deliberately excluded | APK modules instantiate shared controller; device-specific controllers not ported | cloud_only_unsupported_locally |
| Plugs / BLE energy | ? | No plug profile or frame in tree | Community reports: H5080/82/83 on/off, H5086 energy; Matter H5085; pairing can steal app control | insufficient_evidence (in this tree) |

## BLE light gaps, specifically

Already covered, so **not** re-implemented: encrypted H3001,
alternate-characteristic H615B, H613E 0x0D RGB/Kelvin, legacy 0x0D
raw/percent brightness, extended-RGB H6053, generic 02/RGB, and the
rich grammars' scene/music/segment variants (H617A family, H6072,
H6076, H6102, H6125 revision-gated, H6179, H6199, H7020/H7025, …).

Remaining, with the exact evidence needed to promote each:

1. **H1250/H601F zone frames** — need the SKU-specific APK
   controller/serializer layout + exact fixture (and response fixture
   if state is exposed). Do not reuse the generic 02/RGB frame.
2. **Scene/music/segment/CT/status for the 401 generic models** — need
   per-family (not per-name) serializer evidence; a
   `localSkuComponentConfigs.json` entry alone does not promote.
3. **Native-CT sentinel** — need an unambiguous byte layout from a
   serializer, plus which models accept it; the current doc sketch
   disagrees with itself on the sentinel index.
4. **Revision-gated variants generally** (cf. H6125/H6072/H6199 pact
   handling already in `const.py`) — gate on read fw/hw/pact identity,
   defaulting to power-only when identity is unresolved, as H6125 does.

## Uncertainties

- Zip evidence unread (blocker above): localSku contents, 7.7.10
  serializer layouts, and any H1250/H601F/plug/water-timer layout inside
  it are unverified in this run.
- Catalogue counts are profile counts, not proof: 401 generic profiles
  rest on upstream catalogue equivalence, labelled SUPPORTED in code
  but not hardware-proven here; BLE_EVIDENCE calls siblings experimental.
- LAN registry size lives in the external `govee-local-api` package,
  not this tree, so no exact LAN model count is stated.
- Matter, leak, water-timer and ice-maker cloud behaviour all need a
  real device/account capability dump before any stronger verdict.
