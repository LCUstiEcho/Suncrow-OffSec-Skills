"""Tests for skills/browser-extension-review/scripts/check_extension_manifest.py."""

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

CHECKER = load_checker("browser-extension-review", "check_extension_manifest.py")

SAFE_MV3 = {
    "manifest_version": 3,
    "name": "Safe Extension",
    "version": "1.0.0",
    "permissions": ["storage", "scripting", "activeTab"],
    "host_permissions": ["https://app.example.com/*"],
    "content_scripts": [
        {
            "matches": ["https://app.example.com/*"],
            "js": ["content.js"],
            "all_frames": False,
            "world": "ISOLATED",
        }
    ],
    "web_accessible_resources": [
        {"resources": ["assets/logo.png"], "matches": ["https://app.example.com/*"]}
    ],
    "externally_connectable": {"matches": ["https://app.example.com/*"]},
    "content_security_policy": {
        "extension_pages": "script-src 'self'; object-src 'self'"
    },
    "update_url": "https://updates.example.com/ext.xml",
}


def manifest_copy() -> dict:
    return copy.deepcopy(SAFE_MV3)


class CheckExtensionManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "manifest.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_safe_mv3_manifest_passes(self) -> None:
        code, rules, payload = self.rules_for(manifest_copy())
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_mv2_is_flagged_as_legacy(self) -> None:
        manifest = manifest_copy()
        manifest["manifest_version"] = 2
        manifest.pop("host_permissions")
        _, rules, _ = self.rules_for(manifest)
        self.assertEqual(rules, {"EXT-MV2-LEGACY"})

    def test_broad_hosts_and_content_script_scope(self) -> None:
        manifest = manifest_copy()
        manifest["host_permissions"] = ["<all_urls>"]
        manifest["optional_host_permissions"] = ["*://*/*"]
        manifest["content_scripts"] = [
            {
                "matches": ["*://*/*"],
                "js": ["content.js"],
                "world": "MAIN",
                "all_frames": True,
            }
        ]
        _, rules, payload = self.rules_for(manifest)
        self.assertEqual(
            rules,
            {
                "EXT-BROAD-HOST-PERMISSION",
                "EXT-BROAD-OPTIONAL-HOST",
                "EXT-BROAD-CONTENT-MATCH",
                "EXT-CONTENT-MAIN-WORLD",
                "EXT-CONTENT-ALL-FRAMES",
            },
        )
        self.assertEqual(payload["summary"]["by_severity"]["high"], 1)

    def test_firefox_style_host_patterns_in_permissions(self) -> None:
        manifest = manifest_copy()
        manifest.pop("host_permissions")
        manifest["permissions"] = ["storage", "*://*/*"]
        _, rules, _ = self.rules_for(manifest)
        self.assertEqual(rules, {"EXT-BROAD-HOST-PERMISSION"})

    def test_web_accessible_and_externally_connectable(self) -> None:
        manifest = manifest_copy()
        manifest["web_accessible_resources"] = [
            {"resources": ["assets/logo.png"], "matches": ["<all_urls>"]}
        ]
        manifest["externally_connectable"] = {"matches": ["*://*/*"]}
        _, rules, _ = self.rules_for(manifest)
        self.assertEqual(rules, {"EXT-WEB-ACCESSIBLE-WIDE", "EXT-EXTERNALLY-CONNECTABLE-OPEN"})

        legacy = manifest_copy()
        legacy["manifest_version"] = 2
        legacy.pop("host_permissions")
        legacy["web_accessible_resources"] = ["assets/logo.png"]
        _, rules, _ = self.rules_for(legacy)
        self.assertEqual(rules, {"EXT-MV2-LEGACY", "EXT-WEB-ACCESSIBLE-WIDE"})

        missing_matches = manifest_copy()
        missing_matches["web_accessible_resources"] = [{"resources": ["assets/logo.png"]}]
        _, rules, _ = self.rules_for(missing_matches)
        self.assertEqual(rules, {"EXT-WEB-ACCESSIBLE-WIDE"})

    def test_csp_variants(self) -> None:
        manifest = manifest_copy()
        manifest["content_security_policy"] = {
            "extension_pages": (
                "script-src 'self' 'unsafe-eval' 'unsafe-inline' https://cdn.example 'wasm-unsafe-eval'"
            )
        }
        _, rules, _ = self.rules_for(manifest)
        self.assertEqual(
            rules,
            {
                "EXT-CSP-UNSAFE-EVAL",
                "EXT-CSP-UNSAFE-INLINE",
                "EXT-CSP-REMOTE-SOURCE",
                "EXT-CSP-WASM-UNSAFE-EVAL",
            },
        )

        mv2 = manifest_copy()
        mv2["manifest_version"] = 2
        mv2.pop("host_permissions")
        mv2["content_security_policy"] = "script-src 'self' 'unsafe-eval'"
        _, rules, _ = self.rules_for(mv2)
        self.assertEqual(rules, {"EXT-MV2-LEGACY", "EXT-CSP-UNSAFE-EVAL"})

    def test_sensitive_permissions(self) -> None:
        manifest = manifest_copy()
        manifest["permissions"] = [
            "storage",
            "nativeMessaging",
            "debugger",
            "proxy",
            "clipboardRead",
            "management",
            "history",
        ]
        _, rules, _ = self.rules_for(manifest)
        self.assertEqual(
            rules,
            {
                "EXT-NATIVE-MESSAGING",
                "EXT-DEBUGGER",
                "EXT-PROXY",
                "EXT-CLIPBOARD-READ",
                "EXT-MANAGEMENT",
                "EXT-HISTORY",
            },
        )

    def test_webrequest_and_cookies_require_broad_host(self) -> None:
        narrow = manifest_copy()
        narrow["permissions"] = ["cookies", "webRequestBlocking", "storage"]
        _, rules, _ = self.rules_for(narrow)
        self.assertEqual(rules, set())

        broad = manifest_copy()
        broad["permissions"] = ["cookies", "webRequestBlocking", "storage"]
        broad["host_permissions"] = ["<all_urls>"]
        _, rules, _ = self.rules_for(broad)
        self.assertEqual(
            rules,
            {"EXT-BROAD-HOST-PERMISSION", "EXT-COOKIES-BROAD", "EXT-WEBREQUEST-BLOCKING-BROAD"},
        )

    def test_update_url_transport(self) -> None:
        insecure = manifest_copy()
        insecure["update_url"] = "http://updates.example.com/ext.xml"
        _, rules, _ = self.rules_for(insecure)
        self.assertEqual(rules, {"EXT-UPDATE-URL-INSECURE"})

        secure = manifest_copy()
        secure["update_url"] = "https://updates.example.com/ext.xml"
        _, rules, _ = self.rules_for(secure)
        self.assertEqual(rules, set())

    def test_incomplete_manifest(self) -> None:
        code, rules, payload = self.rules_for({"name": "", "manifest_version": 99})
        self.assertEqual(code, 0)
        self.assertEqual(rules, {"EXT-INCOMPLETE-MANIFEST"})
        message = payload["findings"][0]["message"]
        self.assertIn("manifest_version", message)
        self.assertIn("name", message)
        self.assertIn("version", message)

    def test_directory_scan_and_optional_permission_broad(self) -> None:
        good = self.root / "good"
        good.mkdir()
        (good / "manifest.json").write_text(json.dumps(manifest_copy()), encoding="utf-8")
        bad = self.root / "bad"
        bad.mkdir()
        manifest = manifest_copy()
        manifest["optional_permissions"] = ["*://*/*"]
        (bad / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        (bad / "notes.json").write_text(json.dumps({"hello": "world"}), encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        rules = {item["rule"] for item in payload["findings"]}
        self.assertEqual(rules, {"EXT-BROAD-OPTIONAL-HOST"})

    def test_bad_input_returns_two(self) -> None:
        broken = self.root / "broken.json"
        broken.write_text("{not json", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(broken), "--json"])
        self.assertEqual(code, 2)

        unrelated = self.write({"hello": "world"}, "unrelated.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(unrelated), "--json"])
        self.assertEqual(code, 2)

        path = self.write(manifest_copy())
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "high"])
        self.assertEqual(code, 0)
        code, _, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
