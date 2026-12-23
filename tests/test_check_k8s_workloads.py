"""Tests for skills/cloud-container-review/scripts/check_k8s_workloads.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("cloud-container-review", "check_k8s_workloads.py")

SECURE = """\
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  namespace: prod
spec:
  template:
    spec:
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: app
          image: registry.example.test/web:1.4.2
          securityContext:
            allowPrivilegeEscalation: false
            privileged: false
            capabilities:
              drop: ["ALL"]
"""

INSECURE = """\
apiVersion: v1
kind: Pod
metadata:
  name: debug
spec:
  hostNetwork: true
  hostPID: true
  volumes:
    - name: host
      hostPath:
        path: /
  containers:
    - name: shell
      image: busybox:latest
      securityContext:
        privileged: true
        runAsUser: 0
        capabilities:
          add: ["SYS_ADMIN", "NET_RAW", "ALL"]
      ports:
        - containerPort: 80
          hostPort: 8080
"""


class CheckK8sWorkloadsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_hardened_deployment_passes(self) -> None:
        path = self.write("deploy.yaml", SECURE)
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_insecure_pod_hits_all_rules(self) -> None:
        path = self.write("pod.yaml", INSECURE)
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertTrue(
            {
                "K8S-PRIVILEGED",
                "K8S-HOSTPATH",
                "K8S-HOSTNETWORK",
                "K8S-HOST-NAMESPACE",
                "K8S-PRIV-ESC",
                "K8S-RUN-AS-ROOT",
                "K8S-CAP-SYS-ADMIN",
                "K8S-CAP-ALL",
                "K8S-CAP-NET-RAW",
                "K8S-HOSTPORT",
                "K8S-IMAGE-LATEST",
                "K8S-SECCOMP-UNSET",
            }.issubset(rules)
        )

    def test_cronjob_and_multi_doc(self) -> None:
        cron = """\
apiVersion: batch/v1
kind: CronJob
metadata:
  name: nightly
spec:
  jobTemplate:
    spec:
      template:
        spec:
          containers:
            - name: job
              image: registry.example.test/job:2.0
"""
        path = self.write("multi.yaml", "---\n" + SECURE + "---\n" + cron)
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["workloads"], 2)
        self.assertIn("K8S-RUN-AS-NONROOT-UNSET", out)
        self.assertIn("K8S-SECCOMP-UNSET", out)

    def test_no_workload_returns_2(self) -> None:
        path = self.write("svc.yaml", "apiVersion: v1\nkind: Service\nmetadata:\n  name: api\n")
        code, out, _ = run_checker(CHECKER, ["--manifest", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no supported Kubernetes workload", out)

    def test_broken_yaml_returns_2(self) -> None:
        path = self.write("bad.yaml", "kind: Pod\n  spec: [unclosed\n")
        code, _, _ = run_checker(CHECKER, ["--manifest", str(path)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
