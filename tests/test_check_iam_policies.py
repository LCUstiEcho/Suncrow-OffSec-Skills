"""Tests for skills/cloud-iam-review/scripts/check_iam_policies.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("cloud-iam-review", "check_iam_policies.py")


class CheckIamPoliciesTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "policy.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_least_privilege_policy_passes(self) -> None:
        path = self.write(
            {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Action": ["s3:GetObject"],
                        "Resource": "arn:aws:s3:::reports/app/*",
                        "Condition": {"Bool": {"aws:SecureTransport": "true"}},
                    }
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--policy", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_admin_combo_and_service_wildcard(self) -> None:
        path = self.write(
            {
                "Statement": [
                    {"Effect": "Allow", "Action": "*", "Resource": "*"},
                    {"Effect": "Allow", "Action": "s3:*", "Resource": "arn:aws:s3:::bucket/*"},
                    {"Effect": "Allow", "Action": ["iam:PassRole"], "Resource": "arn:aws:iam::123456789012:role/x"},
                ]
            }
        )
        code, out, _ = run_checker(CHECKER, ["--policy", str(path), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("IAM-ADMIN-COMBO", rules)
        self.assertIn("IAM-SERVICE-WILDCARD", rules)
        self.assertIn("IAM-PASSROLE", rules)
        self.assertIn("IAM-WILDCARD-NO-CONDITION", rules)
        self.assertEqual(code, 0)

    def test_trust_policy_wildcard_and_cross_account(self) -> None:
        path = self.write(
            {
                "AssumeRolePolicyDocument": {
                    "Statement": [
                        {"Effect": "Allow", "Principal": "*", "Action": "sts:AssumeRole"},
                        {"Effect": "Allow", "Principal": {"AWS": "arn:aws:iam::999999999999:root"},
                         "Action": "sts:AssumeRole"},
                    ]
                }
            }
        )
        code, out, _ = run_checker(
            CHECKER, ["--policy", str(path), "--account-id", "123456789012", "--json", "--fail-on", "high"]
        )
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("IAM-TRUST-WILDCARD", rules)
        self.assertIn("IAM-TRUST-CROSS-ACCOUNT", rules)

    def test_inverted_and_string_policy_document(self) -> None:
        embedded = json.dumps(
            {"Statement": {"Effect": "Allow", "NotAction": "iam:*", "NotResource": "*", "Resource": "x"}}
        )
        path = self.write({"Role": {"Policies": [{"PolicyDocument": embedded}]}})
        code, out, _ = run_checker(CHECKER, ["--policy", str(path), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("IAM-NOTACTION", rules)
        self.assertIn("IAM-NOTRESOURCE", rules)

    def test_non_policy_json_and_broken_json_return_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--policy", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no Statement", out)
        bad = self.root / "bad.json"
        bad.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--policy", str(bad)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
