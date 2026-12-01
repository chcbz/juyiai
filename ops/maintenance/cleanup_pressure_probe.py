#!/usr/bin/python3
"""Cheap hourly free-space probe; only start guarded cleanup under pressure."""
import os
import subprocess
import sys

MIN_FREE_BYTES = 5 * 1024 ** 3

def main():
    space = os.statvfs('/')
    if space.f_bavail * space.f_frsize >= MIN_FREE_BYTES:
        return 0
    # systemd coalesces starts if the oneshot is already running. Never stop,
    # restart, preempt a deployment lock, or run a second standalone cleaner.
    return subprocess.call(['/usr/bin/systemctl', 'start', '--no-block',
                            'cyf-host-cleanup.service'])

if __name__ == '__main__':
    sys.exit(main())
