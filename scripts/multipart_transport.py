#!/usr/bin/env python3
"""Byte-preserving transport for STUFAS two-logical-ZIP handoffs. Standard library only."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import zipfile

LIMIT = 40_000_000  # exclusive decimal byte limit, including envelope
PAYLOAD = 39_000_000
SCHEMA = 'stufas-multipart-transport-1'
ROLES = {'execution_evidence': 'execution-evidence', 'repositories': 'canonical-repositories'}
HEX = re.compile(r'[0-9a-f]{64}\Z')
TAG = re.compile(r'STF[0-9A-Z]+\Z')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def safe_name(n):
    return isinstance(n, str) and re.fullmatch(r'[A-Za-z0-9_.-]+', n) is not None and n not in {'.','..'}


def zip_manifest(p):
    require(p.is_file() and not p.is_symlink(), f'not a regular archive: {p}')
    with zipfile.ZipFile(p) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) and all(safe_name(n) for n in names), 'invalid bundle inventory')
        require(z.testzip() is None, f'CRC failure: {p.name}')
        raw = z.read('BUNDLE_MANIFEST.json'); m = json.loads(raw)
        require(m['schema'] == 'stufas-two-zip-handoff-1', 'unsupported logical bundle schema')
        require(TAG.fullmatch(m['milestone']), 'invalid milestone')
        common = {k:v for k,v in m.items() if k not in {'role','payload_sha256','pair_id'}}
        require(sha(canonical(common)) == m['pair_id'], 'pair identifier mismatch')
        hashes = m['payload_sha256']
        require(set(names) == set(hashes) | {'BUNDLE_MANIFEST.json','SHA256SUMS.txt'}, 'payload inventory mismatch')
        for n,h in hashes.items():
            require(HEX.fullmatch(h), 'invalid member hash')
            with z.open(n) as f:
                require(hashlib.file_digest(f,'sha256').hexdigest() == h, f'payload mismatch: {n}')
        sums = ''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items())) + f'{sha(raw)}  BUNDLE_MANIFEST.json\n'
        require(z.read('SHA256SUMS.txt') == sums.encode(), 'checksum list mismatch')
        return m


def pair(paths):
    require(len(paths)==2, 'exactly two logical archives required')
    items = {k:zip_manifest(p) for k,p in paths.items()}
    a,b = items['execution_evidence'],items['repositories']
    for k,m in items.items():
        require(m['role']==ROLES[k] and paths[k].name==f'{m["milestone"]}_{k}.zip', 'role or filename mismatch')
    require({k:v for k,v in a.items() if k not in {'role','payload_sha256'}} == {k:v for k,v in b.items() if k not in {'role','payload_sha256'}}, 'mixed handoff pair')
    require(len(b['repositories'])==3 and {r['filename']:r['sha256'] for r in b['repositories']}==b['payload_sha256'], 'repository inventory mismatch')
    require(all(a['payload_sha256'].get(n)==h for n,h in a['execution_evidence_sha256'].items()), 'execution inventory mismatch')
    return a['milestone'], a['pair_id']


def part_name(original, i, total):
    return f'{original[:-4]}.part{i:04d}-of-{total:04d}.zip'


def prompt(m):
    return (f'Reconstruct {m["original_name"]} from all {len(m["parts"])} multipart ZIP envelopes. '
            'Verify CRC, identical TRANSPORT_MANIFEST.json, part order, length and SHA-256 of each chunk.bin; '
            'concatenate only chunk.bin bytes in ascending index (not the ZIP envelope bytes). '
            f'Expected original: {m["original_bytes"]} bytes, SHA-256 {m["original_sha256"]}. '
            f'PAIR_ID={m["pair_id"]}. Verify reconstructed ZIP CRC and logical bundle manifest; '
            'then verify the matching evidence/repository pair before any project work. Reject missing, duplicate, mixed or corrupt parts.\n')


def split_archive(src, dest, pair_id, payload=PAYLOAD):
    require(0 < payload <= PAYLOAD, 'invalid chunk limit')
    size = src.stat().st_size
    if size < LIMIT:
        out=dest/src.name; shutil.copyfile(src,out)
        require(digest(src)==digest(out), 'copy mismatch')
        return [out], None
    total=(size+payload-1)//payload
    require(2<=total<=9999, 'unsupported part count')
    records=[]
    with src.open('rb') as f:
        for i in range(1,total+1):
            b=f.read(payload)
            require(bool(b), 'unexpected EOF')
            records.append({'index':i,'filename':part_name(src.name,i,total),'bytes':len(b),'sha256':sha(b)})
        require(not f.read(1), 'source grew during split')
    m={'schema':SCHEMA,'pair_id':pair_id,'original_name':src.name,'original_bytes':size,
       'original_sha256':digest(src),'parts':records}
    raw=canonical(m)+b'\n'; p=prompt(m).encode(); files=[]
    with src.open('rb') as f:
        for rec in records:
            b=f.read(rec['bytes']); require(len(b)==rec['bytes'] and sha(b)==rec['sha256'], 'source changed during split')
            out=dest/rec['filename']
            with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_STORED) as z:
                z.writestr('TRANSPORT_MANIFEST.json',raw)
                z.writestr('PART_INDEX.txt',str(rec['index'])+'\n')
                z.writestr('RECONSTRUCTION_PROMPT.txt',p)
                z.writestr('chunk.bin',b)
            require(out.stat().st_size<LIMIT, f'envelope exceeds attachment cap: {out.name}')
            files.append(out)
        require(not f.read(1), 'source grew during split')
    return files,m


def envelope(p):
    require(p.is_file() and not p.is_symlink() and p.stat().st_size<LIMIT, 'invalid transport attachment')
    with zipfile.ZipFile(p) as z:
        require(len(z.namelist())==4 and set(z.namelist())=={'TRANSPORT_MANIFEST.json','PART_INDEX.txt','RECONSTRUCTION_PROMPT.txt','chunk.bin'}, 'unexpected part inventory')
        require(all(i.compress_type==zipfile.ZIP_STORED and i.file_size<LIMIT for i in z.infolist()), 'invalid part encoding')
        require(z.testzip() is None, f'part CRC mismatch: {p.name}')
        raw=z.read('TRANSPORT_MANIFEST.json'); m=json.loads(raw)
        require(raw==canonical(m)+b'\n' and m['schema']==SCHEMA, 'invalid transport manifest')
        require(HEX.fullmatch(m['pair_id']) and HEX.fullmatch(m['original_sha256']), 'invalid transport hashes')
        require(safe_name(m['original_name']) and re.fullmatch(r'STF[0-9A-Z]+_(repositories|execution_evidence)\.zip',m['original_name']), 'invalid original name')
        rows=m['parts']; require(2<=len(rows)<=9999,'invalid part count')
        for i,r in enumerate(rows,1):
            require(r['index']==i and r['filename']==part_name(m['original_name'],i,len(rows)) and type(r['bytes']) is int and 0<r['bytes']<=PAYLOAD and HEX.fullmatch(r['sha256']), 'invalid part record')
        require(sum(r['bytes'] for r in rows)==m['original_bytes'], 'invalid total length')
        idx=int(z.read('PART_INDEX.txt')); require(1<=idx<=len(rows), 'invalid part index'); r=rows[idx-1]
        require(p.name==r['filename'], 'part filename/index mismatch')
        require(z.read('RECONSTRUCTION_PROMPT.txt')==prompt(m).encode(), 'prompt mismatch')
        b=z.read('chunk.bin'); require(len(b)==r['bytes'] and sha(b)==r['sha256'], f'chunk mismatch: {p.name}')
        return m,idx,b


def reconstruct_group(files, dest):
    require(bool(files), 'missing parts')
    m,_,_=envelope(files[0]); names={p.name:p for p in files}
    require(len(names)==len(files) and set(names)=={r['filename'] for r in m['parts']}, 'missing, extra or duplicate part')
    out=dest/m['original_name']
    with out.open('xb') as f:
        for r in m['parts']:
            other,idx,b=envelope(names[r['filename']]); require(other==m and idx==r['index'], 'mixed manifests or order'); f.write(b)
    require(out.stat().st_size==m['original_bytes'] and digest(out)==m['original_sha256'], 'reconstructed original mismatch')
    logical=zip_manifest(out); require(logical['pair_id']==m['pair_id'], 'reconstructed pair mismatch')
    return out


def find_logical(directory):
    result={}
    for k in ROLES:
        files=list(directory.glob(f'STF*_{k}.zip')); require(len(files)==1,f'expected one logical {k} ZIP'); result[k]=files[0]
    return result


def generate(directory, parent):
    paths=find_logical(directory); tag,pid=pair(paths)
    dest=Path(tempfile.mkdtemp(prefix=f'{tag}_multipart_',dir=parent)); out=dest/'upload'; out.mkdir()
    # Do not publish partial output: build in temp location then atomically rename upload folder.
    out.rmdir()
    with tempfile.TemporaryDirectory(prefix='.transport-',dir=dest) as work:
        tmp=Path(work); package=tmp/'parts'; package.mkdir(); replay=tmp/'replay'; replay.mkdir()
        replayed={}; prompts=[]
        for k,p in paths.items():
            files,m=split_archive(p,package,pid)
            replayed[k]=reconstruct_group(files,replay) if m else files[0]
            require(digest(replayed[k])==digest(p),'roundtrip differs')
            if m: prompts.append(prompt(m))
        require(pair(replayed)==(tag,pid),'roundtrip pair mismatch')
        package.rename(out)
    print(f'PAIR_ID={pid}')
    print(f'UPLOAD DIRECTORY: {out}')
    for f in sorted(out.iterdir()):
        print(f'{digest(f)}  {f.name} ({f.stat().st_size} bytes)')
    print('RECONSTRUCTION PROMPT:')
    print(''.join(prompts) if prompts else 'Both original logical ZIPs fit the attachment cap. Verify matching pair and hashes.')
    print('PASS two logical ZIPs; every attachment < 40000000 bytes; exact roundtrip verified')
    return out


def reconstruct(directory,parent):
    files=sorted(directory.glob('*.zip')); require(bool(files),'no ZIP attachments')
    originals={}; groups={}
    for p in files:
        require(p.is_file() and not p.is_symlink() and p.stat().st_size<LIMIT, 'attachment exceeds limit or is not regular')
        with zipfile.ZipFile(p) as z: is_part='TRANSPORT_MANIFEST.json' in z.namelist()
        if is_part:
            m,_,_=envelope(p); groups.setdefault(m['original_name'],[]).append(p)
        else:
            zip_manifest(p); require(p.name not in originals,'duplicate original'); originals[p.name]=p
    require(not set(originals)&set(groups), 'original and parts supplied together')
    dest=Path(tempfile.mkdtemp(prefix='STUFAS_reconstructed_',dir=parent))
    with tempfile.TemporaryDirectory(prefix='.reconstruct-',dir=dest) as work:
        tmp=Path(work); logical=tmp/'logical'; logical.mkdir()
        for n,p in originals.items(): shutil.copyfile(p,logical/n)
        for n,parts in groups.items(): reconstruct_group(parts,logical)
        paths=find_logical(logical); require(set(logical.iterdir())==set(paths.values()),'unexpected logical archive')
        tag,pid=pair(paths); logical.rename(dest/'two-zips')
    print(f'PAIR_ID={pid}\nRECONSTRUCTED DIRECTORY: {dest / "two-zips"}')
    print('PASS two logical ZIPs reconstructed and verified')
    return dest/'two-zips'


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('mode',choices=['generate-evidence','reconstruct']); p.add_argument('--source-dir',type=Path,required=True); p.add_argument('--output-parent',type=Path,default=Path.home()/'Downloads'); a=p.parse_args()
    os.umask(0o077); root=Path.home()/'STUFAS-evidence'; root.mkdir(exist_ok=True,parents=True); run=Path(tempfile.mkdtemp(prefix='multipart-',dir=root)); log=run/'STUFAS_multipart.log'; start=time.monotonic(); rc=1
    with log.open('x',encoding='utf-8') as f, contextlib.redirect_stdout(f),contextlib.redirect_stderr(f):
        try:
            (generate if a.mode=='generate-evidence' else reconstruct)(a.source_dir,a.output_parent); rc=0
        except (Exception,KeyboardInterrupt) as exc: print(f'FAIL {type(exc).__name__}: {exc}')
        finally: print(f'ELAPSED phase {time.monotonic()-start:.6f} seconds\nPHASE_EXIT_STATUS={rc}')
    log.with_suffix('.log.sha256').write_text(f'{digest(log)}  {log.name}\n')
    print(f'Log: {log}'); print(log.read_text(),end=''); return rc

if __name__=='__main__': sys.exit(main())
