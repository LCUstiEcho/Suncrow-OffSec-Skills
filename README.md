# Suncrow-OffSec-Skills

OffSec skills and workflows customized for maintaining and operating [Suncrow](https://github.com/LCUstiEcho/Suncrow) — evidence-backed autonomous pentesting, from external surface to intranet and cloud.

为 Suncrow 定制维护的 Agent Skills 集合，适用于支持 `SKILL.md` 规范的 agent（Codex、Claude Code 等），沉淀 Suncrow 的部署运维、扫描编排、资产管理、证据链分析等安全工作流。

## 目录结构

```text
Suncrow-OffSec-Skills/
├─ README.md
├─ skills/                    # 每个子目录是一个独立 skill
│  ├─ README.md
│  └─ <skill-name>/
│     ├─ SKILL.md             # 必需：frontmatter + 操作说明
│     ├─ references/          # 可选：按需加载的参考资料
│     ├─ scripts/             # 可选：可复用的脚本
│     └─ assets/              # 可选：模板、示例等静态文件
└─ templates/
   └─ SKILL.md                # 新建 skill 的模板
```

## 新增一个 Skill

1. 在 `skills/` 下新建一个目录，名称用小写 kebab-case，与 frontmatter 的 `name` 一致，例如 `skills/suncrow-scan-triage/`。
2. 复制 `templates/SKILL.md` 为 `skills/<skill-name>/SKILL.md`。
3. 在 frontmatter 里写清两件事：
   - `name`：skill 的唯一标识，小写字母、数字和连字符，不超过 64 个字符。
   - `description`：做什么 + 什么时候该用（带上触发关键词），这是 agent 决定是否加载它的主要依据。
4. 正文只写 agent 不知道的内容：Suncrow 特有的流程、约定、命令和排错路径；保持简洁，长资料放 `references/` 按需读取。
5. 本地验证：确认 `SKILL.md` 的 frontmatter 能被解析，命令在目标环境中实际可执行。

## 使用

将需要的 skill 目录复制或软链到所用 agent 的 skills 目录，例如 Codex 的 `~/.codex/skills/` 或 Claude Code 的 `~/.claude/skills/`：

```powershell
# 示例：链到 Codex 个人 skills 目录
New-Item -ItemType Junction -Path "$HOME\.codex\skills\suncrow-scan-triage" -Target "D:\LC-CodeStudio\Suncrow-OffSec-Skills\skills\suncrow-scan-triage"
```

## 维护约定

- 一个 skill 只解决一类任务；skill 之间可以互相引用，但不要互相复制大段内容。
- 命令、路径、接口以 Suncrow 主仓库当前代码为准，主仓库行为变更时同步更新对应 skill。
- 不提交任何密钥、令牌、真实客户资产或扫描结果；示例数据用占位符。
- 不收录 OffSec 官方课程、实验手册、考试题解等受版权保护的资料，只放本仓库自己编写的流程与脚本。
- 外部仓库只作参考来源，不整库搬运；派生或借鉴的内容需在文件头注明来源、commit 与许可，见 [`docs/upstream-evaluation-and-absorption-plan.md`](docs/upstream-evaluation-and-absorption-plan.md)。
- 提交信息沿用 Conventional Commits，例如 `feat(skills): add scan triage skill`。

## 文档

- [`docs/upstream-evaluation-and-absorption-plan.md`](docs/upstream-evaluation-and-absorption-plan.md)：上游安全 skill 仓库（Hi-FullHouse/CyberSecurity-Skills、mukul975/Anthropic-Cybersecurity-Skills、Pa55w0rd/secknowledge-skill）评估结论与吸收方案。

## 相关链接

- Suncrow 主仓库：<https://github.com/LCUstiEcho/Suncrow>
