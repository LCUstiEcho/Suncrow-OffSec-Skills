"""Byte-level integrity tests for the 11 verbatim Suncrow built-in skill snapshots."""

from __future__ import annotations

import hashlib
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_SKILLS = (
    "api-recon",
    "api-security",
    "bbot-recon",
    "codeaudit",
    "edr-bypass-re",
    "ghidra",
    "patch-diff",
    "playwright-cli",
    "rea",
    "scopesentry",
    "third-party-code-review",
)

EXPECTED_SHA256 = {
    "skills/api-recon/reference.md": "0ddfd19139ba2d27e77b4840a2c63573ef994a21a56e75bdd4961f43d1d86f5d",
    "skills/api-recon/scripts/build_perm_tree.py": "0a4814fc3576c617b2ea92efcb9d3741070a58c058924d5872beb3b8586863ba",
    "skills/api-recon/scripts/extract_route_map.py": "a96fce4cdf77ebdc0b099ba2259e2613c68be639c271250121761bd7c3a594ad",
    "skills/api-recon/scripts/harvest_static.py": "55436323a99640fb9645e5622e30ed4cccb82dd8ec8f1c7c9435de0802016d0e",
    "skills/api-recon/scripts/package-lock.json": "e7230e35d831a9b2fa9fa88f949f0dad2987d5298937be575ff3dd74e1a0900b",
    "skills/api-recon/scripts/package.json": "389b649021e814c1874be39372ffd88a3f2873102dd6b86649e860a7311e48fa",
    "skills/api-recon/scripts/preload.js": "ea67aa042c1af9868eaa5d185d022c93b0aca1ced69253ba2623739643a8b135",
    "skills/api-recon/scripts/runtime_harvest.js": "476357c4cbeefd1d727d65f2f312087d044069755b5fc32c3242ca2385d653ed",
    "skills/api-recon/scripts/spider_mpa.py": "0632a283e4bae735444ae5218a455237aaed0510d4feca5bd38c382ec4a36bbd",
    "skills/api-recon/SKILL.md": "a26ba0ea8467d0df5568f2e2b153446ee6844ca8968b4d10b7a633344319b00e",
    "skills/api-recon/wordlists/api.txt": "9adb410fbb846c937c24487481dba7b42409b45620ab1a653f45c96d37621b94",
    "skills/api-security/SKILL.md": "ec8f47fc8af1a5c0053e256200b0e0a5eaf0208f8895a42c9f4661a9dc7bdf1b",
    "skills/bbot-recon/SKILL.md": "d5f3b3330ef9c54d5d5becc16a07b3be827f23457fe280946dd6a055fe102d32",
    "skills/codeaudit/SKILL.md": "b50ff5994410147466fb0e893b2ad16eee44f3b0799cd6b63cad7c06bd114b17",
    "skills/edr-bypass-re/SKILL.md": "0ae1fa39b2b2acebc8f07b5b3af40701dc36d2c0b2600690cb1820990b55c42f",
    "skills/ghidra/SKILL.md": "06b17cbfa72001fee95e1f5fc91fcb79ab6a1fe94c3b6f2ac99c6008c64100fa",
    "skills/patch-diff/SKILL.md": "763da06e11488c3d6d5648c654e98fa7e4b78baf25d1af29a639085439924bca",
    "skills/playwright-cli/references/element-attributes.md": "f9ccaf85f43b7fa522a48ece60e3f18f10d43cb509ebd48a010eefbd0cd4f47a",
    "skills/playwright-cli/references/playwright-tests.md": "8da5c537cf6335c1e7590d5418b9a68c9007fd5851aa58331530e09f6ec06b78",
    "skills/playwright-cli/references/request-mocking.md": "f1f6e6360309394bd457e1a9f78a66b1abd016a29d463a1e1215f168458a6fcd",
    "skills/playwright-cli/references/running-code.md": "511fab7eab47171768d9f73048febe99fcbf6c7d9311984f9abeb2759ae47c07",
    "skills/playwright-cli/references/session-management.md": "32727436c51ca8a105eeabf8db958e4483acb23dd7f6ac4ceade16f26e940b5b",
    "skills/playwright-cli/references/storage-state.md": "463a013d7f895773235f324c3adeaa261426269e5c55b194e64fa81ccb12bd79",
    "skills/playwright-cli/references/test-generation.md": "a271f3bacd60d3153f7b82cc9bea3a57d80537a5fcc1147461822c229c62ad77",
    "skills/playwright-cli/references/tracing.md": "678d3e9ad0d03349315cb0a097905e3708530d8e03d66f33a2040a7b6b8b44a8",
    "skills/playwright-cli/references/video-recording.md": "3eeb4634a62101ea5659f084439f48e8131748524d71d0eaf95bc0b2fa758096",
    "skills/playwright-cli/SKILL.md": "9502cc8142896c1826f85892f3276486aa816defc843d251f07ffc94a99362bb",
    "skills/rea/SKILL.md": "780126fa6b83d0bea1f03c8beeab988d8c332a6d2dd9659a0ca2b6aff9ebc941",
    "skills/scopesentry/SKILL.md": "843ad82d41ae87001f03d666f353b811f8ebd0f8b18a7f964b95d2790e71c342",
    "skills/third-party-code-review/SKILL.md": "64a17995b01c5cbd98c8dbcc5965edb71fb78a750c2c4afbe82416b07f668df4",
}


class SnapshotFidelityTests(unittest.TestCase):
    def test_snapshot_file_set_matches_pinned_manifest(self) -> None:
        actual = {
            path.relative_to(REPO_ROOT).as_posix()
            for skill in SNAPSHOT_SKILLS
            for path in (REPO_ROOT / "skills" / skill).rglob("*")
            if path.is_file()
        }
        self.assertEqual(actual, set(EXPECTED_SHA256))

    def test_snapshot_files_match_pinned_sha256(self) -> None:
        mismatches = []
        for relative, expected in EXPECTED_SHA256.items():
            actual = hashlib.sha256((REPO_ROOT / relative).read_bytes()).hexdigest()
            if actual != expected:
                mismatches.append(f"{relative}: expected {expected}, got {actual}")
        self.assertEqual(mismatches, [])


if __name__ == "__main__":
    unittest.main()
