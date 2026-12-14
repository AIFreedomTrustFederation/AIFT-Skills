"""Import a pinned upstream revision without executing imported code."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = 'https://github.com/google-gemini/gemini-skills.git'
NAMES = ('gemini-api-dev', 'gemini-api-cli', 'gemini-live-api-dev',
         'gemini-omni-flash-api', 'genie-4-live-world')
WRAPPER = 'federation-gemini'
LOCK = 'registry.json'
LICENSE_DIR = 'licenses/google-gemini'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def hashes(folder):
    require(folder.is_dir() and not folder.is_symlink(), f'Invalid directory: {folder}')
    result = {}
    for p in sorted(folder.rglob('*')):
        require(not p.is_symlink(), f'Symlink rejected: {p}')
        if p.is_dir():
            continue
        require(p.is_file(), f'Nonregular file: {p}')
        require(p.stat().st_size <= 8 * 1024 * 1024, f'File exceeds 8 MiB: {p}')
        require(p.name not in ('.env', '.gitmodules', '.git'), f'Unexpected file: {p}')
        result[p.relative_to(folder).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def metadata(folder):
    require(not folder.is_symlink(), f'Symlink rejected: {folder}')
    p = folder / 'SKILL.md'
    require(p.is_file() and not p.is_symlink(), f'Missing regular SKILL.md: {folder}')
    s = p.read_text(encoding='utf-8')
    # A deliberately limited, dependency-free structural check, not a full YAML parser.
    m = re.match(r'\A---\s*\n(.*?)\n---(?:\n|$)', s, re.S)
    require(m is not None, f'Missing frontmatter: {p}')
    name = re.search(r'^name:\s*([^\n]+)', m[1], re.M)
    description = re.search(r'^description:[ \t]*(.*)$', m[1], re.M)
    require(name and name[1].strip().strip('"\'') == folder.name, f'Name mismatch: {p}')
    require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', folder.name) and len(folder.name) <= 64,
            f'Invalid name: {p}')
    require(description and (description[1].strip() or re.search(r'^ +\S', m[1], re.M)),
            f'Missing description: {p}')


def validate(root=ROOT):
    require(not (root / 'licenses').is_symlink(), 'Symlink licenses directory')
    lock = root / LOCK
    require(lock.is_file() and not lock.is_symlink(), 'Invalid registry lock file')
    data = json.loads(lock.read_text())
    require(data['schema'] == 1 and data['upstream'] == UPSTREAM, 'Bad registry identity')
    require(re.fullmatch(r'[a-f0-9]{40}', data['revision']), 'Bad upstream revision')
    require(set(data['skills']) == set(NAMES) | {WRAPPER}, 'Unexpected registry entries')
    require(data['license_files'] == hashes(root / LICENSE_DIR), 'Upstream license drift')
    require('LICENSE' in data['license_files'], 'Missing upstream license')
    require(not (root / 'skills').is_symlink(), 'Symlink skills directory')
    for name, expected in data['skills'].items():
        folder = root / 'skills' / name
        metadata(folder)
        require(hashes(folder) == expected, f'Integrity mismatch: {name}')
    return data


def import_tree(source, revision, root=ROOT):
    require(re.fullmatch(r'[a-f0-9]{40}', revision), 'Invalid source revision')
    require(not (root / 'skills').is_symlink() and not (root / 'licenses').is_symlink(), 'Symlink parent')
    require(not (root / LOCK).is_symlink(), 'Symlink registry lock file')
    require(not (source / 'skills').is_symlink(), 'Symlink upstream skills directory')
    existing = (root / LOCK).exists()
    if existing:
        validate(root)  # refuse to overwrite local changes, even on sync
    else:
        for name in NAMES:
            require(not (root / 'skills' / name).exists() and not (root / 'skills' / name).is_symlink(),
                    f'Unmanaged destination: {name}')
        require(not (root / LICENSE_DIR).exists() and not (root / LICENSE_DIR).is_symlink(), 'Unmanaged licenses')
    # Validate all input before changing the destination.
    for name in NAMES:
        folder = source / 'skills' / name
        metadata(folder)
        hashes(folder)
    wrapper = root / 'skills' / WRAPPER
    metadata(wrapper)
    wrapper_hash = hashes(wrapper)
    license_file = source / 'LICENSE'
    require(license_file.is_file() and not license_file.is_symlink(), 'Missing regular upstream LICENSE')
    require(license_file.stat().st_size <= 8 * 1024 * 1024, 'Upstream LICENSE exceeds 8 MiB')
    require('Apache License' in license_file.read_text() and 'Version 2.0' in license_file.read_text(),
            'Upstream license changed; review manually')
    notices = [p for p in source.iterdir() if p.name.upper().startswith(('NOTICE', 'COPYING', 'LICENSE'))]
    for p in notices:
        require(p.is_file() and not p.is_symlink(), f'Invalid license/notice: {p}')
        require(p.stat().st_size <= 8 * 1024 * 1024, f'File exceeds 8 MiB: {p}')
    dest = root / LICENSE_DIR
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for p in notices:
        shutil.copy2(p, dest / p.name)
    mapping = {WRAPPER: wrapper_hash}
    for name in NAMES:
        target = root / 'skills' / name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source / 'skills' / name, target)
        mapping[name] = hashes(target)
    data = {'schema': 1, 'upstream': UPSTREAM, 'revision': revision,
            'license_files': hashes(dest), 'skills': mapping}
    (root / LOCK).write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')
    validate(root)
    return data


def sync(revision=None):
    with tempfile.TemporaryDirectory(prefix='aift-gemini-') as temp:
        source = Path(temp) / 'source'
        subprocess.run(['git', 'clone', '--depth', '1', '--no-tags', '--no-recurse-submodules',
                        '--branch', 'main', UPSTREAM, str(source)], check=True)
        if revision:
            require(re.fullmatch(r'[a-f0-9]{40}', revision), 'Use an exact 40-character commit SHA')
            if run('git', '-C', str(source), 'rev-parse', 'HEAD') != revision:
                subprocess.run(['git', '-C', str(source), 'fetch', '--depth', '1', 'origin', revision], check=True)
                subprocess.run(['git', '-C', str(source), 'checkout', '--detach', revision], check=True)
        sha = run('git', '-C', str(source), 'rev-parse', 'HEAD')
        require(not revision or sha == revision, 'Requested revision mismatch')
        return import_tree(source, sha)


def install(project):
    data = validate()
    project = Path(project).expanduser().resolve(strict=True)
    require(project.is_dir(), 'Project must be an existing directory')
    target = project / '.agents' / 'skills'
    require(not (project / '.agents').is_symlink() and not target.is_symlink(), 'Symlink install path')
    # Copy all or refuse collisions; do not automatically install cloud credentials or execute scripts.
    for name, expected in data['skills'].items():
        dest = target / name
        if dest.exists() or dest.is_symlink():
            require(hashes(dest) == expected, f'Existing skill differs: {dest}')
    notice_parent = project / '.agents' / 'skills-licenses'
    notice_target = notice_parent / 'google-gemini'
    require(not notice_parent.is_symlink(), 'Symlink notice path')
    if notice_target.exists() or notice_target.is_symlink():
        require(hashes(notice_target) == data['license_files'], 'Existing license notices differ')
    target.mkdir(parents=True, exist_ok=True)
    if not notice_target.exists():
        notice_parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(ROOT / LICENSE_DIR, notice_target)
    for name in data['skills']:
        dest = target / name
        if not dest.exists():
            shutil.copytree(ROOT / 'skills' / name, dest)
    print(f'Installed or verified {len(data["skills"])} skills at {target}; source notices: {notice_target}')


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='command', required=True)
    s = sub.add_parser('sync'); s.add_argument('--revision')
    sub.add_parser('validate')
    i = sub.add_parser('install'); i.add_argument('project')
    args = p.parse_args()
    if args.command == 'install':
        install(args.project)
    else:
        data = sync(args.revision) if args.command == 'sync' else validate()
        print(f'Validated {len(data["skills"])} skills; upstream {data["revision"]}')


if __name__ == '__main__':
    main()
