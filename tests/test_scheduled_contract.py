# SPDX-License-Identifier: Apache-2.0
import pathlib,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import scheduled_check as s
class ScheduledContract(unittest.TestCase):
    def test_bounds(self):
        c=s.load(); self.assertEqual((c['request_capacity'],c['rx_bytes_per_loop'],c['tx_bytes_per_loop']),(220,1,1))
        self.assertEqual(c['interbyte_timeout_ms'],500)
    def test_authority(self):
        c=s.load(); self.assertFalse(c['physical_control_authority']); self.assertFalse(c['durable']); self.assertFalse(c['runtime_watermark_measured']); self.assertIsNone(c['module_id'])
    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'tampered.json';p.write_text('{}')
            with self.assertRaises(ValueError):s.load(p)
