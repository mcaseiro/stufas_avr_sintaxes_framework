# SPDX-License-Identifier: Apache-2.0
import base64, json, pathlib, sys, tempfile, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import compatibility_check as c

class CompatibilityContractTests(unittest.TestCase):
    def test_bundle(self):
        f=c.load(); self.assertEqual(len(f['scenarios']),43); self.assertEqual(sum(len(x['expected']) for x in f['scenarios']),58)
        self.assertEqual(len({x['name'] for x in f['scenarios']}),43)
        self.assertEqual(len({x['name'] for x in f['responses']}),100)
    def test_mutation_pin(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/'compatibility.json'; p.write_bytes((c.ROOT/'protocol/4bcp/compatibility.json').read_bytes()+b' ')
            with self.assertRaises(ValueError): c.load(p)
    def test_corpus(self):
        _,v=c.contract.load(); f=c.load(); a=c.corpus(v)
        self.assertEqual(len(a),12648); self.assertEqual(len(a),f['corpus']['count']); self.assertEqual(a,c.corpus(v))
        self.assertIn(b'',a); self.assertTrue(any(len(b)>220 for b in a))
    def test_expected_response_coverage(self):
        f=c.load(); good=[x for x in f['responses'] if x['valid']]; self.assertEqual(len(good),66)
        lines={base64.b64decode(x['line_b64']).decode() for x in good}
        for scenario in f['scenarios']:
            for event in scenario['expected']:
                self.assertIn(event['response'],lines)
                parsed=json.loads(event['response']); self.assertEqual(parsed['ok'],event['decoder'].startswith('0 '))
                if not parsed['ok']: self.assertEqual(parsed['error'],int(event['decoder'].split()[0]))
    def test_display_no_fake_module(self):
        f=c.load(); r=next(x for x in f['responses'] if x['valid'] and json.loads(base64.b64decode(x['line_b64']))['ok'])
        d=json.loads(c.display_row(r)); self.assertFalse(d['durable']); self.assertNotIn('module_id',d); self.assertEqual(d['sensors'][0]['id'],'0xFFFF1001'); self.assertEqual(d['sensors'][1]['temperature_centi_c'],-1050)
    def test_scenario_boundary_and_timeout(self):
        f=c.load(); self.assertEqual(c.frame_rows(f['scenarios'],'decoder').count('RESET\n'),43)
        s=next(s for s in f['scenarios'] if s['name']=='timeout_on_next_byte'); self.assertEqual([e['step'] for e in s['expected']],[1,1]); self.assertEqual(s['expected'][0]['decoder'],'7 0 0')
