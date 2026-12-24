"""Tests for skills/backup-resilience-review/scripts/check_backup_posture.py."""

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

CHECKER = load_checker("backup-resilience-review", "check_backup_posture.py")

SAFE_POSTURE = {
    "backup": "corp-backup",
    "environment": "production",
    "product": "veeam",
    "version": {"supported": True, "eol": False, "patch_age_days": 90, "known_vulnerability_unpatched": False},
    "coverage": {
        "critical_assets_in_scope": True,
        "unprotected_critical_assets": False,
        "databases_covered": True,
        "domain_controllers_covered": True,
        "cloud_workloads_covered": True,
        "saas_data_covered": True,
    },
    "immutability": {
        "immutable_backup_enabled": True,
        "object_lock_enabled": True,
        "air_gapped_copy": True,
        "backup_network_isolated": True,
        "hardened_repository": True,
        "immutable_retention_days": 30,
        "soft_delete_enabled": True,
        "mfa_delete_protection": True,
    },
    "encryption": {
        "encryption_at_rest": True,
        "encryption_in_transit": True,
        "key_managed_outside_backup": True,
        "encryption_keys_exportable": False,
        "backup_keys_in_same_vault": False,
        "backup_keys_in_same_domain": False,
    },
    "access": {
        "admin_mfa_enforced": True,
        "sso_enabled": True,
        "admin_interface_public": False,
        "rbac_least_privilege": True,
        "backup_admin_broad": False,
        "admin_accounts_dedicated": True,
        "api_tokens_long_lived": False,
        "job_deletion_role_separated": True,
        "restore_role_separated": True,
        "default_credentials_present": False,
    },
    "integrity": {
        "catalog_integrity_checks": True,
        "tamper_detection": True,
        "backup_success_monitoring": True,
        "failed_jobs_alerted": True,
        "anomaly_detection": True,
        "backup_logs_forwarded": True,
        "backup_logs_retention_days": 180,
        "catalog_backup_separate": True,
    },
    "recovery": {
        "restore_tested": True,
        "restore_test_age_days": 30,
        "restore_test_covers_ad": True,
        "restore_test_covers_databases": True,
        "restore_test_covers_apps": True,
        "rpo_documented": True,
        "rto_documented": True,
        "rpo_hours": 4,
        "rto_hours": 8,
        "clean_room_restore_tested": True,
        "dr_site_tested": True,
        "runbook_exists": True,
    },
    "replication": {
        "replication_enabled": True,
        "replica_offsite": True,
        "replica_immutable": True,
        "replica_credentials_separate": True,
        "retention_days": 60,
    },
    "operations": {
        "backup_software_patched": True,
        "backup_infra_monitored": True,
        "config_backed_up": True,
        "capacity_alerts": True,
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


class CheckBackupPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def write(self, data: object, name: str = "backup.json") -> Path:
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
        expected = set(CHECKER.RULES) - {"BKP-INCOMPLETE-POSTURE"}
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
        del data["recovery"]["restore_tested"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("BKP-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "BKP-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("recovery.restore_tested", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"backups": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "backups.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "immutability.immutable_backup_enabled", False)
        jsonl = self.root / "backup.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("BKP-NO-IMMUTABLE-BACKUP", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "version.eol", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"backup": "legacy"}, "legacy.json")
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
