#!/usr/bin/python3
"""Manual plan/apply for acknowledged upgrade exchanges. Never retire installation packages."""
import argparse
from collections import Counter
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import time
from runtime_tool_copies import canonical, host, require, safe, sha

BASE = Path('/home/isp')
AUDIT = BASE / 'baks/host-cleanup/runtime-skill-stages/audit.jsonl'
MARKER = '.cyf-installation.json'


def read(paths, p):
    host.directory(paths, p.parent, runtime_record=True)
    st = safe.regular(p)
    require(st.st_size <= 16 * 1024**2 and not safe.mounted(paths, p), 'metadata')
    with os.fdopen(os.open(p, os.O_RDONLY | os.O_NOFOLLOW), 'rb') as f:
        sig = safe.signature(st)
        require(safe.signature(os.fstat(f.fileno())) == sig, 'replaced')
        obj = json.load(f)
        require(safe.signature(os.fstat(f.fileno())) == sig == safe.signature(p.lstat()), 'changed')
    return obj, sig


def tree(paths, root, usage):
    entries, files, dirs = [], [], []
    def visit(p):
        st = host.directory(paths, p, runtime_record=True)
        require(not usage.used(p), 'busy')
        for child in sorted(p.iterdir(), key=lambda x: x.name.encode('utf-16-be')):
            key = str(child.relative_to(root))
            if stat.S_ISDIR(child.lstat().st_mode):
                entries.append([key, 'directory'])
                visit(child)
            else:
                s = safe.regular(child)
                require(not safe.mounted(paths, child) and (s.st_dev, s.st_ino) not in usage.inodes, 'busy-file')
                sig = safe.signature(s)
                files.append(dict(path=str(child), signature=sig, allocated=s.st_blocks*512))
                if key != MARKER:
                    entries.append([key, 'file', str(s.st_size), safe.digest(child, sig)])
        require(safe.signature(st) == safe.signature(p.lstat()), 'tree-change')
        dirs.append((str(p), safe.signature(st)))
    visit(root)
    return sha(canonical(entries)), files, dirs


def same_dir(p, identity, original):
    st = p.lstat()
    return stat.S_ISDIR(st.st_mode) and identity == dict(kind='directory', path=str(original), dev=str(st.st_dev), ino=str(st.st_ino))


def inspect(paths, j, management, home, stage, usage):
    r = j['commands'][stage.name]
    d, intent = r['envelope']['data'], r['intent']
    require(d['phase'] == 'ACTIVATE' and d['action'] == 'UPGRADE' and d['desiredEnabled'] is True
            and not intent.get('disabled') and r['state'] == 'APPLIED', 'not-upgrade')
    require(d['commandId'].encode().hex() == stage.name and all(d[k] == v for k, v in j['identity'].items()), 'identity')
    result, receipt = r['result'], r.get('receipt')
    evidence = result['data']['evidence']
    require(receipt and receipt['messageType'] == 'work.result.receipt' and receipt['data']['receiptStatus'] == 'ACCEPTED'
            and receipt['correlationId'] == result['messageId'] and receipt['requestId'] == result['requestId']
            and all(receipt['data'][k] == d[k] == result['data'][k] for k in ('commandId', 'attempt', 'skillChangeId'))
            and evidence['outcome'] == 'APPLIED' and evidence['actual'] == d['target'] and evidence['phase'] == 'ACTIVATE', 'receipt')
    key = d['skillKey']
    require(re.fullmatch('[a-zA-Z0-9_-]+', key) and not any(x['envelope']['data']['skillKey'] == key and
            (not x.get('receipt') or x['state'] not in ('PREPARED','APPLIED','FAILED')) for x in j['commands'].values()), 'unresolved')
    view = home/'skills'/key
    require(stage == home/'.cyf-skill-view-staging'/stage.name and intent['stage'] == str(stage) and intent['view'] == str(view)
            and same_dir(stage.parent, intent['stageParentIdentity'], stage.parent) and same_dir(stage, intent['sourceIdentity'], view)
            and same_dir(view.parent, intent['rootIdentity'], view.parent), 'exchange')
    current = j['skills'][key.encode().hex()]
    require(current['enabled'] and not current['removed'] and current['target'] != d['source'], 'not-active')
    for path, target in ((view, current['target']), (stage, d['source'])):
        installation = j['installations'][target['skillInstallationId'].encode().hex()]
        marker, _ = read(paths, path/MARKER)
        cmd = marker.pop('viewCommandId', None)
        require(cmd and (path != view or cmd == current['commandId']), 'view-command')
        require(installation['skillKey'] == key and installation['target'] == target and installation['marker'] == marker
                and j['commands'][cmd.encode().hex()]['state'] == 'APPLIED', 'marker')
        digest, files, dirs = tree(paths, path, usage)
        require(digest == installation['packageTreeDigest'] == marker['packageTreeDigest'], 'tree')
    package = management/'packages'/d['source']['skillInstallationId'].encode().hex()
    require(read(paths, package/MARKER)[0] == marker and tree(paths, package, usage)[0] == digest, 'source-package')
    return dict(path=str(stage), files=files, dirs=dirs, digest=digest, journal=str(management/'journal.json'))


def journals(paths):
    for managed, root in [(False, BASE/'apps/cyf-agent-runtime-v1'), (True, BASE/'state/cyf-agent-runtime-v1-managed/unified')]:
        host.directory(paths, root, runtime_record=True)
        for agent in sorted(root.iterdir()):
            if not re.fullmatch('[a-f0-9]{64}' if managed else '[a-z0-9_-]+', agent.name):
                continue
            inbox = agent/('state' if managed else 'runtime-state')/'inbox'
            if not inbox.is_dir():
                continue
            host.directory(paths, inbox, runtime_record=True)
            home = agent/'home' if managed else BASE/'state/cyf-agent-runtime-v1/unified/agents'/agent.name/'codex-home'
            for journal in sorted(inbox.glob('*/skill-install/*/management-v2/journal.json')):
                yield journal, home


def plan(paths):
    rows, skips, usage = [], Counter(), safe.proc.snapshot(paths.proc)
    for journal, home in journals(paths):
        j, sig = read(paths, journal)
        checksum = j.pop('journalSha256')
        require(j['formatVersion'] == 3 and sha(b'cyf.skill.journal.v3\0'+canonical(j)) == checksum, 'journal')
        require(not os.path.lexists(journal.parent/'installer.lock'), 'installing')
        parent = home/'.cyf-skill-view-staging'
        if not parent.is_dir():
            continue
        host.directory(paths, parent)
        for stage in sorted(parent.iterdir()):
            if stage.name not in j['commands']:
                continue
            try:
                row = inspect(paths, j, journal.parent, home, stage, usage)
                rows.append(dict(row, signature=sig))
            except (host.Unsafe, KeyError, OSError, TypeError, ValueError) as e:
                skips[str(e).split(':')[0] if isinstance(e, host.Unsafe) else type(e).__name__] += 1
    require(len(set(row['path'] for row in rows)) == len(rows), 'ambiguous')
    return rows, dict(skips)


def retire(paths, row, current):
    root = Path(row['path']); journal = Path(row['journal'])
    require(root.parent.name == '.cyf-skill-view-staging' and re.fullmatch('[0-9a-f]+', root.name), 'scope')
    require(safe.signature(paths.current.lstat()) == current and safe.signature(journal.lstat()) == row['signature']
            and not os.path.lexists(journal.parent/'installer.lock'), 'changed')
    j, sig = read(paths, journal)
    require(sig == row['signature'], 'journal-changed')
    checked = inspect(paths, j, journal.parent, root.parents[1], root, safe.proc.snapshot(paths.proc))
    require(dict(checked, signature=sig) == row and safe.signature(journal.lstat()) == sig
            and not os.path.lexists(journal.parent/'installer.lock'), 'changed')
    for f in row['files']:
        host.unlink(paths, f)
    for name, sig in row['dirs']:
        p = Path(name)
        require(safe.signature(host.directory(paths, p))[:5] == sig[:5], 'directory-changed')
        fd = os.open(p.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            require(safe.signature(os.stat(p.name, dir_fd=fd, follow_symlinks=False))[:5] == sig[:5], 'directory-replaced')
            os.rmdir(p.name, dir_fd=fd)
        finally:
            os.close(fd)


def run(paths, apply=None):
    fds = []
    try:
        for lock in (paths.lock, paths.release_lock):
            sig = safe.signature(safe.regular(lock))
            fd = os.open(lock, os.O_RDWR | os.O_NOFOLLOW); fds.append(fd)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            require(safe.signature(os.fstat(fd)) == sig == safe.signature(lock.lstat()), 'lock')
        _, current = host.read_current(paths, state_backup=True)
        rows, skips = plan(paths)
        digest = sha(canonical([current, rows]))
        report = dict(planSha256=digest, candidates=len(rows), skipped=skips, removed=0,
                      allocatedBytes=sum(f['allocated'] for row in rows for f in row['files']))
        if apply is not None:
            require(digest == apply, 'plan-changed')
            host.directory(paths, AUDIT.parent.parent); AUDIT.parent.mkdir(mode=0o700, exist_ok=True)
            host.directory(paths, AUDIT.parent); safe.logger.LOG = AUDIT
            fd = safe.logger.rotate_log(safe.logger.open_log(AUDIT)); fds.append(fd)
            for row in rows:
                for event in ('intent', 'removed'):
                    safe.logger.validate_log(fd)
                    body = canonical(dict(event=event, time=time.time(), plan=digest, path=row['path'], tree=row['digest'])) + b'\n'
                    require(os.write(fd, body) == len(body), 'audit'); os.fsync(fd)
                    if event == 'intent':
                        retire(paths, row, current)
                report['removed'] += 1
        return report
    finally:
        for fd in reversed(fds):
            os.close(fd)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply-plan-sha256')
    args = parser.parse_args()
    require(os.geteuid() == 0, 'root-required')
    print(json.dumps(run(host.Paths(), args.apply_plan_sha256)))
