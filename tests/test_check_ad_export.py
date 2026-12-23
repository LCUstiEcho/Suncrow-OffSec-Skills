"""Tests for skills/identity-ad-review/scripts/check_ad_export.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("identity-ad-review", "check_ad_export.py")


class CheckAdExportTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "ad.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_clean_export_passes(self) -> None:
        path = self.write(
            {
                "domain": "corp.example.test",
                "privileged_groups": [{"name": "Domain Admins", "members": ["alice"]}],
                "acl_edges": [{"source": "Domain Admins", "target": "File Server", "right": "GenericAll"}],
                "accounts": [{"name": "svc_app", "password_not_required": False, "trusted_for_delegation": False}],
                "delegations": [],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--export", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_dangerous_acl_edges(self) -> None:
        path = self.write(
            {
                "domain": "corp.example.test",
                "privileged_groups": [{"name": "Domain Admins", "members": ["alice"]}],
                "acl_edges": [
                    {"source": "Domain Users", "target": "Domain Admins", "right": "GenericAll"},
                    {"source": "helpdesk", "target": "File Server", "right": "WriteDacl"},
                    {"source": "svc_backup", "target": "corp.example.test", "right": "DCSync"},
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--export", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules.count("AD-ACL-DANGEROUS"), 2)
        self.assertEqual(rules.count("AD-ACL-DANGEROUS-OTHER"), 1)

    def test_delegation_and_account_flags(self) -> None:
        path = self.write(
            {
                "accounts": [
                    {"name": "svc_sql", "trusted_for_delegation": True, "password_not_required": True,
                     "pwd_never_expires": True, "rbcd_targets": ["sql01"]},
                    {"name": "svc_web"},
                ],
                "delegations": [
                    {"account": "svc_web", "type": "constrained"},
                    {"account": "svc_sql", "type": "unconstrained"},
                    {"account": "svc_other", "type": "rbcd"},
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--export", str(path), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "AD-UNCONSTRAINED-DELEGATION",
                "AD-RBCD",
                "AD-CONSTRAINED-DELEGATION",
                "AD-PASSWORD-NOT-REQUIRED",
                "AD-PWD-NEVER-EXPIRES",
            },
        )

    def test_invalid_json_returns_2(self) -> None:
        path = self.root / "bad.json"
        path.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--export", str(path)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
