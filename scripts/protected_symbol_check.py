#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Scoped object symbol witness, not a linked firmware or global heap proof."""
import argparse, re, subprocess

def check(objects,nm):
    output=subprocess.check_output([nm,'-C',*objects],text=True)
    if 'stufas::ProtectedAppliance::ingest' not in output or 'stufas::decode' not in output:
        raise ValueError('missing protected appliance or decoder')
    if re.search(r'MockAppliance|SerialFrame|operator new|operator delete|\b(?:malloc|calloc|realloc|free|aligned_alloc)\b',output):
        raise ValueError('forbidden symbol in scoped objects')
    print('PASS protected candidate and decoder object symbols; no mock/serial/heap allocation references')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--nm',required=True);p.add_argument('objects',nargs=2);a=p.parse_args();check(a.objects,a.nm)
