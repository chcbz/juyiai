#!/usr/bin/python3
"""Isolated task TTL tests. Production task tree is never modified."""
import errno
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import stat
from types import SimpleNamespace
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


class TaskRootAccessTests(unittest.TestCase):
    def test_pinned_acl_only(self):
        valid = (m.TASK_ROOT_ACL, OSError(errno.ENODATA, 'no default ACL'))
        missing = OSError(errno.ENODATA, 'no ACL')
        for uid, gid, mode, acl, expected in (
            (0, 0, 0o1775, valid, True),
            (1000, 0, 0o1775, valid, False),
            (0, 1000, 0o1775, valid, False),
            (0, 0, 0o775, valid, False),
            (0, 0, 0o1777, valid, False),
            (0, 0, 0o1775, (b'other writer ACL',), False),
            (0, 0, 0o1775, (missing,), False),
            (0, 0, 0o1775, (m.TASK_ROOT_ACL, b'default ACL'), False),
        ):
            with self.subTest(uid=uid, gid=gid, mode=mode, acl=acl):
                info = SimpleNamespace(st_uid=uid, st_gid=gid, st_mode=stat.S_IFDIR | mode)
                with mock.patch.object(m.os, 'getxattr', side_effect=acl):
                    self.assertEqual(m.task_root_access_ok(42, info), expected)

    def test_exception_only_for_exact_final_component(self):
        safe = SimpleNamespace(st_uid=0, st_mode=0o755)
        writable = SimpleNamespace(st_uid=0, st_mode=0o1775)
        for path, metadata, allowed in (
            (m.TASK_ROOT, [safe, safe, writable], True),
            (m.TASK_ROOT, [safe, writable], False),
            (m.TASK_ROOT / 'child', [safe, safe, writable], False),
            (m.TASK_ROOT.with_name('other'), [safe, safe, writable], False),
        ):
            with self.subTest(path=path, metadata=metadata), \
                 mock.patch.object(m.os, 'open', return_value=42), \
                 mock.patch.object(m.os, 'close'), \
                 mock.patch.object(m.os, 'fstat', side_effect=metadata), \
                 mock.patch.object(m, 'task_root_access_ok', return_value=True) as check:
                if allowed:
                    self.assertEqual(m.open_physical(path, secure=True), 42)
                    check.assert_called_once()
                else:
                    with self.assertRaises(m.Unsafe):
                        m.open_physical(path, secure=True)
                    check.assert_not_called()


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

    def audited_unlink_fixture(self):
        p = self.file()
        backup = self.base / 'baks'
        backup.mkdir()
        a = backup / 'link-a'
        b = backup / 'link-b'
        os.link(p, a)
        os.link(p, b)
        def sig():
            s = p.stat()
            return [s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid,
                    s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
        before = sig()
        cutoff = max(m.stamp(s) for s in self.inv().values()) + 0.005
        time.sleep(0.025)
        a.unlink()
        middle = sig()
        time.sleep(0.025)
        b.unlink()
        after = sig()
        audit = backup / 'host-cleanup' / 'backup-24h'
        audit.mkdir(mode=0o700, parents=True)
        def line(path, old, new):
            return json.dumps(dict(event='removed', policy=m.BACKUP_POLICY, path=str(path),
                                   reclaimed=0, link_change=dict(before=old, after=new)))+'\n'
        for name, data in [('audit.previous.jsonl', line(a, before, middle)),
                           ('audit.jsonl', line(b, middle, after))]:
            f = audit / name
            f.write_text(data)
            f.chmod(0o600)
        return p, cutoff, audit, backup

    def load_fixture_receipts(self, cutoff, audit, backup):
        # Test tree sits under /tmp; bypass only the trusted ancestor check.
        with mock.patch.object(m, 'BACKUP_AUDIT', audit), mock.patch.object(m, 'BACKUP_ROOT', backup), \
             mock.patch.object(m, 'open_physical', side_effect=lambda p, **kw: os.open(p, m.DIR_FLAGS)):
            return m.backup_link_receipts(cutoff, time.time())

    def test_backup_unlink_chain_does_not_extend_task_age(self):
        p, cutoff, audit, backup = self.audited_unlink_fixture()
        receipts = self.load_fixture_receipts(cutoff, audit, backup)
        self.assertEqual(len(receipts), 1)
        self.assertGreater(m.stamp(p.stat()), cutoff)
        self.assertLess(m.task_stamp(p.stat(), receipts), cutoff)
        self.result['cutoff'] = cutoff
        m.delete_unit(self.fd, 'task', self.inv(), self.journal, self.result, set(), receipts=receipts)
        self.assertFalse(p.exists())

    def test_audited_unlink_followed_by_real_metadata_change_is_not_ignored(self):
        p, cutoff, audit, backup = self.audited_unlink_fixture()
        receipts = self.load_fixture_receipts(cutoff, audit, backup)
        p.chmod(0o600)
        self.assertEqual(m.task_stamp(p.stat(), receipts), m.stamp(p.stat()))
        self.result['cutoff'] = cutoff
        with self.assertRaises(m.Unsafe):
            m.delete_unit(self.fd, 'task', self.inv(), self.journal, self.result, set(), receipts=receipts)
        self.assertTrue(p.exists())

    def test_insecure_or_missing_receipt_cannot_make_task_due(self):
        p, cutoff, audit, backup = self.audited_unlink_fixture()
        (audit/'audit.jsonl').chmod(0o644)
        receipts = self.load_fixture_receipts(cutoff, audit, backup)
        self.assertGreater(m.task_stamp(p.stat(), receipts), cutoff)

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
