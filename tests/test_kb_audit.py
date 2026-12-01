import pathlib, sqlite3, sys, tempfile, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import kb_audit

class AuditTests(unittest.TestCase):
    def test_append_verify_projection_and_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/'audit/events.jsonl'
            events=kb_audit.append(p,[('create','knowledge/requirements/a.md',None,'a'*64)],'f'*40,'uncommitted')
            self.assertEqual(len(kb_audit.load(p)),1)
            self.assertIsNone(events[0]['commit_sha'])
            db=sqlite3.connect(':memory:')
            kb_audit.project(db,events)
            self.assertTrue(kb_audit.verify_projection(db,events))
            db.execute('DELETE FROM audit_journal_events')
            self.assertFalse(kb_audit.verify_projection(db,events))
            kb_audit.project(db,kb_audit.load(p))
            self.assertTrue(kb_audit.verify_projection(db,events))
    def test_detect_modified_journal(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/'events.jsonl'
            kb_audit.append(p,[('create','knowledge/contexts/a.md',None,'b'*64)],'a'*40,'committed')
            self.assertEqual(kb_audit.load(p)[0]['commit_sha'],'a'*40)
            p.write_bytes(p.read_bytes().replace(b'contexts',b'changes!'))
            with self.assertRaises(kb_audit.AuditError):kb_audit.load(p)
    def test_detect_truncated_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/'events.jsonl';p.write_bytes(b'{"event":1}')
            with self.assertRaises(kb_audit.AuditError):kb_audit.load(p)
    def test_chain_and_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/'events.jsonl'
            kb_audit.append(p,[('create','knowledge/contexts/a.md',None,'a'*64)],None,'unversioned')
            events=kb_audit.append(p,[('update','knowledge/contexts/a.md','a'*64,'b'*64)],None,'unversioned')
            self.assertEqual([e['sequence'] for e in events],[1,2])
            self.assertEqual(events[1]['previous_hash'],events[0]['event_hash'])
if __name__=='__main__':unittest.main()
