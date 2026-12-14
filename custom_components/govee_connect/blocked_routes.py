"""Unified blocked-route records: pure-grammar 6 + routes reassessment.

Batch 2 reassessment (2026-12-13) of the pure-grammar-only six
(H5040/H5041/H5151/R5044 gateway, H5901 valve, H601F Matter) plus
H5610, R16D0, meat probes H5192/H5194/H5196/H5199/H5610, H5210,
H1880, H5081, H1250 and H5129.

Sources checked for this reassessment (text-only; no third-party
code was extracted or run):

* uncle 5b22814 set: READ-FIRST, Full Review, EXTENSIVE-HANDOFF,
  START-HERE brief, Remaining-Implementation-Queue.csv,
  Device-Coverage.csv and the gateway probe script (read, not run
  here -- its N2/N3/N4 findings were already fixed in the base
  tree).  For every model below those files carry only the queue
  classification/remaining-work text already recorded in this
  tree; they contain no new caller, serializer, session or capture
  evidence for any of them.
* base reports REPORT-FIX-ALL-2026-12-13.md, REPORT-QUEUE.md and
  REPORT-BLOCKED-2026-12-13.md.
* local inputs ``impl-blocked-0.6.8/inputs/``:
  Govee-v0.6.8-Device-Coverage-Details.json and
  Govee-v0.6.8-Device-by-Device-Coverage.md (rows for all models
  below; classification/asset evidence only, no layout), and the
  teh-hippo 7a9b07a tree (text search: none of the models below
  appears in it).
* Brady-Woods ``spec/devices.yaml``: NOT available in local inputs
  or the uncle set, so the R16D0 row (grammar/support tier) is
  still unread.  Only the previously recorded PyPI 1.8.0 README
  lead exists; no alias is registered.

Result: nothing below became implementable from those sources, so
nothing was wired by that reassessment.  Investigation batch 1
(2026-12-13) later recovered the exact R16D0 row and H5610
advertisement layout and wired both; their records below are
``completed=True`` with the remaining limits named, and every
other record stays ``completed=False``.  This module is the single
machine-readable record naming, per model, the exact missing
caller, serializer, session/transport and capture, so "blocked"
is never silently read as "completed" (pinned by tests).  It imports nothing from the package, opens
no session, builds no frame and operates no valve; the detailed
per-area records remain in ``gateway_blocked.py`` (gateway four +
H5901 fail-safe checklist), ``sensor_family_protocol.py``
(source-only boundaries), ``community_family_protocol.REFUSALS``
and ``const.WORKER_C_RESOLVED_ROUTES_20261213`` -- tests cross-check
this registry against those so the records cannot drift apart.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "BlockedRouteRecord",
    "BLOCKED_ROUTE_RECORDS",
    "blocked_route_record",
    "SOURCES_CHECKED_BATCH2",
    "SOURCES_CHECKED_BATCHA",
    "SOURCES_CHECKED_BATCHA_FINAL",
    "SOURCES_CHECKED_BATCHB_B8061B6",
    "SOURCES_CHECKED_BATCHC_B8061B6",
    "SOURCES_CHECKED_INVESTIGATION_BATCH2",
    "SOURCES_CHECKED_QUEUEB_91650C5",
    "SOURCES_CHECKED_QUEUE_82657BD",
    "QUEUEB_SCOPE",
    "QUEUE_82657BD_SCOPE",
]

SOURCES_CHECKED_BATCH2: tuple[str, ...] = (
    "uncle-2026-12-13/5b22814: READ-FIRST, Full Review, "
    "EXTENSIVE-HANDOFF, START-HERE brief, Remaining-Implementation-"
    "Queue.csv, Device-Coverage.csv, gateway probe script (text)",
    "base REPORT-FIX-ALL-2026-12-13.md / REPORT-QUEUE.md / "
    "REPORT-BLOCKED-2026-12-13.md",
    "local inputs: Govee-v0.6.8-Device-Coverage-Details.json + "
    "Govee-v0.6.8-Device-by-Device-Coverage.md (asset/classification "
    "rows only for these models)",
    "local inputs hippo-7a9b07a tree, text search only: none of "
    "these models appears",
    "Brady-Woods spec/devices.yaml: not present in local inputs or "
    "the uncle set (not read; R16D0 grammar still unread)",
)

SOURCES_CHECKED_BATCHA: tuple[str, ...] = SOURCES_CHECKED_BATCH2 + (
    "batch A 2026-12-13: lasswellt/govee-homeassistant "
    "api/probe_thermometer.py + api/ble_packet.py read text-only via "
    "GitHub connector (HEAD 1bc6e2f; builders, big-endian int16, "
    "status offsets 10/26/42/58 retrieved -- implemented in "
    "meat_probe_protocol.py)",
    "batch A: homebridge-govee main ad78e97 text search/read: "
    "H5196/H5199/H5610 in sensorProbe list but lib/device/"
    "sensor-probe.js offers no tiles/readings; issue #1425 beta "
    "11.41.1-beta.17 H5610 decode commit not in main, layout still "
    "absent; lasswellt code search: H5210 0 hits, H5196/H5199 only "
    "copied homebridge constants, no register map",
    "batch A: in-tree cloud lane is Developer-API-key only (no "
    "account password by design, config_flow.py); no AWS IoT "
    "account transport exists to wire the H5192/H5194 pull route",
)

SOURCES_CHECKED_BATCHA_FINAL: tuple[str, ...] = SOURCES_CHECKED_BATCHA + (
    "final batch A 2026-12-13 public text reads: Brady-Woods "
    "govee-ble-local PyPI README (latest 1.10.0; R16D0 still only "
    "the pact-(2,1) BK row grouped with H6076/H8076, walk/tint "
    "mentioned, no devices.yaml row text) + GitHub read tools: "
    "Brady-Woods/govee-ble-local get_file_contents "
    "spec/devices.yaml 404 and code search 0/incomplete (repo not "
    "readable from here); FCC 2A7VD-H6076AB filing lists R16D0 "
    "label under H6076AB (identity only, no grammar)",
    "final batch A: homebridge-govee issue #1425 comments "
    "(2026-12-11: beta 11.41.1-beta.17 per-probe temp + base "
    "battery from Bluetooth) + main ad78e97 code search (H5610 "
    "only in constants/model-snapshot; latest branch = ad78e97, "
    "no beta branch) -- beta diff/layout still not retrieved",
    "final batch A: lasswellt/govee-homeassistant @1bc6e2f code "
    "search: H5196/H5199/H5610 only copied homebridge constants "
    "(+ H5199 quarantine test), H5210 0 hits; homebridge main "
    "code search H5210/H1880 0 hits; HA govee_ble supported list "
    "has no H5210/H5196/H5199/H5610",
    "final batch A: Govee official WLAN guide "
    "(app-h5.govee.com/user-manual/wlan-guide, read 2026-12-13) "
    "lists H1880 Tri-Zone Galaxy Light Projector under LAN API "
    "Supported Products with generic turn/brightness/colorwc/"
    "devStatus commands (Kelvin 2000-9000); R16D0/H5610 absent "
    "from that guide; damient/govee-toolkit "
    "docs/lan-supported-devices.md @3110d139 (retrieved "
    "2026-11-30) rows H1880 listed/not-verified; H1880 Matter "
    "cert CSA263W8MAT54456-24 (separate route)",
)

SOURCES_CHECKED_BATCHB_B8061B6: tuple[str, ...] = SOURCES_CHECKED_BATCHA_FINAL + (
    "batch B b8061b6 2026-12-13: uncle-2026-12-13/b8061b6 "
    "READ-FIRST + Full Review + Remaining-Implementation-Queue.csv "
    "+ Device-Coverage.csv rows for H5040/H5041/R5044/H5151/H5054/"
    "H5023/H5024/H5026/H5129/H5196/H5199/H5210/H5610 (classification/"
    "asset text only; no new caller/serializer/session/capture); "
    "base tree 8c1aad42 reports REPORT-BLOCKED-FINAL/BATCHB-FINAL/"
    "BATCHA-FINAL etc. (single-artifact blockers, not redone)",
    "batch B local evidence text-only: impl-blocked-0.6.8/inputs "
    "coverage-details JSON + device-by-device MD (asset/"
    "classification rows, lan_dependency_features null for scope "
    "models) and hippo-7a9b07a tree text search (none of the scope "
    "models appears); whole govee-review text scan found only "
    "copies of the same coverage/uncle material, no capture/layout",
    "batch B public text reads 2026-12-13 (search only, nothing "
    "extracted/run): H5610/H5210/H5129/H5196/H5199 searches return "
    "no advertisement/register layout (generic Govee BLE lists omit "
    "them); H5040/H5151/H5054 results confirm account/BFF warnMessage "
    "polling via H5040 and H5151 batch upload, no local gateway "
    "session; H5026 FCC 2AQA6-H5026 is a Wi-Fi smart motion sensor/"
    "camera (2402-2480 MHz, Wi-Fi DTS test report), refining its "
    "transport from unknown to Wi-Fi camera -- still no local "
    "motion/photo protocol",
)

SOURCES_CHECKED_BATCHC_B8061B6: tuple[str, ...] = SOURCES_CHECKED_BATCHA_FINAL + (
    "batch C b8061b6 2026-12-13: uncle b8061b6 READ-FIRST/Full "
    "Review/Remaining Queue/Coverage CSVs; local govee-review text "
    "search (deduplicated); teh-hippo 7a9b07a speculative .ksy text "
    "for H1771/H1AB2/H705A/H607C/H60B0/H6181 (read only, not run); "
    "public manual/product/PyPI text for H1162/H5089/H60B0/R16D0 -- "
    "no exact frame layout found for H1162 controller functions, "
    "H5089 steady RGB, H1250/H1880 zones or R16D0 grammar",
)

SOURCES_CHECKED_INVESTIGATION_BATCH2: tuple[str, ...] = (
    "investigation batch 2 2026-12-13: uncle APK investigation "
    "READ-FIRST + Results (H5196/H5199 local BLE map, account "
    "MQTT bootstrap/session) and extracted evidence packet "
    "(H5196-H5199-controller-map.csv, recovered-7.5.30/h5199, "
    "classes3 com.govee.iot, classes9 base2home.iot/account); "
    "SHA256SUMS.json verified for all 2937 packet files; 23 "
    "offline reference tests re-run green",
)

SOURCES_CHECKED_BATCH5: tuple[str, ...] = SOURCES_CHECKED_BATCHC_B8061B6 + (
    "batch 5 investigation 2026-12-13: uncle Results MD + "
    "LightRgbController/LightModeInfo/ModeColor decompile "
    "(H5089 command 0x1B, selector 5, COLOR submode 13); "
    "H5127ParseUtils/Controller4TeRange; gateway push "
    "Type/Msg/H5054Msg; govee-ble-local 1.10.0 generated "
    "routes for the omitted set (MIT)",
)

SOURCES_CHECKED_QUEUEB_91650C5: tuple[str, ...] = SOURCES_CHECKED_BATCH5 + (
    "queue-B 91650c5: Full Review + Remaining-Implementation-Queue.csv "
    "+ Device-Coverage.csv rows for every Queue-B SKU; evidence "
    "apk-supplement (AbsGroupFactor/Info4BleIotDevice/OtaType/"
    "NewRgb2TLUtil/DiyConfig/DIY/music -- N3/DIY scope, no Queue-B "
    "caller/serializer/session) and apk-traces controllers/comm "
    "(generic SecretKeyController/B1-B2 grammar only, no H613G/H6192 "
    "session/encryption-version caller; no H5040/H5041/R5044/H5054/"
    "H5023/H5024/H5026/H5081/H5210/H5192/H5194/H5129/H1250/H1880/"
    "H601F/R6842/H3010-13/H7106/H7112/H7149 caller) and "
    "h5901-older-recovered (H5044 gateway only); 49 unmatched checked "
    "against profiles/LAN table/generated rows in-tree: none present, "
    "per-SKU single-artifact blockers in omitted_investigation",
)

SOURCES_CHECKED_QUEUE_82657BD: tuple[str, ...] = SOURCES_CHECKED_QUEUEB_91650C5 + (
    "queue 82657bd: Readiness Review Remaining APK-scoped "
    "limitations + evidence ZIP (Category.java BK constant "
    "confirmed; review scripts/logs); 91650c5 + f175b9e evidence "
    "ZIPs extracted in full (apk-supplement DIY/music, apk-traces "
    "controllers/comm 7.6.21 incl. SubModeAbsMusic/"
    "ModeControllerNoEvent/MusicModeComposeController and every "
    "native-setting controller); investigation evidence ZIP "
    "extracted in full (2938 files: classes2-13, recovered-7.5.30, "
    "older-targeted/existing, source-census) and searched per "
    "candidate -- H1162 only rgblight set membership + hint "
    "manager, H3010-13 no Java hit (goods411 h7020 row only), "
    "R6842 no hit and KmpH6840Protocol class absent (goods381 "
    "dispatch only), H7106/H7112/H7149 Timer/Thermometer support "
    "predicates + H7106TempConfigObject reference only, "
    "H1250/H1880 codecs present but no transport wrapper, "
    "R2A80/R2A81 goods327 scenes op set {0,1,2,3} with ScenesM "
    "catalogue absent and new-music negatively evidenced, "
    "native settings: no DelayClose/AutoTime/Volume/Logo/"
    "MainSwitch/WorryFree caller, sleep/wake parse-only in named "
    "Info4Detail families, ControllerOnOffMemory callers named "
    "but class absent; no newer APK pulled (7.6.21/7.7.10 scope)",
)

#: Queue-B scope SKUs (91650c5 remaining evidenced local work).
QUEUEB_SCOPE: tuple[str, ...] = (
    "H5040", "H5041", "R5044", "H5054", "H5023", "H5024", "H5026",
    "H5081", "H5210", "H5192", "H5194", "H5129", "H5109", "H5310",
    "H1250", "H1880", "H601F", "R6842", "H3010", "H3011", "H3012",
    "H3013", "H7106", "H7112", "H7149", "H613G", "H6192",
)

#: 82657bd queue scope (readiness-review remaining limitations).
QUEUE_82657BD_SCOPE: tuple[str, ...] = QUEUEB_SCOPE + (
    "H6057", "H6078", "H7033", "H7037", "H610B", "H705A",
    "H1162", "R16D0", "R2A80", "R2A81", "H613G", "H6192",
)

PURE_GRAMMAR_SIX: tuple[str, ...] = (
    "H5040", "H5041", "H5151", "R5044", "H5901", "H601F",
)


@dataclass(frozen=True, slots=True)
class BlockedRouteRecord:
    """One still-blocked route, with the exact missing pieces."""

    model: str
    bucket: str
    evidenced: str
    missing_caller: str
    missing_serializer: str
    missing_session: str
    missing_capture: str
    next_unblocker: str
    sources_checked: tuple[str, ...] = SOURCES_CHECKED_BATCH2
    completed: bool = False


def _gateway(model: str, evidenced: str, caller: str) -> BlockedRouteRecord:
    return BlockedRouteRecord(
        model=model,
        bucket="PURE_GRAMMAR_ONLY",
        evidenced=evidenced,
        missing_caller=caller,
        missing_serializer=(
            "sub-device enumeration/info-read reply layout for this "
            "gateway (the H5042/H5043/H5044 layouts must not be "
            "inherited by name)"
        ),
        missing_session=(
            "gateway entry/discovery identity (advertised BLE name), "
            "GATT UUIDs and a steady-state local session; no entry "
            "is registered for this model"
        ),
        missing_capture=(
            f"BLE capture of the app connecting to an {model} "
            "outside pairing: advertisement name/hex, GATT UUIDs, "
            "frames, firmware"
        ),
        next_unblocker=(
            "that capture, tracing a sub-device info-read controller "
            f"for {model} in the APK"
        ),
    )


BLOCKED_ROUTE_RECORDS: dict[str, BlockedRouteRecord] = {
    # --- pure-grammar six: gateway four -------------------------------
    "H5040": _gateway(
        "H5040",
        "Wi-Fi gateway for 433 MHz sub-devices (APK H5040DeviceModel/"
        "SkuH5040; H5023/H5024/H5054 pair through it, needBle=false "
        "on the leaves); pure gateway helpers exist, no live entry; "
        "sub-device state is cloud-push only in evidence",
        "no traced sub-device info-read controller for H5040",
    ),
    "H5041": _gateway(
        "H5041",
        "gateway variant (APK H5041MainModel/SkuH5041 only; asset "
        "listing in 7.6.21/7.7.10); pure helpers, no live entry",
        "no traced sub-device info-read controller for H5041, and "
        "which sub-device families it serves is unknown",
    ),
    "H5151": BlockedRouteRecord(
        model="H5151",
        bucket="PURE_GRAMMAR_ONLY",
        evidenced=(
            "investigation batch 4: legacy GATT session traced "
            "(494e5445-...-4857/2011/2012, goods 65 pact (1,1)) "
            "and gateway-info acquisition wired read-only "
            "(indicator/versions/Wi-Fi MAC compose minus its "
            "sync-time WRITE, EE 17 Wi-Fi notify, diagnostic "
            "entities, manual entry).  This record now covers "
            "only the remaining sub-device route"
        ),
        missing_caller=(
            "a traced leak/thermo sub-device info-read caller "
            "for H5151 (Controller4SubDeviceUuids writes a "
            "supplied list; it does not enumerate children)"
        ),
        missing_serializer=(
            "sub-device enumeration/info-read reply layout; "
            "BleProtocolUtils.parseVersion/parseWifiMac "
            "formatting (raw hex published instead)"
        ),
        missing_session=(
            "advertised BLE name/identity (manual entry only) "
            "and steady-state poll safety proof"
        ),
        missing_capture=(
            "H5151 BLE capture outside binding with bound "
            "leak/thermo sub-devices: advertisement, GATT "
            "UUIDs, frames, firmware"
        ),
        next_unblocker=(
            "that capture, tracing an H5151 sub-device "
            "info-read controller and reply layout in the APK"
        ),
    ),
    "R5044": _gateway(
        "R5044",
        "catalogue gateway variant only; product name 'Smart "
        "Gateway 1s' matches H5044, which is a name match only and "
        "NOT protocol evidence -- no alias is registered",
        "any APK class/caller tying R5044 to the traced H5044 read "
        "controllers",
    ),
    # --- pure-grammar six: valve + Matter -----------------------------
    "H5901": BlockedRouteRecord(
        model="H5901",
        bucket="PURE_GRAMMAR_ONLY",
        evidenced=(
            "investigation batch 4: real SNO gateway caller "
            "traced and wired -- H5901GWBleManager over the "
            "H5044 session, Convert2GWController wrapper "
            "(33 70 [sno] + origin bytes 1..16) wrapping "
            "Controller4ToggleValve, GwReadStatusController "
            "AA 04 [sno], H5901Utils.D status parser (offline "
            "is unknown, never closed; valve bit valid[15] "
            "bit0) for AA 04 + EE 32/EE 34, EE 71 ack shape "
            "(identity only, never state proof).  Status "
            "entities publish from fresh replies; the valve "
            "write is sent only through the guarded opt-in "
            "default-refuse path (fresh online status, "
            "duration bound, reported-bit readback, fail-safe "
            "close on exception/cancellation/uncertain send); "
            "no entity/service exposes it and no poll writes"
        ),
        missing_caller=(
            "a direct-BLE caller/session for H5901 (advertised "
            "identity, direct GATT proof, direct-read reply "
            "layouts) and any HA entity/service opt-in surface "
            "(deliberately absent)"
        ),
        missing_serializer=(
            "physical close-execution proof (EE 71 ack "
            "callback synthesises a zero reply) and "
            "failure-reporting semantics beyond the raw "
            "error byte"
        ),
        missing_session=(
            "direct-BLE session proof and a Developer-API "
            "capability dump"
        ),
        missing_capture=(
            "hardware fail-safe observations (power-loss and "
            "disconnect valve state, duration-bound "
            "enforcement) and a gateway capture confirming "
            "the traced frames on real firmware"
        ),
        next_unblocker=(
            "those hardware observations; the remaining "
            "unproven items in "
            "gateway_blocked.H5901_FAIL_SAFE_PROOF stay "
            "labelled unproven (gateway-reply-mapping is now "
            "traced).  Until then the valve path stays "
            "opt-in/default-refuse and is never operated by "
            "a poll or entity"
        ),
    ),
    "H601F": BlockedRouteRecord(
        model="H601F",
        bucket="PURE_GRAMMAR_ONLY",
        evidenced=(
            "Matter-only local route (manual Matter Guide; Hubitat: "
            "no LAN API, just Matter; govee-local-api #182 open "
            "request, no LAN row, absent from HA govee_light_local); "
            "cloud segmented zones main 6 / ring 0-5 are the cloud "
            "path, not local, and are implemented capability-gated "
            "(cloud_api.SEGMENTED_ZONE_MODELS + GoveeCloudZoneLight, "
            "optimistic state, labelled cloud/Matter in "
            "cloud_api.CLOUD_ONLY_ROUTE_NOTES; batch B verified); "
            "final batch B: matter_delegation.py codes the HA "
            "Matter delegation/labelling decision (setup/existing "
            "+ cloud zones, never a local entry here) and cloud "
            "entities carry govee_matter_local_route -- labelling "
            "only, no Matter transport/commissioning in this tree"
        ),
        missing_caller="any local (LAN/BLE) zone caller for H601F",
        missing_serializer=(
            "local zone serializer; cloud zone frames must not be "
            "presented as a local serializer"
        ),
        missing_session=(
            "a Matter transport in this tree (none exists; Matter "
            "belongs to HA's Matter integration)"
        ),
        missing_capture=(
            "none that would create a LAN/BLE route; a Matter "
            "commissioning/endpoint dump would only confirm the "
            "Matter route"
        ),
        next_unblocker=(
            "local control is HA Matter's job (scope decision "
            "recorded batch B: cloud zones shipped here, Matter "
            "labelled, no LAN/BLE invented); only exact evidence "
            "of a LAN/BLE serializer would change that"
        ),
    ),
    # --- meat probes ---------------------------------------------------
    "H5192": BlockedRouteRecord(
        model="H5192",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "2-probe meat thermometer; AWS IoT ptReal PULL only -- "
            "never volunteers a reading (lasswellt v2026.9.2 "
            "#174/#185, protocol reference section 6.8 register "
            "map); no BLE advertisement layout (govee-ble has no "
            "H5192)"
        ),
        missing_caller=(
            "live account caller only: read-packet builders "
            "retrieved batch A and implemented "
            "(meat_probe_protocol), and final batch B coded the "
            "guarded opt-in pull/write route over an injected "
            "op.command sender (meat_probe_transport."
            "GuardedMeatProbeRoute, fake-transport tested, "
            "default-off); no production caller supplies a real "
            "account transport yet"
        ),
        missing_serializer=(
            "none for the grammar: signed int16 big-endian, "
            "scale 100.0, sentinel 0xFFFF retrieved batch A; "
            "status/probe/limits parsers implemented"
        ),
        missing_session=(
            "production caller only: account_mqtt.py implements "
            "the traced bootstrap/session/envelope opt-in/"
            "default-off (dynamic endpoint, account-topic "
            "subscribe, TLS 8883, QoS 0, keepalive 300, client "
            "AP/{accountId}/a_{uuid}); remaining are the "
            "credential scope/config-flow decision, a real "
            "mutual-TLS transport + authenticated HTTP caller, "
            "per-device topic lookup, and ptReal cmdVersion -- "
            "see meat_probe_transport.MISSING_AWS_IOT_ARTIFACTS"
        ),
        missing_capture=(
            "already captured upstream (lasswellt #174 fixtures); "
            "no new capture unblocks the in-tree gap"
        ),
        next_unblocker=(
            "credential scope/config-flow decision + real "
            "transport/topic-lookup/cmdVersion caller for the "
            "implemented account_mqtt session (investigation "
            "batch 2); protocol, pull planner, guarded route and "
            "MQTT bootstrap/session/envelope are implemented and "
            "fake-transport tested, opt-in/default-off"
        ),
        sources_checked=SOURCES_CHECKED_INVESTIGATION_BATCH2,
    ),
    "H5194": BlockedRouteRecord(
        model="H5194",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "4-probe sibling of H5192, same AWS IoT ptReal "
            "transport/registers/checksum (lasswellt 4730b8f, "
            "issue #197; status byte 1 = 0x0F, six int16 per probe "
            "16 bytes apart, sentinel 0xFFFF, scale 100.0); no BLE "
            "layout"
        ),
        missing_caller="as H5192 (live AWS IoT caller only; builders implemented)",
        missing_serializer="none for the grammar (big-endian retrieved batch A)",
        missing_session="as H5192 (production caller only)",
        missing_capture="already captured upstream (issue #197)",
        next_unblocker="as H5192 (AWS IoT account transport), on an H5194",
        sources_checked=SOURCES_CHECKED_BATCHA,
    ),
    "H5196": BlockedRouteRecord(
        model="H5196",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "local BLE meat thermometer (1 probe, goods 169): "
            "dedicated pact_h5199 stack recovered (21-controller "
            "map + preset 0x12, GATT 1910/2b11/2b10/2b12, AA03 "
            "heartbeat parser); wired experimental in "
            "h5199_ble_protocol/h5199_coordinator/h5199_entities "
            "with discovery + manual entry, hardware-unverified"
        ),
        missing_caller="none for local BLE (coordinator wired)",
        missing_serializer=(
            "none for polled reads/writes; auto-reduce write "
            "proType unpinned and refused, volume/auto-reduce "
            "firmware gates do not pass for this SKU"
        ),
        missing_session="hardware acceptance on real firmware",
        missing_capture=(
            "real-device session confirming advertised identity, "
            "heartbeat/settings reads, write ack/readback"
        ),
        next_unblocker="hardware acceptance; no source request remains",
        sources_checked=SOURCES_CHECKED_INVESTIGATION_BATCH2,
        completed=True,
    ),
    "H5199": BlockedRouteRecord(
        model="H5199",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "local BLE meat thermometer (2 probes, goods 155): "
            "same recovered pact_h5199 stack, preset probes 1+2; "
            "wired experimental, hardware-unverified"
        ),
        missing_caller="as H5196",
        missing_serializer="as H5196",
        missing_session="as H5196",
        missing_capture="as H5196, on an H5199",
        next_unblocker="as H5196, on an H5199",
        sources_checked=SOURCES_CHECKED_INVESTIGATION_BATCH2,
        completed=True,
    ),
    "H5610": BlockedRouteRecord(
        model="H5610",
        bucket="WIRED_INVESTIGATION_BATCH1",
        evidenced=(
            "exact advertisement layout recovered 2026-12-13: "
            "homebridge-govee 11.41.1-beta.17 decode/validation/ble "
            "(MIT) + APK BcDeviceInfoParseUtil H5610 parser and "
            "BbqConstant.j0 scan prefix (service UUID 0x1056); "
            "22-byte manufacturer record, rotating probe pairs "
            "1-2/3-4/5-6, connected/alarm flags, current/high/low "
            "signed BE16/100 C, FFFF unavailable, base battery + "
            "display-unit flag; wired advertisement-only in "
            "h5610_protocol.py with probe/high/low/battery sensors "
            "and connected/alarm binary sensors; not "
            "hardware-verified, no GATT/cloud/control claim"
        ),
        missing_caller="none for the advertisement route",
        missing_serializer="none for the advertisement route",
        missing_session="none beyond passive advertisement scanning",
        missing_capture=(
            "hardware acceptance capture (known probe temperatures "
            "+ base battery) -- proof does not gate the wiring, "
            "users report back"
        ),
        next_unblocker="hardware acceptance report",
        sources_checked=SOURCES_CHECKED_BATCHA_FINAL,
        completed=True,
    ),
    # --- routes ---------------------------------------------------------
    "R16D0": BlockedRouteRecord(
        model="R16D0",
        bucket="WIRED_INVESTIGATION_BATCH1",
        evidenced=(
            "exact Brady-Woods govee-ble-local 1.8.0 generated row "
            "recovered 2026-12-13 (MIT; cross-checked 1.10.0): "
            "straightfloorlamp, goods 69, app_traced, pact (2,1) "
            "only with pact_required, no encryption/account lock, "
            "7 segments mask 7F00, h60a6 kelvin_tint 2700-6500 K, "
            "brightness 1-100, AC status [color_group, gradual], "
            "AA01 heartbeat, no connect writes; wired as its own "
            "pact-gated EXPERIMENTAL profile (r16d0_protocol.py), "
            "never an H6076 alias; not hardware-verified"
        ),
        missing_caller=(
            "exact R16D0 scene catalogue (scenes stay gated off; "
            "the H6076 catalogue is not borrowed) and 1.10.0-only "
            "session semantics (sync-time connect read, "
            "sleep/wake-with-colour, heartbeat re-read, push_20 "
            "brightness) -- deliberately not mixed into the "
            "complete 1.8.0 row"
        ),
        missing_serializer="none for the wired 1.8.0 row",
        missing_session="none for the wired 1.8.0 row (held, plaintext)",
        missing_capture=(
            "hardware acceptance capture (advertisement name/pact, "
            "AC burst, segment walk) -- proof does not gate the "
            "wiring, users report back"
        ),
        next_unblocker=(
            "exact scene catalogue for scenes; hardware acceptance "
            "report for the wired route"
        ),
        sources_checked=SOURCES_CHECKED_BATCHA_FINAL,
        completed=True,
    ),
    "H5210": BlockedRouteRecord(
        model="H5210",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "thermo-hygrometer mini, 7.7.10 resource-listed only; "
            "no parser class in APK evidence and no community "
            "parser (govee-ble, HA govee_ble, openHAB all lack "
            "H5210); FCC ID 2A7VD-H5210 granted 2026-11-23"
        ),
        missing_caller="any advertisement/GATT caller for H5210",
        missing_serializer=(
            "advertisement layout (company id, offsets, "
            "battery/error byte); sibling layouts must not be "
            "inherited by name"
        ),
        missing_session="passive-scan identity (advertised name)",
        missing_capture=(
            "raw advertisement + scan-response capture with "
            "displayed temperature/humidity/battery and "
            "hardware/firmware versions"
        ),
        next_unblocker="that capture",
        sources_checked=SOURCES_CHECKED_BATCHA_FINAL,
    ),
    "H1880": BlockedRouteRecord(
        model="H1880",
        bucket="LAN_DECLARATION_ONLY",
        evidenced=(
            "Tri-Zone Galaxy Light Projector; APK asset listing "
            "(7.6.21/7.7.10) and, final batch A, Govee's "
            "official WLAN guide lists H1880 under LAN API "
            "Supported Products with generic turn/brightness/"
            "colorwc/devStatus commands (Kelvin 2000-9000) -- "
            "whole-light LAN implemented "
            "(lan_capabilities.WHOLE_LIGHT_ONLY_LAN_RECORDS "
            "0x07, no scenes/segments); Matter cert "
            "CSA263W8MAT54456-24 is a separate route; batch 3 "
            "(uncle investigation 2026-12-13) implemented the APK "
            "effect codec (goods 402, h1250_h1880_effect_protocol: "
            "0x50 envelope, layer records, actions 1-4) -- codec "
            "only, no local transport"
        ),
        missing_caller="local tri-zone/projector-effect transport caller",
        missing_serializer=(
            "transport wrapper/selector/ACK for the implemented "
            "0x50 effect payload; the official LAN guide documents "
            "no zone/effect commands, so none are invented and "
            "the raw payload is never sent to UDP/BLE"
        ),
        missing_session=(
            "BLE session evidence (LAN whole-light session is "
            "the generic guide route, firmware acceptance "
            "unverified -- users report back)"
        ),
        missing_capture=(
            "advertisement identity + app BLE/LAN session capture "
            "exercising projector zone/effect controls"
        ),
        next_unblocker=(
            "whole-light LAN shipped final batch A and effect "
            "codec implemented batch 3; zones/effects still need "
            "that capture or an exact APK transport caller trace"
        ),
        sources_checked=SOURCES_CHECKED_BATCHA_FINAL,
    ),
    "H5081": BlockedRouteRecord(
        model="H5081",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "AWS-only plug: manual Wi-Fi-only (802.11 b/g/n, no "
            "BLE radio); homebridge wiki LAN red / AWS green / "
            "BLE red; legacy cloud-only per govee2mqtt users; plug "
            "row stays insufficient_evidence locally; batch B: the "
            "generic Developer-API path serves it capability-gated "
            "(switch only when a writable powerSwitch is reported, "
            "labelled cloud-only via "
            "cloud_api.CLOUD_ONLY_ROUTE_NOTES, no local claim); "
            "final batch B re-checked tree + coverage inputs + "
            "uncle 5b22814 CSVs: still no LAN/BLE/Matter "
            "evidence (matter_delegation.NOT_MATTER_MODELS "
            "records it explicitly so Matter guidance is never "
            "offered for it)"
        ),
        missing_caller="no local caller exists in evidence",
        missing_serializer="no LAN/BLE serializer exists in evidence",
        missing_session=(
            "no local session is possible on current evidence; "
            "account/AWS lane is not a local route"
        ),
        missing_capture=(
            "none expected to help; a LAN-API response from a "
            "real H5081 would contradict the manual/wiki and "
            "would need firmware recorded"
        ),
        next_unblocker=(
            "cloud path shipped capability-gated (batch B); a "
            "Developer-API capability dump from a real H5081 "
            "account would confirm which instances it reports, "
            "and only evidence of a local transport "
            "(contradicting current sources) would add a local "
            "route"
        ),
    ),
    "H1250": BlockedRouteRecord(
        model="H1250",
        bucket="LAN_DECLARATION_ONLY",
        evidenced=(
            "ceiling light; whole-light LAN declaration evidenced "
            "(govee-local-api 3.3.1 row recorded in coverage "
            "details: features 0x17 RGB/Kelvin/brightness/scenes, "
            "segment count=0, conditional on firmware LAN API; "
            "uncle 5b22814 queue row same) and implemented batch "
            "B (lan_capabilities.WHOLE_LIGHT_ONLY_LAN_RECORDS; "
            "previously on/off-only when the installed table "
            "lacked the row, and segment entities leaked when a "
            "newer table rowed 17 segments -- both fixed); zone "
            "control stays refused: ignores LAN ptReal, main "
            "panel outside cloud segment range, dead cloud "
            "main/background toggles suppressed "
            "(homebridge-govee #1333); batch 3 (uncle "
            "investigation 2026-12-13) implemented the APK effect "
            "codec (goods 370, h1250_h1880_effect_protocol: 0x50 "
            "envelope, main/sub zone records, graffiti envelope) "
            "-- codec only, no local transport"
        ),
        missing_caller="local zone caller (account/AWS zone path "
        "is not local)",
        missing_serializer=(
            "transport wrapper/selector/ACK for the implemented "
            "0x50 effect payload (raw payload never sent to "
            "UDP/BLE; H1232/H1252 zone frames not inherited)"
        ),
        missing_session=(
            "a local session that accepts zone frames (LAN ptReal "
            "is ignored in evidence)"
        ),
        missing_capture=(
            "LAN/BLE capture of the app driving H1250 zones "
            "locally, with firmware recorded"
        ),
        next_unblocker=(
            "whole-light LAN shipped batch B, conditional on "
            "firmware LAN API (users report back), and effect "
            "codec implemented batch 3; zones still need that "
            "capture -- dependency segment rows alone do not "
            "settle zone acceptance"
        ),
    ),
    # --- RF leaves / H5026 (batch B b8061b6: were boundary-only) -----
    "H5023": BlockedRouteRecord(
        model="H5023",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "discontinued contact sensor; APK SkuH5023 needBle=false, "
            "pairs through H5040 gateway (433 MHz family); no BLE "
            "advertisement, no local read layout"
        ),
        missing_caller="any local contact-state caller (gateway-local or RF)",
        missing_serializer="gateway-local/RF contact-state layout for H5023",
        missing_session="H5040 gateway entry/session (itself blocked) or SDR ingest",
        missing_capture=(
            "H5040 gateway-local capture reading a bound H5023, or "
            "rtl_433-style RF decode evidence for this SKU"
        ),
        next_unblocker=(
            "that single capture/decode artifact; catalogue membership "
            "and needBle=false do not prove a BLE/LAN route"
        ),
        sources_checked=SOURCES_CHECKED_BATCHB_B8061B6,
    ),
    "H5024": BlockedRouteRecord(
        model="H5024",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "discontinued motion sensor; APK SkuH5024 needBle=false, "
            "pairs through H5040 gateway (433 MHz family)"
        ),
        missing_caller="any local motion-state caller (gateway-local or RF)",
        missing_serializer="gateway-local/RF motion-state layout for H5024",
        missing_session="as H5023",
        missing_capture="as H5023, on an H5024 (motion trips labelled)",
        next_unblocker="that single capture/decode artifact, on an H5024",
        sources_checked=SOURCES_CHECKED_BATCHB_B8061B6,
    ),
    "H5026": BlockedRouteRecord(
        model="H5026",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "smart motion sensor/camera: catalogue/UI only in APK "
            "evidence; batch B public text: FCC 2AQA6-H5026 Wi-Fi "
            "smart motion sensor, 2402-2480 MHz, Wi-Fi DTS test "
            "report, sold as Wi-Fi security-cam motion alarm with "
            "photo capture -- transport is Wi-Fi camera, not an "
            "evidenced BLE/RF leaf; no local protocol traced"
        ),
        missing_caller="any local motion/photo caller for H5026",
        missing_serializer="local motion-event/photo serializer or stream layout",
        missing_session="Wi-Fi camera local session/auth (none evidenced)",
        missing_capture=(
            "LAN capture of the app receiving H5026 motion/photos "
            "locally, or an exact APK caller trace naming its "
            "transport + serializer"
        ),
        next_unblocker=(
            "that single capture/trace; do not register it as a BLE "
            "motion sensor or RF leaf on catalogue wording alone"
        ),
        sources_checked=SOURCES_CHECKED_BATCHB_B8061B6,
    ),
    "H5054": BlockedRouteRecord(
        model="H5054",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "433 MHz RF-only leak leaf (rtl_433 protocols 192/231 "
            "decode it upstream; APK H5054Msg cloud-push alert "
            "types resolved 2026-12-13 and parsed in h5054_alert "
            "(Leaked/BatteryLow/MsForceBind by type, never by "
            "message text; no dry/recovery state, leak state "
            "unknown, no push transport here); "
            "Developer-API bodyAppearedEvent never delivers leak "
            "state; account/BFF warnMessage polling via H5040 is "
            "the upstream cloud path (out of scope: API-key-only)"
        ),
        missing_caller="any in-integration local leak-state caller",
        missing_serializer="gateway-local leak layout, or SDR ingest design",
        missing_session="H5040 gateway-local session or SDR/rtl_433 ingest",
        missing_capture=(
            "gateway-local protocol capture (H5040) or a "
            "Developer-API state dump showing a live leak value"
        ),
        next_unblocker=(
            "that single capture/dump, or an explicit SDR/rtl_433 "
            "ingest design decision; upstream rtl_433 decoding is "
            "not an in-integration acquisition path"
        ),
        sources_checked=SOURCES_CHECKED_BATCHB_B8061B6,
    ),
    "H5129": BlockedRouteRecord(
        model="H5129",
        bucket="DISPUTED_SENSOR_MAPPING",
        evidenced=(
            "APK says Outdoor Motion Sensor (H5121 family; pure "
            "motion-settings grammar cmds 0x01/0x03 traced and, "
            "batch A, wired: GATT read/write+readback in "
            "passive_sensor_coordinator + config switch/select "
            "entities); batch B b8061b6 (review B4): removed the "
            "older weaker H5129 exchange (command-byte-only reply "
            "matching, no policy boundary) and the unreachable "
            "duplicate switch/select factory branches -- public "
            "helpers now route through the strict settings session "
            "and H5127 strict switch is reachable; "
            "community reference parses a 6-byte climate payload "
            "reusing the H5075 fixture, so climate entities exist "
            "only as unverified diagnostic; 7.6.21 has no H5129 "
            "parser/layout"
        ),
        missing_caller="motion advertisement caller/classifier (settings caller wired batch A)",
        missing_serializer=(
            "motion advertisement layout, and proof whether the "
            "climate payload is real or a reference error"
        ),
        missing_session="none beyond active scanning, once the "
        "layout is settled",
        missing_capture=(
            "raw advertisement + scan-response captures across "
            "idle, motion in dark/light, light-sensor on/off and "
            "repeated triggers, with hardware/firmware versions"
        ),
        next_unblocker="that capture set; until then no motion "
        "coverage is claimed and climate stays unverified "
        "(motion settings entities are wired, motion detection "
        "is not)",
        sources_checked=SOURCES_CHECKED_BATCHA,
    ),
    # --- batch C b8061b6: accessory / remainder records -------------
    "H1162": BlockedRouteRecord(
        model="H1162",
        bucket="ACCESSORY_FUNCTIONS_UNIMPLEMENTED",
        evidenced=(
            "Music Sync Box II controller accessory, NOT a light: "
            "manual/product text evidences Bluetooth group control "
            "of up to 7 other Govee lights, 22 music modes, battery "
            "power, one button (short press standby/on, 3s long "
            "press power-off, five short presses reset) and app "
            "Bluetooth pairing; Brady-Woods docs mention an H1162 "
            "family held-link row read on every poll.  Batch 5 "
            "2026-12-13: exact generated row (goods87, pact 1,1, "
            "power only, f_01 light_nonzero) wired as simple-power "
            "appliance with H1163/H1167/H1168; no light profile.  "
            "Controller functions remain the blocked work"
        ),
        missing_caller=(
            "APK caller trace for H1162 controller functions "
            "(pairing, group/member selection, music mode/"
            "sensitivity, standby/power, battery/status)"
        ),
        missing_serializer=(
            "discovery identity, GATT UUIDs, auth/session, command "
            "frames and status replies -- none evidenced locally "
            "or in public text reads"
        ),
        missing_session="BLE session identity for the accessory",
        missing_capture=(
            "BLE capture of the app pairing/controlling H1162: "
            "advertisement name/hex, GATT UUIDs, frames/replies "
            "for power/standby, music mode/sensitivity, group/"
            "member selection, battery/status, firmware/hardware"
        ),
        next_unblocker=(
            "that capture or the APK caller trace; until then no "
            "generic light/music selector is invented for H1162"
        ),
        sources_checked=SOURCES_CHECKED_BATCHC_B8061B6,
    ),
    "H5089": BlockedRouteRecord(
        model="H5089",
        bucket="PARTIAL_APPLIANCE_GRAMMAR",
        evidenced=(
            "outlets/total/night-light on+value/child-lock wired; "
            "steady night-light RGB wired experimental 2026-12-13 "
            "from the uncle investigation trace "
            "(NightLightFragment4Color -> changeLightRgb -> "
            "LightRgbController: 3A 1B 05 0D RR GG BB 0000, read "
            "AA 1B 05, RGB unswapped/unscaled, Kelvin big-endian); "
            "wake/sleep enable plus named fields wired "
            "experimental as fresh-read merge-write with readback "
            "verification, preserving extra/repeat/wake_time/"
            "close_time/cur_time/RGB/kelvin exactly"
        ),
        missing_caller="wake/sleep unknown-field semantics (local BLE)",
        missing_serializer=(
            "semantics of extra/repeat/wake_time/close_time/"
            "cur_time untraced; steady-colour Kelvin range and "
            "scene/DIY submode payloads not evidenced, so no "
            "colour-temperature mode is exposed"
        ),
        missing_session="none beyond the authenticated plug session",
        missing_capture=(
            "BLE capture of the app setting wake/sleep timers "
            "and steady colour temperature (write + reply, "
            "firmware) for the unknown field semantics and "
            "Kelvin range"
        ),
        next_unblocker=(
            "that capture; until then the unknown schedule "
            "fields stay unlabelled and preserved only, and "
            "steady colour is RGB-only"
        ),
        sources_checked=SOURCES_CHECKED_BATCH5,
    ),
    "H60B0": BlockedRouteRecord(
        model="H60B0",
        bucket="PARTIAL_NATIVE_GRAMMAR",
        evidenced=(
            "whole-light RGB/brightness, top/side/bottom sub-light "
            "power, top ripple speed, bottom Kelvin and onboard "
            "music preset select wired; music sensitivity byte "
            "wired (default 99 preserves the shipped frame, "
            "re-sends only a locally known preset); pure power-on/"
            "source-info/music-palette-body layouts pinned"
        ),
        missing_caller=(
            "Custom palette upload/activation caller and status/"
            "readback caller with firmware/Pact revision"
        ),
        missing_serializer=(
            "A3 transport/ACK/activation semantics for Custom and "
            "the status reply domains; hippo music mode naming "
            "conflicts with shipped preset names, so presets are "
            "not renamed on that evidence alone"
        ),
        missing_session="none beyond the existing BLE session",
        missing_capture=(
            "exact H60B0 BLE capture or APK caller trace for "
            "Custom palette upload/activation and status replies, "
            "with firmware/Pact revision"
        ),
        next_unblocker=(
            "that capture/trace; until then Custom/live palette "
            "and readback stay unwired and state stays optimistic/"
            "unknown until set locally"
        ),
        sources_checked=SOURCES_CHECKED_BATCHC_B8061B6,
    ),
    "H613G": BlockedRouteRecord(
        model="H613G",
        bucket="SECRET_KEY_SESSION_MISSING",
        evidenced=(
            "exact app-traced generated row (goods2, stringlightv2, "
            "pacts (2,1)/(1,1)/(2,2)/(1,2)/(10,1)/(10,2), RGB/CT "
            "2000-9000K, brightness 20-254 with by-pact 1..100 at "
            "10,x) with encryption=secret_key_pairing; generic "
            "SecretKeyController AA B1 read / 33 B2 check grammar "
            "traced (91650c5 traces) and builders exist; plug "
            "coordinator B1/B2 session exists but with plug frame-"
            "encryption assumptions"
        ),
        missing_caller=(
            "light-session caller tying H613G to B1/B2 ordering, "
            "command-byte overrides and the stringlightv2 static "
            "grammar after authentication"
        ),
        missing_serializer=(
            "exact static RGB/CT frame form for goods2 after the "
            "secret-key gate (not in the supplied traces)"
        ),
        missing_session=(
            "whether a frame-encryption handshake (and which "
            "version) precedes B1/B2 for this SKU, token "
            "persistence/re-pair semantics in the light coordinator"
        ),
        missing_capture=(
            "BLE capture of the app connecting to an H613G: "
            "advertisement/pact, handshake, B1/B2, then power/"
            "brightness/RGB/CT frames, firmware"
        ),
        next_unblocker=(
            "that capture, or the exact generated-row wire forms "
            "+ session kind for goods2; until then no profile is "
            "registered rather than compounding a guessed session"
        ),
        sources_checked=SOURCES_CHECKED_QUEUEB_91650C5,
    ),
    "H6192": BlockedRouteRecord(
        model="H6192",
        bucket="SECRET_KEY_SESSION_MISSING",
        evidenced=(
            "exact app-traced generated row (goods143, "
            "stringlightv2, pact (1,1), RGB/CT 2000-9000K) with "
            "encryption=secret_key_pairing; generic B1/B2 grammar "
            "as H613G"
        ),
        missing_caller="as H613G, for goods143",
        missing_serializer=(
            "exact static RGB/CT frame form for goods143 after "
            "the secret-key gate"
        ),
        missing_session=(
            "frame-encryption handshake/version before B1/B2, "
            "token persistence/re-pair semantics (as H613G)"
        ),
        missing_capture=(
            "BLE capture of the app connecting to an H6192, as "
            "H613G"
        ),
        next_unblocker=(
            "that capture, or exact goods143 wire forms + "
            "session kind; no profile until then"
        ),
        sources_checked=SOURCES_CHECKED_QUEUEB_91650C5,
    ),
    "CATALOGUE_BASIC_374": BlockedRouteRecord(
        model="CATALOGUE_BASIC_374",
        bucket="CATALOGUE_BASIC_QUALIFICATION_REMAINDER",
        evidenced=(
            "369 catalogue-basic SKUs basic-confirmed on the "
            "generic legacy RGB profile (power/brightness/static, "
            "RGB only); 0 newly featured on BLE; LAN Kelvin/"
            "scenes/segments declarations are not BLE evidence "
            "and RGBIC catalogue membership is not a segment frame"
        ),
        missing_caller=(
            "per-SKU/family APK serializer/caller trace for any "
            "richer BLE feature (CT/scenes/music/segments/"
            "readback/DreamView)"
        ),
        missing_serializer="exact-SKU richer BLE frame layouts",
        missing_session="per-SKU BLE session/identity where richer",
        missing_capture=(
            "per SKU/family: exact APK trace or BLE capture "
            "showing the richer function, with revision/Pact/"
            "firmware -- there is no single generic artifact"
        ),
        next_unblocker=(
            "that per-SKU evidence; until then unknown capability "
            "stays explicit and no richer feature is demanded "
            "from hardware without evidence"
        ),
        sources_checked=SOURCES_CHECKED_BATCHC_B8061B6,
    ),

}


def blocked_route_record(model: str) -> BlockedRouteRecord | None:
    """The batch-2 blocked-route record for *model*, or None."""
    return BLOCKED_ROUTE_RECORDS.get(model.strip().upper())
