import importlib.util
import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest import mock
helper = Path(__file__).resolve().parents[1] / 'backup_ttl_cleanup.py'
if not helper.exists():
 helper = Path('/usr/local/libexec/cyf/backup_ttl_cleanup.py')
spec = importlib.util.spec_from_file_location('ttl', str(helper))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def setUp(self):
  self.t = tempfile.TemporaryDirectory(prefix='cyf-backup-ttl-test-', dir='/home/isp')
  self.root = Path(self.t.name); self.oldroot=m.ROOT; m.ROOT=self.root
  self.p=m.safe.Paths(); self.u=m.safe.proc.Usage()
 def tearDown(self):
  m.ROOT=self.oldroot; self.t.cleanup()
 def row(self,p):return {'path':str(p),'signature':m.safe.signature(p.lstat())}
 def test_boundary(self):
  self.assertTrue(m.eligible(100,86500));self.assertFalse(m.eligible(101,86500));self.assertFalse(m.eligible(-1,86500))
 def test_inventory(self):
  p=self.root/'batch';p.mkdir();(p/'file').write_text('data')
  rows, stamp=m.inventory(self.p,p);self.assertEqual(len(rows),1);self.assertGreater(stamp,time.time()-10)
 def test_symlink_no_follow(self):
  outside=self.root/'live';outside.write_text('live');p=self.root/'link';p.symlink_to(outside)
  m.unlink_one(self.p,self.row(p),self.u);self.assertEqual(outside.read_text(),'live');self.assertFalse(p.is_symlink())
 def test_shared_symlink(self):
  a=self.root/'live';a.symlink_to('missing');b=self.root/'backup';os.link(str(a),str(b),follow_symlinks=False)
  self.assertEqual(a.lstat().st_ino,b.lstat().st_ino)
  self.assertEqual(m.unlink_one(self.p,self.row(b),self.u),0);self.assertEqual(os.readlink(str(a)),'missing')
 def test_shared_regular(self):
  a=self.root/'live';a.write_text('live');b=self.root/'backup';os.link(str(a),str(b))
  mode=a.stat().st_mode;self.assertEqual(m.unlink_one(self.p,self.row(b),self.u),0)
  self.assertEqual(a.read_text(),'live');self.assertEqual(mode,a.stat().st_mode)
 def test_active_inode(self):
  a=self.root/'backup';a.write_text('data');s=a.stat();self.u.inodes.add((s.st_dev,s.st_ino))
  with self.assertRaises(m.safe.Unsafe):m.unlink_one(self.p,self.row(a),self.u)
  self.assertTrue(a.exists())
 def test_active_path(self):
  a=self.root/'backup';a.write_text('data');self.u.paths.add(str(a))
  with self.assertRaises(m.safe.Unsafe):m.unlink_one(self.p,self.row(a),self.u)
 def test_changed(self):
  a=self.root/'backup';a.write_text('data');r=self.row(a);a.write_text('changed')
  with self.assertRaises(m.safe.Unsafe):m.unlink_one(self.p,r,self.u)
 def test_keep(self):
  (self.root/'.keep').touch();a=self.root/'backup';a.write_text('data')
  with self.assertRaises(m.safe.Unsafe):m.inventory(self.p,a)
 def test_special(self):
  a=self.root/'fifo';os.mkfifo(str(a))
  with self.assertRaises(m.safe.Unsafe):m.inventory(self.p,a)
 def test_scope(self):
  for name in ['host-cleanup','unknown','cyf-agent-runtime-v1','flow-api']:(self.root/name).mkdir()
  (self.root/'host-cleanup'/'audit').write_text('preserve')
  (self.root/'cyf-agent-runtime-v1'/'batch').mkdir()
  (self.root/'flow-api'/'record.json').write_text('evidence')
  self.assertEqual(set(m.units(self.root)),{self.root/'cyf-agent-runtime-v1'/'batch',self.root/'unknown'})
 def test_parent_symlink(self):
  outside=self.root/'real';outside.mkdir();(outside/'file').write_text('live');p=self.root/'alias';p.symlink_to(outside)
  with self.assertRaises(m.safe.Unsafe):m.unlink_one(self.p,dict(self.row(outside/'file'),path=str(p/'file')),self.u)
class RunTests(Tests):
 def fixture(self):
  root=self.root/'backups';root.mkdir();m.ROOT=root
  lock=self.root/'lock';lock.write_text('');lock.chmod(0o644)
  batch=root/'cyf-agent-runtime-v1'/'batch';batch.mkdir(parents=True)
  archive=batch/'state.tar.gz';archive.write_bytes(b'backup state')
  live=self.root/'live-program';live.write_bytes(b'LIVE')
  program=batch/'old-program';program.mkdir();os.link(str(live),str(program/'shared'))
  return root,lock,batch,archive,live
 def invoke(self,lock,now,mode='clean'):
  with mock.patch.object(m.safe.proc,'snapshot',return_value=self.u),mock.patch.object(m.time,'time',return_value=now):
   return m.run(mode,paths=self.p,locks=[lock])
 def test_full_expiry(self):
  root,lock,batch,archive,live=self.fixture()
  result=self.invoke(lock,time.time()+172800)
  self.assertEqual(result['removed_files'],2);self.assertFalse(archive.exists())
  self.assertEqual(live.read_bytes(),b'LIVE');self.assertEqual(result['skipped'],[])
  self.assertTrue((batch/'BACKUP_EXPIRED.json').exists())
  records=[json.loads(line) for line in (root/'host-cleanup/backup-24h/audit.jsonl').read_text().splitlines()]
  changed=[r for r in records if 'link_change' in r]
  self.assertEqual(len(changed),1)
  self.assertEqual(changed[0]['policy'],m.POLICY)
  observed=changed[0]['link_change']
  self.assertEqual(tuple(observed['after']),m.safe.signature(live.stat()))
  self.assertEqual(observed['before'][5]-observed['after'][5],1)
 def test_busy_aliases_skip_before_marking_or_rescanning(self):
  root,lock,batch,archive,live=self.fixture()
  self.u.inodes.update((f.stat().st_dev,f.stat().st_ino) for f in [live,archive])
  with mock.patch.object(m.safe.proc,'snapshot',return_value=self.u) as snapshot:
   with mock.patch.object(m.time,'time',return_value=time.time()+172800):
    result=m.run('clean',paths=self.p,locks=[lock])
  self.assertEqual(snapshot.call_count,1);self.assertEqual(result['removed_files'],0)
  self.assertFalse((batch/'BACKUP_EXPIRED.json').exists());self.assertTrue(archive.exists())
 def test_budget_checkpoint(self):
  root,lock,batch,archive,live=self.fixture()
  result=m.run('clean',paths=self.p,locks=[lock],budget=0)
  self.assertTrue(result['budget_exhausted']);self.assertTrue(archive.exists())
 def test_mount_change_aborts(self):
  with self.p.mountinfo.open() as stream:
   guard=m.MountGuard(self.p,stream)
   guard.events=mock.Mock();guard.events.poll.return_value=[(1,8)]
   with self.assertRaises(RuntimeError):guard.check(self.root)
 def test_unflushed_directories_closed_before_snapshot(self):
  root,lock,batch,archive,live=self.fixture()
  for i in range(80):os.link(str(live),str(batch/'old-program'/str(i)))
  with mock.patch.object(m.time,'monotonic',side_effect=range(0,1000,2)):
   result=self.invoke(lock,time.time()+172800)
  self.assertEqual(result['removed_files'],82);self.assertEqual(live.read_bytes(),b'LIVE')
 def test_expired_empty_subtrees_without_following_links(self):
  root,lock,batch,archive,live=self.fixture()
  d=batch/'old-program'/'a'/'b';d.mkdir(parents=True)
  (d/'link').symlink_to(live)
  result=self.invoke(lock,time.time()+172800)
  self.assertEqual(result['removed_directories'],2);self.assertFalse(d.exists())
  self.assertTrue((batch/'BACKUP_EXPIRED.json').is_file());self.assertEqual(live.read_bytes(),b'LIVE')
 def test_empty_after_old_expiry(self):
  root,lock,batch,archive,live=self.fixture()
  self.invoke(lock,time.time()+172800)
  d=batch/'old-program'/'a';d.mkdir()
  self.assertEqual(self.invoke(lock,time.time())['removed_directories'],0)
  result=self.invoke(lock,time.time()+172800)
  self.assertEqual(result['removed_directories'],1);self.assertFalse(d.exists())
 def test_nonempty_dir_cannot_be_pruned(self):
  root,lock,batch,archive,live=self.fixture()
  d=batch/'old-program'/'a';d.mkdir();r=self.row(d);(d/'extra').write_text('extra')
  with self.assertRaises(OSError):m.unlink_one(self.p,r,self.u,empty_dir=True)
  self.assertTrue((d/'extra').exists())
 def test_busy_program_does_not_pin_empty_siblings(self):
  root,lock,batch,archive,live=self.fixture()
  self.u.inodes.add((live.stat().st_dev,live.stat().st_ino))
  self.invoke(lock,time.time()+172800)
  d=batch/'old-program'/'a';d.mkdir()
  result=self.invoke(lock,time.time()+172800)
  self.assertEqual(result['removed_directories'],1);self.assertFalse(d.exists())
  self.assertTrue((d.parent/'shared').exists());self.assertEqual(live.read_bytes(),b'LIVE')
 def test_late_keep_blocks_guarded_unlink(self):
  root,lock,batch,archive,live=self.fixture()
  with self.p.mountinfo.open() as stream:
   self.p._backup_guard=m.MountGuard(self.p,stream)
   (batch/'.keep').touch()
   with self.assertRaises(m.safe.Unsafe):m.unlink_one(self.p,self.row(archive),self.u)
  self.assertTrue(archive.exists())
 def test_recent_batch(self):
  root,lock,batch,archive,live=self.fixture()
  result=self.invoke(lock,time.time())
  self.assertTrue(archive.exists());self.assertEqual(result['removed_files'],0)
 def test_plan_no_mutation(self):
  root,lock,batch,archive,live=self.fixture()
  result=self.invoke(lock,time.time()+172800,'plan')
  self.assertEqual(len(result['expired']),1);self.assertTrue(archive.exists())
  self.assertFalse((batch/'BACKUP_EXPIRED.json').exists())
 def test_audit_excluded(self):
  root,lock,batch,archive,live=self.fixture()
  audit=root/'host-cleanup';audit.mkdir();evidence=audit/'keep';evidence.write_text('evidence')
  self.invoke(lock,time.time()+172800)
  self.assertEqual(evidence.read_text(),'evidence')
 def test_current_and_latest_not_pinned(self):
  root,lock,batch,archive,live=self.fixture()
  latest=batch.parent/'latest';latest.mkdir();(latest/'state.tar.gz').write_bytes(b'newer')
  result=self.invoke(lock,time.time()+172800)
  self.assertEqual(result['removed_files'],3);self.assertEqual(len(result['expired']),2)
if __name__=='__main__':unittest.main()
