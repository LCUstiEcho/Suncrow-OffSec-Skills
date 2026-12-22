# 仓库结构与类目设计

> 更新：2026-12-22
> 本文是目录结构、类目划分与新增落点的说明文档；[`README.md`](../README.md) 只保留概览、类目索引与与 Suncrow 的联动方式。

## 1. 设计原则

- **发现层保持原生扁平**：`skills/<name>/SKILL.md`，与 Suncrow 原生 skill 及 agentskills / Codex / Claude Code 的发现方式一致。
- **类目用于组织与检索，不是目录层级**：在 `README.md` 按类目分节登记；本文定义类目词表与规划。`skills/` 不因类目增加而嵌套。
- **一个库、两类来源**：面向 Suncrow 的 skill 与任何 skills 兼容 agent 可用的通用 skill 放在同一个 `skills/` 扁平根里。来源只有两类：
  - **Suncrow 内置快照（11 个）**：Suncrow 主仓 `skills/` 当前在用的内置 skill，原样复制（基线 Suncrow commit `0a2b310`，2026-12-22），保留原名、正文、脚本与参考资料；
  - **本仓自研（4 个）**：按本仓规范编写，Suncrow 只是可选的优先数据源。
- **命名以能力为准**：本仓自研 skill 用 `<域>-<能力>`，小写 kebab-case；只有离开 Suncrow 就不成立的自研 skill 才带 `suncrow-` 前缀。内置快照保留主仓原名（`ghidra`、`rea`、`codeaudit`、`scopesentry` 等），不因命名规则重命名。
- **frontmatter 原生风格**：只有 `name` + `description`（可选客户端支持的字段如 `allowed-tools`、`mcps`）；类目在 README，Suncrow 基线 / 验证状态 / 来源在正文「维护信息」。
- **一个 skill 只做一类任务**：常驻指令放 `SKILL.md`，长资料放 `references/`；`scripts/`、`assets/` 仅按需存在。
- **第三方上游只作参考源**：A / B / C 三个上游吸收的内容按本仓规范重写成自有 skill 后直接落入本结构，不建上游目录（见 §5）；**Suncrow 内置快照是唯一原样复制的来源**，不按第三方吸收规则重写。

## 2. 完整目录结构（当前已落地 · 15 个 skill）

```text
Suncrow-OffSec-Skills/
├─ .github/
│  └─ workflows/
│     └─ validate.yml                       # CI：安装 PyYAML → 跑 validator → 跑 tests
├─ .gitattributes                           # 对 4 个上游为 CRLF 的快照文件禁用换行转换，保证 Git blob 与 Suncrow 一致
├─ .gitignore
├─ AGENTS.md                                # 维护本仓的 agent 约定（原生风格、命名、证据纪律）
├─ LICENSE                                  # Apache-2.0（本仓自研内容）
├─ NOTICE                                   # 许可边界 + Suncrow 内置快照来源 + 第三方参考来源
├─ licenses/                                # 内置快照随附许可副本（原样来自 Suncrow 0a2b310）
│  ├─ AGPL-3.0.txt                          # Suncrow LICENSE 全文
│  └─ Suncrow-NOTICE.txt                    # Suncrow NOTICE 原文
├─ README.md                                # 类目索引、与 Suncrow 的联动、安装、约定、新增流程
├─ docs/
│  ├─ STRUCTURE.md                          # 本文：完整目录、类目设计、命名、新增落点
│  ├─ UPSTREAM.md                           # Suncrow 内置快照登记 + 第三方上游登记、吸收落点、复核日志
│  └─ upstream-evaluation-and-absorption-plan.md   # A/B/C 三库评估 + 落地状态 + 历史计划
├─ scripts/
│  └─ validate_skills.py                    # 校验器（结构 + 链接 + reference 使用 + secret + 描述相似度）
├─ templates/
│  └─ SKILL.md                              # 新 skill 模板（原生风格 frontmatter）
├─ tests/
│  └─ test_validate_skills.py               # 21 个 unittest（含「仓库自身必须通过」）
└─ skills/                                  # 发现根：扁平，只放 skill 目录（不放 README 等散文件）
   ├─ api-recon/                            # [recon] Suncrow 内置快照
   │  ├─ SKILL.md
   │  ├─ reference.md                       # grep 配方、config 模板、参数逆向、site_map 模板等
   │  ├─ scripts/
   │  │  ├─ build_perm_tree.py
   │  │  ├─ extract_route_map.py
   │  │  ├─ harvest_static.py
   │  │  ├─ package-lock.json               # npm 依赖清单（未复制 node_modules）
   │  │  ├─ package.json
   │  │  ├─ preload.js
   │  │  ├─ runtime_harvest.js
   │  │  └─ spider_mpa.py
   │  └─ wordlists/
   │     └─ api.txt
   ├─ api-security/                         # [api] Suncrow 内置快照
   │  └─ SKILL.md
   ├─ bbot-recon/                           # [recon] Suncrow 内置快照
   │  └─ SKILL.md
   ├─ codeaudit/                            # [code-audit] Suncrow 内置快照
   │  └─ SKILL.md
   ├─ edr-bypass-re/                        # [binary] Suncrow 内置快照
   │  └─ SKILL.md
   ├─ ghidra/                               # [binary] Suncrow 内置快照
   │  └─ SKILL.md
   ├─ llm-app-security-review/              # [llm-security] 本仓自研，通用
   │  ├─ SKILL.md
   │  └─ references/
   │     ├─ test-matrix.md                  # 六维度检查表（无害 canary 测试设计）
   │     └─ severity-report.md              # 证据分级、定级口径、报告与复测模板
   ├─ patch-diff/                           # [binary] Suncrow 内置快照
   │  └─ SKILL.md
   ├─ pentest-report/                       # [report] 本仓自研，通用，Suncrow 优先
   │  ├─ SKILL.md
   │  └─ references/
   │     ├─ suncrow-report-pipeline.md      # 「Suncrow 模式」：/api/report 渲染规则、导出、流量端点
   │     └─ report-structure.md             # 通用交付版式、字段映射、统计口径
   ├─ playwright-cli/                       # [web] Suncrow 内置快照
   │  ├─ SKILL.md
   │  └─ references/
   │     ├─ element-attributes.md
   │     ├─ playwright-tests.md
   │     ├─ request-mocking.md
   │     ├─ running-code.md
   │     ├─ session-management.md
   │     ├─ storage-state.md
   │     ├─ test-generation.md
   │     ├─ tracing.md
   │     └─ video-recording.md
   ├─ rea/                                  # [binary] Suncrow 内置快照
   │  └─ SKILL.md
   ├─ scopesentry/                          # [ops] Suncrow 内置快照
   │  └─ SKILL.md
   ├─ suncrow-scan-ops/                     # [ops] 本仓自研，Suncrow 专属（唯一带 suncrow- 前缀）
   │  ├─ SKILL.md
   │  └─ references/
   │     ├─ deploy-contract.md
   │     └─ troubleshooting.md
   ├─ third-party-code-review/              # [supply-chain] Suncrow 内置快照
   │  └─ SKILL.md
   └─ vuln-triage/                          # [vuln] 本仓自研，通用，Suncrow 优先
      ├─ SKILL.md
      └─ references/
         ├─ suncrow-finding-model.md        # 「Suncrow 模式」数据源：FindingDTO / 枚举 / PoE / 端点
         └─ triage-rubric.md                # 通用判定矩阵、定级与处置映射
```

说明：

- `skills/` 下只有 15 个 skill 目录（11 个 Suncrow 内置快照 + 4 个本仓自研），**没有 `skills/README.md`**：Suncrow 的加载器会读取 skill 根目录下的顶层 `.md` 文件作为候选（`server/pathconfine.go` `loadSkillsConfined`），因此本目录要保持干净，才能把本仓 `skills/` 直接当作 `SUNCROW_SKILL_DIR` 使用。
- 本节是**当前落地的真实目录树**；按类目分组、并把 6 个规划类目与 3 个自研 backlog 方向一起画出来的完整蓝图见 §3.2。
- 内置快照目录内部保留主仓原样（例如 `api-recon` 的单数 `reference.md`、`scripts/`、`wordlists/` 与 `playwright-cli/references/` 的 9 篇文档）；不为迎合本仓自研约定而改动。
- 快照保真：11 个目录 / 30 个文件与 Suncrow `0a2b310` 逐文件 SHA-256 一致，暂存后的 Git blob 哈希也 30/30 一致；`.gitattributes` 对上游以 CRLF 存储的 4 个文件（`api-recon/reference.md` 与 3 个 scripts 文件）禁用换行转换，避免 Windows 的 `core.autocrlf` 改写快照。

## 3. 类目设计

### 3.1 已落地类目（10 个）

| 类目 key | README 小节 | 定位 | 已落地 skill（来源） |
|:---|:---|:---|:---|
| `ops` | 运维 Ops | 扫描平台运维（ScopeSentry MCP）+ Suncrow 控制面 / 扫描节点的部署、验证、排障、回滚 | `scopesentry`（内置快照）、`suncrow-scan-ops`（本仓，Suncrow 专属） |
| `recon` | 侦察 Recon | 授权范围内的资产发现、API 端点与攻击面梳理 | `api-recon`（内置快照）、`bbot-recon`（内置快照） |
| `vuln` | 漏洞研判 Vuln | 证据优先的 finding 研判、去重、定级、处置 | `vuln-triage`（本仓） |
| `report` | 报告 Report | 由 finding 证据生成可交付报告 | `pentest-report`（本仓） |
| `web` | Web 安全 | Web 测试的浏览器自动化操作层（目前只有工具层，缺通用授权评审方法论） | `playwright-cli`（内置快照） |
| `api` | API 安全 | REST / GraphQL / WebSocket / SOAP 的授权、认证、输入与业务逻辑攻防测试 | `api-security`（内置快照） |
| `code-audit` | 代码审计 Code Audit | 白盒源码审计：可控输入正向追踪到危险 sink、对抗性验证、PoC 与影响 | `codeaudit`（内置快照） |
| `supply-chain` | 供应链安全 Supply Chain | 第三方代码 / 依赖 / 脚本引入前的审批门禁、预审与哈希黑名单 | `third-party-code-review`（内置快照） |
| `binary` | 二进制与逆向 Binary | 二进制静态逆向、补丁 diff 恢复漏洞、EDR 遥测分析与对策评估 | `ghidra`、`rea`、`patch-diff`、`edr-bypass-re`（均为内置快照） |
| `llm-security` | LLM / Agent 安全 | 授权评审 LLM 应用 / Agent | `llm-app-security-review`（本仓） |

### 3.2 目录蓝图：已落地类目 + 规划类目（类目视图）

下面按类目把**已落地 skill 与规划中的候选**放在同一张目录蓝图里，方便看全 16 个类目的落点与后续新增方向。
注意：**这是文档里的类目视图，不是真实目录层级**。实际 `skills/` 始终扁平（所有 skill 直接是 `skills/<name>/`），
不要创建类目目录，也不要创建占位目录；带 `[规划]` 的条目只是候选名示例，落地时才创建 `skills/<name>/SKILL.md`。

```text
skills/                                        # 实际发现根：始终扁平（下面按类目分组仅用于展示）
│
├─ [ops] 运维 Ops                             # 已落地 2 · 本仓 1 + 内置 1
│  ├─ scopesentry/                            # 已落地 · Suncrow 内置快照（ScopeSentry MCP）
│  └─ suncrow-scan-ops/                       # 已落地 · 本仓自研，Suncrow 专属
│
├─ [recon] 侦察 Recon                         # 已落地 2 · 均为内置快照
│  ├─ api-recon/                              # 已落地 · Suncrow 内置快照
│  ├─ bbot-recon/                             # 已落地 · Suncrow 内置快照
│  └─ recon-asset-intake/                     # [规划 P2] Suncrow 侧资产流转；先查重
│
├─ [vuln] 漏洞研判 Vuln                      # 已落地 1 · 本仓自研
│  └─ vuln-triage/                            # 已落地 · 本仓自研，通用，Suncrow 优先
│
├─ [report] 报告 Report                       # 已落地 1 · 本仓自研
│  └─ pentest-report/                         # 已落地 · 本仓自研，通用，Suncrow 优先
│
├─ [web] Web 安全                             # 已落地 1 · 内置快照（工具层）
│  ├─ playwright-cli/                         # 已落地 · Suncrow 内置快照（浏览器自动化）
│  └─ web-authz-review/                       # [规划 P1] 补通用 Web 授权评审方法论
│
├─ [api] API 安全                             # 已落地 1 · 内置快照
│  └─ api-security/                           # 已落地 · Suncrow 内置快照（api-recon 的测试对手盘）
│
├─ [code-audit] 代码审计 Code Audit           # 已落地 1 · 内置快照
│  └─ codeaudit/                              # 已落地 · Suncrow 内置快照
│
├─ [supply-chain] 供应链安全 Supply Chain     # 已落地 1 · 内置快照
│  ├─ third-party-code-review/                # 已落地 · Suncrow 内置快照（代码引入门禁）
│  └─ supply-chain-intake-review/             # [规划 P1] 包 / 模型 / 数据来源审计
│
├─ [binary] 二进制与逆向 Binary               # 已落地 4 · 均为内置快照
│  ├─ ghidra/                                 # 已落地 · Suncrow 内置快照（Ghidra sidecar）
│  ├─ rea/                                    # 已落地 · Suncrow 内置快照（rea MCP）
│  ├─ patch-diff/                             # 已落地 · Suncrow 内置快照
│  └─ edr-bypass-re/                          # 已落地 · Suncrow 内置快照（授权边界见正文）
│
├─ [llm-security] LLM / Agent 安全             # 已落地 1 · 本仓自研
│  └─ llm-app-security-review/                # 已落地 · 本仓自研，通用
│
├─ [cloud] 云与云原生                         # 规划 P1 · 尚无 skill
│  ├─ cloud-iam-review/                       # [规划 P1]
│  ├─ cloud-storage-review/                   # [规划 P1]
│  ├─ cloud-container-review/                 # [规划 P1]
│  └─ cloud-iac-review/                       # [规划 P1]
│
├─ [network] 网络与内网                       # 规划 P2 · 尚无 skill
│  ├─ network-service-review/                 # [规划 P2]
│  └─ network-internal-review/                # [规划 P2]
│
├─ [identity] 身份与目录服务                  # 规划 P2 · 尚无 skill
│  ├─ identity-ad-review/                     # [规划 P2]
│  └─ identity-sso-review/                    # [规划 P2]
│
├─ [mobile] 移动与客户端                      # 规划 P2 · 尚无 skill
│  ├─ mobile-android-review/                  # [规划 P2]
│  ├─ mobile-ios-review/                      # [规划 P2]
│  └─ client-storage-review/                  # [规划 P2]
│
├─ [crypto] 密码学与密钥                      # 规划 P2 · 尚无 skill
│  ├─ crypto-jwt-review/                      # [规划 P2]
│  ├─ crypto-tls-review/                      # [规划 P2]
│  └─ crypto-secrets-review/                  # [规划 P2]
│
└─ [hardware] 硬件 / IoT / OT                 # 规划 P2 · 尚无 skill
   ├─ hardware-firmware-review/               # [规划 P2]
   ├─ iot-device-review/                      # [规划 P2]
   └─ ot-network-review/                      # [规划 P2]
```

说明：已落地 10 个类目（15 个 skill：11 个 Suncrow 内置快照 + 4 个本仓自研），规划中 6 个类目（`cloud`、`network`、`identity`、`mobile`、`crypto`、`hardware`）；另有 3 个「已有快照、仍缺方法论」的自研 backlog（`recon-asset-intake`、`web-authz-review`、`supply-chain-intake-review`）挂在对应类目下。`api` / `code-audit` / `binary` 现有内置快照已覆盖主要流程，暂不预设自研补充方向。类目详细覆盖范围与边界见下表 A / B。

**A. 尚无任何 skill 的类目（6 个）**

| 类目 | README 小节（落地后） | 覆盖范围 | 候选 skill 名（示例，落地前查重确认） | 优先级 | 与现有 skill 的关系 |
|:---|:---|:---|:---|:---:|:---|
| `cloud` | 云与云原生 | 云 IAM、存储暴露、托管服务配置、容器 / K8s 工作负载、IaC | `cloud-iam-review`、`cloud-storage-review`、`cloud-container-review`、`cloud-iac-review` | P1 | 本仓完全空白，优先补 |
| `network` | 网络与内网 | 网络服务枚举与评审、协议与 VPN、无线、内网分段与横向移动的**方法论与授权评估** | `network-service-review`、`network-internal-review` | P2 | 侦察做广度交给 `bbot-recon`；本类目不做扫描器封装 |
| `identity` | 身份与目录服务 | Active Directory / Entra ID / SSO / IdP / MFA / 权限模型评审 | `identity-ad-review`、`identity-sso-review` | P2 | 与 `web` / `api` 的认证主题划界：本类目专注企业身份与目录服务 |
| `mobile` | 移动与客户端 | Android / iOS / 桌面客户端 / 浏览器扩展 的授权评审（存储、IPC、网络、WebView、签名） | `mobile-android-review`、`mobile-ios-review`、`client-storage-review` | P2 | `ghidra` / `rea` 可做 APK / IPA 静态分析；本类目是评审方法论，不做工具封装 |
| `crypto` | 密码学与密钥 | JWT / 令牌、TLS / 证书、密钥管理与密码学误用的评审 | `crypto-jwt-review`、`crypto-tls-review`、`crypto-secrets-review` | P2 | 与 `web` / `api` 的认证主题互为引用，不重复写同一份检查表 |
| `hardware` | 硬件 / IoT / OT | 固件、嵌入式设备、OT / ICS 网络评审（需实验室或明确授权的环境） | `hardware-firmware-review`、`iot-device-review`、`ot-network-review` | P2 | 高门槛、低优先级，落地前先确认授权与实验环境 |

**B. 已有内置快照、但仍值得补的本仓自研方向（backlog，先查重）**

| 方向 | 候选 skill 名（示例） | 已有内置快照 | 缺口与边界 |
|:---|:---|:---|:---|
| recon | `recon-asset-intake` | `api-recon`、`bbot-recon`、`scopesentry` | 内置快照覆盖端点发现与 bbot 扫描；缺「侦察结果规范化后导入任务 / 资产面」的 Suncrow 侧流转方法 |
| web | `web-authz-review` | `playwright-cli`（仅浏览器操作层） | 缺访问控制、会话、输入处理、上传、浏览器端逻辑、业务逻辑的通用授权评审方法论 |
| supply-chain | `supply-chain-intake-review` | `third-party-code-review`（第三方代码引入门禁） | 缺包名所有权、版本固定、模型 / 数据集来源与许可审计的通用清单 |
| api / code-audit / binary | 暂不预设 | `api-security`、`codeaudit`、`ghidra`、`rea`、`patch-diff`、`edr-bypass-re` | 现有内置快照已覆盖主要流程；除非出现明确场景与证据化补充，不重复造 |

`recon` / `web` / `api` / `code-audit` / `supply-chain` / `binary` 6 个类目已由内置快照落地；`ops` / `vuln` / `report` / `llm-security` 由本仓自研（`ops` 另有内置 `scopesentry`）。候选名只是方向示例；`skills/` 保持扁平、不建占位目录。同一能力只保留一个 skill。

### 3.3 收与不收

- **收**：有明确任务场景、可写清工作流与验证方式、与 Suncrow 或通用 OffSec 需求直接相关的主题。
- **收（内置快照）**：Suncrow 主仓 `skills/` 已有的内置 skill，整目录同步进来，不算新增自研 skill。
- **不收（与现有重复）**：与 `skills/` 现有 15 个 skill（11 个内置快照 + 4 个自研）功能重复的方向；重复时先复用或改进现有 skill，不再起新名。
- **不收（新增武器化 payload 为主）**：本仓不再新增 C2 / 红队基础设施搭建、持久化、钓鱼基础设施、webshell、凭据 dump 工具链等以攻击实操 payload 为主的自研 skill —— 不设此类目。主仓已内置的 `edr-bypass-re` 作为原样快照保留，其正文自带授权边界与隔离实验要求；它的存在不改变本仓「不新增武器化 payload」的收录原则。
- **不收（纯防御 / 合规百科）**：SOC、威胁狩猎、取证 / IR、检测工程、GRC / 合规 —— 目前没有具体 Suncrow 任务场景时不设类目；将来若出现具体场景，按「新增类目」流程单独评估。
- **不收（其它）**：社工话术、物理入侵、纯理论课程 / 考试题解。
- **节奏**：第三方吸收与自研仍每次 1–2 个，走完「查重 → 重写 → 校验 → 实跑验证」再扩展；内置快照按主仓变更整目录同步，不按这个节奏拆开导入。
- **新增类目**：在 `README.md` 的「Skill 目录」加一个类别小节，在本文件 §3 登记；类目只是组织方式，不新建目录层级。上面「不收」的方向若将来要重新考虑，必须先在本文记录理由与授权 / 合规评估。

## 4. 命名与内部结构约定

### 4.1 Skill 名称

- `skills/<name>/`，`name` = 目录名 = frontmatter `name`；小写 kebab-case（`a-z0-9-`），≤64 字符。
- 本仓自研通用 skill 用 `<域>-<能力>`（域取类目 key 或更具体的主题）；不带 `upstream-`、`source-` 之类来源前缀。
- 本仓自研 Suncrow 专属 skill 用 `suncrow-<能力>`（当前仅 `suncrow-scan-ops`）；离开 Suncrow 就不成立的才加。
- Suncrow 内置快照保留主仓原名（`api-recon`、`api-security`、`bbot-recon`、`codeaudit`、`edr-bypass-re`、`ghidra`、`patch-diff`、`playwright-cli`、`rea`、`scopesentry`、`third-party-code-review`），不重命名。
- 不为类目建伞目录；不随意重命名已发布的 `name`（会破坏 Suncrow 与用户引用）。

### 4.2 Skill 内部

```text
<skill-name>/
├─ SKILL.md          # 必需：frontmatter（name + description）+ 指令正文
├─ references/       # 可选：按需加载的字段表、检查表、排错树
├─ scripts/          # 可选：可执行脚本（自研 skill 只放验证过的）
└─ assets/           # 可选：模板等产物
```

- 只创建需要的资源目录，不建空目录。
- 自研 skill 文件名用小写 kebab-case；从 `SKILL.md` 用相对链接引用，路径必须真实存在。
- 常驻指令放 `SKILL.md`；长表 / 清单 / 排错树放 `references/`。
- 通用自研 skill 里的 Suncrow 专属资料以 `suncrow-*.md` 命名，明确是「Suncrow 模式」数据源。
- Suncrow 内置快照保留主仓原样布局，允许出现本仓自研约定之外的结构：单数 `reference.md`（`api-recon`）、`scripts/` 里的 `package.json` / `package-lock.json`、`wordlists/` 等；不强制迁移到 `references/`。

### 4.3 仓库根目录

| 路径 | 作用 |
|:---|:---|
| `README.md` | 类目索引、与 Suncrow 的联动、安装、约定、上游吸收落点 |
| `skills/` | 扁平的 skill 发现根，只放 skill 目录（不含 README 等散文件）；可直接作为 `SUNCROW_SKILL_DIR` |
| `templates/SKILL.md` | 新 skill 模板 |
| `scripts/validate_skills.py` | 结构校验器（见 §6） |
| `tests/test_validate_skills.py` | 校验器单测（含「仓库自身必须通过」） |
| `docs/STRUCTURE.md` | 本文 |
| `docs/UPSTREAM.md` | Suncrow 内置快照登记 + 第三方上游登记、吸收落点、复核日志 |
| `docs/upstream-evaluation-and-absorption-plan.md` | A/B/C 上游评估与吸收方案（v2 落地版） |
| `.github/workflows/validate.yml` | CI：validator + tests |
| `LICENSE` / `NOTICE` | Apache-2.0（本仓自研内容）、许可边界、内置快照来源与第三方参考声明 |
| `licenses/` | 内置快照随附的 Suncrow `LICENSE`（AGPL-3.0 全文）与 `NOTICE` 原样副本 |
| `AGENTS.md` | 维护本仓的 agent 约定 |
| `.gitignore` | 忽略缓存、本地密钥与临时文件 |
| `.gitattributes` | 对 4 个上游为 CRLF 的 Suncrow 快照文件禁用换行转换，保证 Git blob 与主仓一致 |

## 5. 上游与快照内容的落点

**第三方上游** A（`Hi-FullHouse/CyberSecurity-Skills`）、B（`mukul975/Anthropic-Cybersecurity-Skills`）、C（`Pa55w0rd/secknowledge-skill`）只作参考源：不建 `vendor/`、`third_party/`、`upstream/`，不挂 submodule。

- 吸收 = 按本仓规范重写成自有 skill，直接放进 `skills/<name>/`，按类目在 README 登记。
- 来源与许可写正文「维护信息」并登记到 [`UPSTREAM.md`](UPSTREAM.md)：
  - 复用 / 改写：`Derived from <repo> (<license>, commit <sha>)`，按许可保留版权 / NOTICE / 变更说明；
  - 只参考思路：`Inspired by <repo> (reference only, no text copied)`。
- 许可分层：A（MIT）可复用但保留版权与许可、默认重写、不收 payload 文本；B（Apache-2.0）可复用但保留 NOTICE 与变更说明、不复制其带缺陷 `scripts/`；C 无 LICENSE 文件，**不复制任何正文**，只允许把方法论用自己的话重写。
- 已发生的吸收与落点见 [`UPSTREAM.md`](UPSTREAM.md) 与方案文档 §0.4。

**Suncrow 内置快照**（11 个）是唯一原样复制的内容，直接位于 `skills/<name>/`，不建 `vendor/` 等目录；来源、commit、复制日期与许可登记在 [`UPSTREAM.md`](UPSTREAM.md) §1 与 [`NOTICE`](../NOTICE)。同步方式见 §9 与 README「与 Suncrow 的联动」。

## 6. 校验器查什么

`python scripts/validate_skills.py`（CI 同）检查：

- 每个 `skills/<dir>/SKILL.md` 存在；frontmatter 可解析；`name` 存在、等于目录名、kebab-case、≤64 字符；
- `description` 非空且 ≤1024 字符（其它客户端支持的 frontmatter 字段不限制）；
- skill 目录内**所有 Markdown** 的相对链接（代码块与行内代码里的示例输出不算链接）与 `references/...` 提及都指向真实文件；
- `references/` 下的每个文件都被至少一个 skill Markdown 提及（只警告，不失败）；
- 文本文件中无常见密钥模式（AWS key、GitHub token、`sk-`、Slack token、私钥块）；
- 不同 skill 的 `description` 过于相似时报错 / 警告（路由卫生）；
- `README.md` 链接了每个 skill，且不链接不存在的 skill；
- `README.md`、`AGENTS.md`、`docs/*.md` 中的相对链接都指向真实文件。

## 7. 新增一个 skill（落点清单）

1. **查重**：`skills/` 现有 15 个 skill（含 11 个 Suncrow 内置快照）、本仓自研 skill、第三方上游评估结论。
2. **定类目**：已有类目或新增类目（§3）。
3. **建目录**：`skills/<kebab-name>/SKILL.md`（从 `templates/SKILL.md` 复制填写）；按需建 `references/`（或 `scripts/`、`assets/`）。
4. **登记**：在 `README.md`「Skill 目录」对应类别小节加一行并标来源 `本仓`；若是新类目，同时更新本文 §3 与 README 的规划 / 已落地状态。
5. **来源**：若吸收自第三方上游，按 §5 写「维护信息」并更新 [`UPSTREAM.md`](UPSTREAM.md) 与 [`NOTICE`](../NOTICE)。
6. **校验**：

   ```powershell
   python scripts/validate_skills.py
   python -m unittest discover -s tests -p "test_*.py"
   ```

7. **验证**：在目标环境实际走通后，在正文「维护信息」记录日期、commit 与结果；未实跑就如实写「未实跑」。
8. **应用到 Suncrow**：按 README「与 Suncrow 的联动」方式 A 联调、方式 B 固化。

## 8. 变更结构时同步什么

- 重命名 / 删除 skill：改目录名与 `name`；同步 README 类别小节、`docs/UPSTREAM.md` 落点（如涉及）、Suncrow 侧（如已应用）；重跑校验与测试。
- 增删类目：更新 README 的类别小节、本文 §3；类目变化不影响 `skills/` 扁平结构。
- 新增文档 / 脚本 / 目录：更新本文 §2 的完整目录树与 README 概览；测试数量变化同步本文 §2 的注释。
- 同步 Suncrow 内置快照：整目录同步（含脚本 / 参考资料 / 词表），更新 `docs/UPSTREAM.md` §1 的 commit 与日期，必要时更新 `NOTICE`，并重跑校验与测试。
- 本仓新增或修订 skill 并应用到 Suncrow：README「与 Suncrow 的联动」给出方式 A（挂载 / `SUNCROW_SKILL_DIR`）与方式 B（同步回主仓并提交）；两边都改时保持内容一致，部署脚本会 `git reset --hard origin/<branch>`。

## 9. 与 Suncrow 的联动（摘要）

- **加载方式**（已对照 Suncrow 主仓 `0a2b310`）：`server/pathconfine.go` `loadSkillsConfined` 扫描 skill 根目录一层——含 `SKILL.md` 的子目录与顶层 `.md` 文件；`config/config.go` `SkillDir()` 的优先级为 `SUNCROW_SKILL_DIR` > 配置 `skill_dir` > `<binary dir>/skills`；Docker Compose 默认挂载 `./skills:/app/skills`，`Dockerfile` 将 `skills/` 打进镜像 `/app/skills/`。
- **应用方式**：方式 A 让 Suncrow 直接指向本仓 `skills/`（环境变量或 Compose 挂载源），适合联调、保持单一来源；方式 B 把本仓 `skills/*` 同步回 Suncrow 主仓 `skills/` 并提交，适合发布与 Kali 部署固化。
- **边界**：当前两边没有自动同步；主仓 `scripts/deploy-kali.ps1` 会 `git reset --hard origin/<branch>`，未提交的对已跟踪文件的修改会在部署时被覆盖。内置快照来自 AGPL-3.0 的 Suncrow 主仓，保留原许可与署名；本仓自研内容 Apache-2.0。详见 README「与 Suncrow 的联动」与 `NOTICE`。
