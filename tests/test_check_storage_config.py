"""Tests for skills/cloud-storage-review/scripts/check_storage_config.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("cloud-storage-review", "check_storage_config.py")


class CheckStorageConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "storage.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_hardened_bucket_passes(self) -> None:
        path = self.write(
            {
                "bucket": "logs",
                "acl": "private",
                "public_access_block": {
                    "block_public_acls": True,
                    "ignore_public_acls": True,
                    "block_public_policy": True,
                    "restrict_public_buckets": True,
                },
                "encryption": {"enabled": True, "algorithm": "AES256"},
                "versioning": {"status": "Enabled"},
                "logging": {"enabled": True},
            }
        )
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_public_bucket_policy_read_write(self) -> None:
        path = self.write(
            {
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": "*",
                        "Action": ["s3:GetObject", "s3:PutObject"],
                        "Resource": "arn:aws:s3:::bucket/*",
                    }
                ]
            }
        )
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"STORAGE-POLICY-PUBLIC-READ", "STORAGE-POLICY-PUBLIC-WRITE"})

    def test_iam_binding_acl_grants(self) -> None:
        path = self.write(
            {
                "bindings": [{"role": "roles/storage.objectViewer", "members": ["allUsers"]}],
                "Grants": [{"Grantee": {"URI": "http://acs.amazonaws.com/groups/global/AllUsers"}, "Permission": "READ"}],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"STORAGE-PUBLIC-IAM", "STORAGE-ACL-PUBLIC"})

    def test_pab_azure_encryption_versioning_logging(self) -> None:
        path = self.write(
            {
                "public_access_block": {"block_public_acls": False, "block_public_policy": True},
                "allowBlobPublicAccess": True,
                "supportsHttpsTrafficOnly": False,
                "encryption": False,
                "versioning": {"status": "Suspended"},
                "logging": False,
            }
        )
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "STORAGE-PAB-DISABLED",
                "STORAGE-PUBLIC-BLOB",
                "STORAGE-NO-HTTPS-ONLY",
                "STORAGE-NO-ENCRYPTION",
                "STORAGE-NO-VERSIONING",
                "STORAGE-NO-LOGGING",
            },
        )

    def test_invalid_json_returns_2(self) -> None:
        path = self.root / "bad.json"
        path.write_text("[", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--config", str(path)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
