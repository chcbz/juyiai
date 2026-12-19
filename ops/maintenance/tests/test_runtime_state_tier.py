import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import runtime_state_tier as m


class Tier(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir='/home/isp/tasks')
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        batch = base/'runtime'/'batch'
        batch.mkdir(parents=True)
        self.archive = batch/'state.tar.gz'
        self.archive.write_bytes(b'backup')
        self.archive.chmod(0o600)
        sha = hashlib.sha256(b'backup').hexdigest()
        self.doc = dict(sourceKind='LOCAL', status='installed-channel-verified', sourceCommit='a'*40,
                        backup=str(batch), stateBackupSha256=sha, stateBackupBytes=6,
                        stateArchiveCreated=True, backupMode='full', rollbackPolicy='forward-only')
        (batch/'state-scope.json').write_text(json.dumps(dict(releaseBinding=dict(commit='a'*40),
            archiveSha256=sha, archiveBytes=6)))
        self.receipt = base/'current.json'
        self.receipt.write_text(json.dumps(self.doc))
        self.meta = dict(state='verified', verified=100, sha=sha, size=6,
                         path=str(self.archive), ctime=self.archive.stat().st_ctime_ns)
        for mock in [patch.multiple(m, ROOT=batch.parent, CURRENT=self.receipt, AUDIT=base/'audit'),
                     patch.object(m.retention, 'ROOT', base), patch.object(m.cold,'VAULT',base),
                     patch.object(m.tasks,'acquire_locks',contextlib.ExitStack),
                     patch.object(m.safe.proc,'snapshot',return_value=m.safe.proc.Usage()),
                     patch.object(m.cold,'verified_or_upload',return_value='c'*48),
                     patch.object(m.cold,'load',return_value=self.meta)]:
            mock.start(); self.addCleanup(mock.stop)

    def test_success(self):
        m.archive()
        self.assertFalse(self.archive.exists())
        self.assertTrue(self.receipt.exists())
        self.assertEqual(len(list(m.AUDIT.glob('*.moved.json'))), 1)
        m.archive()
        m.cold.verified_or_upload.assert_called_once()

    def test_protected(self):
        for changes in [dict(status='pending'), dict(rollbackPolicy='automatic'), dict(backupMode='code-only')]:
            self.receipt.write_text(json.dumps(dict(self.doc, **changes)))
            m.archive()
        m.cold.verified_or_upload.assert_not_called()
        self.assertTrue(self.archive.exists())

    def test_bad_digest(self):
        self.meta['sha']='b'*64
        with self.assertRaises(ValueError): m.archive()
        self.assertTrue(self.archive.exists())

    def test_drift(self):
        def change(*args):
            self.receipt.write_text(json.dumps(dict(self.doc,status='pending')))
            return 'c'*48
        m.cold.verified_or_upload.side_effect=change
        with self.assertRaises(ValueError): m.archive()
        self.assertTrue(self.archive.exists())

    def test_busy(self):
        with patch.object(m.tasks,'acquire_locks',side_effect=BlockingIOError()), self.assertRaises(BlockingIOError):
            m.archive()
        self.assertTrue(self.archive.exists())

    def test_pinned(self):
        (self.archive.parent/'.keep').touch()
        with self.assertRaises(m.safe.Unsafe): m.archive()
        self.assertTrue(self.archive.exists())
