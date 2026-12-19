#!/usr/bin/python3
"""Task-tree TTL: 72 hours since latest mtime/ctime, regardless of task status/use.
Never follows links or traverses mount boundaries. No production bind sources.
No CLI root/TTL override: production deletion scope is fixed.
"""
import argparse
import contextlib
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import time

TASK_ROOT = Path('/home/isp/tasks')
ROOT = TASK_ROOT
AUDIT = Path('/home/isp/baks/host-cleanup/tasks-72h')
KEEP_SECONDS = 72 * 3600
COLLECTIONS = frozenset(('cyf-local-build', 'cyf-build', 'cyf-local-artifacts',
                         'cyf-build-evidence', 'cyf-local-mysql-sockets'))
POLICY = 'task-trees-last-update-72h-20261123'
LOCKS = ('/run/lock/cyf-host-cleanup.lock', '/run/lock/cyf-clear-disk.lock',
         '/tmp/cyf-api-flow-auto-approval-v2.lock', '/tmp/cyf-release-api.lock',
         '/home/isp/state/cyf-web-flow/deploy.lock',
         '/run/lock/cyf-wuyong-versioned-release.lock', '/tmp/cyf-gradle.lock',
         '/tmp/cyf-orchestrator.lock')
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
MAX_ENTRIES = 1000000
MAX_DEPTH = 100
MAX_LINK_RECEIPTS = 50000
MAX_RECEIPT_FILE = 48 * 1024 * 1024
MAX_RECEIPT_LINE = 128 * 1024
BACKUP_AUDIT = AUDIT.parent / 'backup-24h'
BACKUP_ROOT = AUDIT.parent.parent
BACKUP_POLICY = 'all-backup-copies-24h-20261120'


class Unsafe(Exception):
    pass


def identity(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid)


def signature(s):
    return identity(s) + (s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)


def stamp(s):
    return max(s.st_mtime, s.st_ctime)



def link_transition(before, after):
    # Backup audit order: dev, inode, mode, uid, gid, nlink, size, mtime, ctime.
    return (len(before) == len(after) == 9 and stat.S_ISREG(before[2])
            and before[:5] == after[:5] and before[6:8] == after[6:8]
            and before[5] > 1 and after[5] == before[5] - 1 and after[8] > before[8])


def backup_link_receipts(cutoff, now):
    """Index bounded, root-owned unlink receipts. Missing evidence means raw ctime."""
    receipts = {}
    try:
        fd = open_physical(BACKUP_AUDIT, secure=True)
    except (OSError, Unsafe):
        return {}
    try:
        for name in ('audit.previous.jsonl', 'audit.jsonl'):
            try:
                f = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
            except OSError:
                continue
            with os.fdopen(f, 'rb') as stream:
                s = os.fstat(stream.fileno())
                if (not stat.S_ISREG(s.st_mode) or s.st_uid != 0 or s.st_nlink != 1
                        or s.st_mode & 0o077 or s.st_size > MAX_RECEIPT_FILE):
                    continue
                remaining = s.st_size
                while remaining > 0:
                    line = stream.readline(min(remaining, MAX_RECEIPT_LINE + 1))
                    if not line:
                        break
                    remaining -= len(line)
                    if len(line) > MAX_RECEIPT_LINE or not line.endswith(b'\n'):
                        # Don't resume parsing from the middle of a record.
                        break
                    if b'"link_change"' not in line:
                        continue
                    try:
                        r = json.loads(line)
                        path = Path(r['path'])
                        if (r['event'] != 'removed' or r.get('policy') != BACKUP_POLICY
                                or r.get('reclaimed') != 0
                                or not path.is_absolute() or '..' in path.parts
                                or BACKUP_ROOT not in path.parents or BACKUP_AUDIT.parent in path.parents):
                            continue
                        before = tuple(r['link_change']['before'])
                        after = tuple(r['link_change']['after'])
                        if (not all(type(i) is int and 0 <= i < 2**63 for i in before + after)
                                or not link_transition(before, after)
                                or not cutoff <= after[8] / 1e9 <= now):
                            continue
                    except (KeyError, ValueError, TypeError, RecursionError):
                        continue
                    key = after[:2]
                    previous = receipts.get(key)
                    base = previous[1] if previous is not None and previous[0] == before else before[8]
                    if previous is None and len(receipts) >= MAX_LINK_RECEIPTS:
                        return {}  # Exhaustion must not expand deletion eligibility.
                    receipts[key] = (after, base)
    finally:
        os.close(fd)
    return receipts


def task_stamp(s, receipts):
    if receipts and stat.S_ISREG(s.st_mode):
        receipt = receipts.get((s.st_dev, s.st_ino))
        current = (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid,
                   s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        if receipt is not None and current == receipt[0]:
            return max(s.st_mtime_ns, receipt[1]) / 1e9
    return stamp(s)


def inside(p, base):
    return p == base or p.startswith(base.rstrip('/') + '/')


def intersects(a, b):
    return inside(a, b) or inside(b, a)


def decode_mount(s):
    return re.sub(r'\\([0-7]{3})', lambda m: chr(int(m.group(1), 8)), s)


def boundaries():
    """Both mount destinations AND source filesystem roots (same-disk binds)."""
    result = set()
    with open('/proc/self/mountinfo') as f:
        for line in f:
            fields = line.split()
            if len(fields) < 7:
                raise Unsafe('malformed mountinfo')
            for value in (fields[3], fields[4]):
                p = decode_mount(value)
                if inside(p, str(ROOT)):
                    result.add(p)
    # Protect configured bind sources even if temporarily not mounted.
    with open('/etc/fstab') as f:
        for line in f:
            fields = line.split()
            if line.lstrip().startswith('#') or len(fields) < 4:
                continue
            source = decode_mount(fields[0])
            if inside(source, str(ROOT)) and ('bind' in fields[3].split(',') or
                                                'rbind' in fields[3].split(',')):
                result.add(source)
    return result


# Linux POSIX ACL xattr format. The sole named writer is isp (host UID 1000).
# Pin the complete ACL so group/other writers or inheritance cannot slip in.
TASK_ROOT_ACL = struct.pack(
    '<I' + 'HHI' * 5, 2,
    0x01, 7, 0xffffffff,  # owner (root)
    0x02, 7, 1000,        # named user (isp)
    0x04, 5, 0xffffffff,  # owning group (root)
    0x10, 7, 0xffffffff,  # ACL mask
    0x20, 5, 0xffffffff,  # other
)


def task_root_access_ok(fd, s):
    if (s.st_uid, s.st_gid, stat.S_IMODE(s.st_mode)) != (0, 0, 0o1775):
        return False
    try:
        if os.getxattr(fd, 'system.posix_acl_access') != TASK_ROOT_ACL:
            return False
    except OSError as e:
        if e.errno == errno.ENODATA:
            return False
        raise
    try:
        os.getxattr(fd, 'system.posix_acl_default')
    except OSError as e:
        if e.errno == errno.ENODATA:
            return True
        raise
    return False


def open_physical(path, secure=False):
    """Open absolute directory component by component without following links."""
    fd = os.open('/', DIR_FLAGS)
    try:
        path = Path(path)
        parts = path.parts[1:]
        for index, part in enumerate(parts):
            child = os.open(part, DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
            s = os.fstat(fd)
            if secure and (s.st_uid != 0 or s.st_mode & 0o022):
                if not (path == TASK_ROOT and index == len(parts) - 1
                        and task_root_access_ok(fd, s)):
                    raise Unsafe('unsafe control directory: ' + str(path))
        return fd
    except BaseException:
        os.close(fd)
        raise


@contextlib.contextmanager
def acquire_locks(inherited=None):
    fds = []
    try:
        for index, path in enumerate(LOCKS):
            # No lock creation/replacement/truncation by this helper.
            st = os.lstat(path)
            if not stat.S_ISREG(st.st_mode) or st.st_uid or st.st_nlink != 1 or st.st_mode & 0o002:
                raise Unsafe('unsafe lock: ' + path)
            fd = os.dup(inherited) if index == 0 and inherited is not None else os.open(path, os.O_RDWR | os.O_NOFOLLOW)
            fds.append(fd)
            if signature(os.fstat(fd)) != signature(st):
                raise Unsafe('lock identity mismatch: ' + path)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if signature(os.lstat(path)) != signature(st):
                raise Unsafe('lock replaced: ' + path)
        yield
    finally:
        for fd in reversed(fds):
            os.close(fd)


def unit_names(rootfd):
    for name in sorted(os.listdir(rootfd)):
        if name == 'AGENTS.md':
            continue  # Policy document, not task payload.
        try:
            s = os.stat(name, dir_fd=rootfd, follow_symlinks=False)
        except FileNotFoundError:
            continue  # A task owner removed their entry after readdir.
        if name in COLLECTIONS and stat.S_ISDIR(s.st_mode):
            fd = os.open(name, DIR_FLAGS, dir_fd=rootfd)
            try:
                for child in sorted(os.listdir(fd)):
                    yield name + '/' + child
            finally:
                os.close(fd)
        else:
            yield name


def inventory(rootfd, rel, blocked):
    """Metadata-only snapshot. lstat symlinks themselves, never their targets."""
    rows = {}
    device = os.fstat(rootfd).st_dev
    def visit(parentfd, name, relative, depth):
        if depth > MAX_DEPTH or len(rows) >= MAX_ENTRIES:
            raise Unsafe('inventory safety limit')
        path = str(ROOT / relative)
        if any(intersects(path, boundary) for boundary in blocked):
            raise Unsafe('production bind source or mount boundary: ' + path)
        s = os.stat(name, dir_fd=parentfd, follow_symlinks=False)
        if s.st_dev != device:
            raise Unsafe('different filesystem: ' + path)
        rows[relative] = s
        if stat.S_ISDIR(s.st_mode):
            fd = os.open(name, DIR_FLAGS, dir_fd=parentfd)
            try:
                if identity(os.fstat(fd)) != identity(s):
                    raise Unsafe('directory changed while opening')
                for child in sorted(os.listdir(fd)):
                    visit(fd, child, relative + '/' + child, depth + 1)
                if signature(os.fstat(fd)) != signature(s):
                    raise Unsafe('directory changed during inventory')
            finally:
                os.close(fd)
    if '/' in rel:
        parent, name = rel.split('/')
        fd = os.open(parent, DIR_FLAGS, dir_fd=rootfd)
        try:
            visit(fd, name, rel, 0)
        finally:
            os.close(fd)
    else:
        visit(rootfd, rel, rel, 0)
    return rows


class Journal:
    def __enter__(self):
        AUDIT.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.dirfd = open_physical(AUDIT, secure=True)
        self.fd = None
        try:
            try:
                s = os.stat('audit.jsonl', dir_fd=self.dirfd, follow_symlinks=False)
                if not stat.S_ISREG(s.st_mode) or s.st_uid or s.st_nlink != 1 or s.st_mode & 0o077:
                    raise Unsafe('unsafe audit log')
                if s.st_size >= 16 * 1024 * 1024:
                    os.rename('audit.jsonl', 'audit.previous.jsonl', src_dir_fd=self.dirfd, dst_dir_fd=self.dirfd)
            except FileNotFoundError:
                pass
            self.fd = os.open('audit.jsonl', os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600, dir_fd=self.dirfd)
            s = os.fstat(self.fd)
            if not stat.S_ISREG(s.st_mode) or s.st_uid or s.st_nlink != 1 or s.st_mode & 0o077:
                raise Unsafe('unsafe audit descriptor')
            return self
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def log(self, data):
        data = dict(data, policy=POLICY, at=time.time())
        buf = (json.dumps(data, sort_keys=True) + '\n').encode('utf-8')
        while buf:
            n = os.write(self.fd, buf)
            if n <= 0:
                raise OSError('audit short write')
            buf = buf[n:]
        os.fsync(self.fd)

    def __exit__(self, *args):
        if self.fd is not None:
            os.close(self.fd)
        os.close(self.dirfd)


def delete_unit(rootfd, rel, rows, journal, result, blocked, own_links=None, receipts=None):
    """Delete only snapshotted entries, dirfd-relative, no recursive rm/rmtree."""
    fresh = inventory(rootfd, rel, blocked)
    own_links = {} if own_links is None else own_links
    if set(fresh) != set(rows):
        raise Unsafe('unit changed after plan')
    effective = []
    for path, current in fresh.items():
        old = rows[path]
        recorded = own_links.get((current.st_dev, current.st_ino))
        # Only a ctime/nlink change observed through OUR held O_PATH FD may be
        # attributed to cleanup. Any identity/content/mode/mtime mismatch fails.
        ours = (recorded is not None and signature(current) == recorded['after']
                and signature(old) == recorded['initial'])
        if signature(current) != signature(old) and not ours:
            raise Unsafe('unit changed after plan')
        effective.append(recorded['stamp'] if ours else task_stamp(current, receipts))
    if max(effective) >= result['cutoff']:
        raise Unsafe('unit refreshed after plan')
    rows = fresh
    digest = hashlib.sha256(json.dumps([(p, signature(rows[p])) for p in sorted(rows)]).encode()).hexdigest()
    journal.log({'event': 'delete-intent', 'unit': str(ROOT / rel), 'entries': len(rows), 'manifest_sha256': digest})
    # Track changes to hardlinked inodes made by our own unlinks, not arbitrary writers.
    changed_links = {}
    child_map = {}
    for path in rows:
        parent, _, child = path.rpartition('/')
        child_map.setdefault(parent, []).append(child)
    def remove(parentfd, name, relative):
        expected = rows[relative]
        current = os.stat(name, dir_fd=parentfd, follow_symlinks=False)
        key = (current.st_dev, current.st_ino)
        want = changed_links.get(key, signature(expected))
        if signature(current) != want:
            raise Unsafe('entry changed before removal: ' + relative)
        if stat.S_ISDIR(current.st_mode):
            fd = os.open(name, DIR_FLAGS, dir_fd=parentfd)
            try:
                if signature(os.fstat(fd)) != signature(current):
                    raise Unsafe('directory replaced')
                children = sorted(os.listdir(fd))
                expected_children = sorted(child_map.get(relative, []))
                if children != expected_children:
                    raise Unsafe('directory entries changed')
                for child in children:
                    remove(fd, child, relative + '/' + child)
                if os.listdir(fd):
                    raise Unsafe('new entry created during deletion')
                if identity(os.stat(name, dir_fd=parentfd, follow_symlinks=False)) != identity(current):
                    raise Unsafe('directory path replaced')
                os.rmdir(name, dir_fd=parentfd)
                result['removed_directories'] += 1
            finally:
                os.close(fd)
        else:
            # Open a metadata FD to observe nlink/ctime after unlink without reading
            # payload or following symlinks, including sockets, FIFOs and device nodes.
            fd = os.open(name, os.O_PATH | os.O_NOFOLLOW, dir_fd=parentfd)
            try:
                if signature(os.fstat(fd)) != signature(current):
                    raise Unsafe('leaf replaced')
                os.unlink(name, dir_fd=parentfd)
                after = signature(os.fstat(fd))
                changed_links[key] = after
                before = signature(current)
                if (current.st_nlink > 1 and before[:-2] == after[:-2]
                        and before[-1] == after[-1] + 1 and before[-2] <= after[-2]):
                    previous = own_links.get(key)
                    if previous is None or previous['after'] != signature(current):
                        previous = dict(initial=signature(current), stamp=task_stamp(current, receipts))
                    previous['after'] = after
                    own_links[key] = previous
                result['removed_files'] += 1
                if current.st_nlink == 1:
                    result['unlinked_allocated_bytes'] += current.st_blocks * 512
            finally:
                os.close(fd)
    if '/' in rel:
        parent, name = rel.split('/')
        fd = os.open(parent, DIR_FLAGS, dir_fd=rootfd)
        try:
            remove(fd, name, rel)
        finally:
            os.close(fd)
    else:
        remove(rootfd, rel, rel)
    journal.log({'event': 'removed-unit', 'unit': str(ROOT / rel), 'entries': len(rows)})


def run(mode, inherited=None):
    now = time.time()
    result = dict(policy=POLICY, mode=mode, at=now, cutoff=now-KEEP_SECONDS,
                  candidates=[], recent=[], skipped=[], removed_units=[], removed_files=0,
                  removed_directories=0, unlinked_allocated_bytes=0, errors=[])
    with acquire_locks(inherited):
        rootfd = open_physical(ROOT, secure=True)
        try:
            blocked = boundaries()
            try:
                receipts = backup_link_receipts(result['cutoff'], now)
            except OSError:
                receipts = {}
            result['backup_link_receipts'] = len(receipts)
            plans = []
            for rel in unit_names(rootfd):
                try:
                    rows = inventory(rootfd, rel, blocked)
                    latest = max(task_stamp(s, receipts) for s in rows.values())
                    if latest >= result['cutoff']:
                        result['recent'].append(str(ROOT / rel))
                        continue
                    result['candidates'].append(dict(path=str(ROOT / rel), latest_update=latest,
                                                     entries=len(rows), allocated_bytes=sum(s.st_blocks*512 for s in rows.values())))
                    if mode == 'clean':
                        plans.append((rel, rows))
                except (OSError, Unsafe) as e:
                    item = dict(path=str(ROOT / rel), reason=str(e))
                    result['skipped'].append(item)
                    if 'bind source or mount boundary' not in str(e) and 'different filesystem' not in str(e):
                        result['errors'].append(item)
            if mode == 'clean':
                with Journal() as journal:
                    journal.log({'event': 'run-start', 'cutoff': result['cutoff'], 'candidates': len(plans), 'skipped': result['skipped']})
                    own_links = {}
                    for rel, rows in plans:
                        try:
                            # Reread mount table before each unit; locks serialize all
                            # known publishers, but task-level process use is NOT a pin.
                            delete_unit(rootfd, rel, rows, journal, result, boundaries(), own_links, receipts)
                            result['removed_units'].append(str(ROOT / rel))
                        except (OSError, Unsafe) as e:
                            result['errors'].append(dict(path=str(ROOT / rel), reason=str(e)))
                            journal.log({'event': 'unit-stopped', 'unit': str(ROOT / rel), 'reason': str(e)})
                    journal.log(dict(event='run-finished', removed_units=len(result['removed_units']),
                                     removed_files=result['removed_files'], removed_directories=result['removed_directories'],
                                     unlinked_allocated_bytes=result['unlinked_allocated_bytes'], errors=result['errors']))
        finally:
            os.close(rootfd)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=('plan', 'clean'))
    p.add_argument('--host-lock-fd', type=int)
    args = p.parse_args()
    if os.geteuid() != 0 or (args.host_lock_fd is not None and args.host_lock_fd < 3):
        p.error('root and valid inherited lock required')
    try:
        result = run(args.mode, args.host_lock_fd)
    except BlockingIOError:
        print(json.dumps(dict(policy=POLICY, mode=args.mode, deferred='shared lock busy; retry next run')))
        return 0
    except (OSError, Unsafe) as e:
        print(json.dumps(dict(policy=POLICY, mode=args.mode, error=str(e))))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    sys.exit(main())
