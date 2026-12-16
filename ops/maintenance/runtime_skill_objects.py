"""Offline, single-writer skill object snapshots. No live migration, links or GC.

The caller owns a fresh private directory and pins the returned index digest.
Objects never confer installation authority. Restore into a NEW directory only.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

from runtime_skill_stages import MARKER, canonical, host, journals, read, require, safe, sha, tree


def _copy(source, sig, target, mode, expected):
    digest = hashlib.sha256()
    fd = os.open(str(source), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as src, target.open('xb') as dst:
        require(safe.signature(os.fstat(fd)) == sig, 'source-replaced')
        remaining = sig[6]
        while remaining:
            chunk = src.read(min(1048576, remaining))
            require(chunk, 'short-object')
            remaining -= len(chunk)
            digest.update(chunk)
            dst.write(chunk)
        require(not src.read(1) and safe.signature(os.fstat(fd)) == sig == safe.signature(source.lstat()), 'source-changed')
        require(digest.hexdigest() == expected, 'object-hash')
        os.fchmod(dst.fileno(), mode)


def _child(root, name):
    p = Path(name)
    require(p.parts and not p.is_absolute() and '..' not in p.parts and str(p) == name, 'relative-path')
    return root / p


def _index(paths, repo, pin):
    host.directory(paths, repo/'objects')
    index = repo/'index.json'
    sig = safe.signature(safe.regular(index))
    require(sig[6] <= 16*1024**2 and safe.digest(index, sig) == pin, 'index-pin')
    data, actual = read(paths, index)
    require(sig == actual and data['schema'] == 1, 'index-changed')
    return data


def _journal(paths, path):
    require(not os.path.lexists(path.parent/'installer.lock'), 'installing')
    j, sig = read(paths, path)
    checksum = j.pop('journalSha256')
    require(j['formatVersion'] == 3 and sha(b'cyf.skill.journal.v3\0'+canonical(j)) == checksum, 'journal')
    scope = {k:j['scope'][k] for k in ('schemaVersion','profileId','agentId','apiOrigin')}
    encoded = json.dumps(scope, ensure_ascii=False, separators=(',', ':')).encode()
    require(scope['schemaVersion'] == 1 and j['scope']['digest'] == 'sha256:'+sha(b'CYF_SKILL_INSTALL_SCOPE_V1\0'+encoded), 'scope')
    return j, sig


def capture(paths, repo):
    """Capture an isolated generation. A failed generation has no published pin."""
    host.directory(paths, repo.parent)
    repo.mkdir(mode=0o700)
    objects = repo/'objects'
    objects.mkdir(mode=0o700)
    usage = safe.proc.snapshot(paths.proc)
    packages, sources, seen, records = {}, {}, set(), {}
    logical = 0
    for journal, _ in journals(paths):
        j, records[journal] = _journal(paths, journal)
        scope = j['scope']['digest']
        require(scope not in packages, 'duplicate-scope')
        packages[scope] = {}
        for key, item in j['installations'].items():
            require(key == item['target']['skillInstallationId'].encode().hex() and key, 'installation')
            root = journal.parent/'packages'/key
            marker, marker_sig = read(paths, root/MARKER)
            require(marker == item['marker'] and marker['scopeDigest'] == scope and marker['target'] == item['target'], 'marker')
            digest, files, dirs = tree(paths, root, usage)
            require(digest == item['packageTreeDigest'] == marker['packageTreeDigest'], 'tree')
            rows = []
            for row in files:
                p, sig = Path(row['path']), row['signature']
                name = str(p.relative_to(root))
                require(name != MARKER or sig == marker_sig, 'marker-changed')
                logical += sig[6]
                sources[p] = sig
                # The scope marker is never shared between installations.
                if name == MARKER:
                    with os.fdopen(os.open(str(p), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
                        require(safe.signature(os.fstat(f.fileno())) == sig, 'marker-replaced')
                        raw = f.read(sig[6]+1)
                        require(len(raw) == sig[6] and json.loads(raw) == marker, 'marker-content')
                    rows.append([name, stat.S_IMODE(sig[2]), None, raw.hex()])
                    continue
                obj = safe.digest(p, sig)
                if obj not in seen:
                    _copy(p, sig, objects/obj, 0o400, obj)
                    seen.add(obj)
                rows.append([name, stat.S_IMODE(sig[2]), obj, None])
            sources.update({Path(p):sig for p,sig in dirs})
            packages[scope][key] = dict(tree=digest, files=rows, directories=[
                [str(Path(p).relative_to(root)), stat.S_IMODE(sig[2])] for p,sig in reversed(dirs)])
    for path, sig in sources.items():
        require(safe.signature(path.lstat()) == sig, 'source-changed')
    for journal, sig in records.items():
        require(_journal(paths, journal)[1] == sig, 'journal-changed')
    require(records and set(records) == {p for p,_ in journals(paths)}, 'fleet-changed')
    raw = canonical(dict(schema=1, packages=packages))
    require(len(raw) <= 16*1024**2, 'index-size')
    with (repo/'index.json').open('xb') as out:
        out.write(raw)
        os.fchmod(out.fileno(), 0o400)
    pin = sha(raw)
    _index(paths, repo, pin)
    return dict(indexSha256=pin, scopes=len(packages), packages=sum(map(len, packages.values())),
                objects=len(seen), sourceBytes=logical, repositoryBytes=len(raw)+sum(p.stat().st_size for p in objects.iterdir()))


def materialize(paths, repo, pin, scope, key, destination):
    """Return a verified independent tree in an empty, caller-owned private parent."""
    packages = _index(paths, repo, pin)['packages']
    require(scope in packages and key in packages[scope], 'unknown-installation')
    descriptor = packages[scope][key]
    parent = destination.parent
    require(destination.is_absolute() and destination.name not in ('', '.', '..') and '..' not in parent.parts, 'destination')
    st = host.directory(paths, parent)
    require(not st.st_mode & 0o077 and not os.path.lexists(destination), 'destination')
    with tempfile.TemporaryDirectory(dir=str(parent)) as tmp:
        root = Path(tmp)/'package'
        for name, mode in descriptor['directories']:
            path = root if name == '.' else _child(root, name)
            path.mkdir(mode=0o700)
            path.chmod(mode)
        for name, mode, obj, inline in descriptor['files']:
            path = _child(root, name)
            if name == MARKER:
                with path.open('xb') as f:
                    f.write(bytes.fromhex(inline))
                    os.fchmod(f.fileno(), mode)
            else:
                require(re.fullmatch('[0-9a-f]{64}', obj), 'object-id')
                source = repo/'objects'/obj
                sig = safe.signature(safe.regular(source))
                require(stat.S_IMODE(sig[2]) == 0o400 and not safe.mounted(paths, source), 'object-mode')
                _copy(source, sig, path, mode, obj)
        marker, _ = read(paths, root/MARKER)
        require(marker['scopeDigest'] == scope and marker['target']['skillInstallationId'].encode().hex() == key, 'restored-identity')
        require(tree(paths, root, safe.proc.snapshot(paths.proc))[0] == descriptor['tree'] == marker['packageTreeDigest'], 'restored-tree')
        require(not os.path.lexists(destination), 'destination')
        root.rename(destination)
