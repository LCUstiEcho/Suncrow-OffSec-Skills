"""Tests for skills/electron-security-review/scripts/check_electron_posture.py."""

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

CHECKER = load_checker("electron-security-review", "check_electron_posture.py")

SAFE_WINDOW = {
    "name": "main",
    "node_integration": False,
    "context_isolation": True,
    "sandbox": True,
    "web_security": True,
    "allow_running_insecure_content": False,
    "webview_tag": False,
    "remote_module": False,
    "preload": "preload.js",
    "preload_exposes_ipc": False,
    "preload_generic_bridge": False,
    "csp": "default-src 'self'; script-src 'self'",
    "loads_remote_content": False,
    "navigation_allowlist": True,
    "new_window_handler": "deny",
    "permission_handler": "deny",
    "devtools_production": False,
    "external_links_validated": True,
}

SAFE_APP = {
    "app": "desktop-client",
    "environment": "production",
    "electron_version": "31.3.0",
    "electron_supported": True,
    "windows": [SAFE_WINDOW],
    "ipc": {
        "sender_validated": True,
        "arguments_validated": True,
        "channel_allowlist": True,
    },
    "fuses": {
        "run_as_node": False,
        "node_options": False,
        "node_cli_inspect": False,
        "asar_integrity": True,
        "only_load_app_from_asar": True,
    },
    "updates": {
        "enabled": True,
        "signed": True,
        "signature_verified": True,
        "https": True,
    },
    "protocols": [
        {"name": "app", "validates_input": True, "allowlist": True},
    ],
    "session": {"partition_isolated": True},
}


def app_copy() -> dict:
    return copy.deepcopy(SAFE_APP)


class CheckElectronPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "electron.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_hardened_app_passes(self) -> None:
        code, rules, payload = self.rules_for(app_copy())
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)
        self.assertEqual(payload["summary"]["findings"], 0)

    def test_renderer_isolation_flags(self) -> None:
        app = app_copy()
        window = app["windows"][0]
        window["node_integration"] = True
        window["context_isolation"] = False
        window["sandbox"] = False
        window["web_security"] = False
        window["allow_running_insecure_content"] = True
        window["webview_tag"] = True
        window["remote_module"] = True
        _, rules, _ = self.rules_for(app)
        self.assertEqual(
            rules,
            {
                "ELEC-NODE-INTEGRATION",
                "ELEC-CONTEXT-ISOLATION",
                "ELEC-SANDBOX-DISABLED",
                "ELEC-WEB-SECURITY-DISABLED",
                "ELEC-INSECURE-CONTENT",
                "ELEC-WEBVIEW-TAG",
                "ELEC-REMOTE-MODULE",
            },
        )

    def test_preload_exposures(self) -> None:
        app = app_copy()
        window = app["windows"][0]
        window["preload_exposes_ipc"] = True
        window["preload_generic_bridge"] = True
        _, rules, _ = self.rules_for(app)
        self.assertEqual(rules, {"ELEC-PRELOAD-IPC-EXPOSURE", "ELEC-PRELOAD-GENERIC-BRIDGE"})

        no_preload = app_copy()
        no_preload["windows"][0]["preload"] = ""
        no_preload["windows"][0]["preload_exposes_ipc"] = True
        _, rules, _ = self.rules_for(no_preload)
        self.assertEqual(rules, set())

    def test_csp_gaps(self) -> None:
        missing = app_copy()
        missing["windows"][0]["csp"] = ""
        unsafe = app_copy()
        unsafe["windows"][0]["csp"] = "default-src 'self'; script-src 'self' 'unsafe-eval' 'unsafe-inline' https://cdn.example"
        inline = app_copy()
        inline["windows"][0]["csp"] = "script-src 'self' 'unsafe-inline'"
        _, rules, _ = self.rules_for([missing, unsafe, inline])
        self.assertEqual(rules, {"ELEC-CSP-MISSING", "ELEC-CSP-UNSAFE", "ELEC-CSP-UNSAFE-INLINE"})

    def test_navigation_window_permission_devtools_external(self) -> None:
        app = app_copy()
        window = app["windows"][0]
        window["navigation_allowlist"] = False
        window["new_window_handler"] = "allow"
        window["permission_handler"] = "allow"
        window["devtools_production"] = True
        window["external_links_validated"] = False
        _, rules, _ = self.rules_for(app)
        self.assertEqual(
            rules,
            {
                "ELEC-NAVIGATION-UNRESTRICTED",
                "ELEC-NEW-WINDOW-UNHANDLED",
                "ELEC-PERMISSION-HANDLER-MISSING",
                "ELEC-DEVTOOLS-PRODUCTION",
                "ELEC-EXTERNAL-LINK-UNVALIDATED",
            },
        )

    def test_remote_content(self) -> None:
        app = app_copy()
        app["windows"][0]["loads_remote_content"] = True
        _, rules, _ = self.rules_for(app)
        self.assertEqual(rules, {"ELEC-REMOTE-CONTENT"})

    def test_ipc_unvalidated(self) -> None:
        app = app_copy()
        app["ipc"] = {"sender_validated": False, "arguments_validated": False, "channel_allowlist": False}
        _, rules, _ = self.rules_for(app)
        self.assertEqual(
            rules,
            {"ELEC-IPC-SENDER-UNVALIDATED", "ELEC-IPC-ARGS-UNVALIDATED", "ELEC-IPC-CHANNEL-WIDE"},
        )

    def test_fuses(self) -> None:
        app = app_copy()
        app["fuses"] = {
            "run_as_node": True,
            "node_options": True,
            "node_cli_inspect": True,
            "asar_integrity": False,
            "only_load_app_from_asar": False,
        }
        _, rules, payload = self.rules_for(app)
        self.assertEqual(
            rules,
            {
                "ELEC-FUSE-NODE-CAPABLE",
                "ELEC-FUSE-INSPECT",
                "ELEC-ASAR-INTEGRITY-OFF",
                "ELEC-LOAD-OUTSIDE-ASAR",
            },
        )
        self.assertEqual(payload["summary"]["by_severity"]["low"], 2)

    def test_updates_and_protocols(self) -> None:
        app = app_copy()
        app["updates"] = {"enabled": True, "signed": False, "signature_verified": False, "https": False}
        app["protocols"] = [
            {"name": "app", "validates_input": False, "allowlist": True},
            {"name": "deep", "validates_input": True, "allowlist": False},
            {"name": "ok", "validates_input": True, "allowlist": True},
        ]
        _, rules, payload = self.rules_for(app)
        self.assertEqual(rules, {"ELEC-UPDATE-UNVERIFIED", "ELEC-UPDATE-TRANSPORT", "ELEC-PROTOCOL-UNVALIDATED"})
        messages = [item["message"] for item in payload["findings"] if item["rule"] == "ELEC-PROTOCOL-UNVALIDATED"]
        self.assertEqual(len(messages), 2)
        self.assertTrue(any("'app'" in message for message in messages))
        self.assertTrue(any("'deep'" in message for message in messages))

        disabled = app_copy()
        disabled["updates"] = {"enabled": False, "signed": False, "signature_verified": False, "https": False}
        _, rules, _ = self.rules_for(disabled)
        self.assertEqual(rules, set())

    def test_session_and_runtime_version(self) -> None:
        app = app_copy()
        app["session"] = {"partition_isolated": False}
        app["electron_supported"] = False
        app["electron_version"] = "22.3.0"
        _, rules, _ = self.rules_for(app)
        self.assertEqual(rules, {"ELEC-SESSION-NOT-ISOLATED", "ELEC-ELECTRON-UNSUPPORTED"})

        eol = app_copy()
        eol["electron_eol"] = True
        _, rules, _ = self.rules_for(eol)
        self.assertEqual(rules, {"ELEC-ELECTRON-UNSUPPORTED"})

    def test_incomplete_posture_is_flagged(self) -> None:
        code, rules, payload = self.rules_for({"app": "minimal"})
        self.assertEqual(code, 0)
        self.assertIn("ELEC-INCOMPLETE-POSTURE", rules)
        message = next(item["message"] for item in payload["findings"] if item["rule"] == "ELEC-INCOMPLETE-POSTURE")
        self.assertIn("node_integration", message)
        self.assertIn("ipc.sender_validated", message)

        path = self.write({"app": "minimal"}, "minimal.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "info"])
        self.assertEqual(code, 1)

    def test_jsonl_combined_input_and_fail_on(self) -> None:
        bad = app_copy()
        bad["windows"][0]["web_security"] = False
        path = self.root / "combined.jsonl"
        path.write_text(json.dumps(app_copy()) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "high", "--json"])
        self.assertEqual(code, 1)

    def test_bad_input_returns_two(self) -> None:
        path = self.root / "broken.json"
        path.write_text("{not json", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 2)

        unknown = self.write({"unrelated": True}, "unknown.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(unknown), "--json"])
        self.assertEqual(code, 2)

        code, _, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
