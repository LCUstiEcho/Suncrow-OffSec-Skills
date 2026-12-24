"""Tests for skills/cloud-network-review/scripts/check_cloud_network_posture.py."""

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

CHECKER = load_checker("cloud-network-review", "check_cloud_network_posture.py")

SAFE_POSTURE = {
    "network": "prod-vpc",
    "provider": "aws",
    "environment": "production",
    "network_posture": {
        "default_vpc": False,
        "flow_logs": True,
        "flow_logs_encrypted": True,
        "dns_logging": True,
        "ipv6_exposure_reviewed": True,
        "peering_allows_untrusted": False,
        "transit_gateway_open": False,
        "private_endpoints_enabled": True,
        "firewall_default_allow": False,
        "unassociated_public_ips": 0,
    },
    "ingress_rules": [
        {"name": "internal-https", "protocol": "tcp", "from_port": 443, "to_port": 443, "cidr": "10.0.0.0/8"}
    ],
    "egress_rules": [
        {"name": "https-egress", "protocol": "tcp", "from_port": 443, "to_port": 443, "cidr": "0.0.0.0/0"}
    ],
    "load_balancers": [
        {
            "name": "public-api",
            "scheme": "internet-facing",
            "tls_enabled": True,
            "waf_enabled": True,
            "access_logs": True,
            "deletion_protection": True,
            "drop_invalid_headers": True,
        }
    ],
    "exposure": {
        "database_public": False,
        "storage_public": False,
        "kubernetes_api_public": False,
        "management_console_public": False,
        "bastion_public": False,
        "metadata_service_v2_required": True,
    },
}


def posture_copy() -> dict:
    return copy.deepcopy(SAFE_POSTURE)


class CheckCloudNetworkPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "cloud-network.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_hardened_posture_passes(self) -> None:
        code, rules, payload = self.rules_for(posture_copy())
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_world_open_ingress_and_all_ports(self) -> None:
        posture = posture_copy()
        posture["ingress_rules"] = [
            {"name": "legacy-all", "protocol": "all", "cidr": "0.0.0.0/0"}
        ]
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(rules, {"CNET-INGRESS-WORLD", "CNET-INGRESS-ALL-PORTS"})

    def test_admin_sensitive_and_wide_port_ranges(self) -> None:
        admin = posture_copy()
        admin["ingress_rules"] = [
            {"name": "ssh-world", "protocol": "tcp", "from_port": 22, "to_port": 22, "cidr": "0.0.0.0/0"}
        ]
        sensitive = posture_copy()
        sensitive["ingress_rules"] = [
            {"name": "alt-http", "protocol": "tcp", "from_port": 8080, "to_port": 8085, "cidr": "::/0"}
        ]
        wide = posture_copy()
        wide["ingress_rules"] = [
            {"name": "ephemeral", "protocol": "tcp", "from_port": 20000, "to_port": 20500, "cidr": "0.0.0.0/0"}
        ]
        _, rules, _ = self.rules_for([admin, sensitive, wide])
        self.assertEqual(
            rules,
            {
                "CNET-INGRESS-WORLD",
                "CNET-INGRESS-ADMIN-PORT",
                "CNET-INGRESS-SENSITIVE-PORT",
                "CNET-INGRESS-WIDE-RANGE",
            },
        )

    def test_unrestricted_egress(self) -> None:
        posture = posture_copy()
        posture["egress_rules"] = [
            {"name": "allow-all", "protocol": "all", "cidr": "0.0.0.0/0"},
            {"name": "no-port", "protocol": "tcp", "cidr": "0.0.0.0/0"},
        ]
        _, rules, payload = self.rules_for(posture)
        self.assertEqual(rules, {"CNET-EGRESS-WORLD"})
        self.assertEqual(payload["summary"]["by_severity"]["medium"], 2)

    def test_network_baseline_controls(self) -> None:
        posture = posture_copy()
        posture["network_posture"].update(
            {
                "default_vpc": True,
                "flow_logs": False,
                "dns_logging": False,
                "ipv6_exposure_reviewed": False,
                "peering_allows_untrusted": True,
                "transit_gateway_open": True,
                "private_endpoints_enabled": False,
                "firewall_default_allow": True,
                "unassociated_public_ips": 2,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "CNET-DEFAULT-NETWORK",
                "CNET-FLOW-LOGS-OFF",
                "CNET-DNS-LOGGING-OFF",
                "CNET-IPV6-UNREVIEWED",
                "CNET-PEERING-OPEN",
                "CNET-TRANSIT-OPEN",
                "CNET-PRIVATE-ENDPOINT-MISSING",
                "CNET-FIREWALL-DEFAULT-ALLOW",
                "CNET-PUBLIC-IP-UNASSOCIATED",
            },
        )
        unencrypted = posture_copy()
        unencrypted["network_posture"]["flow_logs_encrypted"] = False
        _, rules, _ = self.rules_for(unencrypted)
        self.assertEqual(rules, {"CNET-FLOW-LOGS-UNENCRYPTED"})

    def test_load_balancer_controls(self) -> None:
        posture = posture_copy()
        posture["load_balancers"] = [
            {
                "name": "legacy-lb",
                "scheme": "internet-facing",
                "tls_enabled": False,
                "waf_enabled": False,
                "access_logs": False,
                "deletion_protection": False,
                "drop_invalid_headers": False,
            }
        ]
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "CNET-LB-PUBLIC-NO-TLS",
                "CNET-LB-PUBLIC-NO-WAF",
                "CNET-LB-NO-ACCESS-LOGS",
                "CNET-LB-NO-DELETION-PROTECTION",
                "CNET-LB-NO-DROP-INVALID",
            },
        )
        internal = posture_copy()
        internal["load_balancers"] = [
            {
                "name": "internal-lb",
                "scheme": "internal",
                "tls_enabled": False,
                "waf_enabled": False,
                "access_logs": True,
                "deletion_protection": True,
                "drop_invalid_headers": True,
            }
        ]
        _, rules, _ = self.rules_for(internal)
        self.assertEqual(rules, set())

    def test_public_exposure_flags(self) -> None:
        posture = posture_copy()
        posture["exposure"].update(
            {
                "database_public": True,
                "storage_public": True,
                "kubernetes_api_public": True,
                "management_console_public": True,
                "bastion_public": True,
                "metadata_service_v2_required": False,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "CNET-DB-PUBLIC",
                "CNET-STORAGE-PUBLIC",
                "CNET-K8S-API-PUBLIC",
                "CNET-MGMT-CONSOLE-PUBLIC",
                "CNET-BASTION-PUBLIC",
                "CNET-IMDS-LEGACY",
            },
        )
        staging = posture_copy()
        staging["environment"] = "staging"
        staging["exposure"]["metadata_service_v2_required"] = False
        _, rules, _ = self.rules_for(staging)
        self.assertEqual(rules, set())

    def test_missing_and_unknown_fields_are_incomplete(self) -> None:
        minimal = {"network": "legacy-vpc", "network_posture": {"default_vpc": False}}
        code, rules, payload = self.rules_for(minimal)
        self.assertEqual(rules, {"CNET-INCOMPLETE-POSTURE"})
        message = payload["findings"][0]["message"]
        self.assertIn("network_posture.flow_logs", message)
        self.assertIn("ingress_rules", message)
        self.assertIn("exposure", message)
        self.assertEqual(code, 0)
        unknown = posture_copy()
        unknown["network_posture"]["flow_logs"] = "unknown"
        _, rules, _ = self.rules_for(unknown)
        self.assertEqual(rules, {"CNET-INCOMPLETE-POSTURE"})

    def test_wrapper_list_jsonl_and_aliases(self) -> None:
        bad = posture_copy()
        bad["ingress_rules"] = [{"name": "any", "allow_all": True}]
        code, rules, payload = self.rules_for({"networks": [posture_copy(), bad]})
        self.assertEqual(code, 0)
        self.assertEqual(rules, {"CNET-INGRESS-WORLD", "CNET-INGRESS-ALL-PORTS"})
        self.assertEqual(payload["summary"]["records"], 2)
        jsonl = self.root / "cloud.jsonl"
        jsonl.write_text(json.dumps(posture_copy()) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(jsonl), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        multi_cidr = posture_copy()
        multi_cidr["ingress_rules"] = [
            {"name": "mixed", "protocol": "tcp", "port": 443, "cidrs": ["10.0.0.0/8", "0.0.0.0/0"]}
        ]
        _, rules, _ = self.rules_for(multi_cidr)
        self.assertEqual(rules, {"CNET-INGRESS-WORLD"})

    def test_string_booleans_and_numbers(self) -> None:
        posture = posture_copy()
        posture["network_posture"]["default_vpc"] = "true"
        posture["exposure"]["database_public"] = "1"
        posture["network_posture"]["unassociated_public_ips"] = "3"
        posture["load_balancers"][0]["tls_enabled"] = "false"
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "CNET-DEFAULT-NETWORK",
                "CNET-DB-PUBLIC",
                "CNET-PUBLIC-IP-UNASSOCIATED",
                "CNET-LB-PUBLIC-NO-TLS",
            },
        )

    def test_fail_on_thresholds(self) -> None:
        bad = posture_copy()
        bad["exposure"]["database_public"] = True
        bad_path = self.write(bad)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"network": "legacy"}, "legacy.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(info_path), "--fail-on", "info"])
        self.assertEqual(code, 1)
        safe_path = self.write(posture_copy(), "safe.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(safe_path), "--fail-on", "info"])
        self.assertEqual(code, 0)

    def test_list_rules_matches_registry(self) -> None:
        code, out, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)
        lines = [line for line in out.splitlines() if line.strip()]
        self.assertEqual(len(lines), len(CHECKER.RULES))
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(rule, out)
            self.assertIn(severity, out)
            self.assertIn(description, out)

    def test_parse_and_usage_errors_return_two(self) -> None:
        broken = self.root / "broken.json"
        broken.write_text("{oops", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(broken)])
        self.assertEqual(code, 2)
        unknown = self.write({"hello": "world"}, "unknown.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(unknown)])
        self.assertEqual(code, 2)
        code, _, _ = run_checker(CHECKER, ["--input", str(self.root / "missing.json")])
        self.assertEqual(code, 2)
        empty_dir = self.root / "empty"
        empty_dir.mkdir()
        code, _, _ = run_checker(CHECKER, ["--input", str(empty_dir)])
        self.assertEqual(code, 2)
        code, _, _ = run_checker(CHECKER, [])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
