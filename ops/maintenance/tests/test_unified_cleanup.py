#!/usr/bin/python3
"""Isolated orchestration checks: every destructive stage is replaced by a stub."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

class UnifiedCleanupTests(unittest.TestCase):
    def invoke(self, low=False, fail=False, drift=False):
        with tempfile.TemporaryDirectory(prefix='unified-cleanup-test-') as directory:
            calls = Path(directory) / 'calls'
            env = dict(os.environ, CYF_TEST_DIR=directory, CYF_TEST_LOW=str(int(low)), CYF_TEST_FAIL=str(int(fail)), CYF_TEST_DRIFT=str(int(drift)))
            shell = r'''
source /home/isp/bin/clear_disk.sh check
MODE=clean
LOCK_FILE="$CYF_TEST_DIR/lock"
install() { :; }
background_cleanup_priority() { :; }
snapshot_active_paths() { :; }
free_bytes() { echo 17179869184; }
needs_cleanup() { [[ "$CYF_TEST_LOW" == 1 ]]; }
recovery_reached() { return 1; }
record() { echo "$1" >> "$CYF_TEST_DIR/calls"; }
check_state_layout() { [[ "$CYF_TEST_DRIFT" == 0 ]]; }
run_flow() { record flow; [[ "$CYF_TEST_FAIL" == 0 ]]; }
run_runtime_backups() { record backups; }
run_rebuildables() { record "artifacts:$*"; }
run_deployed_transports() { record transports; }
run_release_history() { record history; }
run_skill_compact() { record "skills:$*"; }
run_tasks_ttl() { record tasks; }
clean_basic_caches() { record preserve-caches; }
run_releases() { record release-payloads; }
clean_temp() { record temp; }
clean_deliverables() { record deliverables; }
clean_rotated_logs() { record logs; }
main
'''
            result = subprocess.run(['/bin/bash', '-c', shell], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return result.returncode, calls.read_text().splitlines()

    def test_healthy_disk_still_runs_all_retention(self):
        rc, calls = self.invoke()
        self.assertEqual(rc, 0)
        self.assertEqual(calls, ['flow','backups','artifacts:clean --artifacts-only','transports','history','skills:prepare','tasks'])

    def test_pressure_stages_share_same_entry(self):
        rc, calls = self.invoke(low=True)
        self.assertEqual(rc, 3)
        self.assertEqual(calls[-6:], ['preserve-caches','release-payloads','temp','deliverables','logs','history'])

    def test_stage_failure_does_not_skip_task_or_backup_ttl(self):
        rc, calls = self.invoke(fail=True)
        self.assertEqual(rc, 4)
        self.assertIn('backups', calls)
        self.assertIn('tasks', calls)

    def test_layout_drift_is_reported_without_skipping_planning(self):
        rc, calls = self.invoke(drift=True)
        self.assertEqual(rc, 4)
        self.assertIn('skills:prepare', calls)

    def test_single_installed_schedule(self):
        entries=[]
        for path in [Path('/etc/crontab')] + list(Path('/etc/cron.d').iterdir()):
            if not path.is_file(): continue
            for line in path.read_text().splitlines():
                if line.strip() and not line.lstrip().startswith('#') and any(x in line for x in ('cyf-host-cleanup.service','cyf-tasks-ttl.service','cyf-backup-ttl.service','cleanup_pressure_probe.py')):
                    entries.append(line)
        self.assertEqual(entries, ['17 3 * * * root /usr/bin/sleep 23 && /usr/bin/systemctl start --no-block cyf-host-cleanup.service'])

    def test_legacy_services_retired_and_six_hour_grace_kept(self):
        for name in ('cyf-backup-ttl', 'cyf-tasks-ttl'):
            self.assertFalse(Path('/etc/systemd/system/'+name+'.service').exists())
        service=Path('/etc/systemd/system/cyf-host-cleanup.service').read_text()
        self.assertIn('Environment=COMPLETED_TASK_KEEP_HOURS=6',service)
        self.assertIn('ExecStart=/usr/bin/python3 -I -B /usr/local/libexec/cyf/idle_cleanup.py',service)

if __name__ == '__main__': unittest.main(verbosity=2)
