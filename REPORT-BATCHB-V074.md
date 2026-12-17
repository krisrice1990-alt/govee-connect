# Batch B — F3 state readback (Govee Connect v0.7.4)

Base: `e56d4a24` (1453 tests OK, raw `python3 -m unittest discover -s tests`).
Work tree: `~/workspace/govee-review/v074-batchB/` only. No push, release,
install, live HA or device operation. Batch A files
(`generated_protocol_adapter.py`, `light_commands.py`) were **not edited**;
the H613839 query/status path is owned by the new `h613839_status.py` and
intercepted in `coordinator.py` / `coordinator_status.py` /
`coordinator_notifications.py`. (The adapter's own packet gate also admits
the three exact query frames — verified in tests as defence in depth.)

## Result

H613A/B/D/E now have wired current-state readback: power, brightness,
static RGB/Kelvin and effect (scene) mode, with pending-query context,
ACK-vs-read distinction, startup-unknown state and `assumed_state` held
until the first real power reply. Everything is
**implemented-unverified**: no physical reply has been observed, and the
report labels each field's evidence or explicit unknown below. Commands
are never failed on this unproven parser (scene-verify confirmation is
gated off for this grammar), entity IDs and proven command packets are
unchanged, and a silent device cannot break setup (no setup-required
read domains).

## Evidence trail (APK 7.6.21 excerpts, uncle bundle)

| Claim | Source |
|---|---|
| Family read controllers are Switch + Brightness + h613839 Mode (+ identity/timers, not claimed) | `h613839/adjust/BleReadManager.f()` / `g()` (classes2) |
| Read pro `0xAA`, write pro `0x33`, 20-byte XOR envelope | `AbsSingleController.getProType()` (-86 / 51), `generate20Bytes` |
| Read valid bytes = `frame[2:19]`; write result = `frame[2]==0`, payload from `frame[3]` | `AbsSingleController.m()` / `t()` |
| Switch cmd `0x01`, `valid[0] != 0` = on | `SwitchController` |
| Brightness cmd `0x04`, unsigned `valid[0]` raw byte | `BrightnessController` |
| Mode cmd `0x05`, query selector byte `01` | `AbsModeController.getCommandType()` / `p()` |
| Submode dispatch 3/14 music, 4 scenes, 10 DIY, else colour | `h613839/ble/Mode.parseSubMode` |
| Scene code signed LE16 after submode byte | `SubModeScenes.parse` + `getWriteBytes` symmetry |
| Static `0x0D` body `[0D, R, G, B, kelvin BE16, companion RGB]` | `Bytes.p` / `Bytes.A` (classes11 pact colour config) + shipped H613E write frames |
| Brightness unit by pact: percent at (10,1)/(10,2), 6..254 sentinel, 20..254 ordinary | Brightness interceptor rows already in `const.device_profile` (v0.7.2 bundle) |
| A–F legacy-path admission only at sentinel pact (65535,255) | `Sku.supportSku` + `NewRgb2TLUtil.isNewRgb2TL` |

Explicit unknowns (not invented):

- `SubModeColor.parse`, `AbsMode.parse`, music/DIY parse bodies and
  Soft/HardVersion controller command types are **not in the excerpts**.
  Static read layout is therefore write-layout symmetry
  (implemented-unverified); music/DIY replies report mode kind only
  (no slug/code); firmware/hardware identity reads are **not claimed**.
- Ordinary-pact units (e.g. observed H613E pact 10/1) route through the
  pact new-detail path whose read controllers are unexcerpted; the same
  AA controllers are assumed there, labelled unverified per branch.
- H613C/F share family evidence (`Sku` list, goods 39, sentinel
  admission) but their repo profiles are unqualified catalogue rows
  (H617A grammar, no scenes/CT). Readback is **not wired** for C/F
  until their command revision is qualified — narrow gating over
  borrowed sibling claims.

## Behaviour

- Queries (exact): power `aa01…ab`, brightness `aa04…ae`,
  mode `aa0501…ae` (selector 01). Issued by the existing 30 s poll /
  refresh machinery now that the profiles are state-readable; release
  mode disconnects after the poll as for other readable families, idle
  timeout (3 s) unchanged.
- Pending-query context: armed before each query write with
  (deadline, profile generation, notification token); cleared on
  disconnect and profile change; expired/mismatched entries are stale
  and dropped. `AA0500` is always a mode-write ACK, never a mode read.
  `AA0100`/`AA0400` count as power-off/zero only with the matching
  query pending, otherwise ACK/ambiguous and state is untouched.
  Non-zero replies are unambiguous device reports and apply as
  notifications (external change), still subject to the existing
  expectation TTL that rejects stale reordered replies after commands.
- Startup: `is_on`/`brightness_pct` start `None` (unknown, not
  fabricated off/100%); entity `is_on`/`brightness` return `None`;
  `assumed_state` stays true until the first power reply revision,
  then drops. No setup-required domains, so silence leaves an
  assumed/unknown entity instead of failing setup.
- Brightness decode follows the pact-selected wire range; zero or
  out-of-range replies are rejected, never clamped into state.
  Kelvin replies outside the profile range are rejected; Kelvin
  readback is only applied where CT is advertised (H613E).
- Malformed/truncated/bad-XOR/unsupported-domain frames are recorded
  rejected and change nothing. Reconnect re-polls; pending context
  from the old connection cannot qualify a zero byte on the new one.
- Intentional behaviour changes (only H613A/B/D/E): state-readable
  polling, unknown startup state, assumed-until-first-reply, effect
  state from scene readback, coverage docs regenerated (4 rows).
  Scene-verify confirmation explicitly **not** enabled for this
  grammar until hardware proof, so the command path cannot regress.

## Per-family checklist (every light profile, 467 rows)

| Family (command → status grammar) | Count | Power/brightness/mode readback | Verdict |
|---|---:|---|---|
| H600A → **H613839** (H613A/B/D/E) | 4 | AA01/AA04/AA05 wired this batch | implemented-unverified |
| H6181 → H6139 (H6138/H6139), H6159, H6182-modern | 4 | already wired (speculative .ksy) | implemented-unverified (pre-existing) |
| H600A → H600A (H600A) | 1 | already wired | implemented (pre-existing; note AA0500 parses as mode-0 there — sibling finding, not touched) |
| H617A → H617A/H617C/H6125/H61F5/H6076/H6102/H7025/H1A42/H60A1/H60A6 (+R16D0 bulk) | 15 | already wired | implemented (pre-existing) |
| H6046, H6072, H607C, H6097/H6099/H66A0, H6179, H6199, H7020, H1771, H1AB2, H705A | 12 | already wired | implemented (pre-existing) |
| H617A → H617A, no read domains (H6057, R2A80, R2A81) | 3 | boolean/bulk only | explicit unsupported for basic state |
| H617A → none (catalogue incl. H613C/F) | 400 | none | unsupported/unverified — no evidenced status grammar in excerpts; assumed state retained |
| H600A → none | 18 | none | unsupported/unverified — sibling grammar not borrowed |
| H7020/H6099/H601C → none | 7 | none | unsupported/unverified |

No other family had evidenced-but-unwired status grammar in the
supplied excerpts, so nothing else was wired and no state fabricated.

## Tests

- New `tests/test_h613839_readback_v074.py` (18 tests): profile wiring
  A/B/D/E vs C/F, exact query bytes + both packet gates, pact branches,
  ACK/zero/malformed classification, mode dispatch unknowns, static
  RGB/Kelvin, real `_notify_callback` drive (startup unknown → confirm,
  external change, ACK/ambiguous zero, stale deadline/generation,
  register branches, malformed, siblings), sibling-audit invariants.
  Offline pattern matches `test_h6181_wiring_v068` (fake coordinator,
  real mixin) because the concrete coordinator needs a live HA entry;
  a real-HA recording-transport run remains the parent's integration
  step, and physical reply observation is still required.
- Two stale no-readback assertions in `test_h613e_effects_20261214.py`
  updated to assert the new wired claim (not weakened); coverage
  snapshot regenerated by its builder (H613A/B/D/E rows only).
- Full suite: **1453 OK before → 1471 OK after** (1453 + 18 new),
  raw discover, no deletions.
- Revert check: production changes stashed → new tests fail
  (3 failures + 10 errors); restored cleanly.

## Files

Production: `h613839_status.py` (new), `const.py`, `coordinator.py`,
`coordinator_base.py`, `coordinator_modes.py`,
`coordinator_notifications.py`, `coordinator_status.py`, `light.py`.
Tests/docs: `tests/test_h613839_readback_v074.py` (new),
`tests/test_h613e_effects_20261214.py`, coverage CSV/MD regenerated.
Not edited: `generated_protocol_adapter.py`, `light_commands.py`.
