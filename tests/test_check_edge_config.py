"""Tests for skills/web-edge-review/scripts/check_edge_config.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("web-edge-review", "check_edge_config.py")

SAFE = """\
proxy_cache_path /var/cache/nginx keys_zone=app:10m;
server {
    listen 443 ssl;
    server_name app.example.test;
    location / {
        proxy_cache app;
        proxy_cache_key "$scheme$host$request_method$request_uri";
        proxy_no_cache $http_authorization;
        proxy_cache_bypass $http_authorization;
        proxy_ignore_headers X-Accel-Expires;
        proxy_pass http://backend;
    }
}
"""

UNSAFE = """\
proxy_cache_path /var/cache/nginx keys_zone=app:10m;
set_real_ip_from 0.0.0.0/0;
server {
    listen 443 ssl;
    server_name _;
    merge_slashes off;
    location / {
        proxy_cache app;
        proxy_cache_key "$request_uri";
        proxy_ignore_headers Set-Cookie Vary;
        proxy_pass http://backend;
    }
}
"""


class CheckEdgeConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_safe_config_passes(self) -> None:
        path = self.write("nginx.conf", SAFE)
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_config_hits_rules(self) -> None:
        path = self.write("nginx.conf", UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "EDGE-REALIP-ANY",
                "EDGE-CACHE-IGNORE-COOKIE",
                "EDGE-CACHE-KEY-URI-ONLY",
                "EDGE-CACHE-AUTH-UNSET",
                "EDGE-MERGE-SLASHES-OFF",
                "EDGE-DEFAULT-HOST",
            },
        )

    def test_traefik_forwarded_headers_insecure(self) -> None:
        path = self.write("traefik.yml", "entryPoints:\n  web:\n    forwardedHeaders:\n      insecure: true\n")
        code, out, _ = run_checker(CHECKER, ["--config", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules, ["EDGE-REALIP-ANY"])

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--config", str(self.root / "missing.conf")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
