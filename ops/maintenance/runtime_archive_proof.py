"""Read-only evidence for a committed Runtime output, independent of the Runtime store."""
import json
import os
from pathlib import Path
import pwd
import re
import stat
import subprocess

from runtime_tool_copies import HEX, canonical, host, require, safe, sha

STORAGE = Path('/opt/cyf/service/workspace-private')
# Projection into a conversation is evidenced by the actual asset, not publication_state
# (the latter tracks a different workflow). No private text in arguments or audit logs.
QUERY = """
SELECT o.execution_id,o.output_id,HEX(o.tenant_id),HEX(o.client_id),HEX(o.owner_jiacn),
 e.run_id,s.snapshot_sha256,HEX(s.snapshot_json->'$.scope'),HEX(s.result_manifest_json),
 o.storage_uri,o.content_hash,o.byte_length,o.content_mime_type,o.committed_at,s.updated_at
FROM agent_personal_workspace_execution_output o
JOIN agent_personal_workspace_execution e USING(tenant_id,client_id,owner_jiacn,execution_id)
JOIN agent_skill_execution s USING(tenant_id,client_id,owner_jiacn,execution_id)
JOIN chat_conversation_asset a USING(tenant_id,client_id,owner_jiacn,execution_id,output_id)
WHERE e.execution_protocol_version=6 AND e.execution_state='RESULT_COMMITTED'
 AND e.usage_mode IS NULL AND e.capture_protocol IS NULL AND s.phase='COMPLETE'
 AND o.output_state='COMMITTED' AND o.output_purpose='CONVERSATION'
 AND a.byte_length=o.byte_length AND BINARY a.sha256=BINARY o.content_hash
 AND BINARY a.content_mime_type=BINARY o.content_mime_type
 AND BINARY a.run_id=BINARY e.run_id AND BINARY a.conversation_id=BINARY e.conversation_id
 AND BINARY a.conversation_id=BINARY (s.snapshot_json->>'$.scope.conversationId')
 AND a.conversation_generation=(s.snapshot_json->>'$.scope.conversationGeneration')
 AND e.revoked_at IS NULL AND e.failed_at IS NULL
"""


def evidence(execution=None):
    query = QUERY
    if execution is not None:
        require(re.fullmatch('pwe_[a-f0-9]{60}', execution), 'execution-id')
        query += " AND o.execution_id='" + execution + "'"
    raw = subprocess.check_output(['/usr/bin/mysql', '--socket=/home/isp/apps/mysql/mysql.sock',
                                   'jia', '-Nse', 'START TRANSACTION READ ONLY; ' + query + '; COMMIT'], timeout=15)
    rows = {}
    for line in raw.decode().splitlines():
        values = line.split('\t')
        require(len(values) == 15, 'archive-columns')
        rows.setdefault(tuple(values[:2]), []).append(values[2:])
    return rows


def stored(paths, key, digest, size):
    # Same physical layout as FileSystemPersonalWorkspaceStorage. Anchor from the
    # root-owned service parent, never use a DB-supplied pathname or follow links.
    require(re.fullmatch(HEX, key) and re.fullmatch(HEX, digest), 'archive-key')
    uid = pwd.getpwnam('cyf-api').pw_uid
    host.directory(paths, STORAGE.parent)
    folder = STORAGE.parent
    fd = os.open(str(folder), os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in (STORAGE.name, 'v1', key[:2], key, digest[:2]):
            folder /= part
            child = os.open(part, os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
            s = os.fstat(fd)
            require(s.st_dev == paths.root_device and s.st_uid == uid and stat.S_IMODE(s.st_mode) == 0o700
                    and not safe.mounted(paths, folder) and not os.path.lexists(folder/'.keep'), 'archive-directory')
        p = folder / digest
        s = os.stat(digest, dir_fd=fd, follow_symlinks=False)
        require(stat.S_ISREG(s.st_mode) and s.st_uid == uid and s.st_nlink == 1 and s.st_size == size
                and stat.S_IMODE(s.st_mode) == 0o400 and s.st_dev == paths.root_device
                and not safe.mounted(paths, p), 'archive-file')
        sig = safe.signature(s)
        require(safe.digest(p, sig, fd) == digest and safe.signature(p.lstat()) == sig, 'archive-bytes')
        return sig
    finally:
        os.close(fd)


def usage_complete(paths, root, read):
    # Delivery acknowledgement, not pricing. Never remove the sources/receipts.
    names = {p.stem for p in root.glob('*.json')}
    for prefix in ('native', 'planner'):
        if not any(prefix+'-'+k in names for k in ('start-attempt','final-message','usage-failure','usage-recovered',
                                                   'usage-start-receipt','usage-receipt')):
            continue
        started = read(prefix+'-start-attempt')[0]
        terminal = read(prefix+'-final-message')[0]
        require(prefix+'-usage-failure' not in names and prefix+'-usage-recovered' not in names, 'usage-ambiguous')
        for phase, suffix, source in [('STARTED','usage-start-receipt',None), ('TERMINAL','usage-receipt',terminal)]:
            payload = dict(executionId=root.name, phase=phase, requestedModel=started.get('requestedModel'),
                           usageEvidence=source.get('usageEvidence') if source else None)
            if prefix == 'planner':
                payload['invocation'] = 'SKILL_SELECTION'
            acknowledged(read(prefix+'-'+suffix)[0], payload, phase)
    providers = {n for n in names if n.startswith('provider-usage-')}
    scratch = root/'scratch/.provider-usage'
    host.directory(paths, root/'scratch')
    if os.path.lexists(scratch):
        host.directory(paths, scratch)
        for p in scratch.iterdir():
            require(p.suffix == '.json' and 'provider-usage-'+p.stem in providers, 'usage-unimported')
    for invocation in {n[15:51] for n in providers}:
        require(re.fullmatch('[a-f0-9-]{36}', invocation), 'usage-id')
        for phase in ('started', 'terminal'):
            key = 'provider-usage-'+invocation+'-'+phase
            observation = read(key)[0]
            require(observation['phase'] == phase.upper() and observation['invocationId'] == invocation, 'usage-binding')
            acknowledged(read(key+'-receipt')[0], dict(executionId=root.name, observation=observation), phase.upper())
            providers.difference_update([key, key+'-receipt'])
    require(not providers, 'usage-unknown')


def acknowledged(receipt, payload, phase):
    require(receipt['executionId'] == payload['executionId'] and receipt['evidenceSha256'] == sha(canonical(payload))
            and receipt['revision'] == ('1' if phase == 'STARTED' else '2')
            and re.fullmatch(HEX, receipt['attemptId']) and receipt['status'] in ('PENDING_USAGE','PENDING_PRICE','PRICED'),
            'usage-unconfirmed')


def prove(paths, rows, root, command, payload, artifact, cutoff, read):
    matches = rows.get((root.name, artifact['outputId']), [])
    require(len(matches) == 1 and 'usageMode' not in command and 'captureProtocol' not in command, 'archive-unconfirmed')
    row = matches[0]
    tenant, client, owner, run, snapshot, scope, manifest, uri, digest, length, mime, committed, projected = row
    require(0 < int(committed) <= int(projected) and int(projected)*1000000 < cutoff, 'archive-recent')
    require(command['runId'] == run and command['snapshotDigest'] == snapshot
            and command['scope'] == json.loads(bytes.fromhex(scope)), 'archive-binding')
    result = sha(canonical(payload))
    require(canonical(json.loads(bytes.fromhex(manifest))) == canonical(dict(payload, resultDigest=result,
            manifestId='manifest_'+result)) and not payload['effectDependencies'], 'archive-manifest')
    require(artifact['sha256'] == digest and str(artifact['byteLength']) == length
            and artifact['contentMimeType'] == mime, 'archive-metadata')
    components = [bytes.fromhex(h) for h in (tenant, client, owner)]
    key = sha(b''.join(len(b).to_bytes(4,'big')+b for b in components))
    require(all(components) and uri == 'cyf-personal-workspace://'+key+'/'+digest, 'archive-uri')
    usage_complete(paths, root, read)
    return (sha(canonical(row)), stored(paths, key, digest, int(length)))
