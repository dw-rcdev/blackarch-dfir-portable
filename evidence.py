"""Create and verify SHA-256 inventories of offline case copies."""

import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys


def inventory(root):
    entries = {}

    def visit(folder):
        for path in sorted(folder.iterdir()):
            mode = path.lstat().st_mode
            if stat.S_ISDIR(mode):
                visit(path)
            elif stat.S_ISREG(mode):
                digest = hashlib.sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                entries[path.relative_to(root).as_posix()] = digest.hexdigest()
            else:
                raise ValueError(f"Unsupported link or special file: {path!r}")

    visit(root)
    return {"version": 1, "sha256": entries}


def run(action, folder, manifest):
    if folder.is_symlink() or manifest.is_symlink():
        raise ValueError("Use direct paths, without endpoint symlinks")
    root = folder.resolve(strict=True)
    target = manifest.resolve()
    if target == root or root in target.parents:
        raise ValueError("Store the manifest outside the case directory")
    current = inventory(root)
    if action == "create":
        if not current["sha256"]:
            raise ValueError("Cannot baseline an empty case")
        data = json.dumps(current, indent=2, sort_keys=True) + "\n"
        with target.open("x", encoding="utf-8") as stream:
            stream.write(data)
        print("Created manifest for", len(current["sha256"]), "files")
        return 0

    if not target.is_file():
        raise ValueError("Expected a regular manifest file")
    expected = json.loads(target.read_text(encoding="utf-8"))
    if (not isinstance(expected, dict) or expected.get("version") != 1
            or not isinstance(expected.get("sha256"), dict) or not expected["sha256"]):
        raise ValueError("Invalid or unsupported manifest")
    before, after = expected["sha256"], current["sha256"]
    for name in sorted(before.keys() | after.keys()):
        if name not in after:
            print("MISSING", repr(name))
        elif name not in before:
            print("ADDED", repr(name))
        elif before[name] != after[name]:
            print("CHANGED", repr(name))
    if before != after:
        return 1
    print("Verified", len(after), "files")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["create", "verify"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        return run(args.action, args.folder, args.manifest)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
