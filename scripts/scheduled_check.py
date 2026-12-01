# SPDX-License-Identifier: Apache-2.0
"""STF-02-B1 isolated candidate witness; no hardware access."""
import hashlib,json,pathlib,subprocess,tempfile
import protected_check as protected
import compatibility_check as compat
import protocol_check as protocol
ROOT=pathlib.Path(__file__).resolve().parents[1]
SHA='3bf5e594731a92addc757b78cdddce4b35505e3efa6feb741f8ce87e2ebc2183'
def load(path=ROOT/'protocol/4bcp/scheduled-capabilities.json'):
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=SHA: raise ValueError('scheduler contract checksum')
    c=json.loads(data); protected.load()
    if c!={'schema': 'stufas-scheduled-bench-1', 'owner': 'AVR', 'wire_profile': 'mock-serial-v0', 'candidate': 'STF-02-B1', 'protected_capability_sha256': 'd274c36900f9fb1a1e9679ccc3318697bfc2f5626d5ab5c7a21c4a9b66a9cdc3', 'request_capacity': 220, 'response_line_limit': 1024, 'one_outstanding_request': True, 'rx_bytes_per_loop': 1, 'tx_bytes_per_loop': 1, 'interbyte_timeout_ms': 500, 'busy_rx_policy': 'discard-until-500ms-idle-no-ack', 'response_semantics': 'frozen-dispatch-snapshot-not-current-observation', 'tx_complete': 'LF handed to UART (not physical line completion)', 'physical_io': False, 'physical_control_authority': False, 'durable': False, 'module_id': None, 'runtime_watermark_measured': False}: raise ValueError('scheduler contract mismatch')
    return c

def check():
    load(); _,v=protocol.load(); compat.load()
    if protocol.MODULE=='AVR':
        cases=[bytes.fromhex(x['payload_hex']) for x in v]+compat.corpus(v)
        with tempfile.TemporaryDirectory(prefix='stufas-scheduler-') as d:
            exe=pathlib.Path(d)/'witness'
            flags=['g++','-std=gnu++11','-Wall','-Wextra','-Werror','-I'+str(ROOT/'firmware/include'),'-DSERIAL_DEBUG=1','-DDEBUG_WITH_MOCK_OBJECTS=1','-fno-exceptions','-fno-rtti','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-no-pie']
            subprocess.run(flags+[str(ROOT/'firmware/src'/n) for n in ('protocol.cpp','mock.cpp','protected_appliance.cpp','scheduled_mock.cpp')]+[str(ROOT/'firmware/tests/scheduled_vectors.cpp'),'-o',str(exe)],check=True,timeout=90)
            subprocess.run([str(exe)],input=''.join(b.hex()+'\n' for b in cases),text=True,check=True,timeout=90)
            result=subprocess.run(['g++','-std=gnu++11','-I'+str(ROOT/'firmware/include'),'-DSERIAL_DEBUG=0','-DDEBUG_WITH_MOCK_OBJECTS=0','-fsyntax-only',str(ROOT/'firmware/src/scheduled_mock.cpp')],capture_output=True,text=True)
            if result.returncode==0 or 'Scheduled mock requires both debug flags' not in result.stderr: raise ValueError('nondebug gate')
    else:
        print('PASS pinned scheduler capability and no physical authority; existing consumer checks remain separate')
    print('PASS STF-02-B1 scheduler contract; no board access')
if __name__=='__main__': check()
