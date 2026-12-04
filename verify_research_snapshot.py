"""RESEARCH ONLY. Check a disposable source snapshot; never execute it."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re


def verify(root, manifest):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("snapshot must be a real directory")
    expected = {}
    for entry in manifest:
        name, sha, size = entry
        path = PurePosixPath(name)
        if (path.is_absolute() or path.as_posix() != name or not path.parts
                or '..' in path.parts or '\\' in name or name in expected
                or not re.fullmatch(r'[0-9a-f]{40}', sha)
                or type(size) is not int or size < 0):
            raise ValueError("invalid manifest entry")
        expected[name] = (sha, size)
    if not expected:
        raise ValueError("empty manifest")
    actual = set()
    for path in root.rglob('*'):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("nonregular snapshot entry")
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
    if actual != set(expected):
        raise ValueError("snapshot file set differs from manifest")
    for name, (sha, size) in expected.items():
        data = (root / name).read_bytes()
        # SHA-1 is only the repository's existing Git blob identifier.
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()
        if len(data) != size or blob != sha:
            raise ValueError("snapshot byte mismatch: " + name)
    return len(expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot')
    parser.add_argument('manifest')
    args = parser.parse_args()
    with open(args.manifest, encoding='utf-8') as source:
        manifest = json.load(source)
    print(f'{verify(args.snapshot, manifest)} pinned files matched; no tests executed')


if __name__ == '__main__':
    main()
