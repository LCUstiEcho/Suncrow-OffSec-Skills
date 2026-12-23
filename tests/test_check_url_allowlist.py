"""Tests for skills/web-ssrf-review/scripts/check_url_allowlist.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("web-ssrf-review", "check_url_allowlist.py")

SAFE = """\
import ipaddress
import socket
from urllib.parse import urlparse

ALLOWED_HOSTS = {"api.example.test"}

def fetch(user_url):
    host = urlparse(user_url).hostname
    if host not in ALLOWED_HOSTS:
        raise ValueError("host not allowed")
    address = socket.gethostbyname(host)
    if ipaddress.ip_address(address).is_private:
        raise ValueError("private address")
    return requests.get(f"https://{host}/", timeout=5, allow_redirects=False)
"""

UNSAFE = """\
resp = requests.get(request.args["url"], allow_redirects=True)
resp2 = requests.get(user_url)
ALLOWED_HOSTS = ["*"]
if not target.startswith("https://"):
    raise ValueError("bad scheme")
BLOCKLIST = ["127.0.0.1", "localhost"]
"""


class CheckUrlAllowlistTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_allowlisted_fetch_passes(self) -> None:
        path = self.write("fetcher.py", SAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_weak_validation_hits_rules(self) -> None:
        path = self.write("fetcher.py", UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        findings = json.loads(out)["findings"]
        rules = [item["rule"] for item in findings]
        self.assertEqual(rules.count("SSRF-FETCH-INPUT"), 2)
        self.assertEqual(rules.count("SSRF-REDIRECTS-ON"), 1)
        self.assertEqual(rules.count("SSRF-ALLOWLIST-WILDCARD"), 1)
        self.assertEqual(rules.count("SSRF-STARTSWITH-VALIDATION"), 1)
        self.assertEqual(rules.count("SSRF-BLOCKLIST-ONLY"), 1)

    def test_multiline_session_fetch_with_json_input_is_flagged(self) -> None:
        path = self.write(
            "fetcher.py",
            "def proxy(session):\n"
            "    return session.get(\n"
            '        request.get_json()["url"],\n'
            "        allow_redirects=False,\n"
            "    )\n",
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        findings = json.loads(out)["findings"]
        rules = [item["rule"] for item in findings]
        self.assertEqual(rules.count("SSRF-FETCH-INPUT"), 1)

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--path", str(self.root / "missing.py")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
