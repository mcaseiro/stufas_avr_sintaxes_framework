# SPDX-License-Identifier: Apache-2.0
"""Exact compiled diagnostic replay. Only reviewed image, never arbitrary HEX."""
import argparse,io,json,pathlib,zipfile
from avr_review_evidence import sha,require
from watermark_evidence import INPUTS,layout
import b1_review
import qualification_check as qualification
ROOT=pathlib.Path(__file__).resolve().parents[1]

def verified_images(diagnostic,scheduled,root=ROOT):
    c=qualification.load()
    require(diagnostic.stat().st_size<2_000_000,'diagnostic archive size')
    raw=diagnostic.read_bytes();require(sha(raw)==c['diagnostic_archive_sha256'],'exact reviewed diagnostic archive required')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'diagnostic CRC/inventory')
        r=json.loads(z.read('report.json'))
        require(r['schema']=='stufas-watermark-build-1' and r['git_head']=='331b3da53f27a6091915bcb346c9f43551c0d221' and bool(r['git_state']),'diagnostic build provenance')
        require(set(r['inputs'])==set(INPUTS) and all(sha((root/p).read_bytes())==h for p,h in r['inputs'].items()),'diagnostic source mismatch')
        require(set(z.namelist())==set(r['artifacts'])|{'report.json'} and all(sha(z.read(p))==h for p,h in r['artifacts'].items()),'diagnostic artifact mismatch')
        dh=z.read('watermark/firmware.hex');elf=z.read('watermark/firmware.elf')
        require(sha(elf)=='b71db0fe4faea8a5a6aca00940a95efa1a3747d1ddc5a5322d6327e7244fe6cb','diagnostic reviewed ELF')
        require(layout(elf,dh,z.read('watermark/symbols.txt').decode())==r['metrics']=={'flash_bytes':5898,'static_sram_bytes':291,'static_end_data_address':803,'stack_peak_measured':False,'qualified_global_bound':False},'diagnostic metrics')
        require(not r['hardware_executed'] and not r['upload_authorized'],'build claim mismatch')
    b1_review.replay(scheduled,root)
    raw=scheduled.read_bytes();require(sha(raw)==c['scheduled_archive_sha256'],'scheduled archive changed')
    with zipfile.ZipFile(io.BytesIO(raw)) as z: sh=z.read('scheduled/firmware.hex')
    require(sha(dh)==c['diagnostic_hex_sha256'] and sha(sh)==c['scheduled_hex_sha256'],'reviewed image digest')
    return dh,sh

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--diagnostic',required=True,type=pathlib.Path);p.add_argument('--scheduled',required=True,type=pathlib.Path);a=p.parse_args()
    verified_images(a.diagnostic,a.scheduled);print('PASS exact B2A and B1 linked image replay; no board access')
