import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from runtime_release_scope import code_only_scope


class ReleaseScopeTest(unittest.TestCase):
    def test_pins_and_full_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp, name) for name in ('old', 'new')]
            review = dict(mode='code-only', previous='a'*40, candidate='b'*40,
                          changed=['runtime/code.mjs'], stateWritesByInstaller=False)
            for p, key in zip(paths, ('beforeSha256', 'afterSha256')):
                p.write_text(json.dumps([dict(path='runtime/code.mjs', type='file', sha256=p.name)]))
                review[key] = hashlib.sha256(p.read_bytes()).hexdigest()
            def check(**changes):
                return code_only_scope('a'*40, 'b'*40, *paths, {**review, **changes})
            self.assertFalse(check()['stateArchiveCreated'])
            for change in [dict(previous='c'*40), dict(candidate='c'*40), dict(changed=[]),
                           dict(stateWritesByInstaller=True), dict(mode='migration'), dict(beforeSha256='')]:
                with self.assertRaises(ValueError):
                    check(**change)
            paths[1].write_text('[]')
            with self.assertRaises(ValueError):
                check()

    def test_history_restore_and_current_pin(self):
        import subprocess
        from runtime_release_scope import backup_release_records
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp, 'records'); src.mkdir()
            batch = Path(tmp, 'backup'); batch.mkdir()
            pin = src / 'version.manifest.json'; pin.write_text('current')
            (src / 'current.json').write_text(json.dumps(dict(artifactManifestPath=str(pin))))
            (src / 'current.manifest.json').write_text('current')
            old = src / '-old.manifest.json'; old.write_text('history' * 5000)
            (src / 'sub').mkdir(); (src / 'sub/extra').write_text('extra')
            info = backup_release_records(src, batch)
            dest = batch / 'release-records'
            self.assertEqual(info['count'], 1)
            self.assertFalse((dest / old.name).exists())
            self.assertEqual((dest / pin.name).read_text(), 'current')
            subprocess.run(['tar', '-xzf', batch / info['path'], '-C', dest], check=True)
            for path in src.rglob('*'):
                if path.is_file():
                    copy = dest / path.relative_to(src)
                    self.assertEqual(copy.read_bytes(), path.read_bytes())
                    self.assertFalse(copy.samefile(path))
            pin.write_text('mismatch')
            with self.assertRaisesRegex(ValueError, 'PIN_CHANGED'):
                backup_release_records(src, batch)
            old.unlink(); old.symlink_to(pin)
            with self.assertRaisesRegex(ValueError, 'UNSAFE'):
                backup_release_records(src, batch)
