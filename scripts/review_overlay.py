#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Manifest-bound full-file delivery; no automatic apply, commit or push."""
import argparse,json,re,subprocess,sys,zipfile
from pathlib import Path
from workflow import need,verify,git,names,sha,safe,rel,digest,txt
MANIFEST='CC_OVERLAY_MANIFEST.json'
FORMAT='CC-REVIEWED-OVERLAY-1'
def delta(root):return names(git(root,'diff','--name-only','HEAD','-z'))|names(git(root,'ls-files','--others','--exclude-standard','-z'))
def filemap(root,paths):
    result={}
    for s in sorted(paths):
        p=safe(root,s);need(p.is_file() and not p.stat().st_mode&0o111,'nonregular/executable '+s);b=p.read_bytes();need(len(b)<=2_000_000 and b'\0' not in b,'unsupported file '+s);b.decode('utf-8');result[s]={'sha256':digest(b),'bytes':len(b)}
    return result
def manifest(root,base,milestone,paths):
    verify(root,base,False);need(re.fullmatch('[A-Z0-9][A-Z0-9_-]{0,63}',milestone),'invalid milestone');need(paths and MANIFEST not in paths and delta(root)==paths and not git(root,'diff','--cached','--name-only','-z'),'exact unstaged delta required');need(not git(root,'diff','--diff-filter=D','--name-only','HEAD','-z'),'no deletions');git(root,'diff','--check')
    return {'format':FORMAT,'base_commit':base,'milestone':milestone,'files':filemap(root,paths),'tracked_paths':sorted(names(git(root,'ls-files','-z'))|paths|{MANIFEST})}
def check(root,stage=False):
    m=json.loads(safe(root,MANIFEST).read_text());need(m['format']==FORMAT and set(m)=={'format','base_commit','milestone','files','tracked_paths'},'bad manifest');paths=set(m['files'])|{MANIFEST};need(MANIFEST not in m['files'],'self hash forbidden');need(filemap(root,set(m['files']))==m['files'],'payload checksum mismatch')
    head=txt(root,'rev-parse','HEAD');base=m['base_commit'];verify(root,head,False)
    if head==base:
        need(delta(root)==paths,'unexpected/missing paths: '+str(sorted(delta(root)^paths)))
        need(names(git(root,'ls-files','-z'))|paths==set(m['tracked_paths']),'inventory mismatch')
        staged=names(git(root,'diff','--cached','--name-only','-z'));need(not staged or staged==paths,'unexpected staged paths')
        if staged:
            for name in paths:need(git(root,'show',':'+name)==safe(root,name).read_bytes(),'index/worktree mismatch: '+name)
        if stage:
            need(not staged,'index already staged');subprocess.run(['git','-C',str(root),'add','--',*sorted(paths)],check=True);need(names(git(root,'diff','--cached','--name-only','-z'))==paths,'stage mismatch')
            for name in paths:need(git(root,'show',':'+name)==safe(root,name).read_bytes(),'index/worktree mismatch: '+name)
        print('PASS',len(paths),'exact overlay paths', 'staged' if stage or staged else 'applied')
    else:
        need(not stage,'already committed');verify(root,head);need(txt(root,'rev-parse','HEAD^')==base,'not direct successor');need(names(git(root,'diff','--name-only','-z',base,head))==paths and names(git(root,'ls-files','-z'))==set(m['tracked_paths']),'committed delta/inventory mismatch');print('PASS reviewed overlay committed',head)
    return m
def build(root,base,milestone,paths,output):
    need(not output.exists() and output.parent.is_dir() and not output.is_relative_to(root),'new external ZIP required');m=manifest(root,base,milestone,paths)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr(MANIFEST,json.dumps(m,indent=2)+'\n')
        for s,v in m['files'].items():
            b=safe(root,s).read_bytes();need(digest(b)==v['sha256'],'changed during build');z.writestr(s,b)
    with zipfile.ZipFile(output) as z:need(z.testzip() is None,'ZIP CRC failure')
    print('PASS reviewed full-file ZIP',output,sha(output));return m

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['build','verify','stage']);p.add_argument('--project',required=True);p.add_argument('--base');p.add_argument('--milestone');p.add_argument('--paths');p.add_argument('--output');p.add_argument('--approve',default='NO');a=p.parse_args()
    try:
        root=Path(a.project).resolve()
        if a.mode=='verify':check(root);return
        need(a.approve=='YES','explicit approval required')
        if a.mode=='stage':check(root,True);return
        need(a.paths and a.output and a.base and a.milestone,'paths, output, milestone, base required');p=Path(a.paths).resolve();need(not p.is_relative_to(root),'external reviewed allowlist required');paths=json.loads(p.read_text());need(isinstance(paths,list) and len(paths)==len(set(paths)),'invalid paths');[rel(x) for x in paths];build(root,a.base,a.milestone,set(paths),Path(a.output).resolve())
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as e:sys.exit('FAIL overlay: '+str(e))
if __name__=='__main__':main()
