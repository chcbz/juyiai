#!/usr/bin/env python3
"""Read-only cold-v1 recovery. Use Python 3.11 on the controller, never on worker."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

CHUNK = 8 * 1024 * 1024
VAULT = Path('/home/isp/conf/cyf-cold-backups')
GET = '''
import fcntl, os, shutil, stat, subprocess, sys
from pathlib import Path
mount = Path('/mnt/cyf-worker-build')
d = mount / 'cyf-private-archive'
if (subprocess.check_output(['findmnt','-n','-o','UUID',str(mount)]).strip().decode() != sys.argv[1]
    or d.resolve() != d or d.stat().st_uid or d.stat().st_mode != 0o40700
    or d.stat().st_dev != mount.stat().st_dev):
    raise ValueError('wrong archive volume')
p = d / (sys.argv[2] + '.gcm')
with os.fdopen(os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
    fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
    s = os.fstat(f.fileno())
    if (s.st_mode != 0o100600 or s.st_uid or s.st_nlink != 1 or s.st_size != int(sys.argv[3])
        or s.st_dev != mount.stat().st_dev or p.lstat().st_ino != s.st_ino):
        raise ValueError('wrong archive object')
    shutil.copyfileobj(f, sys.stdout.buffer, 1024*1024)
'''


def decrypt(meta, src, dst):
    # System Python has cryptography; SSH orchestration uses its own interpreter.
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    cipher = AESGCM(bytes.fromhex(meta['key']))
    plain, encrypted = hashlib.sha256(), hashlib.sha256()
    size = meta['size']
    for index, offset in enumerate(range(0, size, CHUNK)):
        block = src.read(min(size - offset, CHUNK) + 16)
        data = cipher.decrypt(index.to_bytes(12, 'big'), block, meta['sha'].encode())
        if len(data) != min(size - offset, CHUNK):
            raise ValueError('invalid length')
        encrypted.update(block)
        plain.update(data)
        if dst is not None:
            dst.write(data)
    if src.read(1) or plain.hexdigest() != meta['sha'] or encrypted.hexdigest() != meta['encrypted']:
        raise ValueError('archive verification failed')


def recover(meta, dest):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'orchestration'))
    from remote_build import RemoteBuild
    size = meta['size']
    if (not isinstance(size, int) or size <= 0 or not re.fullmatch('[a-f0-9]{48}', meta['obj'])
            or not re.fullmatch('[a-f0-9-]{36}', meta['uuid'])):
        raise ValueError('invalid archive metadata')
    with tempfile.TemporaryDirectory(dir='/home/isp/tasks') as temp:
        remote = RemoteBuild('203.32.84.239', '/home/isp/wsps/cyf-build/archive-read', temp,
                             temp+'/control', '/home/isp/conf/cyf-build/known_hosts', '/root/.codex/auth.json')
        try:
            args = ['python3', '-I', '-B', '-c', GET, meta['uuid'], meta['obj'],
                    size + 16*((size+CHUNK-1)//CHUNK)]
            with subprocess.Popen(remote.command(args), env=remote.environment(), stdout=subprocess.PIPE) as ssh:
                try:
                    subprocess.run(['/usr/bin/python3', '-I', '-B', __file__, meta['sha'], '--decrypt'],
                                   stdin=ssh.stdout, stdout=dest or subprocess.DEVNULL, check=True)
                finally:
                    ssh.stdout.close()
                if ssh.wait():
                    raise ValueError('archive download failed')
        finally:
            remote.close()


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('sha')
    parser.add_argument('--output', type=Path, help='new file in a physical root-private staging directory')
    parser.add_argument('--decrypt', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not re.fullmatch('[a-f0-9]{64}', args.sha):
        parser.error('expected sha256')
    key = VAULT / (args.sha+'.json')
    s = key.lstat()
    if (key.resolve() != key or s.st_mode != stat.S_IFREG | 0o600 or s.st_uid or s.st_nlink != 1
            or VAULT.stat().st_uid or VAULT.stat().st_mode != stat.S_IFDIR | 0o700):
        raise ValueError('unsafe key path')
    meta = json.loads(key.read_bytes())
    if meta['sha'] != args.sha:
        raise ValueError('wrong key record')
    if args.decrypt:
        decrypt(meta, sys.stdin.buffer, sys.stdout.buffer)
        return
    if args.output is None:
        recover(meta, None)
    else:
        parent = args.output.parent
        if (parent.resolve() != parent or parent.stat().st_uid or parent.stat().st_mode != 0o40700
                or os.path.lexists(args.output)):
            raise ValueError('unsafe or existing destination')
        with tempfile.NamedTemporaryFile(dir=parent) as tmp:
            recover(meta, tmp)
            os.fsync(tmp.fileno())
            os.link(tmp.name, args.output)
    print('verified', args.sha, meta['size'])


if __name__ == '__main__':
    main()
