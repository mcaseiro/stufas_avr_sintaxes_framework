#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Local elapsed-time evidence, no transcript, arguments or credentials retained."""
import argparse, datetime as dt, hashlib, json, math, os, re, subprocess, sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PHASES=('web_prepare','codex_implementation','web_review','local_acceptance','local_publication','codex_preparation','codex_postcheck','web_other','codex_trial')
FORMAT='MM-BENCHMARK-1'

def need(ok,msg):
    if not ok: raise ValueError(msg)
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def clock():return time.monotonic_ns()
def boot():return Path('/proc/sys/kernel/random/boot_id').read_text().strip()
def elapsed(start,end):
    need(type(start) is int and type(end) is int and 0<=start<=end,'invalid monotonic interval')
    return round((end-start)/1e9,3)
def duration(seconds):return f'{seconds:.3f} s ({seconds/60:.3f} min; {int(seconds//60)}m {seconds%60:06.3f}s)'
GNU_TIME=Path('/usr/bin/time')

def gnu_time_executable():
    need(GNU_TIME.is_file() and os.access(GNU_TIME,os.X_OK),
         'GNU /usr/bin/time required; on Debian install package time (apt-get install time as administrator)')
    return str(GNU_TIME)

def gnu_time_version():
    executable=gnu_time_executable()
    result=subprocess.run([executable,'--version'],capture_output=True,text=True,timeout=5,env={'LC_ALL':'C'})
    lines=result.stdout.splitlines()
    need(result.returncode==0 and bool(lines) and re.search(r'\bGNU\s+time\b',lines[0],re.I),
         'GNU time implementation required at /usr/bin/time')
    return lines[0]

def gnu_command(command,output):
    executable=gnu_time_executable()
    need(not output.exists(),'refuse overwrite timing witness')
    return [executable,'-q','-f','%e','-o',str(output),*command]
def gnu_seconds(path):
    raw=path.read_text().strip();need(re.fullmatch(r'\d+(?:[.,]\d+)?',raw),'invalid GNU time witness')
    value=float(raw.replace(',','.'));need(math.isfinite(value) and value>=0,'invalid GNU duration');return value

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def safe_record(path):
    p=Path(path).resolve();need(not p.is_relative_to(ROOT) and p.parent.is_dir(),'record must be outside repository in existing directory');return p
def save(path,record):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f:json.dump(record,f,indent=2,allow_nan=False);f.write('\n')
def identity(milestone,phase,attempt):
    need(isinstance(milestone,str) and re.fullmatch(r'[A-Z0-9][A-Z0-9_-]{0,63}',milestone),'invalid milestone')
    need(phase in PHASES,'invalid phase');need(isinstance(attempt,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',attempt),'invalid attempt')
    return dict(milestone=milestone,phase=phase,attempt=attempt)
def head():return subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
def start_web(path,milestone,phase,attempt):
    need(phase in ('web_prepare','web_review','web_other'),'web phase required');p=safe_record(path);need(not p.exists(),'record already exists')
    save(Path(str(p)+'.start'),dict(format=FORMAT+'-START',**identity(milestone,phase,attempt),started_at=utc(),monotonic_ns=clock(),boot_id=boot(),git_head=head()))
    print('PASS benchmark Web start; submit request now:',p,flush=True)
def stop_web(path):
    p=safe_record(path);s=json.loads(Path(str(p)+'.start').read_text());need(s['format']==FORMAT+'-START' and s['boot_id']==boot(),'invalid start or host reboot; record missing, do not invent duration')
    keys=identity(s['milestone'],s['phase'],s['attempt']);need(keys['phase'] in ('web_prepare','web_review','web_other'),'invalid Web phase')
    r=dict(format=FORMAT,**keys,started_at=s['started_at'],finished_at=utc(),elapsed_seconds=elapsed(s['monotonic_ns'],clock()),source='developer_web_turn_monotonic',scope='request-to-response wall including transport/queue and human boundary delays; not server compute',git_head=s['git_head'],status='observed')
    validate_record(r);save(p,r);print('BENCHMARK',r['phase'],duration(r['elapsed_seconds']),flush=True);return r

def run_local(path,milestone,phase,attempt,command):
    need(phase in ('local_acceptance','local_publication'),'local phase required');need(command,'explicit command required')
    p=safe_record(path);need(not p.exists(),'record already exists');keys=identity(milestone,phase,attempt);gnu_time_version();base=head();start=clock();started=utc()
    with tempfile.TemporaryDirectory(prefix='mm-bench-') as t:
        witness=Path(t)/'time.txt';rc=subprocess.run(gnu_command(command,witness)).returncode;end=clock();g=gnu_seconds(witness)
        r=dict(format=FORMAT,**keys,started_at=started,finished_at=utc(),elapsed_seconds=elapsed(start,end),gnu_time_seconds=g,source='developer_local_gnu_time_and_monotonic',scope='whole explicit command including interactive prompt waits; not active developer effort',git_head=base,status='passed' if rc==0 else 'failed',exit_code=rc)
    validate_record(r);save(p,r);print('BENCHMARK',phase,duration(r['elapsed_seconds']),'exit',rc,flush=True);return rc

def validate_record(r):
    need(isinstance(r,dict) and r.get('format')==FORMAT,'invalid benchmark format');identity(r.get('milestone'),r.get('phase'),r.get('attempt'))
    v=r.get('elapsed_seconds');need(type(v) in (int,float) and math.isfinite(v) and v>=0,'invalid elapsed seconds')
    need(r.get('status') in ('passed','failed','observed'),'invalid status');need(isinstance(r.get('scope'),str) and r['scope'] and isinstance(r.get('source'),str) and r['source'],'missing provenance')
    if r.get('status') in ('passed','failed'):
        need(type(r.get('exit_code')) is int and (r['exit_code']==0)==(r['status']=='passed'),'status/exit mismatch')
    if 'gnu_time_seconds' in r:
        g=r['gnu_time_seconds'];need(type(g) in (int,float) and math.isfinite(g) and g>=0,'invalid GNU time')
    return r

def codex_record(metrics,milestone,attempt):
    r=dict(format=FORMAT,**identity(milestone,'codex_implementation',attempt),elapsed_seconds=metrics['elapsed_seconds'],source='codex_wrapper_monotonic',scope='Codex exec process including prompt input, streaming output and model tool execution; excludes wrapper pre/post',git_head=metrics['git_head'],status='passed' if metrics['exit_code']==0 and metrics['turn_completed_event'] and not metrics.get('interrupted') else 'failed',exit_code=metrics['exit_code'] if metrics['exit_code']!=0 or (metrics['turn_completed_event'] and not metrics.get('interrupted')) else 1)
    if metrics.get('codex_gnu_time_seconds') is not None:r['gnu_time_seconds']=metrics['codex_gnu_time_seconds']
    for k in ('thread_id','task_sha256','report_sha256','codex_version','usage_as_reported','first_json_event_seconds'):
        if k in metrics:r[k]=metrics[k]
    return validate_record(r)
def codex_records(metrics,milestone,attempt):
    records=[codex_record(metrics,milestone,attempt)]
    for field,phase in [('codex_preparation_seconds','codex_preparation'),('candidate_postcheck_seconds','codex_postcheck')]:
        if field in metrics:
            records.append(validate_record(dict(format=FORMAT,**identity(milestone,phase,attempt),elapsed_seconds=metrics[field],source='codex_wrapper_monotonic',scope='wrapper overhead outside Codex exec interval; not AI implementation time',git_head=metrics['git_head'],status='failed' if phase=='codex_postcheck' and metrics.get('candidate_postcheck_passed') is False else 'observed',**({'exit_code':1} if phase=='codex_postcheck' and metrics.get('candidate_postcheck_passed') is False else {}))))
    return records

def summary(records):
    grouped={};seen=set()
    for r in records:
        validate_record(r);key=(r['milestone'],r['phase'],r['attempt']);need(key not in seen,'duplicate attempt; do not double count');seen.add(key)
        g=grouped.setdefault(r['milestone'],{});v=g.setdefault(r['phase'],[0.0,0,0]);v[0]+=r['elapsed_seconds'];v[1]+=1;v[2]+=r['status']=='failed'
    return grouped

def report(records,milestones=()):
    g=summary(records);g={m:g.get(m,{}) for m in dict.fromkeys([*milestones,*g])};print('| Milestone | Web prepare s | Codex exec s | Web review s | Other Web s | Read-only trial s | AI measured sum s | Local acceptance s | Publication s | Codex pre/post s | Attempts / failed |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for m,ph in g.items():
        def val(p):return ph[p][0] if p in ph else None
        def fmt(x):return 'unknown' if x is None else f'{x:.3f}'
        ai=[val(p) for p in ('web_prepare','codex_implementation','web_review','web_other')];known=[v for v in ai if v is not None];over=[val(p) for p in ('codex_preparation','codex_postcheck') if val(p) is not None]
        print('| '+ ' | '.join([m,*map(fmt,ai),fmt(val('codex_trial')),fmt(sum(known)) if known else 'unknown',fmt(val('local_acceptance')),fmt(val('local_publication')),fmt(sum(over)) if over else 'unknown',f'{sum(v[1] for v in ph.values())} / {sum(v[2] for v in ph.values())}'])+' |')
    print('Measured implementation total:',duration(sum(r['elapsed_seconds'] for r in records if r['phase']=='codex_implementation')))
    print('Measured read-only trial total:',duration(sum(r['elapsed_seconds'] for r in records if r['phase']=='codex_trial')))
    print('Measured sums only; missing stages unknown, not zero. Not complete end-to-end time or model compute. Overlap/retries must be disclosed; all failed attempts included. See per-record scope.')

def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='mode',required=True)
    for n in ('web-start','run'):
        q=s.add_parser(n);q.add_argument('--record',required=True);q.add_argument('--milestone',required=True);q.add_argument('--phase',required=True);q.add_argument('--attempt',required=True)
        if n=='run':q.add_argument('command',nargs=argparse.REMAINDER)
    s.add_parser('doctor')
    q=s.add_parser('web-stop');q.add_argument('--record',required=True)
    q=s.add_parser('report');q.add_argument('records',nargs='*')
    q=s.add_parser('codex-record');q.add_argument('--metrics',required=True);q.add_argument('--record',required=True);q.add_argument('--milestone',required=True);q.add_argument('--attempt',required=True)
    a=p.parse_args()
    try:
        if a.mode=='doctor':print('PASS benchmark prerequisite:',gnu_time_version())
        elif a.mode=='web-start':start_web(a.record,a.milestone,a.phase,a.attempt)
        elif a.mode=='web-stop':stop_web(a.record)
        elif a.mode=='run':sys.exit(run_local(a.record,a.milestone,a.phase,a.attempt,a.command[1:] if a.command[:1]==['--'] else a.command))
        elif a.mode=='codex-record':
            metrics=json.loads(Path(a.metrics).read_text());rows=codex_records(metrics,a.milestone,a.attempt);save(safe_record(a.record),{'format':'MM-BENCHMARK-BATCH-1','records':rows});print('BENCHMARK codex_implementation',duration(rows[0]['elapsed_seconds']))
        else:
            historical=json.loads((ROOT/'benchmarks/history.json').read_text());rows=list(historical['records'])
            for f in a.records:
                item=json.loads(Path(f).read_text());rows.extend(item['records'] if item.get('format')=='MM-BENCHMARK-BATCH-1' else [item])
            report(rows,historical.get('milestones',[]))
    except (ValueError,KeyError,OSError,TypeError,subprocess.SubprocessError) as e:sys.exit('FAIL benchmark: '+str(e))
if __name__=='__main__':main()
