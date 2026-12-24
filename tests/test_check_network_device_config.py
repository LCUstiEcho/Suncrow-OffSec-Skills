"""Tests for skills/network-device-config-review/scripts/check_network_device_config.py."""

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

CHECKER = load_checker("network-device-config-review", "check_network_device_config.py")

SAFE_POSTURE = {
    "device": "core-sw-01",
    "vendor": "cisco",
    "environment": "production",
    "firmware": {"eol": False, "age_days": 90, "version_supported": True},
    "management": {
        "telnet_enabled": False,
        "http_server_enabled": False,
        "https_server_enabled": True,
        "ssh_v1_enabled": False,
        "management_exposed_public": False,
        "vty_acl_restricted": True,
        "vty_timeout_minutes": 10,
        "aux_port_enabled": False,
        "tls_min_version": "1.2",
        "usb_disable": True,
        "password_recovery_disabled": True,
    },
    "auth": {
        "aaa_enabled": True,
        "aaa_fallback_local": False,
        "default_credentials": False,
        "password_type_weak": False,
        "enable_password_cleartext": False,
        "enable_secret_strong": True,
        "privileged_users_broad": False,
        "lockout_enabled": True,
        "login_banner": True,
        "local_password_policy_strong": True,
    },
    "routing": {
        "dynamic_routing_enabled": True,
        "auth_missing": False,
        "plaintext_auth": False,
        "prefix_filters": True,
        "max_prefix_limit": True,
        "redistribution_filtered": True,
    },
    "switching": {
        "dhcp_snooping": True,
        "dynamic_arp_inspection": True,
        "bpdu_guard": True,
        "root_guard": True,
        "port_security": True,
        "unused_ports_shutdown": True,
        "vlan1_used_for_access": False,
        "native_vlan_mismatch": False,
    },
    "services": {
        "snmp_enabled": True,
        "snmp_version": "3",
        "snmp_default_community": False,
        "snmp_read_write": False,
        "snmp_acl_restricted": True,
        "cdp_on_edge_ports": False,
        "lldp_on_edge_ports": False,
        "tftp_server_enabled": False,
        "finger_enabled": False,
        "ntp_authenticated": True,
        "ntp_trusted_source": True,
    },
    "logging": {"enabled": True, "remote_syslog": True, "timestamps_enabled": True, "level_informational": True},
    "control_plane": {"copp_enabled": True, "config_backup_enabled": True},
}

def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckNetworkDeviceConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "device.json") -> Path:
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

    def test_management_plane_rules(self) -> None:
        cases = [
            ("ND-TELNET-ENABLED", "management.telnet_enabled", True),
            ("ND-HTTP-SERVER-ENABLED", "management.http_server_enabled", True),
            ("ND-SSH-V1-ENABLED", "management.ssh_v1_enabled", True),
            ("ND-MANAGEMENT-PUBLIC", "management.management_exposed_public", True),
            ("ND-VTY-NO-ACL", "management.vty_acl_restricted", False),
            ("ND-VTY-TIMEOUT-MISSING", "management.vty_timeout_minutes", 0),
            ("ND-VTY-TIMEOUT-MISSING", "management.vty_timeout_minutes", 60),
            ("ND-AUX-PORT-ENABLED", "management.aux_port_enabled", True),
            ("ND-MGMT-TLS-WEAK", "management.tls_min_version", "1.0"),
            ("ND-USB-ENABLED", "management.usb_disable", False),
            ("ND-PASSWORD-RECOVERY-ENABLED", "management.password_recovery_disabled", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_authentication_rules(self) -> None:
        cases = [
            ("ND-DEFAULT-CREDENTIALS", "auth.default_credentials", True),
            ("ND-NO-AAA", "auth.aaa_enabled", False),
            ("ND-AAA-FALLBACK-LOCAL", "auth.aaa_fallback_local", True),
            ("ND-WEAK-PASSWORD-STORAGE", "auth.password_type_weak", True),
            ("ND-ENABLE-PASSWORD-CLEARTEXT", "auth.enable_password_cleartext", True),
            ("ND-ENABLE-SECRET-WEAK", "auth.enable_secret_strong", False),
            ("ND-BROAD-PRIVILEGE", "auth.privileged_users_broad", True),
            ("ND-NO-LOGIN-LOCKOUT", "auth.lockout_enabled", False),
            ("ND-NO-LOGIN-BANNER", "auth.login_banner", False),
            ("ND-WEAK-LOCAL-PASSWORD-POLICY", "auth.local_password_policy_strong", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_routing_and_switching_rules(self) -> None:
        cases = [
            ("ND-ROUTING-AUTH-MISSING", "routing.auth_missing", True),
            ("ND-ROUTING-PLAINTEXT-AUTH", "routing.plaintext_auth", True),
            ("ND-NO-ROUTE-FILTERS", "routing.prefix_filters", False),
            ("ND-NO-MAX-PREFIX-LIMIT", "routing.max_prefix_limit", False),
            ("ND-REDISTRIBUTION-UNFILTERED", "routing.redistribution_filtered", False),
            ("ND-DHCP-SNOOPING-OFF", "switching.dhcp_snooping", False),
            ("ND-DAI-OFF", "switching.dynamic_arp_inspection", False),
            ("ND-BPDU-GUARD-OFF", "switching.bpdu_guard", False),
            ("ND-ROOT-GUARD-OFF", "switching.root_guard", False),
            ("ND-PORT-SECURITY-OFF", "switching.port_security", False),
            ("ND-UNUSED-PORTS-ACTIVE", "switching.unused_ports_shutdown", False),
            ("ND-VLAN1-ACCESS", "switching.vlan1_used_for_access", True),
            ("ND-NATIVE-VLAN-MISMATCH", "switching.native_vlan_mismatch", True),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_services_logging_and_firmware_rules(self) -> None:
        cases = [
            ("ND-SNMP-V1V2", "services.snmp_version", "2c"),
            ("ND-SNMP-V1V2", "services.snmp_version", "v1"),
            ("ND-SNMP-DEFAULT-COMMUNITY", "services.snmp_default_community", True),
            ("ND-SNMP-READ-WRITE", "services.snmp_read_write", True),
            ("ND-SNMP-NO-ACL", "services.snmp_acl_restricted", False),
            ("ND-CDP-EDGE-EXPOSED", "services.cdp_on_edge_ports", True),
            ("ND-LLDP-EDGE-EXPOSED", "services.lldp_on_edge_ports", True),
            ("ND-TFTP-SERVER-ENABLED", "services.tftp_server_enabled", True),
            ("ND-FINGER-ENABLED", "services.finger_enabled", True),
            ("ND-NTP-NO-AUTH", "services.ntp_authenticated", False),
            ("ND-NTP-UNTRUSTED-SOURCE", "services.ntp_trusted_source", False),
            ("ND-LOGGING-DISABLED", "logging.enabled", False),
            ("ND-LOG-NOT-REMOTE", "logging.remote_syslog", False),
            ("ND-LOG-TIMESTAMPS-MISSING", "logging.timestamps_enabled", False),
            ("ND-LOG-LEVEL-WEAK", "logging.level_informational", False),
            ("ND-COPP-MISSING", "control_plane.copp_enabled", False),
            ("ND-CONFIG-BACKUP-OFF", "control_plane.config_backup_enabled", False),
            ("ND-FIRMWARE-EOL", "firmware.eol", True),
            ("ND-FIRMWARE-STALE", "firmware.age_days", 400),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["auth"]["aaa_enabled"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("ND-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "ND-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("auth.aaa_enabled", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"devices": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "devices.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "management.telnet_enabled", True)
        jsonl = self.root / "devices.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("ND-TELNET-ENABLED", {item["rule"] for item in payload["findings"]})
    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "management.telnet_enabled", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"device": "legacy"}, "legacy.json")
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
