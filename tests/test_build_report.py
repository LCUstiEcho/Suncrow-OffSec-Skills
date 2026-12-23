"""Tests for skills/pentest-report/scripts/build_report.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("pentest-report", "build_report.py")


class BuildReportTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "findings.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_clean_findings_render_markdown(self) -> None:
        path = self.write(
            [
                {
                    "id": "F-1",
                    "title": "SQL injection in login",
                    "severity": "critical",
                    "asset": "shop.example.test",
                    "status": "confirmed",
                    "evidence": "paired request/response in PoE #7",
                    "impact": "authentication bypass",
                    "remediation": "parameterised queries",
                }
            ]
        )
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--title", "ACME Q1"])
        self.assertEqual(code, 0)
        self.assertIn("# ACME Q1", out)
        self.assertIn("### 1. [CRITICAL] SQL injection in login", out)
        self.assertIn("Confirmed with evidence: 1", out)
        self.assertIn("None detected by the offline checks.", out)

    def test_gaps_are_reported_and_fail_on_works(self) -> None:
        path = self.write([{"title": "Broken thing", "severity": "high", "status": "confirmed"}])
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        payload = json.loads(out)
        rules = {gap["rule"] for gap in payload["gaps"]}
        self.assertIn("RPT-MISSING-EVIDENCE", rules)
        self.assertIn("RPT-MISSING-IMPACT", rules)
        self.assertIn("RPT-MISSING-REMEDIATION", rules)
        self.assertIn("RPT-MISSING-ID", rules)
        self.assertIn("RPT-MISSING-ASSET", rules)

    def test_output_file_is_written(self) -> None:
        path = self.write([{"id": "F-2", "title": "T", "severity": "low", "asset": "a", "evidence": "e",
                            "impact": "i", "remediation": "r"}])
        target = self.root / "report.md"
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--output", str(target)])
        self.assertEqual(code, 0)
        self.assertIn("wrote", out)
        self.assertIn("### 1. [LOW] T", target.read_text(encoding="utf-8"))

    def test_sorted_by_severity(self) -> None:
        path = self.write(
            [
                {"id": "F-1", "title": "low one", "severity": "low", "asset": "a", "evidence": "e",
                 "impact": "i", "remediation": "r"},
                {"id": "F-2", "title": "high one", "severity": "high", "asset": "a", "evidence": "e",
                 "impact": "i", "remediation": "r"},
            ]
        )
        code, out, _ = run_checker(CHECKER, ["--findings", str(path)])
        self.assertEqual(code, 0)
        self.assertLess(out.index("[HIGH] high one"), out.index("[LOW] low one"))

    def test_invalid_json_returns_2(self) -> None:
        path = self.root / "bad.json"
        path.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--findings", str(path)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
