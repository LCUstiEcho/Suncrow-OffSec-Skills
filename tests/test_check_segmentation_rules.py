"""Tests for skills/network-internal-review/scripts/check_segmentation_rules.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("network-internal-review", "check_segmentation_rules.py")

ZONES = {"untrust": ["0.0.0.0/0"], "dmz": ["10.1.0.0/24"], "internal": ["10.0.0.0/16"]}


class CheckSegmentationRulesTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "rules.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_tight_ruleset_passes(self) -> None:
        path = self.write(
            {
                "zones": ZONES,
                "rules": [
                    {"name": "web", "src": "untrust", "dst": "dmz", "ports": "443", "protocol": "tcp",
                     "action": "allow", "log": True},
                    {"name": "app", "src": "dmz", "dst": "internal", "ports": "8443", "protocol": "tcp",
                     "action": "allow", "log": True},
                    {"name": "deny", "src": "untrust", "dst": "internal", "ports": "any", "protocol": "any",
                     "action": "deny", "log": True},
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--rules", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_open_ruleset_hits_rules(self) -> None:
        path = self.write(
            {
                "zones": ZONES,
                "rules": [
                    {"name": "open", "src": "untrust", "dst": "internal", "ports": "any", "protocol": "any",
                     "action": "allow"},
                    {"name": "ssh", "src": "untrust", "dst": "10.0.0.0/16", "ports": "22", "protocol": "tcp",
                     "action": "allow", "log": True},
                    {"name": "dmz-wide", "src": "dmz", "dst": "internal", "ports": "any", "protocol": "tcp",
                     "action": "allow", "log": True},
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--rules", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules, {"NETSEG-ANY-ANY", "NETSEG-MGMT-PORT-EXPOSED", "NETSEG-DMZ-TO-INTERNAL", "NETSEG-NO-LOGGING"}
        )

    def test_cidr_source_is_mapped_to_zone(self) -> None:
        path = self.write(
            {
                "zones": ZONES,
                "rules": [
                    {"name": "cidr", "src": "10.1.0.9", "dst": "internal", "ports": "any", "protocol": "tcp",
                     "action": "allow", "log": True},
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--rules", str(path), "--json"])
        self.assertEqual(code, 0)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(rules, {"NETSEG-MGMT-PORT-EXPOSED", "NETSEG-DMZ-TO-INTERNAL"})

    def test_unrecognised_or_broken_returns_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--rules", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("expected an object", out)
        bad = self.root / "bad.json"
        bad.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--rules", str(bad)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
