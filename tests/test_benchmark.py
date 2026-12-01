# SPDX-License-Identifier: Apache-2.0
import contextlib,io,json,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import benchmark as b

class Benchmark(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);self.p=Path(d.name)
    def test_gnu_prerequisite_actual(self):
        self.assertRegex(b.gnu_time_version(),r'(?i)GNU\s+time')
    def test_gnu_prerequisite_missing(self):
        with patch.object(b,'GNU_TIME',self.p/'missing'):
            with self.assertRaisesRegex(ValueError,'apt-get install time'):b.gnu_time_version()
    def test_gnu_prerequisite_non_executable(self):
        p=self.p/'not-executable';p.write_text('test');p.chmod(0o600)
        with patch.object(b,'GNU_TIME',p):
            with self.assertRaisesRegex(ValueError,'GNU /usr/bin/time required'):b.gnu_time_version()
    def test_gnu_prerequisite_wrong_implementation(self):
        from subprocess import CompletedProcess
        with patch.object(b.subprocess,'run',return_value=CompletedProcess([],0,'BusyBox time\n','')):
            with self.assertRaisesRegex(ValueError,'GNU time implementation'):b.gnu_time_version()
    def test_real_gnu_time_and_failed_exit(self):
        from subprocess import run
        p=self.p/'gnu.txt';r=run(b.gnu_command([sys.executable,'-c','import time;time.sleep(.08);raise SystemExit(7)'],p));self.assertEqual(r.returncode,7);self.assertGreaterEqual(b.gnu_seconds(p),.07)
        self.assertRaises(ValueError,b.gnu_command,['true'],p)
    def test_web_boundaries(self):
        p=self.p/'web.json'
        with patch.object(b,'clock',side_effect=[1000000000,2500000000]),patch.object(b,'boot',return_value='same'),contextlib.redirect_stdout(io.StringIO()):
            b.start_web(p,'CC-04-A','web_review','turn-1');r=b.stop_web(p)
        self.assertEqual(r['elapsed_seconds'],1.5);self.assertEqual(r['source'],'developer_web_turn_monotonic')
        with patch.object(b,'boot',return_value='other'):self.assertRaises(ValueError,b.stop_web,p)
    def test_local_failed_record(self):
        p=self.p/'failed.json'
        with contextlib.redirect_stdout(io.StringIO()):rc=b.run_local(p,'CC-04-A','local_acceptance','test',[sys.executable,'-c','raise SystemExit(9)'])
        r=json.loads(p.read_text());self.assertEqual((rc,r['status'],r['exit_code']),(9,'failed',9));self.assertNotIn('command',r)
    def test_dupe_and_missing(self):
        r=dict(format=b.FORMAT,milestone='CC-04-A',phase='web_review',attempt='x',elapsed_seconds=1.2,source='test',scope='test',status='observed');self.assertRaises(ValueError,b.summary,[r,r])
        out=io.StringIO()
        with contextlib.redirect_stdout(out):b.report([r])
        self.assertIn('unknown',out.getvalue());self.assertIn('1.200',out.getvalue())
    def test_invalid_duration(self):
        for x in (float('nan'),-1,True,float('inf')):
            r=dict(format=b.FORMAT,milestone='CC-04-A',phase='web_review',attempt='x',elapsed_seconds=x,source='test',scope='test',status='observed');self.assertRaises(ValueError,b.validate_record,r)
    def test_codex_split(self):
        m=dict(git_head='a'*40,elapsed_seconds=5.2,exit_code=0,turn_completed_event=True,codex_gnu_time_seconds=5.2,codex_preparation_seconds=2,candidate_postcheck_seconds=1)
        r=b.codex_records(m,'CC-04-A','run1');self.assertEqual([x['phase'] for x in r],['codex_implementation','codex_preparation','codex_postcheck']);self.assertEqual(sum(x['elapsed_seconds'] for x in r),8.2)
        m['interrupted']=True;self.assertEqual(b.codex_record(m,'CC-04-A','run2')['status'],'failed')
    def test_no_inside_repository_record(self):self.assertRaises(ValueError,b.safe_record,b.ROOT/'benchmark.json')
    def test_exclusive_witness(self):
        p=self.p/'record.json';b.save(p,{'x':1});self.assertRaises(FileExistsError,b.save,p,{'x':2});self.assertEqual(json.loads(p.read_text()),{'x':1})
    def test_localized_witness(self):
        p=self.p/'time';p.write_text('1,25\n');self.assertEqual(b.gnu_seconds(p),1.25);p.write_text('nonsense');self.assertRaises(ValueError,b.gnu_seconds,p)
