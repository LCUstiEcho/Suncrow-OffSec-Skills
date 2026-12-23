"""Tests for skills/crypto-tls-review/scripts/check_tls_config.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("crypto-tls-review", "check_tls_config.py")

SAFE_NGINX = """\
server {
    listen 443 ssl;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5:!3DES;
    add_header Strict-Transport-Security "max-age=31536000" always;
}
"""


class CheckTlsConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_hardened_nginx_passes(self) -> None:
        path = self.write("nginx.conf", SAFE_NGINX)
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_legacy_protocol_weak_cipher_no_hsts(self) -> None:
        path = self.write(
            "nginx.conf",
            "server {\n  listen 443 ssl;\n  ssl_protocols TLSv1 TLSv1.1 TLSv1.2;\n  ssl_ciphers RC4-SHA:3DES;\n}\n",
        )
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"TLS-LEGACY-PROTOCOL", "TLS-WEAK-CIPHER", "TLS-NO-HSTS"})

    def test_verify_off_variants(self) -> None:
        go = self.write("client.go", "cfg := &tls.Config{InsecureSkipVerify: true}\n")
        js = self.write("client.js", "const agent = new https.Agent({ rejectUnauthorized: false });\n")
        code, out, _ = run_checker(CHECKER, ["--config", str(go), "--config", str(js), "--json"])
        self.assertEqual(code, 0)
        findings = json.loads(out)["findings"]
        self.assertEqual([item["rule"] for item in findings], ["TLS-VERIFY-OFF", "TLS-VERIFY-OFF"])

    def test_go_legacy_min_version_and_java_protocols(self) -> None:
        go = self.write("old.go", "cfg := &tls.Config{MinVersion: tls.VersionTLS10}\n")
        java = self.write("Server.java", 'sslContext.getDefaultSSLParameters().setProtocols(new String[]{"TLSv1"});\n')
        code, out, _ = run_checker(CHECKER, ["--config", str(go), "--config", str(java), "--json"])
        self.assertEqual(code, 0)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules.count("TLS-LEGACY-PROTOCOL"), 2)

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--config", str(self.root / "nope.conf")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
