"""Release cleanup is deferred to idle nightly scheduling; never deploys."""
import sys,tempfile,unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import local_release as m

class HookTests(unittest.TestCase):
 def test_no_packages_has_no_cleanup(self):
  with tempfile.TemporaryDirectory() as t,mock.patch.object(m.subprocess,'run') as run:
   self.assertEqual('no-return-archives',m.retire_deployed_transports(Path(t),{})['status']);run.assert_not_called()
 def test_success_and_failure_only_record_deferral(self):
  for status in ('RELEASED','FAIL','BUILT'):
   with self.subTest(status=status),tempfile.TemporaryDirectory() as t:
    e=Path(t);(e/'ssh').mkdir();archive=e/'ssh/api-output.tar';archive.write_bytes(b'fixture')
    result={'status':status};before=dict(result)
    with mock.patch.object(m.subprocess,'run') as run:
     output=m.retire_deployed_transports(e,result);run.assert_not_called()
    self.assertEqual(output['status'],'deferred-to-scheduled-retention')
    self.assertEqual(output['reason'],'idle-nightly-cleanup-policy')
    self.assertEqual(result,before);self.assertEqual(archive.read_bytes(),b'fixture')
 def test_hook_after_evidence_save(self):
  text=Path(m.__file__).read_text();needle="result['transportCleanup'] = retire_deployed_transports"
  self.assertLess(text.index('        save()\n        if remote is not None:'),text.index(needle))
  self.assertLess(text.index(needle),text.index('            remote.close()'))

if __name__=='__main__':unittest.main(verbosity=2)
