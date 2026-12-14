"""Adversarial production-boundary tests for the T1-T7 / H4-H10 fixes.

Real production modules under test: ``routing``, ``unified_routing``,
``lan_coordinator`` (hub binding, identity, paced writes),
``lan_config_flow``, ``lan_light``, ``light`` (command normalization
+ whole-light supports), ``diagnostics`` (redaction),
``config_flow`` (verified-link options), ``effect_websocket``
(non-BLE entry guard) and ``light_services`` segment guards.
Home Assistant, voluptuous, bleak and govee-local-api are stubbed;
transports/devices are recording fakes at the real boundaries, so
"zero writes" assertions count actual fake-transport calls.
No hardware claim is made.

Run: python3 -m unittest tests.test_t_fixes -v
"""

from __future__ import annotations

import ast
import asyncio
import enum
import importlib
import json
import pathlib
import sys
import types
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gct"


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


_mod("bleak", BleakError=_BleakError, BleakClient=type("BleakClient", (), {}))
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
    SupportsResponse=enum.StrEnum(
        "SupportsResponse", {"ONLY": "only", "OPTIONAL": "optional"}
    ),
)


class _HomeAssistantError(Exception):
    def __init__(self, *args, translation_domain=None, translation_key=None,
                 translation_placeholders=None):
        super().__init__(*args)
        self.translation_key = translation_key


_mod(
    "homeassistant.exceptions",
    HomeAssistantError=_HomeAssistantError,
    ServiceValidationError=type("ServiceValidationError", (_HomeAssistantError,), {}),
    ConfigEntryNotReady=type("ConfigEntryNotReady", (Exception,), {}),
    ConfigEntryAuthFailed=type("ConfigEntryAuthFailed", (Exception,), {}),
)


class _ColorMode(enum.StrEnum):
    ONOFF = "onoff"
    BRIGHTNESS = "brightness"
    RGB = "rgb"
    COLOR_TEMP = "color_temp"


class _LightFeature(enum.IntFlag):
    EFFECT = 4
    TRANSITION = 32
    FLASH = 8


class _LightEntity:
    hass = None

    def async_write_ha_state(self):
        pass

    def async_on_remove(self, cb):
        return cb


_LIGHT_ATTRS = dict(
    ATTR_BRIGHTNESS="brightness",
    ATTR_COLOR_MODE="color_mode",
    ATTR_COLOR_TEMP_KELVIN="color_temp_kelvin",
    ATTR_EFFECT="effect",
    ATTR_FLASH="flash",
    ATTR_RGB_COLOR="rgb_color",
    ATTR_TRANSITION="transition",
    EFFECT_OFF="off",
    ColorMode=_ColorMode,
    LightEntity=_LightEntity,
    LightEntityFeature=_LightFeature,
)
_mod("homeassistant.components.light", **_LIGHT_ATTRS)
_mod(
    "homeassistant.components.light.const",
    ColorMode=_ColorMode,
    LightEntityFeature=_LightFeature,
)
_mod("homeassistant.components.bluetooth", BluetoothServiceInfo=object)
sys.modules["homeassistant.components"].bluetooth = sys.modules[
    "homeassistant.components.bluetooth"
]


def _async_redact_data(data, keys):
    if isinstance(data, dict):
        return {
            k: ("**REDACTED**" if k in keys else _async_redact_data(v, keys))
            for k, v in data.items()
        }
    if isinstance(data, list):
        return [_async_redact_data(v, keys) for v in data]
    return data


_mod(
    "homeassistant.components.diagnostics",
    async_redact_data=_async_redact_data,
)
_mod(
    "homeassistant.components.websocket_api",
    websocket_command=lambda schema: (lambda fn: fn),
)
_mod(
    "homeassistant.components.websocket_api.connection",
    ActiveConnection=object,
)
_mod(
    "homeassistant.components.websocket_api.decorators",
    async_response=lambda fn: fn,
    require_admin=lambda fn: fn,
    websocket_command=lambda schema: (lambda fn: fn),
)
class _ConfigFlow:
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__()


_mod(
    "homeassistant.config_entries",
    SOURCE_RECONFIGURE="reconfigure",
    ConfigEntry=object,
    ConfigFlow=_ConfigFlow,
    ConfigFlowResult=dict,
    OptionsFlowWithReload=type("OptionsFlowWithReload", (), {}),
    ConfigEntryState=enum.StrEnum("ConfigEntryState", {"LOADED": "loaded"}),
)
_mod(
    "homeassistant.const",
    CONF_ADDRESS="address",
    Platform=enum.StrEnum("Platform", {"LIGHT": "light"}),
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
        for cb in list(self._listeners):
            cb()

    def async_add_listener(self, cb):
        self._listeners.append(cb)
        return lambda: self._listeners.remove(cb)


class _CoordinatorEntity:
    def __init__(self, coordinator=None):
        self.coordinator = coordinator
        self.hass = getattr(coordinator, "hass", None)

    def __class_getitem__(cls, item):
        return cls

    @property
    def available(self):
        return True

    def async_write_ha_state(self):
        pass

    def async_on_remove(self, cb):
        return cb


_mod(
    "homeassistant.helpers.update_coordinator",
    DataUpdateCoordinator=_DataUpdateCoordinator,
    CoordinatorEntity=_CoordinatorEntity,
    UpdateFailed=type("UpdateFailed", (Exception,), {}),
)
_issues = []
_mod(
    "homeassistant.helpers.issue_registry",
    async_create_issue=lambda hass, domain, key, **kw: _issues.append(key),
    async_delete_issue=lambda hass, domain, key: None,
    IssueSeverity=enum.StrEnum("IssueSeverity", {"WARNING": "warning", "ERROR": "error"}),
)


class _DeviceInfo(dict):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


_mod("homeassistant.helpers.device_registry", DeviceInfo=_DeviceInfo)
_mod(
    "homeassistant.helpers.event",
    async_call_later=lambda hass, delay, cb: (lambda: None),
    async_track_time_interval=lambda hass, cb, interval: (lambda: None),
)
_mod(
    "homeassistant.helpers.restore_state",
    ExtraStoredData=object,
    RestoreEntity=type("RestoreEntity", (), {}),
)
_mod("homeassistant.helpers.entity_platform", AddEntitiesCallback=object)
_mod(
    "homeassistant.helpers.config_validation",
    byte=lambda v: v,
    positive_int=lambda v: int(v),
)
_mod(
    "homeassistant.helpers.service",
    async_register_platform_entity_service=lambda *a, **k: None,
)
_mod(
    "homeassistant.helpers.entity_registry",
    async_get=lambda hass: None,
    async_entries_for_config_entry=lambda reg, entry_id: [],
)
_mod("homeassistant.helpers.aiohttp_client", async_get_clientsession=lambda hass: None)
_mod("homeassistant.util.dt", utcnow=lambda: None)
_mod("homeassistant.helpers.typing", VolDictType=dict, ConfigType=dict)
_mod(
    "homeassistant.loader",
    async_get_integration=lambda hass, domain: None,
)

# --- voluptuous stub (schema objects only; validation not under test) ---
class _VolKey:
    def __init__(self, key, default=None, description=None):
        self.key = key
        self.default = default
        self.description = description

    def __hash__(self):
        return hash(self.key)

    def __eq__(self, other):
        return isinstance(other, _VolKey) and other.key == self.key


class _VolInvalid(Exception):
    pass


_vol = _mod(
    "voluptuous",
    Optional=lambda key, default=None, description=None: _VolKey(key, default, description),
    Required=lambda key, default=None, description=None: _VolKey(key, default, description),
    In=lambda options: options,
    Schema=lambda schema: schema,
    All=lambda *a: a[-1] if a else None,
    Any=lambda *a: a[0] if a else None,
    Coerce=lambda fn: fn,
    Range=lambda **kw: (lambda v: v),
    Length=lambda **kw: (lambda v: v),
    ExactSequence=lambda seq: seq,
    NotIn=lambda values: (lambda v: v),
    Invalid=_VolInvalid,
)

# --- govee-local-api stub ---
class _FakeMessage:
    command = "fake"


_mod(
    "govee_local_api",
    GoveeController=type("GoveeController", (), {}),
    GoveeDevice=object,
)
_mod(
    "govee_local_api.light_capabilities",
    GOVEE_LIGHT_CAPABILITIES={
        "H619C": SimpleNamespace(
            features=0x1F, segments_count=10, temperature_range=(2000, 9000)
        )
    },
)
_mod(
    "govee_local_api.message",
    DevStatusMessage=type("DevStatusMessage", (_FakeMessage,), {"command": "devStatus"}),
    PtRealMessage=type(
        "PtRealMessage",
        (_FakeMessage,),
        {
            "command": "ptReal",
            "__init__": lambda self, packets, do_checksum=False: setattr(
                self, "packets", packets
            ),
        },
    ),
)

_pkg = _mod(PKG_NAME)
_pkg.__path__ = [str(PKG)]
_pkg.GoveeBLEConfigEntry = object

# const.py: real scalar values parsed from production, dummies for the rest.
_const_values = {}
for _node in ast.parse((PKG / "const.py").read_text()).body:
    _target = None
    if isinstance(_node, ast.Assign) and isinstance(_node.targets[0], ast.Name):
        _target = _node.targets[0]
    elif isinstance(_node, ast.AnnAssign) and isinstance(_node.target, ast.Name):
        _target = _node.target
    if _target is not None and _node.value is not None:
        _name = _target.id
        if _name.startswith(("CONF_", "TRANSPORT_", "CONNECTION_", "DEFAULT_")) or _name in (
            "DOMAIN",
            "CLOUD_UNIQUE_ID",
            "EFFECT_CATEGORIES",
        ):
            try:
                _const_values[_name] = ast.literal_eval(_node.value)
            except (ValueError, SyntaxError):
                pass


class _Dummy:
    def __init__(self, *args, **kwargs):
        pass


def _dummy_fn(*args, **kwargs):
    return None


_const_values.update(
    EFFECT_CATEGORIES=("scenes", "effects"),
    ModelProfile=_Dummy,
    ReadDomain=enum.StrEnum(
        "ReadDomain", {"BRIGHTNESS": "brightness", "POWER": "power", "SEGMENTS": "segments"}
    ),
    SupportQuality=enum.StrEnum("SupportQuality", {"SUPPORTED": "supported"}),
    MODEL_PROFILES={},
    APPLIANCE_MODELS=frozenset(),
    PLUG_MODELS=frozenset(),
    is_appliance_model=lambda model: False,
    always_include_custom_effects_from_options=lambda options: False,
    default_effect_categories=lambda model: (),
    effect_categories_from_options=lambda model, options: (),
    effect_families_from_options=lambda model, options: (),
    model_from_ble_name=lambda name: None,
    prefix_effect_names_from_options=lambda options: False,
    resolve_model=lambda model: model,
    supported_effect_categories=lambda model, profile=None: frozenset({"scenes"}),
    effect_category_for_content_kind=lambda kind: None,
)
_mod(f"{PKG_NAME}.const", **_const_values)

# Fill any other const names production modules import with dummies
# (catalogue/profile data is not under test here).
_IMPORTED_NAMES: dict[str, set[str]] = {}
for _path in PKG.glob("*.py"):
    for _node in ast.walk(ast.parse(_path.read_text())):
        if isinstance(_node, ast.ImportFrom) and _node.level == 1 and _node.module:
            _IMPORTED_NAMES.setdefault(_node.module, set()).update(
                alias.asname or alias.name for alias in _node.names
            )


_const_mod = sys.modules[f"{PKG_NAME}.const"]
for _attr in _IMPORTED_NAMES.get("const", ()):
    if not hasattr(_const_mod, _attr):
        setattr(
            _const_mod,
            _attr,
            _attr.lower() if _attr.isupper() else _dummy_fn,
        )


def _stub(name, **attrs):
    return _mod(f"{PKG_NAME}.{name}", **attrs)


class _DummyMeta(type):
    def __getattr__(cls, item):
        return SimpleNamespace(value=item.lower(), name=item)


def _auto_stub(module_name):
    """Stub an internal module with dummies for every name the
    production module imports from it (parsed from its AST)."""
    attrs = {
        name: _DummyMeta(name, (), {})
        for name in _IMPORTED_NAMES.get(module_name, ())
    }
    existing = sys.modules.get(f"{PKG_NAME}.{module_name}")
    if existing is not None:
        for key, value in attrs.items():
            if not hasattr(existing, key):
                setattr(existing, key, value)
        return existing
    return _stub(module_name, **attrs)


# Internal stubs for modules not under test.
_stub("lan_govee_helper", GoveeHelper=_Dummy, CONF_DOWNLOAD_SCENE_LIBRARY="download_scene_library")
_stub(
    "lan_protocol",
    GoveeBLE=SimpleNamespace(
        build_segment_packets=lambda colors, count, sku: [b"seg"] if colors else [],
    ),
)
_stub("light_commands", kelvin_to_rgb=lambda kelvin: (255, 240, 220))
_stub("lan_fade", FADE_INTERVAL=0.1, run_fade=_dummy_fn)
_stub("coordinator", GoveeBLECoordinator=_Dummy, PACKET_LOG_LIMIT=50,
      PACKET_LOG_RAW_BYTES_LIMIT=512, enforce_local_command_allowed=_dummy_fn)
_stub("coordinator_status", decode_status_frame=_dummy_fn,
      ParsedMode=enum.StrEnum("ParsedMode", {"COLOUR": "colour"}))
_stub("effect_contracts", diagnostics_release_capabilities=lambda model: {})
_stub("effect_diagnostics", empty_effect_diagnostic_snapshot=lambda: {})
_stub("h6199_calibration", WHITE_BALANCE_POSITIONS=())
_stub("video_applicability", h6199_camera_controls_state=lambda m, c: SimpleNamespace(value="x"),
      video_control_states=lambda p, c: {})
_stub("transport_label", UNKNOWN_MODEL_EXPLANATION="unknown",
      transport_label=lambda t: str(t))
_stub("advertisement", plug_advertisement_match=_dummy_fn)
_stub("ble_connection", async_validate_ble_connection=_dummy_fn)
_stub("effect_setup", get_effect_backend=lambda hass: None)
_stub("firmware_version", FirmwareVersion=_Dummy)
_stub("plug_protocol", matter_routing_decision=_dummy_fn,
      matter_same_device_in_registry=lambda *a, **k: False)
_stub("h6102_protocol", H6102_PACTS=())
_stub("schema_compat", vol=_vol)
_SENSOR_MODELS = {"H5075", "H5107"}
_stub(
    "sensor_protocol",
    PASSIVE_SENSOR_MODELS=_SENSOR_MODELS,
    sensor_model_from_ble_name=lambda name: (
        str(name).strip().upper() if str(name).strip().upper() in _SENSOR_MODELS else None
    ),
)

routing = importlib.import_module(f"{PKG_NAME}.routing")
unified = importlib.import_module(f"{PKG_NAME}.unified_routing")
lan_coord = importlib.import_module(f"{PKG_NAME}.lan_coordinator")
lan_cf = importlib.import_module(f"{PKG_NAME}.lan_config_flow")
lan_light = importlib.import_module(f"{PKG_NAME}.lan_light")
diagnostics = importlib.import_module(f"{PKG_NAME}.diagnostics")
config_flow = importlib.import_module(f"{PKG_NAME}.config_flow")

# light.py / light_services.py / effect_websocket.py: auto-stub their
# internal imports, then import the real modules.
for _name in (
    "effect_contracts", "effect_diagnostics", "effect_setup",
    "control_arbiter", "effect_backend", "effect_compiler", "effect_deployments",
    "effect_domain", "effect_runtime", "effect_scenes", "effect_selector",
    "effect_storage", "entity", "generated_protocol_adapter", "light_commands",
    "music_commands", "music_protocol", "music_semantics",
    "native_profile_controls", "native_scenes", "scenes",
    "dreamview_services", "h6099_controls",
    "effect_catalogue", "effect_limits", "effect_preview",
    "effect_template_defaults", "effect_websocket_payloads",
    "effect_websocket_schema",
):
    _auto_stub(_name)
# Specific values light.py needs at import/class level.
sys.modules[f"{PKG_NAME}.control_arbiter"].ControlIntent = enum.StrEnum(
    "ControlIntent", {"USER": "user", "PREVIEW": "preview"}
)
sys.modules[f"{PKG_NAME}.effect_domain"].EffectValidationError = type(
    "EffectValidationError", (ValueError,), {}
)
sys.modules[f"{PKG_NAME}.effect_selector"].normalise_effect_name = (
    lambda name: str(name).strip().lower()
)
sys.modules[f"{PKG_NAME}.scenes"].MODEL_SCENES = {}
sys.modules[f"{PKG_NAME}.effect_limits"].MAX_EDITOR_DEVICES = 100
sys.modules[f"{PKG_NAME}.effect_limits"].MAX_SCENE_CATALOGUE_ENTRIES = 100
sys.modules[f"{PKG_NAME}.entity"].GoveeBLEEntity = _CoordinatorEntity
_ws_schema = sys.modules[f"{PKG_NAME}.effect_websocket_schema"]
for _attr in list(vars(_ws_schema)):
    if _attr.startswith("WS_"):
        setattr(_ws_schema, _attr, _attr.lower())
    elif _attr.isupper():
        setattr(_ws_schema, _attr, object)
_REAL_MODULES = {
    "const", "routing", "unified_routing", "lan_coordinator",
    "lan_config_flow", "lan_light", "lan_coordinator_base",
    "lan_capabilities", "diagnostics", "config_flow", "light",
    "light_services", "effect_websocket",
}
for _fname in ("light.py", "light_services.py", "effect_websocket.py"):
    for _node in ast.walk(ast.parse((PKG / _fname).read_text())):
        if (
            isinstance(_node, ast.ImportFrom)
            and _node.level == 1
            and _node.module
            and _node.module not in _REAL_MODULES
        ):
            _auto_stub(_node.module)
light = importlib.import_module(f"{PKG_NAME}.light")
effect_websocket = importlib.import_module(f"{PKG_NAME}.effect_websocket")


class FakeDevice:
    def __init__(self, ip, fingerprint, sku="H619C"):
        self.ip = ip
        self.fingerprint = fingerprint
        self.sku = sku
        self.on = False
        self.brightness = 50
        self.rgb_color = (1, 2, 3)
        self.temperature_color = 0
        self.calls = []
        self.update_callback = None

    def set_update_callback(self, cb):
        self.update_callback = cb

    def turn_on(self):
        self.calls.append("turn_on")

    def turn_off(self):
        self.calls.append("turn_off")

    def set_brightness(self, pct):
        self.calls.append(("brightness", pct))

    def set_rgb_color(self, r, g, b):
        self.calls.append(("rgb", r, g, b))

    def set_temperature(self, kelvin):
        self.calls.append(("kelvin", kelvin))


class FakeController:
    def __init__(self):
        self._transports = [object()]
        self.sent = []
        self.queue = []

    def add_device_to_discovery_queue(self, ip):
        self.queue.append(ip)
        return True

    def remove_device_from_discovery_queue(self, ip):
        if ip in self.queue:
            self.queue.remove(ip)

    def remove_device(self, device):
        pass

    def _send_message(self, message, device):
        self.sent.append((message.command, device.fingerprint))


def fake_hass():
    return SimpleNamespace(data={}, config=SimpleNamespace(config_dir="/tmp"))


def make_lan(hass, ip="192.0.2.10", sku="H619C", unique_id="AABBCCDDEEFF",
             expected="AA:BB:CC:DD:EE:FF"):
    coord = lan_coord.GoveeLANCoordinator(hass, ip, sku, unique_id, expected)
    hub = lan_coord._LanHub(FakeController())
    hub.register(coord)
    coord._hub = hub
    coord.controller = hub.controller
    return coord, hub


class T1LanIdentityTests(unittest.TestCase):
    def test_wrong_device_at_configured_ip_refused_zero_writes(self):
        hass = fake_hass()
        coord, hub = make_lan(hass)
        wrong = FakeDevice("192.0.2.10", "11:22:33:44:55:66")
        self.assertFalse(hub.on_discovered(wrong, True))
        self.assertIsNone(coord.device)
        self.assertTrue(coord.identity_mismatch)
        with self.assertRaises(routing.RouteCommandError) as ctx:
            run(coord.async_turn_on())
        self.assertIs(
            ctx.exception.outcome, routing.CommandOutcome.DEFINITELY_NOT_SENT
        )
        self.assertEqual(wrong.calls, [])
        self.assertEqual(hub.controller.sent, [])

    def test_verified_device_moving_ip_is_followed(self):
        hass = fake_hass()
        coord, hub = make_lan(hass)
        moved = FakeDevice("192.0.2.99", "AA:BB:CC:DD:EE:FF")
        self.assertTrue(hub.on_discovered(moved, True))
        self.assertIs(coord.device, moved)
        self.assertEqual(coord.ip, "192.0.2.99")
        run(coord.async_turn_on())
        self.assertEqual(moved.calls, ["turn_on"])

    def test_same_sku_different_device_refused(self):
        hass = fake_hass()
        coord, hub = make_lan(hass)
        other = FakeDevice("192.0.2.10", "AA:BB:CC:DD:EE:00", sku="H619C")
        self.assertFalse(hub.on_discovered(other, True))
        self.assertIsNone(coord.device)

    def test_two_entries_same_ip_bind_by_fingerprint_not_overwrite(self):
        hass = fake_hass()
        coord_a, hub = make_lan(hass)
        coord_b = lan_coord.GoveeLANCoordinator(
            hass, "192.0.2.10", "H619C", "112233445566", "11:22:33:44:55:66"
        )
        hub.register(coord_b)
        coord_b._hub = hub
        coord_b.controller = hub.controller
        self.assertEqual(len(hub.all_coordinators), 2)
        dev_b = FakeDevice("192.0.2.10", "11:22:33:44:55:66")
        self.assertTrue(hub.on_discovered(dev_b, True))
        self.assertIs(coord_b.device, dev_b)
        self.assertIsNone(coord_a.device)
        dev_a = FakeDevice("192.0.2.10", "AA:BB:CC:DD:EE:FF")
        self.assertTrue(hub.on_discovered(dev_a, True))
        self.assertIs(coord_a.device, dev_a)

    def test_rebind_mismatch_clears_callback_and_refuses(self):
        hass = fake_hass()
        coord, hub = make_lan(hass)
        good = FakeDevice("192.0.2.10", "AA:BB:CC:DD:EE:FF")
        self.assertTrue(hub.on_discovered(good, True))
        self.assertIsNotNone(good.update_callback)
        wrong = FakeDevice("192.0.2.10", "99:99:99:99:99:99")
        self.assertFalse(hub.on_discovered(wrong, True))
        self.assertIsNone(good.update_callback)
        self.assertIsNone(coord.device)
        with self.assertRaises(routing.RouteCommandError):
            run(coord.async_turn_off())
        self.assertEqual(wrong.calls, [])

    def test_manual_unverified_pins_then_refuses_different_device(self):
        hass = fake_hass()
        captured = []
        coord = lan_coord.GoveeLANCoordinator(
            hass, "192.0.2.10", "H619C", "lan_192_0_2_10", None,
            on_identity_captured=captured.append,
        )
        hub = lan_coord._LanHub(FakeController())
        hub.register(coord)
        coord._hub = hub
        coord.controller = hub.controller
        self.assertFalse(coord.identity_verified)
        self.assertIsNone(coord.identity.verified_id)
        dev = FakeDevice("192.0.2.10", "AA:BB:CC:DD:EE:FF")
        self.assertTrue(hub.on_discovered(dev, True))
        self.assertEqual(captured, ["AA:BB:CC:DD:EE:FF"])
        self.assertTrue(coord.identity_verified)
        other = FakeDevice("192.0.2.10", "11:22:33:44:55:66")
        self.assertFalse(hub.on_discovered(other, True))
        self.assertEqual(other.calls, [])

    def test_two_unverified_entries_same_ip_ambiguous_no_bind(self):
        hass = fake_hass()
        coords = []
        hub = lan_coord._LanHub(FakeController())
        for uid in ("lan_192_0_2_10", "lan_192_0_2_10_b"):
            coord = lan_coord.GoveeLANCoordinator(
                hass, "192.0.2.10", "H619C", uid, None
            )
            hub.register(coord)
            coord._hub = hub
            coord.controller = hub.controller
            coords.append(coord)
        dev = FakeDevice("192.0.2.10", "AA:BB:CC:DD:EE:FF")
        self.assertFalse(hub.on_discovered(dev, True))
        self.assertTrue(all(c.device is None for c in coords))


class T2ManualIdentityTests(unittest.TestCase):
    def test_manual_lan_identity_is_lan_unverified_not_bluetooth(self):
        identity = routing.local_identity(
            "lan_192_0_2_10",
            {"lan_ip": "192.0.2.10", "lan_device_id": "", "lan_sku": "H619C"},
        )
        self.assertEqual(identity.source, "lan")
        self.assertIsNone(identity.verified_id)
        self.assertEqual(
            routing.identity_key(identity), "lan:LAN1920210"
        )

    def test_manual_cloud_only_refuses_lan_write_zero_packets(self):
        hass = fake_hass()
        registry = unified.get_registry(hass)
        identity = routing.local_identity(
            "lan_192_0_2_10",
            {"lan_ip": "192.0.2.10", "lan_device_id": "", "lan_sku": "H619C"},
        )
        registry.register_local(
            "entry1", identity, routing.Route.LAN, preference="cloud_only"
        )
        coord = lan_coord.GoveeLANCoordinator(
            hass, "192.0.2.10", "H619C", "lan_192_0_2_10", None
        )
        hub = lan_coord._LanHub(FakeController())
        hub.register(coord)
        coord._hub = hub
        coord.controller = hub.controller
        # Bind directly without identity capture so it stays manual.
        dev = FakeDevice("192.0.2.10", "AA:BB:CC:DD:EE:FF")
        coord.device = dev
        coord._pinned_device_id = dev.fingerprint
        with self.assertRaises(routing.RouteCommandError):
            run(coord.async_turn_on())
        with self.assertRaises(routing.RouteCommandError):
            run(coord.async_set_segment_colors({0: (255, 0, 0)}))
        with self.assertRaises(routing.RouteCommandError):
            run(coord.async_set_rgb_color(1, 2, 3))
        self.assertEqual(dev.calls, [])
        self.assertEqual(hub.controller.sent, [])

    def test_manual_setup_captures_reported_identity_and_validates(self):
        self.assertTrue(lan_cf._valid_manual_ip("192.0.2.10"))
        self.assertFalse(lan_cf._valid_manual_ip("not-an-ip"))
        self.assertFalse(lan_cf._valid_manual_ip("999.0.0.1"))
        self.assertTrue(lan_cf._valid_manual_sku("h619c"))
        self.assertFalse(lan_cf._valid_manual_sku("banana"))

        async def fake_probe(hass, ip, connect_timeout=5.0):
            return FakeDevice(ip, "AA:BB:CC:DD:EE:FF", sku="H619C")

        original = lan_coord.GoveeLANCoordinator.async_probe_device
        lan_coord.GoveeLANCoordinator.async_probe_device = staticmethod(fake_probe)
        try:
            created = {}

            class Flow:
                hass = fake_hass()
                _lan_discovered = {"x": object()}

                async def async_set_unique_id(self, uid, raise_on_progress=False):
                    created["unique_id"] = uid

                def _abort_if_unique_id_configured(self):
                    pass

                def async_create_entry(self, title, data):
                    created.update(title=title, data=data)
                    return created

                def async_show_form(self, **kw):
                    return kw

            result = run(
                lan_cf.async_step_lan(
                    Flow(), {"lan_ip": "192.0.2.10", "lan_sku": "H619C"}
                )
            )
            self.assertEqual(result["data"]["lan_device_id"], "AA:BB:CC:DD:EE:FF")
            self.assertEqual(result["unique_id"], "AABBCCDDEEFF")
            # SKU mismatch with answering device is refused.
            result = run(
                lan_cf.async_step_lan(
                    Flow(), {"lan_ip": "192.0.2.10", "lan_sku": "H6001"}
                )
            )
            self.assertEqual(result["errors"]["base"], "lan_model_mismatch")
            # Invalid IP/SKU refused before probing.
            result = run(
                lan_cf.async_step_lan(
                    Flow(), {"lan_ip": "banana", "lan_sku": "H619C"}
                )
            )
            self.assertEqual(result["errors"]["base"], "invalid_lan_address")
        finally:
            lan_coord.GoveeLANCoordinator.async_probe_device = original


def _func_source(path, name):
    text = (PKG / path).read_text()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return ast.get_source_segment(text, node)
    raise AssertionError(f"{name} not found in {path}")


class T3CloudOnlyBoundaryTests(unittest.TestCase):
    def test_preview_and_write_boundary_enforce(self):
        self.assertIn(
            "_enforce_not_cloud_only",
            _func_source("coordinator.py", "async_preview_write"),
        )
        write_packet = _func_source("coordinator.py", "_async_write_packet")
        # Guard at entry and again immediately before the GATT write.
        self.assertGreaterEqual(write_packet.count("_enforce_not_cloud_only"), 2)
        self.assertIn(
            "_enforce_not_cloud_only",
            _func_source("coordinator_segments.py", "async_set_segment_kelvin"),
        )
        self.assertIn(
            "_enforce_not_cloud_only",
            _func_source("light_services.py", "async_set_segment_color_temp"),
        )

    def test_enforce_helper_refuses_cloud_only_zero_writes(self):
        # Real production helper, AST-extracted from coordinator.py
        # (the full BLE coordinator needs the catalogue machinery),
        # running against the real registry/routing.
        tree = ast.parse((PKG / "coordinator.py").read_text())
        fn = next(
            node for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "enforce_local_command_allowed"
        )
        namespace = {"Any": object}
        module = ast.Module(
            body=[
                ast.ImportFrom(
                    module="__future__",
                    names=[ast.alias(name="annotations")],
                    level=0,
                ),
                fn,
            ],
            type_ignores=[],
        )
        ast.fix_missing_locations(module)
        # Relative imports inside the helper resolve against gct.
        namespace["__package__"] = PKG_NAME
        exec(compile(module, "coordinator_extract", "exec"), namespace)
        hass = fake_hass()
        registry = unified.get_registry(hass)
        identity = routing.DeviceIdentity(
            source="bluetooth", identifier="11:22:33:44:55:66"
        )
        registry.register_local(
            "ble1", identity, routing.Route.BLUETOOTH,
            preference="cloud_only",
        )
        with self.assertRaises(routing.RouteCommandError) as ctx:
            namespace["enforce_local_command_allowed"](
                hass, "11:22:33:44:55:66", "effect preview"
            )
        self.assertIs(
            ctx.exception.outcome, routing.CommandOutcome.DEFINITELY_NOT_SENT
        )

    def test_segment_service_guard_runs_before_any_write(self):
        light_services = importlib.import_module(f"{PKG_NAME}.light_services")
        calls = []

        class FakeCoordinator:
            profile = SimpleNamespace(
                supports_segments=True,
                supports_color_temperature=True,
                supports_segment_color_temperature=True,
            )
            model = "H619C"

            def _enforce_not_cloud_only(self, feature):
                calls.append(feature)
                raise routing.RouteCommandError(
                    routing.CommandOutcome.DEFINITELY_NOT_SENT,
                    "Cloud only",
                )

        class Entity(light_services._GoveeLightServicesMixin):
            coordinator = FakeCoordinator()

            def _require_support(self, service, *, supported):
                calls.append(("support", service))

        with self.assertRaises(routing.RouteCommandError):
            run(Entity().async_set_segment_color_temp([1], 3000))
        # Guard first; support check / preview supersede / writes never ran.
        self.assertEqual(len(calls), 1)


class T4LightSemanticsTests(unittest.TestCase):
    def test_brightness_zero_is_off_not_on_at_one_percent(self):
        command = light._light_command(True, {"brightness": 0})
        self.assertIs(command.power, False)
        self.assertEqual(command.operation.name, "light_turn_off")
        self.assertIsNone(command.brightness_pct)
        self.assertEqual(command.confirmed_state, {"powerSwitch": 0})

    def test_brightness_one_stays_on(self):
        command = light._light_command(True, {"brightness": 1})
        self.assertIs(command.power, True)
        self.assertEqual(command.brightness_pct, 1)

    def test_turn_off_with_colour_does_not_error_or_expect_colour(self):
        command = light._light_command(
            False, {"rgb_color": (255, 0, 0), "brightness": 128}
        )
        self.assertIs(command.power, False)
        self.assertIsNone(command.rgb)
        self.assertEqual(command.confirmed_state, {"powerSwitch": 0})
        self.assertTrue(
            light._whole_light_command_supported(
                command,
                modes={_ColorMode.RGB},
                effect_supported=lambda effect: False,
            )
        )

    def test_rgb_plus_kelvin_resolves_to_kelvin(self):
        command = light._light_command(
            True, {"rgb_color": (255, 0, 0), "color_temp_kelvin": 3000}
        )
        self.assertIsNone(command.rgb)
        self.assertEqual(command.kelvin, 3000)
        self.assertTrue(
            light._whole_light_command_supported(
                command,
                modes={_ColorMode.RGB, _ColorMode.COLOR_TEMP},
                effect_supported=lambda effect: False,
            )
        )

    def test_transition_and_flash_not_silently_dropped(self):
        transition = light._light_command(True, {"transition": 2.5})
        self.assertEqual(transition.transition, 2.5)
        self.assertFalse(
            light._whole_light_command_supported(
                transition,
                modes={_ColorMode.RGB},
                effect_supported=lambda effect: False,
            )
        )
        self.assertTrue(
            light._whole_light_command_supported(
                transition,
                modes={_ColorMode.RGB},
                effect_supported=lambda effect: False,
                allow_transition=True,
            )
        )
        flash = light._light_command(True, {"flash": "short"})
        self.assertEqual(flash.flash, "short")
        self.assertFalse(
            light._whole_light_command_supported(
                flash,
                modes={_ColorMode.RGB},
                effect_supported=lambda effect: False,
                allow_transition=True,
            )
        )


class T5LanTruthfulOutcomeTests(unittest.TestCase):
    def test_unknown_effect_raises_definitely_not_sent(self):
        hass = fake_hass()
        coord, hub = make_lan(hass)
        coord._scenes_data = {"scene": {"ptreal_cmds": []}}
        coord._effect_map = {"Known": "scene"}
        with self.assertRaises(routing.RouteCommandError) as ctx:
            run(coord.async_apply_effect("Nope"))
        self.assertIs(
            ctx.exception.outcome, routing.CommandOutcome.DEFINITELY_NOT_SENT
        )
        self.assertEqual(hub.controller.sent, [])

    def test_effect_map_not_loaded_raises(self):
        hass = fake_hass()
        coord, _hub = make_lan(hass)
        with self.assertRaises(routing.RouteCommandError):
            run(coord.async_apply_effect("Anything"))

    def test_missing_transport_raises_not_silent_drop(self):
        hass = fake_hass()
        coord, hub = make_lan(hass)
        dev = FakeDevice("192.0.2.10", "AA:BB:CC:DD:EE:FF")
        self.assertTrue(hub.on_discovered(dev, True))
        hub.controller._transports = []
        with self.assertRaises(routing.RouteCommandError) as ctx:
            run(coord.async_set_segment_colors({0: (255, 0, 0)}))
        self.assertIs(
            ctx.exception.outcome, routing.CommandOutcome.DEFINITELY_NOT_SENT
        )

    def _lan_entity(self, hub_coord):
        entry = SimpleNamespace(
            data={"lan_sku": "H619C"}, options={}, unique_id="AABBCCDDEEFF"
        )
        entity = lan_light.GoveeLight(hub_coord, entry)
        entity.hass = fake_hass()
        return entity

    def _fake_hub(self, **overrides):
        hub = SimpleNamespace(
            unique_device_id="AABBCCDDEEFF",
            supported_color_modes={_ColorMode.RGB, _ColorMode.COLOR_TEMP},
            min_color_temp_kelvin=2000,
            max_color_temp_kelvin=9000,
            segment_count=0,
            is_known_model=True,
            is_on=False,
            calls=[],
        )
        for key, value in overrides.items():
            setattr(hub, key, value)
        return hub

    def test_lan_light_failure_raises_and_rolls_back(self):
        async def failing_turn_on():
            raise RuntimeError("udp exploded")

        hub = self._fake_hub(async_turn_on=failing_turn_on)
        entity = self._lan_entity(hub)
        entity._attr_is_on = False
        with self.assertRaises(_HomeAssistantError):
            run(entity.async_turn_on())
        self.assertFalse(entity._attr_is_on)

    def test_lan_light_turn_off_failure_does_not_invent_off(self):
        async def failing_turn_off():
            raise RuntimeError("udp exploded")

        hub = self._fake_hub(async_turn_off=failing_turn_off, is_on=True)
        entity = self._lan_entity(hub)
        entity._attr_is_on = True
        with self.assertRaises(_HomeAssistantError):
            run(entity.async_turn_off())
        self.assertTrue(entity._attr_is_on)

    def test_lan_brightness_min_one_percent(self):
        # F2: HA brightness 1 is on/dimmest, never 0% on the wire
        # (WLAN guide range 1-100; cloud rule reused).
        hass = fake_hass()
        coord, hub = make_lan(hass)
        dev = FakeDevice("192.0.2.10", "AA:BB:CC:DD:EE:FF")
        self.assertTrue(hub.on_discovered(dev, True))
        for ha, percent in ((1, 1), (2, 1), (3, 1), (128, 50),
                            (254, 100), (255, 100)):
            run(coord.async_set_brightness(ha))
            self.assertEqual(dev.calls[-1], ("brightness", percent), ha)
            self.assertEqual(coord.brightness_raw, percent, ha)

    def test_lan_light_color_temp_turn_on_sends_kelvin(self):
        # F1: direct-LAN colour-temperature turn-on crashed with
        # AttributeError (GoveeBLE.kelvin_to_rgb does not exist).
        calls = []

        async def turn_on():
            calls.append("on")

        async def set_color_temp(kelvin, verify=True):
            calls.append(("kelvin", kelvin))

        async def set_rgb(r, g, b, verify=True):
            calls.append(("rgb", r, g, b))

        hub = self._fake_hub(
            async_turn_on=turn_on,
            async_set_color_temp=set_color_temp,
            async_set_rgb_color=set_rgb,
        )
        entity = self._lan_entity(hub)
        entity._attr_is_on = False
        run(entity.async_turn_on(color_temp_kelvin=4000))
        self.assertIn(("kelvin", 4000), calls)
        self.assertTrue(entity._attr_is_on)

    def test_lan_light_brightness_zero_turns_off(self):
        calls = []

        async def turn_off():
            calls.append("off")

        hub = self._fake_hub(async_turn_off=turn_off, is_on=True)
        entity = self._lan_entity(hub)
        entity._attr_is_on = True
        run(entity.async_turn_on(brightness=0))
        self.assertEqual(calls, ["off"])
        self.assertFalse(entity._attr_is_on)


class T6DiagnosticsTests(unittest.TestCase):
    def test_options_maps_and_identifiers_fully_redacted(self):
        cloud_id = "AA:BB:CC:DD:EE:FF:00:11"
        ble_mac = "11:22:33:44:55:66"
        entry = SimpleNamespace(
            entry_id="entry-secret-id",
            unique_id="govee_cloud_unique",
            data={"transport": "cloud", "api_key": "super-secret-key"},
            options={
                "verified_device_links": {cloud_id: ble_mac},
                "device_connection_preferences": {cloud_id: "cloud_only"},
                "connection_preference": "automatic",
            },
        )
        payload = diagnostics._scrubbed(
            entry,
            {
                "entry": diagnostics._redacted_entry(entry),
                "coordinator": {
                    "reason": f"failed for {cloud_id} via {ble_mac}",
                    cloud_id: {"nested": ble_mac},
                },
            },
        )
        serialized = json.dumps(payload)
        for secret in (
            cloud_id,
            ble_mac,
            "AABBCCDDEEFF0011",
            "112233445566",
            "super-secret-key",
            "entry-secret-id",
            "govee_cloud_unique",
        ):
            self.assertNotIn(secret, serialized)
        summary = payload["entry"]["routing_options_summary"]
        self.assertEqual(summary["verified_links"]["count"], 1)
        self.assertEqual(
            summary["device_preferences"]["by_preference"],
            {"cloud_only": 1},
        )


def _entry(entry_id, unique_id, title, data, options=None):
    return SimpleNamespace(
        entry_id=entry_id,
        unique_id=unique_id,
        title=title,
        data=data,
        options=options or {},
        domain="govee_connect",
    )


def _cloud_flow(devices, local_entries, options=None, merged=None):
    cloud_entry = _entry(
        "cloud-entry", "govee_cloud", "Cloud",
        {"transport": "cloud"}, options or {},
    )
    cloud_entry.runtime_data = SimpleNamespace(
        account_devices=devices,
        merged_devices=merged or {},
    )
    all_entries = [cloud_entry, *local_entries]
    flow = SimpleNamespace(
        config_entry=cloud_entry,
        hass=SimpleNamespace(
            config_entries=SimpleNamespace(
                async_entries=lambda domain: list(all_entries)
            )
        ),
    )
    return flow


def _device(device_id="CLOUD1", sku="H619C", name="Strip"):
    return SimpleNamespace(device=device_id, sku=sku, name=name)


class T7LinkFlowTests(unittest.TestCase):
    def test_unlink_field_shown_for_merged_device(self):
        local = _entry("e1", "11:22:33:44:55:66", "Strip BLE", {"model": "H619C"})
        flow = _cloud_flow(
            [_device()],
            [local],
            options={"verified_device_links": {"CLOUD1": "11:22:33:44:55:66"}},
            merged={"CLOUD1": object()},
        )
        fields = config_flow._cloud_device_option_fields(flow)
        link_fields = [
            key for key in fields if key.key.startswith("device_link__")
        ]
        self.assertEqual(len(link_fields), 1)
        self.assertEqual(link_fields[0].default, "11:22:33:44:55:66")
        # Unlinking saves an empty association.
        options, error = config_flow._merge_cloud_device_options(
            flow, {"device_link__CLOUD1": ""}
        )
        self.assertIsNone(error)
        self.assertEqual(options["verified_device_links"], {})

    def test_one_local_cannot_link_to_two_cloud_devices(self):
        local = _entry("e1", "11:22:33:44:55:66", "Strip BLE", {"model": "H619C"})
        flow = _cloud_flow(
            [_device("CLOUD1"), _device("CLOUD2")],
            [local],
            options={"verified_device_links": {"CLOUD1": "11:22:33:44:55:66"}},
        )
        # Candidate picker hides the already-claimed local for CLOUD2.
        fields = config_flow._cloud_device_option_fields(flow)
        cloud2_link = next(
            value for key, value in fields.items()
            if key.key == "device_link__CLOUD2"
        ) if any(k.key == "device_link__CLOUD2" for k in fields) else {}
        self.assertNotIn("11:22:33:44:55:66", cloud2_link)
        # And a submitted one-to-many map is refused, not saved.
        options, error = config_flow._merge_cloud_device_options(
            flow, {"device_link__CLOUD2": "11:22:33:44:55:66"}
        )
        self.assertIsNone(options)
        self.assertEqual(error, "link_conflict")
        # Stored-map parsing also drops the conflicting association.
        parsed = routing.parse_verified_links(
            {"CLOUD1": "11:22:33:44:55:66", "CLOUD2": "11:22:33:44:55:66"}
        )
        self.assertEqual(len(parsed), 1)

    def test_sensor_and_mismatch_links_refused(self):
        sensor = _entry("e1", "AA:AA:AA:AA:AA:AA", "Sensor", {"model": "H5075"})
        wrong_sku = _entry("e2", "BB:BB:BB:BB:BB:BB", "Bulb", {"model": "H6001"})
        lan_mismatch = _entry(
            "e3", "CCCCCCCCCCCC", "LAN strip",
            {"lan_ip": "192.0.2.10", "lan_device_id": "CC:CC:CC:CC:CC:CC",
             "lan_sku": "H619C"},
        )
        flow = _cloud_flow([_device()], [sensor, wrong_sku, lan_mismatch])
        fields = config_flow._cloud_device_option_fields(flow)
        link_options = next(
            value for key, value in fields.items()
            if key.key.startswith("device_link__")
        ) if any(k.key.startswith("device_link__") for k in fields) else {}
        self.assertLessEqual(set(link_options), {""})
        for unique_id in (sensor.unique_id, wrong_sku.unique_id, lan_mismatch.unique_id):
            options, error = config_flow._merge_cloud_device_options(
                flow, {"device_link__CLOUD1": unique_id}
            )
            self.assertIsNone(options)
            self.assertEqual(error, "link_mismatch")

    def test_unshown_preferences_and_links_preserved(self):
        local = _entry("e1", "11:22:33:44:55:66", "Strip BLE", {"model": "H619C"})
        flow = _cloud_flow(
            [_device("CLOUD1")],
            [local],
            options={
                "verified_device_links": {"OTHER": "99:99:99:99:99:99"},
                "device_connection_preferences": {
                    "OTHER": "local_only",
                    "CLOUD1": "cloud_only",
                },
            },
        )
        options, error = config_flow._merge_cloud_device_options(
            flow,
            {
                "device_pref__CLOUD1": "default",
                "device_link__CLOUD1": "11:22:33:44:55:66",
            },
        )
        self.assertIsNone(error)
        self.assertEqual(
            options["device_connection_preferences"], {"OTHER": "local_only"}
        )
        self.assertEqual(
            options["verified_device_links"],
            {"OTHER": "99:99:99:99:99:99", "CLOUD1": "11:22:33:44:55:66"},
        )


class H7EffectWebsocketTests(unittest.TestCase):
    def _ble_entry(self):
        coordinator = SimpleNamespace(
            model="H619C",
            profile=SimpleNamespace(segment_count=10, supports_scenes=True),
            effect_categories=(),
            async_preview_write=lambda packet: None,
            send_command=lambda packet: None,
            async_add_listener=lambda cb: (lambda: None),
        )
        entry = _entry("ble", "11:22:33:44:55:66", "Strip", {"model": "H619C"})
        entry.runtime_data = coordinator
        entry.state = effect_websocket.ConfigEntryState.LOADED
        return entry

    def test_non_ble_entries_rejected_not_crashing(self):
        self.assertTrue(
            effect_websocket._is_ble_effect_entry(self._ble_entry())
        )
        for data, runtime in (
            ({"lan_ip": "192.0.2.10", "lan_sku": "H619C"},
             SimpleNamespace(sku="H619C")),
            ({"transport": "cloud"}, SimpleNamespace(devices={})),
            ({"model": "H5086"}, SimpleNamespace(model="H5086")),
            ({"model": "H5075"}, SimpleNamespace(model="H5075")),
            ({"model": "H619C"}, None),
        ):
            entry = _entry("x", "uid", "X", data)
            entry.runtime_data = runtime
            self.assertFalse(
                effect_websocket._is_ble_effect_entry(entry), data
            )

    def test_devices_list_skips_non_ble_entries(self):
        ble = self._ble_entry()
        lan = _entry("lan", "lan_192_0_2_10", "LAN", {"lan_ip": "192.0.2.10"})
        lan.runtime_data = SimpleNamespace(sku="H619C")
        lan.state = effect_websocket.ConfigEntryState.LOADED
        cloud = _entry("cloud", "govee_cloud", "Cloud", {"transport": "cloud"})
        cloud.runtime_data = SimpleNamespace(devices={})
        cloud.state = effect_websocket.ConfigEntryState.LOADED
        hass = SimpleNamespace(
            data={},
            config_entries=SimpleNamespace(
                async_entries=lambda domain: [lan, cloud, ble]
            ),
        )
        sent = {}
        connection = SimpleNamespace(
            send_result=lambda msg_id, payload: sent.update(payload),
            send_error=lambda *a: sent.update(error=a),
        )
        # Backend/device payload are stubbed at the boundary; the
        # filter under test is the real handler's.
        original_backend = effect_websocket._backend
        original_payload = effect_websocket._device_payload
        effect_websocket._backend = lambda hass: object()
        effect_websocket._device_payload = (
            lambda hass, backend, entry: {"entry_id": entry.entry_id}
        )
        try:
            run(
                effect_websocket.ws_editor_devices(
                    hass, connection, {"id": 1}
                )
            )
        finally:
            effect_websocket._backend = original_backend
            effect_websocket._device_payload = original_payload
        self.assertEqual(sent["devices"], [{"entry_id": "ble"}])


class MSeriesTests(unittest.TestCase):
    def test_router_probes_adapter_once_per_attempt(self):
        probes = {"available": 0, "supports": 0}

        def available():
            probes["available"] += 1
            return True

        def supports(command):
            probes["supports"] += 1
            return True

        async def execute(command):
            return routing.CommandOutcome.SENT_UNCONFIRMED

        adapter = routing.TransportAdapter(
            route=routing.Route.LAN,
            execute=execute,
            available=available,
            supports=supports,
        )
        router = routing.UnifiedDeviceRouter(key="test")
        command = routing.RoutedCommand(
            operation=routing.Operation("light_turn_on"),
            power=True,
        )
        result = run(router.async_execute(command, [adapter]))
        self.assertIs(
            result.outcome, routing.CommandOutcome.SENT_UNCONFIRMED
        )
        self.assertEqual(probes, {"available": 1, "supports": 1})

    def test_expectation_does_not_overwrite_confirmed_report(self):
        confirmed = routing.StateObservation(
            value=0, observed_at=100.0, source=routing.Route.CLOUD,
            confirmed=True, command_generation=3,
        )
        expectation = routing.StateObservation(
            value=1, observed_at=101.0, source=routing.Route.LAN,
            expectation=True, command_generation=3,
        )
        result = routing.merge_state(confirmed, expectation)
        self.assertFalse(result.accepted_incoming)
        self.assertEqual(result.observation.value, 0)

    def test_unregister_local_drops_adapters_and_preference(self):
        hass = fake_hass()
        registry = unified.get_registry(hass)
        identity = routing.DeviceIdentity(
            source="bluetooth", identifier="11:22:33:44:55:66"
        )
        registry.register_local(
            "ble1", identity, routing.Route.BLUETOOTH,
            preference="cloud_only",
        )

        async def execute(command):
            return routing.CommandOutcome.SENT_UNCONFIRMED

        adapter = unified.local_adapter(
            routing.Route.BLUETOOTH, execute, supports=True,
            source_id=("ble-light", identity.identifier),
        )
        registry.register_local_adapter(identity, adapter)
        self.assertEqual(len(registry.local_adapters_for(identity)), 1)
        registry.unregister_local("ble1")
        self.assertEqual(registry.local_adapters_for(identity), [])
        self.assertIs(
            registry.preference_for_local(identity),
            routing.ConnectionPreference.AUTOMATIC,
        )

    def test_cloud_route_usable_requires_capability_and_health(self):
        hass = fake_hass()
        registry = unified.get_registry(hass)
        identity = routing.DeviceIdentity(
            source="lan", identifier="AA:BB:CC:DD:EE:FF",
            verified_id="AA:BB:CC:DD:EE:FF",
        )
        device = SimpleNamespace(online=True, capabilities=[])
        router = routing.UnifiedDeviceRouter(
            key=routing.identity_key(identity),
            preference=routing.ConnectionPreference.CLOUD_ONLY,
            merged=True,
        )
        coordinator = SimpleNamespace(
            merged_for_local=lambda ident: (device, router),
            async_execute_cloud_command=lambda d, c: None,
            cloud_supports=lambda d, c: True,
        )
        registry.cloud_coordinator = coordinator
        self.assertFalse(registry.cloud_route_usable(identity))
        device.capabilities = [SimpleNamespace(instance="powerSwitch")]
        self.assertTrue(registry.cloud_route_usable(identity))
        router.selector.record_failure(
            routing.Route.CLOUD, now=__import__("time").monotonic()
        )
        self.assertFalse(registry.cloud_route_usable(identity))


if __name__ == "__main__":
    unittest.main()
