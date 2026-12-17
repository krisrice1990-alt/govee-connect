# Batch C — F4 RSSI freshness + F5 connection diagnostics (v0.7.4)

Base: `~/workspace/govee-review/v074-fix/` @ `e56d4a24` (1453 tests OK,
verified before editing). Work tree: `~/workspace/govee-review/v074-batchC/`
only. No push/release/install/live HA/device operation.

## Research / evidence trail

- Review F4/F5 read in full:
  `uncle-2026-12-16/Govee-Connect-v0.7.4-Full-Review-2026-12-16.md` lines 49–61.
- HA contract verified from source, not memory:
  `evidence/review-output/HA2026.12.0-habluetooth-manager.py`
  - `async_register_advertisement_callback(callback, address)` (l.1677):
    fires for every advertisement, once per scanner, including ones
    discarded by source arbitration, before history recording; Apple
    noise pre-filter excluded. Returns unsubscribe.
  - `_scanner_adv_received` (l.1247): advertisement callbacks dispatch
    first (l.1279); identical name/manufacturer/service/UUID payloads
    return at the identical-data short-circuit before discovery
    (`async_register_callback`) dispatch — the F4 starvation mechanism.
    Same-source history timestamp still advances; cross-source weaker
    advertisements may be held by `_should_keep_previous_adv`, so
    manager history alone cannot attribute every proxy.
  - HA component wrapper signature `(hass, callback, address)`,
    single-argument callback, verified against HA contributors
    Bluetooth docs (contributors.home-assistant.io/core/integrations/bluetooth/).
- Version qualification: `manifest.json` declares no minimum HA;
  `hacs.json` declares `homeassistant: 2026.1.0`, which predates the
  2026.12.0 evidence for the every-advertisement API. The API is
  therefore feature-detected, never assumed.
- Sibling audit of every `async_register_callback` user:
  - `sensor.py` RSSI — F4 primary, fixed.
  - `passive_sensor_coordinator.py` — same starvation class **plus** a
    wall-vs-monotonic bug: poll refresh compared `time.time()` to the
    monotonic `service_info.time`, so it always looked stale and
    identical payloads starved passive sensors into unavailability.
    Fixed (below).
  - `coordinator.py` presence/pact — change-driven is correct there:
    pact changes are payload changes; presence expiry is manager
    `async_track_unavailable`. No change.
  - `appliance_coordinator.py` plug advertisement state — identical
    payload = identical state, no freshness expiry tied to it. No change.

## F4 — RSSI freshness (`sensor.py`, `signal_strength.py`)

- `GoveeSignalStrengthSensor` now registers
  `bluetooth.async_register_advertisement_callback(hass, cb, address)`
  when callable: every advertisement, per scanner, pre-arbitration, so
  identical payloads advance freshness and weaker proxies are attributed
  in `receivers`. Unique ID unchanged (`<address>_signal_strength`);
  stale expiry (180 s), write throttle, and invalid-RSSI rejection
  unchanged; no RSSI invented.
- Fallback (API absent): change-driven callback retained, expiry tick
  additionally refreshes from `async_last_service_info` manager history.
  Ingest is timestamp-true (monotonic age), so stale history still
  expires; disclosed via new `advertisement_callback` attribute
  (`every_advertisement` / `change_driven_fallback`). Fallback limitation
  stated in code + README: freshness from the winning source only, no
  every-proxy attribution.
- Tracker: out-of-order/late packet from a receiver no longer regresses
  that receiver's reading or freshness.
- Unload: unsubscribe via `async_on_remove` on both paths (tested).

## F4 sibling — passive poll (`passive_sensor_coordinator.py`)

- Poll refresh now uses `signal_strength.monotonic_age` against
  `time.monotonic()` and stamps `_last_seen_monotonic = now - age`
  (the advertisement's real time, not poll time). Unknown timestamp
  refreshes nothing (previously `seen is None` counted as fresh —
  intentional behaviour change, freshness is never fabricated).

## F5 — GATT connection diagnostics

- New pure module `connection_diagnostics.py` (`GATTConnectionState`):
  connected True only for an owned client with `is_connected is True`;
  False when no session is owned (including idle release); None
  (unknown) when the flag is missing/non-bool/unreadable. Listener
  registry with change-deduped notify. No HA imports, unit-tested.
- `coordinator.py` wiring (ordinary BLE lights): `gatt_connected`,
  `connection_diagnostics()`, `async_add_connection_listener()`;
  notify on connect success, on `_clear_client_state`, and at the end
  of `_disconnect_locked` (covers retained-failed-link). Disconnect
  reasons recorded: `idle_timeout` (idle timer), `intentional`
  (`disconnect()`), `unexpected` (disconnected callback),
  `session_ended` (setup-failure/other clears). Existing
  `last_connected_at`/`last_disconnected_at` reused. No change to
  connect/disconnect behaviour itself.
- `binary_sensor.py`: `GoveeBLEConnectedSensor` — "GATT Connected",
  diagnostic, connectivity device class, stable unique ID
  `<address>_gatt_connected`, exactly one per BLE-light entry setup
  (reload reuses the same ID, no duplicates; tested). `available`
  always True: idle-off and unknown are states, not unavailability.
  Attributes: `session_type=actual_gatt`, `connection_mode`,
  last connect/disconnect, `last_disconnect_reason`,
  `idle_disconnect_is_unavailable=False`. Subscribed to coordinator
  session changes, unsubscribed on unload.
- Scope/limitations disclosed (code + README): LAN/Wi-Fi and cloud get
  neither entity (no real signal field, no BLE GATT session, none
  inferred); passive sensors get Signal Strength only; gateway leaves
  get neither and never inherit gateway RSSI/session (existing
  `measurement_type=gateway_reported` raw Signal annotation retained);
  appliance/gateway/H5199 coordinators do not expose the new entity in
  this batch (ordinary BLE lights only, per F5 wording) — their session
  state is not fabricated anywhere.

## Intentional behaviour changes

1. RSSI sensor receives every advertisement (more callbacks; writes
   still throttled to 30 s, tracker ingest is O(1) per receiver).
2. New `advertisement_callback` attribute on Signal Strength.
3. Passive poll: unknown advertisement timestamp no longer counts as
   fresh; fresh history now actually refreshes (bug fix).
4. New diagnostic binary sensor entity for BLE lights.
5. Coordinator notifies connection listeners on session transitions
   (new registry; existing coordinator listeners untouched).

Entity IDs preserved: Signal Strength unique ID unchanged; light
entities untouched. No existing test deleted or weakened (one
source-shape test initially failed on callback indentation; production
code was restructured to satisfy it, test untouched).

## Tests

New `tests/test_batchc_rssi_connection_v074.py` (11 tests), written
first and run against base production code: **9 failed/errored**
(starvation reproduced at 240 s > 180 s expiry on both primary and
fallback paths, passive poll returned None, F5 entity/module absent);
2 passed (stale-history no-fabrication guard, out-of-order guard
partially covered by selection). Revert-regression check repeated
after implementation by restoring base production files: same
3 failures + 6 errors; restored, green again.

Coverage: identical payloads + advancing timestamps + changing RSSI
fresh for 10 min across two proxies with weaker-proxy attribution;
expiry after packets cease; fallback freshness + disclosure + expiry;
unload unsubscribe + no post-unload ingest; out-of-order packet;
passive poll monotonic refresh + stale-history rejection; session
truth/unknown/idle semantics; listener dedupe/unsubscribe; entity
setup-once/stable-ID/reload; idle-off-not-unavailable; unknown state.

- Before: **1453 tests OK** (base, full discover).
- After: **1464 tests OK** (1453 + 11 new, full discover, ~16 s).
- Note: `tests.test_sensor_entities` alone errors on the untouched
  base too (pre-existing stub order dependence); full discover is the
  canonical run and is green before and after.

## Files changed

- `custom_components/govee_connect/sensor.py`
- `custom_components/govee_connect/signal_strength.py`
- `custom_components/govee_connect/passive_sensor_coordinator.py`
- `custom_components/govee_connect/connection_diagnostics.py` (new)
- `custom_components/govee_connect/coordinator.py`
- `custom_components/govee_connect/binary_sensor.py`
- `README.md` (connection-diagnostics disclosure)
- `tests/test_batchc_rssi_connection_v074.py` (new)
- `REPORT-BATCHC-V074.md` (this file)

Not hardware-proven; no live HA/device verification performed or claimed.
