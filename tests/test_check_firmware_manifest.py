"""Tests for skills/hardware-firmware-review/scripts/check_firmware_manifest.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("hardware-firmware-review", "check_firmware_manifest.py")


class CheckFirmwareManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "firmware.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_hardened_manifest_passes(self) -> None:
        path = self.write(
            {
                "device": "gateway",
                "firmware_version": "1.2.3",
                "secure_boot": True,
                "debug_uart": False,
                "jtag_enabled": False,
                "update": {"signed": True, "tls": True, "anti_rollback": True},
                "components": [{"name": "busybox", "version": "1.36.1", "eol": False}],
                "credentials": [{"type": "default_password", "present": False}],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_weak_manifest_hits_all_rules(self) -> None:
        path = self.write(
            {
                "device": "gateway",
                "secure_boot": False,
                "debug_uart": True,
                "jtag_enabled": True,
                "update": {"signed": False, "tls": False, "anti_rollback": False},
                "components": [{"name": "openssl", "version": "1.0.1", "eol": True}],
                "credentials": [{"type": "default_password", "present": True}],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "FW-SECURE-BOOT-OFF",
                "FW-DEBUG-UART-ENABLED",
                "FW-JTAG-ENABLED",
                "FW-UPDATE-UNSIGNED",
                "FW-UPDATE-NO-TLS",
                "FW-NO-ANTI-ROLLBACK",
                "FW-EOL-COMPONENT",
                "FW-DEFAULT-CREDENTIAL",
            },
        )

    def test_unrecognised_or_broken_returns_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no recognised firmware manifest", out)
        bad = self.root / "bad.json"
        bad.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--manifest", str(bad)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
