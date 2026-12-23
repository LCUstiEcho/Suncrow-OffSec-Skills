"""Tests for skills/grpc-security-review/scripts/check_grpc_posture.py."""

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

CHECKER = load_checker("grpc-security-review", "check_grpc_posture.py")

SAFE_SERVER = {
    "service": "orders-grpc",
    "environment": "production",
    "transport": {
        "tls_enabled": True,
        "tls_min_version": "1.2",
        "plaintext_listener": False,
        "client_auth": "required",
        "client_ca_configured": True,
    },
    "reflection": {"enabled": True, "requires_auth": True},
    "health": {"enabled": True, "public": False},
    "admin": {"enabled": False, "public": False},
    "auth": {
        "interceptor_enabled": True,
        "unary_interceptor": True,
        "stream_interceptor": True,
        "method_authorization": True,
        "anonymous_methods": [],
    },
    "limits": {
        "max_receive_message_bytes": 4194304,
        "max_send_message_bytes": 4194304,
        "max_concurrent_streams": 100,
        "enforce_deadline": True,
        "min_keepalive_ping_ms": 300000,
        "permit_keepalive_without_stream": False,
        "rate_limit_enabled": True,
    },
    "web": {
        "enabled": True,
        "cors_origins": ["https://app.example"],
        "cors_credentials": True,
    },
    "errors": {"debug": False},
    "logging": {"audit_enabled": True},
}


def server_copy() -> dict:
    return copy.deepcopy(SAFE_SERVER)


class CheckGrpcPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "grpc.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_hardened_server_passes(self) -> None:
        code, rules, payload = self.rules_for(server_copy())
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_plaintext_and_weak_tls(self) -> None:
        plain = server_copy()
        plain["transport"]["tls_enabled"] = False
        listener = server_copy()
        listener["transport"]["plaintext_listener"] = True
        weak = server_copy()
        weak["transport"]["tls_min_version"] = "1.0"
        _, rules, payload = self.rules_for([plain, listener, weak])
        self.assertEqual(rules, {"GRPC-PLAINTEXT-TRANSPORT", "GRPC-TLS-WEAK-VERSION"})
        self.assertEqual(payload["summary"]["by_severity"]["high"], 2)

    def test_mtls_variants(self) -> None:
        none = server_copy()
        none["transport"]["client_auth"] = "none"
        optional = server_copy()
        optional["transport"]["client_auth"] = "optional"
        no_ca = server_copy()
        no_ca["transport"]["client_ca_configured"] = False
        flag_off = server_copy()
        flag_off["transport"]["mtls"] = False
        _, rules, _ = self.rules_for([none, optional, no_ca, flag_off])
        self.assertEqual(
            rules,
            {"GRPC-MTLS-DISABLED", "GRPC-CLIENT-CERT-OPTIONAL", "GRPC-CLIENT-CA-MISSING"},
        )

    def test_reflection_health_and_admin(self) -> None:
        reflection = server_copy()
        reflection["reflection"] = {"enabled": True, "requires_auth": False}
        health = server_copy()
        health["health"] = {"enabled": True, "public": True}
        admin = server_copy()
        admin["admin"] = {"enabled": True, "requires_auth": False}
        admin_public = server_copy()
        admin_public["admin"] = {"enabled": False, "public": True}
        _, rules, _ = self.rules_for([reflection, health, admin, admin_public])
        self.assertEqual(rules, {"GRPC-REFLECTION-UNAUTHENTICATED", "GRPC-HEALTH-PUBLIC", "GRPC-ADMIN-EXPOSED"})

    def test_auth_and_authorization(self) -> None:
        disabled = server_copy()
        disabled["auth"] = {
            "interceptor_enabled": False,
            "unary_interceptor": False,
            "stream_interceptor": False,
            "method_authorization": False,
            "anonymous_methods": ["HealthCheck"],
        }
        stream = server_copy()
        stream["auth"]["stream_interceptor"] = False
        _, rules, payload = self.rules_for([disabled, stream])
        self.assertEqual(
            rules,
            {
                "GRPC-AUTH-DISABLED",
                "GRPC-METHOD-AUTHZ-MISSING",
                "GRPC-ANONYMOUS-METHODS",
                "GRPC-STREAM-AUTH-MISSING",
            },
        )
        messages = [item["message"] for item in payload["findings"]]
        self.assertTrue(any("HealthCheck" in message for message in messages))

    def test_limits(self) -> None:
        deadline = server_copy()
        deadline["limits"]["enforce_deadline"] = False
        size = server_copy()
        size["limits"]["max_receive_message_bytes"] = 0
        concurrency = server_copy()
        concurrency["limits"]["max_concurrent_streams"] = 0
        keepalive = server_copy()
        keepalive["limits"]["min_keepalive_ping_ms"] = 1000
        keepalive["limits"]["permit_keepalive_without_stream"] = True
        rate = server_copy()
        rate["limits"]["rate_limit_enabled"] = False
        _, rules, payload = self.rules_for([deadline, size, concurrency, keepalive, rate])
        self.assertEqual(
            rules,
            {
                "GRPC-DEADLINE-UNENFORCED",
                "GRPC-MESSAGE-SIZE-UNBOUNDED",
                "GRPC-CONCURRENCY-UNBOUNDED",
                "GRPC-KEEPALIVE-AGGRESSIVE",
                "GRPC-RATE-LIMIT-DISABLED",
            },
        )
        self.assertEqual(payload["summary"]["by_severity"]["low"], 1)

    def test_grpc_web_errors_and_audit(self) -> None:
        web = server_copy()
        web["web"] = {"enabled": True, "cors_origins": ["*"], "cors_credentials": True}
        debug = server_copy()
        debug["errors"] = {"debug": True}
        audit = server_copy()
        audit["logging"]["audit_enabled"] = False
        dev_debug = server_copy()
        dev_debug["environment"] = "development"
        dev_debug["errors"] = {"debug": True}
        _, rules, payload = self.rules_for([web, debug, audit, dev_debug])
        self.assertEqual(
            rules,
            {"GRPC-WEB-CORS-WILDCARD-CREDENTIALS", "GRPC-ERROR-DEBUG-PRODUCTION", "GRPC-AUDIT-LOG-DISABLED"},
        )
        messages = [item["message"] for item in payload["findings"] if item["rule"] == "GRPC-ERROR-DEBUG-PRODUCTION"]
        self.assertEqual(len(messages), 1)

    def test_incomplete_posture(self) -> None:
        code, rules, payload = self.rules_for({"service": "minimal"})
        self.assertEqual(code, 0)
        self.assertEqual(rules, {"GRPC-INCOMPLETE-POSTURE"})
        message = payload["findings"][0]["message"]
        self.assertIn("transport.tls_enabled", message)
        self.assertIn("auth.method_authorization", message)

        path = self.write({"service": "minimal"}, "minimal.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "info"])
        self.assertEqual(code, 1)

    def test_proto_heuristics(self) -> None:
        proto = self.root / "service.proto"
        proto.write_text(
            """
syntax = "proto3";

service AdminService {
  // DeleteUser requires auth in the gateway, but comments are not options.
  rpc DeleteUser(DeleteUserRequest) returns (DeleteUserResponse);
  rpc ListUsers(ListUsersRequest) returns (ListUsersResponse) {
    option (my.authz.permission) = "users.read";
  }
  rpc RotateToken(RotateTokenRequest) returns (RotateTokenResponse) {
    option (google.api.http) = {
      post: "/v1/tokens/rotate"
      body: "*"
    };
    option (authz.scope) = "tokens.rotate";
  }
}

service Orders {
  rpc GetOrder(GetOrderRequest) returns (Order);
}
""",
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(proto), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 1)
        rules = [item["rule"] for item in payload["findings"]]
        self.assertEqual(rules.count("GRPC-PROTO-AUTH-UNANNOTATED"), 2)
        self.assertEqual(rules.count("GRPC-PROTO-SENSITIVE-RPC"), 1)
        messages = " | ".join(item["message"] for item in payload["findings"])
        self.assertIn("AdminService/DeleteUser", messages)
        self.assertNotIn("ListUsers", messages)
        self.assertNotIn("RotateToken", messages)
        self.assertIn("GetOrder", messages)

    def test_proto_without_service_is_reported(self) -> None:
        proto = self.root / "empty.proto"
        proto.write_text("syntax = \"proto3\";\nmessage Ping {}\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(proto), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual([item["rule"] for item in payload["findings"]], ["GRPC-PROTO-AUTH-UNANNOTATED"])

    def test_jsonl_combined_input_and_fail_on(self) -> None:
        bad = server_copy()
        bad["transport"]["tls_enabled"] = False
        path = self.root / "combined.jsonl"
        path.write_text(json.dumps(server_copy()) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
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
