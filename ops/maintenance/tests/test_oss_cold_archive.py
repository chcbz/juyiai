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

    def test_verified_retry_rechecks_remote_bytes(self):
        source=archive.VAULT/'archive'
        source.write_bytes(self.raw)
        self.meta.update(path=str(source),ctime=source.stat().st_ctime_ns,verified=archive.time.time())
        archive.save(self.meta)
        with patch.object(archive,'upload_checked') as upload:
            self.assertEqual(archive.verified_or_upload(source,self.meta['sha']),self.meta['id'])
            self.files[0].write_bytes(b'bad')
            with self.assertRaises(ValueError):archive.verified_or_upload(source,self.meta['sha'])
            upload.assert_not_called()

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
        self.assertEqual(archive.load(self.meta['id']), dict(self.meta, state='expiring', next_chunk=1))
        with patch.object(archive, 'cli') as cli:
            archive.expire()
            self.assertEqual([c[0][-1] for c in cli.call_args_list], [archive.PREFIX+p.name for p in self.files[1:]])
        self.assertFalse(list(archive.VAULT.glob('*.json')))

    def test_invalid_expiry_cursor(self):
        archive.save(dict(self.meta, state='expiring', next_chunk=-1))
        with patch.object(archive, 'cli') as cli, self.assertRaises(ValueError):
            archive.expire()
        cli.assert_not_called()

    def test_background_config(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(archive.subprocess, 'run') as run:
            archive.cli('stat','object')
            self.assertEqual(run.call_args[1]['env']['HOME'], '/root')

    def test_internal_transfer(self):
        source = archive.VAULT/'example.jar'
        source.write_bytes(self.raw)
        source.chmod(0o600)
        def upload(_,local,remote,*args):
            (archive.MOUNT/remote.split('/')[-1]).write_bytes(Path(local).read_bytes())
        with patch.object(archive, 'cli',side_effect=upload),patch.object(archive.tempfile,'TemporaryDirectory',return_value=tempfile.TemporaryDirectory()):
            ident = archive.upload_checked(source,self.meta['sha'])
            self.assertEqual(archive.load(ident)['state'],'verified')
            archive.readback(archive.load(ident))
        with self.assertRaises(ValueError):archive.upload(source,self.meta['sha'])
