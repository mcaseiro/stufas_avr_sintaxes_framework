# SPDX-License-Identifier: Apache-2.0
"""Explicitly authorized bare-board mock serial acceptance; never a field client."""
import argparse,json,struct,time,sys
from avr_port import select_port
COMMAND=0xFFFF0001; EXECUTE=0xFFFF0013; GET=0xFFFF0021; SET=0xFFFF0801
DEVICE=0xFFFF2001; STATE=0xFFFFF001; DURATION=0xFFFFF002

def u(n): return b'\xce'+struct.pack('>I',n)
def get_data(): return b'\x82'+u(COMMAND)+u(GET)+u(EXECUTE)+b'\xc3'
def set_state(on,duration): return b'\x83'+u(COMMAND)+u(SET)+u(DEVICE)+b'\x82'+u(STATE)+(b'\xc3' if on else b'\xc2')+u(DURATION)+u(duration)+u(EXECUTE)+b'\xc3'
def frame(payload): return b'S4'+struct.pack('>H',len(payload))+payload

# Presentation only: the parsed wire object stays numeric for validation and clients.
ID_FIELDS = frozenset(('id','module_id','device_id','sensor_id','actuator_id','command_id','argument_id','4bcp_id','_4BCP_UUID'))

def human_debug(value, key=None):
    if isinstance(value, dict):
        return {k:human_debug(v,k) for k,v in value.items()}
    if isinstance(value, list):
        return [human_debug(v,key) for v in value]
    if key in ID_FIELDS and type(value) is int and 0xFFFF0000 <= value <= 0xFFFFFFFF:
        return f'0x{value:08X}'
    return value

def run(port,baud,console=False):
    import serial
    started=time.monotonic()
    with serial.Serial(port,baud,timeout=3,write_timeout=3,exclusive=True) as s:
        time.sleep(2.5) # bootloader/reset
        s.reset_input_buffer()
        def receive():
            raw=s.read_until(b'\n',size=1024)
            if not raw.endswith(b'\n'): raise RuntimeError('missing bounded newline response')
            result=json.loads(raw)
            if result.get('profile')!='mock-serial-v0': raise RuntimeError('not expected mock profile')
            print(json.dumps(human_debug(result),sort_keys=True),flush=True)
            return result
        def exchange(payload): s.write(frame(payload));s.flush();return receive()
        def state(result):
            if result.get('ok') is not True or result.get('durable') is not False: raise RuntimeError('unexpected result')
            return [a['on'] for a in result['actuators']]
        def require(condition,label):
            if not condition: raise RuntimeError('FAIL '+label)
            print('PASS '+label,flush=True)
        if console:
            print('Mock console: get | on MILLISECONDS | off | hex HEX_BYTES | quit')
            while True:
                try: parts=input('mock> ').split()
                except (EOFError,KeyboardInterrupt): break
                if not parts: continue
                if parts==['quit']: break
                try:
                    if parts==['get']: payload=get_data()
                    elif parts==['off']: payload=set_state(False,0)
                    elif len(parts)==2 and parts[0]=='on' and 1<=int(parts[1])<=600000: payload=set_state(True,int(parts[1]))
                    elif parts[0]=='hex': payload=bytes.fromhex(''.join(parts[1:]))
                    else: print('Unknown command or duration outside 1..600000 ms');continue
                    if not 1<=len(payload)<=220: print('Payload must be 1..220 bytes');continue
                except (ValueError,OverflowError): print('Invalid argument');continue
                if parts[0]=='get':
                    print(f'TX GET_DATA: 0x{COMMAND:08X}=0x{GET:08X}, 0x{EXECUTE:08X}=true',flush=True)
                elif parts[0] in ('on','off'):
                    print(f'TX SET_ACTUATOR: 0x{COMMAND:08X}=0x{SET:08X}, device=0x{DEVICE:08X}, arguments=0x{STATE:08X}/0x{DURATION:08X}, 0x{EXECUTE:08X}=true',flush=True)
                print("TX 4BCP: "+payload.hex(" ").upper(),flush=True)
                exchange(payload)
            return
        initial=exchange(get_data());require(state(initial)==[False]*3,'initial mock off');require(len(initial['sensors'])==4,'four samples')
        s.write(frame(get_data())[:6]);s.flush();time.sleep(.05);s.write(frame(get_data())[6:]);s.flush();require(state(receive())==[False]*3,'fragmented request')
        require(state(exchange(set_state(True,2000)))==[True,False,False],'set mock on')
        bad=set_state(False,0)[:-1]+b'\xc2';require(exchange(bad).get('ok') is False,'reject false execute');require(state(exchange(get_data()))==[True,False,False],'invalid request no effect')
        time.sleep(2.1);require(state(exchange(get_data()))==[False]*3,'local expiry')
        s.write(b'S4\x00\xdc\x82');s.flush();require(receive().get('error')==7,'partial timeout')
        s.write(b'S4\xff\xff');s.flush();require(receive().get('error')==1,'oversize rejection');time.sleep(.6)
        require(state(exchange(get_data()))==[False]*3,'recover after idle')
        require(state(exchange(set_state(False,0)))==[False]*3,'final mock off')
    print(f'PASS serial bench elapsed={time.monotonic()-started:.3f}s (no sensors, network, SD or physical actuator tested)')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port',default='');p.add_argument('--baud',type=int,default=115200)
    p.add_argument('--approve',choices=['YES'],required=True);p.add_argument('--console',action='store_true')
    a=p.parse_args()
    try:
        if not a.port and not sys.stdin.isatty():
            raise ValueError('Interactive terminal required; otherwise supply PORT explicitly')
        run(select_port(a.port),a.baud,a.console)
    except (OSError,ValueError,RuntimeError,EOFError,KeyboardInterrupt) as exc:
        p.exit(1,f'FAIL serial bench: {exc}\n')
