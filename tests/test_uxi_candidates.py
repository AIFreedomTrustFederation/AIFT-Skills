import json
import shutil
import tempfile
import unittest
from pathlib import Path
from tools.validate_uxi_candidates import ROOT, NAMES, validate

class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "skills", self.root / "skills")
        shutil.copy(ROOT / "uxi-skill-candidates.json", self.root)
    def tearDown(self):
        self.temp.cleanup()
    def change(self, mutation):
        p = self.root / "uxi-skill-candidates.json"
        d = json.loads(p.read_text())
        mutation(d)
        p.write_text(json.dumps(d))
    def first(self):
        return self.root / "skills" / sorted(NAMES)[0] / "SKILL.md"
    def test_real_fragment_and_all_six(self):
        self.assertEqual(validate(ROOT), {"candidateCount":6,"status":"not-admitted","executionAuthorized":False})
        self.assertEqual(validate(self.root),validate(ROOT))
    def test_tamper(self):
        self.first().write_text("changed")
        with self.assertRaisesRegex(ValueError, "Digest mismatch"):
            validate(self.root)
    def test_hidden_script(self):
        (self.first().parent / "script.py").write_text("print('no')")
        with self.assertRaisesRegex(ValueError,"Unexpected candidate files"):
            validate(self.root)
    def test_auto_execution(self):
        self.change(lambda d:d["policy"].update(automaticExecution=True))
        with self.assertRaisesRegex(ValueError,"grants authority"):
            validate(self.root)
    def test_status_promotion(self):
        self.change(lambda d:d.update(status="admitted"))
        with self.assertRaisesRegex(ValueError,"status"):
            validate(self.root)
    def test_unexpected_candidate(self):
        (self.root / "skills" / "federation-uxi-other").mkdir()
        with self.assertRaisesRegex(ValueError,"Unexpected candidate directories"):
            validate(self.root)
    def test_path_escape(self):
        self.change(lambda d:d["skills"][sorted(NAMES)[0]].update(path="../other"))
        with self.assertRaisesRegex(ValueError,"Bad entry"):
            validate(self.root)
    def test_malformed_frontmatter_even_with_updated_digest(self):
        import hashlib
        p = self.first()
        p.write_text("---\nname: wrong\ndescription: wrong\n---\n\ncontent\n")
        self.change(lambda d:d["skills"][sorted(NAMES)[0]].update(sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
        with self.assertRaisesRegex(ValueError,"Invalid front matter"):
            validate(self.root)
    def test_symlink_rejected(self):
        p = self.first()
        content = p.read_bytes()
        target = self.root / "other"
        target.write_bytes(content)
        p.unlink()
        p.symlink_to(target)
        with self.assertRaisesRegex(ValueError,"Invalid skill"):
            validate(self.root)

if __name__ == "__main__":
    unittest.main()
