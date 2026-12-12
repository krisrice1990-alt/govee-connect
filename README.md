# Govee 2.0 for Home Assistant

One Home Assistant integration for Govee devices.

**Local first, cloud second.** Devices that can work locally use
local control — Bluetooth or LAN — with no Govee account. A cloud
lane for devices that have no local path is planned second and is
not in this release yet.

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
- Diagnostics and an effects editor

## What is not in this release yet

- Cloud control for devices with no local path (planned second)
- Matter routing — use Home Assistant's Matter integration for
  Matter models for now
- Any promise that a specific model is hardware-proven. Support is
  per model and per transport, and the matrix is still being built
  from real-device reports.

## Install with HACS

1. In Home Assistant, open **HACS**.
2. Open the **⋮** menu and choose **Custom repositories**.
3. Add `https://github.com/krisrice1990-alt/govee-2.0` with
   type **Integration**.
4. Find **Govee 2.0**, download it, and restart Home Assistant.
5. Go to **Settings → Devices & Services → Add Integration** and
   search for **Govee 2.0**.

For LAN lights, first enable **LAN Control** for the device in the
Govee Home app (device settings). For Bluetooth, the device must be
in range of the Home Assistant host or a Bluetooth proxy.

## Docs

- [LAN protocol notes](docs/GOVEE_LAN.md)
- [Bluetooth protocol notes](docs/GOVEE_BLE.md)
- [Bluetooth evidence ledger](docs/BLE_EVIDENCE.md)
- [Upstream porting plan](docs/UPSTREAM_PORTING.md)

## Credits

Built on the Govee Lights (++) foundation and the work of the
Govee Home Assistant community, including govee2mqtt,
govee_ble_lights, homebridge-govee, and the contributors credited
in the upstream projects. Protocol findings come from the Govee
Home app and real-device testing by community members.

## License

MIT. See [LICENSE](LICENSE). Portions derived from homebridge-govee
and teh-hippo's work keep their MIT notices in the repository.
