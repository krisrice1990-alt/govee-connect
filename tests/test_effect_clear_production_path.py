"""Effect clear/off production-path, parity and causality tests.

v0.6.3 independent review follow-ups:

1. Selector normalisation must not drift: ``effect_names`` is the
   one shared implementation; the selector wrapper and the
   routing re-exports are checked against it alias by alias.
2. A production serializer-to-state integration path, not fake
   ``supports=True`` adapters: the real ``GoveeBLELight`` clear
   selector and supports grammar (via the S1 harness, which
   registers the production adapters), the real
   ``light_commands``/generated serializers for a real H617A
   profile, a recording BLE transport capturing exact frames,
   and the post-command unified projection.  Invalid aliases,
   unavailable routes, Cloud-only refusal, pre-send failure,
   failure after a partial write and genuine readback are all
   covered at that boundary.  The LAN clear path is exercised
   through the real ``lan_light.GoveeLight`` with a recording
   hub at the coordinator boundary.
3. Causality/provenance regressions not already covered by the
   V1/W1/W2 modules (which cover the cloud-poll causality,
   stale-poll protection and first-poll-unknown cases): a local
   ``ReportToken`` delayed pre-command report against a clear
   expectation, the exact confirmed-state protection boundary,
   equal-age scene/static evidence with and without intent, and
   retired/superseded expectations never becoming confirmed.

The generated serializers need the ``kaitaistruct`` runtime,
which Home Assistant installs from the manifest but the offline
test environment does not.  When it is absent a faithful minimal
runtime double is installed below (stream primitives and
write-back handling only); the production generated serializer
classes, ``const`` profiles and ``light_commands`` selection
logic under test are the real code, and every frame is asserted
against independently stated exact bytes.  No hardware claim.

Run: python3 -m unittest tests.test_effect_clear_production_path -v
"""

from __future__ import annotations

import ast
import asyncio
import dataclasses
import importlib
import io
import pathlib
import sys
import types
import unittest
from contextlib import asynccontextmanager
from types import SimpleNamespace

try:
    from tests import test_s1_adapter_contract as s1
except ImportError:  # discover -s tests (top-level modules)
    import test_s1_adapter_contract as s1  # type: ignore[no-redef]

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
run = s1.run
R = s1.R
Route = s1.Route
Outcome = s1.Outcome


# ---------------------------------------------------------------------------
# Minimal kaitaistruct runtime double (only when the real one is absent)
# ---------------------------------------------------------------------------

def _install_kaitai_double() -> None:
    try:
        import kaitaistruct  # noqa: F401

        return  # real runtime present: use it
    except ImportError:
        pass
    if "kaitaistruct" in sys.modules:
        return

    class KaitaiStructError(Exception):
        pass

    class ConsistencyError(KaitaiStructError):
        def __init__(self, id_, expected, actual):
            super().__init__(id_, expected, actual)
            self.id = id_
            self.expected = expected
            self.actual = actual

    class ValidationError(KaitaiStructError):
        pass

    class ValidationNotEqualError(ValidationError):
        pass

    class ValidationGreaterThanError(ValidationError):
        pass

    class ValidationLessThanError(ValidationError):
        pass

    class ValidationNotAnyOfError(ValidationError):
        pass

    class ValidationExprError(ValidationError):
        pass

    class KaitaiStream:
        class WriteBackHandler:
            def __init__(self, pos, handler):
                self.pos = pos
                self.handler = handler

        def __init__(self, io_):
            self._io = io_
            self.write_back_handler = None
            self._children = []

        def read_bytes(self, n):
            data = self._io.read(n)
            if len(data) != n:
                raise EOFError(n)
            return data

        def read_bytes_full(self):
            return self._io.read()

        def read_bytes_term(self, term, include, consume, eos_error):
            out = bytearray()
            while True:
                chunk = self._io.read(1)
                if not chunk:
                    if eos_error:
                        raise EOFError(term)
                    break
                if chunk[0] == term:
                    if include:
                        out += chunk
                    if not consume:
                        self._io.seek(-1, 1)
                    break
                out += chunk
            return bytes(out)

        def _read_int(self, n, signed, order):
            return int.from_bytes(
                self.read_bytes(n), order, signed=signed)

        def read_u1(self):
            return self._read_int(1, False, "little")

        def read_s1(self):
            return self._read_int(1, True, "little")

        def read_u2le(self):
            return self._read_int(2, False, "little")

        def read_u2be(self):
            return self._read_int(2, False, "big")

        def read_s2le(self):
            return self._read_int(2, True, "little")

        def read_s2be(self):
            return self._read_int(2, True, "big")

        def read_u4le(self):
            return self._read_int(4, False, "little")

        def read_u4be(self):
            return self._read_int(4, False, "big")

        def read_s4le(self):
            return self._read_int(4, True, "little")

        def read_s4be(self):
            return self._read_int(4, True, "big")

        def write_bytes(self, data):
            self._io.write(bytes(data))

        def _write_int(self, value, n, signed, order):
            self._io.write(
                int(value).to_bytes(n, order, signed=signed))

        def write_u1(self, value):
            self._write_int(value, 1, False, "little")

        def write_s1(self, value):
            self._write_int(value, 1, True, "little")

        def write_u2le(self, value):
            self._write_int(value, 2, False, "little")

        def write_u2be(self, value):
            self._write_int(value, 2, False, "big")

        def write_s2le(self, value):
            self._write_int(value, 2, True, "little")

        def write_s2be(self, value):
            self._write_int(value, 2, True, "big")

        def write_u4le(self, value):
            self._write_int(value, 4, False, "little")

        def write_u4be(self, value):
            self._write_int(value, 4, False, "big")

        def write_s4le(self, value):
            self._write_int(value, 4, True, "little")

        def write_s4be(self, value):
            self._write_int(value, 4, True, "big")

        def seek(self, pos):
            self._io.seek(pos)

        def pos(self):
            return self._io.tell()

        def size(self):
            here = self._io.tell()
            self._io.seek(0, 2)
            size = self._io.tell()
            self._io.seek(here)
            return size

        def is_eof(self):
            return self.pos() >= self.size()

        def to_byte_array(self):
            return self._io.getvalue()

        def add_child_stream(self, child):
            self._children.append(child)

        @staticmethod
        def resolve_enum(enum_cls, value):
            try:
                return enum_cls(value)
            except ValueError:
                return value

    class ReadWriteKaitaiStruct:
        def __init__(self, _io=None):
            self._io = _io
            self._dirty = True

        def _write__seq(self, io_=None):
            if io_ is not None:
                self._io = io_

        def _write(self, io_=None):
            if io_ is not None:
                self._io = io_
            self._check()
            self._write__seq(self._io)

            def flush(stream):
                for child in list(stream._children):
                    flush(child)
                    here = stream.pos()
                    stream.seek(child.write_back_handler.pos)
                    child.write_back_handler.handler(stream)
                    stream.seek(here)

            flush(self._io)
            self._dirty = False

        def _check(self):
            self._dirty = False

        def _read(self):
            pass

        def _fetch_instances(self):
            pass

    module = types.ModuleType("kaitaistruct")
    module.API_VERSION = (0, 11)
    module.__version__ = "0.11-test-double"
    module.BytesIO = io.BytesIO
    for name, value in list(locals().items()):
        if name[0].isupper():
            setattr(module, name, value)
    sys.modules["kaitaistruct"] = module


_install_kaitai_double()


def _stub_package(name, path):
    module = sys.modules.get(name)
    if module is None:
        module = types.ModuleType(name)
        module.__path__ = [str(path)]
        sys.modules[name] = module
    return module


# Absolute generated-protocol imports resolve to the real files
# without executing the Home Assistant package __init__.
_stub_package("custom_components", ROOT / "custom_components")
_stub_package("custom_components.govee_connect", PKG)
_stub_package("gcp064", PKG)

effect_names = importlib.import_module("gcp064.effect_names")
real_const = importlib.import_module("gcp064.const")
light_commands = importlib.import_module("gcp064.light_commands")
generated = importlib.import_module("gcp064.generated_protocol_adapter")
control_arbiter = importlib.import_module("gcp064.control_arbiter")
gcp_unified = importlib.import_module("gcp064.unified_routing")

# HA surface lan_light needs beyond the S1 stubs.
def _ha_stub(name, **attrs):
    module = sys.modules.get(name)
    if module is None:
        module = types.ModuleType(name)
        sys.modules[name] = module
    for key, value in attrs.items():
        if not hasattr(module, key):
            setattr(module, key, value)
    return module


_ha_stub("homeassistant.components.bluetooth",
         async_last_service_info=lambda *a, **k: None)
sys.modules["homeassistant.components"].bluetooth = sys.modules[
    "homeassistant.components.bluetooth"]
_ha_stub("homeassistant.components.light.const",
         ColorMode=s1._ColorMode, LightEntityFeature=s1._LightFeature)
_ha_stub("homeassistant.helpers.config_validation",
         byte=lambda v: v, positive_int=lambda v: int(v))
if "voluptuous" not in sys.modules:
    _vol = types.ModuleType("voluptuous")
    _vol.Schema = lambda schema: schema
    _vol.Optional = lambda key, default=None: key
    _vol.Required = lambda key, default=None: key
    _vol.In = lambda options: options
    _vol.All = lambda *a: a[-1] if a else None
    _vol.Coerce = lambda fn: fn
    _vol.Range = lambda **kw: (lambda v: v)
    sys.modules["voluptuous"] = _vol

lan_light_mod = importlib.import_module("gcp064.lan_light")
gcp_routing = importlib.import_module("gcp064.routing")

# Exact H617A frames (20-byte 33 .. xor form), stated independently
# of the serializer under test.
RGB_CLEAR_FRAME = bytes.fromhex(
    "330515010a141e0000000000ff7f0000000000a2")  # rgb (10,20,30), mask 0x7fff
CT_CLEAR_FRAME = bytes.fromhex(
    "330515010000000a8cffa657ff7f00000000002a")  # 2700K + companion rgb
POWER_ON_FRAME = bytes.fromhex(
    "3301010000000000000000000000000000000033")
BRIGHTNESS_50_FRAME = bytes.fromhex(
    "3304320000000000000000000000000000000005")

OFF_ALIASES = (
    "off", "Off", "OFF", " off ", "\toff\n", '"off"', "'off'",
    "“off”", "‘off’", "“Off”", ' "off" ', "''off''",
)


class EffectNameParityTests(unittest.TestCase):
    """One normalisation implementation, checked at every surface."""

    def test_off_aliases_agree_everywhere(self):
        selector = s1._selector_ns["normalise_effect_name"]
        for alias in OFF_ALIASES:
            with self.subTest(alias=alias):
                self.assertEqual(
                    effect_names.normalise_effect_name(alias), "off")
                self.assertEqual(selector(alias), "off")
                self.assertEqual(
                    s1.unified.normalise_effect_name(alias), "off")
                self.assertTrue(effect_names.is_effect_off(alias))
                self.assertTrue(s1.unified.is_effect_off(alias))
                self.assertEqual(
                    effect_names.effect_value_mode(alias), "static")
                self.assertEqual(
                    s1.unified.effect_value_mode(alias), "static")
                self.assertEqual(
                    s1.unified.instance_value_mode("effect", alias),
                    "static")

    def test_named_whitespace_and_casefold_parity(self):
        selector = s1._selector_ns["normalise_effect_name"]
        cases = {
            "Scene A": "scene a",
            "  Scene\t  A\n B  ": "scene a b",
            "off season": "off season",
            "Custom": "custom",
            "STRASSE": "strasse",
            "Straße": "strasse",  # casefold, not lower()
            "İ": "i̇",
            "“Scene A”": "scene a",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(
                    effect_names.normalise_effect_name(raw), expected)
                self.assertEqual(selector(raw), expected)
                self.assertEqual(
                    s1.unified.normalise_effect_name(raw), expected)
                self.assertFalse(effect_names.is_effect_off(raw))
                self.assertEqual(
                    effect_names.effect_value_mode(raw), "scene")

    def test_empty_and_non_string_parity(self):
        selector = s1._selector_ns["normalise_effect_name"]
        for empty in ("", "   ", "\t\n", '""', "“”"):
            with self.subTest(empty=empty):
                self.assertEqual(
                    effect_names.normalise_effect_name(empty), "")
                self.assertEqual(selector(empty), "")
                self.assertFalse(effect_names.is_effect_off(empty))
                self.assertIsNone(effect_names.effect_value_mode(empty))
                self.assertIsNone(s1.unified.effect_value_mode(empty))
        for non_string in (None, 0, 1, True, b"off", ["off"]):
            with self.subTest(non_string=non_string):
                # Routing/core surface: no name, no mode evidence.
                self.assertIsNone(
                    effect_names.normalise_effect_name(non_string))
                self.assertIsNone(
                    s1.unified.normalise_effect_name(non_string))
                self.assertFalse(effect_names.is_effect_off(non_string))
                self.assertIsNone(
                    effect_names.effect_value_mode(non_string))
                # Selector surface keeps its str -> str contract.
                with self.assertRaises(TypeError):
                    selector(non_string)

    def test_single_shared_implementation(self):
        # Routing re-exports the shared functions themselves, not
        # copies that could drift.
        self.assertIs(
            gcp_unified.normalise_effect_name,
            effect_names.normalise_effect_name)
        self.assertIs(gcp_unified.is_effect_off, effect_names.is_effect_off)
        self.assertIs(
            gcp_unified.effect_value_mode, effect_names.effect_value_mode)
        self.assertEqual(gcp_unified.EFFECT_OFF, effect_names.EFFECT_OFF)
        self.assertEqual(effect_names.EFFECT_OFF, "off")
        # The selector imports the shared core (source-level, since
        # its catalogue imports cannot load offline).
        selector_source = (PKG / "effect_selector.py").read_text()
        self.assertIn("from .effect_names import EFFECT_OFF", selector_source)
        self.assertIn(
            "from .effect_names import normalise_effect_name as "
            "_normalise_effect_name",
            selector_source)
        # Routing must not gain compiler/catalogue imports.
        unified_tree = ast.parse(
            (PKG / "unified_routing.py").read_text())
        imported = {
            node.module
            for node in ast.walk(unified_tree)
            if isinstance(node, ast.ImportFrom) and node.level == 1
        }
        self.assertIn("effect_names", imported)
        self.assertFalse(
            imported & {"effect_compiler", "effect_catalogue",
                        "effect_selector", "scenes"})
        # effect_names itself is dependency-light: stdlib only.
        names_tree = ast.parse((PKG / "effect_names.py").read_text())
        for node in ast.walk(names_tree):
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, ("__future__", "typing"))
            elif isinstance(node, ast.Import):
                self.fail(f"effect_names imports {node.names}")


class RecordingBleCoordinator:
    """BLE transport boundary: records exact frames written.

    ``send_script`` queues per-frame outcomes: ``ok`` records and
    returns, ``pre_send`` raises a typed definitely-not-sent error
    before recording, ``after_write`` records the frame and then
    raises (link lost after the write -- outcome uncertain).
    """

    def __init__(self, hass, *, model="H617A", profile=None):
        self.hass = hass
        self.address = s1.BLE_MAC
        self.model = model
        self.profile = profile or real_const.get_profile(model)
        self.device_info = {}
        self.available = True
        self.last_update_success = True
        self.data = {}
        self.frames = []
        self.send_script = []
        self.refresh_calls = []
        self._control_arbiter = control_arbiter.BLEControlArbiter()
        # Coordinator state fields light.py snapshots for rollback.
        self.is_on = True
        self.brightness_pct = 80
        self.rgb_color = (10, 20, 30)
        self.color_temp_kelvin = None
        self.effect = "BleScene"
        self.video_saturation = None
        self.rgb_color_source = "observed"
        self.color_temp_kelvin_source = "initial"
        self.segment_colors = []
        self.video_full_screen = None
        self.video_sound_effects = None
        self.video_sound_effects_softness = None
        self.white_brightness = None
        self.music_sensitivity = 50
        self._music_calm = False
        self.music_color = None
        self.diy_code = None
        self.music_mode = "off"
        self.video_mode = "off"
        self.color_mode = None
        self._scene_code = None
        self.segment_brightness = []
        self.segment_state_source = "initial"
        self.segment_state_observed_at = None
        self._segment_groups_observed = False
        self._segment_query_colors = []
        self._segment_query_brightness = []
        self._profile_generation = 0
        self._field_revisions = {}
        self._domain_revisions = {}
        self._static_write_attempts = 0
        self.effect_categories = None
        self.effect_families = None
        self.prefix_effect_names = False
        self.always_include_custom_effects = False

    @asynccontextmanager
    async def async_mask_transaction(self):
        yield

    async def send_command(self, packet, *, write_guard=None,
                           state_values=None):
        outcome = self.send_script.pop(0) if self.send_script else "ok"
        if outcome == "pre_send":
            raise R.RouteCommandError(
                Outcome.DEFINITELY_NOT_SENT,
                "transport refused before any write")
        self.frames.append(bytes(packet))
        if outcome == "after_write":
            raise RuntimeError("link lost after write")

    async def refresh_state(self, **expectations):
        self.refresh_calls.append(expectations)
        return True

    def async_set_updated_data(self, data):
        self.data = data


_LIGHT_PATCHES = {
    "build_color_rgb": light_commands.build_color_rgb,
    "build_color_temp": light_commands.build_color_temp,
    "normalize_kelvin": light_commands.normalize_kelvin,
    "kelvin_companion_rgb": light_commands.kelvin_companion_rgb,
    "build_power": generated.build_power,
    "build_brightness": generated.build_brightness,
    "require_profile_packet": generated.require_profile_packet,
    "async_control_intent": control_arbiter.async_control_intent,
    "ControlIntent": control_arbiter.ControlIntent,
}
_LIGHT_ORIGINALS = {}


def _patch_light_serializers(test):
    if not _LIGHT_ORIGINALS:
        for name, value in _LIGHT_PATCHES.items():
            _LIGHT_ORIGINALS[name] = getattr(s1.light_mod, name)
            setattr(s1.light_mod, name, value)

    def restore():
        for name, value in _LIGHT_ORIGINALS.items():
            setattr(s1.light_mod, name, value)
        _LIGHT_ORIGINALS.clear()

    test.addCleanup(restore)


class ProductionClearFixture(s1.S1Fixture):
    """S1 production adapters + real serializers + recording BLE."""

    def setUp(self):
        super().setUp()
        _patch_light_serializers(self)
        self.coord = RecordingBleCoordinator(self.hass)
        self.ble_coord = self.coord
        self.ble_light.coordinator = self.coord
        # Undo the S1 transport-boundary doubles: the real entity
        # turn-on/off paths run, frames land on the recording
        # coordinator above.
        del self.ble_light._async_turn_on_local
        del self.ble_light._async_turn_off_local

    @property
    def identity(self):
        return self.ble_light._identity

    def seed_scene(self):
        self.registry.note_local_state(
            self.identity,
            {"effect": "Sunrise", "powerSwitch": 1},
            route=Route.LAN,
        )
        projection = self.projection()
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Sunrise")

    def projection(self):
        return s1.unified.projected_state(self.hass, self.identity)

    def assert_no_writes_anywhere(self):
        self.assertEqual(self.coord.frames, [])
        self.assertEqual(self.hub.calls, [])
        if self.session is not None:
            self.assertEqual(self.session.control_calls, [])


class BleClearProductionTests(ProductionClearFixture):
    def test_every_off_alias_reaches_rgb_clear_serializer(self):
        for alias in OFF_ALIASES:
            with self.subTest(alias=alias):
                self.setUp()  # fresh registry/projection per alias
                self.seed_scene()
                run(self.ble_light.async_turn_on(effect=alias))
                self.assertEqual(self.coord.frames, [RGB_CLEAR_FRAME])
                parsed = light_commands.parse_static_write(
                    self.coord.frames[0], "H617A",
                    profile=self.coord.profile)
                self.assertEqual(parsed.rgb, (10, 20, 30))
                self.assertEqual(parsed.segment_mask, 0x7FFF)
                projection = self.projection()
                self.assertEqual(projection["light_mode"], "static")
                self.assertIsNone(projection["effect"])
                provenance = projection["provenance"]["lightMode"]
                self.assertTrue(provenance["expectation"])
                self.assertFalse(provenance["confirmed"])
                # Historical scene retained, not presented active.
                self.assertEqual(
                    projection["instances"]["effect"], "Sunrise")

    def test_off_alias_reaches_ct_clear_serializer(self):
        self.coord.color_temp_kelvin = 2700
        self.seed_scene()
        run(self.ble_light.async_turn_on(effect=" “Off” "))
        self.assertEqual(self.coord.frames, [CT_CLEAR_FRAME])
        parsed = light_commands.parse_static_write(
            self.coord.frames[0], "H617A", profile=self.coord.profile)
        self.assertEqual(parsed.kelvin, 2700)
        self.assertEqual(self.projection()["light_mode"], "static")

    def test_clear_from_off_powers_on_then_repaints(self):
        self.coord.is_on = False
        self.seed_scene()
        run(self.ble_light.async_turn_on(effect="off", brightness=128))
        self.assertEqual(
            self.coord.frames,
            [POWER_ON_FRAME, BRIGHTNESS_50_FRAME, RGB_CLEAR_FRAME])
        self.assertEqual(self.projection()["light_mode"], "static")

    def test_merged_routed_clear_alias_uses_lan_not_cloud(self):
        self.setup_merged_cloud()
        self.seed_scene()
        self.hub.is_on = True
        run(self.ble_light.async_turn_on(effect="“OFF”"))
        # LAN is the preferred local route and now claims clear:
        # it repaints static RGB; Bluetooth and cloud send nothing.
        self.assertEqual(self.hub.calls, [("LAN:rgb", 10, 20, 30)])
        self.assertEqual(self.coord.frames, [])
        self.assertEqual(self.session.control_calls, [])
        projection = self.projection()
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertFalse(
            projection["provenance"]["lightMode"]["confirmed"])

    def test_merged_routed_lan_clear_alias_repaints_static(self):
        # Merged LAN entity, Bluetooth unavailable: the LAN routed
        # executor itself must serve clear/off (repaint static),
        # not fail or send the alias to the hub scene-apply path.
        self.setup_merged_cloud()
        self.coord.available = False
        lan_identity = self.lan_light._identity
        self.registry.note_local_state(
            lan_identity, {"effect": "Sunrise", "powerSwitch": 1},
            route=Route.LAN)
        self.hub.is_on = True
        run(self.lan_light.async_turn_on(effect="“Off”"))
        self.assertEqual(self.hub.calls, [("LAN:rgb", 10, 20, 30)])
        self.assertEqual(self.coord.frames, [])
        self.assertEqual(self.session.control_calls, [])
        projection = s1.unified.projected_state(
            self.hass, lan_identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        self.assertFalse(
            projection["provenance"]["lightMode"]["confirmed"])

    def test_unknown_effect_aliases_zero_writes_direct(self):
        self.coord.is_on = False  # power would be the first write
        self.seed_scene()
        for unknown in ("NoSuchEffect", "off season", "", "  "):
            with self.subTest(unknown=unknown):
                with self.assertRaises(Exception):
                    run(self.ble_light.async_turn_on(
                        effect=unknown, brightness=128))
                self.assert_no_writes_anywhere()
                projection = self.projection()
                self.assertEqual(projection["light_mode"], "scene")
                self.assertEqual(projection["effect"], "Sunrise")

    def test_unknown_effect_zero_writes_merged(self):
        self.setup_merged_cloud()
        self.seed_scene()
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(effect="NoSuchEffect"))
        self.assert_no_writes_anywhere()
        self.assertEqual(self.projection()["light_mode"], "scene")
        self.assertEqual(self.projection()["effect"], "Sunrise")

    def test_unsupported_clear_serializer_zero_writes(self):
        # Retained kelvin on a model with no CT serializer: the
        # supports predicate must not claim clear, and the direct
        # path must fail before the power/brightness writes.
        self.coord.model = "H6008"
        self.coord.profile = real_const.get_profile("H6008")
        self.coord.color_temp_kelvin = 2700
        self.coord.is_on = False
        command = R.RoutedCommand(
            R.Operation("light_turn_on", R.CommandKind.ABSOLUTE),
            power=True, effect="off")
        self.assertFalse(self.ble_light._ble_supports(command))
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(
                effect="off", brightness=128))
        self.assert_no_writes_anywhere()

        # No static colour capability at all.
        self.coord.color_temp_kelvin = None
        self.coord.profile = dataclasses.replace(
            real_const.get_profile("H617A"),
            supports_rgb=False, supports_color_temperature=False)
        self.assertFalse(self.ble_light._ble_supports(command))
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(effect="off"))
        self.assert_no_writes_anywhere()

    def test_unavailable_routes_zero_writes_scene_intact(self):
        self.setup_merged_cloud()
        self.seed_scene()
        self.coord.available = False
        self.hub.available = False
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(effect="off"))
        self.assert_no_writes_anywhere()
        self.assertEqual(self.projection()["light_mode"], "scene")
        self.assertEqual(self.projection()["effect"], "Sunrise")

    def test_pre_send_failure_keeps_scene_no_expectation(self):
        # Typed definitely-not-sent from the transport must keep
        # its classification through the entity rollback path:
        # scene stays active, no static expectation is noted, and
        # no backup route is silently used for an effect the
        # cloud cannot serve.
        self.setup_merged_cloud()
        self.hub.available = False  # Bluetooth serves
        self.seed_scene()
        self.coord.send_script = ["pre_send"]
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(effect="off"))
        self.assert_no_writes_anywhere()
        projection = self.projection()
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Sunrise")
        self.assertFalse(
            projection["provenance"]["lightMode"]["expectation"])

    def test_pre_send_failure_direct_keeps_scene(self):
        self.seed_scene()
        self.coord.send_script = ["pre_send"]
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(effect="Off"))
        self.assert_no_writes_anywhere()
        self.assertEqual(self.projection()["light_mode"], "scene")

    def test_cloud_only_zero_local_writes(self):
        self.setup_merged_cloud(preference="cloud_only")
        self.seed_scene()
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(effect="off"))
        # Zero local writes; the cloud has no clear/off scene to
        # serve either, so nothing is sent anywhere and the scene
        # presentation is untouched.
        self.assert_no_writes_anywhere()
        self.assertEqual(self.projection()["light_mode"], "scene")
        self.assertEqual(self.projection()["effect"], "Sunrise")

    def test_partial_write_then_clear_pre_send_keeps_scene(self):
        # Power and brightness frames land; the clear frame is
        # refused pre-send.  The error surfaces, the frames that
        # did land are exactly the power/brightness frames, and
        # the scene is not presented as cleared.
        self.setup_merged_cloud()
        self.hub.available = False  # Bluetooth serves
        self.seed_scene()
        self.coord.is_on = False
        self.coord.send_script = ["ok", "ok", "pre_send"]
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(
                effect="off", brightness=128))
        self.assertEqual(
            self.coord.frames, [POWER_ON_FRAME, BRIGHTNESS_50_FRAME])
        self.assertEqual(self.session.control_calls, [])
        projection = self.projection()
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Sunrise")

    def test_partial_write_clear_uncertain_is_expectation_not_confirmed(self):
        # Power and brightness land; the clear frame is written
        # and then the link drops.  The error surfaces and the
        # static mode is an unconfirmed expectation (it may have
        # landed) -- never confirmed, never silently scene.
        self.setup_merged_cloud()
        self.hub.available = False  # Bluetooth serves
        self.seed_scene()
        self.coord.is_on = False
        self.coord.send_script = ["ok", "ok", "after_write"]
        with self.assertRaises(Exception):
            run(self.ble_light.async_turn_on(
                effect="off", brightness=128))
        self.assertEqual(
            self.coord.frames,
            [POWER_ON_FRAME, BRIGHTNESS_50_FRAME, RGB_CLEAR_FRAME])
        self.assertEqual(self.session.control_calls, [])
        projection = self.projection()
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        provenance = projection["provenance"]["lightMode"]
        self.assertTrue(provenance["expectation"])
        self.assertFalse(provenance["confirmed"])
        self.assertTrue(self.ble_light.assumed_state)

    def test_genuine_readback_reconciles_without_claiming_confirmation(self):
        self.setup_merged_cloud()
        self.hub.available = False  # Bluetooth serves
        self.seed_scene()
        run(self.ble_light.async_turn_on(effect="off"))
        self.assertEqual(self.coord.frames, [RGB_CLEAR_FRAME])
        self.assertTrue(
            self.projection()["provenance"]["lightMode"]["expectation"])
        # Genuine device report after the clear: effect off and
        # the repainted colour.  Expectation reconciles to report
        # provenance; confirmed stays False -- a report is
        # evidence, not a physical acknowledgement claim beyond
        # what was reported.
        self.registry.note_local_state(
            self.identity,
            {"effect": "off", "colorRgb": 0x0A141E},
            route=Route.BLUETOOTH,
            report_generation=7,
            report_stream=("ble", s1.BLE_MAC),
        )
        projection = self.projection()
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        provenance = projection["provenance"]["lightMode"]
        self.assertFalse(provenance["expectation"])
        self.assertFalse(provenance["confirmed"])
        self.assertEqual(projection["rgb"], (10, 20, 30))

    def test_readback_scene_still_active_wins_over_clear_expectation(self):
        self.setup_merged_cloud()
        self.hub.available = False  # Bluetooth serves
        self.seed_scene()
        run(self.ble_light.async_turn_on(effect="off"))
        self.assertEqual(self.projection()["light_mode"], "static")
        # The device genuinely reports a (different) scene active
        # after the clear: device truth replaces the expectation
        # instead of the clear being presented as confirmed.
        self.registry.note_local_state(
            self.identity,
            {"effect": "Sunset"},
            route=Route.BLUETOOTH,
            report_generation=8,
            report_stream=("ble", s1.BLE_MAC),
        )
        projection = self.projection()
        self.assertEqual(projection["light_mode"], "scene")
        self.assertEqual(projection["effect"], "Sunset")
        self.assertFalse(
            projection["provenance"]["lightMode"]["expectation"])
        self.assertFalse(
            projection["provenance"]["lightMode"]["confirmed"])


class RecordingLanHub:
    """LAN coordinator boundary for the real lan_light entity."""

    def __init__(self):
        self.available = True
        self.is_on = True
        self.effect_list = ["Sunrise"]
        self.calls = []
        self.supported_color_modes = {
            s1._ColorMode.RGB, s1._ColorMode.COLOR_TEMP}
        self.min_color_temp_kelvin = 2000
        self.max_color_temp_kelvin = 6500
        self.unique_device_id = s1.LAN_ID
        self.segment_count = 0
        self.brightness_raw = 80
        self.color_temp_kelvin = None
        self.rgb_color = (10, 20, 30)
        self.current_rgb_color = (10, 20, 30)
        self.inferred_effect = "Sunrise"

    async def async_turn_on(self):
        self.calls.append(("turn_on",))
        self.is_on = True

    async def async_turn_off(self):
        self.calls.append(("turn_off",))
        self.is_on = False

    async def async_set_brightness(self, brightness):
        self.calls.append(("brightness", brightness))

    async def async_set_rgb_color(self, r, g, b, *, verify=True):
        self.calls.append(("rgb", (r, g, b), verify))

    async def async_set_color_temp(self, kelvin, *, verify=True):
        self.calls.append(("kelvin", kelvin, verify))

    async def async_apply_effect(self, effect):
        self.calls.append(("apply_effect", effect))
        raise gcp_routing.RouteCommandError(
            gcp_routing.CommandOutcome.DEFINITELY_NOT_SENT,
            f"Effect {effect!r} is not available; nothing was sent")


class LanClearProductionTests(unittest.TestCase):
    def _entity(self, hub):
        entry = SimpleNamespace(
            data={"lan_sku": "H6008"}, options={})
        entity = lan_light_mod.GoveeLight(hub, entry)
        entity.hass = SimpleNamespace()
        entity.async_write_ha_state = lambda: None
        entity._attr_is_on = hub.is_on
        entity._attr_rgb_color = (10, 20, 30)
        entity._attr_effect = "Sunrise"
        entity._attr_effect_list = ["Sunrise"]
        return entity

    def test_every_off_alias_repaints_static_rgb(self):
        for alias in OFF_ALIASES:
            with self.subTest(alias=alias):
                hub = RecordingLanHub()
                entity = self._entity(hub)
                run(entity.async_turn_on(effect=alias))
                # Exact static repaint at the coordinator boundary;
                # the scene-apply path is never touched.
                self.assertEqual(hub.calls, [("rgb", (10, 20, 30), True)])
                self.assertEqual(entity._attr_effect, "off")

    def test_off_alias_from_off_powers_on_first(self):
        hub = RecordingLanHub()
        hub.is_on = False
        entity = self._entity(hub)
        run(entity.async_turn_on(effect="“Off”"))
        self.assertEqual(
            hub.calls, [("turn_on",), ("rgb", (10, 20, 30), True)])
        self.assertEqual(entity._attr_effect, "off")


class CausalityProvenanceTests(unittest.TestCase):
    """Delayed/equal-age/retirement evidence at production boundaries."""

    def _registry(self):
        hass = s1.FakeHass()
        registry = s1.unified.get_registry(hass)
        identity = R.DeviceIdentity(
            source="bluetooth", identifier=s1.BLE_MAC)
        router = registry._router_for_identity(identity, create=True)
        return hass, registry, identity, router

    def _projection(self, hass, identity):
        return s1.unified.projected_state(hass, identity)

    def test_delayed_precommand_report_cannot_undo_clear(self):
        hass, registry, identity, router = self._registry()
        registry.note_local_state(
            identity, {"effect": "Sunrise"}, route=Route.LAN,
            observed_at=1000.0)
        # Status query issued before the clear command.
        token = registry.report_token(identity, Route.BLUETOOTH)
        s1.unified.note_light_mode(
            router, "static", observed_at=1010.0,
            source=Route.BLUETOOTH, expectation=True)
        # The pre-command reply arrives late, reporting a scene.
        registry.note_local_state(
            identity, {"effect": "Sunset"}, route=Route.BLUETOOTH,
            observed_at=1020.0, report_token=token)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "static")
        self.assertIsNone(projection["effect"])
        provenance = projection["provenance"]["lightMode"]
        self.assertTrue(provenance["expectation"])
        self.assertFalse(provenance["confirmed"])
        # The delayed scene value is retained as history only.
        self.assertEqual(projection["instances"]["effect"], "Sunset")

    def test_protection_window_boundary_exact(self):
        _hass, _registry, _identity, router = self._registry()
        # Confirmed local colour at t=1000.
        router.note_state(
            "colorRgb", 0xFF0000, observed_at=1000.0,
            source=Route.BLUETOOTH, confirmed=True)
        window = s1.unified.CONFIRMED_STATE_PROTECTION_SECONDS
        # Unconfirmed cloud contradiction inside the window: kept.
        result = router.note_state(
            "colorRgb", 0x0000FF, observed_at=1000.0 + window - 0.001,
            source=Route.CLOUD, confirmed=False)
        self.assertFalse(result.accepted_incoming)
        self.assertEqual(router.state["colorRgb"].value, 0xFF0000)
        # At the exact boundary the window has expired: the newer
        # cloud value is genuine external-change evidence again.
        result = router.note_state(
            "colorRgb", 0x0000FF, observed_at=1000.0 + window,
            source=Route.CLOUD, confirmed=False)
        self.assertTrue(result.accepted_incoming)
        self.assertEqual(router.state["colorRgb"].value, 0x0000FF)
        self.assertFalse(router.state["colorRgb"].confirmed)

    def test_equal_age_scene_and_static_without_intent_is_unknown(self):
        hass, registry, identity, _router = self._registry()
        registry.note_local_state(
            identity,
            {"effect": "Sunrise", "colorRgb": 0xFF0000},
            route=Route.LAN, observed_at=1000.0)
        projection = self._projection(hass, identity)
        # Same timestamp, no intent: order is unknowable, so no
        # mode is presented and the historical scene is not
        # advertised as active.
        self.assertNotIn("light_mode", projection)
        self.assertNotIn("effect", projection)
        self.assertEqual(projection["instances"]["effect"], "Sunrise")
        self.assertEqual(projection["rgb"], (255, 0, 0))

    def test_equal_age_opposing_field_does_not_beat_intent(self):
        for intent, field, value in (
            ("scene", "colorRgb", 0xFF0000),
            ("static", "effect", "Sunrise"),
        ):
            with self.subTest(intent=intent):
                hass, registry, identity, router = self._registry()
                s1.unified.note_light_mode(
                    router, intent, observed_at=1000.0,
                    source=Route.BLUETOOTH, expectation=True)
                registry.note_local_state(
                    identity, {field: value}, route=Route.CLOUD,
                    observed_at=1000.0)
                projection = self._projection(hass, identity)
                # Equal age is not fresher: documented tie-break
                # keeps the explicit intent.
                self.assertEqual(projection["light_mode"], intent)

    def test_retired_expectations_never_confirmed(self):
        _hass, _registry, _identity, router = self._registry()
        router.note_state(
            "colorRgb", 0xFF0000, observed_at=1000.0,
            source=Route.CLOUD, expectation=True)
        router.note_state(
            "colorDomain", "rgb", observed_at=1000.0,
            source=Route.CLOUD, expectation=True)
        s1.unified.note_light_mode(
            router, "scene", observed_at=1010.0,
            source=Route.CLOUD, expectation=True)
        for instance in ("colorRgb", "colorDomain"):
            obs = router.state[instance]
            self.assertFalse(obs.expectation, instance)
            self.assertFalse(obs.confirmed, instance)
        self.assertEqual(router.state["colorRgb"].value, 0xFF0000)
        # A later unconfirmed report matching the retired value
        # still does not promote it to confirmed.
        router.note_state(
            "colorRgb", 0xFF0000, observed_at=1020.0,
            source=Route.LAN, confirmed=False)
        self.assertFalse(router.state["colorRgb"].confirmed)
        self.assertFalse(router.state["colorRgb"].expectation)

    def test_retire_superseded_mode_expectation_provenance(self):
        hass, _registry, identity, router = self._registry()
        router.note_state(
            "colorRgb", 0xFF0000, observed_at=900.0,
            source=Route.LAN, confirmed=False)
        router.note_state(
            "colorDomain", "rgb", observed_at=1000.0,
            source=Route.CLOUD, expectation=True)
        s1.unified.note_light_mode(
            router, "static", observed_at=1000.0,
            source=Route.CLOUD, expectation=True)
        # Fresher cloud scene field resolves the mode by
        # freshness while the static expectation is still pending.
        router.note_state(
            "lightScene", 2, observed_at=1010.0,
            source=Route.CLOUD, confirmed=False)
        self.assertTrue(
            s1.unified.retire_superseded_mode_expectation(router))
        mode_obs = router.state["lightMode"]
        self.assertEqual(mode_obs.value, "scene")
        self.assertFalse(mode_obs.expectation)
        # Inferred from field evidence: never device-confirmed.
        self.assertFalse(mode_obs.confirmed)
        self.assertEqual(mode_obs.observed_at, 1010.0)
        domain_obs = router.state["colorDomain"]
        self.assertFalse(domain_obs.expectation)
        self.assertFalse(domain_obs.confirmed)
        # Idempotent: nothing left to retire, nothing promoted.
        self.assertFalse(
            s1.unified.retire_superseded_mode_expectation(router))
        self.assertFalse(router.state["lightMode"].confirmed)
        projection = self._projection(hass, identity)
        self.assertEqual(projection["light_mode"], "scene")
        self.assertFalse(
            projection["provenance"]["lightMode"]["confirmed"])


if __name__ == "__main__":
    unittest.main()
