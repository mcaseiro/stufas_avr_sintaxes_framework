# SPDX-License-Identifier: Apache-2.0
"""Static section gate only; stack/ISR peak requires separate measurement."""
import argparse, subprocess
p=argparse.ArgumentParser(); p.add_argument('elf');p.add_argument('--size-tool',default='avr-size');a=p.parse_args()
rows=subprocess.check_output([a.size_tool,'-A',a.elf],text=True).splitlines()
sections={}
for row in rows:
    cells=row.split()
    if len(cells)>=2 and cells[0].startswith('.') and cells[1].isdigit(): sections[cells[0]]=int(cells[1])
if '.text' not in sections or '.bss' not in sections: raise SystemExit('FAIL missing expected ELF sections')
sram=sum(sections.get(k,0) for k in ('.data','.bss','.noinit'));flash=sections['.text']+sections.get('.data',0)
print(f'static SRAM={sram}/8192; text+data={flash}/262144; stack/ISR peak NOT measured')
# Conservative provisional bench budget, not a final appliance budget.
if sram>2048 or flash>65536: raise SystemExit('FAIL provisional static bench budget')
print('PASS provisional static section budget')
