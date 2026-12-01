# SPDX-License-Identifier: Apache-2.0
import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import avr_port
import avr_serial_bench as bench


class HostTools(unittest.TestCase):
    def test_hex_only_identifiers(self):
        raw = {'module_id':0xFFFF3001,'sensors':[{'id':0xFFFF1001,'temperature_centi_c':-1050}],
               'actuators':[{'id':0xFFFF2001,'on':True,'duration_ms':300}], 'command_id':0xFFFF0021,
               'error':7,'other':0xFFFF0001,'durable':False}
        h=bench.human_debug(raw)
        self.assertEqual(h['module_id'],'0xFFFF3001')
        self.assertEqual(h['sensors'][0]['id'],'0xFFFF1001')
        self.assertEqual(h['actuators'][0]['id'],'0xFFFF2001')
        self.assertEqual(h['command_id'],'0xFFFF0021')
        self.assertEqual(h['sensors'][0]['temperature_centi_c'],-1050)
        self.assertEqual(h['actuators'][0]['duration_ms'],300)
        self.assertIs(h['actuators'][0]['on'],True)
        self.assertEqual(h['error'],7)
        self.assertEqual(h['other'],0xFFFF0001)
        self.assertEqual(raw['sensors'][0]['id'],0xFFFF1001)
        self.assertEqual(bench.get_data().hex(),'82ceffff0001ceffff0021ceffff0013c3')

    def test_interactive_requires_selection_even_single(self):
        with patch.object(avr_port,'discover',return_value=[('/dev/serial/by-id/example','/dev/ttyUSB2')]), \
             patch.object(avr_port,'device_path',return_value=Path('/dev/ttyUSB2')), \
             patch.object(avr_port.os,'access',return_value=True):
            answers=iter(['0','x','1'])
            out=[]
            self.assertEqual(avr_port.select_port(input_fn=lambda _:next(answers),output=out.append),'/dev/serial/by-id/example')
            self.assertEqual(sum('Invalid selection' in x for x in out),2)

    def test_explicit_no_prompt(self):
        with patch.object(avr_port,'device_path',return_value=Path('/dev/ttyUSB1')), \
             patch.object(avr_port.os,'access',return_value=True):
            self.assertEqual(avr_port.select_port('/dev/ttyUSB1',input_fn=lambda _:self.fail('prompt'),output=lambda _:None),'/dev/ttyUSB1')

    def test_cancel_and_missing(self):
        with patch.object(avr_port,'discover',return_value=[]):
            with self.assertRaisesRegex(ValueError,'No USB'):
                avr_port.select_port(output=lambda _:None)
        with patch.object(avr_port,'discover',return_value=[('/dev/ttyUSB0','/dev/ttyUSB0')]):
            with self.assertRaisesRegex(ValueError,'cancelled'):
                avr_port.select_port(input_fn=lambda _:'q',output=lambda _:None)

    def test_changed_and_permissions(self):
        with patch.object(avr_port,'discover',return_value=[('/dev/ttyUSB0','/dev/ttyUSB0')]), \
             patch.object(avr_port,'device_path',return_value=Path('/dev/ttyUSB1')):
            with self.assertRaisesRegex(ValueError,'changed'):
                avr_port.select_port(input_fn=lambda _:'1',output=lambda _:None)
        with patch.object(avr_port,'device_path',return_value=Path('/dev/ttyUSB1')), \
             patch.object(avr_port.os,'access',return_value=False):
            with self.assertRaises(PermissionError):
                avr_port.select_port('/dev/ttyUSB1',output=lambda _:None)

    def test_reject_other_character_device(self):
        with self.assertRaisesRegex(ValueError,'Not a USB serial'):
            avr_port.device_path('/dev/null')

    def test_discovery_prefers_alias(self):
        paths={'serial/by-id/*':[Path('/dev/serial/by-id/abc')],
               'serial/by-path/*':[Path('/dev/serial/by-path/def')],
               'ttyUSB*':[Path('/dev/ttyUSB0'),Path('/dev/ttyUSB1')], 'ttyACM*':[]}
        with patch.object(Path,'glob',lambda self,p:paths[p]), \
             patch.object(avr_port,'device_path',side_effect=lambda p:Path('/dev/ttyUSB1' if str(p).endswith('USB1') else '/dev/ttyUSB0')):
            self.assertEqual(avr_port.discover(),[('/dev/serial/by-id/abc','/dev/ttyUSB0'),('/dev/ttyUSB1','/dev/ttyUSB1')])

    def test_size_recipe_portable_and_gate_retained(self):
        text=(Path(__file__).resolve().parents[1]/'firmware/Makefile').read_text()
        self.assertIn('$(AVR_SIZE) -A $(OUT)/mock/firmware.elf',text)
        self.assertNotIn('$(AVR_SIZE) -C',text)
        self.assertIn('avr_memory_gate.py',text)
