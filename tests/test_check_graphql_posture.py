"""Tests for skills/graphql-security-review/scripts/check_graphql_posture.py."""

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

CHECKER = load_checker("graphql-security-review", "check_graphql_posture.py")

SAFE_POSTURE = {
    "service": "orders-graphql",
    "environment": "production",
    "schema": {
        "introspection": {"enabled": True, "requires_auth": True, "public": False},
        "playground": {"enabled": False},
    },
    "query": {
        "max_depth": 12,
        "max_complexity": 1000,
        "static_cost_accounts_for_lists": True,
        "max_aliases": 20,
        "execution_timeout_ms": 5000,
    },
    "request": {
        "batching": {"enabled": True, "max_batch_size": 5},
        "rate_limit": {"enabled": True},
        "persisted_queries_required": True,
    },
    "authorization": {
        "field_level": True,
        "mutation_level": True,
        "object_level": True,
        "multi_tenant": True,
        "tenant_scoped": True,
        "sensitive_fields": ["User.email"],
        "sensitive_fields_guarded": True,
    },
    "transport": {
        "cors_origins": ["https://app.example"],
        "cors_credentials": True,
        "cookie_auth": True,
        "csrf_protection": True,
        "mutations_over_get": False,
    },
    "subscriptions": {
        "enabled": True,
        "auth_required": True,
        "origin_validation": True,
        "max_connections": 10,
    },
    "errors": {"debug": False, "stacktraces": False},
    "uploads": {
        "enabled": True,
        "max_bytes": 5242880,
        "allowed_types": ["image/png"],
    },
}


def posture_copy() -> dict:
    return copy.deepcopy(SAFE_POSTURE)


class CheckGraphqlPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "graphql.json") -> Path:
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

    def test_introspection_and_playground_exposure(self) -> None:
        posture = posture_copy()
        posture["schema"]["introspection"]["requires_auth"] = False
        posture["schema"]["playground"] = {"enabled": True, "requires_auth": False}
        public = posture_copy()
        public["schema"]["introspection"]["public"] = True
        _, rules, _ = self.rules_for([posture, public])
        self.assertEqual(rules, {"GQL-INTROSPECTION-PRODUCTION", "GQL-PLAYGROUND-PRODUCTION"})

    def test_unbounded_query_cost_controls(self) -> None:
        posture = posture_copy()
        posture["query"].update(
            {
                "max_depth": 0,
                "max_complexity": "unlimited",
                "max_aliases": "disabled",
                "execution_timeout_ms": 0,
            }
        )
        unweighted = posture_copy()
        unweighted["query"]["static_cost_accounts_for_lists"] = False
        _, rules, _ = self.rules_for([posture, unweighted])
        self.assertEqual(
            rules,
            {
                "GQL-QUERY-DEPTH-UNBOUNDED",
                "GQL-QUERY-COMPLEXITY-UNBOUNDED",
                "GQL-COMPLEXITY-LIST-UNWEIGHTED",
                "GQL-ALIAS-LIMIT-UNBOUNDED",
                "GQL-TIMEOUT-UNBOUNDED",
            },
        )

    def test_batching_rate_limit_and_persisted_queries(self) -> None:
        posture = posture_copy()
        posture["request"] = {
            "batching": {"enabled": True, "max_batch_size": 0},
            "rate_limit": {"enabled": False},
            "persisted_queries_required": False,
        }
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "GQL-BATCH-SIZE-UNBOUNDED",
                "GQL-RATE-LIMIT-DISABLED",
                "GQL-PERSISTED-QUERY-OPTIONAL",
            },
        )

    def test_authorization_and_tenant_isolation_gaps(self) -> None:
        posture = posture_copy()
        posture["authorization"].update(
            {
                "field_level": False,
                "mutation_level": False,
                "object_level": False,
                "multi_tenant": True,
                "tenant_scoped": False,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "GQL-FIELD-AUTH-MISSING",
                "GQL-MUTATION-AUTH-MISSING",
                "GQL-OBJECT-AUTH-MISSING",
                "GQL-TENANT-ISOLATION-MISSING",
            },
        )

    def test_sensitive_fields_marked_public_or_unguarded(self) -> None:
        unguarded = posture_copy()
        unguarded["authorization"]["sensitive_fields_guarded"] = False
        public = posture_copy()
        public["authorization"]["public_sensitive_fields"] = ["Admin.auditLog", "User.refreshToken"]
        _, rules, payload = self.rules_for([unguarded, public])
        self.assertEqual(rules, {"GQL-SENSITIVE-FIELD-UNGUARDED"})
        messages = [
            item["message"]
            for item in payload["findings"]
            if item["rule"] == "GQL-SENSITIVE-FIELD-UNGUARDED"
        ]
        self.assertTrue(any("Admin.auditLog" in message for message in messages))

    def test_transport_cors_csrf_and_get_mutations(self) -> None:
        posture = posture_copy()
        posture["transport"].update(
            {
                "cors_origins": ["*"],
                "cors_credentials": True,
                "cookie_auth": True,
                "csrf_protection": False,
                "mutations_over_get": True,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "GQL-CORS-WILDCARD-CREDENTIALS",
                "GQL-CSRF-PROTECTION-MISSING",
                "GQL-MUTATION-OVER-GET",
            },
        )

    def test_subscription_error_and_upload_risks(self) -> None:
        posture = posture_copy()
        posture["subscriptions"] = {
            "enabled": True,
            "auth_required": False,
            "origin_validation": False,
            "max_connections": 0,
        }
        posture["errors"] = {"debug": True, "stacktraces": True}
        posture["uploads"] = {"enabled": True, "max_bytes": 0, "allowed_types": []}
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "GQL-SUBSCRIPTION-AUTH-MISSING",
                "GQL-SUBSCRIPTION-ORIGIN-OPEN",
                "GQL-SUBSCRIPTION-CONNECTION-UNBOUNDED",
                "GQL-ERROR-DEBUG-PRODUCTION",
                "GQL-UPLOAD-UNBOUNDED",
            },
        )

    def test_incomplete_posture_is_explicit(self) -> None:
        path = self.write({"service": "legacy", "environment": "production", "query": {"max_depth": 10}})
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual([item["rule"] for item in payload["findings"]], ["GQL-INCOMPLETE-POSTURE"])
        message = payload["findings"][0]["message"]
        for field in ("query.max_complexity", "authorization.field_level", "request.rate_limit.enabled"):
            self.assertIn(field, message)

    def test_jsonl_directory_and_mixed_sdl_inputs(self) -> None:
        jsonl = self.root / "services.jsonl"
        unsafe = posture_copy()
        unsafe["query"]["max_depth"] = 0
        jsonl.write_text(json.dumps(posture_copy()) + "\n\n" + json.dumps(unsafe) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(jsonl), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        self.assertEqual({item["rule"] for item in payload["findings"]}, {"GQL-QUERY-DEPTH-UNBOUNDED"})

        folder = self.root / "exports"
        folder.mkdir()
        (folder / "services.json").write_text(
            json.dumps({"services": [posture_copy(), posture_copy()]}),
            encoding="utf-8",
        )
        (folder / "schema.graphql").write_text(
            "type Query { viewer: User @auth }\ntype User { id: ID! }\n",
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(folder), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertEqual(payload["summary"]["records"], 3)
        self.assertEqual(payload["findings"], [])

    def test_thresholds_and_rule_registry(self) -> None:
        posture = posture_copy()
        posture["request"]["persisted_queries_required"] = False
        path = self.write(posture)
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "medium"])
        self.assertEqual(code, 0)
        code, _, _ = run_checker(CHECKER, ["--input", str(path), "--fail-on", "low"])
        self.assertEqual(code, 1)

        code, out, _ = run_checker(CHECKER, ["--list-rules"])
        self.assertEqual(code, 0)
        lines = [line for line in out.splitlines() if line.strip()]
        self.assertEqual(len(lines), len(CHECKER.RULES))
        self.assertEqual(len(CHECKER.RULES), 29)
        for rule in CHECKER.RULES:
            self.assertIn(rule, out)

    def test_unrecognised_or_broken_input_returns_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no recognised", out)

        broken = self.root / "broken.json"
        broken.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(broken)])
        self.assertEqual(code, 2)

    def test_sdl_reports_heuristic_security_candidates(self) -> None:
        schema = self.root / "schema.graphql"
        schema.write_text(
            "\n".join(
                [
                    "scalar JSON",
                    "type Query {",
                    "  debugDump: String",
                    "  userEmail: String",
                    "}",
                    "type Mutation {",
                    "  deleteEverything: Boolean",
                    "  userPassword: String",
                    "}",
                    "type Subscription {",
                    "  adminEvents: String",
                    "}",
                ]
            ),
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(schema), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 1)
        self.assertEqual(
            {item["rule"] for item in payload["findings"]},
            {
                "GQL-SDL-MUTATION-AUTH-UNKNOWN",
                "GQL-SDL-SUBSCRIPTION-AUTH-UNKNOWN",
                "GQL-SDL-SENSITIVE-FIELD-UNKNOWN",
                "GQL-SDL-ADMIN-DEBUG-FIELD",
                "GQL-SDL-FLEXIBLE-SCALAR",
            },
        )

    def test_sdl_auth_directives_suppress_unknown_auth_candidates(self) -> None:
        schema = self.root / "guarded.graphql"
        schema.write_text(
            "\n".join(
                [
                    "type Query {",
                    '  debugDump: String @auth(role: "admin")',
                    "}",
                    "type Mutation {",
                    "  deleteEverything: Boolean @authenticated",
                    "}",
                    "type Subscription {",
                    "  adminEvents: String @requiresAuth",
                    "}",
                ]
            ),
            encoding="utf-8",
        )
        code, out, _ = run_checker(CHECKER, ["--input", str(schema), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["findings"], [])

    def test_sdl_custom_root_operation_types(self) -> None:
        schema = self.root / "custom-root.graphql"
        schema.write_text(
            "\n".join(
                [
                    "schema { query: RootQuery mutation: RootMutation }",
                    "type RootQuery { health: String }",
                    "type RootMutation { passwordReset(userId: ID!): Boolean }",
                ]
            ),
            encoding="utf-8",
        )
        _, out, _ = run_checker(CHECKER, ["--input", str(schema), "--json"])
        payload = json.loads(out)
        rules = {item["rule"] for item in payload["findings"]}
        self.assertIn("GQL-SDL-MUTATION-AUTH-UNKNOWN", rules)
        self.assertIn("GQL-SDL-SENSITIVE-FIELD-UNKNOWN", rules)


if __name__ == "__main__":
    unittest.main()
