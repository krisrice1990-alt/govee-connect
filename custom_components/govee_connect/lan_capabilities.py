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
LAN_CAPABILITY_SOURCE_UNKNOWN = "unknown"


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
    """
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
