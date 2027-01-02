#!/usr/bin/python3 -I
"""Private SSH-worker adapter for TeamDeliveryCanaryTest, never a service or installer.

Stage a root-owned copy as <batch>/delivery/launch alongside the verified node
and runtime snapshot. Only the isolated API test unit may invoke this copy.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import sys

ENTRY = 'conf/codex-bridge/test/fixtures/team-delivery-http.mjs'
ENTRY_SHA = 'cede85ea2876fa97b3ace97a210b229998966c555453d9a1105ab9889b5e5dec'
BASE = Path('/mnt/cyf-worker-build/local-build')
SOURCE = Path('/home/isp/wsps/cyf-build')


def require(condition):
    if not condition:
        raise ValueError('isolated delivery input refused')


def bind(base, argv, job):
    batch = base.parent.name
    require(re.fullmatch(r'cyf-[a-z0-9-]+-api', batch) and base == BASE / batch / 'delivery')
    require(argv == [str(SOURCE / batch / 'runtime' / ENTRY)])
    require(re.fullmatch(r'http://127\.0\.0\.1:[1-9][0-9]{0,4}', job['origin']))
    require(Path(job['root']).is_absolute() and type(job['announceOnly']) is bool)
    require(job['dropConsumeAck'] is False and job['template'] == 'notice:1')
    pair = job['sessions']
    require(len(pair) == 2 and len({p['session']['canonicalAgentId'] for p in pair}) == 2)
    # One private journal per run. Never use a caller-supplied path for host I/O.
    identity = json.dumps([job['origin'], job['root'], pair], sort_keys=True).encode()
    return batch, hashlib.sha256(identity).hexdigest()


# The parent sends input only after verifying the transient identity. No session
# in argv, unit properties, environment, output or a temporary input file.
CHILD = '''import os, socket, sys
base, net, entry = sys.argv[1:]
if os.getuid() == 0 or socket.if_nameindex() != [(1, 'lo')] or os.stat('/proc/self/ns/net').st_ino != int(net):
    sys.exit(1)
print(os.getuid(), flush=True)
if os.read(0, 1) != b'1':
    sys.exit(1)
work = base + '/work'
os.chdir(work)
os.umask(0o077)
os.execve(base+'/node', ['node', base+'/runtime/'+entry],
          dict(HOME=work, TMPDIR=work, PATH='/usr/bin:/bin'))
'''


def check_private_root(work):
    info = work.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and stat.S_IMODE(info.st_mode) == 0o700)


def launch(base, batch, job, binding):
    unit = 'cyf-delivery-' + hashlib.sha256(batch.encode()).hexdigest()[:16]
    work = base / 'work'
    pin = base / 'pair'
    if pin.exists():
        # A new empty root must not silently replace a provider's private journal.
        for index in range(len(job['sessions'])):
            require(stat.S_ISDIR((work / f'runtime{index}').lstat().st_mode))
    else:
        require(job['announceOnly'])
        work.mkdir(mode=0o700)
    check_private_root(work)
    properties = ['DynamicUser=yes', 'PrivateNetwork=yes', 'JoinsNamespaceOf='+batch+'.service',
                  'BindsTo='+batch+'.service', 'ProtectHome=yes', 'PrivateDevices=yes',
                  'NoNewPrivileges=yes', 'MemoryMax=1200M', 'MemorySwapMax=0',
                  'KillMode=control-group', 'ReadWritePaths='+str(work)]
    command = ['/usr/bin/systemd-run', '--quiet', '--collect', '--wait', '--pipe', '--unit='+unit,
               *('--property='+p for p in properties), '/usr/bin/python3', '-I', '-c', CHILD,
               str(base), str(os.stat('/proc/self/ns/net').st_ino), ENTRY]
    job = dict(job, root=str(work))
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0) as child:
        uid = int(child.stdout.readline())
        require(61184 <= uid <= 65519)
        expected = f'{uid}:{binding}'
        if pin.exists():
            require(pin.read_text() == expected)
        os.chown(work, uid, uid)
        try:
            output, _ = child.communicate(b'1' + json.dumps(job).encode())
            sys.stdout.buffer.write(output)
            if child.returncode == 0 and not pin.exists():
                with pin.open('x') as stream:
                    stream.write(expected)
            return child.returncode
        finally:
            os.chown(work, 0, 0)


def main():
    base = Path(__file__).parent
    os.umask(0o077)
    job = json.load(sys.stdin)
    batch, binding = bind(base, sys.argv[1:], job)
    require(os.getuid() == 0 and base.resolve() == base and socket.if_nameindex() == [(1, 'lo')])
    groups = Path('/proc/self/cgroup').read_text().splitlines()
    require(any(batch + '.service' in line.split('/') for line in groups))
    for directory in (base.parent, base):
        info = directory.stat()
        require(info.st_uid == 0 and not info.st_mode & 0o022)
    entry = base / 'runtime' / ENTRY
    require(entry.resolve() == entry and hashlib.sha256(entry.read_bytes()).hexdigest() == ENTRY_SHA)
    return launch(base, batch, job, binding)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        sys.exit('isolated delivery unavailable')
