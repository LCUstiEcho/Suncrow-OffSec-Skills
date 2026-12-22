# Suncrow-OffSec-Skills

OffSec skills for Suncrow and every skills-compatible agent.

面向 [Suncrow](https://github.com/LCUstiEcho/Suncrow) 与通用 agent（Codex CLI、Claude Code、Cursor 等）的安全技能库。
命名以能力为准：只有离开 Suncrow 就不成立的 skill 才带 `suncrow-` 前缀（目前只有 `suncrow-scan-ops`）；
其余 skill 通用，检测到 Suncrow 时优先使用它的接口与字段，否则使用通用输入（导出的 JSON / CSV / 文本）。
格式向 Suncrow 原生 skill 看齐：`skills/<name>/SKILL.md`，frontmatter 只写 `name` + `description`。

## Skill 目录

`skills/` 保持扁平（一个目录 = 一个 skill，`skills/<name>/SKILL.md`），与 Suncrow 原生 skill 及主流客户端的发现方式一致；类别在这里分节维护。

### 运维 Ops（Suncrow 专属）

| Skill | 说明 |
|:---|:---|
| [`suncrow-scan-ops`](skills/suncrow-scan-ops/SKILL.md) | Suncrow 控制面与本地扫描节点的部署、验证、排障、回滚（operator 的 Kali 主机） |

### 漏洞研判 Vuln

| Skill | 说明 |
|:---|:---|
| [`vuln-triage`](skills/vuln-triage/SKILL.md) | 证据优先的 finding 研判：去重、证据强度、定级与处置；Suncrow 只读 MCP/REST 优先，通用 findings JSON/CSV 亦可 |

### 报告 Report

| Skill | 说明 |
|:---|:---|
| [`pentest-report`](skills/pentest-report/SKILL.md) | 由 finding 证据生成可交付的 Markdown 报告：Suncrow 原生 `/api/report` 与导出优先，通用 findings 亦可 |

### LLM / Agent 安全

| Skill | 说明 |
|:---|:---|
| [`llm-app-security-review`](skills/llm-app-security-review/SKILL.md) | 授权评审 LLM 应用 / Agent：提示注入、RAG 与记忆、工具/MCP 权限、数据泄露、供应链、成本滥用、人工审批 |

### 规划中类目（尚未落地 skill）

| 类目 | 覆盖范围 | 候选 skill（示例，落地前查重并确认命名） | 优先级 |
|:---|:---|:---|:---:|
| `recon` 侦察 | 授权范围内的资产发现与攻击面梳理 | `recon-attack-surface` | P1 |
| `web` Web 安全 | Web 授权评审：访问控制、会话、输入、上传、浏览器端逻辑 | `web-authz-review` | P1 |
| `api` API 安全 | REST / GraphQL / WebSocket / gRPC 的授权、认证与输入评审 | `api-authz-review` | P1 |
| `cloud` 云与云原生 | 云 IAM、存储暴露、托管服务、容器 / K8s、IaC | `cloud-iam-review`、`cloud-container-review` | P1 |
| `code-audit` 代码审计 | 白盒数据流、危险 sink、变更评审 | `code-audit-dataflow-review` | P1 |
| `supply-chain` 供应链 | 依赖、包名、插件、模型与数据集来源 | `supply-chain-intake-review` | P1 |
| `network` 网络与内网 | 网络服务、协议、VPN、无线、内网分段的授权评审方法论 | `network-service-review` | P2 |
| `identity` 身份与目录服务 | Active Directory / Entra ID / SSO / MFA / 权限模型 | `identity-ad-review` | P2 |
| `mobile` 移动与客户端 | Android / iOS / 桌面客户端 / 浏览器扩展 | `mobile-android-review` | P2 |
| `binary` 二进制与逆向 | 补丁分析、崩溃分诊、漏洞研究（与主仓 `ghidra` / `rea` / `patch-diff` 查重） | `binary-patch-analysis` | P2 |
| `crypto` 密码学与密钥 | JWT / TLS / 证书 / 密钥管理评审 | `crypto-jwt-review` | P2 |
| `hardware` 硬件 / IoT / OT | 固件、嵌入式设备、OT 网络评审（需实验室或明确授权） | `hardware-firmware-review` | P2 |

候选名只是方向示例；`skills/` 保持扁平、不建占位目录。各类目的设计、与主仓内置 11 个 hunting skills 的查重结论见 [`docs/STRUCTURE.md`](docs/STRUCTURE.md)；重复的方向只在主仓维护，不在本仓重复造。
不设类目的方向（C2 / 免杀 / 持久化 / 钓鱼基础设施等武器化 payload，以及没有 Suncrow 场景的纯防御 / 合规百科）同样见结构文档 §3.3。

### 上游吸收的 skill 怎么放

上游只作参考源。吸收进来的内容按本仓规范重写为自有 skill，直接放进 `skills/<name>/`（不建 `vendor/`、`third_party/`、`upstream/`，不挂 submodule）：

- 名字用能力名（`<域>-<能力>`，kebab-case），不带来源前缀；只有 Suncrow 专属才带 `suncrow-`；类别在 README 对应小节登记，目录仍扁平。
- 来源与许可写在正文「维护信息」并登记到 `docs/UPSTREAM.md`：复用 / 改写写 `Derived from <repo> (<license>, commit <sha>)`，只参考思路写 `Inspired by <repo> (reference only, no text copied)`。
- 许可决定做法：A（MIT）可复用但保留版权与许可；B（Apache-2.0）可复用但保留 NOTICE 与变更说明、不复制其带缺陷脚本；C 无 LICENSE 文件，**不复制任何正文**，只允许把方法论用自己的话重写。
- 已发生的吸收与落点见 [`docs/UPSTREAM.md`](docs/UPSTREAM.md) 与方案文档 §0.4。

## 仓库结构

完整目录树、规划类目、命名与内部约定见 [`docs/STRUCTURE.md`](docs/STRUCTURE.md)。顶部概览：

```text
Suncrow-OffSec-Skills/
├─ skills/        # 扁平的 skill 发现根（一个目录 = 一个 skill）
├─ templates/     # 新 skill 模板
├─ scripts/       # 仓库校验器
├─ tests/         # 校验器测试
├─ docs/          # 结构、上游登记、评估方案
├─ .github/       # CI（validator + tests）
└─ README.md  AGENTS.md  LICENSE  NOTICE  .gitignore
```

每个 skill 内部只放需要的资源目录，不建空目录：`references/`、`scripts/`（仅验证过的脚本）、`assets/`。

## 安装与使用

把需要的 skill 目录复制或软链到所用 agent 的 skills 目录（例如 Codex 的 `~/.codex/skills/`、Claude Code 的 `~/.claude/skills/`），每个 skill 目录名就是安装后的 skill 名。

```powershell
# 示例：把全部 skill 链到 Codex 个人 skills 目录
Get-ChildItem .\skills -Directory | ForEach-Object {
    New-Item -ItemType Junction -Path "$HOME\.codex\skills\$($_.Name)" -Target $_.FullName
}

# 只链一个
New-Item -ItemType Junction -Path "$HOME\.codex\skills\pentest-report" `
    -Target "D:\LC-CodeStudio\Suncrow-OffSec-Skills\skills\pentest-report"
```

agent 只会读取每个 skill 的 `name` 与 `description` 决定是否加载；正文与 `references/` 在命中后按需读取。
所以 `description` 要写清「做什么 + 什么时候用」，必要时加一句「不适用于什么」；不要让两个 skill 抢同一类任务。

## Skill 约定

与 Suncrow 原生 skill 一致，不引入私有 schema：

- **目录**：`skills/<name>/SKILL.md`；`name` = 目录名，小写 kebab-case（`a-z0-9-`），≤64 字符。
- **frontmatter**：必填 `name`、`description`；可选字段只用客户端支持的（如 `allowed-tools`、`mcps`、`metadata`）。
  类别记在 README，Suncrow 基线 / 验证状态 / 来源写进正文的「维护信息」，不放进 frontmatter。
- **description**：≤1024 字符，说明做什么、何时触发（用户会怎么说）、必要的负向边界。
- **正文**：按任务需要组织（流程、证据纪律、验证方式、参考链接），不强制固定标题结构；常驻内容放 `SKILL.md`，长的字段表 / 清单放 `references/`。
- **证据纪律**：结论必须能回溯到命令输出、字段或 `file:line`；区分「假设（待验证）」与「已确认（证据: …）」；无法核实写 `UNVERIFIED` / `UNABLE TO CITE`；不编造 ID、CVE、计数或工具输出。
- **事实基线**：Suncrow 相关命令 / 字段 / 接口对照主仓当前代码（在正文「维护信息」记录 commit 与日期）；只有真正实跑验证后才写「已实跑验证」。
- **安全**：不写未验证的安装命令；需要 `pip install` 时固定版本并优先用环境已装工具；不提交任何密钥、令牌、真实客户数据或扫描结果。
- **上游**：只作参考，不整库搬运、不 vendor 脚本、不挂 submodule；确需引用原文时按上游许可在文件头注明来源、commit 与许可，并在 [`NOTICE`](NOTICE) 汇总。

## 新增一个 Skill

1. 确定它属于哪个类别（没有合适类别先加类别），并对照主仓内置 hunting skills 查重。
2. 在 `skills/` 下新建 `skills/<kebab-name>/`，复制 [`templates/SKILL.md`](templates/SKILL.md) 为 `skills/<name>/SKILL.md` 并填写。
3. 在根 `README.md` 的「Skill 目录」对应类别下登记该 skill。
4. 运行校验与测试：

```powershell
python scripts/validate_skills.py
python -m unittest discover -s tests -p "test_*.py"
```

5. 在目标环境实际走通一次后，在正文「维护信息」记录验证日期与结果。

## 文档

- [`docs/STRUCTURE.md`](docs/STRUCTURE.md)：完整目录结构、类目设计（含规划中类目）、命名与内部约定、新增 skill 落点。
- [`docs/upstream-evaluation-and-absorption-plan.md`](docs/upstream-evaluation-and-absorption-plan.md)：三个上游安全 skill 仓库的评估结论、双轨定位与吸收方案（含落地状态）。
- [`docs/UPSTREAM.md`](docs/UPSTREAM.md)：上游快照、许可与复核记录。
- [`NOTICE`](NOTICE)：第三方参考来源与许可声明。

## License

Apache-2.0，见 [`LICENSE`](LICENSE)。
