import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CaseTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "case"
        self.root.mkdir()
        self.file = self.root / "a"
        self.file.write_bytes(b"abc")
        self.manifest = self.root.parent / "inventory.json"

    def check(self, action, status=0):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).parents[1] / "evidence.py"),
             action, str(self.root), str(self.manifest)],
            capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stdout

    def test_round_trip(self):
        self.check("create")
        self.assertEqual(json.loads(self.manifest.read_text())["sha256"]["a"],
                         hashlib.sha256(b"abc").hexdigest())
        self.check("verify")
        self.check("create", 2)

    def test_changes(self):
        nested = self.root / "nested"
        nested.mkdir()
        lost = nested / "lost"
        lost.touch()
        self.check("create")
        lost.unlink()
        self.file.write_bytes(b"xyz")
        (self.root / "new").touch()
        self.assertEqual(self.check("verify", 1).splitlines(),
                         ["CHANGED 'a'", "MISSING 'nested/lost'", "ADDED 'new'"])

    def test_manifest_inside_case(self):
        self.manifest = self.root / "bad"
        self.check("create", 2)
        self.assertFalse(self.manifest.exists())

    def test_link(self):
        (self.root / "link").symlink_to(self.file)
        self.check("create", 2)

    def test_empty_case(self):
        self.file.unlink()
        self.check("create", 2)

    def test_invalid_manifest(self):
        self.manifest.write_text("[]")
        self.check("verify", 2)
