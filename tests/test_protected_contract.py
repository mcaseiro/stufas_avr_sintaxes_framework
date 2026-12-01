# SPDX-License-Identifier: Apache-2.0
import pathlib, sys, tempfile, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import protected_check as pc
class ProtectedContractTests(unittest.TestCase):
    def test_capability(self):
        c,v=pc.load(); self.assertEqual(len(c['sensor_ids']),4); self.assertEqual(len(c['actuator_ids']),3); self.assertEqual(len(v),33)
    def test_no_authority(self):
        c,_=pc.load(); self.assertIsNone(c['module_id']); self.assertIs(c['physical_io'],False); self.assertIs(c['durable'],False); self.assertIs(c['authorized_for_physical_control'],False)
    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'cap.json';p.write_bytes((pc.ROOT/'protocol/4bcp/protected-capabilities.json').read_bytes()+b' ')
            with self.assertRaises(ValueError): pc.load(p)
