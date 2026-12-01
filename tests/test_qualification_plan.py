# SPDX-License-Identifier: Apache-2.0
import pathlib,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import qualification_check as q
class QualificationPlan(unittest.TestCase):
    def test_authority(self):
        c=q.load();self.assertIsNone(c['hardware_results']);self.assertFalse(c['physical_control_authority']);self.assertFalse(c['qualified_global_bound']);self.assertFalse(c['durable'])
    def test_geometry(self):
        r=q.observation(b'STUFAS-WM1 1E96 1E20 0080 0020 1\n');self.assertEqual(r['changed_suffix_bytes'],118);self.assertEqual(r['deepest_changed_distance_from_sram_top'],189)
    def test_inconclusive_and_threshold(self):
        for raw in (b'STUFAS-WM1 1E95 1E20 0080 0020 1\n',b'STUFAS-WM1 1E96 1E96 0080 0020 1\n',b'STUFAS-WM1 1E96 0100 0080 0020 1\n',b'STUFAS-WM1 1E96 1E20 0080 0020 0\n'):
            with self.assertRaises(ValueError):q.observation(raw)
    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'bad';p.write_text('{}')
            with self.assertRaises(ValueError):q.load(p)
