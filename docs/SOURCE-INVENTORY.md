# Govee Connect — upstream source/fork inventory (code-inspection pass)

Date: 2026-12-12 (second pass; replaces the Batch C README/licence
survey). Scope: brief §5 leads. This pass **cloned and read code**,
diffed it against this tree, and ported missing licensed local work.
Research clones live outside staging in
`~/workspace/govee-project/source-research/` (not shipped).

## Method and honesty boundary

- 17 of 18 brief leads cloned (shallow, depth 50) and code-read;
  plus rnodern and jurassic-marc resolved from Mezzle's citations.
  Brady-Woods could not be recovered (below). BeauJBurroughs could
  not be resolved to a repository (below).
- Fork/PR enumeration: unauthenticated GitHub API, retried
  patiently. It rate-limited (403) for most repos on shared egress;
  successes are recorded per row. `git ls-remote refs/pull/*/head`
  was used where API failed (Jaano PR #1 fetched and diffed).
  Fork lists below are therefore **partial**: enumerated where
  stated, otherwise explicitly not enumerated. Do not cite this
  file as a complete fork audit.
- APK disagreement check: the supplied 7.6.21 evidence archive was
  **not opened/extracted in this pass**
  (archive processing was flagged by the runtime execution-risk
  check; nothing from it was run or unpacked). Disagreements are
  settled only against the APK evidence already cited in
  `docs/LOCAL-SUPPORT-INVENTORY.md` / `docs/EVIDENCE-LEDGER.md`
  and module comments, and are labelled unresolved where that
  cited evidence and community hardware captures conflict.
- Proof tiers: **code-inspected** (commit + files below) vs
  **leads-only**. Nothing ported here is hardware-proven by this
  project; hardware claims are the sources', with model/firmware
  where they stated them.

## Code-inspected sources

| Source @ commit (branch, date) | Licence | Files actually read | Diff vs this tree → action |
|---|---|---|---|
| virtuald/govee-ble-plugs `e3fc07b81659` (main, 2026-12-09) | Apache-2.0 (+ MIT haileyok part, NOTICE) | `plugs.py` (701 lines, full), `h5086_power.py`, `h5086_coordinator.py`, `const.py`, `tests/test_h5086_power.py`, git log | **Three missing pieces, all ported** to `community_ports_protocol.py` and wired 0.5.0: (1) H5083 is **encrypted** (V1 AES-ECB/RC4 + e7 handshake, PR #14) — the plug path was plaintext-only, so H5083 control could not work on that firmware; framing ported and coordinator wiring done (H5083 only). (2) H5086 power notifications are AES-encrypted on some firmware, plaintext `ee19` on others, with a **power-factor byte at frame[15]** our parser ignored; decoder + captured fixtures ported and wired into the plug sensor path. (3) Advertisement on/off state per model (H5086 byte[4] fix PR #16; H5082 left=bit1/right=bit0, reverse of mask bitfield); parser ported and wired as passive state. Already present: mask/plain switch frames byte-identical to `plug_protocol.py`, B1/B2 secret flow, ACK timeouts (ours: appliance coordinator), single-connection lock concept. Token note: upstream stores `msg[3:-1]` (16 bytes) as the token and presents it back; APK-cited parse copies 8 bytes — unresolved, see disagreements |
| Bluetooth-Devices/govee-ble `3d0bd84b9bd9` (main, 2026-10-19) | Apache-2.0 | `src/govee_ble/parser.py` (model table + dispatch), tests listing | Already present/superseded: `sensor_protocol.py`+`sensor_family_protocol.py` cover its full model set plus more. H5129 climate-vs-motion conflict retained (refusal guard). Recent fix H5130 button-while-pressure (#292) already in ours per ledger. No port |
| wez/govee2mqtt `6f5a8449ca63` (main, 2026-04-12) | MIT | `src/ble.rs`, `src/lan_api.rs` (structure/functions), serve/enumerator greps | BLE code is a ptReal packet codec for cloud/IoT framing, not a BLE controller; LAN parts already present. Forks: API returned 100 (first page, newest: b3hrus, DAB-LABS, Gorokhov, …) — fork contents **not** inspected. No port |
| lasswellt/govee-homeassistant `1bc6e2faf31d` (main, 2026-12-10) | MIT | `api/ble.py`, `api/ble_packet.py`, `api/ble_crypto.py`, `api/ble_status.py`, `ble_advertisement.py` (greps + packet builders) | Real local BLE exists here (contrary to the README-only pass): V2 AES-GCM encrypted session (same scheme as our `govee_encryption`), H6099 DreamView frames, H1232/H1252 zone frames, H60B0 ripple frame, H7105/H7107 oscillation. **Ported:** H60B0 ripple builder. Already present: V2 crypto, DreamView. H5160/H5161 outlets remain AWS-only here. Forks: 69 enumerated via API (tebbers, connerstobie, …), contents not inspected. Remaining gap: H1232 17-segment/4-byte-mask + H1252 zone switch frames not ported (needs light-platform wiring; remaining gap below) |
| homebridge-plugins/homebridge-govee `ad78e97dd5c8` (latest, 2026-11-22) | MIT | `lib/connection/ble.js` (encryption negotiation), lib listing | Encrypted BLE flow already present in ours. Broad catalogue is mostly account/AWS. No port. Fork/PR enumeration rate-limited |
| Galorhallen/govee-local-api `18aa5338fe3a` (develop, 2026-12-04) | Apache-2.0 | `src/govee_local_api/` (light_capabilities, message, network, protocol) | Already a dependency; manifest floor is `>=3.1.0` while upstream is **3.3.2** with capability fixes (H705E 21 sections, H7094, H16B0, R1630). Floor deliberately **kept** at 3.1.0 in 0.5.0: the code uses only long-standing APIs (`GoveeController`, `GoveeDevice`, `GOVEE_LIGHT_CAPABILITIES`, `DevStatusMessage`, `PtRealMessage`), nothing added in 3.2/3.3, and Home Assistant installs the newest release satisfying the floor, so the 3.3.2 capability data reaches users without forcing an upgrade on installs that already have a working 3.1/3.2. Bump the floor only when code starts using a newer API. Forks: 95 enumerated via API, contents not inspected |
| Mezzle/govee-bluetooth `fe954d3ba691` (main, 2026-12-07) | MIT | `models.py` (full), `protocol.py`/`cipher.py`/`probe.py` (greps), docs citations | **Ported:** H6135/H6137 legacy rows (were missing from `const.py`); H6006/H6181 dialect corrections (hardware-verified 0x0D + percent brightness; ours had legacy 0x02/raw). H619Z (0x15 RGBIC) **not** added — no whole-strip 0x15 profile row exists to register it honestly. Consent-gated probing/dialect detection: design lead, coordinator-owned, not ported. Forks: 0 (API) |
| digital-homesteaders/ha-govee `05b59f3f3e17` (main, 2026-11-24) | MIT | `ble_codec.py` (full), `ble.py` (greps) | **Ported:** fan oscillation/speed captured frames, H60B0 CT/sub-light frames (community "music" label was wrong per 7.6.21 APK: 33 30 02 is side-light power; corrected 0.5.1); H6022/H60B0 const dialect corrections (captured+confirmed). Encrypted V1 fan session corroborates virtuald H5083 scheme. Routing order (LAN→cloud→BLE) still incompatible, not copied. Fan advertises on base MAC+1 — noted, not wired |
| Jaano/govee_lights `52461db4b583` (master, 2026-11-05) + PR #1 `b841969a7c85` | MIT | models/light structure; PR #1 diff (full) | **Ported:** H7015 profile correction from PR #1 (hardware-verified: segmented 0x15 only, percent brightness; ours had legacy 0x02/raw). Forks: 4 enumerated (chat1410, Wheemer, juukas, MineNights), contents not inspected. Open PRs: 1 (the H7015 one) |
| teh-hippo/ha-govee-led-ble `7a9b07ae2d57` (master, 2026-12-12) | MIT (notice retained) | `const.py` profile structure (6386 lines vs our 2701), H6181/H6138 profiles | **Major remaining gap, not ported in this pass:** upstream has grown far beyond our snapshot — many explicit per-model profiles/grammars (e.g. H6138 with scene/music/effect grammar) where ours has generic rows. Porting is a multi-batch profile-by-profile job with packet fixtures; claiming parity would be false. Fork/PR enumeration rate-limited |
| Beshelmek/govee_ble_lights `fc13097ef54c` (master, 2025-07-09) | MIT | file listing, jsons/ catalogue | Scene JSON catalogue only; no model in it is missing from our code. No port |
| Kosztyk/govee_native `a085c3a2e761` (main, 2026-12-03) | MIT | `ble_crypto.py`, `capabilities.py`, `reports.py` (greps) | H7152 pump/ambient + H5192/H5194 probe decoding are **MQTT/cloud report** decoding, not local BLE — not ported as local. H5160/H5161 outlets are account-topic based. V2 BLE crypto already present. Forks: 3 enumerated; open PRs: 0 |
| borexola/novee2mqtt `e0f852474b3c` (main, 2026-12-11) | MIT | `src/Novee2Mqtt/Ble/BleClient.cs` (greps) | Encrypted BLE (both handshakes, encrypt-version characteristic …2b12) corroborates existing V1/V2 work. No new local family. No port |
| dvdavd/govee-lan-ha `74bc6f23ec55` (main, 2026-12-07) | MIT | `api.py` (H6022 matrix scene builders) | H6022 LAN matrix scenes are LAN-platform work, not ported in this pass; BLE dialect correction ported via digital-homesteaders instead. No port here |
| videojedi/govee-lan-hass `06d615615028` (master, 2025-12-20) | MIT | structure, segment services | Segment brightness is cloud-API there. LAN whole-light already present. No port |
| rnodern/govee-h617a-ble `4279e64a54a0` (main) | MIT | `protocol.py` builders | Resolved from Mezzle citation at the exact pinned commit. H617A 0x15 whole-strip frames already present. No port |
| jurassic-marc/govee-h6159-light-strip-reverse-engineer `b76ea47acba7` | **No licence file** | README, `bin/*.sh` | Resolved from Mezzle citation. Legacy 0x02 frames already present; licence-blocked for code reuse, facts only. No port |

## Licence-blocked / leads-only

| Source @ commit | Status |
|---|---|
| egold555/Govee-Reverse-Engineering `36bfd5009f3a` (master) | Cloned, product tree read. **No licence — code reuse blocked.** Plug/light scripts corroborate frames already present. Clean-room only |
| dekamaru/ha_govee_lan_control `23e2eaca4b2e` (main) | Cloned, controller read (685 lines). **No licence — code reuse blocked.** Standard LAN UDP 4001/4002/4003 already present |
| Brady-Woods/govee-ble-local | **Not recovered.** Attempts 2026-12-12: `git clone` (auth prompt = not public), `git ls-remote` (same), codeload zip at Mezzle-pinned commit `276b14b6b383b35ce931bbc2e7e6e81ca765d5f3` → 404, raw.githubusercontent at pinned commit → 404, API → 403 rate-limit. Same for Brady-Woods/hass-govee-ble-local. Mezzle's docs cite it extensively (spec, crypto.py, handshake.py) — that secondary citation is the only provenance; its contents were not inspected and nothing was copied from it |
| BeauJBurroughs (H6127, cited by Mezzle README) | **Not resolved.** No repo URL in Mezzle docs; GitHub search API for user+govee returned 0, user-repos API rate-limited, guessed repo name ls-remote failed. H6127 legacy dialect already present via other sources |
| haileyok/govee-h5086-homeassistant | Cloned but **not code-inspected in this pass** (runtime execution-risk flag on that clone; content not processed). Provenance for the H5086 port is virtuald's NOTICE + fixtures, which name it and its MIT licence |

## Ports landed this pass

All in `custom_components/govee_connect/community_ports_protocol.py`
(pure, no HA imports) unless stated, tests in
`tests/test_source_ports.py` (13 tests, exact fixtures):

1. H5086 `ee19` notification decoder — encrypted + plaintext,
   PF byte, plausibility guards, captured-packet fixtures.
2. H5083 encrypted-session framing — e7 handshake, session-key
   adoption, V1 wrap/unwrap with checksum validation, invalidate
   on disconnect. **Wired 0.5.0** into `appliance_coordinator.py`
   for H5083 only: handshake before B1/B2, wrap outbound / unwrap
   inbound, session key invalidated on disconnect/reconnect,
   pairing B1 retried ~1 s inside a bounded 30 s window until the
   button press answers. Fake-client tests in
   `tests/test_port_wiring.py`; still hardware-unproven here, so
   H5083 must not be claimed working on real hardware.
3. Plug advertisement state parser (H5080/H5082/H5083/H5086).
   **Wired 0.5.0**: appliance coordinator registers for
   advertisements, records the advertised tuple, and seeds
   single-outlet state only while disconnected (H5082's
   left/right order is recorded, not folded into outlet state).
4. Fan speed + H60B0 ripple/CT/sub-light frame builders. **Wired
   0.5.0**: fan speed is the builder sent for H7101/H7111 (step
   clamped 1..12; byte-identical to the APK gear frame); H60B0
   CT via the light colour-temperature path, ripple flow speed
   as a number entity, music/mic as a switch entity, all gated
   to H60B0. Fan **oscillation is deliberately not wired**: the
   captured `33 16` frame was sent inside a V1 encrypted fan
   session whose fan handshake is not in the recorded evidence,
   and it disagrees with the APK `33 1F 01` frame sent today —
   wiring it plaintext or replacing the APK frame would invent
   transport/model gating. Settling evidence: a fan-session
   handshake capture or an APK re-trace (see
   `FAN_OSCILLATION_WIRING_REFUSAL` in the ports module).
5. `const.py` capability rows (minimal, noted): H6006, H6181,
   H6022, H60B0 corrected to 0x0D/percent; H7015 to segmented
   0x15/percent; H6135, H6137 added to legacy-generic catalogue.
   No manifest change needed (generic `Govee_H*` matcher covers
   discovery; verified in tests).
6. Licence files: `LICENSE.virtuald-Apache-2.0`,
   `LICENSE.haileyok-MIT` added beside existing
   `LICENSE.teh-hippo-MIT`; attribution in module docstring.

## Disagreements (unresolved where stated)

- **H5083 encryption:** community hardware-used code says every
  frame is V1-encrypted; our APK-derived comment says no
  encryption in the h5080 package. Community wins for wiring
  purposes (two independent V1 implementations + PR hardware
  use), but the APK re-trace that would settle it was not done
  (zip not opened, above).
- **Plug token length:** virtuald stores/presents 16 bytes
  (`msg[3:-1]`); APK-cited parse copies 8. Presenting 16 bytes
  (8 token + padding) evidently works on their hardware. Ours
  presents 8. Unresolved; do not change without hardware.
- **Fan oscillation:** captured `33 16 <0|1> ff ff ff ff`
  (digital-homesteaders) vs APK-derived `33 1F 01 <0|1>`
  (`appliance_family_protocol.build_shake_write`). Both kept;
  captured builder is in the ports module, unwired.
- **H5129:** climate (govee-ble) vs motion (APK catalogue).
  Retained as refusal guard.
- **H6006/H6181/H6022/H60B0/H7015 dialects:** community hardware
  verification overrides our catalogue-derived legacy rows;
  corrected in `const.py` (above).

## H5160/H5161 proof tier

Source-derived, **hardware-unproven**: APK goodsType 90 mask-switch
family (`community_family_protocol.py`), community product-shape
corroboration only. Production path discovery → const/manifest
registration → coordinator → three switch entities is now tested
end-to-end at the interface level in
`tests/test_source_ports.py::H5160ProductionPathTests`. Pairing,
auth, per-outlet switching, aggregate writes, readback and
reconnect remain unproven until physical hardware tests.

## Remaining gaps with exact blockers

- teh-hippo profile parity: upstream const is 6386 lines vs our
  2701; per-model profile ports with fixtures are the blocker
  (multi-batch, light-platform ownership).
- H5083/H5086/advertisement/fan-speed/H60B0 wiring: done in
  0.5.0 (above), offline fake-client tests only. Remaining:
  hardware proof for each, and fan oscillation (exact blocker
  above).
- Fork contents for wez (100), lasswellt (69), govee-local-api
  (95), Jaano (4), Kosztyk (3): enumerated, not inspected.
  Fork/PR enumeration for virtuald, teh-hippo, homebridge,
  Bluetooth-Devices, digital-homesteaders, Beshelmek, egold555,
  dekamaru, videojedi, dvdavd, borexola: API rate-limited after
  retries; needs authenticated API or later retry.
- Brady-Woods / BeauJBurroughs: unrecovered/unresolved (above).
- H619Z, H1232/H1252 zone frames, dvdavd H6022 LAN matrix:
  identified, not ported (wiring ownership / no honest profile
  row yet).
- Pool/status/warning/presence-extra local caller, H5089 night
  light payload, H5129 layout: unchanged from Batch D — no
  source in this pass supplied the missing characteristic/frame.
- Hardware proof for every family: unchanged, none claimed.
