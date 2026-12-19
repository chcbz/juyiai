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
import sys
import select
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


class MountGuard:
    """One consistent mount table per sweep. Abort on namespace changes, even bind mounts."""
    def __init__(self, paths, stream):
        self.events = select.poll()
        self.events.register(stream, select.POLLPRI)
        # Use the existing parser, with the watcher already armed.
        safe.mounted(paths, ROOT)
        self.points = set(m for m in paths._mounts if m != '/')
        self.check(ROOT)

    def check(self, path):
        if self.events.poll(0):
            raise RuntimeError('mount table changed; retry with a fresh inventory')
        # checked_dir visits every ancestor; inventory checks each leaf separately.
        return str(path) in self.points


def mounted(paths, path):
    guard = getattr(paths, '_backup_guard', None)
    return guard.check(path) if guard else safe.mounted(paths, path)


def checked_dir(paths, path):
    for parent in reversed((path,) + tuple(path.parents)):
        safe.physical(parent)
        if os.path.lexists(str(parent / '.keep')):
            raise safe.Unsafe('keep marker: ' + str(parent))
        if mounted(paths, parent):
            raise safe.Unsafe('mount boundary: ' + str(parent))
    if path.stat().st_dev != paths.root_device:
        raise safe.Unsafe('wrong filesystem')


def inventory(paths, unit, program_dirs=None):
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
            if (program_dirs is not None and unit.parent == ROOT / RUNTIME and
                    unit / 'old-program' in base.parents and
                    eligible(max(base.lstat().st_ctime, base.lstat().st_mtime), time.time())):
                program_dirs.append(dict(path=str(base), signature=safe.signature(base.lstat())))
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
        if s.st_dev != paths.root_device or mounted(paths, path):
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


class AuditBatch:
    """Bound pending directory handles. Intent and expiry marker are always durable first."""
    def __init__(self, audit):
        self.audit = audit
        self.parents = {}
        self.count = 0

    def changed(self, fd):
        st = os.fstat(fd)
        identity = (st.st_dev, st.st_ino)
        if identity not in self.parents:
            self.parents[identity] = os.dup(fd)
        self.count += 1

    def flush(self):
        if not self.count:
            return
        try:
            for fd in self.parents.values():
                os.fsync(fd)
            os.fsync(self.audit)
        except OSError as exc:
            raise RuntimeError('backup checkpoint failed') from exc
        finally:
            for fd in self.parents.values():
                os.close(fd)
            self.parents.clear()
            self.count = 0


def unlink_one(paths, row, usage, link_change=None, batch=None, empty_dir=False):
    p = Path(row['path'])
    if '..' in p.parts or ROOT not in p.parents or (ROOT / 'host-cleanup') in p.parents:
        raise safe.Unsafe('outside backup payload scope')
    # During the guarded sweep, merge the ancestor checks with the physical
    # open walk below. Standalone archive callers keep the full original guard.
    guard = getattr(paths, '_backup_guard', None)
    if guard is None:
        checked_dir(paths, p.parent)
    st = p.lstat()
    # nlink/ctime may have changed because WE removed a different backup alias.
    expected = tuple(row['signature'])
    current = safe.signature(st)
    if empty_dir:
        # Only prune inventoried empty descendants of expired old-program trees.
        # Directory size/mtime can change as the children are retired.
        parts = p.relative_to(ROOT).parts
        if (len(parts) < 4 or parts[0] != RUNTIME or parts[2] != 'old-program' or
                not stat.S_ISDIR(st.st_mode) or current[:5] != expected[:5]):
            raise safe.Unsafe('unexpected directory')
    elif current[:5] != expected[:5] or current[6:8] != expected[6:8]:
        raise safe.Unsafe('backup content/identity changed')
    if (st.st_dev, st.st_ino) in usage.inodes:
        raise safe.Unsafe('inode in use')
    if any(x == str(p) or x.startswith(str(p) + '/') for x in usage.paths):
        raise safe.Unsafe('backup path in use')
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
    try:
        parent = ''
        for part in p.parts[:-1]:
            if part != '/':
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd)
                fd = child
                parent += '/' + part
            actual = os.lstat(parent or '/')
            if not os.path.samestat(actual, os.fstat(fd)):
                raise safe.Unsafe('ancestor replaced')
            if guard is not None:
                if (not stat.S_ISDIR(actual.st_mode) or actual.st_uid != 0 or actual.st_mode & 0o002
                        or (actual.st_mode & 0o020 and actual.st_gid != 0)
                        or actual.st_dev != paths.root_device or guard.check(parent or '/')):
                    raise safe.Unsafe('unsafe or mounted ancestor')
                try:
                    os.stat('.keep', dir_fd=fd, follow_symlinks=False)
                except FileNotFoundError:
                    pass
                else:
                    raise safe.Unsafe('keep marker')
        actual = os.stat(p.name, dir_fd=fd, follow_symlinks=False)
        if safe.signature(actual) != current:
            raise safe.Unsafe('backup changed before unlink')
        if mounted(paths, p):
            raise safe.Unsafe('mounted payload')
        # Observe the same inode through unlink, never through a surviving path.
        # The task helper uses this receipt only for age, not deletion safety.
        if empty_dir:
            os.rmdir(p.name, dir_fd=fd)  # fails if any file, link or keep marker remains
        elif link_change is not None and stat.S_ISREG(actual.st_mode) and actual.st_nlink > 1:
            leaf = os.open(p.name, os.O_PATH | os.O_NOFOLLOW, dir_fd=fd)
            try:
                if safe.signature(os.fstat(leaf)) != current:
                    raise safe.Unsafe('backup changed before observing unlink')
                os.unlink(p.name, dir_fd=fd)
                after = safe.signature(os.fstat(leaf))
                if (after[:5] == current[:5] and after[6:8] == current[6:8]
                        and after[5] == current[5] - 1 and after[8] > current[8]):
                    link_change.update(before=current, after=after)
            finally:
                os.close(leaf)
        else:
            os.unlink(p.name, dir_fd=fd)  # unlink alias only; never follow it
        if batch is None:
            os.fsync(fd)
        else:
            batch.changed(fd)
        return st.st_blocks * 512 if empty_dir or st.st_nlink == 1 else 0
    finally:
        os.close(fd)


def snapshot(paths):
    usage = safe.proc.snapshot(paths.proc)
    # Keep ALL occupied inodes (including aliases outside ROOT). Only paths
    # under the backup root can match a candidate path or descendant.
    prefix = str(ROOT) + '/'
    view = safe.proc.Usage()
    view.inodes = usage.inodes
    view.paths = {p for p in usage.paths if p.startswith(prefix)}
    return view


def run(mode, inherited=None, paths=None, locks=None, budget=None):
    paths = safe.Paths() if paths is None else paths
    deadline = time.monotonic() + budget if budget is not None else None
    with paths.mountinfo.open() as stream:
        paths._backup_guard = MountGuard(paths, stream)
        try:
            return sweep(mode, inherited, paths, locks, deadline)
        finally:
            del paths._backup_guard


def sweep(mode, inherited, paths, locks, deadline):
    fds = []
    result = dict(policy=POLICY, mode=mode, removed_files=0, removed_directories=0, reclaimed_allocated_bytes=0,
                  expired=[], skipped=[], recent=[])
    audit = batch = None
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
        usage = snapshot(paths)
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
            batch = AuditBatch(audit)
        def log(value):
            if audit is not None:
                data = (json.dumps(value, sort_keys=True) + '\n').encode()
                while data:
                    n = os.write(audit, data)
                    if n <= 0:
                        raise OSError('short audit write')
                    data = data[n:]
                if value['event'] == 'intent':
                    os.fsync(audit)
                elif batch.count >= 64:
                    batch.flush()
        # Payloads first: never let empty directory housekeeping starve fresh expiries.
        def housekeeping(unit):
            return (unit.parent == ROOT / RUNTIME and stat.S_ISDIR(unit.lstat().st_mode)
                    and os.path.lexists(str(unit / 'BACKUP_EXPIRED.json')))
        for unit in sorted(units(ROOT), key=housekeeping):
            if batch:
                batch.flush()
            if deadline is not None and time.monotonic() >= deadline:
                result['budget_exhausted'] = True
                return result
            try:
                dirs = []
                rows, stamp = inventory(paths, unit, dirs)
                marker = unit / 'BACKUP_EXPIRED.json' if stat.S_ISDIR(unit.lstat().st_mode) else unit.with_name(unit.name + '.expired.json')
                # A mapped node executable may pin its two aliases indefinitely. Do
                # not retain thousands of unrelated empty siblings for that reason.
                pinned_only = rows and all(tuple(row['signature'][:2]) in usage.inodes for row in rows)
                if pinned_only and dirs and marker.exists():
                    parents = {parent for row in rows for parent in Path(row['path']).parents}
                    dirs = [d for d in dirs if Path(d['path']) not in parents]
                    if dirs:
                        rows = []
                if not rows:
                    if not dirs or not marker.exists():
                        continue
                    receipt, _ = safe.artifact_document(marker)
                    if (receipt.get('policy') != POLICY or receipt.get('path') != str(unit) or
                            receipt.get('status') != 'expired-not-a-recovery-point'):
                        raise safe.Unsafe('invalid prior expiry marker')
                    stamp = receipt['backup_stamp']
                    if not isinstance(stamp, (int,float)):
                        raise safe.Unsafe('invalid expiry time')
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
                # Old program directories can contain only links still mapped by
                # production. Refuse early; never reuse a stale snapshot to unlink.
                if rows and pinned_only:
                    raise safe.Unsafe('all backup inodes in use')
                # Persist loss of recovery capability before any unlink.
                checked_dir(paths, marker.parent)
                record = dict(policy=POLICY, status='expired-not-a-recovery-point', path=str(unit),
                              backup_stamp=stamp, time=time.time(), files=len(rows))
                if unit.parent.name == 'flow-api':
                    record['sha256'] = safe.digest(unit, rows[0]['signature'])
                log(dict(event='intent', **record))
                if rows:
                    safe.atomic_json(marker, record)
                refresh = 0
                files = len(rows)
                for i, row in enumerate(rows + dirs[::-1]):
                    now = time.monotonic()
                    if deadline is not None and now >= deadline:
                        result['budget_exhausted'] = True
                        return result
                    if i % 1000 == 0 or now >= refresh:
                        batch.flush()  # close our directory FDs before observing other readers
                        usage = snapshot(paths)
                        refresh = time.monotonic() + 2.0
                        if any(x == str(unit) or x.startswith(str(unit) + '/') for x in usage.paths):
                            raise safe.Unsafe('backup became active')
                    try:
                        link_change = {}
                        directory = i >= files
                        n = unlink_one(paths, row, usage, link_change, batch, directory)
                        result['removed_directories' if directory else 'removed_files'] += 1
                        result['reclaimed_allocated_bytes'] += n
                        log(dict(event='rmdir' if directory else 'removed', path=row['path'], reclaimed=n,
                                 **({'link_change': link_change, 'policy': POLICY} if link_change else {})))
                    except (OSError, safe.Unsafe) as exc:
                        result['skipped'].append(dict(path=row['path'], reason=str(exc)))
                result['expired'].append(str(unit))
            except (OSError, safe.Unsafe) as exc:
                result['skipped'].append(dict(path=str(unit), reason=str(exc)))
        return result
    finally:
        try:
            if batch:
                batch.flush()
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
    # Leave room for task TTL and other independent maintenance stages.
    budget = 720 if a.mode == 'clean' and a.host_lock_fd is not None else None
    result = run(a.mode, a.host_lock_fd, budget=budget)
    print(json.dumps(result, sort_keys=True))
    if result.get('budget_exhausted'):
        print('WARNING: backup TTL checkpoint; remaining entries deferred', file=sys.stderr)

if __name__ == '__main__':
    main()
