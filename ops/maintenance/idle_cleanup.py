#!/usr/bin/python3
"""Night-only admission for custom cleanup; fail closed, never scan task payloads."""
import datetime
import json
import tempfile
import os
from pathlib import Path
import sys
import time

MIN_AVAILABLE = 1024 ** 3
MAX_LOAD_PER_CPU = 0.70
MAX_CPU_BUSY = 0.30
MAX_IOWAIT = 0.10


def cpu_snapshot():
    fields = Path('/proc/stat').read_text().splitlines()[0].split()
    if fields[0] != 'cpu' or len(fields) < 9:
        raise ValueError('incomplete CPU counters')
    values = [int(v) for v in fields[1:9]]  # exclude guest double counting
    return sum(values), values[3], values[4]


def available_memory():
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'):
            return int(line.split()[1]) * 1024
    raise ValueError('MemAvailable missing')


def process_ticks():
    # Two snapshots only; never read command lines or the environment.
    rows = {}
    for path in Path('/proc').glob('[0-9]*/stat'):
        try:
            name, tail = path.read_bytes().rsplit(b')', 1)
            fields = tail.split()
            rows[(int(path.parent.name), int(fields[19]))] = (
                int(fields[11])+int(fields[12]), name.split(b'(', 1)[1].decode('ascii', 'replace'))
        except (OSError, IndexError, ValueError):
            continue
    return rows


def admission(now=None):
    live = now is None
    now = now or datetime.datetime.now()
    # Host timezone is Asia/Shanghai; no daytime scheduled/manual service cleanup.
    if not (3 <= now.hour < 5):
        return False, 'outside 03:00-05:00 maintenance window'
    if available_memory() < MIN_AVAILABLE:
        return False, 'available memory below 1 GiB'
    cpus = os.cpu_count()
    if not cpus or os.getloadavg()[0] > cpus * MAX_LOAD_PER_CPU:
        return False, 'one-minute load above 0.70 per CPU'
    processes = process_ticks()
    before = cpu_snapshot()
    time.sleep(30)
    after = cpu_snapshot()
    total, idle, wait = [b-a for a,b in zip(before, after)]
    if total <= 0 or idle < 0 or wait < 0 or idle + wait > total:
        return False, 'invalid CPU sample'
    busy = (total-idle-wait) / float(total)
    iowait = wait / float(total)
    if busy > MAX_CPU_BUSY or iowait > MAX_IOWAIT:
        # Only persistent processes; do not attribute CPU to recycled PIDs.
        top = sorted(((ticks-processes[key][0], key[0], name)
                      for key, (ticks, name) in process_ticks().items()
                      if key in processes and ticks > processes[key][0]), reverse=True)[:5]
        print('cyf-host-cleanup top (whole host %):', json.dumps([
            dict(pid=pid, name=name, cpu=round(delta*100/total, 2))
            for delta, pid, name in top]), file=sys.stderr, flush=True)
        return False, 'CPU busy %.1f%% / IO wait %.1f%%' % (busy*100,iowait*100)
    if live and not 3 <= datetime.datetime.now().hour < 5:
        return False, 'window closed during sampling'
    if available_memory() < MIN_AVAILABLE or os.getloadavg()[0] > cpus * MAX_LOAD_PER_CPU:
        return False, 'load or memory pressure after sampling'
    return True, 'idle admission passed: CPU %.1f%% / IO wait %.1f%%' % (busy*100, iowait*100)


TABLES = {'audit_table': 'core_log', 'chat_table': 'chat_message',
          'schedule_table': 'task_scheduled_work'}


def capacity(allowed, reason, root=Path('/home/isp/baks/host-cleanup'),
             data=Path('/home/isp/apps/mysql/data')):
    # A bounded ring independent of journal rotation. No tree walk or DB query.
    day = datetime.date.today().toordinal()
    fs = os.statvfs('/')
    used = (fs.f_blocks-fs.f_bfree)*fs.f_frsize
    row = dict(day=day, date=str(datetime.date.today()), used=used, available=fs.f_bavail*fs.f_frsize,
               margin45=45*1024**3-used, admitted=allowed, reason=reason)
    # A rotation or an inaccessible tablespace must not lose the root sample.
    try:
        row['binlog'] = sum(p.stat().st_blocks*512 for p in data.glob('mysql-bin.[0-9]*'))
    except OSError:
        row['binlog'] = None
    for field, table in TABLES.items():
        try:
            row[field] = (data/'jia'/(table+'.ibd')).stat().st_blocks*512
        except OSError:
            row[field] = None
    if root.resolve() != root or root.stat().st_uid or root.stat().st_mode & 0o077:
        raise ValueError('unsafe audit root')
    path = root/('capacity-%02d.json' % (day % 35))
    prev = root/('capacity-%02d.json' % ((day-1) % 35))
    if prev.is_file() and not prev.is_symlink():
        last = json.loads(prev.read_text())
        if last.get('day') == day-1:
            row['delta24h'] = used-int(last['used'])
            row['delta24hBytes'] = {
                k: row[k]-last[k] for k in ('binlog', *TABLES)
                if isinstance(row[k], int) and isinstance(last.get(k), int)}
            row['projected45'] = used+max(0, row['delta24h']) >= 45*1024**3
    with tempfile.NamedTemporaryFile(dir=str(root), delete=False) as f:
        f.write(json.dumps(row, sort_keys=True).encode())
    os.replace(f.name, str(path))
    print('cyf-capacity', json.dumps(row), file=sys.stderr, flush=True)


def admit_with_retry():
    start = time.monotonic()
    for attempt in range(3):
        allowed, reason = admission()
        if allowed or attempt == 2 or not reason.startswith(('CPU busy', 'available memory', 'one-minute load', 'load or memory')):
            return allowed, reason
        delay = max(0, start + (attempt+1)*300 - time.monotonic())
        retry = datetime.datetime.now() + datetime.timedelta(seconds=delay+30)
        if not 3 <= retry.hour < 5:
            return False, reason
        print('cyf-host-cleanup: defer:', reason, file=sys.stderr, flush=True)
        time.sleep(delay)


def main():
    deadline = time.monotonic()+2550
    try:
        allowed, reason = admit_with_retry()
    except (OSError, ValueError, IndexError) as exc:
        allowed, reason = False, 'idle check failed: '+str(exc)
    print('cyf-host-cleanup: '+('START: ' if allowed else 'SKIP: ')+reason,
          file=sys.stderr, flush=True)
    if 3 <= datetime.datetime.now().hour < 5:
        try:
            capacity(allowed, reason)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print('capacity observation failed:', exc, file=sys.stderr)
    if not allowed:
        return 0
    os.environ['CYF_ARCHIVE_DEADLINE'] = str(deadline)
    os.environ['CYF_IDLE_ADMITTED'] = '1'
    os.execv('/bin/bash', ['/bin/bash', '/home/isp/bin/clear_disk.sh', 'clean'])

if __name__ == '__main__':
    sys.exit(main())
