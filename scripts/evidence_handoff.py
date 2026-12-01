# SPDX-License-Identifier: Apache-2.0
"""Build two logical archives, then verified sub-40MB transport envelopes. No publication."""
import hashlib,json,os,pathlib,re,subprocess,sys,tempfile,time,zipfile
import multipart_transport as transport
TAG='STF03A'
REPOS=('sintaxes_avr_framework','sintaxes_stufa_core','sintaxes_stufa_web')
PHASES=('apply','accept','stage','publication','verify-published','snapshot')

def need(ok,msg):
    if not ok: raise ValueError(msg)

def git(root,*args): return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()

def checked_log(path):
    need(path.is_file() and not path.is_symlink(),f'missing log {path}')
    side=path.with_name(path.name+'.sha256')
    need(side.is_file() and side.read_text().split()[0]==transport.digest(path),f'log checksum {path}')
    lines=path.read_text().splitlines()
    need(bool(lines) and re.fullmatch(r'PHASE_EXIT_STATUS=\d+',lines[-1]),f'missing recorded exit {path}')
    return lines[-1]=='PHASE_EXIT_STATUS=0'

def bundle(out, files, common, role):
    hashes={n:transport.digest(p) for n,p in files.items()}
    m=dict(common,role=role,payload_sha256=hashes)
    raw=(json.dumps(m,indent=2,sort_keys=True)+'\n').encode()
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n,p in sorted(files.items()): z.write(p,n,compress_type=zipfile.ZIP_STORED if p.suffix=='.zip' else zipfile.ZIP_DEFLATED)
        z.writestr('BUNDLE_MANIFEST.json',raw)
        z.writestr('SHA256SUMS.txt',''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items()))+f'{transport.sha(raw)}  BUNDLE_MANIFEST.json\n')
    transport.zip_manifest(out)

def generate(home):
    root=home/'STUFAS-evidence'; downloads=home/'Downloads'; base=home/'devel/sintaxes/stufas'
    evidence={}; successful={}; incomplete=[]
    for phase in PHASES:
        candidates=sorted(root.glob(f'{TAG}-*-{phase}-*/{TAG}_{phase}.log'))
        need(bool(candidates),f'missing {phase} logs')
        for p in candidates:
            need(p.is_file() and not p.is_symlink(),f'invalid log {p}')
            name=f'{p.parent.name}_{p.name}'; evidence[name]=p
            side=p.with_name(p.name+'.sha256')
            if side.is_file():
                checked_log(p); evidence[name+'.sha256']=side
            else:
                incomplete.append(name)
                print('INCOMPLETE attempt retained without completed receipt:',name)
        # Explicit latest pointer written by helper before each phase; manual publication
        # uses a pointer supplied in the runbook. Never choose a successful older attempt.
        p=pathlib.Path((root/f'{TAG}-latest-{phase}.path').read_text().strip())
        need(p in candidates and checked_log(p),f'latest {phase} not successful')
        successful[phase]=p
    # Preserve previous packer attempts, excluding the currently open log.
    current=pathlib.Path((root/f'{TAG}-latest-generate-evidence.path').read_text().strip())
    for p in sorted(root.glob(f'{TAG}-*-generate-evidence-*/{TAG}_generate-evidence.log')):
        if p==current: continue
        need(p.is_file() and not p.is_symlink(),f'invalid log {p}')
        name=f'{p.parent.name}_{p.name}'; evidence[name]=p
        side=p.with_name(p.name+'.sha256')
        if side.is_file(): checked_log(p); evidence[name+'.sha256']=side
        else: incomplete.append(name); print('INCOMPLETE attempt retained without completed receipt:',name)
    rows=json.loads((successful['snapshot'].parent/'snapshots.json').read_text())
    need(len(rows)==3 and [r['repository'] for r in rows]==list(REPOS),'snapshot inventory')
    sources={}; repo_records=[]
    for r in rows:
        repo=base/r['repository']; name=r['filename']; path=downloads/name
        need(transport.safe_name(name) and name.startswith(r['repository']+'-source-') and name.endswith('.zip'),'snapshot filename')
        need(git(repo,'status','--porcelain')=='' and git(repo,'rev-parse','HEAD')==r['reported_head']==git(repo,'rev-parse','origin/main'),'snapshot no longer canonical')
        subprocess.run(['git','-C',str(repo),'fsck','--full'],check=True)
        subprocess.run(['make','-C',str(repo),'overlay-verify'],check=True)
        need(path.is_file() and not path.is_symlink() and transport.digest(path)==r['sha256'],'snapshot digest')
        with zipfile.ZipFile(path) as z:
            need(len(z.namelist())==len(set(z.namelist())) and '.git/HEAD' in z.namelist() and z.testzip() is None,'snapshot ZIP')
        sources[name]=path;repo_records.append({k:r[k] for k in ('filename','sha256','reported_head','tracked_files')})
    # Historical resource evidence retained because acceptance replays these exact files.
    for name in ('A2-o53ou7qh.zip','B1-hsu_cqfr.zip','B2A-swdx9z3l.zip'):
        p=base/REPOS[0]/'runtime/avr-resource'/name
        need(p.is_file() and not p.is_symlink(),'missing resource archive '+name)
        evidence[name]=p
    evidence['STF03A_snapshot_receipt.json']=successful['snapshot'].parent/'snapshots.json'
    common={'incomplete_attempt_logs':incomplete,'schema':'stufas-two-zip-handoff-1','milestone':TAG,'source_of_truth':'original byte-preserved nested Git ZIPs','repositories':repo_records,'execution_evidence_sha256':{n:transport.digest(p) for n,p in evidence.items()}}
    common['pair_id']=transport.sha(transport.canonical(common))
    parent=pathlib.Path(tempfile.mkdtemp(prefix=TAG+'_logical_',dir=downloads)); logical=parent/'two-zips'; logical.mkdir()
    bundle(logical/f'{TAG}_execution_evidence.zip',evidence,common,'execution-evidence')
    bundle(logical/f'{TAG}_repositories.zip',sources,common,'canonical-repositories')
    transport.pair(transport.find_logical(logical))
    # Original logical archives preserved locally; upload only the verified transport directory.
    transport.generate(logical,downloads)
    print('PASS STF-03-A evidence and canonical multipart handoff; review before sharing')

if __name__=='__main__':
    os.umask(0o077)
    try: generate(pathlib.Path.home())
    except (OSError,ValueError,KeyError,zipfile.BadZipFile,subprocess.CalledProcessError) as e: sys.exit('FAIL handoff: '+str(e))
