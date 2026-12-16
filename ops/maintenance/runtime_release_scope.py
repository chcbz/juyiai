"""Opt-in code-only Runtime backup scope. Not a migration or a rollback tool.

Use inside the existing locked installer, after donor and candidate attestation.
No inferred compatibility from filenames/version. The owner must review the
exact pair and opt in with both manifest digests. Otherwise use full backup.
"""
import hashlib
import json
import re
from pathlib import Path


def code_only_scope(previous, candidate, before, after, review):
    if review.get('mode') != 'code-only' or review.get('stateWritesByInstaller') is not False:
        raise ValueError('FULL_BACKUP_REQUIRED')
    for key, actual in [('previous', previous), ('candidate', candidate)]:
        if not re.fullmatch('[a-f0-9]{40}', actual) or review.get(key) != actual:
            raise ValueError('REVIEW_SOURCE_CHANGED')
    def load(path, key):
        path = Path(path)
        data = path.read_bytes()
        if path.is_symlink() or hashlib.sha256(data).hexdigest() != review.get(key):
            raise ValueError('REVIEW_MANIFEST_CHANGED')
        rows = json.loads(data)
        entries = {r['path']: r for r in rows}
        if not entries or len(entries) != len(rows):
            raise ValueError('INVALID_PROGRAM_MANIFEST')
        return entries
    old = load(before, 'beforeSha256')
    new = load(after, 'afterSha256')
    changed = sorted(p for p in old.keys() | new.keys() if old.get(p) != new.get(p))
    if not changed or changed != review.get('changed'):
        raise ValueError('UNREVIEWED_PROGRAM_DELTA')
    for p in changed:
        if (not p.startswith(('runtime/', 'codex-bridge/')) or '..' in Path(p).parts
                or str(Path(p)) != p or old.get(p, {}).get('type') != 'file'
                or new.get(p, {}).get('type') != 'file'):
            raise ValueError('FULL_BACKUP_REQUIRED')
    return dict(review, stateArchiveCreated=False, statePolicy='preserve-in-place',
                backup=['old-program', 'release-records', 'host-config', 'hosting-config'])


def backup_release_records(source, batch):
    """Inside the release lock, before stopping. Never link to live records."""
    import os
    import shutil
    import stat
    import subprocess
    source, batch = Path(source), Path(batch)
    if any(p.resolve() != p or not p.is_dir() for p in (source, batch)) or source in (batch, *batch.parents):
        raise ValueError('INVALID_RELEASE_RECORD_ROOT')
    target = batch / 'release-records'
    archive = batch / 'historical-manifests.tar.gz'
    def snapshot(root):
        entries = {}
        for path in root.rglob('*'):
            s = path.lstat()
            if stat.S_ISDIR(s.st_mode):
                continue
            if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
                raise ValueError('UNSAFE_RELEASE_RECORD')
            with path.open('rb') as stream:
                entries[str(path.relative_to(root))] = hashlib.file_digest(stream, 'sha256').hexdigest()
        return entries
    before = snapshot(source)
    pin = Path(json.loads((source / 'current.json').read_bytes())['artifactManifestPath'])
    if pin.parent != source or pin.name not in before or before[pin.name] != before['current.manifest.json']:
        raise ValueError('RELEASE_RECORD_PIN_CHANGED')
    history = sorted(name for name in before if '/' not in name and name.endswith('.manifest.json')
                     and name not in ('current.manifest.json', pin.name))
    historical_names = set(history)
    keep = {k: v for k, v in before.items() if k not in historical_names}
    shutil.copytree(source, target, symlinks=True, ignore=lambda d, names: history if Path(d) == source else [])
    names = b''.join(os.fsencode(name) + b'\0' for name in history)
    opts = ['tar', '--acls', '--xattrs']
    with archive.open('xb') as out:
        os.fchmod(out.fileno(), 0o600)
        subprocess.run(opts + ['--format=pax', '--no-recursion', '--null', '--verbatim-files-from',
                       '-czf', '-', '-C', source, '-T', '-'], input=names, stdout=out, check=True)
        out.flush(); os.fsync(out.fileno())
    subprocess.run(opts + ['--compare', '-zf', archive, '-C', source], check=True)
    if snapshot(target) != keep or snapshot(source) != before:
        raise ValueError('RELEASE_RECORDS_CHANGED')
    with archive.open('rb') as stream:
        return dict(path=archive.name, sha256=hashlib.file_digest(stream, 'sha256').hexdigest(),
                    count=len(history), archiveBytes=archive.stat().st_size,
                    originalBytes=sum((source / name).stat().st_size for name in history))
