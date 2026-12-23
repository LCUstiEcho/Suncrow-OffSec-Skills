"""Tests for skills/message-broker-review/scripts/check_broker_posture.py."""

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

CHECKER = load_checker("message-broker-review", "check_broker_posture.py")

SAFE_BROKER = {
    "broker": "orders-kafka",
    "product": "kafka",
    "environment": "production",
    "transport": {
        "tls_enabled": True,
        "tls_min_version": "1.2",
        "client_auth": "required",
        "client_ca_configured": True,
        "plaintext_listener": False,
        "sasl_plaintext": False,
        "sasl_mechanisms": ["SCRAM-SHA-512"],
    },
    "authentication": {
        "enabled": True,
        "anonymous": False,
        "guest_enabled": False,
        "default_credentials": False,
        "default_credentials_changed": True,
    },
    "authorization": {
        "acl_enabled": True,
        "allow_everyone_if_no_acl_found": False,
        "wildcard_admin": False,
        "principal_least_privilege": True,
    },
    "management": {
        "enabled": True,
        "public": False,
        "default_credentials": False,
    },
    "admin_api_public": False,
    "inter_broker_plaintext": False,
    "auto_create_topics": False,
    "delete_topic_enable": False,
    "audit_log_enabled": True,
    "message_max_bytes": 1048576,
    "retention_hours": 168,
    "multi_tenant": {"enabled": True, "tenant_isolation": True},
    "plugins": {"untrusted": False, "plugin_dir_writable": False},
}


def broker_copy() -> dict:
    return copy.deepcopy(SAFE_BROKER)


class CheckBrokerPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "broker.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_hardened_broker_passes(self) -> None:
        code, rules, payload = self.rules_for(broker_copy())
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_transport_and_mtls(self) -> None:
        plain = broker_copy()
        plain["transport"]["tls_enabled"] = False
        listener = broker_copy()
        listener["transport"]["plaintext_listener"] = True
        weak = broker_copy()
        weak["transport"]["tls_min_version"] = "1.0"
        none = broker_copy()
        none["transport"]["client_auth"] = "none"
        optional = broker_copy()
        optional["transport"]["client_auth"] = "optional"
        no_ca = broker_copy()
        no_ca["transport"]["client_ca_configured"] = False
        _, rules, payload = self.rules_for([plain, listener, weak, none, optional, no_ca])
        self.assertEqual(
            rules,
            {
                "BROKER-TRANSPORT-PLAINTEXT",
                "BROKER-TLS-WEAK-VERSION",
                "BROKER-MTLS-DISABLED",
                "BROKER-CLIENT-CERT-OPTIONAL",
                "BROKER-CLIENT-CA-MISSING",
            },
        )
        self.assertEqual(payload["summary"]["by_severity"]["high"], 3)

    def test_authentication_guest_and_default_credentials(self) -> None:
        disabled = broker_copy()
        disabled["authentication"]["enabled"] = False
        anonymous = broker_copy()
        anonymous["authentication"]["anonymous"] = True
        guest = broker_copy()
        guest["authentication"]["guest_enabled"] = True
        default_creds = broker_copy()
        default_creds["authentication"]["default_credentials"] = True
        unchanged = broker_copy()
        unchanged["authentication"]["default_credentials_changed"] = False
        _, rules, _ = self.rules_for([disabled, anonymous, guest, default_creds, unchanged])
        self.assertEqual(
            rules,
            {"BROKER-ANONYMOUS-ACCESS", "BROKER-GUEST-ENABLED", "BROKER-DEFAULT-CREDENTIALS"},
        )

    def test_sasl_plaintext_requires_tls_context(self) -> None:
        plain_sasl = broker_copy()
        plain_sasl["authentication"]["sasl_mechanisms"] = ["PLAIN"]
        plain_sasl["transport"]["sasl_plaintext"] = True
        _, rules, _ = self.rules_for(plain_sasl)
        self.assertEqual(rules, {"BROKER-SASL-PLAINTEXT"})

        tls_plain = broker_copy()
        tls_plain["authentication"]["sasl_mechanisms"] = ["PLAIN"]
        _, rules, _ = self.rules_for(tls_plain)
        self.assertEqual(rules, set())

        no_tls = broker_copy()
        no_tls["authentication"]["sasl_mechanisms"] = ["LOGIN"]
        no_tls["transport"]["tls_enabled"] = False
        _, rules, _ = self.rules_for(no_tls)
        self.assertEqual(rules, {"BROKER-SASL-PLAINTEXT", "BROKER-TRANSPORT-PLAINTEXT"})

    def test_acl_and_principal_scope(self) -> None:
        no_acl = broker_copy()
        no_acl["authorization"]["acl_enabled"] = False
        allow_all = broker_copy()
        allow_all["authorization"]["allow_everyone_if_no_acl_found"] = True
        wildcard = broker_copy()
        wildcard["authorization"]["wildcard_admin"] = True
        overprivileged = broker_copy()
        overprivileged["authorization"]["principal_least_privilege"] = False
        _, rules, _ = self.rules_for([no_acl, allow_all, wildcard, overprivileged])
        self.assertEqual(
            rules,
            {
                "BROKER-ACL-DISABLED",
                "BROKER-ALLOW-EVERYONE-NO-ACL",
                "BROKER-WILDCARD-ADMIN",
                "BROKER-PRINCIPAL-OVERPRIVILEGED",
            },
        )

    def test_management_and_admin_api(self) -> None:
        public = broker_copy()
        public["management"]["public"] = True
        default_creds = broker_copy()
        default_creds["management"]["default_credentials"] = True
        admin_api = broker_copy()
        admin_api["admin_api_public"] = True
        _, rules, _ = self.rules_for([public, default_creds, admin_api])
        self.assertEqual(
            rules,
            {
                "BROKER-MANAGEMENT-PUBLIC",
                "BROKER-MANAGEMENT-DEFAULT-CREDS",
                "BROKER-ADMIN-API-PUBLIC",
            },
        )

        disabled = broker_copy()
        disabled["management"] = {"enabled": False, "public": False, "default_credentials": False}
        _, rules, _ = self.rules_for(disabled)
        self.assertEqual(rules, set())

    def test_interbroker_and_topic_controls(self) -> None:
        plain = broker_copy()
        plain["inter_broker_plaintext"] = True
        auto = broker_copy()
        auto["auto_create_topics"] = True
        delete = broker_copy()
        delete["delete_topic_enable"] = True
        _, rules, _ = self.rules_for([plain, auto, delete])
        self.assertEqual(
            rules,
            {
                "BROKER-INTERBROKER-PLAINTEXT",
                "BROKER-AUTO-CREATE-TOPICS",
                "BROKER-DELETE-TOPIC-ENABLED",
            },
        )

    def test_audit_message_size_and_retention(self) -> None:
        audit = broker_copy()
        audit["audit_log_enabled"] = False
        zero_size = broker_copy()
        zero_size["message_max_bytes"] = 0
        huge_size = broker_copy()
        huge_size["message_max_bytes"] = 200 * 1024 * 1024
        retention = broker_copy()
        retention["retention_hours"] = -1
        unlimited = broker_copy()
        unlimited["retention_hours"] = "unlimited"
        _, rules, payload = self.rules_for([audit, zero_size, huge_size, retention, unlimited])
        self.assertEqual(
            rules,
            {"BROKER-AUDIT-LOG-DISABLED", "BROKER-MESSAGE-SIZE-UNBOUNDED", "BROKER-RETENTION-UNBOUNDED"},
        )
        self.assertEqual(payload["summary"]["by_severity"]["low"], 5)

    def test_tenant_isolation_and_plugins(self) -> None:
        tenant = broker_copy()
        tenant["multi_tenant"] = {"enabled": True, "tenant_isolation": False}
        untrusted = broker_copy()
        untrusted["plugins"] = {"untrusted": True, "plugin_dir_writable": False}
        writable = broker_copy()
        writable["plugins"] = {"untrusted": False, "plugin_dir_writable": True}
        single_tenant = broker_copy()
        single_tenant["multi_tenant"] = {"enabled": False}
        _, rules, _ = self.rules_for([tenant, untrusted, writable, single_tenant])
        self.assertEqual(rules, {"BROKER-TENANT-ISOLATION-MISSING", "BROKER-UNTRUSTED-PLUGIN"})

    def test_incomplete_posture(self) -> None:
        code, rules, payload = self.rules_for({"broker": "minimal"})
        self.assertEqual(code, 0)
        self.assertEqual(rules, {"BROKER-INCOMPLETE-POSTURE"})
        message = payload["findings"][0]["message"]
        self.assertIn("transport.tls_enabled", message)
        self.assertIn("authorization.acl_enabled", message)
        self.assertIn("management.enabled", message)

        path = self.write({"broker": "minimal"}, "minimal.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "info"])
        self.assertEqual(code, 1)

    def test_jsonl_combined_input_and_fail_on(self) -> None:
        bad = broker_copy()
        bad["authorization"]["acl_enabled"] = False
        path = self.root / "combined.jsonl"
        path.write_text(json.dumps(broker_copy()) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "high"])
        self.assertEqual(code, 1)

    def test_bad_input_returns_two(self) -> None:
        path = self.root / "broken.json"
        path.write_text("{not json", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 2)

        unrelated = self.write({"unrelated": True}, "unrelated.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(unrelated), "--json"])
        self.assertEqual(code, 2)

        code, _, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
