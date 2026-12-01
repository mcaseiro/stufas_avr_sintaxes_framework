# SPDX-License-Identifier: Apache-2.0
import pathlib,struct,tempfile,unittest
from test_avr_review_evidence import record
from watermark_evidence import layout
from b1_review import replay

def elf_fixture():
    names=b'\0.text\0.shstrtab\0.bss\0';data=b'ABCDEFGH'
    off=52+len(names)+len(data)
    header=struct.pack('<16sHHIIIIIHHHHHH',b'\x7fELF\x01\x01\x01',2,83,1,0,0,off,0,52,0,0,40,4,2)
    rows=[(0,)*10,(1,1,6,0,52+len(names),8,0,0,1,0),(7,3,0,0,52,len(names),0,0,1,0),(17,8,3,0x800200,0,262,0,0,1,0)]
    return header+names+data+b''.join(struct.pack('<10I',*r) for r in rows)

class WatermarkLayout(unittest.TestCase):
    def setUp(self):
        self.elf=elf_fixture();self.hex=record(0,0,b'ABCDEFGH')+record(0,1)
        self.symbols='00800306 B __heap_start\n00000002 00000002 T stufas_wm_paint\n00000004 00000002 T stufas_wm_scan\n'
    def test_layout(self):
        self.assertEqual(layout(self.elf,self.hex,self.symbols)['static_end_data_address'],0x306)
    def test_reject_symbol(self):
        for bad in (self.symbols.replace('00800306','00800307'),self.symbols.replace('00000004','00000002'),self.symbols.replace('stufas_wm_scan','other')):
            with self.assertRaises(ValueError):layout(self.elf,self.hex,bad)
    def test_reject_hex(self):
        with self.assertRaises(ValueError):layout(self.elf,record(0,0,b'abcdefgh')+record(0,1),self.symbols)
    def test_reject_relocatable(self):
        b=bytearray(self.elf);b[16:18]=b'\x01\x00'
        with self.assertRaises(ValueError):layout(b,self.hex,self.symbols)
    def test_b1_wrong_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'wrong.zip';p.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'exact reviewed B1'):replay(p)
