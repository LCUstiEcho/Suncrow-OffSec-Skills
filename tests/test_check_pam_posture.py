"""Tests for skills/privileged-access-review/scripts/check_pam_posture.py."""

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

CHECKER = load_checker("privileged-access-review", "check_pam_posture.py")

SAFE_POSTURE = {
    "pam": "corp-pam",
    "environment": "production",
    "product": "cyberark",
    "version": {"supported": True, "eol": False, "patch_age_days": 45},
    "vault": {
        "hsm_backed": True,
        "encryption_at_rest": True,
        "backup_encrypted": True,
        "backup_tested": True,
        "ha_enabled": True,
        "admin_interface_public": False,
        "admin_mfa_enforced": True,
        "tls_enforced": True,
        "weak_tls": False,
        "audit_logging": True,
        "audit_forwarded_remote": True,
        "seal_protection_weak": False,
    },
    "coverage": {
        "unmanaged_privileged_accounts": False,
        "service_accounts_vaulted": True,
        "service_accounts_stale": False,
        "root_accounts_vaulted": True,
        "local_admin_laps": True,
        "ssh_keys_managed": True,
        "break_glass_vaulted": True,
        "break_glass_tested": True,
        "vendor_accounts_vaulted": True,
        "domain_admin_unmanaged": False,
        "cloud_admin_unmanaged": False,
        "saas_admin_unmanaged": False,
    },
    "checkout": {
        "approval_required": True,
        "dual_approval_high_risk": True,
        "mfa_on_checkout": True,
        "max_checkout_minutes": 60,
        "auto_release_checkin": True,
        "password_rotation_enabled": True,
        "rotation_interval_days": 1,
        "rotation_reconciled": True,
        "shared_account_rotation": True,
        "standing_access_default": False,
        "jit_enabled": True,
        "jit_approval_required": True,
        "jit_time_bound": True,
        "credential_never_shown": True,
    },
    "session": {
        "recording_enabled": True,
        "command_audit": True,
        "recording_tamper_proof": True,
        "session_reviewed": True,
        "rdp_recorded": True,
        "ssh_recorded": True,
        "database_recorded": True,
        "session_retention_days": 180,
        "alert_on_suspicious_command": True,
    },
    "access_paths": {
        "paw_required_for_tier0": True,
        "credential_provider_protected": True,
        "admin_workstation_internet": False,
        "local_admin_shared_password": False,
        "ssh_ca_used": True,
        "interactive_admin_on_servers": False,
    },
    "governance": {
        "pam_admin_separated": True,
        "pam_admin_broad": False,
        "vendor_support_access_approved": True,
        "vendor_account_expiry_controlled": True,
        "orphaned_accounts_reviewed": True,
        "access_recertification": True,
        "secrets_in_scripts": False,
        "hardcoded_credentials_found": False,
        "pam_api_token_long_lived": False,
        "audit_retention_days": 365,
    },
}


def set_path(data: dict, path: str, value: object) -> dict:
    head, _, tail = path.partition(".")
    if tail:
        data[head] = set_path(data.setdefault(head, {}), tail, value)
    else:
        data[head] = value
    return data


def get_path(data: dict, path: str) -> object:
    cur: object = data
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


RULE_CASES = [(rule, path, value) for rule, path, value in CHECKER.BOOL_RULES]
for _rule, _path, _op, _limit, _template in CHECKER.THRESHOLD_RULES:
    RULE_CASES.append((_rule, _path, _limit + 1 if _op == "gt" else _limit - 1))


class CheckPamPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def write(self, data: object, name: str = "pam.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_safe_posture_has_no_findings(self) -> None:
        code, rules, payload = self.rules_for(copy.deepcopy(SAFE_POSTURE))
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_each_rule_is_triggered_by_its_case(self) -> None:
        for rule, path, value in RULE_CASES:
            with self.subTest(rule=rule, path=path, value=value):
                data = set_path(copy.deepcopy(SAFE_POSTURE), path, value)
                _, rules, _ = self.rules_for(data)
                self.assertIn(rule, rules, f"{rule} not emitted for {path}={value!r}")

    def test_rule_table_matches_registry(self) -> None:
        exercised = [rule for rule, _, _ in RULE_CASES]
        expected = set(CHECKER.RULES) - {"PAM-INCOMPLETE-POSTURE"}
        self.assertEqual(len(exercised), len(set(exercised)), "duplicate rule case")
        self.assertEqual(set(exercised), expected)
        for rule, path, _ in RULE_CASES:
            with self.subTest(rule=rule, path=path):
                self.assertIsNotNone(get_path(SAFE_POSTURE, path), f"{path} missing from SAFE_POSTURE")
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(severity, {"high", "medium", "low", "info"})
            self.assertTrue(description)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["vault"]["hsm_backed"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("PAM-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "PAM-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("vault.hsm_backed", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"pams": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "pams.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "checkout.approval_required", False)
        jsonl = self.root / "pam.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("PAM-NO-APPROVAL", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "version.eol", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"pam": "legacy"}, "legacy.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(info_path), "--fail-on", "info"])
        self.assertEqual(code, 1)
        safe_path = self.write(copy.deepcopy(SAFE_POSTURE), "safe.json")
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
        broken.write_text("{not json", encoding="utf-8")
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
