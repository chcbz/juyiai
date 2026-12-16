import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import runtime_skill_compact as m
sys.path.pop(0)


class Compact(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir='/home/isp/tasks')
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.paths = m.host.Paths()
        self.paths.base = self.base
        for name in ('lock','release_lock'):
            p = self.base/name
            p.touch(mode=0o600)
            setattr(self.paths, name, p)
        self.root = self.base/'management-v2'
        self.root.mkdir(mode=0o700)
        for d in ['packages','staging']:
            (self.root/d).mkdir(mode=0o700)
        self.cold = self.root/'retained-v1'
        self.journal = self.root/'journal.json'
        self.usage = m.safe.proc.snapshot(self.paths.proc)
        scope = dict(schemaVersion=1, profileId='p', agentId='a', apiOrigin='https://example.org')
        scope['digest'] = 'sha256:'+m.sha(b'CYF_SKILL_INSTALL_SCOPE_V1\0'+json.dumps(scope,separators=(',',':')).encode())
        self.j = dict(scope=scope, formatVersion=3, skills={}, commands={}, installations={})
        self.shared = b'common'*5000
        for i in ['a','b','c']:
            self.add(i)
        for ctx in [patch.object(m, 'pinned', return_value=set()), patch.object(m, 'release', return_value='release'),
                    patch.object(m, 'journals', return_value=[(self.journal,None)]), patch.object(m, 'check_reader'),
                    patch.object(m, 'AUDIT', self.base/'audit'), patch.object(m, 'PENDING', self.base/'audit/pending.json')]:
            ctx.start();self.addCleanup(ctx.stop)

    def save(self):
        checksum = m.sha(b'cyf.skill.journal.v3\0'+m.canonical(self.j))
        self.journal.write_bytes(m.canonical(dict(self.j,journalSha256=checksum)))

    def add(self, i):
        k = i.encode().hex()
        src = self.root/'packages'/k
        src.mkdir(mode=0o700)
        (src/'file').write_bytes(self.shared)
        (src/'file').chmod(0o644)
        digest = m.tree(self.paths,src,self.usage)[0]
        target = dict(skillInstallationId=i)
        marker = dict(scopeDigest=self.j['scope']['digest'],packageTreeDigest=digest,target=target)
        (src/m.MARKER).write_bytes(m.canonical(marker))
        self.j['installations'][k] = dict(activated=True,skillKey='s',target=target,marker=marker,packageTreeDigest=digest)
        if self.j['skills']:
            prev = self.j['skills']['s']['target']
            fields = dict(commandId=i,skillChangeId=i,attempt=1)
            data = dict(fields,skillKey='s',action='UPGRADE',phase='ACTIVATE',source=prev,target=target)
            self.j['commands'][k] = dict(envelope=dict(data=data),state='APPLIED',
                result=dict(messageId=i,requestId=i,data=dict(fields,evidence=dict(outcome='APPLIED',actual=target,phase='ACTIVATE'))),
                receipt=dict(messageType='work.result.receipt',correlationId=i,requestId=i,data=dict(fields,receiptStatus='ACCEPTED')))
        self.j['skills']['s'] = dict(target=target)
        self.save()

    def plan(self):
        return m.plan_scope(self.paths,self.journal,self.usage)

    def test_initial_then_incremental(self):
        for expected in [2,1]:
            self.assertEqual(m.run(self.paths,'prepare')['candidates'],expected)
            journal = self.journal.read_bytes()
            with patch.object(m,'stopped'):
                self.assertEqual(m.run(self.paths,'stop')['movedToBackup'],expected)
            self.assertEqual(journal,self.journal.read_bytes())
            self.assertIsNone(self.plan())
            self.assertEqual(len(list((self.cold/'objects').iterdir())),1)
            if expected==2:
                self.add('d')
        self.assertTrue((self.root/'packages/64/file').exists())
        self.assertEqual(len(next(iter(json.loads((self.cold/'index.json').read_text())['packages'].values()))),3)
        self.assertEqual(len(list(self.base.glob('*-retained-*/completed.json'))),2)

    def test_reference_or_unconfirmed(self):
        with patch.object(m,'pinned',return_value={'61'}):
            self.assertIsNone(self.plan())
        self.j['commands']['62']['receipt'] = None
        self.save()
        self.assertIsNone(self.plan())

    def test_no_live_switch_or_stale_plan(self):
        m.run(self.paths,'prepare')
        with self.assertRaises(m.host.Unsafe):
            m.run(self.paths,'stop')
        self.add('d')
        with patch.object(m,'stopped'), self.assertRaises(m.host.Unsafe):
            m.run(self.paths,'stop')
        self.assertFalse(self.cold.exists())

    def test_preserve_on_failure(self):
        batch = self.plan()
        with patch.object(m.store,'_copy',side_effect=OSError('disk')), self.assertRaises(OSError):
            m.switch(self.paths,self.journal,batch,self.base/'back')
        self.assertFalse(self.cold.exists())
        self.assertEqual(len(list((self.root/'packages').iterdir())),3)

    def test_corrupt_existing_object(self):
        m.switch(self.paths,self.journal,self.plan(),self.base/'back')
        self.add('d')
        obj = next((self.cold/'objects').iterdir())
        obj.write_bytes(b'corrupt')
        with self.assertRaises(m.host.Unsafe):self.plan()
        self.assertTrue((self.root/'packages/63/file').exists())

    def test_keep_and_symlink(self):
        src = self.root/'packages/61'
        for p in (src/'.keep',src/'link'):
            if p.name=='.keep':p.touch()
            else:p.symlink_to(src/'file')
            with self.assertRaises(m.host.Unsafe):self.plan()
            p.unlink()

    def test_wrong_scope_index(self):
        m.switch(self.paths,self.journal,self.plan(),self.base/'back')
        (self.cold/'index.json').write_text('{"schema":1,"packages":{"other":{}}}')
        with self.assertRaises(m.host.Unsafe):self.plan()
