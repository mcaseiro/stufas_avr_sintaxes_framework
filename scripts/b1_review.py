# SPDX-License-Identifier: Apache-2.0
"""Replay exact B1 developer evidence; not a general stack proof."""
import argparse, hashlib, io, json, pathlib, zipfile
from avr_review_evidence import elf_sections, hex_image
from scheduled_evidence import INPUTS
ROOT=pathlib.Path(__file__).resolve().parents[1]
ARCHIVE_SHA='f9bae1e492d5f4c7dc411e04cf5d35675d90518227429dda6397c7a84b201270'
def sha(b): return hashlib.sha256(b).hexdigest()
def need(ok, msg):
    if not ok: raise ValueError(msg)
def replay(path, root=ROOT):
    need(path.stat().st_size<2_000_000,'B1 archive size')
    raw=path.read_bytes();need(sha(raw)==ARCHIVE_SHA,'exact reviewed B1 archive required')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None,'B1 CRC');r=json.loads(z.read('report.json'))
        need(r['schema']=='stufas-scheduled-evidence-1' and r['git_head']=='7402c52705d91431c6b528af22c85f3fa02a49b4' and bool(r['git_state']),'B1 provenance')
        need(set(r['inputs'])==set(INPUTS),'B1 inputs')
        need(all(sha((root/name).read_bytes())==h for name,h in r['inputs'].items()),'B1 source mismatch')
        need(len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(r['artifacts'])|{'report.json'},'B1 inventory')
        need(all(sha(z.read(name))==h for name,h in r['artifacts'].items()),'B1 artifact mismatch')
        s=elf_sections(z.read('scheduled/firmware.elf'))
        need(s['.text'][:2]==(4534,0) and s['.data'][0]==0 and s['.bss'][:2]==(291,0x800200) and s.get('.noinit',(0,))[0]==0,'B1 linked sections')
        need(s['.text'][2]==hex_image(z.read('scheduled/firmware.hex')),'B1 ELF/HEX mismatch')
        need(not any(r[k] for k in ('hardware_executed','stack_peak_measured','qualified_global_bound')),'B1 claim mismatch')
    return {'flash_bytes':4534,'static_sram_bytes':291,'scheduler_bytes':287,'reviewed_decode_path_with_timer_subtotal_bytes':156,'runtime_peak_measured':False,'qualified_global_bound':False}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',type=pathlib.Path,required=True);a=p.parse_args()
    print(json.dumps(replay(a.archive),indent=2));print('PASS exact B1 linked evidence replay; no hardware or new build')
