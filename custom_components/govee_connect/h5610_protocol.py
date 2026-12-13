"""H5610 six-probe thermometer advertisement protocol (pure, no HA).

Evidence (investigation packet 2026-12-13, hashes verified against
``investigation-evidence/SHA256SUMS.json``):

* ``@homebridge-plugins/homebridge-govee@11.41.1-beta.17`` (MIT,
  Copyright (c) Ben Potter; tarball sha256
  be81c28e5ced0ee78967a03cf7d8d9bd22f9c1887b4a0d9be9265682c505dc1d,
  gitHead fe6b0ec2263e2d17829755c69a07210c127135c5):
  ``lib/utils/decode.js:110-166`` decodes a 22-byte manufacturer
  record, ``lib/utils/validation.js:36-54`` bounds the model,
  ``lib/connection/ble.js:187-202`` matches the advertisement and
  ``lib/device/sensor-probe.js`` publishes current temperature +
  base battery.  See NOTICE / LICENSE.homebridge-govee-MIT.
* Govee APK 7.5.30 recovered parser
  ``pact_bbqnew/pact/BcDeviceInfoParseUtil.java:1387-1459`` (method
  ``m``, explicitly H5610) independently proves the same layout plus
  per-probe high/low alarm thresholds, connected/alarm flags, the
  display-unit flag and the ``FFFF`` unavailable sentinel.
  ``BbqConstant.j0 = "0201050303561017ff"`` is the scan prefix:
  flags AD, complete 16-bit service UUID list ``0x1056``, then a
  manufacturer AD (``17 ff``) carrying the 22-byte record.
  ``BleBroadcastProcessor`` recognises ``5610`` and normalises
  ``GVH5610_`` names.

Layout of the 22-byte manufacturer record (company ID included):
bytes 0-3 header, byte 3 must be >= 1 for valid content; the
18-byte value ``v = data[4:22]`` is: pact type BE16, pact code,
battery (low 7 bits) + display-Fahrenheit flag (high bit; wire
temperatures stay Celsius), pair index (high 2 bits of v[4]:
0 -> probes 1-2, 1 -> 3-4, 2 -> 5-6, 3 -> invalid, no probe
update) + connected flags (low 6 bits), alarm flags (low 6 bits
of v[5]), then two probes each current/high/low as signed BE16
hundredths of a degree Celsius, ``FFFF`` = unavailable.

Home Assistant ``manufacturer_data`` values exclude the company
ID, so the HA payload is 20 bytes (header bytes 2-3 + the 18-byte
value).  No company-ID value is evidenced as required, so none is
invented: identity is the bounded advertised name and/or the
evidenced ``0x1056`` service UUID plus the exact length/layout.

This is advertisement-only evidence: no GATT, cloud or control
route is claimed, and no hardware acceptance has happened.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

__all__ = [
    "H5610_MODEL",
    "H5610_SERVICE_UUID",
    "H5610_PROBE_COUNT",
    "H5610_FRESHNESS_SECONDS",
    "H5610ProbeReading",
    "H5610Advertisement",
    "h5610_name_matches",
    "parse_h5610_manufacturer_record",
    "parse_h5610_advertisement",
    "merge_h5610_advertisements",
]

H5610_MODEL = "H5610"
# BbqConstant.j0 scan prefix service UUID 0x1056 (little-endian on wire).
H5610_SERVICE_UUID = "00001056-0000-1000-8000-00805f9b34fb"
H5610_PROBE_COUNT = 6
# Same freshness bound the other rotating-pair probe routes use
# (sensor_protocol.PROBE_FRESHNESS_SECONDS); a probe pair that stops
# rotating in must expire instead of showing stale values as current.
H5610_FRESHNESS_SECONDS = 600.0

_RECORD_LEN = 22  # manufacturer record incl. company ID (beta/APK)
_HA_PAYLOAD_LEN = 20  # HA manufacturer_data value (company ID split out)

# Bounded discovery identity.  GVH5610_ is the evidenced APK
# normalisation; the other prefixes are this tree's established
# Govee name forms.  A bare "5610" substring never claims the model.
_NAME_RE = re.compile(
    r"^(?:GVH5610|Govee_H5610|ihoment_H5610|Minger_H5610|GBK_H5610|"
    r"GVH_H5610|GV5610|H5610)(?:_|$)",
    re.IGNORECASE,
)


def h5610_name_matches(local_name: str | None) -> bool:
    """True only for a bounded H5610 advertised-name form."""
    return bool(local_name) and _NAME_RE.match(local_name.strip()) is not None


@dataclass(frozen=True, slots=True)
class H5610ProbeReading:
    """One probe slot from one rotating pair advertisement."""

    probe: int  # 1..6
    connected: bool
    alarm: bool
    temperature_c: float | None
    high_alarm_c: float | None
    low_alarm_c: float | None


@dataclass(frozen=True, slots=True)
class H5610Advertisement:
    """One decoded pair, or the merged six-probe state.

    ``probes`` carries only the slots this advertisement (or, after
    merging, the retained state) actually reports; a disconnected
    slot is present with ``connected=False`` so its entities go
    unavailable instead of keeping the last temperature.
    """

    model: str = H5610_MODEL
    battery_pct: int | None = None
    display_fahrenheit: bool = False
    pact_type: int | None = None
    pact_code: int | None = None
    pair_index: int | None = None
    probes: tuple[H5610ProbeReading, ...] = ()

    def reading(self, probe: int) -> H5610ProbeReading | None:
        for item in self.probes:
            if item.probe == probe:
                return item
        return None

    @property
    def probes_c(self) -> dict[int, float]:
        return {
            item.probe: item.temperature_c
            for item in self.probes
            if item.connected and item.temperature_c is not None
        }

    @property
    def disconnected_probes(self) -> frozenset[int]:
        return frozenset(
            item.probe for item in self.probes if not item.connected
        )

    @property
    def high_alarm_c(self) -> dict[int, float]:
        return {
            item.probe: item.high_alarm_c
            for item in self.probes
            if item.connected and item.high_alarm_c is not None
        }

    @property
    def low_alarm_c(self) -> dict[int, float]:
        return {
            item.probe: item.low_alarm_c
            for item in self.probes
            if item.connected and item.low_alarm_c is not None
        }

    @property
    def alarm_flags(self) -> dict[int, bool]:
        return {
            item.probe: item.alarm for item in self.probes if item.connected
        }

    @property
    def connected_flags(self) -> dict[int, bool]:
        return {item.probe: item.connected for item in self.probes}


def _temperature(raw: bytes) -> float | None:
    if raw == b"\xff\xff":
        return None
    return int.from_bytes(raw, "big", signed=True) / 100.0


def _decode_value(value: bytes) -> H5610Advertisement:
    """Decode the exact 18-byte value (record bytes 4:22)."""
    pact_type = int.from_bytes(value[0:2], "big")
    pact_code = value[2]
    battery_raw = value[3] & 0x7F
    # The 7-bit field can exceed 100; no clamp is evidenced, so an
    # out-of-range battery is unknown rather than invented.
    battery_pct = battery_raw if battery_raw <= 100 else None
    display_fahrenheit = bool(value[3] & 0x80)
    pair_index = value[4] >> 6
    if pair_index == 3:
        # Invalid pair: battery/unit/pact only, no probe update; the
        # merger retains the other pairs until they expire.
        return H5610Advertisement(
            battery_pct=battery_pct,
            display_fahrenheit=display_fahrenheit,
            pact_type=pact_type,
            pact_code=pact_code,
            pair_index=pair_index,
            probes=(),
        )
    connected = value[4] & 0x3F
    alarm = value[5] & 0x3F
    probes = []
    for slot in range(2):
        probe = pair_index * 2 + slot + 1
        base = 6 + slot * 6
        probes.append(
            H5610ProbeReading(
                probe=probe,
                connected=bool(connected & (1 << (probe - 1))),
                alarm=bool(alarm & (1 << (probe - 1))),
                temperature_c=_temperature(value[base:base + 2]),
                high_alarm_c=_temperature(value[base + 2:base + 4]),
                low_alarm_c=_temperature(value[base + 4:base + 6]),
            )
        )
    return H5610Advertisement(
        battery_pct=battery_pct,
        display_fahrenheit=display_fahrenheit,
        pact_type=pact_type,
        pact_code=pact_code,
        pair_index=pair_index,
        probes=tuple(probes),
    )


def parse_h5610_manufacturer_record(
    data: bytes, local_name: str | None = None
) -> H5610Advertisement | None:
    """Decode the exact 22-byte manufacturer record (evidence form).

    Returns None for a sibling/unbounded name, a wrong length, or a
    header valid byte < 1 (no valid content; the caller must not
    clear retained probes on such a broadcast).
    """
    if not h5610_name_matches(local_name):
        return None
    if len(data) != _RECORD_LEN or data[3] < 1:
        return None
    return _decode_value(bytes(data[4:22]))


def parse_h5610_advertisement(
    local_name: str | None,
    manufacturer_data: dict[int, bytes],
    service_uuids: tuple[str, ...] | list[str] = (),
) -> H5610Advertisement | None:
    """Decode an HA advertisement (20-byte payload, company ID split).

    Identity is the bounded name or the evidenced 0x1056 service
    UUID; a 22-byte payload (company ID still attached, as some
    stacks report it) is decoded as the exact record.
    """
    identified = h5610_name_matches(local_name) or any(
        str(uuid).lower() == H5610_SERVICE_UUID for uuid in service_uuids
    )
    if not identified:
        return None
    for payload in manufacturer_data.values():
        payload = bytes(payload)
        if len(payload) == _HA_PAYLOAD_LEN and payload[1] >= 1:
            return _decode_value(payload[2:20])
        if len(payload) == _RECORD_LEN and payload[3] >= 1:
            return _decode_value(payload[4:22])
    return None


def merge_h5610_advertisements(
    previous: H5610Advertisement | None,
    new: H5610Advertisement,
    now: float,
    previous_seen: dict[int, float] | None = None,
    max_age: float = H5610_FRESHNESS_SECONDS,
) -> tuple[H5610Advertisement, dict[int, float]]:
    """Merge one rotating pair into the retained six-probe state.

    The new pair replaces its two slots (a disconnected slot stays
    present-but-disconnected); other slots are retained only while
    fresh.  A battery-only (invalid-pair) update never wipes probes.
    """
    seen = dict(previous_seen or {})
    retained: dict[int, H5610ProbeReading] = {}
    if previous is not None:
        for item in previous.probes:
            stamp = seen.get(item.probe)
            if stamp is not None and now - stamp <= max_age:
                retained[item.probe] = item
    for item in new.probes:
        retained[item.probe] = item
        seen[item.probe] = now
    seen = {probe: stamp for probe, stamp in seen.items()
            if probe in retained}
    merged = H5610Advertisement(
        battery_pct=new.battery_pct,
        display_fahrenheit=new.display_fahrenheit,
        pact_type=new.pact_type,
        pact_code=new.pact_code,
        pair_index=new.pair_index,
        probes=tuple(retained[probe] for probe in sorted(retained)),
    )
    return merged, seen
