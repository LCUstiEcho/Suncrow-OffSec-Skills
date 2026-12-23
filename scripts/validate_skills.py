#!/usr/bin/env python3
"""Validate the Suncrow-OffSec-Skills repository.

Checks each ``skills/<name>/SKILL.md`` against the native-style conventions documented in the READMEs:

- YAML frontmatter with ``name`` (equal to the directory name, lowercase kebab-case, <= 64 chars) and a
  non-empty ``description`` (<= 1024 chars). Other client-supported frontmatter fields are allowed as-is.
- relative markdown links (outside code blocks and inline code spans) and ``references/...`` mentions in
  every Markdown file under a skill resolve to real files.
- files in ``references/`` are mentioned by at least one skill Markdown file (warning only).
- no obvious secret patterns in text files under a skill.
- Python files under a skill directory parse as Python source (``ast.parse``).
- every Python script under ``skills/<name>/scripts/`` is named in that skill's Markdown, and every
  self-authored script is named by at least one ``tests/test_*.py`` file (unit-test coverage).
- literal rule ids passed to ``Finding(...)`` in a self-authored script that defines a ``RULES`` mapping
  must be registered in that mapping (so ``--list-rules`` stays complete).
- descriptions of different skills are not near-duplicates (routing hygiene).
- README.md and README_EN.md link every skill and do not link a non-existent one.
- relative links in both READMEs, AGENTS.md and docs/*.md resolve.

Usage:
    python scripts/validate_skills.py [--root PATH]

Exit codes: 0 = no errors, 1 = validation errors, 2 = PyYAML is not installed.
"""

from __future__ import annotations

import argparse
import ast
import difflib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - exercised only without PyYAML
    print("PyYAML is required: python -m pip install pyyaml", file=sys.stderr)
    sys.exit(2)

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME_CHARS = 64
MAX_DESCRIPTION_CHARS = 1024

SIMILARITY_FAIL = 0.80
SIMILARITY_WARN = 0.60

SECRET_PATTERNS = [
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}")),
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("Slack token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]

MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
REF_MENTION_RE = re.compile(r"references/[A-Za-z0-9._/-]+\.(?:md|json|ya?ml|txt|py|sh|ps1)")
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".py", ".sh", ".ps1"}
README_FILES = ("README.md", "README_EN.md")

# Skills copied verbatim from the Suncrow main repository (docs/UPSTREAM.md §1). Their scripts are upstream
# files kept byte-identical, so they are exempt from the self-authored unit-test requirement.
SNAPSHOT_SKILLS = frozenset(
    {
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
    }
)


@dataclass
class Result:
    root: Path
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)

    def error(self, where: str, message: str) -> None:
        self.errors.append(f"{where}: {message}")

    def warn(self, where: str, message: str) -> None:
        self.warnings.append(f"{where}: {message}")


def _split_frontmatter(text: str) -> tuple[str, str] | None:
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return None
    lines = text.splitlines(keepends=True)
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "".join(lines[1:index]), "".join(lines[index + 1 :])
    return None


def _collapse(text: str) -> str:
    return " ".join(text.split())


def _strip_markdown_code(text: str) -> str:
    """Drop fenced code blocks and inline code spans so example output is not read as links."""
    kept: list[str] = []
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        stripped = line.lstrip()
        if fence_char:
            if stripped.startswith(fence_char * fence_len) and set(stripped.rstrip()) == {fence_char}:
                fence_char = ""
                fence_len = 0
            kept.append("")
            continue
        match = re.match(r"(`{3,}|~{3,})", stripped)
        if match:
            fence_char = match.group(1)[0]
            fence_len = len(match.group(1))
            kept.append("")
            continue
        kept.append(line)
    return re.sub(r"(`+)(.+?)(?<!`)\1(?!`)", "", "\n".join(kept), flags=re.DOTALL)


def _validate_frontmatter(result: Result, where: str, front: object, dirname: str) -> str | None:
    """Validate the two required fields; return the description when it is usable."""
    if not isinstance(front, dict):
        result.error(where, "frontmatter must be a YAML mapping")
        return None

    name = front.get("name")
    if not isinstance(name, str) or not name:
        result.error(where, "frontmatter.name is required and must be a string")
    else:
        if name != dirname:
            result.error(where, f"frontmatter.name ({name!r}) must equal the directory name ({dirname!r})")
        if len(name) > MAX_NAME_CHARS:
            result.error(where, f"name exceeds {MAX_NAME_CHARS} characters ({len(name)})")
        if not SKILL_NAME_RE.match(name):
            result.error(where, f"name must be lowercase kebab-case: {name!r}")

    description = front.get("description")
    if not isinstance(description, str) or not description.strip():
        result.error(where, "frontmatter.description is required and must be a non-empty string")
        return None
    if len(description) > MAX_DESCRIPTION_CHARS:
        result.error(where, f"description exceeds {MAX_DESCRIPTION_CHARS} characters ({len(description)})")
    return description


def _validate_links(result: Result, where: str, skill_dir: Path, md_path: Path, text: str) -> None:
    for match in MD_LINK_RE.finditer(_strip_markdown_code(text)):
        raw = match.group(1).strip()
        if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "tel:")):
            continue
        target = raw.split()[0].strip("<>")
        target = target.split("#", 1)[0]
        if not target:
            continue
        if not (md_path.parent / target).exists() and not (skill_dir / target).exists():
            result.error(where, f"broken relative link in {md_path.relative_to(skill_dir).as_posix()}: {raw}")

    for match in REF_MENTION_RE.finditer(text):
        target = match.group(0).rstrip(".,;:)`'\"")
        if not (skill_dir / target).exists():
            result.error(where, f"referenced file does not exist: {target}")


def _validate_skill_markdown(result: Result, where: str, skill_dir: Path) -> None:
    for md_path in sorted(skill_dir.rglob("*.md")):
        text = md_path.read_text(encoding="utf-8")
        _validate_links(result, where, skill_dir, md_path, text)


def _check_reference_usage(result: Result, where: str, skill_dir: Path) -> None:
    ref_dir = skill_dir / "references"
    if not ref_dir.is_dir():
        return
    docs = {p: p.read_text(encoding="utf-8") for p in skill_dir.rglob("*.md")}
    for ref in sorted(p for p in ref_dir.rglob("*") if p.is_file()):
        if not any(p != ref and ref.name in text for p, text in docs.items()):
            rel = ref.relative_to(skill_dir).as_posix()
            result.warn(where, f"reference file is not mentioned by any skill markdown: {rel}")


def _scan_secrets(result: Result, where: str, skill_dir: Path) -> None:
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                result.error(where, f"possible secret ({label}) in {path.relative_to(skill_dir)}")


def _check_python_scripts(result: Result, where: str, skill_dir: Path) -> None:
    for path in sorted(skill_dir.rglob("*.py")):
        if not path.is_file():
            continue
        rel = path.relative_to(skill_dir).as_posix()
        try:
            source = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            result.error(where, f"python script is not valid UTF-8: {rel}")
            continue
        try:
            ast.parse(source, filename=str(path))
        except SyntaxError as exc:
            result.error(where, f"python syntax error in {rel}: {exc.msg} (line {exc.lineno})")


def _check_script_coverage(result: Result, where: str, skill_dir: Path, root: Path) -> None:
    """Every script must be documented in its skill; self-authored scripts need a unit test."""
    scripts_dir = skill_dir / "scripts"
    if not scripts_dir.is_dir():
        return
    scripts = sorted(p for p in scripts_dir.rglob("*.py") if p.is_file())
    if not scripts:
        return
    docs = [p.read_text(encoding="utf-8") for p in skill_dir.rglob("*.md")]
    tests_dir = root / "tests"
    test_texts = (
        [p.read_text(encoding="utf-8") for p in sorted(tests_dir.glob("test_*.py"))]
        if tests_dir.is_dir()
        else []
    )
    for script in scripts:
        rel = script.relative_to(skill_dir).as_posix()
        if not any(script.name in text for text in docs):
            result.error(where, f"script is not documented in any skill markdown: {rel}")
        if skill_dir.name in SNAPSHOT_SKILLS:
            continue
        if not any(script.name in text for text in test_texts):
            result.error(where, f"self-authored script has no unit test under tests/: {rel}")


def _check_rule_registry(result: Result, where: str, skill_dir: Path) -> None:
    """Literal Finding(...) rule ids must be registered in the script's RULES mapping."""
    if skill_dir.name in SNAPSHOT_SKILLS:
        return
    for path in sorted(skill_dir.rglob("*.py")):
        if not path.is_file():
            continue
        rel = path.relative_to(skill_dir).as_posix()
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (UnicodeDecodeError, SyntaxError):
            continue
        declared: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, ast.AnnAssign):
                targets = [node.target]
            else:
                continue
            if not any(isinstance(target, ast.Name) and target.id == "RULES" for target in targets):
                continue
            if isinstance(node.value, ast.Dict):
                for key in node.value.keys:
                    if isinstance(key, ast.Constant) and isinstance(key.value, str):
                        declared.add(key.value)
        if not declared:
            continue
        emitted: dict[str, int] = {}
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "Finding"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
            ):
                emitted.setdefault(node.args[0].value, node.lineno)
        for rule in sorted(set(emitted) - declared):
            result.error(where, f"rule {rule!r} is emitted but not registered in RULES: {rel}:{emitted[rule]}")


def _readme_index_check(result: Result, root: Path, skill_names: list[str]) -> None:
    for filename in README_FILES:
        readme = root / filename
        if not readme.is_file():
            result.error(filename, f"missing repository {filename}")
            continue
        text = readme.read_text(encoding="utf-8")
        for name in skill_names:
            if f"skills/{name}/SKILL.md" not in text:
                result.error(filename, f"skill {name!r} is not linked in the README skill index")
        for match in re.finditer(r"skills/([a-z0-9]+(?:-[a-z0-9]+)*)/SKILL\.md", text):
            if match.group(1) not in skill_names:
                result.error(filename, f"index links to a non-existent skill: {match.group(1)!r}")


def _validate_doc_links(result: Result, root: Path) -> None:
    candidates = [root / filename for filename in README_FILES] + [root / "AGENTS.md"]
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        candidates.extend(sorted(docs_dir.glob("*.md")))
    for doc in candidates:
        if not doc.is_file():
            continue
        rel_doc = doc.relative_to(root).as_posix()
        for match in MD_LINK_RE.finditer(_strip_markdown_code(doc.read_text(encoding="utf-8"))):
            raw = match.group(1).strip()
            if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "tel:")):
                continue
            target = raw.split()[0].strip("<>").split("#", 1)[0]
            if target and not (doc.parent / target).exists():
                result.error(rel_doc, f"broken relative link: {raw}")


def validate_repo(root: Path) -> Result:
    root = Path(root).resolve()
    result = Result(root=root)
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        result.error("skills/", "skills directory is missing")
        return result

    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith("."))
    if not skill_dirs:
        result.warn("skills/", "no skills found")

    descriptions: list[tuple[str, str]] = []
    for skill_dir in skill_dirs:
        name = skill_dir.name
        result.skills.append(name)
        where = f"skills/{name}"
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            result.error(where, "SKILL.md is missing")
            continue
        if not SKILL_NAME_RE.match(name) or len(name) > MAX_NAME_CHARS:
            result.error(where, f"directory name must be lowercase kebab-case and <= {MAX_NAME_CHARS} chars")

        text = skill_md.read_text(encoding="utf-8")
        split = _split_frontmatter(text)
        if split is None:
            result.error(where, "SKILL.md must start with a --- delimited YAML frontmatter block")
            continue
        front_text, body = split
        try:
            front = yaml.safe_load(front_text)
        except yaml.YAMLError as exc:
            result.error(where, f"frontmatter is not valid YAML: {str(exc).splitlines()[0]}")
            continue

        description = _validate_frontmatter(result, where, front, name)
        if description:
            descriptions.append((name, _collapse(description)))

        _validate_skill_markdown(result, where, skill_dir)
        _check_reference_usage(result, where, skill_dir)
        _scan_secrets(result, where, skill_dir)
        _check_python_scripts(result, where, skill_dir)
        _check_script_coverage(result, where, skill_dir, root)
        _check_rule_registry(result, where, skill_dir)

    for i in range(len(descriptions)):
        for j in range(i + 1, len(descriptions)):
            name_a, text_a = descriptions[i]
            name_b, text_b = descriptions[j]
            ratio = difflib.SequenceMatcher(None, text_a.lower(), text_b.lower()).ratio()
            if ratio >= SIMILARITY_FAIL:
                result.error(
                    "skills/",
                    f"descriptions of {name_a!r} and {name_b!r} are too similar ({ratio:.2f} >= {SIMILARITY_FAIL}); "
                    "clarify the routing boundary",
                )
            elif ratio >= SIMILARITY_WARN:
                result.warn(
                    "skills/",
                    f"descriptions of {name_a!r} and {name_b!r} are similar ({ratio:.2f}); consider sharper triggers",
                )

    _readme_index_check(result, root, result.skills)
    _validate_doc_links(result, root)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Suncrow-OffSec-Skills")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent), help="repository root")
    args = parser.parse_args(argv)
    result = validate_repo(Path(args.root))

    print(f"Validating {result.root}")
    for name in result.skills:
        print(f"  - {name}")
    for warning in result.warnings:
        print(f"WARN  {warning}")
    for error in result.errors:
        print(f"ERROR {error}")
    print(f"\nResult: {len(result.skills)} skill(s), {len(result.errors)} error(s), {len(result.warnings)} warning(s)")
    return 1 if result.errors else 0


if __name__ == "__main__":
    sys.exit(main())
