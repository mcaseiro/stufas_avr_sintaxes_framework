#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline capability contract and scoped candidate state tests."""
import hashlib, json, pathlib, subprocess, tempfile
import compatibility_check as compat
import protocol_check as contract
ROOT=pathlib.Path(__file__).resolve().parents[1]
CAP_SHA='d274c36900f9fb1a1e9679ccc3318697bfc2f5626d5ab5c7a21c4a9b66a9cdc3'
def load(path=ROOT/'protocol/4bcp/protected-capabilities.json'):
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=CAP_SHA: raise ValueError('capability digest mismatch')
    c=json.loads(data); r,v=contract.load()
    expected={'schema':'stufas-protected-candidate-1','owner':'AVR','profile':'mock-serial-v0','registry_sha256':contract.REGISTRY_SHA,'status':'isolated-candidate','physical_io':False,'durable':False,'authorized_for_physical_control':False,'module_id':None,'max_request_bytes':220,'max_targets':3,'max_duration_ms':600000,'sensor_ids':[e['id'] for e in r['entries'] if e['bench_role']=='mock-sensor'],'actuator_ids':[e['id'] for e in r['entries'] if e['bench_role']=='mock-target']}
    if c!=expected: raise ValueError('capability contract mismatch')
    if any(c[k] is not False for k in ('physical_io','durable','authorized_for_physical_control')): raise ValueError('unsafe capability claim')
    for item in v:
        if item['error']==0 and any(o['target'] not in c['actuator_ids'] or o['duration_ms']>c['max_duration_ms'] for o in item['operations']): raise ValueError('golden request outside capabilities')
    return c,v

def check():
    c,v=load(); f=compat.load()
    if contract.MODULE=='AVR':
        cases=[bytes.fromhex(x['payload_hex']) for x in v]+compat.corpus(v)
        with tempfile.TemporaryDirectory(prefix='stufas-protected-') as d:
            p=pathlib.Path(d); sources=[str(ROOT/'firmware/src'/name) for name in ('protocol.cpp','protected_appliance.cpp')]; common=['g++','-std=gnu++11','-Wall','-Wextra','-Werror','-I'+str(ROOT/'firmware/include'),'-fno-exceptions','-fno-rtti','-DSERIAL_DEBUG=0','-DDEBUG_WITH_MOCK_OBJECTS=0']
            # Host harness uses STL; candidate objects are independently audited.
            subprocess.run(common+['-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-no-pie',*sources,str(ROOT/'firmware/tests/protected_vectors.cpp'),'-o',str(p/'witness')],check=True,timeout=60)
            result=subprocess.run([str(p/'witness')],input=''.join(b.hex()+'\n' for b in cases),text=True,capture_output=True,check=True,timeout=60).stdout.splitlines()
            expected=['S '+str(int(s,16)) for s in c['sensor_ids']]
            if result[:4]!=expected or len(result)!=len(cases)+4 or result[4:37]!=['R '+str(x['error']) for x in v]: raise ValueError('protected witness mismatch')
            for source in sources: subprocess.run(common+['-Os','-c',source,'-o',str(p/(pathlib.Path(source).stem+'.o'))],check=True,timeout=60)
            subprocess.run(['python3',str(ROOT/'scripts/protected_symbol_check.py'),'--nm','nm',str(p/'protocol.o'),str(p/'protected_appliance.o')],check=True,timeout=30)
        print(f'PASS protected candidate: {len(cases)} sequential request cases; fixed bindings, copied snapshots, isolation, expiry and rejection state preservation')
    else:
        # Cross-check every successful response fixture against the capability model;
        # actual Java/PHP consumers are separately exercised by protocol-compatibility.
        import base64
        for item in f['responses']:
            if not item['valid']: continue
            o=json.loads(base64.b64decode(item['line_b64']))
            if o['ok']:
                if sorted(x['id'] for x in o['sensors'])!=sorted(int(i,16) for i in c['sensor_ids']) or sorted(x['id'] for x in o['actuators'])!=sorted(int(i,16) for i in c['actuator_ids']) or o['durable'] is not False: raise ValueError('response capability mismatch')
        print('PASS pinned capability projection against accepted request and response fixtures (offline Python contract witness)')
    print('PASS STF-02-A isolated candidate contract; no board or service access')
if __name__=='__main__': check()
