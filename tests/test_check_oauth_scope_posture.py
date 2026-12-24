"""Tests for skills/oauth-scope-review/scripts/check_oauth_scope_posture.py."""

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

CHECKER = load_checker("oauth-scope-review", "check_oauth_scope_posture.py")

SAFE_POSTURE = {
    "client_id": "web-app",
    "environment": "production",
    "client_type": "confidential",
    "token_endpoint_auth_method": "private_key_jwt",
    "client_secret_storage": "vault",
    "grants": {
        "enabled": ["authorization_code", "refresh_token"],
        "implicit_enabled": False,
        "password_grant_enabled": False,
        "client_credentials_enabled": False,
    },
    "redirect": {
        "uris": ["https://app.example/callback"],
        "exact_match": True,
        "wildcards": False,
        "http_allowed": False,
        "localhost_allowed": False,
        "open_redirect": False,
    },
    "pkce": {"required": True, "method": "S256", "plain_allowed": False},
    "tokens": {
        "access_token_lifetime_seconds": 900,
        "refresh_token_lifetime_days": 30,
        "refresh_token_rotation": True,
        "reuse_detection": True,
        "id_token_lifetime_seconds": 300,
        "dpop_required": True,
        "mtls_bound": True,
    },
    "scopes": {
        "default": ["openid", "profile"],
        "allowed": ["openid", "profile", "email", "read:orders"],
        "wildcard_scopes": False,
        "admin_scope_requestable": False,
        "scope_minimization": True,
        "offline_access_requires_consent": True,
        "consent_required": True,
        "unvalidated_scope_passthrough": False,
    },
    "client_registration": {
        "dynamic_registration_enabled": False,
        "client_secret_required": True,
        "client_secret_expiry_days": 90,
    },
    "endpoints": {
        "authorization_tls": True,
        "token_tls": True,
        "userinfo_tls": True,
        "introspection_public": False,
        "cors_wildcard": False,
    },
    "audit": {
        "token_issuance_logged": True,
        "refresh_reuse_logged": True,
        "client_changes_logged": True,
    },
}


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckOAuthScopePostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "oauth.json") -> Path:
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

    def test_safe_posture_has_no_findings(self) -> None:
        code, rules, payload = self.rules_for(copy.deepcopy(SAFE_POSTURE))
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_grant_and_redirect_rules(self) -> None:
        cases = [
            ("OAUTH-IMPLICIT-GRANT-ENABLED", "grants.implicit_enabled", True),
            ("OAUTH-PASSWORD-GRANT-ENABLED", "grants.password_grant_enabled", True),
            ("OAUTH-CLIENT-CREDENTIALS-ADMIN-SCOPE", "grants.client_credentials_enabled", True),
            ("OAUTH-REDIRECT-WILDCARD", "redirect.uris", ["https://*.example/callback"]),
            ("OAUTH-REDIRECT-INSECURE-SCHEME", "redirect.uris", ["http://app.example/callback"]),
            ("OAUTH-REDIRECT-LOOPBACK-PRODUCTION", "redirect.uris", ["https://localhost:3000/callback"]),
            ("OAUTH-REDIRECT-OPEN-REDIRECT", "redirect.exact_match", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                if rule == "OAUTH-CLIENT-CREDENTIALS-ADMIN-SCOPE":
                    data = set_path(copy.deepcopy(SAFE_POSTURE), "grants.client_credentials_enabled", True)
                    data = set_path(data, "scopes.allowed", ["openid", "write:all"])
                    _, rules, _ = self.rules_for(data)
                    self.assertIn(rule, rules)
                else:
                    self.assert_rule(rule, path, value)

    def test_pkce_and_client_auth_rules(self) -> None:
        cases = [
            ("OAUTH-PKCE-MISSING", "pkce.required", False),
            ("OAUTH-PKCE-PLAIN-ALLOWED", "pkce.plain_allowed", True),
            ("OAUTH-TOKEN-AUTH-NONE", "token_endpoint_auth_method", "none"),
            ("OAUTH-CLIENT-SECRET-PLAINTEXT", "client_secret_storage", "env"),
            ("OAUTH-CLIENT-SECRET-NO-EXPIRY", "client_registration.client_secret_expiry_days", 0),
            ("OAUTH-DYNAMIC-CLIENT-REGISTRATION", "client_registration.dynamic_registration_enabled", True),
            ("OAUTH-CLIENT-SECRET-REQUIRED-OFF", "client_registration.client_secret_required", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_token_lifecycle_rules(self) -> None:
        cases = [
            ("OAUTH-ACCESS-TOKEN-LONG-LIVED", "tokens.access_token_lifetime_seconds", 7200),
            ("OAUTH-REFRESH-TOKEN-NO-ROTATION", "tokens.refresh_token_rotation", False),
            ("OAUTH-REFRESH-REUSE-DETECTION-OFF", "tokens.reuse_detection", False),
            ("OAUTH-REFRESH-TOKEN-LONG-LIVED", "tokens.refresh_token_lifetime_days", 180),
            ("OAUTH-ID-TOKEN-LONG-LIVED", "tokens.id_token_lifetime_seconds", 7200),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)
        data = set_path(copy.deepcopy(SAFE_POSTURE), "tokens.dpop_required", False)
        data = set_path(data, "tokens.mtls_bound", False)
        _, rules, _ = self.rules_for(data)
        self.assertIn("OAUTH-NO-SENDER-CONSTRAINING", rules)

    def test_scope_and_consent_rules(self) -> None:
        cases = [
            ("OAUTH-SCOPE-WILDCARD", "scopes.allowed", ["openid", "*"]),
            ("OAUTH-ADMIN-SCOPE-REQUESTABLE", "scopes.allowed", ["openid", "admin"]),
            ("OAUTH-DEFAULT-SCOPE-BROAD", "scopes.default", ["openid", "admin"]),
            ("OAUTH-SCOPE-MINIMIZATION-OFF", "scopes.scope_minimization", False),
            ("OAUTH-OFFLINE-ACCESS-NO-CONSENT", "scopes.offline_access_requires_consent", False),
            ("OAUTH-CONSENT-DISABLED", "scopes.consent_required", False),
            ("OAUTH-DYNAMIC-SCOPE-PASSTHROUGH", "scopes.unvalidated_scope_passthrough", True),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_endpoint_and_audit_rules(self) -> None:
        cases = [
            ("OAUTH-INTROSPECTION-PUBLIC", "endpoints.introspection_public", True),
            ("OAUTH-ENDPOINT-TLS-OFF", "endpoints.token_tls", False),
            ("OAUTH-CORS-WILDCARD", "endpoints.cors_wildcard", True),
            ("OAUTH-AUDIT-TOKEN-ISSUANCE-OFF", "audit.token_issuance_logged", False),
            ("OAUTH-AUDIT-REFRESH-REUSE-OFF", "audit.refresh_reuse_logged", False),
            ("OAUTH-AUDIT-CLIENT-CHANGES-OFF", "audit.client_changes_logged", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["pkce"]["required"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("OAUTH-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "OAUTH-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("pkce.required", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"clients": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "clients.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "pkce.required", False)
        jsonl = self.root / "clients.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("OAUTH-PKCE-MISSING", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "pkce.required", False), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"client_id": "legacy"}, "legacy.json")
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
