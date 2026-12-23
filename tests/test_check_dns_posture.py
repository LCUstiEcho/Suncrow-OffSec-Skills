"""Tests for skills/dns-security-review/scripts/check_dns_posture.py."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("dns-security-review", "check_dns_posture.py")

SAFE_ZONE = {
    "domain": "example.com",
    "zone_signed": True,
    "ds_in_parent": True,
    "dnssec_algorithm": "ECDSAP256SHA256",
    "nsec3_iterations": 0,
    "zone_transfer": "acl",
    "dynamic_update": "secure",
    "ns_count": 3,
    "ns_networks": 3,
    "ns_providers": 3,
    "caa_present": True,
    "dangling_records": 0,
    "lame_delegation": False,
    "wildcard": False,
    "internal_leak": False,
    "registrar_lock": True,
    "expiry_days": 180,
}

SAFE_RESOLVER = {
    "role": "resolver",
    "name": "resolver-1.internal",
    "recursion": "acl",
    "dnssec_validation": True,
    "rate_limit": True,
    "query_logging": True,
    "qname_minimization": True,
}


def zone_copy() -> dict:
    return copy.deepcopy(SAFE_ZONE)


def resolver_copy() -> dict:
    return copy.deepcopy(SAFE_RESOLVER)


class CheckDnsPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "dns.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_hardened_zone_and_resolver_pass(self) -> None:
        code, rules, payload = self.rules_for([zone_copy(), resolver_copy()])
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 2)

    def test_open_recursion_and_open_zone_transfer(self) -> None:
        zone = zone_copy()
        zone["zone_transfer"] = "open"
        zone_bool = zone_copy()
        zone_bool.pop("zone_transfer")
        zone_bool["axfr_open"] = True
        resolver = resolver_copy()
        resolver["recursion"] = "open"
        resolver_bool = resolver_copy()
        resolver_bool.pop("recursion")
        resolver_bool["open_recursion"] = True
        _, rules, _ = self.rules_for([zone, zone_bool, resolver, resolver_bool])
        self.assertEqual(rules, {"DNS-ZONE-TRANSFER-OPEN", "DNS-PUBLIC-RECURSION"})

    def test_dynamic_update_insecure_variants_and_secure_controls(self) -> None:
        insecure_bool = zone_copy()
        insecure_bool["dynamic_update"] = True
        insecure_text = zone_copy()
        insecure_text["dynamic_update"] = "Nonsecure and secure"
        insecure_list = zone_copy()
        insecure_list["dynamic_update"] = ["nonsecure"]
        secure_tsig = zone_copy()
        secure_tsig["dynamic_update"] = True
        secure_tsig["tsig"] = True
        secure_text = zone_copy()
        secure_text["dynamic_update"] = "gss-tsig"
        disabled = zone_copy()
        disabled["dynamic_update"] = "disabled"
        _, rules, payload = self.rules_for([insecure_bool, insecure_text, insecure_list, secure_tsig, secure_text, disabled])
        self.assertEqual(rules, {"DNS-DYNAMIC-UPDATE-INSECURE"})
        self.assertEqual(payload["summary"]["by_severity"]["high"], 3)

    def test_dnssec_chain_algorithm_and_nsec3_gaps(self) -> None:
        ds_missing = zone_copy()
        ds_missing["ds_in_parent"] = False
        orphan = zone_copy()
        orphan["zone_signed"] = False
        weak = zone_copy()
        weak["dnssec_algorithm"] = 5
        nsec3 = zone_copy()
        nsec3["dnssec_algorithm"] = "RSASHA1-NSEC3-SHA1"
        nsec3["nsec3_iterations"] = 150
        nested = {
            "domain": "nested.example",
            "dnssec": {"signed": True, "ds_in_parent": False},
            "zone_transfer": "acl",
            "ns_count": 2,
        }
        _, rules, _ = self.rules_for([ds_missing, orphan, weak, nsec3, nested])
        self.assertEqual(
            rules,
            {
                "DNS-DNSSEC-DS-MISSING",
                "DNS-DNSSEC-UNSIGNED",
                "DNS-DNSSEC-DS-ORPHAN",
                "DNS-DNSSEC-WEAK-ALGORITHM",
                "DNS-DNSSEC-NSEC3-ITERATIONS",
            },
        )

    def test_resolver_validation_rate_limit_logging_and_qname(self) -> None:
        resolver = resolver_copy()
        resolver["dnssec_validation"] = False
        resolver["rate_limit"] = False
        resolver["query_logging"] = False
        resolver["qname_minimization"] = False
        _, rules, _ = self.rules_for(resolver)
        self.assertEqual(
            rules,
            {
                "DNS-DNSSEC-NO-VALIDATION",
                "DNS-RATE-LIMIT-OFF",
                "DNS-QUERY-LOGGING-OFF",
                "DNS-QNAME-MINIMIZATION-OFF",
            },
        )

    def test_nameserver_redundancy_and_concentration(self) -> None:
        single = zone_copy()
        single["ns_count"] = 1
        concentrated = zone_copy()
        concentrated["ns_count"] = 2
        concentrated["ns_providers"] = 1
        listed = zone_copy()
        listed.pop("ns_count")
        listed["nameservers"] = ["ns1.example.net", "ns2.example.net", "ns3.example.net"]
        listed["ns_networks"] = ["AS64500", "AS64501", "AS64502"]
        _, rules, _ = self.rules_for([single, concentrated, listed])
        self.assertEqual(rules, {"DNS-NS-SINGLE", "DNS-NS-CONCENTRATED"})

    def test_caa_registrar_lock_and_expiry_severity(self) -> None:
        expiring_now = zone_copy()
        expiring_now["caa_present"] = False
        expiring_now["registrar_lock"] = False
        expiring_now["expiry_days"] = 5
        soon = zone_copy()
        soon["registrar"] = {"statuses": ["clientTransferProhibited"]}
        soon["expiry_days"] = 20
        unlocked = zone_copy()
        unlocked["registrar"] = {"statuses": ["ok"]}
        unlocked["expiry_days"] = 60
        locked_text = zone_copy()
        locked_text["registrar"] = {"lock": "clientTransferProhibited"}
        locked_text["expiry_days"] = 90
        _, rules, payload = self.rules_for([expiring_now, soon, unlocked, locked_text])
        self.assertEqual(rules, {"DNS-CAA-MISSING", "DNS-REGISTRAR-LOCK-OFF", "DNS-DOMAIN-EXPIRY-SOON"})
        expiry = [item for item in payload["findings"] if item["rule"] == "DNS-DOMAIN-EXPIRY-SOON"]
        self.assertEqual(sorted(item["severity"] for item in expiry), ["high", "medium"])

    def test_dangling_wildcard_lame_and_internal_exposure(self) -> None:
        zone = zone_copy()
        zone["dangling_records"] = ["old-a.example.com", "old-b.example.com"]
        zone["wildcard"] = True
        zone["lame_delegation"] = True
        zone["internal_leak"] = ["intranet.example.com"]
        nested = {
            "domain": "hygiene.example",
            "zone_signed": True,
            "ds_in_parent": True,
            "zone_transfer": "acl",
            "ns_count": 2,
            "record_hygiene": {"dangling_cnames": ["cdn-target.example.com"]},
        }
        _, rules, payload = self.rules_for([zone, nested])
        self.assertEqual(
            rules,
            {
                "DNS-DANGLING-RECORD",
                "DNS-WILDCARD-RECORD",
                "DNS-LAME-DELEGATION",
                "DNS-INTERNAL-EXPOSURE",
            },
        )
        messages = [item["message"] for item in payload["findings"] if item["rule"] == "DNS-DANGLING-RECORD"]
        self.assertTrue(any("2 dangling" in message for message in messages))

    def test_incomplete_posture_is_explicit_for_domain_and_resolver(self) -> None:
        domain_path = self.write({"domain": "example.com", "zone_signed": True}, "domain.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(domain_path), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual([item["rule"] for item in payload["findings"]], ["DNS-INCOMPLETE-POSTURE"])
        message = payload["findings"][0]["message"]
        for field in ("zone_transfer", "ns_count", "ds_in_parent"):
            self.assertIn(field, message)

        resolver_path = self.write({"role": "resolver", "recursion": "acl"}, "resolver.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(resolver_path), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual([item["rule"] for item in payload["findings"]], ["DNS-INCOMPLETE-POSTURE"])
        message = payload["findings"][0]["message"]
        for field in ("dnssec_validation", "rate_limit"):
            self.assertIn(field, message)

    def test_jsonl_and_directory_inputs(self) -> None:
        jsonl = self.root / "zones.jsonl"
        jsonl.write_text(
            json.dumps(zone_copy()) + "\n\n" + json.dumps({**resolver_copy(), "recursion": "open"}) + "\n",
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(jsonl), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        self.assertEqual({item["rule"] for item in payload["findings"]}, {"DNS-PUBLIC-RECURSION"})

        folder = self.root / "exports"
        folder.mkdir()
        (folder / "a.json").write_text(json.dumps({"zones": [zone_copy(), zone_copy()]}), encoding="utf-8")
        (folder / "b.jsonl").write_text(json.dumps(resolver_copy()) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(folder), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertEqual(payload["summary"]["records"], 3)
        self.assertEqual(payload["findings"], [])

    def test_thresholds_and_list_rules(self) -> None:
        zone = zone_copy()
        zone["caa_present"] = False
        path = self.write(zone)
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "medium"])
        self.assertEqual(code, 0)
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "low"])
        self.assertEqual(code, 1)

        code, out, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)
        lines = [line for line in out.splitlines() if line.strip()]
        self.assertEqual(len(lines), len(CHECKER.RULES))
        for rule in CHECKER.RULES:
            self.assertIn(rule, out)

    def test_unrecognised_or_broken_returns_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no recognised", out)
        broken = self.root / "broken.json"
        broken.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(broken)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
