"""White-temperature validation regression tests (v0.7.4 review F1/F2).

F1: ``require_profile_packet`` compared every whole-bulb companion
RGB against the H600A 100 K table, so H613E's own APK curve
companion (``h613e_protocol.kelvin_companion_rgb``, legacy Bk) was
rejected at every grid Kelvin.  F2: ``parse_static_write`` applied
the unconditional ``(kelvin - 2700) % 100`` grid rule to whole-bulb
grammars, so the advertised arbitrary-Kelvin profiles (H613E curve
companion; H601C zero companion off the table grid, APK
``Bytes.A``: companion only on a table hit) were rejected at
5001 K downstream of a successful builder.

These tests exercise the production path, not builders alone:
real ``GoveeBLELight`` entity -> local router dispatch -> real
``GoveeBLECoordinator.send_command`` / ``_async_write_packet``
(packet gate, outbound transform) -> recording GATT transport.
Home Assistant / bleak / cryptography surfaces the coordinator
imports are stubbed additively (the offline suite has none of
them); no production code is stubbed.  ``coordinator*.py`` modules
without ``from __future__ import annotations`` are loaded with
lazy annotations injected, matching HA's Python 3.14 semantics on
this suite's Python 3.12.  No hardware claim.

Run: python3 -m unittest tests.test_white_temp_validation_v074 -v
"""

from __future__ import annotations

import asyncio
import functools
import importlib
import math
import sys
import types
import unittest
from types import SimpleNamespace

try:
    from tests import test_effect_clear_production_path as eff
except ImportError:  # discover -s tests (top-level modules)
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]

s1 = eff.s1
run = eff.run
const = eff.real_const
light_commands = eff.light_commands
adapter = eff.generated
h613e = importlib.import_module("gcp064.h613e_protocol")


def _ensure(modname: str, **attrs: object) -> types.ModuleType:
    module = sys.modules.get(modname)
    if module is None:
        module = types.ModuleType(modname)
        sys.modules[modname] = module
    for key, value in attrs.items():
        if not hasattr(module, key):
            setattr(module, key, value)
    return module


def _load_coordinator_module():
    """Import the real coordinator under the gcp064 package.

    Only missing third-party/HA names are stubbed, additively, so
    other test modules sharing this process are unaffected.
    """
    if "gcp064.coordinator" in sys.modules:
        module = sys.modules["gcp064.coordinator"]
        # Another test module may have loaded the coordinator
        # against a different HA stub; ensure the attributes real
        # HA's DataUpdateCoordinator provides exist either way.
        for attr, value in (("config_entry", None),
                            ("_shutdown_requested", False)):
            if not hasattr(module.GoveeBLECoordinator, attr):
                setattr(module.GoveeBLECoordinator, attr, value)
        return module
    _ensure("bleak", BleakClient=object)
    _ensure("bleak.backends")
    _ensure("bleak.backends.device", BLEDevice=object)
    _ensure(
        "bleak_retry_connector",
        establish_connection=lambda *a, **k: None,
        BleakClientWithServiceCache=object,
        clear_cache=lambda *a, **k: None,
        close_stale_connections_by_address=lambda *a, **k: None,
    )
    _ensure("cryptography")
    _ensure(
        "cryptography.exceptions",
        InvalidTag=type("InvalidTag", (Exception,), {}),
    )
    _ensure("cryptography.hazmat")
    _ensure("cryptography.hazmat.decrepit")
    _ensure("cryptography.hazmat.decrepit.ciphers")
    _ensure("cryptography.hazmat.decrepit.ciphers.algorithms", ARC4=object)
    _ensure("cryptography.hazmat.primitives")
    _ensure(
        "cryptography.hazmat.primitives.ciphers",
        Cipher=object,
        algorithms=SimpleNamespace(),
        modes=SimpleNamespace(),
    )
    _ensure("cryptography.hazmat.primitives.ciphers.aead", AESGCM=object)
    bluetooth = _ensure(
        "homeassistant.components.bluetooth",
        BluetoothServiceInfoBleak=object,
        BluetoothChange=object,
        BluetoothServiceInfo=object,
    )
    sys.modules["homeassistant.components"].bluetooth = bluetooth
    _ensure("homeassistant.const", EVENT_HOMEASSISTANT_STOP="stop")
    _ensure("homeassistant.core", Event=object, ServiceCall=object,
            SupportsResponse=object)
    _ensure("homeassistant.config_entries", ConfigEntryDisabler=object)
    _ensure(
        "homeassistant.helpers.storage",
        Store=type("Store", (), {"__class_getitem__": classmethod(lambda cls, i: cls)}),
        STORAGE_DIR=".storage",
        get_internal_store_manager=lambda *a, **k: None,
    )
    _ensure(
        "homeassistant.exceptions",
        UnsupportedStorageVersionError=type(
            "UnsupportedStorageVersionError", (Exception,), {}),
        ConfigEntryNotReady=type("ConfigEntryNotReady", (Exception,), {}),
    )
    _ensure(
        "homeassistant.util.file",
        WriteError=type("WriteError", (Exception,), {}),
    )
    _ensure(
        "homeassistant.util.json",
        SerializationError=type("SerializationError", (Exception,), {}),
    )
    # Real HA DataUpdateCoordinator carries config_entry (None
    # until setup assigns it); the S1 stub does not.
    _duc = sys.modules["homeassistant.helpers.update_coordinator"].DataUpdateCoordinator
    if not hasattr(_duc, "config_entry"):
        _duc.config_entry = None
    if not hasattr(_duc, "_shutdown_requested"):
        _duc._shutdown_requested = False
    for name in ("coordinator_base", "coordinator_recovery", "coordinator"):
        full = f"gcp064.{name}"
        if full in sys.modules:
            continue
        path = eff.PKG / f"{name}.py"
        lines = path.read_text().splitlines(True)
        # Lazy annotations, as on HA's Python 3.14.
        source = lines[0] + "from __future__ import annotations\n" + "".join(lines[1:])
        module = types.ModuleType(full)
        module.__package__ = "gcp064"
        module.__file__ = str(path)
        sys.modules[full] = module
        exec(compile(source, str(path), "exec"), module.__dict__)
    module = sys.modules["gcp064.coordinator"]
    for attr, value in (("config_entry", None),
                        ("_shutdown_requested", False)):
        if not hasattr(module.GoveeBLECoordinator, attr):
            setattr(module.GoveeBLECoordinator, attr, value)
    return module


class RecordingClient:
    """Final GATT transport boundary."""

    is_connected = True

    def __init__(self) -> None:
        self.sent: list[tuple[str, bytes, bool]] = []

    async def write_gatt_char(self, uuid, payload, response=False):
        self.sent.append((uuid, bytes(payload), response))

    async def disconnect(self) -> None:
        self.is_connected = False

    @property
    def frames(self) -> list[bytes]:
        return [payload for _uuid, payload, _resp in self.sent]


def apk_curve_companion(kelvin: int) -> tuple[int, int, int]:
    """Independent restatement of the APK legacy Bk curve.

    Mirrors h613e_protocol's documented formula (round-half-even
    via round(), clamped channels) without calling production
    code, so a drift in either is caught.
    """
    temp = max(1000, min(40000, kelvin)) / 100.0
    red = 255 if temp <= 66 else round(329.698727446 * ((temp - 60) ** -0.1332047592))
    green = (
        round(99.4708025861 * math.log(temp) - 161.1195681661)
        if temp <= 66
        else round(288.1221695283 * ((temp - 60) ** -0.0755148492))
    )
    blue = (
        255
        if temp >= 66
        else 0
        if temp <= 19
        else round(138.5177312231 * math.log(temp - 10) - 305.0447927307)
    )
    return tuple(max(0, min(255, v)) for v in (red, green, blue))  # type: ignore[return-value]


def expected_h613e_frame(kelvin: int) -> bytes:
    body = (
        bytes([0x33, 0x05, 0x0D, 0xFF, 0xFF, 0xFF])
        + kelvin.to_bytes(2, "big")
        + bytes(apk_curve_companion(kelvin))
        + bytes(8)
    )
    return body + bytes([functools.reduce(int.__xor__, body, 0)])


class RoutedWhiteTempFixture(eff.ProductionClearFixture):
    """Real entity + local router + real coordinator + recording GATT."""

    def setUp(self):
        super().setUp()
        self.hass.bus = SimpleNamespace(
            async_listen_once=lambda *a, **k: (lambda: None))
        self.hass.is_stopping = False
        self.coord_mod = _load_coordinator_module()
        # Force the real local-only router (as the v0.7.4 review
        # probe did): without a merged cloud device the entity
        # would otherwise take its direct-local fallback and the
        # router would not be exercised at all.
        original_dispatch = s1.light_mod.async_dispatch_local

        async def routed(hass, identity, command, local):
            router = s1.routing.UnifiedDeviceRouter(
                "white-temp-review",
                preference=s1.routing.ConnectionPreference.LOCAL_ONLY)
            await router.async_execute(command, [local])
            return True

        s1.light_mod.async_dispatch_local = routed
        self.addCleanup(
            setattr, s1.light_mod, "async_dispatch_local", original_dispatch)

    def make_device(self, model="H613E", pact=(10, 1)):
        coord = self.coord_mod.GoveeBLECoordinator(
            self.hass, s1.BLE_MAC, model, configuration_url=None)
        coord.pact_type, coord.pact_code = pact
        coord._resolve_device_profile()
        client = RecordingClient()
        coord._client = client
        coord._notification_token = object()
        coord._advertised_plaintext = True
        coord.is_on = True

        async def connected():
            return client

        coord._ensure_connected = connected
        coord.async_set_updated_data({})
        entity = s1.light_mod.GoveeBLELight(coord)
        entity.hass = self.hass
        entity.async_write_ha_state = lambda: None
        self.ble_light = entity
        self.ble_coord = coord
        return entity, coord, client


class H613ERoutedWhiteTempTests(RoutedWhiteTempFixture):
    def test_grid_and_offgrid_white_reach_gatt_pact_10_1(self):
        entity, coord, client = self.make_device()
        # Pact 10/1 selects the percent brightness branch; the
        # profile must still be the arbitrary-Kelvin curve profile.
        self.assertIsNone(coord.profile.brightness_wire_range)
        self.assertTrue(coord.profile.legacy_0d_arbitrary_kelvin)
        for kelvin in (5000, 5001):
            with self.subTest(kelvin=kelvin):
                before = len(client.sent)
                run(entity.async_turn_on(color_temp_kelvin=kelvin))
                self.assertEqual(client.frames[before:],
                                 [expected_h613e_frame(kelvin)])
                self.assertEqual(coord.color_temp_kelvin, kelvin)
                # write-with-response is the H613E profile policy.
                self.assertTrue(client.sent[-1][2])

    def test_white_then_rgb_then_white(self):
        entity, coord, client = self.make_device()
        run(entity.async_turn_on(color_temp_kelvin=5000))
        run(entity.async_turn_on(rgb_color=(255, 0, 0)))
        # Proven RGB packet, unchanged by the white-temp fix.
        self.assertEqual(
            client.frames[-1].hex(),
            "33050dff000000000000000000000000000000c4")
        self.assertEqual(coord.rgb_color, (255, 0, 0))
        run(entity.async_turn_on(color_temp_kelvin=5001))
        self.assertEqual(client.frames[-1], expected_h613e_frame(5001))
        self.assertEqual(coord.color_temp_kelvin, 5001)

    def test_scene_then_white(self):
        entity, coord, client = self.make_device()
        # Sunrise selector (code 0) through the real coordinator
        # gate/transform/GATT path, then entity white.
        scene = bytes([0x33, 5, 4, 0, 0]) + bytes(14)
        scene += bytes([functools.reduce(int.__xor__, scene, 0)])
        run(coord.send_command(scene))
        self.assertEqual(client.frames[-1], scene)
        run(entity.async_turn_on(color_temp_kelvin=5000))
        self.assertEqual(client.frames[-1], expected_h613e_frame(5000))
        self.assertEqual(coord.color_temp_kelvin, 5000)

    def test_boundary_and_non_grid_values(self):
        entity, coord, client = self.make_device()
        for kelvin in (2000, 2001, 2700, 6499, 6500, 8999, 9000):
            with self.subTest(kelvin=kelvin):
                run(entity.async_turn_on(color_temp_kelvin=kelvin))
                self.assertEqual(client.frames[-1],
                                 expected_h613e_frame(kelvin))
                self.assertEqual(coord.color_temp_kelvin, kelvin)

    def test_all_pact_transform_branches_keep_curve_companion(self):
        # Percent (10/1, 10/2), sentinel register (65535/255) and
        # ordinary register branches share the companion policy;
        # the CT frame itself is identical on every branch.
        for pact in ((10, 1), (10, 2), (65535, 255), (1, 1)):
            with self.subTest(pact=pact):
                entity, coord, client = self.make_device(pact=pact)
                run(entity.async_turn_on(color_temp_kelvin=5001))
                self.assertEqual(client.frames[-1],
                                 expected_h613e_frame(5001))


class H601CRoutedWhiteTempTests(RoutedWhiteTempFixture):
    def test_offgrid_zero_companion_and_grid_table_companion(self):
        entity, coord, client = self.make_device("H601C", pact=(10, 1))
        self.assertTrue(coord.profile.arbitrary_kelvin_zero_companion)
        run(entity.async_turn_on(color_temp_kelvin=5001))
        frame = client.frames[-1]
        self.assertEqual(frame[:6], bytes([0x33, 0x05, 0x0D, 0xFF, 0xFF, 0xFF]))
        self.assertEqual(int.from_bytes(frame[6:8], "big"), 5001)
        # APK Bytes.A: no table hit -> companion stays zero.
        self.assertEqual(frame[8:11], b"\x00\x00\x00")
        self.assertEqual(coord.color_temp_kelvin, 5001)
        run(entity.async_turn_on(color_temp_kelvin=5000))
        frame = client.frames[-1]
        self.assertEqual(frame[8:11], bytes(adapter.table_kelvin_rgb(5000)))
        run(entity.async_turn_on(rgb_color=(0, 255, 0)))
        self.assertEqual(coord.rgb_color, (0, 255, 0))


class AdvertisedTemperatureSweepTests(unittest.TestCase):
    """40 advertised temperature profiles x 6 temperatures.

    Mirrors the review sweep (device_profile(sku, 10, 1), builder
    -> production validator) and extends it through the static
    parser and the profile outbound transform: zero downstream
    failures for builder-accepted values.
    """

    TEMPERATURES = (2700, 3000, 4000, 5000, 5001, 6500)

    def test_sweep_zero_downstream_failures(self):
        profiles = [
            sku for sku in sorted(const.MODEL_PROFILES)
            if const.device_profile(sku, 10, 1).supports_color_temperature
        ]
        self.assertEqual(len(profiles), 40)
        failures = []
        cases = 0
        for sku in profiles:
            profile = const.device_profile(sku, 10, 1)
            for kelvin in self.TEMPERATURES:
                cases += 1
                try:
                    packet = light_commands.build_color_temp(
                        kelvin, sku, profile=profile)
                except Exception as err:  # builder rejection: not downstream
                    failures.append((sku, kelvin, "builder", err))
                    continue
                try:
                    adapter.require_profile_packet(packet, profile)
                    parsed = light_commands.parse_static_write(
                        packet, sku, profile=profile)
                    self.assertIsNotNone(parsed)
                    self.assertIsNotNone(parsed.kelvin)
                    if profile.outbound_transform is not None:
                        wire = profile.outbound_transform(packet)
                        self.assertEqual(len(wire), len(packet))
                except Exception as err:
                    failures.append((sku, kelvin, "downstream", err))
        self.assertEqual(cases, 240)
        self.assertEqual(failures, [])


class NegativeValidationTests(unittest.TestCase):
    """Malformed / out-of-policy frames must still be rejected."""

    def _frame(self, kelvin, companion, direct=(255, 255, 255)):
        body = (
            bytes([0x33, 0x05, 0x0D]) + bytes(direct)
            + kelvin.to_bytes(2, "big") + bytes(companion) + bytes(8)
        )
        return body + bytes([functools.reduce(int.__xor__, body, 0)])

    def test_h613e_wrong_companion_rejected(self):
        profile = const.device_profile("H613E", 10, 1)
        # Table companion is wrong for H613E; zero companion too.
        for companion in (adapter.table_kelvin_rgb(5000), (0, 0, 0),
                          apk_curve_companion(4000)):
            with self.subTest(companion=companion):
                with self.assertRaises(ValueError):
                    adapter.require_profile_packet(
                        self._frame(5000, companion), profile)

    def test_h601c_wrong_companion_rejected(self):
        profile = const.device_profile("H601C", 10, 1)
        # Curve companion off-grid and zero companion on-grid are
        # both outside the Bytes.A table-or-zero policy.
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(
                self._frame(5001, apk_curve_companion(5001)), profile)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(
                self._frame(5000, (0, 0, 0)), profile)

    def test_table_profile_offgrid_and_wrong_companion_rejected(self):
        for sku in ("H600A", "H6093"):
            profile = const.device_profile(sku, 10, 1)
            with self.subTest(sku=sku):
                with self.assertRaises(ValueError):
                    adapter.require_profile_packet(
                        self._frame(5001, (0, 0, 0)), profile)
                with self.assertRaises(ValueError):
                    adapter.require_profile_packet(
                        self._frame(5000, apk_curve_companion(5000)), profile)
                # The genuine table frame still passes.
                adapter.require_profile_packet(
                    self._frame(5000, adapter.table_kelvin_rgb(5000)), profile)

    def test_out_of_range_kelvin_rejected_by_gate(self):
        cases = (
            ("H613E", 1999, apk_curve_companion(1999)),
            ("H613E", 9001, apk_curve_companion(9001)),
            ("H601C", 2600, adapter.table_kelvin_rgb(2600)),
            ("H601C", 6600, adapter.table_kelvin_rgb(6600)),
            ("H600A", 2600, adapter.table_kelvin_rgb(2600)),
            ("H600A", 6600, adapter.table_kelvin_rgb(6600)),
        )
        for sku, kelvin, companion in cases:
            with self.subTest(sku=sku, kelvin=kelvin):
                with self.assertRaises(ValueError):
                    adapter.require_profile_packet(
                        self._frame(kelvin, companion),
                        const.device_profile(sku, 10, 1))

    def test_malformed_frames_rejected(self):
        profile = const.device_profile("H613E", 10, 1)
        good = expected_h613e_frame(5000)
        bad_xor = good[:-1] + bytes([good[-1] ^ 0xFF])
        non_white_direct = self._frame(
            5000, apk_curve_companion(5000), direct=(255, 0, 0))
        for frame in (bad_xor, non_white_direct, good[:19], b"", b"\x33\x05\x0d"):
            with self.subTest(frame=frame.hex()):
                with self.assertRaises(Exception):
                    adapter.require_profile_packet(frame, profile)

    def test_kelvin_frame_rejected_for_non_ct_sibling(self):
        # H613A shares the H600A grammar but advertises no colour
        # temperature; a white frame must not slip through.
        profile = const.device_profile("H613A", 10, 1)
        self.assertFalse(profile.supports_color_temperature)
        with self.assertRaises(ValueError):
            adapter.require_profile_packet(expected_h613e_frame(5000), profile)

    def test_companion_helper_matches_wire_policy(self):
        h601c = const.get_profile("H601C")
        self.assertEqual(
            light_commands.kelvin_companion_rgb(5001, h601c), (0, 0, 0))
        self.assertEqual(
            light_commands.kelvin_companion_rgb(5000, h601c),
            adapter.table_kelvin_rgb(5000))
        h613e_profile = const.get_profile("H613E")
        self.assertEqual(
            light_commands.kelvin_companion_rgb(5001, h613e_profile),
            apk_curve_companion(5001))


if __name__ == "__main__":
    unittest.main()
