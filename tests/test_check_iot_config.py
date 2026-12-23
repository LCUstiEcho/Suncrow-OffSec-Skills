"""Tests for skills/iot-device-review/scripts/check_iot_config.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("iot-device-review", "check_iot_config.py")

SAFE = {
    "devices": [
        {
            "name": "cam1",
            "default_credentials": False,
            "tls": True,
            "telnet": False,
            "cloud_binding": {"shared_credentials": False, "mqtt_tls": True, "per_device_certificate": True},
            "firmware_update": {"supported": True, "signed": True},
        }
    ],
    "network": {"isolated_vlan": True},
    "protocols": ["https", "mqtt"],
}

UNSAFE = {
    "devices": [
        {
            "name": "cam1",
            "default_credentials": True,
            "tls": False,
            "telnet": True,
            "cloud_binding": {"shared_credentials": True, "mqtt_tls": False, "per_device_certificate": False},
            "firmware_update": {"supported": False, "signed": False},
        }
    ],
    "network": {"isolated_vlan": False},
    "protocols": ["http", "ftp", "telnet"],
}


class CheckIotConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "iot.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_hardened_config_passes(self) -> None:
        path = self.write(SAFE)
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_weak_config_hits_rules(self) -> None:
        path = self.write(UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "IOT-DEFAULT-CREDENTIALS",
                "IOT-TELNET-ENABLED",
                "IOT-NO-TLS",
                "IOT-SHARED-CLOUD-CREDENTIALS",
                "IOT-MQTT-PLAINTEXT",
                "IOT-NO-DEVICE-CERT",
                "IOT-OTA-MISSING",
                "IOT-OTA-UNSIGNED",
                "IOT-NO-NETWORK-ISOLATION",
                "IOT-PLAINTEXT-PROTOCOL",
            },
        )

    def test_unrecognised_or_broken_returns_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no recognised IoT", out)
        bad = self.root / "bad.json"
        bad.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--config", str(bad)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
