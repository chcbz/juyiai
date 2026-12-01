#!/usr/bin/python3
"""Retire recognized completed API/Web output transports regardless of deployment.

Never deletes final install packages, source transports, caches or active tasks.
Keep all non-program evidence before unlink; preserve original result/receipts.
"""
import argparse, contextlib, fcntl, gzip, hashlib, importlib.util, json, os, re, stat, sys, tarfile
from pathlib import Path

spec = importlib.util.spec_from_file_location('transport_retention_base', str(Path(__file__).with_name('rebuildable_cache_cleanup.py')))
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
Unsafe = base.Unsafe
MAX_DOC = 16 * 1024 * 1024
MAX_EVIDENCE = 64 * 1024 * 1024
MAX_MEMBERS = 20000
# Shared by discovery and scope: admit known task families, never arbitrary roots.
TASK_NAME = re.compile(r'(?:cyf|jyt|workbench|hall)-[A-Za-z0-9_.-]+')

class Paths(base.Paths):
    def __init__(self):
        super().__init__()
        self.transport_roots = [Path('/home/isp/tasks'), Path('/home/isp/state'), Path('/tmp'), Path('/var/tmp')]
        self.transport_audit = Path('/home/isp/baks/host-cleanup/deployed-transports')


def scope(paths, archive):
    if not archive.is_absolute() or '..' in archive.parts or str(archive) != str(archive.resolve()):
        raise Unsafe('nonphysical transport path')
    if archive.name not in ('api-output.tar', 'web-output.tar'):
        raise Unsafe('unknown transport filename/component')
    for root in paths.transport_roots:
        if root in archive.parents:
            rel = archive.relative_to(root)
            if len(rel.parts) < 3 or not TASK_NAME.fullmatch(rel.parts[0]):
                raise Unsafe('unrecognized task scope')
            task = root / rel.parts[0]
            base.guard(paths, archive, task)
            return task
    raise Unsafe('outside transport bases')


def document(path):
    value, sig = base.artifact_document(path)
    if not isinstance(value, dict): raise Unsafe('document is not an object')
    return value, sig


def hash_stream(stream, sink=None):
    h = hashlib.sha256(); total = 0
    while True:
        data = stream.read(1024 * 1024)
        if not data: break
        total += len(data); h.update(data)
        if sink is not None: sink.write(data)
    return h.hexdigest(), total



def evidence(retained, key, data, preserve):
    digest = hashlib.sha256(data).hexdigest()
    if preserve:
        stem = hashlib.sha256(key.encode()).hexdigest() + '.evidence'
        legacy = retained / stem
        target = retained / (stem + '.gz')
        if os.path.lexists(str(legacy)):
            if base.digest(legacy, base.signature(base.regular(legacy))) != digest:
                raise Unsafe('retained evidence changed')
        elif os.path.lexists(str(target)):
            sig = base.signature(base.regular(target))
            with gzip.open(str(target), 'rb') as f:
                old = f.read(MAX_DOC + 1)
            if old != data or base.signature(base.regular(target)) != sig:
                raise Unsafe('compressed retained evidence changed')
        else:
            fd = os.open(str(target), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, 'wb') as out:
                with gzip.GzipFile(filename='', mode='wb', fileobj=out, mtime=0) as zipped:
                    zipped.write(data)
                out.flush(); os.fsync(out.fileno())
    return {'sha256': digest, 'size': len(data), 'encoding': 'gzip-or-legacy-raw'}


def missing_api_copy(stream, record, retained, preserve):
    """A completed API transport may be its last package copy.

    User permits its retirement, not loss of embedded build/receipt evidence.
    Hash all package bytes against build metadata without a disk-sized copy.
    """
    class Reader:
        def __init__(self, raw): self.raw=raw; self.h=hashlib.sha256(); self.size=0
        def read(self, n=-1):
            data=self.raw.read(n); self.h.update(data); self.size+=len(data); return data
    reader=Reader(stream); docs={}; total=0; payload=None; seen=set()
    with tarfile.open(fileobj=reader, mode='r|*') as nested:
        for member in nested:
            name=member.name
            while name.startswith('./'): name=name[2:]
            if name.startswith('/') or '..' in name.split('/') or name in seen: raise Unsafe('unsafe nested API package')
            seen.add(name)
            if len(seen)>MAX_MEMBERS: raise Unsafe('oversized nested API package')
            if member.isdir(): continue
            if not member.isfile(): raise Unsafe('linked/special nested API member')
            content=nested.extractfile(member)
            if name=='application.jar':
                if payload is not None: raise Unsafe('duplicate nested application JAR')
                payload,_=hash_stream(content)
            else:
                total+=member.size
                if member.size>MAX_DOC or total>MAX_EVIDENCE: raise Unsafe('oversized nested API evidence')
                data=content.read(MAX_DOC+1)
                if len(data)!=member.size: raise Unsafe('short nested API evidence')
                key='package/api.tar!/'+name; digest=hashlib.sha256(data).hexdigest()
                docs[key]=evidence(retained, key, data, preserve)
    while reader.read(1024*1024): pass
    if payload!=record.get('candidate_sha256') or not docs: raise Unsafe('missing nested API build payload/evidence binding')
    return reader.h.hexdigest(),reader.size,docs,total


def nested_web(stream, source, retained, preserve):
    # Hash the exact gzip/TAR bytes while checking the embedded build manifest.
    class Reader:
        def __init__(self, raw): self.raw=raw; self.h=hashlib.sha256(); self.size=0
        def read(self, n=-1):
            data=self.raw.read(n); self.h.update(data); self.size+=len(data); return data
    reader=Reader(stream); actual={}; manifest=None; manifest_data=None; seen=set()
    with tarfile.open(fileobj=reader, mode='r|*') as nested:
        for member in nested:
            name=member.name
            while name.startswith('./'): name=name[2:]
            if name.startswith('/') or '..' in name.split('/') or name in seen:
                raise Unsafe('unsafe nested Web package')
            seen.add(name)
            if len(seen)>MAX_MEMBERS: raise Unsafe('oversized nested Web package')
            if member.isdir(): continue
            if not member.isfile(): raise Unsafe('linked/special nested Web member')
            f=nested.extractfile(member)
            if name=='cyf-local-build.json':
                if member.size>MAX_DOC: raise Unsafe('oversized Web manifest')
                manifest_data=f.read(MAX_DOC+1)
                if len(manifest_data)!=member.size: raise Unsafe('short Web manifest')
                manifest=json.loads(manifest_data.decode('utf-8'))
            else:
                sha,size=hash_stream(f); actual[name]={'sha256':sha,'size':size}
    while reader.read(1024*1024): pass
    if not isinstance(manifest,dict) or not actual or manifest.get('files')!=actual:
        raise Unsafe('nested Web file/manifest mismatch')
    if any(manifest.get('source',{}).get(k)!=source[k] for k in ('commit','tree')):
        raise Unsafe('nested Web source mismatch')
    key='package/web.tgz!/cyf-local-build.json'
    proof=evidence(retained,key,manifest_data,preserve)
    return reader.h.hexdigest(),reader.size,{key:proof},len(manifest_data)


def inspect(paths, archive, usage, preserve=False):
    task=scope(paths,archive)
    if base.used(usage,task) or base.used(usage,archive): raise Unsafe('task/transport is active')
    component=archive.name.split('-')[0]
    sig=base.signature(base.regular(archive))
    receipt_path=archive.parent/'transport.json'
    base.guard(paths,receipt_path,task)
    receipt,receipt_sig=document(receipt_path)
    if receipt.get('format')!='cyf-local-remote-build-transport-v1': raise Unsafe('unknown transport receipt')
    downloads=[t for t in receipt.get('transfers',[]) if isinstance(t,dict) and t.get('direction')=='download' and t.get('component')==component]
    if len(downloads)!=1: raise Unsafe('missing/ambiguous download binding; not a recognized output transport')
    transfer=downloads[0]
    remote_source=receipt.get('sources',{}).get(component)
    outer_sha=base.digest(archive,sig)
    if transfer.get('size')!=sig[6] or transfer.get('sha256')!=outer_sha: raise Unsafe('transport digest/size mismatch')
    retained=paths.transport_audit/outer_sha
    # Read the bounded result first: TAR member order is not trusted.
    with tarfile.open(str(archive),'r:*') as bundle:
        results=[]
        for count, member in enumerate(bundle, 1):
            if count>MAX_MEMBERS: raise Unsafe('oversized member list')
            if member.name=='result.json': results.append(member)
        if len(results)!=1 or not results[0].isfile() or results[0].size>MAX_DOC:
            raise Unsafe('missing/invalid output result; not a recognized transport')
        result=json.loads(bundle.extractfile(results[0]).read(MAX_DOC+1).decode('utf-8'))
    if not isinstance(result,dict) or result.get('status') not in ('BUILT','FAIL'):
        raise Unsafe('unknown/in-progress build result')
    source=result.get('source',{})
    if not isinstance(source,dict) or not all(re.fullmatch('[0-9a-f]{40}',str(source.get(k,''))) for k in ('commit','tree')):
        raise Unsafe('invalid archived build source')
    if remote_source is not None and (not isinstance(remote_source,dict) or any(remote_source.get(k)!=source[k] for k in ('commit','tree'))):
        raise Unsafe('archived/transport source mismatch')
    if preserve:
        paths.transport_audit.mkdir(mode=0o700,parents=True,exist_ok=True);base.physical(paths.transport_audit)
        retained.mkdir(mode=0o700,exist_ok=True);base.physical(retained)
    expected='package/'+{'api':'api.tar','web':'web.tgz'}[component]
    members={};seen=set();total=0;seen_package=False;package_path=None
    fd=os.open(str(archive),os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,'rb') as raw:
        if base.signature(os.fstat(raw.fileno()))!=sig: raise Unsafe('transport changed before inspection')
        with tarfile.open(fileobj=raw,mode='r|*') as bundle:
            for member in bundle:
                name=member.name
                if not member.isfile() or name.startswith('/') or '..' in name.split('/') or str(Path(name))!=name or name in seen:
                    raise Unsafe('unsafe/duplicate archive member')
                seen.add(name)
                if len(seen)>MAX_MEMBERS: raise Unsafe('oversized member list')
                stream=bundle.extractfile(member)
                if name==expected:
                    if result['status']!='BUILT': raise Unsafe('failed result with package payload')
                    if component=='api':
                        meta=result.get('package',{});package=meta.get('package',{});identity=meta.get('identity',{})
                        if any(identity.get(k)!=source[k] for k in ('commit','tree')): raise Unsafe('API package source mismatch')
                        got,size,docs,n=missing_api_copy(stream,{'candidate_sha256':meta.get('applicationJarSha256')},retained,preserve)
                        expected_sha=package.get('sha256')
                        if size!=package.get('size'): raise Unsafe('API package size mismatch')
                        package_path=package.get('path')
                    else:
                        package=result.get('artifact',{});expected_sha=package.get('sha256');package_path=package.get('path')
                        got,size,docs,n=nested_web(stream,source,retained,preserve)
                    if not re.fullmatch('[0-9a-f]{64}',str(expected_sha)) or got!=expected_sha:
                        raise Unsafe('inner build package digest mismatch')
                    members.update(docs);total+=n;seen_package=True
                    members[name]={'sha256':got,'size':size,'program_payload_retired':True}
                else:
                    total+=member.size
                    if member.size>MAX_DOC or total>MAX_EVIDENCE: raise Unsafe('unbounded/unknown nonpackage payload')
                    data=stream.read(MAX_DOC+1)
                    if len(data)!=member.size: raise Unsafe('short archive member')
                    members[name]=evidence(retained,name,data,preserve)
                if total>MAX_EVIDENCE: raise Unsafe('oversized combined evidence')
        if base.signature(os.fstat(raw.fileno()))!=sig: raise Unsafe('transport changed during inspection')
    if result['status']=='BUILT' and not seen_package: raise Unsafe('built result missing final package')
    checks=[(archive,sig),(receipt_path,receipt_sig)]
    for p,expected_sig in checks:
        if base.signature(base.regular(p))!=expected_sig: raise Unsafe('bound file changed')
    return dict(path=str(archive),component=component,signature=sig,sha256=outer_sha,
                allocated=archive.lstat().st_blocks*512,build_status=result['status'],deployment_required=False,
                source_binding='transport-and-result' if remote_source is not None else 'download-digest-and-result',
                policy='all-recognized-completed-output-transports',package=package_path,
                retained_evidence_bytes=total,evidence_directory=str(retained),task=str(task),checks=checks,members=members)


@contextlib.contextmanager
def locks(paths, component, inherited=None):
    held = []
    try:
        lockfiles = [(paths.lock, 0o644)] + paths.artifact_locks[component] + paths.build_locks
        for index, (p, mode) in enumerate(lockfiles):
            st = p.lstat()
            if not stat.S_ISREG(st.st_mode) or st.st_uid != 0 or st.st_nlink != 1 or stat.S_IMODE(st.st_mode) != mode:
                raise Unsafe('unsafe/missing existing lock')
            fd = os.dup(inherited) if index == 0 and inherited is not None else os.open(str(p), os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK)
            held.append(fd)
            if base.signature(os.fstat(fd)) != base.signature(st): raise Unsafe('lock changed')
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if base.signature(p.lstat()) != base.signature(st): raise Unsafe('lock replaced')
        yield
    finally:
        for fd in reversed(held): os.close(fd)


def retire(paths, archive, mode='plan', inherited=None):
    archive = base.layout.canonical_host_path(archive)
    # Filename validation before lock selection; no user-selected lock paths.
    task = scope(paths, archive); component = archive.name.split('-')[0]
    with locks(paths, component, inherited):
        row = inspect(paths, archive, base.proc.snapshot(paths.proc), preserve=mode == 'clean')
        if mode == 'clean':
            fresh = base.proc.snapshot(paths.proc)
            if base.used(fresh, task) or base.used(fresh, archive): raise Unsafe('active before unlink')
            for p, sig in row['checks']:
                if base.signature(base.regular(p)) != sig: raise Unsafe('binding changed before unlink')
            # Evidence/intent must be durable before deletion. No original receipt mutation.
            dest = Path(row['evidence_directory']); manifest = dict(row)
            manifest['checks'] = [(str(p), sig) for p, sig in row['checks']]
            base.atomic_json(dest / 'intent.json', manifest)
            if base.used(base.proc.snapshot(paths.proc), task): raise Unsafe('task became active')
            for p, expected in row['checks']:
                if base.signature(base.regular(p)) != expected: raise Unsafe('binding changed after evidence audit')
            dfd = base.logger.open_parent(archive)
            try:
                base.guard(paths, archive, task)
                if base.signature(os.stat(archive.name, dir_fd=dfd, follow_symlinks=False)) != tuple(row['signature']): raise Unsafe('anchored archive changed')
                if base.digest(archive, row['signature'], dfd) != row['sha256']: raise Unsafe('archive changed before unlink')
                os.unlink(archive.name, dir_fd=dfd); os.fsync(dfd)
            finally: os.close(dfd)
            base.atomic_json(dest / 'removed.json', {'path': str(archive), 'removed_allocated_bytes': row['allocated'], 'sha256': row['sha256']})
        row.pop('checks'); row.pop('members'); row['removed'] = mode == 'clean'
        return row


def discover(paths):
    skip = {'.git', 'node_modules', 'build', 'downloads', 'caches', 'cache', 'unified', 'agents', 'sessions', 'retained-artifact-evidence'}
    count = 0
    for root in paths.transport_roots:
        if not root.is_dir(): continue
        for directory, dirs, files in os.walk(str(root), followlinks=False):
            p = Path(directory); depth = len(p.relative_to(root).parts)
            dirs[:] = sorted(n for n in dirs if n not in skip and not n.startswith('.') and depth < 6 and not (p / n).is_symlink()
                             and (depth != 0 or TASK_NAME.fullmatch(n)))
            count += 1
            if count > 20000: raise Unsafe('bounded transport discovery limit')
            if 'transport.json' in files:
                for component in ('api', 'web'):
                    archive = p / (component + '-output.tar')
                    if archive.name in files: yield archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['plan', 'clean'])
    parser.add_argument('--archive', type=Path, action='append', default=[])
    parser.add_argument('--host-lock-fd', type=int)
    args = parser.parse_args()
    if args.mode == 'clean' and os.geteuid() != 0: parser.error('root required')
    paths = Paths(); result = {'stage': 'deployed_transports', 'mode': args.mode, 'removed_files': 0, 'reclaimed_allocated_bytes': 0, 'candidates': [], 'skips': [], 'caches_preserved': True, 'deployment_required': False}
    for archive in args.archive or discover(paths):
        try:
            row = retire(paths, archive, args.mode, args.host_lock_fd)
            result['candidates'].append(row)
            if row['removed']: result['removed_files'] += 1; result['reclaimed_allocated_bytes'] += row['allocated']
        except (OSError, ValueError, KeyError, TypeError, Unsafe, tarfile.TarError) as exc:
            result['skips'].append({'path': str(archive), 'reason': str(exc)})
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0

if __name__ == '__main__':
    try: sys.exit(main())
    except (OSError, ValueError, Unsafe) as exc:
        print('WARNING: deployed transport cleanup stopped safely: ' + str(exc), file=sys.stderr); sys.exit(1)
