# SPDX-License-Identifier: Apache-2.0
"""Explicit bare-board qualification of exact reviewed images. No production IO."""
import argparse,hashlib,json,os,pathlib,subprocess,sys,time
from avr_port import select_port,device_path
from avr_serial_bench import get_data,set_state,frame,u
from b2b_review import verified_images
from qualification_check import load,observation
from review_overlay import check
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE='6de5e4050f9a91616ff3f89b1ba9538da68804d2'

def digest(b): return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def git(*a): return subprocess.check_output(['git','-C',str(ROOT),*a],text=True).strip()
def confirm(prompt,phrase):
    need(input(prompt+'\nType '+phrase+' to continue: ').strip()==phrase,'approval not given')
def expected(states):
    sensors=[{'id':i,'temperature_centi_c':t,'humidity_centi_pct':h} for i,t,h in [(0xffff1001,2550,7750),(0xffff1002,-1050,10000),(0xffff1005,2410,8010),(0xffff1006,2490,7900)]]
    obj={'profile':'mock-serial-v0','ok':True,'durable':False,'sensors':sensors,'actuators':[{'id':0xffff2001+i,'on':on,'duration_ms':ms} for i,(on,ms) in enumerate(states)]}
    return json.dumps(obj,separators=(',',':')).encode()+b'\n'
def error(code): return b'{"profile":"mock-serial-v0","ok":false,"error":'+str(code).encode()+b'}\n'
def max_set(on,duration):
    from avr_serial_bench import COMMAND,SET,EXECUTE,DEVICE,STATE,DURATION
    return b'\x85'+u(COMMAND)+u(SET)+b''.join(u(DEVICE+i)+b'\x82'+u(STATE)+(b'\xc3' if on else b'\xc2')+u(DURATION)+u(duration) for i in range(3))+u(EXECUTE)+b'\xc3'

def read_line(s,limit,seconds):
    """Absolute monotonic deadline with serial timeout set to 0.1 s."""
    end=time.monotonic()+seconds;out=bytearray()
    while len(out)<limit and time.monotonic()<end:
        b=s.read(1)
        if b:
            out.extend(b)
            if b==b"\n": break
    return bytes(out)

def serial_suite(s,record, sleep=time.sleep):
    """Bounded request/response exchanges; never pipeline. Exact raw JSON oracle."""
    def send(b):
        print('TX',b.hex().upper(),flush=True);need(s.write(b)==len(b),'short serial write');s.flush();return b
    def response(label,want):
        raw=read_line(s,1024,4);record(label,raw)
        need(raw==want,'response mismatch: '+label);print('PASS '+label,flush=True)
    def exchange(label,payload,want): send(frame(payload));response(label,want)
    off=[(False,0)]*3;on=[(True,3000),(False,0),(False,0)];expired=[(False,3000),(False,0),(False,0)]
    exchange('initial-off',get_data(),expected(off))
    packet=frame(get_data());send(packet[:6]);sleep(.05);send(packet[6:]);response('fragmented-get',expected(off))
    exchange('set-on',set_state(True,3000),expected(on))
    exchange('reject-false-execute',set_state(False,0)[:-1]+b'\xc2',error(2))
    exchange('preserve-active-state',get_data(),expected(on));sleep(3.1)
    exchange('local-expiry-duration-retained',get_data(),expected(expired))
    send(b'S4\x00\xdc\x82');response('partial-timeout',error(7))
    send(b'S4\xff\xff');response('oversize',error(1));sleep(.65)
    exchange('idle-recovery',get_data(),expected(expired))
    payload=max_set(True,600000);need(len(payload)==83,'maximum SET shape')
    exchange('maximum-three-target-set',payload,expected([(True,600000)]*3))
    exchange('all-off',max_set(False,0),expected(off))
    for i in range(20): exchange('repeat-get-%02d'%(i+1),get_data(),expected(off))
    exchange('final-off',max_set(False,0),expected(off))

def run(a):
    need(sys.stdin.isatty(),'interactive terminal required')
    need(git('rev-parse','HEAD')==BASE and git('rev-parse','origin/main')==BASE,'wrong B2A base')
    manifest=check(ROOT);need(manifest['milestone']=='STF-02-B2B','reviewed B2B overlay required')
    need(not git('diff','--cached','--name-only'),'hardware qualification before staging')
    manifest_sha=digest((ROOT/'CC_OVERLAY_MANIFEST.json').read_bytes())
    dh,sh=verified_images(a.diagnostic,a.scheduled)
    import serial
    out=a.output.resolve();need(out.is_dir() and not out.is_relative_to(ROOT) and not any(out.iterdir()),'new empty external evidence directory required')
    (out/'diagnostic.hex').write_bytes(dh);(out/'scheduled.hex').write_bytes(sh)
    c=load();start=time.monotonic();runs=[];responses=[]
    port=select_port(a.port);node=device_path(port);st=node.stat();identity=(st.st_rdev,st.st_ino)
    def guard():
        n=device_path(port);x=n.stat();need(n==node and (x.st_rdev,x.st_ino)==identity,'selected device changed')
    def flash(name,hexdata):
        guard();p=out/(name+'.hex');need(p.read_bytes()==hexdata,'image drift')
        confirm('Isolated ATmega2560 only, USB connected, all shields/loads/actuators disconnected. Flash '+name+' SHA256 '+digest(hexdata),'FLASH '+name.upper())
        guard();t=time.monotonic()
        # avrdude default verification remains enabled; no -F/-V, fuse or EEPROM writes.
        subprocess.run(['avrdude','-p','m2560','-c','wiring','-P',port,'-b','115200','-D','-U',f'flash:w:{p}:i'],check=True,timeout=120)
        print(f'ELAPSED flash {name} {time.monotonic()-t:.3f} seconds',flush=True)
    print('Bare-board only. A failure stops the sequence; no automatic recovery flashing.',flush=True)
    print('pyserial',serial.__version__,'port',port,'node',node,flush=True)
    need(__import__('shutil').which('avrdude') is not None,'avrdude unavailable')
    flash('diagnostic',dh);guard()
    with serial.Serial(port,115200,timeout=.1,write_timeout=3,exclusive=True) as s:
        # Opening USB serial can reset the board. Drain the possible startup report
        # before manual RESET trials; do not count it as an observation.
        initial=read_line(s,64,12);(out/'startup-unscored.bin').write_bytes(initial)
        print('Unscored startup bytes',repr(initial),flush=True)
        time.sleep(.3)
        need(not s.read(1),'unexpected additional diagnostic startup bytes')
        for i in range(3):
            guard();s.reset_input_buffer()
            input(f'Run {i+1}/3: press and release physical RESET on the bare board, then press Enter here: ')
            t=time.monotonic();raw=read_line(s,64,12);(out/f'diagnostic-{i+1}.bin').write_bytes(raw)
            r=observation(raw);runs.append(r);print(raw.decode('ascii').rstrip());print(json.dumps(r,sort_keys=True));print(f'ELAPSED report read {time.monotonic()-t:.3f} seconds (not workload time)',flush=True)
            time.sleep(.3);need(not s.read(1),'unexpected extra diagnostic bytes')
    flash('scheduled',sh);guard()
    with serial.Serial(port,115200,timeout=.1,write_timeout=3,exclusive=True) as s:
        time.sleep(3);s.reset_input_buffer()
        def record(label,raw):
            (out/(label+'.bin')).write_bytes(raw);responses.append({'label':label,'sha256':digest(raw)})
            print(label,repr(raw),flush=True)
        t=time.monotonic();serial_suite(s,record);print(f'ELAPSED serial suite {time.monotonic()-t:.3f} seconds',flush=True)
    guard();need(git('rev-parse','HEAD')==BASE and digest((ROOT/'CC_OVERLAY_MANIFEST.json').read_bytes())==manifest_sha,'source changed during bench');check(ROOT)
    receipt={'schema':'stufas-b2b-local-observations-1','base':BASE,'manifest_sha256':manifest_sha,'plan_sha256':digest((ROOT/'protocol/4bcp/qualification-plan.json').read_bytes()),'diagnostic_archive_sha256':c['diagnostic_archive_sha256'],'scheduled_archive_sha256':c['scheduled_archive_sha256'],'diagnostic_hex_sha256':digest(dh),'scheduled_hex_sha256':digest(sh),'diagnostic_runs':runs,'normal_responses':responses,'elapsed_seconds':time.monotonic()-start,'final_image':'scheduled','qualified_global_bound':False,'physical_control_authority':False,'durable':False}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('PASS STF-02-B2B BARE BOARD OBSERVATIONS; pending independent evidence review',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--diagnostic',type=pathlib.Path,required=True);p.add_argument('--scheduled',type=pathlib.Path,required=True);p.add_argument('--port',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    try: run(a)
    except (ValueError,OSError,EOFError,RuntimeError,ImportError,KeyboardInterrupt,subprocess.SubprocessError) as e:
        print('FAIL B2B:',e,file=sys.stderr,flush=True);sys.exit(1)
