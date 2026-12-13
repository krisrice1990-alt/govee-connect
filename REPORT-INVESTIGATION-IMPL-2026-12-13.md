# Investigation implementation — uncle AI APK evidence (2026-12-13)

Base: `b8061b6-fix` tree (GitHub head `9716c7b7`), baseline re-verified
1145/1145. Evidence packet hashes verified 2937/2937; offline reference
tests 23/23. Five parallel batches merged; shared-file conflicts
hand-resolved (union semantics), counts/matrix/coverage regenerated.
Nothing pushed, no install/live HA/Drive, no real valve operation.

## Suite / counts

- **1250 ran, 1250 passed, 0 skipped, 0 failed**, clean-checkout
  (no `inputs/`), compileall clean. +105 tests over baseline.
- Counts: **218 evidenced-wired + 374 catalogue-basic + 15
  no-live-local = 607 known SKUs**, 608 tokens; explicit profiles
  66→93, light total 467, appliances 61, passive registered 47/live 45,
  gateway live 9, meat-probe BLE 2. Coverage snapshot 665 rows,
  drift-free: explicit 93, catalogue 374, plug/appliance 69, passive
  44, gateway 4, gateway-leaf 5, meat BLE 2, LAN-only 5, pure-grammar
  5, disputed 1, no-registry 63.
- Files vs base: 73 modified + 23 new, 0 deleted.

## Done per batch

1. **R16D0** exact pact-(2,1) profile wired (restricted profile
   otherwise, scenes gated off, never H6076 alias); **H5610**
   advertisement parser/acquisition/entities wired (six probes,
   stale expiry, disconnected unavailable).
2. **H5196/H5199** local BLE register map, coordinator, entities,
   discovery/manual entry wired experimental; **account MQTT**
   bootstrap/session implemented opt-in/default-off, fake-transport
   tested, secrets redacted, no production caller, no real account.
3. **Richer-light uploads**: A3 packetizer, H1771/H1AB2/H705A/H607C
   typed uploads + evidenced music selectors; **H1250/H1880 effect
   codecs** implemented. Local zone transport still refused (no
   wrapper/session/ACK evidence); music companion upload blocked.
4. **H5151** legacy-GATT gateway-info entry (compose reads minus
   sync-time write, diagnostic entities, sub-device route blocked);
   **H5901** real SNO gateway wrapper/status parser wired via H5044,
   guarded opt-in default-refuse valve path with fresh-status
   readback and fail-safe close preserved. Never operated.
5. **H5089 steady RGB** wired; **H5127** unsigned config triple +
   TeRange raw parser/entities; **H5054 alert types** semantics
   (leak always unknown, no live entity); **omitted 33 exact: 31
   wired** (30 batch-5 incl. R1741 modelled-labelled + R16D0 batch 1),
   H613G/H6192 exact-unwired (secret-key session), **49 unmatched
   remain visible/blocked**; still-blocked omitted set 51.

## Still blocked (single exact artifact each, recorded)

H613G/H6192 secret-key B1/B2 session; H5192/H5194 MQTT production
caller/credential-scope/transport; H5040/H5041/R5044 gateway capture;
H5054/H5023/H5024/H5026 gateway/RF acquisition; H5129 motion adv
capture; H5210 adv capture; H1162 controller trace; richer music
companion/DreamView caller traces; H1250/H1880 zone transport;
H5151 sub-device enumeration; H5901 physical fail-safe/direct-BLE;
catalogue-basic per-SKU proof; hardware acceptance throughout.
Owner has NOT declared the all-device goal complete.

Per-batch detail: REPORT-BATCH1..5-INVESTIGATION.md.
