#!/usr/bin/python3
"""Isolated task TTL tests. Production task tree is never modified."""
import importlib.util
import io
import os
from pathlib import Path
import socket
import tempfile
import time
import unittest
from unittest import mock

helper = Path(__file__).resolve().parents[1] / 'tasks_ttl_cleanup.py'
if not helper.exists():
    helper = Path('/usr/local/libexec/cyf/tasks_ttl_cleanup.py')
spec = importlib.util.spec_from_file_location('tasks_ttl', str(helper))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Journal:
    def __init__(self): self.events=[]
    def log(self, event): self.events.append(event)


class TTLTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='tasks-ttl-test-')
        self.base = Path(self.tmp.name)
        self.root = self.base / 'tasks'
        self.root.mkdir()
        self.patch = mock.patch.object(m, 'ROOT', self.root)
        self.patch.start()
        self.fd = os.open(str(self.root), m.DIR_FLAGS)
        # Newly created fixture ctimes are older than this simulated cutoff.
        self.cutoff = time.time() + 100
        self.result = dict(cutoff=self.cutoff, removed_files=0, removed_directories=0, unlinked_allocated_bytes=0)
        self.journal = Journal()

    def tearDown(self):
        os.close(self.fd)
        self.patch.stop()
        self.tmp.cleanup()

    def file(self, name='task/source.txt'):
        p=self.root/name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('fixture')
        return p

    def inv(self, name='task', blocked=None):
        return m.inventory(self.fd, name, blocked or set())

    def remove(self, name='task', rows=None):
        m.delete_unit(self.fd, name, rows or self.inv(name), self.journal, self.result, set())

    def test_whole_task_source_evidence_database_and_cache(self):
        for n in ['task/.git/config','task/db/test.ibd','task/node_modules/a/index.js','task/report.json']:
            self.file(n)
        self.remove()
        self.assertFalse((self.root/'task').exists())
        self.assertEqual(self.result['removed_files'],4)

    def test_unfinished_and_keep_do_not_pin(self):
        self.file('task/STATUS').write_text('running')
        self.file('task/.keep')
        self.remove()
        self.assertFalse((self.root/'task').exists())

    def test_open_file_does_not_pin(self):
        p=self.file()
        with p.open() as f:
            self.remove()
            self.assertEqual(f.read(),'fixture')
        self.assertFalse(p.exists())

    def test_symlink_target_untouched(self):
        target=self.base/'external'; target.write_text('outside')
        self.file(); (self.root/'task/link').symlink_to(target)
        self.remove()
        self.assertEqual(target.read_text(),'outside')

    def test_symlinked_task_unlinks_alias_only(self):
        external=self.base/'external'; external.mkdir(); (external/'x').write_text('outside')
        (self.root/'alias').symlink_to(external, target_is_directory=True)
        self.remove('alias')
        self.assertTrue((external/'x').exists())
        self.assertFalse(os.path.lexists(str(self.root/'alias')))

    def test_external_hardlink_not_modified(self):
        p=self.file(); external=self.base/'hardlink'; os.link(str(p),str(external))
        self.remove()
        self.assertEqual(external.read_text(),'fixture')
        self.assertEqual(self.result['unlinked_allocated_bytes'],0)

    def test_internal_hardlinks_both_removed(self):
        p=self.file(); os.link(str(p),str(p.with_name('alias')))
        self.remove()
        self.assertEqual(self.result['removed_files'],2)

    def test_latest_descendant_controls_age(self):
        p=self.file(); future=time.time()+200; os.utime(str(p),(future,future))
        with self.assertRaises(m.Unsafe):self.remove()
        self.assertTrue(p.exists())

    def test_recent_directory_controls_age(self):
        p=self.file(); future=time.time()+200; os.utime(str(p.parent),(future,future))
        with self.assertRaises(m.Unsafe):self.remove()

    def test_recent_ctime_not_backdated_mtime(self):
        p=self.file(); os.utime(str(p),(1,1))
        self.assertGreater(m.stamp(p.stat()),time.time()-10)

    def test_modified_after_plan_refused(self):
        p=self.file(); rows=self.inv(); p.write_text('new content')
        with self.assertRaises(m.Unsafe):self.remove(rows=rows)
        self.assertEqual(p.read_text(),'new content')

    def test_new_entry_after_plan_refused(self):
        self.file(); rows=self.inv(); self.file('task/new')
        with self.assertRaises(m.Unsafe):self.remove(rows=rows)
        self.assertTrue((self.root/'task/new').exists())

    def test_directory_to_symlink_swap_refused(self):
        self.file(); rows=self.inv(); (self.root/'task').rename(self.root/'moved')
        (self.root/'task').symlink_to(self.root/'moved')
        with self.assertRaises(m.Unsafe):self.remove(rows=rows)
        self.assertTrue((self.root/'moved/source.txt').exists())

    def test_mount_destination_excluded(self):
        self.file()
        with self.assertRaises(m.Unsafe):self.inv(blocked={str(self.root/'task')})

    def test_nested_mount_excludes_whole_unit(self):
        self.file()
        with self.assertRaises(m.Unsafe):self.inv(blocked={str(self.root/'task/db')})

    def test_bound_source_excluded(self):
        self.file('cyf-single-tenant-migration/db')
        with self.assertRaises(m.Unsafe):self.inv('cyf-single-tenant-migration',{str(self.root/'cyf-single-tenant-migration')})

    def test_collections_split_into_batches_and_keep_container(self):
        self.file('cyf-build/old/x'); self.file('cyf-build/new/x')
        names=list(m.unit_names(self.fd))
        self.assertEqual(names,['cyf-build/new','cyf-build/old'])
        self.remove('cyf-build/old')
        self.assertTrue((self.root/'cyf-build/new/x').exists())

    def test_management_document_not_a_task(self):
        self.file('AGENTS.md'); self.file()
        self.assertEqual(list(m.unit_names(self.fd)),['task'])

    def test_socket_and_fifo_can_be_retired_without_opening(self):
        self.file(); os.mkfifo(str(self.root/'task/fifo'))
        sock=socket.socket(socket.AF_UNIX)
        try:
            sock.bind(str(self.root/'task/socket')); self.remove()
        finally:sock.close()
        self.assertFalse((self.root/'task').exists())

    def test_audit_intent_before_removal(self):
        self.file(); self.remove()
        self.assertEqual([e['event'] for e in self.journal.events],['delete-intent','removed-unit'])

    def test_audit_failure_prevents_delete(self):
        p=self.file()
        self.journal.log=mock.Mock(side_effect=OSError('disk full'))
        with self.assertRaises(OSError):self.remove()
        self.assertTrue(p.exists())

    def test_no_follow_ancestor(self):
        (self.base/'alias').symlink_to(self.root)
        with self.assertRaises(OSError):m.open_physical(self.base/'alias')

    def test_lock_busy_defers_and_original_lock_unchanged(self):
        p=self.base/'lock'; p.write_text('original')
        with mock.patch.object(m,'LOCKS',(str(p),)):
            with m.acquire_locks():
                with self.assertRaises(BlockingIOError):
                    with m.acquire_locks():pass
        self.assertEqual(p.read_text(),'original')

    def test_bind_parser_reads_sources_and_destinations(self):
        lines='10 1 8:1 /home/isp/tasks/task /var/lib/test rw - ext4 /dev/x rw\n'
        with mock.patch.object(m,'ROOT',Path('/home/isp/tasks')):
            with mock.patch('builtins.open',side_effect=lambda *a,**k:io.StringIO(lines)):
                self.assertIn('/home/isp/tasks/task',m.boundaries())

    def run_fixture(self, mode):
        with mock.patch.object(m,'acquire_locks'), mock.patch.object(m,'boundaries',return_value=set()):
            with mock.patch.object(m,'open_physical',side_effect=lambda *a,**k:os.dup(self.fd)):
                with mock.patch.object(m.time,'time',return_value=time.time()+m.KEEP_SECONDS+100):
                    with mock.patch.object(m,'Journal') as journal:
                        journal.return_value.__enter__.return_value=self.journal
                        return m.run(mode)

    def test_plan_is_read_only(self):
        p=self.file()
        result=self.run_fixture('plan')
        self.assertEqual(len(result['candidates']),1)
        self.assertTrue(p.exists())
        self.assertEqual(result['removed_files'],0)

    def test_clean_end_to_end_unfinished_old_task(self):
        self.file('task/unfinished')
        result=self.run_fixture('clean')
        self.assertEqual(result['removed_units'],[str(self.root/'task')])
        self.assertFalse((self.root/'task').exists())
        self.assertEqual(result['errors'],[])

    def test_end_to_end_recent_batch_retained(self):
        p=self.file('cyf-build/recent/x')
        future=time.time()+1000
        os.utime(str(p),(future,future))
        result=self.run_fixture('clean')
        self.assertEqual(result['removed_units'],[])
        self.assertTrue(p.exists())

    def test_real_journal_metadata_and_rotation(self):
        audit=self.base/'audit'
        real=m.open_physical
        with mock.patch.object(m,'AUDIT',audit), mock.patch.object(m,'open_physical',side_effect=lambda path,**kw:real(path)):
            with m.Journal() as j:j.log(dict(event='fixture'))
            self.assertIn('fixture',(audit/'audit.jsonl').read_text())
            with (audit/'audit.jsonl').open('ab') as f:f.truncate(16*1024*1024)
            with m.Journal() as j:j.log(dict(event='next'))
            self.assertTrue((audit/'audit.previous.jsonl').exists())
            self.assertIn('next',(audit/'audit.jsonl').read_text())

    def test_cross_unit_own_unlink_does_not_invalidate_old_plan(self):
        a=self.file('a/x'); b=self.file('b/placeholder'); b.unlink(); os.link(str(a),str(self.root/'b/x'))
        ra=self.inv('a'); rb=self.inv('b'); own={}
        self.result['cutoff']=max(m.stamp(st) for st in list(ra.values())+list(rb.values()))+0.001
        time.sleep(0.02)
        m.delete_unit(self.fd,'a',ra,self.journal,self.result,set(),own)
        m.delete_unit(self.fd,'b',rb,self.journal,self.result,set(),own)
        self.assertFalse((self.root/'a').exists())
        self.assertFalse((self.root/'b').exists())

    def test_cross_unit_real_write_still_invalidates_plan(self):
        a=self.file('a/x'); self.file('b/placeholder').unlink(); os.link(str(a),str(self.root/'b/x'))
        ra=self.inv('a'); rb=self.inv('b'); own={}
        self.result['cutoff']=max(m.stamp(st) for st in list(ra.values())+list(rb.values()))+0.001
        time.sleep(0.02)
        m.delete_unit(self.fd,'a',ra,self.journal,self.result,set(),own)
        (self.root/'b/x').write_text('new content')
        with self.assertRaises(m.Unsafe):
            m.delete_unit(self.fd,'b',rb,self.journal,self.result,set(),own)
        self.assertEqual((self.root/'b/x').read_text(),'new content')

if __name__=='__main__':unittest.main()
