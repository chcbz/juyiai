<a id="closure-evidence"></a>
# 非推荐与报价范围的交付记录

[需求与判据](tasks.md#closure) · [钱包与成本合同](beta-wen-billing.md) · [技能职责](../juyiting-skill-execution/skill-economy-responsibility-separation.md)

历史验收：11月8日事项610验收和611取消分别核对过钱包；11月12日[调度验收](../task-scheduling/acceptance.md)记录了两套餐验证；11月13日[租约交接记录](../../docs/implementation/handoffs/RUNTIME-LEASE-SEPARATION-20261112.md)中“20:35 主线可交用户验收”记载了分批103项通过。历史数据不计入本轮隔离回归，未覆盖的真实用户扣款、解绑及交接不作线上通过声明。

## 2026-12-26 隔离回归

基线为集成仓 `fd117916`；API、Web、Runtime 候选以本提交的子模块指针为准。仅覆盖[清单](tasks.md#closure)中的 L1 功能，不评价推荐、报价、实际运营配置或供应商账单。测试金额为固定输入，不构成调价授权。

- **技能激活与重新启用**：在 Linux `umask 0002` 下，旧复制逻辑使技能子目录变成 `0775`，三个真实多文件技能包切换后均被校验器判为 `UNKNOWN`。改为在私有目录逐层创建 `0700` 目录，使用原受控文件读取和排他写入，标记与树摘要匹配后才能发布，保留切换后复核。此改动不重放历史命令；已存在的未知订单仍须按原身份核对，不能据此推定成功或退款。
- **用量与隔离**：原生回执夹具随现行 V6 执行合同更新；托管 TLS 夹具显式设置公有证书权限，不放宽私钥、CA 或目录校验。成本库从仅三张账表扩展至含采集与样本表，隔离测试核对允许的精确表名，不接受钱包或任务生命周期表混入。

### 隔离验证记录

| 范围 | 候选与入口 | 结果及边界 |
|---|---|---|
| 资金、成本 | API `df43fb370`，`economy:jia-economy-service:taskQuoteRegression`，私有 MySQL 8.0.21 | 钱包 HTTP 4、费用服务 16、事项资金 11 项通过，含并发防透支、验收取消竞争、事务回滚和迟到回执。原成本表数量断言失败已在同套重测；没有运行报价算法测试。 |
| 技能安装 | Runtime `c142556`，`conf/codex-bridge/test` 下 `skill-install-manager`、`skill-management-wire`、`skill-inventory` | 安装及协议 125 项通过；库存首次因本机 CLI 可组写被拒，使用仅所有者可写的私有副本后库存 6 项全过，含原生 `skills/list`。需要支持原子目录交换的文件系统。 |
| 成本回执 | 同一 Runtime 模块，`app-server-usage`、`chat-usage-delivery`、`native-usage-receipts`、`provider-usage-receipts`、`skill-execution-store`、`metered-request-capture` | 回执与执行存储 36 项、默认计量 31 项通过。另 12 项可选原生隔离探针在非 root 环境因测试 CA 所有者不可信被拒，默认套件跳过；不作为真实模型调用或供应商核销证据。 |
| 租约与技能接口 | API `4970daace`，`agent:jia-agent-service` 的 `managedHostingRegression`、`skillManagementContract` | 租约 11 个测试类 125 项、技能 HTTP 8 项通过。修正调度唤醒回调的目标节点参数后编译通过；本行不含真实 MySQL 续租。 |
| 事项、收尾、换主 | `managedHostingRegression`，MySQL 8.0.45，设置 `CYF_GSS_RUNTIME_TEST_SOURCE`、`CYF_GSS_NODE_BIN`、`CYF_GSS_INVENTORY_CODEX_BIN` | `AgentTaskBillingMySqlTransactionTest` 11 项、`HostingRentRenewalMySqlTest` 12 项通过。含事务回滚、执行中取消、15 天边界、慢任务不阻塞续租、托管新用户与自部署解绑。真实 Node 控制与主服务，执行器和外部凭据为替身。 |
| 技能交易与成本投影 | `skillManagementContract`，MySQL 8.0.45 | 安装、升级、拒绝与未知结果、重装及停机回执等 11 项，保留技能跨用户授权与升级 2 项，采集并发投影 1 项通过。同批追加的跨端用量测试有 2 项失败，按下述单独复测记录，不能把整批计为通过。 |
| 跨端用量 | `chat:jia-chat-service:nativeSkillResultRegression`，`-PownedMeteredRuntime` 指向本候选，筛选 `MeteredPeerMySqlTest` | MySQL 实际提交后丢响应、原生结果完整但不伪造账单、议事回执读回与会话轮换拒绝继承共 4 项复测通过。前两轮议事测试在 3 秒网络预算内未到达故障注入点；测试端改为前四份回执各自持久化后再注入丢响应，保留生产限时、原请求序列与账本唯一性断言。 |
| 托管隔离 | Runtime `c142556`，`conf/cyf-agent-runtime-v1/test` 下 `hosting-*`、`private-*-cleanup` | 140 项通过，1 项要求 root 的跨 UID/GID 套接字用例跳过。 |
| Web | `2a0f571d`，钱包、技能、租约相关 11 个测试文件与 `tests/hosting-rent-browser.mjs` | 206 项通过。Chromium 使用临时用户目录和 basic 密码存储，1440、390、320 三宽共 30 组检查通过，0 页面异常。实际组件、模拟 HTTP 和身份，不是生产交易。 |

发布验证由用户执行：确认实际部署的候选及开关、价格/额度/期限和运营责任人；在有相应权限的隔离主机复核原生隔离探针与跨 UID 套接字。真实扣款、解绑、数据迁移、生产发布未在本轮执行。未知成本不填零，不再从文钱包按 token 扣款。

## 历史原文

> 2026-11-08：内测文钱包固定报价闭环已上线并完成真实验收；当前范围及剩余计费证据边界见 `beta-wen-billing.md`。下文9月SILVER交付仅供历史取证。

# 银两交易、技能市场与托管租金 — 交付状态补充

## 2026-09-09 18:51 增量交付补充（优先于下方9月6日快照）

- V0经济实现已随API `97ae8ef12c0a0306a40a04017f44139e1ca27823` / tree `9ffcf29061c56eb8135f50c548a8373a0317155c` **实际部署**，包含已审已测6267全部差额与SSE修复。2026-09-09 18:23:21 COMMITTED；实际JAR SHA-256 `587a2ffd1d220cc60cee0cbd5a5163f26df68d490cd527189c922a71d9c688d6`，PID3910271，18:28交回监控。Main18:47独核实际制品/进程及25终态引用。
- 终态证据：`/var/tmp/cyf-jy-sse-runtime-prep-knuth-20260909-j0t31t3s/runtime-combined97ae8-final-receipt.json`，SHA-256 `baea77697f34ef77582440e13048305d89e3f7a65b234799e1d142f803e36a14`。单次通知邮件AUTH526失败另案处理，不能声称邮件送达，也不推翻部署成功。
- Web生产经济UI此前已发布；223981→e346仅两测试文件，生产制品无差额，不重复发布。客户端current关键四模块实际匹配isp-install a100a500，磁盘安装映射不代替真实技能安装/结果验收。
- 定向经济36方法真实PASS证据按原tree复用；W05/W06/W09/W11处于待业务验收，**整个功能不归档**。R01租金15+catalog4方法于18:48实际启动但尚无结论，R03隔离MySQL9初始化失败未闭环；原117PASS/32FAIL历史不得改写为新149PASS。
- 尚缺合法受控身份下的发银/钱包读回/报价显式认领/结算退款、六技能真实Agent安装ACK/结果与激活退款、完整租金业务等。未授权真实收费/生产DML，不把部署视为付费业务上线批准。生产完整SDD、PoP/Broker/KMS和后续范围未完成；`integration.yaml`及冻结合同/bundle保持不变。

## 2026-09-06 历史快照（下列未部署描述仅代表当时）

> 文档任务 SDD-ARCHIVE-20260906；截至 2026-09-06T09:21:00.295553+08:00。这是审计投影，不可用于 claim/调度。当前状态以唯一运行台账为准。

- 生命周期：`implementing_preview`。归档：未归档。
- 结论：V0 正在实施，W01/W02/W03/R00 已 accepted；余项依次处于实现、审查、验证或依赖/根因阻断。生产完整 SDD 与 V0 预览验收严格区分，未部署/未启用收费。
- 下一步：完成剩余 W04–W12 与 R01/R02，验收 R03/W13 后执行 W14 开发预览发布；原 9月8日目标不是交付承诺。

## 需求 / 设计同步

SILVER 独立于旧 point；整数 micro-silver、GROSS_INCLUSIVE、显式 Agent、托管/幂等/原子结算保留。租金仅 server，local 不收费；生产 PoP/Broker/KMS 等不能被 V0 验收替代。五份生产核心文档及 bundle.sha256、V0 合同均保持字节不变。

## 任务 / 验收映射

| 任务 | 截止时点记录 | commit / tree | 证据摘要与剩余动作（历史快照） |
| --- | --- | --- | --- |
| `ECO-V0-W01` | accepted | `未绑定` / `未绑定` | V0 preview contract frozen at specs/agent-economy-marketplace/v0-plan.md sha256=fafa497c307a48df94d81e00eb912053bc9ed58ca9fe66a11af78c3002a5d37f; frozen production bundle manifest remains c5c5a715d027c87e74617b07c0a2ee3cb33c9d71cd69db7f95b80775f74a735c. Proceed with W02. |
| `ECO-V0-W02` | accepted | `70ec1dfb1fb7` / `354f06b70be2` | Independent sol_reviewer 01a07051-2528-7c23-9a12-e64ea94365c6 ACCEPT P0/P1/P2=0/0/0 on 70ec1dfb/tree 354f06b7. No-DB 8ad6088f and MySQL c75ef1fc PASS; MySQL 11/0/0/0 including 100 requests; temporary users/databases zero. Promote W03 wallet/ledger/preview issuance implementation; no deployment yet. |
| `ECO-V0-W03` | accepted | `97df61a13616` / `1ec7d890b0dc` | W03 ACCEPT on97df61a1/tree1ec7d890: independent source0/0/0 plus34 tests PASS incl dev/grey/prod JWT chains; evidence538f3342. Unlock W04 and requested R01 paid rent. No deployment or live charging. |
| `ECO-V0-W04` | awaiting_verifier | `ea1eb579a532` / `fb32f4592b17` | R3 exactea1eb579/treefb32f459 independent sourceACCEPT0/0/0; prior source/provider exceptions resolved, historical matrices retained in W04 handoffs. Runtime gate pending. W05 owner now integrates corrected source parent in separate claim-r2 worktree; plan focused combined verification after its review, no duplicate full suite or deploy. |
| `ECO-V0-W05` | waiting_dependency | `fbee63956118` / `dcef936f4c8a` | OriginalW05owner nowW06 has expanded combinedsource scope for4fullreviewfindings in eco-v0-bounty-settlement; originalfbee6395 frozen/rejected. Await cleancombinedcandidate then separate W05/W06reviewpromotion. Preparedrun-w05-r2-nodb.shNOTGO; W09mustnotrepairsharedfunding concurrently. |
| `ECO-V0-W06` | implementing | `fbee63956118` / `dcef936f4c8a` | W06sourceowner continues isolatedsettlement plus4inheritedW05fullreview corrections perW05R3matrix, oneactivelease. Minimal sharedposting CAPTURE_COMPUTE/FEE/PAY_AGENT and partialcapture continuation ownedW06, coordinate W09primitive needs/paths. No runtime/source promotion; cleancombinedcandidate then independentreviews. |
| `ECO-V0-W07` | verifying | `d56e205c558f` / `0a6b87991f20` | Bounded d56e205c independentSOURCEACCEPT0/0/0 recorded; GO only run-w07-r3-lifecycle-nodb.sh six new mock lifecycle cases on exacttree0a6b8799. No MySQL GO: old wrapper unsafe, main preparing retention/session-zero cleanup gate. No repair/blindretry/processcontrol, preserve prior evidence scopes. |
| `ECO-V0-W08` | review | `086a9ddea30c` / `1426b81cccb0` | Independent W08 source review on086a9dde/tree1426b81c,14additive seed/package paths vs production-source-acceptedW07b4614bd. Exact6prices/admin/defaultoff/scope/deterministicZIP/digest/drift checks; noDB/runtime/seeding/repairs. Unblock W09 promotion source dependency without duplicate schema review. |
| `ECO-V0-W09` | claimed | `086a9ddea30c` / `1426b81cccb0` | Original rental critical owner handed offR01, now exclusive W09 source owner in NEW eco-v0-skill-purchase. Merge immutableR01aa81221b to preserve shared guards; implement exact-scope capabilities, durable Agent CAS, purchase/package/install-result/activation/refund with tests. Frozen W05 integration later; no runtime/DB/other-tree writes. |
| `ECO-V0-W10` | blocked_root_cause | `3b337d22ee4e` / `3302bf9f6bbb` | Stop second-failure loop; original installer owner bounded fixture mode correction and R01 managed-host staging integration in new tree after admission, independentreview then target retry. Reuse exact installer47PASS honestly. |
| `ECO-V0-W11` | waiting_dependency | `c6945cff137f` / `8a096b870bd5` | W11 source defects join W12-owned combined Web remediation packet WEB-R2 in new worktree; no second active lease for same Agent. Preserve original candidate. After combined clean corrected commit, independent review/test evidence promotes W11 and W12 separately; W12 owner includes minimal W11 integration paths. |
| `ECO-V0-W12` | source_review | `06875878bd21` / `b6f892934d96` | Clean R4 Web candidate06875878/treeb6f89293: explicit quote confirm/cancel and immutable claim receipt+canonical readback/retry fencing, static-only. Entire combined R2-R4 independent review and focused tests/build pending. Original combined worktree now immutable; no deployment. |
| `ECO-V0-W13` | blocked_dependency | `未绑定` / `未绑定` | Wait for accepted API/Web/Agent candidates plus requested hosting-rent R01/R02/R03 integration evidence, then run targeted combined verification and independent review. Rent scope is specs/agent-economy-marketplace/v0-hosting-rent.md; no automatic real charging before price/period configuration. |
| `ECO-V0-W14` | blocked_dependency | `未绑定` / `未绑定` | Wait for accepted candidates, then deploy development preview and smoke test. |
| `ECO-V0-R01` | source_review | `aa81221be06e` / `5d4d87fe8864` | R4 clean APIaa81221b/tree5d4d87fe and companion Agentaf40adbe/tree21aaef68 committed: concrete private readiness adapter and durable free reprovision. Full R3-R4 independent review/compile/runtime pending; packaging must add managed-host.mjs on integration. No sockets/services/rent activated. |
| `ECO-V0-R02` | source_review | `53e12c87c03b` / `9b4c58d40863` | Terra capacity recovered once; clean53e12c87 parentWebR406875878: explicit rent quote/confirmation, immutable receipts and canonical lease recovery, paid manual renewal/free reprovision, no server fallback. Static-only. Independent full corrected Web+rental review and focused tests/build pending; no deployment. |
| `ECO-V0-R03` | blocked_dependency | `未绑定` / `未绑定` | After R01/R02 accepted, run targeted rent API/MySQL/Web verification and independent review before combined W13/W14 preview delivery. |
| `ECO-V0-R00` | accepted | `6623e4c3eebb` / `9db6898cdf0f` | Admission-only R00 ACCEPT: independent source0/0/0 and88 tests PASS on6623e4c3/tree9db6898c; evidence d4e6ba49. Preserve local/no-charge behavior and closed server path. R01 full paid lease remains blocked on W03; no deployment. |

## 集成与未验证边界

未运行 `sddw pin`、未改变 root gitlinks 或本地 checkout。候选 SHA、源码审查、构建产物、生产激活分别记账；未勾选条目表示尚无逐项验收映射，不能据历史 checkbox 推翻较新的任务证据，也不能无依据批量打勾。

审计快照：`docs/implementation/archive/2026-09-06/execution-snapshot.json`；归档登记：`docs/implementation/archive/2026-09-06/release-records.json`。
