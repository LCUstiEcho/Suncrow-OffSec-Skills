"""Tests for skills/remote-desktop-review/scripts/check_remote_desktop_posture.py."""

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

CHECKER = load_checker("remote-desktop-review", "check_remote_desktop_posture.py")

SAFE_POSTURE = {
    "estate": "corp-rdp",
    "environment": "production",
    "exposure": {
        "rdp_public": False,
        "vnc_public": False,
        "rdp_port_3389_public": False,
        "vpn_required": True,
        "source_restricted": True,
        "broker_public": False,
        "gateway_admin_public": False,
    },
    "auth": {
        "nla_required": True,
        "mfa_required": True,
        "password_policy_strong": True,
        "lockout_enabled": True,
        "default_accounts_disabled": True,
        "shared_accounts": False,
        "privileged_accounts_rdp": False,
        "sso_integrated": True,
        "restricted_admin_mode_used": True,
        "credential_guard_enabled": True,
    },
    "tls": {
        "tls_min_version": "1.2",
        "certificate_valid": True,
        "self_signed": False,
        "cert_expiry_days": 180,
        "credssp_patched": True,
        "encryption_level_weak": False,
    },
    "session": {
        "session_timeout_minutes": 240,
        "idle_timeout_minutes": 15,
        "max_concurrent_sessions": 2,
        "clipboard_redirect_enabled": False,
        "drive_redirect_enabled": False,
        "printer_redirect_enabled": False,
        "usb_redirect_enabled": False,
        "audio_capture_enabled": False,
        "reconnect_allowed": False,
    },
    "vdi": {
        "pool_isolation": True,
        "template_updated": True,
        "gateway_auth": True,
        "mfa_on_gateway": True,
        "policy_drift": False,
        "golden_image_eol": False,
    },
    "monitoring": {
        "login_audit_enabled": True,
        "failed_login_logging": True,
        "session_recording_enabled": True,
        "audit_forwarded_remote": True,
        "retention_days": 180,
        "anomaly_alerts_enabled": True,
    },
    "patch": {
        "endpoint_eol": False,
        "patch_age_days": 15,
        "client_version_supported": True,
        "client_patch_age_days": 30,
    },
}

RULE_CASES = [
    ("RDP-PUBLIC", "exposure.rdp_public", True),
    ("RDP-VNC-PUBLIC", "exposure.vnc_public", True),
    ("RDP-PORT-3389-PUBLIC", "exposure.rdp_port_3389_public", True),
    ("RDP-NO-VPN", "exposure.vpn_required", False),
    ("RDP-SOURCE-OPEN", "exposure.source_restricted", False),
    ("RDP-BROKER-PUBLIC", "exposure.broker_public", True),
    ("RDP-GATEWAY-ADMIN-PUBLIC", "exposure.gateway_admin_public", True),
    ("RDP-NLA-DISABLED", "auth.nla_required", False),
    ("RDP-NO-MFA", "auth.mfa_required", False),
    ("RDP-WEAK-PASSWORD-POLICY", "auth.password_policy_strong", False),
    ("RDP-NO-LOCKOUT", "auth.lockout_enabled", False),
    ("RDP-DEFAULT-ACCOUNTS", "auth.default_accounts_disabled", False),
    ("RDP-SHARED-ACCOUNTS", "auth.shared_accounts", True),
    ("RDP-PRIVILEGED-RDP", "auth.privileged_accounts_rdp", True),
    ("RDP-NO-SSO", "auth.sso_integrated", False),
    ("RDP-NO-RESTRICTED-ADMIN", "auth.restricted_admin_mode_used", False),
    ("RDP-CREDGUARD-DISABLED", "auth.credential_guard_enabled", False),
    ("RDP-TLS-WEAK", "tls.tls_min_version", "TLS 1.0"),
    ("RDP-TLS-CERT-INVALID", "tls.certificate_valid", False),
    ("RDP-TLS-SELF-SIGNED", "tls.self_signed", True),
    ("RDP-TLS-CERT-EXPIRING", "tls.cert_expiry_days", 7),
    ("RDP-CREDSSP-UNPATCHED", "tls.credssp_patched", False),
    ("RDP-ENCRYPTION-WEAK", "tls.encryption_level_weak", True),
    ("RDP-SESSION-TIMEOUT-LONG", "session.session_timeout_minutes", 600),
    ("RDP-IDLE-TIMEOUT-LONG", "session.idle_timeout_minutes", 120),
    ("RDP-MAX-SESSIONS-HIGH", "session.max_concurrent_sessions", 8),
    ("RDP-CLIPBOARD", "session.clipboard_redirect_enabled", True),
    ("RDP-DRIVE", "session.drive_redirect_enabled", True),
    ("RDP-PRINTER", "session.printer_redirect_enabled", True),
    ("RDP-USB", "session.usb_redirect_enabled", True),
    ("RDP-AUDIO", "session.audio_capture_enabled", True),
    ("RDP-RECONNECT", "session.reconnect_allowed", True),
    ("RDP-POOL-NO-ISOLATION", "vdi.pool_isolation", False),
    ("RDP-TEMPLATE-STALE", "vdi.template_updated", False),
    ("RDP-GATEWAY-NO-AUTH", "vdi.gateway_auth", False),
    ("RDP-GATEWAY-NO-MFA", "vdi.mfa_on_gateway", False),
    ("RDP-POLICY-DRIFT", "vdi.policy_drift", True),
    ("RDP-GOLDEN-IMAGE-EOL", "vdi.golden_image_eol", True),
    ("RDP-LOGIN-AUDIT-OFF", "monitoring.login_audit_enabled", False),
    ("RDP-FAILED-LOGIN-NO-LOG", "monitoring.failed_login_logging", False),
    ("RDP-NO-SESSION-RECORDING", "monitoring.session_recording_enabled", False),
    ("RDP-NO-REMOTE-AUDIT", "monitoring.audit_forwarded_remote", False),
    ("RDP-RETENTION-SHORT", "monitoring.retention_days", 30),
    ("RDP-NO-ANOMALY-ALERTS", "monitoring.anomaly_alerts_enabled", False),
    ("RDP-ENDPOINT-EOL", "patch.endpoint_eol", True),
    ("RDP-PATCH-STALE", "patch.patch_age_days", 90),
    ("RDP-CLIENT-UNSUPPORTED", "patch.client_version_supported", False),
    ("RDP-CLIENT-OUTDATED", "patch.client_patch_age_days", 180),
]


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckRemoteDesktopPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "rdp.json") -> Path:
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
        expected = set(CHECKER.RULES) - {"RDP-INCOMPLETE-POSTURE"}
        self.assertEqual(exercised, expected)
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(severity, {"high", "medium", "low", "info"})
            self.assertTrue(description)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["exposure"]["rdp_public"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("RDP-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "RDP-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("exposure.rdp_public", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"fleets": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "fleets.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "auth.nla_required", False)
        jsonl = self.root / "fleets.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("RDP-NLA-DISABLED", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "exposure.rdp_public", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"estate": "legacy"}, "legacy.json")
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
