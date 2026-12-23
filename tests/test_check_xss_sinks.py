"""Tests for skills/web-xss-review/scripts/check_xss_sinks.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("web-xss-review", "check_xss_sinks.py")

SAFE = """\
el.textContent = userInput;
const staticMarkup = "<b>ok</b>";
el.innerHTML = "<b>static</b>";
const csp = "default-src 'self'; script-src 'self'";
"""

UNSAFE = """\
el.innerHTML = userInput;
el2.innerHTML = "<b>static</b>";
el3.innerHTML = "<b>" + userInput;
root.innerHTML = html;
const view = <div dangerouslySetInnerHTML={{__html: html}} />;
eval(code);
const csp = "default-src 'self'; script-src 'unsafe-inline' 'unsafe-eval' *";
"""


class CheckXssSinksTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_safe_render_and_csp_pass(self) -> None:
        path = self.write("app.js", SAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_sinks_and_csp(self) -> None:
        path = self.write("app.jsx", UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        findings = json.loads(out)["findings"]
        rules = [item["rule"] for item in findings]
        self.assertEqual(rules.count("XSS-HTML-SINK"), 3)
        self.assertEqual(rules.count("XSS-FRAMEWORK-DANGEROUS"), 1)
        self.assertEqual(rules.count("XSS-EVAL"), 1)
        self.assertEqual(rules.count("XSS-CSP-UNSAFE-INLINE"), 1)
        self.assertEqual(rules.count("XSS-CSP-UNSAFE-EVAL"), 1)
        self.assertEqual(rules.count("XSS-CSP-WILDCARD"), 1)
        sources = {item["source"] for item in findings if item["rule"] == "XSS-HTML-SINK"}
        self.assertNotIn(f"{path}:2", sources)

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--path", str(self.root / "nope.js")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
