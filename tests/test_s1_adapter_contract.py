"""S1 adapter-contract regression tests (v0.5.1 follow-up review).

The generic LAN/Bluetooth whole-light adapters must reject every
command they do not implement -- sub-light and other instance
controls, unknown instances/operations, unsupported effects and
payload fields their executors would ignore -- before any write,
so only the adapter that really implements an instance control
sends it and no expectation is recorded for an ignored operation.

Real production code under test: ``light`` (RoutedLANLight /
GoveeBLELight supports predicates and routed executors, registered
exactly as ``async_added_to_hass`` registers them), ``switch``
(H60B0 sub-light entity and its caller adapter), 
``appliance_control_entities`` (number/select entities and their
registered adapters), ``cloud_coordinator`` (cloud adapter) and
``routing``/``unified_routing`` (router, registry, dispatch).
Home Assistant and the catalogue/effect machinery ``light.py``
imports are stubbed; transports are recording fakes at the hub /
coordinator / cloud-session boundary.  No hand-written ``supports``
callback stands in for a production adapter.  No hardware claim.

Run: python3 -m unittest tests.test_s1_adapter_contract -v
"""

from __future__ import annotations

import ast
import asyncio
import enum
import importlib
import pathlib
import sys
import types
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gcs1"
LAN_ID = "AA:BB:CC:DD:EE:FF"
BLE_MAC = "11:22:33:44:55:66"


def run(coro):
    return asyncio.run(coro)


def _mod(name, **attrs):
    module = sys.modules.get(name)
    if module is None:
        module = types.ModuleType(name)
        sys.modules[name] = module
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


class _BleakError(Exception):
    pass


_mod("bleak", BleakError=_BleakError)
_mod("bleak.exc", BleakError=_BleakError)
for _name in (
    "homeassistant",
    "homeassistant.components",
    "homeassistant.helpers",
    "homeassistant.util",
):
    _mod(_name).__path__ = []
_mod(
    "homeassistant.core",
    CALLBACK_TYPE=object,
    callback=lambda fn: fn,
    HomeAssistant=object,
)
_mod("homeassistant.config_entries", ConfigEntry=object)


class _HomeAssistantError(Exception):
    def __init__(
        self,
        *args,
        translation_domain=None,
        translation_key=None,
        translation_placeholders=None,
    ):
        super().__init__(*args)
        self.translation_key = translation_key


_mod(
    "homeassistant.exceptions",
    HomeAssistantError=_HomeAssistantError,
    ServiceValidationError=type(
        "ServiceValidationError", (_HomeAssistantError,), {}
    ),
    ConfigEntryAuthFailed=type("ConfigEntryAuthFailed", (Exception,), {}),
)
_mod("homeassistant.helpers.entity_platform", AddEntitiesCallback=object)
_mod(
    "homeassistant.helpers.restore_state",
    ExtraStoredData=object,
    RestoreEntity=type("RestoreEntity", (), {}),
)
_mod("homeassistant.util.dt", utcnow=lambda: None)


class _ColorMode(enum.StrEnum):
    ONOFF = "onoff"
    BRIGHTNESS = "brightness"
    RGB = "rgb"
    COLOR_TEMP = "color_temp"


class _LightFeature(enum.IntFlag):
    EFFECT = 4
    TRANSITION = 32


_mod(
    "homeassistant.components.light",
    ATTR_BRIGHTNESS="brightness",
    ATTR_COLOR_MODE="color_mode",
    ATTR_COLOR_TEMP_KELVIN="color_temp_kelvin",
    ATTR_EFFECT="effect",
    ATTR_FLASH="flash",
    ATTR_TRANSITION="transition",
    ATTR_RGB_COLOR="rgb_color",
    EFFECT_OFF="off",
    ColorMode=_ColorMode,
    LightEntity=type("LightEntity", (), {}),
    LightEntityFeature=_LightFeature,
)
_mod(
    "homeassistant.components.number",
    NumberEntity=type("NumberEntity", (), {}),
    NumberMode=enum.StrEnum("NumberMode", {"BOX": "box", "AUTO": "auto"}),
    NumberDeviceClass=enum.StrEnum(
        "NumberDeviceClass",
        {"HUMIDITY": "humidity", "TEMPERATURE": "temperature"},
    ),
)


class _SelectEntity:
    @property
    def options(self):
        return list(getattr(self, "_attr_options", []))


_mod("homeassistant.components.select", SelectEntity=_SelectEntity)
_mod(
    "homeassistant.components.switch",
    SwitchEntity=type("SwitchEntity", (), {}),
)

class _BinarySensorDeviceClass(enum.StrEnum):
    RUNNING = "running"
    CONNECTIVITY = "connectivity"
    PROBLEM = "problem"


_mod("homeassistant.components.binary_sensor",
     BinarySensorEntity=type("BinarySensorEntity", (), {}),
     BinarySensorDeviceClass=_BinarySensorDeviceClass)
_mod(
    "homeassistant.components.sensor",
    SensorEntity=type("SensorEntity", (), {}),
    SensorDeviceClass=enum.StrEnum(
        "SensorDeviceClass", {"ENUM": "enum", "TEMPERATURE": "temperature", "SIGNAL_STRENGTH": "signal_strength"}
    ),
)
_mod(
    "homeassistant.const",
    EntityCategory=enum.StrEnum(
        "EntityCategory", {"CONFIG": "config", "DIAGNOSTIC": "diagnostic"}
    ),
)


class _DataUpdateCoordinator:
    def __init__(self, hass, logger, name=None, update_interval=None):
        self.hass = hass
        self.data = None
        self.last_update_success = True
        self._listeners = []

    def __class_getitem__(cls, item):
        return cls

    def async_set_updated_data(self, data):
        self.data = data
        for callback in list(self._listeners):
            callback()

    def async_add_listener(self, callback):
        self._listeners.append(callback)
        return lambda: self._listeners.remove(callback)


class _CoordinatorEntity:
    def __init__(self, coordinator=None):
        self.coordinator = coordinator
        self.hass = getattr(coordinator, "hass", None)

    def __class_getitem__(cls, item):
        return cls

    @property
    def available(self):
        return True

    async def async_added_to_hass(self):
        pass

    async def async_will_remove_from_hass(self):
        pass

    def async_write_ha_state(self):
        pass

    def async_on_remove(self, callback):
        return callback


_mod(
    "homeassistant.helpers.update_coordinator",
    DataUpdateCoordinator=_DataUpdateCoordinator,
    CoordinatorEntity=_CoordinatorEntity,
    UpdateFailed=type("UpdateFailed", (Exception,), {}),
)


class _DeviceInfo(dict):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


_mod("homeassistant.helpers.device_registry", DeviceInfo=_DeviceInfo)
_mod(
    "homeassistant.helpers.event",
    async_call_later=lambda hass, delay, cb: (lambda: None),
)
_mod(
    "homeassistant.helpers.aiohttp_client",
    async_get_clientsession=lambda hass: hass.session,
)

_pkg = _mod(PKG_NAME)
_pkg.__path__ = [str(PKG)]
_pkg.GoveeBLEConfigEntry = object

# const.py pulls the whole catalogue; stub it with values parsed
# from the real file so they cannot drift from production.
_const_values = {}
for _node in ast.parse((PKG / "const.py").read_text()).body:
    if isinstance(_node, ast.Assign) and isinstance(
        _node.targets[0], ast.Name
    ):
        _name = _node.targets[0].id
        if _name in (
            "DOMAIN",
            "CONF_API_KEY",
            "CONF_CLOUD_FALLBACK",
            "CONF_CONNECTION_PREFERENCE",
            "CONF_SUPPRESS_BASIC_SWITCH",
            "TRANSPORT_CLOUD",
            "ICE_MAKER_MODELS",
            "KETTLE_TEMPERATURE_MODELS",
            "PLUG_MODELS",
            "EFFECT_CATEGORY_REACTIVE",
            "EFFECT_CATEGORY_SCENES",
            "EFFECT_CATEGORY_VIDEO",
            "EFFECT_FAMILY_MUSIC",
            "EFFECT_FAMILY_SCENES",
            "EFFECT_FAMILY_VIDEO",
        ):
            _value = _node.value
            _const_values[_name] = (
                frozenset(ast.literal_eval(_value.args[0]))
                if isinstance(_value, ast.Call)
                else ast.literal_eval(_value)
            )
_const_values["EFFECT_CATEGORIES"] = (
    "video",
    "scenes",
    "effects",
    "multi_layered",
    "reactive",
    "advanced",
)


class _Dummy:
    def __init__(self, *args, **kwargs):
        pass


def _dummy_fn(*args, **kwargs):
    return None


_const_values.update(
    ModelProfile=_Dummy,
    ReadDomain=enum.StrEnum(
        "ReadDomain",
        {"BRIGHTNESS": "brightness", "POWER": "power", "SEGMENTS": "segments"},
    ),
    effect_category_for_content_kind=lambda kind: None,
    supported_effect_categories=lambda model, profile=None: frozenset(
        {"scenes"}
    ),
)
_mod(f"{PKG_NAME}.const", **_const_values)


def _stub(name, **attrs):
    return _mod(f"{PKG_NAME}.{name}", **attrs)


# Internal modules light.py imports for its effect/service surface.
# Only the names light.py binds are stubbed; the adapter contract
# under test is light.py's own production code.
_stub(
    "control_arbiter",
    ControlIntent=enum.StrEnum("ControlIntent", {"USER": "user"}),
    async_control_intent=_dummy_fn,
)
_stub(
    "coordinator",
    GoveeBLECoordinator=_Dummy,
    enforce_local_command_allowed=_dummy_fn,
)
_stub(
    "coordinator_status",
    ParsedMode=enum.StrEnum("ParsedMode", {"COLOUR": "colour"}),
)
_stub("effect_backend", EffectBackend=_Dummy)
_stub(
    "effect_compiler",
    CompiledMusicProfile=_Dummy,
    CompiledVideoProfile=_Dummy,
    compile_application=_dummy_fn,
    resolve_diy_code=_dummy_fn,
    validate_compiled_geometry=_dummy_fn,
)
_stub(
    "effect_contracts",
    CapabilityWorkflow=enum.StrEnum(
        "CapabilityWorkflow", {"NATIVE_SCENES": "native_scenes"}
    ),
    CapabilityState=enum.StrEnum(
        "CapabilityState",
        {"SUPPORTED": "supported", "UNSUPPORTED": "unsupported"},
    ),
    require_effect_route=_dummy_fn,
)
_stub("effect_deployments", DeploymentRecord=_Dummy)
_stub("effect_diagnostics", DiagnosticOutcome=_Dummy, DiagnosticStage=_Dummy)


class _EffectValidationError(ValueError):
    pass


_stub(
    "effect_domain",
    EffectValidationError=_EffectValidationError,
    LibraryItem=_Dummy,
    effect_content_to_dict=lambda content: {},
)
_stub(
    "effect_runtime",
    active_workspace_matches=lambda coord, workspace: False,
    async_apply_compiled_profile=_dummy_fn,
    observable_signatures_for_coordinator=lambda coord: (),
)
_stub("effect_scenes", scene_default_for=_dummy_fn)

# Real effect-name normalisation/resolution, AST-extracted from
# production effect_names.py (the shared core) and
# effect_selector.py (its catalogue imports are stubbed above);
# selector entries themselves are test data.
_names_tree = ast.parse((PKG / "effect_names.py").read_text())
_selector_tree = ast.parse((PKG / "effect_selector.py").read_text())
_selector_fns = [
    node
    for node in _names_tree.body
    if isinstance(node, ast.FunctionDef)
    and node.name == "normalise_effect_name"
] + [
    node
    for node in _selector_tree.body
    if isinstance(node, ast.FunctionDef)
    and node.name in ("normalise_effect_name", "resolve_effect_selector")
]
_selector_ns = {
    "_EFFECT_QUOTE_CHARS": "\"'“”‘’",
    "Any": object,
    "EffectValidationError": _EffectValidationError,
}
_selector_ast = ast.Module(
    body=[
        ast.ImportFrom(
            module="__future__",
            names=[ast.alias(name="annotations")],
            level=0,
        ),
        *_selector_fns,
    ],
    type_ignores=[],
)
_selector_fns[0].name = "_normalise_effect_name"
ast.fix_missing_locations(_selector_ast)
exec(compile(_selector_ast, "effect_selector_extract", "exec"), _selector_ns)
SELECTOR_ENTRIES = {"entries": ()}
_stub(
    "effect_selector",
    EffectSelectorEntry=_Dummy,
    compatible_saved_effects=_dummy_fn,
    effect_selector_entries=lambda *a, **k: SELECTOR_ENTRIES["entries"],
    normalise_effect_name=_selector_ns["normalise_effect_name"],
    resolve_effect_selector=_selector_ns["resolve_effect_selector"],
)
_stub("effect_setup", get_effect_backend=lambda hass: None)


class _LibrarySnapshot:
    def __init__(self, items=()):
        self.items = tuple(items)


_stub(
    "effect_storage",
    EffectNotFoundError=type("EffectNotFoundError", (Exception,), {}),
    EffectVersionConflictError=type(
        "EffectVersionConflictError", (Exception,), {}
    ),
    LibrarySnapshot=_LibrarySnapshot,
)


class _BLEEntity(_CoordinatorEntity):
    _attr_has_entity_name = True

    @property
    def available(self):
        return bool(getattr(self.coordinator, "available", True))


_stub("entity", GoveeBLEEntity=_BLEEntity)
_stub(
    "generated_protocol_adapter",
    build_brightness=lambda *a, **k: b"",
    build_power=lambda *a, **k: b"",
    require_profile_packet=_dummy_fn,
)
_stub(
    "light_commands",
    build_color_rgb=lambda *a, **k: b"",
    build_color_temp=lambda *a, **k: b"",
    kelvin_companion_rgb=lambda *a, **k: (0, 0, 0),
    normalize_kelvin=lambda kelvin, profile: kelvin,
)
_stub(
    "light_services",
    _GoveeLightServicesMixin=type("_GoveeLightServicesMixin", (), {}),
)
_stub("music_commands", prepare_music_request=_dummy_fn)
_stub("music_protocol", music_code_for=_dummy_fn)
_stub("music_semantics", music_variant=_dummy_fn)
_stub(
    "native_profile_controls",
    _send_video_setting=_dummy_fn,
    async_require_video_controls=_dummy_fn,
    prepare_video_mode=_dummy_fn,
    apply_active_video_mode=_dummy_fn,
)
_stub("native_scenes", build_native_scene_packets=_dummy_fn)
_stub("scenes", MODEL_SCENES={})


class _CameraUnavailableError(Exception):
    pass


def _require_video_mode(profile, coordinator):
    raise _CameraUnavailableError()


_stub(
    "video_applicability",
    CameraUnavailableError=_CameraUnavailableError,
    requested_video_controls=lambda content: frozenset(),
    require_video_controls=_dummy_fn,
    require_video_mode=_require_video_mode,
    validate_video_request=_dummy_fn,
    video_mode_controls=lambda profile: frozenset(),
)


class _LanLightBase(_CoordinatorEntity):
    """lan_light.GoveeLight surface RoutedLANLight inherits."""

    def __init__(self, hub, config_entry):
        self._coordinator = hub
        self.coordinator = hub
        self._attr_supported_color_modes = hub.supported_color_modes
        self._attr_available = True
        self._attr_min_color_temp_kelvin = hub.min_color_temp_kelvin
        self._attr_max_color_temp_kelvin = hub.max_color_temp_kelvin
        self._attr_effect = None
        self._attr_effect_list = list(hub.effect_list or [])
        self._attr_rgb_color = (10, 20, 30)
        self._attr_is_on = hub.is_on
        self.hass = hub.hass

    def _resume_target_rgb(self):
        # Mirrors lan_light.GoveeLight._resume_target_rgb.
        return self._attr_rgb_color or (255, 255, 255)

    async def _async_commit_rgb(self, color):
        # Mirrors lan_light.GoveeLight._async_commit_rgb.
        await self._coordinator.async_set_rgb_color(*color, verify=True)
        self._attr_rgb_color = color

    async def async_added_to_hass(self):
        pass

    def _handle_coordinator_update(self):
        pass

    async def async_turn_on(self, **kwargs):
        self._coordinator.calls.append(("LAN:direct_on", kwargs))

    async def async_turn_off(self, **kwargs):
        self._coordinator.calls.append(("LAN:direct_off", kwargs))


_stub("lan_light", GoveeLight=_LanLightBase)


class _ApplianceEntity(_CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key=None, name=None):
        super().__init__(coordinator)
        self._key = key


_stub("appliance_entity", GoveeApplianceEntity=_ApplianceEntity)
_stub(
    "appliance_coordinator",
    GoveeApplianceCoordinator=_Dummy,
    appliance_features=lambda model: {"mode", "gear", "child_lock"},
    controllable_modes=lambda model: ["auto", "manual"],
    FAN_SPEED_MODELS=frozenset({"H7101", "H7111"}),
)

routing = importlib.import_module(f"{PKG_NAME}.routing")
unified = importlib.import_module(f"{PKG_NAME}.unified_routing")
light_mod = importlib.import_module(f"{PKG_NAME}.light")
switch_mod = importlib.import_module(f"{PKG_NAME}.switch")
appliance_mod = importlib.import_module(f"{PKG_NAME}.appliance_control_entities")
cloud_coord_mod = importlib.import_module(f"{PKG_NAME}.cloud_coordinator")

R = routing
Route = R.Route
Outcome = R.CommandOutcome
Pref = R.ConnectionPreference


class FakeResponse:
    def __init__(self, status=200, payload=None):
        self.status = status
        self._payload = payload or {}
        self.headers = {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def json(self, content_type=None):
        return self._payload


class FakeSession:
    """Fake cloud transport recording every request."""

    def __init__(self, devices):
        self.devices = devices
        self.calls = []

    def request(self, method, url, headers=None, json=None):
        self.calls.append((method, url, json))
        if url.endswith("/user/devices"):
            return FakeResponse(payload={"code": 200, "data": self.devices})
        if url.endswith("/device/state"):
            return FakeResponse(
                payload={
                    "code": 200,
                    "payload": {"online": True, "capabilities": []},
                }
            )
        if url.endswith("/device/control"):
            return FakeResponse(payload={"code": 200})
        return FakeResponse(status=404, payload={"code": 404})

    @property
    def control_calls(self):
        return [c for c in self.calls if c[1].endswith("/device/control")]


class FakeEntry:
    def __init__(self, entry_id, unique_id, data=None, options=None):
        self.entry_id = entry_id
        self.unique_id = unique_id
        self.data = data or {}
        self.options = options or {}
        self.runtime_data = None
        self._unloads = []

    def async_on_unload(self, callback):
        self._unloads.append(callback)
        return callback


class FakeHass:
    def __init__(self, entries=(), session=None):
        self.data = {}
        self.session = session
        self.config_entries = SimpleNamespace(
            async_entries=lambda domain: list(entries)
        )


def light_device(device_id=LAN_ID):
    return {
        "sku": "H6008",
        "device": device_id,
        "deviceName": "Test light",
        "type": "devices.types.light",
        "capabilities": [
            {
                "type": "devices.capabilities.on_off",
                "instance": "powerSwitch",
                "parameters": {
                    "dataType": "ENUM",
                    "options": [
                        {"name": "on", "value": 1},
                        {"name": "off", "value": 0},
                    ],
                },
            },
            {
                "type": "devices.capabilities.range",
                "instance": "brightness",
                "parameters": {
                    "dataType": "INTEGER",
                    "range": {"min": 1, "max": 100, "precision": 1},
                },
            },
            {
                "type": "devices.capabilities.color_setting",
                "instance": "colorRgb",
                "parameters": {
                    "dataType": "INTEGER",
                    "range": {"min": 0, "max": 16777215, "precision": 1},
                },
            },
            {
                "type": "devices.capabilities.color_setting",
                "instance": "colorTemperatureK",
                "parameters": {
                    "dataType": "INTEGER",
                    "range": {"min": 2000, "max": 6500, "precision": 1},
                },
            },
            {
                "type": "devices.capabilities.dynamic_scene",
                "instance": "lightScene",
                "parameters": {
                    "dataType": "ENUM",
                    "options": [{"name": "Sunrise", "value": 1}],
                },
            },
        ],
    }


class FakeLanHub:
    """Recording LAN coordinator/hub boundary."""

    def __init__(self, hass, *, modes=None):
        self.hass = hass
        self.available = True
        self.is_on = False
        self.effect_list = ["LanScene"]
        self.calls = []
        self.supported_color_modes = modes or {
            _ColorMode.RGB,
            _ColorMode.COLOR_TEMP,
        }
        self.min_color_temp_kelvin = 2000
        self.max_color_temp_kelvin = 6500
        self.unique_device_id = LAN_ID
        self.brightness_raw = None
        self.color_temp_kelvin = None
        self.rgb_color = None

    async def async_turn_on(self):
        self.calls.append("LAN:whole_light_on")
        self.is_on = True

    async def async_turn_off(self):
        self.calls.append("LAN:whole_light_off")
        self.is_on = False

    async def async_apply_effect(self, effect):
        self.calls.append(("LAN:effect", effect))

    async def async_set_brightness(self, brightness):
        self.calls.append(("LAN:brightness", brightness))

    async def async_set_rgb_color(self, red, green, blue, *, verify=True):
        self.calls.append(("LAN:rgb", red, green, blue))

    async def async_set_color_temp(self, kelvin):
        self.calls.append(("LAN:kelvin", kelvin))


class FakeBleCoordinator:
    """Recording BLE coordinator boundary (light + H60B0 sub-light)."""

    def __init__(self, hass, *, supports_rgb=True, supports_ct=True):
        self.hass = hass
        self.address = BLE_MAC
        self.model = "H60B0"
        self.device_info = {}
        self.available = True
        self.last_update_success = True
        self.is_on = False
        self.calls = []
        self.profile = SimpleNamespace(
            supports_rgb=supports_rgb,
            supports_color_temperature=supports_ct,
            supports_h60b0_native_frames=True,
            min_color_temp_kelvin=2000,
            max_color_temp_kelvin=6500,
            video_modes=(),
            brightness_zero_turns_off=False,
            effect_categories=None,
            effect_families=None,
            command_operations=(),
            can_read=lambda domain: False,
        )
        self.h60b0_side_light_on = None
        # Retained static colour the clear/off selector repaints.
        self.color_temp_kelvin = None
        self.rgb_color = (255, 255, 255)

    async def async_set_h60b0_sub_light(self, zone, enabled):
        self.calls.append(("BLE:sub_light", zone, enabled))


class FakeApplianceCoordinator:
    """Recording appliance coordinator boundary (number/select)."""

    def __init__(self, hass):
        self.hass = hass
        self.address = BLE_MAC
        self.model = "H7130"
        self.device_info = {}
        self.available = True
        self.last_update_success = True
        self.is_on = False
        self.calls = []
        self.gear = 3
        self.mode_state = SimpleNamespace(mode="auto")

    async def async_set_gear(self, gear):
        self.calls.append(("BLE:gear", gear))
        self.gear = gear

    async def async_set_mode(self, mode):
        self.calls.append(("BLE:mode", mode))
        self.mode_state = SimpleNamespace(mode=mode)


def _command(name, kind=R.CommandKind.ABSOLUTE, **kwargs):
    return R.RoutedCommand(R.Operation(name, kind), **kwargs)


SIDE_OFF = lambda: _command(  # noqa: E731 - fresh command per use
    "h60b0_side_light", instance="h60b0_side_light", value=0
)


class S1Fixture(unittest.TestCase):
    """One verified device: LAN light + BLE light + sub-light +
    appliance number/select + (optionally) merged cloud."""

    def setUp(self):
        SELECTOR_ENTRIES["entries"] = (
            SimpleNamespace(
                source="scene",
                category="scenes",
                base_label="BleScene",
                display_label="BleScene",
                value="ble_scene",
                aliases=frozenset({"ble scene alias"}),
                item=None,
            ),
        )
        self.hass = FakeHass()
        self.registry = unified.get_registry(self.hass)
        self.hub = FakeLanHub(self.hass)
        lan_entry = FakeEntry(
            "lan-entry",
            LAN_ID.replace(":", ""),
            data={"lan_ip": "192.0.2.10", "lan_device_id": LAN_ID},
        )
        self.lan_light = light_mod._RoutedLANLight(self.hub, lan_entry)
        self.lan_light.hass = self.hass
        run(self.lan_light.async_added_to_hass())

        self.ble_coord = FakeBleCoordinator(self.hass)
        self.ble_light = light_mod.GoveeBLELight(self.ble_coord)
        self.ble_light.hass = self.hass
        self.ble_writes = []

        async def _ble_turn_on(**kwargs):
            self.ble_writes.append(("BLE:whole_light_on", kwargs))

        async def _ble_turn_off(**kwargs):
            self.ble_writes.append(("BLE:whole_light_off", kwargs))

        # Transport boundary: the routed executor's mapping of a
        # command to turn-on kwargs is production code; the frame
        # machinery below it is recorded, not reimplemented.
        self.ble_light._async_turn_on_local = _ble_turn_on
        self.ble_light._async_turn_off_local = _ble_turn_off
        # Registered exactly as GoveeBLELight.async_added_to_hass
        # registers it (that method also does state restore, which
        # is not part of the adapter contract).
        self.ble_adapter = unified.local_adapter(
            Route.BLUETOOTH,
            self.ble_light._execute_routed_command,
            available=lambda: bool(self.ble_coord.available),
            supports=self.ble_light._ble_supports,
            source_id=self.ble_light._adapter_source_id,
        )
        self.registry.register_local_adapter(
            self.ble_light._identity, self.ble_adapter
        )
        self.lan_adapter = next(
            adapter
            for adapter in self.registry.local_adapters_for(
                self.lan_light._identity
            )
            if adapter.route is Route.LAN
        )

        self.sub_light = switch_mod.GoveeH60B0SubLightSwitch(
            SimpleNamespace(runtime_data=self.ble_coord), "side"
        )
        self.sub_light.hass = self.hass

        self.appliance_coord = FakeApplianceCoordinator(self.hass)
        self.number = appliance_mod.GoveeApplianceNumber(
            self.appliance_coord, "gear"
        )
        self.number.hass = self.hass
        run(self.number.async_added_to_hass())
        self.select = appliance_mod.GoveeApplianceModeSelect(
            self.appliance_coord
        )
        self.select.hass = self.hass
        run(self.select.async_added_to_hass())
        registered = self.registry.local_adapters_for(
            R.DeviceIdentity(source="bluetooth", identifier=BLE_MAC)
        )
        self.number_adapter = next(
            a
            for a in registered
            if a.source_id == self.number._adapter_source_id
        )
        self.select_adapter = next(
            a
            for a in registered
            if a.source_id == self.select._adapter_source_id
        )

        self.session = None
        self.cloud_coord = None
        self.cloud_adapter = None

    # -- helpers ------------------------------------------------------
    def capture_sub_light_adapter(self):
        """The production caller adapter switch._dispatch builds."""
        captured = {}
        original = switch_mod.async_dispatch_local

        async def _capture(hass, identity, command, adapter):
            captured.update(command=command, adapter=adapter)
            return True

        switch_mod.async_dispatch_local = _capture
        try:
            run(self.sub_light.async_turn_off())
        finally:
            switch_mod.async_dispatch_local = original
        self.assertEqual(self.ble_coord.calls, [])
        return captured["adapter"]

    def setup_merged_cloud(self, preference=None):
        """Merged cloud device for the same verified light."""
        options = {
            "cloud_fallback": True,
            # cloud device id -> user-confirmed local entry unique id
            R.VERIFIED_LINKS_OPTION: {
                R.normalize_identifier(LAN_ID): BLE_MAC
            },
        }
        if preference is not None:
            options[R.DEVICE_PREFERENCES_OPTION] = {
                R.normalize_identifier(LAN_ID): preference
            }
        cloud_entry = FakeEntry(
            "cloud-entry",
            "govee_cloud",
            data={"transport": "cloud", "api_key": "test-key"},
            options=options,
        )
        lan_entry = FakeEntry(
            "lan-entry",
            LAN_ID.replace(":", ""),
            data={"lan_ip": "192.0.2.10", "lan_device_id": LAN_ID},
        )
        ble_entry = FakeEntry(
            "ble-entry", BLE_MAC, data={"model": "H60B0"}
        )
        self.session = FakeSession([light_device()])
        self.hass.session = self.session
        self.hass.config_entries = SimpleNamespace(
            async_entries=lambda domain: [
                cloud_entry,
                lan_entry,
                ble_entry,
            ]
        )
        self.cloud_coord = cloud_coord_mod.GoveeCloudCoordinator(
            self.hass, cloud_entry
        )
        cloud_entry.runtime_data = self.cloud_coord
        self.registry.register_cloud(self.cloud_coord)
        self.registry.add_listener(self.cloud_coord.repartition)
        for entry, route in (
            (lan_entry, Route.LAN),
            (ble_entry, Route.BLUETOOTH),
        ):
            identity = R.local_identity(entry.unique_id, entry.data)
            self.registry.register_local(entry.entry_id, identity, route)
        run(self.cloud_coord.async_discover())
        device = self.cloud_coord.merged_devices[LAN_ID]
        self.cloud_adapter = unified.cloud_adapter(
            self.cloud_coord, device
        )
        return device

    def router(self, preference=Pref.AUTOMATIC):
        return R.UnifiedDeviceRouter(
            key="s1-test",
            preference=preference,
            cloud_configured=True,
            cloud_backup_enabled=True,
        )

    def all_adapters(self, *, include_sub=True):
        adapters = [
            self.lan_adapter,
            self.ble_adapter,
            self.number_adapter,
            self.select_adapter,
        ]
        if include_sub:
            adapters.append(self.capture_sub_light_adapter())
        if self.cloud_adapter is not None:
            adapters.append(self.cloud_adapter)
        return adapters

    def assert_no_writes(self):
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])
        self.assertEqual(self.ble_coord.calls, [])
        self.assertEqual(self.appliance_coord.calls, [])
        if self.session is not None:
            self.assertEqual(self.session.control_calls, [])


class SupportsContractTests(S1Fixture):
    def test_instance_and_non_light_commands_rejected(self):
        commands = [
            SIDE_OFF(),
            _command("h60b0_top_light", instance="h60b0_top_light", value=1),
            _command("switch_gradual", instance="gradual", value=1),
            _command(
                "switch_low_blue_light",
                instance="low_blue_light",
                value=1,
            ),
            _command("plug_power", instance="outlet_1", value=0),
            _command("plug_total_power", instance="plug_total", value=1),
            _command(
                "appliance_power_on",
                R.CommandKind.APPLIANCE_START,
                power=True,
            ),
            _command("appliance_power_off", power=False),
            _command(
                "appliance_mode",
                R.CommandKind.APPLIANCE_START,
                instance="mode",
                value="auto",
            ),
            _command(
                "appliance_number_gear", instance="gear", value=5
            ),
            _command(
                "appliance_switch_child_lock",
                instance="child_lock",
                value=1,
            ),
            _command(
                "cloud_powerSwitch", instance="powerSwitch", value=1
            ),
            _command("power", power=True),
            _command("unknown_thing", instance="unknown_thing", value=1),
            _command("light_turn_on", instance="h60b0_side_light", value=0),
        ]
        for command in commands:
            with self.subTest(operation=command.operation.name):
                self.assertFalse(self.lan_light._lan_supports(command))
                self.assertFalse(self.ble_light._ble_supports(command))

    def test_ignored_or_malformed_payload_rejected(self):
        commands = [
            # Turn-off executors send power-off only.
            _command("light_turn_off", power=False, brightness_pct=50),
            _command("light_turn_off", power=False, effect="LanScene"),
            # RGB elif Kelvin: one would be ignored.
            _command(
                "light_turn_on", power=True, rgb=(1, 2, 3), kelvin=3000
            ),
            # Value with no instance is ignored payload.
            _command("light_turn_on", power=True, value=0),
            # Expectation entries nobody sends.
            _command(
                "light_turn_on",
                power=True,
                confirmed_state={"powerSwitch": 1, "h60b0_side_light": 0},
            ),
            _command(
                "light_turn_on",
                power=True,
                confirmed_state={"brightness": 50},
            ),
            _command(
                "light_turn_on",
                power=True,
                brightness_pct=50,
                confirmed_state={"brightness": 60},
            ),
            # Wrong kind / power consistency.
            _command(
                "light_turn_on", R.CommandKind.TOGGLE, power=True
            ),
            _command("light_turn_on", power=False),
            _command("light_turn_on"),
            _command("light_turn_off", power=True),
            # Malformed field values (would fail or clamp mid-send).
            _command("light_turn_on", power=True, brightness_pct=0),
            _command("light_turn_on", power=True, brightness_pct=101),
            _command("light_turn_on", power=True, brightness_pct=50.5),
            _command("light_turn_on", power=True, brightness_pct=True),
            _command("light_turn_on", power=True, rgb=(1, 2)),
            _command("light_turn_on", power=True, rgb=(1, 2, 256)),
            _command("light_turn_on", power=True, rgb="red"),
            _command("light_turn_on", power=True, kelvin=1000),
            _command("light_turn_on", power=True, kelvin=9000),
            _command("light_turn_on", power=True, kelvin=3000.5),
            _command("light_turn_on", power=True, effect=""),
            _command("light_turn_on", power=True, effect=123),
        ]
        for command in commands:
            with self.subTest(command=command):
                self.assertFalse(self.lan_light._lan_supports(command))
                self.assertFalse(self.ble_light._ble_supports(command))

    def test_valid_whole_light_commands_accepted(self):
        commands = [
            _command("light_turn_on", power=True),
            _command("light_turn_off", power=False),
            _command(
                "light_turn_on", power=True, brightness_pct=50, rgb=(1, 2, 3)
            ),
            _command("light_turn_on", power=True, kelvin=3000),
            _command(
                "light_turn_on",
                power=True,
                brightness_pct=50,
                confirmed_state={"powerSwitch": 1, "brightness": 50},
            ),
        ]
        for command in commands:
            with self.subTest(command=command):
                self.assertTrue(self.lan_light._lan_supports(command))
                self.assertTrue(self.ble_light._ble_supports(command))

    def test_effects_are_transport_specific(self):
        lan_effect = _command(
            "light_turn_on", power=True, effect="LanScene"
        )
        ble_effect = _command(
            "light_turn_on", power=True, effect="BleScene"
        )
        ble_alias = _command(
            "light_turn_on", power=True, effect="ble scene alias"
        )
        unknown = _command(
            "light_turn_on", power=True, effect="NoSuchEffect"
        )
        effect_off = _command("light_turn_on", power=True, effect="off")
        self.assertTrue(self.lan_light._lan_supports(lan_effect))
        self.assertFalse(self.ble_light._ble_supports(lan_effect))
        self.assertTrue(self.ble_light._ble_supports(ble_effect))
        self.assertTrue(self.ble_light._ble_supports(ble_alias))
        self.assertFalse(self.lan_light._lan_supports(ble_effect))
        self.assertFalse(self.lan_light._lan_supports(unknown))
        self.assertFalse(self.ble_light._ble_supports(unknown))
        # Both BLE and LAN implement effect-off (clear repaints
        # static colour), in every accepted alias.
        self.assertTrue(self.ble_light._ble_supports(effect_off))
        self.assertTrue(self.lan_light._lan_supports(effect_off))
        for alias in ("Off", " OFF ", '"off"', "“off”"):
            alias_command = _command(
                "light_turn_on", power=True, effect=alias)
            self.assertTrue(self.ble_light._ble_supports(alias_command))
            self.assertTrue(self.lan_light._lan_supports(alias_command))

    def test_onoff_only_modes_reject_colour_and_brightness(self):
        hub = FakeLanHub(self.hass, modes={_ColorMode.ONOFF})
        lan_light = light_mod._RoutedLANLight(
            hub,
            FakeEntry(
                "lan-entry",
                LAN_ID.replace(":", ""),
                data={"lan_ip": "192.0.2.10", "lan_device_id": LAN_ID},
            ),
        )
        coord = FakeBleCoordinator(
            self.hass, supports_rgb=False, supports_ct=False
        )
        ble_light = light_mod.GoveeBLELight(coord)
        for command in (
            _command("light_turn_on", power=True, brightness_pct=50),
            _command("light_turn_on", power=True, rgb=(1, 2, 3)),
            _command("light_turn_on", power=True, kelvin=3000),
        ):
            self.assertFalse(lan_light._lan_supports(command))
            self.assertFalse(ble_light._ble_supports(command))
        power_on = _command("light_turn_on", power=True)
        self.assertTrue(lan_light._lan_supports(power_on))
        self.assertTrue(ble_light._ble_supports(power_on))


class ExecutorGuardTests(S1Fixture):
    def test_lan_executor_refuses_instance_command_zero_writes(self):
        for command in (
            SIDE_OFF(),
            _command("unknown_thing", instance="unknown_thing", value=1),
            _command("light_turn_on", power=True, effect="NoSuchEffect"),
            _command("light_turn_on", power=True, effect="BleScene"),
        ):
            with self.subTest(operation=command.operation.name):
                with self.assertRaises(R.RouteCommandError) as ctx:
                    run(self.lan_light._local_execute(command))
                self.assertIs(
                    ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT
                )
        self.assert_no_writes()

    def test_ble_executor_refuses_instance_command_zero_writes(self):
        for command in (
            SIDE_OFF(),
            _command("unknown_thing", instance="unknown_thing", value=1),
            _command("light_turn_on", power=True, effect="NoSuchEffect"),
            _command("light_turn_on", power=True, effect="LanScene"),
        ):
            with self.subTest(operation=command.operation.name):
                with self.assertRaises(R.RouteCommandError) as ctx:
                    run(self.ble_light._execute_routed_command(command))
                self.assertIs(
                    ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT
                )
        self.assert_no_writes()

    def test_valid_commands_still_execute(self):
        run(
            self.lan_light._local_execute(
                _command(
                    "light_turn_on",
                    power=True,
                    brightness_pct=50,
                    rgb=(1, 2, 3),
                )
            )
        )
        self.assertEqual(
            self.hub.calls,
            [
                "LAN:whole_light_on",
                ("LAN:brightness", 128),
                ("LAN:rgb", 1, 2, 3),
            ],
        )
        run(
            self.ble_light._execute_routed_command(
                _command("light_turn_on", power=True, kelvin=3000)
            )
        )
        self.assertEqual(
            self.ble_writes,
            [("BLE:whole_light_on", {"color_temp_kelvin": 3000})],
        )
        run(
            self.ble_light._execute_routed_command(
                _command("light_turn_off", power=False)
            )
        )
        self.assertEqual(self.ble_writes[-1], ("BLE:whole_light_off", {}))


class RouterContractTests(S1Fixture):
    def test_side_light_off_only_sub_light_sends(self):
        self.setup_merged_cloud()
        router = self.router()
        result = run(router.async_execute(SIDE_OFF(), self.all_adapters()))
        self.assertIs(result.decision.route, Route.BLUETOOTH)
        self.assertEqual(self.ble_coord.calls, [("BLE:sub_light", 2, False)])
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])
        self.assertEqual(self.appliance_coord.calls, [])
        self.assertEqual(self.session.control_calls, [])
        # Expectation is the side light only -- no whole-light power.
        self.assertEqual(router.state_value("h60b0_side_light"), 0)
        self.assertIsNone(router.state_value("powerSwitch"))

    def test_number_and_select_only_correct_adapter_sends(self):
        self.setup_merged_cloud()
        router = self.router()
        run(
            router.async_execute(
                _command(
                    "appliance_number_gear", instance="gear", value=7
                ),
                self.all_adapters(),
            )
        )
        self.assertEqual(self.appliance_coord.calls, [("BLE:gear", 7)])
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])
        self.assertEqual(self.ble_coord.calls, [])
        self.assertEqual(self.session.control_calls, [])

        run(
            router.async_execute(
                _command(
                    "appliance_mode",
                    R.CommandKind.APPLIANCE_START,
                    instance="mode",
                    value="manual",
                ),
                self.all_adapters(),
            )
        )
        self.assertEqual(
            self.appliance_coord.calls,
            [("BLE:gear", 7), ("BLE:mode", "manual")],
        )
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])
        self.assertEqual(self.ble_coord.calls, [])
        self.assertEqual(self.session.control_calls, [])

    def test_unknown_instance_zero_writes_no_expectation(self):
        self.setup_merged_cloud()
        router = self.router()
        # No caller entity exists for an unknown instance, so the
        # offered adapters are the registered ones plus cloud.
        with self.assertRaises(R.RouteCommandError) as ctx:
            run(
                router.async_execute(
                    _command(
                        "unknown_thing",
                        instance="unknown_thing",
                        value=1,
                    ),
                    self.all_adapters(include_sub=False),
                )
            )
        self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assert_no_writes()
        self.assertEqual(router.state, {})

    def test_unavailable_preferred_lan_falls_back_to_ble_light(self):
        self.setup_merged_cloud()
        self.hub.available = False
        router = self.router()
        result = run(
            router.async_execute(
                _command(
                    "light_turn_on", power=True, brightness_pct=50
                ),
                self.all_adapters(),
            )
        )
        self.assertIs(result.decision.route, Route.BLUETOOTH)
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(
            self.ble_writes,
            [("BLE:whole_light_on", {"brightness": 128})],
        )
        self.assertEqual(self.session.control_calls, [])

    def test_local_unavailable_uses_cloud_backup(self):
        self.setup_merged_cloud()
        self.hub.available = False
        self.ble_coord.available = False
        router = self.router()
        result = run(
            router.async_execute(
                _command("light_turn_on", power=True),
                self.all_adapters(),
            )
        )
        self.assertIs(result.decision.route, Route.CLOUD)
        self.assertEqual(len(self.session.control_calls), 1)
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])

    def test_local_only_never_uses_cloud(self):
        self.setup_merged_cloud()
        self.hub.available = False
        router = self.router(Pref.LOCAL_ONLY)
        result = run(
            router.async_execute(
                _command("light_turn_on", power=True),
                self.all_adapters(),
            )
        )
        self.assertIs(result.decision.route, Route.BLUETOOTH)
        self.assertEqual(self.session.control_calls, [])

        router = self.router(Pref.LOCAL_ONLY)
        run(router.async_execute(SIDE_OFF(), self.all_adapters()))
        self.assertEqual(self.ble_coord.calls, [("BLE:sub_light", 2, False)])
        self.assertEqual(self.session.control_calls, [])

    def test_cloud_only_never_uses_local(self):
        self.setup_merged_cloud()
        router = self.router(Pref.CLOUD_ONLY)
        result = run(
            router.async_execute(
                _command("light_turn_on", power=True),
                self.all_adapters(),
            )
        )
        self.assertIs(result.decision.route, Route.CLOUD)
        self.assertEqual(len(self.session.control_calls), 1)
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])

        # Cloud has no side-light capability: fail, zero writes,
        # rather than sending locally under Cloud only.
        router = self.router(Pref.CLOUD_ONLY)
        with self.assertRaises(R.RouteCommandError) as ctx:
            run(router.async_execute(SIDE_OFF(), self.all_adapters()))
        self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertEqual(len(self.session.control_calls), 1)
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])
        self.assertEqual(self.ble_coord.calls, [])
        self.assertEqual(router.state, {})


class ProductionDispatchTests(S1Fixture):
    def test_side_light_off_unmerged_sends_only_sub_light(self):
        # S1 reproduction shape: LAN + BLE light adapters registered
        # for the same device, no cloud merge.  Before the fix the
        # LAN adapter claimed the side-light command and sent
        # LAN:whole_light_on.
        run(self.sub_light.async_turn_off())
        self.assertEqual(self.ble_coord.calls, [("BLE:sub_light", 2, False)])
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])

    def test_lan_light_turn_on_merged_sends_only_lan(self):
        self.setup_merged_cloud()
        run(self.lan_light.async_turn_on(brightness=128, rgb_color=(1, 2, 3)))
        self.assertEqual(
            self.hub.calls,
            [
                "LAN:whole_light_on",
                ("LAN:brightness", 128),
                ("LAN:rgb", 1, 2, 3),
            ],
        )
        self.assertEqual(self.ble_writes, [])
        self.assertEqual(self.session.control_calls, [])

    def test_cloud_only_side_light_merged_zero_writes(self):
        self.setup_merged_cloud(preference="cloud_only")
        with self.assertRaises(Exception):
            run(self.sub_light.async_turn_off())
        self.assert_no_writes()

    def test_side_light_off_merged_sends_only_sub_light(self):
        # Production dispatch order [caller, LAN light, BLE light,
        # cloud]: the selector aggregates same-route candidates,
        # so the BLE light adapter's correct "does not support"
        # does not hide the sub-light caller adapter's "supports"
        # on the Bluetooth route.
        self.setup_merged_cloud()
        run(self.sub_light.async_turn_off())
        self.assertEqual(self.ble_coord.calls, [("BLE:sub_light", 2, False)])
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])
        self.assertEqual(self.session.control_calls, [])

    def test_selector_aggregates_same_route_candidates(self):
        # One supporting and
        # one non-supporting Bluetooth candidate must leave
        # Bluetooth eligible regardless of candidate order.
        selector = R.RouteSelector()
        decision = selector.decide(
            Pref.AUTOMATIC,
            R.Operation("h60b0_side_light"),
            [
                R.RouteCandidate(
                    Route.BLUETOOTH,
                    available=True,
                    supports_operation=True,
                ),
                R.RouteCandidate(
                    Route.BLUETOOTH,
                    available=True,
                    supports_operation=False,
                ),
                R.RouteCandidate(
                    Route.LAN, available=True, supports_operation=False
                ),
            ],
            now=0.0,
        )
        self.assertIs(decision.route, Route.BLUETOOTH)


class H6057LightSwitchRoutedTests(S1Fixture):
    """R1 (82657bd readiness review): H6057 light_switch routed.

    The profile boolean control was missing from switch.py's
    routed whitelist, so unified routing refused a working local
    control (zero writes, "Bluetooth does not support this
    operation") whenever routing applied.  The entity's public
    turn_on/off must now reach the local coordinator through the
    actual router in merged automatic and local-only configs,
    never send cloud, and invalid instance/value shapes must
    stay zero-write refusals.
    """

    def _light_switch_entity(self):
        self.ble_coord.model = "H6057"
        self.ble_coord.profile.boolean_controls = frozenset(
            {"light_switch"})
        self.ble_coord.profile.supports_low_blue_light = False
        self.ble_coord.boolean_control_state = {}
        calls = self.ble_coord.calls

        async def _set_boolean(control, enabled):
            calls.append(("BLE:boolean", control, enabled))

        self.ble_coord.async_set_boolean_control = _set_boolean
        entity = switch_mod.GoveeBLEControlSwitch(
            SimpleNamespace(runtime_data=self.ble_coord),
            "light_switch",
        )
        entity.hass = self.hass
        return entity

    def test_light_switch_merged_automatic_routes_local(self):
        self.setup_merged_cloud()
        entity = self._light_switch_entity()
        run(entity.async_turn_on())
        run(entity.async_turn_off())
        self.assertEqual(
            self.ble_coord.calls,
            [("BLE:boolean", "light_switch", True),
             ("BLE:boolean", "light_switch", False)],
        )
        self.assertEqual(self.session.control_calls, [])
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])

    def test_light_switch_local_only_never_cloud(self):
        self.setup_merged_cloud(preference="local_only")
        entity = self._light_switch_entity()
        run(entity.async_turn_on())
        self.assertEqual(
            self.ble_coord.calls,
            [("BLE:boolean", "light_switch", True)],
        )
        self.assertEqual(self.session.control_calls, [])

    def test_light_switch_exact_grammar_only(self):
        supported = switch_mod._switch_command_supported
        good = _command(
            "switch_light_switch", instance="light_switch", value=1,
            confirmed_state={"light_switch": 1},
        )
        self.assertTrue(supported(good))
        for bad in (
            _command("switch_light_switch", instance="gradual",
                     value=1),
            _command("switch_light_switch",
                     instance="light_switch", value=2),
            _command("switch_light_switch",
                     instance="light_switch", value=True),
            _command("switch_light_switch",
                     instance="light_switch", value=1, power=True),
            _command("switch_unknown_native",
                     instance="unknown_native", value=1),
            _command(
                "switch_light_switch", R.CommandKind.TOGGLE,
                instance="light_switch", value=1),
        ):
            with self.subTest(operation=bad.operation.name,
                              instance=bad.instance,
                              value=bad.value):
                self.assertFalse(supported(bad))
        # Cloud adapter deliberately does not claim it: no cloud
        # capability instance is evidenced for light_switch.
        self.assertNotIn(
            "light_switch", cloud_coord_mod._BOOLEAN_CONTROLS)


if __name__ == "__main__":
    unittest.main()
