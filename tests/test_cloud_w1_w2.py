"""W1/W2 regression tests (v0.6.2 full review).

W1: the local effect clear/off selector repaints static colour;
classifying it (command or report) as scene selection by mere
effect-string presence left scene mode active after a clear.
W2: scene mode retired the static field expectations but not the
synthetic colour-domain expectation, so the cloud entity stayed
assumed after the scene reconciled.

Offline fake transports via the V1 harness.  No hardware claim.
"""

from __future__ import annotations

import unittest

try:
    from tests import test_cloud_v1_scene_mode as v
except ImportError:
    import test_cloud_v1_scene_mode as v  # type: ignore[no-redef]

t = v.t
R = v.R
run = v.run
attrs = v.attrs
RED = v.RED
BLUE = v.BLUE


def pending(router):
    return sorted(
        name for name, obs in router.state.items() if obs.expectation)


class W1EffectSemanticsTests(unittest.TestCase):
    def test_effect_value_classification(self):
        u = t.unified
        for alias in ("off", "Off", " OFF ", '"off"', "'off'", "off\t"):
            with self.subTest(alias=alias):
                self.assertTrue(u.is_effect_off(alias))
                self.assertEqual(u.effect_value_mode(alias), "static")
        for named in ("Scene A", "Music", "Custom", "off season"):
            with self.subTest(named=named):
                self.assertFalse(u.is_effect_off(named))
                self.assertEqual(u.effect_value_mode(named), "scene")
        for empty in ("", "   ", None, 0, 1):
            with self.subTest(empty=empty):
                self.assertIsNone(u.effect_value_mode(empty))
        self.assertEqual(
            u.instance_value_mode("effect", "off"), "static")
        self.assertEqual(
            u.instance_value_mode("effect", "Scene A"), "scene")
        self.assertEqual(
            u.instance_value_mode("lightScene", 1), "scene")
        self.assertEqual(
            u.instance_value_mode("colorRgb", RED), "static")
        self.assertIsNone(u.instance_value_mode("brightness", 50))


class _MergedFixture:
    """Same merged-device fixture as the V1 tests, without
    inheriting (and re-running) their test methods."""

    def _merged(self):
        entry = t.lan_entry()
        hass, session, _e, coord, registry = t.make_cloud(
            devices=[v.q.raw_light()],
            local_entries=[entry],
            options={"cloud_fallback": True},
            state={t.LAN_ID: {
                "powerSwitch": 1, "brightness": 80,
                "colorRgb": RED, "colorTemperatureK": 2700}},
        )
        t.register_local(registry, entry)
        run(coord.async_discover())
        coord.client._limiter.min_interval = 0
        dev = coord.merged_devices[t.LAN_ID]
        identity = R.local_identity(entry.unique_id, entry.data)
        return hass, session, coord, registry, dev, identity

    def _execute(self, coord, dev, **fields):
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, **fields)
        run(coord.async_execute_cloud_command(dev, cmd))

    def _projection(self, hass, identity):
        return t.unified.projected_state(hass, identity)


class W1MergedClearTests(_MergedFixture, unittest.TestCase):
    def _dispatch(self, hass, identity, adapter, **fields):
        cmd = R.RoutedCommand(
            operation=R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, **fields)
        return run(t.unified.async_dispatch_local(
            hass, identity, cmd, adapter))

    def _ok_adapter(self, route=R.Route.BLUETOOTH):
        async def ok(command):
            return R.CommandOutcome.SENT_UNCONFIRMED

        return t.unified.local_adapter(
            route, ok, supports=True, source_id="w1-test")

    def test_routed_clear_aliases_are_static_not_scene(self):
        for alias in ("off", "Off", " OFF ", '"off"'):
            with self.subTest(alias=alias):
                hass, _s, coord, _reg, dev, identity = self._merged()
                run(coord._async_update_data())
                self._execute(coord, dev, effect="Scene A")
                self.assertTrue(self._dispatch(
                    hass, identity, self._ok_adapter(), effect=alias))
                projection = self._projection(hass, identity)
                self.assertEqual(projection["light_mode"], "static")
                self.assertIsNone(projection["effect"])
                self.assertTrue(
                    projection["provenance"]["lightMode"]["expectation"])
                # Historical scene retained, not presented active.
                self.assertEqual(
                    projection["instances"]["lightScene"], 1)

    def test_scene_clear_scene(self):
        hass, _s, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        self.assertTrue(self._dispatch(
            hass, identity, self._ok_adapter(), effect="off"))
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self._execute(coord, dev, effect="Scene B")
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene B")

    def test_failed_clear_keeps_scene_uncertain_clear_is_static(self):
        hass, _s, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")

        async def fail(command):
            raise R.RouteCommandError(
                R.CommandOutcome.DEFINITELY_NOT_SENT, "not sent")

        adapter = t.unified.local_adapter(
            R.Route.BLUETOOTH, fail, supports=True, source_id="w1-test")
        with self.assertRaises(Exception):
            self._dispatch(hass, identity, adapter, effect="off")
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene A")

        # Fresh fixture: the definitely-not-sent failure above
        # marks the local route unhealthy, so a second dispatch
        # on it would never reach the executor.
        hass, _s, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")

        async def uncertain(command):
            raise R.RouteCommandError(
                R.CommandOutcome.UNCERTAIN, "may have landed")

        adapter = t.unified.local_adapter(
            R.Route.BLUETOOTH, uncertain, supports=True,
            source_id="w1-test")
        with self.assertRaises(Exception):
            self._dispatch(hass, identity, adapter, effect="off")
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertTrue(
            projection["provenance"]["lightMode"]["expectation"])

    def test_unknown_effect_rejected_before_mode_note(self):
        hass, _s, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        calls = []

        async def ok(command):
            calls.append(command)
            return R.CommandOutcome.SENT_UNCONFIRMED

        # Adapter grammar rejects the unknown effect (as the real
        # BLE/LAN predicates do): zero writes, mode untouched.
        adapter = t.unified.local_adapter(
            R.Route.BLUETOOTH, ok, supports=False, source_id="w1-test")
        with self.assertRaises(Exception):
            self._dispatch(
                hass, identity, adapter, effect="NoSuchEffect")
        self.assertEqual(calls, [])
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene A")

    def test_local_effect_reports_by_value(self):
        hass, _s, coord, registry, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        registry.note_local_state(
            identity, {"effect": "off"}, route=R.Route.BLUETOOTH)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertFalse(
            projection["provenance"]["lightMode"]["expectation"])
        registry.note_local_state(
            identity, {"effect": "Scene B"}, route=R.Route.BLUETOOTH)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Scene B")
        registry.note_local_state(
            identity, {"effect": "Off"}, route=R.Route.LAN)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])

    def test_direct_clear_note_moves_projection(self):
        hass, _s, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, effect="Scene A")
        t.unified.note_direct_light_mode(
            hass, identity,
            t.unified.effect_value_mode("off"), R.Route.BLUETOOTH)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertTrue(
            projection["provenance"]["lightMode"]["expectation"])


class W2ExpectationRetirementTests(v.q.CloudU1U2Base):
    def test_rgb_scene_poll_retires_colour_domain(self):
        _h, session, coord, dev, light = self._light()
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        run(light.async_turn_on(effect="Scene A"))
        # Scene command itself is still assumed until reconciled.
        self.assertTrue(light.assumed_state)
        router = coord.router_for(dev)
        self.assertNotIn("colorDomain", pending(router))
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 1, "colorRgb": RED})
        self.assertEqual(light.effect, "Scene A")
        self.assertEqual(pending(router), [])
        self.assertFalse(light.assumed_state)
        # Historical RGB retained, domain not promoted confirmed.
        self.assertEqual(light.rgb_color, (255, 0, 0))
        domain_obs = router.state["colorDomain"]
        self.assertFalse(domain_obs.expectation)
        self.assertFalse(domain_obs.confirmed)
        # Repeated unchanged polls never resurrect the target.
        for _ in range(3):
            self._poll(session, coord, {
                "powerSwitch": 1, "lightScene": 1, "colorRgb": RED})
            self.assertEqual(pending(router), [])
            self.assertFalse(light.assumed_state)
            self.assertEqual(light.effect, "Scene A")

    def test_ct_scene_poll_retires_colour_domain(self):
        _h, session, coord, dev, light = self._light()
        run(light.async_turn_on(color_temp_kelvin=4000))
        run(light.async_turn_on(effect="Scene A"))
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 1,
            "colorTemperatureK": 4000})
        router = coord.router_for(dev)
        self.assertEqual(light.effect, "Scene A")
        self.assertEqual(pending(router), [])
        self.assertFalse(light.assumed_state)
        self.assertEqual(light.color_temp_kelvin, 4000)

    def test_scene_static_reverse_retires_scene_expectation(self):
        _h, session, coord, dev, light = self._light()
        run(light.async_turn_on(effect="Scene A"))
        run(light.async_turn_on(rgb_color=(0, 0, 255)))
        router = coord.router_for(dev)
        self.assertNotIn("lightScene", pending(router))
        self.assertIn("colorDomain", pending(router))
        self.assertTrue(light.assumed_state)
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 1, "colorRgb": BLUE})
        self.assertIsNone(light.effect)
        self.assertEqual(pending(router), [])
        self.assertFalse(light.assumed_state)

    def test_external_scene_retires_pending_domain(self):
        _h, session, coord, dev, light = self._light()
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        # Reconcile static first (retained scene surfacing is not
        # active evidence), then the external app changes scene.
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 1, "colorRgb": RED})
        self.assertIsNone(light.effect)
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        self._poll(session, coord, {
            "powerSwitch": 1, "lightScene": 2, "colorRgb": RED})
        router = coord.router_for(dev)
        self.assertEqual(light.effect, "Scene B")
        self.assertNotIn("colorDomain", pending(router))
        self.assertFalse(light.assumed_state)

    def test_failed_scene_keeps_domain_expectation(self):
        _h, session, coord, dev, light = self._light()
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        session.control_error = 500
        with self.assertRaises(Exception):
            run(light.async_turn_on(effect="Scene A"))
        router = coord.router_for(dev)
        self.assertIn("colorDomain", pending(router))
        self.assertEqual(attrs(light)["govee_light_mode"], "static")


if __name__ == "__main__":
    unittest.main()
