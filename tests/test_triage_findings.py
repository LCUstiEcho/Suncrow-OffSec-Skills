"""Tests for skills/vuln-triage/scripts/triage_findings.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("vuln-triage", "triage_findings.py")


class TriageFindingsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, data: object) -> Path:
        path = self.root / name
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        return path

    def test_clean_findings_pass(self) -> None:
        path = self.write(
            "findings.json",
            [
                {
                    "id": "F-1",
                    "title": "Stored XSS in profile",
                    "severity": "high",
                    "asset": "app.example.test",
                    "cvss": 8.1,
                    "status": "confirmed",
                    "evidence": "request/response pair in PoE #12",
                }
            ],
        )
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertIn('"findings": 0', out)

    def test_duplicate_id_and_title(self) -> None:
        path = self.write(
            "findings.json",
            [
                {"id": "F-1", "title": "SQLi", "severity": "high", "asset": "a"},
                {"id": "F-1", "title": "SQLi", "severity": "high", "asset": "a"},
            ],
        )
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertIn("TR-DUP-ID", out)
        self.assertIn("TR-DUP-TITLE", out)

    def test_confirmed_without_evidence_is_high(self) -> None:
        path = self.write(
            "findings.json",
            [{"id": "F-2", "title": "Authz bypass", "severity": "high", "asset": "a", "status": "confirmed"}],
        )
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        self.assertIn("TR-EVIDENCE-MISSING", out)

    def test_schema_and_cvss_checks(self) -> None:
        path = self.write(
            "findings.json",
            [
                {"title": "No id", "severity": "Moderate", "cvss": 9.5},
                {"id": "F-3", "title": "Bad sev", "severity": "urgent", "asset": "a", "cvss": 99},
            ],
        )
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--json"])
        self.assertEqual(code, 0)
        for rule in ("TR-SCHEMA-ID", "TR-SCHEMA-ASSET", "TR-CVSS-MISMATCH", "TR-SEV-INVALID", "TR-CVSS-INVALID"):
            self.assertIn(rule, out)

    def test_jsonl_and_status_unknown(self) -> None:
        path = self.write(
            "findings.jsonl",
            '{"id":"F-4","title":"t","severity":"low","asset":"a","status":"waiting-for-vendor"}\n',
        )
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertIn("TR-STATUS-UNKNOWN", out)

    def test_invalid_json_returns_2(self) -> None:
        path = self.write("broken.json", "{not json")
        code, out, _ = run_checker(CHECKER, ["--findings", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("errors", out)

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--findings", str(self.root / "nope.json")])
        self.assertEqual(code, 2)

    def test_list_rules(self) -> None:
        code, out, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)
        self.assertIn("TR-EVIDENCE-MISSING", out)


if __name__ == "__main__":
    unittest.main()
