"""Original NULLADIT synthetic verification-tool regression tests."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from verify_research_snapshot import verify


class SnapshotVerificationTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = b'print(1)\n'
        self.file = self.root / 'sample.py'
        self.file.write_bytes(self.data)
        sha = hashlib.sha1(b'blob 9\0' + self.data).hexdigest()
        self.manifest = [['sample.py', sha, 9]]

    def test_exact_snapshot(self):
        self.assertEqual(verify(self.root, self.manifest), 1)

    def test_changed_bytes_same_size(self):
        self.file.write_bytes(b'print(2)\n')
        with self.assertRaises(ValueError):
            verify(self.root, self.manifest)

    def test_missing_file(self):
        self.file.unlink()
        with self.assertRaises(ValueError):
            verify(self.root, self.manifest)

    def test_extra_file(self):
        (self.root / 'unexpected.py').write_bytes(b'')
        with self.assertRaises(ValueError):
            verify(self.root, self.manifest)

    def test_symlink(self):
        self.file.unlink()
        self.file.symlink_to('missing.py')
        with self.assertRaises(ValueError):
            verify(self.root, self.manifest)

    def test_duplicate_and_traversal(self):
        for manifest in (self.manifest * 2, [['../sample.py', self.manifest[0][1], 9]], []):
            with self.subTest(manifest=manifest), self.assertRaises(ValueError):
                verify(self.root, manifest)
