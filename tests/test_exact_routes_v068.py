"""Batch 4 (v0.6.8 implementation queue): exact local routes.

Resolves the 13 IMPLEMENT_EVIDENCED_ROUTE_OR_RECORD_EXACT_BLOCKER SKUs
and the 89 OMITTED_FROM_UPSTREAM_KNOWN_SET SKUs from the queue
(``Govee-v0.6.8-MANDATORY-Implementation-Queue.csv``).

Outcome
-------
* 10 SKUs resolve through the generic govee-local-api LAN path and are
  recorded in ``const.BATCH4_LAN_ROUTED_SKUS`` with the capabilities the
  dependency declares for them at the pinned commit
  (Galorhallen/govee-local-api, develop @ 18aa5338fe3a, 2026-12-04,
  SUPPORTED_DEVICES.md, read 2026-12-13): H1310, H618G, H61D4, H7030,
  H60B3, H6861, H6871, R1630, R6871, R707A.  R1630 corrects the
  coverage-details JSON, which said it had no LAN dependency row.
  The runtime source of truth stays the dependency table itself
  (``lan_coordinator`` reads ``GOVEE_LIGHT_CAPABILITIES`` directly);
  these tests stub that table with exactly the pinned rows and prove
  the coordinator maps each SKU to the declared profile.
* 0 SKUs resolve as an alias or Matter-only: no exact APK/community
  source ties any batch SKU to an already-wired sibling's pact/grammar/
  goods-type.  The nearest leads are recorded as blocked, not wired:
  Brady-Woods/govee-ble-local 1.8.0 (MIT) lists R16D0 on a pact-gated
  BK-firmware row and mentions an H1162 family row in spec/devices.yaml,
  but the rows' pact values, support tier (app_traced vs modelled) and
  grammar were not retrieved, so no alias is registered.
* Everything else stays blocked and is locked in as refused here:
  the 13 route SKUs (incl. H1250, whose zone control is still blocked
  even though the dependency table rows it with 17 segments -- this
  tree's evidence is that it ignores ptReal over LAN and its main panel
  sits outside the cloud segment range) and the remaining 79 omitted
  SKUs (asset listing only, no LAN table row, no BLE caller/serializer).

No hardware claim is made anywhere in this file: a LAN route is
evidenced, device acceptance is not proven.

Run: python3 -m unittest tests.test_exact_routes_v068 -v
"""

from __future__ import annotations

import enum
import importlib
import pathlib
import sys
import types
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gctb4"

# Pinned dependency rows (Galorhallen/govee-local-api develop @
# 18aa5338fe3a, SUPPORTED_DEVICES.md): (features, segments, temp range).
# Features bits: RGB 0x01, colour temp 0x02, brightness 0x04, segments
# 0x08, scenes 0x10.  H1250 is stubbed too because it IS in the pinned
# table (17 segments); the H1250 test below proves the integration
# still refuses its zone control despite that row.
PINNED_LAN_TABLE: dict[str, tuple[int, int, tuple[int, int]]] = {
    "H1250": (0x1F, 17, (2000, 9000)),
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
# The const.py record must equal exactly this (same pinned source).
EXPECTED_BATCH4_RECORD = {
    sku: value for sku, value in PINNED_LAN_TABLE.items() if sku != "H1250"
}
# Batch SKUs with no row in the pinned table (representative sample
# across the omitted set: R-prefix lights, H-prefix lights, rock
# lights, string lights, sync-box-adjacent).  The full 79-SKU blocked
# list is in patches/batch4-REPORT.md.
NON_TABLE_SKUS = (
    "R1250", "R1310", "R707B", "R707C", "R6861", "R16D0",
    "H6101", "H613G", "H617G", "H6192", "B7080", "H3010",
)


def _mod(name, **attrs):
    module = sys.modules.get(name)
    if module is None:
        module = types.ModuleType(name)
        sys.modules[name] = module
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


class _HomeAssistantError(Exception):
    pass


class _ConfigEntryNotReady(Exception):
    pass


class _ColorMode(enum.StrEnum):
    ONOFF = "onoff"
    RGB = "rgb"
    COLOR_TEMP = "color_temp"


class _DataUpdateCoordinator:
    """Minimal HA coordinator base: stores construction args only."""

    def __class_getitem__(cls, item):
        return cls

    def __init__(self, hass, logger, name=None, update_interval=None):
        self.hass = hass
        self.logger = logger
        self.name = name
        self.update_interval = update_interval


class _IssueSeverity(enum.Enum):
    WARNING = "warning"


def _noop(*args, **kwargs):
    return None


for _name in (
    "homeassistant",
    "homeassistant.components",
    "homeassistant.helpers",
    "homeassistant.util",
):
    _mod(_name).__path__ = []
_mod(
    "homeassistant.core",
    CALLBACK_TYPE=object,
    callback=lambda fn: fn,
    HomeAssistant=object,
)
_mod(
    "homeassistant.exceptions",
    ConfigEntryNotReady=_ConfigEntryNotReady,
    HomeAssistantError=_HomeAssistantError,
)
_mod("homeassistant.components.light", ColorMode=_ColorMode)
_mod("homeassistant.components.light.const", ColorMode=_ColorMode)
_mod(
    "homeassistant.helpers.event",
    async_call_later=_noop,
    async_track_time_interval=_noop,
)
_mod(
    "homeassistant.helpers.issue_registry",
    IssueSeverity=_IssueSeverity,
    async_create_issue=_noop,
    async_delete_issue=_noop,
)
_mod(
    "homeassistant.helpers.update_coordinator",
    DataUpdateCoordinator=_DataUpdateCoordinator,
)


class _FakeMessage:
    command = "fake"


_mod(
    "govee_local_api",
    GoveeController=type("GoveeController", (), {}),
    GoveeDevice=object,
)
_mod(
    "govee_local_api.light_capabilities",
    GOVEE_LIGHT_CAPABILITIES={
        sku: SimpleNamespace(
            features=features,
            segments_count=segments,
            temperature_range=temp_range,
        )
        for sku, (features, segments, temp_range) in PINNED_LAN_TABLE.items()
    },
)
_mod(
    "govee_local_api.message",
    DevStatusMessage=type("DevStatusMessage", (_FakeMessage,), {"command": "devStatus"}),
    PtRealMessage=type(
        "PtRealMessage",
        (_FakeMessage,),
        {
            "command": "ptReal",
            "__init__": lambda self, packets, do_checksum=False: setattr(
                self, "packets", packets
            ),
        },
    ),
)

_pkg = _mod(PKG_NAME)
_pkg.__path__ = [str(PKG)]

# const.py imports music_semantics, whose real module pulls in the
# generated-protocol package (and, through it, the HA __init__); music
# is not under test here, so stub just the names const.py imports.
# (Same approach as tests/test_t_fixes.py's _auto_stub.)
_mod(
    f"{PKG_NAME}.music_semantics",
    **{
        name: ()
        for name in (
            "H1A42_MUSIC_VARIANTS",
            "H6117_MUSIC_VARIANTS",
            "H6127_MUSIC_VARIANTS",
            "H6139_MUSIC_VARIANTS",
            "H6159_MUSIC_VARIANTS",
            "H617F_MUSIC_VARIANTS",
            "H6182_MUSIC_VARIANTS",
            "H618A_MUSIC_VARIANTS",
            "H619A_MUSIC_VARIANTS",
            "H61E5_MUSIC_VARIANTS",
            "H61F5_MUSIC_VARIANTS",
            "H66A0_MUSIC_VARIANTS",
            "H617A_MUSIC_VARIANTS",
            "H617C_MUSIC_VARIANTS",
            "H617E_MUSIC_VARIANTS",
            "H6046_MUSIC_VARIANTS",
            "H6072_LEGACY_MUSIC_VARIANTS",
            "H6072_MUSIC_VARIANTS",
            "H6076_LEGACY_MUSIC_VARIANTS",
            "H6076_MUSIC_VARIANTS",
            "H6097_MUSIC_VARIANTS",
            "H6099_MUSIC_VARIANTS",
            "H6102_MUSIC_VARIANTS",
            "H6125_MUSIC_VARIANTS",
            "H7020_MUSIC_VARIANTS",
            "H7025_MUSIC_VARIANTS",
        )
    },
    MusicVariant=type(
        "MusicVariant",
        (),
        {"__init__": lambda self, *args, **kwargs: None},
    ),
)

const = importlib.import_module(f"{PKG_NAME}.const")
lan_coord = importlib.import_module(f"{PKG_NAME}.lan_coordinator")
lan_caps = importlib.import_module(f"{PKG_NAME}.lan_capabilities")
community = importlib.import_module(f"{PKG_NAME}.community_family_protocol")
sensor_family = importlib.import_module(f"{PKG_NAME}.sensor_family_protocol")
plug = importlib.import_module(f"{PKG_NAME}.plug_protocol")
light_family = importlib.import_module(f"{PKG_NAME}.light_family_protocol")
appliance_family = importlib.import_module(f"{PKG_NAME}.appliance_family_protocol")
cloud_api = importlib.import_module(f"{PKG_NAME}.cloud_api")

ColorMode = _ColorMode


def _make_lan(sku):
    hass = SimpleNamespace(data={}, config=SimpleNamespace(config_dir="/tmp"))
    return lan_coord.GoveeLANCoordinator(
        hass, "192.0.2.10", sku, "AABBCCDDEEFF", "AA:BB:CC:DD:EE:FF"
    )


class Batch4LanRoutedTests(unittest.TestCase):
    def test_record_matches_pinned_dependency_table(self):
        self.assertEqual(const.BATCH4_LAN_ROUTED_SKUS, EXPECTED_BATCH4_RECORD)

    def test_each_routed_sku_resolves_with_pinned_capabilities(self):
        for sku, (features, segments, temp_range) in EXPECTED_BATCH4_RECORD.items():
            with self.subTest(sku=sku):
                coord = _make_lan(sku)
                self.assertTrue(coord.is_known_model, sku)
                caps = coord._lan_capabilities
                self.assertTrue(caps.supports_rgb, sku)
                self.assertTrue(caps.supports_color_temp, sku)
                self.assertTrue(caps.supports_brightness, sku)
                self.assertEqual(coord.segment_count, segments, sku)
                self.assertEqual(
                    (caps.min_color_temp_kelvin, caps.max_color_temp_kelvin),
                    temp_range,
                    sku,
                )
                self.assertEqual(
                    coord.supported_color_modes,
                    {ColorMode.RGB, ColorMode.COLOR_TEMP},
                    sku,
                )
                self.assertEqual(coord.min_color_temp_kelvin, temp_range[0], sku)
                self.assertEqual(coord.max_color_temp_kelvin, temp_range[1], sku)

    def test_segmented_rows_expose_segment_entities(self):
        # R1630 (4 segments) and H60B3 (3 segments) are the only
        # batch rows with segment control; the coordinator must size
        # per-segment state to the declared count.
        self.assertEqual(_make_lan("R1630").segment_count, 4)
        self.assertEqual(len(_make_lan("R1630").segment_colors), 4)
        self.assertEqual(_make_lan("H60B3").segment_count, 3)
        self.assertEqual(len(_make_lan("H60B3").segment_colors), 3)


class Batch4H1250StillBlockedTests(unittest.TestCase):
    def test_dependency_row_exists_but_zone_control_stays_refused(self):
        # The pinned table rows H1250 with 17 segments, so the generic
        # coordinator sees it as a known model -- but this tree's
        # evidence (cloud_api comment, homebridge-govee #1333) is that
        # it ignores ptReal over LAN and its main panel is outside the
        # cloud segment range.  A table row alone does not unblock
        # zones.  Batch B (2026-12-13): whole-light LAN bits are
        # exposed (0x17 evidenced), segment control is stripped, so
        # no segment entities leak from the 17-segment row.
        coord = _make_lan("H1250")
        self.assertTrue(coord.is_known_model)
        self.assertEqual(coord.segment_count, 0)
        caps = coord._lan_capabilities
        self.assertTrue(caps.supports_rgb)
        self.assertTrue(caps.supports_color_temp)
        self.assertTrue(caps.supports_brightness)
        self.assertTrue(caps.supports_scenes)
        self.assertEqual(
            (caps.min_color_temp_kelvin, caps.max_color_temp_kelvin),
            (2000, 9000),
        )
        self.assertNotIn("H1250", const.BATCH4_LAN_ROUTED_SKUS)
        index = light_family.FamilyVerdictIndex()
        self.assertIs(
            index.verdict_for_model("H1250"),
            light_family.LocalVerdict.INSUFFICIENT_EVIDENCE,
        )
        self.assertNotIn("H1250", cloud_api.SEGMENTED_ZONE_MODELS)
        self.assertEqual(
            cloud_api.DEAD_TOGGLE_INSTANCES["H1250"],
            frozenset({"mainLightToggle", "backgroundLightToggle"}),
        )
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H1250")


class Batch4LanNegativeTests(unittest.TestCase):
    def test_non_table_skus_stay_on_off_only(self):
        for sku in NON_TABLE_SKUS:
            with self.subTest(sku=sku):
                coord = _make_lan(sku)
                self.assertFalse(coord.is_known_model, sku)
                self.assertEqual(coord.segment_count, 0, sku)
                self.assertEqual(coord.supported_color_modes, {ColorMode.ONOFF}, sku)
                self.assertIsNone(coord.min_color_temp_kelvin, sku)
                self.assertIsNone(coord.max_color_temp_kelvin, sku)
                self.assertNotIn(sku, const.BATCH4_LAN_ROUTED_SKUS)

    def test_on_off_only_profile_is_the_fallback_shape(self):
        profile = lan_caps.get_lan_capability_profile(0, 0, (2000, 9000))
        self.assertFalse(profile.supports_rgb)
        self.assertFalse(profile.supports_color_temp)
        self.assertFalse(profile.supports_brightness)
        self.assertEqual(profile.segment_count, 0)
        self.assertIsNone(profile.min_color_temp_kelvin)
        self.assertIsNone(profile.max_color_temp_kelvin)

    def test_no_r_prefix_alias_is_recorded(self):
        # R-prefix SKUs are distinct rows (or absent) in the pinned
        # table; none is aliased to an H-prefix sibling by name alone.
        for sku in ("R1250", "R1310", "R1401", "R14A1", "R14B1", "R14C0",
                    "R14C1", "R14C2", "R1501", "R16D0", "R1741", "R1810",
                    "R2A80", "R2A81", "R3A51", "R60B3", "R617G", "R618D",
                    "R6842", "R6861", "R707B", "R707C"):
            self.assertNotIn(sku, const.BATCH4_LAN_ROUTED_SKUS, sku)
        # And the record holds exactly the ten evidenced SKUs, no extras.
        self.assertEqual(set(const.BATCH4_LAN_ROUTED_SKUS), set(EXPECTED_BATCH4_RECORD))


class Batch4RefusalTests(unittest.TestCase):
    # Route SKUs with no evidenced local transport at all: the exact
    # missing caller/serializer is recorded in community REFUSALS /
    # the sensor gap registry / the plug table, and must keep raising
    # instead of silently routing somewhere.
    REFUSED_ROUTE_SKUS = (
        "H5081", "H5054", "H5192", "H5194",  # H5610 wired batch 1
        "H5210", "H5023", "H5024", "H5026",
    )

    def test_route_skus_raise_insufficient_evidence(self):
        for sku in self.REFUSED_ROUTE_SKUS:
            with self.subTest(sku=sku):
                with self.assertRaises(community.InsufficientEvidenceError):
                    community.require_evidenced(sku)

    def test_h1880_has_no_local_verdict(self):
        index = light_family.FamilyVerdictIndex()
        self.assertIs(
            index.verdict_for_model("H1880"),
            light_family.LocalVerdict.INSUFFICIENT_EVIDENCE,
        )

    def test_sensor_gap_models_still_boundary_registered(self):
        # H5610 wired batch 1; H5196/H5199 wired batch 2.
        for sku in ("H5192", "H5194", "H5210",
                    "H5023", "H5024", "H5026", "H5054"):
            with self.subTest(sku=sku):
                self.assertIn(sku, sensor_family.SENSOR_GAP_MODELS, sku)
                self.assertTrue(sensor_family.gap_boundaries_for_model(sku), sku)

    def test_h5081_plug_row_is_insufficient_evidence(self):
        row = plug.capability_for("H5081")
        self.assertEqual(row.verdict, "insufficient_evidence")
        self.assertIsNone(row.goods_type)
        self.assertNotIn("H5081", const.PLUG_MODELS)


class Batch4H713DTests(unittest.TestCase):
    def test_h713d_already_registered(self):
        # Queue note: H713D is in scope via supplemental APK code
        # (h7135/pact/Support.java:38).  Verified registered; nothing
        # to add in this batch.
        self.assertIn("H713D", const.SIMPLE_POWER_APPLIANCE_MODELS)
        families = {
            fam.family: fam for fam in appliance_family.FAMILIES
        }
        self.assertIn("H713D", families["heater_h7135"].models)


if __name__ == "__main__":
    unittest.main()
