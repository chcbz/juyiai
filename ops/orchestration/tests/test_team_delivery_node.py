"""Worker adapter contract, no services, privileges or real session data."""
from pathlib import Path
import io
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import team_delivery_node as node


class TeamDeliveryNodeTest(unittest.TestCase):
    def setUp(self):
        self.batch = 'cyf-test-01-api'
        self.base = node.BASE / self.batch / 'delivery'
        self.entry = str(node.SOURCE / self.batch / 'runtime' / node.ENTRY)
        self.job = dict(origin='http://127.0.0.1:8080', root='/private/api', template='notice:1',
                        announceOnly=True, dropConsumeAck=False,
                        sessions=[dict(session=dict(canonicalAgentId=k, sessionGeneration=1)) for k in ('x', 'y')])

    def binding(self, **changes):
        return node.bind(self.base, [self.entry], {**self.job, **changes})[1]

    def test_only_exact_delivery_entry_and_batch(self):
        for args in ([], [self.entry, '-e'], [self.entry.replace('delivery', 'discovery')],
                     [self.entry.replace(self.batch, 'cyf-other-api')]):
            with self.subTest(args=args), self.assertRaises(ValueError):
                node.bind(self.base, args, self.job)

    def test_only_private_pair(self):
        for changes in [dict(origin='http://example.org:8080'), dict(origin='http://127.0.0.1:8080/path'),
                        dict(announceOnly=1), dict(dropConsumeAck=True), dict(root='relative'),
                        dict(sessions=self.job['sessions'][:1]*2)]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.binding(**changes)

    def test_session_generation_and_scope_bind_followup_polls(self):
        previous = self.binding()
        self.assertEqual(previous, self.binding(announceOnly=False))
        self.assertNotEqual(previous, self.binding(root='/other'))
        self.assertNotEqual(previous, self.binding(origin='http://127.0.0.1:8081'))
        self.assertNotEqual(previous, self.binding(sessions=self.job['sessions'][::-1]))
        self.job['sessions'][0]['session']['sessionGeneration'] += 1
        self.assertNotEqual(previous, self.binding())

    def test_announce_before_work_and_restore_on_exit(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(node.os, 'chown') as chown, \
                patch.object(node.subprocess, 'Popen') as start, patch.object(node.sys, 'stdout'):
            base = Path(directory)
            work = base / 'work'
            child = start.return_value.__enter__.return_value
            child.communicate.return_value = (b'', None)
            child.stdout.readline.return_value = b'62000\n'
            with patch.object(node, 'check_private_root'):
                def poll(announce, binding='first'):
                    return node.launch(base, self.batch, dict(self.job, announceOnly=announce), binding)
                with self.assertRaises(ValueError):
                    poll(False)
                start.assert_not_called()
                child.returncode = 1
                self.assertEqual(1, poll(True))
                self.assertFalse((base / 'pair').exists())
                chown.assert_called_with(work, 0, 0)
                with self.assertRaises(FileExistsError):
                    poll(True)
                # Only a fresh run may try a new announcement after failure.
                base = base / 'fresh'
                base.mkdir()
                work = base / 'work'
                child.returncode = 0
                self.assertEqual(0, poll(True))
                for index in (0, 1):
                    (work / f'runtime{index}').mkdir()
                self.assertEqual(0, poll(False))
                payload = child.communicate.call_args.args[0]
                self.assertEqual(b'1', payload[:1])
                self.assertEqual({**self.job, 'root': str(work), 'announceOnly': False}, json.loads(payload[1:]))
                self.assertNotIn(self.job['origin'], str(start.call_args))
                for arg in ('DynamicUser=yes', 'NoNewPrivileges=yes', 'PrivateNetwork=yes',
                            'JoinsNamespaceOf='+self.batch+'.service'):
                    self.assertIn('--property='+arg, start.call_args.args[0])
                with self.assertRaises(ValueError):
                    poll(False, 'other')
                child.stdout.readline.return_value = b'0\n'
                with self.assertRaises(ValueError):
                    poll(True)
                (work / 'runtime1').rmdir()
                with self.assertRaises(FileNotFoundError):
                    poll(False)
                self.assertEqual(3, child.communicate.call_count)
