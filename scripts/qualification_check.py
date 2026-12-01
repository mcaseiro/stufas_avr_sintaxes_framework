# SPDX-License-Identifier: Apache-2.0
"""Shared bench-only qualification plan and report checks. No device access."""
import hashlib,json,pathlib
import watermark_check as watermark
ROOT=pathlib.Path(__file__).resolve().parents[1]
SHA='c5095eef21d4f2f56d82fe95d6e9830c096011682c77afcab5150b79d5fcd9eb'
def load(path=ROOT/'protocol/4bcp/qualification-plan.json'):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHA: raise ValueError('qualification plan digest')
    watermark.load()
    return json.loads(raw)
def observation(raw):
    c=load(); r=watermark.parse_report(raw,c['static_sram_bytes'])
    if r['painted_bytes']!=c['expected_painted_bytes'] or not r['changed_suffix_bytes']:
        raise ValueError('inconclusive or unexpected linked diagnostic geometry')
    # This is an observed-distance engineering threshold, not a worst-case stack bound.
    if c['static_sram_bytes']+r['deepest_changed_distance_from_sram_top']>2048:
        raise ValueError('observed static plus changed-byte distance exceeds 2 KiB')
    return r
if __name__=='__main__':
    load();print('PASS pinned STF-02-B2B qualification plan; no hardware results inferred')
