# SPDX-License-Identifier: Apache-2.0
import pathlib
import struct
import sys
import tempfile
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
from avr_review_evidence import elf_sections, hex_image, replay


def record(addr, kind, payload=b''):
    row = bytes([len(payload)]) + addr.to_bytes(2, 'big') + bytes([kind]) + payload
    return b':' + (row + bytes([-sum(row) % 256])).hex().encode() + b'\n'


def elf_fixture():
    names = b'\0.text\0.shstrtab\0.bss\0'
    data = b'AB'
    off = 52 + len(names) + len(data)
    header = struct.pack('<16sHHIIIIIHHHHHH', b'\x7fELF\x01\x01\x01', 2, 83, 1, 0, 0, off, 0, 52, 0, 0, 40, 4, 2)
    rows = [(0,)*10, (1,1,6,0,52+len(names),2,0,0,1,0), (7,3,0,0,52,len(names),0,0,1,0), (17,8,3,0x800200,0,262,0,0,1,0)]
    return header + names + data + b''.join(struct.pack('<10I', *r) for r in rows)


class EvidenceReviewTests(unittest.TestCase):
    def test_hex_image(self):
        self.assertEqual(hex_image(record(0,0,b'AB')+record(2,0,b'C')+record(0,1)), b'ABC')
    def test_hex_rejects_checksum(self):
        with self.assertRaises(ValueError): hex_image(b':010000004100\n'+record(0,1))
    def test_hex_rejects_gaps_overlap(self):
        for offset in (0, 2):
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                hex_image(record(0,0,b'A')+record(offset,0,b'B')+record(0,1))
    def test_hex_rejects_no_eof_or_trailing_or_other_kind(self):
        for data in (record(0,0,b'A'), record(0,0,b'A')+record(0,1)+record(0,1), record(0,4,b'\0\0')+record(0,1)):
            with self.subTest(data=data), self.assertRaises(ValueError): hex_image(data)
    def test_elf_nobits_and_text(self):
        sec = elf_sections(elf_fixture())
        self.assertEqual(sec['.text'], (2,0,b'AB'))
        self.assertEqual(sec['.bss'], (262,0x800200,None))
    def test_elf_rejects_truncation_and_machine(self):
        data = bytearray(elf_fixture())
        data[18:20] = b'\x3e\0'
        for bad in (b'', elf_fixture()[:-1], data):
            with self.subTest(data=bad), self.assertRaises(ValueError): elf_sections(bad)
    def test_rejects_non_reviewed_archive(self):
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td)/'wrong.zip'
            p.write_bytes(b'not the reviewed archive')
            with self.assertRaisesRegex(ValueError, 'exact reviewed'): replay(pathlib.Path(td),p)
