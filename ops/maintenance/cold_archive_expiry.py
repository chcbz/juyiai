#!/usr/bin/python3
"""Worker-only retirement of explicitly enrolled encrypted cold objects."""
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time


ROOT = Path('/mnt/cyf-worker-build')
STORE = ROOT / 'cyf-private-archive'


def check_store(uuid):
    device = subprocess.check_output(['findmnt', '-n', '-o', 'UUID', str(ROOT)], text=True).strip()
    if not device or device != uuid or ROOT.resolve() != ROOT or ROOT.stat().st_uid or ROOT.stat().st_mode & 0o022:
        raise ValueError('worker mount identity')
    s = STORE.lstat()
    if s.st_mode != stat.S_IFDIR | 0o700 or s.st_uid or s.st_dev != ROOT.stat().st_dev:
        raise ValueError('archive directory')


def identity(p):
    s = p.lstat()
    if (s.st_mode != stat.S_IFREG | 0o600 or s.st_nlink != 1 or s.st_uid or
            s.st_dev != p.parent.stat().st_dev or os.path.lexists(p.parent / '.keep')):
        raise ValueError('unsafe archive entry')
    return [s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def expire(record, now, apply=False):
    if not re.fullmatch('[a-f0-9]{48}\\.expiry', record.name):
        raise ValueError('unexpected name')
    rid = identity(record)
    if rid[1] > 1024:
        raise ValueError('oversized record')
    row = json.loads(record.read_bytes())
    obj = record.with_suffix('.gcm')
    sig = identity(obj)
    if (row['format'] != 'cold-v1' or row['name'] != obj.name or sig != row['identity'] or
            not re.fullmatch('[a-f0-9]{64}', row['sha256'])):
        raise ValueError('unbound archive')
    if now <= max(sig[2:]) / 1e9 + 86400:
        return 'recent'
    if not apply:
        return 'eligible'
    with obj.open('rb') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if identity(obj) != sig or identity(record) != rid or os.fstat(stream.fileno()).st_ino != sig[0]:
            raise ValueError('changed archive')
        retired = record.with_suffix('.expired')
        with retired.open('xb') as out:
            out.write(json.dumps(dict(row, expired_at=now, status='expiry-intent-not-recoverable')).encode())
            out.flush()
            os.fsync(out.fileno())
        if identity(obj) != sig or identity(record) != rid:
            raise ValueError('changed before removal')
        obj.unlink()
        record.unlink()
        return 'removed'


if __name__ == '__main__':
    os.umask(0o077)
    if len(sys.argv) != 3 or sys.argv[1] not in ('plan', 'clean'):
        sys.exit('usage: cold_archive_expiry.py plan|clean UUID')
    check_store(sys.argv[2])
    clean = sys.argv[1] == 'clean'
    if clean:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from idle_cleanup import admission
        if not admission()[0]:
            sys.exit(0)
    for receipt in sorted(STORE.glob('*.expiry')):
        print(receipt.name, expire(receipt, time.time(), clean))
