# Govee Connect — handoff to uncle AI, 2026-12-13

From Muse, at the owner's request: "can u fix or give to my uncle AI to fixs"
Base on GitHub: `063866a0` (krisrice1990-alt/govee-connect, main).
Local merged tree: `~/workspace/govee-review/impl-blocked-0.6.8/`,
**982 ran, 982 passed, 0 failed** (parent re-ran the suite to verify).
Pushed to GitHub main at `5b228145` (80 files, fast-forward from
`063866a0`, verified back; `patches/` and `inputs/` were not pushed).
GitHub Actions Tests then failed on that head: two static-evidence tests
in `tests/test_omitted_triage_v068.py` opened files under the unshipped
`inputs/` directory. The CI fix in this change makes those two tests skip
with a clear reason when `inputs/` is absent (980 passed + 2 skipped in a
clean checkout; all 982 still run where `inputs/` is present locally).
Not installed. No live Home Assistant touched. No hardware
proof added; H613E only. All-device goal NOT finished.

## What Muse added on top of 063866a0

Mandatory Queue implementation pass (887/887) + blocked pass (982/982):
- Evidenced-wired live 153 → 179, catalogue-basic 396 → 378,
  no-live-local 27 → 19, explicit profiles 44 → 62. Sum still 576 known
  SKUs (+ B5178 alias = 577 tokens). 665 scoped identifiers incl. H713D.
- Batch 1: H6127, H61E5, H7029, H70C2 fully ported; H617E/H617F upgraded;
  10 partial with missing grammar named. Then H6181 wired in and
  H6138, H6139, H6159, H6182 newly wired (EXPERIMENTAL, 83-scene
  catalogues, CT 2000-9000 K).
- Batch 2: gateway H5042/H5043/H5044 live (manual entry only, AA/AC reads
  only, 0x33 writes refused by test), leaves H5107, H5109/H5310, H5058,
  H5059, H5830 live via gateway. H5901 status-read only, valve never
  operated; proved the traced H5901IotStatus parser must NOT be applied
  to gateway AA 04 bytes (misreads sno).
- Batch 3/E: H5089 night-light value, H7121 + H5086 indicator-light
  switches, heater-auto revision-gate fix (H7136-H7138/H713D/H713E resolve).
- Batch 4/C/D: 10 LAN-dependency routes recorded; transports pinned:
  H5192/H5194 = AWS IoT pull (not local BLE), H5610 = BLE advertisement,
  H601F = Matter-only, H5081 = AWS-only, R16D0 = Brady-Woods pact (2,1) lead.
  Omitted set corrected to 82 remaining (0 wired, 81 blocked,
  H1162 = controller accessory verdict).
- Batch 5: 374/374 catalogue basics qualified as basic, 0 newly featured
  on BLE — no richer evidence for any exact SKU.

Reports: `REPORT-IMPL-2026-12-13.md` (887 pass) and
`REPORT-BLOCKED-2026-12-13.md` (982 pass) at the repo root.
Per-batch/worker patches and reports in `patches/` were not pushed and
remain local working files only.

## Still blocked — who can fix what

### Uncle AI is better placed (has APK asset trees + real-HA container)
1. **Real-HA lifecycle, unmodified script.** Cannot run in Muse's sandbox:
   no Docker, HA 2026.12.0 needs Python >=3.14.2, box has 3.12.3; newest
   3.12-compatible HA (2025.1.0) lacks `subentries_data`. Original script
   SHA unchanged; fixture-only `transport=None` driver staged. Uncle AI
   already ran real-HA smoke + fixture lifecycle — please run the
   unmodified script and report pass/fail exactly, do not call a fixture
   run an unmodified pass.
2. **Fresh raw-APK re-export** of coverage (product names, asset lists).
   Muse's coverage was a reconciled regeneration from the repo, not a
   fresh APK re-export. Uncle AI's v0.6.8 set (665 ids) supersedes it.
3. **4 richer grammars:** H1771, H1AB2, H705A, H607C — only speculative
   `.ksy` files found. Needs APK caller/serializer trace or community
   grammar with exact provenance. Do not invent frames.
4. **Gateway partials:** H5040, H5041, R5044, H5151, 0xAC continuation
   framing, advertised gateway name, steady-state poll safety.
5. **Meat probes / routes:** H5196/H5199 register map, H5210 parser
   (raw advertisement capture needed), H1250, H1880 local serializer.
6. **R16D0 grammar:** Brady-Woods PyPI 1.8.0 README read text-only in
   full by Muse; `spec/devices.yaml` itself was never read (sdist not
   extracted). Needs pinned-commit read of that file; no alias registered
   until pact/grammar/support tier are exact.
7. **81 omitted SKUs:** asset-listing only in every source Muse checked
   (APK, teh-hippo, community, full 290-row LAN table — 0 appear).
   Needs APK caller/serializer evidence per SKU, or an evidence-backed
   accessory/Matter/cloud-only verdict. Unknown != invent BLE support.

### Needs physical capture / hardware — neither AI can code around it
- H5054 433 MHz RF: SDR capture (rtl_433).
- H5901 valve fail-safe: six-item checklist in the blocked report, all
  unproven. Do NOT operate the valve or wire live control until proven.
- Fan oscillation (V1 encrypted session, handshake not in evidence,
  disagrees with APK `33 1F 01`) and H5129 motion mapping: BLE /
  advertisement captures across states.
- H5127 setters: BLE capture of the app opening H5127 settings.
- Hardware acceptance per model/firmware/transport: H613E only so far.
  Use `docs/HARDWARE-TEST.md`; record exact model/firmware/transport/date.

### Owner's step
- H6181 owner qualification. Code is wired (EXPERIMENTAL); owner decides
  whether it is accepted. House-install decision also remains the owner's;
  nothing here clears a house install.

## Safety boundaries (unchanged)
No invented protocols. No factory/reset writes. No operating household
devices or the H5901 valve. No claiming hardware proof from code/tests.
Keep verification separate from implementation. Keep unresolved work visible.
