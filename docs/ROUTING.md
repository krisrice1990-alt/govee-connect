# Connection routing: Automatic / Local only / Cloud only

Govee Connect prefers local control. Cloud is optional: local setup and
control never require an API key, and configuring cloud never silently
turns it into the command path.

## The three preferences

Set on the cloud entry (Settings → Devices & services → Govee Connect
cloud → Configure), and chosen during cloud setup. Stored in the entry
options as `connection_preference`. Entries created before this option
existed have no stored value and default to **Automatic**; no entity or
device unique IDs change in that migration.

- **Automatic (recommended)** — prefer a proven healthy local route
  (LAN, then Bluetooth, per operation/capability). Configured cloud may
  act as backup only when the user has also enabled cloud fallback;
  having an API key alone does not enable cloud commands as backup.
- **Local only** — cloud device-control commands are prohibited. The
  cloud coordinator refuses control commands with a clear error and
  does not create cloud copies of local devices. Cloud state polling
  for cloud-only devices, if a cloud entry exists, is read-only and is
  not device control; remove the cloud entry to stop it entirely.
- **Cloud only** — cloud control is used explicitly, for cloud-only
  devices or troubleshooting. Local-wins de-duplication does not hide
  cloud devices in this mode. If cloud is not configured, commands
  fail with that reason instead of silently using another route.

**Local only is not a blanket "no internet" guarantee.** It prohibits
cloud *device-control commands*. Separate optional downloads (for
example scene/catalogue libraries fetched when uncached) are not
device control and are documented separately where they occur; they
must be exposed and disable-able on their own, not hidden behind this
preference.

## Route selection, hysteresis, backoff

`custom_components/govee_connect/routing.py` is the pure routing core:

- Routes are chosen **per operation/capability**, not per SKU. A route
  counts only when it is available, supports that operation, and is
  not in failure backoff. LAN may serve ordinary light commands while
  Bluetooth supplies an extra, and a capability no local path supports
  may use cloud when the preference permits it — labelled as such.
- A failing route backs off exponentially (capped) before retry; a
  working route is kept for a short minimum dwell instead of flapping
  the moment a preferred route reappears. A failed current route loses
  dwell protection immediately.
- Every decision carries a human reason (e.g. `LAN`,
  `Cloud backup: LAN unavailable`, `Local only: cloud device control
  is prohibited`). Diagnostics report `connection_preference`,
  `active_route`, `route_reason` and `fallback_reason` for every
  entry, with no device ids or secrets.

## Backup safety: uncertain outcomes are never blindly resent

A timeout can mean the command was applied and only the reply was
lost. Outcomes are classified as **definitely-not-sent**, **rejected**,
**confirmed-applied**, or **uncertain**.

- Definitely-not-sent and rejected commands may be tried via another
  transport.
- Confirmed-applied commands are never resent.
- Uncertain **non-idempotent** commands — appliance start, heating,
  timer, toggle, relative adjustment — must **not** be blindly resent
  through another transport. Reconcile by state readback first.
- Uncertain **idempotent absolute** commands (set power on, set
  brightness to 50) may be retried, because applying them twice has
  the same result as once.
- A non-idempotent command kind cannot be declared idempotent in code;
  that declaration is exactly how an unsafe resend would sneak in.
- Optimistic state is recorded as unconfirmed provenance only; it
  never masks a failure as confirmed state.

## State freshness and provenance

State observations carry source, timestamp and confirmed/unconfirmed
provenance, and are merged per key. A stale cloud poll never
overwrites a newer confirmed local result; equal-age data does not
flap, and confirmed beats unconfirmed at equal age. The cloud
coordinator merges polls this way and exposes
`async_note_confirmed_state(...)` so local lanes can record confirmed
results that later cloud polls cannot undo.

## Device identity

Devices are treated as the same physical device only when identifiers
are genuinely linked: same source + same identifier, a matching
verified identifier, or an explicit verified mapping
(`routing.same_device`). A BLE MAC, a LAN device id and a cloud id are
**not** assumed interchangeable because the strings look alike, and
matching model/SKU or name never merges devices.

## What is implemented vs labelled remainder

Implemented and tested (`tests/test_routing.py`):

- Preference enum, parsing/migration default, per-operation route
  selection with reasons, hysteresis/backoff selector.
- Command outcome classification and the safe-fallback rule above.
- State freshness/provenance merge; cloud polls merge through it.
- Verified-identity mapping helper and its tests.
- Options/config-flow choice stored in entry options (default
  Automatic); cloud coordinator enforces Local only (control refused),
  Cloud only (cloud devices not hidden by local-wins), and Automatic
  (previous local-wins + opt-in labelled fallback behaviour).
- Diagnostics report preference, active route and route/fallback
  reason on cloud, LAN and Bluetooth entries.

Labelled remainder — **not** implemented yet, and not claimed:

- **Unified single-entity failover.** Today local and cloud devices
  are still separate entries/entities; a labelled cloud fallback
  entity is an explicit target, not automatic command failover from a
  local entity. Wiring `RouteSelector` into one entity per verified
  device (preserving existing unique IDs) is the remaining
  architecture step.
- **Live entity merging across entries.** The identity helper decides
  sameness conservatively, but no existing entities/devices are merged
  or migrated automatically; that needs verified mapping data from
  real discovery plus a migration that preserves IDs.
- **Per-device preference.** The preference is per cloud entry today,
  not per device.
- Hardware proof: routing rules are unit-tested offline; no claim is
  made that any specific device has been failover-tested on hardware.
