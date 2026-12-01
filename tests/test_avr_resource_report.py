# SPDX-License-Identifier: Apache-2.0
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from avr_resource_report import sections, relocatable_sections, stack_rows, compare

class ResourceEvidenceTests(unittest.TestCase):
    def test_linked_sections(self):
        self.assertEqual(sections('.data 0 8389120\n.text 3582 0\n.bss 262 8389120\n.debug_info 3004 0\n')['.bss'],262)
    def test_missing_sections(self):
        with self.assertRaises(ValueError): sections('.text 1 0\n.bss 0 0')
    def test_duplicate_sections(self):
        with self.assertRaises(ValueError): sections('.text 1 0\n.text 2 0\n.data 0 0\n.bss 0 0')
    def test_release_sections(self):
        self.assertEqual(relocatable_sections('.text 0 0\n.text.decode 952 0\n.debug_info 5 0'),{'.text':0,'.text.decode':952})
        with self.assertRaises(ValueError): relocatable_sections('.text 0 0')
    def test_stack(self):
        rows=stack_rows('src/protocol.cpp:28:7:stufas::Error stufas::decode()\t78\tstatic\nsrc/mega_mock.cpp:35:1:cpp)\t3\tstatic\n')
        self.assertEqual(rows[0]['bytes'],78)
        self.assertEqual(rows[1]['classification'],'static')
    def test_bad_stack(self):
        for value in ('','nonsense','x\t-1\tstatic','x\t3\tunknown'):
            with self.subTest(value=value),self.assertRaises(ValueError): stack_rows(value)
    def test_repeat(self):
        first=dict(hex_sha256='a',flash_bytes=1,static_sram_bytes=0,sections={},stack_frames={},release_sections={},release_stack_frames=[])
        self.assertTrue(compare(first,copy.deepcopy(first)))
        for k in first:
            second=copy.deepcopy(first);second[k]='different'
            with self.subTest(k=k),self.assertRaises(ValueError): compare(first,second)

    def test_capture_with_simulated_tool_outputs(self):
        # Fixture exercises collection logic, not actual AVR tool execution.
        import tempfile
        from unittest.mock import patch
        from avr_resource_report import capture
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); run=root/'run'; run.mkdir()
            (root/'firmware/src').mkdir(parents=True); (root/'firmware/include').mkdir(); (root/'scripts').mkdir()
            for name in ('firmware/Makefile','firmware/src/mock.cpp','firmware/include/mock.hpp','scripts/avr_memory_gate.py','scripts/avr_release_symbols.py','scripts/avr_resource_report.py'):
                (root/name).write_text('fixture\n')
            def fake(args,cwd,output):
                if args[0]=='make' and 'mock' in args:
                    out=Path(next(v[4:] for v in args if v.startswith('OUT=')))
                    (out/'mock').mkdir(); (out/'release').mkdir()
                    for f in ('firmware.elf','firmware.hex','firmware.map'):(out/'mock'/f).write_text(f)
                    for f in ('mega_mock.su','mock.su','protocol.su'):(out/'mock'/f).write_text('fixture:1:1:decode()\t78\tstatic\n')
                    (out/'release/protocol.o').write_text('object'); (out/'release/protocol.su').write_text('fixture:1:1:decode()\t78\tstatic\n')
                text='fixture\n'
                if args[0]=='avr-size':text='.text 3582 0\n.data 0 8389120\n.bss 262 8389120\n'
                output.write_text(text); return 0.0
            with patch('avr_resource_report.shutil.which',return_value='/fixture'),patch('avr_resource_report.invoke',side_effect=fake),patch('avr_resource_report.subprocess.check_output',side_effect=['abc\n',b'']):
                report=capture(root,run)
            self.assertTrue(report['repeat_build_match']); self.assertFalse(report['h01_reference_match']); self.assertFalse(report['hardware_executed']); self.assertFalse(report['stack_peak_measured']); self.assertEqual(report['builds'][0]['static_sram_bytes'],262)
            self.assertIn('build-1/mock/firmware.hex',report['artifact_sha256']); self.assertTrue((run/'report.json').is_file())
