#!/usr/bin/python3
"""Event-driven ECS Runtime staging retirement. Never touch candidate or live dependencies."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tasks_ttl_cleanup as tasks
import rebuildable_cache_cleanup as safe

P = safe.Paths()
STATE = P.state/'runtime-finish'
CURRENT = P.artifact_records['runtime']


def require(ok, why):
    if not ok:
        raise safe.Unsafe(why)


def controls():
    current, sig = safe.artifact_document(CURRENT)
    require(current['status'] == 'installed-channel-verified' and current['sourceKind'] == 'LOCAL', 'unconfirmed current')
    backup = Path(current['backup'])
    require(backup.parent == P.runtime_backup_base and backup.resolve() == backup, 'unknown backup')
    previous, oldsig = safe.artifact_document(backup/'release-records/current.json')
    for doc in (current, previous):
        require(all(re.fullmatch('[a-f0-9]{40}', doc[k]) for k in ('sourceCommit','sourceTree')), 'missing identity')
    return sig, oldsig, safe.source_tokens(current) | safe.source_tokens(previous)


def discover():
    # No recursive search through user data, working trees, node_modules or binaries.
    def visit(root, depth):
        if depth > 4:
            return
        with os.scandir(str(root)) as it:
            for child in it:
                if not child.is_dir(follow_symlinks=False):
                    continue
                p = root/child.name
                if child.name == 'stage-final' and (p/'installation-result.json').is_file() and (p/'portable').is_dir():
                    yield p
                elif re.fullmatch(r'(?:nextlive|live|rt|release)[0-9]*[a-z]?|chain|ready|fix', child.name):
                    yield from visit(p, depth+1)
    for top in tasks.ROOT.iterdir():
        if top.name.startswith('cyf-') and top.name not in tasks.COLLECTIONS and stat.S_ISDIR(top.lstat().st_mode):
            yield from visit(top, 1)


def binding(stage):
    require(stage.name == 'stage-final' and tasks.ROOT in stage.parents and
            not os.path.lexists(str(stage/'candidate')), 'candidate remains')
    require(not any(tasks.intersects(str(stage), x) for x in tasks.boundaries()), 'mount or bind')
    files = [stage/name for name in ('installation-result.json','result.json','candidate.manifest.json')]
    signatures = [safe.signature(safe.guard(P, p, tasks.ROOT)) for p in files]
    install, _ = safe.artifact_document(files[0])
    result, _ = safe.artifact_document(files[1])
    require(install['status'] == 'INSTALLED_CHANNEL_VERIFIED' and install['sourceKind'] == 'LOCAL'
            and result['status'] == 'STAGED_NOT_INSTALLED' and result['candidate'] == str(stage/'candidate')
            and all(install[k] == result[k] and re.fullmatch('[a-f0-9]{40}', install[k])
                    for k in ('sourceCommit','sourceTree')), 'installation does not match staging')
    now, old, pins = controls()
    require(signatures[0][7] < now[7] and not pins.intersection({install['sourceCommit'],install['sourceTree'],
            install['backup'],result['candidateManifestSha256']}) and
            not any(x.startswith(str(stage)+'/') for x in pins), 'live/rollback or newer staging')
    return signatures, result['candidateManifestSha256'], now, old


def validate(stage, expected):
    manifest = stage/'candidate.manifest.json'
    require(manifest.stat().st_size <= 16*1024**2, 'oversized manifest')
    raw = manifest.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, 'manifest changed')
    data = json.loads(raw)
    entries = {entry['path']: entry for entry in data}
    require(len(entries) == len(data), 'duplicate path')
    fd = tasks.open_physical(stage)
    try:
        rows = tasks.inventory(fd, 'portable', set())
    finally:
        os.close(fd)
    require(stat.S_ISDIR(rows['portable'].st_mode) and {'portable/runtime','portable/codex-bridge'} <= set(rows), 'not portable')
    for key, s in rows.items():
        if key == 'portable':
            continue
        rel = key[len('portable/'):]
        entry = entries.get(rel)
        require(entry and rel.split('/')[0] in ('codex-bridge','runtime') and (s.st_uid,s.st_gid)==(entry['uid'],entry['gid'])
                and stat.S_IMODE(s.st_mode) == int(entry['mode'],8) and s.st_uid == 0 and not s.st_mode & 0o022, 'unrecognized member')
        if stat.S_ISDIR(s.st_mode):
            require(entry['type']=='directory', 'directory mismatch')
        else:
            require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and entry['type']=='file' and
                    safe.digest(stage/key, safe.signature(s)) == entry['sha256'], 'not an exact private copy')
    return rows


class Log:
    def __init__(self, stage):
        self.stage = stage
        self.key = hashlib.sha256(str(stage).encode()).hexdigest()

    def log(self, event):
        safe.atomic_json(STATE/(self.key+'.'+event['event']+'.json'),dict(event, stage=str(self.stage), at=time.time()))


def retire(stage, apply):
    prior = binding(stage)
    rows = validate(stage, prior[1])
    require(not safe.used(safe.proc.snapshot(), stage.parent), 'active staging')
    if not apply:
        return sum(s.st_blocks*512 for s in rows.values())
    journal = Log(stage)
    result = dict(cutoff=time.time(), removed_directories=0, removed_files=0, unlinked_allocated_bytes=0)
    with tasks.acquire_locks():
        require(binding(stage) == prior and not safe.used(safe.proc.snapshot(), stage.parent), 'changed or occupied')
        journal.log(dict(event='validated', sha256=prior[1]))
        fd = tasks.open_physical(stage)
        try:
            tasks.delete_unit(fd, 'portable', rows, journal, result, set())
            os.fsync(fd)
        finally:
            os.close(fd)
    return result['unlinked_allocated_bytes']


def main(apply):
    if apply:
        safe.physical(P.state)
        STATE.mkdir(mode=0o700, exist_ok=True)
        safe.physical(STATE)
    for stage in list(discover()):
        try:
            size = retire(stage, apply)
            print('released' if apply else 'eligible', size, stage, flush=True)
        except BlockingIOError:
            raise
        except (KeyError, TypeError, OSError, ValueError, safe.Unsafe, tasks.Unsafe) as e:
            print('preserved', stage, str(e), flush=True)


if __name__ == '__main__':
    os.umask(0o077)
    require(os.geteuid()==0 and sys.argv[1:] in (['plan'],['finish']), 'expected root plan or finish')
    main(sys.argv[1]=='finish')
