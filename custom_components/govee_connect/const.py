"""Constants for HA Govee LED BLE."""

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Any

from .h613e_protocol import (
    transform_h613e_percent_packet,
    transform_h613e_register_20_254_packet,
    transform_h613e_static_packet,
)
from .h6199_calibration import WHITE_BALANCE_POSITIONS
from .legacy_family_protocol import (
    transform_brightness_percent_passthrough,
    transform_brightness_register_20_254,
    transform_brightness_register_6_254,
    transform_extended_rgb_percent_brightness,
    transform_extended_rgb_register_20_254_brightness,
    transform_legacy_generic_rgb_percent_brightness,
    transform_legacy_generic_rgb_raw_brightness,
    transform_legacy_generic_rgb_register_20_254,
    transform_legacy_generic_rgb_register_40_254,
    transform_legacy_generic_rgb_register_6_254,
    transform_h3001_encrypted_static,
    transform_legacy_0d_percent_brightness,
    transform_legacy_0d_raw_brightness,
)
from .music_semantics import (
    H1A42_MUSIC_VARIANTS,
    H6117_MUSIC_VARIANTS,
    H6127_MUSIC_VARIANTS,
    H6139_MUSIC_VARIANTS,
    H6159_MUSIC_VARIANTS,
    H617F_MUSIC_VARIANTS,
    H6182_MUSIC_VARIANTS,
    H618A_MUSIC_VARIANTS,
    H619A_MUSIC_VARIANTS,
    H61E5_MUSIC_VARIANTS,
    H61F5_MUSIC_VARIANTS,
    H66A0_MUSIC_VARIANTS,
    H617A_MUSIC_VARIANTS,
    H617C_MUSIC_VARIANTS,
    H617E_MUSIC_VARIANTS,
    H6046_MUSIC_VARIANTS,
    H6072_LEGACY_MUSIC_VARIANTS,
    H6072_MUSIC_VARIANTS,
    H6076_LEGACY_MUSIC_VARIANTS,
    H6076_MUSIC_VARIANTS,
    H6097_MUSIC_VARIANTS,
    H6099_MUSIC_VARIANTS,
    H6102_MUSIC_VARIANTS,
    H6125_MUSIC_VARIANTS,
    H7020_MUSIC_VARIANTS,
    H7025_MUSIC_VARIANTS,
    MusicVariant,
)

DOMAIN = "govee_connect"
ICE_MAKER_MODELS = frozenset({"H7172", "H7178", "H717D"})
# Govee Home 7.5.30 gives these kettle models the same dedicated
# RealTimeTemController.  It reads command 0x10 and converts the signed
# big-endian value to Celsius by dividing by 100.
KETTLE_TEMPERATURE_MODELS = frozenset({"H7170", "H7171", "H7175"})
# APK modules that instantiate the shared base2light SwitchController.  Its
# local BLE serializer is the standard signed ``33 01 <on/off>`` frame.
# Keep device-specific modes, sensors and safety interlocks out until their
# own parser/controller has been ported; this list deliberately exposes only
# the common, APK-confirmed primary-power operation.
SIMPLE_POWER_APPLIANCE_MODELS = frozenset(
    {
        "H7105",
        "H7106",
        "H7102",
        "H7103",
        "H7107",
        "H7111",
        "H7101",
        "H7112",
        "H7120",
        "H7121",
        "H7122",
        "H7123",
        "H7124",
        "H7126",
        "H7127",
        "H7128",
        "H7129",
        "H712C",
        "H7130",
        "H7131",
        "H7132",
        "H7133",
        "H7134",
        "H7135",
        "H7136",
        "H7137",
        "H7138",
        "H713A",
        "H713B",
        "H713C",
        "H713D",
        "H713E",
        "H7140",
        "H7141",
        "H7142",
        "H7143",
        "H7145",
        "H7146",
        "H7147",
        "H7148",
        "H7149",
        "H7150",
        "H7151",
        "H7152",
        "H7153",
        "H7160",
        "H7161",
        "H7162",
        "H7170",
        "H7171",
        "H717A",
        "H7173",
        "H7175",
        "H714E",
        # Batch 5 investigation 2026-12-13: h1162 accessory family
        # exact rows (goods 87/137/182/186, pact 1,1, power only,
        # f_01 light_nonzero; H1168 heartbeat variant).  Power
        # only -- controller/group/music functions not claimed.
        "H1162",
        "H1163",
        "H1167",
        "H1168",
    }
)
# BLE smart plugs with exact APK layouts in plug_protocol.py (h5080/h5086
# packages). H5085 included: its BLE layout is evidenced (goodsType 43
# group, same FrameV1 mask-switch + secret path as H5080/H5083); the
# inventory gate is app-side Matter steering
# (H5085MatterHelper.intercept(), version-gated), not a missing layout,
# so it is wired locally and labelled Matter-preferred in setup
# guidance (plug_protocol.MATTER_PREFERRED_PLUG_MODELS).
# H5081 excluded: no BLE evidence in APK, cloud-only listing.
PLUG_MODELS = frozenset({"H5080", "H5082", "H5083", "H5085", "H5086", "H5089", "H5160", "H5161"})
APPLIANCE_MODELS = ICE_MAKER_MODELS | SIMPLE_POWER_APPLIANCE_MODELS | PLUG_MODELS
CONF_LAN_IP = "lan_ip"
CONF_LAN_DEVICE_ID = "lan_device_id"
CONF_LAN_SKU = "lan_sku"

# ── Batch 4 (v0.6.8 implementation queue): LAN-routed SKUs ───────────────
# SKUs whose local route is the generic govee-local-api LAN path: the
# runtime source of truth is the dependency table itself
# (``lan_coordinator`` reads ``GOVEE_LIGHT_CAPABILITIES`` directly, so
# no per-SKU code is needed here).  This block is the batch-4 record of
# which queue SKUs resolve through that path, and the test oracle for
# their declared capabilities -- not a second capability table.
#
# Evidence: Galorhallen/govee-local-api, develop @ 18aa5338fe3a
# (2026-12-04), SUPPORTED_DEVICES.md (auto-generated from
# ``GOVEE_LIGHT_CAPABILITIES``), read 2026-12-13.  Each entry is
# ``(features bitmask, segment_count, (min_kelvin, max_kelvin))`` with
# the bitmask in ``lan_capabilities.LanLightFeature`` /
# ``govee_local_api.GoveeLightFeatures`` terms: RGB 0x01, colour
# temperature 0x02, brightness 0x04, segment control 0x08, scenes 0x10.
# All ten rows carry RGB + colour temperature + brightness + scenes;
# H60B3 and R1630 additionally carry segment control (3 and 4 segments).
# Segment counts are the dependency's declared counts; H1250 is
# deliberately NOT listed even though the same table rows it with 17
# segments: this tree's evidence is that H1250 ignores ptReal over LAN
# and its main panel sits outside the cloud segment range
# (``cloud_api.SEGMENTED_ZONE_MODELS`` comment, homebridge-govee
# #1333), so a dependency table row alone does not settle device
# acceptance -- H1250 stays blocked (see tests/test_exact_routes_v068.py).
# Real command/device acceptance for all ten rows is still
# hardware-unverified; the route is evidenced, the device is not proven.
BATCH4_LAN_ROUTED_SKUS: dict[str, tuple[int, int, tuple[int, int]]] = {
    "H1310": (0x17, 0, (2000, 9000)),
    "H618G": (0x17, 0, (2000, 9000)),
    "H61D4": (0x17, 0, (2000, 9000)),
    "H7030": (0x17, 0, (2000, 9000)),
    "H60B3": (0x1F, 3, (2000, 9000)),
    "H6861": (0x17, 0, (2000, 9000)),
    "H6871": (0x17, 0, (2000, 9000)),
    "R1630": (0x1F, 4, (2000, 9000)),
    "R6871": (0x17, 0, (2000, 9000)),
    "R707A": (0x17, 0, (2000, 9000)),
}

# ── Worker D (v0.6.8 implementation queue): omitted SKUs, still blocked ───
# The remaining OMITTED_FROM_UPSTREAM_KNOWN_SET SKUs after Batch 4's
# LAN-routed ten.  COUNT CORRECTION: the queue's omitted set has 89
# rows, but only SEVEN of Batch 4's ten LAN SKUs are in it (H1310,
# H618G, H61D4, H7030, R1630, R6871, R707A).  H60B3, H6861 and H6871
# are QUALIFY_BASIC_GRAMMAR rows in the queue CSV, not omitted rows,
# so Batch 4's "89 - 10 = 79" was short by three: the true remaining
# set is 82 SKUs, listed here.  (Batch 4's own triage table lists the
# same 82 blocked rows under a "79" heading.)
#
# Triage result 2026-12-13 (Worker D): 0 of the 82 newly wired.  Every
# SKU was checked in order against (1) the supplied APK evidence --
# all 82 are asset-listing only in docs/APK-SCOPE-INVENTORY.csv
# ("APK membership only; not protocol/live-support/hardware proof")
# with lan_dependency_features null in the coverage-details JSON, and
# no caller/serializer/session exists anywhere in this tree;
# (2) the supplied teh-hippo snapshot (inputs/hippo-7a9b07a const.py
# and README) -- 0 of 82 appear; (3) community code in this tree --
# no mention outside the APK inventory, the coverage rows and Batch 4's
# report/tests; (4) the govee-local-api LAN dependency table at the
# pinned commit (Galorhallen/govee-local-api, develop @ 18aa5338fe3a,
# SUPPORTED_DEVICES.md, 290 models, re-read in full 2026-12-13) --
# 0 of 82 appear; its only R-prefix rows are R1630, R6871 and R707A,
# already recorded by Batch 4.  No light grammar was assigned on
# name/catalogue similarity and no radio/protocol was inferred from a
# product name.  Nothing here is hardware-proven.
#
# Two leads stay leads, not wiring (see tests/test_omitted_triage_v068.py
# and worker-d-REPORT.md):
# * R16D0 -- Brady-Woods/govee-ble-local 1.8.0 (MIT) PyPI docs place it
#   on a pact-gated BK-firmware row grouped with H6076/H8076, admitted
#   by default at pact (2,1) only; the row's support tier and grammar
#   were not retrieved (spec/devices.yaml itself was not fetchable in
#   this session), so no alias to this tree's H6076 profile is
#   registered.
# * H1162 family -- the same 1.8.0 docs confirm rows exist for "the
#   H1162 family" among the rows whose held link the library does not
#   follow.  H1162 itself is a Music Sync Box (Govee's product page:
#   Bluetooth group control of up to 7 other Govee lights, 22 music
#   modes, battery-powered) -- a controller accessory, not a light, so
#   there is no light grammar to wire for it.  H1161/H1163/H1167/H1168
#   have no such lead and stay asset-only blocked.
# No Matter-only verdict was evidenced for any of the 82 (the Matter
# models named on the Govee Matter page read 2026-12-13 -- B5083,
# H6006, H6076/H6076A, H61F5, H60A1, H705E -- do not overlap this set).
# Batch 5 update 2026-12-13: the uncle investigation against
# govee-ble-local 1.10.0 found exact generated rows for 33 of
# the 82 (32 app-traced + R1741 modelled).  30 are wired here
# (29 app-traced + R1741 modelled, labelled modelled); R16D0 is
# left to its owning batch and H613G/H6192 stay blocked on the
# secret-key session the light coordinator does not have.  The
# 49 unmatched remain visible/blocked exactly.  Still-blocked
# visible set is therefore 51 = 49 unmatched + H613G/H6192 exact-unwired
# (R16D0 wired by its owning batch 1).
# Registry: omitted_investigation.py.
WORKERD_OMITTED_STILL_BLOCKED: frozenset[str] = frozenset({
    "H1141", "H1161", "H1370", "H3270", "H3810", "H5001", "H5010",
    "H5020", "H5186", "H6101", "H6103", "H611B", "H611Z", "H6123",
    "H613G", "H6149", "H6164", "H6192", "H6197", "H61A4", "H6250",
    "H6611", "H6660", "H6820", "H7005", "H7006", "H7007", "H7008",
    "H7014", "H7085", "H70C6", "H70C8", "H7100", "H717C", "H7180",
    "H7184", "H7205", "H7212", "H7214", "H7316", "H8102", "H8120",
    "H8121", "H8122", "H8131", "H8150", "R1250", "R1310",
    "R1810", "R3A51", "R60B3",
})
# Leads recorded, not wired: SKU -> what is known and what is missing.
WORKERD_OMITTED_LEADS: dict[str, str] = {
    # R16D0 wired in investigation batch 1 (r16d0_protocol.py).
    "H613G": "Exact app-traced row (goods2, stringlightv2) but "
    "secret_key_pairing encryption; light coordinator has no "
    "secret-key B1/B2 session. Missing: that session evidence.",
    "H6192": "Exact app-traced row (goods143, stringlightv2) "
    "but secret_key_pairing encryption; light coordinator has "
    "no secret-key B1/B2 session. Missing: that session evidence.",
    "R1250": "Unmatched in 1.10.0 omitted set; overlaps the "
    "richer/H1250 batch and is left to it.",
    "H1162": "Power-only appliance wired batch 5; Music Sync Box "
    "controller functions remain unimplemented -- see blocked_routes "
    "H1162 record. No light profile.",
}

# ── Worker C (2026-12-13): resolved routes for blocked SKUs ─────────────
# Route taxonomy for queue SKUs whose transport is now pinned by an
# exact community/manual source, but which gain NO capability here:
# a resolved route is not a wired capability.  No SKU below gets a
# profile, an entity, or a transport in this tree, and no alias is
# registered on any of these rows.  Each entry is ``(route, provenance)``:
#
#   "aws_iot_ptreal_pull" -- the device answers read requests over the
#       account AWS IoT ptReal channel only; it never volunteers a
#       reading, so there is no local BLE advertisement route.  This
#       tree has no AWS IoT account transport (ptReal here is
#       LAN-only), so implementation stays blocked on that transport
#       plus the upstream read-packet builders.
#   "ble_advertisement" -- readings are decoded from the device's
#       Bluetooth signal (passive); the exact byte layout is still to
#       be retrieved, so no parser is wired.
#   "matter_only" -- the only local route is Matter (HA's Matter
#       integration, not this one); no LAN API and no BLE control
#       protocol exist for the SKU.
#   "aws_only" -- cloud-only device; no local route exists at all.
#   "ble_bk_pact_lead" -- a BLE row exists upstream but its grammar
#       is still unread, so this is a lead, not a route: no alias.
#
# Evidence (all read 2026-12-13; full per-SKU detail in
# worker-c-REPORT.md):
#   H5192/H5194: lasswellt/govee-homeassistant v2026.9.2 release +
#       commit 4730b8f (issues #174/#185/#197, real hardware).
#   H5610: homebridge-plugins/homebridge-govee issue #1425, beta
#       11.41.1-beta.17.
#   H601F: H601F manual "Matter Guide"; Hubitat Govee Integration V2;
#       Galorhallen/govee-local-api issue #182 (open request).
#   H5081: H5081 manual (Wi-Fi-only specs); homebridge-govee wiki
#       Supported Devices 2026-11-01.
#   R16D0: Brady-Woods/govee-ble-local 1.8.0 PyPI README (pact-gated
#       BK-firmware row with H6076/H8076, admitted at pact (2,1)).
#       The row's grammar/support tier is still unread (see report),
#       so R16D0 stays unaliased.
#   H1162 is deliberately NOT listed: no H1162 string appears in the
#       PyPI 1.8.0 README text, so the batch-4 "Brady-Woods H1162
#       family row" lead is unverified, not a route.
WORKER_C_RESOLVED_ROUTES_20261213: dict[str, tuple[str, str]] = {
    "H5192": (
        "aws_iot_ptreal_pull",
        "lasswellt v2026.9.2 #174/#185, docs/govee-protocol-reference.md §6.8; 2 probes",
    ),
    "H5194": (
        "aws_iot_ptreal_pull",
        "lasswellt 4730b8f, issue #197; same transport/registers/checksum as H5192; 4 probes",
    ),
    "H5610": (
        "ble_advertisement",
        "homebridge-govee #1425, 11.41.1-beta.17 + APK BcDeviceInfoParseUtil "
        "H5610 parser; exact layout wired in investigation batch 1 "
        "(h5610_protocol.py), advertisement-only, not hardware-verified",
    ),
    "H601F": (
        "matter_only",
        "H601F manual Matter Guide; Hubitat: no LAN API, just Matter; govee-local-api #182 open",
    ),
    "H5081": (
        "aws_only",
        "H5081 manual Wi-Fi-only; homebridge wiki LAN red / AWS green / BLE red",
    ),
    "R16D0": (
        "ble_bk_pact_lead",
        "Brady-Woods govee-ble-local 1.8.0 exact generated row (goods 69, "
        "straightfloorlamp, app_traced) wired in investigation batch 1 "
        "at pact (2,1) only; no H6076 alias, scenes gated (no catalogue)",
    ),
}
CONF_TYPE_BLE = "BLE"
CONF_TYPE_LAN = "LAN"
CONF_TRANSPORT = "transport"
CONF_API_KEY = "api_key"
CONF_CLOUD_FALLBACK = "cloud_fallback"  # legacy toggle, pre-0.6.5 entries only
# New-semantics marker (0.6.5 two-mode policy): written by new cloud
# setup and by an explicit save of the cloud options form.  Automatic
# then includes cloud backup when credentials are configured, with no
# second fallback toggle.  Entries WITHOUT this marker keep their old
# cloud_fallback value exactly (conservative migration: an old
# Automatic + fallback-off entry is never silently broadened).
CONF_AUTOMATIC_CLOUD_BACKUP = "automatic_cloud_backup"
# Connection preference (see routing.py / docs/ROUTING.md). Stored in
# entry options; entries created before it existed have no value and
# default to "automatic" (migration: behaviour and entity/device
# unique IDs are unchanged).
CONF_CONNECTION_PREFERENCE = "connection_preference"
CONNECTION_PREFERENCE_AUTOMATIC = "automatic"
CONNECTION_PREFERENCE_LOCAL_ONLY = "local_only"
CONNECTION_PREFERENCE_CLOUD_ONLY = "cloud_only"
CONNECTION_PREFERENCES = (
    CONNECTION_PREFERENCE_AUTOMATIC,
    CONNECTION_PREFERENCE_LOCAL_ONLY,
    CONNECTION_PREFERENCE_CLOUD_ONLY,
)
# Set on a plug entry created while the same device is already in HA via
# Matter: basic on/off stays with Matter, this entry adds only working
# Govee extras (e.g. H5086 electric reading), so no duplicate basic
# switch entity is created. See plug_protocol.matter_routing_decision.
CONF_SUPPRESS_BASIC_SWITCH = "suppress_basic_switch"
TRANSPORT_CLOUD = "cloud"
CLOUD_UNIQUE_ID = "govee_cloud"
CONF_FADE = "fade"
CONF_FADE_ON = "fade_on"
CONF_FADE_OFF = "fade_off"
DEFAULT_FADE: float = 0.0
CONF_MODEL = "model"
CONF_H6102_APP_FIRMWARE = "h6102_app_firmware"
CONF_H6102_APP_HARDWARE = "h6102_app_hardware"
CONF_H6102_PACT = "h6102_pact"
CONF_EFFECT_CATEGORIES = "effect_categories"
CONF_EFFECT_FAMILIES = "effect_families"
CONF_PREFIX_EFFECT_NAMES = "prefix_effect_names"
CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS = "always_include_custom_effects"
CONF_REGISTER_EFFECT_STUDIO = "register_effect_studio"
CONF_SHOW_EXPERIMENTAL_FEEDBACK = "show_experimental_feedback"
CONF_CONNECTION_MODE = "connection_mode"
CONNECTION_MODE_RELEASE = "release"
CONNECTION_MODE_HOLD = "hold"
EFFECT_FAMILY_SCENES = "scenes"
EFFECT_FAMILY_MUSIC = "music"
EFFECT_FAMILY_VIDEO = "video"
EFFECT_CATEGORY_SCENES = "scenes"
EFFECT_CATEGORY_VIDEO = "video"
EFFECT_CATEGORY_EFFECTS = "effects"
EFFECT_CATEGORY_MULTI_LAYERED = "multi_layered"
EFFECT_CATEGORY_REACTIVE = "reactive"
EFFECT_CATEGORY_ADVANCED = "advanced"
EFFECT_CATEGORIES = (
    EFFECT_CATEGORY_VIDEO,
    EFFECT_CATEGORY_SCENES,
    EFFECT_CATEGORY_EFFECTS,
    EFFECT_CATEGORY_MULTI_LAYERED,
    EFFECT_CATEGORY_REACTIVE,
    EFFECT_CATEGORY_ADVANCED,
)
EFFECT_CATEGORY_CONTENT_KINDS = {
    EFFECT_CATEGORY_SCENES: frozenset({"scene_builtin", "scene_palette", "scene_layered"}),
    EFFECT_CATEGORY_VIDEO: frozenset({"video_profile"}),
    EFFECT_CATEGORY_EFFECTS: frozenset({"h617a_painted", "h617a_single", "h6179_single_diy", "palette_diy"}),
    EFFECT_CATEGORY_MULTI_LAYERED: frozenset({"h617a_multi", "h6179_mixed_diy"}),
    EFFECT_CATEGORY_REACTIVE: frozenset({"music_profile"}),
    EFFECT_CATEGORY_ADVANCED: frozenset({"advanced", "workshop"}),
}
_BLE_MODEL_PATTERN = re.compile(
    r"(?:(?:ihoment|Govee|Minger|GBK|GVH)_([HRB][0-9A-Z]{4})(?:_|$)|^GVH?([0-9A-Z]{4})(?:_[0-9A-Z]+|[0-9A-Z]{4}|$)$|^([HRB][0-9A-Z]{4})_[0-9A-Z]+$)",
    re.IGNORECASE,
)


class SupportQuality(StrEnum):
    EXPERIMENTAL = "experimental"
    SUPPORTED = "supported"
    # Basic control inherited from a catalogue table (portable/Homebridge
    # legacy-generic list), not per-model wire proof.  Never present
    # these as "supported" without that qualifier.
    CATALOGUE_DERIVED = "catalogue-derived"
    # Profile inherited from a sibling/source row (e.g. H617A -> H617F,
    # goodsType-90 strip family -> H5161) without an exact-SKU
    # serializer trace in the 7.6.21 reference.
    SOURCE_DERIVED = "source-derived"


# N5 qualification (2026-12-13 review): the H6181-family routes for
# these four SKUs come from teh-hippo's SPECULATIVE .ksy grammars
# (h6181_protocol.py), not exact-SKU APK serializer traces and not
# hardware proof.  They stay EXPERIMENTAL everywhere they surface
# (config flow, diagnostics, coverage counts/docs); the repo's own
# H6181 SKU profile is a different, Mezzle-verified H600A dialect and
# must not be overwritten by this speculative sibling grammar.
SPECULATIVE_H6181_FAMILY_SKUS: frozenset[str] = frozenset(
    {"H6138", "H6139", "H6159", "H6182"}
)
H6181_FAMILY_QUALIFICATION = (
    "experimental: speculative teh-hippo H6181-family .ksy grammar "
    "(not exact-SKU APK proof, not hardware-verified); revision/"
    "readback route, raw brightness register range, 83-scene "
    "catalogue and selector-only music are unqualified; A3 "
    "effect/music companion uploads are not wired"
)
# Only the scene_type-0 selector scenes in each 83-entry catalogue
# can be activated without the unwired A3 companion upload; the
# other 74 entries carry param bodies and stay gated off.
H6181_SELECTOR_SCENE_CODES: frozenset[int] = frozenset(
    {0, 1, 4, 5, 7, 8, 9, 10, 16}
)

# Batch-1 grammar-port qualification (2026-12-13): H1771/H1AB2/H705A/
# H607C routes come from teh-hippo's SPECULATIVE .ksy grammars
# (speculative_grammar_protocol.py), not exact-SKU APK serializer
# traces and not hardware proof (H613E only).  They stay EXPERIMENTAL
# everywhere they surface; effect/music companion uploads, native
# settings and installation writes are refused, not wired.
SPECULATIVE_GRAMMAR_PORT_SKUS: frozenset[str] = frozenset(
    {"H1771", "H1AB2", "H705A", "H607C"}
)
SPECULATIVE_GRAMMAR_PORT_QUALIFICATION = (
    "experimental: speculative teh-hippo .ksy grammar port "
    "(not exact-SKU APK proof, not hardware-verified); ordinary "
    "power/brightness/static/scene-selector/DIY-selector/status, "
    "plus gradual/power-on verified settings only where the SKU "
    "grammar names an AA readback domain (gradual H1AB2/H705A/"
    "H607C, power-on H1AB2/H607C); zone/configured/refresh are "
    "pure gate-admitted writes with no readback claim; batch 3 "
    "(uncle investigation 2026-12-13) wires the APK-traced A3 "
    "effect upload caller per SKU (richer_light_upload_protocol; "
    "H1771/H1AB2 command 0x58, H705A Share0x00 explicit "
    "configured-version branch (modern A3 command 0x04, V0Old "
    "legacy A1 command 0x02), H607C graffiti command "
    "0x03) and H1771/H1AB2 evidenced music selectors only -- "
    "music companion upload, param-scene companion bodies, "
    "DreamView and installation writes remain refused, and no "
    "route here is hardware-verified"
)
# Only scene_type-0 selector scenes in each shipped catalogue can be
# activated without the unwired A3 companion upload; param scenes
# (types 2/5/6) stay gated off by scene_codes.
SPECULATIVE_SELECTOR_SCENE_CODES: dict[str, frozenset[int]] = {
    "H1771": frozenset({22, 99}),
    "H1AB2": frozenset({0, 1, 3, 4, 7, 15, 22}),
    "H705A": frozenset({3, 22, 36, 76}),
    "H607C": frozenset({2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 21, 22, 23}),
}


class ReadDomain(StrEnum):
    POWER = "power"
    BRIGHTNESS = "brightness"
    COLOUR_MODE = "colour_mode"
    MODE = "mode"
    FIRMWARE = "firmware"
    HARDWARE = "hardware"
    SUBORDINATE_20 = "subordinate_20"
    SUBORDINATE_21 = "subordinate_21"
    DISPLAY_SETTING = "display_setting"
    RELATIVE_BRIGHTNESS = "relative_brightness"
    SEGMENTS = "segments"
    CONFIGURED_STRINGS = "configured_strings"
    PHYSICAL_IC_COUNT = "physical_ic_count"
    INSTALLATION_DIRECTION = "installation_direction"
    CAMERA_HEALTH = "camera_health"
    LOW_BLUE_LIGHT = "low_blue_light"
    OTHER = "other"


_IDENTITY_READ_DOMAINS = frozenset(
    {
        ReadDomain.FIRMWARE,
        ReadDomain.HARDWARE,
        ReadDomain.SUBORDINATE_20,
        ReadDomain.SUBORDINATE_21,
        ReadDomain.PHYSICAL_IC_COUNT,
    }
)


@dataclass(frozen=True)
class VideoFirmwareCondition:
    control: str
    identity_field: str
    minimum: str

    def __post_init__(self) -> None:
        if self.control not in {
            "capture_region",
            "saturation",
            "sound_effects",
            "white_balance",
            "relative_brightness",
            "blank_screen",
            "black_border",
        }:
            raise ValueError("unknown video firmware control")
        if self.identity_field not in {"fw_version", "hw_version", "subordinate_20_version", "subordinate_21_version"}:
            raise ValueError("unknown firmware identity field")
        if re.fullmatch(r"[0-9]{1,3}\.[0-9]{2}\.[0-9]{2}", self.minimum) is None:
            raise ValueError("firmware minimum must use major.xx.xx notation")


@dataclass(frozen=True)
class ModelProfile:
    name: str
    support_quality: SupportQuality = SupportQuality.EXPERIMENTAL
    confirmation_issue: int | None = None
    command_grammar: str | None = None
    command_ack_grammar: str | None = None
    # None retains the grammar's shipped operations; a set restricts physical writes.
    command_operations: frozenset[str] | None = None
    status_grammar: str | None = None
    bulk_status_grammar: str | None = None
    setting_grammar: str | None = None
    outbound_transform: Callable[[bytes], bytes] | None = None
    # A small number of legacy devices require GATT write acknowledgement for
    # static control; this is independent of protocol command acknowledgements.
    write_with_response: bool = False
    # None uses the shared write characteristic. H615B uses the documented
    # alternate control characteristic while retaining the same frame grammar.
    write_characteristic_uuid: str | None = None
    encryption_required_version: int = 0
    # Some legacy control services reject their first write until descriptors
    # have settled after connection. Zero keeps the standard immediate path.
    connection_settle_seconds: float = 0.0
    # H613E requires the app's full control-service CCCD setup before writing.
    subscribe_all_control_notifications: bool = False
    # Device register range for the brightness byte; None means the wire carries percent.
    brightness_wire_range: tuple[int, int] | None = None
    # AA05 selector byte the device accepts for the active-mode query.
    colour_mode_query_selector: int = 0
    # Effect semantics require evidence independent of basic command compatibility.
    effect_grammar: str | None = None
    # None permits the exact-SKU workflow ceiling; a set narrows it for this device.
    effect_workflows: frozenset[str] | None = None
    video_grammar: str | None = None
    dreamview_grammar: str | None = None
    dreamview_operations: frozenset[str] = frozenset()
    dreamview_reads: frozenset[str] = frozenset()
    dreamview_max_sub_devices: int = 0
    dreamview_requires_group_ack: bool = False
    video_firmware_conditions: tuple[VideoFirmwareCondition, ...] = ()
    profile_identity_fields: frozenset[str] = frozenset()
    profile_pact_dependent: bool = False
    # Exact-product revision policy, independent of compatible wire grammars.
    video_revision_policy: str | None = None
    read_domains: frozenset[ReadDomain] = frozenset()
    setup_required_read_domains: frozenset[ReadDomain] = frozenset()
    supports_rgb: bool = False
    supports_installation_direction: bool = False
    supports_color_temperature: bool = False
    # H60B0 native ripple/CT/music frames (community ports,
    # docs/SOURCE-INVENTORY.md): exact frame shapes the generated
    # grammar cannot parse, allowed only on this profile.
    supports_h60b0_native_frames: bool = False
    # H1232/H1252 ceiling zone frames (lasswellt issue #223,
    # community_ports_protocol section 6): 17-segment masked
    # colour/brightness; Kelvin + main/ring zone switches are
    # H1252-evidenced only (second flag).
    supports_ceiling_zone_frames: bool = False
    supports_ceiling_zone_switches: bool = False
    supports_low_blue_light: bool = False
    min_color_temp_kelvin: int = 2000
    max_color_temp_kelvin: int = 9000
    readback_min_color_temp_kelvin: int | None = None
    kelvin_direct_rgb: tuple[int, int, int] = (0, 0, 0)
    kelvin_companion_uses_table: bool = False
    color_temp_step_kelvin: int = 1
    # Legacy-0D native-white field carries an arbitrary integer Kelvin
    # (1 K step) with a curve-derived companion RGB, instead of the
    # whole-bulb grammar's 100 K table grid.  H613E only; the profile
    # must carry the outbound transform that applies the companion.
    legacy_0d_arbitrary_kelvin: bool = False
    # Arbitrary integer Kelvin with a ZERO companion RGB off the 100 K
    # table (APK Bytes.A: companion only on table hit). H601C only;
    # distinct from legacy_0d_arbitrary_kelvin's curve companion.
    arbitrary_kelvin_zero_companion: bool = False
    supports_custom_effects: bool = False
    supports_scenes: bool = False
    supports_video_mode: bool = False
    video_modes: tuple[str, ...] = ()
    default_video_parameters: tuple[tuple[str, int | str], ...] = ()
    supports_video_capture_region: bool = False
    supports_video_saturation: bool = False
    video_saturation_min: int = 0
    supports_video_sound_effects: bool = False
    supports_advanced_effects: bool = False
    supports_multi_layered_effects: bool = False
    supports_white_balance: bool = False
    supports_white_balance_readback: bool = False
    video_white_balance_default: int = 17
    video_white_balance_representation: str = "position"
    video_white_balance_min: int = 1
    video_white_balance_max: int = 20
    video_white_balance_calibration: tuple[tuple[int, ...], ...] = ()
    video_brightness_zones: tuple[str, ...] = ()
    supports_relative_brightness: bool = False
    supports_blank_screen: bool = False
    supports_black_border: bool = False
    # Selects the music codebook and selector writer when they differ from command_grammar.
    music_grammar: str | None = None
    music_modes: tuple[str, ...] = ()
    readback_music_modes: tuple[str, ...] = ()
    music_variants: tuple[MusicVariant, ...] = ()
    music_upload_before_selector: bool = False
    music_requires_upload_ack: bool = False
    music_retry_after_upload: bool = True
    music_params_require_activation: bool = False
    # Physical IC count is independent of logical segment_count. None means unknown.
    physical_ic_count: int | None = None
    ic_per_segment: int | None = None
    music_sensitivity_min: int = 0
    music_sensitivity_max: int = 99
    # Device-resident music effect slugs (device_music_protocol
    # registry) whose concrete APK class names this SKU.  Upload
    # only: no selector/sensitivity/readback is claimed.
    device_music_effects: tuple[str, ...] = ()
    supports_music_color: bool = False
    supports_white_brightness: bool = False
    static_readback_echoes_color: bool = False
    static_readback_kelvin: bool = False
    static_readback_nonzero_kelvin: bool = False
    static_readback_zero_kelvin_is_rgb: bool = False
    static_readback_gradual: bool = False
    whole_device_mask: int = 0
    segment_count: int = 0
    segment_group_size: int = 0
    segment_colour_mode_ambiguous: bool = False
    configured_string_counts: tuple[int, ...] = ()
    bulbs_per_string: int = 0
    # Grammar-port geometry (batch 1): capacity/divisor describe the
    # largest installation the speculative grammar names; the live
    # segment_count may start smaller and grow only from an observed
    # physical-IC read.  native_zones is (name, segments, ICs) data
    # only -- declaring it does not wire zone-enable writes.
    physical_ic_capacity: int | None = None
    segment_count_capacity: int | None = None
    segment_count_ic_divisor: int | None = None
    configured_string_ic_count: int = 0
    supports_ic_refresh: bool = False
    native_zones: tuple[tuple[str, int, int], ...] = ()
    supports_segment_writes: bool = False
    supports_segment_brightness: bool = False
    # Exact uneven segment-brightness groups where the evidenced row
    # names them (R2A80/R2A81: 3/4/3/4 over 14 segments).  Empty
    # means no exact grouping is evidenced; segment_group_size then
    # remains the read-page approximation only and no grouping
    # semantics are invented from it.
    segment_brightness_groups: tuple[tuple[int, ...], ...] = ()
    supports_segment_color_temperature: bool = False
    segment_kelvin_renders_device_rgb: bool = False
    connection_idle_timeout: float | None = None
    scene_catalogue_sku: str | None = None
    legacy_scene_catalogue_sku: str | None = None
    selector_only_scene_bits: int | None = None
    scene_codes: frozenset[int] | None = None
    local_scenes: tuple[tuple[int, str], ...] = ()
    advanced_scene_carrier: tuple[int, int] | None = None
    advanced_diy_selector: int | None = None
    # When set, Type04 custom effects upload as A1 command-02 frames led by this selector and activate with it.
    a1_diy_selector: int | None = None
    diy_upload_transport: str | None = None
    diy_requires_upload_ack: bool = False
    effect_retry_after_upload: bool = True
    packet_write_delay: float = 0.0
    boolean_controls: frozenset[str] = frozenset()
    # Pure speculative setting writes with an exact layout but no
    # evidenced AA readback (zone/configured/refresh): the packet
    # gate admits only these names, and no verified entity is
    # created from them.
    speculative_setting_writes: frozenset[str] = frozenset()
    restarting_boolean_controls: frozenset[str] = frozenset()
    supports_power_on_behaviour: bool = False
    default_effect_families_override: frozenset[str] | None = None
    effect_readback: str = "none"
    # Explicit qualification/provenance for experimental or otherwise
    # unproven routes, surfaced in diagnostics and docs.  None means
    # no extra qualification beyond support_quality.
    support_qualification: str | None = None

    def __post_init__(self) -> None:
        if self.diy_upload_transport not in {None, "a1_02", "a3"}:
            raise ValueError("unknown DIY upload transport")
        if not self.restarting_boolean_controls <= self.boolean_controls:
            raise ValueError("restarting settings must be declared boolean controls")
        if type(self.color_temp_step_kelvin) is not int or self.color_temp_step_kelvin < 1:
            raise ValueError("Kelvin step must be a positive integer")
        if self.legacy_0d_arbitrary_kelvin and (
            self.color_temp_step_kelvin != 1 or self.outbound_transform is None
        ):
            raise ValueError(
                "arbitrary-Kelvin legacy-0D profiles need a 1 K step and "
                "the outbound transform that applies the companion RGB"
            )
        if len(self.kelvin_direct_rgb) != 3 or any(
            type(channel) is not int or not 0 <= channel <= 255 for channel in self.kelvin_direct_rgb
        ):
            raise ValueError("Kelvin direct RGB must contain three byte values")
        if not self.boolean_controls <= {
            "gradual",
            "limit",
            "power_off_memory",
            "panel_enabled",
            "ring_enabled",
            "left_bar_enabled",
            "right_bar_enabled",
            "light_switch",
        }:
            raise ValueError("unknown boolean device setting")
        if self.device_music_effects and (
            len(set(self.device_music_effects)) != len(self.device_music_effects)
            or any(not slug for slug in self.device_music_effects)
            or self.command_grammar is None
            or self.command_operations is None
            or "music" not in self.command_operations
        ):
            raise ValueError("device music effects require unique slugs and a music operation")
        if self.configured_string_counts and (
            self.bulbs_per_string <= 0
            or any(type(count) is not int or count <= 0 for count in self.configured_string_counts)
            or self.command_grammar is None
            or self.status_grammar is None
        ):
            raise ValueError("configured strings require positive product counts and command/status grammars")
        if self.boolean_controls and (self.command_grammar is None or self.status_grammar is None):
            raise ValueError("boolean settings require command and status grammars")
        if not self.speculative_setting_writes <= {
            "zone_enable", "configured_strings", "refresh_ic",
        }:
            raise ValueError("unknown speculative setting write")
        if self.advanced_diy_selector is not None and (
            type(self.advanced_diy_selector) is not int or not 0 <= self.advanced_diy_selector <= 65535
        ):
            raise ValueError("Advanced DIY selector must be an unsigned 16-bit value")
        if self.a1_diy_selector is not None and (
            type(self.a1_diy_selector) is not int or not 0 <= self.a1_diy_selector <= 255
        ):
            raise ValueError("A1 DIY selector must be an unsigned byte")
        if (
            isinstance(self.packet_write_delay, bool)
            or not isinstance(self.packet_write_delay, int | float)
            or self.packet_write_delay < 0
        ):
            raise ValueError("packet write delay must be non-negative")
        if (
            isinstance(self.connection_settle_seconds, bool)
            or not isinstance(self.connection_settle_seconds, int | float)
            or self.connection_settle_seconds < 0
        ):
            raise ValueError("connection settle delay must be non-negative")
        if type(self.dreamview_max_sub_devices) is not int or not 0 <= self.dreamview_max_sub_devices <= 255:
            raise ValueError("DreamView member capacity must be from 0 to 255")
        if self.physical_ic_count is not None and (
            type(self.physical_ic_count) is not int or self.physical_ic_count <= 0
        ):
            raise ValueError("physical IC count must be a positive integer or unknown")
        for _capacity in (self.physical_ic_capacity, self.segment_count_capacity,
                          self.segment_count_ic_divisor):
            if _capacity is not None and (type(_capacity) is not int or _capacity <= 0):
                raise ValueError("grammar-port capacities must be positive integers")
        if (self.segment_count_capacity is not None
                and self.segment_count > self.segment_count_capacity):
            raise ValueError("segment count exceeds declared segment capacity")
        if (self.physical_ic_capacity is not None and self.physical_ic_count is not None
                and self.physical_ic_count > self.physical_ic_capacity):
            raise ValueError("physical IC count exceeds declared IC capacity")
        if type(self.configured_string_ic_count) is not int or self.configured_string_ic_count < 0:
            raise ValueError("configured-string IC count must be a non-negative integer")
        if self.native_zones:
            if any(len(zone) != 3 or not zone[0]
                   or type(zone[1]) is not int or zone[1] <= 0
                   or type(zone[2]) is not int or zone[2] <= 0
                   for zone in self.native_zones):
                raise ValueError("native zones must be (name, segments, ICs) rows")
            if sum(zone[1] for zone in self.native_zones) != self.segment_count:
                raise ValueError("native zone segments must sum to segment_count")
        if self.segment_brightness_groups:
            flat = [seg for group in self.segment_brightness_groups
                    for seg in group]
            if (not self.supports_segment_brightness
                    or flat != list(range(self.segment_count))
                    or any(not group
                           for group in self.segment_brightness_groups)):
                raise ValueError(
                    "segment brightness groups must partition "
                    "0..segment_count-1 in order")
        if self.video_revision_policy not in (None, "H6199"):
            raise ValueError("unknown video revision policy")
        if type(self.video_saturation_min) is not int or not 0 <= self.video_saturation_min <= 100:
            raise ValueError("video saturation minimum must be from 0 to 100")
        if not self.setup_required_read_domains <= self.read_domains:
            raise ValueError("setup-required read domains must also be readable")
        if len({condition.control for condition in self.video_firmware_conditions}) != len(
            self.video_firmware_conditions
        ):
            raise ValueError("only one firmware condition per video control is supported")
        if self.read_domains and self.status_grammar is None:
            raise ValueError("read domains require a status grammar")
        if (
            self.read_domains
            & {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SEGMENTS,
                ReadDomain.CONFIGURED_STRINGS,
                ReadDomain.PHYSICAL_IC_COUNT,
                ReadDomain.INSTALLATION_DIRECTION,
                ReadDomain.CAMERA_HEALTH,
            }
            and self.command_grammar is None
        ):
            raise ValueError("basic read domains require a command grammar")
        if self.video_modes and self.video_grammar is None:
            raise ValueError("video modes require a grammar")
        if self.supports_video_mode and not self.video_modes:
            raise ValueError("video support requires explicit modes")
        if (
            self.supports_video_capture_region
            or self.supports_video_saturation
            or self.supports_video_sound_effects
            or self.supports_white_balance
            or self.supports_relative_brightness
            or self.supports_blank_screen
            or self.supports_black_border
        ) and not self.supports_video_mode:
            raise ValueError("video settings require video-mode support")
        if self.supports_white_balance or self.supports_white_balance_readback:
            if self.video_white_balance_representation not in {"position", "scalar"}:
                raise ValueError("unknown white-balance representation")
            if not self.video_white_balance_min <= self.video_white_balance_default <= self.video_white_balance_max:
                raise ValueError("white-balance default is outside its range")
        if self.supports_white_balance:
            if (
                len(self.video_white_balance_calibration)
                != self.video_white_balance_max - self.video_white_balance_min + 1
            ):
                raise ValueError("white-balance calibration must cover its range")
            width = 2 if self.video_white_balance_representation == "position" else 1
            if any(
                len(row) != width or any(type(value) is not int or not 0 <= value <= 255 for value in row)
                for row in self.video_white_balance_calibration
            ):
                raise ValueError("invalid white-balance calibration")
        if self.supports_relative_brightness and self.video_brightness_zones not in {
            ("left", "top", "right", "bottom"),
            ("left", "top", "right", "bottom", "strip_left", "strip_right"),
        }:
            raise ValueError("relative brightness requires an evidenced ordered topology")
        if self.selector_only_scene_bits is not None and not 1 <= self.selector_only_scene_bits <= 16:
            raise ValueError("selector-only scene width must be from 1 to 16 bits")
        if self.brightness_wire_range is not None:
            low, high = self.brightness_wire_range
            if not 1 <= low < high <= 255:
                raise ValueError("brightness register range must satisfy 1 <= minimum < maximum <= 255")
            if self.outbound_transform is None:
                raise ValueError("a brightness register range requires the outbound transform that encodes it")

    def can_read(self, domain: ReadDomain) -> bool:
        return domain in self.read_domains

    def validate_video_saturation(self, value: int) -> None:
        if type(value) is not int or not self.video_saturation_min <= value <= 100:
            raise ValueError(f"video saturation must be from {self.video_saturation_min} to 100")

    @property
    def requires_notifications(self) -> bool:
        return bool(
            self.read_domains
            or self.dreamview_reads
            or self.boolean_controls
            or self.subscribe_all_control_notifications
        )

    @property
    def state_readable(self) -> bool:
        return bool(self.read_domains - _IDENTITY_READ_DOMAINS)

    @property
    def supports_color_mode_readback(self) -> bool:
        return self.can_read(ReadDomain.COLOUR_MODE) or self.can_read(ReadDomain.MODE)

    @property
    def supports_segments(self) -> bool:
        return self.segment_count > 0 and self.supports_segment_writes

    @property
    def segment_group_count(self) -> int:
        if not self.supports_segments or self.segment_group_size <= 0:
            return 0
        return (self.segment_count + self.segment_group_size - 1) // self.segment_group_size

    @property
    def supports_music_mode(self) -> bool:
        return bool(self.music_modes)


MUSIC_MODE_SLUGS: dict[str, int] = {
    "energetic": 0x05,
    "rhythm": 0x03,
    "spectrum": 0x04,
    "rolling": 0x06,
    "separation": 0x32,
    "hopping": 0x33,
    "piano_keys": 0x34,
    "fountain": 0x35,
    "day_and_night": 0x37,
    "bloom": 0x30,
    "shiny": 0x31,
    "flowing_light": 0x53,
    "painting": 0x55,
    "windmill": 0x78,
    "splash": 0x84,
    "spring": 0x85,
    "beat": 0xA9,
}

_H6199_MUSIC_MODES = ("energetic", "rhythm", "spectrum", "rolling")


_H617A_PROFILE = ModelProfile(
    "H617A LED Strip",
    support_quality=SupportQuality.SUPPORTED,
    confirmation_issue=443,
    command_grammar="H617A",
    status_grammar="H617A",
    effect_grammar="H617A",
    read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
            ReadDomain.FIRMWARE,
            ReadDomain.HARDWARE,
            ReadDomain.SEGMENTS,
        }
    ),
    setup_required_read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
        }
    ),
    supports_rgb=True,
    supports_color_temperature=True,
    supports_custom_effects=True,
    supports_scenes=True,
    music_modes=(
        "energetic",
        "rhythm",
        "spectrum",
        "rolling",
        "separation",
        "hopping",
        "piano_keys",
        "fountain",
        "day_and_night",
        "bloom",
        "shiny",
    ),
    music_variants=H617A_MUSIC_VARIANTS,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    supports_music_color=True,
    supports_advanced_effects=True,
    supports_multi_layered_effects=True,
    whole_device_mask=0x7FFF,
    # H617A and H617E expose fifteen segments through five explicit aa a5 query groups of three.
    # Segment writes ACK normally but do not publish updated groups without those queries.
    segment_count=15,
    segment_group_size=3,
    supports_segment_writes=True,
    # Preserve the existing qualified segment operations independently of RGB writes.
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    scene_catalogue_sku="H617A",
    advanced_scene_carrier=(1013, 11836),
    effect_readback="diy_code_only",
    # supports_white_brightness stays false because static subcommand 0x02 is segment-relative
    # brightness, not the level of a white colour-temperature mode. It compounds with master
    # brightness and is exposed through set_segment_brightness, including all-segment writes;
    # the aa a5 groups provide its per-segment readback.
)


_H6076_ALL_MUSIC_MODES = (
    "energetic",
    "rhythm",
    "bounce",
    "hopping",
    "beat",
    "spray",
    "skittles",
    "torch",
    "candy_crush",
    "fusion",
    "shiny",
    "separation",
)

# Baseline H6076 controls.  Companion music modes need software 1.02.00+, added by _h6076_profile.
_H6076_PROFILE = ModelProfile(
    "H6076 Lyra Floor Lamp",
    support_quality=SupportQuality.SUPPORTED,
    command_grammar="H617A",
    status_grammar="H6076",
    effect_grammar="H617A",
    read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
            ReadDomain.FIRMWARE,
            ReadDomain.HARDWARE,
            ReadDomain.SEGMENTS,
        }
    ),
    profile_identity_fields=frozenset({"fw_version"}),
    setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    readback_min_color_temp_kelvin=2200,
    # Issue #476: static status can omit Kelvin. Segment rendering confirms plausible
    # white, not an exact Kelvin measurement or losslessly restorable native-white intent.
    kelvin_companion_uses_table=True,
    color_temp_step_kelvin=100,
    segment_colour_mode_ambiguous=True,
    segment_kelvin_renders_device_rgb=True,
    static_readback_gradual=True,
    physical_ic_count=14,
    whole_device_mask=0x007F,
    segment_count=7,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=False,
    supports_scenes=True,
    supports_custom_effects=True,
    supports_advanced_effects=True,
    supports_multi_layered_effects=True,
    effect_readback="diy_code_only",
    advanced_diy_selector=402,
    diy_requires_upload_ack=True,
    boolean_controls=frozenset({"gradual"}),
    connection_idle_timeout=3.0,
    scene_catalogue_sku="H6076",
    music_grammar="H6076",
    music_modes=(
        "energetic",
        "rhythm",
        "bounce",
        "hopping",
        "beat",
        "spray",
    ),
    readback_music_modes=_H6076_ALL_MUSIC_MODES,
    music_variants=H6076_LEGACY_MUSIC_VARIANTS,
    supports_music_color=True,
)

_H6076_MUSIC_PROFILE = replace(
    _H6076_PROFILE,
    min_color_temp_kelvin=2200,
    readback_min_color_temp_kelvin=None,
    music_modes=_H6076_ALL_MUSIC_MODES,
    readback_music_modes=(),
    music_variants=H6076_MUSIC_VARIANTS,
    # MultipleController4Music uploads the companion before the selector and the lamp acknowledges it.
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    music_params_require_activation=True,
)

_H6072_PROFILE = ModelProfile(
    "H6072 Floor Lamp",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=486,
    command_grammar="H6072",
    command_ack_grammar="H617A",
    status_grammar="H6072",
    setting_grammar="H6072",
    effect_grammar="H617A",
    effect_workflows=frozenset(
        {
            "native_scenes",
            "native_music",
            "single",
            "multi",
            "painted",
            "edited_palette_scenes",
            "layered_scenes",
            "advanced",
        }
    ),
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "music", "effect_upload"}),
    read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
            ReadDomain.FIRMWARE,
            ReadDomain.HARDWARE,
            ReadDomain.SEGMENTS,
            ReadDomain.LOW_BLUE_LIGHT,
        }
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS}),
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    profile_pact_dependent=True,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2200,
    max_color_temp_kelvin=6500,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    color_temp_step_kelvin=100,
    static_readback_gradual=True,
    static_readback_nonzero_kelvin=True,
    segment_colour_mode_ambiguous=True,
    segment_kelvin_renders_device_rgb=True,
    whole_device_mask=0xFF,
    segment_count=8,
    segment_group_size=3,
    physical_ic_count=66,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_scenes=True,
    scene_catalogue_sku="H6072",
    supports_custom_effects=True,
    supports_multi_layered_effects=True,
    supports_advanced_effects=True,
    advanced_diy_selector=402,
    diy_requires_upload_ack=True,
    effect_readback="diy_code_only",
    music_grammar="H6072",
    music_modes=(
        "energetic",
        "rhythm",
        "bounce",
        "hopping",
        "beat",
        "spray",
        "skittles",
        "torch",
        "candy_crush",
        "fusion",
        "shiny",
        "separation",
    ),
    readback_music_modes=(
        "energetic",
        "rhythm",
        "bounce",
        "hopping",
        "beat",
        "spray",
        "skittles",
        "torch",
        "candy_crush",
        "fusion",
        "shiny",
        "separation",
    ),
    music_variants=H6072_MUSIC_VARIANTS,
    supports_music_color=True,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    music_params_require_activation=True,
    supports_low_blue_light=True,
    boolean_controls=frozenset({"gradual"}),
    connection_idle_timeout=3.0,
)

MODEL_PROFILES: dict[str, ModelProfile] = {
    # Basic command families ported from Homebridge Govee's documented BLE
    # capability map. These declare only RGB, power and brightness because
    # neither source establishes a common CT/status/effect protocol for them.
    "H6005": ModelProfile(
        "H6005 LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_legacy_0d_raw_brightness,
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    # H6008 is an APK-listed local RGB product. GoveeBleMqttServer explicitly
    # groups its 0x0d static command and 0-100 brightness encoding with H613A.
    "H6008": ModelProfile(
        "H6008 LED Light",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_legacy_0d_percent_brightness,
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    "H6052": ModelProfile(
        "H6052 LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_legacy_0d_percent_brightness,
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    # BrightnessConfig goodsType-23 lambda (APK 7.6.21 smali):
    # pact (1,1) -> 20..254 register, else percent; unknown pact
    # keeps this static percent fallback (named guess: the APK
    # else-branch, incl. its (0,0)/(-1,-1) unknown identities).
    # Legacy TV-light always-20..254 path conflict unresolved.
    "H6053": ModelProfile(
        "H6053 RGBIC LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_extended_rgb_percent_brightness,
        profile_pact_dependent=True,
        supports_rgb=True,
        whole_device_mask=0x7FFF,
        connection_idle_timeout=3.0,
    ),
    "H6058": ModelProfile(
        "H6058 LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_legacy_0d_percent_brightness,
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    # APK 7.6.21 h613839 family: SkuH613A extends SkuH6138 and
    # Sku.getBrightnessRange() is {6, 254} (BrightnessConfig v2
    # agrees); the wire byte is a raw register, not percent.
    # Effects (2026-12-14): same h613839 selector evidence as
    # H613E (SkuH613A extends SkuH6138, goodsType 39); Govee's
    # public H613A library on disk is byte-identical to H613E's
    # (82 scenes). 9 scene_type-0 selector scenes enabled; 73
    # param scenes gated off (A3 upload unproven). Readback
    # wired F3 (h613839_status), untested on hardware.
    "H613A": ModelProfile(
        "H613A LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        # F3 readback (h613839_status): AA01 switch / AA04 brightness /
        # AA05 selector-01 mode queries from BleReadManager's
        # controllers. Implemented, hardware-unverified; assumed
        # state until the first power reply lands.
        status_grammar="H613839",
        colour_mode_query_selector=1,
        read_domains=frozenset(
            {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}
        ),
        static_readback_echoes_color=True,
        effect_grammar="H613839",
        command_operations=frozenset({"power", "brightness", "static", "scene"}),
        supports_scenes=True,
        scene_catalogue_sku="H613A",
        scene_codes=frozenset({0, 1, 4, 5, 7, 8, 9, 10, 16}),
        outbound_transform=transform_brightness_register_6_254,
        brightness_wire_range=(6, 254),
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    # APK 7.6.21 h613839 family: SkuH613B extends SkuH6138 and
    # Sku.getBrightnessRange() is {6, 254} (BrightnessConfig v2
    # agrees); the wire byte is a raw register, not percent.
    # Effects (2026-12-14): same h613839 selector evidence as
    # H613E (SkuH613B extends SkuH6138, goodsType 39); Govee's
    # public H613B library on disk is byte-identical to H613E's
    # (82 scenes). 9 scene_type-0 selector scenes enabled; 73
    # param scenes gated off (A3 upload unproven). Readback
    # wired F3 (h613839_status), untested on hardware.
    "H613B": ModelProfile(
        "H613B LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        # F3 readback (h613839_status): AA01 switch / AA04 brightness /
        # AA05 selector-01 mode queries from BleReadManager's
        # controllers. Implemented, hardware-unverified; assumed
        # state until the first power reply lands.
        status_grammar="H613839",
        colour_mode_query_selector=1,
        read_domains=frozenset(
            {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}
        ),
        static_readback_echoes_color=True,
        effect_grammar="H613839",
        command_operations=frozenset({"power", "brightness", "static", "scene"}),
        supports_scenes=True,
        scene_catalogue_sku="H613B",
        scene_codes=frozenset({0, 1, 4, 5, 7, 8, 9, 10, 16}),
        outbound_transform=transform_brightness_register_6_254,
        brightness_wire_range=(6, 254),
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    # APK 7.6.21 h613839 family: SkuH613D extends SkuH6138 and
    # Sku.getBrightnessRange() is {6, 254} (BrightnessConfig v2
    # agrees); the wire byte is a raw register, not percent.
    # Effects (2026-12-14): same h613839 selector evidence as
    # H613E (SkuH613D extends SkuH6138, goodsType 39); Govee's
    # public H613D library on disk is byte-identical to H613E's
    # (82 scenes). 9 scene_type-0 selector scenes enabled; 73
    # param scenes gated off (A3 upload unproven). Readback
    # wired F3 (h613839_status), untested on hardware.
    "H613D": ModelProfile(
        "H613D LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        # F3 readback (h613839_status): AA01 switch / AA04 brightness /
        # AA05 selector-01 mode queries from BleReadManager's
        # controllers. Implemented, hardware-unverified; assumed
        # state until the first power reply lands.
        status_grammar="H613839",
        colour_mode_query_selector=1,
        read_domains=frozenset(
            {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}
        ),
        static_readback_echoes_color=True,
        effect_grammar="H613839",
        command_operations=frozenset({"power", "brightness", "static", "scene"}),
        supports_scenes=True,
        scene_catalogue_sku="H613D",
        scene_codes=frozenset({0, 1, 4, 5, 7, 8, 9, 10, 16}),
        outbound_transform=transform_brightness_register_6_254,
        brightness_wire_range=(6, 254),
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    # Community hardware-verified dialect corrections (2026-12-12 source
    # ports, docs/SOURCE-INVENTORY.md).  These models were previously in
    # the legacy-generic 0x02/raw-brightness catalogue; the sources below
    # verified on hardware that they use the 0x0D envelope with a 0-100
    # brightness byte (H7015: segmented 0x15, percent brightness).
    # H6006: Mezzle/govee-bluetooth@fe954d3 models.py (fw 1.00.38,
    # 0x02/0x0B/0x15 rejected, kelvin clamped 2700-6500).
    # H6181: Mezzle models.py (fw 2.03.11, RGBWW 0x0D, brightness 0-100).
    # H6022/H60B0: digital-homesteaders/ha-govee@05b59f3 ble_codec.py
    # (captured 2026-11-15, replayed/confirmed on hardware).
    "H6006": ModelProfile(
        "H6006 LED Bulb",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_legacy_0d_percent_brightness,
        supports_rgb=True,
        whole_device_mask=1,
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        connection_idle_timeout=3.0,
    ),
    "H6181": ModelProfile(
        "H6181 TV Backlight",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_legacy_0d_percent_brightness,
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    "H6022": ModelProfile(
        "H6022 LED Light",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_legacy_0d_percent_brightness,
        supports_rgb=True,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    "H60B0": ModelProfile(
        "H60B0 LED Light",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=transform_legacy_0d_percent_brightness,
        supports_rgb=True,
        # Native CT frame 33 05 2c 03 03 <kelvin BE16> is the
        # BOTTOM-zone frame only: APK 7.6.21
        # ControlConfig4H60B0.getBottomColorTemControlFromKelvin
        # serializes [05, 2c, 03(bottom), subtype, kelvin BE16].
        # It is therefore NOT whole-light colour temperature and
        # supports_color_temperature stays False; bottom-zone CT is
        # exposed as its own number entity.  Ripple
        # 33 05 2c 01 03 <speed> is likewise top-zone only.
        supports_color_temperature=False,
        supports_h60b0_native_frames=True,
        min_color_temp_kelvin=2000,
        max_color_temp_kelvin=9000,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    # H7015: Jaano/govee_lights PR #1 @b841969 (hardware-verified Oct
    # 2026): 15-bulb string, plain 0x02 RGB silently ignored, segmented
    # 0x15 form works, percent brightness, no encryption handshake.
    "H7015": ModelProfile(
        "H7015 String Lights",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static"}),
        supports_rgb=True,
        whole_device_mask=0x7FFF,
        segment_count=15,
        supports_segment_writes=True,
        connection_idle_timeout=3.0,
    ),
    # GoveeBleMqttServer documents H6172 and H618F together: 0x15 segment
    # static frames and a 0-100 brightness byte. The APK identifies 40 and 45
    # physical ICs respectively; this legacy protocol exposes fifteen groups.
    "H6172": ModelProfile(
        "H6172 RGBIC LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static"}),
        supports_rgb=True,
        physical_ic_count=40,
        whole_device_mask=0x7FFF,
        segment_count=15,
        supports_segment_writes=True,
        connection_idle_timeout=3.0,
    ),
    "H618F": ModelProfile(
        "H618F RGBIC LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static"}),
        supports_rgb=True,
        physical_ic_count=45,
        whole_device_mask=0x7FFF,
        segment_count=15,
        supports_segment_writes=True,
        connection_idle_timeout=3.0,
    ),
    # H619Z: Mezzle/govee-bluetooth@fe954d3 (MIT) models.py RGBIC_MODELS
    # + protocol.py: segmented 0x15 colour dialect with whole-strip mask
    # 0x7FFF, brightness 0-100, white in the same 0x15 frame (kelvin
    # 2000-9000 default), per decompiled Govee app; whole-strip colour
    # and white only, no scenes, untested on hardware there.  Hence
    # EXPERIMENTAL, no segment writes claimed (segment geometry beyond
    # the whole-strip mask is not evidenced), no status/effect grammar.
    "H619Z": ModelProfile(
        "H619Z RGBIC LED Strip",
        support_quality=SupportQuality.EXPERIMENTAL,
        command_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static"}),
        supports_rgb=True,
        supports_color_temperature=True,
        min_color_temp_kelvin=2000,
        max_color_temp_kelvin=9000,
        whole_device_mask=0x7FFF,
        connection_idle_timeout=3.0,
    ),
    # H613E is a bounded legacy-0D profile. Its APK-derived RGB and Kelvin
    # payloads exactly match H600A's whole-bulb static envelope, but its
    # AA 05 00 reply is a write acknowledgement rather than a state update.
    # Do not borrow H600A's status grammar; F3 wires the h613839
    # grammar instead (h613839_status). Brightness is pact-dependent
    # (h613e_protocol), not the H600A percentage byte, and native Kelvin
    # is an arbitrary integer with a curve companion, not H600A's 100 K
    # table grid.
    # Effects (2026-12-14, R6): APK h613839 SubModeScenes serializes
    # submode 04 + little-endian two-byte scene selector
    # (ble/SubModeScenes.java getWriteBytes, BleUtil.getSignedBytesFor2
    # hFirst=false); ScenesV0 legacy set {4,5,7,8,9,16,10}
    # (adjust/ScenesV0.java) and Support.getScenes version 1 =
    # RgbScenesV1/ScenesM server catalogue. The shipped catalogue is
    # Govee's public H613E library (82 scenes, fetched 2026-11-01):
    # 9 scene_type-0 selector scenes are enabled; the 73 scene_type-1
    # param scenes stay gated off -- their A3 companion upload is not
    # proven for this SKU/revision on evidence on disk. State/effect
    # readback wired F3 (h613839_status: AA01/AA04/AA05 selector 01,
    # AA0500 ACK distinguished); untested on the strip until Kris's
    # live test, so no hardware claim yet.
    "H613E": ModelProfile(
        "H613E LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H600A",
        # F3 readback (h613839_status): AA01 switch / AA04 brightness /
        # AA05 selector-01 mode queries from BleReadManager's
        # controllers; AA0500 is a write ACK, never a mode read.
        # Implemented, hardware-unverified; assumed state until the
        # first power reply lands. Identity (fw/hw) reads are not
        # claimed -- their controller command types are unexcerpted.
        status_grammar="H613839",
        colour_mode_query_selector=1,
        read_domains=frozenset(
            {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}
        ),
        static_readback_echoes_color=True,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        effect_grammar="H613839",
        command_operations=frozenset({"power", "brightness", "static", "scene"}),
        supports_scenes=True,
        scene_catalogue_sku="H613E",
        scene_codes=frozenset({0, 1, 4, 5, 7, 8, 9, 10, 16}),
        outbound_transform=transform_h613e_static_packet,
        brightness_wire_range=(6, 254),
        legacy_0d_arbitrary_kelvin=True,
        write_with_response=True,
        connection_settle_seconds=0.7,
        subscribe_all_control_notifications=True,
        supports_rgb=True,
        supports_color_temperature=True,
        min_color_temp_kelvin=2000,
        max_color_temp_kelvin=9000,
        whole_device_mask=1,
        connection_idle_timeout=3.0,
    ),
    "H600A": ModelProfile(
        "H600A Smart LED Bulb",
        support_quality=SupportQuality.SUPPORTED,
        confirmation_issue=494,
        command_grammar="H600A",
        command_ack_grammar="H600A",
        status_grammar="H600A",
        effect_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "effect_upload"}),
        colour_mode_query_selector=1,
        read_domains=frozenset(
            {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}
        ),
        supports_rgb=True,
        supports_color_temperature=True,
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        color_temp_step_kelvin=100,
        kelvin_direct_rgb=(255, 255, 255),
        kelvin_companion_uses_table=True,
        static_readback_echoes_color=True,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        supports_custom_effects=True,
        supports_scenes=True,
        supports_multi_layered_effects=True,
        diy_requires_upload_ack=True,
        effect_readback="diy_code_only",
        whole_device_mask=1,
        connection_idle_timeout=1.5,
        scene_catalogue_sku="H600A",
        music_modes=(),
        effect_retry_after_upload=False,
    ),
    "H6046": ModelProfile(
        "H6046 TV Light Bars",
        support_quality=SupportQuality.SUPPORTED,
        confirmation_issue=481,
        command_grammar="H6046",
        command_ack_grammar="H6046",
        command_operations=frozenset(
            {"power", "brightness", "static", "scene", "diy", "music", "effect_upload", "bar_enable", "swap_bars"}
        ),
        status_grammar="H6046",
        setting_grammar="H6046",
        effect_grammar="H6046",
        music_grammar="H6046",
        profile_pact_dependent=True,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SUBORDINATE_20,
                ReadDomain.SUBORDINATE_21,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}),
        supports_rgb=True,
        supports_color_temperature=True,
        kelvin_companion_uses_table=True,
        kelvin_direct_rgb=(255, 255, 255),
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        segment_colour_mode_ambiguous=True,
        supports_scenes=True,
        supports_custom_effects=True,
        supports_multi_layered_effects=True,
        supports_advanced_effects=True,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        whole_device_mask=0x03FF,
        segment_count=10,
        segment_group_size=4,
        physical_ic_count=10,
        scene_catalogue_sku="H6046",
        advanced_diy_selector=401,
        diy_requires_upload_ack=True,
        effect_retry_after_upload=False,
        effect_readback="diy_code_only",
        boolean_controls=frozenset({"left_bar_enabled", "right_bar_enabled"}),
        music_modes=("energetic", "rhythm", "impact", "spray", "beat", "torch", "rainbow_ring", "glitter"),
        music_variants=H6046_MUSIC_VARIANTS,
        music_sensitivity_min=0,
        music_sensitivity_max=99,
        supports_music_color=True,
        music_upload_before_selector=True,
        music_requires_upload_ack=True,
        music_retry_after_upload=False,
    ),
    "H60A1": ModelProfile(
        "H60A1 Ceiling Light",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H617A",
        command_ack_grammar="H617A",
        status_grammar="H60A1",
        bulk_status_grammar="H60A",
        effect_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "effect_upload"}),
        read_domains=frozenset({ReadDomain.POWER, ReadDomain.COLOUR_MODE, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}),
        supports_scenes=True,
        supports_custom_effects=True,
        supports_multi_layered_effects=True,
        scene_catalogue_sku="H60A1",
        advanced_diy_selector=254,
        diy_requires_upload_ack=True,
        effect_readback="diy_code_only",
        segment_colour_mode_ambiguous=True,
        profile_identity_fields=frozenset({"fw_version", "hw_version"}),
        setup_required_read_domains=frozenset({ReadDomain.POWER}),
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        whole_device_mask=0x3FFF,
        segment_count=14,
        segment_group_size=4,
        # RGB, whole-device Kelvin, and segment reads require revision evidence in
        # device_profile. Panel brightness is write-only; segment brightness ACKs
        # without rendering, and masked H60A1 Kelvin blanks the sibling zone.
    ),
    "H60A6": ModelProfile(
        "H60A6 Ceiling Light Pro",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H617A",
        command_ack_grammar="H60A6",
        status_grammar="H60A6",
        bulk_status_grammar="H60A",
        setting_grammar="H60A6",
        effect_grammar="H60A6",
        command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "effect_upload"}),
        read_domains=frozenset({ReadDomain.POWER, ReadDomain.COLOUR_MODE, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}),
        supports_scenes=True,
        supports_custom_effects=True,
        supports_advanced_effects=True,
        supports_multi_layered_effects=True,
        scene_catalogue_sku="H60A6",
        advanced_diy_selector=254,
        diy_requires_upload_ack=True,
        effect_readback="diy_code_only",
        physical_ic_count=133,
        boolean_controls=frozenset({"panel_enabled", "ring_enabled"}),
        supports_power_on_behaviour=True,
        segment_colour_mode_ambiguous=True,
        profile_identity_fields=frozenset({"fw_version", "hw_version"}),
        setup_required_read_domains=frozenset({ReadDomain.POWER}),
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        whole_device_mask=0x1FFF,
        segment_count=13,
        segment_group_size=4,
        # Pact 1/1 uses whole-device colour; 1/2+ has thirteen logical segments.
    ),
    "H601C": ModelProfile(
        "H601C Recessed Downlight",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H601C",
        effect_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "effect_upload"}),
        colour_mode_query_selector=1,
        supports_rgb=True,
        supports_color_temperature=True,
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        supports_custom_effects=True,
        supports_scenes=True,
        supports_multi_layered_effects=True,
        whole_device_mask=1,
        connection_idle_timeout=1.5,
        arbitrary_kelvin_zero_companion=True,
        scene_catalogue_sku="H601C",
    ),
    "H6097": ModelProfile(
        "H6097 TV Backlight 3 Lite (40-50 inch)",
        support_quality=SupportQuality.SUPPORTED,
        confirmation_issue=445,
        command_grammar="H6099",
        command_ack_grammar="H617A",
        status_grammar="H6097",
        setting_grammar="H6097",
        music_grammar="H6097",
        profile_pact_dependent=True,
        effect_grammar="H6099",
        video_grammar="H6099",
        dreamview_grammar="H6099",
        dreamview_operations=frozenset(
            {
                "replace_group",
                "delete_group",
                "switch_group",
                "member_brightness",
                "same_brightness",
                "member_connect",
                "saturation",
                "video_settings",
                "sound",
            }
        ),
        dreamview_reads=frozenset(
            {
                "switch_group",
                "member_brightness",
                "same_brightness",
                "member_connect",
                "saturation",
                "video_settings",
                "sound",
            }
        ),
        dreamview_max_sub_devices=7,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.DISPLAY_SETTING,
                ReadDomain.SUBORDINATE_20,
                ReadDomain.SUBORDINATE_21,
                ReadDomain.RELATIVE_BRIGHTNESS,
                ReadDomain.SEGMENTS,
                ReadDomain.PHYSICAL_IC_COUNT,
                ReadDomain.INSTALLATION_DIRECTION,
                ReadDomain.CAMERA_HEALTH,
            }
        ),
        setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}),
        supports_installation_direction=True,
        supports_power_on_behaviour=True,
        supports_rgb=True,
        supports_color_temperature=True,
        kelvin_direct_rgb=(255, 255, 255),
        static_readback_kelvin=True,
        supports_scenes=True,
        supports_video_mode=True,
        video_modes=("movie", "game"),
        supports_video_capture_region=True,
        supports_video_saturation=True,
        video_saturation_min=1,
        supports_video_sound_effects=True,
        supports_white_balance=True,
        supports_white_balance_readback=True,
        video_white_balance_representation="scalar",
        video_white_balance_default=50,
        video_white_balance_max=100,
        video_white_balance_calibration=tuple((value,) for value in range(1, 101)),
        video_brightness_zones=("left", "top", "right", "bottom"),
        supports_relative_brightness=True,
        supports_blank_screen=True,
        supports_black_border=True,
        physical_ic_count=24,
        music_variants=H6097_MUSIC_VARIANTS,
        music_upload_before_selector=True,
        music_requires_upload_ack=True,
        diy_requires_upload_ack=True,
        effect_retry_after_upload=False,
        supports_music_color=True,
        music_modes=(
            "energetic",
            "rhythm",
            "spectrum",
            "rolling",
            "separation",
            "hopping",
            "piano_keys",
            "fountain",
            "day_and_night",
            "bloom",
            "shiny",
        ),
        whole_device_mask=0x3FFF,
        segment_count=14,
        segment_group_size=4,
        segment_colour_mode_ambiguous=True,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        scene_catalogue_sku="H6097",
        supports_custom_effects=True,
        supports_multi_layered_effects=True,
        default_effect_families_override=frozenset({EFFECT_FAMILY_VIDEO}),
        effect_readback="diy_code_only",
    ),
    "H6099": ModelProfile(
        "H6099 TV Backlight 3 Lite",
        support_quality=SupportQuality.SUPPORTED,
        confirmation_issue=446,
        command_grammar="H6099",
        status_grammar="H6099",
        effect_grammar="H6099",
        video_grammar="H6099",
        dreamview_grammar="H6099",
        dreamview_operations=frozenset(
            {
                "replace_group",
                "delete_group",
                "switch_group",
                "member_brightness",
                "same_brightness",
                "member_connect",
                "saturation",
                "video_settings",
                "sound",
            }
        ),
        dreamview_reads=frozenset(
            {
                "switch_group",
                "member_brightness",
                "same_brightness",
                "member_connect",
                "saturation",
                "video_settings",
                "sound",
            }
        ),
        dreamview_max_sub_devices=7,
        video_firmware_conditions=(VideoFirmwareCondition("black_border", "subordinate_21_version", "1.00.11"),),
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.DISPLAY_SETTING,
                ReadDomain.SUBORDINATE_20,
                ReadDomain.SUBORDINATE_21,
                ReadDomain.RELATIVE_BRIGHTNESS,
                ReadDomain.SEGMENTS,
                ReadDomain.PHYSICAL_IC_COUNT,
                ReadDomain.INSTALLATION_DIRECTION,
                ReadDomain.CAMERA_HEALTH,
            }
        ),
        setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}),
        supports_installation_direction=True,
        supports_rgb=True,
        supports_color_temperature=True,
        static_readback_kelvin=True,
        supports_scenes=True,
        supports_video_mode=True,
        video_modes=("movie", "game"),
        supports_video_capture_region=True,
        supports_video_saturation=True,
        video_saturation_min=1,
        supports_video_sound_effects=True,
        supports_white_balance=True,
        supports_white_balance_readback=True,
        video_white_balance_representation="scalar",
        video_white_balance_default=50,
        video_white_balance_max=100,
        video_white_balance_calibration=tuple((value,) for value in range(1, 101)),
        video_brightness_zones=("left", "top", "right", "bottom"),
        supports_relative_brightness=True,
        supports_blank_screen=True,
        supports_black_border=True,
        music_variants=H6099_MUSIC_VARIANTS,
        music_upload_before_selector=True,
        supports_music_color=True,
        music_modes=(
            "energetic",
            "rhythm",
            "spectrum",
            "rolling",
            "separation",
            "hopping",
            "piano_keys",
            "fountain",
            "day_and_night",
            "bloom",
            "shiny",
        ),
        whole_device_mask=0x3FFF,
        segment_count=14,
        segment_group_size=4,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        scene_catalogue_sku="H6099",
        supports_custom_effects=True,
        default_effect_families_override=frozenset({EFFECT_FAMILY_VIDEO}),
        # Ordinary DIY uses Sub4Diy, not an H6199 scene or Workshop carrier.
        effect_readback="diy_code_only",
    ),
    "H66A0": ModelProfile(
        "H66A0 TV Backlight 3 Pro",
        support_quality=SupportQuality.SUPPORTED,
        confirmation_issue=450,
        command_grammar="H6099",
        status_grammar="H66A0",
        effect_grammar="H6099",
        music_grammar="H66A0",
        video_grammar="H66A0-video",
        dreamview_grammar="H6099",
        dreamview_operations=frozenset(
            {
                "replace_group",
                "delete_group",
                "switch_group",
                "member_brightness",
                "same_brightness",
                "member_connect",
                "saturation",
                "video_settings",
                "sound",
            }
        ),
        dreamview_reads=frozenset(
            {
                "switch_group",
                "member_brightness",
                "same_brightness",
                "member_connect",
                "saturation",
                "video_settings",
                "sound",
            }
        ),
        dreamview_max_sub_devices=10,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.DISPLAY_SETTING,
                ReadDomain.SUBORDINATE_20,
                ReadDomain.SUBORDINATE_21,
                ReadDomain.RELATIVE_BRIGHTNESS,
                ReadDomain.SEGMENTS,
                ReadDomain.PHYSICAL_IC_COUNT,
                ReadDomain.INSTALLATION_DIRECTION,
                ReadDomain.CAMERA_HEALTH,
            }
        ),
        setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}),
        supports_installation_direction=True,
        supports_rgb=True,
        supports_color_temperature=True,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        supports_scenes=True,
        supports_video_mode=True,
        video_modes=("movie", "game"),
        default_video_parameters=(("picture_preset", "vivid"), ("opaque", 2)),
        supports_video_saturation=True,
        video_saturation_min=1,
        supports_video_sound_effects=True,
        supports_white_balance=True,
        supports_white_balance_readback=True,
        video_white_balance_representation="scalar",
        video_white_balance_default=50,
        video_white_balance_max=100,
        video_white_balance_calibration=tuple((value,) for value in range(1, 101)),
        video_brightness_zones=("left", "top", "right", "bottom"),
        supports_relative_brightness=True,
        supports_blank_screen=True,
        supports_black_border=True,
        physical_ic_count=90,
        music_variants=H66A0_MUSIC_VARIANTS,
        music_upload_before_selector=True,
        supports_music_color=True,
        music_modes=(
            "energetic",
            "rhythm",
            "spectrum",
            "rolling",
            "separation",
            "hopping",
            "piano_keys",
            "fountain",
            "day_and_night",
            "bloom",
            "splash",
            "spring",
            "painting",
            "beat",
            "windmill",
            "flowing_light",
        ),
        whole_device_mask=0x3FFF,
        segment_count=14,
        segment_group_size=4,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        segment_kelvin_renders_device_rgb=True,
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        kelvin_companion_uses_table=True,
        color_temp_step_kelvin=100,
        segment_colour_mode_ambiguous=True,
        scene_catalogue_sku="H66A0",
        supports_custom_effects=True,
        default_effect_families_override=frozenset({EFFECT_FAMILY_VIDEO}),
        effect_readback="diy_code_only",
    ),
    "H1A42": ModelProfile(
        "H1A42 LED Strip Light 2",
        support_quality=SupportQuality.SUPPORTED,
        confirmation_issue=444,
        command_grammar="H617A",
        status_grammar="H1A42",
        effect_grammar="H617A",
        music_grammar="H1A42",
        kelvin_companion_uses_table=True,
        color_temp_step_kelvin=100,
        segment_colour_mode_ambiguous=True,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        static_readback_gradual=True,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SUBORDINATE_20,
                ReadDomain.SUBORDINATE_21,
                ReadDomain.PHYSICAL_IC_COUNT,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
            }
        ),
        supports_rgb=True,
        supports_color_temperature=True,
        min_color_temp_kelvin=1000,
        max_color_temp_kelvin=10000,
        supports_custom_effects=True,
        supports_scenes=True,
        music_modes=(
            "rhythm",
            "spectrum",
            "energetic",
            "rolling",
            "splash",
            "spring",
            "ripple",
            "orbit",
        ),
        music_variants=H1A42_MUSIC_VARIANTS,
        music_upload_before_selector=True,
        supports_music_color=True,
        physical_ic_count=12,
        whole_device_mask=0x001F,
        segment_count=5,
        segment_group_size=4,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        scene_catalogue_sku="H1A42",
        effect_readback="diy_code_only",
        boolean_controls=frozenset({"gradual"}),
    ),
    "H61F5": ModelProfile(
        "H61F5 Strip Light 2 Pro",
        support_quality=SupportQuality.SUPPORTED,
        confirmation_issue=449,
        command_grammar="H617A",
        status_grammar="H61F5",
        effect_grammar="H617A",
        music_grammar="H61F5",
        kelvin_companion_uses_table=True,
        color_temp_step_kelvin=100,
        segment_colour_mode_ambiguous=True,
        static_readback_gradual=True,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SUBORDINATE_20,
                ReadDomain.SUBORDINATE_21,
                ReadDomain.PHYSICAL_IC_COUNT,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
            }
        ),
        supports_rgb=True,
        supports_color_temperature=True,
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        supports_custom_effects=True,
        supports_scenes=True,
        music_modes=(
            "energetic",
            "rhythm",
            "spectrum",
            "rolling",
            "separation",
            "hopping",
            "piano_keys",
            "fountain",
            "day_and_night",
            "bloom",
            "shiny",
            "splash",
            "spring",
            "meteor",
            "ripple",
            "orbit",
        ),
        music_variants=H61F5_MUSIC_VARIANTS,
        music_upload_before_selector=True,
        supports_music_color=True,
        physical_ic_count=50,
        ic_per_segment=5,
        whole_device_mask=0x03FF,
        segment_count=10,
        segment_group_size=4,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        scene_catalogue_sku="H61F5",
        effect_readback="diy_code_only",
        boolean_controls=frozenset({"gradual"}),
    ),
    "H617A": _H617A_PROFILE,
    "H617E": replace(
        _H617A_PROFILE,
        name="H617E LED Strip",
        confirmation_issue=None,
        music_variants=H617E_MUSIC_VARIANTS,
        music_upload_before_selector=False,
        music_requires_upload_ack=False,
        support_quality=SupportQuality.SUPPORTED,
        effect_grammar="H617A",
        # teh-hippo/ha-govee-led-ble@7a9b07a (MIT) H617E, batch 1:
        # physical IC count 30 and gradual static readback; the
        # SUPPORTED basis and music upload flags are unchanged.
        physical_ic_count=30,
        static_readback_gradual=True,
        music_modes=(
            "energetic",
            "rhythm",
            "spectrum",
            "rolling",
            "separation",
            "hopping",
            "piano_keys",
            "fountain",
            "day_and_night",
            "bloom",
            "shiny",
        ),
        scene_catalogue_sku="H617E",
        legacy_scene_catalogue_sku="H617A",
        advanced_scene_carrier=(29884, 41599),
    ),
    "H617C": ModelProfile(
        "H617C LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H617A",
        status_grammar="H617C",
        effect_grammar="H617A",
        colour_mode_query_selector=1,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        static_readback_gradual=True,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
            }
        ),
        supports_rgb=True,
        supports_color_temperature=True,
        supports_custom_effects=True,
        supports_scenes=True,
        supports_advanced_effects=True,
        supports_multi_layered_effects=True,
        music_modes=(
            "energetic",
            "rhythm",
            "spectrum",
            "rolling",
            "separation",
            "hopping",
            "piano_keys",
            "fountain",
            "day_and_night",
            "bloom",
            "shiny",
        ),
        music_variants=H617C_MUSIC_VARIANTS,
        music_upload_before_selector=True,
        music_requires_upload_ack=True,
        supports_music_color=True,
        physical_ic_count=30,
        whole_device_mask=0x7FFF,
        segment_count=15,
        segment_group_size=3,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        connection_idle_timeout=3.0,
        scene_catalogue_sku="H617C",
        advanced_scene_carrier=(29884, 41599),
        advanced_diy_selector=402,
        diy_requires_upload_ack=True,
        boolean_controls=frozenset({"gradual"}),
        effect_readback="diy_code_only",
    ),
    # Sibling-inherited profiles (source-derived, not SUPPORTED):
    # APK 7.6.21 sku_ic.json identifies H618C as 30 IC and H617F as
    # 45 IC, and shared/config/{h618c,h617f} scene configs declare
    # STATIC/RGB/RGBIC scene protocols, but no exact-SKU BLE
    # serializer/status/music trace was found in the 7.6.21
    # reference.  The H617A grammar/effects/music below are
    # inherited from the sibling row, so support_quality is
    # SOURCE_DERIVED and no teh-hippo confirmation issue is claimed.
    "H618C": replace(
        _H617A_PROFILE,
        name="H618C LED Strip",
        confirmation_issue=None,
        support_quality=SupportQuality.SOURCE_DERIVED,
        status_grammar="H617C",
        physical_ic_count=30,
        # No exact H618C scene catalogue is shipped; the scene list
        # is sibling-inherited from H617A like the grammar/effects
        # above (source-derived, not exact-SKU evidence).  Pointing
        # this at "H618C" named a file that does not exist, which
        # crashed the scenes import for every user.
        scene_catalogue_sku="H617A",
    ),
    "H617F": replace(
        _H617A_PROFILE,
        name="H617F LED Strip",
        confirmation_issue=None,
        support_quality=SupportQuality.SOURCE_DERIVED,
        command_grammar="H617A",
        status_grammar="H617A",
        effect_grammar="H617A",
        physical_ic_count=45,
        scene_catalogue_sku="H617F",
        # teh-hippo/ha-govee-led-ble@7a9b07a (MIT) H617F, batch 1:
        # hippo-evidenced music variants, gradual static readback and
        # advanced scene carrier. support_quality stays SOURCE_DERIVED:
        # hippo alone does not upgrade the sibling-inherited basis.
        music_variants=H617F_MUSIC_VARIANTS,
        static_readback_gradual=True,
        advanced_scene_carrier=(29884, 41599),
    ),
    "H6076": _H6076_MUSIC_PROFILE,
    "H6072": _H6072_PROFILE,
    "H6102": ModelProfile(
        "H6102 LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H617A",
        status_grammar="H6102",
        profile_identity_fields=frozenset({"fw_version", "hw_version"}),
        colour_mode_query_selector=1,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        static_readback_gradual=True,
        effect_grammar="H617A",
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}),
        supports_rgb=True,
        supports_color_temperature=True,
        supports_custom_effects=True,
        supports_scenes=True,
        supports_advanced_effects=True,
        supports_multi_layered_effects=True,
        music_modes=(
            "energetic",
            "rhythm",
            "spectrum",
            "rolling",
            "separation",
            "hopping",
            "piano_keys",
            "fountain",
            "day_and_night",
            "bloom",
            "shiny",
        ),
        music_variants=H6102_MUSIC_VARIANTS,
        physical_ic_count=60,
        supports_music_color=True,
        whole_device_mask=0x7FFF,
        segment_count=15,
        segment_group_size=3,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        effect_readback="diy_code_only",
        advanced_diy_selector=402,
        diy_requires_upload_ack=True,
        music_upload_before_selector=True,
        music_requires_upload_ack=True,
        boolean_controls=frozenset({"gradual", "limit"}),
        connection_idle_timeout=3.0,
        scene_catalogue_sku="H6102",
    ),
    "H6125": ModelProfile(
        "H6125 LED Strip",
        support_quality=SupportQuality.SUPPORTED,
        confirmation_issue=447,
        command_grammar="H617A",
        command_ack_grammar="H6125",
        status_grammar="H6125",
        profile_identity_fields=frozenset({"fw_version", "hw_version"}),
        effect_grammar="H617A",
        # Static replies carry the SubModeColorV2 Kelvin field, as on H6102.
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        static_readback_gradual=True,
        colour_mode_query_selector=1,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}),
        supports_rgb=True,
        supports_color_temperature=True,
        supports_custom_effects=True,
        supports_scenes=True,
        supports_advanced_effects=True,
        supports_multi_layered_effects=True,
        music_modes=(
            "energetic",
            "rhythm",
            "spectrum",
            "rolling",
            "separation",
            "hopping",
            "piano_keys",
            "fountain",
            "day_and_night",
            "bloom",
            "shiny",
        ),
        music_variants=H6125_MUSIC_VARIANTS,
        supports_music_color=True,
        # Exact-SKU declared geometry, separate from connection-scoped measurements.
        physical_ic_count=50,
        whole_device_mask=0x7FFF,
        segment_count=15,
        segment_group_size=3,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        connection_idle_timeout=3.0,
        scene_catalogue_sku="H6125",
        local_scenes=((249, "Work"),),
        effect_readback="diy_code_only",
        # The app writes the latest Type04 upload through this slot on the pact-1 route.
        a1_diy_selector=0xFE,
        advanced_diy_selector=402,
        # MultipleController4Music uploads the companion before the selector and waits for its acknowledgement.
        music_upload_before_selector=True,
        music_requires_upload_ack=True,
        diy_requires_upload_ack=True,
        boolean_controls=frozenset({"gradual"}),
    ),
    "H7020": ModelProfile(
        "H7020 Outdoor String Lights",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H7020",
        status_grammar="H7020",
        colour_mode_query_selector=1,
        effect_grammar="H617A",
        music_grammar="H7020",
        command_operations=frozenset(
            {"power", "brightness", "static", "configured_strings", "scene", "diy", "music", "effect_upload"}
        ),
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.CONFIGURED_STRINGS,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset({ReadDomain.POWER}),
        supports_rgb=True,
        supports_color_temperature=True,
        min_color_temp_kelvin=2000,
        max_color_temp_kelvin=9000,
        kelvin_direct_rgb=(255, 255, 255),
        whole_device_mask=0x3FFFFFFF,
        segment_count=30,
        segment_group_size=3,
        configured_string_counts=(1, 2),
        bulbs_per_string=15,
        segment_colour_mode_ambiguous=True,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        boolean_controls=frozenset({"power_off_memory"}),
        supports_custom_effects=True,
        supports_scenes=True,
        supports_multi_layered_effects=True,
        scene_catalogue_sku="H7020",
        diy_requires_upload_ack=True,
        effect_readback="diy_code_only",
        music_modes=("rhythm", "spectrum", "energetic", "rolling"),
        music_variants=H7020_MUSIC_VARIANTS,
        music_sensitivity_min=0,
        music_sensitivity_max=99,
        supports_music_color=True,
        connection_idle_timeout=3.0,
    ),
    # brightness_wire_range deliberately undeclared: the H6179
    # builder encodes 20..254 and its status parser already
    # decodes to percent, so declaring the range would (a) fail
    # profile validation (range without outbound_transform) and
    # (b) with a dummy transform, double-decode readback in
    # coordinator_notifications. Declare only with a parser
    # exemption + real transform together.
    "H6179": ModelProfile(
        "H6179 RGB TV Backlight",
        support_quality=SupportQuality.EXPERIMENTAL,
        confirmation_issue=448,
        command_grammar="H6179",
        status_grammar="H6179",
        effect_grammar="H6179",
        profile_pact_dependent=True,
        diy_upload_transport="a1_02",
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
            }
        ),
        setup_required_read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.MODE,
            }
        ),
        supports_rgb=True,
        supports_color_temperature=True,
        kelvin_direct_rgb=(255, 255, 255),
        color_temp_step_kelvin=100,
        supports_custom_effects=True,
        supports_scenes=True,
        supports_multi_layered_effects=True,
        music_modes=("mode_0", "mode_1"),
        supports_music_color=True,
        static_readback_echoes_color=True,
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        scene_catalogue_sku="H6179",
        selector_only_scene_bits=8,
        effect_readback="diy_code_only",
        boolean_controls=frozenset({"limit"}),
        restarting_boolean_controls=frozenset({"limit"}),
    ),
    "H6199": ModelProfile(
        "H6199 DreamView T1",
        support_quality=SupportQuality.SUPPORTED,
        command_grammar="H6199",
        status_grammar="H6199",
        effect_grammar="H6199",
        video_grammar="H6199",
        video_revision_policy="H6199",
        profile_identity_fields=frozenset({"fw_version", "hw_version"}),
        profile_pact_dependent=True,
        dreamview_grammar="H6199",
        dreamview_operations=frozenset(
            {
                "replace_group",
                "delete_group",
                "switch_group",
                "member_brightness",
                "same_brightness",
                "member_connect",
                "saturation",
                "video_settings",
                "sound",
            }
        ),
        dreamview_reads=frozenset(
            {
                "switch_group",
                "member_brightness",
                "same_brightness",
                "member_connect",
                "saturation",
                "video_settings",
                "sound",
            }
        ),
        dreamview_max_sub_devices=5,
        dreamview_requires_group_ack=True,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SUBORDINATE_20,
                ReadDomain.SUBORDINATE_21,
                ReadDomain.DISPLAY_SETTING,
                ReadDomain.RELATIVE_BRIGHTNESS,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
            }
        ),
        supports_rgb=True,
        supports_color_temperature=True,
        supports_custom_effects=True,
        supports_scenes=True,
        supports_video_mode=True,
        video_modes=("movie", "game"),
        supports_video_capture_region=True,
        supports_video_saturation=True,
        supports_video_sound_effects=True,
        # These independently captured video registers have byte-exact builders.
        supports_white_balance=True,
        supports_white_balance_readback=True,
        video_white_balance_calibration=WHITE_BALANCE_POSITIONS,
        video_brightness_zones=("left", "top", "right", "bottom"),
        supports_relative_brightness=True,
        supports_blank_screen=True,
        music_modes=_H6199_MUSIC_MODES,
        music_variants=(
            MusicVariant(0x05, "H6199 Energetic selector; no fixed colour", supports_fixed_colour=False),
            MusicVariant(0x03, "H6199 captured Rhythm selector style", supports_style=True),
            MusicVariant(0x04, "H6199 owner-qualified Spectrum fixed-colour readback"),
            MusicVariant(0x06, "H6199 owner-qualified Rolling fixed-colour readback"),
        ),
        music_sensitivity_min=0,
        music_sensitivity_max=100,
        supports_music_color=True,
        supports_advanced_effects=True,
        whole_device_mask=0x7FFF,
        # Static readback identifies the mode but exposes rendered colour only through segment
        # queries. Kelvin remains last-known while its RGB companion matches.
        # Fifteen segment bits are independently writable. The aa 40 value 38 is not a segment count.
        segment_count=15,
        segment_group_size=4,
        # Colour and brightness writes are observed through four explicit aa a5 query groups.
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        scene_catalogue_sku="H6199",
        advanced_scene_carrier=(29884, 41599),
        default_effect_families_override=frozenset({EFFECT_FAMILY_VIDEO}),
        effect_readback="scene_selector_for_user_effects",
    ),
    "H7025": ModelProfile(
        "H7025 Outdoor String Lights",
        support_quality=SupportQuality.EXPERIMENTAL,
        confirmation_issue=451,
        command_grammar="H617A",
        status_grammar="H7025",
        effect_grammar="H617A",
        music_grammar="H7025",
        colour_mode_query_selector=1,
        read_domains=frozenset(
            {
                ReadDomain.POWER,
                ReadDomain.BRIGHTNESS,
                ReadDomain.COLOUR_MODE,
                ReadDomain.FIRMWARE,
                ReadDomain.HARDWARE,
                ReadDomain.SEGMENTS,
            }
        ),
        setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}),
        supports_rgb=True,
        supports_color_temperature=True,
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        kelvin_direct_rgb=(255, 255, 255),
        static_readback_kelvin=True,
        static_readback_zero_kelvin_is_rgb=True,
        whole_device_mask=0x7FFF,
        segment_count=15,
        segment_group_size=4,
        segment_colour_mode_ambiguous=True,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=True,
        supports_custom_effects=True,
        supports_scenes=True,
        supports_multi_layered_effects=True,
        scene_catalogue_sku="H7025",
        diy_requires_upload_ack=True,
        effect_readback="diy_code_only",
        connection_idle_timeout=3.0,
        music_modes=(
            "rhythm",
            "sway",
            "flow",
            "star",
            "twinkle",
            "hopping",
            "rolling",
            "day_and_night",
            "piano_keys",
            "separation",
        ),
        music_variants=H7025_MUSIC_VARIANTS,
        music_upload_before_selector=True,
        music_requires_upload_ack=True,
        music_retry_after_upload=False,
        music_params_require_activation=True,
        supports_music_color=True,
    ),
}

# The portable BLE implementation explicitly controls these APK-listed local
# models with the legacy 02/RGB, raw-brightness envelope.  They deliberately
# expose only power, RGB and brightness: its source does not establish shared
# segment, effect, colour-temperature or state-readback semantics for them.
_LEGACY_GENERIC_RGB_MODELS = (
    "H6009", "H6010", "H601A", "H601B", "H6047", "H604A", "H604B",
    "H6054", "H6056", "H6059", "H6061", "H6062", "H6065",
    "H6066", "H6067", "H6088", "H610A", "H6135", "H6137",
    "H6143", "H6144", "H615E", "H6171", "H6173", "H618E", "H6196",
    "H619C", "H619E", "H61A0", "H61A1", "H61A2", "H61A5", "H61A8",
    "H61B2", "H61C3", "H61C5", "H61E0", "H61E1", "H6602", "H6609", "H7021",
    "H7041", "H7050", "H7051", "H7055", "H705B", "H705C",
    "H7060", "H7061", "H7062", "H7065", "H7066", "H7090", "H70B1",
)
# Homebridge Govee applies this same default BLE builder to its RGB model
# catalogue. Keep protocol exceptions out: encrypted H3001, zone-frame
# H1250/H601F, and alternate-characteristic H615B each need dedicated work.
_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS = (
    "H1270", "H12D0", "H1401", "H14A1", "H14C0", "H14C1",
    "H14C2", "H1630", "H16B0", "H16C0", "H1741", "H1811",
    "H1A44", "H1A45", "H1AA2", "H1AA5", "H1AB1", "H1AB3", "H1B6A",
    "H2800", "H2A40", "H2A41", "H30D0", "H30D1", "H3200", "H3351", "H3401",
    "H3500", "H3501", "H3510", "H3511", "H3751", "H3860", "H3A51", "H3A52",
    "H3A53", "H6001", "H6002", "H6003", "H6004", "H600B", "H600C", "H600D",
    "H6011", "H6013", "H601D", "H601E", "H6038", "H6039",
    "H6042", "H6043", "H6048", "H6049", "H604C", "H604D", "H6050", "H6051",
    "H6055", "H605A", "H605B", "H605D", "H6063", "H6069", "H606A", "H6071",
    "H6073", "H6075", "H6079", "H6085", "H6086", "H6087", "H6089",
    "H608A", "H608B", "H608C", "H608D", "H6091", "H6092", "H6094",
    "H6095", "H6098", "H609D", "H60A0", "H60A4", "H60B1",
    "H60B3", "H60C1", "H6104", "H6105", "H6107", "H6109", "H6110", "H6113",
    "H6114", "H6116", "H6118", "H6119", "H611A", "H6121", "H6126",
    "H6129", "H612B", "H612C", "H612D", "H612E", "H612F",
    "H613C", "H613F", "H6141", "H6142", "H6145", "H6146", "H6147", "H6148",
    "H614A", "H614B", "H614C", "H614E", "H6154", "H615A", "H615C",
    "H615D", "H6160", "H6161", "H6163", "H6165", "H6166", "H6167", "H6168",
    "H6169", "H616B", "H616C", "H616D", "H616E", "H6170", "H6175", "H6176",
    "H6178", "H6184", "H6185", "H6188", "H6194", "H6195",
    "H6198", "H619B", "H619D", "H61A3", "H61A9", "H61B1", "H61B3", "H61B5",
    "H61B6", "H61B8", "H61B9", "H61BA", "H61BC", "H61BE", "H61C2", "H61D2",
    "H61D3", "H61D5", "H61D6", "H61E6", "H61F2", "H61F6", "H6350",
    "H6351", "H6601", "H6603", "H6604", "H6608", "H6630", "H6631", "H6640",
    "H6641", "H6671", "H6672", "H6690", "H66A1", "H6800", "H6810", "H6811",
    "H6821", "H6840", "H6841", "H6842", "H6843", "H6850", "H6860", "H6861",
    "H6870", "H6871", "H7001", "H7002", "H7004", "H7010", "H7011", "H7012",
    "H7013", "H7016", "H7017", "H7019", "H7022", "H7023", "H7024",
    "H7026", "H7027", "H7028", "H702A", "H702B", "H702C", "H7031",
    "H7032", "H7038", "H7039", "H703A", "H703B", "H7040", "H7042",
    "H7045", "H7046", "H7052", "H7053", "H7056", "H7057", "H7058", "H705D",
    "H705E", "H705F", "H7063", "H7067", "H7068", "H7069", "H706A", "H706B",
    "H706C", "H7070", "H7071", "H7072", "H7073", "H7075", "H7076", "H7078",
    "H707A", "H707B", "H707C", "H7086", "H7087", "H7092", "H7093", "H7094",
    "H7095", "H70A1", "H70A2", "H70A3", "H70B3", "H70B4", "H70B5", "H70B6",
    "H70B8", "H70BC", "H70C1", "H70C4", "H70C5", "H70C7", "H70C9",
    "H70CB", "H70D1", "H70D2", "H70D3", "H7308", "H7309", "H7310", "H7311",
    "H7312", "H7313", "H7315", "H7317", "H7318", "H800B", "H8015", "H801A",
    "H801B", "H801C", "H801D", "H8022", "H8025", "H8026", "H802A", "H8048",
    "H8057", "H805A", "H805B", "H805C", "H805D", "H8066", "H8067", "H8069",
    "H806A", "H806C", "H8072", "H8076", "H807C", "H808A", "H8098", "H80A1",
    "H80A4", "H80B5", "H80C4", "H80C5", "H80D1", "H8630", "H8811",
    "H8840", "H8841",
)
_LEGACY_GENERIC_RGB_MODELS += _HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS

MODEL_PROFILES["H3001"] = ModelProfile(
    "H3001 Solar String Lights",
    support_quality=SupportQuality.SUPPORTED,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_h3001_encrypted_static,
    encryption_required_version=2,
    supports_rgb=True,
    whole_device_mask=0x00FF,
    connection_idle_timeout=3.0,
)

# Partial pact branch (see device_profile): sentinel pact ->
# 6..254, else/unknown -> this static 20..254 fallback. The
# claimed pact-(2,1) percent leg is unverified (interceptor
# implementation absent from extracted APK evidence) and is
# deliberately not implemented.
MODEL_PROFILES["H615B"] = ModelProfile(
    "H615B Govee Light",
    support_quality=SupportQuality.SUPPORTED,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_generic_rgb_register_20_254,
    brightness_wire_range=(20, 254),
    profile_pact_dependent=True,
    supports_rgb=True,
    whole_device_mask=0x7FFF,
    write_characteristic_uuid="00010203-0405-0607-0809-0a0b0c0d2b10",
    connection_idle_timeout=3.0,
)

# APK 7.6.21 brightness units for catalogue rows where the evidence is
# unconditional and uncontradicted: BrightnessConfig per-SKU version
# assignments (v2=6..254, v0=20..254, v3=40..254, v1=percent) and/or
# the legacy family getBrightnessRange / fixed calculateProgress
# callers.  Conditional (Telink/versionHard/pact) and directly
# conflicting assignments are deliberately NOT in these sets; they
# stay on the catalogue raw byte and are listed as unresolved in
# docs/APK-VERIFICATION-2026-12-13.md.  Catalogue-derived support
# quality is unchanged: a corrected brightness unit is not per-model
# wire proof for the rest of the profile.
# DEEP RE-CHECK 2026-12-14: H6145/H6146/H6147/H6171 have no per-SKU
# BrightnessConfig entry; categories.json goodsType 13 is conditional
# ((Telink or pactType==1) -> 20..254, else percent). Their 20..254
# transform is kept (raw would be wrong under both branches) but they
# are reclassified unresolved in the verification CSV, not fixed.
# H6118/H6194 (goodsType 6, unconditional 20..254) stay fixed.
_APK_CATALOGUE_BRIGHTNESS_6_254 = frozenset({
    "H6110", "H613C", "H613F", "H6141", "H6142", "H614A",
    "H6154", "H6195", "H6196",
})
_APK_CATALOGUE_BRIGHTNESS_20_254 = frozenset({
    "H6085", "H6104", "H6105", "H6107", "H6109", "H6113", "H6114",
    "H6118", "H6129", "H6145", "H6146", "H6147", "H6160", "H6165",
    "H6166", "H6171", "H6185", "H6188", "H6194", "H7308", "H7310",
    "H7311", "H7312", "H7313", "H7315", "H7317", "H7318",
})
_APK_CATALOGUE_BRIGHTNESS_40_254 = frozenset({"H7001", "H7023"})
_APK_CATALOGUE_BRIGHTNESS_PERCENT = frozenset({
    "H6086", "H6089", "H7022", "H7024",
})


def _catalogue_brightness_transform(model: str):
    if model in _APK_CATALOGUE_BRIGHTNESS_6_254:
        return transform_legacy_generic_rgb_register_6_254
    if model in _APK_CATALOGUE_BRIGHTNESS_20_254:
        return transform_legacy_generic_rgb_register_20_254
    if model in _APK_CATALOGUE_BRIGHTNESS_40_254:
        return transform_legacy_generic_rgb_register_40_254
    if model in _APK_CATALOGUE_BRIGHTNESS_PERCENT:
        return transform_legacy_generic_rgb_percent_brightness
    return transform_legacy_generic_rgb_raw_brightness


def _catalogue_brightness_wire_range(model: str):
    if model in _APK_CATALOGUE_BRIGHTNESS_6_254:
        return (6, 254)
    if model in _APK_CATALOGUE_BRIGHTNESS_20_254:
        return (20, 254)
    if model in _APK_CATALOGUE_BRIGHTNESS_40_254:
        return (40, 254)
    return None


MODEL_PROFILES.update(
    {
        model: ModelProfile(
            f"{model} Govee Light",
            # Catalogue-derived basic control only (369 models:
            # 54 portable-list + 315 Homebridge-default = 369;
            # 467 BLE light profiles total incl. 98 explicit).  Presence
            # in a catalogue is not per-model wire proof, and
            # scene/music/segment/CT/status are not claimed.
            # H6138/H6139/H6159/H6182 left this row when worker-a wired
            # the H6181 family and H1771/H1AB2/H705A/H607C left it when
            # batch-1 wired the speculative grammar port (2026-12-13).
            support_quality=SupportQuality.CATALOGUE_DERIVED,
            command_grammar="H617A",
            command_operations=frozenset({"power", "brightness", "static"}),
            outbound_transform=_catalogue_brightness_transform(model),
            brightness_wire_range=_catalogue_brightness_wire_range(model),
            supports_rgb=True,
            whole_device_mask=0x7FFF,
            connection_idle_timeout=3.0,
        )
        for model in _LEGACY_GENERIC_RGB_MODELS
    }
)
# Pact-brightness catalogue rows (APK 7.6.21, open-list lane A):
# static profile = unknown-pact fallback, device_profile()
# branches on the advertised pact, and profile_pact_dependent
# makes the coordinator re-resolve on advertisement.
# H6054: BrightnessConfig goodsType-25 lambda, pact (1,1) ->
# 20..254 register, else percent; unknown -> percent fallback
# (named guess, APK else-branch). Legacy TV-light conflict
# unresolved. Catalogue quality unchanged.
for _h6054_model in ("H6054",):
    MODEL_PROFILES[_h6054_model] = replace(
        MODEL_PROFILES[_h6054_model],
        outbound_transform=transform_legacy_generic_rgb_percent_brightness,
        brightness_wire_range=None,
        profile_pact_dependent=True,
    )
del _h6054_model
# Brightness-interceptor pact rows (APK 7.6.21, uncle v0.7.2
# review bundle 2026-12-14, verified in supplied Java):
# RgbLightApplication registers Support4StringLightV2 as the
# brightness interceptor; BrightnessConfig delegates to it FIRST
# for goodsType in {1,2,39,40,68,78,108,143}.  Its range rule:
# percent {1,100} for goods {1,40,108} at pact (2,1), goods
# {2,39,68,78} at pact (10,1)/(10,2), goods 143 at pact (1,1);
# else 6..254 for sentinel pact (65535,255) on H613A-F/H615A-E
# and for legacy-list SKUs H6141/H6142/H6154/H6195/H6196 (plus
# H6109-family rows outside this set); else 20..254.  Static
# profile = unknown-pact fallback (named guess, unchanged wire);
# device_profile() branches on the advertised pact and
# profile_pact_dependent makes the coordinator re-resolve on
# advertisement.  H613G/H6192 are interceptor-eligible in the
# APK census but have no local profile -- not invented here.
_INTERCEPTOR_GOODS_TYPE = {
    "H6121": 1, "H613A": 39, "H613B": 39, "H613C": 39,
    "H613D": 39, "H613E": 39, "H613F": 39, "H6141": 1,
    "H6142": 1, "H6154": 1, "H615A": 40, "H615B": 40,
    "H615C": 40, "H615D": 40, "H615E": 108, "H616B": 68,
    "H6170": 2, "H6178": 78, "H6195": 1, "H6196": 2,
}
for _interceptor_model in _INTERCEPTOR_GOODS_TYPE:
    if _interceptor_model in MODEL_PROFILES:
        MODEL_PROFILES[_interceptor_model] = replace(
            MODEL_PROFILES[_interceptor_model],
            profile_pact_dependent=True,
        )
del _interceptor_model
# H615A/C/D catalogue static fallback stays the ordinary-pact
# 20..254 branch (unknown pact named guess), as shipped.
for _h615_model in ("H615A", "H615C", "H615D"):
    MODEL_PROFILES[_h615_model] = replace(
        MODEL_PROFILES[_h615_model],
        outbound_transform=transform_legacy_generic_rgb_register_20_254,
        brightness_wire_range=(20, 254),
    )
del _h615_model
# GoodsType-13 (H6145/H6146/H6147/H6171: Telink OR pactType=1
# -> 20..254, else percent) and goodsType-11 H6184 (Telink ->
# 20..254, else percent): pact half is advertisement-available;
# Telink half needs a hardware-version read these catalogue
# profiles do not have, so unknown-Telink stays the static
# fallback (named guess) until identity is actually read.
for _conditional_model in ("H6145", "H6146", "H6147", "H6171", "H6184"):
    MODEL_PROFILES[_conditional_model] = replace(
        MODEL_PROFILES[_conditional_model],
        profile_pact_dependent=True,
        profile_identity_fields=(
            MODEL_PROFILES[_conditional_model].profile_identity_fields
            | {"hw_version"}
        ),
    )
del _conditional_model
# ---------------------------------------------------------------------------
# Queue-A device-resident music profiles (2026-12-13).
# H6057/H6078/H7033/H7037/H610B left the catalogue row: each has
# concrete APK AbsNewMusicEffect subclasses naming the SKU
# (device_music_protocol registry, exact getMusicCode +
# makeDefParams defaults, MultipleController4Music A3/65 upload,
# ACK value[3]==0).  Basic power/brightness/static keeps the
# catalogue grammar claim only; music is experimental,
# hardware-unproven, upload-ACK-confirmed with no selector,
# sensitivity or readback claim.  H6057 additionally wires
# LightSwitchH6057Controller (33 30 write / AA 30 readback) as
# the light_switch boolean; status_grammar exists solely so that
# readback parses, read_domains stays empty.
# ---------------------------------------------------------------------------
_DEVICE_MUSIC_QUALIFICATION = (
    "experimental: APK-traced device-resident music upload "
    "(concrete per-SKU AbsNewMusicEffect classes, A3 command-65 "
    "companion, ACK-confirmed); hardware-unproven; no music "
    "selector/sensitivity/readback claimed; basic controls keep "
    "catalogue grammar only"
)
MODEL_PROFILES["H6057"] = ModelProfile(
    "H6057 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    status_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static", "music"}),
    outbound_transform=transform_legacy_generic_rgb_raw_brightness,
    supports_rgb=True,
    whole_device_mask=0x7FFF,
    connection_idle_timeout=3.0,
    boolean_controls=frozenset({"light_switch"}),
    device_music_effects=("yuedong", "jiezou", "nengliang", "pinpu",
                          "caihui", "guangbo", "pugongying"),
    support_qualification=_DEVICE_MUSIC_QUALIFICATION + (
        "; light_switch from LightSwitchH6057Controller "
        "(33 30 / AA 30 verified readback)"),
)
MODEL_PROFILES["H6078"] = ModelProfile(
    "H6078 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static", "music"}),
    outbound_transform=transform_legacy_generic_rgb_raw_brightness,
    supports_rgb=True,
    whole_device_mask=0x7FFF,
    connection_idle_timeout=3.0,
    device_music_effects=("yuedong", "pinpu", "caihui", "jiaoti", "liusha"),
    support_qualification=_DEVICE_MUSIC_QUALIFICATION,
)
MODEL_PROFILES["H7033"] = ModelProfile(
    "H7033 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static", "music"}),
    outbound_transform=transform_legacy_generic_rgb_raw_brightness,
    supports_rgb=True,
    whole_device_mask=0x7FFF,
    connection_idle_timeout=3.0,
    device_music_effects=("tanqiu", "jianshan"),
    support_qualification=_DEVICE_MUSIC_QUALIFICATION,
)
MODEL_PROFILES["H7037"] = ModelProfile(
    "H7037 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static", "music"}),
    outbound_transform=transform_legacy_generic_rgb_raw_brightness,
    supports_rgb=True,
    whole_device_mask=0x7FFF,
    connection_idle_timeout=3.0,
    device_music_effects=("shanshuo", "chuansuo"),
    support_qualification=_DEVICE_MUSIC_QUALIFICATION,
)
MODEL_PROFILES["H610B"] = ModelProfile(
    "H610B Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static", "music"}),
    outbound_transform=transform_legacy_generic_rgb_raw_brightness,
    supports_rgb=True,
    whole_device_mask=0x7FFF,
    connection_idle_timeout=3.0,
    device_music_effects=("dangyang",),
    support_qualification=_DEVICE_MUSIC_QUALIFICATION,
)
# ---------------------------------------------------------------------------
# Batch 5 omitted-set investigation profiles (2026-12-13).
# Exact generated rows from govee-ble-local 1.10.0 via the uncle
# investigation (MIT, Brady Woods; LICENSE.govee-ble-local-MIT).
# Registry + per-row overrides: omitted_investigation.py.
# EXPERIMENTAL, hardware-unproven; write-only optimistic
# acquisition (no status grammar claimed), no scenes (no per-SKU
# catalogue), no music/effect/gradual.  R1741 is modelled, not
# app-traced.  Pact/firmware overrides apply in device_profile.
# ---------------------------------------------------------------------------

def _omitted_qualification(sku: str) -> str:
    from .omitted_investigation import OMITTED_EXACT_33

    row = OMITTED_EXACT_33[sku]
    tier = "modelled, not app-traced" if row.support == "modelled" \
        else "app-traced"
    text = (
        f"experimental: govee-ble-local 1.10.0 generated route "
        f"({tier}, goods{row.goods_type} {row.family}, pacts "
        f"{'/'.join(f'{a},{b}' for a, b in row.pacts)}); "
        "hardware-unproven; no scenes/music claimed"
        + ("; gradual switch wired experimental (33 A3 write + "
           "AA A3 readback), other status not claimed"
           if sku in {"R2A80", "R2A81"}
           else "; no status claimed"))
    return f"{text}; {row.partial}" if row.partial else text


MODEL_PROFILES["R1501"] = ModelProfile(
    "R1501 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R1501"),
)
MODEL_PROFILES["R14C2"] = ModelProfile(
    "R14C2 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R14C2"),
)
MODEL_PROFILES["R14C0"] = ModelProfile(
    "R14C0 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R14C0"),
)
MODEL_PROFILES["R14A1"] = ModelProfile(
    "R14A1 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R14A1"),
)
MODEL_PROFILES["R14C1"] = ModelProfile(
    "R14C1 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R14C1"),
)
MODEL_PROFILES["R1401"] = ModelProfile(
    "R1401 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R1401"),
)
MODEL_PROFILES["R14B1"] = ModelProfile(
    "R14B1 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R14B1"),
)
MODEL_PROFILES["H14B1"] = ModelProfile(
    "H14B1 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("H14B1"),
)
MODEL_PROFILES["R6842"] = ModelProfile(
    "R6842 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H600A",
    command_operations=frozenset({"power", "brightness", "static"}),
    outbound_transform=transform_legacy_0d_percent_brightness,
    supports_rgb=True,
    supports_color_temperature=False,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R6842"),
)
MODEL_PROFILES["R617G"] = ModelProfile(
    "R617G Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0x7fff,
    segment_count=15,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=False,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R617G"),
)
MODEL_PROFILES["H617G"] = ModelProfile(
    "H617G Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0x7fff,
    segment_count=15,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=False,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("H617G"),
)
MODEL_PROFILES["R618D"] = ModelProfile(
    "R618D Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0x7fff,
    segment_count=15,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=False,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R618D"),
)
MODEL_PROFILES["R1741"] = ModelProfile(
    "R1741 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0xff,
    segment_count=8,
    segment_group_size=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=False,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R1741"),
)
MODEL_PROFILES["R6861"] = ModelProfile(
    "R6861 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0x3ff,
    segment_count=10,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R6861"),
)
MODEL_PROFILES["R2A80"] = ModelProfile(
    "R2A80 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    # Gradual only: exact row capability "gradual" (goods327
    # pact_h6099) + traced GradualChangeBleWifiController
    # (33 A3 write, AA A3 read, valid[0]).  status_grammar exists
    # solely so that boolean readback parses; read_domains stays
    # empty, so no power/brightness/segment status is claimed.
    # Exact-pact restriction strips both (F3).
    status_grammar="H617A",
    boolean_controls=frozenset({"gradual"}),
    segment_brightness_groups=((0, 1, 2), (3, 4, 5, 6),
                               (7, 8, 9), (10, 11, 12, 13)),
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0x3fff,
    segment_count=14,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R2A80"),
)
MODEL_PROFILES["R2A81"] = ModelProfile(
    "R2A81 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    # Gradual only: exact row capability "gradual" (goods327
    # pact_h6099) + traced GradualChangeBleWifiController
    # (33 A3 write, AA A3 read, valid[0]).  status_grammar exists
    # solely so that boolean readback parses; read_domains stays
    # empty, so no power/brightness/segment status is claimed.
    # Exact-pact restriction strips both (F3).
    status_grammar="H617A",
    boolean_controls=frozenset({"gradual"}),
    segment_brightness_groups=((0, 1, 2), (3, 4, 5, 6),
                               (7, 8, 9), (10, 11, 12, 13)),
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0x3fff,
    segment_count=14,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R2A81"),
)
MODEL_PROFILES["B7080"] = ModelProfile(
    "B7080 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0xf,
    segment_count=4,
    segment_group_size=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("B7080"),
)
MODEL_PROFILES["B7081"] = ModelProfile(
    "B7081 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0xff,
    segment_count=8,
    segment_group_size=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("B7081"),
)
MODEL_PROFILES["B7082"] = ModelProfile(
    "B7082 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0x3f,
    segment_count=6,
    segment_group_size=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("B7082"),
)
MODEL_PROFILES["R707B"] = ModelProfile(
    "R707B Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0x1ff,
    segment_count=9,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R707B"),
)
MODEL_PROFILES["R707C"] = ModelProfile(
    "R707C Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0xfff,
    segment_count=12,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("R707C"),
)
MODEL_PROFILES["H3700"] = ModelProfile(
    "H3700 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    whole_device_mask=0xf,
    segment_count=4,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("H3700"),
)
MODEL_PROFILES["H3010"] = ModelProfile(
    "H3010 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H7020",
    command_operations=frozenset({"power", "brightness"}),
    supports_rgb=False,
    supports_color_temperature=False,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("H3010"),
)
MODEL_PROFILES["H3011"] = ModelProfile(
    "H3011 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H7020",
    command_operations=frozenset({"power", "brightness"}),
    supports_rgb=False,
    supports_color_temperature=False,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("H3011"),
)
MODEL_PROFILES["H3012"] = ModelProfile(
    "H3012 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H7020",
    command_operations=frozenset({"power", "brightness"}),
    supports_rgb=False,
    supports_color_temperature=False,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("H3012"),
)
MODEL_PROFILES["H3013"] = ModelProfile(
    "H3013 Govee Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H7020",
    command_operations=frozenset({"power", "brightness"}),
    supports_rgb=False,
    supports_color_temperature=False,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    whole_device_mask=1,
    connection_idle_timeout=3.0,
    support_qualification=_omitted_qualification("H3013"),
)

# F3 exact-pact admission (2026-12-13 review): these rows are
# evidenced only at their registry pact(s).  Marking them
# pact-dependent makes the coordinator re-resolve the profile
# from the advertised pact; device_profile() below serves the
# full row only at a positively advertised supported pact and a
# no-write restricted profile for unknown/partial/unsupported
# pact identities (the R16D0 model).  No generic
# power/brightness sibling fallback is evidenced for these rows.
from .omitted_investigation import OMITTED_EXACT_33 as _OMITTED_EXACT_33

_OMITTED_EXACT_LIGHT_MODELS = frozenset(
    sku for sku, row in _OMITTED_EXACT_33.items()
    if row.wired and sku in MODEL_PROFILES)
for _exact_sku in _OMITTED_EXACT_LIGHT_MODELS:
    MODEL_PROFILES[_exact_sku] = replace(
        MODEL_PROFILES[_exact_sku], profile_pact_dependent=True)
del _exact_sku
# ---------------------------------------------------------------------------
# Batch 1 richer light profiles (2026-12-13) — teh-hippo/ha-govee-led-ble
# @7a9b07ae2d57, MIT (see LICENSE.teh-hippo-MIT). Explicit per-SKU rows
# replacing the generic catalogue-derived rows for these models. Only
# features hippo evidences for the exact SKU are ported; every profile
# is EXPERIMENTAL unless this repo already marks it SUPPORTED with a
# stated basis (none in this block). Partial rows leave the missing
# grammar fields as None so the unevidenced features stay refused:
# status/effect/music/setting grammars that exist only as hippo .ksy
# specs are NOT named here. Whole-device masks follow the repo's
# established (1 << segment_count) - 1 pattern (H617A 15 -> 0x7FFF,
# H61F5 10 -> 0x03FF, H7020 30 -> 0x3FFFFFFF, H6072 8 -> 0xFF).
# ---------------------------------------------------------------------------

# H1A43 scene allow-list: the shipped H1A43.json catalogue codes minus
# hippo's excluded_scene_codes {42, 43} (both codes are in the catalogue).
# scene_codes gates both scenes.py lookups and adapter scene frames.
_H1A43_SCENE_CODES = frozenset({
        3, 15, 22, 12026, 12027, 12028, 12029, 12030, 12031, 12032,
        12033, 12034, 12035, 12036, 12037, 12038, 12039, 12040, 12041, 12042,
        12043, 12044, 12045, 12046, 12047, 12048, 12049, 12050, 12051, 12052,
        12053, 12054, 12055, 12056, 12057, 12058, 12059, 12060, 12061, 12062,
        12063, 12064, 12065, 12066, 12067, 12068, 12069, 12070, 12071, 12072,
        12073, 12074, 12075, 12076, 12077, 12078, 12079, 12080, 12081, 12082,
        12083, 12084, 12085, 12086, 12087, 12088, 12089, 12090, 12660, 12661,
        12662, 12663, 12664, 12665, 12666, 12667, 12668, 12669, 12670, 12671,
        12672, 12673, 12674, 12675, 12676, 12677, 12678, 12679, 12680, 12681,
        12682, 12683, 12684, 12685, 12686, 12687, 12688, 12689, 12690, 12691,
        12692, 12693, 12694, 12695, 12696, 12697, 12698, 12699, 12700, 12701,
        12702, 12704, 12705, 12706, 12707, 12708, 12709, 12710, 12711, 12712,
        12713, 12714, 12715, 12716, 12717, 12718, 12719, 12720, 12721, 12722,
        12723, 12724, 12725, 12726, 12727, 12728, 12729, 12730, 12731, 12732,
        12733, 12734, 12735, 12736, 12737, 12738, 12739, 12740, 12741, 12742,
        12807, 12808, 33898, 33899, 33900, 33901, 33902, 33903, 33904,
    })

MODEL_PROFILES["H6127"] = ModelProfile(
    "H6127 DreamColor LED Strip",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=634,
    command_grammar="H617A",
    command_ack_grammar="H6125",
    status_grammar="H6125",
    effect_grammar="H617A",
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    profile_pact_dependent=True,
    colour_mode_query_selector=1,
    read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
            ReadDomain.FIRMWARE,
            ReadDomain.HARDWARE,
            ReadDomain.SEGMENTS,
        }
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER}),
    supports_rgb=True,
    supports_color_temperature=True,
    static_readback_kelvin=True,
    static_readback_zero_kelvin_is_rgb=True,
    static_readback_gradual=True,
    physical_ic_count=50,
    whole_device_mask=0x7FFF,
    segment_count=15,
    segment_group_size=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    supports_scenes=True,
    scene_catalogue_sku="H6127",
    local_scenes=(
        (0, "Sunrise"),
        (1, "Sunset"),
        (4, "Film"),
        (5, "Date"),
        (7, "Romantic"),
        (8, "Blinking"),
        (9, "Candle"),
        (15, "Snow"),
    ),
    supports_custom_effects=True,
    supports_multi_layered_effects=True,
    supports_advanced_effects=True,
    advanced_diy_selector=402,
    a1_diy_selector=0xFE,
    diy_requires_upload_ack=True,
    effect_readback="diy_code_only",
    music_modes=(
        "energetic",
        "rhythm",
        "spectrum",
        "rolling",
        "separation",
        "hopping",
        "piano_keys",
        "fountain",
        "day_and_night",
        "bloom",
        "shiny",
    ),
    music_variants=H6127_MUSIC_VARIANTS,
    supports_music_color=True,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    music_params_require_activation=True,
    boolean_controls=frozenset({"gradual"}),
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H61E5"] = ModelProfile(
    "H61E5 COB Strip Light Pro",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=731,
    command_grammar="H617A",
    status_grammar="H61F5",
    effect_grammar="H617A",
    music_grammar="H61F5",
    profile_pact_dependent=True,
    segment_colour_mode_ambiguous=True,
    static_readback_gradual=True,
    read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
            ReadDomain.FIRMWARE,
            ReadDomain.HARDWARE,
            ReadDomain.SUBORDINATE_20,
            ReadDomain.SUBORDINATE_21,
            ReadDomain.PHYSICAL_IC_COUNT,
            ReadDomain.SEGMENTS,
        }
    ),
    setup_required_read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
        }
    ),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    supports_custom_effects=True,
    supports_scenes=True,
    music_modes=(
        "energetic",
        "rhythm",
        "spectrum",
        "rolling",
        "separation",
        "hopping",
        "piano_keys",
        "fountain",
        "day_and_night",
        "bloom",
        "shiny",
    ),
    music_variants=H61E5_MUSIC_VARIANTS,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    music_params_require_activation=True,
    supports_music_color=True,
    supports_advanced_effects=True,
    supports_multi_layered_effects=True,
    effect_workflows=frozenset({"native_scenes", "painted", "single", "multi", "native_music", "advanced"}),
    physical_ic_count=36,
    # 36 IC over 12 segments, same IC-per-segment arithmetic as H61F5 (50/10=5).
    ic_per_segment=3,
    whole_device_mask=0x0FFF,
    segment_count=12,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    # Hippo evidences segment CT False for H61E5 (unlike H61F5's True).
    supports_segment_color_temperature=False,
    scene_catalogue_sku="H61E5",
    diy_requires_upload_ack=True,
    effect_readback="diy_code_only",
    boolean_controls=frozenset({"gradual"}),
)

MODEL_PROFILES["H7029"] = ModelProfile(
    "H7029 LED Bulb String Lights",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=777,
    profile_pact_dependent=True,
    command_grammar="H7020",
    status_grammar="H7020",
    colour_mode_query_selector=1,
    effect_grammar="H617A",
    command_operations=frozenset(
        {"power", "brightness", "static", "configured_strings", "scene", "diy", "effect_upload"}
    ),
    read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
            ReadDomain.FIRMWARE,
            ReadDomain.HARDWARE,
            ReadDomain.CONFIGURED_STRINGS,
            ReadDomain.SEGMENTS,
        }
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER}),
    supports_rgb=True,
    supports_color_temperature=True,
    segment_count=8,
    segment_group_size=3,
    configured_string_counts=(8, 16, 23, 24),
    bulbs_per_string=1,
    segment_colour_mode_ambiguous=True,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    static_readback_kelvin=True,
    static_readback_zero_kelvin_is_rgb=True,
    supports_custom_effects=True,
    supports_advanced_effects=True,
    supports_scenes=True,
    supports_multi_layered_effects=True,
    scene_catalogue_sku="H7029",
    diy_requires_upload_ack=True,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
    whole_device_mask=0xFF,
    # No music in hippo: music_modes stays empty, music stays refused.
    support_qualification=(
        "experimental: configured-count values 8/16/23/24 come from "
        "the speculative teh-hippo h7020 .ksy grammar shared with "
        "H7020; they are authorised only for this profile's "
        "configured_string_counts, never family-wide"
    ),
)

MODEL_PROFILES["H70C2"] = ModelProfile(
    "H70C2 Christmas String Lights",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=795,
    command_grammar="H617A",
    status_grammar="H617A",
    effect_grammar="H617A",
    colour_mode_query_selector=1,
    read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
            ReadDomain.FIRMWARE,
            ReadDomain.HARDWARE,
            ReadDomain.SEGMENTS,
        }
    ),
    setup_required_read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
        }
    ),
    supports_rgb=True,
    # RGB only: hippo sets no colour temperature for H70C2.
    supports_custom_effects=True,
    supports_scenes=True,
    supports_advanced_effects=True,
    supports_multi_layered_effects=True,
    scene_catalogue_sku="H70C2",
    physical_ic_count=200,
    whole_device_mask=0x7FFF,
    segment_count=15,
    segment_group_size=3,
    segment_colour_mode_ambiguous=True,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    static_readback_zero_kelvin_is_rgb=True,
    diy_requires_upload_ack=True,
    effect_retry_after_upload=False,
    effect_readback="diy_code_only",
    music_modes=(
        "energetic",
        "rhythm",
        "spectrum",
        "rolling",
        "separation",
        "hopping",
        "piano_keys",
        "fountain",
        "day_and_night",
        "bloom",
        "shiny",
    ),
    music_variants=H617A_MUSIC_VARIANTS,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    music_retry_after_upload=False,
    music_params_require_activation=True,
    supports_music_color=True,
    connection_idle_timeout=3.0,
)

# --- Partial ports: base commands/scenes portable, status/effect/music/
# --- setting grammars blocked on named missing grammars (see report).
# --- No status_grammar means no read_domains, no boolean_controls and
# --- no static-readback flags: those features stay refused, not assumed.

MODEL_PROFILES["H1A43"] = ModelProfile(
    "H1A43 LED Strip Light 2",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=835,
    command_grammar="H617A",
    effect_grammar="H617A",
    music_grammar="H1A42",
    # BLOCKED: status H1A43 (hippo h1a43_status_reply.ksy, Pact 1/3,
    # 20 ICs, 15 segment records) has no repo equivalent; status
    # readback stays refused. No read_domains / boolean_controls.
    # command_operations is set explicitly (the H617A op set minus
    # unevidenced "limit") so the adapter's scene_codes gate fires
    # on raw scene frames, not only in scene selection.
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "music", "effect_upload"}),
    segment_colour_mode_ambiguous=True,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    supports_scenes=True,
    scene_catalogue_sku="H1A43",
    scene_codes=_H1A43_SCENE_CODES,
    effect_workflows=frozenset({"native_scenes", "native_music"}),
    # Music: only the 8 modes the repo's H1A42 codebook evidences
    # (rhythm/spectrum/energetic/rolling/splash/spring/ripple/orbit).
    # Hippo lists 16; separation/hopping/piano_keys/fountain/
    # day_and_night/bloom/shiny/meteor need the wider H1A42 music-write
    # enum (hippo h1a42_music_write.ksy) this repo does not have yet.
    music_modes=(
        "rhythm",
        "spectrum",
        "energetic",
        "rolling",
        "splash",
        "spring",
        "ripple",
        "orbit",
    ),
    music_variants=H1A42_MUSIC_VARIANTS,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    music_params_require_activation=True,
    supports_music_color=True,
    physical_ic_count=20,
    whole_device_mask=0x7FFF,
    segment_count=15,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
)

MODEL_PROFILES["H6020"] = ModelProfile(
    "H6020 Table Lamp 2 Pro x Sound by JBL",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=839,
    command_grammar="H617A",
    command_ack_grammar="H60A6",
    # BLOCKED: status H6020 (committed hippo .ksy, exact-SKU readback)
    # and effect H6020 (native codec h6020-stock-scenes, 0x50 marker)
    # have no repo equivalent; status/effect readback and effect
    # upload stay refused. No music in hippo.
    command_operations=frozenset({"power", "brightness", "static", "scene"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2200,
    max_color_temp_kelvin=6500,
    whole_device_mask=0x3F,
    segment_count=6,
    segment_group_size=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_scenes=True,
    scene_catalogue_sku="H6020",
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H60B2"] = ModelProfile(
    "H60B2 Tree Floor Lamp",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=603,
    command_grammar="H617A",
    command_ack_grammar="H617A",
    # BLOCKED: status H60B2, effect H60B2 (codec h60b2-palette),
    # music H60B2 (h60b2_music_write.ksy) and setting H60B2
    # (h60b2_control.ksy) have no repo equivalent; those features
    # stay refused. Light-source booleans and legacy-encryption
    # gating have no repo field and are not guessed.
    command_operations=frozenset({"power", "brightness", "static", "scene"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    whole_device_mask=0x7,
    segment_count=3,
    segment_group_size=3,
    physical_ic_count=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    segment_colour_mode_ambiguous=True,
    supports_scenes=True,
    scene_catalogue_sku="H60B2",
)

MODEL_PROFILES["H6117"] = ModelProfile(
    "H6117 LED Strip",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=537,
    command_grammar="H617A",
    command_ack_grammar="H6125",
    effect_grammar="H617A",
    # BLOCKED: status H6117 (hippo h6117_status_reply.ksy is itself
    # only a "compatibility hypothesis; no identified device replies
    # are available") has no repo equivalent; status readback stays
    # refused. No read_domains / boolean_controls.
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    profile_pact_dependent=True,
    supports_rgb=True,
    supports_color_temperature=True,
    supports_segment_color_temperature=True,
    supports_custom_effects=True,
    supports_scenes=True,
    supports_advanced_effects=True,
    supports_multi_layered_effects=True,
    music_modes=(
        "energetic",
        "rhythm",
        "spectrum",
        "rolling",
        "separation",
        "hopping",
        "piano_keys",
        "fountain",
        "day_and_night",
        "bloom",
        "shiny",
    ),
    music_variants=H6117_MUSIC_VARIANTS,
    supports_music_color=True,
    physical_ic_count=50,
    whole_device_mask=0x7FFF,
    segment_count=15,
    segment_group_size=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    effect_readback="diy_code_only",
    advanced_diy_selector=402,
    diy_requires_upload_ack=True,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    connection_idle_timeout=3.0,
    scene_catalogue_sku="H6117",
)

MODEL_PROFILES["H612A"] = ModelProfile(
    "H612A RGBIC+W Strip Light",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=687,
    command_grammar="H617A",
    command_ack_grammar="H617A",
    effect_grammar="H617A",
    # BLOCKED: status H612A (hippo SPECULATIVE, "No complete owner
    # capture is available yet") and extended static H612A (hippo
    # _EXTENDED_STATIC_ROOTS; this repo has no extended-static
    # support at all) have no repo equivalent; status readback and
    # extended static stay refused. Power-on behaviour stays refused:
    # the repo builder only supports setting grammars H60A6/H6097.
    profile_pact_dependent=True,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    segment_colour_mode_ambiguous=True,
    physical_ic_count=20,
    whole_device_mask=0x03FF,
    segment_count=10,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_scenes=True,
    supports_custom_effects=True,
    supports_advanced_effects=True,
    supports_multi_layered_effects=True,
    scene_catalogue_sku="H612A",
    advanced_scene_carrier=(29884, 41599),
    advanced_diy_selector=402,
    diy_requires_upload_ack=True,
    effect_retry_after_upload=False,
    music_modes=(
        "energetic",
        "rhythm",
        "spectrum",
        "rolling",
        "separation",
        "hopping",
        "piano_keys",
        "fountain",
        "day_and_night",
        "bloom",
        "shiny",
    ),
    music_variants=H617A_MUSIC_VARIANTS,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    music_retry_after_upload=False,
    music_params_require_activation=True,
    supports_music_color=True,
    connection_idle_timeout=3.0,
    effect_readback="diy_code_only",
)

MODEL_PROFILES["H618A"] = ModelProfile(
    "H618A RGBIC Strip Lights",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=690,
    command_grammar="H617A",
    command_ack_grammar="H617A",
    effect_grammar="H617A",
    # BLOCKED: status H618A (hippo SPECULATIVE, Pacts 2/1+3/1, plus
    # -pact3/-legacy status variants with unresolved revision
    # routing) has no repo equivalent; status readback stays refused.
    # (Hippo's colour_mode_query_selector=1 is not carried: with no
    # status grammar no status queries are built.)
    profile_pact_dependent=True,
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    supports_rgb=True,
    supports_color_temperature=True,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    physical_ic_count=15,
    whole_device_mask=0x7FFF,
    segment_count=15,
    segment_group_size=3,
    supports_scenes=True,
    scene_catalogue_sku="H618A",
    supports_custom_effects=True,
    supports_advanced_effects=True,
    supports_multi_layered_effects=True,
    advanced_diy_selector=402,
    diy_requires_upload_ack=True,
    effect_readback="diy_code_only",
    music_modes=(
        "energetic",
        "rhythm",
        "spectrum",
        "rolling",
        "separation",
        "hopping",
        "piano_keys",
        "fountain",
        "day_and_night",
        "bloom",
        "shiny",
    ),
    music_variants=H618A_MUSIC_VARIANTS,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    music_params_require_activation=True,
    supports_music_color=True,
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H619A"] = ModelProfile(
    "H619A RGBIC Pro Strip",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=567,
    command_grammar="H617A",
    command_ack_grammar="H617A",
    effect_grammar="H617A",
    # BLOCKED: status H619A (hippo SPECULATIVE, "pending owner
    # traffic and hardware confirmation"; -legacy variant also
    # exists) has no repo equivalent; status readback stays refused.
    supports_rgb=True,
    supports_color_temperature=True,
    supports_custom_effects=True,
    supports_scenes=True,
    supports_advanced_effects=True,
    supports_multi_layered_effects=True,
    music_modes=(
        "energetic",
        "rhythm",
        "spectrum",
        "rolling",
        "separation",
        "hopping",
        "piano_keys",
        "fountain",
        "day_and_night",
        "bloom",
        "shiny",
    ),
    music_variants=H619A_MUSIC_VARIANTS,
    music_upload_before_selector=True,
    music_requires_upload_ack=True,
    supports_music_color=True,
    physical_ic_count=20,
    whole_device_mask=0x03FF,
    segment_count=10,
    segment_group_size=3,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    connection_idle_timeout=3.0,
    scene_catalogue_sku="H619A",
    advanced_diy_selector=402,
    diy_requires_upload_ack=True,
    effect_readback="diy_code_only",
)

MODEL_PROFILES["H605C"] = ModelProfile(
    "H605C Envisual TV Backlight T2",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=571,
    command_grammar="H6099",
    effect_grammar="H617A",
    music_grammar="H6199",
    video_grammar="H6199",
    dreamview_grammar="H6199",
    # BLOCKED: status H605C (hippo SPECULATIVE), setting H607C and
    # video H605C-video (h605c_video_command/settings.ksy) have no
    # repo equivalent; status/setting/video-control readback stays
    # refused. Video revision policy "h605c" has no repo value
    # (only None/"H6199") and stays None.
    dreamview_operations=frozenset(
        {
            "replace_group",
            "delete_group",
            "switch_group",
            "member_brightness",
            "same_brightness",
            "member_connect",
            "saturation",
            "video_settings",
            "sound",
        }
    ),
    dreamview_reads=frozenset(
        {
            "switch_group",
            "member_brightness",
            "same_brightness",
            "member_connect",
            "saturation",
            "video_settings",
            "sound",
        }
    ),
    dreamview_max_sub_devices=5,
    dreamview_requires_group_ack=True,
    profile_pact_dependent=True,
    supports_rgb=True,
    supports_installation_direction=True,
    supports_color_temperature=True,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    whole_device_mask=0x3FFF,
    segment_count=14,
    segment_group_size=4,
    supports_custom_effects=True,
    supports_multi_layered_effects=True,
    supports_advanced_effects=True,
    supports_scenes=True,
    scene_catalogue_sku="H605C",
    advanced_scene_carrier=(29884, 41599),
    diy_requires_upload_ack=True,
    effect_retry_after_upload=False,
    music_modes=("energetic", "rhythm", "spectrum", "rolling"),
    music_variants=(
        MusicVariant(0x05, "H605C Energetic short selector", supports_fixed_colour=False),
        MusicVariant(0x03, "H605C Rhythm selector with style and colour", supports_style=True),
        MusicVariant(0x04, "H605C Spectrum selector with colour"),
        MusicVariant(0x06, "H605C Rolling selector with colour"),
    ),
    supports_music_color=True,
    supports_video_mode=True,
    video_modes=("movie", "game"),
    supports_video_capture_region=True,
    supports_video_saturation=True,
    video_saturation_min=1,
    supports_video_sound_effects=True,
    supports_white_balance=True,
    supports_white_balance_readback=True,
    video_white_balance_default=13,
    video_white_balance_max=25,
video_white_balance_calibration=(
            (5, 21), (5, 18), (6, 18), (6, 15), (7, 13),
            (7, 10), (8, 8), (9, 5), (10, 8), (10, 6),
            (11, 6), (12, 7), (12, 6), (13, 5), (13, 3),
            (14, 5), (14, 3), (15, 4), (15, 3), (16, 5),
            (16, 4), (16, 3), (18, 6), (18, 4), (21, 5),
        ),
    video_brightness_zones=("left", "top", "right", "bottom"),
    supports_relative_brightness=True,
    # Of hippo's six video firmware conditions only the single
    # blank_screen condition is expressible here (one condition per
    # control; whole_relative_brightness is not a repo control).
    # The relative_brightness / whole_relative_brightness gates are
    # recorded unported in the batch report, not silently dropped.
    video_firmware_conditions=(VideoFirmwareCondition("blank_screen", "subordinate_21_version", "1.00.08"),),
    supports_blank_screen=True,
    default_effect_families_override=frozenset({EFFECT_FAMILY_VIDEO}),
    effect_readback="diy_code_only",
)

MODEL_PROFILES["H8604"] = ModelProfile(
    "H8604 Smart AI Sync Box",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=688,
    command_grammar="H6099",
    effect_grammar="H6099",
    video_grammar="H6099",
    dreamview_grammar="H6099",
    # BLOCKED: status H8604 (hippo SPECULATIVE, revs 1-3), setting
    # H8604 (h8604_settings.ksy) and music H8604
    # (h8604_music_write.ksy, own music-write grammar) have no repo
    # equivalent; status/setting/music stay refused. HDMI inputs,
    # video colour calibration, video sensitivity and the hdmi blank
    # screen representation have no repo fields and are not claimed.
    # Video firmware conditions name controls outside the repo's
    # allowed set (color_calibration_red / saturation_register).
    dreamview_operations=frozenset(
        {
            "replace_group",
            "delete_group",
            "switch_group",
            "member_brightness",
            "same_brightness",
            "member_connect",
            "saturation",
            "video_settings",
            "sound",
        }
    ),
    dreamview_reads=frozenset(
        {
            "switch_group",
            "member_brightness",
            "same_brightness",
            "member_connect",
            "saturation",
            "video_settings",
            "sound",
        }
    ),
    dreamview_max_sub_devices=10,
    profile_pact_dependent=True,
    supports_installation_direction=True,
    supports_rgb=True,
    supports_color_temperature=True,
    supports_scenes=True,
    supports_custom_effects=True,
    supports_multi_layered_effects=True,
    supports_advanced_effects=True,
    scene_catalogue_sku="H8604",
    advanced_scene_carrier=(29884, 41599),
    diy_requires_upload_ack=True,
    effect_retry_after_upload=False,
    supports_video_mode=True,
    video_modes=("movie",),
    supports_video_capture_region=True,
    supports_video_saturation=True,
    video_saturation_min=1,
    supports_video_sound_effects=True,
    video_brightness_zones=("left", "top", "right", "bottom"),
    supports_relative_brightness=True,
    supports_blank_screen=True,
    supports_black_border=True,
    physical_ic_count=90,
    whole_device_mask=0x3FFF,
    segment_count=14,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    effect_readback="diy_code_only",
)

MODEL_PROFILES["H6093"] = ModelProfile(
    "H6093 Star Light Projector (Aurora)",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=623,
    command_grammar="H600A",
    command_ack_grammar="H600A",
    # BLOCKED: status H6093 (hippo SPECULATIVE, partial), effect
    # H6093 (native codec h6093-projector), setting H6093 and the
    # entire projector side (projector_grammar, 18 local sounds,
    # aurora/coarse/fine/stars light sources) have no repo
    # equivalent; status/effect/projector stay refused. No music in
    # hippo (music_modes=()).
    command_operations=frozenset({"power", "brightness", "static", "scene"}),
    supports_rgb=True,
    supports_color_temperature=True,
    # Colour-temperature range kept at the H600A static parser's
    # evidenced 2700-6500 / 100 K table (light_commands.py); hippo's
    # 2000-9000 claim for this SKU is recorded unproven, not widened.
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    # Builder rejects off-grid Kelvin; do not advertise a 1 K step
    # until the H6093 CT builder is evidenced (deep re-check 2026-12-14).
    color_temp_step_kelvin=100,
    whole_device_mask=1,
    supports_scenes=True,
    scene_catalogue_sku="H6093",
    # Hippo IDLE_TIMEOUT_BULB (1.5 s), as for the H600A whole-bulb path.
    connection_idle_timeout=1.5,
)

# --- Worker-a H6181-family wiring (2026-12-13) ---------------------------
# H6138/H6139/H6159/H6182: the four Batch 1-blocked SKUs on hippo's
# H6181 grammar family (teh-hippo/ha-govee-led-ble@7a9b07a, MIT).
# The pure-Python protocol module (h6181_protocol.py, batch 1) is now
# wired into the adapter (generated_protocol_adapter.py), status
# parsing (coordinator_status.py), notifications and expectations, and
# these profiles. Every profile is EXPERIMENTAL: hippo's .ksy specs are
# SPECULATIVE ("awaiting recorded device traffic") and no owner traffic
# has qualified any revision — owner qualification is still the user's
# step, not claimed here. Hippo-only fields with no repo counterpart
# are dropped and recorded in worker-a-REPORT.md (requires_qualified_
# identity, requires_pact_confirmation, reconciles_marker_pact,
# original_controller_name_prefix/revision, scene_command_versions,
# authored_palette_scene_selector, music_readback_ambiguous,
# static_readback_kelvin_suppresses_rgb, effect/scene identity fields).
# Deliberately NOT wired, although hippo sets them:
# - effect_grammar / effect_upload / diy_upload_transport: the H6181
#   A3 effect/music companion codec (h6181_music_body, h6181_diy_body)
#   has no repo codec, so custom/DIY effect uploads and the music
#   palette upload hippo requires before the selector stay refused;
#   music is selector-only (0x13) and scenes are selector activations.
# - brightness_wire_range: hippo sets none, but APK 7.6.21 qualifies
#   H6138/H6139 (h613839 Sku.getBrightnessRange {6, 254}) and H6159
#   (h6159 Sku range split; BrightnessConfig v2 agrees for all
#   three), so those three encode the 6..254 register and decode
#   readback through it.  H6182's static profile stays unqualified
#   (percent passes through, readback register above 100 rejected,
#   not misread); device_profile() branches it on read hardware:
#   Telink -> 20..254 register, else percent (deep re-check
#   2026-12-14, audit-corrected direction).
# - music_upload_before_selector / music_requires_upload_ack /
#   music_params_require_activation: False here because the companion
#   upload they gate does not exist in this repo.
# The repo's own H6181 SKU profile is UNTOUCHED: it stays the
# Mezzle-verified H600A 0x0D + percent-1..100 subset (SUPPORTED, fw
# 2.03.11). Hippo H6181 (issue 580, H6181-modern status) is a different
# device revision from that subset; do not merge them.
# Kelvin: hippo KELVIN_RANGE_2000_9000; the 100 K step follows hippo's
# shared companion-colour table ("Every colour temperature is a 100 K
# step of the shared companion-colour table", hippo const.py:263).
MODEL_PROFILES["H6138"] = ModelProfile(
    "H6138 RGB LED Strip",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=752,
    command_grammar="H6181",
    command_ack_grammar="H6181",
    status_grammar="H6139",
    outbound_transform=transform_brightness_register_6_254,
    brightness_wire_range=(6, 254),
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "music"}),
    read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER}),
    colour_mode_query_selector=1,
    profile_pact_dependent=True,
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    static_readback_echoes_color=True,
    static_readback_kelvin=True,
    static_readback_zero_kelvin_is_rgb=True,
    whole_device_mask=1,
    supports_scenes=True,
    scene_catalogue_sku="H6138",
    scene_codes=H6181_SELECTOR_SCENE_CODES,
    support_qualification=H6181_FAMILY_QUALIFICATION,
    local_scenes=(
        (4, "Movie"),
        (5, "Date"),
        (7, "Romantic"),
        (8, "Blink"),
        (9, "Candle"),
        (16, "Colour cycle"),
        (10, "Breathe"),
    ),
    music_modes=("dynamic", "soft", "bloom", "radiant"),
    music_variants=H6139_MUSIC_VARIANTS,
    supports_music_color=True,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H6139"] = ModelProfile(
    "H6139 RGB LED Strip",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=705,
    command_grammar="H6181",
    command_ack_grammar="H6181",
    status_grammar="H6139",
    outbound_transform=transform_brightness_register_6_254,
    brightness_wire_range=(6, 254),
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "music"}),
    read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER}),
    colour_mode_query_selector=1,
    profile_pact_dependent=True,
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    static_readback_echoes_color=True,
    static_readback_kelvin=True,
    static_readback_zero_kelvin_is_rgb=True,
    whole_device_mask=1,
    supports_scenes=True,
    scene_catalogue_sku="H6139",
    scene_codes=H6181_SELECTOR_SCENE_CODES,
    support_qualification=H6181_FAMILY_QUALIFICATION,
    local_scenes=(
        (4, "Movie"),
        (5, "Date"),
        (7, "Romantic"),
        (8, "Blink"),
        (9, "Candle"),
        (16, "Colour cycle"),
        (10, "Breathe"),
    ),
    music_modes=("dynamic", "soft", "bloom", "radiant"),
    music_variants=H6139_MUSIC_VARIANTS,
    supports_music_color=True,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H6159"] = ModelProfile(
    "H6159 RGB LED Strip",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=636,
    command_grammar="H6181",
    command_ack_grammar="H6181",
    status_grammar="H6159",
    outbound_transform=transform_brightness_register_6_254,
    brightness_wire_range=(6, 254),
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "music"}),
    read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER}),
    colour_mode_query_selector=1,
    profile_pact_dependent=True,
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    static_readback_echoes_color=True,
    static_readback_kelvin=True,
    static_readback_zero_kelvin_is_rgb=True,
    whole_device_mask=1,
    supports_scenes=True,
    scene_catalogue_sku="H6159",
    scene_codes=H6181_SELECTOR_SCENE_CODES,
    support_qualification=H6181_FAMILY_QUALIFICATION,
    local_scenes=(
        (0, "Sunrise"),
        (1, "Sunset"),
        (4, "Movie"),
        (5, "Date"),
        (7, "Romantic"),
        (8, "Blink"),
        (9, "Candle"),
    ),
    music_modes=("dynamic", "soft", "bloom", "radiant"),
    music_variants=H6159_MUSIC_VARIANTS,
    supports_music_color=True,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H6182"] = ModelProfile(
    "H6182 RGB TV Backlight",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=654,
    command_grammar="H6181",
    command_ack_grammar="H6181",
    status_grammar="H6182-modern",
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "music"}),
    read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER}),
    colour_mode_query_selector=1,
    profile_pact_dependent=True,
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    static_readback_echoes_color=True,
    static_readback_kelvin=True,
    static_readback_zero_kelvin_is_rgb=True,
    whole_device_mask=1,
    supports_scenes=True,
    scene_catalogue_sku="H6182",
    scene_codes=H6181_SELECTOR_SCENE_CODES,
    support_qualification=H6181_FAMILY_QUALIFICATION,
    local_scenes=(
        (4, "Movie"),
        (5, "Date"),
        (9, "Candle"),
        (7, "Romantic"),
        (10, "Breathing"),
        (8, "Blink"),
        (16, "Energetic"),
    ),
    music_modes=("dynamic", "soft", "bloom", "radiant"),
    music_variants=H6182_MUSIC_VARIANTS,
    supports_music_color=True,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
)

# --- Batch-1 grammar-port wiring (2026-12-13) ---------------------------
# H1771/H1AB2/H705A/H607C: teh-hippo/ha-govee-led-ble@7a9b07a (MIT)
# speculative .ksy grammars ported pure-Python in
# speculative_grammar_protocol.py and wired into the adapter, status
# parsing, notifications and expectations.  Hippo marks three of the
# profiles SUPPORTED with confirmation issues; that is hippo's claim,
# not this project's hardware proof, so all four stay EXPERIMENTAL
# with SPECULATIVE_GRAMMAR_PORT_QUALIFICATION.  Deliberately NOT
# wired, although hippo sets them: effect_grammar/native_effect_codec
# and diy_upload_transport (A3 companion codecs h1771_effects /
# h1ab2-accumulation / h607c-zoned have no repo codec), music_modes/
# variants (hippo requires a companion upload before the selector),
# boolean_controls/power-on (native setting writes unqualified),
# H705A configured_strings/refresh_ic installation writes, H607C
# DreamView.  Scene catalogues ship from hippo; scene_codes gates
# activation to scene_type-0 selectors only.
MODEL_PROFILES["H1771"] = ModelProfile(
    "H1771 Wallwash Table Lamp",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=558,
    command_grammar="H1771",
    command_ack_grammar="H617A",
    status_grammar="H1771",
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "effect_upload", "music"}),
    read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE, ReadDomain.SEGMENTS}
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS}),
    colour_mode_query_selector=1,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    static_readback_kelvin=True,
    segment_colour_mode_ambiguous=True,
    segment_count=4,
    segment_group_size=4,
    physical_ic_count=4,
    whole_device_mask=0xF,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    supports_scenes=True,
    scene_catalogue_sku="H1771",
    scene_codes=SPECULATIVE_SELECTOR_SCENE_CODES["H1771"],
    effect_grammar="H1771",
    diy_upload_transport="a3",
    support_qualification=SPECULATIVE_GRAMMAR_PORT_QUALIFICATION,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H1AB2"] = ModelProfile(
    "H1AB2 COB Strip Light 2",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=621,
    command_grammar="H1AB2",
    command_ack_grammar="H617A",
    status_grammar="H1AB2",
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "effect_upload", "music"}),
    read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE,
         ReadDomain.FIRMWARE, ReadDomain.HARDWARE, ReadDomain.SUBORDINATE_20,
         ReadDomain.SUBORDINATE_21, ReadDomain.PHYSICAL_IC_COUNT, ReadDomain.SEGMENTS}
    ),
    setup_required_read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE}
    ),
    colour_mode_query_selector=1,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=1000,
    max_color_temp_kelvin=10000,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    static_readback_kelvin=True,
    static_readback_nonzero_kelvin=True,
    static_readback_gradual=True,
    segment_colour_mode_ambiguous=True,
    segment_count=10,
    segment_group_size=4,
    segment_count_capacity=10,
    segment_count_ic_divisor=1,
    physical_ic_count=50,
    physical_ic_capacity=50,
    whole_device_mask=0x3FF,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    supports_scenes=True,
    scene_catalogue_sku="H1AB2",
    scene_codes=SPECULATIVE_SELECTOR_SCENE_CODES["H1AB2"],
    effect_grammar="H1AB2",
    diy_upload_transport="a3",
    boolean_controls=frozenset({"gradual"}),
    supports_power_on_behaviour=True,
    support_qualification=SPECULATIVE_GRAMMAR_PORT_QUALIFICATION,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H705A"] = ModelProfile(
    "H705A Permanent Outdoor Lights",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=596,
    command_grammar="H705A",
    command_ack_grammar="H705A",
    status_grammar="H705A",
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "effect_upload"}),
    read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE,
         ReadDomain.FIRMWARE, ReadDomain.HARDWARE,
         ReadDomain.PHYSICAL_IC_COUNT, ReadDomain.SEGMENTS}
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.PHYSICAL_IC_COUNT}),
    colour_mode_query_selector=1,
    profile_pact_dependent=True,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2000,
    max_color_temp_kelvin=9000,
    color_temp_step_kelvin=100,
    # h705a_command_write.ksy: Kelvin carries black direct RGB.
    kelvin_direct_rgb=(0, 0, 0),
    kelvin_companion_uses_table=True,
    static_readback_kelvin=True,
    static_readback_zero_kelvin_is_rgb=True,
    static_readback_gradual=True,
    segment_colour_mode_ambiguous=True,
    # Default 3-string geometry (36 IC / 9 sections); capacity is the
    # 9-string installation.  Live count grows only from AA40 reads.
    segment_count=9,
    segment_group_size=4,
    segment_count_capacity=27,
    segment_count_ic_divisor=4,
    physical_ic_count=36,
    physical_ic_capacity=108,
    configured_string_ic_count=12,
    supports_ic_refresh=False,
    whole_device_mask=0x1FF,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=True,
    supports_scenes=True,
    scene_catalogue_sku="H705A",
    scene_codes=SPECULATIVE_SELECTOR_SCENE_CODES["H705A"],
    effect_grammar="H705A",
    diy_upload_transport="a3",
    boolean_controls=frozenset({"gradual"}),
    speculative_setting_writes=frozenset({"configured_strings", "refresh_ic"}),
    support_qualification=SPECULATIVE_GRAMMAR_PORT_QUALIFICATION,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
)

MODEL_PROFILES["H607C"] = ModelProfile(
    "H607C Floor Lamp 2",
    support_quality=SupportQuality.EXPERIMENTAL,
    confirmation_issue=511,
    command_grammar="H607C",
    command_ack_grammar="H607C",
    status_grammar="H607C",
    command_operations=frozenset({"power", "brightness", "static", "scene", "diy", "effect_upload"}),
    read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.COLOUR_MODE,
         ReadDomain.SEGMENTS, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}
    ),
    setup_required_read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS}),
    colour_mode_query_selector=1,
    profile_pact_dependent=True,
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2200,
    max_color_temp_kelvin=6500,
    color_temp_step_kelvin=100,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    static_readback_kelvin=True,
    static_readback_zero_kelvin_is_rgb=True,
    segment_count=13,
    segment_group_size=4,
    native_zones=(("pole", 8, 144), ("base", 5, 30)),
    physical_ic_count=144,
    whole_device_mask=0x1FFF,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    # Hippo H607C does not declare segment colour temperature.
    supports_segment_color_temperature=False,
    segment_colour_mode_ambiguous=True,
    supports_scenes=True,
    scene_catalogue_sku="H607C",
    scene_codes=SPECULATIVE_SELECTOR_SCENE_CODES["H607C"],
    effect_grammar="H607C",
    diy_upload_transport="a3",
    boolean_controls=frozenset({"gradual"}),
    supports_power_on_behaviour=True,
    speculative_setting_writes=frozenset({"zone_enable"}),
    support_qualification=SPECULATIVE_GRAMMAR_PORT_QUALIFICATION,
    effect_readback="diy_code_only",
    connection_idle_timeout=3.0,
)

# --- Batch 5 qualification (v0.6.8, 2026-12-13) ---------------------------
# The 374 catalogue rows owned by this batch (Queue work_track
# QUALIFY_BASIC_GRAMMAR_AND_PORT_APPLICABLE_APK_FEATURES; the other
# 22 catalogue rows belonged to the richer-profile worker at batch
# time — Batch 1 has since ported 14 of them to explicit profiles,
# worker-a (2026-12-13) has since ported 4 more (H6138/H6139/H6159/
# H6182, H6181 family), and 4 remain catalogue-derived) were each
# checked against the supplied evidence and are basic-confirmed:
# this generic row is their whole BLE profile.  No new explicit
# profile was added, because no accepted source evidences more for
# any of these exact SKUs over BLE:
# - Details JSON: all 374 declared_light_profile rows are identical
#   except `name` (power/brightness/static, RGB only, segment 0,
#   no music/scenes/CT/status/DreamView).
# - APK scope inventory: all 374 are "APK membership only; not
#   protocol/live-support/hardware proof"; the 31 rgbic.json members
#   are catalogue membership, not a BLE segment frame.
# - teh-hippo/ha-govee-led-ble 8.0.0-rc.77: none of the 374 appears
#   in its const.py or README model table; no scene catalogue ships
#   for any of them; none has an explicit MODEL_PROFILES entry.
# - LAN is a separate transport: govee-local-api declares Kelvin for
#   223, scenes for 216 and segments for 58 of the 374, already
#   consumed per SKU by lan_coordinator.py via the dependency.  LAN
#   capability data is not BLE frame evidence and was not copied
#   into any BLE profile.  Per-SKU BLE acceptance remains
#   hardware-unverified (separate track, not a qualification block).
# Pinned by tests/test_basic_qualification_v068.py (374 checked /
# 374 basic-confirmed / 0 newly featured / 0 still-blocked).
# --- End Batch 5 qualification -------------------------------------------

# H1232/H1252 ceiling lights (lasswellt issue #223, MIT): explicit
# experimental profiles.  Whole-light power/brightness/static keep
# the catalogue-basic grammar claim only; the evidenced additions
# are the 17-segment masked frames (ring bits 0-15, panel bit 16),
# plus H1252 masked Kelvin (2700-6500) and main/ring zone switches.
# No status/readback grammar is evidenced, so segment/zone state is
# optimistic/unconfirmed and never presented as observed.
def _ceiling_outbound_transform(packet: bytes) -> bytes:
    # Native ceiling frames pass through untouched; the legacy
    # generic transform would rewrite 33 05 15 .. into 33 05 02 ..
    # and destroy the segment mask.  Whole-light catalogue-basic
    # frames keep the legacy transform exactly as before.
    from .community_ports_protocol import is_ceiling_native_frame

    if is_ceiling_native_frame(packet, zone_switches=True):
        return packet
    return transform_legacy_generic_rgb_raw_brightness(packet)


for _ceiling_model, _ceiling_ct in (("H1232", False), ("H1252", True)):
    MODEL_PROFILES[_ceiling_model] = ModelProfile(
        f"{_ceiling_model} Govee Ceiling Light",
        support_quality=SupportQuality.EXPERIMENTAL,
        command_grammar="H617A",
        command_operations=frozenset({"power", "brightness", "static"}),
        outbound_transform=_ceiling_outbound_transform,
        supports_rgb=True,
        supports_color_temperature=_ceiling_ct,
        min_color_temp_kelvin=2700,
        max_color_temp_kelvin=6500,
        supports_ceiling_zone_frames=True,
        supports_ceiling_zone_switches=_ceiling_ct,
        whole_device_mask=0x1FFFF,
        segment_count=17,
        segment_group_size=17,
        supports_segment_writes=True,
        supports_segment_brightness=True,
        supports_segment_color_temperature=_ceiling_ct,
        connection_idle_timeout=3.0,
    )
del _ceiling_model, _ceiling_ct

# R16D0 (investigation batch 1, 2026-12-13): exact Brady-Woods
# govee-ble-local 1.8.0 generated row -- family straightfloorlamp,
# goods type 69, support tier app_traced (EXPERIMENTAL here, not
# hardware-verified), admitted only at positively advertised pact
# (2,1) via device_profile() below; an unknown or (1,1) pact gets
# the restricted profile because the app serves goods 69 at (1,1)
# on a path this row does not.  No encryption, no account lock, no
# connect writes, AA01 power heartbeat, AC status read of
# [color_group, gradual] (bulk_status_grammar="R16D0"), firmware
# device-info reads.  7 segments (catalogue ic=14 is NOT the count),
# whole mask 0x7F, 4-byte colour-group records, h60a6 kelvin_tint
# with the rgb_white slot, CCT 2700-6500 K, brightness 1-100 %,
# segment brightness yes, segment CCT no.  Scenes/music/effects
# stay off: the exact R16D0 scene catalogue is still missing and
# the H6076 catalogue/profile is never borrowed.  See
# r16d0_protocol.py for provenance/hashes; 1.10.0-only session
# semantics (sync-time, sleep/wake, heartbeat re-read) are not
# mixed into this 1.8.0 row.
_R16D0_PROFILE = ModelProfile(
    "R16D0 Straight Floor Lamp",
    support_quality=SupportQuality.EXPERIMENTAL,
    command_grammar="H617A",
    command_operations=frozenset({"power", "brightness", "static"}),
    status_grammar="H617A",
    bulk_status_grammar="R16D0",
    profile_pact_dependent=True,
    read_domains=frozenset(
        {
            ReadDomain.POWER,
            ReadDomain.BRIGHTNESS,
            ReadDomain.COLOUR_MODE,
            ReadDomain.FIRMWARE,
            ReadDomain.SEGMENTS,
        }
    ),
    setup_required_read_domains=frozenset(
        {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.SEGMENTS}
    ),
    supports_rgb=True,
    supports_color_temperature=True,
    min_color_temp_kelvin=2700,
    max_color_temp_kelvin=6500,
    kelvin_direct_rgb=(255, 255, 255),
    kelvin_companion_uses_table=True,
    color_temp_step_kelvin=100,
    whole_device_mask=0x007F,
    segment_count=7,
    segment_group_size=4,
    supports_segment_writes=True,
    supports_segment_brightness=True,
    supports_segment_color_temperature=False,
    boolean_controls=frozenset({"gradual"}),
    connection_idle_timeout=3.0,
    support_qualification=(
        "app_traced (Brady-Woods govee-ble-local 1.8.0 exact row, "
        "goods 69, pact (2,1) only); not hardware-verified; scenes "
        "gated off pending an exact R16D0 scene catalogue"
    ),
)
MODEL_PROFILES["R16D0"] = _R16D0_PROFILE

#: Light models whose exact row is admitted only at a positively
#: advertised supported pact (F3): the 26 wired omitted-investigation
#: light rows plus R16D0.  Unknown/partial/unsupported pact gets a
#: no-write restricted profile from device_profile(); the
#: coordinator starts restricted for these models until an
#: advertisement positively matches a supported pact.  Legacy
#: models with separately evidenced fallbacks (e.g. the
#: H6046/H6097/H7020 power/brightness branch) are not in this set.
EXACT_PACT_ONLY_MODELS = _OMITTED_EXACT_LIGHT_MODELS | {"R16D0"}

BLE_DISCOVERABLE_MODELS = frozenset(MODEL_PROFILES)

UNSUPPORTED_PROFILE = ModelProfile("Unsupported Govee device")

# Grammar families shared by several SKUs; shared code tests membership here, not literal sets.
VIDEO_GRAMMARS = frozenset({"H6099", "H6199"})
WHOLE_BULB_GRAMMARS = frozenset({"H600A", "H601C"})
MODE_COMMAND_GRAMMARS = WHOLE_BULB_GRAMMARS | {"H6046", "H6099", "H6199"}
PERCENT_BRIGHTNESS_STATUS_GRAMMARS = frozenset({"H600A", "H6046", "H6097", "H6099", "H6199", "H66A0"})


def _h6199_pact1_wire(packet: bytes) -> bytes:
    from .protocol_transforms import h6199_pact1_outbound_transform

    return h6199_pact1_outbound_transform(packet)


H6199_PACT1_PROFILE = ModelProfile(
    "H6199 Pact 1 (legacy RGB)",
    support_quality=SupportQuality.SUPPORTED,
    command_grammar="H6199",
    command_operations=frozenset({"power", "brightness", "static"}),
    status_grammar="H6199",
    read_domains=frozenset({ReadDomain.POWER, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}),
    setup_required_read_domains=frozenset({ReadDomain.POWER}),
    supports_rgb=True,
    whole_device_mask=0x7FFF,
    brightness_wire_range=(20, 254),
    outbound_transform=_h6199_pact1_wire,
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    profile_pact_dependent=True,
    dreamview_grammar="H6199",
    dreamview_operations=frozenset(
        {
            "replace_group",
            "delete_group",
            "switch_group",
            "member_brightness",
            "member_connect",
            "saturation",
            "video_settings",
            "sound",
        }
    ),
    dreamview_reads=frozenset(
        {
            "switch_group",
            "member_brightness",
            "member_connect",
            "saturation",
            "video_settings",
            "sound",
        }
    ),
    dreamview_max_sub_devices=5,
    dreamview_requires_group_ack=True,
)


# Unresolved revisions authorise only the independently shared bootstrap operations.
H6125_POWER_ONLY_PROFILE = ModelProfile(
    "H6125 (power only)",
    support_quality=SupportQuality.SUPPORTED,
    confirmation_issue=MODEL_PROFILES["H6125"].confirmation_issue,
    command_grammar="H617A",
    command_operations=frozenset({"power"}),
    status_grammar="H6125",
    profile_identity_fields=frozenset({"fw_version", "hw_version"}),
    read_domains=frozenset({ReadDomain.POWER, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}),
    setup_required_read_domains=frozenset({ReadDomain.POWER}),
)


def _h6125_profile(
    pact_type: int | None, pact_code: int | None, firmware: str | None, hardware: str | None
) -> ModelProfile:
    """Resolve independently gated H6125 controls from the controller's full identity."""
    from .firmware_version import FirmwareVersion
    from .protocol_core import H6125IntermediateStatusReply, H6125LegacyStatusReply
    from .protocol_transforms import h6125_outbound_transform

    fw, hw = FirmwareVersion.parse(firmware), FirmwareVersion.parse(hardware)
    if fw is None or hw is None:
        return H6125_POWER_ONLY_PROFILE
    hardware_family = hw.identity_number() // 10000
    firmware_family = fw.identity_number() // 10000
    if hardware_family != firmware_family:
        return H6125_POWER_ONLY_PROFILE
    profile = MODEL_PROFILES["H6125"]
    if pact_type == 10 and pact_code in (1, 2, 3):
        bk = hardware is not None and hardware.startswith("2.01.")
        frk = hardware_family == 3 and hardware is not None and not hardware.startswith("3.04.")
        if not (bk or frk):
            return H6125_POWER_ONLY_PROFILE
        expanded_music = fw >= FirmwareVersion((2, 4) if bk else (3, 1))
        return replace(
            profile,
            status_grammar="H6125-modern",
            music_modes=profile.music_modes if expanded_music else profile.music_modes[:4],
            a1_diy_selector=None,
            static_readback_gradual=True,
            supports_segment_color_temperature=True,
            boolean_controls=frozenset({"gradual"}),
        )
    if pact_type != 1 or pact_code not in (1, 2) or hardware_family != 1:
        return H6125_POWER_ONLY_PROFILE
    extended_colour = hw >= FirmwareVersion((1, 0, 3)) and fw >= FirmwareVersion((1, 6))
    original_music = fw < FirmwareVersion((1, 3, 1))
    expanded_music = fw >= FirmwareVersion((1, 7))
    uploaded_scenes = not original_music and (pact_code == 2 or fw >= FirmwareVersion((1, 4)))
    wire_range = (6, 254) if original_music or hw < FirmwareVersion((1, 0, 4)) else (20, 254)
    workflows = frozenset({"native_music", "native_scenes", "single", "multi"})
    if uploaded_scenes:
        workflows |= {"edited_palette_scenes", "layered_scenes", "advanced", "workshop"}
    if extended_colour:
        workflows |= {"native_scenes", "edited_palette_scenes", "layered_scenes", "painted", "advanced", "workshop"}
    return replace(
        profile,
        status_grammar="H6125" if extended_colour else "H6125-legacy" if original_music else "H6125-intermediate",
        effect_workflows=workflows,
        music_modes=profile.music_modes if expanded_music else profile.music_modes[:4],
        music_variants=tuple(
            replace(variant, supports_style=False) if original_music and variant.mode_code == 3 else variant
            for variant in profile.music_variants
        ),
        supports_color_temperature=extended_colour,
        static_readback_kelvin=extended_colour,
        static_readback_zero_kelvin_is_rgb=extended_colour,
        supports_segment_brightness=extended_colour,
        supports_segment_color_temperature=extended_colour,
        segment_group_size=3 if extended_colour else 4,
        supports_scenes=True,
        supports_advanced_effects=uploaded_scenes,
        advanced_diy_selector=profile.advanced_diy_selector if uploaded_scenes else None,
        selector_only_scene_bits=None if uploaded_scenes else 8,
        scene_codes=None
        if uploaded_scenes
        else frozenset(
            int(scene)
            for scene in (
                H6125LegacyStatusReply.SceneMode if original_music else H6125IntermediateStatusReply.SceneMode
            )
        ),
        static_readback_gradual=True,
        boolean_controls=frozenset({"gradual"}),
        brightness_wire_range=wire_range,
        outbound_transform=h6125_outbound_transform(
            wire_range, legacy_colour=not extended_colour, legacy_music=original_music
        ),
    )


def _h6072_profile(
    pact_type: int | None, pact_code: int | None, firmware: str | None, hardware: str | None
) -> ModelProfile:
    from .firmware_version import FirmwareVersion
    from .scenes import SCENE_ENTRIES

    profile = MODEL_PROFILES["H6072"]
    fw, hw = FirmwareVersion.parse(firmware), FirmwareVersion.parse(hardware)
    new_static = (
        fw is not None and hw is not None and fw >= FirmwareVersion((1, 0, 11)) and hw >= FirmwareVersion((1, 0, 1))
    )
    legacy_static = (fw is not None and fw < FirmwareVersion((1, 0, 11))) or (
        hw is not None and hw < FirmwareVersion((1, 0, 1))
    )
    new_scenes = fw is not None and fw >= FirmwareVersion((1, 1))
    new_music = fw is not None and (
        (pact_type, pact_code) == (1, 1)
        and fw >= FirmwareVersion((1, 3))
        or (pact_type, pact_code) == (2, 1)
        and fw >= FirmwareVersion((2, 2))
    )
    low_blue = fw is not None and fw >= FirmwareVersion((2, 4, 7))
    workflows = frozenset({"native_scenes", "native_music", "single", "multi", "edited_palette_scenes"})
    if new_static:
        workflows |= {"painted"}
    if new_scenes:
        workflows |= {"layered_scenes"}
    if new_static and new_scenes:
        workflows |= {"advanced"}
    return replace(
        profile,
        command_grammar="H6072-legacy" if legacy_static else "H6072",
        supports_rgb=new_static or legacy_static,
        supports_color_temperature=new_static or legacy_static,
        kelvin_direct_rgb=(255, 255, 255) if new_static else (0, 0, 0),
        supports_segment_writes=new_static or legacy_static,
        supports_segment_brightness=new_static,
        read_domains=profile.read_domains
        - (set() if new_static or legacy_static else {ReadDomain.SEGMENTS})
        - (set() if low_blue else {ReadDomain.LOW_BLUE_LIGHT}),
        scene_codes=None
        if new_scenes
        else frozenset(scene.code for scene in SCENE_ENTRIES["H6072"] if scene.scene_type in {0, 1}),
        effect_workflows=workflows,
        supports_advanced_effects=new_static and new_scenes,
        advanced_diy_selector=402 if new_static and new_scenes else None,
        music_modes=profile.music_modes if new_music else profile.music_modes[:6],
        music_variants=H6072_MUSIC_VARIANTS if new_music else H6072_LEGACY_MUSIC_VARIANTS,
        music_requires_upload_ack=new_music,
        music_upload_before_selector=new_music,
        music_params_require_activation=new_music,
        supports_low_blue_light=low_blue,
    )


def _h6076_profile(pact_type: int | None, pact_code: int | None, firmware: str | None) -> ModelProfile:
    """Resolve H6076 music modes by software version and Kelvin floor by Pact type."""
    from .firmware_version import FirmwareVersion

    fw = FirmwareVersion.parse(firmware)
    known_pact = (pact_type, pact_code) in {(1, 1), (2, 1)}
    base = (
        _H6076_MUSIC_PROFILE
        if known_pact and fw is not None and fw >= FirmwareVersion((1, 2))
        else replace(_H6076_PROFILE, readback_music_modes=())
        if known_pact and fw is not None
        else _H6076_PROFILE
    )
    if (pact_type, pact_code) == (1, 1):
        return replace(base, min_color_temp_kelvin=2200, readback_min_color_temp_kelvin=None)
    if (pact_type, pact_code) == (2, 1):
        return replace(base, min_color_temp_kelvin=2700, readback_min_color_temp_kelvin=None)
    return replace(base, min_color_temp_kelvin=2700, readback_min_color_temp_kelvin=2200)


def _r16d0_profile(pact_type: int | None, pact_code: int | None) -> ModelProfile:
    """Full R16D0 row only at positively advertised pact (2, 1).

    Unknown/wrong pact (including (1, 1), which the app serves on a
    different path) gets a restricted profile: same geometry so
    entity/state sizing stays stable, firmware identity read only,
    no command operations and no light capabilities.
    """
    if (pact_type, pact_code) == (2, 1):
        return _R16D0_PROFILE
    return replace(
        _R16D0_PROFILE,
        command_operations=frozenset(),
        bulk_status_grammar=None,
        read_domains=frozenset({ReadDomain.FIRMWARE}),
        setup_required_read_domains=frozenset(),
        supports_rgb=False,
        supports_color_temperature=False,
        supports_segment_writes=False,
        supports_segment_brightness=False,
        supports_segment_color_temperature=False,
        boolean_controls=frozenset(),
        support_qualification=(
            "restricted: the exact R16D0 row serves positively "
            "advertised pact (2,1) only; unknown or (1,1) pact is "
            "not served by this row (app_traced, not "
            "hardware-verified)"
        ),
    )



def _restricted_exact_profile(profile: ModelProfile, row) -> ModelProfile:
    """No-write profile for an exact row at an unevidenced pact.

    Mirrors the R16D0 restricted profile: geometry/name stay stable
    for entity sizing, but every write capability is removed --
    including generic power/brightness, for which no sibling-pact
    fallback is evidenced on these rows.  The evidence tier is
    preserved (R1741 stays "modelled, not app-traced").
    """
    tier = "modelled, not app-traced" if row.support == "modelled" \
        else "app-traced"
    pacts = "/".join(f"({a},{b})" for a, b in row.pacts)
    return replace(
        profile,
        command_operations=frozenset(),
        bulk_status_grammar=None,
        status_grammar=None,
        setting_grammar=None,
        effect_grammar=None,
        effect_workflows=frozenset(),
        video_grammar=None,
        dreamview_grammar=None,
        dreamview_operations=frozenset(),
        dreamview_reads=frozenset(),
        read_domains=frozenset(),
        setup_required_read_domains=frozenset(),
        supports_rgb=False,
        supports_color_temperature=False,
        supports_segment_writes=False,
        supports_segment_brightness=False,
        segment_brightness_groups=(),
        supports_segment_color_temperature=False,
        supports_custom_effects=False,
        supports_scenes=False,
        supports_advanced_effects=False,
        supports_multi_layered_effects=False,
        supports_video_mode=False,
        video_modes=(),
        supports_video_capture_region=False,
        supports_video_saturation=False,
        supports_video_sound_effects=False,
        supports_white_balance=False,
        supports_white_balance_readback=False,
        supports_relative_brightness=False,
        supports_blank_screen=False,
        supports_black_border=False,
        supports_installation_direction=False,
        supports_power_on_behaviour=False,
        supports_low_blue_light=False,
        supports_h60b0_native_frames=False,
        supports_ceiling_zone_frames=False,
        supports_ceiling_zone_switches=False,
        supports_music_color=False,
        supports_white_brightness=False,
        supports_ic_refresh=False,
        music_grammar=None,
        music_modes=(),
        readback_music_modes=(),
        music_variants=(),
        boolean_controls=frozenset(),
        restarting_boolean_controls=frozenset(),
        speculative_setting_writes=frozenset(),
        configured_string_counts=(),
        diy_upload_transport=None,
        scene_catalogue_sku=None,
        legacy_scene_catalogue_sku=None,
        scene_codes=frozenset(),
        local_scenes=(),
        support_qualification=(
            f"restricted: the exact {row.sku} row serves positively "
            f"advertised pact {pacts} only ({tier}); unknown, "
            "partial or unsupported pact is not served by this "
            "row and no generic power/brightness fallback is "
            "evidenced; hardware-unproven"
        ),
    )

def _is_telink_hardware(hardware: str | None) -> bool | None:
    """APK OtaType.parseHardVersion Telink test, identity-qualified.

    parseHardVersion: empty or length != 7 -> null; split on "."
    must give 3 parts (no digit check); major "1" -> Telink;
    major "2" -> BK_01 only when second part is "01", else null;
    major "3" -> an FRK type for second part 01/02/03/04/06/07/08
    and FRK_DEF otherwise (never null); any other major -> null.
    True = Telink, False = a proven non-Telink OtaType, None =
    undecidable (never proven either way).

    Qualification (v0.7.4 review, Batch D): the APK's missing digit
    check is NOT inherited.  Only a strict ``d.dd.dd`` ASCII-digit
    identity qualifies; malformed strings the Java parser would
    accept ("1.ab.cd" -> Telink, "3.ab.cd" -> FRK_DEF) and
    trailing/leading/double-separator forms ("1.02.0.", which
    Java's split would read as 3 parts) are undecidable here, never
    a valid hardware identity.
    """
    if not isinstance(hardware, str):
        return None
    if re.fullmatch(r"[0-9]\.[0-9]{2}\.[0-9]{2}", hardware) is None:
        return None
    parts = hardware.split(".")
    if parts[0] == "1":
        return True
    if parts[0] == "2":
        return False if parts[1] == "01" else None
    if parts[0] == "3":
        return False
    return None


def device_profile(
    model: str,
    pact_type: int | None,
    pact_code: int | None,
    *,
    firmware: str | None = None,
    hardware: str | None = None,
) -> ModelProfile:
    """Resolve exact-product capabilities from evidenced revision context."""
    if model in {"H6053", "H6054"}:
        # BrightnessConfig goodsType lambda (H6053 goods 23,
        # H6054 goods 25; APK 7.6.21 smali, direction checked):
        # pact (1,1) -> v0 20..254 register, every other pact ->
        # v1 percent. Unknown pact (either side None) keeps the
        # static percent fallback -- a named guess matching the
        # APK else-branch for its (0,0)/(-1,-1) unknown
        # identities. Percent branch declares wire_range None
        # (None means percent). Legacy TV-light always-20..254
        # path conflict remains unresolved; not hardware-verified.
        profile = get_profile(model)
        if (pact_type, pact_code) == (1, 1):
            return replace(
                profile,
                outbound_transform=(
                    transform_extended_rgb_register_20_254_brightness
                    if model == "H6053"
                    else transform_legacy_generic_rgb_register_20_254
                ),
                brightness_wire_range=(20, 254),
            )
        return profile
    if model in _INTERCEPTOR_GOODS_TYPE:
        # Interceptor-first range (see flag block above).  Unknown
        # pact (either side None / non-int) keeps the static
        # profile -- a named guess, not verified.  Percent branch
        # declares wire_range None (None means percent); decode
        # uses the same selected range via brightness_wire_range.
        profile = get_profile(model)
        if type(pact_type) is not int or type(pact_code) is not int:
            return profile
        goods = _INTERCEPTOR_GOODS_TYPE[model]
        pact = (pact_type, pact_code)
        if (
            (goods in {1, 40, 108} and pact == (2, 1))
            or (goods in {2, 39, 68, 78} and pact in {(10, 1), (10, 2)})
            or (goods == 143 and pact == (1, 1))
        ):
            wire_range = None
        elif pact == (65535, 255) and model in {
            "H613A", "H613B", "H613C", "H613D", "H613E", "H613F",
            "H615A", "H615B", "H615C", "H615D", "H615E",
        }:
            wire_range = (6, 254)
        elif model in {"H6141", "H6142", "H6154", "H6195", "H6196"}:
            wire_range = (6, 254)
        else:
            wire_range = (20, 254)
        if model == "H613E":
            transform = {
                None: transform_h613e_percent_packet,
                (6, 254): transform_h613e_static_packet,
                (20, 254): transform_h613e_register_20_254_packet,
            }[wire_range]
        elif model in {"H613A", "H613B", "H613D"}:
            transform = {
                None: transform_brightness_percent_passthrough,
                (6, 254): transform_brightness_register_6_254,
                (20, 254): transform_brightness_register_20_254,
            }[wire_range]
        else:
            transform = {
                None: transform_legacy_generic_rgb_percent_brightness,
                (6, 254): transform_legacy_generic_rgb_register_6_254,
                (20, 254): transform_legacy_generic_rgb_register_20_254,
            }[wire_range]
        return replace(
            profile,
            outbound_transform=transform,
            brightness_wire_range=wire_range,
        )
    if model in {"H6145", "H6146", "H6147", "H6171", "H6184"}:
        # GoodsType 13: (Telink OR pactType=1) -> 20..254, else
        # percent.  GoodsType 11 H6184: Telink -> 20..254, else
        # percent.  Telink needs a valid hardware version (APK
        # OtaType.parseHardVersion: 7 chars, 3 parts, major "1");
        # these catalogue profiles read no hardware identity, so
        # undecidable identity keeps the static fallback -- a
        # named guess.  Decidable branches are implemented.
        profile = get_profile(model)
        telink = _is_telink_hardware(hardware)
        if model == "H6184":
            decided = telink
        elif pact_type == 1:
            decided = True
        elif telink is not None and type(pact_type) is int:
            decided = telink
        else:
            decided = None
        if decided is None:
            return profile
        if decided:
            return replace(
                profile,
                outbound_transform=transform_legacy_generic_rgb_register_20_254,
                brightness_wire_range=(20, 254),
            )
        return replace(
            profile,
            outbound_transform=transform_legacy_generic_rgb_percent_brightness,
            brightness_wire_range=None,
        )
    if model in {"H6182", "H6127"} and hardware:
        # APK 7.6.21 BrightnessConfig SKU map (smali-verified
        # 2026-12-14, audit-corrected): H6182 Telink (versionHard
        # major "1") -> 20..254 register (v0), else percent (v1);
        # H6127 Telink -> 6..254 register, else percent. Identity
        # reads are already wired for both profiles, so branch on
        # the read hardware version. Unknown hardware keeps the
        # shipped percent behaviour below -- a named guess, since
        # percent is only APK-proven for non-Telink H6182 units.
        telink = _is_telink_hardware(hardware) is True
        profile = get_profile(model)
        if model == "H6182" and telink:
            return replace(
                profile,
                outbound_transform=transform_brightness_register_20_254,
                brightness_wire_range=(20, 254),
            )
        if model == "H6127" and telink:
            return replace(
                profile,
                outbound_transform=transform_brightness_register_6_254,
                brightness_wire_range=(6, 254),
            )
        return profile
    if model == "R16D0":
        return _r16d0_profile(pact_type, pact_code)
    if model in {"H6046", "H6097", "H7020"}:
        profile = get_profile(model)
        if (pact_type, pact_code) in {(1, 1), (2, 1)}:
            return profile
        return replace(
            profile,
            command_operations=frozenset({"power", "brightness"}),
            read_domains=frozenset({ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.FIRMWARE, ReadDomain.HARDWARE}),
            setup_required_read_domains=profile.setup_required_read_domains
            & {ReadDomain.POWER, ReadDomain.BRIGHTNESS, ReadDomain.FIRMWARE, ReadDomain.HARDWARE},
            supports_rgb=False,
            supports_color_temperature=False,
            supports_segment_writes=False,
            supports_segment_brightness=False,
            supports_segment_color_temperature=False,
            supports_custom_effects=False,
            supports_scenes=False,
            supports_multi_layered_effects=False,
            music_modes=(),
            music_variants=(),
            boolean_controls=frozenset(),
            configured_string_counts=(),
            supports_video_mode=False,
            video_modes=(),
            supports_video_capture_region=False,
            supports_video_saturation=False,
            supports_video_sound_effects=False,
            supports_white_balance=False,
            supports_white_balance_readback=False,
            supports_relative_brightness=False,
            supports_blank_screen=False,
            supports_black_border=False,
            supports_installation_direction=False,
            supports_power_on_behaviour=False,
            dreamview_operations=frozenset(),
            dreamview_reads=frozenset(),
        )
    if model in {"H60A1", "H60A6"}:
        from .firmware_version import FirmwareVersion

        profile = get_profile(model)
        if model == "H60A6" and not (
            (pact_type, pact_code) in {(1, 1), (1, 2), (1, 3)}
            or (pact_type, pact_code, hardware, firmware) == (None, None, "1.04.03", "1.00.41")
        ):
            profile = replace(profile, boolean_controls=frozenset(), supports_power_on_behaviour=False)
        if model == "H60A6" and (pact_type, pact_code) == (1, 1):
            from .protocol_transforms import h60a6_legacy_outbound_transform

            return replace(
                profile,
                segment_count=1,
                whole_device_mask=1,
                supports_rgb=True,
                supports_color_temperature=True,
                kelvin_direct_rgb=(255, 255, 255),
                outbound_transform=h60a6_legacy_outbound_transform,
            )
        hw = FirmwareVersion.parse(hardware)
        # Android KelvinConfig.S2: HW >=1.04.03 uses the 2700 K table;
        # older hardware uses 2200 K. Unknown retains conservative bounds.
        if model == "H60A1" and hw is not None and hw.identity_number() < 10403:
            profile = replace(profile, min_color_temp_kelvin=2200)
        # The owner tuple qualifies absent Pact metadata, never a contradictory topology.
        segmented = (
            ((pact_type, pact_code) in {(1, 1), (2, 1)})
            if model == "H60A1"
            else (pact_type == 1 and type(pact_code) is int and pact_code >= 2)
        )
        captured_firmware = "1.02.20" if model == "H60A1" else "1.00.41"
        if (pact_type, pact_code) == (None, None):
            segmented = (hardware, firmware) == ("1.04.03", captured_firmware)
        if segmented:
            segmented_kelvin = model == "H60A6" and (
                (pact_type == 1 and type(pact_code) is int and pact_code >= 3)
                or (hardware, firmware) == ("1.04.03", "1.00.41")
            )
            return replace(
                profile,
                supports_rgb=True,
                supports_color_temperature=True,
                supports_segment_writes=True,
                supports_segment_color_temperature=segmented_kelvin,
                read_domains=profile.read_domains | {ReadDomain.SEGMENTS},
            )
        return profile
    if model == "H6199":
        from .firmware_version import FirmwareVersion

        profile = H6199_PACT1_PROFILE if (pact_type, pact_code) == (1, 1) else get_profile(model)
        if (pact_type, pact_code) not in {(1, 1), (2, 1), (3, 1), (4, 1)}:
            return replace(profile, dreamview_operations=frozenset(), dreamview_reads=frozenset())
        fw, hw = FirmwareVersion.parse(firmware), FirmwareVersion.parse(hardware)
        if fw is None or hw is None or fw < FirmwareVersion((1, 9)) or hw < FirmwareVersion((3, 2, 1)):
            if "same_brightness" not in profile.dreamview_operations:
                return profile
            return replace(
                profile,
                dreamview_operations=profile.dreamview_operations - {"same_brightness"},
                dreamview_reads=profile.dreamview_reads - {"same_brightness"},
            )
        if "same_brightness" not in profile.dreamview_operations:
            return replace(
                profile,
                dreamview_operations=profile.dreamview_operations | {"same_brightness"},
                dreamview_reads=profile.dreamview_reads | {"same_brightness"},
            )
        return profile
    if model == "H6072":
        return _h6072_profile(pact_type, pact_code, firmware, hardware)
    if model == "H6076":
        return _h6076_profile(pact_type, pact_code, firmware)
    if model == "H6179":
        profile = get_profile(model)
        if pact_type is None or pact_code is None:
            return replace(
                profile,
                diy_upload_transport=None,
                supports_custom_effects=False,
                supports_multi_layered_effects=False,
                boolean_controls=frozenset(),
                restarting_boolean_controls=frozenset(),
            )
        if pact_type >= 10 and pact_code >= 1:
            return replace(
                profile,
                diy_upload_transport="a3",
                boolean_controls=frozenset(),
                restarting_boolean_controls=frozenset(),
            )
        return profile
    if model == "H6125":
        return _h6125_profile(pact_type, pact_code, firmware, hardware)
    from .omitted_investigation import OMITTED_EXACT_33

    if model in OMITTED_EXACT_33 and OMITTED_EXACT_33[model].wired \
            and model in MODEL_PROFILES:
        row = OMITTED_EXACT_33[model]
        profile = get_profile(model)
        # F3: exact-row admission only at a positively advertised
        # supported pact.  Unknown (None), partial (one side
        # None), non-integer or unsupported pact identities get
        # the no-write restricted profile -- never the full row
        # and never a generic power/brightness fallback.
        if type(pact_type) is not int or type(pact_code) is not int \
                or (pact_type, pact_code) not in row.pacts:
            return _restricted_exact_profile(profile, row)
        # Firmware Kelvin override (R1401 soft >= 1.00.15).
        if row.kelvin_by_firmware is not None and firmware is not None:
            from .firmware_version import FirmwareVersion

            minimum, (lo, hi) = row.kelvin_by_firmware
            fw = FirmwareVersion.parse(firmware)
            if fw is not None and fw >= FirmwareVersion.parse(minimum):
                profile = replace(
                    profile, min_color_temp_kelvin=lo,
                    max_color_temp_kelvin=hi)
        for pact, (lo, hi) in row.kelvin_by_pact:
            if (pact_type, pact_code) == pact:
                profile = replace(
                    profile, min_color_temp_kelvin=lo,
                    max_color_temp_kelvin=hi)
        return profile
    if model == "H6102":
        from .h6102_capabilities import resolve_h6102_capabilities

        return resolve_h6102_capabilities(
            firmware,
            "ble" if firmware is not None else None,
            hardware=hardware,
            pact_type=pact_type,
            pact_code=pact_code,
        ).profile
    return get_profile(model)


def resolve_model(model: str) -> str | None:
    candidate = model.strip().upper()
    return candidate if candidate in MODEL_PROFILES else None


_R16D0_BLE_NAME_PATTERN = re.compile(
    r"^(?:GVH_R16D0|Govee_R16D0|ihoment_R16D0|Minger_R16D0|"
    r"GBK_R16D0|GVR16D0|R16D0)(?:_|$)",
    re.IGNORECASE,
)


def model_from_ble_name(name: str) -> str | None:
    # R16D0 is not an Hxxxx token; only bounded name forms claim it
    # (no exact advertised name is evidenced -- see r16d0_protocol).
    if _R16D0_BLE_NAME_PATTERN.match(name.strip()):
        return "R16D0"
    match = _BLE_MODEL_PATTERN.search(name)
    if match is None:
        return None
    raw = next(group for group in match.groups() if group is not None)
    candidate = (raw if len(raw) == 5 else f"H{raw}").upper()
    model = resolve_model(candidate)
    if model in BLE_DISCOVERABLE_MODELS:
        return model
    return candidate if candidate in APPLIANCE_MODELS else None


def is_appliance_model(model: str) -> bool:
    """Return whether *model* uses the separate local appliance coordinator."""
    return model.strip().upper() in APPLIANCE_MODELS


def protocol_model(model: str) -> str | None:
    """Resolve legacy runtime policy identity, not effect-grammar compatibility."""
    resolved = resolve_model(model)
    return "H617A" if resolved in {"H617A", "H617C", "H617E", "H617F"} else resolved


def get_profile(model: str) -> ModelProfile:
    resolved = resolve_model(model)
    return MODEL_PROFILES[resolved] if resolved is not None else UNSUPPORTED_PROFILE


def supported_effect_families(model: str) -> frozenset[str]:
    profile = get_profile(model)
    families: set[str] = set()
    if profile.supports_scenes:
        families.add(EFFECT_FAMILY_SCENES)
    if profile.supports_music_mode:
        families.add(EFFECT_FAMILY_MUSIC)
    if profile.supports_video_mode:
        families.add(EFFECT_FAMILY_VIDEO)
    return frozenset(families)


def supported_effect_categories(model: str, *, profile: ModelProfile | None = None) -> tuple[str, ...]:
    profile = get_profile(model) if profile is None else profile
    categories: set[str] = set()
    if profile.supports_custom_effects:
        categories.add(EFFECT_CATEGORY_EFFECTS)
    if profile.supports_scenes:
        categories.add(EFFECT_CATEGORY_SCENES)
    if profile.supports_video_mode:
        categories.add(EFFECT_CATEGORY_VIDEO)
    if profile.supports_music_mode:
        categories.add(EFFECT_CATEGORY_REACTIVE)
    if profile.supports_multi_layered_effects:
        categories.add(EFFECT_CATEGORY_MULTI_LAYERED)
    if profile.supports_advanced_effects:
        categories.add(EFFECT_CATEGORY_ADVANCED)
    return tuple(category for category in EFFECT_CATEGORIES if category in categories)


def default_effect_categories(model: str) -> tuple[str, ...]:
    return supported_effect_categories(model)


def effect_categories_from_options(model: str, options: Mapping[str, Any]) -> frozenset[str]:
    selected = options.get(CONF_EFFECT_CATEGORIES)
    if not isinstance(selected, list | tuple | set | frozenset):
        return frozenset(default_effect_categories(model))
    return frozenset(str(value) for value in selected) & frozenset(supported_effect_categories(model))


def prefix_effect_names_from_options(options: Mapping[str, Any]) -> bool:
    return options.get(CONF_PREFIX_EFFECT_NAMES) is True


def always_include_custom_effects_from_options(options: Mapping[str, Any]) -> bool:
    return options.get(CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS) is True


def effect_families_from_categories(categories: frozenset[str]) -> frozenset[str]:
    families: set[str] = set()
    if EFFECT_CATEGORY_SCENES in categories:
        families.add(EFFECT_FAMILY_SCENES)
    if EFFECT_CATEGORY_REACTIVE in categories:
        families.add(EFFECT_FAMILY_MUSIC)
    if EFFECT_CATEGORY_VIDEO in categories:
        families.add(EFFECT_FAMILY_VIDEO)
    return frozenset(families)


def effect_category_for_content_kind(content_kind: str) -> str | None:
    return next(
        (category for category, kinds in EFFECT_CATEGORY_CONTENT_KINDS.items() if content_kind in kinds),
        None,
    )


def default_effect_families(model: str) -> frozenset[str]:
    profile = get_profile(model)
    supported = supported_effect_families(model)
    requested = profile.default_effect_families_override
    return supported if requested is None else requested & supported


def effect_families_from_options(model: str, options: Mapping[str, Any]) -> frozenset[str]:
    if CONF_EFFECT_CATEGORIES in options:
        return effect_families_from_categories(effect_categories_from_options(model, options))
    selected = options.get(CONF_EFFECT_FAMILIES)
    if not isinstance(selected, list | tuple | set | frozenset):
        return default_effect_families(model)
    return frozenset(str(value) for value in selected) & supported_effect_families(model)
