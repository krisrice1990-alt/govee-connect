"""R1 (82657bd readiness review): H6057 light_switch routed switch.

The H6057 profile exposes ``light_switch`` and the direct local
callback works with fresh AA30 readback, but ``switch._BOOLEAN_CONTROLS``
omitted it, so ``_switch_command_supported`` rejected
``switch_light_switch`` and the unified router refused the public
entity action (zero local writes, "Bluetooth does not support this
operation") in linked configurations.

These tests drive the public entity ``async_turn_on``/``async_turn_off``
through the actual ``UnifiedDeviceRouter`` via production dispatch
(merged/linked cloud config, LOCAL_ONLY and AUTOMATIC), assert exact
operation/instance/value validation with zero-write refusals, audit
every profile's exposed boolean controls against the routed whitelist
so the omission pattern cannot recur, and cover the secondary
negative music-ACK ``RuntimeError`` wrapping in the device-music
select entity (only that path).

Real production ``switch``/``routing``/``unified_routing`` via the S1
harness, real ``select`` via the R146 harness, real profiles via the
gcp064 const harness.  Transports/coordinators are recording fakes at
the coordinator boundary (the coordinator's fresh-readback machinery
below that boundary is unchanged and covered elsewhere); no cloud
command may be sent under local-only.  No hardware claim.

Run: python3 -m unittest tests.test_r1_82657bd -v
"""

from __future__ import annotations

import importlib
import unittest
from types import SimpleNamespace

try:
    from tests import test_s1_adapter_contract as s1
    from tests import test_r146_periphery as r146
    from tests import test_effect_clear_production_path as eff
except ImportError:  # discover -s tests
    import test_s1_adapter_contract as s1  # type: ignore[no-redef]
    import test_r146_periphery as r146  # type: ignore[no-redef]
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]

R = s1.R
run = s1.run
command = s1._command
switch_mod = s1.switch_mod
real_const = eff.real_const

# Boolean controls a profile may expose that are deliberately NOT
# routed, with the documented reason.  Empty today: every exposed
# control is in the routed whitelist.  A future exposed control must
# either join the whitelist (with exact validation) or be recorded
# here with its refusal reason, or the audit test below fails.
DOCUMENTED_REFUSED: dict[str, str] = {}


def _exposed_controls(profile) -> set[str]:
    exposed = set(profile.boolean_controls)
    if getattr(profile, "supports_low_blue_light", False):
        exposed.add("low_blue_light")
    return exposed


class RoutedLightSwitchTests(s1.S1Fixture):
    """Public H6057 light_switch entity through the actual router."""

    def setUp(self):
        super().setUp()
        self.ble_coord.model = "H6057"
        self.ble_coord.profile.boolean_controls = {"light_switch"}
        self.ble_coord.profile.supports_low_blue_light = False
        self.ble_coord.boolean_control_state = {"light_switch": False}
        self.calls = []

        async def set_boolean(control, enabled):
            # Coordinator boundary: production coordinator enforces
            # profile qualification + fresh AA30 readback below here.
            self.calls.append((control, enabled))
            self.ble_coord.boolean_control_state[control] = enabled

        self.ble_coord.async_set_boolean_control = set_boolean
        entry = SimpleNamespace(runtime_data=self.ble_coord)
        self.entity = switch_mod.GoveeBLEControlSwitch(entry, "light_switch")
        self.entity.hass = self.hass

    def _assert_no_other_writes(self):
        self.assertEqual(self.hub.calls, [])
        self.assertEqual(self.ble_writes, [])
        self.assertEqual(self.ble_coord.calls, [])
        self.assertEqual(self.appliance_coord.calls, [])
        self.assertEqual(self.session.control_calls, [])

    def test_local_only_linked_turn_on_off_no_cloud(self):
        self.setup_merged_cloud(preference="local_only")
        run(self.entity.async_turn_on())
        run(self.entity.async_turn_off())
        self.assertEqual(
            self.calls,
            [("light_switch", True), ("light_switch", False)],
        )
        self._assert_no_other_writes()

    def test_automatic_linked_turn_on_off(self):
        self.setup_merged_cloud(preference="automatic")
        run(self.entity.async_turn_on())
        run(self.entity.async_turn_off())
        self.assertEqual(
            self.calls,
            [("light_switch", True), ("light_switch", False)],
        )
        self._assert_no_other_writes()

    def test_invalid_instance_value_zero_write_refusals(self):
        # Capture the production caller adapter _dispatch builds.
        captured = {}
        original = switch_mod.async_dispatch_local

        async def _capture(hass, identity, cmd, adapter):
            captured.update(command=cmd, adapter=adapter)
            return True

        switch_mod.async_dispatch_local = _capture
        try:
            run(self.entity.async_turn_on())
        finally:
            switch_mod.async_dispatch_local = original
        adapter = captured["adapter"]
        self.assertTrue(adapter.supports_command(captured["command"]))
        self.assertEqual(self.calls, [])  # capture sent nothing

        variants = [
            # Wrong instance for the operation.
            command("switch_light_switch", instance="gradual", value=1,
                    confirmed_state={"gradual": 1}),
            # Neighbouring control / arbitrary switch name.
            command("switch_gradual", instance="gradual", value=1,
                    confirmed_state={"gradual": 1}),
            command("switch_unknown_thing", instance="unknown_thing",
                    value=1, confirmed_state={"unknown_thing": 1}),
            # Invalid values: out of range, bool, string, float.
            command("switch_light_switch", instance="light_switch",
                    value=2, confirmed_state={"light_switch": 2}),
            command("switch_light_switch", instance="light_switch",
                    value=-1, confirmed_state={"light_switch": -1}),
            command("switch_light_switch", instance="light_switch",
                    value=True, confirmed_state={"light_switch": True}),
            command("switch_light_switch", instance="light_switch",
                    value="1", confirmed_state={"light_switch": "1"}),
            command("switch_light_switch", instance="light_switch",
                    value=1.0, confirmed_state={"light_switch": 1.0}),
            # Opposite value to the captured turn-on.
            command("switch_light_switch", instance="light_switch",
                    value=0, confirmed_state={"light_switch": 0}),
            # Confirmed state disagreeing with the value.
            command("switch_light_switch", instance="light_switch",
                    value=1, confirmed_state={"light_switch": 0}),
            # Wrong kind / extra payload fields the closure ignores.
            command("switch_light_switch", R.CommandKind.TOGGLE,
                    instance="light_switch", value=1,
                    confirmed_state={"light_switch": 1}),
            command("switch_light_switch", instance="light_switch",
                    value=1, power=True,
                    confirmed_state={"light_switch": 1}),
            command("switch_light_switch", instance="light_switch",
                    value=1, brightness_pct=50,
                    confirmed_state={"light_switch": 1}),
        ]
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertFalse(adapter.supports_command(variant))
                with self.assertRaises(R.RouteCommandError) as ctx:
                    run(adapter.execute(variant))
                self.assertIs(
                    ctx.exception.outcome,
                    R.CommandOutcome.DEFINITELY_NOT_SENT,
                )
        self.assertEqual(self.calls, [])


class BooleanControlWhitelistAuditTests(unittest.TestCase):
    """Every exposed boolean control is routed or documented refused."""

    def _assert_control_routed(self, sku, control):
        for value in (0, 1):
            cmd = command(
                f"switch_{control}",
                instance=control,
                value=value,
                confirmed_state={control: value},
            )
            if control in DOCUMENTED_REFUSED:
                self.assertFalse(
                    switch_mod._switch_command_supported(cmd),
                    (sku, control, DOCUMENTED_REFUSED[control]),
                )
            else:
                self.assertTrue(
                    switch_mod._switch_command_supported(cmd),
                    (sku, control),
                )

    def test_all_profiles_exposed_controls_routed(self):
        exposed_union: set[str] = set()
        profiles = dict(real_const.MODEL_PROFILES)
        profiles["<unsupported>"] = real_const.UNSUPPORTED_PROFILE
        # Dynamically resolved H6102 profiles (gradual/limit) too.
        h6102 = importlib.import_module("gcp064.h6102_capabilities")
        for pact in ((None, None), (10, 1), (10, 2), (1, 1), (1, 2)):
            resolution = h6102.resolve_h6102_capabilities(
                hardware="1.02.00", pact_type=pact[0], pact_code=pact[1]
            )
            profiles[f"H6102{pact}"] = resolution.profile
        for sku, profile in sorted(profiles.items()):
            for control in sorted(_exposed_controls(profile)):
                exposed_union.add(control)
                with self.subTest(sku=sku, control=control):
                    self._assert_control_routed(sku, control)
        # H6057 light_switch is the R1 control; it must be exposed
        # by its profile and present in the routed whitelist.
        self.assertIn(
            "light_switch",
            _exposed_controls(real_const.MODEL_PROFILES["H6057"]),
        )
        self.assertIn("light_switch", switch_mod._BOOLEAN_CONTROLS)
        # No omission and no arbitrary extra: whitelist is exactly
        # the exposed controls minus any documented refusals.
        self.assertEqual(
            set(switch_mod._BOOLEAN_CONTROLS),
            exposed_union - set(DOCUMENTED_REFUSED),
        )

    def test_arbitrary_switch_names_refused(self):
        for name in ("switch_", "switch_power", "switch_light",
                     "switch_light_switch_extra", "light_switch"):
            cmd = command(
                name,
                instance=name.removeprefix("switch_"),
                value=1,
                confirmed_state={name.removeprefix("switch_"): 1},
            )
            with self.subTest(name=name):
                self.assertFalse(
                    switch_mod._switch_command_supported(cmd)
                )


class DeviceMusicAckErrorTests(unittest.TestCase):
    """Negative music ACK RuntimeError -> localized select error."""

    def _music_entity(self, setter):
        coord = SimpleNamespace(
            address=s1.BLE_MAC,
            device_info={},
            hass=None,
            profile=SimpleNamespace(
                device_music_effects=("pinpu", "yuedong")
            ),
            device_music_effect="pinpu",
        )
        coord.async_set_device_music_effect = setter
        entity = r146.select_mod.GoveeDeviceMusicEffectSelect(
            SimpleNamespace(runtime_data=coord)
        )
        entity.hass = None
        return coord, entity

    def test_negative_ack_runtime_error_wrapped_selection_unchanged(self):
        async def rejected(option):
            # Sequence writer surfaces a negative upload ACK as
            # RuntimeError; coordinator state stays on the old
            # accepted selection.
            raise RuntimeError("device rejected music upload (ACK)")

        coord, entity = self._music_entity(rejected)
        self.assertEqual(entity.current_option, "pinpu")
        with self.assertRaises(Exception) as ctx:
            run(entity.async_select_option("yuedong"))
        self.assertNotIsInstance(ctx.exception, RuntimeError)
        self.assertEqual(
            getattr(ctx.exception, "translation_key", None),
            "device_command_failed",
        )
        self.assertEqual(coord.device_music_effect, "pinpu")
        self.assertEqual(entity.current_option, "pinpu")

    def test_runtime_error_not_wrapped_on_other_select_paths(self):
        # Scope guard: only the device-music path wraps RuntimeError.
        async def rejected(option):
            raise RuntimeError("unrelated failure")

        coord = SimpleNamespace(
            address=s1.BLE_MAC,
            device_info={},
            hass=None,
            profile=SimpleNamespace(supports_h60b0_native_frames=True),
            h60b0_music_effect=None,
        )
        coord.async_set_h60b0_music_effect = rejected
        entity = r146.select_mod.GoveeH60B0MusicEffectSelect(
            SimpleNamespace(runtime_data=coord)
        )
        entity.hass = None
        with self.assertRaises(RuntimeError):
            run(entity.async_select_option(entity.options[0]))


if __name__ == "__main__":
    unittest.main()
