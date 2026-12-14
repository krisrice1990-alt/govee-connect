# R1 fix report — 82657bd readiness review

Worked only in `~/workspace/govee-review/82657bd-children/r1` (copy of
`82657bd-fix`, baseline 1359 tests, no `inputs/`). No push, install,
live HA, real valve, or public valve controls. Evidence zip sha256
verified `7b9070ce…a952` as given.

## R1 — H6057 `light_switch` missing from routed switch capabilities

Root cause confirmed: `switch.py` `_BOOLEAN_CONTROLS` omitted
`light_switch`, so `_switch_command_supported` rejected operation
`switch_light_switch` (instance `light_switch`, value 0/1) and the
unified router refused the public entity action in linked
configurations despite the H6057 profile exposing the control and the
direct local callback working with fresh AA30 readback.

Fix (exact, no broadening): added `"light_switch"` to
`_BOOLEAN_CONTROLS` in `custom_components/govee_connect/switch.py`.
The existing exact grammar now applies unchanged: operation must be
`switch_light_switch`, kind ABSOLUTE, instance exactly
`light_switch`, value int 0/1 (bool/string/float refused), confirmed
state must agree, no power/brightness/rgb/kelvin/effect payload, and
the caller adapter still claims only the exact captured command.
Profile qualification and the coordinator's fresh native-readback
requirement are untouched (below the coordinator boundary the entity
still calls `async_set_boolean_control("light_switch", enabled)`).
No arbitrary switch names are allowed.

Sibling audit: every boolean control exposed by any profile was
enumerated from the real `MODEL_PROFILES` (467 SKUs) plus
`UNSUPPORTED_PROFILE`, dynamically resolved H6102 profiles
(gradual/limit), and `low_blue_light` via `supports_low_blue_light`.
Exposed union = {gradual, limit, power_off_memory, panel_enabled,
ring_enabled, left_bar_enabled, right_bar_enabled, low_blue_light,
light_switch}. `light_switch` was the **only** omission; no other
omissions found, so no other production change was needed.

## Secondary — negative music ACK error presentation

`GoveeDeviceMusicEffectSelect.async_select_option` in
`custom_components/govee_connect/select.py` now also wraps
`RuntimeError` (the sequence writer's negative device-music upload
ACK surface) into the localized `device_command_failed`
HomeAssistantError. Only that path: other select entities are
unchanged (scope-guarded by test). Selection state is unchanged on
rejection (coordinator only records the effect after ACK; entity
`current_option` still shows the previously accepted effect).

## Files changed

- `custom_components/govee_connect/switch.py` — +1 line
  (`"light_switch"` in `_BOOLEAN_CONTROLS`).
- `custom_components/govee_connect/select.py` — +`RuntimeError` in
  the device-music select exception tuple only.
- `tests/test_r1_82657bd.py` — new, 7 tests.
- `REPORT-R1-82657BD.md` — this report.

## Tests added (`tests/test_r1_82657bd.py`, 7)

Real production switch/routing/unified_routing via the S1 harness,
real select via the R146 harness, real profiles via the gcp064 const
harness; recording fakes at the coordinator/transport boundary only.

1. `test_local_only_linked_turn_on_off_no_cloud` — public entity
   `async_turn_on`/`async_turn_off` through the actual
   UnifiedDeviceRouter in a linked (merged cloud) LOCAL_ONLY config;
   local calls exactly `[("light_switch", True), ("light_switch",
   False)]`; zero cloud control calls, zero LAN/BLE-light/appliance
   writes.
2. `test_automatic_linked_turn_on_off` — same through linked
   AUTOMATIC config; local route sends, no cloud command.
3. `test_invalid_instance_value_zero_write_refusals` — production
   caller adapter refuses (supports=False, execute raises
   DEFINITELY_NOT_SENT, zero writes) for wrong instance, neighbouring
   / arbitrary control names, values 2/-1/True/"1"/1.0, opposite
   value, disagreeing confirmed state, TOGGLE kind, and extra
   power/brightness payload.
4. `test_all_profiles_exposed_controls_routed` — table-driven audit
   over all 467 MODEL_PROFILES + unsupported + dynamic H6102
   profiles: every exposed boolean control (incl. low_blue_light)
   must pass `_switch_command_supported` for exact value 0 and 1, or
   be in `DOCUMENTED_REFUSED` with a reason (empty today); whitelist
   must equal exposed union minus documented refusals, so neither an
   omission nor an arbitrary extra can recur silently.
5. `test_arbitrary_switch_names_refused` — `switch_`, `switch_power`,
   `switch_light`, `switch_light_switch_extra`, bare `light_switch`
   all refused.
6. `test_negative_ack_runtime_error_wrapped_selection_unchanged` —
   RuntimeError from the music setter surfaces as localized
   `device_command_failed`, not RuntimeError; selection unchanged.
7. `test_runtime_error_not_wrapped_on_other_select_paths` — H60B0
   music select still propagates RuntimeError unwrapped (scope guard).

Regression check: with both production fixes temporarily reverted,
6 of 7 new tests fail (only the scope guard passes); with fixes
restored all 7 pass.

## Suite result

Full suite in this copy: **1366 tests, OK** (1359 baseline + 7 new),
`python3 -m unittest discover -s tests`, ~15.4s. No hardware claim;
coordinator fresh-readback machinery below the recording boundary is
unchanged and covered by existing tests/review evidence.
