# Batch 3 investigation implementation — richer-light upload callers; H1250/H1880 effect codecs/zones

Date: 2026-12-13. Local only in this tree. No push, install, live
Home Assistant, or Drive action. Base stated 1145/1145; final full
suite **1159/1159 OK** (`python3 -m unittest discover -s tests`,
16.8 s), including 14 new tests in
`tests/test_batch3_investigation_v068.py`.

Evidence: uncle investigation READ-FIRST + Results MD (relevant
sections read in full) and extracted packet
`~/workspace/govee-review/investigation-evidence/`.
`SHA256SUMS.json` verified in this session: **2937 ok, 0 bad,
0 missing**; `protocol_reference.py`
`3033e34ae7681198ea5c148b7c5db3286224dff80545c39a3171ef39f6c23c17`,
`test_protocol_reference.py`
`0720deee391e1ab1de703e97518020e8d16fc95a0a46e8e8244aec83f32c3ea1`.
Reference tests were read as text; production code is original
Python implementing protocol facts, not copied proprietary Java.
Everything below is EXPERIMENTAL / not hardware-verified (project
hardware proof remains H613E); an APK caller is not hardware proof.

## Implemented

### Richer-light upload callers — `richer_light_upload_protocol.py` (new)

- A3 multi-frame packetizer exact to
  `MultipleControllerCommV1.makeSendBytesV1` (start frame
  `A3 00 01 count command` + 14 payload bytes, 17-byte chunks,
  always an 0xFF terminal frame, XOR per frame), with sequence
  reassembly/validation and frame-count overflow refusal.
  Boundary lengths 0/1/14/15/31/32/48/49 exact-tested.
- **H1771** (goods/effect 957): typed sub-effects (Common 1–5,
  SpeedColor 6/13/14, Streamer 7, BgColor 8, DuiJi 10, Breathe 11,
  ColorTem 15; kinds 9/12 refused), derived main record exactly as
  the APK `k()` derives it, `toBytes()` upload (no 0x50) via
  MultiController command **0x58**, supplied selector preserved
  exactly or default DIY selector `33 05 0A FE00`. Stored/scene
  `0x50 + toBytes()` parse → same upload caller. Empty colours
  refused (APK default colour list not in packet — not invented).
- **H1AB2** (goods 388 → H1AB1-named parser per app dispatch;
  effect 948): Pile type-34 codec `[34 speed direction flag count
  RGB…]`, 1–8 colours, command 0x58 + supplied/default 0xFE
  selector; stored `0x50` form parse → upload. Unknown types and
  non-0/1 flag refused. Sibling goods (387/389/403/404) not wired.
- **H705A** (goods 125): Share0x00 body
  `[b c speed rgbByteLen RGB… (dirByteLen pairs…)]`, stored form
  with 0x00 share byte, direction pairs only with `b=0xFF`, speed
  0–100, 1–8 colours. Caller branch preserved:
  `configured_version` must be stated explicitly (goods 125 has no
  entry in the evidenced version map — unknown version refused);
  version 1 = V0Old (0xFE prefix, 120 ms delay), otherwise V0.
  Command 0x04 (protocol code). No default selector (caller adds
  none); supplied selector preserved. Caveat: DiyControllerNoEvent
  V0/V0Old classes are not in the packet, so packetization is the
  evidenced A3 form with command = protocol code — labelled
  experimental in-module.
- **H607C** (goods 209/376): `DiyGraffitiV2.g()` painted body
  (sub-effect, speed, base brightness/RGB, groups of
  count/RGB/IC indices), DIY code nonzero, explicit IC count
  (≤174 = pole 144 + base 30), indices in-range and not painted
  twice, command 0x03 + selector `33 05 0A + diyCodeLE16`.
  Caveat: MultiDiyGraffitiControllerV2/MultipleBleBytes not in
  packet; command 0x03 is the painted-DIY type this body layout
  matches in-tree — labelled experimental in-module.
- **Music selectors** (H1771 modes 4/174/52/72/81/73; H1AB2 plain
  modes plus mode-3 and mode-4/5/6 extended forms with fixed
  colour) built only when the caller states
  `companion_state="already_uploaded"`. Music **companion upload
  is refused**: MultipleController4Music and most companion body
  codecs are absent from the packet and the uncle report does not
  validate music uploads. H705A/H607C music refused.
- Wiring: profiles H1771/H1AB2/H705A/H607C gain `effect_upload`
  (H1771/H1AB2 also `music`), `effect_grammar=<SKU>`,
  `diy_upload_transport="a3"`, and updated qualification text
  (still speculative-grammar + batch-3 APK caller, not
  hardware-verified, companion/param-scene/DreamView/installation
  routes refused). Packet gate
  (`generated_protocol_adapter._require_speculative_packet`) admits
  A3 frames only for the grammar's evidenced command and evidenced
  music selectors; `parse_command_result` parses evidenced music
  selectors. Param-scene catalogue bodies (types 2/5/6) stay
  gated by `scene_codes` — they are generic scene bodies, not the
  recovered stored DIY formats, so no scene companion upload was
  invented. No music entity is created (`music_modes` stays
  empty); no ACK semantics claimed for NoEvent uploads.

### H1250/H1880 effect codecs/zones — `h1250_h1880_effect_protocol.py` (new)

- **H1880** (goods 402): `50 bodyLenLE16 layerCount
  [layerLen layer]…`; layer `[field0 field_u16leLE16 field3 field4
  action body]` with neutral field names (APK default for
  field_u16le is an unresolved constant, so it is required, never
  invented); actions 1 JianBian, 2 HuXi, 3 LiuDong, 4 CanLan;
  KmpCommonColor type 0 (RGB) / type 1 (RGB+extra), CanLan first
  list may be empty. Speed/recolour helpers. Strict parse
  (lengths, unknown action, trailing bytes refused).
- **H1250** (goods 370): `50 bodyLenLE16 baseRGB field6 mainCount
  [len record]… subCount [len record]…` — main-zone kinds 1–10
  (MianZhuangLiuDong, XianXingLiuDong with point-count/flag rules,
  ShouSuoKuoSan, XuanZhuan, SuiJiHuXi, SuiJiLiuDong,
  SuiJiJianBian selector 1–4, DanRuDanChu, HuXi, ShanShuo) and
  sub-zone kinds 1–6, each `[kind speed header… count RGB…]`;
  at least one main record required. Speed/recolour helpers.
  Graffiti envelope `50 lenLE16 32 body` validated with opaque
  body (parent body codec not in packet — never constructed).
- **Zone transport refused, explicitly**: `build_zone_transport_frames`
  parses then raises — no caller/session/selector/ACK wrapper for
  the 0x50 payload was recovered; raw payload is never sent to
  UDP/BLE and H1232/H1252 zone frames are not inherited.
  Whole-light LAN for both SKUs unchanged.
- `blocked_routes` H1250/H1880 entries updated (not removed):
  evidenced now records the implemented codec; missing serializer
  is now the transport wrapper/selector/ACK. Stale
  `community_family_protocol` refusal text updated likewise;
  verdicts remain insufficient-evidence/blocked for local zones.
- Coverage snapshot regenerated with the in-tree builder
  (665 rows, buckets unchanged) after the profile-operation change.

## Blocked / refused (single named missing artifact each)

- Music companion upload (all four): MultipleController4Music
  class + companion body codecs.
- H705A revolve/mix/graffiti codecs: TempParseRevolve parent
  (ParamsV2) codec not recovered; only Share0x00 wired.
- H607C common-effect upload and zone wrapper: ProConfig4H6069.m
  action byte, ColorArray codec, DiyM.EffectCode.g2[0] value.
- H1771 zone-enable opcode upgrade: BleProtocol.w constant absent
  (existing speculative 0x36 stays speculative, gate-refused).
- H1250 graffiti body: KmpBaseParamsCommon codec.
- H1250/H1880 local zone transport/session/ACK/physical zone
  mapping: APK transport caller trace or app session capture.
- Param-scene companion bodies for the four richer lights:
  recovered caller for generic scene param upload.

## Files changed (this tree only)

New: `custom_components/govee_connect/richer_light_upload_protocol.py`,
`custom_components/govee_connect/h1250_h1880_effect_protocol.py`,
`tests/test_batch3_investigation_v068.py`, this report.
Edited: `custom_components/govee_connect/const.py` (4 profiles +
qualification), `generated_protocol_adapter.py` (gate + music
parse), `blocked_routes.py` (H1250/H1880 records),
`community_family_protocol.py` (refusal text),
`docs/coverage-v0.6.8/Govee-v0.6.8-Device-Coverage.csv` +
`Govee-v0.6.8-Device-by-Device-Coverage.md` (builder-regenerated).
Tests updated for the intentional behaviour change:
`tests/test_grammar_port_batch1.py`,
`tests/test_batchc_b8061b6.py`,
`tests/test_blocked_routes_batchb_v068.py`,
`tests/test_blocked_routes_workerc_v068.py`.

## Tests

- New: 14 tests, exact frames/payloads, all H1771 sub-kinds,
  H1250 main kinds 1–10 + sub kinds 1–6, H1880 actions 1–4,
  caller-condition refusals, gate admission/refusal.
- Full suite: **1159 ran, OK** (base 1145 + 14 new).
