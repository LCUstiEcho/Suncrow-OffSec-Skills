"""Tests for skills/voip-sip-review/scripts/check_voip_posture.py."""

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

CHECKER = load_checker("voip-sip-review", "check_voip_posture.py")

SAFE_POSTURE = {
    "deployment": "corp-voip",
    "environment": "production",
    "product": "asterisk",
    "version": {"eol": False, "supported": True, "patch_age_days": 45},
    "network": {
        "sip_port_public": False,
        "registration_public": False,
        "mgmt_interface_public": False,
        "mgmt_mfa": True,
        "mgmt_source_restricted": True,
        "sbc_present": True,
        "media_ports_public": False,
        "rtp_port_range_broad": False,
    },
    "tls": {
        "tls_min_version": "1.2",
        "certificate_valid": True,
        "self_signed": False,
        "cert_expiry_days": 180,
        "srtp_required": True,
        "dtls_srtp_enabled": True,
    },
    "auth": {
        "registration_auth_required": True,
        "digest_md5": False,
        "default_credentials": False,
        "weak_password_policy": False,
        "lockout_enabled": True,
        "registration_flood_protection": True,
        "identity_header_trust_loose": False,
        "extension_default_password": False,
        "anonymous_calls_allowed": False,
        "allow_udp_registration": False,
        "guest_access_broad": False,
    },
    "dialplan": {
        "international_dialing_open": False,
        "premium_rate_open": False,
        "outbound_allowlist": True,
        "dial_pattern_wildcard": False,
        "restricted_extension_outbound": False,
        "blind_transfer_allowed": False,
        "caller_id_spoofing_allowed": False,
        "external_call_forwarding_allowed": False,
    },
    "conferencing": {
        "conference_pin_required": True,
        "conference_pin_weak": False,
        "host_controls": True,
        "recording_public": False,
    },
    "voicemail": {
        "voicemail_pin_required": True,
        "voicemail_default_pin": False,
        "voicemail_lockout": True,
        "external_notify_exposes_info": False,
    },
    "provisioning": {
        "auto_provision_auth": True,
        "tftp_plaintext_config": False,
        "default_provision_key": False,
        "firmware_signature_verified": True,
        "device_enumeration_enabled": False,
        "provisioning_interface_public": False,
    },
    "logging": {
        "cdr_enabled": True,
        "auth_failure_logging": True,
        "remote_logging": True,
        "sensitive_logging": False,
        "log_retention_days": 180,
    },
    "firmware": {
        "phone_firmware_eol": False,
        "gateway_firmware_eol": False,
        "firmware_age_days": 60,
    },
}

RULE_CASES = [
    ("VOIP-EOL", "version.eol", True),
    ("VOIP-VERSION-UNSUPPORTED", "version.supported", False),
    ("VOIP-PATCH-STALE", "version.patch_age_days", 240),
    ("VOIP-SIP-PUBLIC", "network.sip_port_public", True),
    ("VOIP-REGISTRATION-PUBLIC", "network.registration_public", True),
    ("VOIP-MGMT-PUBLIC", "network.mgmt_interface_public", True),
    ("VOIP-MGMT-NO-MFA", "network.mgmt_mfa", False),
    ("VOIP-MGMT-SOURCE-OPEN", "network.mgmt_source_restricted", False),
    ("VOIP-NO-SBC", "network.sbc_present", False),
    ("VOIP-MEDIA-PUBLIC", "network.media_ports_public", True),
    ("VOIP-RTP-RANGE-BROAD", "network.rtp_port_range_broad", True),
    ("VOIP-TLS-WEAK", "tls.tls_min_version", "TLS 1.0"),
    ("VOIP-TLS-CERT-INVALID", "tls.certificate_valid", False),
    ("VOIP-TLS-SELF-SIGNED", "tls.self_signed", True),
    ("VOIP-TLS-CERT-EXPIRING", "tls.cert_expiry_days", 7),
    ("VOIP-SRTP-DISABLED", "tls.srtp_required", False),
    ("VOIP-DTLS-SRTP-DISABLED", "tls.dtls_srtp_enabled", False),
    ("VOIP-REG-NO-AUTH", "auth.registration_auth_required", False),
    ("VOIP-DIGEST-MD5", "auth.digest_md5", True),
    ("VOIP-DEFAULT-CREDENTIALS", "auth.default_credentials", True),
    ("VOIP-WEAK-PASSWORD-POLICY", "auth.weak_password_policy", True),
    ("VOIP-NO-LOCKOUT", "auth.lockout_enabled", False),
    ("VOIP-NO-REG-FLOOD-PROTECTION", "auth.registration_flood_protection", False),
    ("VOIP-IDENTITY-HEADER-TRUST-LOOSE", "auth.identity_header_trust_loose", True),
    ("VOIP-EXT-DEFAULT-PASSWORD", "auth.extension_default_password", True),
    ("VOIP-ANONYMOUS-CALLS-ALLOWED", "auth.anonymous_calls_allowed", True),
    ("VOIP-INSECURE-REGISTRATION-TRANSPORT", "auth.allow_udp_registration", True),
    ("VOIP-GUEST-ACCESS-BROAD", "auth.guest_access_broad", True),
    ("VOIP-INTL-DIALING-OPEN", "dialplan.international_dialing_open", True),
    ("VOIP-PREMIUM-RATE-OPEN", "dialplan.premium_rate_open", True),
    ("VOIP-NO-OUTBOUND-ALLOWLIST", "dialplan.outbound_allowlist", False),
    ("VOIP-WILDCARD-DIALPATTERN", "dialplan.dial_pattern_wildcard", True),
    ("VOIP-RESTRICTED-EXT-OUTBOUND", "dialplan.restricted_extension_outbound", True),
    ("VOIP-BLIND-TRANSFER", "dialplan.blind_transfer_allowed", True),
    ("VOIP-CLID-SPOOFING", "dialplan.caller_id_spoofing_allowed", True),
    ("VOIP-EXTERNAL-CALL-FORWARDING", "dialplan.external_call_forwarding_allowed", True),
    ("VOIP-CONF-NO-PIN", "conferencing.conference_pin_required", False),
    ("VOIP-CONF-PIN-WEAK", "conferencing.conference_pin_weak", True),
    ("VOIP-CONF-NO-HOST-CONTROLS", "conferencing.host_controls", False),
    ("VOIP-CONF-RECORDING-PUBLIC", "conferencing.recording_public", True),
    ("VOIP-VM-NO-PIN", "voicemail.voicemail_pin_required", False),
    ("VOIP-VM-DEFAULT-PIN", "voicemail.voicemail_default_pin", True),
    ("VOIP-VM-NO-LOCKOUT", "voicemail.voicemail_lockout", False),
    ("VOIP-VM-NOTIFY-LEAK", "voicemail.external_notify_exposes_info", True),
    ("VOIP-AUTOPROV-NO-AUTH", "provisioning.auto_provision_auth", False),
    ("VOIP-TFTP-PLAINTEXT", "provisioning.tftp_plaintext_config", True),
    ("VOIP-DEFAULT-PROV-KEY", "provisioning.default_provision_key", True),
    ("VOIP-FIRMWARE-NO-SIGNATURE", "provisioning.firmware_signature_verified", False),
    ("VOIP-DEVICE-ENUMERATION", "provisioning.device_enumeration_enabled", True),
    ("VOIP-PROVISIONING-PUBLIC", "provisioning.provisioning_interface_public", True),
    ("VOIP-CDR-DISABLED", "logging.cdr_enabled", False),
    ("VOIP-AUTH-FAILURE-NO-LOG", "logging.auth_failure_logging", False),
    ("VOIP-NO-REMOTE-LOGGING", "logging.remote_logging", False),
    ("VOIP-SENSITIVE-LOGGING", "logging.sensitive_logging", True),
    ("VOIP-LOG-RETENTION-SHORT", "logging.log_retention_days", 30),
    ("VOIP-PHONE-FIRMWARE-EOL", "firmware.phone_firmware_eol", True),
    ("VOIP-GATEWAY-FIRMWARE-EOL", "firmware.gateway_firmware_eol", True),
    ("VOIP-FIRMWARE-STALE", "firmware.firmware_age_days", 240),
]


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckVoipPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "voip.json") -> Path:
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
        expected = set(CHECKER.RULES) - {"VOIP-INCOMPLETE-POSTURE"}
        self.assertEqual(exercised, expected)
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(severity, {"high", "medium", "low", "info"})
            self.assertTrue(description)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["network"]["sip_port_public"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("VOIP-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "VOIP-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("network.sip_port_public", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"deployments": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "pbxs.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "auth.registration_auth_required", False)
        jsonl = self.root / "pbxs.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("VOIP-REG-NO-AUTH", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "network.sip_port_public", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"deployment": "legacy"}, "legacy.json")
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
