"""Bluetooth advertisement RSSI tracking for diagnostic sensors.

Pure logic, no Home Assistant imports, so the selection/throttle/expiry
policy is unit-testable offline.  The sensor entity feeds this tracker
from Home Assistant Bluetooth advertisement callbacks (local adapter
and ESPHome Bluetooth proxies alike); no GATT connection or control
packet is ever opened to obtain a reading.

Policy (documented for the signal-strength requirement):
- Each receiver (adapter/proxy ``source``) keeps its latest reading.
- The reported value is the strongest (least negative) reading among
  receivers heard within ``STALE_AFTER_SECONDS``; ties go to the most
  recent.  This is advertisement RSSI as heard by that receiver, not
  the RSSI of any GATT connection.
- Missing/invalid RSSI (None, 0, positive, out of range) is ignored;
  it never becomes a reported zero.
- When every receiver is stale the value expires to unavailable
  rather than presenting an old reading as current.
- State writes are throttled to one per ``WRITE_THROTTLE_SECONDS``
  (recorder churn), except the first reading, a return from
  unavailable, and the expiry transition itself.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

STALE_AFTER_SECONDS = 180.0
WRITE_THROTTLE_SECONDS = 30.0


@dataclass(frozen=True, slots=True)
class SignalReading:
    """One receiver's latest advertisement RSSI measurement."""

    rssi_dbm: int
    source: str
    received_monotonic: float
    received_wall: float


def valid_rssi(value: object) -> int | None:
    """Return a real negative dBm reading, or None for absent/invalid."""
    if type(value) is not int or not -127 <= value < 0:
        return None
    return value


def monotonic_age(seen_monotonic: object, now_monotonic: float) -> float | None:
    """Age of an HA advertisement timestamp, or None if unprovable.

    BluetoothServiceInfoBleak.time is monotonic, not Unix wall
    time.  Future timestamps clamp to age 0; missing/invalid
    ones return None so callers drop the reading instead of
    marking stale cached data fresh.
    """
    if (
        isinstance(seen_monotonic, bool)
        or not isinstance(seen_monotonic, (int, float))
        or not math.isfinite(seen_monotonic)
        or seen_monotonic <= 0
    ):
        return None
    return max(0.0, now_monotonic - float(seen_monotonic))


class SignalStrengthTracker:
    """Per-receiver RSSI readings with selection, throttle and expiry."""

    def __init__(
        self,
        *,
        stale_after: float = STALE_AFTER_SECONDS,
        write_throttle: float = WRITE_THROTTLE_SECONDS,
    ) -> None:
        self._stale_after = stale_after
        self._write_throttle = write_throttle
        self._by_source: dict[str, SignalReading] = {}
        self._last_write_monotonic: float | None = None
        self._last_written: tuple[int, str] | None = None
        self._written_available = False

    def _prune(self, now_monotonic: float) -> None:
        stale = [
            source
            for source, reading in self._by_source.items()
            if now_monotonic - reading.received_monotonic > self._stale_after
        ]
        for source in stale:
            del self._by_source[source]

    def selected(self, now_monotonic: float) -> SignalReading | None:
        """Strongest fresh reading, or None when all receivers are stale."""
        self._prune(now_monotonic)
        if not self._by_source:
            return None
        return max(
            self._by_source.values(),
            key=lambda reading: (reading.rssi_dbm, reading.received_monotonic),
        )

    def fresh_readings(self, now_monotonic: float) -> tuple[SignalReading, ...]:
        """All fresh per-receiver readings, strongest first."""
        self._prune(now_monotonic)
        return tuple(
            sorted(
                self._by_source.values(),
                key=lambda reading: (reading.rssi_dbm, reading.received_monotonic),
                reverse=True,
            )
        )

    def _due(self, now_monotonic: float) -> bool:
        return (
            self._last_write_monotonic is None
            or now_monotonic - self._last_write_monotonic >= self._write_throttle
        )

    def _note_write(self, now_monotonic: float, reading: SignalReading | None) -> None:
        self._last_write_monotonic = now_monotonic
        self._written_available = reading is not None
        self._last_written = (
            (reading.rssi_dbm, reading.source) if reading is not None else None
        )

    def ingest(
        self,
        rssi: object,
        source: object,
        *,
        now_monotonic: float,
        now_wall: float,
    ) -> bool:
        """Record one advertisement sighting; True if the entity should write."""
        value = valid_rssi(rssi)
        if value is None:
            return False
        name = source.strip() if isinstance(source, str) and source.strip() else "unknown"
        existing = self._by_source.get(name)
        if existing is not None and existing.received_monotonic > now_monotonic:
            # Out-of-order/late copy from the same receiver: never let
            # an older packet regress the reading or its freshness.
            return False
        self._by_source[name] = SignalReading(value, name, now_monotonic, now_wall)
        reading = self.selected(now_monotonic)
        if reading is None:  # pragma: no cover - just ingested a fresh reading
            return False
        if not self._written_available or self._due(now_monotonic):
            self._note_write(now_monotonic, reading)
            return True
        return False

    def check_expiry(self, now_monotonic: float) -> bool:
        """Periodic tick; True if the entity should write (expiry/age refresh)."""
        reading = self.selected(now_monotonic)
        if reading is None:
            if self._written_available:
                self._note_write(now_monotonic, None)
                return True
            return False
        if not self._written_available or self._due(now_monotonic):
            self._note_write(now_monotonic, reading)
            return True
        return False
