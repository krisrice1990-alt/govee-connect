"""H5054 cloud-push alert types (investigation 2026-12-13; pure).

Evidence: ``com.govee.gateway.push`` in the uncle investigation
extract -- ``Type`` (valid types exactly ``Leaked`` /
``BatteryLow`` / ``MsForceBind``; empty/other rejected),
``Msg`` (deviceName/contentTitle, type, message, warnTime long,
gatewayVersionHard/Soft; invalid when type invalid or
deviceName/message empty), ``H5054Msg`` (device, deviceName,
gateway versions, message, sku, type, warnTime) and
``GwPush.showPushData`` (only ``Type.a == "Leaked"`` creates the
leak notification / stored H5054Msg; message/title are human
notification text only).

Semantics wired here, and only these:

* Classification comes from ``type``, never from the localised
  ``message``/title text.
* ``BatteryLow`` and ``MsForceBind`` are not leak alerts.
* No dry/recovery state exists in this evidence: silence does
  not mean dry, so ``leak_state`` stays None and no persistent
  wet/dry boolean is derived.  A future evidenced push transport
  may surface these as events via :func:`h5054_alert_event`.
* This is cloud-push semantics, not local RF acquisition.  No
  transport or entity is created here; local acquisition and a
  push receiver remain blocked (see blocked_routes H5054).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

__all__ = [
    "H5054_ALERT_TYPES",
    "H5054CloudPush",
    "h5054_alert_event",
    "parse_h5054_cloud_push",
]

#: Exactly the APK Type values; anything else is invalid.
H5054_ALERT_TYPES = frozenset({"Leaked", "BatteryLow", "MsForceBind"})

_EVENT_TYPES = {
    "Leaked": "leaked",
    "BatteryLow": "battery_low",
    "MsForceBind": "ms_force_bind",
}

_LEGACY_FIELDS = {"device", "sku", "message", "warnTime"}
_FULL_FIELDS = {
    "device", "sku", "deviceName", "contentTitle", "type",
    "message", "warnTime", "gatewayVersionHard", "gatewayVersionSoft",
}


@dataclass(frozen=True, slots=True)
class H5054CloudPush:
    """H5054Msg/Msg cloud-push fields, preserved verbatim."""

    device: str | None
    sku: str
    message: object  # human notification text; never interpreted
    warn_time: object  # preserved verbatim
    alert_type: str | None = None  # exact APK Type value, if present
    device_name: str | None = None
    gateway_version_hard: str | None = None
    gateway_version_soft: str | None = None
    # Always None: no traced evidence maps this push to wet/dry,
    # and there is no dry/recovery alert type.
    leak_state: None = None
    experimental: bool = True

    @property
    def is_leak_alert(self) -> bool:
        """True only for type == "Leaked" (never from message text)."""
        return self.alert_type == "Leaked"


def parse_h5054_cloud_push(payload: object) -> H5054CloudPush:
    """Parse an H5054Msg/Msg-shaped mapping; refuse anything else.

    Accepts the full traced shape (with ``type``) and the legacy
    four-field shape (``alert_type=None``) for existing callers.
    When ``type`` is present it must be exactly one of
    :data:`H5054_ALERT_TYPES`, and deviceName/message must be
    non-empty strings, mirroring ``Msg.isInvalidMsg``.
    """
    if not isinstance(payload, dict):
        raise ValueError("H5054 cloud push must be a mapping")
    fields = set(payload)
    if fields == _LEGACY_FIELDS:
        device, sku = payload["device"], payload["sku"]
        if not isinstance(device, str) or not device:
            raise ValueError("H5054 cloud push device must be a string")
        if not isinstance(sku, str) or sku.strip().upper() != "H5054":
            raise ValueError("H5054 cloud push sku must be H5054")
        return H5054CloudPush(
            device=device, sku="H5054",
            message=payload["message"], warn_time=payload["warnTime"],
        )
    if not fields <= _FULL_FIELDS or "type" not in fields:
        raise ValueError(
            "H5054 cloud push fields must be the traced "
            "H5054Msg/Msg shape (device/sku/deviceName/type/"
            "message/warnTime/gatewayVersionHard/gatewayVersionSoft)")
    alert_type = payload["type"]
    if alert_type not in H5054_ALERT_TYPES:
        raise ValueError(
            f"H5054 cloud push type {alert_type!r} is not a valid "
            "alert type (Leaked/BatteryLow/MsForceBind)")
    device_name = payload.get("deviceName", payload.get("contentTitle"))
    message = payload.get("message")
    if not isinstance(device_name, str) or not device_name:
        raise ValueError("H5054 cloud push deviceName must be non-empty")
    if not isinstance(message, str) or not message:
        raise ValueError("H5054 cloud push message must be non-empty")
    sku = payload.get("sku", "H5054")
    if not isinstance(sku, str) or sku.strip().upper() != "H5054":
        raise ValueError("H5054 cloud push sku must be H5054")
    device = payload.get("device")
    if device is not None and (not isinstance(device, str) or not device):
        raise ValueError("H5054 cloud push device must be a string")
    warn_time = payload.get("warnTime")
    if type(warn_time) is not int:
        raise ValueError("H5054 cloud push warnTime must be an int (long)")
    versions = {}
    for key, attr in (("gatewayVersionHard", "gateway_version_hard"),
                      ("gatewayVersionSoft", "gateway_version_soft")):
        value = payload.get(key)
        if value is not None and not isinstance(value, str):
            raise ValueError(f"H5054 cloud push {key} must be a string")
        versions[attr] = value
    return H5054CloudPush(
        device=device,
        sku="H5054",
        message=message,
        warn_time=warn_time,
        alert_type=alert_type,
        device_name=device_name,
        **versions,
    )


def h5054_alert_event(
    push: H5054CloudPush,
) -> tuple[str, dict[str, Any]] | None:
    """Map a typed push to an HA event type + attributes.

    Returns None for the legacy untyped shape: without ``type``
    there is no evidenced classification, and the message text
    must not be parsed into one.  Attributes carry provenance
    and ``leak_state: None`` -- an alert event is not a current
    wet/dry state.
    """
    if push.alert_type is None:
        return None
    return _EVENT_TYPES[push.alert_type], {
        "alert_type": push.alert_type,
        "device": push.device,
        "device_name": push.device_name,
        "sku": push.sku,
        "warn_time": push.warn_time,
        "gateway_version_hard": push.gateway_version_hard,
        "gateway_version_soft": push.gateway_version_soft,
        "provenance": "cloud_push",
        "leak_state": None,
        "experimental": True,
        "hardware_proven": False,
    }
