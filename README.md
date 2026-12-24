<div align="center">

![Suncrow-OffSec-Skills banner](assets/banner.svg)

# Suncrow-OffSec-Skills

**OffSec skills for Suncrow and every skills-compatible agent.**

面向 [Suncrow](https://github.com/LCUstiEcho/Suncrow) 与通用 agent（Codex CLI、Claude Code、Cursor 等）的安全技能库

**简体中文** · [English](README_EN.md)

[![skills](https://img.shields.io/badge/skills-71-2ea44f?style=flat-square)](#skill-目录)
[![categories](https://img.shields.io/badge/categories-20-1f6feb?style=flat-square)](#skill-目录)
[![original](https://img.shields.io/badge/original-60%20skills-14b8a6?style=flat-square)](#skill-目录)
[![Suncrow built-in](https://img.shields.io/badge/Suncrow%20built--in-11%20snapshots-8b5cf6?style=flat-square)](#与-suncrow-的联动)
[![license](https://img.shields.io/badge/license-Apache--2.0%20%2B%20AGPL--3.0%20snapshots-dc3545?style=flat-square)](NOTICE)
[![Agent Skills](https://img.shields.io/badge/standard-agentskills.io-f97316?style=flat-square)](https://agentskills.io/specification)

[亮点](#亮点) · [Skill 目录](#skill-目录) · [安装与使用](#安装与使用) · [与 Suncrow 的联动](#与-suncrow-的联动) · [新增一个 Skill](#新增一个-skill) · [文档](#文档)

</div>

## 仓库内容

本仓是面向 [Suncrow](https://github.com/LCUstiEcho/Suncrow) 与通用 agent 的统一 skill 库，一个主题只保留一个 skill：

| Skill 总数 | 类目 | 本仓自研 | Suncrow 内置快照 |
|:---:|:---:|:---:|:---:|
| **71** | **20** | **60** | **11** |

- **Suncrow 内置 skill 快照（11 个）**：Suncrow 主仓 `skills/` 当前在用的内置 skill，原样复制到本仓 `skills/<name>/`（快照基线 Suncrow commit `0a2b310`，2026-12-22），保留原文件名、正文与随附脚本 / 参考资料。
- **本仓自研 skill（60 个）**：面向日常 OffSec 与安全评审工作流编写，Suncrow 只是可选的优先数据源；覆盖研判、报告、Web 授权 / 注入 / XSS / 边缘协议 / SSRF / 文件访问评审、API / GraphQL / gRPC / WebSocket / API 网关与 WAF 安全姿态评审、邮件域认证姿态评审、数据库安全姿态评审、DNS 与域名安全姿态评审、消息中间件安全姿态评审、Electron 桌面应用与浏览器扩展评审、LLM / Agent 评审、供应链尽调与容器镜像仓库评审、CI/CD 管线与 Git 平台组织治理评审、云网络暴露 / Serverless / 容器运行时 / Kubernetes 控制面 / 服务网格 / 虚拟化平台 / 网络（含网络设备配置、VPN 与远程接入、远程桌面、VoIP / SIP）/ 无线（Wi-Fi / BLE）/ 身份与 OAuth scope / 企业 PKI 与 CA / 移动 / 密码学 / 硬件、UEFI Secure Boot 与 OT 评审、特权访问管理（PAM）/ 备份与恢复韧性 / 网络准入控制（NAC / 802.1X）/ MDM 与 BYOD 评审、侦察导入等。其中只有 `suncrow-scan-ops` 是 Suncrow 专属。完整清单见下方 [Skill 目录](#skill-目录)。

命名以能力为准：只有离开 Suncrow 就不成立的 skill 才带 `suncrow-` 前缀（目前只有 `suncrow-scan-ops`）；其余自研 skill 通用，检测到 Suncrow 时优先使用它的接口与字段，否则使用通用输入（导出的 JSON / CSV / 文本）。内置快照保留主仓原名，不因本仓命名规则重命名。

格式向 Suncrow 原生 skill 看齐：`skills/<name>/SKILL.md`，frontmatter 只有 `name` + `description`（客户端支持的可选字段如 `allowed-tools`、`mcps` 原样保留）。

## 亮点

- **双轨内容，按需取用**：11 个 Suncrow 内置快照保持字节一致；60 个自研 skill 通用可移植，Suncrow 只作优先数据源。
- **扁平、原生、可扩展**：`skills/<name>/SKILL.md` 与 Suncrow 及 agentskills.io 客户端发现方式一致；`skills/` 下没有类目目录、没有占位目录，类目只在 README 分节维护。
- **证据优先，授权边界清晰**：每个自研 skill 都带 `Evidence and Uncertainty`、验证清单与按需加载的 `references/`；结论区分「已确认（证据: …）」与「假设（待验证）」，只做授权测试与无害 canary 证明。
- **方法 + 可执行验证**：60 个自研 skill 全部附带自写的离线只读检查脚本与单测（`scripts/` + `tests/`，如 `kubernetes-control-plane-review/scripts/check_k8s_control_plane_posture.py`、`oauth-scope-review/scripts/check_oauth_scope_posture.py`、`api-gateway-review/scripts/check_api_gateway_posture.py`、`uefi-secure-boot-review/scripts/check_uefi_posture.py`、`service-mesh-review/scripts/check_service_mesh.py`、`virtualization-platform-review/scripts/check_virtualization_platform.py`、`network-device-config-review/scripts/check_network_device_config.py`、`vpn-remote-access-review/scripts/check_vpn_posture.py`、`pki-ca-review/scripts/check_pki_ca.py`、`git-platform-review/scripts/check_git_platform.py`、`voip-sip-review/scripts/check_voip_posture.py`、`remote-desktop-review/scripts/check_remote_desktop_posture.py`、`privileged-access-review/scripts/check_pam_posture.py`、`backup-resilience-review/scripts/check_backup_posture.py`、`network-access-control-review/scripts/check_nac_posture.py`、`mdm-byod-review/scripts/check_mdm_posture.py`、`cloud-network-review/scripts/check_cloud_network_posture.py`、`container-registry-review/scripts/check_registry_posture.py`、`container-runtime-review/scripts/check_container_runtime_posture.py`、`websocket-realtime-review/scripts/check_websocket_posture.py`、`vuln-triage/scripts/triage_findings.py`），`web-authz-review` 另附竞态 / 状态机可执行验证配方；脚本只做离线只读检查，不联网、不调用云 API、不执行模板、不修改输入，输出只是**启发式候选**而非结论，**不替代**真实动态验证（动态执行仍由 Suncrow 的 host tools / MCP / browser 或通用 agent 的 shell / 执行 skill 承担）。
- **来源与许可可追溯**：第三方上游 A / B / C 只作参考源，不复制正文、脚本或 payload；Suncrow 内置快照是唯一原样复制的内容，许可与署名见 [`NOTICE`](NOTICE)；覆盖判定见 [`docs/COVERAGE.md`](docs/COVERAGE.md)。
- **已与 Suncrow 联动**：当前 **71 个 skill 目录 / 259 个文件**（11 个内置快照 + 60 个自研）已同步到 Suncrow 主仓 `skills/`，两侧逐文件 SHA-256 一致（Suncrow commit `2202a6a2`）；第 13 批新增的 `privileged-access-review`、`backup-resilience-review`、`network-access-control-review`、`mdm-byod-review` 已随批进入。历史同步批次与每次 commit 见 [`docs/UPSTREAM.md`](docs/UPSTREAM.md) 复核日志。

## Skill 目录

`skills/` 保持扁平（一个目录 = 一个 skill，`skills/<name>/SKILL.md`），与 Suncrow 原生 skill 及主流客户端的发现方式一致；类别在这里分节维护。
**来源**列：`Suncrow 内置` = 主仓快照（原样复制，基线 `0a2b310`）；`本仓` = 本仓自研。

### 运维 Ops

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`suncrow-scan-ops`](skills/suncrow-scan-ops/SKILL.md) | Suncrow 控制面与本地扫描节点的部署、验证、排障、回滚（operator 的 Kali 主机）；Suncrow 专属 | 本仓 |
| [`scopesentry`](skills/scopesentry/SKILL.md) | 通过 ScopeSentry MCP 管理扫描平台：项目、任务、模板、资产、节点与扫描结果 | Suncrow 内置 |
| [`backup-resilience-review`](skills/backup-resilience-review/SKILL.md) | 备份与恢复韧性姿态评审（Veeam / Rubrik / Cohesity / Commvault / NetBackup / 云原生备份等）：关键资产覆盖、不可变 / Object Lock / 气隙 / 网络隔离、静态与传输加密与密钥分离、管理面 MFA / RBAC / 角色分离、目录完整性与异常检测、恢复演练（AD / 数据库 / 应用 / 干净环境 / DR 站点）/ RPO / RTO、复制、保留与补丁；附 62 条姿态规则的离线检查脚本与单测 | 本仓 |

### 侦察 Recon

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`api-recon`](skills/api-recon/SKILL.md) | 授权范围内从前端与静态资源收集 API 端点、路由、参数与 UI 触发点；只做 API / 参数面侦察，不做漏洞利用；附脚本模板与词表 | Suncrow 内置 |
| [`bbot-recon`](skills/bbot-recon/SKILL.md) | 按项目策略门禁运行 bbot（被动 / 主动模块）：子域枚举、接管面、归档 URL、参数挖掘、IP/ASN 富化 | Suncrow 内置 |
| [`email-auth-review`](skills/email-auth-review/SKILL.md) | 邮件域认证姿态只读评审：SPF 查询限额、DKIM selector 与公钥卫生、DMARC 策略 / 对齐 / 报告 / 子域覆盖，及 MTA-STS / TLS-RPT 等相关控制；离线 checker 覆盖多条记录、无效 DMARC 标签、`sp=none`、SPF `redirect` / `all` 冲突与 DKIM 测试模式；只做 DNS 查询，不发信、不伪造 | 本仓 |
| [`recon-asset-intake`](skills/recon-asset-intake/SKILL.md) | 侦察结果归一化与导入：字段映射、去重、边界过滤；对照 Suncrow 资产库（只读 MCP / REST）给出已存在 / 新增候选 / 范围外 / 归属待定；写操作需操作员批准 | 本仓 |

### 漏洞研判 Vuln

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`vuln-triage`](skills/vuln-triage/SKILL.md) | 证据优先的 finding 研判：去重、证据强度、定级与处置；Suncrow 只读 MCP/REST 优先，通用 findings JSON/CSV 亦可 | 本仓 |

### 报告 Report

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`pentest-report`](skills/pentest-report/SKILL.md) | 由 finding 证据生成可交付的 Markdown 报告：Suncrow 原生 `/api/report` 与导出优先，通用 findings 亦可 | 本仓 |

### Web 安全

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`playwright-cli`](skills/playwright-cli/SKILL.md) | 用 playwright-cli 做浏览器自动化、页面测试与 Playwright 测试调试（Web 测试的浏览器操作层，配合 `web-authz-review` 方法论使用）；附 9 篇按需加载的 references | Suncrow 内置 |
| [`web-authz-review`](skills/web-authz-review/SKILL.md) | 通用 Web 授权评审方法论：访问控制（水平 / 垂直 / 上下文 / 跨租户）、会话与令牌生命周期、浏览器端逻辑、上传与渲染、业务逻辑边界；双账号 + 无害 canary 证明越界；附竞态 / 状态机验证配方（`references/race-and-state-review.md`） | 本仓 |
| [`web-edge-review`](skills/web-edge-review/SKILL.md) | Web 边缘与 HTTP 协议评审：请求走私 / 反同步、重复参数解释差异（HPP）、缓存投毒 / 欺骗、路径与转发头规范化、代理信任边界；只在隔离或明确批准环境用自有 canary 验证 | 本仓 |
| [`web-file-access-review`](skills/web-file-access-review/SKILL.md) | Web 文件访问与路径遍历评审：路径解码 / 规范化、LFI / RFI、模板与视图选择、静态服务、下载 / 导出、归档解压与文件处理；只用自建 canary 文件做无害证明 | 本仓 |
| [`web-injection-review`](skills/web-injection-review/SKILL.md) | 服务端注入类漏洞评审：SQL / NoSQL、OS 命令与参数注入、模板 / 表达式、LDAP / XPath、XXE、不安全反序列化、Host / 头注入、二次注入；只做无害 canary 证明与根因修复 | 本仓 |
| [`web-ssrf-review`](skills/web-ssrf-review/SKILL.md) | 服务端请求伪造专项评审：URL 导入 / 预览 / Webhook / 异步抓取；scheme、主机 / IP、重定向、DNS 绑定、云元数据与 egress 控制；只用操作员自有 canary listener 验证 | 本仓 |
| [`web-xss-review`](skills/web-xss-review/SKILL.md) | 浏览器端内容注入评审：反射 / 存储 / DOM 型 XSS 的渲染上下文、DOM source → sink、净化器、CSP、Trusted Types 与框架原始 HTML 入口；含 CSP / WAF 策略深度评审 reference | 本仓 |

### API 安全

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`api-security`](skills/api-security/SKILL.md) | 授权 API 攻防测试（REST / GraphQL / WebSocket / SOAP）：认证授权缺陷（BOLA / IDOR / BFLA）、JWT / OAuth、GraphQL 滥用、输入校验、业务逻辑、限流信任混淆、数据过度暴露；是 `api-recon` 的测试对手盘 | Suncrow 内置 |
| [`api-gateway-review`](skills/api-gateway-review/SKILL.md) | API 网关 / WAF 安全姿态评审：路由鉴权与 public 暴露、通配方法、默认拒绝、上游 TLS 与证书校验、超时 / 写重试 / body 检查、WAF 启用 / block 模式 / 托管规则 / paranoia / bypass / 生产 test-mode、管理 API、TLS / HSTS / 客户端证书转发、限流与大小上限、XFF 信任 / 身份头剥离 / CORS、JWT audience / issuer / expiry / 算法、API key 进 query、上游 allowlist / Host 覆盖、敏感日志与调试端点；附 45 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`graphql-security-review`](skills/graphql-security-review/SKILL.md) | GraphQL 安全姿态评审：schema / introspection / playground 暴露、depth / complexity / alias / batching / timeout、field / object / tenant / mutation 授权、CORS / CSRF / GET 语义、subscription、上传、错误与日志；只做本地 schema / 配置的离线只读评审，附 29 条规则的姿态检查脚本与单测 | 本仓 |
| [`grpc-security-review`](skills/grpc-security-review/SKILL.md) | gRPC 服务安全姿态评审：TLS / mTLS 与客户端 CA、reflection / health / admin / channelz 暴露、unary / stream 认证拦截器、方法授权与匿名方法、deadline / 消息大小 / 并发 / keepalive / 速率限制、grpc-web CORS、错误泄露与审计日志，以及 `.proto` 授权标注启发式；只做本地导出与 proto 的离线只读评审，附 23 条规则的姿态检查脚本与单测 | 本仓 |
| [`websocket-realtime-review`](skills/websocket-realtime-review/SKILL.md) | WebSocket / 实时接口安全姿态评审：wss 与 Origin / CSRF、令牌放置、逐消息授权、token 过期 / 撤销 / 角色变更、频道 / 对象 / 租户与广播过滤、连接 / 订阅 / 消息大小 / 速率 / 心跳 / 背压上限、压缩侧信道、消息类型与反序列化、审计与生产调试面；只做本地导出的离线只读评审，附 31 条规则的姿态检查脚本与单测 | 本仓 |

### 代码审计 Code Audit

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`codeaudit`](skills/codeaudit/SKILL.md) | 对操作者提供或拉取的源码做白盒审计：从每个用户可控输入正向追踪到危险 sink，对抗性验证，PoC 与实测影响 | Suncrow 内置 |

### 供应链安全 Supply Chain

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`third-party-code-review`](skills/third-party-code-review/SKILL.md) | 使用任何第三方代码（公开 exploit / PoC、GitHub 原始文件、gist、克隆仓库、pip/npm/go 包、管道脚本）前必须执行的审批门禁、预审要点与 SHA-256 黑名单 | Suncrow 内置 |
| [`supply-chain-intake-review`](skills/supply-chain-intake-review/SKILL.md) | 第三方制品引入前尽调：包名所有权与仿冒、依赖混淆、版本 / 哈希固定、维护者与发布来源、安装期脚本、许可兼容、隔离与 SBOM 要求；四档准入结论 | 本仓 |
| [`container-registry-review`](skills/container-registry-review/SKILL.md) | 容器镜像仓库安全姿态评审：TLS 与最低版本、匿名拉取 / 推送与推送认证、默认管理员、管理 UI / API 暴露、项目 RBAC 与公开项目、机器人账号 scope / 过期、签名验证与阻断未签名、不可变 tag、SBOM、扫描与严重度阻断、保留 / GC、审计 / 远程投递、删除保护、复制 TLS / 过滤与 Webhook TLS；附 27 条规则的离线姿态检查脚本与单测 | 本仓 |

### CI/CD 与 DevSecOps

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`cicd-pipeline-review`](skills/cicd-pipeline-review/SKILL.md) | 自有仓库 CI/CD 管线与 runner 评审（GitHub Actions / GitLab CI 等）：触发器信任边界、权限与令牌、表达式注入、第三方 action / include 固定、secret 与 OIDC 信任、runner / 容器隔离、制品与缓存投毒；给出可提交的补丁 | 本仓 |
| [`git-platform-review`](skills/git-platform-review/SKILL.md) | Git 托管平台组织治理评审（GitHub Enterprise / GitLab / Bitbucket / Gitea）：SSO / SCIM / MFA、默认权限与外部协作者、分支 / Tag / 环境保护与规则集 bypass、owner / deploy key / PAT / OAuth App / bot、Actions 允许列表与 token 权限、自托管 Runner 隔离、Webhook、审计与告警；附 65 条规则的离线姿态检查脚本与单测 | 本仓 |

### 二进制与逆向 Binary

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`ghidra`](skills/ghidra/SKILL.md) | 通过自托管 Ghidra sidecar 做静态逆向：反编译函数、排序攻击面、提取字符串与导入 | Suncrow 内置 |
| [`rea`](skills/rea/SKILL.md) | 通过宿主 rea MCP 做二进制与包静态分析（ELF / PE / Mach-O / APK / IPA / HAP / WASM / JAR / JS bundle）：内嵌密钥、端点、原生库、字符串与去混淆 | Suncrow 内置 |
| [`patch-diff`](skills/patch-diff/SKILL.md) | 从厂商补丁恢复漏洞：对齐并 diff 补丁前后的构建，由新增校验推断漏洞类别，并在未补丁版本上用 PoC 验证 | Suncrow 内置 |
| [`edr-bypass-re`](skills/edr-bypass-re/SKILL.md) | 授权对抗模拟中的 EDR / AV 遥测分析：监控面（用户态 hook、内核回调、ETW、AMSI）、内存 hook 测绘，以及在隔离实验中评估对策组合（MITRE ATT&CK T1562） | Suncrow 内置 |

### LLM / Agent 安全

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`llm-app-security-review`](skills/llm-app-security-review/SKILL.md) | 授权评审 LLM 应用 / Agent：提示注入、RAG 与记忆、工具/MCP 权限、数据泄露、供应链、成本滥用、人工审批；附 Agentic / MCP 专项检查表（工具供应链、身份委托、记忆、多 Agent、运行时隔离、审计）与 LLM 红队 / 评测工具选型评审 | 本仓 |

### 云与云原生 Cloud

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`cloud-iam-review`](skills/cloud-iam-review/SKILL.md) | 云 IAM 权限评审：身份清单、策略通配与条件、权限边界、跨账号 / 工作负载身份信任、长期凭据与提权组合；只做配置级证明 | 本仓 |
| [`cloud-storage-review`](skills/cloud-storage-review/SKILL.md) | 对象存储 / 文件共享 / 快照 / 备份的暴露与加固：公共访问、ACL 与资源策略、跨账号共享、加密、版本、日志与签名链接 | 本仓 |
| [`cloud-container-review`](skills/cloud-container-review/SKILL.md) | 托管 K8s / 容器工作负载评审：镜像来源与固定、Pod 安全上下文、挂载、RBAC、云工作负载身份、网络策略与准入 | 本仓 |
| [`cloud-iac-review`](skills/cloud-iac-review/SKILL.md) | IaC 代码与 plan 评审（Terraform / CloudFormation / Bicep / Pulumi / Helm / Kustomize / Ansible）：高危默认值、暴露、模块与状态、CI 身份、漂移 | 本仓 |
| [`cloud-serverless-review`](skills/cloud-serverless-review/SKILL.md) | Serverless / FaaS 评审（Lambda / Azure Functions / Cloud Functions / 函数计算等）：事件源信任边界、执行角色、环境变量与密钥、层与依赖、触发器鉴权、并发 / 重试 / 幂等、出站与日志；附离线模板检查脚本与单测 | 本仓 |
| [`cloud-network-review`](skills/cloud-network-review/SKILL.md) | 云网络暴露姿态评审：VPC / VNet 默认网络、Flow / DNS 日志、IPv6、对等 / Transit 信任、私有端点、安全组 / 防火墙入站与出站、公网管理 / 数据库 / 宽端口、互联网负载均衡 TLS / WAF / 日志 / 无效头、数据库 / 存储 / K8s API / 管理控制台 / 堡垒机公网暴露、IMDSv2 与默认允许策略；附 28 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`kubernetes-control-plane-review`](skills/kubernetes-control-plane-review/SKILL.md) | Kubernetes 控制面安全姿态评审：API server 匿名认证 / 授权模式 / 静态 token / always-allow 路径 / 审计 / 准入 / 静态加密与 KMS / ServiceAccount issuer / 公网暴露，etcd 客户端与 peer TLS / 匿名 / 暴露 / 加密 / 备份，kubelet 匿名认证 / 授权 / 只读端口 / 证书轮换，RBAC 高危绑定 / 通配 / 节点限制、长生命周期 token、证书到期与调度器监听；附 39 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`service-mesh-review`](skills/service-mesh-review/SKILL.md) | 服务网格安全姿态评审（Istio / Linkerd / Consul Connect / Envoy Gateway / App Mesh 等）：控制面版本 / 补丁 / 暴露 / 内部 mTLS / webhook / RBAC / 审计，mTLS 模式与 PeerAuthentication、SDS / 证书 TTL 与轮换 / 信任域，sidecar 注入与工作负载准入（plaintext / hostNetwork / privileged / root / token / 镜像固定 / 代理漂移），默认拒绝授权 / 通配规则 / JWT audience 与 issuer / ext_authz fail-closed / 身份头净化，入口网关 TLS 下限 / 跳转 / host 允许列表 / 证书轮换 / 直接暴露 / admin 端口，出网白名单 / egress gateway / TLS 发起 / 审计，超时 / 重试 / 驱逐 / 连接池 / 熔断，访问日志 / 指标 / 链路 / 敏感头 / Envoy admin 与 debug 端点；附 64 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`virtualization-platform-review`](skills/virtualization-platform-review/SKILL.md) | 虚拟化平台安全姿态评审（vSphere / ESXi、Hyper-V、Proxmox VE、KVM / libvirt 等）：hypervisor 版本 EOL / 补丁 / 加固漂移，管理面暴露 / MFA / 来源限制 / SSH 与 ESXi Shell / lockdown / DCUI / host client / API / 会话超时，SSO 与 MFA / 本地 ESXi 账号 / 锁定 / 口令策略 / 过权角色 / 过宽 vCenter 权限 / service account 最小权限，TLS 下限与证书，管理 / 存储 / vMotion 网络隔离 / 嵌套 hypervisor / VNC 与 VM Console / 端口组 promiscuous / MAC 更改 / forged transmits，iSCSI CHAP / NFS / SMB 签名 / 加密 / 快照 / 备份与恢复演练，guest 工具 / 剪贴板 / 拖放 / 共享文件夹 / USB 直通 / 嵌套虚拟化，HA / 主机隔离响应 / 配置备份 / syslog / NTP / 审计与保留；附 62 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`container-runtime-review`](skills/container-runtime-review/SKILL.md) | 容器运行时 / daemon 安全姿态评审：远程 API 与 TLS、不安全 registry、userns / rootless / icc / 授权插件 / 审计 / socket group，以及单容器的 privileged、runtime socket 挂载、host namespace、root 用户、只读根、capabilities、no-new-privileges、seccomp / AppArmor、hostPath / 设备、资源上限、digest / 签名 / 扫描；附 31 条规则的离线姿态检查脚本与单测 | 本仓 |

### 网络与内网 Network

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`network-service-review`](skills/network-service-review/SKILL.md) | 网络服务暴露评审：服务清单、暴露合理性与配置 / 认证强度（SSH / RDP / SMB / DNS / SMTP / 数据库 / VPN / 中间件）；只做非破坏性验证 | 本仓 |
| [`network-internal-review`](skills/network-internal-review/SKILL.md) | 内网分区与东西向可达性：安全域建模、防火墙 / ACL 规则、路由与远程接入、管理面、经批准的最小可达性验证 | 本仓 |
| [`network-device-config-review`](skills/network-device-config-review/SKILL.md) | 网络设备配置姿态评审（路由器 / 交换机 / 防火墙，厂商中立）：管理面 telnet / HTTP / SSHv1 / 公网暴露 / VTY ACL 与超时 / aux / TLS / USB / 密码恢复，AAA 与默认凭据 / 弱口令存储 / enable secret / 过宽特权 / 锁定 / 口令策略，路由协议认证与明文认证 / 前缀过滤 / max-prefix / 重分发过滤，DHCP snooping / DAI / BPDU guard / root guard / port-security / 未用端口 / VLAN 1 / native VLAN，SNMPv1/v2c 与默认 community / 读写 / ACL、CDP / LLDP / TFTP / finger / NTP，日志、CoPP、配置备份与固件 EOL / 陈旧；附 52 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`vpn-remote-access-review`](skills/vpn-remote-access-review/SKILL.md) | VPN 与远程接入网关姿态评审（IPsec / IKEv2、SSL VPN、WireGuard、OpenVPN 等）：管理面暴露 / MFA / 来源限制、门户 HTTPS 与 TLS 下限 / 证书、IKEv1 / aggressive mode / PSK / 弱算法 / 弱 DH、IPsec PFS 与过宽流量选择器、PPTP 与无 IPsec 的 L2TP、SSL VPN TLS 1.0，split tunnel / 客户端隔离 / 设备姿态 / 每用户 ACL / 会话与并发上限 / DNS 泄露 / Always-On，MFA / 本地与默认账号 / 锁定 / 口令策略 / 证书吊销 / SSO，固件 EOL / 陈旧 / 脆弱构建 / 客户端更新与 EOL，认证 / 管理 / 会话 / 外发日志；附 46 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`remote-desktop-review`](skills/remote-desktop-review/SKILL.md) | 远程桌面姿态评审（RDP / VNC / RDS / VDI）：RDP / VNC / 3389 暴露与 VPN 前置、NLA / MFA / 口令 / 锁定 / 默认、共享与特权账号、Restricted Admin / Credential Guard、TLS / 证书 / CredSSP、会话与空闲超时、并发、剪贴板 / 磁盘 / 打印机 / USB / 音频重定向、VDI 池隔离 / 模板 / 网关认证与 MFA / 策略漂移、登录审计 / 会话记录 / 远端转发 / 保留 / 异常告警、主机与客户端补丁；附 49 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`voip-sip-review`](skills/voip-sip-review/SKILL.md) | VoIP / SIP 部署姿态评审：SIP / 注册 / 管理面 / RTP 暴露与 SBC、TLS 下限 / 证书 / SRTP / DTLS-SRTP、注册认证 / digest MD5 / 默认凭据 / 锁定 / 泛洪防护 / 身份头信任、国际与高费率拨号 / 出站 allow-list / 通配路由 / 主叫伪造、会议与语音信箱、自动配置 / TFTP / provisioning key / 固件签名、CDR 与认证日志、设备固件生命周期；附 59 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`wireless-security-review`](skills/wireless-security-review/SKILL.md) | 无线安全评审（Wi-Fi / BLE）：安全模式（Open / WEP / WPA / WPA2 / WPA3-SAE / 802.1X）、PMF、WPS、过渡模式、访客隔离、企业 802.1X / RADIUS、BLE 配对 / GATT / 隐私；被动优先，不做去认证 / 干扰 / 伪造 AP / 离线破解；附离线 Wi-Fi / BLE 姿态检查脚本 | 本仓 |
| [`network-access-control-review`](skills/network-access-control-review/SKILL.md) | 网络准入控制（NAC）与 802.1X 姿态评审（Cisco ISE / ClearPass / FortiNAC / Forescout / PacketFence / FreeRADIUS 等）：有线 / 无线 802.1X 强制与 monitor 模式、EAP-TLS / PEAP-MSCHAPv2 / 弱 EAP / 证书校验、机器与用户认证、MAB 回退与 open-port、RADIUS / TACACS+（TLS、共享密钥、accounting、来源限制、EAP 证书、代理）、动态 VLAN / ACL / CoA、访客 / IoT / OT 分段、画像 / 无头设备 / 姿态评估 / BYOD、访客生命周期与门户、fail-open 与绕过账号、审计与监控；附 63 条姿态规则的离线检查脚本与单测 | 本仓 |

### DNS 与域名安全 DNS

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`dns-security-review`](skills/dns-security-review/SKILL.md) | DNS 与域名安全姿态评审：注册商锁与到期、委派与 glue、权威 NS 冗余、区域传送与动态更新限制、DNSSEC 签名 / DS 链 / 算法 / NSEC3 参数、递归 ACL / 验证 / RRL / 查询日志 / QNAME minimization、CAA、悬空记录与子域接管面、拆分解析卫生；只做离线只读评审，附 22 条规则的姿态检查脚本与单测 | 本仓 |

### 身份与目录服务 Identity

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`identity-ad-review`](skills/identity-ad-review/SKILL.md) | Active Directory 与混合 Entra ID：特权组、ACL 委派、GPO、Kerberos 委派、AD CS 模板、信任、认证卫生与混合同步 | 本仓 |
| [`identity-sso-review`](skills/identity-sso-review/SKILL.md) | SSO / IdP 与应用联邦：MFA 与条件访问、OAuth 客户端与重定向 URI、SAML 断言、会话与刷新令牌、SCIM 预配、同意治理 | 本仓 |
| [`oauth-scope-review`](skills/oauth-scope-review/SKILL.md) | OAuth 2.0 / OIDC 客户端与 scope 姿态评审：implicit / password 授权、redirect URI 精确匹配 / 通配 / 明文 / loopback、PKCE S256、token endpoint 认证与 client secret 存放 / 过期、access / refresh / ID token 生命周期、refresh 轮换与重用检测、DPoP / mTLS 发送方约束、scope 通配 / 管理权限 / 最小化 / offline_access 同意 / 透传、动态注册、introspection / 端点 TLS / CORS 与审计；附 34 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`pki-ca-review`](skills/pki-ca-review/SKILL.md) | 企业 PKI / CA 姿态评审（AD CS / EJBCA / Vault PKI / OpenSSL 等）：CA 层级与离线根、HSM 与密钥托管 / 导出 / 备份 / 仪式、CA 角色分离与管理面、NDES / SCEP / HTTP / EPA、模板 SAN / Subject / EKU / Enrollment Agent / 审批 / ACL / 有效期、CRL / CDP / OCSP、自动注册、证书库存、停用 CA / 轮换 / 吊销 runbook；附 58 条规则的离线姿态检查脚本与单测 | 本仓 |
| [`privileged-access-review`](skills/privileged-access-review/SKILL.md) | 特权访问管理（PAM）姿态评审（CyberArk / BeyondTrust / Delinea / Vault / Teleport / Entra PIM 等）：账号纳管覆盖（服务 / root / 域管 / 云 / SaaS / 应急 / 供应商）、保管库 HSM / 加密 / 备份 / 封存 / 高可用 / MFA / TLS / 审计、签出审批与双人审批、MFA 与窗口、口令轮换与对账、JIT / 非常驻、凭据注入、会话记录与命令审计、PAW / LAPS / SSH CA、PAM 管理员分离、第三方、复证、硬编码凭据与 API token；附 66 条姿态规则的离线检查脚本与单测 | 本仓 |

### 移动与客户端 Mobile

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`mobile-android-review`](skills/mobile-android-review/SKILL.md) | Android 应用评审：清单与导出组件、深链、Provider、WebView、网络配置、存储与备份、SDK；动态验证仅在自有设备 + 测试账号 | 本仓 |
| [`mobile-ios-review`](skills/mobile-ios-review/SKILL.md) | iOS 应用评审：Info.plist / entitlements、ATS、URL scheme 与 Universal Links、Keychain、WKWebView、本地认证、扩展与 SDK | 本仓 |
| [`client-storage-review`](skills/client-storage-review/SKILL.md) | 跨平台客户端本地存储评审：偏好 / 数据库 / 文件 / 缓存 / 密钥库 / Web 存储 / 扩展存储；敏感度与保护、备份同步与泄漏面 | 本仓 |
| [`electron-security-review`](skills/electron-security-review/SKILL.md) | Electron 桌面应用安全姿态评审：`nodeIntegration` / `contextIsolation` / `sandbox` / `webSecurity`、preload 与 IPC 暴露、导航 / 新窗口 / 权限 / DevTools / 外链、CSP 与远程内容、自定义协议、fuses / ASAR 完整性、更新验签与 Electron 支持状态；只做本地姿态导出的离线只读评审，附 31 条规则的检查脚本与单测 | 本仓 |
| [`browser-extension-review`](skills/browser-extension-review/SKILL.md) | 浏览器扩展 manifest 安全评审（Chromium MV2 / MV3、Firefox 兼容）：宽主机与可选主机权限、content script 范围 / MAIN world / all_frames、`web_accessible_resources`、`externally_connectable`、CSP、敏感权限、`cookies` / `webRequestBlocking` 叠加、`update_url` 与清单完整性；只解析本地 `manifest.json`，附 22 条规则的检查脚本与单测 | 本仓 |
| [`mdm-byod-review`](skills/mdm-byod-review/SKILL.md) | 移动设备管理（MDM）与 BYOD 姿态评审（Intune / Jamf / Workspace ONE / MobileIron 等）：注册归属与限制、work profile / iOS 监督、注册令牌、设备合规（口令 / 加密 / 越狱与 root 检测 / 最低 OS / 补丁滞后 / 威胁防护）、条件访问（合规设备 / MFA / 旧版认证阻断）、应用允许列表 / 侧载 / 受管商店、MAM（加密 / 剪贴板 / 另存为 / 备份 / 应用擦除）、工作资料隔离 / 选择性擦除 / 个人擦除限制、Wi-Fi / VPN / 证书配置、丢失 / 擦除 / 离职生命周期、管理面 MFA / RBAC / 审计与漂移告警；附 65 条姿态规则的离线检查脚本与单测 | 本仓 |

### 密码学与密钥 Crypto

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`crypto-jwt-review`](skills/crypto-jwt-review/SKILL.md) | JWT 与令牌设计评审：算法白名单与 `none`、验证顺序、`kid` / JWKS、声明校验、生命周期与撤销、存储与传输 | 本仓 |
| [`crypto-tls-review`](skills/crypto-tls-review/SKILL.md) | TLS 与证书配置评审：协议与套件、证书链与主机名、HSTS、mTLS、客户端固定、自动续期与私钥保护；含后量子迁移就绪度评审 reference | 本仓 |
| [`crypto-secrets-review`](skills/crypto-secrets-review/SKILL.md) | 密钥 / 凭据管理评审：台账、存放与访问控制、轮换与撤销、泄露面、break-glass、密码敏捷性；含 HSM / KMS / TPM 密钥硬件评审 reference | 本仓 |

### 数据库安全 Database

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`database-security-review`](skills/database-security-review/SKILL.md) | 数据库安全姿态评审（PostgreSQL / MySQL / SQL Server / MongoDB 等）：暴露面与 TLS、认证与账号、角色与最小权限、多租户隔离与行级安全（RLS）、备份加密与可恢复性、审计、特权扩展、复制链路加固；只做离线只读评审，附 18 条规则的姿态检查脚本与单测 | 本仓 |
### 中间件 Middleware

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`message-broker-review`](skills/message-broker-review/SKILL.md) | 消息中间件安全姿态评审（Kafka / RabbitMQ / Pulsar / NATS 等）：TLS / mTLS 与 listener、匿名 / guest / 默认凭据、SASL 机制、ACL / authorizer 与通配管理员、管理面 / Admin API 暴露、broker 间加密、自动建主题、审计日志、消息大小 / 保留期、多租户隔离与插件可信性；只做本地 JSON 导出的离线只读评审，附 25 条规则的姿态检查脚本与单测 | 本仓 |

### 硬件 / IoT / OT Hardware

| Skill | 说明 | 来源 |
|:---|:---|:---|
| [`hardware-firmware-review`](skills/hardware-firmware-review/SKILL.md) | 固件静态评审：镜像结构与分区、启动链与更新验签、硬编码 / 默认凭据、服务与调试口、组件清单；隔离环境分析 | 本仓 |
| [`iot-device-review`](skills/iot-device-review/SKILL.md) | IoT 系统评审：设备身份与配网、MQTT / CoAP / BLE 等协议、云绑定与租户隔离、App 侧、隐私与退役 | 本仓 |
| [`ot-network-review`](skills/ot-network-review/SKILL.md) | OT / ICS 安全优先评审：区域与通道、被动优先的资产与协议、远程访问、工程站、备份与恢复、监控与 IR；需书面授权与安全计划 | 本仓 |
| [`uefi-secure-boot-review`](skills/uefi-secure-boot-review/SKILL.md) | UEFI Secure Boot 与固件姿态评审：Secure Boot 启用 / setup mode / 自定义模式、PK / KEK / db / dbx / MOK、unsigned / audit mode、USB / 网络 / 外部启动与启动顺序锁、固件管理员与启动密码、写保护 / 签名更新 / capsule / 回滚保护 / EOL / ME 制造模式、TPM 存在 / 启用 / owned / 测量启动 / 清除 / 证明、DMA / Thunderbolt / SMRAM / SPI 保护与监控；附 37 条规则的离线姿态检查脚本与单测 | 本仓 |

## 类目扩展与后续维护

`docs/STRUCTURE.md` §2.1 原规划的 18 个目录已全部落地；此后按覆盖复盘、可执行层与参考层多批补齐。最新第 13 批新增 `privileged-access-review`（`identity` 类目）、`backup-resilience-review`（`ops` 类目）、`network-access-control-review`（`network` 类目）与 `mdm-byod-review`（`mobile` 类目），共 260 条新规则、32 个新单测：当前 **20 个类目共 71 个 skill**（11 个 Suncrow 内置快照 + 60 个本仓自研，60/60 自研 skill 均有可执行离线检查脚本与单测），`skills/` 保持扁平、不建占位目录。完整批次记录见 [`docs/UPSTREAM.md`](docs/UPSTREAM.md)。

后续新增类目或 skill 仍按「[新增一个 Skill](#新增一个-skill)」流程：先在 [`docs/STRUCTURE.md`](docs/STRUCTURE.md) §3.2 记录覆盖范围与边界（那里是一份不建目录的方向清单），落地时才创建 `skills/<name>/SKILL.md`，并同步 `README.md` 与 `README_EN.md` 的类别小节、校验器测试与各处计数。各 skill 之间的分工与边界见结构文档 §3；同一能力只在 `skills/` 里保留一个 skill，不在本仓重复造。
不设类目的方向（以武器化 payload 为主、或无 Suncrow 场景的纯防御 / 合规百科）同样见结构文档 §3.3。
上游三个仓库（A / B / C）各自的主题覆盖到哪、哪些是有意不做、哪些是候选 backlog，见 [`docs/COVERAGE.md`](docs/COVERAGE.md)。

## 安装与使用

把需要的 skill 目录复制或软链到所用 agent 的 skills 目录（例如 Codex 的 `~/.codex/skills/`、Claude Code 的 `~/.claude/skills/`），每个 skill 目录名就是安装后的 skill 名。
以下示例均在仓库根目录执行。

```powershell
# 示例：把全部 skill 链到 Codex 个人 skills 目录
Get-ChildItem .\skills -Directory | ForEach-Object {
    New-Item -ItemType Junction -Path "$HOME\.codex\skills\$($_.Name)" -Target $_.FullName
}

# 只链一个
New-Item -ItemType Junction -Path "$HOME\.codex\skills\pentest-report" `
    -Target (Resolve-Path .\skills\pentest-report).Path
```

agent 只会读取每个 skill 的 `name` 与 `description` 决定是否加载；正文与 `references/` 在命中后按需读取。所以 `description` 要写清「做什么 + 什么时候用」，必要时加一句「不适用于什么」；不要让两个 skill 抢同一类任务。

`Suncrow 内置` 快照里不少 skill 依赖 Suncrow 自带的工具 / MCP（如 `ghidra_*` 工具、`mcp__rea__*`、ScopeSentry MCP、平台级第三方代码审批门禁）；通用 agent 使用前先确认对应工具可用，并遵循 skill 内的降级与授权边界说明。建议按需安装，不要无条件挂载全部 71 个。

## 与 Suncrow 的联动

本仓是面向 Suncrow 与通用 agent 的统一 skill 库。Suncrow 主仓当前内置的 11 个 skill 已原样复制到本仓 `skills/<name>/`（快照基线：Suncrow commit `0a2b310`，2026-12-22；`skills/` 最近一次变更是 `a7a4681`，2026-12-05；30 个文件与主仓 SHA-256 及 Git blob 均 30/30 一致；`tests/test_snapshot_fidelity.py` 对 30 个文件逐字节锁定 SHA-256）。**本仓 60 个自研 skill 与 11 个内置快照合计 71 个目录 / 259 个文件当前已同步到 Suncrow 主仓 `skills/`，两侧逐文件 SHA-256 一致（最近一次同步：Suncrow commit `2202a6a2`）**；同步历史与每次批次 commit 见 [`docs/UPSTREAM.md`](docs/UPSTREAM.md) 复核日志。两边仍**没有自动同步**，后续按下面两种方式应用 / 回流。

**Suncrow 如何发现 skill（已对照主仓代码）**

- 加载器只扫描 skill 根目录下一层：含 `SKILL.md` 的子目录会被加载，根目录的顶层 `.md` 文件也会进入候选（`server/pathconfine.go` `loadSkillsConfined`）。所以本仓 `skills/` 下只放 skill 目录，不放 `README.md` 等散文件；入口与内部约定写在根 `README.md` 与 `docs/STRUCTURE.md`。
- skill 根目录优先级：环境变量 `SUNCROW_SKILL_DIR` > 配置文件 `skill_dir` > `<binary dir>/skills`（`config/config.go` `SkillDir()`）。`config.example.json` 注明相对路径按当前工作目录解析，建议写绝对路径。
- Docker Compose 默认把主仓 `./skills` 挂到容器 `/app/skills`（`docker-compose.yml`），读取宿主目录、改 skill 不需要重建镜像；`Dockerfile` 把主仓 `skills/` 打进镜像的 `/app/skills/` 作为默认内容。
- **可见性按 agent 控制**：Suncrow 只加载对该 agent 开启的 skill（`db/config.go` `AgentSkillNames` 读 `agent_skill_visibility`）；`db/db.go` 的 `builtinSkillVisibility` 只默认给 `pentest` / `worker` 播种 `api-recon`，其余 skill（含本仓自研 skill）**默认不可见**，需要在平台里按 agent 打开后才会进入该 agent 的 skill 列表与 `Skill` 工具。
- **描述预算**：系统提示里的名称索引（`agent/deferred.go` `SkillIndexBlock`）此前上限 1200 字节，对 59 个名字共占 1197 字节、只剩 3 字节余量。第 11 批把 `skillIndexMax` 提升到 **2400 字节**（Suncrow commit `55455cd8`）：按同一拼接方式（`name` + `, `）静态计算，当前 71 个名字共占 **1484 字节**，余量 **916 字节**，名称索引不再截断。但 `norma/skill`（`go.mod` 的 `replace` 目标，实测 `BaaRai/Norma v0.4.14`）生成 `Skill` 工具提示时有 `maxSkillListingChars = 8000`、`maxSkillDescChars = 500` 的预算——**此前在 42 个 skill 全部对同一 agent 可见的实测中，按字母序只有前 17 个带描述、其余退化为仅名字（仍可调用）；现为 71 个且未重测，预算只会更紧**。建议每个 agent 只开启需要的 skill；若确需在一个 agent 里展示全部描述，要在 norma 上游调大预算或精简 `description`。

**方式 A：让 Suncrow 直接指向本仓 `skills/`（联调时推荐，单一来源）**

```powershell
# 在本仓根目录执行，原生运行：只对当前进程生效；
# 等价于在 Suncrow 配置文件里写 "skill_dir": "<本仓 skills 的绝对路径>"
$env:SUNCROW_SKILL_DIR = (Resolve-Path .\skills).Path
```

Docker Compose：把主仓 `docker-compose.yml` 里 `- ./skills:/app/skills` 的挂载源换成本仓 `skills/` 的路径（相对 compose 文件目录，例如 `- ../Suncrow-OffSec-Skills/skills:/app/skills`，或用 override 文件覆盖该 volume），执行 `docker compose up -d` 重建容器生效，不需要重建镜像。

**方式 B：把本仓 `skills/` 同步回 Suncrow 主仓（发布 / Kali 部署固化）**

```powershell
# 在本仓根目录执行；目标路径按本机 Suncrow 主仓位置调整
Copy-Item -Path .\skills\* -Destination ..\Suncrow\skills -Recurse -Force
```

- 同步后在 Suncrow 主仓提交并推送。主仓 `scripts/deploy-kali.ps1` 在 Kali 主机上执行 `git fetch origin <branch>` + `git reset --hard origin/<branch>`，未提交的对已跟踪 skill 文件的修改会在下次部署时被覆盖；不想改主仓，就让 `SUNCROW_SKILL_DIR` 或 Docker 挂载指向主仓 checkout 之外的目录（方式 A）。
- `Copy-Item` 只覆盖 / 合并同名文件，不删除主仓里多余的旧文件；删除或改名 skill 时两边都要处理。

**同步约定**

- **Suncrow → 本仓（内置快照回流）**：主仓内置 skill 有改动时，把改动同步到 `skills/<name>/`，并更新 [`docs/UPSTREAM.md`](docs/UPSTREAM.md) 的快照基线 commit 与日期；署名或许可变化同步更新 [`NOTICE`](NOTICE)。
- **本仓 → Suncrow（新增 / 修订落地）**：本仓新增或修订的 skill 先在 Suncrow 联调，稳定后按方式 B 合入主仓 `skills/` 并提交。

**许可边界**：Suncrow 主仓整体以 AGPL-3.0 发布，内置快照保留其上游许可与第三方署名（AGPL-3.0 全文与 Suncrow NOTICE 副本见 [`licenses/AGPL-3.0.txt`](licenses/AGPL-3.0.txt)、[`licenses/Suncrow-NOTICE.txt`](licenses/Suncrow-NOTICE.txt)）；本仓自研内容为 Apache-2.0。详见 [`NOTICE`](NOTICE)。

## 上游 skill 的吸收与放置

第三方上游（见 [`docs/UPSTREAM.md`](docs/UPSTREAM.md)）只作参考源，不 vendor、不挂 submodule、不整库搬运。吸收进来的内容按本仓规范重写为自有 skill，直接放进 `skills/<name>/`（不建 `vendor/`、`third_party/`、`upstream/`）：

- 名字用能力名（`<域>-<能力>`，kebab-case），不带来源前缀；只有 Suncrow 专属才带 `suncrow-`；类别在 README 对应小节登记，目录仍扁平。
- 来源与许可写在正文「维护信息」并登记到 `docs/UPSTREAM.md`：复用 / 改写写 `Derived from <repo> (<license>, commit <sha>)`，只参考思路写 `Inspired by <repo> (reference only, no text copied)`。
- 许可决定做法：A（MIT）可复用但保留版权与许可；B（Apache-2.0）可复用但保留 NOTICE 与变更说明、不复制其带缺陷脚本；C 无 LICENSE 文件，**不复制任何正文**，只允许把方法论用自己的话重写。
- **Suncrow 内置快照是唯一原样复制的来源**：它们是 Suncrow 主仓自己的 `skills/`，不按第三方上游规则重写；其来源、许可与基线登记在 `docs/UPSTREAM.md` 与 `NOTICE`。
- **可执行层不复制上游脚本**：脚本一律自写并配单测，60/60 自研 skill 各带一个离线只读检查脚本（如 `kubernetes-control-plane-review/scripts/check_k8s_control_plane_posture.py`、`oauth-scope-review/scripts/check_oauth_scope_posture.py`、`api-gateway-review/scripts/check_api_gateway_posture.py`、`uefi-secure-boot-review/scripts/check_uefi_posture.py`、`service-mesh-review/scripts/check_service_mesh.py`、`virtualization-platform-review/scripts/check_virtualization_platform.py`、`network-device-config-review/scripts/check_network_device_config.py`、`vpn-remote-access-review/scripts/check_vpn_posture.py`、`pki-ca-review/scripts/check_pki_ca.py`、`git-platform-review/scripts/check_git_platform.py`、`voip-sip-review/scripts/check_voip_posture.py`、`remote-desktop-review/scripts/check_remote_desktop_posture.py`、`privileged-access-review/scripts/check_pam_posture.py`、`backup-resilience-review/scripts/check_backup_posture.py`、`network-access-control-review/scripts/check_nac_posture.py`、`mdm-byod-review/scripts/check_mdm_posture.py`、`websocket-realtime-review/scripts/check_websocket_posture.py`、`cloud-network-review/scripts/check_cloud_network_posture.py`、`vuln-triage/scripts/triage_findings.py`），只做离线只读检查，输出候选而非结论。
- 已发生的吸收与落点、逐主题覆盖与候选 backlog 见 [`docs/UPSTREAM.md`](docs/UPSTREAM.md)、方案文档 §0.4 与 [`docs/COVERAGE.md`](docs/COVERAGE.md)。

## 仓库结构

整个仓库的真实完整目录树见 [`docs/STRUCTURE.md`](docs/STRUCTURE.md) §2，规划目录状态见 §2.1，未来类目的评估框架与边界见 §3.2。顶部概览：

```text
Suncrow-OffSec-Skills/
├─ skills/        # 扁平的 skill 发现根（71 个 skill，一个目录 = 一个 skill，只放 skill 目录）
├─ templates/     # 新 skill 模板
├─ scripts/       # 仓库校验器
├─ tests/         # 校验器测试 + skill 脚本的单测
├─ docs/          # 结构、上游登记、评估方案、上游主题覆盖矩阵
├─ licenses/      # 内置快照随附的 Suncrow AGPL-3.0 全文与 NOTICE 副本
├─ assets/        # README 横幅等展示资源（banner.svg）
├─ .github/       # CI（validator + tests）
└─ README.md  README_EN.md  AGENTS.md  LICENSE  NOTICE  .gitignore  .gitattributes
```

每个 skill 内部只放需要的资源目录，不建空目录：`references/`、`scripts/`（仅验证过的脚本）、`assets/` 等。内部约定统一见 [`docs/STRUCTURE.md`](docs/STRUCTURE.md) §4.2。

## Skill 约定

与 Suncrow 原生 skill 及 [Agent Skills 开放规范](https://agentskills.io/specification) 一致，不引入私有 schema：

- **目录**：`skills/<name>/SKILL.md`；`name` = 目录名，小写 kebab-case（`a-z0-9-`），≤64 字符。
- **frontmatter**：必填 `name`、`description`；可选字段只用客户端支持的（如 `allowed-tools`、`mcps`、`metadata`）。
  类别记在 README，Suncrow 基线 / 验证状态 / 来源写进正文的「维护信息」，不放进 frontmatter。
- **description**：≤1024 字符，说明做什么、何时触发（用户会怎么说）、必要的负向边界。
- **正文**：按任务需要组织（流程、证据纪律、验证方式、参考链接），不强制固定标题结构；常驻内容放 `SKILL.md`，长的字段表 / 清单放 `references/`。
- **证据纪律**：结论必须能回溯到命令输出、字段或 `file:line`；区分「假设（待验证）」与「已确认（证据: …）」；无法核实写 `UNVERIFIED` / `UNABLE TO CITE`；不编造 ID、CVE、计数或工具输出。
- **事实基线**：Suncrow 相关命令 / 字段 / 接口对照主仓当前代码（在正文「维护信息」记录 commit 与日期）；只有真正实跑验证后才写「已实跑验证」。
- **安全**：不写未验证的安装命令；需要 `pip install` 时固定版本并优先用环境已装工具；不提交任何密钥、令牌、真实客户数据或扫描结果。
- **可执行验证路径**：自研 skill 至少给出一条可验证路径——仓库内自测过的 `scripts/` 脚本（纯离线、只读、带 `tests/` 单测，并在 `SKILL.md` 写明运行命令与输出含义）或 `references/` 中可复现的检查配方（写明依赖的工具 / 执行 skill）；只有清单、没有验证路径的新 skill 不吸收。脚本输出是启发式候选，必须人工确认。
- **上游**：第三方上游只作参考，不整库搬运、不 vendor 脚本、不挂 submodule；确需引用原文时按上游许可在文件头注明来源、commit 与许可，并在 [`NOTICE`](NOTICE) 汇总。Suncrow 内置快照原样保留，不做为满足本仓格式而改写；其来源与许可登记在 [`docs/UPSTREAM.md`](docs/UPSTREAM.md) 与 [`NOTICE`](NOTICE)。

## 新增一个 Skill

1. 确定它属于哪个类别（没有合适类别先加类别），并对照 `skills/` 现有的 71 个 skill（含 11 个 Suncrow 内置快照）查重；先看 [`docs/COVERAGE.md`](docs/COVERAGE.md) 里上游主题是否已被某个 skill 的某个维度覆盖。
2. 在 `skills/` 下新建 `skills/<kebab-name>/`，复制 [`templates/SKILL.md`](templates/SKILL.md) 为 `skills/<name>/SKILL.md` 并填写。
3. 给出可执行验证路径：能离线检查的写 `scripts/`（纯离线、只读、带 `tests/` 单测，并在 `SKILL.md` 写明运行命令）或 `references/` 可复现配方；这是准入条件（见「Skill 约定」）。
4. 在根 `README.md` 与 [`README_EN.md`](README_EN.md) 的「Skill 目录」对应类别下登记该 skill。
5. 运行校验与测试：

```powershell
python scripts/validate_skills.py
python -m unittest discover -s tests -p "test_*.py"
```

6. 在目标环境实际走通一次后，在正文「维护信息」记录验证日期与结果。
7. 要应用到 Suncrow 时，按「[与 Suncrow 的联动](#与-suncrow-的联动)」的方式 A 联调、方式 B 固化。

## 文档

- [`docs/STRUCTURE.md`](docs/STRUCTURE.md)：完整目录结构、20 个已落地类目与扩展方向、命名与内部约定、新增 skill 落点。
- [`docs/upstream-evaluation-and-absorption-plan.md`](docs/upstream-evaluation-and-absorption-plan.md)：三个上游安全 skill 仓库的评估结论、双轨定位与吸收方案（含落地状态）。
- [`docs/UPSTREAM.md`](docs/UPSTREAM.md)：上游与内置快照登记、许可与复核记录。
- [`docs/COVERAGE.md`](docs/COVERAGE.md)：上游 A / B / C 主题 ↔ 本仓 skill 的覆盖矩阵、本轮补齐、候选 backlog 与有意不做清单。
- [`NOTICE`](NOTICE)：许可范围、内置快照来源与第三方署名声明。

## License

本仓自研内容采用 Apache-2.0，见 [`LICENSE`](LICENSE)。`skills/` 下来源为 `Suncrow 内置` 的 11 个 skill 复制自 Suncrow 主仓（该仓整体以 AGPL-3.0 发布）；这些快照及其中改写自第三方（MIT / Apache-2.0 等）的部分保留原许可与署名，详见 [`NOTICE`](NOTICE)，不要再按 Apache-2.0 单独分发它们。随附的 AGPL-3.0 全文与 Suncrow NOTICE 副本在 [`licenses/AGPL-3.0.txt`](licenses/AGPL-3.0.txt)、[`licenses/Suncrow-NOTICE.txt`](licenses/Suncrow-NOTICE.txt)。
