import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import runtime_skill_objects as m
sys.path.pop(0)


class Objects(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir='/root')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root/'repo'
        self.paths = m.host.Paths()
        self.journals = []
        self.ids = []
        for agent in ('a', 'b'):
            journal = self.root/agent/'management-v2/journal.json'
            key = agent.encode().hex()
            package = journal.parent/'packages'/key
            (package/'empty').mkdir(parents=True)
            (package/'SKILL.md').write_bytes(b'same bytes')
            tree = m.tree(self.paths, package, m.safe.proc.snapshot(self.paths.proc))[0]
            scope = dict(schemaVersion=1, profileId=agent, agentId=agent, apiOrigin='https://example.org')
            scope['digest'] = 'sha256:'+m.sha(b'CYF_SKILL_INSTALL_SCOPE_V1\0'+json.dumps(scope, separators=(',', ':')).encode())
            target = dict(skillInstallationId=agent)
            marker = dict(scopeDigest=scope['digest'], target=target, packageTreeDigest=tree)
            (package/m.MARKER).write_bytes(m.canonical(marker))
            record = dict(formatVersion=3, scope=scope, installations={key:dict(target=target, marker=marker, packageTreeDigest=tree)})
            record['journalSha256'] = m.sha(b'cyf.skill.journal.v3\0'+m.canonical(record))
            journal.write_bytes(m.canonical(record))
            self.journals.append((journal, None))
            self.ids.append((scope['digest'], key))
        ctx = patch.object(m, 'journals', return_value=self.journals)
        ctx.start(); self.addCleanup(ctx.stop)

    def capture(self):
        result = m.capture(self.paths, self.repo)
        self.assertEqual((result['objects'], result['packages']), (1, 2))
        self.pin = result['indexSha256']
        return next((self.repo/'objects').iterdir())

    def restore(self, i, name):
        dest = self.root/name
        m.materialize(self.paths, self.repo, self.pin, *self.ids[i], dest)
        return dest

    def test_two_scopes_no_links_and_removal(self):
        obj = self.capture()
        a = self.restore(0, 'first'); b = self.restore(1, 'second')
        self.assertTrue((a/'empty').is_dir())
        self.assertNotEqual((a/m.MARKER).read_bytes(), (b/m.MARKER).read_bytes())
        self.assertEqual(len({p.stat().st_ino for p in (obj, a/'SKILL.md', b/'SKILL.md')}), 3)
        (a/'SKILL.md').write_bytes(b'new version')
        shutil.rmtree(a)
        self.assertEqual((b/'SKILL.md').read_bytes(), b'same bytes')
        self.assertEqual((self.restore(0,'again')/'SKILL.md').read_bytes(), b'same bytes')
        with self.assertRaises(m.host.Unsafe): self.restore(1, 'second')

    def test_wrong_scope_and_index_change(self):
        self.capture()
        with self.assertRaises(m.host.Unsafe):
            m.materialize(self.paths, self.repo, self.pin, self.ids[0][0], self.ids[1][1], self.root/'out')
        (self.repo/'index.json').write_bytes(b'{}')
        with self.assertRaises(m.host.Unsafe): self.restore(0, 'out')
        self.assertFalse((self.root/'out').exists())

    def test_corrupt_missing_linked_object(self):
        obj = self.capture()
        obj.write_bytes(b'evil bytes')
        with self.assertRaises(m.host.Unsafe): self.restore(0, 'out')
        obj.unlink()
        with self.assertRaises(FileNotFoundError): self.restore(0, 'out')
        real = self.root/'replacement'; real.write_bytes(b'same bytes'); real.chmod(0o400)
        obj.symlink_to(real)
        with self.assertRaises(m.host.Unsafe): self.restore(0, 'out')
        obj.unlink(); os.link(str(real), str(obj))
        with self.assertRaises(m.host.Unsafe): self.restore(0, 'out')
        self.assertFalse((self.root/'out').exists())

    def test_installing_or_tampered_source(self):
        root = self.journals[0][0].parent
        (root/'installer.lock').mkdir()
        with self.assertRaises(m.host.Unsafe): self.capture()
        (root/'installer.lock').rmdir()
        (root/'packages/61/SKILL.md').write_bytes(b'changed')
        self.repo = self.root/'next'
        with self.assertRaises(m.host.Unsafe): self.capture()
        self.assertFalse((self.repo/'index.json').exists())
