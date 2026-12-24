"""Tests for skills/pki-ca-review/scripts/check_pki_ca.py."""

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

CHECKER = load_checker("pki-ca-review", "check_pki_ca.py")

SAFE_POSTURE = {
    "pki": "corp-pki",
    "environment": "production",
    "product": "adcs",
    "version": {"supported": True, "eol": False, "patch_age_days": 60},
    "hierarchy": {"root_offline": True, "root_in_domain": False, "cross_cert_unreviewed": False, "trust_store_broad": False},
    "keys": {
        "hsm_backed": True,
        "key_exportable": False,
        "key_size_bits": 4096,
        "weak_algorithm": False,
        "key_backup_encrypted": True,
        "key_backup_tested": True,
        "ceremony_documented": True,
    },
    "ca_security": {
        "ca_admin_broad": False,
        "ca_admin_separated": True,
        "officer_role_separated": True,
        "audit_logging_enabled": True,
        "audit_forwarded_remote": True,
        "backup_enabled": True,
        "backup_offline": True,
        "backup_tested": True,
        "ca_web_enrollment_exposed": False,
        "ca_admin_interface_public": False,
        "ca_rpc_restricted": True,
        "ndes_enabled": False,
        "ndes_acl_restricted": True,
        "scep_enabled": False,
        "scep_password_weak": False,
        "http_enrollment_enabled": False,
        "epa_enforced": True,
    },
    "templates": {
        "san_supplied_by_requester": False,
        "subject_supplied_by_requester": False,
        "any_purpose_eku": False,
        "client_auth_eku_low_priv": False,
        "enrollment_agent_template_wide": False,
        "manager_approval_required": True,
        "authorized_signatures_required": True,
        "template_acl_write_broad": False,
        "template_acl_enroll_broad": False,
        "template_acl_editable_by_low_priv": False,
        "max_validity_days": 365,
        "allows_exportable_key": False,
    },
    "lifecycle": {
        "crl_published": True,
        "crl_age_hours": 12,
        "cdp_https_available": True,
        "ocsp_enabled": True,
        "ocsp_sha1": False,
        "ocsp_responder_hardened": True,
        "auto_enrollment_broad": False,
        "expired_certs_in_trust_store": False,
        "certificate_inventory_maintained": True,
        "audit_retention_days": 365,
    },
    "policy": {
        "decommissioned_ca_still_trusted": False,
        "template_changes_approved": True,
        "root_rotation_plan": True,
        "incident_revocation_plan": True,
    },
}

RULE_CASES = [
    ("PKI-CA-EOL", "version.eol", True),
    ("PKI-CA-PATCH-STALE", "version.patch_age_days", 240),
    ("PKI-CA-UNSUPPORTED", "version.supported", False),
    ("PKI-ROOT-ONLINE", "hierarchy.root_offline", False),
    ("PKI-ROOT-IN-DOMAIN", "hierarchy.root_in_domain", True),
    ("PKI-CROSS-CERT-UNREVIEWED", "hierarchy.cross_cert_unreviewed", True),
    ("PKI-TRUST-STORE-BROAD", "hierarchy.trust_store_broad", True),
    ("PKI-NO-HSM", "keys.hsm_backed", False),
    ("PKI-KEY-EXPORTABLE", "keys.key_exportable", True),
    ("PKI-KEY-TOO-SMALL", "keys.key_size_bits", 1024),
    ("PKI-KEY-WEAK-ALG", "keys.weak_algorithm", True),
    ("PKI-KEY-BACKUP-UNENCRYPTED", "keys.key_backup_encrypted", False),
    ("PKI-KEY-BACKUP-UNTESTED", "keys.key_backup_tested", False),
    ("PKI-CEREMONY-UNDOCUMENTED", "keys.ceremony_documented", False),
    ("PKI-CA-ADMIN-BROAD", "ca_security.ca_admin_broad", True),
    ("PKI-CA-ADMIN-NOT-SEPARATED", "ca_security.ca_admin_separated", False),
    ("PKI-OFFICER-ROLE-NOT-SEPARATED", "ca_security.officer_role_separated", False),
    ("PKI-AUDIT-LOGGING-OFF", "ca_security.audit_logging_enabled", False),
    ("PKI-AUDIT-NOT-FORWARDED", "ca_security.audit_forwarded_remote", False),
    ("PKI-CA-BACKUP-OFF", "ca_security.backup_enabled", False),
    ("PKI-CA-BACKUP-ONLINE", "ca_security.backup_offline", False),
    ("PKI-CA-BACKUP-UNTESTED", "ca_security.backup_tested", False),
    ("PKI-WEB-ENROLLMENT-EXPOSED", "ca_security.ca_web_enrollment_exposed", True),
    ("PKI-CA-ADMIN-PUBLIC", "ca_security.ca_admin_interface_public", True),
    ("PKI-CA-RPC-UNRESTRICTED", "ca_security.ca_rpc_restricted", False),
    ("PKI-NDES-ENABLED", "ca_security.ndes_enabled", True),
    ("PKI-NDES-ACL-OPEN", "ca_security.ndes_acl_restricted", False),
    ("PKI-SCEP-ENABLED", "ca_security.scep_enabled", True),
    ("PKI-SCEP-WEAK-PASSWORD", "ca_security.scep_password_weak", True),
    ("PKI-ENROLLMENT-HTTP", "ca_security.http_enrollment_enabled", True),
    ("PKI-ENROLLMENT-NO-EPA", "ca_security.epa_enforced", False),
    ("PKI-TEMPLATE-SAN-REQUESTER", "templates.san_supplied_by_requester", True),
    ("PKI-TEMPLATE-SUBJECT-REQUESTER", "templates.subject_supplied_by_requester", True),
    ("PKI-TEMPLATE-ANY-PURPOSE-EKU", "templates.any_purpose_eku", True),
    ("PKI-TEMPLATE-CLIENT-AUTH-LOW-PRIV", "templates.client_auth_eku_low_priv", True),
    ("PKI-TEMPLATE-ENROLLMENT-AGENT-WIDE", "templates.enrollment_agent_template_wide", True),
    ("PKI-TEMPLATE-NO-MANAGER-APPROVAL", "templates.manager_approval_required", False),
    ("PKI-TEMPLATE-NO-AUTHORIZED-SIGNATURES", "templates.authorized_signatures_required", False),
    ("PKI-TEMPLATE-WRITE-ACL-BROAD", "templates.template_acl_write_broad", True),
    ("PKI-TEMPLATE-ENROLL-ACL-BROAD", "templates.template_acl_enroll_broad", True),
    ("PKI-TEMPLATE-EDITABLE-LOW-PRIV", "templates.template_acl_editable_by_low_priv", True),
    ("PKI-TEMPLATE-VALIDITY-EXCESSIVE", "templates.max_validity_days", 1825),
    ("PKI-TEMPLATE-EXPORTABLE-KEY", "templates.allows_exportable_key", True),
    ("PKI-CRL-NOT-PUBLISHED", "lifecycle.crl_published", False),
    ("PKI-CRL-STALE", "lifecycle.crl_age_hours", 96),
    ("PKI-CDP-NO-HTTPS", "lifecycle.cdp_https_available", False),
    ("PKI-OCSP-DISABLED", "lifecycle.ocsp_enabled", False),
    ("PKI-OCSP-SHA1", "lifecycle.ocsp_sha1", True),
    ("PKI-OCSP-RESPONDER-EXPOSED", "lifecycle.ocsp_responder_hardened", False),
    ("PKI-AUTOENROLL-BROAD", "lifecycle.auto_enrollment_broad", True),
    ("PKI-EXPIRED-CERT-IN-TRUST", "lifecycle.expired_certs_in_trust_store", True),
    ("PKI-LIFECYCLE-NO-INVENTORY", "lifecycle.certificate_inventory_maintained", False),
    ("PKI-AUDIT-RETENTION-SHORT", "lifecycle.audit_retention_days", 30),
    ("PKI-DECOMMISSIONED-CA-TRUSTED", "policy.decommissioned_ca_still_trusted", True),
    ("PKI-TEMPLATE-CHANGE-NO-APPROVAL", "policy.template_changes_approved", False),
    ("PKI-ROOT-ROTATION-NO-PLAN", "policy.root_rotation_plan", False),
    ("PKI-REVOCATION-RUNBOOK-MISSING", "policy.incident_revocation_plan", False),
]


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckPkiCaTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "pki.json") -> Path:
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
        exercised = {rule for rule, _, _ in RULE_CASES}
        expected = set(CHECKER.RULES) - {"PKI-INCOMPLETE-POSTURE"}
        self.assertEqual(exercised, expected)
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(severity, {"high", "medium", "low", "info"})
            self.assertTrue(description)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["keys"]["hsm_backed"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("PKI-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "PKI-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("keys.hsm_backed", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"cas": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "cas.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "templates.san_supplied_by_requester", True)
        jsonl = self.root / "cas.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("PKI-TEMPLATE-SAN-REQUESTER", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "version.eol", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"pki": "legacy"}, "legacy.json")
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
