# N2 fix — false missing-source blockers (f175b9e review)

Local only. No push, install, live HA, or device operation.
Evidence ZIP SHA-256 verified:
`440be2fb8b92da705eb61c2db65c525c71babb554278d2a1ab088bbc7e7fb91d`,
unzipped to `/tmp/f175b9e-evidence-n2` (669 files; supplement =
31 Java files under `review-output/apk-supplement/`).
Baseline in this copy before editing: **1307 ran, OK**
(`PYTHONPATH=. python3 -m unittest discover -s tests`).
After: **1315 ran, OK** (+8 tests, 0 skipped).

## Done

1. **DiyControllerNoEventV1 / MultiDiyGraffitiController** — command
   is **03** (readable `getCommandType()` in traces). Route table
   corrected; `build_diy_upload_frames("DiyControllerNoEventV1", …)`
   now emits the A3 envelope instead of refusing. Golden frames pinned.
2. **DiyProtocol.toBytes** — ported exactly
   (`diy_protocol_bytes`/`parse_diy_protocol_bytes`), including the
   reserved trailing zero mix-length slot when no mix pairs.
   Legacy V0Old form (`AbsMultipleController4Diy(DiyProtocol)`,
   diy-code prefix) ported as `diy_protocol_legacy_bytes`.
3. **DiyConfig (classes11)** — `Companion.b` selection ported
   (`build_diy_protocol_upload_frames`: v1 → A1 cmd 2 + diy-code
   payload, else A3 cmd 4 + toBytes; no FE/120 ms — those are the
   Share0x00/AdvancedMix overloads). `Config.a` goods/model version
   maps ported (`diy_config_version`, `DIY_CONFIG_GOODS_RULES`,
   `DIY_CONFIG_MODEL_RULES`), including HashMap overwrite semantics
   (goods 6 second put wins; H614A/B/E Telink re-put wins).
   Predicate inputs (F()/E(), OtaType, NewRgb2TLUtil) must be stated
   explicitly — never guessed. Six `AbsGroupFactor` goods keys whose
   values were not supplied are named in
   `DIY_CONFIG_UNRESOLVED_GOODS_KEYS`; a default-0 result for an
   unlisted goods type is provisional.
4. **MultipleDiyV3 / MultipleDiyInScenes (V7)** — both classes exist
   in the supplement. `build_diy_v7_frames(payload, command)`:
   command 91/92 → MultipleDiyV3Controller branch, else
   MultipleDiyInScenesController; both A3 `makeSendBytesV1`.
   Ack byte differs and is pinned (`diy_v7_ack_index`: 3 for 91/92,
   2 otherwise). InScenes constructor forms ported
   (`build_multiple_diy_in_scenes_frames`: graffiti=3, graffiti_v3=9,
   diy_protocol=4, raw=9). V2/V3_2/V4 template subclasses traced
   (`DIY_TEMPLATE_CONTROLLERS`: cmd 2 / cmd 10 with first payload
   byte stripped / cmd 1) with `build_diy_template_frames`.
5. **Music subclasses** — `AbsNewMusicEffect.toBytes` is abstract,
   but 19 concrete subclasses were supplied and are ported:
   only-colours family (H6078 ×5, H705A ×2, H7033 ×2, H7037 ×2),
   H6057 family ×7 (`[count,RGB,sub,dream,direction]`),
   DangYangMusic4H610B (conditional centre/shape trailing fields;
   traced parseBytes cannot parse its own short form — noted).
   Registry `MUSIC_EFFECT_CLASSES` with signed music codes
   (-113/-114 cast to byte as Java does), default colours,
   `MUSIC_EFFECT_CODE_LISTS`, and `NEW_MUSIC_DISPATCH`
   (getLocalNewMusicEffect code→class). Device-resident only;
   phone audio excluded.
6. **Companion envelope bug fixed** — `MultipleController4Music`
   extends `AbsMultipleControllerV2`, so packetization is
   `makeSendBytesV2` with **two** comm bytes `[65, musicCode]`
   (13 payload bytes in frame 1). The previous single-comm-byte
   helper was wrong. `build_music_companion_frames(music_code,
   effect_bytes)` + generic `multi_v2_frames`/`reassemble_multi_v2`,
   golden boundaries at payload 13/14/30/31.
   `build_new_music_upload_frames(class, colours, …)` = serializer +
   envelope. Sensitivity is not in the wire payload (traced).
7. **Registries corrected** — `DIY_UPLOAD_ROUTES` blockers no longer
   claim missing classes (command=None now means runtime caller
   choice, named); `QUEUE_REGISTRY` music/DIY items updated with
   the real remaining artifact; `richer_light_upload_protocol`
   H1771/H1AB2 companion refusal reworded (envelope exists; those
   grammars' body codecs still missing — refusal kept).
   `blocked_routes.py` checked: no false DIY/music missing-source
   records there, unchanged.

No SKU coverage promoted: these are evidenced envelopes/payloads/
selection rules with golden tests. No production caller/entity
wiring added — per-SKU selection evidence (below) is still the
gate, and `Info4BleIotDevice` field semantics (F/E/Z) are not in
the supplement, so wiring DiyConfig into profiles would guess.

## Still blocked (single exact artifact each; sources checked)

- Per-SKU DIY controller/command selection: `DiyTemplate` /
  `DiyStudio` / `DiySendData` producer classes + `DiyGraffiti` /
  `DiyGraffitiV3` payload serializers (checked: traces +
  supplement; only DiyGraffitiV2 grammar is wired, for H607C).
- DiyConfig predicates: `AbsGroupFactor` constant values,
  `OtaType.isTelinkOta/isFRKOtaV1/isBKOtaV1`,
  `NewRgb2TLUtil.isNewRgb2TL*`, `Info4BleIotDevice` F/E/Z semantics.
- Share0x00/AdvancedMix/HitParse payload serializers
  (`DiyConfig.Companion.c/d/e` overloads) — H705A Share0x00 grammar
  already wired in richer_light_upload_protocol; generic forms not.
- Per-SKU music effect-class selection + selector caller
  (`EventSetMultiMusicEffect` handler / catalogue mapping);
  `NEW_MUSIC_DISPATCH` classes' own `toBytes` (RgbMusicCuiCan etc.).
- H1771/H1AB2 music companion body codecs.
- Prompt-tone/guide-light payload: controller class from full
  decompile (checked traces + supplement: events/constants only).
- Native-settings per-SKU callers, secret-key command override,
  MultiMusic sub-mode caller: caller classes (checked supplement:
  absent). All other QUEUE_REGISTRY items unchanged.

## Changed files

- `custom_components/govee_connect/apk_traced_controllers.py`
- `custom_components/govee_connect/richer_light_upload_protocol.py`
  (wording only)
- `tests/test_apk_traced_controllers.py` (+8 tests, 2 updated)
- `REPORT-N2-F175B9E.md` (this file)

Patch: `~/workspace/govee-review/f175b9e-children/n2.patch`
(diff -ruN vs `f175b9e-fix`, excluding `.git`/`__pycache__`).
