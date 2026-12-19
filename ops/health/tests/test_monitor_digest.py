import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.geteuid() == 0, 'root-owned fixture required')
class MonitorDigestTests(unittest.TestCase):
    def test_cache_identity_and_expiry(self):
        kit = Path(__file__).resolve().parents[2]/'ci/aliyun-flow/host/cyf-api-kit'
        code = kit.read_text().split("<<'PYMONITOR'\n")[1].split('\nPYMONITOR')[0]
        with tempfile.TemporaryDirectory() as root:
            jar = Path(root)/'fixture.jar'
            cache = Path(root)/'monitor-sha256.json'
            def read(pid='1'):
                return subprocess.check_output(['/usr/bin/python3','-IB','-c',code,str(jar),root,pid,'3'],
                                               stderr=subprocess.DEVNULL).decode().strip()
            jar.write_bytes(b'abc')
            self.assertEqual(read(),hashlib.sha256(b'abc').hexdigest())
            first = cache.read_bytes()
            read()
            self.assertEqual(first,cache.read_bytes())
            mtime = jar.stat().st_mtime_ns
            jar.write_bytes(b'def')
            os.utime(str(jar),ns=(mtime,mtime))
            self.assertEqual(read(),hashlib.sha256(b'def').hexdigest())
            read('2')
            row = json.loads(cache.read_text())
            self.assertEqual(row['key'][0],'2')
            row.update(at=-9999,sha='0'*64)
            cache.write_text(json.dumps(row))
            self.assertEqual(read('2'),hashlib.sha256(b'def').hexdigest())
            cache.write_text('invalid')
            self.assertEqual(read(),hashlib.sha256(b'def').hexdigest())
            jar.chmod(0o666)
            with self.assertRaises(subprocess.CalledProcessError):read()
            jar.unlink()
            jar.symlink_to(cache)
            with self.assertRaises(subprocess.CalledProcessError):read()
