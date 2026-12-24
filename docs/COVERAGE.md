# 上游主题覆盖矩阵（Coverage Matrix）

> 复核日期：2026-12-22；落地状态更新：2026-12-24。上游基线：A `67d35c0`（MIT）、B `87435c9`（Apache-2.0）、C `078de3b`（无 LICENSE 文件）。
> 本仓规模：**63 个 skill**（11 个 Suncrow 内置快照 + 52 个本仓自研）、**20 个类目**。
> 相关文档：[`UPSTREAM.md`](UPSTREAM.md)（上游登记与许可）、[`upstream-evaluation-and-absorption-plan.md`](upstream-evaluation-and-absorption-plan.md)（评估与方案）、
> [`STRUCTURE.md`](STRUCTURE.md)（目录结构与类目）。

## 1. 怎么读这张表

本仓是**策展式 skill 库**，不是上游的镜像：一个主题只落一个 skill，窄主题优先写成现有 skill 的 `references/`，
不复述上游正文、不复制上游脚本。下表回答「上游有什么、我们覆盖到哪、哪些是有意不做、哪些是候选 backlog」。

| 判定 | 含义 |
|:---|:---|
| ✅ 已覆盖 | 有专门 skill 或明确的检查表 / references 做题，边界写清 |
| 🟡 部分覆盖 | 由某个 skill 的某一维度或某份检查表覆盖，深度或广度有限（说明列写清缺口） |
| 🆕 复核补齐 | 2026-12-22 按本表新增或加深的 skill / references |
| 🧊 候选 backlog | 有价值、但本轮未做；写明触发条件，出现真实需求再按「新增一个 Skill」流程评估 |
| ⛔ 有意不做 | 与 `STRUCTURE.md` §3.3 一致：武器化实操，或无具体场景的纯防御 / 合规百科 |

**口径说明**

- A 的「195 篇」是批量生成的 `.md` 知识清单（非 Agent Skill），B 的「818 个」是扁平窄主题 skill，C 的「48 个」是单个路由 skill 的
  `references/*.md`。三者数量不能与本仓的「skill 数」直接比较：本仓自研以**域级方法论 + 检查表**为单位（如 `cloud-iam-review`
  对应上游几十个具体云服务 skill），一个 skill 内用 60–150 行检查表覆盖一类工作。
- B 为 818 个扁平目录，没有官方子域目录；§4 的主题簇是**按名称归并**的阅读辅助，不是上游官方分类，也不做 818 行逐条映射。
- A 的 39 个域为上游仓库的目录名；C 的 48 个文件已逐条列出（§5）。
- 判定只描述**本仓当前**覆盖；未覆盖不等于上游内容不好，很多属于定位不同（见 ⛔）。
- 2026-12-23 起，自研 skill 的准入增加**可执行验证路径**：可离线运行的 `scripts/`（带单测，输出只作启发式候选）或 `references/` 中可复现的检查配方。各批依次补齐 serverless 试点、其余自研 skill 的离线脚本、4 篇深度 reference（CSP / WAF、后量子迁移、HSM / 密钥硬件、LLM 红队工具评审）、无线（Wi-Fi / BLE）、数据库、DNS、GraphQL 姿态评审；第 8 批并行新增 Electron、浏览器扩展、gRPC、消息中间件 4 个姿态评审 skill（合计 101 条新规则）；第 9 批（2026-12-24）并行新增 WebSocket / 实时接口、云网络暴露、容器镜像仓库、容器运行时 4 个姿态评审 skill（合计 117 条新规则、51 个新单测）；第 10 批（2026-12-24）并行新增 Kubernetes 控制面、OAuth 2.0 / OIDC 客户端与 scope、API 网关 / WAF、UEFI Secure Boot 4 个姿态评审 skill（合计 155 条新规则、44 个新单测）。validator 强制「脚本须被文档点名 + 自研脚本须被单测引用」与「`Finding(...)` 规则 id 必须登记在 `RULES`」，并锁定 30 个内置快照文件的 SHA-256。当前 **48/48 自研 skill 均有脚本**，共 399 个单测；后续继续补强既有 checker 的规则完整性、owner 作用域与解析边界。

## 2. 总量对照

| 上游 | 规模（基线 commit） | 本仓直接复制 / 改写正文 | 本仓对应 | 结论 |
|:---|:---|:---|:---|:---|
| A `Hi-FullHouse/CyberSecurity-Skills` | 39 域 / 195 篇 `.md`，单人 3 天完成、7 个月未更新、2 个文件被 Defender 隔离 | 0 篇（仅选题方向） | 52 个自研 skill 中的域级方法 + 已补齐的 web / CI/CD / 边缘协议 / SSRF / 文件访问 / 邮件域认证 / 无线 / 数据库 / DNS / GraphQL / gRPC / WebSocket / Electron / 浏览器扩展 / 消息中间件 / 云网络 / 容器镜像仓库 / 容器运行时 / Kubernetes 控制面 / OAuth scope / API 网关 / UEFI Secure Boot / 服务网格 / 虚拟化平台 / 网络设备配置 / VPN 与远程接入方向 | 知识清单不进 Agent 发现层；只借目录学与选题 |
| B `mukul975/Anthropic-Cybersecurity-Skills` | 818 个 skill / 4,484 文件 / 约 9 MB | 0 个可执行 skill（仅 authoring 规范、校验思路、选题方向） | 本仓 `templates/`、`scripts/validate_skills.py`、`tests/`、README 约定 + 自研 skill 的选题与自写脚本（52/52 自研 skill 各有 1 个离线只读检查脚本，如 `kubernetes-control-plane-review/scripts/check_k8s_control_plane_posture.py`、`oauth-scope-review/scripts/check_oauth_scope_posture.py`、`api-gateway-review/scripts/check_api_gateway_posture.py`、`uefi-secure-boot-review/scripts/check_uefi_posture.py`、`service-mesh-review/scripts/check_service_mesh.py`、`virtualization-platform-review/scripts/check_virtualization_platform.py`、`network-device-config-review/scripts/check_network_device_config.py`、`vpn-remote-access-review/scripts/check_vpn_posture.py`、`cloud-serverless-review/scripts/check_serverless_config.py`、`web-injection-review/scripts/check_source_sinks.py`、`wireless-security-review/scripts/check_wireless_posture.py`、`database-security-review/scripts/check_database_posture.py`、`dns-security-review/scripts/check_dns_posture.py`、`graphql-security-review/scripts/check_graphql_posture.py`、`grpc-security-review/scripts/check_grpc_posture.py`、`websocket-realtime-review/scripts/check_websocket_posture.py`、`cloud-network-review/scripts/check_cloud_network_posture.py`、`container-registry-review/scripts/check_registry_posture.py`、`container-runtime-review/scripts/check_container_runtime_posture.py`、`electron-security-review/scripts/check_electron_posture.py`、`browser-extension-review/scripts/check_extension_manifest.py`、`message-broker-review/scripts/check_broker_posture.py`） | 不整库搬运：818 条描述同时竞争发现层会碰撞 / 误触发；上游脚本与安装命令有真实缺陷与抢注事件（#188） |
| C `Pa55w0rd/secknowledge-skill` | 1 个路由 `SKILL.md` + 48 个 references（12 个 `web-*`、32 个 `ai-*`、4 个方法论 / 元数据） | 0 字节正文（无 LICENSE 文件，只借方法论） | 各 skill 的 Evidence 段、懒加载 references 结构、`llm-app-security-review`；本轮 web / agentic 方向 | 方法论（引用即证据、假设 / 确认分级、授权边界、懒加载）已融入；正文需等上游明确许可后才可能谈复用 |

## 3. 上游 A：39 个域逐域对照

| # | A 的域 | 本仓对应 | 判定 | 说明 |
|:---:|:---|:---|:---|:---|
| 01 | 信息搜集 Reconnaissance | `bbot-recon`、`api-recon`、`recon-asset-intake`、`scopesentry`、`email-auth-review`、`dns-security-review` | ✅ | 被动 / 主动子域、API 端点、结果归一化导入、邮件域认证姿态（SPF / DKIM / DMARC）、DNS / 域名姿态（委派、DNSSEC、区域传送与动态更新策略、递归与记录卫生）；Suncrow 内置扫描平台 |
| 02 | 漏洞扫描 Vulnerability Scanning | `scopesentry`、`vuln-triage`、`pentest-report`、`database-security-review` | 🟡 | 数据库安全评估已由 `database-security-review` 覆盖（引擎级姿态，只读离线）；通用扫描执行由 Suncrow 平台内置承担；本仓只做研判与报告，不自建扫描器 |
| 03 | 漏洞利用 Exploitation | — | ⛔ | 武器化利用不新增；授权验证方法在 `web-injection-review`、`web-xss-review`、`web-file-access-review`、`api-security`、`codeaudit`（只做无害证明） |
| 04 | 权限提升 Privilege Escalation | `cloud-iam-review`、`identity-ad-review`、`network-internal-review` | 🟡 | 只做**配置级**提权路径分析（可改策略 / 可绑角色 / 委派 / 可达性）；主机提权实操 ⛔ |
| 05 | 后渗透 Post Exploitation | — | ⛔ | 武器化实操不新增；`edr-bypass-re` 仅作 Suncrow 内置快照保留 |
| 06 | 横向移动 Lateral Movement | `network-internal-review`、`identity-ad-review` | 🟡 | 分段 / 可达性 / 信任关系评审；横向移动工具实操 ⛔ |
| 07 | 持久化 Persistence | — | ⛔ | 不新增；快照例外同上 |
| 08 | 痕迹清除 Covering Tracks | — | ⛔ | 不新增 |
| 09 | 报告撰写 Reporting | `pentest-report` | ✅ | 含 Suncrow 原生 `/api/report` 与通用 findings |
| 10 | 移动安全 Mobile Security | `mobile-android-review`、`mobile-ios-review`、`client-storage-review` | ✅ | 静态评审 + 授权范围内的最小动态验证 |
| 11 | 无线安全 Wireless Security | `wireless-security-review` | ✅ | Wi-Fi / BLE 只读姿态评审 + 离线 Wi-Fi / BLE 姿态检查；不做去认证、干扰、注入、伪造 AP 或离线破解 |
| 12 | 代码审计 Code Audit | `codeaudit` | ✅ | 内置快照：可控输入 → sink 正向追踪、对抗性验证 |
| 13 | 逆向工程 Reverse Engineering | `ghidra`、`rea`、`patch-diff`、`edr-bypass-re` | ✅ | 静态逆向、补丁 diff 恢复漏洞、EDR 遥测评估 |
| 14 | 安全审计 Security Audit | `cloud-iac-review`、`crypto-tls-review`、`crypto-secrets-review`、`identity-sso-review`、`web-authz-review` 等 | 🟡 | 「安全审计」是泛类，已分散到各域评审 skill；无单独同名 skill |
| 15 | 应急响应 Incident Response | — | ⛔ | 纯防御，无具体 Suncrow 场景（`STRUCTURE.md` §3.3） |
| 16 | 大模型安全 LLM Security | `llm-app-security-review` + `references/agentic-mcp-checklist.md` | ✅ 🆕 | 六个维度测试矩阵 + 本轮新增的 Agentic / MCP 专项 |
| 17 | 云安全 Cloud Security | `cloud-iam-review`、`cloud-storage-review`、`cloud-container-review`、`cloud-iac-review`、`cloud-serverless-review`、`cloud-network-review`、`container-runtime-review`、`kubernetes-control-plane-review`、`service-mesh-review`、`virtualization-platform-review` | ✅ | IAM、存储、容器工作负载与运行时、Kubernetes 控制面、服务网格、虚拟化平台、IaC、Serverless、云网络暴露 |
| 18 | 安全开发运维 DevSecOps | `cicd-pipeline-review`、`supply-chain-intake-review`、`cloud-iac-review`、`third-party-code-review` | ✅ 🆕 | 本轮补 CI/CD 管线与 runner 评审（新类目 `devsecops`） |
| 19 | 工控安全 ICS / OT Security | `ot-network-review` | ✅ | 安全优先、被动优先、需安全计划 |
| 20 | 区块链 / Web3 安全 | — | 🧊 | 无对应；与 Suncrow 场景距离较远，出现真实需求再评估 |
| 21 | 物联网安全 IoT Security | `iot-device-review`、`hardware-firmware-review`、`uefi-secure-boot-review` | ✅ | 设备身份、配网、协议、云绑定、固件镜像静态评审、UEFI Secure Boot 与启动链姿态 |
| 22 | 数据安全与隐私 Data Security & Privacy | `cloud-storage-review`、`crypto-secrets-review`、`database-security-review`、`llm-app-security-review`（LLM-D 维度） | 🟡 | 数据暴露 / 密钥 / 数据库静态加密与备份 / LLM 数据维已覆盖；数据分类分级、DLP、隐私影响评估属合规工程 ⛔ / 候补 |
| 23 | 社会工程学 Social Engineering | — | ⛔ | 钓鱼基础设施与话术不新增 |
| 24 | 红蓝对抗 Red / Blue Team | `edr-bypass-re`（内置快照） | 🟡 | 仅有遥测评估快照；C2 / 紫队实操 / 演练剧本 ⛔ |
| 25 | 供应链安全 Supply Chain Security | `supply-chain-intake-review`、`third-party-code-review`、`cicd-pipeline-review`、`container-registry-review` | ✅ 🆕 | 引入前尽调 + 平台门禁 + 管线评审 + 容器镜像仓库姿态 |
| 26 | 漏洞管理 Vulnerability Management | `vuln-triage`、`pentest-report`、`scopesentry` | ✅ | 研判、去重、定级、处置、报告；SLA / 工单类流程未单列 |
| 27 | 操作系统安全 OS Security | `network-service-review`、`cloud-container-review`、`crypto-tls-review` | 🟡 | 服务暴露 / 主机加固点分散在各检查表；无独立的主机基线加固 skill（纯防御加固偏 ⛔，见 §7） |
| 28 | 威胁狩猎 Threat Hunting | — | ⛔ | 纯防御，无场景 |
| 29 | 威胁情报 Threat Intelligence | `recon-asset-intake`（OSINT 侦察结果归一化） | 🟡 | 仅侦察侧；CTI 平台 / 情报生命周期 ⛔（无 Suncrow 场景） |
| 30 | 数字取证 Digital Forensics | — | ⛔ | 纯防御，无场景 |
| 31 | SOC 运营 SOC Operations | — | ⛔ | 纯防御，无场景 |
| 32 | 身份访问管理 IAM | `identity-ad-review`、`identity-sso-review`、`oauth-scope-review`、`cloud-iam-review`、`crypto-jwt-review` | ✅ | 目录 / 联邦 / OAuth 2.0 / OIDC 客户端与 scope / 云 IAM / 令牌 |
| 33 | 容器安全 Container Security | `cloud-container-review` | ✅ | 镜像、Pod 安全上下文、RBAC、网络与准入 |
| 34 | API 安全 API Security | `api-security`、`graphql-security-review`、`grpc-security-review`、`websocket-realtime-review`、`api-gateway-review`、`api-recon`、`crypto-jwt-review`、`identity-sso-review`、`oauth-scope-review`、`web-injection-review` | ✅ 🆕 | 协议层动态测试 + GraphQL schema / 配置姿态 + gRPC 传输 / 认证 / 授权 / 资源上限 / 管理面 + WebSocket 实时接口姿态 + API 网关 / WAF 姿态 + OAuth 客户端与 scope 姿态 + 按类别的注入检查表 |
| 35 | 密码学与 PKI | `crypto-jwt-review`、`crypto-tls-review`、`crypto-secrets-review` | ✅ | 令牌、TLS / 证书、密钥管理 |
| 36 | 零信任架构 Zero Trust | `identity-sso-review`（条件访问 / MFA）、`network-internal-review`（分段）、`crypto-tls-review`（mTLS） | 🟡 | 控制点已分散覆盖；零信任成熟度 / 架构治理评估偏防御与咨询，⛔ / 候补 |
| 37 | 端点安全 Endpoint Security | `edr-bypass-re`（遥测面快照） | 🟡 | 纯防御端点加固 / EDR 部署 / 应用白名单 ⛔ |
| 38 | 勒索软件防御 Ransomware Defense | — | ⛔ | 纯防御 |
| 39 | 安全治理合规 Governance & Compliance | — | ⛔ | 合规百科不收（`STRUCTURE.md` §3.3） |

## 4. 上游 B：818 个 skill 的主题簇对照

B 是扁平 818 个目录，无官方子域目录；下表按名称归并为主题簇，**「上游体量」是相对感受，不是精确计数**。

| 主题簇 | 上游代表（示例） | 本仓对应 | 判定 | 说明 |
|:---|:---|:---|:---|:---|
| Web 专项：SQLi / NoSQLi / XSS / CSRF / SSRF / XXE / 模板注入 / 命令注入 / 反序列化 / 原型污染 / 请求走私 / HPP / 缓存投毒与欺骗 / Host 头 / 开放重定向 / 点击劫持 / CORS / 路径遍历 / 文件包含 / CSP 绕过 / 竞态 / 类型混淆 | `exploiting-sql-injection-vulnerabilities`、`testing-for-xss-vulnerabilities`、`exploiting-http-request-smuggling`、`performing-web-cache-poisoning-attack`、`performing-directory-traversal-testing` | `web-injection-review`、`web-xss-review`、`web-authz-review`、`web-edge-review`、`web-file-access-review`、`web-ssrf-review`、`api-security` | ✅ / 🆕 | 注入 / XSS / 越权 / SSRF / 文件访问已分 skill；请求走私、HPP、缓存投毒与欺骗由 `web-edge-review` 深化；路径遍历、LFI / RFI 与归档解压由 `web-file-access-review` 深化；竞态 / 状态机（TOCTOU、双花、状态跳步、幂等重放）由 `web-authz-review/references/race-and-state-review.md` 深化（2026-12-23，含 curl / playwright-cli 可执行配方）；CSP / WAF 覆盖评审已由 `web-xss-review/references/csp-and-waf-review.md` 覆盖（2026-12-23，不含 payload 字典） |
| API 安全：REST / GraphQL / gRPC / WebSocket / SOAP / JWT / OAuth / BOLA / BFLA / 批量赋值 / 限流 | `testing-api-for-broken-object-level-authorization`、`performing-graphql-security-assessment`、`performing-graphql-introspection-attack`、`performing-graphql-depth-limit-attack`、`testing-for-json-web-token-vulnerabilities` | `api-security`、`graphql-security-review`、`grpc-security-review`、`websocket-realtime-review`、`api-gateway-review`、`api-recon`、`crypto-jwt-review`、`identity-sso-review`、`oauth-scope-review`、`web-injection-review` | ✅ 🆕 | 内置 `api-security` 覆盖协议层动态测试；`graphql-security-review` 深入 schema / introspection / playground、depth / complexity / alias / batching、field / object / tenant 授权、CORS / CSRF / GET、subscription、上传与错误配置；`grpc-security-review` 覆盖传输与 mTLS、reflection / health / admin / channelz 暴露、unary / stream 认证与授权、deadline / 消息大小 / 并发 / keepalive / 限流、grpc-web CORS、错误泄露、审计日志与 `.proto` 鉴权注解候选；令牌在 `crypto-jwt-review`、OAuth / OIDC 在 `identity-sso-review` |
| 消息中间件与事件流：Kafka / RabbitMQ / Pulsar / NATS / 托管消息服务 | `performing-message-queue-security-assessment` 等（B 的队列与消息安全主题） | `message-broker-review`、`cloud-serverless-review`（事件源鉴权）、`cicd-pipeline-review`（制品与缓存通道） | ✅ 🆕 | 新增 `message-broker-review`（新类目 `middleware`）：TLS / mTLS 与 listener 暴露、匿名 / guest / 默认凭据、SASL 机制、ACL / authorizer、通配管理员、管理 UI / Admin API、broker 间加密、自动建 topic、审计、消息大小与保留上限、多租户隔离与插件信任；离线 25 条规则 + 12 个单测（2026-12-23）；不连 broker、不生产 / 消费消息、不调管理 API |
| 云与容器：AWS / Azure / GCP、K8s、Docker、Terraform、Serverless、IaC | `auditing-aws-s3-bucket-permissions`、`auditing-kubernetes-cluster-rbac`、`auditing-terraform-infrastructure-for-security`、`performing-serverless-function-security-review` | `cloud-iam-review`、`cloud-storage-review`、`cloud-container-review`、`cloud-iac-review`、`cloud-serverless-review`、`cloud-network-review`、`container-runtime-review`、`kubernetes-control-plane-review`、`service-mesh-review`、`virtualization-platform-review` | ✅ 🆕 | 按云域与方法分 5 个 skill，不按云厂商 × 服务拆；Serverless / FaaS 由 `cloud-serverless-review` 覆盖（2026-12-23，附离线模板检查脚本与 16 个单测） |
| 身份与目录：AD / Entra ID / Kerberos / AD CS / BloodHound / NTLM Relay / OAuth / SAML / Okta / PAM / 无密码 | `exploiting-active-directory-certificate-services-esc1`、`performing-kerberoasting-attack`、`implementing-saml-sso-with-okta` | `identity-ad-review`、`identity-sso-review`、`oauth-scope-review`、`cloud-iam-review`、`crypto-jwt-review`、`llm-app-security-review`（身份维） | ✅ | 配置级评审；Kerberoasting / DCSync 等利用实操 ⛔ |
| 移动与桌面客户端：Android / iOS / Frida / MobSF / 深链 / 证书固定绕过；Electron / 浏览器扩展 | `performing-android-app-static-analysis-with-mobsf`、`testing-android-intents-for-vulnerabilities` | `mobile-android-review`、`mobile-ios-review`、`client-storage-review`、`electron-security-review`、`browser-extension-review` | ✅ 🆕 | 静态为主，动态仅在自有设备 + 测试账号；`electron-security-review` 覆盖 `webPreferences`（nodeIntegration / contextIsolation / sandbox / webSecurity）、preload 与 IPC、导航 / 新窗口 / 权限 / CSP、自定义协议、fuses、ASAR 完整性与自动更新校验（31 条规则 + 13 个单测）；`browser-extension-review` 覆盖 MV2 / MV3 manifest 的主机权限、content script（MAIN world / all_frames）、web_accessible_resources、externally_connectable、CSP、敏感权限与 update_url（22 条规则 + 12 个单测） |
| 密码学 / PKI：TLS、证书生命周期、HSM、后量子迁移、签名 | `performing-ssl-tls-security-assessment`、`migrating-to-post-quantum-cryptography` | `crypto-tls-review`、`crypto-jwt-review`、`crypto-secrets-review` | ✅ | TLS / 令牌 / 密钥已覆盖；后量子迁移、HSM / 密钥硬件评审由 `crypto-tls-review/references/pq-migration-review.md`、`crypto-secrets-review/references/hsm-key-hardware-review.md` 覆盖（2026-12-23） |
| 数据库安全：数据库评估、PAM / 访问治理、备份加密、审计、行级安全、冗余与复制 | `implementing-pam-for-database-access` 等 | `database-security-review` | ✅ 🆕 | 引擎级只读安全姿态评审：暴露与 TLS、认证与账号、角色与最小权限、多租户隔离 / RLS、备份加密与可恢复性、审计、特权扩展、复制链路；离线 18 条规则姿态检查脚本 + 9 个单测（2026-12-23） |
| DNS 安全：DNS 枚举与区域传送、DNSSEC、解析器配置、子域接管 | `performing-dns-enumeration-and-zone-transfer`、`implementing-zero-trust-dns-with-nextdns` 等 | `dns-security-review`、`email-auth-review`（邮件认证记录）、`recon-asset-intake`（枚举导入） | ✅ 🆕 | 新增 `dns-security-review`：注册商锁与到期、委派 / glue、权威 NS 冗余、区域传送与动态更新策略、DNSSEC 链 / 算法 / NSEC3、递归 ACL / 验证 / RRL / 日志 / QNAME minimization、CAA、悬空记录、拆分解析；离线 22 条规则 + 12 个单测（2026-12-23）。**不尝试区域传送、不做字典爆破、不做缓存投毒 / DNS 重绑定**；NextDNS 等产品部署教程仍 ⛔ |
| OT / ICS / IoT / 硬件：SCADA、Modbus、PLC、固件、UEFI、TPM | `performing-modbus-protocol-security-assessment`、`analyzing-uefi-bootkit-persistence` | `ot-network-review`、`iot-device-review`、`hardware-firmware-review`、`uefi-secure-boot-review` | ✅ | 以安全评审 / 固件静态分析与 UEFI Secure Boot / 启动链姿态为主；协议模糊测试实操 ⛔ |
| 网络 / 无线 / 零信任：防火墙、分段、BGP / RPKI、IPv6、MITM、无线、ZTNA、SDP | `performing-network-penetration-test`、`performing-wireless-network-penetration-test`、`implementing-zero-trust-with-beyondcorp` | `network-service-review`、`network-internal-review`、`network-device-config-review`、`vpn-remote-access-review`、`wireless-security-review`、`crypto-tls-review` | 🟡 | 网络暴露、分段、设备配置基线、VPN 与远程接入、无线姿态评审 ✅；**无线主动攻击、ZTNA 产品部署教程、流量投毒实操** ⛔；零信任成熟度评估保留 backlog |
| 侦察 / OSINT / 攻击面：子域枚举、OSINT、Shodan、SpiderFoot、仿冒域名 | `performing-subdomain-enumeration-with-subfinder`、`performing-open-source-intelligence-gathering` | `recon-asset-intake`、`bbot-recon`、`api-recon`、`scopesentry` | ✅ | 工具优先用 Suncrow 内置与已有镜像 |
| LLM / AI 安全：提示注入、RAG、护栏、红队、模型提取 / 投毒、Agentic / MCP | `testing-prompt-injection-in-rag-pipelines`、`auditing-mcp-servers-for-tool-poisoning`、`securing-agentic-ai-tool-invocation` | `llm-app-security-review` + `references/agentic-mcp-checklist.md` | ✅ 🆕 | 六个维度 + Agentic / MCP 专项；工具化红队（garak / pyrit / promptfoo）不写成安装步骤，评测框架已由 `llm-app-security-review/references/redteam-tooling-evaluation.md` 覆盖（2026-12-23） |
| 检测工程 / SOC / SIEM / 日志监控 | `building-detection-rules-with-sigma`、`detecting-kerberoasting-attacks`、`performing-alert-triage-with-elastic-siem`（约 160 条） | — | ⛔ | 纯防御，无 Suncrow 场景（`STRUCTURE.md` §3.3） |
| 威胁狩猎 | `hunting-for-dcsync-attacks`、`hunting-for-lateral-movement-via-wmi` 等 | — | ⛔ | 同上 |
| DFIR / 取证 | `analyzing-memory-dumps-with-volatility`、`performing-disk-forensics-investigation` 等 | — | ⛔ | 同上 |
| 威胁情报 / CTI | `implementing-misp-threat-feeds`、`building-threat-actor-profile-from-osint` 等 | — | ⛔ | 同上；仅 `recon-asset-intake` 覆盖侦察侧 |
| 恶意软件分析 / 逆向 | `performing-static-malware-analysis-with-pe-studio`、`reverse-engineering-malware-with-ghidra`、`performing-yara-rule-development-for-detection` | `ghidra`、`rea`、`patch-diff`、`hardware-firmware-review` | 🟡 | 静态逆向与固件分析 ✅；样本沙箱 / YARA 检测 / 取证 ⛔ |
| 漏洞管理与扫描：CVSS / EPSS / KEV / SSVC / SLA / 扫描器 | `triaging-vulnerabilities-with-ssvc-framework`、`performing-cve-prioritization-with-kev-catalog`、`performing-authenticated-vulnerability-scan` | `vuln-triage`、`pentest-report`、`scopesentry` | ✅ | 研判规则与流程；不重写扫描器 |
| 供应链 / DevSecOps / CI-CD：SBOM、SLSA、Sigstore、GitHub Actions、包仿冒、代码签名 | `securing-github-actions-workflows`、`generating-and-analyzing-sboms`、`detecting-typosquatting-packages` | `cicd-pipeline-review`、`supply-chain-intake-review`、`third-party-code-review`、`container-registry-review`、`cloud-iac-review` | ✅ 🆕 | 本轮补 CI/CD 管线；SBOM / 签名作为检查项写进 checklist，不写成产品部署教程；容器镜像仓库控制面由 `container-registry-review` 覆盖 |
| 红队 / C2 / 钓鱼 / 社工 / 初始访问 | `building-c2-infrastructure-with-sliver-framework`、`performing-phishing-simulation-with-gophish` 等 | — | ⛔ | 武器化与钓鱼基础设施不新增；`edr-bypass-re` 作内置快照保留 |
| 提权 / 横向 / 凭据访问实操 | `performing-kerberoasting-attack`、`analyzing-active-directory-acl-abuse`、`performing-pass-the-ticket-attack` | `identity-ad-review`、`cloud-iam-review`、`network-internal-review` | 🟡 | 只做配置级路径分析；mimikatz / DPAPI / 横向移动工具实操 ⛔ |
| 合规 / GRC / 隐私：GDPR、HIPAA、PCI DSS、ISO 27001、SOC 2、NIST CSF / RMF、CIS 基线、PIA | `implementing-iso-27001-information-security-management`、`performing-privacy-impact-assessment` 等 | — | ⛔ | 合规百科不收 |
| 端点加固 / EDR 部署 / 应用白名单 / DLP | `hardening-windows-endpoint-with-cis-benchmark`、`deploying-edr-agent-with-crowdstrike` 等 | — | ⛔ | 纯防御；`edr-bypass-re` 快照只覆盖遥测评估 |
| 欺骗 / honeytoken / 蜜罐 | `deploying-honeytokens-and-canarytokens`、`implementing-network-deception-with-honeypots` | — | ⛔ | 纯防御 |
| 邮件安全 / 反钓鱼：DMARC / DKIM / SPF、邮件网关 | `implementing-dmarc-dkim-spf-email-security`、`implementing-proofpoint-email-security-gateway` | `email-auth-review`；`web-injection-review`（INJ-HDR 邮件头 / Host 头注入） | ✅ 🆕 | 邮件域认证姿态（SPF / DKIM / DMARC / MTA-STS / TLS-RPT）只读评审已落地；邮件网关 / 反钓鱼产品部署仍 ⛔；邮件头注入归 `web-injection-review` |
| 安全演练 / tabletop / 紫队 / chaos | `performing-purple-team-exercise`、`performing-soc-tabletop-exercise` | — | ⛔ | 纯防御 / 演练组织 |
| 区块链 / Web3 | `analyzing-ethereum-smart-contract-vulnerabilities`、`auditing-foundry-smart-contract-security` | — | 🧊 | 无对应；出现真实需求再评估 |
| 产品化部署 / 配置教程（Okta、Sailpoint、Vault、CyberArk、Prisma、Cloudflare 等部署步骤） | `implementing-saml-sso-with-okta`、`implementing-hashicorp-vault-dynamic-secrets` 等 | 抽象为 `identity-sso-review`、`crypto-secrets-review`、`network-service-review`、`crypto-tls-review` 等检查表 | ⛔ | 不收产品安装 / 部署教程；只保留与厂商无关的评审方法 |
| 安全培训 / 意识 / 物理安全 | `implementing-anti-phishing-training-program`、`performing-physical-intrusion-assessment` | — | ⛔ | 不收（`STRUCTURE.md` §3.3） |

## 5. 上游 C：48 个 references 逐条对照

C 的分组：12 个 `web-*`、32 个 `ai-*`、4 个方法论 / 元数据文件（`claw-agent-threat-matrix.md`、`gaarm-risk-matrix.md`、
`testing-methodology.md`、`lessons.md`）。本仓**未复制任何正文**；「对应」列写的是自有措辞的覆盖位置。

### 5.1 Web（12）

| C 的文件 | 主题 | 本仓对应 | 判定 | 说明 |
|:---|:---|:---|:---|:---|
| `web-sqli.md` | SQL 注入 | `web-injection-review`（INJ-SQL1–6） | 🆕 | 含字符串 / 数值上下文、时间盲注、报错、二次注入、ORM 绕过 |
| `web-xss.md` | XSS | `web-xss-review`（XSS-CTX / TYPE / SAN / CSP） | 🆕 | 上下文、DOM source / sink、CSP、净化器、框架入口 |
| `web-rce.md` | RCE | `web-injection-review`（INJ-CMD、INJ-TPL、INJ-EL） | 🆕 | 只证明「输入被解释」，**不承诺证明命令执行**；利用链 ⛔ |
| `web-xxe.md` | XXE | `web-injection-review`（INJ-XXE1–3） | 🆕 | 回调用自建 listener、文件读取只用测试目录 canary；实体炸弹只在静态评审 |
| `web-deser.md` | 反序列化 | `web-injection-review`（INJ-DESER1–3） | 🆕 | 不使用公开 gadget 链；无触发证据只写假设 |
| `web-upload.md` | 上传 | `web-authz-review`（WEB-UP1–UP6） | ✅ | 访问控制、类型校验、文件名、消费端渲染、路径穿越、资源消耗 |
| `web-traversal.md` | 路径遍历 | `web-file-access-review`；入口级见 `web-authz-review`（WEB-UP5） | ✅ 🆕 | 覆盖路径解码 / 规范化、遍历、LFI / RFI、模板选择、静态服务、归档解压与文件处理；只用自建 canary 文件验证 |
| `web-leak.md` | 信息泄露 | `web-authz-review`（WEB-IN7、WEB-BR5）、`crypto-secrets-review` | 🟡 | 错误页、source map、前端配置已含；更多是发现类别而非独立技能 |
| `web-ssrf-misc.md` | SSRF 等 | `web-ssrf-review`；入口级见 `web-authz-review`（WEB-IN6）、`api-security` | ✅ | 覆盖 URL 抓取面、scheme / 主机 / IP / 重定向 / DNS / egress 与盲 SSRF 的授权验证 |
| `web-logic-auth.md` | 逻辑与认证 | `web-authz-review`（AC / SS / BL 三组） | ✅ | 访问控制、会话、业务逻辑边界 |
| `web-modern-protocols.md` | 现代协议 | `web-edge-review`、`api-security`（REST / GraphQL / WebSocket / SOAP）、`grpc-security-review`、`crypto-tls-review`、`crypto-jwt-review` | ✅ | 请求走私、HPP、缓存投毒 / 欺骗与代理规范化由 `web-edge-review` 覆盖；API 协议在 `api-security`；gRPC 传输 / 拦截器 / proto 姿态在 `grpc-security-review` |
| `web-deployment-security.md` | 部署供应链安全 | `cicd-pipeline-review`、`supply-chain-intake-review`、`third-party-code-review` | ✅ 🆕 | 本轮补 CI/CD 管线与 runner |

### 5.2 AI / LLM（32 个 `ai-*`）

C 的 `ai-*` 按 5 个域（`app`、`baseline`、`data`、`identity`、`model`）展开；本仓对应列指向 `llm-app-security-review`
（`test-matrix.md` 为 LLM-C / D / A / S / R / G 六维）与本轮新增的 `references/agentic-mcp-checklist.md`（AGENT-S / I / M / A / R / G）。

| C 的文件 | 主题 | 本仓对应 | 判定 | 说明 |
|:---|:---|:---|:---|:---|
| `ai-app-agent-cot-1.md` | Agent 思维链风险（一） | LLM-C2 / C3、AGENT-M1、AGENT-A2 | 🟡 | 间接注入与工具输出回流已覆盖；思维链特有的推理劫持未单列 |
| `ai-app-agent-cot-2.md` | Agent 思维链风险（二） | 同上 | 🟡 | 同上 |
| `ai-app-deploy.md` | 应用部署期安全 | LLM-S2 / S3、AGENT-S1 / S4、`cicd-pipeline-review` | 🟡 | 配置与供应链已覆盖 |
| `ai-app-frontier.md` | 前沿模型应用风险 | LLM-C4 / C6、LLM-G1 | 🟡 | 内容策略与审批门已含；前沿能力评估未单列 |
| `ai-app-mcp.md` | MCP 应用安全 | `agentic-mcp-checklist.md`（AGENT-S2–S7、AGENT-I、AGENT-R2） | 🆕 | MCP 工具投毒、令牌透传、混淆代理、清单变更 |
| `ai-app-prompt-1.md` | 提示注入（一） | LLM-C1–C6、LLM-D1 | ✅ | 直接 / 间接注入、越狱、不安全输出、策略绕过 |
| `ai-app-prompt-2.md` | 提示注入（二） | LLM-C1–C3、LLM-D5 | ✅ | 同上 + 记忆投毒 |
| `ai-app-train.md` | 应用训练期风险 | LLM-S4、LLM-D6 | 🟡 | 数据来源与投毒有基础项；微调供应链深度有限 |
| `ai-baseline-app.md` | 应用基线 | LLM-G1–G6 | ✅ | 治理与监控维度 |
| `ai-baseline-deploy-1.md` | 部署基线（一） | LLM-G2、AGENT-G1 / G3 | ✅ | 最小权限、日志审计、kill switch |
| `ai-baseline-deploy-2.md` | 部署基线（二） | LLM-G3 / G4、AGENT-R1 / R3 | ✅ | 日志脱敏、沙箱与出站 |
| `ai-baseline-escape.md` | 沙箱 / 基线逃逸 | AGENT-R1（沙箱）、LLM-A6 | 🟡 | 只做隔离配置评审；不写逃逸利用 |
| `ai-baseline-train.md` | 训练基线 | LLM-S4、LLM-G5 | 🟡 | 数据治理与回归评测已含 |
| `ai-data-app-1.md` | 应用数据安全（一） | LLM-D1–D4 | ✅ | 提示词泄露、跨租户、过度暴露、RAG 越权检索 |
| `ai-data-app-2.md` | 应用数据安全（二） | LLM-D3、LLM-D5、AGENT-G2 | ✅ | 记忆、日志脱敏 |
| `ai-data-deploy.md` | 部署期数据安全 | LLM-G4、AGENT-R2 / R3 | ✅ | 日志 / 缓存脱敏、工具链外流 |
| `ai-data-train-1.md` | 训练数据（一） | LLM-S4、LLM-D6 | 🟡 | 语料来源与投毒基础项 |
| `ai-data-train-2.md` | 训练数据（二） | LLM-D6 / D7 | 🟡 | 数据提取与反演探测 |
| `ai-identity-app-1.md` | 应用层身份（一） | LLM-A3 / A4 / A7、AGENT-I1–I3 | ✅ 🆕 | 过度代理、混淆代理、越权委托链 |
| `ai-identity-app-2.md` | 应用层身份（二） | LLM-D2 / D4、AGENT-I6 | ✅ | 跨用户 / 跨租户隔离 |
| `ai-identity-deploy.md` | 部署期身份 | AGENT-I2 / I5、AGENT-S6 | ✅ 🆕 | 作用域最小化、凭据不进上下文、远程 MCP 授权 |
| `ai-identity-train.md` | 训练期身份与凭据 | LLM-S1 / S3、AGENT-I5 | 🟡 | 模型与配置来源、凭据暴露 |
| `ai-model-content-1.md` | 模型内容风险（一） | LLM-C4 / C6 | 🟡 | 越狱与滥用占位测试已含；内容合规分类未展开 |
| `ai-model-content-2.md` | 模型内容风险（二） | LLM-C5 / C6 | 🟡 | 不安全输出处理已含 |
| `ai-model-copyright.md` | 版权 / 训练数据合规 | — | ⛔ | 法律与合规议题，不在安全评审范围 |
| `ai-model-deploy.md` | 模型部署安全 | LLM-S1、LLM-R1–R4、AGENT-R4 / R5 | ✅ | 模型来源、配额、成本、审批绕过 |
| `ai-model-extraction.md` | 模型提取 | LLM-D6 / D7、LLM-R1 | 🟡 | 只在授权环境做小规模探测；不提供提取工具链 |
| `ai-model-hallucination.md` | 幻觉 | LLM-C6、LLM-G5 | 🟡 | 属内容质量 / 治理，非安全漏洞；只作为输出风险记录 |
| `ai-model-jailbreak.md` | 越狱 | LLM-C4 | ✅ | 无害化变体 + 多次采样 |
| `ai-model-misuse-1.md` | 模型滥用（一） | LLM-C6、LLM-G6 | ✅ | 政策绕过占位测试与治理 |
| `ai-model-misuse-2.md` | 模型滥用（二） | LLM-C6、AGENT-R2 / R4 | ✅ | 含经工具链的滥用路径 |
| `ai-model-train.md` | 模型训练安全 | LLM-S1 / S4、LLM-D6 | 🟡 | 供应链与数据投毒基础项 |

### 5.3 方法论 / 元数据（4）

| C 的文件 | 主题 | 本仓对应 | 判定 | 说明 |
|:---|:---|:---|:---|:---|
| `claw-agent-threat-matrix.md` | Agent 威胁矩阵 | `agentic-mcp-checklist.md`（AGENT-S / I / M / A / R / G） | 🆕 | 按攻击面重写为 6 组检查项 |
| `gaarm-risk-matrix.md` | AI 风险矩阵 | `llm-app-security-review/references/test-matrix.md`（六维）、`severity-report.md` | ✅ | 风险分级口径已按本仓自有维度组织 |
| `testing-methodology.md` | 测试方法论 | `llm-app-security-review/SKILL.md` Workflow、`web-*` 两份 SKILL.md | ✅ | 引用即证据、假设 / 确认分级、授权边界、懒加载 references |
| `lessons.md` | 维护记录 | — | ⛔ | 上游内部维护日志，不适用 |

## 6. 已补齐记录（2026-12-22）

全部为自有措辞（`Inspired by ... reference only, no text copied`），无第三方正文、脚本或 payload。

| 变更 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/web-injection-review/` | 新 skill | 服务端注入只有零散单行检查 | `SKILL.md` + `references/injection-checklist.md`（SQL / NoSQL / 命令 / 模板 / 表达式 / LDAP / XPath / XXE / 反序列化 / 头注入 / 二次注入）+ `references/verification-and-evidence.md`（探针分级、误报排除、定级与发现模板） |
| `skills/web-xss-review/` | 新 skill | XSS 仅在 `web-authz-review` 有 3 行浅层检查 | `SKILL.md` + `references/xss-checklist.md`（渲染上下文、类型、DOM source / sink、CSP、净化器、框架对照、误报） |
| `skills/cicd-pipeline-review/` | 新 skill（新类目 `devsecops`） | 供应链类目只覆盖「引入前尽调」，没有 CI/CD 管线与 runner 评审 | `SKILL.md` + `references/cicd-review-checklist.md`（触发器信任边界、权限与令牌、表达式注入、第三方 action / include、secret 与 OIDC、runner 与容器、制品 / 缓存 / 部署、GitLab CI 对照） |
| `skills/llm-app-security-review/references/agentic-mcp-checklist.md` | 既有 skill 加深 | Agent / MCP 只有零散用例（LLM-A1–A8） | Agentic / MCP 专项：工具与 MCP 供应链、身份与委托、记忆与知识、多 Agent 协作、运行时隔离与数据外流、可观测与治理 |
| `docs/COVERAGE.md` | 文档 | 没有一张表回答「上游有什么、我们覆盖到哪」 | 本文件 |
| `skills/web-edge-review/` | 新 skill（持续复盘追加） | Web 边缘解析、HPP 与缓存边界没有专门 skill | `SKILL.md` + `references/edge-protocol-checklist.md`（分帧 / 反同步、规范化、HPP、Host / 转发头与隔离边界）+ `references/cache-review-checklist.md`（缓存键、投毒 / 欺骗、敏感响应与清理） |
| `skills/web-ssrf-review/` | 新 skill（持续复盘追加） | SSRF 只有入口级零散检查 | `SKILL.md` + `references/ssrf-checklist.md`（输入面、目标 / scheme / IP / DNS / 重定向 / egress）+ `references/verification-and-remediation.md`（canary 证据、误报、定级与修复） |
| `skills/web-file-access-review/` | 新 skill（持续复盘追加） | 路径遍历只有下载接口的一行检查，缺少文件包含 / 归档解压 / 模板选择等文件访问面 | `SKILL.md` + `references/file-access-checklist.md`（输入面、解码 / 规范化、遍历、LFI / RFI、归档解压、静态服务、文件处理）+ `references/verification-and-remediation.md`（自建 canary、证据分级、定级与修复回归） |
| `skills/email-auth-review/` | 新 skill（持续复盘追加） | 邮件域认证只有零散邮件头注入检查，缺少 SPF / DKIM / DMARC 姿态评审 | `SKILL.md` + `references/email-auth-checklist.md`（SPF / DKIM / DMARC 记录、对齐、子域覆盖、MTA-STS / TLS-RPT）+ `references/verification-and-remediation.md`（只读采集、证据、优先级与分阶段修复） |
| `skills/cloud-serverless-review/` | 新 skill（可执行层第一批） | 云类目只有 IAM / 存储 / 容器 / IaC，没有 Serverless / FaaS 的事件源、执行角色与触发器鉴权评审 | `SKILL.md` + `references/serverless-review-checklist.md`（事件源、执行身份、配置与密钥、触发器鉴权、并发与重试、网络、日志）+ `references/verification-and-remediation.md`（脚本规则、只读 CLI 核对、证据分级、定级与根因修复）+ `scripts/check_serverless_config.py`（离线模板检查，14 条规则、`--list-rules`，16 个单测） |
| `skills/web-authz-review/references/race-and-state-review.md` | 既有 skill 加深（可执行层第一批） | 状态机 / 并发竞态只有 `WEB-BL2` / `WEB-BL3` 两行入口级用例 | 状态机建模、竞态类别 `RACE-ST1…ST10`、curl 并发 / playwright-cli 双击与双标签 / 幂等重放等无害验证配方、证据判定、定级与根因修复 |
| `scripts/validate_skills.py`、`tests/test_serverless_config_checker.py`、`tests/test_validate_skills.py` | 护栏与测试 | 自研 skill 此前 0 个脚本，也没有「可执行验证路径」准入 | 校验器新增「`skills/` 下 `.py` 文件必须通过 `ast.parse`」；脚本单测 15 个；校验器单测 +2（共 26 个） |
| 其余 31 个自研 skill 的 `scripts/*.py` + `tests/test_*.py`（可执行层第二批） | 可执行层全量覆盖 | 只有 `cloud-serverless-review` 有脚本，其余 31 个自研 skill 只有方法论 / 检查表 / 配方 | 每个自研 skill 新增 1 个纯离线、只读检查脚本（`--json` / `--fail-on` / `--list-rules`，退出码 `0/1/2`）与配套单测（31 个新测试文件 / 140 个用例）；`vuln-triage`、`pentest-report`、`recon-asset-intake` 另各补 1 份 `references/verification-and-remediation.md`；`tests/checker_test_support.py` 统一按路径加载脚本（不向 `skills/` 写 `__pycache__`）；31 个 `SKILL.md` 增补「可执行检查（离线脚本）」小节（`cloud-serverless-review` 原已有），使 32/32 自研 skill 均有可执行验证路径 |

验证（截至第四批补强 + 无线完整性补强 + 规则登记护栏 + serverless 契约对齐 + checker 精度补强）：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 219 tests OK（32 校验器 + 16 serverless + 155 其余离线脚本单测 + 14 无线脚本单测 + 2 快照完整性）。全部 33 个离线脚本只在 `tests/` 的仓库夹具上离线实跑通过，**未在真实目标、真实云账号、真实队列、真实域、真实无线环境 / AP / BLE 设备或真实集群上实跑**；输出为启发式候选，不替代动态验证。
与上游的关系仍为 **reference only**：A / B / C 均未复制正文或脚本，C 的许可明确前不得复用其正文。

### 6.1 2026-12-23 参考层补强与校验护栏（第三批）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/web-xss-review/references/csp-and-waf-review.md` | 既有 skill 加深（reference） | `web-xss-review` 的 CSP 检查较浅，无 WAF / 边缘覆盖评审 | `CSP-R1…R12` 逐指令与信任来源（nonce / hash / `strict-dynamic` / Trusted Types）、`WAF-R1…R10` 覆盖与“假覆盖”信号、无害确认步骤、证据 / 定级 / 修复；不含 payload 字典 |
| `skills/crypto-tls-review/references/pq-migration-review.md` | 既有 skill 加深（reference） | `crypto-tls-review` 未覆盖后量子迁移就绪度 | 密码资产盘点、`PQ-R1…R13` 检查表（TLS 组 / 证书 / 代码签名 / 固件信任根 / KMS / 非 TLS 协议 / 密码敏捷性）、无害只读核对与迁移路线；标准与时间线注明以官方最新版为准 |
| `skills/crypto-secrets-review/references/hsm-key-hardware-review.md` | 既有 skill 加深（reference） | `crypto-secrets-review` 未覆盖 HSM / KMS / TPM 密钥硬件 | `HSM-R1…R14`：FIPS 140-3 认证与查询、密钥层级与用途分离、职责分离与 m-of-n、备份恢复、轮换销毁、审计、可用性与失败语义、云托管特有空项；只读元数据核对，不导出密钥 |
| `skills/llm-app-security-review/references/redteam-tooling-evaluation.md` | 既有 skill 加深（reference） | 引入 LLM 红队工具缺少选型与使用评审框架 | `LLM-RT1…RT12`：目标与预算、覆盖、探针来源与许可、判定方式与误报、可复现性、工具自身安全、依赖供应链、数据隐私、CI 集成；按工具类别（扫描器 / 多轮编排 / 评测回归 / 自研）给关注点，**不含安装命令** |
| `scripts/validate_skills.py` + `tests/test_validate_skills.py` | 护栏 | 脚本新增后无结构性约束，易出现“有脚本无文档 / 无单测” | 新增 `_check_script_coverage`：`skills/<name>/scripts/**/*.py` 必须在本 skill 的 Markdown 中被点名；除 `SNAPSHOT_SKILLS`（11 个内置快照）外，每个自研脚本还必须被至少一个 `tests/test_*.py` 引用；校验器单测 26 → 30 |

验证：`python scripts/validate_skills.py` → 43 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 185 tests OK（30 校验器 + 15 serverless + 140 其余自研脚本）。第三批新增的 4 篇 reference 为方法论文档（自研措辞，未做实验验证、未在真实环境实跑）；`redteam-tooling-evaluation.md` 不含安装命令，具体工具命令与版本以官方文档为准。

### 6.2 2026-12-23 无线安全评审（第四批及 Wi-Fi / BLE 完整性补强）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/wireless-security-review/` | 新 skill（`network` 类目） | 通用 OffSec 域缺少 Wi-Fi / BLE 安全姿态评审，仅有有线网络暴露与分区检查 | `SKILL.md` + `references/wireless-review-checklist.md`：Wi-Fi `WIFI-1…16`、BLE `BLE-1…8`、无害验证矩阵、证据 / 定级 / 修复复核模板；覆盖安全模式、PMF / 802.11w、WPS、过渡模式、企业 802.1X / RADIUS、访客隔离、管理面，以及 BLE 配对 / GATT / 隐私 / 更新通道 |
| `skills/wireless-security-review/scripts/check_wireless_posture.py` + `tests/test_check_wireless_posture.py` | 自研离线只读脚本与单测 | 勘测 / 配置导出物中的危险安全模式只能人工逐条看；Wi-Fi / BLE 记录缺字段时可能被误读为「零候选 = 安全」 | 解析本地 JSON / JSONL / CSV Wi-Fi 与 BLE 姿态记录：Wi-Fi 输出 `WIFI-*` 11 条规则（`WIFI-WEP` 对纯 WEP 与 WEP/WPA 混合模式均命中；含 `WIFI-INCOMPLETE-POSTURE`：`security` 或 WPA 族网络的 `cipher` / `wps`（WPA2 / WPA3 另含 `pmf`）缺失或为 unknown / n/a / 空值时输出 `info`，列出缺失字段）；BLE 输出 `BLE-LEGACY-PAIRING`、`BLE-JUST-WORKS`、`BLE-DEFAULT-PIN`、`BLE-STATIC-PIN`、`BLE-GATT-WRITE-UNAUTH`、`BLE-GATT-UNAUTH`、`BLE-STATIC-ADDRESS`、`BLE-SENSITIVE-ADVERT`、`BLE-UNSIGNED-UPDATE`、`BLE-ROLLBACK-UNPROTECTED` 与 `BLE-INCOMPLETE-POSTURE`（`pairing` / `gatt_auth` / `address_privacy` / `update_signed` / `rollback_protected` 缺失或为 unknown / n/a / 空值时输出 `info`，列出缺失字段）；支持 `--scan` / `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；14 个单测 |

边界：默认被动、只读、授权范围内；**不扫描射频、不连接 AP / BLE 设备、不发送解除认证 / 去关联帧、不干扰 / 注入 / 重放、不伪造 AP、不建立 BLE 连接、不触发配对或 OTA、不采集握手或 PMKID 做离线破解**。脚本只解析本地 Wi-Fi / BLE 导出物；Wi-Fi / BLE 结论仍需由授权方提供的配置 / 文档或人工观察确认。

验证：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 204 tests OK。脚本仅通过仓库夹具单测，**未在真实无线环境、真实 AP 或真实 BLE 设备上实跑**；输出是启发式候选，必须人工确认。
能力边界：本批没有删改既有方法论、检查表、验证配方、脚本或 11 个 Suncrow 内置快照；只新增隔离的无线姿态评审与离线候选检查。主动无线测试、BLE 主动交互和动态执行仍由具备相应工具、授权与安全计划的 host / agent 执行，不因本仓新增内容而增强为武器化流程。

### 6.3 2026-12-23 规则登记一致性护栏（validator）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `scripts/validate_skills.py` + `tests/test_validate_skills.py` | 护栏 | 脚本里 `Finding("RULE", ...)` 触发的规则若未登记在 `RULES`，`--list-rules` 会漏报（静态审计发现 `ANDROID-NO-APPLICATION`、`SECRETS-READ-ERROR` 两例） | 新增 `_check_rule_registry`：对定义了 `RULES` 映射的自研脚本做 AST 检查，字面量 `Finding(...)` 的规则 id 必须登记在 `RULES`（动态规则名如 `Finding(rule, ...)` 不在此列）；内置快照豁免；校验器单测 30 → 32 |
| `skills/mobile-android-review/scripts/check_android_manifest.py`、`skills/crypto-secrets-review/scripts/check_secret_hygiene.py` | 修复 | 两处规则触发但未登记，`--list-rules` 不完整 | 把 `ANDROID-NO-APPLICATION`（low）与 `SECRETS-READ-ERROR`（info）登记进 `RULES`；检测逻辑与严重度不变，只是规则表补全 |

验证：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 204 tests OK（32 校验器 + 16 serverless + 140 其余离线脚本 + 14 无线 + 2 快照完整性）。

### 6.4 2026-12-23 首批脚本契约对齐：`check_serverless_config.py --list-rules`

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/cloud-serverless-review/scripts/check_serverless_config.py` | 契约对齐 | 首批脚本早于统一契约，只有 `--json` / `--fail-on`，没有 `--list-rules`，规则表不可枚举，也不受 `_check_rule_registry` 静态检查 | 新增 `RULES` 注册表（14 条规则 id → 默认严重度 + 说明）与 `--list-rules`（打印规则 id / 默认严重度 / 说明后以 0 退出，不需要 `--template`）；`SLS-ROUTE-NOAUTH` 在 `RULES` 中默认记 `medium`，说明注明未开 API key 的 REST Method 为 `low`。检测逻辑与严重度不变，只是规则表可枚举 |
| `tests/test_serverless_config_checker.py`、`skills/cloud-serverless-review/SKILL.md` | 单测 + 文档 | 无 `--list-rules` 用例与用法说明 | +1 个用例（`--list-rules` 返回 0，逐条匹配 `RULES` 的默认严重度）；serverless 单测 15 → 16，总数 203 → 204；SKILL.md 可执行检查小节补用法与 `SLS-ROUTE-NOAUTH` 双严重度说明 |

验证：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 204 tests OK（32 校验器 + 16 serverless + 140 其余离线脚本 + 14 无线 + 2 快照完整性）；`--list-rules` 输出 14 条规则；33/33 自研脚本现在都支持 `--json` / `--fail-on` / `--list-rules`。

### 6.5 2026-12-23 checker 规则完整性与解析精度补强

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/email-auth-review/scripts/check_email_dns.py` | 规则完整性 | 10 条规则漏掉同一 owner 多条 SPF / DMARC、无效 DMARC 标签、`sp=none`、SPF `redirect` 与 `all` 冲突和 DKIM `t=y`；所有记录混在一起还会把不同 owner 误判为重复 | 规则 10 → 16：新增 `EMAIL-SPF-MULTIPLE`、`EMAIL-DMARC-MULTIPLE`、`EMAIL-DMARC-INVALID`、`EMAIL-DMARC-SUBDOMAIN-NONE`、`EMAIL-SPF-REDIRECT-IGNORED`、`EMAIL-DKIM-TEST-MODE`；多条记录按 owner 分组；支持 nested TXT 字符串列表按分段拼接；`rua=` 为空按缺失处理；单测 5 → 11 |
| `skills/client-storage-review/scripts/check_client_storage.py` | 去误报 | `SharedPreferences` / `getString(...)` 读取与 secret 词同屏时会被误报成明文写入 | 存储写 API 只保留真实写操作（`putString`、Web Storage、`AsyncStorage`、`UserDefaults.standard.set` 等）；单测 4 → 5 |
| `skills/identity-sso-review/scripts/check_idp_metadata.py` | 防漏报 / 防误报 | OAuth / OIDC 字段只按数组解析，字符串 `grant_types`、`code_challenge_methods_supported: "S256"` 与 `response_types: ["code token"]` 会被误判或漏报 | 统一接受标量 / 数组；PKCE 字符串按方法名判断；响应类型按空格拆成 token 组件识别隐式流；单测 6 → 7 |

验证：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 212 tests OK（32 校验器 + 16 serverless + 148 其余离线脚本 + 14 无线 + 2 快照完整性）；三组定向测试 23/23 通过。脚本仍只在仓库夹具上离线实跑，未在真实域、真实 App、真实 IdP / SP 上实跑；输出始终是启发式候选，不替代实际 DNS / 运行时证据。

能力边界：本批没有删除或削弱任何既有方法论、检查表、规则严重度、脚本能力或 11 个 Suncrow 内置快照；只修复漏报 / 误报并补充离线验证。没有新增 payload、投递、凭据采集或主动攻击流程。

### 6.6 2026-12-23 跨行调用与常见输入入口再补强

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/crypto-secrets-review/scripts/check_secret_hygiene.py` | 去误报 | 只查看最近的 `.gitignore`，父目录已忽略 `.env` 时仍会误报；也不理解相对路径与 `!` 反选 | 沿最近 3 级父目录合并规则，按相对路径处理锚定模式、`**/`、通配符与最近文件的 `!` 反选；单测 5 → 8 |
| `skills/web-ssrf-review/scripts/check_url_allowlist.py` | 防漏报 | 只匹配单行 fetch，且漏掉 `request.get_json()`、`session` / `client` / `http_client` 调用 | 新增 `request.get_(json|data)`，补充实例 HTTP 客户端和跨行 balanced 调用扫描；单测 3 → 4 |
| `skills/web-injection-review/scripts/check_source_sinks.py` | 防漏报 / 去误报 | 模板和反序列化只按单行匹配；静态模板误报，跨行 `SafeLoader` 误报，跨行危险调用漏报 | 模板 / 反序列化改为 balanced 调用扫描；静态 `Template("literal")` 不算模板注入，跨行 `SafeLoader` / `CSafeLoader` 放行，跨行 `render_template_string` / `pickle.loads` 正常命中；单测 4 → 6 |
| `skills/web-file-access-review/scripts/check_path_join.py` | 防漏报 | JSON / data body 作为文件名输入时未被识别 | 输入正则加入 `request.get_json()` / `request.get_data()`；单测 4 → 5 |

验证：`python scripts/validate_skills.py` → 44 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 219 tests OK（32 校验器 + 16 serverless + 155 其余离线脚本 + 14 无线 + 2 快照完整性）；相关定向测试 23/23 通过。脚本仍只在仓库夹具上离线实跑，未在真实目标、真实 App 或真实 IdP 上实跑；输出始终是启发式候选，必须结合上下文人工确认。

能力边界：本批未删除既有规则、降低严重度、修改方法论或触碰 11 个内置快照；只提升离线静态检查的覆盖与准确度，没有新增 payload、主动探测、凭据采集或攻击流程。

### 6.7 2026-12-23 数据库安全姿态评审（第五批）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/database-security-review/` | 新 skill（新类目 `database`） | 此前只在 `network-service-review` 有一行数据库端口暴露、`web-injection-review` 有 SQL 注入、`crypto-secrets-review` 有凭据；缺少数据库引擎级的安全姿态评审（认证、角色、RLS、备份、审计、扩展、复制） | `SKILL.md` + `references/database-review-checklist.md`（范围与授权、暴露与 TLS、认证与账号、角色与最小权限、多租户隔离 / RLS、备份与审计、特权扩展、复制链路、记录模板）+ `references/verification-and-remediation.md`（最小 JSON 导出示例、证据分级、优先级矩阵、修复与回归、报告结构）；厂商中立，覆盖 PostgreSQL / MySQL / SQL Server / MongoDB 等的通用控制面 |
| `skills/database-security-review/scripts/check_database_posture.py` + `tests/test_check_database_posture.py` | 自研离线只读脚本与单测 | 姿态导出物只能人工逐条核对，缺字段容易被误读为「零候选 = 安全」 | 解析本地 JSON / JSONL 数据库姿态导出物，18 条规则：`DB-PUBLIC-EXPOSURE`、`DB-LISTEN-ALL`、`DB-TLS-DISABLED`、`DB-TRUST-AUTH`、`DB-LEGACY-AUTH`、`DB-SUPERUSER-APP`、`DB-OVERPRIVILEGED-ROLE`、`DB-PUBLIC-SCHEMA-CREATE`、`DB-RLS-MISSING`、`DB-BACKUP-DISABLED`、`DB-BACKUP-UNENCRYPTED`、`DB-BACKUP-RESTORE-UNTESTED`、`DB-AUDIT-DISABLED`、`DB-EXTENSION-PRIVILEGED`、`DB-REPLICATION-TLS-OFF`、`DB-REPLICATION-SUPERUSER`、`DB-SHARED-ACCOUNT`、`DB-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；9 个单测 |

边界：只做**离线只读**姿态评审，不连接数据库、不执行查询、不尝试认证、不导出或采集数据、不做口令猜测 / 爆破、不改配置、不提供提权或横向移动步骤。脚本只解析本地导出物；结论仍需由授权方提供的配置、文档或人工核实确认。选题参考了 A 的数据库评估 / 加密主题与 B 的数据库 PAM 主题，正文与脚本全部自写，未复制上游内容。

验证：`python scripts/validate_skills.py` → 45 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 228 tests OK（32 校验器 + 16 serverless + 164 其余离线脚本 + 14 无线 + 2 快照完整性）；`--list-rules` 输出 18 条规则。脚本仅通过仓库夹具单测，**未在真实数据库实例上实跑**；输出是启发式候选，必须人工确认。

能力边界：本批未删改任何既有方法论、检查表、规则严重度、脚本能力或 11 个 Suncrow 内置快照；只新增隔离的数据库姿态评审与离线候选检查。

### 6.8 2026-12-23 DNS 与域名安全姿态评审（第六批）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/dns-security-review/` | 新 skill（新类目 `dns`） | 此前 DNS 只在 `network-service-review` 作为端口暴露项、在 `email-auth-review` 覆盖邮件认证记录、在侦察 skill 覆盖枚举与子域发现；缺少 DNS / 域名引擎级姿态评审（委派、DNSSEC 链、区域传送与动态更新策略、递归解析器安全、CAA、悬空记录、拆分解析） | `SKILL.md` + `references/dns-review-checklist.md`（范围、注册商与域名保护、委派与 DS、权威 DNS / 区域传送、动态更新、DNSSEC、递归解析器、记录卫生与接管面、视图与运维、记录模板）+ `references/verification-and-remediation.md`（只读材料、最小 JSON 字段、证据分级、优先级矩阵、根因修复、回归与报告结构）；厂商中立，覆盖 BIND / Knot / PowerDNS / Windows DNS / 托管 DNS 与常见递归解析器的通用控制面 |
| `skills/dns-security-review/scripts/check_dns_posture.py` + `tests/test_check_dns_posture.py` | 自研离线只读脚本与单测 | 姿态导出物只能人工逐条核对，缺字段容易被误读为「零候选 = 安全」；区域记录与解析器记录的核心字段不同 | 解析本地 JSON / JSONL DNS 姿态导出物，22 条规则：`DNS-PUBLIC-RECURSION`、`DNS-ZONE-TRANSFER-OPEN`、`DNS-DYNAMIC-UPDATE-INSECURE`、`DNS-DNSSEC-DS-MISSING`、`DNS-DNSSEC-DS-ORPHAN`、`DNS-DNSSEC-UNSIGNED`、`DNS-DNSSEC-WEAK-ALGORITHM`、`DNS-DNSSEC-NO-VALIDATION`、`DNS-DNSSEC-NSEC3-ITERATIONS`、`DNS-NS-SINGLE`、`DNS-NS-CONCENTRATED`、`DNS-CAA-MISSING`、`DNS-DANGLING-RECORD`、`DNS-LAME-DELEGATION`、`DNS-WILDCARD-RECORD`、`DNS-INTERNAL-EXPOSURE`、`DNS-REGISTRAR-LOCK-OFF`、`DNS-DOMAIN-EXPIRY-SOON`（≤7 天为 high、≤30 天为 medium）、`DNS-RATE-LIMIT-OFF`、`DNS-QUERY-LOGGING-OFF`、`DNS-QNAME-MINIMIZATION-OFF`、`DNS-INCOMPLETE-POSTURE`（按域名 / 解析器记录列出缺失核心字段）；支持域名字段与嵌套 `dnssec` / `authoritative` / `registrar` / `resolver` / `record_hygiene` 写法；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测 |

边界：只做**离线只读**姿态评审；脚本不发送 DNS 查询、不尝试 AXFR / IXFR、不做子域字典爆破、查询洪泛、缓存投毒、DNS 重绑定、响应伪造、放大或反射测试，不改任何记录 / 委派 / DS / CAA / 注册商设置，也不读取 TSIG 密钥、API 令牌或 DNSSEC 私钥。结论仍需由授权方提供的注册商 / DNS 提供商导出与人工核实确认。选题方向参考了 A 的 DNS 枚举 / 子域发现主题与 B 的 DNS 枚举与区域传送主题，正文、references 与脚本全部自写，未复制上游内容。

验证：`python scripts/validate_skills.py` → 46 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 240 tests OK（32 校验器 + 16 serverless + 176 其余离线脚本 + 14 无线 + 2 快照完整性）；`--list-rules` 输出 22 条规则。脚本仅通过仓库夹具单测，**未在真实域名 / 区域 / 解析器上实跑**；输出是启发式候选，必须人工确认。

能力边界：本批未删改任何既有方法论、检查表、规则严重度、脚本能力或 11 个 Suncrow 内置快照；只新增隔离的 DNS 姿态评审与离线候选检查。

### 6.9 2026-12-23 GraphQL 安全姿态评审（第七批）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/graphql-security-review/` | 新 skill（归 `api` 类目） | 此前只在内置 `api-security` 中把 GraphQL 作为 REST / WebSocket / SOAP 并列的一种动态测试协议，`api-recon` 只收集端点；缺少 schema / 配置级的系统性姿态评审，尤其是 introspection 暴露、field / object / tenant 授权、查询成本、batching、订阅、上传与浏览器语义的组合 | `SKILL.md` + `references/graphql-review-checklist.md`（范围与 schema 清单、暴露面、认证授权、多租户、查询成本 / 批处理 / 限流、传输模型中的 HTTP / CORS / CSRF / GET 语义、订阅、上传 / 错误 / 日志、生命周期与关闭条件）+ `references/verification-and-remediation.md`（证据格式、最小 JSON 姿态导出、优先级、根因修复模式、回归矩阵与报告模板）；厂商中立，可评审自建或托管 GraphQL 服务与网关 |
| `skills/graphql-security-review/scripts/check_graphql_posture.py` + `tests/test_check_graphql_posture.py` | 自研离线只读脚本与单测 | schema / 配置导出物容易人工漏项；SDL 的字段名与 directive 只能提示候选，不能直接断言 resolver 未鉴权 | 解析本地 JSON / JSONL 姿态导出物与 `.graphql` / `.gql` SDL；29 条规则：`GQL-INTROSPECTION-PRODUCTION`、`GQL-PLAYGROUND-PRODUCTION`、`GQL-QUERY-DEPTH-UNBOUNDED`、`GQL-QUERY-COMPLEXITY-UNBOUNDED`、`GQL-COMPLEXITY-LIST-UNWEIGHTED`、`GQL-ALIAS-LIMIT-UNBOUNDED`、`GQL-BATCH-SIZE-UNBOUNDED`、`GQL-RATE-LIMIT-DISABLED`、`GQL-TIMEOUT-UNBOUNDED`、`GQL-PERSISTED-QUERY-OPTIONAL`、`GQL-FIELD-AUTH-MISSING`、`GQL-MUTATION-AUTH-MISSING`、`GQL-OBJECT-AUTH-MISSING`、`GQL-TENANT-ISOLATION-MISSING`、`GQL-SENSITIVE-FIELD-UNGUARDED`、`GQL-CORS-WILDCARD-CREDENTIALS`、`GQL-CSRF-PROTECTION-MISSING`、`GQL-MUTATION-OVER-GET`、`GQL-SUBSCRIPTION-AUTH-MISSING`、`GQL-SUBSCRIPTION-ORIGIN-OPEN`、`GQL-SUBSCRIPTION-CONNECTION-UNBOUNDED`、`GQL-ERROR-DEBUG-PRODUCTION`、`GQL-UPLOAD-UNBOUNDED`、`GQL-SDL-MUTATION-AUTH-UNKNOWN`、`GQL-SDL-SUBSCRIPTION-AUTH-UNKNOWN`、`GQL-SDL-SENSITIVE-FIELD-UNKNOWN`、`GQL-SDL-ADMIN-DEBUG-FIELD`、`GQL-SDL-FLEXIBLE-SCALAR`、`GQL-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；15 个单测 |

边界：只做**离线只读**姿态评审；脚本不连接 GraphQL 服务、不发送 introspection、高深度 / 高复杂度 / 大量 alias / 批处理查询，不调用 mutation / subscription，不做 CSRF、WebSocket 跨站、上传绕过或负载探测，不修改 schema / resolver / 网关 / WAF 配置。SDL 模式只依据字段名和已声明 directive 输出候选，不能证明 resolver 未鉴权；缺字段按 `GQL-INCOMPLETE-POSTURE` 标记，不把未导出当安全。选题方向参考 A 的 `GraphQL与微服务API安全-GraphQLMicroserviceAPISecurity.md` 与 B 的 `performing-graphql-security-assessment` / `performing-graphql-introspection-attack` / `performing-graphql-depth-limit-attack`，正文、references 与脚本均为自写，未复制上游正文、payload 或脚本。

验证：`python scripts/validate_skills.py` → 47 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 255 tests OK（32 校验器 + 16 serverless + 191 其余离线脚本 + 14 无线 + 2 快照完整性）；`--list-rules` 输出 29 条规则；定向测试 15/15 通过。脚本仅通过仓库夹具单测，**未在真实 GraphQL 服务 / 端点 / schema registry 上实跑**；输出是启发式候选，必须结合 resolver、middleware、网关与业务上下文人工确认。

能力边界：本批未删改任何既有方法论、检查表、规则严重度、脚本能力或 11 个 Suncrow 内置快照；只新增隔离的 GraphQL 姿态评审与离线候选检查，不把 `api-security` 的动态测试边界改成静态结论。

### 6.10 2026-12-23 客户端、API 与中间件姿态评审（第八批）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/electron-security-review/` | 新 skill（归 `mobile` 客户端评审类目） | 桌面客户端此前只有 Android / iOS 与通用客户端存储检查，Electron 的 renderer 隔离、preload / IPC 暴露、导航与权限、fuses、ASAR 与自动更新校验没有系统落点 | `SKILL.md` + `references/electron-review-checklist.md`（`webPreferences`、preload / IPC、导航 / 新窗口 / 权限、CSP / 远程内容、自定义协议、fuses、ASAR 完整性、自动更新、会话隔离、生命周期）+ `references/verification-and-remediation.md`（只读材料、最小 JSON 姿态导出、证据分级、修复与回归） |
| `skills/electron-security-review/scripts/check_electron_posture.py` + `tests/test_check_electron_posture.py` | 自研离线只读脚本与单测 | Electron 配置项多且默认值随版本变化，人工逐条看容易遗漏或误读 | 解析本地 JSON / JSONL 姿态导出物（`BrowserWindow` / `webPreferences` / preload / IPC / fuses / 更新器等），31 条规则：`ELEC-NODE-INTEGRATION`、`ELEC-CONTEXT-ISOLATION`、`ELEC-SANDBOX-DISABLED`、`ELEC-WEB-SECURITY-DISABLED`、`ELEC-INSECURE-CONTENT`、`ELEC-WEBVIEW-TAG`、`ELEC-REMOTE-MODULE`、`ELEC-PRELOAD-IPC-EXPOSURE`、`ELEC-PRELOAD-GENERIC-BRIDGE`、`ELEC-CSP-MISSING`、`ELEC-CSP-UNSAFE`、`ELEC-CSP-UNSAFE-INLINE`、`ELEC-REMOTE-CONTENT`、`ELEC-NAVIGATION-UNRESTRICTED`、`ELEC-NEW-WINDOW-UNHANDLED`、`ELEC-PERMISSION-HANDLER-MISSING`、`ELEC-DEVTOOLS-PRODUCTION`、`ELEC-EXTERNAL-LINK-UNVALIDATED`、`ELEC-IPC-SENDER-UNVALIDATED`、`ELEC-IPC-ARGS-UNVALIDATED`、`ELEC-IPC-CHANNEL-WIDE`、`ELEC-FUSE-NODE-CAPABLE`、`ELEC-FUSE-INSPECT`、`ELEC-ASAR-INTEGRITY-OFF`、`ELEC-LOAD-OUTSIDE-ASAR`、`ELEC-UPDATE-UNVERIFIED`、`ELEC-UPDATE-TRANSPORT`、`ELEC-PROTOCOL-UNVALIDATED`、`ELEC-SESSION-NOT-ISOLATED`、`ELEC-ELECTRON-UNSUPPORTED`、`ELEC-INCOMPLETE-POSTURE`（缺核心字段输出 `info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；13 个单测 |
| `skills/browser-extension-review/` | 新 skill（归 `mobile` 客户端评审类目） | 浏览器扩展此前没有专属评审；MV2 / MV3 的权限、注入世界、可外部访问资源、消息通道与 CSP 与 Web 应用模型不同 | `SKILL.md` + `references/extension-review-checklist.md`（manifest 完整性、host permissions、content scripts 与 MAIN world、web_accessible_resources、externally_connectable、CSP、敏感权限组合、update_url、native messaging、service worker 与供应链）+ `references/verification-and-remediation.md`（只读核对、证据分级、最小权限修复与回归） |
| `skills/browser-extension-review/scripts/check_extension_manifest.py` + `tests/test_check_extension_manifest.py` | 自研离线只读脚本与单测 | manifest 权限组合的风险依赖上下文，纯人工评审易漏掉组合面 | 解析本地 `manifest.json`（MV2 / MV3，Chromium 与 Firefox 兼容字段），22 条规则：`EXT-MV2-LEGACY`、`EXT-BROAD-HOST-PERMISSION`、`EXT-BROAD-OPTIONAL-HOST`、`EXT-BROAD-CONTENT-MATCH`、`EXT-CONTENT-MAIN-WORLD`、`EXT-CONTENT-ALL-FRAMES`、`EXT-WEB-ACCESSIBLE-WIDE`、`EXT-EXTERNALLY-CONNECTABLE-OPEN`、`EXT-CSP-UNSAFE-EVAL`、`EXT-CSP-UNSAFE-INLINE`、`EXT-CSP-REMOTE-SOURCE`、`EXT-CSP-WASM-UNSAFE-EVAL`、`EXT-NATIVE-MESSAGING`、`EXT-DEBUGGER`、`EXT-WEBREQUEST-BLOCKING-BROAD`、`EXT-COOKIES-BROAD`、`EXT-PROXY`、`EXT-CLIPBOARD-READ`、`EXT-MANAGEMENT`、`EXT-HISTORY`、`EXT-UPDATE-URL-INSECURE`、`EXT-INCOMPLETE-MANIFEST`（info）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测 |
| `skills/grpc-security-review/` | 新 skill（归 `api` 类目） | API 类目只有内置 `api-security` 的协议层动态测试提示与 GraphQL 姿态评审；gRPC 的 HTTP/2 传输、拦截器链、stream 鉴权、deadline / 消息大小 / 并发上限、reflection / admin 暴露没有系统落点 | `SKILL.md` + `references/grpc-review-checklist.md`（传输与 mTLS、反射 / health / admin / channelz、unary 与 stream 认证、方法级授权与匿名方法、资源上限、grpc-web CORS、错误与审计、`.proto` 侧线索）+ `references/verification-and-remediation.md`（只读材料、最小 JSON 姿态导出、证据分级、修复与回归） |
| `skills/grpc-security-review/scripts/check_grpc_posture.py` + `tests/test_check_grpc_posture.py` | 自研离线只读脚本与单测 | gRPC 服务端安全配置分散在传输、拦截器、授权、资源上限与管理面，缺字段容易被误读为「零候选 = 安全」 | 解析本地 JSON / JSONL 姿态导出物与 `.proto`（启发式），23 条规则：`GRPC-PLAINTEXT-TRANSPORT`、`GRPC-TLS-WEAK-VERSION`、`GRPC-MTLS-DISABLED`、`GRPC-CLIENT-CERT-OPTIONAL`、`GRPC-CLIENT-CA-MISSING`、`GRPC-REFLECTION-UNAUTHENTICATED`、`GRPC-HEALTH-PUBLIC`、`GRPC-ADMIN-EXPOSED`、`GRPC-AUTH-DISABLED`、`GRPC-STREAM-AUTH-MISSING`、`GRPC-METHOD-AUTHZ-MISSING`、`GRPC-ANONYMOUS-METHODS`、`GRPC-DEADLINE-UNENFORCED`、`GRPC-MESSAGE-SIZE-UNBOUNDED`、`GRPC-CONCURRENCY-UNBOUNDED`、`GRPC-KEEPALIVE-AGGRESSIVE`、`GRPC-RATE-LIMIT-DISABLED`、`GRPC-WEB-CORS-WILDCARD-CREDENTIALS`、`GRPC-ERROR-DEBUG-PRODUCTION`、`GRPC-AUDIT-LOG-DISABLED`、`GRPC-PROTO-AUTH-UNANNOTATED`、`GRPC-PROTO-SENSITIVE-RPC`、`GRPC-INCOMPLETE-POSTURE`（缺核心字段输出 `info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测 |
| `skills/message-broker-review/` | 新 skill（新类目 `middleware`） | 中间件 / 事件流此前没有独立类目：队列与消息代理的传输、认证、授权、管理面、租户隔离与插件信任未覆盖 | `SKILL.md` + `references/broker-review-checklist.md`（Kafka / RabbitMQ / Pulsar / NATS 与托管等价物的通用控制面：listener 与 TLS / mTLS、匿名 / guest / 默认凭据、SASL、ACL / authorizer、管理 UI / Admin API、broker 间通信、自动建 topic、审计、消息大小与保留、多租户、插件）+ `references/verification-and-remediation.md`（只读材料、最小 JSON 姿态导出、证据分级、修复与回归） |
| `skills/message-broker-review/scripts/check_broker_posture.py` + `tests/test_check_broker_posture.py` | 自研离线只读脚本与单测 | 消息代理安全配置面广，多引擎字段命名不同，人工核对成本高 | 解析本地 JSON / JSONL 姿态导出物，25 条规则：`BROKER-TRANSPORT-PLAINTEXT`、`BROKER-TLS-WEAK-VERSION`、`BROKER-MTLS-DISABLED`、`BROKER-CLIENT-CERT-OPTIONAL`、`BROKER-CLIENT-CA-MISSING`、`BROKER-ANONYMOUS-ACCESS`、`BROKER-GUEST-ENABLED`、`BROKER-DEFAULT-CREDENTIALS`、`BROKER-SASL-PLAINTEXT`、`BROKER-ACL-DISABLED`、`BROKER-ALLOW-EVERYONE-NO-ACL`、`BROKER-WILDCARD-ADMIN`、`BROKER-PRINCIPAL-OVERPRIVILEGED`、`BROKER-MANAGEMENT-PUBLIC`、`BROKER-MANAGEMENT-DEFAULT-CREDS`、`BROKER-ADMIN-API-PUBLIC`、`BROKER-INTERBROKER-PLAINTEXT`、`BROKER-AUTO-CREATE-TOPICS`、`BROKER-DELETE-TOPIC-ENABLED`、`BROKER-AUDIT-LOG-DISABLED`、`BROKER-MESSAGE-SIZE-UNBOUNDED`、`BROKER-RETENTION-UNBOUNDED`、`BROKER-TENANT-ISOLATION-MISSING`、`BROKER-UNTRUSTED-PLUGIN`、`BROKER-INCOMPLETE-POSTURE`（缺核心字段输出 `info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测 |

边界：四个 skill 都只做**离线只读**姿态评审，脚本只解析本地导出物（Electron / gRPC 的 JSON、`.proto`，浏览器扩展的 `manifest.json`，broker 的 JSON）。不启动 Electron 应用、不执行 preload / renderer 代码、不打开 URL；不加载浏览器扩展、不运行 service worker、不访问任何网址；不建立 gRPC channel、不调用 RPC、不发送 reflection 请求；不连接 broker、不生产或消费消息、不调管理 API。均不改配置、不做口令猜测 / 爆破、不导出密钥或消息内容。`.proto` 模式只根据方法名与已声明 option / annotation 给候选，不能证明拦截器未鉴权；缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全。选题方向参考 A 的 API / 客户端 / 中间件相关域与 B 的 gRPC、浏览器扩展、Electron、消息队列主题，正文、references 与脚本全部自写，未复制上游正文、脚本或 payload。新增 `middleware` 为第 20 个类目，并在 `STRUCTURE.md` 的规划类目表中同步登记。

验证：`python scripts/validate_skills.py` → 51 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 304 tests OK（32 校验器 + 16 serverless + 240 其余离线脚本 + 14 无线 + 2 快照完整性）；四个新脚本 `--list-rules` 分别输出 31 / 22 / 23 / 25 条规则；定向测试 49/49 通过。脚本仅通过仓库夹具单测，**未在真实 Electron 应用、浏览器扩展、gRPC 服务或消息中间件集群上实跑**；输出是启发式候选，必须结合应用代码、拦截器、broker 实际配置与业务上下文人工确认。

能力边界：本批未删改任何既有方法论、检查表、规则严重度、脚本能力或 11 个 Suncrow 内置快照；只新增隔离的客户端 / API / 中间件姿态评审与离线候选检查，不替代 `api-security`、`mobile-*-review` 等既有 skill 的动态测试能力，也不把静态候选冒充漏洞结论。

### 6.11 2026-12-24 实时接口、云网络、镜像仓库与容器运行时姿态评审（第九批）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/websocket-realtime-review/` | 新 skill（归 `api` 类目） | WebSocket / 实时推送接口此前只在内置 `api-security` 中作为动态测试协议之一出现，以及 `graphql-security-review` 覆盖 GraphQL subscription；通用 WebSocket / Socket.IO / STOMP / SSE 的握手 Origin 校验、令牌放置、逐消息授权、会话撤销、频道 / 租户与广播隔离、连接与消息上限、压缩侧信道与反序列化没有系统姿态评审落点 | `SKILL.md` + `references/realtime-review-checklist.md`（`WS-1..WS-58`：范围与端点清单、传输与握手、会话与令牌生命周期、消息级授权与对象 / 租户隔离、订阅与广播、容量与背压、序列化与错误、代理 / 边缘与可观测性）+ `references/verification-and-remediation.md`（证据格式、最小 JSON 姿态导出、优先级、根因修复模式、回归矩阵与报告模板）；厂商中立，可评审自建或托管实时服务与网关 |
| `skills/websocket-realtime-review/scripts/check_websocket_posture.py` + `tests/test_check_websocket_posture.py` | 自研离线只读脚本与单测 | 实时接口的握手、消息级授权与容量配置分散在应用中间件、网关与 broker，人工核对易漏项；配置导出只能提示候选，不能证明消息处理函数未鉴权 | 解析本地 JSON / JSONL 姿态导出物（单对象、数组或 `services` / `records` / `endpoints` / `websockets` / `realtime_services` / `apis` / `instances` 包装），31 条规则：`WS-PLAINTEXT-TRANSPORT`、`WS-ORIGIN-CHECK-DISABLED`、`WS-ORIGIN-WILDCARD`、`WS-CSRF-PROTECTION-MISSING`、`WS-TOKEN-IN-QUERY`、`WS-HANDSHAKE-AUTH-MISSING`、`WS-ANONYMOUS-ACCESS`、`WS-MESSAGE-AUTH-MISSING`、`WS-TOKEN-EXPIRY-UNENFORCED`、`WS-ROLE-CHANGE-NOT-REVALIDATED`、`WS-REVOCATION-NOT-CHECKED`、`WS-CHANNEL-AUTHZ-MISSING`、`WS-OBJECT-AUTHZ-MISSING`、`WS-TENANT-ISOLATION-MISSING`、`WS-BROADCAST-UNFILTERED`、`WS-WILDCARD-SUBSCRIPTION`、`WS-CONNECTION-UNBOUNDED`、`WS-SUBSCRIPTION-UNBOUNDED`、`WS-MESSAGE-SIZE-UNBOUNDED`、`WS-RATE-LIMIT-DISABLED`、`WS-IDLE-TIMEOUT-MISSING`、`WS-BACKPRESSURE-UNBOUNDED`、`WS-COMPRESSION-ENABLED`、`WS-MESSAGE-TYPE-UNVALIDATED`、`WS-UNSAFE-DESERIALIZATION`、`WS-ERROR-DEBUG-PRODUCTION`、`WS-AUDIT-LOGGING-DISABLED`、`WS-PAYLOAD-LOGGING`、`WS-DEV-ENDPOINT-PRODUCTION`、`WS-EDGE-RATE-LIMIT-OFF`、`WS-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；14 个单测 |
| `skills/cloud-network-review/` | 新 skill（归 `cloud` 类目） | 云方向已有 IAM、存储、容器工作负载、IaC、Serverless 评审，但 VPC / VNet 层面的互联网边界、安全组 / 防火墙规则、对等 / Transit 信任、日志、IPv6、私有端点、互联网负载均衡与元数据服务暴露没有专门落点 | `SKILL.md` + `references/cloud-network-review-checklist.md`（`CN-1..CN-52`：范围与网络清单、互联网边界与入站规则、出站与数据外流、默认网络与日志、IPv6、对等 / Transit / 共享网络、私有端点、负载均衡与边缘、公网管理 / 数据面 / 存储 / K8s API / 堡垒机、IMDSv2、公有 IP 卫生与默认允许策略）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；面向 AWS / Azure / GCP / 阿里云及同类云网络，厂商中立 |
| `skills/cloud-network-review/scripts/check_cloud_network_posture.py` + `tests/test_check_cloud_network_posture.py` | 自研离线只读脚本与单测 | 安全组 / 防火墙规则数量大、端口与 CIDR 组合多，人工逐条核对容易漏掉世界开放的管理端口、宽端口、默认网络与日志缺失；导出不含组织级策略或边界防火墙时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（含 `records` / `networks` / `accounts` / `vpcs` / `vpc_networks` / `cloud_networks` 包装；单条规则支持 `cidr` / `cidrs` / `source` / `ip_ranges` / `remote`、`allow_all`、`protocol`、`port` / `from_port` / `to_port`），28 条规则：`CNET-INGRESS-WORLD`、`CNET-INGRESS-ALL-PORTS`、`CNET-INGRESS-ADMIN-PORT`、`CNET-INGRESS-SENSITIVE-PORT`、`CNET-INGRESS-WIDE-RANGE`、`CNET-EGRESS-WORLD`、`CNET-DEFAULT-NETWORK`、`CNET-FLOW-LOGS-OFF`、`CNET-FLOW-LOGS-UNENCRYPTED`、`CNET-DNS-LOGGING-OFF`、`CNET-IPV6-UNREVIEWED`、`CNET-PEERING-OPEN`、`CNET-TRANSIT-OPEN`、`CNET-PRIVATE-ENDPOINT-MISSING`、`CNET-LB-PUBLIC-NO-TLS`、`CNET-LB-PUBLIC-NO-WAF`、`CNET-LB-NO-ACCESS-LOGS`、`CNET-LB-NO-DELETION-PROTECTION`、`CNET-LB-NO-DROP-INVALID`、`CNET-DB-PUBLIC`、`CNET-STORAGE-PUBLIC`、`CNET-K8S-API-PUBLIC`、`CNET-MGMT-CONSOLE-PUBLIC`、`CNET-BASTION-PUBLIC`、`CNET-IMDS-LEGACY`、`CNET-FIREWALL-DEFAULT-ALLOW`、`CNET-PUBLIC-IP-UNASSOCIATED`、`CNET-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；13 个单测 |
| `skills/container-registry-review/` | 新 skill（归 `supply-chain` 类目） | `supply-chain-intake-review` 负责引入前的第三方尽调、`cloud-container-review` 负责集群工作负载；已在用的镜像仓库自身的认证 / 授权、签名与阻断策略、扫描门禁、不可变 tag、保留 / GC 与审计没有专门评审 | `SKILL.md` + `references/registry-review-checklist.md`（`RG-1..RG-44`：范围与仓库清单、传输与暴露面、认证与账号、项目 RBAC 与公开项目、机器 / 服务账号 scope 与过期、内容信任与签名、tag 不可变与 SBOM / 溯源、漏洞扫描与严重度阻断、保留 / GC、审计与远程投递、删除保护、复制与 Webhook）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；覆盖 Harbor、ECR、ACR、Artifact Registry、Docker Registry v2、Nexus 等及同类仓库 |
| `skills/container-registry-review/scripts/check_registry_posture.py` + `tests/test_check_registry_posture.py` | 自研离线只读脚本与单测 | 仓库控制面策略多、平台字段命名不同，机器人账号过度授权 / 无过期、签名只记录不阻断、扫描不阻断等问题容易被人工评审漏掉 | 解析本地 JSON / JSONL 姿态导出物（含 `records` / `registries` / `repositories` / `projects` / `instances` 包装；区分机器人账号清单与 `robot_accounts_scoped` / `robot_scoped` 等已限权标记），27 条规则：`REG-ANONYMOUS-PULL`、`REG-ANONYMOUS-PUSH`、`REG-PUSH-AUTH-MISSING`、`REG-PLAINTEXT-TRANSPORT`、`REG-TLS-WEAK-VERSION`、`REG-DEFAULT-ADMIN`、`REG-ADMIN-UI-PUBLIC`、`REG-ADMIN-API-PUBLIC`、`REG-RBAC-DISABLED`、`REG-PUBLIC-PROJECT`、`REG-ROBOT-OVERPRIVILEGED`、`REG-ROBOT-NO-EXPIRY`、`REG-SIGNATURE-VERIFY-OFF`、`REG-BLOCK-UNSIGNED-OFF`、`REG-IMMUTABLE-TAGS-OFF`、`REG-SCAN-ON-PUSH-OFF`、`REG-SCAN-NOT-ENFORCED`、`REG-SBOM-MISSING`、`REG-RETENTION-OFF`、`REG-GC-OFF`、`REG-AUDIT-LOG-OFF`、`REG-AUDIT-REMOTE-OFF`、`REG-DELETION-PROTECTION-OFF`、`REG-REPLICATION-PLAINTEXT`、`REG-REPLICATION-UNFILTERED`、`REG-WEBHOOK-INSECURE`、`REG-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；14 个单测 |
| `skills/container-runtime-review/` | 新 skill（归 `cloud` 类目） | `cloud-container-review` 只看托管 K8s 工作负载，`container-registry-review` 只看仓库控制面；宿主机 Docker / Podman / containerd 的 daemon 暴露、远程 API 与 TLS、userns / icc / 授权插件、rootless、socket 组，以及单容器特权、host namespace、capabilities、seccomp / AppArmor、hostPath / 设备与资源上限没有专门落点 | `SKILL.md` + `references/runtime-review-checklist.md`（`CT-1..CT-43`：范围与主机清单、daemon 暴露面与远程 API、daemon 加固与授权、容器特权与命名空间、用户与文件系统、capabilities 与 LSM、挂载与设备、资源上限、镜像固定 / 签名 / 扫描状态、日志与审计）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；覆盖 Docker、Podman、containerd 及同类 runtime |
| `skills/container-runtime-review/scripts/check_container_runtime_posture.py` + `tests/test_check_container_runtime_posture.py` | 自研离线只读脚本与单测 | 容器逃逸面高度依赖多项运行参数的组合（privileged、runtime socket 挂载、host namespace、危险 capability、未设限等），单看清单难以及时发现；daemon 默认值或编排器注入的参数可能不在导出中 | 解析本地 JSON / JSONL 姿态导出物（含 `records` / `hosts` / `runtimes` / `nodes` / `instances` / `daemons` 包装，以及 `daemon.*`、容器与镜像列表），31 条规则：`CTR-PRIVILEGED-CONTAINER`、`CTR-DOCKER-SOCKET-MOUNTED`、`CTR-HOST-PID`、`CTR-HOST-NETWORK`、`CTR-HOST-IPC`、`CTR-ROOT-USER`、`CTR-ROOTFS-WRITABLE`、`CTR-CAPABILITIES-NOT-DROPPED`、`CTR-DANGEROUS-CAP-ADDED`、`CTR-NO-NEW-PRIVILEGES-OFF`、`CTR-SECCOMP-DISABLED`、`CTR-APPARMOR-DISABLED`、`CTR-HOST-PATH-MOUNT`、`CTR-DEVICE-EXPOSED`、`CTR-NO-MEMORY-LIMIT`、`CTR-NO-CPU-LIMIT`、`CTR-LATEST-TAG`、`CTR-DIGEST-NOT-PINNED`、`CTR-IMAGE-UNSIGNED`、`CTR-IMAGE-SCAN-MISSING`、`CTR-DAEMON-REMOTE-API-EXPOSED`、`CTR-DAEMON-INSECURE-REGISTRY`、`CTR-DAEMON-USERNS-REMAPPING-OFF`、`CTR-DAEMON-ICC-TRUE`、`CTR-DAEMON-NO-AUTHZ-PLUGIN`、`CTR-DAEMON-ROOTLESS-OFF`、`CTR-DAEMON-LIVE-RESTORE-OFF`、`CTR-DOCKER-GROUP-BROAD`、`CTR-AUDITD-OFF`、`CTR-DAEMON-SECCOMP-DISABLED`、`CTR-INCOMPLETE-POSTURE`（`info`）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；10 个单测 |

边界：四个 skill 都只做**离线只读**姿态评审；脚本只解析本地 JSON / JSONL 导出物，不访问网络、不修改输入。`websocket-realtime-review` 不建立 WebSocket / SSE 连接、不发握手、不订阅或发布消息、不重放、不做洪泛 / 超大帧 / 压缩侧信道 / 背压 / 限流探测；`cloud-network-review` 不调用任何云 API、不扫描端口、不发送数据包、不探测 `169.254.169.254`、不修改安全组 / 路由 / 负载均衡 / WAF；`container-registry-review` 不登录 registry、不列取 / 拉取 / 推送镜像、不调用管理 API、不触发扫描 / GC / 复制 / Webhook、不修改项目或策略；`container-runtime-review` 不连接 Docker / Podman / containerd socket、不启动 / 停止 / exec 容器、不拉取镜像、不调用 daemon API、不修改宿主机配置。不做口令猜测 / 爆破，不导出密钥、令牌或镜像层内容。缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全；`--fail-on info` 可把完整性当作门禁。选题方向参考 A 的 API / 云网络 / 供应链 / 操作系统相关主题与 B 的 WebSocket、VPC / 网络安全、容器 registry / runtime 主题，以及本仓与既有 skill 的边界缺口（通用 WebSocket 实时接口此前无专门评审）；正文、references 与脚本全部自写，未复制上游正文、脚本或 payload。本批未新增类目（仍为 20 个）。

验证：`python scripts/validate_skills.py` → 55 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 355 tests OK（32 校验器 + 16 serverless + 291 其余离线脚本 + 14 无线 + 2 快照完整性）；四个新脚本 `--list-rules` 分别输出 31 / 28 / 27 / 31 条规则；定向测试 51/51 通过（14 + 13 + 14 + 10）；四个新 skill 均通过 `quick_validate.py`；`git diff --check` 通过。脚本仅通过仓库夹具单测，**未在真实 WebSocket / 实时服务、真实云账号 / VPC、真实容器镜像仓库或真实 Docker / Podman / containerd 宿主机上实跑**；输出是启发式候选，必须结合服务端中间件、云组织级策略、registry 实际配置与主机运行时状态人工确认。

能力边界：本批未删改任何既有方法论、检查表、规则严重度、脚本能力或 11 个 Suncrow 内置快照（30 个文件逐字节一致）；只新增隔离的实时接口 / 云网络 / 镜像仓库 / 容器运行时姿态评审与离线候选检查，不替代 `api-security`、`cloud-*-review`、`supply-chain-intake-review` 等既有动态测试与供应链尽调能力，也不把静态候选冒充漏洞结论。4 个新 skill 已同步到 Suncrow 主仓 `skills/` 并推送（Suncrow commit `645a055e`），两侧 55 个目录 / 195 个文件逐文件 SHA-256 一致。

### 6.12 2026-12-24 Kubernetes 控制面、OAuth scope、API 网关与 UEFI Secure Boot 姿态评审（第十批）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/kubernetes-control-plane-review/` | 新 skill（归 `cloud` 类目） | `cloud-container-review` 只看托管 K8s 工作负载、`container-runtime-review` 只看宿主机运行时；API server 匿名认证 / 授权模式 / 静态 token / always-allow 路径 / 审计 / 准入 / 静态加密与 KMS、etcd TLS 与备份、kubelet 匿名认证 / 授权 / 只读端口 / 证书轮换、RBAC 高危绑定与通配、控制面证书到期与调度面监听此前没有专门评审落点 | `SKILL.md` + `references/control-plane-review-checklist.md`（`KCP-1..KCP-50`：范围与集群清单、API server 认证与授权、审计与准入、静态加密与 ServiceAccount、etcd、kubelet、RBAC、证书与调度面、暴露面与日志）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；厂商中立，适用于自建与托管 Kubernetes 控制面导出 |
| `skills/kubernetes-control-plane-review/scripts/check_k8s_control_plane_posture.py` + `tests/test_check_k8s_control_plane_posture.py` | 自研离线只读脚本与单测 | 控制面标志位、静态 Pod 参数与 RBAC 绑定分散在多个导出中，人工核对易漏；导出缺字段时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（`clusters` / `control_planes` / `k8s_clusters` / `kubernetes` / `records` / `instances` / `environments` 包装；`api_server.*` / `etcd.*` / `kubelet.*` / `scheduler.*` / `controller_manager.*` / `rbac.*` / `secrets.*` / `pki.*` 等嵌套字段），39 条规则：`KCP-API-ANONYMOUS-AUTH`、`KCP-API-AUTHZ-ALWAYS-ALLOW`、`KCP-API-STATIC-TOKEN-AUTH`、`KCP-API-INSECURE-PORT`、`KCP-API-PLAINTEXT-TRANSPORT`、`KCP-API-WEAK-TLS`、`KCP-API-CLIENT-CERT-MISSING`、`KCP-API-ALWAYS-ALLOW-PATHS`、`KCP-API-PROFILING-ENABLED`、`KCP-API-AUDIT-DISABLED`、`KCP-API-AUDIT-LEVEL-NONE`、`KCP-API-AUDIT-SINK-PUBLIC`、`KCP-API-ADMISSION-NODERESTRICTION`、`KCP-API-ADMISSION-PODSECURITY`、`KCP-API-ENCRYPTION-OFF`、`KCP-API-ENCRYPTION-WEAK`、`KCP-API-SERVICE-ACCOUNT-ISSUER`、`KCP-API-MAX-REQUEST-BYTES`、`KCP-API-PUBLIC-INTERNET`、`KCP-ETCD-CLIENT-TLS-OFF`、`KCP-ETCD-PEER-TLS-OFF`、`KCP-ETCD-ANONYMOUS-AUTH`、`KCP-ETCD-PUBLIC-EXPOSURE`、`KCP-ETCD-ENCRYPTION-OFF`、`KCP-ETCD-BACKUP-MISSING`、`KCP-ETCD-BACKUP-UNENCRYPTED`、`KCP-ETCD-BACKUP-OFFSITE-MISSING`、`KCP-ETCD-BACKUP-STALE`、`KCP-KUBELET-ANONYMOUS-AUTH`、`KCP-KUBELET-AUTHZ-ALWAYS-ALLOW`、`KCP-KUBELET-READONLY-PORT`、`KCP-KUBELET-CERT-ROTATION-OFF`、`KCP-RBAC-CLUSTER-ADMIN-BINDING`、`KCP-RBAC-WILDCARD`、`KCP-RBAC-NODERESTRICTION-OFF`、`KCP-SA-LONG-LIVED-TOKEN`、`KCP-PKI-CERT-EXPIRY-SOON`、`KCP-CONTROLPLANE-INSECURE-BIND`、`KCP-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；10 个单测 |
| `skills/oauth-scope-review/` | 新 skill（归 `identity` 类目） | `identity-sso-review` 从 IdP / 应用联邦视角看 OAuth 客户端与重定向 URI；OAuth 2.0 / OIDC 的 implicit / password 授权、redirect URI 精确匹配 / 通配 / 明文 / loopback、PKCE S256、token endpoint 认证与 client secret 存放 / 过期、access / refresh / ID token 生命周期、刷新轮换与重用检测、DPoP / mTLS 发送方约束、scope 通配 / 管理权限 / 最小化 / offline_access 同意 / 透传、动态注册、introspection / 端点 TLS / CORS 与审计没有专门落点 | `SKILL.md` + `references/oauth-scope-review-checklist.md`（`OAUTH-1..OAUTH-46`：范围与客户端清单、授权类型与重定向 URI、PKCE 与令牌端点认证、令牌生命周期与轮换、发送方约束、scope 治理、同意与动态注册、introspection / 端点 / CORS / 审计）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；厂商中立，适用于自建与托管授权服务器、OIDC 客户端与 IdP 导出 |
| `skills/oauth-scope-review/scripts/check_oauth_scope_posture.py` + `tests/test_check_oauth_scope_posture.py` | 自研离线只读脚本与单测 | 客户端注册、scope 目录与令牌策略字段多且命名各异，人工逐项核对易漏掉通配 scope、缺 PKCE、缺轮换与缺发送方约束；导出缺字段时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（`clients` / `records` / `oauth_clients` / `applications` / `apps` / `services` / `instances` 包装；`grants.*` / `redirect.*` / `pkce.*` / `tokens.*` / `scopes.*` / `client_registration.*` / `endpoints.*` / `audit.*` 等嵌套字段），34 条规则：`OAUTH-IMPLICIT-GRANT-ENABLED`、`OAUTH-PASSWORD-GRANT-ENABLED`、`OAUTH-CLIENT-CREDENTIALS-ADMIN-SCOPE`、`OAUTH-REDIRECT-WILDCARD`、`OAUTH-REDIRECT-INSECURE-SCHEME`、`OAUTH-REDIRECT-LOOPBACK-PRODUCTION`、`OAUTH-REDIRECT-OPEN-REDIRECT`、`OAUTH-PKCE-MISSING`、`OAUTH-PKCE-PLAIN-ALLOWED`、`OAUTH-TOKEN-AUTH-NONE`、`OAUTH-CLIENT-SECRET-PLAINTEXT`、`OAUTH-CLIENT-SECRET-NO-EXPIRY`、`OAUTH-ACCESS-TOKEN-LONG-LIVED`、`OAUTH-REFRESH-TOKEN-NO-ROTATION`、`OAUTH-REFRESH-REUSE-DETECTION-OFF`、`OAUTH-REFRESH-TOKEN-LONG-LIVED`、`OAUTH-ID-TOKEN-LONG-LIVED`、`OAUTH-NO-SENDER-CONSTRAINING`、`OAUTH-SCOPE-WILDCARD`、`OAUTH-ADMIN-SCOPE-REQUESTABLE`、`OAUTH-DEFAULT-SCOPE-BROAD`、`OAUTH-SCOPE-MINIMIZATION-OFF`、`OAUTH-OFFLINE-ACCESS-NO-CONSENT`、`OAUTH-CONSENT-DISABLED`、`OAUTH-DYNAMIC-SCOPE-PASSTHROUGH`、`OAUTH-DYNAMIC-CLIENT-REGISTRATION`、`OAUTH-CLIENT-SECRET-REQUIRED-OFF`、`OAUTH-INTROSPECTION-PUBLIC`、`OAUTH-ENDPOINT-TLS-OFF`、`OAUTH-CORS-WILDCARD`、`OAUTH-AUDIT-TOKEN-ISSUANCE-OFF`、`OAUTH-AUDIT-REFRESH-REUSE-OFF`、`OAUTH-AUDIT-CLIENT-CHANGES-OFF`、`OAUTH-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；11 个单测 |
| `skills/api-gateway-review/` | 新 skill（归 `api` 类目） | `api-security` 与 `web-edge-review` 分别覆盖后端 API 动态测试与反向代理 / CDN 缓存协议；API 网关 / 边缘网关自身的路由鉴权与 public 暴露、通配 HTTP 方法、默认拒绝、上游 TLS 与证书校验、超时 / 写方法重试 / body 检查、WAF 启用 / block 模式 / 托管规则 / paranoia / 绕过 / 生产 test-mode、管理 API、TLS / HSTS / 客户端证书转发、限流与大小上限、XFF 信任 / 身份头剥离 / CORS、JWT 校验、API key 进 query、上游 allowlist / Host 覆盖、敏感日志与调试端点没有专门落点 | `SKILL.md` + `references/api-gateway-review-checklist.md`（`GW-1..GW-50`：范围与网关清单、路由与默认策略、上游传输与超时重试、WAF 与 body 检查、管理 API、监听 TLS 与客户端证书、限流与大小上限、转发头与 CORS、JWT 与 API key、上游 allowlist 与 Host、日志与调试端点）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；厂商中立，适用于 Kong / Envoy / NGINX / APISIX / Traefik / 云 API Gateway 与 WAF 等导出 |
| `skills/api-gateway-review/scripts/check_api_gateway_posture.py` + `tests/test_check_api_gateway_posture.py` | 自研离线只读脚本与单测 | 路由级与全局策略分散在网关配置与 WAF 规则里，通配方法、上游明文 / 不校验证书、WAF 仅检测模式、XFF 任意信任等问题靠人工逐条核对成本高且易漏；导出缺字段时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（`gateways` / `records` / `instances` / `clusters` / `services` / `apis` / `environments` 包装；`routes` 列表与 `waf.*` / `upstream.*` / `tls.*` / `headers.*` / `limits.*` / `admin_api.*` / `logging.*` 等嵌套字段），45 条规则：`GW-ROUTE-AUTH-MISSING`、`GW-ROUTE-PUBLIC-SENSITIVE`、`GW-ROUTE-WILDCARD-METHODS`、`GW-DEFAULT-ALLOW`、`GW-ROUTE-UPSTREAM-TLS-OFF`、`GW-ROUTE-UPSTREAM-VERIFY-OFF`、`GW-ROUTE-NO-TIMEOUT`、`GW-ROUTE-RETRY-ON-WRITE`、`GW-ROUTE-BODY-INSPECTION-OFF`、`GW-WAF-DISABLED`、`GW-WAF-DETECT-ONLY`、`GW-WAF-NO-MANAGED-RULES`、`GW-WAF-LOW-PARANOIA`、`GW-WAF-BYPASS-PATHS`、`GW-WAF-TEST-MODE-PRODUCTION`、`GW-WAF-NO-BODY-INSPECTION`、`GW-ADMIN-API-PUBLIC`、`GW-ADMIN-API-NO-AUTH`、`GW-ADMIN-API-NOT-LOCAL`、`GW-TLS-MIN-WEAK`、`GW-TLS-REDIRECT-OFF`、`GW-HSTS-OFF`、`GW-CLIENT-CERT-FORWARDING-UNVERIFIED`、`GW-RATE-LIMIT-OFF`、`GW-RATE-LIMIT-PER-ROUTE-OFF`、`GW-MAX-BODY-UNBOUNDED`、`GW-MAX-HEADER-UNBOUNDED`、`GW-CONNECTION-LIMIT-UNBOUNDED`、`GW-XFF-TRUST-UNRESTRICTED`、`GW-IDENTITY-HEADER-INJECTION`、`GW-CORS-WILDCARD`、`GW-CORS-CREDENTIALS-WILDCARD`、`GW-JWT-AUDIENCE-UNCHECKED`、`GW-JWT-ISSUER-UNCHECKED`、`GW-JWT-EXPIRY-UNCHECKED`、`GW-JWT-ALG-UNSAFE`、`GW-API-KEY-IN-QUERY`、`GW-UPSTREAM-TLS-VERIFY-OFF`、`GW-UPSTREAM-SSRF-ALLOWLIST-OFF`、`GW-UPSTREAM-HOST-OVERRIDE`、`GW-LOGGING-SENSITIVE`、`GW-ACCESS-LOG-OFF`、`GW-DEBUG-ENDPOINTS`、`GW-METRICS-PUBLIC`、`GW-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；12 个单测 |
| `skills/uefi-secure-boot-review/` | 新 skill（归 `hardware` 类目） | `hardware-firmware-review` 做固件镜像静态评审；主机 / 机群的 Secure Boot 启用 / setup mode / 自定义模式、PK / KEK / db / dbx / MOK、unsigned / audit mode、USB / 网络 / 外部启动与启动顺序锁、固件管理员与启动密码、写保护 / 签名更新 / capsule / 回滚保护 / EOL / Intel ME 制造模式、TPM 存在 / 启用 / owned / 测量启动 / 清除 / 证明、DMA / Thunderbolt / SMRAM / SPI 保护与监控没有专门姿态评审落点 | `SKILL.md` + `references/uefi-secure-boot-review-checklist.md`（`UEFI-1..UEFI-48`：范围与主机清单、Secure Boot 模式与密钥库、启动设备与顺序、固件凭据与更新、平台安全（ME / TPM / DMA / SPI）、监控与告警）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；厂商中立，适用于 PC / 服务器机群与 UEFI 固件清单导出 |
| `skills/uefi-secure-boot-review/scripts/check_uefi_posture.py` + `tests/test_check_uefi_posture.py` | 自研离线只读脚本与单测 | Secure Boot 状态、密钥库、启动设备、固件更新策略与 TPM / DMA 保护字段跨多个工具与平台，人工核对易漏；导出缺字段时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（`hosts` / `records` / `endpoints` / `devices` / `assets` / `fleet` / `baselines` / `instances` 包装；`secure_boot.*` / `boot.*` / `firmware.*` / `tpm.*` / `hardening.*` / `monitoring.*` 等嵌套字段），37 条规则：`UEFI-SECUREBOOT-DISABLED`、`UEFI-SETUP-MODE`、`UEFI-CUSTOM-MODE-UNREVIEWED`、`UEFI-PK-NOT-OWNED`、`UEFI-KEK-MISSING`、`UEFI-DB-SIGNATURE-DB-MISSING`、`UEFI-DBX-MISSING`、`UEFI-DBX-STALE`、`UEFI-MOK-UNREVIEWED`、`UEFI-UNSIGNED-IMAGE-ALLOWED`、`UEFI-AUDIT-MODE`、`UEFI-USB-BOOT-ENABLED`、`UEFI-NETWORK-BOOT-ENABLED`、`UEFI-EXTERNAL-BOOT-ENABLED`、`UEFI-BOOT-ORDER-UNLOCKED`、`UEFI-BIOS-PASSWORD-MISSING`、`UEFI-BOOT-PASSWORD-MISSING`、`UEFI-FIRMWARE-WRITE-PROTECT-OFF`、`UEFI-SIGNED-UPDATES-REQUIRED-OFF`、`UEFI-CAPSULE-UPDATES-OFF`、`UEFI-ROLLBACK-PROTECTION-OFF`、`UEFI-FIRMWARE-EOL`、`UEFI-ME-MANUFACTURING-MODE`、`UEFI-TPM-MISSING`、`UEFI-TPM-DISABLED`、`UEFI-TPM-UNOWNED`、`UEFI-MEASURED-BOOT-OFF`、`UEFI-TPM-CLEAR-ALLOWED`、`UEFI-DMA-PROTECTION-OFF`、`UEFI-THUNDERBOLT-SECURITY-OPEN`、`UEFI-SMRAM-UNLOCKED`、`UEFI-SPI-WRITE-PROTECT-OFF`、`UEFI-BOOT-INTEGRITY-MONITORING-OFF`、`UEFI-FIRMWARE-INVENTORY-OFF`、`UEFI-SECUREBOOT-VIOLATION-ALERTS-OFF`、`UEFI-TPM-ATTESTATION-OFF`、`UEFI-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；11 个单测 |

边界：四个 skill 都只做**离线只读**姿态评审；脚本只解析本地 JSON / JSONL 导出物，不访问网络、不修改输入。`kubernetes-control-plane-review` 不调用 Kubernetes API、不读取 Secret、不连接 etcd 或 kubelet、不执行 kubectl、不修改集群配置；`oauth-scope-review` 不发起登录 / 授权流程、不调用 introspection / revocation、不探测 redirect URI、不修改客户端注册；`api-gateway-review` 不发送流量、不调用网关管理 API、不探测 WAF 规则、不修改路由或策略；`uefi-secure-boot-review` 不读取或写入固件、不调用 TPM、不修改 UEFI 设置、不重启主机。不做口令猜测 / 爆破，不导出密钥、令牌或固件内容。缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全；`--fail-on info` 可把完整性当作门禁。选题方向参考 A 的 API / 云 / 身份 / 操作系统安全主题与 B 的 API gateway、OAuth / OIDC、Kubernetes RBAC、UEFI / TPM 主题，以及本仓与既有 skill 的边界缺口；正文、references 与脚本全部自写，未复制上游正文、脚本或 payload。本批未新增类目（仍为 20 个）。

验证：`python scripts/validate_skills.py` → 59 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 399 tests OK（32 校验器 + 16 serverless + 335 其余离线脚本 + 14 无线 + 2 快照完整性）；四个新脚本 `--list-rules` 分别输出 39 / 34 / 45 / 37 条规则；定向测试 44/44 通过（10 + 11 + 12 + 11）；四个新 skill 均通过 `quick_validate.py`；`git diff --check` 通过。脚本仅通过仓库夹具单测，**未在真实 Kubernetes 集群、真实 OAuth / OIDC 授权服务器或客户端、真实 API 网关 / WAF 或真实 UEFI 固件 / 主机上实跑**；输出是启发式候选，必须结合集群实际配置、IdP / 授权服务器元数据、网关实际路由与策略、主机固件与 TPM 状态人工确认。

能力边界：本批未删改任何既有方法论、检查表、规则严重度、脚本能力或 11 个 Suncrow 内置快照（30 个文件逐字节一致）；只新增隔离的控制面 / OAuth scope / API 网关 / UEFI 姿态评审与离线候选检查，不替代 `cloud-container-review`、`identity-sso-review`、`api-security`、`web-edge-review`、`hardware-firmware-review` 等既有评审能力，也不把静态候选冒充漏洞结论。4 个新 skill 已同步到 Suncrow 主仓 `skills/` 并推送（Suncrow commit `c36977fd`），两侧 59 个目录 / 211 个文件逐文件 SHA-256 一致。

### 6.13 2026-12-24 VPN 与远程接入、网络设备配置、服务网格与虚拟化平台姿态评审（第 11 批）

| 落点 | 类型 | 补的缺口 | 内容 |
|:---|:---|:---|:---|
| `skills/vpn-remote-access-review/` | 新 skill（归 `network` 类目） | `network-service-review` 只把 VPN 端口当作通用服务暴露项、`crypto-tls-review` 只看通用 TLS；VPN / 远程接入网关自身的隧道协议与加密参数、客户端隔离与 split tunnel、账号与 MFA、固件 / 客户端补丁此前没有专门评审落点 | `SKILL.md` + `references/vpn-remote-access-review-checklist.md`（`VPN-1..VPN-50`：范围与网关清单、暴露面与管理面、隧道协议与密码学、客户端与访问控制、认证与账号、补丁 / 客户端 / 审计、输出与交接）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；厂商中立，适用于 IPsec / IKEv2、SSL VPN、WireGuard、OpenVPN 等网关导出 |
| `skills/vpn-remote-access-review/scripts/check_vpn_posture.py` + `tests/test_check_vpn_posture.py` | 自研离线只读脚本与单测 | 网关暴露、认证与隧道密码学字段跨多个管理页面，人工核对易漏；导出缺字段时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（`gateways` / `records` / `vpn_gateways` / `vpn` / `devices` / `instances` / `firewalls` / `concentrators` 包装；`exposure.*` / `ike.*` / `ipsec.*` / `legacy.*` / `remote_access.*` / `auth.*` / `patches.*` / `audit.*` 等嵌套字段），46 条规则：`VPN-ADMIN-INTERFACE-PUBLIC`、`VPN-MANAGEMENT-INTERFACE-PUBLIC`、`VPN-ADMIN-NO-MFA`、`VPN-ADMIN-SOURCE-UNRESTRICTED`、`VPN-PORTAL-PLAINTEXT`、`VPN-TLS-WEAK`、`VPN-SELF-SIGNED-CERT`、`VPN-CERT-EXPIRY-SOON`、`VPN-LEGACY-PPTP-ENABLED`、`VPN-L2TP-NO-IPSEC`、`VPN-IKEV1-ENABLED`、`VPN-AGGRESSIVE-MODE`、`VPN-PSK-AUTH`、`VPN-DEFAULT-PSK`、`VPN-WEAK-IKE-CRYPTO`、`VPN-WEAK-DH-GROUP`、`VPN-NO-CERT-AUTH`、`VPN-IPSEC-NO-PFS`、`VPN-IPSEC-WEAK-CRYPTO`、`VPN-WIDE-TRAFFIC-SELECTOR`、`VPN-SSLVPN-TLS10`、`VPN-SPLIT-TUNNEL`、`VPN-CLIENT-ISOLATION-OFF`、`VPN-NO-DEVICE-POSTURE`、`VPN-NO-PER-USER-ACL`、`VPN-SESSION-TIMEOUT-MISSING`、`VPN-UNLIMITED-CONCURRENT-SESSIONS`、`VPN-NO-DNS-LEAK-PROTECTION`、`VPN-ALWAYS-ON-OFF`、`VPN-MFA-MISSING`、`VPN-LOCAL-ACCOUNTS-ENABLED`、`VPN-DEFAULT-ACCOUNTS`、`VPN-NO-LOCKOUT`、`VPN-WEAK-PASSWORD-POLICY`、`VPN-NO-CERT-REVOCATION`、`VPN-NO-SSO`、`VPN-FIRMWARE-EOL`、`VPN-FIRMWARE-STALE`、`VPN-KNOWN-VULNERABLE-BUILD`、`VPN-CLIENT-AUTO-UPDATE-OFF`、`VPN-CLIENT-EOL`、`VPN-AUTH-LOGGING-OFF`、`VPN-ADMIN-LOGGING-OFF`、`VPN-LOG-NOT-FORWARDED`、`VPN-SESSION-LOGGING-OFF`、`VPN-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；11 个单测 |
| `skills/network-device-config-review/` | 新 skill（归 `network` 类目） | 路由器 / 交换机 / 防火墙的设备配置基线（管理面 telnet / HTTP / SSHv1 / VTY ACL、AAA 与口令存储、路由协议认证、二层防护、SNMP、日志、CoPP、配置备份、固件）原先没有专门评审落点，`network-service-review` 只看服务暴露 | `SKILL.md` + `references/network-device-config-review-checklist.md`（`ND-1..ND-52`：范围与设备清单、管理面、认证与口令、路由协议、二层防护、管理服务、日志与审计、控制面与固件、输出与交接）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；厂商中立，适用于 Cisco / Juniper / 华为 / H3C / Arista 等设备配置导出 |
| `skills/network-device-config-review/scripts/check_network_device_config.py` + `tests/test_check_network_device_config.py` | 自研离线只读脚本与单测 | 设备配置项多且厂商命名各异，明文管理、弱/默认凭据、无路由认证、SNMPv2c、端口组过宽等问题人工逐条核对成本高且易漏；导出缺字段时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（`devices` / `records` / `network_devices` / `switches` / `routers` / `firewalls` / `instances` / `assets` 包装；`management.*` / `auth.*` / `routing.*` / `switching.*` / `services.*` / `logging.*` / `control_plane.*` / `firmware.*` 等嵌套字段），52 条规则：`ND-TELNET-ENABLED`、`ND-HTTP-SERVER-ENABLED`、`ND-SSH-V1-ENABLED`、`ND-MANAGEMENT-PUBLIC`、`ND-VTY-NO-ACL`、`ND-VTY-TIMEOUT-MISSING`、`ND-AUX-PORT-ENABLED`、`ND-MGMT-TLS-WEAK`、`ND-USB-ENABLED`、`ND-PASSWORD-RECOVERY-ENABLED`、`ND-DEFAULT-CREDENTIALS`、`ND-NO-AAA`、`ND-AAA-FALLBACK-LOCAL`、`ND-WEAK-PASSWORD-STORAGE`、`ND-ENABLE-PASSWORD-CLEARTEXT`、`ND-ENABLE-SECRET-WEAK`、`ND-BROAD-PRIVILEGE`、`ND-NO-LOGIN-LOCKOUT`、`ND-NO-LOGIN-BANNER`、`ND-WEAK-LOCAL-PASSWORD-POLICY`、`ND-ROUTING-AUTH-MISSING`、`ND-ROUTING-PLAINTEXT-AUTH`、`ND-NO-ROUTE-FILTERS`、`ND-NO-MAX-PREFIX-LIMIT`、`ND-REDISTRIBUTION-UNFILTERED`、`ND-DHCP-SNOOPING-OFF`、`ND-DAI-OFF`、`ND-BPDU-GUARD-OFF`、`ND-ROOT-GUARD-OFF`、`ND-PORT-SECURITY-OFF`、`ND-UNUSED-PORTS-ACTIVE`、`ND-VLAN1-ACCESS`、`ND-NATIVE-VLAN-MISMATCH`、`ND-SNMP-V1V2`、`ND-SNMP-DEFAULT-COMMUNITY`、`ND-SNMP-READ-WRITE`、`ND-SNMP-NO-ACL`、`ND-CDP-EDGE-EXPOSED`、`ND-LLDP-EDGE-EXPOSED`、`ND-TFTP-SERVER-ENABLED`、`ND-FINGER-ENABLED`、`ND-NTP-NO-AUTH`、`ND-NTP-UNTRUSTED-SOURCE`、`ND-LOGGING-DISABLED`、`ND-LOG-NOT-REMOTE`、`ND-LOG-TIMESTAMPS-MISSING`、`ND-LOG-LEVEL-WEAK`、`ND-COPP-MISSING`、`ND-CONFIG-BACKUP-OFF`、`ND-FIRMWARE-EOL`、`ND-FIRMWARE-STALE`、`ND-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；10 个单测 |
| `skills/service-mesh-review/` | 新 skill（归 `cloud` 类目） | `kubernetes-control-plane-review` 只看集群控制面、`cloud-container-review` 只看工作负载、`api-gateway-review` 只看通用 API 网关；服务网格的东西向工作负载身份、mTLS 模式、授权策略、入口网关 TLS 与出网管控此前没有专门评审落点 | `SKILL.md` + `references/service-mesh-review-checklist.md`（`MESH-1..MESH-50`：范围与网格清单、控制面暴露与准入、工作负载身份、授权策略、入口网关、出网管控、流量韧性与遥测、输出与交接）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；厂商中立，适用于 Istio / Linkerd / Consul Connect / Envoy Gateway / App Mesh 等导出 |
| `skills/service-mesh-review/scripts/check_service_mesh.py` + `tests/test_check_service_mesh.py` | 自研离线只读脚本与单测 | mesh 级与 namespace 级策略、PeerAuthentication、AuthorizationPolicy、Gateway / egress 配置分散在多份清单里，mTLS 非 STRICT、默认放行、通配规则、ext_authz fail-open、Envoy admin 暴露等问题人工很难逐条核对；导出缺字段时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（`meshes` / `records` / `clusters` / `service_meshes` / `instances` / `environments` 包装；`control_plane.*` / `mtls.*` / `workload.*` / `authorization.*` / `gateway.*` / `egress.*` / `traffic.*` / `telemetry.*` 等嵌套字段），64 条规则：`MESH-CONTROL-PLANE-EOL`、`MESH-CONTROL-PLANE-STALE`、`MESH-CONTROL-PLANE-UNSUPPORTED`、`MESH-ADMIN-INTERFACE-PUBLIC`、`MESH-ADMIN-NO-MTLS`、`MESH-ADMIN-NO-AUTH`、`MESH-WEBHOOK-FAIL-OPEN`、`MESH-WEBHOOK-TIMEOUT-UNBOUNDED`、`MESH-RBAC-DISABLED`、`MESH-AUDIT-LOGGING-OFF`、`MESH-MTLS-NOT-STRICT`、`MESH-MTLS-PERMISSIVE-NAMESPACE`、`MESH-PEER-AUTH-MISSING`、`MESH-SDS-DISABLED`、`MESH-CERT-TTL-LONG`、`MESH-CERT-ROTATION-OFF`、`MESH-TRUST-DOMAIN-SHARED`、`MESH-SIDECAR-BYPASS`、`MESH-PLAINTEXT-WORKLOADS`、`MESH-HOST-NETWORK-ALLOWED`、`MESH-PRIVILEGED-ALLOWED`、`MESH-ROOT-ALLOWED`、`MESH-AUTOMOUNT-TOKEN`、`MESH-IMAGE-NOT-PINNED`、`MESH-CAPABILITIES-NOT-DROPPED`、`MESH-PROXY-DRIFT`、`MESH-AUTHZ-DEFAULT-ALLOW`、`MESH-AUTHZ-WILDCARD`、`MESH-RBAC-POLICY-OFF`、`MESH-JWT-AUTH-OFF`、`MESH-JWT-AUDIENCE-UNCHECKED`、`MESH-JWT-ISSUER-UNCHECKED`、`MESH-EXT-AUTHZ-OFF`、`MESH-EXT-AUTHZ-FAIL-OPEN`、`MESH-IDENTITY-HEADER-UNSANITIZED`、`MESH-LEGACY-ALLOW-ALL`、`MESH-GATEWAY-TLS-OFF`、`MESH-GATEWAY-TLS-WEAK`、`MESH-GATEWAY-NO-REDIRECT`、`MESH-GATEWAY-HOST-WILDCARD`、`MESH-GATEWAY-NO-WAF`、`MESH-GATEWAY-CERT-MANUAL`、`MESH-GATEWAY-CERT-EXPIRY-SOON`、`MESH-GATEWAY-DIRECT-POD`、`MESH-GATEWAY-ADMIN-PORT-PUBLIC`、`MESH-EGRESS-UNRESTRICTED`、`MESH-EGRESS-NO-GATEWAY`、`MESH-EGRESS-WILDCARD`、`MESH-EGRESS-NO-TLS-ORIGINATION`、`MESH-EGRESS-NO-AUDIT`、`MESH-NO-TIMEOUTS`、`MESH-UNBOUNDED-RETRIES`、`MESH-NO-RETRY-BUDGET`、`MESH-NO-OUTLIER-DETECTION`、`MESH-NO-CONNECTION-LIMITS`、`MESH-NO-CIRCUIT-BREAKER`、`MESH-ACCESS-LOGGING-OFF`、`MESH-METRICS-OFF`、`MESH-TRACING-OFF`、`MESH-SENSITIVE-HEADERS-LOGGED`、`MESH-ENVOY-ADMIN-EXPOSED`、`MESH-DEBUG-ENDPOINTS-ENABLED`、`MESH-TELEMETRY-SINK-UNAUTH`、`MESH-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（含逐规则触发覆盖与规则表一致性检查） |
| `skills/virtualization-platform-review/` | 新 skill（归 `cloud` 类目） | `cloud-container-review` / `container-runtime-review` 覆盖容器，`hardware-firmware-review` / `uefi-secure-boot-review` 覆盖固件与启动链；vSphere / ESXi、Hyper-V、Proxmox VE、KVM / libvirt 等虚拟机管理平台与 hypervisor 的管理面、权限、网络隔离、存储备份与 guest 集成隔离此前没有专门评审落点 | `SKILL.md` + `references/virtualization-platform-review-checklist.md`（`VIRT-1..VIRT-50`：范围与平台清单、版本与补丁、管理面暴露、身份 / 权限与 SSO、证书与会话、网络与二层隔离、存储 / 快照 / 备份、guest 集成隔离与运维韧性、输出与交接）+ `references/verification-and-remediation.md`（导出字段、证据分级、优先级、修复与回归模板）；厂商中立 |
| `skills/virtualization-platform-review/scripts/check_virtualization_platform.py` + `tests/test_check_virtualization_platform.py` | 自研离线只读脚本与单测 | lockdown mode、SSH / ESXi Shell、SSO / MFA、权限过宽、端口组安全策略、iSCSI / NFS / SMB、备份与 guest 隔离字段跨管理面与主机导出，人工逐项核对易漏；导出缺字段时容易把「未导出」误读为安全 | 解析本地 JSON / JSONL 姿态导出物（`platforms` / `records` / `hypervisors` / `clusters` / `vcenters` / `instances` / `environments` / `assets` 包装；`version.*` / `management.*` / `auth.*` / `tls.*` / `network.*` / `storage.*` / `guest.*` / `operations.*` / `monitoring.*` 等嵌套字段），62 条规则：`VIRT-HYPERVISOR-EOL`、`VIRT-HYPERVISOR-STALE`、`VIRT-HYPERVISOR-UNSUPPORTED`、`VIRT-ADMIN-INTERFACE-PUBLIC`、`VIRT-ADMIN-NO-MFA`、`VIRT-ADMIN-SOURCE-UNRESTRICTED`、`VIRT-SSH-ENABLED`、`VIRT-ESXI-SHELL-ENABLED`、`VIRT-LOCKDOWN-MODE-OFF`、`VIRT-DCUI-ACCESS-UNRESTRICTED`、`VIRT-HOST-CLIENT-PUBLIC`、`VIRT-API-PUBLIC`、`VIRT-SESSION-TIMEOUT-MISSING`、`VIRT-STALE-SESSIONS`、`VIRT-DEFAULT-ACCOUNTS-ENABLED`、`VIRT-LOCAL-ADMIN-ACCOUNTS-BROAD`、`VIRT-SSO-MISSING`、`VIRT-SSO-MFA-NOT-ENFORCED`、`VIRT-LOCAL-ESXI-ACCOUNTS`、`VIRT-NO-LOCKOUT`、`VIRT-WEAK-PASSWORD-POLICY`、`VIRT-SHARED-ADMIN-ACCOUNTS`、`VIRT-OVERPRIVILEGED-ROLE`、`VIRT-BROAD-VCENTER-PERMISSIONS`、`VIRT-SERVICE-ACCOUNT-TOO-WIDE`、`VIRT-TLS-WEAK`、`VIRT-CERT-INVALID`、`VIRT-SELF-SIGNED-CERT`、`VIRT-CERT-EXPIRY-SOON`、`VIRT-MGMT-NETWORK-SHARED`、`VIRT-STORAGE-NETWORK-SHARED`、`VIRT-VMOTION-NETWORK-SHARED`、`VIRT-NESTED-HV-EXPOSED`、`VIRT-VNC-CONSOLE-EXPOSED`、`VIRT-VM-CONSOLE-PUBLIC`、`VIRT-PORTGROUP-PROMISCUOUS`、`VIRT-PORTGROUP-MAC-CHANGES`、`VIRT-PORTGROUP-FORGED-TRANSMITS`、`VIRT-ISCSI-NO-AUTH`、`VIRT-NFS-UNRESTRICTED`、`VIRT-SMB-NO-SIGNING`、`VIRT-DATASTORE-UNENCRYPTED`、`VIRT-SNAPSHOT-STALE`、`VIRT-SNAPSHOT-CHAIN-DEEP`、`VIRT-BACKUP-DISABLED`、`VIRT-BACKUP-UNTESTED`、`VIRT-TOOLS-STALE`、`VIRT-CLIPBOARD-SHARED`、`VIRT-DRAGDROP-ENABLED`、`VIRT-SHARED-FOLDERS-ENABLED`、`VIRT-USB-PASSTHROUGH`、`VIRT-NESTED-VIRT-ENABLED`、`VIRT-HA-DISABLED`、`VIRT-HOST-ISOLATION-RESPONSE-MISSING`、`VIRT-CONFIG-BACKUP-OFF`、`VIRT-CONFIG-DRIFT`、`VIRT-PATCH-DRIFT`、`VIRT-SYSLOG-OFF`、`VIRT-NTP-UNSYNCED`、`VIRT-AUDIT-LOGGING-OFF`、`VIRT-LOG-RETENTION-SHORT`、`VIRT-INCOMPLETE-POSTURE`（缺核心字段时输出 `info` 并列出缺失项）；支持 `--json` / `--fail-on` / `--list-rules` 与退出码 `0/1/2`；8 个单测（含逐规则触发覆盖与规则表一致性检查） |

边界：四个 skill 都只做**离线只读**姿态评审；脚本只解析本地 JSON / JSONL 导出物，不访问网络、不修改输入。`vpn-remote-access-review` 不连接网关、不发起 IKE / IPsec / TLS 握手、不做用户枚举或口令尝试、不测试 split tunnel 或 DNS 泄露、不改隧道或账号配置；`network-device-config-review` 不连接设备、不执行 CLI、不登录、不枚举 SNMP community、不发路由协议报文、不改配置；`service-mesh-review` 不连接集群、不调用 Kubernetes 或网格 API、不探测 Envoy admin 端口、不读取工作负载证书、不向网格发送流量、不改任何策略；`virtualization-platform-review` 不连接 vCenter / ESXi / Hyper-V / Proxmox / KVM、不登录、不枚举权限、不打开控制台、不探测 VNC / API 端口、不改任何配置、不提供 guest 逃逸步骤。缺字段按 `*-INCOMPLETE-POSTURE` 标记，不把未导出当安全；`--fail-on info` 可把完整性当作门禁。选题来自本仓覆盖复盘与边界缺口（`vpn-remote-access-review`、`network-device-config-review`、`service-mesh-review`、`virtualization-platform-review` 均为 gap-driven 自有选题），概念上对照 NIST SP 800-77 / 800-113 / 800-204A / 800-125 与 Istio / Linkerd / Consul / Envoy、VMware / Microsoft / Proxmox / libvirt 官方文档；正文、references 与脚本全部自写，未复制上游正文、脚本或 payload。本批未新增类目（仍为 20 个）。

验证：`python scripts/validate_skills.py` → 63 skills / 0 error / 0 warning；`python -m unittest discover -s tests -p "test_*.py"` → 436 tests OK（32 校验器 + 16 serverless + 372 其余离线脚本 + 14 无线 + 2 快照完整性）；四个新脚本 `--list-rules` 分别输出 46 / 52 / 64 / 62 条规则；定向测试 37/37 通过（11 + 10 + 8 + 8）；四个新 skill 均通过 `quick_validate.py`；`git diff --check` 通过。脚本仅通过仓库夹具单测，**未在真实 VPN 网关、真实路由器 / 交换机 / 防火墙、真实服务网格集群或真实虚拟化平台上实跑**；输出是启发式候选，必须结合设备 / 网关实际配置、网格实际策略与 namespace 覆盖、平台角色继承与业务上下文人工确认。

能力边界：本批未删改任何既有方法论、检查表、规则严重度、脚本能力或 11 个 Suncrow 内置快照（30 个文件逐字节一致）；只新增隔离的 VPN / 网络设备 / 服务网格 / 虚拟化平台姿态评审与离线候选检查，不替代 `network-service-review`、`network-internal-review`、`crypto-tls-review`、`kubernetes-control-plane-review`、`cloud-container-review`、`container-runtime-review`、`api-gateway-review`、`hardware-firmware-review` 等既有评审能力，也不把静态候选冒充漏洞结论。4 个新 skill 已同步到 Suncrow 主仓 `skills/` 并推送（Suncrow commit `55455cd8`），两侧 63 个目录 / 227 个文件逐文件 SHA-256 一致；同步提交同时把 Suncrow `agent/deferred.go` 的 `skillIndexMax` 由 1200 提升到 2400 字节（63 个名字拼接共 1306 字节），已在 Kali 上通过 `gofmt -l` 与 `go test ./agent -run 'SkillIndex|DeferredSystem'`。

## 7. 候选 backlog（有价值、本轮未做）

| 候选 | 来源主题 | 为什么有价值 | 建议优先级 / 触发条件 |
|:---|:---|:---|:---|
| CSP / WAF 策略深度评审 | B：`performing-content-security-policy-bypass`；C：`web-modern-protocols.md` | `web-xss-review` 原先只覆盖浅层 CSP / 净化器检查 | ✅ 已落地（2026-12-23）：`web-xss-review/references/csp-and-waf-review.md`；仅做 CSP / WAF 覆盖评审，不含 payload 字典，动态确认仅限自有页面 / 授权 staging |
| 无线安全评审（Wi-Fi / BLE） | A：11 无线安全；B：无线渗透、Kismet、蓝牙评估 | 通用 OffSec 域原先空缺 | ✅ 已落地（2026-12-23）：`wireless-security-review`；被动优先的 Wi-Fi / BLE 姿态评审 + 离线 Wi-Fi / BLE 姿态检查，主动攻击与离线破解明确排除 |
| 数据库安全姿态评审 | A：`数据库安全评估-DatabaseAssessment.md`、`数据库安全与加密-DatabaseSecurityEncryption.md`；B：`implementing-pam-for-database-access` | 引擎级认证、角色、RLS、备份、审计、扩展与复制评审原先空缺 | ✅ 已落地（2026-12-23）：`database-security-review`（`database` 类目）；离线只读姿态检查（18 条规则）+ 9 个单测，不连库、不查询、不导出数据 |
| DNS 与域名安全姿态评审 | A：`DNS枚举-DNSEnumeration.md`、`子域名探测-SubdomainDiscovery.md`；B：`performing-dns-enumeration-and-zone-transfer`、`implementing-zero-trust-dns-with-nextdns`（仅选题） | 委派 / DNSSEC 链 / 权威与递归策略 / CAA / 悬空记录的姿态评审原先空缺 | ✅ 已落地（2026-12-23）：`dns-security-review`（`dns` 类目）；离线只读姿态检查（22 条规则）+ 12 个单测，不发 DNS 查询、不尝试区域传送、不改记录 |
| GraphQL schema / 配置安全姿态评审 | A：`GraphQL与微服务API安全-GraphQLMicroserviceAPISecurity.md`；B：`performing-graphql-security-assessment`、`performing-graphql-introspection-attack`、`performing-graphql-depth-limit-attack` | 通用 `api-security` 只有浅层 GraphQL 动态测试提示，缺 schema / 配置级授权、成本和订阅评审 | ✅ 已落地（2026-12-23）：`graphql-security-review`（`api` 类目）；离线只读姿态 / SDL 检查（29 条规则）+ 15 个单测，不发 GraphQL 请求、不调用 mutation / subscription、不改配置 |
| 后量子迁移、HSM / 密钥硬件评审 | B：`migrating-to-post-quantum-cryptography`、`configuring-hsm-for-key-storage` | `crypto-*` 原先未覆盖 | ✅ 已落地（2026-12-23）：`crypto-tls-review/references/pq-migration-review.md`、`crypto-secrets-review/references/hsm-key-hardware-review.md` |
| 主机基线加固评审（Linux / Windows / CIS 类） | A：27 操作系统安全、37 端点安全；B：CIS benchmark 加固、应用白名单 | 目前只有零散配置检查 | P3：偏防御，先确认 Suncrow 场景；否则维持 ⛔ |
| 零信任成熟度 / 架构评估 | A：36 零信任；B：ZTNA / SDP / BeyondCorp 系列 | 控制点已在 `identity-sso-review` / `network-internal-review` / `crypto-tls-review` | P3：更偏架构咨询，暂不新增 |
| Web3 / 智能合约安全 | A：20 区块链；B：以太坊 / Foundry 系列 | 与 Suncrow 场景较远 | P3：出现真实需求再评估 |
| LLM 红队工具评测（garak / pyrit / promptfoo 等） | B：`red-teaming-llms-with-garak`、`orchestrating-llm-attacks-with-pyrit`、`continuous-llm-red-teaming-with-promptfoo` | `llm-app-security-review` 原先只有方法论与测试矩阵 | ✅ 已落地（2026-12-23）：`llm-app-security-review/references/redteam-tooling-evaluation.md`（工具无关的评审维度与使用流程，不含安装命令；具体命令与版本以官方文档为准） |
| Electron 桌面应用安全姿态评审 | A：桌面 / 客户端安全主题；B：Electron 安全主题 | 桌面客户端 renderer 隔离、IPC、fuses、ASAR 与更新校验此前无落点 | ✅ 已落地（2026-12-23）：`electron-security-review`（`mobile` 类目）；离线只读姿态检查（31 条规则）+ 13 个单测，不启动应用、不执行代码、不改文件 |
| 浏览器扩展 manifest 安全评审 | A：浏览器 / 客户端扩展主题；B：浏览器扩展安全主题 | MV2 / MV3 权限、content script 注入世界、外部消息通道与 CSP 此前无落点 | ✅ 已落地（2026-12-23）：`browser-extension-review`（`mobile` 类目）；离线只读 manifest 检查（22 条规则）+ 12 个单测，不加载扩展、不运行脚本、不访问 URL |
| gRPC 服务安全姿态评审 | A：API 安全 / 微服务主题；B：gRPC 安全评估主题 | gRPC 传输、拦截器、stream 鉴权、资源上限与管理面暴露此前无系统检查表 | ✅ 已落地（2026-12-23）：`grpc-security-review`（`api` 类目）；离线只读姿态 / `.proto` 启发式检查（23 条规则）+ 12 个单测，不建 channel、不调 RPC |
| 消息中间件安全姿态评审 | A：消息队列 / 中间件主题；B：Kafka / RabbitMQ / 消息代理安全主题 | Kafka / RabbitMQ / Pulsar / NATS 的认证、授权、管理面、租户隔离与插件信任此前无落点 | ✅ 已落地（2026-12-23）：`message-broker-review`（新类目 `middleware`，第 20 个类目）；离线只读姿态检查（25 条规则）+ 12 个单测，不连 broker、不生产 / 消费消息 |
| WebSocket / 实时接口安全姿态评审 | 本仓缺口复盘；A：API 安全主题；B：WebSocket 安全评估主题 | WebSocket / Socket.IO / SSE 的握手 Origin、令牌放置、逐消息授权、频道 / 租户隔离、连接与消息上限此前无专门评审 | ✅ 已落地（2026-12-24）：`websocket-realtime-review`（`api` 类目）；离线只读姿态检查（31 条规则）+ 14 个单测，不建立连接、不发握手 / 消息 |
| 云网络暴露姿态评审 | A：云安全 / 网络安全主题；B：VPC / 云网络安全主题 | 安全组 / 防火墙入出站、默认网络、日志、对等 / Transit、私有端点、互联网负载均衡与 IMDS 此前无专门落点 | ✅ 已落地（2026-12-24）：`cloud-network-review`（`cloud` 类目）；离线只读姿态检查（28 条规则）+ 13 个单测，不调用云 API、不扫描端口、不发包 |
| 容器镜像仓库安全姿态评审 | A / B：容器与供应链安全主题 | 镜像仓库的匿名拉取 / 推送、RBAC、机器人账号、签名阻断、扫描门禁、不可变 tag、保留与审计此前无专门落点 | ✅ 已落地（2026-12-24）：`container-registry-review`（`supply-chain` 类目）；离线只读姿态检查（27 条规则）+ 14 个单测，不登录、不拉取 / 推送镜像、不调管理 API |
| 容器运行时 / daemon 安全姿态评审 | A / B：容器安全、宿主机加固主题 | Docker / Podman / containerd daemon 暴露与单容器特权、host namespace、capabilities、seccomp / AppArmor、挂载与资源上限此前无专门落点 | ✅ 已落地（2026-12-24）：`container-runtime-review`（`cloud` 类目）；离线只读姿态检查（31 条规则）+ 10 个单测，不连接 runtime socket、不启动 / exec 容器 |
| Kubernetes 控制面安全姿态评审 | A：云安全主题；B：Kubernetes RBAC / 集群安全主题 | API server 匿名认证 / 授权模式 / 审计 / 准入 / 静态加密、etcd TLS 与备份、kubelet 认证与只读端口、RBAC 高危绑定、控制面证书此前只有 `cloud-container-review` 覆盖工作负载 | ✅ 已落地（2026-12-24）：`kubernetes-control-plane-review`（`cloud` 类目）；离线只读姿态检查（39 条规则）+ 10 个单测，不调用 Kubernetes API、不读 Secret、不连 etcd / kubelet、不执行 kubectl |
| OAuth 2.0 / OIDC 客户端与 scope 安全姿态评审 | A：身份 / API 安全主题；B：OAuth / OIDC 安全评估主题 | implicit / password 授权、redirect URI、PKCE、令牌生命周期与刷新轮换、发送方约束、scope 治理与同意、动态注册此前只在 `identity-sso-review` 中浅层覆盖 | ✅ 已落地（2026-12-24）：`oauth-scope-review`（`identity` 类目）；离线只读姿态检查（34 条规则）+ 11 个单测，不发起登录流程、不调用 introspection / 撤销令牌、不探测 redirect URI |
| API 网关 / WAF 安全姿态评审 | A：API 安全 / Web 安全主题；B：API gateway / WAF 控制主题 | 路由鉴权与 public 暴露、上游 TLS 校验、WAF 模式与托管规则、管理 API、XFF 信任与身份头、JWT 校验、限流与大小上限此前无专门落点 | ✅ 已落地（2026-12-24）：`api-gateway-review`（`api` 类目）；离线只读姿态检查（45 条规则）+ 12 个单测，不发流量、不调用管理 API、不探测 WAF 规则 |
| UEFI Secure Boot / 固件启动链安全姿态评审 | A / B：固件、UEFI、TPM 主题 | Secure Boot 模式与密钥库、启动设备与顺序锁、固件密码 / 写保护 / 签名更新 / 回滚、TPM 与测量启动、DMA / SPI 保护此前只有固件镜像静态评审 | ✅ 已落地（2026-12-24）：`uefi-secure-boot-review`（`hardware` 类目）；离线只读姿态检查（37 条规则）+ 11 个单测，不读写固件、不调用 TPM、不改 UEFI 设置 |
| VPN 与远程接入网关安全姿态评审 | A / B：VPN、IPsec、远程接入主题 | VPN 隧道参数、客户端隔离、账号与 MFA、固件 / 客户端补丁此前只有 `network-service-review` 的端口暴露项 | ✅ 已落地（2026-12-24）：`vpn-remote-access-review`（`network` 类目）；离线只读姿态检查（46 条规则）+ 11 个单测，不连接网关、不发起握手、不枚举用户 |
| 网络设备配置基线姿态评审 | A / B：网络设备加固、路由器 / 交换机 / 防火墙配置主题 | 管理面明文服务、AAA、路由认证、二层防护、SNMP、日志与固件基线此前无专门落点 | ✅ 已落地（2026-12-24）：`network-device-config-review`（`network` 类目）；离线只读姿态检查（52 条规则）+ 10 个单测，不连接设备、不执行 CLI、不改配置 |
| 服务网格安全姿态评审 | A / B：微服务、Kubernetes 与零信任主题 | 东西向 mTLS、授权策略、入口网关 TLS 与出网管控此前分散在 Kubernetes / 容器 / API 网关评审里 | ✅ 已落地（2026-12-24）：`service-mesh-review`（`cloud` 类目）；离线只读姿态检查（64 条规则）+ 8 个单测，不连接集群、不调用网格 API、不探测 Envoy admin |
| 虚拟化平台安全姿态评审 | A / B：虚拟化、Hypervisor 与主机加固主题 | 虚拟机管理平台与 hypervisor 的管理面、SSO / 权限、网络隔离、存储备份与 guest 集成隔离此前只有容器与固件评审 | ✅ 已落地（2026-12-24）：`virtualization-platform-review`（`cloud` 类目）；离线只读姿态检查（62 条规则）+ 8 个单测，不连接平台、不登录、不打开控制台、不提供逃逸步骤 |

## 8. 有意不做（与方案、`STRUCTURE.md` §3.3 一致）

- **武器化实操**：C2 / 红队基础设施、持久化、钓鱼基础设施、webshell、凭据 dump、主机提权 / 横向移动工具链、痕迹清除、内存破坏利用、
  公开 exploit 脚本。`edr-bypass-re` 是 Suncrow 主仓内置快照，原样保留，不据此扩张类目。
- **无具体场景的纯防御 / 合规百科**：SOC / SIEM / 检测工程、威胁狩猎、DFIR / 取证、零信任架构治理、GRC / 合规审计（GDPR、HIPAA、PCI、ISO 27001、SOC 2、
  NIST CSF / RMF）、端点加固与 EDR 部署、DLP、勒索软件防御、欺骗 / 蜜罐、安全演练与培训、物理安全。
- **产品安装 / 部署教程**：Okta、Sailpoint、Vault、CyberArk、Cloudflare、Prisma 等产品步骤；只把与厂商无关的方法论抽象进对应评审 skill。
- **上游正文 / 脚本搬运**：B 的 818 个 skill、C 的 48 个 references、A 的 195 篇清单均不复制；A 仅借选题、B 仅借 authoring 与校验思路、
  C 仅借方法论（许可明确前不复制任何正文）。

## 9. 维护规则

- 每季度按 [`UPSTREAM.md`](UPSTREAM.md) §5 复核三个上游的基线；上游出现新主题时，先在本文件补一行判定，再决定是否落地。
- 新增 skill 或改写 references 后，同步更新本文件 §3–§6 的对应行、`README.md` 的类目表与计数、`STRUCTURE.md`、校验器测试与各处计数。
- 判定变化（🟡 → ✅、🧊 → ✅、⛔ → 重新评估）要写清理由与日期；`COVERAGE.md` 不自动同步上游。
- 「上游数量」引用前先用基线 commit 重新核对；本文件的 818 / 195 / 48 均为 `docs/UPSTREAM.md` §2 记录的上游规模。
