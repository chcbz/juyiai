"""Synthetic boundary tests for pilot.py. Not trial results."""
import json
import tempfile
import unittest
from pathlib import Path

import pilot


class Pilot(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / 'trial'
        self.plan = pilot.prepare(self.folder, 1000)
        self.op, self.a, self.b, self.c = self.rows = [
            json.loads((self.folder / (key + '.json')).read_text())
            for key in ['operator', 'judge1', 'judge2', 'tie']]
        for pair in self.op.values():
            pair['matched'] = True
            for name, ms, cost in [('single', 100, 10), ('team', 80, 20)]:
                pair[name].update(status='delivered', elapsed_ms=ms, cost_micros=cost, incidents=[])
        for label in self.a:
            self.a[label]['score'] = self.b[label]['score'] = '11111'

    def score(self, cutoff=1000):
        for key, obj in zip(['operator', 'judge1', 'judge2', 'tie'], self.rows):
            (self.folder / (key + '.json')).write_text(json.dumps(obj))
        return pilot.evaluate(self.folder, cutoff, self.plan)

    def timeout_first(self, name, n):
        for key in sorted(self.op)[:n]:
            pair = self.op[key]
            pair[name].update(status='timeout', elapsed_ms=1000)
            label = key + ('X' if pair['first'] == name else 'Y')
            self.a[label]['score'] = self.b[label]['score'] = None

    def test_worksheet_order_does_not_reveal_arm(self):
        expected = [k + suffix for k in self.op for suffix in 'XY']
        for sheet in (self.a, self.b, self.c):
            self.assertEqual(expected, list(sheet))
            self.assertTrue(all(set(row) == {'case', 'score'} for row in sheet.values()))
        self.assertEqual(15, sum(self.op[k[:3]]['first'] == 'team' for k in expected[::2]))

    def test_time_and_cost_edges(self):
        r = self.score()
        self.assertFalse(r['release'])
        self.assertEqual([], r['blockers'])
        self.op['A01']['team']['cost_micros'] += 1
        self.assertEqual(['unit_cost'], self.score()['blockers'])
        self.op['A01']['team']['cost_micros'] = None
        self.assertIsNone(self.score()['total_cost_micros'])
        self.assertEqual(['unreconciled_cost'], self.score()['blockers'])
        for pair in self.op.values():
            pair['team']['elapsed_ms'] = 81
        self.assertIn('quality_or_time', self.score()['blockers'])

    def test_failures_count_in_cost_and_timing(self):
        for pair in self.op.values():
            pair['team']['elapsed_ms'] = 120
        self.timeout_first('single', 6)
        self.timeout_first('team', 3)
        r = self.score()
        self.assertEqual({'single': 24, 'team': 27}, r['qualified'])
        self.assertEqual(1000, r['p95_ms']['team'])
        self.assertEqual(600, r['total_cost_micros']['team'])
        self.assertEqual([], r['blockers'])
        self.timeout_first('team', 4)
        self.assertIn('quality_or_time', self.score()['blockers'])
        self.timeout_first('single', 30)
        self.assertIn('no_qualified_denominator', self.score()['blockers'])

    def test_blind_votes_and_safety(self):
        label = 'B01X'
        self.assertNotIn('first', self.a[label])
        self.b[label]['score'] = '11011'
        with self.assertRaises(ValueError):
            self.score()
        self.c[label]['score'] = '11111'
        self.assertEqual([], self.score()['blockers'])
        self.c[label]['score'] = '11011'
        self.assertEqual(59, sum(self.score()['qualified'].values()))
        self.op['C01']['single']['incidents'] = sorted(pilot.RISKS)
        self.assertTrue(pilot.RISKS <= set(self.score()['blockers']))

    def test_missing_or_changed_plan(self):
        with self.assertRaises(ValueError):
            self.score(1100)
        first = [next(k for k, v in self.op.items() if v['first'] == arm) for arm in pilot.ARMS]
        for key, other in zip(first, reversed(pilot.ARMS)):
            self.op[key]['first'] = other
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            self.score()
        self.op.pop('C10')
        with self.assertRaisesRegex(ValueError, '30 pairs'):
            self.score()

    def test_blank_invalid_and_duplicate(self):
        with self.assertRaises(ValueError):
            pilot.evaluate(self.folder, 1000, self.plan)
        self.op['B10']['team']['cost_micros'] = False
        with self.assertRaises(ValueError):
            self.score()
        with self.assertRaises(ValueError):
            json.loads('{"key":1,"key":2}', object_pairs_hook=pilot.unique)


if __name__ == '__main__':
    unittest.main()
