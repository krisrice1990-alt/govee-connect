"""
Govee LAN (Wi-Fi) DataUpdateCoordinator.

GoveeLANCoordinator - manages a govee-local-api controller and device for a
                      single LAN device, pushing state updates to listeners.
"""

from __future__ import annotations

import asyncio
import base64
from datetime import UTC, datetime, timedelta
import logging
import time
import uuid
from typing import TYPE_CHECKING, Any

from govee_local_api import GoveeController, GoveeDevice
from govee_local_api.light_capabilities import GOVEE_LIGHT_CAPABILITIES
from govee_local_api.message import DevStatusMessage, PtRealMessage
from homeassistant.components.light.const import ColorMode
from homeassistant.core import callback
from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError
from homeassistant.helpers.event import async_call_later, async_track_time_interval

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from govee_local_api.message import GoveeMessage
    from homeassistant.core import CALLBACK_TYPE, HomeAssistant

from .const import BATCH4_LAN_ROUTED_SKUS, DOMAIN
from .cloud_api import brightness_ha_to_pct
from .routing import (
    CommandOutcome,
    DeviceIdentity,
    RouteCommandError,
    normalize_identifier,
)
from .lan_controller_compat import send_raw_message
from .lan_coordinator_base import GoveeCoordinator
from .lan_govee_helper import GoveeHelper
from .lan_protocol import GoveeBLE
from .lan_capabilities import resolve_lan_capabilities
from .lan_h6022_protocol import (
    H6022_MUSIC_MODES,
    build_h6022_matrix_packets,
    build_h6022_matrix_packets_multi,
    build_h6022_music_packets,
)

_LOGGER = logging.getLogger(__name__)

# Consecutive missed 10 s update polls (+ margin) before a bound device is
# considered offline.
LAN_OFFLINE_AFTER_SECONDS: int = 35
# How long a discovered-but-never-responding device is given before we
# suspect it needs the LAN API re-enabled in the Govee app.
LAN_NOT_RESPONDING_AFTER_SECONDS: int = 60
LAN_LIVENESS_CHECK_INTERVAL: int = 10

LAN_COMMAND_SPACING: float = 0.1
LAN_VERIFY_DELAY: float = 1.0
LAN_VERIFY_RETRIES: int = 1
LAN_VERIFY_EXPIRY: float = 5.0

_LAN_HUB_KEY = f"{DOMAIN}_lan_hub"
_LAN_HUB_LOCK_KEY = f"{DOMAIN}_lan_hub_lock"




# ── Shared controller ────────────────────────────────────────────────────────


class _LanHub:
    """The one govee-local-api controller shared by every LAN config entry.

    The library listens on UDP 4002 with SO_REUSEPORT, so with a controller
    per entry the kernel hands each reply to a hash-picked one of them, and
    a controller drops replies from devices it doesn't know. Seen live: all
    three LAN devices flapping unreachable once duplicate polling, which
    had masked it, was removed. HA core's govee_light_local shares one
    controller for the same reason. The config flow's scan and
    connectivity test borrow it too, for as long as they run.
    """

    def __init__(self, controller: GoveeController) -> None:
        self.controller = controller
        # IP -> coordinator is only a mutable-address index (kept for
        # queue bookkeeping); identity routing uses all_coordinators.
        # Two entries may share one IP (address reuse/collision), so
        # the authoritative registry is the list, never the IP dict:
        # registering a second entry at one IP must not overwrite
        # the first (T1).
        self.coordinators: dict[str, GoveeLANCoordinator] = {}
        self.all_coordinators: list[GoveeLANCoordinator] = []
        self.listeners: set[Callable[[GoveeDevice], None]] = set()

    def register(self, coordinator: GoveeLANCoordinator) -> None:
        if coordinator not in self.all_coordinators:
            self.all_coordinators.append(coordinator)
        self.coordinators.setdefault(coordinator.ip, coordinator)

    def unregister(self, coordinator: GoveeLANCoordinator) -> None:
        if coordinator in self.all_coordinators:
            self.all_coordinators.remove(coordinator)
        if self.coordinators.get(coordinator.ip) is coordinator:
            del self.coordinators[coordinator.ip]
            # Promote another entry still configured at this IP.
            for other in self.all_coordinators:
                if other.ip == coordinator.ip:
                    self.coordinators[coordinator.ip] = other
                    break

    @callback
    def on_discovered(self, device: GoveeDevice, is_new: bool) -> bool:
        """Route a scan answer to its entry by stable identity (T1).

        Only configured devices are kept in the controller's
        registry - and so polled.  A device is bound only to the
        entry whose expected/pinned fingerprint it reports,
        wherever it now answers (IP is a mutable address, not proof
        of identity); a different device answering at a configured
        IP is refused, never bound.  An unverified manual entry may
        claim a device only at its configured IP, only when no
        verified entry claims that fingerprint, and only when it is
        the sole unverified entry at that IP (otherwise the claim
        is ambiguous and nothing binds).
        """
        for listener in list(self.listeners):
            listener(device)
        fingerprint = normalize_identifier(getattr(device, "fingerprint", ""))
        if fingerprint:
            for coordinator in list(self.all_coordinators):
                if coordinator._expected_fingerprint() == fingerprint:
                    return coordinator._bind(device)
        at_ip = [c for c in self.all_coordinators if c.ip == device.ip]
        unverified = [c for c in at_ip if not c._expected_fingerprint()]
        if len(unverified) == 1 and len(at_ip) == 1:
            return unverified[0]._bind(device)
        if at_ip:
            for coordinator in at_ip:
                coordinator._note_identity_mismatch(device)
            _LOGGER.warning(
                "LAN device answering at %s does not match the "
                "configured device identity for that address; "
                "refusing to bind or control it",
                device.ip,
            )
        return False


async def _async_acquire_lan_hub(
    hass: HomeAssistant,
    *,
    coordinator: GoveeLANCoordinator | None = None,
    listener: Callable[[GoveeDevice], None] | None = None,
) -> _LanHub:
    """Get the shared controller, starting it if needed, and register a user.

    The lock only serialises startup; with the hub already running there's
    no await between lookup and registration, so a concurrent release can't
    tear it down in between.
    """
    lock: asyncio.Lock = hass.data.setdefault(_LAN_HUB_LOCK_KEY, asyncio.Lock())
    async with lock:
        hub: _LanHub | None = hass.data.get(_LAN_HUB_KEY)
        if hub is None:
            controller = GoveeController(
                discovery_enabled=False,
                update_enabled=True,
                update_interval=LAN_LIVENESS_CHECK_INTERVAL,
            )
            hub = _LanHub(controller)
            controller.set_device_discovered_callback(hub.on_discovered)
            try:
                await controller.start()
            except OSError as err:
                controller.cleanup()
                # A host-level problem (socket bind), not a device problem -
                # HA should retry entry setup, unlike a merely-offline device.
                raise ConfigEntryNotReady(f"Could not bind LAN API socket: {err}") from err
            hass.data[_LAN_HUB_KEY] = hub
        if coordinator is not None:
            hub.register(coordinator)
        if listener is not None:
            hub.listeners.add(listener)
        return hub


@callback
def _release_lan_hub(
    hass: HomeAssistant,
    hub: _LanHub,
    *,
    coordinator: GoveeLANCoordinator | None = None,
    listener: Callable[[GoveeDevice], None] | None = None,
) -> None:
    """Unregister a user; stop the controller once nobody uses it."""
    if coordinator is not None:
        hub.unregister(coordinator)
    if listener is not None:
        hub.listeners.discard(listener)
    if not hub.all_coordinators and not hub.listeners and hass.data.get(_LAN_HUB_KEY) is hub:
        del hass.data[_LAN_HUB_KEY]
        hub.controller.cleanup()


# ── GoveeLANCoordinator ──────────────────────────────────────────────────────


class GoveeLANCoordinator(GoveeCoordinator):
    """Manages a single LAN (Wi-Fi) device on the shared govee-local-api controller.

    The coordinator is constructed immediately from config-entry data (IP + SKU)
    without waiting for the device to respond, so a powered-off device never
    prevents the config entry from loading.  ``self.device`` is bound lazily as
    soon as discovery sees it, and a liveness timer (based on
    ``GoveeDevice.lastseen``) marks the device unavailable again if it goes
    quiet, without requiring an HA restart in either direction.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        ip: str,
        sku: str,
        unique_id: str,
        expected_device_id: str | None = None,
        on_identity_captured: Callable[[str], None] | None = None,
    ) -> None:
        super().__init__(hass, _LOGGER, f"Govee {sku} ({ip})")
        self.ip = ip
        self.sku = sku
        self._unique_id = unique_id
        # Stable identity this entry may control (T1/T2).  A
        # discovered entry's unique_id *is* the reported fingerprint
        # (stripped/upper-cased at setup); a manual entry
        # (``lan_<ip>`` unique_id, empty lan_device_id) has none
        # until setup captures one or the first bind pins the
        # device answering at the configured IP.  An IP-derived id
        # is never a verified physical-device id.
        if expected_device_id and normalize_identifier(expected_device_id):
            self._expected_device_id: str | None = expected_device_id
        elif unique_id and not unique_id.startswith("lan_"):
            self._expected_device_id = unique_id
        else:
            self._expected_device_id = None
        self._pinned_device_id: str | None = None
        self._on_identity_captured = on_identity_captured
        self.identity_mismatch = False
        self._mismatch_issue_key = (
            f"lan_identity_mismatch_{sku}_{unique_id}"
        )
        self.device: GoveeDevice | None = None
        self.controller: GoveeController | None = None
        self._hub: _LanHub | None = None

        self._bound_at: datetime | None = None
        self._unsub_liveness: CALLBACK_TYPE | None = None
        self._issue_key = f"lan_not_responding_{sku}_{ip.replace('.', '_')}"
        # Per-SKU LAN capabilities, available before the device is
        # bound - segment entities are created at setup, not on
        # discovery.  The installed govee-local-api table wins; the
        # recorded develop table (BATCH4_LAN_ROUTED_SKUS) only fills
        # exact SKUs the installed version does not row yet, with
        # provenance kept on the profile.  Unknown SKUs stay
        # on/off-only: do not expose RGB/CT/scenes just because the
        # transport discovered a device.
        self._lan_capabilities = resolve_lan_capabilities(
            sku, GOVEE_LIGHT_CAPABILITIES.get(sku), BATCH4_LAN_ROUTED_SKUS
        )
        self.is_known_model = self._lan_capabilities.is_known_model
        self.lan_capability_source = self._lan_capabilities.source
        if not self.is_known_model:
            _LOGGER.warning(
                'Govee LAN model %s is not in the known capability list; '
                'only on/off is offered. Brightness, colour and scenes are '
                'not guessed at. Report the exact model number to get it added.', sku)
        self._segment_count = self._lan_capabilities.segment_count
        self.segment_colors = [None] * self._segment_count
        # LAN currently has no native per-segment brightness command, but
        # segment entities share this state surface with BLE coordinators.
        self.segment_brightness = [None] * self._segment_count

        self._send_lock = asyncio.Lock()
        self._last_send = 0.0
        # What verified writes should have left on the device - keys "on",
        # "brightness" (device percent), "rgb", "kelvin" - until a settled
        # devStatus confirms it (see _on_device_update).
        self._expected: dict[str, Any] = {}
        # Report freshness evidence (S3): generation increments
        # only when a devStatus report is actually applied, never
        # on a cached snapshot re-emission (liveness, segment
        # write), so the light entity can present it to
        # note_local_report and an unchanged fresh report
        # reconciles a cross-route expectation while a cache
        # re-emission does not.
        self.report_generation = 0
        self.report_received_at: float | None = None
        self.report_stream_id = f"lan:{unique_id}:{uuid.uuid4().hex}"
        # Values exactly as the last applied devStatus reported
        # them, frozen at decode time so a later optimistic write
        # mutating is_on/brightness/colour cannot be re-presented
        # under this report's generation as fresh evidence.
        self.report_values: dict[str, Any] = {}
        # Causality token captured before an explicit status query
        # (S3): the reply is stamped with it, so a reply to a query
        # issued before a routed command stays rejectable as
        # pre-command however late it arrives.  Consumed by the
        # first applied report; expires so a much later unsolicited
        # report is not stamped with stale causality.
        self.report_token: Any = None
        self._pending_report_token: Any = None
        self._pending_report_token_expires = 0.0
        self._settled_at = 0.0
        self._verify_retries = 0
        self._cancel_verify: CALLBACK_TYPE | None = None

    # ── Factory ───────────────────────────────────────────────────────────────

    @classmethod
    async def async_create(
        cls,
        hass: HomeAssistant,
        ip: str,
        sku: str,
        unique_id: str,
        expected_device_id: str | None = None,
        on_identity_captured: Callable[[str], None] | None = None,
    ) -> GoveeLANCoordinator:
        """Build a coordinator for *ip*/*sku* and start discovery, without blocking on it."""
        coord = cls(hass, ip, sku, unique_id, expected_device_id, on_identity_captured)
        try:
            coord._hub = await _async_acquire_lan_hub(hass, coordinator=coord)
            coord.controller = coord._hub.controller
            coord.controller.add_device_to_discovery_queue(ip)
            coord._unsub_liveness = async_track_time_interval(
                hass, coord._check_liveness, timedelta(seconds=LAN_LIVENESS_CHECK_INTERVAL)
            )
        except Exception:
            # Caller never receives the coordinator on failure, so
            # it cannot clean up: release the shared hub/timer here
            # or a setup retry stacks a second registration.
            coord.cleanup()
            raise
        return coord

    def _expected_fingerprint(self) -> str:
        """Normalized fingerprint this entry may bind, or "" if unverified."""
        return normalize_identifier(
            self._expected_device_id or self._pinned_device_id or ""
        )

    @property
    def identity(self) -> DeviceIdentity:
        """Canonical routing identity for this entry (T2).

        The one identity object used by registration, adapters and
        write guards: verified only when a real reported
        fingerprint is known; a manual IP entry stays an
        unverified LAN identity keyed by its entry unique_id.
        """
        if self._expected_device_id:
            return DeviceIdentity(
                source="lan",
                identifier=self._expected_device_id,
                verified_id=self._expected_device_id,
                sku=self.sku,
            )
        return DeviceIdentity(
            source="lan", identifier=self._unique_id, sku=self.sku
        )

    @property
    def identity_verified(self) -> bool:
        return self._expected_device_id is not None

    def _note_identity_mismatch(self, device: GoveeDevice) -> None:
        """Surface a wrong-device answer; never bind/control it."""
        self.identity_mismatch = True
        if self.device is not None and normalize_identifier(
            getattr(self.device, "fingerprint", "")
        ) != normalize_identifier(getattr(device, "fingerprint", "")):
            # The bound device is not the one answering now; stop
            # presenting/controlling through the stale binding.
            self.device.set_update_callback(None)
            self.device = None
            self._available = False
        try:
            self._raise_repair_issue(
                self._mismatch_issue_key,
                "lan_identity_mismatch",
                sku=self.sku,
                ip=str(getattr(device, "ip", self.ip)),
            )
        except Exception:  # noqa: BLE001 - issue registry is best-effort here
            _LOGGER.debug("Could not raise LAN identity issue", exc_info=True)

    @callback
    def _bind(self, device: GoveeDevice) -> bool:
        """Bind (or rebind) only the device this entry is configured for.

        Verifies the reported fingerprint on every bind/rebind
        (T1): a mismatch is refused with zero control writes, the
        previous binding's update callback is removed, and a
        repair issue is raised.  A verified device that moved to a
        new IP is followed (IP updated, discovery queue moved); an
        unverified manual entry binds only at its configured IP
        and pins the first fingerprint seen there, so a later
        different device at that IP is refused.  SKU must also
        match the configured SKU when both are known.
        """
        fingerprint = normalize_identifier(getattr(device, "fingerprint", ""))
        expected = self._expected_fingerprint()
        device_sku = getattr(device, "sku", None)
        if (
            not fingerprint
            or (expected and fingerprint != expected)
            or (
                isinstance(device_sku, str)
                and device_sku
                and self.sku
                and device_sku.upper() != self.sku.upper()
            )
            or (not expected and device.ip != self.ip)
        ):
            self._note_identity_mismatch(device)
            _LOGGER.warning(
                "Refusing to bind LAN device at %s to %s entry: "
                "reported identity does not match the configured device",
                getattr(device, "ip", "?"),
                self.sku,
            )
            return False
        if not expected:
            # Manual unverified entry: pin first-seen fingerprint
            # for this session.  It remains unverified for routing
            # merge purposes (no verified_id) until setup captures
            # it into the entry or the user confirms a link.
            self._pinned_device_id = str(device.fingerprint)
            # The device at the user-configured address reported
            # its own fingerprint and matching SKU: capture it as
            # the entry's verified identity (persisted by the
            # callback, entity/unique IDs unchanged) so later
            # binds, address moves and cloud merge use the stable
            # identity instead of the IP (T1/T2 migration).
            self._expected_device_id = str(device.fingerprint)
            if self._on_identity_captured is not None:
                try:
                    self._on_identity_captured(str(device.fingerprint))
                except Exception:  # noqa: BLE001 - persistence is best-effort
                    _LOGGER.debug(
                        "Could not persist captured LAN identity",
                        exc_info=True,
                    )
        self.identity_mismatch = False
        self._clear_repair_issue(self._mismatch_issue_key)
        if device.ip != self.ip:
            old_ip = self.ip
            self.ip = device.ip
            if self._hub is not None:
                if self._hub.coordinators.get(old_ip) is self:
                    del self._hub.coordinators[old_ip]
                self._hub.coordinators.setdefault(self.ip, self)
                self._hub.controller.remove_device_from_discovery_queue(old_ip)
                self._hub.controller.add_device_to_discovery_queue(self.ip)
            _LOGGER.info(
                "LAN device %s moved %s -> %s; following its verified identity",
                self.sku, old_ip, self.ip,
            )
        if self.device is not device:
            if self.device is not None:
                self.device.set_update_callback(None)
            self.device = device
            self._bound_at = datetime.now()
            device.set_update_callback(self._on_device_update)
            self._send_status_query()
        return True

    # ── Public coordinator interface ─────────────────────────────────────────

    @property
    def unique_device_id(self) -> str:
        """The device's own ID (see __init__._lan_unique_id) - not the SKU,
        which two strips of one model share."""
        return self._unique_id

    @property
    def device_key(self) -> str:
        """SKU, used for effect list loading and device labelling."""
        return self.sku

    @property
    def current_rgb_color(self) -> tuple[int, int, int] | None:
        return self.rgb_color

    @property
    def brightness(self) -> int:
        """Brightness in HA scale (0-255)."""
        return round(self.brightness_raw * 255 / 100)

    @property
    def supported_color_modes(self) -> set[ColorMode]:
        modes: set[ColorMode] = set()
        if self._lan_capabilities.supports_rgb:
            modes.add(ColorMode.RGB)
        if self._lan_capabilities.supports_color_temp:
            modes.add(ColorMode.COLOR_TEMP)
        return modes or {ColorMode.ONOFF}

    @property
    def min_color_temp_kelvin(self) -> int | None:
        return self._lan_capabilities.min_color_temp_kelvin

    @property
    def max_color_temp_kelvin(self) -> int | None:
        return self._lan_capabilities.max_color_temp_kelvin

    @property
    def effect_list(self) -> list[str] | None:
        # H6022 LAN music presets (dvdavd BLE captures) ride the effect
        # list; no other LAN model is evidenced to accept LAN music.
        # Scene effects are only offered when the capability record
        # declares scenes; unknown/on-off-only SKUs get none.
        base = list(self._effect_list or []) if self._lan_capabilities.supports_scenes else []
        if (self.sku or "").upper() == "H6022":
            return base + [m for m in H6022_MUSIC_MODES if m not in base]
        return base or None

    @property
    def supports_music_modes(self) -> bool:
        return (self.sku or "").upper() == "H6022"

    @property
    def segment_count(self) -> int:
        return self._segment_count

    @property
    def setup_in_background(self) -> bool:
        return False

    @property
    def inferred_effect(self) -> str | None:
        return None

    def cleanup(self) -> None:
        if self._unsub_liveness:
            self._unsub_liveness()
            self._unsub_liveness = None
        if self._cancel_verify:
            self._cancel_verify()
            self._cancel_verify = None
        if self.device:
            self.device.set_update_callback(None)
        if self._hub is not None:
            # Forget the device so a reloaded entry rediscovers and rebinds
            # it; the controller itself stops with its last user.
            self._hub.controller.remove_device_from_discovery_queue(self.ip)
            if self.device is not None:
                self._hub.controller.remove_device(self.device)
            _release_lan_hub(self.hass, self._hub, coordinator=self)
            self._hub = None
        self._clear_repair_issue(self._issue_key)
        self._clear_repair_issue(self._mismatch_issue_key)

    async def async_setup(self) -> None:
        """Send an initial state-query to the device, if already bound."""
        self._send_status_query()

    async def async_load_effects(self, config_dir: str) -> None:
        """Load the scene/effect list in an executor thread and store results."""
        scenes, effect_map, effect_list = await self.hass.async_add_executor_job(
            GoveeHelper.build_model_effect_list, self.device_key, config_dir
        )
        self._scenes_data = scenes
        self._effect_map = effect_map
        self._effect_list = effect_list

    def _require_device(self) -> GoveeDevice:
        """Return the bound GoveeDevice, or raise if the device is unreachable.

        Pre-send marker (T5/M9): nothing has been transmitted, so
        the outcome is provably definitely-not-sent and a safe
        fallback may serve the command -- never silent success.
        """
        if self.device is None:
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                f"Govee device at {self.ip} is unreachable; "
                "no LAN command was sent",
            )
        return self.device

    async def async_turn_on(self) -> None:
        await self._paced(self._require_device().turn_on)
        self._expect(True, on=True)
        self.is_on = True

    async def async_turn_off(self) -> None:
        await self._paced(self._require_device().turn_off)
        self._expect(True, on=False)
        self.is_on = False

    async def async_set_brightness(self, brightness: int) -> None:
        device = self._require_device()
        # WLAN guide brightness is 1..100; HA brightness 1 is
        # on/dimmest and must never send 0% (same rule as cloud).
        percent = brightness_ha_to_pct(brightness)
        await self._paced(lambda: device.set_brightness(percent))
        self._expect(True, brightness=percent)
        self.brightness_raw = percent

    async def async_set_rgb_color(self, r: int, g: int, b: int, *, verify: bool = True) -> None:
        device = self._require_device()
        await self._paced(lambda: device.set_rgb_color(r, g, b))
        self._expect(verify, rgb=(r, g, b), kelvin=None)
        self.rgb_color = (r, g, b)
        self.color_temp_kelvin = None
        self.segment_colors = [(r, g, b)] * self._segment_count

    async def async_set_color_temp(self, kelvin: int, *, verify: bool = True) -> None:
        device = self._require_device()
        await self._paced(lambda: device.set_temperature(kelvin))
        self._expect(verify, kelvin=kelvin, rgb=None)
        self.color_temp_kelvin = kelvin
        self.rgb_color = None
        self.segment_colors = [None] * self._segment_count

    async def async_set_segment_colors(
        self, colors: dict[int, tuple[int, int, int]], *, verify: bool = True
    ) -> None:
        """Paint individual segments in one ptReal datagram.

        Same packets as BLE (GoveeBLE.build_segment_packets). govee-local-api
        has a per-segment call, but it sends one datagram per segment, which
        at LAN_COMMAND_SPACING would make painting all 10 segments take 1 s.

        Not verified: devStatus has no per-segment state (see
        _on_device_update), so segment state here is optimistic - what we
        last sent, not what the device reports.
        """
        self._require_device()
        packets = GoveeBLE.build_segment_packets(colors, self._segment_count, self.sku)
        if not packets:
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                "No segment packets could be built for the requested "
                "segments; nothing was sent",
            )
        await self._paced(lambda: self._send_raw(PtRealMessage(packets, do_checksum=False)))
        # A pending whole-strip colour/CT expectation no longer holds - its
        # resend would paint over these segments - and the strip has left
        # colour-temperature mode, as on BLE.
        self._expected.pop("rgb", None)
        self._expected.pop("kelvin", None)
        self.color_temp_kelvin = None
        for index, color in colors.items():
            self.segment_colors[index] = color
        if 0 in colors:
            # As on BLE: the whole-strip colour is segment 1's.
            self.rgb_color = colors[0]
        self.async_set_updated_data(self._state_snapshot())

    async def async_set_effect(self, ptreal_cmds: list[str]) -> None:
        """Apply a ptReal scene effect and power the device on."""
        device = self._require_device()
        raw_packets = [base64.b64decode(c) for c in ptreal_cmds]
        await self._paced(lambda: self._send_raw(PtRealMessage(raw_packets, do_checksum=False)))
        await self._paced(device.turn_on)
        # A scene's colours aren't in devStatus, so there's nothing to verify
        # them against; only power is.
        self._expected.clear()
        self._expect(True, on=True)
        self.segment_colors = [None] * self._segment_count

    async def async_apply_effect(self, effect: str) -> None:
        """Apply a named scene effect."""
        if (self.sku or "").upper() == "H6022" and effect in H6022_MUSIC_MODES:
            packets = build_h6022_music_packets(H6022_MUSIC_MODES[effect])
            device = self._require_device()
            await self._paced(
                lambda: self._send_raw(PtRealMessage(packets, do_checksum=False))
            )
            await self._paced(device.turn_on)
            self._expected.clear()
            self._expect(True, on=True)
            self.segment_colors = [None] * self._segment_count
            return
        if not self._lan_capabilities.supports_scenes:
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                f"Effect {effect!r} cannot be applied: LAN scenes are "
                "not declared for this model; nothing was sent",
            )
        if not self._scenes_data or not self._effect_map:
            # Zero writes happened; that is a failure the caller
            # must see, not a successful send (T5).
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                f"Effect {effect!r} cannot be applied: the LAN scene "
                "list is not loaded; nothing was sent",
            )
        if effect not in self._effect_map:
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                f"Effect {effect!r} is not available for this LAN "
                "device; nothing was sent",
            )
        scene_entry: dict[str, Any] = self._scenes_data[self._effect_map[effect]]
        ptreal_cmds: list[str] = scene_entry["ptreal_cmds"]
        _LOGGER.debug("Sending effect %r: %d packets", effect, len(ptreal_cmds))
        await self.async_set_effect(ptreal_cmds)

    def _require_h6022(self, what: str) -> None:
        if (self.sku or "").upper() != "H6022":
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                f"{what} is evidenced for H6022 over LAN only; "
                f"this device is {self.sku or 'unknown'}, nothing was sent",
            )

    async def async_set_h6022_matrix_scene(self, groups, **kwargs) -> None:
        """Send a custom H6022 matrix scene over LAN ptReal (dvdavd)."""
        self._require_h6022("H6022 matrix scene")
        packets = build_h6022_matrix_packets(groups, **kwargs)
        device = self._require_device()
        await self._paced(
            lambda: self._send_raw(PtRealMessage(packets, do_checksum=False))
        )
        await self._paced(device.turn_on)
        self._expected.clear()
        self._expect(True, on=True)
        self.segment_colors = [None] * self._segment_count

    async def async_set_h6022_matrix_scene_multi(self, blocks, **kwargs) -> None:
        """Send a multi-block H6022 matrix scene over LAN ptReal."""
        self._require_h6022("H6022 matrix scene")
        packets = build_h6022_matrix_packets_multi(blocks, **kwargs)
        device = self._require_device()
        await self._paced(
            lambda: self._send_raw(PtRealMessage(packets, do_checksum=False))
        )
        await self._paced(device.turn_on)
        self._expected.clear()
        self._expect(True, on=True)
        self.segment_colors = [None] * self._segment_count

    # ── Discovery helpers (used by config_flow) ──────────────────────────────

    # Both borrow the shared controller: a controller of their own would
    # split port 4002's replies with it (see _LanHub).

    @staticmethod
    async def discover_devices(hass: HomeAssistant, scan_timeout: float = 5.0) -> list[GoveeDevice]:
        """Discover Govee LAN devices on the local network via multicast."""
        found: dict[str, GoveeDevice] = {}

        def _on_device(device: GoveeDevice) -> None:
            found[device.fingerprint] = device

        try:
            hub = await _async_acquire_lan_hub(hass, listener=_on_device)
        except HomeAssistantError:
            return []
        try:
            hub.controller.set_discovery_enabled(True)
            await asyncio.sleep(scan_timeout)
        finally:
            hub.controller.set_discovery_enabled(False)
            _release_lan_hub(hass, hub, listener=_on_device)
        return list(found.values())

    @staticmethod
    async def test_connectivity(
        hass: HomeAssistant, ip: str, connect_timeout: float = 5.0
    ) -> bool:
        """Return True if a Govee LAN device at *ip* responds within *connect_timeout* seconds."""
        return (
            await GoveeLANCoordinator.async_probe_device(
                hass, ip, connect_timeout=connect_timeout
            )
        ) is not None

    @staticmethod
    async def async_probe_device(
        hass: HomeAssistant, ip: str, connect_timeout: float = 5.0
    ) -> GoveeDevice | None:
        """Return the device answering at *ip*, with its reported identity.

        Manual setup uses this to capture the real fingerprint/SKU
        the device itself reports (T1/T2) instead of storing an
        IP-derived pseudo-identity.
        """
        found: dict[str, GoveeDevice] = {}
        device_found = asyncio.Event()

        def _on_device(device: GoveeDevice) -> None:
            if device.ip == ip:
                found["device"] = device
                device_found.set()

        try:
            hub = await _async_acquire_lan_hub(hass, listener=_on_device)
        except HomeAssistantError:
            return None
        queued = hub.controller.add_device_to_discovery_queue(ip)
        try:
            await asyncio.wait_for(device_found.wait(), timeout=connect_timeout)
            return found.get("device")
        except TimeoutError:
            return None
        finally:
            # Leave the queue entry to a configured entry for this IP -
            # removing it would also unregister that entry's device.
            if queued and not any(
                c.ip == ip for c in hub.all_coordinators
            ):
                hub.controller.remove_device_from_discovery_queue(ip)
            _release_lan_hub(hass, hub, listener=_on_device)

    # ── LAN internals ─────────────────────────────────────────────────────

    def _send_raw(self, message: GoveeMessage) -> None:
        """Send one message as a single UDP datagram via the controller.

        For what govee-local-api has no single-datagram call for: multi-packet
        ptReal (scenes, grouped segments) and one-shot devStatus queries (its
        ``send_update_message`` also re-arms its own 10 s poll, so every call
        would add another polling chain). The controller picks the transport
        (one per listening interface) the device was discovered on.
        """
        device = self._require_device()
        # Via the compat adapter: govee-local-api 3.3.1 has no
        # _transports attribute (V066-R1 real-HA bind crash).
        if not send_raw_message(self.controller, message, device):
            # Missing transport before any send is provably
            # definitely-not-sent (T5), never a silent drop that
            # callers record as sent.
            raise RouteCommandError(
                CommandOutcome.DEFINITELY_NOT_SENT,
                "LAN controller transport is not ready; "
                f"{message.command} was not sent",
            )

    async def _paced(self, send: Callable[[], Awaitable[None] | None]) -> None:
        """Run one device write, at least LAN_COMMAND_SPACING after the last.

        R4 shared boundary: every LAN command write refuses under
        Cloud only.  Status queries bypass _paced (passive).
        """
        from .routing import DeviceIdentity as _DeviceIdentity
        from .unified_routing import enforce_not_cloud_only

        # Canonical identity (T2): the same key registration used,
        # verified only with a real fingerprint.  A manual entry's
        # Cloud-only preference therefore refuses here too.
        _identity = getattr(self, "identity", None)
        if not isinstance(_identity, _DeviceIdentity):
            _uid = str(getattr(self, "_unique_id", "") or "")
            _identity = _DeviceIdentity(
                source="lan",
                identifier=_uid,
                verified_id=_uid if _uid and not _uid.startswith("lan_") else None,
                sku=getattr(self, "sku", None),
            )
        enforce_not_cloud_only(self.hass, _identity, "local LAN command")
        # Re-verify the bound device at the write boundary: if the
        # device object was swapped or its reported identity no
        # longer matches this entry, send nothing (T1).
        device = self.device
        if device is not None:
            _expected_fn = getattr(self, "_expected_fingerprint", None)
            expected = (
                _expected_fn()
                if callable(_expected_fn)
                else normalize_identifier(
                    "" if str(getattr(self, "_unique_id", "")).startswith("lan_")
                    else str(getattr(self, "_unique_id", "") or "")
                )
            )
            if expected and normalize_identifier(
                getattr(device, "fingerprint", "")
            ) != expected:
                self._note_identity_mismatch(device)
                raise RouteCommandError(
                    CommandOutcome.DEFINITELY_NOT_SENT,
                    "Bound LAN device identity does not match this "
                    "entry; no command was sent",
                )
        async with self._send_lock:
            wait = self._last_send + LAN_COMMAND_SPACING - time.monotonic()
            if wait > 0:
                await asyncio.sleep(wait)
            result = send()
            if result is not None:
                await result
            self._last_send = time.monotonic()

    def _capture_report_token(self) -> None:
        """Capture command causality before issuing a status query."""
        from .routing import DeviceIdentity as _DeviceIdentity
        from .routing import Route
        from .unified_routing import peek_registry

        _identity = getattr(self, "identity", None)
        if not isinstance(_identity, _DeviceIdentity):
            _uid = str(getattr(self, "_unique_id", "") or "")
            _identity = _DeviceIdentity(
                source="lan",
                identifier=_uid,
                verified_id=_uid if _uid and not _uid.startswith("lan_") else None,
                sku=getattr(self, "sku", None),
            )
        registry = peek_registry(getattr(self, "hass", None))
        self._pending_report_token = (
            registry.report_token(_identity, Route.LAN)
            if registry is not None
            else None
        )
        # The shared controller also polls on its interval; a reply
        # solicited after this capture is causally at/after it
        # either way, but an unsolicited report long afterwards is
        # not, so the pending token expires.
        self._pending_report_token_expires = (
            time.monotonic() + LAN_LIVENESS_CHECK_INTERVAL + LAN_VERIFY_EXPIRY
        )

    def _send_status_query(self) -> None:
        """Ask the bound device for a devStatus now (answer: _on_device_update).

        A query is a passive observation: a missing transport here
        is logged, not raised into bind/liveness callbacks.  Command
        writes through _send_raw still raise truthfully.
        """
        if self.device is not None:
            self._capture_report_token()
            try:
                self._send_raw(DevStatusMessage())
            except RouteCommandError as err:
                _LOGGER.debug("LAN status query not sent: %s", err)

    @callback
    def _on_verify_timer(self, _now: datetime) -> None:
        self._cancel_verify = None
        self._send_status_query()

    def _expect(self, verify: bool, **fields: Any) -> None:
        """Record what a write should leave on the device, and (re)arm the check.

        A None value, or an unverified write (fade frames), drops that field's
        expectation instead - the final, verified frame re-adds it.
        """
        for key, value in fields.items():
            if verify and value is not None:
                self._expected[key] = value
            else:
                self._expected.pop(key, None)
        if verify:
            self._verify_retries = LAN_VERIFY_RETRIES
            self._arm_verify()

    def _arm_verify(self) -> None:
        if self._cancel_verify:
            self._cancel_verify()
        self._settled_at = time.monotonic() + LAN_VERIFY_DELAY
        self._cancel_verify = async_call_later(self.hass, LAN_VERIFY_DELAY, self._on_verify_timer)

    async def _async_resend(self, missed: dict[str, Any]) -> None:
        """Replay the fields the device didn't apply, in command order."""
        device = self.device
        if device is None:
            return
        if "on" in missed:
            await self._paced(device.turn_on if missed["on"] else device.turn_off)
        if "brightness" in missed:
            await self._paced(lambda: device.set_brightness(missed["brightness"]))
        if "rgb" in missed:
            await self._paced(lambda: device.set_rgb_color(*missed["rgb"]))
        if "kelvin" in missed:
            await self._paced(lambda: device.set_temperature(missed["kelvin"]))
        self._arm_verify()

    def _verify_pending(self, device: GoveeDevice) -> bool:
        """Check a devStatus against the last verified writes.

        Returns True while the report shouldn't be applied because it may
        predate our writes (not yet settled). A settled report that shows a
        missed write is applied - HA shows what the device really did, e.g.
        the switch goes back off - while the missed fields are resent.
        """
        if not self._expected:
            return False
        now = time.monotonic()
        if now < self._settled_at:
            return True
        if now > self._settled_at + LAN_VERIFY_EXPIRY:
            self._expected.clear()
            return False
        reported = {
            "on": device.on,
            "brightness": device.brightness,
            "rgb": None if device.temperature_color else device.rgb_color,
            "kelvin": device.temperature_color or None,
        }
        missed = {k: v for k, v in self._expected.items() if reported[k] != v}
        if not missed:
            self._expected.clear()
            return False
        if self._verify_retries > 0:
            self._verify_retries -= 1
            # Hold off further checks until the resend has gone out and
            # re-armed; a report landing in between would burn the retry.
            self._settled_at = now + LAN_VERIFY_DELAY
            _LOGGER.debug(
                "Govee %s (%s) missed %s (reported %s); resending",
                self.sku, self.ip, missed, {k: reported[k] for k in missed},
            )
            self.hass.async_create_task(self._async_resend(missed))
            return False
        _LOGGER.warning(
            "Govee %s (%s) did not apply %s after %d resend(s); reported %s",
            self.sku, self.ip, missed, LAN_VERIFY_RETRIES, {k: reported[k] for k in missed},
        )
        self._expected.clear()
        return False

    def _on_device_update(self, device: GoveeDevice) -> None:
        """Called by the govee-local-api controller when a devStatus response arrives."""
        from .routing import normalize_identifier

        _expected_fn = getattr(self, "_expected_fingerprint", None)
        expected = (
            _expected_fn()
            if callable(_expected_fn)
            else normalize_identifier(
                "" if str(getattr(self, "_unique_id", "")).startswith("lan_")
                else str(getattr(self, "_unique_id", "") or "")
            )
        )
        _reported = normalize_identifier(getattr(device, "fingerprint", ""))
        if expected and _reported and _reported != expected:
            note = getattr(self, "_note_identity_mismatch", None)
            if callable(note):
                note(device)
            return
        became_available = not self._available
        if became_available:
            _LOGGER.info("LAN device %s (%s) is available", device.sku, device.ip)
            self._available = True
        self._clear_repair_issue(self._issue_key)
        if self._verify_pending(device):
            if became_available:
                self.async_set_updated_data(self._state_snapshot())
            return
        self.report_generation += 1
        self.report_received_at = time.time()
        if time.monotonic() <= self._pending_report_token_expires:
            self.report_token = self._pending_report_token
        else:
            self.report_token = None
        self._pending_report_token = None
        self.is_on = device.on
        self.brightness_raw = device.brightness
        # devStatus has no per-segment state, and after a segment write it
        # may report either 0,0,0 or, unchanged, the last whole-strip colour
        # (both seen on H619C). So a report only resyncs the segments when
        # it differs from what we already had - i.e. the colour was changed
        # outside HA, e.g. in the Govee app - and 0,0,0 never overwrites the
        # last known colour with black.
        if device.temperature_color > 0:
            if device.temperature_color != self.color_temp_kelvin:
                self.segment_colors = [None] * self._segment_count
            self.color_temp_kelvin = device.temperature_color
            self.rgb_color = None
        elif device.rgb_color != (0, 0, 0):
            if device.rgb_color != self.rgb_color or self.color_temp_kelvin:
                self.segment_colors = [device.rgb_color] * self._segment_count
            self.rgb_color = device.rgb_color
            self.color_temp_kelvin = None
        # Freeze the reported values under this generation (see
        # __init__): the light entity presents exactly these, with
        # the generation/stream/receipt/token stamps, so an
        # unchanged fresh report reconciles a cross-route
        # expectation immediately and a cache re-emission does not.
        values: dict[str, Any] = {"powerSwitch": 1 if self.is_on else 0}
        if self.brightness_raw:
            values["brightness"] = int(self.brightness_raw)
        if self.color_temp_kelvin:
            values["colorTemperatureK"] = int(self.color_temp_kelvin)
        elif self.rgb_color is not None:
            red, green, blue = self.rgb_color
            values["colorRgb"] = (red << 16) | (green << 8) | blue
        self.report_values = values
        self.async_set_updated_data(self._state_snapshot())

    @callback
    def _check_liveness(self, _now: datetime) -> None:
        """Periodic check: mark the device unavailable if it has gone quiet.

        Also raises a Repairs issue when the device is discovered (answers
        broadcast scans) but never answers status requests - typically means
        the LAN API needs to be re-enabled for it in the Govee app.
        """
        if self.device is None:
            return

        if self._available:
            age = (datetime.now(UTC) - self.device.lastseen).total_seconds()
            if age > LAN_OFFLINE_AFTER_SECONDS:
                _LOGGER.info("LAN device %s (%s) is unreachable", self.sku, self.ip)
                self._available = False
                # Stale state must not be re-presented as fresh
                # (M6): drop the frozen report values so a later
                # snapshot cannot feed them as a new observation;
                # the next genuine devStatus repopulates them.
                self.report_values = {}
                self.async_set_updated_data(self._state_snapshot())
            return

        if self._bound_at is not None:
            since_bound = (datetime.now() - self._bound_at).total_seconds()
            if since_bound > LAN_NOT_RESPONDING_AFTER_SECONDS:
                self._raise_repair_issue(
                    self._issue_key, "lan_not_responding", sku=self.sku, ip=self.ip
                )

    async def _async_update_data(self) -> dict[str, Any]:
        """Required by DataUpdateCoordinator; returns a snapshot of current state."""
        return self._state_snapshot()

    def _state_snapshot(self) -> dict[str, Any]:
        return {
            "report_generation": self.report_generation,
            "report_received_at": self.report_received_at,
            "report_stream_id": self.report_stream_id,
            "report_values": dict(self.report_values),
            "report_causal_generation": (
                self.report_token.command_generation
                if self.report_token is not None
                else None
            ),
            "is_on": self.is_on,
            "brightness_raw": self.brightness_raw,
            "rgb_color": self.rgb_color,
            "color_temp_kelvin": self.color_temp_kelvin,
            "segment_colors": list(self.segment_colors),
        }
