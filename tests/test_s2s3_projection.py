"""S2/S3 regression tests: local report feeder + report generations.

S3: fresh unchanged local reports (new report generation, receipt,
or confirmed readback) reconcile cross-route expectations; cached
re-emissions (same generation / fresh=False / legacy unchanged
inside the settle window) do not; delayed pre-command replies stay
rejectable via command-generation causality.

S2: retained appliance/plug power entities are fed by actual local
reports at the coordinator/report boundary (real frame decoder ->
coordinator stamp -> entity callback -> projection), with
per-outlet identity and honest unknown/assumed state.

Offline only, fake transports, no hardware claim.  Reuses the
unified-routing harness (production coordinators/entities, stubbed
Home Assistant).
"""

from __future__ import annotations

import asyncio
import importlib
import time
import unittest

try:
    from tests import test_unified_routing as t
except ImportError:  # discover -s tests
    import test_unified_routing as t  # type: ignore[no-redef]

R = t.R
Route = R.Route
Pref = R.ConnectionPreference
unified = t.unified
run = t.run

plug_protocol = importlib.import_module("gcu.plug_protocol")
appliance_protocol = importlib.import_module("gcu.appliance_protocol")

BLE_MAC = t.BLE_MAC
IDENTITY = R.DeviceIdentity(source="bluetooth", identifier=BLE_MAC)


# -- HA entity lifecycle surface the stub coordinator entity lacks ----
# (real CoordinatorEntity registers the coordinator listener and
# runs async_on_remove callbacks on removal; mirror that here so
# subscribe/unsubscribe across reload is exercised for real).
def _patch_entity_lifecycle() -> None:
    cls = t._CoordinatorEntity
    if getattr(cls, "_s2s3_lifecycle", False):
        return
    cls._s2s3_lifecycle = True

    async def async_added_to_hass(self):
        self._on_remove_callbacks = []
        self.write_count = 0
        coordinator = getattr(self, "coordinator", None)
        add_listener = getattr(coordinator, "async_add_listener", None)
        handler = getattr(self, "_handle_coordinator_update", None)
        self._remove_coordinator_listener = (
            add_listener(handler)
            if add_listener is not None and handler is not None
            else None
        )

    async def async_will_remove_from_hass(self):
        remove = getattr(self, "_remove_coordinator_listener", None)
        if remove is not None:
            remove()
            self._remove_coordinator_listener = None
        for callback in list(getattr(self, "_on_remove_callbacks", [])):
            callback()
        self._on_remove_callbacks = []

    def async_on_remove(self, callback):
        if not hasattr(self, "_on_remove_callbacks"):
            self._on_remove_callbacks = []
        self._on_remove_callbacks.append(callback)
        return callback

    def async_write_ha_state(self):
        self.write_count = getattr(self, "write_count", 0) + 1

    cls.async_added_to_hass = async_added_to_hass
    cls.async_will_remove_from_hass = async_will_remove_from_hass
    cls.async_on_remove = async_on_remove
    cls.async_write_ha_state = async_write_ha_state


_patch_entity_lifecycle()


def power_frame(on: bool) -> bytearray:
    """Real appliance power-reply frame (AA 01 <on>)."""
    return bytearray(
        appliance_protocol.build_legacy_frame(
            0xAA, 0x01, bytes((1 if on else 0,))
        )
    )


def plug_state_frame(mask: int) -> bytearray:
    """Real plug switch readback frame (AA 01 <mask>)."""
    return bytearray(plug_protocol.build_frame(0xAA, 0x01, bytes((mask,))))


class FakeBleClient:
    is_connected = True

    def __init__(self, on_write=None):
        self.writes = []
        self.on_write = on_write

    async def write_gatt_char(self, uuid, data, response=False):
        self.writes.append(bytes(data))
        if self.on_write is not None:
            self.on_write(bytes(data))

    async def disconnect(self):
        self.is_connected = False


def merged_appliance(*, model="H7130", preference=None, session_state=None):
    """Merged BLE appliance + cloud, real appliance coordinator."""
    entry = t.ble_entry()
    options = {
        "cloud_fallback": True,
        R.VERIFIED_LINKS_OPTION: {R.normalize_identifier(BLE_MAC): BLE_MAC},
    }
    if preference is not None:
        options[R.DEVICE_PREFERENCES_OPTION] = {
            R.normalize_identifier(BLE_MAC): preference
        }
    hass, session, _ce, coord, registry = t.make_cloud(
        devices=[t.heater_device(sku=model)],
        local_entries=[entry],
        options=options,
        state=session_state,
    )
    t.register_local(registry, entry, Route.BLUETOOTH)
    run(coord.async_discover())
    appliance = t.appliance_coord_mod.GoveeApplianceCoordinator(
        hass, BLE_MAC, model
    )
    router = coord.router_for(coord.merged_devices[BLE_MAC])
    return hass, session, coord, registry, appliance, router


def set_preference(coord, value):
    """Change per-device preference the production way (options)."""
    coord.entry.options[R.DEVICE_PREFERENCES_OPTION] = {
        R.normalize_identifier(BLE_MAC): value
    }


def added(entity, hass):
    entity.hass = hass
    run(entity.async_added_to_hass())
    return entity


# ---------------------------------------------------------------------------
# S3: report generation / receipt / causality evidence
# ---------------------------------------------------------------------------


class FreshReportTests(unittest.TestCase):
    def _registry_with_cloud_expectation(self):
        registry = unified.RoutingRegistry()
        last = registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted={}, report_generation=1, report_stream="ble",
            received_at=1000.0,
        )
        router = registry._router_for_identity(IDENTITY, create=True)
        router.note_state(
            "powerSwitch", 1, observed_at=1001.0,
            source=Route.CLOUD, expectation=True,
        )
        return registry, router, last

    def test_fresh_unchanged_off_after_cloud_on(self):
        registry, router, last = self._registry_with_cloud_expectation()
        self.assertIs(registry.projected_state(IDENTITY)["power"], True)
        # Same value as last noted, but a newer report generation:
        # fresh evidence, reconciles immediately cross-route.
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, report_generation=2, report_stream="ble",
            received_at=1002.0,
        )
        projection = registry.projected_state(IDENTITY)
        self.assertIs(projection["power"], False)
        provenance = projection["provenance"]["powerSwitch"]
        self.assertEqual(provenance["source"], "bluetooth")
        self.assertFalse(provenance["expectation"])
        self.assertEqual(provenance["report_generation"], 2)

    def test_ble_report_after_lan_target_and_vice_versa(self):
        for command_route, report_route in (
            (Route.LAN, Route.BLUETOOTH),
            (Route.BLUETOOTH, Route.LAN),
        ):
            registry = unified.RoutingRegistry()
            last = registry.note_local_report(
                IDENTITY, {"powerSwitch": 0}, route=report_route,
                last_noted={}, report_generation=1,
                report_stream="stream", received_at=1000.0,
            )
            router = registry._router_for_identity(IDENTITY, create=True)
            router.note_state(
                "powerSwitch", 1, observed_at=1001.0,
                source=command_route, expectation=True,
            )
            registry.note_local_report(
                IDENTITY, {"powerSwitch": 0}, route=report_route,
                last_noted=last, report_generation=2,
                report_stream="stream", received_at=1002.0,
            )
            self.assertIs(
                registry.projected_state(IDENTITY)["power"], False,
                (command_route, report_route),
            )

    def test_matching_fresh_report_clears_expectation(self):
        registry, router, last = self._registry_with_cloud_expectation()
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 1}, route=Route.BLUETOOTH,
            last_noted=last, report_generation=2, report_stream="ble",
            received_at=1001.0,  # equal timestamp still clears
            confirmed=True,
        )
        projection = registry.projected_state(IDENTITY)
        self.assertIs(projection["power"], True)
        provenance = projection["provenance"]["powerSwitch"]
        self.assertFalse(provenance["expectation"])
        self.assertTrue(provenance["confirmed"])
        self.assertEqual(provenance["source"], "bluetooth")

    def test_confirmed_true_honoured_without_generation(self):
        # The review probe shape: unchanged value, confirmed=True.
        registry = unified.RoutingRegistry()
        last = registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted={},
        )
        router = registry._router_for_identity(IDENTITY, create=True)
        router.note_state(
            "powerSwitch", 1, observed_at=time.time(),
            source=Route.CLOUD, expectation=True,
        )
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, confirmed=True,
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], False)

    def test_stale_cache_reemissions_do_not_reconcile(self):
        registry, router, last = self._registry_with_cloud_expectation()
        # Same generation re-presented: cache re-emission.
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, report_generation=1, report_stream="ble",
            received_at=1010.0,
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], True)
        # Explicitly not fresh.
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, fresh=False, received_at=1010.0,
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], True)
        # Legacy caller, unchanged, inside the settle window.
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, received_at=1001.5,
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], True)
        # Legacy caller after the expectation settled: repeated
        # local truth wins over an unconfirmed target (no stuck
        # expectation for callers without generation evidence).
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, received_at=1005.0,
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], False)

    def test_delayed_precommand_reply_rejectable(self):
        registry = unified.RoutingRegistry()
        last = registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted={}, report_generation=1, report_stream="ble",
            received_at=1000.0,
        )
        # Status query issued before the cloud command.
        token = registry.report_token(IDENTITY, Route.BLUETOOTH)
        router = registry._router_for_identity(IDENTITY, create=True)
        router.note_state(
            "powerSwitch", 1, observed_at=1001.0,
            source=Route.CLOUD, expectation=True,
        )
        # Its reply arrives late with a newer generation, but its
        # causality predates the command: rejected.
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, report_generation=2, report_stream="ble",
            received_at=1010.0, report_token=token,
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], True)
        # A genuinely post-command report reconciles.
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, report_generation=3, report_stream="ble",
            received_at=1011.0,
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], False)

    def test_newer_generation_equal_value_refreshes_evidence(self):
        registry = unified.RoutingRegistry()
        last = registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted={}, report_generation=1, report_stream="ble",
            received_at=1000.0,
        )
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, report_generation=2, report_stream="ble",
            received_at=1005.0,
        )
        provenance = registry.projected_state(IDENTITY)["provenance"][
            "powerSwitch"
        ]
        self.assertEqual(provenance["observed_at"], 1005.0)
        self.assertEqual(provenance["report_generation"], 2)
        # And a fresh equal-value report beats a cloud observation.
        router = registry._router_for_identity(IDENTITY, create=True)
        router.note_state(
            "powerSwitch", 1, observed_at=1006.0, source=Route.CLOUD,
        )
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted=last, report_generation=3, report_stream="ble",
            received_at=1007.0,
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], False)

    def test_uncertain_unsafe_command_not_replayed_after_report(self):
        registry = unified.RoutingRegistry()
        router = registry._router_for_identity(IDENTITY, create=True)
        router.cloud_configured = True
        router.cloud_backup_enabled = True
        calls = []

        async def local_uncertain(command):
            calls.append("local")
            raise R.RouteCommandError(R.CommandOutcome.UNCERTAIN, "lost")

        async def cloud(command):
            calls.append("cloud")

        command = R.RoutedCommand(
            R.Operation("appliance_power_on", R.CommandKind.APPLIANCE_START),
            power=True,
        )
        with self.assertRaises(R.RouteCommandError):
            run(router.async_execute(command, [
                unified.local_adapter(Route.BLUETOOTH, local_uncertain, supports=True),
                unified.local_adapter(Route.CLOUD, cloud, supports=True),
            ]))
        self.assertEqual(calls, ["local"])  # never blindly resent
        self.assertIs(registry.projected_state(IDENTITY)["power"], True)
        # Fresh local truth reconciles; still no replay.
        registry.note_local_report(
            IDENTITY, {"powerSwitch": 0}, route=Route.BLUETOOTH,
            last_noted={}, report_generation=1, report_stream="ble",
        )
        self.assertIs(registry.projected_state(IDENTITY)["power"], False)
        self.assertEqual(calls, ["local"])


# ---------------------------------------------------------------------------
# S2: appliance/plug power feeder through the real entity callback
# ---------------------------------------------------------------------------


class AppliancePowerFeederTests(unittest.TestCase):
    def test_cloud_on_then_newer_local_off_via_decoder_and_callback(self):
        hass, session, coord, registry, appliance, router = (
            merged_appliance(preference="cloud_only")
        )
        entity = added(t.switch_mod.GoveeIceMakerSwitch(appliance), hass)
        run(entity.async_turn_on())
        self.assertEqual(len(session.control_calls), 1)
        self.assertTrue(entity.is_on)
        self.assertTrue(entity.assumed_state)  # unconfirmed target
        # Local recovery: preference back to Automatic, device
        # reports OFF through the real notify decoder; the
        # coordinator stamp + entity callback feed the projection.
        set_preference(coord, "automatic")
        appliance._notify(0, power_frame(False))
        self.assertFalse(entity.is_on)
        self.assertFalse(entity.assumed_state)
        provenance = unified.projected_state(hass, IDENTITY)["provenance"][
            "powerSwitch"
        ]
        self.assertEqual(provenance["source"], "bluetooth")
        self.assertTrue(provenance["confirmed"])
        self.assertIsNotNone(provenance["report_generation"])
        # Cached snapshot re-emission cannot snap it back or
        # refresh the evidence generation.
        generation = appliance.power_report_generation
        appliance.async_set_updated_data(appliance.snapshot())
        self.assertFalse(entity.is_on)
        self.assertEqual(
            unified.projected_state(hass, IDENTITY)["provenance"][
                "powerSwitch"
            ]["report_generation"],
            generation,
        )

    def test_local_reconnect_while_cloud_unavailable(self):
        hass, session, coord, registry, appliance, router = (
            merged_appliance(preference="cloud_only")
        )
        entity = added(t.switch_mod.GoveeIceMakerSwitch(appliance), hass)
        run(entity.async_turn_on())
        self.assertTrue(entity.is_on)
        # Cloud becomes unavailable; local reconnect reports OFF.
        coord.merged_devices[BLE_MAC].online = False
        set_preference(coord, "automatic")
        appliance._notify(0, power_frame(False))
        self.assertFalse(entity.is_on)
        # And local control works again with zero new cloud writes.
        client = FakeBleClient()
        appliance._client = client
        run(entity.async_turn_on())
        self.assertEqual(len(session.control_calls), 1)
        self.assertTrue(client.writes)
        self.assertTrue(entity.is_on)
        appliance._notify(0, power_frame(True))  # readback confirms
        self.assertTrue(entity.is_on)
        self.assertFalse(entity.assumed_state)

    def test_local_only_after_prior_cloud_use(self):
        hass, session, coord, registry, appliance, router = (
            merged_appliance(preference="cloud_only")
        )
        entity = added(t.switch_mod.GoveeIceMakerSwitch(appliance), hass)
        run(entity.async_turn_on())
        self.assertTrue(entity.is_on)
        set_preference(coord, "local_only")
        appliance._notify(0, power_frame(False))
        self.assertFalse(entity.is_on)  # no stuck cloud expectation
        appliance._client = FakeBleClient()
        run(entity.async_turn_on())
        self.assertEqual(len(session.control_calls), 1)  # unchanged
        self.assertTrue(entity.is_on)

    def test_physical_button_changes(self):
        hass, session, coord, registry, appliance, router = (
            merged_appliance()
        )
        entity = added(t.switch_mod.GoveeIceMakerSwitch(appliance), hass)
        self.assertIsNone(entity.is_on)  # unknown, honestly
        appliance._notify(0, power_frame(True))
        self.assertTrue(entity.is_on)
        appliance._notify(0, power_frame(False))
        self.assertFalse(entity.is_on)
        self.assertEqual(session.control_calls, [])

    def test_restart_seeds_from_last_genuine_report(self):
        # Coordinator decodes a report before any registry/entity
        # exists; adding the entity seeds the projection from the
        # stamped report.
        hass = t.FakeHass([], t.FakeSession([]))
        appliance = t.appliance_coord_mod.GoveeApplianceCoordinator(
            hass, BLE_MAC, "H7130"
        )
        appliance._notify(0, power_frame(True))
        self.assertIsNone(unified.peek_registry(hass))
        unified.get_registry(hass)
        entity = added(t.switch_mod.GoveeIceMakerSwitch(appliance), hass)
        self.assertTrue(entity.is_on)
        self.assertFalse(entity.assumed_state)

    def test_subscribe_unsubscribe_across_reload(self):
        hass, session, coord, registry, appliance, router = (
            merged_appliance(preference="cloud_only")
        )
        entity = added(t.switch_mod.GoveeIceMakerSwitch(appliance), hass)
        run(entity.async_will_remove_from_hass())
        writes_after_remove = entity.write_count
        # Cloud expectation changes while removed: no callback.
        router.note_state(
            "powerSwitch", 1, observed_at=time.time(),
            source=Route.CLOUD, expectation=True,
        )
        self.assertEqual(entity.write_count, writes_after_remove)
        # Re-added (reload): subscription live again, local report
        # reconciles and writes state.
        run(entity.async_added_to_hass())
        appliance._notify(0, power_frame(False))
        self.assertFalse(entity.is_on)
        self.assertGreater(entity.write_count, writes_after_remove)
        run(entity.async_will_remove_from_hass())
        self.assertEqual(len(registry._state_subscribers), 0)


class PlugPowerFeederTests(unittest.TestCase):
    def _plug(self, model="H5082", **kwargs):
        hass, session, coord, registry, appliance, router = (
            merged_appliance(model=model, **kwargs)
        )
        appliance.plug_session.authenticated = True
        return hass, session, coord, registry, appliance, router

    def test_outlet_vs_aggregate_identity(self):
        hass, session, coord, registry, appliance, router = self._plug(
            session_state={BLE_MAC: {"powerSwitch": 1}}
        )
        outlet0 = added(t.switch_mod.GoveePlugSwitch(appliance, 0), hass)
        outlet1 = added(t.switch_mod.GoveePlugSwitch(appliance, 1), hass)
        total = added(t.switch_mod.GoveePlugTotalSwitch(appliance), hass)
        # Whole-device cloud power ON invents no outlet state.
        run(coord._async_update_data())
        self.assertIsNone(outlet0.is_on)
        self.assertIsNone(outlet1.is_on)
        self.assertIsNone(total.is_on)
        # Aggregate OFF derives only the aggregate total.
        session.state[BLE_MAC] = {"powerSwitch": 0}
        run(coord._async_update_data())
        self.assertIsNone(outlet0.is_on)
        self.assertIsNone(outlet1.is_on)
        self.assertFalse(total.is_on)
        # Local per-outlet readback decides each outlet.
        appliance._notify(0, plug_state_frame(0b10))
        self.assertFalse(outlet0.is_on)
        self.assertTrue(outlet1.is_on)
        self.assertFalse(total.is_on)
        appliance._notify(0, plug_state_frame(0b11))
        self.assertTrue(outlet0.is_on)
        self.assertTrue(outlet1.is_on)
        self.assertTrue(total.is_on)

    def test_delayed_plug_readback_disagreement(self):
        hass, session, coord, registry, appliance, router = self._plug()
        outlet1 = added(t.switch_mod.GoveePlugSwitch(appliance, 1), hass)
        appliance._notify(0, plug_state_frame(0b00))
        self.assertFalse(outlet1.is_on)
        read_frame = appliance.plug_session.switch_read_frame()

        def on_write(frame):
            if frame == read_frame:
                # Delayed readback disagrees with the write; no ack.
                appliance._notify(0, plug_state_frame(0b00))

        appliance._client = FakeBleClient(on_write)
        old_timeout = t.appliance_coord_mod.PLUG_SWITCH_TIMEOUT
        t.appliance_coord_mod.PLUG_SWITCH_TIMEOUT = 0.05
        try:
            run(outlet1.async_turn_on())
        finally:
            t.appliance_coord_mod.PLUG_SWITCH_TIMEOUT = old_timeout
        self.assertEqual(appliance.plug_switch_outcome, "readback_mismatch")
        # Readback truth wins; the expectation recorded when the
        # command returned does not resurrect the target.
        self.assertFalse(outlet1.is_on)
        self.assertFalse(outlet1.assumed_state)
        self.assertEqual(session.control_calls, [])

    def test_plug_ack_confirms_only_pending_outlet(self):
        hass, session, coord, registry, appliance, router = self._plug()
        outlet0 = added(t.switch_mod.GoveePlugSwitch(appliance, 0), hass)
        outlet1 = added(t.switch_mod.GoveePlugSwitch(appliance, 1), hass)
        appliance._notify(0, plug_state_frame(0b01))  # outlet0 on
        self.assertTrue(outlet0.is_on)
        self.assertFalse(outlet1.is_on)
        write_frame = appliance.plug_session.switch_write_frame(True, 1)

        def on_write(frame):
            if frame == write_frame:
                appliance._notify(
                    0,
                    bytearray(plug_protocol.build_frame(0x33, 0x01, b"\x00")),
                )

        appliance._client = FakeBleClient(on_write)
        run(outlet1.async_turn_on())
        self.assertEqual(appliance.plug_switch_outcome, "confirmed_ack")
        self.assertTrue(outlet1.is_on)
        self.assertFalse(outlet1.assumed_state)
        self.assertTrue(outlet0.is_on)

    def test_uncertain_plug_write_is_unknown_not_stuck(self):
        hass, session, coord, registry, appliance, router = self._plug(
            model="H5080", preference="cloud_only"
        )
        entity = added(t.switch_mod.GoveePlugSwitch(appliance, 0), hass)
        run(entity.async_turn_on())  # cloud expectation
        self.assertTrue(entity.is_on)
        self.assertTrue(entity.assumed_state)
        # Local write with neither ack nor readback, Local only so
        # no cloud replay: state becomes honestly unknown.
        set_preference(coord, "local_only")
        appliance._client = FakeBleClient()  # never replies
        old_timeout = t.appliance_coord_mod.PLUG_SWITCH_TIMEOUT
        t.appliance_coord_mod.PLUG_SWITCH_TIMEOUT = 0.05
        try:
            with self.assertRaises(Exception):
                run(entity.async_turn_off())
        finally:
            t.appliance_coord_mod.PLUG_SWITCH_TIMEOUT = old_timeout
        self.assertEqual(appliance.plug_switch_outcome, "uncertain")
        self.assertIsNone(entity.is_on)
        self.assertEqual(len(session.control_calls), 1)  # no replay
        # Next genuine report decides again.
        appliance._notify(0, plug_state_frame(0b01))
        self.assertTrue(entity.is_on)

    def test_single_outlet_advertisement_reconciles(self):
        hass, session, coord, registry, appliance, router = self._plug(
            model="H5080", preference="cloud_only"
        )
        entity = added(t.switch_mod.GoveePlugSwitch(appliance, 0), hass)
        run(entity.async_turn_on())
        self.assertTrue(entity.is_on)
        # Passive advertisement (disconnected) reports OFF.
        self.assertTrue(
            appliance.apply_advertisement_state(
                {0xFFFF: b"\xec\x00\x00"}
            )
        )
        self.assertFalse(entity.is_on)
        self.assertFalse(entity.assumed_state)


class ApplianceSettingFeederTests(unittest.TestCase):
    def test_fresh_unchanged_setting_reconciles_and_cache_does_not(self):
        hass, session, coord, registry, appliance, router = (
            merged_appliance(preference="cloud_only")
        )
        local = t.FakeLocalCoordinator(hass)
        local.child_lock = False
        local.data = {}
        entity = t.appliance_ent_mod.GoveeApplianceControlSwitch(
            local, "child_lock"
        )
        entity.hass = hass
        run(entity.async_added_to_hass())
        entity._last_noted_local = {"child_lock": 0}
        # Cloud expectation: child lock on.
        router.note_state(
            "child_lock", 1, observed_at=time.time(),
            source=Route.CLOUD, expectation=True,
        )
        self.assertTrue(entity.is_on)
        # Cached snapshot re-emission (no family generation): the
        # unchanged local value does not snap it back.
        entity._handle_coordinator_update()
        self.assertTrue(entity.is_on)
        # Fresh family frame carrying child_lock, value unchanged:
        # reconciles cross-route.
        local.family_report_generation = 1
        local.family_report_instances = ("child_lock",)
        local.family_report_received_at = time.time() + 1
        local.family_report_causal_generation = None
        local.report_stream_id = "fake-appliance"
        entity._handle_coordinator_update()
        self.assertFalse(entity.is_on)
        # Same generation re-presented after a new expectation:
        # cache, does not reconcile.
        router.note_state(
            "child_lock", 1, observed_at=time.time() + 2,
            source=Route.CLOUD, expectation=True,
        )
        self.assertTrue(entity.is_on)
        entity._handle_coordinator_update()
        self.assertTrue(entity.is_on)


if __name__ == "__main__":
    unittest.main()
