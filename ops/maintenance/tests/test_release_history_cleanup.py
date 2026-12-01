import hashlib,importlib.util,json,os,tempfile,unittest
from pathlib import Path
from unittest import mock
spec=importlib.util.spec_from_file_location('history',str(Path(__file__).resolve().parents[1]/'release_history_cleanup.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='release-history-test-');self.root=Path(self.tmp.name)
  self.p=m.Paths();self.p.api=self.root/'api';self.p.web=self.root/'web';self.p.api.mkdir();self.p.web.mkdir();self.p.audit_dir=self.root/'audit';self.p.controls=[self.p.api/'record.json',self.p.api/'approval.json',self.p.web/'record.json']
  for c in self.p.controls:c.write_text('{}');c.chmod(0o600)
  self.p.history_locks=[]
  for i,mode in enumerate([0o644,0o644,0o600,0o660,0o600,0o600,0o644,0o644]):
   lock=self.root/('lock%d'%i);lock.write_text('');lock.chmod(mode);self.p.history_locks.append((lock,mode))
  self.rec=self.p.api/'versioned-release-123.json';self.value={'schema_version':1,'run_id':'123','status':'verified','installer_exit_code':0,'artifact_sha256':hashlib.sha256(b'old package').hexdigest()};self.save()
 def tearDown(self):self.tmp.cleanup()
 def save(self):self.rec.write_text(json.dumps(self.value));self.rec.chmod(0o600)
 def clean(self):return m.run(self.p,'clean')
 def test_finished_deleted(self):
  r=self.clean();self.assertEqual(r['removed_records'],1);self.assertFalse(self.rec.exists());self.assertTrue(all(p.exists() for p in self.p.controls))
 def test_failed_is_ended(self):self.value.update(status='failed',installer_exit_code=1);self.save();self.assertEqual(self.clean()['removed_files'],1)
 def test_prepared_preserved(self):self.value.update(status='prepared');self.save();self.assertEqual(self.clean()['removed_files'],0)
 def test_unknown_preserved(self):self.value.update(status='unknown');self.save();self.assertEqual(self.clean()['removed_files'],0)
 def test_inconsistent_preserved(self):self.value.update(installer_exit_code=1);self.save();self.assertEqual(self.clean()['removed_files'],0)
 def test_mismatched_run(self):self.value.update(run_id='124');self.save();self.assertEqual(self.clean()['removed_files'],0)
 def test_missing_code(self):del self.value['installer_exit_code'];self.save();self.assertEqual(self.clean()['removed_files'],0)
 def test_symlink_preserved(self):
  target=self.root/'target';self.rec.rename(target);self.rec.symlink_to(target);self.assertEqual(self.clean()['removed_files'],0);self.assertTrue(target.exists())
 def test_hardlink_preserved(self):os.link(str(self.rec),str(self.root/'second'));self.assertEqual(self.clean()['removed_files'],0)
 def test_keep_preserved(self):(self.p.api/'.keep').touch();self.assertEqual(self.clean()['removed_files'],0)
 def test_mount_preserved(self):
  with mock.patch.object(m.base,'mounted',return_value=True):self.assertEqual(self.clean()['removed_files'],0)
 def test_live_reference_preserved(self):self.p.controls[0].write_text(json.dumps({'receipt':str(self.rec)}));self.assertEqual(self.clean()['removed_files'],0)
 def test_open_file_preserved(self):
  with self.rec.open('r'):self.assertEqual(self.clean()['removed_files'],0)
 def test_package_binding(self):
  p=self.p.api/'incoming';p.mkdir();(p/'package.tgz').write_bytes(b'old package');r=self.clean();self.assertEqual(r['removed_packages'],1);self.assertEqual(r['removed_records'],1)
 def test_unbound_package_preserves_proof(self):
  p=self.p.api/'incoming';p.mkdir();(p/'package.tgz').write_bytes(b'unidentified');self.assertEqual(self.clean()['removed_files'],0)
 def test_current_package_preserved(self):
  p=self.p.api/'incoming';p.mkdir();q=p/'package.tgz';q.write_bytes(b'old package');self.p.controls[0].write_text(json.dumps({'package':str(q)}));self.assertEqual(self.clean()['removed_files'],0)
 def test_audit_failure_preserves(self):
  with mock.patch.object(m,'audit',side_effect=OSError('fixture')):self.assertRaises(OSError,self.clean)
  self.assertTrue(self.rec.exists())
 def test_partial_proc_preserves(self):
  with mock.patch.object(m.base.proc,'snapshot',side_effect=PermissionError('fixture')):self.assertRaises(PermissionError,self.clean)
  self.assertTrue(self.rec.exists())
 def test_plan_no_delete(self):self.assertEqual(m.run(self.p,'plan')['eligible_files'],1);self.assertTrue(self.rec.exists());self.assertFalse(self.p.audit_dir.exists())
 def test_local_binding(self):
  self.rec.unlink();binding='a'*64;self.rec=self.p.api/('versioned-release-local-'+binding+'.json');self.value.update(schema_version=2,binding_sha256=binding);self.save();self.assertEqual(self.clean()['removed_files'],1)
 def test_lock_busy(self):
  import fcntl
  fd=os.open(str(self.p.history_locks[0][0]),os.O_RDWR);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  try:self.assertRaises(BlockingIOError,self.clean);self.assertTrue(self.rec.exists())
  finally:os.close(fd)
 def test_inherited_lock(self):
  import fcntl
  fd=os.open(str(self.p.history_locks[0][0]),os.O_RDWR);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  try:self.assertEqual(m.run(self.p,'clean',fd)['removed_files'],1)
  finally:os.close(fd)
 def test_completed_reconciliation(self):
  self.rec.unlink();self.rec=self.p.api/'versioned-release-447-reconciliation.json';self.rec.write_text(json.dumps({'originalVersionedReleaseStatus':'failed','originalFailurePreserved':True,'schemaPostHook':'reconciled_existing_equivalent'}));self.assertEqual(self.clean()['removed_files'],1)
 def test_web_completed_download(self):
  self.rec.unlink();proof=self.p.web/'backups'/('b'*64);proof.mkdir(parents=True);(proof/'record-before.json').write_text(json.dumps({'status':'online_verified','phase':'online_verified','artifact_sha256':hashlib.sha256(b'web').hexdigest()}));download=self.p.web/'downloads/469';download.mkdir(parents=True);(download/'package.tgz').write_bytes(b'web');r=self.clean();self.assertEqual(r['removed_packages'],1);self.assertTrue((proof/'record-before.json').exists())
 def test_web_unknown_download_preserved(self):
  self.rec.unlink();download=self.p.web/'downloads/463';download.mkdir(parents=True);q=download/'package.tgz';q.write_bytes(b'web');self.assertEqual(self.clean()['removed_files'],0);self.assertTrue(q.exists())
if __name__=='__main__':unittest.main()
