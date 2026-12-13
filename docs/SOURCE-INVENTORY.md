# Govee Connect — upstream source/fork inventory (code-inspection pass)

Date: 2026-12-12, reconciled 2026-12-13 for 0.6.7. This pass **cloned and read code**,
diffed it against this tree, and ported missing licensed local work.
Research clones are not shipped in this repository.

## Method and honesty boundary

- 17 of 18 leads cloned (shallow, depth 50) and code-read;
  plus rnodern and jurassic-marc resolved from Mezzle's citations.
  Brady-Woods could not be recovered (below; superseded — see
  2026-12-13 addendum). BeauJBurroughs could not be resolved to a
  repository (below; superseded — see addendum).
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
| lasswellt/govee-homeassistant `1bc6e2faf31d` (main, 2026-12-10) | MIT | `api/ble.py`, `api/ble_packet.py`, `api/ble_crypto.py`, `api/ble_status.py`, `ble_advertisement.py` (greps + packet builders) | Real local BLE exists here (contrary to the README-only pass): V2 AES-GCM encrypted session (same scheme as our `govee_encryption`), H6099 DreamView frames, H1232/H1252 zone frames, H60B0 ripple frame, H7105/H7107 oscillation. **Ported:** H60B0 ripple builder. Already present: V2 crypto, DreamView. H5160/H5161 outlets remain AWS-only here. Forks: 69 enumerated via API (tebbers, connerstobie, …), contents not inspected. H1232/H1252 ported/wired experimental (0.6.5): 17-segment masked frames, H1252 masked Kelvin + main/ring switches; optimistic state, hardware-unproven |
| homebridge-plugins/homebridge-govee `ad78e97dd5c8` (latest, 2026-11-22) | MIT | `lib/connection/ble.js` (encryption negotiation), lib listing | Encrypted BLE flow already present in ours. Broad catalogue is mostly account/AWS. No port. Fork/PR enumeration rate-limited |
| Galorhallen/govee-local-api `18aa5338fe3a` (develop, 2026-12-04) | Apache-2.0 | `src/govee_local_api/` (light_capabilities, message, network, protocol) | Already a dependency; manifest floor is `>=3.1.0` while upstream is **3.3.2** with capability fixes (H705E 21 sections, H7094, H16B0, R1630). Floor deliberately **kept** at 3.1.0 in 0.5.0: the code uses only long-standing APIs (`GoveeController`, `GoveeDevice`, `GOVEE_LIGHT_CAPABILITIES`, `DevStatusMessage`, `PtRealMessage`), nothing added in 3.2/3.3, and Home Assistant installs the newest release satisfying the floor, so the 3.3.2 capability data reaches users without forcing an upgrade on installs that already have a working 3.1/3.2. Bump the floor only when code starts using a newer API. Forks: 95 enumerated via API, contents not inspected |
| Mezzle/govee-bluetooth `fe954d3ba691` (main, 2026-12-07) | MIT | `models.py` (full), `protocol.py`/`cipher.py`/`probe.py` (greps), docs citations | **Ported:** H6135/H6137 legacy rows (were missing from `const.py`); H6006/H6181 dialect corrections (hardware-verified 0x0D + percent brightness; ours had legacy 0x02/raw). H619Z (0x15 RGBIC) added later as an explicit experimental whole-strip profile (power/brightness/static colour+white only; no scenes/segments/status). Consent-gated probing/dialect detection: design lead, coordinator-owned, not ported. Forks: 0 (API) |
| digital-homesteaders/ha-govee `05b59f3f3e17` (main, 2026-11-24) | MIT | `ble_codec.py` (full), `ble.py` (greps) | **Ported:** fan oscillation/speed captured frames, H60B0 CT/sub-light frames (community "music" label was wrong per 7.6.21 APK: 33 30 02 is side-light power; corrected 0.5.1); H6022/H60B0 const dialect corrections (captured+confirmed). Encrypted V1 fan session corroborates virtuald H5083 scheme. Routing order (LAN→cloud→BLE) still incompatible, not copied. Fan MAC+1 identity wired (0.6.6, H7101/H7111 only): resolver tries the exact advertised base+1 address, base address remains the identity; hardware-unproven |
| Jaano/govee_lights `52461db4b583` (master, 2026-11-05) + PR #1 `b841969a7c85` | MIT | models/light structure; PR #1 diff (full) | **Ported:** H7015 profile correction from PR #1 (hardware-verified: segmented 0x15 only, percent brightness; ours had legacy 0x02/raw). Forks: 4 enumerated (chat1410, Wheemer, juukas, MineNights), contents not inspected. Open PRs: 1 (the H7015 one) |
| teh-hippo/ha-govee-led-ble `7a9b07ae2d57` (master, 2026-12-12) | MIT (notice retained) | `const.py` profile structure (far larger than ours), H6181/H6138 profiles | **Major remaining gap, not ported in this pass:** upstream has grown far beyond our snapshot — many explicit per-model profiles/grammars (e.g. H6138 with scene/music/effect grammar) where ours has generic rows. Porting is a multi-batch profile-by-profile job with packet fixtures; claiming parity would be false. Fork/PR enumeration rate-limited |
| Beshelmek/govee_ble_lights `fc13097ef54c` (master, 2025-07-09) | MIT | file listing, jsons/ catalogue | Scene JSON catalogue only; no model in it is missing from our code. No port |
| Kosztyk/govee_native `a085c3a2e761` (main, 2026-12-03) | MIT | `ble_crypto.py`, `capabilities.py`, `reports.py` (greps) | H7152 pump/ambient + H5192/H5194 probe decoding are **MQTT/cloud report** decoding, not local BLE — not ported as local. H5160/H5161 outlets are account-topic based. V2 BLE crypto already present. Forks: 3 enumerated; open PRs: 0 |
| borexola/novee2mqtt `e0f852474b3c` (main, 2026-12-11) | MIT | `src/Novee2Mqtt/Ble/BleClient.cs` (greps) | Encrypted BLE (both handshakes, encrypt-version characteristic …2b12) corroborates existing V1/V2 work. No new local family. No port |
| dvdavd/govee-lan-ha `74bc6f23ec55` (main, 2026-12-07) | MIT | `api.py`, `govee_scene.py`, `const.py` (H6022 matrix/music) | **Ported:** H6022 LAN matrix scene builders (single/multi) + music-mode packets to `lan_h6022_protocol.py`, wired in the LAN coordinator gated to H6022; packets byte-identical to upstream builders in tests. `LICENSE.dvdavd-MIT` retained |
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
   CT as a bottom-zone number entity (whole-light CT not claimed),
   ripple flow speed as a top-zone number entity, top/side/bottom
   sub-light switches, all gated to H60B0. Onboard music preset
   select wired 0.6.6 (`33 05 13 <code> 63`, built-in microphone;
   Custom/palette excluded); the side-light switch was previously
   mislabelled music mode. Fan **oscillation is wired experimental** (2026-12-13):
   H7101/H7111 try the captured V1 encrypted session once per
   connection and send `33 16` wrapped on handshake success
   (connection then stays encrypted); handshake failure falls
   back to the APK `33 1F 01` plaintext frame for that
   connection. Hardware-unproven here; settling evidence is a
   fan-session capture (see `FAN_OSCILLATION_WIRING_REFUSAL`).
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
  (`appliance_family_protocol.build_shake_write`). Both kept
  and both wired: captured frame inside the encrypted session,
  APK frame as per-connection plaintext fallback (experimental).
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

- teh-hippo profile parity: upstream const is far larger than ours; per-model profile ports with fixtures are the blocker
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
- Brady-Woods / BeauJBurroughs: unrecovered/unresolved above,
  superseded by the 2026-12-13 addendum below.
- H619Z explicit experimental profile, H1232/H1252 zone frames and
  dvdavd H6022 LAN matrix/music: ported/wired (see above).
- H1250/H601F zones: H601F wired via cloud segmented capabilities
  (homebridge-govee #1223); H1250 zone control remains blocked
  (dead cloud toggles, main segment outside cloud range, LAN ptReal
  ignored; account/AWS frame out of scope). LAN razer channel and
  H1880: no layout/evidence in tree, labelled insufficient.
- Pool/status/warning/presence-extra live caller and H5129 layout:
  unchanged — no source supplied the missing characteristic/frame
  (pure grammars exist for several; live acquisition unwired).
  H5089 night-light/total/child-lock payloads were traced from
  targeted APK smali and wired in 0.6.6 (see inventory).
- Hardware proof for every family: unchanged, none claimed.

## Addendum 2026-12-13 — Brady-Woods / BeauJBurroughs resolved as leads

Web search/fetch only (no clone, no code read, nothing copied):

- **Brady-Woods/govee-ble-local is now public.** PyPI
  `govee-ble-local` 1.8.0 (also 1.2.x/1.6.1) describes a standalone
  MIT ("MIT © Brady Woods") BLE library — AES-ECB+RC4 handshake,
  20-byte framing, scene upload, status read-back — live-verified
  by its author on H60A6, curated SKUs incl. H6047/H61A8/H6006/
  H6008/H6052/H6641/H6188/H6062/H6061 and plugs H5080/H5082/H5083/
  H5085/H5089/H5160/H5161, plus pact/goods-type-gated modelled
  rows. Companion `Brady-Woods/hass-govee-ble-local` is public on
  GitHub. This supersedes the "not recovered" row above: the
  earlier 404/auth results were time-bound, not proof of
  nonexistence. Next step is a code-inspection pass at a pinned
  commit (licence file, spec/devices.yaml, PROTOCOL.md) diffed
  against this tree — especially H60A6 zones, H61A8 segments,
  H6047 segment read-back and plug session handling — before any
  port; if code is ported, add `LICENSE.brady-woods-MIT` + NOTICE
  entry in the same change. Until then it is leads-only and must
  not be listed as a copied source.
- **BeauJBurroughs resolved:** `BeauJBurroughs/Govee-H6127-Reverse-Engineering`
  is public (master, commit `daf29f8d12b5eda999e40a4601bffd5f1b3ca14b`
  at fetch, 9 forks). Root files are README/segment chart/shell
  script only — **no licence file**, so it stays licence-blocked:
  protocol facts only, clean-room, same as egold555/dekamaru/
  jurassic-marc. H6127 legacy dialect is already present via
  licensed sources; no port needed or permitted from this repo.
- **MineNights credit gap found and closed in NOTICE:**
  `lan_light.py` per-segment entities are adapted from
  MineNights/govee_lights `c3a2545` (a Jaano/govee_lights fork;
  Jaano's README credits MineNights for H617E percentage brightness
  and per-segment groundwork, MIT). It was missing from NOTICE;
  now recorded there. No separate licence file: the MIT text is
  the Jaano LICENSE already shipped.
- **Laserology** remains as recorded in NOTICE: Jaano's README
  credits Laserology for the original BLE implementation/model
  registry/SEGMENT handling/crossfade design this tree's
  `lan_fade.py`/`lan_light.py` adapt. Exact Laserology copyright
  line still unverified from its own LICENSE, so no
  `LICENSE.laserology-MIT` file was invented.
- **govee-local-api floor:** manifest `>=3.1.0` unchanged. Web
  evidence is mixed on latest release (PyPI/Debian show 3.3.1;
  the 2026-12-12 clone of develop suggested 3.3.2) — treat the
  exact latest as unverified; the floor rationale above stands
  (HA installs newest satisfying the floor; bump only when code
  uses a newer API).
- **Fork enumeration still partial.** Newer fork leads seen in
  search but not inspected: eseverson/govee-ble-plugs (virtuald
  fork, Apache-2.0), BigWebstas/govee_ble_lights (Beshelmek-line
  fork, BLE+LAN+cloud), CanDuru4/govee (wez/govee2mqtt fork,
  H7126), algrym/Rombond H617A forks of govee_ble_lights. None is
  claimed inspected; authenticated GitHub API or patient retry is
  still required for a complete fork/PR audit (checklist G7).
