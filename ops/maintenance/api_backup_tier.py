#!/usr/bin/python3
"""Move only superseded API rollback JARs to the ECS encrypted 24h vault."""
import fcntl
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backup_ttl_cleanup as retention
import oss_cold_archive as cold
import tasks_ttl_cleanup as tasks
from oss_cold_archive import require

safe = retention.safe
ROOT = retention.ROOT/'flow-api'
AUDIT = retention.ROOT/'host-cleanup'/'oss-api'
LIVE = Path('/home/isp/hosts/cyf/api/cyf-api-kit.jar')


def current(paths):
    pins, sig = safe.artifact_record(paths, 'api')
    doc, read = safe.artifact_document(paths.artifact_records['api'])
    require(read == sig and doc['source_kind'] == 'LOCAL', 'unstable deployment')
    active = Path(doc['backup']).resolve()
    require(active.parent == ROOT and retention.API_NAME.fullmatch(active.name), 'unrecognized backup')
    active_sig = safe.signature(safe.regular(active))
    live_sig = safe.signature(safe.regular(LIVE))
    return active, active_sig, live_sig, doc['previous_sha256'], doc['candidate_sha256'], pins, sig


def candidate(paths, source, snapshot):
    require(source.parent == ROOT and retention.API_NAME.fullmatch(source.name), 'outside archive scope')
    require(source != snapshot[0] and str(source) not in snapshot[5], 'protected path')
    rows, stamp = retention.inventory(paths, source)
    sig = safe.signature(safe.regular(source))
    require(len(rows) == 1 and rows[0]['signature'] == sig and stamp < snapshot[0].stat().st_ctime
            and sig[2] == 0o100600 and 0 < sig[6] <= 1024**3, 'not a historical single JAR')
    require(not os.path.lexists(str(source)+'.expired.json'), 'retirement pending')
    return rows[0]


def prepare(paths, source, snapshot):
    row = candidate(paths, source, snapshot)
    require(not safe.used(safe.proc.snapshot(), source), 'busy backup')
    sha = safe.digest(source, row['signature'])
    require(sha not in snapshot[5], 'protected payload')
    return row, sha


def offload(paths, source, snapshot, skip_protected=False):
    try:
        row, sha = prepare(paths, source, snapshot)
    except (ValueError, safe.Unsafe, FileNotFoundError) as exc:
        if not skip_protected:
            raise
        print('preserved', source.name, str(exc), flush=True)
        return
    fs = os.statvfs('/')
    require(fs.f_bavail*fs.f_frsize >= 5*1024**3, 'insufficient staging space')
    # No release locks during hashing, network transfer or authenticated readback.
    ident = cold.verified_or_upload(source, sha)
    meta = cold.load(ident)
    require(meta['state'] == 'verified' and meta['sha'] == sha and meta['path'] == str(source)
            and (meta['size'],meta['ctime']) == (row['signature'][6],row['signature'][8]), 'invalid vault binding')
    record = dict(id=ident, path=str(source), sha256=sha, bytes=meta['size'], verified=meta['verified'])
    # Reuse the verified upload if another deployment holds a short-lived lock.
    for delay in (0, 3, 12, 30):
        if delay:
            time.sleep(delay)
        try:
            finalize(paths, source, snapshot, row, record)
            return
        except BlockingIOError:
            if delay == 30:
                raise


def finalize(paths, source, snapshot, row, record):
    ident = record['id']
    with tasks.acquire_locks():
        require(current(paths) == snapshot and candidate(paths, source, snapshot) == row, 'deployment or file changed')
        usage = safe.proc.snapshot()
        require(not safe.used(usage, source), 'busy before unlink')
        safe.atomic_json(AUDIT/(ident+'.intent.json'), record)
        reclaimed = retention.unlink_one(paths, row, usage)
        safe.atomic_json(AUDIT/(ident+'.moved.json'), dict(record, reclaimed=reclaimed, moved=time.time()))
        print('archived', source.name, ident, reclaimed, flush=True)


def run(apply):
    paths = safe.Paths()
    retention.checked_dir(paths, ROOT)
    if apply:
        # The installer emits several atomic receipts. No work is authorized until
        # its final receipt triggers the watcher again. Unknown states still fail.
        doc, _ = safe.artifact_document(paths.artifact_records['api'])
        if (isinstance(doc, dict) and doc.get('schema_version') == 4 and doc.get('source_kind') == 'LOCAL'
                and doc.get('status') in ('prepared', 'activating', 'active_pending', 'rolling_back')):
            print('deferred until confirmed API receipt:', doc['status'])
            return
    snapshot = current(paths)
    active, backup_sig, live_sig, previous, live = snapshot[:5]
    sources = [p for p in sorted(ROOT.glob('*.jar')) if p != active and retention.API_NAME.fullmatch(p.name)]
    if not sources:
        return
    require(safe.digest(active, backup_sig) == previous and safe.digest(LIVE, live_sig) == live, 'live/rollback drift')
    if apply:
        AUDIT.mkdir(mode=0o700, exist_ok=True)
        retention.checked_dir(paths, AUDIT)
        cold.private(cold.VAULT)
    for source in sources:
        if not apply:
            print('candidate', source.name, candidate(paths,source,snapshot)['signature'][6])
            continue
        with (cold.VAULT/'lock').open('a') as lock:
            # Wait only on the background transfer lane, never while holding deployment locks.
            fcntl.flock(lock, fcntl.LOCK_EX)
            require(current(paths) == snapshot, 'release changed while queued')
            offload(paths, source, snapshot, skip_protected=True)


if __name__ == '__main__':
    os.umask(0o077)
    require(os.geteuid() == 0 and sys.argv[1:] in (['plan'], ['archive']), 'expected root: plan or archive')
    try:
        run(sys.argv[1] == 'archive')
    except BlockingIOError:
        print('release busy; retry from current receipt', file=sys.stderr)
        sys.exit(os.EX_TEMPFAIL)
