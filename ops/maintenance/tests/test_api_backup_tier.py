import contextlib
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import api_backup_tier as m


class Backup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        root = base/'flow-api'
        root.mkdir()
        self.p = root/('20261216T090542Z-'+'a'*64+'-123.jar')
        self.p.write_bytes(b'backup')
        self.p.chmod(0o600)
        self.active = root/('20261217T090542Z-'+'b'*64+'-111.jar')
        self.active.write_bytes(b'current')
        self.snap = (self.active,None,None,'prev','live',set(),None)
        self.audit = base/'audit'
        self.audit.mkdir()
        self.paths = m.safe.Paths()
        for p in [patch.object(m.cold,'VAULT',base),patch.multiple(m,ROOT=root,AUDIT=self.audit),patch.object(m.retention,'ROOT',base),
                  patch.object(m.retention,'checked_dir'),patch.object(m.tasks,'acquire_locks',contextlib.ExitStack),
                  patch.object(m,'current',return_value=self.snap),patch.object(m.safe.proc,'snapshot',return_value=type('U',(),dict(paths=[],inodes=set()))()),
                  patch.object(m.os,'statvfs',return_value=type('F',(),dict(f_bavail=10**10,f_frsize=1))()),
                  patch.object(m.cold,'upload_checked',return_value='a'*48),patch.object(m.cold,'load',return_value=dict(
                      path=str(self.p),state='verified',size=6,sha=hashlib.sha256(b'backup').hexdigest(),ctime=self.p.stat().st_ctime_ns,verified=100))]:
            p.start();self.addCleanup(p.stop)
        # Test backing fs can have coarse timestamps. Only fudge the active file's comparison.
        real = Path.stat
        def newer(p,*a,**kw):
            s = real(p,*a,**kw)
            if p == self.active and not kw and not a:return type('T',(),dict(st_ctime=s.st_ctime+5))()
            return s
        p = patch.object(Path,'stat',newer);p.start();self.addCleanup(p.stop)

    def go(self):m.offload(self.paths,self.p,self.snap)
    def test_verified(self):
        self.go();self.assertFalse(self.p.exists());self.assertTrue(self.active.read_bytes()==b'current')
        self.assertEqual(len(list(self.audit.glob('*.moved.json'))),1)
    def test_current(self):
        with self.assertRaises(ValueError):m.candidate(self.paths,self.active,self.snap)
    def test_failed_upload(self):
        with patch.object(m.cold,'upload_checked',side_effect=OSError()),self.assertRaises(OSError):self.go()
        self.assertTrue(self.p.exists())
    def test_wrong_receipt(self):
        m.cold.load.return_value['sha']='x'*64
        with self.assertRaises(ValueError):self.go()
        self.assertTrue(self.p.exists())
    def test_replaced(self):
        m.current.return_value=None
        with self.assertRaises(ValueError):self.go()
        self.assertTrue(self.p.exists())
    def test_occupied(self):
        with patch.object(m.safe,'used',side_effect=[False,True]),self.assertRaises(ValueError):self.go()
        self.assertTrue(self.p.exists())
    def test_pin(self):
        self.snap[5].add(hashlib.sha256(b'backup').hexdigest())
        with self.assertRaises(ValueError):self.go()
        m.cold.upload_checked.assert_not_called()
    def test_skip_protected_only_before_upload(self):
        self.snap[5].add(str(self.p))
        m.offload(self.paths,self.p,self.snap,skip_protected=True)
        m.cold.upload_checked.assert_not_called()
        self.snap[5].clear()
        with patch.object(m.cold,'upload_checked',side_effect=ValueError('corrupt')),self.assertRaises(ValueError):
            m.offload(self.paths,self.p,self.snap,skip_protected=True)
        self.assertTrue(self.p.exists())
    def test_intermediate_receipts_do_not_authorize_archive(self):
        for status in ('prepared','activating','active_pending','rolling_back'):
            doc = dict(schema_version=4,source_kind='LOCAL',status=status)
            with patch.object(m.safe,'artifact_document',return_value=(doc,None)):
                m.run(True)
        m.current.assert_not_called()
        m.cold.upload_checked.assert_not_called()

    def test_unknown_receipt_fails_closed(self):
        with patch.object(m.safe,'artifact_document',return_value=({'status':'unknown'},None)):
            m.current.side_effect=m.safe.Unsafe('invalid receipt')
            with self.assertRaises(m.safe.Unsafe):m.run(True)
        m.cold.upload_checked.assert_not_called()

    def test_busy(self):
        with patch.object(m.time,'sleep'),patch.object(m.tasks,'acquire_locks',side_effect=BlockingIOError()),self.assertRaises(BlockingIOError):self.go()
        m.cold.upload_checked.assert_called_once()
        self.assertTrue(self.p.exists())
    def test_busy_then_free(self):
        with patch.object(m.time,'sleep'),patch.object(m.tasks,'acquire_locks',side_effect=[BlockingIOError(),contextlib.ExitStack()]):
            self.go()
        m.cold.upload_checked.assert_called_once()
        self.assertFalse(self.p.exists())
    def test_shared(self):
        os.link(str(self.p),str(self.p.parent/'link'))
        with self.assertRaises(m.safe.Unsafe):self.go()
        self.assertTrue(self.p.exists())

if __name__=='__main__':unittest.main()
