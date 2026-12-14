"""Queue batch (82657bd): remaining evidenced gaps re-check.

Implemented: R1 routed H6057 light_switch (regression in
test_s1_adapter_contract), device-music negative-ACK error
presentation, BK major provenance (Category.type_data_roadmap
="2" supplied in the 82657bd evidence), and the exact
SubModeAbsMusic selector/sensitivity serializer ported
frames-only.  Everything else candidate-shaped was re-searched
in the full investigation/91650c5/f175b9e evidence packets and
remains blocked on the single artifacts pinned here; no
catalogue/sibling protocol, cloud substitution or phone-audio
path is claimed.  Hardware-unproven throughout.
"""

from __future__ import annotations

import ast
import importlib
import pathlib
import unittest

try:
    from tests import test_effect_clear_production_path as eff  # noqa: F401
except ImportError:  # pragma: no cover
    import test_effect_clear_production_path as eff  # type: ignore[no-redef]  # noqa: F401

apk = importlib.import_module("gcp064.apk_traced_controllers")
blocked = importlib.import_module("gcp064.blocked_routes")
dm = importlib.import_module("gcp064.device_music_protocol")
native = importlib.import_module("gcp064.native_light_settings")

ROOT = pathlib.Path(__file__).resolve().parents[1]


class MusicSelectorFramesOnlyTests(unittest.TestCase):
    def test_exact_selector_frame_and_parse(self):
        # 33 05 16 <code LE16> <sensitivity 99 default>, XOR tail.
        frame = dm.build_music_selector_frame(51)
        self.assertEqual(
            frame.hex(), "330516330063" + "00" * 13 + "70")
        self.assertEqual(len(frame), 20)
        checksum = 0
        for byte in frame:
            checksum ^= byte
        self.assertEqual(checksum, 0)
        # Negative signed music codes keep their LE16 bit pattern.
        self.assertEqual(
            dm.build_music_selector_frame(-114, 0)[3:6],
            bytes((0x8E, 0xFF, 0)))
        self.assertEqual(
            dm.parse_music_selector_valid_bytes(bytes((51, 0, 99))),
            (51, 99))
        self.assertIsNone(
            dm.parse_music_selector_valid_bytes(bytes((51, 0))))
        self.assertIsNone(
            dm.parse_music_selector_valid_bytes(bytes((51, 0, 99, 0))))
        for bad in ((51, 256), (51, -1), (51, True), (0x10000, 99)):
            with self.assertRaises(ValueError):
                dm.build_music_selector_frame(*bad)

    def test_selector_not_runtime_wired_or_gate_admitted(self):
        # Frames-only: no profile declares a selector, and the
        # coordinator upload path does not send one.
        modes_src = (
            ROOT / "custom_components/govee_connect"
            / "coordinator_modes.py").read_text()
        self.assertNotIn("build_music_selector_frame", modes_src)
        select_src = (
            ROOT / "custom_components/govee_connect"
            / "select.py").read_text()
        self.assertNotIn("build_music_selector_frame", select_src)


class MusicAckErrorPresentationTests(unittest.TestCase):
    def test_negative_ack_runtime_error_wrapped(self):
        tree = ast.parse((
            ROOT / "custom_components/govee_connect"
            / "select.py").read_text())
        wrapped = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and (
                    node.name == "GoveeDeviceMusicEffectSelect"):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.ExceptHandler) and sub.type:
                        wrapped.append(ast.unparse(sub.type))
        self.assertTrue(
            any("RuntimeError" in text for text in wrapped), wrapped)


class BkConstantTests(unittest.TestCase):
    def test_bk_major_supplied_not_inferred(self):
        self.assertEqual(apk.OTA_BK_MAJOR, "2")
        self.assertEqual(apk.parse_ota_type("2.01.01"), "BK_01")
        self.assertTrue(apk.is_bk_ota_v1("2.01.01"))
        src = (
            ROOT / "custom_components/govee_connect"
            / "apk_traced_controllers.py").read_text()
        self.assertIn("type_data_roadmap", src)
        self.assertNotIn("That one value is an inference", src)


class QueueRegistry82657bdTests(unittest.TestCase):
    def test_r2a80_scenes_music_status_blocked_precisely(self):
        items = {q.item: q for q in apk.QUEUE_REGISTRY}
        item = items["R2A80/R2A81 scenes/music/status"]
        self.assertEqual(item.status, "blocked")
        self.assertIn("{0,1,2,3}", item.detail)
        self.assertIn("negatively evidenced", item.detail)
        self.assertIn("ScenesM", item.single_artifact)
        music = items["device-resident music upload"]
        self.assertIn("SubModeAbsMusic", music.detail)
        self.assertIn("caller trace binding", music.single_artifact)
        diy = items["richer DIY upload envelopes"]
        self.assertIn("selection itself is", diy.single_artifact)
        self.assertIn("369 catalogue", " ".join(items))

    def test_sources_checked_recorded(self):
        joined = " ".join(blocked.SOURCES_CHECKED_QUEUE_82657BD)
        for needle in ("investigation evidence ZIP",
                       "91650c5", "f175b9e", "H3010-13",
                       "KmpH6840Protocol", "no newer APK"):
            self.assertIn(needle, joined)
        self.assertIn("R2A80", blocked.QUEUE_82657BD_SCOPE)
        self.assertIn("H6057", blocked.QUEUE_82657BD_SCOPE)

    def test_native_settings_still_blocked_with_refined_evidence(self):
        records = {r.setting: r for r in native.BLOCKED_NATIVE_SETTINGS}
        self.assertEqual(len(records), 15)
        self.assertIn("write caller absent", records["sleep"].controller)
        self.assertIn("write caller absent", records["wake_up"].controller)
        self.assertIn("ControllerOnOffMemory callers",
                      records["on_off_memory"].controller)
        for record in records.values():
            self.assertTrue(record.single_artifact)


if __name__ == "__main__":
    unittest.main()
