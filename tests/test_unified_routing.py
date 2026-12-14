"""Unified production routing tests.

Production coordinators/entities/adapters with fake transports:
cloud coordinator + cloud entities + switch/appliance entities +
registry dispatch, offline with Home Assistant stubbed.  No hardware
claim is made.

Run: python3 -m unittest tests.test_unified_routing -v
"""

from __future__ import annotations

import ast
import asyncio
import enum
import importlib
import pathlib
import sys
import time
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def _mod(name, **attrs):
    module = sys.modules.get(name)
    if module is None:
        module = types.ModuleType(name)
        sys.modules[name] = module
    for key, value in attrs.items():
        # Force: earlier test modules stub some of these names with
        # thinner doubles; already-imported modules keep their own
        # references, so replacing the stub cannot break them.
        setattr(module, key, value)
    return module


class _BleakError(Exception):
    pass


_mod("bleak", BleakClient=type("BleakClient", (), {}), BleakError=_BleakError)
_mod("bleak.exc", BleakError=_BleakError)
_mod("bleak_retry_connector", establish_connection=None)
for _name in ("homeassistant", "homeassistant.components", "homeassistant.helpers"):
    _mod(_name).__path__ = []
_mod(
    "homeassistant.core",
    CALLBACK_TYPE=object,
    callback=lambda fn: fn,
    HomeAssistant=object,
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
_mod(
    "homeassistant.helpers.entity_platform", AddEntitiesCallback=object
)
_mod("homeassistant.config_entries", ConfigEntry=object)


class _UpdateFailed(Exception):
    pass


class _DataUpdateCoordinator:
    def __init__(self, hass, logger, name=None, update_interval=None):
        self.hass = hass
        self.data = None
        self.last_update_success = True
        self.update_interval = update_interval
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

    async def async_shutdown(self):
        pass


class _CoordinatorEntity:
    def __init__(self, coordinator):
        self.coordinator = coordinator
        self.hass = getattr(coordinator, "hass", None)

    def __class_getitem__(cls, item):
        return cls

    @property
    def available(self):
        return True


_mod(
    "homeassistant.helpers.update_coordinator",
    DataUpdateCoordinator=_DataUpdateCoordinator,
    CoordinatorEntity=_CoordinatorEntity,
    UpdateFailed=_UpdateFailed,
)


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
    ATTR_COLOR_TEMP_KELVIN="color_temp_kelvin",
    ATTR_EFFECT="effect",
    ATTR_RGB_COLOR="rgb_color",
    ColorMode=_ColorMode,
    LightEntity=type("LightEntity", (), {}),
    LightEntityFeature=_LightFeature,
)
_mod(
    "homeassistant.components.number",
    NumberEntity=type("NumberEntity", (), {}),
    NumberMode=enum.StrEnum("NumberMode", {"BOX": "box", "AUTO": "auto"}),
    NumberDeviceClass=enum.StrEnum(
        "NumberDeviceClass", {"HUMIDITY": "humidity", "TEMPERATURE": "temperature"}
    ),
)
_mod(
    "homeassistant.components.select",
    SelectEntity=type("SelectEntity", (), {}),
)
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


class _HomeAssistantError(Exception):
    def __init__(self, *args, translation_domain=None, translation_key=None):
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

_pkg = _mod("gcu")
_pkg.__path__ = [str(PKG)]
_pkg.GoveeBLEConfigEntry = object


async def _no_connection(hass, address):
    raise _BleakError("no hardware in tests")


_mod("gcu.ble_connection", async_establish_ble_connection=_no_connection)
_mod(
    "gcu.passive_sensor_coordinator",
    GoveePassiveSensorCoordinator=type("GoveePassiveSensorCoordinator", (), {}),
)


class _BLEEntity(_CoordinatorEntity):
    _attr_has_entity_name = True

    @property
    def available(self):
        return bool(getattr(self.coordinator, "available", True)) and super().available


_mod("gcu.entity", GoveeBLEEntity=_BLEEntity)

# const.py pulls the whole catalogue; stub with values parsed from the
# real file so they cannot drift from production.
_const_tree = ast.parse((PKG / "const.py").read_text())
_const_values = {}
for _node in _const_tree.body:
    if isinstance(_node, ast.Assign) and isinstance(_node.targets[0], ast.Name):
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
        ):
            _value = _node.value
            if isinstance(_value, ast.Call):
                _const_values[_name] = frozenset(ast.literal_eval(_value.args[0]))
            else:
                _const_values[_name] = ast.literal_eval(_value)
_mod("gcu.const", **_const_values)

routing = importlib.import_module("gcu.routing")
cloud_api = importlib.import_module("gcu.cloud_api")
cloud_coord_mod = importlib.import_module("gcu.cloud_coordinator")
cloud_ent_mod = importlib.import_module("gcu.cloud_entities")
unified = importlib.import_module("gcu.unified_routing")
switch_mod = importlib.import_module("gcu.switch")
appliance_ent_mod = importlib.import_module("gcu.appliance_control_entities")
appliance_coord_mod = importlib.import_module("gcu.appliance_coordinator")

R = routing
Pref = R.ConnectionPreference
Route = R.Route
Outcome = R.CommandOutcome

LAN_ID = "AA:BB:CC:DD:EE:FF"
BLE_MAC = "11:22:33:44:55:66"
CLOUD_ONLY_ID = "99:88:77:66:55:44"


def light_device(device_id=LAN_ID, sku="H6008"):
    return {
        "sku": sku,
        "device": device_id,
        "deviceName": "Test light",
        "type": "devices.types.light",
        "capabilities": [
            {"type": "devices.capabilities.on_off", "instance": "powerSwitch",
             "parameters": {"dataType": "ENUM", "options": [
                 {"name": "on", "value": 1}, {"name": "off", "value": 0}]}},
            {"type": "devices.capabilities.range", "instance": "brightness",
             "parameters": {"dataType": "INTEGER",
                            "range": {"min": 1, "max": 100, "precision": 1}}},
            {"type": "devices.capabilities.color_setting", "instance": "colorRgb",
             "parameters": {"dataType": "INTEGER",
                            "range": {"min": 0, "max": 16777215, "precision": 1}}},
        ],
    }


def heater_device(device_id=BLE_MAC, sku="H7130"):
    return {
        "sku": sku,
        "device": device_id,
        "deviceName": "Test heater",
        "type": "devices.types.heater",
        "capabilities": [
            {"type": "devices.capabilities.on_off", "instance": "powerSwitch",
             "parameters": {}},
            {"type": "devices.capabilities.range",
             "instance": "targetTemperature",
             "parameters": {"range": {"min": 5, "max": 35, "precision": 1}}},
        ],
    }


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
    """Fake cloud transport: records every request, scriptable failures."""

    def __init__(self, devices, state=None):
        self.devices = devices
        self.state = state or {}
        self.calls = []
        self.control_error = None  # exception instance or HTTP status int

    def request(self, method, url, headers=None, json=None):
        self.calls.append((method, url, json))
        if url.endswith("/user/devices"):
            return FakeResponse(payload={"code": 200, "data": self.devices})
        if url.endswith("/device/state"):
            device = json["payload"]["device"]
            values = self.state.get(device, {})
            return FakeResponse(payload={"code": 200, "payload": {
                "online": True,
                "capabilities": [
                    {"instance": k, "state": {"value": v}}
                    for k, v in values.items()
                ],
            }})
        if url.endswith("/device/control"):
            if isinstance(self.control_error, Exception):
                raise self.control_error
            if isinstance(self.control_error, int):
                return FakeResponse(status=self.control_error,
                                    payload={"code": self.control_error})
            return FakeResponse(payload={"code": 200})
        return FakeResponse(status=404, payload={"code": 404})

    @property
    def control_calls(self):
        return [c for c in self.calls if c[1].endswith("/device/control")]

    @property
    def state_calls(self):
        return [c for c in self.calls if c[1].endswith("/device/state")]


class FakeEntry:
    def __init__(self, entry_id, unique_id, data=None, options=None, title=""):
        self.entry_id = entry_id
        self.unique_id = unique_id
        self.data = data or {}
        self.options = options or {}
        self.title = title
        self.runtime_data = None
        self._unloads = []

    def async_on_unload(self, cb):
        self._unloads.append(cb)
        return cb


class FakeConfigEntries:
    def __init__(self, entries):
        self._entries = entries

    def async_entries(self, domain):
        return list(self._entries)


class FakeHass:
    def __init__(self, entries, session):
        self.data = {}
        self.session = session
        self.config_entries = FakeConfigEntries(entries)


def make_cloud(*, devices, local_entries=(), options=None, state=None):
    session = FakeSession(devices, state=state)
    cloud_entry = FakeEntry(
        "cloud-entry", "govee_cloud",
        data={"transport": "cloud", "api_key": "test-key"},
        options=options or {},
        title="Govee Connect cloud",
    )
    hass = FakeHass([cloud_entry, *local_entries], session)
    coordinator = cloud_coord_mod.GoveeCloudCoordinator(hass, cloud_entry)
    cloud_entry.runtime_data = coordinator
    registry = unified.get_registry(hass)
    registry.register_cloud(coordinator)
    # Same wiring __init__._routing_register installs in production.
    registry.add_listener(coordinator.repartition)
    return hass, session, cloud_entry, coordinator, registry


def lan_entry(options=None):
    return FakeEntry(
        "lan-entry", LAN_ID.replace(":", ""),
        data={"lan_ip": "192.0.2.10", "lan_device_id": LAN_ID,
              "lan_sku": "H6008"},
        options=options or {}, title="H6008 (LAN)",
    )


def ble_entry(options=None, unique_id=BLE_MAC):
    return FakeEntry(
        "ble-entry", unique_id,
        data={"model": "H7130"}, options=options or {}, title="Govee H7130",
    )


def register_local(registry, entry, route=Route.LAN):
    identity = R.local_identity(entry.unique_id, entry.data)
    registry.register_local(
        entry.entry_id, identity, route,
        preference=entry.options.get("connection_preference"),
    )
    return identity


class FakeLocalCoordinator:
    """Local transport double with the production coordinator surface
    the switch entities use (address/model/hass/available/power)."""

    def __init__(self, hass, address=BLE_MAC, model="H7130"):
        self.hass = hass
        self.address = address
        self.model = model
        self.available = True
        self.last_update_success = True
        self.is_on = False
        self.power_calls = []
        self.error = None
        self.device_info = {"identifiers": {("govee_connect", address)}}

    async def async_set_power(self, enabled, outlet=0):
        self.power_calls.append((enabled, outlet))
        if self.error is not None:
            raise self.error
        self.is_on = enabled


def run(coro):
    return asyncio.run(coro)


class IdentityMergeTests(unittest.TestCase):
    def test_lan_verified_merge_suppresses_cloud_entities(self):
        entry = lan_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device()], local_entries=[entry],
            options={"cloud_fallback": True},
        )
        register_local(registry, entry)
        run(coord.async_discover())
        self.assertEqual(coord.devices, {})  # no cloud entity set
        self.assertIn(LAN_ID, coord.merged_devices)
        self.assertEqual(coord.merged_devices[LAN_ID].transport, "cloud_merged")
        router = coord.router_for(coord.merged_devices[LAN_ID])
        self.assertTrue(router.merged)
        self.assertIn("verified", router.identity_reason.lower())

    def test_ble_lookalike_never_merges_without_link(self):
        entry = ble_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device()], local_entries=[entry],
            options={"cloud_fallback": True},
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())
        self.assertEqual(coord.merged_devices, {})
        # Labelled fallback copy only, because fallback was enabled.
        self.assertIn(BLE_MAC, coord.devices)
        self.assertEqual(coord.devices[BLE_MAC].transport, "cloud_fallback")

    def test_ble_user_confirmed_link_merges(self):
        entry = ble_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device()], local_entries=[entry],
            options={
                "cloud_fallback": True,
                R.VERIFIED_LINKS_OPTION: {
                    R.normalize_identifier(BLE_MAC): BLE_MAC
                },
            },
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())
        self.assertEqual(coord.devices, {})
        self.assertIn(BLE_MAC, coord.merged_devices)
        self.assertIn("Explicit verified mapping",
                      coord.router_for(coord.merged_devices[BLE_MAC]).identity_reason)

    def test_sku_and_name_alone_never_merge(self):
        entry = ble_entry(unique_id="AA:AA:AA:AA:AA:AA")
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device()], local_entries=[entry],
        )
        run(coord.async_discover())
        self.assertEqual(coord.merged_devices, {})
        self.assertIn(BLE_MAC, coord.devices)  # cloud-only from here

    def test_cloud_only_device_unchanged_ids(self):
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device(CLOUD_ONLY_ID)],
        )
        run(coord.async_discover())
        device = coord.devices[CLOUD_ONLY_ID]
        self.assertEqual(device.transport, "cloud")
        entity = cloud_ent_mod.GoveeCloudLight(coord, device)
        self.assertEqual(entity._attr_unique_id,
                         f"cloud_{CLOUD_ONLY_ID}_powerSwitch")
        info = coord.device_info(device)
        self.assertEqual(info["identifiers"],
                         {("govee_connect", f"cloud:{CLOUD_ONLY_ID}")})

    def test_existing_local_and_cloud_ids_preserved_across_merge(self):
        # Cloud entity exists first (cloud-only), then the LAN entry
        # appears: the cloud entity becomes unavailable (merged) but
        # its unique ID is unchanged, and the local identity/ID never
        # changes.  Removing the local entry restores the same cloud
        # device object/ID.
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device()], options={"cloud_fallback": True},
        )
        run(coord.async_discover())
        cloud_entity = cloud_ent_mod.GoveeCloudLight(coord, coord.devices[LAN_ID])
        cloud_uid = cloud_entity._attr_unique_id
        entry = lan_entry()
        hass.config_entries._entries.append(entry)
        register_local(registry, entry)  # notifies -> repartition
        self.assertIn(LAN_ID, coord.merged_devices)
        self.assertFalse(cloud_entity.available)
        self.assertEqual(cloud_entity._attr_unique_id, cloud_uid)
        # Local entry removed again: same cloud device, same ID.
        hass.config_entries._entries.remove(entry)
        registry.unregister_local(entry.entry_id)
        self.assertIn(LAN_ID, coord.devices)
        self.assertTrue(cloud_entity.available)
        self.assertEqual(cloud_entity._attr_unique_id, cloud_uid)


class PreferenceTests(unittest.TestCase):
    def test_migration_global_preference_is_per_device_default(self):
        entry = lan_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device(), light_device(CLOUD_ONLY_ID)],
            local_entries=[entry],
            options={"connection_preference": "local_only"},
        )
        register_local(registry, entry)
        run(coord.async_discover())
        for device in [*coord.devices.values(), *coord.merged_devices.values()]:
            self.assertIs(coord.preference_for(device), Pref.LOCAL_ONLY)
        migrated = R.migrate_routing_options(
            {"connection_preference": "local_only"})
        self.assertEqual(migrated["connection_preference"], "local_only")
        self.assertEqual(migrated[R.DEVICE_PREFERENCES_OPTION], {})

    def test_per_device_preference_overrides_global(self):
        entry = lan_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device(), light_device(CLOUD_ONLY_ID)],
            local_entries=[entry],
            options={
                "connection_preference": "automatic",
                R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(LAN_ID): "cloud_only",
                    R.normalize_identifier(CLOUD_ONLY_ID): "local_only",
                },
            },
        )
        register_local(registry, entry)
        run(coord.async_discover())
        self.assertIs(coord.preference_for(coord.merged_devices[LAN_ID]),
                      Pref.CLOUD_ONLY)
        self.assertIs(coord.preference_for(coord.devices[CLOUD_ONLY_ID]),
                      Pref.LOCAL_ONLY)

    def test_device_option_fields_round_trip(self):
        prefs, links = R.parse_device_option_fields({
            R.device_option_field("pref", LAN_ID): "cloud_only",
            R.device_option_field("pref", CLOUD_ONLY_ID): "default",
            R.device_option_field("link", BLE_MAC): BLE_MAC,
            R.device_option_field("link", LAN_ID): "",
        })
        self.assertEqual(prefs, {R.normalize_identifier(LAN_ID): "cloud_only"})
        self.assertEqual(links, {R.normalize_identifier(BLE_MAC): BLE_MAC})


class RoutedCommandTests(unittest.TestCase):
    """Merged heater (BLE + user link) driven from the local switch."""

    def _setup(self, *, options=None, local_error=None, session_state=None):
        entry = ble_entry()
        opts = {
            "cloud_fallback": True,
            R.VERIFIED_LINKS_OPTION: {R.normalize_identifier(BLE_MAC): BLE_MAC},
        }
        opts.update(options or {})
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device()], local_entries=[entry], options=opts,
            state=session_state,
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())
        local = FakeLocalCoordinator(hass)
        local.error = local_error
        entity = switch_mod.GoveeIceMakerSwitch(local)
        entity.hass = hass
        return hass, session, coord, registry, local, entity

    def test_automatic_prefers_local_no_cloud_command(self):
        hass, session, coord, registry, local, entity = self._setup()
        run(entity.async_turn_on())
        self.assertEqual(local.power_calls, [(True, 0)])
        self.assertEqual(session.control_calls, [])
        router = coord.router_for(coord.merged_devices[BLE_MAC])
        self.assertIs(router.last_decision.route, Route.BLUETOOTH)
        # R3: the local callable returned None with no ack/readback,
        # so the outcome is sent-unconfirmed, not confirmed.
        self.assertIs(router.last_outcome, Outcome.SENT_UNCONFIRMED)

    def test_local_only_sends_zero_cloud_commands(self):
        hass, session, coord, registry, local, entity = self._setup(
            options={R.DEVICE_PREFERENCES_OPTION: {
                R.normalize_identifier(BLE_MAC): "local_only"}},
            local_error=_BleakError("link down"),
        )
        with self.assertRaises(Exception):
            run(entity.async_turn_on())
        self.assertEqual(session.control_calls, [])
        # And merged Local only is not cloud-polled either.
        run(coord._async_update_data())
        self.assertEqual(session.state_calls, [])

    def test_cloud_only_sends_zero_local_commands(self):
        hass, session, coord, registry, local, entity = self._setup(
            options={R.DEVICE_PREFERENCES_OPTION: {
                R.normalize_identifier(BLE_MAC): "cloud_only"}},
        )
        run(entity.async_turn_on())
        self.assertEqual(local.power_calls, [])
        self.assertEqual(len(session.control_calls), 1)
        router = coord.router_for(coord.merged_devices[BLE_MAC])
        self.assertIs(router.last_decision.route, Route.CLOUD)

    def test_cloud_only_scope_is_per_device(self):
        # Cloud only on the merged heater must not redirect the
        # cloud-only light or change its preference.
        entry = ble_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device(), light_device(CLOUD_ONLY_ID)],
            local_entries=[entry],
            options={
                "cloud_fallback": True,
                R.VERIFIED_LINKS_OPTION: {
                    R.normalize_identifier(BLE_MAC): BLE_MAC},
                R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(BLE_MAC): "cloud_only"},
            },
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())
        self.assertIs(coord.preference_for(coord.devices[CLOUD_ONLY_ID]),
                      Pref.AUTOMATIC)

    def test_uncertain_appliance_start_never_resent_via_cloud(self):
        hass, session, coord, registry, local, entity = self._setup(
            local_error=TimeoutError("reply lost"),
        )
        with self.assertRaises(Exception) as ctx:
            run(entity.async_turn_on())
        self.assertEqual(len(local.power_calls), 1)
        self.assertEqual(session.control_calls, [])  # no double execute
        router = coord.router_for(coord.merged_devices[BLE_MAC])
        self.assertIs(router.last_outcome, Outcome.UNCERTAIN)
        self.assertIn("do not blindly resend", router.last_fallback_reason)

    def test_not_sent_absolute_falls_back_to_cloud(self):
        # Power off is absolute/idempotent; an explicit pre-send
        # refusal (typed marker, R7) may fall back.
        hass, session, coord, registry, local, entity = self._setup(
            local_error=R.PreSendError("refused before send"),
        )
        run(entity.async_turn_off())
        self.assertEqual(len(local.power_calls), 1)
        self.assertEqual(len(session.control_calls), 1)
        router = coord.router_for(coord.merged_devices[BLE_MAC])
        self.assertIs(router.last_decision.route, Route.CLOUD)
        self.assertIn("backup", router.last_fallback_reason)

    def test_rejected_cloud_then_no_local_in_cloud_only(self):
        hass, session, coord, registry, local, entity = self._setup(
            options={R.DEVICE_PREFERENCES_OPTION: {
                R.normalize_identifier(BLE_MAC): "cloud_only"}},
        )
        session.control_error = 400  # rejected, not applied
        with self.assertRaises(Exception):
            run(entity.async_turn_on())
        self.assertEqual(local.power_calls, [])
        router = coord.router_for(coord.merged_devices[BLE_MAC])
        self.assertIs(router.last_outcome, Outcome.REJECTED)

    def test_uncertain_cloud_absolute_may_fall_back_local(self):
        # Cloud-only entity path is separate; here Automatic with
        # local unavailable first picks cloud, network failure is
        # uncertain, absolute power-off may then try local.
        hass, session, coord, registry, local, entity = self._setup()
        local.available = False
        session.control_error = ConnectionError("reset")
        orig_request = session.request
        def request(method, url, headers=None, json=None):
            if url.endswith("/device/control"):
                local.available = True  # local route returns mid-flight
            return orig_request(method, url, headers=headers, json=json)
        session.request = request
        # FakeSession raises the error object from request(); the
        # cloud client wraps it as "Could not reach" -> uncertain.
        run(entity.async_turn_off())
        self.assertEqual(len(session.control_calls), 1)
        self.assertEqual(local.power_calls, [(False, 0)])

    def test_automatic_without_fallback_optin_no_cloud_backup(self):
        hass, session, coord, registry, local, entity = self._setup(
            options={"cloud_fallback": False},
            local_error=R.PreSendError("refused before send"),
        )
        with self.assertRaises(Exception):
            run(entity.async_turn_off())
        self.assertEqual(session.control_calls, [])


class LocalPreferenceTests(unittest.TestCase):
    def test_local_entry_cloud_only_zero_local(self):
        entry = ble_entry(options={"connection_preference": "cloud_only"})
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device()], local_entries=[entry],
            options={
                "cloud_fallback": True,
                R.VERIFIED_LINKS_OPTION: {
                    R.normalize_identifier(BLE_MAC): BLE_MAC},
            },
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())
        local = FakeLocalCoordinator(hass)
        entity = switch_mod.GoveeIceMakerSwitch(local)
        entity.hass = hass
        run(entity.async_turn_on())
        self.assertEqual(local.power_calls, [])
        self.assertEqual(len(session.control_calls), 1)

    def test_cloud_only_without_cloud_fails_no_local(self):
        hass = FakeHass([], FakeSession([]))
        registry = unified.get_registry(hass)
        entry = ble_entry(options={"connection_preference": "cloud_only"})
        register_local(registry, entry, Route.BLUETOOTH)
        local = FakeLocalCoordinator(hass)
        entity = switch_mod.GoveeIceMakerSwitch(local)
        entity.hass = hass
        with self.assertRaises(Exception):
            run(entity.async_turn_on())
        self.assertEqual(local.power_calls, [])


class OutcomeMatrixTests(unittest.TestCase):
    """All four outcomes through the production router + adapters."""

    def _router(self, preference=Pref.AUTOMATIC):
        return R.UnifiedDeviceRouter(
            key="test", preference=preference,
            cloud_configured=True, cloud_backup_enabled=True,
        )

    def _adapter(self, route, outcome=None, error=None, calls=None):
        async def execute(command):
            if calls is not None:
                calls.append(route)
            if error is not None:
                raise error
            return outcome

        return R.TransportAdapter(route=route, execute=execute, supports=True)

    def test_four_outcomes(self):
        command = R.RoutedCommand(
            operation=R.Operation("power_off", R.CommandKind.ABSOLUTE),
            power=False,
        )
        # confirmed
        result = run(self._router().async_execute(command, {
            Route.BLUETOOTH: self._adapter(Route.BLUETOOTH, Outcome.CONFIRMED_APPLIED),
            Route.CLOUD: self._adapter(Route.CLOUD, Outcome.CONFIRMED_APPLIED),
        }))
        self.assertIs(result.outcome, Outcome.CONFIRMED_APPLIED)
        self.assertEqual(len(result.attempts), 1)
        # definitely-not-sent, rejected, uncertain (idempotent): fallback
        for outcome in (Outcome.DEFINITELY_NOT_SENT, Outcome.REJECTED,
                        Outcome.UNCERTAIN):
            calls = []
            result = run(self._router().async_execute(command, {
                Route.BLUETOOTH: self._adapter(
                    Route.BLUETOOTH,
                    error=R.RouteCommandError(outcome, "x"), calls=calls),
                Route.CLOUD: self._adapter(
                    Route.CLOUD, Outcome.CONFIRMED_APPLIED, calls=calls),
            }))
            self.assertEqual(calls, [Route.BLUETOOTH, Route.CLOUD], outcome)
            self.assertIs(result.decision.route, Route.CLOUD)

    def test_unsafe_kinds_never_resent_when_uncertain(self):
        for kind in (R.CommandKind.TOGGLE, R.CommandKind.RELATIVE,
                     R.CommandKind.APPLIANCE_START, R.CommandKind.HEATING,
                     R.CommandKind.TIMER):
            calls = []
            command = R.RoutedCommand(operation=R.Operation("op", kind))
            with self.assertRaises(R.RouteCommandError) as ctx:
                run(self._router().async_execute(command, {
                    Route.BLUETOOTH: self._adapter(
                        Route.BLUETOOTH,
                        error=R.RouteCommandError(Outcome.UNCERTAIN, "x"),
                        calls=calls),
                    Route.CLOUD: self._adapter(
                        Route.CLOUD, Outcome.CONFIRMED_APPLIED, calls=calls),
                }))
            self.assertIs(ctx.exception.outcome, Outcome.UNCERTAIN)
            self.assertEqual(calls, [Route.BLUETOOTH], kind)

    def test_backoff_and_hysteresis_retained(self):
        router = self._router()
        command = R.RoutedCommand(
            operation=R.Operation("power_off", R.CommandKind.ABSOLUTE),
            power=False,
        )
        failing = self._adapter(
            Route.BLUETOOTH,
            error=R.RouteCommandError(Outcome.REJECTED, "x"))
        ok_cloud = self._adapter(Route.CLOUD, Outcome.CONFIRMED_APPLIED)
        run(router.async_execute(
            command, {Route.BLUETOOTH: failing, Route.CLOUD: ok_cloud},
            now=1000.0))
        self.assertGreater(router.selector.backoff_until(Route.BLUETOOTH), 1000.0)
        # Inside backoff the local route is skipped entirely.
        calls = []
        run(router.async_execute(command, {
            Route.BLUETOOTH: self._adapter(
                Route.BLUETOOTH, Outcome.CONFIRMED_APPLIED, calls=calls),
            Route.CLOUD: self._adapter(
                Route.CLOUD, Outcome.CONFIRMED_APPLIED, calls=calls),
        }, now=1001.0))
        self.assertEqual(calls, [Route.CLOUD])


class StateProvenanceTests(unittest.TestCase):
    def test_stale_cloud_poll_never_overwrites_confirmed_local(self):
        entry = lan_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device()], local_entries=[entry],
            options={"cloud_fallback": True},
            state={LAN_ID: {"powerSwitch": 0}},  # stale: device is on
        )
        identity = register_local(registry, entry)
        run(coord.async_discover())
        device = coord.merged_devices[LAN_ID]
        router = coord.router_for(device)
        # Confirmed local result: on, just now.
        router.note_state("powerSwitch", 1, observed_at=time.time(),
                          source=Route.LAN, confirmed=True)
        device.state["powerSwitch"] = 1
        # Delayed cloud poll returns the pre-command value.
        run(coord._async_update_data())
        self.assertEqual(device.state["powerSwitch"], 1)
        provenance = router.diagnostics()["state_provenance"]["powerSwitch"]
        self.assertEqual(provenance["source"], "lan")
        self.assertTrue(provenance["confirmed"])

    def test_routed_local_send_records_unconfirmed_expectation(self):
        # R3: a None-returning local callable proves no confirmation;
        # the projection carries an explicitly unconfirmed
        # expectation, which a stale cloud poll still cannot undo.
        entry = ble_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device()], local_entries=[entry],
            options={
                "cloud_fallback": True,
                R.VERIFIED_LINKS_OPTION: {
                    R.normalize_identifier(BLE_MAC): BLE_MAC},
            },
            state={BLE_MAC: {"powerSwitch": 0}},
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())
        local = FakeLocalCoordinator(hass)
        entity = switch_mod.GoveeIceMakerSwitch(local)
        entity.hass = hass
        run(entity.async_turn_on())
        device = coord.merged_devices[BLE_MAC]
        router = coord.router_for(device)
        self.assertEqual(router.state_value("powerSwitch"), 1)
        provenance = router.diagnostics()["state_provenance"]["powerSwitch"]
        self.assertFalse(provenance["confirmed"])
        self.assertTrue(provenance["expectation"])
        run(coord._async_update_data())  # stale poll: still on
        self.assertNotEqual(device.state.get("powerSwitch"), 0)
        self.assertEqual(router.state_value("powerSwitch"), 1)

    def test_diagnostics_live_route_and_availability(self):
        entry = lan_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device()], local_entries=[entry],
            options={"cloud_fallback": True},
        )
        identity = register_local(registry, entry)
        run(coord.async_discover())
        diag = coord.routing_diagnostics()
        self.assertEqual(diag["merged_device_count"], 1)
        device_diag = diag["devices"][0]
        self.assertTrue(device_diag["merged_verified_device"])
        self.assertIn("route_availability", device_diag)
        self.assertIn("state_provenance", device_diag)
        local_diag = registry.diagnostics_for_local(identity)
        self.assertEqual(local_diag["connection_preference"], "automatic")


class CloudOnlyEntityTests(unittest.TestCase):
    def test_cloud_entity_local_only_refuses_control_and_never_polls(self):
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device(CLOUD_ONLY_ID)],
            options={"connection_preference": "local_only"},
            state={CLOUD_ONLY_ID: {"powerSwitch": 1}},
        )
        run(coord.async_discover())
        entity = cloud_ent_mod.GoveeCloudLight(
            coord, coord.devices[CLOUD_ONLY_ID])
        with self.assertRaises(Exception):
            run(entity.async_turn_on())
        self.assertEqual(session.control_calls, [])
        # After bounded startup discovery: zero periodic cloud reads,
        # and the cloud-only entity is honestly unavailable.
        run(coord._async_update_data())
        run(coord.async_discover())
        self.assertEqual(session.state_calls, [])
        self.assertFalse(entity.available)
        self.assertEqual(
            [c for c in session.calls if c[1].endswith("/user/devices")].__len__(), 1)

    def test_cloud_entity_command_routes_and_records(self):
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device(CLOUD_ONLY_ID)],
        )
        run(coord.async_discover())
        coord.devices[CLOUD_ONLY_ID].state["powerSwitch"] = 0
        entity = cloud_ent_mod.GoveeCloudLight(
            coord, coord.devices[CLOUD_ONLY_ID])
        run(entity.async_turn_on(brightness=128))
        self.assertEqual(len(session.control_calls), 2)  # power + brightness
        router = coord.router_for(coord.devices[CLOUD_ONLY_ID])
        self.assertIs(router.last_decision.route, Route.CLOUD)
        self.assertEqual(
            entity.extra_state_attributes["govee_connection_preference"],
            "automatic",
        )


class ApplianceDispatchTests(unittest.TestCase):
    def test_heating_number_uncertain_not_resent(self):
        # Production appliance coordinator + number entity, fake BLE
        # client that times out on write.
        entry = ble_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device()], local_entries=[entry],
            options={
                "cloud_fallback": True,
                R.VERIFIED_LINKS_OPTION: {
                    R.normalize_identifier(BLE_MAC): BLE_MAC},
            },
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())

        appliance = appliance_coord_mod.GoveeApplianceCoordinator(
            hass, BLE_MAC, "H7130")

        class TimeoutClient:
            is_connected = True

            async def write_gatt_char(self, uuid, data, response=False):
                raise TimeoutError("reply lost")

            async def disconnect(self):
                pass

        appliance._client = TimeoutClient()
        entities = appliance_ent_mod.appliance_number_entities(appliance)
        # H7130 may expose no number entities; fall back to the mode
        # select / power switch surface that exists for the model.
        if entities:
            entity = entities[0]
            entity.hass = hass
            with self.assertRaises(Exception):
                run(entity.async_set_native_value(20))
        else:
            entity = switch_mod.GoveeIceMakerSwitch(appliance)
            entity.hass = hass
            with self.assertRaises(Exception):
                run(entity.async_turn_on())
        self.assertEqual(session.control_calls, [])



class ProjectionTests(unittest.TestCase):
    """R2: retained entities read/subscribe the common projection."""

    def _identity(self):
        return R.DeviceIdentity(source="bluetooth", identifier=BLE_MAC)

    def test_cloud_only_write_visible_in_projection_and_entity(self):
        # The review reproduction: successful Cloud-only command must
        # not leave the retained local entity showing the old state.
        hass, session, coord, registry, local, entity = (
            RoutedCommandTests()._setup(
                options={R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(BLE_MAC): "cloud_only"}},
            )
        )
        self.assertFalse(entity.is_on)
        run(entity.async_turn_on())
        self.assertEqual(len(session.control_calls), 1)
        self.assertEqual(local.power_calls, [])
        projection = unified.projected_state(hass, self._identity())
        self.assertIs(projection["power"], True)
        provenance = projection["provenance"]["powerSwitch"]
        self.assertEqual(provenance["source"], "cloud")
        self.assertFalse(provenance["confirmed"])
        self.assertTrue(provenance["expectation"])
        self.assertTrue(entity.is_on)

    def test_automatic_backup_write_visible(self):
        hass, session, coord, registry, local, entity = (
            RoutedCommandTests()._setup(
                local_error=R.PreSendError("refused before send"),
            )
        )
        run(entity.async_turn_on())
        self.assertEqual(len(session.control_calls), 1)
        self.assertIs(
            unified.projected_state(hass, self._identity())["power"], True
        )
        self.assertTrue(entity.is_on)

    def test_local_outage_cloud_poll_and_reconnect(self):
        hass, session, coord, registry, local, entity = (
            RoutedCommandTests()._setup(
                session_state={BLE_MAC: {"powerSwitch": 1}},
            )
        )
        # Local outage: cloud backup serves the command, projection on.
        local.available = False
        run(entity.async_turn_on())
        self.assertEqual(local.power_calls, [])
        self.assertIs(
            unified.projected_state(hass, self._identity())["power"], True
        )
        # Subsequent cloud poll agreeing with the expectation clears
        # the expectation flag (still unconfirmed observation).
        run(coord._async_update_data())
        projection = unified.projected_state(hass, self._identity())
        self.assertIs(projection["power"], True)
        self.assertFalse(
            projection["provenance"]["powerSwitch"]["expectation"]
        )
        # Reconnect: a newer local report reconciles the projection.
        registry.note_local_state(
            self._identity(), {"powerSwitch": 0},
            route=Route.BLUETOOTH, observed_at=time.time() + 5,
        )
        self.assertIs(
            unified.projected_state(hass, self._identity())["power"], False
        )

    def test_stale_cloud_poll_and_conflicting_old_local_report(self):
        hass, session, coord, registry, local, entity = (
            RoutedCommandTests()._setup(
                options={R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(BLE_MAC): "cloud_only"}},
                session_state={BLE_MAC: {"powerSwitch": 0}},
            )
        )
        run(entity.async_turn_on())
        # Stale cloud poll (pre-command value) inside the protection
        # window must not snap the entity back off.
        run(coord._async_update_data())
        self.assertIs(
            unified.projected_state(hass, self._identity())["power"], True
        )
        # A conflicting local report timestamped before the command
        # is old news and must not overwrite the expectation.
        registry.note_local_state(
            self._identity(), {"powerSwitch": 0},
            route=Route.BLUETOOTH, observed_at=time.time() - 1000,
        )
        self.assertIs(
            unified.projected_state(hass, self._identity())["power"], True
        )
        self.assertTrue(entity.is_on)

    def test_restart_reseeds_projection_from_cloud_poll(self):
        # Fresh registry/coordinator (restart): first cloud poll
        # seeds the projection before any command is sent.
        hass, session, coord, registry, local, entity = (
            RoutedCommandTests()._setup(
                session_state={BLE_MAC: {"powerSwitch": 1}},
            )
        )
        self.assertIsNone(unified.projected_state(hass, self._identity()))
        run(coord._async_update_data())
        self.assertIs(
            unified.projected_state(hass, self._identity())["power"], True
        )
        self.assertTrue(entity.is_on)

    def test_restart_reseeds_projection_from_local_report(self):
        hass = FakeHass([], FakeSession([]))
        registry = unified.get_registry(hass)
        identity = self._identity()
        self.assertIsNone(unified.projected_state(hass, identity))
        unified.note_local_state(
            hass, identity, {"powerSwitch": 1}, route=Route.BLUETOOTH
        )
        self.assertIs(unified.projected_state(hass, identity)["power"], True)

    def test_subscribe_state_notifies_and_unsubscribes(self):
        hass, session, coord, registry, local, entity = (
            RoutedCommandTests()._setup(
                options={R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(BLE_MAC): "cloud_only"}},
            )
        )
        calls = []
        unsubscribe = unified.subscribe_state(
            hass, self._identity(), lambda: calls.append(1)
        )
        run(entity.async_turn_on())
        self.assertTrue(calls)
        count = len(calls)
        unsubscribe()
        run(entity.async_turn_off())
        self.assertEqual(len(calls), count)
        self.assertIs(
            unified.projected_state(hass, self._identity())["power"], False
        )

    def test_enforce_not_cloud_only_contract(self):
        hass, session, coord, registry, local, entity = (
            RoutedCommandTests()._setup(
                options={R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(BLE_MAC): "cloud_only"}},
            )
        )
        with self.assertRaises(R.RouteCommandError) as ctx:
            unified.enforce_not_cloud_only(
                hass, self._identity(), "ripple flow speed"
            )
        self.assertIs(ctx.exception.outcome, Outcome.DEFINITELY_NOT_SENT)
        self.assertIn("ripple flow speed", str(ctx.exception))
        # No registry: no-op.  Automatic device: no-op.
        unified.enforce_not_cloud_only(
            FakeHass([], FakeSession([])), self._identity(), "feature"
        )
        hass2, *_rest = RoutedCommandTests()._setup()
        unified.enforce_not_cloud_only(hass2, self._identity(), "feature")

    def test_appliance_switch_consumes_projection(self):
        device = heater_device()
        device["capabilities"].append(
            {"type": "devices.capabilities.toggle", "instance": "childLock",
             "parameters": {}}
        )
        entry = ble_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[device], local_entries=[entry],
            options={
                "cloud_fallback": True,
                R.VERIFIED_LINKS_OPTION: {
                    R.normalize_identifier(BLE_MAC): BLE_MAC},
                R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(BLE_MAC): "cloud_only"},
            },
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())
        local = FakeLocalCoordinator(hass)
        local.child_lock = False
        entity = appliance_ent_mod.GoveeApplianceControlSwitch(
            local, "child_lock"
        )
        entity.hass = hass
        self.assertFalse(entity.is_on)
        run(entity.async_turn_on())
        self.assertEqual(len(session.control_calls), 1)
        # Local coordinator never changed; the projection drives it.
        self.assertFalse(local.child_lock)
        self.assertTrue(entity.is_on)


class HonestOutcomeTests(unittest.TestCase):
    """R3: sent-unconfirmed is not confirmed, anywhere."""

    def test_none_returning_local_callable_is_sent_unconfirmed(self):
        async def no_ack(command):
            pass

        adapter = unified.local_adapter(Route.LAN, no_ack, supports=True)
        outcome = run(adapter.execute(
            R.RoutedCommand(R.Operation("power"), power=True)
        ))
        self.assertIs(outcome, Outcome.SENT_UNCONFIRMED)

    def test_explicit_ack_is_confirmed_and_recorded_confirmed(self):
        async def acked(command):
            return Outcome.CONFIRMED_APPLIED

        router = R.UnifiedDeviceRouter(key="t")
        result = run(router.async_execute(
            R.RoutedCommand(R.Operation("power"), power=True),
            [unified.local_adapter(Route.LAN, acked, supports=True)],
        ))
        self.assertIs(result.outcome, Outcome.CONFIRMED_APPLIED)
        provenance = router.diagnostics()["state_provenance"]["powerSwitch"]
        self.assertTrue(provenance["confirmed"])
        self.assertFalse(provenance["expectation"])
        health = router.selector._health[Route.LAN]
        self.assertIsNotNone(health.last_success_at)

    def test_sent_unconfirmed_health_and_provenance_not_confirmed(self):
        async def no_ack(command):
            pass

        router = R.UnifiedDeviceRouter(key="t")
        result = run(router.async_execute(
            R.RoutedCommand(R.Operation("power"), power=True),
            [unified.local_adapter(Route.LAN, no_ack, supports=True)],
        ))
        self.assertIs(result.outcome, Outcome.SENT_UNCONFIRMED)
        provenance = router.diagnostics()["state_provenance"]["powerSwitch"]
        self.assertFalse(provenance["confirmed"])
        self.assertTrue(provenance["expectation"])
        health = router.selector._health[Route.LAN]
        self.assertIsNone(health.last_success_at)
        self.assertIsNotNone(health.last_sent_at)
        self.assertEqual(health.consecutive_failures, 0)
        self.assertEqual(router.selector.backoff_until(Route.LAN), 0.0)

    def test_cloud_http_success_is_sent_unconfirmed(self):
        hass, session, coord, registry, local, entity = (
            RoutedCommandTests()._setup(
                options={R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(BLE_MAC): "cloud_only"}},
            )
        )
        run(entity.async_turn_on())
        router = coord.router_for(coord.merged_devices[BLE_MAC])
        self.assertIs(router.last_outcome, Outcome.SENT_UNCONFIRMED)

    def test_delayed_verification_failure_feeds_health(self):
        hass = FakeHass([], FakeSession([]))
        registry = unified.get_registry(hass)
        identity = R.DeviceIdentity(
            source="lan", identifier=LAN_ID, verified_id=LAN_ID
        )

        # Seed an expectation directly through the router, then a
        # settled local report contradicts it (LAN _expect revert).
        router = registry._router_for_identity(identity, create=True)
        sent_at = time.time()
        router.note_state(
            "powerSwitch", 1, observed_at=sent_at,
            source=Route.LAN, expectation=True,
        )
        registry.note_local_state(
            identity, {"powerSwitch": 0}, route=Route.LAN,
            observed_at=sent_at + 2,
        )
        self.assertIs(
            unified.projected_state(hass, identity)["power"], False
        )
        self.assertGreater(
            router.selector.backoff_until(Route.LAN), time.monotonic()
        )
        self.assertIn("Delayed verification", router.last_fallback_reason)


class MultipleLocalPathTests(unittest.TestCase):
    """R5: all applicable local paths before cloud backup."""

    def _merged_lan_ble(self):
        lan = lan_entry()
        ble = ble_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device()], local_entries=[lan, ble],
            options={
                "cloud_fallback": True,
                R.VERIFIED_LINKS_OPTION: {
                    R.normalize_identifier(LAN_ID): BLE_MAC},
            },
        )
        lan_identity = register_local(registry, lan, Route.LAN)
        register_local(registry, ble, Route.BLUETOOTH)
        run(coord.async_discover())
        self.assertIn(LAN_ID, coord.merged_devices)
        return hass, session, coord, registry, lan_identity

    def test_lan_failure_ble_success_zero_cloud(self):
        hass, session, coord, registry, lan_identity = self._merged_lan_ble()
        ble_identity = R.DeviceIdentity(
            source="bluetooth", identifier=BLE_MAC
        )
        calls = []

        async def lan_fail(command):
            calls.append("lan")
            raise R.PreSendError("LAN unreachable before send")

        async def ble_ok(command):
            calls.append("ble")

        registry.register_local_adapter(
            ble_identity,
            unified.local_adapter(Route.BLUETOOTH, ble_ok, source_id="ble-1", supports=True),
        )
        routed = run(unified.async_dispatch_local(
            hass, lan_identity,
            R.RoutedCommand(R.Operation("power"), power=True),
            unified.local_adapter(Route.LAN, lan_fail, source_id="lan-1", supports=True),
        ))
        self.assertTrue(routed)
        self.assertEqual(calls, ["lan", "ble"])
        self.assertEqual(session.control_calls, [])
        projection = unified.projected_state(hass, lan_identity)
        self.assertIs(projection["power"], True)
        self.assertEqual(
            projection["provenance"]["powerSwitch"]["source"], "bluetooth"
        )

    def test_ble_only_capability_on_lan_discovered_device(self):
        hass, session, coord, registry, lan_identity = self._merged_lan_ble()
        ble_identity = R.DeviceIdentity(
            source="bluetooth", identifier=BLE_MAC
        )
        calls = []

        async def ble_ok(command):
            calls.append(command.instance)

        registry.register_local_adapter(
            ble_identity,
            unified.local_adapter(
                Route.BLUETOOTH, ble_ok, source_id="ble-1",
                supports=lambda command: command.instance == "ble_feature",
            ),
        )

        async def lan_never(command):
            calls.append("lan")

        routed = run(unified.async_dispatch_local(
            hass, lan_identity,
            R.RoutedCommand(
                R.Operation("ble_feature"), instance="ble_feature", value=1
            ),
            unified.local_adapter(
                Route.LAN, lan_never, source_id="lan-1",
                supports=lambda command: False,
            ),
        ))
        self.assertTrue(routed)
        self.assertEqual(calls, ["ble_feature"])
        self.assertEqual(session.control_calls, [])

    def test_no_cloud_configured_lan_failure_ble_success(self):
        hass = FakeHass([], FakeSession([]))
        registry = unified.get_registry(hass)
        lan_identity = R.DeviceIdentity(
            source="lan", identifier=LAN_ID, verified_id=LAN_ID
        )
        ble_identity = R.DeviceIdentity(
            source="bluetooth", identifier=BLE_MAC, verified_id=LAN_ID
        )
        registry.register_local("lan-entry", lan_identity, Route.LAN)
        registry.register_local("ble-entry", ble_identity, Route.BLUETOOTH)
        self.assertEqual(
            len(registry.local_registrations_for(lan_identity)), 2
        )
        calls = []

        async def lan_fail(command):
            calls.append("lan")
            raise R.PreSendError("refused before send")

        async def ble_ok(command):
            calls.append("ble")

        registry.register_local_adapter(
            ble_identity,
            unified.local_adapter(Route.BLUETOOTH, ble_ok, source_id="ble-1", supports=True),
        )
        routed = run(unified.async_dispatch_local(
            hass, lan_identity,
            R.RoutedCommand(R.Operation("power"), power=True),
            unified.local_adapter(Route.LAN, lan_fail, source_id="lan-1", supports=True),
        ))
        self.assertTrue(routed)
        self.assertEqual(calls, ["lan", "ble"])

    def test_lookalike_adapter_never_collected(self):
        # Same SKU/name, no verified link: the Bluetooth adapter is
        # not a path for the LAN device, and dispatch stays direct.
        hass = FakeHass([], FakeSession([]))
        registry = unified.get_registry(hass)
        lan_identity = R.DeviceIdentity(
            source="lan", identifier=LAN_ID, verified_id=LAN_ID,
            sku="H6008", name="Lamp",
        )
        ble_identity = R.DeviceIdentity(
            source="bluetooth", identifier=LAN_ID,
            sku="H6008", name="Lamp",
        )
        calls = []

        async def ble_ok(command):
            calls.append("ble")

        registry.register_local_adapter(
            ble_identity,
            unified.local_adapter(Route.BLUETOOTH, ble_ok, source_id="ble-1", supports=True),
        )

        async def lan_ok(command):
            calls.append("lan")

        routed = run(unified.async_dispatch_local(
            hass, lan_identity,
            R.RoutedCommand(R.Operation("power"), power=True),
            unified.local_adapter(Route.LAN, lan_ok, source_id="lan-1", supports=True),
        ))
        self.assertFalse(routed)  # caller runs its direct local path
        self.assertEqual(calls, [])

    def test_uncertain_unsafe_lan_never_replayed_on_ble_or_cloud(self):
        hass, session, coord, registry, lan_identity = self._merged_lan_ble()
        ble_identity = R.DeviceIdentity(
            source="bluetooth", identifier=BLE_MAC
        )
        calls = []

        async def lan_uncertain(command):
            calls.append("lan")
            raise TimeoutError("reply lost after write")

        async def ble_ok(command):
            calls.append("ble")

        registry.register_local_adapter(
            ble_identity,
            unified.local_adapter(Route.BLUETOOTH, ble_ok, source_id="ble-1", supports=True),
        )
        with self.assertRaises(R.RouteCommandError) as ctx:
            run(unified.async_dispatch_local(
                hass, lan_identity,
                R.RoutedCommand(
                    R.Operation("start", R.CommandKind.APPLIANCE_START),
                    power=True,
                ),
                unified.local_adapter(
                    Route.LAN, lan_uncertain, source_id="lan-1", supports=True
                ),
            ))
        self.assertIs(ctx.exception.outcome, Outcome.UNCERTAIN)
        self.assertEqual(calls, ["lan"])
        self.assertEqual(session.control_calls, [])

    def test_uncertain_idempotent_lan_may_fall_back_to_ble(self):
        hass, session, coord, registry, lan_identity = self._merged_lan_ble()
        ble_identity = R.DeviceIdentity(
            source="bluetooth", identifier=BLE_MAC
        )
        calls = []

        async def lan_uncertain(command):
            calls.append("lan")
            raise TimeoutError("reply lost after write")

        async def ble_ok(command):
            calls.append("ble")

        registry.register_local_adapter(
            ble_identity,
            unified.local_adapter(Route.BLUETOOTH, ble_ok, source_id="ble-1", supports=True),
        )
        routed = run(unified.async_dispatch_local(
            hass, lan_identity,
            R.RoutedCommand(R.Operation("power"), power=False),
            unified.local_adapter(Route.LAN, lan_uncertain, source_id="lan-1", supports=True),
        ))
        self.assertTrue(routed)
        self.assertEqual(calls, ["lan", "ble"])
        self.assertEqual(session.control_calls, [])


class PreSendClassificationTests(unittest.TestCase):
    """R7: type/text alone never proves not-sent."""

    def test_classify_local_exception_matrix(self):
        class PlugAuthenticationError(Exception):
            pass

        class InsufficientEvidenceError(ValueError):
            pass

        for err in (
            ValueError("bad value"),
            TypeError("bad type"),
            KeyError("missing"),
            Exception("device unreachable"),
            Exception("command not sent"),
            PlugAuthenticationError("auth refused"),
            InsufficientEvidenceError("unproven"),
            TimeoutError("reply lost"),
        ):
            self.assertIs(
                unified.classify_local_exception(err), Outcome.UNCERTAIN, err
            )
            self.assertIs(R.classify_exception(err), Outcome.UNCERTAIN, err)
        self.assertIs(
            unified.classify_local_exception(R.PreSendError("preflight")),
            Outcome.DEFINITELY_NOT_SENT,
        )
        self.assertIs(
            unified.classify_local_exception(
                R.RouteCommandError(Outcome.REJECTED, "no")
            ),
            Outcome.REJECTED,
        )

    def test_write_then_raise_never_falls_back_unsafe(self):
        class PlugAuthenticationError(Exception):
            pass

        class InsufficientEvidenceError(ValueError):
            pass

        errors = [
            ValueError("bad value"),
            TypeError("bad type"),
            KeyError("missing"),
            Exception("device unreachable"),
            Exception("command not sent"),
            PlugAuthenticationError("auth refused"),
            InsufficientEvidenceError("unproven"),
        ]
        for error in errors:
            with self.subTest(error=repr(error)):
                writes = []
                cloud_writes = []

                async def write_then_raise(command, _error=error):
                    writes.append(1)  # frame already sent
                    raise _error

                async def cloud_ok(command):
                    cloud_writes.append(1)
                    return Outcome.SENT_UNCONFIRMED

                router = R.UnifiedDeviceRouter(
                    key="t", cloud_configured=True, cloud_backup_enabled=True
                )
                with self.assertRaises(R.RouteCommandError) as ctx:
                    run(router.async_execute(
                        R.RoutedCommand(
                            R.Operation(
                                "start", R.CommandKind.APPLIANCE_START
                            ),
                            power=True,
                        ),
                        [
                            unified.local_adapter(
                                Route.BLUETOOTH, write_then_raise, supports=True
                            ),
                            R.TransportAdapter(
                                route=Route.CLOUD, execute=cloud_ok, supports=True
                            ),
                        ],
                    ))
                self.assertIs(ctx.exception.outcome, Outcome.UNCERTAIN)
                self.assertEqual(writes, [1])
                self.assertEqual(cloud_writes, [])

    def test_explicit_pre_send_marker_allows_unsafe_fallback(self):
        cloud_writes = []

        async def refused(command):
            raise R.PreSendError("validated before any frame")

        async def cloud_ok(command):
            cloud_writes.append(1)
            return Outcome.SENT_UNCONFIRMED

        router = R.UnifiedDeviceRouter(
            key="t", cloud_configured=True, cloud_backup_enabled=True
        )
        result = run(router.async_execute(
            R.RoutedCommand(
                R.Operation("start", R.CommandKind.APPLIANCE_START),
                power=True,
            ),
            [
                unified.local_adapter(Route.BLUETOOTH, refused, supports=True),
                R.TransportAdapter(route=Route.CLOUD, execute=cloud_ok, supports=True),
            ],
        ))
        self.assertIs(result.decision.route, Route.CLOUD)
        self.assertEqual(cloud_writes, [1])

    def test_classify_cloud_exception_matrix(self):
        classify = cloud_coord_mod.classify_cloud_exception
        network = cloud_api.CloudApiError("Could not reach Govee cloud")
        network.__cause__ = ConnectionError("reset")
        self.assertIs(classify(network), Outcome.UNCERTAIN)
        http = cloud_api.CloudApiError("Govee cloud returned HTTP 500")
        self.assertIs(classify(http), Outcome.REJECTED)
        self.assertIs(
            classify(cloud_api.CloudAuthError("rejected")), Outcome.REJECTED
        )
        # Generic HomeAssistantError text/type proves nothing now.
        self.assertIs(
            classify(_HomeAssistantError("unreachable")), Outcome.UNCERTAIN
        )
        self.assertIs(
            classify(cloud_coord_mod._PreSendHomeAssistantError("refused")),
            Outcome.DEFINITELY_NOT_SENT,
        )


class WiringSourceTests(unittest.TestCase):
    def test_entities_dispatch_through_router(self):
        for name in ("light.py", "switch.py", "appliance_control_entities.py",
                     "cloud_entities.py"):
            source = (PKG / name).read_text()
            self.assertIn("async_dispatch_local", source, name) if name != "cloud_entities.py" else self.assertIn("router_for", source)
        for name in ("light.py", "appliance_control_entities.py"):
            source = (PKG / name).read_text()
            self.assertIn("projected_state", source, name)
            self.assertIn("subscribe_state", source, name)
            self.assertIn("register_local_adapter", source, name)
        flow = (PKG / "config_flow.py").read_text()
        self.assertIn("_cloud_device_option_fields", flow)
        self.assertIn("this device only", flow)
        init = (PKG / "__init__.py").read_text()
        self.assertIn("_routing_register", init)
        diag = (PKG / "diagnostics.py").read_text()
        self.assertIn("diagnostics_for_local", diag)
        docs = (ROOT / "docs" / "ROUTING.md").read_text()
        self.assertNotIn("Unified single-entity failover.** Today", docs)


class TwoModePolicyTests(unittest.TestCase):
    """0.6.5 two primary modes, request-level at the cloud boundary.

    FakeSession.calls records every HTTP request the real cloud
    client makes; assertions are on those requests, not router choice.
    """

    def _merged(self, options, local_error=None):
        entry = ble_entry()
        opts = {R.VERIFIED_LINKS_OPTION: {R.normalize_identifier(BLE_MAC): BLE_MAC}}
        opts.update(options)
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device()], local_entries=[entry], options=opts,
            state={BLE_MAC: {"powerSwitch": 1}},
        )
        register_local(registry, entry, Route.BLUETOOTH)
        local = FakeLocalCoordinator(hass)
        local.error = local_error
        entity = switch_mod.GoveeIceMakerSwitch(local)
        entity.hass = hass
        return hass, session, coord, registry, local, entity

    def test_new_automatic_backup_without_second_toggle(self):
        # Acceptance 2: new-semantics Automatic, local pre-send refusal
        # -> cloud backup request; healthy local first -> zero cloud.
        hass, session, coord, registry, local, entity = self._merged(
            {"automatic_cloud_backup": True},
            local_error=R.PreSendError("refused before send"),
        )
        run(coord.async_discover())
        run(entity.async_turn_off())
        self.assertEqual(len(session.control_calls), 1)
        self.assertFalse(coord.automatic_backup_migration_restricted)
        diag = coord.routing_diagnostics()
        self.assertTrue(diag["cloud_backup_enabled"])
        self.assertEqual(diag["startup_discovery"]["status"], "ok")
        self.assertFalse(diag["startup_discovery"]["gate_open"])

    def test_legacy_automatic_fallback_off_not_broadened(self):
        # Conservative migration: old Automatic + fallback off (and the
        # no-toggle-at-all variant) never gains cloud backup silently.
        for options in ({"cloud_fallback": False}, {}):
            hass, session, coord, registry, local, entity = self._merged(
                options, local_error=R.PreSendError("refused before send"))
            run(coord.async_discover())
            with self.assertRaises(Exception):
                run(entity.async_turn_off())
            self.assertEqual(session.control_calls, [], options)
            self.assertTrue(coord.automatic_backup_migration_restricted)
        # Legacy fallback on keeps working exactly as before.
        hass, session, coord, registry, local, entity = self._merged(
            {"cloud_fallback": True},
            local_error=R.PreSendError("refused before send"))
        run(coord.async_discover())
        run(entity.async_turn_off())
        self.assertEqual(len(session.control_calls), 1)

    def test_local_only_zero_cloud_after_startup_all_paths(self):
        # Acceptance 3+5: bounded discovery, then zero control/state/
        # scenes/inventory requests incl. after local failure.
        hass, session, coord, registry, local, entity = self._merged(
            {"connection_preference": "local_only",
             "automatic_cloud_backup": True},
            local_error=_BleakError("link down"),
        )
        run(coord.async_discover())
        self.assertEqual(len(session.calls), 1)  # inventory only
        self.assertTrue(session.calls[0][1].endswith("/user/devices"))
        with self.assertRaises(Exception):
            run(entity.async_turn_on())
        run(coord._async_update_data())
        run(coord.async_discover())  # periodic refresh refused
        device = coord.merged_devices[BLE_MAC]
        with self.assertRaises(Exception):
            run(coord.async_get_scenes(device))
        with self.assertRaises(Exception):
            run(coord.async_control(
                device, device.capabilities[0], 1))
        self.assertEqual(len(session.calls), 1)

    def test_local_only_discovery_failure_keeps_local_working(self):
        # Acceptance 4: auth/offline startup failure is recorded, gate
        # closes, local control still works, no cloud retry traffic.
        for status in (401, 429, 500):
            hass, session, coord, registry, local, entity = self._merged(
                {"connection_preference": "local_only"})
            orig = session.request
            session.request = lambda m, u, headers=None, json=None, s=status: (
                session.calls.append((m, u, json)),
                FakeResponse(status=s, payload={"code": s}),
            )[1]
            run(coord.async_discover())  # must not raise
            self.assertEqual(coord.startup_discovery_status, "failed")
            self.assertFalse(coord.startup_discovery_open)
            run(entity.async_turn_on())
            self.assertEqual(local.power_calls, [(True, 0)])
            run(coord._async_update_data())
            self.assertEqual(len(session.calls), 1, status)

    def test_local_only_discovery_timeout_and_cancellation_close_gate(self):
        hass, session, coord, registry, local, entity = self._merged(
            {"connection_preference": "local_only"})

        async def hang():
            await asyncio.sleep(60)
        coord.client.async_get_devices = hang
        orig_timeout = cloud_coord_mod.STARTUP_DISCOVERY_TIMEOUT_SECONDS
        cloud_coord_mod.STARTUP_DISCOVERY_TIMEOUT_SECONDS = 0.05
        try:
            run(coord.async_discover())
        finally:
            cloud_coord_mod.STARTUP_DISCOVERY_TIMEOUT_SECONDS = orig_timeout
        self.assertEqual(coord.startup_discovery_status, "failed")
        self.assertFalse(coord.startup_discovery_open)
        run(entity.async_turn_on())
        self.assertEqual(local.power_calls, [(True, 0)])

        hass, session, coord, registry, local, entity = self._merged(
            {"connection_preference": "local_only"})
        coord.client.async_get_devices = hang

        async def cancel_discovery():
            task = asyncio.create_task(coord.async_discover())
            await asyncio.sleep(0.01)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
        run(cancel_discovery())
        self.assertEqual(coord.startup_discovery_status, "cancelled")
        self.assertFalse(coord.startup_discovery_open)

    def test_reload_new_coordinator_reopens_only_startup_discovery(self):
        # Acceptance 6: reload = new coordinator; one discovery phase,
        # IDs/preference unchanged, then zero again.
        hass, session, _ce, coord, registry = make_cloud(
            devices=[light_device(CLOUD_ONLY_ID)],
            options={"connection_preference": "local_only"},
        )
        run(coord.async_discover())
        entity = cloud_ent_mod.GoveeCloudLight(
            coord, coord.devices[CLOUD_ONLY_ID])
        uid = entity._attr_unique_id
        hass2, session2, _ce2, coord2, _r2 = make_cloud(
            devices=[light_device(CLOUD_ONLY_ID)],
            options={"connection_preference": "local_only"},
        )
        run(coord2.async_discover())
        entity2 = cloud_ent_mod.GoveeCloudLight(
            coord2, coord2.devices[CLOUD_ONLY_ID])
        self.assertEqual(entity2._attr_unique_id, uid)
        run(coord2._async_update_data())
        self.assertEqual(len(session2.calls), 1)
        self.assertIs(coord2.connection_preference, Pref.LOCAL_ONLY)

    def test_mixed_per_device_local_only_skips_only_that_device(self):
        entry = ble_entry()
        hass, session, _ce, coord, registry = make_cloud(
            devices=[heater_device(), light_device(CLOUD_ONLY_ID)],
            local_entries=[entry],
            options={
                "automatic_cloud_backup": True,
                R.VERIFIED_LINKS_OPTION: {
                    R.normalize_identifier(BLE_MAC): BLE_MAC},
                R.DEVICE_PREFERENCES_OPTION: {
                    R.normalize_identifier(BLE_MAC): "local_only"},
            },
            state={BLE_MAC: {"powerSwitch": 1},
                   CLOUD_ONLY_ID: {"powerSwitch": 1}},
        )
        register_local(registry, entry, Route.BLUETOOTH)
        run(coord.async_discover())
        run(coord._async_update_data())
        polled = [c[2]["payload"]["device"] for c in session.state_calls]
        self.assertEqual(polled, [CLOUD_ONLY_ID])

    def test_cloud_traffic_policy_matrix(self):
        for kind in ("discovery", "state", "control", "scenes", "download"):
            self.assertFalse(
                R.cloud_traffic_permitted("local_only", kind), kind)
            self.assertTrue(
                R.cloud_traffic_permitted("automatic", kind), kind)
            self.assertTrue(
                R.cloud_traffic_permitted("cloud_only", kind), kind)
        self.assertTrue(R.cloud_traffic_permitted(
            "local_only", "discovery", startup_discovery_open=True))
        self.assertFalse(R.cloud_traffic_permitted(
            "local_only", "control", startup_discovery_open=True))
        self.assertTrue(R.resolve_cloud_backup_enabled(
            {"automatic_cloud_backup": True}))
        self.assertFalse(R.resolve_cloud_backup_enabled({}))
        self.assertTrue(R.resolve_cloud_backup_enabled(
            {"cloud_fallback": True}))


if __name__ == "__main__":
    unittest.main()
