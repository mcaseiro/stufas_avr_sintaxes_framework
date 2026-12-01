# SPDX-License-Identifier: Apache-2.0
"""Build and collect a separate diagnostic image; never upload it."""
import hashlib,json,os,pathlib,re,struct,subprocess,tempfile,time,zipfile
from avr_review_evidence import elf_sections,hex_image,require
ROOT=pathlib.Path(__file__).resolve().parents[1]
INPUTS=['firmware/Makefile','firmware/watermark.mk','firmware/src/protocol.cpp','firmware/src/protected_appliance.cpp','firmware/src/scheduled_mock.cpp','firmware/src/mega_watermark.cpp','firmware/src/watermark.S','firmware/include/stufas/protocol.hpp','firmware/include/stufas/protected_appliance.hpp','firmware/include/stufas/scheduled_mock.hpp','firmware/include/stufas/watermark_workload.hpp','scripts/watermark_evidence.py','scripts/avr_memory_gate.py','scripts/scheduled_symbol_check.py','scripts/avr_review_evidence.py','scripts/avr_resource_report.py','protocol/4bcp/watermark-capabilities.json']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def layout(elf,hexdata,symbols):
    s=elf_sections(elf)
    require(struct.unpack_from('<H',elf,16)[0]==2,'diagnostic executable ELF required')
    flash,addr,text=s['.text'];require(addr==0 and 0<flash<=65536,'diagnostic near-flash bounds')
    require(s.get('.data',(0,))[0]==0 and s.get('.noinit',(0,))[0]==0,'diagnostic unexpected data/noinit')
    bss,addr,_=s['.bss'];require(addr==0x800200 and 0<bss<=2048,'diagnostic SRAM bounds')
    require(hex_image(hexdata)==text,'diagnostic ELF/HEX mismatch')
    require(not any(size and 0x800200<=addr<0x802200 and name not in ('.data','.bss','.noinit') for name,(size,addr,_) in s.items()),'unexpected SRAM section')
    addresses=[]
    for name in ('__heap_start','stufas_wm_paint','stufas_wm_scan'):
        matches=re.findall(r'^([0-9a-fA-F]+)\s+(?:[0-9a-fA-F]+\s+)?\w\s+'+name+r'$',symbols,re.M)
        require(len(matches)==1,'missing/ambiguous symbol '+name)
        a=int(matches[0],16)
        if name=='__heap_start':require(a==0x800200+bss,'heap start must equal static end')
        else:
            require(0<a<flash and a%2==0,'diagnostic function address');addresses.append(a)
    require(len(set(addresses))==2,'diagnostic functions alias')
    return {'flash_bytes':flash,'static_sram_bytes':bss,'static_end_data_address':0x200+bss,'stack_peak_measured':False,'qualified_global_bound':False}
def main():
    parent=ROOT/'runtime/avr-resource';parent.mkdir(parents=True,exist_ok=True)
    run=pathlib.Path(tempfile.mkdtemp(prefix='B2A-',dir=parent));t=time.monotonic()
    before={n:sha(ROOT/n) for n in INPUTS}
    try:
        env={**os.environ,'LC_ALL':'C'}
        with (run/'build.log').open('w') as out:
            subprocess.run(['make','-C',str(ROOT/'firmware'),'-f','watermark.mk','OUT='+str(run),'watermark-image'],stdout=out,stderr=subprocess.STDOUT,env=env,check=True,timeout=120)
        print((run/'build.log').read_text(),end='')
        require(before=={n:sha(ROOT/n) for n in INPUTS},'diagnostic source drift')
        p=run/'watermark'
        for n in ('firmware.elf','firmware.hex','firmware.map','sections.txt','symbols.txt','disassembly.txt','protocol.su','protected_appliance.su','scheduled_mock.su','mega_watermark.su','watermark.o'):
            require((p/n).is_file() and (p/n).stat().st_size>0,'missing '+n)
        metrics=layout((p/'firmware.elf').read_bytes(),(p/'firmware.hex').read_bytes(),(p/'symbols.txt').read_text())
        report={'schema':'stufas-watermark-build-1','git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'git_state':subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True),'inputs':before,'tools':{n:subprocess.check_output([n,'--version'],text=True,env=env).splitlines()[0] for n in ('avr-g++','avr-size','avr-nm','avr-objdump','avr-objcopy')},'artifacts':{str(f.relative_to(run)):sha(f) for f in sorted(run.rglob('*')) if f.is_file()},'metrics':metrics,'elapsed_seconds':time.monotonic()-t,'hardware_executed':False,'upload_authorized':False}
        (run/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        archive=run.with_suffix('.zip')
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
            for f in sorted(run.rglob('*')):
                if f.is_file():z.write(f,str(f.relative_to(run)))
        with zipfile.ZipFile(archive) as z:require(z.testzip() is None,'diagnostic CRC')
        print(json.dumps(metrics,indent=2));print('PASS diagnostic target linked; independent disassembly review required before upload')
        print('Evidence:',archive,sha(archive))
    except Exception as e:
        (run/'failure.json').write_text(json.dumps({'error':str(e),'elapsed_seconds':time.monotonic()-t},indent=2)+'\n')
        print('FAIL diagnostic build evidence retained:',run);raise
if __name__=='__main__':main()
