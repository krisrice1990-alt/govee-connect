# Queue-A report — 91650c5 remaining evidenced local work

Baseline: `91650c5-fix` tree, 1,333 tests. Result: **1,347 tests, all
passing** (`python3 -m unittest discover -s tests`, 14 new tests in
`tests/test_queuea_91650c5.py`). No push/install/live HA/valve work.
`apk_traced_controllers.py` was not edited (N3 batch owns DiyConfig);
it is only imported read-only for its traced serializers/envelope.

## Implemented runtime paths

### Device-resident music (17 effects, 5 SKUs)
New `device_music_protocol.py` registry from the APK 7.6.21 supplement
concrete `AbsNewMusicEffect` classes whose class/package names name
their SKU, with exact `getMusicCode()` and `makeDefParams()` defaults
(not serializer defaults — e.g. H6057 YueDong/PinPu/GuangBo/
PuGongYing `dreamEffect=1`, CaiHui `0`, sub-effect soft, direction
up; H610B DangYang direction 0/centre (3,8)/shape 0):

- H6057: yuedong 51, jiezou 56, nengliang 57, pinpu 84, caihui 85,
  guangbo 99, pugongying 100
- H6078: yuedong 72, pinpu 84, caihui 85, jiaoti 98, liusha 105
- H7033: tanqiu 91, jianshan 92 (other H7033 code-list classes not
  supplied — blocked, see below)
- H7037: shanshuo −113, chuansuo −114
- H610B: dangyang 58

Runtime: explicit EXPERIMENTAL profiles (left the catalogue row;
counts move evidenced-wired 218→223, catalogue-basic 374→369,
explicit light 93→98; coverage docs/builder snapshot regenerated),
packet gate admits only the profile's declared codes, coordinator
`async_set_device_music_effect` uploads the exact
`MultipleController4Music` A3/65 two-comm-byte frames with the shared
upload-ACK machinery required (ACK = reply `value[3]==0`,
`AbsMultipleControllerV2.j`), profile revalidated per frame, state
set only after ACK. Select entity `GoveeDeviceMusicEffectSelect`.
Honest boundary: no selector/sensitivity frame (sensitivity is not
in the wire payload) and no music readback are evidenced, so current
option is last ACKed upload, unknown at start. Phone audio excluded.

### Native light settings
`LightSwitchH6057Controller` (only native-setting controller in the
supplied sources naming its SKU) wired as H6057 `light_switch`
boolean: write `33 30 <0|1>`, query `AA 30`, fresh-readback verified
through the existing boolean-control path + notification handler;
gate admits the exact frames only on H6057. What physical sub-light
it drives is not stated in the trace, so no richer name is invented.

### R2A80/R2A81 uneven group brightness
Exact groups (0,1,2)/(3,4,5,6)/(7,8,9)/(10,11,12,13) now consumed:
`async_set_segment_brightness_group` writes exactly the group's mask;
`segment_brightness_group_levels` reports a uniform level or None.
Per-segment writes are not silently expanded (device coupling is not
evidenced, only the grouping). Also fixed: write-only profiles
(segment status not claimed, e.g. R2A80/81 gradual-readback-only)
previously raised "failed to confirm" after a successful segment
brightness/paint write because the refresh cannot run; they now mark
state optimistic/unconfirmed and succeed, like the ceiling path.
Scenes/music/wider status for R2A80/81 remain unclaimed (no catalogue
or caller evidence in supplied sources).

### R16D0 walk/tint status
Status walker now retains unknown TLVs and trailing bytes verbatim
(`unknown_tlvs`, `trailing`) instead of dropping them; coordinator
retains `r16d0_mode_raw`/`r16d0_unknown_tlvs` and diagnostics expose
both. No colour/Kelvin is invented from the `gradual_14` mode TLV —
its layout is still the single missing artifact (below).

## Blocked, single-artifact each
- **H1162** onboard sync/group/member/music/standby/battery: no
  caller/serializer/session in supplied sources. Artifact: BLE
  capture of the app pairing/controlling H1162, or the APK caller
  trace (existing `blocked_routes` record retained).
- **H705A music runtime** (CuiCan 49/LiuYing 81 registered
  frames-only): speculative-grammar ACK reads status at byte 2,
  contradicting the V2 music ACK at byte 3. Artifact: H705A A3/41
  ACK layout evidence (capture or caller trace).
- **Other native settings** (delay-close, auto-time, energy-saving,
  light-indicator, without-interrupt, worry-free, volume, logo,
  main-switch, sync-time, sleep, wake, on/off-memory 65/66,
  prompt-tone, guide-light): serializers traced, no per-SKU caller.
  Recorded in `native_light_settings.BLOCKED_NATIVE_SETTINGS`.
  Artifact per setting: caller/selection trace naming the SKU(s), or
  a BLE capture toggling it on a named SKU.
- **Richer DIY per-SKU selection**: envelopes/payloads exist, but
  per-SKU controller/command selection caller (and DiyConfig, owned
  by N3) is not in Queue-A evidence. Artifact: DiyTemplate/
  DiyStudio/DiySendData producer trace naming SKU→controller/command.
- **Music selector/sensitivity/readback** for the 5 wired SKUs, and
  unsupplied dispatch classes (e.g. H7033 codes 89/72/90/93/52):
  artifact: `EventSetMultiMusicEffect` handler / catalogue mapping,
  resp. each class's `toBytes` source.
- **R16D0 mode/tint layout**: artifact: AC status capture from a real
  R16D0 (pact 2,1) showing walk/tint TLVs beyond color_group/gradual.
- **R2A80/81 scenes/music/status**: artifact: exact scene catalogue /
  music caller / status grammar for goods327 pact_h6099.

## Counts
Evidenced-wired 218→223, catalogue-basic 374→369, explicit light
profiles 93→98 (EXPERIMENTAL 55→60), known universe unchanged 607.
`CATALOGUE_BASIC_374` blocked-record key kept for merge stability;
its text now says 369.
