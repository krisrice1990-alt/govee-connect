"""Honest per-device transport labelling and local-wins de-duplication.

Pure helpers (no Home Assistant imports) so they can be unit-tested offline.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from typing import Any

TRANSPORT_LOCAL_BLUETOOTH = "local_bluetooth"
TRANSPORT_LOCAL_LAN = "local_lan"
TRANSPORT_CLOUD = "cloud"
TRANSPORT_CLOUD_FALLBACK = "cloud_fallback"
TRANSPORT_CLOUD_MERGED = "cloud_merged"

TRANSPORT_LABELS = {
    TRANSPORT_LOCAL_BLUETOOTH: "Local — Bluetooth",
    TRANSPORT_LOCAL_LAN: "Local — LAN (Wi-Fi)",
    TRANSPORT_CLOUD: "Cloud — Govee Developer API",
    TRANSPORT_CLOUD_FALLBACK: "Cloud fallback — Govee Developer API (local device also exists)",
    TRANSPORT_CLOUD_MERGED: "Cloud — merged into the local device (one entity set, routed commands)",
}

UNKNOWN_MODEL_EXPLANATION = (
    "This model is not in the known capability list, so only on/off is "
    "offered. Brightness, colour and scenes are not guessed at. Report the "
    "exact model number to get it added."
)


def transport_label(transport: str) -> str:
    """Human label shown in device info, setup and diagnostics."""
    return TRANSPORT_LABELS.get(transport, transport)


def normalize_device_id(value: Any) -> str:
    """Normalize a MAC/device id for cross-transport matching.

    ``AA:BB:CC:DD:EE:FF``, ``aa-bb-cc-dd-ee-ff`` and ``AABBCCDDEEFF``
    all normalize to the same string. Non-hex ids keep their alphanumerics.
    """
    if value is None:
        return ""
    return re.sub(r"[^0-9A-Za-z]", "", str(value)).upper()


def local_device_ids(entries: Iterable[Mapping[str, Any]]) -> set[str]:
    """Collect normalized ids of locally configured devices.

    Each entry mapping may carry ``unique_id`` and a ``data`` mapping; LAN
    entries store their device id under ``lan_device_id``.
    """
    ids: set[str] = set()
    for entry in entries:
        for candidate in (
            entry.get("unique_id"),
            (entry.get("data") or {}).get("lan_device_id"),
        ):
            normalized = normalize_device_id(candidate)
            # Cloud entries use a synthetic unique id; never treat it as local.
            if normalized and not normalized.startswith("GOVEECLOUD"):
                ids.add(normalized)
    return ids


def partition_cloud_devices(
    devices: Iterable[Mapping[str, Any]],
    local_ids: set[str],
    *,
    cloud_fallback_enabled: bool,
    verified_merged_ids: Iterable[str] = (),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split cloud devices into (to_create, skipped_as_local_duplicates).

    Local wins: a cloud device whose id matches a locally configured
    device is skipped unless the user explicitly enabled cloud fallback,
    in which case it is created and labelled as fallback — never silent.

    A *verified-identical* device (``verified_merged_ids``, decided by
    routing.same_device, never by look-alike ids) is always skipped as a
    separate cloud entity set, even with fallback enabled or Cloud
    only: its single local entity set routes commands to the cloud
    adapter instead.  Skipped items carry ``merged``/``transport`` so
    the coordinator can keep them as routing targets.
    """
    merged_ids = {normalize_device_id(device_id) for device_id in verified_merged_ids}
    create: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    for device in devices:
        item = dict(device)
        normalized = normalize_device_id(item.get("device"))
        if normalized in merged_ids:
            item["transport"] = TRANSPORT_CLOUD_MERGED
            item["merged"] = True
            skipped.append(item)
            continue
        matched = normalized in local_ids
        if matched and not cloud_fallback_enabled:
            item["transport"] = "local (cloud duplicate skipped)"
            skipped.append(item)
            continue
        item["transport"] = TRANSPORT_CLOUD_FALLBACK if matched else TRANSPORT_CLOUD
        create.append(item)
    return create, skipped


def reconcile_cloud_devices(
    account_devices: Iterable[Mapping[str, Any]],
    local_ids: set[str],
    *,
    cloud_fallback_enabled: bool,
    current_ids: Iterable[str],
    verified_merged_ids: Iterable[str] = (),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str], list[str]]:
    """Re-run the local-wins partition and diff against the current set.

    Returns ``(to_create, skipped, added_ids, removed_ids)``. This is the
    dynamic form of :func:`partition_cloud_devices`: call it whenever the
    local entry set changes or discovery refreshes, so a cloud copy yields
    when a local device appears (unless fallback is enabled) and newly
    added account devices are picked up without a reload.
    """
    create, skipped = partition_cloud_devices(
        account_devices,
        local_ids,
        cloud_fallback_enabled=cloud_fallback_enabled,
        verified_merged_ids=verified_merged_ids,
    )
    create_ids = [str(item.get("device")) for item in create]
    current = {str(device_id) for device_id in current_ids}
    added = [device_id for device_id in create_ids if device_id not in current]
    removed = sorted(current - set(create_ids))
    return create, skipped, added, removed
