"""Worker D (v0.6.8 implementation queue): triage the omitted SKUs.

Locks in the triage of the OMITTED_FROM_UPSTREAM_KNOWN_SET SKUs that
were still blocked after Batch 4 (see ``worker-d-REPORT.md`` and the
``WORKERD_OMITTED_STILL_BLOCKED`` record in ``const.py``).

COUNT CORRECTION -- the queue's omitted set has 89 rows, but only
SEVEN of Batch 4's ten LAN SKUs are in it (H1310, H618G, H61D4,
H7030, R1630, R6871, R707A).  H60B3, H6861 and H6871 are
QUALIFY_BASIC_GRAMMAR rows in the queue CSV, not omitted rows, so
Batch 4's "89 - 10 = 79" was short by three: the true remaining set
is the 82 SKUs recorded here.

Outcome
-------
* 0 of the 82 newly wired.  Every SKU was checked in order against
  (1) the supplied APK evidence -- all 82 asset-listing only
  (``docs/APK-SCOPE-INVENTORY.csv``: "APK membership only; not
  protocol/live-support/hardware proof"), ``lan_dependency_features``
  null in the coverage-details JSON, no caller/serializer/session
  anywhere in this tree; (2) the supplied teh-hippo snapshot
  (const.py and README at 7a9b07a) -- 0 of 82 appear;
  (3) community code in this tree -- no mention outside the APK
  inventory, the coverage rows and Batch 4's report/tests;
  (4) the govee-local-api LAN dependency table at the pinned commit
  (Galorhallen/govee-local-api, develop @ 18aa5338fe3a, 2026-12-04,
  SUPPORTED_DEVICES.md, 290 models, re-read in full 2026-12-13) --
  0 of 82 appear; its only R-prefix rows are R1630, R6871 and R707A,
  already recorded by Batch 4.
* 0 SKUs resolve as an alias or Matter-only.  Two leads stay leads,
  not wiring: R16D0 (Brady-Woods/govee-ble-local 1.8.0 PyPI docs place
  it on a pact-gated BK-firmware row grouped with H6076/H8076,
  admitted by default at pact (2,1) only; the devices.yaml row's
  support tier and grammar were not retrieved, so no alias to this
  tree's H6076 profile is registered) and the H1162 family (the same
  1.8.0 docs confirm rows exist for "the H1162 family"; H1162 itself
  is a Music Sync Box accessory per Govee's product page -- Bluetooth
  group control of up to 7 other Govee lights, 22 music modes,
  battery-powered -- not a light, so there is no light grammar to
  wire for it).

The LAN stub below carries the same 11 pinned rows Batch 4 verified
(the ten routed SKUs plus H1250, which IS in the pinned table); the
full 290-row read is documented in worker-d-REPORT.md, and these
tests lock the record and the static evidence rather than
re-transcribing all 290 rows.  No hardware claim is made anywhere in
this file.

Hermetic evidence (review finding N1, 2026-12-13): the
coverage-details and teh-hippo checks below read tracked, pinned
fixtures under ``tests/fixtures/`` instead of the private, untracked
``inputs/`` files they originally opened (which made them error in a
clean checkout and then be skipped).  The fixtures are compact,
independently derived extracts of the pinned sources -- every SKU's
``lan_dependency_features`` from the v0.6.8 coverage-details JSON,
and the SKU-token sets actually present in the teh-hippo snapshot
files -- with provenance (source SHA-256, extraction method/date)
recorded in each fixture and in ``tests/fixtures/README.md``;
``tests/fixtures/regenerate_fixtures.py`` re-derives/verifies them.
They are not derived from the production constants under test.

Run: python3 -m unittest tests.test_omitted_triage_v068 -v
"""

from __future__ import annotations

import csv
import enum
import importlib
import json
import pathlib
import sys
import types
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gcwd"

# The historical 82 omitted SKUs (see the count correction above).
# Batch 5 (2026-12-13): 33 exact rows in govee-ble-local 1.10.0,
# 30 wired, so the still-blocked visible set is 52.
EXPECTED_BLOCKED_82: frozenset[str] = frozenset({
    "B7080", "B7081", "B7082",
    "H1141", "H1161", "H1162", "H1163", "H1167", "H1168", "H1370",
    "H14B1", "H3010", "H3011", "H3012", "H3013", "H3270", "H3700",
    "H3810", "H5001", "H5010", "H5020", "H5186", "H6101", "H6103",
    "H611B", "H611Z", "H6123", "H613G", "H6149", "H6164", "H617G",
    "H6192", "H6197", "H61A4", "H6250", "H6611", "H6660", "H6820",
    "H7005", "H7006", "H7007", "H7008", "H7014", "H7085", "H70C6",
    "H70C8", "H7100", "H717C", "H7180", "H7184", "H7205", "H7212",
    "H7214", "H7316", "H8102", "H8120", "H8121", "H8122", "H8131",
    "H8150", "R1250", "R1310", "R1401", "R14A1", "R14B1", "R14C0",
    "R14C1", "R14C2", "R1501", "R16D0", "R1741", "R1810", "R2A80",
    "R2A81", "R3A51", "R60B3", "R617G", "R618D", "R6842", "R6861",
    "R707B", "R707C",
})

WIRED_BATCH5_30: frozenset[str] = frozenset({
    "B7080", "B7081", "B7082", "H1162", "H1163", "H1167", "H1168",
    "H14B1", "H3010", "H3011", "H3012", "H3013", "H3700", "H617G",
    "R1401", "R14A1", "R14B1", "R14C0", "R14C1", "R14C2", "R1501",
    "R1741", "R2A80", "R2A81", "R617G", "R618D", "R6842", "R6861",
    "R707B", "R707C",
})
# R16D0 wired by investigation batch 1 on top of batch 5's 30.
EXPECTED_STILL_BLOCKED_51 = (
    EXPECTED_BLOCKED_82 - WIRED_BATCH5_30 - {"R16D0"})

# Pinned dependency rows (Galorhallen/govee-local-api develop @
# 18aa5338fe3a, SUPPORTED_DEVICES.md): (features, segments, temp range).
# Same 11 rows Batch 4 verified; none of the 82 is among them.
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

ASSET_ONLY_MEANING = "APK membership only; not protocol/live-support/hardware proof"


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
# (Same approach as tests/test_t_fixes.py's _auto_stub and Batch 4.)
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

ColorMode = _ColorMode


def _make_lan(sku):
    hass = SimpleNamespace(data={}, config=SimpleNamespace(config_dir="/tmp"))
    return lan_coord.GoveeLANCoordinator(
        hass, "192.0.2.10", sku, "AABBCCDDEEFF", "AA:BB:CC:DD:EE:FF"
    )


class WorkerDTriageRecordTests(unittest.TestCase):
    def test_record_is_exactly_the_82_remaining_omitted_skus(self):
        # The count correction: 89 omitted rows - 7 LAN-routed omitted
        # SKUs = 82 historical, not Batch 4's "79" (H60B3/H6861/H6871
        # are QUALIFY-track, never omitted).  Merged still-blocked
        # record is 51 after batch 5 (30) + R16D0 (batch 1).
        self.assertEqual(len(EXPECTED_BLOCKED_82), 82)
        self.assertEqual(len(const.WORKERD_OMITTED_STILL_BLOCKED), 51)
        self.assertEqual(set(const.WORKERD_OMITTED_STILL_BLOCKED),
                         set(EXPECTED_STILL_BLOCKED_51))

    def test_record_is_exactly_the_51_still_blocked_omitted_skus(self):
        # 82 historical omitted - 30 wired batch 5 - R16D0 batch 1
        # = 51 (49 unmatched + H613G/H6192 exact-unwired).
        self.assertEqual(len(EXPECTED_BLOCKED_82), 82)
        self.assertEqual(len(WIRED_BATCH5_30), 30)
        self.assertEqual(len(const.WORKERD_OMITTED_STILL_BLOCKED), 51)
        self.assertEqual(set(const.WORKERD_OMITTED_STILL_BLOCKED),
                         set(EXPECTED_STILL_BLOCKED_51))

    def test_no_blocked_sku_is_lan_routed_or_has_a_light_profile(self):
        for sku in EXPECTED_STILL_BLOCKED_51:
            with self.subTest(sku=sku):
                self.assertNotIn(sku, const.BATCH4_LAN_ROUTED_SKUS, sku)
                self.assertNotIn(sku, const.MODEL_PROFILES, sku)

    def test_leads_are_recorded_not_wired(self):
        # Merged leads: H613G/H6192 secret-key exact rows and R1250
        # unmatched stay still-blocked; H1162 power-only appliance
        # wired batch 5 (Music Sync Box functions remain a lead).
        # R16D0 lead was wired by investigation batch 1.
        self.assertEqual(set(const.WORKERD_OMITTED_LEADS),
                         {"H613G", "H6192", "R1250", "H1162"})
        for sku in ("H613G", "H6192", "R1250"):
            self.assertIn(sku, const.WORKERD_OMITTED_STILL_BLOCKED, sku)
            self.assertNotIn(sku, const.BATCH4_LAN_ROUTED_SKUS, sku)
            self.assertNotIn(sku, const.MODEL_PROFILES, sku)
        self.assertNotIn("H1162", const.WORKERD_OMITTED_STILL_BLOCKED)
        self.assertNotIn("H1162", const.BATCH4_LAN_ROUTED_SKUS)
        # R16D0 has its own profile now, never the H6076 alias, and
        # is neither a lead nor still-blocked.
        self.assertNotIn("R16D0", const.WORKERD_OMITTED_LEADS)
        self.assertNotIn("R16D0", const.WORKERD_OMITTED_STILL_BLOCKED)
        self.assertIn("R16D0", const.MODEL_PROFILES)
        self.assertIsNot(const.MODEL_PROFILES["R16D0"],
                         const.MODEL_PROFILES["H6076"])
        # H1162 family: power-only appliance, no light profile.
        self.assertNotIn("H1162", const.MODEL_PROFILES)
        self.assertIn("H1162", const.SIMPLE_POWER_APPLIANCE_MODELS)


class WorkerDLanNegativeTests(unittest.TestCase):
    def test_all_82_stay_on_off_only_under_the_pinned_table(self):
        for sku in sorted(EXPECTED_BLOCKED_82):
            with self.subTest(sku=sku):
                self.assertNotIn(sku, PINNED_LAN_TABLE, sku)
                coord = _make_lan(sku)
                self.assertFalse(coord.is_known_model, sku)
                self.assertEqual(coord.segment_count, 0, sku)
                self.assertEqual(coord.supported_color_modes, {ColorMode.ONOFF}, sku)
                self.assertIsNone(coord.min_color_temp_kelvin, sku)
                self.assertIsNone(coord.max_color_temp_kelvin, sku)

    def test_no_r_prefix_alias_among_the_82(self):
        # R-prefix SKUs are distinct rows (or absent) in the pinned
        # table; none is aliased to an H-prefix sibling by name alone.
        # The pinned table's only R rows are R1630/R6871/R707A, all
        # already recorded by Batch 4 and none of them in this set.
        for sku in sorted(s for s in EXPECTED_BLOCKED_82 if s.startswith("R")):
            with self.subTest(sku=sku):
                self.assertNotIn(sku, const.BATCH4_LAN_ROUTED_SKUS, sku)


class WorkerDStaticEvidenceTests(unittest.TestCase):
    def test_apk_inventory_is_asset_listing_only_for_all_82(self):
        with open(ROOT / "docs" / "APK-SCOPE-INVENTORY.csv", newline="") as handle:
            rows = {row["sku"]: row for row in csv.DictReader(handle)}
        for sku in sorted(EXPECTED_BLOCKED_82):
            with self.subTest(sku=sku):
                self.assertIn(sku, rows, sku)
                self.assertEqual(rows[sku]["meaning"], ASSET_ONLY_MEANING, sku)

    def test_coverage_details_records_no_lan_dependency_for_all_82(self):
        # Tracked fixture extracted from the pinned v0.6.8
        # coverage-details JSON (see tests/fixtures/README.md); it
        # carries lan_dependency_features for all 665 source SKUs,
        # not just the 82 asserted on here.
        fixture_path = (
            ROOT / "tests" / "fixtures"
            / "coverage_details_v068_lan_dependency.json"
        )
        with open(fixture_path) as handle:
            fixture = json.load(handle)
        provenance = fixture["_provenance"]
        self.assertEqual(
            provenance["source_file"],
            "Govee-v0.6.8-Device-Coverage-Details.json",
        )
        self.assertEqual(
            provenance["source_sha256"],
            "31821be0d44e63a292979e2fcad60262d8924a76017349a37cff94734adf9cef",
        )
        self.assertEqual(provenance["pinned_coverage_version"], "v0.6.8")
        details = fixture["lan_dependency_features_by_sku"]
        # The extract is the whole source field, not an all-null stub
        # tailored to this assertion: 665 SKUs, 268 with a recorded
        # LAN dependency (positive control: H1250 = 0x17).
        self.assertEqual(len(details), 665)
        self.assertEqual(
            sum(1 for value in details.values() if value is not None), 268
        )
        self.assertEqual(details["H1250"], 0x17)
        for sku in sorted(EXPECTED_BLOCKED_82):
            with self.subTest(sku=sku):
                self.assertIn(sku, details, sku)
                self.assertIsNone(details[sku], sku)

    def test_no_blocked_sku_appears_in_the_hippo_snapshot(self):
        # Tracked evidence manifest for the pinned teh-hippo snapshot
        # (see tests/fixtures/README.md): per source file, its SHA-256
        # and the SKU-shaped tokens actually present.  Tokens are all
        # possibly-overlapping [BHR][0-9][0-9A-Z]{3} substrings -- the
        # shape of every blocked SKU -- so token-set non-membership is
        # equivalent to the original substring assertion.
        fixture_path = (
            ROOT / "tests" / "fixtures" / "hippo_7a9b07a_sku_tokens.json"
        )
        with open(fixture_path) as handle:
            fixture = json.load(handle)
        provenance = fixture["_provenance"]
        self.assertEqual(provenance["source_repo"], "teh-hippo/ha-govee-led-ble")
        self.assertEqual(provenance["source_commit"], "7a9b07a")
        files = {entry["path"]: entry for entry in fixture["files"]}
        self.assertEqual(
            set(files),
            {
                "custom_components/ha_govee_led_ble/const.py",
                "README.md",
            },
        )
        self.assertEqual(
            files["custom_components/ha_govee_led_ble/const.py"]["sha256"],
            "389d49d87511079e2deb77cc81858fbac4c3c894f696562d48174b1c85693ec5",
        )
        self.assertEqual(
            files["README.md"]["sha256"],
            "e4f7de038fd1817e13504bb2bfc5d6d1910edc78ac48cccacf8b03b92c17e000",
        )
        for path, entry in sorted(files.items()):
            tokens = entry["sku_tokens"]
            # Non-empty, sorted, de-duplicated extract with a positive
            # control (H6076 is in both snapshot files), so an empty
            # or manufactured token set cannot pass vacuously.
            self.assertEqual(len(tokens), 48, path)
            self.assertEqual(tokens, sorted(set(tokens)), path)
            self.assertIn("H6076", tokens, path)
            for sku in sorted(EXPECTED_BLOCKED_82):
                with self.subTest(path=path, sku=sku):
                    self.assertNotIn(sku, tokens, f"{sku} in {path}")


if __name__ == "__main__":
    unittest.main()
