"""Offline tests: plug discovery mapping, H5089 entities, Matter
routing/de-duplication, and dashboard-card registration.

Pure logic lives in plug_protocol.py (loaded directly).  HA-bound
modules (const/config_flow/editor/switch/__init__) cannot be imported
without Home Assistant, so their wiring is checked by source/AST
inspection against the same constants the pure tests exercise.
No Home Assistant, no Bluetooth hardware, no network, nothing here is
hardware proof.

Run: python3 -m unittest discover -s tests -v
"""

import ast
import importlib.util
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"


def load(name):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def source(name):
    return (PKG / name).read_text(encoding="utf-8")


plug = load("plug_protocol")

PLUG_SKUS = ("H5080", "H5082", "H5083", "H5085", "H5086", "H5089", "H5160", "H5161")


class PlugAdvertisementMappingTests(unittest.TestCase):
    def test_each_plug_sku_maps_from_advertised_names(self):
        for sku in PLUG_SKUS:
            for name in (
                f"Govee_{sku}_AB12",
                f"ihoment_{sku}_AB12",
                f"Minger_{sku}_AB12",
                f"GBK_{sku}_AB12",
                f"GVH_{sku}_AB12",
                f"GV{sku[1:]}_AB12",
                f"GVH{sku[1:]}",
                f"{sku}_AB12",
                sku,
                sku.lower(),
                f"govee_{sku.lower()}_ab12",
            ):
                with self.subTest(sku=sku, name=name):
                    self.assertEqual(plug.plug_model_from_advertisement(name), sku)

    def test_h5086_maps_from_chart_service_uuid_without_sku_name(self):
        match = plug.plug_advertisement_match(
            "Govee Smart Plug", [plug.H5086_CHART_SERVICE_UUID.upper()]
        )
        self.assertEqual((match.status, match.model), ("matched", "H5086"))

    def test_shared_control_service_uuid_never_names_a_plug(self):
        # Same UUID as lights/appliances: cannot identify a plug model.
        match = plug.plug_advertisement_match("Govee_AB12", [plug.SERVICE_UUID])
        self.assertEqual(match.status, "not_plug")
        self.assertIsNone(plug.plug_model_from_advertisement(None, [plug.SERVICE_UUID]))

    def test_name_service_conflict_is_not_guessed(self):
        match = plug.plug_advertisement_match(
            "Govee_H5080_AB12", [plug.H5086_CHART_SERVICE_UUID]
        )
        self.assertEqual(match.status, "conflict")
        self.assertIsNone(
            plug.plug_model_from_advertisement(
                "Govee_H5080_AB12", [plug.H5086_CHART_SERVICE_UUID]
            )
        )

    def test_h5081_is_unsupported_not_matched(self):
        match = plug.plug_advertisement_match("Govee_H5081_AB12")
        self.assertEqual((match.status, match.model), ("unsupported", "H5081"))
        self.assertIsNone(plug.plug_model_from_advertisement("Govee_H5081_AB12"))
        self.assertNotIn("H5081", plug.DISCOVERABLE_PLUG_MODELS)

    def test_unbounded_or_bare_digits_do_not_match(self):
        for name in ("Govee_H50801_AB12", "XH5080", "Room 5080", "Govee_H6008_AB12", "", None):
            with self.subTest(name=name):
                self.assertIsNone(plug.plug_model_from_advertisement(name))

    def test_discoverable_set_is_exactly_the_wired_plugs(self):
        self.assertEqual(plug.DISCOVERABLE_PLUG_MODELS, frozenset(PLUG_SKUS))

    def test_const_plug_models_include_h5085(self):
        tree = ast.parse(source("const.py"))
        plug_models = None
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "PLUG_MODELS" for t in node.targets
            ):
                plug_models = {
                    elt.value
                    for elt in node.value.args[0].elts
                    if isinstance(elt, ast.Constant)
                }
        self.assertEqual(plug_models, set(PLUG_SKUS))

    def test_config_flow_uses_plug_advertisement_mapping(self):
        flow = source("config_flow.py")
        self.assertIn("plug_advertisement_match", flow)
        self.assertIn("_advertised_model(discovery_info.name, discovery_info.service_uuids)", flow)
        # Manual + reconfigure paths use the same plug-aware helper.
        self.assertEqual(flow.count("_advertised_model(service_info.name, service_info.service_uuids)"), 2)
        self.assertIn("plug_advertisement_match", source("advertisement.py"))


class H5089EntityTests(unittest.TestCase):
    def test_h5089_entity_keys(self):
        self.assertEqual(
            plug.plug_entity_keys("H5089"),
            ("outlet_0", "outlet_1", "total", "night_light",
             "night_light_colour", "child_lock"),
        )
        self.assertEqual(plug.plug_entity_keys("H5080"), ("outlet_0",))
        self.assertEqual(plug.plug_entity_keys("H5082"), ("outlet_0", "outlet_1"))
        self.assertEqual(plug.plug_entity_keys("H5085"), ("outlet_0",))

    def test_total_switch_traced_cmd02(self):
        # Traced 2026-12-13 from targeted smali q()=[on].
        frame = plug.build_total_switch_write_frame("H5089", True)
        self.assertEqual((frame[0], frame[1], frame[2]), (0x33, 0x02, 0x01))
        frame = plug.build_switch_write_frame("H5089", False, outlet=None)
        self.assertEqual((frame[0], frame[1], frame[2]), (0x33, 0x01, 0xF0))
        with self.assertRaises(ValueError):
            plug.build_total_switch_write_frame("H5080", True)

    def test_night_light_frame_traced(self):
        cap = plug.capability_for("H5089")
        self.assertEqual(cap.night_light_cmd, 0x1B)  # b0()=27, not 0x00
        self.assertEqual(cap.total_switch_cmd, 0x02)
        frame = plug.build_night_light_write_frame("H5089", True)
        self.assertEqual(frame[:5].hex(), "331b010101")
        with self.assertRaises(ValueError):
            plug.build_night_light_write_frame("H5080", True)

    def test_switch_platform_wires_h5089_entities(self):
        switch = source("switch.py")
        self.assertIn("plug_entity_keys(coordinator.model)", switch)
        self.assertIn("class GoveePlugTotalSwitch", switch)
        self.assertIn("class GoveePlugNightLightSwitch", switch)
        self.assertIn("_plug_night_light", switch)
        self.assertIn("_plug_total", switch)
        self.assertIn("async_set_plug_night_light", switch)
        self.assertIn("class GoveePlugChildLockSwitch", switch)


class MatterRoutingTests(unittest.TestCase):
    def test_matter_preferred_models_from_intercept_evidence(self):
        self.assertEqual(
            plug.MATTER_PREFERRED_PLUG_MODELS, frozenset({"H5083", "H5085", "H5089"})
        )

    def test_local_ble_when_not_in_matter(self):
        for sku in PLUG_SKUS:
            decision = plug.matter_routing_decision(sku)
            self.assertEqual(decision.route, "local_ble")
            self.assertTrue(decision.create_entry)
            self.assertFalse(decision.suppress_basic_switch)
        self.assertTrue(plug.matter_routing_decision("H5085").matter_preferred)
        self.assertIn(
            "Matter integration",
            plug.matter_routing_decision("H5085").guidance,
        )

    def test_matter_duplicate_basic_only_plug_creates_no_entry(self):
        for sku in ("H5080", "H5082", "H5083", "H5085"):
            decision = plug.matter_routing_decision(sku, matter_same_device=True)
            self.assertEqual(decision.route, "matter_existing")
            self.assertFalse(decision.create_entry)
            self.assertTrue(decision.suppress_basic_switch)
        # H5089 night light/child lock are working extras now.
        decision = plug.matter_routing_decision("H5089", matter_same_device=True)
        self.assertEqual(decision.route, "matter_existing_plus_extras")
        self.assertTrue(decision.create_entry)
        self.assertTrue(decision.suppress_basic_switch)

    def test_matter_duplicate_h5086_keeps_extras_suppresses_basic(self):
        decision = plug.matter_routing_decision("H5086", matter_same_device=True)
        self.assertEqual(decision.route, "matter_existing_plus_extras")
        self.assertTrue(decision.create_entry)
        self.assertTrue(decision.suppress_basic_switch)
        self.assertIn("electric_reading", decision.guidance)

    def test_matter_duplicate_with_lan_extras(self):
        decision = plug.matter_routing_decision(
            "H6008", matter_same_device=True, local_ble_available=False, lan_available=True
        )
        self.assertEqual(decision.route, "matter_existing_plus_lan_extras")
        self.assertTrue(decision.create_entry)
        self.assertTrue(decision.suppress_basic_switch)

    def test_no_local_path_points_to_matter_setup(self):
        decision = plug.matter_routing_decision("H9999", local_ble_available=False)
        self.assertEqual(decision.route, "matter_setup")
        self.assertFalse(decision.create_entry)
        self.assertIn("revision", decision.guidance)

    def test_config_flow_wires_matter_decision_and_route(self):
        flow = source("config_flow.py")
        self.assertIn("matter_routing_decision", flow)
        self.assertIn('reason="matter_duplicate"', flow)
        self.assertIn('"matter_duplicate"', flow)  # manual-flow error key
        self.assertIn("async def async_step_matter", flow)
        self.assertIn('reason="matter_setup"', flow)
        self.assertIn("CONF_SUPPRESS_BASIC_SWITCH", flow)
        self.assertIn("CONF_SUPPRESS_BASIC_SWITCH", source("switch.py"))
        self.assertIn("CONF_SUPPRESS_BASIC_SWITCH", source("const.py"))


class CardRegistrationTests(unittest.TestCase):
    def test_card_files_and_constants_exist_and_agree(self):
        editor = source("editor.py")
        card_js = (PKG / "frontend" / "govee-connect-card.js").read_text(encoding="utf-8")
        self.assertIn('CARD_ELEMENT_NAME = "govee-connect-card"', editor)
        self.assertIn('CARD_EDITOR_ELEMENT_NAME = "govee-connect-card-editor"', editor)
        self.assertIn('CARD_FILENAME = "govee-connect-card.js"', editor)
        self.assertIn("frontend.add_extra_js_url(hass, CARD_MODULE_URL)", editor)
        self.assertIn("async_register_static_paths", editor)
        # JS defines the same elements and registers in the card picker.
        self.assertIn('"govee-connect-card"', card_js)
        self.assertIn('"govee-connect-card-editor"', card_js)
        self.assertIn("window.customCards", card_js)
        self.assertIn("getConfigElement", card_js)
        self.assertIn("getStubConfig", card_js)
        # Design dropdown in the card editor.
        self.assertIn('id="design"', card_js)
        self.assertIn('"simple"', card_js)
        self.assertIn('"compact"', card_js)
        self.assertIn("config-changed", card_js)

    def test_card_registered_unconditionally_in_setup(self):
        init = source("__init__.py")
        self.assertIn("async_register_frontend_card", init)
        setup = init.split("async def async_setup(")[1].split("async def ")[0]
        self.assertIn("await async_register_frontend_card(hass)", setup)

    def test_editor_panel_fallback_files_exist(self):
        # Panel fallback element + loader are present; the packaged
        # bootstrap/manifest are absent, so editor.py must fall back.
        self.assertTrue((PKG / "frontend" / "editor.js").is_file())
        self.assertTrue((PKG / "frontend" / "editor-loader.js").is_file())
        editor = source("editor.py")
        self.assertIn("EDITOR_FALLBACK_MODULE_URL", editor)
        self.assertIn('EDITOR_ELEMENT_NAME = "ha-govee-led-ble-editor"', editor)
        self.assertIn(
            'customElements.define("ha-govee-led-ble-editor"',
            (PKG / "frontend" / "editor.js").read_text(encoding="utf-8"),
        )

    def test_card_module_url_is_under_static_path(self):
        editor = source("editor.py")
        match = re.search(r'EDITOR_STATIC_URL = f"/\{DOMAIN\}_static"', editor)
        self.assertIsNotNone(match)
        self.assertIn('CARD_MODULE_URL = f"{EDITOR_STATIC_URL}/{CARD_FILENAME}', editor)


if __name__ == "__main__":
    unittest.main()
