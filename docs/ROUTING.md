# Connection routing: Automatic / Local only / Cloud only

Version 0.6.6. Govee Connect prefers local control. Cloud is optional: local setup and
control never require an API key, and configuring cloud never silently
turns it into the command path.

## One verified device, one entity set

When a cloud account device is **verified-identical** to a local
device, there is one device and one set of entities (the local set;
existing entity/device unique IDs do not change). The cloud copy's
entities are suppressed, and commands from the single entity route
through `UnifiedDeviceRouter` (`routing.py`, wired in
`unified_routing.py`) to the local adapter (LAN or Bluetooth) or the
cloud adapter, per operation and per that device's connection
preference. If a device later stops being merged (local entry
removed, link removed), its cloud entities become available again with
the same unique IDs as before.

Identity is verified only (`routing.same_device`):

- A LAN entry stores the Govee device id the device itself reported in
  its LAN scan response. That is the same identifier namespace as the
  cloud account's device id, so a match is a verified identity and
  merges automatically.
- A Bluetooth entry's id is a BLE MAC, which is **not** proven
  interchangeable with a cloud/LAN id. Look-alike ids never merge, and
  matching model/SKU or name never merges. A Bluetooth device merges
  only when the user confirms the link in the cloud entry options
  ("Same physical device as: …"), which is stored as an explicit
  verified mapping.
- An unmerged look-alike duplicate keeps the previous behaviour:
  local wins and the cloud copy is skipped, unless cloud backup
  applies for that device, in which case a separately labelled
  "Cloud fallback" entity is created as an explicit target. That
  labelled entity is not automatic failover; automatic failover is
  the merged single-entity path above.

Cloud-only devices keep their cloud entities and IDs unchanged.
Local-only devices keep their local entities and direct local command
path unchanged.

## Two primary modes, plus an advanced override (per device)

Each device has its own connection preference: **Automatic**,
**Local only**, or **Cloud only**. Set it per device in the cloud
entry options (Settings → Devices & services → Govee Connect cloud →
Configure: one preference field per account device, plus the verified
link picker), or on a local entry's own options. A device with no
explicit per-device setting inherits the cloud entry's global
preference — which is what entries created before per-device settings
already store, so migration is automatic and changes no IDs. Entries
with nothing stored default to **Automatic**.

- **Automatic (recommended)** — prefer a proven healthy local route
  (LAN, then Bluetooth, per operation/capability). A configured
  cloud account is the backup; there is no second fallback toggle.
  With no cloud account configured, Automatic is purely local and
  setup/control need no account or API key.
- **Local only** — if a cloud account is configured, one bounded
  read-only discovery (device inventory, 30 s cap) runs at
  startup/reload so devices can be identified and merged; the
  gate then closes on success, failure, timeout or cancellation.
  After that: zero cloud control, zero periodic state/inventory
  polling and zero downloads for that device, on every path
  (entities, services, scene/effect requests, explicit refresh).
  A cloud-*only* device under Local only is shown unavailable
  instead of being cloud-polled. Discovery failure (auth, rate
  limit, offline, timeout) is recorded in diagnostics and never
  blocks local control.
- **Cloud only (advanced)** — cloud control for **that device only**; every other
  device keeps its own setting. Local is never used as a silent
  fallback for that device: if cloud is not configured or unusable,
  the command fails with that reason. The single (local) entity set
  remains; its commands go via cloud.

**Migration is conservative.** Entries created before 0.6.5 keep
their stored setting exactly: an old Automatic entry with cloud
fallback off (or unset) does not gain cloud backup silently —
diagnostics flag it as migration-restricted — until the user
saves the cloud options once, which confirms the new Automatic
meaning. Local only entries are never reset. New cloud entries
store the new semantics directly and have no fallback toggle.

## Route selection, hysteresis, backoff

`custom_components/govee_connect/routing.py` is the pure routing core;
`unified_routing.py` is the live registry/adapters and
`cloud_coordinator.py` owns merge partition, per-device preference
resolution and the cloud adapter. Entity command paths (BLE light,
LAN light, switches, appliance controls, cloud entities) dispatch
through the router whenever a device is merged or set to Cloud only;
otherwise the existing direct local path runs unchanged.

- Routes are chosen **per operation/capability**, not per SKU. A route
  counts only when it is available, supports that operation, and is
  not in failure backoff.
- A failing route backs off exponentially (capped) before retry; a
  working route is kept for a short minimum dwell instead of flapping
  the moment a preferred route reappears. A failed current route loses
  dwell protection immediately.
- A merged entity stays available when local is down but an enabled
  cloud route can take the command (Automatic with cloud backup,
  or Cloud only). Local only never makes an entity available
  via cloud.
- Every decision carries a human reason (e.g. `LAN`,
  `Cloud backup: Bluetooth attempt outcome was rejected`,
  `Local only: cloud device control is prohibited`). Diagnostics
  report the live `connection_preference`, `active_route`,
  `route_reason`, `fallback_reason`, last outcome/attempts, route
  availability and state provenance per device, with no device ids or
  secrets.

## Backup safety: uncertain outcomes are never blindly resent

A timeout can mean the command was applied and only the reply was
lost. Production adapters classify every attempt as
**definitely-not-sent** (validation/gated-feature/auth refusals before
dispatch, Local only refusal), **rejected** (cloud auth/rate-limit/
HTTP rejection), **confirmed-applied** (transport accepted the
command), or **uncertain** (timeout/link failure after possible
dispatch, cloud network failure).

- Definitely-not-sent and rejected commands may be tried via another
  transport, still under the device's preference (Local only never
  falls back to cloud; Cloud only never falls back to local).
- Confirmed-applied commands are never resent.
- Uncertain **non-idempotent** commands — appliance start, heating,
  timer, toggle, relative adjustment — are **never** resent through
  another transport. The error surfaces and state must be reconciled
  by readback. Appliance power-on/mode, heating setpoints and
  timer/delay/keep-warm controls are classified accordingly in the
  entity command paths.
- Uncertain **idempotent absolute** commands (set power off, set
  brightness to 50) may be retried via the other transport, because
  applying them twice has the same result as once.
- A non-idempotent command kind cannot be declared idempotent in code;
  that declaration is exactly how an unsafe resend would sneak in.
- Optimistic/cloud-accepted state is recorded as unconfirmed
  provenance only; it never masks a failure as confirmed state.

## State freshness and provenance

State observations carry source, timestamp and confirmed/unconfirmed
provenance, merged per key in the device's router. A confirmed local
result is recorded when a routed local command succeeds. Cloud polls
are stamped at request time and merged through the same store, and an
unconfirmed poll inside the confirmed-state protection window (120 s)
never overwrites a confirmed local value — so a delayed cloud poll
carrying the pre-command value cannot undo a newer confirmed local
result. After the window a newer poll wins again, so genuine external
changes are not masked forever. Equal-age data does not flap, and
confirmed beats unconfirmed at equal age.

Active colour domain (RGB vs colour temperature) and active
scene/static mode are tracked as explicit provenance, separate
from the retained historical values. An accepted static colour
command supersedes a prior scene's active presentation without
sending any scene-off value; the last scene stays recorded as
history. Brightness-only changes do not end a scene. The local
effect clear/off selector is static mode, not a scene selection,
in commands and reports alike. Effect-name normalisation is one
shared implementation (`effect_names.py`) used by the selector,
the Bluetooth and LAN lights and this routing state, so every
accepted clear/off alias (case, surrounding quotes, whitespace)
means the same thing on every path. A typed definitely-not-sent
local failure keeps that classification through the Bluetooth
entity, so it does not note a clear/static expectation or block
a backup route the way an uncertain outcome does. A command expectation is shown
as assumed/unconfirmed until a report reconciles it or a newer
opposite-mode command/report supersedes it; superseded targets
(including the synthetic colour-domain target after a scene)
are retired without being marked confirmed, so they cannot keep
an entity assumed. A first report that only shows retained scene
and colour values together leaves the active mode unknown rather
than guessing.

## What is implemented vs labelled remainder

Implemented and tested (`tests/test_routing.py`,
`tests/test_unified_routing.py`, using production coordinators,
entities and adapters with fake transports):

- Unified single-entity routing for verified-identical devices:
  cloud entities suppressed/merged into the local entity set,
  commands routed per operation via `RouteSelector`, existing
  entity/device unique IDs preserved across merge/unmerge, cloud-only
  and local-only devices unchanged.
- Per-device Automatic/Local only/Cloud only preferences (cloud-entry
  device picker + local-entry options), migrating the existing
  per-cloud-entry preference as the per-device default; Local only
  sends zero cloud commands (and merged devices are not cloud-polled),
  Cloud only sends zero local commands and affects only that device.
- Safe fallback in the real command path: all four outcomes
  classified by production adapters, uncertain unsafe commands never
  double-execute, idempotent commands may fall back, hysteresis and
  exponential backoff retained.
- End-to-end state provenance: stale cloud polls do not overwrite
  newer confirmed local results through the production coordinator;
  availability, active route and fallback reason in diagnostics come
  from the live router.
- Verified identity only: LAN device-id merge, user-confirmed
  Bluetooth link merge, look-alikes and SKU/name matches never merge.

Labelled remainder — **not** implemented yet, and not claimed:

- Hardware proof: routing is unit-tested offline with fake
  transports; no claim is made that any specific device has been
  failover-tested on hardware, and merged LAN/BLE + cloud behaviour
  on a real account still needs a live check.
- Routed LAN commands do not apply software fades/transitions (the
  unrouted LAN path still does); segment lights and other
  local-only extras remain local-only operations.

## 0.5.1 correctness fixes

- Retained entities read a common per-device state projection
  (local reports, cloud observations, labelled unconfirmed command
  expectations); a successful cloud command updates the visible
  local entity, and stale cloud polls do not overwrite newer local
  state.
- A local send with no acknowledgement is `sent_unconfirmed`, never
  `confirmed_applied`. Only explicit ack/readback confirms.
- Cloud only is enforced at shared local write boundaries
  (Bluetooth command/effect writes, LAN writes, appliance writes,
  secondary controls): zero local command writes. Passive status
  queries are separate.
- One dispatch can try every verified local transport (LAN and
  Bluetooth) before configured cloud backup.
- Exception type or message text never proves a command was not
  sent; only typed pre-send failures allow fallback of unsafe
  commands.

## 0.5.2 correctness fixes

- Every transport adapter states exactly which commands it can
  send. A command outside that grammar is rejected before any
  write; it is never turned into a different action.
- Appliance and plug power reports feed the common state
  projection, per outlet where outlets exist. A cloud target no
  longer stays stuck after local state recovers.
- Fresh local reports count even when the value is unchanged.
  Cached re-emissions and replies to queries sent before a
  command do not overwrite newer state.
