"""Final batch B: AWS IoT meat-probe route, Matter H601F, H5081.

* H5192/H5194: guarded opt-in pull/write route over an injected
  op.command sender (meat_probe_transport), fake-transport tested.
  No endpoint/topic/credential is invented -- the exact missing
  AWS IoT artifacts are pinned, and no production caller exists.
* H601F: Matter delegation/labelling decision (matter_delegation)
  + cloud-entity attribute; no Matter transport, no local entry.
* H5081: final local-evidence check -- still AWS/Developer-API
  only, explicitly not Matter, capability-gated cloud switch.
"""

from __future__ import annotations

import asyncio
import base64
import importlib
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"

_pkg = types.ModuleType("gcfinalb")
_pkg.__path__ = [str(PKG)]
sys.modules.setdefault("gcfinalb", _pkg)
meat = importlib.import_module("gcfinalb.meat_probe_protocol")
transport = importlib.import_module("gcfinalb.meat_probe_transport")
matter = importlib.import_module("gcfinalb.matter_delegation")
routes = importlib.import_module("gcfinalb.blocked_routes")
cloud_api = importlib.import_module("gcfinalb.cloud_api")


def run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()
        asyncio.set_event_loop(None)


class FakeTransport:
    def __init__(self):
        self.payloads = []

    async def send(self, payload):
        self.payloads.append(payload)


class MeatProbeRouteTests(unittest.TestCase):
    def test_default_off_refuses_before_any_frame(self):
        fake = FakeTransport()
        route = transport.GuardedMeatProbeRoute("H5192", fake.send)
        self.assertFalse(route.opted_in)
        with self.assertRaises(transport.MeatProbeRefusedError):
            run(route.async_poll())
        with self.assertRaises(transport.MeatProbeRefusedError):
            run(route.async_set_limits(1, meat.ProbeLimits(core_max=88)))
        self.assertEqual(fake.payloads, [])

    def test_unevidenced_skus_refused(self):
        fake = FakeTransport()
        for sku in ("H5196", "H5199", "H5610"):
            with self.assertRaises(ValueError):
                transport.GuardedMeatProbeRoute(
                    sku, fake.send, opted_in=True
                )

    def test_poll_sends_exact_frames_as_op_command(self):
        fake = FakeTransport()
        route = transport.GuardedMeatProbeRoute(
            "H5192", fake.send, opted_in=True
        )
        result = run(route.async_poll())
        self.assertEqual(result.frames_sent, 4)  # 2 probes x2 reads
        sent = [
            base64.b64decode(p["op"]["command"][0])
            for p in fake.payloads
        ]
        self.assertEqual(sent, list(meat.pull_poll_frames("H5192")))
        # Evidenced shape only: no invented addressing/topic keys.
        for payload in fake.payloads:
            self.assertEqual(set(payload), {"op"})
            self.assertEqual(set(payload["op"]), {"command"})
            self.assertEqual(len(payload["op"]["command"]), 1)

    def test_poll_h5194_eight_frames(self):
        fake = FakeTransport()
        route = transport.GuardedMeatProbeRoute(
            "H5194", fake.send, opted_in=True
        )
        self.assertEqual(run(route.async_poll()).frames_sent, 8)

    def test_ingest_payload_and_blocks_updates_state(self):
        fake = FakeTransport()
        route = transport.GuardedMeatProbeRoute(
            "H5194", fake.send, opted_in=True
        )
        raw = bytearray(80)
        raw[0], raw[1] = 0x64, 0x0F
        for base in (10, 26, 42, 58):
            for i in range(6):
                raw[base + 2 * i: base + 2 * i + 2] = b"\xff\xff"
        raw[42:44] = (2400).to_bytes(2, "big", signed=True)
        # Split across two blocks: concat is the evidenced join.
        blocks = [
            base64.b64encode(bytes(raw[:40])).decode(),
            base64.b64encode(bytes(raw[40:])).decode(),
        ]
        self.assertTrue(
            route.ingest_payload({"op": {"command": blocks},
                                  "uninterpreted": "ignored"})
        )
        self.assertEqual(route.state.readings[3].core_c, 24.0)
        # Malformed shapes ignored, never guessed.
        for bad in (None, {}, {"op": {}}, {"op": {"command": []}},
                    {"op": {"command": "x"}},
                    {"op": {"command": ["!!not-b64!!"]}},
                    {"command": blocks}):
            self.assertFalse(route.ingest_payload(bad), bad)

    def test_set_limits_write_then_readback_not_optimistic(self):
        fake = FakeTransport()
        route = transport.GuardedMeatProbeRoute(
            "H5192", fake.send, opted_in=True
        )
        limits = meat.ProbeLimits(88, 33, 70, -10)
        run(route.async_set_limits(1, limits))
        sent = [
            base64.b64decode(p["op"]["command"][0])
            for p in fake.payloads
        ]
        self.assertEqual(sent[0], meat.build_limits_write_frame(1, limits))
        self.assertEqual(sent[1], meat.build_limits_read_frame(1))
        self.assertNotIn(1, route.state.limits)  # until reply ingested
        self.assertTrue(route.ingest_payload(
            transport.build_op_command_payload(sent[0])))
        self.assertEqual(route.state.limits[1], limits)
        with self.assertRaises(transport.MeatProbeRefusedError):
            run(route.async_set_limits(3, limits))  # no probe 3 on H5192

    def test_missing_artifacts_exact_and_no_invented_transport(self):
        text = " ".join(transport.MISSING_AWS_IOT_ARTIFACTS)
        for needle in ("endpoint", "topic", "login", "op.command",
                       "scope decision"):
            self.assertIn(needle, text)
        src = (PKG / "meat_probe_transport.py").read_text()
        for invented in ("amazonaws", "8883", "paho", "aiohttp",
                         "socket", "ssl."):
            self.assertNotIn(invented, src.lower(), invented)
        # No production caller wires a real transport yet.
        for path in PKG.glob("*.py"):
            if path.name in ("meat_probe_transport.py",
                             "blocked_routes.py"):
                continue
            self.assertNotIn(
                "GuardedMeatProbeRoute", path.read_text(), path.name
            )
        record = routes.BLOCKED_ROUTE_RECORDS["H5192"]
        self.assertFalse(record.completed)
        self.assertIn("meat_probe_transport", record.missing_caller)
        self.assertIn("AWS IoT account transport", record.next_unblocker)


class MatterDelegationTests(unittest.TestCase):
    def test_h601f_setup_and_existing(self):
        setup = matter.matter_delegation_decision("H601F")
        self.assertEqual(setup.route, "matter_setup_plus_cloud")
        self.assertTrue(setup.matter_only_local)
        self.assertFalse(setup.create_local_entry)
        self.assertIn("Matter integration", setup.guidance)
        self.assertIn("cloud", setup.guidance)
        existing = matter.matter_delegation_decision(
            "h601f", matter_same_device=True)
        self.assertEqual(existing.route, "matter_existing_plus_cloud")
        self.assertFalse(existing.create_local_entry)
        self.assertIn("Matter", matter.matter_local_route_note("H601F"))

    def test_h5081_explicitly_not_matter(self):
        decision = matter.matter_delegation_decision("H5081")
        self.assertEqual(decision.route, "cloud_only_no_matter")
        self.assertFalse(decision.matter_only_local)
        self.assertIn("Do not try to pair it via Matter",
                      decision.guidance)
        self.assertIsNone(matter.matter_local_route_note("H5081"))
        self.assertIn("H5081", matter.NOT_MATTER_MODELS)

    def test_no_family_inference(self):
        for sku in ("H601C", "H6022", "H5085", ""):
            decision = matter.matter_delegation_decision(sku)
            self.assertEqual(decision.route, "not_matter_only", sku)
            self.assertIsNone(matter.matter_local_route_note(sku))

    def test_wired_labelling_only(self):
        entities = (PKG / "cloud_entities.py").read_text()
        self.assertIn("matter_local_route_note", entities)
        self.assertIn("govee_matter_local_route", entities)
        record = routes.BLOCKED_ROUTE_RECORDS["H601F"]
        self.assertFalse(record.completed)
        self.assertIn("matter_delegation.py", record.evidenced)
        self.assertIn("Matter transport", record.missing_session)
        # Cloud zones unchanged: main 6, ring 0-5.
        self.assertEqual(
            cloud_api.SEGMENTED_ZONE_MODELS["H601F"],
            (("mainLightToggle", "Main Light", (6,)),
             ("backgroundLightToggle", "Background Light",
              (0, 1, 2, 3, 4, 5))),
        )


class H5081FinalCheckTests(unittest.TestCase):
    def test_still_cloud_only_no_local_claim(self):
        self.assertEqual(
            cloud_api.cloud_only_route_note("H5081"),
            "cloud-only (AWS/Developer API); no local LAN/BLE route",
        )
        record = routes.BLOCKED_ROUTE_RECORDS["H5081"]
        self.assertFalse(record.completed)
        self.assertIn("AWS-only", record.evidenced)
        self.assertIn("final batch B re-checked", record.evidenced)
        const_text = (PKG / "const.py").read_text()
        self.assertNotIn('"H5081"', const_text.split("PLUG_MODELS")[1]
                         .split("\n")[0])


if __name__ == "__main__":
    unittest.main()
