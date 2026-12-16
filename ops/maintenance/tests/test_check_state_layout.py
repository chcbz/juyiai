from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_state_layout as checker


class StateLayoutCheckTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.state = self.root / 'state'
        self.shell = self.state / 'cyf-local-build'
        self.shell.mkdir(parents=True)
        self.target = self.root / 'tasks'
        self.target.mkdir()
        self.alias = self.shell / 'tasks'
        self.alias.symlink_to(self.target)
        st = self.target.stat()
        self.rows = {self.alias: (self.target, dict(kind='directory', device=st.st_dev,
                     inode=st.st_ino, uid=st.st_uid, gid=st.st_gid, mode=stat.S_IMODE(st.st_mode)))}
        # Test on unprivileged CI too: fixture alias is authorized for fixture UID.
        if self.alias.lstat().st_uid != 0:
            self.skipTest('fixture requires root-owned compatibility aliases')

    def verify(self, sealed=True):
        with patch.object(checker, 'REQUIRED', frozenset(('tasks',))):
            return checker.verify(self.state, self.shell, self.rows, sealed)

    def test_sealed_and_registered(self):
        self.assertEqual([], self.verify())

    def test_detects_physical_build_and_unsealed_shell(self):
        (self.shell / 'batch').mkdir()
        self.assertEqual(2, len(self.verify(sealed=False)))

    def test_required_link_must_still_resolve(self):
        self.target.rmdir()
        self.assertIn('required alias target is missing', self.verify()[0])

    def test_detects_target_mode_change(self):
        self.target.chmod(0o700 if self.target.stat().st_mode & 0o077 else 0o755)
        self.assertIn('alias target identity changed', self.verify()[0])

    def test_expired_task_alias_may_dangle(self):
        self.alias.unlink()
        alias = self.shell / 'old-batch'
        alias.symlink_to(self.target)
        row = self.rows[self.alias][1]
        self.target.rmdir()
        with patch.object(checker, 'REQUIRED', frozenset()):
            self.assertEqual([], checker.verify(self.state, self.shell, {alias: (self.target,row)}, True))

    def test_optional_video_roots_and_permissions(self):
        from types import SimpleNamespace
        with patch.object(checker.pwd, 'getpwnam') as user, patch.object(checker.grp, 'getgrnam') as group:
            user.side_effect = lambda name: SimpleNamespace(pw_uid={'isp': 1234, 'root': 0}[name])
            group.return_value.gr_gid = 2345
            for name, uid, mode in [('cyf-video-receipts', 1234, 0o700), ('cyf-video-result', 0, 0o750)]:
                path = self.state / name
                path.mkdir()
                checker.os.chown(str(path), uid, 2345)
                path.chmod(mode)
                self.assertEqual([], self.verify())
                path.chmod(0o777)
                self.assertEqual(1, len(self.verify()))
                path.chmod(mode)
                checker.os.chown(str(path), 3456, 2345)
                self.assertEqual(1, len(self.verify()))
                checker.os.chown(str(path), uid, 2345)
            (self.state / 'cyf-video-receipts').rmdir()
            self.assertEqual([], self.verify())

    def test_video_root_is_not_an_alias_or_wildcard(self):
        alias = self.state / 'cyf-video-result'
        alias.symlink_to(self.target)
        self.rows[alias] = self.rows[self.alias]
        (self.state / 'cyf-video-result-old').mkdir()
        self.assertEqual(2, len(self.verify()))
