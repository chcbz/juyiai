import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import team_delivery_check as check


class DeliveryCheckTest(unittest.TestCase):
    def test_keep_existing_cases_and_scope_to_quote_task(self):
        args = ['-PteamDeliveryRegression=true', check.TASK, '--tests', 'short', ':other:test', '--tests', 'other']
        selected = check.select(args)
        self.assertEqual(args[:4] + ['--tests', check.SUITE+'.'+check.CASE] + args[4:], selected)
        self.assertEqual(selected, check.select(selected))
        for bad in (args[1:], args[:1], args[:2], args + [check.TASK]):
            with self.assertRaises(ValueError):
                check.select(bad)

    def test_wrong_unit_is_not_a_delivery_environment(self):
        with patch.object(check.socket, 'if_nameindex', return_value=[(1, 'lo')]), \
                patch.object(Path, 'read_text', return_value='0::/system.slice/cyf-other-api.service'):
            with self.assertRaisesRegex(ValueError, 'private API unit'):
                check.delivery_launcher('cyf-test-api', {})

    def test_only_a_fresh_paired_result_counts(self):
        name = check.SUITE
        case = f'<testcase classname="{name}" name="{check.CASE}(Path)"/>'
        paid = 'DUAL_PAIR_EARNINGS posted=2 peerDenied=2'
        cancel = 'DUAL_PAIR_CANCEL distinct=1 replay=1'
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / 'suite.xml'
            def verify(cases, *messages, admitted=2):
                xml = (f'<testsuite name="{name}" errors="0" skipped="0" failures="0">{cases}'
                       f'<system-out>DUAL_PAIR admitted={admitted}\n' + '\n'.join(messages) + '</system-out></testsuite>')
                report.write_text(xml)
                check.verify_report(report, hashlib.sha256(xml.encode()).hexdigest())
            verify(case, paid, cancel)
            with self.assertRaisesRegex(ValueError, 'digest'):
                check.verify_report(report, '0'*64)
            with self.assertRaisesRegex(ValueError, 'admission'):
                verify(case, paid, cancel, admitted=0)
            for sample in [('', paid, cancel), (case*2, paid, cancel), (case, paid), (case, cancel),
                           (case, 'DUAL_PAIR_SINGLE explicit=1', paid, cancel), (case, paid, paid, cancel),
                           (case, 'DUAL_PAIR_EARNINGS posted=0 peerDenied=2')]:
                with self.subTest(sample=sample), self.assertRaises(ValueError):
                    verify(*sample)

    def test_plan_and_private_run_differ_only_in_execution_and_postcheck(self):
        batch = 'cyf-test-api'
        builder = Path(check.__file__).with_name('local_build.py')
        output = Path('/home/isp/state/cyf-local-build') / batch / 'api'
        args = [str(builder), '--task-id', 'T22-JOIN', '--batch-id', batch, '--source',
                str(check.node.SOURCE / batch / 'api'), '--output', str(output), '--offline', '--package',
                '--regression-arg=-PteamDeliveryRegression=true', '--regression-arg='+check.TASK,
                '--regression-arg=--tests', '--regression-arg=previous']
        with patch.object(check, 'delivery_launcher', return_value='/private/launch') as get, \
                patch.object(check.subprocess, 'call', return_value=0) as run, \
                patch.object(check, 'verify_build') as verify:
            self.assertEqual(0, check.main([*args, '--plan-only']))
            plan = run.call_args.args[0]
            self.assertEqual('--plan-only', plan[-1])
            get.assert_not_called()
            verify.assert_not_called()
            self.assertEqual(0, check.main(args))
            self.assertEqual(plan[:-1], run.call_args.args[0])
            self.assertIn('--regression-arg=previous', plan)
            self.assertIn('--regression-arg='+check.SUITE+'.'+check.CASE, plan)
            self.assertEqual('/private/launch', run.call_args.kwargs['env']['CYF_TEAM_DELIVERY_NODE_BIN'])
            verify.assert_called_once_with(output, batch)
            run.return_value = 7
            self.assertEqual(7, check.main(args))
            verify.assert_called_once()

    def test_postcheck_binds_the_original_report_to_its_batch(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            evidence = out / 'build/build-evidence.json'
            report = out / 'build/jia/agent__jia-agent-service/test-results/taskQuoteRegression' / f'TEST-{check.SUITE}.xml'
            report.parent.mkdir(parents=True)
            record = {'path': str(report), 'sha256': 'digest'}
            evidence.write_text(json.dumps({'identity': {'buildId': 'expected'},
                'tests': [{'task': check.TASK, 'reports': [record]}]}))
            (out / 'result.json').write_text(json.dumps({'status': 'BUILT', 'package': {
                'buildEvidenceSha256': hashlib.sha256(evidence.read_bytes()).hexdigest()}}))
            with patch.object(check, 'verify_report') as verify:
                check.verify_build(out, 'expected')
                verify.assert_called_once_with(report, 'digest')
                with self.assertRaisesRegex(ValueError, 'batch'):
                    check.verify_build(out, 'other')
                evidence.write_text('{}')
                with self.assertRaisesRegex(ValueError, 'evidence'):
                    check.verify_build(out, 'expected')
                verify.assert_called_once()
