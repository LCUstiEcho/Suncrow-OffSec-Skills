"""Tests for skills/service-mesh-review/scripts/check_service_mesh.py."""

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

CHECKER = load_checker("service-mesh-review", "check_service_mesh.py")

SAFE_POSTURE = {
    "mesh": "prod-mesh",
    "environment": "production",
    "platform": "istio",
    "control_plane": {
        "version_supported": True,
        "eol": False,
        "patch_age_days": 30,
        "admin_interface_public": False,
        "admin_mtls_required": True,
        "admin_auth_enabled": True,
        "webhook_failure_policy_fail": True,
        "webhook_timeout_seconds": 10,
        "rbac_enabled": True,
        "audit_logging_enabled": True,
    },
    "mtls": {
        "mode": "STRICT",
        "permissive_namespaces": False,
        "peer_auth_enforced": True,
        "sds_enabled": True,
        "cert_ttl_hours": 24,
        "cert_rotation_configured": True,
        "trust_domain_isolated": True,
        "shared_trust_domain": False,
    },
    "workload": {
        "sidecar_injection_enforced": True,
        "plaintext_workloads_allowed": False,
        "host_network_allowed": False,
        "privileged_allowed": False,
        "run_as_root_allowed": False,
        "automount_token_disabled": True,
        "images_digest_pinned": True,
        "drop_all_capabilities": True,
        "proxy_version_current": True,
        "proxy_drift_count": 0,
    },
    "authorization": {
        "default_deny": True,
        "wildcard_rules": False,
        "rbac_policy_enabled": True,
        "jwt_auth_enabled": True,
        "jwt_audience_validated": True,
        "jwt_issuer_validated": True,
        "ext_authz_enabled": True,
        "ext_authz_fail_open": False,
        "identity_headers_sanitized": True,
        "legacy_allow_all": False,
    },
    "gateway": {
        "external_exposed": True,
        "tls_required": True,
        "tls_min_version": "1.2",
        "https_redirect": True,
        "host_wildcard": False,
        "waf_enabled": True,
        "automated_cert_rotation": True,
        "cert_expiry_days": 90,
        "direct_pod_exposure": False,
        "admin_port_public": False,
    },
    "egress": {
        "registry_only": True,
        "egress_gateway_enforced": True,
        "wildcard_egress_allow": False,
        "tls_origination": True,
        "audit_logging": True,
    },
    "traffic": {
        "default_timeout_configured": True,
        "unbounded_retries": False,
        "retry_budget": True,
        "outlier_detection": True,
        "connection_pool_limits": True,
        "circuit_breaker_enabled": True,
    },
    "telemetry": {
        "access_logging_enabled": True,
        "metrics_enabled": True,
        "tracing_enabled": True,
        "sensitive_headers_logged": False,
        "envoy_admin_restricted": True,
        "debug_endpoints_disabled": True,
        "telemetry_sink_authenticated": True,
    },
}

RULE_CASES = [
    ("MESH-CONTROL-PLANE-EOL", "control_plane.eol", True),
    ("MESH-CONTROL-PLANE-STALE", "control_plane.patch_age_days", 200),
    ("MESH-CONTROL-PLANE-UNSUPPORTED", "control_plane.version_supported", False),
    ("MESH-ADMIN-INTERFACE-PUBLIC", "control_plane.admin_interface_public", True),
    ("MESH-ADMIN-NO-MTLS", "control_plane.admin_mtls_required", False),
    ("MESH-ADMIN-NO-AUTH", "control_plane.admin_auth_enabled", False),
    ("MESH-WEBHOOK-FAIL-OPEN", "control_plane.webhook_failure_policy_fail", False),
    ("MESH-WEBHOOK-TIMEOUT-UNBOUNDED", "control_plane.webhook_timeout_seconds", 60),
    ("MESH-RBAC-DISABLED", "control_plane.rbac_enabled", False),
    ("MESH-AUDIT-LOGGING-OFF", "control_plane.audit_logging_enabled", False),
    ("MESH-MTLS-NOT-STRICT", "mtls.mode", "PERMISSIVE"),
    ("MESH-MTLS-NOT-STRICT", "mtls.mode", "DISABLE"),
    ("MESH-MTLS-PERMISSIVE-NAMESPACE", "mtls.permissive_namespaces", True),
    ("MESH-PEER-AUTH-MISSING", "mtls.peer_auth_enforced", False),
    ("MESH-SDS-DISABLED", "mtls.sds_enabled", False),
    ("MESH-CERT-TTL-LONG", "mtls.cert_ttl_hours", 720),
    ("MESH-CERT-ROTATION-OFF", "mtls.cert_rotation_configured", False),
    ("MESH-TRUST-DOMAIN-SHARED", "mtls.shared_trust_domain", True),
    ("MESH-TRUST-DOMAIN-SHARED", "mtls.trust_domain_isolated", False),
    ("MESH-SIDECAR-BYPASS", "workload.sidecar_injection_enforced", False),
    ("MESH-PLAINTEXT-WORKLOADS", "workload.plaintext_workloads_allowed", True),
    ("MESH-HOST-NETWORK-ALLOWED", "workload.host_network_allowed", True),
    ("MESH-PRIVILEGED-ALLOWED", "workload.privileged_allowed", True),
    ("MESH-ROOT-ALLOWED", "workload.run_as_root_allowed", True),
    ("MESH-AUTOMOUNT-TOKEN", "workload.automount_token_disabled", False),
    ("MESH-IMAGE-NOT-PINNED", "workload.images_digest_pinned", False),
    ("MESH-CAPABILITIES-NOT-DROPPED", "workload.drop_all_capabilities", False),
    ("MESH-PROXY-DRIFT", "workload.proxy_drift_count", 3),
    ("MESH-PROXY-DRIFT", "workload.proxy_version_current", False),
    ("MESH-AUTHZ-DEFAULT-ALLOW", "authorization.default_deny", False),
    ("MESH-AUTHZ-WILDCARD", "authorization.wildcard_rules", True),
    ("MESH-RBAC-POLICY-OFF", "authorization.rbac_policy_enabled", False),
    ("MESH-JWT-AUTH-OFF", "authorization.jwt_auth_enabled", False),
    ("MESH-JWT-AUDIENCE-UNCHECKED", "authorization.jwt_audience_validated", False),
    ("MESH-JWT-ISSUER-UNCHECKED", "authorization.jwt_issuer_validated", False),
    ("MESH-EXT-AUTHZ-OFF", "authorization.ext_authz_enabled", False),
    ("MESH-EXT-AUTHZ-FAIL-OPEN", "authorization.ext_authz_fail_open", True),
    ("MESH-IDENTITY-HEADER-UNSANITIZED", "authorization.identity_headers_sanitized", False),
    ("MESH-LEGACY-ALLOW-ALL", "authorization.legacy_allow_all", True),
    ("MESH-GATEWAY-TLS-OFF", "gateway.tls_required", False),
    ("MESH-GATEWAY-TLS-WEAK", "gateway.tls_min_version", "1.0"),
    ("MESH-GATEWAY-NO-REDIRECT", "gateway.https_redirect", False),
    ("MESH-GATEWAY-HOST-WILDCARD", "gateway.host_wildcard", True),
    ("MESH-GATEWAY-NO-WAF", "gateway.waf_enabled", False),
    ("MESH-GATEWAY-CERT-MANUAL", "gateway.automated_cert_rotation", False),
    ("MESH-GATEWAY-CERT-EXPIRY-SOON", "gateway.cert_expiry_days", 5),
    ("MESH-GATEWAY-DIRECT-POD", "gateway.direct_pod_exposure", True),
    ("MESH-GATEWAY-ADMIN-PORT-PUBLIC", "gateway.admin_port_public", True),
    ("MESH-EGRESS-UNRESTRICTED", "egress.registry_only", False),
    ("MESH-EGRESS-NO-GATEWAY", "egress.egress_gateway_enforced", False),
    ("MESH-EGRESS-WILDCARD", "egress.wildcard_egress_allow", True),
    ("MESH-EGRESS-NO-TLS-ORIGINATION", "egress.tls_origination", False),
    ("MESH-EGRESS-NO-AUDIT", "egress.audit_logging", False),
    ("MESH-NO-TIMEOUTS", "traffic.default_timeout_configured", False),
    ("MESH-UNBOUNDED-RETRIES", "traffic.unbounded_retries", True),
    ("MESH-NO-RETRY-BUDGET", "traffic.retry_budget", False),
    ("MESH-NO-OUTLIER-DETECTION", "traffic.outlier_detection", False),
    ("MESH-NO-CONNECTION-LIMITS", "traffic.connection_pool_limits", False),
    ("MESH-NO-CIRCUIT-BREAKER", "traffic.circuit_breaker_enabled", False),
    ("MESH-ACCESS-LOGGING-OFF", "telemetry.access_logging_enabled", False),
    ("MESH-METRICS-OFF", "telemetry.metrics_enabled", False),
    ("MESH-TRACING-OFF", "telemetry.tracing_enabled", False),
    ("MESH-SENSITIVE-HEADERS-LOGGED", "telemetry.sensitive_headers_logged", True),
    ("MESH-ENVOY-ADMIN-EXPOSED", "telemetry.envoy_admin_restricted", False),
    ("MESH-DEBUG-ENDPOINTS-ENABLED", "telemetry.debug_endpoints_disabled", False),
    ("MESH-TELEMETRY-SINK-UNAUTH", "telemetry.telemetry_sink_authenticated", False),
]


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckServiceMeshTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "mesh.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_safe_posture_has_no_findings(self) -> None:
        code, rules, payload = self.rules_for(copy.deepcopy(SAFE_POSTURE))
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_each_rule_is_triggered_by_its_case(self) -> None:
        for rule, path, value in RULE_CASES:
            with self.subTest(rule=rule, path=path, value=value):
                data = set_path(copy.deepcopy(SAFE_POSTURE), path, value)
                _, rules, _ = self.rules_for(data)
                self.assertIn(rule, rules, f"{rule} not emitted for {path}={value!r}")

    def test_rule_table_matches_registry(self) -> None:
        exercised = {rule for rule, _, _ in RULE_CASES}
        expected = set(CHECKER.RULES) - {"MESH-INCOMPLETE-POSTURE"}
        self.assertEqual(exercised, expected)
        for rule, (severity, description) in CHECKER.RULES.items():
            self.assertIn(severity, {"high", "medium", "low", "info"})
            self.assertTrue(description)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["mtls"]["mode"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("MESH-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "MESH-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("mtls.mode", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"meshes": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "meshes.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "mtls.mode", "PERMISSIVE")
        jsonl = self.root / "meshes.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("MESH-MTLS-NOT-STRICT", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "mtls.mode", "PERMISSIVE"), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"mesh": "legacy"}, "legacy.json")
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
