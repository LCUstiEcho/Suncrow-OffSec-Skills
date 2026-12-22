# AGENTS.md

Instructions for AI agents maintaining `Suncrow-OffSec-Skills`.

## What this repository is

OffSec skills for [Suncrow](https://github.com/LCUstiEcho/Suncrow) and for general skills-compatible agents.
Named by capability: only skills that cannot exist without Suncrow carry the `suncrow-` prefix
(currently `suncrow-scan-ops`); the rest are portable and use Suncrow, when present, as their preferred
data source.

Layout follows Suncrow's native skills and the agentskills convention: `skills/<name>/SKILL.md`
(+ optional `references/`, `scripts/`, `assets/`). The directory is flat; categories live in README.

## Before changing anything

- Read `README.md`, `docs/STRUCTURE.md` and `docs/upstream-evaluation-and-absorption-plan.md`.
- For Suncrow-specific facts, read the current Suncrow main repo (`D:\LC-CodeStudio\Suncrow`), not memory.

## Change rules

1. One skill = one job. `description` says what it does and when it applies; add a short "not for ..." only
   when it prevents likely misrouting. ≤1024 characters.
2. `name` equals the directory name, lowercase kebab-case, ≤64 characters. Use neutral names for portable
   skills; keep `suncrow-` only for Suncrow-only skills.
3. Frontmatter: only `name` and `description` (plus client-supported optional fields such as `allowed-tools`,
   `mcps`, `metadata` if ever needed). No repo-private schema fields — category goes to README,
   baseline / verification / provenance go to the body's 「维护信息」 section.
4. Long tables and checklists go to `references/`, linked from `SKILL.md`; do not create empty resource dirs.
5. Evidence discipline: conclusions cite command output / field / `file:line`; use `假设（待验证）` vs
   `已确认（证据: …）`, `UNVERIFIED`, `UNABLE TO CITE`. Never fabricate ids, CVEs, counts or output.
6. Verify Suncrow facts against the pinned commit; record commit + date + whether it was actually run
   in 「维护信息」. Never claim "已实跑验证" without running it.
7. Never copy upstream text, payloads or scripts. Upstreams are reference-only; see `docs/UPSTREAM.md` and `NOTICE`.
8. Never commit secrets, tokens, real customer assets or scan results. Use placeholders.
9. Do not write unverified install commands; prefer tools already in the environment and pin versions.
10. Register every new skill in the matching category section of `README.md`.

## Commands

```powershell
python scripts/validate_skills.py
python -m unittest discover -s tests -p "test_*.py"
```

Both must pass before committing. CI runs the same two commands.

## Scope

This repository holds skills and their validator. Suncrow code, runtimes and engines live in the Suncrow repo.

## Commit style

Conventional Commits: `feat(skills): add vuln-triage`, `fix(skills): …`, `docs: …`, `chore(ci): …`.
