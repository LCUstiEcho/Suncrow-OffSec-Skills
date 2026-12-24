"""Tests for skills/container-registry-review/scripts/check_registry_posture.py."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("container-registry-review", "check_registry_posture.py")

SAFE_POSTURE = {
    "registry": "harbor.example",
    "type": "harbor",
    "environment": "production",
    "transport": {"tls": True, "tls_min_version": "1.2", "public_endpoint": True},
    "authentication": {
        "anonymous_pull": False,
        "anonymous_push": False,
        "sso": True,
        "mfa": True,
        "default_admin_enabled": False,
        "default_admin_password_changed": True,
        "robot_account_expiry": True,
    },
    "authorization": {
        "project_rbac": True,
        "public_projects": [],
        "push_requires_auth": True,
        "robot_accounts": [
            {"name": "ci-push", "role": "push", "scope": "repo:team/app", "has_expiry": True}
        ],
    },
    "content_trust": {
        "signature_verification": True,
        "block_unsigned": True,
        "immutable_tags": True,
        "sbom_attestation": True,
    },
    "scanning": {"vulnerability_scanning": True, "scan_on_push": True, "block_severity": "high"},
    "retention": {"retention_policy": True, "garbage_collection_enabled": True},
    "operations": {
        "audit_logging": True,
        "audit_log_remote": True,
        "management_ui_public": False,
        "admin_api_public": False,
        "deletion_protection": True,
        "replication_tls": True,
        "replication_filtered": True,
        "webhook_tls": True,
    },
}


def posture_copy() -> dict:
    return copy.deepcopy(SAFE_POSTURE)


class CheckRegistryPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "registry.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_hardened_posture_passes(self) -> None:
        code, rules, payload = self.rules_for(posture_copy())
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_anonymous_pull_push_and_unauthenticated_push(self) -> None:
        posture = posture_copy()
        posture["authentication"]["anonymous_pull"] = True
        posture["authentication"]["anonymous_push"] = True
        posture["authorization"]["push_requires_auth"] = False
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(rules, {"REG-ANONYMOUS-PULL", "REG-ANONYMOUS-PUSH", "REG-PUSH-AUTH-MISSING"})

    def test_transport_encryption(self) -> None:
        posture = posture_copy()
        posture["transport"].update({"tls": False, "tls_min_version": "TLSv1.1"})
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(rules, {"REG-PLAINTEXT-TRANSPORT", "REG-TLS-WEAK-VERSION"})
        weak_only = posture_copy()
        weak_only["transport"]["tls_min_version"] = "1.0"
        _, rules, _ = self.rules_for(weak_only)
        self.assertEqual(rules, {"REG-TLS-WEAK-VERSION"})
        modern = posture_copy()
        modern["transport"]["tls_min_version"] = "TLSv1.3"
        _, rules, _ = self.rules_for(modern)
        self.assertEqual(rules, set())

    def test_default_admin_account(self) -> None:
        unchanged = posture_copy()
        unchanged["authentication"]["default_admin_password_changed"] = False
        enabled = posture_copy()
        enabled["authentication"]["default_admin_enabled"] = True
        del enabled["authentication"]["default_admin_password_changed"]
        _, rules, _ = self.rules_for([unchanged, enabled])
        self.assertEqual(rules, {"REG-DEFAULT-ADMIN"})

    def test_public_admin_surfaces_rbac_and_public_projects(self) -> None:
        posture = posture_copy()
        posture["operations"].update({"management_ui_public": True, "admin_api_public": True})
        posture["authorization"].update({"project_rbac": False, "public_projects": ["library", "sandbox"]})
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {"REG-ADMIN-UI-PUBLIC", "REG-ADMIN-API-PUBLIC", "REG-RBAC-DISABLED", "REG-PUBLIC-PROJECT"},
        )

    def test_robot_accounts_scope_and_expiry(self) -> None:
        posture = posture_copy()
        posture["authorization"]["robot_accounts"] = [
            {"name": "ci-admin", "role": "project-admin", "scope": "repo:team/app", "has_expiry": True},
            {"name": "deploy-all", "role": "push", "scope": "*", "has_expiry": False},
        ]
        _, rules, payload = self.rules_for(posture)
        self.assertEqual(rules, {"REG-ROBOT-OVERPRIVILEGED", "REG-ROBOT-NO-EXPIRY"})
        self.assertEqual(payload["summary"]["by_severity"]["medium"], 2)
        unscoped = posture_copy()
        del unscoped["authorization"]["robot_accounts"]
        unscoped["authorization"]["robot_accounts_scoped"] = False
        unscoped["authentication"]["robot_account_expiry"] = False
        _, rules, _ = self.rules_for(unscoped)
        self.assertEqual(rules, {"REG-ROBOT-OVERPRIVILEGED", "REG-ROBOT-NO-EXPIRY"})

    def test_content_trust_controls(self) -> None:
        posture = posture_copy()
        posture["content_trust"].update(
            {
                "signature_verification": False,
                "block_unsigned": False,
                "immutable_tags": False,
                "sbom_attestation": False,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "REG-SIGNATURE-VERIFY-OFF",
                "REG-BLOCK-UNSIGNED-OFF",
                "REG-IMMUTABLE-TAGS-OFF",
                "REG-SBOM-MISSING",
            },
        )

    def test_scanning_and_enforcement(self) -> None:
        posture = posture_copy()
        posture["scanning"].update({"vulnerability_scanning": False, "block_severity": "none"})
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(rules, {"REG-SCAN-ON-PUSH-OFF", "REG-SCAN-NOT-ENFORCED"})
        no_push_scan = posture_copy()
        no_push_scan["scanning"]["scan_on_push"] = False
        _, rules, _ = self.rules_for(no_push_scan)
        self.assertEqual(rules, {"REG-SCAN-ON-PUSH-OFF"})

    def test_retention_and_operations(self) -> None:
        posture = posture_copy()
        posture["retention"].update({"retention_policy": False, "garbage_collection_enabled": False})
        posture["operations"].update(
            {
                "audit_logging": False,
                "audit_log_remote": False,
                "deletion_protection": False,
                "replication_tls": False,
                "replication_filtered": False,
                "webhook_tls": False,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "REG-RETENTION-OFF",
                "REG-GC-OFF",
                "REG-AUDIT-LOG-OFF",
                "REG-AUDIT-REMOTE-OFF",
                "REG-DELETION-PROTECTION-OFF",
                "REG-REPLICATION-PLAINTEXT",
                "REG-REPLICATION-UNFILTERED",
                "REG-WEBHOOK-INSECURE",
            },
        )

    def test_missing_or_unknown_fields_are_incomplete(self) -> None:
        minimal = {"registry": "legacy.example", "transport": {"tls": True}}
        code, rules, payload = self.rules_for(minimal)
        self.assertEqual(rules, {"REG-INCOMPLETE-POSTURE"})
        message = payload["findings"][0]["message"]
        for field in (
            "authentication.anonymous_pull",
            "authorization.project_rbac",
            "content_trust.signature_verification",
            "scanning.vulnerability_scanning",
        ):
            self.assertIn(field, message)
        self.assertEqual(code, 0)
        unknown = posture_copy()
        unknown["authorization"]["project_rbac"] = "unknown"
        _, rules, _ = self.rules_for(unknown)
        self.assertEqual(rules, {"REG-INCOMPLETE-POSTURE"})

    def test_wrapper_list_jsonl_and_string_booleans(self) -> None:
        bad = posture_copy()
        bad["authentication"]["anonymous_push"] = "true"
        bad["transport"]["tls"] = "0"
        code, rules, payload = self.rules_for({"registries": [posture_copy(), bad]})
        self.assertEqual(code, 0)
        self.assertEqual(rules, {"REG-ANONYMOUS-PUSH", "REG-PLAINTEXT-TRANSPORT"})
        self.assertEqual(payload["summary"]["records"], 2)
        jsonl = self.root / "registry.jsonl"
        jsonl.write_text(json.dumps(posture_copy()) + "\n\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(jsonl), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        self.assertEqual({item["rule"] for item in payload["findings"]}, {"REG-ANONYMOUS-PUSH", "REG-PLAINTEXT-TRANSPORT"})

    def test_fail_on_thresholds(self) -> None:
        bad = posture_copy()
        bad["content_trust"]["signature_verification"] = False
        bad_path = self.write(bad)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"registry": "legacy"}, "legacy.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(info_path), "--fail-on", "info"])
        self.assertEqual(code, 1)
        safe_path = self.write(posture_copy(), "safe.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(safe_path), "--fail-on", "info"])
        self.assertEqual(code, 0)

    def test_list_rules_matches_registry(self) -> None:
        code, out, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)
        lines = [line for line in out.splitlines() if line.strip()]
        self.assertEqual(len(lines), len(CHECKER.RULES))
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(rule, out)
            self.assertIn(severity, out)
            self.assertIn(description, out)

    def test_parse_and_usage_errors_return_two(self) -> None:
        broken = self.root / "broken.json"
        broken.write_text("{not-json", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(broken)])
        self.assertEqual(code, 2)
        unknown = self.write({"hello": "world"}, "unknown.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(unknown)])
        self.assertEqual(code, 2)
        code, _, _ = run_checker(CHECKER, ["--input", str(self.root / "missing.json")])
        self.assertEqual(code, 2)
        empty_dir = self.root / "empty"
        empty_dir.mkdir()
        code, _, _ = run_checker(CHECKER, ["--input", str(empty_dir)])
        self.assertEqual(code, 2)
        code, _, _ = run_checker(CHECKER, [])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
