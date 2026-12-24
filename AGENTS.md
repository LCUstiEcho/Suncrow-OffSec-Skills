# AGENTS.md

Instructions for AI agents maintaining `Suncrow-OffSec-Skills`.

## What this repository is

OffSec skills for [Suncrow](https://github.com/LCUstiEcho/Suncrow) and for general skills-compatible agents.
The unified `skills/` root holds two kinds of content:

- 11 verbatim snapshots of Suncrow's built-in skills (`api-recon`, `api-security`, `bbot-recon`, `codeaudit`,
  `edr-bypass-re`, `ghidra`, `patch-diff`, `playwright-cli`, `rea`, `scopesentry`, `third-party-code-review`),
  copied from the Suncrow main repo `skills/` at commit `0a2b310` (2026-12-22). Keep them byte-identical; do not
  edit them here.
- 60 self-authored skills across 20 categories (full list in README's 「Skill 目录」; e.g. `vuln-triage`,
  `web-authz-review`, `web-edge-review`, `web-file-access-review`, `web-injection-review`, `web-ssrf-review`,
  `web-xss-review`, `wireless-security-review`, `email-auth-review`, `database-security-review`, `dns-security-review`,
  `graphql-security-review`, `grpc-security-review`, `electron-security-review`, `browser-extension-review`,
  `message-broker-review`, `websocket-realtime-review`, `cloud-network-review`,
  `container-registry-review`, `container-runtime-review`, `cicd-pipeline-review`, `cloud-iam-review`,
  `cloud-serverless-review`, `ot-network-review`, `kubernetes-control-plane-review`, `oauth-scope-review`,
  `api-gateway-review`, `uefi-secure-boot-review`, `service-mesh-review`, `virtualization-platform-review`,
  `network-device-config-review`, `vpn-remote-access-review`, `pki-ca-review`, `git-platform-review`,
  `voip-sip-review`, `remote-desktop-review`, `privileged-access-review`, `backup-resilience-review`,
  `network-access-control-review`, `mdm-byod-review`). Named by capability: only skills that
  cannot exist without Suncrow carry the `suncrow-` prefix (currently `suncrow-scan-ops`); the rest are
  portable and use Suncrow, when present, as their preferred data source.

Layout follows Suncrow's native skills and the agentskills convention: `skills/<name>/SKILL.md`
(+ optional `references/`, `scripts/`, `assets/`; snapshots keep their original layout). The directory is flat
and contains only skill directories; categories live in README.
`README.md` is the default Simplified Chinese README; `README_EN.md` is its English mirror.

## Before changing anything

- Read `README.md`, `README_EN.md`, `docs/STRUCTURE.md`, `docs/COVERAGE.md` (upstream theme coverage,
  backlogs, deliberate exclusions) and `docs/upstream-evaluation-and-absorption-plan.md`.
- For Suncrow-specific facts, read the current Suncrow main repository checkout in the workspace, not memory.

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
7. Third-party upstreams (A/B/C in `docs/UPSTREAM.md`) are reference-only: never copy their text, payloads or
   scripts. The only verbatim-copied content is the Suncrow built-in snapshot: sync it as whole directories from
   the Suncrow main repo, update `docs/UPSTREAM.md` §1 (commit + date), `NOTICE` and the verbatim copies in
   `licenses/`, and never edit a snapshot file only in this repo.
8. Never commit secrets, tokens, real customer assets, scan results or machine-specific absolute paths. Use
   placeholders or repository-relative paths.
9. Do not write unverified install commands; prefer tools already in the environment and pin versions.
10. Register every new skill in the matching category section of both `README.md` and `README_EN.md` with its
    source, and apply it to Suncrow per `README.md`「与 Suncrow 的联动」.
11. Every self-authored skill must ship an executable verification path: a tested offline `scripts/` helper
    (read-only, with a unittest under `tests/`, run command documented in `SKILL.md`) or a concrete,
    reproducible recipe in `references/` that names the tool / execution skill it depends on. A skill with only
    a checklist is not accepted. Script output is heuristic candidates, never a conclusion; scripts must not
    call cloud APIs, execute templates, or require network access. `scripts/validate_skills.py` parses every
    `.py` file under `skills/`, requires every script to be named in its skill's Markdown, and requires every
    self-authored script to be referenced by a `tests/test_*.py` file (the 11 `SNAPSHOT_SKILLS` are exempt).
    Current state: 60/60 self-authored skills carry an offline read-only `scripts/` checker with a unit test
    under `tests/` (500 tests in total). A passing fixture
    test is not a real-target run — never describe it as one.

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
