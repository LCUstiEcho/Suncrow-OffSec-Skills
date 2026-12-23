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

    def test_multiple_spf_and_dmarc_records_are_flagged(self) -> None:
        path = self.write(
            {
                "spf": ["v=spf1 -all", "v=spf1 include:mail.example.test -all"],
                "dmarc": [
                    "v=DMARC1; p=reject; rua=mailto:dmarc@example.test",
                    "v=DMARC1; p=none; rua=mailto:dmarc@example.test",
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("EMAIL-SPF-MULTIPLE", rules)
        self.assertIn("EMAIL-DMARC-MULTIPLE", rules)

    def test_records_for_different_owners_are_not_mistaken_for_duplicates(self) -> None:
        path = self.write(
            {
                "records": {
                    "example.com": {"txt": ["v=spf1 -all"]},
                    "news.example.com": {"txt": ["v=spf1 include:mail.example.test -all"]},
                    "_dmarc.example.com": {"txt": ["v=DMARC1; p=reject; rua=mailto:d@example.test"]},
                    "_dmarc.news.example.com": {
                        "txt": ["v=DMARC1; p=quarantine; rua=mailto:d@example.test"]
                    },
                }
            }
        )
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertNotIn("EMAIL-SPF-MULTIPLE", rules)
        self.assertNotIn("EMAIL-DMARC-MULTIPLE", rules)

    def test_spf_redirect_is_ignored_when_all_is_present(self) -> None:
        path = self.write({"spf": "v=spf1 redirect=_spf.example.test -all"})
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("EMAIL-SPF-REDIRECT-IGNORED", rules)

    def test_invalid_dmarc_policy_and_tags_are_flagged(self) -> None:
        path = self.write({"dmarc": "v=DMARC1; p=block; sp=deny; pct=150; adkim=x"})
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 0)
        findings = json.loads(out)["findings"]
        invalid = [item for item in findings if item["rule"] == "EMAIL-DMARC-INVALID"]
        self.assertEqual(len(invalid), 1)
        self.assertIn("invalid p", invalid[0]["message"])
        self.assertIn("pct is outside 0..100", invalid[0]["message"])

    def test_enforced_dmarc_with_sp_none_is_flagged(self) -> None:
        path = self.write(
            {"dmarc": "v=DMARC1; p=reject; sp=none; rua=mailto:dmarc@example.test"}
        )
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("EMAIL-DMARC-SUBDOMAIN-NONE", rules)

    def test_dkim_testing_mode_is_flagged(self) -> None:
        path = self.write({"dkim": {"s1": "v=DKIM1; k=rsa; t=y; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8A"}})
        code, out, _ = run_checker(CHECKER, ["--records", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertIn("EMAIL-DKIM-TEST-MODE", rules)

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
