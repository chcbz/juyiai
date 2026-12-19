#!/usr/bin/python3
"""On rotation or nightly, bounded archival on the standalone ECS. Never rotate or unlink a MySQL file."""
import fcntl
import hashlib
import os
from pathlib import Path
import pwd
import re
import secrets
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oss_cold_archive as cold
from oss_cold_archive import require

DATA = Path('/home/isp/apps/mysql/data')
UUID = '44a8c8a8-ffe9-11ea-9ec9-00163e0a4cf9'
G = 1024**3


def sql(statement):
    args = ['/usr/bin/mysql', '--no-defaults', '-uroot', '-S', str(DATA.parent/'mysql.sock'),
            '--connect-timeout=3', '-NBe', statement]
    return [line.split('\t') for line in subprocess.check_output(args, timeout=15).decode().splitlines()]


def candidate():
    require(sql('SELECT @@server_uuid,@@log_bin_basename,@@binlog_checksum,@@gtid_mode,@@binlog_expire_logs_seconds') ==
            [[UUID, str(DATA/'mysql-bin'), 'CRC32', 'OFF', '86400']], 'unexpected database or retention')
    for check in ['SHOW SLAVE HOSTS', 'SHOW SLAVE STATUS',
                  'SELECT 1 FROM performance_schema.replication_connection_configuration LIMIT 1',
                  "SELECT 1 FROM information_schema.processlist WHERE command LIKE 'Binlog Dump%' LIMIT 1"]:
        require(not sql(check), 'replication detected')
    logs = sql('SHOW BINARY LOGS')
    names = [row[0] for row in logs]
    require(names and all(re.fullmatch(r'mysql-bin\.[0-9]{6}', n) for n in names)
            and names == sorted(set(names)) and sql('SHOW MASTER STATUS')[0][0] == names[-1]
            and (DATA/'mysql-bin.index').read_text().splitlines() == ['./'+n for n in names], 'log index drift')
    if len(names) == 1:
        return None
    p = DATA/names[0]
    s = p.lstat()
    require(p.resolve() == p and s.st_mode == 0o100640 and s.st_uid == pwd.getpwnam('mysql').pw_uid
            and s.st_nlink == 1 and 0 < s.st_size == int(logs[0][1]) <= G+64*1024**2
            and logs[0][2] == 'No', 'unexpected closed file')
    return p, names[1], (s.st_dev, s.st_ino, s.st_ctime_ns, s.st_mtime_ns, s.st_size)


def window():
    require(os.environ.get('CYF_IDLE_ADMITTED') == '1' and 3 <= time.localtime().tm_hour < 5,
            'night admission required')
    require(time.monotonic() < float(os.environ['CYF_ARCHIVE_DEADLINE']), 'night budget exhausted')


def archive(item, check=None):
    check = check or window
    p, boundary, sig = item
    digest = hashlib.sha256()
    with os.fdopen(os.open(str(p), os.O_RDONLY | os.O_NOFOLLOW), 'rb') as src:
        st = os.fstat(src.fileno())
        require(sig == (st.st_dev, st.st_ino, st.st_ctime_ns, st.st_mtime_ns, st.st_size), 'file replaced')
        for buf in iter(lambda: src.read(1024**2), b''):
            digest.update(buf)
        src.seek(0)
        sha = digest.hexdigest()
        meta = dict(format='oss-cold-v1', id=secrets.token_hex(24), key=secrets.token_hex(32), sha=sha,
                    path=str(p), size=sig[-1], ctime=sig[2], server_uuid=UUID, identity=sig,
                    state='uploading', created=time.time())
        cold.save(meta)
        print('archive-start', p.name, meta['id'], flush=True)
        aes = cold.AESGCM(bytes.fromhex(meta['key']))
        remote = hashlib.sha256()
        with tempfile.TemporaryDirectory(dir='/home/isp/tasks') as tmp, subprocess.Popen(
                ['/usr/bin/mysqlbinlog', '--no-defaults', '--verify-binlog-checksum', '-'],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL) as parser:
            for i in cold.chunks(meta):
                check()
                obj = Path(tmp)/'cipher'
                obj.write_bytes(aes.encrypt(i.to_bytes(12, 'big'), src.read(cold.BLOCK), sha.encode()))
                cold.cli('cp', str(obj), 'oss://'+cold.BUCKET+'/'+cold.PREFIX+cold.name(meta, i),
                         '--bandwidth-limit', '4M', '--parallel', '1')
                obj.unlink()
                plain = cold.read_chunk(cold.load(meta['id']), i)
                remote.update(plain)
                parser.stdin.write(plain)
                del plain
            parser.stdin.close()
            require(parser.wait(timeout=15) == 0, 'mysqlbinlog failed')
        require(not src.read(1) and remote.hexdigest() == sha and os.fstat(src.fileno()).st_ctime_ns == sig[2],
                'archive mismatch')
    meta.update(state='verified', verified=time.time())
    cold.save(meta)
    require(cold.load(meta['id'])['state'] == 'verified', 'receipt missing')
    print('archive-verified', p.name, meta['id'], sha, sig[-1], flush=True)


def run():
    window()
    fs = os.statvfs('/')
    if (fs.f_blocks-fs.f_bfree)*fs.f_frsize < 42*G or fs.f_bavail*fs.f_frsize < 5*G:
        print('skip: outside routine archival range')
        return
    item = candidate()
    if not item:
        print('skip: no closed binlog')
        return
    # Reserve time for both the 2 MiB/s write budget and the throttled OSS round trip.
    if float(os.environ['CYF_ARCHIVE_DEADLINE']) - time.monotonic() < 120 + item[2][-1]/(900*1024):
        print('skip: insufficient remaining idle budget')
        return
    transfer(item, window)


def rotated():
    # The index changes on rotation and purge, not on each transaction.
    end = time.monotonic() + 1500
    def budget():
        fs = os.statvfs('/')
        require(fs.f_bavail*fs.f_frsize >= 5*G and time.monotonic() < end,
                'archive staging budget exhausted')
    for _ in range(8):
        budget()
        item = candidate()
        if not item:
            return
        transfer(item, budget)


def transfer(item, check):
    cold.private(cold.VAULT)
    with (cold.VAULT/'lock').open('a') as lock:
        # An event must not be lost if a JAR is already streaming. Only the
        # background oneshot may wait on this lock; the nightly path never waits.
        fcntl.flock(lock, fcntl.LOCK_EX | (fcntl.LOCK_NB if check is window else 0))
        check()
        cold.mounted()
        require(candidate() == item, 'prefix changed before upload')
        archive(item, check)
        require(candidate() == item, 'closed prefix changed')
        check()
        sql("SET SESSION lock_wait_timeout=5; PURGE BINARY LOGS TO '%s'" % item[1])
        require(sql('SHOW BINARY LOGS')[0][0] == item[1], 'purge not confirmed')
        print('archive-retired', item[0].name)


if __name__ == '__main__':
    os.umask(0o077)
    if sys.argv[1:] == ['plan']:
        print('oldest closed:', candidate())
    elif sys.argv[1:] == ['rotated']:
        rotated()
    elif sys.argv[1:] == ['night']:
        import idle_cleanup
        window()
        ok, why = idle_cleanup.admission()
        if ok:
            run()
        else:
            print('archive deferred:', why)
    else:
        sys.exit('expected plan, rotated or night')
