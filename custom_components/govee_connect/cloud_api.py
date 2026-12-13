"""Govee Developer (Platform) API client and capability mapping.

Pure Python: no Home Assistant imports, so mapping, rate-limit and
validation logic are unit-testable offline with a mocked session.
The API key is only ever sent in the ``Govee-API-Key`` header to
``openapi.api.govee.com``; it is never logged.
"""

from __future__ import annotations

import asyncio
import ipaddress
import logging
import re
import time
import uuid
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

_LOGGER = logging.getLogger(__name__)

API_BASE = "https://openapi.api.govee.com"
DEVICES_PATH = "/router/api/v1/user/devices"
STATE_PATH = "/router/api/v1/device/state"
CONTROL_PATH = "/router/api/v1/device/control"
SCENES_PATH = "/router/api/v1/device/scenes"

# Capability type suffixes (full type is "devices.capabilities.<suffix>").
CAP_ON_OFF = "on_off"
CAP_RANGE = "range"
CAP_TOGGLE = "toggle"
CAP_MODE = "mode"
CAP_DYNAMIC_SCENE = "dynamic_scene"
CAP_COLOR = "color_setting"
CAP_SEGMENT_COLOR = "segment_color_setting"
CAP_PROPERTY = "property"
CAP_EVENT = "event"

# Instances consumed by the light entity when present.
# Water-leak SKUs whose Developer-API bodyAppearedEvent is a dead stub
# (see entity_specs).  Leak state is not in the Developer API.
LEAK_SKUS = frozenset({"H5054", "H5058", "H5059", "H5830"})

LIGHT_INSTANCES = frozenset(
    {"powerSwitch", "brightness", "colorRgb", "colorTemperatureK", "lightScene", "diyScene", "snapshot"}
)


class CloudApiError(Exception):
    """Base cloud error. Messages never contain the API key."""


class CloudAuthError(CloudApiError):
    """API key rejected (HTTP 401/403 or API auth code)."""


class CloudRateLimitError(CloudApiError):
    def __init__(self, retry_after: float | None = None) -> None:
        super().__init__("Govee cloud rate limit reached")
        self.retry_after = retry_after


def capability_suffix(cap_type: str) -> str:
    return cap_type.rsplit(".", 1)[-1] if cap_type else ""


@dataclass
class Capability:
    type: str
    instance: str
    parameters: dict[str, Any] = field(default_factory=dict)

    @property
    def suffix(self) -> str:
        return capability_suffix(self.type)

    @property
    def options(self) -> list[dict[str, Any]]:
        opts = self.parameters.get("options")
        return [o for o in opts if isinstance(o, dict)] if isinstance(opts, list) else []

    @property
    def option_names(self) -> list[str]:
        return [str(o["name"]) for o in self.options if "name" in o]

    def option_value(self, name: str) -> Any:
        for opt in self.options:
            if str(opt.get("name")) == name:
                return opt.get("value")
        raise ValueError(f"Unknown option {name!r} for {self.instance}")

    def option_name_for_value(self, value: Any) -> str | None:
        for opt in self.options:
            if opt.get("value") == value:
                return str(opt.get("name"))
        return None

    @property
    def range(self) -> tuple[float, float, float] | None:
        rng = self.parameters.get("range")
        if not isinstance(rng, dict):
            return None
        try:
            minimum = float(rng["min"])
            maximum = float(rng["max"])
        except (KeyError, TypeError, ValueError):
            return None
        precision = rng.get("precision", 1)
        try:
            step = float(precision) if float(precision) > 0 else 1.0
        except (TypeError, ValueError):
            step = 1.0
        return minimum, maximum, step


@dataclass
class CloudDevice:
    sku: str
    device: str
    name: str
    device_type: str
    capabilities: list[Capability]
    transport: str = "cloud"
    state: dict[str, Any] = field(default_factory=dict)  # instance -> raw value
    online: bool | None = None

    def capability(self, instance: str) -> Capability | None:
        return next((c for c in self.capabilities if c.instance == instance), None)

    @property
    def is_light(self) -> bool:
        if "light" in self.device_type.lower():
            return True
        return any(c.instance in {"colorRgb", "colorTemperatureK", "brightness"} for c in self.capabilities)


def parse_devices(payload: Any) -> list[CloudDevice]:
    """Parse GET /user/devices response data into CloudDevice objects."""
    data = payload.get("data") if isinstance(payload, dict) else payload
    devices: list[CloudDevice] = []
    if not isinstance(data, list):
        return devices
    for raw in data:
        if not isinstance(raw, dict) or not raw.get("device") or not raw.get("sku"):
            continue
        caps = [
            Capability(
                type=str(c.get("type", "")),
                instance=str(c.get("instance", "")),
                parameters=c.get("parameters") if isinstance(c.get("parameters"), dict) else {},
            )
            for c in raw.get("capabilities", [])
            if isinstance(c, dict) and c.get("instance")
        ]
        devices.append(
            CloudDevice(
                sku=str(raw["sku"]),
                device=str(raw["device"]),
                name=str(raw.get("deviceName") or raw["sku"]),
                device_type=str(raw.get("type", "")),
                capabilities=caps,
            )
        )
    return devices


def parse_state(payload: Any) -> tuple[dict[str, Any], bool | None]:
    """Parse POST /device/state response into ({instance: value}, online)."""
    body = payload.get("payload") if isinstance(payload, dict) else None
    if not isinstance(body, dict):
        return {}, None
    values: dict[str, Any] = {}
    for cap in body.get("capabilities", []):
        if not isinstance(cap, dict) or not cap.get("instance"):
            continue
        state = cap.get("state")
        if isinstance(state, dict) and "value" in state:
            values[str(cap["instance"])] = state["value"]
    online = body.get("online")
    return values, online if isinstance(online, bool) else None


@dataclass(frozen=True)
class EntitySpec:
    """One Home Assistant entity to create for a cloud capability."""

    platform: str  # light | switch | number | select | sensor
    instance: str
    name: str | None  # None = main entity, takes the device name
    capability: Capability | None = None
    # Segmented zone light (H601F): the segment indices this zone
    # drives through segmentedBrightness/segmentedColorRgb.
    segments: tuple[int, ...] | None = None


# Evidenced segmented zone maps (segment indices per zone).  Only
# models whose zone split was measured are listed; absence means no
# zone entities are invented from segment counts alone.
# H601F: homebridge-govee #1223 (MIT) segmentedZoneModels -- main
# downlight is segment 6, ambient ring segments 0-5, established
# from the owner's aa a5 status dump; the official segmented
# capabilities genuinely deliver for this model.  H1250 is
# deliberately absent: its main panel is segment 16, outside its
# cloud segmented elementRange 0-15, its main/background toggles
# are answered "success" by the cloud but never reach the device
# (homebridge-govee #1333), and it ignores ptReal over LAN -- the
# only evidenced zone path is the account/AWS frame, out of scope.
SEGMENTED_ZONE_MODELS: dict[str, tuple[tuple[str, str, tuple[int, ...]], ...]] = {
    "H601F": (
        ("mainLightToggle", "Main Light", (6,)),
        ("backgroundLightToggle", "Background Light", (0, 1, 2, 3, 4, 5)),
    ),
}
# Toggle instances proven dead for a model: creating switch entities
# for them would offer controls that silently do nothing.
DEAD_TOGGLE_INSTANCES: dict[str, frozenset[str]] = {
    "H1250": frozenset({"mainLightToggle", "backgroundLightToggle"}),
}

# SKUs whose evidenced route in this integration is the Developer
# API only -- no local (LAN/BLE) route is claimed for them, and the
# generic capability-gated cloud mapping below is the whole support:
# an entity exists only for a capability the account actually
# reports for the device (e.g. H5081 gets a switch only when a
# writable powerSwitch is reported), never from the SKU alone.
# Batch B, 2026-12-13.
CLOUD_ONLY_ROUTE_NOTES: dict[str, str] = {
    # Wi-Fi-only plug (manual: 802.11 b/g/n, no BLE radio);
    # homebridge wiki LAN red / AWS green / BLE red; legacy
    # cloud-only per govee2mqtt users.  Local plug row stays
    # insufficient_evidence (plug_protocol); cloud switch is
    # capability-gated, labelled Cloud in device info.
    "H5081": "cloud-only (AWS/Developer API); no local LAN/BLE route",
    # Matter is the only local route (manual Matter Guide; Hubitat:
    # no LAN API, just Matter) and belongs to HA's Matter
    # integration; here the evidenced cloud path is the segmented
    # zones above (main 6, ring 0-5) plus reported whole-light caps.
    "H601F": "cloud zones here; local route is Matter (HA Matter integration), no LAN/BLE",
}


def cloud_only_route_note(sku: str) -> str | None:
    """Honest route label for a cloud-only SKU, or None."""
    return CLOUD_ONLY_ROUTE_NOTES.get((sku or "").strip().upper())


def _pretty(instance: str) -> str:
    out: list[str] = []
    for ch in instance:
        if ch.isupper() and out:
            out.append(" ")
        out.append(ch)
    return "".join(out).strip().capitalize()


def _writable_grammar(cap: Capability) -> bool:
    """True only when the reported capability grammar can be written
    exactly as the entity would send it (M4): switches need a 0/1
    grammar, numbers a sane range, selects unique named options."""
    suffix = cap.suffix
    if suffix in (CAP_ON_OFF, CAP_TOGGLE):
        if not cap.options:
            return True  # evidenced 0/1 grammar for these suffixes
        values = [o.get("value") for o in cap.options]
        return all(type(v) is int and v in (0, 1) for v in values) and len(set(values)) == len(values)
    if suffix == CAP_RANGE:
        rng = cap.range
        return rng is not None and rng[0] < rng[1]
    if suffix in (CAP_MODE, CAP_DYNAMIC_SCENE):
        names = cap.option_names
        return bool(names) and len(set(names)) == len(names)
    return False


def segmented_write_value_ok(capability: Capability, value: Any) -> bool:
    """Exact segmented grammar (H601F zones, homebridge #1223):
    {"segment": [indices 0-15], "brightness": 0-100} for
    segmentedBrightness, {"segment": [...], "rgb": 0-0xFFFFFF} for
    segmentedColorRgb.  Anything else is refused, never clamped."""
    if capability.suffix != CAP_SEGMENT_COLOR:
        return False
    if not isinstance(value, dict) or set(value) not in (
        {"segment", "brightness"}, {"segment", "rgb"},
    ):
        return False
    segments = value["segment"]
    if (
        not isinstance(segments, list) or not segments
        or len(segments) > 16
        or any(type(i) is not int or not 0 <= i <= 15 for i in segments)
        or len(set(segments)) != len(segments)
    ):
        return False
    if capability.instance == "segmentedBrightness":
        level = value.get("brightness")
        return type(level) is int and 0 <= level <= 100
    if capability.instance == "segmentedColorRgb":
        rgb = value.get("rgb")
        return type(rgb) is int and 0 <= rgb <= 0xFFFFFF
    return False


def entity_specs(device: CloudDevice) -> list[EntitySpec]:
    """Capability-based entity mapping. Unknown capabilities are skipped,
    never guessed at.

    Grammar reconciliation (M4): a duplicated instance is ambiguous
    and yields no entity; a light entity exists only when a writable
    ``powerSwitch`` is actually reported (a light-typed device
    without one gets generic entities for its other capabilities,
    not a light that can never turn on/off); capabilities whose
    grammar the entity could not write exactly (switch options that
    are not 0/1, inverted ranges, duplicate option names) yield no
    never-working entity.
    """
    counts: dict[str, int] = {}
    for cap in device.capabilities:
        counts[cap.instance] = counts.get(cap.instance, 0) + 1
    unique = [c for c in device.capabilities if counts[c.instance] == 1]
    specs: list[EntitySpec] = []
    consumed: set[str] = set()
    power = next((c for c in unique if c.instance == "powerSwitch"), None)
    # Socket/appliance night light (H5089 grammar, lasswellt MIT):
    # nightlightToggle + shared brightness/colorRgb/
    # colorTemperatureK + nightlightScene + socketToggle1/2.
    # The light entity must bind to nightlightToggle, NOT
    # powerSwitch -- binding it to powerSwitch (the old behaviour,
    # because is_light saw colour capabilities) turned the whole
    # plug on/off instead of the night light.  powerSwitch and
    # socket toggles stay switches; nightlightScene stays a select.
    night = next((c for c in unique if c.instance == "nightlightToggle"), None)
    if night is not None and _writable_grammar(night):
        specs.append(EntitySpec("light", "nightlightToggle",
                                "Night light", night))
        consumed = {
            c.instance for c in unique
            if c.instance in ("nightlightToggle", "brightness",
                              "colorRgb", "colorTemperatureK")
            and _writable_grammar(c)
        }
        for c in unique:
            if c.instance in ("colorRgb", "colorTemperatureK", "brightness") and c.suffix in (CAP_COLOR, CAP_RANGE):
                if c.range is not None or c.instance == "colorRgb":
                    consumed.add(c.instance)
    elif device.is_light and power is not None and _writable_grammar(power):
        specs.append(EntitySpec("light", "powerSwitch", None, power))
        consumed = {
            c.instance
            for c in unique
            if c.instance in LIGHT_INSTANCES and _writable_grammar(c)
        }
        # Scene select grammar is option-based; range-less colour
        # capabilities are consumed only with a writable grammar.
        for c in unique:
            if c.instance in ("colorRgb", "colorTemperatureK", "brightness") and c.suffix in (CAP_COLOR, CAP_RANGE):
                if c.range is not None or c.instance == "colorRgb":
                    consumed.add(c.instance)
    dead = DEAD_TOGGLE_INSTANCES.get(device.sku.upper(), frozenset())
    for cap in unique:
        if cap.instance in consumed or cap.instance in dead:
            continue
        if device.sku.strip().upper() in LEAK_SKUS and cap.instance == "bodyAppearedEvent":
            # Dead stub on leak detectors: the Developer API lists it
            # but never delivers leak state (lasswellt 2026-06-06;
            # homebridge sensorLeak is account-HTTP only).  Creating a
            # sensor for it would imply leak coverage that does not
            # exist.  Presence sensors keep the same instance: there
            # it is a live event.
            continue
        suffix = cap.suffix
        if suffix in (CAP_ON_OFF, CAP_TOGGLE) and _writable_grammar(cap):
            specs.append(EntitySpec("switch", cap.instance, None if cap.instance == "powerSwitch" else _pretty(cap.instance), cap))
        elif suffix == CAP_RANGE and _writable_grammar(cap):
            specs.append(EntitySpec("number", cap.instance, _pretty(cap.instance), cap))
        elif suffix in (CAP_MODE, CAP_DYNAMIC_SCENE) and _writable_grammar(cap):
            specs.append(EntitySpec("select", cap.instance, _pretty(cap.instance), cap))
        elif suffix in (CAP_PROPERTY, CAP_EVENT):
            specs.append(EntitySpec("sensor", cap.instance, _pretty(cap.instance), cap))
        # color/segment/etc. on a non-light, and anything unknown: skip.
    zones = SEGMENTED_ZONE_MODELS.get(device.sku.upper())
    if zones:
        seg_bright = next(
            (c for c in unique if c.instance == "segmentedBrightness"
             and c.suffix == CAP_SEGMENT_COLOR), None)
        seg_color = next(
            (c for c in unique if c.instance == "segmentedColorRgb"
             and c.suffix == CAP_SEGMENT_COLOR), None)
        # Both segmented capabilities must be reported exactly once;
        # without them no zone tile is offered (never guessed).
        if seg_bright is not None and seg_color is not None:
            for instance, name, segments in zones:
                specs.append(EntitySpec(
                    "light", instance, name, seg_bright, segments=segments))
    return specs


# --- value conversions -------------------------------------------------------

def rgb_int_to_tuple(value: Any) -> tuple[int, int, int] | None:
    if not isinstance(value, int) or isinstance(value, bool):
        return None
    return (value >> 16) & 0xFF, (value >> 8) & 0xFF, value & 0xFF


def rgb_tuple_to_int(rgb: tuple[int, int, int]) -> int:
    r, g, b = (max(0, min(255, int(c))) for c in rgb)
    return (r << 16) | (g << 8) | b


def brightness_pct_to_ha(value: Any) -> int | None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None
    pct = max(0, min(100, float(value)))
    if pct == 0:
        return 0
    # A lit device at 1% must not round to HA brightness 0 (H8).
    return max(1, round(pct * 255 / 100))


def brightness_ha_to_pct(value: int) -> int:
    ha = max(0, min(255, value))
    if ha == 0:
        return 0
    # HA brightness 1 is "on, dimmest": never 0% (H8).
    return max(1, round(ha * 100 / 255))


def state_scalar(value: Any) -> Any:
    """Flatten workMode/scene style dict values to a comparable scalar."""
    if isinstance(value, dict):
        for key in ("workMode", "value", "id", "name"):
            if key in value:
                return value[key]
    return value


# --- rate limiting -----------------------------------------------------------

def poll_interval_seconds(device_count: int) -> int:
    """Poll cadence that stays inside published + community rate budgets.

    State is limited per device and a conservative daily budget is assumed:
    1 device -> 60s, 10 devices -> 120s, capped at 900s.
    """
    if device_count <= 1:
        return 60
    return max(60, min(900, device_count * 12))


def backoff_seconds(attempt: int, retry_after: float | None = None) -> float:
    if retry_after is not None and retry_after > 0:
        return min(float(retry_after), 3600.0)
    return min(30.0 * (2 ** max(0, attempt)), 900.0)


class RateLimiter:
    """Minimum-interval gate with injectable clock/sleep for tests."""

    def __init__(
        self,
        min_interval: float = 0.55,  # control limit is 2/sec/device; stay under
        *,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self.min_interval = min_interval
        self._clock = clock
        self._sleep = sleep
        self._last: dict[str, float] = {}
        self._lock = asyncio.Lock()

    async def acquire(self, key: str) -> None:
        async with self._lock:
            now = self._clock()
            wait = self._last.get(key, -1e9) + self.min_interval - now
            if wait > 0:
                await self._sleep(wait)
                now = self._clock()
            self._last[key] = now


# --- HTTP client -------------------------------------------------------------

class GoveeCloudClient:
    """Thin client over an aiohttp-like session (injectable for tests)."""

    def __init__(self, session: Any, api_key: str, *, limiter: RateLimiter | None = None) -> None:
        self._session = session
        self._api_key = api_key.strip() if isinstance(api_key, str) else api_key.strip()
        self._limiter = limiter or RateLimiter()

    @property
    def _headers(self) -> dict[str, str]:
        return {"Govee-API-Key": self._api_key, "Content-Type": "application/json"}

    async def _request(self, method: str, path: str, body: Mapping[str, Any] | None = None) -> dict[str, Any]:
        url = API_BASE + path
        try:
            async with self._session.request(method, url, headers=self._headers, json=body) as resp:
                status = resp.status
                retry_after = _parse_retry_after(resp.headers.get("Retry-After"))
                try:
                    payload = await resp.json(content_type=None)
                except Exception:  # noqa: BLE001 - non-JSON body handled by status below
                    payload = {}
        except CloudApiError:
            raise
        except Exception as err:  # noqa: BLE001 - network errors surfaced plainly
            raise CloudApiError(f"Could not reach Govee cloud: {type(err).__name__}") from err
        if status in (401, 403):
            raise CloudAuthError("Govee API key was rejected")
        if status == 429:
            raise CloudRateLimitError(retry_after)
        if status >= 400:
            raise CloudApiError(f"Govee cloud returned HTTP {status}")
        if isinstance(payload, dict):
            code = payload.get("code")
            if code in (401, 403):
                raise CloudAuthError("Govee API key was rejected")
            if code == 429:
                raise CloudRateLimitError(retry_after)
            if code not in (None, 200):
                raise CloudApiError(f"Govee cloud error code {code}")
            return payload
        return {}

    async def async_get_devices(self) -> list[CloudDevice]:
        # Discovery/state/scene reads go through the same limiter as
        # control writes (M5): they share the account rate budget.
        await self._limiter.acquire("__discovery__")
        return parse_devices(await self._request("GET", DEVICES_PATH))

    async def async_get_state(self, device: CloudDevice) -> tuple[dict[str, Any], bool | None]:
        await self._limiter.acquire(device.device)
        payload = await self._request(
            "POST",
            STATE_PATH,
            {"requestId": str(uuid.uuid4()), "payload": {"sku": device.sku, "device": device.device}},
        )
        return parse_state(payload)

    async def async_control(self, device: CloudDevice, capability: Capability, value: Any) -> None:
        await self._limiter.acquire(device.device)
        await self._request(
            "POST",
            CONTROL_PATH,
            {
                "requestId": str(uuid.uuid4()),
                "payload": {
                    "sku": device.sku,
                    "device": device.device,
                    "capability": {"type": capability.type, "instance": capability.instance, "value": value},
                },
            },
        )

    async def async_get_scenes(self, device: CloudDevice) -> list[Capability]:
        await self._limiter.acquire(device.device)
        payload = await self._request(
            "POST",
            SCENES_PATH,
            {"requestId": str(uuid.uuid4()), "payload": {"sku": device.sku, "device": device.device}},
        )
        body = payload.get("payload") if isinstance(payload, dict) else None
        caps = body.get("capabilities", []) if isinstance(body, dict) else []
        return [
            Capability(
                type=str(c.get("type", "")),
                instance=str(c.get("instance", "")),
                parameters=c.get("parameters") if isinstance(c.get("parameters"), dict) else {},
            )
            for c in caps
            if isinstance(c, dict) and c.get("instance")
        ]


def _parse_retry_after(value: Any) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


async def async_validate_api_key(session: Any, api_key: str) -> list[CloudDevice]:
    """Config-flow validation: returns devices, raises Cloud*Error on failure.

    Used with a mocked session in offline tests; the key is never logged.
    """
    if not api_key or not api_key.strip():
        raise CloudAuthError("API key is empty")
    return await GoveeCloudClient(session, api_key.strip()).async_get_devices()


def redact(value: Any) -> Any:
    """Deep-redact API keys / device ids for diagnostics."""
    if isinstance(value, dict):
        return {
            k: ("**REDACTED**" if k.lower() in {"api_key", "govee-api-key", "device", "device_id", "unique_id"} else redact(v))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


# --- manual-entry validation helpers (M11) ----------------------------------
# Pure helpers for the config flow (slice A owns flow identity/wiring):
# a manually typed SKU/IP must be validated before it can bind an entry
# to the wrong device or a non-device address.

_MANUAL_SKU_RE = re.compile(r"^H[0-9A-Z]{3,5}$")


def normalize_manual_sku(value: Any) -> str | None:
    """Canonical manual SKU (``H`` + 3-5 alphanumerics) or None."""
    if not isinstance(value, str):
        return None
    sku = value.strip().upper()
    return sku if _MANUAL_SKU_RE.fullmatch(sku) else None


def validate_manual_ip(value: Any) -> str | None:
    """Canonical manual LAN IP or None.

    Rejects non-IP text, unspecified/multicast/loopback addresses:
    none of those can be a LAN device on the user's network.
    """
    if not isinstance(value, str):
        return None
    try:
        addr = ipaddress.ip_address(value.strip())
    except ValueError:
        return None
    if addr.is_unspecified or addr.is_multicast or addr.is_loopback:
        return None
    return str(addr)


# --- evidenced blockers (not implemented; precise reasons) ------------------
# Gateway acquisition / H5127 extras / H5129 motion: see
# sensor_family_protocol.SOURCE_ONLY_BOUNDARIES (gateway entry +
# GATT capture missing; no H5129 parser in evidence).
# Fan oscillation: community_ports_protocol.FAN_OSCILLATION_WIRING_REFUSAL.
# H60B0 music 0x13: onboard preset grammar wired over BLE (select entity); not a cloud capability
TEH_HIPPO_PARITY_BLOCKER = (
    "teh-hippo profile parity not implemented: upstream const profiles "
    "for 22 models are generic-only locally; porting scene/music/effect "
    "profiles needs per-model APK/source trace + hardware proof, not "
    "catalogue inheritance"
)
