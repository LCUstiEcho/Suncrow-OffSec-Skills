"""Tests for skills/mobile-ios-review/scripts/check_ios_plist.py."""

from __future__ import annotations

import json
import plistlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("mobile-ios-review", "check_ios_plist.py")


class CheckIosPlistTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_plist(self, name: str, data: dict) -> Path:
        path = self.root / name
        path.write_bytes(plistlib.dumps(data, fmt=plistlib.FMT_XML))
        return path

    def test_hardened_info_plist_passes(self) -> None:
        path = self.write_plist(
            "Info.plist",
            {
                "CFBundleIdentifier": "com.example.test",
                "CFBundleShortVersionString": "1.0.0",
                "NSAppTransportSecurity": {"NSAllowsArbitraryLoads": False},
            },
        )
        code, out, _ = run_checker(CHECKER, ["--plist", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_ats_exceptions_and_url_schemes(self) -> None:
        path = self.write_plist(
            "Info.plist",
            {
                "CFBundleIdentifier": "com.example.test",
                "NSAppTransportSecurity": {
                    "NSAllowsArbitraryLoads": True,
                    "NSExceptionDomains": {
                        "legacy.example.test": {
                            "NSExceptionAllowsInsecureHTTPLoads": True,
                            "NSIncludesSubdomains": True,
                            "NSExceptionMinimumTLSVersion": "TLSv1.0",
                        }
                    },
                },
                "CFBundleURLTypes": [{"CFBundleURLSchemes": ["exampleapp"]}],
            },
        )
        code, out, _ = run_checker(CHECKER, ["--plist", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"IOS-ATS-ARBITRARY", "IOS-ATS-EXCEPTION", "IOS-URL-SCHEME"})

    def test_debug_entitlement(self) -> None:
        path = self.write_plist("App.entitlements", {"get-task-allow": True, "aps-environment": "development"})
        code, out, _ = run_checker(CHECKER, ["--plist", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules, ["IOS-ENT-DEBUG"])

    def test_binary_plist_and_json_input(self) -> None:
        binary = self.root / "binary.plist"
        binary.write_bytes(plistlib.dumps({"NSAppTransportSecurity": {"NSAllowsArbitraryLoads": True}}, fmt=plistlib.FMT_BINARY))
        code, out, _ = run_checker(CHECKER, ["--plist", str(binary), "--json"])
        self.assertEqual(code, 0)
        self.assertIn("IOS-ATS-ARBITRARY", out)
        json_path = self.root / "export.json"
        json_path.write_text(json.dumps({"NSAppTransportSecurity": {"NSAllowsArbitraryLoads": True}}), encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--plist", str(json_path), "--json"])
        self.assertEqual(code, 0)
        self.assertIn("IOS-ATS-ARBITRARY", out)

    def test_unrecognised_or_broken_returns_2(self) -> None:
        other = self.root / "other.json"
        other.write_text(json.dumps({"hello": "world"}), encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--plist", str(other), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("not an Info.plist", out)
        broken = self.root / "broken.plist"
        broken.write_text("<not-a-plist", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--plist", str(broken)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
