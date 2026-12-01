#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline cross-language compatibility; no serial/network/database I/O."""
import base64, hashlib, json, pathlib, subprocess, tempfile
import protocol_check as contract
ROOT=pathlib.Path(__file__).resolve().parents[1]
MODULE=contract.MODULE
FIXTURE_SHA='b75d41db037cc855b3e894dad7de00ef94ea29b3d3b7e0f5f599df0f73ab191e'

def digest(data): return hashlib.sha256(data).hexdigest()
def load(path=ROOT/'protocol/4bcp/compatibility.json'):
    data=path.read_bytes()
    if digest(data)!=FIXTURE_SHA: raise ValueError('compatibility digest mismatch')
    f=json.loads(data)
    if (f['schema'],f['profile'],f['registry_sha256'],f['vectors_sha256'])!=('stufas-4bcp-compatibility-1','mock-serial-v0',contract.REGISTRY_SHA,contract.VECTORS_SHA): raise ValueError('compatibility identity mismatch')
    return f

def corpus(vectors):
    out=[]
    for v in vectors:
        if v['error']: continue
        p=bytes.fromhex(v['payload_hex'])
        out.extend(p[:i] for i in range(len(p)))
        for i in range(len(p)):
            for mask in (1,128,255): out.append(p[:i]+bytes([p[i]^mask])+p[i+1:])
    p=bytes.fromhex(next(v['payload_hex'] for v in vectors if v['name']=='on_uint8'))
    for i in range(len(p)):
        for b in range(256):
            if b!=p[i]: out.append(p[:i]+bytes([b])+p[i+1:])
    for i in range(2048):
        seed=i.to_bytes(4,'big'); n=int.from_bytes(hashlib.sha256(seed).digest()[:2],'big')%222
        out.append(b''.join(hashlib.sha256(seed+j.to_bytes(2,'big')).digest() for j in range(7))[:n])
    return out

def frame_input(scenarios):
    return ''.join('reset\n'+''.join(f"{s['op']} {s['time']}"+(f" {s['hex']}" if s['op']=='feed' else '')+'\n' for s in sc['steps']) for sc in scenarios)

def frame_rows(scenarios,key):
    return ''.join('RESET\n'+''.join(str(e['step'])+'\t'+e[key].rstrip('\n')+'\n' for e in sc['expected']) for sc in scenarios)

def display_row(item):
    if not item['valid']: return 'REJECT'
    obj=json.loads(base64.b64decode(item['line_b64']))
    if obj['ok']:
        for x in obj['sensors']+obj['actuators']: x['id']=f"0x{x['id']:08X}"
    return json.dumps(obj,separators=(',',':'))

def run(cmd,data=None):
    return subprocess.run(cmd,input=data,text=True,stdout=subprocess.PIPE,check=True,timeout=90).stdout

def compile_cpp(p,source,mock=False):
    exe=p/source.removesuffix('.cpp')
    cmd=['g++','-std=gnu++11','-Wall','-Wextra','-Werror','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-no-pie','-I'+str(ROOT/'firmware/include'),str(ROOT/'firmware/src/protocol.cpp')]
    if mock: cmd+=['-DSERIAL_DEBUG=1','-DDEBUG_WITH_MOCK_OBJECTS=1',str(ROOT/'firmware/src/mock.cpp')]
    run(cmd+[str(ROOT/'firmware/tests'/source),'-o',str(exe)])
    return [str(exe)]

def check():
    _,vectors=contract.load(); f=load(); cases=corpus(vectors)
    if len(cases)!=f['corpus']['count']: raise ValueError('corpus count')
    with tempfile.TemporaryDirectory(prefix='stufas-compat-') as temp:
        p=pathlib.Path(temp)
        if MODULE in ('AVR','CORE'):
            if MODULE=='AVR':
                decoder=compile_cpp(p,'protocol_vectors.cpp'); frames=compile_cpp(p,'frame_vectors.cpp',True); key='response'
            else:
                run(['javac','-Xlint:all','-Werror','-d',str(p)]+[str(ROOT/'protocol/4bcp'/name) for name in ('BoundedDecoder.java','MockFrameReader.java','CompatibilityWitness.java')])
                decoder=['java','-cp',str(p),'CompatibilityWitness','decode']; frames=decoder[:-1]+['frame']; key='decoder'
            golden=run(decoder,'\n'.join(v['payload_hex'] for v in vectors)+'\n')
            if golden.splitlines()!=contract.rows(vectors): raise ValueError('golden decoder mismatch')
            result=run(decoder,''.join(b.hex()+'\n' for b in cases))
            if len(result.splitlines())!=len(cases) or digest(result.encode())!=f['corpus']['result_sha256']: raise ValueError('differential corpus mismatch')
            actual=run(frames,frame_input(f['scenarios'])); expected=frame_rows(f['scenarios'],key)
            if actual!=expected:
                for i,(a,b) in enumerate(zip(actual.splitlines(),expected.splitlines())):
                    if a!=b: raise ValueError(f'frame mismatch at event {i}: {a!r} != {b!r}')
                raise ValueError('frame event count mismatch')
            print(f'PASS {MODULE}: {len(vectors)} golden requests; {len(cases)} differential corpus cases; {len(f["scenarios"])} framing scenarios / {sum(len(s["expected"]) for s in f["scenarios"])} exact events')
        elif MODULE=='WEB':
            items=f['responses']; actual=run(['php',str(ROOT/'protocol/4bcp/response_witness.php')],''.join(r['line_b64']+'\n' for r in items))
            if actual.splitlines()!=[display_row(r) for r in items]:
                for i,(a,b) in enumerate(zip(actual.splitlines(),map(display_row,items))):
                    if a!=b: raise ValueError(f'response mismatch: {items[i]["name"]}: {a!r} != {b!r}')
                raise ValueError('response result count mismatch')
            print(f'PASS WEB: {sum(r["valid"] for r in items)} accepted / {sum(not r["valid"] for r in items)} rejected raw response fixtures; hexadecimal display')
        else: raise ValueError('module')
    print('PASS pinned STF-01-B compatibility; offline only')
if __name__=='__main__': check()
