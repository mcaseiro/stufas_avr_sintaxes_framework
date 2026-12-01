#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Bounded candidate workflow. Trusted committed policy; no automatic publication."""
import argparse, hashlib, json, os, re, signal, stat, subprocess, sys, time, zipfile
from pathlib import Path, PurePosixPath
import benchmark

def need(ok,msg):
    if not ok: raise ValueError(msg)
def digest(data): return hashlib.sha256(data).hexdigest()
def sha(p): return digest(p.read_bytes())
def git(root,*args): return subprocess.check_output(['git','-C',str(root),*args])
def txt(root,*args): return git(root,*args).decode().strip()
def names(b): return {x.decode() for x in b.split(b'\0') if x}
def verify(root,base,clean=True):
    need(re.fullmatch(r'[0-9a-f]{40}',base) and Path(txt(root,'rev-parse','--show-toplevel')).resolve()==root,'wrong repository or base')
    need(txt(root,'symbolic-ref','--short','HEAD')=='main' and txt(root,'rev-parse','HEAD')==base==txt(root,'rev-parse','origin/main'),'main/HEAD/origin mismatch')
    if clean: need(not git(root,'status','--porcelain','-z'),'source must be clean')
    git(root,'fsck','--full','--no-dangling')
def rel(s):
    need(isinstance(s,str) and bool(s) and not any(c in s for c in ('\\','\0','\n','\r')),'invalid path')
    p=PurePosixPath(s)
    need(not p.is_absolute() and str(p)==s and p.parts and not any(x in ('.','..','.git','.env','vendor','node_modules','.venv') or x.startswith('.env.') for x in p.parts),'unsafe path: '+s)
    return s
def safe(root,s):
    p=root/rel(s);need(p.resolve().is_relative_to(root) and not any(x.is_symlink() for x in (p,*p.parents) if x!=root and x.is_relative_to(root)),'linked path: '+s);return p
def committed(root,s,base):
    p=safe(root,s);need(p.is_file() and p.read_bytes()==git(root,'show',base+':'+s),'not exact committed input: '+s);return p

def policy(root,path,base):
    p=committed(root,path,base);c=json.loads(p.read_text())
    need(set(c)=={'format','milestone','task','allowed_paths','required_paths','context_paths','preflight','acceptance','exchange'},'policy fields differ')
    need(c['format']=='CC-CANDIDATE-POLICY-1','policy format');benchmark.identity(c['milestone'],'codex_implementation','policy')
    for key in ('allowed_paths','required_paths','context_paths'):
        a=c[key];need(isinstance(a,list) and all(isinstance(x,str) for x in a) and len(a)==len(set(a)),'invalid '+key);[rel(x) for x in a]
    need(c['allowed_paths'] and set(c['required_paths'])<=set(c['allowed_paths']),'required paths outside allowlist')
    need(not set(c['allowed_paths']) & {path,c['task'],*c['context_paths']},'policy/task/context may not be changed')
    committed(root,c['task'],base)
    for s in c['context_paths']: committed(root,s,base)
    need(isinstance(c['preflight'],list) and c['preflight'],'explicit preflight required')
    for cmd in c['preflight']: argv(cmd)
    ex=c['exchange'];need(isinstance(ex,dict) and set(ex)=={'export_argv','inspect_argv'},'exchange policy required')
    for cmd in ex.values():
        argv(cmd);need(sum(x.count('{baseline}') for x in cmd)==1,'one baseline placeholder per exchange command')
    a=c['acceptance'];need(isinstance(a,dict),'acceptance policy required')
    if a.get('kind')=='external':
        need(set(a)=={'kind','sha256','verify_argv'} and re.fullmatch('[0-9a-f]{64}',a['sha256']),'external acceptance hash required');argv(a['verify_argv']);need(a['verify_argv'].count('{evidence}')==1,'one evidence placeholder required')
    else: need(set(a)=={'kind','reason'} and a['kind']=='no_external' and isinstance(a['reason'],str) and len(a['reason'].strip())>=20,'explicit reviewed reason required for no external gate')
    return c,p

def argv(a): need(isinstance(a,list) and bool(a) and all(isinstance(x,str) and x and '\0' not in x for x in a),'command must be nonempty argv')
def clean_env():
    keys={'HOME','PATH','USER','LOGNAME','LANG','LC_ALL','LC_CTYPE','TERM','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_DATA_HOME','XDG_RUNTIME_DIR','CODEX_HOME','SSL_CERT_FILE','SSL_CERT_DIR','TZ'}
    return {k:v for k,v in os.environ.items() if k in keys}
def call(root,args): subprocess.run(args,cwd=root,env=clean_env(),check=True)
def external(root,c,evidence):
    a=c['acceptance']
    if a['kind']=='no_external': need(evidence is None,'unexpected external evidence');return None
    need(evidence is not None and evidence.is_file() and not evidence.is_relative_to(root) and sha(evidence)==a['sha256'],'external evidence missing or wrong hash')
    call(root,[str(evidence) if x=='{evidence}' else x for x in a['verify_argv']]);return evidence

def inventory(root,base,c):
    verify(root,base,False);need(not git(root,'diff','--cached','--name-only','-z'),'candidate index changed')
    need(not git(root,'diff','--diff-filter=D','--name-only','-z'),'deletions forbidden')
    changes=names(git(root,'diff','--name-only','-z'))|names(git(root,'ls-files','--others','--exclude-standard','-z'))
    need(changes and set(c['required_paths'])<=changes<=set(c['allowed_paths']),'candidate delta differs: '+str(sorted(changes)))
    result={}
    for s in sorted(changes):
        p=safe(root,s);need(p.is_file() and stat.S_ISREG(p.stat().st_mode) and not p.stat().st_mode&0o111,'nonregular/executable: '+s)
        b=p.read_bytes();need(len(b)<=250000 and b'\0' not in b,'candidate file size/type: '+s);b.decode('utf-8')
        old=subprocess.run(['git','-C',str(root),'show',base+':'+s],capture_output=True)
        result[s]={'sha256':digest(b),'base_sha256':digest(old.stdout) if old.returncode==0 else None,'bytes':len(b)}
    git(root,'diff','--check');return result

def context_map(root,c,base):
    return [{'path':s,'sha256':sha(committed(root,s,base))} for s in c['context_paths']]
def save(p,obj): benchmark.save(p,obj)
def next_actions(stage):
    print('NEXT: '+stage+'; NEXT: Web — independent review and canonical full-file overlay; NEXT: Developer — acceptance, exact staging, commit/push and renewed source snapshot.')
def start(root,out,base,policy_path,evidence):
    begin=time.monotonic();benchmark.gnu_time_version();verify(root,base);c,p=policy(root,policy_path,base);external(root,c,evidence)
    need(not out.exists(),'RUN must be new');out.mkdir(mode=0o700);repo=out/'checkout'
    call(out,['git','clone','--no-local','--branch','main','--',str(root),str(repo)])
    verify(repo,base)
    for cmd in c['preflight']: call(repo,cmd)
    baseline=out/'baseline.zip'
    for cmd in (c['exchange']['export_argv'],c['exchange']['inspect_argv']):call(repo,[x.replace('{baseline}',str(baseline)) for x in cmd])
    need(baseline.is_file() and not baseline.is_symlink(),'baseline archive missing')
    with zipfile.ZipFile(baseline) as z:need(z.testzip() is None,'baseline archive CRC failure')
    verify(repo,base);verify(root,base)
    mapping=context_map(repo,c,base);save(out/'context-map.json',mapping)
    (out/'policy.json').write_bytes(p.read_bytes());(out/'task.md').write_bytes((root/c['task']).read_bytes())
    if evidence: (out/'acceptance.json').write_bytes(evidence.read_bytes())
    # No automatic import/export of CC-KEP; trusted preflight can export separately.
    prompt='Read runtime/bootstrap.md (or the project bootstrap designated by the reviewed task), all ordered doctrine and exact context files below. Verify hashes, report actual reads and contradictions; self-report is not attestation. No canonical edits, commits, pushes, deployments or live credentials. Only allowed paths. Return report, tests and explicit NEXT sequence.\n'+json.dumps(mapping,indent=2)+'\nAllowed paths: '+json.dumps(c['allowed_paths'])+'\n\n'+(out/'task.md').read_text()
    env=clean_env();version=subprocess.check_output(['codex','--version'],env=env,text=True).strip()
    timing=out/'codex-time.txt';cmd=benchmark.gnu_command(['codex','--ask-for-approval','never','exec','--ignore-user-config','--sandbox','workspace-write','--json','--output-last-message',str(out/'report.md'),'-'],timing)
    began=time.monotonic();first=None;usage=None;thread=None;complete=False;interrupted=False;rc=1
    with (out/'events.jsonl').open('x') as events,(out/'stderr.log').open('x') as err:
        proc=subprocess.Popen(cmd,cwd=repo,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,start_new_session=True)
        try:
            proc.stdin.write(prompt);proc.stdin.close()
            for line in proc.stdout:
                events.write(line);events.flush()
                try:e=json.loads(line)
                except ValueError:continue
                if not isinstance(e,dict):continue
                if first is None:first=time.monotonic()-began
                if e.get('type')=='thread.started':thread=e.get('thread_id')
                if e.get('type')=='turn.completed':complete=True;usage=e.get('usage')
                print(e.get('type','event'),flush=True)
            rc=proc.wait()
        except BaseException:
            interrupted=True
            try:os.killpg(proc.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:rc=proc.wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);rc=proc.wait()
        finally:proc.stdout.close()
    end=time.monotonic();gnu=None
    if timing.is_file():
        try:gnu=benchmark.gnu_seconds(timing)
        except ValueError:pass
    m=dict(git_head=base,baseline_sha256=sha(baseline),policy_sha256=sha(out/'policy.json'),task_sha256=sha(out/'task.md'),context_sha256=sha(out/'context-map.json'),acceptance_sha256=sha(out/'acceptance.json') if evidence else None,codex_version=version,elapsed_seconds=round(end-began,3),codex_gnu_time_seconds=gnu,codex_time_sha256=sha(timing) if timing.is_file() else None,interrupted=interrupted,codex_preparation_seconds=round(began-begin,3),first_json_event_seconds=None if first is None else round(first,3),thread_id=thread,usage_as_reported=usage,turn_completed_event=complete,exit_code=rc,sandbox='workspace-write',model_read_verified=False)
    if (out/'report.md').is_file():m['report_sha256']=sha(out/'report.md')
    ok=False
    try:
        verify(root,base);need(not interrupted and rc==0 and complete and gnu is not None and m.get('report_sha256'),'incomplete model run; preserve evidence')
        inv=inventory(repo,base,c);save(out/'changes.json',inv);ok=True
    finally:
        m.update(candidate_postcheck_seconds=round(time.monotonic()-end,3),candidate_total_seconds=round(time.monotonic()-begin,3),candidate_postcheck_passed=ok)
        save(out/'metrics.json',m);save(out/'benchmark.json',{'format':'MM-BENCHMARK-BATCH-1','records':benchmark.codex_records(m,c['milestone'],out.name)})
        print('BENCHMARK Codex exec',benchmark.duration(m['elapsed_seconds']),'wrapper',benchmark.duration(m['candidate_total_seconds']))
    next_actions('Developer — inspect all candidate files, reports and private logs; export only after review')

def export(root,out,base,policy_path,evidence):
    verify(root,base);c,p=policy(root,policy_path,base);external(root,c,evidence);m=json.loads((out/'metrics.json').read_text());repo=out/'checkout'
    need(m['git_head']==base and m['exit_code']==0 and m['turn_completed_event'] and m['candidate_postcheck_passed'] and not m['interrupted'] and m['sandbox']=='workspace-write','run incomplete')
    for n,k in [('baseline.zip','baseline_sha256'),('policy.json','policy_sha256'),('task.md','task_sha256'),('context-map.json','context_sha256'),('report.md','report_sha256'),('codex-time.txt','codex_time_sha256')]:need(sha(out/n)==m[k],'evidence changed: '+n)
    need((out/'policy.json').read_bytes()==p.read_bytes() and (out/'task.md').read_bytes()==(root/c['task']).read_bytes() and json.loads((out/'context-map.json').read_text())==context_map(root,c,base),'policy/task/context differs')
    need((evidence is None and m['acceptance_sha256'] is None) or (evidence is not None and sha(evidence)==m['acceptance_sha256']==sha(out/'acceptance.json')),'acceptance changed')
    need(benchmark.gnu_seconds(out/'codex-time.txt')==m['codex_gnu_time_seconds'],'timing mismatch')
    need(json.loads((out/'benchmark.json').read_text())=={'format':'MM-BENCHMARK-BATCH-1','records':benchmark.codex_records(m,c['milestone'],out.name)},'benchmark mismatch')
    inv=inventory(repo,base,c);need(inv==json.loads((out/'changes.json').read_text()),'candidate changed since run')
    archive=out/'candidate-for-web.zip';need(not archive.exists(),'refuse overwrite')
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('CANDIDATE.json',json.dumps({'kind':'review-only-candidate-not-overlay','base_commit':base,'milestone':c['milestone'],'policy_sha256':m['policy_sha256'],'files':inv,'live_tests':'NOT_ATTESTED'},indent=2)+'\n')
        for s,v in inv.items():
            b=safe(repo,s).read_bytes();need(digest(b)==v['sha256'],'candidate changed during export');z.writestr('files/'+s,b)
        for n in ('policy.json','task.md','context-map.json','report.md','metrics.json','changes.json','codex-time.txt','benchmark.json')+ (('acceptance.json',) if evidence else ()):z.write(out/n,'review/'+n)
    with zipfile.ZipFile(archive) as z:need(z.testzip() is None,'ZIP CRC failure')
    verify(root,base);print('PASS review-only candidate:',archive,sha(archive));next_actions('Developer — upload candidate and clean canonical source')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['start','export','context','verify']);ap.add_argument('--project',required=True);ap.add_argument('--base',required=True);ap.add_argument('--policy');ap.add_argument('--run');ap.add_argument('--evidence');ap.add_argument('--approve',default='NO');a=ap.parse_args()
    try:
        root=Path(a.project).resolve();verify(root,a.base)
        if a.mode=='verify':print('PASS clean main = local origin/main; fsck; no network');return
        need(a.policy,'committed policy required');c,_=policy(root,a.policy,a.base)
        if a.mode=='context':print(json.dumps(context_map(root,c,a.base),indent=2));return
        need(a.approve=='YES' and a.run,'explicit approval and RUN required');out=Path(a.run).resolve();need(not out.is_relative_to(root) and not root.is_relative_to(out) and out.parent.is_dir(),'RUN outside source required');need(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',out.name),'invalid run name')
        evidence=Path(a.evidence).resolve() if a.evidence else None
        if a.mode=='start':
            t=time.monotonic();was_new=not out.exists()
            try:start(root,out,a.base,a.policy,evidence)
            except BaseException:
                if was_new and out.is_dir() and not (out/'metrics.json').exists() and not (out/'benchmark.json').exists():
                    save(out/'benchmark.json',{'format':'MM-BENCHMARK-BATCH-1','records':[dict(format=benchmark.FORMAT,**benchmark.identity(c['milestone'],'codex_preparation',out.name),elapsed_seconds=round(time.monotonic()-t,3),source='developer_wrapper_monotonic',scope='failed wrapper before complete Codex metrics; inspect private run; Codex interval unknown',git_head=a.base,status='failed',exit_code=1)]})
                raise
        else:export(root,out,a.base,a.policy,evidence)
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as e:sys.exit('FAIL candidate: '+str(e))
if __name__=='__main__':main()
