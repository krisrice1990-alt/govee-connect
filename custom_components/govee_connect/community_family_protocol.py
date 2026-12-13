"""Community/APK-evidenced family support not yet wired elsewhere.

Pure protocol code: no Home Assistant imports, no Bluetooth I/O.

Landed here (Batch C, 2026-12-12): the H5160/H5161 three-outlet strip
family.  Evidence is the APK call path already traced in
``docs/LOCAL-SUPPORT-INVENTORY.md`` (plug section, "Also in the h5080
package") and recorded in ``plug_protocol.py`` comments, but the models
had not been added to ``plug_protocol.MODEL_CAPABILITIES`` or
``const.PLUG_MODELS`` (done in 0.4.0):

* goodsType 90 -> FrameV4 / ``adjust/v4/BleOpV4``;
  ``Support.getPlugNum(90) = 3`` outlets
  (``h5080/pact/Support.smali``, ``V3BleIotSkuItem.f() = 90`` --
  note the V3 item class carries goods 90 while AdjustAc maps
  90 -> FrameV4; both facts are as recorded in the inventory).
* BleOpV4, like BleOpV1/V2/V3 and BleOp4H5089, constructs
  ``h5080/ble/controller/SwitchControllerV2`` and a base2light
  ``SecretKeyController``, so the mask switch byte and the B1/B2
  eight-byte secret handshake from ``plug_protocol`` apply unchanged.
  Mask byte (``SwitchControllerV2.q()``): outlet 0 ``0x10|on``,
  outlet 1 ``0x20|(on?2:0)``, outlet 2 ``0x40|(on?4:0)``,
  all ``0xF0|(on?0x0F:0)``.  Read/heartbeat reply payload[0] is a
  bitfield, bit i = outlet i.
* Community corroboration of the product shape only (not the BLE
  layout): lasswellt/govee-homeassistant README lists H5160/H5161 as
  three-outlet strips whose per-outlet switches exist over AWS IoT
  (cloud) in that integration; Kosztyk/govee_native README lists
  "H5160/H5161 outlets" without stating the transport.  Neither is
  used as BLE evidence; the APK call path above is.

Nothing here is hardware-proven.  No code was copied from any upstream
repository; frame construction reuses this project's own
``plug_protocol`` builders (independent implementation of the evidenced
protocol behaviour).

Also here: explicit refusal guards for candidates whose layout is NOT
exact in the available evidence, so a future wiring pass cannot invent
frames for them by analogy.  Each guard names the missing evidence.
See ``docs/EVIDENCE-LEDGER.md`` and ``docs/SOURCE-INVENTORY.md``.

Wiring (done in 0.4.0 integration): capability rows merged into
``plug_protocol.MODEL_CAPABILITIES`` (3 outlets, mask), models added
to ``const.PLUG_MODELS``, discovery token regex learned ``516[01]``,
manifest matcher ``*H516*`` added; the generic appliance coordinator
+ switch platform therefore create three outlet entities per strip.
This module remains the strip-specific builders/guards and fixtures.
It is intentionally not imported by production code: the live
strip path is the generic plug path above, and this module is the
evidence record + refusal registry exercised by tests, so a
future wiring pass cannot invent frames for refused candidates.
"""

from __future__ import annotations


import re
from dataclasses import dataclass

try:  # package import (Home Assistant)
    from .plug_protocol import (
        CMD_SWITCH,
        PRO_READ,
        build_check_secret_key_frame,
        build_frame,
        build_read_secret_key_frame,
        mask_switch_byte,
        parse_frame,
        parse_secret_key_response,
    )
except ImportError:  # direct file load (offline tests, as in tests/)
    from plug_protocol import (  # type: ignore[no-redef]
        CMD_SWITCH,
        PRO_READ,
        build_check_secret_key_frame,
        build_frame,
        build_read_secret_key_frame,
        mask_switch_byte,
        parse_frame,
        parse_secret_key_response,
    )

__all__ = [
    "STRIP_MODELS",
    "StripCapability",
    "STRIP_CAPABILITIES",
    "InsufficientEvidenceError",
    "REFUSALS",
    "require_evidenced",
    "strip_capability_for",
    "build_strip_switch_write_frame",
    "build_strip_switch_read_frame",
    "parse_strip_switch_frame",
    "strip_advertisement_match",
    "StripSessionState",
    "build_read_secret_key_frame",
    "build_check_secret_key_frame",
    "parse_secret_key_response",
]

STRIP_MODELS = frozenset({"H5160", "H5161"})


@dataclass(frozen=True, slots=True)
class StripCapability:
    model: str
    goods_type: int
    outlets: int
    switch_style: str  # always "mask" for this family
    energy: bool
    verdict: str
    evidence: str


STRIP_CAPABILITIES: dict[str, StripCapability] = {
    "H5160": StripCapability(
        "H5160", 90, 3, "mask", False, "implementable",
        "h5080/pact/Support.smali getPlugNum(90)=3; "
        "adjust/AdjustAc.smali 90->FrameV4; adjust/v4/BleOpV4 "
        "(SwitchControllerV2 + SecretKeyController), per "
        "docs/LOCAL-SUPPORT-INVENTORY.md plug section; H5160 is "
        "named in 7.6.21 AbsDevice/DeviceModel",
    ),
    # Sibling-inherited: no H5161 SKU string/registration trace
    # in the 7.6.21 reference.  Source-derived, not implementable
    # on exact-SKU evidence.
    "H5161": StripCapability(
        "H5161", 90, 3, "mask", False, "source_derived",
        "sibling-inherited goodsType-90 strip family (see H5160); "
        "per-SKU registration not traced in 7.6.21 -- "
        "source-derived, hardware-unproven",
    ),
}


def strip_capability_for(model: str) -> StripCapability:
    try:
        return STRIP_CAPABILITIES[model.strip().upper()]
    except KeyError:
        raise ValueError(f"unknown strip model: {model!r}") from None


def build_strip_switch_write_frame(
    model: str, on: bool, outlet: int | None = 0
) -> bytes:
    """Mask switch write; ``outlet=None`` is the all-outlets value.

    Unlike the APK (which maps any unknown outlet index to "all"),
    an out-of-range outlet raises -- silently switching every outlet
    on a typo is not acceptable.
    """
    cap = strip_capability_for(model)
    if outlet is not None and not 0 <= outlet < cap.outlets:
        raise ValueError(f"{cap.model} has {cap.outlets} outlets")
    return build_frame(0x33, CMD_SWITCH, bytes([mask_switch_byte(on, outlet)]))


def build_strip_switch_read_frame(model: str) -> bytes:
    """Read switch state (cmd 0x01, also the heartbeat command)."""
    strip_capability_for(model)
    return build_frame(PRO_READ, CMD_SWITCH)


def parse_strip_switch_frame(
    model: str, frame: bytes, *, verify_checksum: bool = True
) -> tuple[bool, bool, bool]:
    """Outlet states (0, 1, 2) from a cmd-0x01 read/heartbeat reply."""
    cap = strip_capability_for(model)
    parsed = parse_frame(frame, verify_checksum=verify_checksum)
    if parsed.pro_type != PRO_READ or parsed.command_type != CMD_SWITCH:
        raise ValueError("not a switch read reply")
    bits = parsed.payload[0]
    return tuple(bool(bits >> i & 1) for i in range(cap.outlets))  # type: ignore[return-value]


# Bounded SKU token, same identification basis as plug_protocol: the
# shared GATT service UUID is used by lights/appliances/plugs alike and
# can never name a strip model, so it is deliberately not a match.
_STRIP_NAME_TOKEN = re.compile(
    r"(?<![0-9A-Z])(?:GVH|GV)(516[01])(?![0-9A-Z])"
    r"|(?<![0-9A-Z])H(516[01])(?![0-9A-Z])",
    re.IGNORECASE,
)


def strip_advertisement_match(name: str | None) -> str | None:
    """Model named by an exact bounded SKU token in ``name``, else None."""
    if not name:
        return None
    match = _STRIP_NAME_TOKEN.search(name)
    if match is None:
        return None
    return "H" + (match.group(1) or match.group(2)).upper()


@dataclass(slots=True)
class StripSessionState:
    """Minimal stateful session: secret handshake + outlet states.

    Authentication ordering/reconnect invalidation are owned by the
    appliance coordinator (Batch A); this state object only records
    what exact frames prove and never marks a write applied from the
    write itself -- outlet state changes only on a read reply.
    """

    model: str
    outlets: tuple[bool, bool, bool] | None = None
    secret_refused: bool = False

    def __post_init__(self) -> None:
        self.model = strip_capability_for(self.model).model

    def apply_frame(self, frame: bytes) -> str:
        """Feed one notification/reply frame; return what it proved."""
        parsed = parse_frame(frame)
        if parsed.pro_type == PRO_READ and parsed.command_type == CMD_SWITCH:
            self.outlets = parse_strip_switch_frame(self.model, frame)
            return "switch_state"
        if parsed.pro_type == PRO_READ and parsed.command_type == 0xB1:
            token = parse_secret_key_response(frame)
            self.secret_refused = token is None
            return "secret" if token is not None else "secret_refused"
        return "ignored"


# ---------------------------------------------------------------------------
# Refusal guards: candidates checked in Batch C/D whose exact local
# layout is NOT in the available evidence.  require_evidenced() raises
# for these instead of letting a caller invent a frame by analogy.
# ---------------------------------------------------------------------------


class InsufficientEvidenceError(ValueError):
    # Pure builders raise this before any frame exists: explicit
    # pre-send marker for routing classifiers (R7).
    pre_send = True

    """Raised when a family's local layout is not exactly evidenced."""


REFUSALS: dict[str, str] = {
    "H5081": (
        "no local route: Wi-Fi-only plug per its manual (IEEE "
        "802.11 b/g/n 2.4 GHz; no BLE radio in the specs); "
        "homebridge wiki 2026-11-01: LAN red / AWS green / BLE "
        "red; govee2mqtt users report it as legacy cloud-only; "
        "AWS-only, no BLE advertisement or LAN layout in evidence"
    ),
    "H5089_NIGHT_LIGHT_COLOUR": (
        "night-light switch/value/total traced 2026-12-13 "
        "(33 1B 01 01 <on>, 33 1B 01 02 <value>, 33 02 <on>) and "
        "wake/sleep enable toggles are wired experimental "
        "(0x29/0x28 read-merge-write preserving untraced "
        "extra/repeat/RGB/kelvin fields from the device read); "
        "the steady night-light RGB colour payload remains "
        "untraced -- lasswellt RGB is account/AWS, not a local "
        "BLE payload; missing artifact: BLE capture of the app "
        "setting steady night-light colour (exact write + reply)"
    ),
    "H5129_MOTION": (
        "APK catalogue/config say Outdoor Motion Sensor (h5121 family); "
        "motion-settings grammar (cmd 0x01 distance level, cmd 0x03 "
        "light-sensor switch) is wired experimental with read-first/"
        "readback guards, but no motion advertisement layout is "
        "extracted; Bluetooth-Devices/govee-ble parses it as 6-byte "
        "climate reusing the H5075 fixture -- conflict unresolved, "
        "needs a real advertisement capture"
    ),
    "POOL_GATT_CALLER": (
        "H5109/H5310 pool and H5107 status/warning frames are "
        "parsed (sensor_family_protocol) and the 7.6.21 gateway "
        "compose readers were found (H5042 Compose4ReadH5109, "
        "H5043 Compose4ReadH5107/Compose4ReadH5310, H5044 "
        "gateway family; read cmd 0x04, warning cmd 0x08, sent "
        "over BLE to the gateway during sub-device binding). Live "
        "acquisition now runs through a manually-added H5042/H5043/"
        "H5044 gateway entry (gateway_coordinator.py: GATT session, "
        "sno enumeration, per-sno info/warning reads, entities); "
        "advertised gateway identity, 0xAC continuation framing and "
        "steady-state poll safety are still capture-unproven, and a "
        "binding-flow read is not proven steady-state polling. "
        "H5127 presence settings are wired experimental over GATT; " "remaining status extras stay source-only. "
        "(docs/EVIDENCE-LEDGER.md)"
    ),
    "H5054": (
        "leak: 433 MHz RF-only leaf, cloud/gateway push shape only; "
        "missing artifact: H5040 gateway-local protocol capture or "
        "Developer-API state dump showing a live leak value (SDR/"
        "rtl_433 decode exists upstream but this integration does "
        "not drive SDR hardware)"),
    "H5058": (
        "leak: gateway sub-device (types 12/13); pure valid-bytes "
        "grammar traced in apk_trace_protocol; live acquisition runs "
        "through a manually-added H5043 gateway entry "
        "(gateway_coordinator.py)"
    ),
    "H5059": (
        "leak: H5044 gateway sub-device (type 2); pure sub-leak "
        "grammar traced in apk_trace_protocol; live acquisition runs "
        "through a manually-added H5044 gateway entry "
        "(gateway_coordinator.py)"
    ),
    "H5830": (
        "leak: gateway sub-device (type 4, leak/level modes); pure "
        "sub-leak grammar traced in apk_trace_protocol; type-4 "
        "dispatch runs through a manually-added H5044 gateway entry "
        "(gateway_coordinator.py); the H5151 gateway route is unwired"
    ),
    "H1250": (
        "zone-frame light: no SKU serializer layout in evidence; "
        "re-verified 2026-12-13 still blocked -- whole-light LAN "
        "row exists (dependency table 17 seg; HA govee_light_local "
        "list includes H1250) but zone control stays refused "
        "(homebridge-govee #1333 dead toggles, main panel segment "
        "16 outside cloud range 0-15, LAN ptReal ignored)"
    ),
    "H601F": (
        "Matter-only local route, no LAN/BLE route: the manual has "
        "a Matter Guide (QR code, IPv6, BLE commissioning only); "
        "Hubitat Govee Integration V2: no LAN API, just Matter; "
        "homebridge wiki all unknown; govee-local-api issue #182 "
        "is an open request (7 segments), no LAN row -- absent "
        "from the HA govee_light_local list (H601A then H6020); "
        "this tree has no Matter transport, so zone control stays "
        "blocked; cloud segmented zones (main 6, ring 0-5) do not "
        "resolve the local gap"
    ),
    "H1880": (
        "galaxy projector: no BLE/projector-grammar row anywhere "
        "checked 2026-12-13 -- homebridge wiki: absent; HA "
        "govee_light_local list: absent; Brady-Woods curated "
        "SKUs: absent; hippo const.py: absent; LAN table "
        "@18aa5338: absent; final batch A: Govee official WLAN "
        "guide lists H1880 for generic whole-light LAN "
        "(implemented in lan_capabilities, 0x07) -- that is not "
        "a BLE grammar, tri-zone or projector-effect serializer"
    ),
    "H5192": (
        "meat thermometer: no local BLE route -- pull device over "
        "account AWS IoT ptReal only (lasswellt v2026.9.2 #174/"
        "#185, §6.8; 2 probes); this tree has no AWS IoT transport"
    ),
    "H5194": (
        "meat thermometer: no local BLE route -- same AWS IoT "
        "ptReal transport/registers/checksum as H5192 (lasswellt "
        "4730b8f, issue #197; 4 probes); this tree has no AWS IoT "
        "transport"
    ),
    "H5196": (
        "Wi-Fi meat thermometer: no local parser in evidence and "
        "no per-SKU AWS IoT register map (unlike H5192/H5194); "
        "needs a lasswellt-style register map or a Developer-API dump"
    ),
    "H5199": (
        "Wi-Fi meat thermometer: no local parser in evidence and "
        "no per-SKU AWS IoT register map (unlike H5192/H5194); "
        "needs a lasswellt-style register map or a Developer-API dump"
    ),
    "H5610": (
        "Wi-Fi meat thermometer: BLE advertisement route "
        "identified (homebridge-govee #1425, beta 11.41.1-beta.17: "
        "per-probe temperature + base battery from the Bluetooth "
        "signal) but the exact advertisement byte layout is not "
        "yet retrieved, so no parser is wired"
    ),
    "H5210": (
        "thermo-hygrometer mini: catalogue only, no parser class; "
        "no community parser anywhere (govee-ble, HA govee_ble, "
        "openHAB all lack H5210); FCC grant 2026-11-23, needs a "
        "raw advertisement capture"
    ),
    "H5023": (
        "contact sensor: APK SkuH5023 needBle=false, pairs through "
        "H5040 gateway (433 MHz); missing artifact: H5040 "
        "gateway-local sub-device read layout/capture or rtl_433 "
        "RF decode for this SKU -- no BLE advertisement exists in "
        "evidence to parse"),
    "H5024": (
        "motion sensor: as H5023 (needBle=false, H5040 gateway); "
        "missing artifact: H5040 gateway-local read layout/capture "
        "or rtl_433 RF decode for this SKU"),
    "H5026": (
        "motion sensor: catalogue/UI only in 7.6.21; missing "
        "artifact: raw advertisement capture idle/motion plus "
        "pairing-flow evidence settling transport/gateway "
        "dependence -- no layout extracted"),
    "H5901": (
        "water timer: pure read/valve grammar traced in "
        "apk_trace_protocol, but no live session is wired and the "
        "valve must not be operated without fail-safe/hardware proof"
    ),
}


def require_evidenced(key: str) -> None:
    """Raise InsufficientEvidenceError for a refused candidate key."""
    reason = REFUSALS.get(key.strip().upper())
    if reason is not None:
        raise InsufficientEvidenceError(f"{key}: {reason}")
