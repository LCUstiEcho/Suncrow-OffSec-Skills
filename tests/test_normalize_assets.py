"""Tests for skills/recon-asset-intake/scripts/normalize_assets.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("recon-asset-intake", "normalize_assets.py")


class NormalizeAssetsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_normalises_and_deduplicates(self) -> None:
        path = self.write(
            "assets.txt",
            "# comment\nExample.COM\nexample.com\nhttps://Example.com/login?x=1#frag\n10.0.0.5\n10.0.0.9/24\n*.Sub.Example.com\n",
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        values = {asset["value"] for asset in payload["assets"]}
        self.assertEqual(
            values,
            {"example.com", "https://example.com/login?x=1", "10.0.0.5", "10.0.0.0/24", "*.sub.example.com"},
        )
        self.assertEqual(payload["summary"]["duplicates"], 1)

    def test_scope_in_and_out(self) -> None:
        assets = self.write("assets.txt", "example.com\napi.example.com\nevil.test\n10.0.0.7\n")
        scope = self.write("scope.txt", "example.com\n10.0.0.0/24\n")
        code, out, _ = run_checker(CHECKER, ["--input", str(assets), "--scope", str(scope), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        scopes = {asset["value"]: asset["scope"] for asset in payload["assets"]}
        self.assertEqual(scopes["example.com"], "in")
        self.assertEqual(scopes["api.example.com"], "in")
        self.assertEqual(scopes["10.0.0.7"], "in")
        self.assertEqual(scopes["evil.test"], "out")
        self.assertTrue(any(item["rule"] == "REC-OUT-OF-SCOPE" for item in payload["findings"]))

    def test_wildcard_scope_semantics(self) -> None:
        assets = self.write("assets.txt", "example.com\napi.example.com\n")
        scope = self.write("scope.txt", "*.example.com\n")
        code, out, _ = run_checker(CHECKER, ["--input", str(assets), "--scope", str(scope), "--json"])
        self.assertEqual(code, 0)
        scopes = {asset["value"]: asset["scope"] for asset in json.loads(out)["assets"]}
        self.assertEqual(scopes["example.com"], "out")
        self.assertEqual(scopes["api.example.com"], "in")

    def test_credentials_and_invalid(self) -> None:
        path = self.write("assets.txt", "https://user:secret@example.com/path\nnot a host!!\n")
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        rules = {item["rule"] for item in payload["findings"]}
        self.assertEqual(rules, {"REC-CREDENTIALS", "REC-INVALID"})
        self.assertNotIn("secret", json.dumps(payload["assets"]))

    def test_fail_on_high_returns_1(self) -> None:
        path = self.write("assets.txt", "https://user:secret@example.com/path\n")
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "high"])
        self.assertEqual(code, 1)

    def test_json_input_and_missing_file(self) -> None:
        path = self.write("assets.json", json.dumps({"assets": [{"host": "a.example.com"}, "1.1.1.1"]}))
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["unique"], 2)
        code, _, _ = run_checker(CHECKER, ["--input", str(self.root / "missing.txt")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
