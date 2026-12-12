# Govee Connect support matrix

Version 0.2.0 beta. **Nothing in this matrix is claimed hardware-proven
by this project yet.** "Listed" means the model or category appears in
upstream catalogues, the Govee app, or protocol research. A row only
becomes "hardware-proven" after it works on a real device in a real
Home Assistant, with the model, transport and date recorded.

## Transport rule

Local first, cloud second. Every device is labelled with how it
connects: **Local — Bluetooth**, **Local — LAN (Wi-Fi)**, or
**Cloud — Govee Developer API**. If a device can do both, local wins
and the cloud copy is skipped, unless the user turns on cloud
fallback in the cloud entry's options (then it is labelled
**Cloud fallback**). Cloud is never silent and never uses a Govee
account password — only an optional Developer API key.

## Categories

| Category | Local path | Cloud path | Proof tier |
|---|---|---|---|
| Wi-Fi lights with LAN Control | LAN whole-light; scenes/segments/music per model where listed | Full capability set where reported | Listed upstream, not proven here |
| Wi-Fi lights without LAN | Matter via Home Assistant's Matter integration (basic), Bluetooth where listed | Full capability set where reported | Listed, not proven here |
| Bluetooth-only lights | Bluetooth, model by model where listed | Not in cloud API | Listed/protocol-derived, not proven here |
| Bluetooth sensors/buttons (thermo/hygro, motion, presence, window, vibration, pressure, buttons, meat probes, CO2/AQI) | Passive Bluetooth advertisements where listed | Gateway/Wi-Fi models only where reported | Listed upstream, not proven here |
| Smart plugs | Bluetooth on some listed models (energy on H5086 per community reports); Matter on some | On/off and reported properties | Listed, not proven here |
| Fans, heaters, purifiers, humidifiers, dehumidifiers | Bluetooth power on some listed appliance models; Matter on some | Capability-based control where reported | Listed, not proven here |
| Kettles, ice makers, diffusers | Bluetooth power/temperature on some listed models | Capability-based where reported; ice-maker capability dump still needed | Listed, not proven here |
| Thermometers/hygrometers (Wi-Fi/gateway), pool thermometer | Bluetooth models listed | Where reported by the API | Listed, not proven here |
| Water-leak detectors and hubs | No local path proven | Leak alerts are **not** in the Developer API — not promised | Unproven; do not rely on it |
| Sprinkler/water timer (e.g. H5901) | No local path proven | Capability unknown; needs a real account dump | Unproven |
| Cameras | No proven Govee security/IP camera found (TV colour cameras are not cameras) | None found | Unsupported until a model/path exists |
| Matter models | Use Home Assistant's Matter integration for basic control; Govee extras via LAN/cloud where available | Extras where reported | Listed; Matter support varies by hardware revision, not just model |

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
reports only.
