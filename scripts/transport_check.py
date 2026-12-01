# SPDX-License-Identifier: Apache-2.0
"""Pinned transport reference witness, offline only."""
import hashlib,json,pathlib
import transport_reference as t
ROOT=pathlib.Path(__file__).resolve().parents[1]
SHA='a239eb60de39539e7654e1f51e1d645efa0038a2b54c135a0d9c3cd0b5107992'
def load():
    raw=(ROOT/'protocol/4bcp/transport-v1.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHA: raise ValueError('transport contract digest')
    if hashlib.sha256((ROOT/'protocol/4bcp/registry.json').read_bytes()).digest()!=t.REGISTRY: raise ValueError('registry digest')
    return json.loads(raw)
if __name__=='__main__':
    c=load();f=c['fixture']; wire=t.encode(t.Frame(t.REQUEST,1,bytes.fromhex(f['body_hex'])),bytes.fromhex(f['test_session_hex']),bytes.fromhex(f['test_key_hex']))
    if wire.hex()!=f['wire_hex']: raise ValueError('golden wire mismatch')
    print('PASS STF-03-A bounded offline authenticated envelope reference; no transport I/O or authority')
