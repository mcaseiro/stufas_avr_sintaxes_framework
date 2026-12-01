#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline, hash-pinned STF-01-A consumer witness. No devices or network."""
import hashlib, json, pathlib, re, subprocess, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
REGISTRY_SHA = 'd57f9ce94fec0c6eb8306a9a1d2ba39aa60ab1fb8d8d0877a73ef263b083008e'
VECTORS_SHA = '9f643abb5333f9ec14a708db4e87d8eafe3a69f995e804676fae7959d83f89ce'
MODULE = 'AVR'
DIR = ROOT / 'protocol/4bcp'
def require(value, message):
    if not value:
        raise ValueError(message)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def load(directory=DIR):
    raw = [(directory / n).read_bytes() for n in ('registry.json','vectors.json')]
    require([sha(x) for x in raw] == [REGISTRY_SHA,VECTORS_SHA], 'registry/vector digest mismatch')
    r,v = map(json.loads,raw)
    require(r['owner']=='AVR' and r['profile']==v['profile']=='mock-serial-v0' and v['registry_sha256']==REGISTRY_SHA,'contract identity')
    ids=[e['id'] for e in r['entries']]
    require(len(ids)==len(set(ids))==28 and all(re.fullmatch(r'0xFFFF[0-9A-F]{4}',x) for x in ids),'registry identities')
    require(len(v['vectors'])==len({x['name'] for x in v['vectors']})==33,'vector identity')
    for source in r['sources']:
        if source['module']==MODULE:
            require(sha((ROOT/source['path']).read_bytes())==source['sha256'],'archived source changed')
    return r,v['vectors']
def rows(vectors):
    result=[]
    for v in vectors:
        require(re.fullmatch(r'(?:[0-9A-F]{2})*',v['payload_hex']) is not None,'malformed fixture hex')
        result.append(str(v['error'])+' '+str(int(v['command'],16) if v['command'] else 0)+' '+str(len(v['operations']))+''.join(f" {int(o['target'],16)-0xFFFF2001},{int(o['on'])},{o['duration_ms']}" for o in v['operations']))
    return result
def java_rows(registry,vectors):
    lines=['ID\t'+e['id'] for e in registry['entries']]
    for v in vectors:
        if v['error']==0:
            ops=';'.join(','.join([o['target'],str(int(o['on'])),str(o['duration_ms']),str(o['encoding_bytes']),str(int(o['reverse_args']))]) for o in v['operations'])
            lines.append('\t'.join(['PACKET',v['command'],ops,v['payload_hex']]))
    return '\n'.join(lines)+'\n'
def check():
    registry,vectors=load()
    with tempfile.TemporaryDirectory(prefix='stufas-4bcp-') as tmp:
        p=pathlib.Path(tmp)
        if MODULE=='AVR':
            exe=p/'vectors'
            subprocess.run(['g++','-std=gnu++11','-Wall','-Wextra','-Werror','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-no-pie','-I'+str(ROOT/'firmware/include'),str(ROOT/'firmware/src/protocol.cpp'),str(ROOT/'firmware/tests/protocol_vectors.cpp'),'-o',str(exe)],check=True,timeout=60)
            result=subprocess.run([str(exe)],input='\n'.join(v['payload_hex'] for v in vectors)+'\n',text=True,capture_output=True,check=True,timeout=30)
            require(result.stdout.splitlines()==rows(vectors),'actual decoder results differ: '+result.stdout)
            print('PASS actual C++ decoder: 33 vectors, exact errors and typed intentions, ASan/UBSan')
        elif MODULE=='CORE':
            f=p/'vectors.tsv'; f.write_text(java_rows(registry,vectors))
            subprocess.run(['javac','-d',str(p),str(ROOT/'protocol/4bcp/ProtocolWitness.java')],check=True,timeout=60)
            subprocess.run(['java','-cp',str(p),'ProtocolWitness',str(f)],check=True,timeout=30)
        elif MODULE=='WEB':
            subprocess.run(['php',str(ROOT/'protocol/4bcp/registry_witness.php'),str(DIR/'registry.json')],check=True,timeout=30)
        else:
            raise ValueError('unknown module')
    print('PASS pinned STF-01-A registry and vector bundle; offline only')
if __name__=='__main__':
    check()
