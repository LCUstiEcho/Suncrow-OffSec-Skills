# Upstream registry

Reference-only upstreams for `Suncrow-OffSec-Skills`. None of them is vendored, forked into this repo, or
mounted as a submodule. Review quarterly; record any change here before adapting anything.

| ID | Upstream | License (as observed) | Snapshot branch / commit | Snapshot date | Status 2026-12-22 | How we use it |
|:---|:---|:---|:---|:---|:---|:---|
| A | [Hi-FullHouse/CyberSecurity-Skills](https://github.com/Hi-FullHouse/CyberSecurity-Skills) | MIT (copyright notice: AtomGit) | `master` / `67d35c0cc8acf2687e6746c2b9c338ac804b8fdb` | 2026-05-15 | Dormant since 2026-05-16; non-agent markdown checklist; 2 files quarantined by Windows Defender when cloned | Taxonomy / topic ideas only |
| B | [mukul975/Anthropic-Cybersecurity-Skills](https://github.com/mukul975/Anthropic-Cybersecurity-Skills) | Apache-2.0 | `main` / `87435c9b130524649ac81fbc06a886d074600ba5` | 2026-12-10 | Active; 818 skills; validators pass; 95 open issues/PRs incl. real script defects and a PyPI name-squatting report | Authoring spec, validation ideas, topic ideas only |
| C | [Pa55w0rd/secknowledge-skill](https://github.com/Pa55w0rd/secknowledge-skill) | No LICENSE file (README/badge say MIT); upstream sources include repos with `NOASSERTION` / no license | `main` / `078de3baa6b325f5acc5338c62169532e8f922b4` | 2026-06-17 | 5 commits, no releases, no issues; 1 router SKILL.md + 48 lazy references | Methodology ideas only; **no text copied until the author clarifies the license** |

## Rules

- Upstream is a reference source, never a content supplier: rewrite in our own words against Suncrow's
  real commands, fields and data structures.
- Never copy upstream `scripts/`; never run upstream install commands.
- If any text is ever derived from a permissively licensed upstream, the file header must say
  `Derived from <repo> (<license>, commit <sha>)`, and this file plus `NOTICE` must be updated.
- Repo C: do not copy its content. Only methodology ideas (cite-or-abstain evidence rules, lazy-loaded
  references, authorization boundary) were used; they are restated in our own words.
- Suncrow main repo already ships 11 hunting skills (`api-recon`, `api-security`, `bbot-recon`, `codeaudit`,
  `edr-bypass-re`, `ghidra`, `patch-diff`, `playwright-cli`, `rea`, `scopesentry`, `third-party-code-review`).
  Check them before adding a hunting-oriented skill here.
- Placement of anything absorbed: rewrite it as an original skill and put it directly under `skills/<name>/`
  (flat, capability-based neutral name, registered in the matching README category). No `vendor/`, `third_party/`
  or `upstream/` directories and no submodules. Provenance goes to the skill body's 「维护信息」 section and to
  this file: `Derived from <repo> (<license>, commit <sha>)` when text is reused, `Inspired by <repo>
  (reference only, no text copied)` when only ideas are used.

## Absorbed so far (all original wording; no upstream text copied)

| Upstream | What was absorbed | Where it landed |
|:---|:---|:---|
| A | Topic ideas only: report structure, severity rubric, recon checklist directions | `skills/pentest-report/references/report-structure.md`, `skills/vuln-triage/references/triage-rubric.md` (self-written); `recon` category still backlog |
| B | SKILL.md authoring conventions and validation ideas (name == dir, description length, broken-link check, description collision check) | `templates/SKILL.md`, `scripts/validate_skills.py`, `tests/`, README 「Skill 约定」; no executable skill taken |
| C | Methodology only: cite-or-abstain evidence, assumption vs confirmed, authorization boundary, lazy-loaded `references/` | 「Evidence and uncertainty」 sections of all four skills; `skills/llm-app-security-review/references/test-matrix.md`, `severity-report.md` |

## Review log

| Date | Reviewer | Result |
|:---|:---|:---|
| 2026-12-22 | Codex | Initial evaluation of A, B, C; decisions recorded in `docs/upstream-evaluation-and-absorption-plan.md`. |
| 2026-12-22 | Codex | Landed dual-track layout: flat `skills/`, native-style frontmatter (`name` + `description` only), neutral names `vuln-triage` / `pentest-report` / `llm-app-security-review`, Suncrow-only `suncrow-scan-ops`; Apache-2.0. |
