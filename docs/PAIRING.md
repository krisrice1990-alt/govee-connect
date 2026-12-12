# Plug pairing and the secret-key credential

Local Bluetooth control of the H508x smart plugs is gated by an 8-byte
secret-key token issued by the plug itself. This document records how
that credential is acquired, presented, stored, rotated, and recovered
when something goes wrong. It is the pairing contract the code in
`appliance_coordinator.py` / `plug_protocol.py` implements; the config
flow must surface the warning in [Before pairing](#before-pairing)
before it ever triggers a first token read.

Nothing here is a hardware claim: the frame layouts are APK-derived
(see `plug_protocol.py` for the evidence trail) and no plug has been
paired against this code yet. The same applies to the H5160/H5161
three-outlet strips: wired with the same secret-key/mask layout, but
**source-derived and hardware-unproven** — discovery, pairing, B2
auth, each outlet, readback bitfield, reconnect and proxy behaviour
still need a real strip (exact checks in
[HARDWARE-TEST.md](HARDWARE-TEST.md)).

## The three stages (kept separate in code)

1. **Token acquisition (pairing).** Read frame `AA B1`. A successful
   reply is `[0x01, token(8 bytes), ...]`; any other first byte is a
   refusal. This stage runs **only when no credential is held**. It is
   pairing, with the side effects below.
2. **Token presentation.** Write frame `33 B2` carrying the raw held
   token. This runs on **every new connection**, including after the
   idle disconnect (15 s) and after any unexpected disconnect.
   Presenting a held token is not re-pairing.
3. **Session readiness.** Only the plug's B2 success acknowledgement
   (write-ack byte `frame[2] == 0`) marks the connection authenticated.
   A completed GATT write is not acceptance. Switch commands are sent,
   and state is updated, only after this confirmation. Unrelated
   notifications (heartbeats, switch/electric replies) never satisfy
   the auth wait, and a stale or unsolicited ack/token arriving outside
   its stage is ignored rather than adopted.

Refusal, a missing token, a negative B2 acknowledgement, a reply
timeout (3 s per stage), or a disconnect mid-handshake all raise a
clear `PlugAuthenticationError`. None of them sends a control frame,
publishes optimistic state, or retries by reading a fresh token.

## Before pairing

> **Warning to show the user before a first token read:** pairing this
> plug with Home Assistant may stop the Govee phone app from
> controlling it over Bluetooth, and re-pairing it in the app may stop
> Home Assistant. Each pairing can issue a new auth key, invalidating
> the previous one. Only pair if you accept that trade-off for this
> plug.

Evidence status of that warning:

- **Verified (H5083 only):** the README of
  [virtuald/govee-ble-plugs](https://github.com/virtuald/govee-ble-plugs)
  (commit `e3fc07b81659e717c8aae30d7f90e2ded1ddfcb1`, read 2026-12-12)
  has an "H5083 pairing" section stating that when the pairing screen
  appears the plug's light starts flashing, you press the plug's
  button and submit, and: "Each pairing issues a new auth key, so
  pairing in Home Assistant stops the Govee app from controlling the
  plug over Bluetooth (and re-pairing in the app stops Home
  Assistant)."
- **Unverified for other models:** that README scopes the claim to the
  H5083. Whether H5080/H5082/H5085/H5086/H5089 rotate the key on every
  pairing, and whether the phone app loses BLE access for them, has not
  been established here. The warning is therefore shown for all plug
  models as a precaution, worded with "may", until per-model evidence
  exists. Do not upgrade it to a certainty, and do not drop it for the
  other models, without that evidence.
- The same README describes the H5083 as encrypting its Bluetooth
  traffic. The APK plug packages show plain XOR-checksummed frames
  behind the secret-key gate for the other plug models; H5083 is the
  exception and runs the encrypted V1 session described under
  Credential persistence below (community port, H5083 only). No
  encryption is claimed for any other plug model.

The warning is shown on every setup path that can trigger a first
token read: the Bluetooth discovery confirmation, the manual
Bluetooth setup form (its description carries the same warning for
plug models), and the reauthentication confirm step.

H5083, H5085 and H5089 are additionally Matter-preferred in the Govee
app (see `MATTER_PREFERRED_PLUG_MODELS` in `plug_protocol.py`); setup
guidance should offer Home Assistant's Matter integration first for
those, and the same plug should not be set up in both places.

## Credential persistence

- The token is a credential. It must never appear in logs (raw, hex, or
  Base64), diagnostics, fixtures, issues, or support reports. Transport
  logging redacts B1/B2 credential frames, and the session state's
  `repr` excludes the token.
- **Current state:** the token is persisted (Base64 storage
  form, as the app does) in the config entry at pairing time and
  loaded into the session on setup, so a Home Assistant restart or
  entry reload does not lose the credential and does not trigger a
  silent re-pair. Diagnostics redact it.
- **Repair prompt:** a missing or unreadable stored token, a refused
  token read, or a rejected (negative-ack) credential raises a Home
  Assistant Repairs issue ("Govee {model} plug needs pairing") with
  plain instructions: close the Govee app, check power/range, press
  the plug's button if it flashes, retry the switch; if the
  credential was rotated elsewhere, re-pair deliberately. The issue
  never contains the token and clears itself after a successful
  authentication (and on entry shutdown, so removed entries leave no
  stale prompt; setup re-raises it if the credential is still
  missing). Transient timeouts/disconnects do not raise it.
- **Reauthentication:** starting reauthentication for a plug entry
  shows a confirm step with the pairing warning above; confirming
  discards the stored token and reloads the entry, and the next
  poll/control performs the deliberate re-pair. Cancelling changes
  nothing. There is still no automatic re-pair after a negative B2.
- Retaining the credential across connections is correct and required;
  retaining *authentication* is not. Auth proof is per-connection and
  is reset on every connect and disconnect.
- **H5083 encrypted session (0.5.0):** H5083 additionally runs a V1
  encrypted session (community port): an `e7` handshake before B1/B2
  on every connection, all plug frames wrapped, session key
  invalidated on disconnect. During pairing it answers `AA B1 00`
  until its button is pressed, so B1 is retried about once a second
  for up to ~30 seconds; other plug models keep single-attempt
  pairing and plaintext frames. Hardware-unproven here.

## Rotation

- Rotation happens by pairing again -- here or in the phone app --
  which may issue a new key and invalidate the old one (verified for
  H5083, unverified for the rest; see above).
- This integration never rotates on its own: a rejected, refused, or
  timed-out presentation does **not** trigger a fresh B1 read, and an
  unsolicited token frame is not adopted. The only acquisition path is
  stage 1 with no credential held, i.e. an explicit first pairing.
- A deliberate re-pair (user-initiated, after the warning above)
  replaces the stored token with the newly issued one; the old token
  must be discarded, not kept as a fallback, since the plug may no
  longer accept it.

## Failure recovery

| Symptom | Meaning | Recovery |
| --- | --- | --- |
| B1 refusal / timeout | Plug would not issue a token -- typically not in pairing mode, or another central (phone app) holds it. | Put the plug in pairing mode (for H5083: press its button when prompted, per the verified README above; exact gesture per model is otherwise unverified), close the phone app's connection, and retry pairing deliberately. |
| B2 negative ack | Held token rejected -- most likely rotated by pairing elsewhere (e.g. in the phone app). | Decide which side owns the plug. To take it back, re-pair deliberately in Home Assistant after the warning; the app may then lose BLE control. There is no automatic recovery, by design. |
| B2 timeout | No acceptance reply; session readiness unknown. | No command was sent. Retry the operation; if it persists, check range/proxy and whether the app is holding the connection. Do not re-pair as a first resort. |
| Disconnect mid-handshake | Connection died before confirmation. | No command was sent. The next connection re-presents the held token and awaits a fresh ack. |
| Works until HA restart, then pairing is needed again | Pre-0.4.0 in-memory token, or stored credential unreadable. | Fixed by config-entry persistence in 0.4.0; if it still happens, re-pair deliberately after the warning. |

In every failure case the plug's physical state is left untouched by
this integration: no switch frame is sent without confirmed session
readiness, and failure is reported as failure rather than masked by
optimistic state.

## Switch-write confirmation

After authentication, a switch write is not assumed to have worked.
The coordinator waits for the plug's write acknowledgement or a
readback/heartbeat showing the requested outlet state:

| Outcome | Meaning | Published state |
| --- | --- | --- |
| `confirmed_ack` | Write ack success received | Requested state |
| `confirmed_readback` | Readback matches the request | Requested state |
| `rejected` | Write ack failure | Previous state kept; error surfaced |
| `readback_mismatch` | Readback shows the opposite state and no ack arrived | Readback truth (switch visibly flips back), warning logged |
| `uncertain` | No ack/readback in time, or disconnect mid-write | **Unknown** (`None`); error surfaced — never the requested state |

The outcome is recorded on the coordinator snapshot
(`plug_switch_outcome`) for diagnostics. Whether every plug model
actually sends the write ack is hardware-unproven; readback
confirmation covers models that only report state.
