import fcntl
import json
from pathlib import Path
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cold_archive_expiry as store


@unittest.skipUnless(os.geteuid() == 0, 'requires root-owned fixtures')
class Expiry(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.obj = Path(temp.name) / ('a' * 48 + '.gcm')
        self.obj.write_bytes(b'cipher')
        self.obj.chmod(0o600)
        self.receipt = self.obj.with_suffix('.expiry')
        self.receipt.write_text(json.dumps(dict(format='cold-v1', name=self.obj.name,
                                identity=store.identity(self.obj), sha256='c'*64)))
        self.receipt.chmod(0o600)
        self.later = time.time() + 86401

    def test_retention(self):
        self.assertEqual('recent', store.expire(self.receipt, time.time(), True))
        self.assertEqual('eligible', store.expire(self.receipt, self.later))
        self.assertTrue(self.obj.exists())
        self.assertEqual('removed', store.expire(self.receipt, self.later, True))
        self.assertFalse(self.obj.exists())
        self.assertTrue(self.obj.with_suffix('.expired').exists())

    def test_in_use(self):
        with self.obj.open('rb') as f:
            fcntl.flock(f, fcntl.LOCK_SH)
            with self.assertRaises(BlockingIOError):
                store.expire(self.receipt, self.later, True)
        self.assertTrue(self.obj.exists())

    def test_replaced(self):
        self.obj.write_bytes(b'change')
        with self.assertRaises(ValueError):
            store.expire(self.receipt, self.later, True)

    def test_link(self):
        self.obj.unlink()
        self.obj.symlink_to(self.receipt)
        with self.assertRaises(ValueError):
            store.expire(self.receipt, self.later, True)
        self.assertTrue(self.receipt.exists())
