# Govee LAN (Wi-Fi) notes

Protocol notes for the local LAN path. LAN Control must be enabled
for the device in the Govee Home app first. Support is per model in
[SUPPORT.md](SUPPORT.md); nothing here is a hardware claim.
Reference: [Govee WLAN Guide](https://app-h5.govee.com/user-manual/wlan-guide).

## Where the code lives

- `lan_coordinator.py`, `lan_coordinator_base.py`: LAN coordinator,
  discovery, polling and command dispatch.
- `lan_light.py`: LAN light entity and segment services.
- `lan_capabilities.py`: per-model LAN capability data.
- `lan_protocol.py`, `lan_ptreal_protocol.py`: segment/scene/music
  ptReal frame layouts.
- `lan_govee_helper.py`: scene library handling. The library is
  cache-only by default; downloading is the explicit one-shot
  "Download/refresh scene library now" LAN option. With no cache,
  basic LAN control still works and scenes are unavailable.
- The `govee-local-api` package (manifest requirement) provides the
  UDP transport and capability data; its model list is not duplicated
  here.

## Network transport

All communication is UDP JSON in a `{"msg": {...}}` envelope. The
device and Home Assistant must be on the same local network segment.

| Port | Direction | Purpose |
|---|---|---|
| 4001 | HA to device | Discovery scan (multicast `239.255.255.250` or unicast) |
| 4002 | device to HA | Scan and status responses |
| 4003 | HA to device | Control commands and state queries |

## Message types

- `scan`: discovery. The response reports the device IP, device id,
  SKU and hardware/software versions. The reported device id is the
  identity used to verify a LAN device against a cloud account
  device (see [ROUTING.md](ROUTING.md)).
- `devStatus`: state query. The response reports on/off, brightness
  (percent), colour and `colorTemInKelvin` (above 0 means
  white-balance mode; 0 means RGB mode).
- `turn`: power on/off (`value` 1 or 0).
- `brightness`: percent 1-100 (0 is turn off, never sent as brightness).
- `colorwc`: RGB colour, or colour temperature in Kelvin sent
  directly (the device does its own white-balance rendering).
- `ptReal`: scene/segment/music payloads as a list of base64-encoded
  20-byte frames. There is no raw-hex wire variant in the evidence;
  hex is an input form only. Per-model acceptance of ptReal
  segments/scenes/music is gated and hardware-unproven.

## Behaviour rules

- An unknown LAN model is added on/off only, with the reason shown.
  Brightness, colour and scenes are not guessed.
- LAN state comes from `devStatus` polling. A device that stops
  responding does not get invented state; the last reported state is
  labelled by its provenance (see ROUTING.md).
- A manually entered IP address is only an address. Identity for
  merging with a cloud device comes from the device id the device
  itself reports, never from the IP or the model name.
- Scene downloads never happen at startup or during local control.
  A failed refresh keeps the previous cache.

H6022: LAN matrix scenes (single/multi) and music presets are
wired over ptReal, gated to H6022 only, via the
`set_h6022_matrix_scene` / `set_h6022_matrix_scene_multi` entity
services and the effect list. Hardware-unproven. LAN music for
every other model remains insufficient-evidence and not exposed.
