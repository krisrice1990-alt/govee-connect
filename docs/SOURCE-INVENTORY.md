# Govee Connect — upstream source/fork inventory (Batch C)

Date: 2026-12-12. Scope: brief §5 leads. This is a record of what was
actually checked in this pass, what each source offers, and how it
reconciles against this tree. It is **not** a claim that every fork was
enumerated.

## Method and honesty boundary

- GitHub REST API (unauthenticated) was tried first for all 18 leads.
  It returned HTTP 403 "API rate limit exceeded" for 12 of them
  (shared egress IPs); 6 succeeded and are marked **API** below.
  Fork enumeration/pagination therefore was **not** done for any repo
  in this pass — fork counts below are API metadata where fetched,
  not an inspected fork list. Ahead commits, PRs and issue attachments
  were **not** inspected. That remains open work; do not cite this
  file as a fork audit.
- For every lead except Brady-Woods, `README.md` and the licence file
  were fetched from `raw.githubusercontent.com` on the branch named
  below and read. That is **README+licence level** inspection unless a
  row says code was read. Only Bluetooth-Devices/govee-ble had code
  read in this pass (`src/govee_ble/parser.py`, model table).
- No code was copied from any upstream in this batch. The one port
  landed (`community_family_protocol.py`, H5160/H5161) is an
  independent implementation of APK-evidenced protocol behaviour
  reusing this project's own `plug_protocol` builders.
- Licence check is recorded per row. "No licence fetched" means no
  LICENSE/LICENSE.md/LICENSE.txt existed on the tried branches —
  treated as **licence-blocked for code reuse** (protocol facts may
  still be independently implemented with other evidence).

## Per-source rows

| Source | Checked | Licence | Transport / families (per README unless noted) | Reconcile vs this tree |
|---|---|---|---|---|
| [virtuald/govee-ble-plugs](https://github.com/virtuald/govee-ble-plugs) (`main`) | README+LICENSE raw; API rate-limited | Apache-2.0 | BLE plugs H5080/H5082/H5083/H5086; H5083 pairing issues a new auth key each pairing and stops the Govee app's BLE control (and vice versa); H5086 energy via notification, connect/capture/disconnect every 30 s, PF sensor, energy Wh total_increasing | Already present: same 4 models + H5085/H5089 in `plug_protocol.py`. Missing/useful: pairing-rotation UX warning wording (Batch A owns auth lifecycle); PF here is derived-only and labelled, theirs is a sensor — do not upgrade ours without a wire field (APK has none). Needs hardware for rotation claim per model |
| [egold555/Govee-Reverse-Engineering](https://github.com/egold555/Govee-Reverse-Engineering) (`master`) | README raw; API rate-limited | **No licence fetched — licence-blocked for code reuse** | Protocol docs/scripts: H5080/H5082/H5086, lights H6001/H6004/H6005/H600B/H6053/H6061/H6072/H6088/H6102/H6113/H6127/H6199/H619D/H61F6/H6870/H6871 | Research lead only. Plug/light families already present via APK evidence. Product sub-pages not read in this pass |
| [Mezzle/govee-bluetooth](https://github.com/Mezzle/govee-bluetooth) (`main`) | README+LICENSE raw; API rate-limited | MIT (© Martin Meredith) | Cloud-free BLE lights (built for H6159), ESPHome/Shelly proxies, short-lived connections, read-only dialect check + consent-gated active probe for unknown models, per-field provenance, qualified readback profiles | Mostly already present (light catalogue in `const.py`; README models H6135/H6137/H619Z not in `const.py` — catalogue gap, no exact layout read here, not ported). Useful missing behaviour: consent-gated probing + observed-dialect-wins — design lead, not ported (needs coordinator ownership). Cited BeauJBurroughs/jurassic-marc/rnodern work **not resolved** in this pass |
| [digital-homesteaders/ha-govee](https://github.com/digital-homesteaders/ha-govee) (`main`) — also calls itself "Govee Connect", not this project | README+LICENSE raw; API rate-limited | MIT | Account sign-in + AWS IoT live cloud, LAN with confirmation + cloud fallback after misses, ptReal scenes fetched from Govee, experimental BLE (off by default; order LAN → live cloud → BLE → API; encrypted BLE fans power/speed) | Routing order **incompatible** with brief (cloud before BLE) — do not copy. Useful: confirmation/readback and LAN-pause-after-misses logic as design reference. Encrypted fan BLE: our appliance families already have plain-frame APK layouts; no fan layout read here. Cloud/account parts out of local scope |
| [Jaano/govee_lights](https://github.com/Jaano/govee_lights) (`master`) | README+LICENSE raw; API rate-limited | MIT | BLE lights foundation (H617A/C/E, H6199 in README) | Already present: this tree descends from that foundation. Upstream delta/forks not diffed in this pass (rate limit) |
| [teh-hippo/ha-govee-led-ble](https://github.com/teh-hippo/ha-govee-led-ble) (`master`) | README+LICENSE raw; API rate-limited | MIT (notice retained: `LICENSE.teh-hippo-MIT`) | BLE light profiles/status/lifecycle/proxy fixes; ~47 README models, all already in `const.py` | Already present (selective ports recorded in `docs/UPSTREAM_PORTING.md`). Recent model PRs/forks not inspected |
| [Beshelmek/govee_ble_lights](https://github.com/Beshelmek/govee_ble_lights) (`master`) | README+LICENSE raw; API rate-limited | MIT | BLE + API lights, scene selection, broad catalogue | Already present as catalogue/scene-schema source. Model JSON ≠ wire protocol (brief caveat stands) |
| [homebridge-plugins/homebridge-govee](https://github.com/homebridge-plugins/homebridge-govee) (`latest`) | **API** (MIT, 100 forks, pushed 2026-12-12) + README+LICENSE raw | MIT | Homebridge/HomeKit; broad families via account/AWS + some BLE | Mostly cloud/AWS — cloud-only for local purposes unless a call path proves BLE. Already used as catalogue corroboration (e.g. H5081 cloud listing, switchDouble). Code call paths not traced in this pass |
| [Bluetooth-Devices/govee-ble](https://github.com/Bluetooth-Devices/govee-ble) (`main`) | **API** (Apache-2.0 — note: `docs/UPSTREAM_PORTING.md` says MIT; API+LICENSE file say Apache-2.0, coordinator to fix that doc) + README + **`src/govee_ble/parser.py` read** | Apache-2.0 | Passive BLE sensor advertisements; model table: H5051/52/55, H5071/72/74/75, H5100–H5106, H5108, H5110, H5112, H5121–H5127, H5129, H5130, H5140, H5174/77/78/79, H5181–85, H5191, H5198 | Already present and superseded: our `sensor_protocol.py` + `sensor_family_protocol.py` cover all of these plus H5053/H5111/H5171/H5220/R5112/H5107/H5109/H5310. Conflict retained: it parses H5129 as climate (active scan); APK says Outdoor Motion Sensor — unresolved, guard in `community_family_protocol.REFUSALS` |
| [Galorhallen/govee-local-api](https://github.com/Galorhallen/govee-local-api) (`master`) | README+LICENSE raw; API rate-limited | Apache-2.0 | LAN discovery/control, capabilities, scenes/segments; already a dependency (`govee-local-api>=3.1.0`) | Already present as dependency + `lan_ptreal_protocol.py`. Installed-version delta/forks not checked |
| [wez/govee2mqtt](https://github.com/wez/govee2mqtt) (`main`) | README+LICENSE.md raw; API rate-limited | MIT | LAN-first bridge; AWS IoT + Platform API fallback; MQTT to HA | LAN parts already present in spirit; AWS IoT is cloud, not local. Byte/capability quirks not re-read in this pass |
| [borexola/novee2mqtt](https://github.com/borexola/novee2mqtt) (`main`) | **API** (licence NOASSERTION in API; LICENSE.md raw is MIT © borexola, 0 forks, pushed 2026-12-12) + README raw | MIT per LICENSE.md | C#/.NET port of govee2mqtt; LAN-first, AWS IoT live updates, Platform API, BLE power/brightness/colour incl. encrypted firmware | Lead only; code not read. Do not adopt cloud fallback implicitly. BLE encrypted-light behaviour overlaps existing coordinator work |
| [dekamaru/ha_govee_lan_control](https://github.com/dekamaru/ha_govee_lan_control) (`main`) | README raw; API rate-limited | **No licence fetched — licence-blocked for code reuse** | LAN UDP lights only (on/off, brightness, RGB, CT 2000–9000 K), discovery/IP tracking, 10 s polling | Already present (LAN whole-light). Nothing missing identified at README level |
| [videojedi/govee-lan-hass](https://github.com/videojedi/govee-lan-hass) (`master`) | **API** (MIT, 0 forks) + README+LICENSE raw | MIT | LAN lights; some features need API key per brief | Already present (LAN). API-key features are cloud — not classified offline |
| [dvdavd/govee-lan-ha](https://github.com/dvdavd/govee-lan-ha) (`main`) | README+LICENSE raw; API rate-limited | MIT | LAN, H6022-focused fixes | H6022 already in `const.py` catalogue. Specific LAN fixes not read at code level |
| [lasswellt/govee-homeassistant](https://github.com/lasswellt/govee-homeassistant) (`main`) | **API** (MIT, 69 forks, pushed 2026-12-12) + README (59 KB) + LICENSE.txt raw | MIT (© Florian Lagg) | Account/API-key + LAN + AWS IoT; very broad: plugs incl. H5160/H5161 per-outlet **over AWS IoT only** (optimistic), H5089 RGB night light, ceiling fans H1310/H1370, leak/gateway models, H5901, sensors incl. H5053/H5107/H5109/H5111/H5220/H5310 | Code wins over summaries: README itself places H5160/H5161 outlets and much else on account/AWS paths — cloud-only there. Useful corroboration of product shapes (3-outlet strip, night light exists) but **not** local layouts. Models in README not in `const.py`: H1310/H1370/H5040/H5043/H5044/H5054/H5058/H5059/H5151/H5160/H5161/H5192/H5301/H5901/H721C + sensor models handled in sensor modules. H5160/H5161 ported here from APK evidence instead (below) |
| [Kosztyk/govee_native](https://github.com/Kosztyk/govee_native) (`main`) | **API** (MIT, 3 forks, pushed 2026-12-03) + README+LICENSE.txt raw | MIT | Account + Developer API + supported local (LAN, H6199/H1270 BLE encrypted); extras: H5160/H5161 outlets, H5086 energy, H7152 pump/ambient, H5106 | Local parts overlap existing LAN/BLE. H5160/H5161 transport not stated in README — not used as evidence. H7152 pump/ambient is a possible missing extra; no layout read, not ported |
| Brady-Woods/govee-ble-local | API rate-limited; raw LICENSE/README on main/master **not found** | Unknown | Cited by other projects per brief | **Not inspected. Not recovered in this pass.** Provenance unresolved — same status as brief. Needs cited-commit/fork search with an authenticated API token |

## Port landed from this inventory (Batch C)

**H5160/H5161 three-outlet strip** — the one clearly-missing family
with an exact layout already in evidence: APK goodsType 90 →
FrameV4/BleOpV4, `getPlugNum(90)=3`, mask switch + B1/B2 secret
(`docs/LOCAL-SUPPORT-INVENTORY.md` plug section; comments in
`plug_protocol.py`), but absent from `plug_protocol.MODEL_CAPABILITIES`
and `const.PLUG_MODELS`. Implemented in
`custom_components/govee_connect/community_family_protocol.py` with
exact literal fixtures in `tests/test_community_family.py` (13 tests).
Community READMEs (lasswellt, Kosztyk) corroborate only that these are
three-outlet strips with per-outlet switches; their paths are
AWS/account or unstated, so they were **not** used as BLE evidence.
Hardware-unproven. Wiring notes are in the module docstring and the
Batch C report (const/manifest/discovery/coordinator are parallel-owned).

Everything else checked was already present, cloud-only, incompatible
routing, licence-blocked, or missing an exact layout — those get
refusal guards (`community_family_protocol.REFUSALS`) and ledger rows
(`docs/EVIDENCE-LEDGER.md`) instead of invented frames.

## Batch D boundary (source-only gaps)

No evidenced local caller was found in this pass for the
pool/status/warning/presence-extra frames, the H5129 motion layout, or
the H5089 night-light payload:

- Pool/status/warning/presence: parsers + ingest APIs exist
  (`sensor_family_protocol.py`, `passive_sensor_coordinator.py`
  `ingest_*`), but no source checked supplies the GATT characteristic
  + request frame that elicits them; APK dispatch traced in the
  inventory is IoT (`IotOpManager`, `parseIotStatus4Detail`).
  `passive_sensor_coordinator.py` / `sensor_family_protocol.py` were
  therefore **not edited** in this batch.
- H5089 night light: cmd 0x00 evidenced, payload untraced; lasswellt's
  RGB night light is on its account/AWS path.
- H5129: climate-vs-motion conflict unresolved (see row above).

## Still open

Fork/PR enumeration for all leads (needs authenticated GitHub API or
web UI pass), Brady-Woods recovery, Mezzle's cited
BeauJBurroughs/jurassic-marc/rnodern resolution, code-level diffs for
Jaano/teh-hippo/dvdavd/Kosztyk H7152, and hardware proof for every
family. None of that is claimed here.
