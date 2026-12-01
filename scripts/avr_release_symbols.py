# SPDX-License-Identifier: Apache-2.0
import argparse, subprocess, re
p=argparse.ArgumentParser();p.add_argument('object');p.add_argument('--nm',required=True);a=p.parse_args()
output=subprocess.check_output([a.nm,'-C',a.object],text=True)
if 'stufas::decode' not in output: raise SystemExit('FAIL missing decoder')
if re.search(r'MockAppliance|SerialFrame|operator new|operator delete|\b(?:malloc|calloc|realloc|free)\b',output): raise SystemExit('FAIL forbidden symbol')
print('PASS decoder object symbol check; no mock/serial/heap allocation symbols')
