import hashlib
import io
from pathlib import Path
import sys
import unittest
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cold_archive_restore as store


class Recovery(unittest.TestCase):
    def setUp(self):
        key = AESGCM.generate_key(256)
        self.raw = b'first block and final block'
        digest = hashlib.sha256(self.raw).hexdigest()
        self.enc = AESGCM(key).encrypt(bytes(12), self.raw, digest.encode())
        self.meta = dict(sha=digest, key=key.hex(), size=len(self.raw),
                         encrypted=hashlib.sha256(self.enc).hexdigest())

    def test_restore(self):
        output = io.BytesIO()
        store.decrypt(self.meta, io.BytesIO(self.enc), output)
        self.assertEqual(self.raw, output.getvalue())

    def test_tamper_or_truncation(self):
        for data in (self.enc[:-1], self.enc + b'X', bytes(len(self.enc))):
            with self.assertRaises((InvalidTag, ValueError)):
                store.decrypt(self.meta, io.BytesIO(data), None)

    def test_wrong_receipt(self):
        with self.assertRaises(ValueError):
            store.decrypt(dict(self.meta, encrypted='0'*64), io.BytesIO(self.enc), None)
