"""Tests for skills/uefi-secure-boot-review/scripts/check_uefi_posture.py."""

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

CHECKER = load_checker("uefi-secure-boot-review", "check_uefi_posture.py")

SAFE_POSTURE = {
    "host": "workstation-01",
    "environment": "production",
    "firmware_version": "1.12.3",
    "firmware_eol": False,
    "secure_boot": {
        "enabled": True,
        "setup_mode": False,
        "deployed_mode": True,
        "custom_mode": False,
        "pk_owned": True,
        "kek_present": True,
        "db_present": True,
        "dbx_present": True,
        "dbx_updated": True,
        "mok_enrolled": False,
        "unsigned_image_allowed": False,
        "audit_mode": False,
    },
    "boot": {
        "usb_boot_enabled": False,
        "network_boot_enabled": False,
        "external_boot_enabled": False,
        "boot_order_locked": True,
    },
    "firmware": {
        "admin_password_set": True,
        "boot_password_set": True,
        "firmware_write_protect": True,
        "signed_updates_required": True,
        "capsule_updates": True,
        "rollback_protection": True,
        "me_manufacturing_mode": False,
    },
    "tpm": {"present": True, "enabled": True, "owned": True, "measured_boot": True, "clearing_allowed": False},
    "hardening": {
        "dma_protection": True,
        "thunderbolt_security": "user-authorization",
        "smram_locked": True,
        "spi_write_protect": True,
    },
    "monitoring": {
        "boot_integrity_monitoring": True,
        "firmware_inventory": True,
        "secure_boot_violation_alerts": True,
        "tpm_attestation": True,
    },
}


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckUefiPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "uefi.json") -> Path:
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

    def test_secure_boot_rules(self) -> None:
        cases = [
            ("UEFI-SECUREBOOT-DISABLED", "secure_boot.enabled", False),
            ("UEFI-SETUP-MODE", "secure_boot.setup_mode", True),
            ("UEFI-CUSTOM-MODE-UNREVIEWED", "secure_boot.custom_mode", True),
            ("UEFI-PK-NOT-OWNED", "secure_boot.pk_owned", False),
            ("UEFI-KEK-MISSING", "secure_boot.kek_present", False),
            ("UEFI-DB-SIGNATURE-DB-MISSING", "secure_boot.db_present", False),
            ("UEFI-DBX-MISSING", "secure_boot.dbx_present", False),
            ("UEFI-DBX-STALE", "secure_boot.dbx_updated", False),
            ("UEFI-MOK-UNREVIEWED", "secure_boot.mok_enrolled", True),
            ("UEFI-UNSIGNED-IMAGE-ALLOWED", "secure_boot.unsigned_image_allowed", True),
            ("UEFI-AUDIT-MODE", "secure_boot.audit_mode", True),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_boot_rules(self) -> None:
        cases = [
            ("UEFI-USB-BOOT-ENABLED", "boot.usb_boot_enabled", True),
            ("UEFI-NETWORK-BOOT-ENABLED", "boot.network_boot_enabled", True),
            ("UEFI-EXTERNAL-BOOT-ENABLED", "boot.external_boot_enabled", True),
            ("UEFI-BOOT-ORDER-UNLOCKED", "boot.boot_order_locked", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_firmware_rules(self) -> None:
        cases = [
            ("UEFI-BIOS-PASSWORD-MISSING", "firmware.admin_password_set", False),
            ("UEFI-BOOT-PASSWORD-MISSING", "firmware.boot_password_set", False),
            ("UEFI-FIRMWARE-WRITE-PROTECT-OFF", "firmware.firmware_write_protect", False),
            ("UEFI-SIGNED-UPDATES-REQUIRED-OFF", "firmware.signed_updates_required", False),
            ("UEFI-CAPSULE-UPDATES-OFF", "firmware.capsule_updates", False),
            ("UEFI-ROLLBACK-PROTECTION-OFF", "firmware.rollback_protection", False),
            ("UEFI-FIRMWARE-EOL", "firmware_eol", True),
            ("UEFI-ME-MANUFACTURING-MODE", "firmware.me_manufacturing_mode", True),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_tpm_rules(self) -> None:
        cases = [
            ("UEFI-TPM-MISSING", "tpm.present", False),
            ("UEFI-TPM-DISABLED", "tpm.enabled", False),
            ("UEFI-TPM-UNOWNED", "tpm.owned", False),
            ("UEFI-MEASURED-BOOT-OFF", "tpm.measured_boot", False),
            ("UEFI-TPM-CLEAR-ALLOWED", "tpm.clearing_allowed", True),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_hardening_and_monitoring_rules(self) -> None:
        cases = [
            ("UEFI-DMA-PROTECTION-OFF", "hardening.dma_protection", False),
            ("UEFI-THUNDERBOLT-SECURITY-OPEN", "hardening.thunderbolt_security", "legacy"),
            ("UEFI-SMRAM-UNLOCKED", "hardening.smram_locked", False),
            ("UEFI-SPI-WRITE-PROTECT-OFF", "hardening.spi_write_protect", False),
            ("UEFI-BOOT-INTEGRITY-MONITORING-OFF", "monitoring.boot_integrity_monitoring", False),
            ("UEFI-FIRMWARE-INVENTORY-OFF", "monitoring.firmware_inventory", False),
            ("UEFI-SECUREBOOT-VIOLATION-ALERTS-OFF", "monitoring.secure_boot_violation_alerts", False),
            ("UEFI-TPM-ATTESTATION-OFF", "monitoring.tpm_attestation", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["secure_boot"]["setup_mode"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("UEFI-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "UEFI-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("secure_boot.setup_mode", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"hosts": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "hosts.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "secure_boot.enabled", False)
        jsonl = self.root / "hosts.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("UEFI-SECUREBOOT-DISABLED", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "secure_boot.enabled", False), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"host": "legacy"}, "legacy.json")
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
