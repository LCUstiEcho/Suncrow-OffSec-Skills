"""Tests for skills/email-auth-review/scripts/check_email_dns.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("email-auth-review", "check_email_dns.py")

SAFE = {
    "domain": "example.com",
    "records": {
        "example.com": {"txt": ["v=spf1 include:_spf.example.test -all"]},
        "_dmarc.example.com": {"txt": ["v=DMARC1; p=reject; rua=mailto:dmarc@example.test"]},
        "s1._domainkey.example.com": {"txt": ["v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8A"]},
    },
}


class CheckEmailDnsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "dns.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_hardened_domain_passes(self) -> None:
        path = self.write(SAFE)
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_spf_lookup_limit_and_allow_all(self) -> None:
        includes = " ".join(f"include:s{i}.example.test" for i in range(11))
        path = self.write({"spf": [f"v=spf1 {includes} +all"]})
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertIn("EMAIL-SPF-LOOKUP-LIMIT", rules)
        self.assertIn("EMAIL-SPF-ALLOW-ALL", rules)

    def test_dmarc_and_dkim_weaknesses(self) -> None:
        path = self.write(
            {
                "spf": "v=spf1 include:a.example.test",
                "dmarc": "v=DMARC1; p=none; pct=50",
                "dkim": {"s1": "v=DKIM1; k=rsa; p="},
            }
        )
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "EMAIL-SPF-NO-ALL",
                "EMAIL-DMARC-NONE",
                "EMAIL-DMARC-NO-RUA",
                "EMAIL-DMARC-PCT-LOW",
                "EMAIL-DKIM-EMPTY-KEY",
            },
        )

    def test_missing_records(self) -> None:
        path = self.write({"records": {}})
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"EMAIL-SPF-MISSING", "EMAIL-DMARC-MISSING", "EMAIL-DKIM-MISSING"})

    def test_unrecognised_or_broken_returns_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no SPF", out)
        bad = self.root / "bad.json"
        bad.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--records", str(bad)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
