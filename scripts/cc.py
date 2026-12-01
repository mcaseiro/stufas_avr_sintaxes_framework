#!/usr/bin/env python3
"""chatgpt-codex prototype controller. Standard library only."""
import argparse, datetime as dt, hashlib, json, os, pathlib, sqlite3, subprocess, sys, zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kb_audit
import git_revisions
from doctrine_engine import resolve as resolve_doctrine, DoctrineError, fingerprint as doctrine_fingerprint, verify_sources
ROOT = pathlib.Path(__file__).resolve().parents[1]
KB = ROOT / 'knowledge'
RUNTIME = ROOT / 'runtime'
AUDIT = ROOT / 'audit' / 'kb-events.jsonl'
CATEGORIES = ('contexts','requirements','decisions','memories','roadmap','sessions','checkpoints','audit','indexes')
SCHEMA = '''CREATE TABLE IF NOT EXISTS documents(path TEXT PRIMARY KEY,category TEXT NOT NULL,sha256 TEXT NOT NULL,bytes INTEGER NOT NULL,updated_at TEXT NOT NULL,git_head TEXT,git_state TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT,at TEXT NOT NULL,action TEXT NOT NULL,path TEXT NOT NULL,old_sha256 TEXT,new_sha256 TEXT,git_head TEXT,git_state TEXT NOT NULL,detail TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(path UNINDEXED,content);'''
def now(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(data): return hashlib.sha256(data).hexdigest()
def git_info():
    try:
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,stderr=subprocess.DEVNULL,text=True).strip()
        dirty=subprocess.run(['git','diff','--quiet'],cwd=ROOT).returncode != 0 or subprocess.run(['git','diff','--cached','--quiet'],cwd=ROOT).returncode != 0
        untracked=bool(subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).strip())
        return head, 'uncommitted' if dirty or untracked else 'committed'
    except (OSError,subprocess.CalledProcessError): return None,'unversioned'
def db():
    RUNTIME.mkdir(exist_ok=True)
    c=sqlite3.connect(RUNTIME/'knowledge.sqlite3')
    c.executescript(SCHEMA)
    return c
def docs():
    for category in CATEGORIES:
        for p in sorted((KB/category).rglob('*.md')):
            if p.is_file(): yield p,category

def scan():
    # Audit is durable and Git-trackable; SQLite is its rebuildable projection.
    # Fail closed on tampered history before changing either source or index.
    import fcntl
    RUNTIME.mkdir(exist_ok=True)
    with (RUNTIME/'audit.lock').open('a+b') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _scan_locked()

def _scan_locked():
    previous_events = kb_audit.load(AUDIT)
    c=db(); head,state=git_info(); changes=[]; t=now()
    current={p.relative_to(ROOT).as_posix():(p,cat) for p,cat in docs()}
    existing={r[0]:r[1] for r in c.execute('SELECT path,sha256 FROM documents')}
    if previous_events:
        existing={}
        for event in previous_events:
            if event['action']=='delete': existing.pop(event['document'],None)
            else: existing[event['document']]=event['new_sha256']
    audit_changes=[]
    for path,(p,cat) in current.items():
        data=p.read_bytes(); digest=sha(data)
        if existing.get(path)==digest:
            c.execute('INSERT OR REPLACE INTO documents VALUES(?,?,?,?,?,?,?)',(path,cat,digest,len(data),t,head,state))
            c.execute('DELETE FROM documents_fts WHERE path=?',(path,)); c.execute('INSERT INTO documents_fts VALUES(?,?)',(path,data.decode('utf-8')))
            continue
        old=existing.get(path); action='create' if old is None else 'update'
        audit_changes.append((action,path,old,digest))
        c.execute('INSERT INTO events(at,action,path,old_sha256,new_sha256,git_head,git_state,detail) VALUES(?,?,?,?,?,?,?,?)',(t,action,path,old,digest,head,state,'filesystem reconciliation'))
        c.execute('INSERT OR REPLACE INTO documents VALUES(?,?,?,?,?,?,?)',(path,cat,digest,len(data),t,head,state))
        c.execute('DELETE FROM documents_fts WHERE path=?',(path,))
        c.execute('INSERT INTO documents_fts(path,content) VALUES(?,?)',(path,data.decode('utf-8')))
        changes.append((action,path))
    for path,digest in existing.items():
        if path not in current:
            audit_changes.append(('delete',path,digest,None))
            c.execute('INSERT INTO events(at,action,path,old_sha256,new_sha256,git_head,git_state,detail) VALUES(?,?,?,?,?,?,?,?)',(t,'delete',path,digest,None,head,state,'filesystem reconciliation'))
            c.execute('DELETE FROM documents WHERE path=?',(path,));c.execute('DELETE FROM documents_fts WHERE path=?',(path,))
            changes.append(('delete',path))
    # The initial event journal starts from the existing indexed state; earlier
    # SQLite-only events cannot be retroactively authenticated.
    if not previous_events:
        recorded = {a[1] for a in audit_changes}
        baselines = [('baseline', path, None, digest) for path,digest in sorted(existing.items()) if path not in recorded]
        audit_changes = baselines + audit_changes
    for (cached,) in c.execute('SELECT path FROM documents').fetchall():
        if cached not in current:
            c.execute('DELETE FROM documents WHERE path=?',(cached,));c.execute('DELETE FROM documents_fts WHERE path=?',(cached,))
    events = kb_audit.append(AUDIT, audit_changes, head, state)
    kb_audit.project(c, events)
    c.commit(); c.close(); print(json.dumps({'changes':changes,'journal_events':len(events),'git_head':head,'git_state':state},indent=2))
def hydrate():
    """Rebuild only ignored cache from exact current journal-backed sources."""
    import fcntl
    RUNTIME.mkdir(exist_ok=True)
    with (RUNTIME/'audit.lock').open('a+b') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        events=kb_audit.load(AUDIT); latest={}
        for e in events:
            name=e['document']
            if e['action']=='delete': latest.pop(name,None)
            else: latest[name]=e['new_sha256']
        current={p.relative_to(ROOT).as_posix():(p,cat) for p,cat in docs()}
        actual={name:sha(p.read_bytes()) for name,(p,cat) in current.items()}
        if actual!=latest: raise SystemExit('FAIL CLOSED: knowledge differs from journal; review and register changes explicitly')
        head,state=git_info();c=db()
        with c:
            c.execute('DELETE FROM documents');c.execute('DELETE FROM documents_fts')
            for name,(p,cat) in current.items():
                data=p.read_bytes();c.execute('INSERT INTO documents VALUES(?,?,?,?,?,?,?)',(name,cat,actual[name],len(data),now(),head,state));c.execute('INSERT INTO documents_fts VALUES(?,?)',(name,data.decode('utf-8')))
            kb_audit.project(c,events)
        c.close();print('PASS journal-backed cache hydration:',len(current),'documents;',len(events),'events; no source writes')

def verify():
    c=db(); rows={r[0]:r[1] for r in c.execute('SELECT path,sha256 FROM documents')}; actual={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p,_ in docs()}; c.close()
    diff={p:{'indexed':rows.get(p),'actual':actual.get(p)} for p in sorted(set(rows)|set(actual)) if rows.get(p)!=actual.get(p)}
    print(json.dumps({'ok':not diff,'differences':diff},indent=2)); return not diff

def audit_verify():
    try:
        events = kb_audit.load(AUDIT)
        c = db()
        ok = kb_audit.verify_projection(c, events)
        c.close()
        if not ok:
            print('Audit journal projection mismatch: run make audit-rebuild')
        else:
            print(json.dumps({'ok':True,'events':len(events),'last_hash':events[-1]['event_hash'] if events else kb_audit.ZERO},indent=2))
        return ok
    except kb_audit.AuditError as exc:
        print('FAIL CLOSED:',exc)
        return False

def audit_rebuild():
    events = kb_audit.load(AUDIT)
    c = db()
    kb_audit.project(c, events)
    c.close()
    print(json.dumps({'replayed':len(events)},indent=2))

def doctrine():
    return resolve_doctrine(ROOT)

def bootstrap():
    if not verify():
        raise SystemExit('FAIL CLOSED: KB not indexed or changed. Run make kb-index after reviewing changes.')
    try:
        resolved=doctrine()
    except DoctrineError as exc:
        raise SystemExit('FAIL CLOSED: doctrine validation: '+str(exc))
    verify_sources(ROOT,resolved)
    head,state=git_info()
    payload={'protocol':'CC-KEP','version':'0.1.0','created_at':now(),
             'git_head':head,'git_state':state,'doctrine':resolved,
             'doctrine_fingerprint':doctrine_fingerprint(resolved),
             'kb_documents':[p.relative_to(ROOT).as_posix() for p,_ in docs()],
             'kb_hashes':{p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p,_ in docs()}}
    RUNTIME.mkdir(exist_ok=True)
    (RUNTIME/'bootstrap.json').write_text(json.dumps(payload,indent=2)+'\n')
    lines=['# Session bootstrap','',
           'MANDATORY: read every listed doctrine file in order BEFORE any implementation.',
           'The manifest alone is not evidence of model reading.',
           'Later project rules override ONLY explicitly superseded structured defaults.',
           'Unstructured doctrine prose remains binding; unresolved contradictions require a stop.',
           'Never override immutable core safeguards.',
           'Verify source baseline and retrieve task-specific knowledge on demand.',
           'Do not commit, push, deploy or touch production.','',
           '## Doctrine fingerprint',doctrine_fingerprint(resolved),'',
           '## Ordered doctrine files']
    lines.extend('- '+x['path']+' (SHA256 '+x['sha256']+')' for x in resolved['files'])
    lines.extend(['','## Effective structured rules'])
    lines.extend('- '+k+': '+v['value']+' [source: '+v['source']+']' for k,v in sorted(resolved['effective_rules'].items()))
    lines.extend(['','## Knowledge index'])
    lines.extend('- '+p.relative_to(ROOT).as_posix() for p,_ in docs())
    (RUNTIME/'bootstrap.md').write_text('\n'.join(lines)+'\n')
    print('Bootstrap ready:',RUNTIME/'bootstrap.md')

def readiness():
    """Validate a fresh bootstrap against current KB, doctrine and Git state."""
    path=RUNTIME/'bootstrap.json'
    errors=[]
    if not path.is_file():
        errors.append('bootstrap manifest missing: run make bootstrap')
        payload={}
    else:
        try: payload=json.loads(path.read_text(encoding='utf-8'))
        except (ValueError,UnicodeError):
            errors.append('bootstrap manifest malformed');payload={}
    if payload.get('protocol')!='CC-KEP' or payload.get('version')!='0.1.0':
        errors.append('unsupported bootstrap protocol')
    if not verify(): errors.append('knowledge index stale')
    try:
        resolved=doctrine()
        verify_sources(ROOT,resolved)
        if payload.get('doctrine_fingerprint')!=doctrine_fingerprint(resolved):
            errors.append('doctrine fingerprint stale')
    except DoctrineError as exc: errors.append('doctrine invalid: '+str(exc))
    head,state=git_info()
    if payload.get('git_head')!=head or payload.get('git_state')!=state:
        errors.append('Git state changed since bootstrap')
    current=[p.relative_to(ROOT).as_posix() for p,_ in docs()]
    if payload.get('kb_documents')!=current:
        errors.append('knowledge document list changed since bootstrap')
    if payload.get('kb_hashes')!={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p,_ in docs()}:
        errors.append('knowledge hashes changed since bootstrap')
    result={'ready':not errors,'errors':errors,'git_head':head,'git_state':state,
            'model_read_acknowledged':False}
    print(json.dumps(result,indent=2))
    return not errors
def search(query):
    c=db()
    try: rows=c.execute('SELECT path,snippet(documents_fts,1,"[","]","...",12) FROM documents_fts WHERE documents_fts MATCH ? LIMIT 30',(query,)).fetchall()
    except sqlite3.OperationalError as e: raise SystemExit('Invalid FTS query: '+str(e))
    for p,s in rows: print(p,'—',s)
    c.close()
def export(category,out):
    if not verify(): raise SystemExit('KB changed: run make kb-index first')
    selected=[p for p,cat in docs() if category=='all' or category==cat]
    if not selected: raise SystemExit('No documents selected')
    out=pathlib.Path(out).resolve();out.parent.mkdir(parents=True,exist_ok=True)
    head,state=git_info(); entries=[]
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in selected:
            rel=p.relative_to(ROOT).as_posix(); data=p.read_bytes();z.writestr(rel,data)
            entries.append({'path':rel,'sha256':sha(data),'bytes':len(data)})
        manifest={'protocol':'CC-KEP','protocol_version':'0.1.0','created_at':now(),'category':category,'git_head':head,'git_state':state,'documents':entries,'scope':'selected; not a complete conversation history'}
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.write(ROOT/'prompts/WEB_IMPORT.md','prompts/WEB_IMPORT.md')
        z.write(ROOT/'prompts/WEB_BOOTSTRAP.md','prompts/WEB_BOOTSTRAP.md')
    print(out)
def import_zip(archive):
    archive=pathlib.Path(archive); c=db()
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        if len(names)!=len(set(names)): raise SystemExit('Duplicate archive entries')
        if 'manifest.json' not in names: raise SystemExit('Missing manifest')
        manifest=json.loads(z.read('manifest.json'))
        if manifest.get('protocol')!='CC-KEP' or manifest.get('protocol_version')!='0.1.0': raise SystemExit('Unsupported protocol')
        pending=[]
        for e in manifest['documents']:
            name=e['path']; path=pathlib.PurePosixPath(name)
            if path.is_absolute() or '..' in path.parts or len(path.parts)<3 or path.parts[0]!='knowledge' or path.parts[1] not in CATEGORIES or path.suffix!='.md': raise SystemExit('Unsafe document path: '+name)
            if name not in names: raise SystemExit('Missing document: '+name)
            info=z.getinfo(name)
            if info.is_dir() or (info.external_attr>>16)&0o170000==0o120000: raise SystemExit('Unsupported file type')
            data=z.read(name)
            if len(data)>2_000_000 or len(data)!=e['bytes'] or sha(data)!=e['sha256']: raise SystemExit('Invalid document: '+name)
            target=ROOT/name
            if target.exists() and target.read_bytes()!=data: raise SystemExit('CONFLICT: '+name+' (manual review required)')
            pending.append((target,data))
        if len(pending)>500: raise SystemExit('Too many documents')
        for target,data in pending:
            target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists(): target.write_bytes(data)
    c.close(); print('Imported',len(pending),'documents. Run make kb-index to register changes.')
def main():
    ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest='cmd',required=True)
    for s in ('index','hydrate','verify','bootstrap','readiness','status','doctrine','events','audit-verify','audit-rebuild','git-reconcile'):sub.add_parser(s)
    sub.add_parser('search').add_argument('query')
    x=sub.add_parser('export');x.add_argument('--category',default='all',choices=['all',*CATEGORIES]);x.add_argument('--output',required=True)
    sub.add_parser('import').add_argument('archive')
    args=ap.parse_args()
    if args.cmd=='index':scan()
    elif args.cmd=='hydrate':hydrate()
    elif args.cmd=='verify':sys.exit(0 if verify() else 1)
    elif args.cmd=='bootstrap':bootstrap()
    elif args.cmd=='readiness':sys.exit(0 if readiness() else 2)
    elif args.cmd=='audit-verify':sys.exit(0 if audit_verify() else 2)
    elif args.cmd=='audit-rebuild':audit_rebuild()
    elif args.cmd=='git-reconcile':
        try:
            events=kb_audit.load(AUDIT)
            print(json.dumps(git_revisions.reconcile(ROOT,events),indent=2))
        except (kb_audit.AuditError,git_revisions.RevisionError) as exc:
            raise SystemExit('FAIL CLOSED: '+str(exc))
    elif args.cmd=='search':search(args.query)
    elif args.cmd=='doctrine':
        try: print(json.dumps(doctrine(),indent=2))
        except DoctrineError as exc: raise SystemExit('FAIL CLOSED: '+str(exc))
    elif args.cmd=='export':export(args.category,args.output)
    elif args.cmd=='import':import_zip(args.archive)
    elif args.cmd=='status':
        c=db();print(json.dumps({'documents':c.execute('SELECT count(*) FROM documents').fetchone()[0],'events':c.execute('SELECT count(*) FROM events').fetchone()[0],'git':git_info()},indent=2));c.close()
    elif args.cmd=='events':
        c=db();[print(*r,sep=' | ') for r in c.execute('SELECT id,at,action,path,git_head,git_state FROM events ORDER BY id DESC LIMIT 50')];c.close()
if __name__=='__main__':main()
