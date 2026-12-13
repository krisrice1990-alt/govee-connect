"""Small local-BLE coordinator for APK-verified Govee appliances.

Community-port wiring (0.5.0, ``community_ports_protocol`` /
docs/SOURCE-INVENTORY.md), each gated to exactly the evidenced
models so plaintext models are unchanged: H5083 runs the V1
encrypted session (e7 handshake before B1/B2, wrap outbound /
unwrap inbound, session key invalidated on disconnect, pairing
B1 retried about once a second); H5086 ``ee19`` electric
notifications decode encrypted or plaintext including the wire
power-factor byte; plug advertisement on/off state
(H5080/H5082/H5083/H5086) seeds passive state while disconnected;
H7101/H7111 fan speed sends the captured frame (byte-identical
to the APK gear frame, step clamped 1..12).  Fan oscillation on
those models now tries the captured V1 encrypted session first
(experimental, hardware-unproven in this project): on handshake
success the captured ``33 16`` frame is sent wrapped and the
connection stays encrypted; on handshake timeout/refusal it
falls back for that connection to the APK ``33 1F 01`` plaintext
frame.  H7102 keeps the APK frame only.

Beyond primary power this wires the mode/gear/setting frames from
``appliance_family_protocol`` (exact APK serializer layouts; nothing here
is hardware-proven).  Controls whose payload the APK gates on data this
coordinator does not have -- heater auto variant (SKU/firmware/goodsType),
the H7151 child-lock pro flag, H7130 delay-off V1/V2, kettle mode writes
for H7170/H7171, auto payloads for H7140/H7143/H7145/H7151 -- are refused
with :class:`InsufficientEvidenceError` instead of guessed.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from collections.abc import Mapping
from datetime import timedelta
from typing import Any

from bleak import BleakClient, BleakError
from homeassistant.core import CALLBACK_TYPE, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .appliance_family_protocol import (
    AirQualityState,
    CustomScheduleState,
    DehumidifierDeviceState,
    DehumidifierRunState,
    GearPositionState,
    KettleDiyChild,
    KettleDiyGroup,
    NotDisturbState,
    SwingLeafState,
    WaterLevelState,
    AutoHumidityState,
    ConstantTempState,
    DelayStartState,
    FilterState,
    H7105Shake,
    InsufficientEvidenceError,
    KeepWarmState,
    LocalVerdict,
    ModeState,
    TimerGroup,
    build_air_quality_query,
    build_auto_humidity_write,
    build_child_lock_query,
    build_child_lock_write,
    build_constant_temp_query,
    build_constant_temp_write,
    build_dehumidifier_run_query,
    build_dehumidifier_state_query,
    build_delay_start_query,
    build_delay_start_write,
    build_equipment_status_query,
    build_filter_query,
    build_gear_position_query,
    build_gear_position_write,
    build_gear_write,
    build_h7105_shake_write,
    build_h7161_custom_query,
    build_h7161_custom_write,
    build_heater_auto_write,
    build_ice_size_query,
    build_ice_size_write,
    build_indicator_light_write,
    build_keep_warm_query,
    build_keep_warm_write,
    build_kettle_diy_query,
    build_kettle_diy_write,
    build_kettle_mode_temp_write,
    build_mode_query,
    build_mode_value_write,
    build_not_disturb_query,
    build_not_disturb_write,
    build_rotate_query,
    build_rotate_write,
    build_shake_query,
    build_shake_write,
    build_state_query,
    build_swing_leaf_query,
    build_swing_leaf_write,
    build_timer_group_query,
    build_timer_group_write,
    build_water_level_query,
    family_for_model,
    heater_auto_builder_variant,
    parse_air_quality_reply,
    parse_air_quality_value_reply,
    parse_auto_humidity_reply,
    parse_child_lock_reply,
    parse_constant_temp_reply,
    parse_dehumidifier_run_reply,
    parse_dehumidifier_state_reply,
    parse_delay_start_reply,
    parse_equipment_status_reply,
    parse_filter_reply,
    parse_gear_position_reply,
    parse_gear_reply,
    parse_h7161_custom_reply,
    parse_h7105_shake_reply,
    parse_ice_size_reply,
    parse_keep_warm_reply,
    parse_kettle_diy_reply,
    parse_mode_reply,
    parse_not_disturb_reply,
    parse_rotate_reply,
    parse_shake_reply,
    parse_swing_leaf_reply,
    parse_timer_group_reply,
    parse_water_level_reply,
)
from .appliance_protocol import (
    build_h7172_power_query,
    build_h7172_power_write,
    build_kettle_temperature_query,
    build_standard_power_write,
    parse_h7172_power_reply,
    parse_h7172_work_status,
    parse_kettle_temperature_reply,
)
from .ble_connection import async_establish_ble_connection
from .apk_trace_protocol import (
    build_h5089_night_light_sleep_read,
    build_h5089_night_light_sleep_write,
    build_h5089_night_light_wake_read,
    build_h5089_night_light_wake_write,
    parse_h5089_night_light_sleep,
    parse_h5089_night_light_wake,
)
from .community_ports_protocol import (
    FAN_ENCRYPTED_MODELS,
    FAN_SPEED_MODELS,
    H5083_ENCRYPTED_MODELS,
    H5086_ELECTRIC_MODELS,
    PLUG_ADVERTISEMENT_STATE_MODELS,
    FanEncryptedSession,
    H5083EncryptedSession,
    InvalidPowerPacket,
    build_fan_oscillation_frame,
    build_fan_speed_frame,
    decode_h5086_notification,
    plug_advertisement_state_from_manufacturer_data,
)
from .const import DOMAIN, ICE_MAKER_MODELS, KETTLE_TEMPERATURE_MODELS, PLUG_MODELS
from .plug_protocol import (
    CMD_CHECK_SECRET_KEY,
    CMD_READ_SECRET_KEY,
    ElectricReading,
    IndicatorNotDisturb,
    PlugSessionState,
    build_child_lock_read_frame,
    build_child_lock_write_frame,
    build_indicator_not_disturb_read_frame,
    build_indicator_not_disturb_write_frame,
    build_night_light_colour_read_frame,
    build_night_light_colour_write_frame,
    build_night_light_read_frame,
    build_night_light_value_write_frame,
    build_night_light_write_frame,
    build_total_switch_read_frame,
    build_total_switch_write_frame,
    capability_for,
    secret_token_from_base64,
    secret_token_to_base64,
)
from .routing import CommandOutcome, DeviceIdentity, PreSendError, Route
from .transport import READ_UUID, WRITE_UUID

_LOGGER = logging.getLogger(__name__)

# Appliances do not need the light coordinator's permanent/hold connection
# mode.  Releasing shortly after an operation keeps local control responsive
# without monopolising the device's single BLE central connection.
APPLIANCE_DISCONNECT_DELAY = 15

# How long to wait for the plug's own reply to each secret-key step
# (B1 token read, then B2 token presentation).  A completed GATT write
# is not device acceptance, so each step waits for its command-specific
# reply; unrelated notifications never satisfy either wait.
PLUG_AUTH_TIMEOUT = 3.0

# How long to wait for a switch write to be confirmed by its write ack
# (33 01, frame[2] == 0) or by a switch readback showing the requested
# state.  A completed GATT write alone is not confirmation.
PLUG_SWITCH_TIMEOUT = 3.0

# H5083 pairing: the plug answers AA B1 00 until its button is
# pressed, so B1 is resent about once a second (upstream
# behaviour) inside one bounded pairing window instead of
# failing on the first refusal.  The window is long enough to
# walk to the plug and press the button; it is not a silent
# retry loop -- it only runs when no credential is held, i.e.
# during deliberate pairing, and raises after the window.
H5083_PAIRING_RETRY_INTERVAL = 1.0
H5083_PAIRING_TIMEOUT = 30.0
# e7 handshake reply wait (one round trip, same order as auth).
H5083_HANDSHAKE_TIMEOUT = 3.0
# Fan encrypted-session attempt is bounded shorter: failure is a
# plaintext fallback, not an error, so do not stall oscillation.
FAN_HANDSHAKE_TIMEOUT = 2.0


class PlugAuthenticationError(PreSendError):
    """Plug secret-key authentication did not confirm session readiness.

    Raised for token refusal, a missing token, a negative B2
    acknowledgement, an auth-reply timeout, or a disconnect mid-handshake.
    Messages never contain the token.  Callers must not send control
    frames or publish optimistic state after this error, and must not
    silently re-pair (read a fresh token) in response to it -- see
    docs/PAIRING.md.  Subclasses PreSendError (R7): authentication
    completes before any switch/control frame, so the command
    provably was not sent.
    """


class AppliancePreSendError(ValueError, PreSendError):
    """Validation refusal before any frame is written (M9).

    Typed pre-send marker so the router may safely fall back for
    unsafe kinds instead of treating a never-sent command as
    uncertain.  Still a ValueError for existing callers.
    """


class PlugSwitchError(Exception):
    """A plug switch write was rejected or its outcome is uncertain.

    Raised for a negative write ack, a disconnect mid-write, or no
    ack/readback confirmation within PLUG_SWITCH_TIMEOUT.  In the
    uncertain case the published state is unknown (None), never the
    requested state: the write may or may not have landed, and
    retrying blindly could double-toggle other outlets' expectations.
    ``outcome`` is the typed routing outcome (M9): a negative ack is
    REJECTED (device answered, did not apply), never UNCERTAIN.
    """

    def __init__(self, message: str, outcome: CommandOutcome = CommandOutcome.UNCERTAIN) -> None:
        super().__init__(message)
        self.outcome = outcome

# Models whose auto mode is the evidenced auto-humidity serializer.
_AUTO_HUMIDITY_MODELS = frozenset({"H7141", "H7142", "H7160", "H7150"})
# Families whose auto payload is gated or not wrapped: never send [auto, 0].
_AUTO_REFUSED_FAMILIES = frozenset({
    "heater_h7132", "heater_h7133", "heater_h7135",
    "humidifier_h7140", "humidifier_h7143", "humidifier_h7145",
    "dehumidifier_h7151", "humidifier_h7149",
})
_GEAR_ONLY_FAMILIES = frozenset({"purifier_h7121", "heater_h7130"})
_KETTLE_MODE_TEMP_MODELS = frozenset({"H7173", "H7175"})
# H7151-family child lock is excluded: LockControllerV1's pro byte depends
# on a constructor flag we cannot observe, so we refuse rather than guess.
_CHILD_LOCK_FAMILIES = frozenset({
    "purifier_h7121", "purifier_h7122", "heater_h7130", "dehumidifier_h7150",
})
_TIMER_FAMILIES = frozenset({
    "purifier_h7122", "heater_h7130", "heater_h7133", "heater_h7135",
    "dehumidifier_h7151",
})
# Air-quality state (cmd 0x19 BE16/status/percent) is evidenced for these;
# H7122 uses its cmd 0x1C value read instead, H7126's state body is not
# the air-quality shape in evidence.
_AIR_STATE_FAMILIES = frozenset({"purifier_h7120", "purifier_h7123"})


def controllable_modes(model: str) -> tuple[str, ...]:
    """Mode names a select entity may actually send for ``model``.

    Per-package numbering stays in the protocol table; this only decides
    which modes have an evidenced write payload.  ``custom`` (schedule /
    bean payloads), gated heater ``auto``, unwrapped humidifier ``auto``
    and kettle modes without a mode-temperature serializer are excluded.
    """
    fam = family_for_model(model)
    if fam is None or fam.mode_write_pro is None:
        return ()
    if fam.family in ("humidifier_h7149", "purifier_h7126"):
        return ()  # gear number only; auto/custom payloads unproven
    if fam.family.startswith("kettle_"):
        if model.strip().upper() not in _KETTLE_MODE_TEMP_MODELS:
            return ()
        return tuple(fam.modes)
    modes = []
    for mode in fam.modes:
        if mode == "custom":
            continue
        if mode == "auto" and fam.family in _AUTO_REFUSED_FAMILIES:
            continue
        modes.append(mode)
    # A lone "gear" option adds nothing over the gear number entity.
    if modes == ["gear"]:
        return ()
    return tuple(modes)


def appliance_features(model: str) -> frozenset[str]:
    """Controllable/readable appliance features evidenced for ``model``."""
    model = model.strip().upper()
    fam = family_for_model(model)
    if fam is None or model in PLUG_MODELS:
        return frozenset()
    if fam.verdict is LocalVerdict.INSUFFICIENT and fam.family != "humidifier_h7149":
        return frozenset()
    features: set[str] = set()
    if "gear" in fam.modes or fam.family in _GEAR_ONLY_FAMILIES:
        features.add("gear")
    if controllable_modes(model):
        features.add("mode")
    if model in _AUTO_HUMIDITY_MODELS:
        features.add("auto_humidity")
    if fam.family in ("heater_h7130", "heater_h7132", "heater_h7135"):
        features.add("constant_temp")
    if fam.family == "heater_h7133":
        features.add("constant_temp_read")  # APK controller is read-only
    if fam.family in _CHILD_LOCK_FAMILIES:
        features.add("child_lock")
    if fam.family in ("fan_h7111", "fan_h7105"):
        features.add("shake")
    if fam.family in _AIR_STATE_FAMILIES or fam.family == "purifier_h7122":
        features.add("air_quality")
    if "filter_state" in fam.capabilities:
        features.add("filter")
    if "indicator_light" in fam.capabilities:
        # H7121 only: IndicatorLightController, 33 16 <1|0>.  No read
        # layout is evidenced, so state is optimistic (unknown until
        # set from here); see async_set_indicator_light.
        features.add("indicator_light")
    if fam.family in _TIMER_FAMILIES:
        features.add("timer")
    if fam.family in ("kettle_h7170", "kettle_h7171", "kettle_h7173",
                      "ice_maker_h7172"):
        features.add("delay_start")
    if fam.family in ("kettle_h7170", "kettle_h7171", "kettle_h7173"):
        features.add("keep_warm")
    if model in _KETTLE_MODE_TEMP_MODELS:
        features.add("kettle_mode_temp")
    if fam.family == "ice_maker_h7172":
        features.add("ice_size")
    if "equipment_status" in fam.capabilities:
        features.add("equipment_status")
    # Bean/compound payloads wired 2026-12-13 pass 2, each gated to
    # exactly the APK package that traces it (see
    # appliance_family_protocol bean section for paths/callers).
    if fam.family == "diffuser_h7161":
        features.add("h7161_custom")
    if fam.family == "heater_h7133":
        features.add("swing_leaf")
    if fam.family == "heater_h7130":
        features.add("rotate")
        features.add("not_disturb")
    if fam.family == "humidifier_h7145":
        features.add("water_level")
    if fam.family == "dehumidifier_h7151":
        features.add("dehumidifier_state")
    if fam.family == "humidifier_h7140":
        features.add("gear_position")
    if model == "H7170":
        # DIY serializer traced for H7170 only; H7175 (same family
        # row) is refused by the builder and gets no feature.
        features.add("kettle_diy")
    return frozenset(features)


class GoveeApplianceCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Local Bluetooth control for APK-confirmed Govee appliance families."""

    def __init__(
        self,
        hass,
        address: str,
        model: str,
        *,
        stored_plug_token: str | None = None,
        on_plug_token: Any | None = None,
    ) -> None:
        super().__init__(hass, _LOGGER, name=f"Govee {model}", update_interval=timedelta(seconds=60))
        self.address = address
        self.model = model.strip().upper()
        self.family = family_for_model(self.model)
        self.features = appliance_features(self.model)
        self.is_on: bool | None = None
        self.work_status: str = "unknown"
        self.temperature_c: float | None = None
        # Family-control state, filled from status replies / optimistic writes.
        self.mode_state: ModeState | None = None
        self.gear: int | None = None
        self.auto_humidity: AutoHumidityState | None = None
        self.pending_auto_humidity_pct: int | None = None
        self.constant_temp: ConstantTempState | None = None
        self.child_lock: bool | None = None
        self.shake_on: bool | None = None
        self.shake_state: H7105Shake | None = None
        self.pending_shake_speed: int | None = None
        self.pending_shake_angle: int | None = None
        self.air_quality: AirQualityState | None = None
        self.air_quality_value: int | None = None
        self.filter_state: FilterState | None = None
        self.timer_group: TimerGroup | None = None
        self.delay_start: DelayStartState | None = None
        self.pending_delay_minutes: int | None = None
        self.keep_warm: KeepWarmState | None = None
        self.pending_keep_warm_minutes: int | None = None
        self.kettle_target_temp_c: int | None = None
        self.ice_size: int | None = None
        self.equipment_status: int | None = None
        # Bean state (pass 2): filled only from device replies or
        # optimistic writes that preserve every other field.
        self.h7161_custom: dict[str, CustomScheduleState] = {}
        # Kind of the custom write whose sync echo may still arrive;
        # the echo form is ambiguous with a mode echo, so it is only
        # accepted for exactly this kind (see _apply_family_reply).
        self._pending_h7161_custom_kind: str | None = None
        self.swing_leaf: SwingLeafState | None = None
        self.rotate_on: bool | None = None
        self.not_disturb: NotDisturbState | None = None
        self.water_level: WaterLevelState | None = None
        self.dehumidifier_state: DehumidifierDeviceState | None = None
        self.dehumidifier_run: DehumidifierRunState | None = None
        self.gear_position: GearPositionState | None = None
        self.kettle_diy: dict[int, KettleDiyGroup] = {}
        # H7121 indicator light (no readback evidenced; None until set).
        self.indicator_light: bool | None = None
        # Heater auto variant is APK-gated.  It resolves at init only
        # where the SKU list alone settles it (H7136/H7137/H7138/H713D/
        # H713E -> "h7135_new"); every other model needs a
        # goodsType/protocol/firmware identity read that is not traced,
        # so it stays None and async_set_heater_auto refuses.
        self.heater_auto_variant: str | None = heater_auto_builder_variant(
            self.model)
        self.plug_session = PlugSessionState(model) if model in PLUG_MODELS else None
        # V1 encrypted session: H5083 (required) and H7101/H7111
        # fans (experimental, attempted on oscillation, plaintext
        # fallback per connection).  None for plaintext models, so
        # their frames are never wrapped/unwrapped.
        self._h5083_session = (
            H5083EncryptedSession()
            if self.model in H5083_ENCRYPTED_MODELS
            else FanEncryptedSession()
            if self.model in FAN_ENCRYPTED_MODELS else None
        )
        self._fan_plaintext_fallback = False
        self._h5083_handshake_waiter: asyncio.Future[bytes] | None = None
        # H5089 night-light wake/sleep state (readback only) + waiters.
        self.plug_night_light_wake: dict[str, int] | None = None
        self.plug_night_light_sleep: dict[str, int] | None = None
        self._plug_schedule_waiters: dict[int, asyncio.Future[dict]] = {}
        # Passive advertisement on/off state (upstream tuple order;
        # H5082 is (left, right), not mask-bitfield order).
        self.advertised_switch_states: tuple[bool, ...] | None = None
        self._advertisement_unsubscribe: Any | None = None
        # Credential persistence (docs/PAIRING.md): a token stored in the
        # config entry survives restart, so no silent re-pair (B1 read)
        # is needed.  The token itself is never logged.
        self._on_plug_token = on_plug_token
        if self.plug_session is not None and stored_plug_token:
            try:
                self.plug_session.secret_token = secret_token_from_base64(
                    stored_plug_token
                )
            except (ValueError, TypeError):
                _LOGGER.warning(
                    "Govee %s: stored plug credential is unreadable; "
                    "pairing will be required again", self.model,
                )
                self._plug_credential_unreadable = True
        self._plug_reply = asyncio.Event()
        # Command-specific auth waiters, registered before the frame is
        # written so a fast reply cannot be missed.  Only the matching
        # reply kind resolves each one (see _notify).
        self._plug_token_waiter: asyncio.Future[bytes | None] | None = None
        self._plug_auth_waiter: asyncio.Future[bool] | None = None
        # Switch-write confirmation waiter: resolved by _notify with
        # ("ack", bool) or ("state", switch_states) -- see async_set_power.
        self._plug_switch_waiter: asyncio.Future[tuple[str, Any]] | None = None
        # Last switch-write outcome, for snapshot/diagnostics:
        # confirmed_ack / confirmed_readback / readback_mismatch /
        # rejected / uncertain / None (no write yet).
        self.plug_switch_outcome: str | None = None
        # Report freshness evidence (S2/S3): generations increment
        # only when a genuine device report is decoded (power reply,
        # plug switch readback/ack, family reply, seeded
        # advertisement), never when a cached snapshot is
        # re-published after an optimistic write or a poll timeout.
        # Entities and the projection feeder present these
        # generations so an unchanged fresh report reconciles a
        # cross-route expectation while a cache re-emission (same
        # generation) does not.  The stream id is per coordinator
        # instance, so a reload's restarted counter is a new stream
        # and is not suppressed by the old one's generations.
        self.report_stream_id = f"appliance:{address}:{uuid.uuid4().hex}"
        self.power_report_generation = 0
        self.power_report_received_at: float | None = None
        self.power_report_causal_generation: int | None = None
        self.power_report_confirmed = False
        # Exact instances/values the latest power report carried,
        # so an entity re-presenting its generation cannot refresh
        # cached sibling outlets the frame never mentioned.
        self.power_report_values: dict[str, Any] = {}
        self.family_report_generation = 0
        self.family_report_received_at: float | None = None
        self.family_report_causal_generation: int | None = None
        # Projection instances the latest family frame actually
        # carried; other setting entities must not present that
        # generation as fresh evidence for their cached value.
        self.family_report_instances: tuple[str, ...] = ()
        # Fresh evidence that power/outlet state is unknown (plug
        # write with neither ack nor readback): clears stuck
        # expectations instead of showing an old target (S2).
        self.power_unknown_generation = 0
        self.power_unknown_received_at: float | None = None
        self.power_unknown_outlet: int | None = None
        self._last_noted_power: dict[str, Any] = {}
        self._pending_power_token: Any = None
        self._pending_family_token: Any = None
        if not hasattr(self, "_plug_credential_unreadable"):
            self._plug_credential_unreadable = False
        if self.plug_session is not None and self.plug_session.secret_token is None:
            # Missing credential on an existing/new entry: surface a
            # repair prompt instead of silently pairing on first poll
            # with no explanation.  Cleared on successful auth.
            self._raise_plug_repair_issue(
                "the stored pairing credential is unreadable"
                if self._plug_credential_unreadable
                else "no pairing credential is stored yet"
            )
        self._client: BleakClient | None = None
        self._lock = asyncio.Lock()
        self._power_reply = asyncio.Event()
        self._temperature_reply = asyncio.Event()
        self._family_reply = asyncio.Event()
        self._cancel_disconnect: CALLBACK_TYPE | None = None
        self._disconnect_generation = 0

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.address)},
            name=f"Govee {self.model}",
            manufacturer="Govee",
            model=f"{self.model} — Local — Bluetooth",
        )

    # -- report evidence / projection feeder (S2/S3) ---------------------

    def _routing_identity(self) -> DeviceIdentity:
        return DeviceIdentity(source="bluetooth", identifier=self.address)

    def _capture_report_token(self, kind: str) -> None:
        """Capture command causality before issuing a status query.

        The reply is presented with this token, so a reply to a
        query issued before a routed command stays rejectable as
        pre-command even if it arrives after the command (S3).
        """
        from .unified_routing import peek_registry

        registry = peek_registry(getattr(self, "hass", None))
        token = (
            registry.report_token(self._routing_identity(), Route.BLUETOOTH)
            if registry is not None
            else None
        )
        if kind == "power":
            self._pending_power_token = token
        else:
            self._pending_family_token = token

    def _power_projection_values(self) -> dict[str, Any]:
        """Per-outlet power instances from the latest decoded report.

        Multi-outlet plugs feed only ``outlet_<i>`` instances: the
        whole-device ``powerSwitch`` aggregate must not be invented
        from one outlet, and (in switch.py) a cloud aggregate must
        not invent individual outlets.  A single-outlet plug's
        outlet *is* the whole device, so both spellings are fed.
        """
        if self.plug_session is not None:
            states = self.plug_session.switch_states
            if not states:
                return {}
            values = {
                f"outlet_{index}": 1 if state else 0
                for index, state in enumerate(states)
            }
            if (capability_for(self.model).outlets or 1) == 1:
                values["powerSwitch"] = values["outlet_0"]
            return values
        if self.is_on is None:
            return {}
        return {"powerSwitch": 1 if self.is_on else 0}

    def _note_power_report(
        self,
        *,
        confirmed: bool,
        values: dict[str, Any] | None = None,
        use_pending_token: bool = True,
    ) -> None:
        """Stamp and feed one decoded power/outlet report (S2).

        This is the coordinator/report boundary: every genuine
        local power observation enters the common projection here,
        with provenance and generation evidence, whether or not a
        switch entity is currently added.  The entity callback
        re-presents the same generation from the snapshot, which
        the registry de-duplicates, and seeds the projection after
        a reload/restart when this feed had no registry yet.
        """
        self.power_report_generation += 1
        self.power_report_received_at = time.time()
        self.power_report_confirmed = confirmed
        token = self._pending_power_token if use_pending_token else None
        if use_pending_token:
            self._pending_power_token = None
        self.power_report_causal_generation = (
            token.command_generation if token is not None else None
        )
        if values is None:
            values = self._power_projection_values()
        self.power_report_values = dict(values)
        if not values:
            return
        from .unified_routing import peek_registry

        registry = peek_registry(getattr(self, "hass", None))
        if registry is None:
            return
        registry.note_local_report(
            self._routing_identity(),
            values,
            route=Route.BLUETOOTH,
            last_noted=self._last_noted_power,
            confirmed=confirmed,
            report_generation=self.power_report_generation,
            report_stream=self.report_stream_id,
            received_at=self.power_report_received_at,
            causal_command_generation=self.power_report_causal_generation,
        )

    def _note_family_report(self) -> None:
        """Stamp one decoded family-control reply (mode/setting)."""
        self.family_report_generation += 1
        self.family_report_received_at = time.time()
        token = self._pending_family_token
        self._pending_family_token = None
        self.family_report_causal_generation = (
            token.command_generation if token is not None else None
        )

    def _note_power_unknown(self, outlet: int) -> None:
        """Record fresh evidence that an outlet's state is unknown."""
        self.power_report_generation += 1
        self.power_unknown_generation = self.power_report_generation
        self.power_unknown_received_at = time.time()
        self.power_unknown_outlet = outlet
        self.power_report_received_at = self.power_unknown_received_at
        self.power_report_confirmed = False
        self.power_report_values = {}
        self._pending_power_token = None
        instances = [f"outlet_{outlet}", "plug_total", "powerSwitch"]
        for instance in instances:
            self._last_noted_power.pop(instance, None)
        from .unified_routing import peek_registry

        registry = peek_registry(getattr(self, "hass", None))
        if registry is None:
            return
        registry.note_local_unknown(
            self._routing_identity(),
            instances,
            route=Route.BLUETOOTH,
            report_generation=self.power_unknown_generation,
            report_stream=self.report_stream_id,
            received_at=self.power_unknown_received_at,
        )

    # -- polling ---------------------------------------------------------

    def family_query_frames(self) -> list[bytes]:
        """Evidenced status reads for this model's features, in poll order."""
        frames: list[bytes] = []
        fam = self.family
        if fam is None:
            return frames
        if "ice_size" in self.features:
            frames.append(build_ice_size_query(self.model))
        elif "gear" in self.features or "mode" in self.features:
            if fam.family != "humidifier_h7149":  # rhythm write-only
                frames.append(build_mode_query(self.model))
        if "auto_humidity" in self.features:
            frames.append(build_mode_query(self.model, selector=3))
        if "constant_temp" in self.features or "constant_temp_read" in self.features:
            frames.append(build_constant_temp_query(self.model))
        if "child_lock" in self.features:
            frames.append(build_child_lock_query(self.model))
        if "shake" in self.features:
            frames.append(build_shake_query(self.model))
        if fam.family in _AIR_STATE_FAMILIES:
            frames.append(build_state_query(self.model))
        if fam.family == "purifier_h7122":
            frames.append(build_air_quality_query(self.model))
        if "filter" in self.features:
            frames.append(build_filter_query(self.model))
        if "timer" in self.features:
            frames.append(build_timer_group_query(self.model, 0))
        if "keep_warm" in self.features:
            frames.append(build_keep_warm_query(self.model))
        if "delay_start" in self.features:
            frames.append(build_delay_start_query(self.model))
        if "equipment_status" in self.features and "filter" not in self.features \
                and fam.family not in _AIR_STATE_FAMILIES:
            frames.append(build_equipment_status_query(self.model))
        if "h7161_custom" in self.features:
            for kind in ("fog", "lighting", "voice"):
                frames.append(build_h7161_custom_query(self.model, kind))
        if "swing_leaf" in self.features:
            frames.append(build_swing_leaf_query(self.model))
        if "rotate" in self.features:
            frames.append(build_rotate_query(self.model))
        if "not_disturb" in self.features:
            frames.append(build_not_disturb_query(self.model))
        if "water_level" in self.features:
            frames.append(build_water_level_query(self.model))
        if "dehumidifier_state" in self.features:
            frames.append(build_dehumidifier_state_query(self.model))
            frames.append(build_dehumidifier_run_query(self.model))
        if "gear_position" in self.features:
            frames.append(build_gear_position_query(self.model))
        if "kettle_diy" in self.features:
            frames.append(build_kettle_diy_query(self.model, 0))
            frames.append(build_kettle_diy_query(self.model, 1))
        return frames

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            async with self._lock:
                await self._ensure_connected()
                if self.plug_session is not None:
                    await self._plug_authenticate()
                    self._plug_reply.clear()
                    self._capture_report_token("power")
                    await self._write(self.plug_session.switch_read_frame())
                    cap = capability_for(self.model)
                    if cap.night_light_cmd is not None:
                        await self._write(build_night_light_read_frame(self.model))
                    if self.model == "H5089":
                        await self._write(
                            build_night_light_colour_read_frame(self.model))
                        await self._write(build_h5089_night_light_wake_read())
                        await self._write(build_h5089_night_light_sleep_read())
                    if self.model in ("H5086", "H5089"):
                        await self._write(build_child_lock_read_frame(self.model))
                    if self.model == "H5086":
                        # Indicator not-disturb window (AA 16): the
                        # reply is parsed by PlugSessionState and
                        # published via the notification handler; the
                        # poll waiter is satisfied by the switch
                        # reply, so this read cannot stall the poll.
                        await self._write(
                            build_indicator_not_disturb_read_frame(self.model))
                    if cap.energy:
                        await self._write(self.plug_session.electric_read_frame())
                    try:
                        async with asyncio.timeout(3):
                            await self._plug_reply.wait()
                    except TimeoutError:
                        # M6: a poll timeout is not success; stale
                        # state must not be re-presented as fresh.
                        raise UpdateFailed(
                            f"Govee {self.model}: no plug status reply"
                        ) from None
                    snapshot = self._snapshot()
                    self._reset_disconnect_timer()
                    return snapshot
                generations_before = (
                    self.power_report_generation,
                    self.family_report_generation,
                )
                replies = 0
                self._power_reply.clear()
                self._capture_report_token("power")
                await self._write(build_h7172_power_query())
                try:
                    async with asyncio.timeout(3):
                        await self._power_reply.wait()
                except TimeoutError:
                    pass
                else:
                    replies += 1
                if self.model in KETTLE_TEMPERATURE_MODELS:
                    self._temperature_reply.clear()
                    await self._write(build_kettle_temperature_query())
                    try:
                        async with asyncio.timeout(3):
                            await self._temperature_reply.wait()
                    except TimeoutError:
                        pass
                    else:
                        replies += 1
                queries = self.family_query_frames()
                if queries:
                    self._family_reply.clear()
                    self._capture_report_token("family")
                    for frame in queries:
                        await self._write(frame)
                    try:
                        async with asyncio.timeout(3):
                            await self._family_reply.wait()
                    except TimeoutError:
                        pass
                    else:
                        replies += 1
                if replies == 0 and generations_before == (
                    self.power_report_generation,
                    self.family_report_generation,
                ):
                    # M6: every query timed out -- not a successful
                    # poll, however good the cached snapshot looks.
                    raise UpdateFailed(
                        f"Govee {self.model}: no status reply received"
                    )
                snapshot = self._snapshot()
                self._reset_disconnect_timer()
                return snapshot
        except (BleakError, TimeoutError, PlugAuthenticationError) as err:
            raise UpdateFailed(f"Unable to read Govee {self.model}: {err}") from err

    # -- writes ----------------------------------------------------------

    async def _async_write_family(
        self, frame: bytes, *, readback: bytes | None = None, optimistic=None
    ) -> None:
        """Write one exact family frame, update state, read back if evidenced."""
        self._enforce_not_cloud_only("local appliance command")
        async with self._lock:
            await self._ensure_connected()
            if readback is not None:
                self._capture_report_token("family")
            await self._write(frame)
            if optimistic is not None:
                optimistic()
            self.async_set_updated_data(self._snapshot())
            if readback is not None:
                await self._write(readback)
            self._reset_disconnect_timer()

    def _enforce_not_cloud_only(self, feature: str) -> None:
        from .unified_routing import enforce_not_cloud_only

        enforce_not_cloud_only(
            getattr(self, "hass", None),
            DeviceIdentity(source="bluetooth", identifier=self.address),
            feature,
        )

    def _require(self, feature: str) -> None:
        if feature not in self.features:
            raise InsufficientEvidenceError(
                f"{self.model}: {feature} has no evidenced local layout; "
                "refusing to guess"
            )

    async def async_set_power(self, enabled: bool, outlet: int = 0) -> None:
        self._enforce_not_cloud_only("local appliance power")
        async with self._lock:
            await self._ensure_connected()
            if self.plug_session is not None:
                # Raises PlugAuthenticationError unless the plug confirmed
                # B2 acceptance on this connection; no switch frame is
                # sent and no state is updated before that confirmation.
                await self._plug_authenticate()
                if self.plug_session.authenticated is not True:
                    raise PlugAuthenticationError(
                        f"Govee {self.model}: plug session is not "
                        "authenticated; switch command not sent"
                    )
                await self._async_plug_switch_write(enabled, outlet)
                self._reset_disconnect_timer()
                return
            self._power_reply.clear()
            self._capture_report_token("power")
            packet = (
                build_h7172_power_write(enabled)
                if self.model in ICE_MAKER_MODELS
                else build_standard_power_write(enabled)
            )
            await self._write(packet)
            self.is_on = enabled
            self.async_set_updated_data(self._snapshot())
            # Read back with the exact APK query after an optimistic update.
            await self._write(build_h7172_power_query())
            self._reset_disconnect_timer()


    async def _async_plug_extra_write(self, frame: bytes, readback: bytes | None, feature: str) -> None:
        """Authenticated plug extra write (night light/total/child
        lock/indicator) with evidenced readback; state is only
        updated by the reply parser, never optimistically."""
        self._enforce_not_cloud_only(feature)
        async with self._lock:
            await self._ensure_connected()
            if self.plug_session is None:
                raise PlugSwitchError(f"Govee {self.model}: not a plug session")
            await self._plug_authenticate()
            if self.plug_session.authenticated is not True:
                raise PlugAuthenticationError(
                    f"Govee {self.model}: plug session is not "
                    "authenticated; command not sent")
            await self._write(frame)
            if readback is not None:
                await self._write(readback)
            self.async_set_updated_data(self._snapshot())
            self._reset_disconnect_timer()

    async def async_set_plug_night_light(self, on: bool) -> None:
        await self._async_plug_extra_write(
            build_night_light_write_frame(self.model, on),
            build_night_light_read_frame(self.model),
            "plug night light")

    async def async_set_plug_night_light_colour(
        self, rgb: tuple[int, int, int], *, kelvin: int = 0
    ) -> None:
        """Steady RGB (Kelvin 0000) via LightRgbController; the
        colour state is only ever taken from the AA 1B 05
        readback, never optimistically."""
        await self._async_plug_extra_write(
            build_night_light_colour_write_frame(
                self.model, rgb, kelvin=kelvin),
            build_night_light_colour_read_frame(self.model),
            "plug night light colour")

    async def async_set_plug_night_light_value(self, value: int) -> None:
        await self._async_plug_extra_write(
            build_night_light_value_write_frame(self.model, value),
            build_night_light_read_frame(self.model),
            "plug night light value")

    async def _plug_schedule_exchange(self, frame: bytes) -> dict:
        """Write an H5089 wake/sleep read, await its AA reply."""
        waiter: asyncio.Future[dict] = (
            asyncio.get_running_loop().create_future())
        self._plug_schedule_waiters[frame[1]] = waiter
        try:
            await self._write(frame)
            return await asyncio.wait_for(waiter, 5.0)
        except TimeoutError:
            raise TimeoutError(
                f"Govee {self.model}: no night-light schedule reply "
                f"to cmd 0x{frame[1]:02x}") from None
        finally:
            if self._plug_schedule_waiters.get(frame[1]) is waiter:
                del self._plug_schedule_waiters[frame[1]]

    # Named schedule fields the traced APK layouts label; every
    # other field (extra/repeat/wake_time/close_time/cur_time/RGB/
    # kelvin) is preserved from the fresh read and never exposed
    # as a labelled control -- its semantics are untraced.
    _H5089_SCHEDULE_FIELDS = {
        True: {"enable": (0, 1), "end_brightness": (0, 255),
               "wake_hour": (0, 23), "wake_minute": (0, 59)},
        False: {"enable": (0, 1), "start_brightness": (0, 255)},
    }

    async def _async_set_plug_night_light_schedule(
            self, *, wake: bool, field: str = "enable",
            value: int | bool) -> dict:
        """Set one named H5089 wake/sleep field, preserving every
        other field from a fresh device read (extra/repeat/RGB/
        kelvin semantics are untraced, so they are never invented
        or relabelled).  Refuses pre-write when the read does not
        answer/parse; state is published only from the readback,
        and the readback field must equal the requested value.
        Experimental.
        """
        if self.model != "H5089":
            raise InsufficientEvidenceError(
                f"{self.model}: night-light wake/sleep grammar is "
                "evidenced for H5089 only")
        bounds = self._H5089_SCHEDULE_FIELDS[wake].get(field)
        if bounds is None:
            raise ValueError(
                f"{field!r} is not a named H5089 "
                f"{'wake' if wake else 'sleep'} schedule field")
        if field == "enable":
            if type(value) is not bool:
                raise ValueError("enabled must be a bool")
            requested = 1 if value else 0
        else:
            if type(value) is not int or not bounds[0] <= value <= bounds[1]:
                raise ValueError(
                    f"{field} must be {bounds[0]}..{bounds[1]}")
            requested = value
        feature = "plug night light wake" if wake else "plug night light sleep"
        self._enforce_not_cloud_only(feature)
        read_frame = (build_h5089_night_light_wake_read() if wake
                      else build_h5089_night_light_sleep_read())
        builder = (build_h5089_night_light_wake_write if wake
                   else build_h5089_night_light_sleep_write)
        async with self._lock:
            await self._ensure_connected()
            if self.plug_session is None:
                raise PlugSwitchError(f"Govee {self.model}: not a plug session")
            await self._plug_authenticate()
            if self.plug_session.authenticated is not True:
                raise PlugAuthenticationError(
                    f"Govee {self.model}: plug session is not "
                    "authenticated; command not sent")
            current = await self._plug_schedule_exchange(read_frame)
            merged = dict(current)
            merged[field] = requested
            await self._write(builder(**merged))
            actual = await self._plug_schedule_exchange(read_frame)
            self.async_set_updated_data(self._snapshot())
            self._reset_disconnect_timer()
        if actual.get(field) != requested:
            raise ValueError(
                f"Govee {self.model}: {feature} readback {field} is "
                f"{actual.get(field)!r}, not requested {requested!r}")
        return actual

    async def async_set_plug_night_light_wake_enabled(
            self, enabled: bool) -> dict:
        return await self._async_set_plug_night_light_schedule(
            wake=True, value=enabled)

    async def async_set_plug_night_light_sleep_enabled(
            self, enabled: bool) -> dict:
        return await self._async_set_plug_night_light_schedule(
            wake=False, value=enabled)

    async def async_set_plug_night_light_schedule_field(
            self, *, wake: bool, field: str, value: int) -> dict:
        """Named-field schedule setter for the number entities."""
        return await self._async_set_plug_night_light_schedule(
            wake=wake, field=field, value=value)

    async def async_set_plug_total(self, on: bool) -> None:
        await self._async_plug_extra_write(
            build_total_switch_write_frame(self.model, on),
            build_total_switch_read_frame(self.model)
            if capability_for(self.model).total_switch_cmd is not None else None,
            "plug total switch")
        # Refresh outlet states after a total write.
        async with self._lock:
            await self._ensure_connected()
            await self._write(self.plug_session.switch_read_frame())
            self.async_set_updated_data(self._snapshot())
            self._reset_disconnect_timer()

    async def async_set_plug_child_lock(self, on: bool) -> None:
        await self._async_plug_extra_write(
            build_child_lock_write_frame(self.model, on),
            build_child_lock_read_frame(self.model),
            "plug child lock")

    async def async_set_plug_indicator_not_disturb(self, info) -> None:
        await self._async_plug_extra_write(
            build_indicator_not_disturb_write_frame(self.model, info),
            build_indicator_not_disturb_read_frame(self.model),
            "plug indicator not-disturb")

    async def async_set_plug_indicator_enabled(self, enabled: bool) -> None:
        """H5086 indicator light on/off, preserving the stored window.

        The 6-byte LightController payload always carries the full
        not-disturb window (start/end + forever flag), so the enable
        bit cannot be sent on its own.  The window is taken from the
        last ``AA 16`` readback (polled every update); if no readback
        has arrived yet, refuse rather than invent window bytes.
        """
        if self.plug_session is None:
            raise ValueError(
                f"Govee {self.model}: not a plug session")
        current = self.plug_session.indicator_not_disturb
        if current is None:
            raise ValueError(
                f"Govee {self.model}: indicator window unknown -- "
                "no AA 16 readback yet; refusing to invent window bytes")
        await self.async_set_plug_indicator_not_disturb(
            IndicatorNotDisturb(
                enable=bool(enabled),
                start_hour=current.start_hour,
                start_min=current.start_min,
                end_hour=current.end_hour,
                end_min=current.end_min,
                forever=current.forever,
            ))

    async def _async_plug_switch_write(self, enabled: bool, outlet: int) -> None:
        """Write one outlet and confirm it; never publish optimistic state.

        Confirmation is the evidenced write ack (33 01 reply with
        frame[2] == 0, which PlugSessionState already folds into
        switch_states) or a switch readback (AA 01) showing the
        requested state.  The read frame is sent right after the
        write, as before, so command order is unchanged.

        Outcomes:
        * ack success -> ``confirmed_ack``;
        * readback matches -> ``confirmed_readback``;
        * readback shows a different state and no ack arrives ->
          ``readback_mismatch``: published state is the readback
          truth (the switch visibly flips back), logged as a warning;
        * negative ack -> ``rejected``, PlugSwitchError, prior state
          kept;
        * neither ack nor readback in time (or disconnect) ->
          ``uncertain``, PlugSwitchError, published state unknown
          (None) rather than the requested state.
        """
        assert self.plug_session is not None
        waiter: asyncio.Future[tuple[str, Any]] = (
            asyncio.get_running_loop().create_future()
        )
        self._plug_switch_waiter = waiter
        readback_states: tuple[bool, ...] | None = None
        self._capture_report_token("power")
        try:
            await self._write(
                self.plug_session.switch_write_frame(enabled, outlet)
            )
            await self._write(self.plug_session.switch_read_frame())
            deadline = asyncio.get_running_loop().time() + PLUG_SWITCH_TIMEOUT
            while True:
                remaining = deadline - asyncio.get_running_loop().time()
                if remaining <= 0:
                    raise TimeoutError
                kind, value = await asyncio.wait_for(
                    asyncio.shield(waiter), remaining
                )
                if kind == "ack":
                    if value:
                        self.plug_switch_outcome = "confirmed_ack"
                        break
                    self.plug_switch_outcome = "rejected"
                    self.async_set_updated_data(self._snapshot())
                    raise PlugSwitchError(
                        f"Govee {self.model}: plug rejected the switch "
                        "command; state was not changed",
                        CommandOutcome.REJECTED,
                    )
                # kind == "state": a readback/heartbeat state frame.
                readback_states = value
                if (
                    readback_states is not None
                    and outlet < len(readback_states)
                    and readback_states[outlet] is enabled
                ):
                    self.plug_switch_outcome = "confirmed_readback"
                    break
                # Mismatched readback may be a pre-write heartbeat;
                # keep waiting for the ack until the deadline.  The
                # waiter is single-use, so re-register for the ack.
                waiter = asyncio.get_running_loop().create_future()
                self._plug_switch_waiter = waiter
        except PlugSwitchError:
            if self.plug_switch_outcome != "rejected":
                # Disconnect mid-write: outcome genuinely uncertain.
                self.plug_switch_outcome = "uncertain"
                self.plug_session.switch_states = None
                self.is_on = None
                self._note_power_unknown(outlet)
                self.async_set_updated_data(self._snapshot())
            raise
        except TimeoutError:
            if readback_states is not None:
                # Device answered and shows a different state: that is
                # the truth to publish, not the requested state.
                self.plug_switch_outcome = "readback_mismatch"
                _LOGGER.warning(
                    "Govee %s outlet %d: switch write to %s was not "
                    "confirmed; readback shows %s",
                    self.model, outlet, enabled,
                    readback_states[outlet]
                    if outlet < len(readback_states) else None,
                )
                self.async_set_updated_data(self._snapshot())
                return
            self.plug_switch_outcome = "uncertain"
            self.plug_session.switch_states = None
            self.is_on = None
            self._note_power_unknown(outlet)
            self.async_set_updated_data(self._snapshot())
            raise PlugSwitchError(
                f"Govee {self.model}: switch command outcome is "
                "uncertain (no acknowledgement or readback); state "
                "is unknown until the next successful read"
            ) from None
        finally:
            if self._plug_switch_waiter is waiter:
                self._plug_switch_waiter = None
        if self.plug_session.switch_states:
            self.is_on = self.plug_session.switch_states[0]
        self.async_set_updated_data(self._snapshot())

    async def async_set_mode(self, mode: str) -> None:
        """Select a mode using this package's own mode numbering."""
        fam = self.family
        if fam is None or mode not in fam.modes:
            raise InsufficientEvidenceError(
                f"{self.model}: mode {mode!r} is not in this package's table"
            )
        if mode == "custom":
            raise InsufficientEvidenceError(
                f"{self.model}: custom schedule/bean payload is not wired; "
                "refusing to send a bare custom mode byte"
            )
        if "kettle_mode_temp" in self.features:
            await self.async_set_kettle_mode_temp(mode=mode)
            return
        if fam.family.startswith("kettle_"):
            raise InsufficientEvidenceError(
                f"{self.model}: kettle mode write serializer unproven "
                "(only H7173/H7175 mode+temperature is evidenced)"
            )
        if mode == "gear":
            if self.gear is None:
                raise AppliancePreSendError(
                    "set the gear level first; current gear is unknown"
                )
            await self.async_set_gear(self.gear)
            return
        if mode == "auto" and "auto_humidity" in self.features:
            target = (
                self.auto_humidity.target_pct if self.auto_humidity
                else self.pending_auto_humidity_pct
            )
            if target is None:
                raise AppliancePreSendError(
                    "set the target humidity first; no auto target is known"
                )
            await self.async_set_auto_humidity(target)
            return
        if mode == "auto" and fam.family in _AUTO_REFUSED_FAMILIES:
            raise InsufficientEvidenceError(
                f"{self.model}: auto payload is gated/unwrapped in the APK "
                "evidence; refusing to guess its layout"
            )
        if mode not in controllable_modes(self.model):
            raise InsufficientEvidenceError(
                f"{self.model}: mode {mode!r} has no evidenced write payload"
            )
        frame = build_mode_value_write(self.model, mode, 0)
        mode_byte = fam.modes[mode]

        def optimistic() -> None:
            self.mode_state = ModeState(mode, mode_byte, 0, b"")

        readback = None if fam.family == "humidifier_h7149" \
            else build_mode_query(self.model)
        await self._async_write_family(frame, readback=readback,
                                       optimistic=optimistic)

    async def async_set_gear(self, gear: int) -> None:
        self._require("gear")
        if self.model in FAN_SPEED_MODELS:
            # Captured H7101/H7111 speed frame (33 05 01 <step>);
            # byte-identical to the APK gear frame, step clamped
            # 1..12 as upstream.  H7102 keeps the APK builder.
            gear = max(1, min(12, int(gear)))
            frame = build_fan_speed_frame(gear)
        else:
            frame = build_gear_write(self.model, gear)

        def optimistic() -> None:
            self.gear = gear
            if self.family and "gear" in self.family.modes:
                self.mode_state = ModeState(
                    "gear", self.family.modes["gear"], gear, b"")

        readback = None
        if self.family and self.family.family != "humidifier_h7149":
            readback = build_mode_query(self.model)
        await self._async_write_family(frame, readback=readback,
                                       optimistic=optimistic)

    async def async_set_auto_humidity(
        self, target_pct: int, *, auto_close: bool | None = None,
        comfortable: bool | None = None,
    ) -> None:
        self._require("auto_humidity")
        if auto_close is None:
            auto_close = self.auto_humidity.auto_close if self.auto_humidity else False
        if comfortable is None:
            comfortable = self.auto_humidity.comfortable if self.auto_humidity else False
        frame = build_auto_humidity_write(
            self.model, target_pct, auto_close=auto_close,
            comfortable=comfortable)

        def optimistic() -> None:
            self.auto_humidity = AutoHumidityState(
                target_pct, auto_close, comfortable)
            self.pending_auto_humidity_pct = target_pct
            self.mode_state = ModeState("auto", 3, target_pct, b"")

        await self._async_write_family(
            frame, readback=build_mode_query(self.model, selector=3),
            optimistic=optimistic)

    async def async_set_constant_temp(
        self, *, is_open: bool | None = None, target_temp: float | None = None
    ) -> None:
        """Constant-temperature on/off and/or target, preserving known fields.

        The unit flag and auto-off switch come from the last device reply;
        without one we refuse rather than assume Fahrenheit/Celsius.
        """
        self._require("constant_temp")
        known = self.constant_temp
        if known is None:
            raise AppliancePreSendError(
                "constant-temperature state is unknown yet; "
                "wait for a device reply before changing it"
            )
        open_ = known.is_open if is_open is None else is_open
        raw = known.target_temp_raw if target_temp is None \
            else int(round(target_temp * 100))
        frame = build_constant_temp_write(
            self.model, is_open=open_, auto_off_switch=known.auto_off_switch,
            target_temp_raw=raw,
            target_is_fahrenheit=known.target_is_fahrenheit)

        def optimistic() -> None:
            self.constant_temp = ConstantTempState(
                open_, known.auto_off_switch, raw,
                known.target_is_fahrenheit, b"")

        await self._async_write_family(
            frame, readback=build_constant_temp_query(self.model),
            optimistic=optimistic)

    async def async_set_heater_auto(
        self, *, variant: str | None = None, is_auto_off: bool = False,
        target_temp_raw: int = 0, target_is_fahrenheit: bool = False,
        **kwargs: Any,
    ) -> None:
        """Heater auto mode; refuses unless a variant is explicitly evidenced."""
        variant = variant or self.heater_auto_variant
        if variant is None:
            raise InsufficientEvidenceError(
                f"{self.model}: heater auto payload variant is gated by "
                "SKU/firmware/goodsType in the APK and is not known for "
                "this device; refusing to guess"
            )
        frame = build_heater_auto_write(
            self.model, variant=variant, is_auto_off=is_auto_off,
            target_temp_raw=target_temp_raw,
            target_is_fahrenheit=target_is_fahrenheit, **kwargs)
        await self._async_write_family(
            frame, readback=build_mode_query(self.model))

    async def async_set_child_lock(self, enabled: bool) -> None:
        self._require("child_lock")
        frame = build_child_lock_write(self.model, enabled)

        def optimistic() -> None:
            self.child_lock = enabled

        await self._async_write_family(
            frame, readback=build_child_lock_query(self.model),
            optimistic=optimistic)

    async def async_set_indicator_light(self, enabled: bool) -> None:
        """H7121 indicator light: ``33 16 <1|0>``.

        No indicator-light read layout is evidenced in the APK
        extract, so there is no readback frame: state is updated
        optimistically and stays unknown until set from here.
        """
        self._require("indicator_light")
        frame = build_indicator_light_write(self.model, enabled)

        def optimistic() -> None:
            self.indicator_light = enabled

        await self._async_write_family(frame, optimistic=optimistic)

    async def async_set_shake(
        self, enabled: bool, *, speed: int | None = None,
        angle: int | None = None,
    ) -> None:
        self._require("shake")
        assert self.family is not None
        if self.family.family == "fan_h7111":
            if self.model in FAN_ENCRYPTED_MODELS:
                # Captured oscillation lives in a V1 encrypted
                # session (33 16); the APK frame is 33 1F 01.
                # Try the session once per connection; success
                # sends 33 16 wrapped (and this connection stays
                # encrypted), failure falls back to the APK frame
                # plaintext for this connection.  Experimental.
                self._enforce_not_cloud_only("fan oscillation")
                async with self._lock:
                    await self._ensure_connected()
                    await self._ensure_h5083_session()
                    session = self._h5083_session
                    encrypted = bool(
                        session is not None
                        and session.session_key is not None)
                    frame = (build_fan_oscillation_frame(enabled)
                             if encrypted
                             else build_shake_write(self.model, enabled))
                    self._capture_report_token("family")
                    await self._write(frame)
                    self.shake_on = enabled
                    self.async_set_updated_data(self._snapshot())
                    await self._write(build_shake_query(self.model))
                    self._reset_disconnect_timer()
                return
            frame = build_shake_write(self.model, enabled)

            def optimistic() -> None:
                self.shake_on = enabled

            await self._async_write_family(
                frame, readback=build_shake_query(self.model),
                optimistic=optimistic)
            return
        # H7105 rich ShakeBean frame.
        if not enabled:
            direction = self.shake_state.direction if self.shake_state else 0
            frame = build_h7105_shake_write(H7105Shake(
                False, 1, 30, 90.0, 0, direction))

            def optimistic_off() -> None:
                self.shake_on = False
                if self.shake_state is not None:
                    self.shake_state = H7105Shake(
                        False, self.shake_state.speed, self.shake_state.angle,
                        self.shake_state.center_axle_angle,
                        self.shake_state.symmetry, direction)

            await self._async_write_family(
                frame, readback=build_shake_query(self.model),
                optimistic=optimistic_off)
            return
        known = self.shake_state
        speed = speed if speed is not None else (
            known.speed if known else self.pending_shake_speed)
        angle = angle if angle is not None else (
            known.angle if known else self.pending_shake_angle)
        if speed is None or angle is None:
            raise AppliancePreSendError(
                "set oscillation speed and angle first; "
                "current shake settings are unknown"
            )
        # Centre/symmetry defaults are the APK parser's own defaults
        # (centre 90.0, symmetry 0) when no device state is known.
        centre = known.center_axle_angle if known else 90.0
        symmetry = known.symmetry if known else 0
        shake = H7105Shake(True, speed, angle, centre, symmetry)
        frame = build_h7105_shake_write(shake)

        def optimistic_on() -> None:
            self.shake_on = True
            self.shake_state = shake

        await self._async_write_family(
            frame, readback=build_shake_query(self.model),
            optimistic=optimistic_on)

    async def async_set_timer_group(
        self, *, enable: bool | None = None, hour: int | None = None,
        minute: int | None = None,
    ) -> None:
        """Edit timer group 0, preserving every other field from the reply."""
        self._require("timer")
        known = self.timer_group
        if known is None:
            raise AppliancePreSendError(
                "timer state is unknown yet; refusing to invent a schedule"
            )
        timer = TimerGroup(
            group=known.group,
            enable=known.enable if enable is None else enable,
            open_=known.open_,
            hour=known.hour if hour is None else hour,
            minute=known.minute if minute is None else minute,
            repeat=known.repeat, mode=known.mode,
            mode_value=known.mode_value, night_light=known.night_light,
            rewu=known.rewu, shake=known.shake)
        # H7122's serializer appends BE16 area; its value is not in the
        # parsed reply, so the evidenced zero-area form is used.
        area = 0 if self.family and self.family.family == "purifier_h7122" else None
        frame = build_timer_group_write(self.model, timer, area=area)

        def optimistic() -> None:
            self.timer_group = timer

        await self._async_write_family(
            frame,
            readback=build_timer_group_query(self.model, known.group),
            optimistic=optimistic)

    async def async_set_delay_start(
        self, is_on: bool, *, minutes: int | None = None,
        timestamp: int | None = None,
    ) -> None:
        self._require("delay_start")
        if minutes is None:
            minutes = (
                self.delay_start.set_minutes if self.delay_start
                else self.pending_delay_minutes)
        if minutes is None:
            raise AppliancePreSendError(
                "set the delay minutes first; no delay is known")
        if timestamp is None:
            # The APK passes epoch seconds it computes at send time; the
            # exact device semantics of this field are unproven.
            timestamp = int(time.time())
        frame = build_delay_start_write(
            self.model, is_on=is_on, set_minutes=minutes,
            timestamp=timestamp)

        def optimistic() -> None:
            self.delay_start = DelayStartState(is_on, minutes, timestamp)
            self.pending_delay_minutes = minutes

        await self._async_write_family(
            frame, readback=build_delay_start_query(self.model),
            optimistic=optimistic)

    async def async_set_keep_warm(
        self, is_on: bool, *, minutes: int | None = None
    ) -> None:
        self._require("keep_warm")
        if minutes is None:
            minutes = (
                self.keep_warm.set_minutes if self.keep_warm
                else self.pending_keep_warm_minutes)
        if minutes is None:
            raise AppliancePreSendError(
                "set the keep-warm minutes first; no duration is known")
        frame = build_keep_warm_write(
            self.model, is_keep_warm=is_on, set_minutes=minutes)

        def optimistic() -> None:
            self.keep_warm = KeepWarmState(is_on, minutes, 0)
            self.pending_keep_warm_minutes = minutes

        await self._async_write_family(
            frame, readback=build_keep_warm_query(self.model),
            optimistic=optimistic)

    async def async_set_kettle_mode_temp(
        self, *, mode: str | None = None, temp_c: int | None = None
    ) -> None:
        """Kettle mode+target temperature (H7173/H7175 serializer only).

        Setting only the temperature before a mode is known stores it as
        the pending target (no frame); selecting a mode then sends the
        exact mode+temperature frame.  Selecting a mode with no known
        target refuses rather than inventing a temperature.
        """
        self._require("kettle_mode_temp")
        if temp_c is not None:
            self.kettle_target_temp_c = temp_c
        if mode is None:
            mode = self.mode_state.mode if self.mode_state else None
            if mode is None:
                # Pending target only, zero frames.  The number
                # entity does not claim routed support in this state
                # (H9), so no sent expectation is recorded.
                self.async_set_updated_data(self._snapshot())
                return
        if self.kettle_target_temp_c is None:
            raise AppliancePreSendError(
                "set the target temperature first; no kettle target is known"
            )
        frame = build_kettle_mode_temp_write(
            self.model, mode, self.kettle_target_temp_c)
        assert self.family is not None
        mode_byte = self.family.modes[mode]

        def optimistic() -> None:
            self.mode_state = ModeState(mode, mode_byte, 0, b"")

        await self._async_write_family(
            frame, readback=build_mode_query(self.model),
            optimistic=optimistic)

    async def async_set_ice_size(self, size_value: int) -> None:
        self._require("ice_size")
        frame = build_ice_size_write(self.model, size_value)

        def optimistic() -> None:
            self.ice_size = size_value

        await self._async_write_family(
            frame, readback=build_ice_size_query(self.model),
            optimistic=optimistic)

    # -- bean writes (pass 2) -------------------------------------------
    # Every write preserves the fields it does not change from the
    # last device reply; a partial write with unknown state refuses
    # (AppliancePreSendError, zero frames) instead of inventing the
    # missing fields.  A fully specified write may go without a
    # prior reply.  Readback queries follow each write.

    async def async_set_h7161_custom(
        self, kind: str, *, on: bool | None = None,
        level: int | None = None, minutes: int | None = None,
        voice_code: int | None = None, voice_volume: int | None = None,
    ) -> None:
        """Custom fog (level 0..2) / lighting / voice bean write."""
        self._require("h7161_custom")
        if kind not in ("fog", "lighting", "voice"):
            raise AppliancePreSendError(f"unknown custom kind {kind!r}")
        known = self.h7161_custom.get(kind)
        if level is None and on is not None:
            level = 1 if on else 0
        if level is None:
            level = known.level if known else None
        if minutes is None:
            minutes = known.minutes if known else None
        if kind == "voice":
            if voice_code is None:
                voice_code = known.voice_code if known else None
            if voice_volume is None:
                voice_volume = known.voice_volume if known else None
            if voice_code is None or voice_volume is None:
                raise AppliancePreSendError(
                    "custom voice state is unknown yet; wait for a "
                    "device reply before changing it")
        if level is None or minutes is None:
            raise AppliancePreSendError(
                f"custom {kind} state is unknown yet; wait for a "
                "device reply before changing it")
        frame = build_h7161_custom_write(
            self.model, kind, level=level, minutes=minutes,
            voice_code=1 if voice_code is None else voice_code,
            voice_volume=80 if voice_volume is None else voice_volume)
        state = CustomScheduleState(
            on=level != 0, minutes=minutes,
            leave_seconds=known.leave_seconds if known else None,
            voice_code=voice_code if kind == "voice" else None,
            voice_volume=voice_volume if kind == "voice" else None,
            level=level)

        def optimistic() -> None:
            self.h7161_custom[kind] = state
            self._pending_h7161_custom_kind = kind

        await self._async_write_family(
            frame, readback=build_h7161_custom_query(self.model, kind),
            optimistic=optimistic)

    async def async_set_swing_leaf(
        self, *, enable: bool | None = None, speed: int | None = None,
        wind_area: int | None = None,
    ) -> None:
        """H7133 swing leaf; speed/wind_area are APK 1..3 choices."""
        self._require("swing_leaf")
        known = self.swing_leaf
        enable = known.enable if enable is None and known else enable
        speed = known.speed if speed is None and known else speed
        wind_area = (
            known.wind_area if wind_area is None and known else wind_area)
        if enable is None or speed is None or wind_area is None:
            raise AppliancePreSendError(
                "swing leaf state is unknown yet; wait for a device "
                "reply before changing it")
        if speed not in (1, 2, 3) or wind_area not in (1, 2, 3):
            raise AppliancePreSendError(
                "swing speed/wind area must be 1, 2 or 3 "
                "(APK low/mid/high, all/top/bottom)")
        frame = build_swing_leaf_write(
            self.model, enable=enable, speed=speed, wind_area=wind_area)
        state = SwingLeafState(enable, speed, wind_area)

        def optimistic() -> None:
            self.swing_leaf = state

        await self._async_write_family(
            frame, readback=build_swing_leaf_query(self.model),
            optimistic=optimistic)

    async def async_set_rotate(self, on: bool) -> None:
        self._require("rotate")
        frame = build_rotate_write(self.model, on)

        def optimistic() -> None:
            self.rotate_on = on

        await self._async_write_family(
            frame, readback=build_rotate_query(self.model),
            optimistic=optimistic)

    async def async_set_not_disturb(
        self, *, enable: bool | None = None, forever: bool | None = None,
        start_hour: int | None = None, start_min: int | None = None,
        end_hour: int | None = None, end_min: int | None = None,
    ) -> None:
        self._require("not_disturb")
        known = self.not_disturb
        values = {
            "enable": enable, "forever": forever,
            "start_hour": start_hour, "start_min": start_min,
            "end_hour": end_hour, "end_min": end_min,
        }
        for name, value in values.items():
            if value is None and known is not None:
                values[name] = getattr(known, name)
        if any(value is None for value in values.values()):
            raise AppliancePreSendError(
                "not-disturb state is unknown yet; wait for a device "
                "reply before changing it")
        state = NotDisturbState(**values)  # type: ignore[arg-type]
        frame = build_not_disturb_write(self.model, state)

        def optimistic() -> None:
            self.not_disturb = state

        await self._async_write_family(
            frame, readback=build_not_disturb_query(self.model),
            optimistic=optimistic)

    async def async_set_gear_position(
        self, *, low: int | None = None, high: int | None = None,
    ) -> None:
        """H7140 low/high gear bounds; APK UI invariant 1<=low<high<=8.

        The other bound must be known from a reply, so a write can
        never silently break low < high.
        """
        self._require("gear_position")
        known = self.gear_position
        if known is None:
            raise AppliancePreSendError(
                "gear position is unknown yet; wait for a device "
                "reply before changing it")
        new_low = known.low if low is None else low
        new_high = known.high if high is None else high
        if not 1 <= new_low < new_high <= 8:
            raise AppliancePreSendError(
                "gear position must satisfy 1 <= low < high <= 8 "
                f"(APK manual gear setting); got low={new_low} "
                f"high={new_high}, nothing sent")
        for is_high, value in ((False, low), (True, high)):
            if value is None:
                continue
            frame = build_gear_position_write(
                self.model, flag=is_high, value=value)
            state = GearPositionState(new_low, new_high)

            def optimistic(state=state) -> None:
                self.gear_position = state

            await self._async_write_family(
                frame, readback=build_gear_position_query(self.model),
                optimistic=optimistic)

    async def async_set_kettle_diy_slot(
        self, slot: int, *, temp_c: int | None = None,
        memory: bool | None = None, brew_open: bool | None = None,
    ) -> None:
        """Edit one H7170 DIY slot (0..3), preserving its diy_id and
        the sibling slot exactly (unset sibling stays all-0xFF)."""
        self._require("kettle_diy")
        if type(slot) is not int or not 0 <= slot <= 3:
            raise AppliancePreSendError("kettle DIY slot must be 0..3")
        group_index, child_index = divmod(slot, 2)
        group = self.kettle_diy.get(group_index)
        if group is None:
            raise AppliancePreSendError(
                "kettle DIY state is unknown yet; wait for a device "
                "reply before changing it")
        children = [group.first, group.second]
        child = children[child_index]
        if child is None:
            raise AppliancePreSendError(
                f"kettle DIY slot {slot} is unset on the device; "
                "there is no diy_id to preserve, refusing to invent one")
        new_child = KettleDiyChild(
            temp_c=float(child.temp_c if temp_c is None else temp_c),
            memory=child.memory if memory is None else memory,
            diy_id=child.diy_id,
            brew_open=child.brew_open if brew_open is None else brew_open)
        children[child_index] = new_child
        frame = build_kettle_diy_write(
            self.model, group_index, children[0], children[1])
        new_group = KettleDiyGroup(group_index, children[0], children[1])

        def optimistic() -> None:
            self.kettle_diy[group_index] = new_group

        await self._async_write_family(
            frame, readback=build_kettle_diy_query(self.model, group_index),
            optimistic=optimistic)

    # -- transport / notify ----------------------------------------------

    # -- plug secret-key authentication -----------------------------------
    # Three separate stages, each with its own command-specific reply:
    #   1. token acquisition  (B1 read; only when no credential is held --
    #      this is pairing, and it is never repeated silently, see
    #      docs/PAIRING.md)
    #   2. token presentation (B2 write of the held credential)
    #   3. session readiness  (only the B2 success ack, frame[2] == 0,
    #      sets authenticated for the current connection)
    # Refusal, a missing token, a negative ack, a timeout, or a
    # disconnect at any stage raises PlugAuthenticationError.  In
    # particular a failed presentation never falls back to stage 1:
    # reading a fresh token would be a silent re-pair, which can rotate
    # the credential and break the phone app's BLE access.

    @property
    def plug_repair_issue_id(self) -> str:
        """Stable Repairs issue id for this plug (model + address)."""
        suffix = "".join(
            char if char.isalnum() else "_"
            for char in self.address.lower()
        )
        return f"plug_pairing_{self.model.lower()}_{suffix}"

    def _raise_plug_repair_issue(self, reason: str) -> None:
        """Raise/update the pairing repair prompt (best effort).

        Signalling must never break the control path, and the token
        itself is never included -- only the model and a plain reason.
        The issue text (strings.json ``plug_pairing_required``) tells
        the user to close the Govee app, press the plug's button if
        prompted, and retry, or re-pair deliberately via
        reauthentication/removing and re-adding after the pairing
        warning.  Cleared on successful authentication.
        """
        try:
            from homeassistant.helpers import issue_registry as ir

            ir.async_create_issue(
                self.hass,
                DOMAIN,
                self.plug_repair_issue_id,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key="plug_pairing_required",
                translation_placeholders={
                    "model": self.model,
                    "reason": reason,
                },
            )
        except Exception:  # noqa: BLE001 - repair signalling is best effort
            _LOGGER.debug(
                "Could not raise plug pairing repair issue for %s",
                self.model, exc_info=True,
            )

    def _clear_plug_repair_issue(self) -> None:
        try:
            from homeassistant.helpers import issue_registry as ir

            ir.async_delete_issue(self.hass, DOMAIN, self.plug_repair_issue_id)
        except Exception:  # noqa: BLE001 - repair signalling is best effort
            _LOGGER.debug(
                "Could not clear plug pairing repair issue for %s",
                self.model, exc_info=True,
            )

    async def _plug_authenticate(self) -> None:
        """Confirm plug session readiness on the current connection."""
        assert self.plug_session is not None
        # H5083: the encrypted session must exist before B1/B2 --
        # every plug frame after the handshake is wrapped.
        await self._ensure_h5083_session()
        if self.plug_session.authenticated is True:
            return  # already confirmed on this connection (reset on
            # every connect/disconnect, so this cannot be stale)
        if self.plug_session.secret_token is None:
            await self._plug_acquire_token()
        await self._plug_present_token()
        if self.plug_session.authenticated is not True:
            raise PlugAuthenticationError(
                f"Govee {self.model}: plug did not confirm authentication"
            )
        self._plug_credential_unreadable = False
        self._clear_plug_repair_issue()

    async def _ensure_h5083_session(self) -> None:
        """Run the H5083 e7 handshake once per connection.

        No-op for plaintext models and when a session key is
        already established on this connection (it is invalidated
        on every disconnect, so a stale key cannot be reused).
        Handshake frames themselves are written raw (they are
        already V1-wrapped under the static key by the builder);
        ``_write`` only wraps once a session key exists.
        """
        session = self._h5083_session
        if session is None or session.session_key is not None:
            return
        is_fan = self.model in FAN_ENCRYPTED_MODELS
        if is_fan and self._fan_plaintext_fallback:
            return  # already refused/timed out on this connection
        waiter: asyncio.Future[bytes] = (
            asyncio.get_running_loop().create_future()
        )
        self._h5083_handshake_waiter = waiter
        try:
            await self._write(session.handshake_frame(1))
            reply = await asyncio.wait_for(
                waiter,
                FAN_HANDSHAKE_TIMEOUT if is_fan
                else H5083_HANDSHAKE_TIMEOUT)
        except TimeoutError:
            if is_fan:
                # Plaintext firmware / no encrypted session: fall
                # back to APK frames for this connection only.
                session.invalidate()
                self._fan_plaintext_fallback = True
                _LOGGER.debug(
                    "Govee %s: fan encrypted handshake timed out; "
                    "plaintext fallback this connection", self.model)
                return
            raise PlugAuthenticationError(
                f"Govee {self.model}: timed out waiting for the "
                "encrypted-session handshake reply; no plug command "
                "was sent"
            ) from None
        finally:
            if self._h5083_handshake_waiter is waiter:
                self._h5083_handshake_waiter = None
        try:
            session.accept_handshake_reply(reply)
        except ValueError as err:
            session.invalidate()
            if is_fan:
                self._fan_plaintext_fallback = True
                return
            raise PlugAuthenticationError(
                f"Govee {self.model}: encrypted-session handshake "
                "reply did not validate; no plug command was sent"
            ) from err
        # Finish frame is static-key wrapped like the start frame,
        # so it must bypass session wrapping in _write.
        await self._write_raw(session.handshake_frame(2))

    async def _plug_acquire_token(self) -> None:
        """Stage 1: read the device-issued token (pairing; B1).

        H5083 answers AA B1 00 until its button is pressed, so for
        that model only, B1 is resent about once a second inside
        H5083_PAIRING_TIMEOUT and a refusal reply means "not yet",
        not failure.  Every other model keeps the single-attempt
        behaviour: a refusal is a refusal.
        """
        assert self.plug_session is not None
        pairing = self.model in H5083_ENCRYPTED_MODELS
        deadline = asyncio.get_running_loop().time() + (
            H5083_PAIRING_TIMEOUT if pairing else PLUG_AUTH_TIMEOUT
        )
        token: bytes | None = None
        while True:
            waiter: asyncio.Future[bytes | None] = (
                asyncio.get_running_loop().create_future()
            )
            self._plug_token_waiter = waiter
            try:
                await self._write(self.plug_session.read_secret_key_frame())
                remaining = deadline - asyncio.get_running_loop().time()
                if remaining <= 0:
                    raise TimeoutError
                wait = (
                    min(H5083_PAIRING_RETRY_INTERVAL, remaining)
                    if pairing else remaining
                )
                token = await asyncio.wait_for(
                    asyncio.shield(waiter), wait)
            except TimeoutError:
                if pairing and asyncio.get_running_loop().time() < deadline:
                    continue  # no answer yet; resend B1 (~1 s cadence)
                raise PlugAuthenticationError(
                    f"Govee {self.model}: timed out waiting for the plug to "
                    "provide its secret token; the plug may need its pairing "
                    "button pressed (see docs/PAIRING.md)"
                ) from None
            finally:
                if self._plug_token_waiter is waiter:
                    self._plug_token_waiter = None
            if token is not None:
                break
            if pairing and asyncio.get_running_loop().time() < deadline:
                # AA B1 00: button not pressed yet.  Wait out the
                # ~1 s cadence, then resend; never spin.
                await asyncio.sleep(H5083_PAIRING_RETRY_INTERVAL)
                continue
            break
        if token is None:
            self._raise_plug_repair_issue(
                "the plug refused to provide its pairing credential"
            )
            raise PlugAuthenticationError(
                f"Govee {self.model}: plug refused to provide its secret "
                "token; pairing was not completed and will not be "
                "retried silently (see docs/PAIRING.md)"
            )
        if self.plug_session.secret_token is None:
            raise PlugAuthenticationError(
                f"Govee {self.model}: plug token reply carried no token"
            )
        if self._on_plug_token is not None:
            # Persist for restart; callback stores it in the config
            # entry only (never diagnostics/logs).
            self._on_plug_token(
                secret_token_to_base64(self.plug_session.secret_token)
            )

    async def _plug_present_token(self) -> None:
        """Stages 2+3: present the held token (B2) and await its ack."""
        assert self.plug_session is not None
        if self.plug_session.secret_token is None:
            self._raise_plug_repair_issue(
                "no pairing credential is stored yet"
            )
            raise PlugAuthenticationError(
                f"Govee {self.model}: no secret token is held for this "
                "plug, so authentication cannot be presented"
            )
        self.plug_session.authenticated = None
        waiter: asyncio.Future[bool] = (
            asyncio.get_running_loop().create_future()
        )
        self._plug_auth_waiter = waiter
        try:
            await self._write(self.plug_session.check_secret_key_frame())
            accepted = await asyncio.wait_for(waiter, PLUG_AUTH_TIMEOUT)
        except TimeoutError:
            self.plug_session.authenticated = None
            raise PlugAuthenticationError(
                f"Govee {self.model}: timed out waiting for the plug to "
                "accept its secret token; session is not authenticated "
                "and no re-pairing was attempted"
            ) from None
        finally:
            if self._plug_auth_waiter is waiter:
                self._plug_auth_waiter = None
        if not accepted:
            self._raise_plug_repair_issue(
                "the plug rejected the stored pairing credential "
                "(it may have been rotated by pairing in the Govee app)"
            )
            raise PlugAuthenticationError(
                f"Govee {self.model}: plug rejected its secret token; "
                "the stored credential may have been rotated by pairing "
                "elsewhere -- re-pairing is a deliberate user action, "
                "not an automatic retry (see docs/PAIRING.md)"
            )

    def _invalidate_plug_authentication(self, *, fail_waiters: bool) -> None:
        """Reset per-connection auth proof; the credential is retained.

        The H5083 session key dies with the connection too: the
        next connection must redo the e7 handshake before B1/B2.
        """
        if self.plug_session is not None:
            self.plug_session.invalidate_authentication()
        if self._h5083_session is not None:
            self._h5083_session.invalidate()
        self._fan_plaintext_fallback = False
        handshake_waiter = self._h5083_handshake_waiter
        if handshake_waiter is not None and not handshake_waiter.done():
            if fail_waiters:
                handshake_waiter.set_exception(PlugAuthenticationError(
                    f"Govee {self.model}: Bluetooth disconnected "
                    "during encrypted-session handshake"
                ))
            self._h5083_handshake_waiter = None
        if fail_waiters:
            for waiter in (self._plug_token_waiter, self._plug_auth_waiter):
                if waiter is not None and not waiter.done():
                    waiter.set_exception(PlugAuthenticationError(
                        f"Govee {self.model}: Bluetooth disconnected "
                        "during plug authentication"
                    ))
            self._plug_token_waiter = None
            self._plug_auth_waiter = None
            switch_waiter = self._plug_switch_waiter
            if switch_waiter is not None and not switch_waiter.done():
                switch_waiter.set_exception(PlugSwitchError(
                    f"Govee {self.model}: Bluetooth disconnected "
                    "during switch write; outcome is uncertain"
                ))
            self._plug_switch_waiter = None

    def _disconnected_callback(self, client: BleakClient) -> None:
        """Unexpected disconnect: auth proof dies with the connection."""
        if self._client is not client:
            return  # stale client (orderly disconnect already handled)
        self._client = None
        self._invalidate_plug_authentication(fail_waiters=True)
        _LOGGER.debug("Appliance %s disconnected unexpectedly", self.address)

    async def _ensure_connected(self) -> None:
        if self._client is not None and self._client.is_connected:
            return
        # Every new connection starts unauthenticated, even if a
        # previous connection authenticated and the credential is held.
        self._invalidate_plug_authentication(fail_waiters=True)
        self._client = await async_establish_ble_connection(
            self.hass, self.address,
            disconnected_callback=self._disconnected_callback,
            # Known fans (H7101/H7111) advertise on base MAC+1; the
            # resolver may connect there while this coordinator's
            # address/identity stays the configured base address.
            model=self.model,
        )
        if self._client.services.get_characteristic(WRITE_UUID) is None:
            raise BleakError(f"Govee {self.model} has no APK control characteristic")
        if self._client.services.get_characteristic(READ_UUID) is not None:
            await self._client.start_notify(READ_UUID, self._notify)

    def _frame_for_log(self, frame: bytes) -> str:
        """Hex for debug logging, with credential frames redacted.

        B2 carries the raw token and a B1 reply carries it too; neither
        the raw bytes nor their hex/Base64 forms may reach the log.
        Any other frame that happens to contain the held token is
        redacted as well.
        """
        if len(frame) >= 2 and frame[1] in (
            CMD_READ_SECRET_KEY, CMD_CHECK_SECRET_KEY
        ) and frame[0] in (0x33, 0xAA):
            return (
                f"<redacted credential frame pro=0x{frame[0]:02x} "
                f"cmd=0x{frame[1]:02x} len={len(frame)}>"
            )
        token = self.plug_session.secret_token if self.plug_session else None
        if token is not None and token in frame:
            return f"<redacted frame containing credential len={len(frame)}>"
        return frame.hex()

    async def _write(self, frame: bytes) -> None:
        """Write one plaintext frame, wrapping for H5083 sessions.

        Only an established H5083 session wraps; handshake frames
        (no session key yet, or the static-key finish frame via
        ``_write_raw``) and every plaintext model go out as-is.
        The log line shows the plaintext frame (credential frames
        redacted by ``_frame_for_log``), never the wrapped bytes.
        """
        session = self._h5083_session
        if session is not None and session.session_key is not None:
            await self._write_raw(session.wrap(frame), log_frame=frame)
            return
        await self._write_raw(frame)

    async def _write_raw(
        self, frame: bytes, *, log_frame: bytes | None = None
    ) -> None:
        assert self._client is not None
        _LOGGER.debug("Appliance tx %s: %s", self.address,
                      self._frame_for_log(log_frame or frame))
        await self._client.write_gatt_char(WRITE_UUID, frame, response=False)

    def _notify(self, _sender: int, data: bytearray) -> None:
        frame = bytes(data)
        # Encrypted-session handling (H5083 plug, H7101/H7111 fan):
        # handshake reply arrives before a session key exists; hand
        # the raw frame to the waiter, which validates/unwraps it
        # under the static key.  Once established, unwrap inbound.
        # With no session key (plaintext fallback) frames pass
        # through untouched -- never try to decrypt plaintext.
        session = self._h5083_session
        if session is not None:
            handshake_waiter = self._h5083_handshake_waiter
            if handshake_waiter is not None and not handshake_waiter.done():
                plain = session.unwrap(frame)
                if plain is not None and plain[0] == 0xE7:
                    handshake_waiter.set_result(frame)
                return
            if session.session_key is not None:
                unwrapped = session.unwrap(frame)
                if unwrapped is None:
                    _LOGGER.debug(
                        "Appliance rx %s: undecryptable frame dropped",
                        self.address)
                    return
                frame = unwrapped
        if self.plug_session is not None:
            _LOGGER.debug("Appliance rx %s: %s", self.address,
                          self._frame_for_log(frame))
            # H5089 night-light wake/sleep replies (AA 29 / AA 28).
            if self.model == "H5089" and len(frame) == 20 \
                    and frame[0] == 0xAA and frame[1] in (0x28, 0x29):
                checksum = 0
                for byte in frame[:19]:
                    checksum ^= byte
                if checksum == frame[19]:
                    try:
                        parsed = (
                            parse_h5089_night_light_wake(frame[2:19])
                            if frame[1] == 0x29
                            else parse_h5089_night_light_sleep(frame[2:19]))
                    except ValueError:
                        parsed = None
                    if parsed is not None:
                        if frame[1] == 0x29:
                            self.plug_night_light_wake = parsed
                        else:
                            self.plug_night_light_sleep = parsed
                        waiter = self._plug_schedule_waiters.get(frame[1])
                        if waiter is not None and not waiter.done():
                            waiter.set_result(parsed)
                        self.async_set_updated_data(self._snapshot())
                        return
            if self.model in H5086_ELECTRIC_MODELS:
                # ee19 electric notification, encrypted or
                # plaintext firmware, incl. wire power factor.
                # Anything that is not a valid ee19 record falls
                # through to the normal plug frame parser.
                try:
                    reading = decode_h5086_notification(frame)
                except InvalidPowerPacket:
                    reading = None
                if reading is not None:
                    self.plug_session.electric = ElectricReading(
                        runtime_raw=reading.time_on_s,
                        runtime_minutes=reading.time_on_s // 60,
                        energy_kwh=reading.accum_wh / 1000.0,
                        voltage_v=reading.voltage_v,
                        current_a=reading.current_a,
                        power_w=reading.power_w,
                        power_factor_pct=reading.power_factor_pct,
                    )
                    self._plug_reply.set()
                    self.async_set_updated_data(self._snapshot())
                    return
            prior_token = self.plug_session.secret_token
            pending_switch = self.plug_session._pending_switch
            event = self.plug_session.apply_frame(frame)
            # Command-specific correlation: only the matching reply
            # resolves an auth waiter.  Heartbeats, switch/electric
            # replies and other notifications must not satisfy it.
            if event.kind == "secret_key":
                waiter = self._plug_token_waiter
                if waiter is not None and not waiter.done():
                    waiter.set_result(self.plug_session.secret_token)
                else:
                    # Unsolicited token (no acquisition in progress):
                    # adopting it would be a silent re-pair/rotation.
                    self.plug_session.secret_token = prior_token
            elif event.kind == "secret_key_refused":
                waiter = self._plug_token_waiter
                if waiter is not None and not waiter.done():
                    waiter.set_result(None)
            elif event.kind == "auth_result":
                waiter = self._plug_auth_waiter
                if waiter is not None and not waiter.done():
                    waiter.set_result(bool(event.write_success))
                else:
                    # Stale/unsolicited ack (e.g. from a previous
                    # connection): it proves nothing about this one.
                    self.plug_session.authenticated = None
            if event.kind in ("switch_write_result", "switch_state"):
                waiter = self._plug_switch_waiter
                if waiter is not None and not waiter.done():
                    if event.kind == "switch_write_result":
                        waiter.set_result(("ack", bool(event.write_success)))
                    else:
                        waiter.set_result(("state", event.switch_states))
            if self.plug_session.switch_states:
                self.is_on = self.plug_session.switch_states[0]
            if event.kind in ("switch_state", "electric",
                              "notify_electric", "switch_write_result"):
                self._plug_reply.set()
            if event.kind == "switch_state":
                # Readback/heartbeat frame: every outlet in it is a
                # genuine observation (S2 feeder).
                self._note_power_report(confirmed=True)
            elif (
                event.kind == "switch_write_result"
                and event.write_success
                and pending_switch is not None
            ):
                # Write ack proves only the pending outlet (or all
                # outlets for a mask-all write); other outlets in
                # switch_states are last-known cache and must not be
                # refreshed as fresh evidence.
                on, outlet = pending_switch
                outlets = capability_for(self.model).outlets or 1
                if outlet is None:
                    values = {
                        f"outlet_{index}": 1 if on else 0
                        for index in range(outlets)
                    }
                else:
                    values = {f"outlet_{outlet}": 1 if on else 0}
                if outlets == 1:
                    values["powerSwitch"] = 1 if on else 0
                self._note_power_report(confirmed=True, values=values)
            self.async_set_updated_data(self._snapshot())
            return
        _LOGGER.debug("Appliance rx %s: %s", self.address,
                      self._frame_for_log(frame))
        changed = False
        power = parse_h7172_power_reply(frame)
        if power is not None:
            self.is_on = power
            self._power_reply.set()
            self._note_power_report(confirmed=True)
            changed = True
        if self.model in ICE_MAKER_MODELS:
            status = parse_h7172_work_status(frame)
            if status is not None:
                self.work_status = status
                changed = True
        if self.model in KETTLE_TEMPERATURE_MODELS:
            temperature = parse_kettle_temperature_reply(frame)
            if temperature is not None:
                self.temperature_c = temperature
                self._temperature_reply.set()
                changed = True
        if self._apply_family_reply(frame):
            self._family_reply.set()
            self._note_family_report()
            changed = True
        if changed:
            self.async_set_updated_data(self._snapshot())

    def _apply_family_reply(self, frame: bytes) -> bool:
        """Fold one status reply into family state; True if recognised."""
        fam = self.family
        if fam is None or not self.features:
            return False
        # Bean replies on cmd 0x05 must be claimed before the mode
        # parser: H7161 custom body [1, sub, ...] would otherwise
        # read as mode=custom value=sub, and a kettle DIY reply
        # [2, group, ...] as mode=green_tea.
        if "h7161_custom" in self.features:
            for kind in ("fog", "lighting", "voice"):
                state = parse_h7161_custom_reply(frame, kind)
                if state is None:
                    continue
                # Sync echo form is only trusted for the kind we
                # just wrote; an AA read reply is self-describing.
                if frame[0] != 0xAA and \
                        self._pending_h7161_custom_kind != kind:
                    continue
                self.h7161_custom[kind] = state
                if self._pending_h7161_custom_kind == kind:
                    self._pending_h7161_custom_kind = None
                self.family_report_instances = (
                    f"custom_{kind}", f"custom_{kind}_minutes",
                    *(("custom_fog_level",) if kind == "fog" else ()),
                    *(("custom_voice_volume",) if kind == "voice" else ()),
                )
                return True
        if "kettle_diy" in self.features:
            diy = parse_kettle_diy_reply(frame)
            if diy is not None:
                self.kettle_diy[diy.group] = diy
                self.family_report_instances = tuple(
                    f"kettle_diy_{diy.group * 2 + offset + 1}_temperature"
                    for offset in (0, 1))
                return True
        # Mode / gear / ice-size share cmd 0x05 with family-specific bodies.
        if "ice_size" in self.features:
            ice = parse_ice_size_reply(frame)
            if ice is not None:
                self.ice_size = ice
                self.family_report_instances = ("ice_size",)
                return True
        elif fam.family in _GEAR_ONLY_FAMILIES:
            gear = parse_gear_reply(frame, self.model)
            if gear is not None:
                self.gear = gear
                self.family_report_instances = ("gear",)
                return True
        elif "gear" in self.features or "mode" in self.features:
            auto = parse_auto_humidity_reply(frame, self.model) \
                if "auto_humidity" in self.features else None
            if auto is not None:
                self.auto_humidity = auto
                self.pending_auto_humidity_pct = auto.target_pct
            mode = parse_mode_reply(frame, self.model)
            if mode is not None:
                if fam.family.startswith("kettle_"):
                    # Value byte is the target-temp high byte, not a level.
                    mode = ModeState(mode.mode, mode.mode_byte, 0, mode.raw_body)
                self.mode_state = mode
                if mode.mode == "gear":
                    self.gear = mode.value
                if mode.mode == "auto" and auto is None \
                        and self.model in ("H7141", "H7142", "H7160"):
                    # Selector-0 reply: value is pct | auto_close<<7.
                    self.auto_humidity = AutoHumidityState(
                        mode.value & 0x7F, bool(mode.value & 0x80))
                instances = ["mode"]
                if mode.mode == "gear":
                    instances.append("gear")
                if auto is not None or (
                    mode.mode == "auto" and self.auto_humidity is not None
                ):
                    instances.append("auto_humidity")
                self.family_report_instances = tuple(instances)
                return True
            if auto is not None:
                self.family_report_instances = ("auto_humidity",)
                return True
        if "constant_temp" in self.features or "constant_temp_read" in self.features:
            constant = parse_constant_temp_reply(frame)
            if constant is not None:
                self.constant_temp = constant
                self.family_report_instances = (
                    "target_temperature", "constant_temperature",
                )
                return True
        if "child_lock" in self.features:
            lock = parse_child_lock_reply(frame, self.model)
            if lock is not None:
                self.child_lock = lock
                self.family_report_instances = ("child_lock",)
                return True
        if "shake" in self.features:
            if fam.family == "fan_h7105":
                shake = parse_h7105_shake_reply(frame)
                if shake is not None:
                    self.shake_state = shake
                    self.shake_on = shake.is_switch
                    self.family_report_instances = (
                        "shake", "shake_speed", "shake_angle",
                    )
                    return True
            else:
                shake_on = parse_shake_reply(frame, self.model)
                if shake_on is not None:
                    self.shake_on = shake_on
                    self.family_report_instances = ("shake",)
                    return True
        if fam.family == "purifier_h7122":
            value = parse_air_quality_value_reply(frame)
            if value is not None:
                self.air_quality_value = value
                self.family_report_instances = ()
                return True
        if fam.family in _AIR_STATE_FAMILIES:
            air = parse_air_quality_reply(frame)
            if air is not None:
                self.air_quality = air
                self.family_report_instances = ()
                return True
        if "filter" in self.features:
            filt = parse_filter_reply(frame, self.model)
            if filt is not None:
                self.filter_state = filt
                self.family_report_instances = ()
                return True
        if "timer" in self.features:
            timer = parse_timer_group_reply(frame)
            if timer is not None:
                self.timer_group = timer
                self.family_report_instances = (
                    "timer", "timer_hour", "timer_minute",
                )
                return True
        if "keep_warm" in self.features:
            keep = parse_keep_warm_reply(frame)
            if keep is not None:
                self.keep_warm = keep
                self.pending_keep_warm_minutes = keep.set_minutes
                self.family_report_instances = (
                    "keep_warm", "keep_warm_minutes",
                )
                return True
        if "delay_start" in self.features:
            delay = parse_delay_start_reply(frame)
            if delay is not None:
                self.delay_start = delay
                self.pending_delay_minutes = delay.set_minutes
                self.family_report_instances = (
                    "delay_start", "delay_minutes",
                )
                return True
        if "swing_leaf" in self.features:
            swing = parse_swing_leaf_reply(frame)
            if swing is not None:
                self.swing_leaf = swing
                self.family_report_instances = (
                    "swing_leaf", "swing_speed", "swing_wind_area")
                return True
        if "rotate" in self.features:
            rotate = parse_rotate_reply(frame)
            if rotate is not None:
                self.rotate_on = rotate
                self.family_report_instances = ("rotate",)
                return True
        if "not_disturb" in self.features:
            disturb = parse_not_disturb_reply(frame)
            if disturb is not None:
                self.not_disturb = disturb
                self.family_report_instances = ("not_disturb",)
                return True
        if "water_level" in self.features:
            water = parse_water_level_reply(frame)
            if water is not None:
                self.water_level = water
                self.family_report_instances = ()
                return True
        if "dehumidifier_state" in self.features:
            device_state = parse_dehumidifier_state_reply(frame)
            if device_state is not None:
                self.dehumidifier_state = device_state
                self.family_report_instances = ()
                return True
            run_state = parse_dehumidifier_run_reply(frame)
            if run_state is not None:
                self.dehumidifier_run = run_state
                self.family_report_instances = ()
                return True
        if "gear_position" in self.features:
            position = parse_gear_position_reply(frame)
            if position is not None:
                self.gear_position = position
                self.family_report_instances = (
                    "gear_position_low", "gear_position_high")
                return True
        if "equipment_status" in self.features:
            equipment = parse_equipment_status_reply(frame)
            if equipment is not None:
                self.equipment_status = equipment
                self.family_report_instances = ()
                return True
        return False

    def snapshot(self) -> dict[str, Any]:
        return self._snapshot()

    def _snapshot(self) -> dict[str, Any]:
        electric = self.plug_session.electric if self.plug_session else None
        return {
            "is_on": self.is_on,
            "work_status": self.work_status,
            "temperature_c": self.temperature_c,
            "mode": self.mode_state.mode if self.mode_state else None,
            "mode_byte": self.mode_state.mode_byte if self.mode_state else None,
            "mode_value": self.mode_state.value if self.mode_state else None,
            "gear": self.gear,
            "auto_humidity_pct": (
                self.auto_humidity.target_pct if self.auto_humidity
                else self.pending_auto_humidity_pct),
            "auto_humidity_auto_close": (
                self.auto_humidity.auto_close if self.auto_humidity else None),
            "constant_temp_open": (
                self.constant_temp.is_open if self.constant_temp else None),
            "constant_temp_target": (
                self.constant_temp.target_temp_raw / 100
                if self.constant_temp else None),
            "constant_temp_fahrenheit": (
                self.constant_temp.target_is_fahrenheit
                if self.constant_temp else None),
            "child_lock": self.child_lock,
            "shake_on": self.shake_on,
            "air_quality_value": (
                self.air_quality.air_value if self.air_quality
                else self.air_quality_value),
            "air_quality_status": (
                self.air_quality.air_status if self.air_quality else None),
            "air_quality_percent": (
                self.air_quality.percent_value if self.air_quality else None),
            "filter_needs_replacement": (
                self.filter_state.needs_replacement if self.filter_state else None),
            "filter_values": (
                self.filter_state.values if self.filter_state else None),
            "timer_enable": self.timer_group.enable if self.timer_group else None,
            "timer_hour": self.timer_group.hour if self.timer_group else None,
            "timer_minute": (
                self.timer_group.minute if self.timer_group else None),
            "delay_start_on": (
                self.delay_start.is_on if self.delay_start else None),
            "delay_start_minutes": (
                self.delay_start.set_minutes if self.delay_start
                else self.pending_delay_minutes),
            "keep_warm_on": self.keep_warm.is_keep_warm if self.keep_warm else None,
            "keep_warm_minutes": (
                self.keep_warm.set_minutes if self.keep_warm
                else self.pending_keep_warm_minutes),
            "kettle_target_temp_c": self.kettle_target_temp_c,
            "ice_size": self.ice_size,
            "equipment_status": self.equipment_status,
            "h7161_custom": {
                kind: {
                    "on": state.on, "level": state.level,
                    "minutes": state.minutes,
                    "leave_seconds": state.leave_seconds,
                    "voice_code": state.voice_code,
                    "voice_volume": state.voice_volume,
                } for kind, state in self.h7161_custom.items()
            },
            "swing_leaf": (
                {"enable": self.swing_leaf.enable,
                 "speed": self.swing_leaf.speed,
                 "wind_area": self.swing_leaf.wind_area}
                if self.swing_leaf else None),
            "rotate_on": self.rotate_on,
            "not_disturb": (
                {"enable": self.not_disturb.enable,
                 "forever": self.not_disturb.forever,
                 "start": f"{self.not_disturb.start_hour:02d}:"
                          f"{self.not_disturb.start_min:02d}",
                 "end": f"{self.not_disturb.end_hour:02d}:"
                        f"{self.not_disturb.end_min:02d}"}
                if self.not_disturb else None),
            "water_level_raw": (
                self.water_level.water_vield_raw if self.water_level else None),
            "water_endurance_minutes": (
                self.water_level.endurance_minutes
                if self.water_level else None),
            "dehumidifier_state": (
                {"auto_stop_seconds":
                     self.dehumidifier_state.auto_stop_seconds,
                 "dry": self.dehumidifier_state.dry,
                 "dry_seconds": self.dehumidifier_state.dry_seconds,
                 "compressor_working":
                     self.dehumidifier_state.compressor_working,
                 "fan_working": self.dehumidifier_state.fan_working,
                 "water_pipe_connected":
                     self.dehumidifier_state.water_pipe_connected,
                 "drainage": self.dehumidifier_state.drainage}
                if self.dehumidifier_state else None),
            "dehumidifier_run": (
                {name: getattr(self.dehumidifier_run, name) for name in (
                    "clean", "defrost", "auto_mode_off", "water_full",
                    "high_temp_protect", "long_time_protect",
                    "low_temp_protect", "coil_error", "temp_sensor_error",
                    "pipe_error", "water_pump_error")}
                if self.dehumidifier_run else None),
            "gear_position": (
                {"low": self.gear_position.low,
                 "high": self.gear_position.high}
                if self.gear_position else None),
            "kettle_diy": {
                str(group): [
                    None if child is None else {
                        "temp_c": child.temp_c, "memory": child.memory,
                        "diy_id": child.diy_id,
                        "brew_open": child.brew_open}
                    for child in (state.first, state.second)]
                for group, state in self.kettle_diy.items()
            },
            "plug_switch_states": self.plug_session.switch_states if self.plug_session else None,
            "plug_night_light": self.plug_session.night_light if self.plug_session else None,
            "plug_night_light_colour": (
                self.plug_session.night_light_colour
                if self.plug_session else None),
            "plug_night_light_wake": self.plug_night_light_wake,
            "plug_night_light_sleep": self.plug_night_light_sleep,
            "fan_encrypted_session": bool(
                self._h5083_session is not None
                and self._h5083_session.session_key is not None),
            "fan_plaintext_fallback": self._fan_plaintext_fallback,
            "plug_child_lock": self.plug_session.child_lock if self.plug_session else None,
            "plug_indicator_not_disturb": (
                self.plug_session.indicator_not_disturb
                if self.plug_session else None),
            "plug_switch_outcome": self.plug_switch_outcome,
            "plug_power_w": electric.power_w if electric else None,
            "plug_voltage_v": electric.voltage_v if electric else None,
            "plug_current_a": electric.current_a if electric else None,
            "plug_energy_kwh": electric.energy_kwh if electric else None,
            "plug_power_factor_pct": (
                electric.power_factor_pct if electric else None),
            "plug_advertised_switch_states": self.advertised_switch_states,
            # Report freshness evidence for the projection feeder
            # (S2/S3); generations only move on decoded reports.
            "power_report_generation": self.power_report_generation,
            "power_report_received_at": self.power_report_received_at,
            "power_report_causal_generation": (
                self.power_report_causal_generation
            ),
            "power_report_confirmed": self.power_report_confirmed,
            "power_report_values": dict(self.power_report_values),
            "power_unknown_generation": self.power_unknown_generation,
            "power_unknown_received_at": self.power_unknown_received_at,
            "power_unknown_outlet": self.power_unknown_outlet,
            "family_report_generation": self.family_report_generation,
            "family_report_received_at": self.family_report_received_at,
            "family_report_causal_generation": (
                self.family_report_causal_generation
            ),
            "family_report_instances": self.family_report_instances,
        }

    # -- passive advertisement state ------------------------------------

    def apply_advertisement_state(
        self, manufacturer_data: Any
    ) -> bool:
        """Fold one advertisement's plug on/off state into state.

        Only H5080/H5082/H5083/H5086 have an evidenced layout.
        The advertised tuple is always recorded for
        snapshot/diagnostics.  It seeds ``switch_states``/``is_on``
        only while disconnected and only for single-outlet models:
        a connected readback is more authoritative than an
        advertisement, and H5082's advertised (left, right) order
        is the reverse of the mask bitfield, so folding it into
        outlet state would invent the outlet mapping.
        """
        if self.model not in PLUG_ADVERTISEMENT_STATE_MODELS:
            return False
        if not isinstance(manufacturer_data, Mapping):
            return False
        states = plug_advertisement_state_from_manufacturer_data(
            self.model, manufacturer_data)
        if states is None:
            return False
        self.advertised_switch_states = states
        connected = self._client is not None and self._client.is_connected
        if (
            not connected
            and self.plug_session is not None
            and len(states) == 1
        ):
            self.plug_session.switch_states = states
            self.is_on = states[0]
            # A received advertisement is a genuine (unconfirmed)
            # observation of the single outlet; feed it with its
            # own generation so it can reconcile a stuck cloud
            # expectation while disconnected (S2).  Multi-outlet
            # advertisements are never fed: their tuple order does
            # not map to outlet identity.
            self._note_power_report(
                confirmed=False, use_pending_token=False
            )
        self.async_set_updated_data(self._snapshot())
        return True

    def _async_on_advertisement(self, service_info: Any, _change: Any) -> None:
        self.apply_advertisement_state(
            getattr(service_info, "manufacturer_data", None))

    async def _async_setup(self) -> None:
        """Register passive advertisement tracking for plugs.

        HA calls this before the first refresh.  Only models with
        an evidenced advertisement state layout register; other
        appliances keep their existing poll-only behaviour.
        """
        if self.model not in PLUG_ADVERTISEMENT_STATE_MODELS:
            return
        try:
            from homeassistant.components import bluetooth
        except Exception:  # noqa: BLE001 - offline/stubbed HA
            return
        info = bluetooth.async_last_service_info(
            self.hass, self.address, connectable=True)
        if info is not None:
            self.apply_advertisement_state(
                getattr(info, "manufacturer_data", None))
        self._advertisement_unsubscribe = bluetooth.async_register_callback(
            self.hass,
            self._async_on_advertisement,
            bluetooth.BluetoothCallbackMatcher(
                address=self.address, connectable=True),
            bluetooth.BluetoothScanningMode.PASSIVE,
        )
        if self.config_entry is not None:
            self.config_entry.async_on_unload(
                self._advertisement_unsubscribe)

    def _reset_disconnect_timer(self) -> None:
        if self._cancel_disconnect is not None:
            self._cancel_disconnect()
        self._disconnect_generation += 1
        generation = self._disconnect_generation

        @callback
        def _on_timeout(_now) -> None:
            self.hass.async_create_task(self._async_disconnect_if_idle(generation))

        self._cancel_disconnect = async_call_later(self.hass, APPLIANCE_DISCONNECT_DELAY, _on_timeout)

    async def _async_disconnect_if_idle(self, generation: int) -> None:
        async with self._lock:
            if generation != self._disconnect_generation:
                return
            await self._disconnect_locked()

    async def _disconnect_locked(self) -> None:
        if self._cancel_disconnect is not None:
            self._cancel_disconnect()
            self._cancel_disconnect = None
        client = self._client
        self._client = None
        # Orderly disconnect invalidates authentication exactly like an
        # unexpected one; the next connection must present the token
        # and await a fresh B2 ack.  (The credential itself is kept.)
        self._invalidate_plug_authentication(fail_waiters=True)
        if client is not None and client.is_connected:
            try:
                await client.disconnect()
            except BleakError:
                _LOGGER.debug("Error disconnecting local appliance %s", self.address)

    async def async_shutdown(self) -> None:
        await super().async_shutdown()
        async with self._lock:
            await self._disconnect_locked()
        if self.plug_session is not None:
            self._clear_plug_repair_issue()
