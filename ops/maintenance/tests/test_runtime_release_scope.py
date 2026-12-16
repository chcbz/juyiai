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
