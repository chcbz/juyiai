import hashlib
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


spec = importlib.util.spec_from_file_location('jyt_regression_close', Path(__file__).resolve().parents[1] / 'jyt_regression_close.py')
close = importlib.util.module_from_spec(spec)
spec.loader.exec_module(close)


class CloseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cat = self.root / 'catalog.json'
        self.cat.write_text(json.dumps({'executionSets': {'FULL': {'caseIds': ['A', 'B']}}, 'cases': [{'id': 'A', 'title': 'A'}, {'id': 'B', 'title': 'B'}]}))
        self.results = self.root / 'results.json'
        (self.root / 'receipt').write_text('sample')
        self.run = {'catalogSha256': hashlib.sha256(self.cat.read_bytes()).hexdigest(), 'scope': 'fixture', 'closingEvidence': ['receipt'], 'cases': [
            {'id': 'A', 'result': '成功', 'finding': 'observed', 'evidence': ['receipt']},
            {'id': 'B', 'result': '失败', 'failureKind': '缺证据', 'finding': 'missing tool receipt', 'evidence': ['receipt']},
        ]}

    def render(self):
        self.results.write_text(json.dumps(self.run))
        return close.render(self.cat, self.results)

    def test_binary_outcomes_with_failure_evidence(self):
        self.assertIn('成功 1，失败 1', self.render())

    def test_reject_missing_duplicate_and_out_of_scope_cases(self):
        a, b = self.run['cases']
        for cases in ([a], [a, a], [b, a], [a, b, dict(b, id='C')]):
            with self.subTest(cases=cases), self.assertRaisesRegex(ValueError, 'FULL'):
                self.run['cases'] = cases
                self.render()

    def test_reject_unknown_status_and_unclassified_failure(self):
        case = self.run['cases'][1]
        case['result'] = '部分执行'
        with self.assertRaisesRegex(ValueError, '仅允许'):
            self.render()
        case['result'] = '失败'
        del case['failureKind']
        with self.assertRaisesRegex(ValueError, '分类无效'):
            self.render()

    def test_reject_missing_or_external_evidence(self):
        for name in ('not-created', '../evidence', '/etc/hosts'):
            self.run['cases'][0]['evidence'] = [name]
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, '证据'):
                self.render()

    def test_reject_wrong_catalog_digest(self):
        self.run['catalogSha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'SHA'):
            self.render()

    def standalone_catalog(self, dependencies=None):
        doc = json.loads(self.cat.read_text())
        doc['cases'][0].update(depends_on=[] if dependencies is None else dependencies,
                               fixture_preconditions='private fixture', steps=['send once'],
                               expected=['one result'], verification_mode='REAL_UI',
                               risks=['OWN_WRITE'], availability='VERIFY_DEPLOYED_ENTRY')
        doc['specialCases'] = [{'id': 'SPECIAL'}]
        doc['standalonePreparation'] = {'A': 'Fix the input version before sending'}
        self.cat.write_text(json.dumps(doc))
        self.run['catalogSha256'] = hashlib.sha256(self.cat.read_bytes()).hexdigest()

    def test_plan_includes_preparation_and_actual_assertions(self):
        self.standalone_catalog()
        plan = close.plan(self.cat, 'A')
        self.assertEqual(plan['catalogSha256'], self.run['catalogSha256'])
        self.assertEqual(plan['id'], 'A')
        self.assertEqual(plan['fixture_preconditions'], 'private fixture')
        self.assertEqual(plan['steps'], ['send once'])
        self.assertEqual(plan['expected'], ['one result'])
        self.assertEqual(plan['standalonePreparation'], 'Fix the input version before sending')

    def test_plan_rejects_non_full_and_dependent_cases(self):
        self.standalone_catalog(['B'])
        for cid in ('UNKNOWN', 'SPECIAL'):
            with self.subTest(cid=cid), self.assertRaisesRegex(ValueError, '生产 FULL'):
                close.plan(self.cat, cid)
        with self.assertRaisesRegex(ValueError, '不依赖其他用例'):
            close.plan(self.cat, 'A')

    def test_single_report_rejects_other_cases_and_requires_evidence(self):
        self.standalone_catalog()
        a, b = self.run['cases']
        for cases in ([a, b], [b], [a, a], []):
            self.run['cases'] = cases
            self.results.write_text(json.dumps(self.run))
            with self.subTest(cases=cases), self.assertRaisesRegex(ValueError, '恰好包含 A'):
                close.render(self.cat, self.results, 'A')

        self.run['cases'] = [a]
        self.results.write_text(json.dumps(self.run))
        report = close.render(self.cat, self.results, 'A')
        self.assertIn('单项回归报告', report)
        self.assertIn('1 项：成功 1，失败 0', report)
        (self.root / 'receipt').unlink()
        with self.assertRaisesRegex(ValueError, '证据缺失'):
            close.render(self.cat, self.results, 'A')

    def test_all_current_full_cases_have_standalone_plans(self):
        doc = json.loads(close.DEFAULT_CATALOG.read_text())
        ids = doc['executionSets']['FULL']['caseIds']
        self.assertEqual(set(doc['standalonePreparation']), set(ids))
        for cid in ids:
            with self.subTest(cid=cid):
                plan = close.plan(close.DEFAULT_CATALOG, cid)
                self.assertEqual(plan['id'], cid)
                for key in ('fixture_preconditions', 'steps', 'expected', 'verification_mode',
                            'standalonePreparation', 'cleanup', 'evidence_requirements'):
                    self.assertTrue(plan[key], key)

    def test_release_policy_and_scope_remain_separate_from_results(self):
        doc = json.loads(close.DEFAULT_CATALOG.read_text())
        self.assertEqual(doc['releaseRegressionPolicy']['defaultSet'], 'CHANGE_IMPACT')
        self.assertEqual(doc['independenceReview']['date'], '2026-11-23')
        self.assertEqual(doc['currentExecutionStatus'], 'NOT_RUN')
        ids = set(doc['executionSets']['FULL']['caseIds'])
        special = {c['id'] for c in doc['specialCases']}
        excluded = {c['id'] for c in doc['excluded']}
        self.assertFalse(ids & (special | excluded))
        self.assertEqual(special, set(doc['executionSets']['SPECIAL_ONLY']['caseIds']))
        self.assertTrue(set(doc['executionSets']['CORE']['caseIds']) <= ids)

    def test_human_preparation_and_case_tables_match_catalog(self):
        doc = json.loads(close.DEFAULT_CATALOG.read_text())
        text = close.DEFAULT_CATALOG.with_name('global-regression.md').read_text()
        self.assertIn(doc['revision'], text)
        for case in doc['cases']:
            cid = case['id']
            with self.subTest(cid=cid):
                self.assertIn('| ' + cid + ' | ' + doc['standalonePreparation'][cid] + ' |', text)
                row = next(line for line in text.splitlines() if line.startswith('| ' + cid + '<br>'))
                for value in case['steps'] + case['expected']:
                    self.assertIn(value.replace('|', '\\|'), row)
