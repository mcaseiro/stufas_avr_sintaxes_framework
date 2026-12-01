# SPDX-License-Identifier: Apache-2.0
import hashlib, hmac, json, pathlib, struct, sys, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import transport_reference as t
import transport_check as check

SESSION=bytes(range(1,17)); KEY=bytes(range(1,33)); BODY=bytes.fromhex('82CEFFFF0001CEFFFF0021CEFFFF0013C3')

def reader(kind=t.REQUEST): return t.Reader(SESSION,KEY,kind)
def wire(body=BODY,seq=1,kind=t.REQUEST): return t.encode(t.Frame(kind,seq,body),SESSION,KEY)
def feed(r,b,now=0): return [f for x in b if (f:=r.feed(x,now)) is not None]

class Transport(unittest.TestCase):
    def test_contract(self): check.load()
    def test_known_wire(self):
        raw=wire(); self.assertEqual(raw.hex(),check.load()['fixture']['wire_hex']); self.assertEqual(t.HEADER.size,64)
        self.assertEqual(feed(reader(),raw),[t.Frame(t.REQUEST,1,BODY)])
    def test_all_splits_and_coalescing(self):
        raw=wire()
        for i in range(len(raw)+1):
            r=reader(); self.assertEqual(feed(r,raw[:i],0)+feed(r,raw[i:],1),[t.Frame(t.REQUEST,1,BODY)])
        self.assertEqual([x.sequence for x in feed(reader(),raw+wire(seq=2))],[1,2])
    def test_all_byte_mutations(self):
        raw=wire()
        for i in range(len(raw)):
            for mask in (1,128,255):
                r=reader(); b=bytearray(raw); b[i]^=mask
                # A changed length may defer rejection until deadline, but never emits a frame.
                try:
                    self.assertEqual(feed(r,b),[]); r.tick(500)
                except t.TransportError: pass
                self.assertTrue(r.closed)
    def test_bounds(self):
        for k,n in t.MAX_BODY.items():
            self.assertEqual(len(wire(bytes(n),kind=k)),64+n+32)
            self.assertEqual(len(feed(reader(k),wire(bytes(n),kind=k))[0].body),n)
            for body in (b'',bytes(n+1)):
                with self.assertRaises(t.TransportError): wire(body,kind=k)
        for seq in (0,-1,2**32,True):
            with self.assertRaises(t.TransportError): wire(seq=seq)
    def test_wrong_direction_key_session(self):
        for r in (reader(t.RESPONSE),t.Reader(SESSION,bytes(32-1)+b'x',t.REQUEST),t.Reader(b'z'*16,KEY,t.REQUEST)):
            with self.assertRaises(t.TransportError): feed(r,wire())
            self.assertTrue(r.closed)
    def test_deadline_and_clock(self):
        r=reader(); r.feed(83,0); r.tick(499)
        with self.assertRaises(t.TransportError): r.tick(500)
        r=reader()
        for now in (0,400,800,1200,1600): r.feed(83,now)
        with self.assertRaises(t.TransportError): r.feed(83,2000)
        r=reader();r.tick(1)
        with self.assertRaises(t.TransportError): r.tick(0)
    def test_prefixes_never_emit(self):
        raw=wire()
        for i in range(1,len(raw)):
            r=reader();self.assertEqual(feed(r,raw[:i]),[])
            with self.assertRaises(t.TransportError): r.tick(500)
    def test_sequence_correlation_and_replay(self):
        a=t.Exchange(); req=t.Frame(t.REQUEST,1,BODY); resp=t.Frame(t.RESPONSE,1,b'x')
        a.request(req);a.response(resp); self.assertEqual(a.next_sequence,2)
        with self.assertRaises(t.TransportError): a.request(req)
        a=t.Exchange();a.request(req)
        with self.assertRaises(t.TransportError): a.response(t.Frame(t.RESPONSE,2,b'x'))
        a=t.Exchange();a.request(req)
        with self.assertRaises(t.TransportError): a.request(req)
    def test_sequence_exhaustion_and_reset(self):
        a=t.Exchange();a.next_sequence=t.MAX_SEQUENCE;a.request(t.Frame(t.REQUEST,t.MAX_SEQUENCE,BODY));a.response(t.Frame(t.RESPONSE,t.MAX_SEQUENCE,b'x'));self.assertTrue(a.closed)
        a=t.Exchange();a.invalidate()
        with self.assertRaises(t.TransportError): a.request(t.Frame(t.REQUEST,1,BODY))
    def test_authentic_but_invalid_payload_not_authority(self):
        self.assertEqual(feed(reader(),wire(b'\xff'))[0].body,b'\xff')
        self.assertFalse(check.load()['physical_control_authority'])

if __name__=='__main__': unittest.main()
