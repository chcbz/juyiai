"""Verified same-host layout aliases; no arbitrary symlink normalization."""
import os
from pathlib import Path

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
