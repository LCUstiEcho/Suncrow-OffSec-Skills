"""Tests for scripts/validate_skills.py (stdlib unittest; needs PyYAML)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import validate_skills as vs  # noqa: E402


VALID_DESCRIPTION = (
    "Triage example findings from exported JSON. Use when the user asks to triage a findings queue. "
    "Not for writing final reports."
)

VALID_BODY = """# Example

## Workflow

1. Do the thing.

## Evidence and uncertainty

- Cite output; write UNVERIFIED when unsure.
"""


def make_skill(root: Path, name: str = "example-skill", *, description: str = VALID_DESCRIPTION,
               body: str = VALID_BODY, front_extra: str = "") -> Path:
    skill_dir = root / "skills" / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    text = (
        "---\n"
        f"name: {name}\n"
        "description: >\n"
        f"  {description}\n"
        f"{front_extra}"
        "---\n\n"
        f"{body}"
    )
    (skill_dir / "SKILL.md").write_text(text, encoding="utf-8")
    return skill_dir


class ValidateSkillsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "skills").mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_readme(self, names: list[str]) -> None:
        rows = "\n".join(f"| `{n}` | [link](skills/{n}/SKILL.md) |" for n in names)
        content = f"# Repo\n\n| Skill | Link |\n|:---|:---|\n{rows}\n"
        for filename in ("README.md", "README_EN.md"):
            (self.root / filename).write_text(content, encoding="utf-8")

    def test_minimal_native_frontmatter_passes(self) -> None:
        make_skill(self.root)
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])
        self.assertEqual(result.warnings, [])

    def test_client_optional_fields_are_allowed(self) -> None:
        make_skill(self.root, front_extra="allowed-tools: Bash(playwright-cli:*)\nmcps: rea\n")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_name_must_match_directory(self) -> None:
        make_skill(self.root, "example-skill")
        path = self.root / "skills" / "example-skill" / "SKILL.md"
        path.write_text(path.read_text(encoding="utf-8").replace("name: example-skill", "name: other-skill"), encoding="utf-8")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("must equal the directory name" in e for e in result.errors))

    def test_name_must_be_kebab_case(self) -> None:
        make_skill(self.root, "Example_Skill")
        self.write_readme(["Example_Skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("lowercase kebab-case" in e for e in result.errors))

    def test_missing_skill_md_reported(self) -> None:
        (self.root / "skills" / "empty-skill").mkdir()
        self.write_readme(["empty-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("SKILL.md is missing" in e for e in result.errors))

    def test_description_is_required(self) -> None:
        skill_dir = make_skill(self.root)
        path = skill_dir / "SKILL.md"
        path.write_text("---\nname: example-skill\n---\n\n# Example\n", encoding="utf-8")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("description is required" in e for e in result.errors))

    def test_description_length_cap(self) -> None:
        make_skill(self.root, description="x" * 1100)
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("description exceeds 1024" in e for e in result.errors))

    def test_extra_frontmatter_fields_are_not_rejected(self) -> None:
        make_skill(self.root, front_extra='version: "2.0.0"\nmetadata:\n  note: anything\n')
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_broken_relative_link(self) -> None:
        make_skill(self.root, body=VALID_BODY + "\nSee [details](references/missing.md).\n")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("broken relative link" in e for e in result.errors))

    def test_markdown_link_inside_code_block_is_ignored(self) -> None:
        body = VALID_BODY + "\n```text\n[Snapshot](.playwright-cli/page-example.yml)\n```\n"
        make_skill(self.root, body=body)
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_markdown_link_inside_inline_code_is_ignored(self) -> None:
        body = VALID_BODY + "\nExample output: `[Snapshot](missing.yml)`.\n"
        make_skill(self.root, body=body)
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_broken_reference_mention(self) -> None:
        make_skill(self.root, body=VALID_BODY + "\nLoad `references/missing.md` when needed.\n")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("referenced file does not exist" in e for e in result.errors))

    def test_reference_file_present_passes(self) -> None:
        skill_dir = make_skill(self.root, body=VALID_BODY + "\nSee [details](references/detail.md).\n")
        (skill_dir / "references").mkdir()
        (skill_dir / "references" / "detail.md").write_text("# Detail\n", encoding="utf-8")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_broken_link_inside_reference_doc_detected(self) -> None:
        skill_dir = make_skill(self.root, body=VALID_BODY + "\nSee [details](references/detail.md).\n")
        (skill_dir / "references").mkdir()
        (skill_dir / "references" / "detail.md").write_text("# Detail\n\nSee [missing](missing.md).\n", encoding="utf-8")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("broken relative link" in e and "references/detail.md" in e for e in result.errors))

    def test_unreferenced_reference_file_warns(self) -> None:
        skill_dir = make_skill(self.root)
        (skill_dir / "references").mkdir()
        (skill_dir / "references" / "orphan.md").write_text("# Orphan\n", encoding="utf-8")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])
        self.assertTrue(any("not mentioned by any skill markdown" in w for w in result.warnings))

    def test_similar_descriptions_flagged(self) -> None:
        make_skill(self.root, "first-skill")
        make_skill(self.root, "second-skill")
        self.write_readme(["first-skill", "second-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("too similar" in e for e in result.errors))

    def test_missing_readme_index_entry(self) -> None:
        make_skill(self.root)
        self.write_readme([])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("not linked in the README skill index" in e for e in result.errors))

    def test_readme_index_links_unknown_skill(self) -> None:
        make_skill(self.root)
        self.write_readme(["example-skill", "ghost-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("non-existent skill" in e for e in result.errors))

    def test_missing_english_readme_reported(self) -> None:
        make_skill(self.root)
        self.write_readme(["example-skill"])
        (self.root / "README_EN.md").unlink()
        result = vs.validate_repo(self.root)
        self.assertIn("README_EN.md: missing repository README_EN.md", result.errors)

    def test_missing_english_readme_index_entry(self) -> None:
        make_skill(self.root)
        self.write_readme(["example-skill"])
        (self.root / "README_EN.md").write_text("# Repository\n", encoding="utf-8")
        result = vs.validate_repo(self.root)
        self.assertTrue(
            any(
                e.startswith("README_EN.md:") and "not linked in the README skill index" in e
                for e in result.errors
            )
        )

    def test_english_readme_index_links_unknown_skill(self) -> None:
        make_skill(self.root)
        self.write_readme(["example-skill"])
        path = self.root / "README_EN.md"
        path.write_text(
            path.read_text(encoding="utf-8") + "\n[ghost](skills/ghost-skill/SKILL.md)\n",
            encoding="utf-8",
        )
        result = vs.validate_repo(self.root)
        self.assertTrue(
            any(
                e.startswith("README_EN.md:") and "non-existent skill" in e
                for e in result.errors
            )
        )

    def test_secret_pattern_detected(self) -> None:
        make_skill(self.root, body=VALID_BODY + "\nExample: AKIA" + "ABCDEFGHIJKLMNOP" + "\n")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(any("possible secret" in e for e in result.errors))

    def test_broken_python_script_reported(self) -> None:
        skill_dir = make_skill(self.root)
        (skill_dir / "scripts").mkdir()
        (skill_dir / "scripts" / "broken.py").write_text("def broken(:\n    pass\n", encoding="utf-8")
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(
            any("python syntax error in scripts/broken.py" in e for e in result.errors)
        )

    def test_valid_python_script_passes(self) -> None:
        make_skill(self.root)
        self.add_script(filename="helper.py", documented=True, tested=True)
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_broken_link_in_repo_docs_detected(self) -> None:
        make_skill(self.root)
        self.write_readme(["example-skill"])
        (self.root / "docs").mkdir()
        (self.root / "docs" / "guide.md").write_text("# Guide\n\nSee [missing](../missing.md).\n", encoding="utf-8")
        result = vs.validate_repo(self.root)
        self.assertTrue(any(e.startswith("docs/guide.md: broken relative link") for e in result.errors))

    def add_script(
        self, name: str = "example-skill", filename: str = "check_thing.py", *, documented: bool, tested: bool
    ) -> None:
        skill_dir = self.root / "skills" / name
        (skill_dir / "scripts").mkdir(parents=True, exist_ok=True)
        (skill_dir / "scripts" / filename).write_text('"""Helper."""\n', encoding="utf-8")
        if documented:
            skill_md = skill_dir / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + f"\nSee `scripts/{filename}` for the offline check.\n",
                encoding="utf-8",
            )
        if tested:
            tests_dir = self.root / "tests"
            tests_dir.mkdir(exist_ok=True)
            (tests_dir / "test_example.py").write_text(f'"""Covers {filename}."""\n', encoding="utf-8")

    def test_documented_and_tested_script_passes(self) -> None:
        make_skill(self.root)
        self.add_script(documented=True, tested=True)
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_script_must_be_documented_in_skill_markdown(self) -> None:
        make_skill(self.root)
        self.add_script(documented=False, tested=True)
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertIn(
            "skills/example-skill: script is not documented in any skill markdown: scripts/check_thing.py",
            result.errors,
        )

    def test_self_authored_script_needs_unit_test(self) -> None:
        make_skill(self.root)
        self.add_script(documented=True, tested=False)
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertIn(
            "skills/example-skill: self-authored script has no unit test under tests/: scripts/check_thing.py",
            result.errors,
        )

    def test_snapshot_script_is_exempt_from_unit_test(self) -> None:
        make_skill(self.root, "api-recon")
        self.add_script("api-recon", documented=True, tested=False)
        self.write_readme(["api-recon"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_emitted_rule_must_be_registered_in_rules(self) -> None:
        make_skill(self.root)
        self.add_script(documented=True, tested=True)
        script = self.root / "skills" / "example-skill" / "scripts" / "check_thing.py"
        script.write_text(
            '"""Helper."""\n\nRULES = {"EX-OK": ("low", "ok")}\n\n\n'
            'def emit():\n    return [Finding("EX-OK", "low", "x", "y"), Finding("EX-MISSING", "low", "x", "y")]\n',
            encoding="utf-8",
        )
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertTrue(
            any("rule 'EX-MISSING' is emitted but not registered in RULES" in e for e in result.errors)
        )

    def test_registered_and_dynamic_rule_ids_pass(self) -> None:
        make_skill(self.root)
        self.add_script(documented=True, tested=True)
        script = self.root / "skills" / "example-skill" / "scripts" / "check_thing.py"
        script.write_text(
            '"""Helper."""\n\nRULES = {"EX-OK": ("low", "ok"), "EX-DYNAMIC": ("info", "dynamic")}\n\n\n'
            'def emit(rule: str):\n    return [Finding("EX-OK", "low", "x", "y"), Finding(rule, "info", "x", "y")]\n',
            encoding="utf-8",
        )
        self.write_readme(["example-skill"])
        result = vs.validate_repo(self.root)
        self.assertEqual(result.errors, [])

    def test_repository_itself_is_valid(self) -> None:
        result = vs.validate_repo(REPO_ROOT)
        self.assertEqual(result.errors, [])
        self.assertEqual(result.warnings, [])
        self.assertEqual(
            result.skills,
            [
                "api-gateway-review",
                "api-recon",
                "api-security",
                "backup-resilience-review",
                "bbot-recon",
                "browser-extension-review",
                "cicd-pipeline-review",
                "client-storage-review",
                "cloud-container-review",
                "cloud-iac-review",
                "cloud-iam-review",
                "cloud-network-review",
                "cloud-serverless-review",
                "cloud-storage-review",
                "codeaudit",
                "container-registry-review",
                "container-runtime-review",
                "crypto-jwt-review",
                "crypto-secrets-review",
                "crypto-tls-review",
                "database-security-review",
                "dns-security-review",
                "edr-bypass-re",
                "electron-security-review",
                "email-auth-review",
                "ghidra",
                "git-platform-review",
                "graphql-security-review",
                "grpc-security-review",
                "hardware-firmware-review",
                "identity-ad-review",
                "identity-sso-review",
                "iot-device-review",
                "kubernetes-control-plane-review",
                "llm-app-security-review",
                "mdm-byod-review",
                "message-broker-review",
                "mobile-android-review",
                "mobile-ios-review",
                "network-access-control-review",
                "network-device-config-review",
                "network-internal-review",
                "network-service-review",
                "oauth-scope-review",
                "ot-network-review",
                "patch-diff",
                "pentest-report",
                "pki-ca-review",
                "playwright-cli",
                "privileged-access-review",
                "rea",
                "recon-asset-intake",
                "remote-desktop-review",
                "scopesentry",
                "service-mesh-review",
                "suncrow-scan-ops",
                "supply-chain-intake-review",
                "third-party-code-review",
                "uefi-secure-boot-review",
                "virtualization-platform-review",
                "voip-sip-review",
                "vpn-remote-access-review",
                "vuln-triage",
                "web-authz-review",
                "web-edge-review",
                "web-file-access-review",
                "web-injection-review",
                "web-ssrf-review",
                "web-xss-review",
                "websocket-realtime-review",
                "wireless-security-review",
            ],
        )


if __name__ == "__main__":
    unittest.main()
