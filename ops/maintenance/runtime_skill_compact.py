#!/usr/bin/python3
"""Plan retained-installation dedup at night; publish only in a clean stop-post.

Never stop a service, edit a journal, delete an installation, or grant a skill.
The preflight uses the installed reader, not a second interpretation of its limits.
"""
from collections import Counter
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import uuid

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import runtime_skill_objects as store
from runtime_skill_stages import MARKER, canonical, host, journals, read, require, safe, sha, tree

APP = Path('/home/isp/apps/cyf-agent-runtime-v1/app')
TASKS = Path('/home/isp/tasks')
AUDIT = Path('/home/isp/baks/host-cleanup/runtime-skill-compact')
PENDING = AUDIT/'pending.json'
UNIT = 'cyf-agent-runtime-v1@unified.service'


def pinned(keys):
    if not keys:
        return set()
    require(all(re.fullmatch('[a-f0-9]+', k) and len(k) % 2 == 0 for k in keys), 'installation-id')
    ids = ' UNION ALL '.join("SELECT UNHEX('" + k + "') AS i" for k in keys)
    query = """START TRANSACTION READ ONLY;
      SELECT LOWER(HEX(x.i)), EXISTS(SELECT 1 FROM agent_skill_managed_state WHERE BINARY active_installation_id=x.i)
      OR EXISTS(SELECT 1 FROM agent_skill_execution WHERE phase NOT IN ('FAILED','CANCELLED','COMPLETE')
         AND (INSTR(BINARY snapshot_json,x.i) OR INSTR(BINARY task_skill_binding_json,x.i)))
      OR EXISTS(SELECT 1 FROM agent_quick_tool WHERE INSTR(BINARY draft_json,x.i) OR INSTR(BINARY published_json,x.i))
      FROM (""" + ids + ') x; COMMIT;'
    data = subprocess.check_output(['/usr/bin/mysql', '--no-defaults', '--socket=/home/isp/apps/mysql/mysql.sock',
                                    '-uroot', 'jia', '-Nse', query], timeout=3).decode()
    result = dict(line.split('\t') for line in data.splitlines())
    require(set(result) == set(keys) and set(result.values()) <= {'0', '1'}, 'incomplete-reference-check')
    return {k for k, v in result.items() if v == '1'}


def candidates(j, archived):
    current = {v['target']['skillInstallationId'] for v in j['skills'].values() if v.get('target')}
    blocked = {r['envelope']['data']['skillKey'] for r in j['commands'].values()
               if not r.get('receipt') or r['state'] not in ('APPLIED', 'PREPARED', 'FAILED')}
    for r in j['commands'].values():
        d = r['envelope']['data']
        if (d['skillKey'] in blocked or r['state'] != 'APPLIED' or d.get('phase') != 'ACTIVATE'
                or d.get('action') != 'UPGRADE' or not d.get('source')):
            continue
        old = d['source']['skillInstallationId']
        k = old.encode().hex()
        if old in current or k in archived:
            continue  # includes restored, recently used installations
        item = j['installations'][k]
        result, ack = r['result'], r['receipt']
        ev = result['data']['evidence']
        if (item.get('activated') is True and item['target'] == d['source'] and item['skillKey'] == d['skillKey']
                and ack['messageType'] == 'work.result.receipt' and ack['data']['receiptStatus'] == 'ACCEPTED'
                and ack['correlationId'] == result['messageId'] and ack['requestId'] == result['requestId']
                and all(ack['data'][f] == d[f] == result['data'][f] for f in ('commandId','attempt','skillChangeId'))
                and ev['outcome'] == 'APPLIED' and ev['actual'] == d['target'] and ev['phase'] == 'ACTIVATE'):
            yield k


def digest(paths, p):
    require(not safe.mounted(paths, p), 'mounted')
    return safe.digest(p, safe.signature(safe.regular(p)))


def descriptor(paths, j, k, src, usage, objects):
    item = j['installations'][k]
    marker, sig = read(paths, src/MARKER)
    require(marker == item['marker'] and marker['scopeDigest'] == j['scope']['digest']
            and marker['target'] == item['target'], 'marker')
    value, files, dirs = tree(paths, src, usage)
    require(value == item['packageTreeDigest'] == marker['packageTreeDigest'], 'tree')
    rows = []
    for row in files:
        p, s = Path(row['path']), row['signature']
        name = str(p.relative_to(src))
        mode = stat.S_IMODE(s[2])
        require(not os.listxattr(p), 'extended-attributes')
        if name == MARKER:
            raw = p.read_bytes()
            require(sig == s == safe.signature(p.lstat()) and json.loads(raw) == marker, 'marker-changed')
            rows.append([name, mode, None, raw.hex()])
        else:
            obj = safe.digest(p, s)
            objects[obj] = (p, s)
            rows.append([name, mode, obj, None])
    require(not any(os.listxattr(p) for p, _ in dirs), 'directory-attributes')
    return dict(tree=value, files=rows, directories=[[str(Path(p).relative_to(src)), stat.S_IMODE(s[2])]
                                                    for p, s in reversed(dirs)]), files, dirs


def plan_scope(paths, journal, usage, selected=None):
    j, sig = store._journal(paths, journal)
    root, scope = journal.parent, j['scope']['digest']
    cold = root/'retained-v1'
    old = None
    data = dict(schema=1, packages={scope: {}})
    if os.path.lexists(cold):
        host.directory(paths, cold/'objects', runtime_record=True)
        data, index_sig = read(paths, cold/'index.json')
        require(data['schema'] == 1 and set(data['packages']) == {scope}, 'scope')
        old = safe.digest(cold/'index.json', index_sig)
    packages = data['packages'][scope]
    keys = set(candidates(j, packages))
    if selected is not None:
        require(set(selected) <= keys, 'eligibility-changed')
        keys = set(selected)
    keys -= pinned(keys)
    if not keys:
        return None
    for d in [root, root/'packages', root/'staging'] + ([cold, cold/'objects'] if old else []):
        require(stat.S_IMODE(host.directory(paths, d, runtime_record=True).st_mode) == 0o700, 'permissions')
    objects, signatures = {}, {}
    counts = Counter()
    for k in sorted(keys):
        src = root/'packages'/k
        desc, files, dirs = descriptor(paths, j, k, src, usage, objects)
        packages[k] = desc
        signatures[k] = sha(canonical([files, dirs]))
        counts.update(h for _, _, h, _ in desc['files'] if h)
    # A unique package with only a marker saving should stay hot. Never count
    # marker/dir blocks as a win, or move an unrelated package with the batch.
    shared = set()
    saved = 0
    for h, (p, file_sig) in objects.items():
        obj = cold/'objects'/h
        copies = counts[h] - 1
        if os.path.lexists(obj):
            require(digest(paths, obj) == h and stat.S_IMODE(obj.stat().st_mode) == 0o400, 'corrupt-object')
            copies += 1
        if copies and file_sig[6]:
            shared.add(h)
            saved += copies * p.stat().st_blocks * 512
    for k in keys:
        if not any(h in shared for _, _, h, _ in packages[k]['files']):
            del packages[k], signatures[k]
    needed = {h for k in signatures for _, _, h, _ in packages[k]['files'] if h}
    objects = {h: objects[h] for h in needed}
    raw = canonical(data)
    require(len(raw) <= 16*1024**2 and store._journal(paths, journal)[1] == sig, 'index-or-journal')
    # Count only duplicated payload; ignore small directory savings.
    gain = saved - len(raw) + (index_sig[6] if old else 0)
    if not signatures or gain <= 0:
        return None
    facts = dict(root=str(root), scope=scope, journal=safe.digest(journal, sig), previous=old,
                 index=sha(raw), sources=signatures, estimatedBytes=gain)
    return facts, raw, objects


def check_reader(journal, batch):
    facts, raw, objects = batch
    host.directory(host.Paths(), TASKS)
    with tempfile.TemporaryDirectory(dir=str(TASKS), prefix='cyf-skill-proof-') as tmp:
        root = Path(tmp)/'management-v2'
        root.mkdir(mode=0o700)
        for rel in ['packages','staging','retained-v1','retained-v1/objects']:
            (root/rel).mkdir(parents=True, mode=0o700)
        (root/'journal.json').write_bytes(journal.read_bytes())
        require(sha((root/'journal.json').read_bytes()) == facts['journal'], 'changed')
        (root/'retained-v1/index.json').write_bytes(raw)
        for obj, (p, sig) in objects.items():
            store._copy(p, sig, root/'retained-v1/objects'/obj, 0o400, obj)
        subprocess.run([str(APP/'node/bin/node'), str(Path(__file__).with_name('runtime_skill_proof.mjs')),
                        str(APP), tmp, str(journal.parent)], input=canonical(sorted(facts['sources'])),
                       check=True, timeout=120, env={'PATH':'/usr/bin:/bin'})


def sync(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def publish(path, raw):
    with tempfile.NamedTemporaryFile(dir=str(path.parent), delete=False) as f:
        f.write(raw)
        f.flush()
        os.fchmod(f.fileno(), 0o400)
        os.fsync(f.fileno())
    os.replace(f.name, path)
    sync(path.parent)


def switch(paths, journal, batch, backup):
    facts, raw, objects = batch
    root = journal.parent
    cold = root/'retained-v1'
    needed = sum(sig[6] for h, (_, sig) in objects.items() if not os.path.lexists(cold/'objects'/h))
    require(shutil.disk_usage(root).free > needed + 2*len(raw), 'space')
    backup.mkdir(mode=0o700)
    sync(backup.parent)
    publish(backup/'sources.json', canonical(facts))
    # Build new files on the same disk. No partial object or index is visible.
    if facts['previous'] is None:
        dest = backup/'new'
        dest.mkdir(mode=0o700)
        (dest/'objects').mkdir(mode=0o700)
    else:
        dest = cold
    for h, (p, sig) in objects.items():
        target = dest/'objects'/h
        if not os.path.lexists(target):
            tmp = backup/h
            store._copy(p, sig, tmp, 0o400, h)
            sync(tmp)
            tmp.rename(target)
        require(digest(paths, target) == h, 'object')
    sync(dest/'objects')
    require(store._journal(paths, journal)[0]['scope']['digest'] == facts['scope']
            and digest(paths, journal) == facts['journal'], 'changed')
    if dest == cold:
        require(digest(paths, cold/'index.json') == facts['previous'], 'index-changed')
        publish(backup/'index.before.json', (cold/'index.json').read_bytes())
    publish(dest/'index.json', raw)
    if dest != cold:
        require(not os.path.lexists(cold), 'unexpected-index')
        dest.rename(cold)
    sync(root)
    require(digest(paths, cold/'index.json') == facts['index'], 'index')
    # Durable superset first. Interruption leaves each package either hot or recoverable.
    for k in facts['sources']:
        src = root/'packages'/k
        require(not os.path.lexists(backup/k) and digest(paths, journal) == facts['journal']
                and not os.path.lexists(root/'installer.lock'), 'changed-before-move')
        src.rename(backup/k)
        sync(backup)
        sync(src.parent)
    publish(backup/'completed.json', canonical(dict(at=time.time(), count=len(facts['sources']))))


def stopped():
    require(os.environ.get('SERVICE_RESULT') == 'success' and os.getppid() == 1, 'not-clean-stop')
    raw = subprocess.check_output(['/usr/bin/systemctl','show',UNIT,'-p','MainPID','-p','ControlPID',
                                   '-p','SubState','-p','ControlGroup'], timeout=2).decode()
    props = dict(line.split('=',1) for line in raw.splitlines())
    require(props['MainPID'] == '0' and props['ControlPID'] == str(os.getpid()) and props['SubState'] == 'stop-post', 'not-stop-post')
    group = props['ControlGroup']
    require(group.endswith('/'+UNIT), 'wrong-cgroup')
    files = [Path(base+group+'/cgroup.procs') for base in ('/sys/fs/cgroup/systemd','/sys/fs/cgroup')]
    require(any(f.exists() for f in files) and all(set(f.read_text().split()) == {str(os.getpid())}
                                                 for f in files if f.exists()), 'remaining-processes')


def release(paths):
    record, sig = read(paths, paths.current)
    host.verify_channel_record(record)
    require(record['status'] == 'installed-channel-verified', 'not-verified')
    manifest = paths.current.with_name('current.manifest.json')
    require(digest(paths, manifest) == record['artifactManifestSha256'], 'manifest')
    name = 'codex-bridge/skill-install-manager.mjs'
    module = APP/name
    host.directory(paths, module.parent, runtime_record=True)
    require(any(r['path'] == name and r['sha256'] == digest(paths, module) for r in json.loads(manifest.read_bytes())), 'reader')
    return safe.digest(paths.current, sig)


def run(paths, mode, inherited=None):
    if mode == 'stop' and not os.path.lexists(PENDING):
        return {'pending': 0}
    with contextlib.ExitStack() as stack:
        for lock in (paths.lock, paths.release_lock):
            sig = safe.signature(safe.regular(lock))
            fd = os.open(lock, os.O_RDWR | os.O_NOFOLLOW)
            stack.callback(os.close, fd)
            if lock == paths.lock and inherited is not None:
                require(safe.signature(os.fstat(inherited)) == sig, 'host-lock')
                fd = inherited
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            require(safe.signature(os.fstat(fd)) == sig == safe.signature(lock.lstat()), 'lock')
        current = release(paths)
        usage = safe.proc.snapshot(paths.proc)
        if mode == 'stop':
            stopped()
            request, _ = read(paths, PENDING)
            require(request['release'] == current and 0 <= time.time()-request['time'] < 72*3600, 'stale-plan')
            valid = {str(j.parent):j for j, _ in journals(paths)}
            host.directory(paths, paths.base)
            count = 0
            for facts in request['plans']:
                j = valid[facts['root']]
                batch = plan_scope(paths, j, usage, facts['sources'])
                require(batch and batch[0] == facts and release(paths) == current, 'changed-plan')
                stopped()
                backup = paths.base/(time.strftime('%Y%m%d')+'-retained-'+uuid.uuid4().hex)
                switch(paths, j, batch, backup)
                count += len(facts['sources'])
            PENDING.rename(AUDIT/'last-applied.json')
            sync(AUDIT)
            return {'movedToBackup':count}
        plans = []
        for j, _ in journals(paths):
            batch = plan_scope(paths, j, usage)
            if batch:
                if mode == 'prepare':
                    check_reader(j, batch)
                plans.append(batch[0])
        if mode == 'prepare' and (plans or os.path.lexists(PENDING)):
            host.directory(paths, AUDIT.parent)
            AUDIT.mkdir(mode=0o700, exist_ok=True)
            host.directory(paths, AUDIT)
            if plans:
                publish(PENDING, canonical(dict(time=time.time(), release=current, plans=plans)))
            else:
                PENDING.rename(AUDIT/'superseded.json')
        return dict(scopes=len(plans), candidates=sum(len(r['sources']) for r in plans),
                    estimatedBytes=sum(r['estimatedBytes'] for r in plans))


if __name__ == '__main__':
    os.umask(0o077)
    require(os.geteuid() == 0 and len(sys.argv) == 2 and sys.argv[1] in ('plan','prepare','stop'), 'arguments')
    mode = sys.argv[1]
    if mode == 'stop':
        # No startup work or service restart. Every publish boundary is safe
        # even if the optional stop-post budget runs out.
        signal.alarm(10)
    if mode == 'prepare':
        require(3 <= time.localtime().tm_hour < 5, 'outside maintenance window')
    try:
        print(json.dumps(run(host.Paths(), mode, 9 if mode == 'prepare' else None)))
    except BlockingIOError:
        print('skill compaction deferred: lock busy', file=sys.stderr)
