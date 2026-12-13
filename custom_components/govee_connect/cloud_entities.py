"""Cloud-lane entities, created from reported capabilities only."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.light import ATTR_BRIGHTNESS, ATTR_COLOR_TEMP_KELVIN, ATTR_EFFECT, ATTR_RGB_COLOR, ColorMode, LightEntity, LightEntityFeature
from homeassistant.components.number import NumberEntity
from homeassistant.components.select import SelectEntity
from homeassistant.components.sensor import SensorEntity
from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .cloud_api import (
    Capability,
    CloudDevice,
    CloudApiError,
    CloudDevice,
    brightness_ha_to_pct,
    brightness_pct_to_ha,
    cloud_only_route_note,
    entity_specs,
    rgb_int_to_tuple,
    rgb_tuple_to_int,
    state_scalar,
)
from .cloud_coordinator import GoveeCloudCoordinator
from .matter_delegation import matter_local_route_note
from .routing import (
    CommandKind,
    ConnectionPreference,
    Operation,
    Route,
    RouteCommandError,
    RoutedCommand,
)
from .unified_routing import (
    LIGHT_MODE_INSTANCE,
    active_color_domain,
    active_light_mode,
    cloud_adapter,
)

_LOGGER = logging.getLogger(__name__)


class _CloudEntity(CoordinatorEntity[GoveeCloudCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: GoveeCloudCoordinator, device: CloudDevice, instance: str, name: str | None) -> None:
        super().__init__(coordinator)
        self._device_id = device.device
        self._instance = instance
        self._attr_name = name
        self._attr_unique_id = f"cloud_{device.device}_{instance}"
        self._attr_device_info = coordinator.device_info(device)

    async def async_set_h6022_matrix_scene(self, **kwargs: Any) -> None:
        raise ServiceValidationError(
            "H6022 matrix scenes are evidenced over LAN only; "
            "this cloud light cannot send them, nothing was sent")

    async def async_set_h6022_matrix_scene_multi(self, **kwargs: Any) -> None:
        raise ServiceValidationError(
            "H6022 matrix scenes are evidenced over LAN only; "
            "this cloud light cannot send them, nothing was sent")

    @property
    def device(self) -> CloudDevice | None:
        return self.coordinator.devices.get(self._device_id)

    @property
    def available(self) -> bool:
        device = self.device
        return (
            super().available
            and device is not None
            and device.online is not False
            and self._live_capability() is not None
            # Local only: a cloud-only device has no local control
            # path and is not cloud-polled after startup discovery,
            # so it is honestly unavailable, never cloud-controlled.
            and self.coordinator.preference_for(device)
            is not ConnectionPreference.LOCAL_ONLY
        )

    def _live_capability(self) -> Capability | None:
        """The capability as currently reported, reconciled (M4).

        Specs are frozen at creation; rediscovery may change or drop
        a capability.  A dropped/duplicated instance makes the entity
        unavailable and its control refuse, instead of writing a
        stale grammar.  The light's instance is its on/off
        instance (powerSwitch, or nightlightToggle for a socket
        night light).
        """
        device = self.device
        if device is None:
            return None
        matches = [c for c in device.capabilities if c.instance == self._instance]
        return matches[0] if len(matches) == 1 else None

    def _require_live(self) -> Capability:
        cap = self._live_capability()
        if cap is None:
            raise HomeAssistantError(
                f"Cloud device no longer reports {self._instance}"
            )
        return cap

    @property
    def _value(self) -> Any:
        device = self.device
        return device.state.get(self._instance) if device else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        device = self.device
        if device is None:
            return None
        router = self.coordinator.router_for(device)
        attrs: dict[str, Any] = {
            "govee_connection_preference": router.preference.value,
            "govee_active_route": (
                router.last_decision.route.value if router.last_decision else "cloud"
            ),
            "govee_merged_verified_device": router.merged,
        }
        # Honest route labelling for evidenced cloud-only SKUs
        # (H5081 AWS-only plug, H601F Matter-local/cloud-zones):
        # never presented as a local route.
        note = cloud_only_route_note(device.sku)
        if note is not None:
            attrs["govee_cloud_only_route"] = note
        # Matter-only local models (H601F): local control is
        # delegated to HA's Matter integration; label it on the
        # cloud entities so cloud zones are never read as local.
        matter_note = matter_local_route_note(device.sku)
        if matter_note is not None:
            attrs["govee_matter_local_route"] = matter_note
        return attrs

    async def _control(self, capability: Capability, value: Any) -> None:
        device = self.device
        if device is None:
            raise HomeAssistantError("Cloud device is no longer available")
        live = [c for c in device.capabilities if c.instance == capability.instance]
        if len(live) != 1:
            raise HomeAssistantError(
                f"Cloud device no longer reports a single {capability.instance} capability"
            )
        capability = live[0]
        # Route through the per-device router even for cloud-only
        # devices: preference enforcement, outcome classification and
        # live diagnostics are the same code path as merged devices.
        # Merged devices have no cloud entities (one entity set), so
        # this path only serves cloud-only/labelled-fallback devices.
        kind = CommandKind.ABSOLUTE
        instance = capability.instance.lower()
        if "timer" in instance or "delay" in instance:
            kind = CommandKind.TIMER
        elif "temperature" in instance and value not in (0, False):
            kind = CommandKind.HEATING
        elif (
            capability.instance == "powerSwitch"
            and value in (1, True)
            and not device.is_light
        ):
            kind = CommandKind.APPLIANCE_START
        command = RoutedCommand(
            operation=Operation(f"cloud_{capability.instance}", kind),
            instance=capability.instance,
            value=value,
            confirmed_state={capability.instance: value},
        )
        router = self.coordinator.router_for(device)
        try:
            await router.async_execute(
                command, {Route.CLOUD: cloud_adapter(self.coordinator, device)}
            )
        except RouteCommandError as err:
            raise HomeAssistantError(str(err)) from err
        except CloudApiError as err:
            raise HomeAssistantError(str(err)) from err


class GoveeCloudLight(_CloudEntity, LightEntity):
    """Cloud light with complete-command preflight (U1) and explicit
    active colour-domain intent (U2).

    Turn-on policy, all decided before any write:

    * The complete intended command is built and every write is
      validated against the live reported capability grammar (the
      same validator the cloud adapter uses) before the first
      write.  A missing/duplicated capability, unknown scene,
      invalid brightness/colour/kelvin, or an attribute this lane
      cannot honour (transition, flash, hs/xy colour, ...) rejects
      the whole request with zero writes -- never a partial success
      that silently discards a requested attribute.
    * Scene + brightness applies both, in power -> scene ->
      brightness order: brightness is an independent absolute level
      capability, and sending it after the scene means a level the
      scene carries internally cannot override the requested level.
    * Effect + RGB/colour-temperature is rejected preflight.  A
      scene is a mode; a static colour write after it would exit
      the scene and one before it would be overwritten by it, so
      either order silently defeats one requested attribute and no
      cloud grammar evidences a combined scene+static-colour
      command.  RGB + colour-temperature together is likewise
      rejected rather than dropping one.
    * Brightness 0 is off (the integration-wide T4 mapper policy):
      a single power-off write, colour/effect payload dropped.
    * Only a known-on light may skip the power write; off/unknown
      state sends power first.  A known-on light with nothing else
      requested still sends power rather than faking success.
    * Writes are sequential cloud requests, not atomic: if a later
      write fails after earlier ones were accepted, the error says
      exactly what was accepted/sent and what failed -- HTTP
      acceptance is not device confirmation, so it never claims
      an earlier step was applied.
    """

    def __init__(self, coordinator: GoveeCloudCoordinator, device: CloudDevice,
                 spec=None) -> None:
        # spec.instance is the on/off instance: powerSwitch for a
        # genuine light, nightlightToggle for a socket night light.
        self._power_instance = spec.instance if spec is not None else "powerSwitch"
        super().__init__(coordinator, device, self._power_instance,
                         spec.name if spec is not None else None)
        modes: set[ColorMode] = set()
        if device.capability("colorRgb"):
            modes.add(ColorMode.RGB)
        if device.capability("colorTemperatureK"):
            modes.add(ColorMode.COLOR_TEMP)
        if not modes and device.capability("brightness"):
            modes.add(ColorMode.BRIGHTNESS)
        self._attr_supported_color_modes = modes or {ColorMode.ONOFF}
        ct = device.capability("colorTemperatureK")
        if ct and ct.range:
            self._attr_min_color_temp_kelvin = int(ct.range[0])
            self._attr_max_color_temp_kelvin = int(ct.range[1])
        scene = device.capability("lightScene") or device.capability("workMode")
        if scene and scene.option_names:
            self._attr_supported_features = LightEntityFeature.EFFECT
            self._attr_effect_list = scene.option_names
            self._scene_capability = scene
        else:
            self._scene_capability = None

    # -- live capability helpers -------------------------------------
    @staticmethod
    def _unique_capability(
        device: CloudDevice, instance: str
    ) -> Capability | None:
        """The live capability for ``instance``, or None if the
        device does not report exactly one (missing or duplicated
        instances are ambiguous and must refuse, M4)."""
        matches = [c for c in device.capabilities if c.instance == instance]
        return matches[0] if len(matches) == 1 else None

    def _live_scene_capability(self, device: CloudDevice) -> Capability | None:
        if self._scene_capability is None:
            return None
        return self._unique_capability(device, self._scene_capability.instance)

    # -- state ---------------------------------------------------------
    @property
    def is_on(self) -> bool | None:
        value = self._value
        return bool(value) if isinstance(value, (int, bool)) else None

    @property
    def brightness(self) -> int | None:
        device = self.device
        return brightness_pct_to_ha(device.state.get("brightness")) if device else None

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        """Last known RGB value, retained even in colour-temp mode.

        Black (0, 0, 0) is a real colour: presence is decided by
        ``is not None`` and the active domain, never tuple truthiness.
        """
        device = self.device
        if device is None:
            return None
        value = device.state.get("colorRgb")
        if type(value) is not int or not 0 <= value <= 0xFFFFFF:
            return None
        return rgb_int_to_tuple(value)

    @property
    def color_temp_kelvin(self) -> int | None:
        """Last known kelvin value, retained even in RGB mode."""
        device = self.device
        value = device.state.get("colorTemperatureK") if device else None
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        if int(value) != value or int(value) <= 0:
            return None
        return int(value)

    def _colour_domain(self) -> tuple[str | None, Any, str]:
        """(domain, provenance observation, basis) for U2."""
        device = self.device
        if device is None:
            return None, None, "unknown"
        router = self.coordinator.router_for(device)
        return active_color_domain(router.state)

    def _light_mode(self) -> tuple[str | None, Any, str]:
        """(mode, provenance observation, basis) for V1."""
        device = self.device
        if device is None:
            return None, None, "unknown"
        router = self.coordinator.router_for(device)
        return active_light_mode(router.state)

    def _historical_scene(self) -> str | None:
        """Last known scene name, whether or not it is active."""
        device = self.device
        if device is None:
            return None
        scene = self._live_scene_capability(device)
        if scene is None:
            return None
        return scene.option_name_for_value(
            state_scalar(device.state.get(scene.instance))
        )

    @property
    def color_mode(self) -> ColorMode | None:
        """Active colour domain, not whichever field is retained.

        Explicit domain intent (command expectation, unconfirmed
        until a report reconciles it, or report change evidence)
        wins; freshness of the rgb/kelvin observations is the
        fallback, with an exact tie resolving to colour temperature
        exactly as the retained merged light does.  State known only
        as retained values with no provenance (e.g. before the first
        poll notes it) uses the same tie-break when both are
        present, so cloud-only and merged entities agree.
        """
        supported = self._attr_supported_color_modes
        values = {
            "rgb": self.rgb_color,
            "color_temp": self.color_temp_kelvin,
        }
        modes = {"rgb": ColorMode.RGB, "color_temp": ColorMode.COLOR_TEMP}
        domain, _obs, _basis = self._colour_domain()
        candidates = [domain, "color_temp", "rgb"] if domain else [
            "color_temp", "rgb"
        ]
        seen: set[str] = set()
        for candidate in candidates:
            if candidate is None or candidate in seen:
                continue
            seen.add(candidate)
            if modes[candidate] in supported and values[candidate] is not None:
                return modes[candidate]
        for mode in (
            ColorMode.BRIGHTNESS,
            ColorMode.ONOFF,
            ColorMode.RGB,
            ColorMode.COLOR_TEMP,
        ):
            if mode in supported:
                return mode
        return ColorMode.ONOFF

    @property
    def assumed_state(self) -> bool:
        """True while any shown target is an unconfirmed expectation.

        W2: the synthetic colour-domain target only counts while
        static colour is (or may be) the active mode.  Scene mode
        retires that expectation when it is noted, and this scope
        is the second line of defence: an inactive, superseded
        domain target must never keep the entity assumed after
        the scene itself has reconciled.
        """
        device = self.device
        if device is None:
            return False
        router = self.coordinator.router_for(device)
        instances = [self._power_instance, "brightness", "colorRgb",
                     "colorTemperatureK", LIGHT_MODE_INSTANCE]
        if self._light_mode()[0] != "scene":
            instances.append("colorDomain")
        if self._scene_capability is not None:
            instances.append(self._scene_capability.instance)
        return any(
            (obs := router.state.get(instance)) is not None and obs.expectation
            for instance in instances
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        attrs = super().extra_state_attributes
        if attrs is None:
            return None
        domain, obs, basis = self._colour_domain()
        if obs is not None and obs.expectation:
            provenance = "command_expectation_unconfirmed"
        elif basis == "intent":
            provenance = "report"
        elif basis == "freshness":
            provenance = "freshness"
        else:
            provenance = "unknown"
        mode, mode_obs, mode_basis = self._light_mode()
        if mode_obs is not None and mode_obs.expectation:
            mode_provenance = "command_expectation_unconfirmed"
        elif mode_basis == "intent":
            mode_provenance = "report"
        elif mode_basis == "freshness":
            mode_provenance = "freshness"
        else:
            mode_provenance = "unknown"
        attrs.update(
            {
                "govee_color_domain": domain,
                "govee_color_domain_provenance": provenance,
                "govee_color_domain_confirmed": bool(
                    obs is not None and obs.confirmed
                ),
                # V1: active scene/static mode is explicit
                # provenance, separate from the historical scene.
                "govee_light_mode": mode,
                "govee_light_mode_provenance": mode_provenance,
                "govee_light_mode_confirmed": bool(
                    mode_obs is not None and mode_obs.confirmed
                ),
                "govee_last_scene": self._historical_scene(),
            }
        )
        return attrs

    @property
    def effect(self) -> str | None:
        """Active scene name, or None (V1).

        The retained ``lightScene`` value is historical: after an
        accepted static RGB/CT command the scene is no longer
        active even though its value is kept (no undocumented
        scene-off value is sent), and with no mode evidence at
        all the honest presentation is unknown (None), not the
        historical scene confidently advertised as active.  The
        historical name stays available as ``govee_last_scene``.
        Brightness-only writes do not move the mode, so a scene
        stays active through them.
        """
        mode, _obs, _basis = self._light_mode()
        if mode != "scene":
            return None
        return self._historical_scene()

    # -- control -------------------------------------------------------
    async def async_turn_on(self, **kwargs: Any) -> None:
        device = self.device
        if device is None:
            raise HomeAssistantError("Cloud device is no longer available")
        known = {
            ATTR_BRIGHTNESS,
            ATTR_RGB_COLOR,
            ATTR_COLOR_TEMP_KELVIN,
            ATTR_EFFECT,
        }
        unknown = sorted(set(kwargs) - known)
        if unknown:
            raise HomeAssistantError(
                "Cloud light cannot honour "
                + ", ".join(unknown)
                + "; nothing was sent"
            )
        brightness_pct: int | None = None
        if ATTR_BRIGHTNESS in kwargs:
            raw_brightness = kwargs[ATTR_BRIGHTNESS]
            if type(raw_brightness) is not int or not (
                0 <= raw_brightness <= 255
            ):
                raise HomeAssistantError(
                    f"Invalid brightness {raw_brightness!r}; nothing was sent"
                )
            if raw_brightness == 0:
                # Brightness 0 is off, never power-on at a level
                # (T4); colour/effect payload is dropped with it,
                # exactly as the routed-command mapper does.
                await self.async_turn_off()
                return
            brightness_pct = brightness_ha_to_pct(raw_brightness)
        has_effect = ATTR_EFFECT in kwargs
        has_rgb = ATTR_RGB_COLOR in kwargs
        has_kelvin = ATTR_COLOR_TEMP_KELVIN in kwargs
        if has_effect and (has_rgb or has_kelvin):
            raise HomeAssistantError(
                "Effect and RGB colour/colour temperature cannot both "
                "be set on a cloud light; nothing was sent"
            )
        if has_rgb and has_kelvin:
            raise HomeAssistantError(
                "RGB colour and colour temperature cannot both be set; "
                "nothing was sent"
            )

        # Build the complete intended command (U1).  Order: power,
        # scene, colour, brightness -- scene+brightness therefore
        # sends power -> scene -> brightness.
        writes: list[tuple[Capability, Any]] = []

        def require(instance: str) -> Capability:
            cap = self._unique_capability(device, instance)
            if cap is None:
                raise HomeAssistantError(
                    f"Cloud light does not report a single {instance} "
                    "capability; nothing was sent"
                )
            return cap

        if self.is_on is not True:
            writes.append((require(self._power_instance), 1))
        if has_effect:
            scene = self._live_scene_capability(device)
            if scene is None:
                raise HomeAssistantError(
                    "Cloud light does not report a single scene "
                    "capability; nothing was sent"
                )
            effect = kwargs[ATTR_EFFECT]
            if not isinstance(effect, str) or scene.option_names.count(
                effect
            ) != 1:
                raise HomeAssistantError(
                    f"Unknown effect {effect!r} for this cloud light; "
                    "nothing was sent"
                )
            writes.append((scene, scene.option_value(effect)))
        if has_rgb:
            rgb = kwargs[ATTR_RGB_COLOR]
            if (
                not isinstance(rgb, (list, tuple))
                or len(rgb) != 3
                or any(
                    type(channel) is not int or not 0 <= channel <= 255
                    for channel in rgb
                )
            ):
                raise HomeAssistantError(
                    f"Invalid RGB colour {rgb!r}; nothing was sent"
                )
            writes.append(
                (require("colorRgb"), rgb_tuple_to_int(tuple(rgb)))
            )
        if has_kelvin:
            kelvin = kwargs[ATTR_COLOR_TEMP_KELVIN]
            if type(kelvin) is not int or kelvin <= 0:
                raise HomeAssistantError(
                    f"Invalid colour temperature {kelvin!r}; "
                    "nothing was sent"
                )
            writes.append((require("colorTemperatureK"), kelvin))
        if brightness_pct is not None:
            writes.append((require("brightness"), brightness_pct))
        if not writes:
            # Known-on, nothing else requested: still send the
            # on/off instance rather than fake success.
            writes.append((require(self._power_instance), 1))

        # Validate every write against the live capability grammar
        # before the first write, with the adapter's own validator,
        # so a value the cloud lane would reject (out of reported
        # range/step/options) cannot surface after earlier writes.
        validated: list[tuple[Capability, Any]] = []
        for cap, value in writes:
            ok, write_value = self.coordinator._capability_write_value(
                cap, value
            )
            if not ok:
                raise HomeAssistantError(
                    f"Cloud light cannot honour {cap.instance}={value!r} "
                    "within its reported capability; nothing was sent"
                )
            validated.append((cap, write_value))

        accepted: list[str] = []
        for cap, value in validated:
            try:
                await self._control(cap, value)
            except HomeAssistantError as err:
                if accepted:
                    # HTTP acceptance proves the earlier writes were
                    # accepted/sent, not that the device applied
                    # them (SENT_UNCONFIRMED provenance).
                    raise HomeAssistantError(
                        "Partially accepted: "
                        + ", ".join(accepted)
                        + f" accepted/sent, then {cap.instance} failed "
                        f"({err}); remaining writes were not attempted"
                    ) from err
                raise
            accepted.append(cap.instance)

    async def async_turn_off(self, **kwargs: Any) -> None:
        device = self.device
        if device is None:
            raise HomeAssistantError("Cloud device is no longer available")
        unsupported = sorted(
            key for key, value in kwargs.items() if value not in (None, 0, False)
        )
        if unsupported:
            raise HomeAssistantError(
                "Cloud light cannot honour "
                + ", ".join(unsupported)
                + " when turning off; nothing was sent"
            )
        cap = self._unique_capability(device, self._power_instance)
        if cap is None:
            # Never fake success (H8).
            raise HomeAssistantError(
                f"Cloud light does not report a single "
                f"{self._power_instance} capability; nothing was sent"
            )
        ok, write_value = self.coordinator._capability_write_value(cap, 0)
        if not ok:
            raise HomeAssistantError(
                f"Cloud light cannot honour {self._power_instance}=0 "
                "within its reported capability; nothing was sent"
            )
        await self._control(cap, write_value)


class GoveeCloudZoneLight(_CloudEntity, LightEntity):
    """One evidenced segmented zone (H601F main/background).

    Driven through the official segmentedBrightness /
    segmentedColorRgb capabilities (homebridge-govee #1223): zone
    off is a segment brightness of zero, on restores the last
    brightness (default 100).  The Developer API returns no
    segmented state readback, so zone state is optimistic -- what
    this entity last sent, never presented as observed.
    """

    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        self._segments = list(spec.segments or ())
        self._attr_supported_color_modes = {ColorMode.RGB}
        self._optimistic_on: bool | None = None
        self._optimistic_brightness_pct: int | None = None
        self._optimistic_rgb: tuple[int, int, int] | None = None

    def _live_capability(self) -> Capability | None:
        # The zone's instance name is not a reported capability; its
        # live grammar is segmentedBrightness (+ segmentedColorRgb).
        device = self.device
        if device is None:
            return None
        matches = [c for c in device.capabilities
                   if c.instance == "segmentedBrightness"]
        return matches[0] if len(matches) == 1 else None

    def _require_segmented(self, instance: str) -> Capability:
        device = self.device
        matches = [c for c in (device.capabilities if device else [])
                   if c.instance == instance]
        if len(matches) != 1:
            raise HomeAssistantError(
                f"Cloud device no longer reports a single {instance} capability"
            )
        return matches[0]

    @property
    def is_on(self) -> bool | None:
        return self._optimistic_on

    @property
    def brightness(self) -> int | None:
        if self._optimistic_brightness_pct is None:
            return None
        return brightness_pct_to_ha(self._optimistic_brightness_pct)

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        return self._optimistic_rgb

    @property
    def color_mode(self) -> ColorMode:
        return ColorMode.RGB

    async def async_turn_on(self, **kwargs: Any) -> None:
        # Preflight both capabilities before any write.
        bright_cap = self._require_segmented("segmentedBrightness")
        rgb = kwargs.get(ATTR_RGB_COLOR)
        color_cap = (
            self._require_segmented("segmentedColorRgb") if rgb is not None else None
        )
        if ATTR_BRIGHTNESS in kwargs:
            pct = brightness_ha_to_pct(int(kwargs[ATTR_BRIGHTNESS]))
        else:
            pct = self._optimistic_brightness_pct or 100
        if color_cap is not None:
            await self._control(color_cap, {
                "segment": list(self._segments),
                "rgb": rgb_tuple_to_int(tuple(rgb)),
            })
            self._optimistic_rgb = tuple(rgb)
        await self._control(bright_cap, {
            "segment": list(self._segments), "brightness": pct,
        })
        self._optimistic_on = pct > 0
        self._optimistic_brightness_pct = pct

    async def async_turn_off(self, **kwargs: Any) -> None:
        cap = self._require_segmented("segmentedBrightness")
        await self._control(cap, {
            "segment": list(self._segments), "brightness": 0,
        })
        self._optimistic_on = False

class GoveeCloudSwitch(_CloudEntity, SwitchEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        self._capability = spec.capability

    @property
    def is_on(self) -> bool | None:
        value = self._value
        return bool(value) if isinstance(value, (int, bool)) else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._control(self._require_live(), 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._control(self._require_live(), 0)


class GoveeCloudNumber(_CloudEntity, NumberEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        self._capability = spec.capability
        minimum, maximum, step = spec.capability.range
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_step = step

    @property
    def native_value(self) -> float | None:
        value = state_scalar(self._value)
        return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None

    async def async_set_native_value(self, value: float) -> None:
        await self._control(self._require_live(), int(value) if float(value).is_integer() else value)


class GoveeCloudSelect(_CloudEntity, SelectEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        self._capability = spec.capability
        self._attr_options = spec.capability.option_names

    @property
    def options(self) -> list[str]:
        cap = self._live_capability()
        return cap.option_names if cap is not None else []

    @property
    def current_option(self) -> str | None:
        cap = self._live_capability() or self._capability
        return cap.option_name_for_value(state_scalar(self._value))

    async def async_select_option(self, option: str) -> None:
        cap = self._require_live()
        await self._control(cap, cap.option_value(option))


class GoveeCloudSensor(_CloudEntity, SensorEntity):
    def __init__(self, coordinator, device, spec) -> None:
        super().__init__(coordinator, device, spec.instance, spec.name)
        if "humidity" in spec.instance.lower() or "battery" in spec.instance.lower():
            self._attr_native_unit_of_measurement = "%"

    @property
    def native_value(self) -> Any:
        value = state_scalar(self._value)
        return value if isinstance(value, (int, float, str)) and not isinstance(value, bool) else None


_PLATFORM_CLASSES = {
    "light": lambda coord, dev, spec: (
        GoveeCloudZoneLight(coord, dev, spec)
        if spec.segments is not None
        else GoveeCloudLight(coord, dev, spec)
    ),
    "switch": GoveeCloudSwitch,
    "number": GoveeCloudNumber,
    "select": GoveeCloudSelect,
    "sensor": GoveeCloudSensor,
}


def async_setup_cloud_platform(
    platform: str,
    hass: HomeAssistant,
    entry: Any,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: GoveeCloudCoordinator = entry.runtime_data
    added_keys: set[tuple[str, str]] = set()

    def _entities_for(devices: list[CloudDevice]) -> list[Any]:
        entities = []
        for device in devices:
            for spec in entity_specs(device):
                if spec.platform != platform:
                    continue
                key = (device.device, spec.instance)
                if key in added_keys:
                    continue
                added_keys.add(key)
                entities.append(_PLATFORM_CLASSES[spec.platform](coordinator, device, spec))
        return entities

    async_add_entities(_entities_for(list(coordinator.devices.values())))
    # Devices appearing later (new account device, local entry removed,
    # fallback enabled) get entities without a reload. Devices that yield
    # to a local entry stay registered but become unavailable, because
    # _CloudEntity.available checks coordinator.devices.
    def _on_new_devices(devices: list[CloudDevice]) -> None:
        async_add_entities(_entities_for(devices))

    coordinator.register_new_device_callback(_on_new_devices)
    # Lifecycle (M7): platform reload must not stack callbacks on the
    # coordinator; unregister exactly this platform's callback.
    unregister = getattr(coordinator, "unregister_new_device_callback", None)
    if unregister is not None and hasattr(entry, "async_on_unload"):
        entry.async_on_unload(lambda: unregister(_on_new_devices))
