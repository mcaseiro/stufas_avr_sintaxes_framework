# SPDX-License-Identifier: Apache-2.0
import argparse,re,subprocess

def check(path,nm):
    s=subprocess.check_output([nm,'-C',str(path)],text=True)
    if 'stufas::ScheduledMock::next_byte' not in s or 'stufas::ProtectedAppliance::ingest' not in s:
        raise ValueError('missing scheduler or protected decoder')
    if re.search(r'MockAppliance|SerialFrame|operator new|operator delete|\b(?:malloc|calloc|realloc|free|aligned_alloc|__brkval|__malloc_heap_start)\b',s):
        raise ValueError('forbidden heap or legacy mock symbol')
    print('PASS scheduled linked symbol exclusion (not global memory safety proof)')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--nm',required=True);p.add_argument('path');a=p.parse_args();check(a.path,a.nm)
