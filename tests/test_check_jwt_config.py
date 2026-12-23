"""Tests for skills/crypto-jwt-review/scripts/check_jwt_config.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("crypto-jwt-review", "check_jwt_config.py")

SAFE = """\
import os
import jwt

JWT_SECRET = os.environ["JWT_SECRET"]

def decode(token):
    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=["HS256"],
        options={"verify_signature": True, "verify_exp": True, "require": ["exp", "aud"]},
        audience="api",
    )
"""


class CheckJwtConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_secure_verification_passes(self) -> None:
        path = self.write("auth.py", SAFE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_alg_none_and_verify_off(self) -> None:
        path = self.write(
            "auth.py",
            'jwt.decode(token, options={"verify_signature": False, "verify_exp": False})\n'
            'ALLOWED_ALGORITHMS = ["HS256", "none"]\n',
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertTrue({"JWT-ALG-NONE", "JWT-VERIFY-OFF", "JWT-EXP-OFF", "JWT-DECODE-NO-ALGS"}.issubset(rules))

    def test_decode_without_algorithms_multiline(self) -> None:
        path = self.write("auth.py", "payload = jwt.decode(\n    token,\n    key,\n    options={\"require\": [\"exp\"]},\n)\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules, ["JWT-DECODE-NO-ALGS"])

    def test_hardcoded_secret_masked_and_placeholder_ignored(self) -> None:
        path = self.write(
            "settings.py",
            'JWT_SECRET = "s3cr3t-signing-key-value"\nJWT_KEY = "changeme"\n',
        )
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json"])
        findings = json.loads(out)["findings"]
        self.assertEqual([item["rule"] for item in findings], ["JWT-HARDCODED-SECRET"])
        self.assertNotIn("s3cr3t-signing-key-value", out)

    def test_missing_path_returns_2(self) -> None:
        code, _, _ = run_checker(CHECKER, ["--path", str(self.root / "missing.py")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
