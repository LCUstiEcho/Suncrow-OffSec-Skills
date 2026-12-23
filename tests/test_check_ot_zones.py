"""Tests for skills/ot-network-review/scripts/check_ot_zones.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("ot-network-review", "check_ot_zones.py")


class CheckOtZonesTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, data: object) -> Path:
        path = self.root / "ot.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_segmented_design_passes(self) -> None:
        path = self.write(
            {
                "assets": [
                    {"name": "hmi1", "zone": "L2", "protocols": ["opcua"], "internet_facing": False, "remote_access": False}
                ],
                "conduits": [
                    {"name": "historian", "from": "L2", "to": "L3", "protocol": "opcua", "ports": "4840",
                     "direction": "forward", "allow": True}
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--export", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_design_hits_rules(self) -> None:
        path = self.write(
            {
                "assets": [
                    {"name": "hmi1", "zone": "L2", "protocols": ["modbus", "telnet"],
                     "internet_facing": True, "remote_access": True}
                ],
                "conduits": [
                    {"name": "bypass", "from": "L1", "to": "L4", "protocol": "modbus", "ports": "any",
                     "direction": "both", "allow": True}
                ],
            }
        )
        code, out, _ = run_checker(CHECKER, ["--export", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {
                "OT-INTERNET-EXPOSED",
                "OT-REMOTE-ACCESS-NO-JUMP",
                "OT-PLAINTEXT-PROTOCOL",
                "OT-CONDUIT-BYPASS",
                "OT-CONDUIT-ANY-PORT",
                "OT-CONDUIT-BIDIRECTIONAL",
            },
        )

    def test_remote_access_with_jump_host_passes(self) -> None:
        path = self.write(
            {"assets": [{"name": "hmi1", "zone": "L2", "protocols": ["opcua"], "remote_access": True,
                         "remote_access_via_jump_host": True}]}
        )
        code, out, _ = run_checker(CHECKER, ["--export", str(path), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unrecognised_or_broken_returns_2(self) -> None:
        path = self.write({"hello": "world"})
        code, out, _ = run_checker(CHECKER, ["--export", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("expected an object", out)
        bad = self.root / "bad.json"
        bad.write_text("{", encoding="utf-8")
        code, _, _ = run_checker(CHECKER, ["--export", str(bad)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
