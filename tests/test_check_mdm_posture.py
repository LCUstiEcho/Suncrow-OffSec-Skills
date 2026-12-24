"""Tests for skills/mdm-byod-review/scripts/check_mdm_posture.py."""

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

CHECKER = load_checker("mdm-byod-review", "check_mdm_posture.py")

SAFE_POSTURE = {
    "mdm": "corp-mdm",
    "environment": "production",
    "product": "intune",
    "version": {"supported": True, "eol": False, "patch_age_days": 30},
    "enrollment": {
        "personal_enrollment_unrestricted": False,
        "work_profile_used": True,
        "ios_supervised_required": True,
        "enrollment_token_secured": True,
        "jailbroken_device_enrolled": False,
        "rooted_device_enrolled": False,
    },
    "compliance": {
        "passcode_required": True,
        "passcode_min_length": 6,
        "encryption_required": True,
        "jailbreak_detection": True,
        "root_detection": True,
        "min_os_version_enforced": True,
        "os_patch_max_age_days": 14,
        "device_threat_protection": True,
        "compliance_failure_blocked": True,
    },
    "conditional_access": {
        "conditional_access_enabled": True,
        "require_compliant_device": True,
        "require_mfa": True,
        "block_jailbroken": True,
        "block_rooted": True,
        "app_protection_required": True,
        "legacy_auth_blocked": True,
    },
    "apps": {
        "app_allowlist": True,
        "sideloading_blocked": True,
        "unknown_sources_allowed": False,
        "managed_google_play": True,
        "app_protection_policy_enabled": True,
        "app_data_encrypted": True,
        "app_copy_paste_blocked": True,
        "app_save_as_blocked": True,
        "app_backup_blocked": True,
        "app_wipe_on_unenroll": True,
    },
    "data_protection": {
        "work_profile_isolated": True,
        "usb_data_transfer_blocked": True,
        "clipboard_blocked": True,
        "selective_wipe": True,
        "full_wipe_corporate_owned": True,
        "personal_wipe_restricted": True,
        "device_backup_blocked": True,
    },
    "profiles": {
        "wifi_profile_secured": True,
        "wifi_psk_shared": False,
        "vpn_per_app": True,
        "vpn_managed": True,
        "vpn_traffic_prevented": True,
        "certificate_distributed": True,
        "certificate_expiry_days": 90,
    },
    "lifecycle": {
        "remote_wipe_enabled": True,
        "retire_device_enabled": True,
        "lost_device_process": True,
        "wipe_approval_required": True,
        "unenroll_on_leave": True,
        "stale_device_cleanup": True,
        "offboarding_automated": True,
    },
    "governance": {
        "admin_mfa_required": True,
        "admin_roles_broad": False,
        "admin_public_exposed": False,
        "default_accounts_disabled": True,
        "audit_logging": True,
        "audit_retention_days": 365,
    },
    "monitoring": {
        "compliance_drift_alert": True,
        "jailbreak_alert": True,
        "detection_time_hours": 12,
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


class CheckMdmPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def write(self, data: object, name: str = "mdm.json") -> Path:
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
        expected = set(CHECKER.RULES) - {"MDM-INCOMPLETE-POSTURE"}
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
        del data["compliance"]["passcode_required"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("MDM-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "MDM-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("compliance.passcode_required", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"mdms": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "mdms.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "compliance.passcode_required", False)
        jsonl = self.root / "mdm.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("MDM-NO-PASSCODE", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "version.eol", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"mdm": "legacy"}, "legacy.json")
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
