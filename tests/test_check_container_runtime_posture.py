"""Tests for skills/container-runtime-review/scripts/check_container_runtime_posture.py."""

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

CHECKER = load_checker("container-runtime-review", "check_container_runtime_posture.py")

SAFE_POSTURE = {
    "host": "docker-prod-01",
    "runtime": "docker",
    "environment": "production",
    "daemon": {
        "remote_api_exposed": False,
        "tls_remote_api": True,
        "insecure_registries": [],
        "userns_remap": True,
        "icc": False,
        "seccomp_default": True,
        "apparmor_default": True,
        "live_restore": True,
        "authorization_plugin": True,
        "rootless": True,
        "auditd_enabled": True,
        "docker_socket_group_members": [],
    },
    "containers": [
        {
            "name": "api",
            "privileged": False,
            "user": "1000",
            "read_only_rootfs": True,
            "cap_drop": ["ALL"],
            "cap_add": [],
            "no_new_privileges": True,
            "seccomp": "runtime/default",
            "apparmor": "docker-default",
            "mounts_docker_socket": False,
            "host_path_mounts": [],
            "devices": [],
            "host_network": False,
            "host_pid": False,
            "host_ipc": False,
            "memory_limit_mb": 512,
            "cpu_limit": 1.0,
            "image_tag": "1.4.2",
            "image_digest_pinned": True,
            "signed": True,
            "scan_status": "passed",
        }
    ],
    "images": [{"name": "api:1.4.2", "digest_pinned": True, "signed": True, "scan_status": "passed"}],
}


def posture_copy() -> dict:
    return copy.deepcopy(SAFE_POSTURE)


class CheckContainerRuntimePostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "runtime.json") -> Path:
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

    def test_privileged_container_namespaces_sockets_and_devices(self) -> None:
        posture = posture_copy()
        container = posture["containers"][0]
        container.update(
            {
                "privileged": True,
                "host_pid": True,
                "host_network": True,
                "host_ipc": True,
                "host_path_mounts": ["/var/run/docker.sock", "/etc/kubernetes"],
                "devices": ["/dev/sda"],
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "CTR-PRIVILEGED-CONTAINER",
                "CTR-HOST-PID",
                "CTR-HOST-NETWORK",
                "CTR-HOST-IPC",
                "CTR-DOCKER-SOCKET-MOUNTED",
                "CTR-HOST-PATH-MOUNT",
                "CTR-DEVICE-EXPOSED",
            },
        )

    def test_identity_and_kernel_hardening(self) -> None:
        posture = posture_copy()
        posture["containers"][0].update(
            {
                "user": "root",
                "read_only_rootfs": False,
                "cap_drop": [],
                "cap_add": ["SYS_ADMIN", "NET_RAW"],
                "no_new_privileges": False,
                "seccomp": "unconfined",
                "apparmor": "disabled",
            }
        )
        _, rules, payload = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "CTR-ROOT-USER",
                "CTR-ROOTFS-WRITABLE",
                "CTR-CAPABILITIES-NOT-DROPPED",
                "CTR-DANGEROUS-CAP-ADDED",
                "CTR-NO-NEW-PRIVILEGES-OFF",
                "CTR-SECCOMP-DISABLED",
                "CTR-APPARMOR-DISABLED",
            },
        )
        dangerous = [item for item in payload["findings"] if item["rule"] == "CTR-DANGEROUS-CAP-ADDED"]
        self.assertEqual(len(dangerous), 1)
        self.assertIn("SYS_ADMIN", dangerous[0]["message"])
        numeric_root = posture_copy()
        numeric_root["containers"][0]["user"] = "0:0"
        _, rules, _ = self.rules_for(numeric_root)
        self.assertEqual(rules, {"CTR-ROOT-USER"})

    def test_resource_limits_and_image_hygiene(self) -> None:
        posture = posture_copy()
        posture["containers"][0].update(
            {
                "memory_limit_mb": 0,
                "cpu_limit": 0,
                "image_tag": "latest",
                "image_digest_pinned": False,
                "signed": False,
                "scan_status": "not-scanned",
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "CTR-NO-MEMORY-LIMIT",
                "CTR-NO-CPU-LIMIT",
                "CTR-LATEST-TAG",
                "CTR-DIGEST-NOT-PINNED",
                "CTR-IMAGE-UNSIGNED",
                "CTR-IMAGE-SCAN-MISSING",
            },
        )
        images = posture_copy()
        images["images"] = [{"name": "api:latest", "digest_pinned": False, "signed": False, "scan_status": "failed"}]
        _, rules, payload = self.rules_for(images)
        self.assertEqual(rules, {"CTR-DIGEST-NOT-PINNED", "CTR-IMAGE-UNSIGNED", "CTR-IMAGE-SCAN-MISSING"})
        self.assertEqual(payload["summary"]["by_severity"]["medium"], 2)

    def test_daemon_posture(self) -> None:
        posture = posture_copy()
        posture["daemon"].update(
            {
                "remote_api_exposed": True,
                "insecure_registries": ["registry.local:5000"],
                "userns_remap": False,
                "icc": True,
                "authorization_plugin": False,
                "rootless": False,
                "live_restore": False,
                "docker_socket_group_members": ["alice", "bob"],
                "auditd_enabled": False,
                "seccomp_default": False,
            }
        )
        _, rules, _ = self.rules_for(posture)
        self.assertEqual(
            rules,
            {
                "CTR-DAEMON-REMOTE-API-EXPOSED",
                "CTR-DAEMON-INSECURE-REGISTRY",
                "CTR-DAEMON-USERNS-REMAPPING-OFF",
                "CTR-DAEMON-ICC-TRUE",
                "CTR-DAEMON-NO-AUTHZ-PLUGIN",
                "CTR-DAEMON-ROOTLESS-OFF",
                "CTR-DAEMON-LIVE-RESTORE-OFF",
                "CTR-DOCKER-GROUP-BROAD",
                "CTR-AUDITD-OFF",
                "CTR-DAEMON-SECCOMP-DISABLED",
            },
        )
        plaintext_api = posture_copy()
        plaintext_api["daemon"]["remote_api_exposed"] = False
        plaintext_api["daemon"]["remote_api_enabled"] = True
        plaintext_api["daemon"]["tls_remote_api"] = False
        _, rules, _ = self.rules_for(plaintext_api)
        self.assertEqual(rules, {"CTR-DAEMON-REMOTE-API-EXPOSED"})

    def test_missing_or_unknown_fields_are_incomplete(self) -> None:
        minimal = {"host": "docker-legacy", "daemon": {"remote_api_exposed": False}}
        code, rules, payload = self.rules_for(minimal)
        self.assertEqual(rules, {"CTR-INCOMPLETE-POSTURE"})
        message = payload["findings"][0]["message"]
        for field in ("daemon.tls_remote_api", "containers", "images"):
            self.assertIn(field, message)
        self.assertEqual(code, 0)
        unknown = posture_copy()
        unknown["daemon"]["tls_remote_api"] = "unknown"
        _, rules, _ = self.rules_for(unknown)
        self.assertEqual(rules, {"CTR-INCOMPLETE-POSTURE"})

    def test_wrapper_list_jsonl_and_string_aliases(self) -> None:
        bad = posture_copy()
        bad["containers"][0]["privileged"] = "true"
        code, rules, payload = self.rules_for({"hosts": [posture_copy(), bad]})
        self.assertEqual(code, 0)
        self.assertEqual(rules, {"CTR-PRIVILEGED-CONTAINER"})
        self.assertEqual(payload["summary"]["records"], 2)
        jsonl = self.root / "runtime.jsonl"
        jsonl.write_text(json.dumps(posture_copy()) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--input", str(jsonl), "--json"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["summary"]["records"], 2)
        aliases = posture_copy()
        container = aliases["containers"][0]
        container.update(
            {
                "cap_drop": "ALL",
                "cap_add": "NET_RAW",
                "host_path_mounts": [{"source": "/etc/shadow"}],
                "devices": "/dev/kvm",
                "image_tag": "acme/api:latest",
                "memory_limit_mb": "unlimited",
            }
        )
        _, rules, _ = self.rules_for(aliases)
        self.assertEqual(
            rules,
            {
                "CTR-HOST-PATH-MOUNT",
                "CTR-DEVICE-EXPOSED",
                "CTR-LATEST-TAG",
                "CTR-NO-MEMORY-LIMIT",
            },
        )

    def test_fail_on_thresholds(self) -> None:
        bad = posture_copy()
        bad["containers"][0]["privileged"] = True
        bad_path = self.write(bad)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "high"])
        self.assertEqual(code, 1)
        code, _, _ = run_checker(CHECKER, ["--input", str(bad_path), "--fail-on", "none"])
        self.assertEqual(code, 0)
        info_path = self.write({"host": "legacy"}, "legacy.json")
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
        broken.write_text("{nope", encoding="utf-8")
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
