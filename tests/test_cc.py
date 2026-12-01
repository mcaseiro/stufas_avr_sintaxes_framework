import importlib.util, pathlib, tempfile, unittest, zipfile, json
P=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('cc',P/'scripts/cc.py');cc=importlib.util.module_from_spec(spec);spec.loader.exec_module(cc)
class TestCC(unittest.TestCase):
 def test_sha(self): self.assertEqual(cc.sha(b'abc'),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')
 def test_doctrine_order(self):
  d=cc.doctrine(); self.assertTrue(d['files']); self.assertTrue(d['files'][0]['path'].startswith('doctrine/core/'))
 def test_categories(self): self.assertIn('requirements',cc.CATEGORIES)
 def test_protocol_spec(self): self.assertTrue((P/'protocol/CC-KEP.md').exists())
 def test_fts(self):
  with tempfile.TemporaryDirectory() as t:
   c=__import__('sqlite3').connect(':memory:');c.executescript(cc.SCHEMA);c.execute('INSERT INTO documents_fts(path,content) VALUES(?,?)',('knowledge/test.md','supplier refunds'));self.assertEqual(c.execute('SELECT path FROM documents_fts WHERE documents_fts MATCH ?',('refunds',)).fetchone()[0],'knowledge/test.md')
if __name__=='__main__':unittest.main()
