"""Small, dependency-free view of govee-local-api LAN capabilities.

The integer values intentionally match ``govee_local_api.GoveeLightFeatures``.
Keeping the conversion here lets this integration test its Home Assistant
surface without maintaining a competing SKU registry.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import IntFlag
from typing import Any


class LanLightFeature(IntFlag):
    """Feature bits supplied by govee-local-api for a LAN SKU."""

    RGB = 0x01
    COLOR_TEMPERATURE = 0x02
    BRIGHTNESS = 0x04
    SEGMENT_CONTROL = 0x08
    SCENES = 0x10


# Capability provenance values.  The installed dependency table is the
# runtime source of truth when it rows a SKU; the recorded develop
# table (const.BATCH4_LAN_ROUTED_SKUS, govee-local-api develop @
# 18aa5338fe3a) only fills SKUs the installed version does not row
# yet, and is labelled as such -- it is not hardware proof and not a
# claim that the installed dependency declares the SKU.
LAN_CAPABILITY_SOURCE_INSTALLED = "installed_dependency"
LAN_CAPABILITY_SOURCE_RECORDED = "recorded_develop_table_18aa5338"
LAN_CAPABILITY_SOURCE_RECORDED_WHOLE_LIGHT = (
    "recorded_whole_light_dependency_row"
)
LAN_CAPABILITY_SOURCE_OFFICIAL_WLAN_GUIDE = "official_govee_wlan_guide"
LAN_CAPABILITY_SOURCE_UNKNOWN = "unknown"

# Whole-light-only LAN SKUs (batch B, 2026-12-13): the dependency
# declares whole-light RGB / colour temperature / brightness / scenes
# for these SKUs, but segment/zone control over LAN is refused by
# exact evidence, so SEGMENT_CONTROL is stripped even when a newer
# dependency table rows segments for the SKU.
#
# H1250 ceiling light: govee-local-api 3.3.1
# GOVEE_LIGHT_CAPABILITIES[H1250] as recorded in the v0.6.8 coverage
# details (lan_dependency_features=23=0x17, segment count=0,
# "power/status (controller), RGB, Kelvin, brightness, scenes;
# CONDITIONAL on firmware LAN API") and the uncle 5b22814 queue row
# (same declaration).  The develop table @18aa5338 rows it 0x1F with
# 17 segments, but homebridge-govee #1333 evidence is that H1250
# ignores LAN ptReal, its main panel is segment 16 (outside the
# cloud segmented range 0-15) and its cloud main/background toggles
# are dead -- so zones stay refused and only the whole-light bits
# (0x17, 2000-9000 K from the pinned row) are exposed.  Firmware LAN
# API acceptance is conditional/unverified; users will report back.
WHOLE_LIGHT_ONLY_LAN_RECORDS: dict[str, tuple[int, int, tuple[int, int]]] = {
    "H1250": (0x17, 0, (2000, 9000)),
    # H1880 Tri-Zone Galaxy Light Projector (final batch A,
    # 2026-12-13): Govee's official WLAN guide
    # (app-h5.govee.com/user-manual/wlan-guide, read 2026-12-13;
    # copied 2026-11-30 in damient/govee-toolkit
    # docs/lan-supported-devices.md @3110d139) lists H1880 under
    # Supported Products for LAN API control, and the guide's
    # generic commands are turn / brightness (1-100) / colorwc
    # (RGB + colorTemInKelvin 2000-9000, 0 = RGB only) / devStatus.
    # That evidences whole-light power/brightness/RGB/Kelvin only:
    # no scenes bit (the guide documents none), no segment/zone
    # control and no projector-effect serializer, so tri-zone and
    # effect control stay refused.  Matter certification
    # (CSA263W8MAT54456-24) is a separate route this tree does not
    # implement.  Not hardware-verified; users report back.
    "H1880": (0x07, 0, (2000, 9000)),
}

# Provenance per whole-light record when the installed dependency
# has no row (H1250: recorded dependency row; H1880: official guide).
WHOLE_LIGHT_ONLY_LAN_SOURCES: dict[str, str] = {
    "H1880": LAN_CAPABILITY_SOURCE_OFFICIAL_WLAN_GUIDE,
}


@dataclass(frozen=True, slots=True)
class LanCapabilityProfile:
    """Capabilities safe to expose in Home Assistant for one local LAN SKU."""

    supports_rgb: bool
    supports_color_temp: bool
    supports_brightness: bool
    segment_count: int
    min_color_temp_kelvin: int | None
    max_color_temp_kelvin: int | None
    supports_scenes: bool = False
    source: str = LAN_CAPABILITY_SOURCE_UNKNOWN

    @property
    def is_known_model(self) -> bool:
        return self.source != LAN_CAPABILITY_SOURCE_UNKNOWN


def get_lan_capability_profile(
    features: int,
    segment_count: int,
    temperature_range: tuple[int, int],
    *,
    source: str = LAN_CAPABILITY_SOURCE_UNKNOWN,
) -> LanCapabilityProfile:
    """Translate a govee-local-api capability record without an SKU lookup."""
    enabled = LanLightFeature(features)
    supports_color_temp = bool(enabled & LanLightFeature.COLOR_TEMPERATURE)
    minimum, maximum = temperature_range
    return LanCapabilityProfile(
        supports_rgb=bool(enabled & LanLightFeature.RGB),
        supports_color_temp=supports_color_temp,
        supports_brightness=bool(enabled & LanLightFeature.BRIGHTNESS),
        segment_count=segment_count if enabled & LanLightFeature.SEGMENT_CONTROL else 0,
        min_color_temp_kelvin=minimum if supports_color_temp else None,
        max_color_temp_kelvin=maximum if supports_color_temp else None,
        supports_scenes=bool(enabled & LanLightFeature.SCENES),
        source=source,
    )


def resolve_lan_capabilities(
    sku: str,
    installed_record: Any | None,
    recorded_table: Mapping[str, tuple[int, int, tuple[int, int]]],
) -> LanCapabilityProfile:
    """Resolve one SKU's LAN capabilities with explicit provenance.

    The installed govee-local-api record wins when present.  Only
    when the installed table has no row does the recorded develop
    table apply, and only for the exact SKUs it rows -- no sibling
    or prefix inference.  Anything else stays on/off-only.

    Exception: WHOLE_LIGHT_ONLY_LAN_RECORDS SKUs (H1250) always have
    SEGMENT_CONTROL stripped and segment_count forced to 0, whether
    the bits come from the installed table or the recorded row, and
    the recorded whole-light row fills in when the installed table
    has no row -- zone control for them is refused by evidence, not
    merely undeclared.
    """
    whole_light = WHOLE_LIGHT_ONLY_LAN_RECORDS.get((sku or "").upper())
    if whole_light is not None:
        if installed_record is not None:
            features = int(installed_record.features)
            temperature_range = tuple(installed_record.temperature_range)
            source = LAN_CAPABILITY_SOURCE_INSTALLED
            if (sku or "").upper() in WHOLE_LIGHT_ONLY_LAN_SOURCES:
                # Official-guide SKUs: never expose bits the guide
                # does not document (e.g. scenes), whatever a newer
                # dependency table declares.
                features &= whole_light[0]
        else:
            features, _segments, temperature_range = whole_light
            source = WHOLE_LIGHT_ONLY_LAN_SOURCES.get(
                (sku or "").upper(),
                LAN_CAPABILITY_SOURCE_RECORDED_WHOLE_LIGHT,
            )
        return get_lan_capability_profile(
            features & ~int(LanLightFeature.SEGMENT_CONTROL),
            0,
            temperature_range,
            source=source,
        )
    if installed_record is not None:
        return get_lan_capability_profile(
            int(installed_record.features),
            int(installed_record.segments_count),
            tuple(installed_record.temperature_range),
            source=LAN_CAPABILITY_SOURCE_INSTALLED,
        )
    recorded = recorded_table.get((sku or "").upper())
    if recorded is not None:
        features, segments, temperature_range = recorded
        return get_lan_capability_profile(
            features,
            segments,
            temperature_range,
            source=LAN_CAPABILITY_SOURCE_RECORDED,
        )
    return get_lan_capability_profile(0, 0, (2000, 9000))
