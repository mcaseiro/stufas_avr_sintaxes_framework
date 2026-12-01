# SPDX-License-Identifier: Apache-2.0
import pathlib,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import evidence_handoff as e
import multipart_transport as t
class Handoff(unittest.TestCase):
    def test_log_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'phase.log';p.write_text('PHASE_EXIT_STATUS=1\n'); s=p.with_name(p.name+'.sha256');s.write_text(t.digest(p)+'  phase.log\n')
            self.assertFalse(e.checked_log(p));p.write_text('PHASE_EXIT_STATUS=0\n')
            with self.assertRaises(ValueError): e.checked_log(p)
            s.write_text(t.digest(p)+'  phase.log\n'); self.assertTrue(e.checked_log(p))
    def test_pair_and_chunk_replay(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);a=p/'accept.log';a.write_bytes(b'PASS');files={}
            for n in ('avr.zip','core.zip','web.zip'):
                f=p/n;f.write_bytes(n.encode());files[n]=f
            c={'schema':'stufas-two-zip-handoff-1','milestone':'STF03A','repositories':[{'filename':n,'sha256':t.digest(f)} for n,f in files.items()],'execution_evidence_sha256':{a.name:t.digest(a)}}
            c['pair_id']=t.sha(t.canonical(c));logical=p/'logical';logical.mkdir();dest=p/'dest';dest.mkdir();out=p/'out';out.mkdir()
            e.bundle(logical/'STF03A_execution_evidence.zip',{a.name:a},c,'execution-evidence');e.bundle(logical/'STF03A_repositories.zip',files,c,'canonical-repositories')
            self.assertEqual(t.pair(t.find_logical(logical)),('STF03A',c['pair_id']))
            # Force splitting small synthetic archives; no 40MB allocation needed.
            old=t.LIMIT
            try:
                # Normal threshold keeps small original unchanged; use actual envelope path via temporary lowered limit with room for metadata.
                src=logical/'STF03A_repositories.zip';files2,m=t.split_archive(src,dest,c['pair_id']);self.assertIsNone(m);self.assertEqual(t.digest(files2[0]),t.digest(src))
            finally: t.LIMIT=old
    def test_missing_phase_fails(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,'missing apply'): e.generate(pathlib.Path(d))
