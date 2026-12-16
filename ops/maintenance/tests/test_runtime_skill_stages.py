import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import runtime_skill_stages as m
sys.path.pop(0)


class Stages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir='/root'); self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.p = m.host.Paths()
        for name in ('lock', 'release_lock', 'current'):
            setattr(self.p, name, root/name); (root/name).touch(mode=0o600)
        self.journal = root/'management-v2/journal.json'
        self.home = root/'home'
        self.stage = self.home/'.cyf-skill-view-staging'/'62'
        self.view = self.home/'skills/test'
        self.pkg = self.journal.parent/'packages/31'
        sig = m.safe.signature(self.p.current.stat())
        for ctx in (patch.object(m, 'AUDIT', root/'logs/log'), patch.object(m.safe.logger, 'LOG', root/'logs/log'),
                    patch.object(m, 'journals', return_value=[(self.journal, self.home)]),
                    patch.object(m.host, 'read_current', return_value=(None, sig))):
            ctx.start(); self.addCleanup(ctx.stop)
        old, new = ({'skillInstallationId': x} for x in ('1','2'))
        installs = {}
        for p, target, cmd in [(self.pkg, old, None), (self.stage, old, 'a'), (self.view, new, 'b')]:
            (p/'sub').mkdir(parents=True); (p/'sub/file').write_text(str(target))
            digest = m.tree(self.p, p, m.safe.proc.snapshot(self.p.proc))[0]
            marker = dict(packageTreeDigest=digest, target=target)
            installs[target['skillInstallationId'].encode().hex()] = dict(skillKey='test', target=target, marker=marker, packageTreeDigest=digest)
            (p/m.MARKER).write_text(json.dumps(dict(marker, viewCommandId=cmd) if cmd else marker))
        def identity(p, path=None):
            return dict(kind='directory', path=str(path or p), dev=str(p.stat().st_dev), ino=str(p.stat().st_ino))
        fields = dict(commandId='b', attempt=1, skillChangeId='upgrade')
        self.r = dict(state='APPLIED', envelope=dict(data=dict(fields, phase='ACTIVATE', action='UPGRADE', desiredEnabled=True,
                      source=old, target=new, skillKey='test')), intent=dict(sourceIdentity=identity(self.stage,self.view),
                      stage=str(self.stage), view=str(self.view), stageParentIdentity=identity(self.stage.parent), rootIdentity=identity(self.view.parent)),
                      result=dict(messageId='r', requestId='q', data=dict(fields, evidence=dict(outcome='APPLIED', actual=new, phase='ACTIVATE'))),
                      receipt=dict(messageType='work.result.receipt', correlationId='r', requestId='q', data=dict(fields, receiptStatus='ACCEPTED')))
        self.j = dict(formatVersion=3, identity={}, commands={'62':self.r,'61':dict(state='APPLIED',receipt=True,envelope=dict(data=dict(skillKey='test')))},
                      installations=installs, skills={'74657374':dict(target=new, enabled=True, removed=False, commandId='b')})
        self.save()

    def save(self):
        self.journal.write_text(json.dumps(dict(self.j, journalSha256=m.sha(b'cyf.skill.journal.v3\0'+m.canonical(self.j)))))

    def test_remove_only_exchange(self):
        plan = m.run(self.p); self.assertEqual(plan['candidates'], 1); self.assertTrue(self.stage.exists())
        self.assertEqual(m.run(self.p, plan['planSha256'])['removed'], 1)
        self.assertFalse(self.stage.exists()); self.assertTrue(self.view.exists()); self.assertTrue(self.pkg.exists())
        self.assertEqual(m.run(self.p)['candidates'], 0)

    def test_bad_evidence(self):
        for obj, key, val in [(self.r,'receipt',None),(self.r['intent'],'disabled',True),(self.r['receipt'],'correlationId','other'),
                              (self.r['intent']['sourceIdentity'],'ino','42'),(self.r['envelope']['data'],'action','UNINSTALL'),
                              (self.j['commands']['61'],'state','UNKNOWN')]:
            with patch.dict(obj,{key:val}):
                self.save(); self.assertEqual(m.run(self.p)['candidates'],0)

    def test_preserve_changes(self):
        plan = m.run(self.p); (self.pkg/'sub/file').write_text('changed')
        with self.assertRaises(m.host.Unsafe): m.run(self.p,plan['planSha256'])
        self.assertTrue(self.stage.exists())

    def test_unsafe(self):
        with (self.stage/'sub/file').open(): self.assertEqual(m.run(self.p)['candidates'],0)
        for name in ('.keep','link','hardlink'):
            p = self.stage/name
            if name == '.keep': p.touch()
            elif name == 'link': p.symlink_to(self.view)
            else: os.link(self.stage/'sub/file',p)
            self.assertEqual(m.run(self.p)['candidates'],0); p.unlink()
