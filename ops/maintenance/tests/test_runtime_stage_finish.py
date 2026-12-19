import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import runtime_stage_finish as m


class Stage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.stage = root/'cyf-example'/'rt'/'stage-final'
        self.dest = self.stage/'portable'
        self.file = self.dest/'runtime'/'a'
        rows = []
        for name in ('runtime','codex-bridge'):
            p = self.dest/name
            p.mkdir(mode=0o700,parents=True)
            rows.append(dict(path=name,type='directory',mode='0o700',uid=0,gid=p.stat().st_gid))
        self.file.write_bytes(b'example')
        self.file.chmod(0o600)
        rows.append(dict(path='runtime/a',type='file',mode='0o600',uid=0,gid=self.file.stat().st_gid,
                         sha256=hashlib.sha256(b'example').hexdigest()))
        raw = json.dumps(rows).encode()
        (self.stage/'candidate.manifest.json').write_bytes(raw)
        source = dict(sourceCommit='a'*40,sourceTree='b'*40)
        (self.stage/'result.json').write_text(json.dumps(dict(source,status='STAGED_NOT_INSTALLED',
            candidate=str(self.stage/'candidate'),candidateManifestSha256=hashlib.sha256(raw).hexdigest())))
        (self.stage/'installation-result.json').write_text(json.dumps(dict(source,status='INSTALLED_CHANNEL_VERIFIED',
            sourceKind='LOCAL',backup='old')))
        self.pins = set()
        for p in [patch.multiple(m.tasks,ROOT=root,acquire_locks=contextlib.ExitStack),
                  patch.multiple(m,STATE=root,controls=lambda:([10**20]*9,None,self.pins)),
                  patch.object(m.safe.proc,'snapshot',return_value=None),patch.object(m.safe,'used',return_value=False)]:
            p.start();self.addCleanup(p.stop)

    def test_private_replica(self):
        self.assertEqual(list(m.discover()),[self.stage])
        self.assertTrue(m.retire(self.stage,False))
        self.assertTrue(self.file.exists())
        self.assertTrue(m.retire(self.stage,True))
        self.assertFalse(self.dest.exists())
        self.assertTrue((self.stage/'result.json').exists())
    def reject(self):
        with self.assertRaises(m.safe.Unsafe):m.retire(self.stage,True)
        self.assertTrue(self.file.exists())
    def test_live(self):
        self.pins.add('a'*40);self.reject()
    def test_shared(self):
        os.link(str(self.file),str(self.stage/'link'));self.reject()
    def test_unknown(self):
        (self.dest/'extra').touch();self.reject()
    def test_symlink(self):
        (self.dest/'link').symlink_to(self.file);self.reject()
    def test_candidate(self):
        (self.stage/'candidate').mkdir();self.reject()
    def test_replaced(self):
        self.file.write_bytes(b'new');self.reject()
    def test_busy(self):
        with patch.object(m.safe,'used',return_value=True):self.reject()
    def test_keep(self):
        (self.stage/'.keep').touch();self.reject()
    def test_receipt(self):
        (self.stage/'candidate.manifest.json').write_text('[]');self.reject()

if __name__ == '__main__':unittest.main()
