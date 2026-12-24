"""Tests for skills/api-gateway-review/scripts/check_api_gateway_posture.py."""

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

CHECKER = load_checker("api-gateway-review", "check_api_gateway_posture.py")

SAFE_POSTURE = {
    "gateway": "edge-gateway",
    "environment": "production",
    "routes": [
        {
            "name": "orders",
            "path": "/api/orders/*",
            "methods": ["GET", "POST"],
            "auth_required": True,
            "public": False,
            "upstream_tls": True,
            "upstream_verify": True,
            "request_timeout_seconds": 30,
            "retry_enabled": False,
            "body_inspection": True,
        },
        {
            "name": "health",
            "path": "/healthz",
            "methods": ["GET"],
            "auth_required": False,
            "public": True,
            "upstream_tls": True,
            "upstream_verify": True,
            "request_timeout_seconds": 5,
            "retry_enabled": False,
            "body_inspection": True,
        },
    ],
    "default_policy": {
        "deny_by_default": True,
        "auth_required": True,
        "upstream_tls": True,
        "upstream_verify": True,
    },
    "waf": {
        "enabled": True,
        "mode": "block",
        "managed_rulesets": ["owasp-crs"],
        "paranoia_level": 2,
        "body_inspection": True,
        "bypass_paths": [],
        "test_mode_paths": [],
    },
    "admin_api": {"enabled": True, "public": False, "auth_required": True, "bound_localhost": True},
    "tls": {"min_version": "TLS1.2", "hsts": True, "tls_redirect": True, "client_cert_forwarding": "verified"},
    "limits": {
        "rate_limit_enabled": True,
        "rate_limit_per_route": True,
        "max_body_bytes": 1048576,
        "max_header_bytes": 16384,
        "connection_limit": 1000,
    },
    "headers": {
        "trust_x_forwarded_for": False,
        "trusted_proxies": ["10.0.0.0/8"],
        "strip_client_identity_headers": True,
        "cors_wildcard": False,
        "cors_credentials_wildcard": False,
    },
    "upstream": {"tls_verify": True, "ssrf_allowlist": True, "host_header_override": False},
    "auth": {
        "jwt_verify": True,
        "jwt_audience_checked": True,
        "jwt_issuer_checked": True,
        "jwt_expiry_checked": True,
        "jwt_alg_confusion_protected": True,
        "api_key_in_query": False,
    },
    "logging": {"access_log_enabled": True, "log_authorization": False, "log_cookies": False, "log_body": False},
    "deployment": {"debug_endpoints": False, "metrics_public": False},
}


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


def set_route(data: dict, index: int, key: str, value: object) -> dict:
    data["routes"][index][key] = value
    return data


class CheckApiGatewayPostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "gateway.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def assert_rule(self, rule: str, path: str, value: object) -> None:
        data = set_path(copy.deepcopy(SAFE_POSTURE), path, value)
        _, rules, _ = self.rules_for(data)
        self.assertIn(rule, rules, f"{rule} not emitted for {path}={value!r}")

    def assert_route_rule(self, rule: str, key: str, value: object, index: int = 0) -> None:
        data = set_route(copy.deepcopy(SAFE_POSTURE), index, key, value)
        _, rules, _ = self.rules_for(data)
        self.assertIn(rule, rules, f"{rule} not emitted for routes[{index}].{key}={value!r}")

    def test_safe_posture_has_no_findings(self) -> None:
        code, rules, payload = self.rules_for(copy.deepcopy(SAFE_POSTURE))
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_route_auth_public_and_method_rules(self) -> None:
        self.assert_route_rule("GW-ROUTE-AUTH-MISSING", "auth_required", False, 0)
        self.assert_route_rule("GW-ROUTE-PUBLIC-SENSITIVE", "public", True, 0)
        self.assert_route_rule("GW-ROUTE-WILDCARD-METHODS", "methods", ["*"], 0)
        self.assert_route_rule("GW-ROUTE-PUBLIC-SENSITIVE", "methods", ["POST"], 1)
        self.assert_route_rule("GW-ROUTE-PUBLIC-SENSITIVE", "path", "/admin/users", 1)

    def test_route_upstream_and_resilience_rules(self) -> None:
        self.assert_route_rule("GW-ROUTE-UPSTREAM-TLS-OFF", "upstream_tls", False, 0)
        self.assert_route_rule("GW-ROUTE-UPSTREAM-VERIFY-OFF", "upstream_verify", False, 0)
        self.assert_route_rule("GW-ROUTE-NO-TIMEOUT", "request_timeout_seconds", 0, 0)
        self.assert_route_rule("GW-ROUTE-NO-TIMEOUT", "request_timeout_seconds", 900, 0)
        self.assert_route_rule("GW-ROUTE-RETRY-ON-WRITE", "retry_enabled", True, 0)
        self.assert_route_rule("GW-ROUTE-BODY-INSPECTION-OFF", "body_inspection", False, 0)

    def test_default_policy_and_waf_rules(self) -> None:
        cases = [
            ("GW-DEFAULT-ALLOW", "default_policy.deny_by_default", False),
            ("GW-ROUTE-UPSTREAM-TLS-OFF", "default_policy.upstream_tls", False),
            ("GW-ROUTE-UPSTREAM-VERIFY-OFF", "default_policy.upstream_verify", False),
            ("GW-WAF-DISABLED", "waf.enabled", False),
            ("GW-WAF-DETECT-ONLY", "waf.mode", "detect"),
            ("GW-WAF-NO-MANAGED-RULES", "waf.managed_rulesets", []),
            ("GW-WAF-LOW-PARANOIA", "waf.paranoia_level", 1),
            ("GW-WAF-BYPASS-PATHS", "waf.bypass_paths", ["/api/internal/*"]),
            ("GW-WAF-TEST-MODE-PRODUCTION", "waf.test_mode_paths", ["/api/legacy/*"]),
            ("GW-WAF-NO-BODY-INSPECTION", "waf.body_inspection", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_admin_api_and_tls_rules(self) -> None:
        cases = [
            ("GW-ADMIN-API-PUBLIC", "admin_api.public", True),
            ("GW-ADMIN-API-NO-AUTH", "admin_api.auth_required", False),
            ("GW-ADMIN-API-NOT-LOCAL", "admin_api.bound_localhost", False),
            ("GW-TLS-MIN-WEAK", "tls.min_version", "TLS1.1"),
            ("GW-TLS-REDIRECT-OFF", "tls.tls_redirect", False),
            ("GW-HSTS-OFF", "tls.hsts", False),
            ("GW-CLIENT-CERT-FORWARDING-UNVERIFIED", "tls.client_cert_forwarding", "unverified"),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_limits_headers_and_cors_rules(self) -> None:
        cases = [
            ("GW-RATE-LIMIT-OFF", "limits.rate_limit_enabled", False),
            ("GW-RATE-LIMIT-PER-ROUTE-OFF", "limits.rate_limit_per_route", False),
            ("GW-MAX-BODY-UNBOUNDED", "limits.max_body_bytes", 0),
            ("GW-MAX-BODY-UNBOUNDED", "limits.max_body_bytes", 52428800),
            ("GW-MAX-HEADER-UNBOUNDED", "limits.max_header_bytes", 0),
            ("GW-CONNECTION-LIMIT-UNBOUNDED", "limits.connection_limit", 0),
            ("GW-IDENTITY-HEADER-INJECTION", "headers.strip_client_identity_headers", False),
            ("GW-CORS-WILDCARD", "headers.cors_wildcard", True),
            ("GW-CORS-CREDENTIALS-WILDCARD", "headers.cors_credentials_wildcard", True),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_auth_upstream_logging_and_deployment_rules(self) -> None:
        cases = [
            ("GW-JWT-AUDIENCE-UNCHECKED", "auth.jwt_audience_checked", False),
            ("GW-JWT-ISSUER-UNCHECKED", "auth.jwt_issuer_checked", False),
            ("GW-JWT-EXPIRY-UNCHECKED", "auth.jwt_expiry_checked", False),
            ("GW-JWT-ALG-UNSAFE", "auth.jwt_alg_confusion_protected", False),
            ("GW-API-KEY-IN-QUERY", "auth.api_key_in_query", True),
            ("GW-UPSTREAM-TLS-VERIFY-OFF", "upstream.tls_verify", False),
            ("GW-UPSTREAM-SSRF-ALLOWLIST-OFF", "upstream.ssrf_allowlist", False),
            ("GW-UPSTREAM-HOST-OVERRIDE", "upstream.host_header_override", True),
            ("GW-LOGGING-SENSITIVE", "logging.log_authorization", True),
            ("GW-LOGGING-SENSITIVE", "logging.log_cookies", True),
            ("GW-LOGGING-SENSITIVE", "logging.log_body", True),
            ("GW-ACCESS-LOG-OFF", "logging.access_log_enabled", False),
            ("GW-DEBUG-ENDPOINTS", "deployment.debug_endpoints", True),
            ("GW-METRICS-PUBLIC", "deployment.metrics_public", True),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)
        data = set_path(copy.deepcopy(SAFE_POSTURE), "headers.trust_x_forwarded_for", True)
        data = set_path(data, "headers.trusted_proxies", ["0.0.0.0/0"])
        _, rules, _ = self.rules_for(data)
        self.assertIn("GW-XFF-TRUST-UNRESTRICTED", rules)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["waf"]["mode"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("GW-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "GW-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("waf.mode", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"gateways": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "gateways.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "waf.enabled", False)
        jsonl = self.root / "gateways.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("GW-WAF-DISABLED", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "waf.enabled", False), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"gateway": "legacy"}, "legacy.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(info_path), "--fail-on", "info"])
        self.assertEqual(code, 1)
        safe_path = self.write(copy.deepcopy(SAFE_POSTURE), "safe.json")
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
