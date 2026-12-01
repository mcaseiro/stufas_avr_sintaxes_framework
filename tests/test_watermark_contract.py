# SPDX-License-Identifier: Apache-2.0
import pathlib,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import watermark_check as w
class WatermarkContract(unittest.TestCase):
    def test_authority(self):
        c=w.load();self.assertFalse(c['upload_authorized']);self.assertFalse(c['runtime_peak_measured']);self.assertFalse(c['physical_control_authority']);self.assertFalse(c['uart_rx_enabled'])
    def test_report(self):
        r=w.parse_report(b'STUFAS-WM1 1E00 1DA0 0080 0020 1\n',291);self.assertEqual(r['changed_suffix_bytes'],96);self.assertFalse(r['qualified_global_bound'])
        self.assertIsNone(w.parse_report(b'STUFAS-WM1 1E00 1E00 0080 0020 1\n',291)['deepest_changed_distance_from_sram_top'])
    def test_rejections(self):
        for raw in (b'STUFAS-WM1 1E00 1DA0 0080 0020 0\n',b'STUFAS-WM1 1E00 0001 0080 0020 1\n',b'STUFAS-WM1 FFFF 1DA0 0080 0020 1\n',b'STUFAS-WM1 1E00 1DA0 007F 0020 1\n',b'STUFAS-WM1 1E00 1DA0 0080 0001 1\n',b'STUFAS-WM1 1E00 1DA0 0080 0020 1\r\n'):
            with self.assertRaises(ValueError):w.parse_report(raw,291)
    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'bad';p.write_text('{}')
            with self.assertRaises(ValueError):w.load(p)
