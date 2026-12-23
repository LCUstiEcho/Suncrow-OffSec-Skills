"""Tests for skills/client-storage-review/scripts/check_client_storage.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("client-storage-review", "check_client_storage.py")

SAFE = """\
// token kept in the platform keychain wrapper, never in web storage
await SecureStore.setItem("auth_token", token, { requireAuthentication: true });
Log.d("Auth", "login completed");
"""


class CheckClientStorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_safe_code_passes(self) -> None:
        path = self.write("auth.ts", SAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_plaintext_storage_and_logging(self) -> None:
        path = self.write(
            "app.js",
            'localStorage.setItem("auth_token", token);\n'
            'console.log("session token", token);\n'
            'const prefs = getSharedPreferences("app", 0);\nprefs.edit().putString("password", pwd).apply();\n',
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules.count("STORAGE-PLAINTEXT-TOKEN"), 2)
        self.assertEqual(rules.count("STORAGE-LOG-SECRET"), 1)

    def test_shared_preferences_read_is_not_mistaken_for_a_write(self) -> None:
        path = self.write(
            "Auth.kt",
            'val prefs = getSharedPreferences("auth", Context.MODE_PRIVATE)\n'
            'val password = prefs.getString("password", null)\n',
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_insecure_keychain_and_webview_debug(self) -> None:
        path = self.write(
            "App.kt",
            'query.put(KEYCHAIN_ACCESS, kSecAttrAccessibleAlways);\n'
            "WebView.setWebContentsDebuggingEnabled(true);\n",
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"STORAGE-INSECURE-KEYCHAIN", "STORAGE-WEBVIEW-DEBUG"})

    def test_comments_ignored_and_missing_path(self) -> None:
        path = self.write("app.js", '// localStorage.setItem("token", token);\n')
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)
        code, _, _ = run_checker(CHECKER, ["--path", str(self.root / "missing.js")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
