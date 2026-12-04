"""Original NULLADIT disposable regression-runner fixtures."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from run_research_snapshot import run_snapshot


class SnapshotRunnerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'tests').mkdir()

    def fixture(self, body):
        name = 'tests/test_fixture.py'
        data = body.encode('utf-8')
        (self.root / name).write_bytes(data)
        sha = hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()
        return [[name, sha, len(data)]]

    def test_success_uses_disposable_copy_and_clean_environment(self):
        manifest = self.fixture("""import os, unittest
from pathlib import Path
class T(unittest.TestCase):
    def test_ok(self):
        self.assertNotIn('PELAVIUM_FAKE_SECRET', os.environ)
        Path('test-output').write_text('synthetic')
""")
        with patch.dict(os.environ, {'PELAVIUM_FAKE_SECRET': 'synthetic-fixture'}):
            result = run_snapshot(self.root, manifest)
        self.assertEqual(result.returncode, 0)
        self.assertIn('Executed: 1; skipped: 0', result.stdout)
        self.assertFalse((self.root / 'test-output').exists())
        self.assertFalse(list(self.root.rglob('__pycache__')))

    def test_failed_assertion_is_not_pass(self):
        manifest = self.fixture('import unittest\nclass T(unittest.TestCase):\n    def test_fail(self): self.fail("fixture")\n')
        self.assertNotEqual(run_snapshot(self.root, manifest).returncode, 0)

    def test_zero_discovered_tests_is_not_pass(self):
        manifest = self.fixture('pass\n')
        result = run_snapshot(self.root, manifest)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Executed: 0; skipped: 0', result.stdout)

    def test_all_skipped_is_not_pass(self):
        manifest = self.fixture('import unittest\nclass T(unittest.TestCase):\n    @unittest.skip("fixture")\n    def test_skip(self): pass\n')
        result = run_snapshot(self.root, manifest)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Executed: 1; skipped: 1', result.stdout)

    def test_tampered_snapshot_never_launches(self):
        manifest = self.fixture('pass\n')
        (self.root / 'tests/test_fixture.py').write_text('exit()\n')
        with patch('run_research_snapshot.subprocess.run') as launch:
            with self.assertRaises(ValueError):
                run_snapshot(self.root, manifest)
            launch.assert_not_called()

    def test_timeout(self):
        manifest = self.fixture('import time\ntime.sleep(3)\n')
        with self.assertRaises(subprocess.TimeoutExpired):
            run_snapshot(self.root, manifest, timeout=1)

    def test_invalid_timeout(self):
        manifest = self.fixture('pass\n')
        for timeout in (0, 301, True, 1.0):
            with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                run_snapshot(self.root, manifest, timeout=timeout)
