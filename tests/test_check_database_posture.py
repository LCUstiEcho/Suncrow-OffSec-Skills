"""Tests for skills/database-security-review/scripts/check_database_posture.py."""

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

CHECKER = load_checker("database-security-review", "check_database_posture.py")

SAFE = {
    "engine": "postgresql",
    "settings": {"password_encryption": "scram-sha-256"},
    "network": {"listen_addresses": ["10.0.0.5"]},
    "exposure": {"public": False},
    "tls": {"enabled": True},
    "auth": ["scram-sha-256"],
    "accounts": [
        {
            "name": "app_rw",
            "login": True,
            "superuser": False,
            "shared": False,
            "privileges": ["app_readwrite"],
        }
    ],
    "roles": [
        {
            "name": "app_readwrite",
            "createdb": False,
            "createrole": False,
            "bypassrls": False,
            "replication": False,
            "admin_option": False,
        }
    ],
    "databases": [
        {
            "name": "app",
            "multi_tenant": False,
            "rls_enabled": True,
            "public_schema_create": False,
        }
    ],
    "backup": {"enabled": True, "encrypted": True, "restore_tested": True},
    "audit": {"enabled": True},
    "extensions": ["pg_stat_statements"],
    "replication": {"enabled": True, "tls": True, "uses_superuser": False},
}


def safe_copy() -> dict:
    return copy.deepcopy(SAFE)


class CheckDatabasePostureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object, name: str = "db.json") -> Path:
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def rules_for(self, data: object) -> tuple[int, set[str], dict]:
        path = self.write(data)
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        payload = json.loads(out)
        return code, {item["rule"] for item in payload["findings"]}, payload

    def test_hardened_posture_passes(self) -> None:
        code, rules, payload = self.rules_for(SAFE)
        self.assertEqual(code, 0)
        self.assertEqual(rules, set())
        self.assertEqual(payload["summary"]["records"], 1)

    def test_public_exposure_listen_all_and_tls_disabled(self) -> None:
        record = safe_copy()
        record["exposure"] = {"public": True}
        record["network"] = {"listen_addresses": ["0.0.0.0"]}
        record["tls"] = {"enabled": False}
        _, rules, _ = self.rules_for(record)
        self.assertEqual(rules, {"DB-PUBLIC-EXPOSURE", "DB-LISTEN-ALL", "DB-TLS-DISABLED"})

    def test_trust_auth_and_legacy_password_hashing(self) -> None:
        record = safe_copy()
        record["auth"] = ["host all all 10.0.0.0/8 trust"]
        record["settings"]["password_encryption"] = "md5"
        _, rules, _ = self.rules_for(record)
        self.assertEqual(rules, {"DB-TRUST-AUTH", "DB-LEGACY-AUTH"})

    def test_superuser_shared_account_and_elevated_role(self) -> None:
        record = safe_copy()
        record["accounts"][0]["superuser"] = True
        record["accounts"][0]["shared"] = True
        record["roles"][0]["bypassrls"] = True
        _, rules, _ = self.rules_for(record)
        self.assertEqual(rules, {"DB-SUPERUSER-APP", "DB-SHARED-ACCOUNT", "DB-OVERPRIVILEGED-ROLE"})

    def test_multi_tenant_rls_and_public_schema_create(self) -> None:
        record = safe_copy()
        record["databases"][0]["multi_tenant"] = True
        record["databases"][0]["rls_enabled"] = False
        record["databases"][0]["public_schema_create"] = True
        _, rules, _ = self.rules_for(record)
        self.assertEqual(rules, {"DB-RLS-MISSING", "DB-PUBLIC-SCHEMA-CREATE"})

    def test_backup_disabled_unencrypted_and_untested(self) -> None:
        unencrypted = safe_copy()
        unencrypted["backup"] = {"enabled": True, "encrypted": False, "restore_tested": False}
        disabled = safe_copy()
        disabled["backup"] = {"enabled": False}
        _, rules, payload = self.rules_for([unencrypted, disabled])
        self.assertEqual(payload["summary"]["records"], 2)
        self.assertEqual(rules, {"DB-BACKUP-UNENCRYPTED", "DB-BACKUP-RESTORE-UNTESTED", "DB-BACKUP-DISABLED"})

    def test_audit_extension_and_replication_gaps(self) -> None:
        record = safe_copy()
        record["audit"] = {"enabled": False}
        record["extensions"] = ["pg_stat_statements", "public.plpython3u", "postgres_fdw"]
        record["replication"] = {"enabled": True, "tls": False, "uses_superuser": True}
        _, rules, _ = self.rules_for(record)
        self.assertEqual(
            rules,
            {
                "DB-AUDIT-DISABLED",
                "DB-EXTENSION-PRIVILEGED",
                "DB-REPLICATION-TLS-OFF",
                "DB-REPLICATION-SUPERUSER",
            },
        )

    def test_incomplete_posture_is_explicit(self) -> None:
        _, rules, payload = self.rules_for({"engine": "postgresql", "settings": {}})
        self.assertEqual(rules, {"DB-INCOMPLETE-POSTURE"})
        message = payload["findings"][0]["message"]
        for field in ("tls", "accounts", "backup", "audit"):
            self.assertIn(field, message)

    def test_unrecognised_or_broken_returns_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--input", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("no recognised", out)
        broken = self.root / "broken.json"
        broken.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--input", str(broken)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
