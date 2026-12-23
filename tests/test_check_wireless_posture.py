"""Tests for skills/wireless-security-review/scripts/check_wireless_posture.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("wireless-security-review", "check_wireless_posture.py")


class CheckWirelessPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_safe_wpa3_survey_passes(self) -> None:
        path = self.write(
            "survey.json",
            json.dumps(
                [
                    {
                        "ssid": "corp-wifi",
                        "bssid": "aa:bb:cc:dd:ee:01",
                        "security": "WPA3-SAE",
                        "cipher": "CCMP",
                        "wps": False,
                        "pmf": "required",
                        "hidden": False,
                    }
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["findings"], 0)
        self.assertEqual(payload["summary"]["records"], 1)

    def test_open_and_wep_are_high(self) -> None:
        path = self.write(
            "survey.json",
            json.dumps(
                [
                    {"ssid": "guest-open", "bssid": "aa:bb:cc:dd:ee:02", "security": "Open"},
                    {"ssid": "legacy", "bssid": "aa:bb:cc:dd:ee:03", "security": "WEP"},
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"WIFI-OPEN", "WIFI-WEP"})

    def test_wpa2_wps_tkip_and_optional_pmf(self) -> None:
        path = self.write(
            "survey.json",
            json.dumps(
                [
                    {
                        "ssid": "office",
                        "bssid": "aa:bb:cc:dd:ee:04",
                        "security": "WPA2-PSK",
                        "cipher": "TKIP+CCMP",
                        "wps": "enabled",
                        "pmf": "optional",
                    }
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json", "--fail-on", "medium"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"WIFI-TKIP", "WIFI-WPS", "WIFI-PMF-OPTIONAL"})

    def test_transition_legacy_hidden_unknown_and_disabled_pmf(self) -> None:
        path = self.write(
            "survey.json",
            json.dumps(
                [
                    {
                        "ssid": "trans",
                        "bssid": "aa:bb:cc:dd:ee:05",
                        "security": "WPA2/WPA3",
                        "cipher": "CCMP",
                        "wps": False,
                        "pmf": "required",
                    },
                    {"ssid": "old", "bssid": "aa:bb:cc:dd:ee:06", "security": "WPA-PSK", "cipher": "CCMP", "wps": False},
                    {
                        "bssid": "aa:bb:cc:dd:ee:07",
                        "security": "WPA2-PSK",
                        "cipher": "CCMP",
                        "wps": False,
                        "hidden": True,
                        "pmf": "required",
                    },
                    {"ssid": "mystery", "bssid": "aa:bb:cc:dd:ee:08", "security": "magic"},
                    {
                        "ssid": "corp",
                        "bssid": "aa:bb:cc:dd:ee:09",
                        "security": "WPA2-Enterprise",
                        "cipher": "CCMP",
                        "wps": False,
                        "pmf": "disabled",
                    },
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "WIFI-WPA3-TRANSITION",
                "WIFI-WPA-LEGACY",
                "WIFI-HIDDEN-SSID",
                "WIFI-UNKNOWN-SECURITY",
                "WIFI-PMF-DISABLED",
            },
        )

    def test_csv_input_and_object_wrapper(self) -> None:
        csv_path = self.write(
            "survey.csv",
            "ssid,bssid,security,cipher,wps,pmf\n"
            "guest,aa:bb:cc:dd:ee:0a,WPA2-PSK,CCMP,0,required\n",
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(csv_path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

        wrapped = self.write(
            "wrapped.json",
            json.dumps(
                {"aps": [{"ssid": "corp", "security": "WPA3-SAE", "pmf": "required", "cipher": "CCMP", "wps": False}]}
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_wifi_missing_or_unknown_fields_are_reported_not_treated_as_safe(self) -> None:
        path = self.write(
            "wifi-incomplete.json",
            json.dumps(
                [
                    {"ssid": "no-fields", "bssid": "aa:bb:cc:dd:ee:10"},
                    {"ssid": "wpa2-incomplete", "bssid": "aa:bb:cc:dd:ee:11", "security": "WPA2-PSK"},
                    {"ssid": "unknown-pmf", "bssid": "aa:bb:cc:dd:ee:12", "security": "WPA3-SAE", "cipher": "CCMP", "wps": "unknown", "pmf": "unknown"},
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json", "--fail-on", "info"])
        self.assertEqual(code, 1)
        findings = json.loads(out)["findings"]
        messages = {item["source"]: item["message"] for item in findings if item["rule"] == "WIFI-INCOMPLETE-POSTURE"}
        self.assertEqual(len(messages), 3)
        no_fields = next(v for k, v in messages.items() if "#1:" in k)
        self.assertIn("security", no_fields)
        wpa2 = next(v for k, v in messages.items() if "#2:" in k)
        for field in ("cipher", "wps", "pmf"):
            self.assertIn(field, wpa2)
        unknown_pmf = next(v for k, v in messages.items() if "#3:" in k)
        self.assertIn("wps", unknown_pmf)
        self.assertIn("pmf", unknown_pmf)
        self.assertNotIn("security", unknown_pmf)
        self.assertNotIn("cipher", unknown_pmf)

    def test_wep_alongside_wpa_is_still_flagged_and_none_wps_is_known(self) -> None:
        path = self.write(
            "wep-mixed.json",
            json.dumps(
                [
                    {
                        "ssid": "legacy-mixed",
                        "bssid": "aa:bb:cc:dd:ee:13",
                        "security": "WEP/WPA-PSK",
                        "cipher": "TKIP",
                        "wps": "none",
                        "pmf": "not capable",
                    }
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("WIFI-WEP", rules)
        self.assertNotIn("WIFI-WPS", rules)
        self.assertNotIn("WIFI-INCOMPLETE-POSTURE", rules)

    def test_missing_bad_and_empty_inputs_return_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--scan", str(self.root / "missing.json")])
        self.assertEqual(code, 2)

        bad = self.write("bad.json", "{not json")
        code, _, _ = run_checker(CHECKER, ["--scan", str(bad)])
        self.assertEqual(code, 2)

        empty = self.write("empty.json", "[]")
        code, _, _ = run_checker(CHECKER, ["--scan", str(empty)])
        self.assertEqual(code, 2)

    def test_safe_ble_posture_passes(self) -> None:
        path = self.write(
            "ble.json",
            json.dumps(
                [
                    {
                        "type": "ble",
                        "device": "sensor-01",
                        "pairing": "LE Secure Connections Numeric Comparison",
                        "gatt_requires_auth": True,
                        "address_privacy": True,
                        "update_signed": True,
                        "rollback_protected": True,
                    }
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 1)
        self.assertEqual(payload["summary"]["findings"], 0)

    def test_ble_pairing_and_pin_rules(self) -> None:
        path = self.write(
            "ble.json",
            json.dumps(
                [
                    {
                        "type": "ble",
                        "device": "legacy-node",
                        "pairing": "Legacy Pairing",
                        "gatt_requires_auth": True,
                        "address_privacy": True,
                        "update_signed": True,
                        "rollback_protected": True,
                    },
                    {
                        "type": "ble",
                        "device": "default-pin-node",
                        "pairing": "Just Works",
                        "default_pin": "000000",
                        "gatt_requires_auth": True,
                        "address_privacy": True,
                        "update_signed": True,
                        "rollback_protected": True,
                    },
                    {
                        "type": "ble",
                        "device": "fixed-pin-node",
                        "static_pin": "482913",
                        "pairing": "LE Secure Connections Passkey",
                        "gatt_requires_auth": True,
                        "address_privacy": True,
                        "update_signed": True,
                        "rollback_protected": True,
                    },
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {"BLE-LEGACY-PAIRING", "BLE-JUST-WORKS", "BLE-DEFAULT-PIN", "BLE-STATIC-PIN"},
        )

    def test_ble_gatt_privacy_advertising_and_update_rules(self) -> None:
        path = self.write(
            "ble.json",
            json.dumps(
                [
                    {
                        "type": "ble",
                        "device": "weak-node",
                        "pairing": "LE Secure Connections",
                        "gatt_requires_auth": False,
                        "gatt_writable": ["config", "mode"],
                        "address_privacy": "static",
                        "advertises_sensitive": True,
                        "update_signed": False,
                        "rollback_protected": False,
                    }
                ]
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json", "--fail-on", "medium"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "BLE-GATT-WRITE-UNAUTH",
                "BLE-STATIC-ADDRESS",
                "BLE-SENSITIVE-ADVERT",
                "BLE-UNSIGNED-UPDATE",
                "BLE-ROLLBACK-UNPROTECTED",
            },
        )

    def test_mixed_wifi_and_ble_wrapper_counts_both_record_sets(self) -> None:
        path = self.write(
            "mixed.json",
            json.dumps(
                {
                    "aps": [
                        {
                            "ssid": "corp",
                            "security": "WPA3-SAE",
                            "cipher": "CCMP",
                            "pmf": "required",
                            "wps": False,
                        }
                    ],
                    "ble_devices": [
                        {
                            "type": "ble",
                            "device": "bad-beacon",
                            "pairing": "Just Works",
                            "gatt_requires_auth": True,
                            "address_privacy": True,
                            "update_signed": True,
                            "rollback_protected": True,
                        }
                    ],
                }
            ),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 2)
        self.assertEqual([item["rule"] for item in payload["findings"]], ["BLE-JUST-WORKS"])

    def test_ble_missing_or_unknown_fields_are_reported_not_treated_as_safe(self) -> None:
        path = self.write(
            "ble-incomplete.json",
            json.dumps([{"type": "ble", "device": "incomplete-node", "pairing": "unknown"}]),
        )
        code, out, _ = run_checker(CHECKER, ["--scan", str(path), "--json", "--fail-on", "info"])
        self.assertEqual(code, 1)
        findings = json.loads(out)["findings"]
        self.assertEqual([item["rule"] for item in findings], ["BLE-INCOMPLETE-POSTURE"])
        message = findings[0]["message"]
        for field in ("pairing", "gatt_auth", "address_privacy", "update_signed", "rollback_protected"):
            self.assertIn(field, message)

    def test_list_rules_lists_all_rules(self) -> None:
        code, out, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)
        for rule in CHECKER.RULES:
            self.assertIn(rule, out)


if __name__ == "__main__":
    unittest.main()
