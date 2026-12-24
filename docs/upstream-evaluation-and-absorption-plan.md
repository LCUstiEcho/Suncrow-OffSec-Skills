# 上游安全 Skill 仓库评估与吸收方案（v2 · 已落地）

> 评估日期：2026-12-22（同日追加 Suncrow 内置 skills 快照同步；随后落地首批 P1 自研 `web-authz-review`、`supply-chain-intake-review`，并一次落地原规划的其余 18 个目录；覆盖复盘后又补齐 `web-injection-review`、`web-xss-review`、`cicd-pipeline-review` 与 Agentic / MCP 检查表；2026-12-23 完成可执行层、参考层、无线安全评审、数据库安全姿态评审、DNS 安全姿态评审、GraphQL 安全姿态评审，以及一批 4 个客户端 / API / 中间件姿态评审；2026-12-24 完成第九批：一次补齐 WebSocket / 实时接口、云网络暴露、容器镜像仓库、容器运行时 4 个姿态评审；2026-12-24 完成第十批：一次补齐 Kubernetes 控制面、OAuth 2.0 / OIDC 客户端与 scope、API 网关 / WAF、UEFI Secure Boot 4 个姿态评审；2026-12-24 完成第十一批：一次补齐 VPN 与远程接入、网络设备配置、服务网格、虚拟化平台 4 个姿态评审，并把 Suncrow 名称索引上限由 1200 提到 2400 字节；2026-12-24 完成第十二批：一次补齐企业 PKI / CA、Git 平台组织治理、VoIP / SIP、远程桌面 4 个姿态评审；2026-12-24 完成第十三批：一次补齐特权访问管理（PAM）、备份与恢复韧性、网络准入控制（NAC / 802.1X）、MDM 与 BYOD 4 个姿态评审，落地状态见 §0，逐主题覆盖见 `docs/COVERAGE.md`）
> 适用仓库：`LCUstiEcho/Suncrow-OffSec-Skills`
> 评估对象：
> - A：<https://github.com/Hi-FullHouse/CyberSecurity-Skills>
> - B：<https://github.com/mukul975/Anthropic-Cybersecurity-Skills>
> - C：<https://github.com/Pa55w0rd/secknowledge-skill>

## 0. 落地状态（2026-12-22）

### 0.1 最终决定

- **双轨定位**：面向 Suncrow 的专属 skill + 任何 skills 兼容 agent 可用的通用 skill。
- **命名以能力为准**：只有离开 Suncrow 就不成立的 skill 才带 `suncrow-` 前缀（当前只有 `suncrow-scan-ops`）；
  通用 skill 用中性名：`vuln-triage`、`pentest-report`、`llm-app-security-review`、`web-authz-review`、`supply-chain-intake-review` 等共 60 个（完整清单见 README）。通用 skill 检测到 Suncrow 时
  优先用其接口 / 字段（正文里的「Suncrow 模式」），否则用导出的 JSON / CSV / 文本走通用流程。
- **格式向 Suncrow 原生 skill 看齐**：`skills/<name>/SKILL.md` 扁平布局；frontmatter 只写 `name` + `description`
  （可选客户端支持的 `allowed-tools` / `mcps` / `metadata`）。**不引入私有 schema**：不写 `category` / `suncrow` /
  `tags` / `version` / `verified` / `suncrow_commit`，也不强制固定标题或固定子目录白名单。
- **分类组织**：`skills/` 保持扁平（与原生及客户端发现方式一致），类别在 `README.md` 分节维护：
  已落地 20 个类目——运维 Ops、侦察 Recon、漏洞研判 Vuln、报告 Report、Web 安全、API 安全、代码审计、
  供应链安全、CI/CD 与 DevSecOps、二进制与逆向、LLM / Agent 安全、云与云原生、网络与内网、身份与目录服务、移动与客户端、
  密码学与密钥、数据库安全、DNS 与域名安全、中间件 Middleware、硬件 / IoT / OT；共 71 个 skill（11 个内置快照 + 60 个本仓自研）。
- **Suncrow 内置快照**：Suncrow 主仓当前在用的 11 个内置 skill 已原样复制到本仓 `skills/<name>/`
  （基线 commit `0a2b310`，2026-12-22，30 个文件逐文件 SHA-256 一致），保留原名、正文、脚本与参考资料；
  这是唯一原样复制的内容，第三方上游 A / B / C 仍只作参考源。
- **信息放对位置**：类别 → README；Suncrow 基线（commit + 日期）、验证状态、上游来源 → 正文「维护信息」小节。
- **上游策略**：三库都只作参考源，不 vendor、不挂 submodule、不复制脚本；C 在许可明确前不复制任何正文。
  只吸收：格式 / 工程化思路（B）、证据纪律与懒加载 references 方法论（C）、选题思路（A / B）。
- **许可**：本仓自研内容采用 **Apache-2.0**（根 `LICENSE`）；Suncrow 内置快照保留主仓的 AGPL-3.0
  许可与原署名（其中改写自第三方 MIT / Apache-2.0 的部分保留原署名），不改为 Apache-2.0；边界见 `NOTICE`，
  随附许可副本 `licenses/AGPL-3.0.txt`、`licenses/Suncrow-NOTICE.txt` 原样来自 Suncrow。

### 0.2 已落地内容

| 路径 | 定位 | 内容 |
|:---|:---|:---|
| `skills/suncrow-scan-ops/` | Suncrow 专属（仅此保留 `suncrow-` 前缀） | 部署、验证、排障、回滚；`references/deploy-contract.md`、`references/troubleshooting.md` |
| `skills/vuln-triage/` | 通用（Suncrow 优先） | finding 证据研判；`references/suncrow-finding-model.md`（Suncrow 数据源）、`references/triage-rubric.md`（通用规则） |
| `skills/pentest-report/` | 通用（Suncrow 优先） | 交付报告；`references/suncrow-report-pipeline.md`（Suncrow 原生报告/导出）、`references/report-structure.md`（通用版式） |
| `skills/llm-app-security-review/` | 通用（与 Suncrow 无关） | LLM / Agent 授权评审；`references/test-matrix.md`、`references/severity-report.md` |
| `skills/web-authz-review/` | 通用（与 Suncrow 无关） | Web 授权评审方法论；`references/test-matrix.md`（六维度检查表）、`references/evidence-report.md`（权限矩阵 / 证据 / 定级 / 发现模板） |
| `skills/supply-chain-intake-review/` | 通用（与 Suncrow 无关） | 供应链引入尽调；`references/intake-checklist.md`（按制品类型检查表）、`references/provenance-license.md`（来源 / 许可 / 四档结论 / 记录模板） |
| `skills/recon-asset-intake/` | 通用（Suncrow 优先） | 侦察结果归一化与导入；`references/normalization-and-intake.md`、`references/suncrow-asset-intake.md`（Suncrow 只读资产 MCP / REST，基线 `ad52a438`） |
| `skills/cloud-iam-review/`、`cloud-storage-review`、`cloud-container-review`、`cloud-iac-review` | 通用（与 Suncrow 无关） | 云 IAM、存储、容器工作负载、IaC 评审；各带 `references/*-checklist.md` |
| `skills/cloud-serverless-review/` | 通用（与 Suncrow 无关） | Serverless / FaaS 评审；`references/serverless-review-checklist.md`、`references/verification-and-remediation.md`、`scripts/check_serverless_config.py`（离线模板检查，`--json` / `--fail-on` / `--list-rules`，16 个单测）；另见 §0.5 与 §0.10 |
| `skills/network-service-review/`、`network-internal-review` | 通用（与 Suncrow 无关） | 网络服务暴露评审、内网分区与东西向可达性；各带 `references/*-checklist.md` |
| `skills/wireless-security-review/` | 通用（与 Suncrow 无关） | Wi-Fi / BLE 只读姿态评审；`references/wireless-review-checklist.md`、`scripts/check_wireless_posture.py`（离线 Wi-Fi / BLE 姿态检查，含 `WIFI-INCOMPLETE-POSTURE` / `BLE-INCOMPLETE-POSTURE` 完整性规则，14 个单测）；另见 §0.8 |
| `skills/database-security-review/` | 通用（与 Suncrow 无关） | 数据库引擎级安全姿态评审；`references/database-review-checklist.md`、`references/verification-and-remediation.md`、`scripts/check_database_posture.py`（离线只读姿态检查，18 条规则、`--json` / `--fail-on` / `--list-rules`，9 个单测）；另见 §0.13 |
| `skills/dns-security-review/` | 通用（与 Suncrow 无关） | DNS 与域名安全姿态评审；`references/dns-review-checklist.md`、`references/verification-and-remediation.md`、`scripts/check_dns_posture.py`（离线只读姿态检查，22 条规则、`--json` / `--fail-on` / `--list-rules`，12 个单测）；另见 §0.14 |
| `skills/graphql-security-review/` | 通用（与 Suncrow 无关） | GraphQL schema / 配置姿态评审；`references/graphql-review-checklist.md`、`references/verification-and-remediation.md`、`scripts/check_graphql_posture.py`（离线只读姿态 / SDL 检查，29 条规则、`--json` / `--fail-on` / `--list-rules`，15 个单测）；另见 §0.15 |
| `skills/electron-security-review/`、`browser-extension-review` | 通用（与 Suncrow 无关） | Electron 桌面应用与浏览器扩展 manifest 只读姿态评审；各带 2 份 references 与离线只读脚本 `check_electron_posture.py`（31 条规则、13 个单测）/ `check_extension_manifest.py`（22 条规则、12 个单测）；另见 §0.16 |
| `skills/grpc-security-review/`、`message-broker-review` | 通用（与 Suncrow 无关） | gRPC 服务与消息中间件（Kafka / RabbitMQ / Pulsar / NATS）只读姿态评审；各带 2 份 references 与离线只读脚本 `check_grpc_posture.py`（23 条规则、12 个单测）/ `check_broker_posture.py`（25 条规则、12 个单测）；`message-broker-review` 属新类目 `middleware`；另见 §0.16 |
| `skills/websocket-realtime-review/`、`cloud-network-review`、`container-registry-review`、`container-runtime-review` | 通用（与 Suncrow 无关） | WebSocket / 实时接口、云网络暴露、容器镜像仓库与容器运行时只读姿态评审；各带 2 份 references 与离线只读脚本 `check_websocket_posture.py`（31 条规则、14 个单测）/ `check_cloud_network_posture.py`（28 条规则、13 个单测）/ `check_registry_posture.py`（27 条规则、14 个单测）/ `check_container_runtime_posture.py`（31 条规则、10 个单测）；分别归 `api` / `cloud` / `supply-chain` / `cloud` 类目；另见 §0.17 |
| `skills/kubernetes-control-plane-review/`、`oauth-scope-review`、`api-gateway-review`、`uefi-secure-boot-review` | 通用（与 Suncrow 无关） | Kubernetes 控制面、OAuth 2.0 / OIDC 客户端与 scope、API 网关 / WAF、UEFI Secure Boot 只读姿态评审；各带 2 份 references 与离线只读脚本 `check_k8s_control_plane_posture.py`（39 条规则、10 个单测）/ `check_oauth_scope_posture.py`（34 条规则、11 个单测）/ `check_api_gateway_posture.py`（45 条规则、12 个单测）/ `check_uefi_posture.py`（37 条规则、11 个单测）；分别归 `cloud` / `identity` / `api` / `hardware` 类目；另见 §0.18 |
| `skills/vpn-remote-access-review/`、`network-device-config-review`、`service-mesh-review`、`virtualization-platform-review` | 通用（与 Suncrow 无关） | VPN 与远程接入、网络设备配置基线、服务网格、虚拟化平台只读姿态评审；各带 2 份 references 与离线只读脚本 `check_vpn_posture.py`（46 条规则、11 个单测）/ `check_network_device_config.py`（52 条规则、10 个单测）/ `check_service_mesh.py`（64 条规则、8 个单测）/ `check_virtualization_platform.py`（62 条规则、8 个单测）；分别归 `network` / `network` / `cloud` / `cloud` 类目；另见 §0.19 |
| `skills/pki-ca-review/`、`git-platform-review`、`voip-sip-review`、`remote-desktop-review` | 通用（与 Suncrow 无关） | 企业 PKI / CA、Git 平台组织治理、VoIP / SIP、远程桌面（RDP / VNC / RDS / VDI）只读姿态评审；各带 2 份 references 与离线只读脚本 `check_pki_ca.py`（58 条规则、8 个单测）/ `check_git_platform.py`（65 条规则、8 个单测）/ `check_voip_posture.py`（59 条规则、8 个单测）/ `check_remote_desktop_posture.py`（49 条规则、8 个单测）；分别归 `identity` / `devsecops` / `network` / `network` 类目；另见 §0.20 |
| `skills/privileged-access-review/`、`backup-resilience-review`、`network-access-control-review`、`mdm-byod-review` | 通用（与 Suncrow 无关） | 特权访问管理（PAM）、备份与恢复韧性、网络准入控制（NAC / 802.1X）、MDM 与 BYOD 只读姿态评审；各带 2 份 references 与离线只读脚本 `check_pam_posture.py`（66 条姿态规则）/ `check_backup_posture.py`（62 条姿态规则）/ `check_nac_posture.py`（63 条姿态规则）/ `check_mdm_posture.py`（65 条姿态规则），见 §0.21 |
| `skills/identity-ad-review/`、`identity-sso-review` | 通用（与 Suncrow 无关） | Active Directory / 混合 Entra ID、SSO / IdP 应用联邦；各带一份检查表 |
| `skills/mobile-android-review/`、`mobile-ios-review`、`client-storage-review` | 通用（与 Suncrow 无关） | Android / iOS 应用评审、跨平台客户端本地存储；各带一份检查表 |
| `skills/crypto-jwt-review/`、`crypto-tls-review`、`crypto-secrets-review` | 通用（与 Suncrow 无关） | JWT 与令牌、TLS 与证书、密钥与凭据管理；各带一份检查表 |
| `skills/hardware-firmware-review/`、`iot-device-review`、`ot-network-review` | 通用（OT 需书面授权与安全计划） | 固件静态评审、IoT 系统评审、OT / ICS 安全优先评审；各带一份检查表 |
| `skills/<name>/`（11 个内置快照） | Suncrow 主仓内置 skills 的原样快照 | `api-recon`、`api-security`、`bbot-recon`、`codeaudit`、`edr-bypass-re`、`ghidra`、`patch-diff`、`playwright-cli`、`rea`、`scopesentry`、`third-party-code-review`；含 `api-recon/scripts`、`wordlists` 与 `playwright-cli/references`；来源与许可见 `docs/UPSTREAM.md` §1 与 `NOTICE` |
| `scripts/validate_skills.py` + `tests/test_validate_skills.py` + `tests/test_serverless_config_checker.py` + `.github/workflows/validate.yml` | 护栏与 CI | 校验器查标准项：`name`==目录名、kebab-case、`description` 非空且 ≤1024、skill 内所有 Markdown 的相对链接与引用文件存在、`references/` 文件被提及（警告）、secret 模式、`skills/` 下 `.py` 语法（`ast.parse`）、描述相似度提示、README 索引一致、仓库文档相对链接有效；CI 锁定 `pyyaml==6.0.3` |
| `templates/SKILL.md`、`AGENTS.md`、`README.md`、`README_EN.md`、`docs/STRUCTURE.md` | 模板与约定 | 原生风格模板、维护约定、中英文按类别分节的目录、与 Suncrow 的联动 |
| `LICENSE`、`NOTICE`、`docs/UPSTREAM.md` | 许可与上游登记 | 自研内容 Apache-2.0；Suncrow 内置快照登记 + 第三方上游快照、许可、复核日志 |

### 0.3 验证状态（诚实记录）

- 仓库校验：`python scripts/validate_skills.py` → 71 skills / 0 error / 0 warning；
  `python -m unittest discover -s tests -p "test_*.py"` → 500 tests OK（32 个校验器单测 + 16 个 `cloud-serverless-review` 脚本单测 + 436 个其余离线脚本单测 + 14 个无线脚本单测 + 2 个内置快照完整性单测）。
- 可执行层第一批：`check_serverless_config.py` 在 `tests/test_serverless_config_checker.py` 的夹具模板上离线实跑通过（16 个单测），**未在真实云账号实跑**；`web-authz-review/references/race-and-state-review.md` 的 curl / playwright-cli 配方为示例命令，**未在真实目标实跑**。
- 可执行层第二批：其余 31 个自研 skill 各新增 1 个离线只读检查脚本与单测（共 31 个测试文件 / 140 个用例），只在仓库夹具上离线实跑通过，**未在真实目标、真实云账号、真实队列、真实域、真实 OT / IoT 设备或真实集群上实跑**；输出为启发式候选，不替代动态验证。详见 §0.6。
- 参考层第三批：4 篇自写 reference（CSP / WAF 策略评审、后量子迁移就绪度、HSM / 密钥硬件、LLM 红队工具评测）为方法论文档，**未做实验验证、未在真实环境实跑**；validator 新增「脚本须被本 skill 文档点名 + 自研脚本须被 tests 引用」两条约束（校验器单测 26 → 30）。详见 §0.7。
- 无线安全第四批（含 Wi-Fi / BLE 可执行补强与完整性规则）：`wireless-security-review` 的 Wi-Fi / BLE 检查表为自研方法论，**未做实验验证**；`check_wireless_posture.py` 只在仓库夹具上离线实跑通过（14 个单测），**未在真实无线环境、真实 AP 或真实 BLE 设备上实跑**，且不扫描射频、不连接 AP / BLE 设备。详见 §0.8。
- 数据库安全第五批：`database-security-review` 的检查表与修复模板为自研方法论，**未做实验验证**；`check_database_posture.py` 只在仓库夹具上离线实跑通过（18 条规则、9 个单测），**未在真实数据库实例上实跑**，且不连接数据库、不执行查询、不尝试认证、不导出数据、不做口令猜测。详见 §0.13。
- DNS 安全第六批：`dns-security-review` 的检查表与修复模板为自研方法论，**未做实验验证**；`check_dns_posture.py` 只在仓库夹具上离线实跑通过（22 条规则、12 个单测），**未在真实域名 / 区域 / 解析器上实跑**，且不发送 DNS 查询、不尝试区域传送、不做字典爆破、不改记录。详见 §0.14。
- GraphQL 安全第七批：`graphql-security-review` 的检查表与修复模板为自研方法论，**未做实验验证**；`check_graphql_posture.py` 只在仓库夹具上离线实跑通过（29 条规则、15 个单测），**未在真实 GraphQL 服务 / 端点 / schema registry 上实跑**，且不发送 GraphQL 请求、不执行 introspection、不调用 mutation / subscription、不改配置。详见 §0.15。
- 客户端 / API / 中间件第八批：`electron-security-review`、`browser-extension-review`、`grpc-security-review`、`message-broker-review` 的检查表与修复模板为自研方法论，**未做实验验证**；四个离线只读脚本只在仓库夹具上实跑通过（分别 31 / 22 / 23 / 25 条规则，13 / 12 / 12 / 12 个单测，共 49 个），**未在真实 Electron 应用、浏览器扩展、gRPC 服务或消息中间件集群上实跑**，且不启动应用、不加载扩展、不建 channel、不连 broker。详见 §0.16。
- 实时接口 / 云网络 / 镜像仓库 / 容器运行时第九批：`websocket-realtime-review`、`cloud-network-review`、`container-registry-review`、`container-runtime-review` 的检查表与修复模板为自研方法论，**未做实验验证**；四个离线只读脚本只在仓库夹具上实跑通过（分别 31 / 28 / 27 / 31 条规则，14 / 13 / 14 / 10 个单测，共 51 个），**未在真实 WebSocket 服务、云账号 / VPC、容器镜像仓库或 Docker / Podman / containerd 宿主机上实跑**，且不建立连接、不调用云 API、不登录仓库、不连接 runtime socket。详见 §0.17。
- Kubernetes 控制面 / OAuth scope / API 网关 / UEFI Secure Boot 第十批：`kubernetes-control-plane-review`、`oauth-scope-review`、`api-gateway-review`、`uefi-secure-boot-review` 的检查表与修复模板为自研方法论，**未做实验验证**；四个离线只读脚本只在仓库夹具上实跑通过（分别 39 / 34 / 45 / 37 条规则，10 / 11 / 12 / 11 个单测，共 44 个），**未在真实 Kubernetes 集群、真实 OAuth / OIDC 授权服务器或客户端、真实 API 网关 / WAF 或真实 UEFI 固件 / 主机上实跑**，且不调用 Kubernetes API、不读 Secret、不连 etcd / kubelet、不发起登录流程、不调用 introspection / 撤销令牌、不探测 redirect URI、不发流量、不调网关管理 API、不探测 WAF 规则、不读写固件、不调用 TPM。详见 §0.18。
- VPN 与远程接入 / 网络设备配置 / 服务网格 / 虚拟化平台第十一批：`vpn-remote-access-review`、`network-device-config-review`、`service-mesh-review`、`virtualization-platform-review` 的检查表与修复模板为自研方法论，**未做实验验证**；四个离线只读脚本只在仓库夹具上实跑通过（分别 46 / 52 / 64 / 62 条规则，11 / 10 / 8 / 8 个单测，共 37 个），**未在真实 VPN 网关、真实网络设备、真实服务网格集群或真实虚拟化平台上实跑**，且不连接网关 / 设备 / 集群 / 平台，不发起握手、不执行 CLI、不探测 Envoy admin 或 VNC、不修改任何配置。详见 §0.19。
- 企业 PKI / CA / Git 平台组织治理 / VoIP / SIP / 远程桌面第十二批：`pki-ca-review`、`git-platform-review`、`voip-sip-review`、`remote-desktop-review` 的检查表与修复模板为自研方法论，**未做实验验证**；四个离线只读脚本只在仓库夹具上实跑通过（分别 58 / 65 / 59 / 49 条规则，8 / 8 / 8 / 8 个单测，共 32 个），**未在真实 CA / AD CS / EJBCA、真实 GitHub / GitLab / Bitbucket / Gitea 组织、真实 PBX / SBC / SIP trunk 或真实 RDP / VNC / RDS / VDI 环境上实跑**，且不连接 CA / Git 平台 / PBX / SBC / RDP / VNC，不申请证书、不调用平台 API、不注册分机、不发起呼叫、不认证、不改任何配置。详见 §0.20。
- 特权访问管理 / 备份与恢复韧性 / 网络准入控制 / MDM 与 BYOD 第十三批：`privileged-access-review`、`backup-resilience-review`、`network-access-control-review`、`mdm-byod-review` 的检查表与修复模板为自研方法论，**未做实验验证**；四个离线只读脚本只在仓库夹具上实跑通过（分别 67 / 63 / 64 / 66 条规则，8 / 8 / 8 / 8 个单测，共 32 个），**未在真实 PAM 保管库、真实备份平台、真实 NAC / RADIUS 或真实 MDM 租户上实跑**，且不连接保管库 / 备份服务器 / NAC 或 RADIUS / MDM API、不签出或轮换凭据、不触发备份或恢复、不发起 802.1X / EAP 握手、不注册或擦除设备。详见 §0.21。
- Suncrow 内置快照：2026-12-22 从主仓 `0a2b310` 的 `skills/` 复制 11 个目录 / 30 个文件到本仓 `skills/`，
  逐文件 SHA-256 与源一致（30/30），暂存后的 Git blob 哈希也一致（30/30）；`.gitattributes` 对 4 个上游为 CRLF 的
  文件禁用换行转换以保持字节一致；`tests/test_snapshot_fidelity.py` 锁定 30 个文件的 SHA-256 与文件集合，作为防削弱回归护栏；
  是原样快照，未做功能实跑；主仓 `skills/` 最近变更为 `a7a4681`（2026-12-05）。
- Suncrow 相关 skill：`vuln-triage` / `pentest-report` / `suncrow-scan-ops` 对照主仓 `6a07e5a`，`recon-asset-intake` 对照主仓 `ad52a438`（均 2026-12-22 **静态核对**）；**尚未在已部署实例或 operator 的 Kali 主机上实跑**，正文「维护信息」如实标注，没有声称已实跑。
- `llm-app-security-review`：自研方法论，未做实验验证；外部框架只链接官方页面作映射参考。
- `web-authz-review`、`supply-chain-intake-review`：自研方法论与清单，未做实验验证，无上游文本复制；外部框架 / 项目只链接官方页面作映射参考。
- 其余 18 个自研 skill（`recon-asset-intake`、`cloud-*` ×4、`network-*` ×2、`identity-*` ×2、`mobile-android-review`、`mobile-ios-review`、`client-storage-review`、`crypto-*` ×3、`hardware-firmware-review`、`iot-device-review`、`ot-network-review`）：自研方法论与检查表，**未做实验验证**，无上游文本复制；外部文档只作概念映射并链接官方页面。
- 覆盖复盘补齐的 3 个自研 skill：`web-injection-review`（`references/injection-checklist.md`、`verification-and-evidence.md`）、`web-xss-review`（`references/xss-checklist.md`）、`cicd-pipeline-review`（`references/cicd-review-checklist.md`）与 `llm-app-security-review/references/agentic-mcp-checklist.md`：自研方法论与检查表，**未做实验验证**，无上游文本复制；外部文档只作概念映射并链接官方页面。
- 上游基线：A `67d35c0`（MIT）、B `87435c9`（Apache-2.0）、C `078de3b`（无 LICENSE 文件，仅登记不复用正文）；
  复核周期每季度一次，只做人工 diff，不自动合并。原文的 Phase 0–3 记录保留在 §7 备查，实际落地以本节为准。

### 0.4 上游吸收的 skill 怎么放

- **不设单独的「上游目录」**：不建 `vendor/`、`third_party/`、`upstream/`，不挂 submodule。第三方上游（A / B / C）吸收的内容一律按本仓规范**重写成自有 skill**，直接放进 `skills/<name>/`；Suncrow 内置 skill 是唯一例外——整目录**原样复制**进 `skills/<name>/`，保留原名与原内容，来源见 `docs/UPSTREAM.md` §1 与 `NOTICE`。
- **名字用能力名**：`<域>-<能力>` 的 kebab-case（如 `web-authz-review`、`api-authz-review`、`recon-subdomain-mapping`），不带 `upstream-` / 来源前缀；只有 Suncrow 专属才带 `suncrow-`。
- **类别决定落点**：按 README 的类别分节登记（`recon` / `web` / `api` / `vuln` / `report` / `llm-security` / `code-audit` / `supply-chain` / `cloud` / `ops`）；没有合适类别先加类别。目录本身仍扁平（`skills/<name>/SKILL.md`）。
- **来源写在正文「维护信息」**，同时登记到 `docs/UPSTREAM.md`：
  - 复用原文/改写：`Derived from <owner>/<repo> (<license>, commit <sha>)`，并按许可保留版权 / NOTICE / 变更说明；
  - 只参考思路、未复制文本：`Inspired by <repo> (reference only, no text copied)`。
  - Suncrow 内置快照不改写正文；来源、commit、复制日期、许可与第三方署名统一登记在 `docs/UPSTREAM.md` §1 与 `NOTICE`。
- **按上游许可决定做法**：
  - A（MIT）：可复用但需保留版权与许可声明；默认仍重写，不复制 webshell / 持久化等 payload 文本。
  - B（Apache-2.0）：可复用但需 NOTICE 与变更说明；不复制其带缺陷的 `scripts/`，安装命令必须重新核实。
  - C（无 LICENSE 文件）：**不复制任何正文 / references**；只允许把自己的理解用自有措辞写进方法论（证据纪律、假设/确认分级、授权边界、懒加载 references、测试矩阵），并标注参考来源链接。
- **一个主题只落一个 skill**：Suncrow 主仓的 11 个内置 skill 已作为快照在本仓 `skills/`，新增前直接对照本仓 71 个 skill（含内置快照）与 `docs/COVERAGE.md` 查重，重复的方向不再造新 skill；同一主题有 Suncrow 数据源时，作为该通用 skill 的「Suncrow 模式」写进 references，不另起 `suncrow-*` skill。

已发生的吸收与落点（均为自写文本，未复制上游正文）：

| 上游 | 吸收内容 | 落点 |
|:---|:---|:---|
| A | 报告结构、漏洞评级与扫描清单的**选题方向** | `skills/pentest-report/references/report-structure.md`、`skills/vuln-triage/references/triage-rubric.md`（自写）；`recon` 类目已由 `recon-asset-intake` 落地 |
| B | `SKILL.md` 作者规范与校验思路（name==目录名、description 长度、断链检查、描述碰撞检查） | `templates/SKILL.md`、`scripts/validate_skills.py`、`tests/`、README「Skill 约定」；B 的可执行脚本未复用，自写脚本见 §0.5 |
| C | 引用即证据、假设/确认分级、授权边界、懒加载 `references/` 方法论（未复制文本） | 各自研 skill 的「Evidence and uncertainty」与 `skills/llm-app-security-review/references/test-matrix.md`、`severity-report.md` |
| A / B | 无线安全（Wi-Fi / BLE）的**选题方向**（未复制文本） | `skills/wireless-security-review/`：自写姿态评审、检查表与离线 Wi-Fi / BLE 姿态脚本，见 §0.8 |
| A / B | 数据库安全评估、数据库安全与加密、数据库 PAM 的**选题方向**（未复制文本） | `skills/database-security-review/`：自写姿态评审、两份 references 与离线 18 条规则姿态脚本，见 §0.13 |
| A / B | DNS 枚举、子域发现、DNS 枚举与区域传送的**选题方向**（未复制文本） | `skills/dns-security-review/`：自写姿态评审、两份 references 与离线 22 条规则姿态脚本，见 §0.14 |
| A / B | GraphQL 与微服务 API 安全、GraphQL 安全评估 / introspection / depth-limit 的**选题方向**（未复制文本） | `skills/graphql-security-review/`：自写 posture 评审、两份 references 与离线 29 条规则姿态 / SDL 脚本，见 §0.15 |
| A / B | Electron、浏览器扩展、gRPC、消息队列 / 消息中间件的**选题方向**（未复制文本） | `skills/electron-security-review/`、`skills/browser-extension-review/`、`skills/grpc-security-review/`、`skills/message-broker-review/`：自写 posture 评审、各两份 references 与离线 31 / 22 / 23 / 25 条规则脚本，见 §0.16 |
| 本仓缺口复盘（A / B 主题映射） | VPN 与远程接入、网络设备配置、服务网格、虚拟化平台的**姿态评审方向**（未复制文本） | `skills/vpn-remote-access-review/`、`skills/network-device-config-review/`、`skills/service-mesh-review/`、`skills/virtualization-platform-review/`：自写姿态评审、各两份 references 与离线 46 / 52 / 64 / 62 条规则脚本，见 §0.19 |
| 本仓缺口复盘（A / B 主题映射） | 企业 PKI / CA、Git 平台组织治理、VoIP / SIP、远程桌面的**姿态评审方向**（未复制文本） | `skills/pki-ca-review/`、`skills/git-platform-review/`、`skills/voip-sip-review/`、`skills/remote-desktop-review/`：自写姿态评审、各两份 references 与离线 58 / 65 / 59 / 49 条规则脚本，见 §0.20 |
| 本仓缺口复盘（A / B 主题映射） | 特权访问管理（PAM）、备份与恢复韧性、网络准入控制（NAC / 802.1X）、MDM 与 BYOD 的**姿态评审方向**（未复制文本） | `skills/privileged-access-review/`、`skills/backup-resilience-review/`、`skills/network-access-control-review/`、`skills/mdm-byod-review/`：自写姿态评审、各两份 references 与离线 67 / 63 / 64 / 66 条规则脚本，见 §0.21 |
另：Suncrow 主仓内置的 11 个 skill 以**原样快照**复制进本仓 `skills/<name>/`（不属于上表 A/B/C 的吸收，见 `docs/UPSTREAM.md` §1）；Suncrow 一侧的加载方式与双向同步约定见 `README.md`「与 Suncrow 的联动」。

### 0.5 可执行层补强（第一批，2026-12-23）

**问题**：此前的 31 个自研 skill 都是「方法论 / 路由 / 证据 / 报告」层，`scripts/` 为 0——能告诉 agent「测什么、怎么证」，
但不提供可直接执行的辅助检查；相对上游 B 的 `scripts/agent.py` 等可执行资产，这是执行层的净减少（Suncrow 自身的执行能力来自 host tools / MCP / browser，不来自 skill 文本）。

**准入规则（自本批起）**：每个新自研 skill 必须给出一条**可执行验证路径**——

- 仓库内自测过的 `scripts/`：纯离线、只读、可重复运行（不调用云 API、不执行模板、不依赖网络），在 `tests/` 有单测，
  `SKILL.md` 写明运行命令、退出码与「输出是启发式候选必须人工确认」；
- 或在 `references/` 给出可复现的检查配方（写明依赖的工具 / 执行 skill），如 `curl` 并发请求、`playwright-cli` 操作步骤。

**第一批落地**：

| 落点 | 内容 | 验证 |
|:---|:---|:---|
| `skills/cloud-serverless-review/`（新 skill，cloud 类目） | 事件源信任边界、执行角色、环境变量与密钥、层 / 依赖、触发器鉴权、并发 / 重试 / 幂等、出站、日志；`references/serverless-review-checklist.md`、`references/verification-and-remediation.md`、`scripts/check_serverless_config.py`（SAM / CloudFormation / `serverless.yml`） | 16 个单测（`tests/test_serverless_config_checker.py`）离线实跑通过；**未在真实云账号实跑** |
| `skills/web-authz-review/references/race-and-state-review.md`（既有 skill 加深） | 状态机建模、竞态类别 `RACE-ST1…ST10`、curl 并发 / playwright-cli 双击与双标签 / 幂等重放 / 状态跳步配方、证据判定、定级与根因修复 | 配方为示例命令，**未在真实目标实跑**；`test-matrix.md` 的 `WEB-BL2` / `WEB-BL3` 已指向它 |
| `scripts/validate_skills.py` | 新增：`skills/` 下 `.py` 文件必须通过 `ast.parse`（覆盖快照 `api-recon` 的脚本） | 校验器单测 +2（共 26 个，第三批后为 30 个） |

**不做什么**：不复制上游 `scripts/`；脚本不替代人工确认、不调用云 API、不触发函数。
**仓库状态**：43 个 skill（11 个 Suncrow 内置快照 + 32 个本仓自研）、17 个类目；validator 0 error / 0 warning，41 tests OK（第一批结束时）。本批内容尚未同步回 Suncrow 主仓（已同步 42 个）。

### 0.6 可执行层补强（第二批，2026-12-23）

**问题**：第一批只有 `cloud-serverless-review` 带脚本，其余 31 个自研 skill 仍只有方法论 / 检查表（`web-authz-review` 另有配方）——
离线能核对的字段、配置、清单都没有可运行入口，「可执行验证路径」的准入规则实际只覆盖了 1/32。

**落地**：为其余 31 个自研 skill 各补 1 个**自写、纯离线、只读**检查脚本与配套单测，并把运行方式写进 `SKILL.md`。
本批 31 个脚本的统一契约：`--json` 机器可读输出、`--fail-on {none,info,low,medium,high[,critical]}` 阈值（默认 `none`）、`--list-rules` 打印规则表；
退出码 `0` 正常 / `1` 存在达到阈值的候选 / `2` 用法或输入错误（第一批的 `check_serverless_config.py` 当时已有 `--json` / `--fail-on`，无 `--list-rules`；其 `RULES` 注册表与 `--list-rules` 已于 2026-12-23 后续对齐，见 §0.10）。
脚本只读本地文件（源码、配置、导出物、清单），不联网、不调用云 API、
不执行模板、不修改输入；脚本从不改写 finding 状态、不落库、不发送探针。**输出只是启发式候选，必须人工确认，不替代动态验证。**

| 组 | skills | 脚本 | 单测（文件 / 用例） |
|:---|:---|:---|:---|
| 研判 / 报告 / 资产 | `vuln-triage`、`pentest-report`、`recon-asset-intake` | `triage_findings.py`、`build_report.py`、`normalize_assets.py`；各另补 `references/verification-and-remediation.md` | `test_triage_findings.py`（8）、`test_build_report.py`（5）、`test_normalize_assets.py`（6） |
| 云 | `cloud-iam-review`、`cloud-storage-review`、`cloud-iac-review`、`cloud-container-review` | `check_iam_policies.py`、`check_storage_config.py`、`check_iac_exposure.py`、`check_k8s_workloads.py` | 4 个文件 / 5、5、5、5 |
| 密码学 / 身份 | `crypto-tls-review`、`crypto-jwt-review`、`crypto-secrets-review`、`identity-ad-review`、`identity-sso-review` | `check_tls_config.py`、`check_jwt_config.py`、`check_secret_hygiene.py`、`check_ad_export.py`、`check_idp_metadata.py` | 5 个文件 / 5、5、5、4、6 |
| 移动 / 客户端 | `mobile-android-review`、`mobile-ios-review`、`client-storage-review` | `check_android_manifest.py`、`check_ios_plist.py`、`check_client_storage.py` | 3 个文件 / 4、5、4 |
| Web | `web-authz-review`、`web-edge-review`、`web-file-access-review`、`web-injection-review`、`web-xss-review`、`web-ssrf-review` | `check_authz_matrix.py`、`check_edge_config.py`、`check_path_join.py`、`check_source_sinks.py`、`check_xss_sinks.py`、`check_url_allowlist.py` | 6 个文件 / 4、4、4、4、3、3 |
| 其他 | `email-auth-review`、`supply-chain-intake-review`、`cicd-pipeline-review`、`llm-app-security-review`、`network-service-review`、`network-internal-review`、`ot-network-review`、`hardware-firmware-review`、`iot-device-review`、`suncrow-scan-ops` | `check_email_dns.py`、`check_artifacts.py`、`check_workflows.py`、`check_llm_config.py`、`check_service_exposure.py`、`check_segmentation_rules.py`、`check_ot_zones.py`、`check_firmware_manifest.py`、`check_iot_config.py`、`check_deploy_config.py` | 10 个文件 / 5、4、5、4、5、4、4、3、3、4 |

补充：

- `tests/checker_test_support.py`：按文件路径加载 `skills/*/scripts/*.py` 的测试辅助（非测试模块，设置 `sys.dont_write_bytecode`，不在 `skills/` 留 `__pycache__`）。
- 31 个 `SKILL.md` 增补 `## 可执行检查（离线脚本）` 小节（`cloud-serverless-review` 原已有），写明运行命令、退出码、`--json` / `--fail-on` / `--list-rules`、候选性质与「未在真实环境实跑」。
- `docs/STRUCTURE.md` §2 目录树、`docs/COVERAGE.md` §1 / §2 / §6、`docs/UPSTREAM.md` §4 / §5、中英文 README 同步更新；`AGENTS.md` 规则 11 当时记录 32/32（第四批后为 33/33，见 §0.8；第五批后为 34/34，见 §0.13；第六批后为 35/35，见 §0.14；第七批后为 36/36，见 §0.15；第八批后为 40/40，见 §0.16）。

**渗透能力有没有削弱**：

- 11 个 Suncrow 内置快照（`api-recon`、`api-security`、`bbot-recon`、`codeaudit`、`edr-bypass-re`、`ghidra`、`patch-diff`、`playwright-cli`、`rea`、`scopesentry`、`third-party-code-review`）**未改动**，仍与主仓 `0a2b310` 字节一致；
- 动态执行能力仍由 Suncrow 的 host tools / MCP / browser 与通用 agent 的 shell / 执行 skill 提供，本批**没有重写执行层**，也没有删除或弱化任何既有方法论、检查表、验证配方；
- 新增脚本只补「离线候选生成」这一层（字段 / 去重 / 证据缺口 / 配置与源码线索），是在原有方法论之上**加的一层**，不是替代品：脚本报出的每条都只是待人工确认的候选；
- 不含武器化内容：无 payload、C2、持久化、钓鱼、webshell、凭据 dump、主机提权 / 横向工具链；
- 仍以「授权范围内、无害 canary、证据可回溯」为边界。

**不做**：不复制上游脚本；不把脚本输出写成结论；不声称脚本在真实目标实跑过。

**验证**：`python scripts/validate_skills.py` → 43 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 181 tests OK（26 校验器 + 15 serverless + 140 本批；第三批补充校验器用例后为 185）。全部 32 个脚本只在 `tests/` 的仓库夹具上离线实跑通过。
**仓库状态**：43 个 skill（11 个 Suncrow 内置快照 + 32 个本仓自研，32/32 自研 skill 带离线脚本）、17 个类目。本轮内容**尚未同步**回 Suncrow 主仓（主仓此前已同步 42 个 skill 目录，最新同步 commit `bc20d0ae`）。

### 0.7 参考层补强与校验护栏（第三批，2026-12-23）

**问题**：可执行层补齐后，`docs/COVERAGE.md` §7 的 in-scope backlog 还剩几项能在既有 skill 内用 reference 解决的深度评审；
同时 validator 只查语法与链接，没守住「脚本必须被文档写到、自研脚本必须有单测」——新增脚本很容易变成没有入口说明的孤儿文件。

**落地（4 篇自写 reference，均不含 payload、不含安装命令）**：

| 落点 | 补的缺口 | 内容 |
|:---|:---|:---|
| `skills/web-xss-review/references/csp-and-waf-review.md` | CSP 检查较浅、无 WAF 覆盖评审 | `CSP-R1…R12` 逐指令与信任来源、nonce / hash / `strict-dynamic` / Trusted Types；`WAF-R1…R10` 覆盖与“假覆盖”信号；无害确认、证据 / 定级 / 修复 |
| `skills/crypto-tls-review/references/pq-migration-review.md` | 无后量子迁移就绪度评审 | 密码资产盘点、`PQ-R1…R13`（TLS 组、证书、代码签名、固件信任根、KMS、非 TLS 协议、密码敏捷性）、无害只读核对与迁移路线 |
| `skills/crypto-secrets-review/references/hsm-key-hardware-review.md` | 无 HSM / KMS / TPM 密钥硬件评审 | `HSM-R1…R14`：FIPS 140-3、密钥层级与用途分离、职责分离与 m-of-n、备份恢复、轮换销毁、审计、失败语义、云托管特有空项；只读元数据核对，不导出密钥 |
| `skills/llm-app-security-review/references/redteam-tooling-evaluation.md` | 引入 LLM 红队工具缺少选型与使用评审 | `LLM-RT1…RT12`：目标与预算、覆盖、探针来源与许可、判定方式与误报、可复现性、自身安全、依赖供应链、数据隐私、CI 集成；按工具类别给关注点，**不含安装命令** |

**校验护栏**：`scripts/validate_skills.py` 新增 `_check_script_coverage`——

- `skills/<name>/scripts/` 下每个 `.py` 必须在本 skill 的 Markdown 中被点名（否则 error）；
- 除 11 个内置快照（`SNAPSHOT_SKILLS`，字节一致不可改）外，每个自研脚本必须被至少一个 `tests/test_*.py` 引用（否则 error）；
- `tests/test_validate_skills.py` 相应 +4 个用例（26 → 30）。

**验证**：`python scripts/validate_skills.py` → 43 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 185 tests OK（30 校验器 + 15 serverless + 140 其余自研脚本单测）。新增 4 篇 reference 为方法论（未做实验验证、未在真实环境实跑）。
**仓库状态**：43 个 skill（11 内置快照 + 32 自研，32/32 自研带离线脚本）、17 个类目。仍未同步回 Suncrow 主仓。

### 0.8 无线安全评审（第四批及 BLE 可执行补强，2026-12-23）

**问题**：`docs/COVERAGE.md` §7 中最后一个可落地的 in-scope backlog 是 Wi-Fi / BLE 评审；此前只有有线网络服务暴露、内部分区与 TLS，没有无线接入层的安全姿态方法。

**落点**：

- `skills/wireless-security-review/`（`network` 类目）：`SKILL.md` + `references/wireless-review-checklist.md`，覆盖 Wi-Fi `WIFI-1…16` 与 BLE `BLE-1…8`，包括 SSID 安全模式、WEP / TKIP、WPA3 过渡、PMF / 802.11w、WPS、企业 802.1X / RADIUS、访客隔离、管理面、BLE 配对 / GATT / 地址隐私 / 更新通道，以及证据、定级与修复复核。
- `skills/wireless-security-review/scripts/check_wireless_posture.py`：自写、离线、只读解析本地 JSON / JSONL / CSV Wi-Fi 与 BLE 姿态导出物。Wi-Fi 输出 `WIFI-*` 11 条规则（含 `WIFI-INCOMPLETE-POSTURE`；`WIFI-WEP` 对纯 WEP 与 WEP/WPA 混合模式均命中）；BLE 输出 `BLE-LEGACY-PAIRING`、`BLE-JUST-WORKS`、`BLE-DEFAULT-PIN`、`BLE-STATIC-PIN`、`BLE-GATT-WRITE-UNAUTH`、`BLE-GATT-UNAUTH`、`BLE-STATIC-ADDRESS`、`BLE-SENSITIVE-ADVERT`、`BLE-UNSIGNED-UPDATE`、`BLE-ROLLBACK-UNPROTECTED`、`BLE-INCOMPLETE-POSTURE`；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`。
- **Wi-Fi 完整性补强**：`WIFI-INCOMPLETE-POSTURE`（`info`）在 `security` 缺失 / 未知，或 WPA / WPA2 / WPA3 网络缺 `cipher`、`wps`（WPA2 / WPA3 另缺 `pmf`）时输出，列出缺失字段；显式值（如 `wps: none`、`pmf: disabled`）视为已知，不算缺失；`security` 缺失仍保守地给出 `WIFI-OPEN` 高危候选，同时以完整性提示标明证据不完整。`--fail-on info` 可把完整性纳入门禁。`SKILL.md` 与检查表 §7 已同步说明。同时修复 WEP 混合模式漏报：`WEP/WPA` 现在也会输出 `WIFI-WEP`（高危）。
- **BLE 完整性补强**：`BLE-INCOMPLETE-POSTURE`（`info`）在 `pairing`、`gatt_auth`、`address_privacy`、`update_signed`、`rollback_protected` 任一字段缺失或为 `unknown` / `n/a` / `?` / `-` / `null` / 空值时输出，列出缺失字段；将「字段未知」保留为未知而不是当作通过，避免不完整导出物的零候选被误读为安全。需要完整性门禁时用 `--fail-on info`。`SKILL.md` 与检查表 §7 已同步说明。
- `tests/test_check_wireless_posture.py`：14 个单测，覆盖 Wi-Fi、BLE、混合包装输入、`--fail-on`、Wi-Fi 与 BLE 字段缺失 / unknown 完整性告警、WEP 混合模式与错误输入；只使用仓库夹具，测试辅助按路径加载脚本，不在 `skills/` 留 `__pycache__`。

**边界**：默认被动、只读、授权范围内。不扫描射频、不连接 AP / BLE 设备、不发送解除认证 / 去关联帧、不干扰、不注入 / 重放、不伪造 AP、不建立 BLE 连接、不触发配对或 OTA、不采集握手或 PMKID 做离线破解，也不对无关网络做系统性采集或留存；不含 payload、C2、持久化、钓鱼、webshell、凭据 dump、提权或横向工具链。BLE 规则只从本地导出字段推断候选，`Just Works` 等是否构成风险仍需结合其保护的数据 / 操作确认。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照未改动；既有自研 skill 的方法论、检查表、验证配方与脚本没有删除或弱化；本批只是在原有方法之上新增一个隔离的无线姿态评审入口与离线候选检查。动态执行仍由 Suncrow host tools / MCP / browser 或通用 agent 的 shell 与执行 skill 承担；脚本输出是待人工确认的启发式候选，不是结论或替代品。

**验证**：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 204 tests OK（32 校验器 + 16 serverless + 140 其余离线脚本 + 14 无线 + 2 内置快照完整性）。新增检查表未做实验验证，脚本未在真实无线环境 / AP / BLE 设备实跑；不声称已实跑。

**文档同步**：`README.md` / `README_EN.md`、`docs/STRUCTURE.md`（完整目录 1:1）、`docs/COVERAGE.md`、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件已更新；`docs/COVERAGE.md` §7 的无线 backlog 标为已落地。
**仓库状态**：44 个 skill（11 个 Suncrow 内置快照 + 33 个本仓自研，33/33 自研带离线脚本）、17 个类目。2026-12-23 已同步到 Suncrow 工作区 `skills/`：44 个目录 / 151 个文件两侧 SHA-256 全部一致，目标仓 44 个 `SKILL.md` 的 frontmatter / name / description 校验通过；主仓仅 `skills/` 被改动，原有 docs 与临时文件未触碰。该批已通过本仓 commit `7f06f11` 与 Suncrow commit `ab48b526` 提交并推送；此后的 Wi-Fi / BLE 完整性补强（`WIFI-INCOMPLETE-POSTURE` / `BLE-INCOMPLETE-POSTURE`）与规则登记护栏已通过本仓 commit `865aa0c` 与 Suncrow commit `5a2ed325` 提交并推送。

### 0.9 规则登记一致性护栏（validator，2026-12-23）

**问题**：静态审计 33 个自研脚本时发现，规则可以只在 `Finding("RULE", ...)` 里出现却漏登记在 `RULES` 映射中——`--list-rules` 因此不完整（`mobile-android-review` 的 `ANDROID-NO-APPLICATION`、`crypto-secrets-review` 的 `SECRETS-READ-ERROR` 两例）。文档承诺 `--list-rules` 打印全部规则与默认级别，这类漂移会让用户看不到实际会触发的规则。

**落点**：

- `scripts/validate_skills.py`：新增 `_check_rule_registry`——对定义了 `RULES` 字典的字面量（`ast.Dict`）的自研脚本做 AST 检查，凡以字面量形式传给 `Finding(...)` 的规则 id 必须登记在该 `RULES` 里，否则报 error（含脚本相对路径与行号）；动态规则名（如 `Finding(rule, ...)`）不在此列；11 个内置快照豁免；未定义 `RULES` 映射的脚本不受影响（`check_serverless_config.py` 已于 §0.10 补上 `RULES`）。
- `tests/test_validate_skills.py`：+2 个用例（未登记报错、已登记 + 动态规则名通过），校验器单测 30 → 32。
- `skills/mobile-android-review/scripts/check_android_manifest.py`：把 `ANDROID-NO-APPLICATION`（low）登记进 `RULES`；`skills/crypto-secrets-review/scripts/check_secret_hygiene.py`：把 `SECRETS-READ-ERROR`（info）登记进 `RULES`。两处只补规则表，检测逻辑与严重度不变。

**渗透能力有没有削弱**：没有。只补规则登记与护栏，没有删改任何检测逻辑、严重度、方法论或快照。

**验证**：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 204 tests OK（32 校验器 + 16 serverless + 140 其余离线脚本 + 14 无线 + 2 内置快照完整性）；两个脚本的 `--list-rules` 已包含新登记的规则。

**文档同步**：`docs/COVERAGE.md`（§6.3）、`docs/STRUCTURE.md`、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；脚本改动已同步到 Suncrow 工作区 `skills/`。

### 0.10 首批脚本契约对齐：`check_serverless_config.py --list-rules`（2026-12-23）

**问题**：`check_serverless_config.py` 属于可执行层第一批，早于统一的脚本契约：只有 `--json` / `--fail-on`，没有 `--list-rules`。其余 32 个自研脚本都支持 `--list-rules`，而它既不能枚举规则表，也不受 `_check_rule_registry` 的静态检查（因为没有 `RULES` 映射）。

**落点**：

- `skills/cloud-serverless-review/scripts/check_serverless_config.py`：新增 `RULES` 注册表（14 条规则 id → 默认严重度 + 说明）与 `--list-rules`（打印 `规则 id / 默认严重度 / 说明` 后以 0 退出，不需要 `--template`）。`SLS-ROUTE-NOAUTH` 在 `RULES` 中默认记为 `medium`，说明里写明「REST Method 未开 `ApiKeyRequired` 时为 `low`」；检测逻辑与各分支严重度不变。`RULES` 注册表同时进入 `_check_rule_registry` 的静态检查范围（14/14 字面量规则 id 全部登记，validator 通过）。
- `tests/test_serverless_config_checker.py`：+1 个用例（`--list-rules` 返回 0 且 `RULES` 中每条规则都以默认严重度出现），serverless 单测 15 → 16，总数 203 → 204。
- `skills/cloud-serverless-review/SKILL.md`：可执行检查小节补充 `--list-rules` 用法与 `SLS-ROUTE-NOAUTH` 双严重度说明。

**渗透能力有没有削弱**：没有。仅新增只读 `--list-rules` 输出与规则注册表；扫描逻辑、规则严重度、方法论与 11 个内置快照均未改动。

**验证**：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 204 tests OK（32 校验器 + 16 serverless + 140 其余离线脚本 + 14 无线 + 2 内置快照完整性）；`--list-rules` 输出 14 条规则。现在 33/33 自研脚本都支持 `--json` / `--fail-on` / `--list-rules`。

**文档同步**：`docs/COVERAGE.md`（§6.4）、`docs/STRUCTURE.md`、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；脚本与 SKILL.md 改动已同步到 Suncrow 工作区 `skills/`。

### 0.11 checker 规则完整性与解析精度补强（2026-12-23）

**问题**：继续审计 33 个自研离线 checker 时发现，邮件认证脚本会漏掉多条 SPF / DMARC、无效 DMARC 标签、`sp=none`、SPF `redirect` 与 `all` 冲突和 DKIM 测试模式，且把不同 owner 的合法记录混在一起计数；客户端存储脚本把 `SharedPreferences` 读取误当成写入；SSO 脚本在标量 OAuth 字段与空格分隔响应类型上存在漏报 / 误报。

**落点**：

- `skills/email-auth-review/scripts/check_email_dns.py`：规则 10 → 16。新增同一 owner 多条 SPF / DMARC、DMARC 无效策略 / pct / 对齐标签、`sp=none`、SPF `redirect` 与 `all` 冲突、DKIM `t=y`；多条记录改为按 owner 分组；nested TXT 字符串列表按 RFC 分段方式拼接；`rua=` 空值按缺失处理。单测 5 → 11。
- `skills/client-storage-review/scripts/check_client_storage.py`：移除过于宽泛的 bare `SharedPreferences` 写 API 匹配，保留真实写入路径，避免读取密钥时误报。单测 4 → 5。
- `skills/identity-sso-review/scripts/check_idp_metadata.py`：统一接受标量 / 数组字段；`code_challenge_methods_supported: "S256"` 不再误报；`response_types: ["code token"]` 等空格分隔值按 token 组件识别隐式流。单测 6 → 7。
- `skills/email-auth-review/SKILL.md`、`skills/client-storage-review/SKILL.md`、`skills/identity-sso-review/SKILL.md` 与脚本 docstring 同步说明新规则和输入边界。

**渗透能力有没有削弱**：没有。全部是离线只读 checker 的漏报 / 误报修复与规则补充；未删除既有规则、严重度、方法论或快照，也未新增 payload、投递、凭据采集或主动攻击流程。

**验证**：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 212 tests OK（32 校验器 + 16 serverless + 148 其余离线脚本 + 14 无线 + 2 内置快照完整性）；三组定向测试 23/23 通过。脚本只在仓库夹具上离线实跑，**未在真实域、真实 App、真实 IdP / SP 上实跑**；输出仍是启发式候选。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.5）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；改动同步到 Suncrow 工作区 `skills/`。

### 0.12 跨行调用与常见输入入口再补强（2026-12-23）

**问题**：继续审计 web / secrets checker 时发现，`.gitignore` 只查最近文件会漏掉父目录规则；SSRF 与文件访问只识别单行 fetch，且漏掉 `request.get_json()`、实例 HTTP 客户端等常见入口；注入脚本对模板 / 反序列化只按单行判断，静态模板与跨行 `SafeLoader` 会误报，跨行危险调用又会漏报。

**落点**：

- `skills/crypto-secrets-review/scripts/check_secret_hygiene.py`：`.env` 忽略状态沿最近 3 级父目录合并规则，支持相对路径、锚定模式、`**/`、通配符与最近 `.gitignore` 的 `!` 反选。单测 5 → 8。
- `skills/web-ssrf-review/scripts/check_url_allowlist.py`：输入识别加入 `request.get_json()` / `request.get_data()`；fetch 识别补充 `session` / `client` / `http_client` 与跨行 balanced 调用。单测 3 → 4。
- `skills/web-injection-review/scripts/check_source_sinks.py`：模板与反序列化改为 balanced 调用扫描；静态 `Template("literal")` 与跨行 `SafeLoader` / `CSafeLoader` 不报，跨行 `render_template_string` / `pickle.loads` 会报。单测 4 → 6。
- `skills/web-file-access-review/scripts/check_path_join.py`：用户输入正则加入 `request.get_json()` / `request.get_data()`。单测 4 → 5。

**渗透能力有没有削弱**：没有。仅提升离线只读静态检查的覆盖与准确度，未删除规则、降低严重度、修改方法论或触碰快照，也未加入 payload、主动探测或凭据采集。

**验证**：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 219 tests OK（32 校验器 + 16 serverless + 155 其余离线脚本 + 14 无线 + 2 内置快照完整性）；相关定向测试 23/23 通过。脚本只在仓库夹具上离线实跑，**未在真实目标 / App / IdP 实跑**；输出仍是启发式候选。

**文档同步**：`docs/COVERAGE.md`（§6.6）、`docs/STRUCTURE.md`、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；四处 SKILL.md 与脚本同步到 Suncrow 工作区 `skills/`。

### 0.13 数据库安全姿态评审（2026-12-23）

**问题**：数据库安全此前只在 `network-service-review` 有一行端口暴露、在 `web-injection-review` 有 SQL 注入、在 `crypto-secrets-review` 有凭据管理；缺少数据库**引擎级**的安全姿态评审——认证与账号、角色与最小权限、多租户隔离 / 行级安全（RLS）、备份加密与可恢复性、审计、特权扩展与复制链路加固都没有系统检查表，也没有可执行的离线候选检查。

**落点**：

- `skills/database-security-review/SKILL.md` + `references/database-review-checklist.md` + `references/verification-and-remediation.md`：厂商中立的只读姿态评审方法；覆盖范围与授权、暴露面与 TLS、认证与账号、角色与最小权限、多租户隔离 / RLS、备份与审计、特权扩展、复制链路，以及最小 JSON 导出示例、证据分级、优先级矩阵、修复与回归模板；新增 `database` 类目（第 18 个类目）。
- `skills/database-security-review/scripts/check_database_posture.py` + `tests/test_check_database_posture.py`：纯离线、只读的本地姿态导出物（JSON / JSONL）解析脚本，`RULES` 登记 18 条规则（`DB-PUBLIC-EXPOSURE`、`DB-LISTEN-ALL`、`DB-TLS-DISABLED`、`DB-TRUST-AUTH`、`DB-LEGACY-AUTH`、`DB-SUPERUSER-APP`、`DB-OVERPRIVILEGED-ROLE`、`DB-PUBLIC-SCHEMA-CREATE`、`DB-RLS-MISSING`、`DB-BACKUP-DISABLED`、`DB-BACKUP-UNENCRYPTED`、`DB-BACKUP-RESTORE-UNTESTED`、`DB-AUDIT-DISABLED`、`DB-EXTENSION-PRIVILEGED`、`DB-REPLICATION-TLS-OFF`、`DB-REPLICATION-SUPERUSER`、`DB-SHARED-ACCOUNT`、`DB-INCOMPLETE-POSTURE`），支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；缺核心姿态字段时输出 `info` 级 `DB-INCOMPLETE-POSTURE` 并列出缺失项，避免「零候选 = 安全」的误读；9 个单测。

**边界**：不连接数据库、不执行查询、不尝试认证、不导出或采集数据、不做口令猜测 / 爆破、不改配置、不给出提权或横向移动步骤；脚本只解析本地导出物，结论仍需授权方提供的配置、文档或人工核实确认。选题方向参考了 A 的数据库评估 / 数据库安全与加密主题、B 的数据库 PAM 主题（基线 `67d35c0` / `87435c9`），正文与脚本全部自写，未复制任何上游文本、脚本或 payload。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批是新增隔离类目与只读离线检查层，不替代真实动态验证（动态执行仍由 Suncrow 的 host tools / MCP / browser 或通用 agent 的 shell / 执行 skill 承担）。

**验证**：`python scripts/validate_skills.py` → 45 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 228 tests OK（32 校验器 + 16 serverless + 164 其余离线脚本 + 14 无线 + 2 内置快照完整性）；`--list-rules` 输出 18 条规则；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实数据库实例上实跑**；输出是启发式候选，必须人工确认。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.7）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；新 skill 同步到 Suncrow 工作区 `skills/`，两侧逐文件 SHA-256 一致。

### 0.14 DNS 与域名安全姿态评审（2026-12-23）

**问题**：DNS 此前只在 `network-service-review` 作为端口暴露项、在 `email-auth-review` 覆盖邮件认证记录（SPF / DKIM / DMARC / MTA-STS / TLS-RPT）、在侦察 skill 覆盖枚举与子域发现；缺少 DNS / 域名自身的姿态评审——注册商锁与到期、委派与 glue、权威 NS 冗余、区域传送与动态更新限制、DNSSEC 链与算法、递归 ACL / 验证 / RRL / 查询日志 / QNAME minimization、CAA、悬空记录与子域接管面、拆分解析卫生都没有检查表，也没有可执行的离线候选检查。

**落点**：

- `skills/dns-security-review/SKILL.md` + `references/dns-review-checklist.md` + `references/verification-and-remediation.md`：厂商中立的只读姿态评审方法；覆盖范围与授权、注册商与域名保护、委派与 DS、权威 DNS / 区域传送、动态更新、DNSSEC、递归解析器、记录卫生与接管面、视图与运维，以及最小 JSON 导出示例、证据分级、优先级矩阵、根因修复与回归模板；新增 `dns` 类目（第 19 个类目）。
- `skills/dns-security-review/scripts/check_dns_posture.py` + `tests/test_check_dns_posture.py`：纯离线、只读的本地姿态导出物（JSON / JSONL）解析脚本，`RULES` 登记 22 条规则（`DNS-PUBLIC-RECURSION`、`DNS-ZONE-TRANSFER-OPEN`、`DNS-DYNAMIC-UPDATE-INSECURE`、`DNS-DNSSEC-DS-MISSING`、`DNS-DNSSEC-DS-ORPHAN`、`DNS-DNSSEC-UNSIGNED`、`DNS-DNSSEC-WEAK-ALGORITHM`、`DNS-DNSSEC-NO-VALIDATION`、`DNS-DNSSEC-NSEC3-ITERATIONS`、`DNS-NS-SINGLE`、`DNS-NS-CONCENTRATED`、`DNS-CAA-MISSING`、`DNS-DANGLING-RECORD`、`DNS-LAME-DELEGATION`、`DNS-WILDCARD-RECORD`、`DNS-INTERNAL-EXPOSURE`、`DNS-REGISTRAR-LOCK-OFF`、`DNS-DOMAIN-EXPIRY-SOON`、`DNS-RATE-LIMIT-OFF`、`DNS-QUERY-LOGGING-OFF`、`DNS-QNAME-MINIMIZATION-OFF`、`DNS-INCOMPLETE-POSTURE`），支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；`DNS-DOMAIN-EXPIRY-SOON` 在 ≤7 天时为 high、≤30 天时为 medium；域名 / 解析器记录（`role: resolver`）分别核对各自核心字段，缺失时输出 `DNS-INCOMPLETE-POSTURE`（info）并列出缺失项；支持扁平字段与嵌套 `dnssec` / `authoritative` / `registrar` / `resolver` / `record_hygiene` 写法；12 个单测。

**边界**：不发送 DNS 查询、不尝试 AXFR / IXFR、不做子域字典爆破、查询洪泛、缓存投毒、DNS 重绑定、响应伪造、放大或反射测试；不修改记录 / 委派 / DS / CAA / 注册商设置；不读取 TSIG 密钥 / API 令牌 / DNSSEC 私钥。结论仍需授权方的注册商 / DNS 提供商导出与人工核实确认。选题方向参考了 A 的 DNS 枚举 / 子域发现主题与 B 的 DNS 枚举与区域传送主题（基线 `67d35c0` / `87435c9`），正文、references 与脚本全部自写，未复制任何上游文本、脚本或 payload。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批是新增隔离类目与只读离线检查层，不替代真实动态验证（动态执行仍由 Suncrow 的 host tools / MCP / browser 或通用 agent 的 shell / 执行 skill 承担）。

**验证**：`python scripts/validate_skills.py` → 46 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 240 tests OK（32 校验器 + 16 serverless + 176 其余离线脚本 + 14 无线 + 2 内置快照完整性）；`--list-rules` 输出 22 条规则；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实域名 / 区域 / 解析器上实跑**；输出是启发式候选，必须人工确认。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.8）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；新 skill 同步到 Suncrow 工作区 `skills/`，两侧逐文件 SHA-256 一致。

### 0.15 GraphQL 安全姿态评审（2026-12-23）

**问题**：GraphQL 此前只在内置 `api-security` 中作为 REST / WebSocket / SOAP 并列的授权测试协议出现，`api-recon` 负责端点线索；缺少 schema / 配置级的系统评审——introspection / playground 暴露、depth / complexity / alias / batching / timeout 限制、field / object / tenant / mutation 授权、CORS / CSRF / GET 语义、subscription、上传、错误与日志都没有独立检查表，也没有可执行的离线候选检查。上游 A 有 GraphQL 与微服务 API 安全域，B 有 3 个 GraphQL 专属 skill，本仓原先没有与这组窄主题同深度的落点。

**落点**：

- `skills/graphql-security-review/SKILL.md` + `references/graphql-review-checklist.md` + `references/verification-and-remediation.md`：厂商中立的只读姿态评审方法；覆盖范围与 schema 清单、暴露面、认证授权与 resolver 上下文、多租户、查询成本 / 批处理 / 限流、HTTP / CORS / CSRF / GET、subscription、上传 / 错误 / 日志、生命周期与关闭条件，以及最小 JSON 导出、证据分级、优先级、根因修复、回归矩阵与报告模板；归既有 `api` 类目，不新增类目。
- `skills/graphql-security-review/scripts/check_graphql_posture.py` + `tests/test_check_graphql_posture.py`：纯离线、只读的本地姿态导出物（JSON / JSONL）与 `.graphql` / `.gql` SDL 解析脚本，`RULES` 登记 29 条规则，覆盖 introspection / playground、depth / complexity / list 成本 / alias / timeout、batching / rate limit / persisted query、field / mutation / object / tenant 授权、敏感字段、CORS + credentials、CSRF、GET mutation、subscription 鉴权 / origin / 连接上限、debug 错误、上传与 SDL 候选；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；核心姿态字段缺失时输出 `GQL-INCOMPLETE-POSTURE`（info）并列出缺失项；15 个单测。

**边界**：脚本不连接 GraphQL 服务、不发送 introspection、高深度 / 高复杂度 / 大量 alias / fragment / 批处理查询，不调用 mutation 或 subscription，不做 CSRF、WebSocket 跨站、上传绕过或负载探测，不修改 schema / resolver / 网关 / WAF 配置。SDL 模式只依据字段名与已声明 directive 给候选，不能证明 resolver 未鉴权；缺字段按 `GQL-INCOMPLETE-POSTURE` 标记，不把未导出当安全。选题方向参考 A 的 GraphQL 与微服务 API 安全主题、B 的 GraphQL 安全评估 / introspection / depth-limit 主题（基线 `67d35c0` / `87435c9`），正文、references 与脚本全部自写，未复制任何上游文本、脚本或 payload。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批是在 `api` 类目中新增隔离的 GraphQL 姿态评审与离线检查层，不替代 `api-security` 的动态测试能力，也不把 SDL 静态候选冒充漏洞结论。

**验证**：`python scripts/validate_skills.py` → 47 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 255 tests OK（32 校验器 + 16 serverless + 191 其余离线脚本 + 14 无线 + 2 内置快照完整性）；`--list-rules` 输出 29 条规则；定向测试 15/15 通过；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实 GraphQL 服务 / 端点 / schema registry 上实跑**；输出是启发式候选，必须人工确认。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.9）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；新 skill 同步到 Suncrow 工作区 `skills/`，两侧逐文件 SHA-256 一致。

### 0.16 客户端、API 与中间件安全姿态评审（2026-12-23，第八批，一次 4 个）

**问题**：安全评审仍集中在 Web、云、数据库、DNS 与 GraphQL 等方向。桌面客户端（Electron）的 renderer 隔离 / preload / IPC / fuses / ASAR 与更新校验、浏览器扩展的 MV2 / MV3 manifest 权限与注入面、gRPC 的传输 / 拦截器 / stream 鉴权 / 资源上限与管理面、以及 Kafka / RabbitMQ / Pulsar / NATS 等消息中间件的认证 / 授权 / 管理面 / 租户隔离 / 插件信任，都没有独立且系统的落点。上游 A 的客户端 / API / 中间件相关域与 B 的 Electron、浏览器扩展、gRPC、消息队列主题提示了这组方向；按「每批并行 3–6 个」的节奏一次评估并落地 4 个。

**落点**：

- `skills/electron-security-review/`：`SKILL.md` + `references/electron-review-checklist.md` + `references/verification-and-remediation.md`。只读评审 `webPreferences`（nodeIntegration / contextIsolation / sandbox / webSecurity / webviewTag / allowRunningInsecureContent）、preload 与 IPC 暴露、导航 / 新窗口 / 权限处理器、CSP 与远程内容、自定义协议、Electron fuses、ASAR 完整性、自动更新签名与传输、会话隔离与运行时支持状态。
- `skills/electron-security-review/scripts/check_electron_posture.py` + `tests/test_check_electron_posture.py`：纯离线、只读的本地 JSON / JSONL 姿态导出物解析脚本，`RULES` 登记 31 条规则（`ELEC-*`），含 `ELEC-INCOMPLETE-POSTURE`（info）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；13 个单测。
- `skills/browser-extension-review/`：`SKILL.md` + `references/extension-review-checklist.md` + `references/verification-and-remediation.md`。只读评审 MV2 / MV3 manifest：host permissions、optional host permissions、content script 匹配 / MAIN world / all_frames、web_accessible_resources、externally_connectable、CSP、敏感权限（debugger / nativeMessaging / proxy / clipboardRead / management / history / cookies / webRequestBlocking）、update_url 与清单完整性。
- `skills/browser-extension-review/scripts/check_extension_manifest.py` + `tests/test_check_extension_manifest.py`：纯离线、只读解析本地 `manifest.json`，`RULES` 登记 22 条规则（`EXT-*`），含 `EXT-INCOMPLETE-MANIFEST`（info）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测。
- `skills/grpc-security-review/`：`SKILL.md` + `references/grpc-review-checklist.md` + `references/verification-and-remediation.md`。只读评审传输 / mTLS 与 client CA、reflection / health / admin / channelz 暴露、unary 与 stream 认证拦截器、方法级授权与匿名方法、deadline / 消息大小 / 并发 / keepalive / 限流、grpc-web CORS、错误泄露、审计日志与 `.proto` 侧鉴权注解线索。
- `skills/grpc-security-review/scripts/check_grpc_posture.py` + `tests/test_check_grpc_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物与 `.proto`（启发式），`RULES` 登记 23 条规则（`GRPC-*`），含 `GRPC-PROTO-AUTH-UNANNOTATED` / `GRPC-PROTO-SENSITIVE-RPC` / `GRPC-INCOMPLETE-POSTURE`（info）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测。
- `skills/message-broker-review/`：`SKILL.md` + `references/broker-review-checklist.md` + `references/verification-and-remediation.md`。面向 Kafka / RabbitMQ / Pulsar / NATS 及托管等价物的厂商中立评审：listener 与 TLS / mTLS、匿名 / guest / 默认凭据、SASL 机制、ACL / authorizer、通配管理员、管理 UI / Admin API、broker 间复制流量加密、自动建 topic、审计日志、消息大小与保留上限、多租户隔离、插件信任。新增类目 `middleware`（第 20 个类目）。
- `skills/message-broker-review/scripts/check_broker_posture.py` + `tests/test_check_broker_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物，`RULES` 登记 25 条规则（`BROKER-*`），含 `BROKER-INCOMPLETE-POSTURE`（info）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测。

**边界**：四个脚本均为**离线只读**，只解析本地文件。不启动 Electron 应用、不执行 preload / renderer 代码、不打开 URL；不加载浏览器扩展、不运行 service worker、不访问任何网址；不建立 gRPC channel、不调用任何 RPC、不发送 reflection 请求；不连接 broker、不生产或消费消息、不调用管理 API。不修改任何配置 / manifest / proto / 导出物，不做口令猜测或爆破，不导出密钥或消息内容。`.proto` 模式只依据方法名与已声明的 option 给候选，不能证明拦截器未鉴权；缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全。选题方向参考 A 与 B 的对应主题（基线 `67d35c0` / `87435c9`），正文、references 与脚本全部自写，未复制任何上游文本、脚本或 payload。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批在 `mobile` 类目中新增 Electron、浏览器扩展评审，在 `api` 类目中新增 gRPC 评审，并新增 `middleware` 类目与消息中间件评审，不替代 `api-security`、`mobile-android-review` / `mobile-ios-review` 等既有 skill 的动态测试能力，也不把静态候选冒充漏洞结论。

**验证**：`python scripts/validate_skills.py` → 51 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 304 tests OK（32 校验器 + 16 serverless + 240 其余离线脚本 + 14 无线 + 2 内置快照完整性）；四个新脚本 `--list-rules` 分别输出 31 / 22 / 23 / 25 条规则；定向测试 49/49 通过；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实 Electron 应用、浏览器扩展、gRPC 服务或消息中间件集群上实跑**；输出是启发式候选，必须人工确认。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.10）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；4 个新 skill 同步到 Suncrow 工作区 `skills/`，两侧逐文件 SHA-256 一致；11 个内置快照未改动。

### 0.17 实时接口、云网络、容器镜像仓库与容器运行时安全姿态评审（2026-12-24，第九批，一次 4 个）

**问题**：安全评审已覆盖 Web、云、数据库、DNS、GraphQL、客户端 / API / 中间件等方向，但仍有四块成体系的缺口：通用 WebSocket / Socket.IO / SSE 实时接口没有专门评审（内置 `api-security` 只把它列为动态测试协议之一，`graphql-security-review` 只覆盖 GraphQL subscription）；云方向缺少 VPC / VNet 暴露面评审（安全组 / 防火墙规则、默认网络、对等 / Transit、私有端点、互联网负载均衡、IMDS）；供应链方向缺少「已在用的镜像仓库」控制面评审（签名阻断、扫描门禁、不可变 tag、机器人账号、保留 / 审计）；云原生方向缺少宿主机 Docker / Podman / containerd daemon 与单容器运行时加固评审。选题方向参考 A 的 API / 云网络 / 供应链 / 操作系统相关主题与 B 的 WebSocket、VPC / 网络安全、容器 registry / runtime 主题，并按「每批并行 3–6 个」的节奏一次评估并落地 4 个。本批不新增类目，仍为 20 个。

**落点**：

- `skills/websocket-realtime-review/`（`api` 类目）：`SKILL.md` + `references/realtime-review-checklist.md`（`WS-1..WS-58`）+ `references/verification-and-remediation.md`。只读评审 `wss` / TLS、握手 Origin 与 CSRF、令牌放置（不落 URL / 日志）、握手认证与匿名访问、逐消息授权、令牌过期 / 撤销 / 角色变更重校验、频道 / 对象 / 租户隔离、广播逐订阅者过滤、通配订阅、连接 / 订阅 / 消息大小 / 速率 / 空闲 / 背压上限、压缩、消息类型校验、反序列化、生产错误 / 调试端点 / 载荷日志、边缘限流与审计。
- `skills/websocket-realtime-review/scripts/check_websocket_posture.py` + `tests/test_check_websocket_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（单对象、数组或 `services` / `records` / `endpoints` / `websockets` / `realtime_services` / `apis` / `instances` 包装），`RULES` 登记 31 条规则（`WS-*`），含 `WS-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；14 个单测。
- `skills/cloud-network-review/`（`cloud` 类目）：`SKILL.md` + `references/cloud-network-review-checklist.md`（`CN-1..CN-52`）+ `references/verification-and-remediation.md`。面向 AWS / Azure / GCP / 阿里云及同类云网络的只读暴露面评审：默认 VPC / VNet、Flow / DNS 日志、IPv6、对等 / Transit 信任、私有端点、安全组 / 防火墙入站与出站、世界开放的管理 / 数据库 / 宽端口、互联网负载均衡 TLS / WAF / 访问日志 / 删除保护 / 无效头处理、公网数据库 / 存储 / K8s API / 管理控制台 / 堡垒机、IMDSv2、默认允许策略与公有 IP 卫生。
- `skills/cloud-network-review/scripts/check_cloud_network_posture.py` + `tests/test_check_cloud_network_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物，支持 `cidr` / `cidrs` / `source` / `ip_ranges` / `remote`、`allow_all`、`protocol`、`port` / `from_port` / `to_port` 等规则字段，`RULES` 登记 28 条规则（`CNET-*`），含 `CNET-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；13 个单测。
- `skills/container-registry-review/`（`supply-chain` 类目）：`SKILL.md` + `references/registry-review-checklist.md`（`RG-1..RG-44`）+ `references/verification-and-remediation.md`。面向 Harbor / ECR / ACR / Artifact Registry / Docker Registry v2 / Nexus 及同类仓库的控制面评审：TLS 与最低版本、匿名拉取 / 推送与推送认证、默认管理员、管理 UI / API 暴露、项目 RBAC 与公开项目、机器人账号 scope / 过期、签名验证与阻断未签名、不可变 tag、SBOM、扫描与严重度阻断、保留 / GC、审计与远程投递、删除保护、复制 TLS / 过滤与 Webhook TLS。
- `skills/container-registry-review/scripts/check_registry_posture.py` + `tests/test_check_registry_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`records` / `registries` / `repositories` / `projects` / `instances` 包装），`RULES` 登记 27 条规则（`REG-*`），含 `REG-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；14 个单测。
- `skills/container-runtime-review/`（`cloud` 类目）：`SKILL.md` + `references/runtime-review-checklist.md`（`CT-1..CT-43`）+ `references/verification-and-remediation.md`。面向 Docker / Podman / containerd 宿主机的只读运行时评审：daemon 远程 API 与 TLS、不安全 registry、userns remapping、icc、授权插件、rootless、live-restore、auditd、默认 seccomp、runtime socket 组；单容器 privileged、runtime socket 挂载、host PID / network / IPC、root 用户、可写 rootfs、capabilities、no-new-privileges、seccomp / AppArmor、hostPath / 设备、内存 / CPU 上限、latest tag、digest 固定、签名与扫描状态。
- `skills/container-runtime-review/scripts/check_container_runtime_posture.py` + `tests/test_check_container_runtime_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`daemon.*`、容器与镜像列表，`records` / `hosts` / `runtimes` / `nodes` / `instances` / `daemons` 包装），`RULES` 登记 31 条规则（`CTR-*`），含 `CTR-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；10 个单测。

**边界**：四个脚本均为**离线只读**，只解析本地 JSON / JSONL 导出物，不访问网络、不修改输入。不建立 WebSocket / SSE 连接、不发握手、不订阅 / 发布 / 重放消息、不做洪泛 / 超大帧 / 压缩侧信道 / 背压 / 限流探测；不调用云 API、不扫描端口、不发包、不探测 `169.254.169.254`、不改安全组 / 路由 / 负载均衡 / WAF；不登录 registry、不列取 / 拉取 / 推送镜像、不调管理 API、不触发扫描 / GC / 复制 / Webhook；不连接 Docker / Podman / containerd socket、不启动 / 停止 / exec 容器、不拉取镜像、不调 daemon API、不改宿主机配置。不做口令猜测或爆破，不导出密钥、令牌或镜像层内容。缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全（`--fail-on info` 可把完整性当作门禁）。正文、references 与脚本全部自写，未复制任何上游文本、脚本或 payload。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致（30 个文件）；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批在 `api` 类目新增通用实时接口评审、在 `cloud` 类目新增云网络暴露与容器运行时评审、在 `supply-chain` 类目新增镜像仓库控制面评审，与 `api-security`（动态测试）、`cloud-*`（IAM / 存储 / 工作负载 / IaC / Serverless）、`supply-chain-intake-review`（引入前尽调）、`cloud-container-review`（托管 K8s 工作负载）边界清晰，不替代既有动态测试能力，也不把静态候选冒充漏洞结论。

**验证**：`python scripts/validate_skills.py` → 55 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 355 tests OK（32 校验器 + 16 serverless + 291 其余离线脚本 + 14 无线 + 2 内置快照完整性）；四个新脚本 `--list-rules` 分别输出 31 / 28 / 27 / 31 条规则；定向测试 51/51 通过；四个新 skill 均通过 `quick_validate.py`；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实 WebSocket / 实时服务、真实云账号 / VPC、真实容器镜像仓库或真实 Docker / Podman / containerd 宿主机上实跑**；输出是启发式候选，必须人工确认。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.11）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；4 个新 skill 已同步到 Suncrow 主仓 `skills/` 并推送（Suncrow commit `645a055e`），两侧 55 个目录 / 195 个文件逐文件 SHA-256 一致（无仅左 / 仅右 / 不一致文件）；11 个内置快照未改动。

### 0.18 Kubernetes 控制面、OAuth scope、API 网关与 UEFI Secure Boot 安全姿态评审（2026-12-24，第十批，一次 4 个）

**问题**：安全评审已覆盖 Web、API、云、客户端、中间件、实时接口与云网络等方向，但仍有四块成体系的缺口：Kubernetes 控制面（API server 认证与授权、审计与准入、静态加密、etcd、kubelet、RBAC 高危绑定、控制面证书）没有专门评审（`cloud-container-review` 只看托管 K8s 工作负载，`container-runtime-review` 只看宿主机运行时）；OAuth 2.0 / OIDC 的客户端注册与 scope 治理没有专门评审（`identity-sso-review` 从 IdP / 应用联邦视角浅层覆盖）；API 网关 / 边缘网关与 WAF 的路由鉴权、上游 TLS、WAF 模式、管理 API、转发头信任与 JWT 校验没有专门落点（`api-security` 做后端动态测试、`web-edge-review` 做代理 / 缓存协议）；UEFI Secure Boot 与固件启动链的主机侧姿态没有专门评审（`hardware-firmware-review` 只做固件镜像静态评审）。选题方向参考 A 的 API / 云 / 身份 / 操作系统安全主题与 B 的 API gateway、OAuth / OIDC、Kubernetes RBAC、UEFI / TPM 主题，并按「每批并行 3–6 个」的节奏一次评估并落地 4 个。本批不新增类目，仍为 20 个。

**落点**：

- `skills/kubernetes-control-plane-review/`（`cloud` 类目）：`SKILL.md` + `references/control-plane-review-checklist.md`（`KCP-1..KCP-50`）+ `references/verification-and-remediation.md`。只读评审 API server 匿名认证 / 授权模式 / 静态 token / insecure port / TLS 下限 / 客户端 CA / profiling / 审计与级别与去向 / 准入（NodeRestriction、PodSecurity）/ 静态加密与 provider / ServiceAccount issuer / 请求体上限 / 公网端点，etcd 客户端与 peer TLS / 匿名访问 / 暴露 / 加密 / 备份（缺失、未加密、未离线、过期），kubelet 匿名认证 / 授权模式 / 只读端口 / 证书轮换，RBAC 高危绑定与通配 / 节点限制 / 长生命周期 token，控制面证书到期，调度器与 controller-manager 监听与 profiling。
- `skills/kubernetes-control-plane-review/scripts/check_k8s_control_plane_posture.py` + `tests/test_check_k8s_control_plane_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`clusters` / `control_planes` / `k8s_clusters` / `kubernetes` / `records` / `instances` / `environments` 包装；`api_server.*` / `etcd.*` / `kubelet.*` / `scheduler.*` / `controller_manager.*` / `rbac.*` / `secrets.*` / `pki.*` 嵌套字段），`RULES` 登记 39 条规则（`KCP-*`），含 `KCP-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；10 个单测。
- `skills/oauth-scope-review/`（`identity` 类目）：`SKILL.md` + `references/oauth-scope-review-checklist.md`（`OAUTH-1..OAUTH-46`）+ `references/verification-and-remediation.md`。只读评审 implicit / password 授权、client credentials 的宽 scope、redirect URI 精确匹配 / 通配 / 明文 / 生产 loopback / 宽松匹配、PKCE S256 与 plain、token endpoint 认证方式、client secret 存放与过期、access / refresh / ID token 生命周期、刷新轮换与重用检测、DPoP / mTLS 发送方约束、scope 通配 / 管理权限 / 宽默认 / 最小化 / offline_access 同意 / 透传、动态客户端注册、introspection 暴露、端点 TLS、CORS 与令牌审计。
- `skills/oauth-scope-review/scripts/check_oauth_scope_posture.py` + `tests/test_check_oauth_scope_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`clients` / `records` / `oauth_clients` / `applications` / `apps` / `services` / `instances` 包装；`grants.*` / `redirect.*` / `pkce.*` / `tokens.*` / `scopes.*` / `client_registration.*` / `endpoints.*` / `audit.*` 嵌套字段），`RULES` 登记 34 条规则（`OAUTH-*`），含 `OAUTH-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；11 个单测。
- `skills/api-gateway-review/`（`api` 类目）：`SKILL.md` + `references/api-gateway-review-checklist.md`（`GW-1..GW-50`）+ `references/verification-and-remediation.md`。面向 Kong / Envoy / NGINX / APISIX / Traefik / 云 API Gateway 与 WAF 及同类产品的只读姿态评审：路由鉴权与 public 敏感暴露、通配方法、默认拒绝、上游明文 / 不校验证书、超时 / 写方法重试 / body 检查、WAF 启用 / block 模式 / 托管规则 / paranoia / 绕过路径 / 生产 test-mode / body 检查、管理 API 暴露与认证、监听 TLS 下限 / HTTPS 跳转 / HSTS / 客户端证书转发、限流与大小上限、XFF 信任 / 身份头剥离 / CORS、JWT audience / issuer / expiry / algorithm、API key 进 query、上游 allowlist 与 Host 覆盖、敏感日志 / 访问日志 / 调试端点 / 公网 metrics。
- `skills/api-gateway-review/scripts/check_api_gateway_posture.py` + `tests/test_check_api_gateway_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`gateways` / `records` / `instances` / `clusters` / `services` / `apis` / `environments` 包装；`routes` 列表与 `waf.*` / `upstream.*` / `tls.*` / `headers.*` / `limits.*` / `admin_api.*` / `logging.*` 嵌套字段），`RULES` 登记 45 条规则（`GW-*`），含 `GW-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测。
- `skills/uefi-secure-boot-review/`（`hardware` 类目）：`SKILL.md` + `references/uefi-secure-boot-review-checklist.md`（`UEFI-1..UEFI-48`）+ `references/verification-and-remediation.md`。面向 PC / 服务器机群与 UEFI 固件清单导出的只读姿态评审：Secure Boot 启用 / setup mode / 自定义模式、PK / KEK / db / dbx / MOK、unsigned 镜像、audit mode、USB / 网络 / 外部启动、启动顺序锁、固件管理员与启动密码、写保护、签名更新、capsule 更新、回滚保护、固件 EOL、Intel ME 制造模式、TPM 存在 / 启用 / owned / 测量启动 / 清除 / 证明、DMA 保护、Thunderbolt 安全、SMRAM 锁、SPI 写保护、启动完整性监控 / 固件清单 / 违规告警。
- `skills/uefi-secure-boot-review/scripts/check_uefi_posture.py` + `tests/test_check_uefi_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`hosts` / `records` / `endpoints` / `devices` / `assets` / `fleet` / `baselines` / `instances` 包装；`secure_boot.*` / `boot.*` / `firmware.*` / `tpm.*` / `hardening.*` / `monitoring.*` 嵌套字段），`RULES` 登记 37 条规则（`UEFI-*`），含 `UEFI-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；11 个单测。

**边界**：四个脚本均为**离线只读**，只解析本地 JSON / JSONL 导出物，不访问网络、不修改输入。不调用 Kubernetes API、不读取 Secret、不连接 etcd 或 kubelet、不执行 kubectl、不修改集群配置；不发起登录 / 授权流程、不调用 introspection / 撤销令牌、不探测 redirect URI、不修改客户端注册；不发送流量、不调用网关管理 API、不探测 WAF 规则、不修改路由或策略；不读取或写入固件、不调用 TPM、不修改 UEFI 设置、不重启主机。不做口令猜测或爆破，不导出密钥、令牌或固件内容。缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全（`--fail-on info` 可把完整性当作门禁）。正文、references 与脚本全部自写，未复制任何上游文本、脚本或 payload。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致（30 个文件）；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批在 `cloud` 类目新增 Kubernetes 控制面评审、在 `identity` 类目新增 OAuth 2.0 / OIDC 客户端与 scope 评审、在 `api` 类目新增 API 网关 / WAF 评审、在 `hardware` 类目新增 UEFI Secure Boot 与启动链评审，与 `cloud-container-review`（托管 K8s 工作负载）、`container-runtime-review`（宿主机运行时）、`identity-sso-review`（IdP 联邦）、`api-security`（后端 API 动态测试）、`web-edge-review`（代理 / 缓存协议）、`hardware-firmware-review`（固件镜像静态评审）边界清晰，不替代既有动态测试与静态分析能力，也不把静态候选冒充漏洞结论。

**验证**：`python scripts/validate_skills.py` → 59 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 399 tests OK（32 校验器 + 16 serverless + 335 其余离线脚本 + 14 无线 + 2 内置快照完整性）；四个新脚本 `--list-rules` 分别输出 39 / 34 / 45 / 37 条规则；定向测试 44/44 通过；四个新 skill 均通过 `quick_validate.py`；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实 Kubernetes 集群、真实 OAuth / OIDC 授权服务器或客户端、真实 API 网关 / WAF 或真实 UEFI 固件 / 主机上实跑**；输出是启发式候选，必须人工确认。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.12）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；4 个新 skill 已同步到 Suncrow 主仓 `skills/` 并推送（Suncrow commit `c36977fd`），两侧 59 个目录 / 211 个文件逐文件 SHA-256 一致（无仅左 / 仅右 / 不一致文件）；11 个内置快照未改动。

### 0.19 VPN 与远程接入、网络设备配置、服务网格与虚拟化平台安全姿态评审（2026-12-24，第十一批，一次 4 个）

**问题**：安全评审已覆盖 Web、API、云、容器、Kubernetes 控制面、客户端与中间件等方向，但仍有四块成体系的缺口：VPN 与远程接入网关自身的隧道协议与加密参数、客户端隔离、账号与 MFA、固件 / 客户端补丁没有专门评审（`network-service-review` 只把 VPN 端口当作通用服务暴露项，`crypto-tls-review` 只看通用 TLS）；路由器 / 交换机 / 防火墙的设备配置基线（管理面明文服务、AAA 与口令存储、路由协议认证、二层防护、SNMP、日志、CoPP、配置备份、固件）没有专门落点；服务网格的东西向工作负载身份、mTLS 模式、授权策略、入口网关 TLS 与出网管控没有专门评审（`kubernetes-control-plane-review` 只看集群控制面，`cloud-container-review` 只看工作负载，`api-gateway-review` 只看通用 API 网关）；vSphere / ESXi、Hyper-V、Proxmox VE、KVM / libvirt 等虚拟机管理平台与 hypervisor 的管理面、SSO / 权限、网络隔离、存储备份与 guest 集成隔离没有专门评审（`cloud-container-review` / `container-runtime-review` 覆盖容器，`hardware-firmware-review` / `uefi-secure-boot-review` 覆盖固件与启动链）。选题为本仓覆盖复盘驱动的自有方向，概念上对照 NIST SP 800-77 / 800-113 / 800-204A / 800-125 与 Istio / Linkerd / Consul / Envoy、VMware / Microsoft / Proxmox / libvirt 官方文档，并按「每批并行 3–6 个」的节奏一次评估并落地 4 个。本批不新增类目，仍为 20 个。

**落点**：

- `skills/vpn-remote-access-review/`（`network` 类目）：`SKILL.md` + `references/vpn-remote-access-review-checklist.md`（`VPN-1..VPN-50`）+ `references/verification-and-remediation.md`。只读评审管理界面 / 管理 API / SSH 暴露、管理 MFA 与来源限制、门户 HTTPS 与 TLS 下限、证书自签与到期，IKEv1 / aggressive mode / PSK / 默认 PSK / 弱算法 / 弱 DH、证书认证、IPsec PFS 与过宽流量选择器、PPTP、无 IPsec 的 L2TP、SSL VPN TLS 1.0，split tunnel、客户端隔离、设备姿态、每用户 ACL、会话超时与并发上限、DNS 泄露防护、Always-On，MFA、本地 / 默认账号、锁定、口令策略、证书吊销、SSO，固件 EOL / 陈旧 / 已知脆弱构建、客户端自动更新与 EOL，认证 / 管理 / 会话 / 日志外发审计。厂商中立，适用于 IPsec / IKEv2、SSL VPN、WireGuard、OpenVPN 等网关导出。
- `skills/vpn-remote-access-review/scripts/check_vpn_posture.py` + `tests/test_check_vpn_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`gateways` / `records` / `vpn_gateways` / `vpn` / `devices` / `instances` / `firewalls` / `concentrators` 包装；`exposure.*` / `ike.*` / `ipsec.*` / `legacy.*` / `remote_access.*` / `auth.*` / `patches.*` / `audit.*` 嵌套字段），`RULES` 登记 46 条规则（`VPN-*`），含 `VPN-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；11 个单测。
- `skills/network-device-config-review/`（`network` 类目）：`SKILL.md` + `references/network-device-config-review-checklist.md`（`ND-1..ND-52`）+ `references/verification-and-remediation.md`。面向路由器 / 交换机 / 防火墙（Cisco / Juniper / 华为 / H3C / Arista 等，厂商中立）的只读配置基线评审：管理面 telnet / HTTP / SSHv1 / 公网暴露 / VTY ACL 与空闲超时 / aux / HTTPS TLS 下限 / USB / 密码恢复，默认凭据、AAA 与本地回退、弱口令存储、明文 enable password、弱 enable secret、过宽特权、登录锁定、banner、本地口令策略，路由协议认证缺失 / 明文认证 / 前缀过滤 / max-prefix / 重分发过滤，DHCP snooping、DAI、BPDU guard、root guard、port-security、未用端口、VLAN 1、native VLAN，SNMPv1/v2c、默认 community、读写权限、SNMP ACL、边缘端口 CDP / LLDP、TFTP、finger、NTP 认证与可信源，日志启用 / 远程 / 时间戳 / 级别，CoPP、配置备份、固件 EOL / 陈旧。
- `skills/network-device-config-review/scripts/check_network_device_config.py` + `tests/test_check_network_device_config.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`devices` / `records` / `network_devices` / `switches` / `routers` / `firewalls` / `instances` / `assets` 包装；`management.*` / `auth.*` / `routing.*` / `switching.*` / `services.*` / `logging.*` / `control_plane.*` / `firmware.*` 嵌套字段），`RULES` 登记 52 条规则（`ND-*`），含 `ND-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；10 个单测。
- `skills/service-mesh-review/`（`cloud` 类目）：`SKILL.md` + `references/service-mesh-review-checklist.md`（`MESH-1..MESH-50`）+ `references/verification-and-remediation.md`。面向 Istio / Linkerd / Consul Connect / Envoy Gateway / App Mesh 等的只读姿态评审：控制面版本受支持 / EOL / 补丁年龄 / admin 暴露 / 内部 mTLS / 认证 / 准入 webhook fail mode 与超时 / RBAC / 审计，网格级与 namespace 级 mTLS 模式、PERMISSIVE namespace、PeerAuthentication、SDS、证书 TTL 与轮换、信任域隔离，sidecar 注入强制、明文工作负载、hostNetwork、privileged、root、token 自动挂载、镜像 digest 固定、capabilities、代理版本漂移，授权默认拒绝、通配规则、RBAC 策略、JWT 认证与 audience / issuer 校验、ext_authz 与 fail-closed、身份头净化、遗留 allow-all，入口网关 TLS 下限 / 跳转 / host 通配 / WAF / 证书自动轮换与到期 / 直接暴露 Pod / admin 端口，出网 registry-only / egress gateway / 通配目的地 / TLS origination / 审计，超时、无界重试、重试预算、异常点驱逐、连接池上限、熔断，访问日志 / 指标 / 链路追踪 / 敏感头记录 / Envoy admin / debug 端点 / 遥测接收端认证。
- `skills/service-mesh-review/scripts/check_service_mesh.py` + `tests/test_check_service_mesh.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`meshes` / `records` / `clusters` / `service_meshes` / `instances` / `environments` 包装；`control_plane.*` / `mtls.*` / `workload.*` / `authorization.*` / `gateway.*` / `egress.*` / `traffic.*` / `telemetry.*` 嵌套字段），`RULES` 登记 64 条规则（`MESH-*`），含 `MESH-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（含逐规则触发覆盖与规则表一致性检查）。
- `skills/virtualization-platform-review/`（`cloud` 类目）：`SKILL.md` + `references/virtualization-platform-review-checklist.md`（`VIRT-1..VIRT-50`）+ `references/verification-and-remediation.md`。面向 VMware vSphere / ESXi（含 vCenter）、Hyper-V、Proxmox VE、KVM / libvirt 等的只读姿态评审：hypervisor 与管理平台版本受支持 / EOL / 补丁年龄 / 补丁与加固基线漂移，管理界面 / host client / API 暴露、管理员 MFA 与来源限制、SSH 与 ESXi Shell、lockdown mode、DCUI、默认账号、本地管理员最小化、会话超时与陈旧会话回收，SSO 与 MFA 强制、本地 ESXi 账号、锁定、口令策略、共享管理员、过权角色、过宽 vCenter 权限、service account 最小权限，管理面 TLS 下限、证书有效 / 自签 / 到期，管理 / 存储 / vMotion 网络隔离、嵌套 hypervisor 暴露、VNC 与 VM Console、端口组 promiscuous / MAC 更改 / forged transmits，iSCSI CHAP、NFS 导出限制、SMB 签名、数据存储 / VM 加密、快照年龄与链深、备份启用与恢复演练，guest 工具、剪贴板、拖放、共享文件夹、USB 直通、嵌套虚拟化，集群 HA、主机隔离响应、平台配置备份、远程 syslog、NTP、审计日志与保留期。
- `skills/virtualization-platform-review/scripts/check_virtualization_platform.py` + `tests/test_check_virtualization_platform.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`platforms` / `records` / `hypervisors` / `clusters` / `vcenters` / `instances` / `environments` / `assets` 包装；`version.*` / `management.*` / `auth.*` / `tls.*` / `network.*` / `storage.*` / `guest.*` / `operations.*` / `monitoring.*` 嵌套字段），`RULES` 登记 62 条规则（`VIRT-*`），含 `VIRT-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（含逐规则触发覆盖与规则表一致性检查）。

**边界**：四个脚本均为**离线只读**，只解析本地 JSON / JSONL 导出物，不访问网络、不修改输入。`vpn-remote-access-review` 不连接网关、不发起 IKE / IPsec / TLS 握手、不做 IKE 指纹或用户枚举、不尝试口令、不测试 split tunnel 或 DNS 泄露、不改隧道或账号配置；`network-device-config-review` 不连接设备、不执行 CLI、不登录、不枚举 SNMP community、不发路由协议报文、不改配置；`service-mesh-review` 不连接集群、不调用 Kubernetes 或网格控制面 API、不探测 Envoy admin 端口（15000 / 15020 / 15014 等）、不读取工作负载证书、不向网格发送流量、不改任何策略；`virtualization-platform-review` 不连接 vCenter / ESXi / Hyper-V / Proxmox / KVM、不登录、不枚举权限、不打开控制台、不探测 VNC / API 端口、不改任何配置、不提供 guest 逃逸步骤。不做口令猜测或爆破，不导出密钥、令牌或证书私钥。缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全（`--fail-on info` 可把完整性当作门禁）。正文、references 与脚本全部自写，未复制任何上游文本、脚本或 payload。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致（30 个文件）；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批在 `network` 类目新增 VPN 与远程接入网关评审、网络设备配置基线评审，在 `cloud` 类目新增服务网格评审、虚拟化平台评审，与 `network-service-review`（通用服务暴露）、`network-internal-review`（内网分区与可达性）、`crypto-tls-review`（通用 TLS）、`kubernetes-control-plane-review`（K8s 控制面）、`cloud-container-review`（容器工作负载）、`container-runtime-review`（宿主机运行时）、`api-gateway-review`（通用 API 网关）、`hardware-firmware-review` / `uefi-secure-boot-review`（固件镜像与启动链）边界清晰，不替代既有动态测试与静态分析能力，也不把静态候选冒充漏洞结论。

**验证**：`python scripts/validate_skills.py` → 63 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 436 tests OK（32 校验器 + 16 serverless + 372 其余离线脚本 + 14 无线 + 2 内置快照完整性）；四个新脚本 `--list-rules` 分别输出 46 / 52 / 64 / 62 条规则；定向测试 37/37 通过（11 + 10 + 8 + 8）；四个新 skill 均通过 `quick_validate.py`；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实 VPN 网关、真实路由器 / 交换机 / 防火墙、真实服务网格集群或真实虚拟化平台上实跑**；输出是启发式候选，必须结合设备 / 网关实际配置、网格实际策略与 namespace 覆盖、平台角色继承与业务上下文人工确认。Suncrow 侧：`agent/deferred.go` 的 `skillIndexMax` 由 1200 提升到 2400 字节（63 个名字按 `name` + `, ` 拼接共 1306 字节，余量 1094 字节），Kali 上 `gofmt -l` 无输出、`go test ./agent -run 'SkillIndex|DeferredSystem' -count=1` 通过。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.13）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；4 个新 skill 已同步到 Suncrow 主仓 `skills/` 并推送（Suncrow commit `55455cd8`），两侧 63 个目录 / 227 个文件逐文件 SHA-256 一致（无仅左 / 仅右 / 不一致文件）；11 个内置快照未改动。

### 0.20 企业 PKI / CA、Git 平台组织治理、VoIP / SIP 与远程桌面安全姿态评审（2026-12-24，第十二批，一次 4 个）

**问题**：连续几批补齐网络、云与身份方向后，仍有四块成体系的缺口：企业 PKI / CA 的 CA 层级与离线根、HSM 密钥托管与可导出性、CA 角色分离与管理面、备份与恢复演练、NDES / SCEP / Web / HTTP 注册传输、证书模板权限（ACL）与 SAN / Subject / EKU 供给、审批与授权签名、CRL / OCSP 发布、CA 轮换与吊销应急没有专门评审（`crypto-tls-review` 只看端点 TLS 与证书链，`identity-ad-review` 只看 AD 对象 / ACL / GPO / Kerberos 委派）；GitHub Enterprise / GitLab / Bitbucket / Gitea 等 Git 托管平台的**组织级治理**——SSO / SCIM / MFA、默认仓库权限、外部协作者、fork / 删除 / 创建策略、IP allow list、审计日志外发、secret / code scanning、分支与 Tag 保护、ruleset 与 environment 保护、管理员与规则集 bypass、owner / 休眠管理员、deploy key / PAT / OAuth App / GitHub App / bot、Actions 策略与自托管 Runner、Webhook——没有落点（`cicd-pipeline-review` 看单条管线与 runner 信任边界，`crypto-secrets-review` 看密钥本身）；VoIP / SIP 的 PBX / SBC / SIP trunk 暴露与管理面、SIP TLS 与 SRTP / DTLS-SRTP、注册认证与 digest MD5、默认凭据与泛洪、身份头信任与匿名呼叫、拨号计划滥用（国际 / 高费率 / 通配路由 / 盲转 / 主叫伪造）、会议与语音信箱、自动配置与固件生命周期没有专门评审（`network-service-review` 只把 SIP / RTP 端口当通用服务暴露项）；RDP / VNC / RDS / VDI 的 3389 暴露与 VPN 门控、NLA / MFA、口令与锁定、共享 / 特权账号、Restricted Admin / Credential Guard、TLS 与 CredSSP 补丁、会话超时与重定向（剪贴板 / 磁盘 / 打印机 / USB）、VDI 池隔离 / 模板 / 网关认证、登录与会话审计没有专门评审（`vpn-remote-access-review` 只看 VPN 隧道本身，`network-service-review` 只看通用服务暴露）。选题为本仓覆盖复盘与边界缺口驱动的自有方向，概念上对照 NIST SP 800-57 / 800-32 / 800-58、RFC 5280 / 3261 / 3711、Microsoft AD CS / RDS 文档及 GitHub / GitLab / Bitbucket / Gitea 官方文档，并按「每批并行 3–6 个」的节奏一次评估并落地 4 个。本批不新增类目，仍为 20 个。

**落点**：

- `skills/pki-ca-review/`（`identity` 类目）：`SKILL.md` + `references/pki-ca-review-checklist.md`（`PKI-1..PKI-50`：范围与 CA 层级、密钥与备份、CA 角色与管理面、模板与签发审批、吊销 / OCSP 与生命周期、轮换 / 停用 / 应急、输出与交接）+ `references/verification-and-remediation.md`。只读评审根 CA 是否离线 / 是否域内根 / 跨证书与信任库、HSM 托管与密钥可导出性、密钥长度与弱算法、CA 管理员与角色分离、审计与备份 / 恢复仪式、CA Web 与 RPC 暴露、NDES / SCEP / HTTP / EPA 注册传输、模板 SAN / Subject / EKU / Enrollment Agent / 审批 / 授权签名 / ACL / 有效期 / 可导出密钥、CRL / CDP / OCSP 发布与自动注册、证书库存 / 保留期、CA 停用 / 模板变更 / 轮换 / 吊销 runbook。厂商中立，适用于 AD CS / EJBCA / Vault PKI / OpenSSL 等导出。
- `skills/pki-ca-review/scripts/check_pki_ca.py` + `tests/test_check_pki_ca.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`pkis` / `records` / `cas` / `certificate_authorities` / `pki` / `instances` / `environments` 包装；`version.*` / `hierarchy.*` / `keys.*` / `ca_security.*` / `templates.*` / `lifecycle.*` / `policy.*` 嵌套字段），`RULES` 登记 58 条规则（`PKI-*`，57 条姿态 + `PKI-INCOMPLETE-POSTURE`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（含逐规则触发覆盖与规则表一致性检查）。
- `skills/git-platform-review/`（`devsecops` 类目）：`SKILL.md` + `references/git-platform-review-checklist.md`（`SCM-1..SCM-50`：范围与组织清单、身份与组织边界、代码与发布保护、令牌 / 密钥 / 应用、CI / Actions 供应链、集成与审计、输出与交接）+ `references/verification-and-remediation.md`。面向 GitHub Enterprise Cloud / Server、GitLab.com / self-managed、Bitbucket、Gitea / Forgejo 的组织级治理只读评审：SSO / SCIM / MFA、默认仓库权限、外部协作者、创建 / 删除 / fork 策略、IP allow list、域名与审计日志外发、secret / code scanning 与 Dependabot、分支 / Tag / 环境 / 审批 / 签名 / 状态检查 / 管理员与规则集 bypass、owner / 休眠管理员 / 机器账号 / deploy key / PAT / SSH key / OAuth App / GitHub App / bot、Actions 允许列表与 token 权限、fork PR 策略、自托管 Runner、SHA 固定、制品保留期、Webhook / 集成令牌 / SSO 会话、审计保留与告警。厂商中立。
- `skills/git-platform-review/scripts/check_git_platform.py` + `tests/test_check_git_platform.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`platforms` / `records` / `orgs` / `organizations` / `projects` / `instances` / `environments` 包装；`org_security.*` / `repo_protection.*` / `iam.*` / `ci_actions.*` / `integrations.*` / `monitoring.*` 嵌套字段），`RULES` 登记 65 条规则（`SCM-*`，64 条姿态 + `SCM-INCOMPLETE-POSTURE`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（含逐规则触发覆盖与规则表一致性检查）。
- `skills/voip-sip-review/`（`network` 类目）：`SKILL.md` + `references/voip-sip-review-checklist.md`（`VOIP-1..VOIP-52`：范围与部署清单、暴露面与网络边界、TLS / 证书 / 媒体、注册与认证、拨号计划、会议 / 语音信箱 / 配置下发、日志 / 固件、输出与交接）+ `references/verification-and-remediation.md`。面向 Asterisk / FreePBX / 3CX / CUCM / Yealink / Grandstream / Teams Phone 等（厂商中立）的只读评审：PBX / SBC / SIP / 注册 / 管理面 / RTP 暴露与 SBC 放置、SIP TLS 下限与证书、SRTP / DTLS-SRTP、注册认证与 digest MD5、默认凭据 / 口令策略 / 锁定 / 注册泛洪、身份头信任 / 匿名呼叫 / 明文 UDP 注册 / 访客权限、国际与高费率拨号 / 出站 allow-list / 通配路由 / 受限分机外呼 / 盲转 / 主叫伪造 / 外转、会议与语音信箱、自动配置 / TFTP / provisioning key / 固件签名 / 设备枚举 / 配置接口、CDR / 认证日志 / 远端日志 / 敏感日志 / 保留期、话机与网关固件 EOL / 陈旧。
- `skills/voip-sip-review/scripts/check_voip_posture.py` + `tests/test_check_voip_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`deployments` / `records` / `pbxs` / `voip_systems` / `systems` / `instances` / `environments` 包装；`version.*` / `network.*` / `tls.*` / `auth.*` / `dialplan.*` / `conferencing.*` / `voicemail.*` / `provisioning.*` / `logging.*` / `firmware.*` 嵌套字段），`RULES` 登记 59 条规则（`VOIP-*`，58 条姿态 + `VOIP-INCOMPLETE-POSTURE`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（含逐规则触发覆盖与规则表一致性检查）。
- `skills/remote-desktop-review/`（`network` 类目）：`SKILL.md` + `references/remote-desktop-review-checklist.md`（`RDP-1..RDP-50`：范围与资产清单、暴露面与入口、登录认证、传输与会话、VDI / 网关、审计与补丁、输出与交接）+ `references/verification-and-remediation.md`。面向 RDS / Windows RDP / TigerVNC / Citrix / Horizon / Guacamole 等（厂商中立）的只读评审：RDP / VNC / TCP 3389 互联网暴露与 VPN 门控、来源限制、broker / 网关 / 管理门户暴露、NLA / MFA / 口令策略 / 锁定 / 默认 / 共享 / 特权账号 / SSO、Restricted Admin / Credential Guard、TLS 下限与证书、CredSSP 补丁状态、加密级别、会话与空闲超时 / 并发上限 / 剪贴板 / 磁盘 / 打印机 / USB / 音频 / 重连、VDI 池隔离 / 模板 / 网关认证与 MFA / 策略漂移 / 黄金镜像 EOL、登录审计 / 失败日志 / 会话记录 / 远端转发 / 保留期 / 异常告警、主机 EOL / 补丁 / 客户端支持。
- `skills/remote-desktop-review/scripts/check_remote_desktop_posture.py` + `tests/test_check_remote_desktop_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`fleets` / `records` / `pools` / `collections` / `instances` / `environments` / `hosts` 包装；`exposure.*` / `auth.*` / `tls.*` / `session.*` / `vdi.*` / `monitoring.*` / `patch.*` 嵌套字段），`RULES` 登记 49 条规则（`RDP-*`，48 条姿态 + `RDP-INCOMPLETE-POSTURE`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（含逐规则触发覆盖与规则表一致性检查）。

**边界**：四个脚本均为**离线只读**，只解析本地 JSON / JSONL 导出物，不访问网络、不修改输入。`pki-ca-review` 不连接 CA、不申请证书、不枚举模板、不触发注册、不导出私钥；`git-platform-review` 不调用 GitHub / GitLab / Bitbucket / Gitea API、不认证、不枚举仓库 / 成员 / 令牌 / 应用、不触发 Actions、不测试 Webhook；`voip-sip-review` 不连接 PBX / SBC / SIP 端口、不注册分机、不发起呼叫、不枚举账号、不利用拨号计划、不做口令暴力；`remote-desktop-review` 不连接 RDP / VNC、不认证、不枚举会话 / 主机 / 用户、不修改 GPO 或网关策略。缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全（`--fail-on info` 可把完整性当作门禁）。正文、references 与脚本全部自写，未复制任何上游文本、脚本或 payload。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致（30 个文件）；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批在 `identity` 类目新增企业 PKI / CA 评审，在 `devsecops` 类目新增 Git 平台组织级治理评审，在 `network` 类目新增 VoIP / SIP 语音与远程桌面（RDP / VNC / RDS / VDI）评审，与 `identity-ad-review`（AD 对象 / ACL / GPO / Kerberos 委派）、`crypto-tls-review`（端点 TLS 与证书链）、`cicd-pipeline-review`（单条管线与 runner 信任边界）、`crypto-secrets-review`（密钥本身）、`network-service-review`（通用服务暴露）、`vpn-remote-access-review`（VPN 隧道本身）边界清晰，不替代既有动态测试与静态分析能力，也不把静态候选冒充漏洞结论。

**验证**：`python scripts/validate_skills.py` → 67 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 468 tests OK（32 校验器 + 16 serverless + 404 其余离线脚本 + 14 无线 + 2 内置快照完整性）；四个新脚本 `--list-rules` 分别输出 58 / 65 / 59 / 49 条规则；定向测试 32/32 通过（8 + 8 + 8 + 8）；四个新 skill 均通过 `quick_validate.py`；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实 PKI / CA（AD CS / EJBCA / Vault PKI）、真实 Git 托管组织（GitHub / GitLab / Bitbucket / Gitea）、真实 PBX / SBC / SIP trunk 或真实 RDP / VNC / RDS / VDI 环境上实跑**；输出是启发式候选，必须结合 CA 实际模板 ACL 与信任链、平台规则集继承与组织策略、PBX 实际拨号计划与中继配置、GPO / 网关生效值人工确认。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.14）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；4 个新 skill 已同步到 Suncrow 主仓 `skills/` 并推送（Suncrow commit `f214d301`），两侧 67 个目录 / 243 个文件逐文件 SHA-256 一致（无仅左 / 仅右 / 不一致文件）；名称索引按 `name` + `, ` 计算为 1382 字节，仍在 `skillIndexMax = 2400` 以内（余量 1018 字节）；11 个内置快照未改动。

### 0.21 特权访问管理、备份与恢复韧性、网络准入控制与 MDM / BYOD 安全姿态评审（2026-12-24，第十三批，一次 4 个）

**问题**：连续补齐身份、网络与云方向后，仍有四块成体系的缺口：企业特权账号（域管 / root / 服务 / 云 / SaaS / 供应商 / 应急）是否纳入 PAM 保管、保管库加固（HSM / 加密 / 备份 / 封存 / 高可用）、签出审批与双人审批、口令轮换与对账、JIT / 非常驻、会话记录与命令审计、PAW / LAPS / SSH CA、PAM 管理员分离与复证此前没有专门评审（`identity-ad-review` 只看 AD 对象 / ACL / GPO / Kerberos 委派，`crypto-secrets-review` 只看密钥自身卫生）；备份平台自身的不可变 / Object Lock / 气隙 / 网络隔离、密钥与备份系统分离、管理面 MFA / RBAC / 角色分离、目录完整性与异常检测、真实恢复演练与 RPO / RTO 此前只散落在数据库 / 存储 / 虚拟化检查表的局部条目里；有线 / 无线 802.1X 强制、EAP 套件、supplicant 证书校验、MAB 回退与 open port、RADIUS / TACACS+ 加固、动态 VLAN / ACL / CoA、访客 / IoT / OT 分段、设备画像与终端姿态、fail-open 与绕过账号此前只有 `wireless-security-review` 的 WLAN 视角与 `network-internal-review` 的分段规则；MDM / UEM 的注册归属、设备合规、条件访问授权控制、应用允许列表与 MAM、工作资料隔离与选择性擦除、Wi-Fi / VPN / 证书配置分发、丢失 / 离职生命周期、管理面审计此前只有单个 App 的静态评审（`mobile-android-review` / `mobile-ios-review`）。

**落点**：

- `skills/privileged-access-review/`（`identity` 类目）：`SKILL.md` + `references/privileged-access-review-checklist.md`（`PAM-1..PAM-52`：范围与特权账号清单、保管库与凭据保护、签出 / 审批 / 轮换与 JIT、会话记录与审计、特权访问路径与分层、治理与第三方、应急 / 演练与输出）+ `references/verification-and-remediation.md`。面向 CyberArk / BeyondTrust / Delinea / HashiCorp Vault / Teleport / Entra PIM 等（厂商中立）的只读评审：账号纳管覆盖（域管 / 本地管理员 / root / 服务 / 云 / SaaS / 网络设备 / 数据库 / 应急 / 供应商），保管库 HSM / 加密 / 备份 / 封存 / 高可用 / 管理面暴露 / MFA / TLS / 审计，签出审批与双人审批、MFA、窗口上限、自动签入、轮换周期与对账、共享账号、常驻权限与 JIT、凭据是否可见，会话记录与命令审计、防篡改、复核、RDP / SSH / 数据库覆盖、保留期、可疑命令告警，PAW / 凭据提供程序 / LAPS / SSH CA / 交互式管理，PAM 管理员分离、供应商访问审批与到期、孤儿账号、复证、脚本硬编码与 API token 生命周期。
- `skills/privileged-access-review/scripts/check_pam_posture.py` + `tests/test_check_pam_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`pams` / `records` / `vaults` / `pam_programs` / `pam` / `deployments` / `instances` / `environments` 包装；`version.*` / `vault.*` / `coverage.*` / `checkout.*` / `session.*` / `access_paths.*` / `governance.*` 嵌套字段），`RULES` 登记 67 条规则（`PAM-*`），含 `PAM-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（安全姿态零 finding、每条规则可触发、规则表与单测一致、`*-INCOMPLETE-POSTURE` 仅 `info`、包装 / JSONL / 目录输入、`--fail-on` 与退出码、`--list-rules`、解析 / 用法错误返回 2）。
- `skills/backup-resilience-review/`（`ops` 类目）：`SKILL.md` + `references/backup-resilience-review-checklist.md`（`BKP-1..BKP-52`：范围与资产覆盖、不可变性与隔离、加密与密钥、凭据与管理面、完整性 / 目录与监控、恢复演练与 RTO / RPO、复制 / 保留 / 运维与输出）+ `references/verification-and-remediation.md`。面向 Veeam / Rubrik / Cohesity / Commvault / NetBackup / Azure Backup / AWS Backup 等（厂商中立）的只读评审：关键资产备份覆盖、不可变 / Object Lock / 气隙 / 网络隔离、静态与传输加密、密钥托管与备份系统分离、管理面 MFA / RBAC / 角色分离 / 默认凭据、目录完整性与篡改 / 异常检测、失败告警与日志外发、真实恢复演练（AD / 数据库 / 应用 / 干净环境 / DR 站点）与 RPO / RTO、副本异地与不可变、保留与补丁。
- `skills/backup-resilience-review/scripts/check_backup_posture.py` + `tests/test_check_backup_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`backups` / `records` / `platforms` / `backup_systems` / `repositories` / `deployments` / `instances` / `environments` 包装；`version.*` / `coverage.*` / `immutability.*` / `encryption.*` / `access.*` / `integrity.*` / `recovery.*` / `replication.*` / `operations.*` 嵌套字段），`RULES` 登记 63 条规则（`BKP-*`），含 `BKP-INCOMPLETE-POSTURE`（`info`）；同样支持 `--json` / `--fail-on` / `--list-rules`、退出码 `0/1/2` 与 8 个单测。
- `skills/network-access-control-review/`（`network` 类目）：`SKILL.md` + `references/network-access-control-review-checklist.md`（`NAC-1..NAC-52`：范围与身份源、802.1X 与 EAP、RADIUS / TACACS+ 基础设施、授权 / 动态 VLAN / ACL 与分段、MAB / 设备画像与终端姿态、访客 / BYOD 与生命周期、回退 / 监控 / 变更与输出）+ `references/verification-and-remediation.md`。面向 Cisco ISE / Aruba ClearPass / FortiNAC / Forescout / PacketFence / FreeRADIUS 等（厂商中立）的只读评审：有线 / 无线 802.1X 强制与 monitor 模式、EAP-TLS vs PEAP-MSCHAPv2 / 弱 EAP、supplicant 证书校验、机器与用户认证、MAB 回退与 open port、RADIUS / TACACS+ 的 TLS / 共享密钥 / accounting / 来源限制 / 代理 / EAP 证书、动态 VLAN / ACL / CoA、访客 / IoT / OT 分段、设备画像、无头设备、终端姿态、BYOD、访客生命周期与门户、fail-open 与绕过账号、审计与监控。
- `skills/network-access-control-review/scripts/check_nac_posture.py` + `tests/test_check_nac_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`nacs` / `records` / `deployments` / `nac_deployments` / `policies` / `instances` / `environments` / `sites` 包装；`version.*` / `enforcement.*` / `identity_source.*` / `radius.*` / `authorization.*` / `profiling.*` / `monitoring.*` 嵌套字段），`RULES` 登记 64 条规则（`NAC-*`），含 `NAC-INCOMPLETE-POSTURE`（`info`）；同样支持 `--json` / `--fail-on` / `--list-rules`、退出码 `0/1/2` 与 8 个单测。
- `skills/mdm-byod-review/`（`mobile` 类目）：`SKILL.md` + `references/mdm-byod-review-checklist.md`（`MDM-1..MDM-52`：范围与注册归属、设备合规策略、条件访问与准入、应用管理（MAM）与应用控制、数据保护与容器化、配置分发：Wi-Fi / VPN / 证书、生命周期、管理面 / 审计与输出）+ `references/verification-and-remediation.md`。面向 Intune / Jamf / Workspace ONE / MobileIron 等（厂商中立）的只读评审：注册归属与限制、work profile / iOS 监督、注册令牌、设备合规（口令 / 加密 / 越狱与 root 检测 / 最低 OS / 补丁滞后 / 威胁防护）、条件访问授权控制与旧版认证阻断、应用允许列表 / 侧载 / 受管商店、MAM（加密 / 剪贴板 / 另存为 / 备份 / 应用擦除）、工作资料隔离 / 选择性擦除 / 个人擦除限制、Wi-Fi / VPN / 证书配置、丢失 / 擦除 / 离职生命周期、管理面 MFA / RBAC / 审计与漂移告警。
- `skills/mdm-byod-review/scripts/check_mdm_posture.py` + `tests/test_check_mdm_posture.py`：纯离线、只读解析本地 JSON / JSONL 姿态导出物（`mdms` / `records` / `tenants` / `deployments` / `environments` / `instances` / `fleets` / `policies` 包装；`version.*` / `enrollment.*` / `compliance.*` / `conditional_access.*` / `apps.*` / `data_protection.*` / `profiles.*` / `lifecycle.*` / `governance.*` / `monitoring.*` 嵌套字段），`RULES` 登记 66 条规则（`MDM-*`），含 `MDM-INCOMPLETE-POSTURE`（`info`）；同样支持 `--json` / `--fail-on` / `--list-rules`、退出码 `0/1/2` 与 8 个单测。

**边界**：四个脚本均为**离线只读**，只解析本地 JSON / JSONL 导出物，不访问网络、不修改输入。`privileged-access-review` 不连接保管库、不签出 / 轮换凭据、不打开特权会话、不绕过审批或 MFA；`backup-resilience-review` 不连接备份服务器、不触发备份或恢复、不访问仓库或删除策略、不尝试解密或提取恢复点；`network-access-control-review` 不连接 NAC / RADIUS / TACACS+、不发起 802.1X 或 EAP 握手、不探测端口、不尝试绕过或伪造认证；`mdm-byod-review` 不调用 MDM API、不注册 / 擦除设备、不下发配置、不尝试越狱 / root 绕过或 MAM 逃逸。缺字段按 `*-INCOMPLETE-POSTURE`（`info`）标记，不把未导出当安全。

**渗透能力有没有削弱**：没有。11 个 Suncrow 内置快照保持逐字节一致（30 个文件）；未删改任何既有方法论、检查表、规则严重度、脚本能力或验证配方；本批在 `identity` 类目新增特权访问管理（PAM）评审，在 `ops` 类目新增备份与恢复韧性评审，在 `network` 类目新增网络准入控制（NAC / 802.1X）评审，在 `mobile` 类目新增 MDM 与 BYOD 评审，与 `identity-ad-review`（AD 对象 / ACL / GPO / Kerberos 委派）、`identity-sso-review`（MFA 与条件访问策略）、`crypto-secrets-review`（密钥卫生）、`cloud-storage-review` / `database-security-review` / `virtualization-platform-review`（存储 / 数据库 / 平台备份的局部条目）、`network-internal-review`（分段规则）、`wireless-security-review`（WLAN 安全模式）、`mobile-android-review` / `mobile-ios-review`（单 App 静态评审）边界清晰，不替代既有动态测试、静态分析或利用验证能力，也不把静态候选冒充漏洞结论。

**验证**：`python scripts/validate_skills.py` → 71 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 500 tests OK（32 校验器 + 16 serverless + 436 其余离线脚本 + 14 无线 + 2 内置快照完整性）；四个新脚本 `--list-rules` 分别输出 67 / 63 / 64 / 66 条规则；定向测试 32/32 通过（8 + 8 + 8 + 8）；四个新 skill 均通过 `quick_validate.py`；`git diff --check` 通过。脚本只在仓库夹具上离线实跑，**未在真实 PAM 保管库、真实备份平台、真实 NAC / RADIUS 或真实 MDM 租户上实跑**；输出是启发式候选，必须结合保管库生效策略、实际恢复演练记录、NAS / EAP 实际配置与 MDM 合规 / 条件访问生效值人工确认。

**文档同步**：`README.md`、`README_EN.md`、`docs/STRUCTURE.md`、`docs/COVERAGE.md`（§6.15）、`docs/UPSTREAM.md`、`AGENTS.md` 与本文件；4 个新 skill 已同步到 Suncrow 主仓 `skills/` 并推送（Suncrow commit `2202a6a2`），两侧 71 个目录 / 259 个文件逐文件 SHA-256 一致（无仅左 / 仅右 / 不一致文件）；名称索引按 `name` + `, ` 计算为 1484 字节，仍在 `skillIndexMax = 2400` 以内（余量 916 字节）；11 个内置快照未改动。
## 1. 结论摘要

| 仓库 | 定位 | 质量/活跃度 | 是否整体吸收 | 建议用法 |
|:---|:---|:---|:---|:---|
| A `Hi-FullHouse/CyberSecurity-Skills` | 通用网安知识清单（39 域 195 篇） | 单人 3 天完成、7 个月未更新、非 Agent 技能格式、Windows Defender 实测隔离 2 个文件 | **否** | 只作为选题与目录学的参考；不复制文件 |
| B `mukul975/Anthropic-Cybersecurity-Skills` | 818 个符合 agentskills.io 规范的通用安全 skill | 活跃、有校验与发布、但体量大、描述/分类有历史债、脚本有真实缺陷与供应链风险 | **否（不整库搬运）** | 吸收其**规范与少量契合选题**，按 Suncrow 实际工作流重写 |
| C `Pa55w0rd/secknowledge-skill` | 1 个路由 skill + 48 个懒加载 reference 的 Web + AI/LLM 安全测试知识库 | 与 Suncrow 业务最贴近、方法论成熟；但 **README 称 MIT 却无 LICENSE 文件**、耦合作者私有 skill 生态、半年未更新、与主仓内置 hunting skills 重叠 | **否（许可明确前不复制任何正文）** | 只吸收方法论（引用即证据、假设/确认分级、授权边界、懒加载路由）与选题思路 |

一句话方案：**上游只做「参考源」，不做「内容供应商」。** 我们吸收的是格式规范（来自 B）、证据纪律与方法论（来自 C）和少量主题思路（A + B），落地产出必须是结合 Suncrow 真实命令、接口和数据结构重写的自有 `SKILL.md`。

---

## 2. 评估方法

- 读取 GitHub API 元数据（stars、forks、issues、releases、created/pushed 时间、license）。
- `git clone --depth 1` 到本地 `_tmp` 实测：统计文件结构、解析 frontmatter、运行上游自带校验器。
- 抽查代表性 skill 正文、脚本与引用资料；查看 open issues / PR 中的实测缺陷报告。
- 观察克隆过程是否触发本机 Windows Defender。

固定评估基准（本方案引用的上游快照）：

| 仓库 | 默认分支 | 快照 commit | 快照日期 |
|:---|:---|:---|:---|
| A | `master` | `67d35c0cc8acf2687e6746c2b9c338ac804b8fdb` | 2026-05-15 |
| B | `main` | `87435c9b130524649ac81fbc06a886d074600ba5` | 2026-12-10 |
| C | `main` | `078de3baa6b325f5acc5338c62169532e8f922b4` | 2026-06-17 |

---

## 3. 仓库 A：Hi-FullHouse/CyberSecurity-Skills

### 3.1 基本事实

| 项 | 值 |
|:---|:---|
| 描述 | 一个由 AI 运维的网络安全 Skill 知识库 |
| 许可 | MIT（LICENSE 署名 `Copyright (c) 2025 AtomGit`，提交记录为「sync local project to AtomGit」） |
| 规模 | 约 938 KB、251 个文件；`39` 个模块、`195` 篇技能 `.md` |
| 社区数据 | 929 stars / 234 forks（评估日） |
| 历史 | 2026-05-15 创建；9 次提交、单一作者（Hi_jack2025）、3 天内完成；最后推送 2026-05-16；无 release / tag |
| 结构 | `NN-中文名-EnglishName/skills/<中文名>-<EnglishName>.md`，另有 `index.json`、`index.schema.json`、`agent-manifest.json`、`skill_query.py`、`.github/workflows/validate.yml` |
| 自检 | 本地运行 `python skill_query.py validate`：声明 195 / 实际 195，通过 |

### 3.2 它实际是什么

是**网络安全知识清单/百科**，不是 Agent Skills：

- 文件不是 `SKILL.md`，frontmatter 为 `id/title/category/difficulty/tools/last_updated/tags/subdomain/nist_csf/mitre_attack`，**没有 `name` / `description`**，agent 不会按技能机制自动发现与加载。
- 检索依赖它自带的 `index.json` + `skill_query.py`（相当于额外引入一套 Python 检索层）。
- 内容按 PTES 阶段组织（01 信息搜集 → 09 报告撰写），后半段大量是防御/合规/治理域（SOC 运营、IAM、零信任、合规、工控、IoT、区块链、勒索软件防御等），与 Suncrow 的运维、扫描编排、证据链关系不大。
- 篇幅：中位数约 7.4k 字符；193 篇可读文件的结构完整度尚可（`## 概述` 193/193、`## 核心技能` 190/193、`## 常用工具` 188/193、`## 参考资源` 193/193），外部链接 2,689 条（去重 2,012）。

### 3.3 优点

- 分类体系完整，对齐 PTES、OWASP、NIST SP 800-115、ATT&CK 等，便于做选题索引。
- 中文表达、命令示例与参考链接齐全，学习成本低。
- MIT 许可，保留署名即可复用。
- 少数资产有直接参考价值：09 模块的报告模板（Markdown / HTML / Word）、CVSS 漏洞评级、01/02 侦察与扫描清单、16 模块大模型安全。

### 3.4 问题与风险（实测）

1. **Windows Defender 直接隔离文件**：克隆后立刻删除了 2 个文件——
   `07-持久化-Persistence/skills/持久化-Persistence.md` 与 `03-漏洞利用-Exploitation/skills/Web漏洞利用-WebExploitation.md`，
   命中 `Backdoor:PHP/Perhetshell.A!dha`（严重级别 5）。内容是教学性质的 webshell / MSF Venom 片段，并非真恶意代码，但一旦进入我们的仓库，本机 clone/pull 会持续触发隔离，企业终端防护与 CI 扫描也会误报。
2. **质量与时效存疑**：典型 AI 批量生成节奏；`last_updated` 有 135/195 仍写 `2025-07`；7 个月无更新。
3. **已知错误未修**：开放 PR #2（2026-11-10，PR 作者在 DVWA 靶场实测）指出 9 处命令/前提错误（如 `nmap --interactive` 在新版已移除、Amass 首跑下载 libpostal 卡死、Kali 上 `httpx` 与 Python httpx 命名冲突、dash 不支持 `/dev/tcp` 等），至今未合并；`tools:` 字段混入「手动注入」等概念词。
4. **形态不兼容**：要当 skill 用，需重写 195 个文件或引入它的检索器，改造成本高、长期维护收益低。
5. **定位不匹配**：通用网安百科，不是「为 Suncrow 定制」，整库吸收会稀释仓库定位。
6. **署名细节**：LICENSE 版权方写的是 `AtomGit` 而非作者个人，派生时需在归属说明里如实记录。

### 3.5 对 A 的处置

- **不复制、不 fork 进正文、不做 submodule。**
- 仅将 A 的目录学与个别模板作为选题参考写入本方案；若未来借鉴了具体文本/结构，按 MIT 要求在对应文件注明 `Derived from Hi-FullHouse/CyberSecurity-Skills (MIT, commit 67d35c0)`。
- 不吸收任何 webshell / 持久化 / 钓鱼基础设施类的实操 payload 文本。

---

## 4. 仓库 B：mukul975/Anthropic-Cybersecurity-Skills

### 4.1 基本事实

| 项 | 值 |
|:---|:---|
| 描述 | 818 structured cybersecurity skills for AI agents；映射 6 大框架（MITRE ATT&CK v19.1、NIST CSF 2.0、MITRE ATLAS、D3FEND、NIST AI RMF、MITRE F3）；agentskills.io 标准 |
| 许可 | Apache-2.0（每个 skill 目录下还各带一份 11 KB 的 LICENSE 副本） |
| 规模 | 约 9 MB；`skills/` 下 818 个目录、4,484 个文件（`SKILL.md` 818、`references/` 1,457、`scripts/` 1,098、`assets/` 288） |
| 社区数据 | 37,976 stars / 4,671 forks / 95 open issues+PRs（评估日） |
| 历史 | 2026-02-25 创建；持续更新到 2026-12-10；4 个 release（v1.0.0 2026-03-11 → v1.3.0 2026-06-22）；主作者 mukul975（191 次提交）+ 社区贡献者 |
| 主要资产 | `skills/*/SKILL.md`、`index.json`（447 KB）、`tools/`（5 个校验/生成脚本）、`mappings/`、`.claude-plugin/`（marketplace/plugin 清单）、`AGENTS.md`、`ATTACK_COVERAGE.md`、`SCOPE.md` |
| 自检（本地实跑） | `validate-skill.py --all`：**818/818 PASS**；`validate-agentskills.py --strict`：通过但有非标准顶层字段提示；`lint-descriptions.py --all`：new failures 0 / grandfathered 980；`detect-collisions.py`：输出多组高相似描述对 |
| 杀软实测 | 本机 Windows Defender 克隆后无隔离（`git status` 干净） |
| 安装方式 | `npx skills add mukul975/Anthropic-Cybersecurity-Skills`，或直接 clone 后指向 `skills/` |

### 4.2 它是什么：真正的 Agent Skills 库

- 每个 skill 为扁平目录 `skills/<kebab-name>/SKILL.md`，`name` 与目录名严格一致（818/818）。
- frontmatter：`name`、`description`、`domain: cybersecurity`、`subdomain`、`tags`、`version`、`author`、`license`、`nist_csf`、`mitre_attack`，可选 `atlas_techniques`、`d3fend_techniques`、`nist_ai_rmf`、`mitre_f3`。
- 大量 skill 自带可执行 `scripts/agent.py`（809 个）与 `scripts/process.py`（282 个），以及 `references/api-reference.md`、`standards.md`、`workflows.md`、`assets/template.md`。
- 正文结构：When to Use → Prerequisites → Workflow（分步命令）→ Key Concepts → Tools & Systems → Common Scenarios → Output Format，正文中位数约 9.1k 字符。
- 描述统计：长度 97–1,016 字符（均 ≤1024）；含 `Use when` 544/818（66%）、含 `Keywords:` 仅 39/818、含负向触发（`Do not use` 等）仅 49/818——**它自己 AGENTS.md 定的「四要素」大部分 skill 并未做到**，靠 `lint-baseline.json` 把 980 条历史问题清零了。
- `subdomain` 有 46 个不同取值，存在明显分类漂移：
  `identity-access-management` 37 vs `identity-and-access-management` 2 vs `identity-security` 1；
  `soc-operations` 35 vs `security-operations` 28；
  `threat-hunting` 58 vs `threat-detection` 7；
  `zero-trust-architecture` 17 vs `zero-trust` 1；`red-teaming` 33 vs `red-team` 2；`ot-ics-security` 28 vs `ot-security` 1 等。

### 4.3 优点

1. **格式就是我们要的答案**：`name` + 面向发现的 `description`（做什么 / 何时用 / 关键词 / 负向触发）+ 分步流程 + 按需加载的 `references/scripts/assets`，可直接借鉴到我们 `templates/SKILL.md` 与 README 规范。
2. **工程化程度高**：`index.json` 自动生成、schema 校验、描述 lint、碰撞检测、稳定版本与发布，值得抄作业。
3. **真实活跃、有社区压力测试**：issue 里有人执行了全部 809 个 `agent.py` 并提交复现与修复 PR（#103、#193），也有人逐条核对标准时效性（#191、#192）。
4. 覆盖广（818 个、46 个子域），与 Suncrow 相关方向（外部侦察、Web/API 安全、漏洞管理、云、AI 安全、报告）有充足选题池。
5. Apache-2.0，商用/修改/再分发均可（需保留 NOTICE 与变更说明）。

### 4.4 问题与风险（实测 + 社区反馈）

1. **体量与噪声**：818 个 skill、4,484 个文件，且每个 skill 目录复制一份 11 KB Apache LICENSE（817 × 11,456 B ≈ 9.35 MB，几乎就是仓库的全部体积）；如果直接挂进 agent 的 skills 目录，818 条描述同时进入发现层，描述碰撞与误触发会显著上升（`detect-collisions.py` 已列出多组相似对）。大量模板化文件（811 个 `api-reference.md`、809 个 `agent.py`、352 个 `standards.md`）也带来较大审核量。
2. **脚本存在真实缺陷**：
   - issue #103（2026-07-05）：执行全部 809 个 `agent.py` 后确认 5 个可复现运行期崩溃（2 个 import 即 `NameError`）。
   - PR #193（2026-12-18）：修复上述 5 个缺陷，**至今 open 未合并**。
   - issue #200（2026-12-22，评估当日）：`implementing-api-gateway-security-controls/scripts/agent.py` 把 `timeout=30` 传给了 `dict.get()`，`audit_kong_gateway()` 必抛 `TypeError`。
   - issue #191 / #192：多条标准引用已过时（CISA BOD 22-01 已撤销、NIST IR 8547 仍链 2024 草案）。
3. **供应链风险（最重要）**：issue #188（2026-12-14）指出 **12 条 `pip install <name>` 指向工具方从未在 PyPI 发布的包名**；2026-06-24 至 07-24 有第三方账号把这 12 个名字全部抢注为占位包，PyPI 于 2026-09-16 将其隔离。若隔离解除，照着 skill 执行的 agent 会在持有令牌/会话的机器上安装攻击者发布的包。说明上游 SKILL.md 里的安装命令**不能默认信任**。
4. **描述与分类历史债**：只有 66% 的描述带 `Use when`、5% 有 `Keywords:`、6% 有负向触发；46 个 subdomain 标签不一致；980 条 lint 问题被 baseline 豁免。
5. **命名与归属**：名称含 `Anthropic`，但 README 明确声明与 Anthropic PBC 无关；是社区项目，引用时不要造成官方关联的误解。
6. **与 Suncrow 定位的关系**：它是通用安全操作手册，不含任何 Suncrow 资产；且 Suncrow 主仓 `skills/` 已有 11 个内置技能（`api-recon`、`api-security`、`bbot-recon`、`codeaudit`、`edr-bypass-re`、`ghidra`、`patch-diff`、`playwright-cli`、`rea`、`scopesentry`、`third-party-code-review`），其中不少上游选题与之重叠，吸收前必须查重。

### 4.5 对 B 的处置

- **不整库复制、不作为 git submodule 挂载、不安装到全局 skills 目录。**
- 吸收三样东西：
  1. **规范**：agentskills.io 风格的 frontmatter 与 description 写法、校验清单（name 与目录一致、description 四要素、≤1024 字符、体积控制、碰撞检查）。
  2. **少数选题**：只挑选与 Suncrow 运维/使用直接相关的主题，按第 7 节清单重写。
  3. **教训**：把「安装命令必须可验证、禁止未验证的 pip/npm 包名」写入我们自己的 skill 编写规范。
- 如需引用其原文，按 Apache-2.0 在文件头注明 `Derived from mukul975/Anthropic-Cybersecurity-Skills (Apache-2.0, commit 87435c9)`，并在仓库根 `NOTICE` 汇总；仅借鉴思路不复制文本时，在 `references` 列链接即可。
- 不复制其 `scripts/*.py`（存在已知缺陷且未按我们的场景验证）。

---

## 5. 仓库 C：Pa55w0rd/secknowledge-skill

### 5.1 基本事实

| 项 | 值 |
|:---|:---|
| 描述 | SecKnowledge - Web 与 AI 安全测试知识技能 |
| 规模 | 约 473 KB；根 `SKILL.md`（252 行 / 约 10.8k 字符）+ `references/` 48 个 `.md`（合计 12,986 行 / 约 500 KB，单文件 56–590 行、中位 243 行）+ `README.md` / `README_EN.md` |
| 社区数据 | 469 stars / 58 forks / 0 open issues+PRs（评估日） |
| 历史 | 2026-02-09 创建；5 次提交（Pa55w0rd 4 次 + Jiannan Liu 1 次）；v1.0 → v2.2.0；最后推送 2026-06-17；无 release / tag；仅 `main` 分支 |
| frontmatter | 仅 `name: secknowledge-skill`、`description`（775 字符，含 `TRIGGER` / `DO NOT trigger` 列表）、`metadata.version: 2.2.0` |
| 许可 | **README 与徽章写 MIT，但仓库没有 LICENSE 文件，GitHub API `license=null`**；内容自称提炼自 WooYun Legacy（GitHub `NOASSERTION`）、先知安全研究方法论（GitHub 无 license）、AISS 绿盟社区、OWASP |
| 杀软实测 | 本机 Windows Defender 克隆后无告警（`git status` 干净） |

### 5.2 它是什么

一个**「路由型」单技能知识库**：`SKILL.md` 只放触发条件、行为准则、三步使用流程和场景导航索引，具体知识放在 48 个 `references/*.md` 里按需懒加载。

- **覆盖范围**：Web 安全测试 12 个 `web-*.md`（SQLi / XSS / RCE / XXE / 反序列化 / 上传 / 遍历 / 泄露 / SSRF / 逻辑与认证 / 现代协议 / 部署供应链）+ AI/LLM 安全 34 个 `ai-*.md`（按 GAARM 5 大安全域 × 3 生命周期 + `claw-agent-threat-matrix.md` + `testing-methodology.md`、`gaarm-risk-matrix.md` 等），另有 `lessons.md` 维护记录。
- **流程设计**：Step 1 目标分类并定位 reference 列表 `L1` → Step 2 懒加载 `L2 ⊆ L1`（单次 ≤1000 tokens，大文件先 Grep/按 offset 读）→ Step 3 输出（L1→L4 方法论），引用集合必须 ⊆ `L2`，并带 checkpoint 等式验收（`已引用 + UNABLE TO CITE == 总假设数`）与「失败→重试→降级→不允许跳过」路径。
- **三条行为准则**：① Payload / CVE / 风险编号必须引用 reference 的具体章节，否则标 `UNABLE TO CITE`，禁止编造；② 区分「假设（需验证）」与「已确认（证据: …）」；③ 授权边界——无授权上下文只作分析、不给可直接武器化的完整链。
- **来源特征**：34 个 `ai-*` 文件标注「来源: AISS」；Web 部分标注源自 WooYun 漏洞库（如 `web-sqli.md` 称 27,732 条 SQLi 案例）；属二次整理/抓取再组织，个别文件有抓取残留（`ai-app-mcp.md` 首段语病、表格被拍平），`web-upload.md` 含「Webshell 免杀技巧速查」附录。

本地结构校验（自写脚本实测）：

- frontmatter 可被 PyYAML 解析；`name` 与仓库一致；`description` 775 字符、含 TRIGGER 与 DO NOT；
- 48 个 reference 文件全部存在，`SKILL.md` 中引用的 reference 无断链；只有 `lessons.md` 未出现在导航索引（内部维护文件）；
- 所有 reference ≤590 行（最大 `testing-methodology.md` 590、`web-logic-auth.md` 582），全部 ≤1000 行；总 12,986 行；
- 全文未发现 `pip install` / `curl | bash` 类安装指令。

### 5.3 优点

1. **三个仓库里与 Suncrow 业务最贴近**：Web 渗透 + AI/LLM 安全（Prompt 注入、越狱、MCP 投毒、Agent 越权、RAG/记忆投毒、沙箱逃逸）正是 Suncrow「AI-driven autonomous pentesting」的两个工作面；也是唯一在「AI Agent 安全测试」上成体系的。
2. **Agent-native 且形态轻盈**：标准 `SKILL.md` + 强触发/负向触发 description；`1 个路由 skill + N 个懒加载 references` 的结构只让 1 条描述进入发现层，远优于 B 的 818 条描述同时竞争。
3. **方法论成熟，与 Suncrow 的 evidence-backed 理念同源**：引用即证据、`UNABLE TO CITE` 反幻觉、假设/确认分级、授权边界、失败降级、checkpoint 验收、`lessons.md` 复盘机制，都值得直接借鉴到我们的模板与写作规范。
4. 中文、体量适中（约 500 KB）、有版本演进（v1.0 → v2.2.0，含结构性重构与拆分优化记录），且说明文档诚实记录了自身审计修复项。

### 5.4 问题与风险

1. **许可不明确（最大硬伤）**：README / 徽章写 MIT，但**没有 LICENSE 文件**，GitHub 识别为无许可；默认版权下未经许可不能复制与再分发。同时它声明知识提炼自第三方（WooYun Legacy、先知方法论、AISS、OWASP），这些上游项目的许可并不清晰（`tanweai/wooyun-legacy` 为 `NOASSERTION`，`tanweai/xianzhi-research` 无 license）。**在作者补齐 LICENSE 或给出书面许可前，只能链接与借鉴思路，不能把正文复制进我们仓库。**
2. **耦合作者私有 skill 生态**：description 与正文大量路由到 `code-audit-skill`、`llm-wiki`、`mira-pi-tester`、`mira-pi-ingest`、`agent-threat-modeling` 等并不存在于我们环境的技能，还写有 `preview.mira.day`、`Mira handbook` 等私有语境；直接引入会造成错误路由，必须重写 description 与触发条件。
3. **定位是「攻击手册」而非「Suncrow 运维」**：它与 Suncrow 主仓内置的 11 个 hunting skills（`api-security`、`api-recon`、`bbot-recon`、`codeaudit`、`ghidra`、`rea`、`patch-diff`、`edr-bypass-re` 等）功能高度重叠；它是给「做渗透测试的 agent」的通用知识库，不是「维护/运营 Suncrow」的技能。整库塞进 Suncrow 的技能上下文会与内置 hunting skills 抢触发。
4. **内容合规风险**：含大量攻击实操（Web 绕过、Webshell 免杀速查、容器逃逸、越狱 payload、GAARM 风险条目等）；本次 Defender 未告警，但公共仓库/企业终端仍有合规审查与误报风险。
5. **质量与时效**：5 次提交、单一作者、0 issue/PR、无 release/tag，最后更新 2026-06-17（约半年前）；AI 知识基于 AISS 2026-06 快照与 OWASP 2025/2026 版本，会随标准演进而过时；部分 AI 文件是社区站点内容的二次搬运，存在语病、表格拍平、案例无复现等退化证据；「88,636 案例」等规模数字无法独立核验。
6. **description 过长带来的路由负担**：775 字符、8 条 DO-NOT，挤占发现层预算；若与自有 skill 同时装载需处理优先级与边界。

### 5.5 对 C 的处置

- **不整库复制、不并入正文**：许可缺失 + 作者私有生态耦合 + 与主仓内置 hunting skills 重叠。
- 只吸收方法论与结构范式：
  1. 「引用即证据」纪律：`[引用]` / `UNABLE TO CITE`/`UNABLE TO ASSESS`、假设 vs 已确认分级、授权边界、失败降级与 checkpoint 验收 → 写进我们的 `templates/SKILL.md`，与 Suncrow evidence chain 天然契合。
  2. `1 个路由 skill + N 个懒加载 references` 的形态 → 未来若做「Suncrow OffSec 知识包」可参考该组织方式（且单文件控制在 ~500 行内）。
  3. 选题思路：GAARM 5 域 / OWASP LLM、ASI 分类可作为我们 `llm-app-security-review` 的检查清单灵感，用自己的话重写并注明灵感来源链接。
- 若确需复用 C 的正文：先推动作者补 LICENSE 或取得书面授权；获准后也应作为**独立 companion repo / 可选安装包**，放在 Suncrow 内置 hunting skills 侧，不并入本维护仓。

---

## 6. 四库对比与定位

| 维度 | A CyberSecurity-Skills | B Anthropic-Cybersecurity-Skills | C secknowledge-skill | 我们 Suncrow-OffSec-Skills |
|:---|:---|:---|:---|:---|
| 形态 | 知识清单（.md 非 SKILL.md） | 标准 Agent Skills（818 个独立 skill） | 1 个路由 `SKILL.md` + 48 个懒加载 `references/` | 原生风格 Agent Skills（扁平 `skills/<name>/SKILL.md`，frontmatter 仅 `name` + `description`） |
| 定位 | 通用网安百科 | 通用安全操作手册库 | Web + AI/LLM 安全测试知识库 | **Suncrow 专属 + 通用 agent 双轨** |
| 许可 | MIT（版权署名 AtomGit） | Apache-2.0 | README 写 MIT，**无 LICENSE 文件** | 自研内容 Apache-2.0；Suncrow 内置快照保留 AGPL-3.0 与原署名 |
| 活跃度 | 低（7 个月未更新） | 高（持续更新、有 release） | 中低（5 次提交，最后 2026-06-17） | 新建 |
| 可直接用性 | 低（需自建检索/改造） | 高（但需筛选与验证） | agent-native 好，但耦合作者私有 skill 生态且许可不明 | — |
| 主要风险 | 过时、AV 隔离、定位不符 | 体量/噪声、脚本缺陷、PyPI 抢注风险、分类漂移 | 无许可文件、知识来源权利链不清、与主仓 hunting skills 重叠 | 避免被上游同化 |

吸收原则（双轨版，2026-12-22 修订）：

1. **双轨定位**：skill 要么回答「它帮 agent 完成哪项 Suncrow 任务」（Suncrow 专属，可用 `suncrow-` 前缀，如 `suncrow-scan-ops`），要么是任何 agent 可独立使用的通用安全能力（中性命名，如 `vuln-triage`、`pentest-report`、`llm-app-security-review`）。通用 skill 若能与 Suncrow 结合，把 Suncrow 写成首选数据源，而不是写进名字。
2. **原生风格**：遵循 Suncrow 原生 skill 与 agent skills 通用约定（`skills/<name>/SKILL.md`、frontmatter 仅 `name` + `description`、按需 `references/` / `scripts/` / `assets/`）；不引入私有 schema 与强制标题，类别在 README 分节维护。
3. **重写而非搬运**：第三方上游内容是素材，不是成品；命令、路径、接口、术语替换为 Suncrow 当前事实（以主仓代码与 `AGENTS.md` 为准）或写成与产品无关的通用方法。Suncrow 内置 skill 是唯一例外：原样快照复制，不改写。
4. **白名单**：一次只落 1–2 个，验收通过再下一个；不搞「批量导入」。
5. **可验证**：命令 / 结论对照主仓代码或目标环境实跑；未实跑就在正文「维护信息」如实注明，不写「已验证」。
6. **先查重**：11 个 Suncrow 内置 skill 已作为快照在本仓 `skills/`；新增前对照本仓 51 个 skill（11 个内置快照 + 40 个自研）与 `docs/COVERAGE.md`，重复的方向改进现有 skill，不再另起新名。
7. **来源可追**：派生 skill 在正文「维护信息」注明上游仓库、commit、许可与「改写 / 仅参考」关系。

---

## 7. 吸收计划（落地路线）

### Phase 0：登记与规则（已完成）

- 提交本评估方案到 `docs/upstream-evaluation-and-absorption-plan.md`。
- 在 `README` 增加文档入口；在 `README` 维护约定中明确上游使用规则（仅参考、重写、署名、禁止复制脚本）。
- 记录上游基线：A `67d35c0`（MIT）、B `87435c9`（Apache-2.0）、C `078de3b`（许可待确认，仅登记不复用正文），复核周期每季度一次，只做人工 diff，不自动合并。

### Phase 1：升级 skill 规范与护栏（已完成；最终规范见 §0，以下为历史草案）

> 注：下面草案里的自定义字段（`domain: suncrow`、`category` 词表、frontmatter `source` 字段等）已在最终方案中作废：
> frontmatter 只保留 `name` + `description`，类别在 README，来源与验证状态在正文「维护信息」。草案保留仅作记录。

1. 更新 `templates/SKILL.md` 与 `README.md` 的规范，对齐 B 被验证有效的部分，并补充 C 的方法论纪律：
   - `name` = 目录名，小写 kebab-case，≤64 字符；
   - `description` ≤1024 字符，必须包含：做什么、`Use when …` 触发语、`Keywords:`、`Do not use for … — use <other-skill>`（有竞争 skill 时）；
   - 正文控制在 ~500 行内，长资料放 `references/`，可执行代码放 `scripts/`，模板放 `assets/`；
   - 固定 `domain: suncrow` 与有限的 `category` 词表（如 `ops`、`scan`、`vuln`、`report`、`llm-security`、`recon`），不允许自由新增同义标签。
   - 新增「证据纪律」一节（借鉴 C）：结论必须标明依据（命令输出 / 文件:行 / 证据 ID），无法核实就写 `UNVERIFIED` / `UNABLE TO CITE`；区分「假设（待验证）」与「已确认（证据: …）」；对外部主动扫描/利用类动作要求写明授权前提。
   - 新增「体积与路由」规则：正文只放路由与流程，长知识放 `references/` 按需加载（可参考 C 的约定：单文件 ≤500 行、大文件拆分并在索引中登记）；description 保持精炼，负向路由只指向真实存在的本仓 skill。
2. 新增轻量校验（`scripts/validate_skills.py` 或 pre-commit）：
   - frontmatter 可解析、必填字段齐全、`name` 与目录一致、`description` 长度与四要素检查、相对链接有效、无密钥；检测与已有 skill 的描述相似度。
3. 编写约定补充（源自 B #188 的教训）：
   - skill 中的安装命令必须指向官方来源或镜像已装工具；禁止写入未经确认所有权的 PyPI/npm 包名；需要 `pip install` 时固定版本并优先使用镜像内工具。

### Phase 2：试点落地（已完成；最终名称以 §0 为准：`vuln-triage`、`pentest-report`，另落地 `suncrow-scan-ops`）

| 拟建 skill | 参考来源 | 要做成什么（Suncrow 化） | 优先级 |
|:---|:---|:---|:---|
| `vuln-triage` | A：09 漏洞评级与 CVSS、26 漏洞管理；B：`vulnerability-management` 子域（如 `building-vulnerability-aging-and-sla-tracking`） | 证据优先的 finding 研判：去重、分级、处置；Suncrow 只读 MCP/REST 优先，通用 findings 亦可 | P1 |
| `pentest-report` | A：09 三套报告模板 + `报告编写-PentestReport`；B：报告输出结构 | 由 finding 证据生成可交付 Markdown 报告：Suncrow `/api/report` 与导出优先，通用版式亦可 | P1 |

验收标准（DoD）：

- `SKILL.md` 通过 Phase 1 校验；`description` 四要素完整；
- 流程中的 Suncrow 命令/接口/字段来自主仓当前代码并经实跑或单测验证；
- 不含未验证的安装命令与敏感信息；
- 文件头含来源说明（参考来源 commit、许可、改写关系）；
- 在真实/靶场数据上走通一次并记录验证日期。

### Phase 3：扩展候选（已全部落地）

| 拟建 skill | 参考来源 | 与 Suncrow 的结合点 | 备注 |
|:---|:---|:---|:---|
| `llm-app-security-review` | A：16 大模型安全（10 篇）；B：`ai-security` 子域（如 `detecting-indirect-prompt-injection`、`defending-llms-with-guardrails`、`continuous-llm-red-teaming-with-promptfoo`）；C：`ai-*` 34 篇的 GAARM 5 域 / OWASP LLM·ASI 分类（仅借鉴分类框架） | 通用 LLM / Agent 授权评审（不绑定 Suncrow）；Suncrow 中发现的普通 Web/API finding 交回 `vuln-triage` / `pentest-report` | **已落地**（中性名称）；C 内容许可未明，不复制原文 |
| `web-authz-review` | A / B：Web 测试选题方向；C：Web 方法论分类（仅参考，未复制文本） | 通用 Web 授权评审方法论；与内置 `playwright-cli`（浏览器操作层）、`api-security`（协议层）、`codeaudit`（白盒）分工 | **已落地**（中性名称）；与 Suncrow 无关，发现的普通 finding 交回 `vuln-triage` / `pentest-report` |
| `recon-asset-intake` | A：01 信息搜集（7 篇）；B：`performing-subdomain-enumeration-with-subfinder`、`conducting-external-reconnaissance-with-osint` | 把侦察结果规范化后导入任务 / 资产面（Suncrow 模式写进 references） | **已落地**（中性名称，Suncrow 优先）；与内置 `bbot-recon` / `api-recon` / `scopesentry` 分工：只做归一化与导入，不扫描 |
| `supply-chain-intake-review` | A：25 供应链安全；B：#188 事件与相关 skill | 审核待引入的包 / 镜像 / 模型 / 数据集：包名所有权、版本与哈希固定、安装期行为、许可与来源 | **已落地**（中性名称）；与内置 `third-party-code-review`（Suncrow 第三方代码引入门禁）分工，不替代它 |
| `suncrow-scan-ops`（自研） | 无上游 | 基于主仓 `AGENTS.md`、`scripts/git-sync.ps1`、`deploy-kali.ps1` 编写部署、回滚、扫描节点排障 | **已落地**（Suncrow 专属，唯一保留 `suncrow-` 前缀） |
| `cloud-*`（4）、`network-*`（2）、`identity-*`（2）、`mobile-android-review` / `mobile-ios-review` / `client-storage-review`、`crypto-*`（3）、`hardware-firmware-review` / `iot-device-review` / `ot-network-review` | A / B：对应域的方法与选题方向；C：Web / AI 方法论分类（仅参考，未复制文本） | 各域通用授权评审方法论与检查表（与 Suncrow 无关） | **已落地**（17 个中性名称，2026-12-22；各带一份 `references/*-checklist.md`） |
| `cloud-serverless-review` | B：`performing-serverless-function-security-review` 等（仅选题方向，未复制文本） | 通用 Serverless / FaaS 评审；与 `cloud-iac-review` / `cloud-iam-review` / `cloud-container-review` 分工 | **已落地**（2026-12-23，可执行层第一批；带离线模板检查脚本与 16 个单测，见 §0.5、§0.10） |

明确**不做**的方向：新增持久化/痕迹清除/钓鱼基础设施/WebShell 等以「攻击实操 payload」为主的自研条目；Suncrow 已内置的 `edr-bypass-re` 作为原样快照保留（其正文自带授权边界与隔离实验要求），不因它的存在扩张武器化类目；防御检测类（SOC、威胁狩猎、取证、零信任、合规治理等）如无具体 Suncrow 场景不引入。

**2026-12-22 覆盖复盘补充**：按三个上游的全量主题清单逐类复核（A 39 域 / 195 篇、B 818 个、C 48 个 references）后，补齐了原方案未展开的高价值缺口：`web-injection-review`、`web-xss-review`、`cicd-pipeline-review`（新类目 `devsecops`）与 `llm-app-security-review/references/agentic-mcp-checklist.md`；逐主题判定、候选 backlog 与有意不做清单落在 [`COVERAGE.md`](COVERAGE.md)。全部为自有措辞，未复制任何上游正文、脚本或 payload。

**2026-12-22 持续复盘补充**：复核 backlog 后追加 `web-edge-review`（HTTP 请求走私 / 反同步、HPP、缓存投毒 / 欺骗、规范化与代理信任边界）与 `web-ssrf-review`（URL 抓取面、scheme / 主机 / IP / 重定向 / DNS / egress 与 canary 验证），均为自有措辞、reference only；`web-authz-review`、`web-injection-review` 已补充分工与路由说明。

### Phase 4：持续维护

- 每季度复核上游基线：B 看新 release / 新增与安全相关的 skill / 已修复缺陷；A 看是否恢复维护；C 看是否补 LICENSE 与恢复更新。
- 上游更新不自动同步：先更新本方案的「上游快照表」，再决定是否改写某个自有 skill。
- Suncrow 内置快照也不自动同步：主仓 `skills/` 有变更时按 `README.md`「与 Suncrow 的联动」整目录回流，并更新 `docs/UPSTREAM.md` §1 的基线 commit 与日期。
- 每新增一个 skill 在 README 的索引中登记（名称、一句话描述、来源）。

---

## 8. 风险登记

| 风险 | 来源/证据 | 缓解措施 |
|:---|:---|:---|
| 恶意/敏感文本触发终端防护 | A 实测：Defender 隔离 2 个文件（`Backdoor:PHP/Perhetshell.A!dha`） | 不收录 webshell/持久化 payload 类内容；派生内容先过本机 Defender 与仓库 secret 扫描 |
| 上游安装命令被投毒 | B #188：12 个 PyPI 包名被第三方抢注（后被隔离） | 不直接执行上游脚本；工具优先用镜像已装版本；安装必须写明官方来源并固定版本 |
| 上游脚本/命令本身有 bug | B #103（5 个崩溃）、#193 未合并、#200 评估当日新增；A PR #2 的 9 处实测错误 | 不复制上游 `scripts/`；引用命令前在当前环境实测并标注验证日期与版本 |
| 内容过时 | A 135/195 篇标注 2025-07；B #191/#192 标准引用过时 | 不照抄年份/版本号；涉及外部标准时链接到权威现行版本并记录复核时间 |
| 许可与署名不合规 | A 版权署名为 AtomGit；B Apache-2.0 要求 NOTICE 与变更说明 | 派生文本保留上游版权/许可并写明 commit 与修改；仅借鉴思路也列参考链接 |
| 上游许可缺失 / 权利链不清 | C：README 称 MIT 但无 LICENSE 文件（GitHub `license=null`）；其知识来源 wooyun-legacy 为 `NOASSERTION`、xianzhi-research 无 license | 未取得明确许可前不复制 C 的任何正文；只登记链接与自研改写；可向作者反馈补 LICENSE |
| 技能路由冲突 / 私有生态耦合 | C 的 description 775 字符、含指向 `mira-*`、`code-audit-skill`、`llm-wiki` 等不存在技能的负向路由 | 只借鉴方法论；若未来引入须重写 description 并删除外部路由，且不与本仓 skill 同时抢触发 |
| 上下文污染/误触发 | B 818 个描述、`detect-collisions.py` 多组相似对、980 条 lint 豁免 | 白名单选题；类目词表见 `docs/STRUCTURE.md` §3；新增 skill 必过描述相似度检查与 README 分节登记 |
| 与现有 skills 重复 | 本仓已有 11 个 Suncrow 内置快照 + 60 个自研 skill | 选题前对照本仓 `skills/` 71 个目录与 `docs/COVERAGE.md`；重复时改进现有 skill，只保留一个 |
| 维护成本失控 | 上游 4,484 个文件、约 9.4 MB（其中 817 份各 11 KB 的 LICENSE 副本合计约 9.35 MB） | 第三方上游只留链接、不 vendoring；唯一保留的复制内容是 Suncrow 内置快照（11 个目录 / 30 个文件，约 258 KB），按主仓变更整目录同步、不扩散 |

---

## 9. 已决与待定

已决（2026-12-22）：

- 仓库许可：本仓自研内容 **Apache-2.0**（根 `LICENSE`）；Suncrow 内置快照保留主仓 AGPL-3.0 与原署名，第三方参考来源记在 `NOTICE`。
- 目录与命名：`skills/` 扁平原生布局；自研通用 skill 均用中性名（`vuln-triage`、`pentest-report`、`llm-app-security-review` 等共 60 个，完整清单见 README），仅 `suncrow-scan-ops` 保留 `suncrow-` 前缀；Suncrow 内置快照保留主仓原名。
- frontmatter 只保留 `name` + `description`；类别在 README 分节，验证状态 / 基线 / 来源在正文「维护信息」。
- 上游 A / B / C 只作参考、不复制；C 在许可明确前不复制任何正文；吸收内容按 §0.4 直接落进 `skills/<name>/`。
- Suncrow 内置 11 个 skill 作为唯一原样复制内容放在 `skills/<name>/`（基线 `0a2b310`，2026-12-22）；应用到 Suncrow 的方式与双向同步约定见 `README.md`「与 Suncrow 的联动」。

仍待办：

- 在 operator 的 Kali 主机上实跑 `suncrow-scan-ops` 的部署 / 复核流程，并在正文「维护信息」记验证日期。
- 在真实 Suncrow 实例或导出数据上走通 `vuln-triage`、`pentest-report` 的 Suncrow 模式，以及 `recon-asset-intake` 的只读资产库查询 / 导入流程。
- 是否联系 C 作者 Pa55w0rd 补 LICENSE 或给书面授权（复用其 Web / AI 语料前必须）。
- 原规划的自研类目与 18 个目录已全部落地，覆盖复盘后补齐 3 个自研 skill 与 `devsecops` 类目，持续复盘再追加 `web-edge-review`、`web-ssrf-review`、`web-file-access-review` 与 `email-auth-review`，可执行层第一批补 `cloud-serverless-review` 与 `web-authz-review/references/race-and-state-review.md`，第二批为其余 31 个自研 skill 全部补齐离线只读脚本与单测，第三批补 4 篇深度 reference，第四批补 `wireless-security-review`，第五批补 `database-security-review`，第六批补 `dns-security-review`，第七批补 `graphql-security-review`，第八批一次补 `electron-security-review`、`browser-extension-review`、`grpc-security-review`、`message-broker-review` 并新增 `middleware` 类目，第九批一次补 `websocket-realtime-review`、`cloud-network-review`、`container-registry-review`、`container-runtime-review`，第十批一次补 `kubernetes-control-plane-review`、`oauth-scope-review`、`api-gateway-review`、`uefi-secure-boot-review`，第十一批一次补 `vpn-remote-access-review`、`network-device-config-review`、`service-mesh-review`、`virtualization-platform-review`，第十二批一次补 `pki-ca-review`、`git-platform-review`、`voip-sip-review`、`remote-desktop-review`，第十三批一次补 `privileged-access-review`、`backup-resilience-review`、`network-access-control-review`、`mdm-byod-review`（当前 20 个类目 / 71 个 skill，11 个内置快照 + 60 个本仓自研，60/60 自研 skill 带离线只读脚本与单测，共 500 个单测；已同步 Suncrow 主仓 `skills/`，Suncrow commit `2202a6a2`，两侧 71 目录 / 259 文件 SHA-256 一致）；后续扩展方向见 `docs/STRUCTURE.md` §3.2（只记录方向、不预建目录），上游主题级判定与候选 backlog 见 `docs/COVERAGE.md`。60 个自研 skill 的方法论与离线脚本尚未在真实项目中全部实跑验证（脚本只在 `tests/` 的仓库夹具上跑过单测；无线检查未在真实无线环境 / AP / BLE 设备实跑，数据库检查未在真实数据库实例实跑，DNS 检查未在真实域名 / 区域 / 解析器实跑，GraphQL 检查未在真实服务 / 端点 / schema registry 实跑，Electron / 浏览器扩展 / gRPC / 消息中间件检查未在真实应用、扩展、服务或集群实跑，WebSocket / 云网络 / 镜像仓库 / 容器运行时检查未在真实实时服务、云账号 / VPC、registry 或容器宿主机实跑，Kubernetes 控制面 / OAuth scope / API 网关 / UEFI 检查未在真实集群、授权服务器 / 客户端、网关 / WAF 或固件 / 主机实跑，VPN / 网络设备 / 服务网格 / 虚拟化平台检查未在真实网关、网络设备、网格集群或虚拟化平台实跑，PKI / CA / Git 平台 / VoIP / SIP / 远程桌面检查未在真实 CA、Git 组织、PBX / SBC / SIP trunk 或 RDP / VNC / VDI 环境实跑，PAM / 备份恢复韧性 / NAC / MDM 检查未在真实 PAM 保管库、备份平台、NAC / RADIUS 或 MDM 租户实跑），按 `docs/STRUCTURE.md` §7 在目标环境走通后在各自「维护信息」记录验证日期。
- C 的最终定位：只做方法论参考，还是作为 Suncrow 内置 hunting skills 的可选「外部知识包」（独立 companion repo，不并入本仓）。

---

## 附：本方案引用的关键证据

- A 元数据与许可：GitHub API `/repos/Hi-FullHouse/CyberSecurity-Skills`、`/license`；本地 `python skill_query.py validate` 输出。
- A 问题：open PR #2（2026-11-10，DVWA 靶场实测 9 处修正）；本机 Windows Defender 威胁记录（`Backdoor:PHP/Perhetshell.A!dha`，2 个文件）。
- B 元数据与许可：GitHub API `/repos/mukul975/Anthropic-Cybersecurity-Skills`、`/commits`、`/releases`、`/contributors`。
- B 校验：`tools/validate-skill.py --all`（818/818 PASS）、`tools/validate-agentskills.py --strict`、`tools/lint-descriptions.py --all`、`tools/detect-collisions.py`。
- B 缺陷与风险：#103、#188、#191、#192、#193、#194、#195、#196、#200。
- C 元数据与许可：GitHub API `/repos/Pa55w0rd/secknowledge-skill`（`license=null`）、`/license`（404）、`/commits`、`/contents`；README 的「许可证」节与徽章（称 MIT）；上游 `tanweai/wooyun-legacy`（`NOASSERTION`）、`tanweai/xianzhi-research`（无 license）。
- C 结构实测：本地解析 `SKILL.md` frontmatter（description 775 字符、TRIGGER/DO NOT trigger）、48 个 reference 文件逐一核对（共 12,986 行、500,836 字节、最大 590 行、无断链、无 `pip install` / `curl|bash` 行）、Defender 无告警。
- Suncrow 内置 skills：Suncrow 主仓当前检出的 `skills/*/SKILL.md`（11 个）。
- Suncrow 内置快照核对（2026-12-22）：主仓 HEAD `0a2b310547d74032af0a6760f0947dc5bd5a426d`，`skills/` 最近变更 `a7a468146fbfd9e600a0378a695c5f544744fc3d`（2026-12-05）；复制 11 个目录 / 30 个文件，本仓与主仓逐文件 SHA-256 一致（30/30），Git blob 哈希一致（30/30）。
- Suncrow 加载与部署事实（对照主仓 `0a2b310`）：`server/pathconfine.go` `loadSkillsConfined`（一层目录 + 顶层 `.md` 候选）、`config/config.go` `SkillDir()`（`SUNCROW_SKILL_DIR` > `skill_dir` > `<binary dir>/skills`）、`docker-compose.yml` `./skills:/app/skills`、`Dockerfile` `COPY skills/ /app/skills/`、`scripts/deploy-kali.ps1` `git reset --hard origin/<branch>`。
