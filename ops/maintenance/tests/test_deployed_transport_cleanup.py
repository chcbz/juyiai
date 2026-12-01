#!/usr/bin/python3
"""Unified return-transport retention: isolated fixtures, no build/deploy/network."""
import gzip,hashlib,importlib.util,io,json,os,tarfile,tempfile,unittest
from pathlib import Path
from unittest import mock
spec=importlib.util.spec_from_file_location('transport_cleanup',str(Path(__file__).resolve().parents[1]/'deployed_transport_cleanup.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def sha(b):return hashlib.sha256(b).hexdigest()
def tar(entries,mode='w'):
 out=io.BytesIO()
 with tarfile.open(fileobj=out,mode=mode) as t:
  for name,data in entries:
   x=tarfile.TarInfo(name);x.size=len(data);t.addfile(x,io.BytesIO(data))
 return out.getvalue()

class TransportTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.p=m.Paths()
  self.p.transport_roots=[self.root];self.p.transport_audit=self.root/'audit';self.p.lock=self.root/'host.lock';self.p.lock.write_text('');self.p.lock.chmod(0o644)
  self.p.artifact_locks={'api':[(self.root/'api.lock',0o600)],'web':[(self.root/'web.lock',0o600)]};self.p.build_locks=[(self.root/'build.lock',0o644)]
  for p,mode in self.p.artifact_locks['api']+self.p.artifact_locks['web']+self.p.build_locks:p.write_text('');p.chmod(mode)
  self.task=self.root/'cyf-fixture';self.ssh=self.task/'release/ssh';self.ssh.mkdir(parents=True)
  self.source={'commit':'a'*40,'tree':'b'*40};self.identity=dict(self.source,buildId='fixture',version='1');self.app=b'program JAR'
  self.package=self.root/'cyf-package/api/package/api.tar';self.package.parent.mkdir(parents=True)
  self.inner=tar([('application.jar',self.app),('receipt.json',b'{"test":"unique proof"}')]);self.package.write_bytes(self.inner)
  self.pack={'path':str(self.package),'sha256':sha(self.inner),'size':len(self.inner)}
  self.result={'status':'BUILT','source':dict(self.source),'package':{'identity':dict(self.identity),'package':dict(self.pack),'applicationJarSha256':sha(self.app)}}
  self.archive=self.ssh/'api-output.tar';self.receipt=self.ssh/'transport.json';self.release=self.ssh.parent/'install.json';self.component='api';self.extra={}
  self.make_archive()
 def tearDown(self):self.tmp.cleanup()
 def make_archive(self):
  self.entries={'result.json':json.dumps(self.result).encode(),'build/test.xml':b'<test>unique evidence</test>'}
  if self.result['status']=='BUILT':self.entries['package/'+('api.tar' if self.component=='api' else 'web.tgz')]=self.inner
  self.entries.update(self.extra);self.archive.write_bytes(tar(list(self.entries.items())))
  self.transfer={'direction':'download','component':self.component,'sha256':sha(self.archive.read_bytes()),'size':self.archive.stat().st_size}
  self.receipt.write_text(json.dumps({'format':'cyf-local-remote-build-transport-v1','sources':{self.component:self.source},'transfers':[self.transfer]}))
 def update_receipt(self):
  v=json.loads(self.receipt.read_text());v['transfers']=[dict(self.transfer,sha256=sha(self.archive.read_bytes()),size=self.archive.stat().st_size)];self.receipt.write_text(json.dumps(v))
 def reject(self):
  with self.assertRaises((m.Unsafe,OSError,ValueError,KeyError,TypeError,tarfile.TarError)):m.retire(self.p,self.archive,'clean')
  self.assertTrue(os.path.lexists(str(self.archive)))
 def clean(self):
  r=m.retire(self.p,self.archive,'clean');self.assertFalse(self.archive.exists());self.assertTrue(r['removed']);self.assertFalse(r['deployment_required']);return r
 def proof(self,r,key):return gzip.decompress((Path(r['evidence_directory'])/(sha(key.encode())+'.evidence.gz')).read_bytes())
 def web(self):
  self.archive.unlink();self.component='web';self.archive=self.ssh/'web-output.tar'
  self.web_files={'index.html':b'<html>program</html>'};manifest={'source':dict(self.source),'files':{k:{'sha256':sha(v),'size':len(v)} for k,v in self.web_files.items()}}
  self.web_manifest=json.dumps(manifest).encode();self.inner=tar(list(self.web_files.items())+[('cyf-local-build.json',self.web_manifest)],'w:gz')
  self.result={'status':'BUILT','source':dict(self.source),'artifact':{'path':str(self.package.with_name('web.tgz')),'sha256':sha(self.inner)}};self.make_archive()
 def test_plan_readonly(self):
  r=m.retire(self.p,self.archive);self.assertFalse(r['removed']);self.assertTrue(self.archive.exists());self.assertFalse(self.p.transport_audit.exists())
 def test_clean_only_outer_and_preserve_proof(self):
  original=self.package.read_bytes();receipt=self.receipt.read_bytes();r=self.clean()
  self.assertEqual(original,self.package.read_bytes());self.assertEqual(receipt,self.receipt.read_bytes())
  for name,data in self.entries.items():
   if not name.startswith('package/'):self.assertEqual(data,self.proof(r,name))
  self.assertEqual(b'{"test":"unique proof"}',self.proof(r,'package/api.tar!/receipt.json'))
 def test_no_deployment_receipt_needed(self):self.assertFalse(self.release.exists());self.clean()
 def test_failed_deployment_does_not_block(self):
  self.release.write_text('{"status":"FAIL"}');before=self.release.read_bytes();self.clean();self.assertEqual(before,self.release.read_bytes())
 def test_built_not_deployed_allowed(self):self.release.write_text('{"status":"BUILT","installed":false}');self.clean()
 def test_malformed_deployment_is_not_read(self):self.release.write_text('not json');self.clean()
 def test_failed_build_evidence_retained(self):
  self.result={'status':'FAIL','source':dict(self.source),'exitCode':1};self.make_archive();r=self.clean();self.assertEqual('FAIL',r['build_status']);self.assertEqual(self.entries['result.json'],self.proof(r,'result.json'))
 def test_missing_final_package_copy_allowed(self):self.package.unlink();self.clean()
 def test_changed_final_package_not_touched(self):self.package.write_bytes(b'other version');self.clean();self.assertEqual(b'other version',self.package.read_bytes())
 def test_wrong_source_protected(self):self.result['source']['commit']='d'*40;self.make_archive();self.reject()
 def test_collect_receipt_without_separate_source_allowed(self):
  v=json.loads(self.receipt.read_text());v['sources']={};self.receipt.write_text(json.dumps(v));r=self.clean();self.assertEqual('download-digest-and-result',r['source_binding'])
 def test_missing_both_sources_protected(self):
  self.result['source']={};self.make_archive();v=json.loads(self.receipt.read_text());v['sources']={};self.receipt.write_text(json.dumps(v));self.reject()
 def test_wrong_outer_hash_protected(self):self.archive.write_bytes(self.archive.read_bytes()+b'changed');self.reject()
 def test_inner_hash_mismatch(self):self.result['package']['package']['sha256']='d'*64;self.make_archive();self.reject()
 def test_inner_size_mismatch(self):self.result['package']['package']['size']=1;self.make_archive();self.reject()
 def test_inner_jar_mismatch(self):self.result['package']['applicationJarSha256']='d'*64;self.make_archive();self.reject()
 def test_inner_source_mismatch(self):self.result['package']['identity']['commit']='d'*40;self.make_archive();self.reject()
 def test_invalid_inner_tar(self):self.inner=b'not tar';self.make_archive();self.reject()
 def test_unsafe_members_protected(self):self.extra={'../escape':b'x'};self.make_archive();self.reject()
 def test_duplicate_member_protected(self):
  self.archive.write_bytes(tar(list(self.entries.items())+[('result.json',b'{}')]));self.update_receipt();self.reject()
 def test_symlink_archive_protected(self):
  old=self.ssh/'original.tar';self.archive.rename(old);self.archive.symlink_to(old);self.reject()
 def test_multiple_links_protected(self):os.link(str(self.archive),str(self.ssh/'alias'));self.reject()
 def test_keep_protected(self):(self.task/'.keep').touch();self.reject()
 def test_mounted_protected(self):
  with mock.patch.object(m.base,'mounted',return_value=True):self.reject()
 def test_active_task_protected(self):
  u=m.base.proc.Usage();u.paths.add(str(self.task/'busy.log'))
  with mock.patch.object(m.base.proc,'snapshot',return_value=u):self.reject()
 def test_incomplete_snapshot_fails_closed(self):
  with mock.patch.object(m.base.proc,'snapshot',side_effect=PermissionError('fixture')):self.reject()
 def test_lock_busy_protected(self):
  import fcntl
  with self.p.build_locks[0][0].open('r+') as f:
   fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);self.reject()
 def test_no_lock_creation(self):self.p.build_locks[0][0].unlink();self.reject();self.assertFalse(self.p.build_locks[0][0].exists())
 def test_corrupt_existing_retained_evidence_protected(self):
  d=self.p.transport_audit/self.transfer['sha256'];d.mkdir(parents=True);(d/(sha(b'result.json')+'.evidence.gz')).write_bytes(gzip.compress(b'corrupt'));self.reject()
 def test_unknown_payload_not_discarded(self):self.extra={'other-large-file':b'x'*(m.MAX_DOC+1)};self.make_archive();self.reject()
 def rename_task(self,name):
  old=self.task;relative=self.ssh.relative_to(old);new=self.root/name;old.rename(new)
  self.task=new;self.ssh=new/relative;self.archive=self.ssh/(self.component+'-output.tar');self.receipt=self.ssh/'transport.json';self.release=self.ssh.parent/'install.json'
 def test_hall_built_web_discovered_and_cleaned(self):
  self.web();self.rename_task('hall-status-inset-1121.fixture')
  self.assertEqual([self.archive],list(m.discover(self.p)));self.clean()
 def test_hall_failed_web_discovered_and_cleaned(self):
  self.web();self.result={'status':'FAIL','source':dict(self.source),'exitCode':1};self.make_archive();self.rename_task('hall-detail-return-1121.fixture')
  self.assertEqual([self.archive],list(m.discover(self.p)));self.assertEqual('FAIL',self.clean()['build_status'])
 def test_hall_nested_retry_discovered(self):
  self.rename_task('hall-touch-fields-1121.fixture');self.assertEqual([self.archive],list(m.discover(self.p)));self.clean()
 def test_hall_keep_protected(self):
  self.rename_task('hall-upload-cancel-1121.fixture');(self.task/'.keep').touch();self.reject()
 def test_hall_wrong_digest_protected(self):
  self.rename_task('hall-ux-release-20261121.fixture');self.archive.write_bytes(self.archive.read_bytes()+b'changed');self.reject()
 def test_hall_active_task_protected(self):
  self.rename_task('hall-list-release-1121.fixture');u=m.base.proc.Usage();u.paths.add(str(self.task/'busy.log'))
  with mock.patch.object(m.base.proc,'snapshot',return_value=u):self.reject()
 def test_hall_symlink_task_not_discovered_or_admitted(self):
  old=self.task;new=self.root/'hall-symlink-fixture';new.symlink_to(old);aliased=new/self.archive.relative_to(old)
  self.assertNotIn(aliased,list(m.discover(self.p)))
  with self.assertRaises(m.Unsafe):m.scope(self.p,aliased)
 def test_unknown_task_family_still_excluded(self):
  self.rename_task('unknown-fixture');self.assertEqual([],list(m.discover(self.p)));self.reject()
 def test_hall_name_boundary_still_excluded(self):
  self.rename_task('hallfixture');self.assertEqual([],list(m.discover(self.p)));self.reject()
 def test_discovery_only_exact_outputs(self):
  (self.ssh/'api-source.tar').write_bytes(b'source');(self.ssh/'cache.tar').write_bytes(b'cache');self.assertEqual([self.archive],list(m.discover(self.p)))
 def test_final_package_not_a_transport(self):
  with self.assertRaises(m.Unsafe):m.retire(self.p,self.package,'clean')
 def test_misnamed_final_web_package_protected(self):
  self.web();self.archive.write_bytes(self.inner);self.update_receipt();self.reject()
 def test_binding_changed_after_intent_protected(self):
  orig=m.base.atomic_json
  def change(p,v):
   orig(p,v)
   if p.name=='intent.json':self.receipt.write_text('{}')
  with mock.patch.object(m.base,'atomic_json',side_effect=change):self.reject()
 def test_active_after_intent_protected(self):
  usage=m.base.proc.Usage();active=m.base.proc.Usage();active.paths.add(str(self.archive))
  with mock.patch.object(m.base.proc,'snapshot',side_effect=[usage,usage,active]):self.reject()
 def test_audit_failure_prevents_unlink(self):
  with mock.patch.object(m.base,'atomic_json',side_effect=OSError('audit unavailable')):self.reject()
 def test_multiple_downloads_protected(self):
  v=json.loads(self.receipt.read_text());v['transfers'].append(dict(self.transfer));self.receipt.write_text(json.dumps(v));self.reject()
 def test_missing_download_protected(self):
  v=json.loads(self.receipt.read_text());v['transfers']=[];self.receipt.write_text(json.dumps(v));self.reject()
 def test_symlink_ancestor_protected(self):
  actual=self.task/'actual';self.ssh.parent.rename(actual);self.ssh.parent.symlink_to(actual);self.reject()
 def test_web_success_with_missing_final_copy(self):
  self.web();r=self.clean();self.assertEqual(self.web_manifest,self.proof(r,'package/web.tgz!/cyf-local-build.json'))
 def test_web_manifest_hash_mismatch(self):
  self.web();self.inner=tar([('index.html',b'changed'),('cyf-local-build.json',self.web_manifest)],'w:gz');self.result['artifact']['sha256']=sha(self.inner);self.make_archive();self.reject()
 def test_web_manifest_source_mismatch(self):
  self.web();j=json.loads(self.web_manifest);j['source']['commit']='d'*40;self.inner=tar(list(self.web_files.items())+[('cyf-local-build.json',json.dumps(j).encode())],'w:gz');self.result['artifact']['sha256']=sha(self.inner);self.make_archive();self.reject()
 def test_unknown_build_state_protected(self):self.result['status']='BUILDING';self.make_archive();self.reject()
 def test_failed_build_with_payload_protected(self):
  self.result['status']='FAIL';self.extra={'package/api.tar':self.inner};self.make_archive();self.reject()
 def test_missing_result_protected(self):
  self.archive.write_bytes(tar([('build.log',b'failure')]));self.update_receipt();self.reject()
 def test_missing_transport_receipt_protected(self):self.receipt.unlink();self.reject()
 def test_nonroot_or_writable_archive_protected(self):self.archive.chmod(0o666);self.reject()
 def test_wrong_filename(self):
  old=self.archive;self.archive=self.ssh/'source.tar';old.rename(self.archive);self.reject()
 def test_evidence_compressed(self):
  self.extra={'verbose.log':b'repeated evidence\n'*10000};self.make_archive();r=self.clean();self.assertEqual(self.extra['verbose.log'],self.proof(r,'verbose.log'));self.assertLess(sum(p.stat().st_size for p in Path(r['evidence_directory']).glob('*.gz')),2000)

if __name__=='__main__':unittest.main()
