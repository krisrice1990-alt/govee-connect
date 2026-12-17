"""Actual-GATT-session diagnostics state (pure logic, no HA imports).

This is deliberately separate from advertisement RSSI and from
reachability/availability:

- ``connected is True`` only while this integration owns a live GATT
  client session whose ``is_connected`` flag is actually True.
- ``connected is False`` when no client session is owned, including
  after an intentional idle release.  Idle disconnection is a normal
  power/slot-saving state for BLE lights; it is *not* device
  unavailability and must not make entities unavailable.
- ``connected is None`` (unknown) when a client object exists but its
  session flag is missing, non-boolean, or unreadable.  Unknown is
  reported as unknown; a state is never fabricated from RSSI,
  advertisements, or last-known reachability.

Transports without a BLE GATT session owned by this integration
(LAN/Wi-Fi, cloud, passive advertisement-only sensors, and gateway
leaf sub-devices, which have no BLE address of their own) get no
such diagnostic; see README.  Gateway leaves must never inherit the
gateway's session or RSSI as if it were their own.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

# Disconnect reasons recorded for the diagnostic attributes.
REASON_IDLE_TIMEOUT = "idle_timeout"
REASON_INTENTIONAL = "intentional"
REASON_UNEXPECTED = "unexpected"
REASON_SESSION_ENDED = "session_ended"


class GATTConnectionState:
    """Session truth + change listeners for one BLE coordinator."""

    def __init__(self) -> None:
        self.last_connected_at: str | None = None
        self.last_disconnected_at: str | None = None
        self.last_disconnect_reason: str | None = None
        self._listeners: set[Callable[[], None]] = set()
        self._last_notified: tuple[Any, ...] | None = None

    @staticmethod
    def connected(client: Any) -> bool | None:
        """Actual session state for ``client``; None means unknown."""
        if client is None:
            return False
        try:
            flag = client.is_connected
        except Exception:  # noqa: BLE001 - unreadable flag is unknown
            return None
        return flag if isinstance(flag, bool) else None

    def note_connected(self, at: str) -> None:
        self.last_connected_at = at

    def note_disconnected(self, reason: str, at: str) -> None:
        self.last_disconnect_reason = reason
        self.last_disconnected_at = at

    def snapshot(
        self, client: Any, *, connection_mode: str | None = None
    ) -> dict[str, Any]:
        """Diagnostic snapshot; ``connected`` may be None (unknown)."""
        return {
            "connected": self.connected(client),
            "connection_mode": connection_mode,
            "last_connected_at": self.last_connected_at,
            "last_disconnected_at": self.last_disconnected_at,
            "last_disconnect_reason": self.last_disconnect_reason,
        }

    def async_add_listener(
        self, listener: Callable[[], None]
    ) -> Callable[[], None]:
        """Subscribe to session changes; returns the unsubscribe."""
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    def notify(self, client: Any) -> None:
        """Notify listeners only when the reported state changed."""
        state = (
            self.connected(client),
            self.last_connected_at,
            self.last_disconnected_at,
            self.last_disconnect_reason,
        )
        if state == self._last_notified:
            return
        self._last_notified = state
        for listener in list(self._listeners):
            listener()
