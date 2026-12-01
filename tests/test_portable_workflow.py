import contextlib,io,json,os,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import workflow as w,review_overlay as o,cc,kb_audit,kb_inspect
class Workflow(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=Path(self.tmp.name);self.r=self.d/'repo';self.r.mkdir();self.git('init','-b','main');self.git('config','user.email','test@example.invalid');self.git('config','user.name','Fixture');(self.r/'task.md').write_text('write only result.md');(self.r/'context.md').write_text('context');(self.r/'policy.json').write_text(json.dumps({'format':'CC-CANDIDATE-POLICY-1','milestone':'CC-TEST','task':'task.md','allowed_paths':['result.md'],'required_paths':['result.md'],'context_paths':['context.md'],'preflight':[['true']],'exchange':{'export_argv':[sys.executable,'-c','import zipfile,sys;z=zipfile.ZipFile(sys.argv[1],"w");z.writestr("fixture","ok");z.close()','{baseline}'],'inspect_argv':[sys.executable,'-c','import zipfile,sys;assert zipfile.ZipFile(sys.argv[1]).testzip() is None','{baseline}']},'acceptance':{'kind':'no_external','reason':'Synthetic test fixture with no external gate.'}}));self.git('add','.');self.git('commit','-m','base');self.base=self.git('rev-parse','HEAD').strip();self.git('update-ref','refs/remotes/origin/main',self.base)
    def git(self,*a):return subprocess.check_output(['git','-C',str(self.r),*a],text=True,stderr=subprocess.STDOUT)
    def test_policy_and_inventory(self):
        c,_=w.policy(self.r,'policy.json',self.base);self.assertEqual(w.context_map(self.r,c,self.base)[0]['sha256'],w.sha(self.r/'context.md'))
        (self.r/'result.md').write_text('result');self.assertEqual(set(w.inventory(self.r,self.base,c)),{'result.md'});(self.r/'extra').write_text('bad');self.assertRaises(ValueError,w.inventory,self.r,self.base,c)
    def test_path_rejections(self):
        for s in ('../file','/absolute','.git/config','.env','.env.production','x/vendor/a','x\\y','a//b'):self.assertRaises(ValueError,w.rel,s)
        (self.r/'result.md').symlink_to(self.r/'context.md');c,_=w.policy(self.r,'policy.json',self.base);self.assertRaises(ValueError,w.inventory,self.r,self.base,c)
    def test_overlay_roundtrip(self):
        (self.r/'result.md').write_text('reviewed');z=self.d/'overlay.zip';m=o.build(self.r,self.base,'CC-TEST',{'result.md'},z)
        with zipfile.ZipFile(z) as f:f.extractall(self.r)
        o.check(self.r);o.check(self.r,True);self.assertEqual(set(self.git('diff','--cached','--name-only').splitlines()),{'result.md',o.MANIFEST});self.git('commit','-m','accepted');self.git('update-ref','refs/remotes/origin/main',self.git('rev-parse','HEAD').strip());o.check(self.r)
    def test_overlay_extra_or_tamper(self):
        (self.r/'result.md').write_text('reviewed');z=self.d/'overlay.zip';o.build(self.r,self.base,'CC-TEST',{'result.md'},z)
        with zipfile.ZipFile(z) as f:f.extractall(self.r)
        (self.r/'result.md').write_text('changed');self.assertRaises(ValueError,o.check,self.r)
    def test_candidate_roundtrip_fake_cli(self):
        # No actual model/API invocation. A fixture subprocess exercises transport and timing.
        bindir=self.d/'bin';bindir.mkdir();cli=bindir/'codex';cli.write_text('#!'+sys.executable+'\nimport sys,json,pathlib\nif "--version" in sys.argv: print("codex-fixture");sys.exit(0)\nsys.stdin.read();pathlib.Path("result.md").write_text("candidate")\npathlib.Path(sys.argv[sys.argv.index("--output-last-message")+1]).write_text("NEXT: Web review")\nprint(json.dumps({"type":"thread.started","thread_id":"synthetic"}))\nprint(json.dumps({"type":"turn.completed","usage":{"input_tokens":1}}))\n');cli.chmod(0o700);out=self.d/'run'
        with patch.dict(os.environ,{'PATH':str(bindir)+':'+os.environ['PATH']}):w.start(self.r,out,self.base,'policy.json',None);w.export(self.r,out,self.base,'policy.json',None)
        self.assertTrue((out/'candidate-for-web.zip').exists());self.assertEqual(self.git('status','--porcelain'),'');self.assertFalse((self.r/'result.md').exists());self.assertRaises(ValueError,w.export,self.r,out,self.base,'policy.json',None)
    def test_external_evidence(self):
        e=self.d/'evidence.json';e.write_text('{}');c={'acceptance':{'kind':'external','sha256':w.sha(e),'verify_argv':['true','{evidence}']}};self.assertEqual(w.external(self.r,c,e),e);e.write_text('bad');self.assertRaises(ValueError,w.external,self.r,c,e)
class Hydration(unittest.TestCase):
    def test_cache_loss_no_duplicate_and_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);kb=root/'knowledge';f=kb/'contexts/a.md';f.parent.mkdir(parents=True);f.write_text('a');a=root/'audit/events.jsonl';kb_audit.append(a,[('create','knowledge/contexts/a.md',None,cc.sha(f.read_bytes()))],'a'*40,'uncommitted');before=a.read_bytes()
            with patch.multiple(cc,ROOT=root,KB=kb,RUNTIME=root/'runtime',AUDIT=a),patch.object(cc,'git_info',return_value=('a'*40,'uncommitted')):
                cc.hydrate();self.assertTrue(cc.verify());cc.scan();self.assertEqual(a.read_bytes(),before);f.write_text('changed');self.assertRaises(SystemExit,cc.hydrate)
    def test_inspection_extra_entry(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'a.zip';name='knowledge/contexts/a.md';b=b'example';m={'protocol':'CC-KEP','protocol_version':'0.1.0','documents':[{'path':name,'sha256':w.digest(b),'bytes':len(b)}]}
            with zipfile.ZipFile(p,'w') as z:
                z.writestr(name,b);z.writestr('manifest.json',json.dumps(m));[z.writestr(x,'prompt') for x in kb_inspect.PROMPTS]
            self.assertEqual(kb_inspect.inspect(p),m)
            with zipfile.ZipFile(p,'a') as z:z.writestr('extra','bad')
            self.assertRaises(ValueError,kb_inspect.inspect,p)
