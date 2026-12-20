import importlib.util
import io
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


module_path = Path(__file__).resolve().parents[2] / 'ci/aliyun-flow/host/isp_release.py'
spec = importlib.util.spec_from_file_location('isp_release', module_path)
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class RestrictedPublish(unittest.TestCase):
    def setUp(self):
        self.source = dict(commit='a' * 40, tree='b' * 40, version='1.1.130-SNAPSHOT', buildId='cyf-toolux1219-01-api')
        self.request = dict(action='verify', component='api', source=self.source, previous='c' * 64, sha256='d' * 64)

    def test_no_paths_commands_or_component_confusion(self):
        release.validate(self.request)
        for extra in [dict(path='/tmp/descriptor'), dict(action='restart'), dict(command='id'),
                      dict(component='web'), dict(component='runtime'), dict(sha256='0'),
                      dict(source=dict(self.source, buildId='cyf-a/../../b-api')),
                      dict(source=dict(self.source, buildId='cyf-a;id-api'))]:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                release.validate(dict(self.request, **extra))

    def test_stale_or_reused_binding_never_contacts_worker(self):
        with patch.object(release,'verify_worker') as probe:
            for before in [dict(previous='x'),dict(previous='c'*64,source=self.source)]:
                with patch.object(release,'status',return_value=before), self.assertRaises(ValueError):
                    release.dispatch(Mock(),io.BytesIO(),self.request)
            probe.assert_not_called()

    def test_worker_mismatch_fails_before_upload(self):
        with patch.object(release.subprocess,'run',return_value=Mock(stdout=b'{"source":{},"sha256":"bad"}')):
            with self.assertRaisesRegex(ValueError,'worker mismatch'):
                release.verify_worker('api',self.source,self.request['sha256'])

    def test_verify_has_no_installer_or_upload_side_effect(self):
        status = dict(previous='c'*64,source=dict(buildId='prior'))
        sock = Mock()
        with patch.object(release,'status',return_value=status), \
                patch.object(release,'verify_worker',return_value={'sha256':'d'*64}), \
                patch.object(release.subprocess,'call') as install:
            self.assertTrue(release.dispatch(sock,io.BytesIO(),self.request)['ok'])
            sock.sendall.assert_not_called()
            install.assert_not_called()
