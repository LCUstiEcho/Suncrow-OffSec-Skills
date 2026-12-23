"""Tests for skills/suncrow-scan-ops/scripts/check_deploy_config.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("suncrow-scan-ops", "check_deploy_config.py")

SAFE_COMPOSE = """\
services:
  db:
    image: postgres:16.2
    environment:
      POSTGRES_PASSWORD: "${DB_PASSWORD:?set in .env}"
    ports:
      - "127.0.0.1:5432:5432"
  app:
    image: registry.example.test/suncrow:1.4.0
"""

UNSAFE_COMPOSE = """\
services:
  db:
    image: postgres:16.2
    ports:
      - "5432:5432"
    environment:
      POSTGRES_PASSWORD: postgres
  cache:
    image: redis
    privileged: true
    network_mode: host
    volumes:
      - "/var/run/docker.sock:/var/run/docker.sock"
  api:
    image: registry.example.test/app:latest
    environment:
      API_TOKEN: literal-token-value
"""


class CheckDeployConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_safe_deployment_passes(self) -> None:
        compose = self.write("docker-compose.yml", SAFE_COMPOSE)
        env = self.write(".env", "APP_ENV=production\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(compose), "--path", str(env), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_compose_hits_rules(self) -> None:
        path = self.write("docker-compose.yml", UNSAFE_COMPOSE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        findings = json.loads(out)["findings"]
        rules = {item["rule"] for item in findings}
        self.assertEqual(
            rules,
            {
                "OPS-PUBLIC-ADMIN-PORT",
                "OPS-PRIVILEGED",
                "OPS-HOST-NETWORK",
                "OPS-DOCKER-SOCK",
                "OPS-WEAK-DEFAULT-CREDENTIAL",
                "OPS-SECRET-LITERAL",
                "OPS-LATEST-TAG",
            },
        )
        self.assertEqual([item["rule"] for item in findings].count("OPS-LATEST-TAG"), 2)
        self.assertNotIn("literal-token-value", out)

    def test_env_file_checks(self) -> None:
        env = self.write(".env", "POSTGRES_PASSWORD=changeme\nAPI_TOKEN=real-looking-secret-token\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(env), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"OPS-WEAK-DEFAULT-CREDENTIAL", "OPS-SECRET-LITERAL"})
        self.assertNotIn("real-looking-secret-token", out)

    def test_unrecognised_or_broken_returns_2(self) -> None:
        other = self.write("notes.yml", "hello: world\n")
        code, _, _ = run_checker(CHECKER, ["--path", str(other)])
        self.assertEqual(code, 2)
        broken = self.write("docker-compose.yml", "services: [unclosed\n")
        code, _, _ = run_checker(CHECKER, ["--path", str(broken)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
