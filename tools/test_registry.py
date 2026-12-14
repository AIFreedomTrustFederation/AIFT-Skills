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
            tampered = dst/'skills'/r.NAMES[0]/'SKILL.md'
            tampered.write_text(tampered.read_text() + 'modified\n')
            with self.assertRaisesRegex(ValueError, 'Integrity mismatch'):
                r.validate(dst)
            with self.assertRaisesRegex(ValueError, 'Integrity mismatch'):
                r.import_tree(src, 'c'*40, dst)

    def test_oversized_notice_preserves_existing_import(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/'src', Path(d)/'dst'
            for root, names in ((src, r.NAMES), (dst, (r.WRAPPER,))):
                for name in names:
                    folder = root/'skills'/name
                    folder.mkdir(parents=True)
                    (folder/'SKILL.md').write_text(f'---\nname: {name}\ndescription: Fixture\n---\nTest\n')
            (src/'LICENSE').write_text('Apache License\nVersion 2.0\n')
            (src/'NOTICE').write_text('original notice')
            r.import_tree(src, 'a'*40, dst)
            before = r.hashes(dst)
            with (src/'NOTICE').open('wb') as notice:
                notice.truncate(8 * 1024 * 1024 + 1)
            with self.assertRaisesRegex(ValueError, 'File exceeds 8 MiB'):
                r.import_tree(src, 'b'*40, dst)
            self.assertEqual(r.hashes(dst), before)
            self.assertEqual(r.validate(dst)['revision'], 'a'*40)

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

    def test_import_rejects_dangling_lock_before_writes(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/'src', Path(d)/'dst'
            src.mkdir()
            dst.mkdir()
            outside = Path(d)/'missing.json'
            (dst/r.LOCK).symlink_to(outside)
            with self.assertRaisesRegex(ValueError, 'Symlink registry lock file'):
                r.import_tree(src, 'a'*40, dst)
            self.assertFalse(outside.exists())
            self.assertEqual(list(dst.iterdir()), [dst/r.LOCK])

    def test_import_rejects_upstream_skills_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst, outside = (Path(d)/name for name in ('src', 'dst', 'outside'))
            for folder in (src, dst, outside):
                folder.mkdir()
            (src/'skills').symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'Symlink upstream skills directory'):
                r.import_tree(src, 'a'*40, dst)
            self.assertEqual(list(dst.iterdir()), [])

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'link').symlink_to('/dev/null')
            with self.assertRaises(ValueError):
                r.hashes(root)


if __name__ == '__main__':
    unittest.main()
