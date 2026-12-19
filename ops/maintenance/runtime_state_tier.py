#!/usr/bin/python3
"""Archive a sealed forward-only Runtime snapshot, never the live state tree."""
import fcntl
import os
from pathlib import Path
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backup_ttl_cleanup as retention
import oss_cold_archive as cold
from oss_cold_archive import require
import tasks_ttl_cleanup as tasks

safe = retention.safe
P = safe.Paths()
CURRENT = P.artifact_records['runtime']
ROOT = P.runtime_backup_base
AUDIT = retention.ROOT / 'host-cleanup' / 'oss-runtime'


def selection():
    doc, sig = safe.artifact_document(CURRENT)
    if doc.get('status') != 'installed-channel-verified' or doc.get('stateArchiveCreated') is not True:
        return None
    if doc.get('rollbackPolicy') != 'forward-only' or doc.get('backupMode') != 'full':
        return None
    require(doc['sourceKind'] == 'LOCAL' and re.fullmatch('[0-9a-f]{40}', doc['sourceCommit']), 'unknown release')
    batch = Path(doc['backup'])
    require(batch.parent == ROOT and batch.resolve() == batch, 'unknown backup')
    retention.checked_dir(P, batch)
    path = batch / 'state.tar.gz'
    if not os.path.lexists(str(path)) or os.path.lexists(str(batch / 'BACKUP_EXPIRED.json')):
        return None
    scope, scope_sig = safe.artifact_document(batch / 'state-scope.json')
    rows, stamp = retention.inventory(P, path)
    sha = doc['stateBackupSha256']
    require(len(rows) == 1 and rows[0]['signature'] == safe.signature(safe.regular(path)) and
            rows[0]['signature'][2] == 0o100600 and scope['releaseBinding']['commit'] == doc['sourceCommit'] and
            re.fullmatch('[0-9a-f]{64}', sha) and scope['archiveSha256'] == sha and
            scope['archiveBytes'] == doc['stateBackupBytes'] == rows[0]['signature'][6], 'snapshot binding mismatch')
    if retention.eligible(stamp, time.time()):
        return None
    return path, rows[0], sha, sig, scope_sig


def archive():
    if not selection():
        return
    cold.private(cold.VAULT)
    AUDIT.mkdir(mode=0o700, exist_ok=True)
    retention.checked_dir(P, AUDIT)
    with (cold.VAULT / 'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        current = selection()
        if not current:
            return
        path, row, sha, _, _ = current
        fs = os.statvfs('/')
        require(fs.f_bavail * fs.f_frsize >= 5 * 1024**3, 'insufficient staging space')
        require(not safe.used(safe.proc.snapshot(), path), 'archive in use')
        # No release locks during transfer. The vault lock excludes expiry.
        ident = cold.verified_or_upload(path, sha)
        meta = cold.load(ident)
        require(meta['state'] == 'verified' and meta['sha'] == sha and meta['path'] == str(path)
                and (meta['size'], meta['ctime']) == (row['signature'][6], row['signature'][8]), 'wrong receipt')
        receipt = dict(id=ident, sha256=sha, bytes=meta['size'], path=str(path), verified=meta['verified'])
        with tasks.acquire_locks():
            require(selection() == current, 'activation or archive changed')
            usage = safe.proc.snapshot()
            require(not safe.used(usage, path), 'archive busy before unlink')
            safe.atomic_json(AUDIT / (ident+'.intent.json'), receipt)
            reclaimed = retention.unlink_one(P, row, usage)
            safe.atomic_json(AUDIT / (ident+'.moved.json'), dict(receipt, moved=time.time(), reclaimed=reclaimed))
            print('archived', ident, reclaimed, flush=True)


if __name__ == '__main__':
    os.umask(0o077)
    require(os.geteuid() == 0 and sys.argv[1:] in (['plan'], ['archive']), 'expected root: plan or archive')
    if sys.argv[1] == 'plan':
        candidate = selection()
        print('eligible bytes', candidate[1]['signature'][6] if candidate else 0)
    else:
        try:
            archive()
        except BlockingIOError:
            sys.exit(os.EX_TEMPFAIL)
