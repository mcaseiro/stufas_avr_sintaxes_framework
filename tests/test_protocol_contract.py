# SPDX-License-Identifier: Apache-2.0
import pathlib, sys, tempfile, unittest, shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import protocol_check as p
class ProtocolContractTests(unittest.TestCase):
    def test_pinned_bundle(self):
        r,v=p.load(); self.assertEqual(len(r['entries']),28); self.assertEqual(len(v),33)
    def test_tamper_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            d=pathlib.Path(t)
            for n in ('registry.json','vectors.json'): shutil.copyfile(p.DIR/n,d/n)
            with (d/'registry.json').open('ab') as f: f.write(b' ')
            with self.assertRaises(ValueError): p.load(d)
    def test_positive_and_negative(self):
        _,v=p.load(); self.assertEqual(sum(x['error']==0 for x in v),9); self.assertEqual({x['error'] for x in v},set(range(7)))
    def test_expected_intents(self):
        _,v=p.load(); self.assertTrue(all(x['command'] is None and not x['operations'] for x in v if x['error']))
        self.assertTrue(any(len(x['operations'])==3 for x in v))
