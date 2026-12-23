"""Tests for skills/web-file-access-review/scripts/check_path_join.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("web-file-access-review", "check_path_join.py")

SAFE = """\
import os
from flask import request, send_file, abort

def download():
    name = os.path.basename(request.args["file"])
    path = os.path.join(BASE_DIR, name)
    real = os.path.realpath(path)
    if not real.startswith(os.path.realpath(BASE_DIR) + os.sep):
        abort(403)
    return send_file(real)
"""

UNSAFE = """\
def read():
    path = os.path.join(UPLOAD_DIR, request.args["name"])
    return open(request.args["file"]).read()

def unzip(archive, dest):
    archive.extractall(dest)

def clean(name):
    return name.replace("../", "")
"""


class CheckPathJoinTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_safe_handler_passes(self) -> None:
        path = self.write("views.py", SAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_handler_hits_rules(self) -> None:
        path = self.write("views.py", UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"FA-PATH-JOIN-INPUT", "FA-OPEN-INPUT", "FA-EXTRACTALL", "FA-WEAK-STRIP"})

    def test_extract_with_filter_passes(self) -> None:
        path = self.write("unzip.py", "archive.extractall(dest, filter='data')\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_json_body_file_input_is_flagged(self) -> None:
        path = self.write("views.py", 'return open(request.get_json()["file"]).read()\n')
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"FA-OPEN-INPUT"})

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--path", str(self.root / "nope.py")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
