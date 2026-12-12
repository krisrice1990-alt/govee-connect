# Govee Bluetooth (BLE) notes

Protocol notes for the local Bluetooth path. This is a summary, not a
support list: support is per model and per transport in
[SUPPORT.md](SUPPORT.md), and evidence per family is in
[EVIDENCE-LEDGER.md](EVIDENCE-LEDGER.md) and
[LOCAL-SUPPORT-INVENTORY.md](LOCAL-SUPPORT-INVENTORY.md). Nothing here
is a hardware claim.

## Where the code lives

- `coordinator.py` (+ `coordinator_*.py` mixins): BLE light
  coordinator, connection lifecycle, state queries and readback.
- `appliance_coordinator.py`: plugs and appliances, including the
  secret-key pairing flow in [PAIRING.md](PAIRING.md).
- `passive_sensor_coordinator.py`, `sensor_protocol.py`,
  `sensor_family_protocol.py`: passive advertisement sensors.
- `const.py`: per-model profiles. A profile states which commands a
  model may be sent; models without an evidenced grammar for a
  feature do not get that feature.
- `transport.py`: GATT UUIDs and the write/read characteristics.
- `plug_protocol.py`, `appliance_family_protocol.py`,
  `community_ports_protocol.py`, `generated_protocol/`: frame
  builders/parsers per family.

## GATT characteristics

| Role | UUID |
|---|---|
| Service | `00010203-0405-0607-0809-0a0b0c0d1910` |
| Write | `00010203-0405-0607-0809-0a0b0c0d2b11` |
| Read/notify | `00010203-0405-0607-0809-0a0b0c0d2b10` |
| Encryption handshake (models that use it) | `00010203-0405-0607-0809-0a0b0c0d2b12` |

Some models use the alternate write characteristic or an encrypted
session; that is stated in the model profile, not assumed for all
models. H5083 plugs run an encrypted V1 session; other plug models
use plain frames behind the secret-key gate (see PAIRING.md).

## Frame shape (common envelope)

Most connected families use a 20-byte frame:

```
byte 0      pro byte: 0x33 write, 0xAA read/query, 0xEE notification
byte 1      command/domain byte
bytes 2-18  payload, zero-padded
byte 19     XOR checksum of bytes 0-18
```

This envelope is not universal. Segment/scene/music grammars,
appliance mode frames, encrypted sessions and advertisement layouts
differ per family; the exact layout for each is in the protocol
module named above and in the inventory. Do not reuse one family's
frame for another model on name similarity.

## Behaviour rules

- Commands are sent only where the model profile evidences that
  command grammar. Unsupported commands are refused, not translated
  into a different action.
- A completed GATT write is not confirmation. Where a model has an
  acknowledgement or readback, state follows that; an unconfirmed
  write is reported as unconfirmed/unknown, not as success.
- Connections are per device and idle-disconnect; the next command
  reconnects. A Bluetooth proxy (ESPHome or similar) is a different
  transport from the host adapter for testing purposes.
- Passive sensors are read from advertisements without connecting.
  Gateway-bound sub-sensor frames (H5107 status/warning, pool
  sensors) have parsers but no live local caller; they are not
  presented as live readings.
- Pairing a plug may stop the Govee app controlling it over
  Bluetooth (verified for H5083, may apply to other plug models).
  See PAIRING.md before pairing.
