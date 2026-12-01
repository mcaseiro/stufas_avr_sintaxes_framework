#!/usr/bin/env python3
"""Initial import integrity and explicit manifest staging; no application execution."""
import argparse, hashlib, json, pathlib, stat, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
MAN=ROOT/'INITIAL_IMPORT_MANIFEST.json'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(condition,message):
    if not condition:raise SystemExit('FAIL CLOSED: '+message)
def verify():
    m=json.loads(MAN.read_text()); files=m['files']; expected=set(files)|{MAN.name}
    for name,entry in files.items():
        rel=pathlib.PurePosixPath(name)
        require(str(rel)==name and not rel.is_absolute() and '..' not in rel.parts and '\\' not in name,'unsafe path '+name)
        p=ROOT/name
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT),'missing/unsafe '+name)
        require(p.stat().st_size==entry['bytes'] and digest(p)==entry['sha256'],'hash/size mismatch '+name)
        require(bool(p.stat().st_mode & stat.S_IXUSR)==entry['executable'],'mode mismatch '+name)
    # Ignore only generated infrastructure caches, never a new file under legacy.
    actual=set()
    for p in ROOT.rglob('*'):
        rel=p.relative_to(ROOT)
        if rel.parts[0]=='.git' or (rel.parts[0]=='runtime' and rel.as_posix()!='runtime/.gitkeep') or ('__pycache__' in rel.parts and rel.parts[0] in ('scripts','tests')):continue
        require(not p.is_symlink(),'unexpected symlink '+str(rel))
        if p.is_file():actual.add(rel.as_posix())
    require(actual==expected,'unexpected/missing file inventory: '+str(sorted(actual^expected)))
    print(f'PASS initial import: {len(files)} hashed files plus manifest; no application execution')
    return sorted(expected)
def git(*args,**kw):return subprocess.run(['git','-C',str(ROOT),*args],check=True,**kw)
def stage(paths):
    require((ROOT/'.git').is_dir(),'initialize this repository first')
    # Never operate on an existing published checkout.
    require(subprocess.run(['git','-C',str(ROOT),'rev-parse','--verify','HEAD'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode!=0,'HEAD already exists; initial staging only')
    require(not git('ls-files','-z',stdout=subprocess.PIPE).stdout,'index already populated; inspect manually')
    # Highest-precedence local attributes prevent nested historical text/eol/filter conversion.
    attrs=ROOT/'.git/info/attributes'
    require(not attrs.exists() or not attrs.read_bytes().strip(),'existing local attributes; review manually')
    attrs.write_text('* -text -eol -filter -ident -working-tree-encoding\n')
    git('-c','core.autocrlf=false','--literal-pathspecs','add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b'\0'.join(x.encode() for x in paths)+b'\0')
    staged=set(git('ls-files','-z',stdout=subprocess.PIPE).stdout.decode().strip('\0').split('\0'))
    require(staged==set(paths),'staged inventory mismatch')
    # Confirm actual Git blobs, not only filenames. Batch avoids thousands of processes.
    index=git('ls-files','--stage','-z',stdout=subprocess.PIPE).stdout.decode().strip('\0').split('\0')
    for entry in index:
        meta,name=entry.split('\t',1);mode,oid,stage_num=meta.split()
        data=(ROOT/name).read_bytes(); blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        if len(oid)==64:blob=hashlib.sha256(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        require(oid==blob and stage_num=='0' and mode==('100755' if (ROOT/name).stat().st_mode & stat.S_IXUSR else '100644'),'Git blob/mode changed '+name)
    print('PASS staged exact initial import inventory and blob bytes; no commit or push performed')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',action='store_true');p.add_argument('--approve',default='NO');a=p.parse_args();paths=verify()
    if a.stage:
        require(a.approve=='YES','explicit --approve YES required');stage(paths)
