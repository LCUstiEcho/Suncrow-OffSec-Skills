"""Tests for skills/kubernetes-control-plane-review/scripts/check_k8s_control_plane_posture.py."""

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

CHECKER = load_checker("kubernetes-control-plane-review", "check_k8s_control_plane_posture.py")

SAFE_POSTURE = {
    "cluster": "prod-east",
    "environment": "production",
    "api_server": {
        "tls_enabled": True,
        "tls_min_version": "VersionTLS12",
        "client_ca_file": "/etc/kubernetes/pki/ca.crt",
        "anonymous_auth_enabled": False,
        "authorization_modes": ["Node", "RBAC", "Webhook"],
        "static_token_auth": False,
        "insecure_port": 0,
        "always_allow_paths": [],
        "profiling": False,
        "debug": False,
        "audit_logging": True,
        "audit_level": "Metadata",
        "audit_sink_public": False,
        "admission_plugins": ["NodeRestriction", "PodSecurity"],
        "admission_plugin_disabled": [],
        "encryption_at_rest": True,
        "encryption_provider": "kms",
        "service_account_issuer": "https://oidc.prod.example/tokens",
        "service_account_audience": "api",
        "max_request_bytes": 1048576,
        "public_exposure": True,
        "allowed_cidrs": ["203.0.113.0/24"],
    },
    "etcd": {
        "client_tls": True,
        "peer_tls": True,
        "client_cert_auth": True,
        "anonymous_auth": False,
        "listen_client": "127.0.0.1:2379",
        "public_exposure": False,
        "encryption_at_rest": True,
        "backup_enabled": True,
        "backup_encrypted": True,
        "backup_offsite": True,
        "backup_age_days": 3,
    },
    "kubelet": {
        "anonymous_auth": False,
        "authorization_mode": "Webhook",
        "read_only_port": 0,
        "certificate_rotation": True,
    },
    "scheduler": {"profiling": False, "bind_address": "127.0.0.1"},
    "controller_manager": {"profiling": False, "bind_address": "127.0.0.1"},
    "rbac": {
        "default_cluster_admin_bindings": 0,
        "wildcard_cluster_admin": False,
        "node_restriction_enabled": True,
    },
    "secrets": {"bound_tokens": True},
    "pki": {"cert_expiry_days": 90},
}


def set_path(data: dict, path: str, value: object) -> dict:
    cur = data
    parts = path.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return data


class CheckK8sControlPlanePostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "k8s.json") -> Path:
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

    def test_api_auth_and_transport_rules(self) -> None:
        cases = [
            ("KCP-API-ANONYMOUS-AUTH", "api_server.anonymous_auth_enabled", True),
            ("KCP-API-AUTHZ-ALWAYS-ALLOW", "api_server.authorization_modes", ["AlwaysAllow"]),
            ("KCP-API-AUTHZ-ALWAYS-ALLOW", "api_server.authorization_modes", ["Node", "Webhook"]),
            ("KCP-API-STATIC-TOKEN-AUTH", "api_server.static_token_auth", True),
            ("KCP-API-INSECURE-PORT", "api_server.insecure_port", 8080),
            ("KCP-API-PLAINTEXT-TRANSPORT", "api_server.tls_enabled", False),
            ("KCP-API-WEAK-TLS", "api_server.tls_min_version", "VersionTLS11"),
            ("KCP-API-CLIENT-CERT-MISSING", "api_server.client_ca_file", False),
            ("KCP-API-ALWAYS-ALLOW-PATHS", "api_server.always_allow_paths", ["/healthz", "/version"]),
            ("KCP-API-PROFILING-ENABLED", "api_server.profiling", True),
            ("KCP-API-PROFILING-ENABLED", "api_server.debug", True),
            ("KCP-API-SERVICE-ACCOUNT-ISSUER", "api_server.service_account_issuer", "https://kubernetes.default.svc"),
            ("KCP-API-MAX-REQUEST-BYTES", "api_server.max_request_bytes", 0),
            ("KCP-API-PUBLIC-INTERNET", "api_server.allowed_cidrs", ["0.0.0.0/0"]),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_api_audit_admission_and_encryption_rules(self) -> None:
        cases = [
            ("KCP-API-AUDIT-DISABLED", "api_server.audit_logging", False),
            ("KCP-API-AUDIT-LEVEL-NONE", "api_server.audit_level", "None"),
            ("KCP-API-AUDIT-SINK-PUBLIC", "api_server.audit_sink_public", True),
            ("KCP-API-ADMISSION-NODERESTRICTION", "api_server.admission_plugins", ["PodSecurity"]),
            ("KCP-API-ADMISSION-PODSECURITY", "api_server.admission_plugins", ["NodeRestriction"]),
            ("KCP-API-ENCRYPTION-OFF", "api_server.encryption_at_rest", False),
            ("KCP-API-ENCRYPTION-WEAK", "api_server.encryption_provider", "identity"),
            ("KCP-API-ENCRYPTION-WEAK", "api_server.encryption_provider", "aescbc"),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_etcd_rules(self) -> None:
        cases = [
            ("KCP-ETCD-CLIENT-TLS-OFF", "etcd.client_tls", False),
            ("KCP-ETCD-PEER-TLS-OFF", "etcd.peer_tls", False),
            ("KCP-ETCD-ANONYMOUS-AUTH", "etcd.anonymous_auth", True),
            ("KCP-ETCD-ANONYMOUS-AUTH", "etcd.client_cert_auth", False),
            ("KCP-ETCD-PUBLIC-EXPOSURE", "etcd.listen_client", "0.0.0.0:2379"),
            ("KCP-ETCD-ENCRYPTION-OFF", "etcd.encryption_at_rest", False),
            ("KCP-ETCD-BACKUP-MISSING", "etcd.backup_enabled", False),
            ("KCP-ETCD-BACKUP-UNENCRYPTED", "etcd.backup_encrypted", False),
            ("KCP-ETCD-BACKUP-OFFSITE-MISSING", "etcd.backup_offsite", False),
            ("KCP-ETCD-BACKUP-STALE", "etcd.backup_age_days", 14),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_kubelet_rbac_pki_and_bind_rules(self) -> None:
        cases = [
            ("KCP-KUBELET-ANONYMOUS-AUTH", "kubelet.anonymous_auth", True),
            ("KCP-KUBELET-AUTHZ-ALWAYS-ALLOW", "kubelet.authorization_mode", "AlwaysAllow"),
            ("KCP-KUBELET-READONLY-PORT", "kubelet.read_only_port", 10255),
            ("KCP-KUBELET-CERT-ROTATION-OFF", "kubelet.certificate_rotation", False),
            ("KCP-RBAC-CLUSTER-ADMIN-BINDING", "rbac.default_cluster_admin_bindings", 1),
            ("KCP-RBAC-WILDCARD", "rbac.wildcard_cluster_admin", True),
            ("KCP-RBAC-NODERESTRICTION-OFF", "rbac.node_restriction_enabled", False),
            ("KCP-SA-LONG-LIVED-TOKEN", "secrets.bound_tokens", False),
            ("KCP-PKI-CERT-EXPIRY-SOON", "pki.cert_expiry_days", 10),
            ("KCP-CONTROLPLANE-INSECURE-BIND", "scheduler.bind_address", "0.0.0.0"),
            ("KCP-CONTROLPLANE-INSECURE-BIND", "controller_manager.profiling", True),
            ("KCP-CONTROLPLANE-INSECURE-BIND", "scheduler.tls", False),
        ]
        for rule, path, value in cases:
            with self.subTest(rule=rule, path=path, value=value):
                self.assert_rule(rule, path, value)

    def test_incomplete_posture_is_info(self) -> None:
        data = copy.deepcopy(SAFE_POSTURE)
        del data["etcd"]["client_tls"]
        _, rules, payload = self.rules_for(data)
        self.assertIn("KCP-INCOMPLETE-POSTURE", rules)
        finding = [item for item in payload["findings"] if item["rule"] == "KCP-INCOMPLETE-POSTURE"][0]
        self.assertEqual(finding["severity"], "info")
        self.assertIn("etcd.client_tls", finding["message"])

    def test_wrappers_jsonl_and_directory_inputs(self) -> None:
        wrapped = self.write({"clusters": [copy.deepcopy(SAFE_POSTURE), copy.deepcopy(SAFE_POSTURE)]}, "clusters.json")
        code, out, _ = run_checker(CHECKER, ["--input", str(wrapped), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["records"], 2)
        bad = set_path(copy.deepcopy(SAFE_POSTURE), "api_server.anonymous_auth_enabled", True)
        jsonl = self.root / "clusters.jsonl"
        jsonl.write_text(json.dumps(copy.deepcopy(SAFE_POSTURE)) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(self.root), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["records"], 4)
        self.assertEqual(payload["summary"]["files"], 2)
        self.assertIn("KCP-API-ANONYMOUS-AUTH", {item["rule"] for item in payload["findings"]})

    def test_fail_on_and_exit_codes(self) -> None:
        bad_path = self.write(set_path(copy.deepcopy(SAFE_POSTURE), "api_server.anonymous_auth_enabled", True), "bad.json")
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"cluster": "legacy"}, "legacy.json")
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
