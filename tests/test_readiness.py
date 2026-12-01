import importlib.util
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch

ROOT=pathlib.Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(ROOT/'scripts'))
import cc

class ReadinessTests(unittest.TestCase):
    def test_missing_bootstrap_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(cc,'RUNTIME',pathlib.Path(tmp)), patch.object(cc,'verify',return_value=True), patch.object(cc,'doctrine',return_value={'files':[],'effective_rules':{}}), patch.object(cc,'git_info',return_value=('abc','committed')), patch.object(cc,'docs',return_value=iter(())):
                self.assertFalse(cc.readiness())

    def test_stale_git_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            resolved={'files':[],'effective_rules':{}}
            manifest={'protocol':'CC-KEP','version':'0.1.0','doctrine_fingerprint':cc.doctrine_fingerprint(resolved),'git_head':'old','git_state':'committed','kb_documents':[]}
            (pathlib.Path(tmp)/'bootstrap.json').write_text(json.dumps(manifest))
            with patch.object(cc,'RUNTIME',pathlib.Path(tmp)), patch.object(cc,'verify',return_value=True), patch.object(cc,'doctrine',return_value=resolved), patch.object(cc,'verify_sources',return_value=True), patch.object(cc,'git_info',return_value=('new','committed')), patch.object(cc,'docs',return_value=iter(())):
                self.assertFalse(cc.readiness())

if __name__=='__main__': unittest.main()
