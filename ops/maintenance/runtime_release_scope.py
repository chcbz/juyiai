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
