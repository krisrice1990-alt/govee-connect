# Govee Connect support matrix

Version 0.7.4 — **regular release, experimental per device.**

Version 0.7.3: brightness-interceptor
pact branching for the 20 profiled eligible models (H613E at
pact (10,1) is percent; 6-254 is legacy/sentinel only; unknown
pact static fallback is a named guess, no physical test),
goodsType-13/11 decidable branches, Signal Strength monotonic
clock + timer callback fixes. H613E state readback/effects
remain missing.

Version 0.7.4: H613A/B/D/E 9 selector-scene effects from each
model's own Govee public library (byte-identical on disk) via
the APK h613839 selector frame; 73 parameter scenes gated off
(upload unproven for these SKUs), music/readback still missing,
effect state optimistic only, untested on a real strip.
H613C/H613F: no library on disk, no effects.
Use is for explicitly qualified devices only: the models and
transports listed here and in
[COVERAGE-MATRIX.md](COVERAGE-MATRIX.md), at the proof tier stated
per row. This is not universal, not finished, and not all Govee
products or all functions; experimental and catalogue-derived
basic profiles stay labelled as such, and the remaining gaps
below stay visible. **One model is hardware-verified by this
project: H613E (RGB + 5000 K). Nothing else in this matrix is
claimed hardware-proven, and physical acceptance is not claimed
for any other model.** "Listed" means the model or category appears in
upstream catalogues, the Govee app, or protocol research. A row only
becomes "hardware-proven" after it works on a real device in a real
Home Assistant, with the model, transport and date recorded.

## Brand images

The four brand PNGs are included release assets, at exactly these
paths and sizes:
`custom_components/govee_connect/brand/icon.png` (256×256),
`custom_components/govee_connect/brand/icon@2x.png` (512×512),
`custom_components/govee_connect/brand/logo.png` (256×128), and
`custom_components/govee_connect/brand/logo@2x.png` (512×256).
All four files are tracked in this revision and included in archives
built from it. They are display-only. Packaging tests require the complete
set and validate dimensions without a missing-assets skip. Earlier
releases remain unbranded until updated.

## Transport rule

Local first, cloud second. Every device is labelled with how it
connects: **Local — Bluetooth**, **Local — LAN (Wi-Fi)**, or
**Cloud — Govee Developer API**. A device verified as the same
physical device locally and in the cloud (LAN device-id match, or
a user-confirmed Bluetooth link; look-alikes never merge) is
merged into one entity set, and commands route per that device's
own connection preference. Two primary modes — **Automatic**
(local first; a configured cloud account is the backup, no
second toggle; no account means purely local) and **Local
only** (one bounded read-only cloud discovery at startup/
reload if an account is configured, then no cloud control,
polling or downloads for that device) — plus **Cloud only**
as an advanced per-device override. Pre-0.6.5 entries keep
their old setting exactly until the cloud options are saved
once; Local only is never reset by migration. Set per device in the
cloud entry's options or on a local entry's own options. An
unmerged look-alike keeps the older behaviour: local wins and the
cloud copy is skipped, unless cloud backup applies, in which case
it gets a separately labelled **Cloud fallback** entity. The
split is reconciled continuously: adding a local device later
merges/yields its cloud copy, removing it brings the cloud
entities back with the same IDs, and devices newly added to the
Govee account are discovered on a periodic refresh (about every
15 minutes) — no reload needed. Uncertain command outcomes are
never blindly resent through another transport. Local only
refuses cloud control, polling and downloads after the bounded
startup discovery; a cloud-only device under Local only is
shown unavailable rather than cloud-polled. Explicit scene
library refresh under Local only is refused with zero cloud
traffic. The LAN scene
library is **cache-only by default**: startup and local control never
download anything. Scenes are downloaded only when the user checks
"Download/refresh scene library now" in the LAN device's options and
saves (one-shot, uses the internet once); they are then cached and
work offline. With no cache, basic LAN control still works and
scenes are simply unavailable; a failed refresh keeps the previous
cache (see ROUTING.md). Diagnostics
report preference, active route and fallback reason. Cloud is
never silent and never uses a Govee
account password — only an optional Developer API key.

## Categories

| Category | Local path | Cloud path | Proof tier |
|---|---|---|---|
| Wi-Fi lights with LAN Control | LAN whole-light; scenes/segments/music per model where listed | Full capability set where reported | Listed upstream, not proven here |
| Wi-Fi lights without LAN | Matter via Home Assistant's Matter integration (basic), Bluetooth where listed | Full capability set where reported | Listed, not proven here |
| Bluetooth-only lights | Bluetooth, model by model where listed | Not in cloud API | Listed/protocol-derived, not proven here |
| Bluetooth sensors/buttons (thermo/hygro, motion, presence, window, vibration, pressure, buttons, meat probes, CO2/AQI) | Passive Bluetooth advertisements where listed, incl. APK-derived H5053/H5111/H5171/H5220 climate; H5107 advertisement sub-sensor slots and H5127 occupancy/motion wired live; H5107 status/warning and H5109/H5310 pool frames are now live through a manual H5042/H5043/H5044 gateway entry (`gateway_coordinator.py`: enumeration + per-sno reads + entities; hardware-unproven, advertised gateway name unproven, 0xAC continuation framing capture-unproven); H5127 presence settings (only-identify-human, radar sensitivity, config params) and H5129 motion settings (light-sensor switch, distance level) are wired experimental over GATT with read-first/readback guards, hardware-unproven. H5129 climate entities are labelled "(unverified)" diagnostic from reference only — APK says Outdoor Motion Sensor, motion layout unresolved, needs capture (see inventory 1.6) | Gateway/Wi-Fi models only where reported | Source-derived/listed, not proven here |
| Smart plugs | Bluetooth switch H5080/H5082/H5083/H5086/H5089 + H5160/H5161 three-outlet strips (wired 0.4.0, three outlet entities) — **H5160/H5161 are source-derived and hardware-unproven**: discovery/model identification, pairing/token acquisition, B2 auth, each outlet on/off, readback bitfield, ack behaviour, reconnect/re-auth, Bluetooth-proxy path and app-control loss after pairing all still need a real strip (exact checks in [HARDWARE-TEST.md](HARDWARE-TEST.md)); plug control waits for confirmed B2 authentication, auth resets every reconnect, credential frames redacted from logs and token persisted in config entry (PAIRING.md) (APK layouts, secret-key handshake); switch writes are confirmed by ack/readback — unconfirmed writes surface an error and state goes unknown rather than falsely optimistic; a missing/refused/rejected pairing credential raises a Repairs prompt with plain instructions and clears after successful authentication; H5083 encrypted BLE session wired 0.5.0 (community port, H5083 only; handshake before B1/B2, pairing retry ~1 s, session key invalidated on disconnect — hardware-unproven here); H5086 electric reading (power/voltage/current/energy/power factor; ee19 notifications decode encrypted or plaintext, units source-derived); plug advertisement on/off state seeds passive state for H5080/H5082/H5083/H5086 while disconnected (H5082 recorded in upstream left/right order, not folded into outlet state); H5085 wired over Bluetooth and labelled Matter-preferred (app version-gated intercept); H5089 total-switch (All outlets), night-light and child-lock switches wired (targeted APK smali trace, night-light cmd 0x1B; night-light wake/sleep enable toggles wired experimental as read-merge-write, steady night-light colour wired experimental); H5081 unsupported locally (no BLE evidence) | On/off and reported properties | Source-derived, not proven here |
| Fans, heaters, purifiers, humidifiers, dehumidifiers | Bluetooth power wired; mode/gear/temperature/humidity/timer/lock layouts implemented in shared family protocol for 54/57 appliance models (mode-control entities wired 0.3.1, gated variants refuse rather than guess); H7106/H7112/H7149 insufficient beyond power | Capability-based control where reported | Source-derived, not proven here |
| Kettles, ice makers, diffusers | Bluetooth power/temperature on some listed models | Capability-based where reported; ice-maker capability dump still needed | Listed, not proven here |
| Thermometers/hygrometers (Wi-Fi/gateway), pool thermometer | Bluetooth models listed | Where reported by the API | Listed, not proven here |
| Water-leak detectors and hubs | H5058/H5059/H5830 are live **via a manual H5042/H5043/H5044 gateway entry** (leak entities from gateway reads + unsolicited EE reports; hardware-unproven). H5054 is 433 MHz RF-only (rtl_433 decodes it; needs SDR hardware this integration does not drive). Gateways H5040/H5041/R5044 have no entry/discovery/coordinator here; H5151 has a manual legacy-GATT gateway-info entry (compose reads, no sub-device enumeration); H5042/H5043/H5044 have a manual gateway entry (address + model; advertised name unproven, so no advertisement discovery). Discovery refuses the blocked models explicitly rather than claiming them under a catalogue profile | Leak alerts are **not** in the Developer API — not promised; the `bodyAppearedEvent` capability listed for leak SKUs is a dead stub and creates no entity here | Unproven; do not rely on it |
| Meat probes H5192/H5194/H5196/H5199/H5610, contact/motion H5023/H5024/H5026/B5023, thermo mini H5210 | H5196/H5199 local BLE wired experimental (exact register map, ack+readback, hardware-unproven); H5610 advertisement parser wired experimental (beta.17 + APK, six probes); H5192/H5194 are AWS IoT ptReal pull only (protocol + opt-in account-MQTT bootstrap/session coded, no production caller/credential scope yet); H5210 has no parser anywhere; H5023/H5024 are `needBle=false` H5040-gateway leaves; B5023 is 433 MHz rtl_433. Exact missing caller/serializer/session/capture per model: `blocked_routes.py` (batch A, 2026-12-13) | Wi-Fi meat models only if the Developer API reports known capabilities (no dump in evidence) | Unproven |
| Sprinkler/water timer (e.g. H5901) | Via a manual H5042/H5043/H5044 gateway entry: SNO gateway status parser wired via H5044 (battery/signal/valve bit/run-mode, offline = unknown never closed, experimental). Guarded valve path coded (opt-in default-refuse, duration-bounded, readback + fail-safe close on exception/cancellation/uncertain-send, never operated in tests); fail-safe behaviour unproven | Capability unknown; needs a real account dump | Unproven |
| Cameras | No proven Govee security/IP camera found (TV colour cameras are not cameras) | None found | Unsupported until a model/path exists |
| Matter models | Setup offers a Matter route pointing to Home Assistant's Matter integration (no duplicate entry); if the same plug is already in HA via Matter, basic entities are suppressed and only extras are added; Govee extras via Bluetooth/LAN where available. LAN basic-entity suppression and reliable same-device Matter detection are not implemented and are labelled as such in code | Extras where reported | Listed; Matter support varies by hardware revision, not just model |

## Unknown models

- LAN: an unknown model is still added, **on/off only**, with the
  reason shown in the entity attributes and diagnostics. Brightness,
  colour and scenes are not guessed at.
- Bluetooth: only listed models are offered; an unlisted model is
  rejected in setup rather than sent guessed commands.
- Cloud: entities are created only from capabilities the device
  itself reports. Unknown capability types are skipped.

## Cloud limits, stated plainly

- Polling is rate-limit aware and stretches with device count
  (about 60s for one device, 120s for ten).
- Asking Govee for a new API key cancels older keys.
- Bluetooth-only devices do not appear in the cloud API.
- Cloud state can lag; optimistic state is confirmed on the next poll.

## How a row becomes proven

Report the exact model, transport label, Home Assistant version, what
worked and what failed, plus debug logs / diagnostics (identifiers and
the API key are redacted). The matrix is updated from real-device
reports only. Owners with real hardware: follow
[HARDWARE-TEST.md](HARDWARE-TEST.md) — plain step-by-step checks for
plugs, H5160/H5161 strips, LAN scenes, BLE sensors, proxy and
reconnect, with a recording table.

## Source-derived vs physically tested

Full per-family evidence: [LOCAL-SUPPORT-INVENTORY.md](LOCAL-SUPPORT-INVENTORY.md).
Layouts added through 0.6.6 are **source-derived** from Govee Home decompiled
serializers/parsers (7.6.21 reference archive hash-verified 2026-12-12;
per-family states in [EVIDENCE-LEDGER.md](EVIDENCE-LEDGER.md), sources in
[SOURCE-INVENTORY.md](SOURCE-INVENTORY.md)) with exact packet fixtures in
`tests/`; none is physically tested yet. The 54 appliance models share
family serializers — that is not per-model verification. Cloud-only families are labelled unsupported
locally above and in the inventory; cloud is not a substitute for
missing local support.

## Dashboard card

A bundled Lovelace card (`govee-connect-card`) is registered with the
card picker, with an editor offering an entity field and a design
dropdown (simple/compact). It toggles the chosen entity. The Effect
Studio sidebar panel is separate; its packaged frontend is absent, so
the fallback element loads. Neither is hardware-proven.

`iot_class` stays `local_polling`: local is the primary transport and
cloud is optional/second, labelled per device above.

## Support labels (0.7.4)

Coverage counts: 608 known model tokens (607 SKUs; B5178 is an
advertisement alias of H5178); 223 evidenced-wired live models;
369 catalogue-derived basic light profiles; 15 evidenced models
with no live local path; 1 hardware-verified model (H613E).
"Evidenced-wired" is a wiring count, not a works count: it includes
experimental profiles (60 of the 98 explicit light profiles),
among them the 4 speculative H6181-family rows and the 4
speculative grammar-port rows below.

- 369 generic BLE light profiles (467 total) are **catalogue-derived
  basic** profiles, not "supported": power/brightness/static colour
  only, no per-model protocol proof.
- H5161, H618C and H617F are source-derived (sibling evidence), not
  APK-traced per SKU.
- H6138, H6139, H6159 and H6182 are **experimental** profiles on
  teh-hippo's speculative H6181-family grammar (.ksy specs awaiting
  recorded traffic): not exact-SKU APK proof and not
  hardware-verified. Revision/readback routes, the raw brightness
  register range, the 83-scene catalogues and selector-only music
  are unqualified; only the 9 selector scenes per catalogue are
  exposed (the 74 parameter scenes need the unwired A3 companion
  upload) and the 0x02 colour-effect branch is gated off.
  Brightness: H6138/H6139/H6159 encode/decode the APK 6–254
  register (v0.7.1); H6182 branches on read hardware version
  (Telink 20–254 register, else percent; unknown hardware keeps percent as a named guess, deep re-check 2026-12-14). The H6181 SKU itself
  keeps its separate Mezzle-verified H600A profile. H7029 is likewise
  experimental: its 8/16/23/24 configured counts come from the
  speculative shared H7020 grammar and are authorised only for
  H7029's own profile, never family-wide. H1232/H1252 are explicit experimental ceiling
  profiles (17-segment masked colour/brightness; H1252 masked
  Kelvin 2700-6500 K and main/ring zone switches; optimistic
  state, no readback claimed). R5112 dual-probe advertisements
  are dispatched live like H5112.
- H60B0: bottom-zone colour temperature (number, 2000-9000 K;
  whole-light CT is not claimed), top-zone ripple flow speed
  (number), top/side/bottom sub-light power switches, and an onboard
  Music effect preset select (rippling/hopping/flowing light/
  luminous/bloom/rhythm/shiny; the lamp's built-in microphone drives
  these — not phone-audio music mode; Custom/palette excluded; no
  readback, unknown until set here). Hardware-unproven.
- H5089 (2 outlets): per-outlet mask switches plus an All-outlets
  total switch (`33 02 <0|1>`), a Night light switch
  (`33 1B 01 01 <0|1>`, state unknown until a read reply/notify)
  and a Child lock switch (`33 1F 02 <0|1>`; also H5086), traced
  2026-12-13 from targeted APK smali (these classes are absent from
  the 7.6.21 reference). Night-light colour and wake/sleep schedules
  are not wired (pure grammar only). Source-derived,
  hardware-unproven.
- Appliance bean/compound entities wired (0.6.6), each gated to its
  APK package: H7161 custom fog/lighting/voice, H7133 swing-leaf,
  H7130 rotate/not-disturb, H7145 water level, H7151 dehumidifier
  state, H7140 gear position, H7170 kettle DIY temperatures (H7175
  refused). Writes refuse until a read establishes the compound
  state. Kettle DIY names, H7130 thermometer-bind and timer
  multi-reply remain unwrapped. Hardware-unproven.
- Fan identity: H7101/H7111 advertise on base MAC+1; the resolver
  tries the exact advertised address and the base address remains
  the identity. No adjacent-MAC tolerance for other models.
  Hardware-unproven.
- Coverage detail: [COVERAGE-MATRIX.md](COVERAGE-MATRIX.md)
  (generated, SKU+capability; pure grammars for gateway/leak/pool/
  timer are listed separately from live acquisition, which is not
  wired for those families).
- H619Z is an explicit experimental profile (Mezzle 0x15 whole-strip
  colour/white, percent brightness; no scenes/segments/status
  claimed, hardware-unproven here).
- H6022 LAN matrix scenes and LAN music presets are wired over LAN
  ptReal, gated to H6022 only (dvdavd captures/builders); LAN music
  for every other model and the LAN razer/raw DreamView channel
  remain insufficient-evidence (no per-model acceptance/layout in
  evidence) and are not exposed.
- H601F main/background zone lights are wired through the cloud
  segmented capabilities when the device reports both (optimistic
  state; no segmented readback). H1250 zones are not offered: its
  cloud main/background toggles never reach the device, its main
  panel (segment 16) is outside its cloud segmented range, and it
  ignores LAN ptReal; the only evidenced zone path is the
  account/AWS frame, out of scope. Its dead toggle switches are
  suppressed rather than offered.
- H1880 (Tri-Zone Galaxy Light Projector): whole-light LAN
  only, from Govee's official WLAN guide Supported Products
  listing (final batch A 2026-12-13; generic turn/brightness/
  colorwc/devStatus, Kelvin 2000–9000, features 0x07 — no
  scenes, no tri-zone/effect control, no BLE grammar;
  firmware acceptance unverified, users report back).
  B5023 is absent from that census: outside required scope
  (discovery guard retained, not counted in matrix totals).
- H1771, H1AB2, H705A and H607C are **experimental** profiles on
  teh-hippo's speculative .ksy grammars (batch-1 grammar port): not
  exact-SKU APK proof and not hardware-verified. Ordinary
  power/brightness/masked static/scene-selector/DIY-selector/status
  only; only scene_type-0 selector scenes are exposed, and
  effect/music companion uploads, native zone/setting writes,
  H705A configured-strings/refresh-IC and H607C DreamView are not
  wired. H607C is not mapped to H617A.
- teh-hippo richer-profile parity is not complete: A3 effect/music
  companion uploads remain unwired for the speculative families.
  Partial or experimental rows are not full parity.
