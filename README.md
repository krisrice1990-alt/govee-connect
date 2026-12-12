# Govee Connect for Home Assistant

One Home Assistant integration for Govee devices.

**Local first, cloud second.** Version 0.6.4 beta. Devices that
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
preference: **Automatic** (prefer local; cloud backup only if
you also turn on cloud fallback), **Local only** (never send
cloud commands to that device), or **Cloud only** (cloud control
for that device only; every other device keeps its own setting).
Set it per device in the cloud entry's options, or on a local
entry's own options. An unmerged look-alike keeps the older
behaviour: local wins and the cloud copy is skipped, unless
cloud fallback is on, in which case it gets a separately
labelled Cloud fallback entity. Uncertain commands (a timeout
where the command may already have landed) are never blindly
resent through another transport. This is reconciled
continuously, not just at setup, and devices newly added to
your Govee account are picked up on a periodic refresh. Cloud
is never silent. See [docs/ROUTING.md](docs/ROUTING.md).

> **Beta — incomplete.** This is a work in progress published for
> testing. Catalog entries and parser tests do not prove a model
> works on real hardware. If you try it, please report your exact
> model, how it connects (Bluetooth or LAN), and what worked or
> failed, with debug logs if you can.

Version 0.6.4 is a maintenance release: effect-name
normalisation is now one shared implementation used by the
effect selector, Bluetooth and LAN lights, and routing state,
so the clear/off selector is recognised in the same aliases
everywhere, including direct and routed LAN clear; a clear the
serializer cannot build is refused before any write, and a
definitely-not-sent outcome (for example a Cloud only refusal)
no longer clears the active scene in the projection. The
H618C profile now uses the sibling-inherited H617A scene
catalogue instead of naming a catalogue file that is not
shipped, which previously broke the scene import. Production-
path tests join the real clear selector, serializers,
recording transports and state projection, with added
causality/provenance regression coverage. It is still beta
and hardware-unproven, and the brand PNG packaging gap below
is unchanged.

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
  state, H7101/H7111 fan speed, and H60B0 native colour
  temperature / ripple flow speed / top, side and bottom
  sub-light switches (see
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
- Silent cloud use of any kind: cloud backup for a merged device
  needs cloud fallback turned on, Local only devices never get
  cloud commands, and diagnostics report the active route and
  fallback reason per device
- Any promise that a specific model is hardware-proven. Support is
  per model and per transport, and the matrix is still being built
  from real-device reports. Nothing in 0.6.0 — unified routing,
  the community ports, the plug strips — has been proven on real
  hardware by this project yet; it is unit-tested offline with
  fake transports. Owners with real hardware: please follow
  [docs/HARDWARE-TEST.md](docs/HARDWARE-TEST.md) and report the
  exact model, transport, and what worked or failed

## Install with HACS

1. In Home Assistant, open **HACS**.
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

## Brand images — known packaging gap

The four brand PNGs are intended release assets, at exactly these
paths and sizes:

- `custom_components/govee_connect/brand/icon.png` (256×256)
- `custom_components/govee_connect/brand/icon@2x.png` (512×512)
- `custom_components/govee_connect/brand/logo.png` (256×128)
- `custom_components/govee_connect/brand/logo@2x.png` (512×256)

They exist in local staging but are currently absent from the GitHub
checkout: the snapshot push route used for this repository is
UTF-8-only and cannot push binary files. Until they are added by
manual web upload (GitHub web UI upload into
`custom_components/govee_connect/brand/`) or by a normal git
commit/push from a clone that has them, a fresh GitHub checkout, a
HACS download, and any ZIP built from that checkout will not contain
them, so Home Assistant and HACS show default/no brand icon or logo
instead of Govee Connect branding. The integration loads without
them — brand images are display-only and no code depends on them —
but do not describe a checkout or ZIP as containing the brand assets
until a fresh checkout and the distributed ZIP have been checked and
all four files are actually there. When they are uploaded, this
section and the packaging contract test
(`tests/test_packaging.py`) must be updated in the same change.

## Docs

- [Support matrix — listed vs hardware-proven](docs/SUPPORT.md)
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
