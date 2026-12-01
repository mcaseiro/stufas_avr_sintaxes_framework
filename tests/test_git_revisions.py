import hashlib
import json
import pathlib
import subprocess
import tempfile
import unittest
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
from git_revisions import reconcile, RevisionError

class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        subprocess.run(['git','init','-q',str(self.root)],check=True)
        subprocess.run(['git','-C',str(self.root),'config','user.name','Test'],check=True)
        subprocess.run(['git','-C',str(self.root),'config','user.email','test@example.com'],check=True)
        self.path = self.root/'knowledge'/'contexts'/'FIRST.md'
        self.path.parent.mkdir(parents=True)
        self.path.write_text('one\n')
        subprocess.run(['git','-C',str(self.root),'add','.'],check=True)
        subprocess.run(['git','-C',str(self.root),'commit','-qm','first'],check=True)
    def event(self, data):
        return {'sequence':1,'event_id':'event-1','document':'knowledge/contexts/FIRST.md',
                'new_sha256':hashlib.sha256(data).hexdigest()}
    def test_matches_actual_committed_blob(self):
        report=reconcile(self.root,[self.event(b'one\n')])
        self.assertEqual(report['events'][0]['status'],'content_found')
        self.assertEqual(len(report['events'][0]['commit']),40)
    def test_uncommitted_content_not_attributed(self):
        self.path.write_text('two\n')
        self.assertEqual(reconcile(self.root,[self.event(b'two\n')])['events'][0]['status'],'content_not_found')
    def test_missing_content_not_attributed(self):
        self.assertIsNone(reconcile(self.root,[self.event(b'other')])['events'][0]['commit'])
    def test_reject_traversal(self):
        e=self.event(b'one\n');e['document']='knowledge/../.git/config'
        with self.assertRaises(RevisionError):reconcile(self.root,[e])
    def test_deletion_is_explicitly_unresolved(self):
        e=self.event(b'one\n');e['new_sha256']=None
        self.assertEqual(reconcile(self.root,[e])['events'][0]['status'],'deletion_not_reconciled')
    def test_no_side_effects(self):
        before=subprocess.check_output(['git','status','--porcelain'],cwd=self.root)
        reconcile(self.root,[self.event(b'one\n')])
        self.assertEqual(before,subprocess.check_output(['git','status','--porcelain'],cwd=self.root))
if __name__=='__main__':unittest.main()
