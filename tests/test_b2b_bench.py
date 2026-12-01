# SPDX-License-Identifier: Apache-2.0
import json,pathlib,sys,tempfile,unittest,contextlib,io
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import b2b_bench as b
import b2b_review as review
import protocol_check as protocol
import compatibility_check as compat
class Bench(unittest.TestCase):
    def test_initial_oracle(self):
        f=compat.load();raw=f['scenarios'][0]['expected'][0]['response'].encode()
        self.assertEqual(b.expected([(False,0)]*3),raw)
    def test_maximum_packet(self):
        p=b.max_set(True,600000);self.assertEqual(len(p),83)
        source=(b.ROOT/'firmware/include/stufas/watermark_workload.hpp').read_text()
        import re
        array=source.split('maximal[] WM_FLASH = {')[1].split('};')[0]
        self.assertEqual(p,bytes(int(v,0) for v in re.findall(r'0x[0-9a-f]+|\b\d+\b',array)))
    def test_bad_archive_before_device_access(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'wrong.zip';p.write_bytes(b'bad')
            with self.assertRaises(ValueError):review.verified_images(p,p)
    def test_absolute_read_bound(self):
        class Serial:
            def read(self,n):return b'A'
        self.assertEqual(b.read_line(Serial(),4,1),b'AAAA')
    def test_suite_simulated(self):
        off=b.expected([(False,0)]*3);on=b.expected([(True,3000),(False,0),(False,0)]);expired=b.expected([(False,3000),(False,0),(False,0)])
        rows=[off,off,on,b.error(2),on,expired,b.error(7),b.error(1),expired,b.expected([(True,600000)]*3),off]+[off]*21
        class Serial:
            def __init__(self):self.buf=bytearray(b''.join(rows));self.tx=[]
            def write(self,v):self.tx.append(v);return len(v)
            def flush(self):pass
            def read(self,n):v=self.buf[:n];del self.buf[:n];return bytes(v)
        s=Serial();actual=[]
        with contextlib.redirect_stdout(io.StringIO()):b.serial_suite(s,lambda label,raw:actual.append(raw),lambda seconds:None)
        self.assertEqual(actual,rows);self.assertFalse(s.buf);self.assertEqual(len(actual),32)
