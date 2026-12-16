import fcntl
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import runtime_tool_copies as m
import runtime_archive_proof as archive
sys.path.pop(0)


class Copies(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir='/root')
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.paths = m.host.Paths()
        self.paths.current = base / 'record'
        self.paths.lock = base / 'lock'
        self.paths.release_lock = base / 'release'
        for p in (self.paths.current, self.paths.lock, self.paths.release_lock):
            p.touch(mode=0o600)
        self.sig = m.safe.signature(self.paths.current.stat())
        for ctx in (patch.object(m, 'STATE', base), patch.object(m, 'AUDIT', base/'audit/log'),
                    patch.object(m.safe.logger, 'LOG', base/'audit/log'), patch.object(m, 'AGE', -5),
                    patch.object(m.host, 'read_current', return_value=(None, self.sig))):
            ctx.start()
            self.addCleanup(ctx.stop)
        self.root = base/'cyf-agent-runtime-v1/unified/agents/test/private-runs/skill-runs'/('b'*64)/('pwe_'+'c'*60)
        self.copy = self.root/'inputs/.tool-results'/('output_'+'d'*64)
        self.output = self.root/'outputs'/self.copy.name
        for p in (self.copy, self.output, self.root/'drafts/file', self.root/'inputs/source', self.root/'scratch/usage'):
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b'abc'); p.chmod(0o600)
        self.bind(self.copy.name)

    def bind(self, name):
        base = dict(snapshotDigest='f'*64, executionId=self.root.name)
        def write(file, obj):
            p = self.root/(file+'.json')
            p.write_bytes(m.canonical(obj)); p.chmod(0o600)
            return m.sha(p.read_bytes())
        cmd = write('command', dict(base, executionProtocolVersion=6))
        base.update(schemaVersion=1)
        write('identity', dict(base, scopeDigest=self.root.parent.name, commandDigest=cmd))
        a = dict(outputId=name, byteLength=3, sha256=m.sha(b'abc'))
        result = dict(data=None, inputReceipts=[], effectDependencies=[], artifacts=[a])
        digest = m.sha(m.canonical(dict(result, schemaVersion=2)))
        a.update(byteLength='3', contentMimeType='text/plain', displayName='output.txt')
        local = write('result', dict(base, result=result))
        write('receipt', dict(base, state='RESULT_COMMITTED', phase='ARCHIVING', localResultDigest=local,
                              manifestId='manifest_'+digest, resultDigest=digest))

    def bind_draft(self, filename='file'):
        a = json.loads((self.root/'result.json').read_bytes())['result']['artifacts'][0]
        args = dict(path='/outputs/'+filename, displayName=a['displayName'], mediaTypeHint=a['contentMimeType'])
        call = dict(phase='DONE', requestSha256=m.sha(m.canonical(dict(tool='artifact_stage', arguments=args))),
                    reply=dict(a, artifactRef=a['outputId'], state='SNAPSHOTTED'))
        p = self.root/('native-call-'+a['outputId'][7:]+'.json'); p.write_bytes(m.canonical(call)); p.chmod(0o600)

    def archive_fixture(self):
        storage = self.paths.current.parent/'backend'
        key = m.sha(b'\0\0\0\1a'*3)
        digest = m.sha(b'abc')
        file = storage/'v1'/key[:2]/key/digest[:2]/digest
        for d in reversed([file.parent, *list(file.parents)[1:5]]):
            d.mkdir(mode=0o700)
        file.write_bytes(b'abc'); file.chmod(0o400)
        def update(name, **fields):
            p = self.root/(name+'.json')
            p.write_bytes(m.canonical(dict(json.loads(p.read_bytes()), **fields)))
            return m.sha(p.read_bytes())
        cmd = update('command', runId='run', scope={'kind':'TASK'})
        update('identity', commandDigest=cmd)
        payload = dict(schemaVersion=2, data=None, inputReceipts=[], effectDependencies=[],
                       artifacts=[dict(outputId=self.output.name, sha256=digest, byteLength=3)])
        result = m.sha(m.canonical(payload))
        manifest = dict(payload, resultDigest=result, manifestId='manifest_'+result)
        row = ['61']*3 + ['run','f'*64,m.canonical({'kind':'TASK'}).hex(),m.canonical(manifest).hex(),
                          'cyf-personal-workspace://'+key+'/'+digest,digest,'3','text/plain','1','2']
        evidence = {(self.root.name, self.output.name): [row]}
        for ctx in (patch.object(archive, 'STORAGE', storage), patch.object(archive, 'evidence', return_value=evidence),
                    patch.object(archive.pwd, 'getpwnam', return_value=type('User', (), {'pw_uid':0}))):
            ctx.start(); self.addCleanup(ctx.stop)
        return file, row

    def test_archived_copy_only(self):
        file, _ = self.archive_fixture()
        plan = m.run(self.paths, archived=True)
        self.assertEqual(plan['candidates'], 1)
        self.assertEqual(m.run(self.paths, plan['planSha256'], archived=True)['removed'], 1)
        self.assertFalse(self.output.exists())
        for p in (file, self.copy, self.root/'scratch/usage', self.root/'inputs/source'):
            self.assertEqual(p.read_bytes(), b'abc')
        self.assertEqual(m.run(self.paths, archived=True)['candidates'], 0)

    def test_archive_binding_and_stale_proof(self):
        file, row = self.archive_fixture()
        for index in (0, 3, 4, 5, 6, 7, 8, 9, 10, 12):
            old = row[index]; row[index] = '00'
            self.assertEqual(m.run(self.paths, archived=True)['candidates'], 0)
            row[index] = old
        rows, _ = m.plan(self.paths, int(time.time()+1)*10**9,
                         m.safe.proc.snapshot(self.paths.proc), archived=True)
        self.assertEqual(len(rows), 1)
        file.write_bytes(b'xyz')
        with self.assertRaises(m.host.Unsafe):
            m.retire(self.paths, rows, self.sig, int(time.time()+1)*10**9, lambda *a:None, archived=True)
        self.assertTrue(self.output.exists())
        file.unlink(); file.symlink_to(self.output)
        self.assertEqual(m.run(self.paths, archived=True)['candidates'], 0)

    def test_pending_usage_or_duplicate_projection(self):
        _, row = self.archive_fixture()
        bound = archive.evidence()[(self.root.name, self.output.name)]
        bound.append(row)
        self.assertEqual(m.run(self.paths, archived=True)['candidates'], 0)
        bound.pop()
        p = self.root/'native-start-attempt.json'; p.write_bytes(b'{}'); p.chmod(0o600)
        self.assertEqual(m.run(self.paths, archived=True)['candidates'], 0)
        p.unlink()
        p = self.root/'scratch/.provider-usage'; p.mkdir(); (p/'pending.json').touch()
        self.assertEqual(m.run(self.paths, archived=True)['candidates'], 0)
        self.assertTrue(self.output.exists())

    def test_draft_only(self):
        self.bind_draft(); draft = self.root/'drafts/file'; draft.chmod(0o644)
        other = draft.with_name('other'); other.write_bytes(b'abc')
        plan = m.run(self.paths, drafts=True); self.assertEqual(plan['candidates'], 1)
        self.assertEqual(m.run(self.paths, plan['planSha256'], drafts=True)['removed'], 1)
        self.assertFalse(draft.exists()); self.assertTrue(other.exists()); self.assertTrue(self.copy.exists())
        self.assertEqual(self.output.read_bytes(), b'abc'); self.assertNotIn('/drafts/file', m.AUDIT.read_text())

    def test_draft_wrong_binding(self):
        self.bind_draft('different'); self.assertEqual(m.run(self.paths, drafts=True)['candidates'], 0)
        self.bind_draft(); (self.root/'drafts/file').write_bytes(b'xyz')
        self.assertEqual(m.run(self.paths, drafts=True)['candidates'], 0)

    def test_apply_only_copy_and_idempotent(self):
        files = {p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        plan = m.run(self.paths)
        self.assertEqual(plan['candidates'], 1)
        self.assertTrue(self.copy.exists())
        self.assertEqual(m.run(self.paths, plan['planSha256'])['removed'], 1)
        self.assertFalse(self.copy.exists())
        for p,data in files.items():
            if p != self.copy:
                self.assertEqual(p.read_bytes(), data)
        self.assertEqual(m.run(self.paths)['candidates'], 0)
        self.assertEqual([json.loads(line)['event'] for line in m.AUDIT.read_text().splitlines()], ['intent','removed'])

    def test_age_and_keep(self):
        with patch.object(m, 'AGE', 259200):
            self.assertEqual(m.run(self.paths)['candidates'], 0)
        (self.root/'.keep').touch()
        self.assertEqual(m.run(self.paths)['candidates'], 0)

    def test_busy(self):
        with self.output.open('rb'):
            self.assertEqual(m.run(self.paths)['candidates'], 0)

    def test_not_selected(self):
        self.bind('output_'+'1'*64)
        self.assertEqual(m.run(self.paths)['candidates'], 0)

    def test_modified_copy(self):
        self.copy.write_bytes(b'xyz')
        self.assertEqual(m.run(self.paths)['candidates'], 0)

    def test_wrong_digest(self):
        p = self.root/'receipt.json'
        p.write_bytes(m.canonical(dict(json.loads(p.read_text()), resultDigest='a'*64, manifestId='manifest_'+'a'*64)))
        self.assertEqual(m.run(self.paths)['candidates'], 0)

    def test_failure(self):
        (self.root/'cleanup-pending.json').touch()
        self.assertEqual(m.run(self.paths)['candidates'], 0)

    def test_links(self):
        other = self.root/'alias'
        os.link(str(self.copy), str(other))
        self.assertEqual(m.run(self.paths)['candidates'], 0)
        self.copy.unlink(); self.copy.symlink_to(other)
        self.assertEqual(m.run(self.paths)['candidates'], 0)

    def test_wrong_plan(self):
        with self.assertRaises(m.host.Unsafe):
            m.run(self.paths, '0'*64)
        self.assertTrue(self.copy.exists())

    def test_change_before_unlink(self):
        rows, _ = m.plan(self.paths, (time.time()+5)*10**9, m.safe.proc.Usage())
        def audit(event, row):
            self.output.write_bytes(b'xyz')
        with self.assertRaises(m.host.Unsafe):
            m.retire(self.paths, rows, self.sig, (time.time()+5)*10**9, audit)
        self.assertTrue(self.copy.exists())

    def test_lock(self):
        with self.paths.release_lock.open() as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            with self.assertRaises(BlockingIOError):
                m.run(self.paths)


if __name__ == '__main__':
    unittest.main()
