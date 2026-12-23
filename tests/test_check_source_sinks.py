"""Tests for skills/web-injection-review/scripts/check_source_sinks.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("web-injection-review", "check_source_sinks.py")

SAFE = """\
import subprocess
import yaml
from flask import request, render_template

def handler(cur, user_id):
    cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    subprocess.run(["ls", "-l"], check=True)
    config = yaml.safe_load(open("config.yml"))
    return render_template("profile.html", name=user_id)
"""

UNSAFE = """\
def handler(cur, request):
    cur.execute("SELECT * FROM users WHERE id = " + request.args["id"])
    subprocess.run(cmd, shell=True)
    eval(request.args["expr"])
    render_template_string(request.args["tpl"])
    pickle.loads(request.data)
"""


class CheckSourceSinksTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_safe_parameterised_code_passes(self) -> None:
        path = self.write("views.py", SAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_sinks(self) -> None:
        path = self.write("views.py", UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "INJ-SQL-CONCAT",
                "INJ-CMD-SHELL",
                "INJ-CODE-EXEC",
                "INJ-TEMPLATE-INJECTION",
                "INJ-UNSAFE-DESERIALIZATION",
            },
        )

    def test_fstring_sql_and_safe_yaml_loader(self) -> None:
        path = self.write(
            "views.py",
            'cur.execute(f"SELECT * FROM t WHERE id = {request.args[\'id\']}")\n'
            'cfg = yaml.load(stream, Loader=yaml.SafeLoader)\n',
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules, ["INJ-SQL-CONCAT"])

    def test_multiline_template_and_deserialization_calls(self) -> None:
        path = self.write(
            "views.py",
            "render_template_string(\n"
            '    request.get_json()["tpl"],\n'
            ")\n"
            "pickle.loads(\n"
            "    request.data,\n"
            ")\n",
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"INJ-TEMPLATE-INJECTION", "INJ-UNSAFE-DESERIALIZATION"})

    def test_static_template_and_multiline_safe_yaml_are_not_flagged(self) -> None:
        path = self.write(
            "views.py",
            'Template("Hello {{ name }}").render(name=request.args["name"])\n'
            "cfg = yaml.load(\n"
            "    stream,\n"
            "    Loader=yaml.SafeLoader,\n"
            ")\n",
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--path", str(self.root / "missing.py")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
