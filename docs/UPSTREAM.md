# Upstream registry

Provenance registry for `Suncrow-OffSec-Skills`: one verbatim snapshot of the Suncrow built-in skills,
and the third-party upstreams that are reference-only. Review the third-party sources quarterly; record
any change here before adapting anything.

## 1. Suncrow built-in skills snapshot (verbatim)

| Source | Snapshot branch / commit | Snapshot date | Skills | Placement | License (as observed) |
|:---|:---|:---|:---|:---|:---|
| [LCUstiEcho/Suncrow](https://github.com/LCUstiEcho/Suncrow) `skills/` | `main` / `0a2b310547d74032af0a6760f0947dc5bd5a426d`；`skills/` 最近变更 `a7a468146fbfd9e600a0378a695c5f544744fc3d`（2026-12-05） | 2026-12-22 | `api-recon`, `api-security`, `bbot-recon`, `codeaudit`, `edr-bypass-re`, `ghidra`, `patch-diff`, `playwright-cli`, `rea`, `scopesentry`, `third-party-code-review` | `skills/<name>/`（11 个目录、30 个文件，原样复制，未改正文 / 脚本 / 参考资料） | Suncrow 主仓整体 AGPL-3.0；快照保留原许可与原署名，不改为 Apache-2.0。第三方署名（MIT / Apache-2.0）见 `NOTICE` |

- **Fidelity**: copied on 2026-12-22 and checked by SHA-256 for every file (30/30 identical to Suncrow `skills/` at the snapshot commit); the staged Git blob hashes also match 30/30. `.gitattributes` disables line-ending conversion for the four files that Suncrow stores with CRLF (`api-recon/reference.md`, `api-recon/scripts/build_perm_tree.py`, `extract_route_map.py`, `preload.js`), so Windows `core.autocrlf` cannot rewrite the snapshot.
- **Why copy**: this repository is the unified skill library that will be applied to Suncrow; the snapshot makes the built-ins discoverable and reviewable in one place, and the linkage is documented in `README.md`「与 Suncrow 的联动」.
- **How Suncrow loads them** (verified against Suncrow code at the snapshot commit): `server/pathconfine.go` `loadSkillsConfined` reads one level below the skill root (subdirectories containing `SKILL.md`, plus top-level `.md` files); `config/config.go` `SkillDir()` resolves `SUNCROW_SKILL_DIR` > config `skill_dir` > `<binary dir>/skills`; `docker-compose.yml` mounts `./skills:/app/skills` and `Dockerfile` bakes `skills/` into `/app/skills/`.
- **Update rule**: when a Suncrow built-in changes, sync the whole directory (including `scripts/`, `references/`, `wordlists/`), update the commit + date here, update `NOTICE` if attribution or licensing changes, and rerun validator + tests. Until a sync happens, changes in Suncrow are not reflected here.
- **License handling**: these directories are a snapshot of the Suncrow project's own skill directory, copied at the project owner's direction. Suncrow as a whole is distributed under AGPL-3.0; the copied files keep the notices and license they had there. Files that adapt third-party work keep the attribution stated in the file (`api-security`, `edr-bypass-re`, `patch-diff`: `zhaoxuya520/reverse-skill`, MIT; `codeaudit`: VulnHunter Apache-2.0 and bug-bounty-hunting-prompts MIT).
- **Accompanying license copies**: `licenses/AGPL-3.0.txt` is a verbatim copy of Suncrow's `LICENSE` and `licenses/Suncrow-NOTICE.txt` is a verbatim copy of Suncrow's `NOTICE`, both at commit `0a2b310`. Refresh them when the snapshot baseline moves.

## 2. Reference-only third-party upstreams

None of them is vendored, forked into this repo, or mounted as a submodule. They are consulted for
taxonomy, authoring conventions and methodology only; no third-party text, payload or script from them
is copied here.

| ID | Upstream | License (as observed) | Snapshot branch / commit | Snapshot date | Status 2026-12-22 | How we use it |
|:---|:---|:---|:---|:---|:---|:---|
| A | [Hi-FullHouse/CyberSecurity-Skills](https://github.com/Hi-FullHouse/CyberSecurity-Skills) | MIT (copyright notice: AtomGit) | `master` / `67d35c0cc8acf2687e6746c2b9c338ac804b8fdb` | 2026-05-15 | Dormant since 2026-05-16; non-agent markdown checklist; 2 files quarantined by Windows Defender when cloned | Taxonomy / topic ideas only |
| B | [mukul975/Anthropic-Cybersecurity-Skills](https://github.com/mukul975/Anthropic-Cybersecurity-Skills) | Apache-2.0 | `main` / `87435c9b130524649ac81fbc06a886d074600ba5` | 2026-12-10 | Active; 818 skills; validators pass; 95 open issues/PRs incl. real script defects and a PyPI name-squatting report | Authoring spec, validation ideas, topic ideas only |
| C | [Pa55w0rd/secknowledge-skill](https://github.com/Pa55w0rd/secknowledge-skill) | No LICENSE file (README/badge say MIT); upstream sources include repos with `NOASSERTION` / no license | `main` / `078de3baa6b325f5acc5338c62169532e8f922b4` | 2026-06-17 | 5 commits, no releases, no issues; 1 router SKILL.md + 48 lazy references | Methodology ideas only; **no text copied until the author clarifies the license** |

## 3. Rules

- Third-party upstreams are reference sources, never content suppliers: rewrite in our own words against
  Suncrow's real commands, fields and data structures.
- Never copy upstream `scripts/`; never run upstream install commands.
- If any text is ever derived from a permissively licensed upstream, the file header must say
  `Derived from <repo> (<license>, commit <sha>)`, and this file plus `NOTICE` must be updated.
- Repo C: do not copy its content. Only methodology ideas (cite-or-abstain evidence rules, lazy-loaded
  references, authorization boundary) were used; they are restated in our own words.
- The 11 Suncrow built-in skills are already present verbatim in this repository's `skills/` (section 1).
  Before adding a hunting-oriented skill, deduplicate against all 43 directories under `skills/`, not only
  the self-authored ones. Do not copy the same built-in a second time under a new name.
- Placement of anything absorbed from A/B/C: rewrite it as an original skill and put it directly under
  `skills/<name>/` (flat, capability-based neutral name, registered in the matching README category).
  No `vendor/`, `third_party/` or `upstream/` directories and no submodules. Provenance goes to the skill
  body's 「维护信息」 section and to this file: `Derived from <repo> (<license>, commit <sha>)` when text
  is reused, `Inspired by <repo> (reference only, no text copied)` when only ideas are used.
- The Suncrow built-in snapshot is the only content copied verbatim; it is not "absorption from a
  third-party upstream" and is kept in its original form. Changes flow both ways per the sync rules in
  `README.md`「与 Suncrow 的联动」.

## 4. Absorbed from third-party upstreams (original wording; no third-party text copied)

| Upstream | What was absorbed | Where it landed |
|:---|:---|:---|
| A | Topic ideas only: report structure, severity rubric, recon checklist directions | `skills/pentest-report/references/report-structure.md`, `skills/vuln-triage/references/triage-rubric.md` (self-written) |
| B | SKILL.md authoring conventions and validation ideas (name == dir, description length, broken-link check, description collision check) | `templates/SKILL.md`, `scripts/validate_skills.py`, `tests/`, README 「Skill 约定」; no executable skill taken |
| C | Methodology only: cite-or-abstain evidence, assumption vs confirmed, authorization boundary, lazy-loaded `references/` | 「Evidence and uncertainty」 sections of the self-authored skills; `skills/llm-app-security-review/references/test-matrix.md`, `severity-report.md` |
| A / B / C (topic directions only) | 2026-12-22 coverage review: server-side injection classes, XSS rendering contexts and CSP, CI/CD pipeline review, agentic / MCP threat surface | `skills/web-injection-review/`, `skills/web-xss-review/`, `skills/cicd-pipeline-review/`, `skills/llm-app-security-review/references/agentic-mcp-checklist.md`, `docs/COVERAGE.md` (all self-written; no third-party text copied) |
| B (topic directions only) | Follow-up 2026-12-22 review: HTTP request smuggling / desynchronization, HPP, cache poisoning and deception, and SSRF across URL fetchers, redirects, DNS and egress controls | `skills/web-edge-review/`, `skills/web-ssrf-review/` (all self-written; no third-party text, script or payload copied) |
| B / C (topic directions only) | Further 2026-12-22 review: path traversal, local / remote file inclusion, archive extraction and filesystem sinks; SPF / DKIM / DMARC posture and alignment | `skills/web-file-access-review/`, `skills/email-auth-review/` (all self-written; no third-party text, script or payload copied; C is reference-only until licensed) |
| B (topic directions only) + self-written executable layer | 2026-12-23 executable-layer batch 1: serverless / FaaS review (event-source trust, execution role, triggers, concurrency, egress) and race / state-machine review recipes | `skills/cloud-serverless-review/` (SKILL + 2 references + self-written `scripts/check_serverless_config.py` with 15 unit tests) and `skills/web-authz-review/references/race-and-state-review.md` (self-written; no third-party text, script or payload copied) |

## 5. Review log

| Date | Reviewer | Result |
|:---|:---|:---|
| 2026-12-22 | Codex | Initial evaluation of A, B, C; decisions recorded in `docs/upstream-evaluation-and-absorption-plan.md`. |
| 2026-12-22 | Codex | Landed dual-track layout: flat `skills/`, native-style frontmatter (`name` + `description` only), neutral names `vuln-triage` / `pentest-report` / `llm-app-security-review`, Suncrow-only `suncrow-scan-ops`; Apache-2.0 for original content. |
| 2026-12-22 | Codex | Synced Suncrow built-in skills snapshot `0a2b310` (11 skills / 30 files, SHA-256 and Git blob hashes identical) into `skills/<name>/`; added `.gitattributes` for four CRLF snapshot files; removed `skills/README.md` so `skills/` can be used directly as `SUNCROW_SKILL_DIR`; documented Suncrow linkage in `README.md`; added snapshot license/provenance to `NOTICE`; validator now ignores markdown links inside code blocks / inline code (`playwright-cli` example output). |
| 2026-12-22 | Codex | Landed first P1 self-authored batch (original wording, no third-party text copied): `web-authz-review` (web authorization review methodology: access control, sessions, browser-side logic, uploads, business logic) and `supply-chain-intake-review` (pre-intake due diligence for packages, images, models, datasets, CI actions). Repo now 17 skills (11 snapshot + 6 self-authored); README hero (banner, badges, quick links) and `assets/banner.svg` added. |
| 2026-12-22 | Codex | Landed all 18 remaining planned self-authored skills (original wording, no third-party text copied; topic directions only): `recon-asset-intake`; `cloud-iam-review` / `cloud-storage-review` / `cloud-container-review` / `cloud-iac-review`; `network-service-review` / `network-internal-review`; `identity-ad-review` / `identity-sso-review`; `mobile-android-review` / `mobile-ios-review` / `client-storage-review`; `crypto-jwt-review` / `crypto-tls-review` / `crypto-secrets-review`; `hardware-firmware-review` / `iot-device-review` / `ot-network-review`. Each has `SKILL.md` + one `references/*-checklist.md` (recon-asset-intake has two references, incl. Suncrow read-only asset MCP/REST notes checked statically against Suncrow `ad52a438`). Repo now 35 skills (11 snapshot + 24 self-authored), 16 categories; validator 0 error / 0 warning, 21 tests OK. |
| 2026-12-22 | Codex | Coverage review against the full upstream theme lists (A 39 domains / 195 docs, B 818 skills, C 1 router + 48 references): added `docs/COVERAGE.md` (per-theme verdicts, backlog, deliberate exclusions) and filled the high-value gaps with original wording only: `web-injection-review` (2 references), `web-xss-review` (1 reference), `cicd-pipeline-review` (1 reference, new `devsecops` category), plus `llm-app-security-review/references/agentic-mcp-checklist.md`. Repo now 38 skills (11 snapshot + 27 self-authored), 17 categories; validator 0 error / 0 warning, 21 tests OK. No upstream text, script or payload copied; C remains reference-only until its license is clarified. |
| 2026-12-22 | Codex | Applied the 27 self-authored skills to the Suncrow main repo `skills/` (Suncrow commit `c7709e55`, pushed to `origin/main`); its 11 built-in skills were left untouched. Verified on Kali with the real `norma/skill.LoadDir`: 38/38 parsed, name == dir, non-empty description; Suncrow `go test ./server -run TestShippedSkillsParseCleanly` PASS. Recorded two integration facts in README / STRUCTURE: Suncrow seeds visibility only for `api-recon`, other skills are opt-in per agent; norma's `Skill` tool listing (8000 chars, 500 per description) shows descriptions for the first 17 skills and names only for the remaining 21 when all 38 are visible to one agent. |
| 2026-12-22 | Codex | Rewrote the default Simplified Chinese `README.md` and added an English mirror `README_EN.md`; both now carry the same hero, counts, 17-category / 38-skill index, installation, Suncrow integration, upstream placement, conventions, and documentation. The validator and tests now require every skill to be linked in both READMEs, reject non-existent skill links in either, and check relative links in both. |
| 2026-12-22 | Codex | Follow-up coverage review added two original, reference-only skills: `web-edge-review` (request framing/desynchronization, HPP, cache poisoning/deception, normalization and proxy trust; 2 self-written references) and `web-ssrf-review` (URL fetch surfaces, scheme/host/IP/redirect/DNS/egress controls and safe canary verification; 2 self-written references). Adjacent web skills now route edge/protocol and deep SSRF work to them. Repo now 40 skills (11 snapshot + 29 self-authored), 17 categories; validator 0 error / 0 warning, 24 tests OK. No third-party text, script or payload copied; B remains reference-only. |
| 2026-12-22 | Codex | Continued coverage review cleared the two remaining P2 backlog items with original, reference-only skills: `web-file-access-review` (path decoding/canonicalization, traversal, LFI/RFI, template/view selection, static serving, archive extraction, file processing; 2 self-written references) and `email-auth-review` (read-only SPF/DKIM/DMARC posture, alignment, subdomain coverage, MTA-STS/TLS-RPT; 2 self-written references). Adjacent web skills now route deep file-access work to `web-file-access-review`. Repo now 42 skills (11 snapshot + 31 self-authored), 17 categories; validator 0 error / 0 warning, 24 tests OK. No third-party text, script or payload copied; C remains reference-only. |
| 2026-12-22 | Codex | Synced the 4 later review skills and routing updates into the Suncrow main repo `skills/` (Suncrow commit `bc20d0ae`): `web-edge-review`, `web-ssrf-review`, `web-file-access-review`, `email-auth-review`, plus the routing edits to `web-authz-review` / `web-injection-review` / `web-edge-review`. Both sides now hold 42 skill directories and 105 files match by SHA-256; the 11 Suncrow built-in skills were untouched. Verified in a Kali git worktree of `origin/main` with the real `norma/skill.LoadDir`: `go test ./server -run 'TestShippedSkillsParseCleanly|TestBbotSkillIngestionTreatsEventsAsUntrusted' -count=1` passed. |
| 2026-12-23 | Codex | Executable-layer batch 1: added `cloud-serverless-review` (SKILL + `references/serverless-review-checklist.md` + `references/verification-and-remediation.md` + self-written offline `scripts/check_serverless_config.py` with 15 unit tests) and `web-authz-review/references/race-and-state-review.md` (state-machine modelling, RACE-ST1..ST10, harmless curl / playwright-cli recipes, evidence and remediation). Validator now runs `ast.parse` over every `.py` under `skills/` (+2 validator tests). Repo now 43 skills (11 snapshot + 32 self-authored), 17 categories; validator 0 error / 0 warning, 41 tests OK. No third-party text, script or payload copied; not yet synced to the Suncrow main repo. |
