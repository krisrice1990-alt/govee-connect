# Govee Connect — owner hardware test procedure

Plain step-by-step checks for owners with real devices. Nothing in
this integration is claimed hardware-proven until a check like these
passes on a real device in a real Home Assistant and the result is
recorded with the exact model, firmware, transport and date.

You do not need to do every section. One device, one section, honestly
recorded, is worth more than a quick pass over everything.

## Before you start

- Test **one device at a time**. Note its starting state (on/off,
  colour, settings) so you can put it back afterwards.
- Record the basics first: device model (exact, from the label or the
  Govee app), hardware revision and firmware/software version if the
  app shows them, your Home Assistant version, and the Govee Connect
  version.
- Note the **transport** for every result: Bluetooth direct (HA's own
  adapter), Bluetooth proxy (ESPHome/other), LAN (Wi-Fi), Matter, or
  cloud fallback. A pass on one transport is not a pass on another.
- If you share logs or diagnostics, check them first: never share a
  plug pairing token or a Govee API key. Diagnostics redact them, but
  look before posting. You may blank out MAC addresses if you prefer.
- **Plug pairing warning:** pairing a plug/strip with Home Assistant
  may stop the Govee phone app from controlling it over Bluetooth,
  and re-pairing in the app may stop Home Assistant (verified for
  H5083; may apply to other plug models). Only pair a plug you accept
  that trade-off for. Close the Govee app before pairing/control
  tests — it can hold the device's only Bluetooth connection.
- Use a harmless test load on plugs (a lamp), not anything that must
  not switch.

## Recording table

Copy this table and fill one row per check. "Expected" is what the
step says should happen; "Observed" is what actually happened,
including delays, wrong states, or errors — failures are useful
results, write them down exactly.

| Date | Model | Hardware rev. | Firmware/software | Transport | HA version | Integration version | Test step | Expected | Observed | Pass/Fail | Notes / log reference |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | BLE direct / BLE proxy / LAN / Matter / cloud | | | | | | | |

## H508x smart plugs (H5080/H5082/H5083/H5085/H5086/H5089)

1. **Discovery:** add the device in Home Assistant. Confirm the model
   shown matches the label/app exactly.
2. **Pairing:** follow setup, heeding the pairing warning. Note
   whether the plug flashed, whether you had to press its button, and
   whether pairing completed first try.
3. **Switch on/off:** turn the switch on and off in Home Assistant
   several times. Each time, the physical load and the Home Assistant
   state must agree. Note any delay, any time the state flipped back,
   and any error shown (an unconfirmed write should surface an error
   and show unknown state, never a false on/off).
4. **Two outlets + extras (H5089):** repeat step 3 for each outlet
   separately and both together; check the other outlet is
   unaffected. Then test All outlets, Night light and Child lock;
   record whether physical state and HA state agree and whether
   night-light state appears after a poll. All hardware-unproven.
5. **Electric readings (H5086):** with a known load (e.g. a lamp with
   a printed wattage), compare power/voltage/current/power factor
   against expectation and watch energy increase over at least 10
   minutes. Record the load, firmware, and the readings (some
   firmware encrypts these notifications; both forms should decode).
5b. **H5083 encrypted session:** pairing may need the plug's button
   pressed while Home Assistant retries for up to ~30 seconds —
   record whether that completed, and whether switching still works
   after a reconnect/HA restart without re-pairing.
5c. **Advertisement state (H5080/H5082/H5083/H5086):** with the plug
   disconnected from Home Assistant (e.g. just after an HA restart,
   before switching anything), toggle it from its physical button
   and record whether the Home Assistant state follows.
6. **Reconnect:** unplug the plug for 30 seconds, plug it back in,
   wait a minute, and switch it again. Repeat after restarting Home
   Assistant. No re-pairing should be needed.
7. **App control after pairing:** open the Govee app and try Bluetooth
   control. Record whether it still works — this settles the pairing
   warning for your model.
8. **Repair prompt (optional, deliberate):** only if you accept
   re-pairing afterwards: pair the plug in the Govee app, then try
   switching in Home Assistant. Expect a Repairs prompt ("plug needs
   pairing") with instructions, not silent failure. Then re-pair via
   reauthentication if offered (or remove/re-add) and confirm the
   prompt clears after a successful switch.

## H5160/H5161 three-outlet strips — source-derived, hardware-unproven

These strips are wired from source evidence only. **No real strip has
verified any of this yet**, so every step below is a genuine test,
including basic discovery and pairing.

1. **Discovery/model:** confirm the strip is found and identified as
   H5160 or H5161 (record which, plus hardware/firmware).
2. **Pairing/auth:** pair as a plug (warning above applies). Record
   button presses, flashes, retries.
3. **Each outlet:** switch outlets 1, 2 and 3 on/off individually with
   a lamp; Home Assistant state and the physical outlet must agree
   every time, and the other outlets must not change.
4. **Combinations:** try two outlets on, all three on, all off.
   Record any wrong-outlet or all-outlets behaviour — that would mean
   the outlet bitfield differs from the source layout.
5. **Readback honesty:** if a switch ever shows an error or unknown
   state, record exactly what the physical outlets did.
6. **Reconnect/restart/proxy:** power-cycle the strip, restart Home
   Assistant, and (if you use one) test through a Bluetooth proxy
   versus direct. Record each transport separately.
7. **App control after pairing:** as plug step 7.

## Fans (H7101/H7111) and H60B0 light — community ports, unproven

0. **Fan discovery (MAC+1):** confirm the fan is discovered (it
   advertises on base MAC+1; H7101/H7111 only) and that the device
   identity/address shown is the base address.
1. **Fan speed:** set each gear/speed step 1-12 and record whether
   the fan follows; note the firmware. Oscillation tries the
   captured encrypted session first and falls back to the APK
   frame; record whether it works and the diagnostics
   fan_encrypted_session / fan_plaintext_fallback values.
2. **H60B0:** set bottom-zone colour temperature (2000K, 4000K,
   9000K) and top-zone ripple flow speed; record which zone changes
   for each, plus firmware.
3. **H60B0 sub-lights + music preset:** toggle Top, Side and Bottom
   light switches independently; record which physical zone each
   controls (the side switch was previously mislabelled "music
   mode"). Then try each Music effect preset (rippling, hopping,
   flowing light, luminous, bloom, rhythm, shiny) with sound near
   the lamp and record whether the built-in microphone drives the
   effect. Hardware-unproven.

## Unified routing (merged local + cloud device)

1. With a cloud entry and a device that also exists locally, confirm
   there is **one** entity set (no duplicate cloud entities) once
   merged, and that existing entity IDs did not change.
2. Per-device preference: set that device to Local only and confirm
   commands still work locally and diagnostics show no cloud route;
   set Cloud only and confirm commands work via cloud for that
   device only; back to Automatic (with a cloud account configured, cloud is the
   backup; no separate fallback toggle), disconnect
   the local path (e.g. unplug the LAN cable / move out of BLE range)
   and record whether cloud backup took the command and what
   diagnostics report as the active route/fallback reason.
3. A Bluetooth device must only merge after you confirm the verified
   link in the cloud entry options — record if anything merged
   without that confirmation (that would be a bug).
4. **Cloud only = zero local writes:** with Cloud only set, use
   every control including secondary ones (numbers, selects, effect
   editor, services); confirm no Bluetooth/LAN command reaches the
   device (e.g. device unreachable locally yet cloud commands work,
   secondary local-only controls refuse). Local only = zero cloud
   device writes.
5. **State readback:** after a Cloud only command, the retained
   local entity must show the new state; after a local command
   with the device then made unavailable, record entity state,
   diagnostics route/outcome, and whether anything was resent.
   Entity IDs must be unchanged throughout.

## LAN lights and scenes

Prerequisite: LAN Control enabled for the light in the Govee app, and
the light added as a LAN device.

1. **Basic control:** on/off, brightness, colour, colour temperature.
   Physical light and Home Assistant must agree.
2. **Offline basic control:** disconnect the internet (router WAN
   unplugged or blocked) while keeping the local network up. Repeat
   step 1 — it must still work.
3. **No-cache cold start:** on a fresh install (or after removing the
   cached scene library), with no internet: basic control works,
   scenes are unavailable/empty, and Home Assistant starts normally
   with no hang or error loop. Record exactly what the effect list
   shows.
4. **Explicit scene download:** with internet restored, open the LAN
   device's options, check **"Download/refresh scene library now"**,
   and save. The scene list should populate. Note: this is the only
   step that should use the internet for scenes; nothing downloads at
   startup or on its own.
5. **Cached scenes offline:** disconnect the internet again, restart
   Home Assistant, and apply at least two scenes (including a simple
   one and, if offered, one with parameters). They must work from
   cache.
6. **Refresh failure:** with internet disconnected, check the download
   option and save again. Expect a clear error, and the previously
   downloaded scenes must still be there afterwards.
7. **Segments (if your model offers them):** paint segments different
   colours and confirm the physical segments match.

## BLE sensors

Compare against a reference where you can (a known thermometer/
hygrometer next to the sensor for at least 30 minutes).

1. **Climate sensors:** temperature/humidity/battery appear and
   update; values track the reference within a sensible margin.
   Record both readings.
2. **H5107 sub-sensors:** each bound sub-sensor slot appears with its
   own temperature/humidity and updates over time. Note: status and
   warning-range entities are **not** live local readings yet (they
   need a gateway path that is not implemented) — record what they
   show, but do not treat stale/absent values as a sensor fault.
3. **H5109/H5310 pool sensors:** pool temperature is likewise **not**
   live local yet. If you can capture Bluetooth advertisements (e.g.
   a scanner app showing raw advertisement/scan-response hex with
   name and company IDs), that capture — with timestamps, water/air
   temperature, firmware, and whether the sensor is bound to a
   gateway — is exactly the evidence needed. Do not share account
   details.
4. **H5127 presence:** occupancy/motion must change as you enter,
   stay still, and leave the room. Record response times and any
   stuck states. Presence settings (only-identify-human, radar
   sensitivity, config params) are experimental: change each,
   confirm the readback matches and the app shows the same value.
5. **H5129:** climate entities are labelled "(unverified)" and may be
   wrong — the app classifies this as an outdoor motion sensor. The
   useful test is an advertisement capture (as step 3) at idle, with
   motion in the dark, motion in light, and repeated triggers, plus
   firmware and gateway binding state. The experimental light-sensor
   switch and distance-level settings should also be toggled and
   compared with the app.
6. **Buttons/window/vibration/pressure:** trigger each and confirm
   the event/binary sensor changes once per trigger, with no phantom
   repeats.
7. **Range and freshness:** move the sensor (or yourself) to its real
   installed position. Values must keep updating; stale values should
   be visibly stale/unavailable rather than silently frozen as
   current.

## Bluetooth proxy and reconnect (all BLE devices)

1. Repeat one control check and one sensor check **direct** and
   **through the proxy**, recording transport per row.
2. **Device power cycle:** off 30 seconds, on, wait, control/read
   again.
3. **Home Assistant restart:** control/read again without re-pairing
   or re-adding.
4. **Proxy restart:** unplug/replug the proxy, wait for it to
   reconnect, then control/read again.
5. **Out of range and back:** move the device (or proxy) out of range
   until entities go unavailable/stale, then bring it back. State
   must recover to the truth; a switch must never keep showing a
   requested state that was never confirmed.

## BLE lights (explicit and generic profiles)

1. **Basic control:** on/off, brightness and colour. Physical light
   and Home Assistant must agree, including after an HA restart.
2. **Colour temperature** (if offered): set a warm and a cool value
   and record what the light does. Generic-profile models do not
   offer it; that absence is expected, not a failure.
3. **Scenes/effects/music** (only where the model offers them):
   apply one of each and record the result. Generic-profile models
   offer none of these.
4. **Segments** (only where offered): paint segments different
   colours, set segment brightness and segment colour temperature,
   and confirm the physical segments match.
5. **DreamView** (H6097/H6099/H6199/H66A0 where offered): enable and
   disable synchronisation for a group already configured in the
   Govee app and record member behaviour. Do not replace group
   membership as a first test; that action cannot read back the
   previous membership.
6. **External change:** change the light in the Govee app or with a
   remote and record whether Home Assistant state follows, and how
   long it takes.

## Appliances beyond fans (heaters, purifiers, humidifiers, dehumidifiers, diffusers, kettles, ice makers)

Use a safe setting for the device type; do not leave a heater or
kettle running unattended for a test.

1. **Power:** on/off in Home Assistant; physical state and entity
   state must agree.
2. **Mode/gear:** step through each offered mode and gear/speed and
   record what the device does, including any mode it refuses.
3. **Setpoints:** temperature/humidity target, timer and child lock
   where offered; record the device display/app value against the
   Home Assistant value.
4. **Readings:** air quality, filter, water level, kettle
   temperature or ice-maker status where offered, compared with the
   device/app at the same moment.
5. **Reconnect:** power-cycle and restart Home Assistant; control
   must work again without re-adding. Record any setting that
   silently reverts.

## Cloud-only devices and cloud lane

1. Add the cloud entry with a Developer API key and confirm each
   device is labelled Cloud and shows only the capabilities it
   reports.
2. Control on/off, brightness/colour or the reported switch/number/
   select entities and record delay and whether state confirms on
   the next poll.
3. Record polling behaviour over at least 15 minutes: state must
   not flap, and a device changed in the Govee app must eventually
   show the new state.
4. Do not test with a second API key unless you accept that asking
   Govee for a new key cancels older keys.

## Matter-preferred models

1. Set the device up in Home Assistant's Matter integration first,
   then add it here. Record whether basic entities are duplicated
   or only Govee extras appear.
2. Control it from both places and record which state each shows.
3. Record hardware/firmware revision: Matter support varies by
   revision, not just model.

## Dashboard card and Effect Studio panel

1. Add the Govee Connect card, pick an entity, try both designs,
   and toggle the device from the card.
2. Open the Effect Studio panel. The packaged editor frontend is
   not included, so the fallback element is expected; record what
   it shows rather than treating the fallback itself as a fault.
3. If you have a saved custom effect, apply it with the
   `apply_custom_effect` action and record the result.


## How to report

Send the filled recording table (or the same facts in plain text):
exact model, hardware/firmware, transport, Home Assistant and
integration versions, date, each step's expected vs observed, and
pass/fail. Attach redacted diagnostics/logs if you have them. Never
include a plug token, API key, account password, or personal
information. A "failed at step X, observed Y" report is as valuable
as a pass — it is how a row stops being source-derived and starts
being honest.
