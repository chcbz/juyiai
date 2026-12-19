import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mysql_closed_archive as m
import idle_cleanup as idle


class Closed(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)
        self.names = ['mysql-bin.000100', 'mysql-bin.000101']
        self.p = self.d/self.names[0]
        self.p.write_bytes(b'abc')
        self.p.chmod(0o640)
        (self.d/'mysql-bin.index').write_text(''.join('./'+x+'\n' for x in self.names))
        self.queries = []
        self.replication = False
        def sql(s):
            self.queries.append(s)
            if s.startswith('SELECT @@'):
                return [[m.UUID,str(self.d/'mysql-bin'),'CRC32','OFF','86400']]
            if s == 'SHOW BINARY LOGS':return [[n,'3','No'] for n in self.names]
            if s == 'SHOW MASTER STATUS':return [[self.names[-1]]]
            if s == 'SHOW SLAVE HOSTS' and self.replication:return [['replica']]
            if 'PURGE' in s:
                self.names.pop(0)
                (self.d/'mysql-bin.index').write_text(''.join('./'+x+'\n' for x in self.names))
            return []
        for p in [patch.multiple(m, DATA=self.d, sql=sql),patch.object(m.pwd,'getpwnam',return_value=Mock(pw_uid=os.getuid())),
                  patch.multiple(m.cold, VAULT=self.d, private=Mock(), mounted=Mock(), MOUNT=self.d, BLOCK=2, RATE=10**7)]:
            p.start();self.addCleanup(p.stop)

    def run_fake(self, action):
        fs = Mock(f_blocks=60,f_bfree=15,f_bavail=14,f_frsize=m.G)
        with patch.object(m,'window'),patch.object(m.os,'statvfs',return_value=fs),patch.dict(os.environ, CYF_ARCHIVE_DEADLINE='1e30'),patch.object(m,'archive',side_effect=action):
            m.run()

    def test_verified_only(self):
        self.run_fake(lambda item,check: self.assertEqual(item[0],self.p))
        self.assertEqual([q for q in self.queries if 'PURGE' in q],["SET SESSION lock_wait_timeout=5; PURGE BINARY LOGS TO 'mysql-bin.000101'"])
    def test_no_active(self):
        self.names.pop();(self.d/'mysql-bin.index').write_text('./'+self.names[0]+'\n')
        self.run_fake(lambda item,check:self.fail('active log selected'))
    def test_replica_appears(self):
        with self.assertRaises(ValueError):self.run_fake(lambda _,check:setattr(self,'replication',True))
        self.assertFalse(any('PURGE' in s for s in self.queries))
    def test_changed_file(self):
        with self.assertRaises(ValueError):self.run_fake(lambda _,check:self.p.write_bytes(b'changed'))
        self.assertFalse(any('PURGE' in s for s in self.queries))
    def test_malformed_index(self):
        (self.d/'mysql-bin.index').write_text('')
        with self.assertRaises(ValueError):m.candidate()
    def test_failure_preserves_source(self):
        with self.assertRaises(OSError):self.run_fake(OSError('OSS offline'))
        self.assertFalse(any('PURGE' in s for s in self.queries))
    def test_no_admission(self):
        with patch.dict(os.environ, CYF_IDLE_ADMITTED='0'),self.assertRaises(ValueError):m.run()
    def test_stream(self):
        parser=Mock();parser.wait.return_value=0
        def upload(_,src,dest,*a): (self.d/dest.split('/')[-1]).write_bytes(Path(src).read_bytes())
        with patch.object(m,'window'), patch.object(m.cold,'cli',side_effect=upload),patch.object(m.tempfile,'TemporaryDirectory',return_value=tempfile.TemporaryDirectory(dir=str(self.d))),patch.object(m.subprocess,'Popen') as popen:
            popen.return_value.__enter__.return_value=parser
            m.archive(m.candidate())
            self.assertEqual(b''.join(c[0][0] for c in parser.stdin.write.call_args_list),b'abc')
            self.assertEqual(m.cold.load(next(self.d.glob('*.json')).stem)['state'],'verified')
    def test_rotation(self):
        with patch.object(m, 'archive') as upload:
            m.rotated()
            m.rotated()
            self.assertEqual(upload.call_count, 1)
            self.assertEqual(self.names, ['mysql-bin.000101'])

    def test_rotation_offline(self):
        with patch.object(m.cold, 'mounted', side_effect=OSError()), self.assertRaises(OSError):
            m.rotated()
        self.assertFalse(any('PURGE' in s for s in self.queries))

    def test_rotation_budget(self):
        with patch.object(m.os, 'statvfs', return_value=Mock(f_bavail=4, f_frsize=m.G)), self.assertRaises(ValueError):
            m.rotated()
        self.assertFalse(self.queries)

    def test_sample(self):
        with patch.object(idle,'Path',side_effect=lambda x:self.d):
            (self.d/'jia').mkdir();(self.d/'jia/core_log.ibd').touch()
            idle.capacity(False,'busy',self.d)
            self.assertEqual(len(list(self.d.glob('capacity-*.json'))),1)

if __name__=='__main__':unittest.main()
