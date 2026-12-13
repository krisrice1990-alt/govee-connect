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
    "PURE_GRAMMAR_SIX",
    "blocked_route_record",
    "SOURCES_CHECKED_BATCH2",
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
            "read builders, gateway AA 04 [sno] status read, valve "
            "frame builder imported by no production module); the "
            "gateway coordinator sends the status read but keeps "
            "the reply uninterpreted (only the sno echo is "
            "interpretable) and creates no entities"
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
            "every item of gateway_blocked.H5901_FAIL_SAFE_PROOF "
            "proven (all six currently unproven); until then "
            "refuse_h5901_valve_write() always refuses and the "
            "valve is never operated"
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
            "path, not local"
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
            "scope decision to rely on HA Matter for H601F, or "
            "exact evidence of a LAN/BLE serializer (none in any "
            "source checked)"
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
            "ptReal read-packet builders (build_probe_read_packet / "
            "build_limits_read_packet) not fully retrieved"
        ),
        missing_serializer=(
            "status-frame int16 endianness from lasswellt "
            "probe_thermometer.py not retrieved in-tree"
        ),
        missing_session=(
            "an AWS IoT account transport in this tree (ptReal "
            "here is LAN-only)"
        ),
        missing_capture=(
            "already captured upstream (lasswellt #174 fixtures); "
            "no new capture unblocks the in-tree gap"
        ),
        next_unblocker=(
            "AWS IoT account transport + the upstream read-packet "
            "builders, or a Developer-API capability/state dump"
        ),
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
        missing_caller="as H5192 (read-packet builders)",
        missing_serializer="as H5192 (status-frame endianness)",
        missing_session="as H5192 (no AWS IoT account transport)",
        missing_capture="already captured upstream (issue #197)",
        next_unblocker="as H5192, on an H5194",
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
            "diff -- not in uncle files, local inputs or this tree"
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
    ),
    # --- routes ---------------------------------------------------------
    "R16D0": BlockedRouteRecord(
        model="R16D0",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "Brady-Woods govee-ble-local 1.8.0 PyPI README lead "
            "only: pact-gated BK-firmware row grouped with "
            "H6076/H8076, admitted by default at pact (2,1); APK "
            "asset listing in 7.6.21/7.7.10"
        ),
        missing_caller=(
            "the spec/devices.yaml row at a pinned commit "
            "(grammar/support tier) -- not available in local "
            "inputs or the uncle set, and third-party code was "
            "not extracted/run to get it"
        ),
        missing_serializer=(
            "which grammar the row assigns R16D0; grouping with "
            "H6076 is not proof this tree's H6076 profile applies"
        ),
        missing_session="BLE session/identity evidence for R16D0",
        missing_capture="R16D0 advertisement + BLE session capture",
        next_unblocker=(
            "pinned-commit text read of the devices.yaml row, or "
            "that capture; no alias to H6076 is registered"
        ),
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
    ),
    "H1880": BlockedRouteRecord(
        model="H1880",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "Galaxy Light Projector, APK asset listing only "
            "(7.6.21/7.7.10 categories/localSkuComponentConfigs/"
            "sku_ic); no row anywhere checked (homebridge wiki, HA "
            "govee_light_local, Brady-Woods curated SKUs, hippo "
            "const.py, LAN table @18aa5338 all absent)"
        ),
        missing_caller="any exact local whole-device caller",
        missing_serializer=(
            "whole-device serializer (power/brightness/colour/"
            "projector effects); a generic catalogue row is not "
            "projector support"
        ),
        missing_session="which local transport (BLE/LAN) it answers",
        missing_capture=(
            "advertisement identity + app BLE/LAN session capture "
            "exercising projector controls"
        ),
        next_unblocker="that capture or an exact APK caller trace",
    ),
    "H5081": BlockedRouteRecord(
        model="H5081",
        bucket="NO_DEDICATED_LOCAL_REGISTRY",
        evidenced=(
            "AWS-only plug: manual Wi-Fi-only (802.11 b/g/n, no "
            "BLE radio); homebridge wiki LAN red / AWS green / "
            "BLE red; legacy cloud-only per govee2mqtt users; plug "
            "row stays insufficient_evidence"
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
            "evidence of a local transport (contradicting current "
            "sources) or a Developer-API capability dump for the "
            "cloud path"
        ),
    ),
    "H1250": BlockedRouteRecord(
        model="H1250",
        bucket="LAN_DECLARATION_ONLY",
        evidenced=(
            "ceiling light; whole-light LAN declaration exists in "
            "dependency tables but zone control is refused: "
            "ignores LAN ptReal, main panel outside cloud segment "
            "range, dead cloud main/background toggles suppressed "
            "(homebridge-govee #1333); capability resolver keeps "
            "H1250 on/off-only"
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
        next_unblocker="that capture; dependency table rows alone "
        "do not settle device acceptance",
    ),
    "H5129": BlockedRouteRecord(
        model="H5129",
        bucket="DISPUTED_SENSOR_MAPPING",
        evidenced=(
            "APK says Outdoor Motion Sensor (H5121 family; pure "
            "motion-settings grammar cmds 0x01/0x03 traced); "
            "community reference parses a 6-byte climate payload "
            "reusing the H5075 fixture, so climate entities exist "
            "only as unverified diagnostic; 7.6.21 has no H5129 "
            "parser/layout"
        ),
        missing_caller="motion advertisement caller/classifier",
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
        "coverage is claimed and climate stays unverified",
    ),
}


def blocked_route_record(model: str) -> BlockedRouteRecord | None:
    """The batch-2 blocked-route record for *model*, or None."""
    return BLOCKED_ROUTE_RECORDS.get(model.strip().upper())
