# Queue-B (91650c5) — gateway families & remaining evidenced local work

Tree: copy of `91650c5-fix` (baseline 1,333 tests, verified green before edits).
No push/install/live HA/valve/public valve controls. `apk_traced_controllers.py`
untouched (N3 batch). No invented protocols, no cloud substitution.

## Sources checked first
91650c5 Full Review + Remaining Queue/Device Coverage CSVs; evidence
`/tmp/91650c5-evidence/review-output/` — apk-supplement is DIY/music/N3
constants (AbsGroupFactor/Info4BleIotDevice/OtaType/NewRgb2TLUtil/DiyConfig),
apk-traces are generic controllers/comm (incl. SecretKeyController B1/B2
grammar) + H5901-older-recovered (H5044 only). **No new caller/serializer/
session for any Queue-B SKU appears in the new sources** — recorded in
`blocked_routes.SOURCES_CHECKED_QUEUEB_91650C5`. Capture-only blockers below
are therefore after, not before, the supplied sources.

## Implemented (runtime)
- **H5109/H5310 (+H5107/leak/H5901) gateway qualification**
  (`gateway_protocol.GATEWAY_LEAF_QUALIFICATION`,
  `gateway_leaf_qualified/qualification`, `gateway_warning_qualified`):
  traced pairings only — H5042:{H5109 type1}, H5043:{H5107 241, H5310 8,
  H5058 12/13}, H5044:{H5059 2, H5830 4, H5901 5}, H5151:{}, blocked
  H5040/H5041/R5044 none. Every `dispatch_gateway_info_reply` result now
  carries `qualification=traced_pairing|enumerated_unqualified_pairing`;
  coordinator snapshot publishes `leaf_qualifications` per sno. An
  enumerated-but-untraced pairing (e.g. H5109 on H5043) still parses —
  enumeration proves binding and pool/status layouts are leaf-typed — but
  is labelled unqualified everywhere, never upgraded to traced evidence.
  Leak/H5901 keep their stricter uninterpreted rule (family-dependent
  parsers). H5042 remaining-gap text corrected to its traced leaf set.
- **H613G/H6192 unified blocked records** (were absent from
  `BLOCKED_ROUTE_RECORDS`): exact row facts (goods2/143, stringlightv2,
  pacts, brightness), generic B1/B2 grammar credited, single unblocker =
  BLE capture (advertisement/pact, handshake+version, B1/B2, static
  frames, firmware) or exact wire forms + session kind. No profile
  registered: wiring the plug B1/B2 session into lights would guess the
  frame-encryption version and post-auth static grammar.
- **49 unmatched omitted**: `OMITTED_UNMATCHED_49_BLOCKERS` — per-SKU
  category (from 91650c5 coverage name/assets) + single unblocking
  artifact, `omitted_unmatched_blocker()` accessor. All 49 re-checked
  against profiles/LAN/generated rows in-tree: none present. Categories
  are identity evidence only; no sibling grammar/radio inferred
  (incl. R1250≠H1250, R60B3≠H60B3, H7014 plug, camera-class
  H7205/H7212/H7214, ice makers, unknown sku_ic-only SKUs).
- `blocked_routes.QUEUEB_SCOPE` + sources-checked record.

## Verified already-correct, unchanged (pinned by new tests)
- H5040/H5041/R5044, H5054/H5023/H5024/H5026, H5081, H5210: no local
  profile/entry; precise single-artifact records already present.
- H5192/H5194: direct BLE checked — no BLE route in evidence; account
  AWS pull only, guarded/default-off, no production caller (credential/
  transport decision is the artifact). No BLE invented.
- H5129: motion acquisition unresolved (disputed climate payload,
  settings wired); record/boundary precise.
- H1250/H1880: LAN whole-light only, segment_count=0, zone codec present
  but transport wrapper/selector/ACK missing — raw payload never sent.
- H601F: Matter delegation only (`matter_only_local`, no local entry);
  H5081 explicitly not Matter.
- R6842: CT suppressed (0d_nocct, no CT serializer). H3010–H3013:
  power/brightness only. H7106/H7112: beyond-power insufficient;
  H7149: rhythm write only.

## Tests
New `tests/test_queueb_91650c5.py` (7 tests); registry-exactness test
updated for the two new records. Full suite: **1,340 tests OK**
(baseline 1,333 + 7), 0 skipped. Hardware-unverified throughout.
