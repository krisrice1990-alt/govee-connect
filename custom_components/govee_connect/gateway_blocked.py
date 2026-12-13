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
uses only the H5901 layout check from here, inside the read-only
dispatch path that already keeps H5901 replies uninterpreted.

Contents:

* ``GATEWAY_BLOCKED_RECORDS`` — H5040 / H5041 / R5044 / H5151 (no
  traced sub-device info-read controller, so no gateway entry) and
  H5054 (433 MHz RF-only leaf; the unblocker is SDR hardware this
  integration does not drive — no SDR capture was performed here).
* ``GATEWAY_UNPROVEN_ASPECTS`` — the three cross-cutting gaps that
  stay unproven even for the live gateways H5042/H5043/H5044: 0xAC
  continuation framing, the advertised gateway name, and
  steady-state poll safety.
* ``H5901_FAIL_SAFE_PROOF`` — the exact proof checklist that must
  all be satisfied before any H5901 valve wiring; plus
  ``refuse_h5901_valve_write``, which always refuses.
* ``h5901_gateway_reply_layout_check`` — the interpretation boundary
  for an H5901 AA 04 gateway status reply: the only field
  interpretable under the shared gateway convention is the sno echo
  (valid[0]); everything else stays uninterpreted because the traced
  ``H5901IotStatus`` raw layout reads sno at raw[2], battery at
  raw[5] and signal at raw[8], while every traced gateway AA 04
  reply puts sno at valid[0] and device type at valid[1].  Feeding
  gateway valid bytes to that parser misreads the sno — so the
  mapping is unproven, not merely unimplemented.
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
        "gateway-entry",
        "Bluetooth Wi-Fi gateway (APK h5151 BleConstants command "
        "bytes, ble/controller version/MAC/light controllers, "
        "leak/thermo sub-device UI, 7.6.21); no sub-device info-read "
        "controller traced — the command-byte values themselves are "
        "not recorded in the supplied evidence, so no frame is built "
        "from them here",
        "gateway entry/discovery identity, GATT UUIDs, sub-device "
        "enumeration and leak/thermo info-read layout",
        "H5151 BLE capture outside binding with bound leak/thermo "
        "sub-devices: advertisement, GATT UUIDs, frames, firmware",
        "that capture, tracing the H5151 sub-device info-read "
        "controller and its reply layout in the APK; re-checked "
        "batch C against all local evidence (uncle 5b22814 + "
        "Cannot-Do sets, APK "
        "scope inventory membership only, every tree under "
        "govee-review): the BleConstants command-byte values "
        "appear nowhere in supplied evidence and no caller "
        "sending them outside binding is traced, so no frame is "
        "built from them",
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
    models (H5040/H5041/R5044/H5151).  None means this table does
    not refuse the model: H5042/H5043/H5044 have a live entry, and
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
        "gateway/direct-BLE capture of the app closing the valve, "
        "showing the exact close frame and its reply",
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
        "the mapping from the gateway AA 04 [sno] status reply for "
        "sub-device type 5 onto the traced H5901IotStatus raw layout "
        "(sno raw[2], online raw[4]==0, battery raw[5], signal "
        "raw[8])",
        "without the mapping, no field of the status reply may be "
        "read as online/battery/signal/valve state — see "
        "h5901_gateway_reply_layout_check",
        "gateway BLE capture of the app reading H5901 status outside "
        "binding, with the reply bytes aligned to the IoT layout",
    ),
)


class H5901ValveRefused(ValueError):
    """Raised whenever H5901 valve operation is attempted."""


def refuse_h5901_valve_write() -> None:
    """Always refuse: operating the H5901 valve is not permitted.

    Raises :class:`H5901ValveRefused` listing every still-unproven
    fail-safe item.  This is the guard any future valve path must
    call until each item in ``H5901_FAIL_SAFE_PROOF`` is proven.
    """
    items = ", ".join(item.item for item in H5901_FAIL_SAFE_PROOF)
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
        "sno echo at valid[0] only — the coordinator matches it to "
        "the requested sno, which is the shared gateway AA 04 reply "
        "convention (H5107 status, pool, and leak replies all put "
        "sno at valid[0] and device type at valid[1])",
    ),
    uninterpreted=(
        "online",
        "battery_percent",
        "signal",
        "valve state",
        "water amount",
        "water flow",
    ),
    provenance=(
        "gateway AA 04 [sno] status read is evidenced "
        "(GwReadStatusController, read command 4, payload [sno]); "
        "the traced H5901IotStatus raw layout (gwcommon/"
        "H5901IotHandler) reads sno at raw[2], online at raw[4]==0, "
        "battery at raw[5], signal at raw[8]; no capture maps the "
        "gateway reply onto that layout"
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
    while every traced gateway AA 04 reply puts sno at valid[0]
    and device type at valid[1].  Feeding gateway valid bytes to
    the IoT parser therefore misreads the sno, so no field of the
    reply may be interpreted through it.  Raises ValueError unless
    *valid* is exactly the 17 gateway valid bytes.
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
            "valid[0] and device type at valid[1] (H5107/pool/leak "
            "convention), so the IoT layout cannot be applied to "
            "gateway valid bytes — the mapping is unproven and the "
            "reply stays uninterpreted"
        ),
    )


# ---------------------------------------------------------------------------
# H5040/H5054 cloud-push shape (parser only; no transport, no entity)
#
# Batch C re-check of all local evidence: H5040 sub-device state
# reaches the app via cloud push only, and the one traced shape is
# com.govee.gateway.push.H5054Msg with fields device/sku/message/
# warnTime (docs/LOCAL-SUPPORT-INVENTORY.md).  This tree's cloud
# machinery is Developer-API polling only (cloud_api.py): there is
# no push receiver, no account-password/BFF lane (API-key-only
# rule), and the Developer-API bodyAppearedEvent for leak SKUs is
# a dead stub that never delivers leak state.  The parser below
# therefore preserves the traced fields verbatim and reports leak
# state as unknown: the ``message`` field's values/semantics are
# not traced, so no wet/dry meaning is invented, and no entity is
# created from it.  It exists so a future evidenced push transport
# has an honest, tested starting point instead of a guessed one.
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class H5054CloudPush:
    """Traced H5054Msg cloud-push fields, preserved verbatim."""

    device: str
    sku: str
    message: object  # semantics untraced; preserved, never interpreted
    warn_time: object  # format untraced; preserved verbatim
    # Always None: no traced evidence maps this push to wet/dry.
    leak_state: None = None
    experimental: bool = True


def parse_h5054_cloud_push(payload: object) -> H5054CloudPush:
    """Parse an H5054Msg-shaped mapping; refuse anything else.

    Requires exactly the traced field names with string device/sku
    naming an H5054; ``message``/``warnTime`` are preserved as-is.
    Raises ValueError on any other shape -- a guessed push layout
    must never publish a leak state.
    """
    if not isinstance(payload, dict):
        raise ValueError("H5054 cloud push must be a mapping")
    if set(payload) != {"device", "sku", "message", "warnTime"}:
        raise ValueError(
            "H5054 cloud push fields must be exactly "
            "device/sku/message/warnTime (traced H5054Msg shape)"
        )
    device, sku = payload["device"], payload["sku"]
    if not isinstance(device, str) or not device:
        raise ValueError("H5054 cloud push device must be a string")
    if not isinstance(sku, str) or sku.strip().upper() != "H5054":
        raise ValueError("H5054 cloud push sku must be H5054")
    return H5054CloudPush(
        device=device,
        sku="H5054",
        message=payload["message"],
        warn_time=payload["warnTime"],
    )
