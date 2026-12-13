"""N1 (f175b9e review): queued H5901 close identity hole.

``async_h5901_valve`` selected the guard/identity before queueing
for the gateway lock and revalidated only for open; a queued
opted-in close retargeted whatever leaf occupied the sno at
execution (independent probe: leaf-A queued, leaf-B substituted
at SNO 7, one close frame emitted to leaf-B).

Fix: both directions carry the exact gateway/SNO/leaf identity
and revalidate it under the lock at execution, with a write-time
backstop in the guard send callback.  Replacement (same or
different type) and removal-while-queued refuse with state
unknown and no frame; a same-identity offline close (leaf
already unenumerated at issue, or enumerated but offline/aged)
is preserved, as are default-refuse, the bounded queue, and
minutes wire semantics (F1).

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


def leaf(identifier="leaf-A", device_type=5, sno=7):
    return types.SimpleNamespace(
        sno=sno, device_type=device_type, identifier=identifier)


class _FakeCoordinator:
    """Production async_h5901_valve on a fake-callback instance."""

    def __init__(self):
        coord = gw_coord.GoveeGatewayCoordinator.__new__(
            gw_coord.GoveeGatewayCoordinator)
        coord.address = "AA:BB:CC:DD:EE:02"
        coord.model = "H5044"
        coord._lock = asyncio.Lock()
        coord._sub_devices = [leaf()]
        coord._h5901 = {}
        coord._h5901_status_at = {}
        coord._h5901_guards = {}
        coord._h5901_authorized = None
        coord._unreadable = set()
        coord._uninterpreted = {}
        coord._leaks = {}
        coord._trackers = {}
        coord._leaf_identities = {}
        coord.data = None
        self.coord = coord
        self.frames = []
        self.valve_open = False
        self.on_connect = None  # optional sync hook in connect

        async def _ensure_connected():
            if self.on_connect is not None:
                self.on_connect()

        async def _write_guarded(frame, *, sno):
            self.frames.append(frame)
            if frame[4] == 1:
                self.valve_open = True
            elif frame[4] == 0:
                self.valve_open = False

        async def _request(frame, *, command):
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

    async def queued(self, coro, mutate):
        """Queue coro behind the gateway lock, mutate, release."""
        await self.coord._lock.acquire()
        task = asyncio.ensure_future(coro)
        # Let the task select its identity and block on the lock.
        for _ in range(10):
            await asyncio.sleep(0)
        mutate()
        self.coord._lock.release()
        return task


class QueuedCloseIdentityTests(unittest.IsolatedAsyncioTestCase):
    def assert_unknown(self, fake):
        self.assertNotIn(7, fake.coord._h5901)
        self.assertNotIn(7, fake.coord._h5901_status_at)
        self.assertIn(7, fake.coord._unreadable)
        self.assertIsNone(fake.coord.h5901_status(7))
        self.assertIsNone(fake.coord._h5901_authorized)
        self.assertFalse(fake.coord._lock.locked())

    async def test_queued_close_same_type_replacement_refuses(self):
        # The exact N1 probe: leaf-A queued, leaf-B at SNO 7.
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        fake.valve_open = True
        task = await fake.queued(
            fake.coord.async_h5901_valve(7, on=False, opted_in=True),
            lambda: setattr(
                fake.coord, "_sub_devices", [leaf("leaf-B")]))
        with self.assertRaises(gw_coord.GatewaySessionError):
            await task
        self.assertEqual(fake.frames, [])  # replacement not closed
        self.assert_unknown(fake)
        # No guard was created for the replacement identity.
        self.assertEqual(len(fake.coord._h5901_guards), 1)

    async def test_queued_close_different_type_replacement_refuses(self):
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        task = await fake.queued(
            fake.coord.async_h5901_valve(7, on=False, opted_in=True),
            lambda: setattr(
                fake.coord, "_sub_devices",
                [leaf("leaf-A", device_type=3)]))
        with self.assertRaises(gw_coord.GatewaySessionError):
            await task
        self.assertEqual(fake.frames, [])
        self.assert_unknown(fake)

    async def test_queued_close_removed_leaf_refuses(self):
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        task = await fake.queued(
            fake.coord.async_h5901_valve(7, on=False, opted_in=True),
            lambda: setattr(fake.coord, "_sub_devices", []))
        with self.assertRaises(gw_coord.GatewaySessionError):
            await task
        self.assertEqual(fake.frames, [])
        self.assert_unknown(fake)

    async def test_queued_open_replacement_refuses_unknown(self):
        fake = _FakeCoordinator()
        fake.seed_status()
        task = await fake.queued(
            fake.coord.async_h5901_valve(
                7, on=True, duration_seconds=60, opted_in=True),
            lambda: setattr(
                fake.coord, "_sub_devices", [leaf("leaf-B")]))
        with self.assertRaises(gw_coord.GatewaySessionError):
            await task
        self.assertEqual(fake.frames, [])
        self.assert_unknown(fake)

    async def test_queued_offline_close_replacement_refuses(self):
        # Leaf already unenumerated at issue (offline close), then
        # a replacement appears at the slot while queued: the
        # carried expected identity must refuse, not retarget.
        fake = _FakeCoordinator()
        fake.seed_status()
        await fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True)
        self.assertEqual(len(fake.open_frames()), 1)
        fake.coord._sub_devices = []
        fake.coord._h5901.clear()
        fake.coord._h5901_status_at.clear()
        task = await fake.queued(
            fake.coord.async_h5901_valve(7, on=False, opted_in=True),
            lambda: setattr(
                fake.coord, "_sub_devices", [leaf("leaf-B")]))
        with self.assertRaises(gw_coord.GatewaySessionError):
            await task
        self.assertEqual(fake.close_frames(), [])
        self.assert_unknown(fake)

    async def test_offline_close_slot_occupied_by_other_type_refuses(self):
        # Positive conflict already present at issue: known guard
        # must not close a slot now held by a different leaf.
        fake = _FakeCoordinator()
        fake.seed_status()
        await fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=60, opted_in=True)
        fake.coord._sub_devices = [leaf("leaf-B", device_type=3)]
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(
                7, on=False, opted_in=True)
        self.assertEqual(fake.close_frames(), [])

    async def test_aged_queue_same_identity_close_still_closes(self):
        # Queued while telemetry ages past freshness and goes
        # offline: same exact identity, close is still attempted.
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        fake.valve_open = True

        def age_out():
            fake.seed_status(
                online=False, valve=True,
                age=valve_mod.STATUS_FRESHNESS_SECONDS + 1000)

        task = await fake.queued(
            fake.coord.async_h5901_valve(7, on=False, opted_in=True),
            age_out)
        result = await task
        self.assertEqual(result.action, "close")
        self.assertEqual(len(fake.close_frames()), 1)

    async def test_aged_queue_timeout_refuses_no_frame(self):
        # Queue wait exceeds the bound (with a replacement during
        # the wait): expiry refuses before any frame.
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        original = gw_coord.H5901_VALVE_QUEUE_TIMEOUT_SECONDS
        gw_coord.H5901_VALVE_QUEUE_TIMEOUT_SECONDS = 0.05
        self.addCleanup(
            setattr, gw_coord, "H5901_VALVE_QUEUE_TIMEOUT_SECONDS",
            original)
        await fake.coord._lock.acquire()
        try:
            task = asyncio.ensure_future(
                fake.coord.async_h5901_valve(
                    7, on=False, opted_in=True))
            await asyncio.sleep(0.01)
            fake.coord._sub_devices = [leaf("leaf-B")]
            with self.assertRaises(gw_coord.GatewaySessionError):
                await task
        finally:
            fake.coord._lock.release()
        self.assertEqual(fake.frames, [])

    async def test_cancellation_while_queued_close_sends_nothing(self):
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        fake.valve_open = True
        await fake.coord._lock.acquire()
        task = asyncio.ensure_future(
            fake.coord.async_h5901_valve(7, on=False, opted_in=True))
        for _ in range(10):
            await asyncio.sleep(0)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        fake.coord._lock.release()
        self.assertEqual(fake.frames, [])
        self.assertIsNone(fake.coord._h5901_authorized)
        # Guard/lock remain usable: a fresh same-identity close
        # still works after the cancelled queued attempt.
        result = await fake.coord.async_h5901_valve(
            7, on=False, opted_in=True)
        self.assertEqual(result.action, "close")
        self.assertEqual(len(fake.close_frames()), 1)

    async def test_same_identity_offline_close_preserved(self):
        # Enumerated same leaf, offline + aged telemetry: close.
        fake = _FakeCoordinator()
        fake.seed_status(online=False, age=100000, valve=True)
        fake.valve_open = True
        result = await fake.coord.async_h5901_valve(
            7, on=False, opted_in=True)
        self.assertEqual(result.action, "close")
        self.assertEqual(len(fake.close_frames()), 1)

        # Leaf unenumerated before issue, known identity, no
        # telemetry: offline close still attempted (F2 preserved),
        # and the open that preceded it used minutes on the wire.
        fake = _FakeCoordinator()
        fake.seed_status()
        opened = await fake.coord.async_h5901_valve(
            7, on=True, duration_seconds=1800, opted_in=True)
        self.assertEqual(opened.duration_minutes, 30)
        self.assertEqual(fake.open_frames()[0][5], 30)  # raw minutes
        fake.coord._sub_devices = []
        fake.coord._h5901.clear()
        fake.coord._h5901_status_at.clear()
        result = await fake.coord.async_h5901_valve(
            7, on=False, opted_in=True)
        self.assertEqual(result.action, "close")
        self.assertEqual(len(fake.close_frames()), 1)

    async def test_replacement_during_connect_never_written(self):
        # Write-time backstop: identity valid under the lock, then
        # the slot is substituted during connect; the guard send
        # callback (and its shielded retry) refuse before any
        # frame reaches the transport.
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        fake.on_connect = lambda: setattr(
            fake.coord, "_sub_devices", [leaf("leaf-B")])
        with self.assertRaises(
                (gw_coord.GatewaySessionError,
                 valve_mod.H5901ValveError)):
            await fake.coord.async_h5901_valve(
                7, on=False, opted_in=True)
        self.assertEqual(fake.frames, [])
        self.assert_unknown(fake)

    async def test_removal_during_connect_never_written(self):
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        fake.on_connect = lambda: setattr(
            fake.coord, "_sub_devices", [])
        with self.assertRaises(
                (gw_coord.GatewaySessionError,
                 valve_mod.H5901ValveError)):
            await fake.coord.async_h5901_valve(
                7, on=False, opted_in=True)
        self.assertEqual(fake.frames, [])
        self.assert_unknown(fake)

    async def test_default_refuse_unchanged(self):
        fake = _FakeCoordinator()
        fake.seed_status(valve=True)
        with self.assertRaises(gw_coord.GatewaySessionError):
            await fake.coord.async_h5901_valve(7, on=False)
        self.assertEqual(fake.frames, [])
        self.assertEqual(fake.coord._h5901_guards, {})


if __name__ == "__main__":
    unittest.main()
