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
nothing is wired here.  This module is the single machine-readable
record naming, per model, the exact missing caller, serializer,
session/transport and capture, so "blocked" is never silently
read as "completed" (``completed`` is False for every record and
is pinned by tests).  It imports nothing from the package, opens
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
    "H5151": _gateway(
        "H5151",
        "Bluetooth Wi-Fi gateway (APK h5151 BleConstants command "
        "bytes exist but their values are not recorded in supplied "
        "evidence, so no frame is built; leak/thermo sub-device UI)",
        "no traced leak/thermo sub-device info-read controller "
        "for H5151",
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
            "pure APK grammar traced (IoT status parser, direct-BLE "
            "read builders, gateway AA 04 [sno] status read, "
            "direct-BLE valve frame); batch C: the gateway "
            "coordinator publishes a diagnostic uninterpreted-"
            "status entity (sno/type echo + raw hex, valve state "
            "unknown) and h5901_valve.GuardedH5901Valve codes the "
            "defensive experimental direct-BLE valve path "
            "(explicit opt-in, unknown-state refusals, duration "
            "bound, readback timeout with fail-safe close, never "
            "default-on) -- but no live direct session supplies "
            "it, and valve writes through a gateway stay refused "
            "(no sno-addressed gateway valve-write frame traced)"
        ),
        missing_caller=(
            "a live local caller for valve/status control (gateway "
            "reply mapping onto H5901IotStatus is unproven -- the "
            "traced layout misreads gateway valid bytes)"
        ),
        missing_serializer=(
            "close-command acknowledgement reply layout and "
            "failure-reporting fields (stuck valve/no-water/low "
            "battery)"
        ),
        missing_session=(
            "direct-BLE session proof and a Developer-API "
            "capability dump; fail-safe proof is the gate, not "
            "session plumbing"
        ),
        missing_capture=(
            "gateway/direct-BLE capture of the app reading/closing "
            "H5901 outside binding, plus hardware fail-safe "
            "observations (power-loss and disconnect valve state, "
            "duration bound enforcement)"
        ),
        next_unblocker=(
            "a traced direct-BLE session for H5901 (advertised "
            "identity, GATT UUIDs, read-reply layouts) to supply "
            "the guarded controller, or a traced sno-addressed "
            "gateway valve-write frame; the six fail-safe items "
            "in gateway_blocked.H5901_FAIL_SAFE_PROOF remain "
            "unproven and are labelled as such (proof is not "
            "the gate per user direction, but untraced routing/"
            "session is); until then the gateway route refuses "
            "and the valve is never operated"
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
            "an AWS IoT account transport in this tree (ptReal "
            "here is LAN-only): endpoint, publish/subscribe "
            "topics, login/token flow, payload addressing beyond "
            "op.command, and session parameters are evidenced "
            "nowhere checked -- see meat_probe_transport."
            "MISSING_AWS_IOT_ARTIFACTS; none is invented"
        ),
        missing_capture=(
            "already captured upstream (lasswellt #174 fixtures); "
            "no new capture unblocks the in-tree gap"
        ),
        next_unblocker=(
            "an AWS IoT account transport (account login + MQTT "
            "ptReal publish/subscribe) -- a scope/design decision, "
            "since this tree's cloud lane is Developer-API-key only "
            "with no account password by design; the protocol, "
            "pull planner and state tracker are implemented and "
            "exact-frame tested in meat_probe_protocol.py (batch A) "
            "and the guarded injected-transport route in "
            "meat_probe_transport.py (final batch B) -- what "
            "remains is exactly the traced endpoint/topic/login/"
            "addressing artifacts plus the credential scope "
            "decision, not more protocol code"
        ),
        sources_checked=SOURCES_CHECKED_BATCHA,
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
        missing_session="as H5192 (no AWS IoT account transport)",
        missing_capture="already captured upstream (issue #197)",
        next_unblocker="as H5192 (AWS IoT account transport), on an H5194",
        sources_checked=SOURCES_CHECKED_BATCHA,
    ),
    "H5196": BlockedRouteRecord(
        model="H5196",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "Wi-Fi meat thermometer, catalogue only; no broadcast "
            "parser, no cloud dump, no register map; govee-ble has "
            "no H5196; family resemblance to H5192/H5194 is not "
            "per-SKU transport proof"
        ),
        missing_caller="any exact APK/community caller for H5196",
        missing_serializer="per-SKU register/advertisement layout",
        missing_session=(
            "which transport answers for H5196 (AWS IoT pull, BLE "
            "advertisement or other) is unproven"
        ),
        missing_capture=(
            "AWS IoT capture with known probe temperatures (as "
            "lasswellt #174 did for H5192) or raw advertisement "
            "capture"
        ),
        next_unblocker=(
            "per-SKU register map or a Developer-API "
            "capability/state dump"
        ),
        sources_checked=SOURCES_CHECKED_BATCHA_FINAL,
    ),
    "H5199": BlockedRouteRecord(
        model="H5199",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "Wi-Fi meat thermometer (2 probes, Wi-Fi + Bluetooth "
            "base per manual); APK UI resources only, no broadcast "
            "parser, no register map; govee-ble has no H5199"
        ),
        missing_caller="any exact APK/community caller for H5199",
        missing_serializer="per-SKU register/advertisement layout",
        missing_session="as H5196 (transport unproven per SKU)",
        missing_capture="as H5196, on an H5199",
        next_unblocker="as H5196, on an H5199",
        sources_checked=SOURCES_CHECKED_BATCHA_FINAL,
    ),
    "H5610": BlockedRouteRecord(
        model="H5610",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "BLE advertisement route identified: homebridge-govee "
            "issue #1425, beta 11.41.1-beta.17 decodes per-probe "
            "temperature + base battery from the Bluetooth signal; "
            "route classification is not a parser"
        ),
        missing_caller=(
            "the homebridge-govee H5610 commit (11.41.1-beta.17) "
            "diff -- not in uncle files, local inputs, this tree, "
            "or homebridge main ad78e97 (batch A text read: "
            "sensor-probe.js there offers no readings at all)"
        ),
        missing_serializer=(
            "advertisement byte layout: company id, per-probe "
            "offsets/scale/sentinel, base-battery byte"
        ),
        missing_session=(
            "none beyond passive advertisement scanning, once the "
            "layout exists"
        ),
        missing_capture=(
            "raw advertisement + scan-response capture with known "
            "probe temperatures and base battery state"
        ),
        next_unblocker=(
            "that commit diff or that capture; no parser is "
            "invented from sibling meat-probe layouts"
        ),
        sources_checked=SOURCES_CHECKED_BATCHA_FINAL,
    ),
    # --- routes ---------------------------------------------------------
    "R16D0": BlockedRouteRecord(
        model="R16D0",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "Brady-Woods govee-ble-local PyPI README lead only "
            "(1.8.0, re-read latest 1.10.0 final batch A): "
            "pact-gated BK-firmware row grouped with "
            "H6076/H8076, admitted by default at pact (2,1), "
            "segment walk/Kelvin-tint behaviour mentioned for "
            "the group; APK asset listing in 7.6.21/7.7.10; "
            "FCC 2A7VD-H6076AB filing lists an R16D0 label "
            "(Smart Floor Lamp Original Midnight) under the "
            "H6076AB filing -- identity only; absent from "
            "Govee's official WLAN guide; row/layout still "
            "unread (final batch A: GitHub get_file_contents "
            "spec/devices.yaml 404, code search 0/incomplete)"
        ),
        missing_caller=(
            "the spec/devices.yaml row at a pinned commit "
            "(grammar/support tier/capabilities/segments/"
            "Kelvin) -- repo not readable from here and "
            "third-party code was not extracted/run to get it"
        ),
        missing_serializer=(
            "which grammar the row assigns R16D0; grouping with "
            "H6076 is not proof this tree's H6076 profile "
            "(scenes/music/effects) applies"
        ),
        missing_session="BLE session/identity evidence for R16D0",
        missing_capture="R16D0 advertisement + BLE session capture",
        next_unblocker=(
            "pinned-commit text read of the devices.yaml row, or "
            "that capture; no alias to H6076 is registered"
        ),
        sources_checked=SOURCES_CHECKED_BATCHA_FINAL,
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
            "CSA263W8MAT54456-24 is a separate route; batch B "
            "local searches found no BLE/projector serializer"
        ),
        missing_caller="local tri-zone/projector-effect caller",
        missing_serializer=(
            "tri-zone and projector-effect serializer; the "
            "official LAN guide documents no zone/effect "
            "commands, so none are invented"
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
            "whole-light LAN shipped final batch A; zones/"
            "effects need that capture or an exact APK caller "
            "trace"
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
            "(homebridge-govee #1333)"
        ),
        missing_caller="local zone caller (account/AWS zone path "
        "is not local)",
        missing_serializer="local zone serializer layout",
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
            "firmware LAN API (users report back); zones need "
            "that capture -- dependency segment rows alone do "
            "not settle zone acceptance"
        ),
    ),
    "H5129": BlockedRouteRecord(
        model="H5129",
        bucket="DISPUTED_SENSOR_MAPPING",
        evidenced=(
            "APK says Outdoor Motion Sensor (H5121 family; pure "
            "motion-settings grammar cmds 0x01/0x03 traced and, "
            "batch A, wired: GATT read/write+readback in "
            "passive_sensor_coordinator + config switch/select "
            "entities); "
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
}


def blocked_route_record(model: str) -> BlockedRouteRecord | None:
    """The batch-2 blocked-route record for *model*, or None."""
    return BLOCKED_ROUTE_RECORDS.get(model.strip().upper())
