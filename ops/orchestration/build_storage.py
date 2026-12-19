"""Local build storage policy: keep generated files off memory filesystems."""
import os
import re
from pathlib import Path
import shlex
import subprocess


def require_disk(path):
    """Check the actual filesystem, including symlinks/bind mounts and new paths."""
    ancestor = Path(path).resolve()
    while not ancestor.exists():
        ancestor = ancestor.parent
    kind = subprocess.check_output(
        ['stat', '-f', '-c', '%T', '--', str(ancestor)],
        universal_newlines=True).strip()
    if kind in ('tmpfs', 'ramfs'):
        raise ValueError('local build storage must not use {}: {}'.format(kind, path))


def build_environment(output, inherited=None):
    """Use batch-owned disk scratch instead of inherited /tmp or TMPDIR."""
    scratch = build_write_path(Path(output) / 'tmp', "task")
    require_disk(scratch)
    scratch.mkdir(mode=0o700, parents=True, exist_ok=True)
    env = dict(os.environ if inherited is None else inherited)
    for key in ('TMPDIR', 'TMP', 'TEMP'):
        env[key] = str(scratch)
    # Java does not use TMPDIR on Linux; retain unrelated caller options.
    options = shlex.split(env.get('JAVA_TOOL_OPTIONS', ''))
    options = [v for v in options if not v.startswith('-Djava.io.tmpdir=')]
    options.append('-Djava.io.tmpdir=' + str(scratch))
    env['JAVA_TOOL_OPTIONS'] = ' '.join(shlex.quote(v) for v in options)
    return env


# BEGIN VERIFIED HOST LAYOUT ALIASES
# A relocation is an explicit, inode-bound host fact, not permission to follow
# arbitrary symlinks or to mutate historical build/deployment evidence.
import json as _layout_json
import stat as _layout_stat
_LAYOUT_MANIFEST = Path('/usr/local/libexec/cyf/host-layout.json')
_LAYOUT_STATE = Path('/home/isp/state')
_LAYOUT_TARGETS = (Path('/home/isp/tasks'), Path('/home/isp/cache'))
_layout_cache = None

def _layout_signature(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid,
            s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def _layout_mappings():
    global _layout_cache
    try:
        st = _LAYOUT_MANIFEST.lstat()
    except FileNotFoundError:
        return []  # Unmodified worker/other hosts have no relocation policy.
    if (not _layout_stat.S_ISREG(st.st_mode) or st.st_uid != 0 or
            st.st_mode & 0o022 or st.st_nlink != 1 or st.st_size > 2 * 1024 * 1024):
        raise ValueError('unsafe host layout manifest')
    for ancestor in _LAYOUT_MANIFEST.parents:
        a = ancestor.lstat()
        if (not _layout_stat.S_ISDIR(a.st_mode) or a.st_uid != 0 or a.st_mode & 0o022):
            raise ValueError('unsafe host layout manifest ancestor')
    key = _layout_signature(st)
    if _layout_cache is not None and _layout_cache[0] == key:
        return _layout_cache[1]
    fd = os.open(str(_LAYOUT_MANIFEST), os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd) as stream:
        if _layout_signature(os.fstat(stream.fileno())) != key:
            raise ValueError('host layout manifest replaced')
        value = _layout_json.load(stream)
        if _layout_signature(os.fstat(stream.fileno())) != key:
            raise ValueError('host layout manifest changed')
    if _layout_signature(_LAYOUT_MANIFEST.lstat()) != key:
        raise ValueError('host layout manifest changed')
    if (not isinstance(value, dict) or value.get('version') != 1 or
            not isinstance(value.get('mappings'), list) or len(value['mappings']) > 1024):
        raise ValueError('unknown host layout manifest')
    result = []; seen = set()
    for row in value['mappings']:
        if not isinstance(row, dict):
            raise ValueError('invalid host layout entry')
        source, target = Path(row['source']), Path(row['destination'])
        if (not source.is_absolute() or not target.is_absolute() or
                '..' in source.parts or '..' in target.parts or
                str(source) != row['source'] or str(target) != row['destination'] or
                _LAYOUT_STATE not in source.parents or
                not any(root in target.parents for root in
                        _LAYOUT_TARGETS + (_LAYOUT_STATE.parent / 'release-inputs',)) or
                source in seen or row.get('kind') not in ('file', 'directory') or
                any(type(row.get(k)) is not int for k in ('device', 'inode', 'uid', 'gid', 'mode'))):
            raise ValueError('invalid host layout binding')
        seen.add(source); result.append((source, target, row))
    result.sort(key=lambda x: -len(x[0].parts))
    _layout_cache = key, result
    return result

def canonical_host_path(value):
    """Translate only a registered legacy root, then retain all suffix guards."""
    path = Path(value)
    if not path.is_absolute() or '..' in path.parts:
        return path
    for source, target, row in _layout_mappings():
        if path != source and source not in path.parents:
            continue
        try:
            old = source.lstat()
        except FileNotFoundError:
            return path  # Not migrated, absent legacy task; do not adopt new data.
        if not _layout_stat.S_ISLNK(old.st_mode):
            return path  # Pre-switch or recreated legacy directory: no redirect.
        if old.st_uid != 0 or old.st_nlink != 1 or os.readlink(str(source)) != str(target):
            raise ValueError('legacy layout alias differs from authorized target')
        for parent in (target.parent,) + tuple(target.parent.parents):
            s = parent.lstat()
            if not _layout_stat.S_ISDIR(s.st_mode):
                raise ValueError('symlink in relocated root ancestor')
        now = target.lstat()
        correct_kind = _layout_stat.S_ISDIR(now.st_mode) if row['kind'] == 'directory' else _layout_stat.S_ISREG(now.st_mode)
        if (not correct_kind or (now.st_dev, now.st_ino, now.st_uid, now.st_gid,
                                 _layout_stat.S_IMODE(now.st_mode)) !=
                (row['device'], row['inode'], row['uid'], row['gid'], row['mode'])):
            raise ValueError('relocated root identity changed')
        if path != source and row['kind'] != 'directory':
            raise ValueError('non-directory legacy root')
        return target / path.relative_to(source)
    return path
# END VERIFIED HOST LAYOUT ALIASES



def controller_layout():
    """A provisioned layout (even empty) distinguishes controller from worker."""
    if not os.path.lexists(_LAYOUT_MANIFEST):
        return False
    _layout_mappings()  # Fail closed if the installed manifest is unsafe.
    return True


def _mount_paths():
    with open('/proc/self/mountinfo', encoding='utf-8', errors='surrogateescape') as stream:
        for line in stream:
            fields = line.split()
            if len(fields) < 7:
                raise ValueError('malformed mountinfo')
            yield tuple(Path(re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), field))
                        for field in fields[3:5])


def build_write_path(value, role):
    """Confine managed writes while preserving existing external scratch and workers."""
    roots = dict(zip(('task', 'cache'), _LAYOUT_TARGETS))
    root = roots[role]
    path = canonical_host_path(value)
    if not controller_layout():
        return path
    if not path.is_absolute() or '..' in path.parts or path != path.resolve():
        raise ValueError('build write path must be physical and absolute: {}'.format(path))
    home = _LAYOUT_STATE.parent
    if (path == home or home in path.parents) and root not in path.parents:
        raise ValueError('managed build {} writes must be below {}: {}'.format(role, root, path))
    # A same-device bind (e.g. /var/lib) need not change realpath or st_dev.
    # Reject binds from another /home/isp role, and any submount in the role tree.
    for origin, mounted in _mount_paths():
        if path == mounted or mounted in path.parents:
            backing = origin / path.relative_to(mounted)
            if mounted != Path('/') and (backing == home or home in backing.parents) and backing != path:
                raise ValueError('build write path uses a managed bind alias: {}'.format(path))
            if mounted == root or root in mounted.parents:
                raise ValueError('build write path crosses a managed storage mount: {}'.format(path))
    return path
