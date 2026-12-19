"""Worker transport regressions; isolated Git/files only, no SSH or production."""
import importlib.util
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from remote_build import RemoteBuild, safe_extract


class RemoteBuildTest(unittest.TestCase):
    def make(self, folder):
        auth = folder / 'auth.json'
        auth.write_text(json.dumps({'JYT_BUILD_SERVER': '203.32.84.239',
                                   'JYT_BUILD_LOGIN': 'root', 'JYT_BUILD_PASSWORD': 'fixture-secret'}))
        known = folder / 'known_hosts'
        known.write_text('fixture-host-key\n')
        return RemoteBuild('203.32.84.239', Path('/home/isp/wsps/cyf-build/test-candidate'),
                           Path('/controller'), folder / 'evidence', known, auth)

    def test_strict_host_pin_no_secret_in_argv_environment_or_askpass(self):
        with tempfile.TemporaryDirectory() as d:
            worker = self.make(Path(d))
            self.assertIn('StrictHostKeyChecking=yes', worker.ssh)
            self.assertNotIn('fixture-secret', repr(worker.command(['echo', 'x; rm -rf /'])))
            self.assertNotIn('fixture-secret', repr(worker.environment()))
            self.assertNotIn('fixture-secret', worker.askpass.read_text())
            self.assertEqual(0o700, worker.askpass.stat().st_mode & 0o777)
            self.assertEqual(['echo', 'x; rm -rf /'], shlex.split(worker.command(['echo', 'x; rm -rf /'])[-1]))
            worker.close()
            self.assertFalse(worker.askpass.exists())

    def test_wrong_host_and_source_path_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            worker = self.make(Path(d)); worker.close()
            for host, root in [('other-host', '/home/isp/wsps/cyf-build/new'),
                               ('203.32.84.239', '/home/isp/hosts/cyf'),
                               ('203.32.84.239', '/home/isp/wsps/cyf-build/../escape')]:
                with self.assertRaises(ValueError):
                    RemoteBuild(host, Path(root), Path('/controller'), Path(d) / host.replace('.', '-') / 'evidence',
                                Path(d) / 'known_hosts', Path(d) / 'auth.json')

    def test_deadline_belongs_to_remote_build_not_ssh_or_installer(self):
        with tempfile.TemporaryDirectory() as d:
            worker = self.make(Path(d))
            command = worker.build_command(['/python', '-u', '/controller/ops/orchestration/local_build.py',
                '--source', '/source/api', '--output', '/home/isp/state/batch/api'], 'own-api-build', 487.9,
                Path('/source/api'), Path('/source/web'))
            remote = shlex.split(command[-1])
            self.assertEqual('systemd-run', remote[0])
            self.assertIn('--property=RuntimeMaxSec=487', remote)
            self.assertIn('--property=KillMode=control-group', remote)
            script = remote[-1]
            self.assertIn('/usr/bin/python3', script)
            self.assertIn(str(worker.root / 'controller/ops/orchestration/local_build.py'), script)
            self.assertIn(str(worker.root / 'api'), script)
            self.assertIn('/home/isp/state/batch/api', script)
            self.assertIn('source /home/isp/conf/cyf-build/maven.env;', script)
            web_command = worker.build_command(['/python', '-u', '/controller/ops/orchestration/local_web_build.py',
                '--source', '/source/web'], 'own-web-build', 600, Path('/source/api'), Path('/source/web'))
            web_script = shlex.split(web_command[-1])[-1]
            self.assertIn('source /home/isp/conf/cyf-build/web.env;', web_script)
            self.assertNotIn('maven.env', web_script)
            self.assertNotIn('fixture-secret', script)
            self.assertNotIn('flow-ci', script)
            self.assertNotIn('deploy', script)
            worker.close()

    def test_runtime_uses_fixed_source_and_no_production_credentials(self):
        with tempfile.TemporaryDirectory() as d:
            worker = self.make(Path(d))
            command = worker.build_command(['/python', '/controller/ops/orchestration/runtime_build.py',
                '--source', '/source/runtime'], 'own-runtime-build', 600,
                Path('/source/api'), Path('/source/web'), Path('/source/runtime'))
            remote = shlex.split(command[-1])
            self.assertIn('--property=RuntimeMaxSec=600', remote)
            self.assertIn(str(worker.root / 'runtime'), remote[-1])
            self.assertNotIn('source /home/isp/conf/', remote[-1])
            self.assertIsNone(worker.transfer_basis('runtime'))
            worker.close()

    def test_native_fixtures_are_task_namespace_only_and_runtime_only(self):
        with tempfile.TemporaryDirectory() as d:
            worker = self.make(Path(d))
            command = worker.build_command(['/python', '/controller/ops/orchestration/runtime_build.py'],
                'own-runtime', 600, Path('/api'), Path('/web'), native_fixtures=[('/usr/bin/gnucat', '/usr/lib/cargo/bin/coreutils/cat')])
            self.assertIn('--property=BindReadOnlyPaths=/usr/bin/gnucat:/usr/lib/cargo/bin/coreutils/cat', shlex.split(command[-1]))
            with self.assertRaises(ValueError):
                worker.build_command(['/python', '/controller/ops/orchestration/local_web_build.py'],
                    'own-web', 600, Path('/api'), Path('/web'), native_fixtures=[('/gnu', '/cat')])
            with self.assertRaises(ValueError):
                worker.build_command(['/python', '/controller/ops/orchestration/runtime_build.py'],
                    'own-runtime', 600, Path('/api'), Path('/web'), native_fixtures=[('/gnu;evil', '/cat')])
            worker.close()

    def test_archive_filter_rejects_path_and_link_escape(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name, link in [('../escape', None), ('link', '/etc/passwd')]:
                a = root / 'bad.tar'
                with tarfile.open(a, 'w') as tf:
                    info = tarfile.TarInfo(name)
                    if link:
                        info.type = tarfile.SYMTYPE; info.linkname = link; tf.addfile(info)
                    else:
                        info.size = 1; tf.addfile(info, io.BytesIO(b'x'))
                with self.assertRaises(tarfile.FilterError):
                    safe_extract(a, root / 'out')
            self.assertFalse((root / 'escape').exists())

    def source_snapshot_fixture(self, pinned=False):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); source = root / 'source'; source.mkdir()
            def git(*argv):
                return subprocess.check_output(['git', '-C', str(source), *argv], text=True).strip()
            git('init', '-q'); git('config', 'user.name', 'fixture'); git('config', 'user.email', 'fixture@example.invalid')
            (source / 'docs/implementation').mkdir(parents=True)
            ledger = source / 'docs/implementation/TASKS.yaml'; ledger.write_text('old-ledger')
            (source / 'tracked').write_text('committed')
            git('add', '.'); git('commit', '-qm', 'fixture')
            expected = git('rev-parse', 'HEAD')
            if pinned:
                (source / 'tracked').write_text('other-owner-later-commit')
                git('add', 'tracked');git('commit', '-qm', 'other owner')
            local_head = git('rev-parse', 'HEAD')
            (source / 'tracked').write_text('dirty')
            (source / 'secret.env').write_text('must-not-transfer')
            ledger.write_text('real-current-owner-ledger')
            worker = self.make(root)
            worker.root = root / 'remote'; worker.root.mkdir()
            def local_call(argv, **kw):
                argv = list(map(str, argv))
                if argv[0] == 'python3':
                    argv[0] = sys.executable
                return subprocess.run(argv, check=True, **kw)
            worker.call = local_call
            worker.prepare({'controller': source}, ledger, revisions={'controller':expected} if pinned else None)
            self.assertEqual(expected, worker.receipt['sources']['controller']['commit'])
            checkout = worker.root / 'controller'
            self.assertEqual('committed', (checkout / 'tracked').read_text())
            self.assertFalse((checkout / 'secret.env').exists())
            self.assertEqual('real-current-owner-ledger', (checkout / 'docs/implementation/TASKS.yaml').read_text())
            self.assertEqual('dirty', (source / 'tracked').read_text())
            self.assertEqual(local_head, git('rev-parse','HEAD'))
            worker.close()

    def test_source_snapshot_is_exact_commit_and_excludes_dirty_files(self):
        self.source_snapshot_fixture()

    def test_fixed_revision_does_not_follow_or_reset_another_owners_head(self):
        self.source_snapshot_fixture(pinned=True)

    def collect_fixture(self, root, corrupt=False):
        worker = self.make(root)
        remote = root / 'worker-output'; remote.mkdir()
        (remote / 'package').mkdir(); (remote / 'build').mkdir()
        payload = b'unchanged-JAR-library' * 65536
        (remote / 'package/api.tar').write_bytes(payload + b'fresh-tests')
        (remote / 'build/old.jar').write_bytes(b'must-not-transfer')
        (remote / 'build/TEST-critical.xml').write_text('<testsuite tests="1"/>')
        (remote / 'result.json').write_text('{"status":"BUILT"}')
        basis = root / 'basis.jar'; basis.write_bytes(payload)
        remote_tar = root / 'worker-transport.tar'
        def local_call(argv, **kw):
            command = list(map(str, argv)); command[0] = sys.executable
            if 'tarfile' in command[2]:
                command[-3:-1] = [str(remote), str(remote_tar)]
            else:
                command[-1] = str(remote_tar)
            return subprocess.run(command, check=True, **kw)
        worker.call = local_call
        worker.transfer_basis = lambda component: basis
        run = subprocess.run
        def download(source, archive, timeout, reference):
            self.assertGreater(timeout, 0)
            self.assertFalse(archive.exists())
            def local_rsync(argv, **kw):
                self.assertEqual(argv[0], 'rsync')
                argv = [arg for arg in argv if not arg.startswith('--rsh=')]
                argv[-2] = str(remote_tar)
                return run(argv, **kw)
            with patch('remote_build.subprocess.run', side_effect=local_rsync):
                stats = RemoteBuild.download(worker, source, archive, timeout, reference)
            if corrupt:
                with archive.open('ab') as stream:
                    stream.write(b'corruption')
            return stats
        worker.download = download
        return worker

    def test_delta_collection_reconstructs_exact_bytes_and_only_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); worker = self.collect_fixture(root)
            output = root / 'received'; worker.collect('api', output, timeout=20)
            self.assertEqual(b'unchanged-JAR-library' * 65536 + b'fresh-tests',
                             (output / 'package/api.tar').read_bytes())
            self.assertTrue((output / 'build/TEST-critical.xml').exists())
            self.assertFalse((output / 'build/old.jar').exists())
            transfer = worker.receipt['transfers'][-1]
            self.assertEqual('rsync-block-delta', transfer['algorithm'])
            log = (worker.evidence / 'api-output-rsync.log').read_text()
            self.assertRegex(log, r'Matched data: [1-9]')
            self.assertEqual((root / 'basis.jar').read_bytes(), b'unchanged-JAR-library' * 65536)
            self.assertEqual((worker.evidence / 'api-output.tar').stat().st_nlink, 1)
            self.assertFalse((root / 'worker-transport.tar').exists())
            worker.close()

    def test_runtime_collection_excludes_duplicate_source_and_payload(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); worker = self.collect_fixture(root)
            worker.transfer_basis = lambda _: None
            (root / 'worker-output/build/source').mkdir()
            (root / 'worker-output/build/source/package.json').write_text('{}')
            (root / 'worker-output/t').mkdir()
            (root / 'worker-output/t/temporary-fixture.json').write_text('{}')
            worker.collect('runtime', root / 'received', timeout=20)
            self.assertTrue((root / 'received/result.json').exists())
            self.assertFalse((root / 'received/build').exists())
            self.assertFalse((root / 'received/t').exists())
            worker.close()

    def test_delta_collection_rejects_corruption_before_extraction(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); worker = self.collect_fixture(root, corrupt=True)
            with self.assertRaisesRegex(ValueError, 'digest/size'):
                worker.collect('api', root / 'received', timeout=20)
            self.assertFalse((root / 'received').exists())
            self.assertTrue((root / 'worker-transport.tar').exists())
            self.assertFalse((worker.evidence / 'api-output.tar').exists())
            self.assertFalse(any(p.is_dir() for p in worker.evidence.iterdir()))
            worker.close()

    def test_failed_transfer_cleans_only_private_partial(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); worker = self.collect_fixture(root)
            def fail(source, target, timeout, basis):
                target.write_bytes(b'partial')
                raise subprocess.TimeoutExpired('rsync', timeout)
            worker.download = fail
            with self.assertRaises(subprocess.TimeoutExpired):
                worker.collect('api', root / 'received', timeout=20)
            self.assertEqual(list(worker.evidence.iterdir()), [worker.askpass])
            self.assertFalse((root / 'received').exists())
            worker.close()

    def test_collision_does_not_replace_concurrent_archive(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); worker = self.collect_fixture(root)
            archive = worker.evidence / 'api-output.tar'
            transfer = worker.download
            def race(*args):
                stats = transfer(*args)
                archive.write_bytes(b'other')
                return stats
            worker.download = race
            with self.assertRaises(FileExistsError):
                worker.collect('api', root / 'received', timeout=20)
            self.assertEqual(archive.read_bytes(), b'other')
            self.assertFalse((root / 'received').exists())
            worker.close()

    def test_compare_dest_identical_file_remote_shell_mode(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); worker = self.make(root)
            basis = root / 'same.jar'; basis.write_bytes(os.urandom(65536))
            target = worker.evidence / basis.name
            # Real rsync sender/receiver protocol, but run both locally instead of ssh.
            shell = root / 'local-shell'
            shell.write_text('#!/bin/sh\nshift\nexec "$@"\n'); shell.chmod(0o700)
            worker.ssh = [str(shell), 'local']
            before = basis.stat()
            stats = worker.download(basis, target, 20, basis)
            self.assertRegex(stats, r'Matched data: [1-9]')
            self.assertEqual(target.read_bytes(), basis.read_bytes())
            self.assertNotEqual(target.stat().st_ino, before.st_ino)
            self.assertEqual(basis.stat().st_ctime_ns, before.st_ctime_ns)
            worker.close()

    def test_transfer_has_only_remaining_build_budget(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); worker = self.make(root)
            with self.assertRaisesRegex(TimeoutError, 'budget'):
                worker.collect('api', root / 'received', timeout=0)
            self.assertFalse((root / 'received').exists())
            worker.close()

    def test_collection_refuses_existing_output(self):
        with tempfile.TemporaryDirectory() as d:
            worker = self.make(Path(d)); existing = Path(d) / 'existing'; existing.mkdir()
            with self.assertRaisesRegex(ValueError, 'overwrite'):
                worker.collect('api', existing)
            worker.close()


if __name__ == '__main__':
    unittest.main()
