import contextlib
import hashlib
import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build_finish as m


class Finish(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        state = root/'state'
        self.queue = state/'build-finish'
        self.queue.mkdir(parents=True)
        tasks = root/'tasks'
        batch = tasks/'cyf-fixture'/'w1'
        batch.mkdir(parents=True)
        self.package = batch/'web.tgz'
        self.dist = batch/'dist'
        self.dist.mkdir()
        (self.dist/'index.html').write_bytes(b'test')
        src = dict(commit='1'*40,tree='2'*40)
        manifest = dict(source=src,files={'index.html':dict(size=4,sha256=hashlib.sha256(b'test').hexdigest())})
        data = json.dumps(manifest).encode()
        with tarfile.open(str(self.package),'w:gz') as archive:
            info = tarfile.TarInfo('cyf-local-build.json')
            info.size = len(data)
            archive.addfile(info,io.BytesIO(data))
        self.sha = hashlib.sha256(self.package.read_bytes()).hexdigest()
        outer = dict(path=str(self.package),sha256=self.sha)
        (batch/'result.json').write_text(json.dumps(dict(status='BUILT',sourceUnchanged=True,source=src,artifact=outer)))
        (batch/'transport.json').write_text(json.dumps(dict(format='cyf-local-remote-build-transport-v1',sourceKind='LOCAL',sources=dict(web=src))))
        self.record = state/'current.json'
        self.record.write_text(json.dumps(dict(source_kind='LOCAL',package=outer)))
        self.pins = set()
        for p in [patch.object(m,'STATE',self.queue),patch.multiple(m.P,state=state,artifact_records={'web':self.record}),
                  patch.multiple(m.tasks,ROOT=tasks,acquire_locks=contextlib.ExitStack),
                  patch.object(m.safe,'artifact_record',side_effect=lambda *_:(self.pins,m.safe.signature(self.record.stat()))),
                  patch.object(m.safe.proc,'snapshot',return_value=None),patch.object(m.safe,'used',return_value=False)]:
            p.start();self.addCleanup(p.stop)

    def test_nested_final_only(self):
        root = self.package.parents[1]
        self.assertEqual(m.scope(root/'final'/'w1'/'web.tgz'),'web')
        with self.assertRaises(m.safe.Unsafe):m.scope(root/'other'/'w1'/'web.tgz')

    def test_supersession(self):
        m.observe('web');m.observe('web')
        self.assertTrue(self.package.exists())
        self.record.write_text(json.dumps(dict(source_kind='LOCAL',package=dict(path='/elsewhere',sha256='a'*64))))
        m.observe('web');m.observe('web')
        self.assertFalse(self.package.exists() or self.dist.exists())
        self.assertTrue((self.package.parent/'result.json').exists())
        self.assertTrue((self.queue/(self.sha+'.removed.json')).exists())

    def test_busy_retries_after_unlock(self):
        m.register_finished(self.package,self.sha)
        self.record.write_text(json.dumps(dict(source_kind='LOCAL',package=dict(path='/elsewhere',sha256='a'*64))))
        with patch.object(m.tasks,'acquire_locks',side_effect=BlockingIOError()),self.assertRaises(BlockingIOError):
            m.observe('web')
        self.assertTrue(self.package.exists())
        m.observe('web')
        self.assertFalse(self.package.exists())

    def test_rollback_pin_delays_owner_finish(self):
        self.pins.add(self.sha)
        m.register_finished(self.package,self.sha)
        self.record.write_text(json.dumps(dict(source_kind='LOCAL',package=dict(path='/elsewhere',sha256='a'*64))))
        m.observe('web')
        self.assertTrue(self.package.exists())
        self.pins.clear()
        m.observe('web')
        self.assertFalse(self.package.exists())

    def test_extra_file(self):
        (self.dist/'other').touch()
        with self.assertRaises(m.safe.Unsafe):m.finish(self.package,self.sha,True)
        self.assertTrue(self.package.exists())

    def test_wrong_digest(self):
        with self.assertRaises(m.safe.Unsafe):m.finish(self.package,'a'*64,True)

    def test_pin(self):
        self.pins.add(self.sha)
        with self.assertRaises(m.safe.Unsafe):m.finish(self.package,self.sha,True)

    def test_occupied(self):
        with patch.object(m.safe,'used',return_value=True),self.assertRaises(m.safe.Unsafe):m.finish(self.package,self.sha,True)

    def test_changed(self):
        self.package.write_bytes(b'changed')
        with self.assertRaises(m.safe.Unsafe):m.finish(self.package,self.sha,True)

    def test_keep(self):
        (self.package.parent/'.keep').touch()
        with self.assertRaises(m.safe.Unsafe):m.finish(self.package,self.sha,True)

    def test_retry_only_busy_component(self):
        with patch.object(m,'observe',side_effect=[BlockingIOError(),None,None]) as observe, patch.object(m.time,'sleep') as sleep:
            m.observe_event()
        self.assertEqual([c[0][0] for c in observe.call_args_list], ['api','web','api'])
        sleep.assert_called_once_with(3)

    def test_busy_bounded(self):
        with patch.object(m,'observe',side_effect=BlockingIOError()), patch.object(m.time,'sleep') as sleep:
            with self.assertRaises(BlockingIOError):m.observe_event()
        self.assertEqual(sleep.call_count,6)

    def test_unexpected_error_not_retried(self):
        with patch.object(m,'observe',side_effect=RuntimeError()), patch.object(m.time,'sleep') as sleep:
            with self.assertRaises(RuntimeError):m.observe_event()
        sleep.assert_not_called()

    def test_plan(self):
        m.finish(self.package,self.sha,False)
        self.assertTrue(self.package.exists())
        self.assertFalse(list(self.queue.iterdir()))

if __name__ == '__main__':unittest.main()
