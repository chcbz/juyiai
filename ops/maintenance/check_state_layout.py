#!/usr/bin/python3
"""Shallow, read-only controller storage drift check. Never retires a target."""
from pathlib import Path
import grp
import os
import pwd
import stat
import subprocess
import sys

# -I removes the script's directory from sys.path on this host.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import host_layout_paths as layout

STATE = Path('/home/isp/state')
SHELL = STATE / 'cyf-local-build'
PINS = STATE.parent / 'release-inputs'
STATE_ROOTS = frozenset('''cyf-agent-runtime-v1 cyf-agent-runtime-v1-managed cyf-api
cyf-api-config-backups cyf-api-dumps cyf-api-flow cyf-flow-cleanup
cyf-flow-release-schedule cyf-host-cleanup cyf-juyiting-health cyf-local-build
cyf-orchestrator cyf-output-scanner cyf-skill-packages cyf-versioned-policy-switch
cyf-web-flow web-site-sessions xray'''.split())
# Persistent publishing receipts and socket service state, not task outputs.
VIDEO_ROOTS = {'cyf-video-receipts': ('isp', 0o700), 'cyf-video-result': ('root', 0o750)}
REQUIRED = frozenset(('artifacts', 'evidence', 'gradle-home', 'gradle-home-recovered-20261113',
                      'mysql-sockets', 'tasks', 'web-dependencies'))


def verify(state, shell, mappings, sealed):
    issues = []
    if not sealed:
        issues.append('compatibility shell is not immutable: ' + str(shell))
    if not stat.S_ISDIR(shell.lstat().st_mode):
        return issues + ['compatibility shell is not a physical directory']
    for parent in (state, shell):
        actual = set()
        for p in sorted(parent.iterdir()):
            actual.add(p.name)
            st = p.lstat()
            if parent == state and p.name in VIDEO_ROOTS:
                owner, mode = VIDEO_ROOTS[p.name]
                if (not stat.S_ISDIR(st.st_mode) or st.st_dev != state.stat().st_dev or
                        st.st_uid != pwd.getpwnam(owner).pw_uid or st.st_gid != grp.getgrnam('isp').gr_gid or
                        stat.S_IMODE(st.st_mode) != mode):
                    issues.append('unexpected video state directory or permissions: ' + str(p))
                continue
            if parent == state and p.name in STATE_ROOTS and stat.S_ISDIR(st.st_mode):
                continue
            if not stat.S_ISLNK(st.st_mode) or st.st_uid or st.st_nlink != 1 or p not in mappings:
                issues.append('unexpected or unregistered entry: ' + str(p))
                continue
            target, row = mappings[p]
            if os.readlink(str(p)) != str(target):
                issues.append('unexpected alias destination: ' + str(p))
            elif not os.path.lexists(str(target)):
                if (parent == shell and p.name in REQUIRED) or PINS in target.parents:
                    issues.append('required alias target is missing: ' + str(p))
                # Expired ordinary task aliases may be dangling intentionally.
            else:
                current = target.lstat()
                kind = stat.S_ISDIR(current.st_mode) if row['kind'] == 'directory' else stat.S_ISREG(current.st_mode)
                if (not kind or target.resolve() != target or
                        (current.st_dev, current.st_ino, current.st_uid, current.st_gid, stat.S_IMODE(current.st_mode)) !=
                        tuple(row[k] for k in ('device', 'inode', 'uid', 'gid', 'mode'))):
                    issues.append('alias target identity changed: ' + str(p))
        expected = REQUIRED if parent == shell else {'cyf-local-build'}
        for name in sorted(expected - actual):
            issues.append('required entry is missing: ' + str(parent / name))
    return issues


def immutable(directory):
    attributes = subprocess.check_output(['/usr/bin/lsattr', '-d', '--', str(directory)],
                                         universal_newlines=True).split()[0]
    return 'i' in attributes


def main():
    try:
        rows = {src: (dest, row) for src, dest, row in layout._layout_mappings()}
        if not rows:
            raise ValueError('host layout manifest is absent or empty')
        issues = verify(STATE, SHELL, rows, immutable(SHELL))
        pins = {target for target, _ in rows.values() if target.parent == PINS}
        if pins or os.path.lexists(str(PINS)):
            if not stat.S_ISDIR(PINS.lstat().st_mode) or not immutable(PINS):
                issues.append('release input directory is not a sealed physical root: ' + str(PINS))
            elif set(PINS.iterdir()) != pins:
                issues.append('release input directory differs from registered pins: ' + str(PINS))
    except (OSError, ValueError, KeyError, IndexError, subprocess.CalledProcessError) as exc:
        issues = [str(exc)]
    if issues:
        for issue in issues:
            print('STATE_LAYOUT_DRIFT: ' + issue, file=sys.stderr)
        return 1
    print('STATE_LAYOUT_OK: persistent roots and sealed compatibility links')
    return 0


if __name__ == '__main__':
    sys.exit(main())
