"""Tests for skills/crypto-secrets-review/scripts/check_secret_hygiene.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("crypto-secrets-review", "check_secret_hygiene.py")


class CheckSecretHygieneTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_clean_code_and_placeholders_pass(self) -> None:
        path = self.write(
            "app.py",
            'import os\nPASSWORD = os.environ["DB_PASSWORD"]\nAPI_KEY = "changeme"\nPASSWORD = "your-password-here"\n',
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_high_confidence_patterns_are_masked(self) -> None:
        aws_key = "AKIA" + "ABCDEFGHIJKLMNOP"
        github = "ghp_" + "A" * 36
        path = self.write(
            "leak.py",
            f'aws = "{aws_key}"\ngh = "{github}"\n'
            'url = "postgresql://admin:supersecretpw@db.example.test:5432/app"\n'
            '-----BEGIN RSA PRIVATE KEY-----\n',
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {"SECRETS-AWS-KEY", "SECRETS-GITHUB-TOKEN", "SECRETS-CONNSTRING", "SECRETS-PRIVATE-KEY"},
        )
        self.assertNotIn("supersecretpw", out)
        self.assertNotIn(aws_key, out)
        self.assertNotIn(github, out)

    def test_generic_assignment(self) -> None:
        path = self.write("settings.py", 'DB_PASSWORD = "hunter2hunter2"\n')
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        findings = json.loads(out)["findings"]
        self.assertEqual([item["rule"] for item in findings], ["SECRETS-GENERIC"])
        self.assertNotIn("hunter2hunter2", out)

    def test_env_ignore_hygiene(self) -> None:
        self.write("project/.env", "APP_MODE=dev\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(self.root / "project"), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("SECRETS-ENV-UNIGNORED", rules)
        self.write("project/.gitignore", ".env\n")
        self.write("project/.env.example", "APP_MODE=dev\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(self.root / "project"), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertNotIn("SECRETS-ENV-UNIGNORED", rules)

    def test_parent_gitignore_rule_is_inherited(self) -> None:
        self.write("parent/.gitignore", ".env\n")
        self.write("parent/project/sub/.env", "APP_MODE=dev\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(self.root / "parent/project/sub"), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertNotIn("SECRETS-ENV-UNIGNORED", rules)

    def test_nearer_gitignore_negation_overrides_parent(self) -> None:
        self.write("parent/.gitignore", ".env\n")
        self.write("parent/project/.gitignore", "!.env\n")
        self.write("parent/project/.env", "APP_MODE=dev\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(self.root / "parent/project"), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("SECRETS-ENV-UNIGNORED", rules)

    def test_anchored_and_recursive_gitignore_patterns(self) -> None:
        self.write("parent/.gitignore", "/.env\n")
        self.write("parent/project/.env", "APP_MODE=dev\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(self.root / "parent/project"), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("SECRETS-ENV-UNIGNORED", rules)

        self.write("parent/.gitignore", "**/.env\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(self.root / "parent/project"), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertNotIn("SECRETS-ENV-UNIGNORED", rules)

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--path", str(self.root / "nope")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
