"""U1/U2 regression tests (v0.6.0 independent review).

U1: cloud scene+brightness must not silently discard brightness;
the complete turn-on command is built and validated before any
write, effect+colour is rejected preflight, and partial failure
surfaces honestly.  U2: explicit active colour-domain intent with
provenance -- CT supersedes RGB mode (unconfirmed until a report),
RGB supersedes CT, black RGB is a real colour, inactive fields in
polls do not flip mode, failed commands do not flip mode, and the
historical value in the other domain is retained.  Merged-device
projection behaviour is asserted through the common projection the
retained entity reads.

Offline, fake cloud transport via the unified-routing harness.
No hardware claim.
"""

from __future__ import annotations

import time
import unittest

try:
    from tests import test_unified_routing as t
except ImportError:
    import test_unified_routing as t  # type: ignore[no-redef]

R = t.R
run = t.run
ColorMode = t._ColorMode

RED = 16711680
BLUE = 255


def raw_light(*, scene=True, ct=True, brightness=True, rgb=True,
              ct_precision=1, brightness_max=100):
    raw = t.light_device()
    if not brightness:
        raw["capabilities"] = [
            c for c in raw["capabilities"] if c["instance"] != "brightness"
        ]
    else:
        for cap in raw["capabilities"]:
            if cap["instance"] == "brightness":
                cap["parameters"]["range"]["max"] = brightness_max
    if not rgb:
        raw["capabilities"] = [
            c for c in raw["capabilities"] if c["instance"] != "colorRgb"
        ]
    if ct:
        raw["capabilities"].append({
            "type": "devices.capabilities.color_setting",
            "instance": "colorTemperatureK",
            "parameters": {"dataType": "INTEGER", "range": {
                "min": 2000, "max": 9000, "precision": ct_precision}},
        })
    if scene:
        raw["capabilities"].append({
            "type": "devices.capabilities.mode", "instance": "lightScene",
            "parameters": {"dataType": "ENUM", "options": [
                {"name": "Scene A", "value": 1},
                {"name": "Scene B", "value": 2}]},
        })
    return raw


def writes(session):
    return [
        (call[2]["payload"]["capability"]["instance"],
         call[2]["payload"]["capability"]["value"])
        for call in session.control_calls
    ]


class CloudU1U2Base(unittest.TestCase):
    def _light(self, raw=None, state=None):
        hass, session, _entry, coord, _registry = t.make_cloud(
            devices=[raw or raw_light()],
            state={t.LAN_ID: state} if state is not None else {},
        )
        run(coord.async_discover())
        coord.client._limiter.min_interval = 0
        dev = next(iter(coord.devices.values()))
        light = t.cloud_ent_mod.GoveeCloudLight(coord, dev)
        return hass, session, coord, dev, light

    def _poll(self, session, coord, state):
        session.state[t.LAN_ID] = state
        run(coord._async_update_data())

    def _seeded(self, state=None):
        """Light seeded by a real poll (provenance noted)."""
        state = state or {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": RED, "colorTemperatureK": 2700,
        }
        hass, session, coord, dev, light = self._light(state=state)
        run(coord._async_update_data())
        session.calls.clear()
        return hass, session, coord, dev, light


class U1SceneBrightnessTests(CloudU1U2Base):
    def test_scene_plus_brightness_unknown_state(self):
        _h, session, _c, _d, light = self._light()
        self.assertIsNone(light.is_on)
        run(light.async_turn_on(effect="Scene A", brightness=128))
        # Power, scene, brightness -- exact sent values (128 -> 50%).
        self.assertEqual(writes(session), [
            ("powerSwitch", 1), ("lightScene", 1), ("brightness", 50),
        ])

    def test_scene_plus_brightness_off_state(self):
        _h, session, _c, dev, light = self._light()
        dev.state.update({"powerSwitch": 0})
        run(light.async_turn_on(effect="Scene B", brightness=255))
        self.assertEqual(writes(session), [
            ("powerSwitch", 1), ("lightScene", 2), ("brightness", 100),
        ])

    def test_scene_plus_brightness_on_state_skips_power(self):
        _h, session, _c, dev, light = self._light()
        dev.state.update({"powerSwitch": 1})
        run(light.async_turn_on(effect="Scene A", brightness=1))
        # Brightness 1 is dimmest-on, never 0%.
        self.assertEqual(writes(session), [
            ("lightScene", 1), ("brightness", 1),
        ])

    def test_colour_plus_brightness_order_and_values(self):
        _h, session, _c, _d, light = self._light()
        run(light.async_turn_on(rgb_color=(0, 0, 0), brightness=128))
        self.assertEqual(writes(session), [
            ("powerSwitch", 1), ("colorRgb", 0), ("brightness", 50),
        ])

    def test_brightness_zero_is_off_only(self):
        _h, session, _c, dev, light = self._light()
        dev.state.update({"powerSwitch": 1})
        run(light.async_turn_on(effect="Scene A", brightness=0))
        self.assertEqual(writes(session), [("powerSwitch", 0)])

    def test_partial_failure_scene_ok_brightness_fails(self):
        _h, session, _c, dev, light = self._light()
        orig_request = session.request

        def request(method, url, headers=None, json=None):
            if url.endswith("/device/control") and (
                json["payload"]["capability"]["instance"] == "brightness"
            ):
                session.calls.append((method, url, json))
                return t.FakeResponse(status=500, payload={"code": 500})
            return orig_request(method, url, headers=headers, json=json)

        session.request = request
        with self.assertRaises(Exception) as ctx:
            run(light.async_turn_on(effect="Scene A", brightness=128))
        message = str(ctx.exception)
        self.assertIn("Partially accepted", message)
        self.assertIn("accepted/sent", message)
        self.assertNotIn("applied", message)
        self.assertIn("powerSwitch", message)
        self.assertIn("lightScene", message)
        self.assertIn("brightness failed", message)
        self.assertEqual(writes(session), [
            ("powerSwitch", 1), ("lightScene", 1), ("brightness", 50),
        ])
        # Accepted writes are reflected; the failed one is not faked.
        self.assertEqual(dev.state.get("lightScene"), 1)
        self.assertNotEqual(dev.state.get("brightness"), 50)

    def test_preflight_rejections_send_zero_writes(self):
        cases = []

        def case(name, raw, kwargs, mutate=None):
            cases.append((name, raw, kwargs, mutate))

        case("scene+brightness, no brightness capability",
             raw_light(brightness=False),
             {"effect": "Scene A", "brightness": 128})
        case("invalid scene plus brightness", raw_light(),
             {"effect": "Nope", "brightness": 128})
        case("effect plus rgb", raw_light(),
             {"effect": "Scene A", "rgb_color": (255, 0, 0)})
        case("effect plus kelvin", raw_light(),
             {"effect": "Scene A", "color_temp_kelvin": 4000})
        case("rgb plus kelvin", raw_light(),
             {"rgb_color": (255, 0, 0), "color_temp_kelvin": 4000})
        case("kelvin below reported range", raw_light(),
             {"color_temp_kelvin": 1000, "brightness": 128})
        case("kelvin above reported range", raw_light(),
             {"color_temp_kelvin": 10000})
        case("kelvin off reported step", raw_light(ct_precision=100),
             {"color_temp_kelvin": 4050})
        case("rgb channel out of range", raw_light(),
             {"rgb_color": (256, 0, 0), "brightness": 128})
        case("rgb wrong length", raw_light(), {"rgb_color": (1, 2)})
        case("no rgb capability", raw_light(rgb=False),
             {"rgb_color": (1, 2, 3)})
        case("no kelvin capability", raw_light(ct=False),
             {"color_temp_kelvin": 4000})
        case("no scene capability", raw_light(scene=False),
             {"effect": "Scene A", "brightness": 128})
        case("brightness beyond reported capability range",
             raw_light(brightness_max=50), {"brightness": 255})
        case("transition cannot be honoured", raw_light(),
             {"brightness": 128, "transition": 5})
        case("flash cannot be honoured", raw_light(), {"flash": "short"})
        case("hs colour cannot be honoured", raw_light(),
             {"hs_color": (0, 100)})
        for bad in (256, -1, "128", True, 12.5, None):
            case(f"invalid brightness {bad!r}", raw_light(),
                 {"effect": "Scene A", "brightness": bad})

        def duplicate_brightness(dev):
            cap = next(c for c in dev.capabilities
                       if c.instance == "brightness")
            dev.capabilities.append(cap)

        case("duplicated brightness capability", raw_light(),
             {"effect": "Scene A", "brightness": 128},
             mutate=duplicate_brightness)

        def drop_scene(dev):
            dev.capabilities = [
                c for c in dev.capabilities if c.instance != "lightScene"
            ]

        case("scene capability dropped after creation", raw_light(),
             {"effect": "Scene A", "brightness": 128}, mutate=drop_scene)

        for name, raw, kwargs, mutate in cases:
            with self.subTest(name=name):
                _h, session, _c, dev, light = self._light(raw)
                if mutate is not None:
                    mutate(dev)
                with self.assertRaises(Exception):
                    run(light.async_turn_on(**kwargs))
                self.assertEqual(session.control_calls, [])

    def test_turn_off_transition_rejected_zero_writes(self):
        _h, session, _c, _d, light = self._light()
        with self.assertRaises(Exception):
            run(light.async_turn_off(transition=5))
        self.assertEqual(session.control_calls, [])
        run(light.async_turn_off())
        self.assertEqual(writes(session), [("powerSwitch", 0)])


class U2ColourDomainTests(CloudU1U2Base):
    def test_ct_command_supersedes_rgb_mode_unconfirmed(self):
        _h, session, _c, dev, light = self._seeded()
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        self.assertIs(light.color_mode, ColorMode.RGB)
        session.calls.clear()
        run(light.async_turn_on(color_temp_kelvin=4000))
        self.assertEqual(writes(session), [("colorTemperatureK", 4000)])
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(light.color_temp_kelvin, 4000)
        # Historical RGB retained, not discarded to hide the mode.
        self.assertEqual(light.rgb_color, (255, 0, 0))
        attrs = light.extra_state_attributes
        self.assertEqual(attrs["govee_color_domain"], "color_temp")
        self.assertEqual(
            attrs["govee_color_domain_provenance"],
            "command_expectation_unconfirmed",
        )
        self.assertFalse(attrs["govee_color_domain_confirmed"])
        self.assertTrue(light.assumed_state)

    def test_rgb_ct_rgb_sequence(self):
        _h, session, _c, _d, light = self._seeded()
        run(light.async_turn_on(color_temp_kelvin=4000))
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        run(light.async_turn_on(rgb_color=(0, 0, 255)))
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.rgb_color, (0, 0, 255))
        self.assertEqual(light.color_temp_kelvin, 4000)  # retained
        run(light.async_turn_on(color_temp_kelvin=3000))
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(light.rgb_color, (0, 0, 255))  # retained
        self.assertEqual(writes(session), [
            ("colorTemperatureK", 4000),
            ("colorRgb", BLUE),
            ("colorTemperatureK", 3000),
        ])

    def test_black_rgb_is_a_real_colour(self):
        _h, session, _c, _d, light = self._seeded()
        run(light.async_turn_on(color_temp_kelvin=4000))
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        run(light.async_turn_on(rgb_color=(0, 0, 0)))
        self.assertEqual(writes(session)[-1], ("colorRgb", 0))
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.rgb_color, (0, 0, 0))

    def test_black_rgb_only_state_is_rgb_mode(self):
        _h, _s, _c, dev, light = self._light()
        dev.state.update({"powerSwitch": 1, "colorRgb": 0})
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.rgb_color, (0, 0, 0))

    def test_simultaneous_initial_fields_tie_breaks_to_kelvin(self):
        # First poll reports both retained fields at once; no order
        # evidence exists, so the deterministic tie-break (same as
        # the retained merged light) applies and is labelled as
        # freshness, not intent.
        _h, _s, _c, _d, light = self._seeded()
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(light.rgb_color, (255, 0, 0))
        self.assertEqual(light.color_temp_kelvin, 2700)
        attrs = light.extra_state_attributes
        self.assertEqual(attrs["govee_color_domain"], "color_temp")
        self.assertEqual(
            attrs["govee_color_domain_provenance"], "freshness")

    def test_poll_inactive_field_does_not_flip_rgb(self):
        _h, session, coord, _d, light = self._seeded()
        run(light.async_turn_on(rgb_color=(0, 0, 255)))
        self.assertIs(light.color_mode, ColorMode.RGB)
        state = {"powerSwitch": 1, "brightness": 80,
                 "colorRgb": BLUE, "colorTemperatureK": 2700}
        for _ in range(3):
            self._poll(session, coord, state)
            self.assertIs(light.color_mode, ColorMode.RGB)
            self.assertEqual(light.rgb_color, (0, 0, 255))
            self.assertEqual(light.color_temp_kelvin, 2700)
        # Expectation reconciled by the confirming poll.
        self.assertEqual(
            light.extra_state_attributes["govee_color_domain_provenance"],
            "report",
        )
        self.assertFalse(light.assumed_state)

    def test_poll_inactive_field_does_not_flip_ct(self):
        _h, session, coord, _d, light = self._seeded()
        run(light.async_turn_on(color_temp_kelvin=4000))
        state = {"powerSwitch": 1, "brightness": 80,
                 "colorRgb": RED, "colorTemperatureK": 4000}
        for _ in range(3):
            self._poll(session, coord, state)
            self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
            self.assertEqual(light.rgb_color, (255, 0, 0))
        self.assertEqual(
            light.extra_state_attributes["govee_color_domain_provenance"],
            "report",
        )
        self.assertFalse(light.assumed_state)

    def test_external_app_change_single_field_flips_domain(self):
        _h, session, coord, _d, light = self._seeded()
        run(light.async_turn_on(color_temp_kelvin=4000))
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": RED, "colorTemperatureK": 4000})
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        # External app sets blue; kelvin retained value unchanged.
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": BLUE, "colorTemperatureK": 4000})
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.rgb_color, (0, 0, 255))
        self.assertEqual(
            light.extra_state_attributes["govee_color_domain_provenance"],
            "report",
        )
        # External app sets kelvin; rgb retained value unchanged.
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": BLUE, "colorTemperatureK": 5000})
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(light.color_temp_kelvin, 5000)

    def test_both_fields_changed_in_one_poll_keeps_prior_domain(self):
        _h, session, coord, _d, light = self._seeded()
        run(light.async_turn_on(rgb_color=(0, 0, 255)))
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": BLUE, "colorTemperatureK": 2700})
        self.assertIs(light.color_mode, ColorMode.RGB)
        # Both retained values changed inside one poll interval:
        # order is unknowable, prior intent is retained, values update.
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": 0x00FF00, "colorTemperatureK": 5000})
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.rgb_color, (0, 255, 0))
        self.assertEqual(light.color_temp_kelvin, 5000)

    def test_stale_poll_inside_protection_does_not_undo_ct(self):
        _h, session, coord, _d, light = self._seeded()
        run(light.async_turn_on(color_temp_kelvin=4000))
        # Poll still reporting pre-command values.
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": RED, "colorTemperatureK": 2700})
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(light.color_temp_kelvin, 4000)
        self.assertEqual(
            light.extra_state_attributes["govee_color_domain_provenance"],
            "command_expectation_unconfirmed",
        )

    def test_delayed_precommand_report_rejected_by_causality(self):
        _h, _s, coord, dev, light = self._seeded()
        router = coord.router_for(dev)
        causal_generation = router.command_generation
        requested_at = time.time() - 10
        run(light.async_turn_on(color_temp_kelvin=4000))
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        # A report captured before the command lands afterwards.
        coord._note_polled_state(
            dev, router,
            {"powerSwitch": 1, "colorRgb": RED,
             "colorTemperatureK": 2700},
            requested_at=requested_at,
            causal_generation=causal_generation,
        )
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(light.color_temp_kelvin, 4000)

    def test_fresh_report_after_protection_reconciles(self):
        _h, _s, coord, dev, light = self._seeded()
        router = coord.router_for(dev)
        run(light.async_turn_on(color_temp_kelvin=4000))
        expectation_at = router.state["colorTemperatureK"].observed_at
        coord._note_polled_state(
            dev, router,
            {"powerSwitch": 1, "colorRgb": RED,
             "colorTemperatureK": 3000},
            requested_at=expectation_at + 121,
            causal_generation=router.command_generation,
        )
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(light.color_temp_kelvin, 3000)
        self.assertEqual(
            light.extra_state_attributes["govee_color_domain_provenance"],
            "report",
        )

    def test_failed_ct_command_does_not_flip_mode(self):
        _h, session, _c, _d, light = self._seeded()
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        self.assertIs(light.color_mode, ColorMode.RGB)
        session.control_error = 500
        with self.assertRaises(Exception):
            run(light.async_turn_on(color_temp_kelvin=4000))
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.rgb_color, (255, 0, 0))
        self.assertEqual(light.color_temp_kelvin, 2700)  # unchanged

    def test_failed_rgb_command_does_not_flip_mode(self):
        _h, session, _c, _d, light = self._seeded()
        run(light.async_turn_on(color_temp_kelvin=4000))
        session.control_error = 500
        with self.assertRaises(Exception):
            run(light.async_turn_on(rgb_color=(0, 0, 255)))
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)
        self.assertEqual(light.rgb_color, (255, 0, 0))  # unchanged

    def test_inactive_field_first_appearing_does_not_flip(self):
        # Polls first report only RGB; a later poll surfacing the
        # retained kelvin value is not proof CT became active.
        _h, session, coord, _d, light = self._seeded(state={
            "powerSwitch": 1, "brightness": 80, "colorRgb": RED})
        self.assertIs(light.color_mode, ColorMode.RGB)
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": RED, "colorTemperatureK": 2700})
        self.assertIs(light.color_mode, ColorMode.RGB)
        self.assertEqual(light.color_temp_kelvin, 2700)  # retained
        # A later kelvin change is change evidence and does flip.
        self._poll(session, coord, {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": RED, "colorTemperatureK": 4000})
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)

    def test_partial_failure_after_ct_keeps_accepted_domain(self):
        _h, session, _c, _d, light = self._seeded()
        run(light.async_turn_on(rgb_color=(255, 0, 0)))
        orig_request = session.request

        def request(method, url, headers=None, json=None):
            if url.endswith("/device/control") and (
                json["payload"]["capability"]["instance"] == "brightness"
            ):
                session.calls.append((method, url, json))
                return t.FakeResponse(status=500, payload={"code": 500})
            return orig_request(method, url, headers=headers, json=json)

        session.request = request
        with self.assertRaises(Exception) as ctx:
            run(light.async_turn_on(
                color_temp_kelvin=4000, brightness=128))
        self.assertIn("Partially accepted", str(ctx.exception))
        self.assertIn("colorTemperatureK", str(ctx.exception))
        # The CT write was accepted, so the domain honestly moved.
        self.assertIs(light.color_mode, ColorMode.COLOR_TEMP)

    def test_first_write_failure_is_not_partial(self):
        _h, session, _c, _d, light = self._light()
        session.control_error = 500
        with self.assertRaises(Exception) as ctx:
            run(light.async_turn_on(effect="Scene A", brightness=128))
        self.assertNotIn("Partially accepted", str(ctx.exception))
        self.assertEqual(writes(session), [("powerSwitch", 1)])

    def test_no_colour_state_deterministic_default(self):
        _h, _s, _c, _d, light = self._light()
        self.assertIs(light.color_mode, ColorMode.RGB)
        _h, _s, _c, _d, light = self._light(
            raw_light(scene=False, ct=False, rgb=False))
        self.assertIs(light.color_mode, ColorMode.BRIGHTNESS)


class U2MergedProjectionTests(unittest.TestCase):
    """Merged retained entity reads the common projection; its
    colour domain must agree with the cloud-only entity's rules."""

    def _merged(self):
        entry = t.lan_entry()
        hass, session, _e, coord, registry = t.make_cloud(
            devices=[raw_light()],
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

    def test_merged_rgb_then_ct_with_inactive_poll_fields(self):
        hass, session, coord, _reg, dev, identity = self._merged()
        run(coord._async_update_data())
        self._execute(coord, dev, rgb=(0, 0, 255))
        projection = t.unified.projected_state(hass, identity)
        self.assertEqual(projection["color_domain"], "rgb")
        self.assertEqual(projection["rgb"], (0, 0, 255))
        self.assertTrue(
            projection["provenance"]["colorDomain"]["expectation"])
        # Poll re-reports inactive kelvin: domain stays RGB and the
        # expectation reconciles to a report.
        session.state[t.LAN_ID] = {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": BLUE, "colorTemperatureK": 2700}
        run(coord._async_update_data())
        projection = t.unified.projected_state(hass, identity)
        self.assertEqual(projection["color_domain"], "rgb")
        self.assertFalse(
            projection["provenance"]["colorDomain"]["expectation"])

        self._execute(coord, dev, kelvin=4000)
        projection = t.unified.projected_state(hass, identity)
        self.assertEqual(projection["color_domain"], "color_temp")
        self.assertEqual(projection["kelvin"], 4000)
        self.assertEqual(projection["rgb"], (0, 0, 255))  # retained
        session.state[t.LAN_ID] = {
            "powerSwitch": 1, "brightness": 80,
            "colorRgb": BLUE, "colorTemperatureK": 4000}
        run(coord._async_update_data())
        projection = t.unified.projected_state(hass, identity)
        self.assertEqual(projection["color_domain"], "color_temp")
        self.assertFalse(
            projection["provenance"]["colorDomain"]["expectation"])


if __name__ == "__main__":
    unittest.main()
