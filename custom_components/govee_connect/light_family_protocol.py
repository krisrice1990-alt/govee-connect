"""Verdict table for remaining Govee light families (pure, no HA imports).

No new frame builder/parser lives here.  In the evidence readable for the
2026-12-12 inventory (``const.py``, ``protocol_core.py``,
``legacy_family_protocol.py``, ``docs/BLE_EVIDENCE.md``, ``docs/SUPPORT.md``,
``docs/GOVEE_BLE.md`` and ``WORLD-RESEARCH.md``) there was no BLE light gap
whose exact wire layout is proven per model and not already implemented
elsewhere:

* the encrypted family (H3001, ``encryption_required_version=2``) and the
  alternate-characteristic family (H615B) already have dedicated profiles
  and transforms in ``const.py`` / ``legacy_family_protocol.py``;
* scene/music/segment/native-white variants for the 378 legacy-generic RGB
  models are explicitly *not* established by their sources (those profiles
  expose only power, brightness and static RGB);
* the zone-frame models H1250/H601F are named as protocol exceptions in
  ``const.py`` but no frame layout for them exists in the readable tree;
* the native colour-temperature sentinel sketched in ``docs/GOVEE_BLE.md``
  is a secondary-source description with an ambiguous byte index and no
  per-model proof, so encoding it would be guessing.

Presence in ``localSkuComponentConfigs.json`` is app-local SKU
configuration, not wire proof (``docs/BLE_EVIDENCE.md`` rule 4), and no
equivalence is inferred from a model name alone.  Until an exact,
SKU-specific serializer layout plus a fixture exists, the honest local
verdict for those gaps is ``insufficient_evidence`` and callers must not
send invented frames.  ``require_implementable`` enforces that.
This verdict table is intentionally not imported by production
code (the live profiles live in ``const.py``); it is the evidence
record exercised by tests.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class LocalVerdict(StrEnum):
    """Local-support verdict for one family (cloud is never a substitute)."""

    IMPLEMENTABLE_LOCAL = "implementable_local"
    CLOUD_ONLY_UNSUPPORTED_LOCALLY = "cloud_only_unsupported_locally"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


@dataclass(frozen=True, slots=True)
class FamilyVerdict:
    """One inventory row: family, verdict, model count and the reason."""

    family: str
    verdict: LocalVerdict
    models: int | None  # None = count not established in readable evidence
    basis: str


# Counts recounted from const.py 2026-12-13 (AST count of the
# MODEL_PROFILES dict + generic tuples; the earlier 401/437 claim
# was stale):
# 440 BLE light profiles = 40 explicit dict rows (incl. H619Z
# experimental 0x15 whole-strip, Mezzle) +
# 378 legacy-generic (59 portable-list + 319 Homebridge-default; H1232/H1252 explicit ceiling profiles since 0.6.5)
# + H3001 + H615B + 14 batch-1 explicit teh-hippo ports (H6127/H61E5/
# H7029/H70C2 full; H1A43/H6020/H60B2/H6117/H612A/H618A/H619A/H605C/
# H8604/H6093 partial) + 4 worker-a explicit H6181-family ports
# (H6138/H6139/H6159/H6182, 2026-12-13).  Generic rows are catalogue-derived basic
# control (SupportQuality.CATALOGUE_DERIVED), not per-model
# supported proof.  Feature-gap rows overlap model rows and are
# not additive.  The rich/basic explicit split below is the
# earlier inventory's categorisation of the explicit rows and
# does not sum to 39 on its own (sibling/source-derived rows
# such as H618C/H617F and community dialect corrections were
# added after that split was drawn); it was not re-derived here.
FAMILY_VERDICTS: tuple[FamilyVerdict, ...] = (
    FamilyVerdict("ble_rich_explicit", LocalVerdict.IMPLEMENTABLE_LOCAL, 23,
                  "explicit grammars/status/effects already in const.py + protocol_core.py"),
    FamilyVerdict("ble_basic_explicit", LocalVerdict.IMPLEMENTABLE_LOCAL, 11,
                  "power/brightness/static only; no CT/scene/status claimed"),
    FamilyVerdict("ble_legacy_generic_rgb", LocalVerdict.IMPLEMENTABLE_LOCAL, 378,
                  "legacy 02/RGB raw-brightness envelope; catalogue-derived basic operations only, not per-model supported proof"),
    FamilyVerdict("ble_encrypted_h3001", LocalVerdict.IMPLEMENTABLE_LOCAL, 1,
                  "encryption v2 + FF/00 mask transform already implemented"),
    FamilyVerdict("ble_alt_characteristic_h615b", LocalVerdict.IMPLEMENTABLE_LOCAL, 1,
                  "alternate write characteristic already in profile"),
    FamilyVerdict("ble_zone_frame_h1250_h601f", LocalVerdict.INSUFFICIENT_EVIDENCE, 2,
                  "no BLE zone layout; H601F zones wired via cloud segmented caps, "
                  "H1250 zone path is account/AWS-only (dead cloud toggles, LAN ptReal ignored)"),
    FamilyVerdict("ble_scene_music_segment_generic", LocalVerdict.INSUFFICIENT_EVIDENCE, 378,
                  "feature gap overlapping ble_legacy_generic_rgb; not established per model"),
    FamilyVerdict("ble_native_ct_sentinel_generic", LocalVerdict.INSUFFICIENT_EVIDENCE, None,
                  "secondary-source sketch, ambiguous byte index, no per-model proof"),
    FamilyVerdict("lan_whole_light", LocalVerdict.IMPLEMENTABLE_LOCAL, None,
                  "official LAN JSON via govee-local-api registry; unknown SKU on/off only"),
    FamilyVerdict("lan_ptreal_segments_scenes", LocalVerdict.IMPLEMENTABLE_LOCAL, None,
                  "per-model ptReal only, optimistic state; not universal (e.g. H60A6)"),
    FamilyVerdict("lan_razer_raw_channel", LocalVerdict.INSUFFICIENT_EVIDENCE, None,
                  "model/firmware-specific acceptance; no exact per-model gate in tree"),
    FamilyVerdict("tv_dreamview_ble", LocalVerdict.IMPLEMENTABLE_LOCAL, 4,
                  "H6097/H6099/H66A0/H6199 video+DreamView grammars already implemented"),
    FamilyVerdict("water_timer_h5901_h5044", LocalVerdict.INSUFFICIENT_EVIDENCE, 2,
                  "BLE-direct claim only; cloud capability unproven, needs account dump"),
    FamilyVerdict("leak_detectors_hubs", LocalVerdict.INSUFFICIENT_EVIDENCE, None,
                  "no local path proven; leak alerts not in Developer API either"),
    FamilyVerdict("cameras", LocalVerdict.INSUFFICIENT_EVIDENCE, 0,
                  "no proven Govee security/IP camera model or RTSP/ONVIF path found"),
    FamilyVerdict("matter_only", LocalVerdict.INSUFFICIENT_EVIDENCE, None,
                  "revision-gated; route via HA Matter, do not re-implement or infer by SKU"),
    FamilyVerdict("gateway_wifi_sensors", LocalVerdict.CLOUD_ONLY_UNSUPPORTED_LOCALLY, None,
                  "gateway/Wi-Fi sensor values only where Developer API reports them"),
    FamilyVerdict("ice_makers_ble_power_status", LocalVerdict.IMPLEMENTABLE_LOCAL, 3,
                  "H7172/H7178/H717D APK power/work-status frames in appliance_protocol.py"),
    FamilyVerdict("kettles_ble_power_temperature", LocalVerdict.IMPLEMENTABLE_LOCAL, 3,
                  "H7170/H7171/H7175 power + RealTimeTemController read already implemented"),
    FamilyVerdict("appliance_modes_beyond_power", LocalVerdict.CLOUD_ONLY_UNSUPPORTED_LOCALLY, 54,
                  "54 simple-power appliance models; modes/sensors/interlocks not local-proven"),
    FamilyVerdict("plugs_ble_energy", LocalVerdict.INSUFFICIENT_EVIDENCE, None,
                  "community reports (e.g. H5086 energy) but no plug profile/frame in this tree"),
)

# H1232/H1252 ceiling zone frames were ported 2026-12-13
# (experimental explicit profiles, community_ports_protocol §6).
# Generic-row models with richer evidenced layouts that are NOT
# ported: basic catalogue control only, richer features refused
# by the profile's command_operations.  Do not upgrade these to
# SUPPORTED or invent zone/segment frames from the generic row.
KNOWN_RICHER_EVIDENCE_NOT_PORTED: dict[str, str] = {
    # Worker-a (2026-12-13) wired H6138/H6139/H6159/H6182 (H6181
    # family); their entries were removed here when the port landed.
    "H1771": "explicit teh-hippo profile (own H1771 command/ack/"
             "status/setting/bulk/effect/music family) not ported; "
             "generic basic row only",
    "H1AB2": "explicit teh-hippo profile (own H1AB2 command/ack/"
             "status/setting/effect/music family, h1ab2-accumulation "
             "codec) not ported; generic basic row only",
    "H705A": "explicit teh-hippo profile (own H705A command/status/"
             "music family, configured_strings 0x0f + refresh_ic "
             "0x42) not ported; generic basic row only",
    "H607C": "explicit teh-hippo profile (own H607C command/ack/"
             "status/setting/effect/music/dreamview family, narrower "
             "H617A dialect, 13 segments) not ported; generic basic "
             "row only. Do NOT silently map to H617A",
    "H618C": "sibling-inherited H617A profile, source-derived "
             "(sku_ic 30 IC, H618CSceneConfig STATIC/RGB/RGBIC); "
             "no exact-SKU serializer trace in 7.6.21",
    "H617F": "sibling-inherited H617A profile, source-derived "
             "(sku_ic 45 IC, H617FSceneConfig STATIC/RGB/RGBIC); "
             "no exact-SKU serializer trace in 7.6.21. teh-hippo "
             "@7a9b07a music variants (H617F_MUSIC_VARIANTS), "
             "static_readback_gradual and advanced scene carrier "
             "(29884, 41599) ported 2026-12-13 (batch 1); the "
             "sibling-inherited basis is unchanged and scene "
             "identity/version fields have no repo field",
    "H5161": "sibling-inherited goodsType-90 three-outlet strip "
             "family, source-derived; no H5161 SKU string or "
             "registration trace in 7.6.21 (H5160 is named)",
}

# Exact named models whose verdict differs from an unknown model.  This is
# deliberately not a catalogue: absence here means "not proven", never
# "same as a sibling".
_MODEL_VERDICTS: dict[str, LocalVerdict] = {
    "H3001": LocalVerdict.IMPLEMENTABLE_LOCAL,
    "H615B": LocalVerdict.IMPLEMENTABLE_LOCAL,
    "H1250": LocalVerdict.INSUFFICIENT_EVIDENCE,
    "H601F": LocalVerdict.INSUFFICIENT_EVIDENCE,
    "H619Z": LocalVerdict.IMPLEMENTABLE_LOCAL,
    "H1880": LocalVerdict.INSUFFICIENT_EVIDENCE,
    "H5901": LocalVerdict.INSUFFICIENT_EVIDENCE,
    "H5044": LocalVerdict.INSUFFICIENT_EVIDENCE,
}


class NotImplementableLocallyError(ValueError):
    """Raised when a caller tries to build frames without exact evidence."""


class FamilyVerdictIndex:
    """Stateful lookup over FAMILY_VERDICTS; unknown stays unproven."""

    def __init__(self, rows: tuple[FamilyVerdict, ...] = FAMILY_VERDICTS) -> None:
        self._rows = {row.family: row for row in rows}
        if len(self._rows) != len(rows):
            raise ValueError("duplicate family row")
        self.lookups = 0
        self.unknown_lookups = 0

    def family(self, family: str) -> FamilyVerdict | None:
        self.lookups += 1
        row = self._rows.get(family)
        if row is None:
            self.unknown_lookups += 1
        return row

    def verdict_for_model(self, model: str) -> LocalVerdict:
        """Exact named models only; no equivalence from model name alone."""
        self.lookups += 1
        verdict = _MODEL_VERDICTS.get(model.strip().upper())
        if verdict is None:
            self.unknown_lookups += 1
            return LocalVerdict.INSUFFICIENT_EVIDENCE
        return verdict

    def require_implementable(self, family: str) -> FamilyVerdict:
        """Return the row iff local frames may be built for it, else raise."""
        row = self.family(family)
        if row is None or row.verdict is not LocalVerdict.IMPLEMENTABLE_LOCAL:
            verdict = row.verdict.value if row else LocalVerdict.INSUFFICIENT_EVIDENCE.value
            raise NotImplementableLocallyError(
                f"{family}: {verdict}; do not send invented local frames"
            )
        return row

    def counts(self) -> dict[LocalVerdict, int]:
        result = {verdict: 0 for verdict in LocalVerdict}
        for row in self._rows.values():
            result[row.verdict] += 1
        return result
