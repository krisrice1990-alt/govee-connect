"""Govee Developer (Platform) API client and capability mapping.

Pure Python: no Home Assistant imports, so mapping, rate-limit and
validation logic are unit-testable offline with a mocked session.
The API key is only ever sent in the ``Govee-API-Key`` header to
``openapi.api.govee.com``; it is never logged.
"""

from __future__ import annotations

import asyncio
import logging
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


def _pretty(instance: str) -> str:
    out: list[str] = []
    for ch in instance:
        if ch.isupper() and out:
            out.append(" ")
        out.append(ch)
    return "".join(out).strip().capitalize()


def entity_specs(device: CloudDevice) -> list[EntitySpec]:
    """Capability-based entity mapping. Unknown capabilities are skipped,
    never guessed at."""
    specs: list[EntitySpec] = []
    consumed: set[str] = set()
    if device.is_light:
        specs.append(EntitySpec("light", "powerSwitch", None))
        consumed |= LIGHT_INSTANCES
    for cap in device.capabilities:
        if cap.instance in consumed:
            continue
        suffix = cap.suffix
        if suffix in (CAP_ON_OFF, CAP_TOGGLE):
            specs.append(EntitySpec("switch", cap.instance, None if cap.instance == "powerSwitch" else _pretty(cap.instance), cap))
        elif suffix == CAP_RANGE and cap.range is not None:
            specs.append(EntitySpec("number", cap.instance, _pretty(cap.instance), cap))
        elif suffix in (CAP_MODE, CAP_DYNAMIC_SCENE) and cap.option_names:
            specs.append(EntitySpec("select", cap.instance, _pretty(cap.instance), cap))
        elif suffix in (CAP_PROPERTY, CAP_EVENT):
            specs.append(EntitySpec("sensor", cap.instance, _pretty(cap.instance), cap))
        # color/segment/etc. on a non-light, and anything unknown: skip.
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
    return round(max(0, min(100, float(value))) * 255 / 100)


def brightness_ha_to_pct(value: int) -> int:
    return round(max(0, min(255, value)) * 100 / 255)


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
        self._api_key = api_key.strip()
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
        return parse_devices(await self._request("GET", DEVICES_PATH))

    async def async_get_state(self, device: CloudDevice) -> tuple[dict[str, Any], bool | None]:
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
    return await GoveeCloudClient(session, api_key).async_get_devices()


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
