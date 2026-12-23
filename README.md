# Govee Connect for Home Assistant

[![Downloads](https://img.shields.io/github/downloads/krisrice1990-alt/govee-connect/total)](https://github.com/krisrice1990-alt/govee-connect/releases)
[![Support](https://img.shields.io/badge/support-PayPal-00457C?logo=paypal&logoColor=white)](https://paypal.me/ricearoni420)

One Home Assistant integration for Govee devices.

**Local first, cloud second.** Version 0.7.4. Devices that
can work locally use local control — Bluetooth or LAN — with no
Govee account. Devices with no local path can use the cloud
lane: an optional Govee Developer API key (never your account
password). Every device is labelled Local or Cloud.

**One verified device, one entity set.** When a cloud device is
verified to be the same physical device as a local one (a LAN
device id match, or a Bluetooth link you confirm in the cloud
entry's options — look-alikes are never merged on their own), it
is merged into the single local entity set, and commands route
locally or via cloud per that device's own connection
preference. Two primary modes: **Automatic** (local first; a
configured cloud account is the backup, no second toggle — with
no cloud account it is purely local) and **Local only** (if a
cloud account is configured, one bounded read-only discovery at
startup/reload to identify devices, then no cloud control,
polling or downloads for that device). **Cloud only** remains an
advanced per-device override. Entries created before 0.6.5 keep
their old setting exactly: an old Automatic entry with cloud
fallback off does not gain cloud backup until you save the cloud
options once to confirm the new Automatic meaning, and Local
only is never reset.
Set it per device in the cloud entry's options, or on a local
entry's own options. An unmerged look-alike keeps the older
behaviour: local wins and the cloud copy is skipped, unless
cloud backup applies, in which case it gets a separately
labelled Cloud fallback entity. Uncertain commands (a timeout
where the command may already have landed) are never blindly
resent through another transport. This is reconciled
continuously, not just at setup, and devices newly added to
your Govee account are picked up on a periodic refresh. Cloud
is never silent. See [docs/ROUTING.md](docs/ROUTING.md).

> **Regular release, experimental per device.** Version 0.7.4 is
> published for general use on explicitly qualified
> devices only: the models and transports listed in
> [docs/SUPPORT.md](docs/SUPPORT.md) and
> [docs/COVERAGE-MATRIX.md](docs/COVERAGE-MATRIX.md), at the proof
> tier stated there. It is not universal, not finished, and not
> all Govee products or all functions. Experimental and
> catalogue-derived basic profiles are labelled as such and are
> not "supported" in the hardware-proven sense. Current counts:
> 223 evidenced-wired live models, 369 catalogue-derived basic
> light profiles and 15 models with no live local path, out of
> 607 known SKUs (608 model tokens); those are wiring counts,
> not works counts. One model is hardware-verified by this
> project (H613E, RGB + 5000 K); physical acceptance is not
> claimed for anything else. Catalog entries and parser tests
> do not prove a model works on real hardware, and remaining
> gaps stay listed in the support matrix. If you use it, please
> report your exact model, how it connects (Bluetooth or LAN),
> and what worked or failed, with debug logs if you can.

**Connection diagnostics (Bluetooth lights).** Two separate
diagnostic entities, neither of which opens a connection to take a
reading: **Signal Strength** is advertisement RSSI in dBm as heard
by the local adapter or Bluetooth proxy that received it (strongest
fresh receiver, per-receiver values in its attributes, stale
readings expire to unavailable after 180 s). It is fed by Home
Assistant's every-advertisement callback where available, so
unchanged advertisements still count as fresh; on older Home
Assistant without that API it falls back to the change-driven
callback plus manager-history refresh, disclosed in its
`advertisement_callback` attribute. **GATT Connected** reports
whether an actual GATT session is connected right now, with the
last connect/disconnect times and disconnect reason. BLE lights
normally release their session when idle, so GATT Connected being
off after an idle timeout is expected and does **not** mean the
device is unavailable. RSSI is neither a connection indicator nor
proof a command was delivered. LAN/Wi-Fi and cloud devices get
neither entity: their protocols here supply no real signal-strength
field and no BLE GATT session, and none is inferred. Passive
advertisement-only sensors get Signal Strength but no GATT entity
(they never connect). Gateway leaf sub-devices get neither: they
have no BLE address of their own and never inherit the gateway's
RSSI or session; a traced leaf's gateway-reported raw Signal
diagnostic is labelled as such and is not dBm.

Version 0.7.2: deep APK re-check corrections. H6145, H6146,
H6147 and H6171 were reclassified from fixed to unresolved: their
brightness assignment is conditional (goodsType 13), so the shipped
register is wrong for some units and no unconditional fix is proven.
H6184 was likewise reclassified Telink-conditional. H601C Kelvin
now accepts arbitrary integer values with a zero companion off-grid,
and H6093's Kelvin step is corrected to 100 K. H6182 and H6127
branch on read hardware version (H6182: Telink 20–254 register,
else percent; unknown hardware keeps percent as a named guess).
Still experimental per device: only the H613E is hardware-verified
by this project, nothing in this release is hardware-proven, and
29 rows remain unresolved in the verification table rather than
guessed.

Version 0.7.3: H6053/H6054 pact
brightness branch (pact (1,1) 20–254, else/unknown percent);
brightness-interceptor pact branching for the 20 profiled
interceptor-eligible models (H613A–F incl. H613E, H615A–E and
siblings: percent / 6–254 / 20–254 by goodsType and advertised
pact — H613E at pact (10,1) is percent, the 6–254 register is
the legacy/sentinel branch only; unknown pact keeps the static
fallback as a named guess, no physical test of the new
branches); goodsType-13/11 conditional branches where identity
is decidable; Signal Strength sensor clock fix (advertisement
timestamps are monotonic, not wall time) and timer callback
fix; verification-table evidence tiers recounted (40 fixed /
22 runtime-branch / 23 unresolved / 142 offline /
109 APK-evidence-present / 75 catalogue/constant-only /
245 no-handler/dispatch-evidence, 656 rows); gateway leaf raw
Signal annotated `measurement_type=gateway_reported` (leaves
get no advertisement-RSSI sensor); and LAN colour-temperature
turn-on / 1%-brightness fixes. H613E state readback and effects
remain missing. Still experimental per device; nothing here is
hardware-proven. See
[docs/APK-VERIFICATION-2026-12-13.md](docs/APK-VERIFICATION-2026-12-13.md).

Version 0.7.4: selector-scene effects for H613A, H613B, H613D
and H613E — the 9 scene_type-0 scenes from each model's own
Govee public library (Sunrise, Sunset, Movie, Dating, Romantic,
Twinkle, Candlelight, Breathe, Energetic; the four libraries on
disk are byte-identical) via the APK h613839 scene selector
frame. The other 73 library scenes need a parameter upload that
is not proven for these SKUs, so they stay off rather than
guessed; music modes and state readback also remain missing.
Effect state is optimistic only (no readback yet) and untested
on a real strip. H613C/H613F have no library on disk and get no
effects. Still experimental per device; nothing here is
hardware-proven.

Version 0.7.1: H613E brightness now uses
the APK 6–254 register conversion instead of a percentage byte; the
same APK brightness-register correction (6–254, 20–254, 40–254 or
percent, per model — never a universal scaler) is applied to the
further models whose APK assignment is unconditional, and
non-100-K Kelvin requests are accepted with the curve companion
instead of failing; off-grid Kelvin on table-companion models no
longer gets a zero companion RGB. Every Bluetooth device gains a
diagnostic Signal Strength sensor (advertisement RSSI in dBm from
the local adapter or Bluetooth proxy that heard it, strongest fresh
receiver, stale readings expire to unavailable; no GATT connection
is opened for it). LAN/Wi-Fi and cloud devices get no signal sensor:
their protocols here supply no real signal-strength field, and none
is inferred. Per-model verification state is in
[docs/APK-VERIFICATION-2026-12-13.md](docs/APK-VERIFICATION-2026-12-13.md).
Still experimental per device: only the H613E is hardware-verified
by this project, the new signal-strength sensors are not yet
hardware-proven, and 29 rows remain unresolved in that
verification table rather than guessed.

Version 0.7.0: first regular release. Massive local-coverage build-out
against the supplied Govee app 7.6.21/7.7.10 scope (665 identifiers):
223 evidenced-wired live models, gateway leaf acquisition, meat-probe
and thermometer BLE, device-resident music, richer-light DIY/scene
uploads, exact-pact fail-closed profiles, and extensive safety
hardening (including the H5901 valve guard; no public valve controls).
Per-device experimental labels and known gaps remain — see the note
above and docs/SUPPORT.md. Please report problems with your exact
model and connection type; user reports drive fixes.

Version 0.6.8: reviewer probe fixes. H5058 offline leak battery
field preserved (was zeroed), H7161 voice volume/code 0 sent as 0
(was defaulted to 80/1 on the wire), LAN status query survives a
controller without the private transports API. APK asset census
shipped as docs/APK-SCOPE-INVENTORY.csv and recounted by the
coverage generator (655/662/664 verified; H1880 in census both
versions, B5023 absent and outside required counts). Current
coverage counts are in the note above and
[docs/COVERAGE-MATRIX.md](docs/COVERAGE-MATRIX.md).

Version 0.6.7: reconciliation release. Support docs corrected against
the code (H5089/H60B0 wording in SUPPORT/inventory/ledger now matches
the wired entities), a generated APK-backed coverage matrix
([docs/COVERAGE-MATRIX.md](docs/COVERAGE-MATRIX.md), SKU+capability,
counts pinned by tests), per-device routing override polling fixed
(a Cloud only override under a Local only entry is now polled as well
as controllable), and adversarial routing-boundary tests. Coverage:
655 catalogue SKUs in 7.6.21 APK assets (662 in 7.7.10, 664 union;
reported from asset evidence, SKU totals are not support totals);
577 known model tokens (576 SKUs); 153 evidenced-wired live models;
396 catalogue-derived basic light profiles; 27 evidenced models with
no live local path; 1 hardware-verified model (H613E). (Those are
the counts at 0.6.7; current counts are in the note above.)

Version 0.6.6: APK-traced gap batch. H619Z explicit profile, H6022 LAN
matrix scenes + music presets with entity services, H601F cloud zones,
H5089 total-switch/night-light/child-lock, H60B0 music preset select,
appliance bean entities (H7161/H7133/H7130/H7145/H7151/H7140/kettle DIY),
fan MAC+1 identity, lifecycle setup-failure cleanup, sensor/gateway
boundary registry, APK pure grammars (leak sub-device parsers, gateway
enumeration, H5901, H5127/H5129, H5089 wake/sleep, H6138) —
builders/parsers only, no live gateway/leak/pool/timer acquisition
and no entities from them. APK model count: 655 SKUs in 7.6.21
assets (662 in 7.7.10, 664 union; catalogue presence is not local
protocol evidence, SKU totals are not support totals); staging
names 573/655.
Hardware-unproven except H613E.

Version 0.6.5: the two primary connection modes above
(Automatic local-first with configured-cloud backup and no
second fallback toggle; Local only with bounded startup
discovery then zero cloud control/polling/downloads, enforced
at the cloud request boundary in tests), conservative
migration for older entries, R5112 dual-probe sensor dispatch,
and experimental H1232/H1252 ceiling segment/zone frames
(H1252 main/ring switches and masked Kelvin; state optimistic,
no readback claimed). Everything else is source-derived or catalogue-derived and
hardware-unproven by this project. (Coverage counts for the
current release are in the note above and
[docs/COVERAGE-MATRIX.md](docs/COVERAGE-MATRIX.md).)

## What is in this release

Not all Govee products. Support is per model and per transport;
see [docs/SUPPORT.md](docs/SUPPORT.md).

- Local Bluetooth control and passive Bluetooth sensor reading
- Local LAN control for lights with LAN Control enabled in the
  Govee Home app
- Lights with brightness, colour, colour temperature, scenes,
  segments, music and DreamView where the model supports them
- Sensors, binary sensors, switches, numbers, selects and events
  where the model reports them
- Appliance entities where a local path is known
- Cloud lane: capability-based devices from the Govee
  Developer API — lights (on/off, brightness, colour, colour
  temperature, scenes/work modes where reported) and generic
  switch/number/select/sensor entities from reported capabilities,
  with rate-limit-aware polling and re-authentication if the key
  is rejected. Setting a static colour after a scene stops
  showing that scene as active (the last scene is kept as
  history); brightness-only changes keep a scene active, and
  cloud-accepted state is shown as assumed until a report
  confirms it
- Smart plugs incl. H5160/H5161 three-outlet strips (source-derived);
  plug pairing waits for confirmed authentication, credentials are
  stored only in the config entry and never logged (see
  [docs/PAIRING.md](docs/PAIRING.md)). Community ports wired in
  0.5.0, each gated to exactly the evidenced models: H5083
  encrypted BLE session, H5086 electric notifications (encrypted
  or plaintext, incl. power factor), plug advertisement on/off
  state, H7101/H7111 fan speed, and H60B0 bottom-zone colour
  temperature / top-zone ripple flow speed / top, side and bottom
  sub-light switches; H60B0 also has an onboard music preset select
  (built-in microphone, 0.6.6; not phone-audio music mode) (see
  [docs/SOURCE-INVENTORY.md](docs/SOURCE-INVENTORY.md))
- LAN scenes incl. parameter-less scenes through the real LAN helper.
  The scene library is cache-only by default: nothing downloads at
  startup or during local control. Downloading is explicit and
  one-shot — check "Download/refresh scene library now" in the LAN
  device's options and save; scenes are then cached and work
  offline. Without a cache, basic LAN control still works and
  scenes are simply unavailable
- Diagnostics (API key, IPs, device ids and plug credential redacted,
  active route/fallback reason reported)
- An Effect Studio sidebar panel in fallback form only: the packaged
  editor frontend is not included, so the fallback element loads.
  Saved custom effects can still be applied with the
  `apply_custom_effect` action where the model supports them

## What is not in this release yet

- Leak-detector alerts (not in the Govee Developer API — not promised)
- Cameras (no proven Govee security/IP camera path found)
- Silent cloud use of any kind: cloud is used only as Automatic
  backup (or Cloud only), Local only devices get no cloud
  control/polling/downloads after bounded startup discovery,
  and diagnostics report the active route and reason per device
- Any promise that a specific model is hardware-proven, beyond
  the one recorded case (H613E, RGB + 5000 K). Support is per
  model and per transport, and the matrix is still being built
  from real-device reports; the rest is unit-tested offline
  with fake transports. Owners with real hardware: please follow
  [docs/HARDWARE-TEST.md](docs/HARDWARE-TEST.md) and report the
  exact model, transport, and what worked or failed

## Install with the Marketplace

1. In Home Assistant, open the **Marketplace**.
2. Open the **⋮** menu and choose **Custom repositories**.
3. Add `https://github.com/krisrice1990-alt/govee-connect` with
   type **Integration**.
4. Find **Govee Connect**, download it, and restart Home Assistant.
5. Go to **Settings → Devices & Services → Add Integration** and
   search for **Govee Connect**.

For LAN lights, first enable **LAN Control** for the device in the
Govee Home app (device settings). For Bluetooth, the device must be
in range of the Home Assistant host or a Bluetooth proxy.

For cloud devices, add the integration again and choose
**Cloud — Govee API key**. Get a key in the Govee Home app
(About → Apply for API Key). Warning: asking Govee for a new API
key cancels older keys. The key is stored only in Home Assistant
and hidden in diagnostics.

## Brand images

The four brand PNGs are included release assets, at exactly these
paths and sizes:

- `custom_components/govee_connect/brand/icon.png` (256×256)
- `custom_components/govee_connect/brand/icon@2x.png` (512×512)
- `custom_components/govee_connect/brand/logo.png` (256×128)
- `custom_components/govee_connect/brand/logo@2x.png` (512×256)

All four files are tracked in this revision and included in archives
built from it. They are display-only, not device-control dependencies.
Packaging tests require the complete set and validate PNG dimensions;
missing assets are failures, not skipped tests. Earlier releases remain
unbranded until updated to a revision containing these files.

## Docs

- [Support matrix — listed vs hardware-proven](docs/SUPPORT.md)
- [APK-backed coverage matrix](docs/COVERAGE-MATRIX.md)
- [LAN protocol notes](docs/GOVEE_LAN.md)
- [Bluetooth protocol notes](docs/GOVEE_BLE.md)
- [Bluetooth evidence ledger](docs/BLE_EVIDENCE.md)
- [Upstream porting plan](docs/UPSTREAM_PORTING.md)
- [Routing and connection preferences](docs/ROUTING.md)
- [Plug pairing lifecycle](docs/PAIRING.md)
- [Evidence ledger](docs/EVIDENCE-LEDGER.md)
- [Source/fork inventory](docs/SOURCE-INVENTORY.md)
- [Hardware test checklist](docs/HARDWARE-TEST.md)

## Credits

Built on the Govee Lights (++) foundation and the work of the
Govee Home Assistant community, including govee2mqtt,
govee_ble_lights, homebridge-govee, lasswellt, digital-homesteaders,
Mezzle, virtuald, haileyok, Bluetooth-Devices, Laserology, Jaano,
teh-hippo, and the contributors credited
in the upstream projects. Protocol findings come from the Govee
Home app and real-device testing by community members.

## License

MIT. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Portions derived
from other projects keep their own licence notices in the repository:
[LICENSE.homebridge-govee-MIT](LICENSE.homebridge-govee-MIT) and, in
`custom_components/govee_connect/`, `LICENSE.teh-hippo-MIT`,
`LICENSE.haileyok-MIT`, `LICENSE.virtuald-Apache-2.0`,
`LICENSE.bluetooth-devices-Apache-2.0`, `LICENSE.lasswellt-MIT`,
`LICENSE.digital-homesteaders-MIT` and `LICENSE.mezzle-MIT`.
Per-source licences and what was taken from each are listed in
[docs/SOURCE-INVENTORY.md](docs/SOURCE-INVENTORY.md) and
[docs/UPSTREAM_PORTING.md](docs/UPSTREAM_PORTING.md).
