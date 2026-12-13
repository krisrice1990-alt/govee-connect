"""Lifecycle matrix (handoff section 7A), offline fake-transport tier.

Production functions are AST-extracted from __init__.py/config_flow.py
and executed against fakes (same style as test_r146_periphery): the
code under test is the production source text, only the HA/device
boundary is fake.  routing.py is imported for real (it is pure).

This is NOT real-HA proof.  The disposable-container counterpart is
tools/real_ha_lifecycle.py; see docs/REAL_HA_VALIDATION.md for which
rows are proven in real HA and which are only covered here.

Run: python3 -m unittest tests.test_lifecycle_matrix -v
"""

from __future__ import annotations

import ast
import asyncio
import enum
import importlib
import logging
import pathlib
import sys
import types
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gclc_lifecycle"


def run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


_pkg = types.ModuleType(PKG_NAME)
_pkg.__path__ = [str(PKG)]
sys.modules[PKG_NAME] = _pkg
routing = importlib.import_module(f"{PKG_NAME}.routing")


def _extract(filename, names, namespace=None):
    tree = ast.parse((PKG / filename).read_text())
    found = {}

    def visit(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                    and child.name in names:
                found[child.name] = child
            visit(child)

    visit(tree)
    missing = set(names) - set(found)
    assert not missing, (filename, missing)
    ns = {"__package__": PKG_NAME, "Any": object, "HomeAssistant": object,
          "GoveeBLEConfigEntry": object, "_LOGGER": logging.getLogger("t")}
    ns.update(namespace or {})
    module = ast.Module(body=[found[n] for n in names], type_ignores=[])
    exec(compile(module, str(PKG / filename), "exec"), ns)
    return ns


class FakeConfigEntries:
    def __init__(self, entries=()):
        self._entries = list(entries)
        self.updates = []
        self.forward_calls = []
        self.forward_error = None
        self.unload_ok = True

    def async_entries(self, domain):
        return list(self._entries)

    def async_update_entry(self, entry, **kwargs):
        self.updates.append(kwargs)
        if "data" in kwargs:
            entry.data = kwargs["data"]
        if "options" in kwargs:
            entry.options = kwargs["options"]
        if "version" in kwargs:
            entry.version = kwargs["version"]
        if "title" in kwargs:
            entry.title = kwargs["title"]

    async def async_forward_entry_setups(self, entry, platforms):
        self.forward_calls.append(list(platforms))
        if self.forward_error is not None:
            raise self.forward_error

    async def async_unload_platforms(self, entry, platforms):
        return self.unload_ok


def make_entry(**kw):
    entry = SimpleNamespace(
        entry_id=kw.get("entry_id", "e1"),
        unique_id=kw.get("unique_id", "AA:BB:CC:DD:EE:FF"),
        title=kw.get("title", "Govee H617A"),
        version=kw.get("version", 8),
        data=dict(kw.get("data", {})),
        options=dict(kw.get("options", {})),
        disabled_by=None,
        on_unload=[],
    )
    entry.async_on_unload = entry.on_unload.append
    if "runtime_data" in kw:
        entry.runtime_data = kw["runtime_data"]
    return entry


def make_hass(entries=()):
    return SimpleNamespace(
        config_entries=FakeConfigEntries(entries), data={}, is_stopping=False)


# ---------------------------------------------------------------- migration
def migrate_fn():
    return _extract("__init__.py", ["async_migrate_entry"], {
        "CONF_MODEL": "model",
        "CONF_EFFECT_FAMILIES": "effect_families",
        "CONF_EFFECT_CATEGORIES": "effect_categories",
        "CONF_PREFIX_EFFECT_NAMES": "prefix_effect_names",
        "CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS": "always_include_custom_effects",
        "_LEGACY_EXPERIMENTAL_OPTION": "experimental",
        "MODEL_PROFILES": {"H617A": object(), "H6008": object()},
        "resolve_model": lambda m: m if m in ("H617A", "H6008") else None,
        "default_effect_categories": lambda m: ("scene",),
    })["async_migrate_entry"]


class MigrationTests(unittest.TestCase):
    def test_v1_ble_strips_experimental_keeps_preference(self):
        hass, entry = make_hass(), make_entry(
            version=1, data={"model": "H617A"},
            options={"experimental": True,
                     "connection_preference": "local_only",
                     "effect_families": ["x"]})
        self.assertTrue(run(migrate_fn()(hass, entry)))
        self.assertEqual(entry.version, 8)
        self.assertNotIn("experimental", entry.options)
        self.assertNotIn("effect_families", entry.options)
        self.assertEqual(entry.options["connection_preference"], "local_only")
        self.assertEqual(entry.options["effect_categories"], ["scene"])

    def test_v7_lan_preserves_identity_data_and_options(self):
        hass = make_hass()
        entry = make_entry(
            version=7, unique_id="lan_192_0_2_10", title="LAN fixture",
            data={"lan_ip": "192.0.2.10", "lan_sku": "H6008",
                  "lan_device_id": ""},
            options={"connection_preference": "local_only", "fade": 1.5})
        self.assertTrue(run(migrate_fn()(hass, entry)))
        self.assertEqual(entry.version, 8)
        self.assertEqual(entry.unique_id, "lan_192_0_2_10")
        self.assertEqual(entry.data["lan_device_id"], "")
        self.assertNotIn("model", entry.data)  # no invented BLE model
        self.assertEqual(entry.options,
                         {"connection_preference": "local_only", "fade": 1.5})

    def test_v7_cloud_preserves_links_prefs_and_key(self):
        hass = make_hass()
        entry = make_entry(
            version=7, unique_id="cloud-acct", title="Govee Cloud",
            data={"transport": "cloud", "api_key": "k"},
            options={"connection_preference": "automatic",
                     routing.VERIFIED_LINKS_OPTION: {"AA01": "11:22:33:44:55:66"},
                     routing.DEVICE_PREFERENCES_OPTION: {"AA01": "local_only"}})
        self.assertTrue(run(migrate_fn()(hass, entry)))
        self.assertEqual(entry.data["api_key"], "k")
        self.assertEqual(entry.options["verified_device_links"],
                         {"AA01": "11:22:33:44:55:66"})
        self.assertEqual(entry.options["device_connection_preferences"],
                         {"AA01": "local_only"})

    def test_user_effect_categories_not_overwritten(self):
        hass, entry = make_hass(), make_entry(
            version=5, data={"model": "H617A"},
            options={"effect_categories": ["diy"],
                     "prefix_effect_names": True})
        run(migrate_fn()(hass, entry))
        self.assertEqual(entry.options["effect_categories"], ["diy"])
        self.assertTrue(entry.options["prefix_effect_names"])

    def test_unknown_model_and_title_fallback(self):
        hass, entry = make_hass(), make_entry(
            version=3, title="Kitchen H6008", data={},
            options={"connection_preference": "cloud_only"})
        run(migrate_fn()(hass, entry))
        self.assertEqual(entry.data["model"], "H6008")
        hass2, entry2 = make_hass(), make_entry(
            version=3, title="Mystery", data={"model": "H9999"},
            options={"connection_preference": "cloud_only"})
        self.assertTrue(run(migrate_fn()(hass2, entry2)))
        self.assertEqual(entry2.version, 8)
        self.assertEqual(entry2.options["connection_preference"], "cloud_only")

    def test_future_version_refused_untouched(self):
        hass, entry = make_hass(), make_entry(
            version=9, data={"model": "H617A", "future": 1},
            options={"future_opt": 2})
        self.assertFalse(run(migrate_fn()(hass, entry)))
        self.assertEqual(entry.version, 9)
        self.assertEqual(hass.config_entries.updates, [])
        self.assertEqual(entry.options, {"future_opt": 2})

    def test_migration_idempotent(self):
        hass, entry = make_hass(), make_entry(
            version=1, data={"model": "H617A"}, options={"experimental": 1})
        fn = migrate_fn()
        run(fn(hass, entry))
        first = (dict(entry.data), dict(entry.options))
        run(fn(hass, entry))
        self.assertEqual((dict(entry.data), dict(entry.options)), first)


# ------------------------------------------------------------------- setup
class FakeCoordinator:
    def __init__(self, *a, **kw):
        self.kwargs = kw
        self.shutdowns = 0
        self.cleanups = 0
        self.fail_at = None

    async def _maybe_fail(self, stage):
        if self.fail_at == stage:
            raise RuntimeError(f"boom at {stage}")

    async def async_discover(self):
        await self._maybe_fail("discover")

    async def async_setup(self):
        await self._maybe_fail("setup")

    async def async_config_entry_first_refresh(self):
        await self._maybe_fail("first_refresh")

    async def async_shutdown(self):
        self.shutdowns += 1

    def cleanup(self):
        self.cleanups += 1

    def repartition(self):
        pass


def setup_ns(coord_factory, events):
    class _Issue:
        pass

    ir = SimpleNamespace(
        async_create_issue=lambda *a, **k: events.append(("issue", a, k)),
        async_delete_issue=lambda *a, **k: events.append(("del_issue", a)),
        IssueSeverity=enum.StrEnum("S", {"ERROR": "error",
                                         "WARNING": "warning"}))
    bluetooth = SimpleNamespace(
        async_last_service_info=lambda hass, uid, connectable=True: None)
    return _extract(
        "__init__.py",
        ["async_setup_entry", "_async_setup_ble_entry",
         "_unsupported_model_issue_id", "_routing_register",
         "_routing_unregister"],
        {
            "asyncio": asyncio,
            "bluetooth": bluetooth,
            "ir": ir,
            "CONF_TRANSPORT": "transport", "TRANSPORT_CLOUD": "cloud",
            "CONF_LAN_IP": "lan_ip", "CONF_LAN_SKU": "lan_sku",
            "CONF_LAN_DEVICE_ID": "lan_device_id",
            "CONF_MODEL": "model",
            "CONF_CONNECTION_PREFERENCE": "connection_preference",
            "CONF_CONNECTION_MODE": "connection_mode",
            "CONF_REGISTER_EFFECT_STUDIO": "register_effect_studio",
            "CONF_H6102_APP_FIRMWARE": "fw", "CONF_H6102_APP_HARDWARE": "hw",
            "CONF_H6102_PACT": "pact",
            "CONNECTION_MODE_RELEASE": "release",
            "DOMAIN": "govee_connect",
            "CLOUD_PLATFORMS": ["cloud"], "LAN_PLATFORMS": ["lan"],
            "BLE_PLATFORMS": ["ble"], "APPLIANCE_PLATFORMS": ["app"],
            "PASSIVE_SENSOR_PLATFORMS": ["sensor"],
            "GoveeCloudCoordinator": coord_factory,
            "GoveeApplianceCoordinator": coord_factory,
            "GoveePassiveSensorCoordinator": coord_factory,
            "GoveeBLECoordinator": coord_factory,
            "GoveeLANCoordinator": coord_factory,
            "GoveeGatewayCoordinator": coord_factory,
            "GATEWAY_PLATFORMS": ["gateway"],
            "H5199Coordinator": coord_factory,
            "H5199_PLATFORMS": ["h5199"],
            "H5199_MODELS": {"H5196", "H5199"},
            "is_gateway_model": lambda m: m in ("H5042", "H5043", "H5044"),
            "sensor_model_from_ble_name":
                lambda m: m if m == "H5107" else None,
            "is_appliance_model": lambda m: m == "H5083",
            "resolve_model": lambda m: m if m == "H617A" else None,
            "model_from_ble_name": lambda name: None,
            "supported_effect_categories": lambda m: (),
            "effect_families_from_options": lambda m, o: (),
            "effect_categories_from_options": lambda m, o: (),
            "prefix_effect_names_from_options": lambda o: False,
            "always_include_custom_effects_from_options": lambda o: False,
            "editor_url": lambda eid: None,
            "get_effect_backend": lambda hass: None,
            "async_guard_dreamview_entry": _false,
            "_maybe_flag_music_mode_replaced": lambda hass, entry: None,
            "_async_cleanup_legacy_entities": _noop,
            "_async_migrate_entry_model": _noop,
            "_async_update_editor_panel": _noop,
            "local_identity": routing.local_identity,
            "Route": routing.Route,
            "get_registry": lambda hass: hass.registry,
            "peek_registry": lambda hass: getattr(hass, "registry", None),
            "ConfigEntryNotReady": type("ConfigEntryNotReady", (Exception,), {}),
            "dt_util": SimpleNamespace(utcnow=lambda: None),
            "async_call_later": lambda hass, d, cb: (lambda: None),
            "callback": lambda fn: fn,
            "CALLBACK_TYPE": object,
        })


async def _false(*a, **k):
    return False


async def _noop(*a, **k):
    return None


class FakeRegistry:
    def __init__(self):
        self.locals = {}
        self.cloud = None
        self.listeners = []

    def register_local(self, entry_id, identity, route, preference=None,
                       available=None):
        self.locals[entry_id] = (identity, route, preference)

    def unregister_local(self, entry_id):
        self.locals.pop(entry_id, None)

    def register_cloud(self, coordinator):
        self.cloud = coordinator

    def unregister_cloud(self, coordinator):
        if self.cloud is coordinator:
            self.cloud = None

    def add_listener(self, cb):
        self.listeners.append(cb)
        return lambda: self.listeners.remove(cb)


def lan_factory(coord, captured):
    class _LAN:
        @staticmethod
        async def async_create(hass, ip, sku, uid, expected_device_id=None,
                               on_identity_captured=None):
            captured.update(ip=ip, sku=sku, uid=uid,
                            expected=expected_device_id,
                            on_identity=on_identity_captured)
            if coord.fail_at == "create":
                raise RuntimeError("boom at create")
            return coord
    return _LAN


class SetupFailureTests(unittest.TestCase):
    def _hass(self):
        hass = make_hass()
        hass.registry = FakeRegistry()
        return hass

    def _lan_entry(self):
        return make_entry(
            unique_id="lan_192_0_2_10", title="LAN",
            data={"lan_ip": "192.0.2.10", "lan_sku": "H6008",
                  "lan_device_id": ""},
            options={"connection_preference": "local_only"})

    def test_lan_forward_failure_cleans_up(self):
        coord, events, captured = FakeCoordinator(), [], {}
        hass = self._hass()
        hass.config_entries.forward_error = RuntimeError("platform boom")
        ns = setup_ns(lan_factory(coord, captured), events)
        with self.assertRaises(RuntimeError):
            run(ns["async_setup_entry"](hass, self._lan_entry()))
        self.assertEqual(coord.cleanups, 1)
        self.assertEqual(hass.registry.locals, {})

    def test_lan_setup_failure_cleans_up(self):
        coord, events, captured = FakeCoordinator(), [], {}
        coord.fail_at = "setup"
        hass = self._hass()
        ns = setup_ns(lan_factory(coord, captured), events)
        with self.assertRaises(RuntimeError):
            run(ns["async_setup_entry"](hass, self._lan_entry()))
        self.assertEqual(coord.cleanups, 1)
        self.assertEqual(hass.registry.locals, {})

    def test_lan_create_failure_no_crash_no_registration(self):
        coord, events, captured = FakeCoordinator(), [], {}
        coord.fail_at = "create"
        hass = self._hass()
        ns = setup_ns(lan_factory(coord, captured), events)
        with self.assertRaises(RuntimeError):
            run(ns["async_setup_entry"](hass, self._lan_entry()))
        self.assertEqual(hass.registry.locals, {})

    def test_lan_success_and_fingerprint_capture(self):
        coord, events, captured = FakeCoordinator(), [], {}
        hass = self._hass()
        entry = self._lan_entry()
        ns = setup_ns(lan_factory(coord, captured), events)
        self.assertTrue(run(ns["async_setup_entry"](hass, entry)))
        self.assertIn("e1", hass.registry.locals)
        # First bind captures the reported fingerprint into the entry;
        # unique_id (hence entity IDs) must not move.
        captured["on_identity"]("AABBCCDDEEFF")
        self.assertEqual(entry.data["lan_device_id"], "AABBCCDDEEFF")
        self.assertEqual(entry.unique_id, "lan_192_0_2_10")
        updates = len(hass.config_entries.updates)
        captured["on_identity"]("AABBCCDDEEFF")  # same id: no rewrite
        self.assertEqual(len(hass.config_entries.updates), updates)

    def test_lan_bad_types_refused(self):
        coord, events, captured = FakeCoordinator(), [], {}
        hass = self._hass()
        entry = make_entry(data={"lan_ip": 123, "lan_sku": "H6008"})
        ns = setup_ns(lan_factory(coord, captured), events)
        self.assertFalse(run(ns["async_setup_entry"](hass, entry)))
        self.assertEqual(captured, {})

    def test_ble_first_refresh_failure_shuts_down(self):
        made = []

        def factory(*a, **k):
            coord = FakeCoordinator(*a, **k)
            coord.fail_at = "first_refresh"
            made.append(coord)
            return coord

        hass, events = self._hass(), []
        ns = setup_ns(factory, events)
        entry = make_entry(data={"model": "H617A"})
        with self.assertRaises(RuntimeError):
            run(ns["async_setup_entry"](hass, entry))
        self.assertEqual(made[0].shutdowns, 1)
        self.assertEqual(hass.registry.locals, {})

    def test_ble_forward_failure_shuts_down(self):
        made = []

        def factory(*a, **k):
            coord = FakeCoordinator(*a, **k)
            made.append(coord)
            return coord

        hass, events = self._hass(), []
        hass.config_entries.forward_error = RuntimeError("platform boom")
        ns = setup_ns(factory, events)
        with self.assertRaises(RuntimeError):
            run(ns["async_setup_entry"](hass, make_entry(data={"model": "H617A"})))
        self.assertEqual(made[0].shutdowns, 1)
        self.assertEqual(hass.registry.locals, {})

    def test_ble_unsupported_model_refused_with_issue(self):
        hass, events = self._hass(), []
        ns = setup_ns(FakeCoordinator, events)
        entry = make_entry(data={"model": "H9999"})
        self.assertFalse(run(ns["async_setup_entry"](hass, entry)))
        self.assertTrue(any(e[0] == "issue" for e in events))

    def test_cloud_discover_failure_shuts_down(self):
        made = []

        def factory(*a, **k):
            coord = FakeCoordinator(*a, **k)
            coord.fail_at = "discover"
            made.append(coord)
            return coord

        hass, events = self._hass(), []
        ns = setup_ns(factory, events)
        entry = make_entry(data={"transport": "cloud", "api_key": "k"})
        with self.assertRaises(RuntimeError):
            run(ns["async_setup_entry"](hass, entry))
        self.assertEqual(made[0].shutdowns, 1)
        self.assertIsNone(hass.registry.cloud)

    def test_appliance_and_sensor_forward_failure_shut_down(self):
        for model in ("H5083", "H5107"):
            made = []

            def factory(*a, **k):
                coord = FakeCoordinator(*a, **k)
                made.append(coord)
                return coord

            hass, events = self._hass(), []
            hass.config_entries.forward_error = RuntimeError("platform boom")
            ns = setup_ns(factory, events)
            with self.assertRaises(RuntimeError):
                run(ns["async_setup_entry"](
                    hass, make_entry(data={"model": model})))
            self.assertEqual(made[0].shutdowns, 1, model)
            self.assertEqual(hass.registry.locals, {}, model)

    def test_cloud_reregister_listener_removed_on_unload_callback(self):
        # Reload path: setup registers one repartition listener and
        # hands HA the remover via async_on_unload; running it (as HA
        # does on unload) must leave zero listeners, so a reload does
        # not stack duplicates.
        hass, events = self._hass(), []
        ns = setup_ns(FakeCoordinator, events)
        entry = make_entry(data={"transport": "cloud", "api_key": "k"})
        self.assertTrue(run(ns["async_setup_entry"](hass, entry)))
        self.assertEqual(len(hass.registry.listeners), 1)
        for cb in entry.on_unload:
            cb()
        self.assertEqual(hass.registry.listeners, [])


# ------------------------------------------------------------------ remove
class RemoveTests(unittest.TestCase):
    def _ns(self, events, backend=None):
        ir = SimpleNamespace(
            async_delete_issue=lambda *a, **k: events.append(("del", a[2])))
        return _extract("__init__.py",
                        ["async_remove_entry", "_unsupported_model_issue_id"],
                        {
                            "asyncio": asyncio, "ir": ir,
                            "DOMAIN": "govee_connect",
                            "CONF_TRANSPORT": "transport",
                            "TRANSPORT_CLOUD": "cloud",
                            "CONF_LAN_IP": "lan_ip", "CONF_MODEL": "model",
                            "_routing_unregister":
                                lambda hass, e: events.append(("unreg", e.entry_id)),
                            "clear_availability_log_state":
                                lambda hass, uid: events.append(("avail", uid)),
                            "clear_stale_gatt_recovery":
                                lambda hass, uid: events.append(("gatt", uid)),
                            "sensor_model_from_ble_name":
                                lambda m: m if m == "H5107" else None,
                            "is_appliance_model": lambda m: m == "H5083",
                            "is_gateway_model":
                                lambda m: m in ("H5042", "H5043", "H5044"),
                            "H5199_MODELS": {"H5196", "H5199"},
                            "async_cleanup_dreamview_claims_on_entry_removed":
                                _noop,
                            "get_effect_backend": lambda hass: backend,
                            "_async_update_editor_panel": _noop,
                        })

    def test_remove_branches_unregister(self):
        for data in ({"transport": "cloud"}, {"lan_ip": "192.0.2.10"},
                     {"model": "H5107"}, {"model": "H5083"}):
            events = []
            ns = self._ns(events)
            run(ns["async_remove_entry"](make_hass(), make_entry(data=data)))
            self.assertIn(("unreg", "e1"), events, data)

    def test_remove_ble_clears_effect_stores(self):
        deleted = []

        def store(name):
            async def _delete(entry_id):
                deleted.append(name)
            return SimpleNamespace(async_delete_device=_delete,
                                   async_clear_config_entry=_delete)

        backend = SimpleNamespace(
            scene_defaults=store("scene"), template_defaults=store("tpl"),
            active_workspaces=store("ws"), device_cache=store("cache"),
            deployments=store("deploy"), user_state=store("user"))
        events = []
        ns = self._ns(events, backend=backend)
        run(ns["async_remove_entry"](
            make_hass(), make_entry(data={"model": "H617A"})))
        self.assertEqual(sorted(deleted),
                         ["cache", "deploy", "scene", "tpl", "user", "ws"])


# ------------------------------------------------------- link / unlink merge
class LinkMergeTests(unittest.TestCase):
    """_merge_cloud_device_options against real routing parsers."""

    def _flow(self, options, local_entries, devices):
        cloud_entry = make_entry(entry_id="cloud1", unique_id="cloud-acct",
                                 data={"transport": "cloud"},
                                 options=options)
        cloud_entry.runtime_data = SimpleNamespace(account_devices=devices)
        hass = make_hass([cloud_entry, *local_entries])
        return SimpleNamespace(config_entry=cloud_entry, hass=hass)

    def _merge(self, flow, user_input):
        ns = _extract(
            "config_flow.py",
            ["_merge_cloud_device_options", "_link_candidate_problem",
             "_is_passive_sensor_entry", "_local_entry_sku"],
            {"CONF_MODEL": "model", "CONF_LAN_SKU": "lan_sku",
             "DOMAIN": "govee_connect",
             "sensor_model_from_ble_name":
                 lambda m: m if m == "H5107" else None})
        return ns["_merge_cloud_device_options"](flow, user_input)

    def _device(self, device="AA01", sku="H617A"):
        return SimpleNamespace(device=device, sku=sku, name="Strip")

    def _local(self, uid="11:22:33:44:55:66", model="H617A", entry_id="l1"):
        return make_entry(entry_id=entry_id, unique_id=uid,
                          title="Local strip", data={"model": model})

    def test_link_then_unlink_preserves_unshown(self):
        flow = self._flow(
            {routing.VERIFIED_LINKS_OPTION: {"BB02": "22:33:44:55:66:77"},
             routing.DEVICE_PREFERENCES_OPTION: {"BB02": "local_only"}},
            [self._local()], [self._device()])
        options, error = self._merge(
            flow, {"device_link__AA01": "11:22:33:44:55:66",
                   "device_pref__AA01": "cloud_only"})
        self.assertIsNone(error)
        self.assertEqual(options[routing.VERIFIED_LINKS_OPTION]["AA01"],
                         "11:22:33:44:55:66")
        self.assertEqual(options[routing.VERIFIED_LINKS_OPTION]["BB02"],
                         "22:33:44:55:66:77")  # unshown preserved
        # Unlink: shown field back to "" removes only that link.
        flow.config_entry.options = options
        options2, error2 = self._merge(flow, {"device_link__AA01": ""})
        self.assertIsNone(error2)
        self.assertNotIn("AA01", options2[routing.VERIFIED_LINKS_OPTION])
        self.assertEqual(options2[routing.VERIFIED_LINKS_OPTION]["BB02"],
                         "22:33:44:55:66:77")
        self.assertEqual(options2[routing.DEVICE_PREFERENCES_OPTION]["BB02"], "local_only")

    def test_one_local_two_cloud_refused(self):
        flow = self._flow(
            {routing.VERIFIED_LINKS_OPTION: {"BB02": "11:22:33:44:55:66"}},
            [self._local()], [self._device(), self._device("BB02")])
        options, error = self._merge(
            flow, {"device_link__AA01": "11:22:33:44:55:66"})
        self.assertIsNone(options)
        self.assertEqual(error, "link_conflict")

    def test_sku_mismatch_and_unknown_local_refused(self):
        flow = self._flow({}, [self._local(model="H6008")], [self._device()])
        options, error = self._merge(
            flow, {"device_link__AA01": "11:22:33:44:55:66"})
        self.assertEqual((options, error), (None, "link_mismatch"))
        flow2 = self._flow({}, [], [self._device()])
        options2, error2 = self._merge(
            flow2, {"device_link__AA01": "99:99:99:99:99:99"})
        self.assertEqual((options2, error2), (None, "link_mismatch"))


if __name__ == "__main__":
    unittest.main()


class LicenceConsistencyTests(unittest.TestCase):
    """Every shipped third-party licence file is named in NOTICE, and
    licence-blocked / not-yet-inspected sources are not claimed as
    copied.  Guards the fork/licence ledger against silent drift."""

    def test_licence_files_referenced_in_notice(self):
        notice = (ROOT / "NOTICE").read_text()
        licence_files = [ROOT / "LICENSE", ROOT / "LICENSE.homebridge-govee-MIT"]
        licence_files += sorted(PKG.glob("LICENSE.*"))
        self.assertGreaterEqual(len(licence_files), 8)
        for path in licence_files:
            self.assertTrue(path.is_file(), path)
            self.assertIn(path.name, notice, path.name)

    def test_uninspected_sources_not_claimed_copied(self):
        notice = (ROOT / "NOTICE").read_text()
        # Brady-Woods landed in investigation batch 1 with its MIT
        # licence file kept beside the code; BeauJBurroughs (public,
        # no licence file) is still only a lead and must not be
        # claimed as a copied source.
        # Batch 5: Brady-Woods govee-ble-local 1.10.0 generated
        # routes were inspected and derived from, with licence
        # file shipped; BeauJBurroughs (public, no licence file)
        # still must not be claimed as copied.
        copied_section = notice.split("Dependencies (not vendored)")[0]
        self.assertIn("Brady-Woods/govee-ble-local", copied_section)
        self.assertIn("LICENSE.brady-woods-MIT", copied_section)
        self.assertIn("Brady-Woods/govee-ble-local", copied_section)
        self.assertIn("LICENSE.govee-ble-local-MIT", copied_section)
        self.assertNotIn("BeauJBurroughs", copied_section)
