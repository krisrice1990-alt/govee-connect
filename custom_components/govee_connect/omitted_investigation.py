"""Omitted-set investigation registry (2026-12-13; pure data).

Provenance: uncle investigation Results MD + 82-omitted CSV
against govee-ble-local 1.10.0 generated routes
(``82-omitted-generated-routes-1.10.0.json``, SHA-256 verified
against the evidence packet).  Of the 82 omitted SKUs, 33 have
an exact generated row: 32 app-traced and 1 modelled (R1741 --
modelled, not app-traced, and labelled so everywhere).  The
other 49 have no exact row and remain visible/blocked exactly
as listed in :data:`OMITTED_UNMATCHED_49`.

Batch 5 wiring outcome: 30 of the 33 exact rows are wired
(29 app-traced + R1741 modelled).  Three exact rows are not
wired here:

* R16D0 -- owned by the R16D0/H5610 batch; left to it.
* H613G, H6192 -- ``secret_key_pairing`` encryption; the light
  coordinator has no secret-key B1/B2 session (only the plug
  coordinator does, with a different frame-encryption version),
  so no profile is registered rather than compounding a
  guessed session.

Community generated routes are MIT-licensed (Brady Woods,
govee-ble-local; see LICENSE.govee-ble-local-MIT and NOTICE).
Protocol facts are implemented in this tree's original profile
code; no proprietary decompile is copied.  Nothing here is
hardware-proven.

Per-row pact/firmware/model overrides are preserved in this
registry and applied in ``const.device_profile``: the full row
is served only at a positively advertised pact in the row's
pact list; unknown, partial or unsupported pact identities get
a no-write restricted profile (F3 -- no generic
power/brightness sibling fallback is evidenced), by-pact
Kelvin ranges replace the base range, and R1401's firmware
Kelvin override applies at soft >= 1.00.15.  Scene-capable rows get no scenes (no per-SKU scene
catalogue in this tree), status/music/effect routes
are not claimed (R2A80/R2A81 gradual excepted, see rows), and R/B-prefix advertised names are unproven
(manual setup; name resolution only gates on known models).
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "OMITTED_EXACT_33",
    "OMITTED_UNMATCHED_49",
    "OMITTED_UNMATCHED_49_BLOCKERS",
    "OmittedRow",
    "omitted_unmatched_blocker",
]


@dataclass(frozen=True, slots=True)
class OmittedRow:
    sku: str
    goods_type: int
    family: str
    support: str  # "app_traced" | "modelled"
    pacts: tuple[tuple[int, int], ...]
    capabilities: tuple[str, ...]
    kelvin_range: tuple[int, int] | None
    encryption: str = "none"
    account_lock: bool = False
    segment_count: int = 0
    segment_group_size: int = 0
    segment_color_temp: bool = False
    brightness_range: tuple[int, int] = (1, 100)
    # pact -> Kelvin range override
    kelvin_by_pact: tuple[tuple[tuple[int, int], tuple[int, int]], ...] = ()
    # (min soft version, Kelvin range) firmware override
    kelvin_by_firmware: tuple[str, tuple[int, int]] | None = None
    wired: bool = True
    partial: str = ""  # wired-but-partial / not-wired reason


def _row(sku, goods, family, pacts, caps, kelvin, **kw):
    return OmittedRow(sku, goods, family, kw.pop("support", "app_traced"),
                      tuple(pacts), tuple(caps), kelvin, **kw)


_RGB_CT = ("power", "brightness", "rgb", "color_temp")
_SEG = _RGB_CT + ("segments",)

OMITTED_EXACT_33: dict[str, OmittedRow] = {row.sku: row for row in (
    # bulblightv3 (h6006 scheme, rgb_kelvin_tint, whole-bulb 0x0D)
    _row("R1501", 111, "bulblightv3", ((1, 1), (2, 1)),
         _RGB_CT + ("scenes",), (2700, 6500),
         partial="scenes not wired (no per-SKU catalogue)"),
    _row("R14C2", 342, "bulblightv3", ((1, 1), (3, 1)), _RGB_CT,
         (2000, 6500)),  # model override
    _row("R14C0", 342, "bulblightv3", ((1, 1), (3, 1)), _RGB_CT,
         (2700, 6500)),
    _row("R14A1", 342, "bulblightv3", ((1, 1), (3, 1)), _RGB_CT,
         (1000, 10000)),  # model override
    _row("R14C1", 342, "bulblightv3", ((1, 1), (3, 1)), _RGB_CT,
         (2700, 6500)),
    _row("R1401", 348, "bulblightv3", ((1, 1), (3, 1), (3, 2)),
         _RGB_CT + ("scenes",), (2700, 6500),
         kelvin_by_firmware=("1.00.15", (1000, 10000)),
         partial="scenes not wired (no per-SKU catalogue)"),
    _row("R14B1", 408, "bulblightv3", ((1, 1), (1, 2)),
         _RGB_CT + ("scenes",), (2700, 6500),
         partial="scenes not wired (no per-SKU catalogue); "
                 "row model H14B1"),
    _row("H14B1", 408, "bulblightv3", ((1, 1), (1, 2)),
         _RGB_CT + ("scenes",), (2700, 6500),
         partial="scenes not wired (no per-SKU catalogue)"),
    # rgbiclight (h60a6, f_15_01 + f_a5 color_group, 15 segments)
    _row("R617G", 351, "rgbiclight", ((1, 1), (1, 2)), _SEG,
         (2700, 6500), segment_count=15, segment_group_size=4,
         kelvin_by_pact=(((1, 2), (2000, 9000)),)),
    _row("H617G", 351, "rgbiclight", ((1, 1), (1, 2)), _SEG,
         (2700, 6500), segment_count=15, segment_group_size=4,
         kelvin_by_pact=(((1, 2), (2000, 9000)),)),
    _row("R618D", 352, "rgbiclight", ((1, 1), (1, 2)), _SEG,
         (2700, 6500), segment_count=15, segment_group_size=4,
         kelvin_by_pact=(((1, 2), (2000, 9000)),),
         partial="row model H618G"),
    # stringlightv2 -- secret-key session missing in light coordinator
    _row("H613G", 2, "stringlightv2",
         ((2, 1), (1, 1), (2, 2), (1, 2), (10, 1), (10, 2)),
         _RGB_CT, (2000, 9000), encryption="secret_key_pairing",
         brightness_range=(20, 254), wired=False,
         partial="not wired: secret_key_pairing session not in "
                 "light coordinator (by-pact 10,1/10,2 brightness "
                 "1..100 preserved here)"),
    _row("H6192", 143, "stringlightv2", ((1, 1),), _RGB_CT,
         (2000, 9000), encryption="secret_key_pairing", wired=False,
         partial="not wired: secret_key_pairing session not in "
                 "light coordinator"),
    # straightfloorlamp -- owning batch
    _row("R16D0", 69, "straightfloorlamp", ((2, 1),),
         _SEG + ("scenes",), (2700, 6500), segment_count=7,
         wired=False,
         partial="not wired in batch 5: R16D0/H5610 owning batch"),
    # h1741 -- the one modelled row
    _row("R1741", 365, "h1741", ((1, 1), (1, 2)), _SEG, (2700, 6500),
         support="modelled", segment_count=8, segment_group_size=3,
         partial="modelled, not app-traced"),
    # h1162 accessory power-only (f_01 light_nonzero)
    _row("H1162", 87, "h1162", ((1, 1),), ("power",), None,
         partial="power only; controller/group/music functions "
                 "not claimed"),
    _row("H1163", 137, "h1162", ((1, 1),), ("power",), None,
         partial="power only"),
    _row("H1167", 182, "h1162", ((1, 1),), ("power",), None,
         partial="power only"),
    _row("H1168", 186, "h1162", ((1, 1),), ("power",), None,
         partial="power only (f_07_07 signed form not wired)"),
    # h6840 (h6006, rgb_kelvin_0d_nocct)
    _row("R6842", 381, "h6840", ((1, 1),), _RGB_CT, (2000, 9000),
         partial="RGB/power/brightness wired; colour temperature "
                 "not enabled (0d_nocct parse, no CT serializer)"),
    # h6609
    _row("R6861", 362, "h6609", ((1, 1),), _SEG, (2700, 9000),
         segment_count=10, segment_group_size=4,
         segment_color_temp=True),
    # pact_h6099 (static f_15_01; no video/DreamView inherited)
    _row("R2A80", 327, "pact_h6099", ((1, 1), (2, 1)),
         _SEG + ("gradual",), (2700, 6500), segment_count=14,
         segment_group_size=4, segment_color_temp=True,
         partial="gradual switch wired experimental 2026-12-13 "
                 "(f175b9e queue: row capability + traced "
                 "GradualChangeBleWifiController 33 A3/AA A3, "
                 "verified readback, exact-pact gated); segment "
                 "brightness groups [[0,1,2],[3,4,5,6],[7,8,9],"
                 "[10,11,12,13]] recorded on the profile, group "
                 "size 4 remains read-grouping approximation "
                 "only; row model H66A0"),
    _row("R2A81", 327, "pact_h6099", ((1, 1), (2, 1)),
         _SEG + ("gradual",), (2700, 6500), segment_count=14,
         segment_group_size=4, segment_color_temp=True,
         partial="gradual switch wired experimental 2026-12-13 "
                 "as R2A80; uneven segment brightness groups "
                 "as R2A80; row model H66A0"),
    # h7080 (pact 2,1 only)
    _row("B7080", 45, "h7080", ((2, 1),), _SEG + ("scenes",),
         (2000, 9000), segment_count=4, segment_group_size=3,
         segment_color_temp=True,
         partial="scenes not wired (no per-SKU catalogue)"),
    _row("B7081", 55, "h7080", ((2, 1),), _SEG + ("scenes",),
         (2000, 9000), segment_count=8, segment_group_size=3,
         segment_color_temp=True,
         partial="scenes not wired (no per-SKU catalogue)"),
    _row("B7082", 56, "h7080", ((2, 1),), _SEG + ("scenes",),
         (2000, 9000), segment_count=6, segment_group_size=3,
         segment_color_temp=True,
         partial="scenes not wired (no per-SKU catalogue)"),
    # h7020 goods411: no f_15_01 static form in wire map
    _row("H3013", 411, "h7020", ((1, 1),), _RGB_CT, (1000, 10000),
         segment_count=15, segment_group_size=4,
         partial="power/brightness only; RGB/CT/segment static "
                 "form for goods411 not in wire map"),
    _row("H3012", 411, "h7020", ((1, 1),), _RGB_CT, (1000, 10000),
         segment_count=15, segment_group_size=4,
         partial="power/brightness only; RGB/CT/segment static "
                 "form for goods411 not in wire map"),
    _row("H3010", 411, "h7020", ((1, 1),), _RGB_CT, (1000, 10000),
         segment_count=15, segment_group_size=4,
         partial="power/brightness only; RGB/CT/segment static "
                 "form for goods411 not in wire map"),
    _row("H3011", 411, "h7020", ((1, 1),), _RGB_CT, (1000, 10000),
         segment_count=15, segment_group_size=4,
         partial="power/brightness only; RGB/CT/segment static "
                 "form for goods411 not in wire map"),
    # h707a
    _row("R707B", 326, "h707a", ((1, 1), (2, 1), (3, 1)), _SEG,
         (2700, 6500), segment_count=9, segment_group_size=4,
         segment_color_temp=True,
         kelvin_by_pact=(((3, 1), (1000, 10000)),)),
    _row("R707C", 326, "h707a", ((1, 1), (2, 1), (3, 1)), _SEG,
         (2700, 6500), segment_count=12, segment_group_size=4,
         segment_color_temp=True,
         kelvin_by_pact=(((3, 1), (1000, 10000)),)),
    # h3700
    _row("H3700", 383, "h3700", ((1, 1),), _SEG, (1000, 10000),
         segment_count=4, segment_group_size=4,
         segment_color_temp=True),
)}

#: 49 omitted SKUs with no exact generated row in 1.10.0.
#: They remain visible/blocked exactly; R1250 overlaps the
#: richer/H1250 batch and is left to it.
OMITTED_UNMATCHED_49: frozenset[str] = frozenset({
    "H1141", "H1161", "H1370", "H3270", "H3810", "H5001", "H5010",
    "H5020", "H5186", "H6101", "H6103", "H611B", "H611Z", "H6123",
    "H6149", "H6164", "H6197", "H61A4", "H6250", "H6611", "H6660",
    "H6820", "H7005", "H7006", "H7007", "H7008", "H7014", "H7085",
    "H70C6", "H70C8", "H7100", "H717C", "H7180", "H7184", "H7205",
    "H7212", "H7214", "H7316", "H8102", "H8120", "H8121", "H8122",
    "H8131", "H8150", "R1250", "R1310", "R1810", "R3A51", "R60B3",
})

#: Queue-B (91650c5) per-SKU precise blocker for the 49 unmatched:
#: (category from the 91650c5 coverage name/assets, the single
#: artifact that would unblock investigation).  Checked against the
#: 91650c5 evidence supplement/traces: no caller, serializer or
#: session for any of the 49 appears there (supplement is DIY/music/
#: N3 constants; traces are generic controllers/comm + H5901), and
#: none has an exact generated row, LAN row or profile in this tree.
#: Category is identity evidence only -- no grammar, radio or
#: sibling layout is inferred from it.
OMITTED_UNMATCHED_49_BLOCKERS: dict[str, tuple[str, str]] = {
    "H1141": ('light (Linear Pendant Light, 7.7.10 assets only)', 'exact goods/pact row or APK caller trace naming its BLE/LAN grammar'),
    "H1161": ('sync accessory (Govee Sync)', 'exact caller/session trace for its sync/group functions (no light grammar inherited from H1162)'),
    "H1370": ('ceiling fan light', 'exact goods/pact row separating fan and light grammars'),
    "H3270": ('light (TriBeam Spotlights, 7.7.10 only)', 'exact goods/pact row or caller trace'),
    "H3810": ('light (Outdoor Laser Light, 7.7.10 only)', 'exact goods/pact row or caller trace'),
    "H5001": ('smart switch (no localSkuComponentConfigs)', 'transport evidence: BLE/LAN/Matter caller trace or manual stating radio'),
    "H5010": ('body-fat scale', 'advertisement/GATT layout capture with displayed weight/composition'),
    "H5020": ('jump rope', 'advertisement/GATT layout capture with displayed count'),
    "H5186": ('unknown (sku_ic only)', 'product identity + transport evidence for this SKU'),
    "H6101": ('TV backlight (7.7.10 drops local config)', 'exact goods/pact row; camera/video functions separately traced'),
    "H6103": ('unknown light-family (local config only, 7.6.21)', 'product identity + exact goods/pact row'),
    "H611B": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H611Z": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H6123": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H6149": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H6164": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H6197": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H61A4": ('unknown light-family (7.6.21 local config only)', 'product identity + exact goods/pact row'),
    "H6250": ('string lights (2-in-1)', 'exact goods/pact row incl. encryption/session kind'),
    "H6611": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H6660": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H6820": ('unknown light-family', 'product identity + exact goods/pact row'),
    "H7005": ('unknown appliance (sku_ic only)', 'product identity + transport/caller trace'),
    "H7006": ('unknown appliance (sku_ic only)', 'product identity + transport/caller trace'),
    "H7007": ('unknown appliance (sku_ic only)', 'product identity + transport/caller trace'),
    "H7008": ('unknown appliance (sku_ic only)', 'product identity + transport/caller trace'),
    "H7014": ('smart plug (no local config)', 'BLE/LAN/Matter transport evidence; plug mask/secret layout must not be inherited by name'),
    "H7085": ('unknown (sku_ic only)', 'product identity + transport evidence'),
    "H70C6": ('unknown light-family (local config only)', 'product identity + exact goods/pact row'),
    "H70C8": ('unknown light-family (local config only)', 'product identity + exact goods/pact row'),
    "H7100": ('tower fan', 'exact fan family/controller serializer trace (H710x siblings not inherited)'),
    "H717C": ('unknown appliance (sku_ic only)', 'product identity + transport/caller trace'),
    "H7180": ('rice cooker', 'transport/caller trace for cook controls/status'),
    "H7184": ('kitchen composter', 'transport/caller trace'),
    "H7205": ('doorbell (Wi-Fi camera class)', 'local session/auth + motion/photo route evidence; no generic camera route invented'),
    "H7212": ('baby monitor (Wi-Fi camera class)', 'local session/auth + stream/event route evidence'),
    "H7214": ('baby monitor (Wi-Fi camera class)', 'local session/auth + stream/event route evidence'),
    "H7316": ('unknown appliance (sku_ic only)', 'product identity + transport/caller trace'),
    "H8102": ('ice-cream maker', 'transport/caller trace (ice-maker siblings not inherited)'),
    "H8120": ('ice maker', 'exact controller serializer trace for this SKU'),
    "H8121": ('ice maker', 'exact controller serializer trace for this SKU'),
    "H8122": ('ice maker', 'exact controller serializer trace for this SKU'),
    "H8131": ('ice maker', 'exact controller serializer trace for this SKU'),
    "H8150": ('ice maker', 'exact controller serializer trace for this SKU'),
    "R1250": ('ceiling light (R-prefix of H1250 family, unmatched)', 'exact row tying R1250 to a grammar; H1250 LAN/zone evidence not inherited by prefix'),
    "R1310": ('ceiling fan light (R-prefix)', 'exact goods/pact row separating fan/light grammars'),
    "R1810": ('star projector (R-prefix)', 'exact goods/pact row; H1880 projector evidence not inherited'),
    "R3A51": ('permanent lights (R-prefix)', 'exact goods/pact row incl. segment layout'),
    "R60B3": ('floor lamp (R-prefix)', 'exact goods/pact row; H60B3 LAN row not inherited by prefix'),
}


def omitted_unmatched_blocker(sku: str) -> tuple[str, str] | None:
    """(category, single unblocking artifact) for a 49 SKU, else None."""
    return OMITTED_UNMATCHED_49_BLOCKERS.get((sku or "").strip().upper())
