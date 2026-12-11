import tempfile
import unittest
from pathlib import Path
import gemini_registry as r


class RegistryTests(unittest.TestCase):
    def test_import_validate_tamper_and_resync(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/'src', Path(d)/'dst'
            for root, names in ((src, r.NAMES), (dst, (r.WRAPPER,))):
                for name in names:
                    folder = root/'skills'/name
                    folder.mkdir(parents=True)
                    (folder/'SKILL.md').write_text(f'---\nname: {name}\ndescription: Fixture\n---\nTest\n')
            (src/'LICENSE').write_text('Apache License\nVersion 2.0\n')
            r.import_tree(src, 'a'*40, dst)
            self.assertEqual(r.validate(dst)['revision'], 'a'*40)
            r.import_tree(src, 'b'*40, dst)
            self.assertEqual(r.validate(dst)['revision'], 'b'*40)
            (dst/'skills'/r.NAMES[0]/'SKILL.md').write_text('modified')
            with self.assertRaises(ValueError):
                r.validate(dst)
            with self.assertRaises(ValueError):
                r.import_tree(src, 'c'*40, dst)

    def test_registry_lock_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            external = root / 'external.json'
            external.write_text('{}')
            (root / r.LOCK).symlink_to(external)
            with self.assertRaisesRegex(ValueError, 'Invalid registry lock file'):
                r.validate(root)

    def test_license_parent_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            external = root / 'external'
            external.mkdir()
            (root / 'licenses').symlink_to(external, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'Symlink licenses directory'):
                r.validate(root)

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'link').symlink_to('/dev/null')
            with self.assertRaises(ValueError):
                r.hashes(root)


if __name__ == '__main__':
    unittest.main()
