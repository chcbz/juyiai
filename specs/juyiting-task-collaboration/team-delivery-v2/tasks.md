# 实施指令｜V2.2 服务器接续与原排程

<a id="server-handoff"></a>
## 服务器接续 · 2027-01-01（北京时间）

**从这里开始，不从旧排程重做。** 集成任务 `T22-JOIN`，服务器接续起点主仓 `72481fc6`，最新候选以本分支主仓 gitlink 为准。四仓独立分支 `feature/team22-int`。主仓 gitlink 与 [integration.yaml](integration.yaml) 的 `pinned_revisions` 固定 API `9c928df95`、Web `ee23509f`、Runtime `67c8fae`。`root_base_commit` 是设计基线，不是要检出的版本。2027-01-01 北京时间接续核对的四个远端 develop 与 `source_observations` 一致；接续前重新核对，不能以其替代候选。

### 1. 在新目录取得候选并核对

使用有四仓读取权限的账号；以下按 `.gitmodules` 使用 HTTPS。保留完整历史，不使用 `submodule update --remote`（配置指向 develop）。

```bash
set -eu
b=feature/team22-int
git clone --branch "$b" --recurse-submodules https://github.com/chcbz/juyiai.git juyiai-team22
cd juyiai-team22
git submodule status
for m in api web runtime; do
  test "$(git rev-parse "HEAD:$m")" = "$(git -C "$m" rev-parse HEAD)"
done
s=specs/juyiting-task-collaboration/team-delivery-v2
python3 -B "$s/verify.py"
./sddw check-docs --all-docs
python3 -B ops/orchestration/jyt_regression_close.py --case JYT-ASSIGN-01
```

`verify.py` 需要 PyYAML、jsonschema，只检查方案、任务图、链接和版本；最后一条只输出回归计划。子模块默认 detached HEAD。要改哪个组件，先在该组件用 `git fetch origin feature/team22-int`，确认 `FETCH_HEAD` 仍等于主仓固定的提交，再 `git switch -c feature/team22-int --track origin/feature/team22-int`（新克隆）。若已有分支或版本前移，先核差异，不强制重置。组件先提交推送，主仓再更新 gitlink、集成固定版本与验证记录。台账用既有编排器，不手改。原三席是设计估算；接续按当前根及组件 AGENTS 执行，串行写入、独立只读评审；本专题子 Agent 按 `docs/implementation/MODEL_ROUTING.yaml` 使用 `gpt-6.3-astra`，核实实际模型，不静默降级。Gradle 必须通过编排器持 `/tmp/cyf-gradle.lock`。

### 2. 第一轮先复现新单，不替换成预置单

1. 先看 [专项证据和未完成批次](verification.md)。本机 `cyf-team22/checks/`、`evidence/`、临时 MySQL、工具链、JAR、Web dist 和账号均不随 Git 交付。服务器须按仓库规范从固定版本构建，记录实际制品 SHA，准备独立仅回环 MySQL 8、Redis、合成账号、测试钱包、离线执行器和浏览器，禁止复用共享数据。生产、共享站、真实收费及付费模型都不在本轮范围内。
2. 用 `api/starter/src/main/resources/application-grey.properties` 的 `grey` 配置，明确 `CYF_BUSINESS_TENANT_ID`、`CYF_BUSINESS_CLIENT_ID`、隔离存储根和资料限额。仅隔离实例启用 `cyf.grey.ordinary-tasks.enabled=true`。独立报价另需 `cyf.grey.ordinary-tasks.quotes-enabled=true`、`economy.preview.enabled=true`、精确的测试租户与客户端 `allowed-scopes`，保持 `economy.preview.test-issuance-enabled=false`。对临时库分别执行[建单预检](grey-creation-preflight.sql)、[候选、独立报价与团队预检](grey-preflight.sql)和[原包运行依赖预检](grey-runtime-preflight.sql)。用应用身份查可见性，任一有行先核对。第三份补查登录、审计、概览、后台调度、本领和报价注册列；不是迁移，也不代表整库就绪。旧 `pricing_profiles_json TEXT` 无法覆盖 1 MiB 成本报告，报告与摘要还须可置 NULL 以便撤回。隔离空库在 `agent-runtime-pricing-profiles-v1.sql` 之后核对同目录 `agent-runtime-cost-profiles-v1.sql`；仅按授权维护，不在启动时改库。先验证普通用户能经 PKCE 登录、上传两份不同的文本资料，再从办事页填写“读书会通知核对”，选初版、变更单各 v1，提交一次。记录 201/E0、服务端 taskId、版本 0、需求版 1、两条 INPUT、唯一回执，确认无执行授权和预占。不要写库补状态。
   **单人预占依赖**：独立空库在经济域基础表之后按顺序使用 `api/economy/jia-economy-mapper/src/main/resources/db/` 中的 `economy-task-quote-preparation-v1.sql`、`economy-task-quote-features-v2.sql`；按原方案核对 `economy-usage-capture.sql`。应用身份运行 `grey-preflight.sql`，准备表或解析视图不可见即停止；预检不证明视图定义正确，还须核实 `SQL SECURITY INVOKER`、版本及实际读取。不要对已有库盲目重放脚本、改用基础表替代解析视图或给应用加 DDL 权限。
3. 保留同一单和存储，只对已核实的测试单配置 `cyf.team.grey-task-ids`，不得照抄旧 ID 或开启任意任务。核对 `EsSecurityContextConfig`：还需 `cyf.team.native-isolated-enabled`、`economy.team.isolated-enabled`，政策名单 `cyf.team.grey-policy-agent-ids` 与供给开关独立。核对团队启用、供给审批、`notice:1`、测试费率、调度、原生能力和正式交付前提；仅配路由不代表有合格供给。固定租户的 `grey` 调度还须在这个私网实例内显式设置 `CYF_LOCAL_QUEUE_ENABLED=true`；仅设置 `cyf.task.scheduling.enabled=true` 会注册任务但不启动队列消费者。确认健康 `UP`，观察本分区 `agent.team-dispatch` 的 `next_fire_at` 持续推进；核后台失败和审计写入，不手动推进游标。再检查 `GET /agent/tasks/{id}/team/options`（`Team-Protocol: team-2`），发单人应能核对两份资料版本与摘要，提供者不可代读。另一个未列入名单的任务仍应被拒。
4. 发单人无自有 Agent，两个外部账号各有一名可接单 Agent。两位分别走本人安装、enroll、session、WS 注册，核对注册回执之后的能力索引与会话仍有效。`durable_session_ready` 的技能恢复还要查 `agent_command_delivery` 和 `agent_outbox_event`；缺表可能先发 ACK 再断开，不可仅以 ACK 或候选条数判在线。各自开启外部接单，离线执行器公布支持模板，再分别确认供给条款。普通 v6 与团队收件箱会同轮查询，须同时核 HTTP 状态和结果，不能只看团队命令发现。签约前在实际执行身份下验证`runtime/conf/codex-bridge/README.md` 的离线沙箱条件，`bwrap` 不可用时必须撤回模板，验证拒绝供给、无可签计划和零预占；取消退款另用具备履约条件的独立测试单。核验候选与手选、推荐预览，不限归属，未确认零授权零预占。以浏览器确认一次，两个独立执行各读其资料，有冲突回原议事裁决，合稿只读两卡与裁决，验收核对两件下载和一次测试结算。另单核取消、局部返工和[其余 28 项复验要求](release-gaps.md)。合成执行不能证明真实供给、真实并行收益或商业效果。

**普通推荐正例的供给预检（119、124、126 批）**：提供者本人在独立回环测试登录，分别核对 `GET /economy/capabilities`、`GET /agent/skill-products`、`GET /agent/{本人AgentId}/skills` 的业务响应；记录拒绝发生的层次。最小灰度三者都被固定分区路由拒绝。非零分区的技能安装命令、包下载和结果提交还有各自限制，仅开目录读取、种子或索引不能解决供给。不可改用租户 0、写库补安装/授权/回执或扩大路由。需原许可范围内可走通完整安装生命周期的独立环境；否则只验负例。通过后再在同一新单核对已审批的当前商品版本、本人有效权益及安装、启用状态、真实会话目录、可引用用途、索引节点调度与自然可见性。推荐不等于能力可定价：再单独核验规格绑定、已确认范围与批准基准；不匹配、默认价及实算分开记录。

27 批另用技能管理专属 MySQL 套件验证安装升级、外部候选及索引读取一致；不得将该套件的目录替身或测试分区用作原包供给。只有在当前注册通道及目录核实后才计入可用用途；停用时即使目录尚未更新也要撤下，单独撤回报价规格不应删除用途。

**原包索引对照**：在上述私网单元内，按固定 API 的 `agent/jia-agent-service/src/main/resources/elasticsearch/agent-capability-evidence-v1.json` 准备独立空 `agent_capability_evidence_v1` 及读写别名，灰度只连 `http://127.0.0.1:19200`，保持 `spring.ai.model.embedding=none`。队列阶段显式启用 `jia.agent.capability-index.enabled=true`，仅在隔离复测时缩短 `jia.agent.capability-index.repair-cron`。核对本分区 `agent.capability-sweep`（无指定节点）、`agent.capability-skills`（本节点）各自推进，观察声明、技能修复任务和自然可见文档，不强刷、不写假文档。用不同账号分别发相同短标题，核对本人和外部候选；空本领、没有公开技能时巡检正常也应为 `NO_MATCH / NOT_NEEDED`。不能据此断言有供给时检索成功。

**原包浏览器接续（135、137、139、143、146 批）**：按 [核验记录](verification.md) 采用测试专用回环配置；不能把已编入生产 OAuth 地址的包直接用于私网。沙箱 Chromium 走登录页及 PKCE，不填充会话。办事 → 提出需求 → 只填描述 → 开始办事，核对 `POST /agent/hall/drafts` 201 和同草稿 `submit` 202（非直接 POST 建单接口），再用回执中的任务号比对详情、候选、推荐和报价。单文本实测能手选两个外部人选、改选不重取价，仍无技能依据、仅 1 文兜底。139 批在两人在线时另用两份新上传的文本资料提交，核验固定 v1 和摘要；提交 202 后在工装丢弃回执，页面只查原、不重发，320/390 的资料和取消操作不再被密议入口遮挡。该新单不在团队名单内。143 批另起空库，已用同一浏览器新单走完两份上传、提交、原键查原、精确准入、原库重开、两名外部上线、重登后从最近事项进入并推荐分工预览；无沙箱时供给 409、预览不合格，零预占。146 批同一新单复验推荐（无偏好）和手选（两名不同外部人选）均无合格组合。144 批已复核构建机执行身份创建 namespace 被拒；先在获准且支持非特权隔离的执行环境完成就绪握手，不更改宿主安全策略。接续须用具备履约条件的提供者走同样路径，不能把名单准入、准备单或隔离 HTTP 集成结果当成浏览器签约。

**155 批浏览器复测**：API 33 批原 JAR 配 Web 31 批，发单人直接查看范围时服务端返回空选项而非读取失败，关闭不改版、不重取价。先核对有效的已发布规格，不能靠改写需求或补库模拟。163 批起，Web `ab6c56c6` 在原入口就地反馈空范围或读取失败，不弹空表单。

**35、162 批接续**：已核实单人兜底报价和双外部团队在服务层两种竞签顺序及回滚。原包预检在缺准备表和视图时分别阻断，结构完整后应用可读两条报价；仍无有效规格和合格团队，不将竞签套件当浏览器正例。37、38 批补齐分组实算后单人及团队的两种竞签顺序和回滚；复验需求改版、报价过期和已签查原。原包仍须用真实可用供给重走。168、169 批两位外部提供者均不能读取发单人的预览回执；169 批浏览器丢响应后查原一次恢复，未重复预览。下一步核对有合格供给时的新报价与旧回执，不能把无报价的 200 当作失效的 409。

**42、177 批接续**：`ordinaryOrderThirdPageExternalTeamSurvivesLookupAndSettlesOnce` 在独立集成环境使用真实候选 SQL、游标和报价权限批读，第三页双外部推荐至受控验收和测试分账通过。测试显式比较预算 50 与 130，未改站点策略。原包 177 批仍无合格供给，不能用集成身份、名单或报价替代真实供给。下一步在获准的非特权隔离环境核对技能安装、可执行声明及逐岗报价，再复验浏览器普通新单。

**46、183 批接续**：直接推荐不再因探索已知更差的组合耗尽预算，同质量仍完整比价。隔离 MySQL 八人双岗选中较低总价，预算不足的全员并列仍不报价。183 批原包普通新单外部人选随接单开关变化，仍缺有效技能及逐岗可执行供给，未签约。后续仍须原包验证真实资格和实算，不把搜索优化当作准入。

**44、178、179 批接续**：原包同一普通单，提供者本人关闭再开启接单，390 宽从无人重查恢复两名外部人选，320 宽再查不重复取价。仍是无依据和固定兜底。45、180 批修正同版重读丢资料摘要，原包复验 0→2→2→1→2 人，仅名单变化且非空时发起新批价，无需求修改。继续在原有权限内验证合格供给，不开通通用技能路由。

**41、174 批接续**：团队推荐在搜索预算内按游标继续读普通候选，先验资格和可报价，再按每岗最多八名自动筛选；手选、授权及替补范围未扩大。50→52 的分页、剔除离线和未定价人选、保留榜外点名均为受控测试。174 批原包两位外部在线但无合格供给，推荐和手选均未签。正例复跑需先确认执行隔离、技能和可用报价，再用真实分页核对第二页合格人选、点名、同键查原与签约。预算不足区分 `TEAM_LIMIT`，不把空供给归因于分页，也不调高额度掩盖。

**同单实算和团队切换（33、35 批）**：隔离 HTTP `indexedOrdinaryPricedTeam` 已覆盖普通新单初版预览、范围确认后重报、旧版拒绝、双外部推荐签约与验收分账。在浏览器正例复跑时，先核对可选范围和有效报价规格，再检查同一事项号、当前任务版/需求版及两份原件；重放签约和验收后都只能有一笔对应团队报价的扣款。不得复用测试安装、离线向量或以测试报价作为产品默认值。

### 3. 实现缺口与合并条件

- **同一需求完成推荐、报价和团队协作。** 普通新单候选、按版次推荐和单人报价已接通，报价另行开启；团队预览、确认与验收仍按精确名单、协议和主体隔离，不自动放行。新单的隔离 HTTP 验证见 [核验记录](verification.md)，不是 FULL 浏览器验收。双外部普通新单已用独立 ES 验证公开技能的词法命中、离线混合命中及下架后即时撤回，另有 1/108 人并发实测。API 原包已用 PKCE 验证同一普通新单从空供给到两名外部候选和单人兜底价（未安装公开技能，单人 `NO_MATCH`）。旧版在沙箱不可用时仍能签约、派发再退款；110 批新版已在提供者确认供给时拒绝，未占款。另在可运行离线执行器的 20 批 HTTP 集成环境复验推荐签约至验收、测试分账；接续要用同候选在浏览器重走登录、上传到验收，核验原包的供给和索引装配（21 批已用独立 Redis、MySQL 和 ES 验证常驻队列自动维护公开技能索引，原包仍须核对发布、安装、实际会话目录、索引开关与就绪情况），在实际供给与经批准的计量环境验证估价偏差（13 批已在同一新单联验安装授权 SQL、确认、推荐、组均价与停用；14 批复验下架后独立组队，均为隔离合成数据），缺依据、无价、不可用和空候选分别处理。继续沿用已有简短输入、按需补充与显式确认方案，不增加必填项或按样例硬配好汉、价格。日程、经济能力和事件的 403 分别核对，不批量放开。
- 按 `specs/juyiting-unified-experience/global-regression.md` 和同目录 `global-regression-cases.json` 对同一候选重新跑灰度，FULL 52 含 CORE 14；不得跨批累加或用 API 代替 UI。Web 23 批 671 项通过、六屏复验未选人报价恢复，另验证手选退出不换人（19 批曾验交付范围纠错）；26 批复验新单返回、取消确认等 671 项通过、Vue 警告 0。历史六项相关套件已覆盖，仍须核对原选择集、真实地图资源加载、交付规格名称及同版整站回归。31 批 Web 774 项通过，135、137、139、143、146 已跑通浏览器登录到普通新单专项，不是全量验收。商业化入口、账务、受信计量、政策与用户试点见 [商业化清单](commercial-readiness.md) 和 [验收](acceptance.md)。**未通过全量灰度前不合 develop，不发布。**

## 原三席排程（历史设计）

[机器排程](parallel-plan.yaml) · [合同](contract.md) · [验收矩阵](acceptance.md)。原排程用于对照，实际结果见[交付核验](verification.md)。产品按任务组队，通常推荐 **2–3 位好汉**，开发期间并行 **3 个 Writer**，两者不是同一组人或同一容量限制。

**V2.2 重新排程**：产品方向已确认，跨用户组队、动态人数、分账、授权招募与换人全部纳入工作包。原 13U 排程不再适用。下表按冻结契约后的三席估算，G0 按实测修正。

| 责任包 | 本次强制增量 |
|---|---|
| CORE / MONEY | 事项接单候选、逐槽签约、锁序及全单回滚；一次预占、含费报价与多受益人原子入账，受限余额不解禁 |
| UX / WEB | 发单人零自有好汉时直接展示可接单候选、三种模式、授权撤回、替补开关及报价明细，支持外部主责；标识处理方与成果流向；候选失效保留未变的选择，重新预览 |
| DISPATCH / NATIVE / BRIDGE | 按槽位解析真实执行身份，验证不同账号的原生隔离和撤权，不以主责凭据代领协办项 |
| CHAT / CLOSE / JOIN | 外部主责不将提供者账号拉入议事；跨用户全链、退改、取消、验收通过；不得仅用同账号替身结项 |
| SWAP / DISPATCH | 事务边界在 SWAP，调度只提供失败查原与重建依赖端口；已采纳贡献受保护、同价换人、变价另签 |

## G0｜先消除跨仓等待和环境冲突（主控组织，单一公共契约 Owner）

1. **授权与版本**。用户已授权在隔离专题分支并行开发与验证。保留原工作区；专题在独立 checkout 固定根基线与三仓版本，见 [integration.yaml](integration.yaml)。主控登记各包职责及变更，未放开生产、真实资金和计费执行。
2. **先测最大风险**。由获批 developer 用隔离库/合成资料验证：团队专用三项→精确选择 FINAL→验收读源、单人拒多项的红测；同库同事务签约与预算预占、双租约绑定、受控模型网关一次性消费、发单人无自有好汉、两名外部好汉分别属于不同用户时的隔离执行与授权转交可行性。必做新增红测：三人两槽、招募撤回竞签、换人旧授权迟到、第二收款行注错回滚、受限资金与受益人漂移。明确工作项、原生、资金、聊天各自事务边界；缺能力先补前置任务并重排，不能假定已经有网关。记录旧 Web 四项失败和告警的复现、已有单人成功路径及测试 selector。无真实供给则只做合成验证。
3. **冻结可编译接口 G0.1**。唯一契约 Owner 先交最薄接口包（包括跨用户目标集合与逐槽执行授权）：共用 DTO、作用域和状态枚举，按现有依赖方向放在各仓既有 API 模块。固定 `Preview/Confirm/Read/Control/Mandate/ProposeTeam/Replace`、`AuthorizeNode/Claim/Seal/Adopt/Rebase/Submit`、`Quote/Hold/Reserve/Consume/Reconcile/CaptureSplit/Release`、`EnsureThread/ReviewSource` 的签名、事务调用者、幂等和错误映射；严禁增加模块循环。锁 DDL/索引/迁移清单及唯一 Owner，覆盖 mapper 接口与 SQL、共享构建文件、执行外壳与证据文件。输出三仓同版的双方可跑金样（成功、越权、旧版、重复、未知、退改、封存、摘要字节向量）及仅测试可用的适配替身，缺提供者时生产路由关闭。此处不是三个 Writer 各自编 DTO。接口包合入干净共同基线后释放写席。合同变更暂停受影响消费方，单 Owner 升版，依赖方重跑。
4. **并发准入**。目标路由 v12：主控 1，源码 Writer 最多 3（`developer` 或唯一原型 `ux_designer`，均 `gpt-6.3-astra` High），按需 1 个只读支持（`gpt-6.3-astra`，本次实际派发 High，后者仅写授权临时证据），总计 ≤5、深度 1。重新派发并核实际模型、努力级别和权限；按新版用户指示另做只读复核，不用缓存模型或旧角色。核对所有其他在途任务后预留三个真实空席、三个 session 和三个物理隔离 checkout；每任务单 Owner、单分支、单 worktree，跨仓依赖只读固定快照，不嵌套派工。三个首发 Owner 全部确认就绪才一起放行。
5. **控制面**。只用目标 `docs/implementation/TASKS.yaml#runtime_ledger_json` 和 `python3 ops/orchestration/cyf_orchestrator.py`；主控按 `validate/status → preflight → claim → transition/fail` 逐个短锁操作，锁放开后 Owner 并行写。API/Web 分仓传 `preflight TASK_ID --cwd <仓根> --component api|web --baseline <固定引用>`；Runtime 另验根、状态、commit/tree 和工具，不假造参数。`claim` 使用真实 ID、agent、profile、commit/tree、next-action。`next` 不提供并行排程，preflight 的路径 UNKNOWN 不是放行。主控将 YAML 路径上限收窄为具体文件和新增文件清单，展开别名与真实路径，检查祖先目录、共享输出、符号链接和其他在途写者；未分配文件禁写。每次领用、加路径和合并前复查，冲突只告警协调，不清锁、不停他人进程。

## G1｜按就绪补位，不等整波完成

冻结后相对单位 U 仅表示预估工作量，不是日历天。表中区间左闭右开；Lane 是可复用容量而非永久身份。跨任务归还并重新核验席位。依赖以 YAML `needs` 为准，不以表中开始时间替代。每个 Owner 在自己的分支同时交定向红绿测试、自检、变更清单、证据与候选 commit/tree。首次默认只启用隔离 `notice:1`；推广模板即使实现也保持关闭。

| 槽 / 窗口 | 工单与主改动 | 交付给下一位的硬证据 |
|---|---|---|
| 1 · 0–6 | **CORE** Agent 域：动态图编译、推荐、授权招募及撤回、预览/确认/查原、运行投影、控制入口、唯一根锁、schema/映射、授权和资料旁路。只调用冻结的经济、调度和会话接口 | 双人三项和三人四项，回滚与单人竞争；旧入口拒团队，跨域零读取；移交可迁移数据库和版本快照 |
| 2 · 0–4 | **BRIDGE** Runtime：协商、独立目录/会话、租约、可信挂载、受限输出、调用去重及断线查原 | 用冻结 API 替身重放金样；旧 v6 不变，无绑定不运行，双目录不串读、断线不重发 |
| 3 · 0–3 | **UX** 只改现行 `index.html` 与 `prototype-spec.md`，含无合格人、单人、对照价、待决、断流、局部返工和取消 | 手机与桌面按任务走通、键盘焦点、原型版本和证据；未过不得开 WEB |
| 3 · 3–9 | **WEB** 原型通过后改 JuyiHall、BountyPanel、组合函数、进度与验收；冻结响应驱动，切号销毁、未知查原 | 同一套消费者测试先跑替身再跑真接口；单人不加步骤，显式人选，地图 `/agent/map`、名册 `POST /agent/roster` 分离，禁 `/agent/active` |
| 2 · 4–9 | **MONEY** Economy：逐槽报价、含费清单、多个经济账户原子结算及换人后的同价清单继承、调用额度、合稿保留、原账期核销和退款互斥 | 余额 10 两笔 6 至多一笔；验收/取消竞态、跨日未知、重复用量无重复损益 |
| 1 · 6–11 | **DISPATCH** Agent + task：当前图、槽位、到期恢复、双租约的工作项侧、采纳/问题/答案和物理换代 | 合成生产项交错提交、失联、封存恢复、失败集合重派；不经旧解锁；移交 FINAL 就绪与补交流程 |
| 2 · 9–14 | **NATIVE** API 独占 `PersonalWorkspaceExecutionServiceImpl`、原生 controller 与 DAO；接入 BRIDGE、MONEY，按已冻结工作项端口双重校验 | 双向契约回放、原生只 STAGED、二次调用阻断；真实工作项端口合入后补做双租约注错 |
| 3 · 13–16 | **CHAT** Chat：唯一主责、问题卡、原消息键退改、交付来源、原验收接线 | 不广播，旧答案失效，缺来源不能验收；使用冻结提交端口，JOIN 改用真实提供者 |
| 1 · 11–16 | **CLOSE** Agent：唯一 FINAL、工作项 DAO 专用过期 CAS、正式批次、取消、验收、核分配版和成员收尾。DISPATCH 仅调用冻结 DAO，不能另写它 | 封存后过期只补一次；撤销先赢不补；钱、成员、批次一致。CHAT 和 NATIVE 仅通过冻结接口协作 |
| 3 · 9–13 | **SWAP** 按冻结接口独占替换服务与接口，复用 CORE 的计划、授权和 MONEY 的分配端口 | 关闭先赢不切换；未知和已采纳不转付；原持有、代际、收益及主责线程一致 |
| 1 · 16–19 | **JOIN** 其余十项全部进入固定候选后，单开发者负责跨端集成测试，主控串行合并与回填；不授予跨仓任意修改权 | 去除测试替身，三仓同一金样和真实隔离环境通过，附失败注入、版本与脱敏证据；修复归原 Owner |

**效率核算**：十包合计 46U，外加 JOIN 3U；不含 G0、锁队列、返工和实测。依赖最长链 CORE→DISPATCH→CLOSE→JOIN 为 19U，三席示例也为 19U，故在这组假设下已达到依赖下界；不是实测加速承诺。优先保住这条链，其他席位按可用性和后继长度补位。若原型受阻，先取独立 MONEY 或已就绪 CHAT；禁止跨过原型或未验上游。14–16U 空席用于已有交付的测试修正或提前验证，不凭空增加改动；无合法就绪任务就释放。逐项记录实际编码、等待、验证、冲突和返工时间，首批结束按实测修排期。

各包依赖只要求已验收的上游提交，尚在开发的协作者一律通过 G0.1 的冻结接口对接。SWAP 与 DISPATCH、CLOSE，NATIVE 与 DISPATCH 均不得互改实现；JOIN 必须以真实提供者替换全部替身。验证顺序：双人跨用户链 → 三人两槽及分账 → 招募与换人竞态 → 扩展性和用户对照。分账、授权和换人分别有停新开关；停新不得把在办分账切回旧单人收费。

## G2｜合并、验证与交付

- 主控按依赖单队列集成已自检的固定提交；共享文件一次一人改。独立提交可先合，未齐全关闭功能。跨仓依赖向后兼容、单仓干净且分层检查通过，不从活动分支直接拷文件。签名变化或越界变更退回 Owner；同根因同输入失败两次停止盲试。并行修复仍需重新过路径门禁。
- 代码可以并写，**Gradle 不可并跑**。先审各模块 build.gradle，所有 Gradle 经受控编排、持 `/tmp/cyf-gradle.lock`，保持 validateLayering。浏览器单队列独立锁。按目标版政策使用获授权 SSH worker 测试与构建（必要单测、锁等待、构建、回传共用单候选 600 秒预算），不自动回退控制机或启用付费 Flow。Web 定向测试和 `npm run build`、Runtime 原生测试、API 事务/迁移/回归均须固定候选证据。构建被阻断明确上报，不压缩测试。
- 执行[验收](acceptance.md)，真实提交替换所有替身。主控最后核对候选 commit/tree、三仓 gitlink 与同版制品，再更改根指针和验收状态；不把观察值写成已验 pin。部署、付费和真实数据另授权。开发并行与产品并行各有独立证据，缺一不可。
