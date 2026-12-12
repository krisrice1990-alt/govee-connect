# Govee Connect for Home Assistant

One Home Assistant integration for Govee devices.

**Local first, cloud second.** Devices that can work locally use
local control — Bluetooth or LAN — with no Govee account. Devices
with no local path can use the cloud lane: an optional Govee
Developer API key (never your account password). Every device is
labelled Local or Cloud. If a device can do both, local wins and
the cloud copy is skipped, unless you turn on cloud fallback in
the cloud entry's options — then it is labelled Cloud fallback.
This is checked continuously, not just at setup: if you add a
local device later, its cloud copy yields; devices newly added to
your Govee account are picked up on a periodic refresh. Cloud
fallback means a separately labelled cloud entity for a device
that also exists locally — it is not automatic command failover;
commands go to whichever entity you or an automation targets.
Cloud is never silent.

> **Beta — incomplete.** This is a work in progress published for
> testing. Catalog entries and parser tests do not prove a model
> works on real hardware. If you try it, please report your exact
> model, how it connects (Bluetooth or LAN), and what worked or
> failed, with debug logs if you can.

## What is in this release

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
  is rejected
- Smart plugs incl. H5160/H5161 three-outlet strips (source-derived);
  plug pairing waits for confirmed authentication, credentials are
  stored only in the config entry and never logged (see
  [docs/PAIRING.md](docs/PAIRING.md))
- LAN scenes incl. parameter-less scenes through the real LAN helper
- Diagnostics (API key, IPs, device ids and plug credential redacted,
  active route/fallback reason reported) and an effects editor

## What is not in this release yet

- Leak-detector alerts (not in the Govee Developer API — not promised)
- Cameras (no proven Govee security/IP camera path found)
- One unified entity with silent automatic failover across transports
  (routing engine and preferences exist; labelled cloud fallback
  remains an explicit target — see docs/ROUTING.md)
- Any promise that a specific model is hardware-proven. Support is
  per model and per transport, and the matrix is still being built
  from real-device reports.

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

## Credits

Built on the Govee Lights (++) foundation and the work of the
Govee Home Assistant community, including govee2mqtt,
govee_ble_lights, homebridge-govee, and the contributors credited
in the upstream projects. Protocol findings come from the Govee
Home app and real-device testing by community members.

## License

MIT. See [LICENSE](LICENSE). Portions derived from homebridge-govee
and teh-hippo's work keep their MIT notices in the repository.
