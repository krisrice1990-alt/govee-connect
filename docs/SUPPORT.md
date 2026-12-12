# Govee Connect support matrix

Version 0.4.0 beta. **Nothing in this matrix is claimed hardware-proven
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
**Cloud fallback**). The local/cloud split is reconciled
continuously: adding a local device later makes its cloud copy
yield (its entities become unavailable), removing the local device
or enabling fallback brings the cloud copy back, and devices newly
added to the Govee account are discovered on a periodic refresh
(about every 15 minutes) — no reload needed. **Cloud fallback is
not automatic command failover**: it is a separately labelled cloud
entity, and commands go to whichever entity is targeted. Connection
preference (Automatic / Local only / Cloud only) is in the cloud
entry options; Local only refuses cloud device-control commands
(read-only polling for cloud-only devices continues if a cloud entry
exists) and is not a blanket no-internet guarantee — scene-library
downloads are a separate dependency (see ROUTING.md). Diagnostics
report preference, active route and fallback reason. Cloud is
never silent and never uses a Govee
account password — only an optional Developer API key.

## Categories

| Category | Local path | Cloud path | Proof tier |
|---|---|---|---|
| Wi-Fi lights with LAN Control | LAN whole-light; scenes/segments/music per model where listed | Full capability set where reported | Listed upstream, not proven here |
| Wi-Fi lights without LAN | Matter via Home Assistant's Matter integration (basic), Bluetooth where listed | Full capability set where reported | Listed, not proven here |
| Bluetooth-only lights | Bluetooth, model by model where listed | Not in cloud API | Listed/protocol-derived, not proven here |
| Bluetooth sensors/buttons (thermo/hygro, motion, presence, window, vibration, pressure, buttons, meat probes, CO2/AQI) | Passive Bluetooth advertisements where listed, incl. APK-derived H5053/H5111/H5171/H5220 climate; H5107/H5109/H5310/H5127 coordinator/entity wiring done; pool/status/warning/presence-extra frames need a GATT/IoT transport caller (ingest tested, transport not invented). H5129 listed as climate from reference only — APK says Outdoor Motion Sensor, layout unresolved, needs capture (see inventory 1.6) | Gateway/Wi-Fi models only where reported | Source-derived/listed, not proven here |
| Smart plugs | Bluetooth switch H5080/H5082/H5083/H5086/H5089 + H5160/H5161 three-outlet strips (wired 0.4.0, three outlet entities); plug control now waits for confirmed B2 authentication, auth resets every reconnect, credential frames redacted from logs and token persisted in config entry (PAIRING.md) (APK layouts, secret-key handshake); H5086 electric reading (power/voltage/current/energy, units source-derived); H5085 wired over Bluetooth and labelled Matter-preferred (app version-gated intercept); H5089 night-light entity present but unavailable — payload untraced, never guessed; H5081 unsupported locally (no BLE evidence) | On/off and reported properties | Source-derived, not proven here |
| Fans, heaters, purifiers, humidifiers, dehumidifiers | Bluetooth power wired; mode/gear/temperature/humidity/timer/lock layouts implemented in shared family protocol for 54/57 appliance models (mode-control entities wired 0.3.1, gated variants refuse rather than guess); H7106/H7112/H7149 insufficient beyond power | Capability-based control where reported | Source-derived, not proven here |
| Kettles, ice makers, diffusers | Bluetooth power/temperature on some listed models | Capability-based where reported; ice-maker capability dump still needed | Listed, not proven here |
| Thermometers/hygrometers (Wi-Fi/gateway), pool thermometer | Bluetooth models listed | Where reported by the API | Listed, not proven here |
| Water-leak detectors and hubs | **Unsupported locally** — cloud/gateway-only in APK evidence (H5054/H5058/H5059/H5830), no local layout | Leak alerts are **not** in the Developer API — not promised | Unproven; do not rely on it |
| Sprinkler/water timer (e.g. H5901) | No local path proven | Capability unknown; needs a real account dump | Unproven |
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
reports only.

## Source-derived vs physically tested (0.4.0)

Full per-family evidence: [LOCAL-SUPPORT-INVENTORY.md](LOCAL-SUPPORT-INVENTORY.md).
Layouts added in 0.3.0-0.4.0 are **source-derived** from Govee Home decompiled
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
