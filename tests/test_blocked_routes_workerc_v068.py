"""Worker C (v0.6.8 blocked queue): exact routes for meat probes /
H5210 / H5081 / H1250 / H601F / H1880, plus the Brady-Woods PyPI
text-only read (R16D0, H1162 family).

Outcome
-------
Routes newly resolved (transport pinned by an exact source; NONE of
these is a wired capability in this tree -- no profile, no entity, no
transport, no alias is added for any of them):

* H5192, H5194 -- AWS IoT ptReal PULL, not local BLE.  lasswellt/
  govee-homeassistant v2026.9.2 (#174/#185, real hardware) proves
  H5192 never volunteers a reading; H5194 is its 4-probe sibling on
  the same transport/registers/checksum (commit 4730b8f, issue #197).
  Recorded in ``const.WORKER_C_RESOLVED_ROUTES_20261213`` and in the
  sensor gap boundaries + REFUSALS.  Implementation in this tree
  stays blocked: there is no AWS IoT account transport here (ptReal
  in this tree is LAN-only).
* H5610 -- BLE advertisement route identified: homebridge-govee
  issue #1425, beta 11.41.1-beta.17 decodes per-probe temperatures
  + base battery from the Bluetooth signal.  The exact byte layout
  is not yet retrieved, so no parser is wired; the boundary records
  the missing piece (the homebridge H5610 commit diff).
* H601F -- Matter-only local route (first Matter-only resolution in
  this queue work; batch 4 recorded 0).  Manual Matter Guide +
  Hubitat "no LAN API, just Matter" + govee-local-api issue #182 an
  open request + absent from the HA govee_light_local list.  This
  tree has no Matter transport, so zone control stays blocked.
* H5081 -- AWS-only (cloud-only): manual is Wi-Fi-only, homebridge
  wiki LAN red / AWS green / BLE red.  No local route exists.
* R16D0 -- Brady-Woods pact-gated BK-firmware row with H6076/H8076,
  admitted at pact (2,1) (PyPI 1.8.0 README).  The row's grammar /
  support tier is still unread, so NO alias is registered; the
  record holds the pact as a lead only.

Still blocked with no route at all: H5196, H5199 (Wi-Fi bases, no
register map), H5210 (FCC grant 2026-11-23, no parser anywhere),
H1250 (zone control re-verified still blocked), H1880 (no row
anywhere checked).  H1162's batch-4 Brady-Woods lead is corrected
to unverified: no H1162 string appears in the PyPI 1.8.0 README
text, so it is not recorded as a route.

No hardware claim is made anywhere in this file: routes are
evidenced, device acceptance is not proven.

Run: python3 -m unittest tests.test_blocked_routes_workerc_v068 -v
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
PKG_NAME = "gcwc"

# Pinned dependency rows (Galorhallen/govee-local-api develop @
# 18aa5338fe3a, SUPPORTED_DEVICES.md) -- same stub table as
# tests/test_exact_routes_v068.py, so lan_coordinator imports cleanly.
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
community = importlib.import_module(f"{PKG_NAME}.community_family_protocol")
sensor_family = importlib.import_module(f"{PKG_NAME}.sensor_family_protocol")
plug = importlib.import_module(f"{PKG_NAME}.plug_protocol")
light_family = importlib.import_module(f"{PKG_NAME}.light_family_protocol")
cloud_api = importlib.import_module(f"{PKG_NAME}.cloud_api")

EXPECTED_WORKER_C_ROUTES = {
    "H5192": "aws_iot_ptreal_pull",
    "H5194": "aws_iot_ptreal_pull",
    "H5610": "ble_advertisement",
    "H601F": "matter_only",
    "H5081": "aws_only",
    "R16D0": "ble_bk_pact_lead",
}


class WorkerCRouteRecordTests(unittest.TestCase):
    def test_record_holds_exactly_the_six_resolved_skus(self):
        self.assertEqual(
            {sku: route for sku, (route, _prov) in
             const.WORKER_C_RESOLVED_ROUTES_20261213.items()},
            EXPECTED_WORKER_C_ROUTES,
        )

    def test_each_route_has_non_empty_provenance(self):
        for sku, (route, provenance) in (
            const.WORKER_C_RESOLVED_ROUTES_20261213.items()
        ):
            with self.subTest(sku=sku):
                self.assertTrue(route)
                self.assertTrue(provenance.strip(), sku)

    def test_r16d0_lead_names_the_pact_but_registers_no_alias(self):
        route, provenance = const.WORKER_C_RESOLVED_ROUTES_20261213["R16D0"]
        self.assertEqual(route, "ble_bk_pact_lead")
        self.assertIn("(2,1)", provenance)
        self.assertIn("H6076", provenance)
        # A lead is not a route: R16D0 gains no profile, no LAN row,
        # no plug/appliance row, and no explicit-model membership.
        self.assertNotIn("R16D0", const.BATCH4_LAN_ROUTED_SKUS)
        self.assertNotIn("R16D0", const.MODEL_PROFILES)
        self.assertNotIn("R16D0", const.PLUG_MODELS)

    def test_h1162_lead_is_not_recorded_as_a_route(self):
        # Batch 4 cited a Brady-Woods "H1162 family" row; the PyPI
        # 1.8.0 README text contains no H1162 string (browser.find,
        # 2026-12-13), so the lead is unverified and must not appear
        # as a resolved route.
        self.assertNotIn("H1162", const.WORKER_C_RESOLVED_ROUTES_20261213)

    def test_no_resolved_sku_gains_a_live_profile(self):
        # A resolved route is not a wired capability: none of these
        # SKUs may appear in an explicit profile, the LAN record, or
        # the plug models after this worker.
        for sku in EXPECTED_WORKER_C_ROUTES:
            with self.subTest(sku=sku):
                self.assertNotIn(sku, const.MODEL_PROFILES, sku)
                self.assertNotIn(sku, const.BATCH4_LAN_ROUTED_SKUS, sku)
                self.assertNotIn(sku, const.PLUG_MODELS, sku)


class WorkerCMeatProbeRouteTests(unittest.TestCase):
    def _boundary(self, sku):
        boundaries = sensor_family.gap_boundaries_for_model(sku)
        self.assertEqual(len(boundaries), 1, sku)
        return boundaries[0]

    def test_h5192_boundary_records_aws_iot_pull_not_ble(self):
        boundary = self._boundary("H5192")
        self.assertFalse(boundary.live_acquisition)
        self.assertIn("AWS IoT", boundary.evidenced)
        self.assertIn("never volunteers", boundary.evidenced)
        self.assertIn("§6.8", boundary.evidenced)
        self.assertIn("no H5192", boundary.evidenced)
        self.assertIn("AWS IoT", boundary.missing)
        self.assertIn("H5198", boundary.evidenced)

    def test_h5194_boundary_records_shared_registers_and_frame_facts(self):
        boundary = self._boundary("H5194")
        self.assertFalse(boundary.live_acquisition)
        self.assertIn("4-probe", boundary.evidenced)
        self.assertIn("4730b8f", boundary.evidenced)
        self.assertIn("issue #197", boundary.evidenced)
        self.assertIn("0x0F", boundary.evidenced)
        self.assertIn("16 bytes apart", boundary.evidenced)
        self.assertIn("0xFFFF", boundary.evidenced)
        self.assertIn("100.0", boundary.evidenced)

    def test_h5196_h5199_stay_blocked_without_a_register_map(self):
        h5196 = self._boundary("H5196")
        self.assertFalse(h5196.live_acquisition)
        self.assertIn("no register map", h5196.evidenced)
        self.assertIn("H5192", h5196.missing)
        h5199 = self._boundary("H5199")
        self.assertFalse(h5199.live_acquisition)
        self.assertIn("no register map", h5199.evidenced)
        # H5199's missing field is the "as H5196" shorthand: it
        # resolves to the H5196 text above, which names H5192.
        self.assertEqual(h5199.missing, "as H5196")

    def test_h5610_boundary_records_ble_route_and_missing_layout(self):
        boundary = self._boundary("H5610")
        self.assertFalse(boundary.live_acquisition)
        self.assertIn("Bluetooth signal", boundary.evidenced)
        self.assertIn("11.41.1-beta.17", boundary.evidenced)
        self.assertIn("1425", boundary.evidenced)
        self.assertIn("advertisement layout", boundary.missing)

    def test_meat_probe_boundaries_still_refuse_live_acquisition(self):
        for sku in ("H5192", "H5194", "H5196", "H5199", "H5610"):
            with self.subTest(sku=sku):
                with self.assertRaises(sensor_family.SourceOnlyAcquisitionError):
                    sensor_family.require_live_acquisition(sku, "meat_probe")


class WorkerCH5210Tests(unittest.TestCase):
    def test_h5210_boundary_records_fcc_grant_and_empty_parser_search(self):
        boundary = sensor_family.source_only_boundary("H5210", "climate")
        self.assertIsNotNone(boundary)
        self.assertFalse(boundary.live_acquisition)
        self.assertIn("2A7VD-H5210", boundary.evidenced)
        self.assertIn("2026-11-23", boundary.evidenced)
        self.assertIn("no H5210", boundary.evidenced)
        with self.assertRaises(sensor_family.SourceOnlyAcquisitionError):
            sensor_family.require_live_acquisition("H5210", "climate")

    def test_h5210_still_refused(self):
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H5210")


class WorkerCH5081Tests(unittest.TestCase):
    def test_h5081_refusal_records_aws_only(self):
        text = community.REFUSALS["H5081"]
        self.assertIn("Wi-Fi-only", text)
        self.assertIn("AWS green", text)
        self.assertIn("BLE red", text)
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H5081")

    def test_h5081_plug_row_still_insufficient_evidence(self):
        row = plug.capability_for("H5081")
        self.assertEqual(row.verdict, "insufficient_evidence")
        self.assertIsNone(row.goods_type)
        self.assertIn("AWS-only", row.evidence)
        self.assertNotIn("H5081", const.PLUG_MODELS)


class WorkerCH601FTests(unittest.TestCase):
    def test_h601f_refusal_records_matter_only(self):
        text = community.REFUSALS["H601F"]
        self.assertIn("Matter-only", text)
        self.assertIn("no LAN API, just Matter", text)
        self.assertIn("#182", text)
        self.assertIn("no Matter transport", text)
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H601F")

    def test_h601f_has_no_lan_row_and_only_cloud_zones(self):
        self.assertNotIn("H601F", const.BATCH4_LAN_ROUTED_SKUS)
        # Cloud segmented zones exist (main 6, ring 0-5) -- that is
        # the cloud path, not a local route: the local route is
        # Matter-only, and no local zone serializer exists.
        self.assertIn("H601F", cloud_api.SEGMENTED_ZONE_MODELS)
        self.assertEqual(
            cloud_api.SEGMENTED_ZONE_MODELS["H601F"],
            (
                ("mainLightToggle", "Main Light", (6,)),
                ("backgroundLightToggle", "Background Light", (0, 1, 2, 3, 4, 5)),
            ),
        )


class WorkerCH1250H1880Tests(unittest.TestCase):
    def test_h1250_reverified_still_blocked(self):
        text = community.REFUSALS["H1250"]
        self.assertIn("re-verified 2026-12-13", text)
        self.assertIn("#1333", text)
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H1250")
        index = light_family.FamilyVerdictIndex()
        self.assertIs(
            index.verdict_for_model("H1250"),
            light_family.LocalVerdict.INSUFFICIENT_EVIDENCE,
        )

    def test_h1880_still_blocked_with_no_row_anywhere(self):
        text = community.REFUSALS["H1880"]
        self.assertIn("no BLE/projector-grammar row anywhere", text)
        self.assertIn("homebridge wiki", text)
        with self.assertRaises(community.InsufficientEvidenceError):
            community.require_evidenced("H1880")
        index = light_family.FamilyVerdictIndex()
        self.assertIs(
            index.verdict_for_model("H1880"),
            light_family.LocalVerdict.INSUFFICIENT_EVIDENCE,
        )


if __name__ == "__main__":
    unittest.main()
