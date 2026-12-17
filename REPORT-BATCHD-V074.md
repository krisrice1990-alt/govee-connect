# Batch D — test-infra + queue/hardware-parse (Govee Connect v0.7.4 fix work)

Base: `e56d4a24` copied to `~/workspace/govee-review/v074-batchD/`; all work
there only. No push/release/install/live HA/device operation. CT
validators/state/RSSI files untouched.

Research trail: full review
(`uncle-2026-12-16/Govee-Connect-v0.7.4-Full-Review-2026-12-16.md` rerun
table, F6, closure 4, selector/hardware paragraph), evidence scripts/logs
(`review_unittest_namespace.py`, `unit.log`, `unit-namespace.log`,
`lifecycle-original.log`, `lifecycle-fixture.log`), queue + coverage CSVs,
and the 25 supplied APK 7.6.21 jadx sources. Original failures reproduced
from base `HEAD` before/against the fix (below), not erased.

## 1. Generator imports vs third-party `tests` shadow — DONE

Evidence: review rerun "1450 run, 1 setup error — installed third-party
tests package shadows checkout's namespace tests; generator import fails";
`unit.log` traceback ends
`tools/generate_apk_verification.py:27 import tests.test_effect_clear_production_path`
→ `ModuleNotFoundError`. Reproduced from base: stubbing
`sys.modules["tests"]` with an empty package makes the old import line raise
exactly that `ModuleNotFoundError`.

Fix at source (`tools/generate_apk_verification.py`): `_load_test_harness()`
prefers the resolvable `tests.test_effect_clear_production_path` module
(preserves the already-imported/cached harness locally), otherwise loads
`tests/test_effect_clear_production_path.py` by file path via
`importlib.util.spec_from_file_location`, with `ROOT/tests` on `sys.path`
for the harness's own top-level sibling fallback. A genuinely
missing/broken harness still raises (file-load re-raises); no failure is
swallowed. Regression test spawns a subprocess with a stubbed shadow
`tests` package and loads the generator by path, asserting
`len(EVIDENCE_TIER) == 184`.

Note: sibling test modules already carry `try: from tests import … except
ImportError: import …` fallbacks, which is why only the generator failed in
the HA image. Generator also run standalone after the fix: 656 rows written.

## 2. Lifecycle fixture transport attribute — DONE (upstream)

Evidence: `lifecycle-original.log` — original script FAIL,
`AttributeError: 'types.SimpleNamespace' object has no attribute 'transport'`
at `govee_local_api/controller.py:984` via `lan_controller_compat.py:63`;
transport-corrected fixture PASS L1–L4. Fixture/script are in-repo
(`tools/real_ha_lifecycle.py`, `tools/real_ha_lifecycle_transport_fixture.py`),
so corrected upstream: `transport=None` added to both synthetic LAN fixtures
(`fake_device`, `wrong`) in `tools/real_ha_lifecycle.py` — exactly the proven
fixture correction, production sender/status-query untouched. The review
fixture driver is now pass-through against the corrected script (it only
patches a pre-correction copy; prevents duplicate-keyword), with its
provenance note retained.

Regression pins: AST test that both fixtures carry `transport`
(`tests/test_batchd_v074_20261216.py`), and the two pre-existing
`LifecycleFixtureTests` in `tests/test_gateway_acquisition_v068.py` updated
to the corrected state at equal strength — hash pin now hashes the corrected
script (pre-correction SHA256 recorded in the test), driver test asserts
pass-through. Those two tests were renamed to truthful names; none deleted
or weakened. Real-HA rerun of the original lifecycle command still needs the
HA container (closure 4 second half) — not run here, no HA/Docker in sandbox;
offline compile + AST pins only. Do not claim the container pass from this.

## 3. Hardware identity parse qualification — DONE

Evidence: review — "Java/Python malformed/trailing-separator hardware
parsing edge cases remain to be qualified rather than treated as valid
hardware identities"; supplied `OtaType.java` `parseHardVersion`: length 7,
`split("\\.")` 3 parts, **no digit check**; Java split also drops trailing
empty parts. Reproduced from base: old `_is_telink_hardware("1.ab.cd") ==
True`, `("3.ab.cd") == False` (FRK), `("2.01.cd") == False` (BK);
old `parse_ota_type("1.ab.cd") == "Telink"`, `("3.ab.cd") == "FRK_DEF"`.
`"1.02.0."` was already `None` in Python (4 parts) but is 3 parts/Telink in
Java — now explicitly rejected by construction.

Fix, narrowly in the two hardware-identity parsers only
(`const._is_telink_hardware`, `apk_traced_controllers.parse_ota_type`):
only strict `d.dd.dd` ASCII digits qualify
(`re.fullmatch(r"[0-9]\.[0-9]{2}\.[0-9]{2}")`); everything else is
undecidable/`None`. Valid digit identities keep exact APK branch semantics
(1→Telink, 2.01→BK_01 else undecidable, 3→FRK variant/FRK_DEF, other
majors undecidable), pinned by tests including `1.99.99`/`3.99.99`.
Malformed "Telink" no longer selects the register brightness branch for
H6184/H6182/H6127 (static/percent fallback stands, as for unknown identity).

Intentional behavior change (only one in production): malformed hardware
strings that Java would classify (non-digit minor/patch, trailing
separator) are now undecidable instead of Telink/BK/FRK. No valid-identity
behavior, packet, profile, or entity ID changes.

Sibling audit: all `split(".")` sites in `custom_components/` checked —
`firmware_version.FirmwareVersion.parse` already strict (regex + ASCII
decimal; trailing/double/leading separators rejected, now pinned by test);
`sensor_family_protocol._version_tuple` is a software-version gate
(`isdigit` per part, trailing separator rejected) — not a hardware
identity, left untouched.

## 4. Queue: 73 gated parameter scenes + richer leads — BLOCKED, precisely

Traced before any implementation. Per catalogue (H613A/B/D/E): 82 scenes =
9 scene_type-0 selector + 73 scene_type-1 parameter scenes (param bodies
present in the shipped JSON). Caller chain in supplied evidence:
`h613839/ble/SubModeScenes.java` proves only submode `04` + LE16 selector;
`adjust/ScenesV0.java` the legacy selector set {4,5,7,8,9,16,10};
`sku/Support.java` references `ScenesM`, `RgbScenesV1`, `ScenesRgb`,
`CategoryV1.LightEffect.getScenesParam()` — **none of those classes is in
the supplied evidence bundle** (25 jadx files total), and no param-upload
serializer/caller (command byte, framing, chunking, activation order,
revision gate) is present in evidence or repo sources. `ble/Mode.java`
names music/DIY submodes (3/14/10) but their serializer classes are likewise
absent. Queue CSV agrees: "Parameter scenes/device-side music still
unqualified" for H613A/B/D/E; H613C/F catalogue-only.

Therefore: no upload packet guessed, nothing implemented for the 73.
Gate pinned by regression test: `scene_codes == {0,1,4,5,7,8,9,10,16}`,
exactly 9 supported scenes per SKU, all scene_type-0; H613C/F have no
`H613839` effect grammar and no borrowed catalogue. Unblock artifact: APK
caller chain for the param upload — `ScenesM`/`RgbScenesV1`/`CategoryV1`
plus the controller that serializes `getScenesParam()` bodies for
h613839 (7.6.21 and/or 7.7.10), or a device capture of a parameter-scene
activation on H613E.

## Regression safety

- Suite: base 1453 OK raw locally (parent-verified at `e56d4a24`) →
  after: **1462 ran, OK** (`python3 -m unittest discover -s tests`),
  exactly +9 new Batch D tests, no deletions. First full run showed the 2
  lifecycle-pin failures described in §2; fixed by updating those pins to
  the intentional upstream correction, then green.
- Production diff is only the two hardware parsers (§3); entity IDs,
  proven packets, profiles untouched. Tools diff: generator loader,
  lifecycle fixture, fixture driver.
- Files changed: `custom_components/govee_connect/const.py`,
  `custom_components/govee_connect/apk_traced_controllers.py`,
  `tools/generate_apk_verification.py`, `tools/real_ha_lifecycle.py`,
  `tools/real_ha_lifecycle_transport_fixture.py`,
  `tests/test_gateway_acquisition_v068.py` (pins),
  `tests/test_v073_correction_20261214.py` (comment only),
  new `tests/test_batchd_v074_20261216.py`, this report.

## Done / blocked

Done: (1) generator namespace robustness, (2) lifecycle transport upstream,
(3) hardware-parse qualification. Blocked: (4) 73 parameter scenes +
music/DIY richer leads — missing APK upload caller chain (artifact named
above); closure-4 container reruns (raw unittest + original lifecycle in HA
image) still to run in the HA environment.
