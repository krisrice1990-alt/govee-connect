"""Compatibility adapter for govee-local-api controller internals.

govee-local-api 3.3.1 (the version Home Assistant 2026.12 installs)
initializes ``GoveeController._endpoints``; it has no ``_transports``
attribute.  Earlier code here dereferenced ``controller._transports``
directly, so binding a LAN device crashed with AttributeError in
real HA (review finding V066-R1, 2026-12-13).

This adapter isolates every private-API touch:

* Readiness uses the public ``protocols`` property (live endpoint
  protocols) when present, falling back to the private
  ``_endpoints`` (3.3.x) / ``_transports`` (older) lists.
  ``listening_addresses`` is NOT readiness: it returns the
  configured addresses even when no endpoint is live.
* Sending an arbitrary ``GoveeMessage`` (devStatus, multi-packet
  ptReal) has no public API in 3.3.x — ``send_raw_command`` only
  builds hex ptReal — so ``_send_message`` remains the route, but
  it is feature-detected here and its absence is reported as
  not-ready (definitely-not-sent) instead of AttributeError.

Contract-tested in tests/test_review_probes_v068.py against a
3.3.1-shaped controller (``_endpoints`` + ``protocols`` +
``_send_message``, no ``_transports``) and a legacy-shaped one.
"""

from __future__ import annotations

from typing import Any


def controller_ready(controller: Any) -> bool:
    """True when the controller has at least one live endpoint."""
    if controller is None:
        return False
    protocols = getattr(controller, "protocols", None)
    if protocols is not None:
        try:
            return bool(protocols)
        except Exception:  # noqa: BLE001 - foreign object; treat as not ready
            return False
    for attr in ("_endpoints", "_transports"):
        value = getattr(controller, attr, None)
        if value is not None:
            return bool(value)
    return False


def send_raw_message(controller: Any, message: Any, device: Any) -> bool:
    """Send one message via the controller; False when not sent.

    Returns False (nothing sent) when the controller is missing,
    not ready, or lacks the send route.  Exceptions from the
    controller's own send propagate: the datagram may have been
    handed to the transport, so callers must not classify them as
    definitely-not-sent.
    """
    if not controller_ready(controller):
        return False
    send = getattr(controller, "_send_message", None)
    if not callable(send):
        return False
    send(message, device)
    return True
