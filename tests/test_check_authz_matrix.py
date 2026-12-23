"""Tests for skills/web-authz-review/scripts/check_authz_matrix.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("web-authz-review", "check_authz_matrix.py")


class CheckAuthzMatrixTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "inventory.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_clean_inventory_passes(self) -> None:
        path = self.write(
            {
                "admin_paths": ["/api/admin"],
                "endpoints": [
                    {"method": "GET", "path": "/api/orders/{id}", "auth": "required", "roles": ["user"],
                     "object_owner_check": True, "tenant_scoped": True, "tenant_check": True},
                    {"method": "POST", "path": "/api/admin/users", "auth": "required", "roles": ["admin"], "mfa": True},
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--inventory", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_gap_rules(self) -> None:
        path = self.write(
            {
                "admin_paths": ["/api/admin"],
                "endpoints": [
                    {"method": "POST", "path": "/api/orders", "auth": "public"},
                    {"method": "GET", "path": "/api/orders/{id}", "auth": "required", "roles": ["*"]},
                    {"method": "GET", "path": "/api/items", "auth": "required", "roles": ["user"], "mutates": True},
                    {"method": "DELETE", "path": "/api/admin/users/1", "auth": "required", "roles": ["admin"]},
                    {"method": "GET", "path": "/api/tenant", "auth": "required", "roles": ["user"], "tenant_scoped": True},
                    {"method": "GET", "path": "/api/unknown"},
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--inventory", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertTrue(
            {
                "AUTHZ-PUBLIC-MUTATING",
                "AUTHZ-ROLE-WILDCARD",
                "AUTHZ-OBJECT-NO-OWNER",
                "AUTHZ-STATE-CHANGE-GET",
                "AUTHZ-ADMIN-NO-STRONG-AUTH",
                "AUTHZ-TENANT-NO-CHECK",
                "AUTHZ-AUTH-UNSPECIFIED",
            }.issubset(rules)
        )

    def test_bare_list_input(self) -> None:
        path = self.write([{"method": "GET", "path": "/health", "auth": "public"}])
        code, out, _ = run_checker(CHECKER, ["--inventory", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = [item["rule"] for item in json.loads(out)["findings"]]
        self.assertEqual(rules, ["AUTHZ-PUBLIC-READ"])

    def test_invalid_json_returns_2(self) -> None:
        path = self.root / "bad.json"
        path.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--inventory", str(path)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
