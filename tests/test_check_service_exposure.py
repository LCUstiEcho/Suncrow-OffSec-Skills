"""Tests for skills/network-service-review/scripts/check_service_exposure.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("network-service-review", "check_service_exposure.py")

SAFE_COMPOSE = """\
services:
  db:
    image: postgres:16
    ports:
      - "127.0.0.1:5432:5432"
  app:
    image: registry.example.test/app:1.2.3
"""

UNSAFE_COMPOSE = """\
services:
  db:
    image: postgres:16
    ports:
      - "5432:5432"
  cache:
    image: redis:7
    ports:
      - "6379:6379"
  agent:
    image: registry.example.test/agent:1.0
    privileged: true
    network_mode: host
    volumes:
      - "/var/run/docker.sock:/var/run/docker.sock"
"""

SS_TEXT = """\
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
LISTEN 0      128    0.0.0.0:22         0.0.0.0:*
LISTEN 0      128    127.0.0.1:5432     0.0.0.0:*
LISTEN 0      128    [::]:6379          [::]:*
"""


class CheckServiceExposureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_loopback_published_compose_passes(self) -> None:
        path = self.write("docker-compose.yml", SAFE_COMPOSE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_exposed_compose_hits_rules(self) -> None:
        path = self.write("docker-compose.yml", UNSAFE_COMPOSE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        findings = json.loads(out)["findings"]
        rules = [item["rule"] for item in findings]
        self.assertEqual(rules.count("NET-SVC-MGMT-EXPOSED"), 2)
        self.assertEqual(rules.count("NET-SVC-PUBLIC-BIND"), 2)
        self.assertEqual(rules.count("NET-SVC-PRIVILEGED"), 1)
        self.assertEqual(rules.count("NET-SVC-HOST-NETWORK"), 1)
        self.assertEqual(rules.count("NET-SVC-DOCKER-SOCK"), 1)

    def test_kubernetes_nodeport_with_management_port(self) -> None:
        text = (
            "apiVersion: v1\nkind: Service\nmetadata:\n  name: db\nspec:\n  type: NodePort\n"
            "  externalIPs: [\"203.0.113.5\"]\n  ports:\n    - port: 5432\n      targetPort: 5432\n"
        )
        path = self.write("svc.yaml", text)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"NET-SVC-MGMT-EXPOSED", "NET-SVC-PUBLIC-BIND", "NET-SVC-EXTERNAL-IPS"})

    def test_ss_output(self) -> None:
        path = self.write("ss.txt", SS_TEXT)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        findings = json.loads(out)["findings"]
        rules = [item["rule"] for item in findings]
        self.assertEqual(rules.count("NET-SVC-PUBLIC-BIND"), 2)
        self.assertEqual(rules.count("NET-SVC-MGMT-EXPOSED"), 2)

    def test_unrecognised_returns_2(self) -> None:
        path = self.write("other.yaml", "hello: world\n")
        code, _, _ = run_checker(CHECKER, ["--path", str(path)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
