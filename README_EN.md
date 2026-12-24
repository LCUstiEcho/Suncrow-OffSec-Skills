<div align="center">

![Suncrow-OffSec-Skills banner](assets/banner.svg)

# Suncrow-OffSec-Skills

**OffSec skills for Suncrow and every skills-compatible agent.**

A security skill library for [Suncrow](https://github.com/LCUstiEcho/Suncrow) and general-purpose agents (Codex CLI, Claude Code, Cursor, etc.)

[简体中文](README.md) · **English**

[![skills](https://img.shields.io/badge/skills-71-2ea44f?style=flat-square)](#skill-catalog)
[![categories](https://img.shields.io/badge/categories-20-1f6feb?style=flat-square)](#skill-catalog)
[![original](https://img.shields.io/badge/original-60%20skills-14b8a6?style=flat-square)](#skill-catalog)
[![Suncrow built-in](https://img.shields.io/badge/Suncrow%20built--in-11%20snapshots-8b5cf6?style=flat-square)](#suncrow-integration)
[![license](https://img.shields.io/badge/license-Apache--2.0%20%2B%20AGPL--3.0%20snapshots-dc3545?style=flat-square)](NOTICE)
[![Agent Skills](https://img.shields.io/badge/standard-agentskills.io-f97316?style=flat-square)](https://agentskills.io/specification)

[Highlights](#highlights) · [Skill Catalog](#skill-catalog) · [Install and Use](#install-and-use) · [Suncrow Integration](#suncrow-integration) · [Adding a Skill](#adding-a-skill) · [Documentation](#documentation)

</div>

## Repository Contents

This repository is a unified skill library for [Suncrow](https://github.com/LCUstiEcho/Suncrow) and general-purpose agents, with one skill per topic:

| Total skills | Categories | Original skills | Suncrow built-in snapshots |
|:---:|:---:|:---:|:---:|
| **71** | **20** | **60** | **11** |

- **Suncrow built-in skill snapshots (11)**: the built-in skills currently used by Suncrow's `skills/` directory, copied verbatim into this repository's `skills/<name>/` (snapshot baseline: Suncrow commit `0a2b310`, 2026-12-22). Original filenames, bodies, bundled scripts, and references are preserved.
- **Original skills in this repository (60)**: written for everyday OffSec and security-review workflows; Suncrow is an optional preferred data source. They cover triage and reporting; Web authorization, injection, XSS, edge-protocol, SSRF, and file-access review; API, GraphQL, gRPC, WebSocket / realtime, and API gateway / WAF posture review; email-domain authentication posture review; database security posture review; DNS and domain security posture review; message-broker security posture review; Electron desktop-app and browser-extension review; LLM/Agent review; supply-chain due diligence and container-registry review; CI/CD pipeline and Git-platform governance review; cloud-network exposure, serverless, container-runtime, Kubernetes control-plane, service mesh, virtualization platform, network device configuration, VPN and remote access, remote desktop, VoIP / SIP, network, wireless (Wi-Fi / BLE), identity and OAuth scope, enterprise PKI / CA, privileged access management (PAM), backup and recovery resilience, network access control (NAC / 802.1X), MDM and BYOD, mobile, cryptography, hardware, UEFI Secure Boot, and OT review; and recon intake. Only `suncrow-scan-ops` is Suncrow-only. See the [Skill Catalog](#skill-catalog) below for the complete list.

Names describe capabilities: only a skill that cannot exist without Suncrow carries the `suncrow-` prefix (currently only `suncrow-scan-ops`). The other original skills are portable: when Suncrow is available they prefer its APIs and fields, otherwise they accept generic inputs (exported JSON / CSV / text). Built-in snapshots keep their upstream names and are not renamed to match this repository's naming convention.

The format follows Suncrow's native skill layout: `skills/<name>/SKILL.md`, with only `name` + `description` in frontmatter (client-supported optional fields such as `allowed-tools` and `mcps` are preserved as-is).

## Highlights

- **Two content tracks, consumed on demand**: 11 Suncrow built-in snapshots stay byte-identical; 60 original skills are portable and treat Suncrow only as a preferred data source.
- **Flat, native, extensible**: `skills/<name>/SKILL.md` matches discovery in Suncrow and agentskills.io clients. There are no category directories or placeholder directories under `skills/`; categories are maintained as sections in the READMEs only.
- **Evidence first, clear authorization boundaries**: every original skill includes `Evidence and Uncertainty`, verification checklists, and lazy-loaded `references/`. Conclusions distinguish confirmed findings (with evidence) from assumptions pending verification; testing is authorized and uses harmless canaries for proof.
- **Method plus executable verification**: all 60 original skills ship a self-written offline, read-only checker script with unit tests (`scripts/` + `tests/`, e.g. `kubernetes-control-plane-review/scripts/check_k8s_control_plane_posture.py`, `oauth-scope-review/scripts/check_oauth_scope_posture.py`, `api-gateway-review/scripts/check_api_gateway_posture.py`, `uefi-secure-boot-review/scripts/check_uefi_posture.py`, `service-mesh-review/scripts/check_service_mesh.py`, `virtualization-platform-review/scripts/check_virtualization_platform.py`, `network-device-config-review/scripts/check_network_device_config.py`, `vpn-remote-access-review/scripts/check_vpn_posture.py`, `pki-ca-review/scripts/check_pki_ca.py`, `git-platform-review/scripts/check_git_platform.py`, `voip-sip-review/scripts/check_voip_posture.py`, `remote-desktop-review/scripts/check_remote_desktop_posture.py`, `privileged-access-review/scripts/check_pam_posture.py`, `backup-resilience-review/scripts/check_backup_posture.py`, `network-access-control-review/scripts/check_nac_posture.py`, `mdm-byod-review/scripts/check_mdm_posture.py`, `cloud-network-review/scripts/check_cloud_network_posture.py`, `container-registry-review/scripts/check_registry_posture.py`, `container-runtime-review/scripts/check_container_runtime_posture.py`, `websocket-realtime-review/scripts/check_websocket_posture.py`, `vuln-triage/scripts/triage_findings.py`), and `web-authz-review` additionally ships executable race / state-machine verification recipes. Scripts are offline and read-only: no network access, no cloud API calls, no template execution, no input modification. Their output is **heuristic candidates**, never a conclusion, and does **not replace** real dynamic validation (dynamic execution remains the job of Suncrow's host tools / MCP / browser or a general agent's shell / execution skills).
- **Traceable provenance and licensing**: third-party upstreams A / B / C are reference sources only; no text, scripts, or payloads are copied from them. Suncrow built-in snapshots are the only verbatim-copied content. See [`NOTICE`](NOTICE) for licensing and attribution, and [`docs/COVERAGE.md`](docs/COVERAGE.md) for coverage decisions.
- **Integrated with Suncrow**: the current **71 skill directories / 259 files** (11 built-in snapshots + 60 original skills) are synced into Suncrow's `skills/` with byte-for-byte SHA-256 parity (Suncrow commit `2202a6a2`); batch 13 adds `privileged-access-review`, `backup-resilience-review`, `network-access-control-review`, and `mdm-byod-review`. See the review log in [`docs/UPSTREAM.md`](docs/UPSTREAM.md) for sync history and batch commits.

## Skill Catalog

`skills/` remains flat (one directory = one skill, `skills/<name>/SKILL.md`), matching Suncrow's native skills and mainstream client discovery. Categories are maintained as sections below.
**Source** column: `Suncrow built-in` = snapshot from the Suncrow main repository (copied verbatim, baseline `0a2b310`); `This repo` = original skill maintained here.

### Operations

| Skill | Description | Source |
|:---|:---|:---|
| [`suncrow-scan-ops`](skills/suncrow-scan-ops/SKILL.md) | Deploy, verify, troubleshoot, and roll back the Suncrow control plane and local scan node (operator's Kali host); Suncrow-only | This repo |
| [`scopesentry`](skills/scopesentry/SKILL.md) | Manage the scanning platform through ScopeSentry MCP: projects, jobs, templates, assets, nodes, and scan results | Suncrow built-in |
| [`backup-resilience-review`](skills/backup-resilience-review/SKILL.md) | Backup and recovery resilience posture review (Veeam / Rubrik / Cohesity / Commvault / NetBackup / cloud-native backup, etc.): critical-asset coverage, immutability / Object Lock / air gap / network isolation, encryption at rest and in transit with key separation, admin MFA / RBAC / role separation, catalog integrity and anomaly detection, restore testing (AD / databases / apps / clean room / DR site) / RPO / RTO, replication, retention and patching; offline posture checker with 62 rules and unit tests | This repo |

### Recon

| Skill | Description | Source |
|:---|:---|:---|
| [`api-recon`](skills/api-recon/SKILL.md) | Collect API endpoints, routes, parameters, and UI triggers from front-end code and static assets within authorization; API/parameter-surface recon only, no exploitation; includes script templates and a wordlist | Suncrow built-in |
| [`bbot-recon`](skills/bbot-recon/SKILL.md) | Run bbot behind project-policy gates (passive / active modules): subdomain enumeration, takeover surface, archived URLs, parameter mining, and IP/ASN enrichment | Suncrow built-in |
| [`email-auth-review`](skills/email-auth-review/SKILL.md) | Read-only review of email authentication posture: SPF lookup limits, DKIM selectors and key hygiene, DMARC policy / alignment / reporting / subdomain coverage, and related controls such as MTA-STS and TLS-RPT; the offline checker covers duplicate records, invalid DMARC tags, `sp=none`, SPF `redirect` / `all` conflicts and DKIM testing mode; DNS queries only, no email sending or spoofing | This repo |
| [`recon-asset-intake`](skills/recon-asset-intake/SKILL.md) | Normalize and import recon results: field mapping, deduplication, and scope filtering; compare with Suncrow's read-only asset MCP / REST to classify existing / new candidate / out of scope / ownership pending; writes require operator approval | This repo |

### Vulnerability Triage

| Skill | Description | Source |
|:---|:---|:---|
| [`vuln-triage`](skills/vuln-triage/SKILL.md) | Evidence-first finding triage: deduplication, evidence strength, severity, and disposition; prefers read-only Suncrow MCP / REST and also accepts generic findings JSON / CSV | This repo |

### Reporting

| Skill | Description | Source |
|:---|:---|:---|
| [`pentest-report`](skills/pentest-report/SKILL.md) | Turn finding evidence into a deliverable Markdown report; prefers Suncrow's native `/api/report` and exports, and also supports generic findings | This repo |

### Web Security

| Skill | Description | Source |
|:---|:---|:---|
| [`playwright-cli`](skills/playwright-cli/SKILL.md) | Browser automation, page testing, and Playwright test debugging with playwright-cli (the browser-operation layer for Web testing, paired with `web-authz-review` methodology); includes 9 lazy-loaded references | Suncrow built-in |
| [`web-authz-review`](skills/web-authz-review/SKILL.md) | General Web authorization review methodology: access control (horizontal / vertical / contextual / cross-tenant), session and token lifecycle, browser-side logic, uploads and rendering, and business-logic boundaries; proves boundary violations with two accounts and harmless canaries; includes a race / state-machine verification recipe (`references/race-and-state-review.md`) | This repo |
| [`web-edge-review`](skills/web-edge-review/SKILL.md) | Web edge and HTTP protocol review: request smuggling / desynchronization, duplicate-parameter interpretation (HPP), cache poisoning / deception, path and forwarding-header normalization, and proxy trust boundaries; validated only in isolated or explicitly approved environments with owned canaries | This repo |
| [`web-file-access-review`](skills/web-file-access-review/SKILL.md) | Web filesystem-access and path-traversal review: path decoding / canonicalization, LFI / RFI, template and view selection, static serving, download / export, archive extraction, and file processing; harmless proof only with operator-owned canary files | This repo |
| [`web-injection-review`](skills/web-injection-review/SKILL.md) | Server-side injection review: SQL / NoSQL, OS command and argument injection, template / expression injection, LDAP / XPath, XXE, insecure deserialization, Host / header injection, and second-order injection; harmless-canary proof and root-cause fixes only | This repo |
| [`web-ssrf-review`](skills/web-ssrf-review/SKILL.md) | Server-side request forgery review for URL importers, previews, webhooks and asynchronous fetchers: scheme, host / IP, redirect, DNS binding, cloud metadata and egress controls; validated only with operator-owned canary listeners | This repo |
| [`web-xss-review`](skills/web-xss-review/SKILL.md) | Browser-side content injection review: reflected / stored / DOM XSS rendering contexts, DOM source-to-sink paths, sanitizers, CSP, Trusted Types, and framework raw-HTML entry points; includes a CSP / WAF policy depth-review reference | This repo |

### API Security

| Skill | Description | Source |
|:---|:---|:---|
| [`api-security`](skills/api-security/SKILL.md) | Authorized API security testing (REST / GraphQL / WebSocket / SOAP): authentication and authorization flaws (BOLA / IDOR / BFLA), JWT / OAuth, GraphQL abuse, input validation, business logic, rate-limit trust confusion, and excessive data exposure; the testing counterpart to `api-recon` | Suncrow built-in |
| [`api-gateway-review`](skills/api-gateway-review/SKILL.md) | API gateway / WAF security posture review: per-route authentication and public exposure, wildcard HTTP methods, deny-by-default policy, upstream TLS and certificate verification, timeouts / retries on writes / body inspection, WAF enabled / block mode / managed rule sets / paranoia level / bypass / test-mode in production, admin API, minimum TLS / HSTS / client-certificate forwarding, rate limits and body / header / connection limits, X-Forwarded-For trust / identity-header stripping / CORS with credentials, JWT audience / issuer / expiry / algorithm, API keys in query strings, upstream allowlists / Host override, sensitive logging and debug endpoints; ships an offline posture checker with 45 rules and unit tests | This repo |
| [`graphql-security-review`](skills/graphql-security-review/SKILL.md) | GraphQL security posture review: schema / introspection / playground exposure, depth / complexity / alias / batching / timeout, field / object / tenant / mutation authorization, CORS / CSRF / GET semantics, subscriptions, uploads, errors, and logging; offline read-only review of local schema and configuration exports with a 29-rule posture checker and unit tests | This repo |
| [`grpc-security-review`](skills/grpc-security-review/SKILL.md) | gRPC security posture review: TLS / mTLS and client CA, reflection / health / admin / channelz exposure, unary and stream auth interceptors, method authorization and anonymous methods, deadline / message-size / concurrency / keepalive / rate-limit controls, grpc-web CORS, error leakage and audit logging, plus heuristic auth annotations in `.proto` files; offline read-only review of local exports and proto files, with a 23-rule checker and unit tests | Original |
| [`websocket-realtime-review`](skills/websocket-realtime-review/SKILL.md) | WebSocket / realtime endpoint posture review: wss and Origin / CSRF, token placement, per-message authorization, token expiry / revocation / role changes, channel / object / tenant and broadcast filtering, connection / subscription / message-size / rate / heartbeat / backpressure limits, compression side channels, message type validation and deserialization, audit logging and production debug surfaces; offline read-only review of local exports, with a 31-rule checker and unit tests | Original |

### Code Audit

| Skill | Description | Source |
|:---|:---|:---|
| [`codeaudit`](skills/codeaudit/SKILL.md) | White-box audit of source code supplied or fetched by the operator: trace every user-controlled input forward to dangerous sinks, verify adversarially, and demonstrate impact with a PoC | Suncrow built-in |

### Supply Chain Security

| Skill | Description | Source |
|:---|:---|:---|
| [`third-party-code-review`](skills/third-party-code-review/SKILL.md) | Approval gate, pre-review checks, and SHA-256 blocklist required before using any third-party code (public exploits / PoCs, raw GitHub files, gists, cloned repositories, pip/npm/go packages, pipeline scripts) | Suncrow built-in |
| [`supply-chain-intake-review`](skills/supply-chain-intake-review/SKILL.md) | Pre-intake due diligence for third-party artifacts: package-name ownership and typosquatting, dependency confusion, version / hash pinning, maintainers and publishing provenance, install-time scripts, license compatibility, isolation, and SBOM requirements; four-tier intake verdict | This repo |
| [`container-registry-review`](skills/container-registry-review/SKILL.md) | Container registry security posture review: TLS and minimum version, anonymous pull / push and push authentication, default administrator, management UI / API exposure, project RBAC and public projects, robot-account scope / expiry, signature verification and block-unsigned, immutable tags, SBOM, scanning and severity enforcement, retention / GC, audit logging and remote shipping, deletion protection, replication TLS / filtering, and webhook TLS; offline read-only review with a 27-rule checker and unit tests | Original |

### CI/CD and DevSecOps

| Skill | Description | Source |
|:---|:---|:---|
| [`cicd-pipeline-review`](skills/cicd-pipeline-review/SKILL.md) | Review CI/CD pipelines and runners in repositories you own (GitHub Actions / GitLab CI, etc.): trigger trust boundaries, permissions and tokens, expression injection, third-party action / include pinning, secrets and OIDC trust, runner / container isolation, and artifact / cache poisoning; produce a committable patch | This repo |
| [`git-platform-review`](skills/git-platform-review/SKILL.md) | Organization-level Git hosting governance review (GitHub Enterprise / GitLab / Bitbucket / Gitea): SSO / SCIM / MFA, default permissions and outside collaborators, branch / tag / environment protection and ruleset bypass, owners / deploy keys / PATs / OAuth Apps / bots, Actions allow-list and token permissions, self-hosted runner isolation, webhooks, audit and alerting; ships an offline posture checker with 65 rules and unit tests | This repo |

### Binary and Reverse Engineering

| Skill | Description | Source |
|:---|:---|:---|
| [`ghidra`](skills/ghidra/SKILL.md) | Static reverse engineering through a self-hosted Ghidra sidecar: decompile functions, prioritize attack surface, and extract strings and imports | Suncrow built-in |
| [`rea`](skills/rea/SKILL.md) | Static analysis of binaries and packages through host rea MCP (ELF / PE / Mach-O / APK / IPA / HAP / WASM / JAR / JS bundle): embedded secrets, endpoints, native libraries, strings, and deobfuscation | Suncrow built-in |
| [`patch-diff`](skills/patch-diff/SKILL.md) | Recover vulnerabilities from vendor patches: align and diff builds before and after the patch, infer the vulnerability class from added checks, and validate with a PoC on the unpatched version | Suncrow built-in |
| [`edr-bypass-re`](skills/edr-bypass-re/SKILL.md) | EDR / AV telemetry analysis during authorized adversary simulation: monitoring surface (user-mode hooks, kernel callbacks, ETW, AMSI), in-memory hook mapping, and evaluating control combinations in isolated labs (MITRE ATT&CK T1562) | Suncrow built-in |

### LLM / Agent Security

| Skill | Description | Source |
|:---|:---|:---|
| [`llm-app-security-review`](skills/llm-app-security-review/SKILL.md) | Authorized review of LLM applications / agents: prompt injection, RAG and memory, tool / MCP permissions, data leakage, supply chain, cost abuse, and human approval; includes an Agentic / MCP checklist (tool supply chain, identity delegation, memory, multi-agent systems, runtime isolation, and audit) and LLM red-team / evaluation tooling selection review | This repo |

### Cloud and Cloud-Native

| Skill | Description | Source |
|:---|:---|:---|
| [`cloud-iam-review`](skills/cloud-iam-review/SKILL.md) | Cloud IAM permission review: identity inventory, policy wildcards and conditions, permission boundaries, cross-account / workload identity trust, long-lived credentials, and privilege-escalation combinations; configuration-level proof only | This repo |
| [`cloud-storage-review`](skills/cloud-storage-review/SKILL.md) | Exposure and hardening review for object storage / file shares / snapshots / backups: public access, ACLs and resource policies, cross-account sharing, encryption, versioning, logging, and signed URLs | This repo |
| [`cloud-container-review`](skills/cloud-container-review/SKILL.md) | Managed Kubernetes / container workload review: image provenance and pinning, Pod security context, mounts, RBAC, cloud workload identity, network policy, and admission controls | This repo |
| [`cloud-iac-review`](skills/cloud-iac-review/SKILL.md) | IaC source and plan review (Terraform / CloudFormation / Bicep / Pulumi / Helm / Kustomize / Ansible): unsafe defaults, exposure, modules and state, CI identity, and drift | This repo |
| [`cloud-serverless-review`](skills/cloud-serverless-review/SKILL.md) | Serverless / FaaS review (Lambda / Azure Functions / Cloud Functions / Function Compute and comparable): event-source trust boundaries, execution role, environment variables and secrets, layers and dependencies, trigger authentication, concurrency / retry / idempotency, egress and logging; includes an offline template checker script with unit tests | This repo |
| [`cloud-network-review`](skills/cloud-network-review/SKILL.md) | Cloud network exposure posture review: default VPC / VNet, flow / DNS logs, IPv6, peering / Transit trust, private endpoints, security-group / firewall ingress and egress, public admin / database / wide port ranges, internet-facing load balancer TLS / WAF / logging / invalid-header handling, public database / storage / Kubernetes API / management console / bastion exposure, IMDSv2 and default-allow policy; offline read-only review with a 28-rule checker and unit tests | Original |
| [`kubernetes-control-plane-review`](skills/kubernetes-control-plane-review/SKILL.md) | Kubernetes control-plane security posture review: API server anonymous auth / authorization modes / static tokens / always-allow paths / audit / admission / encryption at rest and KMS / ServiceAccount issuer / public exposure, etcd client and peer TLS / anonymous access / exposure / encryption / backups, kubelet anonymous auth / authorization mode / read-only port / certificate rotation, RBAC high-risk bindings / wildcards / node restrictions / long-lived tokens, control-plane certificate expiry and scheduler / controller-manager listeners; ships an offline posture checker with 39 rules and unit tests | This repo |
| [`service-mesh-review`](skills/service-mesh-review/SKILL.md) | Service mesh security posture review (Istio, Linkerd, Consul Connect, Envoy Gateway, App Mesh, etc.): control plane version, patches, exposure, internal mTLS, webhook, RBAC and audit logging; mTLS mode and PeerAuthentication, SDS, certificate TTL and rotation, trust domain; sidecar injection and workload admission (plaintext, host-network, privileged, root, token automount, image pinning, proxy drift); default-deny authorization, wildcard rules, JWT audience / issuer, ext_authz fail-closed, identity header sanitization; ingress gateway TLS floor, redirect, host allowlist, WAF, certificate rotation, direct exposure, admin ports; egress allowlist, egress gateway, TLS origination, audit; timeouts, retries, outlier detection, connection pools, circuit breaking; access logs, metrics, tracing, sensitive headers, Envoy admin and debug endpoints; ships an offline posture checker with 64 rules and unit tests | This repo |
| [`virtualization-platform-review`](skills/virtualization-platform-review/SKILL.md) | Virtualization platform security posture review (vSphere / ESXi, Hyper-V, Proxmox VE, KVM / libvirt, etc.): hypervisor version EOL, patches, hardening drift; admin exposure, MFA, source restriction, SSH and ESXi Shell, lockdown mode, DCUI, host client, API, session timeout; SSO and MFA, local ESXi accounts, lockout, password policy, over-privileged roles, broad vCenter permissions, service account least privilege; TLS floor and certificates; management / storage / vMotion network isolation, nested hypervisors, VNC and VM console, port group promiscuous mode, MAC changes, forged transmits; iSCSI CHAP, NFS, SMB signing, encryption, snapshots, backup and restore testing; guest tools, clipboard, drag-and-drop, shared folders, USB passthrough, nested virtualization; HA, host isolation response, config backup, syslog, NTP, audit logging and retention; ships an offline posture checker with 62 rules and unit tests | This repo |
| [`container-runtime-review`](skills/container-runtime-review/SKILL.md) | Container runtime / daemon posture review: remote API and TLS, insecure registries, userns / rootless / icc / authorization plugin / auditd / socket group, plus per-container privileged mode, runtime socket mounts, host namespaces, root user, read-only rootfs, capabilities, no-new-privileges, seccomp / AppArmor, hostPath / devices, resource limits, digest / signature / scan status; offline read-only review with a 31-rule checker and unit tests | Original |

### Network and Internal

| Skill | Description | Source |
|:---|:---|:---|
| [`network-service-review`](skills/network-service-review/SKILL.md) | Network service exposure review: service inventory, exposure justification, and configuration / authentication strength (SSH / RDP / SMB / DNS / SMTP / databases / VPN / middleware); non-destructive verification only | This repo |
| [`network-internal-review`](skills/network-internal-review/SKILL.md) | Internal segmentation and east-west reachability: security-zone modeling, firewall / ACL rules, routing and remote access, management planes, and approved minimum-reachability validation | This repo |
| [`network-device-config-review`](skills/network-device-config-review/SKILL.md) | Network device configuration posture review (routers / switches / firewalls, vendor-neutral): management plane telnet / HTTP / SSHv1 / public exposure / VTY ACL and timeout / aux / TLS / USB / password recovery; AAA, default credentials, weak password storage, enable secret, broad privilege, lockout, password policy; routing protocol authentication and plaintext auth, prefix filters, max-prefix, redistribution filtering; DHCP snooping, DAI, BPDU guard, root guard, port security, unused ports, VLAN 1, native VLAN; SNMPv1/v2c and default community, read-write, ACL; CDP, LLDP, TFTP, finger, NTP; logging, CoPP, config backup, firmware EOL and staleness; ships an offline posture checker with 52 rules and unit tests | This repo |
| [`vpn-remote-access-review`](skills/vpn-remote-access-review/SKILL.md) | VPN and remote-access gateway posture review (IPsec / IKEv2, SSL VPN, WireGuard, OpenVPN, etc.): admin exposure, MFA, source restriction; portal HTTPS and TLS floor, certificates; IKEv1, aggressive mode, PSK, weak crypto, weak DH groups; IPsec PFS and over-wide traffic selectors; PPTP and L2TP without IPsec; SSL VPN TLS 1.0; split tunneling, client isolation, device posture, per-user ACLs, session and concurrency limits, DNS leak protection, Always-On; MFA, local and default accounts, lockout, password policy, certificate revocation, SSO; firmware EOL, staleness, known-vulnerable builds, client auto-update and EOL; auth, admin, session and remote-forwarded logging; ships an offline posture checker with 46 rules and unit tests | This repo |
| [`remote-desktop-review`](skills/remote-desktop-review/SKILL.md) | Remote desktop posture review (RDP / VNC / RDS / VDI): RDP / VNC / 3389 exposure and VPN gating, NLA / MFA / password policy / lockout / default, shared and privileged accounts, Restricted Admin / Credential Guard, TLS / certificates / CredSSP, session and idle timeouts, concurrency, clipboard / drive / printer / USB / audio redirection, VDI pool isolation / templates / gateway auth and MFA / policy drift, logon audit / session recording / remote forwarding / retention / anomaly alerting, host and client patch state; ships an offline posture checker with 49 rules and unit tests | This repo |
| [`voip-sip-review`](skills/voip-sip-review/SKILL.md) | VoIP / SIP deployment posture review: SIP / registration / management / RTP exposure and SBC, TLS floor / certificates / SRTP / DTLS-SRTP, registration authentication / digest MD5 / default credentials / lockout / flood protection / identity-header trust, international and premium-rate dialing / outbound allow-list / wildcard routes / caller-ID spoofing, conferencing and voicemail, auto-provisioning / TFTP / provisioning key / firmware signing, CDR and auth logging, device firmware lifecycle; ships an offline posture checker with 59 rules and unit tests | This repo |
| [`wireless-security-review`](skills/wireless-security-review/SKILL.md) | Wireless security review (Wi-Fi / BLE): security modes (Open / WEP / WPA / WPA2 / WPA3-SAE / 802.1X), PMF, WPS, transition modes, guest isolation, enterprise 802.1X / RADIUS, and BLE pairing / GATT / privacy posture; passive first, no deauthentication, jamming, rogue AP or offline cracking; includes an offline Wi-Fi / BLE posture checker | This repo |
| [`network-access-control-review`](skills/network-access-control-review/SKILL.md) | Network access control (NAC) and 802.1X posture review (Cisco ISE / ClearPass / FortiNAC / Forescout / PacketFence / FreeRADIUS, etc.): wired and wireless 802.1X enforcement and monitor mode, EAP-TLS / PEAP-MSCHAPv2 / weak EAP / certificate validation, machine and user authentication, MAB fallback and open-port, RADIUS / TACACS+ (TLS, shared secrets, accounting, source restriction, EAP certificate, proxy), dynamic VLAN / ACL / CoA, guest / IoT / OT segmentation, profiling / headless devices / posture assessment / BYOD, guest lifecycle and portal, fail-open and bypass accounts, audit and monitoring; offline posture checker with 63 rules and unit tests | This repo |

### DNS and Domain Security

| Skill | Description | Source |
|:---|:---|:---|
| [`dns-security-review`](skills/dns-security-review/SKILL.md) | DNS and domain security posture review: registrar locks and expiry, delegation and glue, authoritative nameserver redundancy, zone transfer and dynamic update restrictions, DNSSEC signing / DS chain / algorithms / NSEC3 parameters, resolver ACL / validation / RRL / query logging / QNAME minimisation, CAA, dangling records and subdomain-takeover exposure, and split-horizon hygiene; offline read-only review with a 22-rule posture checker and unit tests | This repo |

### Identity and Directory Services

| Skill | Description | Source |
|:---|:---|:---|
| [`identity-ad-review`](skills/identity-ad-review/SKILL.md) | Active Directory and hybrid Entra ID: privileged groups, ACL delegation, GPOs, Kerberos delegation, AD CS templates, trusts, authentication hygiene, and hybrid synchronization | This repo |
| [`identity-sso-review`](skills/identity-sso-review/SKILL.md) | SSO / IdP and application federation: MFA and conditional access, OAuth clients and redirect URIs, SAML assertions, sessions and refresh tokens, SCIM provisioning, and consent governance | This repo |
| [`oauth-scope-review`](skills/oauth-scope-review/SKILL.md) | OAuth 2.0 / OIDC client and scope posture review: implicit / password grants, redirect URI exact matching / wildcards / plaintext HTTP / loopback, PKCE S256 enforcement, token-endpoint authentication and client secret storage / expiry, access / refresh / ID token lifetimes, refresh token rotation and reuse detection, DPoP / mTLS sender constraining, scope allowlists / wildcard and admin scopes / least privilege / offline_access consent / unvalidated passthrough, dynamic client registration, introspection / endpoint TLS / CORS and token audit logging; ships an offline posture checker with 34 rules and unit tests | This repo |
| [`pki-ca-review`](skills/pki-ca-review/SKILL.md) | Enterprise PKI / CA posture review (AD CS / EJBCA / Vault PKI / OpenSSL, etc.): CA hierarchy and offline root, HSM and key custody / export / backup / ceremony, CA role separation and management plane, NDES / SCEP / HTTP / EPA, template SAN / Subject / EKU / Enrollment Agent / approval / ACL / validity, CRL / CDP / OCSP, auto-enrollment, certificate inventory, decommissioned CA / rotation / revocation runbook; ships an offline posture checker with 58 rules and unit tests | This repo |
| [`privileged-access-review`](skills/privileged-access-review/SKILL.md) | Privileged access management (PAM) posture review (CyberArk / BeyondTrust / Delinea / Vault / Teleport / Entra PIM, etc.): account coverage (service / root / domain admin / cloud / SaaS / break-glass / vendor), vault HSM / encryption / backup / seal / HA / MFA / TLS / audit, checkout approval and dual approval, MFA and window, password rotation and reconciliation, JIT / no standing access, credential injection, session recording and command audit, PAW / LAPS / SSH CA, PAM admin separation, third parties, recertification, hardcoded credentials and API tokens; offline posture checker with 66 rules and unit tests | This repo |

### Mobile and Client

| Skill | Description | Source |
|:---|:---|:---|
| [`mobile-android-review`](skills/mobile-android-review/SKILL.md) | Android application review: manifest and exported components, deep links, providers, WebView, network configuration, storage and backup, and SDKs; dynamic validation only on owned devices with test accounts | This repo |
| [`mobile-ios-review`](skills/mobile-ios-review/SKILL.md) | iOS application review: Info.plist / entitlements, ATS, URL schemes and Universal Links, Keychain, WKWebView, local authentication, extensions, and SDKs | This repo |
| [`client-storage-review`](skills/client-storage-review/SKILL.md) | Cross-platform client local-storage review: preferences / databases / files / caches / keystores / Web storage / extension storage; sensitivity, protection, backup and synchronization, and leakage surface | This repo |
| [`electron-security-review`](skills/electron-security-review/SKILL.md) | Electron desktop-app security posture review: `nodeIntegration` / `contextIsolation` / `sandbox` / `webSecurity`, preload and IPC exposure, navigation / new-window / permission / DevTools / external-link handling, CSP and remote content, custom protocols, fuses / ASAR integrity, update signature verification and Electron support status; offline read-only review of local posture exports, with a 31-rule checker and unit tests | Original |
| [`browser-extension-review`](skills/browser-extension-review/SKILL.md) | Browser-extension manifest security review (Chromium MV2 / MV3, Firefox-compatible): broad and optional host permissions, content-script scope / MAIN world / all_frames, `web_accessible_resources`, `externally_connectable`, CSP, sensitive permissions, `cookies` / `webRequestBlocking` combinations, `update_url` and manifest completeness; parses local `manifest.json` only, with a 22-rule checker and unit tests | Original |
| [`mdm-byod-review`](skills/mdm-byod-review/SKILL.md) | Mobile device management (MDM) and BYOD posture review (Intune / Jamf / Workspace ONE / MobileIron, etc.): enrollment ownership and restrictions, work profile / iOS supervision, enrollment tokens, device compliance (passcode / encryption / jailbreak and root detection / minimum OS / patch lag / threat protection), conditional access (compliant device / MFA / legacy-auth blocking), app allowlist / sideloading / managed store, MAM (encryption / copy-paste / save-as / backup / app wipe), work-profile isolation / selective wipe / personal-wipe restrictions, Wi-Fi / VPN / certificate profiles, lost / wipe / offboarding lifecycle, admin MFA / RBAC / audit and drift alerting; offline posture checker with 65 rules and unit tests | This repo |

### Cryptography and Keys

| Skill | Description | Source |
|:---|:---|:---|
| [`crypto-jwt-review`](skills/crypto-jwt-review/SKILL.md) | JWT and token design review: algorithm allowlists and `none`, validation order, `kid` / JWKS, claim validation, lifetime and revocation, and storage and transport | This repo |
| [`crypto-tls-review`](skills/crypto-tls-review/SKILL.md) | TLS and certificate configuration review: protocols and cipher suites, certificate chains and hostnames, HSTS, mTLS, client pinning, automated renewal, and private-key protection; includes a post-quantum migration readiness reference | This repo |
| [`crypto-secrets-review`](skills/crypto-secrets-review/SKILL.md) | Secret / credential management review: inventory, storage and access control, rotation and revocation, leakage surface, break-glass procedures, and cryptographic agility; includes an HSM / KMS / TPM key-hardware review reference | This repo |

### Database Security

| Skill | Description | Source |
|:---|:---|:---|
| [`database-security-review`](skills/database-security-review/SKILL.md) | Database security posture review (PostgreSQL / MySQL / SQL Server / MongoDB and comparable): exposure and TLS, authentication and accounts, roles and least privilege, multi-tenant isolation and row-level security (RLS), backup encryption and restorability, auditing, privileged extensions, and replication hardening; offline read-only review with an 18-rule posture checker and unit tests | This repo |
### Middleware

| Skill | Description | Source |
|:---|:---|:---|
| [`message-broker-review`](skills/message-broker-review/SKILL.md) | Message-broker security posture review (Kafka, RabbitMQ, Pulsar, NATS and managed equivalents): TLS / mTLS and listeners, anonymous / guest / default credentials, SASL mechanisms, ACL / authorizer and wildcard administrators, management UI / admin API exposure, inter-broker encryption, auto-created topics, audit logging, message size / retention bounds, multi-tenant isolation and plugin trust; offline read-only review of local JSON exports, with a 25-rule checker and unit tests | Original |

### Hardware / IoT / OT

| Skill | Description | Source |
|:---|:---|:---|
| [`hardware-firmware-review`](skills/hardware-firmware-review/SKILL.md) | Static firmware review: image structure and partitions, boot chain and update signature verification, hardcoded / default credentials, services and debug interfaces, and component inventory; analysis in an isolated environment | This repo |
| [`iot-device-review`](skills/iot-device-review/SKILL.md) | IoT system review: device identity and provisioning, MQTT / CoAP / BLE and other protocols, cloud binding and tenant isolation, app side, privacy, and decommissioning | This repo |
| [`ot-network-review`](skills/ot-network-review/SKILL.md) | Safety-first OT / ICS review: zones and conduits, passive-first asset and protocol discovery, remote access, engineering workstations, backup and recovery, monitoring, and IR; requires written authorization and a safety plan | This repo |
| [`uefi-secure-boot-review`](skills/uefi-secure-boot-review/SKILL.md) | UEFI Secure Boot and firmware posture review: Secure Boot enabled / setup mode / deployed mode / custom mode, PK / KEK / db / dbx / MOK state, unsigned or audit-mode boot, USB / PXE / network / external boot and boot-order lock, firmware admin and boot passwords, write protection / signed updates / capsule updates / rollback protection / end-of-life firmware / Intel ME manufacturing mode, TPM presence / enabled / owned / measured boot / clearing / attestation, DMA / Thunderbolt / SMRAM / SPI protection and monitoring; ships an offline posture checker with 37 rules and unit tests | This repo |

## Category Growth and Maintenance

All 18 skill directories originally planned in `docs/STRUCTURE.md` §2.1 have landed. Later coverage and executable/reference-layer batches followed; the latest batch 13 adds `privileged-access-review` (`identity` category), `backup-resilience-review` (`ops` category), `network-access-control-review` (`network` category) and `mdm-byod-review` (`mobile` category), with 260 new rules and 32 new unit tests in total. The library now has **20 categories and 71 skills** (11 Suncrow built-in snapshots + 60 original skills, with 60/60 original skills carrying an executable offline checker and unit tests), while `skills/` stays flat with no placeholder directories. See the review log in [`docs/UPSTREAM.md`](docs/UPSTREAM.md) for the full batch history.

Future categories or skills follow the [Adding a Skill](#adding-a-skill) workflow: first record scope and boundaries in [`docs/STRUCTURE.md`](docs/STRUCTURE.md) §3.2 (a direction list, not directories), then create `skills/<name>/SKILL.md` when implementing them, and update the category sections in `README.md` and `README_EN.md`, the validator tests, and all counts. See §3 of the structure document for boundaries between skills; the same capability is kept as only one skill under `skills/` and is not duplicated here.
Deliberate exclusions (payload-first topics, or pure defensive / compliance references with no Suncrow scenario) are also listed in §3.3 of the structure document.
See [`docs/COVERAGE.md`](docs/COVERAGE.md) for how much of each upstream repository (A / B / C) is covered, what is deliberately excluded, and candidate backlog items.

## Install and Use

Copy or link the skill directories you need into your agent's skills directory (for example, Codex's `~/.codex/skills/` or Claude Code's `~/.claude/skills/`). Each skill directory name becomes the installed skill name. The examples below run from the repository root.

```powershell
# Example: link every skill into the Codex personal skills directory
Get-ChildItem .\skills -Directory | ForEach-Object {
    New-Item -ItemType Junction -Path "$HOME\.codex\skills\$($_.Name)" -Target $_.FullName
}

# Link a single skill
New-Item -ItemType Junction -Path "$HOME\.codex\skills\pentest-report" `
    -Target (Resolve-Path .\skills\pentest-report).Path
```

An agent reads each skill's `name` and `description` to decide whether to load it; the body and `references/` are read on demand after it matches. Write `description` to say what the skill does and when it applies, adding a short "not for ..." boundary when useful. Do not let two skills compete for the same task.

Many `Suncrow built-in` snapshots depend on tools / MCP provided by Suncrow (such as `ghidra_*` tools, `mcp__rea__*`, ScopeSentry MCP, or the platform's third-party code approval gate). Before using them with a general-purpose agent, confirm the required tools are available and follow each skill's degradation and authorization guidance. Install only what you need rather than mounting all 71 unconditionally.

## Suncrow Integration

This repository is a unified skill library for Suncrow and general-purpose agents. Suncrow's 11 current built-in skills have been copied verbatim into this repository's `skills/<name>/` (snapshot baseline: Suncrow commit `0a2b310`, 2026-12-22; the most recent change to `skills/` was `a7a4681`, 2026-12-05; all 30 files match the main repository by SHA-256 and Git blob hash, 30/30; `tests/test_snapshot_fidelity.py` pins each file's SHA-256). **The current 60 original skills and 11 built-in snapshots — 71 directories / 259 files — are synced into the Suncrow main repository's `skills/` with byte-for-byte SHA-256 parity (latest sync: Suncrow commit `2202a6a2`)**; see the review log in [`docs/UPSTREAM.md`](docs/UPSTREAM.md) for sync history and batch commits. There is still **no automatic synchronization**; use either workflow below to apply or feed changes back.

**How Suncrow discovers skills (verified against the main repository code)**

- The loader scans only one level below the skill root: subdirectories containing `SKILL.md` are loaded, and top-level `.md` files in the root also become candidates (`server/pathconfine.go`, `loadSkillsConfined`). Therefore this repository's `skills/` contains only skill directories, with no loose files such as `README.md`; entry points and internal conventions live in the root READMEs and `docs/STRUCTURE.md`.
- Skill-root precedence: environment variable `SUNCROW_SKILL_DIR` > config file `skill_dir` > `<binary dir>/skills` (`config/config.go`, `SkillDir()`). `config.example.json` notes that relative paths resolve from the current working directory, so an absolute path is recommended.
- Docker Compose mounts the main repository's `./skills` at `/app/skills` by default (`docker-compose.yml`), reading the host directory so skill changes do not require rebuilding the image. The `Dockerfile` bakes `skills/` into `/app/skills/` as the default content.
- **Visibility is controlled per agent**: Suncrow loads only skills enabled for that agent (`db/config.go`, `AgentSkillNames`, reads `agent_skill_visibility`). `builtinSkillVisibility` in `db/db.go` seeds only `api-recon` for `pentest` / `worker` by default; all other skills (including original skills from this repository) are **not visible by default** until enabled for an agent in the platform, after which they enter that agent's skill list and `Skill` tool.
- **Description budget**: the system-prompt name index (`agent/deferred.go`, `SkillIndexBlock`) previously had a 1200-byte limit, which 59 names filled with 1197 bytes (3 bytes of headroom). Batch 11 raised `skillIndexMax` to **2400 bytes** (Suncrow commit `55455cd8`): computing the same join (`name` + `, `) for the current 71 names gives **1484 bytes**, leaving **916 bytes** of headroom, so the name index no longer truncates. However, `norma/skill` (the `go.mod` `replace` target, tested with `BaaRai/Norma v0.4.14`) builds the `Skill` tool prompt with `maxSkillListingChars = 8000` and `maxSkillDescChars = 500`. **In an earlier live measurement with all 42 skills visible to one agent, only the first 17 alphabetically included descriptions and the rest degraded to names only (still callable); the repository now has 71 skills and this has not been re-measured, so the budget is only tighter.** Enable only the skills each agent needs. If one agent truly needs all descriptions visible, raise the budget upstream in norma or shorten the `description` values.

**Option A: point Suncrow directly at this repository's `skills/` (recommended for development and testing; single source)**

```powershell
# Run from this repository root. Applies only to the current process.
# Equivalent to setting "skill_dir" to the absolute path of this repository's
# skills directory in Suncrow's config file.
$env:SUNCROW_SKILL_DIR = (Resolve-Path .\skills).Path
```

For Docker Compose, change the source of `- ./skills:/app/skills` in the main repository's `docker-compose.yml` to this repository's `skills/` path (relative to the compose file, for example `- ../Suncrow-OffSec-Skills/skills:/app/skills`), or override the volume with an override file, then run `docker compose up -d` to recreate the container. No image rebuild is needed.

**Option B: copy this repository's `skills/` back into the Suncrow main repository (for releases and persistent Kali deployments)**

```powershell
# Run from this repository root; adjust the destination for your Suncrow checkout.
Copy-Item -Path .\skills\* -Destination ..\Suncrow\skills -Recurse -Force
```

- Commit and push the synchronized skills in the Suncrow main repository. Its `scripts/deploy-kali.ps1` runs `git fetch origin <branch>` + `git reset --hard origin/<branch>` on the Kali host, so uncommitted changes to tracked skill files there are overwritten on the next deployment. To avoid modifying the main repository, point `SUNCROW_SKILL_DIR` or the Docker mount at a checkout outside it (Option A).
- `Copy-Item` only overwrites and merges same-named files; it does not remove obsolete files in the main repository. When deleting or renaming a skill, update both sides.

**Synchronization conventions**

- **Suncrow → this repository (built-in snapshot feedback)**: when a built-in skill changes in the main repository, sync the change into `skills/<name>/`, and update the snapshot baseline commit and date in [`docs/UPSTREAM.md`](docs/UPSTREAM.md). If attribution or licensing changes, update [`NOTICE`](NOTICE) too.
- **This repository → Suncrow (new or revised skills)**: develop and test a new or revised skill against Suncrow first; once stable, merge it into the main repository's `skills/` using Option B and commit it.

**License boundary**: the Suncrow main repository as a whole is released under AGPL-3.0. Built-in snapshots retain their upstream licenses and third-party attribution (verbatim copies of the AGPL-3.0 text and Suncrow NOTICE are in [`licenses/AGPL-3.0.txt`](licenses/AGPL-3.0.txt) and [`licenses/Suncrow-NOTICE.txt`](licenses/Suncrow-NOTICE.txt)). Original content in this repository is Apache-2.0. See [`NOTICE`](NOTICE) for details.

## Upstream Skill Absorption and Placement

Third-party upstreams (see [`docs/UPSTREAM.md`](docs/UPSTREAM.md)) are reference sources only: nothing is vendored, added as a submodule, or copied wholesale. Anything absorbed is rewritten as an original skill under this repository's conventions and placed directly in `skills/<name>/` (no `vendor/`, `third_party/`, or `upstream/` directories):

- Use a capability-based name (`<domain>-<capability>`, kebab-case) without a source prefix; only Suncrow-only skills use `suncrow-`. Register the category in the matching README section while keeping the directory flat.
- Record provenance and licensing in the body's 「维护信息」 section and in `docs/UPSTREAM.md`: use `Derived from <repo> (<license>, commit <sha>)` when reusing / adapting text, and `Inspired by <repo> (reference only, no text copied)` when only ideas were consulted.
- Licensing determines the approach: A (MIT) may be reused with copyright and license notices preserved; B (Apache-2.0) may be reused with NOTICE and change notices preserved, without copying its defective scripts; C has no LICENSE file, so **no text may be copied**, and only its methodology may be restated in our own words.
- **Suncrow built-in snapshots are the only verbatim-copied source**: they are Suncrow's own `skills/` and are not rewritten under the third-party rules. Their provenance, licensing, and baseline are registered in `docs/UPSTREAM.md` and `NOTICE`.
- **No upstream scripts are copied**: every script is self-written with unit tests; 60/60 original skills ship one offline, read-only checker script (e.g. `kubernetes-control-plane-review/scripts/check_k8s_control_plane_posture.py`, `oauth-scope-review/scripts/check_oauth_scope_posture.py`, `api-gateway-review/scripts/check_api_gateway_posture.py`, `uefi-secure-boot-review/scripts/check_uefi_posture.py`, `service-mesh-review/scripts/check_service_mesh.py`, `virtualization-platform-review/scripts/check_virtualization_platform.py`, `network-device-config-review/scripts/check_network_device_config.py`, `vpn-remote-access-review/scripts/check_vpn_posture.py`, `pki-ca-review/scripts/check_pki_ca.py`, `git-platform-review/scripts/check_git_platform.py`, `voip-sip-review/scripts/check_voip_posture.py`, `remote-desktop-review/scripts/check_remote_desktop_posture.py`, `privileged-access-review/scripts/check_pam_posture.py`, `backup-resilience-review/scripts/check_backup_posture.py`, `network-access-control-review/scripts/check_nac_posture.py`, `mdm-byod-review/scripts/check_mdm_posture.py`, `cloud-network-review/scripts/check_cloud_network_posture.py`, `container-registry-review/scripts/check_registry_posture.py`, `container-runtime-review/scripts/check_container_runtime_posture.py`, `websocket-realtime-review/scripts/check_websocket_posture.py`, `vuln-triage/scripts/triage_findings.py`), and its output is heuristic candidates, not a conclusion.
- See [`docs/UPSTREAM.md`](docs/UPSTREAM.md), §0.4 of the plan document, and [`docs/COVERAGE.md`](docs/COVERAGE.md) for completed absorptions and placements, per-topic coverage, and candidate backlog.

## Repository Layout

See [`docs/STRUCTURE.md`](docs/STRUCTURE.md) §2 for the complete actual directory tree, §2.1 for planned-directory status, and §3.2 for the evaluation framework and boundaries for future categories. Top-level overview:

```text
Suncrow-OffSec-Skills/
├─ skills/        # Flat skill discovery root (71 skills, one directory per skill, skill directories only)
├─ templates/     # New-skill template
├─ scripts/       # Repository validator
├─ tests/         # Validator tests + unit tests for skill scripts
├─ docs/          # Structure, upstream registry, evaluation plan, upstream coverage matrix
├─ licenses/      # Verbatim Suncrow AGPL-3.0 and NOTICE copies bundled with snapshots
├─ assets/        # Display assets for the READMEs (banner.svg)
├─ .github/       # CI (validator + tests)
└─ README.md  README_EN.md  AGENTS.md  LICENSE  NOTICE  .gitignore  .gitattributes
```

Each skill contains only the resource directories it needs, with no empty directories: `references/`, `scripts/` (verified scripts only), `assets/`, etc. See [`docs/STRUCTURE.md`](docs/STRUCTURE.md) §4.2 for internal conventions.

## Skill Conventions

The repository follows Suncrow's native skills and the [Agent Skills open specification](https://agentskills.io/specification), without introducing a private schema:

- **Directory**: `skills/<name>/SKILL.md`; `name` equals the directory name and is lowercase kebab-case (`a-z0-9-`), at most 64 characters.
- **Frontmatter**: `name` and `description` are required; optional fields are limited to client-supported ones (such as `allowed-tools`, `mcps`, and `metadata`). Categories belong in the README; Suncrow baseline, verification status, and provenance belong in the body's 「维护信息」 section, not in frontmatter.
- **Description**: at most 1024 characters; state what the skill does, when to trigger it (how users phrase the request), and any necessary negative boundary.
- **Body**: organize it around the task (workflow, evidence discipline, verification, reference links); a fixed heading structure is not mandatory. Keep always-loaded instruction in `SKILL.md` and long field tables / checklists in `references/`.
- **Evidence discipline**: conclusions must trace back to command output, fields, or `file:line`; distinguish assumptions pending verification from confirmed findings with evidence; use `UNVERIFIED` / `UNABLE TO CITE` when facts cannot be verified. Never fabricate IDs, CVEs, counts, or tool output.
- **Fact baseline**: verify Suncrow commands, fields, and endpoints against the current main repository code, recording the commit and date in the body's 「维护信息」 section. Claim a live run only after actually running it.
- **Safety**: do not write unverified install commands; pin versions when `pip install` is needed and prefer tools already installed in the environment. Never commit secrets, tokens, real customer data, or scan results.
- **Executable verification path**: every original skill must provide at least one verifiable path — a tested offline `scripts/` helper (read-only, with unit tests under `tests/`, run command documented in `SKILL.md`) or a reproducible recipe in `references/` that names the tool / execution skill it relies on. A new skill with only a checklist is not accepted. Script output is heuristic candidates and must be confirmed by a human.
- **Upstreams**: third-party upstreams are reference-only; do not copy repositories wholesale, vendor scripts, or add submodules. If quoting source text is truly required, record source, commit, and license in the file header per its license and summarize it in [`NOTICE`](NOTICE). Suncrow built-in snapshots are kept verbatim and are not rewritten to satisfy this repository's format; their provenance and licensing are registered in [`docs/UPSTREAM.md`](docs/UPSTREAM.md) and [`NOTICE`](NOTICE).

## Adding a Skill

1. Decide which category it belongs to (add one if none fits), and deduplicate against the 71 existing skills under `skills/` (including 11 Suncrow built-in snapshots). First check [`docs/COVERAGE.md`](docs/COVERAGE.md) to see whether an upstream topic is already covered by a dimension of an existing skill.
2. Create `skills/<kebab-name>/` and copy [`templates/SKILL.md`](templates/SKILL.md) to `skills/<name>/SKILL.md`, then fill it in.
3. Provide an executable verification path: an offline, read-only `scripts/` helper with unit tests under `tests/` (document the run command in `SKILL.md`), or a reproducible recipe in `references/`; this is an admission requirement (see Skill Conventions).
4. Register the skill under the matching category in both the root `README.md` and [`README_EN.md`](README_EN.md).
5. Run validation and tests:

```powershell
python scripts/validate_skills.py
python -m unittest discover -s tests -p "test_*.py"
```

6. After running it successfully in the target environment once, record the verification date and result in the body's 「维护信息」 section.
7. To apply it to Suncrow, use Option A for development and Option B for a committed deployment as described in [Suncrow Integration](#suncrow-integration).

## Documentation

- [`docs/STRUCTURE.md`](docs/STRUCTURE.md): complete directory structure, the 19 implemented categories and future directions, naming and internal conventions, and placement rules for new skills.
- [`docs/upstream-evaluation-and-absorption-plan.md`](docs/upstream-evaluation-and-absorption-plan.md): evaluation of the three upstream security skill repositories, dual-track positioning, and absorption plan (including implementation status).
- [`docs/UPSTREAM.md`](docs/UPSTREAM.md): upstream and built-in snapshot registry, licensing, and review log.
- [`docs/COVERAGE.md`](docs/COVERAGE.md): coverage matrix from upstream A / B / C topics to this repository's skills, recently filled gaps, candidate backlog, and deliberate exclusions.
- [`NOTICE`](NOTICE): license scope, built-in snapshot provenance, and third-party attribution.

## License

Original content in this repository is licensed under Apache-2.0; see [`LICENSE`](LICENSE). The 11 skills under `skills/` marked `Suncrow built-in` are copied from the Suncrow main repository, which is released as a whole under AGPL-3.0. Those snapshots, including portions adapted from third parties (MIT / Apache-2.0, etc.), retain their original licenses and attribution; see [`NOTICE`](NOTICE). Do not redistribute them under Apache-2.0 alone. Verbatim copies of the AGPL-3.0 text and Suncrow NOTICE are in [`licenses/AGPL-3.0.txt`](licenses/AGPL-3.0.txt) and [`licenses/Suncrow-NOTICE.txt`](licenses/Suncrow-NOTICE.txt).
