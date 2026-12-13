"""Batch A (b8061b6 review B1): H5901 fail-safe close on every
possibly-sent-open failure path.

Reproduces the uncle review probe -- a non-timeout readback
exception after the open frame escaped without the advertised
fail-safe close -- plus cancellation, uncertain open send,
close failure, malformed reply, readback timeout, and
close-while-open concurrency.  Fake callbacks only; no real
valve is operated, no gateway write is involved, and a sent
close / envelope-valid status reply is never asserted as proof
of valve state.
"""

from __future__ import annotations

import asyncio
import importlib
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"

_pkg = types.ModuleType("gch5901a")
_pkg.__path__ = [str(PKG)]
sys.modules.setdefault("gch5901a", _pkg)
apk = importlib.import_module("gch5901a.apk_trace_protocol")
valve_mod = importlib.import_module("gch5901a.h5901_valve")

# async_open(60) seconds-facing = raw 1 device minute on the wire.
OPEN_60 = apk.build_h5901_valve_frame(True, duration_minutes=1)
CLOSE = apk.build_h5901_valve_frame(False)
READ = apk.build_h5901_read_frame("water_status")
VALID_REPLY = apk.build_frame(0xAA, 1, bytes([0]))


def is_open(frame):
    return frame[:3] == bytes([0x33, 1, 1])


def is_close(frame):
    return frame == CLOSE


class FailSafeTests(unittest.IsolatedAsyncioTestCase):
    def make_valve(self, send, read_status, **kwargs):
        kwargs.setdefault("opted_in", True)
        valve = valve_mod.GuardedH5901Valve(send, read_status, **kwargs)
        valve.record_status_contact()
        return valve

    def patch_timeouts(self, *, readback=None, send=None):
        for name, value in (
            ("READBACK_TIMEOUT_SECONDS", readback),
            ("SEND_TIMEOUT_SECONDS", send),
        ):
            if value is not None:
                original = getattr(valve_mod, name)
                setattr(valve_mod, name, value)
                self.addCleanup(setattr, valve_mod, name, original)

    async def test_uncle_probe_read_exception_sends_fail_safe_close(self):
        sent = []

        async def send(frame):
            sent.append(frame)

        async def read_status(frame):
            sent.append(frame)
            raise OSError("BLE read exploded")

        valve = self.make_valve(send, read_status)
        with self.assertRaises(valve_mod.H5901ValveError) as ctx:
            await valve.async_open(60)
        # Open, status read, then the fail-safe close the old
        # code never sent (probe prefix was just the open frame).
        self.assertEqual(sent, [OPEN_60, READ, CLOSE])
        self.assertIsInstance(ctx.exception.__cause__, OSError)
        self.assertIn("fail-safe close frame was sent", str(ctx.exception))
        self.assertIn("valve state is unknown", str(ctx.exception))
        # Contact invalidated: reopening needs fresh status, but
        # the confirmed-sent close cleared the pending-open guard.
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            await valve.async_open(60)
        self.assertEqual(sent, [OPEN_60, READ, CLOSE])

    async def test_readback_timeout_still_sends_fail_safe_close(self):
        self.patch_timeouts(readback=0.05)
        sent = []

        async def send(frame):
            sent.append(frame)

        async def read_status(frame):
            sent.append(frame)
            await asyncio.sleep(60)

        valve = self.make_valve(send, read_status)
        with self.assertRaises(valve_mod.H5901ValveError) as ctx:
            await valve.async_open(60)
        self.assertEqual(sent, [OPEN_60, READ, CLOSE])
        self.assertIn("fail-safe", str(ctx.exception))
        self.assertIn("unknown", str(ctx.exception))

    async def test_malformed_readback_sends_fail_safe_close(self):
        for reply in (None, "junk", b"\xaa\x01short", 42):
            sent = []

            async def send(frame):
                sent.append(frame)

            async def read_status(frame, reply=reply):
                sent.append(frame)
                return reply

            valve = self.make_valve(send, read_status)
            with self.assertRaises(valve_mod.H5901ValveError):
                await valve.async_open(60)
            self.assertEqual(sent[-1], CLOSE, reply)

    async def test_uncertain_open_send_exception_attempts_close(self):
        sent = []

        async def send(frame):
            sent.append(frame)
            if is_open(frame):
                # Frame may already have reached the transport.
                raise OSError("send failed after handoff")

        async def read_status(frame):  # pragma: no cover - unreached
            sent.append(frame)
            return VALID_REPLY

        valve = self.make_valve(send, read_status)
        with self.assertRaises(valve_mod.H5901ValveError) as ctx:
            await valve.async_open(60)
        self.assertEqual(sent, [OPEN_60, CLOSE])
        self.assertIsInstance(ctx.exception.__cause__, OSError)
        self.assertIn("may have been sent", str(ctx.exception))
        self.assertIn("unknown", str(ctx.exception))

    async def test_uncertain_open_send_timeout_attempts_close(self):
        self.patch_timeouts(send=0.05)
        sent = []

        async def send(frame):
            sent.append(frame)
            if is_open(frame):
                await asyncio.sleep(60)

        async def read_status(frame):  # pragma: no cover - unreached
            return VALID_REPLY

        valve = self.make_valve(send, read_status)
        with self.assertRaises(valve_mod.H5901ValveError) as ctx:
            await valve.async_open(60)
        self.assertEqual(sent, [OPEN_60, CLOSE])
        self.assertIsInstance(ctx.exception.__cause__, TimeoutError)

    async def test_cancellation_during_readback_closes_then_reraises(self):
        sent = []
        reading = asyncio.Event()

        async def send(frame):
            sent.append(frame)
            if is_close(frame):
                # Slow close: shielding must let it finish before
                # CancelledError reaches the caller.
                await asyncio.sleep(0.05)

        async def read_status(frame):
            sent.append(frame)
            reading.set()
            await asyncio.sleep(60)

        valve = self.make_valve(send, read_status)
        task = asyncio.ensure_future(valve.async_open(60))
        await reading.wait()
        task.cancel()
        with self.assertRaises(asyncio.CancelledError) as ctx:
            await task
        self.assertEqual(sent, [OPEN_60, READ, CLOSE])
        notes = getattr(ctx.exception, "__notes__", [])
        self.assertTrue(any("fail-safe close" in n for n in notes), notes)

    async def test_cancellation_during_open_send_attempts_close(self):
        sent = []
        sending = asyncio.Event()

        async def send(frame):
            sent.append(frame)
            if is_open(frame):
                sending.set()
                await asyncio.sleep(60)

        async def read_status(frame):  # pragma: no cover - unreached
            return VALID_REPLY

        valve = self.make_valve(send, read_status)
        task = asyncio.ensure_future(valve.async_open(60))
        await sending.wait()
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertEqual(sent, [OPEN_60, CLOSE])

    async def test_cancellation_during_fail_safe_close_still_closes(self):
        sent = []
        closing = asyncio.Event()
        release_close = asyncio.Event()

        async def send(frame):
            sent.append(frame)
            if is_close(frame):
                closing.set()
                await release_close.wait()

        async def read_status(frame):
            sent.append(frame)
            raise OSError("read exploded")

        valve = self.make_valve(send, read_status)
        task = asyncio.ensure_future(valve.async_open(60))
        await closing.wait()
        task.cancel()  # cancel while the shielded close is in flight
        await asyncio.sleep(0.02)
        self.assertFalse(task.done())  # close not abandoned
        release_close.set()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertEqual(sent, [OPEN_60, READ, CLOSE])

    async def test_close_failure_surfaced_and_guard_retained(self):
        now = [1000.0]
        sent = []
        fail = {"read": True, "close": True}

        async def send(frame):
            sent.append(frame)
            if is_close(frame) and fail["close"]:
                raise RuntimeError("close transport dead")

        async def read_status(frame):
            sent.append(frame)
            if fail["read"]:
                raise OSError("read exploded")
            return VALID_REPLY

        valve = self.make_valve(
            send, read_status, clock=lambda: now[0]
        )
        with self.assertRaises(valve_mod.H5901ValveError) as ctx:
            await valve.async_open(60)
        self.assertEqual(sent, [OPEN_60, READ, CLOSE])
        message = str(ctx.exception)
        self.assertIn("read exploded", message)
        self.assertIn("close transport dead", message)
        self.assertIn("valve state is unknown", message)
        self.assertIn("guard is retained", message)
        # Even with fresh contact, reopening is refused until the
        # bounded duration elapses: state was never assumed closed.
        fail["read"] = fail["close"] = False
        valve.record_status_contact()
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            await valve.async_open(60)
        now[0] += 61
        valve.record_status_contact()
        result = await valve.async_open(60)
        self.assertTrue(result.readback_received)
        self.assertIsNone(result.valve_state)

    async def test_close_while_open_is_not_refused(self):
        # Emergency close waits (bounded) for the in-flight open,
        # whose own fail-safe close runs first, then sends its own.
        self.patch_timeouts(readback=0.2)
        sent = []
        reads = {"count": 0}

        async def send(frame):
            sent.append(frame)

        async def read_status(frame):
            sent.append(frame)
            reads["count"] += 1
            if reads["count"] == 1:
                await asyncio.sleep(60)  # open readback times out
            return VALID_REPLY

        valve = self.make_valve(send, read_status)
        open_task = asyncio.ensure_future(valve.async_open(60))
        await asyncio.sleep(0.02)  # open is in flight, lock held
        close_task = asyncio.ensure_future(valve.async_close())
        with self.assertRaises(valve_mod.H5901ValveError):
            await open_task
        result = await close_task  # not refused for lock contention
        self.assertEqual(result.action, "close")
        self.assertIsNone(result.valve_state)
        # open, read, fail-safe close, explicit close, read
        self.assertEqual(sent, [OPEN_60, READ, CLOSE, CLOSE, READ])

    async def test_close_read_exception_surfaced_state_unknown(self):
        sent = []

        async def send(frame):
            sent.append(frame)

        async def read_status(frame):
            sent.append(frame)
            raise OSError("read exploded")

        valve = self.make_valve(send, read_status)
        with self.assertRaises(valve_mod.H5901ValveError) as ctx:
            await valve.async_close()
        self.assertEqual(sent, [CLOSE, READ])
        self.assertIsInstance(ctx.exception.__cause__, OSError)
        self.assertIn("unknown", str(ctx.exception))

    async def test_close_send_exception_retries_close_once(self):
        sent = []
        attempts = {"count": 0}

        async def send(frame):
            sent.append(frame)
            attempts["count"] += 1
            if attempts["count"] == 1:
                raise OSError("close send uncertain")

        async def read_status(frame):  # pragma: no cover - unreached
            return VALID_REPLY

        valve = self.make_valve(send, read_status)
        with self.assertRaises(valve_mod.H5901ValveError) as ctx:
            await valve.async_close()
        self.assertEqual(sent, [CLOSE, CLOSE])
        self.assertIn("retry close frame was sent", str(ctx.exception))
        self.assertIn("unknown", str(ctx.exception))

    async def test_default_refuse_sends_nothing(self):
        sent = []

        async def send(frame):
            sent.append(frame)

        async def read_status(frame):
            sent.append(frame)
            return VALID_REPLY

        valve = valve_mod.GuardedH5901Valve(send, read_status)
        valve.record_status_contact()
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            await valve.async_open(60)
        with self.assertRaises(valve_mod.H5901ValveRefusedError):
            await valve.async_close()
        self.assertEqual(sent, [])


if __name__ == "__main__":
    unittest.main()
