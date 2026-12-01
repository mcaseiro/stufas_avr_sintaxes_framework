# SPDX-License-Identifier: Apache-2.0
"""Fresh target build and source-bound evidence ZIP. No upload or hardware access."""
import hashlib,json,os,pathlib,subprocess,tempfile,time,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
INPUTS=['firmware/Makefile','firmware/scheduled.mk','firmware/src/protocol.cpp','firmware/src/protected_appliance.cpp','firmware/src/scheduled_mock.cpp','firmware/src/mega_scheduled_mock.cpp','firmware/include/stufas/protocol.hpp','firmware/include/stufas/protected_appliance.hpp','firmware/include/stufas/scheduled_mock.hpp','scripts/avr_memory_gate.py','scripts/scheduled_symbol_check.py','scripts/scheduled_evidence.py','protocol/4bcp/scheduled-capabilities.json']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parent=ROOT/'runtime/avr-resource';parent.mkdir(parents=True,exist_ok=True)
    run=pathlib.Path(tempfile.mkdtemp(prefix='B1-',dir=parent));t=time.monotonic()
    before={name:digest(ROOT/name) for name in INPUTS}
    try:
        env={**os.environ,'LC_ALL':'C'}
        cmd=['make','-C',str(ROOT/'firmware'),'-f','scheduled.mk','OUT='+str(run),'scheduled-mock']
        with (run/'build.log').open('w') as out:
            subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,env=env,check=True,timeout=120)
        print((run/'build.log').read_text(),end='')
        if before!={name:digest(ROOT/name) for name in INPUTS}:raise ValueError('build sources changed')
        p=run/'scheduled'
        for name in ['firmware.elf','firmware.hex','firmware.map','sections.txt','symbols.txt','disassembly.txt','protocol.su','protected_appliance.su','scheduled_mock.su','mega_scheduled_mock.su']:
            if not (p/name).is_file() or not (p/name).stat().st_size:raise ValueError('missing artifact '+name)
        versions={tool:subprocess.check_output([tool,'--version'],text=True,env=env).splitlines()[0] for tool in ('avr-g++','avr-size','avr-nm','avr-objdump','avr-objcopy')}
        report={'schema':'stufas-scheduled-evidence-1','git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'git_state':subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True),'inputs':before,'tools':versions,'artifacts':{str(f.relative_to(run)):digest(f) for f in sorted(run.rglob('*')) if f.is_file()},'elapsed_seconds':time.monotonic()-t,'hardware_executed':False,'stack_peak_measured':False,'qualified_global_bound':False}
        (run/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        archive=run.with_suffix('.zip')
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
            for f in sorted(run.rglob('*')):
                if f.is_file():z.write(f,str(f.relative_to(run)))
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:raise ValueError('evidence CRC')
        print('PASS linked scheduled mock evidence; no upload, no runtime peak')
        print('Evidence:',archive,digest(archive))
    except Exception as e:
        (run/'failure.json').write_text(json.dumps({'error':str(e),'elapsed_seconds':time.monotonic()-t},indent=2)+'\n')
        print('FAIL evidence retained:',run,str(e));raise
if __name__=='__main__':main()
