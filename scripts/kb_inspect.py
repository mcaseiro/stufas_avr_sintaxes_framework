#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Inspect standalone CC-KEP 0.1.0 export profile without importing."""
import json,sys,zipfile,stat
from pathlib import PurePosixPath,Path
from workflow import need,digest
from cc import CATEGORIES
PROMPTS={'prompts/WEB_IMPORT.md','prompts/WEB_BOOTSTRAP.md'}
def inspect(path):
    with zipfile.ZipFile(path) as z:
        infos=z.infolist();names=[i.filename for i in infos];need(len(names)==len(set(names)) and len(names)<=503,'duplicates/too many entries')
        need(sum(i.file_size for i in infos)<=30_000_000,'archive too large')
        for i in infos:
            p=PurePosixPath(i.filename);need(str(p)==i.filename and not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and not i.is_dir() and stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG) and i.file_size<=2_000_000,'unsafe entry')
        m=json.loads(z.read('manifest.json'));need(m.get('protocol')=='CC-KEP' and m.get('protocol_version')=='0.1.0','wrong protocol');docs=m['documents'];need(isinstance(docs,list) and 0<len(docs)<=500,'bad document inventory');seen=set()
        for e in docs:
            n=e['path'];p=PurePosixPath(n);need(len(p.parts)>=3 and p.parts[0]=='knowledge' and p.parts[1] in CATEGORIES and p.suffix=='.md' and n not in seen,'bad document path');seen.add(n);b=z.read(n);b.decode('utf-8');need(len(b)==e['bytes'] and digest(b)==e['sha256'],'document checksum mismatch: '+n)
        need(set(names)==seen|PROMPTS|{'manifest.json'},'unexpected archive entries');need(z.testzip() is None,'CRC failure')
        return m
if __name__=='__main__':
    try:
        m=inspect(Path(sys.argv[1]));print('PASS standalone CC-KEP inspection:',len(m['documents']),'documents; no import')
    except (ValueError,KeyError,OSError,TypeError,zipfile.BadZipFile) as e:sys.exit('FAIL inspect: '+str(e))
