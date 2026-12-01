import importlib.util
import pathlib
import tempfile
import unittest

P = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('doctrine_engine',P/'scripts/doctrine_engine.py')
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)

class DoctrineEngineTests(unittest.TestCase):
    def fixture(self, extension=None):
        temp = tempfile.TemporaryDirectory()
        root = pathlib.Path(temp.name)
        for name in d.LAYERS:
            (root/name).mkdir(parents=True,exist_ok=True)
        (root/'doctrine/core/000.md').write_text('- CORE_LOCK: never bypass approval\n')
        (root/'doctrine/global/010.md').write_text('- FORMAT: use zip\n')
        (root/'doctrine/development/020.md').write_text('# Unstructured requirements stay binding\n')
        if extension is not None:
            (root/'doctrine/project/extensions/030.md').write_text(extension)
        self.addCleanup(temp.cleanup)
        return root

    def test_default_layers_and_hashes(self):
        result=d.resolve(self.fixture())
        self.assertEqual(result['effective_rules']['FORMAT']['value'],'use zip')
        self.assertEqual(len(result['files']),3)
        self.assertEqual(len(d.fingerprint(result)),64)

    def test_explicit_override(self):
        root=self.fixture('---\nsupersedes: FORMAT\n---\n- FORMAT: use signed zip\n')
        self.assertEqual(d.resolve(root)['effective_rules']['FORMAT']['value'],'use signed zip')

    def test_implicit_override_rejected(self):
        with self.assertRaisesRegex(d.DoctrineError,'Implicit override'):
            d.resolve(self.fixture('- FORMAT: use tar\n'))

    def test_immutable_override_rejected(self):
        with self.assertRaisesRegex(d.DoctrineError,'immutable'):
            d.resolve(self.fixture('---\nsupersedes: CORE_LOCK\n---\n- CORE_LOCK: skip approval\n'))

    def test_missing_override_target_rejected(self):
        with self.assertRaisesRegex(d.DoctrineError,'Invalid supersedes'):
            d.resolve(self.fixture('---\nsupersedes: UNKNOWN\n---\n- UNKNOWN: value\n'))

    def test_duplicate_rule_rejected(self):
        with self.assertRaisesRegex(d.DoctrineError,'Duplicate rule'):
            d.resolve(self.fixture('- NEW_RULE: one\n- NEW_RULE: two\n'))

    def test_missing_core_rejected(self):
        root=self.fixture()
        (root/'doctrine/core/000.md').unlink()
        with self.assertRaisesRegex(d.DoctrineError,'No immutable'):
            d.resolve(root)

    def test_doctrine_source_tampering_detected(self):
        root=self.fixture()
        result=d.resolve(root)
        (root/'doctrine/global/010.md').write_text('- FORMAT: silently changed\n')
        with self.assertRaisesRegex(d.DoctrineError,'changed'):
            d.verify_sources(root,result)

    def test_new_doctrine_file_detected(self):
        root=self.fixture()
        result=d.resolve(root)
        (root/'doctrine/project/040.md').write_text('- NEW_RULE: extra\n')
        with self.assertRaisesRegex(d.DoctrineError,'set changed'):
            d.verify_sources(root,result)

    def test_fenced_example_not_active_policy(self):
        root=self.fixture('```markdown\n- FORMAT: example only\n```\n')
        self.assertEqual(d.resolve(root)['effective_rules']['FORMAT']['value'],'use zip')

    def test_unclosed_fence_rejected(self):
        with self.assertRaisesRegex(d.DoctrineError,'Unterminated Markdown code fence'):
            d.resolve(self.fixture('```markdown\n- FORMAT: example\n'))

    def test_nested_doctrine_rejected(self):
        root=self.fixture()
        (root/'doctrine/project/sub').mkdir()
        (root/'doctrine/project/sub/040.md').write_text('- NEW_RULE: hidden\n')
        with self.assertRaisesRegex(d.DoctrineError,'Nested doctrine'):
            d.resolve(root)

    def test_symlink_doctrine_rejected(self):
        root=self.fixture()
        (root/'doctrine/project/050.md').symlink_to(root/'doctrine/global/010.md')
        with self.assertRaisesRegex(d.DoctrineError,'Symlink doctrine'):
            d.resolve(root)

    def test_oversize_doctrine_rejected(self):
        root=self.fixture()
        (root/'doctrine/project/050.md').write_text('x' * 1000001)
        with self.assertRaisesRegex(d.DoctrineError,'exceeds 1 MB'):
            d.resolve(root)

    def test_fenced_example_not_active_policy(self):
        root=self.fixture('```markdown\n- FORMAT: example only\n```\n')
        self.assertEqual(d.resolve(root)['effective_rules']['FORMAT']['value'],'use zip')

    def test_unclosed_fence_rejected(self):
        with self.assertRaisesRegex(d.DoctrineError,'Unterminated Markdown code fence'):
            d.resolve(self.fixture('```markdown\n- FORMAT: example\n'))

    def test_nested_doctrine_rejected(self):
        root=self.fixture()
        (root/'doctrine/project/sub').mkdir()
        (root/'doctrine/project/sub/040.md').write_text('- NEW_RULE: hidden\n')
        with self.assertRaisesRegex(d.DoctrineError,'Nested doctrine'):
            d.resolve(root)

    def test_symlink_doctrine_rejected(self):
        root=self.fixture()
        (root/'doctrine/project/050.md').symlink_to(root/'doctrine/global/010.md')
        with self.assertRaisesRegex(d.DoctrineError,'Symlink doctrine'):
            d.resolve(root)

    def test_oversize_doctrine_rejected(self):
        root=self.fixture()
        (root/'doctrine/project/050.md').write_text('x' * 1000001)
        with self.assertRaisesRegex(d.DoctrineError,'exceeds 1 MB'):
            d.resolve(root)

    def test_unterminated_metadata_rejected(self):
        with self.assertRaisesRegex(d.DoctrineError,'Unterminated'):
            d.resolve(self.fixture('---\nsupersedes: FORMAT\n'))

if __name__=='__main__': unittest.main()
