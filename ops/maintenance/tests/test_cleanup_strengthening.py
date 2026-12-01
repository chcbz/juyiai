#!/usr/bin/python3
import hashlib,json,os,unittest,importlib.util
from pathlib import Path
from unittest import mock
import test_rebuildable_cache_cleanup as fixtures
m=fixtures.m
class RuntimeLayoutTests(unittest.TestCase):
 pin=fixtures.ArtifactTests.pin
 setUp=fixtures.ArtifactTests.setUp
 tearDown=fixtures.ArtifactTests.tearDown
 def setup_scope(self,binding=None):
  self.pin= self.p.runtime_backup_base/'20261106-fixture'
  (self.pin/'current.json').unlink()
  (self.pin/'release-records').mkdir()
  self.record=self.pin/'release-records/current.json'
  self.record.write_text(json.dumps({'unit':'cyf-agent-runtime-v1@unified.service','runtimeVersion':'1.3.99','status':'verified-active','sourceCommit':'e'*40}))
  self.scope=self.pin/'state-scope.json'
  self.data={'policy':'runtime-essential-state-v2','roots':['/fixture-state'],'excluded':[],'includedRegularBytes':1,'releaseBinding':binding or {'commit':'d'*40},'archiveSha256':'a'*64,'archiveBytes':1,'includedCount':1,'selectionSha256':'b'*64}
  self.save()
 def save(self):self.scope.write_text(json.dumps(self.data))
 def test_new_layout_preserves_current_and_previous_source_tokens(self):
  self.setup_scope();tokens,sig=m.artifact_record(self.p,'runtime');self.assertTrue({'f'*40,'e'*40}<=tokens)
  self.assertIn('runtime-essential-state-v2',sig);self.assertFalse((self.pin/'current.json').exists())
 def test_metadata_changes_change_revalidation_signature(self):
  self.setup_scope();sig=m.artifact_record(self.p,'runtime')[1];self.data['includedCount']=2;self.save()
  self.assertNotEqual(sig,m.artifact_record(self.p,'runtime')[1])
 def test_record_digest_binding_verified(self):
  self.setup_scope();self.data['releaseBinding']={'currentRecordSha256':hashlib.sha256(self.record.read_bytes()).hexdigest()};self.save();m.artifact_record(self.p,'runtime')
  self.record.write_text(self.record.read_text()+' ');self.assertRaises(m.Unsafe,m.artifact_record,self.p,'runtime')
 def test_partial_legacy_never_falls_back(self):
  self.setup_scope();(self.pin/'current.json').symlink_to('missing');self.assertRaises((m.Unsafe,OSError),m.artifact_record,self.p,'runtime')
 def test_missing_scope_is_protected(self):
  self.setup_scope();self.scope.unlink();self.assertRaises(OSError,m.artifact_record,self.p,'runtime')
 def test_unknown_policy_is_protected(self):
  self.setup_scope();self.data['policy']='unknown';self.save();self.assertRaises(m.Unsafe,m.artifact_record,self.p,'runtime')
 def test_unconfirmed_previous_release_is_protected(self):
  self.setup_scope();d=json.loads(self.record.read_text());d['status']='installing';self.record.write_text(json.dumps(d));self.assertRaises(m.Unsafe,m.artifact_record,self.p,'runtime')
 def test_unsafe_scope_permissions_protected(self):
  self.setup_scope();self.scope.chmod(0o666);self.assertRaises(m.Unsafe,m.artifact_record,self.p,'runtime')
 def test_malformed_scope_sizes_and_binding_protected(self):
  self.setup_scope();self.data['archiveBytes']=True;self.save();self.assertRaises(m.Unsafe,m.artifact_record,self.p,'runtime')
  self.data['archiveBytes']=1;self.data['releaseBinding']={'unknown':'x'};self.save();self.assertRaises(m.Unsafe,m.artifact_record,self.p,'runtime')
 def test_no_backup_payload_access_or_retirement(self):
  self.setup_scope();state=self.pin/'state.tar.gz';state.write_bytes(b'recovery');old=self.pin/'old-program';old.mkdir();live=old/'program';live.write_bytes(b'program')
  with mock.patch.object(m,'digest',side_effect=AssertionError('archive must not be hashed for pin-only metadata')):m.artifact_record(self.p,'runtime')
  self.assertEqual(state.read_bytes(),b'recovery');self.assertEqual(live.read_bytes(),b'program');self.assertFalse((self.pin/'PAYLOAD_RETIRED.json').exists())
class BudgetTests(unittest.TestCase):
 pin=fixtures.ArtifactTests.pin
 setUp=fixtures.ArtifactTests.setUp
 tearDown=fixtures.ArtifactTests.tearDown
 def run_rows(self,**kw):
  self.rows=[{'path':'/fixture/'+str(i),'allocated':i*4096,'component':'api','artifact':True} for i in range(1,5)]
  self.removed=[]
  with mock.patch.object(m,'collect_artifacts',return_value=(self.rows,[])),mock.patch.object(m,'collect_discovered',return_value=([],[])),mock.patch.object(m,'unlink_row',side_effect=lambda p,r,u:self.removed.append(r['path'])):
   return m.run(self.p,'clean',**kw)
 def test_large_files_first_and_file_budget(self):
  r=self.run_rows(max_files=2);self.assertEqual(self.removed,['/fixture/4','/fixture/3']);self.assertEqual(r['deferred_files'],2);self.assertEqual(r['eligible_files'],4)
 def test_time_budget_yields_and_counts_remaining(self):
  with mock.patch.object(m.time,'monotonic',side_effect=[0,0,181]):r=self.run_rows(max_seconds=180)
  self.assertEqual(r['removed_files'],1);self.assertEqual(r['deferred_files'],3)
 def test_invalid_budgets_fail_before_cleanup(self):
  self.assertRaises(m.Unsafe,m.run,self.p,'clean',max_files=0);self.assertRaises(m.Unsafe,m.run,self.p,'clean',max_seconds=0)
 def test_fresh_process_snapshot_still_required_per_file(self):
  with mock.patch.object(m.proc,'snapshot',wraps=m.proc.snapshot) as scan:r=self.run_rows(max_files=2)
  self.assertEqual(scan.call_count,3);self.assertEqual(r['removed_files'],2)
class PressureTests(unittest.TestCase):
 def setUp(self):
  spec=importlib.util.spec_from_file_location('probe',str(Path(__file__).resolve().parents[1]/'cleanup_pressure_probe.py'));self.m=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.m)
 def invoke(self,available):
  space=mock.Mock(f_bavail=available,f_frsize=1)
  with mock.patch.object(self.m.os,'statvfs',return_value=space),mock.patch.object(self.m.subprocess,'call',return_value=0) as start:
   result=self.m.main();return result,start
 def test_healthy_no_scan_or_start(self):r,start=self.invoke(6*1024**3);self.assertEqual(r,0);start.assert_not_called()
 def test_boundary_is_noop(self):r,start=self.invoke(5*1024**3);start.assert_not_called()
 def test_low_space_starts_existing_guarded_service(self):
  r,start=self.invoke(1024**3);start.assert_called_once_with(['/usr/bin/systemctl','start','--no-block','cyf-host-cleanup.service'])
 def test_failed_start_is_not_hidden(self):
  with mock.patch.object(self.m.os,'statvfs',return_value=mock.Mock(f_bavail=0,f_frsize=1)),mock.patch.object(self.m.subprocess,'call',return_value=1):self.assertEqual(self.m.main(),1)
if __name__=='__main__':unittest.main(verbosity=2)
