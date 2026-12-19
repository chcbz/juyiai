#!/usr/bin/python3
"""Narrow isp-to-native-installer adapter. No shell, path or environment supplied by callers."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import socket
import struct
import subprocess
import tempfile

CONTROL = Path('/var/lib/cyf-isp-release')
TASKS = Path('/home/isp/tasks')
API = Path('/home/isp/hosts/cyf/api/cyf-api-kit.jar')
WEB = Path('/home/isp/hosts/cyf/web/kit/index.html')
HELPERS = {'api': '/usr/local/sbin/cyf-api-flow-deploy', 'web': '/usr/local/sbin/cyf-web-flow-deploy'}
ENV = {'PATH': '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin', 'HOME': '/root', 'LANG': 'C.UTF-8'}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            digest.update(block)
    return digest.hexdigest()


def status(component):
    path = Path('/home/isp/state/cyf-' + component + '-flow/record.json')
    record = json.loads(path.read_bytes())
    if component == 'api':
        token = sha(API)
        check(record['status'] == 'installed' and record['candidate_sha256'] == token, 'api predecessor')
        health = subprocess.check_output(['/usr/local/sbin/cyf-api-kit','status'], env=ENV, stderr=subprocess.DEVNULL)
        check({b'HEALTH=UP', b'ARTIFACT_ATTESTATION=MATCH'} <= set(health.splitlines()), 'api health')
    else:
        check(record['status'] == 'online_verified', 'web predecessor')
        token = sha(WEB) + ':' + sha(path)
    return dict(previous=token, source=record['source'], package=record['package']['sha256'])


def validate(request):
    check(type(request) is dict and request.get('component') in HELPERS, 'component')
    check(request.get('action') in ('status', 'verify', 'install'), 'action')
    fields = {'action','component'}
    if request['action'] == 'status':
        check(set(request) == fields, 'status fields')
        return
    check(set(request) == fields | {'source','previous','sha256'}, 'unexpected fields')
    source = request['source']
    check(type(source) is dict and set(source) == {'commit','tree','version','buildId'}, 'source')
    check(all(re.fullmatch('[0-9a-f]{40}', source[k]) for k in ('commit','tree')), 'revision')
    check(re.fullmatch('[0-9a-f]{64}', request['sha256']), 'digest')
    check(re.fullmatch(r'cyf-[a-z0-9-]{1,38}-' + request['component'], source['buildId']), 'batch')
    check(re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+' + ('-SNAPSHOT' if request['component']=='api' else ''), source['version']), 'version')


# Constant read-only probe at the pinned build host. No commands, options or paths from isp.
PROBE = '''import sys,pathlib,json,hashlib,os,stat
component,batch=sys.argv[1:]
api=component=='api'
root=pathlib.Path('/home/isp/state/cyf-local-build' if api else '/home/isp/state/cyf-build')/batch
if api:root=root/'api'
def need(ok):
 if not ok:raise ValueError('worker verification failed')
def file(name):
 p=root/name
 need(p.resolve()==p and p.is_file() and p.stat().st_uid==0 and not p.stat().st_mode&0o022)
 return p
d=json.loads(file('result.json').read_bytes())
need(d['status']=='BUILT' and d['sourceUnchanged'] is True and d['wallSeconds']<=600)
p=file('package/api.tar' if api else 'package/web.tgz')
with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
if api:
 x=d['package'];source=x['identity'];ref=x['package'];need(d['exitCode']==0 and d['artifact']['sha256']==x['applicationJarSha256'])
 extra={'receipt_sha256':x['receiptSha256'],'jar_sha256':x['applicationJarSha256']}
else:
 m=json.loads(file('manifest.json').read_bytes()); source=dict(m['source'],version=m['version'],buildId=m['buildId']);ref=d['artifact']
 need(m['tests']['stats']['failures']==0 and m['tests']['stats']['passes']>0)
 need(hashlib.sha256(file('runtime-config.json').read_bytes()).hexdigest()==d['runtimeConfigSha256'])
 extra={'config':d['runtimeConfigSha256']}
need(ref['path']==str(p) and ref['sha256']==h and source['buildId']==batch and all(d['source'][k]==source[k] for k in ('commit','tree')))
print(json.dumps(dict(source=source,sha256=h,size=p.stat().st_size,extra=extra)))'''


def verify_worker(component, source, digest):
    # Run network authentication without privileges. Local SSH config, agents,
    # proxies and caller-controlled host keys are deliberately not consulted.
    args = ['/usr/sbin/runuser','-u','isp','--','/usr/bin/env','-i','HOME=/home/isp','PATH=/usr/bin:/bin',
            'DISPLAY=:0','SSH_ASKPASS_REQUIRE=force','SSH_ASKPASS=/usr/local/libexec/cyf/cyf-isp-release-askpass',
            '/usr/bin/setsid','-w','/usr/bin/ssh','-F','/dev/null','-o','IdentitiesOnly=yes','-o','PubkeyAuthentication=no',
            '-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile=/usr/local/libexec/cyf/build-worker-known-hosts',
            '-o','GlobalKnownHostsFile=/dev/null','-o','NumberOfPasswordPrompts=1','-o','ConnectTimeout=15',
            'root@203.32.84.239','/usr/bin/python3','-I','-B','-',component,source['buildId']]
    output = subprocess.run(args,input=PROBE.encode(),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=60,check=True)
    report = json.loads(output.stdout)
    check(report['source']==source and report['sha256']==digest, 'worker mismatch')
    check(type(report['size']) is int and report['size']>0, 'size')
    if component == 'web':
        check(report['extra']['config']==(CONTROL/'web-config.sha256').read_text().strip(), 'public config')
    return report


def send(sock, answer):
    sock.sendall(json.dumps(answer,sort_keys=True).encode()+b'\n')


def dispatch(sock, stream, request):
    validate(request)
    component = request['component']
    previous = status(component)
    if request['action']=='status':
        return dict(ok=True, **previous)
    check(request['previous']==previous['previous'], 'stale predecessor')
    source = request['source']
    check(source['buildId'] != previous['source']['buildId'], 'already installed')
    report = verify_worker(component, source, request['sha256'])
    if request['action']=='verify':
        return dict(ok=True, source=source, sha256=report['sha256'])
    folder=Path(tempfile.mkdtemp(prefix='cyf-isp-install-',dir=str(TASKS)))
    check(folder.resolve()==folder and folder.stat().st_uid==0, 'unsafe staging')
    folder.chmod(0o700)
    package=folder/('api.tar' if component=='api' else 'web.tgz')
    send(sock, {'receive':True})
    remaining=report['size']
    with package.open('xb') as f:
        while remaining:
            block=stream.read(min(1048576,remaining))
            check(block,'incomplete upload')
            f.write(block)
            remaining-=len(block)
        f.flush();os.fsync(f.fileno())
    check(not stream.read(1) and sha(package)==report['sha256'],'upload mismatch')
    descriptor=dict(source_kind='LOCAL',source=source,package=dict(path=str(package),size=report['size'],sha256=report['sha256']))
    if component=='api':
        descriptor.update(schema_version=4, consumed=False,expected_previous_sha256=previous['previous'],
                          jar_sha256=report['extra']['jar_sha256'],receipt_sha256=report['extra']['receipt_sha256'])
    else:
        index,record=previous['previous'].split(':')
        descriptor.update(schema_version=1,previousIndexSha256=index,previousRecordSha256=record)
    path=folder/'install-descriptor.json'
    with path.open('x') as f:
        json.dump(descriptor,f);f.flush();os.fsync(f.fileno())
    check(status(component)==previous,'predecessor changed')
    with (folder/'install.log').open('xb') as log:
        ret=subprocess.call([HELPERS[component],'--source-local',str(path)],env=ENV,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    check(ret==0,'native install failed '+folder.name)
    after=status(component)
    check(after['source']==source and after['package']==report['sha256'],'installed identity')
    return dict(ok=True, evidence=folder.name, **after)


def main():
    os.umask(0o077)
    sock=socket.socket(fileno=0)
    sock.settimeout(45)
    _,uid,_=struct.unpack('3i',sock.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
    check(uid==pwd.getpwnam('isp').pw_uid,'peer')
    with sock.makefile('rb') as stream, (CONTROL/'request.lock').open('a') as lock:
        try:
            line=stream.readline(2049)
            check(len(line)<=2048 and line.endswith(b'\n'),'invalid message')
            request=json.loads(line)
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            result=dispatch(sock,stream,request)
        except Exception as exc:
            result=dict(ok=False,error=str(exc) if type(exc) is ValueError else type(exc).__name__)
        print(json.dumps(dict(uid=uid,result=result)),flush=True)
        send(sock,result)


if __name__=='__main__':
    main()
