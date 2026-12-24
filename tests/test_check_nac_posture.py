"""Tests for skills/network-access-control-review/scripts/check_nac_posture.py."""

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

CHECKER = load_checker("network-access-control-review", "check_nac_posture.py")

SAFE_POSTURE = {
    "nac": "hq-nac",
    "environment": "production",
    "product": "cisco-ise",
    "version": {"supported": True, "eol": False, "patch_age_days": 45, "known_cve_unpatched": False},
    "enforcement": {
        "wired_dot1x_enforced": True,
        "wireless_dot1x_enforced": True,
        "monitor_mode_only": False,
        "eap_tls_required": True,
        "peap_mschapv2_allowed": False,
        "weak_eap_md5": False,
        "eap_fast_anonymous_provisioning": False,
        "supplicant_cert_validation": True,
        "machine_auth_enabled": True,
        "user_auth_enabled": True,
        "mab_fallback_open": False,
        "open_port_mode": False,
        "legacy_protocols_disabled": True,
    },
    "identity_source": {
        "ad_integrated": True,
        "ldap_over_tls": True,
        "local_accounts_minimal": True,
        "default_accounts_disabled": True,
        "admin_portal_mfa": True,
    },
    "radius": {
        "radius_tls_enabled": True,
        "radius_shared_secret_weak": False,
        "radius_accounting_enabled": True,
        "radius_source_restricted": True,
        "radius_admin_exposed": False,
        "radius_eap_cert_valid": True,
        "eap_cert_expiry_days": 200,
        "radius_proxy_protected": True,
        "radius_log_forwarded": True,
        "mab_uses_same_radius_secret": False,
        "tacacs_plus_shared_secret_weak": False,
    },
    "authorization": {
        "dynamic_vlan_enabled": True,
        "dynamic_acl_enabled": True,
        "acl_default_deny": True,
        "change_of_authorization_enabled": True,
        "coa_secure": True,
        "guest_to_corporate_segmented": True,
        "iot_segmented": True,
        "ot_segmented": True,
        "least_privilege_policy": True,
        "wildcard_policy_broad": False,
        "policy_admin_restricted": True,
    },
    "profiling": {
        "device_profiling_enabled": True,
        "mab_unknown_devices_blocked": True,
        "mab_password_reused": False,
        "mab_uses_mac_as_password": False,
        "headless_devices_restricted": True,
        "posture_assessment_enabled": True,
        "byod_managed": True,
        "guest_lifecycle_enabled": True,
        "guest_portal_tls": True,
        "guest_portal_unauthenticated_open": False,
        "sponsor_required": True,
    },
    "monitoring": {
        "auth_failure_monitoring": True,
        "excessive_failure_alert": True,
        "admin_audit_log": True,
        "audit_retention_days": 365,
        "config_backup": True,
        "fail_open_fallback": False,
        "bypass_account_protected": True,
        "supplicant_bypass_monitored": True,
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


class CheckNacPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def write(self, data: object, name: str = "nac.json") -> Path:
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
        expected = set(CHECKER.RULES) - {"NAC-INCOMPLETE-POSTURE"}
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
        del data["enforcement"]["wired_dot1x_enforced"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("NAC-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "NAC-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("enforcement.wired_dot1x_enforced", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"nacs": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "nacs.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "monitoring.fail_open_fallback", True)
        jsonl = self.root / "nac.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("NAC-FAIL-OPEN-FALLBACK", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "version.eol", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"nac": "legacy"}, "legacy.json")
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
