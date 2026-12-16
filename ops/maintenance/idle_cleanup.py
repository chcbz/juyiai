#!/usr/bin/python3
"""Night-only admission for custom cleanup; fail closed, never scan task payloads."""
import datetime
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


def admission(now=None):
    now = now or datetime.datetime.now()
    # Host timezone is Asia/Shanghai; no daytime scheduled/manual service cleanup.
    if not (3 <= now.hour < 5):
        return False, 'outside 03:00-05:00 maintenance window'
    if available_memory() < MIN_AVAILABLE:
        return False, 'available memory below 1 GiB'
    cpus = os.cpu_count()
    if not cpus or os.getloadavg()[0] > cpus * MAX_LOAD_PER_CPU:
        return False, 'one-minute load above 0.70 per CPU'
    before = cpu_snapshot()
    time.sleep(2)
    after = cpu_snapshot()
    total, idle, wait = [b-a for a,b in zip(before, after)]
    if total <= 0 or idle < 0 or wait < 0 or idle + wait > total:
        return False, 'invalid CPU sample'
    busy = (total-idle-wait) / float(total)
    iowait = wait / float(total)
    if busy > MAX_CPU_BUSY or iowait > MAX_IOWAIT:
        return False, 'CPU busy %.1f%% / IO wait %.1f%%' % (busy*100,iowait*100)
    return True, 'idle admission passed'


def main():
    try:
        allowed, reason = admission()
    except (OSError, ValueError, IndexError) as exc:
        allowed, reason = False, 'idle check failed: '+str(exc)
    print('cyf-host-cleanup: '+('START: ' if allowed else 'SKIP: ')+reason,
          file=sys.stderr, flush=True)
    if not allowed:
        return 0
    os.environ['CYF_IDLE_ADMITTED'] = '1'
    os.execv('/bin/bash', ['/bin/bash', '/home/isp/bin/clear_disk.sh', 'clean'])

if __name__ == '__main__':
    sys.exit(main())
