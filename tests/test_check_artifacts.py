"""Tests for skills/supply-chain-intake-review/scripts/check_artifacts.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checker_test_support import load_checker, run_checker  # noqa: E402

CHECKER = load_checker("supply-chain-intake-review", "check_artifacts.py")

SAFE_DOCKERFILE = """\
FROM node:20.11.1 AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci --ignore-scripts
USER node
"""

UNSAFE_DOCKERFILE = """\
FROM node
WORKDIR /app
ADD https://example.test/app.tar.gz /app/
RUN curl https://example.test/install.sh | sh
"""


class CheckArtifactsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_pinned_artifacts_pass(self) -> None:
        dockerfile = self.write("Dockerfile", SAFE_DOCKERFILE)
        package = self.write("package.json", json.dumps({"dependencies": {"express": "4.18.2"}, "scripts": {"build": "tsc"}}))
        requirements = self.write("requirements.txt", "flask==3.0.3\nrequests==2.32.0\n")
        code, out, _ = run_checker(
            CHECKER,
            ["--path", str(dockerfile), "--path", str(package), "--path", str(requirements), "--json"],
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["findings"], 0)

    def test_unsafe_dockerfile(self) -> None:
        path = self.write("Dockerfile", UNSAFE_DOCKERFILE)
        code, out, _ = run_checker(CHECKER, ["--path", str(path), "--json", "--fail-on", "high"])
        self.assertEqual(code, 1)
        rules = {item["rule"] for item in json.loads(out)["findings"]}
        self.assertEqual(
            rules,
            {"SC-DOCKER-LATEST", "SC-DOCKER-NO-USER", "SC-DOCKER-ADD-URL", "SC-DOCKER-CURL-PIPE-SH"},
        )

    def test_npm_and_pip_unpinned(self) -> None:
        package = self.write(
            "package.json",
            json.dumps(
                {
                    "dependencies": {"left-pad": "^1.3.0", "pinned": "2.0.0", "any": "*"},
                    "scripts": {"postinstall": "node install.js"},
                }
            ),
        )
        requirements = self.write("requirements.txt", "flask>=3.0\nrequests\n# comment\n-r other.txt\npinned==1.0\n")
        code, out, _ = run_checker(CHECKER, ["--path", str(package), "--path", str(requirements), "--json"])
        self.assertEqual(code, 0)
        findings = json.loads(out)["findings"]
        rules = [item["rule"] for item in findings]
        self.assertEqual(rules.count("SC-NPM-UNPINNED"), 2)
        self.assertEqual(rules.count("SC-NPM-INSTALL-SCRIPT"), 1)
        self.assertEqual(rules.count("SC-PIP-UNPINNED"), 2)

    def test_directory_scan_and_unrecognised_file(self) -> None:
        (self.root / "proj").mkdir()
        (self.root / "proj" / "Dockerfile").write_text(SAFE_DOCKERFILE, encoding="utf-8")
        code, out, _ = run_checker(CHECKER, ["--path", str(self.root / "proj"), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["summary"]["recognised"], 1)
        other = self.write("notes.txt", "hello")
        code, _, _ = run_checker(CHECKER, ["--path", str(other)])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
