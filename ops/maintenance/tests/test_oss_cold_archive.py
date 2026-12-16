import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock
from cryptography.exceptions import InvalidTag

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import oss_cold_archive as archive


class ColdTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root = Path(work.name)
        patches = patch.multiple(archive, VAULT=root, MOUNT=root, BLOCK=8, RATE=10**8, mounted=Mock())
        patches.start()
        self.addCleanup(patches.stop)
        self.raw = b'sample tar archive'
        self.meta = dict(id='b'*48, key=os.urandom(32).hex(), sha=hashlib.sha256(self.raw).hexdigest(),
                         format='oss-cold-v1', state='verified', size=len(self.raw), created=100, verified=500)
        self.files = []
        for i in archive.chunks(self.meta):
            p = root / archive.name(self.meta, i)
            aes = archive.AESGCM(bytes.fromhex(self.meta['key']))
            p.write_bytes(aes.encrypt(i.to_bytes(12, 'big'), self.raw[8*i:8*i+8], self.meta['sha'].encode()))
            self.files.append(p)
        archive.save(self.meta)

    def test_restore_exact(self):
        with tempfile.TemporaryFile() as f:
            archive.readback(self.meta, f)
            f.seek(0)
            self.assertEqual(f.read(), self.raw)

    def test_tampered_and_short_blocks(self):
        self.files[0].write_bytes(self.files[1].read_bytes())
        with self.assertRaises(InvalidTag):
            archive.readback(self.meta)
        self.files[0].write_bytes(b'bad')
        with self.assertRaises(ValueError):
            archive.readback(self.meta)

    def test_invalid_path(self):
        with self.assertRaises(ValueError):
            archive.load('../outside')

    @unittest.skipUnless(os.geteuid() == 0, 'requires private root-owned records')
    def test_expiry_is_bound_to_object_and_completion(self):
        with patch.object(archive, 'cli') as cli, patch.object(archive.time, 'time') as now:
            now.return_value = 86400+500
            archive.expire()
            cli.assert_not_called()
            now.return_value += 1
            archive.expire()
            self.assertEqual([c[0][-1] for c in cli.call_args_list], [archive.PREFIX+p.name for p in self.files])
            self.assertFalse(list(archive.VAULT.glob('*.json')))

    @unittest.skipUnless(os.geteuid() == 0, 'requires private root-owned records')
    def test_partial_expiry_preserves_receipt(self):
        with patch.object(archive, 'cli', side_effect=[None, OSError('offline')]):
            with self.assertRaises(OSError):
                archive.expire()
        self.assertEqual(archive.load(self.meta['id']), self.meta)
