"""Tests for skills/vpn-remote-access-review/scripts/check_vpn_posture.py."""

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

CHECKER = load_checker("vpn-remote-access-review", "check_vpn_posture.py")

SAFE_POSTURE = {
    "gateway": "corp-vpn-1",
    "environment": "production",
    "product": "ikev2",
    "exposure": {
        "internet_exposed": True,
        "admin_interface_public": False,
        "management_interface_public": False,
        "admin_source_restricted": True,
        "admin_mfa": True,
        "portal_https_only": True,
        "portal_tls_min_version": "1.2",
        "self_signed_certificate": False,
        "certificate_expiry_days": 120,
    },
    "ike": {
        "version": "ikev2",
        "aggressive_mode": False,
        "psk_used": False,
        "default_psk": False,
        "weak_encryption": False,
        "weak_integrity": False,
        "dh_group_min": 14,
        "certificate_auth": True,
    },
    "ipsec": {"pfs": True, "weak_encryption": False, "weak_integrity": False, "traffic_selector_wide": False},
    "legacy": {"pptp_enabled": False, "l2tp_without_ipsec": False, "ikev1_enabled": False, "sslvpn_tls10": False},
    "remote_access": {
        "enabled": True,
        "split_tunnel": False,
        "client_isolation": True,
        "device_posture_check": True,
        "per_user_acl": True,
        "session_timeout_minutes": 480,
        "max_sessions_per_user": 2,
        "dns_leak_protection": True,
        "always_on": True,
    },
    "auth": {
        "mfa_required": True,
        "password_only": False,
        "local_accounts_enabled": False,
        "default_accounts_enabled": False,
        "sso_integrated": True,
        "lockout_threshold": 5,
        "password_policy_strong": True,
        "certificate_revocation_checked": True,
    },
    "patches": {
        "firmware_eol": False,
        "firmware_age_days": 60,
        "known_vulnerable_build": False,
        "client_auto_update": True,
        "client_eol": False,
    },
    "audit": {
        "auth_logging": True,
        "admin_logging": True,
        "log_forwarded_remote": True,
        "session_logging": True,
    },
}


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckVpnPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "vpn.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def assert_rule(self, rule: str, path: str, value: object) -> None:
        data = set_path(copy.deepcopy(SAFE_POSTURE), path, value)
        _, rules, _ = self.rules_for(data)
        self.assertIn(rule, rules, f"{rule} not emitted for {path}={value!r}")

    def test_safe_posture_has_no_findings(self) -> None:
        code, rules, payload = self.rules_for(copy.deepcopy(SAFE_POSTURE))
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_exposure_and_management_rules(self) -> None:
        cases = [
            ("VPN-ADMIN-INTERFACE-PUBLIC", "exposure.admin_interface_public", True),
            ("VPN-MANAGEMENT-INTERFACE-PUBLIC", "exposure.management_interface_public", True),
            ("VPN-ADMIN-NO-MFA", "exposure.admin_mfa", False),
            ("VPN-ADMIN-SOURCE-UNRESTRICTED", "exposure.admin_source_restricted", False),
            ("VPN-PORTAL-PLAINTEXT", "exposure.portal_https_only", False),
            ("VPN-TLS-WEAK", "exposure.portal_tls_min_version", "1.1"),
            ("VPN-SELF-SIGNED-CERT", "exposure.self_signed_certificate", True),
            ("VPN-CERT-EXPIRY-SOON", "exposure.certificate_expiry_days", 10),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_protocol_and_crypto_rules(self) -> None:
        cases = [
            ("VPN-LEGACY-PPTP-ENABLED", "legacy.pptp_enabled", True),
            ("VPN-L2TP-NO-IPSEC", "legacy.l2tp_without_ipsec", True),
            ("VPN-IKEV1-ENABLED", "ike.version", "ikev1"),
            ("VPN-IKEV1-ENABLED", "legacy.ikev1_enabled", True),
            ("VPN-AGGRESSIVE-MODE", "ike.aggressive_mode", True),
            ("VPN-PSK-AUTH", "ike.psk_used", True),
            ("VPN-DEFAULT-PSK", "ike.default_psk", True),
            ("VPN-WEAK-IKE-CRYPTO", "ike.weak_encryption", True),
            ("VPN-WEAK-IKE-CRYPTO", "ike.weak_integrity", True),
            ("VPN-WEAK-DH-GROUP", "ike.dh_group_min", 2),
            ("VPN-NO-CERT-AUTH", "ike.certificate_auth", False),
            ("VPN-IPSEC-NO-PFS", "ipsec.pfs", False),
            ("VPN-IPSEC-WEAK-CRYPTO", "ipsec.weak_encryption", True),
            ("VPN-IPSEC-WEAK-CRYPTO", "ipsec.weak_integrity", True),
            ("VPN-WIDE-TRAFFIC-SELECTOR", "ipsec.traffic_selector_wide", True),
            ("VPN-SSLVPN-TLS10", "legacy.sslvpn_tls10", True),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_remote_access_rules(self) -> None:
        cases = [
            ("VPN-SPLIT-TUNNEL", "remote_access.split_tunnel", True),
            ("VPN-CLIENT-ISOLATION-OFF", "remote_access.client_isolation", False),
            ("VPN-NO-DEVICE-POSTURE", "remote_access.device_posture_check", False),
            ("VPN-NO-PER-USER-ACL", "remote_access.per_user_acl", False),
            ("VPN-SESSION-TIMEOUT-MISSING", "remote_access.session_timeout_minutes", 0),
            ("VPN-SESSION-TIMEOUT-MISSING", "remote_access.session_timeout_minutes", 2880),
            ("VPN-UNLIMITED-CONCURRENT-SESSIONS", "remote_access.max_sessions_per_user", 0),
            ("VPN-UNLIMITED-CONCURRENT-SESSIONS", "remote_access.max_sessions_per_user", 20),
            ("VPN-NO-DNS-LEAK-PROTECTION", "remote_access.dns_leak_protection", False),
            ("VPN-ALWAYS-ON-OFF", "remote_access.always_on", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_auth_and_account_rules(self) -> None:
        cases = [
            ("VPN-MFA-MISSING", "auth.mfa_required", False),
            ("VPN-MFA-MISSING", "auth.password_only", True),
            ("VPN-LOCAL-ACCOUNTS-ENABLED", "auth.local_accounts_enabled", True),
            ("VPN-DEFAULT-ACCOUNTS", "auth.default_accounts_enabled", True),
            ("VPN-NO-LOCKOUT", "auth.lockout_threshold", 0),
            ("VPN-NO-LOCKOUT", "auth.lockout_threshold", 100),
            ("VPN-WEAK-PASSWORD-POLICY", "auth.password_policy_strong", False),
            ("VPN-NO-CERT-REVOCATION", "auth.certificate_revocation_checked", False),
            ("VPN-NO-SSO", "auth.sso_integrated", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_patch_and_audit_rules(self) -> None:
        cases = [
            ("VPN-FIRMWARE-EOL", "patches.firmware_eol", True),
            ("VPN-FIRMWARE-STALE", "patches.firmware_age_days", 400),
            ("VPN-KNOWN-VULNERABLE-BUILD", "patches.known_vulnerable_build", True),
            ("VPN-CLIENT-AUTO-UPDATE-OFF", "patches.client_auto_update", False),
            ("VPN-CLIENT-EOL", "patches.client_eol", True),
            ("VPN-AUTH-LOGGING-OFF", "audit.auth_logging", False),
            ("VPN-ADMIN-LOGGING-OFF", "audit.admin_logging", False),
            ("VPN-LOG-NOT-FORWARDED", "audit.log_forwarded_remote", False),
            ("VPN-SESSION-LOGGING-OFF", "audit.session_logging", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["ike"]["version"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("VPN-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "VPN-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("ike.version", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"vpn_gateways": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "gateways.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "legacy.pptp_enabled", True)
        jsonl = self.root / "gateways.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("VPN-LEGACY-PPTP-ENABLED", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "legacy.pptp_enabled", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"gateway": "legacy"}, "legacy.json")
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
