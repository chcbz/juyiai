"""Release cleanup targets explicit returned envelopes; never deploys."""
import sys,tempfile,unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import local_release as m

class HookTests(unittest.TestCase):
 def test_no_packages_has_no_cleanup(self):
  with tempfile.TemporaryDirectory() as t,mock.patch.object(m.subprocess,'run') as run:
   self.assertEqual('no-return-archives',m.retire_deployed_transports(Path(t),{})['status']);run.assert_not_called()
 def test_submit_only_present(self):
  e=Path('/home/isp/tasks/cyf-example/evidence')
  for status in ('RELEASED','FAIL','BUILT'):
   with mock.patch.object(m.os.path,'lexists',side_effect=lambda p:p.endswith('api-output.tar')),mock.patch.object(m.subprocess,'run') as run:
    result={'status':status};output=m.retire_deployed_transports(e,result)
    self.assertEqual(output['status'],'submitted')
    self.assertEqual(run.call_args[0][0][-2:],['--archive',str(e/'ssh/api-output.tar')])
    self.assertEqual(result,{'status':status})
 def test_failure_does_not_replace_release(self):
  with mock.patch.object(m.os.path,'lexists',return_value=True),mock.patch.object(m.subprocess,'run',side_effect=OSError()):
   self.assertEqual(m.retire_deployed_transports(Path('/home/isp/tasks/cyf-example'),{})['status'],'deferred')
 def test_no_other_scope(self):
  with mock.patch.object(m.os.path,'lexists',return_value=True),mock.patch.object(m.subprocess,'run') as run:
   self.assertEqual(m.retire_deployed_transports(Path('/tmp/a'),{})['status'],'deferred');run.assert_not_called()
 def test_hook_after_evidence_save(self):
  text=Path(m.__file__).read_text();needle="result['transportCleanup'] = retire_deployed_transports"
  self.assertLess(text.index('        save()\n        if remote is not None:'),text.index(needle))
  self.assertLess(text.index(needle),text.index('            remote.close()'))

if __name__=='__main__':unittest.main(verbosity=2)
