"""Tests for skills/websocket-realtime-review/scripts/check_websocket_posture.py."""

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

CHECKER = load_checker("websocket-realtime-review", "check_websocket_posture.py")

SAFE_POSTURE = {
    "service": "notifications-ws",
    "environment": "production",
    "transport": {
        "tls_required": True,
        "allow_plaintext_ws": False,
        "scheme": "wss",
        "origin_check": True,
        "allowed_origins": ["https://app.example"],
        "cookie_auth": True,
        "csrf_protection": True,
        "token_in_query_string": False,
    },
    "auth": {
        "handshake_auth_required": True,
        "anonymous_allowed": False,
        "auth_on_each_message": True,
        "token_expiry_enforced": True,
        "reauth_on_role_change": True,
        "revocation_check": True,
    },
    "authorization": {
        "channel_level": True,
        "object_level": True,
        "multi_tenant": True,
        "tenant_scoped": True,
        "broadcast_filtered": True,
        "wildcard_subscriptions": False,
    },
    "limits": {
        "max_connections_per_user": 5,
        "max_subscriptions_per_connection": 50,
        "max_message_bytes": 65536,
        "messages_per_second": 20,
        "heartbeat_timeout_seconds": 30,
        "idle_timeout_seconds": 120,
        "backpressure_limit": 1000,
        "compression_enabled": False,
    },
    "messaging": {
        "message_type_allowlist": True,
        "schema_validation": True,
        "deserialization_safe": True,
        "serialization_format": "json",
    },
    "errors": {"debug": False, "stacktraces": False},
    "observability": {"audit_logging": True, "log_payloads": False},
    "deployment": {"dev_endpoints_in_production": False},
    "proxy": {"edge_rate_limit_enabled": True},
}


def posture_copy() -> dict:
    return copy.deepcopy(SAFE_POSTURE)


class CheckWebsocketPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "ws.json") -> Path:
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

    def test_plaintext_transport_and_token_in_query(self) -> None:
        posture = posture_copy()
        posture["transport"]["tls_required"] = False
        posture["transport"]["token_in_query_string"] = True
        scheme = posture_copy()
        scheme["transport"]["scheme"] = "ws"
        _, rules, _ = self.rules_for([posture, scheme])
        self.assertEqual(rules, {"WS-PLAINTEXT-TRANSPORT", "WS-TOKEN-IN-QUERY"})

    def test_origin_and_csrf_controls(self) -> None:
        posture = posture_copy()
        posture["transport"].update(
            {
                "origin_check": False,
                "allowed_origins": ["*"],
                "csrf_protection": False,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {"WS-ORIGIN-CHECK-DISABLED", "WS-ORIGIN-WILDCARD", "WS-CSRF-PROTECTION-MISSING"},
        )
        subdomain = posture_copy()
        subdomain["transport"]["allowed_origins"] = ["https://*.example.com"]
        _, rules, _ = self.rules_for(subdomain)
        self.assertEqual(rules, {"WS-ORIGIN-WILDCARD"})

    def test_handshake_and_connection_lifecycle(self) -> None:
        posture = posture_copy()
        posture["auth"].update(
            {
                "handshake_auth_required": False,
                "anonymous_allowed": True,
                "auth_on_each_message": False,
                "token_expiry_enforced": False,
                "reauth_on_role_change": False,
                "revocation_check": False,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "WS-HANDSHAKE-AUTH-MISSING",
                "WS-ANONYMOUS-ACCESS",
                "WS-MESSAGE-AUTH-MISSING",
                "WS-TOKEN-EXPIRY-UNENFORCED",
                "WS-ROLE-CHANGE-NOT-REVALIDATED",
                "WS-REVOCATION-NOT-CHECKED",
            },
        )

    def test_channel_object_tenant_and_broadcast_authorization(self) -> None:
        posture = posture_copy()
        posture["authorization"].update(
            {
                "channel_level": False,
                "object_level": False,
                "tenant_scoped": False,
                "broadcast_filtered": False,
                "wildcard_subscriptions": True,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "WS-CHANNEL-AUTHZ-MISSING",
                "WS-OBJECT-AUTHZ-MISSING",
                "WS-TENANT-ISOLATION-MISSING",
                "WS-BROADCAST-UNFILTERED",
                "WS-WILDCARD-SUBSCRIPTION",
            },
        )
        unscoped = posture_copy()
        del unscoped["authorization"]["tenant_scoped"]
        _, rules, _ = self.rules_for(unscoped)
        self.assertEqual(rules, {"WS-TENANT-ISOLATION-MISSING"})

    def test_unbounded_limits(self) -> None:
        posture = posture_copy()
        posture["limits"].update(
            {
                "max_connections_per_user": 0,
                "max_subscriptions_per_connection": "unlimited",
                "max_message_bytes": 0,
                "messages_per_second": "off",
                "heartbeat_timeout_seconds": 0,
                "idle_timeout_seconds": 0,
                "backpressure_limit": 0,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "WS-CONNECTION-UNBOUNDED",
                "WS-SUBSCRIPTION-UNBOUNDED",
                "WS-MESSAGE-SIZE-UNBOUNDED",
                "WS-RATE-LIMIT-DISABLED",
                "WS-IDLE-TIMEOUT-MISSING",
                "WS-BACKPRESSURE-UNBOUNDED",
            },
        )

    def test_compression_and_message_validation(self) -> None:
        posture = posture_copy()
        posture["limits"]["compression_enabled"] = "permessage-deflate"
        posture["messaging"]["message_type_allowlist"] = False
        posture["messaging"]["deserialization_safe"] = False
        posture["messaging"]["serialization_format"] = "pickle"
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {"WS-COMPRESSION-ENABLED", "WS-MESSAGE-TYPE-UNVALIDATED", "WS-UNSAFE-DESERIALIZATION"},
        )
        schema = posture_copy()
        schema["messaging"]["schema_validation"] = False
        _, rules, _ = self.rules_for(schema)
        self.assertEqual(rules, {"WS-MESSAGE-TYPE-UNVALIDATED"})

    def test_observability_and_production_debug_surfaces(self) -> None:
        posture = posture_copy()
        posture["errors"]["debug"] = True
        posture["observability"].update({"audit_logging": False, "log_payloads": True})
        posture["deployment"]["dev_endpoints_in_production"] = True
        posture["proxy"]["edge_rate_limit_enabled"] = False
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "WS-ERROR-DEBUG-PRODUCTION",
                "WS-AUDIT-LOGGING-DISABLED",
                "WS-PAYLOAD-LOGGING",
                "WS-DEV-ENDPOINT-PRODUCTION",
                "WS-EDGE-RATE-LIMIT-OFF",
            },
        )
        staging = posture_copy()
        staging["environment"] = "staging"
        staging["errors"]["debug"] = True
        staging["deployment"]["dev_endpoints_in_production"] = True
        _, rules, _ = self.rules_for(staging)
        self.assertEqual(rules, set())

    def test_missing_or_unknown_fields_are_reported_as_incomplete(self) -> None:
        minimal = {"service": "legacy-ws", "transport": {"tls_required": True}}
        code, rules, payload = self.rules_for(minimal)
        self.assertEqual(rules, {"WS-INCOMPLETE-POSTURE"})
        self.assertEqual(payload["findings"][0]["severity"], "info")
        self.assertIn("auth.handshake", payload["findings"][0]["message"])
        self.assertEqual(code, 0)
        unknown = posture_copy()
        unknown["auth"]["handshake_auth_required"] = "unknown"
        _, rules, payload = self.rules_for(unknown)
        self.assertEqual(rules, {"WS-INCOMPLETE-POSTURE"})
        self.assertIn("auth.handshake", payload["findings"][0]["message"])

    def test_wrapper_list_and_jsonl_multiple_records(self) -> None:
        bad = posture_copy()
        bad["transport"]["tls_required"] = False
        code, rules, payload = self.rules_for({"services": [posture_copy(), bad]})
        self.assertEqual(code, 0)
        self.assertEqual(rules, {"WS-PLAINTEXT-TRANSPORT"})
        self.assertEqual(payload["summary"]["records"], 2)
        jsonl = self.root / "ws.jsonl"
        jsonl.write_text(
            json.dumps(posture_copy()) + "\n\n" + json.dumps(bad) + "\n",
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(jsonl), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        self.assertEqual({item["rule"] for item in payload["findings"]}, {"WS-PLAINTEXT-TRANSPORT"})

    def test_string_booleans_are_understood(self) -> None:
        posture = posture_copy()
        posture["transport"]["origin_check"] = "false"
        posture["transport"]["csrf_protection"] = "0"
        posture["auth"]["auth_on_each_message"] = "no"
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {"WS-ORIGIN-CHECK-DISABLED", "WS-CSRF-PROTECTION-MISSING", "WS-MESSAGE-AUTH-MISSING"},
        )

    def test_fail_on_thresholds(self) -> None:
        bad = posture_copy()
        bad["transport"]["tls_required"] = False
        bad_path = self.write(bad)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"service": "legacy"}, "legacy.json")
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
        broken.write_text("{not json", encoding="utf-8")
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
