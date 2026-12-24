"""Tests for skills/virtualization-platform-review/scripts/check_virtualization_platform.py."""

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

CHECKER = load_checker("virtualization-platform-review", "check_virtualization_platform.py")

SAFE_POSTURE = {
    "platform": "prod-vcenter",
    "product": "vsphere",
    "environment": "production",
    "version": {"eol": False, "build_age_days": 90, "supported": True},
    "management": {
        "admin_interface_public": False,
        "admin_mfa_required": True,
        "admin_source_restricted": True,
        "ssh_enabled": False,
        "esxi_shell_enabled": False,
        "lockdown_mode": True,
        "dcui_access_restricted": True,
        "host_client_public": False,
        "api_public": False,
        "api_session_timeout_minutes": 30,
        "stale_sessions_revoked": True,
        "default_accounts_disabled": True,
        "local_admin_accounts_minimized": True,
    },
    "auth": {
        "sso_integrated": True,
        "sso_mfa_enforced": True,
        "local_esxi_accounts_disabled": True,
        "lockout_enabled": True,
        "password_policy_strong": True,
        "shared_admin_accounts": False,
        "role_overprivileged_users": False,
        "vcenter_permissions_broad": False,
        "service_accounts_least_privilege": True,
    },
    "tls": {"min_version": "1.2", "valid_certificates": True, "self_signed": False, "cert_expiry_days": 120},
    "network": {
        "management_network_isolated": True,
        "storage_network_isolated": True,
        "vmotion_network_isolated": True,
        "nested_hv_exposed_to_untrusted": False,
        "vnc_console_exposed": False,
        "vm_console_public": False,
        "portgroup_promiscuous_allowed": False,
        "mac_changes_allowed": False,
        "forged_transmits_allowed": False,
    },
    "storage": {
        "iscsi_auth_enabled": True,
        "nfs_access_restricted": True,
        "smb_signing_required": True,
        "datastore_encryption_enabled": True,
        "snapshots_age_days": 7,
        "snapshot_chain_depth": 2,
        "backup_enabled": True,
        "backup_tested": True,
    },
    "guest": {
        "vm_tools_current": True,
        "clipboard_isolation": True,
        "dragdrop_disabled": True,
        "shared_folders_disabled": True,
        "usb_passthrough_disabled": True,
        "nested_virtualization_disabled": True,
    },
    "operations": {
        "ha_enabled": True,
        "host_isolation_response_configured": True,
        "config_backup_enabled": True,
        "host_profile_compliance": True,
        "patch_compliance": True,
    },
    "monitoring": {"syslog_remote": True, "ntp_synchronized": True, "audit_logging_enabled": True, "log_retention_days": 90},
}

RULE_CASES = [
    ("VIRT-HYPERVISOR-EOL", "version.eol", True),
    ("VIRT-HYPERVISOR-STALE", "version.build_age_days", 240),
    ("VIRT-HYPERVISOR-UNSUPPORTED", "version.supported", False),
    ("VIRT-ADMIN-INTERFACE-PUBLIC", "management.admin_interface_public", True),
    ("VIRT-ADMIN-NO-MFA", "management.admin_mfa_required", False),
    ("VIRT-ADMIN-SOURCE-UNRESTRICTED", "management.admin_source_restricted", False),
    ("VIRT-SSH-ENABLED", "management.ssh_enabled", True),
    ("VIRT-ESXI-SHELL-ENABLED", "management.esxi_shell_enabled", True),
    ("VIRT-LOCKDOWN-MODE-OFF", "management.lockdown_mode", False),
    ("VIRT-DCUI-ACCESS-UNRESTRICTED", "management.dcui_access_restricted", False),
    ("VIRT-HOST-CLIENT-PUBLIC", "management.host_client_public", True),
    ("VIRT-API-PUBLIC", "management.api_public", True),
    ("VIRT-SESSION-TIMEOUT-MISSING", "management.api_session_timeout_minutes", 0),
    ("VIRT-SESSION-TIMEOUT-MISSING", "management.api_session_timeout_minutes", 120),
    ("VIRT-STALE-SESSIONS", "management.stale_sessions_revoked", False),
    ("VIRT-DEFAULT-ACCOUNTS-ENABLED", "management.default_accounts_disabled", False),
    ("VIRT-LOCAL-ADMIN-ACCOUNTS-BROAD", "management.local_admin_accounts_minimized", False),
    ("VIRT-SSO-MISSING", "auth.sso_integrated", False),
    ("VIRT-SSO-MFA-NOT-ENFORCED", "auth.sso_mfa_enforced", False),
    ("VIRT-LOCAL-ESXI-ACCOUNTS", "auth.local_esxi_accounts_disabled", False),
    ("VIRT-NO-LOCKOUT", "auth.lockout_enabled", False),
    ("VIRT-WEAK-PASSWORD-POLICY", "auth.password_policy_strong", False),
    ("VIRT-SHARED-ADMIN-ACCOUNTS", "auth.shared_admin_accounts", True),
    ("VIRT-OVERPRIVILEGED-ROLE", "auth.role_overprivileged_users", True),
    ("VIRT-BROAD-VCENTER-PERMISSIONS", "auth.vcenter_permissions_broad", True),
    ("VIRT-SERVICE-ACCOUNT-TOO-WIDE", "auth.service_accounts_least_privilege", False),
    ("VIRT-TLS-WEAK", "tls.min_version", "1.0"),
    ("VIRT-CERT-INVALID", "tls.valid_certificates", False),
    ("VIRT-SELF-SIGNED-CERT", "tls.self_signed", True),
    ("VIRT-CERT-EXPIRY-SOON", "tls.cert_expiry_days", 10),
    ("VIRT-MGMT-NETWORK-SHARED", "network.management_network_isolated", False),
    ("VIRT-STORAGE-NETWORK-SHARED", "network.storage_network_isolated", False),
    ("VIRT-VMOTION-NETWORK-SHARED", "network.vmotion_network_isolated", False),
    ("VIRT-NESTED-HV-EXPOSED", "network.nested_hv_exposed_to_untrusted", True),
    ("VIRT-VNC-CONSOLE-EXPOSED", "network.vnc_console_exposed", True),
    ("VIRT-VM-CONSOLE-PUBLIC", "network.vm_console_public", True),
    ("VIRT-PORTGROUP-PROMISCUOUS", "network.portgroup_promiscuous_allowed", True),
    ("VIRT-PORTGROUP-MAC-CHANGES", "network.mac_changes_allowed", True),
    ("VIRT-PORTGROUP-FORGED-TRANSMITS", "network.forged_transmits_allowed", True),
    ("VIRT-ISCSI-NO-AUTH", "storage.iscsi_auth_enabled", False),
    ("VIRT-NFS-UNRESTRICTED", "storage.nfs_access_restricted", False),
    ("VIRT-SMB-NO-SIGNING", "storage.smb_signing_required", False),
    ("VIRT-DATASTORE-UNENCRYPTED", "storage.datastore_encryption_enabled", False),
    ("VIRT-SNAPSHOT-STALE", "storage.snapshots_age_days", 45),
    ("VIRT-SNAPSHOT-CHAIN-DEEP", "storage.snapshot_chain_depth", 5),
    ("VIRT-BACKUP-DISABLED", "storage.backup_enabled", False),
    ("VIRT-BACKUP-UNTESTED", "storage.backup_tested", False),
    ("VIRT-TOOLS-STALE", "guest.vm_tools_current", False),
    ("VIRT-CLIPBOARD-SHARED", "guest.clipboard_isolation", False),
    ("VIRT-DRAGDROP-ENABLED", "guest.dragdrop_disabled", False),
    ("VIRT-SHARED-FOLDERS-ENABLED", "guest.shared_folders_disabled", False),
    ("VIRT-USB-PASSTHROUGH", "guest.usb_passthrough_disabled", False),
    ("VIRT-NESTED-VIRT-ENABLED", "guest.nested_virtualization_disabled", False),
    ("VIRT-HA-DISABLED", "operations.ha_enabled", False),
    ("VIRT-HOST-ISOLATION-RESPONSE-MISSING", "operations.host_isolation_response_configured", False),
    ("VIRT-CONFIG-BACKUP-OFF", "operations.config_backup_enabled", False),
    ("VIRT-CONFIG-DRIFT", "operations.host_profile_compliance", False),
    ("VIRT-PATCH-DRIFT", "operations.patch_compliance", False),
    ("VIRT-SYSLOG-OFF", "monitoring.syslog_remote", False),
    ("VIRT-NTP-UNSYNCED", "monitoring.ntp_synchronized", False),
    ("VIRT-AUDIT-LOGGING-OFF", "monitoring.audit_logging_enabled", False),
    ("VIRT-LOG-RETENTION-SHORT", "monitoring.log_retention_days", 30),
]


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckVirtualizationPlatformTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "vcenter.json") -> Path:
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
        expected = set(CHECKER.RULES) - {"VIRT-INCOMPLETE-POSTURE"}
        self.assertEqual(exercised, expected)
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(severity, {"high", "medium", "low", "info"})
            self.assertTrue(description)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["tls"]["valid_certificates"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("VIRT-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "VIRT-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("tls.valid_certificates", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"platforms": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "platforms.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "management.lockdown_mode", False)
        jsonl = self.root / "platforms.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("VIRT-LOCKDOWN-MODE-OFF", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "management.admin_interface_public", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"platform": "legacy"}, "legacy.json")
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
