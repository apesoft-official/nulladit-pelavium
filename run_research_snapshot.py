"""RESEARCH ONLY — NOT DEPLOYED. Execute a reviewed, pinned Python snapshot.

Use only in an externally isolated, credential-free research environment.
Git blob matching is not authentication or a sandbox for arbitrary code.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from verify_research_snapshot import verify


_CHILD = """\
import os, sys, unittest
sys.path.insert(0, os.getcwd())
suite = unittest.defaultTestLoader.discover('tests')
result = unittest.TextTestRunner(verbosity=2).run(suite)
print('Executed: %d; skipped: %d' % (result.testsRun, len(result.skipped)), flush=True)
sys.exit(0 if result.wasSuccessful() and result.testsRun > len(result.skipped) else 1)
"""


def run_snapshot(root, manifest, *, timeout=300):
    if type(timeout) is not int or not 1 <= timeout <= 300:
        raise ValueError('timeout must be an integer from 1 to 300 seconds')
    root = Path(root)
    verify(root, manifest)
    with tempfile.TemporaryDirectory(prefix='pelavium-reviewed-') as temp:
        copy = Path(temp) / 'snapshot'
        shutil.copytree(root, copy, symlinks=True)
        verify(copy, manifest)
        if not (copy / 'tests').is_dir():
            raise ValueError('snapshot contains no tests directory')
        # No inherited credentials or PYTHONPATH. This is not OS isolation.
        env = {k: os.environ[k] for k in ('SYSTEMROOT', 'WINDIR') if k in os.environ}
        return subprocess.run(
            [sys.executable, '-I', '-S', '-B', '-c', _CHILD],
            cwd=copy, env=env, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=timeout, check=False,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot')
    parser.add_argument('manifest')
    parser.add_argument('--timeout', type=int, default=300)
    args = parser.parse_args()
    try:
        with open(args.manifest, encoding='utf-8') as source:
            manifest = json.load(source)
        result = run_snapshot(args.snapshot, manifest, timeout=args.timeout)
    except subprocess.TimeoutExpired:
        print('Research regression timed out; no pass established', file=sys.stderr)
        return 124
    except (ValueError, OSError) as error:
        print(f'Research verification failed: {error}', file=sys.stderr)
        return 1
    print(result.stdout, end='')
    print(result.stderr, end='', file=sys.stderr)
    return 0 if result.returncode == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
