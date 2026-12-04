"""Original NULLADIT synthetic fixtures for strict regression completeness."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from run_research_snapshot import run_snapshot


class RegressionCompletenessTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'tests').mkdir()

    def run_fixture(self, body, **kwargs):
        path = 'tests/test_fixture.py'
        data = ('import unittest\nclass T(unittest.TestCase):\n' + body).encode()
        (self.root / path).write_bytes(data)
        sha = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        return run_snapshot(self.root, [[path, sha, len(data)]], **kwargs)

    def test_partial_skip_is_failure(self):
        result = self.run_fixture('    def test_a(self): pass\n    @unittest.skip("fixture")\n    def test_b(self): pass\n')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Executed: 2; skipped: 1', result.stdout)

    def test_expected_failure_is_not_pass(self):
        result = self.run_fixture('    @unittest.expectedFailure\n    def test_a(self): self.fail("fixture")\n')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('expected failures: 1', result.stdout)

    def test_count_mismatch_fails_before_test_execution(self):
        result = self.run_fixture('    def test_a(self): self.fail("must not execute")\n', expected_tests=2)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Discovery count mismatch: expected 2; discovered 1', result.stdout)
        self.assertNotIn('must not execute', result.stderr)

    def test_exact_count_passes(self):
        result = self.run_fixture('    def test_a(self): pass\n    def test_b(self): pass\n', expected_tests=2)
        self.assertEqual(result.returncode, 0)
        self.assertIn('Executed: 2; skipped: 0; expected failures: 0; discovered: 2', result.stdout)

    def test_invalid_expected_count(self):
        for invalid in (True, 0, -1, 2.0, '2'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.run_fixture('    def test_a(self): pass\n', expected_tests=invalid)
