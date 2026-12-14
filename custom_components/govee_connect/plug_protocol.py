"""Local BLE protocol for Govee smart plugs (H508x family).

Pure protocol code: no Home Assistant imports, no Bluetooth I/O.  A
coordinator/transport layer is expected to own the GATT connection, write
the frames built here to :data:`CHARACTERISTIC_UUID`, and feed notification
values back into the parsers / :class:`PlugSessionState`.

Evidence base (decompiled Govee Home APK in the handoff zip; nothing here
is a hardware claim -- no plug was tested against this code):

* Framing: 20-byte frames ``[proType, commandType, payload..., 0-pad,
  xorChecksum]`` where the checksum is the XOR of bytes 0..18.
  ``dex16-decompiled/.../base2kt/utils/BleUtils.java`` ``p()`` /
  ``v()`` (generate20Bytes / getBCC), reached from
  ``base2light/ble/controller/AbsSingleController.java`` ``f()``/``g()``.
* proType: write ``0x33``, read ``0xAA``
  (``AbsSingleController.getProType()``; ``BleProtocolConstants``
  SINGLE_WRITE=51, SINGLE_READ=-86).  Unsolicited notifications use
  proType ``0xEE`` (``base2light/ble/comm/AbsNotify.java`` ``b()``=-18)
  with a subtype byte at offset 1 and payload from offset 2.
* Read replies carry "valid bytes" at frame[2:19]; write replies signal
  success with frame[2] == 0 (``AbsSingleController.m()``/``t()`` and
  ``AbsControllerNoEvent4Single.onResult()``).
* GATT UUIDs: service ``00010203-0405-0607-0809-0a0b0c0d1910``,
  characteristic ``00010203-0405-0607-0809-0a0b0c0d2b11``
  (``targeted/smali2/com/govee/h5080/ble/BleComm.smali`` and
  ``.../h5086/ble/BleComm.smali`` -- identical for both families).
* No BLE frame encryption was found in either plug package: no
  EncryptWriter/AES/RC4 reference under ``com/govee/h5080`` or
  ``com/govee/h5086``; frames are plain XOR-checksummed.  The only
  gate is the 8-byte secret-key ("auth token") handshake below.
  UPDATE (0.5.0, docs/SOURCE-INVENTORY.md): community
  hardware-used code contradicts this for H5083 specifically --
  every H5083 frame is V1-encrypted after an ``e7`` handshake --
  and some H5086 firmware encrypts its ``ee19`` electric
  notification.  Those two paths live in
  ``community_ports_protocol`` and are wired in the appliance
  coordinator gated to exactly H5083 / H5086; every other plug
  model keeps the plaintext behaviour above.  The APK re-trace
  that would settle the disagreement has not been done.
"""

from __future__ import annotations

import base64
import binascii
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

SERVICE_UUID = "00010203-0405-0607-0809-0a0b0c0d1910"
CHARACTERISTIC_UUID = "00010203-0405-0607-0809-0a0b0c0d2b11"
# H5086 chart-data service/characteristic pair (not used by this module;
# recorded so wiring does not confuse it with the control pair above).
# h5086/ble/BleComm.smali isChartData()/isSelfComm(),
# h5086/ble/BleNotifyChartComm.smali.
H5086_CHART_SERVICE_UUID = "494e5445-4c4c-495f-524f-434b535f2015"
H5086_CHART_CHARACTERISTIC_UUID = "494e5445-4c4c-495f-524f-434b535f4857"

FRAME_LENGTH = 20
PRO_WRITE = 0x33
PRO_READ = 0xAA
PRO_NOTIFY = 0xEE

CMD_SWITCH = 0x01
# H5089 extra controllers, payloads traced 2026-12-13 from the
# targeted smali in the handoff zip (h5080/ble/controller/h5089/):
# * Controller4TotalSwitch: cmd 0x02, q() = [on?1:0] (empty when
#   the Boolean is null, i.e. the read form), parse always true.
# * Controller4NlSwitch: cmd = BleProtocolConstants.b0() whose
#   dex18 default field h1 = BleProtocol.L = 27 (0x1B); no H5089
#   override of that setter exists in the extract.  The earlier
#   inventory value 0x00 was a mis-resolution and is corrected.
#   p()=[1] (h()=U1=1); bool q()=[1,1,on] (m()=W1=1); int
#   q()=[1,2,value] (i()=X1=2, Byte.parseByte decimal);
#   reply body [1, on==1, value].  Notify4NightLight uses the
#   same cmd/subtype and body layout.
# * Controller4ChildLock: cmd 0x1F, p()=[2], q()=[2,on],
#   reply body [2, on==1].  H5086 ChildLockController$Companion
#   d()/b() is identical ([2,on] write, empty-payload read,
#   reply body[1]==1).
# * H5086 LightController (indicator not-disturb): cmd 0x16,
#   write payload [enable,startH,startM,endH,endM,forever],
#   empty-payload read, reply same 6-byte layout.
# * H5086 PowerWarningController: cmd 0x27; d()=[on,BE16]
#   (0xFFFF when value null), e()=[2,on,BE16]; read empty.
CMD_NIGHT_LIGHT_H5089 = 0x1B
# H5089 steady night-light colour (investigation 2026-12-13):
# NightLightFragment4Color -> H5089OpManager.changeLightRgb ->
# LightRgbController(LightModeInfo(COLOR, ModeColor(rgb, 0))).
# LightRgbController.getCommandType() = BleProtocolConstants.b0()
# = h1 = BleProtocol.L = 27 (0x1B, same command as the switch);
# getProType() write = v1() = DiyConstant.W = 58 (0x3A sync write),
# read = O0() = BleThProtocol.a = -86 (0xAA).  LightModeInfo
# serialises [subcmd, (extra), submode, ModeColor.d()] with
# subcmd = LightSubCmd.c = BleProtocolConstants.g() = V1 = 5 and
# COLOR submode = j() = Q1 = 13; ModeColor.d() is RGB (3 bytes,
# no channel swap/scaling) + Kelvin big-endian (0000 for steady
# RGB).  The read form p() = [5]; its reply body is
# [5, submode, RGB, Kelvin BE].  This is a different selector
# from Controller4NlSwitch ([1, ...]) and from the wake/sleep
# compound controllers (0x29/0x28, Kelvin little-endian there --
# do not apply that endian rule here).
PRO_WRITE_SYNC = 0x3A
NIGHT_LIGHT_COLOUR_SELECTOR = 5
NIGHT_LIGHT_SUBMODE_COLOR = 13
NIGHT_LIGHT_SUBMODE_SCENE = 19
NIGHT_LIGHT_SUBMODE_DIY = 10
CMD_TOTAL_SWITCH_H5089 = 0x02
CMD_DEVICE_BASIC_INFO_H5086 = 0x07
CMD_INDICATOR_LIGHT = 0x16
CMD_EXCEPTION_STATE_H5086 = 0x17
CMD_ELECTRIC_H5086 = 0x19
CMD_TIME_MONITOR_H5086 = 0x1A
CMD_CHILD_LOCK = 0x1F
CMD_POWER_WARNING_H5086 = 0x27
CMD_READ_SECRET_KEY = 0xB1
CMD_CHECK_SECRET_KEY = 0xB2
CMD_SPEC = 0xB3
CMD_SYNC_TIME = 0xB5

# Notify subtypes (frame[1] when frame[0] == PRO_NOTIFY).
NOTIFY_WIFI = 0x11
NOTIFY_ELECTRIC_H5086 = 0x19
NOTIFY_READ_ALL_H5086 = 0xAA

SECRET_TOKEN_LENGTH = 8


@dataclass(frozen=True, slots=True)
class PlugCapability:
    """Per-model capability row, with the APK evidence for the row.

    ``verdict`` is one of ``implementable`` (BLE layout fully evidenced),
    ``implementable_matter_gated`` (BLE layout evidenced, but the app may
    divert pairing to Matter), ``source_derived`` (layout inherited
    from a sibling family row without an exact-SKU trace; wired
    basic control only, never labelled fully evidenced), or
    ``insufficient_evidence`` (do not wire local control).
    """

    model: str
    goods_type: int | None
    outlets: int | None
    switch_style: str | None  # "mask" (h5080 pkg) or "plain" (h5086 pkg)
    energy: bool
    verdict: str
    evidence: str
    # H5089 only: evidenced command bytes whose payloads traced 2026-12-13 (see header).
    night_light_cmd: int | None = None
    total_switch_cmd: int | None = None


# Model -> goodsType / outlet count:
#   h5080/pact/Support.smali (SKU constants H5080/H5083/H5085/H5082/H5089,
#   getPlugNum(): goods 43->1, 50->2, 90->3, 307->2, else 1;
#   isGoodsTypeH508035(): goods 43 is the H5080/H5083/H5085 group),
#   h5080/pact/V{1,2,3,4}BleIotSkuItem.smali f() = 43/50/90/307,
#   h5080/adjust/AdjustAc.smali A2(): 43->FrameV1, 90->FrameV4 (H5160),
#   307->Frame4H5089, else FrameV2.  BleOpV1/V2/V3/V4 and BleOp4H5089 all
#   construct h5080/ble/controller/SwitchControllerV2 and a
#   base2light SecretKeyController, so the mask switch + secret layouts
#   below apply to every goods type in the h5080 package.
# H5086 is a separate package (h5086/pact/H5086Support.smali,
#   H5086Constants "H5086"/"Smart Plug Pro") with its own controllers.
# H5085 Matter gate: h5080/H5085MatterHelper$init$1.smali intercept():
#   goods 307 -> true, H5083 -> true, H5085 -> true only when the two
#   version pairs satisfy >= "1.00.20" and == "3.01.00" (string compares;
#   which pair is hard/soft is not labelled in that class).
# H5081 appears in no targeted APK package; it is listed only as a
#   cloud switchSingle in homebridge-govee-reference constants.js.
#   That is not BLE evidence, hence insufficient_evidence.
#   Worker C (2026-12-13) re-verified the route as AWS-only, not
#   local: its manual lists only IEEE 802.11 b/g/n 2.4 GHz (no BLE
#   radio in the specs); homebridge wiki 2026-11-01 rows it LAN red /
#   AWS green / BLE red; govee2mqtt users report it as legacy
#   cloud-only. No local route exists in evidence; the row stays
#   insufficient_evidence and outside PLUG_MODELS.
MODEL_CAPABILITIES: dict[str, PlugCapability] = {
    "H5080": PlugCapability(
        "H5080", 43, 1, "mask", False, "implementable",
        "h5080/pact/Support.smali; adjust/v1/BleOpV1.smali",
    ),
    "H5082": PlugCapability(
        "H5082", 50, 2, "mask", False, "implementable",
        "h5080/pact/Support.smali getPlugNum(50)=2; adjust/v2/BleOpV2.smali",
    ),
    "H5083": PlugCapability(
        "H5083", 43, 1, "mask", False, "implementable",
        "h5080/pact/Support.smali; adjust/newdetail/"
        "H5083NewDetailRepository$loadParser$1.smali (switch bit 0); "
        "iot/CmdTurn.smali (same mask byte)",
    ),
    "H5085": PlugCapability(
        "H5085", 43, 1, "mask", False, "implementable_matter_gated",
        "h5080/pact/Support.smali (goods 43 group); "
        "H5085MatterHelper$init$1.smali intercept() version gate",
    ),
    "H5086": PlugCapability(
        "H5086", None, 1, "plain", True, "implementable",
        "h5086/ble/controller/{Switch,Secret,DeviceElectric}Controller"
        ".smali + $Companion parsers; network/entity/ElectricData.smali",
    ),
    "H5089": PlugCapability(
        "H5089", 307, 2, "mask", False, "implementable",
        "h5080/pact/V4BleIotSkuItem.smali f()=307; "
        "adjust/h5089/BleOp4H5089.smali; ble/controller/h5089/"
        "Controller4TotalSwitch.smali q()=[on] cmd 0x02; "
        "Controller4NlSwitch cmd 0x1B q()=[1,1,on]/[1,2,value]; "
        "Controller4ChildLock cmd 0x1F q()=[2,on]",
        night_light_cmd=CMD_NIGHT_LIGHT_H5089,
        total_switch_cmd=CMD_TOTAL_SWITCH_H5089,
    ),
    "H5160": PlugCapability(
        "H5160", 90, 3, "mask", False, "implementable",
        "h5080/pact/Support.smali getPlugNum(90)=3; "
        "adjust/AdjustAc.smali A2(): 90->FrameV4 (H5160); BleOpV4 "
        "constructs SwitchControllerV2 + SecretKeyController",
    ),
    "H5161": PlugCapability(
        "H5161", 90, 3, "mask", False, "source_derived",
        "sibling-inherited goodsType 90 three-outlet strip family "
        "(see H5160 row); no H5161 SKU string/registration trace "
        "in 7.6.21 (H5160 is named in AbsDevice/DeviceModel) -- "
        "source-derived, hardware-unproven, not fully evidenced",
    ),
    "H5081": PlugCapability(
        "H5081", None, None, None, False, "insufficient_evidence",
        "no com/govee/h5081 (or h5080/h5086) APK reference; cloud-only "
        "reference listing is not BLE evidence; worker C 2026-12-13: "
        "route resolved as AWS-only (manual Wi-Fi-only; homebridge "
        "wiki LAN red / AWS green / BLE red); no local route exists",
    ),
}


def capability_for(model: str) -> PlugCapability:
    """Return the capability row for ``model`` (case-insensitive)."""
    try:
        return MODEL_CAPABILITIES[model.upper()]
    except KeyError:
        raise ValueError(f"unknown plug model: {model!r}") from None


def _require_implementable(model: str) -> PlugCapability:
    cap = capability_for(model)
    if cap.verdict == "insufficient_evidence" or cap.switch_style is None:
        raise ValueError(
            f"{cap.model}: local BLE layout not evidenced; refusing to "
            "invent a transport from the model name"
        )
    return cap


# --------------------------------------------------------------------------
# Advertisement -> plug model mapping (discovery)
#
# What the evidence does and does not support:
# * The shared GATT control service (SERVICE_UUID) is used by Govee
#   lights, appliances and plugs alike (transport.py CONTROL_SERVICE_UUID
#   is the same UUID), so that service UUID alone can NEVER name a plug
#   model.  It is deliberately not a plug match below.
# * The H5086 chart-data service (H5086_CHART_SERVICE_UUID) exists only
#   in the h5086 package (BleComm.isChartData), so an advertisement
#   carrying that service UUID identifies an H5086 even when the
#   advertised name carries no SKU token.
# * Otherwise the model comes from an exact, bounded SKU token in the
#   advertised name -- the same identification basis the rest of this
#   integration uses for BLE lights/appliances (const.model_from_ble_name
#   prefixes Govee_/ihoment_/Minger_/GBK_/GVH_/GV).  A bounded token is
#   required: "H50801" or "XH5080" must not match H5080.  This names the
#   model; it does not infer a protocol -- the protocol comes from
#   MODEL_CAPABILITIES, and H5081 (no BLE evidence) is reported as
#   unsupported rather than matched.
# * H5085 IS matched: its BLE layout is evidenced (goodsType 43 group,
#   same FrameV1 mask-switch + secret call path as H5080/H5083).  The
#   inventory gate is app-side Matter steering
#   (H5085MatterHelper.intercept(), version-gated), not a missing BLE
#   layout, so the plug is wired locally and labelled Matter-preferred
#   (see MATTER_PREFERRED_PLUG_MODELS).  Whether a Matter-paired unit
#   still accepts BLE secret reads is unproven either way.
# --------------------------------------------------------------------------

#: Plug models with an evidenced local BLE layout, wired for discovery.
DISCOVERABLE_PLUG_MODELS = frozenset(
    model
    for model, cap in MODEL_CAPABILITIES.items()
    if cap.verdict != "insufficient_evidence"
)

_PLUG_NAME_TOKEN = re.compile(
    r"(?<![0-9A-Z])(?:GVH|GV)(508[0-9]|516[01])(?![0-9A-Z])"
    r"|(?<![0-9A-Z])H(508[0-9]|516[01])(?![0-9A-Z])",
    re.IGNORECASE,
)


@dataclass(frozen=True, slots=True)
class PlugAdvertisementMatch:
    """Result of mapping one BLE advertisement to a plug model.

    ``status`` is ``matched`` (``model`` set), ``unsupported`` (a plug
    SKU with no evidenced BLE layout, e.g. H5081), ``conflict`` (name
    and service UUIDs disagree -- do not guess), or ``not_plug``.
    """

    status: str
    model: str | None = None


def plug_advertisement_match(
    name: str | None,
    service_uuids: Iterable[str] = (),
) -> PlugAdvertisementMatch:
    """Map an advertised name + service UUIDs to a plug model, if any."""
    services = {str(uuid).strip().lower() for uuid in service_uuids}
    service_model = "H5086" if H5086_CHART_SERVICE_UUID in services else None

    name_model = None
    if name:
        token = _PLUG_NAME_TOKEN.search(name)
        if token is not None:
            digits = token.group(1) or token.group(2)
            name_model = f"H{digits}".upper()

    if name_model is not None and service_model is not None and name_model != service_model:
        return PlugAdvertisementMatch("conflict")
    model = name_model or service_model
    if model is None:
        return PlugAdvertisementMatch("not_plug")
    if model not in DISCOVERABLE_PLUG_MODELS:
        # H5081 and any other H508x without an evidenced BLE layout.
        return PlugAdvertisementMatch("unsupported", model)
    return PlugAdvertisementMatch("matched", model)


def plug_model_from_advertisement(
    name: str | None,
    service_uuids: Iterable[str] = (),
) -> str | None:
    """Discoverable plug model for an advertisement, or None."""
    match = plug_advertisement_match(name, service_uuids)
    return match.model if match.status == "matched" else None


def plug_entity_keys(model: str) -> tuple[str, ...]:
    """Switch-entity keys a plug model exposes, in creation order.

    H5089 additionally exposes ``total`` (cmd 0x02 total switch,
    payload traced from Controller4TotalSwitch.q()) and
    ``night_light`` (cmd 0x1B, Controller4NlSwitch.q()).
    H5086/H5089 expose ``child_lock`` (cmd 0x1F sub 2).
    H5086 additionally exposes ``indicator`` (cmd 0x16 indicator
    not-disturb enable; full 6-byte window layout traced from
    LightController, read ``AA 16``; wired worker-e 2026-12-13).
    """
    cap = _require_implementable(model)
    keys = [f"outlet_{index}" for index in range(cap.outlets or 1)]
    if cap.total_switch_cmd is not None:
        keys.append("total")
    if cap.night_light_cmd is not None:
        keys.append("night_light")
        keys.append("night_light_colour")
    if cap.model in CHILD_LOCK_MODELS:
        keys.append("child_lock")
    if cap.model == "H5086":
        keys.append("indicator")
    return tuple(keys)


# --------------------------------------------------------------------------
# Matter routing / de-duplication decision
#
# Evidence: H5085MatterHelper$init$1.intercept() steers pairing to
# Matter unconditionally for H5083 and for goodsType 307 (H5089), and
# version-gated for H5085.  Those three are therefore Matter-preferred:
# setup guidance points at Home Assistant's Matter integration first,
# while the evidenced BLE layout remains available locally (local-first
# is preserved -- BLE here is local, cloud is never substituted).
#
# De-duplication: if the same physical device is already in HA via
# Matter, creating basic switch entities here would duplicate Matter's.
# The entry is then either skipped (basic-only plug) or created with
# the basic switch suppressed when this integration adds a *working*
# extra Matter does not provide here (H5086 electric reading).  The
# H5089 night light is a working extra (traced 2026-12-13), so
# it does not justify a duplicate entry today.  For non-plug models
# with a LAN path, extras belong on LAN and basic control stays with
# Matter; suppressing the LAN basic entity is the LAN platform's job
# and is only labelled here, not implemented in this module.
CHILD_LOCK_MODELS = frozenset({"H5086", "H5089"})

# Detecting "same device in Matter" is best-effort (device-registry MAC
# connection on a Matter entry); Matter node identity is not the BLE
# MAC in general, so a negative result never proves absence.
# --------------------------------------------------------------------------

MATTER_PREFERRED_PLUG_MODELS = frozenset({"H5083", "H5085", "H5089"})

#: Working extras (beyond basic on/off) this integration adds per plug.
PLUG_WORKING_EXTRAS: dict[str, tuple[str, ...]] = {
    "H5086": ("electric_reading", "child_lock"),
    "H5089": ("night_light", "night_light_colour", "child_lock"),
}


@dataclass(frozen=True, slots=True)
class MatterRoutingDecision:
    route: str  # local_ble | matter_existing | matter_existing_plus_extras
    #             | matter_setup | matter_existing_plus_lan_extras
    create_entry: bool
    suppress_basic_switch: bool
    matter_preferred: bool
    guidance: str


def matter_same_device_in_registry(
    registry: Any,
    wanted_mac: str,
    *,
    mac_connection_kind: str,
    get_entry: Any,
) -> bool:
    """True when a Matter config entry owns a device with this MAC.

    Uses the supported device-registry connection lookup; falls back
    to supported registry iteration on registries without it.  The
    deprecated ``registry.devices.values()`` mapping access (removal
    in HA 2027.9) is not used.
    """
    wanted = wanted_mac.strip().lower()
    lookup = getattr(registry, "async_get_device_by_connection", None)
    if callable(lookup):
        device = lookup((mac_connection_kind, wanted))
        devices = [device] if device is not None else []
    else:
        devices = [
            device
            for device in registry.devices
            if wanted
            in {
                str(value).strip().lower()
                for kind, value in device.connections
                if kind == mac_connection_kind
            }
        ]
    for device in devices:
        for entry_id in device.config_entries:
            entry = get_entry(entry_id)
            if entry is not None and entry.domain == "matter":
                return True
    return False


def matter_routing_decision(
    model: str,
    *,
    matter_same_device: bool = False,
    local_ble_available: bool = True,
    lan_available: bool = False,
) -> MatterRoutingDecision:
    """Decide Matter vs local routing without duplicate basic entities."""
    model = model.strip().upper()
    matter_preferred = model in MATTER_PREFERRED_PLUG_MODELS
    extras = PLUG_WORKING_EXTRAS.get(model, ())

    if matter_same_device:
        if extras and local_ble_available:
            return MatterRoutingDecision(
                "matter_existing_plus_extras", True, True, matter_preferred,
                "Already in Home Assistant via Matter: basic on/off stays "
                "with Matter; this entry adds only the Govee extras "
                f"({', '.join(extras)}) over local Bluetooth.",
            )
        if lan_available:
            return MatterRoutingDecision(
                "matter_existing_plus_lan_extras", True, True, matter_preferred,
                "Already in Home Assistant via Matter: basic control "
                "stays with Matter; Govee extras are added over LAN "
                "where the LAN platform supports them.",
            )
        return MatterRoutingDecision(
            "matter_existing", False, True, matter_preferred,
            "Already in Home Assistant via Matter, and this integration "
            "has no working extra to add for this model, so no duplicate "
            "basic entities are created here.",
        )

    if local_ble_available:
        guidance = (
            "Local Bluetooth control is available here with no account. "
            "This model is Matter-preferred in the Govee app: for Matter "
            "setup use Home Assistant's Matter integration instead, and "
            "do not set the same plug up in both places."
            if matter_preferred
            else "Local Bluetooth control is available here with no account."
        )
        return MatterRoutingDecision(
            "local_ble", True, False, matter_preferred, guidance
        )

    if lan_available:
        return MatterRoutingDecision(
            "matter_existing_plus_lan_extras", True, False, matter_preferred,
            "No local Bluetooth path here; Govee extras via LAN, basic "
            "control via Home Assistant's Matter integration where the "
            "device supports Matter.",
        )

    return MatterRoutingDecision(
        "matter_setup", False, False, matter_preferred,
        "No local path in this integration for this model. If the "
        "device supports Matter, set it up with Home Assistant's Matter "
        "integration; Matter support varies by hardware/firmware "
        "revision, not just model number.",
    )


# --------------------------------------------------------------------------
# Framing
# --------------------------------------------------------------------------

def xor_checksum(frame_without_checksum: bytes) -> int:
    """XOR of the first 19 bytes (BleUtils.v / BleUtil.getBCC)."""
    value = 0
    for byte in frame_without_checksum[: FRAME_LENGTH - 1]:
        value ^= byte
    return value


def build_frame(pro_type: int, command_type: int, payload: bytes = b"") -> bytes:
    """Build one 20-byte frame: [pro, cmd, payload, zero pad, XOR]."""
    if not 0 <= pro_type <= 0xFF or not 0 <= command_type <= 0xFF:
        raise ValueError("pro_type/command_type must be single bytes")
    if len(payload) > FRAME_LENGTH - 3:
        raise ValueError(
            f"payload too long for a single frame: {len(payload)} > "
            f"{FRAME_LENGTH - 3} (multi-packet writes are out of scope)"
        )
    frame = bytearray(FRAME_LENGTH)
    frame[0] = pro_type
    frame[1] = command_type
    frame[2 : 2 + len(payload)] = payload
    frame[FRAME_LENGTH - 1] = xor_checksum(bytes(frame))
    return bytes(frame)


@dataclass(frozen=True, slots=True)
class PlugFrame:
    pro_type: int
    command_type: int
    payload: bytes  # frame[2:19], zero padding included
    raw: bytes


def parse_frame(frame: bytes, *, verify_checksum: bool = True) -> PlugFrame:
    """Parse and (by default) checksum-verify a 20-byte frame.

    The APK's own notify path does not verify the checksum
    (AbsNotify.parse), so wiring may pass ``verify_checksum=False`` for
    notification values if real hardware proves to differ; request/reply
    matching in the app is by (proType, commandType) only
    (AbsControllerNoEvent4Single.isSameController).
    """
    if len(frame) != FRAME_LENGTH:
        raise ValueError(f"expected {FRAME_LENGTH}-byte frame, got {len(frame)}")
    if verify_checksum and xor_checksum(frame) != frame[FRAME_LENGTH - 1]:
        raise ValueError("frame XOR checksum mismatch")
    return PlugFrame(frame[0], frame[1], bytes(frame[2 : FRAME_LENGTH - 1]),
                     bytes(frame))


def try_parse_frame(frame: bytes, *, verify_checksum: bool = True) -> PlugFrame | None:
    try:
        return parse_frame(frame, verify_checksum=verify_checksum)
    except ValueError:
        return None


def parse_write_ack(frame: bytes, *, verify_checksum: bool = True) -> bool:
    """True when a write reply reports success (frame[2] == 0)."""
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_WRITE:
        raise ValueError(f"not a write reply: pro_type=0x{parsed.pro_type:02x}")
    return parsed.payload[0] == 0


# --------------------------------------------------------------------------
# Secret key (auth token) handshake
#
# Read:  pro=0xAA cmd=0xB1, empty payload.
#        Reply valid bytes: [0x01, token(8 bytes), ...]; any other first
#        byte is a failure.  The app base64-encodes (standard alphabet,
#        no wrap; base2home/util/Encode.java flag 2) the 8 bytes and
#        stores that string per BLE address
#        (h5080/config/SecretKeyConfig.smali saveSecretKey/getSecretKey;
#        h5086 PairViewModel readSecretKey via SecretController$Companion).
# Check: pro=0x33 cmd=0xB2, payload = the raw 8 token bytes; success is
#        the generic write ack (frame[2] == 0).
# Evidence: base2light/ble/controller/SecretKeyController.java
# (SINGLE_READ_SECRET_KEY=-79=0xB1, SINGLE_CHECK_SECRET_KEY=-78=0xB2,
# parseValidBytes requires value[0]==1 and copies value[1:9]; q() is the
# base64-decoded token) and h5086/ble/controller/SecretController.smali
# getCommandType() (write 0xB2 / read 0xB1) + SecretController$Companion
# c() (same [1, token8] parse) / d() (base64-decode then write).
# Pairing therefore *reads* a device-issued token and later *checks* it;
# whether re-pairing rotates the token on H5083 (research claim) is not
# established by these classes -- treat a stored token as replaceable on
# every successful pairing read, and never log it.
# --------------------------------------------------------------------------

def build_read_secret_key_frame() -> bytes:
    return build_frame(PRO_READ, CMD_READ_SECRET_KEY)


def build_check_secret_key_frame(token: bytes | str) -> bytes:
    """Frame that presents a previously read token to the plug."""
    return build_frame(PRO_WRITE, CMD_CHECK_SECRET_KEY, _token_bytes(token))


def _token_bytes(token: bytes | str) -> bytes:
    if isinstance(token, str):
        token = secret_token_from_base64(token)
    token = bytes(token)
    if len(token) != SECRET_TOKEN_LENGTH:
        raise ValueError(
            f"secret token must be {SECRET_TOKEN_LENGTH} bytes, got {len(token)}"
        )
    return token


def secret_token_to_base64(token: bytes) -> str:
    """App storage form of a token (Encode.encryptByBase64, NO_WRAP)."""
    return base64.b64encode(_token_bytes(token)).decode("ascii")


def secret_token_from_base64(text: str) -> bytes:
    try:
        token = base64.b64decode(text.strip(), validate=True)
    except (binascii.Error, ValueError) as err:
        raise ValueError("secret token is not valid base64") from err
    if len(token) != SECRET_TOKEN_LENGTH:
        raise ValueError(
            f"secret token must decode to {SECRET_TOKEN_LENGTH} bytes, "
            f"got {len(token)}"
        )
    return token


def parse_secret_key_response(
    frame: bytes, *, verify_checksum: bool = True
) -> bytes | None:
    """Token from a read-secret reply, or None when the plug refused.

    Mirrors SecretKeyController.parseValidBytes: success requires
    payload[0] == 1, token is payload[1:9].
    """
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_READ or parsed.command_type != CMD_READ_SECRET_KEY:
        raise ValueError("not a read-secret-key reply")
    if parsed.payload[0] != 1:
        return None
    return bytes(parsed.payload[1 : 1 + SECRET_TOKEN_LENGTH])


# --------------------------------------------------------------------------
# Switch
#
# h5080 package (H5080/H5082/H5083/H5085/H5089, goods 43/50/307):
#   cmd 0x01, one payload byte = outlet mask (high nibble) | value bits:
#     outlet 0: 0x10 | (1 if on else 0)   -> 0x11 / 0x10
#     outlet 1: 0x20 | (2 if on else 0)   -> 0x22 / 0x20
#     outlet 2: 0x40 | (4 if on else 0)   -> 0x44 / 0x40
#     all:      0xF0 | (0x0F if on else 0)-> 0xFF / 0xF0
#   (h5080/ble/controller/SwitchControllerV2.smali q(); the same byte is
#   built by h5080/iot/CmdTurn.smali getCmd() for the IoT path.)
#   Read reply / heartbeat payload[0] is a bitfield: bit i = outlet i on
#   (SwitchControllerV2.parseValidBytes and HeartControllerV2, cmd 0x01;
#   newdetail loadParser$1 checks bit 0 only).
#   NOTE: SwitchControllerV2 maps any outlet index other than 0/1/2 to
#   "all"; this module instead requires outlet=None for "all" and raises
#   for out-of-range indexes so wiring bugs cannot switch every outlet.
#
# h5086 package (H5086 only): cmd 0x01, payload byte is plain 1/0, and
#   the read reply is on iff payload[0] == 1
#   (h5086/ble/controller/SwitchController$Companion.smali d()/c()).
#   Do not use the mask byte on H5086 or the plain byte on h5080 models.
# --------------------------------------------------------------------------

_MASK_OUTLETS = {0: (0x10, 0x01), 1: (0x20, 0x02), 2: (0x40, 0x04)}


def mask_switch_byte(on: bool, outlet: int | None = 0) -> int:
    if outlet is None:
        return 0xFF if on else 0xF0
    try:
        mask, value = _MASK_OUTLETS[outlet]
    except KeyError:
        raise ValueError(f"outlet must be 0, 1, 2 or None (all), got {outlet!r}") from None
    return mask | (value if on else 0)


def build_switch_write_frame(model: str, on: bool, outlet: int | None = 0) -> bytes:
    cap = _require_implementable(model)
    if cap.switch_style == "plain":
        if outlet not in (0, None):
            raise ValueError(f"{cap.model} has a single outlet")
        payload = bytes([1 if on else 0])
    else:
        if outlet is not None and cap.outlets is not None and outlet >= cap.outlets:
            raise ValueError(f"{cap.model} has {cap.outlets} outlet(s)")
        payload = bytes([mask_switch_byte(on, outlet)])
    return build_frame(PRO_WRITE, CMD_SWITCH, payload)


def build_switch_read_frame(model: str) -> bytes:
    """Read switch state (also the heartbeat command, cmd 0x01)."""
    _require_implementable(model)
    return build_frame(PRO_READ, CMD_SWITCH)


def build_total_switch_write_frame(model: str, on: bool) -> bytes:
    """All-outlets write.

    H5089: evidenced Controller4TotalSwitch frame ``33 02 <0|1>``
    (q() returns a one-byte payload; the null-Boolean form is the
    empty-payload read, see build_total_switch_read_frame).
    Other multi-outlet mask plugs (H5082/H5160/H5161) keep the
    mask-all byte from SwitchControllerV2.q().
    """
    cap = _require_implementable(model)
    if cap.total_switch_cmd is not None:
        return build_frame(PRO_WRITE, cap.total_switch_cmd,
                           bytes([1 if on else 0]))
    if cap.switch_style != "mask" or (cap.outlets or 1) < 2:
        raise ValueError(f"{cap.model} has no multi-outlet total switch")
    return build_switch_write_frame(model, on, outlet=None)


def build_total_switch_read_frame(model: str) -> bytes:
    """H5089 total-switch read: ``AA 02`` (empty payload form)."""
    cap = _require_implementable(model)
    if cap.total_switch_cmd is None:
        raise ValueError(f"{cap.model} has no evidenced total switch")
    return build_frame(PRO_READ, cap.total_switch_cmd)


def build_night_light_write_frame(model: str, on: bool) -> bytes:
    """H5089 night-light switch: ``33 1B 01 01 <0|1>``.

    Controller4NlSwitch bool q() = [h()=1, m()=1, on?1:0],
    cmd b0()=0x1B (see CMD_NIGHT_LIGHT_H5089 note).
    """
    cap = _require_implementable(model)
    if cap.night_light_cmd is None:
        raise ValueError(f"{cap.model} has no evidenced night light")
    return build_frame(PRO_WRITE, cap.night_light_cmd,
                       bytes([1, 1, 1 if on else 0]))


def build_night_light_value_write_frame(model: str, value: int) -> bytes:
    """H5089 night-light integer value: ``33 1B 01 02 <value>``.

    Controller4NlSwitch int q() = [1, 2, value] with the value
    converted via Byte.parseByte(decimal), so -128..127 only.
    The APK extract does not label this value's unit/range
    (cloud grammar calls the shared level brightness 1..100);
    callers must not present a range the evidence does not give.
    """
    cap = _require_implementable(model)
    if cap.night_light_cmd is None:
        raise ValueError(f"{cap.model} has no evidenced night light")
    if type(value) is not int or not -128 <= value <= 127:
        raise ValueError("night-light value must be an int in -128..127")
    return build_frame(PRO_WRITE, cap.night_light_cmd,
                       bytes([1, 2, value & 0xFF]))


def build_night_light_read_frame(model: str) -> bytes:
    """H5089 night-light read: ``AA 1B 01`` (p()=[h()=1])."""
    cap = _require_implementable(model)
    if cap.night_light_cmd is None:
        raise ValueError(f"{cap.model} has no evidenced night light")
    return build_frame(PRO_READ, cap.night_light_cmd, bytes([1]))


@dataclass(frozen=True, slots=True)
class NightLightState:
    on: bool
    value: int  # signed byte; unit/range unlabelled in APK extract


def parse_night_light_frame(
    model: str, frame: bytes, *, verify_checksum: bool = True
) -> NightLightState | None:
    """Night-light reply/notify body ``[1, on==1, value]``.

    Controller4NlSwitch.parseValidBytes and Notify4NightLight.e()
    both require body[0]==1, on iff body[1]==1, value=body[2].
    Returns None for any other frame.
    """
    cap = _require_implementable(model)
    if cap.night_light_cmd is None:
        return None
    parsed = try_parse_frame(frame, verify_checksum=verify_checksum)
    if parsed is None or parsed.command_type != cap.night_light_cmd:
        return None
    if parsed.pro_type not in (PRO_READ, PRO_WRITE, PRO_NOTIFY):
        return None
    body = parsed.payload
    if len(body) < 3 or body[0] != 1:
        return None
    value = body[2] - 256 if body[2] > 127 else body[2]
    return NightLightState(on=body[1] == 1, value=value)


@dataclass(frozen=True, slots=True)
class NightLightColourState:
    """H5089 steady-colour readback (LightModeInfo parse).

    ``rgb``/``kelvin`` are only present for the COLOR submode;
    scene/DIY submodes carry no steady colour in this layout and
    are reported by name/raw byte only, never as a colour.
    """

    submode: int
    submode_name: str | None
    rgb: tuple[int, int, int] | None
    kelvin: int | None


def _require_h5089_colour(model: str) -> PlugCapability:
    cap = _require_implementable(model)
    if cap.model != "H5089" or cap.night_light_cmd is None:
        raise ValueError(
            f"{cap.model} steady night-light colour is not evidenced; "
            "refusing to borrow the H5089 LightRgbController route")
    return cap


def build_night_light_colour_write_frame(
    model: str,
    rgb: tuple[int, int, int],
    *,
    kelvin: int = 0,
    extra: int | None = None,
) -> bytes:
    """H5089 steady colour: ``3A 1B 05 [extra] 0D RR GG BB KK KK``.

    Steady RGB uses Kelvin 0000 (ModeColor(rgb, 0)); the app's
    colour-temperature path reuses the same frame with the
    existing RGB and a big-endian Kelvin, so ``kelvin`` is
    accepted here but no Kelvin range is claimed.  ``extra`` is
    the optional LightModeInfo byte the app inserts between the
    selector and submode when changeLightRgb is called with one;
    the palette/my-colour UI path passes none.
    """
    cap = _require_h5089_colour(model)
    if (type(rgb) is not tuple or len(rgb) != 3 or any(
            type(channel) is not int or not 0 <= channel <= 0xFF
            for channel in rgb)):
        raise ValueError("rgb must be a tuple of three ints in 0..255")
    if type(kelvin) is not int or not 0 <= kelvin <= 0xFFFF:
        raise ValueError("kelvin must be an int in 0..65535")
    if extra is not None and (type(extra) is not int
                              or not 0 <= extra <= 0xFF):
        raise ValueError("extra must be None or an int in 0..255")
    payload = bytes([NIGHT_LIGHT_COLOUR_SELECTOR])
    if extra is not None:
        payload += bytes([extra])
    payload += bytes([NIGHT_LIGHT_SUBMODE_COLOR]) + bytes(rgb)
    payload += kelvin.to_bytes(2, "big")
    return build_frame(PRO_WRITE_SYNC, cap.night_light_cmd, payload)


def build_night_light_colour_read_frame(model: str) -> bytes:
    """H5089 steady-colour read: ``AA 1B 05`` (LightRgbController p())."""
    cap = _require_h5089_colour(model)
    return build_frame(PRO_READ, cap.night_light_cmd,
                       bytes([NIGHT_LIGHT_COLOUR_SELECTOR]))


def parse_night_light_colour_frame(
    model: str, frame: bytes, *, verify_checksum: bool = True
) -> NightLightColourState | None:
    """Parse an ``AA 1B`` colour reply body ``[5, submode, ...]``.

    Also accepts the 0x3A sync-write reply when it carries the
    full body.  Returns None for the switch body ([1, on, value]),
    other commands, and truncated COLOR bodies -- a reply that
    does not match is not a colour readback.
    """
    cap = _require_implementable(model)
    if cap.model != "H5089" or cap.night_light_cmd is None:
        return None
    parsed = try_parse_frame(frame, verify_checksum=verify_checksum)
    if parsed is None or parsed.command_type != cap.night_light_cmd:
        return None
    if parsed.pro_type not in (PRO_READ, PRO_WRITE_SYNC):
        return None
    body = parsed.payload
    if len(body) < 2 or body[0] != NIGHT_LIGHT_COLOUR_SELECTOR:
        return None
    submode = body[1]
    names = {
        NIGHT_LIGHT_SUBMODE_COLOR: "color",
        NIGHT_LIGHT_SUBMODE_SCENE: "scene",
        NIGHT_LIGHT_SUBMODE_DIY: "diy",
    }
    if submode != NIGHT_LIGHT_SUBMODE_COLOR:
        return NightLightColourState(submode, names.get(submode), None, None)
    if len(body) < 7:
        return None
    return NightLightColourState(
        submode=submode,
        submode_name="color",
        rgb=(body[2], body[3], body[4]),
        kelvin=int.from_bytes(body[5:7], "big"),
    )


# --------------------------------------------------------------------------
# Plug child lock (H5086/H5089) and H5086 indicator not-disturb /
# power warning.  Layouts traced in the CMD_NIGHT_LIGHT note above.
# H5083 child lock/indicator are NOT wired here: its UI gate
# (hard>=10003, soft>=40100) is known but no H5083 controller
# serializer is in the extract, and borrowing the H5086/H5089
# [2,on] payload for an encrypted-session model would be a guess.
# --------------------------------------------------------------------------


def build_child_lock_write_frame(model: str, on: bool) -> bytes:
    """Child lock: ``33 1F 02 <0|1>`` (H5086/H5089 only)."""
    cap = _require_implementable(model)
    if cap.model not in CHILD_LOCK_MODELS:
        raise ValueError(
            f"{cap.model} child-lock serializer is not evidenced; "
            "refusing to borrow the H5086/H5089 payload")
    return build_frame(PRO_WRITE, CMD_CHILD_LOCK,
                       bytes([2, 1 if on else 0]))


def build_child_lock_read_frame(model: str) -> bytes:
    """Child-lock read. H5089 p()=[2] -> ``AA 1F 02``; the H5086
    companion read constructor carries a null payload -> ``AA 1F``.
    """
    cap = _require_implementable(model)
    if cap.model not in CHILD_LOCK_MODELS:
        raise ValueError(f"{cap.model} child lock is not evidenced")
    payload = bytes([2]) if cap.model == "H5089" else b""
    return build_frame(PRO_READ, CMD_CHILD_LOCK, payload)


def parse_child_lock_frame(
    model: str, frame: bytes, *, verify_checksum: bool = True
) -> bool | None:
    """Child-lock reply body ``[2, on==1]``; None if not that reply."""
    cap = _require_implementable(model)
    if cap.model not in CHILD_LOCK_MODELS:
        return None
    parsed = try_parse_frame(frame, verify_checksum=verify_checksum)
    if parsed is None or parsed.command_type != CMD_CHILD_LOCK:
        return None
    if parsed.pro_type not in (PRO_READ, PRO_WRITE):
        return None
    body = parsed.payload
    if len(body) < 2 or body[0] != 2:
        return None
    return body[1] == 1


@dataclass(frozen=True, slots=True)
class IndicatorNotDisturb:
    """H5086 indicator-light not-disturb window (LightController)."""

    enable: bool
    start_hour: int
    start_min: int
    end_hour: int
    end_min: int
    forever: bool


def build_indicator_not_disturb_write_frame(
    model: str, info: IndicatorNotDisturb
) -> bytes:
    """``33 16 <enable> <startH> <startM> <endH> <endM> <forever>``."""
    cap = _require_implementable(model)
    if cap.model != "H5086":
        raise ValueError(f"{cap.model} indicator serializer is not evidenced")
    for name, value, hi in (
        ("start_hour", info.start_hour, 23), ("end_hour", info.end_hour, 23),
        ("start_min", info.start_min, 59), ("end_min", info.end_min, 59),
    ):
        if type(value) is not int or not 0 <= value <= hi:
            raise ValueError(f"{name} must be an int in 0..{hi}")
    return build_frame(PRO_WRITE, CMD_INDICATOR_LIGHT, bytes([
        1 if info.enable else 0, info.start_hour, info.start_min,
        info.end_hour, info.end_min, 1 if info.forever else 0,
    ]))


def build_indicator_not_disturb_read_frame(model: str) -> bytes:
    """H5086 indicator read: ``AA 16`` (null-payload constructor)."""
    cap = _require_implementable(model)
    if cap.model != "H5086":
        raise ValueError(f"{cap.model} indicator serializer is not evidenced")
    return build_frame(PRO_READ, CMD_INDICATOR_LIGHT)


def parse_indicator_not_disturb_frame(
    model: str, frame: bytes, *, verify_checksum: bool = True
) -> IndicatorNotDisturb | None:
    """Reply body is the same 6-byte layout as the write payload;
    enable iff body[0]==1, forever iff body[5]==1
    (LightController$Companion.e())."""
    cap = _require_implementable(model)
    if cap.model != "H5086":
        return None
    parsed = try_parse_frame(frame, verify_checksum=verify_checksum)
    if parsed is None or parsed.command_type != CMD_INDICATOR_LIGHT:
        return None
    if parsed.pro_type not in (PRO_READ, PRO_WRITE):
        return None
    body = parsed.payload
    if len(body) < 6:
        return None
    return IndicatorNotDisturb(
        enable=body[0] == 1, start_hour=body[1], start_min=body[2],
        end_hour=body[3], end_min=body[4], forever=body[5] == 1,
    )


def build_power_warning_write_frame(
    model: str, on: bool, value: int | None, *, v2: bool = False
) -> bytes:
    """H5086 power warning. V1 d(): ``33 27 <on> <BE16>`` with
    0xFFFF when value is null; e(): ``33 27 02 <on> <BE16>``.
    ``v2=True`` selects the e() form.  The value's unit is not
    labelled in the extract, so no unit is claimed here.
    """
    cap = _require_implementable(model)
    if cap.model != "H5086":
        raise ValueError(f"{cap.model} power warning is not evidenced")
    raw = 0xFFFF if value is None else value
    if type(raw) is not int or not 0 <= raw <= 0xFFFF:
        raise ValueError("power-warning value must fit BE16")
    payload = (bytes([2, 1 if on else 0]) if v2
               else bytes([1 if on else 0])) + raw.to_bytes(2, "big")
    return build_frame(PRO_WRITE, CMD_POWER_WARNING_H5086, payload)


def parse_switch_frame(
    model: str, frame: bytes, *, verify_checksum: bool = True
) -> tuple[bool, ...]:
    """Outlet states from a cmd-0x01 read/heartbeat reply."""
    cap = _require_implementable(model)
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_READ or parsed.command_type != CMD_SWITCH:
        raise ValueError("not a switch read reply")
    if cap.switch_style == "plain":
        return (parsed.payload[0] == 1,)
    count = cap.outlets or 1
    bits = parsed.payload[0]
    return tuple(bool(bits >> i & 1) for i in range(count))


# --------------------------------------------------------------------------
# H5086 electric (energy/power) reading
#
# Read: pro=0xAA cmd=0x19 (DeviceElectricController.getCommandType()=0x19).
# The same layout arrives unsolicited as notify pro=0xEE subtype=0x19
# (h5086/ble/DeviceStateNotifyParse.smali c()=0x19, e() -> Companion.d()).
# Payload (frame[2:], big-endian unsigned fields -- BleUtil.getSignedInt
# with hFirst=true is big-endian despite the name):
#   [0:3]  runtime raw   / 60    -> runtime (app stores int; raw is
#                                   seconds if the result is minutes --
#                                   unit not labelled in ElectricData)
#   [3:6]  electricUse   / 10000 -> energy (kWh by app UI convention;
#                                   unit string not in the parser)
#   [6:8]  volts         / 100
#   [8:10] amps          / 100
#   [10:13] activePower  / 100   -> watts
# (h5086/ble/controller/DeviceElectricController$Companion.smali d();
# field order runtime/electricUse/volts/amps/activePower from
# h5086/network/entity/ElectricData.smali constructor (IFFFF).)
# The APK layout above names no power-factor field, but the
# community ee19 decoder (community_ports_protocol, captured
# packets) shows a PF percent byte at frame[15] (payload[13]) on
# both encrypted and plaintext notifications.  PF is therefore
# surfaced only from that decoder (power_factor_pct below);
# parse_electric_payload leaves it None rather than claiming the
# byte for the AA 19 read reply, where it is not separately
# evidenced.  derived_power_factor remains P/(V*A).
# --------------------------------------------------------------------------

#: Unit provenance for H5086 electric fields.  Scales are from
#: the APK parser; energy/runtime units are app-UI convention,
#: not labelled in the parser, and no known-load hardware
#: comparison exists -- do not present them as proven units.
ELECTRIC_UNIT_PROVENANCE: dict[str, str] = {
    "voltage_v": "APK field name + /100 scale",
    "current_a": "APK field name + /100 scale",
    "power_w": "APK activePower field + /100 scale",
    "energy_kwh": "/10000 scale; kWh is app-UI convention, "
                  "unit string not in parser, hardware-unproven",
    "runtime_minutes": "raw/60; raw-seconds reading is an "
                       "interpretation, unit not labelled, "
                       "hardware-unproven",
    "power_factor_pct": "community ee19 capture byte only; "
                        "not in APK parser",
    "derived_power_factor": "derived P/(V*A), not a wire field",
}


@dataclass(frozen=True, slots=True)
class ElectricReading:
    runtime_raw: int
    runtime_minutes: int
    energy_kwh: float
    voltage_v: float
    current_a: float
    power_w: float
    # Wire PF percent from the ee19 notification decoder only;
    # None when the reading came from the AA 19 read reply.
    power_factor_pct: int | None = None

    @property
    def derived_power_factor(self) -> float | None:
        """P/(V*A), derived -- not a wire field. None when V*A == 0."""
        apparent = self.voltage_v * self.current_a
        if apparent <= 0:
            return None
        return min(1.0, self.power_w / apparent)


def build_electric_read_frame() -> bytes:
    return build_frame(PRO_READ, CMD_ELECTRIC_H5086)


def parse_electric_payload(payload: bytes) -> ElectricReading:
    if len(payload) < 13:
        raise ValueError(f"electric payload needs 13 bytes, got {len(payload)}")
    runtime_raw = int.from_bytes(payload[0:3], "big")
    return ElectricReading(
        runtime_raw=runtime_raw,
        runtime_minutes=runtime_raw // 60,
        energy_kwh=int.from_bytes(payload[3:6], "big") / 10_000,
        voltage_v=int.from_bytes(payload[6:8], "big") / 100,
        current_a=int.from_bytes(payload[8:10], "big") / 100,
        power_w=int.from_bytes(payload[10:13], "big") / 100,
    )


def parse_electric_frame(
    frame: bytes, *, verify_checksum: bool = True
) -> ElectricReading:
    """Electric reading from a cmd-0x19 read reply or 0xEE/0x19 notify."""
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if not (
        (parsed.pro_type == PRO_READ and parsed.command_type == CMD_ELECTRIC_H5086)
        or (parsed.pro_type == PRO_NOTIFY
            and parsed.command_type == NOTIFY_ELECTRIC_H5086)
    ):
        raise ValueError("not an electric reply/notification")
    return parse_electric_payload(parsed.payload)


# --------------------------------------------------------------------------
# Notifications and stateful session parsing
# --------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class PlugNotification:
    kind: str  # "electric" | "wifi" | "read_all" | "unknown"
    subtype: int
    payload: bytes
    electric: ElectricReading | None = None
    wifi_connected: bool | None = None


def parse_notify_frame(
    frame: bytes, *, verify_checksum: bool = True
) -> PlugNotification:
    """Parse a pro=0xEE notification.

    Subtypes evidenced: 0x19 electric (H5086 DeviceStateNotifyParse),
    0x11 wifi state, payload[0]==0 means connected (h5080 and h5086
    WifiNotifyParse), 0xAA read-all trigger (H5086 ReadAllNotifyParse,
    no payload fields).  Unknown subtypes are returned, not dropped,
    so wiring can log them.
    """
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_NOTIFY:
        raise ValueError(f"not a notification: pro_type=0x{parsed.pro_type:02x}")
    subtype = parsed.command_type
    if subtype == NOTIFY_ELECTRIC_H5086:
        return PlugNotification(
            "electric", subtype, parsed.payload,
            electric=parse_electric_payload(parsed.payload),
        )
    if subtype == NOTIFY_WIFI:
        return PlugNotification(
            "wifi", subtype, parsed.payload,
            wifi_connected=parsed.payload[0] == 0,
        )
    if subtype == NOTIFY_READ_ALL_H5086:
        return PlugNotification("read_all", subtype, parsed.payload)
    return PlugNotification("unknown", subtype, parsed.payload)


@dataclass(frozen=True, slots=True)
class PlugEvent:
    kind: str
    switch_states: tuple[bool, ...] | None = None
    night_light: NightLightState | None = None
    night_light_colour: NightLightColourState | None = None
    child_lock: bool | None = None
    indicator_not_disturb: IndicatorNotDisturb | None = None
    electric: ElectricReading | None = None
    write_success: bool | None = None
    secret_token_received: bool = False
    wifi_connected: bool | None = None
    night_light: NightLightState | None = None
    child_lock: bool | None = None


@dataclass(slots=True)
class PlugSessionState:
    """Stateful parser for one plug connection.

    Feed every notification value to :meth:`apply_frame`.  Switch writes
    are only reflected in ``switch_states`` after a successful write ack
    (or a later read/heartbeat), matching the app's write-result flow;
    a failed ack leaves the previous state untouched.  The secret token
    is held for the check-secret frame but excluded from ``repr`` and
    must never be logged or put in diagnostics.
    """

    model: str
    verify_checksum: bool = True
    switch_states: tuple[bool, ...] | None = None
    night_light: NightLightState | None = None
    night_light_colour: NightLightColourState | None = None
    child_lock: bool | None = None
    indicator_not_disturb: IndicatorNotDisturb | None = None
    electric: ElectricReading | None = None
    wifi_connected: bool | None = None
    authenticated: bool | None = None
    secret_token: bytes | None = field(default=None, repr=False)
    _pending_switch: tuple[bool, int | None] | None = field(
        default=None, repr=False
    )

    def __post_init__(self) -> None:
        self.model = _require_implementable(self.model).model

    def invalidate_authentication(self) -> None:
        """Forget session readiness for a dead/new connection.

        The credential itself is retained (presenting it again is not
        re-pairing); only the proof that *this* connection accepted it
        is discarded, along with any switch write still awaiting its
        ack on the old connection.  Callers must invoke this on every
        new connection and on orderly and unexpected disconnects.
        """
        self.authenticated = None
        self._pending_switch = None

    # -- outbound helpers -------------------------------------------------
    def read_secret_key_frame(self) -> bytes:
        return build_read_secret_key_frame()

    def check_secret_key_frame(self) -> bytes:
        if self.secret_token is None:
            raise ValueError("no secret token stored for this plug yet")
        return build_check_secret_key_frame(self.secret_token)

    def switch_write_frame(self, on: bool, outlet: int | None = 0) -> bytes:
        frame = build_switch_write_frame(self.model, on, outlet)
        self._pending_switch = (on, outlet)
        return frame

    def switch_read_frame(self) -> bytes:
        return build_switch_read_frame(self.model)

    def electric_read_frame(self) -> bytes:
        if not capability_for(self.model).energy:
            raise ValueError(f"{self.model} has no evidenced energy reading")
        return build_electric_read_frame()

    # -- inbound ----------------------------------------------------------
    def apply_frame(self, frame: bytes) -> PlugEvent:
        parsed = try_parse_frame(frame, verify_checksum=self.verify_checksum)
        if parsed is None:
            return PlugEvent("invalid_frame")

        if parsed.pro_type == PRO_NOTIFY:
            nl = parse_night_light_frame(
                self.model, frame, verify_checksum=self.verify_checksum)
            if nl is not None:
                self.night_light = nl
                return PlugEvent("notify_night_light", night_light=nl)
            note = parse_notify_frame(
                frame, verify_checksum=self.verify_checksum
            )
            if note.electric is not None:
                self.electric = note.electric
            if note.wifi_connected is not None:
                self.wifi_connected = note.wifi_connected
            return PlugEvent(
                f"notify_{note.kind}",
                electric=note.electric,
                wifi_connected=note.wifi_connected,
            )

        if parsed.pro_type == PRO_READ:
            if parsed.command_type == CMD_SWITCH:
                self.switch_states = parse_switch_frame(
                    self.model, frame, verify_checksum=self.verify_checksum
                )
                self._pending_switch = None
                return PlugEvent("switch_state", switch_states=self.switch_states)
            if parsed.command_type == CMD_READ_SECRET_KEY:
                token = parse_secret_key_response(
                    frame, verify_checksum=self.verify_checksum
                )
                if token is None:
                    return PlugEvent("secret_key_refused")
                self.secret_token = token
                return PlugEvent("secret_key", secret_token_received=True)
            if parsed.command_type == CMD_ELECTRIC_H5086:
                self.electric = parse_electric_payload(parsed.payload)
                return PlugEvent("electric", electric=self.electric)
            colour = parse_night_light_colour_frame(
                self.model, frame, verify_checksum=self.verify_checksum)
            if colour is not None:
                self.night_light_colour = colour
                return PlugEvent(
                    "night_light_colour_state", night_light_colour=colour)
            nl = parse_night_light_frame(
                self.model, frame, verify_checksum=self.verify_checksum)
            if nl is not None:
                self.night_light = nl
                return PlugEvent("night_light_state", night_light=nl)
            lock = parse_child_lock_frame(
                self.model, frame, verify_checksum=self.verify_checksum)
            if lock is not None:
                self.child_lock = lock
                return PlugEvent("child_lock_state", child_lock=lock)
            ind = parse_indicator_not_disturb_frame(
                self.model, frame, verify_checksum=self.verify_checksum)
            if ind is not None:
                self.indicator_not_disturb = ind
                return PlugEvent("indicator_state")
            return PlugEvent("unknown_read")

        if parsed.pro_type == PRO_WRITE_SYNC:
            colour = parse_night_light_colour_frame(
                self.model, frame, verify_checksum=self.verify_checksum)
            if colour is not None:
                self.night_light_colour = colour
                return PlugEvent(
                    "night_light_colour_state", night_light_colour=colour)
            return PlugEvent("write_result", write_success=None)

        if parsed.pro_type == PRO_WRITE:
            success = parsed.payload[0] == 0
            if parsed.command_type == CMD_CHECK_SECRET_KEY:
                self.authenticated = success
                return PlugEvent("auth_result", write_success=success)
            if parsed.command_type == CMD_SWITCH:
                if success and self._pending_switch is not None:
                    on, outlet = self._pending_switch
                    count = capability_for(self.model).outlets or 1
                    states = list(self.switch_states or (False,) * count)
                    if outlet is None:
                        states = [on] * count
                    elif outlet < count:
                        states[outlet] = on
                    self.switch_states = tuple(states)
                self._pending_switch = None
                return PlugEvent(
                    "switch_write_result",
                    switch_states=self.switch_states,
                    write_success=success,
                )
            return PlugEvent("write_result", write_success=success)

        return PlugEvent("unknown_frame")
