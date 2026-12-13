"""F1/F2 (0c7d74a review): H5901 valve minutes + guard lifetime.

F1: the wire duration is device minutes (APK hours*60+minutes),
not seconds.  Golden: 60 s facing -> raw 1, 1800 s -> raw 30;
non-whole minutes refused, never rounded; deadline and reported
remaining time use the same minute semantics.

F2: the gateway coordinator keeps a persistent guard per exact
gateway/SNO/leaf identity, freshness comes from the monotonic
time of the real status acquisition (cached status is never
re-stamped), revalidation happens under a bounded-queue lock,
uncertain/read failures invalidate cached status, and an
opted-in close for a known identity is attempted despite
offline/missing telemetry.

Fake callbacks only; no real valve, gateway, or HA is touched.
"""

from __future__ import annotations

import asyncio
import importlib
import pathlib
import sys
import time
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
PKG_NAME = "gch5901f"


def _module(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


class _BleakError(Exception):
    pass


class _DataUpdateCoordinator:
    def __class_getitem__(cls, item):
        return cls

    def __init__(self, hass, logger, *, name=None, update_interval=None):
        self.hass = hass
        self.data = None

    def async_set_updated_data(self, data):
        self.data = data

    async def async_shutdown(self):
        pass


def _install_stubs():
    stubs = {
        "homeassistant": _module("homeassistant"),
        "homeassistant.core": _module(
            "homeassistant.core", HomeAssistant=object),
        "homeassistant.helpers": _module("homeassistant.helpers"),
        "homeassistant.helpers.device_registry": _module(
            "homeassistant.helpers.device_registry",
            DeviceInfo=lambda **k: k),
        "homeassistant.helpers.update_coordinator": _module(
            "homeassistant.helpers.update_coordinator",
            DataUpdateCoordinator=_DataUpdateCoordinator,
            UpdateFailed=type("UpdateFailed", (Exception,), {})),
        "bleak": _module(
            "bleak", BleakClient=type("BleakClient", (), {}),
            BleakError=_BleakError),
    }
    for name, module in stubs.items():
        sys.modules.setdefault(name, module)
    package = _module(PKG_NAME)
    package.__path__ = [str(PKG)]
    sys.modules.setdefault(PKG_NAME, package)
    sys.modules.setdefault(
        f"{PKG_NAME}.ble_connection",
        _module(f"{PKG_NAME}.ble_connection",
                async_establish_ble_connection=None))
    sys.modules.setdefault(
        f"{PKG_NAME}.const",
        _module(f"{PKG_NAME}.const", DOMAIN="govee_connect"))


_install_stubs()
apk = importlib.import_module(f"{PKG_NAME}.apk_trace_protocol")
gw = importlib.import_module(f"{PKG_NAME}.gateway_protocol")
valve_mod = importlib.import_module(f"{PKG_NAME}.h5901_valve")
gw_coord = importlib.import_module(f"{PKG_NAME}.gateway_coordinator")


def h5901_valid(sno=7, *, online=True, valve=False, remaining=0):
    valid = bytearray(17)
    valid[0] = sno
    valid[1] = 5
    valid[2] = 0 if online else 1
    valid[3] = 80
    valid[13:15] = remaining.to_bytes(2, "little")
    valid[15] = 1 if valve else 0
    return bytes(valid)


def status_reply(**kwargs):
    return apk.build_frame(0xAA, 0x04, h5901_valid(**kwargs))


class MinutesGoldenTests(unittest.IsolatedAsyncioTestCase):
    def _valve(self, sent, *, clock=None, gateway_sno=None, remaining=0):
        async def send(frame):
            sent.append(frame)

        async def read_status(frame):
            if gateway_sno is not None:
                return status_reply(valve=True, remaining=remaining)
            return apk.build_frame(0xAA, 1, bytes([0]))

        kwargs = {"opted_in": True, "gateway_sno": gateway_sno}
        if clock is not None:
            kwargs["clock"] = clock
        valve = valve_mod.GuardedH5901Valve(send, read_status, **kwargs)
        valve.record_status_contact()
        return valve

    async def test_60_seconds_is_raw_1_minute(self):
        sent = []
        result = await self._valve(sent).async_open(60)
        self.assertEqual(sent[0][:5], bytes([0x33, 1, 1, 1, 0]))
        self.assertEqual(
            (result.duration_seconds, result.duration_minutes), (60, 1))

    async def test_1800_seconds_is_raw_30_minutes(self):
        sent = []
        result = await self._valve(sent).async_open(1800)
        self.assertEqual(sent[0][:5], bytes([0x33, 1, 1, 30, 0]))
        self.assertEqual(
            (result.duration_seconds, result.duration_minutes),
            (1800, 30))

    async def test_limits_in_both_units(self):
        self.assertEqual(valve_mod.MAX_OPEN_MINUTES, 30)
        self.assertEqual(valve_mod.MAX_OPEN_SECONDS, 1800)
        self.assertEqual(valve_mod.MIN_OPEN_MINUTES, 1)
        self.assertEqual(valve_mod.MIN_OPEN_SECONDS, 60)
        self.assertEqual(valve_mod.h5901_duration_minutes(60), 1)
        self.assertEqual(valve_mod.h5901_duration_minutes(1800), 30)
        for bad in (0, 30, 59, 61, 90, 1860, -60, True, 60.0, "60"):
            with self.assertRaises(
                    valve_mod.H5901ValveRefusedError, msg=repr(bad)):
                valve_mod.h5901_duration_minutes(bad)

    async def test_nonwhole_minutes_refused_no_frame(self):
        sent = []
        valve = self._valve(sent)
        for bad in (30, 90, 1799):
            with self.assertRaises(valve_mod.H5901ValveRefusedError):
                await valve.async_open(bad)
        self.assertEqual(sent, [])

    async def test_deadline_matches_converted_duration(self):
        now = [1000.0]
        sent = []
        valve = self._valve(sent, clock=lambda: now[0])
        await valve.async_open(1800)
        # Guard deadline is 1800 s out -- the same 30 minutes the
        # device was told, not 1800 device-minutes.
        self.assertEqual(valve.open_deadline, 1000.0 + 1800)
        now[0] += 1799
        valve.record_status_contact()
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            await valve.async_open(60)
        now[0] += 1
        valve.record_status_contact()
        await valve.async_open(60)  # deadline elapsed: allowed

    async def test_gateway_frame_and_remaining_minutes(self):
        sent = []
        valve = self._valve(sent, gateway_sno=7, remaining=29)
        result = await valve.async_open(1800)
        self.assertEqual(sent[0][:8], bytes.fromhex("33700701011e0000"))
        self.assertEqual(result.duration_minutes, 30)
        # Readback remaining is device minutes, consistent units.
        self.assertEqual(result.reported_remaining_minutes, 29)

    def test_status_remaining_units_and_descriptor(self):
        status = gw.parse_h5901_gateway_status(
            h5901_valid(valve=True, remaining=90))
        self.assertEqual(status.remaining_minutes, 90)
        self.assertEqual(status.remaining_seconds, 5400)
        descriptors = {d.value_key: d for d in gw.h5901_descriptors(status)}
        remaining = descriptors["remaining_minutes"]
        self.assertEqual(remaining.unit, "min")
        self.assertEqual(remaining.device_class, "duration")
        self.assertEqual(
            gw.h5901_value(status, "remaining_minutes"), 90)


class _FakeCoordinator:
    """Production async_h5901_valve on a fake-callback instance."""

    def __init__(self):
        coord = gw_coord.GoveeGatewayCoordinator.__new__(
            gw_coord.GoveeGatewayCoordinator)
        coord.address = "AA:BB:CC:DD:EE:02"
        coord.model = "H5044"
        coord._lock = asyncio.Lock()
        coord._sub_devices = [types.SimpleNamespace(
            sno=7, device_type=5, identifier="leaf-7")]
        coord._h5901 = {}
        coord._h5901_status_at = {}
        coord._h5901_guards = {}
        coord._unreadable = set()
        coord._uninterpreted = {}
        coord._leaks = {}
        coord._trackers = {}
        coord._leaf_identities = {}
        coord.data = None
        self.coord = coord
        self.frames = []
        self.valve_open = False
        self.read_fails = False
        self.connect_fails = False
        self.read_gate = None  # optional asyncio.Event for reads

        async def _ensure_connected():
            if self.connect_fails:
                raise gw_coord.GatewaySessionError("no connect")

        async def _write_guarded(frame, *, sno):
            self.frames.append(frame)
            if frame[4] == 1:
                self.valve_open = True
            elif frame[4] == 0:
                self.valve_open = False

        async def _request(frame, *, command):
            if self.read_gate is not None:
                await self.read_gate.wait()
            if self.read_fails:
                raise gw_coord.GatewaySessionError("read failed")
            return status_reply(valve=self.valve_open)

        coord._ensure_connected = _ensure_connected
        coord._write_guarded_h5901 = _write_guarded
        coord._request = _request
        coord.async_set_updated_data = lambda data: setattr(
            coord, "data", data)
        coord._snapshot = lambda: types.SimpleNamespace()

    def seed_status(self, *, online=True, age=0.0, valve=False):
        status = gw.parse_h5901_gateway_status(
            h5901_valid(online=online, valve=valve), expected_sno=7)
        self.coord._h5901[7] = status
        self.coord._h5901_status_at[7] = time.monotonic() - age
        self.coord._unreadable.discard(7)

    def open_frames(self):
        return [f for f in self.frames if f[4] == 1]

    def close_frames(self):
        return [f for f in self.frames if f[4] == 0]


class CoordinatorGuardTests(unittest.IsolatedAsyncioTestCase):
    async def test_repeated_open_refused_by_persistent_guard(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        result = await fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(result.duration_minutes, 1)
        self.assertEqual(
            fake.open_frames()[0][:8], bytes.fromhex("3370070101010000"))
        # Fresh refreshed status, same guard: second open refused,
        # no second open frame (the F2 probe sent two).
        fake.seed_status(valve=True)
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            await fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(len(fake.open_frames()), 1)
        # Close, then open is allowed again through the same guard.
        await fake.coord.async_h5901_valve(7, on=False, opted_in=True)
        fake.seed_status()
        await fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=120, opted_in=True)
        self.assertEqual(len(fake.open_frames()), 2)
        self.assertEqual(fake.open_frames()[1][5], 2)  # raw minutes

    async def test_aged_cached_status_refused_not_restamped(self):
        fake = _FakeCoordinator()
        fake.seed_status(age=100000)  # the F2 probe's aged cache
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(fake.frames, [])
        # Just past the freshness bound also refuses.
        fake.seed_status(
            age=valve_mod.STATUS_FRESHNESS_SECONDS + 1)
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(fake.frames, [])

    async def test_missing_timestamp_refused(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        del fake.coord._h5901_status_at[7]  # cached, no acquisition
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(fake.frames, [])

    async def test_offline_close_attempted(self):
        fake = _FakeCoordinator()
        fake.seed_status(online=False, age=100000)
        fake.valve_open = True
        result = await fake.coord.async_h5901_valve(
            7, on=False, opted_in=True)
        self.assertEqual(result.action, "close")
        self.assertEqual(len(fake.close_frames()), 1)

    async def test_missing_telemetry_close_attempted_known_identity(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        await fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True)
        # Telemetry vanishes and leaf unenumerates: known opted-in
        # identity still gets its safe close attempt.
        fake.coord._sub_devices = []
        fake.coord._h5901.clear()
        fake.coord._h5901_status_at.clear()
        result = await fake.coord.async_h5901_valve(
            7, on=False, opted_in=True)
        self.assertEqual(result.action, "close")
        self.assertEqual(len(fake.close_frames()), 1)

    async def test_unknown_identity_close_and_default_refuse(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(7, on=False)  # no opt-in
        fake.coord._sub_devices = []
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(
                7, on=False, opted_in=True)  # never opted in / unknown
        self.assertEqual(fake.frames, [])
        self.assertEqual(fake.coord._h5901_guards, {})

    async def test_read_failure_invalidates_status_and_freshness(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        fake.read_fails = True  # readback + refresh reads fail
        with self.assertRaises(valve_mod.H5901ValveError):
            await fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True)
        # Open attempted, fail-safe close sent, cache invalidated.
        self.assertEqual(len(fake.open_frames()), 1)
        self.assertEqual(len(fake.close_frames()), 1)
        self.assertNotIn(7, fake.coord._h5901)
        self.assertNotIn(7, fake.coord._h5901_status_at)
        self.assertIn(7, fake.coord._unreadable)
        # Next open refuses until a real fresh status arrives.
        fake.read_fails = False
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(len(fake.open_frames()), 1)

    async def test_cancellation_during_open_closes_and_invalidates(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        fake.read_gate = asyncio.Event()  # readback hangs
        task = asyncio.ensure_future(fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True))
        for _ in range(100):
            await asyncio.sleep(0)
            if fake.open_frames():
                break
        self.assertEqual(len(fake.open_frames()), 1)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        # Fail-safe close was attempted despite cancellation, and
        # cached status/freshness were invalidated.
        self.assertEqual(len(fake.close_frames()), 1)
        self.assertNotIn(7, fake.coord._h5901_status_at)
        self.assertFalse(fake.coord._lock.locked())

    async def test_cancellation_while_queued_sends_nothing(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        await fake.coord._lock.acquire()
        task = asyncio.ensure_future(fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True))
        await asyncio.sleep(0.05)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        fake.coord._lock.release()
        self.assertEqual(fake.frames, [])

    async def test_bounded_queue_timeout_sends_nothing(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        original = gw_coord.H5901_VALVE_QUEUE_TIMEOUT_SECONDS
        gw_coord.H5901_VALVE_QUEUE_TIMEOUT_SECONDS = 0.05
        self.addCleanup(
            setattr, gw_coord, "H5901_VALVE_QUEUE_TIMEOUT_SECONDS",
            original)
        await fake.coord._lock.acquire()
        try:
            with self.assertRaises(gw_coord.GatewaySessionError):
                await fake.coord.async_h5901_valve(
                    7, on=False, opted_in=True)
        finally:
            fake.coord._lock.release()
        self.assertEqual(fake.frames, [])

    async def test_concurrent_opens_only_one_frame(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        results = await asyncio.gather(
            fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True),
            fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True),
            return_exceptions=True)
        successes = [r for r in results if not isinstance(r, Exception)]
        failures = [r for r in results if isinstance(r, Exception)]
        self.assertEqual(len(successes), 1)
        self.assertEqual(len(failures), 1)
        self.assertEqual(len(fake.open_frames()), 1)

    async def test_identity_change_gets_new_guard_old_deadline_kept(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        await fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True)
        old_guard = next(iter(fake.coord._h5901_guards.values()))
        self.assertIsNotNone(old_guard.open_deadline)
        # Replacement leaf at same sno: different identity/guard.
        fake.coord._sub_devices = [types.SimpleNamespace(
            sno=7, device_type=5, identifier="leaf-7-replacement")]
        fake.seed_status()
        await fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(len(fake.coord._h5901_guards), 2)
        self.assertIsNotNone(old_guard.open_deadline)

    async def test_connect_failure_invalidates_but_keeps_guard(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        fake.connect_fails = True
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(fake.frames, [])
        self.assertNotIn(7, fake.coord._h5901_status_at)
        self.assertEqual(len(fake.coord._h5901_guards), 1)

    async def test_nonwhole_duration_refused_at_coordinator(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            await fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=90, opted_in=True)
        self.assertEqual(fake.frames, [])


if __name__ == "__main__":
    unittest.main()
