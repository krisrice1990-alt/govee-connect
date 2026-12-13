# Final batch B — AWS IoT (H5192/H5194) + Matter (H601F) + H5081

Base: copy of `blocked-routes-final` (head b8061b61 tree),
baseline re-verified 1097/1097 in this copy before edits.
**Suite after: 1109 ran, 1109 passed, 0 skipped** (+12 new).
Local only: no push/install/live HA/Drive, no real account
connection, no credentials, no invented frames/topics/endpoints.
Proof not gated (user 2026-12-13); untraced transport was.

## AWS IoT meat probes H5192/H5194 — skeleton coded, live account transport scope-blocked

Evidence checked: `meat_probe_protocol.py` + batch A report,
`blocked_routes.py`, `const.WORKER_C_RESOLVED_ROUTES_20261213`,
`sensor_family_protocol` boundaries, uncle
`uncle-2026-12-13/5b22814/` (all files; queue/coverage rows are
classification only — "account-MQTT/AWS claims are not direct BLE
and do not count as local support"), coverage inputs.

Evidenced: pull-only answers over account AWS IoT ptReal, payload
as base64 blocks in `op.command`; exact frames/registers/
big-endian int16-100/sentinel/pull planner/state tracker already
implemented. NOT evidenced anywhere: endpoint/host, MQTT
publish/subscribe topics, login/token/credential flow, payload
addressing beyond `op.command`, reply correlation, session
parameters. A skeleton with any of those filled in would be
invented, so none is.

Coded instead, mirroring `h5901_valve.GuardedH5901Valve`:
`meat_probe_transport.GuardedMeatProbeRoute` — explicit opt-in,
default-off (refuses before any frame), H5192/H5194-only SKU
gate, one operation in flight, poll sends each exact pull frame
as its own `{"op": {"command": [<base64>]}}` payload (grouping
frames into one list is unevidenced; `concat_command_blocks`
joining one list into one frame is evidenced), inbound payloads
accepted only in that shape (extra keys ignored, never
interpreted), limits write = exact frame + limits readback,
never optimistic. Caller injects async `send_op_command`; no
production caller supplies one, no entity wired, records stay
`completed=False`. `MISSING_AWS_IOT_ARTIFACTS` pins the exact
missing list for the uncle-AI write-up:

1. AWS IoT endpoint/host + port for the Govee account channel.
2. MQTT publish topic (ptReal `op.command`) + subscribe topic,
   incl. device/account addressing in the topic.
3. Account login flow (credential type, token exchange,
   expiry/refresh, storage) — tree's cloud lane is
   Developer-API-key only, no account password by design.
4. Full payload shape beyond `op.command` (addressing fields,
   message ids, timestamps) + reply correlation.
5. Session parameters (client-id rules, QoS, keepalive,
   TLS/auth) as evidenced.
6. Scope decision to accept account credentials at all +
   config-flow/options/repair UX for that lane.

Each must come from a traced capture or pinned-commit source
read. With those, wiring is: implement `send_op_command` +
inbound feed, opt-in config, entities over `MeatProbeState`.

## Matter H601F — delegation coded defensively (labelling only)

Existing patterns: `plug_protocol.matter_routing_decision`
(plug-shaped — defaults would falsely call H601F `local_ble`),
`config_flow.async_step_matter` (points at HA Matter, no entry),
cloud-zone labelling. New `matter_delegation.py`:
`MATTER_ONLY_MODELS={H601F}` with provenance,
`matter_delegation_decision()` → `matter_setup_plus_cloud` /
`matter_existing_plus_cloud`, `create_local_entry=False` always,
guidance naming HA Matter setup + cloud zones (main 6/ring 0–5,
unchanged, capability-gated); no family inference (H601C/H6022/
H5085 → `not_matter_only`). Wired as `govee_matter_local_route`
attribute on cloud entities; Matter setup strings now mention
evidenced cloud capabilities (H601F zones) instead of only
BLE/LAN extras. No Matter transport/commissioning/cluster layout
claimed — that would need a commissioning/endpoint dump, absent
everywhere. Record stays `completed=False` (local route is HA
Matter's job; scope decision, not missing code here).

## H5081 — final check: confirmed cloud-only, nothing to implement

Re-checked tree + `impl-blocked-0.6.8/inputs/` coverage
JSON/MD + uncle 5b22814 queue/coverage CSVs (asset listing only,
"not proof device lacks LAN" in uncle wording, but manual
Wi-Fi-only/no BLE radio + homebridge wiki LAN red/AWS green/BLE
red stand uncontradicted; no LAN row, no BLE package, no Matter
evidence). Capability-gated Developer-API switch + cloud-only
labelling already shipped batch B. Now also recorded in
`matter_delegation.NOT_MATTER_MODELS` so generic Matter guidance
is never offered for it. Only a Developer-API capability dump
from a real H5081 (confirming reported instances) or evidence
contradicting manual/wiki would change this.

## Changed files (vs blocked-routes-final)

New: `custom_components/govee_connect/meat_probe_transport.py`,
`custom_components/govee_connect/matter_delegation.py`,
`tests/test_blocked_final_batchb_v068.py`, this report,
`batchB-final.patch`.
Modified: `blocked_routes.py` (H5192/H601F/H5081 records),
`cloud_entities.py` (Matter attribute), `strings.json` +
`translations/en.json` (Matter step wording, identical).
No count/matrix change: no SKU claimed wired/live.
