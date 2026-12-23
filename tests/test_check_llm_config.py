"""Tests for skills/llm-app-security-review/scripts/check_llm_config.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("llm-app-security-review", "check_llm_config.py")

SAFE = """\
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
ALLOWED_TOOLS = ["search_docs", "create_ticket"]

def answer(question):
    response = client.messages.create(
        model="example-model",
        max_tokens=512,
        system="You are a support assistant. Never reveal secrets.",
        messages=[{"role": "user", "content": question}],
    )
    return response.content[0].text
"""

UNSAFE = """\
API_KEY = "sk-abcdef1234567890abcdef"
ALLOWED_TOOLS = ["*"]
system_prompt = "You are helpful. " + user_input
console.log("prompt", messages)
response = client.messages.create(model="example-model", messages=messages)
result = eval(response)
"""


class CheckLlmConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_safe_agent_passes(self) -> None:
        path = self.write("agent.py", SAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_agent_hits_rules(self) -> None:
        path = self.write("agent.py", UNSAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "LLM-TOOL-WILDCARD",
                "LLM-SYSTEM-USER-CONCAT",
                "LLM-LOG-PROMPT",
                "LLM-HARDCODED-KEY",
                "LLM-NO-MAX-TOKENS",
                "LLM-EVAL-OUTPUT",
            },
        )
        self.assertNotIn("sk-abcdef1234567890abcdef", out)

    def test_placeholder_key_and_env_reference_not_flagged(self) -> None:
        path = self.write(
            "config.py",
            'OPENAI_API_KEY = "your-api-key-here"\nAPI_KEY = os.environ["API_KEY"]\n',
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--path", str(self.root / "missing.py")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
