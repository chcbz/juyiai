#!/usr/bin/python3
"""Explicit catch-up for committed read-only tool views; never retire an execution."""
import argparse
from collections import Counter
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import time

import runtime_backup_cleanup as host

safe = host.safe
HEX = r'[0-9a-f]{64}'
AGE = 72 * 3600
STATE = Path('/home/isp/state')
AUDIT = Path('/home/isp/baks/host-cleanup/runtime-tool-copies/audit.jsonl')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                      allow_nan=False).encode('utf-8')


def require(condition, reason):
    if not condition:
        raise host.Unsafe(reason)


def discover(paths, drafts=False, archived=False):
    # Traverse only exact physical parents. Never recurse through sandbox-owned trees.
    def walk(root, parts):
        if not os.path.lexists(root):
            return
        try:
            host.directory(paths, root)
        except host.Unsafe:
            return
        if not parts:
            for p in sorted(root.iterdir()):
                if (not p.name.startswith('.') if drafts else re.fullmatch('output_' + HEX, p.name)):
                    yield p
            return
        part = parts[0]
        if part.startswith('^'):
            for child in sorted(root.iterdir()):
                if re.fullmatch(part, child.name):
                    yield from walk(child, parts[1:])
        else:
            yield from walk(root / part, parts[1:])

    tail = ['skill-runs', '^' + HEX, '^pwe_[a-f0-9]{60}', 'inputs', '.tool-results']
    if archived:
        tail = tail[:-2] + ['outputs']
    elif drafts:
        tail = tail[:-2] + ['drafts']
    yield from walk(STATE, ['cyf-agent-runtime-v1', 'unified', 'agents', '^[a-z0-9_-]+', 'private-runs'] + tail)
    yield from walk(STATE, ['cyf-agent-runtime-v1-managed', 'unified', '^' + HEX, 'state', 'workspace-files'] + tail)


def inspect(paths, copy, cutoff, usage, drafts=False, archive=None):
    root = copy.parents[1 if drafts or archive is not None else 2]
    stamps = {}
    require(not usage.used(root), 'execution-busy')
    for name in ('cleanup-pending.json', 'failure-receipt.json'):
        require(not os.path.lexists(root / name), 'pending-or-failed')

    def check(p):
        s = host.leaf(paths, p)
        require(stat.S_ISREG(s.st_mode) and not s.st_mode & (0o022 if drafts and p == copy else 0o077), 'not-private')
        require(max(s.st_mtime_ns, s.st_ctime_ns) < cutoff, 'recent')
        require((s.st_dev, s.st_ino) not in usage.inodes, 'file-busy')
        stamps[str(p)] = safe.signature(s)
        return s

    def metadata(name):
        p = root / (name + '.json')
        require(check(p).st_size <= 1048576, 'metadata-size')
        with os.fdopen(os.open(str(p), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
            require(safe.signature(os.fstat(f.fileno())) == stamps[str(p)], 'changed')
            raw = f.read(1048577)
        value = json.loads(raw.decode('utf-8'))
        require(isinstance(value, dict) and canonical(value) == raw, 'unknown-format')
        return value, sha(raw)

    tmp = check(copy)
    receipt, _ = metadata('receipt')
    require(receipt['state'] == 'RESULT_COMMITTED' and receipt['phase'] in ('ARCHIVING', 'COMPLETE'), 'not-committed')
    identity, _ = metadata('identity')
    command, command_sha = metadata('command')
    manifest, local_sha = metadata('result')
    require(identity['scopeDigest'] == root.parent.name and identity['commandDigest'] == command_sha
            and command['executionProtocolVersion'] == 6 and receipt['localResultDigest'] == local_sha, 'binding')
    require(all(v['schemaVersion'] == 1 for v in (identity, receipt, manifest)), 'schema')
    snapshot = identity['snapshotDigest']
    require(re.fullmatch(HEX, snapshot) and all(v['executionId'] == root.name and v['snapshotDigest'] == snapshot
            for v in (command, identity, manifest, receipt)), 'execution')
    # Match skillResultPayload, including integer wire lengths (local lengths are strings).
    result = manifest['result']
    artifacts = [dict(outputId=a['outputId'], sha256=a['sha256'], byteLength=int(a['byteLength']))
                 for a in result['artifacts']]
    payload = dict(schemaVersion=2, artifacts=artifacts, data=result['data'], inputReceipts=result['inputReceipts'],
                   effectDependencies=result['effectDependencies'])
    digest = sha(canonical(payload))
    require(receipt['resultDigest'] == digest and receipt['manifestId'] == 'manifest_' + digest, 'commit-digest')
    output_id = copy.name
    if drafts:
        # A matching filename or file hash alone does not prove artifact_stage was the producer.
        candidates = [a for a in result['artifacts'] if int(a['byteLength']) == tmp.st_size]
        require(candidates, 'not-selected')
        actual = safe.digest(copy, stamps[str(copy)])
        matches = []
        for a in candidates:
            if a['sha256'] != actual:
                continue
            require(re.fullmatch('output_' + HEX, a['outputId']), 'artifact-id')
            call, _ = metadata('native-call-' + a['outputId'][7:])
            args = dict(path='/outputs/' + copy.name, displayName=a['displayName'], mediaTypeHint=a['contentMimeType'])
            request = sha(canonical(dict(tool='artifact_stage', arguments=args)))
            if (call['phase'] == 'DONE' and call['requestSha256'] == request
                    and call['reply'] == dict(a, artifactRef=a['outputId'], state='SNAPSHOTTED')):
                matches.append(a['outputId'])
        require(len(matches) == 1, 'draft-unproven')
        output_id = matches[0]
    chosen = [a for a in artifacts if a['outputId'] == output_id]
    require(len(chosen) == 1, 'not-selected')
    output = root / 'outputs' / output_id
    require(check(output).st_size == tmp.st_size == chosen[0]['byteLength'] > 0, 'length')
    proof = {}
    if archive is not None:
        from runtime_archive_proof import prove
        require(copy == output and not os.path.lexists(root / 'cancellation-receipt.json'), 'archive-path')
        artifact = next(a for a in result['artifacts'] if a['outputId'] == output_id)
        proof['archive'] = prove(paths, archive, root, command, payload, artifact, cutoff, metadata)
    for p in {output, copy}:
        require(safe.digest(p, stamps[str(p)]) == chosen[0]['sha256'], 'content')
    return dict(path=str(copy), outputId=output_id, signature=stamps[str(copy)], allocated=tmp.st_blocks * 512,
                stamps=stamps, resultDigest=digest, fileDigest=chosen[0]['sha256'], **proof)


def plan(paths, cutoff, usage, drafts=False, archived=False):
    archive = None
    if archived:
        from runtime_archive_proof import evidence
        archive = evidence()
    rows, skips = [], Counter()
    for p in discover(paths, drafts, archived):
        try:
            rows.append(inspect(paths, p, cutoff, usage, drafts, archive))
        except (OSError, host.Unsafe, KeyError, TypeError, ValueError, RecursionError) as exc:
            skips[type(exc).__name__ if not isinstance(exc, host.Unsafe) else str(exc).split(':')[0]] += 1
    return rows, dict(skips)


def retire(paths, rows, current, cutoff, audit, drafts=False, archived=False):
    for row in rows:
        p = Path(row['path'])
        root = p.parents[1 if drafts or archived else 2]
        if archived:
            require(p.parent.name == 'outputs' and p.name == row['outputId'] and 'archive' in row, 'archive-scope')
        elif drafts:
            require(p.parent.name == 'drafts' and not p.name.startswith('.')
                    and str(root / ('native-call-' + row['outputId'][7:] + '.json')) in row['stamps'], 'draft-scope')
        else:
            require(p.parent.name == '.tool-results' and p.parent.parent.name == 'inputs' and p.name == row['outputId'], 'scope')
        require(re.fullmatch('output_' + HEX, row['outputId']) and str(root / 'outputs' / row['outputId']) in row['stamps'], 'output')
        audit('intent', row)
        usage = safe.proc.snapshot(paths.proc)
        require(safe.signature(paths.current.lstat()) == current, 'release-changed')
        require(not usage.used(root) and all(sig[:2] not in usage.inodes for sig in row['stamps'].values()), 'busy')
        require(not any(os.path.lexists(root / n) for n in ('cleanup-pending.json', 'failure-receipt.json')), 'pending')
        for file, signature in row['stamps'].items():
            require(safe.signature(host.leaf(paths, Path(file))) == signature and max(signature[-2:]) < cutoff, 'changed')
        if archived:
            from runtime_archive_proof import evidence
            require(inspect(paths, p, cutoff, usage, archive=evidence(root.name)) == row, 'archive-changed')
        host.unlink(paths, row)
        audit('removed', row)


def run(paths, apply_digest=None, drafts=False, archived=False):
    require(not (drafts and archived), 'mode-conflict')
    fds = []
    try:
        for lock in (paths.lock, paths.release_lock):
            before = safe.signature(safe.regular(lock))
            fd = os.open(str(lock), os.O_RDWR | os.O_NOFOLLOW)
            fds.append(fd)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            require(safe.signature(os.fstat(fd)) == before == safe.signature(lock.lstat()), 'lock-replaced')
        _, current = host.read_current(paths, state_backup=True)
        cutoff = int(time.time() - AGE) * 10**9
        rows, skips = plan(paths, cutoff, safe.proc.snapshot(paths.proc), drafts, archived)
        digest = sha(canonical([current, rows]))
        report = dict(planSha256=digest, candidates=len(rows), allocatedBytes=sum(r['allocated'] for r in rows),
                      skipped=skips, removed=0)
        if apply_digest is not None:
            require(apply_digest == digest, 'plan-changed')
            host.directory(paths, AUDIT.parent.parent)
            AUDIT.parent.mkdir(mode=0o700, exist_ok=True)
            host.directory(paths, AUDIT.parent)
            safe.logger.LOG = AUDIT
            log = safe.logger.rotate_log(safe.logger.open_log(AUDIT))
            try:
                def audit(event, row):
                    safe.logger.validate_log(log)
                    body = canonical(dict(time=time.time(), event=event, plan=digest, path=('draft-sha256:' + sha(os.fsencode(row['path'])) if drafts else row['path']),
                                          allocated=row['allocated'], sha256=row['fileDigest'], result=row['resultDigest'],
                                          **({'archiveProof': row['archive'][0]} if archived else {}))) + b'\n'
                    require(os.write(log, body) == len(body), 'short-audit-write')
                    os.fsync(log)
                retire(paths, rows, current, cutoff, audit, drafts, archived)
                report['removed'] = len(rows)
            finally:
                os.close(log)
        return report
    finally:
        for fd in reversed(fds):
            os.close(fd)


if __name__ == '__main__':
    # Share the loaded safety module and exception types with the optional proof reader.
    sys.modules['runtime_tool_copies'] = sys.modules[__name__]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply-plan-sha256')
    parser.add_argument('--drafts', action='store_true', help='only provenance-bound native drafts, not tool views')
    parser.add_argument('--archived-outputs', action='store_true', help='only backend-proven local output copies')
    args = parser.parse_args()
    require(os.geteuid() == 0, 'root-required')
    print(json.dumps(run(host.Paths(), args.apply_plan_sha256, args.drafts, args.archived_outputs)))
