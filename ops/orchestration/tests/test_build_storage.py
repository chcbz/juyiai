"""Storage policy regressions; no Gradle/npm/build/deploy or mount changes."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from build_storage import require_disk, build_environment, build_write_path


class BuildStorageTest(unittest.TestCase):
    def test_disk_new_directory(self):
        with tempfile.TemporaryDirectory(dir=SCRIPTS) as folder:
            require_disk(Path(folder) / 'not-created' / 'build')
            self.assertFalse((Path(folder) / 'not-created').exists())

    def test_actual_shm_rejected(self):
        with self.assertRaisesRegex(ValueError, 'tmpfs'):
            require_disk('/dev/shm/cyf-policy-test-do-not-create/build')

    def test_symlink_to_shm_rejected(self):
        with tempfile.TemporaryDirectory(dir=SCRIPTS) as folder:
            link = Path(folder) / 'alias'
            link.symlink_to('/dev/shm', target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'tmpfs'):
                require_disk(link / 'new-build')

    def test_filesystem_not_path_name_controls_policy(self):
        for kind in ('tmpfs', 'ramfs'):
            with patch('build_storage.subprocess.check_output', return_value=kind+'\n'):
                with self.assertRaisesRegex(ValueError, kind):
                    require_disk(SCRIPTS / 'new-build')

    def test_stat_failure_does_not_start_build(self):
        with patch('build_storage.subprocess.check_output', side_effect=OSError('stat failed')):
            with self.assertRaises(OSError):
                require_disk(SCRIPTS)

    def test_environment_uses_batch_disk_and_preserves_other_options(self):
        inherited = dict(TMPDIR='/dev/shm', JAVA_TOOL_OPTIONS='-Xmx128m -Djava.io.tmpdir=/dev/shm', OTHER='kept')
        with tempfile.TemporaryDirectory() as folder:
            env = build_environment(folder, inherited)
            for key in ('TMPDIR', 'TMP', 'TEMP'):
                self.assertEqual(str(Path(folder)/'tmp'), env[key])
            self.assertTrue((Path(folder)/'tmp').is_dir())
            self.assertIn('-Xmx128m', env['JAVA_TOOL_OPTIONS'])
            self.assertNotIn('/dev/shm', env['JAVA_TOOL_OPTIONS'])
            self.assertEqual('kept', env['OTHER'])
            self.assertEqual('/dev/shm', inherited['TMPDIR'])

    def test_all_python_entrypoints_reject_shm_before_build(self):
        bad = '/dev/shm/cyf-policy-{}-not-created'.format(os.getpid())
        commands = [
            ['local_build.py', '--source', str(SCRIPTS), '--output', bad,
             '--cache-home', '/var/cache/cyf-gradle-local', '--jdk', '/usr', '--version', 'test',
             '--batch-id', 'storage-test', '--task-id', 'storage-test'],
            ['local_web_build.py', '--source', str(SCRIPTS), '--output', bad,
             '--batch-id', 'storage-test', '--expected-commit', 'a'*40],
        ]
        if os.geteuid() == 0:
            commands.append(['local_release.py', '--api-source', str(SCRIPTS),
                '--web-source', str(SCRIPTS), '--output', bad,
                '--evidence-dir', bad+'-evidence', '--cache-home', '/var/cache/cyf-gradle-local',
                '--jdk', '/usr', '--task-id', 'storage-test', '--batch-id', 'storage-test',
                '--api-version', 'test', '--expected-api-commit', 'a'*40,
                '--expected-web-commit', 'b'*40, '--install'])
        for command in commands:
            with self.subTest(entry=command[0]):
                result = subprocess.run([sys.executable, str(SCRIPTS/command[0])] + command[1:],
                                        capture_output=True, text=True)
                self.assertNotEqual(0, result.returncode)
                self.assertIn('local build storage must not use tmpfs', result.stderr)
                self.assertFalse(Path(bad).exists())
                self.assertFalse(Path(bad+'-evidence').exists())


    def test_managed_root_roles_and_worker_compatibility(self):
        with patch('build_storage.controller_layout', return_value=True):
            for path, role in [('/home/isp/state/cyf-local-build/unregistered/api', 'task'),
                               ('/home/isp/tasks/cyf-local-build/cache', 'cache'),
                               ('/home/isp/cache/build', 'task'),
                               ('/home/isp/release-inputs/old-batch', 'task')]:
                with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'writes must be below'):
                    build_write_path(path, role)
            for path, role in [('/home/isp/tasks/cyf-local-build/new-build', 'task'),
                               ('/home/isp/cache/cyf-local-build/new-cache', 'cache'),
                               ('/var/cache/cyf-gradle-local', 'cache')]:
                self.assertEqual(Path(path), build_write_path(path, role))
        legacy = '/home/isp/state/cyf-local-build/remote/api'
        with patch('build_storage._layout_mappings', return_value=[]), \
             patch('build_storage.controller_layout', return_value=False):
            self.assertEqual(Path(legacy), build_write_path(legacy, 'task'))

    def test_verified_alias_and_managed_bind(self):
        dest = Path('/home/isp/tasks/cyf-local-build/new-build')
        with patch('build_storage.controller_layout', return_value=True), \
             patch('build_storage.canonical_host_path', return_value=dest), \
             patch('build_storage._mount_paths', return_value=[]):
            self.assertEqual(dest, build_write_path('/home/isp/state/cyf-local-build/tasks/new-build', 'task'))
        for mount, path in [((Path('/home/isp/state/cyf-api-flow'), Path('/var/lib/alias')), '/var/lib/alias/build'),
                            ((Path('/elsewhere'), Path('/home/isp/tasks/mounted')), '/home/isp/tasks/mounted/build'),
                            ((Path('/'), Path('/mnt/root')), '/mnt/root/home/isp/state/build')]:
            with patch('build_storage.controller_layout', return_value=True), \
                 patch('build_storage._mount_paths', return_value=[mount]), \
                 self.assertRaisesRegex(ValueError, 'bind alias|storage mount'):
                build_write_path(path, 'task')

    def test_unregistered_symlink_rejected_even_when_it_leads_to_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            link = Path(tmp) / 'alias'
            link.symlink_to('/home/isp/state')
            with patch('build_storage.controller_layout', return_value=True), \
                 self.assertRaisesRegex(ValueError, 'physical and absolute'):
                build_write_path(link / 'new-build', 'task')


if __name__ == '__main__':
    unittest.main()
