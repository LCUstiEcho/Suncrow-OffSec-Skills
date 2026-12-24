# 仓库结构与类目设计

> 更新：2026-12-24
> 本文是目录结构、类目划分与新增落点的说明文档；[`README.md`](../README.md)（简体中文，默认）与 [`README_EN.md`](../README_EN.md)（English）只保留概览、类目索引以及与 Suncrow 的联动方式。

## 1. 设计原则

- **发现层保持原生扁平**：`skills/<name>/SKILL.md`，与 Suncrow 原生 skill 及 agentskills / Codex / Claude Code 的发现方式一致。
- **类目用于组织与检索，不是目录层级**：在中英文 README 按类目分节登记；本文定义类目词表与规划。`skills/` 不因类目增加而嵌套。
- **一个库、两类来源**：面向 Suncrow 的 skill 与任何 skills 兼容 agent 可用的通用 skill 放在同一个 `skills/` 扁平根里。来源只有两类：
  - **Suncrow 内置快照（11 个）**：Suncrow 主仓 `skills/` 当前在用的内置 skill，原样复制（基线 Suncrow commit `0a2b310`，2026-12-22），保留原名、正文、脚本与参考资料；
  - **本仓自研（60 个）**：按本仓规范编写，Suncrow 只是可选的优先数据源。
- **命名以能力为准**：本仓自研 skill 用 `<域>-<能力>`，小写 kebab-case；只有离开 Suncrow 就不成立的自研 skill 才带 `suncrow-` 前缀。内置快照保留主仓原名（`ghidra`、`rea`、`codeaudit`、`scopesentry` 等），不因命名规则重命名。
- **frontmatter 原生风格**：只有 `name` + `description`（可选客户端支持的字段如 `allowed-tools`、`mcps`）；类目在 README，Suncrow 基线 / 验证状态 / 来源在正文「维护信息」。
- **一个 skill 只做一类任务**：常驻指令放 `SKILL.md`，长资料放 `references/`；`scripts/`、`assets/` 仅按需存在。
- **第三方上游只作参考源**：A / B / C 三个上游吸收的内容按本仓规范重写成自有 skill 后直接落入本结构，不建上游目录（见 §5）；**Suncrow 内置快照是唯一原样复制的来源**，不按第三方吸收规则重写。

## 2. 整个仓库完整目录

下面是从仓库根开始的完整目录树，**只列仓库中真实存在的目录和文件**。`skills/` 保持原生扁平：`skills/` 的直接子目录只有已落地的 71 个 skill，行尾 `[类目]` 只是注释，**不是目录名**；`skills/` 下没有 `ops/`、`cloud/` 之类的类目目录。规划说明见 §2.1。

```text
Suncrow-OffSec-Skills/
├─ .github/
│  └─ workflows/
│     └─ validate.yml                       # CI：安装 PyYAML → 跑 validator → 跑 tests
├─ .gitattributes                           # 对 4 个上游为 CRLF 的快照文件禁用换行转换，保证 Git blob 与 Suncrow 一致
├─ .gitignore                               # 忽略缓存、本地密钥与临时文件
├─ AGENTS.md                                # 维护本仓的 agent 约定（原生风格、命名、证据纪律）
├─ LICENSE                                  # Apache-2.0（仅本仓自研内容）
├─ NOTICE                                   # 许可边界 + Suncrow 内置快照来源 + 第三方参考来源
├─ README.md                                # 类目索引、与 Suncrow 的联动、安装、约定、新增流程
├─ README_EN.md                             # README.md 的 English mirror（结构、计数与链接保持一致）
├─ assets/
│  └─ banner.svg                            # README 顶部横幅（自绘 SVG，无第三方素材）
├─ docs/
│  ├─ COVERAGE.md                           # 上游 A/B/C 主题 ↔ 本仓 skill 覆盖矩阵、本轮补齐、候选 backlog
│  ├─ STRUCTURE.md                          # 本文：整仓完整目录、类目设计、命名、新增落点
│  ├─ UPSTREAM.md                           # Suncrow 内置快照登记 + 第三方上游登记、吸收落点、复核日志
│  └─ upstream-evaluation-and-absorption-plan.md   # A/B/C 三库评估 + 落地状态 + 历史计划
├─ licenses/                                # 内置快照随附许可副本（原样来自 Suncrow 0a2b310）
│  ├─ AGPL-3.0.txt                          # Suncrow LICENSE 全文
│  └─ Suncrow-NOTICE.txt                    # Suncrow NOTICE 原文
├─ scripts/
│  └─ validate_skills.py                    # 校验器（结构 + 链接 + reference 使用 + secret + Python 脚本语法 + 描述相似度）
├─ templates/
│  └─ SKILL.md                              # 新 skill 模板（原生风格 frontmatter）
├─ tests/                                   # 500 个 unittest：32 校验器 + 16 serverless + 436 其余离线脚本 + 14 无线 + 2 快照
│  ├─ checker_test_support.py               # 测试辅助：按路径加载 skills/*/scripts/*.py（非测试模块）
│  ├─ test_build_report.py                  # 5 个：pentest-report
│  ├─ test_check_ad_export.py               # 4 个：identity-ad-review
│  ├─ test_check_android_manifest.py        # 4 个：mobile-android-review
│  ├─ test_check_api_gateway_posture.py     # 12 个：api-gateway-review
│  ├─ test_check_artifacts.py               # 4 个：supply-chain-intake-review
│  ├─ test_check_authz_matrix.py            # 4 个：web-authz-review
│  ├─ test_check_backup_posture.py          # 8 个：backup-resilience-review
│  ├─ test_check_broker_posture.py          # 12 个：message-broker-review
│  ├─ test_check_client_storage.py          # 5 个：client-storage-review
│  ├─ test_check_cloud_network_posture.py   # 13 个：cloud-network-review
│  ├─ test_check_container_runtime_posture.py # 10 个：container-runtime-review
│  ├─ test_check_database_posture.py        # 9 个：database-security-review
│  ├─ test_check_deploy_config.py           # 4 个：suncrow-scan-ops
│  ├─ test_check_dns_posture.py             # 12 个：dns-security-review
│  ├─ test_check_edge_config.py             # 4 个：web-edge-review
│  ├─ test_check_electron_posture.py        # 13 个：electron-security-review
│  ├─ test_check_email_dns.py               # 11 个：email-auth-review
│  ├─ test_check_extension_manifest.py      # 12 个：browser-extension-review
│  ├─ test_check_firmware_manifest.py       # 3 个：hardware-firmware-review
│  ├─ test_check_git_platform.py            # 8 个：git-platform-review
│  ├─ test_check_graphql_posture.py         # 15 个：graphql-security-review
│  ├─ test_check_grpc_posture.py            # 12 个：grpc-security-review
│  ├─ test_check_iac_exposure.py            # 5 个：cloud-iac-review
│  ├─ test_check_iam_policies.py            # 5 个：cloud-iam-review
│  ├─ test_check_idp_metadata.py            # 7 个：identity-sso-review
│  ├─ test_check_ios_plist.py               # 5 个：mobile-ios-review
│  ├─ test_check_iot_config.py              # 3 个：iot-device-review
│  ├─ test_check_jwt_config.py              # 5 个：crypto-jwt-review
│  ├─ test_check_k8s_control_plane_posture.py # 10 个：kubernetes-control-plane-review
│  ├─ test_check_k8s_workloads.py           # 5 个：cloud-container-review
│  ├─ test_check_llm_config.py              # 4 个：llm-app-security-review
│  ├─ test_check_mdm_posture.py             # 8 个：mdm-byod-review
│  ├─ test_check_nac_posture.py             # 8 个：network-access-control-review
│  ├─ test_check_network_device_config.py   # 10 个：network-device-config-review
│  ├─ test_check_oauth_scope_posture.py     # 11 个：oauth-scope-review
│  ├─ test_check_ot_zones.py                # 4 个：ot-network-review
│  ├─ test_check_pam_posture.py             # 8 个：privileged-access-review
│  ├─ test_check_path_join.py               # 5 个：web-file-access-review
│  ├─ test_check_pki_ca.py                  # 8 个：pki-ca-review
│  ├─ test_check_registry_posture.py        # 14 个：container-registry-review
│  ├─ test_check_remote_desktop_posture.py  # 8 个：remote-desktop-review
│  ├─ test_check_secret_hygiene.py          # 8 个：crypto-secrets-review
│  ├─ test_check_segmentation_rules.py      # 4 个：network-internal-review
│  ├─ test_check_service_exposure.py        # 5 个：network-service-review
│  ├─ test_check_service_mesh.py            # 8 个：service-mesh-review
│  ├─ test_check_source_sinks.py            # 6 个：web-injection-review
│  ├─ test_check_storage_config.py          # 5 个：cloud-storage-review
│  ├─ test_check_tls_config.py              # 5 个：crypto-tls-review
│  ├─ test_check_uefi_posture.py            # 11 个：uefi-secure-boot-review
│  ├─ test_check_url_allowlist.py           # 4 个：web-ssrf-review
│  ├─ test_check_virtualization_platform.py # 8 个：virtualization-platform-review
│  ├─ test_check_voip_posture.py            # 8 个：voip-sip-review
│  ├─ test_check_vpn_posture.py             # 11 个：vpn-remote-access-review
│  ├─ test_check_websocket_posture.py       # 14 个：websocket-realtime-review
│  ├─ test_check_wireless_posture.py        # 14 个：wireless-security-review
│  ├─ test_check_workflows.py               # 5 个：cicd-pipeline-review
│  ├─ test_check_xss_sinks.py               # 3 个：web-xss-review
│  ├─ test_normalize_assets.py              # 6 个：recon-asset-intake
│  ├─ test_serverless_config_checker.py     # 16 个：cloud-serverless-review
│  ├─ test_snapshot_fidelity.py             # 2 个：11 个内置快照 / 30 个文件的 SHA-256 锁定
│  ├─ test_triage_findings.py               # 8 个：vuln-triage
│  └─ test_validate_skills.py               # 32 个（含「仓库自身必须通过」）
└─ skills/                                  # 扁平发现根：真实只含 71 个 <name>/ 目录，没有类目目录
   ├─ api-gateway-review/                   # [api] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ api-gateway-review-checklist.md # 路由鉴权与 public 暴露、通配方法、上游 TLS 与证书校验、超时 / 重试 / body 检查、WAF 模式 / 托管规则 / paranoia / 绕过 / test-mode、管理 API、TLS / HSTS、限流与大小上限、XFF 信任 / 身份头、CORS、JWT、API key、上游 allowlist、日志与调试端点检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_api_gateway_posture.py    # 离线只读检查（API 网关 / WAF 姿态导出，45 条规则）
   ├─ api-recon/                            # [recon]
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
   ├─ api-security/                         # [api]
   │  └─ SKILL.md
   ├─ backup-resilience-review/             # [ops] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ backup-resilience-review-checklist.md # 关键资产备份覆盖、不可变 / Object Lock / 气隙 / 网络隔离、加密与密钥分离、管理面 MFA / RBAC / 角色分离、目录完整性与异常检测、恢复演练与 RPO / RTO、复制 / 保留 / 补丁检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_backup_posture.py         # 离线只读检查（备份与恢复韧性姿态导出，62 条姿态规则）
   ├─ bbot-recon/                           # [recon]
   │  └─ SKILL.md
   ├─ browser-extension-review/             # [mobile] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ extension-review-checklist.md   # manifest 权限、内容脚本、消息通道、CSP、更新检查表
   │  │  └─ verification-and-remediation.md # 字段约定、证据分级、优先级与修复模板
   │  └─ scripts/
   │     └─ check_extension_manifest.py     # 离线只读检查（manifest.json，22 条规则）
   ├─ cicd-pipeline-review/                 # [devsecops] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ cicd-review-checklist.md        # 触发器边界、权限令牌、表达式注入、第三方 action、OIDC、runner、制品缓存检查表
   │  └─ scripts/
   │     └─ check_workflows.py              # 离线只读检查（GitHub Actions / GitLab CI 工作流配置）
   ├─ client-storage-review/                # [mobile] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ client-storage-checklist.md     # 各平台存储位置、保护属性与泄漏面检查表
   │  └─ scripts/
   │     └─ check_client_storage.py         # 离线只读检查（本地客户端存储配置 / 源码线索）
   ├─ cloud-container-review/               # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ container-review-checklist.md   # 镜像、Pod 安全上下文、RBAC、网络与准入检查表
   │  └─ scripts/
   │     └─ check_k8s_workloads.py          # 离线只读检查（Kubernetes 工作负载清单）
   ├─ cloud-iac-review/                     # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ iac-review-checklist.md         # 变量、网络、身份、存储、模块与状态检查表
   │  └─ scripts/
   │     └─ check_iac_exposure.py           # 离线只读检查（Terraform 等 IaC 配置暴露面）
   ├─ cloud-iam-review/                     # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ iam-review-checklist.md         # 身份类型、策略检查、高风险组合与矩阵模板
   │  └─ scripts/
   │     └─ check_iam_policies.py           # 离线只读检查（IAM / 角色策略 JSON / YAML）
   ├─ cloud-network-review/                 # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ cloud-network-review-checklist.md # VPC / VNet 默认网络、日志、IPv6、对等 / Transit、私有端点、安全组 / 防火墙、负载均衡与公网暴露检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_cloud_network_posture.py  # 离线只读检查（云网络姿态导出，28 条规则）
   ├─ cloud-serverless-review/              # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ serverless-review-checklist.md  # 事件源、执行身份、配置与密钥、触发器、并发与重试、网络、日志检查表
   │  │  └─ verification-and-remediation.md # 离线脚本规则、只读 CLI 核对、证据分级、误报、定级与根因修复
   │  └─ scripts/
   │     └─ check_serverless_config.py      # 离线模板检查脚本（SAM / CloudFormation / serverless.yml，含单测）
   ├─ cloud-storage-review/                 # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ storage-review-checklist.md     # 公共访问、共享链接、加密、韧性与审计检查表
   │  └─ scripts/
   │     └─ check_storage_config.py         # 离线只读检查（对象存储 / 共享存储配置）
   ├─ codeaudit/                            # [code-audit]
   │  └─ SKILL.md
   ├─ container-registry-review/            # [supply-chain] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ registry-review-checklist.md    # TLS、匿名拉取 / 推送、管理员、RBAC、机器人账号、签名、扫描、保留与审计检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_registry_posture.py       # 离线只读检查（镜像仓库姿态导出，27 条规则）
   ├─ container-runtime-review/             # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ runtime-review-checklist.md     # daemon / 远程 API、registry、userns、socket，以及单容器特权、命名空间、capabilities、seccomp / AppArmor、挂载与镜像检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_container_runtime_posture.py # 离线只读检查（容器运行时姿态导出，31 条规则）
   ├─ crypto-jwt-review/                    # [crypto] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ jwt-review-checklist.md         # 算法、密钥、声明、生命周期与自有令牌验证表
   │  └─ scripts/
   │     └─ check_jwt_config.py             # 离线只读检查（JWT 校验配置 / 源码线索）
   ├─ crypto-secrets-review/                # [crypto] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ hsm-key-hardware-review.md      # HSM / KMS / TPM：合规级别、密钥层级、职责分离、备份恢复、轮换销毁、审计与失败语义
   │  │  └─ secrets-review-checklist.md     # 密钥台账、存放、访问、轮换与泄漏面检查表
   │  └─ scripts/
   │     └─ check_secret_hygiene.py         # 离线只读检查（仓库 / 配置中的密钥卫生线索）
   ├─ crypto-tls-review/                    # [crypto] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ pq-migration-review.md          # 后量子迁移就绪度：密码资产盘点、密码敏捷性、无害核对与迁移路线
   │  │  └─ tls-review-checklist.md         # 协议套件、证书链、传输加固与运维检查表
   │  └─ scripts/
   │     └─ check_tls_config.py             # 离线只读检查（TLS / 证书 / 代理配置）
   ├─ database-security-review/             # [database] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ database-review-checklist.md    # 暴露面、认证、授权、备份、审计、扩展与复制的检查表
   │  │  └─ verification-and-remediation.md # 证据分级、优先级口径与分阶段修复模板
   │  └─ scripts/
   │     └─ check_database_posture.py       # 离线只读检查（数据库姿态导出物，18 条规则）
   ├─ dns-security-review/                  # [dns] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ dns-review-checklist.md         # 注册商、委派、权威 / 递归、DNSSEC、记录卫生与视图检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_dns_posture.py            # 离线只读检查（DNS 姿态导出物，22 条规则）
   ├─ edr-bypass-re/                        # [binary]
   │  └─ SKILL.md
   ├─ electron-security-review/             # [mobile] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ electron-review-checklist.md    # 渲染层、preload / IPC、导航权限、CSP、协议、fuses / 更新检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级与修复模板
   │  └─ scripts/
   │     └─ check_electron_posture.py       # 离线只读检查（姿态导出，31 条规则）
   ├─ email-auth-review/                    # [recon] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ email-auth-checklist.md         # SPF / DKIM / DMARC 记录字段、对齐、子域覆盖与相关控制检查表
   │  │  └─ verification-and-remediation.md # 只读采集、证据分级、优先级口径与分阶段修复模板
   │  └─ scripts/
   │     └─ check_email_dns.py              # 离线只读检查（本地采集的 SPF / DKIM / DMARC / MTA-STS 记录）
   ├─ ghidra/                               # [binary]
   │  └─ SKILL.md
   ├─ git-platform-review/                  # [devsecops] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ git-platform-review-checklist.md # 组织与身份边界、分支与发布保护、令牌密钥与应用、Actions 供应链、Webhook 与审计检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_git_platform.py           # 离线只读检查（Git 托管组织治理导出，65 条规则）
   ├─ graphql-security-review/              # [api] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ graphql-review-checklist.md     # schema、授权、查询成本、传输、订阅、上传与治理检查表
   │  │  └─ verification-and-remediation.md # 证据格式、最小 JSON、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_graphql_posture.py        # 离线只读检查（本地姿态导出 / SDL，29 条规则）
   ├─ grpc-security-review/                 # [api] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ grpc-review-checklist.md        # 传输、认证授权、内置服务、资源上限、网关与 proto 检查表
   │  │  └─ verification-and-remediation.md # 导出字段、proto 启发式、证据分级与修复模板
   │  └─ scripts/
   │     └─ check_grpc_posture.py           # 离线只读检查（姿态导出 / proto，23 条规则）
   ├─ hardware-firmware-review/             # [hardware] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ firmware-review-checklist.md    # 镜像、启动与更新、凭据、服务与组件检查表
   │  └─ scripts/
   │     └─ check_firmware_manifest.py      # 离线只读检查（固件清单 / 镜像元数据）
   ├─ identity-ad-review/                   # [identity] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ ad-review-checklist.md          # 特权组、ACL、GPO、Kerberos 委派、AD CS 检查表
   │  └─ scripts/
   │     └─ check_ad_export.py              # 离线只读检查（导出的 AD 对象 / 权限快照）
   ├─ identity-sso-review/                  # [identity] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ sso-review-checklist.md         # MFA 策略、OAuth 客户端、SAML、会话与预配检查表
   │  └─ scripts/
   │     └─ check_idp_metadata.py           # 离线只读检查（IdP / OAuth / SAML 元数据）
   ├─ iot-device-review/                    # [hardware] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ iot-review-checklist.md         # 设备身份、配网、协议、云绑定与退役检查表
   │  └─ scripts/
   │     └─ check_iot_config.py             # 离线只读检查（IoT 设备 / 云绑定配置）
   ├─ kubernetes-control-plane-review/      # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ control-plane-review-checklist.md # API server 匿名认证 / 授权模式 / 审计 / 准入 / 加密、etcd TLS 与备份、kubelet 认证与只读端口、RBAC 高危绑定、证书到期与调度面检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_k8s_control_plane_posture.py # 离线只读检查（Kubernetes 控制面姿态导出，39 条规则）
   ├─ llm-app-security-review/              # [llm-security] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ agentic-mcp-checklist.md        # Agentic AI / MCP 专项：工具供应链、身份委托、记忆、多 Agent、运行时、审计
   │  │  ├─ redteam-tooling-evaluation.md   # LLM 红队 / 评测工具选型与使用评审（不含安装命令）
   │  │  ├─ severity-report.md              # 证据分级、定级口径、报告与复测模板
   │  │  └─ test-matrix.md                  # 六维度检查表（无害 canary 测试设计）
   │  └─ scripts/
   │     └─ check_llm_config.py             # 离线只读检查（LLM 应用 / Agent 配置与提示模板线索）
   ├─ mdm-byod-review/                      # [mobile] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ mdm-byod-review-checklist.md    # 注册归属与限制、设备合规、条件访问、应用管理（MAM）与应用控制、数据保护与容器化、Wi-Fi / VPN / 证书配置分发、生命周期、管理面与审计检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_mdm_posture.py            # 离线只读检查（MDM / BYOD 姿态导出，65 条姿态规则）
   ├─ message-broker-review/                # [middleware] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ broker-review-checklist.md      # listener / 传输、认证凭据、ACL、管理面、主题治理、多租户检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级与修复模板
   │  └─ scripts/
   │     └─ check_broker_posture.py         # 离线只读检查（姿态导出，25 条规则）
   ├─ mobile-android-review/                # [mobile] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ android-review-checklist.md     # 清单与组件、WebView、网络、存储与 SDK 检查表
   │  └─ scripts/
   │     └─ check_android_manifest.py       # 离线只读检查（AndroidManifest.xml）
   ├─ mobile-ios-review/                    # [mobile] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ ios-review-checklist.md         # plist / entitlements、深链、WKWebView、Keychain 检查表
   │  └─ scripts/
   │     └─ check_ios_plist.py              # 离线只读检查（Info.plist / entitlements）
   ├─ network-access-control-review/        # [network] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ network-access-control-review-checklist.md # 有线和无线 802.1X 与 EAP、RADIUS / TACACS+ 基础设施、动态 VLAN / ACL / CoA、MAB / 设备画像 / 终端姿态、访客 / BYOD / 生命周期、回退与监控检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_nac_posture.py            # 离线只读检查（NAC / 802.1X 姿态导出，63 条姿态规则）
   ├─ network-device-config-review/         # [network] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ network-device-config-review-checklist.md # 管理面、AAA、路由认证、二层防护、SNMP 与服务、日志、CoPP / 备份、固件检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_network_device_config.py  # 离线只读检查（路由器 / 交换机 / 防火墙配置姿态导出，52 条规则）
   ├─ network-internal-review/              # [network] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ internal-segmentation-checklist.md  # 安全域、规则、路由与可达矩阵模板
   │  └─ scripts/
   │     └─ check_segmentation_rules.py     # 离线只读检查（防火墙 / 安全组 / 分段规则）
   ├─ network-service-review/               # [network] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ service-review-checklist.md     # 通用检查项与按服务类别的暴露 / 配置检查表
   │  └─ scripts/
   │     └─ check_service_exposure.py       # 离线只读检查（服务清单 / 端口暴露）
   ├─ oauth-scope-review/                   # [identity] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ oauth-scope-review-checklist.md # 授权类型、redirect URI、PKCE、客户端认证与密钥、令牌生命周期与刷新轮换、发送方约束、scope 治理与同意、动态注册、introspection 与端点检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_oauth_scope_posture.py    # 离线只读检查（OAuth 2.0 / OIDC 客户端与 scope 姿态导出，34 条规则）
   ├─ ot-network-review/                    # [hardware] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  └─ ot-review-checklist.md          # 安全计划、区域通道、资产协议、工程站与恢复检查表
   │  └─ scripts/
   │     └─ check_ot_zones.py               # 离线只读检查（OT 区域 / 通道配置）
   ├─ patch-diff/                           # [binary]
   │  └─ SKILL.md
   ├─ pentest-report/                       # [report] 本仓自研，通用，Suncrow 优先
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ report-structure.md             # 通用交付版式、字段映射、统计口径
   │  │  ├─ suncrow-report-pipeline.md      # 「Suncrow 模式」：/api/report 渲染规则、导出、流量端点
   │  │  └─ verification-and-remediation.md # 离线草稿脚本的规则表、缺口复核与回归步骤
   │  └─ scripts/
   │     └─ build_report.py                 # 离线只读：由本地导出的 findings 渲染 Markdown 草稿并列出缺口
   ├─ pki-ca-review/                        # [identity] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ pki-ca-review-checklist.md      # CA 层级与离线根、密钥与备份、CA 角色与管理面、模板与签发审批、吊销、轮换与应急检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_pki_ca.py                 # 离线只读检查（企业 PKI / CA 姿态导出，58 条规则）
   ├─ playwright-cli/                       # [web]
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
   ├─ privileged-access-review/             # [identity] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ privileged-access-review-checklist.md # 账号纳管覆盖、保管库与凭据保护、签出 / 审批 / 轮换 / JIT、会话记录与审计、特权访问路径与分层、治理与第三方、应急与演练检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_pam_posture.py            # 离线只读检查（特权访问管理 PAM 姿态导出，66 条姿态规则）
   ├─ rea/                                  # [binary]
   │  └─ SKILL.md
   ├─ recon-asset-intake/                   # [recon] 本仓自研，通用，Suncrow 优先
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ normalization-and-intake.md     # 字段映射、去重键、边界过滤与 intake 表模板
   │  │  ├─ suncrow-asset-intake.md         # 「Suncrow 模式」：只读资产 MCP / REST 参数与写入边界
   │  │  └─ verification-and-remediation.md # 离线归一化脚本的规则表、候选复核与回归步骤
   │  └─ scripts/
   │     └─ normalize_assets.py             # 离线只读：本地资产清单归一化、去重、范围核对
   ├─ remote-desktop-review/                # [network] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ remote-desktop-review-checklist.md # 暴露面、登录认证、传输与会话、VDI 网关、审计与补丁检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_remote_desktop_posture.py # 离线只读检查（RDP / VNC / VDI 姿态导出，49 条规则）
   ├─ scopesentry/                          # [ops]
   │  └─ SKILL.md
   ├─ service-mesh-review/                  # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ service-mesh-review-checklist.md # 控制面、mTLS 与工作负载身份、授权策略、入口网关、出网、流量韧性与遥测检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_service_mesh.py           # 离线只读检查（服务网格姿态导出，64 条规则）
   ├─ suncrow-scan-ops/                     # [ops] 本仓自研，Suncrow 专属（唯一带 suncrow- 前缀）
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ deploy-contract.md
   │  │  └─ troubleshooting.md
   │  └─ scripts/
   │     └─ check_deploy_config.py          # 离线只读检查（部署配置 / compose 契约线索）
   ├─ supply-chain-intake-review/           # [supply-chain] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ intake-checklist.md             # 通用 / 包 / 镜像 / 模型 / 数据集 / CI 与扩展检查表
   │  │  └─ provenance-license.md           # 来源信号、许可兼容性、四档准入结论与记录模板
   │  └─ scripts/
   │     └─ check_artifacts.py              # 离线只读检查（制品清单元数据 / 来源与许可线索）
   ├─ third-party-code-review/              # [supply-chain]
   │  └─ SKILL.md
   ├─ uefi-secure-boot-review/              # [hardware] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ uefi-secure-boot-review-checklist.md # Secure Boot 模式、PK / KEK / db / dbx / MOK、启动设备与顺序锁、固件密码 / 写保护 / 签名更新 / 回滚、TPM、DMA / SPI 保护检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_uefi_posture.py           # 离线只读检查（UEFI Secure Boot / 固件姿态导出，37 条规则）
   ├─ virtualization-platform-review/       # [cloud] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ virtualization-platform-review-checklist.md # hypervisor 版本与补丁、管理面、SSO 与权限、TLS、网络隔离、存储与备份、guest 隔离、运维韧性检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_virtualization_platform.py # 离线只读检查（虚拟化平台姿态导出，62 条规则）
   ├─ voip-sip-review/                      # [network] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ voip-sip-review-checklist.md    # 暴露面与 SBC、TLS 与媒体、注册认证、拨号计划、会议语音信箱与配置下发、日志与固件检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_voip_posture.py           # 离线只读检查（VoIP / SIP 部署姿态导出，59 条规则）
   ├─ vpn-remote-access-review/             # [network] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ vpn-remote-access-review-checklist.md # 暴露面与管理面、隧道协议与密码学、客户端与访问控制、认证与账号、补丁 / 客户端 / 审计检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_vpn_posture.py            # 离线只读检查（VPN / 远程接入网关姿态导出，46 条规则）
   ├─ vuln-triage/                          # [vuln] 本仓自研，通用，Suncrow 优先
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ suncrow-finding-model.md        # 「Suncrow 模式」数据源：FindingDTO / 枚举 / PoE / 端点
   │  │  ├─ triage-rubric.md                # 通用判定矩阵、定级与处置映射
   │  │  └─ verification-and-remediation.md # 离线脚本的规则表、候选复核与回归步骤
   │  └─ scripts/
   │     └─ triage_findings.py              # 离线只读：本地导出 findings 的字段 / 去重 / 证据缺口核对
   ├─ web-authz-review/                     # [web] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ evidence-report.md              # 权限矩阵、证据分级、定级口径、发现与复测模板
   │  │  ├─ race-and-state-review.md        # 状态机建模、竞态类别、无害并发验证配方、证据判定与根因修复
   │  │  └─ test-matrix.md                  # 六维度授权评测检查表（双账号 + 无害 canary）
   │  └─ scripts/
   │     └─ check_authz_matrix.py           # 离线只读检查（授权矩阵 / 测试矩阵）
   ├─ web-edge-review/                      # [web] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ cache-review-checklist.md       # 缓存键、投毒 / 欺骗、敏感响应隔离与清理检查表
   │  │  └─ edge-protocol-checklist.md      # 请求分帧、规范化、HPP、Host / 转发头与走私边界
   │  └─ scripts/
   │     └─ check_edge_config.py            # 离线只读检查（反向代理 / CDN / 缓存配置）
   ├─ web-file-access-review/               # [web] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ file-access-checklist.md        # 路径解码 / 规范化、遍历、包含、归档解压、静态服务与文件处理检查表
   │  │  └─ verification-and-remediation.md # 自建 canary 验证、证据分级、定级口径与修复回归模板
   │  └─ scripts/
   │     └─ check_path_join.py              # 离线只读检查（源码中的路径拼接 / 文件访问 sink）
   ├─ web-injection-review/                 # [web] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ injection-checklist.md          # 按类别的注入检查表（SQL / NoSQL / 命令 / 模板 / 表达式 / LDAP / XPath / XXE / 反序列化 / 头 / 二次）
   │  │  └─ verification-and-evidence.md    # 探针分级、误报排除、定级口径、发现与复测模板
   │  └─ scripts/
   │     └─ check_source_sinks.py           # 离线只读检查（源码危险 sink 文本扫描，不带 payload）
   ├─ web-ssrf-review/                      # [web] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ ssrf-checklist.md               # URL 输入面、目标 / scheme / IP / DNS / 重定向 / egress 检查表
   │  │  └─ verification-and-remediation.md # canary 验证、证据分级、定级与修复回归模板
   │  └─ scripts/
   │     └─ check_url_allowlist.py          # 离线只读检查（出站 URL / 允许列表配置）
   ├─ web-xss-review/                       # [web] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ csp-and-waf-review.md           # CSP 逐指令与信任来源、Trusted Types、WAF 覆盖与“假覆盖”信号、无害自查与修复
   │  │  └─ xss-checklist.md                # 渲染上下文、类型、DOM source/sink、CSP、净化器、框架对照与误报
   │  └─ scripts/
   │     └─ check_xss_sinks.py              # 离线只读检查（源码 XSS sink / 渲染上下文线索）
   ├─ websocket-realtime-review/            # [api] 本仓自研，通用
   │  ├─ SKILL.md
   │  ├─ references/
   │  │  ├─ realtime-review-checklist.md    # wss / Origin、令牌、逐消息授权、频道 / 租户、广播过滤、连接与消息上限、压缩、反序列化与审计检查表
   │  │  └─ verification-and-remediation.md # 导出字段、证据分级、优先级、修复与回归模板
   │  └─ scripts/
   │     └─ check_websocket_posture.py      # 离线只读检查（WebSocket / 实时接口姿态导出，31 条规则）
   └─ wireless-security-review/             # [network] 本仓自研，通用
      ├─ SKILL.md
      ├─ references/
      │  └─ wireless-review-checklist.md    # Wi-Fi / BLE 配置、信任边界、采集证据与修复检查表
      └─ scripts/
         └─ check_wireless_posture.py       # 离线只读检查（本地 Wi-Fi / BLE 姿态导出物的候选）
```

说明：

- **`[类目]` 只是行尾注释，不是目录**：`skills/` 下只有上面 71 个真实 skill 目录（11 个 Suncrow 内置快照 + 60 个本仓自研）。内置快照为 `api-recon`、`api-security`、`bbot-recon`、`codeaudit`、`edr-bypass-re`、`ghidra`、`patch-diff`、`playwright-cli`、`rea`、`scopesentry`、`third-party-code-review`（原样复制，保留原名与内部布局）；其余 60 个为本仓自研，均在 README 标注来源 `本仓`。新增 skill 时直接在 `skills/` 下建 `<name>/SKILL.md`，不建类目目录或占位目录。
- 原规划的 6 个类目（`cloud`、`network`、`identity`、`mobile`、`crypto`、`hardware`）与 18 个自研目录，连同后续多批补齐（覆盖复盘、可执行层、参考层与各域姿态评审）**已全部落地**并出现在上面的真实目录树里；最新第 13 批新增 `privileged-access-review`（`identity` 类目）、`backup-resilience-review`（`ops` 类目）、`network-access-control-review`（`network` 类目）与 `mdm-byod-review`（`mobile` 类目），四者合计 260 条规则、32 个单测，60/60 自研 skill 均有离线脚本与单测，不存在未创建的占位目录。逐批记录见 [`UPSTREAM.md`](UPSTREAM.md) 复核日志；类目登记见 §3.1，后续扩展方向与候选 backlog 见 §3.2 与 [`COVERAGE.md`](COVERAGE.md) §7。
- `skills/` 下**没有 `skills/README.md`**：Suncrow 的加载器会读取 skill 根目录下的顶层 `.md` 文件作为候选（`server/pathconfine.go` `loadSkillsConfined`），因此本目录要保持干净，才能把本仓 `skills/` 直接当作 `SUNCROW_SKILL_DIR` 使用。
- 快照保真：11 个目录 / 30 个文件与 Suncrow `0a2b310` 逐文件 SHA-256 一致，暂存后的 Git blob 哈希也 30/30 一致；`tests/test_snapshot_fidelity.py` 锁定 30 个文件的 SHA-256 与文件集合，任何意外删改都会失败。`.gitattributes` 对上游以 CRLF 存储的 4 个文件（`api-recon/reference.md` 与 3 个 scripts 文件）禁用换行转换，避免 Windows 的 `core.autocrlf` 改写快照。

### 2.1 规划目录状态（已全部落地）

截至 2026-12-24，原规划的 18 个目录已全部落地：`recon-asset-intake`（recon）；`cloud-iam-review`、`cloud-storage-review`、`cloud-container-review`、`cloud-iac-review`、`cloud-serverless-review`（cloud）；`network-service-review`、`network-internal-review`、`wireless-security-review`（network）；`identity-ad-review`、`identity-sso-review`（identity）；`mobile-android-review`、`mobile-ios-review`、`client-storage-review`、`electron-security-review`、`browser-extension-review`（mobile）；`crypto-jwt-review`、`crypto-tls-review`、`crypto-secrets-review`（crypto）；`hardware-firmware-review`、`iot-device-review`、`ot-network-review`（hardware）。连同后续各批补齐的 `web-authz-review`、`web-edge-review`、`web-file-access-review`、`web-injection-review`、`web-ssrf-review`、`web-xss-review`、`email-auth-review`、`supply-chain-intake-review`、`cicd-pipeline-review`、`git-platform-review`、`database-security-review`、`dns-security-review`、`graphql-security-review`、`grpc-security-review`、`message-broker-review`、`websocket-realtime-review`、`cloud-network-review`、`container-runtime-review`、`container-registry-review`、`kubernetes-control-plane-review`、`oauth-scope-review`、`pki-ca-review`、`api-gateway-review`、`uefi-secure-boot-review`、`service-mesh-review`、`virtualization-platform-review`、`network-device-config-review`、`vpn-remote-access-review`、`remote-desktop-review`、`voip-sip-review`、`privileged-access-review`、`backup-resilience-review`、`network-access-control-review`、`mdm-byod-review` 等，本仓自研共 60 个，加上 11 个内置快照合计 71 个 skill、20 个类目。

当前**没有未创建的规划目录，也不预留占位目录**：`skills/` 下每个目录都有 `SKILL.md` 与按需的 `references/`、`scripts/`，真实清单见 §2，类目归属见 §3.1。后续新增 skill 或类目时，先在 §3.2 记录方向与边界，落地时才在 `skills/` 下建 `<name>/SKILL.md`（扁平，与现有 71 个同级，不建类目目录），并同步中英文 README、校验器测试与各处计数。

## 3. 类目设计

### 3.1 已落地类目（20 个）

| 类目 key | README 小节 | 定位 | 已落地 skill（来源） |
|:---|:---|:---|:---|
| `ops` | 运维 Ops | 扫描平台运维（ScopeSentry MCP）+ Suncrow 控制面 / 扫描节点的部署、验证、排障、回滚 + 备份与恢复韧性（不可变 / 气隙 / 隔离 / 恢复演练）姿态评审 | `scopesentry`（内置快照）、`suncrow-scan-ops`（本仓，Suncrow 专属）、`backup-resilience-review`（本仓） |
| `recon` | 侦察 Recon | 授权范围内的资产发现、API 端点与攻击面梳理（含邮件域认证姿态）、侦察结果导入 | `api-recon`（内置快照）、`bbot-recon`（内置快照）、`email-auth-review`、`recon-asset-intake`（本仓） |
| `vuln` | 漏洞研判 Vuln | 证据优先的 finding 研判、去重、定级、处置 | `vuln-triage`（本仓） |
| `report` | 报告 Report | 由 finding 证据生成可交付报告 | `pentest-report`（本仓） |
| `web` | Web 安全 | Web 应用的授权评审方法论（含状态机 / 竞态）、边缘协议 / 缓存、SSRF、文件访问 / 包含 / 归档解压、注入类与 XSS 类漏洞评审 + 浏览器自动化操作层 | `playwright-cli`（内置快照）、`web-authz-review`、`web-edge-review`、`web-file-access-review`、`web-injection-review`、`web-ssrf-review`、`web-xss-review`（本仓） |
| `api` | API 安全 | REST / GraphQL / gRPC / WebSocket / SOAP 的授权、认证、输入与业务逻辑攻防测试，以及 GraphQL / gRPC / WebSocket 实时接口与 API 网关 / WAF 的协议、配置与策略姿态评审 | `api-security`（内置快照）、`graphql-security-review`、`grpc-security-review`、`websocket-realtime-review`、`api-gateway-review`（本仓） |
| `code-audit` | 代码审计 Code Audit | 白盒源码审计：可控输入正向追踪到危险 sink、对抗性验证、PoC 与影响 | `codeaudit`（内置快照） |
| `supply-chain` | 供应链安全 Supply Chain | 第三方代码引入门禁 + 包 / 镜像 / 模型 / 数据集的引入前尽调 + 容器镜像仓库姿态评审 | `third-party-code-review`（内置快照）、`supply-chain-intake-review`、`container-registry-review`（本仓） |
| `devsecops` | CI/CD 与 DevSecOps | CI/CD 管线与 runner 的信任边界、令牌、第三方 action、OIDC、制品与缓存评审，以及 Git 托管平台组织治理评审 | `cicd-pipeline-review`、`git-platform-review`（本仓） |
| `binary` | 二进制与逆向 Binary | 二进制静态逆向、补丁 diff 恢复漏洞、EDR 遥测分析与对策评估 | `ghidra`、`rea`、`patch-diff`、`edr-bypass-re`（均为内置快照） |
| `llm-security` | LLM / Agent 安全 | 授权评审 LLM 应用 / Agent，含 Agentic / MCP 专项检查表 | `llm-app-security-review`（本仓） |
| `cloud` | 云与云原生 Cloud | 云 IAM、存储暴露、容器工作负载与运行时、Kubernetes 控制面、服务网格、虚拟化平台、IaC、Serverless / FaaS 与云网络暴露的授权评审 | `cloud-iam-review`、`cloud-storage-review`、`cloud-container-review`、`cloud-iac-review`、`cloud-serverless-review`、`cloud-network-review`、`container-runtime-review`、`kubernetes-control-plane-review`、`service-mesh-review`、`virtualization-platform-review`（本仓） |
| `network` | 网络与内网 Network | 网络服务暴露评审、内网分区与东西向可达性、网络设备配置基线、VPN 与远程接入、远程桌面、VoIP / SIP 部署、网络准入控制（NAC / 802.1X）评审 | `network-service-review`、`network-internal-review`、`network-device-config-review`、`vpn-remote-access-review`、`remote-desktop-review`、`voip-sip-review`、`network-access-control-review`（本仓） |
| `identity` | 身份与目录服务 Identity | Active Directory / Entra ID、SSO / IdP 联邦与 OAuth 2.0 / OIDC 客户端及 scope、企业 PKI / CA、特权访问管理（PAM）评审 | `identity-ad-review`、`identity-sso-review`、`oauth-scope-review`、`pki-ca-review`、`privileged-access-review`（本仓） |
| `mobile` | 移动与客户端 Mobile | Android / iOS 应用、跨平台客户端存储、Electron 桌面应用与浏览器扩展、MDM / BYOD 移动设备管理评审 | `mobile-android-review`、`mobile-ios-review`、`client-storage-review`、`electron-security-review`、`browser-extension-review`、`mdm-byod-review`（本仓） |
| `crypto` | 密码学与密钥 Crypto | JWT / 令牌、TLS / 证书、密钥与凭据管理评审 | `crypto-jwt-review`、`crypto-tls-review`、`crypto-secrets-review`（本仓） |
| `database` | 数据库安全 Database | 数据库引擎级安全姿态评审：暴露与 TLS、认证与账号、角色与最小权限、多租户隔离 / RLS、备份与审计、扩展与复制 | `database-security-review`（本仓） |
| `dns` | DNS 与域名安全 DNS | DNS / 域名姿态评审：注册商与委派、权威 NS 与区域传送 / 动态更新、DNSSEC 链、递归解析器、CAA、悬空记录与拆分解析 | `dns-security-review`（本仓） |
| `middleware` | 中间件 Middleware | 消息中间件安全姿态评审：传输与 listener、认证 / 凭据、SASL、ACL / authorizer、管理面、内部复制、主题治理、多租户与插件 | `message-broker-review`（本仓） |
| `hardware` | 硬件 / IoT / OT Hardware | 固件静态评审、UEFI Secure Boot 与启动链姿态评审、IoT 系统评审、OT / ICS 安全优先评审 | `hardware-firmware-review`、`uefi-secure-boot-review`、`iot-device-review`、`ot-network-review`（本仓） |

### 3.2 后续扩展方向（不建目录，仅记录）

原规划的 6 个类目与 18 个自研目录已全部落地（见 §2.1 与 §3.1）；此后覆盖复盘、可执行层、参考层与各域姿态评审持续补齐；最新第 13 批新增特权访问管理（PAM）、备份与恢复韧性、网络准入控制（NAC / 802.1X）、MDM 与 BYOD 4 个 skill（`identity` / `ops` / `network` / `mobile` 类目，无新增类目）：当前 **20 个类目、71 个 skill**（11 个 Suncrow 内置快照 + 60 个本仓自研，60/60 自研 skill 均有脚本与单测）。本节保留为**未来扩展的评估框架**：只记录方向与边界，不预建目录、不写占位 skill；上游主题级的覆盖判定、候选 backlog 与有意不做清单见 [`COVERAGE.md`](COVERAGE.md)。

**A. 已有类目内暂不预设的方向（先查重，出现明确场景再评估）**

| 方向 | 现有覆盖 | 何时再补 |
|:---|:---|:---|
| `api` / `code-audit` / `binary` | `api-security`、`graphql-security-review`、`grpc-security-review`、`websocket-realtime-review`、`api-gateway-review`、`codeaudit`、`ghidra`、`rea`、`patch-diff`、`edr-bypass-re` | API 动态测试由内置快照承担，GraphQL、gRPC、WebSocket 实时接口与 API 网关 / WAF 姿态已由本仓补齐；其余方向除非出现明确场景与证据化补充，不重复造 |
| `cloud` / `network` / `dns` / `identity` / `mobile` / `crypto` / `database` / `middleware` / `hardware` | 见 §3.1（每类 1–10 个本仓自研 skill） | 只在出现新的明确任务场景、且与现有 skill 边界清晰时新增；先对照 71 个目录查重 |
| `recon` / `web` / `api` / `devsecops` 等的自研补充 | 已落地 `recon-asset-intake`、`email-auth-review`、`web-*`、`graphql-security-review`、`grpc-security-review`、`websocket-realtime-review`、`api-gateway-review`、`cicd-pipeline-review`、`api-security` 等 | 同上；同一能力只保留一个 skill，优先改进现有 skill；剩余候选见 [`COVERAGE.md`](COVERAGE.md) §7 |

**B. 新类目评估（仅在出现真实需求时）**

若未来出现新的安全域（例如数据安全与隐私工程、AI 供应链、车联网等）：先按 §3.3「收与不收」确认有明确任务场景与可写清的验证方式，再在中英文 README 与本节登记类目 key、覆盖范围、候选 skill 名与优先级；落地时直接创建 `skills/<name>/SKILL.md`（扁平，不建类目目录、不建占位目录），并同步中英文 README、§3.1、§2 真实目录树与校验器测试。

### 3.3 收与不收

- **收**：有明确任务场景、可写清工作流与验证方式、与 Suncrow 或通用 OffSec 需求直接相关的主题。
- **收（内置快照）**：Suncrow 主仓 `skills/` 已有的内置 skill，整目录同步进来，不算新增自研 skill。
- **不收（与现有重复）**：与 `skills/` 现有 71 个 skill（11 个内置快照 + 60 个自研）功能重复的方向；重复时先复用或改进现有 skill，不再起新名。
- **不收（新增武器化 payload 为主）**：本仓不再新增 C2 / 红队基础设施搭建、持久化、钓鱼基础设施、webshell、凭据 dump 工具链等以攻击实操 payload 为主的自研 skill —— 不设此类目。主仓已内置的 `edr-bypass-re` 作为原样快照保留，其正文自带授权边界与隔离实验要求；它的存在不改变本仓「不新增武器化 payload」的收录原则。
- **不收（纯防御 / 合规百科）**：SOC、威胁狩猎、取证 / IR、检测工程、GRC / 合规 —— 目前没有具体 Suncrow 任务场景时不设类目；将来若出现具体场景，按「新增类目」流程单独评估。
- **不收（其它）**：社工话术、物理入侵、纯理论课程 / 考试题解。
- **节奏**：常规迭代按**批次**推进：每批同时评估 3–6 个边界清晰的方向，共享一次查重、文档同步、校验与实跑验证，避免每次只落 1 个 skill 的低效节奏；批内逐个走完「查重 → 重写 → 单测 → 校验」，整批通过后再统一同步 Suncrow。内置快照按主仓变更整目录同步，不按这个节奏拆开导入。
- **新增类目**：在 `README.md` 与 `README_EN.md` 的「Skill 目录 / Skill Catalog」加一个类别小节，在本文件 §3 登记；类目只是组织方式，不新建目录层级。上面「不收」的方向若将来要重新考虑，必须先在本文记录理由与授权 / 合规评估。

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
- 自研 skill 的 `scripts/` 必须纯离线、只读、可重复运行（不调用云 API、不执行模板、不依赖网络），在 `tests/` 有对应单测，并在 `SKILL.md` 写明运行命令、退出码与「输出是启发式候选」；脚本只做辅助检查，结论必须人工确认。
- 通用自研 skill 里的 Suncrow 专属资料以 `suncrow-*.md` 命名，明确是「Suncrow 模式」数据源。
- Suncrow 内置快照保留主仓原样布局，允许出现本仓自研约定之外的结构：单数 `reference.md`（`api-recon`）、`scripts/` 里的 `package.json` / `package-lock.json`、`wordlists/` 等；不强制迁移到 `references/`。

### 4.3 仓库根目录

| 路径 | 作用 |
|:---|:---|
| `README.md` | 简体中文（默认）：类目索引、与 Suncrow 的联动、安装、约定、上游吸收落点 |
| `README_EN.md` | English mirror：与 `README.md` 保持相同结构、计数和链接 |
| `skills/` | 扁平的 skill 发现根，只放 skill 目录（不含 README 等散文件）；可直接作为 `SUNCROW_SKILL_DIR` |
| `assets/banner.svg` | README 顶部横幅（自绘 SVG，无第三方素材） |
| `templates/SKILL.md` | 新 skill 模板 |
| `scripts/validate_skills.py` | 结构校验器（见 §6） |
| `tests/test_validate_skills.py` | 校验器单测（含「仓库自身必须通过」，32 个） |
| `tests/checker_test_support.py` | 测试辅助：按文件路径加载 `skills/*/scripts/*.py`（非测试模块，不产生 `__pycache__` 写入 `skills/`） |
| `tests/test_*.py`（60 个脚本单测文件） | 60 个自研 skill 的离线只读脚本单测 + 内置快照完整性护栏，共 500 个 unittest（32 校验器 + 16 serverless + 436 其余离线脚本 + 14 无线 + 2 快照）；逐个文件与用例数见 §2 目录树 |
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
- skill 目录下（含 `scripts/`）的 `.py` 文件必须能通过 `ast.parse` 语法解析（快照 `api-recon` 的脚本同样受检）；
- `skills/<name>/scripts/` 下的每个 `.py` 脚本都必须在本 skill 的 Markdown 中被点名；除 11 个 Suncrow 内置快照（`SNAPSHOT_SKILLS`）外，每个自研脚本还必须被至少一个 `tests/test_*.py` 引用（单测覆盖）；
- 不同 skill 的 `description` 过于相似时报错 / 警告（路由卫生）；
- `README.md` 与 `README_EN.md` 都链接了每个 skill，且不链接不存在的 skill；
- 两份 README、`AGENTS.md`、`docs/*.md` 中的相对链接都指向真实文件。

## 7. 新增一个 skill（落点清单）

1. **查重**：`skills/` 现有 71 个 skill（含 11 个 Suncrow 内置快照）、本仓自研 skill、第三方上游评估结论，以及 [`COVERAGE.md`](COVERAGE.md) 的覆盖矩阵与候选 backlog。
2. **定类目**：已有类目或新增类目（§3）。
3. **建目录**：`skills/<kebab-name>/SKILL.md`（从 `templates/SKILL.md` 复制填写）；按需建 `references/`（或 `scripts/`、`assets/`）。
4. **可执行验证路径**：能离线检查的写 `scripts/`（纯离线、只读，`tests/` 有单测，`SKILL.md` 写明命令与退出码），否则在 `references/` 给出可复现的检查配方（写明依赖的工具 / 执行 skill）；这是准入条件，只有清单的新 skill 不吸收。
5. **登记**：在 `README.md`「Skill 目录」与 `README_EN.md`「Skill Catalog」对应类别小节各加一行并标来源；若是新类目，同时更新本文 §3 与两份 README 的规划 / 已落地状态。
6. **来源**：若吸收自第三方上游，按 §5 写「维护信息」并更新 [`UPSTREAM.md`](UPSTREAM.md) 与 [`NOTICE`](../NOTICE)。
7. **校验**：

   ```powershell
   python scripts/validate_skills.py
   python -m unittest discover -s tests -p "test_*.py"
   ```

8. **验证**：在目标环境实际走通后，在正文「维护信息」记录日期、commit 与结果；未实跑就如实写「未实跑」。
9. **应用到 Suncrow**：按 README「与 Suncrow 的联动」方式 A 联调、方式 B 固化。

## 8. 变更结构时同步什么

- 重命名 / 删除 skill：改目录名与 `name`；同步中英文 README 类别小节、`docs/UPSTREAM.md` 落点（如涉及）、Suncrow 侧（如已应用）；重跑校验与测试。
- 增删类目：更新中英文 README 的类别小节、本文 §3；类目变化不影响 `skills/` 扁平结构。
- 新增文档 / 脚本 / 目录：更新本文 §2 的完整目录树与中英文 README 概览；测试数量变化同步本文 §2 的注释。
- 同步 Suncrow 内置快照：整目录同步（含脚本 / 参考资料 / 词表），更新 `docs/UPSTREAM.md` §1 的 commit 与日期，必要时更新 `NOTICE`，并重跑校验与测试。
- 本仓新增或修订 skill 并应用到 Suncrow：README「与 Suncrow 的联动」给出方式 A（挂载 / `SUNCROW_SKILL_DIR`）与方式 B（同步回主仓并提交）；两边都改时保持内容一致，部署脚本会 `git reset --hard origin/<branch>`。

## 9. 与 Suncrow 的联动（摘要）

- **加载方式**（已对照 Suncrow 主仓 `0a2b310`）：`server/pathconfine.go` `loadSkillsConfined` 扫描 skill 根目录一层——含 `SKILL.md` 的子目录与顶层 `.md` 文件；`config/config.go` `SkillDir()` 的优先级为 `SUNCROW_SKILL_DIR` > 配置 `skill_dir` > `<binary dir>/skills`；Docker Compose 默认挂载 `./skills:/app/skills`，`Dockerfile` 将 `skills/` 打进镜像 `/app/skills/`。
- **应用方式**：方式 A 让 Suncrow 直接指向本仓 `skills/`（环境变量或 Compose 挂载源），适合联调、保持单一来源；方式 B 把本仓 `skills/*` 同步回 Suncrow 主仓 `skills/` 并提交，适合发布与 Kali 部署固化。
- **边界**：当前两边没有自动同步；主仓 `scripts/deploy-kali.ps1` 会 `git reset --hard origin/<branch>`，未提交的对已跟踪文件的修改会在部署时被覆盖。内置快照来自 AGPL-3.0 的 Suncrow 主仓，保留原许可与署名；本仓自研内容 Apache-2.0。详见 README「与 Suncrow 的联动」与 `NOTICE`。

## 10. 外部优秀 skill 仓库结构对照（2026-12-22 复核）

对照对象均为当日查看的默认分支：

| 项目 | 目录结构 | 类目 / 分组方式 | 对我们的意义 |
|:---|:---|:---|:---|
| [anthropics/skills](https://github.com/anthropics/skills)（官方，commit `c82f95b`） | `skills/<name>/SKILL.md` 扁平 19 个目录；skill 内按需带 `scripts/`、`references/`、`LICENSE.txt`、主题资源等；根目录另有 `spec/`、`template/`、`THIRD_PARTY_NOTICES.md`、`.claude-plugin/marketplace.json` | 类目只在 README 介绍（Creative、Development、Enterprise、Document 等），**不建类目目录** | 与我们的扁平 `skills/` + `docs/` + `templates/` + `NOTICE` 最接近；skill 目录内允许自由资源布局 |
| [openai/skills](https://github.com/openai/skills)（README 已标注 deprecated，指向 `openai/plugins`，commit `49f948f`） | `skills/.curated/<name>/`、`skills/.system/<name>/` 等；现役 [openai/plugins](https://github.com/openai/plugins) 为 `plugins/<plugin>/skills/<skill>/SKILL.md` + `.codex-plugin/plugin.json`、`agents/openai.yaml` 等 | 隐藏目录是**信任 / 发布层级**（system / curated / experimental），不是安全域分类；插件仓库按 plugin 打包 | Suncrow 加载器只扫 `skills/` 一层，不能照搬 `.curated/` 或 `plugins/<plugin>/skills/` 嵌套；来源差异只能放文档 / 元数据 |
| [obra/superpowers](https://github.com/obra/superpowers)（commit `522986d`） | `skills/<name>/SKILL.md` 扁平 15 个目录；内部按需带 `references/`、`scripts/`；根目录有 `.claude-plugin` / `.codex-plugin` / `.cursor-plugin` 等多个客户端的适配层与 hooks / tests | 扁平，不按主题建目录 | 证明扁平根在几十个 skill 规模下是主流；跨客户端分发靠外层插件适配，而不是改变 `skills/` 布局 |
| [trailofbits/skills](https://github.com/trailofbits/skills)（commit `c8b8821`） | `plugins/<plugin>/skills/<skill>/SKILL.md` + `.claude-plugin/marketplace.json`；同仓有 `evals/`、CODEOWNERS、Makefile、pre-commit、AGENTS.md | 按 plugin 分组（marketplace 形态），不是纯 skill 库 | 嵌套来自插件市场打包，不能直接用于 Suncrow 的扁平发现；其 `evals/`、CODEOWNERS 等质量设施值得按需借鉴 |
| [Agent Skills 规范](https://agentskills.io/specification) | 单个 skill = 目录：`SKILL.md`（必填）+ `scripts/`、`references/`、`assets/` 等可选内容；`name` 必须与父目录同名、小写 kebab-case、≤64；`description` ≤1024；可选 `license` / `compatibility` / `metadata` / `allowed-tools` | 规范不规定类目目录 | 我们的 `skills/<name>/SKILL.md`、`references/`、`scripts/` 与校验器规则与规范一致 |

### 10.1 审查结论

1. **当前主干结构是对的，不需要改成类目目录**：Anthropic 官方与 superpowers 都采用扁平 `skills/<name>/`；OpenAI、Trail of Bits 的多层目录是插件市场 / 信任分级打包，不是单个 skill 库的分类法，而且 Suncrow 的 `loadSkillsConfined` 只扫 `skills/` 一层，嵌套会直接加载不到。
2. **规划类目不建空目录**：对照项目也只给真实存在的 skill 建目录；规划名放 §2.1 / §3.2 作为设计清单即可，落地时才创建 `skills/<name>/SKILL.md`，避免校验器报 `SKILL.md is missing` 与发现层噪声。
3. **Suncrow 规模上限是名称索引，不是目录层数**：`agent/deferred.go` 的 `SkillIndexBlock` 上限原为 `1200` 字节（`skillIndexMax`），59 个名字已占 1197 字节；第 11 批将其提升为 **2400 字节**（Suncrow commit `55455cd8`）。按该函数「`name` + `, ` 分隔符」的拼接方式静态计算，当前 71 个名字共 **1484 字节**，余量 **916 字节**，名称索引不再截断（超过上限时仍按名字边界截断并提示 `(+N more, all listed in the Skill tool)`）。另一处限制来自 `norma/skill`（`BaaRai/Norma v0.4.14`，已用真实 `skill.LoadDir` 在 Kali 上实测）：`Skill` 工具提示的 `maxSkillListingChars = 8000`、`maxSkillDescChars = 500`；此前 42 个 skill 对同一 agent 全部可见的实测中，只有字母序前 17 个带描述、其余仅显示名字；现为 71 个且未重新实测，预算只会更紧。Suncrow 默认仅给 `pentest` / `worker` 播种 `api-recon`，其余 skill 按 agent 手动开启，因此实际应按 agent 控制开启数量（见 README「与 Suncrow 的联动」）。
4. **值得后续补的不是目录，而是分发与质量层**：
   - 分发：若以后需要一键安装到 Claude Code / Codex / Cursor，可像 superpowers / Trail of Bits 那样在仓库根加客户端插件 manifest 作为外层包装，`skills/` 保持扁平不变。
   - 许可随行：Anthropic / OpenAI 在每个 skill 内放 `LICENSE.txt`，方便单个 skill 单独复制；我们为保持 Suncrow 快照与主仓 30/30 字节一致，把 AGPL 全文与 Suncrow NOTICE 放在 `licenses/` + `NOTICE`。单独复制某个内置快照目录时，需同时附带 `licenses/AGPL-3.0.txt` 与 `licenses/Suncrow-NOTICE.txt`；如果以后不再要求快照字节一致，可再考虑在快照内加许可文件。
   - 质量：可像 Trail of Bits 那样为自研 skill 增加 `evals/` 回归用例（尤其是 `vuln-triage`、`pentest-report`、`llm-app-security-review`），当前已有 validator + 500 个单测（32 个校验器单测 + 16 个 `cloud-serverless-review` 脚本单测 + 436 个其余离线脚本单测 + 14 个无线脚本单测 + 2 个内置快照 SHA-256 完整性单测）+ CI，evals 属可选增强。
