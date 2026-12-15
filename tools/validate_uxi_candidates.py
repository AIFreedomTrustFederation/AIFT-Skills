"""Offline review of first-party UXI skill candidates; not an installer."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = {
    "federation-uxi-responsive-design",
    "federation-uxi-visual-critique",
    "federation-uxi-token-parity",
    "federation-uxi-accessibility-audit",
    "federation-uxi-design-to-code-review",
    "federation-uxi-dream-bigger",
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def validate(root=ROOT):
    path = root / "uxi-skill-candidates.json"
    require(path.is_file() and not path.is_symlink(), "Invalid fragment")
    fragment = json.loads(path.read_text(encoding="utf-8"))
    require(set(fragment) == {"schema","status","policy","skills"}, "Unexpected fragment fields")
    require(fragment["schema"] == "aift.skills.uxi-candidate-fragment.v1" and
            fragment["status"] == "not-admitted", "Incorrect candidate identity or status")
    policy = fragment["policy"]
    require(isinstance(policy, dict) and set(policy) == {"automaticInstall","automaticExecution","productionAuthorized"} and
            all(value is False for value in policy.values()), "Candidate grants authority")
    skills = fragment["skills"]
    require(isinstance(skills, dict) and set(skills) == NAMES, "Incorrect candidate set")
    base = root / "skills"
    require(base.is_dir() and not base.is_symlink(), "Invalid skills root")
    require({p.name for p in base.glob("federation-uxi-*")} == NAMES, "Unexpected candidate directories")
    for name, entry in skills.items():
        require(isinstance(entry, dict) and set(entry) == {"path","sha256","mode","origin"} and
                entry["path"] == f"skills/{name}/SKILL.md" and entry["mode"] == "reference-only" and
                entry["origin"] == "federation-original-candidate", f"Bad entry: {name}")
        folder = base / name
        require(folder.is_dir() and not folder.is_symlink() and
                {p.name for p in folder.iterdir()} == {"SKILL.md"}, f"Unexpected candidate files: {name}")
        s = folder / "SKILL.md"
        require(s.is_file() and not s.is_symlink() and s.stat().st_size <= 65536, f"Invalid skill: {name}")
        raw = s.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == entry["sha256"], f"Digest mismatch: {name}")
        content = raw.decode("utf-8")
        header = re.match(r"\A---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n\n", content)
        require(header is not None and header[1] == name and 0 < len(header[2].strip()) <= 1024 and
                content[header.end():].strip(), f"Invalid front matter: {name}")
    return {"candidateCount":len(skills),"status":"not-admitted","executionAuthorized":False}

if __name__ == "__main__":
    print(json.dumps(validate(),sort_keys=True))
