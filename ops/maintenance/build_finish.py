#!/usr/bin/python3
"""ECS: retire an explicitly finished SSH package or a superseded installed copy.
No task discovery, age heuristic or recursive task deletion. Run outside release locks.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rebuildable_cache_cleanup as safe
import tasks_ttl_cleanup as tasks

P = safe.Paths()
STATE = P.state/'build-finish'
NAMES = {'api.tar': 'api', 'web.tgz': 'web'}


def require(condition, reason):
    if not condition:
        raise safe.Unsafe(reason)


def scope(p):
    parts = p.relative_to(tasks.ROOT).parts
    require((len(parts) == 3 or (len(parts) == 4 and parts[1] == 'final')) and parts[0] not in tasks.COLLECTIONS and
            re.fullmatch(r'(cyf|jyt|workbench|hall)-[\w.-]+', parts[0]) and
            re.fullmatch(r'[a-zA-Z0-9][\w.-]*', parts[-2]) and p.name in NAMES,
            'not a direct SSH return package')
    require(not any(tasks.intersects(str(p.parent), b) for b in tasks.boundaries()), 'mount or binding')
    return NAMES[p.name]


def inputs(p, expected, register=False):
    component = scope(p)
    batch = p.parent
    api = component == 'api'
    st = safe.guard(P, p, tasks.ROOT)
    result = batch/('worker-result.json' if api else 'result.json')
    transport = batch/('transport/transport.json' if api else 'transport.json')
    for path in (result, transport):
        safe.guard(P, path, tasks.ROOT)
    doc, ds = safe.artifact_document(result)
    tx, ts = safe.artifact_document(transport)
    src = {k: doc['source'][k] for k in ('commit', 'tree')}
    require(doc['status'] == 'BUILT' and doc['sourceUnchanged'] is True and
            tx['format'] == 'cyf-local-remote-build-transport-v1' and tx['sourceKind'] == 'LOCAL' and
            all(re.fullmatch('[0-9a-f]{40}', v) and tx['sources'][component][k] == v for k,v in src.items()),
            'incomplete build or source mismatch')
    payload = None
    outer = doc['artifact']
    if api:
        pack = doc['package']
        payload = pack['applicationJarSha256']
        require(pack['format'] == 'cyf-api-local-package-v1' and payload == outer['sha256'] and
                all(pack['identity'][k] == v for k,v in src.items()), 'API identity mismatch')
        outer = pack['package']
    require(re.fullmatch('[0-9a-f]{64}', expected) and outer['sha256'] == expected and
            outer.get('size', st.st_size) == st.st_size and Path(outer['path']).name == p.name,
            'finish digest or size mismatch')
    src['payload_sha256'] = payload
    pins, rs = safe.artifact_record(P, component)
    if register:
        return safe.signature(st), ds, ts, rs, pins, src
    require(not safe.artifact_pinned(src, outer, p, batch, pins) and outer['path'] not in pins and
            str(safe.layout.canonical_host_path(outer['path'])) not in pins and str(batch.parent) not in pins,
            'current or rollback pin')
    return safe.signature(st), ds, ts, rs, pins, src


def check_dist(batch, sha, src, documents):
    manifest = 'cyf-local-build.json'
    path = P.state/'retained-artifact-evidence'/sha/(hashlib.sha256(manifest.encode()).hexdigest()+'.document')
    safe.regular(path)
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == documents[manifest], 'manifest mismatch')
    doc = json.loads(data)
    require(all(doc['source'][k] == src[k] for k in ('commit','tree')), 'manifest source mismatch')
    files = doc['files']
    fd = tasks.open_physical(batch)
    try:
        rows = tasks.inventory(fd, 'dist', set())
    finally:
        os.close(fd)
    require(stat.S_ISDIR(rows['dist'].st_mode) and files and
            {k[5:] for k,s in rows.items() if not stat.S_ISDIR(s.st_mode)} == set(files), 'extra or missing files')
    dirs = {'dist'}
    for name, info in files.items():
        file = batch/'dist'/name
        dirs.update(str(x.relative_to(batch)) for x in file.parents if batch in x.parents)
        st = safe.guard(P, file, tasks.ROOT)
        require(st.st_size == info['size'] and safe.digest(file, safe.signature(st)) == info['sha256'], 'dist drift')
    require(dirs == {k for k,s in rows.items() if stat.S_ISDIR(s.st_mode)}, 'unexpected directories')
    return rows


class Journal:
    def __init__(self, p, sha):
        self.path = p
        self.sha = sha

    def log(self, event):
        safe.atomic_json(STATE/(self.sha+'.'+event['event']+'.json'),
                         dict(event, package=str(self.path), sha256=self.sha, at=time.time()))


def finish(p, sha, apply):
    before = inputs(p, sha)
    sig, _, _, _, pins, src = before
    require(not safe.used(safe.proc.snapshot(), p.parent), 'batch in use')
    require(safe.digest(p, sig) == sha, 'content changed')
    tokens, payload, docs = safe.inspect_output(P, p, sig, preserve=apply)
    require(docs and not tokens.intersection(pins) and payload == src['payload_sha256'] and
            {src['commit'],src['tree']} <= tokens, 'missing evidence, conflicting pin or source mismatch')
    if not apply:
        return {'eligible_package': str(p), 'sha256': sha}
    rows = None
    if p.name == 'web.tgz' and os.path.lexists(str(p.parent/'dist')):
        rows = check_dist(p.parent, sha, src, docs)
    journal = Journal(p, sha)
    result = dict(cutoff=time.time(), removed_directories=0, removed_files=0, unlinked_allocated_bytes=0)
    with tasks.acquire_locks():
        require(inputs(p, sha) == before and not safe.used(safe.proc.snapshot(), p.parent), 'changed or busy')
        journal.log(dict(event='intent', source=src, signature=sig))
        fd = tasks.open_physical(p.parent)
        try:
            if rows:
                tasks.delete_unit(fd, 'dist', rows, journal, result, set())
            require(inputs(p, sha) == before and not safe.used(safe.proc.snapshot(), p), 'changed before unlink')
            require(safe.signature(os.stat(p.name, dir_fd=fd, follow_symlinks=False)) == sig, 'replaced')
            size = os.stat(p.name, dir_fd=fd, follow_symlinks=False).st_blocks*512
            os.unlink(p.name, dir_fd=fd)
            os.fsync(fd)
        finally:
            os.close(fd)
        result['unlinked_allocated_bytes'] += size
        result['removed_files'] += 1
        journal.log(dict(result, event='removed'))
    return dict(result, package=str(p))


def register_finished(p, sha):
    # Owner explicitly releases this batch. A live pin can still delay removal.
    before = inputs(p, sha, register=True)
    require(safe.digest(p, before[0]) == sha, 'content changed')
    with tasks.acquire_locks():
        require(inputs(p, sha, register=True) == before, 'changed during registration')
        pending = STATE/(scope(p)+'-'+sha+'.pending')
        safe.atomic_json(pending, dict(path=str(p), sha256=sha, size=before[0][6]))


def observe(component):
    # Keep exact installed identity while pinned. Only a subsequent verified
    # release can retire it; BUILT alone is never equivalent to finished.
    with tasks.acquire_locks():
        _, sig = safe.artifact_record(P, component)
        doc, current = safe.artifact_document(P.artifact_records[component])
        require(sig == current and doc['source_kind'] == 'LOCAL', 'record changed')
        package = doc['package']
        sha = package['sha256']
        require(re.fullmatch('[0-9a-f]{64}', sha), 'invalid package')
        pending = STATE/(component+'-'+sha+'.pending')
        p = Path(package['path'])
        if p.name in NAMES and tasks.ROOT in p.parents and NAMES[p.name] == component:
            require(scope(p) == component, 'unexpected component')
            safe.atomic_json(pending, package)
    for entry in sorted(STATE.glob(component+'-*.pending')):
        if entry == pending:
            continue
        try:
            receipt, _ = safe.artifact_document(entry)
            path = Path(receipt['path'])
            require(scope(path) == component and entry.name == component+'-'+receipt['sha256']+'.pending', 'queue drift')
            if os.path.lexists(str(path)):
                print(json.dumps(finish(path, receipt['sha256'], True)))
            entry.unlink()
        except BlockingIOError:
            raise
        except Exception as exc:
            print('deferred', entry.name, str(exc), file=sys.stderr)


def observe_event():
    # A single receipt can arrive while deploy still owns the locks. Retry only
    # unfinished components, outside all locks, with no idle timer. Persistent contention returns EX_TEMPFAIL.
    pending = ['api', 'web']
    for delay in (0, 3, 12, 30, 60, 90, 120):
        if delay:
            time.sleep(delay)
        for component in pending[:]:
            try:
                observe(component)
            except BlockingIOError:
                continue
            except safe.Unsafe as exc:
                print('deferred', component, str(exc), file=sys.stderr)
            pending.remove(component)
        if not pending:
            return
    raise BlockingIOError('release locks still busy: ' + ', '.join(pending))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['observe','plan','finish','register'])
    parser.add_argument('package', nargs='?', type=Path)
    parser.add_argument('sha256', nargs='?')
    args = parser.parse_args()
    require(os.geteuid() == 0, 'root only')
    os.umask(0o077)
    if args.mode != 'plan':
        safe.physical(P.state)
        STATE.mkdir(mode=0o700, exist_ok=True)
        safe.physical(STATE)
    if args.mode == 'observe':
        try:
            observe_event()
        except BlockingIOError as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(os.EX_TEMPFAIL)
    else:
        require(args.package and args.sha256, 'exact package and digest required')
        if args.mode == 'register':
            register_finished(args.package, args.sha256)
        else:
            print(json.dumps(finish(args.package, args.sha256, args.mode == 'finish')))


if __name__ == '__main__':
    main()
