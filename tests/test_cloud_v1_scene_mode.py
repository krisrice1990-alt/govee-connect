"""V1 regression tests (v0.6.1 independent review).

A prior scene must not still be advertised as active after a
static RGB/CT command.  Active scene/static mode is explicit
provenance (``lightMode``), separate from the historical
``lightScene`` value, which is retained with no undocumented
scene-off write.  Covers cloud-only and retained merged-entity
presentations, brightness-only while a scene is active,
static->scene, scene->CT, failed/partial writes,
accepted-but-not-confirmed expectations, late polls, external
app changes, and honest unknown when a first poll only shows
retained scene+colour values together.

Offline, fake cloud transport via the unified-routing harness.
No hardware claim.
"""

from __future__ import annotations

import time
import unittest

try:
    from tests import test_cloud_u1_u2 as q
    from tests import test_unified_routing as t
except ImportError:
    import test_cloud_u1_u2 as q  # type: ignore[no-redef]
    import test_unified_routing as t  # type: ignore[no-redef]

R = t.R
run = t.run
writes = q.writes
ColorMode = t._ColorMode

RED = q.RED
BLUE = q.BLUE
GREEN = 0x00FF00


def attrs(light):
    return light.extra_state_attributes


class V1CloudSceneModeTests(q.CloudU1U2Base):
    def _scene_then(self, **kwargs):
        hass, session, coord, dev, light = self._light()
        run(light.async_turn_on(effect="Scene A"))
        self.assertEqual(light.effect, "Scene A")
        session.calls.clear()
        run(light.async_turn_on(**kwargs))
        return hass, session, coord, dev, light

    def test_scene_then_rgb_supersedes_active_scene(self):
        _h, session, _c, dev, light = self._scene_then(rgb_color=(0, 255, 0))
        # No undocumented scene-off write; historical scene retained.
        self.assertEqual(writes(session), [("colorRgb", GREEN)])
        self.assertEqual(dev.state["lightScene"], 1)
        self.assertIsNone(light.effect)
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.rgb_color, (0, 255, 0))
        a = attrs(light)
        self.assertEqual(a["govee_light_mode"], "static")
        self.assertEqual(
            a["govee_light_mode_provenance"],
            "command_expectation_unconfirmed",
        )
        self.assertFalse(a["govee_light_mode_confirmed"])
        self.assertEqual(a["govee_last_scene"], "Scene A")
        self.assertTrue(light.assumed_state)

    def test_scene_then_ct_supersedes_active_scene(self):
        _h, session, _c, dev, light = self._scene_then(color_temp_kelvin=4000)
        self.assertEqual(writes(session), [("colorTemperatureK", 4000)])
        self.assertEqual(dev.state["lightScene"], 1)
        self.assertIsNone(light.effect)
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        self.assertEqual(attrs(light)["govee_last_scene"], "Scene A")

    def test_scene_then_black_rgb_is_static(self):
        _h, _s, _c, _d, light = self._scene_then(rgb_color=(0, 0, 0))
        self.assertIsNone(light.effect)
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.rgb_color, (0, 0, 0))
        self.assertEqual(attrs(light)["govee_light_mode"], "static")

    def test_static_then_scene(self):
        _h, session, _c, dev, light = self._light()
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        session.calls.clear()
        run(light.async_turn_on(effect="Scene B"))
        self.assertEqual(writes(session), [("lightScene", 2)])
        self.assertEqual(light.effect, "Scene B")
        self.assertEqual(dev.state["colorRgb"], RED)  # retained
        a = attrs(light)
        self.assertEqual(a["govee_light_mode"], "scene")
        self.assertEqual(
            a["govee_light_mode_provenance"],
            "command_expectation_unconfirmed",
        )
        self.assertTrue(light.assumed_state)

    def test_brightness_only_while_scene_active_keeps_scene(self):
        _h, session, coord, _d, light = self._light()
        run(light.async_turn_on(effect="Scene A", brightness=128))
        self.assertEqual(light.effect, "Scene A")
        session.calls.clear()
        run(light.async_turn_on(brightness=200))
        self.assertEqual(writes(session), [("brightness", 78)])
        self.assertEqual(light.effect, "Scene A")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")
        # A poll confirming brightness, re-reporting the retained
        # scene/colour, also keeps the scene and reconciles it.
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 78, "lightScene": 1})
        self.assertEqual(light.effect, "Scene A")
        self.assertEqual(
            attrs(light)["govee_light_mode_provenance"], "report")
        self.assertFalse(light.assumed_state)
        # External brightness-only change: scene stays.
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 30, "lightScene": 1})
        self.assertEqual(light.effect, "Scene A")

    def test_power_cycle_does_not_move_mode(self):
        _h, _s, _c, _d, light = self._light()
        run(light.async_turn_on(effect="Scene A"))
        run(light.async_turn_off())
        self.assertEqual(light.effect, "Scene A")
        run(light.async_turn_on())
        self.assertEqual(light.effect, "Scene A")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")

    def test_failed_static_does_not_clear_scene(self):
        _h, session, _c, _d, light = self._light()
        run(light.async_turn_on(effect="Scene A"))
        session.control_error = 500
        with self.assertRaises(Exception):
            run(light.async_turn_on(rgb_color=(0, 255, 0)))
        self.assertEqual(light.effect, "Scene A")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")
        with self.assertRaises(Exception):
            run(light.async_turn_on(color_temp_kelvin=4000))
        self.assertEqual(light.effect, "Scene A")

    def test_failed_scene_does_not_clear_static(self):
        _h, session, _c, _d, light = self._light()
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        session.control_error = 500
        with self.assertRaises(Exception):
            run(light.async_turn_on(effect="Scene A"))
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        self.assertIs(light.color_mode, ColorMode.RGB)

    def test_accepted_not_confirmed_then_confirming_poll(self):
        _h, session, coord, _d, light = self._scene_then(rgb_color=(0, 255, 0))
        self.assertTrue(light.assumed_state)
        # Poll re-reports the historical scene alongside the new
        # static colour: static reconciles, scene does not return.
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 1, "colorRgb": GREEN})
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        self.assertEqual(
            attrs(light)["govee_light_mode_provenance"], "report")
        self.assertFalse(attrs(light)["govee_light_mode_confirmed"])
        self.assertFalse(light.assumed_state)
        # Repeated identical polls never resurrect the scene.
        for _ in range(3):
            self._poll(session, coord, {
                "powerSwitch": 1, "lightScene": 1, "colorRgb": GREEN})
            self.assertIsNone(light.effect)

    def test_stale_poll_inside_protection_does_not_restore_scene(self):
        _h, session, coord, _d, light = self._scene_then(rgb_color=(0, 255, 0))
        # Poll still reporting pre-static values.
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 1, "colorRgb": RED})
        self.assertIsNone(light.effect)
        self.assertEqual(light.rgb_color, (0, 255, 0))
        self.assertEqual(
            attrs(light)["govee_light_mode_provenance"],
            "command_expectation_unconfirmed",
        )

    def test_late_precommand_scene_poll_rejected_by_causality(self):
        _h, _s, coord, dev, light = self._light()
        run(light.async_turn_on(effect="Scene A"))
        router = coord.router_for(dev)
        causal_generation = router.command_generation
        requested_at = time.time() - 10
        run(light.async_turn_on(rgb_color=(0, 255, 0)))
        self.assertIsNone(light.effect)
        # A poll captured before the static command lands after
        # it, reporting a different scene: it must not undo the
        # static expectation.
        coord._note_polled_state(
            dev, router,
            {"powerSwitch": 1, "lightScene": 2, "colorRgb": RED},
            requested_at=requested_at,
            causal_generation=causal_generation,
        )
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        self.assertEqual(light.rgb_color, (0, 255, 0))

    def test_external_app_scene_and_static_changes(self):
        _h, session, coord, _d, light = self._scene_then(rgb_color=(0, 255, 0))
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 1, "colorRgb": GREEN})
        self.assertIsNone(light.effect)
        # External app selects Scene B; colour retained unchanged.
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 2, "colorRgb": GREEN})
        self.assertEqual(light.effect, "Scene B")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")
        self.assertEqual(
            attrs(light)["govee_light_mode_provenance"], "report")
        # External app sets blue; scene retained unchanged.
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 2, "colorRgb": BLUE})
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        self.assertEqual(attrs(light)["govee_last_scene"], "Scene B")
        self.assertIs(light.color_mode, ColorMode.RGB)

    def test_external_scene_change_inside_protection_window(self):
        # External scene change arrives before any confirming poll
        # for the static expectation: the changed scene field is
        # fresher cloud evidence and wins over the expectation.
        _h, session, coord, _d, light = self._scene_then(rgb_color=(0, 255, 0))
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 2, "colorRgb": GREEN})
        self.assertEqual(light.effect, "Scene B")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")

    def test_first_poll_both_retained_fields_is_unknown(self):
        _h, session, coord, _d, light = self._light(state={
            "powerSwitch": 1, "brightness": 80, "lightScene": 1,
            "colorRgb": RED, "colorTemperatureK": 2700})
        run(coord._async_update_data())
        # Retained scene+colour together prove no order: honest
        # unknown, never the historical scene as active.
        self.assertIsNone(light.effect)
        a = attrs(light)
        self.assertIsNone(a["govee_light_mode"])
        self.assertEqual(a["govee_light_mode_provenance"], "unknown")
        self.assertEqual(a["govee_last_scene"], "Scene A")
        # Identical re-polls stay unknown (no freshness flip).
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80, "lightScene": 1,
            "colorRgb": RED, "colorTemperatureK": 2700})
        self.assertIsNone(light.effect)
        self.assertIsNone(attrs(light)["govee_light_mode"])
        # A later one-sided change resolves it.
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80, "lightScene": 1,
            "colorRgb": BLUE, "colorTemperatureK": 2700})
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")

    def test_first_poll_scene_change_resolves_unknown_to_scene(self):
        _h, session, coord, _d, light = self._light(state={
            "powerSwitch": 1, "lightScene": 1, "colorRgb": RED})
        run(coord._async_update_data())
        self.assertIsNone(attrs(light)["govee_light_mode"])
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 2, "colorRgb": RED})
        self.assertEqual(light.effect, "Scene B")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")

    def test_first_poll_scene_only_and_colour_only(self):
        _h, _s, coord, _d, light = self._light(state={
            "powerSwitch": 1, "lightScene": 2})
        run(coord._async_update_data())
        self.assertEqual(light.effect, "Scene B")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")

        _h, _s, coord, _d, light = self._light(state={
            "powerSwitch": 1, "colorRgb": RED})
        run(coord._async_update_data())
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")

    def test_scene_first_appearing_while_static_known(self):
        _h, session, coord, _d, light = self._light(state={
            "powerSwitch": 1, "colorRgb": RED})
        run(coord._async_update_data())
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        # Retained scene surfacing later is not proof it is active.
        self._poll(session, coord, {
            "powerSwitch": 1, "colorRgb": RED, "lightScene": 1})
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        self.assertEqual(attrs(light)["govee_last_scene"], "Scene A")
        # A later scene change is change evidence and does flip.
        self._poll(session, coord, {
            "powerSwitch": 1, "colorRgb": RED, "lightScene": 2})
        self.assertEqual(light.effect, "Scene B")

    def test_both_sides_changed_in_one_poll_keeps_prior_mode(self):
        _h, session, coord, _d, light = self._scene_then(rgb_color=(0, 255, 0))
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 1, "colorRgb": GREEN})
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        # Scene and colour both changed inside one interval:
        # order unknowable, prior mode retained, values update.
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 2, "colorRgb": BLUE})
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")
        self.assertEqual(attrs(light)["govee_last_scene"], "Scene B")
        self.assertEqual(light.rgb_color, (0, 0, 255))

    def _fail_instance(self, session, instance):
        orig_request = session.request

        def request(method, url, headers=None, json=None):
            if url.endswith("/device/control") and (
                json["payload"]["capability"]["instance"] == instance
            ):
                session.calls.append((method, url, json))
                return t.FakeResponse(status=500, payload={"code": 500})
            return orig_request(method, url, headers=headers, json=json)

        session.request = request

    def test_partial_scene_accepted_brightness_fails_keeps_scene(self):
        _h, session, _c, _d, light = self._light()
        self._fail_instance(session, "brightness")
        with self.assertRaises(Exception) as ctx:
            run(light.async_turn_on(effect="Scene A", brightness=128))
        message = str(ctx.exception)
        self.assertIn("Partially accepted", message)
        self.assertIn("accepted/sent", message)
        self.assertNotIn("applied", message)
        self.assertEqual(light.effect, "Scene A")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")

    def test_partial_static_accepted_brightness_fails_keeps_static(self):
        _h, session, _c, _d, light = self._light()
        run(light.async_turn_on(effect="Scene A"))
        self._fail_instance(session, "brightness")
        with self.assertRaises(Exception) as ctx:
            run(light.async_turn_on(rgb_color=(0, 255, 0), brightness=128))
        self.assertIn("accepted/sent", str(ctx.exception))
        self.assertIsNone(light.effect)
        self.assertEqual(attrs(light)["govee_light_mode"], "static")

    def test_partial_power_accepted_static_fails_keeps_scene(self):
        _h, session, _c, dev, light = self._light()
        run(light.async_turn_on(effect="Scene A"))
        run(light.async_turn_off())
        session.calls.clear()
        self._fail_instance(session, "colorRgb")
        with self.assertRaises(Exception) as ctx:
            run(light.async_turn_on(rgb_color=(0, 255, 0)))
        message = str(ctx.exception)
        self.assertIn("Partially accepted", message)
        self.assertIn("powerSwitch", message)
        # The static write failed, so the scene was not cleared.
        self.assertEqual(light.effect, "Scene A")
        self.assertEqual(attrs(light)["govee_light_mode"], "scene")
        self.assertEqual(dev.state["lightScene"], 1)


    def test_workmode_scene_then_static(self):
        raw = q.raw_light(scene=False)
        raw["capabilities"].append({
            "type": "devices.capabilities.mode", "instance": "workMode",
            "parameters": {"dataType": "ENUM", "options": [
                {"name": "Scene A", "value": 1},
                {"name": "Scene B", "value": 2}]},
        })
        _h, session, _c, dev, light = self._light(raw)
        run(light.async_turn_on(effect="Scene A"))
        self.assertEqual(light.effect, "Scene A")
        run(light.async_turn_on(rgb_color=(0, 255, 0)))
        self.assertIsNone(light.effect)
        self.assertEqual(dev.state["workMode"], 1)  # historical
        self.assertEqual(attrs(light)["govee_last_scene"], "Scene A")


class V1MergedSceneModeTests(unittest.TestCase):
    """Retained merged entity reads the common projection; its
    scene/static presentation must agree with the cloud entity."""

    def _merged(self):
        entry = t.lan_entry()
        hass, session, _e, coord, registry = t.make_cloud(
            devices=[q.raw_light()],
            local_entries=[entry],
            options={"cloud_fallback": True},
            state={t.LAN_ID: {
                "powerSwitch": 1, "brightness": 80,
                "colorRgb": RED, "colorTemperatureK": 2700}},
        )
        t.register_local(registry, entry)
        run(coord.async_discover())
        coord.client._limiter.min_interval = 0
        self.assertEqual(coord.devices, {})  # merged: no cloud entity
        dev = coord.merged_devices[t.LAN_ID]
        identity = R.local_identity(entry.unique_id, entry.data)
        return hass, session, coord, registry, dev, identity

    def _execute(self, coord, dev, **fields):
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, **fields,
        )
        run(coord.async_execute_cloud_command(dev, cmd))

    def _projection(self, hass, identity):
        return t.unified.projected_state(hass, identity)

    def test_merged_scene_static_scene_projection(self):
        hass, session, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene A")
        self.assertTrue(
            projection["provenance"]["lightMode"]["expectation"])

        # Brightness-only while the scene is active keeps it.
        self._execute(coord, dev, brightness_pct=50)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene A")

        self._execute(coord, dev, rgb=(0, 255, 0))
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertEqual(projection["rgb"], (0, 255, 0))
        # Historical scene retained in the instance map.
        self.assertEqual(projection["instances"]["lightScene"], 1)
        self.assertTrue(
            projection["provenance"]["lightMode"]["expectation"])

        # Confirming poll reconciles; historical scene re-report
        # does not resurrect it.
        session.state[t.LAN_ID] = {
            "powerSwitch": 1, "brightness": 50, "lightScene": 1,
            "colorRgb": GREEN, "colorTemperatureK": 2700}
        run(coord._async_update_data())
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertFalse(
            projection["provenance"]["lightMode"]["expectation"])

        self._execute(coord, dev, kelvin=4000)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])

        self._execute(coord, dev, effect="Scene B")
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene B")

    def test_merged_failed_static_keeps_scene(self):
        hass, session, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        session.control_error = 500
        with self.assertRaises(Exception):
            self._execute(coord, dev, rgb=(0, 255, 0))
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene A")

    def test_merged_external_poll_changes(self):
        hass, session, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        session.state[t.LAN_ID] = {
            "powerSwitch": 1, "brightness": 80, "lightScene": 1,
            "colorRgb": RED, "colorTemperatureK": 2700}
        run(coord._async_update_data())
        self.assertEqual(
            self._projection(hass, identity)["effect"], "Scene A")
        # External app static colour.
        session.state[t.LAN_ID] = {
            "powerSwitch": 1, "brightness": 80, "lightScene": 1,
            "colorRgb": BLUE, "colorTemperatureK": 2700}
        run(coord._async_update_data())
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        # External app scene.
        session.state[t.LAN_ID] = {
            "powerSwitch": 1, "brightness": 80, "lightScene": 2,
            "colorRgb": BLUE, "colorTemperatureK": 2700}
        run(coord._async_update_data())
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene B")

    def test_local_report_change_detection(self):
        hass, _session, coord, registry, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        # Unchanged retained colour re-reported locally while the
        # scene runs must not flip the mode to static.
        registry.note_local_state(
            identity, {"colorRgb": RED}, route=R.Route.LAN)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene A")
        # Changed local colour is static evidence.
        registry.note_local_state(
            identity, {"colorRgb": BLUE}, route=R.Route.LAN)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        # Changed local effect is scene evidence.
        registry.note_local_state(
            identity, {"effect": "Scene B"}, route=R.Route.BLUETOOTH)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene B")
        # Both sides changing in one report retains the prior mode.
        registry.note_local_state(
            identity, {"effect": "Scene A", "colorRgb": GREEN},
            route=R.Route.LAN)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")

    def test_routed_local_command_notes_mode(self):
        hass, _session, coord, registry, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")

        async def ok(command):
            return R.CommandOutcome.SENT_UNCONFIRMED

        adapter = t.unified.local_adapter(
            R.Route.LAN, ok, supports=True, source_id="lan-test")
        # Local static command supersedes the scene expectation.
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, rgb=(0, 255, 0))
        self.assertTrue(run(t.unified.async_dispatch_local(
            hass, identity, cmd, adapter)))
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertTrue(
            projection["provenance"]["lightMode"]["expectation"])
        # Brightness-only local command keeps static mode.
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, brightness_pct=40)
        self.assertTrue(run(t.unified.async_dispatch_local(
            hass, identity, cmd, adapter)))
        self.assertEqual(
            self._projection(hass, identity)["light_mode"], "static")
        # Local scene command supersedes static.
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, effect="Scene B")
        self.assertTrue(run(t.unified.async_dispatch_local(
            hass, identity, cmd, adapter)))
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")

    def test_failed_routed_local_static_keeps_scene(self):
        hass, _session, coord, registry, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        # Kelvin 1000 is outside the cloud capability range, so
        # the cloud backup cannot serve it either: the failed
        # local static command is the whole outcome.

        async def fail(command):
            raise R.RouteCommandError(
                R.CommandOutcome.DEFINITELY_NOT_SENT, "not sent")

        adapter = t.unified.local_adapter(
            R.Route.LAN, fail, supports=True, source_id="lan-test")
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, kelvin=1000)
        with self.assertRaises(Exception):
            run(t.unified.async_dispatch_local(hass, identity, cmd, adapter))
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene A")


    def test_uncertain_routed_static_is_assumed_not_scene(self):
        hass, _session, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")

        async def uncertain(command):
            raise R.RouteCommandError(
                R.CommandOutcome.UNCERTAIN, "may have landed")

        adapter = t.unified.local_adapter(
            R.Route.LAN, uncertain, supports=True, source_id="lan-test")
        # Kelvin outside the cloud range: no cloud backup send.
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, kelvin=1000)
        with self.assertRaises(Exception):
            run(t.unified.async_dispatch_local(hass, identity, cmd, adapter))
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertTrue(
            projection["provenance"]["lightMode"]["expectation"])


if __name__ == "__main__":
    unittest.main()
