#!/usr/bin/python3
"""Explicit, encrypted backups. No bucket-wide listing, policy changes or local source removal."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import tempfile
import time

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

VAULT = Path('/home/isp/conf/cyf-oss-cold')
MOUNT = Path('/mnt/chaoyoufan')
BUCKET = 'chaoyoufan'
PREFIX = 'cyf-cold/v1/'
EP = 'https://oss-cn-shenzhen-internal.aliyuncs.com'
BLOCK = 32 * 1024**2
RATE = 4 * 1024**2


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def private(d):
    s = d.lstat()
    require(d.resolve() == d and s.st_mode == stat.S_IFDIR | 0o700 and not s.st_uid, 'unsafe private directory')


def mounted():
    out = subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE,OPTIONS', str(MOUNT)]).decode().split()
    require(out[0] == 'fuse.ossfs2' and 'ro' in out[1].split(','), 'expected read-only ossfs2 mount')


def name(meta, i):
    return '{}-{:06d}.gcm'.format(meta['id'], i)


def cli(*args):
    subprocess.run(['/usr/local/bin/aliyun', 'ossutil', *args, '--region', 'cn-shenzhen', '--endpoint', EP],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=90,
                   env=dict(os.environ, HOME='/root'))


def save(meta):
    path = VAULT / (meta['id'] + '.json')
    with tempfile.NamedTemporaryFile(dir=str(VAULT), delete=False) as f:
        f.write(json.dumps(meta, sort_keys=True).encode()); f.flush(); os.fsync(f.fileno())
    os.replace(f.name, str(path))
    fd = os.open(str(VAULT), os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def load(ident):
    require(re.fullmatch('[a-f0-9]{48}', ident), 'invalid id')
    p = VAULT / (ident + '.json')
    s = p.lstat()
    require(s.st_mode == 0o100600 and not s.st_uid and s.st_nlink == 1 and s.st_size < 65536, 'unsafe record')
    meta = json.loads(p.read_bytes())
    require(meta['id'] == ident and meta['format'] == 'oss-cold-v1' and 0 < meta['size'] <= BLOCK * 1024
            and re.fullmatch('[a-f0-9]{64}', meta['sha']), 'invalid record')
    return meta


def chunks(meta):
    return range((meta['size'] + BLOCK - 1) // BLOCK)


def read_chunk(meta, i):
    start = time.monotonic()
    size = min(BLOCK, meta['size'] - i*BLOCK) + 16
    data = bytearray()
    with (MOUNT / name(meta, i)).open('rb') as f:
        require(os.fstat(f.fileno()).st_size == size, 'wrong object size')
        while len(data) < size:
            part = f.read(min(1024**2, size-len(data)))
            require(part, 'short object')
            data.extend(part)
            time.sleep(max(0, start + len(data)/RATE - time.monotonic()))
    return AESGCM(bytes.fromhex(meta['key'])).decrypt(i.to_bytes(12,'big'), bytes(data), meta['sha'].encode())


def readback(meta, output=None):
    mounted()
    digest = hashlib.sha256()
    for i in chunks(meta):
        plain = read_chunk(meta, i)
        digest.update(plain)
        if output is not None:
            output.write(plain)
    require(digest.hexdigest() == meta['sha'], 'restored digest mismatch')


def upload(source, sha):
    require(source.parent.parent == Path('/home/isp/baks/cyf-agent-runtime-v1') and source.name=='state.tar.gz',
            'only historical runtime snapshots are supported')
    return upload_checked(source, sha)


def verified_or_upload(source, sha):
    """Caller holds the vault lock. Never trust a prior receipt alone after a restart."""
    st = source.lstat()
    for entry in VAULT.glob('*.json'):
        meta = load(entry.stem)
        if (meta['state'] == 'verified' and meta['sha'] == sha and meta.get('path') == str(source)
                and meta['size'] == st.st_size and meta.get('ctime') == st.st_ctime_ns
                and 0 <= time.time() - meta['verified'] < 86400):
            mounted()
            readback(meta)
            require(time.time() - meta['verified'] < 86400, 'archive expired during verification')
            return meta['id']
    return upload_checked(source, sha)


def upload_checked(source, sha):
    """Internal transfer only: caller holds the vault lock and validates its source scope."""
    mounted()
    s = source.lstat()
    require(source.resolve() == source and s.st_mode == 0o100600 and not s.st_uid and s.st_nlink == 1 and
            0 < s.st_size <= BLOCK * 1024 and re.fullmatch('[a-f0-9]{64}', sha), 'unsafe input')
    meta = dict(format='oss-cold-v1', id=secrets.token_hex(24), key=secrets.token_hex(32), sha=sha,
                path=str(source), ctime=s.st_ctime_ns, size=s.st_size, state='uploading', created=time.time())
    save(meta)
    print('started', meta['id'], flush=True)
    aes = AESGCM(bytes.fromhex(meta['key']))
    local, remote = hashlib.sha256(), hashlib.sha256()
    with tempfile.TemporaryDirectory(dir='/home/isp/tasks') as d, os.fdopen(
            os.open(str(source), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f, ThreadPoolExecutor(1) as pool:
        opened = os.fstat(f.fileno())
        require(os.path.samestat(opened, s) and opened.st_ctime_ns == s.st_ctime_ns, 'source replaced')
        prev = None
        for i in chunks(meta):
            plain = f.read(BLOCK)
            local.update(plain)
            tmp = Path(d) / 'encrypted'
            tmp.write_bytes(aes.encrypt(i.to_bytes(12,'big'), plain, sha.encode()))
            del plain
            cli('cp', str(tmp), 'oss://' + BUCKET + '/' + PREFIX + name(meta,i),
                '--bandwidth-limit', '4M', '--parallel', '1')
            tmp.unlink()
            if prev is not None:
                remote.update(prev.result())
            prev = pool.submit(read_chunk, load(meta['id']), i)
            print(int(time.time()), i+1, len(chunks(meta)), flush=True)
        remote.update(prev.result())
        require(not f.read(1) and os.fstat(f.fileno()).st_ctime_ns == s.st_ctime_ns and
                source.lstat().st_ctime_ns == s.st_ctime_ns, 'source changed')
    require(local.hexdigest() == remote.hexdigest() == sha, 'failed round trip')
    meta.update(state='verified', verified=time.time())
    save(meta)
    print('verified', meta['id'], sha, flush=True)
    return meta['id']


def expire():
    for path in sorted(VAULT.glob('*.json')):
        meta = load(path.stem)
        if time.time() - max(meta['created'], meta.get('verified',0)) <= 86400:
            continue
        # The idle job has a finite time budget. Mark partial sets unavailable
        # before the first DELETE and resume after the last acknowledged object.
        if meta['state'] != 'expiring':
            require(meta['state'] in ('verified', 'uploading'), 'unknown archive state')
            meta.update(state='expiring', next_chunk=0)
            save(meta)
        count = len(chunks(meta))
        require(type(meta['next_chunk']) is int and 0 <= meta['next_chunk'] <= count, 'invalid expiry cursor')
        for i in range(meta['next_chunk'], count):
            cli('api','delete-object','--bucket',BUCKET,'--key',PREFIX+name(meta,i))
            meta['next_chunk'] = i + 1
            save(meta)
        path.unlink()
        print('expired', path.stem)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['upload','verify','restore','expire'])
    parser.add_argument('item', nargs='?')
    parser.add_argument('value', nargs='?')
    args = parser.parse_args()
    private(VAULT)
    with (VAULT / 'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.action == 'upload':
            upload(Path(args.item), args.value)
        elif args.action == 'expire':
            require(os.environ.get('CYF_IDLE_ADMITTED') == '1' and 3 <= time.localtime().tm_hour < 5, 'not idle window')
            expire()
        else:
            meta = load(args.item)
            require(meta['state'] == 'verified', 'not verified')
            if args.action == 'verify':
                readback(meta)
            else:
                dest = Path(args.value)
                private(dest.parent)
                require(not os.path.lexists(str(dest)), 'destination exists')
                with tempfile.NamedTemporaryFile(dir=str(dest.parent)) as f:
                    readback(meta, f); f.flush(); os.fsync(f.fileno()); os.link(f.name, str(dest))
            print('verified', meta['sha'])


if __name__ == '__main__':
    main()
