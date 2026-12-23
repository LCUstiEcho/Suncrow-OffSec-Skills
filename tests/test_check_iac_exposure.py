"""Tests for skills/cloud-iac-review/scripts/check_iac_exposure.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("cloud-iac-review", "check_iac_exposure.py")


class CheckIacExposureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_hardened_template_passes(self) -> None:
        path = self.root / "main.tf"
        path.write_text(
            'resource "aws_security_group" "web" {\n'
            '  ingress {\n    cidr_blocks = ["10.0.0.0/8"]\n    from_port = 443\n    to_port = 443\n  }\n'
            "}\n"
            'resource "aws_db_instance" "db" {\n  storage_encrypted = true\n  publicly_accessible = false\n  acl = "private"\n}\n'
            'resource "docker_container" "app" {\n  image = "nginx:1.25.3"\n  privileged = false\n}\n',
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--iac", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_open_cidr_with_admin_port(self) -> None:
        path = self.root / "bad.tf"
        path.write_text(
            'resource "aws_security_group" "ssh" {\n'
            '  ingress {\n    cidr_blocks = ["0.0.0.0/0"]\n    from_port = 22\n    to_port = 22\n  }\n}\n',
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--iac", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"IAC-OPEN-CIDR", "IAC-OPEN-ADMIN-PORT"})

    def test_exposure_and_iam_rules(self) -> None:
        path = self.root / "main.tf"
        path.write_text(
            'acl = "public-read"\n'
            "publicly_accessible = true\n"
            "storage_encrypted = false\n"
            'Action = "*"\n'
            'Resource = "*"\n'
            "privileged = true\n"
            'image = "redis"\n'
            'image = "nginx:latest"\n',
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--iac", str(path), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "IAC-PUBLIC-ACL",
                "IAC-PUBLICLY-ACCESSIBLE",
                "IAC-UNENCRYPTED",
                "IAC-WILDCARD-ACTION",
                "IAC-WILDCARD-RESOURCE",
                "IAC-PRIVILEGED",
                "IAC-UNPINNED-IMAGE",
                "IAC-LATEST-TAG",
            },
        )

    def test_comments_and_digest_are_ignored(self) -> None:
        path = self.root / "main.tf"
        path.write_text(
            '# cidr_blocks = ["0.0.0.0/0"]\n'
            '  image = "nginx@sha256:0123456789abcdef"\n',
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--iac", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_directory_scan_and_missing_path(self) -> None:
        (self.root / "sub").mkdir()
        (self.root / "sub" / "template.yaml").write_text('acl: "public-read"\n', encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--iac", str(self.root), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 1)
        code, _, _ = run_checker(CHECKER, ["--iac", str(self.root / "nope")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
