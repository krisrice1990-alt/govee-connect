"""F4: settings traffic must not revive stale H5196/H5199 temps."""
import importlib.util, pathlib, struct, sys, types, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "govee_connect"
pkg = types.ModuleType("gcf4"); pkg.__path__ = [str(PKG)]; sys.modules.setdefault("gcf4", pkg)
spec = importlib.util.spec_from_file_location("gcf4.h5199_ble_protocol", PKG / "h5199_ble_protocol.py")
proto = importlib.util.module_from_spec(spec); sys.modules[spec.name] = proto; spec.loader.exec_module(proto)

def heart(inner=7500):
    body = bytearray(17); body[2] = 0b11; body[4] = 55
    body[5:7] = struct.pack(">h", inner); body[7:9] = struct.pack(">h", 21000)
    body[9] = 90; body[10:12] = struct.pack(">h", -1000); body[12:14] = b"\xff\xf6"
    return proto.build_frame(0xAA, 0x03, bytes(body))

class FreshnessTests(unittest.TestCase):
    def test_settings_do_not_refresh_temperature_age(self):
        st = proto.H5199State("H5199")
        self.assertTrue(st.ingest_frame(heart(), now=1000.0))
        self.assertTrue(st.probe_fresh(1, now=1000.0))
        # AA02 temp-unit reply long after heartbeat (review probe)
        unit = proto.build_frame(0xAA, 0x02, bytes([1]) + bytes(16))
        self.assertTrue(st.ingest_frame(unit, now=1200.0))
        self.assertTrue(st.settings_fresh(now=1200.0))
        self.assertFalse(st.probe_fresh(1, now=1200.0))
        self.assertEqual(st.expire_stale_probes(now=1200.0), (1, 2))
        self.assertEqual(st.probes, {})
    def test_version_and_pair_do_not_refresh(self):
        st = proto.H5199State("H5199"); st.ingest_frame(heart(), now=0.0)
        st.ingest_frame(proto.build_frame(0xAA, 0x04, b"1.0" + bytes(14)), now=500.0)
        pair = proto.build_frame(0xEE, 0x41, bytes([1, 1, 0, 5]) + bytes(13))
        st.ingest_frame(pair, now=500.0)
        self.assertFalse(st.probe_fresh(1, now=500.0))
        self.assertTrue(st.settings_fresh(now=500.0))
    def test_partial_heartbeat_and_invalidate(self):
        st = proto.H5199State("H5199"); st.ingest_frame(heart(), now=0.0)
        st.probe_heartbeat_at[2] = -1000.0  # probe2 heartbeat lost
        self.assertTrue(st.probe_fresh(1, now=10.0))
        self.assertFalse(st.probe_fresh(2, now=10.0))
        self.assertEqual(st.expire_stale_probes(now=10.0), (2,))
        st.invalidate_temperatures()
        self.assertFalse(st.probe_fresh(1, now=10.0)); self.assertEqual(st.probes, {})
    def test_new_heartbeat_revives(self):
        st = proto.H5199State("H5199"); st.ingest_frame(heart(), now=0.0)
        st.expire_stale_probes(now=1000.0)
        st.ingest_frame(heart(8000), now=1000.0)
        self.assertTrue(st.probe_fresh(1, now=1000.0))
        self.assertEqual(st.probes[1].inner_c, 80.0)
if __name__ == "__main__": unittest.main()
