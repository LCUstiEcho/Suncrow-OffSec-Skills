"""Tests for skills/cicd-pipeline-review/scripts/check_workflows.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("cicd-pipeline-review", "check_workflows.py")

SHA = "0123456789abcdef0123456789abcdef01234567"

SAFE = f"""\
name: ci
on: [push]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@{SHA}
      - uses: actions/setup-python@{SHA}
        with:
          python-version: "3.12"
      - run: python -m unittest
"""

UNSAFE = """\
name: pr
on: pull_request_target
permissions: write-all
jobs:
  build:
    runs-on: self-hosted
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}
      - run: echo "${{ github.event.pull_request.title }}"
      - uses: some/action@main
"""


class CheckWorkflowsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_pinned_workflow_passes(self) -> None:
        path = self.write("ci.yml", SAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_workflow_hits_rules(self) -> None:
        path = self.write("pr.yml", UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        findings = json.loads(out)["findings"]
        rules = [item["rule"] for item in findings]
        for rule in (
            "CICD-PULL-REQUEST-TARGET",
            "CICD-UNTRUSTED-CHECKOUT",
            "CICD-SCRIPT-INJECTION",
            "CICD-PERMISSIONS-WRITE-ALL",
            "CICD-SELF-HOSTED",
        ):
            self.assertIn(rule, rules)
        self.assertEqual(rules.count("CICD-ACTION-UNPINNED"), 2)

    def test_missing_permissions_is_info(self) -> None:
        path = self.write(
            "ci.yml",
            f"on: push\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@{SHA}\n",
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules, ["CICD-NO-TOPLEVEL-PERMISSIONS"])

    def test_gitlab_curl_pipe_shell(self) -> None:
        path = self.write(".gitlab-ci.yml", "test:\n  script:\n    - curl https://example.test/install.sh | sh\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules, ["CICD-CURL-PIPE-SH"])

    def test_unrecognised_or_broken_returns_2(self) -> None:
        other = self.write("other.yml", "hello: world\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(other), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no recognised GitHub Actions", out)
        broken = self.write("broken.yml", "jobs: [unclosed\n")
        code, _, _ = run_checker(CHECKER, ["--path", str(broken)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
