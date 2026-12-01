#!/usr/bin/python3
"""Expire backup copies after 24 hours. Never follow links or touch live roots.
Audit/evidence under host-cleanup is not a backup. No newest/current exemptions.
"""
import argparse
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import time


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

safe = load('backup_ttl_safety', '/usr/local/libexec/cyf/rebuildable_cache_cleanup.py')
POLICY = 'all-backup-copies-24h-20261120'
ROOT = Path('/home/isp/baks')
# baks is the canonical backup root. Audit/evidence is explicitly excluded.
ROOTS = None
RUNTIME = 'cyf-agent-runtime-v1'
API_NAME = re.compile(r'[0-9]{8}T[0-9]{6}Z-[0-9a-f]{64}-[0-9]+\.jar')


def checked_dir(paths, path):
    for parent in reversed((path,) + tuple(path.parents)):
        safe.physical(parent)
        if os.path.lexists(str(parent / '.keep')):
            raise safe.Unsafe('keep marker: ' + str(parent))
        if safe.mounted(paths, parent):
            raise safe.Unsafe('mount boundary: ' + str(parent))
    if path.stat().st_dev != paths.root_device:
        raise safe.Unsafe('wrong filesystem')


def inventory(paths, unit):
    """lstat and walk without following symlinks; old-program ctime is shared."""
    checked_dir(paths, unit.parent)
    directories, leaves = [], []
    if stat.S_ISDIR(unit.lstat().st_mode):
        for base, dirs, files in os.walk(str(unit), followlinks=False):
            base = Path(base)
            checked_dir(paths, base)
            if len(base.relative_to(unit).parts) > 35:
                raise safe.Unsafe('depth limit')
            directories.append(base)
            links = [n for n in dirs if (base / n).is_symlink()]
            dirs[:] = [n for n in dirs if n not in links]
            leaves.extend(base / n for n in files + links)
            if len(leaves) > 150000:
                raise safe.Unsafe('entry limit')
    else:
        leaves = [unit]
    rows = []
    stamps = [unit.lstat().st_mtime] if not directories else []
    for path in leaves:
        s = path.lstat()
        if s.st_dev != paths.root_device or safe.mounted(paths, path):
            raise safe.Unsafe('mounted payload')
        if not (stat.S_ISREG(s.st_mode) or stat.S_ISLNK(s.st_mode)):
            raise safe.Unsafe('special file in backup')
        if s.st_uid != 0 or (not stat.S_ISLNK(s.st_mode) and s.st_mode & 0o022):
            raise safe.Unsafe('unsafe backup ownership/mode')
        if path.name in ('BACKUP_EXPIRED.json', 'PAYLOAD_RETIRED.json') or path.name.endswith('.expired.json'):
            continue
        # Backup completion records are newly created; copied file mtimes alone
        # must not expire a newly taken backup. Shared old-program ctime is NOT
        # a backup creation time and may change when another alias is unlinked.
        shared_program = 'old-program' in path.relative_to(ROOT).parts
        stamps.append(s.st_mtime if shared_program else max(s.st_mtime, s.st_ctime))
        rows.append({'path': str(path), 'signature': safe.signature(s)})
    return rows, max(stamps or [unit.lstat().st_mtime])


def units(root=ROOT):
    for base in sorted(root.iterdir()):
        name = base.name
        if name == 'host-cleanup' or name.startswith('.') or name.endswith('.expired.json'):
            continue
        if not os.path.lexists(str(base)):
            continue
        if base.is_symlink():
            continue  # compatibility aliases are not backup copies
        if name in (RUNTIME, 'flow-api', 'production-api', 'legacy-api', 'legacy-web', 'xray') and base.is_dir():
            for child in sorted(base.iterdir()):
                if child.name.endswith('.expired.json') or child.name.startswith('.'):
                    continue
                if name == 'flow-api' and not API_NAME.fullmatch(child.name):
                    continue  # approvals and installation evidence are not JAR backups
                yield child
        else:
            yield base


def eligible(stamp, now):
    return 0 < stamp <= now - 86400


def unlink_one(paths, row, usage):
    p = Path(row['path'])
    if ROOT not in p.parents or (ROOT / 'host-cleanup') in p.parents:
        raise safe.Unsafe('outside backup payload scope')
    checked_dir(paths, p.parent)
    st = p.lstat()
    # nlink/ctime may have changed because WE removed a different backup alias.
    expected = tuple(row['signature'])
    current = safe.signature(st)
    if current[:5] != expected[:5] or current[6:8] != expected[6:8]:
        raise safe.Unsafe('backup content/identity changed')
    if (st.st_dev, st.st_ino) in usage.inodes:
        raise safe.Unsafe('inode in use')
    if any(x == str(p) or x.startswith(str(p) + '/') for x in usage.paths):
        raise safe.Unsafe('backup path in use')
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
    try:
        parent = Path('/')
        for part in p.parent.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
            parent /= part
            actual = parent.lstat()
            if (actual.st_dev, actual.st_ino) != (os.fstat(fd).st_dev, os.fstat(fd).st_ino):
                raise safe.Unsafe('ancestor replaced')
        actual = os.stat(p.name, dir_fd=fd, follow_symlinks=False)
        if safe.signature(actual) != current:
            raise safe.Unsafe('backup changed before unlink')
        os.unlink(p.name, dir_fd=fd)  # unlink alias only; NEVER chmod or follow link
        os.fsync(fd)
        return st.st_blocks * 512 if st.st_nlink == 1 else 0
    finally:
        os.close(fd)


def run(mode, inherited=None, paths=None, locks=None):
    paths = safe.Paths() if paths is None else paths
    fds = []
    result = dict(policy=POLICY, mode=mode, removed_files=0, reclaimed_allocated_bytes=0,
                  expired=[], skipped=[], recent=[])
    audit = None
    try:
        # Same host -> Flow -> API -> Web -> Runtime order, nonblocking only.
        locks = locks if locks is not None else [Path('/run/lock/cyf-host-cleanup.lock'), Path('/run/lock/cyf-clear-disk.lock'),
                 Path('/tmp/cyf-api-flow-auto-approval-v2.lock'), Path('/tmp/cyf-release-api.lock'),
                 Path('/home/isp/state/cyf-web-flow/deploy.lock'),
                 Path('/run/lock/cyf-wuyong-versioned-release.lock')]
        for i, lock in enumerate(locks):
            if lock.parent == Path('/tmp'):
                parent = lock.parent.lstat()
                if not stat.S_ISDIR(parent.st_mode) or parent.st_uid != 0 or stat.S_IMODE(parent.st_mode) != 0o1777:
                    raise safe.Unsafe('unsafe /tmp lock parent')
            else:
                for parent in reversed((lock.parent,) + tuple(lock.parent.parents)):
                    safe.physical(parent)
            st = lock.lstat()
            modes = (0o660,) if lock == Path('/tmp/cyf-release-api.lock') else (0o600, 0o644)
            if not stat.S_ISREG(st.st_mode) or st.st_uid != 0 or st.st_nlink != 1 or stat.S_IMODE(st.st_mode) not in modes:
                raise safe.Unsafe('unsafe original lock')
            fd = os.dup(inherited) if i == 0 and inherited is not None else os.open(str(lock), os.O_RDWR | os.O_NOFOLLOW)
            fds.append(fd)
            if safe.signature(os.fstat(fd)) != safe.signature(st):
                raise safe.Unsafe('lock identity changed')
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                result['skipped'].append({'lock': str(lock), 'reason': 'busy; retry later'})
                return result
            if safe.signature(lock.lstat()) != safe.signature(st):
                raise safe.Unsafe('lock replaced')
        checked_dir(paths, ROOT)
        usage = safe.proc.snapshot(paths.proc)
        if mode == 'clean':
            ad = ROOT / 'host-cleanup' / 'backup-24h'
            ad.mkdir(mode=0o700, parents=True, exist_ok=True)
            checked_dir(paths, ad)
            ap = ad / 'audit.jsonl'
            if ap.exists() and ap.lstat().st_size >= 16 * 1024 * 1024:
                safe.regular(ap)
                previous = ap.with_name('audit.previous.jsonl')
                if os.path.lexists(str(previous)):
                    safe.regular(previous)
                os.replace(str(ap), str(previous))
            audit = os.open(str(ap), os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
            ast = os.fstat(audit)
            if not stat.S_ISREG(ast.st_mode) or ast.st_uid != 0 or ast.st_nlink != 1 or ast.st_mode & 0o077:
                raise safe.Unsafe('unsafe audit file')
        def log(value):
            if audit is not None:
                data = (json.dumps(value, sort_keys=True) + '\n').encode()
                while data:
                    n = os.write(audit, data)
                    if n <= 0:
                        raise OSError('short audit write')
                    data = data[n:]
                os.fsync(audit)
        for unit in units(ROOT):
            try:
                rows, stamp = inventory(paths, unit)
                if not rows:
                    continue
                if not eligible(stamp, time.time()):
                    result['recent'].append(str(unit))
                    continue
                # A reader/writer whose path is inside this backup protects it.
                if any(x == str(unit) or x.startswith(str(unit) + '/') for x in usage.paths):
                    raise safe.Unsafe('backup active')
                if mode == 'plan':
                    result['expired'].append(dict(path=str(unit), files=len(rows), stamp=stamp,
                        logical_bytes=sum(r['signature'][6] for r in rows)))
                    continue
                # Persist loss of recovery capability before any unlink.
                marker = unit / 'BACKUP_EXPIRED.json' if stat.S_ISDIR(unit.lstat().st_mode) else unit.with_name(unit.name + '.expired.json')
                checked_dir(paths, marker.parent)
                record = dict(policy=POLICY, status='expired-not-a-recovery-point', path=str(unit),
                              backup_stamp=stamp, time=time.time(), files=len(rows))
                if unit.parent.name == 'flow-api':
                    record['sha256'] = safe.digest(unit, rows[0]['signature'])
                log(dict(event='intent', **record))
                safe.atomic_json(marker, record)
                for i, row in enumerate(rows):
                    if i % 100 == 0:
                        usage = safe.proc.snapshot(paths.proc)
                    try:
                        n = unlink_one(paths, row, usage)
                        result['removed_files'] += 1
                        result['reclaimed_allocated_bytes'] += n
                        log(dict(event='removed', path=row['path'], reclaimed=n))
                    except (OSError, safe.Unsafe) as exc:
                        result['skipped'].append(dict(path=row['path'], reason=str(exc)))
                result['expired'].append(str(unit))
            except (OSError, safe.Unsafe) as exc:
                result['skipped'].append(dict(path=str(unit), reason=str(exc)))
        return result
    finally:
        if audit is not None:
            os.close(audit)
        for fd in reversed(fds):
            os.close(fd)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=('plan', 'clean'))
    p.add_argument('--host-lock-fd', type=int)
    a = p.parse_args()
    if os.geteuid() != 0 or (a.host_lock_fd is not None and a.host_lock_fd < 3):
        p.error('root and valid inherited lock required')
    print(json.dumps(run(a.mode, a.host_lock_fd), sort_keys=True))

if __name__ == '__main__':
    main()
