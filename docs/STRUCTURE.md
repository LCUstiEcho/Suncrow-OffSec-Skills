# 仓库结构与类目设计

> 更新：2026-12-22
> 本文是目录结构、类目划分与新增落点的说明文档；[`README.md`](../README.md) 只保留概览与入口。

## 1. 设计原则

- **发现层保持原生扁平**：`skills/<name>/SKILL.md`，与 Suncrow 原生 skill 及 agentskills / Codex / Claude Code 的发现方式一致。
- **类目用于组织与检索，不是目录层级**：在 `README.md` 按类目分节登记；本文定义类目词表与规划。`skills/` 不因类目增加而嵌套。
- **命名以能力为准**：`<域>-<能力>`，小写 kebab-case；只有离开 Suncrow 就不成立的 skill 才带 `suncrow-` 前缀。
- **frontmatter 原生风格**：只有 `name` + `description`；类目在 README，Suncrow 基线 / 验证状态 / 来源在正文「维护信息」。
- **一个 skill 只做一类任务**：常驻指令放 `SKILL.md`，长资料放 `references/`；`scripts/`、`assets/` 仅按需创建。
- **上游只作参考源**：吸收内容按本仓规范重写成自有 skill 后直接落入本结构，不建上游目录（见 §5）。

## 2. 完整目录结构（当前已落地）

```text
Suncrow-OffSec-Skills/
├─ .github/
│  └─ workflows/
│     └─ validate.yml                       # CI：安装 PyYAML → 跑 validator → 跑 tests
├─ .gitignore
├─ AGENTS.md                                # 维护本仓的 agent 约定（原生风格、命名、证据纪律）
├─ LICENSE                                  # Apache-2.0
├─ NOTICE                                   # 项目声明 + 三个上游参考来源声明
├─ README.md                                # 按类目分节的 Skill 目录、约定、安装、上游吸收落点
├─ docs/
│  ├─ STRUCTURE.md                          # 本文：目录结构、类目设计、新增落点
│  ├─ UPSTREAM.md                           # 上游登记、吸收落点、复核日志
│  └─ upstream-evaluation-and-absorption-plan.md   # 三库评估 + 落地状态 + 历史计划
├─ scripts/
│  └─ validate_skills.py                    # 轻量校验（标准项 + secret 扫描 + 描述相似度）
├─ templates/
│  └─ SKILL.md                              # 新 skill 模板（原生风格 frontmatter）
├─ tests/
│  └─ test_validate_skills.py               # 19 个 unittest（含「仓库自身必须通过」）
└─ skills/                                  # 发现根：扁平，一个目录 = 一个 skill
   ├─ README.md                             # skill 内部目录约定
   ├─ suncrow-scan-ops/                     # [类别 ops] Suncrow 专属（唯一带 suncrow- 前缀）
   │  ├─ SKILL.md
   │  └─ references/
   │     ├─ deploy-contract.md
   │     └─ troubleshooting.md
   ├─ vuln-triage/                          # [类别 vuln] 通用，Suncrow 优先
   │  ├─ SKILL.md
   │  └─ references/
   │     ├─ suncrow-finding-model.md        # 「Suncrow 模式」数据源：FindingDTO / 枚举 / PoE / 端点
   │     └─ triage-rubric.md                # 通用判定矩阵、定级与处置映射
   ├─ pentest-report/                       # [类别 report] 通用，Suncrow 优先
   │  ├─ SKILL.md
   │  └─ references/
   │     ├─ suncrow-report-pipeline.md      # 「Suncrow 模式」：/api/report 渲染规则、导出、流量端点
   │     └─ report-structure.md             # 通用交付版式、字段映射、统计口径
   └─ llm-app-security-review/              # [类别 llm-security] 通用，与 Suncrow 无关
      ├─ SKILL.md
      └─ references/
         ├─ test-matrix.md                   # 六维度检查表（无害 canary 测试设计）
         └─ severity-report.md               # 证据分级、定级口径、报告与复测模板
```

## 3. 类目设计

### 3.1 已落地类目

| 类目 key | README 小节 | 定位 | 已落地 skill |
|:---|:---|:---|:---|
| `ops` | 运维 Ops（Suncrow 专属） | Suncrow 控制面 / 扫描节点的部署、验证、排障、回滚 | `suncrow-scan-ops` |
| `vuln` | 漏洞研判 Vuln | 证据优先的 finding 研判、去重、定级、处置 | `vuln-triage` |
| `report` | 报告 Report | 由 finding 证据生成可交付报告 | `pentest-report` |
| `llm-security` | LLM / Agent 安全 | 授权评审 LLM 应用 / Agent | `llm-app-security-review` |

### 3.2 规划类目（尚未落地 skill）

规划形态（**示例，不是已建目录，不要创建占位目录**）：

```text
skills/                                     # 始终扁平：新增只加目录，不嵌套
├─ suncrow-scan-ops/                        # 已落地 · ops
├─ vuln-triage/                             # 已落地 · vuln
├─ pentest-report/                          # 已落地 · report
├─ llm-app-security-review/                 # 已落地 · llm-security
├─ recon-*/                                 # 规划 P1 · recon         例：recon-attack-surface/
├─ web-*/                                   # 规划 P1 · web           例：web-authz-review/
├─ api-*/                                   # 规划 P1 · api           例：api-authz-review/
├─ cloud-*/                                 # 规划 P1 · cloud         例：cloud-iam-review/
├─ code-audit-*/                            # 规划 P1 · code-audit    例：code-audit-dataflow-review/
├─ supply-chain-*/                          # 规划 P1 · supply-chain  例：supply-chain-intake-review/
├─ network-*/                               # 规划 P2 · network       例：network-service-review/
├─ identity-*/                              # 规划 P2 · identity      例：identity-ad-review/
├─ mobile-*/                                # 规划 P2 · mobile        例：mobile-android-review/
├─ binary-*/                                # 规划 P2 · binary        例：binary-patch-analysis/
├─ crypto-*/                                # 规划 P2 · crypto        例：crypto-jwt-review/
└─ hardware-*/                              # 规划 P2 · hardware      例：hardware-firmware-review/
```

**P1 = 优先补（覆盖日常应用/云/供应链评审）；P2 = 补齐 OffSec 全景（移动、内网、身份、二进制、密码学、硬件），按需求排期。**

| 类目 | README 小节（落地后） | 覆盖范围 | 候选 skill 名（示例，落地前查重确认） | 优先级 | 与主仓内置 11 个 hunting skills 的关系 |
|:---|:---|:---|:---|:---:|:---|
| `recon` | 侦察 Recon | 授权范围内的资产发现、攻击面梳理、OSINT | `recon-attack-surface`、`recon-subdomain-mapping` | P1 | 主仓已有 `bbot-recon`、`api-recon`、`scopesentry`：本仓只补通用方法论或 Suncrow 侧资产流转，不重做扫描器封装 |
| `web` | Web 安全 | Web 应用授权评审：访问控制、认证会话、输入处理、上传、浏览器端逻辑、业务逻辑 | `web-authz-review`、`web-session-review`、`web-upload-review` | P1 | 主仓 `api-security` 偏 API；Web 前端 / 表单 / 会话 / 浏览器端主题可补 |
| `api` | API 安全 | REST / GraphQL / WebSocket / gRPC 的授权、认证、输入与业务逻辑评审 | `api-authz-review`、`api-auth-review`、`api-graphql-review` | P1 | 主仓已有 `api-recon`、`api-security`：先查重，只补缺的通用方法或证据化评审 |
| `cloud` | 云与云原生 | 云 IAM、存储暴露、托管服务配置、容器 / K8s 工作负载、IaC | `cloud-iam-review`、`cloud-storage-review`、`cloud-container-review`、`cloud-iac-review` | P1 | 主仓没有云类，优先补 |
| `code-audit` | 代码审计 | 白盒源码审计：数据流、危险 sink、变更评审、依赖代码 | `code-audit-dataflow-review` | P1 | 主仓已有 `codeaudit`、`third-party-code-review`：先查重，避免重复 |
| `supply-chain` | 供应链安全 | 依赖、包名、插件、模型、数据集来源与准入 | `supply-chain-intake-review`、`supply-chain-dependency-review` | P1 | 主仓 `third-party-code-review` 已有第三方代码引入门禁；本仓侧重包 / 模型 / 数据来源审计 |
| `network` | 网络与内网 | 网络服务枚举与评审、协议与 VPN、无线、内网分段与横向移动的**方法论与授权评估** | `network-service-review`、`network-internal-review` | P2 | 主仓无直接对应；不做扫描器封装（侦察交给 `bbot-recon`） |
| `identity` | 身份与目录服务 | Active Directory / Entra ID / SSO / IdP / MFA / 权限模型评审 | `identity-ad-review`、`identity-sso-review` | P2 | 主仓无直接对应；与 `web` / `api` 的认证主题划界：本类目专注企业身份与目录服务 |
| `mobile` | 移动与客户端 | Android / iOS / 桌面客户端 / 浏览器扩展 的授权评审（存储、IPC、网络、WebView、签名） | `mobile-android-review`、`mobile-ios-review`、`client-storage-review` | P2 | 主仓 `ghidra`、`rea` 可做 APK / IPA 静态分析；本类目是评审方法论，不做工具封装 |
| `binary` | 二进制与逆向 | 补丁分析、崩溃 / 样本分诊、漏洞研究与 exploitability 评估 | `binary-patch-analysis`、`binary-crash-triage` | P2 | 主仓已有 `ghidra`、`rea`、`patch-diff`、`edr-bypass-re`：先查重，只补方法论与证据化评估 |
| `crypto` | 密码学与密钥 | JWT / 令牌、TLS / 证书、密钥管理与密码学误用的评审 | `crypto-jwt-review`、`crypto-tls-review`、`crypto-secrets-review` | P2 | 主仓无直接对应；与 `web` / `api` 的认证主题互为引用，不重复写同一份检查表 |
| `hardware` | 硬件 / IoT / OT | 固件、嵌入式设备、OT / ICS 网络评审（需实验室或明确授权的环境） | `hardware-firmware-review`、`iot-device-review`、`ot-network-review` | P2 | 主仓无直接对应；高门槛、低优先级，落地前先确认授权与实验环境 |

主仓内置的 11 个 hunting skills（新增前逐项对照）：`api-recon`、`api-security`、`bbot-recon`、`codeaudit`、`edr-bypass-re`、`ghidra`、`patch-diff`、`playwright-cli`、`rea`、`scopesentry`、`third-party-code-review`。

### 3.3 收与不收

- **收**：有明确任务场景、可写清工作流与验证方式、与 Suncrow 或通用 OffSec 需求直接相关的主题。
- **不收（与主仓重复）**：与主仓 11 个 hunting skills 功能重复的。
- **不收（武器化 payload 为主）**：C2 / 红队基础设施搭建、免杀与 EDR 绕过实操、持久化、钓鱼基础设施、webshell、凭据 dump 工具链等 —— 不设类目。主仓已有 `edr-bypass-re` 等 hunting skills 覆盖相应工作流。
- **不收（纯防御 / 合规百科）**：SOC、威胁狩猎、取证 / IR、检测工程、GRC / 合规 —— 目前没有具体 Suncrow 任务场景时不设类目；将来若出现具体场景，按「新增类目」流程单独评估。
- **不收（其它）**：社工话术、物理入侵、纯理论课程 / 考试题解。
- **节奏**：每个类目先落 1–2 个，走完「查重 → 重写 → 校验 → 实跑验证」再扩展；不批量导入。`P1` 先补，`P2` 按需求排期。
- **新增类目**：在 `README.md` 的「Skill 目录」加一个类别小节，在本文件 §3 登记；类目只是组织方式，不新建目录层级。上面「不收」的方向若将来要重新考虑，必须先在本文记录理由与授权 / 合规评估。

## 4. 命名与内部结构约定

### 4.1 Skill 名称

- `skills/<name>/`，`name` = 目录名 = frontmatter `name`；小写 kebab-case（`a-z0-9-`），≤64 字符。
- 通用 skill 用 `<域>-<能力>`（域取类目 key 或更具体的主题）；不带 `upstream-`、`source-` 之类来源前缀。
- Suncrow 专属用 `suncrow-<能力>`（当前仅 `suncrow-scan-ops`）；离开 Suncrow 就不成立的才加。
- 不为类目建伞目录；不随意重命名已发布的 `name`（会破坏用户引用）。

### 4.2 Skill 内部

```text
<skill-name>/
├─ SKILL.md          # 必需：frontmatter（name + description）+ 指令正文
├─ references/       # 可选：按需加载的字段表、检查表、排错树
├─ scripts/          # 可选：验证过的可执行脚本
└─ assets/           # 可选：模板等产物
```

- 只创建需要的资源目录，不建空目录。
- 文件名小写 kebab-case；从 `SKILL.md` 用相对链接引用，路径必须真实存在。
- 常驻指令放 `SKILL.md`；长表 / 清单 / 排错树放 `references/`。
- 通用 skill 里的 Suncrow 专属资料以 `suncrow-*.md` 命名，明确是「Suncrow 模式」数据源。

### 4.3 仓库根目录

| 路径 | 作用 |
|:---|:---|
| `README.md` | 按类目分节的 Skill 目录、安装、约定、上游吸收落点 |
| `skills/` | 扁平的 skill 发现根（`skills/README.md` 说明内部约定） |
| `templates/SKILL.md` | 新 skill 模板 |
| `scripts/validate_skills.py` | 结构校验器（见 §6） |
| `tests/test_validate_skills.py` | 校验器单测（含「仓库自身必须通过」） |
| `docs/STRUCTURE.md` | 本文 |
| `docs/UPSTREAM.md` | 上游登记、吸收落点、复核日志 |
| `docs/upstream-evaluation-and-absorption-plan.md` | 上游评估与吸收方案（v2 落地版） |
| `.github/workflows/validate.yml` | CI：validator + tests |
| `LICENSE` / `NOTICE` | Apache-2.0 与第三方参考来源声明 |
| `AGENTS.md` | 维护本仓的 agent 约定 |
| `.gitignore` | 忽略缓存、本地密钥与临时文件 |

## 5. 上游吸收内容的落点

A（`Hi-FullHouse/CyberSecurity-Skills`）、B（`mukul975/Anthropic-Cybersecurity-Skills`）、C（`Pa55w0rd/secknowledge-skill`）只作参考源：不建 `vendor/`、`third_party/`、`upstream/`，不挂 submodule。

- 吸收 = 按本仓规范重写成自有 skill，直接放进 `skills/<name>/`，按类目在 README 登记。
- 来源与许可写正文「维护信息」并登记到 [`UPSTREAM.md`](UPSTREAM.md)：
  - 复用 / 改写：`Derived from <repo> (<license>, commit <sha>)`，按许可保留版权 / NOTICE / 变更说明；
  - 只参考思路：`Inspired by <repo> (reference only, no text copied)`。
- 许可分层：A（MIT）可复用但保留版权与许可、默认重写、不收 payload 文本；B（Apache-2.0）可复用但保留 NOTICE 与变更说明、不复制其带缺陷 `scripts/`；C 无 LICENSE 文件，**不复制任何正文**，只允许把方法论用自己的话重写。
- 已发生的吸收与落点见 [`UPSTREAM.md`](UPSTREAM.md) 与方案文档 §0.4。

## 6. 校验器查什么

`python scripts/validate_skills.py`（CI 同）检查：

- 每个 `skills/<dir>/SKILL.md` 存在；frontmatter 可解析；`name` 存在、等于目录名、kebab-case、≤64 字符；
- `description` 非空且 ≤1024 字符（其它客户端支持的 frontmatter 字段不限制）；
- skill 目录内**所有 Markdown**（`SKILL.md` 与 `references/*.md`）的相对链接与 `references/...` 提及都指向真实文件；
- `references/` 下的每个文件都被至少一个 skill Markdown 提及（只警告，不失败）；
- 文本文件中无常见密钥模式（AWS key、GitHub token、`sk-`、Slack token、私钥块）；
- 不同 skill 的 `description` 过于相似时报错 / 警告（路由卫生）；
- `README.md` 链接了每个 skill，且不链接不存在的 skill。
- `README.md`、`AGENTS.md`、`skills/README.md`、`docs/*.md` 中的相对链接都指向真实文件。

## 7. 新增一个 skill（落点清单）

1. **查重**：主仓 11 个 hunting skills、本仓现有 skill、上游评估结论。
2. **定类目**：已有类目或新增类目（§3）。
3. **建目录**：`skills/<kebab-name>/SKILL.md`（从 `templates/SKILL.md` 复制填写）；按需建 `references/`（或 `scripts/`、`assets/`）。
4. **登记**：在 `README.md`「Skill 目录」对应类目小节加一行；若是新类目，同时更新本文 §3 与 README 的规划 / 已落地状态。
5. **来源**：若吸收自上游，按 §5 写「维护信息」并更新 [`UPSTREAM.md`](UPSTREAM.md)。
6. **校验**：

   ```powershell
   python scripts/validate_skills.py
   python -m unittest discover -s tests -p "test_*.py"
   ```

7. **验证**：在目标环境实际走通后，在正文「维护信息」记录日期、commit 与结果；未实跑就如实写「未实跑」。

## 8. 变更结构时同步什么

- 重命名 / 删除 skill：改目录名与 `name`，更新 README 类别小节；`docs/UPSTREAM.md` 的落点列（如涉及）；重跑校验与测试。
- 增删类目：更新 README 的类别小节、本文 §3；类目变化不影响 `skills/` 扁平结构。
- 新增文档 / 脚本 / 目录：更新本文 §2 的完整目录树与 README 概览。
