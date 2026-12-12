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
_mod(
    "homeassistant.components.sensor",
    SensorEntity=type("SensorEntity", (), {}),
    SensorDeviceClass=enum.StrEnum(
        "SensorDeviceClass", {"ENUM": "enum", "TEMPERATURE": "temperature"}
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
        self.assertIs(router.last_outcome, Outcome.CONFIRMED_APPLIED)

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
        # Power off is absolute/idempotent; a pre-send refusal may
        # fall back.
        hass, session, coord, registry, local, entity = self._setup(
            local_error=ValueError("refused before send"),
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
            local_error=ValueError("refused before send"),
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

        return R.TransportAdapter(route=route, execute=execute)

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

    def test_routed_local_success_records_confirmed_state(self):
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
    def test_cloud_entity_local_only_refuses_control_but_polls(self):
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
        run(coord._async_update_data())  # read-only polling continues
        self.assertEqual(len(session.state_calls), 1)
        self.assertEqual(coord.devices[CLOUD_ONLY_ID].state["powerSwitch"], 1)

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


class WiringSourceTests(unittest.TestCase):
    def test_entities_dispatch_through_router(self):
        for name in ("light.py", "switch.py", "appliance_control_entities.py",
                     "cloud_entities.py"):
            source = (PKG / name).read_text()
            self.assertIn("async_dispatch_local", source, name) if name != "cloud_entities.py" else self.assertIn("router_for", source)
        flow = (PKG / "config_flow.py").read_text()
        self.assertIn("_cloud_device_option_fields", flow)
        self.assertIn("this device only", flow)
        init = (PKG / "__init__.py").read_text()
        self.assertIn("_routing_register", init)
        diag = (PKG / "diagnostics.py").read_text()
        self.assertIn("diagnostics_for_local", diag)
        docs = (ROOT / "docs" / "ROUTING.md").read_text()
        self.assertNotIn("Unified single-entity failover.** Today", docs)


if __name__ == "__main__":
    unittest.main()
