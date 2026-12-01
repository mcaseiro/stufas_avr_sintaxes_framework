# SPDX-License-Identifier: Apache-2.0
"""Pinned diagnostic contract, report syntax and native workload witness."""
import hashlib,json,pathlib,re,subprocess,tempfile
import scheduled_check as scheduled
import protocol_check as protocol
ROOT=pathlib.Path(__file__).resolve().parents[1]
SHA='4e694b93f332c864c9d6f9e0d535c852a4332f65228884f70878b4548a9ba497'
def load(path=ROOT/'protocol/4bcp/watermark-capabilities.json'):
    b=path.read_bytes()
    if hashlib.sha256(b).hexdigest()!=SHA:raise ValueError('diagnostic contract digest')
    c=json.loads(b);scheduled.load()
    if c!={'schema': 'stufas-watermark-diagnostic-1', 'owner': 'AVR', 'candidate': 'STF-02-B2A', 'baseline_evidence_sha256': 'f9bae1e492d5f4c7dc411e04cf5d35675d90518227429dda6397c7a84b201270', 'separate_image': True, 'normal_wire_profile_unchanged': True, 'uart_rx_enabled': False, 'workload_cycles': 128, 'max_request_bytes': 83, 'reserve_bytes_below_live_sp': 64, 'minimum_unchanged_prefix_bytes': 256, 'sentinel': '0xA5 XOR low byte of SRAM address', 'report_profile': 'STUFAS-WM1', 'report_fields': ['painted_bytes_hex', 'unchanged_prefix_bytes_hex', 'completed_cycles_hex', 'timer_ticks_hex', 'pass_0_or_1'], 'runtime_peak_measured': False, 'qualified_global_bound': False, 'physical_control_authority': False, 'upload_authorized': False, 'durable': False, 'module_id': None}:raise ValueError('diagnostic contract drift')
    return c

def parse_report(raw,static_bytes):
    """Offline report shape and arithmetic only; not proof board executed."""
    m=re.fullmatch(rb'STUFAS-WM1 ([0-9A-F]{4}) ([0-9A-F]{4}) ([0-9A-F]{4}) ([0-9A-F]{4}) ([01])\n',raw)
    if not m or type(static_bytes) is not int or not 0<static_bytes<=2048:raise ValueError('report or static budget')
    p,u,c,t=map(lambda x:int(x,16),m.groups()[:4]);ok=m[5]==b'1'
    if not ok or not 256<=u<=p<=8192-static_bytes-64 or c!=128 or not 2<=t<=65535:raise ValueError('diagnostic unsuccessful or inconsistent')
    return {'painted_bytes':p,'unchanged_prefix_bytes':u,'completed_cycles':c,'timer_ticks':t,'changed_suffix_bytes':p-u,'deepest_changed_distance_from_sram_top':8192-static_bytes-u if u<p else None,'qualified_global_bound':False}

def check():
    load()
    if protocol.MODULE=='AVR':
        with tempfile.TemporaryDirectory(prefix='stufas-watermark-') as d:
            exe=pathlib.Path(d)/'witness'
            flags=['g++','-std=gnu++11','-Wall','-Wextra','-Werror','-I'+str(ROOT/'firmware/include'),'-DSERIAL_DEBUG=1','-DDEBUG_WITH_MOCK_OBJECTS=1','-fno-exceptions','-fno-rtti','-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer','-no-pie']
            subprocess.run(flags+[str(ROOT/'firmware/src'/n) for n in ('protocol.cpp','protected_appliance.cpp','scheduled_mock.cpp')]+[str(ROOT/'firmware/tests/watermark_workload.cpp'),'-o',str(exe)],check=True,timeout=90)
            subprocess.run([str(exe)],check=True,timeout=90)
    print('PASS STF-02-B2A diagnostic contract; no hardware, no measured peak')
if __name__=='__main__':check()
