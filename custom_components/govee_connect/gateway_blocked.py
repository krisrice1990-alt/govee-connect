"""Blocked gateway routes + H5901 valve fail-safe record (pure; stdlib only).

This module is the machine-readable record for the gateway work that
Batch 2 left blocked and for the H5901 valve fail-safe gate.  It wires
nothing live: every record here names exact supplied-APK provenance
(Govee Home 7.6.21, read as data; 7.7.10 catalogue supplementary) and
the exact missing evidence that would unblock it.  Nothing in this
module opens a BLE session, discovers a device, builds a frame, or
operates a valve.

Deliberate non-imports: this module imports nothing from
``apk_trace_protocol`` (the routing-boundary tests permit exactly
``gateway_protocol.py`` + ``gateway_coordinator.py`` as live importers
of the grammar module), and it never names a write builder: no write
frame can reach a device through this code.  ``gateway_protocol.py``
no longer needs the H5901 layout check: dispatch parses type-5
replies via H5044 with H5901Utils.D and keeps them uninterpreted
on any other gateway route.

Contents:

* ``GATEWAY_BLOCKED_RECORDS`` — H5040 / H5041 / R5044 (no traced
  sub-device info-read controller, so no gateway entry), H5151
  (gateway-info acquisition wired over its legacy GATT session;
  the sub-device channel remains blocked) and H5054 (433 MHz
  RF-only leaf; the unblocker is SDR hardware this integration
  does not drive — no SDR capture was performed here).
* ``GATEWAY_UNPROVEN_ASPECTS`` — the three cross-cutting gaps that
  stay unproven even for the live gateways H5042/H5043/H5044: 0xAC
  continuation framing, the advertised gateway name, and
  steady-state poll safety.
* ``H5901_FAIL_SAFE_PROOF`` — the exact proof checklist that must
  all be satisfied before any H5901 valve wiring; plus
  ``refuse_h5901_valve_write``, which always refuses.
* ``h5901_gateway_reply_layout_check`` — why the raw
  ``H5901IotStatus`` layout must never be applied to gateway
  valid bytes (sno at raw[2] there, valid[0] here).  The actual
  gateway parser is ``H5901Utils.D``, implemented in
  ``gateway_protocol.parse_h5901_gateway_status`` (investigation
  packet 2026-12-13).
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "GatewayBlockedRecord",
    "GATEWAY_BLOCKED_RECORDS",
    "gateway_blocked_record",
    "gateway_entry_refusal",
    "GatewayUnprovenAspect",
    "GATEWAY_UNPROVEN_ASPECTS",
    "gateway_unproven_aspect",
    "H5901FailSafeProof",
    "H5901_FAIL_SAFE_PROOF",
    "H5901ValveRefused",
    "refuse_h5901_valve_write",
    "H5901GatewayReplyCheck",
    "H5901_GATEWAY_REPLY_INTERPRETATION",
    "h5901_gateway_reply_layout_check",
    "h5901_gateway_reply_interpretation",
    "H5054CloudPush",
    "parse_h5054_cloud_push",
]


# ---------------------------------------------------------------------------
# Blocked gateway routes
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GatewayBlockedRecord:
    """One gateway route that stays blocked, with exact provenance."""

    model: str
    kind: str  # "gateway-entry" | "rf-leaf"
    evidenced: str
    missing: str
    capture_needed: str
    unblocker: str


GATEWAY_BLOCKED_RECORDS: dict[str, GatewayBlockedRecord] = {
    "H5040": GatewayBlockedRecord(
        "H5040",
        "gateway-entry",
        "Wi-Fi gateway for 433 MHz sub-devices (APK com.govee.gateway "
        "H5040DeviceModel/SkuH5040, 7.6.21; H5023/H5024/H5054 pair "
        "through it, needBle=false on the leaves)",
        "gateway entry/discovery/coordinator, advertised BLE name/"
        "identity, GATT UUIDs, sub-device enumeration and any "
        "steady-state local read; sub-device state reaches the app "
        "via cloud push only in evidence",
        "BLE capture of the app connecting to an H5040 outside "
        "pairing: advertisement name/hex, GATT UUIDs, frames, firmware",
        "that capture, tracing a sub-device info-read controller for "
        "H5040 in the APK; re-checked batch C against all local "
        "evidence (uncle 5b22814 + Cannot-Do handoff, APK scope "
        "inventory: categories/sku_ic membership only, coverage "
        "details): no caller, serializer, session or GATT UUID "
        "for H5040 appears anywhere.  Cloud-push leaf state was "
        "also checked: the only traced shape is H5054Msg "
        "(device/sku/message/warnTime, parse_h5054_cloud_push "
        "preserves it with leak state unknown), but this tree "
        "has no push transport (Developer-API polling only, "
        "bodyAppearedEvent dead stub), so no cloud-push leaf "
        "entity is created",
    ),
    "H5041": GatewayBlockedRecord(
        "H5041",
        "gateway-entry",
        "gateway variant (APK gateway H5041MainModel/SkuH5041 only, "
        "7.6.21; asset listing in 7.6.21/7.7.10 categories.json, "
        "sku_ic.json)",
        "as H5040, plus which sub-device families it serves",
        "as H5040, on an H5041",
        "that capture, tracing a sub-device info-read controller for "
        "H5041 in the APK; re-checked against the uncle 5b22814 "
        "queue/coverage (PURE_GRAMMAR_ONLY): no caller, serializer, "
        "session or sub-device family list for H5041 appears there",
    ),
    "R5044": GatewayBlockedRecord(
        "R5044",
        "gateway-entry",
        "catalogue gateway variant only (inventory-sensors-lan 1.2); "
        "product name 'Smart Gateway 1s' matches H5044, which is a "
        "name match only and is NOT protocol evidence — no alias is "
        "registered",
        "any APK class, advertisement identity or frame evidence "
        "distinct from H5044",
        "advertisement + gateway BLE capture on an R5044",
        "that capture, or an APK class tying R5044 to the traced "
        "H5044 read controllers; re-checked against the uncle "
        "5b22814 queue/coverage (PURE_GRAMMAR_ONLY): R5044 is a "
        "catalogue row there too, with no APK class or frame",
    ),
    "H5151": GatewayBlockedRecord(
        "H5151",
        "gateway-subdevice",
        "Bluetooth Wi-Fi gateway, goods 65 pact (1,1).  Legacy GATT "
        "session traced (service 494e5445-...-4857, write ...-2011, "
        "notify ...-2012; other.GwBleComm 1910/2b11 is a different "
        "gateway's route) and gateway-info acquisition wired "
        "read-only (indicator 33, software 12, hardware 11, Wi-Fi "
        "software 14, Wi-Fi hardware 13, Wi-Fi MAC 15; the "
        "compose's leading sync-time WRITE is never sent; EE 17 "
        "Wi-Fi notify parsed).  BleConstants exact values recorded "
        "in h5151_protocol.py",
        "sub-device enumeration and leak/thermo info-read layout: "
        "Controller4SubDeviceUuids writes a caller-supplied "
        "count+address list (multi-write cmd 4), it does not "
        "enumerate children; threshold lists configure; "
        "BleProtocolUtils.parseVersion/parseWifiMac formatting "
        "(version/MAC publish as raw hex); advertised name",
        "H5151 BLE capture outside binding with bound leak/thermo "
        "sub-devices: advertisement, GATT UUIDs, frames, firmware",
        "that capture, tracing an H5151 sub-device info-read "
        "controller and its reply layout in the APK.  Gateway-info "
        "acquisition itself is wired (investigation batch 4); "
        "this record covers only the remaining sub-device route, "
        "so a gateway entry is no longer refused",
    ),
    "H5054": GatewayBlockedRecord(
        "H5054",
        "rf-leaf",
        "433 MHz RF-only leaf (rtl_433 protocols 192/231 decode it; "
        "APK com.govee.gateway.push.H5054Msg is a cloud push shape, "
        "needBle-style gateway pairing via H5040); Developer API "
        "lists a bodyAppearedEvent capability that never delivers "
        "leak state (lasswellt research 2026-06-06, homebridge "
        "sensorLeak is account-HTTP only)",
        "any BLE/Wi-Fi radio on the sensor, a Developer-API leak "
        "state, and an account-password/BFF lane (out of scope: "
        "API-key-only cloud rule); local path would need SDR/"
        "rtl_433 hardware this integration does not drive",
        "rtl_433/SDR capture is already decoded upstream; what "
        "would settle an in-integration path is a gateway-local "
        "protocol capture (H5040) or a Developer-API state dump "
        "showing a live leak value",
        "an SDR/rtl_433 ingest design decision for this integration "
        "(no SDR capture was performed in this pass), or the H5040 "
        "gateway-local capture above; re-checked batch C "
        "(uncle 5b22814 queue NO_DEDICATED_LOCAL_REGISTRY): no "
        "SDR/rtl_433 ingest code exists in this tree and none was "
        "added -- upstream rtl_433 decoding is not an in-integration "
        "acquisition path.  The traced cloud-push shape is now "
        "parsed honestly (parse_h5054_cloud_push, leak state "
        "unknown) but no push transport exists here, so it "
        "creates no entity",
    ),
}


def gateway_blocked_record(model: str) -> GatewayBlockedRecord | None:
    """The blocked-route record for *model*, or None if not blocked."""
    return GATEWAY_BLOCKED_RECORDS.get(model.strip().upper())


def gateway_entry_refusal(model: str) -> str | None:
    """Why a gateway entry for *model* is refused, or None.

    Returns a refusal reason only for the blocked gateway-entry
    models (H5040/H5041/R5044).  None means this table does
    not refuse the model: H5042/H5043/H5044/H5151 have a live entry, and
    anything else (including the H5054 RF leaf) is not a gateway
    entry at all.
    """
    record = GATEWAY_BLOCKED_RECORDS.get(model.strip().upper())
    if record is None or record.kind != "gateway-entry":
        return None
    return (
        f"no live gateway entry for {record.model}: {record.missing} "
        f"(evidenced: {record.evidenced})"
    )


# ---------------------------------------------------------------------------
# Cross-cutting unproven aspects (live gateways included)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GatewayUnprovenAspect:
    """One gap that stays unproven for the live gateways too."""

    key: str
    applies_to: str
    evidenced: str
    missing: str
    capture_needed: str


GATEWAY_UNPROVEN_ASPECTS: dict[str, GatewayUnprovenAspect] = {
    "ac_continuation_framing": GatewayUnprovenAspect(
        "ac_continuation_framing",
        "H5042/H5043/H5044 (live entries)",
        "0xAC pair-info request builder (subtype 1 payload [1], "
        "Controller4SubDevicePairInfo4Bind), its start-header "
        "predicate (pro 0xAC, index 0, command byte 5, subtype "
        "byte 6), the structured multi-reply family shape "
        "(SingleReadMultiReplyComm: metadata bytes 2-6, initial "
        "data from offset 7, continuations from offset 2, terminal "
        "index 0xFF, final-length field), and the reassembled "
        "layout (parse_gateway_pair_info_records: [count] + count "
        "x 20-byte records); GatewayPairInfoCollector now "
        "implements that assembler and rejects unknown variants. "
        "A second 0xAC request builder also exists in the traced "
        "grammar (subtype 1 payload [2], Message4ReadMatterSubs) "
        "and is production-unimported",
        "hardware confirmation of the 0xAC continuation framing: "
        "no real gateway capture has verified the assembler or the "
        "byte-3 metadata field (nonzero byte 3 refused as unknown "
        "until traced). Byte-3 trace attempt from the supplied "
        "evidence: SingleReadMultiReplyComm is cited only for "
        "metadata bytes 2-6 / offsets / terminal / final-length, "
        "with no field name for byte 3, and the uncle probe header "
        "carries byte3=0 -- the evidence does not distinguish "
        "reserved-zero from a packet-count high byte or a "
        "total-length high byte. Single-packet form: structurally impossible "
        "for a real enumeration in one 20-byte frame (body is "
        "1 + 20*count, so >= 21 bytes for count >= 1, exceeding "
        "even 19 data bytes; the start frame carries 12), and the "
        "coordinator never requests pair info for count 0 -- so "
        "packet_count < 2 stays refused, not merely untraced. "
        "Live acquisition is still not hardware-validated",
        "gateway BLE capture of enumeration with more than one "
        "sub-device bound, showing the exact 0xAC notification "
        "sequence; to settle byte 3, capture with "
        ">= 13 sub-devices bound (body > 255 bytes): byte3=1 there "
        "would prove a total-length high byte, byte3=0 would rule "
        "that out (packet-count high byte / reserved remain)",
    ),
    "advertised_gateway_name": GatewayUnprovenAspect(
        "advertised_gateway_name",
        "H5042/H5043/H5044 (live entries)",
        "none: no advertised BLE name string is traced for any "
        "gateway model in the supplied APK evidence, which is why "
        "gateway entries are manual (BLE address + model) only",
        "the advertised BLE name/identity for each gateway model",
        "advertisement / scan-response capture for each gateway "
        "model, showing the advertised name and identity bytes",
    ),
    "steady_state_poll_safety": GatewayUnprovenAspect(
        "steady_state_poll_safety",
        "H5042/H5043/H5044 (live entries)",
        "binding-flow reads only (cmd 0x03 count, 0xAC pair info, "
        "cmd 0x04 info, cmd 0x08 warnings); the coordinator reuses "
        "them on a 60 s poll and reports a failed poll as unknown "
        "rather than inventing data",
        "proof that repeating the binding-flow reads as a "
        "steady-state poll is safe on a real gateway (rate limits, "
        "session expiry, sub-device radio/battery cost)",
        "long-run poll observation on real hardware: repeated polls "
        "over hours with gateway model + firmware recorded",
    ),
}


def gateway_unproven_aspect(key: str) -> GatewayUnprovenAspect | None:
    """One cross-cutting unproven aspect by key, or None."""
    return GATEWAY_UNPROVEN_ASPECTS.get(key.strip().lower())


# ---------------------------------------------------------------------------
# H5901 valve fail-safe gate
#
# The valve is never operated.  The checklist below is the exact proof
# required before any valve wiring; every item is unproven in the
# supplied evidence.  A stuck-open valve floods, so "no proof" means
# "no wiring", not "wire it and see".
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class H5901FailSafeProof:
    """One proof item required before any H5901 valve wiring."""

    item: str
    requirement: str
    why: str
    evidence_that_would_satisfy: str
    status: str = "unproven"


H5901_FAIL_SAFE_PROOF: tuple[H5901FailSafeProof, ...] = (
    H5901FailSafeProof(
        "valve-state-on-power-loss",
        "the valve's state when the timer loses power",
        "a valve that stays open (or opens) on power loss floods "
        "while nobody is watching",
        "hardware observation: power the timer off mid-watering and "
        "record whether water stops",
    ),
    H5901FailSafeProof(
        "valve-state-on-disconnect",
        "the valve's state when the BLE link or the gateway link "
        "drops mid-watering",
        "a lost close command must not leave the valve open "
        "indefinitely",
        "hardware observation: drop the BLE/gateway link mid-watering "
        "and record whether water stops, and after how long",
    ),
    H5901FailSafeProof(
        "close-command-acknowledgement",
        "a reply layout proving a close (off) command was accepted "
        "and executed by the valve",
        "without an acknowledgement the integration cannot know a "
        "close took effect, so it cannot report watering as stopped",
        "the close frame and EE 71 ack shape are traced "
        "(2026-12-13) but the app ack callback synthesises a zero "
        "reply, so physical execution proof still needs a capture "
        "of the app closing the valve with fresh status readback "
        "showing the valve bit clear",
    ),
    H5901FailSafeProof(
        "duration-bound",
        "the maximum open duration and where it is enforced (device "
        "firmware vs the app)",
        "a firmware-enforced bound is the only thing that stops a "
        "runaway watering when the controlling link is gone",
        "APK trace or hardware observation showing the valve closing "
        "by itself at the duration limit with no app contact",
    ),
    H5901FailSafeProof(
        "failure-reporting",
        "how a stuck valve, no-water, or low-battery failure is "
        "reported in the status read",
        "a silent failure mode means the integration would report "
        "watering as normal while nothing (or everything) flows",
        "capture of the status reply during each failure condition, "
        "with the failing field labelled",
    ),
    H5901FailSafeProof(
        "gateway-reply-mapping",
        "the gateway AA 04 [sno] status reply layout for "
        "sub-device type 5",
        "without the layout, no field of the status reply may be "
        "read as online/battery/signal/valve state; the raw "
        "H5901IotStatus layout must not be applied to gateway "
        "valid bytes (see h5901_gateway_reply_layout_check)",
        "traced 2026-12-13: H5901GWBleManager.i parses AA 04 / "
        "EE 32 / EE 34 with H5901Utils.D (sno valid[0], type 5, "
        "offline valid[2]!=0, battery valid[3], signal valid[6], "
        "valve bit valid[15] bit0); implemented in "
        "gateway_protocol.parse_h5901_gateway_status.  The SNO "
        "write wrapper (Convert2GWController, 33 70) and EE 71 "
        "ack shape are likewise traced; the ack is not state proof",
        status="traced",
    ),
)


class H5901ValveRefused(ValueError):
    """Raised whenever H5901 valve operation is attempted."""


def refuse_h5901_valve_write() -> None:
    """Always refuse: operating the H5901 valve is not permitted.

    Raises :class:`H5901ValveRefused` listing every still-unproven
    fail-safe item.  This is the default-refuse guard: the only
    valve path that may proceed is the explicitly opted-in
    guarded controller (h5901_valve.GuardedH5901Valve via the
    H5044 gateway coordinator), never a poll or an entity.
    """
    items = ", ".join(
        item.item for item in H5901_FAIL_SAFE_PROOF
        if item.status == "unproven"
    )
    raise H5901ValveRefused(
        "H5901 valve operation refused: fail-safe behaviour is "
        f"unproven ({items}); the valve must not be operated before "
        "fail-safe behaviour is established (a stuck-open valve floods)"
    )


# ---------------------------------------------------------------------------
# H5901 gateway status-read interpretation boundary
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class H5901GatewayReplyCheck:
    """Verdict of the H5901 gateway-reply layout check (no reading)."""

    sno_echo: int
    iot_layout_compatible: bool
    reason: str


@dataclass(frozen=True, slots=True)
class H5901GatewayReplyInterpretation:
    """What may (and may not) be read from an H5901 gateway reply."""

    interpretable: tuple[str, ...]
    uninterpreted: tuple[str, ...]
    provenance: str


H5901_GATEWAY_REPLY_INTERPRETATION = H5901GatewayReplyInterpretation(
    interpretable=(
        "via an H5044 gateway, the full H5901Utils.D layout: sno "
        "valid[0], type 5 valid[1], online valid[2]==0 (nonzero = "
        "offline/unknown, never closed), battery valid[3], signal "
        "valid[6], timestamp valid[7:11] big-endian, flags "
        "valid[11], error valid[12], remaining valid[13:15] "
        "little-endian (FFFF unknown), valve bit valid[15] bit0, "
        "run mode/plan-pause/gateway-warning bits, pause duration "
        "valid[16]",
    ),
    uninterpreted=(
        "valid[4]/valid[5] (not read by H5901Utils.D)",
        "water amount",
        "water flow",
        "any field on a non-H5044 gateway route (no traced caller)",
        "physical valve position (a reported bit is not proof)",
    ),
    provenance=(
        "investigation packet 2026-12-13: GwReadStatusController "
        "(AA 04 [sno]), H5901GWBleManager.i handles AA 04 and "
        "EE 32/EE 34 then calls H5901Utils.D over the H5044 GATT "
        "session (1910/2b11/2b10); the raw H5901IotStatus layout "
        "(sno raw[2]) is a different, unrelated parser"
    ),
)


def h5901_gateway_reply_interpretation() -> H5901GatewayReplyInterpretation:
    """The interpretation boundary for an H5901 gateway status reply."""
    return H5901_GATEWAY_REPLY_INTERPRETATION


def h5901_gateway_reply_layout_check(valid: bytes) -> H5901GatewayReplyCheck:
    """Check an H5901 gateway AA 04 reply's valid bytes (no reading).

    *valid* is the 17 valid bytes (frame[2:19]) of a 20-byte AA 04
    reply for sub-device type 5.  Returns the sno echo (valid[0])
    and the verdict that the traced H5901IotStatus layout is NOT
    compatible with these bytes: that parser reads sno at raw[2],
    while gateway replies put sno at valid[0] and device type at
    valid[1].  The correct gateway parser is H5901Utils.D
    (gateway_protocol.parse_h5901_gateway_status).  Raises
    ValueError unless *valid* is exactly the 17 gateway valid bytes.
    """
    if len(valid) != 17:
        raise ValueError(
            "H5901 gateway status reply valid bytes must be 17 bytes"
        )
    return H5901GatewayReplyCheck(
        sno_echo=valid[0],
        iot_layout_compatible=False,
        reason=(
            "H5901IotStatus reads sno at raw[2], battery at raw[5], "
            "signal at raw[8]; gateway AA 04 replies put sno at "
            "valid[0] and device type at valid[1], so the IoT "
            "layout cannot be applied to gateway valid bytes — "
            "use H5901Utils.D (gateway_protocol."
            "parse_h5901_gateway_status) via the H5044 route"
        ),
    )


# ---------------------------------------------------------------------------
# H5040/H5054 cloud-push shape (parser only; no transport, no entity)
#
# Alert-type semantics live in h5054_alert.py (investigation
# 2026-12-13: Type Leaked/BatteryLow/MsForceBind, classification
# by type never by message text, no dry/recovery state).  This
# module re-exports the parser for existing callers.  There is
# still no push receiver, no account-password/BFF lane
# (API-key-only rule), and no local RF acquisition, so no entity
# is created from it.
# ---------------------------------------------------------------------------

try:
    from .h5054_alert import H5054CloudPush, parse_h5054_cloud_push  # noqa: E402,F401
except ImportError:  # standalone file-path load (tests/tools)
    import importlib.util as _ilu
    import pathlib as _pathlib
    import sys as _sys

    _spec = _ilu.spec_from_file_location(
        "h5054_alert", _pathlib.Path(__file__).with_name("h5054_alert.py"))
    _mod = _ilu.module_from_spec(_spec)
    _sys.modules.setdefault("h5054_alert", _mod)
    _spec.loader.exec_module(_mod)
    H5054CloudPush = _mod.H5054CloudPush
    parse_h5054_cloud_push = _mod.parse_h5054_cloud_push
