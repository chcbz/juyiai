# 2026-11-29 停止开发交接：未完成事项总表

> 用户决定交由其他人继续，本轮只整理交接，不再开发、合并或部署。**新报价算法尚未完成上线，不能验收为已交付。** 本节是交接时点的汇总；下方按时间追加的旧记录保留，但“待验证”等旧状态不能覆盖本节。详设正文见[shared-budget-detailed-design.md](shared-budget-detailed-design.md)，全文仍含历史评审与阶段状态，不得直接将其当成当前生产事实。

## 2026-11-30 整单观察与事前研究已接通（本轮事实，尚非功能完成）

- Runtime `a9195f8920bbdb41a197d8f9c0843d28bb95eb88` / tree `e14c75c096a68b6ef7fb71f31c61e686a0df44d4` 已经原锁/CAS、停止态一致备份及受控安装，六通道实际ready；1057测试通过、10既有跳过、0失败，构建回传238.005秒。包SHA `e28291b82742e4e14dc6b6b87e98ee005e9837dda139554d1dd96132b01925df`，安装1306.147秒另计。API仍`2d6a3e6`，Web仍`3905e3f`；不以健康代替业务验收。
- TRAIN06/07/08自有事项#824/#825/#826均真实文件验收、一次1文结算、整单CLOSED且所有capture COMPLETE，原CLI三份review与observation导出成功。#825修订的四个成员成本全部保留，其他两单各两成员；没有剔除失败初稿成本。#824原ACK与异步关联分开核验，最终projection62完成；原wire实际31份而非此前误记33份，封闭原件未改、ACK未删。#821/#822不重放；#823仍排除TRAIN。
- 首次价本导出发现原循环依赖：未注册组的域无book_epoch，但注册发布需先完成研究。API修复`15220bb`及测试修订后的固定候选`9e8f023e79d77c59a2ec8f9bece1bfa5f77e093a` / tree `ca1d533785518d60c06bee43ead8ddea86f58bc6`允许只读未发布参考价本，provenance真实记录null epoch，不创建domain/组/批准。指定worker第二批160项通过、0失败/跳过，分层/fresh JAR及回传127.078秒，JAR SHA `faaf7ddb720f8af4fe65a286e9850f63a99c57f9ae540c6ca3aa7db785512c0f`。第一批159通过/1失败保留：测试误把原费率删除触发器推进epoch归因给只读导出；纠正断言而非关闭触发器。
- 使用该已验证维护JAR实际导出`study-reference-first-02`成功：价本`795f3b24d533c57bba455270172a156f65400ee2817acb1c14f0992083b575f6`，provenance`23109bf3fd857af6894dc840d2aba6b6108858b28bed48d37be5b234671f9755`。原Stale失败保留。只是维护进程使用新制品，线上API服务仍2d6，未把它说成已重启发布。
- 独立HOLDOUT04/05自有#827/#828在全部TRAIN观察导出之后才创建、确认范围和登记；只读证明forecast前没有charge/sample/capture/native执行。原离线命令冻结计划`6c862c67c4d9acdb092d9353a9c4da2946b8721eab2cd3c96e719dffbca8b70c`与事前forecast`4c440e62569560196c6e436020c22af1a944daedb0cfda0ae55975f39b995352`，两单预测各6文。#827已真实文件验收并一次结算/闭包；#828首次取价QUOTE_STALE、未承办/未收费，按新鲜UI读回重试。尚无两单完整比较结果，不批准/登记发布或宣称误差达标。
- #823原503意图用同一key恢复准入后，原DELTA因缺私有history合法换为BOOTSTRAP，但计量适配器误拒绝任何replacement。Runtime修复`373d6bbafdf1d377fedd3049a8e3466000ade591`保留原inbox的未执行证明/身份核验/归档，替换dispatch使用独立capture，不继承旧费用或重放旧运行。worker1059通过、10既有跳过、0失败，回传232.203秒，包SHA `a0b07528ec5502a61027de4c92d5d0a46f2f5df459d74321bb47c3c7c691a089`。首次准备因未设Git提交身份拒绝脏源码、没有运行构建；真实第二批保留。新Runtime尚未部署，不中断HOLDOUT在途工作，不清理旧inbox或强改turn状态。
- 首轮两份HOLDOUT最终均真实COMPLETE/CLOSED、review及整单观察导出成功，forecast各6文未改。原比较报告`40f5489336d0ccde9dfbe2a11cc69d33e1a57f04dc3d7073692e5d958af95198`：实际合计0.087848241660元，绝对误差0.032151758340元，**WAPE36.5992053%超25%**、正成本P90 46.2645061%。因此明确失败，未生成批准/登记/发布。原TRAIN三单参考成本分别0.047640185586、0.064281553398、0.042125075730元，含修订的成本不删除；均值取整为6文导致本次高估。
- 第二轮事前计划`560755377f4b126dd82bf60a87c7d264d9b730c9caeda51fd05461d5d1e9533c`：完整保留全部原TRAIN及修订成本，固定新增两个TRAIN11/12，再用全新HOLDOUT13/14；原HOLDOUT04/05不转训练或重复作新版验证。阈值、组/规格、费率和均价算法均不改，旧失败保留，不以凑够成功样本掩盖误差。第二轮尚未出结果。
- 所有证据沿原任务`authorized-release-1130`，主线仍须第二轮HOLDOUT真实比较、批准后的均价发布、普通非兜底报价及一次结算。短TXT首组不推导材料/图片/替换成员全部验收；没有执行FULL。

## A. 代码在哪里、线上是什么

四仓远端特性分支均为 `codex/recommend-budget-review-20261128`，2026-11-29交接前已用 `git ls-remote` 核对。不要只检出develop；API/Runtime的最新实现尚未全部进入develop。本轮不替接手人合并新HEAD或部署。

| 仓库 | 本任务最新源码（完整commit） | 核对到的远端develop | 安装记录中的生产commit |
|---|---|---|---|
| API | `c138908030a2912b36601db96d94c3212e5184be` | `21895d7d669108ee51b7b519ac0ba4a1653ced21` | `763856667b8026c7add74bb681759d70b3ee28d4` |
| Runtime | `282283d23807fb0affc729fbfbc3942d7fe21a5c` | `dfe485c6fa1c18108f56d1a747b5edb334ded228` | `dfe485c6fa1c18108f56d1a747b5edb334ded228` |
| Web | `89810f4a5056113e9c786efe9bf617f35b7d862c` | 同左 | 同左 |
| 根文档 | 本交接提交的父版本为 `918f9b48b92a45c18c922dae679b99b5a4252a32` | `c92aa1f37ac5d3b8ed117df3e93f635e3c59d1ea` | 不适用 |

安装记录：`/home/isp/state/cyf-api-flow/record.json`、`/home/isp/state/cyf-web-flow/record.json`、`/home/isp/apps/cyf-agent-runtime-v1/release-records/current.json`。这些是版本记录，不是本次重新跑过健康/业务验收的证明。Runtime正确服务名为 `cyf-agent-runtime-v1@unified.service`。

当前任务源码目录：`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/{root,api,web,runtime}`；四仓在本交接写入前均干净。共享 `/home/isp/wsps/cyf` 及组件另有其他任务改动，不要reset/clean、覆盖或整体暂存。**任务区超过72小时无更新会自动退役，不是长期归档。以远端特性分支和本交接正文为长期入口；原日志/制品路径到期可能消失。** 接手时先核验存在性与摘要，不能复用已缺失的历史证据；需要时沿既有工具重建。

## B. 已做但尚未形成上线闭环

- API已有：已确认范围内部持久化/版本和授权；能力报价规格发布及安装绑定；成本配置/组匹配；固定报价/资金消费者；真实样本读取、研究导出、批准原件导入、策略选择与后台发布实现。**这些实现不代表真实生产数据/调用链已接通。**
- 最新API补齐：原Chat准入冻结独立议事策略、Chat拥有的可信原始来源适配、议事与原生执行异构配置归集。仍主要限首轮无材料bootstrap。
- Runtime已有：显式完整local多技能scope的一次联合配置测量；独立纯文本议事owner；测量、注册、实际执行、销毁引用同一owner；首轮/续轮原件采集及恢复不重放。未证明所有材料/付费工具组合可完整采样。
- 最新API验证批次 `cyf-rb-1123-discussion-lifecycle-api-03`：276项实际测试，0失败/错误，141.318秒，包含真实MySQL来源/准入测试、分层和fresh JAR；仅worker包，未部署。
- 最新Runtime验证批次 `cyf-rb-1123-cost-config-runtime-11`：1031项，1021通过、10跳过、0失败，209.223秒含证据。真实CLI+bwrap+本地TLS的已测量owner运行BOOTSTRAP与DELTA，每轮用量DRAINED；未测量负例仍SEALED_INCOMPLETE。**供应商响应是合成SSE，不能当真实付费样本或准确率。** 该包未部署。
- Runtime11源码tree `39a16a2c5626da0883994fd3e6582c289ec1f8d7`；测试证据归档SHA256 `20c0ab451eb18cf5843c5433287ff055fcca736604bb652d69e5e3d261aab3fe`。worker包 `/home/isp/state/cyf-local-build/cc11/package/runtime-code-1.3.118.tgz`，SHA256 `6217206e7994ea1c4ecfce9a0e39605106fec986c7c68e4664ee4255c079c8cc`；路径是否仍有效须复核。
- 普通页面曾跑通的1文是兜底，不是新算法实算证明；没有完整真实基准、独立精度报告或当前候选生产FULL通过证据。

## C. 剩余工作：不是每项都要重新开发

| ID | 性质 / 目前缺口 | 具体下一步与完成判据 |
|---|---|---|
| Q0 | **接入边界未定、缺真实消费者**：`confirmScope`只有声明/实现，`assignSponsoredForDeliberation`同样没有main调用方。现有requirements/current只读，requirements/edit只写正文/附件，维护CLI只导入/登记/选择/导出。 | 确定合法已澄清结果生产者并接入原事务。曾询问是否允许登录用户授权的结构化结果接口，**未收到同意，不是已批准方案**；也可按现合同接真实内部生产者。不得mock JWT、直接SQL补scope或把自由文本猜成确认。生产者/消费者端到端验证真实owner、版本、幂等、撤销及重确认。此项不是新增澄清UI。 |
| Q1 | **真实配置与初始化未完成**：源码支持不等于生产存在有效报价规格/绑定/成本profile/路由价本。此前报告profiles为空，最新owner尚未安装验证。 | 复用技能管理发布真实quoteSpecs、新版本与安装绑定；以真实主体配置测量明确可执行scope，经原注册链登记。核对路由、模型/工具资源、单位、计价方式和当前价本映射；验证配置/安装/规格变动后的修订与失效。不手填假测量、不枚举安装组合、不增加报价时Runtime RPC。 |
| Q2a | **完整计量生命周期仍有代码缺口**：API首轮无材料bootstrap可计量；后续DELTA、材料工具、替代dispatch未完整覆盖。Runtime单独DELTA测试通过不能代替API准入。 | 沿任务根锁与原Chat/outbox/member事务补足授权和来源。`reprepareUnexecutedContext`会将旧outbox置DEAD、创建replacement并替换turn snapshot；不能把旧capture身份套到新dispatch，不能漏成员或把未知费用当0。先设计原件保留/替代语义，再覆盖原派发、预执行拒绝、重试、恢复、并发与完整样本归集。材料/独立付费组合需真实完整来源；不能删text-only guard假装覆盖。 |
| Q2b | **真实整单样本未取得** | 在自有授权测试事项上使用Q0明确范围，真实运行议事、原生/工具执行、交付及复核；逐成员核对完整capture、实际配置、完整资源数量与终态。只采纳完整可比的整单观察；不能拿局部生图token、单技能用量或合成fixture当整单。历史自有事项799/802有局部用量，但没有完整有效capture，不得直接晋升基准。 |
| Q3 | **维护链有实现，真实登记/批准/发布未完成** | 沿原合法基准/付费准入收集真实case、manifest、sample、review、observation；复用SharedBudgetEnrollment导入/登记/选择、后台发布。核清sponsored入口的缺失消费者；使用付费路径也须实际授权与原钱包语义。先冻结策略/桶/minSupport、TRAIN/HOLDOUT计划，完成真实复核和批准原件，核对后台产生有效group/revision/head。不能伪造approval、把内容摘要当审批或自动降门槛。 |
| Q4 | **固定报价到结算真实联合验证未完成** | 验证选Agent前批量候选报价、不同Agent配置的价格、需求/附件变化后重算、确认价格冻结、过期/重试/重复验收不重复扣款、执行/交付/验收及账单对账。必须读取实际发布基准并证明来源；结果恰为1文也可实算，但不能按金额判断成功。不能把旧兜底流程当通过。 |
| Q5a | **精度/覆盖实测未完成** | 按详设§12冻结任务模板族/时间独立TRAIN与HOLDOUT，不能用留出调桶；真实执行并输出覆盖率、兜底原因/比例、成本误差和文价差额、分类低估率/亏损。沿WAPE≤25%、正成本P90相对误差≤50%；零成本单报绝对误差，域内留出兜底算覆盖失败。初始数据由执行方准备，不等用户积累；缺证据不得宣称算法准确。 |
| Q5b | **性能/容量实测未完成** | 非生产按详设矩阵：候选6/108、G=1/N、并发1/5/10、工作项M=1/3/10、历史H=100/10000，包含换价/后台重算交叠。记录首请求和至少30次热请求P50/P95/max、锁等待、SQL扫描/写入；热单候选P95≤500ms，多候选SLO尚未实测冻结。证明在线无模型/Runtime询价，局部128项批读上界不冒充整个请求查询数。 |
| R1 | **集成、部署尚未完成** | 比较特性分支与接手时develop，保留无关改动，解决真实冲突后固定候选；必要测试及制品在指定worker运行，按原事务安装并核对实际代码/配置/迁移/通道。已有数据库迁移不能从源码推断，安装前核查真实结构和原记录。不要照抄绑定旧候选的安装脚本常量。 |
| R2 | **生产FULL未完成** | 沿现有全局回归手册，对最终部署版本重新固定目录与前置，串行执行每项准备/操作/断言/收尾。旧52项检查点为19成功、1行为失败、32缺证据，不是最终候选通过。不得删项、改旧结果或用单元测试/健康检查替代。 |
| F1 | **已观察到的交付链问题，具体改动未定** | 原799/802动作产物仍需用户显式选父成果后正式提交。核清原动作完成→可提交成果关联的责任，补缺失关联/消费者并验证授权、父版本和幂等；不能把工具完成直接当用户验收，不写图片特判。 |
| F2 | **退出行为与责任规格冲突，未修复** | ENTRY-01失败：当前设备只清本地身份，再进保护页由OAuth服务器会话自动登录。账号设计§31/164明确本地清理，FULL要求退出后保护操作不可继续。先统一责任合同/期望再修，不能用revoke-all冒充当前设备退出，不借报价扩大认证重构；旧失败保持。 |
| F3 | **界面技术内容暴露待复核** | MATERIAL-11旧观察记录页面露出内部文件ID；返回/来源断言亦未完成。按用户“不展示无关技术描述”和Web规范复核并修复必要展示，不据缺证据推断整项产品都坏了。 |

## D. 关键实现入口（仓库内路径，接手后用实际checkout根解析）


**api**
- `agent/jia-agent-service/src/main/java/cn/jia/agent/service/impl/AgentTaskRequirementSnapshotServiceImpl.java`
- `agent/jia-agent-service/src/main/java/cn/jia/agent/security/AuthenticatedRequirementConfirmationActor.java`
- `agent/jia-agent-service/src/main/java/cn/jia/agent/service/impl/AgentTaskExecutionGrantServiceImpl.java`
- `agent/jia-agent-service/src/main/java/cn/jia/agent/skill/CapabilityQuoteSpecJson.java`
- `agent/jia-agent-api/src/main/java/cn/jia/agent/service/NativePricingProfiles.java`
- `agent/jia-agent-service/src/main/java/cn/jia/agent/security/RegisteredPricingProfiles.java`
- `chat/jia-chat-service/src/main/java/cn/jia/chat/service/ChatDeliberationService.java`
- `chat/jia-chat-service/src/main/java/cn/jia/chat/service/ChatTypedDiscussionAdmissionService.java`
- `chat/jia-chat-service/src/main/java/cn/jia/chat/service/usage/ChatUsageDispatchAuthority.java`
- `chat/jia-chat-service/src/main/java/cn/jia/chat/service/usage/ChatDiscussionCaptureOrigins.java`
- `agent/jia-agent-service/src/main/java/cn/jia/agent/service/usage/TaskDiscussionMembershipService.java`
- `agent/jia-agent-service/src/main/java/cn/jia/agent/service/usage/NativeCaptureProjection.java`
- `agent/jia-agent-service/src/main/java/cn/jia/agent/service/usage/NativeSampleResponseDecoder.java`
- `agent/jia-agent-service/src/main/java/cn/jia/agent/service/usage/DiscussionScopedSampleCapture.java`
- `economy/jia-economy-service/src/main/java/cn/jia/economy/service/impl/ConfirmedSampleEvidenceReader.java`
- `starter/src/main/java/cn/jia/maintenance/SharedBudgetEnrollment.java`
- `economy/jia-economy-service/src/main/java/cn/jia/economy/service/impl/DatabaseScopedGroupPolicies.java`

**runtime**
- `conf/codex-bridge/agent-client.mjs`
- `conf/codex-bridge/typed-inspection-profile.mjs`
- `conf/codex-bridge/native-skill-config.mjs`
- `conf/codex-bridge/native-execution.mjs`
- `conf/codex-bridge/cost-profile-report.mjs`
- `conf/codex-bridge/metered-request-capture.mjs`
- `conf/codex-bridge/metered-capture-closure.mjs`

**web**
- `src/composables/useAccountSecuritySession.js`
- `src/stores/api.js`

## E. 算法与范围约束：不要交接后重新走偏

- 已澄清范围→能力版本/成本维度分桶→完整scope与Agent实际兼容配置归组→同一当前价本对每个完整历史事项逐项重价→整单成本算术平均→乘100后仅一次向上取整为文。不是平均token再套非线性价、不是累加单技能价格、不是风险/利润系数。
- 报价在选择Agent之前批量返回；Agent上下文/工具/执行策略差异由提前登记的真实成本配置体现；在线不请求Runtime或模型。
- 不限定图片、不按“生图”等自然语言写特殊规则；生成/编辑只能消费明确范围和能力声明。价格兜底1文保流程不代表实算或精度通过。
- CLARIFY-01（模型交互补需求/澄清页面）明确延期，不应偷加进本次任务。用户没有同意最近提出的结构化确认HTTP；既有接口边界冲突应明确解决，不继续无限扩展研究工具。
- 不恢复已删除的评级/artifact机制，不增加新的受理暂停开关；不以报价维护关闭线上正常受理。推荐/报价之外的历史需求如需复核，查现行spec及真实源码，不能从本次报价测试推断推荐全链通过。
- 权限、任务绑定、资金幂等、事务、锁、原件完整性保留；不能为测试过关绕过真实用户确认、漏计成员或伪造批准。

## F. FULL未完成逐项清单（旧检查点，须对最终版本重跑）

来源：任务目录 `full-scoped-1128-01/case-results-1133.json`，catalog SHA256 `ec76d9193ad6033fa2e857d07f9d1b4260e61fe2e423ba95d5871da04175614a`。此处保存项目级缺口，避免临时目录退役后只剩“32项未测”的笼统说法。通过的19项也不自动继承给新部署。

| 用例 | 旧结果原因 | 特别发现 |
|---|---|---|
| JYT-ENTRY-01 | 行为不符 | 当前设备退出只清本地token；再入保护页仍经OAuth服务器会话自动登录。未调用全设备退出规避，已单独登记。 |
| JYT-ENTRY-03 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-ENTRY-06 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-TASK-04 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-ASSIGN-06 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-TALK-01 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-TALK-02 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-TALK-03 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-TALK-07 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-TALK-10 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-TALK-11 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-MATERIAL-05 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-MATERIAL-06 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-MATERIAL-07 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-MATERIAL-11 | 缺证据 | 自有资料起草后固定fileId/v1保留、无自动提交；页面暴露内部文件ID，返回/来源完整断言未完成。探针错用旧组件按钮/容器的原失败保留。 |
| JYT-SKILL-02 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-SKILL-03 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-SKILL-04 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-SKILL-06 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-SKILL-07 | 缺证据 | 未完成本项独立准备、步骤与收尾。图片专项不是本目录固定输入，不能换算通过。 |
| JYT-SKILL-08 | 缺证据 | 未完成本项独立准备、步骤与收尾。图片专项不是本目录固定输入，不能换算通过。 |
| JYT-SKILL-09 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-SKILL-10 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-DELIVERY-01 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-DELIVERY-03 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-DELIVERY-04 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-DELIVERY-08 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-ECON-05 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-ARCHIVE-01 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-ARCHIVE-04 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-ARCHIVE-07 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-HELP-04 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |
| JYT-RELIABILITY-02 | 缺证据 | 未完成本项独立准备、步骤与收尾。 |

## G. 接手顺序、验证与停止状态

1. 拉取上述四仓review分支；核对源码、已安装版本、工作区和临时证据是否仍存在。先读根AGENTS、统一文档入口、接口规范v1.4、技能责任边界及详设；不要先重新设计整套算法。
2. 先解决Q0真实结果接入，再成套闭合Q1→Q2→Q3；并行设计可以，生产业务/浏览器/重型构建仍按项目串行要求。Q2实际发现的问题按原责任层修，不能无限增加合成测试代替真实数据。
3. 完成真实基准与独立留出，Q4/Q5验证达到既定条件；同步处理明确的F1/F2/F3与FULL失败。任何范围调整/未覆盖域如实记录，不用小子集代替原目标。
4. 固定完整源码候选，在自有SSH worker `203.32.84.239` 沿原编排测试/构建。单次600秒限制，失败归因后新批次；不自动用付费Flow、不回退控制机重型构建、不清缓存。API先读build.gradle并走原串行Gradle入口；生产安装/业务回归另计。
5. 实际授权范围内受控安装，完成生产FULL与资金对账后才算上线。没有当前可证的总剩余工时；本表不把测试数量或历史构建耗时包装成完成时间承诺。

现有控制脚本：任务目录 `api-budget-stage-delivery.py`（verify-only能力）、`verify-runtime-cost-config.py`（当前已完成runtime11/cc11）；**再次执行前必须换新的批次/output并固定候选，不能覆盖旧证据**。它们是阶段脚本，长期入口仍为 `ops/orchestration/README.md` 和既有local_release/runtime_build，不另造runner。原Runtime11/API生命周期03结果为终态；本轮没有启动新构建、部署、数据库修改或服务重启。

失败记录须保留：API生命周期01在旧65文断言处失败（新普通未确认范围走1文），02身份fixture错标OPAQUE后修正为LEGACY_CANONICAL，03通过；没有证明旧端到端用例已经通过。不能把新独立源测试当旧失败闭合。更多原日志在任务批次目录，可能受72小时退役影响。

文档检查：本次 `git diff --check`通过；在任务root运行`./sddw check-docs --all-docs`退出1，主要因任务组件为root的兄弟目录、root内没有api/web/runtime入口而报告跨仓路径缺失，另有既有导航缺项。未伪称全量文档检查通过，也未为交接更改工作区布局；日志为任务目录`handoff-doc-check-20261129.log`。本交接新增详设链接已核对存在。

**本轮交接完成后停止执行。目标未达成，不标完成；后续执行与上线由新接手人推进。**

---

# 以下为原阶段记录（保留历史，不作为交接时点状态）

## 2026-11-29 原始议事来源与真实组合测量（开发验证，未上线）

- API `bb4f60cd4a`：原Chat准入冻结独立议事政策、可信原派发适配器、完整capture来源投影及整单读取；273实际测试0失败，132.143秒。维护上下文和G1问题已修复，失败批次保留。
- Runtime `df83855`：独立实际议事配置与PLAN测量；1010通过/10跳过，210.089秒。均已推review分支。
- Runtime `e9dfe23`：通过现有客户自有配置显式声明完整多安装scope，在真实执行适配器一次联合测量，非笛卡尔积、非单技能成本拼接。`cost-config-runtime-07`205.475秒通过，实际双安装CLI文件交付与PLAN一致断言通过；完整数量见该批test.log。真实供应商成本样本仍缺。
- 新候选API `151cf0afa2`/Runtime `aeccde9`：移除休眠rollout开关，只有在线实测能力+原注册独立政策才初次登记议事capture；待验证。没有放宽后续DELTA/附件/续办边界。
- 尚未完成：C2全部成员真实覆盖、实际计价配置和基准/独立留出、已确认需求结果报价联合验证、上线及FULL。普通入口暂存1文不算新算法验收；CLARIFY-01仍不夹带开发。

# 推荐与预算实施入口 — tasks

## 2026-11-28 20:48 C3观察导出与通用研究编码（主线仍未完成）

- `a359284380`新增真实scoped观察只读导出及现有维护入口装配：固定真实sample/revision、原件/终局/成员/完整资源数量，不制造scope/批准/用量。worker `cyf-rb-1123-scoped-export-02`156项实际通过，0失败，130.184秒含证据返回；未回传完整包、未部署。attempt01因误向固定工具快照ledger做transition，权威ledger仍旧源码，编译前拒绝；已修正权威ledger后另开02，保留01失败。
- `1b19db807e`在既有研究命令实现通用scoped-forecast/scoped-compare、完整资源键价本、TRAIN/HOLDOUT与family/时间/完整roster核对、整单均价及精确误差；指定worker `cyf-rb-1123-scoped-study-01`180项实际通过、0失败，含证据返回126.991秒。非图片/组合数据都是隔离合成fixture，不计生产实测。后续`21895d7d66`加入真实当前数据库价本导出及原路由解码复用，worker `cyf-rb-1123-scoped-reference-01`181项实际通过、0失败，130.227秒含证据返回；已fast-forward推送develop至`21895d7d66`，生产仍`76385666`，未安装。最终包SHA `197892329a79e29cd3ecf5bb54f63bdc3e87d583a8d391932bbee5119b9676a9`只在worker。导航仍有原两条退役历史路径缺失，不新造历史证据。
- 这些改动只补C3数据导出/研究工具，不解决C1真实组合登记、C2完整议事/异构计量或普通confirmed-scope生产者；没有新基准生产数据/组head，没有把全部1文兜底改称新算法成功。21:00主线交付条件仍未满足，不因工具进展宣称正常报价已上线。


## 2026-11-28 20:20 C3原件维护编码推进（非整体报价交付）

- 已在任务API工作区完成case/study/aggregate原件导入候选`9f24556807`；指定worker批次`cyf-rb-1123-original-import-03`124项实际执行测试通过，0失败，必要基线/分层/fresh JAR及回传共67.673秒。未部署、不用该批证明后续修改通过。
- 后续候选`9013dc0b4c`补赞助原件和已验证terminal/closure关联review导入；不创建批准、scope、执行或实测成本，不激活赞助、不更改报价。固定候选04在原worker完成128项实际测试，0失败，含回传83.608秒；JAR SHA `996ce5008632f5c5d67bb46553889b93ca8fb45364386c8e2999ed306e16fc86`，仍未部署；详设§8.2.5记录字段/事务/导入与真实事实的边界。
- 失败原记录保持：attempt01任务批次名不满足既有fixture前缀，0.186秒即拒绝；attempt02任务驱动误用了控制机tasks路径作为worker输出，worker根盘ENOSPC，同时旧fixture缺performance_schema/PROCESS权限造成三个既有策略锁测试失败。已保存93份非程序证据后仅移除该失败批次生成build目录（不碰源码、缓存、数据库和其他任务）；改回worker挂载数据盘state路径，并复用现有economy-cost-routes-mysql隔离fixture后attempt03通过。没有删除/改成通过任何旧结果。
- 仍未实现完整正常报价：C1真实组合登记、C2议事/异构全成本、C3真实样本与独立留出、普通confirmed-scope上游以及上线FULL未完成；不把新工具/合成输入/1文兜底算作算法交付。


## 2026-11-28 18:27 用户交付截止：北京时间21:00

- 用户要求当日21:00前能正常报价。按实际时间18:27核对，剩余约2小时32分；这是用户截止要求，不是已经证明可达的工期或交付事实。
- 验收固定：候选选择前返回有依据的固定报价；可追溯真实报价来源、输入/配置和基准；确认后金额不随内部成本变化；受控部署后实测报价与事项资金流程。价格数值为1文可能有效，但全部FIXED_FALLBACK不算新算法交付，合成成本也不算真实成本验证。
- 只推进C1/C2/C3报价主线，不以退出登录等外围修复、重复安装、输入生成或评审替代。身份/事务/计量完整性/版本一致性不因截止缩短而移除。
- 此刻源码再次确认普通入口存在独立缺口：`IndependentTaskQuotes`仅在confirmedScope非空时进入scoped分支；`confirmScope`目前只有服务定义与测试调用，生产消费者尚未接通。此前CLARIFY-01明确延期，因此“已澄清结果的算法可用”与“普通自由文本界面普遍非兜底”不能混称；24个自建需求不能直接充当已确认范围。该事实需纳入实际交付范围与风险，不到21:00才披露，也不得伪造用户确认来绕过。


## 2026-11-28 用户授权主动构造初始数据

- 用户明确“没数据就自己造数据”：主动构造测试需求与附件、通过实际基准执行积累成本，不等待有效用户历史。合成用量只能验证算法逻辑，不冒充真实供应商成本或生产精度证据。
- 已生成原任务`develop-release-20261125-124421/benchmark-inputs-1128/inputs.json`及24份需求、20份附件，覆盖摘要、改写、图片生成、图片编辑、表格分析、摘要→报告六类，各4档规模。附件大小与SHA逐一回读一致；这是输入完整性检查，不是业务测试通过。
- 当前全部NOT_RUN，measuredCost/measuredUsage均null，productionAdmission=false；未写生产数据库，未伪造已确认范围/配置/批准/研究/发布头。输入目录只是任务测试材料，不是新的产品JSON定价库。后续须绑定实际支持的规格和执行配置，复用既有准入/执行/采集链；C1/C2实现缺口不因有输入而消失，不将24个需求宣称24条有效成本样本。


## 2026-11-28 18:05 本轮安装后回归检查点（不关闭主线）

- 本轮独立目录 `full-maintenance-1128-02`：生产FULL固定52项，**18成功、34失败**。失败细分：**1项真实行为不符（ENTRY-01退出后OAuth自动重登）、33项尚缺本轮完整证据**，不是34个产品缺陷，也不是FULL全部执行完成。原失败及旧轮结果未改写；消息页首次缺适用前置的失败保留，纳入现有已承办待验收/终态只读事项后重新实测通过。
- 18项成功覆盖四入口、键盘弹层、地图/名册隔离、需求创建、文字费用闭环、需求修改/无变化保存、并发迟到409、首页投影、推荐默认选中/手选、资料上传/原字节下载/选择/不支持预览降级、技能目录/Agent详情、钱包文单位、书架阅读、消息分页定位、反馈取消/提交。具体ID及断言证据沿原`jyt_regression_close.py`渲染的本轮`REPORT.md`，不按脚本退出码单独算通过。
- #805/#806最终只读核账仍每单1授权/1预占/1首轮，分别CAPTURED/RELEASED、ESCROW为0。#807生图需求推荐HYBRID/READY，默认有“图片生成”依据的吴用，批量报价全部合法签名1文；仅验证选择，不声称本轮生图执行已完成。
- 健康复核：Runtime新PID3260327仍6通道ready；API一次原5秒探针显示NOT_READY，随后原健康接口HTTP200/UP耗时2.948秒、原kit再次HEALTH=UP/ARTIFACT_MATCH。保留首次异常，不修改探针门槛、不将其推定为持续故障或已完成性能验收。
- 生产只读再次确认：能力规格/技能规格绑定/费用路由/确认范围/基准case/scoped样本/研究/head均0；6份当前代次COST_PROFILES_V1均0条profile；新文字事项805/806各1执行成员但capture均空。因此C1/C2/C3剩余缺口未被本轮部署或1文闭环解决，不能宣称新估价算法完成。详设缺失的异构成员映射不得靠删除measurementSha/全成员完整性校验绕过。
- API/Runtime/Web任务源码工作区均干净，分别为76385666/dfe485c/89810f4；共享根仓库历史脏修改未覆盖，未整体暂存。证据与原件仍沿既有任务保留策略，不重造已退役历史FULL证明。

## 2026-11-28 17:40 已安装与本轮普通事项实测（完整估价仍未交付）

- API `763856667b8026c7add74bb681759d70b3ee28d4` 已按原LOCAL受控安装事务部署，JAR SHA `a5e2b0542f42bc172b5e9bbdc4b789214041fcda3f95f6fc732c2149eed202cd`，健康UP、制品MATCH。Runtime `dfe485c6fa1c18108f56d1a747b5edb334ded228` 已完成备份/安装，新PID3260327的6个通道已用新鲜健康文件核验就绪，原发布记录已转installed。Web仍为89810f4。没有增加受理暂停开关。
- 新独立批次 `full-maintenance-1128-02` 固定原FULL目录SHA与实际三端版本：普通文字#805从创建/推荐/候选签价/确认至交付预览/验收，CAPTURED 1文；独立文字#806确认后首轮完成，再取消，RELEASED退回1文。两单各自4笔账目、ESCROW净额0；原历史797/798等未重放。
- 本轮费用来源仍为FIXED_FALLBACK，不能将两条普通流程或安装成功当作C1真实组合登记、C2异构全成员成本闭包、C3真实基准初始化已完成。FULL正在按原脚本串行执行，未完成不报全量通过。
- 精确证据位于原任务 `develop-release-20261125-124421/api-maintenance-release-1128/`、`rt-instruction-1128-release/`、`full-maintenance-1128-02/`。安装/备份930.911秒不计入600秒构建上限；Runtime原测试/构建/证据回传213.226秒，实际包回传4.754秒。API原包首次回传失败保留，复用已验证字节basis的仅回传重试9.199秒，未重建或改写原失败。

## 2026-11-28 16:49 连续编码与发布准备（未宣称主线交付）

- 用户明确继续编码/部署，先前目标暂停状态已清除，不再作为停止理由。
- Runtime新增`dfe485c6fa1c18108f56d1a747b5edb334ded228`（tree `af748e562a9f4e5d4f0b32239c0a0f5104033da7`）：登记与既有指令准备共享资源适配器，修复非图片安装包前后测量不一致，并禁止已匹配付费适配器因输出/私有配置不支持而默认为本地。真实本地技能执行夹具改为直接使用同一生产函数；没有增加报价RPC、编造组合能力或开启议事成本准入。
- 指定SSH worker批次`cyf-rb-1123-instruction-adapter-runtime-01`：1035总数，1025通过、0失败、10跳过，测试/打包/证据回传213.226秒。已普通FF推送develop并读回一致。API仍为已验证76385666，Web不变。
- 已开始回传精确已测API/Runtime原包，复用既有安装事务准备发布；不得把本段或合入当作安装成功。生产普通入口仍为1文兜底，C1实际组合生产、C2可信异构全成员核算、C3真实基准初始化尚未闭环，不称新报价算法可用。
- 发布预检根盘约1.8GiB可用。仅调用既有24小时备份清理器，回收252665856字节；活跃硬链接节点保留。72小时任务plan与原产物清理沿既有锁；未改定时器、删锁或放宽备份要求。


## 2026-11-28 15:28 议事后续回合与数量观察已验证（未部署，主线未完成）

- Runtime `e3b6c48f0b58a393f74c866e4acd1d77f8f1426d` / tree `bbe666202f02bffa9f7597aa30bf97ea430b3257` 已在原任务工作区提交，并普通fast-forward推送`origin/develop`后读回一致。API仍为76385666，Web未改；没有安装新候选或宣称FULL通过。
- 原`runClaimedDiscussion`/`openDiscussionAdapter`支持已绑定文本DELTA沿用原conversation状态和后端指定thread；缺状态在模型调用前返回原bootstrap信号。每轮独立capture，原引擎/egress停止及watermark封存后释放占用，不复用前轮记录或重放模型。仍未接通API后续准入/替换、材料、多成员等路径，不独立开启生产准入。
- 原`requestCostScope`识别JSON schema文本输出，实际附件、未知类型、Provider工具和未绑定工具历史仍拒绝；原固定引擎/Responses适配器可记录议事实际文本数量，但整体CHAT_SOURCE_UNVERIFIED仍封存SEALED_INCOMPLETE，未知账单身份仍保留。没有删完整性校验、没有将部分token当完整任务成本。
- 指定SSH worker批次`cyf-rb-1123-discussion-tokens-runtime-02`：**1034总数 / 1024通过 / 0失败 / 10跳过**，测试/构建/证据回传**213.437秒**。真实固定引擎/本地TLS夹具连续执行两轮同一thread，分别独立预写/响应并验证INPUT=12、CACHED_INPUT=0、OUTPUT=3；原件按原turn/dispatch分别归属。该夹具不是生产HTTP事项、真实供应商账单或完整样本资格验证。
- 失败原样保留：前一e0e4fa4批次测试/打包212.186秒通过，但证据回传SSH握手断连；随后只回传证据，未重建，未将原运输失败改成成功。数量候选01在源码clone准备阶段SSH断连、未启动测试；02沿既有API工具的ControlMaster方式复用连接成功。没有付费Flow、控制机重型构建或删缓存。
- 详设§8.2.2已同步以上真实边界。文档检查仍仅full-r5两条退役证据路径缺失FAIL；未重建历史载荷。
- **仍然只剩原C1/C2/C3工作包及联合验收，没有新加需求**：C1实际组合计划生产；C2可信议事来源、API后续/替换成员、异构成员与整单配置对应；C3真实原件/初始化数据；精度/性能、发布及FULL。普通范围生产者继续按已约定延期，不能用本轮数量观察宣称新报价已上线。
- 持续执行状态另有实际阻塞：本轮`get_goal`返回原目标“按照详设完成代码开发并部署”仍为`paused`；本轮没有修改该状态，工具不允许助手将其恢复为active。已向用户说明需要恢复目标，不把暂停状态当作开发完成，也没有以等待确认停止在途构建。

证据：原任务`cyf-rb-1123-discussion-turns-runtime-01/{evidence-recovery.json,recovered-test-evidence.tar.gz}`、`cyf-rb-1123-discussion-tokens-runtime-01/failure-analysis.json`、`cyf-rb-1123-discussion-tokens-runtime-02/{result.json,test-evidence.tar.gz,discussion-tests.txt}`；汇总`full-scoped-1128-01/coding-verified-discussion-1528.json`。


## 2026-11-28 14:05 本轮已编码并远端验证（未部署，主线未完成）

本节更新下方13:46在途状态，不抹除失败批次。

| 切片 | 固定候选 | 实际验证 |
|---|---|---|
| C3原维护CLI策略选择 + C2无技能本地成员读取 | API `763856667b8026c7add74bb681759d70b3ee28d4`，tree `533b0fd4d08589eda8b1423b6aaf83d990594536` | 446项通过/0失败，含17项真实MySQL策略测试、3项隔离维护入口测试、6项原生采集读取；分层及fresh JAR通过，测试/构建/证据回传264.361秒。批次`cyf-rb-1123-policy-entry-api-02` |
| C1显式组合codec + 实际本地技能配置测量 + C2本地shell来源关联 | Runtime `f3fcc386ff8951d4e7bff98a7a1ae743537bf8b1`，tree `1e8294b05977208916d473915b7d02bc5c32a8f2` | 1033项中1023通过/0失败/10跳过，214.063秒；完整TAP及原打包证据在`cyf-rb-1123-local-cost-runtime-01` |

**真实引擎夹具（不是生产用户流程）**：已安装非图片local-summary与无技能文件生成两条链均实际运行，四次Responses调用均归一化、关闭DRAINED，原包/工具/模型/上下文测量与实际PLAN逐字段相同。放行依赖真实commandExecution完成事件和当前execution/thread/turn/callId，不按事项文本或技能名识别收费；未知工具、外网/私有配置、多模态等未支持来源继续不能发布完整成本。注册已有本地单技能生产调用，不再只有图片入口；无外部报价RPC。

**失败留存**：API01旧台账tree拒绝；Runtime composite01的7项UDS长路径错误。后者同源码短路径02以1020通过/0失败/10跳过通过，随后真实来源特征批次`78720be3e4`也通过；最终改动以f3fcc38独立重测。未把前次失败改成通过，未跳过必要测试。

**仍未完成**：C1真实组合计划的注册（不会从单项并集推断）；C2议事/后续回合采集及异构成员与整单配置的对应；C3基准原件准备及真实初始数据。无有效scope/spec/route/baseline的生产事实没有被本轮夹具改变；CLARIFY-01/普通自由文本范围供给不偷加。后续仍须精度/性能及发布后的FULL。两个组件工作区干净、固定提交，当前没有部署新候选、不宣称用户已用新报价。

**合入状态**：上述API与Runtime候选已分别普通fast-forward推送到各自`origin/develop`并远端读回SHA一致；未强推、未覆盖共享脏修改。两个任务组件工作区干净，根仓库其他任务修改未动。develop合入不等于生产部署。

详设已同步维护入口、空快照、本地shell来源与本地安装包支持边界。文档检查仍FAIL，仅原full-r5两条已退役证据路径缺失；没有重造历史报告。机器汇总：原任务`full-scoped-1128-01/coding-verified-1405.json`。


## 2026-11-28 13:46 连续编码进度（未部署）

- Runtime候选`ed2951c89d940424a7007752b8daccc140757740`/tree `13917ad94b5ce4cc50d730430cfc607f754ca78f`：显式组合成本配置codec与调用方重命名，3个文件；新增组合绑定/依赖/规范顺序测试。尚未接通实际非图片/组合执行资源适配。
- API候选`763856667b8026c7add74bb681759d70b3ee28d4`/tree `533b0fd4d08589eda8b1423b6aaf83d990594536`：含前一提交`89747987e6`的原维护CLI策略选择（Service拥有事务、原件推导输入、原CAS/锁序/幂等复用），以及原生无技能本地执行的明确空快照读取；共6个产品/测试文件。参数解析、真实MySQL维护选择、无技能读取等新测试已写，远端验证在途。对应详设已补充，不加HTTP或审批写入、不改资金逻辑。
- API验证01：8秒内因任务台账仍固定旧tree被原编排器拒绝，未运行Gradle测试；完整FAIL和日志保留。已用原`transition`更新候选，不手改台账；02使用新固定候选，当前在途。
- Runtime验证01：215.751秒，1030项中1013通过、7失败、10跳过；7项均在测试私有UDS路径121/127字节处报EINVAL，新codec测试通过但不能据此称整批通过。保留原TAP与`failure-analysis.json`；将同一构建入口输出改为短的独占磁盘目录，待API完成后串行重试，不删测试、不改生产配置。
- 证据目录：原任务`cyf-rb-1123-policy-entry-api-01/02`、`cyf-rb-1123-composite-codec-runtime-01`及`full-scoped-1128-01/*attempt*.log`。C1/C2/C3均未整体完成，没有发布新候选，没有新增生产FULL成功。


## 2026-11-28 C1开始编码（未测试交付）

已在原任务Runtime工作区修改`cost-profile-report.mjs`、`agent-client.mjs`及对应测试：生产调用改用`installedCostProfiles`，保留单技能实际测量输入，并支持由真实执行适配器显式提供完整slots与一份整组configuration。不会组合独立profile/路线或从技能并集推断可执行性；逐槽核安装声明绑定，依赖沿既有codec校验，错误不推进revision。增加显式组合/依赖/绑定错误/调用方对象隔离测试。三个文件Node语法检查及git diff --check通过；尚未执行本轮单元测试、未提交构建或部署。当前真实适配器仍只提供原单技能输入，本切片不是非图片/组合执行已接通的证明，C1/C2/C3均未完成。


## 2026-11-28 12:50 源码与生产只读核查收口（纠正“仅剩一项代码”）

本节替代下方Q1–Q3中的“缺口尚未定位”状态，不删除历史记录。固定API `3d9e5f454c99cc1e15027f161dc2844f3a012d9b`、Runtime `bde95e8b2155745cc0fc53a326d230b1d8db15ec`；三个任务组件工作区干净。本轮只读源码/数据库并更新任务记录，未改产品代码、未构建/部署、未新增业务实测通过。

### 已证实的阻断链

1. **普通入口没有结构化范围供给**：`IndependentTaskQuotes.execute`仅在`fresh.confirmedScope()!=null`进入通用消费者；`confirmScope`在生产Java中只有声明/实现，无调用者。生产confirmed scope=0。详设§2/§14明确只开发已确认结果消费者，不新增绕过澄清的公开HTTP。因此“此次完成普通自由文本真实报价”不能作为当前范围的交付承诺，也不能用注库模拟确认。
2. **缺初始化数据，不是注册传输失效**：生产`agent_capability_quote_spec`、`agent_skill_quote_spec_binding`、`economy_cost_route_head`均0；六份COST_PROFILES_V1报告均当前代次且profiles=0。Runtime `agent-client.mjs:6375`对无quoteSpecBindings的技能直接跳过。规格发布、安装交付和计费路由维护已有入口，须沿原入口准备真实数据，不能把新增配置数据算成重写功能，也不能只改报告JSON。
3. **通用配置生产仍有图片限制**：`agent-client.mjs:6378`固定image/png并只调用comparePreparedImage；`installedSingleSkillCostProfiles`仅生成单slot。更深层`nativeCostConfiguration`要求带技能的配置必须有childRouteSha256，`nativeMeteringRoute`/实际布局仅认可无技能本地工具或固定图片路线；改掉外层函数名仍不能接通非图片技能。组合报告不能由单项并集伪造。
4. **完整任务计量不成立**：`ChatDeliberationService:697`只对受限首个文本bootstrap申请capture，后续/带资料等回合不能据此得到完整计量；`NativeSampleResponseDecoder.openScoped`只委托`NativeScopedSampleCapture`，后者要求workspace执行且技能非空，不能消费议事成员及无技能本地执行。`ConfirmedSampleEvidenceReader:103`又要求每个执行measurementSha等于整单measurement，异构成员的组合不能靠合成测试宣称支持。必须修正真实成员适配与整单配置一致性责任，不能过滤掉议事成本、删成员或把未知当0。
5. **维护链仅部分接通**：已有`SharedBudgetEnrollment --register-approved SHA`→`GroupPublicationEnrollment.register`，支持已批准TRAIN成员登记；已有`ConfirmedSampleRecovery`调度`SharedGroupMaintenanceService.runDue`，后台重价/发布无需重写。缺口是原件准备/受控导入、通用策略选择的实际维护调用；`DatabaseScopedGroupPolicies.select`只有端口/实现/测试，无生产调用者。生产benchmark case、scoped sample、study、group head均0，不是后台算错了价格。

### 固定剩余主线编码：3组，不再称为1处小修

| 编号 | 责任与具体修改落点 | 必需验收（不是本轮通过） |
|---|---|---|
| C1 | Runtime真实适配器成本观察及能力组合登记：`agent-client.mjs`、`cost-profile-report.mjs`、`native-execution.mjs`、`native-execution-profile.mjs`、`native-execution-runtime.mjs`；复用现有注册生命周期，登记与实际启动共享真实配置观察 | 非图片/图片/实际支持组合；安装/上下文/工具变化使语义更新；不支持的资源不假称完整；无在线报价RPC |
| C2 | 全事项成员计量与样本读取：Chat `ChatDeliberationService`及原议事采集适配；Runtime原议事/原生capture；Agent `NativeSampleResponseDecoder`、`NativeScopedSampleCapture`/`NativeCaptureCoverage`；Economy `ConfirmedSampleEvidenceReader`的整单/成员一致性 | 从实际分派后的议事、技能调用至交付的成员不漏计；主/工具成本均有原件；支持的异构成员按实际配置归入整单；缺失/冲突不发布；不重复扣款。先在同一详设补齐成员角色与整单配置对应约束，不能简单放宽hash校验 |
| C3 | 接完既有基准维护链：扩现有`SharedBudgetEnrollment`及所属维护服务，调用既有`ScopedGroupPolicies.select`；提供原case/复核/研究结果的受控准备与登记，保留原件及幂等/事务/域授权 | 真实TRAIN/HOLDOUT分离；批准/复核不得凭空创建；策略选择→成员登记→原后台发布→报价可读；撤回、冲突与重放测试。复用已有worker，不另造runner/后台 |

**非编码但必做**：沿已有技能发布/安装/路由维护入口配置能力与计价；明确初始覆盖组、桶和minSupport，执行真实基准及独立留出。当前这些数量尚未冻结，不能把独立准确率结论保证在固定时限内产生；不临时降低门槛或填造审批/样本。Q4/Q5仍为联合验证/性能/精度，不计作重复开发算法。

**本次边界**：CLARIFY-01及普通范围生产者不偷偷加入；报价算法/签价/资金事务不重写；F1成果关联与F2退出登录继续独立列账，不冒充报价缺口。不能同时宣称“上游延期”与“普通UI已用新算法”。18:30仍为执行截止，不等于已证实能在此时前完成完整交付。

### 新鲜生产证据（12:48，只读事务）

- 四项自有事项执行成员：797=1个非workspace成员；798=1个非workspace成员；799=3个非workspace+1个原生执行；802=2个非workspace+1个原生执行。上述全部capture_id为空，四事项`economy_usage_capture`行数为0。
- 799/802已知原生执行的usage_mode/capture_protocol均NULL、无capture profile。因此先前图片供应商局部usage和钱包验收不能充当完整事项成本证据；“四流程已通”不等于新估价已通。
- 证据：原任务`develop-release-20261125-124421/full-scoped-1128-01/source-audit-1250/`的`source-identity.txt`、`source-findings.json`（文件SHA与行号）、`caller-search.txt`、`readiness.sql`、`readiness.tsv`。SQL只读；不打印正文/凭据。调查中一条混合collation查询失败，显式BINARY连接后复查；未改schema。另一条猜测group表名查询失败，SHOW确认真实head表后重查；均不作为产品缺陷。


## 2026-11-28 剩余工作拆分（替代无依据的8–16小时估算）

以下是工作包/验收缺口，不等于同数量功能未编码；源码以已安装API3d9e5f4/Web89810f4/Runtimebde95e8核对。旧章节“当时未部署/未实现”不能累加为当前剩余量。

| 编号 | 有限工作包 | 已核实起点 | 完成判据/责任 |
|---|---|---|---|
| Q1 | 技能规格绑定与真实成本配置登记 | 六份报告profiles为空；Runtime agent-client.mjs:6370–6382仅消费有quoteSpecBindings且实际可观察的配置，空报告具体触发原因未逐Agent定位 | 沿技能安装/Runtime配置生命周期产生真实匹配配置，API原注册链读取；不能手填假测量，不新增在线Runtime询价。先定位，再确定是否需改代码 |
| Q2 | 真实完整任务用量闭合并形成样本 | scopedSamples=0；图片工具用量有记录，但不能当完整任务成本 | 在本项自有真实测试任务按已确认范围执行、交付、复核，归集模型与子工具完整用量；未知/缺失不当0。沿原采集/样本读者，不另造采集协议 |
| Q3 | 基准维护入口、策略/样本登记及后台发布 | activeBenchmarkCases=0、readyGroups=0；已有领域/SQL/后台代码，但真实维护消费者尚未证明接通 | 复用合法维护链完成真实登记/批准/选择，后台发布可供报价读取的有效基准；核明现有入口缺口，只补缺失消费者，不绕过授权直接写库。初始样本准备属于本包，非等待用户数据 |
| Q4 | 已确认范围→各候选固定报价→验收资金真实联合验证 | HTTP/SQL回归含合成范围/配置，普通UI仍1文 | 使用真实明确的测试范围及Q1–Q3真实结果验证非兜底来源；允许计算结果恰为1文，不能靠金额大于1判定。包含选Agent前批量报价、变更重算、确认冻结、重试/验收不重复扣款；不补开发澄清页面 |
| Q5 | 精度和性能验证 | 无独立精度/容量结果，不能用439项单测替代 | 留出未参与基准的真实事项，分别报告覆盖率、误差、兜底比例；验证候选批读/查询数/耗时，无在线模型/Runtime询价。样本数和验收阈值沿现行详设/已批准策略，不临时降低；非生产做容量/压测 |
| F1 | 动作成果到正式提交的关联问题 | 799/802均需显式选父成果再提交；API动作与正式提交责任分开 | 查完整完成/续办链，仅补已授权提交所需关联/消费者；保留任务/父成果/版本授权。不得图片特判、不得把工具完成直接当用户验收 |
| F2 | 当前设备退出后重新进入自动登录 | ENTRY-01实测失败，前端只清本地身份 | 沿账号会话责任修复并复验，不以全设备退出冒充当前设备退出；非报价主线，但阻塞FULL全通过 |

**范围依赖，不偷加功能**：confirmScope在当前生产main源码中仅见API声明和实现，没有普通入口调用者；CLARIFY-01已明确排除。因此本轮Q4是“已确认结果的报价消费者”的真实验证，不能宣称普通自由文本入口已使用新算法。普通入口暂走合法兜底；若要其自动形成确认范围，属于单列后续需求，不藏进本轮工期。

**回归**：沿固定FULL52，19成功；1项实测失败ENTRY-01对应F2；32项缺完整证据，逐项清单在原`full-scoped-1128-01/case-results-1133.json`。32项按分类为入口2、事项1、外单1、议事6、资料4、技能8、交付4、资金1、典籍3、引导1、恢复1。不以缺证据推断需要开发，不删项缩小FULL。关联原核心验证优先，其他项仍须完成才可声明FULL通过。

**工期依据**：已知固定候选实测API约243秒测试构建/证据回传，另约11秒制品回传；Web约192秒；Runtime约214秒。只是已完成批次，不是未来冷构建或修复总时长保证。Q1/Q3尚未固定具体缺失消费者/改动文件、Q2/Q5真实样本量与执行时长未落实、32项未记录逐项完成耗时，因此撤回8–16小时总工期，不再给无据小时数。三端安装和四条已对账流程不重复计入剩余开发。


## 2026-11-28 11:35上线及主线对账检查点（不是整体完成）

- 沿原09:37→11:37两小时时限，不重算。API `3d9e5f454c99cc1e15027f161dc2844f3a012d9b`、Web `89810f4a5056113e9c786efe9bf617f35b7d862c`、Runtime `bde95e8b2155745cc0fc53a326d230b1d8db15ec` 均已安装；本次重新核验三个任务工作区干净、远端develop与已装候选一致。API现用JAR SHA再次匹配，API健康UP；Runtime6通道ready。未重复构建或改共享脏工作区。
- 四条普通UI主线已真实对账：文字#797验收CAPTURED、文字#798取消RELEASED、生图#799验收CAPTURED、编辑图#802验收CAPTURED；每单固定1文、一次授权/预占/首轮，终态均无剩余ESCROW。#799生成实际蓝天白云PNG；#802独立上传该不可变图片后编辑为淡紫天空，原图保留，两张PNG均实际预览下载并人工视觉核对。
- **仍有交付体验缺口**：图片工具执行完成后未自动正式提交；普通无关联的“提交成果”消息未找到原成果。通过现有UI明确选择对应父成果，再发送一次仅提交消息，才进入待验收。两图均没有重复生图执行；本次不能宣称“一条消息自动完成生图至待验收”已通过。后续按成果关联/正式提交责任链处理，不在报价层补图片特殊逻辑。
- #802双tab验收：A操作COMMITTED，B旧版本REJECTED/DELIVERY_REVIEW_CONFLICT，账本未重复扣款，成果及manifest内容SHA不变，两页刷新后均为已完成。原探针误要求验收前后batchSha完全相同，但该摘要含deliveryVersion，合法验收使0→1；保留原失败，只读核对两条原操作及全部不可变内容后通过，没有重复验收或生成。
- 生产FULL52当前**19成功、33失败**；33中**1项已实测行为不符（ENTRY-01退出）+32项缺完整证据**，不是33个产品缺陷，也不是全量执行完毕。MATERIAL-11已观察到固定fileId/v1带入且不自动提交，但显示内部文件ID、返回/出处断言未完成。其余未测步骤不据其他用例或单元测试计通过。目录SHA不变，阶段报告沿既有`jyt_regression_close.py`生成。
- **报价目标尚未完成**：普通入口实际使用已签名1文兜底，不能称为新估价算法已完整接通。6个COST_PROFILES_V1报告仍为空；生产scopedSamples=0、activeBenchmarkCases=0、readyGroups=0。新消费者的439项API验证不等于真实上游已确认范围、完整成本配置、真实批准基准和独立留出精度验证。CLARIFY-01继续只登记，不擅自增加澄清UI、不伪造生产数据或批准记录。
- 11:37补核：`ChatActionFinalService`对ACTION_REQUEST只投动作事件，正式提交队列只接SUBMISSION_REQUEST或可交付ANSWER；`ChatTypedDiscussionAdmissionService.deliveryParent`无显式父成果时返回null。已解释无关联提交失败而选父后成功的机制，但未声称整条自动续办根因调查/修复完成；不删除关联校验、不把工具完成等价用户验收。源码定位另存`image-submission-source-findings.json`。文档全量检查仍仅两条full-r5已退役历史路径缺失FAIL，未恢复历史载荷或伪报检查通过。
- 证据均位于原批`full-scoped-1128-01`：`closing-facts-1131.json`、`api-status-1133.log`、`algorithm-readiness-1133.json`、`case-results-1133.json`、`report-1133.md`及`image-generate`/`image-edit`。后续限定收口：完成剩余独立FULL；查明图片正式提交关联问题；补真实成本配置/批准基准并验证新估价。不要再以文档评审或已有测试数量替代这三类未完成事实。



## 2026-11-28 10:42生产业务验证进展（FULL仍未完成）

- 三端已安装：API `3d9e5f4`、Web `89810f4`、Runtime `bde95e8`，Runtime新PID3097919及6条通道全部ready已由原安装后检查实测。实际版本固定在本批`full-scoped-1128-01/release-versions.json`，不沿用前代验证。
- 新建事项 **#797** 从真实普通UI保存、推荐、签名固定1文报价、确认承办、实际生成“欢迎共赴周末书香之约！”、正式成果预览至UI验收全部完成；账本`CAPTURED`、预占1文转TASK_FEE、剩余ESCROW为0。独立 **#798** 经过真实首轮后UI取消，`RELEASED`、1文全额退还、剩余ESCROW为0。确认前均charge/grant/firstWork/execution=0，确认后各一次预占/授权/首轮；刷新前后核对同一final turn。没有重放付费调用或直接改资金数据。
- 事项验收脚本首轮错误使用`dialog[open]`，实际组件可见但未采用该属性；保留超时日志和只读预览诊断，改用同一可见dialog文字定位，原业务断言不减、正式验收只发一次。三项附件夹具漏复制失败保留；复制原不可变文件并记录SHA后，ENTRY-05、MATERIAL-04/08重测成功。MATERIAL-01上传3份、固定版本、原字节下载核对成功。
- ENTRY-01实测失败：当前设备退出只清本地token，重新进入OAuth凭服务器会话再次登录，源码`useAccountSecuritySession.signOutCurrentDevice`只调用`clearIdentity`，未清服务器会话。未擅自调用全设备退出，未把该失败当成测试通过；与报价主线分开登记。
- 首批已取得成功证据：ENTRY-02/05、TASK-03/08、ASSIGN-01、ECON-01、HELP-02/06、MATERIAL-01/04/08。尚未据此声称FULL52通过，图片实际执行与计量继续核验。
- 新成本报告生产注册为`COST_PROFILES_V1`且6个Agent的profiles为空，旧按数组解析operations的核验脚本不适用，失败留存；不以旧数组或合成profile冒充新实测配置。普通文本入口仍为固定1文兜底，本轮不能证明scope估算准确或已具备有效样本。


## 2026-11-28 两小时交付执行（10:26状态，尚未完成整体验收）

- 截止沿用户09:37指令固定为北京时间11:37，不因接续/重试重置。依据用户“需求澄清先登记，按照已澄清结果设计费用预估”，本次不擅自开发澄清问答/表单，不把缺少真实范围生产者伪报成已实现；其缺失也不能无限扩张成本消费者开发。普通文本入口仍走原固定兜底，不宣称已使用通用scope均价。真实基准/独立留出准确率另记未验证，不能用合成fixture或全部1文证明估算准确。
- 新增测试只改API既有两份测试文件：`QuoteHttpTestWiring.scoped`装配真实scope报价链；`AgentTaskBillingMySqlTransactionTest.scopedBenchmarkHttpQuoteReserveReplayAndAcceptanceUsesOneFixedPrice`实际JWT/HTTP报价与幂等、真实固定资料SQL、原分配预占及重放、应用层验收/结算。需求确认结果/能力/配置为显式合成端口，未声称供应商执行。API固定`3d9e5f454c99cc1e15027f161dc2844f3a012d9b` / tree `d833fe2561bc7a5e47d2a16c0d8dca1b59933c47`，指定worker **439通过/0失败/0错误/0跳过**，242.398秒worker、243.110秒含测试证据回传；原包后续合法回传10.914秒，原回执不改。前一438项审计亦保留，不重复构建冒充进展。
- 实际生产迁移：固定8份SQL资源共16条语句，4张新表、15个可空列、2索引、5触发器及Runtime配置TEXT→MEDIUMTEXT；原触发器保留，备份、原API发布锁/DB锁及前代摘要校验保持。状态`SCHEMA_INSTALLED_NO_BUSINESS_DATA`；未插入scope/样本/批准，未改用户报价/钱包。首次预检JSON tuple/list比较、缺失协调锁已在DDL前止步，原日志/根因保留；实际锁按原helper独占创建，不替换已有锁。
- API已由原LOCAL helper受控安装，JAR `06c7f7eb4b54a07d6e8e87224abbe9d9735d5578a0586cb0ef9f9545513683c4`，新PID3092569、健康UP、摘要MATCH；采用forward-only，不自动恢复旧reader。第一次仅因接收包父目录0755失败，尚未停服务；修复本任务目录0700后使用同一制品/未消费descriptor重试成功。Web固定`89810f4a5056113e9c786efe9bf617f35b7d862c`，复用334通过/2 pending/0失败原构建，原安装器269个线上文件核对通过。三端已快进合入远端develop，不改变共享脏工作区。
- Runtime固定`bde95e8b2155745cc0fc53a326d230b1d8db15ec`已取回1017通过/10 skipped原包并完成同盘候选/依赖核验，尚在安装。旧进程在API重启后6条通道registered/connected且心跳有效、ready=0；保留严格前检失败证据，前修允许记录真实降级前代，不伪报ready，切换仍须锁内无在途任务、前代CAS、状态备份，切后6条ready仍须实际通过。空间不足前检未停服务；仅沿既有保留工具清理完成回传包/合规历史制品，缓存不动。
- 生产FULL52目录已固定，尚未实测完成，局部测试/健康不替代FULL。发布证据位于原任务目录的`cyf-rb-1123-scoped-http-flow-api-01`、`scoped-schema-install-20261128`、`cyf-rb-1123-scoped-web-01`、`rt-scoped-1128-release`及`full-scoped-1128-01`；后续终态更新在本节追加，不覆写原失败。


## 2026-11-28 固定资料字节数接入报价与基准准入（436项通过，未部署）

- 前轮为PROGRESS（433项原始XML审计及真实数据来源核查）。本轮候选`66ec9754320da63b4c4bcf15967d9b049d074c25` / tree `abe67e60243ddebe5f20d09b3fe8ee6e01b36dd8`，API已提交且工作区干净。新增`PersonalWorkspaceInputMetadata.fixedVersion`统一投影原已授权固定版本的byteLength；普通`RecommendationMaterials.quoteMetadata`及`ScopedBenchmarkEnrollment.observe`共同消费。不增加Runtime RPC、文件解析、价格公式或数据库字段。合同见详设§3.3。
- 元数据schema=`WORKSPACE_FILE_FACTS_V1`，生产者版本=`STORED_FILE_VERSION_V1`，仅提供`byteLength:INTEGER/unit/bytes`。真实0与long极值保持；负值为错误；不推导专业页数/时长。未知专业schema/字段仍按原COST_INPUT_MISSING处理，不能改旧发布声明以假装已覆盖。
- 原`ScopedGroupQuoteInputsTest`增加3项：使用匹配存储声明的普通分组、版本/零/极值/损坏、共享投影与重复引用冲突；旧专业元数据缺失测试保留。复用原远端verifier及全量现有选择器，仅将本类预期数10改13。批次`cyf-rb-1123-storage-metadata-api-01`，session62025退出0；原XML436项通过、0失败/错误/跳过，分层/fresh JAR/sourceUnchanged及归档传输摘要通过，含回传247.465秒。audit.json保存原始审计，证据SHA `9a72b230e9a52f9e116d7244e55e714b15f0960993562f14eb5e6a53b941c98c`。
- 文档检查仍仅两处TTL已退役full-r5引用缺失，无新断链；不伪造历史报告。尚未生产DDL/部署；本改动不表示专业解析、普通真实确认范围、赞助最终维护入口、SQL+原生HTTP闭环、初始基准/留出/容量或生产FULL已完成。

## 2026-11-28 赞助scope来源与整单发布核验（API433通过，未部署）

- 前一用户轮输出详设，未改变实现；本轮完成既有session3416的终态收集与原始证据审计（PROGRESS），没有重启构建。API干净候选`ccec2d7d885d971819a6b2e1ea6c2b517c455328` / tree `fee341c0d62ccd2f629251e7719ceede350c8418`，批次`cyf-rb-1123-sponsored-source-api-01`退出0。
- 原始XML **433通过，0失败/错误/跳过**，其中Economy真实MySQL类40项、Agent资金事务类24项；核对XML测试节点与总数、归档传输摘要、归档内source、fresh分层/bootJar事件及sourceUnchanged。准备15.504秒、worker274.513秒、含回传275.359秒。证据SHA `ef90ccd627708b78e80cb1d38d001a72e1ad136f50b1f263ceb60272f1cc6d06`；JAR `eb0ab434bdef1f4639e1e5f7db5591931440a4496514bf8c25fce6a8abbdeeb3`；包 `4047e1b9ccb0a7e32055bc0a6083b9f11ecf12f8882fc3d03989cbfacc87cd64`。本批audit.json保留逐类结果；仅核对worker产物证明，未安装生产。
- 原发布登记和实际用量读者已共同使用`ScopedSampleFunding`：付费核quote/charge；无quote核已ACCEPTED且无普通charge的精确赞助原件。新迁移使赞助原件/状态变化或删除在同事务失效关联组；withdrawn不抹除已验收历史支出。四项新增Economy用例覆盖无quote发布、删除/未结算来源失效、损坏原件、计算与发布间变更拒绝旧代；两项Agent用例覆盖实际验收/取消和无钱包流水的幂等。
- 实际SQL/后台核算/发布/资金服务已验证，但review、闭合集合及该发布夹具decoder仍为合成数据，不当作真实供应商HTTP证明。最终授权维护入口、专业元数据生产、普通真实确认范围供给、原生解码+SQL+HTTP整链、真实初始基准/独立留出/容量、迁移部署与生产FULL仍未完成；不部署中间切片。

## 2026-11-28 赞助scope实际分配事务（API427通过，未部署）

- 上轮为PROGRESS（完整资源后台发布413项验证），本轮复核API干净HEAD后实现内部`assignSponsoredForDeliberation`，复用原付费分配实际事务，不新增公开免费入口。`ScopedBenchmarkEnrollment.sponsor`独立观察当前scope/安装/规格/路线；Economy `sponsorScope`消费原独立赞助授权，严格匹配task/agent/action/assignment/initialIntent，仅未撤回APPROVED首次创建quote=NULL样本并转ACTIVE。普通付款入口仍必需Payment，不造0文报价；正常重放读原资金/授权/outbox，不再次配置观察或建样本。私有初始意图编码、代码职责见详设§5.3.3。
- 固定API `5f43733d947eb6c9e0d7b573b3f7aa56affe411d` / tree `23001053b84ae241a5fa737b8634fba9bfbcf96a`，批次`cyf-rb-1123-scoped-sponsor-api-01`（session46556退出0）：原XML **427通过，0失败/错误/跳过**，含22项实际Agent钱包MySQL用例（原8+新增赞助5+旧赞助资金9）。分层/fresh JAR/sourceUnchanged通过；准备15.390秒、worker294.736秒、含回传295.503秒。证据SHA `b490619f74e3ae2f3d6e1998fa527f2c87563f6380ff08f3baa012f3493f99fe`；JAR `2f4ab355d35505fd3d25d81831c70302fe401b307adac83d70dbd3e06b3bef67`；包 `67a425e570af515710e93527eb8a9cfd803d4469bb18d91f4aebd8c67a397193`。逐类与fresh日志审计在本批audit.json。
- 新增实际分配用例：缺赞助或错首次意图零写、缺真实配置不能靠manifest通过、撤回拒新分配且普通入口不能省Payment、实际bootstrap写后抛错使任务/ACTIVE/sample/grant/outbox全部回滚、成功不写charge/transaction且相同动作重放不再读成本配置。样本保留完整scope身份、manifest原件引用及统一feature摘要，不授予聚合发布资格。夹具的需求/配置/原授权为明确合成数据；不是生产批准、真实Runtime网络或供应商HTTP证明。
- 仍未部署/生产DDL。赞助source reader和GroupPublicationEnrollment当前仍只接受有quote的scope样本，必须补齐无quote来源及资金原件读取，不把本次准入完成等同可发布基准；还需最终授权维护调用入口和实际执行/验收闭环（本次验证直接调用真实应用服务，不是HTTP入口）。专业元数据、普通真实确认范围供给、真实SQL/原生HTTP联合闭环、初始基准/独立留出/容量、一致发布与生产FULL均保持未完成。

## 2026-11-28 通用整单后台核算与发布消费者（API413通过，未部署）

- 固定API候选`71640a2f97858319161412468f6a7197598fb1e2` / tree `441a004da62e853cf718e2616f047a0919cb82d3`。原SharedGroupMaintenanceService接通通用批准策略、固定成员、实际付费scope读者、完整资源费率和整单均值发布；沿原租约/epoch/generation/claim与发布事务，不新增worker。详设§8.2.3记录责任与代码落点。
- 首批`cyf-rb-1123-scoped-worker-api-01`失败：TaskReferencePricing扩展必需freezeScoped后，遗漏旧测试的内联函数式夹具；第二批`-02`失败：修正mock名称与同方法原价本SHA变量重名。均保留原日志并归因，生产接口未降为默认空实现。修复两份测试夹具后以新固定源码复验，无盲重试。
- 第三批`cyf-rb-1123-scoped-worker-api-03`（session73278退出0）原XML **413通过、0失败/错误/跳过**；含5项新资源重价测试、4项新真实MySQL worker用例、3项原发布回归和4项GroupBudgetQuotesService用例，全部原读者/钱包/授权基线保留。分层/fresh JAR/sourceUnchanged通过；准备15.378秒、worker210.265秒、含证据回传211.155秒。证据SHA `83310e000b3266ce15aba253a75cd4c2b43c5568bcdd5bd1157611d585b8aa26`，JAR `edd0e16f676c17f2b465cb4168756424db036f8c62552aed3d9dd2c692e681d8`，包 `636518ccc76254d9f72556c2836aa37c2fbfee895fd0e021340e688b10a9301b`。逐类审计在批次audit.json。
- 新MySQL用例验证同kind/component不同模型0.1+0.5元发布60文、未变不重复发布、撤回复核使新报价失效但原1文charge不改、minSupport不足不读费率/用量、第二成员投影落后不发布部分成本、计算后换价拒旧epoch并下一代发布90文。研究/复核/关闭原件仍为合成fixture，仅原生decoder被替代；两模型夹具不是原生多模型能力证明，不代表真实供应商HTTP闭环或生产准确率。
- 未部署或执行生产DDL；Runtime/Web未变，不重复构建。完整目标仍需赞助scope执行/源读者、专业INPUT_SUM生产、普通真实确认范围供给、真实SQL/原生HTTP整链、初始批准基准/独立留出/容量、最终一致发布及生产FULL。当前不是交付完成。文档检查仍仅原global-regression两条full-r5历史证据缺失FAIL，不恢复TTL退役内容。

## 2026-11-28 通用付费样本实际用量读者（397项通过，未部署）

- 前一响应只输出详设，对开发目标不算代码推进。本轮核对任务工作区，将已存在未提交的通用实际读者、原生来源适配和回归纳入固定候选；先提交`41be93dc4142433592d65bc602706397cf73cba9`，复验修正后API为`3682b83b8b6578d6205cb62503a786a7b4c5d301` / tree `0a869ded1f75095c518b469bd73678de8e924ab3`，工作区干净。Runtime/Web未改、不重复构建。
- `measureScopedReviewed`使用真实sampleId与独立manifestSha，核原付费quote/同付款人HELD或CAPTURED charge、原件/复核/闭合成员及修订。成员与记录64条keyset读取保持缺失项；混配置、版本落后或任一不完整全部返回空成本操作，不能发布部分整单成本。新资源操作保留完整kind/component/namespace/modelOrTool/basis，不压成旧kind/component身份。
- 原生适配沿真实准入及不可变技能snapshot/binding核身份与包语义，原采集PLAN/完整集合/父调用/子工具账本独立产生measurement和用量；不从报价配置推定执行、不查询Runtime或当前安装。不再要求新样本有旧图片dispatch_group行。详设§8.2.2同步具体字段、事务与责任。
- 首批`cyf-rb-1123-scoped-reader-api-01`（session83300终态1）原XML233执行、230通过、3失败；4项新原生适配通过。三个MySQL读者用例均暴露JSON utf8mb4_bin与新增ascii_bin scope列隐式比较的1267错误。原编排器已登记根因，改成二进制精确摘要比较，不改表字符集、不删回归；原失败归档与audit.json保留。
- 复验`cyf-rb-1123-scoped-reader-api-02`（session46547终态0）原XML **397通过、0失败/错误/跳过**；TaskBillingServiceMySqlTest29、NativeScopedSampleCaptureTest4，原选基线保持。分层/fresh JAR/sourceUnchanged通过；准备15.501秒、worker238.671秒、含回传239.331秒。证据SHA `4475c466ca42f24c1d5fe9c9b7a58256450f2bad1851d7a19c3a09bce10ae9f2`；JAR `0f7540ab7172a131c8f9334055cd79ffa102e5806697a27243a15163904a3bf7`；真实包SHA `3792c83cd4906ec268e97b11a2ef174870d44243f9648c7444f601f052aa8de3`。制品仍是验证候选，无生产安装/DDL。
- 验证边界：MySQL/钱包/真实SQL与分页实际执行，两执行各65原记录跨页；review/closure及可信source decoder为显式合成fixture。原生适配另外验证原授权快照与真实协议结构，并不构成生产HTTP→派发→实际供应商→验收闭环。不能以397项局部回归替代生产FULL或算法精度。
- **下一固定开发范围**：接`GroupReviewedUsage`通用消费者、`GroupStudyPolicy`已批准通用策略、保持完整资源键的逐调用价本/重价、原`SharedGroupMaintenanceService`整单发布与撤回。旧byKind计价无法表示同kind/component下两个模型，禁止丢弃resource或覆盖费率。此链完成前不部署。赞助scope、专业INPUT_SUM元数据、真实确认范围上游、HTTP/精度/容量/迁移及生产FULL仍在完整目标内，不重新定义成当前切片即可交付。
- 文档检查仍只有原global-regression两条full-r5已TTL退役载荷缺失FAIL；未恢复历史载荷或伪报检查通过。交接：任务目录`scoped-reader-handoff-20261128.md`。

## 2026-11-28 付费scope发布登记与撤回（390项通过，未部署）

- 上轮仅输出详设，无代码推进；本轮复核API/Runtime固定HEAD后修复真实付费sampleId与manifestSha的身份关系。API候选`a7ebd7b66d0a0508ebca14322cfdad80363e086e` / tree `4e4e1a53cc67266d13baca406fe54fe956ed43fd`。原发布批准、TRAIN用途、完整域/任务/案例/组/策略、review及evidenceRevision保留；严格复用原ScopedBenchmarkManifest codec，核样本scope及原报价/付款人绑定，结算后CAPTURED仍可登记/重放，HOLDOUT不因发布批准自称TRAIN而准入。原旧样本关系不扩成通用伪造，未修改实际用量事实。
- 新增显式`economy-scoped-group-source-invalidation-v1.sql`，仅附加FOLLOWS触发器和manifest反查索引，原触发器全程保留；新付费身份的case撤回/删除按原域/任务/所有者/manifest定位组，四个scope字段变化使组失效。登记只推进DIRTY/成员，不发布均价。详设§8.2.1同步；生产DDL、完整后台消费者及部署均未执行。
- 首批`cyf-rb-1123-scoped-publication-api-01`（session15653退出1）保留：worker96.837秒，两项失败分别为Jackson3缺schema的asText()默认读取异常，以及合成ACTIVE组夹具缺必需tariff_sha；已由原编排器登记根因，修复源码并换固定候选。其余新付费登记用例不是整套已通过证明。
- 第二批`cyf-rb-1123-scoped-publication-api-02`（session58673退出0）原XML **390通过、0失败/错误/跳过**，其中原TaskBillingServiceMySqlTest26项（原选20+新增4+追加旧登记/撤回2）。分层/fresh JAR/sourceUnchanged通过；准备16.087秒、worker210.947秒、含回传211.584秒。原XML逐类audit.json已保存。证据SHA `8e88d9dfec2e7e9f62324604ba7f32048032461a730106fbb42492444ebec99a`；JAR `1c6b65ece24a4b12eb83591ec556aecb3eba75163fa8d9bca60398b524abd966`。两批均在指定SSH worker；无在途构建、无安装，Runtime未改且不重复构建。
- **验证边界**：真实MySQL与钱包/登记/失效事务；review/closure为明确合成fixture，不代表真实外部供应商采集、完整验收、样本核算或统计发布。后续必须改ConfirmedSampleMapper/reader的旧身份及旧配置假设，再接GroupReviewedUsage/GroupStudyPolicy/后台完整发布；赞助、专业元数据、真实范围上游、HTTP/精度/容量及生产FULL仍未完成。
- 文档检查仍仅原global-regression两条full-r5历史载荷缺失FAIL，不恢复TTL已删证据。交接：任务目录`scoped-publication-handoff-20261128.md`，完整目标保持开发并部署，不把此切片当交付完成。

## 2026-11-28 子工具实际资源引用闭环（API384通过、Runtime1017通过，未部署）

- 上轮已完成通用派发匹配并验证383项，本轮复核两仓干净HEAD后继续原子资源证据链。API候选`5b5b4f6b48aaeff20ab2890b584e39541a81d7d5` / tree `bccf350934b36a662a5fb99a71b3d78808cae07e`，Runtime候选`bde95e8b2155745cc0fc53a326d230b1d8db15ec` / tree `2712d24192c7fb74ef4ee6f111135055228411f8`。
- Runtime原预效果native-image-start中的实际costRouteReference沿原metered-image-reference进入CAPTURE_FINAL.imageInvocation，规范codec共用；不修改原provider-usage阶段账本、不新增协议/表。已封存历史final保持原字段集合，新的带引用final恢复须核原资源/阶段摘要，漂移不能重写或再执行。API原wire严格解析，原子账本核kind/operation/model/basis/完整用量；通用准入通过既有父+子适配器精确核两项资源、原关闭集合/组合路线、独立实际namespace及原账本。缺来源/额外资源/缺账本不能COMPLETE，未向报价核心增加图片分支。详设§4.1.10同步责任和边界。
- API批次`cyf-rb-1123-child-reference-api-01`（session25605退出0）原XML **384通过，0失败/错误/跳过**，含15项采集测试及6项派发测试；分层/fresh JAR/sourceUnchanged通过。准备16.121秒、worker201.634秒、含回传202.270秒。证据SHA `36b7442baec2ec8019a58ad720d73ed82e20bfd50e7a57f72bfa871d523bb7f9`，JAR `fefd515a921082f990e08f8132c8063ca4db1c9c7e064a5be9ab6efb5f53ecb8`。逐类原XML见audit.json。
- Runtime批次`cyf-rb-1123-child-reference-runtime-01`（session44476退出0）在API终态后串行执行完成：原test.log **1027项：1017通过、10跳过、0失败/取消**，新增原引用/恢复测试ok454；worker212.698秒、含回传214.185秒，PACKAGED_NOT_INSTALLED。证据SHA `0c38b1d9e80a97a29940680aabeb9704ed09968bf1bc47f8c070c053e24443fa`，包SHA `307b508d8e9e34c4d528e4bce9f8792ea335acf62b9dfe2e20aba9cfdf4fc682`；audit.json按原日志复核，不将10项跳过计通过，无在途构建。新增同fixture原引用/恢复测试不代表真实供应商整单验收。两端fixture `native-child-cost-reference.json`原字节SHA `8efd306949001df9be8837075c758038d8c5d6b276dfe48806784211bc5d8f39`，独立Python生成摘要、两端原消费者验证。
- 未部署或执行生产DDL。剩余是通用付费/赞助样本实际身份、原PLAN及授权包配置归组、整单后台重价发布/撤回、真实范围上游/专业元数据、真实SQL/HTTP流程、精度/容量及生产FULL。不能把单个子资源适配完成说成完整报价核算交付。全库文档检查仍因原两条full-r5历史载荷缺失失败；交接`child-reference-handoff-20261128.md`。


## 2026-11-28 通用派发配置匹配（API383通过，子资源覆盖仍未完成，未部署）

- 上轮只输出详设；本轮复核实际干净候选后修复`DispatchCaptureBinding`旧数组读取。最新API `63b634a88e1ba0839da060dd7900596834f21f92` / tree `ea855f71f0a085a1d16d10ba7ebbeab8ce8f7958`，Runtime仍为`e5a069e94e229cea66e7be09e3015db219a22664`，两仓干净。未部署或执行生产DDL。
- 原授权入口按严格COST_PROFILES_V1解析登记，精确匹配全部授权技能包/版本/摘要/安装集合；不拼接单项配置、不使用图片输出条件、不按报价priority猜派发配置。语义相同去重、不同则未知。新配置承诺使用独立摘要命名域；实际原PLAN须匹配并通过原完整关闭集合/根SOURCE/用量检查，配置不等于完整计量。详设§4.1.9已同步。
- 首批`cyf-rb-1123-dispatch-config-api-01`（session42882退出0）虽BUILT且377项通过，审计发现6项新派发用例include放错source set，未执行；原结果及coverage-gap.json保留，不计完整验证。修正原Gradle source set并在既有验证器增加必需类计数，不新建runner、不删原测试。
- 复验`cyf-rb-1123-dispatch-config-api-02`（session81506退出0）：原XML **383通过、0失败/错误/跳过**，其中DispatchCaptureBindingTest6、NativeCaptureEvidenceTest14、AgentTaskBillingMySqlTransactionTest8。分层、fresh JAR、sourceUnchanged通过；准备16.114秒，worker220.803秒，含回传221.483秒。证据SHA `c1d75ddec695b5f7b9797d94e3839d53cfdeb78244c1c00abac4344707c51bf2`；JAR `243d152f488d2b6ca2bc710f8feb7374a15349c28aadf3d8111671683d5b6f54`。逐类原XML审计在该批audit.json，无在途构建。
- **下一真实缺口已定位**：Runtime原native-image-start已有实际costRouteReference，但metered-image-reference.mjs未把它带入原CAPTURE_FINAL，API样本读者尚未校验独立子资源来源。因此本切片的通用摘要只准原Responses单资源完整覆盖，有子供应商或未知额外资源保持INCOMPLETE；必须继续沿原引用+provider ledger补齐，不从报价或PLAN复制来源证明。后续通用样本/整单后台发布、赞助、真实范围上游、专业元数据、精度/容量/HTTP及生产FULL仍未完成。
- 全量文档检查仍仅因原global-regression两条full-r5历史载荷缺失失败，不恢复已TTL退役内容。交接：任务目录`dispatch-config-handoff-20261128.md`。


## 2026-11-28 实际成本观察写入PLAN（API377通过、Runtime1016通过，未部署）

- 上轮为进展：真实启动独立测量已验证。本轮API `0143f4510662661312fe8d7bbf355c0884120057` / tree `ec700fc5ead8be6de8e6f3f679ed1a49948aa846`，Runtime `e5a069e94e229cea66e7be09e3015db219a22664` / tree `3998951999df0e87a3fc4fd0a57c6c0692623929`，两仓干净，未改变生产。
- Agent core `CostConfigurationObservation`统一登记与实际配置语义约束；Runtime codec共用同一字段定义。真实启动测量写入原METERED_CAPTURE_V2 PLAN，绑定原snapshot、dispatchGroup和完整evidence/binding摘要。API严格解码、原coverage复核关联后的父SOURCE路线；恢复必须匹配原PLAN，改变上下文不能重开。配置事实不授予执行/计费/完整覆盖，不使用登记价格pin补造用量。详设§4.1.8记录完整字段、校验责任及剩余边界。
- 两仓相同`native-cost-plan.json`是独立Python编码的合成互操作fixture，SHA `2d31359139482f2bc0425b443d3fa39015cf70ab7b2ce820b085968296e918d9`。Runtime真实startMeteredRoot输出与原件比对，API原parse消费相同字节与摘要；覆盖恢复漂移、额外价格/URL/登记字段、缺snapshot/group、重复/空/超限路线、父SOURCE冲突和仅PLAN不可COMPLETE。原真实native本地执行夹具增加PLAN独立观察断言；不是生产外部供应商或普通事项HTTP全链验证。
- API批次`cyf-rb-1123-cost-plan-api-01`会话49843退出0，原XML **377通过，0失败/错误/跳过**；分层/fresh JAR/sourceUnchanged通过。准备17.243秒另计，worker280.968秒、含回传281.527秒。证据SHA `5391b2dbf863c3acc541b7cf02164db4ab326372a7fe0a8d5c947e507217f4e7`，JAR `3a89449f23db5763868c6e13f9515faea4e4cd13a62b0e8d4d565c1fac94a5d3`。
- Runtime首批`cyf-rb-1123-cost-plan-runtime-01`会话40709在控制机源码归档准备时ENOSPC退出1，未启动远端构建；preparation-failure.json保留失败。仅删除本次失败的单链接部分runtime-source.tar（6643712字节），没有删除源码、缓存或测试结果。调用原clear_disk.sh clean会话14622按既有24h备份/保留策略回收；清理07:03:25退出3：24h备份阶段回收3865706496字节/21838文件，占用硬链接保留；部分阶段锁忙跳过，未绕锁。结束根盘可用3.9GiB，仍未达5GiB自动目标，不宣称全部清理完成；足以完成本次重试。
- 恢复空间后同一固定Runtime候选第二批`cyf-rb-1123-cost-plan-runtime-02`会话39804退出0，原test.log **1026项：1016通过、10跳过、0失败/取消**，新PLAN对照/恢复测试ok453。worker209.115秒、含回传210.913秒，PACKAGED_NOT_INSTALLED；证据SHA `6dc1918c99c5d2d2fbf1e57ec0f69707f757a7d8d78d1f1457b6c9aa97b5f077`，包SHA `d8c3a6f8e4d94e3cb66bb53bfec0bc49f9e21f6478b3896fd68a0f2fce07f099`。未安装、无在途应用构建。
- 剩余：DispatchCaptureBinding旧图片数组读者仍待改为通用登记与独立实际观察匹配；付费基准样本读者/完整组核算发布、赞助、真实范围上游、专业元数据、精度/容量/生产FULL未完成。不能把本次字段闭环说成通用计量全部恢复。全库文档检查仍因全局回归手册2条旧full-r5载荷链接缺失失败；本次正文无新增断链、不恢复TTL退役载荷。


## 2026-11-28 实际启动独立成本语义（Runtime 1015通过，未部署）

- 上轮只输出详设，无开发状态变化；本轮复核API/runtime干净候选及真实派发/采集消费者，确认DispatchCaptureBinding仍按旧数组读取，PLAN/coverage仍不能消费通用配置，未用报价pin冒充实际执行证明。
- Runtime `ed94768f7d34944f2e0be46920beb3929187c618` / tree `5b83fe528b28ddc1627296ce18f94928cc8e31ce`将通用成本语义提取为`nativeCostConfiguration`。登记及实际启动共同调用，启动依据真实layout/binary/model/effort/instructions及资源适配器引用，记录于adapter内部isolation观察；未修改PLAN wire或宣称完整覆盖。未知网络/私有配置/search/business配置不伪装兼容。详设§4.1.7同步真实边界。
- 原native-execution-profile测试增加实际layout与事前测量独立一致性、执行目录排除、上下文/包/路线漂移、输入引用副本隔离及不支持配置未知断言。原执行/安装/计量等必要回归同批执行。指定worker批次`cyf-rb-1123-launch-cost-runtime-01`，会话5039退出0；原test.log **1025项：1015通过、10跳过、0失败/取消**，新用例ok499。不是跨端实际计量验收；跳过项未计通过。
- 含证据回传212.122秒，worker状态PACKAGED_NOT_INSTALLED；证据SHA `348ba9803a02d7d5089cd6d6604a74692fd32b4ceb2006e9fd6c32c8404b1f84`，原result/test.log与audit保存在任务同名批次，未回传重复安装包。启动前控制脚本误用了系统Python3.6导致候选替换失败，随后旧批次路径保护拒绝创建；没有启动远端构建/覆盖旧证据。改用Python3.11并绑定新批次后完成一次正式构建。
- 下一步：实际观察绑定PLAN/snapshot、API严格解析及coverage/DispatchCaptureBinding成套切换，然后迁移quote关联基准样本读者与通用后台发布；赞助、上游生产者、专业元数据、精度/容量与生产FULL仍未完成。没有生产迁移、安装或服务重启。本轮全库导航检查失败：全局回归手册引用的历史full-r5/report.md、verification-summary.json已缺失；未恢复TTL退役载荷，也未改写历史结果。本次详设/tasks无新增断链，导航检查不作为业务验收。


## 2026-11-28 实际分配中的scope基准准入（复验363项通过，未部署）

- 上一目标轮为进展：付费准入/预占单样本725e8d已验证299项。本轮复核干净API及原终态证据后，接入实际AgentTaskExecutionGrantServiceImpl共用validator，而非仅新增Economy端口。新ScopedBenchmarkEnrollment为构造必需；直接分配与点将议事均在预占前消费，成功grant回放不再次查基准或测量。
- 原economy_task_benchmark_case任务唯一索引发现批准。无case只一次索引锁读，零范围/配置/规格/路线读取；不使用pricing_experiment_sha作为普通报价门槛，不新增task标记。原详设“无指针零准入开销”缺乏真实指针来源，已修为准确SQL边界。Economy先验批准，再只给内部observer策略；Agent用冻结需求、授权资料、实际Target及RegisteredPricingProfiles原安装/认证锁读、规格和路线责任层形成独立scope/group，不复制manifest或伪造Fresh。专业元数据缺失不补猜，实际派发证据仍独立。
- 首候选`09f1afebdfbd400e450ccfa8dab4a45a2423dcec` / tree `144a30d49a400246c5bb0b12ba42d399492386fb`，批次`cyf-rb-1123-scoped-assignment-01`退出1，worker101.934秒，原XML271项中5失败、0错误/跳过，未完成其余测试不冒称通过。4项是新fixture保留旧报价并新增scope报价却仍断言只1条；另1项发现直接GENERATE_TEXT_FILE首次动作可写入但原bootstrap/Chat都不支持，重放损坏。按原fail命令留根因及修复，不重标原失败。
- 修复候选`dddd676ebeb82dc6a82dfd026036f01df50daddf` / tree `0b30c5bff2a4e80f5ba37afcfda19a18663654c7`保留旧fixture一条报价、新scope明确两条；原分配入口复用bootstrap支持集合，在预占前拒绝显式/自动选择的不支持首次动作，不放宽消费者、不撤销GENERATE_TEXT_FILE/EXECUTE_SKILL后续权限。直接通用入口测试使用实际支持的DELIBERATE，正常再选技能；新增错误首次动作无钱包/授权/outbox写入的回归。
- `cyf-rb-1123-scoped-assignment-02`控制会话19120退出0，直接原XML审计 **363通过、0失败/错误/跳过**，包含57项原分配授权类，以及8项选中的Agent钱包MySQL测试。7项新增scope测试覆盖两种实际分配入口、唯一quote关联样本与原grant重放、真实bootstrap写后异常完整回滚、测量缺失、路线语义变化、批准撤回、普通无case跳过配置观察。需求/安装测量/规格/路线端口是合成fixture；实际assignment、Economy、钱包、grant/outbox和JDBC事务是真实实现，不等于Runtime网络或生产上游联验。
- worker210.096秒、含回传210.847秒、准备16.078秒另计；分层、fresh JAR/sourceUnchanged通过。证据SHA `8bbc8d376086a264c98614ad6e76fe411a0e7fdc78c557445448b3086c9784dc`，JAR `c175265f3d57043be99e9770a6851a13d7e3cc3cddc4c1d6df2cb895a4144e72`，包 `d256e55163e44eaeca1d6e76e51cbf5511e4e64c5788846e31e19ec3e5dcd44f`。原result/XML/audit在任务同名批次，未回传重复大JAR。没有生产DDL或部署，无在途构建。
- 下一步仍是完整采集与后台链：DispatchCaptureBinding还按旧图片数组解析新COST_PROFILES_V1，不能把pricing配置当真实执行证明；ConfirmedSampleMapper/GroupReviewedUsage/GroupStudyPolicy旧sampleId=manifestSha、quote_id NULL和图片假设待替换。赞助scope、真实范围上游、专业元数据、独立误差/容量、HTTP闭环和生产FULL未完成。详设§5.3.2同步当前边界，不发布中间候选。


## 2026-11-28 付费基准与钱包同事务单样本（299项通过，未部署）

- 上一用户轮只整理输出详设，无开发进展。本轮重新核对API未提交改动、相关构建文件及实际assignment调用点；固定API候选`725e8d85661ef75fa950b49908b6ae937974ca5d` / tree `b2217118fafe18d25102f88933cace4ed31e613a`，没有覆盖其他任务文件。
- 新ScopedBenchmarkManifest严格绑定TRAIN/HOLDOUT、scope、策略、桶及真实兼容组；prepareScopedPaid锁原批准原件，校验SHA/严格JSON及独立观察，拒绝已有charge/sample/执行证据后的追认。返回原事务绑定能力，不创建样本或授予支出；reserve五参路径在原预占成功后只建一条quote关联基准样本，四参普通路径不变。scope成本样本四列显式维护，命名锁预检/部分续作/重复幂等，历史样本不回填。
- 原TaskBillingServiceMySqlTest新增7项：新预占唯一样本/原charge重放；HOLDOUT真实零价；余额不足不留样本或charge；模拟外层分配失败整体回滚；跨事务能力/错误scope/错误候选拒绝；损坏/撤回/普通样本迟到登记拒绝；迁移续作/不回填/漂移先拒绝。夹具scope/config是合成数据，不能充当真实Agent测量或基准批准。
- 指定worker批次`cyf-rb-1123-scoped-paid-01`，原控制会话66207终态退出0。直接审计原XML **299通过、0失败/错误/跳过**，其中选中的钱包实库类20项；分层/fresh JAR/sourceUnchanged通过。worker175.660秒，含证据回传176.184秒，准备16.508秒另计。证据SHA `bf92d8d618385bdbeb6a80e96cc8e9e2171e127596f8e6d709254203bc148cc6`；JAR `2b5a3441920abd390f013496a6cd806358ca31ae8ad405280788c1521fdc194b`。原result/XML及audit.json在原任务同名批次，未回传重复大JAR。
- 详设§5.3.1同步实际实现。**未接通**：AgentTaskExecutionGrantServiceImpl共用validator仍调用四参reserve；必须接入独立范围/实际配置观察，不构造假Fresh、不复读manifest当实际事实。赞助scope、quote关联基准读者、实际执行/完整采集及后台核算发布仍未成套。真实范围上游、精度/性能、HTTP闭环与生产FULL仍未完成；没有生产DDL、部署或在途构建，不发布本中间候选。


## 2026-11-28 策略维护迁移预检与续作（292项通过，未部署）

- 上一目标轮为进展：API/Web SCOPED来源消费修复已验证。本轮复核两组件干净候选及原终态回执后继续，不重启已完成构建。沿实际后台链核实GroupStudyPolicy/GroupReviewedUsage仍图片专用、paid基准没有assignment准入消费者，以及旧sampleId=manifestSha/quote_id NULL读取限制；下一步需成套改准入、钱包单样本与后台读者，不用去掉NULL条件冒充接通。精确调用点记录在任务`generic-baseline-next-touchpoints-20261128.md`。
- API `03a28f2c6319baae79a7a271e74b97bc740917c3` / tree `e1a12aefa5bd99c7b2dc76d9f74cb37aeee2a89f`新增ScopedGroupStudySchemaInitializer，复用原schema-maintenance与usage-cost开关；没有新报价/受理配置。原批准/研究基础表是显式前置，同连接命名锁内先核原字段/身份索引/FK及已存扩展结构，再缺列补列/缺唯一索引补索引，完整状态幂等。原件、历史NULL选择、触发器不改；异常保留DDL部分状态，可重验续作，不声称DDL事务原子。
- 现有DatabaseScopedGroupPoliciesMySqlTest全量setup已从直接ALTER切到实际初始化器，新4项覆盖部分列续作/重复执行/原批准字节与触发器不变，错误索引在扩列前拒绝，错误列和原结构不自动破坏修复，以及两个实际JDBC连接在performance_schema观测到同时等待命名锁后顺序收敛。不是只用mock检查SQL字符串。
- `cyf-rb-1123-study-schema-01`原控制会话74859退出0，原XML审计 **292通过、0失败/错误/跳过**，其中15项策略MySQL用例；分层/fresh JAR/sourceUnchanged通过。worker210.281秒，含证据回传211.129秒，准备16.719秒另计。证据SHA `c02323fa1d2495d73e7ee4003e7efaa9ef5a2e4ba6c4a07d1e81e0f05557f784`，JAR `26ae5ae0bbc35a6db5feedde5925d5c7ff0b6956858831094a6daebaf1333e47`；原result/XML及audit.json在原任务同名批次，未回传重复大JAR。
- 只读生产information_schema确认研究/批准/组头基础表存在且原研究表只有4个旧字段，scope_input_sha及新索引尚无；证据`study-schema-production-catalog-readonly-20261128.txt`。没有读业务正文、没有执行生产迁移或部署。新维护类通过不代表正式策略选择入口或通用后台发布已完成。
- 整体目标保持：真实范围上游、通用准入/用量核算/发布、实际HTTP→预占→派发闭环、精度/性能及生产FULL仍未完成，不发布中间候选。


## 2026-11-28 普通scope报价消费（275项通过，未部署）

- 前一用户轮输出详设不产生开发证据；本轮首先轮询原进程62859，确认既有批次终态BUILT，未因观察中断重启。候选API `2790c253d6211f823c9a0e6cee12265344fbb736` / tree `c4b1f64a45499fce50436106ebed996b87b4c36e`。
- ScopedGroupQuoteInputs将真实确认范围、独立能力、已登记测量、真实资料、解析路线与已批准策略接入普通IndependentTaskQuotes；仅scope分支移除experiment依赖。finish复核相关事实及采用依据；新出现的兜底成本依据不临时改价。CandidateGroupOffers消费真实minSupport；未知/损坏/无权不变1文。详设§7.2.3记录代码责任及未接通边界。
- `cyf-rb-1123-ordinary-scoped-01`原XML审计275通过、0失败/错误/跳过；10项ScopedGroupQuoteInputsTest使用真实应用和模拟权威ports，11项策略MySQL测试包含NOWAIT锁冲突；不得合称实际普通HTTP闭环。worker174.723秒、含回传175.227秒、准备17.558秒另计。分层、fresh JAR、sourceUnchanged通过。证据SHA `471af45c813812cee0eab44f18ad0a3b473ed84e9e9534c4a9d41b9c6a39c127`，JAR `f8bdb67bf3ff67bcb3d0a273c0b7cff8d0768022a61484f7a713ecf91ce7603b`；原证据在任务develop-release-20261125-124421下同名批次，新增audit.json直接汇总原XML。
- 后续查到真实confirmScope存source=SCOPED，但原读取controller与Web点将只接受CREATE/RECONFIRM。API `b99a663211563e68fa4ce30723222dad7f68e14d`、Web `89810f4`精确增加该已定义来源，并保留未知来源拒绝；新增HTTP与前端实际消费者回归。API批次`cyf-rb-1123-scoped-read-01`原XML288项通过，0失败/错误/跳过（新增选入的需求类13项）；分层/fresh JAR通过，worker227.197秒、含回传227.823秒，准备17.006秒另计，证据SHA `11066a3fc5e39855e844c4c25fa796315ed2ae9da624455fc350eab7639070ff`。Web串行批次`cyf-rb-1123-scoped-web-01`worker已BUILT，原mochawesome 336项/334通过/2既有pending/0失败，新SCOPED承接与未知来源拒绝均通过；worker47.229秒，包SHA `322feb6e5a9ae4af3196fdc9ef4b67d2ed2b92f5d8517ed47aedbc20caf08f88`。原控制进程83981已退出0，含完整回传191.893秒；本地外层包、内部制品SHA及原result/mochawesome字节已复核，audit.json保存结论。不代表生产FULL或上线。
- 真实范围生产者、专业元数据、通用后台核算/准入/维护、SQL/HTTP资金派发闭环和性能精度/FULL仍未完成，无生产迁移部署。


## 2026-11-28 通用已批准策略发现（264项通过，未部署）

- 上一目标轮仅输出详设，归类无开发进展；本轮先复核API干净HEAD `99a766c017`后实现策略发现，不重复旧构建。候选`488582fba58dbe4a9f2803b5e30ac6da499c29c8` / tree `9599f4ef0d25b604b4e68e81a92410370f16435b`。
- 新ScopeInput基于实际范围形状/桶/解析配置生成不含policySha的查询身份；旧scope-group-1向量不变。ScopedPolicy固定声明集合/形状/规则/minSupport，桶定义摘要明确绑定不可变规格SHA集合，不填默认策略。原ScopedCostInputs/ScopedPrepared提供该输入，缺成本数据不伪造组。
- Economy内部ScopedGroupPolicies及DatabaseScopedGroupPolicies按128项索引批读原研究选择/批准原件，严格重算原件/策略/输入/组摘要，验证完整留出覆盖与既有误差门槛；损坏非兜底。维护select只消费已有批准，原事务CAS/delete+insert触发旧/新组失效，相同选择幂等；没有新增HTTP审批或批准生成器。原研究表显式扩scope_input_sha及唯一索引，旧行NULL，不回填、不改原触发器。正式维护迁移的预检/续作及调用入口仍未接通，不冒称生产DDL可直接运行。
- 指定worker批次`cyf-rb-1123-scoped-policy-01`已终态BUILT/退出0，原XML **264通过、0失败/错误/跳过**，包括10项新真实MySQL策略发现/选择/撤回/替换/回滚/批读/旧行迁移与锁等待用例，另新增1项纯领域身份测试。129输入确为两次读取且EXPLAIN使用study_by_scope_input；原任务、能力、钱包等必要回归仍运行。分层/fresh JAR/sourceUnchanged通过，worker250.393秒、含证据回传251.149秒，准备18.076秒另计。
- 证据SHA `ba7d14f59e3138fe157ff6022eeca63c346ccf968c1a924d65254944d49544cb`，JAR `099965bbb80e758d6b6ab85605a5e33d2d87e5103c047413f98c1519f1801f10`，包`f0bfeb8e58ce21cd1d008a2d8091b0bbdf763e7ce412c5f21a9c72166e70a916`。原result/XML/审计在既有任务develop-release-20261125-124421下该批目录，未回传重复大JAR，无存活构建，无生产迁移/部署。
- 详设§8.1.1同步字段/选择/全零误差规则，并纠正普通Fresh已携scope却仍写“未携带”的过时正文。此轮解决查找策略的循环依赖，但普通IndependentTaskQuotes新消费者、真实范围上游、通用基准/完整核算/后台发布与性能精度/生产FULL仍待完成。下一步必须将实际能力/规格/元数据/登记配置/策略发现接入普通报价prepare/finish，不宣称单个发现服务已构成完整报价。


## 2026-11-28 成本无关的能力事实与注册身份读取（复验253项通过，未部署）

- 首候选`e79d38ce425e9e0e5c095aa5ba710c1d2a63315b` / tree `9bcb5305aaf1a3377b45ccafaecbc71f1b7b58b7`：原SkillManagementService提供quoteCapabilities/lockQuoteCapabilities，原costProfileBindings改为复用同一实际安装/批准规格投影。按原件中的真实技能名锁managed-state；已启用且原安装交付过的能力绑定不依赖成本报告。禁用/失效/撤回不提供能力，单项集合不证明组合执行。ScopedPrepared.configuration暴露同次选中且完整解析的成本配置，便于真实configSha签价追溯。
- `cyf-rb-1123-capability-facts-01`真实worker终态FAIL，原XML168项/1失败/0错误/0跳过；失败发生在新增夹具重新启用技能之后仍断言能力为空。实际正确语义为能力恢复而此前撤回的成本报告保持撤回，不能为让该错误断言通过而让代码继续抹掉能力。已保留原失败、XML及归因，证据SHA `b3f12e66f7cc660e1451d692ac2c5fbde97d0d0b101f636507cc5c45e2d6b058`；控制总worker阶段176.129秒，原构建result148.543秒，不冒充整批通过。
- 后续候选`99a766c017a893f36acc72f03225b6323aa9442e` / tree `4625d431af07635d1728dfa8a98658e2799be725`修正上述测试，同时新增RegisteredPricingProfiles.readCapabilities，复用每128候选的有序Runtime身份SQL但不引用pricing字段。返回身份/fence及能力集，成本报告缺失/空/撤回不影响；成本原读取仍校验hash并拒绝损坏。精确provider/binding及域隔离保留；原能力锁、注册读和成本读都使用同一技能责任层。
- 扩展原真实安装→认证登记用例：成本迁移前查询能力、错误provider/binding/client、空候选、无事务锁读拒绝、报告撤回/损坏/空报告不抹能力；技能重新启用恢复能力但不复活旧成本序列。技能状态/规格撤回/产品批准撤销三类MySQL实际等待锁断言分别作用于成本读、独立技能能力读及注册能力读，不将一个测试内新增断言算作多个测试。复验批`cyf-rb-1123-capability-facts-02`已终态BUILT/控制退出0，原XML **253通过/0失败/0错误/0跳过**，分层/fresh JAR/sourceUnchanged通过；worker229.710秒、含证据回传230.429秒，准备18.772秒另计。证据SHA `e2d0d9026f57a949a1d9022456dbd96e7f83b9c1c3f44cf133f802618e75f5e3`已复算，JAR SHA `b5d4198a62100efd50f8f4f2f551401447c46e00ef014a1d22bf64d4310f6e92`；测试覆盖数据库及原注册消费者，不是普通报价入口已接通。
- 未生产DDL/部署，普通IndependentTaskQuotes仍未替换experimentSha旧输入；能力投影是通用消费者的必要权威输入，不等于已完成在线签价、策略发现、基准准入、通用实际计量、精度/性能或生产FULL。详设§4.2.1同步边界。


## 2026-11-28 Web固定价文案及有效报价默认选择（候选已测，未部署）

- Web `a29a5e19a504f136f32b69988e06a2fb51c2cd3f`统一固定价文案，CAPABILITY_MISMATCH显示不能承办，其他无价不泄露模型单价/计量/样本等技术原因；不构造客户端1文，不改服务端报价有效性校验。原型移除首次交付方式及其模拟状态，既有规格改为选人前批量取价。
- 后续候选`f18ab8c72ba810c90f809fb0541bedc9d372e195` / tree `04693c20405269c01bd062696b06193bea00a642`使默认推荐只消费当前READY批次有效报价；完整候选保留，手选不被刷新覆盖，无价不确认。budgetIds仍独立于选择；移动matterAgent观察器到预算computed声明之后避免初始化时访问未声明变量。
- 原四组业务回归及Web必要基线在指定worker验证：文案批`cyf-rb-1123-quote-copy-01`原mochawesome共274项，272通过/2 pending/0失败，构建打包成功，worker44.877秒、含回传183.872秒。包SHA `769ee23a2faea83999c20ce8fe5d296568a16e621e3db1d9246510d109370f43`，外层传输SHA `e7544e675d2ddafe409ff493ecbcc3975d20770ed5066c52a1e984f85a8045cf`均复算一致。
- 默认选择批`cyf-rb-1123-quote-selection-01`远端原报告275项，273通过/2 pending/0失败；新增实际Vue挂载用例验证第一位无价改选第二位、保留无价候选、手选/换选不重取价、旧版本失效、全无价不默认、不派发。两项pending均为既有原生横竖屏入口测试，不能算通过。远端result已BUILT；控制等待进程退出143（信号来源未查明），已按原systemd单元确认终态成功，仅接续同批回传，不重跑、不改写原中断事实。回传已完成，逐项核对原报告275测试/273通过/2 pending/0失败；worker 44.783秒、按原启动时间累计含回传217.822秒。包SHA `7700a11027d5f304ec5181f42b13300ca7f042b23413a68d6a80b4e4dbb08651`，外层传输SHA `6acf02bbf76ee9eb3ff34fbba94fda982e339ab3fcce3b74329bba2daa9a0971`与原回执复算一致；sourceUnchanged=true。原中断记录保留，没有重置本批计时。
- 本地Chromium真实打开离线原型：桌面正常固定价、390×844移动端首位不可承办改选下一位及全不可承办禁止确认。CDP测得innerWidth=scrollWidth=390，无横向溢出；DOM断言确认文字/disabled及无首次交付方式，保存截图。初次CLI窄窗口截图发生视口裁剪，未拿它冒充移动布局通过，改用真实device metrics复验。这里只证明原型，不是生产页面或真实API闭环。预览服务已停止。
- 证据位于既有任务根`develop-release-20261125-124421`下上述两个批次及`quote-ui-preview-1128`；详设§10.4同步实现边界。未迁移/发布生产，未执行生产FULL。普通报价仍从experimentSha选择旧输入，prepareScoped尚无生产调用；下一步必须贯通通用配置/权威策略/普通报价消费者，而不是继续以UI切片声称整链完成。


## 2026-11-28 配置锁读接入技能状态与已发布规格（253项通过，未部署）

- API候选`80b0c1a817`：原RegisteredPricingProfiles锁读调用SkillManagementService.lockCostProfileBindings，原调用方事务内有序锁采用的技能managed-state；已批准版本/不可变绑定/能力规格以原连接SQL批量FOR SHARE复核。prepare与注册继续原非锁读取，不新增外部请求、安装授权或报价服务。
- 新锁读复用原installedAuthorization/validInstallation及版本绑定解码，不另建权限规则。Mapper复用同一SQL常量提供锁/非锁两个入口；128项批读保留，非法版本/损坏规格仍沿原责任层错误处理。外层任务/关系/Runtime身份锁和完整普通报价接入仍未完成，不能以此切片声称整链已核实。
- 既有真实安装→认证登记测试增加锁读竞争：分别启动另一个MySQL连接停用技能、撤回规格、撤销产品版本批准，读取performance_schema确认请求连接真实等待锁，再释放原事务并验证竞争更新完成及回滚。另覆盖无事务锁读拒绝；mock资金夹具同步显式模拟新增责任方法。worker批次`cyf-rb-1123-scope-auth-lock-01`终态BUILT，原XML **253项通过、0失败/错误/跳过**，上述3类实际锁竞争断言随原安装/登记用例执行，不将新增断言膨胀为独立测试数量。分层/fresh JAR及sourceUnchanged通过；worker207.902秒、含回传208.634秒，准备20.828秒另计。证据SHA `34b0432dc0b4867ab270fcd83fb88887163c5ad4245fddd4757e0b7c6b8e9263`，JAR SHA `ae11fe6ec75f869866089cb009bb0c9d20e9bd1cc4b54a857ef1e42b5d80d06b`，包SHA `bf7e2d7157f974bee6fa1f6ea8cbe8f7394683f11b5dd1d6497d98fa9b6f0765`。完整候选`80b0c1a817404f71103f653d938b467d8a17a89c` / tree `759ecb59b4897e831cd6e4b78a3367834e54c423`；控制进程退出0，未生产操作。

## 2026-11-28 原批量报价器接通用scope快照（253项通过，未部署）

- API候选`6834255172c697210dfa41ea7c10f74d01ee0f0d` / tree `bc1ff3c7e483c02ec0fcc04a86df7c02bfe49186`。原CandidateGroupOffers扩展ScopedGroup和Unavailable，仍用原GroupBudgetQuotes及TaskBillingService，不新建报价服务。prepare按完整候选集合、scope能力版本/依赖形状检查，去重组键一次读取；新scope禁止采用旧图片ComparableGroup。
- issue为有scope的均价和1文写ScopedWrite，私有scopePin、完整均价依据及配置追溯保持，不制造执行承诺；只锁实际均价pin。不可承办项无报价/金额，完整响应顺序不因少写价格行错位；全不可承办批次不读统计、不写价格行，原intent事务保存批次。
- 新增两个实际应用服务测试（mock价格/钱包port）：组合整单均价共享一次查询、混合不可承办/缺成本1文/均价、scope快照和无假执行承诺、锁先于写、不可承办不写、部分形状/缺scope拒绝。与已有13项真实MySQL钱包用例一起由worker批次`cyf-rb-1123-scoped-offers-01`验证，原XML **253项通过、0失败/错误/跳过**，TaskQueryVectorsTest共13项含两项新增实际执行；分层/fresh JAR和sourceUnchanged通过。worker225.268秒、含回传226.175秒，准备23.801秒另计。证据SHA `b672d8a0fbb0fe292abcd3417d24789128ab3a4eb8803e07e18ff87d4edeacc8`；JAR SHA `54c6aa70b093cc473ad99b714eac8925bacf47a18ad226557c0a210325d8a42b`；包SHA `ff7716f1aeb686dd7c4c4323e075c989f20de7e7aa46d604f060d0048f46e25b`。控制进程已退出0，API工作区干净。不能把端口测试说成真实跨模块事务联验。
- 新CAPABILITY_MISMATCH业务原因的前端文案尚待同步；普通IndependentTaskQuotes仍旧实验输入选择，授权scope输入生产、真实策略批准/发布及finish锁未完整接通。该候选不能独立部署，整体上线/FULL仍未完成。详设§7.2.2同步实际职责和边界。

## 2026-11-28 普通报价上下文保留已确认范围（251项通过，未部署）

- API候选`9b0448bf045a0a1bd899dee7589be6fa55f48aca` / tree `2c3ed6bce5516a2f0b8be57a97246b1eeae3bfd2`。`TaskQuoteIntentService.begin`把任务锁内读到的ConfirmedScope传给Fresh，withFacts保留原范围；finish沿原任务/批次事务核对范围未撤销或替换，再进入writer。原`QuoteFeaturePreparation.localFacts`唯一检查范围与需求修订/摘要、固定资料目录的一致性，不重新抽取正文、不调用Embedding或Runtime。
- 新回归经过真实begin/finish方法和模拟原事务port，验证范围传递、正常签发、同版本错误投影丢scope时writer不执行、资料摘要变化拒绝及损坏修订拒绝；这是应用编排测试，不冒称真实MySQL范围变更竞争验证。原TaskQueryVectorsTest全部11项本批执行，包含原重放/冲突和报价批次回归。
- 指定worker批次`cyf-rb-1123-scope-intent-01`原XML **251项、0失败/错误/跳过**，分层/fresh JAR及sourceUnchanged通过。worker194.899秒、含回传195.492秒，准备34.037秒另计。证据SHA `fd070dc5345f947261ef3ac528d4abe1b62a038690a03bcf6cbbcf25d7b81334`；JAR SHA `228207092d43df893a10ac8d3493b189bdc36e0e2df2833d13027b07908d2c03`；包SHA `cce03f207784fff021dd79de071bb903efce590b93d24ffc130ee54c23d49fed`。控制进程退出0。
- 仍未切换IndependentTaskQuotes的旧实验选择及CandidateGroupOffers写入；本切片不将普通文本伪造为已确认范围，不新增生产阻断或执行资格。下一步为现有报价消费者接ScopedWrite、当前能力/规格授权与通用策略/基准的真实读取及finish复核。整单采集、基准准入、真实上游、精度/容量、整体发布和生产FULL仍未完成，不部署此部分链路。

## 2026-11-28 scope固定报价与原钱包/样本事务（最终240通过，未部署）

- API首批`422dbd3f0f5afd8fecb60943335de2dd1cd42df0` / tree `3015730c2eb46ceb00fc71e9c1faf27422444af8`：新增Economy私有`ScopedTaskQuoteSnapshot`，完整scopePin、显式mean/fallback联合依据、测量追溯pin与独立可选执行承诺。真0与1文同schema，均价只最终取整，金额/binding不一致、未知依据或DECIMAL溢出拒绝，不降为1文。内部新增COST_INPUT_MISSING分类不作为用户文案。
- 原OfferWrite/storeOffersBatch接入ScopedWrite，继续原分块写和事务；reserve按实际存储schema选择样本而不是按传入ID前缀。scope快照解码验证金额/绑定后才动钱包，沿原payer/修订/charge幂等；新样本与HELD同事务，scope规范事实摘要替代伪向量，history_group为空，不自动共享/训练。原resolved视图对新JSON原样返回。
- 原heldInitialCommitment/ConfirmedSampleMapper读取新executionBinding，无该字段则无承诺/未知配置，不从pricingProfilePin或均价拼造图片执行依据；capture后的样本仍可读。新增真实MySQL覆盖108报价、均价/兜底/真零、预占重放只一条样本、验收锁价、释放退款、独立承诺及第4分块重复键导致整批回滚；错误payer/绑定、存储金额损坏零扣款。
- 指定worker`cyf-rb-1123-scoped-wallet-01`原XML **231项通过、0失败/错误/跳过**，其中新scope资金3项及旧inlineMean1项均真实执行；分层/fresh JAR通过，sourceUnchanged=true。worker218.872秒、含回传220.066秒，准备28.935秒另计；证据SHA `ee8cf5ba7d8877bbf29feff8f47f9b17555cd579b58f118b62eabdc4ff7e663c`，JAR SHA `440f4852135f48a6a2664f24daba24402705511a55fcb6f5d32023352216b80a`，包SHA `1e2f6f39aaf2eeb6914efeeac7bee7cd10eeaf5c080e8b8245982a7d2a77d004`。
- 后续候选`780e89a831`补充组键/最终均价不符、错误兜底原因及超过30位小数边界断言；第二批同时扩大原payer/零价/重放/并发接受等9个资金回归。第二批已终态失败（worker82.760秒），扩大原资金回归发现新增schema读取调用Jackson3 MissingNode.asText()未提供默认值，历史无schema的原权威快照无法读；不是新scope快照测试失败，也不能因不兼容旧客户端删除历史资金测试。已记录fail归因，候选`1ab2c821b547aca8f21a01f64dbbc40544b012db`在两处读取明确采用缺省null，不重写旧快照；第三批沿原全部扩大选择器复验240通过、0失败/错误/跳过，含回传136.538秒；原失败证据保留。后续损坏防护已提交为`3c91702f0e7608c60e8b50ea4ff2d1595bfd50ad` / tree `18d262ad4158758651c18fd6ed1c56a808db318e`：已存tq_s1快照丢失/改变schema不得冒充历史记录；真实MySQL断言零扣款/零样本。第四批`cyf-rb-1123-scoped-wallet-04`终态BUILT，原XML **240通过、0失败/错误/跳过**，保留13项钱包回归，分层/fresh JAR及sourceUnchanged通过。worker148.052秒、含回传148.889秒、准备32.140秒另计。证据SHA `0f5e61887fbdaef614367b5efd5d39a811690ead2780d6a3b989d63ec63c2c12`，JAR SHA `15af67d51cd95eacd7b36cf52354b91af756a7a7b5af111c077495322238d6f5`，包SHA `eba9384f110734e8bd4f6d5a7ea4ffe905fd342d895dda2d57000bcf92407e01`。两批原证据均已校验摘要与XML，第四批控制进程已退出0，无在途构建。
- 未生产DDL/部署。尚缺普通scope报价编排、上游真实确认、通用基准准入专用列/消费者、完整实际采集与统计、性能/精度及生产FULL；本样本登记只沿已有字段引用scope快照，不宣称§5.3基准迁移或完整READY核算已经完成。详设§10.2.1同步实现/未完成边界。

## 2026-11-28 通用整单范围分类及批量路线消费（扩大验证227通过，未部署）

- 上轮Runtime报告切片已验证，本轮转向详设§4.3/新增§4.4的普通报价准备基础，不继续扩张图片实验输入。API首批候选`f5b4245435af340cc261bb22092962101cfa3d38` / tree `cc4f6c3c8d14f8c2c51c2fb6594dbfd265ac94c6`新增Economy `GroupMeanPricing.ScopeSlot/ScopeGroup`及Agent `ScopedCostInputs`，复用已有规范编码、能力声明分类、profile优先级及后端解析配置；无模型/Runtime/历史样本读取。
- 组键绑定完整有序能力/规格/依赖形状、每项桶、策略与真实配置语义，不含事项/item/owner/安装身份；Python独立编码461字节向量冻结于详设。缺成本元数据不提前结束后续业务字段校验；完整组合不能由单项profile并集替代，规格SHA漂移拒绝，实际上下文变化分组。
- 指定worker原构建入口`cyf-rb-1123-scope-classification-01`：原XML **224项通过，0失败/错误/跳过**，含6项新ScopedCostInputs和6项GroupMeanPricing（新增1项互操作/不可变性），保留原217项覆盖；分层/fresh JAR及打包通过，sourceUnchanged=true。worker226.537秒、含证据回传227.246秒，准备29.330秒另计；证据SHA `55da708db32ee16565449fad6054b953aa5118668503b6bbe863c42ce65b98ab`，JAR SHA `73b3332af3c63e0896aecb04c4181c076c724d9efb17aa7b9c0644f5345ee9d4`，包SHA `b77040724a9636c0ee52fd0ecc6fa24285845ba105272e2ff76d37816255be22`。未部署。
- 后续候选`ca6e00c635`在原`ResolvedCostProfiles`增加prepareScoped/group/recheckScoped消费，把已确认范围分类接到真实原路线port；新增108候选共享一次路线读取、无测量候选保留、未选配置不锁、所选路线缺失不换计划及分布外零路线读断言。最终固定候选`ca6e00c63595034082f872e730df70bfcceb180a` / tree `1ddc50b925647e283f7c8228829569bc9e96f5dd`在新批次`cyf-rb-1123-scope-classification-02`验证完成：原XML **227项通过，0失败/错误/跳过**，其中原ResolvedCostProfiles扩为9项，三项新增批量消费断言实际执行；分层/fresh JAR通过，sourceUnchanged=true。worker190.104秒，含回传192.043秒，准备26.858秒另计；证据SHA `5cee5283575a37c0327082368b27f525c0e276cfaa1994fe92f64023a594a1ae`，JAR SHA `caf2548ca3a7de3d79a0be81c716a19768ed7ad7222f284221dddbe85f1a7217`，包SHA `05ce48b046691fb4375a88247544d44b60b1c0a3b441b80c30c8398bb23c4129`。两批均终态成功，未生产操作。
- 普通TaskQuoteIntentService/IndependentTaskQuotes尚未携带新scope，基准与新钱包快照未成套接入；本轮不是完整普通报价通过。详设明确领域/服务局部与最终调用链边界，不发布半链。

## 2026-11-28 Runtime通用测量报告生产及注册传输（1014通过/10跳过，未部署）

- 上轮只输出详设，无代码推进；本轮复核保留的Runtime修改后完成原资源适配器测量→已安装单槽位profile→原认证注册报文的切换，未新增报价RPC。固定候选`3f4c1d1fd2a7ea014907448dc6f38204cb5dd8fe` / tree `086ec550af816e4a033f5579448f220e5cd99b6a`。
- 通用报告不再上报图片定价channel/tier或四种输出执行proof；真实派发仍保留原输出绑定验证。单槽位生产者验证稳定排序、配置修订、移除/恢复及完整容量，不凭技能并集推导组合。原注册适配器使用COST_PROFILES_V1与会话内sequence，非法/不可用测量发布空报告，重连重置；成本证据撤回不等于执行权限撤回。
- 新增真实传输适配器测试消费与API相同的不可变fixture，验证报告完整字节语义、同内容不升序列、变更/非法测量/恢复、主体隔离及新会话代次。socket/HTTP/引擎测量是合成夹具，不是实际API网络联验。原适配器测试继续验证四种输出的真实派发绑定。
- 指定SSH worker原builder批次`cyf-rb-1123-measured-producer-runtime-01`，短同盘输出`/home/isp/state/cyf-local-build/mp01`：原TAP **1024项，1014通过、0失败、10跳过**；新注册测试1016.821ms，完整测试208.071秒，worker测试/打包212.935秒，含证据回传214.871秒。证据tar SHA `094cc7087110e78200750fea112c777cda20b39e6cd8589927d04ced248467ef`；包SHA `95fce098ea921a8f65dfb02ea7694196f8b0cd93e3fa26797a3f8a8fb15b8fc8`，604241字节。构建已成功终态，包未安装、无生产DDL，旧失败与跳过不重标。
- 详设§4.1.6同步实际落点和限制，专题文档检查通过。仍缺其他资源/组合完整采集、普通scope报价消费者、整单基准与新资金快照链路、真实上游及发布FULL；当前只有原完整资源适配器能提供真实测量，不把通用codec等同于任意技能已接通。禁止发布半链。

## 2026-11-28 通用报告接入原认证登记（扩大原链217通过，禁止半链部署）

- API固定候选`233780ac31e8b890fbb3b3760e3a928720c5a031` / tree `7c17c70b04d28405566fbad204c969072f850c7e`：原WebSocket认证事务沿原port进入新codec与安装授权投影；未新增注册路由、持久状态机或旧wire兼容分支。
- 原序列/fence/同代冲突不可复活保护保留，增加完整报告的当前安装能力绑定消费；批读同时验报告语义SHA和行sequence，offline不撤回，不接受Runtime自报channel/tier。
- 实际技能发布→升级安装测试新增真实认证注册与SQL读取、低序列忽略、同序列冲突、恢复、错host/owner、格式错误不抬序列、事务失败回滚、禁用后同序列不复活、规格撤回、损坏拒绝及空声明；包/Runtime在线探针仍零交互。原大报价测试夹具改新报告构造，明确新测量不能伪造旧图片执行proof；其整个实验/计价消费者仍待迁移，不宣称已通过。
- 核实原TEXT不足1MiB协议容量，新增显式MEDIUMTEXT扩列SQL及>64KiB合成报告实库/重复扩列检查；未生产DDL。整链切换还须明确退役旧私有配置缓存。
- `cyf-rb-1123-measured-registration-01`在指定SSH worker经原plan-only/串行入口完成：原XML **216项、0失败/错误/跳过**，包括新增真实安装→认证登记的大报告/事务断言（合并在原发布实库用例中，不虚增测试数量），分层和fresh JAR通过。worker229.942秒、含回传231.134秒，准备45.969秒另计；证据tar SHA `7b3160df0ce5bd1239faf6a56f7352904be4b14f93f44209e53c18067ccc2a71`，JAR SHA `4526e8415e7f9bfcd00f0c8bff099605ab13a6acb62a57ce1d1284d1f2cbf427`，包SHA `4ce964d01f0b3be747cd2d04984dce4317838828f7378276c691c10e6ab37073`。原大报价fixture不属于首轮selector；源码复核补齐其Collection import后，候选`8948574378`在第二批增加原`explicitNativeTaskIntentFreezesOnlyExactOpenInputsAndCandidateWithoutDispatch`，验证原注册epoch、任务意图及相关HTTP流程。第二批固定候选`8948574378185045ec9c65ab438b5854d047c5d7` / tree `cbe517acd9ee6fe20f8f5fb9d082fd2bcaf1b9f3`完成 **217项、0失败/错误/跳过**，新增原完整意图/注册隔离/HTTP回归17.617秒，分层及fresh JAR通过。worker161.507秒、含回传162.122秒，准备29.877秒另计；证据tar SHA `4d06cb106e11b3d63a505320a7cae760317fba75f646a751508ff781b4fafb03`，JAR SHA `9c4d1c7d522fae826b8628661c0283aa215d896a10b96cee16b476daa442a436`，包SHA `c9f48bf728192a80c5e17e5231d0bb0b0f8c3fcaece160332234bad3ff3331dc`。没有运行中的本批构建；API/Runtime工作区干净，未生产迁移或安装。Runtime实际报告生产/发送、普通scope报价、采集及资金链尚未成套接通，不发布本中间候选。

## 2026-11-28 Runtime资源引用交付缺项修复（1011通过/10跳过，未部署）

- 上次目标轮仅输出详设，没有推进代码；本轮重新核对实际失败证据、工作区及现行责任边界后继续开发。
- Runtime候选`3e4623b45043c16c889df0effacd93053ac6d5b5` / tree `e37987b6ac57d06700efb8039c2f9f69825ce8ea`：将`metered-cost-route.mjs`补入原`EXECUTION_PAYLOAD_FILES`，保留载荷导入闭包校验。原统一目录测试实际导入collate后的模块并检查来源引用字段、namespace归一化及不可变性，不以直接源码导入替代交付验证。
- 复用原Runtime builder与选择器，在指定SSH worker新输出`/home/isp/state/cyf-local-build/sr02`执行`cyf-rb-1123-source-route-runtime-02`；原sr01失败和证据不覆盖。该批已终态FAIL：1021项中1010通过、1失败、10跳过，含回传211.098秒，tar SHA `a269daf7b321c61cffcb7d2a936f66331792d1970137b65e62a251b175f7632c`。原12个载荷闭包失败已消除；新增动态导入断言放入原无依赖目录夹具，转递导入需要ajv，故失败。已登记原失败，将动态导入移至原带依赖链接的collate引擎夹具，目录测试仍保留清单断言及无依赖/私有文件保护；未删测试断言。修正候选`03ea74cb41d57a609527405fa3c07e5af8f16e06` / tree `0587baff326ff6acd48f8f73c4ab64bd3a6d0001`在新sr03输出复验：1021项中**1011通过、0失败、10跳过**。实际collate模块导入两种引擎夹具和目录闭包均通过；原跳过不冒称通过。worker208.958秒、含证据回传213.931秒，证据tar SHA `b0ea8164af8a9e3c11826d81098e6fea4dffccfe0e7702a0dcfe965b0f9eb13d`，Runtime包SHA `e739439e1481bfdb971d6298d6bbb1559371e0148d97dbc8994f2b188b553492`。本机只回传证据，未迁移、未安装，原两批失败保持FAIL。
- 文档检查更正：前两次全局check-docs均为FAIL，而非PASS；全局回归手册引用的历史`full-r5/report.md`、`full-r5/verification-summary.json`已缺失。专题check-docs为PASS，仅证明本地导航；不重建过期证据、不改无关文档掩盖失败。原日志在任务根`source-route-docs-check.log`及`skill-cost-binding-docs-check.log`。
- 后续仍需完整接通真实测量生产者、认证登记、普通范围报价、执行采集及资金消费者；本修复只恢复候选交付闭包，不授权发布半链。

## 2026-11-28 安装规格批读及实际资源引用来源（API通过，Runtime验证中）

- API候选`9ccea7c393aed1cf633487850f206d17e294e0f7` / tree `7f24a5e1b9529336b565c5df85048c67153ea961`：新增原技能规格责任层`bindingsForVersions`及Mapper批读，单版本原入口委托；costProfileBindings先筛合法安装槽位再按唯一版本128项一批读取，未增加每候选Runtime请求。保留摘要/身份/撤回/32绑定上限，页面内复用解析，不缓存跨主体私有响应。
- 批次`cyf-rb-1123-binding-batch-01`原XML **216通过，0失败/错误/跳过**，分层及fresh JAR通过。包含15项确认范围实库（新增129版本真实MyBatis分页/精确域及撤回/损坏验证）、6项规格单元、真实发布升级安装消费者及5项retained专项。选择器不再重复执行子类继承的84个父类测试，本轮实际修改落点和原189项核心/存储/HTTP/鉴权基线仍覆盖；没有把上轮失败或跳过改成通过。
- worker197.996秒、含证据回传198.730秒，准备30.220秒另计。证据tarSHA `bec00ac3dac86c2ee5340530a431fde5eb0ba4e5a2d81ecfdc6eefeae4f4ad41`；JAR SHA `c827b0c4388a5aa0c5822eb361469beb616f00ea065e555896d98cb3e6ba211d`；包 SHA `cd62dbb3fd6c1ab635adcdf8668a835ff0cf798d15e687b2ab49d989fa348abd`。未生产迁移/安装。
- Runtime候选`78defc7`：统一真实计量namespace生产，保留原始摘要字节；固定资源适配器在既有调用前预约写入真实CostRouteReference，不带权威计费channel/tier，不新增请求/fsync、不改现有外部回执。新增源引用与旧codec组合及实际私有store/模拟网关调用测试。批次`cyf-rb-1123-source-route-runtime-01`已失败：1021项中999通过、12失败、10跳过，含证据回传208.993秒；失败均为实际collate载荷缺少新模块触发`RUNTIME_PAYLOAD_IMPORT_MISSING`。证据tar SHA `7bc7c9759e61188e49954a7678c54055a590afbaf9b1436a8f44678ef5e68f8f`，原FAIL保留，已通过编排器登记归因。
- 详设§4.1.3/4.1.4明确边界：当前认证登记、普通报价及通用采集消费者尚未整体切换。新的来源事实不是全收费覆盖，原特殊适配器不会因换标签变成任意技能通用采集。仍不得发布半链。

## 2026-11-28 安装语义成本绑定复用技能原权限（362项通过，未部署）

- 固定API候选`3c768c847f76144d70eeb934bc1900b3561554b4` / tree `d6210fb0e7c8a207cab88b05fb9b0640a95768dc`。`SkillManagementService.descriptors`与成本准备投影共享原安装授权判断；后者不做包/manifest IO，不读Runtime目录、不等待在线状态。原描述符真实消费者继续使用相同校验，不另建报价侧授权体系。
- `costProfileBindings`精确核对已安装槽位、原交付quoteSpecBindings及当前批准有效规格，拒绝错误owner/client/runtime/host/包/版本/规格SHA、禁用及pending状态；当前职位来源沿原责任方法。只证明槽位安装与语义，不证明组合、采集覆盖或会话fence。注册/普通报价消费者尚未调用，批量及finish锁复核仍须随原链路接通。
- 真实MySQL发布→升级→安装测试增加上述断言、离线不撤回、规格撤回不撤销descriptor、零包/Runtime探针交互检查；原retained安装/权限测试随共享方法回归。批次`cyf-rb-1123-skill-cost-binding-01`在指定worker完成：原XML **362项通过、0失败/错误/跳过**，其中SkillManagementTransaction84、RetainedInventory89（含继承的84项）及原189项核心/存储/HTTP/鉴权基线；validateLayering和fresh JAR通过。证据根沿原任务目录。
- worker587.943秒、含证据回传589.100秒，准备26.058秒另计；未超过600秒单批上限，但未达300秒性能目标。实际计时定位到技能实库套件484.919秒（两个类重复运行继承用例），非模型请求或下载慢；未减断言/重标测试，本批不再重跑。证据tar SHA `5cfae0b822ab2fff090a1015842198c747e9abd8ce242253d3a4b4ebf9d094fd`，JAR SHA `c4a29187fc7a9b1914e4c16116c41757e3dd8dc595ea4b779cee6ac286bb4372`，API包 SHA `6fff72d78870d299106e2e94130745caf50eaab6e9eaa395db4ba999b1b7771f`。只回传验证证据，productionAuthorized=false，未迁移或安装；构建session已成功退出。
- 详设§4.1.3记录实际职责与仍未接通边界；文档导航检查完成，不代表全链验证。下一步接原认证登记/真实测量生产与采集消费者，保持原序列/fence保护，不把槽位通过当组合能力或全收费覆盖。

## 2026-11-28 测量报告与已解析成本配置分离（未切换实际登记/报价链）

- API `85a03f3046bd4e9dcf99c85ca1d8652a615a15a3`增加`MeasuredCostProfile`承接真实测量引用、完整槽位匹配和measurementSha；`CostProfile`改为后端解析结果，路线为`Route(CostRouteReference,CostPricingRoute)`，支持TOKEN/UNIT/有合同ZERO，不再要求所有机制具备channel/tier。完整路线集合必须与测量相等；私有摘要与公共语义摘要分开，映射改渠道改变已解析配置但不伪装Runtime测量改变。
- 原`CostProfileReport/CostProfileReportJson`与Runtime `cost-profile-report.mjs`同步改为routeRefs/measurementSha，不增加旧草稿wire兼容分支。两端读取相同合成fixture，文件SHA `3419557500d09cf52e7b0ea8e3c1811b06e389baff612c981e36353ed3d60acb`，规范编码1042字节；详设§4.1/4.1.1正文同步，不只追加覆盖条款。该fixture证明互操作，不是真实测量、认证或上线数据。
- 新`ResolvedCostProfiles`消费既有Economy批读port；prepare跨候选去重引用，缺任一引用不形成完整配置、不撤销承办能力。只锁定实际采用的映射，finish比较域/修订/摘要及路线；改版/撤回走原Stale，准备后新映射出现不追改兜底金额。存储损坏由Economy原责任层校验并传播，未重复实现摘要验证。普通报价入口尚未调用此服务，未将“有service”当作真实消费者整链已接通。
- 首轮API `cyf-rb-1123-measured-profiles-01`失败保留：两处新测试夹具错误分别是Mockito已有thenThrow时用when重新设桩触发异常，以及verifyNoMoreInteractions漏验证预期prepare读取。已通过原fail命令登记归因；修复仅测试、未删除断言或减少selector。新候选`2e462a5cbaf02ffeadca614f9adae77f3562e5f9` / tree `62163cd8037455950a0231d1b6235f7f9e5fa47c`复验。
- API第二轮`cyf-rb-1123-measured-profiles-02`：原XML **189测试、0失败/错误/跳过**，含测量领域6、解析领域4、codec6、批量resolver6及原路由存储/HTTP/回执/重价/鉴权基线；validateLayering/fresh JAR通过。resolver6项使用mock port，不能冒称其完整事务实库集成；原Economy MySQL映射/锁测试仍真实执行。worker61.873秒、含回传63.068秒，准备26.077秒另计。证据tarSHA `5cad3e774906d5a23644bbf1187f7ba4288ffc5f8f4430f717d0d3be8546a751`；JAR SHA `6442f88cf287be0e04de37e1fb27003684b921b9d3146770b7a42f8491177e36`。
- Runtime候选`c214e11811d5f32936d611c5e634cfb1eac5a6cd` / tree `cd938da2bd75dee9886596fce9a61d5fabb089c2`，批次`cyf-rb-1123-measured-runtime-01`串行在指定worker完成：**979项，969通过、10跳过、0失败**；跨端新fixture通过(ok313)，实际collate后模块导入仍通过。原10跳过边界不变（工具链/app-server opt-in、M3跨端ACK未接入）；worker190.259秒、含回传192.039秒，未将跳过记通过。证据tarSHA `50cd960e851f633e4e36c3c2eb799d13fd48b6c91a9ad20be9603957c4bb6954`；包SHA `a56204c2a47d880b12d47997f2c62f12de3fe2ee780d4f4d2b5105f3ddbe3c93`。
- 证据根为`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/`上述同名批次。没有运行中的本批构建；没有生产DDL/安装/发布，API/Runtime工作区已提交且干净。
- 下一步必须成套接真实生产者、认证登记与报价/采集：`agent-client.pricingProfiles`仍只产生旧图片proof；`execution-adapter.pricingReport`仍旧wire；`RegisteredPricingProfiles`仍旧parse/digest；`RegisteredGroupQuoteInputs`和`DispatchCaptureBinding`仍图片专用。`nativeMeteringRoute`完整覆盖目前只证明localArtifact和固定图片，不能改标签冒充通用覆盖。安装授权/已批准语义核验应复用SkillManagement原责任方法，不能仅凭activeRecommendationAuthorizations查询有行就认定权限/完整安装。D3–D5及实际上游/整单基准/性能精度/生产FULL继续未完成。


## 2026-11-28 计费联合类型收口到Economy core（登记整链继续开发）

- API固定候选`818fb8430df50b343b9d8bf6398bf745506bd404` / tree `740035afcf2fe9da275df17e43b2acb1a2f5415b`。将原TaskReferencePricing内的TOKEN/UNIT/ZERO类型归入Economy core `CostPricingRoute`；API继续负责价本快照读取。真实路由映射、维护入口、参考重价、组价本与历史估价消费者及其测试同步改用同一类型，未增加兼容别名或另一套路由类型。维护/存储重复解析改用领域canonical/fromCanonical，原业务字段/摘要语义不变。
- 4项新核心测试覆盖三种机制、原规范字节不变、未知/混合/缺字段拒绝和直接构造约束；新增实际参考价服务测试：明确免费合同不查询价目，但缺用量不能变成免费事实。并未修改运行配置报告，也未把引用映射补成实际供应商账单身份。
- 沿原`api-verify-route-maintenance.py`增加新核心selector，未新建runner。指定worker批次`cyf-rb-1123-route-core-01`原XML **167测试、0失败/错误/跳过**：含新核心4项、参考价服务18项、路由MySQL13项、维护5项、HTTP4项及原MySQL回执4项，另保留必要基线；validateLayering/fresh bootJar通过。worker81.946秒，含证据回传83.124秒，准备46.883秒独立记录。
- 原XML/log归档SHA `83a466855eb4a1acd88e5d5d0299024d333beb145ee207a8eb8b6433621f1340`；JAR SHA `94a8c75accf3f08b5745e1687f68a94f7d0c77b466db95dc132fe918c78f4327`；证据目录 `/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-route-core-01/`。仅回传证据，未生产迁移或部署。
- 下一步仍为同一D2链：CostProfile测量/解析分离并采用该联合类型、真实Runtime routeRefs生产及认证登记，再同时替换报价/实际采集消费者。当前CostProfile平铺route仍要求channel/tier；本次移除的是核心层复用障碍，**不是该字段问题或整个D2已完成**。后续D3–D5、真实上游/基准/精度/性能/生产FULL仍待完成。




## 2026-11-28 原授权维护入口接入路由映射（报价/登记整链仍未完成）

- API候选`1a1712f35d34c962cf0a5108b239da79f3da3a00` / tree `5c30f662de8eea1f5a619f49d8145799ec4ec752`：`ExecutionCostRouteController`沿原`ExecutionDomainController`鉴权、安装选择、model-maintenance发布权限、同owner变更与私有回执，新增cost-route-bindings的lookup/commit/receipt。`CostRouteMaintenanceOperations`将明确的TOKEN/UNIT/有合同ZERO或撤回映射到Economy原事务，禁止默认渠道/档位/零价。
- Economy新增维护专用inspect读取撤回修订；报价批读仍省略缺失/撤回。类型化Corrupt使损坏映射为503，冲突409。基于已迁移验证的utf8mb4_0900_bin，移除路由主键谓词上的BINARY函数以保留索引可用性；实库证明锁住采用映射时其他映射仍能提交，原大小写/域隔离保持。
- API批次`cyf-rb-1123-route-maintenance-01`：**162测试、0失败/错误/跳过**；13项映射MySQL、5项维护业务、4项真实HTTP适配器测试（执行权限服务为mock）及4项实际MySQL回执事务测试（含2项映射/回执原子提交与失败回滚），另含既有价格/鉴权/制品基线。分层与fresh bootJar通过，worker108.473秒，含证据回传108.870秒。JAR SHA `aa22cad69ed6dc2f6c3592bc38ad626bed38aeefadf1a9a64c3e52c26912bdb5`；原XML/log归档SHA `c66495cf5bee97922ac9fac7b658ae93b16969378d5d4e58830965f2d7775c4e`。无生产数据操作/安装。
- Runtime候选`22c391f57b1dacc4becda78d5b0cf6c1edcf6a45` / tree `c448c651317c547c4245c2ff2755565debe26ea9`：model-maintenance升级1.2.0，原lookup.py增加route-lookup/route-commit/route-receipt，经原execution socket；不读凭据、不用请求JSON作权威本地配置、不自动重试未知写入。增加真实隔离socket CLI用例及包安装测试版本更新。`cyf-rb-1123-route-maint-runtime-01`已在指定worker完成：**978项，968通过、10跳过、0失败**，新route CLI隔离socket和1.2.0包安装用例通过；原10跳过仍为原生工具链/app-server opt-in及M3 HTTP ACK跨端未接入边界，不称全量原生验证通过。worker193.750秒，含证据回传195.458秒；原日志/清单归档SHA `79b10d917e46a4e34de30f7b26bd1f8b82d73c23788326285e6093592a4f1327`，Runtime包SHA `94de675b888fb92864d59c88f05439a055e1404c49ffb8842ef479ee377ce6fd`。未回传安装包、未发布技能市场版本或升级生产安装。
- API与Runtime同一业务请求fixture原字节SHA `056156016f5888264063c85b5f59953ae90c547468084e3995842b5cf671a941`，分别由HTTP及CLI测试读取；不改冻结历史fixture。该事实不替代真实注册/报价跨端链路。
- 下一项是D2实际测量routeRefs→认证登记→批量解析→报价/采集消费者成套切换；目前仍存在旧图片登记及采集消费者，不能只换parse宣称完成。真实整单基准、普通范围生产者、精度/性能及生产FULL仍未完成，未部署。

## 2026-11-28 路由映射存储与显式迁移（切片开发，完整链路未完成）

- API提交`efb4005de080cb67c1eca7688e398d12ffbd47c3`新增Economy `CostRouteReference/CostRouteBindings/CostRouteBindingMapper/DatabaseCostRouteBindings`及两表SQL；`18e47cc08890951e79407e9d8fa29ea82fed9952` / tree `5588fb5ef49dcbf5b77cf58d58494d9b57deedbd`接入原schema-maintenance入口并补迁移预检。不增加owner键、本地JSON、模型默认渠道或隐式零价。
- 实库回归12项：命名空间/数据域隔离、不可变修订/撤回/幂等、TOKEN/UNIT/显式ZERO、129项两批读取、损坏/归一化依据错误、事务回滚、共享锁对撤回、竞争发布CAS、SQL与初始化器重跑、部分创建续作、字段漂移零新增DDL、外键缺失拒绝。两项并发回归检查performance_schema中的真实head锁等待，不用超时猜测竞争发生。
- 原失败保留：`rb-cost-routes-1128-01`任务夹具拒绝错误批次前缀，Gradle未启动；`cyf-rb-1123-cost-routes-02`SSH握手关闭，准备未启动，随后只读探针确认无活动unit；`cost-routes-03`JUnit泛型重载推断造成测试编译错误，显式Long期望修复，原XML/log已回传。
- `cyf-rb-1123-cost-routes-04`原XML证明135项测试通过、0失败/错误/跳过（其中新MySQL12项），分层通过；但调用脚本错误沿用控制机任务输出路径，worker根盘写满，bootJar及result/evidence落盘失败。**整个批次FAIL，不可发布**；Gradle异常末段因磁盘写满截断，不伪补结果。原XML/log通过流式回传恢复；仅本次已关闭失败JAR（110268416字节）校验SHA后移至worker任务数据盘留存，释放源文件，不清其他任务或缓存。
- `cyf-rb-1123-cost-routes-05`复验改用worker既有`/home/isp/state/cyf-local-build`数据卷，固定同一API候选、必要测试/分层/fresh JAR不减。**135测试通过，0失败/错误/跳过，其中新MySQL12项；validateLayering及fresh bootJar通过**。worker53.905秒，含证据回传54.235秒，准备另计16.347秒。原XML/log归档SHA `536292907b35d84d44411826db9cf00ed3159a26d697de83f115f50b5d474f9a`；worker JAR SHA `72d19775455ebc2d348ed514fe66f1e0db1a400b4bc6bc53998ed3d6f331da4b`。包未回传安装，生产授权标记false；切片测试通过不等于整链可发布。
- 证据根：`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/`下各同名批次；任务区仍受72小时退役规则。当前原维护操作消费者、真实Runtime routeRefs生产/认证登记、报价及实际采集整链切换未完成；D3–D5、真实上游和生产FULL继续待办，未部署。

## 2026-11-28 真实登记生产者核实出的路由缺口（待实现，非发布证明）

- 核实固定Runtime`34ce3413c3d99ceeea3d4a838e7877550067ba17`与API`c8765269f21ef66367b15b3207ddc95f1b942c41`：父模型只测得provider namespace/model；最终channel/tier来自旧`PinnedReferenceRoutes`私有JSON且含owner。现有model默认价目表不能区分同模型不同provider来源；实际Responses观察仍不提供供应商账单身份。
- 这是详设真实生产者字段来源缺口，不是补一个默认字符串即可解决。已在详设§4.1.2明确修正：Runtime报告实际routeRefs，Economy按域内完整引用解析受版本约束的计费路由；owner不参与。真实测量摘要和已解析配置摘要分离，未知身份不能伪装实际计量完整；缺合法成本路线不影响执行资格。
- 下一步固定为同一D2链路的路由引用存储/批读与维护、Runtime真实生产/认证登记、报价和采集消费者成套切换；不要继续仅增加无消费者codec后宣称D2完成。现有互操作和956项Runtime通过仍只证明原候选/范围，没有替新路由映射背书。本轮仅源码追通与详设纠偏，没有运行新应用构建、修改生产或部署。


## 2026-11-27 已安装私有配置测量与真实执行同源（完整登记仍未接通）

- Runtime候选`34ce3413c3d99ceeea3d4a838e7877550067ba17`，tree`f7ea90f5e5ed8fe7ab4b7aff2af72345ba0fa645`。原`resolveNativeSkillConfiguration`先核原命令中每个安装ID/skillKey/packageSha，再委托`resolvePreparedNativeSkillConfiguration`；注册准备可以沿同一个只读投影读取当前已选descriptor的配置，不构造假执行命令。此投影只返回内部私有配置、origin、search和摘要，不产生capability、组合能力、报价或执行权限；不得将含私有凭据的对象放入登记报文。
- 新增4项回归：准备与执行配置完全一致、调用方修改不改来源；准备成功不绕过执行绑定；仅选中的安装可读、不根据名字推测能力；网络/搜索/非法配置语义一致。保留原文件读取权限、scope、symlink、配置更新以及执行恢复基线。
- 指定worker批次`cyf-rb-cc01`：**966 tests，956 passed，0 failed，10 skipped**；worker178.196秒，含证据回传179.621秒。新增selector包括原native-skill-config与native-execution完整文件，不将增加的44项都称作新测试；10项跳过边界不变。受控打包完成，未部署。
- 证据目录`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-cost-config-runtime-01/`，证据tar SHA `0841009bd6f2661c3eeb6b24079730a31c98b7fb11fdf954294596415739dba6`，产物SHA `093a1efde16f249d3e8c0992d624546915ae4a82e447ba5e6c6b3339f491dc15`。
- 本轮消除了配置提前测量依赖假执行命令的问题，**尚未替换旧图片注册生产者和消费者**。下一步仍是D2同一完整链路：真实适配器测量/能力计划→COST_PROFILES_V1→原认证登记及安装规格复核→报价/实际计量读取；D3–D5、真实范围上游及上线FULL均未完成。不以本轮通过宣称通用定价已上线。


## 2026-11-27 Runtime通用成本报告编码与制品闭包（登记切换未完成）

- Runtime候选`1182839978a284049f67932f5dda053964d57265`、tree`777dce4aa32d5c73d59ea9dc37732ed36ed219b8`新增`cost-profile-report.mjs`：严格通用profile字段、规范数字字符串、完整有序槽位、去重路线/优先级、摘要、32/128/1MiB边界；纯内部生产codec不推测能力或授予执行权限。单会话reporter只在语义报告变化时推进sequence，无效输入不改变前代，空列表显式撤回。
- JS实测匹配API固定编码向量：配置SHA `8065776bbe21d93d2c0b4f7547921b7dc34238bcda64c12078273ee0e427a432`、报告SHA `4d5508e8c8cf0e02cfabbad11422e7a747f9a15e0e12dba90db17bc66721fed1`、规范编码1051字节；sequence不进入配置摘要。新增8项测试覆盖跨语言摘要、UTF8排序、异常后序列、依赖/安装变化、拒绝隐式转换/超界/稀疏列表与整体容量。
- 首轮候选`fc461efcd67fab05e0aab102484fec413727f4cd`922项（912通过/10跳过）但制品清单未包含新增codec，不能当作已交付。随后沿原`EXECUTION_PAYLOAD_FILES`补入模块，并在原真实collate夹具内动态导入输出模块验证；没有另造打包器。
- 指定worker第二轮`cyf-rb-cw02`：**922 tests，912 passed，0 failed，10 skipped**，worker176.249秒、含证据回传177.709秒；原34文件基线与安装管理3项selector保留，另加成本报告测试。10项跳过仍是原工具/opt-in及M3未集成项，未升格为全通过。
- 证据目录`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-cost-wire-runtime-02/`，证据tar SHA `e5b1754453e175cd8c44b29de5c32b95334537ee916d6dcd4c972a50ea5b9791`；产物SHA `595e57efcc7f2e13a51e288aeef03f6dacbc689480c099ef1f62f35cf7c6f525`。产物清单中的codec SHA与固定源码字节一致。只回传证据，未部署。
- **仍未切换实际注册链路**：`execution-adapter`旧pricingReport、`agent-client`真实测量、`RegisteredPricingProfiles`及原报价/计量消费者尚待成套替换。不能把codec通过当成真实配置生产、认证登记、通用报价或上线。后续从真实适配器配置/安装描述产生声明，不导入合成fixture作为生产证明，D3–D5完整目标不缩减。


## 2026-11-27 能力语义绑定真实安装交付（未部署）

- API候选`c8765269f21ef66367b15b3207ddc95f1b942c41`将已批准规格绑定接入原`SkillManagementService.describe`、升级目标、不可变授权和派发命令；Runtime候选`1ee93b10181e638a0ceae51145c64fcb3f22c6ff`沿原安装target保存并独立复制至descriptor。Web候选`4daa0e3f6f57c1449656ad8be264bd8c5f95fc9b`严格解析可选绑定但不展示技术字段。冻结跨端fixture保持原字节，活动schema只允许明确的附加字段差异。
- 指定worker批次`cyf-rb-1123-capability-delivery-01`：API原始XML **399 tests，0 failures/errors/skips**，含原84项技能管理事务及6项codec测试；分层和fresh JAR通过。worker429.133秒，含证据回传431.563秒，超过300秒性能目标但未超过600秒硬上限；事务测试211.624秒、bootstrap编译56.502秒，未以删测试掩盖目标未达。
- 同批Web **153 registered，151 passed，0 failures，2 pending**；两个pending为原小程序横竖屏入口用例，不能写为全通过。worker41.623秒，含回传42.688秒；API+Web共474.250秒。两端均未回传发布包、未部署。
- Runtime首轮已终止FAIL：914 tests，899 passed，5 failed，10 skipped；含回传180.510秒。5项均由测试UDS路径`.../cyf-rb-1123-capability-delivery-runtime-01/t/tmp/gss-hosting-owned-*/socket/control.sock`过长导致listen EINVAL，其中一项因此未到达原凭据断言。保留所有原测试和业务实现，后续使用既有builder的短磁盘输出路径重新验证，不重写原失败。
- 原始证据在`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-capability-delivery-01/`：API tar SHA `b57c754b52205626bb5e64a548bbfe3b7072d9c4886a8036e45baa6ad2cdf3a2`，Web tar SHA `4079dd7419a2bcf08e93287156a2c70b8bf99c4dd32c7a6d1c19da42816b167d`，Runtime失败证据tar SHA `df5ccd6fc645036d9310eb3b9c0c6e6b52301aa81793993f6f472164ffda5364`。这不是完整报价或生产FULL证据。
- Runtime第二轮短路径`/home/isp/state/cyf-build/rb-cap02`在测试前失败：既有builder硬链接依赖与该路径跨设备，原始错误`Invalid cross-device link`，含回传2.364秒；证据为同任务`cyf-rb-1123-capability-delivery-runtime-02/`，tar SHA `a96d35aa849ce64fc1caaa4fb06dd211ab47df7640fc772a9fd3cbc990893aee`。第三轮改为原依赖同文件系统下短路径`/home/isp/state/cyf-local-build/cap03`，不改builder、不删除依赖、不减少测试。
- Runtime第三轮`cyf-rb-cap03`已实测完成：**914 tests，904 passed，0 failed，10 skipped**；worker176.257秒，含证据回传177.627秒。真实ZIP安装→ACTIVATE→descriptor→重启保留语义绑定及防调用方篡改用例通过。首轮5项UDS失败全部消除，源码与测试selector未改。跳过项包含原工具链/原生app-server opt-in测试和未集成的M3 HTTP ACK项，不能称所有原生隔离或跨端用例已通过。
- 第三轮证据目录`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-capability-delivery-runtime-03/`，tar SHA `50b64a9e5c2ab8f50b77c18b2a095bb2c396bd53425f0373b9268c46aef27eae`；worker产物SHA `703edbfa391fef249733a6fbbae7427d79b9f9f71015080101b1552eccaa9076`，状态PACKAGED_NOT_INSTALLED。仅回传证据，未部署；task返回implementing继续完整登记及消费者。
- 后续仍需真实通用配置生产/认证登记、原报价及计量消费者替换、D3–D5和真实确认范围上游接入。旧无语义绑定安装不能靠技能名补造，须走实际安装/升级生命周期。



## 2026-11-27 通用成本配置领域与严格wire（登记链路尚未切换）

- API候选`6440a9c20f019fe9bed8dc0ea6ca98afe0c9e013`，tree`06914a837c64f898a3ae52f0eb3599bc37ef7fb6`。新增core `CostProfile/CostProfileReport`及service `CostProfileReportJson`；完整工作项匹配、优先级选择、私有/共享摘要分离、规范路线排序及有界wire解析均有代码和测试。没有将单项技能并集推成组合计划，未改推荐排序或在线调用Runtime。
- 指定worker批次`cyf-rb-1123-cost-profile-01`原始XML **308 tests，0 failures/errors/skips**（新增6项领域及5项codec）；125.212秒，含证据回传127.333秒；分层与fresh JAR通过、sourceUnchanged=true。证据目录`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-cost-profile-01/`；原始tar SHA256 `1b6f72d973443689b782b191031d68f32f9a8e15d1606d0c51135ca6355c7b82`。未转移发布包、未部署。
- **实际消费仍未接通**：`AgentWebSocketHandler`的原认证`agent.register`事务调用`NativePricingProfiles.observe`；其当前parse仍是旧图片协议。Runtime `execution-adapter.mjs`登记包装及`agent-client.mjs::pricingProfiles`仍只生产图片配置。不能仅替换服务端解析就宣称完成，会使实际生产者全部失去价格依据。
- 查明上游字段缺口：`SkillManagementService.candidate`保存原安装target/details；Runtime `SkillInstallManager._descriptor`与`SkillRegistry`当前只保留包/安装/版本，不含capability语义绑定。后续须沿原受认证生命周期交付已发布能力映射，并从真实启用适配器测量上下文/工具/路线；不能由codec fixture或技能名生成假绑定。`DispatchCaptureBinding`及`RegisteredGroupQuoteInputs`仍有旧图片消费，须随完整登记/计量迁移更新，不能将新报告当旧数组直接读取。
- 本轮只完成D2配置领域与wire子项；D2真实生产/注册/绑定复核、D3–D5及普通范围上游仍未完成。完整目标保持不变。

## 2026-11-27 已发布规格确认消费与授权撤回（未部署）

- 候选`3d3692e5771726a62c28441b47bd12c8577d29e4`，tree`694940e173734c2287d542c7639e257e449bef33`。`PublishedCapabilityQuoteSpecs`批量读取已批准技能绑定的规格并验证SHA/身份；新确认在原任务事务共享锁读，历史幂等回放不因后续撤回失效。原技能管理授权事务提供不可逆语义撤回，维护与原生执行两入口使用原授权/信封/回执机制。
- 指定SSH worker批次`cyf-rb-1123-capability-consumer-02`：原始XML **297 tests，0 failures/errors/skips**；worker90.253秒，含证据回传92.145秒；`validateLayering`及fresh `bootJar`通过，源身份未变。包含14项原生需求MySQL、11项规格发布MySQL、3项规格读服务、9项维护入口及3项原生发布/撤回入口测试。真实双连接观察规格共享锁阻塞撤回；事务失败零确认写入；授权撤回不删历史绑定；129项规格分两批读取。
- 证据目录：`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-capability-consumer-02/`，原始tar SHA256 `f08d2beb9ab83781aa28f8790b59ca2cc5a94b567637c99e06538c41785ef3a7`，`worker-result.json`及`verification-summary.json`绑定原结果与XML。未回传发布包、未部署，不代表完整报价或生产FULL已通过。
- 首轮`consumer-01`候选`685cad3528`编译失败：跨包测试访问父夹具package-private scratch。已保留失败日志和原始证据；修复为本用例独立JUnit TempDir，未放宽共享夹具权限，随后才执行新候选。
- 后续仍需：D2真实Runtime通用配置生产/认证登记与组合匹配；D3通用整单基准真实授权入口；D4在线报价/资金/Web闭环；D5独立留出、性能、真实范围上游及生产FULL。不可把本轮局部测试升格为全部开发完成。

## 2026-11-27 用户决定：需求澄清登记，固定报价重新设计

本节覆盖下方历史“0个待开发功能/开发冻结”的当前完成性口径；历史候选及测试结果保持原样。前序仅登记需求和修订设计；用户随后恢复“按照详设完成代码开发并部署”目标，当前进入D1–D5实施。不得将此前暂停记录当作现行停止指令；真实模型支出和生产操作仍沿实际授权。

- **CLARIFY-01｜待办、未开发、不纳入本轮报价实现**：自然语言与附件输入 → 按技能声明按需补充必要信息 → 用户可修改并确认结构化交付范围。优先复用元数据；模型仅整理和澄清，不计算价格、不产生执行/扣费授权；不写死图片或业务类别。大小模型选择、界面及实际接入另行设计验证，不新增独立审批或服务。
- **PRICE-01｜开发中**：以已澄清、已确认的结构化范围作为报价边界；契约、通用算法和待验证项见[详设§0–14](shared-budget-detailed-design.md#confirmed-scope-fixed-price)。不声称普通入口已能生产该输入，不用实验输入证明生产覆盖。
- **设计复评｜设计基线已形成；当前实现进度见下节**：[四稿及复评附录B](shared-budget-detailed-design.md#confirmed-scope-rereview)，7项初轮问题及追加事务/复杂度问题已在文档层修正，逐链源码事实见附录B.1/B.2；D1–D5与S1–S12按下节逐项实施/验证，不把设计关闭当作应用测试通过。初轮记录保留附录A，不沿用旧图片测试结果。
- 本轮设计交付：明确输入生产者/版本绑定、技能成本规格、Agent配置、基准用量与定价；保持固定价确认与结算一致。基准样本、字段级消费接入和性能/误差实测仍是后续工作，不计为已完成。

### 2026-11-27 恢复实施：D1范围契约首批

- 用户已恢复完整开发与部署目标；本批不是仅文档任务，不缩减为单独模型类交付。
- API候选`dbd5f2b51f`：新增`agent-core/cn.jia.agent.requirement.ConfirmedScope`，含不可变范围/工作项/类型化标量、规范化、前序依赖约束、私有摘要和已存范围完整性检查；敏感内容不进入toString。
- 新增`ConfirmedScopeTest`8项：477字节固定向量、键顺序/类型/单位、集合与工作项顺序、依赖、数值、不可变/日志、非法输入、存储摘要绑定。
- 本批指定worker测试/构建/打包成功，耗时79.528秒；8个新范围测试及96个必要基线测试共104项通过，分层与fresh JAR完成。完整交付尝试因控制机盘满时rsync退出11而FAIL，保留原失败，不改写为发布成功。已删除本批单链接未验证回传包释放约241MiB，未动其他任务、缓存或生产。远端原测试XML和result已单独回传校验（8份XML），未重复构建；生产未部署。证据目录`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-scope-contract-01/`。控制端首次误用Python3.6在SSH前失败，已留证并改用配置的Python3.11；不是应用构建失败或测试通过。
- **D1尚未完成**：确认事务、存储迁移、范围生产者/读取消费者尚未接通；D2–D5未完成。新模型构造不产生业务确认或资金授权，不接入线上替代旧链路。本批不部署半成品。

### 2026-11-27 D1范围持久化与鉴权边界验证

- API候选`0fd7cb87c7454430b6df6a0bd1d4b705111df3ff`（tree `1cb428805350a745058555f80892badda6eae638`）：在原snapshot/current表添加五个范围列，内部confirmScope沿原任务根锁追加不可变快照、CAS更新current及taskVersion；历史幂等回放优先于当前版本/资金检查，成交后禁止覆盖范围。
- 身份适配由`AuthenticatedRequirementConfirmationActor`安全边界实现，业务服务只消费框架无关的`AgentTaskRequirementConfirmationActor.Owner`；保留JWT、请求上下文与请求scope的一致性，缺适配器失败关闭。未添加分层基线豁免。
- 迁移入口先检查snapshot原有结构再扩列；新鉴权测试与原结构漂移时零DDL测试已覆盖。完整current表迁移结构、原生MySQL及并发验证仍待补，不把H2替代原生JSON证明。
- 指定SSH worker批次`cyf-rb-1123-scope-storage-03`：200测试、0失败/错误/跳过；含10项新scope事务回归、3项schema合同、旧需求/授权回归与必要安全基线；validateLayering及fresh bootJar通过。worker记录38.409秒，含小型证据回传39.374秒。没有打包回传生产制品，没有部署。
- 保留前两次原失败：`scope-storage-01`为业务服务直接读取SecurityContext触发G2；`scope-storage-02`分层通过，但6项事务夹具因Map.of混合参数推断Long而在SQL前失败，显式Map<String,Object>修正后原断言全通过。没有删测试或重标旧结果。
- 证据：`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-scope-storage-03/verification-summary.json`及同目录原worker XML归档/result/gradle.log。
- **下一步**：D1原生MySQL迁移、真实mapper事务与并发验证；接入D2已发布规格校验，再完成D2–D5。当前confirmScope尚无公开入口，不能把结构合法当已通过已发布能力规格校验；typed错误映射、真实范围生产者及普通报价消费者尚未接通。控制机根盘约125MiB可用，实际制品回传/部署前须按既有授权清理边界解决，不能盲重试大包。

### 2026-11-27 D1原生MySQL迁移与事务验证

- API候选`fd0e3238f57b5ef2d83780eb361081753f6a282b` / tree `335e50ff2231e9d6bd120ce71a67624557572ecf`；修复迁移原先只先检查snapshot而后检查current的顺序：两表所有已有基础结构和scope列先检查，之后按表合并扩列，支持合法部分迁移续跑。旧记录不回填，字段原件及已签事实不变。
- 新增`ConfirmedScopeMySqlTest`10项，沿现有`SkillManagementMySqlFixture`在worker启动独占MySQL 8测试进程，使用实际MyBatis mapper和Spring事务，不接生产库：旧行迁移/重启保留、独立SQL迁移、已有scope列错误时零扩列、current原结构错误时零扩列、合法部分迁移续跑、三种范围的原生JSON、外层事务回滚、最终版本写入故障回滚、托管后只读幂等、大小写不敏感根表上的精确版本CAS、并发同键回放。组合项由部分用例一并覆盖，不将检查点数当测试数。
- 并发回归通过performance_schema确认第二连接正在等待本测试库的真实任务根锁，再提交第一事务；结果同一快照、版本只加一次、资料目录只读取一次。故障用例仅在自有测试库创建临时trigger，并在finally清理，不在生产注入故障。
- SSH批次`cyf-rb-1123-scope-mysql-02`：**217测试、0失败/错误/跳过**；含全部10项新MySQL测试及7项原租户/根锁MySQL回归，分层和fresh bootJar通过。worker66.271秒，含小型证据回传67.233秒；未回传发布包、未部署。
- `scope-mysql-01`原失败保留：旧mock未提供current表存在性结果、测试手工分号拆SQL误拆注释；修复为显式mock及Spring原ResourceDatabasePopulator后重跑，不改原迁移SQL、不删除断言。
- 证据目录：`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-scope-mysql-02/`，原XML归档、worker-result、gradle.log及verification-summary均保留。
- 仅清理本轮已完成4个批次的8份已验证重复源码上传tar，共70,717,440字节；逐份核对transport SHA/长度和保留Git的commit/tree，检查无打开/映射后unlink。未删源码仓库、Git、缓存、构建/测试证据或生产文件。审计`scope-source-upload-retirement-20261127.json`，根盘约112MiB可用，完整发布空间仍未解决。
- **下一交付项固定为D2**：已发布能力规格/技能版本绑定及确认时消费，通用成本配置真实生产→认证登记和组键；D1本批验证不代表真实范围生产者或报价入口已接通。D3整单基准、D4报价资金链路、D5真实精度/性能/部署FULL保持未完成。

### 2026-11-27 D2通用规格领域与编码证据

- API候选`c37c3ea24d99dd103215ad7f8b632312928ae59c`，tree`a7e80f58644de7ee88745cfd714597381617314e`：新增`CapabilityQuoteSpec`、共享`CanonicalValueEncoding`并复用到ConfirmedScope。能力字段、有限成本维度、互斥多维桶、缺值/显式零、元数据完整性和语义摘要均为纯领域逻辑，无模型/网络/数据库依赖。
- 指定SSH worker批次`cyf-rb-1123-capability-spec-01`原XML逐份核验：**234测试，0失败/错误/跳过**，含17项新规格测试及D1 MySQL回归；分层与fresh bootJar通过。worker169.365秒，小型证据回传在内173.553秒。源码未变，未打发布包、未部署；`publishable=false`，不能当上线制品。
- 证据目录：`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-capability-spec-01/`，原归档与source/result/XML、verification-summary保留。
- **未完成**：领域构造不是规格发布授权；发布持久化/技能版本绑定、撤回、confirmScope已发布规格消费、真实配置生产与认证登记仍待接入。当前继续实现发布/私有存储共用严格codec及资源边界，再接上述消费者，不能将D2领域测试冒称D2交付完成。


### 2026-11-27 D2声明codec验证

- API候选`0f9d9d8caa924d91311753c5594e62fc0e6e5af0`，tree`45772f0c85dc73182024ab27325d3085fde35e89`。新增技能责任层`CapabilityQuoteSpecJson`，发布输入与私有存储共用严格解码；UTF-8字节、深度、字段/桶/维度/集合上限在领域桶交集检查前验证；拒绝重复键、尾随JSON、未知语义字段、数值/布尔隐式转换和非法Unicode；存储读回复核语义SHA，损坏与输入错误分离。
- 指定SSH worker批次`cyf-rb-1123-capability-codec-01`：**242测试，0失败/错误/跳过**，含8项新codec测试、17项规格领域测试及D1回归；validateLayering、fresh bootJar通过。worker89.347秒，含小型证据回传91.452秒。没有打包/部署，原result明确`publishable=false`。
- 原始归档SHA`8fd96e60c16c85ed0abe166867d655554b97488a2954a4256eb0abe04c46fc14`；目录`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-capability-codec-01/`保存原XML、worker-result、gradle.log与汇总；不是整条新报价链路通过。
- **下一项不变**：在`SkillPackagePublicationService`原授权/锁事务中落规格和版本绑定；同时接普通维护与原生执行两条发布入口（后者必须纳入原intent/receipt），再接`confirmScope`权威规格校验。codec目前尚未成为在线消费者，不新增绕过发布授权的公开入口。D2完整交付、D3–D5仍未完成。
- 控制机磁盘紧张，本轮只退役前一已完成批次的两份重复源码上传tar，SHA/大小、保留Git commit/tree和进程占用均先核验；回收17,694,720字节，保留原源码、测试证据、缓存、生产。审计`capability-spec-source-upload-retirement-20261127.json`。未扩展到其他任务清理；发布制品回传前仍须解决实际可用空间。

### 2026-11-27 D2已接入技能发布事务与两条入口

- API候选`039ff4a4ad48c3ec9985fdd5b58227091ef41412`，tree`75c4e9c59b7f376be2df2e8cc00ed9609b085ddd`。`SkillPackagePublicationService`在原prepare/commit授权与产品锁事务接入`CapabilityQuotePublication`：新版本、不可变规格、语义SHA绑定、原产品CAS和升级策略同事务；重放完整比较绑定集合，省略声明不能删除或替换旧绑定。新增`CapabilityQuoteSpecMapper`及两表显式迁移，没有新增公开发布旁路。
- 两条真实API生产入口均已传递quoteSpecs：维护multipart metadata、原生执行产品版本payload。后者将声明纳入原intent/receipt；receipt-only不执行prepare/commit，修改分桶不能读回旧成功。输入仍需原身份/岗位授权；没有依据平台角色绕过授权。
- `CapabilityQuoteSpecSchemaInitializer`仅schema-maintenance启用；依赖已有可选基础技能迁移完成，固定命名锁内先检查两张已有表的引擎/字符集、列类型/空值、主键/语义唯一键和外键，再建缺表；合法部分迁移可续作。不改线上数据库、不回填旧技能规格。
- SSH批次`cyf-rb-1123-capability-publication-01`原XML核实：**286测试、0失败/错误/跳过**；包括10项新原生MySQL发布/JSON/FK/原子回滚/跨域/撤回状态防复活/迁移用例，2项原生发布producer与receipt用例，8项维护controller、15项原发布service、9项codec、8项原生HTTP取消/权限回归，以及D1原回归。分层、fresh bootJar通过；worker137.811秒，含小型证据回传140.245秒。
- 原证据：`/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/cyf-rb-1123-capability-publication-01/`，归档SHA`9763ea4e6dd0e19d74e712b21ae63b6ea15a018c0b272dc6bd9a2c0022a56245`。result为BUILT、sourceUnchanged=true、publishable=false；未打发布包、未部署。
- **仍未完成/下一项固定**：①规格权威批读与confirmScope真实消费；②技能规格撤回管理消费者；③Runtime通用成本配置的真实生产→认证登记→组合能力/分组；然后D3–D5。新两表已有发布消费者，不等于需求确认/在线报价已经读它；撤回状态测试由隔离fixture置状态，不冒称管理撤回入口已完成。原技能升级大事务测试的新增构造依赖仅源适配，本批未执行该整套suite，交付前仍须覆盖其原真实升级用例。控制机本轮观测可用约1.6GiB，只说明即时容量恢复，不代替发布容量预检。

## 现行入口（2026-11-23，第二轮问题已修订回读，开发中）

本次目标、责任层、接口和验收以[推荐与费用预算重设计](recommendation-budget-redesign-20261123.md)为唯一详设；前轮独立评审及U1定向续审保留在§10，第二轮初审及修订回读见§11，当前4项问题均在设计/文档层闭合（§11.7，Owner回读，不是新增独立签字）。推荐不调用生成式模型，预算独立请求；当前实施进度见下方 11 月 25 日摘要；A–E 表保留阶段起点。下方旧单次模型链只说明原实现，不恢复其禁止检索排序/Runtime改动的约束，不把历史通过迁移到新方案。

本轮评审由用户单次明确要求，Owner负责裁决；不引入常规Reviewer阶段。R3-01–03已修订并经Owner定向回读，后续按§7安排受影响实施；U1可行性结论保留，实测预算仍须先实现并验收正式计量来源。付费基准/生产操作按实际授权。

### 本期封版清单（2026-11-25；优先于下方历史“下一步”）

按详设 §1、§6、§7 A–E 清点，计数单位是用户功能，不是测试、异常或构建批次。**推荐承办：0 个新增功能；费用预算：0 个待开发功能（F1 已通过定向回归；开发冻结），不再另立探索性开发项。** A 的三环境配置与生产回读分开；B 推荐与 Web 手选、C 计量、D 独立报价与账本都已有实现，E 是切换/验收，不是第三个产品。没有可信成本的组保持不可报价，这属于已定行为，不通过猜价扩展覆盖。

| 固定项 | 关闭条件 | 没有证据时怎么办 |
| --- | --- | --- |
| F1 预算调价准入（Economy） | 同合同同价可报；任一合同费率变更，新请求不得沿用旧证据；按新价重校准后可恢复；原报价回放不变。一次取价、同快照计算、不过报价锁。固定候选通过受影响回归后冻结代码。 | 只修导致本项断言失败的问题，不引入新功能。 |
| V1 推荐验收 | 固定版本与样本，一次汇总 §6 推荐人工盲标、真实网关冷热并发及降级/资源指标。 | 无独立回件或外部调用授权则明确未验，不增加替代夹具。 |
| V2 预算验收 | 固定版本，按 §6 汇总独立真实整事项误差与覆盖率、报价冷热和单选/批量；检查缺用量、重放、资金/权限等既定不变量。 | 无获授权真实基准/留出则不激活该组，不无限调参。 |
| R1 交付切换 | 固定 API/Web/Runtime 组合、检查原受理节点及设备排空/回退，按授权核生产配置并发布；上线后用现有 FULL 手册回归，单列结果。 | 未获授权停在候选交付，不动生产或聊天索引。 |

**D340 封版。** API `21ac85c6d67b3710fc44812facbfe55bf77bf9ea`、Web `6281e695d6d881cf6192faa940b02fd3131a04c1`、Runtime `b426a52574a1f7bde8ea9f125684b164ff108d30`（任务候选，不是 develop 合入或上线）。指定 worker 102.014 秒；逐套 XML 汇总 128/128 无跳过，含定价 15 项、重价 10 项、隔离 MySQL 7 项，分层与 fresh bootJar 通过。按原 XML 校正 D338r/D339r 总数为 106/121，原摘要各少计 10 项，测试结果不变。两份验收结论与暂不发布理由见[封版验收](acceptance.md#freeze-outcomes)。

F1 后停止主动找题；V1/V2 各出一份通过/未通过/缺前置的结论，R1 不自动启动。只有能复现且直接违反上述已冻结判据、权限/资金或数据完整性的缺陷才列为原项阻断，一次汇总影响与修复选择；其他建议只登记，不实现。验收不通过不自动转为无限优化周期。下方 D/W/B 编号为证据，不新增范围。

### 开发计划与核对记录（Owner：recommendation-budget-owner）

按§7的A–E推进，每批记录实际消费者、失败语义和验证结果。任务号 `ASSIGNEE-BUDGET-20261123`；设计裁决以§11.7为准。

**11 月 25 日开发自检（截至 D339r / W11；非发布结论）**

| 工作项 | 已有证据 | 下一交付及判据 |
| --- | --- | --- |
| 推荐（B92） | 固定候选已走签名请求、MySQL 授权与 ES 检索；超时降级有隔离测试。 | 独立盲标 HIGH precision、Hit@3；获授权后另测真实网关冷并发。合成编码不证明语义准确性或外网时延。 |
| 独立报价（D288–309s） | 已修复连接饥饿。D308 单主体及 D309s 双主体交错的热单选，在并发 1/5/10 的三个窗口各自低于 500ms；双主体同文本同配置同键不串私有向量、样本或报价。 | 属于隔离环境、紧凑历史读取及已准备样本；不视为默认配置、持续高峰或真实业务验收。两路批选及事务故障见 D304–306。仍需不同规模/分布、真实效果及受理节点验证。 |
| 准确性和切换（C/E） | 有用量来源核验、留出评分工具；Web W10 已修复同版本详情刷新丢失手选，已定向验证。 | 按不同事项族留出，分别报告 WAPE、P90、可报价覆盖率；缺真值不填成绩。逐一核对受理节点、旧设备排空与三端联验，再作切换决定，不凭单组件通过发布。 |

**D334 · 按详设 §7.1 修正切换工具的设备身份检查（已开发，未部署）。** 控制面本已按原安装导出完整设备条目，旧分发说明却只传其中的清单。主体键不含安装与 host，若复制目录保留原件与 ACK，错设备可能报告成功。现在分发完整条目；Runtime 在读取证据前比对本机租户、客户端、主体、安装和 host，只读盘点仍可不传清单，但不能用于证明全集。在线鉴权、报价、账本和索引均未改。固定 Runtime `e7ffc99bb88dca2037505ec21779f52235a5ddc4` 在指定 worker 定向 8/8；API 仅更正离线操作说明，原业务 JAR 仍绑定 D313，不冒充新构建。

**D335 / D335r · 真实 SQL 生成器到设备 CLI 的隔离联验已通过。** 替换原来直接传 captureId 给内部扫描器的测试：由独立固定事项范围与测试 MySQL 的原派发、成员、安装元组在投递前生成清单；把整个设备条目交给正式 CLI。设备从第一份记录起即使用配置的原 inbox，无复制、移动或会话替换。单来源七份回执完整时退出 0；登记两个来源而设备只有一个时退出 2、明确缺一，前后 SQL 快照都与原固定摘要一致。另验多事项、同主体双安装及错误重新固定清单。首次 D335 因 Owner 台账仍绑定 D313，编排器在 Gradle 前拒绝，未计测试通过。按原 transition 正确绑定后，D335r worker 59.01 秒，XML 99/99、无跳过，分层与 fresh bootJar 成功；本轮验证不产可发布包。API `fe1b947991b7436db23beef1ea582b660a7b731c`、Runtime `b426a52574a1f7bde8ea9f125684b164ff108d30`，改动为测试及之前的离线指引，不改线上取价或写账路径。

**D339r · 确认同路由非等比调价风险（§4.3）。** 冻结观察、留出、策略和路由均不变，仅输出费率从 1 调至 4，训练与调参均只用输入。原证书通过，新价重算的留出 WAPE 为 75%，训练胜者不变。该反例通过正式离线研究/数据库定价适配器（mapper 夹具），不是现网误差。在线 catalog 的 resolve 只核分组、路由及旧分数，engine 的 freeze 读当前价；二者不比较价本。已补详设准入边界，下一批实施绑定并验证不增加重复查询、不影响旧报价回放。D338 缺价弃权改变评估语义，研究策略版本升至 v5，拒用 v4 策略按新口径跑；这一步本身不使旧在线回执自动失效。D339 首轮夹具未提供显式空长上下文价率对象失败，保留；D339r API `1a606da89afc10d7e5d57f26f22aae4a62bf4de1` 指定 worker 35.340 秒，121/121、无跳过，分层与 fresh bootJar 通过。未部署。

**D338/D338r · 预算评估与在线缺价语义对齐（§4.3、§6.1）。** 冻结训练事实不等于每个历史用量类别均有本次参考价。原离线评估遇到所选邻居无法重价会终止整组；现由 Economy core 仅在预测阶段把领域不可用记为本行未报价。真实成本重价、清单完整性、权限和参数错误不降级；未增加在线 I/O 或修改报价/账本。D338 首轮因测试参数的缺失惩罚取零被拒（19.039 秒）；仅修夹具后，API `dad7db1ca63da72a0fefb3784ac18bc8cfecb557` 指定 worker 32.772 秒、106/106 无跳过，含重价测试 10 项、分层与全新 bootJar 成功。未部署，不是业务准确率。**下一项先核调价边界**：当前报价按库内现价，校准回执绑定历史参考价本；用同路由、不同阶梯/单位价格的固定反例检查旧误差结论是否仍被沿用，再决定是否需在 Economy 重新校准。不改已确认报价。推荐盲标、真实整事项留出及冷网关 P95 仍独立待验。

**D336 · 推荐独立盲标交接（§6.1）。** 原评分入口只能消费已填标签，手工从推荐响应整理标注材料可能泄露顺序、等级，也可能漏掉未命中的候选。沿用离线评分器增加 `blind`：采集人独立冻结需求及全部授权候选可披露事实，生成仅含表内序号、材料和空判断的工作表，返回后校验逐项所见事实、完整性及外部固定摘要，再导入原 labels 格式。不拉业务库、不调用模型或自动打分。操作和三类人工判据见[离线效果说明](../../ops/performance/README.md)。原离线工具集 56/56，通过只证明工作表交接和原口径可复验；首批经授权事实及独立人工回件仍待提供。预算不共用推荐标签。

**D337/D337r · 推荐检索不可混用物理索引（§3.2）。** 旧代码在单个 PIT 核命中总数，但读别名若误指两代，一个重复 ID 能抵消一个缺失 ID，或各批分别来自不同代。Agent 的 ES 适配器在原覆盖查询按 `_index` 聚合：一个物理来源须覆盖本批全部 ID，同一请求各批来源必须一致；否则丢弃已有排名，返回完整手选名单与 `UNAVAILABLE / CAPABILITY_INDEX_INCOMPLETE`，不编码查询。无新网络往返，不修改索引、映射、Chat 或 Economy。指定 worker 在独占 ES 9.3.0 检查同 ID 双索引掩盖漏项及 129 候选跨批异代；正常路径 1/108 人 × 并发 1/5/10 各 30 次无降级/错误，108 人检索组件 P95 42.097/69.062/100.074ms，不含 HTTP、库和外网编码，不当成接口 P95。D337 首轮夹具序列化受检异常导致编译失败，未计通过；仅修夹具后 API `fbda73e5f9cb19380823e9da9add55ed6aa85dd5`，D337r 用时 44.770 秒，105/105 无跳过、分层与 fresh bootJar 均成功，未打发布包或部署。

**剩余工作按可验收结果推进**：① SQL→设备 CLI 已在隔离环境贯通；实际切换仍须逐项核对现网受理节点、原安装与原有效会话，不能复用测试清单。② 推荐用独立盲标、预算用真实完整事项留出，分别报准确性和覆盖率；没有样本就保留未验收。③ 经授权实测冷网关，分别记录正常与降级耗时；上述结果齐备后才判断能否切换，发布另行授权。

| 批次 | 本次状态 | 完成条件 / 下一步 |
| --- | --- | --- |
| A · Chat / starter | prod源码已改专用网关、small/1024；配置断言及Spring AI环回传输已验证，未发布 | 安装前仍须检查有效环境覆盖和实际网关凭据；环回合成凭据不证明线上可用。聊天记忆不迁移。 |
| B · Agent / Chat / Web | 开发候选已切换非生成式推荐；RRF、PIT客户端契约、授权批读、版本复核、Web手选已定向验证 | 自有本领已接注册/变更通知及分页修复（B12），可引用技能用途已接节点内实时目录、变更通知及漏更修复（B14）；推荐请求不逐人编码。B16已用非生产真实ES验证中文关键词、撤权与代次切换；在独立留出集及并发负载上验效果、P95和锁等待。 |
| C · Runtime / API | 已接正式命令选择、根epoch六类证据投递和API原收件/账本分事务；C35 已将固定 Runtime 的单根缺用量/丢回执路径与 Java/MySQL 实联。准入默认关闭 | 已补定向恢复（C24）；下一步核对完整图、修订、重启多epoch与样本投影；补完整用量及缺来源路径的双端实测。未证明覆盖的执行不参与估价。 |
| D · Agent / Economy / Web | D26独立取价接口、D27同合同估算复用及D28撤权/故障区分已验证；W06已验证Vue独立取价、名册选人回详情、无预算禁确认，未部署。缺可信执行配置或合格样本不出金额 | 先授权、重放再编码；整事项含返工，仅完整验收样本参与；独立预算交互及资金回归。 |
| E · 验证 / 发布 | E01留出集评分工具已验证；尚无独立标注实测，未发布 | 已按切片进行固定候选构建；全链验收仍须核对延迟分位、标注覆盖与费用误差；数据清理/付费基准/发布按实际授权分开。 |

**11月24日增量计划：单承办来源与多阶段预算分开交付**

| 顺序 | 责任与交付 | 验收及不满足时的行为 |
| --- | --- | --- |
| 1 · Chat / Agent | Agent 在原认证事务内提供设备会话身份；Chat 依据原派发、授权、上下文和设备认定来源。不能用“未识别为多人”代替明确的单承办名单。 | 缺原执行者绑定拒绝；缺名单、非单承办、设备换代、混合重试不得认领。匹配只表示检查时来源一致，不表示发生调用，也不写账。 |
| 2 · Runtime / Chat / Economy | 仅在新成员准入时冻结采集标识；Runtime 在受控请求出口持久化逐调用证据；Chat 在样本使用前重核派发来源，Economy 按完整成员集合判定资格。 | 重放不重复计费；回执后换设备、出口未覆盖、重启后缺结束证明均不能产生完整样本。禁止回填旧成员或用线程总量补差。 |
| 3 · 多阶段设计问题，待评审 | D143 证实同一事项的议事与原生执行配置不同。拟由 Runtime 在报价前只读报告各阶段配置，Agent 固定事项意图与可预见阶段，Economy 只比较同版本整事项样本，不在报价请求中执行基准。 | 评审须回答：可选/重复/事前不可知阶段如何入组、配置变化如何失效、覆盖率分母如何保留未报价事项。未解决前维持严格单组规则，不用单一执行价格代表整事项。 |
| 4 · 推荐与预算独立效果验收 | 推荐按 §6 做盲标和冷热/并发测时，预算按整事项独立留出；可先整理数据，不依赖上一行启用。 | 分别报告 Hit@3、HIGH precision、P95 和 WAPE、P90、覆盖率；无合格样本标不可评估。真实网关测试及付费基准按授权，不在生产压测。 |

**D123 起的联验顺序与责任边界**（不改详设 §4、§6、§7 验收标准）

1. Runtime：先以明确的 `LOCAL_ANSWER` 输出合同做只读配置比较，不允许启动业务请求；随后实际执行同一合同，断言结构化答复、零文件、事前与实际配置分组一致以及逐请求计量完整。没有缴费身份只记录数量，不作为实际账单。原无必选输出用例保留，不再将其当作“直接回答”验收。
2. Agent / Chat / Economy：在同一隔离事项上从正式签名选择入口出发，经受认证设备会话比较、独立取价、正式点将及首次执行准入；用同一冻结意图、候选及输出检查跨层关联，重试只占款一次。配置摘要不能在测试里手填或从事后执行反推；Runtime 不鉴定报价资格，Economy 不连接设备，Chat 不计价。文件交付需另用实际生成的 `text/plain` 验收。
3. 效果验收单独结论：按 §6 固定候选、数据规模、并发与缓存条件报告推荐及报价 P95；独立盲标计算 HIGH precision、Hit@3；用整事项留出样本计算预算 WAPE、P90 和可报价覆盖率。没有合格真值就报告不可评估，不以接口回归、合成用量或单次执行代替。

**D131 起：先验证点将交接，再验证 Chat 展示。** 对照实际代码，`point-and-deliberate` 固定先发 `DELIBERATE`。Chat 的 `ChatBountyBootstrapAdmissionService` 在该分支创建议事请求并返回空 step；`ChatActionExecutionService.admit` 才在后续已验证的原生执行动作中，调用 Agent 创建 execution，并在同一事务写子请求、步骤及执行关联。D130r 的 `history-first` 是测试输入，不是该 Chat 动作。不能从 API 回执推定 Chat 漏发，也不能把执行硬挂到初始议事请求来“修复”。

| 顺序 | 责任层 / 交付 | 通过条件 |
| --- | --- | --- |
| D131 · 点将交接 | Agent 回归在同一已报价、已点将的 MySQL 事项上，用正式 outbox 领取进程分区内意图，复用真实需求快照。API 候选 `1b887b2bfe56f7279287fa0243ed05cd8cc780d7`，验证结果单记。 | 领取为 DELIBERATE；owner/client/tenant、事项、需求修订、承办人、grant 及分派修订均与点将一致，租约期间不得重复领取。此断言不代表 Chat 已接收。 |
| 后续 · 议事到答复 | 在 Chat 自有测试配置消费上述来源，从 typed discussion 的已验证动作进入 `ChatActionExecutionService.admit`，沿真实执行结果进入 `ChatBountyAssetProjector`。Agent 不依赖 Chat 实现，Economy 不参与展示。 | 同事项、同执行；授权会话只读到一条对应答复；重复通知不增消息、事件、附件或资金流水；越权不可读。不手写 RUNNING 关联，不把数据库读回当作浏览器验收。 |
| 效果及发布 | 独立记录网关冷/热延迟、推荐盲标与整事项报价留出误差和可报价率。 | 费用缺来源继续排除；样本不足标为不可评估。无付费或部署授权不以生产试跑补证。 |

**整事项成本覆盖（D133 已复现，D135 两段隔离验证通过）。** 在同一已点将事项上已观察到一个可派发的正式议事、零个相应 Agent 成员。即使随后原生执行的用量全部齐全，也不能据此证明整事项完整。修复分两层验收：① Chat 正式准入在同一事务将原始 turn/dispatch 与摘要交给 Agent 登记；回滚无残留、重放不重复；② 在具有完整原生来源但议事无逐调用来源的已接受事项上，通过 Agent→Economy 正式交付核对样本不就绪、无可计价操作引用，且原固定金额仅结算一次。第二段夹具从 Agent 内部登记端口开始，不声称一个事项已贯穿两个用例。Economy 不反查 Chat 表，Chat 不计价，Runtime 不拿轮次汇总替代逐次调用。此缺口不代表线上发生过错误扣款。

**逐调用来源的派发前置（D136 起）。** 实际发送者是 Chat outbox relay，而不是点将接口。旧 CHAT 发送循环可把同一消息发给多个同时符合条件的连接；这不能证明是哪个设备产生了调用。单承办已授权 CHAT 应只发给唯一当前连接；歧义走既有 outbox 重试，不任选、不广播。INSPECT 已有独立的会话选择逻辑，普通非事项会话不改。节点内唯一只是第一步：要证明计量来源，仍须在实际已领取的派发上绑定冻结后的上下文、安装与主机身份；不能把草稿摘要、发送返回值、当前在线设备或最新一次 ACK 当作原设备证明。对丢 ACK、重新领取、上下文重建和设备轮换分别验证；未支持路径维持缺证据状态。

**跨阶段配置风险（D138 源码核对）。** 报价探针当前只返回原生执行的一组配置；Runtime `nativeDispatchGroup` 的工具、技能、指令、路由和策略都参与身份，Economy `ConfirmedSampleEvidenceReader` 按每个成员与报价组逐项比较。议事有独立的共享、warm 和资料适配器；不能拿原生组摘要填在 CHAT 上。故即便两种来源都能逐调用封闭，配置不一致仍须 `EXCLUDED/MIXED_EXECUTION_CONFIG`，不能把“已采集”说成“可报价”。现有候选没有测出这种组合的真实覆盖率。

实施分支：先保留 V1 同组严格比较，用同一固定二进制在无模型请求的配置测量中对比真实议事与执行身份；分别报告来源缺失、配置未知、组不符。若需要覆盖不同阶段的组合，应按详设 §4.3.1 的版本边界单独评审：报价前冻结允许的业务阶段及各自配置；准入绑定实际阶段，结算后要求每个成员匹配该阶段的已冻结配置并计入所有重试，绝不从事后实际阶段数反推输入。未事先约束的阶段或中途改配置继续弃权。该版本未启用，不调整固定扣款或将旧样本重标为合格。

**D139 后的执行清单（同一事项，逐项取证，不是已通过项）。** D139 已到达持久收件回执；`verifyBootstrapRequest` 仍用空的 typed facts 夹具，不能从 `SENT` 推论 Runtime 能选择行动。下一批不再重复验证收件：

| 工作项 | 实现责任和验收断点 | 失败时的处理 |
| --- | --- | --- |
| 1 · 从议事得到第一项行动 | Chat 从原 grant、材料选择及当前会话声明生成可用动作，Runtime 从同一冻结消息解析目录。用目录内真实 actionId 走正式议事结果及行动准入；错误 actionId 或失效授权不得创建执行，重放不得新增步骤。 | 分别记录目录缺失、协议不匹配、授权拒绝；不修改生产授权以迁就测试，不用 `history-first` 代替。 |
| 2 · 证明整事项用量来源 | Chat 持久绑定本次派发来源；Agent 负责准入成员，Runtime 逐调用记录并可恢复交付。测试丢回执、重启与改换设备；Economy 只消费完整的成员投影。 | 来源混合或缺失不产生可用预算样本，不修改原固定价。先做无模型请求的议事/执行配置对照；同组规则无法覆盖时记录两侧差异，另审组合版本。 |
| 3 · 独立验效果 | 推荐和预算分开验收，按详设 §6 固定候选、样本及缓存条件；分别发布延迟/盲标和整事项留出误差/可报价率。 | 没有足够有效样本就报告样本量和无法评估的指标；不从 JUnit 数量推断准确率，不在生产做压测。 |

**后续实施顺序。** 先取得上述两层验证证据；再固定 CHAT（含复用会话、资料分支）、INSPECT 及重试的执行身份和逐调用来源，拒绝跨执行/跨设备绑定，并用真实动作验证展示。最后验证推荐盲标、网关延迟及整事项留出误差和可报价覆盖率。不能证明来源、样本不足或没有真实留出集，分别标记不可用或不可评估，不用合成结果替代。

D123 实测：Runtime 候选 `84ff581039fe96d7ea804923652d439d4c16204d` 在指定 SSH worker 上通过上述第一项（TAP 407），取数前无 PLAN、环回请求数为零；真实 CLI 随后对本地 TLS 夹具发出两次请求，落盘结构化 answer、零文件，四个分组字段逐项相符。两次均保留独立 token 分类且账单身份未知，采集正常关闭。811 项中 801 通过、0 失败、10 跳过，构建及回传 112.055 秒，产物已校验未安装。不是正式 WS、支付或生产模型服务联验。下一项仍须由 Java 实际发送的选择合同驱动，不能用两个组件中分别手写的测试常量证明一致。

D124r → D125 跨批实测（未发布）：D124r 从签名 HTTP 的 `LOCAL_ANSWER` 选择、事务提交后的工作线程取得已落库的冻结意图，经 Chat 的正式 `NativeTaskProbeChannel` 发出请求。D125 固定该请求原字节（SHA-256 `91f70686f54f7faeb58839c03c60919f53ce296a62648cfcb9556b649d20435c`），通过 Runtime 的已注册测试会话与实际适配器处理；会话 HTTP、套接字、模型上游为隔离夹具。事前不发模型请求、不进命令队列；真实 CLI 按同一输出约束交付结构化答复、零文件。实际回包与原请求的 requestId、correlationId 和 intentSha256 对应，四个配置分组字段和执行 PLAN 逐项相符。Runtime `7576b6dbd16af33033f2c8907b10762bb540e9d6`，指定 worker 111.971 秒，801 通过／0 失败／10 跳过；受影响 TAP 407 通过。单独留存回包和分组的 SHA-256 `03c96cc7b6132484dc51fb64ba577a8c9d5b0b4ddc01d74ee8a58673f7953b86`。API 此次接收的是测试对端回包，真实 Runtime 回包与执行不是同一在线 HTTP 事务；不领取生产路由、定价或收费权限。下一步优先从正式报价的公开回执发起签名点将，复核真实任务、需求、材料、承办身份和第一次执行占用，不以直接调用 `billing.reserve` 代替。

D126 已补正式点将的价格和首次准入边界（见下方固定候选回执），不再把直接调用预占服务当作确认联验。尚未验证同一在线设备的首动作完整执行。另一个待实测风险：`LOCAL_TEXT_FILE` 的文件能成功交付，不必然代表可用作预算样本。当前 Runtime 只将成功绑定的 `artifact_stage`/`result_propose` 调用认作已知本地工具历史，不凭模型声称的 shell 命令名称认定全部成本已覆盖。下一步要在隔离 CLI 真实写出、暂存、选择并校验文本文件字节，同时核对每次请求的用量证据；若实际写文件路径存在未绑定工具历史，必须报告样本不可用，不准用空文件夹具、人工补零或放宽 COMPLETE 规则来通过。

D127 → D127r（Runtime，未发布）：首次 110.680 秒失败，夹具误将省略 `dataSchema` 的文件执行合同用于要求显式 `dataSchema:null` 的事前比较，尚未进入文件执行。保留失败回执，仅修正测试的比较输入及未知成本原因码。候选 `2e771bfbac1184f7105d8e12d9489b93abc53d09` 在指定 SSH worker 实测 TAP 408：CLI 经 `exec_command` 真实写出 `result.txt`，暂存、提交后验得唯一 `text/plain` 文件及预期字节。四次本地 TLS 夹具请求均先登记后发出，并留有逐响应上报用量；仅第一条得到归一化 token，后三条带未证实的工具历史，均无可用的归一化数量。事前/实际配置组一致，恢复收尾为 `SEALED_INCOMPLETE / USAGE_INCOMPLETE`。**预算覆盖缺口成立**：本路径执行成功，但这次执行不能作为完整估价样本，不是零成本；不能外推到全部文件任务。若要提升覆盖，先在 Runtime 核实能否把可信的本地执行事件与请求历史逐项关联，不在 Economy 放宽样本资格。812 项中 802 通过、0 失败、10 跳过（文件专项实际执行），构建及回传 110.032 秒；未用真实付费模型，未安装。回执 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d127r/result.json`。

**D128 → D128r：点将后的首动作已验至真实服务入队。** D128 首轮 162.784 秒失败在测试的独立读取：`heldInitialIntent` 要求已有事务，尚未进入 `create`。D128r 改由独立 JDBC 连接观察已提交的意图，沿已有 native schema 初始化隔离库并显式启用该测试实例；没有修改生产事务传播或默认开关。按点将回执 grant/version 调用 `PersonalWorkspaceExecutionServiceImpl.create`：文件合同与已确认的答复合同不符，拒绝为 `TASK_CONFLICT`，意图未消费、执行及成员数不变；符合合同的首动作和重放得到相同执行，库内一个新执行与一个对应 run 的成员，65 文预占不重复。回执见下表。**下一步**：同一已入队动作经原认证设备轮询/领取，校验实际下发与冻结输出一致，区分无权设备看不到、重复领取与真正执行交付；不手造命令来代替出队，不让 Economy 管理设备。

**D129 已从入队验证到受权领取**：同一隔离事项使用正式签发的设备会话和持久化身份，经过原生认证过滤器及 MVC 接口。原生通道未绑定时不返回队列（401）；绑定后队列只有该执行，事项、执行、run、快照摘要、输出约定均与首动作一致。领取重放获得原租约；持租约读到绑定同一快照的空资料列表，队列不再重复下发，数据库阶段为 `RUNNING`。通道解绑后再次查询为401。这里的在线状态和连接存活为夹具，不是物理设备或 CLI 已执行；本项不改变计量完整性。下一项应使 Runtime 实际消费 API 返回的命令而非重造命令，给同一执行提交经原生结果校验的答复，并区分 API 接收、Chat 展示和整事项验收。固定候选和构建回执见下表。

**D130 → D130r：同次报价首动作已验到 API 结果提交，未验 Chat 展示。** 首次 185.377 秒：真实 CLI 已返回合格结构化答复，但测试错误地把子进程的 stdout（含诊断）整体当 JSON，尚未提交。D130r 改用任务私有目录独占结果文件，不宽容 trailing tokens；子进程不接收设备会话凭据。设备 HTTP 队列取出的命令及该租约读到的输入快照，直接进入 Runtime `skillCommandFromWire` / `parseSkillInputSnapshot` 和真实 `runNativeExecution`。原生 CLI 在隔离环境内经本地 TLS 夹具两次请求并用 `result_propose` 交付结构化答复、零文件；测试以同一个设备会话、租约、快照和 Runtime 计算的原始 manifest 摘要向正式结果接口提交。独立 MySQL 连接核实答复；完整信封相同得到原回执，换成另一份内容且正确计算其新摘要则409，再发原件仍成功，无新增资金流水。代码核对发现原实现按 MySQL JSON 读回字符串的字面格式判等，已在 Agent 的重放校验处统一比较规范化的完整信封，未改摘要算法、ACL、租约或 Economy 准入。本批 API `12add2934ad820b58a457cc1defee3db9bbf77cd`、Runtime 测试对端 `e5445400a72997b51bd295acedc5726f392b2144`，专项标记 `QUOTED_NATIVE_PICKUP` 已查验；未访问付费模型或部署。`RESULT_COMMITTED / ARCHIVING` 还不是 Chat 已投影、用户已验收或预算样本已合格。后续须经真正 Chat 请求、步骤与执行关联读取该结果，不用手造一个成功展示状态。

**D120 后剩余开发顺序（不扩大发布范围）**

| 顺序 | 责任层 / 改动 | 验收与停止条件 |
| --- | --- | --- |
| D121 · 已授权取价触发补测 | Agent 对已冻结的精确候选一次分块区分“未选择、到期、在途、有效”，首次选择和新取价共用后台条件预留。Economy 不发探针，推荐不依赖比较，重放不刷新。 | 隔离 MySQL 同一输入并发只准一张票；需求、材料或候选变更不迁移旧请求。无当前证据不给金额；提交前证据变化仍按现有冲突处理。 |
| Web · 显式选择与预算重试 | 事项详情按当前事项、候选和服务端选择版本呈现“未选／本地答复／本地文本文件”；不默认替用户选，不传模型或价格。 | 切候选、改需求或迟到响应不得串用；未知提交结果沿用原键重试。已提交的不可估算批次保持原结果，主动重新估算是新的取价意图；未拿到有效报价不可确认。 |
| 联验 · 真实执行边界 | 同一隔离事项串联选择、Runtime 比较、预算、持价及首次执行；Agent 管权限和派发、Runtime 报配置、Economy 管金额和持价。 | 证明报价绑定的输出约束确实到达实际命令，重放不二次占款，后续合法返工不被首次约束误伤；没有合格样本时独立验不可估算，不用模拟价格充当效果证据。 |
| 效果验收 | 推荐记录冷/热接口 P95 与独立盲标；预算分别报告可估比例、留出样本量与误差。 | 功能通过不代表达到效果阈值。缺真实样本或授权时记录缺口，不发起付费基准、生产迁移或上线。 |

**D100 起：让受控基准真正进入报价，而不污染留出集**（沿用详设 §4，未切生产）

| 顺序 | 责任模块与实施内容 | 验收与失败语义 |
| --- | --- | --- |
| D100 · 固定训练成员 | Economy 的离线评估在逐项重放后输出私有训练基准清单，并将其摘要写入校准收据。清单绑定输入分区、数据集、价格、政策、作用域及每个训练基准的实际修订。 | 仅 TRAIN 中的基准可出现；确认历史、校准和留出不能混入。更换研究输入不能复用该清单。清单不是在线许可，未达标研究仍保留为失败证据。 |
| 在线准入与选样 | Economy 的受控维护入口核验收据、训练清单、观察原文与独立用途授权，按同租户、客户端、所有者和配置组物化可查询修订；估价器仍只检索和重定价，不解释评审正文。 | 隔离 MySQL 验证无许可不可用、有许可可用，排除当前任务、外域和非训练成员；两种来源按稳定键分页，禁止逐候选查询许可或反序列化原始响应。 |
| 固定报价 | 复用原报价事务核对贡献样本的计量修订、备案、评审、许可代次及校准头；不在事务内重算预算、不调用网络。 | 准备与提交之间撤回、替换、用量修订以及撤回再启用都不能以旧准备写入报价；已确认报价不追改。 |
| 全链验收 | Agent/Runtime 补足派发前可信配置，Economy 不推测未知动作；推荐另行做独立盲标与真实网关冷/热延迟测量。 | 缺可信配置或真实样本不报金额；分别报告报价覆盖率和留出误差。未获授权不执行付费基准或部署。 |

**B74 及后续实施顺序（11月24日，未上线）**

| 顺序 | 本批责任与边界 | 验收/停止条件 |
| --- | --- | --- |
| B74 · 材料读取 | 推荐负责筛选有效关系、保留不同角色和稳定顺序；工作区负责按作用域读取文件头及指定版本元数据。推荐与独立预算继续分别执行最终复核，不共享跨事务缓存。 | 隔离 MySQL 计数 SQL，覆盖空集、101 文件分块、交错选择、修改、越权和缺版本；不以 SQL 数代替接口延迟。 |
| D 下一批 · 事前配置 | 代码核对：`TaskQuoteIntentService.begin` 在 `IndependentTaskQuotes` 检查事前配置前准备特征；§4.4.1/§4.4 明确共享编码失败返回 502/503，不能为了加速持久化不可估算批次。保留此顺序。生产没有 `ProspectiveTaskExecution` 实现；先从派发侧核对是否有能绑定到点将时事项、需求、材料及候选的不可变执行配置。 | 若能绑定，验证确认前的配置变更及锁内复核不做网络调用；已确认后的合法返工仍按§4.3.1处理；若不能绑定，列出需要改变的派发契约，不在 Economy 合成配置。缺权威配置不返回金额，保留幂等重放。 |
| E · 分开验收 | 将真实材料、授权技能、真实 ES 纳入同一隔离链路，分别记录网关冷/热、SQL、锁等待和接口延迟。之后以独立标注留出集和合格完整成本样本评估推荐、预算。 | 付费基准需授权；无标签不报准确率，无合格历史不报预算误差。生产发布及 FULL 不包含在开发验证中。 |

另有一段不能合并：独立预算在开始和提交时均调用 `snapshotTaskInputsWithinLockedTask`。其 `validateAndSnapshotInputs` 按材料加文件锁、关系锁并核对版本，提供确认报价所依赖的授权摘要；B74 的只读元数据不能替代这些锁。下一次多材料压测分别计工作区读取和此锁定目录的耗时/等待；如需优化锁路径，先验证与撤销、换版、确认并发时的锁序和摘要一致性。

**D75 事前配置与授权目录复核（11月24日）**

- Agent `assignForDeliberation` 固定承办人、需求修订、材料以及 `DELIBERATE/EXECUTE_SKILL` 两项权限；这不是“已选择某项技能”。`TaskBillingService.Binding` 绑定需求/资料摘要、候选及批次，不是未来工具清单。具体执行的 `create` 才读取 snapshot；`skillCommand` 校验该执行的安装、版本、包与授权后构造命令。当前不能从点将授权得出同一事项后续所有命令。
- Runtime 已有 `prospectiveNativeGroup`，并非不会测量。它要有明确的技能、工具、网络策略和指令摘要，且仅在引擎/工具链等本地事实可用时输出组摘要；实际派发也使用相同的摘要定义。缺口是**谁在报价前拥有并提供这些选择**，不是缺一套哈希算法。开放议事没有这些事实；不得把“空技能”当作未知选择，也不接旧 PLAN、心跳或用户输入补值。
- “派发兑现”的适用范围：若新增事前确定的事项类型，需明确其初始执行配置与确认前变更语义。但依§4.3.1，**已确认后**合法返工换组只影响样本资格，不阻止业务执行、不改固定价、不重扣。不能把预算数据不足升级为所有运行的新门禁。暂不改运行权限或资金绑定。
- B74 的 101 文件夹具覆盖工作区只读投影；预算/点将复用的授权目录按 **32 个不同文件版本** 封顶（同一版本 INPUT 优先）。因此以 1 和 32 验证正常目录、33 验证边界，并保持并发文件撤销的锁内复核；不以 101 文件元数据成功代替整事项报价成功。

下一批整接口验收：在既有签名 HTTP / 隔离 MySQL 夹具中接入真实工作区关系和材料元数据、任务锁定目录；用真实的“没有事前配置提供者”装配，而非提供一个虚构的正常组。区分全局编码失败（不固化批次）、成功编码后候选缺配置（固化不可估、无金额）、同 key 重放（无需再次编码）及文件撤销；核对资金流水不变。该验收不替代可估分支已有测试，也不产生训练样本。

**B78 推荐技能目录的查询范围（§3.2 / §6）**：核对发现，管理端的“全部已发布商品”查询曾被推荐路径复用，并为每个不同安装版本再查一次批准记录。推荐只需回答“此已获授权的安装版本有没有仍可公开引用的用途”，不应载入未引用商品的标签、价格或权限清单。候选/安装范围及实时会话证据仍由原服务判定；仅合并通过原筛选的版本。批准的是安装版本，标签来自仍在发布的商品，当前新版本不能替代安装版本。管理端仍可按自己原合同列全目录；最终推荐复核不跨事务缓存。

**下一步：同一条推荐链路验实际负载。** 前次 108 人实测只有每人一条声明本领，安装和材料来自夹具替身。将真实安装授权状态、多个证据文档、任务关系及旧版本材料接入同一个隔离 HTTP/MySQL/ES 验收。分别归因目录批读、Runtime 会话证明及租用关系读取；后两项仍是逐个有安装的候选执行，不能用本次目录查询改善宣称全部候选查询都已批量化。另测撤权/撤回后旧 ES 命中不得作为正向证据，不查询历史聊天索引，不采真实用户文本。

**B79–B80 分批验收计划（不改变生产接口）**

| 批次 | 责任边界与输入 | 判据及不能推出的结论 |
| --- | --- | --- |
| B79：声明本领与材料 | 签名推荐 HTTP；工作区读任务关系与所选版本，Agent 读取当前声明，ES 仅检索当前允许的文档。1 / 108 人各有两条声明，事项各一份材料，1 / 5 / 10 并发分组。 | 编码器看到材料名而非存储 URI / 内容摘要；不调用存储或写服务。一人撤回全部声明后仍返回该候选，证据为空且为 UNKNOWN，隔离索引两份旧文档仍在。报告热 P95、错误和降级；此批不用来证明安装技能、外网冷延迟或匹配精度。 |
| B80：已安装用途 | 沿用同一链路接入技能模块真实受管状态、安装授权、批准版本及仍发布商品；加入仅靠技能取得证据的候选；区分真实会话证明与受控运行目录。 | 撤回前须先命中 `INSTALLED_SKILL`，撤回后留下旧 ES 文档再验不可引用。按有安装的候选数分别观察目录、会话和关系读取；若出现逐人查询，先定位责任层，不能在推荐层复制授权规则或跨请求缓存撤权终检。另测链接固定旧版本、最新版本已更新的材料。 |

B79 隔离签名 HTTP 专项实测（每格 30 个热请求，单位 ms；不是线上 SLA）：

| 候选 / 声明文档 / 材料 | 并发 1 热 P95 | 并发 5 热 P95 | 并发 10 热 P95 |
| --- | ---: | ---: | ---: |
| 1 / 2 / 1 | 99.396 | 127.232 | 197.304 |
| 108 / 216 / 1 | 111.152 | 246.257 | 394.390 |

180 个热请求均合法、未降级、未增加编码调用。两个首次请求（缓存冷、编码器为替身）分别为 479.800 / 163.237 ms，各 1 次，不能计算有代表性的冷 P95。声明撤回前有据，撤回后同一候选无证据、UNKNOWN，独立索引仍有原来两份文档。并发 10 的 108 人组累计 1,140 次 SELECT（38 次/请求）、检查 59,760 行，50 次行锁等待、累计 2,913 ms；这不是单请求等待时间，也不足以单独归因到某张表。下一批保留相同观测窗口增加安装事实，不用删除最终授权复核换速度。

**B80–B82 负载与职责复核。** B80 的租用关系实测每请求 28 查，B81 只在 `SkillRelationshipAuthorizations` 合并同次观察的精确候选/提供者键，复用原已支付 INITIAL/当前绑定/租约查询条件；管理单查和最终事务不改。相同夹具（108 人，14 人有安装，30 个热请求/档）下，10 并发从 731.504 到 658.707 ms；840 次关系查降到 60 次，但仍超目标，不能把 SQL 次数下降当作端到端验收。明细及证据见下方批次记录。

B82 已将已安装技能的正向租约投影及真实 Agent 注册证明接入上述链路。1/5/10 并发的热 P95 为 193.820/555.629/882.510 ms；后两档超标。每请求平均 159 次 SELECT，其中租用关系仍为 2 次；新增测量包含持久会话与身份校验、正向租约的解析，不能把差值全归给某一个方法。账号来源、运行目录和外部编码仍为夹具。下一步按表摘要和每次请求逻辑调用分别归因；事务内一级缓存可使命中同一查询的重复调用不再产生物理 SQL，不能用 Java 调用数推算数据库往返。自检发现 `currentRegisteredProof` 调用 `hasChannel → isCurrentBinding → validateCurrent` 后又校验一次；处理前须区分**同一次绑定观察的重复读**与**初读/最终复核两次观察**。不得取消校验期间绑定被替换的检测，不把 Agent 认证规则搬进推荐，亦不能把 Chat 实际目录的 `currentBinding` 回调成本记为已测。

**B83–B85 实施边界。** 认证模块只为已发现且有安装的候选观察本节点注册通道；不把 socket 在线当成身份授权。对同一观察区分运行时、安装、身份、绑定四类实库读数（按摘要的主表分类，含候选发现的同表读），每个签名请求仍有初读和返回前复核。B83r 的 14 个安装在每个 30 请求窗口触发 840 次安装读取；B84 按至多 128 个通道分块，仅取证明所需字段，账号按块/提供者复用，身份仍由身份模块核定；某个绑定失效不能让其他候选取得或丢失证明，数据库故障不作为离线。该批读不是资金操作或执行准入，不跨请求缓存。压测由隔离实例执行，不记录 SQL 实参或凭据。下一档用既有测试依赖接入 Chat 的实际目录与当前注册绑定回调，不将 Agent 的生产依赖反向连到 Chat，也不把直接注册测试目录说成完整 WebSocket 握手。

B85 在 Agent **既有测试依赖**接入 Chat 真实 `SkillExecutionSessionRegistry`，使用它正式的 `register/lookup` 与持久化 `isCurrentBinding` 回调；未增加生产反向依赖。复核发现另一个共用该事务测试的 `managedHostingRegression` 源集也需要安装夹具，已补上。实测四表中安装表每窗口 900 查，明确分为 60 次批读和 840 次目录回调引起的单查。P95 211.006/563.319/1093.458ms。**B84 的 559.448ms 不能用于声称真实目录的 10 并发结果**。本轮未接真实外网编码、完整 WS 网络握手或真实标注。

B86 优先处理真实目录与认证的重复观察：区分会话、所有者、安装、主机、实例、代次及注册回执/连接/持久状态的各自权威；Chat 目录当前在全局同步方法中调用可能访问数据库的活性检查，须用同时读取不同 scope 及读取中换绑/撤回用例验证不串行阻塞、不返回被换掉的依据。任意同代次或相同 agentId 不能代替同一已验证连接；不新增通用跳过鉴权开关，不改变执行/资金入口。优化后按 B85 固定数据/回调复测，不以无目录回调的低负载结果达标。

**B86 后续的实施顺序与停线条件（Owner 自检）。**

1. 推荐先按 B85 同口径比较延迟与安装表单查。目录锁改动只解决不同主体互相阻塞，不以少持锁推断少读库。未达热 P95 500ms 时保留失败窗口，下一步对照 `recommendationFacts`、`currentRegisteredProofs` 和 Chat 的注册回执回调逐段消除重复观察，不改候选范围或排序阈值。
2. 若复用同次批读的认证结果，必须能辨认**具体绑定对象及连接**，寿命不超过单次观察；返回前另一次观察独立进行。Chat 仍检查本地注册回执、持久状态健康和目录歧义；Agent 认证负责持久身份、安装和代次，Skill 负责商品/租用与引用。先测同代次换 socket、同主体双连接、撤销、认证异常；不能证明者不采信，不给执行或资金路径开放捷径。
3. 预算只承认报价时就已确定、能被实际派发复核的配置。无此配置的开放事项沿现有不可估状态返回，不用推荐分、事后轨迹或默认空技能补金额。若要扩大这类事项的报价覆盖率，先评审执行分组和覆盖率目标，再改报价逻辑。真实留出数据到位前，推荐和预算分别保留未验收状态。


**本轮开发顺序及停止条件（11月24日）**

1. C25：Agent 在单响应原始计数与规范化计数之间作交叉核对，Economy 仍只负责归属、冲突隔离及账本；迟到 FINAL 可重绑证据版本，不扩大已关闭的来源数。只证明该响应的测量一致性，不推断执行整体覆盖。
2. B15 与 C 后续无数据依赖：先在独立 ES 索引验关键词/向量检索、撤权和版本切换，再评中文留出集与并发延迟；没有真实检索或标注证据，不给 HIGH 准确率或 P95 承诺。不得对聊天记忆索引验证。
3. C 投影分两步：先补齐乱序前驱与 REQUEST/FINAL 修订关联，再按 capture 分页读证据、锁外验完整来源图和关闭摘要、按读取时的输入修订号条件写回。测试须包含前驱晚到、同响应被两请求引用、投影期间补证、旧投影不得覆盖新状态；任何一个失败都不放开样本资格。
4. D 只消费通过 C 校验、且由事项权威验收事实确定的样本；先做同批报价重放、无样本不可报价、参考价与实际结算隔离，再接 Web 独立预算。E 在非生产分别验推荐质量、延迟和预算误差；计量入口覆盖未核实不启用真实样本。

**B53–54 核对（推荐 §3.2 / DFX §6）**

- 分清检索段与接口总耗时：使用单独启动的 ES 9.3.0、固定授权文档和合成 1024 维向量，以真实适配器完成 PIT 打开、覆盖查询、两路检索、候选融合和 PIT 关闭。每种候选数分别按并发 1/5/10 跑 30 次；每波用同一起跑信号，统计所有样本耗时，并另报错误和降级。P95 为升序第 29 个观测值；不以系统热身、固定输入的查询缓存收益冒充冷编码表现。1 候选是对照，不代表线上典型规模，108 候选各一条公开证据也不是最大文档压力。源测试只在显式指定专属端口、集群名和负载选项时执行，不触碰已有索引。B53 使用 384MiB 堆；与详设目标资源不同，B54 使用新建的 256MiB 隔离实例复验，绝不修改生产堆。
- 推荐权威性：核实 B53 以前的 `getTaskRecommendationInput` 先查旧计划，再由正式快照覆盖；缺快照时会吞掉需重新确认错误并保留旧摘要甚至 ID。B54 将该入口改为只读正式需求，对比根与快照版本；404/409/503 沿原推荐接口输出。普通详情、报价、任务授权和历史索引不作联动。注意缺快照时反复重试不会修复数据：应先确认正式需求；没有这类有效用户数据时不为此引入历史迁移。

- 夹具收尾：按各自随机 unit 和 InvocationID 停止，复核两个 unit 均无主进程（MainPID=0），显式 stop 后包装进程退出码均为 143，ControlPID=0，systemd 留存状态是 `failed` 而非 `inactive`；不清除记录，不把测试进程消失等同于服务正常退出或生产回退验证。

**11月24日 B51 / E03 对照检查与交接**

- 推荐（§3.2）：B49 验证 210.998 秒失败，原因是测试改写 Mockito 桩时意外执行旧桩；B50 修复后 158.475 秒失败，原因是服务测试命中缺少物理索引，实际返回 UNKNOWN 而非预期 MEDIUM。B51 只纠正模拟 ES 命中的代际，不放宽线上策略，也不更新索引。B51 新 SSH 握手被 worker 拒绝，未触发构建；检查同任务已认证的复用连接仍存活后，经原验证入口执行，不绕过主机身份检查。
- 质量验收（§6.1）：E02 初版 35 项中 6 项出错，MEDIUM / 正向判级分子未初始化；修复版 `e09d30c017025f48fc9364ed7b37bda1756000f6` 从固定树导出后 35 项全过。E03 `9882095cc70ba794601ab5d13873edbdf0f26d98` 同样 35 项全过，新增对照：即使整批 API 响应与运行清单一致，若与评估前单独固定的 rankingVersion 不同，也不能出具该规则的质量报告。此举防止校准制品未加载时把基础排序误评为新规则。这里只是工具和夹具，不是实际推荐准确率。
- 预算（§4.3–4.4）：本轮在固定 API 候选核对 `IndependentTaskQuotes` 的真实注入点；`ProspectiveTaskExecution` 仅有端口和测试替身，`QuoteTarget` 只绑定 agent/provider/绑定及策略修订，不提供将来整事项的技能、工具和路由约束。即使已有历史 READY 样本，生产也不能仅凭这些字段匹配执行组。若首发要求点将前就能给开放式事项固定价，应先明确可报价的执行策略及其派发约束，再由 Agent 对同版事实先读、锁内复核；Economy 只按该组与同代价目估算。不得从历史 PLAN 或浏览器补齐，没有基准不报价。
- 下一验收顺序：固定待测规则与独立标签，再跑真实响应和冷/热并发 1/5/10；报价先取得可约束派发的事前事实，再做整事项留出误差与可报价覆盖率。两线分开，均不以测试样本、历史构建时长或线上健康代替业务指标。

**C34–C35 双端联验计划（§4.2.4）**

- C34：Runtime 测试侧提供仅连本机临时端口的发送夹具；测试会话由父进程经标准输入提供，不读取真实账户。用生产捕获与投递代码发送一次缺少用量的模拟响应，七份修订回执分别验证。接收端在提交 RESPONSE 后丢失回复，必须按原 receiptId 读回；再只移除本地 RESPONSE 回执重投，要求取回原账本修订。Runtime 单测中的接收端仍是模拟服务，不能证明数据库只记了一笔。
- C35：由 API 的隔离 HTTP/MySQL 夹具启动已固定版本的该发送端，API 提供原运行身份及归属，Economy 按原事务写入。验收要同时看真实认证、七份收件、一次回读、重投不增加账本修订及未测用量保持待补而非零元；换会话归属应拒绝且数据库无新增。未完成该项前，不开放预算样本。发送端与 Java 端分别固定 commit，不能默认读取共享工作区 HEAD。

**C35 网关路由修正（不关闭双端联验）**：沿 Runtime 实际公网入口核对，原 Nginx 源白名单有 POST usage，漏掉了 API 已定义的原 run 精确回执/记录 GET。根候选 `5c88455fcb8173e4416d59be5057c43637457f5f` 仅补 GET，不开列表、其他方法或通配代理，不在网关验证业务归属。固定候选7项路由测试通过；另以真实 Nginx 1.13.12 和独占环回模拟上游检查：两种合法读原路径/认证头/关联头均透传，响应关联头保留；两种错误方法405、三种错误路径404，五个拒绝请求均未触达上游。没有安装/reload，也未验证线上响应。此项单独证明网关转发；C35 实库断言见下。

**C35 实库结果（§4.2.4，单根、单次响应、无用量）**：固定 Runtime `2b50ed5070fb9abd7017c905e46aa221b3dbcfb8` 与 API `720b2f898df6075e1aa57a316581a92c212cdfd6`，由已授予执行的原安装签发隔离 session。独占环回 HTTP 将请求交给 Spring MockMvc 的正式请求封装、原生认证 filter、Controller；身份/安装/原授权与证据账本均查真实 MySQL，用户目录返回固定有效账号。接收端确认数据库已有账本修订才断开连接；随后观察到 GET 同一 receipt、两份 FINAL 和再次 POST 同一 RESPONSE。最终数据库有 7 份收件、1 笔 attempt、1 条修订，PENDING_USAGE 且金额为 NULL。原执行的授权归属不再匹配时 GET 404，撤销安装后 401，最终计数不变。非 Tomcat/生产全栈；未执行投影事件消费者，不能证明样本 READY 或覆盖多 epoch。下一步以独立事项验证完整计量的投影和漏来源的拒绝，不能把本批未决样本用于估价。

**C36 后续开发顺序（非发布承诺）**

| 顺序与责任 | 本批交付及与详设的核对方法 | 不通过时的行为 |
| --- | --- | --- |
| 1 · Runtime 响应观察（§4.2.4） | C37 只处理同一 JSON 对象重复字段：在 JSON 与 SSE 都按解码后的键名判歧义，保留原有数字字面量检查；不改转发、账本或价格。C38 已改为流式跳过正文值，跨块大正文和尾部非法转义已定向验证；不等于生产链路压测。 | 歧义事件不出归一化计量，不中断业务流；不把该修复当渠道覆盖证明。 |
| 2 · Agent 原派发与 Runtime 实际出口（§4.2.3–4.2.4） | 从持久的 execution/run 授权与实际引擎、渠道、工具约束分别取得事实，在 Agent 比对；先选能证明全部潜在收费出口的一种真实配置，以双端实联覆盖完整结果、配置漂移、工具及重启后新 epoch。Economy 不解释 Runtime 配置。 | 当前 API 投影无可信策略，Runtime 固定未验证；仅靠 PLAN 自报、CLI 版本或技能为空不能升级 COMPLETE。没有可信出口证明时报告具体缺项，不改变正常派发来迁就报价。 |
| 3 · 推荐质量与预算分别验收（§6、§7） | 推荐使用独立人工标注和真实排序，分冷暖及并发 1/5/10 验延迟、命中和覆盖；预算仅用已验收整事项的合格修订独立留出，核对金额误差、低估与可报价比例，再验确认/资金。 | 空数据不报准确率；未达门槛保持推荐置信未知或预算不可用，不编造样本，不擅启付费基准。 |

**C40 核对发现（§4.2.3–4.2.4）**：`runNativeExecution` 的执行指令要求调用本地 `result_propose`，有文件时还可调用 `artifact_stage`。C41 源码再核对：`NativeArtifactSession.finalize` 对不要求文件且没有数据 schema 的终态另有 revision=0 纯文本回退。因此指令不能证明每个成功事项实际执行了工具；不因计量要求改变该业务语义。单次纯文本请求通过不等于此类多请求事项完整。下一步按原生工具执行责任层核实本地调用/返回与随后 HTTP 请求历史项（含非文本返回）的对应关系，并验证完整任务的所有请求；未绑定的工具历史仍判未知，不把工具名或“本地函数声明”当作免费证明。供方内部隐式路由/最终账单不是本地采集可证明的范围，不能作为阻塞客户端边界验收的无关前提。

**C36 当前修订的样本排除（§4.2.4、§4.3.1）**：Economy 原逻辑把同一事项中成员仍在传输与当前覆盖投影已明确 INCOMPLETE 都归入等待。修正后，不读 Runtime JSON、不增表和查询；沿既有成员查询，仅使用 `projectionRevision=inputRevision` 的无冲突投影。已验收且集合核验通过的事项，有当前不完整成员则该修订 EXCLUDED/USAGE_INCOMPLETE；过期或缺投影仍等待。有新证据后可重算同一样本，不删除历史判断，不动确认/资金。C35 实发测试已接入生产恢复及覆盖处理器，按 SQL 中实际登记的作业键执行乱序恢复；不是主机调度器定时/吞吐验收。独立事项测试的成员覆盖投影由夹具给定，不是完整生产正例。

**C47 整事项验证范围（§4.3.1、§6.1）**：使用同一组受限原生双请求证据与两个隔离事项场景。由测试给定上游估算、参考价和验收决定；由真实服务负责确认报价、冻结成员、收取固定价格、归集用量和发布样本修订。场景一验证两次调用逐笔按测试价重算；场景二增加无计量的返工成员，即使首次执行已经 COMPLETE，也不得得到部分金额或 READY。两种场景都不得把重算金额当实际网关账单，也不得重收费用。该验证不是生产事前配置提供者或估价留出集。

**推荐对照检查（§3.2、§6）**：C47 核查时线上路径尚未消费独立校准评级。B48–49 候选已实现版本化评级、不重新评分的稳定分组、模式与索引漂移时的弃权。B48 准备阶段 SSH 握手被拒，未开始构建；随后 B49 将实取物理索引纳入校准范围。实际验证见各批记录；测试阈值不是生产阈值，仍缺独立标注/盲测与冷热并发 1/5/10。不得以新代码代替效果验收。

**C45–C46 对照详设 §4.2.4 的核查**：C45 在测试渠道先完成真实部署配置测量并生成承诺，再允许事项发车；未从随后 PLAN 反算准入值。两次请求的记录与十条投递记录的摘要均可核对。C46 仅在 API 测试资源中固定这组无正文的证据，用现有认证、MySQL 与原作业处理；这是跨进程记录的原样回放，不是生产用户样本或两个服务同时在线运行。源码审查发现 `NativeResponseOrigin` 已在账本关联前校验原始/归一化计数；因此 C46 删除 C44 覆盖投影内的重复数值运算，保留投影对关联关系、逐条异常、清单和原准入配置的判定。该候选的实际核验以对应批次结果为准。

**C43 后的实施边界**：无技能、无私有工具、无额外网络和实时搜索的 TASK 本地文件策略，已在实际原生执行入口、隔离引擎与本地 HTTPS 测试渠道跑通两请求用量闭合；该证据不是供方账单或已验收整事项。API C42 冻结独立准入摘要，但尚未以该批真实记录贯穿 API 认证、关联、投影和整事项样本。C44 另查出：上报的异常原因与非空归一化计数可能互相矛盾，即使最终清单闭合也不能当作完整用量。由 Agent 来源投影核对，保留原证据，不拒收、不重发业务请求。

**E01 推荐效果验收工具（§3.2、§6.1）**：已在[既有离线性能目录](../../ops/performance/README.md)实现独立标注/接口运行双输入评分。输入、配置及评分程序绑定摘要；公开候选顺序用于Hit@3，正等级覆盖率另算，不用排序命中冒充业务推荐。合成断言覆盖缺失/重复候选、跨分区同族、不同检索模式、资料不足/无HIGH分母及族内相关性；性能目录34项Python测试通过（其中本项6个用例）。该CLI不改在线阈值；当前无独立人工标注留出集，**不能报告95%精度、90% Hit@3或可上线**。下一步需先盲标固定事实并冻结配置，隔离运行真实推荐结果，标准见工具说明。

**剩余报价开发计划（11月24日，对照§4.3–4.4.1）**

| 顺序 / Owner责任层 | 开发与验收边界 |
| --- | --- |
| 1 · Agent取价准备 | 先验事项访问并重放；新请求才观察原确认需求、同口径授权资料和候选；编码在锁外，复用推荐缓存。重放不得重读材料、模型或价目；同文件版本不同用途仍须核对同一物理内容。 |
| 2 · Economy金额计算 | 对同组已选整事项逐操作重算，再归一化加权；权重比值出现无限小数也只在最终整数文取一次上整。验证极近整数边界、重复样本、无样本；这一步不授予样本资格。 |
| 3 · Agent确认事实 / Economy样本与选择 | 在原确认事务冻结需求、特征和候选执行配置；验收终态、成员集合、每个成员覆盖三者都要绑定修订。隔离实库验证取消、返工、迟到补证及并发修订。经独立留出集校准的组才可用；没有真实基线不启用。 |
| 4 · Agent HTTP、Economy资金、Web | 独立取价端点复查输入及所选版本后原子写批次/报价，沿原资金确认绑定；Web同一意图重试沿用key，仅明确可用金额可提交。分别验竞争重放、候选局部不可用与依赖故障、页面迟到响应。 |
| 5 · 质量验证 | 非生产分别报告推荐准确率/覆盖率、冷暖与并发P95、预算误差和可报价覆盖率；没有实测不报达标。上线另计。 |

**事前执行配置（11月24日，§4.3–4.4）**：D31在Runtime现有native profile内共用配置测量。显式空技能/无模型目录不同于来源缺失；变更包字节拒绝计算。三摘要只是本机配置可比性，不是安装归属、任务授权、计费来源完整或计量对账证明。核实到启动时完整测量CLI会执行本机`--version`：报价请求不能触发冷启动/探测，后续复用已验证安装的测量并只读重查身份；不在请求线程启动profile或从心跳抄型号。实际候选和共享工作区的私有工具路径并不完全相同，必须由当前实际派发器的工具目录和系统指令得出摘要，不手抄另一版本。API端尚不能据此生成AVAILABLE。

**D33 对照实际创建链路发现的约束（§4.3.1 / §4.4，未放宽合同）**：`ChatActionExecutionService.admit`先拿已分派事项的assignmentRevision/grant，再由`prepareNative`按本次动作的技能/输出参数固化快照。报价发生在点将之前；`QuoteTarget`的binding、策略修订不能代替尚未产生的动作选项，尤其不能默认为无技能或无结构化输出。Runtime能比较一个已明确的配置，不代表Agent已经有未来整事项配置。后续先核对是否有在报价时已生效且真正约束派发的执行策略；有则由原授权/派发责任层提供可复查版本，无则明确弃权。如果产品要求为开放式、多动作事项事前报价，需要评审针对已约束执行策略范围的整事项分组及留出校准，而不是伪造单次动作快照或改变正常执行流程。

**D18调度与上线前置（§4.3.1 / DFX）**：Economy 负责 样本证据修订与派生的待处理索引；Agent 只按进程授权分区发现任务、向原 Task 调度器发送业务键，使用真实来源解码器。每页最多64个样本，各样本独立重试；发布后的 WAITING 不循环扫描，只有证据修订变化才再次入队。该上限是发现页大小，不等于大事项计量内存上限，仍须压力实测。无须新推理进程，也不应在验收/扣款锁内完成此读取。部署前必须核对实际表结构：`CREATE TABLE IF NOT EXISTS` 不会升级已存在的旧表；若已有该开发版样本表，须经显式维护补齐生成列、两个范围索引和历史修订表，不依赖应用启动修表，不自动删历史。本批未执行生产DDL。下一步分别验样本选择和留出校准、独立取价与手选交互；测试数据不能成为启用报价的基线。

**近邻与校准开发核对（11月24日，§4.3 / §6.1）**：D20按当前READY、归属、确切执行组和特征代次选历史，排除目标事项自身；D21将逐操作规范数量与来源承诺一起固化在不可变修订，取价不应回扫原始日志或全量反序列化旧报价。此前开发版的建表语句不能自动迁移已建表，也不能把只有引用的旧修订视为已测量，发布前另行显式处理；生产未操作。后续实现流式遍历适用组、只保留最近k条、选定后才读取数量和冻结当前参考价。成本是同组样本数×向量维数，不承诺样本增长下的热路径P95，须用代表规模分组实测。校准/留出不可随机拆同事项或模板族，前段真值可用时间须早于下一段预测时点。每个留出事项都有报价或明确弃权；分别公布覆盖、误差及零真值绝对误差。算法和合成断言本身不激活任何分组。

**待解决的真实零成本边界（§4.3.1）**：`MeasuredTaskRepricing.reprice` 对空操作列表拒绝估价是必要保护，但“缺少操作证据”和“派发责任层已证明所有成员都从未派发且不可再领取”不同。后续样本投影须传递后者的独立证据及修订，不能放宽空列表或伪造一条零价工具调用。收到证明前不将该事项用作零成本样本；此限制不影响有实报零数量的操作。

**整事项读写核对（11月24日）**：跨页读样本时以已确认报价、事项冻结集合、同一租户/客户端/归属/事项/承办人的当前执行投影为边界。经济模块不解析 Runtime 的原始协议；来源适配器只将其明确支持的完整计量范围转为逐操作数量。不能仅因查到若干 RESPONSE 就认为没有收费工具，不能因为其中64项齐全而忽略第65项。昂贵的逐笔读取、计算和序列化不放进资金事务。样本可入选、分组校准通过和最终可公开报价是三个不同结论。

**报价前的配置事实缺口（11月24日核实）**：现在的候选DTO只有公开目标摘要、本领和内部provider Owner；Runtime v1心跳只送身份和健康。原生 `nativeDispatchGroup` 依赖实际CLI摘要、模型/effort、指令摘要、工具策略和已验证的技能包/布局，在派发阶段生成。历史PLAN能证明当时派发，不能证明下一次请求仍用该配置。实现独立报价时，须由配置/运行绑定责任层提供可按安装代次及确切执行配置失效的可信事前快照；若工具/技能组合要到执行时才能确定，该候选不可用，不能伪造分组或用心跳新鲜度代替。另：冷启动不能循环依赖「先有成功报价再有历史」；经成本授权的基准需有独立准入与完整计量，不能插入虚构的已确认报价或者把合成测试数据当基准。

**实际执行分组仍缺的证据（§4.3.1）**：原生技能准入的 `PersonalWorkspaceExecutionServiceImpl.create` 使用指令、输入等整份快照散列作为 `requestHash`，成员登记的 `admission_sha256` 正是这个散列；它不是执行配置分组键。同配置不同输入本应可比较，不能用这个值与报价时的 `executionConfigSha256` 作相等判断。`METERED_CAPTURE_V2` 也只声明采集协议，不证明工具/来源覆盖或执行路由未变。后续须在实际派发责任层固化配置与覆盖策略证据，和原确认快照对照；证据不足不报 READY，不能改从候选展示名或历史价格猜测。

**开发发现（§4.4.1）**：本项目固定Spring AI 2.0.0的Embedding SDK默认最大重试数为3；原Chat BeanPostProcessor只处理Chat属性，不能用来证明编码只外发一次。已在公共配置中仅关闭OpenAI Embedding SDK重试（也影响共用该Bean的聊天记忆写入失败处理，不修改索引或数据），并增加三环境配置回归。已用环回模拟网关验证发送次数、实际路径及1024维请求/返回；没有外发付费请求。

**B下一批的架构约束（对照§3.1核实）**：`AgentServiceImpl.listTaskAssigneeCandidates` 依赖当前用户和任务授权，`SkillManagementService.recommendationSkills` 的入参假定候选已由发现层授权。后台索引消费者不能伪造HTTP用户，也不能自行拼一个候选DTO当作公开证明。B12已对自有本领复用权威读取并接入原调度；B14已对技能用途复用技能层当前安装/可披露事实及本节点会话证明，不把原登录态查询当作调度API；索引键只作定位，不当授权。验证要能区分“关键词已可用但向量尚缺”与“证据已撤权”；旧任务迟到也不能把撤权证据重新推荐出去。

**固定候选验证（仅开发，均未安装）**：

- `cyf-rb-1123-a01`，API commit `b23b55efe0d70699a7f3e341335a28a9169ef5cb`。指定SSH worker上plan-only→串行Gradle→分层/包→回传85.72秒；113项JUnit通过，0失败/跳过。真实Spring AI客户端以独立合成凭据命中`POST /v1/embeddings`，拒绝错模型/错维，429一次请求。RRF覆盖平分最佳证据、缺路、越权候选及非法分数。
- `cyf-rb-1123-b01`，API commit `ecbdd48ccd1a2147f09acaf2687fbd89c5157ffa`。77.41秒，117项JUnit通过，0失败/跳过。授权后的缓存按tenant/client/owner、规范文本摘要、模板及配置身份隔离；合并同键在途、单订阅取消不影响其余、失败不缓存、并发限额不外发；规范化文本不读取附件正文。默认256个成功向量（约1 MiB原始浮点数，非总RSS），8个在途，10分钟复用窗口，非吞吐或时延实测。
- `cyf-rb-1123-b02`，API commit `0e4c65bb7275ea133572a6257d526fbdf2f663ba`。71.23秒，133项JUnit通过，0失败/跳过。技能责任层改为按授权候选每128人批读活动安装和授权；空状态批次跳过授权查询，保留原实时catalog、租约和产品发布检查。真实MyBatis/H2验证分区/候选隔离，129名无安装候选只查询两次状态。该结果不是生产ES或MySQL性能实测。
- `cyf-rb-1123-b03`，API `4fd5bee6e907b5d60166c55f4c62d2bc0654a415`，73.48秒，159项JUnit通过。原技能服务生成内部安装键和事实摘要（安装/当前产品版本、用途文本、授权及策略修订、引用状态）；推荐末端重观察，原证据失效返回409。保留原scope/实时授权，不把摘要、私有身份发往Web。心跳时间变化不使事实失效。
- `cyf-rb-1123-b04`，API `99ba4bdeb429cb8a24b1c56a5c3a1969c6af5d80`，54.24秒，**FAIL**。ES Java 9.2.2的请求反序列化不接受简写score排序对象，且实际wire的term使用`value`对象；三个环回用例失败。改为完整DSL并保留授权过滤断言，以新候选重测，不发布失败包。
- `cyf-rb-1123-b05`，API `41209fa3ad319b42d1fbca850adb9b4a74c5fdfe`，64.47秒，163项JUnit通过，0失败/跳过。ES正式Java客户端经模拟HTTP服务核对同一PIT、轮换句柄、先范围过滤再折叠检索、未入索引与缺向量的不同降级，以及公开序号重排不改变内容寻址。独立mapping/写入器已编译；未在真实ES安装mapping或验证效果/资源，不把环回协议检查当作实库检索通过。下一步：打通调度增量索引与推荐接口；候选发现仍有逐自有候选的能力读取，不声称SQL已全部批量化。
- `cyf-rb-1123-b06`，API `c80522cbf5dc56dd4e00cfc6c3a7798955039bdd`，85.64秒，20份JUnit XML、173项通过、0失败/错误/跳过。移除生成式judge、transport与推荐内报价；保留旧用量回执恢复。真实MockMvc响应对照共享fixture；空候选不编码，查询/ES在锁外，撤权/材料变化409，授权技能快照缺失503，错向量降级，未校准匹配仍UNKNOWN。JAR SHA256 `605db5be14fefc1954b9fed4f22a000266fa13f637809021962dd32f33dacc59`。这是接口切片，不是上线候选：独立报价未接、真实ES与标注留出集未验。
- `cyf-rb-1123-b07`，API `d62a99ac9f7bf222e64f351c29fc9a0dc6d764e5`，88.69秒，175项JUnit通过、0失败/错误/跳过。后置重查比较权威能力内容而非临时展示编号，使用新观察的引用序号及在线状态；真实撤权及内容变化仍409。资料按单次观察内文件分组，同文件双角色不重复读文件详情，末端复验不复用前次读取。确切版本byteLength只在内部观察保存，不并入编码文本、不折算token。JAR SHA256 `7683eb0cccfc1eac99b5d518d12fae784ab462c192c51e6a0e6ab2c413b5f569`。这未消除不同文件/自有候选间的逐条读取。
- `cyf-rb-1123-w01`，Web `1d343ad7fe90ebef148798de8e0fc06867965e1f`，198.28秒。指定worker 260项中258通过、0失败、2个既有native横竖屏用例pending；完成生产构建及回传，未安装。§3.3推荐信封已与MockMvc夹具字节对齐；DEGRADED仍可手选，不将其视为无候选；推荐卡片不再从返回项投影报价。
- `cyf-rb-1123-w02`，Web `4ec9c7a925c61762319246b5067e7e8afddb6581`，195.05秒，258通过、0失败、2 pending（既有native横竖屏专项，不计通过）。检查发现非嵌入页两处点将按钮缺报价仍能发出确认事件；三处入口已共用确认条件，保留手选/密议，未改资金授权，非预付事项无有效报价不能点将。产物 SHA256 `b1f9175d9818d7792ac76d8b90a1fa128112b382da0d188620ec650cde8d8b78`，未部署。
- `cyf-rb-1123-b08`，API `0717110c0c83b500cbb1c254965b141d30e6d197`，90.27秒，182项JUnit通过、0失败/跳过。候选权威SQL分页内一次联取公开运行名称/状态，租户、客户端、归属、canonical及binding必须匹配；失配保留候选但不泄漏对应运行资料。原实时会话准入仍由其注册表负责。101候选分页用例不逐人查runtime；另两项使用worker自建隔离MySQL 8.0.21执行（含跨scope、旧binding隔离），非生产压力/吞吐验收。
- `cyf-rb-1123-b09`，API `0f48257e1d1c81667b56cfbcbc136f702c2adc7b`，99.49秒，186项JUnit通过、0失败/错误/跳过。自有候选每128人批读直接canonical、绑定、所需历史别名和运行能力；不查询每个候选的模型价格/完整展示DTO。身份服务仍校验系统ID、类型、活动绑定及审计别名，Agent负责按确切绑定读取自有能力及岗位回退。三项隔离MySQL用例实跑，另三项Agent服务回归核对返回顺序、自有能力、外部不披露。JAR SHA256 `20309f5432e121b0bc68453e4ccbc422fe92b2c9c3f5c7b1f979630e238e4fb8`。旧的逐人自有能力查询已替换；实时会话readiness仍逐候选走原fence，需单独量化，不能声称全链SQL均已按批。
- `cyf-rb-1123-b10`，API `326c00657258e87f7e19e0a9b2ccbdd7bd7e045e`。Agent仅传当前已授权页中有运行状态者的精确executor scope；Chat单次遍历会话，只对目标执行原currentBinding，多个current一律不就绪，未改派单时单项准入。不增缓存/模型/进程。构建含回传120.35秒，186项JUnit通过；核对XML发现原报价测试集未含新增会话用例，不计该项通过，另起b11按实际source set补验。**性能限制**：安装、runtime与账户的现行认证查询仍随匹配活动会话增长；页内一次遍历不是一次SQL，未实测108/129规模端到端P95或锁等待。
- `cyf-rb-1123-b11`，同一API commit/tree；改用 `mmdU2TypedInspection` 收录会话测试，固定候选构建回传67.35秒，JUnit XML确认200项通过、0失败/错误/跳过；含注册表14项，新增129目标/多owner、同ID异租户、歧义会话、撤销及移除断言实际执行。JAR SHA256 `c6f09fb5edb1a8e90aac5e185720539656da7b034e819c2ad6b7ea28d1de9650`，未安装。
- C前置：根目录 `tests/usage-capture-v2-fixture.test.mjs` 用原Runtime摘要函数核对详设固定夹具（10+9条）：六类身份/证据摘要、修订前驱、ACK归属、来源与capture最终清单；两项离线向量检查通过。尚非可靠预写、HTTP接收、真实计费或训练样本。下一批先在受限出站路径验证持久预写与崩溃恢复不重发，再对原usage端点作同夹具对读。
- `cyf-rb-1123-c01`，Runtime `63c0f3e3f5a07c21dc63c3d6224ab6adbb542ce4`，FAIL。worker的旧短输出目录与依赖缓存不同挂载点，`cp --link`失败，未进入测试；保留失败证据，下一批使用同依赖缓存挂载的新输出目录，不改缓存或生产。
- `cyf-rb-1123-c02`，Runtime `4cba7fb8d58e4bd171c6d7802ad2710db1a3ba94`。既有执行私有目录下按原execution/run及已声明RESPONSE_V2模式建独占capture。PLAN/SOURCE先落盘；每次预留序号、持久化PENDING REQUEST、再验活动授权才交给发送回调。采用异步file sync→rename→directory sync；不记录正文/凭据，也不重开同capture覆盖原证据。指定worker 100.909秒，TAP 764项、754通过、10跳过、0失败，4项新增用例实际运行；正式包 `42c93188f8576d5d93805774baf7507bf6039a1007f9332214abc9d99bc067ca`，未安装。未接模型HTTP、不据回调测试宣称真实出站全覆盖。每请求另有序号预留文件，需实测磁盘/inode/预写P95；旧CONNECT不能产生新来源COMPLETE。下一片接受限路由与临时凭据，随后才在真实出站侧验证RESPONSE、停止/恢复/ACK。
- `cyf-rb-1123-c03`，Runtime `9094e71d6e5315941e2189ee70da78b6bc079b28`。在原RestrictedProviderEgress监听端口增加显式计量模式：按本执行临时token/Host/方法/路径验证后走原capture.dispatch；仅向固定HTTPS上游流式转发，重建请求头，不透传临时凭据、不跟随重定向；同模型authority即使重复列入additionalOrigins也拒绝CONNECT。旧模式保持原网络行为。指定worker构建与回传100.603秒；TAP 787项、777通过、10跳过、0失败，含实际环回TLS/文件预写/连接拒绝专项；产物SHA `205d28584e5ed224d7f1dde6bb77eb40cae2fa16e9d86c1446aa1aa711982eda`，未安装。该专项模拟owner/attach，不能作为真实计量netns隔离证明。当前Native startup仍先stage旧auth再建egress，尚不能启用RESPONSE_V2；下一步改为先建计量入口、隔离HOME仅写临时token，验证WS关闭、本地base_url/代理例外和真实owner/netns，再接逐响应与恢复，不以PENDING当费用。
- `cyf-rb-1123-c04`（北京时间2026-11-24完成），Runtime `1453a913d9877ba8493007dd93eb5d3149b6e52c`。Native适配器在显式传入本执行capture时先建受限监听，再暂存仅含临时token的私有HOME；模型地址只接受既有slirp网关的本次端口，WS关闭。真实上游凭据和经摘要核对的CA留在Runtime转发侧，初始化回读模型配置并沿原流程封存/删除沙箱auth。旧模式不改网络路径。指定worker构建回传103.58秒；TAP 788项、778通过、10跳过、0失败。新专项用真实Codex 0.167.0、bwrap/netns、nft与环回TLS模拟上游完成一次turn；实查启动凭据为临时值、初始化后已删除、上游仅收到一次预写为PENDING的请求及原模拟凭据。制品SHA `6c3ce4ddda4a0e7b21aa09301b7ad2d35506a8d0af667d4bf9f3cb8d50a3141d`，未部署/调用商业模型。证明仅限显式传入capture的适配器正例；正式命令签发/选择计量模式、结果与修订保存、关闭恢复/ACK仍未完成，不能作为完整用量或预算样本。
- C05/C06保留失败：C05在准备阶段的批次名字符串替换误伤controller pin，未启动构建；C06恢复准确pin后，观察器缺函数结束括号导致ES模块加载失败（270通过、37失败、3跳过），不作为验证通过。C07修复并先做语法检查后换新候选验证。
- `cyf-rb-1123-c07`，Runtime `04150fd3b0cef2187600e9e23e0098ae472eedb6`，104.23秒，TAP 790项、780通过、10跳过、0失败；包SHA `c7fb14d484cc1bff8c8850eaccf875dc444262742b3e242d74eb8554667f21e9`。实测真实Codex/bwrap/模拟TLS路径持久化RESPONSE及REQUEST修订：合成10输入(含3缓存)、2输出(含1推理)得到普通输入7、缓存3、输出2，实际收费身份仍未知。响应去重按原渠道命名空间和providerResponseId；重复请求保持独立引用并留冲突证据，不覆盖已有响应。未知版本、未明示字段、流截断和无响应不产生完整计量，不保存正文。专项验证UTF-8逐字节/CRLF、未知/缺失证据、重复身份和UNRESOLVED。观察使用既有HTTP读缓冲水位控制单个SSE事件/非流式JSON的临时内存，超出只使计量不完整、不截断业务流；须实测大响应覆盖率。尚无持久SOURCE_FINAL/CAPTURE_FINAL、退出恢复、API持久ACK和正式启用；未部署。
- `cyf-rb-1123-c08`（11月24日），Runtime `d696b4669fc9786d49ed4b02f3aeca458eaf3237`，测试、打包及回传104.856秒；794项、784通过、10跳过、0失败，包SHA `2020742573970ba411325edea7759066ac2d06f099d28a53fccdcc6113aa1617`，未安装。真实引擎＋环回TLS用例验证正常释放后两级FINAL、计数与摘要；异常退出缺停止水位、序号缺口、缺响应保持不完整。恢复复用原修订，只修复缺失的完成标记；保存命令的解析原会丢弃V2绑定字段，本批限于证据发现修复，不据此授权恢复执行或走旧上报。停机、业务已完成、跨scope、缺PLAN及在途落盘有定向验证。两份详设夹具共19条的来源身份、修订和FINAL摘要另经Runtime实现本地核对；不是API ACK验证。边界仍是单根来源epoch=0；原执行未固化模式、多源/迟到修订/可靠投递尚缺，本地封存不是整事项可报价证明。
- `cyf-rb-1123-c09`（11月24日），API `c1ff19a99cf93059ac0419679232233360e986c8`。Economy原有显式schema-maintenance入口新增capture、证据修订及提交回执三张表，不改钱包/遗留账本。回执按原范围、来源修订外键和请求摘要落库，只能从PENDING写一次ACK；存原十进制字符串，避免JS精度截断。定向H2/MyBatis独立事务验证跨租户、提交/回滚后重新读取、重复修订、悬空回执和ACK不可覆盖；不是MySQL或应用崩溃实测。指定worker测试/分层/打包及回传103.612秒，203项JUnit通过，无跳过/失败，包SHA `0b04ed221f6ed249a385d98eb3e17525b6ee557624c771fdaa13d2991da8ee24`。正常启动未开维护入口；未运行生产DDL。
- `cyf-rb-1123-c10`，API `7bd6b1841769f36af3f174fb11d6b202e71023db`。Agent侧六类wire记录校验复用SkillCanonicalJson，限定绑定和字段、响应计量原值白名单；不把通过摘要校验当作覆盖或收费证明。用独立API源码内与详设同SHA的测试夹具（`23c1dd3df298d8e6a01c75e53c85b0d02134a7f916f2f5a2d7d041f70d55c62d`），验证完整/缺响应两组19条证据，并拒绝换执行、换幂等键以及重算合法摘要后夹入未知计量字段。worker 93.902秒、204项JUnit通过，包SHA `d5ccddb57beb3446e3e5ffd80af91871791679a69463a2280406f1a03dd76f91`。当前为待接Controller的来源适配器，不伪造持久ACK。架构核对：历史账本的TokenUsageCost.Usage强制实际channel/model/tier，RESPONSE若计量已知但真实收费身份未知，只将精简计量完整留证，不能为调用旧接口虚构收费身份；后续关联与账本事务独立提交。
- `cyf-rb-1123-c11`，API `6e5011e62a86b82af192aef0f78d3f3a7f111dc0`，107.358秒，212项JUnit通过，包SHA `dfe5f13eced3aaf2ae4d95cb09a2f0ec4c3adfe25704dee87cadee121cc4ca4d`。V2模式/协议由服务端在新执行准入INSERT固定、禁止通用更新覆盖，列表命令投影持久值；没有从预算、浏览器或首个usage请求补造模式。新开关默认关闭；回归中先开启准入再关闭，仍投影原绑定。旧整执行计费入口拒绝完整或残缺的非遗留绑定，未触及费用账本；未修改钱包。迁移须在部署实体前显式加两列，不回填旧执行；未在生产运行迁移，非MySQL验收。
- `cyf-rb-1123-c12`，Runtime `3cecbd6339ea1fdf321ce62a519c3ab155fe4311`。协议对由wire与本地重读共用同一解析；fresh native运行选择原计量出口，在真实CLI测量后、引擎启动前根据原run与隔离布局固定PLAN/SOURCE，不从命令接收“文本计量完整”的结论。真实Codex对环回TLS上游验证预写、原值留存及新执行配置尚未证明覆盖全部潜在付费出口时保持INCOMPLETE。业务路径实际先suspend再release：已修正此前只有活动release才记录生产者停止水位的问题，正常suspend等待在途落盘并记水位，不提前写全局FINAL；也不因已经有业务回执就删除唯一计量证据。108.401秒、795项中785通过/10跳过/0失败，包SHA `c393dae3bb5a764182d385e620258324af186b53f59937c4dd939105af7166cd`。真实测试验证的是profile＋引擎，不是实际API派发/业务全链。恢复新epoch仍待实现，已有根绝不因重试重建。不得开启C11开关。
- `cyf-rb-1123-c13`，API `1e6750d1858a6a920ae8e7791807db6833bfd571`，104.251秒，217项JUnit通过。Agent核实原执行身份；Economy在短事务内登记证据、回放非RESPONSE回执，对内容冲突先提交隔离再返回409，只失效已登记成员的样本。RESPONSE尚待独立落账，不伪造ACK。验证为Controller方法级与真实H2/MyBatis事务，非完整HTTP/MySQL。包SHA256 `2defbdec0a4fab35fc8aae0933259f341ea4db3094495023dd8fcdf96288c3dc`。
- `cyf-rb-1123-c14`，API `1e2424cac4ae2308d97003651fd782040a3d07c2`，指定worker 98.468秒，218项JUnit通过，0失败/错误/跳过。Agent生成不可变字段摘要；Economy以capture+record主键前缀比对一条既存修订，不扫描全库。覆盖请求结果可变化、attempt不能改绑、先到第4版后到第1版归属矛盾仍提交隔离。不代表跨执行去重或真实MySQL锁竞争已通过。包SHA256 `394ab1be3fc36703805a640b5d4e63ef356f01eb6a66c601eb122b44016dc9e0`；未发布。
- `cyf-rb-1123-c15`，API `3b31ed1a8956e04eec9ecd01488338268a79471f`，指定worker 97.432秒，219项JUnit通过，0失败/错误/跳过。§4.2.4：对epoch=0根来源首版RESPONSE从已存PLAN/SOURCE重算响应身份，在同scope用数据库唯一键固定capture/record；别的执行即便同owner/task也不能借用，隔离提交在先，不污染原capture；另一租户独立。MyBatis/H2事务及共享协议夹具验证，未做真实MySQL并发、后继epoch或账本落账。API包SHA256 `60ea03bad9970f01c0b2460e2ec1e71dfbca72ebe5baf3169c2fc5c247082d5a`。
- `cyf-rb-1123-c16`，API `a9621d4b2b20e269f6808c701b494511e52eefa9`，指定worker 110.190秒，220项JUnit通过，0失败/错误/跳过。§4.2.4根来源首版已连接原逐响应账本：鉴权事务结束后独立提交费用，另一短事务写与证据绑定的ACK；同证据保留唯一正在应用的提交身份。H2/MyBatis与Spring代理验证在费用已提交、ACK未写的边界同receipt重投，最终只有一个费用修订；版本竞争返回409且不隔离整项，另一提交可恢复；同版别名回执不再记账。当前正式Runtime实际计费身份未知，保留计量证据但账本PENDING_USAGE、金额null；不代表全部真实费用已核实、后继来源/修订、真实MySQL并发或预算可用。包SHA256 `9702889b41f6a6b81a8ee10db6326f1eed1c8b31efb058862d9123f1fbd496e2`。
- `cyf-rb-1123-c17`，API `a313be90afac0f9e71401779c731e3582e9c87e6`，指定worker 114.186秒，220项JUnit通过，0失败/错误/跳过。根来源后继响应须前版已落账；来源证据可补缺，已有计量事实不允许静默替换。原执行只读records接口分开当前关联证据/账本版本；H2与Spring事务验证来源1→2、账本1→独立修订2→3、原ACK不变、PLAN无账本。当前只发布PLAN及已落账RESPONSE的关联头，其他记录待关联。独立修订为无价夹具，不能证明已补实价后仍保留金额，须在下一批覆盖。 包SHA256 `171ecb5f9d173efdd0f969abf49f2d4287c7dd30abe070435f3e5abf7d9e30d8`。
- `cyf-rb-1123-c18`，API `f5780af05905e6585a27a4834894c96713f8c255`，49.969秒，FAIL。新增按确切已接受版本读取不可变计价快照；原mapper回归按含revision的方法名排除除insertRevision以外的所有操作，误拒新只读SELECT。后续批次改核实际SQL读/写语义，仍禁止改写费用修订；本批未产出可发布包，未验证非零金额回放。
- `cyf-rb-1123-c19`，API `77f5bcce57f24105e4e75385b4d9d73f95441d15`，指定worker 119.824秒，220项JUnit通过，0失败/错误/跳过。原账本提供不可变修订读，补证只按expectedRevision归并已接受的计费身份、分类数量和价快照，不查现价。H2/MyBatis/Spring代理：修订1金额未知→独立实价夹具0.12元→来源补证保留0.12元；重投无重复，同类用量100000与100001矛盾先隔离，原金额及三份修订不变。修复C18失败的SQL保护断言。此为合成金额的真实事务测试，非供应商出账或整事项可报价证明。 包SHA256 `7f6db6d19067b026b940ff0d1364e37135de3cbe5f7cfd0fb064b301e607f349`。
- `cyf-rb-1123-c20`，Runtime `139ba5828e6b4afc63039ecda5100573343367f9`，指定worker 109.106秒，795项：785通过、10跳过、0失败。现有live投递与stopped handover共用逐修订发送和原身份回执核验；每批最多8次外发、HTTP共享3秒预算（不是总磁盘耗时保证）。隔离测试：错误SOURCE回执不确认，重启复用已保存PLAN回执；封闭但计量不完整仍可确认交付，不代表准入报价。 包SHA256 `6ff6efe152f2ef20bf0a3ecc502659a06830be5f0dcf00bf9496fc895091308d`，未安装。
- `cyf-rb-1123-c21`，Runtime `afd6f5957e6c56822c57d1b53d3c733b1a24d7b5`，指定worker 108.162秒，796项：786通过、10跳过、0失败。真实RuntimeV1Client对环回HTTP夹具：从原会话身份携带同一requestId及幂等键投递六类证据，服务端保存RESPONSE后断开连接，读原receipt恢复。不把FINAL回执当作全部修订；删除REQUEST第1版本地回执后只重投该版，未增加服务端逻辑记录。未连接真实Java服务/MySQL，不代表全链或后继epoch通过。 包SHA256 `72d1cdf31e8b029341a3fd977d2c13db1501e0434cf1bc4ea7709b5bffdf9225`，未安装。
- `cyf-rb-1123-c22`，API `71ca02e046c3d68b61910a5b51281dc00381d7bd`，指定worker 112.762秒，221项JUnit通过，0失败/错误/跳过。Agent核实PLAN根、子来源父记录及同源较早epoch；Economy只在依赖已关联后发布SOURCE版本，响应只消费已关联的来源。每次只按本capture的固定键读取直接依赖，不在鉴权事务递归遍历。修正COMPLETE计量的补证比较：缺省零与显式零等价，不能补入非零新类别。单元与H2事务验证缺前驱先收件、复查后关联、非本源前代/自环拒绝、大整数epoch和重复收件幂等；未验自动唤醒、完整闭合图及Runtime实际恢复。 包SHA256 `4cda6bd5d78358dc8acfc18117ac78cf64da86efecfecc9ee7bfa7057d30cc62`。
- `cyf-rb-1123-c23`，API `d7b599b08608c037a871ee6e601cf8b75ade3846`，39.827秒，FAIL：Agent恢复handler使用调度包通配导入，未通过 `validateLayering` G1；不放宽分层规则，改用四个明确的公共契约后另批验证。本批无可发布包。
- `cyf-rb-1123-c24`，API `62b528787d99c9c3a5047a5d65329fbadae095d5`，指定worker 102.138秒，221项JUnit通过，0失败/错误/跳过。Agent在原证据事务内登记按capture主键/原receipt定向的Task唤醒；Economy按tenant/client/主键和receipt取原始身份，待关联来源与独立账本分阶段处理。H2事务夹具实测拒绝异scope、CAS终态不排队、来源收件ACK与关联分开、已提交账本按原receipt恢复；不重发模型。不代表真实调度器宕机、MySQL/Runtime端到端或报价效果已验。永久缺前驱仍按键低频退避，后续以完整图闭合处理终态。 包SHA256 `99182f79eabfe8c0379e94e55b4bf564d606ed829b459de0b5095d7d8a48b89e`。
- `cyf-rb-1123-b12`，API `b89b77f2fd65e138ab3780e1763307f3fa736270`，指定worker 113.748秒，222项JUnit通过，0失败/错误/跳过。已接自有本领注册/修改后的定向调度、按租户/可选client和runtime主键分页补扫。后台只取持久定位并复用原active identity/binding、岗位回退的权威能力读，无需模拟登录或构造候选；文本与在线检索同一内容地址，先补所有关键词再编码。已编码完成标记与向量同文档写。隔离MySQL核对真实分页、精确client/租户和最小列；Java用例验证关键词先于编码、失败不伪成成功及已编码不重调。索引开关默认关闭；尚缺技能用途更新/真实ES与调度重启验收，不证明效果或生产时延。 包SHA256 `e8ec51ac3906885eaa52f10e6da3b660fa442b109d7da02f7a69ce098a6f7ca9`。
- `cyf-rb-1123-b13`，API `f4d806c7cb6df3ef39e01908c5c9793e6449f19f`，47.138秒，FAIL：技能事实读取移除无用Actor参数后，准入处一项内部调用未同步，Java编译失败；保留原认证/授权/实时目录检查，修正调用后独立批次重验，无可发布包。
- `cyf-rb-1123-b14`，API `15158a16d94afac5568c88390bbe9386f4c4e802`，指定worker 119.040秒，226项JUnit通过，0失败/错误/跳过。技能模块公共读取安装/批准产品/当前策略和实时目录，后台仅使用本节点当前注册证明的真实provider，不伪造Actor/任务授权；与在线筛选共用证据键和事实摘要。技能状态事务提交、注册及节点定时补扫通过Task定向唤醒；业务路径不做ES或模型外呼。真实隔离MySQL安装后用途可引用，禁用后用途消失且原执行准入拒绝；模拟节点与编码边界核对跨节点拒绝、旧事实不重放。未在真实ES或实际多节点WebSocket验收，未启用开关。 包SHA256 `c841765fa98d8e911446b0e69702ddb3e8a7dd0300db7e44b6251985e55f73b5`。
- `cyf-rb-1123-c25`，API `ad316d9aac4e7317b88213a3bac41c0279876c65`，指定worker 115.039秒，228项JUnit通过，0失败/错误/跳过。Agent按已关联来源的Responses适配器核对缓存/普通输入互斥、输出含推理、总量守恒，缺测量不补零；冲突走既有隔离，不创建新账本流水。CAPTURE_FINAL冻结来源数，仍允许重绑关闭证据版本。定向测试不是整事项闭合、真实费用或ES效果验收。 包SHA256 `a2a94910d529854a74a325e6ab25243ed8790bba017052f34d576a5f0770119f`。
- `cyf-rb-1123-c26`，API `5190d296379848b6a787a1c8e63f0be7738e021f`，指定worker 116.149秒，229项JUnit通过，0失败/错误/跳过。按§4.2.4区分不可变投递ACK与当前关联修订：PLAN/REQUEST/两类FINAL和SOURCE共用逐receipt有界恢复，Agent验证前驱、来源及引用响应所属epoch，Economy仅按顺序发布head、失效旧样本。隔离H2事务验证PLAN修订2先到时先留证、补1后定向恢复到2、原ACK不变；Agent用例验证撤回已关联响应/改绑响应或跨epoch均冲突。FINAL的关联不证明摘要或全图完整；尚未实现覆盖投影。 包SHA256 `9b42689158028b519fe5cda8a0bb864fafa4ef4e3e856945eb781141a594c1b0`。
- `cyf-rb-1123-c27`，API `bb6c44b8e12a2f1e3e988ef99b37af03932b77ae`，指定worker 118.040秒，230项JUnit通过，0失败/错误/跳过。C27首次将capture完整度计算接入后台：Economy收件/关联/独立账本确认事务唤醒原Task，Agent按capture读取每页64个记录头，流式核对两层关闭摘要/版本/序列/响应引用；Economy只按原scope+inputRevision条件写回。H2校验分页、跨client无读和旧修订不能覆盖；两组共享夹具按仅测试准许的profile实得完整240与不完整部分120；生产未证出口，不能信任自报policy。未实测隔离MySQL并发/真实调度，长执行尚需避免FINAL前逐次扫描及测大样本内存；非整事项READY或报价验收。 包SHA256 `5eaba09f2186668c287eff74d284371a09274a06a0a2727975e87b8f0f57788c`。
- `cyf-rb-1123-c28`，API `c1ab40d985cf2fba1baad65bd9ddc97cce386d0f`，指定worker 43.369秒，FAIL：并发测试选用了要求外部 `ECO_V0_W02_MYSQL_URL` 的夹具，worker提供的是本批自管 mysqld 可执行程序。未连接数据库或验证竞争，不重标通过；C29改由已有自管实例承载Agent/Economy/Task跨模块事务用例。
- `cyf-rb-1123-c29`，API `9ff1f6cfb56aa64047c391bb448db2ca1e8993ce`，指定worker 140.246秒，232项JUnit通过，0失败/错误/跳过。C28优化在C29验证：CAPTURE_FINAL无关联head时只按scope+capture+recordId查存在性并CAS写WAITING，不分页读证据；非阻塞查询不等于已封闭。定向验证实际worker自管MySQL 8.0.21双连接：提交前读者看不到关闭记录，提交后旧版本不能覆盖，新版本可投影；跨client不可读/写。证据事务回滚时真实Task调度记录一同回滚；同capture后续通知合并成一个工作键。未跑完整调度进程、真实网关或负载基准。 包SHA256 `4e2ce956df56a1087dd3b9a64f7618225b65ac0d2f8207bd5581ebe214f737c6`。
- `cyf-rb-1123-b15`，API `669782f13542ae19290570d32cb2adb65e1c8343`，指定worker 134.910秒，232项JUnit通过，0失败/错误/跳过。B15已将真实ES专项编入定向源集，仅显式自管环回端口+随机clusterName可运行；本批没有提供夹具参数，只证明编译、原选择器回归与构建。未把未执行的ES专项算入通过数，召回/中文留出集/P95未验收。 包SHA256 `cea80cb7005c36fd325bc6fb4f45b099c292683fa525968723a8ffb4d6b60f90`。
- `cyf-rb-1123-d01`，API `e16c6277b92bb4121e5101e8cf6073a8bd44d69e`，指定worker 139.202秒，245项JUnit通过，0失败/错误/跳过。D01在Economy按实测操作/费用组成去重，逐响应调用cost选上下文阶梯，工具按实报单位，不再由交付数推算；独立只读目录快照按scope/路线取得当前参考价，保留逐行字段与未舍入CNY。合成分档/工具计量、缺量、重复/冲突组成及跨scope目录验证；未接整事项成员、近邻及新报价HTTP，不代表已经有可报价历史或实付账。 包SHA256 `4e0db831bfb5f38cf93d19af64714dce071de91ec68ed119af90892e999204e5`。
- `cyf-rb-1123-b16`（同D01源码，非发布专项）：真实隔离ES 9.3.0，JUnit `CapabilityIndexElasticsearchTest` 1项、0失败/错误/跳过，1.948秒。测试从空索引验证覆盖不足、仅文本、补向量后混合召回、排除未授权证据与撤权后旧写、代次切换；使用合成向量，不是线上embedding、用户准确率或P95。Gradle及分层成功；**整批 FAIL_PACKAGING**，172.956秒，非可发布制品。专项的两个 `-PownedCapabilityEs…` 属性不在 `package-api-local.py:validate_argv` 的制品证据参数语法内；不放宽白名单，不改旧回执、不重复构建。JUnit/gradle.log/result.json已按远端SHA回取。与C28夹具来源错误分开：C29已对前者纠正并运行真实MySQL；B16不是ES实现故障。
- `cyf-rb-1123-d02`，API `d8c3d5e4812043b13d38418b59bda1021e8920ee`，指定worker 127.566秒，248项JUnit通过，0失败/错误/跳过。正式原生执行在原task-root事务登记成员后才通知调度；验收后重放不新增、禁止新run，私聊不入集；未开计量的正式执行仍登记。服务选择器已验，不代表数据库回滚竞态/终态投影已验。 包SHA256 `c9b180cc54f78a8e1a3f35d1e3f6f114503b4c02575d25bd171b68f65705d0eb`。
- `cyf-rb-1123-d03`，API `850fb2b5b3cc73ce71e7409b51bb9c93f5e40fc7`，指定worker 123.753秒，249项JUnit通过，0失败/错误/跳过。隔离MySQL实测同事务的run与成员一起回滚；未采集成员保留空capture ID，重复登记不可改写。未证明终态汇总与投递。 包SHA256 `3cc10ecdd6370c9a1fea305eb0a18987905e5f377aad5cb293ec038ceb2b6dd3`。
- `cyf-rb-1123-d04`，API `fbbfc3e7125b6ca8b8c444cf6a1c00da51a169f1`，指定worker 175.035秒，252项JUnit通过，0失败/错误/跳过。在原根事务形成整事项成员数、修订、SHA和不可变终态；MySQL检验两成员独立金样摘要、封闭后晚注册回滚、验收/取消竞争只有一个终态且与扣款/释放一致、改稿不生成终态、末次业务写失败回滚终态。PENDING未投递，绝非样本READY或报价。 包SHA256 `1ad49ffc357a9d24e3b41bebbf84301917aca34d35a66410d57c82a78e58b8fc`。

- `cyf-rb-1123-d05`：终态投递和Economy收件初稿已固定，47.416秒，**FAIL**。`validateLayering` G1拒绝两个跨模块Task调度通配导入；没有改白名单，D06仅改用原公共调度API的具体类型后重新验证。D05失败不算作真实接收通过。
- `cyf-rb-1123-d06`，API `7e8b601f4c2e93e90736ab54c46b707ac3964412`，指定worker 159.408秒，253项JUnit通过，0失败/错误/跳过。修正跨模块导入后通过分层；隔离MySQL 65成员按64+1页实调发现与投递handler，首批持久，末页篡改不能验证/不ACK，恢复后ACK丢失重放不增成员，Economy样本仍为0。H2核未计量成员入表、同run不可换capture重复，未连接生产调度循环。 包SHA256 `f7bae4a3cb5d66a07dd339576e709fa8409d5504ea2ff851c2603d596d4571cb`。
- `cyf-rb-1123-d07`，API `bb96e5fc750765ea6a2f44c150c824873de30248`，指定worker 158.219秒，254项JUnit通过，0失败/错误/跳过。Economy在原事项锁内读回赢家或提交整批报价回执，候选排序去重、payer隔离，真实MySQL双线程只固化一次；同key异摘要冲突、UNAVAILABLE原样重放和外层事务回滚通过。未开放HTTP入口或生成实测报价。 包SHA256 `6fb48c721833a4a2df0cdb972e0e59e63ad3f8e72cbb9496d0dc1d37bdadab98`。
- `cyf-rb-1123-d08`，API `c767c2f6545c4aead49740a568f69adcc3fb372c`，指定worker 203.338秒，256项JUnit通过，0失败/错误/跳过。Agent在已授权事项锁内先查重放，已结束事项的同意图与冲突均不重新观察或编码。新意图采用已确认需求及授权输入；同一文件版本双角色的物理内容矛盾拒绝，事务内不编码；与推荐同输入只编码一次。使用合成向量，尚非独立HTTP或真实模型质量验收。 包SHA256 `41333d3e73835085f736a04b74110b961940ff2fcaea6d34317dcbe1757796d8`。
- `cyf-rb-1123-d09`，API `922b6f009758f92c3e5c638ac36591359f685341`，指定worker 173.290秒，257项JUnit通过，0失败/错误/跳过。Economy对每个已选整事项按同一参考价逐操作重算，保存样本修订、价格行、权重分子与公共分母，最终金额直接对精确比值上整。同一样本两个修订不重复计，空集合拒绝；合成样本验证精确1文和仅高出极小量应为2文。此切片不提供样本准入、选邻、校准或HTTP报价。 包SHA256 `872ba448d156f6483255253430807a1ea7c5230b1d76ba91127dded83c1d8192`。
- `cyf-rb-1123-d10`，API `7272fb71ea41f89e14f4d7810f5a8e5940c331eb`，指定worker 196.026秒，258项JUnit通过，0失败/错误/跳过。新增实测报价写入原固定报价表，保留原推荐绑定及逐样本重算快照；只有首次成功预占在同一事务引用该快照创建ACTIVE/WAITING样本。真实隔离MySQL验证25文报价、未确认无样本、外层回滚预占及样本同消失、重复确认只记一笔。尚非实际候选配置生产者或自动报价。 包SHA256 `acbd13e08397c8b6db06167c1469290569149113e81f333d56454eabf48289d0`。
- `cyf-rb-1123-d11`，API `8c6f67726a85a80ac4c8187f78d1004a0c6dc822`，指定worker 204.458秒，260项JUnit通过，0失败/错误/跳过。Economy仅给当前已确认quote绑定的样本追加本页执行成员，与分页游标同事务；末页集合校验成功后才更新事项终态。隔离MySQL走真实指派、验收/取消和既有调度handler：含未计量重试的已验收样本仍WAITING、丢ACK重送不增成员或修订；取消退款后EXCLUDED。未把成员完整当作计量/配置完整。 包SHA256 `089c7a4de5f10cf48bd7eb758752d5bdf7a6fecc41b785b1bdd90b7cb7597ac9`。
- `cyf-rb-1123-d12`，API `345bda6ca24094f840a850315c2267bb42e72603`，指定worker 259.567秒，261项JUnit通过，0失败/错误/跳过。Agent允许PLAN携带可选版本化原生配置承诺，只收三项摘要及版本，拒绝URL等额外字段；整组参与原PLAN不可变绑定。旧PLAN不推断组、未开放READY。 包SHA256 `509dc92581dc6bbd667bb058dc7c8ecd03fa46422fad9386049795a63bbf6b7f`。
- `cyf-rb-1123-d13`，Runtime `baafdf3ebd0022a9880a777cbe729846ec7e8e8e`，指定worker 107.176秒，797项：787通过、10跳过、0失败。原生受控出口在派发前保存本地配置组，原命令布局承诺不变；工具文件按沙箱位置与已验内容摘要计入，不按本次输入/临时路径分组。隔离CLI及环回TLS夹具验证配置承诺与未验证覆盖策略同时存在；未外发真实模型。 包SHA256 `fbb6513ae3fdf73752ad4ef9821d3135acb9e7417697e99cadf4a66b087ad63a`，未安装。
- `cyf-rb-1123-d14`，API `2dcd81bc2017746e38af1e104d56d8732bb2f5db`，指定worker 188.421秒，261项JUnit通过，0失败/错误/跳过。Agent从已关联PLAN提取局部配置承诺；Economy在原投影CAS同一事务固化承诺与PLAN证据摘要，过期修订/其他scope不写。隔离MySQL模拟摘要写失败回滚投影，可继续按原修订重试；即使有组也不能把WAITING升为COMPLETE。尚非样本可用性或报价质量证明。 包SHA256 `5e882abc702cdb92e1494c40e43bc6ac2547bf364f5d9e41deb5c4ef688881df`。
- `cyf-rb-1123-d15`，API `023a3695271eb1d758df15f720a178be542aaeff`，指定worker 178.888秒，262项JUnit通过，0失败/错误/跳过。Economy在后台一致性只读快照中，从已确认quote、已核对终态和成员原集合逐页对照当前scope/run/agent的配置与覆盖。65成员隔离MySQL验证跨页末项换组、旧投影失效、缺测、跨owner不可读；本地route摘要不与参考价版本比较。仅表示计量前置匹配，不写READY、费用或资金。 包SHA256 `a4e4cb06e44b2f6c3fb7a1400fbc591592a5c6952916fcf5b914bff105d9e21f`。
- `cyf-rb-1123-d16`，API `b560f0673c7ecf42e1052bb293d45b73974d4c7a`，指定worker 198.592秒，262项JUnit通过，0失败/错误/跳过。在同一只读快照中，经完整成员匹配后分页读取已关联响应及确切修订，由源适配器取规范化量；无记录、未覆盖的工具策略或任一成员的未知操作使整份结果不可用，不复制正文/账本价格。隔离MySQL跨页65个合成响应、最后一项未知不返回前64项；Agent检查实测数量、响应ID和未知协议拒用。 包SHA256 `2e57f0202051b36e5ef0f20adac82d1a297cf81c22be3ec02831000ff5733926`。
- `cyf-rb-1123-d17`，API `c3b345a26c2836602e1b60fdc1aeabd1a3d327a7`，指定worker 180.636秒，262项JUnit通过，0失败/错误/跳过。整事项投影按证据修订CAS发布、旧修订留存；已关联capture成功发布使样本失效，原生未知工具覆盖仍不准入。真实MySQL验证交叉修订拒写、合成65成员与迟到换路；未接生产调度、非精度验证。 包SHA256 `f10dc868fcafc98a1555486a9e868599a5d50f146e4145a5c75dc7e7cbe09d92`。
- `cyf-rb-1123-d18`，API `c192338845b16321f4a1a376d1b9d4672480faf6`，指定worker 51.654秒，FAIL：新调度消费者的跨模块通配导入触发 G1。根因与D05同类、与C28夹具和B16打包参数不同。Owner定向核对所用的六个类型都属于既有 Task 调度公开契约，只修导入，不新增模块依赖或放宽分层基线；后续新增消费者固定候选前检查通配导入。
- `cyf-rb-1123-d19`，API `4aa35b692450d2a5365374e26506ae8d241bc756`，指定worker 173.026秒，262项JUnit通过，0失败/错误/跳过。原Task调度器按租户/客户端和证据差异索引发现、独立消费，实库验证恢复待办、排除越权、重复执行不增历史、不动资金，原生缺证仍WAIT。G1通过，未发布，非长时间停机/负载/质量实测。 包SHA256 `17ac4193354d47b20584575e23eeac5f282c6bc629982b988e510ca1d56892dd`。
- `cyf-rb-1123-d20`，API `4e54391bb6872dd27f062f40a244522a36809c1e`，指定worker 190.863秒，262项JUnit通过，0失败/错误/跳过。按租户/客户端/Owner、确切配置/特征代次和当前READY修订索引分页取私有初始特征；排除自己、过期和其它分组，选择后可在原事务共享锁复核。真实MySQL验证过滤、向量承诺和迟到失效；未接公开报价。 包SHA256 `5b7d1274b0455b66f1248630333158d79abc7b6c9d58d951366598c9cf6481a0`。
- `cyf-rb-1123-d21`，API `ee9f6db6e5023967746103427e7b0b520dbb99ec`，指定worker 176.916秒，263项JUnit通过，0失败/错误/跳过。修订同时固化逐操作的来源承诺与规范数量；选择后按scope+组+当前revision只读预汇总，不读来源日志或实付账。MySQL 65条数量回读对照；独立验证超过2^53整数、高精度小数、明确零和缺报拒绝；无真实样本。 包SHA256 `4eb3015636cbf0c4a160a9bcd044b5409874d3fdced3413ab7b0ca3e3c3ab705`。
- `cyf-rb-1123-d22`，API `0f8ddad0bb3cd640cca060726352012f312936fc`，指定worker 165.284秒，265项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅中间开发验证（控制机回传空间不足以稳妥保留完整交付包），沿原工具回传XML、日志和构建证明，无正式package或安装；worker JAR SHA `f0dc376fa3328f1cc8f8c2927c66590ce4256b24fcd807a302a184943247c952`。实库合成65响应验证从同组近邻选择到冻结一次参考价和最终整数文。另验同分顺序、未知数量、训练尺度、分布外、小样本、时间/模板族泄漏、弃权覆盖与零分母。不证明真实效果或已激活校准。
- `cyf-rb-1123-d23`，API `5ee7a87c8dbe8c35f485c0b4773fdd3e68da29f4`，指定worker 168.237秒，266项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `0c92c9a9ff8bf5eaee7b40d9a424aa3754b36879bda62c5d18430f664401ba8e`。使用训练段尺度及训练近邻，校准段按预定误差/覆盖/样本量筛选试验，锁定赢家再评一次留出；合成数据验证留出真值变化不换参、留出不达标和无赢家的覆盖分母。没有真实分组获准。
- `cyf-rb-1123-d24`，API `80072486daa6e245313f11268af1f5ba5aefb029`，指定worker 143.916秒，266项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `999a5ec2bf555c445995755c3671ff70fda8e7f96ce6a4bd970afb7b21a6255c`。隔离MySQL按Owner/组读取私有质量凭据，核对字节承诺、参考路由、校准和留出点判据；停用、撤销后恢复相同凭据也不可用旧准备提交。接真实Economy估算及样本/校准锁内复核；65个合成响应报价65文，缺候选配置、无校准分别为不同原因，不改资金。非真实质量授权。
- `cyf-rb-1123-d25`，API `e7f8ee0048b0fc9ff573711af93d532ee68497b2`，指定worker 167.115秒，266项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `db96bc38f2f15f2654963ea43e32d29a30033ca3033ea5dad34f18c2f28c08bf`。取价只查本次选定ID的权威绑定及跨Owner开放修订，不读全候选能力、凭据或心跳；复用候选准入SQL，隔离MySQL验证定向授权和锁定读取。新批次二次复核仅在原批次赢家回调执行。
- `cyf-rb-1123-d26`，API `3e513ae472868ac2e4b0d542b8884400f49a729f`，指定worker 146.230秒，268项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `d7fd580037237b6ea2fbaea286dfce5b6464d3ab92f2367d0db18e5a0bd08e52`。独立取价入口按可信主体及显式候选处理，重放不重新估价；不可估算不写固定报价或触碰资金。尚无生产事前配置提供者与合格样本，不能据此宣称线上可报价。
- `cyf-rb-1123-d27`，API `928643a14beeafbb540448956a40e5b4decc60f2`，指定worker 154.042秒，270项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `68b9faeacaca0e6679145d2b701f8f80d92a02912755ee32cf2d3ce9b8034187`。同一意图精确执行合同共享历史估算，逐人持久化及配置复核；缓存路径与实际编码分别计时，无用户标签。不代表已测P95或线上可报价。
- `cyf-rb-1123-d28-r2`，API `ebf17cb38cdfd0fe22bc0bdcf6ebe7e1709439ed`，指定worker 190.414秒，272项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `2c95f5a6527550a649703f995c77e506434253ba85737e11a4490e8452ec3c25`。已验证D28两接口区分撤权404及存储故障503、后续页撤权不返回部分材料。Worker同期记录SSH预认证连接丢弃（不据此认定来源）；保持主机密钥验证、任务私有连接复用后完成，原失败不改写。
- `cyf-rb-1123-d29`，API `24ee831a037ff8ba7a44cde40107a21ba14c129a`，指定worker 195.919秒，273项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `a3156ba6ec2543294f01d0efa3948595828e7279fcf26e51853da95da0f46753`。工作区按确切关联版本分批投影，不含存储地址。H2真实mapper覆盖205个版本、跨owner、回收态与缺版本，非生产MySQL/P95证明。
- `cyf-rb-1123-d30`，API `ee702b79997b04d6fe534dd66e068b017e875681`，指定worker 137.193秒，274项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `33f6d942c82d8cc9dfb8c701f16349a88e34f9db129572c7a4c89dfaa77f2dd0`。自有非生产MySQL 8.0.21：同一旧版本出现两次，额外加入250个未选历史版本后观察结果不变；两次观察各一次作用域文件头及一次指定版本DAO查询，无存储/写操作；不等于生产P95。
- `cyf-rb-1123-c35`，API `720b2f898df6075e1aa57a316581a92c212cdfd6`，指定worker 158.552秒，275项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `3f583a972cb14456531d03ca0f72eb386cecb7c9ccd65825116aa76b03a78d10`。C34b固定Runtime→环回HTTP→Spring MVC/原生认证及原执行查询→真实MySQL，响应入账后故意断连、同receipt回读及重投，最终7份收件、1条PENDING_USAGE账本修订且金额NULL；改变原授权归属404、撤销安装401。账户目录为夹具，未运行生产全栈或投影调度器。
- `cyf-rb-1123-c36`，API `073590d66a5c3f9f1d79cdf7dd21178c675725a3`，指定worker 257.132秒，276项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `6838891f2f8ee2fc5d54a50bba25e9c070f07c2effb6400913a547a2496e5cc6`。C34b Runtime 丢回执场景实发，按真实入库的恢复和覆盖作业键先运行投影得到 WAITING，再恢复请求关联并重投影得 INCOMPLETE，未新增账本修订。独立真实 MySQL 事项测试：当前不完整成员投影排除，版本过期重新等待；历史排除修订和资金笔数不变。
- `cyf-rb-1123-c37b`，Runtime `468f301f6ded3b313c50b7623584edfa3bf3b8ba`，指定worker 105.203秒，801项：791通过、10跳过、0失败。JSON/SSE 按对象作用域及解码字段名识别歧义计量，逐字节分块、转义同名及不同对象同名对照通过。c37首次控制器误用系统Python3.6在源码准备前失败，未启动worker；原失败回执保留，c37b用Python3.11对同一候选重试。 包SHA256 `dc33bca72adc183ee4e582bfca1b4c719ec3af81d4d7ca3b0b17694e26ce0c05`，未安装。
- `cyf-rb-1123-c38`，Runtime `12da65da1577c515f1c65d3bed901aa233bc54c5`，指定worker 103.159秒，802项：792通过、10跳过、0失败。§4.2.4：JSON/SSE 按块校验并投影 id/status/usage，跳过正文值；保留同对象重复键检测、整数原字面量、未知计费字段降级。有界键/层级/标量预算耗尽只影响观察，不扩大业务响应上限。单测以512观察窗口接收约1.5MiB UTF-8正文、997字节跨块，合法响应仍可读token，正文末端非法转义不能归一化；另有1204例小型语法差分自检。大响应专项是观察器级验证，不是生产端到端负载或真实计费资格。 包SHA256 `1c12e50655005acc9428ab115206d0ba376be2d7a8bfd6d041caf869989f8d8d`，未安装。
- `cyf-rb-1123-c39r2`，Runtime `8dea4a3a247be5a359359a752e7519c226179652`，指定worker 119.434秒，802项：792通过、10跳过、0失败。Runtime PLAN 引用原执行 command.snapshotDigest，写 PLAN 之前验证摘要格式，真实入口另比较原 manifestDigest。c39r 在 SSH 密钥交换被断开未启动构建；新批 c39r2 控制端等待进程收到 SIGTERM，查实原 worker unit 在跑，仅接续同次制品回传/摘要核验，没有重启或重置600秒。 包SHA256 `f38e85d7a2afc340d65e268c66c588cb4b67e284ccc97c17122c683da8fc1875`，未安装。
- `cyf-rb-1123-c39`，API `6187ea6090371aee14d096b6adc1d96fa9af05e1`，指定worker 161.969秒，276项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `296d0c7262d86990541b57cf7be9150a26e53bbbc966bc8617fc1a93990befca`。授权fence内仅在新PLAN按原owner读冻结快照摘要，缺失/不匹配409且不收件；身份不可见仍404。固定 C39r2 Node→真实MySQL读取原skill快照，保留先前丢回执恢复、拒绝撤权等断言。可信覆盖策略新增原渠道namespace比对：同引擎/配置但渠道不同排除且不计入其已观察量。正式渠道策略仍未配置，不靠匹配快照单独开放。
- `cyf-rb-1123-c40c`，Runtime `8e3386138f561b846b80d004d87c0bb51a6a0d35`，指定worker 104.038秒，803项：793通过、10跳过、0失败。实际上传流逐块识别 input/tools/namespace，非文本、托管或未知工具、不支持的内容保持原业务字节/HTTP状态和白名单 reportedUsage，但不出纯文本归一化计量。真实环回 TLS 成功的三个请求分别验证文本、工具、图片及持久来源无正文；固定原生 CLI 的隔离测试显示首次文本请求同时声明 function 与 namespace。c40 原先未识别 namespace，c40d 仅定向输出自有夹具结构归因，二者未通过且均有原始回执；c40b 修正后 CLI 通过，但 TLS 夹具误将响应身份占位目录当文件读取；c40c 显式等在途收敛并检查空目录、文件名与内容，不跳过断言。此证据不证明整事项工具费用或生产 COMPLETE。 包SHA256 `6d8d537dd11a8de6243af52489647c199f9e925dc7756d2f3e2e35c18e02d19d`，未安装。
- `cyf-rb-1123-c41v`，Runtime `659bc11b838321511777858cf052595d2730e0e0`，指定worker 106.842秒，805项：795通过、10跳过、0失败。§4.2.3/4.2.4：在本次 NativeArtifactSession 的原执行/turn 核对及本地持久成功之后，保留最多256个 callId→本地工具名供该执行的上传观察器查验；失败、私密工具、被淘汰/重启丢失的身份不补造，不能凭名字或声明认定免费。未保存参数/结果正文、无额外 fsync。真实固定CLI/原生运行入口对隔离 TLS 上游完成两次请求、中间真实 result_propose、原结果持久化；第二次历史含同 call_id 的调用及输出，两次均先有PENDING，来源关闭计数2。生产未核渠道策略仍不生成测量总量；这不是API正覆盖或生产事项验收。单测未知/跨执行id、错工具名、多模态输出不被当成纯文本。c41/c41r准备时SSH握手断开，c41m认证预检未通过，均无worker构建；c41v复用已核实的固定主机已认证连接执行。 包SHA256 `2c77bc2bd2cc156ca8ebd86130b9ac3052adaa725153b418dc63ba750cd5969d`，未安装。
- `cyf-rb-1123-c42`，API `fe7c892f7754e02efc5ea1151b3fa972d3774342`，指定worker 181.026秒，277项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `d2ea7c498d08011d1f09a0ea01453220aecdee9b1cc52f2feda8797d2b7d6014`。冻结 TASK 准入摘要、轮换不追改旧执行；已关联双请求夹具核对正例和配置/工具/渠道漂移。真实 Node→API/MySQL 的缺失用量恢复仍为负例，不能证明正常事项已经可报价。
- `cyf-rb-1123-c43`，Runtime `2f00a11a6e473fa0aca9551faeb143f757a43148`，指定worker 107.639秒，805项：795通过、10跳过、0失败。实际隔离 CLI 与测试 TLS 的两请求经本机 result_propose 调用关联；两次分别归一化 7 个非缓存输入、3 个缓存输入、2 个输出，未知实际付费身份保持 null，停机恢复清单 DRAINED。该正例还未实联 API 样本或生产价格。 包SHA256 `6dabe13b1266ac2eeb64372cd4d8e6f9dca68d24a12347712104a6e01205a86e`，未安装。
- `cyf-rb-1123-c44`，API `f9861e815190228a71a684116553ad5de0bd30cc`，指定worker 172.093秒，277项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `4ad1981cbf367b024cbbb28213a433cef2c58debe2580d3e373aed1f0e945a48`。受限双响应夹具核验请求/响应原因、缓存、推理及总数冲突，清单闭合亦不纳入完整样本；与未知付费身份区分。
- `cyf-rb-1123-c45`，Runtime `85b2527665c68a05aba97584d5a0c4b4c933f4f9`，指定worker 108.293秒，805项：795通过、10跳过、0失败。在 PLAN 生成前完成隔离/TLS/工具就绪测量，冻结事前组及独立渠道摘要；真实两请求的实际组一致。十条白名单测试记录 SHA 18896a27bafda1f006fc6ea067eb9a46307bf98f40f14f541ca70e3ea72459f3，不包含凭据、对话正文、工具实参或实际账单。 包SHA256 `f37a37fafcf516802d44d8563b75e7cd3be1ad1a8c0e482e36bf2d2c67f0f914`，未安装。
- `cyf-rb-1123-c46`，API `9ebb60d6c2d22bca33512a5486af27d207b95ff6`，指定worker 223.185秒，278项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `55b520ea010a3fd99748d78e7fb885c61e8373039fd2fa677b340ae02034dc21`。C45 原样十条计量记录通过真实身份栅栏、MockMvc、MySQL 与恢复/投影作业，两次响应各自登记一次；执行覆盖 COMPLETE，两行 cost_yuan 仍为 NULL。不是整事项样本或真实账单。
- `cyf-rb-1123-c47`，API `88f4af4c333f3795c66301b3682ad3fe8e46c959`，指定worker 165.748秒，279项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `4ff5ba4dfbe37432676b1dad81869ca7dbfbe3f4139aaf7905ffb56e4586dfc7`。两请求事务场景从冻结配置、票据、成员核验贯穿整事项样本发布。完整事项生成 READY：2 项按测试参考价精确重算 0.00000250 元；实际账单仍 NULL。另含未计量返工的事项为 WAITING_EVIDENCE、无部分金额。两个场景均仅按初始夹具报价收 10 文、2 笔资金流水，不因参考价重算补扣。上游估算与验收决定由测试给定。
- `cyf-rb-1123-b51`，API `5565215a6d8710d441a4895acf66401c4ffb0524`，指定worker 142.194秒，282项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c2c2a2b64911223e53fd96174c4ee1b22d6ee0025de01496df79b847492d44a0`。实测候选跨内外部分组、索引/编码/分区漂移弃权、词法模式可判 MEDIUM 但仍返回降级，以及拒绝未知/重复/尾随 JSON。未使用生产阈值或真实运营标签。
- `cyf-rb-1123-b52`，API `8ce16f5af995a7f0b4084257e26b007c9e8dbc41`，指定worker 246.427秒，283项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `3d7b900522b7e3ef4a515579f48bbb519ca913bba486bda80e4f3f23eba58115`。最后一次授权事实复核保留在原事项锁内；返回该快照后才做引用格式化、评级、排序，不从旧检索事实补当前展示数据。锁内外顺序及变更冲突已覆盖；未将此结果视为锁等待或端到端 P95 实测。
- `cyf-rb-1123-b53`，API `373d1f8eb7b30e2158baf2808f13310dee8b9138`，指定worker 198.888秒，284项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `fee1b31c227e69c90faca51dab41e3627706201f9c44a8e42108154adb455cf1`。隔离真实 ES 9.3.0/384MiB 堆；固定合成1024维向量，每组30次真实检索（含开关 PIT/覆盖检查/词法/向量/RRF），六组共180次，无降级或错误。1候选在并发1/5/10的 P95 为27.568/43.115/95.810ms，108候选为26.777/66.189/68.073ms。仅为检索分段，没有认证、数据库、HTTP、真实编码耗时或用户质量；不是端到端或256MiB容量验收。
- `cyf-rb-1123-b54`，API `782cfa82a88c20de7baecfb63b37f0a95fcf8dcd`，指定worker 190.640秒，287项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `52041b897c5aa694ba6510c902ca6e61dc8a82b5b66d345a319474c7df794416`。推荐仅编码同版本权威需求，锁内外版本冲突及未确认需求不借旧摘要补齐，验证HTTP错误和Owner权限。256MiB ES堆，六组180次全部 HYBRID，错误0。单候选并发1/5/10的检索 P95 分别71.416/106.470/60.409ms；108候选分别27.694/47.415/49.708ms。整个隔离ES JVM每约3秒采样，52次（约155秒，含空闲/写入），最多113条文档；观测RSS最高595.25MiB、堆使用最高183.47MiB，young GC累计增加5次/533ms，old GC未增加。采样不是绝对峰值、GC不是逐请求暂停；不能外推1万条、真实Embedding、锁等待或整机容量。
- `cyf-rb-1123-d55`，API `1e2bff0c5e4e1e2320ce050b4da2ba77277030d9`，指定worker 164.049秒，303项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `71cc2be41cd07953ff77f865d1894f0331dacc45574263d9a44fad2e23f8abb7`。报价首读与持久化复核各沿调用方已经授权且持锁的task root读取同一需求；不再各重查一次根锁。锁外入口仍自行加锁。逐条验证事务/作用域、缺失/冲突/存储错误及重放。未测试生产锁等待。
- `cyf-rb-1123-d56`，API `73415f7b8fa984b6fd18616a6c6b964bf56c6c8a`，指定worker 147.728秒，303项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `5fb6e3f48baef6d62b0fa978ef8402edc30ce2f4fd44c2d5f64a49295a3d4f15`。隔离 MySQL + 签名 HTTP：1 个候选，32 次串行请求，首笔 358.267ms（含连接/首次路径，合成编码），30 个热缓存新意图 P50 22.229ms、P95 38.767ms、最大 40.269ms，最后同 key 重放 7.768ms。编码仅 1 次；新增 31 个不可变批次及报价，均为测试价 65 文，资金流水未增加。固定执行配置、单个 READY 样本和单并发，不是开放事项报价覆盖、真实网关延迟或估价误差。
- `cyf-rb-1123-b57`，API `713a8fe649da4555f3aaaf02c19bc931fc0beea6`，指定worker 263.891秒，303项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `12484d62b67c5e5e558378e2732bf27f04f4179c41355cfddffc7b88ffb3829b`。推荐最终复核复用同一所有者根锁回调中的实体；当前认证作用域仍交由需求服务严格核对。消除复核需求路径的一次根普通查询与一次重复取锁；初读、再次读取候选权限与资料、锁外编码/检索及投影不变。选择器覆盖作用域错误和归属校验；未将语句减少换算成接口延迟。
- `cyf-rb-1123-b58`，API `79ccd742bd7d74f1e1c80e969f747856429db59f`，指定worker 176.210秒，304项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `a2dd96b71829a6fa50b428aec8998502e928ba29b747650d761faad26d5c9f94`。签名 HTTP、真实 MySQL 所有者/候选分页/绑定/能力及最终根事务、独立 ES 全链。候选 1/108 各一次合成冷编码分别 549.120/143.515ms；非冷 P95（每组30个，按并发1/5/10）分别 59.819/105.193/149.231ms 和 96.593/214.091/400.241ms。180个热请求均返回所有预期候选及真实检索引用，零重复/降级。受控单事项争用、无资料/安装技能、模拟向量、未校准故均 UNKNOWN，MySQL 非池化；单次冷样本不是冷P95，未测生产。
- `cyf-rb-1123-b59`，API `d64307fb0faf0b0edaebcb9338f3346eebf0ce6f`，指定worker 201.396秒，305项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `48b540c6fa98a16f64282f26e08bb513def50575671263bb2141e4848625df93`。真实签名HTTP：删除夹具中仍获授权的自有候选的运行记录→503；非本人事项→404，均无候选结果、不再次编码。策略层复核不可见→404另经控制器测试。30次热请求/组，1人并发1/5/10 P95=160.421/214.688/1140.524ms（10并发未达500ms）；108人=103.963/218.082/395.022ms，180个请求零降级/错项。单候选/108候选每组分别720/810次SELECT、检查900/804090行，每组60次事项根锁查询。独占MySQL实例行锁等待总ms（非单请求锁P95）：单人0/216/481，108人0/1296/2794。需分查询定位扫描放大，同时不能将1人高尾延迟简单归因锁或ES。
- `cyf-rb-1123-b60`，API `e54adb2f0e910db17120c014485f91997f954aa1`，指定worker 153.198秒，FAIL。测试诊断把带占位符的未绑定SQL交给MySQL 8.0.21 STATEMENT_DIGEST，返回3676，未完成108人计划采样。不把这一批作为性能或发布通过证据。下一批改为直接观测隔离mapper调用的真实摘要并对同一绑定参数做EXPLAIN，不替换业务查询。
- `cyf-rb-1123-b61`，API `600f7e925824918374d04083c8b6bdc57a61883a`，指定worker 246.483秒，305项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `062ec9998fbccfe4d1c39f0f616014627d14150c71a82fe5c50abc0c32e4047e`。隔离mapper实际单次执行的摘要与绑定参数EXPLAIN对应。108人、并发1的30次HTTP中，名册页查询120次，检查784140行/返回6540行，占804090次行检查的97.52%；首/续页均为b全扫、i按绑定唯一键eq_ref、r全扫。它定位高扫描，不等于已证明接口尾延迟全部来自该查询。未更改产品SQL、数据库或向量索引。
- `cyf-rb-1123-d62`，API `cbb0e56c5aadca8d217b1ea89590373e6e3807d9`，指定worker 218.452秒，304项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `2060d98a62ab80360f1623610dcae78d17628cc00b8c592c596bd659e5177b7c`。隔离签名HTTP及MySQL，108候选混合批次：107个候选按同一可信测试执行组、65文参考价分别固化，1个缺配置为BILLING_ROUTE_MISSING、无金额；30次热新意图、3210个互异报价、无资金流水，重放原整批不重估、不重新编码/写入。接口P50=315.263ms、P95=1769.763ms、最大2962.811ms，重放10.699ms。批量目标与单选500ms目标分开；实价、正式事前配置和生产覆盖率未验证。
- `cyf-rb-1123-b63`，API `0446925bef68dc575bdaa713d36f491e21f2a3c8`，指定worker 189.087秒，305项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `06e0f1581ad41839e729fea26ccb8300c05c9649b91281dc7fbc11d2dabd6cd0`。隔离MySQL在相同数据/授权/分页参数下每种读5次，每次全行与顺序和原mapper相同。原始、取值侧BINARY、取值侧utf8mb4字符转换三种方案首批检查59905/59905/2125行，续批5440/5440/1160行。仅为默认运行表排序规则下的对照，不能据此宣称其他排序规则或产品接口P95通过。
- `cyf-rb-1123-b64`，API `4922711b5380f35b76b30be31c944693edf80f62`，指定 worker 79.930 秒，FAIL。授权名册的四排序规则测试在 `general_ci` 报 MySQL 隐式排序规则冲突；单在默认库上验证的 CAST 不可推广。保留该失败及大小写负例；只修 mapper 粗筛，逐字节身份/授权条件不变，不改库或索引。
- `cyf-rb-1123-b65`，API `e89518967c86a03b02475ef88e0d0c8b4b1fb85b`，指定worker 269.314秒，306项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `0c1d85450064c87b3175747ecce8941da60da6460d3c8e518ac265b8611dbf2f`。四种排序规则逐字节授权负例通过。108人/30个串行请求中名册页扫描784140→39420行，总检查804090→59370行；两页Runtime从ALL改走现有唯一键eq_ref，未动索引。1/108人、并发1/5/10合成热P95分别64.628/99.222/150.844和83.614/191.041/347.380ms。本组无效/降级0；并发10仍有52次累计2473ms行锁等待，不代表真实网关、资料量或推荐准确性达标。
- `cyf-rb-1123-d66`，API `b10010544c3944777286b7bfe55ccc149746ecd4`。原控制端会话退出143；未重启或重算，沿同一限时 worker 取回原 BUILT 回执、XML、分层及 fresh JAR 摘要 `df81109d946c514a5262898b4cb3f5c94b60e7337a007efecd3251eef11be3b6`，从 plan 完成到恢复回传约155.54秒。304项通过、无失败/跳过/错误。测试专用探针，30批×108人：60次准备共189.950ms、30次锁内选样复核24.867ms、3210次存报价共8161.464ms，其中3210次单行INSERT的服务端累计3872.295ms，3210份快照共143836890字节。单选热P95 40.226ms，批量380.257ms，重放9.698ms；和D62的1769.763ms波动大，不能把本轮探针说成加速。下一步优先由Economy在同一事务对已准备的同组快照复用编码、按字节和行数有界批写；保持JSON形状、逐候选绑定和整批原子性，原始证据不外移。独立验证中途失败零部分写入、多个不同配置不串价及幂等重放。
- `cyf-rb-1123-d67`，API `1edf7bcd9b819053e46b45f02bb137021008f53a`，指定worker 178.803秒，305项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `5fbe6a80c4be5e72b84409c8b1635ff53918f7e3e4074d75d775fc715d004567`。落实D66归因：Agent只传已复核的可用项，Economy同一意图内按准备对象复用不可变JSON，最多32行/约1MiB快照分段写入，同一事务、每人独立binding/quoteId、无资金动作。隔离MySQL跨块末尾重复binding使先前成功INSERT整批回滚；两种不同配置和价格交错写入，逐条读回完整preparation和binding与输入一致。签名HTTP 30批×108人，107可报价、1不可报价，3210行/143836890快照字节与D66相同；物理INSERT从3210降至150，存报价累计8161.464→6609.746ms（其中DB 3872.295→3588.208ms），单选热P95 39.116ms、批量P50 243.023ms/P95 365.645ms、重放11.167ms。没有把少语句等同于少磁盘写入、没有验证生产准确性或承诺尾延迟。
- `cyf-rb-1123-c68`，Runtime `e06bcbb4a1d2075624b695ec32e0c9c00e7f7427`，指定worker 108.013秒，806项：796通过、10跳过、0失败，包SHA `286f79f8f06be0b91cb3e37121611c2295347ed77d84f561816a902d0f7a356b`，未安装。§4.2.4 停止后读取和投递：保留epoch 0原目录，后继按连续十进制epoch读取私有目录，校验前代SOURCE，逐段确认水位/请求/响应及SOURCE_FINAL，CAPTURE_FINAL绑定所有修订；回执按epoch隔离。两epoch磁盘夹具实测：错误前代不能关闭全局，修正后首段未决不被空后继冲销，7份独立回执按每轮2次发送，重读零新投递。NATIVE_LOCAL_ARTIFACT_TEXT_V1准入仍限单epoch；本切片不生成实际后继，不允许凭旧PLAN重跑模型。下一步：新写入仅在原业务执行仍获授权、保存的线程及派发配置相同、前代生产者及出口已停止且无全局关闭时创建；既有启动尝试只做turn对账，不能再start。需验证跨epoch重复providerResponseId、丢ACK和真实API账本。
- `cyf-rb-1123-c69`，Runtime `ce7f20ff8669ccac82504d82fb2a4659c83ade68`，指定worker 103.127秒，FAIL：807项，796通过、1失败、10跳过。实际CLI测试的命令夹具缺messageId，保存原启动检查点时被规范JSON拒绝，未验证重启成功；保留原失败。未启动turn时的后继预写、配置变更/前代未停/已有请求/已关闭时拒绝的来源测试通过。不放松持久化或正式准入条件。
- `cyf-rb-1123-c70`，Runtime `ef764d5899243fc9f52515e45c53092d4a860ef1`，指定worker 104.608秒，807项：797通过、10跳过、0失败，包SHA `27f8300c8bbe7893fd078026524b0a5dce935841b7090f439f6c4f6ad118b066`，未安装。实际隔离CLI+环回TLS走一笔请求，原子进程及出口关闭后恢复同一线程的已完成turn，核对turn ID与完成状态，第二epoch禁止模型请求，整个测试上游仍仅一笔。原计划/执行/模型渠道或配置不符、前代无停止证明、全局已封闭均不创建新epoch；无启动尝试的路径只在所有前代零请求时允许首次执行，来源层验证先持久化新epoch再发。强杀缺水位、首次业务turn之前真实引擎能否找回空线程，以及跨epoch真实API入账尚不能从这些测试推定。
- `cyf-rb-1123-c71`，API `4e9d248c55b02d2ba10010a6ac3ef6550f7e561a`，指定worker 155.530秒，306项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c5d0c234c2cf8f0b22c86661f4bfcc1e6b3fab95f6ecd116e0e5d332317d4a81`。配套固定Runtime 999dfc91b6ca224456f575e4c630482ae277a932（相对C70仅测试peer变更）。通过实际Runtime client与隔离Java/MySQL：epoch 0已停且无请求，epoch 1发生一次响应。API在写入后断开，Runtime按同一receipt查询并恢复；再删除本地响应ACK重投，仅返回原revision。九个capture回执、一个usage attempt、一个ledger revision；缺用量/实价仍PENDING_USAGE、costYuan为空，整个capture INCOMPLETE。含原授权/安装撤销负例；不是两个epoch都有账单、不是已对账实价或生产恢复验收。
- `cyf-rb-1123-c72`，Runtime `984585ee7bab7d16f71ead96a7f7587751c4acb0`，指定worker 107.492秒，FAIL。真实固定CLI在首次持久化threadId后、开始turn前停止，再读原空线程，thread/resume报RPC -32600/no rollout found；不可宣称可以继续原线程，不允许替换线程发起新执行。此外核实正式ResumeReceipt可能只允许RECOVER_LOCAL_RESULT而无EXECUTE；有效租约本身不能准许首次模型turn。
- `cyf-rb-1123-c73` / `cyf-rb-1123-c73v`，Runtime `5f2037754452b1547a2a0d9b18bf7e0f73d0a323`，未安装。首批107.587秒、799通过/10跳过；核对TAP发现并未包含两个授权相关文件，按同一源码显式扩选后 110.605秒、896项：886通过/10跳过/0失败，包SHA `0d8facc1f6606e74f9b4120a08f85086a573cf9fd68c0879b63783953ec6d402`。真实CLI无原空线程时连续两次返回SKILL_RESULT_UNKNOWN，原threadId保留、无turn/启动尝试、模型请求为0；仅在恢复得到相同threadId后才登记下一epoch，启动探测期间不得发请求，失败不制造空来源。原租约可只允许恢复本地结果，实测重建lane传递mayStartTurn=false；有已知turn时错误终态ID不可写入用量。固定引擎此窗口不可自动继续，不能将不确定归零或另起新线程。下一B切片针对材料读取：当前每个不同文件重复查文件头/选定版本，提交前还会复核；由工作区层按确切文件-版本对有界批读，校验外部他主、大小写、缺失版本、状态变更与查询数，不加载正文、存储位置或未选历史。
- `cyf-rb-1123-b74`，API `ee7656ecd2500e6d0ba6324effa3ae234975016b`，指定worker 217.406秒，307项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `dab8f7074be06359ff7f045d35aa5967f5f4daa4f403f3d67f49159bccb630de`。隔离MySQL拦截StatementHandler.prepare：空选择0条；101文件每个2个版本、仅选一个且输入重复，一次观察2条文件头+2条选版SQL；更改一个文件修订后重新观察再执行4条且读到新修订；版本投影不含storage_uri。大小写异名与其他owner不返回文件，缺确切版本报冲突。没有据此推导接口P95或报价授权锁的改善。
- `cyf-rb-1123-d75`，API `515971d3595fa1516e7caa0c396d1b9d86de9524`，指定worker 168.044秒，308项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `5c5a503e048dd8afc32950cf815f05131566763c661f4e326577480669cef091`。实库、同一任务根事务、合成挂载材料：1/32份，各30次热观察，事务P95 6.759/73.264ms；32份时目录/文件锁/关系锁/逐版本读取分别累计42.184/439.569/572.848/717.994ms。第33个版本拒绝；独立连接更新文件状态时，performance_schema 观察到该文件表上真实行锁等待，提交撤销后事务未返回旧授权。测试未调用模型、未生成真实价格；该分段不是报价接口P95。
- `cyf-rb-1123-d76`，API `9b28dbceb8135e12b563187da9d1a09414e901b3`，指定worker 186.528秒，364项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `11aba7e44dc851fa1f9ead90ef92d8a09f527ccdaf71446fdf90dfd88d43cc8b`。同D75夹具/30次热轮。授权文件及关系仍按原顺序逐项加锁；只合并不可变版本元数据，按文件+版本回填原顺序，不取storage_uri。32份每次版本DAO读32→1；30轮版本读取累计717.994→123.684ms、目录所在事务P95 73.264→46.772ms；1份6.759→6.571ms。锁等待期间并发撤销后NOT_FOUND；缺一个版本整组失败，修复后摘要一致；独立56项授权套件含报价/点将共用摘要及重放，不替代完整HTTP时延/真实范围校准。
- `cyf-rb-1123-d77`，API `e60d02c6c5e9671fc605370a2b3399966f1977e2`，指定worker 170.835秒，365项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `160bf588359bffefc4efb81fea793cef67ee4ce929d77edfd06a7a94596f5190`。签名HTTP、真实候选与32份工作区材料、需求修订、原任务锁和隔离MySQL；不设事前配置提供者。未授权候选404且未编码；同key先遇夹具编码故障503无批次，再在编码期间改名409无批次，第三次200只固化缺路由不可估；文件入回收站后原key仍重放同一完整批次、新key 404。总编码3次，无新增固定价、交易或钱包变动，不读取文件内容。非真实网关或可报价样本。
- `cyf-rb-1123-b78`，API `c42ce3e1da01bfd4e4ed23720bcdf511e4f619ed`，指定worker 192.851秒，368项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `4cf43aefa10b6989f2a071180fd9a3d0b1b15ff1e055bae521e813bfca88022b`。推荐/索引的安装用途读取按确切已引用版本分组，仅联查 APPROVED 版本与 PUBLISHED 商品的6列公开投影；不扫全目录或逐版本读价目/权限。129个不同版本的服务夹具命中128+1两批，无全目录/逐版本旧调用；H2真SQL验证旧安装与新版标签、未批准/撤回/异scope；隔离MySQL真实安装再撤回：不再推荐而管理端仍可卸载。未据此声称HTTP P95、准确率或全部授权SQL已达标。
- `cyf-rb-1123-b79`，API `dcdeb6a6b58af209abe652a809d5401f370a684a`，指定worker 187.964秒，369项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `d85f4b7dc8ff4808e95524bf80c3badb1f0da1447a8c00bb80910e4f46b6c565`。同一签名推荐链已有真实材料读取与当前声明撤回后的旧ES证据排除；1/108人、2/216文档的实测见B79表。未接入已安装技能或外网编码，未测预算误差。
- `cyf-rb-1123-b80`，API `45102f0c9c7b804267ad239391e21e651c42299f`，指定worker 205.514秒，369项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `9038c8d44c6bcfa987ad8ebf48bde2a9402cd803f4085c177f5913dd06949ce6`。108人 / 14人各一安装 / 228份能力文档 / 1份材料（关联v1，最新v2）。真实受管状态/授权与发布表、租用关系SQL；隔离安装终态数据，不是购买/结算；注册证明和Runtime目录为替身。P95（1/5/10并发）146.668/328.372/731.504ms，最后一档超500ms目标；3组各30次，0错误/降级，均840次租用关系SELECT（28/请求）；10并发累计54次行等锁5840ms。只有技能的候选撤回前确有INSTALLED_SKILL，商品退市后仍返回候选但无证据、UNKNOWN，ES原228文档未删；编码见v1原名，不见v2名。下批在关系归属层合批，仍按每次观察单独复核，保持相同14人负载。
- `cyf-rb-1123-b81`，API `54d98dd92e1cd1900bcdbf2c8f2efe9fec6f2057`，指定worker 220.761秒，370项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `229f13a1296d093f1f1da510021219913b244bd48de3927b0a3fe898d29e2dff`。与B80同负载：按本次已授权且有安装的 agent/provider 精确配对，每128对读一次，保留有效绑定、INITIAL 已扣款及当前租约条件。每个30请求窗口租用关系查询840→60（28→2/请求），总SELECT 2190→1410；108人热P95（1/5/10并发）137.132/283.088/658.707ms，10并发累计43次行锁等待4177ms，0错误与降级，仍超过500ms目标。129对/异归属/重复关系拒绝已测，不声称有租约的正向SQL路径或真实注册会话耗时已测。
- `cyf-rb-1123-b82`，API `eaee242415faa7aa5d5f0798806d99d90bc84077`，指定worker 197.415秒，370项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `e6e95b3e9c6ea0ddb21b04ff13b784e693b5a2380ba9694cb342e3d3557560d2`。已支付保留安装：实际MySQL读不到capture时无关系，补入隔离终态投影后仅正确候选/提供者键可见；上一任安装host不符时，只有该关系的当前fence可使其成为正据。实Agent注册证明在持久会话代次变更后失效；按新代次注册后恢复，再退市不再引用，ES仍有228文档。未操作资金或测真实购买。热端到端结果及替身边界见B80–82复核，冷编码器非外网。
- `cyf-rb-1123-b83r`，API `fed4ac5de1676f404776f5d119d0601a63d5a081`，指定worker 205.786秒，399项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `3a1df10e3182f650f68b0f533c8c9759481def1c9c56267e3ece462a3957a628`。认证一次观察只校验所捕获的同一通道及持久事实一次，无跨观察缓存。完整认证套件首次B83（730166ca，164.231秒）FAIL：旧用例仍期望按task寻址的退役证据路径成功。修正到当前execution/run用量、命令、租约和结果路径，并确认旧地址403，未放宽原过滤器。108人签名热请求每30次观察安装表840次、runtime/identity/binding单表各900次（含发现读取）；P95 208.562/451.962/841.151ms，10并发仍超标。
- `cyf-rb-1123-b84`，API `31f1fb32d50435aec230f83c3a5de5017cd804ea`，指定worker 248.410秒，399项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `f3d1063550f4bf838eb20e6e4150d885df86b6b4e7c961a743d5fdfde5e94a23`。同B83r，30请求的安装表查询840→60，身份/绑定/runtime三类单表各900→120；候选中的一人绑定转SUSPENDED后批观察仍只保留另一个有效注册者。热P95（1/5/10）146.544/465.411/559.448ms；最高档仍未达500ms。真实Chat目录尚未接入本批。
- `cyf-rb-1123-b85`，API `7cbfd5641545ee62f1559820cf5e845e8d1e3049`，指定worker 206.432秒，428项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `1ac674f61c6055fb46a5cda980d78345d482707bef3bb266cb3e7f40642b6133`。同负载换成真实Chat目录及native认证回调；108人各热窗口30次中，安装表60批查+840单查，SELECT共5010次。并发10行等锁53次累计8436ms，未归因为单条请求。P95与边界见B85复核。managedHostingRegression另一消费者实际编译并运行认证套件（与报价回归套件重复执行部分不算新增业务场景）。
- `cyf-rb-1123-b86`，API `b33a65248d5f298ba0dadc4ffe6cafbbe1ded387`，指定worker 216.758秒，439项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `bace09010525c3fd31df2faf38e15c9206c571406f20ee92a30613d5c6674d68`。Chat目录按主体发布不可变快照，不在全局注册锁内读库；新竞争用例覆盖不同主体注册/读取、同主体增加连接时拒绝旧依据、歧义及断开恢复。相同108人夹具，并发1/5/10的30请求热P95为212.916/490.240/904.173ms，0无效/降级。10并发仍未达500ms；每窗5010次SELECT，安装表60批读+840单查；10并发累计54次行锁等待8057ms，非单请求耗时。未测真实网关冷请求或人工标注精度。
- `cyf-rb-1123-b87`，API `4aaf31f29c6c42741437887c221cfac7fcbeb694`，指定worker 280.938秒，439项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `48530e9e14b065e5d2b2016c12222606e05c80e9a76cad43fe1ee203aa628312`。认证层同步提供对确切已验证绑定的只读观察；隔离MySQL内验证外带观察失效、异线程不可用、主体不符及同ID同证明断开重绑后旧观察不可用。尚未接推荐目录，不认定SQL减少。接线时还需将目录保存的注册回执与具体绑定关联，公开字段相等不够；同名连接先后重用不是同一份目录依据。
- `cyf-rb-1123-b88`，API `d846d6c989bee8dc5d65612dafc19c37b176875f`，指定worker 49.895秒，**失败**：`validateLayering` 的 G1 检出 Chat 会话目录直接依赖 Agent 认证服务内部观察类型；无本批成功构建或端到端性能结论。B88r 不添加分层豁免：只读目录端口及无权限的观察标记归 Agent API，Chat 注册适配器负责验证标记具体来源和签发回执；目录只消费注册时提供的活性/精确匹配检查，保留双通道歧义、换绑与终检。
- `cyf-rb-1123-b88r`，API `9c7ebf6b3514810558a13fb454978d20f29242dc`，指定worker 246.644秒，440项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `3793fd8b09e0f5b7ba0bae49dabf36eb7705eb73f6023b670f62bf71f3e93322`。保留原G1检查，观察标记在Agent API，注册适配器拒绝伪造标记、错误签发回执和不健康通道。108人各30请求热P95（并发1/5/10）142.265/305.899/523.433ms，0无效/降级；与B86同口径每窗840次安装单查降至0，保留60批读，SELECT总数5010→1650；10并发50次行锁等待累计4114ms，未达500ms。随后仅针对纯推荐读评估共享事项根锁，预算/确认仍保留排他锁，实库需验证读读并行、读写互斥及两次独立观察。
- `cyf-rb-1123-b89`，API `17c7dc9721f569b686b455e8d42efc8c0ba46716`，指定worker 271.805秒，440项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `72c25cbaaa2ec479f13b7b2a870a1f58e345a882b44081e732e2436976b57717`。仅推荐初读与终检改为两个独立事务内的精确Owner共享根锁；读取中同事项第二读能完成，独立连接申请排他锁NOWAIT得到MySQL 3572，释放后原写锁正常取得。108人并发1/5/10热P95为135.646/215.051/335.687ms，各30请求无无效或降级；每窗60次共享根读、0次排他根读、1590次SELECT、无行锁等待。仅本次隔离负载达到500ms目标，不代表真实网关、准确性或预算达标。
- `cyf-rb-1123-d90`，API `590f307b5d2f6790488c383b515466c489d390fe`，指定worker 277.947秒，441项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `3f613dcd2ac8fb9d9c5c98b29e69975376a63c7957365e01fef715bf272d0fb9`。Economy离线校准输出分组点估计和模板族成组重采样的描述性区间（预先固定种子、1000次）；整事项与弃权保留，零真值单列，覆盖/低估/WAPE/P90各自记录有效分母，不足两族或有未定义抽样不报该区间。合成验证不授权启用或生成真实精度；不改资金和在线报价。
- `cyf-rb-1123-d91`，API `f5bc283ad225a5dfaa8538c3780e8f529ad9ed4d`，183.268秒，**失败**。Economy 原事项/当前整事项修订读取用例通过，但签名推荐 HTTP 的 108 人、并发 5、30 次请求窗口，安装读取 60 次、逐项查询 0 次，库存摘要计数仅 59/60。不能据此判定业务漏读或数据库统计误差。D91r 固定 `fb725c6f43467a4a2b3efd09236b459263cfb502`：在隔离夹具增加成功 SQL 执行次数，与摘要及响应错误/降级数同窗对照；保留原断言，不在生产请求加日志。
- `cyf-rb-1123-d91r`，API `fb725c6f43467a4a2b3efd09236b459263cfb502`，指定worker 246.510秒，441项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `ba1ceda8de3bd6819bf5731688832af535843237d25b2e883ab2fccc73aff5d8`。原事项/精确修订观察与隔离范围实库通过。推荐双计数复测各窗口一致，不推定原59/60的根因；无生产冷网关或盲标准确率结论。
- `cyf-rb-1123-d92`，API `0a98363fabed1181c0e5b1c24af3cfa851c76456`，指定worker 236.864秒，441项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `eeaa6cd4f3c2435bee8beb8249f8d51a3c0912bcb5064d7999afba22f7fec24f`。Economy 私有校准样本、训练/校准/留出评价及收据在线读统一绑定租户、客户端、owner 与兼容组。跨域样本拼接及将同一有效收据复制到另一 owner 的实库回归通过；不改变在线技术分组、不读取 Agent 或 Chat 私有状态，尚未批准任何真实分组。
- `cyf-rb-1123-d93`，API `932ca98726cfb46535e7c38221fd333979542a99`，203.846秒，**失败**。Economy 实库冻结、篡改与错划分拒绝、来源变为 WAITING 后精确历史重放用例通过；推荐 1 人、并发5、30个有效且未降级的请求，共享根 SQL 摘要 59/60。与 D91 的库存查询不同；没有逐请求证据，不能判断是否业务漏读。D93r 在隔离 HTTP 夹具逐请求验证两次成功的 FOR SHARE 执行，保留数据库摘要断言，不变更生产锁。
- `cyf-rb-1123-d93r`，API `d7b76963ca36592fd5ee86ee2ee7ffe8016e3a12`，指定worker 208.478秒，441项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `4edbf1e0d6b9f1187edb8ad6f5cffb01f0053710b981fd9a1a9106497ccbba2e`。离线单条观测冻结事前特征、精确修订的逐项用量及来源引用、原任务/分区与读后时间上界；按独立固定摘要离线重放。来源失效后不可重新采集，历史重放不赋予现行报价资格。实库篡改/错任务/错模板族与划分拒绝。推荐1/108人、并发1/5/10各30次，每个请求均完成两次共享根读取，六窗均与MySQL摘要相符；未复现D93偏差，不覆盖真实网关与盲标准确率。
- `cyf-rb-1123-d94`，API `a31d06f82180d7b82d19e5073636fe626b7ce603`，指定worker 228.211秒，442项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `b975938999270754a3b1af9e75bdc27efbcc35549e13de8099899885b77e9696`。Economy离线评估消费独立固定的事前整事项划分、精确修订/观测对象清单、版本化评价策略及实际输入的参考价目字节。清单遗漏、额外事项或摘要错配不静默缩小分母；已冻结输入重放不查实时库或价格服务，返回收据和分族区间，不写激活表。新增用例使用模拟来源行/测试价与真实编码、重放和评分，不证明已取得真实基准或已批准任何组。
- `cyf-rb-1123-d95`，API `e60584949ef645d8096cecea9fa3ae5a9796f9f9`，130.767秒，**失败**。基准备案用例末尾把公共夹具原有1份报价误当新增；重复指定 Gradle 任务还覆盖了本组旧 selector，不能算全量通过。D95r 独立任务根、断言全局数量不变且本事项确实零报价，新增事后采集拒绝，原选择块追加新用例；不改旧结果。
- `cyf-rb-1123-d95r`，API `b3b11657769465102b6ff7d6f0ba27e3755c420e`，指定worker 223.930秒，443项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `10d94ae276e66e44ff819e42317756677aa0ace2e6b18cdb3a739ed6bbcdb9c8`。基准备案由受控维护方独立记录，应用只读；精确匹配具名任务/承办者、执行配置、事前特征及完整备案字节。专用新任务事务中只建立同一整事项投影的 WAITING 样本，无quote/charge/资金；实库覆盖无备案、错主体、已有capture、回滚、重复登记与退役拒绝。与D94逐项比较保留全部442项并新增1项。未安装DDL，也没有真实成本授权、派发或READY样本。
- `cyf-rb-1123-d96`，API `a1782cf6a10807373af39874845310ad6f1e89a0`，指定worker 236.989秒，443项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `d662b387c58a16b0d0421229fb00ea765fa9b0f9e24513f1394fb65160c1a5ea`。Economy 基准核对按已备案的作用域/案例/清单摘要与具名终态，从已验证的成员收件箱分批绑定；每页进度、成员与最后的生命周期变更原子提交。隔离实库 Agent 根冻结65个执行成员，原调度两页交付；不完整收件箱与错事实不绑定、64+1分批完成、重复不重计、退役拒绝。测试终态为夹具决定，65个成员均无计量，不入训，不证明实际完成标准或付费授权。普通任务投递、报价与资金链不改。
- `cyf-rb-1123-d97`，API `0274c4fcb6086b37553ca7107c4f4799b820ea76`，指定worker 245.379秒，443项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c5541fba82d4b978cdb95284965670ebee161fa96c98c902bf8ab76d2bf18986`。新增基准独立评审只读入口：按当前有效备案、验收事实、已关闭成员摘要及独立评审原文承诺，才使用与历史样本相同的全成员实际计量校验。无评审、错摘要、撤回拒绝；65成员模拟用量完整后 MATCHED，末成员输入修订未投影则整组 USAGE_INCOMPLETE，0条部分用量，不能冒充确认报价样本。仅模拟评审和计量源，未产生业务授权/样本入训或固定价格。
- `cyf-rb-1123-d98`，API `dfa0c9e47dff505bd02a5485469349075f4fe7f1`，指定worker 231.532秒，443项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `96319c3d9cc92e6a2704655e168868cf21a31d44ca05de5c19235ecfbb48b569`。经审核基准在同一RR快照校验指定来源修订和全部成员，固化备案/评审原字节、读后时间上界、65项计量与其来源修订。离线研究清单v2显式标记基准case，不默认为已确认私有历史；当前仅支持同一私有作用域。实库验证冻结、错误修订/末成员失效拒绝；原纯确认样本研究重放通过，包含基准的完整训练/校准/留出组合需补定向实测。未发布或激活真实组。
- `cyf-rb-1123-d99`，API `489f487de62ad4071d85e7be7236681e5b4b7c1d`，指定worker 224.564秒，444项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `d2f748fd980089425fd8cc0c2653f37bf7d2700f0beb526b1abfedec93f28291`。离线研究清单v3在观察结果前同时固定caseId及原备案SHA；解码观测前先比对，防止同名但不同备案顶替。合成整事项基准独用/基准与确认历史混用两种研究均走训练、校准、独立留出；训练/校准各1元、留出10元得到低估1次、WAPE=90%，未误判达标。纯离线重复结果相同；调换来源、同case不同备案及重包成其他owner均拒绝，无实时库/价格回查。验证算法与来源绑定，不代表真实估价效果。
- `cyf-rb-1123-d100`，API `bb9ab75bca9381fbeee85f8642388063a6cba7f6`，指定worker 362.970秒，444项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `80139f5109f027bb4ba014ccccfa2545f1f5bb53d0dc8c184b8907691cb22c6c`。D100 离线收据绑定实际重放的训练基准清单；夹具核对不同研究输入、准确成员和摘要，校准及留出不进入训练清单。非在线许可或准确性达标。
- `cyf-rb-1123-d101`，API `e90124c55a6f2b9fb9fb8617af5d0c6cd4dcdba6`，指定worker 260.240秒，444项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `98059dfa4989bb9385043f816dacfc0a9d8f3523bf5bc0629a25279748724963`。新增显式维护迁移/物化 SQL；真实 MySQL 夹具独立授权后复制65项实测操作，缺许可、错误代次、换观察/清单及已撤销均写入0行，不改原样本或资金。仍未把物化等同在线资格。提交与撤销必须竞争同一已有授权行或校准头；仅检查撤销表空集不保证并发正确，下批用双事务验证。
- `cyf-rb-1123-d102`，API `c4d67de6f7528edf430772aa2a15fa9a1e7bfdfe`，指定worker 253.324秒，444项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `f114fcb15e8df925014cc08b24a2bca6105d0f7989819609253cec3622d0562a`。Economy 在已通过校准的精确代次内按同一主键顺序合并两类有界候选，默认不开启新读取。隔离MySQL模拟通过的校准：独立许可前 NO_BASELINE，物化65个测试响应后得65文，自身及外域排除。真实撤销事务锁授权行，performance_schema观测到另一固定报价复核在同一行等待；撤销提交后旧准备抛Stale，再准备不可报价。未跑付费基准或部署。待核验混合多页、修订/评审竞态与反向锁序及真正事前配置。
- `cyf-rb-1123-d103`，API `c2dc9ff0d3a92e9580e4b63dbbb78db0a95e78bb`，指定worker 226.161秒，449项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c903e9a431b7b515d41a4508bdfdbc01d0b26b2c2f53c55eb6faecfccf22e7b7`。新增备案/评审单向终态迁移，防止标志恢复令旧准备重新有效。隔离MySQL实际观测报价先锁而撤回等待，同事务存65文后撤回提交、旧价保留且再次准备不可用；独立验证撤回评审/退役备案再尝试改回及正式用量投影修订均使旧准备失效。经济目录201条交错ID及单源尾部的四页精确对照为模拟分页，不是SQL吞吐实测。未发布或用真实账单。
- `cyf-rb-1123-d104`，API `f3103f4f93a69d7215464def53e1a0da081142cf`，指定 worker 223.721 秒，失败。新增断言读取隔离夹具未建的 `agent_personal_workspace_execution`，无法证明冻结意图不触发派发。保留原日志；D104r 安装正式 v1_11 执行表脚本，保留原断言及全组选例，不将失败批次算作通过。
- `cyf-rb-1123-d104r`，API `f4df40cf683a6187c7c803a5f74cbfc14ee67cbe`，指定worker 238.344秒，453项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `dc66b6681fc70128a0f8a5b6c0bf79385043621ea3b4d606af35da232d44fd77`。受限 TASK 初始本地原生意图可在原任务锁下固定：同时核实现行任务版本、需求、材料、候选身份/绑定/政策。重复原意图幂等，变更输出、过期绑定、材料撤销均拒绝，事务回滚不留记录。Chat实际派发和准备共用输出定义，ARTIFACTS命令保持旧字节语义，比较视图显式无数据schema；不新增执行/报价。仅为显式已选动作的内部生产者入口；开放事项不默认选择，尚未有点将前产品调用方/Runtime认证回执和参考路由绑定。
- `cyf-rb-1123-d105`，Runtime `26807ae7383686757b8d1676cd1a00edcc2ca1aa`，指定worker 108.995秒，810项：800通过、10跳过、0失败。新增runtime.task.configuration.probe → runtime.task.configuration.measured，API预期在报价事务以外发出冻结意图SHA、准确会话和outputs；Runtime只读已测本地原生组，无权启动任务。接收须校验当前会话、requestId/correlationId、意图及显式许可路由，不单靠摘要认定价格。工作机Runtime套件实跑新传输用例（替身比较器）：跨主体/缺字段/过代/混入命令不进入测量，空测量不出组，回包不带路径；未验证Java收发、真实部署或真实供应商。 包SHA256 `e6293a272bdfab3fed16d413399516f100dbeeeea965b5d9cffe5cd82352be79`，未安装。

- `cyf-rb-1123-d106`，API `2f6e5f0a3d2885420bbdd0eba202034d7ae631fe`。指定 worker 的 SSH 密钥交换在首次 findmnt 前被远端关闭（255）；未运行 Gradle，不算测试失败或通过。后续同候选重试前已通过同主机 SSH/磁盘检查。
- `cyf-rb-1123-d106r`，API `2f6e5f0a3d2885420bbdd0eba202034d7ae631fe`，指定worker 270.618秒，455项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c6ec8917ad74ecbb76e6898d2de1bec593cecd5f38c075ebd76ef17c33de7a22`。Java 认证会话夹具与固定 D105 Runtime Node codec 双向交换了真实协议字节（测量值为夹具）。核对冻结意图、回执相关性、字段白名单；事务内、跨提供者和未注册不发探针。不证明真实认证网络、真实路由定价或可执行报价。
- `cyf-rb-1123-d107`，API `9d6fe21147e71f5461005b4fe85cb0f14f65b68d`，指定worker 256.737秒，455项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `592d293edce049a44a7b987cecd7bbd7d1715718a3028c6853a7facc4d4929f8`。Agent在同一事项根读取当前需求/材料及授权候选，按128个准确绑定一批读已冻结意图；无网络、无报价写入。MySQL验证重复候选、未授权候选、错误版本及材料脱链，旧意图仍存在但不再是当前结果。未实测108人延迟。核对AgentTaskCreateDTO/AgentServiceImpl.create与ChatActionExecutionService：普通创建没有输出模式或固定首动作，实际原生动作依赖确认后的grant；不能从空技能要求、候选能力或后来动作制造事前决策。在接业务入口前须明确哪类任务原本就能承诺执行策略，或补充派发契约并使后续执行遵守同一承诺。
- `cyf-rb-1123-d108`，API `475044c75cccc9503fc244604973f91a8b8e1c82`，指定worker 270.306秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `d74d39efd8b7a3fce03dcd9b4f8fd071b8e3998d8fac985e8712790e990c50fd`。Agent 后台读取器将当前冻结决策、准确会话探测与 Economy 私有参考路由串起，仅返回临时观察。新增用例实测精确配置/Owner隔离、未启用、重复/错摘要清单、路由变更版本隔离和已加载映射不可变。尚未真实业务驱动、持久修订复核、真实样本校准或认证双端实联。
- `cyf-rb-1123-d109`，API `c16cd58081032c811219cb373419809ac2386fa9`，指定worker 319.539秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `032749593626a70d26a1fbdf18ed952cd8544e1b64c0258af0e1a46d6ae7b7a5`。配置探测前在原事项锁下按批换票、清空旧观察；事务外发送，后台调用方写回单次匹配的测量，不在 WS 回调写库。真实 MySQL 顺序交错验证旧回执拒绝、同票仅首个有效、外事务回滚恢复原票、新轮无回执不沿用旧值；不是双连接竞态实测。新增显式迁移未安装。锁内校验观察原字节仅证明此次服务端收据仍匹配，不代替会话/配置或报价授权；正式报价保持未启用。
- `cyf-rb-1123-d110`，API `bb85a1d00a340eb4eaffa5eb096b6250a828c0e4`，指定worker 255.360秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `ad71e052d248ccff0962918622606912da9d64c4b06bedf402b1cf53e449b525`。真实双连接/独立事务通过 performance_schema 观察到先读票后换票、先换票后晚答的行锁等待；提交后晚答 CAS 失败。Agent 新增已认证观察的持久会话代次锁：分批精确匹配活动安装/会话、承办者绑定、host/boot/generation，FOR SHARE NOWAIT，避免在事项锁下逆序等待 Runtime 事务；仅 MySQL 3572 归入本次观察冲突。实测占锁冲突、已提交换代、安装撤销、错误绑定。锁检不是健康/原授权/同会话工具链代次证明，仍未启用正式报价；没有线上操作。
- `cyf-rb-1123-d111`，Runtime `2330831fbaecf481d88a2e397bcd63e9864387e2`，指定worker 118.837秒，810项：800通过、10跳过、0失败。按同一次本机测量同时给出实际任务组与独立profile摘要，只归一化任务输出工具差异。首次认证探测后才随既有心跳复核，按会话维持单一序号，观察到变化/不可用/恢复均前移，稳定复述不增加；不启动新进程。包 SHA `8297853ae37a73e51be91f906db66089b580e447b40a2c8e8ae355787833811a`，未安装。心跳为采样，不能证明未观测窗口内工具链未变，尤其不能把已确认后换组改成撤销执行或重算报价。
- `cyf-rb-1123-d112`，API `19dab55178dac73840b34e01d5474e00c0ad57cd`，指定worker 260.237秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `ac861df18d449a4e6a6e366de32b624984c561c0d6425b3fdf9fd950f628a82b`。Java 消费同会话配置序号与摘要，准确认证测量/心跳沿Agent原Runtime行单调更新，事务共享锁同时核对会话及配置代次；归属或会话不符不能写。相同序号冲突置不可用，迟到/恢复原摘要不能复活旧序号；WS相同已写观察不重复落库。隔离MySQL验未报告、撤销、乱序、恢复、冲突、换代；Java+固定 Node codec 用例的测量仍为夹具。尚非现场实联或配置变更同步承诺。未安装新增迁移、未开放正式报价。
- `cyf-rb-1123-d113`，API `0469f487f318fcaad13e78033e0a76821fff8dd8`，指定 worker 191.522 秒，**失败**。推荐 1 人、并发 5 的 30 个成功请求逐请求均有两次成功共享根读取，无降级；MySQL digest 同窗只计 59，串行窗口 60。未查明服务端汇总少计的内部原因，不能据此认定漏读。D113r 保留逐请求精确断言与串行摘要一致性，单列并发摘要偏差，保留数据库负载和排他锁检查；不改生产锁。
- `cyf-rb-1123-d113r`，API `74d25da1f524a4ba8b1c1692692c44e240a240b5`，指定worker 231.584秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `b3fba64e3216831364d366851eaa01685a928deb573d4f4af1a2860be6c9c2e7`。数据库从预留时固定票据截止，验证到期和缺截止拒绝、迟到回执无效；认证 WS 断线退役及新代恢复分别由会话和 MySQL 用例验证。没有生产变更或正式启价。
- `cyf-rb-1123-d114`，API `deb71779b6de18d813771d1ecebd813c4c0c546c`，指定worker 243.097秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `3be5b55e8ebbfc83e3f428a3d14ae052674a704d152766a730d0647607fce1c3`。Agent 独立报价首次有可注入的真实本地配置读取者（jia.agent.task-quotes.prepared-observations-enabled 显式 true 才启用，当前环境未开）。同一批全部授权绑定，锁外读票据/会话与 Economy 路由，锁内对照包含缺项；真实 MySQL 验证一有一无、缺失变出现、会话退役及稳定缺失，不发送 WS 或写资金。隔离路由夹具不是实际供应商价或线上金额。仍缺开放任务之外显式首动作的生产者与真实派发一致性。
- `cyf-rb-1123-d115`，API `13d39e7258e80003a77404159cda27d7e9c05790`，指定worker 225.800秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `05211fd44f0776a007f9d201572aaa391b38bc61c493333efc1c01299eb75cbd`。签名 HTTP 报价经真实授权名册、配置票据/会话读取、按摘要装入的隔离参考路由及 Economy 校准目录：同批有配置无基线报 NO_BASELINE、无配置报 BILLING_ROUTE_MISSING。锁外估算后退役，提交返回 409 且无新批次；旧 key 原样回放，失败 key 重试得到新状态。无新固定报价或资金流水，仅一次夹具编码。未以合成路由或缺样本证明准确率。
- `cyf-rb-1123-d116`，API `efd8ac455cfff42c04f933b55478004b9e12337b`，指定worker 244.779秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `dce718c785122d30b79fc8f28b7041df22224285370cfcea8518f59ce483367c`。每候选固定报价保存其原生首动作 SHA（不参与样本聚合与金额、非授权）；同组估算复用不共享此字段。Economy 内部只按当前已 HELD 的准确事项、付款归属及候选读取；无报价确认、异候选/异 owner、释放后均无引用，无新增表。实库验证 40 条混合快照和回滚；签名有价夹具验证写入，D115 场景继续通过。尚未接实际首动作消费或创建者，不用当前票据/历史回填。
- `cyf-rb-1123-d117`，API `9b6fe8d378d94d23cecc6224849674630a7b57a2`，指定worker 270.385秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c2c9ba6a9e50dbec7e41b4c3e282b3152cd6ff374c420646a12b19bd4d59d04d`。Agent 正式 TASK 原生执行首次准入在现有事项锁、权限、幂等事务内核对已持价原决定；缺少该摘要的开放事项不增加动作约束，私聊和原执行重放不进此分支。首动作核对准确绑定、无选定技能及完整输出契约；仅提交后消费，后续改稿可变。真实 MySQL 固定原摘要夹具验证错技能/输出拒绝、外事务回滚与后续动作；实际创建钩子与 Economy 已持价读取分别有证据，非生产端到端派发。显式迁移未安装。
- `cyf-rb-1123-d118`，API `6a5d28c2ebc4457109c3a1dca0d7f18e341f0de2`，指定worker 252.659秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `a8f9a2f98c34362b383283c28ddf1cb6de3548040a5a5ecd7102d836962957aa`。新增默认关闭的 Owner 首动作选择入口：服务端按需求/材料/候选绑定生成 selectionVersion；可显式选择无技能本地答复或纯文本文件。授权与冻结复用事项锁，初次写入产生提交后比较事件；不授予执行权。实库验证未选、错版本、未授权、重复和冲突选择；测试事件发布并非真实后台比较或 HTTP 端到端验收。开放前缺口：统一接口规范 §5 的 Idempotency-Key/已提交回执；Chat 声明 MIME 能力集合须投影到选定首动作输出，不能直接当作实际输出或放宽能力；后台丢失/过期后的重测不得靠修改旧选择。
- `cyf-rb-1123-d119`，API `ec47250481023cff4f2839436cc5647b9c055100`，指定worker 247.053秒，456项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `1f8e1214ae49c4c67cb3ae66fe69ddb4c8121f1218007ea4c2181b5f992fc6e5`。首动作选择 PUT 在原事项事务写入仅 SELECT/INSERT 的私有回执；键绑定认证 principal/scope/事项/候选/操作，不保存明文 key。签名 HTTP 实测 GET/PUT、缺键 400、任务版本变化后原键原参回放原业务结果、同键异参 409、新键旧版本 409；冲突/重试未新增回执。读取回执前仍核当前资源授权，不赋予执行权。显式迁移未安装。
- `cyf-rb-1123-d120`，API `20d2ca9874af7d40730d993d87183f9de74f9493`，指定worker 246.170秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `8349cf6849a2298345aa653b3247dac39995b117d041f21a23a8100d6c17bf16`。Chat 在实际 TASK 授权后、生成原生命令快照前，通过 Agent 内部只读接口取仍待消费的首动作。选定纯文本且运行时支持时仅下发 text/plain；模式不符或不支持则拒绝，不放宽能力。读不消费，原 Agent 准入事务仍核对并登记；首执行已提交则后续沿自身输出契约。实库读与消费前后、Chat 输出投影与能力拒绝分别有断言，未代表真实 Runtime 全流程。
- `cyf-rb-1123-d121`，API `a93c0b95aba172358999b75dfffef5199ae79d55`，指定worker 249.993秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `b401f5a1c340ca85689c376d41f2de1b55d9503ec46a13dd78a52bb4bb02a899`。新授权取价锁外批读并请求补测，提交只复核；精确冻结选择和到期条件共用任务锁。真实 MySQL 验证并发两次只有一张新票，未到期或错误绑定不改票。此切片在报价用例中替代了后台调度器，未以此证明真实后台到 Runtime 联验或线上延迟。
- `cyf-rb-1123-d122`（FAIL）：API `dc660297fa9ecef4688e688480fa00466ee3cb3f` 在指定 worker 26.826 秒终止，首个编译错误是后台方法重复 `@Transactional`。该批次不能作测试通过证据；修复只去重注解，不移除事务外调用约束。
- `cyf-rb-1123-d122r`，API `185a95bf4e177ccf3ea7853fcc8be47e02c0b5c5`，指定worker 243.765秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `753c798b5e20e2acc88dd0047e66826ceb2b8f18399e60001f77ae4489d7d238`。签名 HTTP 选择经真实 AFTER_COMMIT 监听、后台线程和作用域校验后写入 MySQL；重放未再探测。Agent 采集不再依赖 Economy 参考路由，报价仍独立校验。原首次准入用例改用同事项实际冻结报价、预占和重放：测试钱包 100→75、仅一次流水，错误输出及回滚不消费原意图。这里传输/会话证明和邻居估值仍用夹具，未以同次真实 Runtime 测量及命令执行完成全链。
- `cyf-rb-1123-d124r`，API `228b2de2f98a8a01c9ddb11016d667e8b7fcd1bc`，指定worker 256.495秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `206f94893944f7ea31e8b21db55de1528ef44d8a10734036d411aef70c42f786`。签名选择实际进入 Chat 探针原始序列化及相关回执校验；合成会话和回复只证传输，未证明真实设备；导出不含业务正文的请求供固定 Runtime 消费。首次 D124 因联验缺少 WebSocket 测试类路径 30.825 秒编译失败，修复仅 testImplementation，保留原失败。
- `cyf-rb-1123-d126`，API `28dbf18f73736f3f24d28205ce1349e45ec5bbb9`，指定worker 232.850秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `1a3684964d84ba2c3436e8a41dba2666d639e91541bd9df0e1172eedd1b181b5`。同一隔离事项经签名接口选择直接回答、取得独立报价。真实候选身份、当前需求、材料目录和冻结意图匹配；已验收的合成历史由 Economy 重定参考价 65 文。历史证据随后失效，点将仍按已发布固定报价；错误批次 409 无资金/授权变化，正确请求重放仍只有一个新授权、一笔预占；真实授权下错误输出拒绝、符合合同的首次准入登记且不再动款。未运行真实首动作、Web 或网络设备；候选就绪、设备条款及编码仍为测试输入。签名 HTTP 热报价单选 P95=41.788ms，108 人推荐并发10热P95=355.261ms（各30次，不含真实网关，不能据此宣称线上达标）。
- `cyf-rb-1123-d128r`，API `71df16a9f983b7b96fd3a73cfe548e4042797a85`，指定worker 234.369秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `8e4600ee6c942bf7c5519d9449abe4d153babbfd655522fb6fde76320a216412`。真实点将回执进入 Agent 首动作 create：不同文件合同被明确拒绝且独立连接看不到意图消费，符合报价的答复合同仅创建一个 QUEUED 执行及关联 run 成员，重放不新增 grant/预占。Chat 会话访问适配器与设备在线性仍为夹具，不是设备成功执行。
- `cyf-rb-1123-d129`，API `34260040884b3aac0d1a52a16066a039c25554c1`，指定worker 228.867秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c2fb4c64051dcc7103d7e8b7de8043f0556718c1e5096a4a608200737c9ba322`。同一报价首动作经原生 HTTP 认证过滤器与控制器取得命令、租约及无资料输入快照。有效会话未绑定/解绑后均401；登记期间仅一条对应命令、同次领取重放不换租约，数据库阶段 RUNNING，原预占不变。账户状态及 socket 在线事件为测试夹具，未调用设备模型。
- `cyf-rb-1123-d130r`，API `12add2934ad820b58a457cc1defee3db9bbf77cd`，指定worker 269.239秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `4ff267ff61955cf76dd0872e552e9b6c9d1bd214209bc0dc766735177fd9be1d`。真实 CLI 消费同一已领取的原生命令/空输入，2次隔离模型夹具请求，输出结构化答复零文件；同一租约提交 RESULT_COMMITTED/ARCHIVING 后独立连接验答复，相同信封重放一致，另一有效摘要的不同答复409，原结果仍可重放。未验Chat展示或事项验收。
- `cyf-rb-1123-d131` 首次196.387秒，领取返回空，未通过：同分区中更早的历史训练事项使用另一份夹具需求来源。修订先用其原需求读取器实际领取历史行，在其租约内领取新点将的议事意图；不按目标ID跳过队首，不修改产品队列。
- `cyf-rb-1123-d131r`，API `ee0027b3c5e6a4f5e827951e01631761d11ac8da`，原控制端观察进程143；已复核原worker仍在运行，未重启构建。同一worker最终BUILT/0，262.509秒，自plan输出至续传校验完成上界280.944秒。457项JUnit通过/0失败、错误或跳过；分层通过、fresh JAR SHA `5759f61d5cafe2beb52888ce24ede46b43b93fbce0e8658b9701c52b78fc24e8`。正式点将的同事项 DELIBERATE 交接与有效租约无重复领取通过，不表示 Chat 已接收或发布。
- `cyf-rb-1123-d132`，API `c7ddf2753366d1d86065f80f7e6640da0be24d9c`，指定worker 251.758秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c6a3c85ceeadf25b86dc8d86611913b63ee682a26112a6bc0b5ab8dbf3bacf83`。真实 Chat 悬赏绑定、重复绑定、Owner 隔离及正式会话 ACL 同次接入原生首动作，未验证 CHAT 轮次。
- `cyf-rb-1123-d133`，API `f8018d0e4c5400bcb0ba4f5edc4a98f43f24f5f1`，指定worker 237.812秒，457项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `ed7f15fb14346e019faa4d46e0c4cf4e09cf31d97a3b9f40ac67d6163738c5f9`。隔离 MySQL 同一事项的正式 ChatBootstrap→TypedDiscussion→Deliberation 准入、真实授权、初始消息、轮次与可领取派发记录。重放无第二条，尚无执行步骤。实测 readyChat=1、registeredTaskMembers=0：原样本集合漏记该议事，属于预算完整性问题，不是实际多扣或少扣。任务展示DTO/设备可用能力和资料目录为夹具；未调用议事上游。
- `cyf-rb-1123-d134`，API `48c8f2d84833311e3818842264057ff6c84aedc1`，指定 worker 304.995 秒含回传，失败保留。议事准入与成员在同一事务登记后，隔离测试跨表比较两种 MySQL 排序规则的 ID/摘要时发生 1267；不是资金或产品 SQL 异常。D135 只将该断言改为精确字节比较，并增加缺议事用量的整事项投影回归；不改生产表排序规则，不回写旧批结果。
- `cyf-rb-1123-d135`，API `c64a68b2fa7ae9a002e012821ae993751ddaa313`，指定worker 254.082秒，458项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `475b7ada2294d255304ea5b51d6a90bcb62a11306d4c68289c986ffa27a883fb`。议事准入回滚/重放及字节级身份关联通过；另一个独立隔离用例从 Agent 议事登记端口出发，混合一项完整原生执行和一项无来源议事，正式成员交付重放后仍只有两项，整事项为 WAITING_EVIDENCE/USAGE_INCOMPLETE、无操作引用、无 READY，固定10文且占款/结算共两笔交易。不是生产收费、实测预测误差或贯穿两用例的单事项。
- `cyf-rb-1123-d136`，API `14b96155453aa5e6dadd226c435f6e478afb51e8`，指定worker 246.569秒，459项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `12a1ecadc6aa93365adc048b614de3143275971004cf0eb3758aeb96d524051b`。已核授权的单承办 CHAT 派发使用单一当前连接：两条同时符合条件的连接不发一帧，一条失效后只向剩余连接发送一次。歧义进入现有 outbox 重试；不影响普通会话及既有 INSPECT 选择。回归使用模拟认证/WS 会话，不能证明生产发生过重复或证明跨节点、跨重试的设备捕获绑定。
- `cyf-rb-1123-d137`，API `99f0ea2a29c77b1eb3e34285a1aceff9b15792d3`，指定worker 263.245秒，459项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `6309ddc66c4bfaf850b22095ec0023fc0200aa6b9ca382fb7e218abbf105c27a`。同一已报价点将事项走正式 outbox 发现、领取、BOOTSTRAP上下文冻结与原grant重核；重复领取返回空，成员仍绑定原始turn/dispatch且无计量。未在该用例发送网络帧。
- `cyf-rb-1123-d138`，API `98b1f8c3f946e4de89f60d0045a02df75d209edc`，指定 worker 94.001 秒，测试编译失败。来源核对测试与上下文服务同名局部变量，已拆出夹具；本批不宣称修复或回归通过。D138r 重试单独记录；未安装或迁移。
- `cyf-rb-1123-d138r`，API `9865334f5f5a79e481b780b36d9b4c6e5b375353`，指定worker 255.950秒，459项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `d409984da488137357f007bfb68516de374c1ef0fb72ab55d52fb7d54d273e20`。实际候选已在持有原 Chat outbox 租约时、发送前落一条上下文与设备来源。原事务回滚无残留，同来源重试幂等、过期已结租约不得写，新租约换设备只增加不可逆混合标记，不覆盖原来源。WS 回归验证来源回调失败不发送。仅是发送候选，不是逐调用用量、成功送达或资金事实；迁移仅在隔离库运行。
- `cyf-rb-1123-d139`，API `8643e594632a7182ec5ca000450992bad4cd9058`，指定worker 244.895秒，459项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `b9793b12350f38cbbd07a5eb1ba376c96ea1b989750ae3e1885a7062001145bf`。同一报价事项从冻结的 Chat 派发生成正式消息，固定 Runtime 解码并持久化，重新打开收件箱后重复接收不新增，原权限下重复确认仍为 SENT。监测范围止于耐久收件及回执：stdin替代网络，未执行议事模型、生成行动或记录议事 token。
- `cyf-rb-1123-d140`，API `f74a3600b1f5ec538b58d76ffb7512f1804860c6`，指定worker 259.533秒，459项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `9b0b681507045e0b36dd85d9f6fa184e3dbd65251eba2775ee4773cbc2a320ec`。同一报价事项不再注入空议事目录：用实际任务授权、需求修订和 Chat 能力服务生成无技能 EXECUTE_NATIVE 动作，设备声明及启用能力为测试输入。固定 Runtime 从冻结消息校验该动作的 ANSWER 参数，拒绝未公示 actionId。行动选择本身仍是测试输入，未运行议事引擎、提交正式行动或新增费用事实。
- `cyf-rb-1123-d141`，API `61c9db573d826bc44fbb6d7a376aadc71d7b9411`，指定worker 243.564秒，459项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `45e4fce7ae10c5078a5f797ddf7a1a33db044b53678d6030d1247bbc0953de06`。同一事项通过 Runtime runFastChat、inbox 的 finalPrepared / publication 及服务端 persistFinal 正式事务。模型适配器是受控夹具，发送帧经测试进程传递；授权和消息绑定由 Chat 实际重核。首次落库 PERSISTED，原帧重放 DUPLICATE 且 messageId 相同，只有一个 READY 的 ACTION_REQUESTED、零执行链接。不是模型质量、实际执行创建或计量证明。
- `cyf-rb-1123-d142`，API `5afc7cb465e5195169394eb18e2809ac5b5555ca`，指定worker 245.153秒，459项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `35ebae88f51922ea68cbfb47cb316adbf38ee183ac807ca7a0f16f72ac0cabf8`。同一65文隔离事项：正式消费 ACTION_REQUESTED，在根任务/会话/租约锁下，经 Chat 行动准入及 Agent 实际 create 创建一个执行；实际执行 ID 同时匹配步骤关联、报价意图及成员，设备领取后走固定 CLI 环回执行及原结果提交。隔离事务暂撤授权时无新执行或链接；恢复原授权后消费成功，同一旧领取被拒，重复业务准入只读已有子请求，未再调用 create，钱包仍仅一次占款。议事模型及设备目录输入仍为夹具；不据此推断议事用量、生产报价效果或真实模型决策。
- `cyf-rb-1123-d143`，API `85affe222ccf76e52e49d6e30f05579edf021302`，指定worker 248.940秒，459项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `2ff3be82b21cdc53dd5c0137bae0597eb1a088d600ea8d00a49763d957a742ae`。Runtime 80a4130f8106ec4b00749c2b88d2a6a2e9fbab7d；同一已报价/点将事项及同一实测二进制（SHA 前缀 cdcb45aa），共享 CHAT 的 runFastChat 在进入夹具模型适配器前使用的指令摘要 c9cbd2c9… 与该行动原生执行事前配置中的指令摘要 b563292f… 确认不同。比较前无模型请求；随后原生配置分组四字段与真实 CLI 执行的 PLAN 一致。该对照测的是分组的一项真实输入，不是完整 CHAT 组、议事逐调用用量或线上可报价率。
- `cyf-rb-1123-d144`，API `e32680380bf924d124c19630708673d17e614bbc`，指定 worker 20.453 秒，Chat mapper 编译失败。持久层误引用 Agent API 设备类型。修正方案是在 Chat service 分解已认证设备标识，mapper 只接收与原表对应的字段；不增加跨模块依赖，不减少设备匹配条件。D144r 另行验证。
- `cyf-rb-1123-d144r`，API `e02d3fa1f94e68f7c83c218b6eb08e75276cd5d5`，编译通过，237.030 秒定向测试失败。议事夹具在核验派发来源前缺少与原 grant 匹配的 Runtime 绑定，触发原授权拒绝；D144s 保留拒绝用例，只补隔离测试绑定，不修改生产授权。
- `cyf-rb-1123-d144s`，API `79bd4041a92c8e7a503a30fad6bb25d007945dc7`，指定worker 263.314秒，465项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `4ae09527984d4e311eadef699b7d931255ac4dea1e335887265c456bae5289e4`。隔离事项先因缺执行者绑定被拒；仅补真实 persona 对应的离线绑定后，分别验证缺派发来源、单设备、错误上下文/会话代次和不可逆混合派发。仅证明点时匹配，不授予样本资格。
- `cyf-rb-1123-d145`，API `52345f713b30590734c762587f8ebdb7437bfb10`，指定worker 272.033秒，466项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `65bd744bde67be681a283696e6eff27ebb0e63bb50452567f32e21fdbf493fbf`。原派发须明确为 bounty 且参与名单恰为该执行者；拒绝缺失/格式不符/多人/错人/非悬赏，不读无资格来源行。原 STARTED/TERMINAL 语义及整事项集成路径分别回归；未启用计量或报价。
- `cyf-rb-1123-d146`，API `84ca813af13d065144089b49be7e138ad572a4ba`，指定worker 335.552秒，467项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `0ed2574166d1800ab82fbf2d453d73095ffb3351507953aa36de2c8deae352f0`。两个独立隔离事项对照同设备/跨设备重试：Runtime 收件 ACK 后仅可能 OBSERVED，同设备且当前 dispatch/context 对应的 final 落库后为 FINAL_BOUND；混合重试即使有 final 仍 UNMATCHED。替换 dispatch/context 的单测也不认领。原成员 capture 仍为空；归属不是逐调用完整性。多阶段分组方案在详设中单列待评审，不改变现版估价。
  构建耗时未达 300 秒目标（600 秒硬限内）：Gradle 321.838 秒、锁等待 0 秒、77 项缓存复用；新增正向整事项用例 25.906 秒，换设备用例 37.072 秒。新增覆盖解释部分增长，余量不能仅凭汇总归因为网络或 CPU。未通过删测缩短。

- `cyf-rb-1123-d147`，Runtime `416abc241ab694a08a9a1583923ada7da530cdd5`；指定 worker 109.914 秒，814 项中 804 通过、10 跳过、0 失败。产物 SHA `ddb887e201bef3f56ae692e0c4494aa09db51fb5c99bccdd5b924fbc438a6463`，未安装。新用例均实际通过：从已领取的单承办议事收件记录读原 turn/dispatch/context 及显式采集身份；无登记不创建来源。新源复用逐请求预写及停止后的恢复，不伪造 workspace 命令。原生恢复也校验原命令快照与 PLAN，不一致时不生成 FINAL。议事登记由夹具提供，尚无生产发送端；未声明共享模型出口或逐调用完整性。
- `cyf-rb-1123-d148`，Runtime `6dc39082365c1e1d29ac76b52362003fe1bd1c24`，108.285 秒失败：环回 HTTPS 已返回 200，测试未等待采集在途写入就读 REQUEST 修订 2，文件尚不存在。原失败不改写；改用实际采集 drain 后核验，不加等待秒数，不把响应完成等同落盘。
- `cyf-rb-1123-d148r`，Runtime `a86f4ea8f11933bfcca6da1c1b94171988808f14`；指定 worker 110.546 秒，804 通过、10 跳过、0 失败，未安装。SHA `70d7fcf2bf2d3c5ce129d6b93c87a2ae65a63378e0e3fc0e2cb4158e8b2baa77`。真实本地 HTTP→TLS 及文件持久化：转发前 PENDING 已落盘，客户端收到响应后等在途写入完成再核对逐响应报告（输入 5、输出 2，均为夹具）。原收件记录重启后重复关闭幂等，结果仍是来源未覆盖；进程/命名空间归属为夹具，未调用真实模型。带采集声明的普通及旧回退路径都不能静默直连，声明不进入模型上下文。
- `cyf-rb-1123-d149`，API `7f93d9d0053c6f7212560ff931dcecf93733ba6b`，指定worker 306.114秒，467项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `2959bd6d22b0ddbe19b0075b9b279dbd8b0bb2f67def9ee87ded6a99dc105c6f`。原 typed bootstrap 准入事务内，支持声明和测试开关同时满足时，Agent 冻结成员 captureId，Chat 草稿使用同一 ID，关开关后原请求重放不新增。无适配声明不产生采集事实；回滚无成员/派发，原默认关闭路线仍可执行。声明来自受控注册夹具，未启用生产。
  此批 306.114 秒，超过 API 300 秒目标 6.114 秒、未触及 600 秒上限：Gradle 281.667 秒、等待构建锁 0 秒、72 项缓存复用；其余含编排/回传，未据此判定为网关延迟。
- `cyf-rb-1123-d150`，API `f45cfd81aec9ad94d1f9318b2a6bf5c9c42c34e6`，指定worker 273.085秒，467项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `ece592ec6d8da6d9801306fd89e65e5f66bbdcc5a4d0f0f0e14533fb464ac148`。仅为同代会话第一条请求登记首轮采集，防止授给已有前序的 DELTA。用正式 API 领取并完成 BOOTSTRAP 冻结，取 hostedWire 的原始帧；在隔离事务回滚后，固定 Runtime a86f4ea8 经正式解码、收件、领取、采集和重启关闭，captureId/turn/dispatch 一致，零模型调用仍为 SEALED_INCOMPLETE。未发生产网、未登记真实计费用量。

- `cyf-rb-1123-d151`，固定 Runtime `326acffb921cb12c3c0859dc8fc1871d2b27b21c`，指定 worker 111.013 秒，815 项中 805 通过、10 跳过、0 失败；制品 SHA `fd1853e3749a99f160e58bf39f6da7ca06f32f1e47697665b492c4668a04dedd`。配置测试实际读写私有 HOME，出口和临时令牌为夹具；没有发起模型调用，也未证明相邻派发隔离或逐调用覆盖。未安装。

- `cyf-rb-1123-d152`，Runtime `1eaf420bb0966e709ec54fa0756d7ba5e96201ca`，指定 worker 110.994 秒，816 项中 806 通过、10 跳过、0 失败；制品 SHA `30887c711dd5525f6d33f372f7e4ab92dd9ef6e3ee8e2ee8172cc989dee34b53`，未安装。专属议事引擎从原 inbox 已领取记录取派发、代次和上下文，使用会话原有 owner 锁，不发布到 profile 共享引擎。相邻派发测试中原 inbox、两个采集目录、预写、在途计数和停止水位为真实实现；进程、出口和初始化回读为夹具。已验证前次写入未排空不交接、同派发不能重开、迟到 close 不影响后继、未证实退出不释放 HOME。没有启用设备能力或对外报价。
- D152 接入核对：`recoverActionChat` 当前无 finalPrepared 时会打开普通热引擎；不能把此分支交给已登记采集的议事。另，线程键纳入 staged configDigest，其中带临时出口端口，直接接入会使后续 DELTA 找不到原线程。后续须用真实逻辑 provider/模型/权限语义绑定会话（不得从摘要中直接删除所有配置），保留逐次物理配置回读，验证首轮到下轮只复用正确历史、不跨权限复用。正式入口还会在 runFastChat 前查询工具目录和准备共享适配器；须验证空目录并绕开不必要的共享引擎准备，不得悄悄去掉授权工具。三处未验之前仍按不可用处理。

- `cyf-rb-1123-d153`，Runtime `1242f91ea4a54785deeaffea3a09cd7ac9f6e453`，指定 worker 110.277 秒，817 项中 807 通过、10 跳过、0 失败；制品 SHA `ffb25fe6dbba439a2b5a0bfdb12dddb0714c4a86c9efd23423639ce532679277`。正式 runChat 入口在选共享 adapter 前分流：只从已领取原件执行，当前认证会话的工具目录必须 200 且明确无工具/技能，404 或非空均不开专属引擎。当前会话围栏也传到逐次请求准入。线程键保留逻辑配置摘要（含真实上游、权限、模型设置）；实际写入配置摘要仍单独保留。用真实 runFastChat/线程键/上下文检查配适配器与工具目录夹具验证首轮到普通 DELTA 续用原线程；无已准备 final 的计量恢复保持不确定，不借普通热引擎重跑。没有发外网模型请求、未注册能力、未安装；未知结果的只读恢复仍待接入，不把 fail-closed 当恢复成功。
- D153 责任核对：当前专属入口复用现有 `TypedInspectionProfileRuntime`；只有已配置 inputCarriers 及 materializer 才构造它，启用 `LOCAL_FILE` 的 profile 又被本版纯文本路线排除。**不能给所有在线设备注册此能力**，也不能删除既有文件能力来让测试通过。下一步用正式托管配置、实际 CLI 和隔离模拟上游验证一个可用组合，区分业务受理、逐调用覆盖和可报价三个结论。收件归档存续、设备回传 ACK、混合阶段和独立留出验收仍未完成。

- `cyf-rb-1123-d154`，Runtime `9d3fa7d6148a090e6238f2df151e7469e21bbb02`，指定 worker 109.553 秒失败：新联验在领取后复核原指纹时拒绝，尚未启动 CLI。测试直接传入含 `payload:undefined` 的内存对象；JSON 落盘会省略该字段，和原入站 JSON 报文的语义不同。保留失败，修正用例通过正式 `normalizeInboundMessage` 读取 JSON，不更改收件指纹或启动保护。

- `cyf-rb-1123-d154r`，Runtime `b753631aba8442955de3a3a089a7bd9c2454e0f0`，指定 worker 112.421 秒，818 项中 808 通过、10 跳过、0 失败；制品 SHA `e9462d971e6b3a323825b423e55ee6d1fc57ee6ff97a0a199cea4dd4b429ce57`。用既有托管授权解析器配置 DIRECT_TEXT，固定 CLI、bwrap 网络隔离、原 inbox、逐调用出口和 HTTPS 对端均实际运行。正式 JSON 收件后可执行首轮；本地 TLS 对端观察到一次 `/custom/responses`、原请求 PENDING 已落盘、临时密钥和采集控制字段未发给对端。回复与输入12/输出3的夹具报告分别写入各自记录；重启关闭为 SEALED_INCOMPLETE，不重跑。业务输入、工具目录、认证会话围栏、密钥、响应和发送确认均为测试条件，不是生产注册、真实计费用量或独立误差样本；未发布。未要求 LOCAL_FILE 设备改变权限。

- `cyf-rb-1123-d155`，Runtime `f1d9f8a8a8082979fcaa266f5c74b00b6ac4322d`，指定 worker 112.409 秒，808 通过、10 跳过、0 失败；SHA `6c159d91a97f97d0cee825de3bbc8864747376050f3ce9db67b05ea5ae278c9e`。初次独占采集时在原私有来源目录写一次最小归属绑定，落盘在 PLAN 之前，不复制提示词、回复或完整业务归档。通过原 inbox 的归档和去重清理实际退役测试数据；验证仅余去重标记时能重核、两者均过期后首次关闭及重复关闭均可、绑定篡改拒绝、无业务记录不能重开引擎。D154r 的实际 CLI 用例在本候选再次通过。没有实现 API 持久 ACK 或批准清理，未启用/部署。
- `cyf-rb-1123-d156`，API `286f4660870b8124769827b103e8610d0307861d`，指定worker 300.161秒，467项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `a5af1b4b40b96dc844b7abbe2a92be9f08b839cba80dbffc204652d47220ecc4`。300秒目标超出0.161秒，未触及600秒上限；Gradle实耗277.699秒、锁等待0秒、72项缓存复用，其余含编排及回传，不归因为锁等待或网络故障。D156a 验证通过，成员查询按原准入记录拒绝错绑；本批没有提供逐调用 HTTP ACK。
- `cyf-rb-1123-d156b`，API `1ff2de978c5e62fa36ac6e8230b1b9434dfad344`，指定worker 277.813秒，467项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c6d5dedbe71ce9e9602066c2575844e19d5c6f18aae8673243a0698414b9cd73`。原发送围栏已记但尚未收到业务派发ACK时拒绝；同一派发ACK后、尚无业务final时可取回原成员绑定。换代、换摘要、换capture均拒绝；认证主体是夹具，不是实际HTTP收件或成本回执。
- `cyf-rb-1123-d157r`，API `de5733dda8b805766e10022fae5312a50de71442`，指定worker 306.520秒，468项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `af5db7695ef4a6a9e334b52a07e277961bba511861fd37c7509abbe9fbece3d2`。超300秒目标6.520秒，低于600秒上限；Gradle 282.014秒，锁等待0秒，其余含编排和回传。D157r 修正 G1：Chat 和原生 Controller 共用 Agent API 内部收件契约。真实 MockMvc+MySQL 验证议事 PLAN 自报完整策略 409、同一合法 POST 重放及 GET receipts/records 回读；单条 receipt，相同证据摘要。此议事用例使用外层回滚事务、认证夹具，没有验证议事真实设备提交后断连或逐响应计价。
- 后续接收端核对：已有 `ChatUsageCostRecorder` 是 STARTED/TERMINAL 观测，不是逐调用 ACK；原生提交端的 `NativeCaptureAuthority` 依赖真实 workspace execution，不能借用其入口伪造议事执行。应沿 `withAuthenticatedDevice` 在事务内复验原派发、成员 captureId 及快照，再复用 Economy journal 与既有提交后结算边界；收件与样本资格分开。专项验证重复 POST、提交后断连 GET 同回执、换设备和缺 final 均不得重复计价或抬升完整性。

- `cyf-rb-1123-d157`，API `bdfa2608fd96ac87c55e1d5be5209f57bc7adab9`，指定 worker 50.535 秒失败。`validateLayering` 的 G1 拦截 Chat 引用另一个域 Agent 的 HTTP 实现类。原结果保留；不豁免 G1、不用全限定名绕开。修订为 Agent API 暴露内部 intake 契约；两个 Controller 各自渲染 HTTP，应答绑定、关联、持久化及提交后结算继续复用原 journal。未形成可发布制品。

- `cyf-rb-1123-d158`，Runtime `f8eaf23760f70ee74c2a75bda0e8549c26e93a00`，指定 worker 111.757 秒，808 通过、10 跳过、0 失败，产物 SHA `0d390919aa28081182f4c8e16acce4a12161d7d37bfe46e1d88012819d78b40a`。后台 usage lane 冷启动从私有源目录发现，运行中登记仅唤醒；沿原 V2 逐条投递，核对租户、客户端、agent、原绑定、封口、证据摘要和 ACK，不构造工作区命令。模拟服务端保留7份回执、首 POST 丢响应、同 receipt GET 后完成，重启移交无重复 POST，错客户端不确认。测试对端为内存夹具，不是实际 MySQL 提交后断网。
- `cyf-rb-1123-d159`，Runtime `78103d8791afc71b6ab37736ec753c5b6565e1f7`，指定 worker 112.719 秒，808 通过、10 跳过、0 失败，产物 SHA `97c01d691d76b2bf04f3c6df5278d3ebb7077e4a49c8d87c41957e9c2864c6db`。回读发现真实议事此前只写 producer-stopped 水位，不能凭此投递。改为在原 child/egress 停止及排空围栏内落最终清单；固定 CLI 隔离环回实际用例在业务返回后、任何恢复前直接读到原 turn/dispatch 封口。独立投递/移交只读验封；已有 ACK 但封口缺失时不能补造或放行。按来源分别报告本地封口、服务端回执、覆盖率，ACKNOWLEDGED 与 INCOMPLETE 可同时成立。
- `cyf-rb-1123-d160`，Runtime `2c601dffddfd120cc60b8a91c42b28c5712c316d`，指定 worker 111.416 秒，809 通过、10 跳过、0 失败；包 SHA `4140bd478b55f8b21eea6779fab3d50bf8b84757f121a1b872cbd61b879c77e6`，未安装。议事本地验封不消耗网络尝试的 3 秒；POST 与不确定后同 receipt GET 共用 8 次和网络时间预算。单调时钟夹具分别推进本地时间、失败传输、成功传输，验证扣减；不是大目录实测。本地全量复核成本仍存在，不能据此承诺吞吐或 P95。
- `cyf-rb-1123-d161`，API `71eb8b48224ce25eca95d8e40540378bba56b707`，指定worker 251.938秒，469项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c8c34f8f3b268b3cc78f0a57f61c4b4007c56d4ecac1e8a522ed7a11d30607da`。议事使用真实临时设备会话、已提交的原派发/SENT/归属和成员、无工作区执行。Runtime 通过正式议事收件与投递路径 POST 七份证据；RESPONSE 已提交后关闭环回 HTTP，不返回字节，独立 GET 原 receipt；重启投递对象后复核无需再 POST。MySQL 最终七份回执、一个 attempt、一个 revision，缺用量为 PENDING_USAGE、成本 NULL，覆盖 INCOMPLETE。替换执行者拒绝404，撤销安装拒绝401。派发为隔离库固定输入，模型响应为夹具；不是生产端到端或真实报价样本。
- `cyf-rb-1123-d162`，API `6d80f0623f95ba8388a8c18d1df4318905fd1186`，指定worker 268.280秒，470项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `ecce619de0e84465cf2b2c006a7335aa73d5d4fe69a174ab240a5aa331777866`。固定 Runtime 0a8dec824e7566788a41e42a498fbcce411dc4d6。RESPONSE 已提交但未应答时同安装、同主机、同 Runtime 实例签发 generation 2；旧会话 GET 及交接 POST 均401，合法新会话读原 receipt、读 record、重放原 POST 均返回业务404。服务器5份回执、原响应仅1个修订；设备只确认前4条，原响应及封口保留，移交 PENDING / INCOMPLETE。证明安全拒绝，不证明换代后可补传。
- `cyf-rb-1123-d167r`，API `1ff6f3b413ff6874668279a98ca2a0a1ddf2c124`，指定worker 274.951秒，470项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `ea329a3ffed44c0f70ec3612c747409424d6cdb121d7d254f432ded4de677735`。两次108人窗口各首批107份成功报价：原快照4794563字节，其中重复依据4693786字节，仅一个44281字节的不同依据；40人混合配置246261字节，两组不同依据11178字节，重复212382字节。重放、混合候选与后段回滚保持；两次30请求批量HTTP热P95分别414.765/336.195ms。Runtime D166对真实Java/MySQL的7项跨端专项通过。无生产格式切换，不以逻辑重复量当实得磁盘或延迟收益。
- `cyf-rb-1123-d163`，Runtime `4acb19da75a628ed5548f13882fc369584b2a0ef`，指定 worker 111.574 秒；809 项通过、10 跳过、0 失败。包 SHA `b29a6c4241e9f9b3c026014b2ef6bc40207b52fdfb7c57a54e5516dd3c53e7db`，未安装。只对实际 URL、请求标识匹配且未重定向的 401/404 作单来源退避；5 秒起，连续拒绝翻倍，上限 300 秒。活动提示不提前唤醒该来源，交接仍立即复核；拒绝只标 ACCESS_UNCONFIRMED，不推断换代。固定时钟及已封原件测到达上限和无提前发送，非实时时延或容量测量。D162 的跨端回执绑定 D162 Runtime；D163 未重跑 Java 联验。
- D164 首次未进入测试：远程准备漏传 controller，无法写入该批任务清单。保留准备失败记录；D164r 补齐固定 controller 后执行，未放宽身份或文件校验。`cyf-rb-1123-d164r` 基线 Runtime `e65229604a4448bf15a3b35e0a74ff82fe0b729f`。指定 worker ext4，同一夹具生成 128 / 32 / 8×1 请求的 10 个独立来源，大来源先排队；本地真实写入、验封、回执落盘和移交。传输和正常回执为内存夹具，调度虚拟时钟只跳过等待，I/O 用真实单调时钟。544 条全部确认、不重复；不产生费用样本。128 请求目录 646 个直接条目（含目录）、约 2.52 MiB 分配块，不包含 ACK；一次完整验封 9 个热读观测为 99.27–114.29 ms。不是任意大目录上限。
- D165、D165r：Runtime 仅在**同一轮**复用验封时得到的回执比对字段，已有 ACK 仍读原文件核对，待发记录仍须读取原件、复核摘要；不跨轮缓存封口、正文或回执。D165r 增加证据在验封和投递枚举间消失时的拒绝，以及互换两份真实 ACK 的反例。`cyf-rb-1123-d165r` Runtime `439e0edd4dbd6d2e807fc675aef76c2058a46759`，112.533 秒，809 通过 / 10 跳过 / 0 失败，产物 SHA `3f5fadd8a8751c56e6e07037d6768870946e112456db4c56d3d33e99f3c59ea2`；未安装。
- A/B 各三轮固定语料，每轮使用全新目录：实际活动投递中位 11.573→9.757 秒；回执齐全后的移交复核中位 409.28→320.25 ms。两版都是 69 轮，小来源最晚第 6 轮开始、第 13 轮发完；最大来源第 69 轮完成。三轮虚拟等待均为 240 秒，**不是实际等待或端到端时延**；每批继续限制 8 次和 3 秒网络时间。仍需处理速度/内存权衡：两次 `/usr/bin/time` 整个 Node 进程峰值基线 116712 / 119712 KiB，新版 151452 / 152220 KiB；不能用活动时间缩短声称无额外资源成本。后续先测更紧凑的比对状态，保持逐来源校验和停机完整复核，再考虑调度；不因本批启用生产能力。原始数据在任务证据 `cyf-rb-1123-d164r`、`cyf-rb-1123-d165r-capacity` 的 `result.json`、`repeat-{2,3}.json/.log`。
- D166：Runtime `ecb593411f01e95762d574730c9bc74d21d565d4`，验封索引每项的三个摘要以96字节二进制值保存（不含键、Map和进程开销）；授权、原件读取、ACK核对和清理条件不变。指定worker 111.995秒，819项中809通过、10跳过、0失败，未发布。与D165r同一专项三轮每轮投递544条、虚拟等待240秒；活动中位9.921秒、移交中位322.73ms；三轮整进程峰值126212/126124/144112 KiB。观测峰值较低但耗时未优于D165r，不外推为生产上限。
- D167：原始候选 `55736e316a4edd2d2f09dc8f0fe35c61e7f8a5fc`，187.122秒失败。MySQL提取子JSON时会重序列化，不能把其长度视为LONGTEXT原始嵌套片段长度。修订探针只在专项测试读取范围内的已提交原始UTF-8，用解析器字节偏移圈定唯一 preparation 对象，按原件分组，仅记录汇总，不输出私人特征或报价原文。失败批次不重标。
- D168 / D169 读端先行，均保留 **FAIL**。D168 `a44d557133189024f9732572e018fd6f432bcdbd`，83.007秒：SQL视图将ascii_bin摘要列与UTF-8 JSON提取值比较，MySQL拒绝创建。D169 `6294d8f318339cb70c81445f3aa41d0a0fef5f28`，125.673秒：排序规则已修，六组外作用域依据均不应匹配时，仍返回了原始**摘要信封**而非NULL，未读出外主体依据，但回执语义不成立。后续改为精确二进制前缀+schema分流，不使用带ESCAPE的LIKE识别报价类型。两批均未产生正式交付或上线。
- `cyf-rb-1123-d169r`，API `4a87688bccca6fba53bb575646c44f8775a12d57`，303.922秒（Gradle 284.078秒、构建锁等待0秒，其余约19.8秒；超过300秒目标，未超过600秒上限），分层与 fresh JAR `1d2af434f53ce1f37d2f8f367f80ee1f388a0c8067f98baa07f825501bca1680`。498项中471通过，0错误/失败；27项（独立Economy锁款24、钱包HTTP 3）因未提供其专用MySQL环境而**跳过，不计通过**。Agent自有隔离MySQL实测紧凑引用按六维作用域读取、完整文本相等、缺失及损坏时不返回摘要信封；紧凑夹具经过正式承办确认、样本投影、历史报价、校准冻结和重放。生产未迁移或切写。D170候选在指定worker另启独立临时MySQL补验跳过的两组，同时验证真实批量写入、整批回滚与读写开销。
- `cyf-rb-1123-d170r`，API `a8cb9fb0e134868e0e85394c6bb0178b87ec76a2`，指定worker 341.802秒，498项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `fde65f58b1c8a8c7b8cbd5a572f45205fe6e2a49309da5360107d4c899184629`。Gradle 293.714秒（锁等待0）；专属MySQL准备、启停和回传等计入后341.802秒，未达300秒目标、在600秒内。上一批跳过的24项锁款与3项钱包HTTP均实际通过。批内重复依据按原始编码相等分组，同事务新插、禁止更新/删除，共享依据和候选后段失败一并回滚。107报价:4794563→107839字节（63558独立信封+44281原件），40报价两组:246261→36519字节。两次30请求108人热P95 89.217/78.614ms，重放7.112/8.315ms；单选45.906/46.087ms。相邻D169r旧写入的批量P95 388.032/724.854ms、单选48.196/35.424ms；比较限同夹具，不代表生产或外网。窗口内120次报价INSERT不包括共享原件的插入，不以此宣称SQL总数减少；字节只含快照文本。历史大分页查询代价、盲标及整事项留出仍待独立验收。
- `cyf-rb-1123-d171r`，API `e617a67235de05900f08ed96f527c0f570e01c67`，指定worker 358.170秒，501项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `150c410cc72148d7d192712b1eb595af3a520f55a5c2f929acfbb9ed3124a740`。前次D171（e9523aa5d36f9cf29244573b1be23a78c548091b）262.082秒失败：误把所有SELECT都计作分页，30次请求观察到60条，未放宽为60。D171r用真实mapper首屏计数绑定digest，另30条无表SELECT独立报告。257条合成READY，两种写法分别预热后遍历5次，20个满页：内嵌/共享单页P95 80.455/43.833ms，整组读取中位306.100/173.427ms。各30条分页SQL、返回1285行，检查2570/3855行；共享每项增加一次主键点查，未出现逐样本二次SQL。中段游标样本主键range，报价及共享原件eq_ref；缺整条报价不再因内连接消失，中页明确失败。默认关闭新引用写入；从开切至关，原引用仍锁款、原价重放，新批内嵌不新增依据。未模拟生产样本/外网，未部署。单次超过300秒目标，未超600秒。
- `cyf-rb-1123-d175`，API `5552e33d7ddf0b12cc6f40d20c2485e7e5317549`，指定worker 363.769秒，502项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `8e63c8d1e2b6ccf86f4562dc24e600a1f05c1eaf620484a1f413c9da591107c6`。总时长高于300秒目标，未超过600秒；构建回执wallSeconds=329.398。签名HTTP/隔离MySQL：暂停的新点将未锁款或创建授权，原点将仍可重放并取消释放；报价原回执可读、改意图同键仍冲突，新键不新增批次或编码；推荐拒绝且不增加编码，外属主仍404；初始动作GET和原决定可读，暂停新PUT不增加准备/回执行，设备只收到原先一次预热。换代负例保留原件、四份ACK、单账本修订及严格请求轨迹；非换代用例仍测试真实断开的HTTP连接。正式通用assign与点将共用新受理分支，但本批新增签名HTTP拒绝用例覆盖的是点将，未单独验证通用assign的暂停响应。没有生产开关或全节点排空证据。
- `cyf-rb-1123-d176`，API `40d637557d327409d7e945251865063535858e5b`，指定worker 321.284秒，503项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `312bba0e23f248c68f7106c7187563f90b690a76e50b8e8ecbde04b8a11cf6b6`。签名 HTTP 对通用 /assign 独立取证：真实 Spring 启动配置得出暂停策略，未认证401、新键503/原信封且no-store，无新增授权或扣款；开放后得到 grantId，暂停期间原请求精确重放，同键改初始操作409，新键仍503。真实数据库最终仅一份授权、一份bootstrap、一笔锁款。没有对运行中生产API切换开关。超过300秒目标，未超过600秒上限。
- D179（§7.1，未安装）：以 D178 对端相同 Runtime commit `6d152d8697c82b93f542e9e5cdbc30b5198db034` / tree `568e897569b482e782fba2bb953c160904241d67`，在指定 worker 按原入口 plan-only 后构建、回传验 SHA。112.410 秒（源码准备另计 21.990 秒），819 项中 809 通过、10 跳过、无失败。portable 包 573742 字节，SHA-256 `e58c644e175086671a81884fed9020ec360d7ca9f6fc0711a3292cfebb4ab911`；其清单 SHA-256 `9612f4a154c77ddbed127653dbdfce76d93079cf95d5c7c9ef35a72123695101`。这是代码包，不包含宿主 Node、依赖、凭据或激活许可。
- D180（§7.1，隔离启动实验）：`ops/orchestration/tests/runtime_forward_start_probe.py` 固定上列两份摘要。在 worker 普通磁盘解包，以真正的 systemd manager 分别新建六个独立临时单元：缺许可跳过；许可及全包一致启动；保留原许可但替换入口字节、改变可执行位、将程序根替换为符号链接，三次均由控制面 ExecStartPre 拒绝，主命令均未执行；恢复同一候选后可启动。主命令仅记录进入，不启动业务。该实验验证的是每次新 start 的准入先于程序入口，不是对生产 unit、完整依赖、原子切换或主机重启的验证。仅有许可文件不足以防旧版被重新激活。
- D181/r（§7.1，只读控制面，未接生产启动）：`ops/orchestration/runtime_start_admission.py` 接收**独立**许可来源的 commit/tree、代码包 SHA 与宿主安装清单 SHA，对原 `current.json`、unified 实例、forward-only、安装状态和实体目录核对，再复核完整宿主树：无多余/缺项、类型/模式/归属、文件字节和内部链接。许可签发、发布锁以及验证到 exec 期间的路径稳定由安装控制面负责，不由推荐/钱包负责。指定 worker 用 D179 原包、真实 Node（126879696 字节）和一个内部链接组成165项宿主夹具；D181r 定向测试通过，改写 Node、链接改到外部、释放祖先目录写权或换 tree 均拒绝，前修放行。首次校验 0.117 秒（刚生成清单，非冷盘），不能推定 7815 项现服程序的启动时延。
- **实地发现，不能安装该门禁**：只读核对现服清单 7127 文件、686 目录、2 个内部链接；`/home/isp/apps` 为 isp 所有且属主可写，子程序虽是 root 所有，路径祖先并非 root 独占。D181r 因而默认拒绝这一路径；只校验内容后再按原绝对路径执行存在替换窗口。不得通过放宽校验或现场改共享目录权限解锁。下一步先在隔离实例验证“从受保护的宿主目录固定同一程序视图供校验和执行”或者等效的受控路径约束，绑定原安装锁、持久许可、原 validate 与业务启动；再做同一待投递修订的跨端演练。当前未改主机权限、目录或服务。
- D182/r（§7.1，启动视图试验，未接入生产）：现服 host 配置除了程序还以同一实例绝对路径引用三名 Agent 的 manifest/state，故不能简单全树只读或改启动路径。控制面 `ops/orchestration/runtime_program_view.py` 仅供受控私有挂载命名空间使用；以独立绑定的 dev/inode 打开实例目录，保留 FD，将其递归绑定到仅本进程树可见、root 控制的磁盘骨架，保留实例原绝对路径与状态写入。worker（D179包+Node，165项夹具）先拒错误 inode，再准入正确候选；外层进程在准入后移走实例、以空目录占用其原名，内层仍通过完整清单验证，按相同绝对路径写入原状态并实际运行原 `validate.sh` 和 Node。该不完整宿主夹具在缺少 `@imagemagick/magick-wasm` 时必须拒绝；首轮断言误期望领域错误码，保留 FAIL，D182r 断言实际 ENOENT 和具体依赖路径，1 项集成用例通过。不是完整 validate 成功或业务启动；未挂载生产目录。
- **仍有落地约束**：只保护实例，不为服务恢复整个 `/home/isp/apps` 的可见性；启用前须逐一核对确实依赖的同级路径、目标机挂载能力及载体凭据/状态权限。单独的 ExecStartPre 进程不能把本实验的私有视图传给后续独立 ExecStart；须让验证和最终 exec 继承同一受控进程视图，并接入原安装锁下的持久许可。不能因实验通过改动现服权限、绕过原验证或跳过完整宿主正向用例。
- D183（§7.1，隔离许可签发与读取）：控制面 `ops/orchestration/runtime_activation_pin.py` 复用原 release lock 的打开描述符，不另建业务锁；独立 root 目录原子替换并 fsync 许可及父目录。缺许可不放行，前修须先按上一代 CAS 持久化 DENIED，复核实例完整安装清单、代码包/commit/tree 与当前回执后才签发新代 ALLOWED，绑定实例 dev/inode。worker 以同结构的私有锁和真实 D179 代码包测试：并发持锁者不能写、错误 tree 保持禁止、过期代不能覆盖新代、持锁期间新解释器可读而不死锁、撤销后新读者拒绝。同一启动夹具由新进程从持久许可取得绑定，不由测试命令行传入候选摘要；在受保护视图按原路径复核并运行原校验，原安装不完整仍拒。D183-integrated 用例1/1通过（1.315秒）。本次未使用真实主机锁/安装器；撤销不杀在途进程，仍须原 stop/drain 同步，不能用读许可替代事务接管或称已验证掉电。
- 本机仅核对路径类别：当前服务进程环境中引用同级 `/home/isp/apps` 的是 PATH 的 `nodejs` 和 `node`；现服显式启动 Node 在实例内，不能据此推断所有派生工具均不查 PATH。指定 worker 已有 Node 与按 lock 摘要区分的 JS 缓存，但 D179 portable 包不含完整宿主 Python/浏览器/沙箱映像。完整宿主正向启动仍须独立提供/准备合规的目标机依赖和配置，不能降低 validate 检查来变绿。
- D184/r（§7.1，独立宿主正向启动，未发布）：`runtime_program_view.activate_unified` 在一个私有进程视图读取独立许可、核对实例及完整宿主清单，运行原 `validate.sh --root … --config …`，再次确认同代许可再 exec 固定实例 Node 的 `agent-runtime.mjs run`。保持进程 PID 和绝对路径，不新建守护进程、不从候选代码签发许可。实验入口 `ops/orchestration/tests/runtime_full_activation_probe.py` 只接受全新 worker 磁盘目录、已准备的依赖、D179包及其固定源码；真实业务 API 与凭据均非输入。
- worker 输入：D179 portable 原包；原 lock 对应 JS 缓存、Node 24.22.1、项目固定 Python 3.11.13（上游下载90秒超时，改用项目镜像，SHA `b3d07471abdf1b3d2867dd44f095c891fb072bab5667b9322355546f9f9c5dda`）、原工具链构建/冻结/文档健康探测；Chromium/Playwright 采用原项目固定版本。原浏览器准备在公开字体下载超时后失败，保留该失败；仅复用与项目公示 SHA 完全相同的字体和许可文件（不传生产程序、配置或状态），复核浏览器版本。worker 缺少浏览器所需 ELF 库，只下载/解包 26 个系统依赖（包 SHA 清单摘要 `26bbd5480b44c2b709668f06318761ecf8cdb0da10e1a96b827727dc85830a13`），仅在私有命名空间只读叠加，不安装主机软件。原程序生成并核对1956个沙箱文件、完整安装清单7726项。首轮测试错误地从没有测试依赖的干净源码运行身份夹具而失败；改为核对同一固定源码的 D179 原测试工作区再执行，不改候选程序。
- D184-restart：从空私有单实例开始，原锁持有至启动结束；两次新进程均用同一持久许可和完整清单 `8b014ec9b90850da016b239084b38cf3ad6e81a50725487708ea5fc4c2b02560`，在独立网络命名空间由真实原校验通过后 exec。实测两次 writer owner 的 PID 都是候选 Node 进程、两次 instanceId 不同；两次 SIGTERM 均成功释放自有 writer 锁并正常退出。启动到取得写入权 4.771/4.666 秒，含完整清单及原 validate，**是同机热盘两个观测，不是冷启动 P95，也不是推荐耗时**。此证据关闭独立宿主启动正向用例，不证明真实外部通道就绪、整机重启或三端切换。下一步聚焦既有安装事务与同一未 ACK 修订的 API/Web/Runtime 恢复，不以再跑独立启动代替；§6 真实盲评/整事项留出仍单列。
- `cyf-rb-1123-d185`，固定 API `80c5fe2b59ee7ae69ea94f38df18faf4a651ad8d`、控制面 `80d9ef09a0165a38ad22df2fe6bb9cc393ba8f19`。扩展同一 `pendingDiscussionSurvivesWebFailureAndPeerRestart` 用例（38.960秒通过）：隔离 MySQL 已提交 RESPONSE、老进程未写 ACK → 同一待发期间 W07 原包安装失败/恢复/补装 → 在私有锁内持久 DENIED、执行 SHA 锁定的修订后历史 Runtime 停止/备份之后事务段，前代移动后、候选改名前真实 ENOENT → 未启动/恢复 donor，保留失败回执及待发原字节 → 将真实完整候选前修至固定路径，核对7726项宿主清单、签发同代许可及原 validate 后，由已安装 Node 和已安装模块读取同一原件，经 loopback 向同一真实接收事务重投。最终7份本地 ACK/7份入账回执、1个 attempt、1份 revision、费用 NULL；同键同请求字节且没有重跑模型。失败前代为夹具；前修是测试编排，不是新版本生产安装器；测试父进程提供仍有效的原签名会话，不是已轮换会话接管。详设 §7.1 已消除“网络必须恰好投递一次”的歧义，明确原会话排空与换代后待传的差别，不扩大授权。
- `cyf-rb-1123-d186`，API `08ece9ce58d983154db22ff97f9ff53e6fdeac97`，指定worker 403.097秒，504项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `0645591ab6a0c0fa76aa747467fc44863d9d355958ae31b8b2290d3572101bc5`。先报价事务、后议事结果；同一待发窗口的 Web/Runtime 前修用例（32.518秒）及上一批超时的用例（26.800秒）均通过，未放宽断言或超时。未达到300秒软目标，未超过600秒硬限；仅说明本候选在该夹具上通过，不证明生产排空、实际 API 安装、推荐准确率或外网冷延迟。
- `cyf-rb-1123-d187`，Runtime `1f5242f4919e1ae3fd271262c2e03373c2d80f68`，指定 worker 113.790秒，819项中809通过、10跳过、无失败；制品 SHA `22dbd1cf301658336f397900fe8905c5f45f4d5edc4e4d859f1eedbb311c0142`。实现按单个原派发核对本地持久回执：复用原归属、封存、修订和账本回执校验，不获取会话、不发请求、不创建或修复 ACK。缺回执返回未排空，缺一份时仍检查其余回执；错租户、错配回执或封存损坏不可确认。沿用 inbox 的短期互斥锁，不代表文件系统完全无 I/O。独立 Runtime 回归，不是完整服务/三端新候选联验；Java peer 里恢复前后新增的断言未在本批执行。下一步用原受控入口按准确主体汇总结果；受理暂停、原 writer 身份、全节点覆盖和不再有新原件须分别证明。本批未安装。
- `cyf-rb-1123-d188`，Runtime `0712448010f774f9cdd0413b67bfda8dd3a7e2a3`，指定 worker 112.714 秒，819项中809通过、10跳过，无失败；包 SHA `f43638b07dff3695c44b7a1ac2849db9059265b227b356e2378f9af0982a1974`。既有 Runtime CLI 增加 `inspect-discussion-receipts --config <现用host.json> --subject <完整subjectKey>`：沿既有主体配置定位 inbox，逐来源复用 D187，输出总数/确认/待确认/无法核实，不创建会话、不读提供商环境；实际 CLI 子进程验证未初始化主体失败且不建目录、空目录与一待传均返回2、一确认返回0、两来源一确认一待传返回2。只检查本次扫描可见来源，不证明未落盘来源不存在；没有议事源的主体可另凭完整受理/派发清单核实确无在途，不能将空扫描自动当作通过或笼统禁止无业务主体发布。未安装；与三端整批故障演练、全部受理节点覆盖、原会话有效且不再新增来源仍须分别验证。
- `cyf-rb-1123-d189`，API `60ab77cb04bc0f853c630e747286850d8fb1d61e`，指定worker 374.416秒，504项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `a457ed65a66957c6e4cd7c7030395bb3ef58e6b66e2d8639ee55c9572d76baee`。联合故障窗口36.526秒通过：API 监听关闭、LOCAL 前修失败且不能回到旧包；尚未允许重试时 TCP 连接被拒、原件逐字节未变、5回执/1 attempt/1 revision。安装器成功前修后同址恢复，经 Web 与 Runtime 前修后按原会话投递同一字节并确认，账本未重复。API 包与启停脚本仍为安装夹具，真实 Spring 鉴权/业务接收器经 MVC 及 MySQL；不是 Boot JAR 换装验证。未到300秒目标，未超600秒硬限。
- D190 准备：D188 原包在全新私有完整宿主中两次实际启动取得不同实例 writer 并正常释放（4.612/4.679秒，非冷盘性能验收）；7726项安装清单 SHA `05877e1f8a64962b7ab13e784a93a4bedc6237ce722dd6c051087c95d076fa11`。测试前修入口已绑定该清单、D188源码/包及匹配测试对端；更新 pin 不是新的三端联验通过。另发现交付缺口：以 D189 实际 plan 调用原 LOCAL 制包校验函数，9 个显式 Gradle 夹具参数均被现有公开参数语法拒绝（EVIDENCE_INVALID）；不是程序构建失败、也非已尝试导出包。不得改写执行参数、删除测试、伪造制包或放开任意 -P；下一步由制包证据层处理受限、可核实的测试输入，保留未知/凭据参数拒绝并用真实包验证。
- D190 制包修正：控制面 `a85f53c0ecfa292d65508ec58aec0784eac9459f`。仅当 pre-build `inputs.json` 随证据留存且摘要与调用、各测试均相符，批次/版本/源码及分隔符后的整条原始有序命令与制包输入一致时，才允许9个具名测试属性；校验值域、固定工具/夹具路径、兄弟源码位置和重复项。命令不重写、不执行，通用 `-P`、凭据和无关路径仍拒绝；夹具本身及事务授权仍由原责任层核实。48项制包器单测通过。已 plan-only 并启动固定 API `60ab77cb04bc0f853c630e747286850d8fb1d61e`、D188 Runtime、W07 Web 的 `--package` 实跑；此前 D189 没打包，不能当作本批结果。
- `cyf-rb-1123-d190` **FAIL**，284.283秒，364项中1失败、0错误/跳过。未进入制包，无交付包；不能用此前候选 JAR 或单测替代。与D185相同的 `sameDeviceDiscussionFinalStillDoesNotProveMeteredUsage` 在 `verifyDiscussionInbox` 等待 Node 子进程20秒未退出；D186的两个重套件顺序约束仍在，这次并未与 Chat 套件同时运行。该失败无业务结果断言、无足够证据归因到 CPU、编码器或制包。D191 在原20秒边界内记录导入、inbox、二进制核验、议事和持久化的固定标签/时钟；独立诊断不等于完整联合回归。另准备真实 Boot JAR 隔离测试：仅在指定固定制包结果及独立网络/挂载命名空间运行，在 Spring 装载指定缺失配置处验证真正 JVM 失败及前修保留。D190 无包，尚不能对此项报通过。
- `cyf-rb-1123-d191`，API `405c9ed8b20278094020fd1668932707a3960c41`，指定worker 75.848秒，97项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `3fe622cf865dca5288ae911119fa146e0e5452b81dc1086756d4490fb280eca2`。原20秒上限未变；独立用例子进程相对时钟：导入282、inbox 408、二进制核验结束3090、议事3139、落盘3140毫秒。这次没有复现超时，不能归因为二进制核验或视作修复。下一批按原全套负载保留相同诊断。
- `cyf-rb-1123-d192` **交付失败：回传超时**，600.108秒停止，不登记构建交付通过。固定 API D191、Runtime D188、Web W07、控制面 `edbf0dbf224b6c0a1ec3c7901d8c21244d962f44`。worker 原始 XML 504 项通过，无失败/错误/跳过，三端待确认修订用例33.809秒。两次议事子进程至落盘13.907/0.876秒；观察到第一次从 inbox 到完成二进制核验13.443秒，不等于已定位过去超时。worker 正常制包252385280字节，包 SHA `6d4dd14554aeb0041f74c7055a4ae578c2389e8ed299c580483015888312bbff`。独立取回原 result，隔离网络/挂载和磁盘目录内用其精确绑定的原包、真实 JVM 启动，Spring 因指定配置缺失失败；在原安装事务内确认候选摘要、只启动一次且未恢复旧 reader，1项4.822秒通过。非生产健康启动或全节点排空。
- D192 失败点为外层归档 rsync 耗尽剩余250.850秒，控制机未收完整包。本任务测试驱动从无包诊断沿用了禁用 `transfer_basis` 的覆写；原编排器本有只读字节基底，基底不是测试/制品凭据。下一次先移除该覆写、验证实际可用基底和同类归档传输耗时，再决定是否发起新批；保留失败记录，不延长本批，不把 worker 单项成功计作交付。推荐独立盲评及真实冷网关、预算整事项留出仍各自未验收。
- `cyf-rb-1123-d193` **已制包并完成回传，未发布**。先独立取 D192 原归档测传输：既有只读基底重建、核整包 SHA/字节数及原 result，41.127秒；不改写 D192 超时。移除任务驱动的基底禁用覆写，重用原编排器；用新夹具、同一 API D191 / Runtime D188 / Web W07 / D192 控制面重新 plan-only 和完整执行。413.584秒（含回传），低于600秒上限，仍高于300秒目标。504项JUnit全部通过，三端待确认修订故障用例38.516秒。控制机验证归档及包内五个成员、原JAR/回执/命令及夹具证据，包 SHA `1c11c1617555757eb4c2c1a0c96c232bc95c1232bfdcdc95afeba0145b46216f`（252385280字节），JAR `112ebe97c3396c61921f563c1d55e422e640baf7017ea01f3cc120084ae0f603`。262481920字节外层归档中匹配248953752字节、新传13528168字节。以控制机收到的 result 摘要绑定同一 worker 包，实际 JVM 配置失败/前修保持测试1项4.751秒通过；不代表健康启动、全部节点停收或原会话排空。后续仅复用经验证的同包做隔离健康启动/恢复验证，不因安装验收重构建。推荐与预算效果仍按§6.1独立验收；无获授权的盲标、整事项真值或冷网关测量时不能启用等级或以夹具报误差达标。
- D194–D196r（§7.1，隔离启动，未发布）：直接从 D193 已核 SHA 的包提取并重验同一 Boot JAR，未重构建。在指定 worker 的独立 PID/网络/文件视图中只挂只读程序与批次磁盘，无主机配置、现用数据库、密钥或外网路由；使用同一原始 API 入口、暂停新受理配置及测试专用租户。D194 缺租户配置、D194r 缺 Redis，均未启动成功。D195 接通真实私有 MySQL 和 Redis 后，Spring 已启动但根健康实际 HTTP 503 / `status.code=DOWN`（LDAP、Rabbit、ES 未接通），不能用启动日志代替放行。D196 首次补依赖因 Erlang 的原生绝对路径不在私有文件视图而失败；D196r 只在该视图提供正确路径，LDAP、RabbitMQ、Redis、MySQL 均使用独立真实进程，依赖包仅验摘要并解压，无主机安装。沿生产既有 `management.health.elasticsearch.enabled=false`，此检查不证明 ES 检索健康。固定包 `1c11c161…` 的真实 `JiaApplication` 启动18.975秒，从启动 JVM 到收到根健康 UP 19.86秒；探针按原发布合同读取 HTTP 成功和顶层 `status.code`，不取任意子项。启动日志 SHA `b389f59f616969f54cc43b94eb69e239ca3c06ec89ee66d8b5c467ab6e5ce5cf`。空业务库出现微信缓存预热 SQL 告警，说明 UP 不等于各模块资料齐备。下一步在同一原安装事务、已失败记录与独立持久数据库下验证同包前修健康和已有授权的业务收尾，不能把单独的失败验收与本次独立启动拼成该证明；全节点停收/排空和效果验收仍未通过。
- D197/D198（§7.1，安装历史连续，未发布）：控制面 `a920a9e4ccef98f24fdf04e994bec2cd53d3f6a3` 的 `test_fixed_api_repair_reaches_real_health_after_failure`，同一真实 D193 包、原 LOCAL 安装器及私有持久目录；数据库、Redis、LDAP 和 RabbitMQ 跨两次安装保持同一批进程。第一次 Spring 缺少指定配置，安装器保留候选并写 failed / forward_only_candidate_retained，监听确实拒绝连接。第二次只修正测试生命周期启动配置并重试同一安装器；真实 JVM 从该安装目标启动，生命周期的健康判断和测试独立 HTTP 检查均读取根健康；HTTP 200/UP，记录变 installed。比对前后 source、binding、receipt、candidate 和 previous 摘要均未变，JAR 复核通过，两次启动均为候选。D197 初跑无失败记录，诊断版定位私有文件视图缺少 awk 的 alternatives 目标；D198 仅补只读 awk 视图，保留安装器原准入，1项33.763秒通过，无重构建、主机安装或生产操作。未在该库里预置待确认的真实业务修订。下一步用相同安装链和真实 API 接收端，在停机前建立合法派发/会话、保留待 ACK 原件，前修后以**原仍有效授权**同键重投，核对账本唯一性；不能用另一次 MockMvc/MySQL 测试代替。现有联合用例对 AccountSecurityService 使用替身并直接调用 auth.issue，不能照搬成真实服务签发证明。
- D199–D200r（§7.1，真实原授权，未发布）：D193 同包在隔离 API 与真实 MySQL 中从测试自有 PENDING 安装、身份绑定、ACTIVE 账户起步；只预置一次登记所需的摘要，不预写安装授权或 session verifier。真实 HTTP enroll=200，同一 enrollment 再用=403，签发 session=200、generation=1。D199 首次夹具 SQL 误在列注释中间截断，建表不全，健康虽 UP，enroll 返回500；修正源语句边界后才通过。D200 控制面 `0c97a3d49edb83a3eeaf9a5ff94248d81d03f173`：原会话先于故障实际签发，测试设备的主体/实例不变；credential 只经内存/私有管道提供给验收进程，不从数据库读取明文、不写入产物。旧 API 进程确实退出，数据库不更换，然后沿 D198 原事务执行启动失败、同包前修、真实根健康。D200 初跑错代401，但正常代握手404；隔离配置未启用正式 WS 路由，不能算认证成功。D200r 仅补与生产一致的 `jia.chat.service.websocket.enable=true`，未改产品或权限。修复后用原凭据冒用 generation=2 返回401及 `AGENT_RUNTIME_UNAUTHENTICATED`，原 generation=1 获101并核对 WebSocket 握手摘要，全程无再次签发。1项35.135秒通过；该耗时是故障及恢复用例而非启动或推荐延迟。初始 API 日志不含本次三项明文凭据。此证据仅说明真实 API 恢复后可继续认证仍有效的设备，**不证明议事派发、用量原件及账本已恢复**。下一步在同批持久库和同一故障窗口加入原 dispatch/context/capture 绑定、真实已提交未ACK修订；用原授权同键重投核对账本与ACK，而不是用通道握手代替业务验收。
- D201 对照§4.2.4、§7.1：固定 D193 真实 API、原 Runtime 设备与私有 MySQL 首次同窗口试验，原会话签发成功，但 PLAN 返回 500/E999，按原键查回执 404，**未到 RESPONSE**。私有环境未开启 Task 调度，Agent 投影事务直接取不存在的 ScheduleService。账本没有确认，错误却没有按持久化失败合同返回 503。D201r 在固定租户节点启用真实任务注册服务后，启动阶段缺 `task_cron_schedule` 表，未达健康；不是再次观察到原500，也不是生产配置结论。两次失败保留，不把 D193 的504项测试移作本窗口的证据。
- D202 修订（API `dd7cee0f5352db75a1a2595acb8dd32304d73196`）：只在 Agent 投影注册处把缺调度服务转换为原接收层可识别的存储异常。鉴权、原事务、Task 调度、Economy 账本与 Runtime 重投职责均不变；不跳过任务登记、不发假 ACK。原 MySQL 用例新增缺依赖时 capture、record、receipt 均无残留、恢复依赖后重试同一提交的断言。分开验证：① 新候选定向 MySQL、必要回归、分层和 fresh 包；② 旧 D193 包补齐隔离启动前置后验证同一 RESPONSE 故障窗口；③ 另用新包验证真实 HTTP 503 和重试。不能跨候选拼成一次验收。
- D202 指定 worker 实跑 91.638 秒（含回传），97 项通过、无失败/错误/跳过；`CaptureProjectionMySqlTest` 2.430 秒，分层及 fresh JAR 通过，包 SHA `a86ec853f5d37b34df5deeaa8ed5eaa3dbd91af28e1d0eaaa83ca6a7c60a0381`。依据本次 selector、XML、源码/包/回执/日志和 plan-only 输入摘要核对；97 项为该定向批次，不是重跑 D193 的504项。
- D201s 隔离环境补足 cron/work schema 后，minimal-grey 固定租户路由按设计返回403；没有放开灰度路由。D203/D203r 换用支持原业务路径的隔离 API：D202 实包缺调度时 POST=503 `USAGE_CAPTURE_STORE_UNAVAILABLE`，设备无 ACK、真实数据库无 capture/record/receipt/attempt/revision；明确 GET 原键=404。D203 首次夹具误以为收到明确503后会自动发GET；Runtime 只在传输结果未知时自动查，后续改由测试显式查证，不改应用策略。恢复调度后同设备请求收到200/E0，但 Runtime **没有确认成功**。
- D201t 在独立的原 D193 包核对响应结构：PLAN 的响应头及信封 requestId 均正确，但 `data` 是数组而非 ACK 对象。根因在两个 HTTP 适配器：已存 ACK 被读成可迭代 Jackson 树，正常启用的响应脱敏器按 Iterable 遍历，破坏字段名；早先 MockMvc 夹具漏装该 advice。D204 候选 `af142e0cea5585aa667911b112f1cc884463c004` 只改工作区与议事两处 HTTP 出参为对象映射，并在既有联合回归装入同一脱敏器；不关闭公共脱敏、不放松设备校验、不修改 Economy 账本。下一步先分别验证两个端口的真实设备，随后用同一新包复验缺调度恢复及 RESPONSE 已提交未落设备 ACK 两种窗口。
- **D204 定向开发验证通过，未发布。** 上述固定 API 在指定 worker 156.146 秒完成必要验证、分层、fresh 打包及回传；99 项 JUnit、无失败/错误/跳过，包括原工作区和原议事设备的回执丢失重投，均经过真实响应脱敏 advice。制品 SHA `6d7f492de43e2abf79935d6da789ff3acf6955c77ee1ddca8920f61519ddbe76`，JAR `6b294adf15bf0584ce1c98c2b1abf5214e7248dcdaed5741e10dd17f3a1d292b`。原产物后续两次使用，无重构、无生产安装。
- **真实 Boot 与同一 Runtime 原件，两种不同故障分别验收**：① 缺调度时 PLAN 返回约定503、查原回执404，库内无费用或证据行、设备无 ACK。恢复调度后重启同包，沿原会话、同键及同请求摘要上传，设备确认7条，MySQL仅1个 attempt、1个 revision。② 在另一独立试验的 RESPONSE 收到200、设备尚未写 ACK 时退出：账本5条回执/1个 attempt/1个 revision，设备仅4个 ACK。停止 API，原 LOCAL 安装事务首次启动失败并保留候选，再用同包修复；恢复前原件集合及各文件摘要不变。原设备重启并重投，服务端最终7/1/1、设备7条 ACK；重投的 RESPONSE 键和请求摘要不变，首次和重放的 ACK 业务数据、库内 ACK 和设备 ACK 相同。结算仍为 `PENDING_USAGE`、人民币成本 null。身份/数据库/路由均隔离，原派发是夹具，本地模拟响应无供应商用量；不是生产流量、整事项价格准确性、集群排空或全栈发布演练。实际检查入口沿用原安装器测试，批次日志 `d204-failure.log`、`d204-cutover.log` 按任务保留策略管理。
- D205 按详设§3推荐排序/§6.1核查 API、Web 与评测。Agent 的最终投影原用“非 UNKNOWN”表示适配，会把将来有明确反证的 LOW 当 READY、给出正向理由，且自有 LOW 可能压过外部 MEDIUM。当前评级器不产 LOW，并非已观察到线上误推荐。API `d3b673b23887844707dc62ca3607e9bc6e356ac1` 改以 HIGH/MEDIUM 作为同一正向判据用于状态及排序；LOW 理由表明不匹配，不修改评级器、检索、Web、计价或索引。指定 worker 先 plan-only，再做必要基线、推荐服务定向测试、分层及 fresh JAR；58.752秒，110 项通过、无失败/错误/跳过，含注入已知 LOW 的单候选及跨归属混合回归。仅验证，未打发布包。
- 原离线评分器（控制面 `3275947f046fe21544b96081dbb36312f9c73f0e`）新增按用户实际响应状态分组，以区分混合检索下 READY 与 NO_MATCH；无候选、降级分别报告，原总体和指标分母不变。前端本会拒绝的降级原因缺失或正常响应谎报降级不再进入评分。9项轻量评分器测试通过；人工认可但被评 UNKNOWN 的夹具可同时 Hit@3 命中、正向覆盖为零，不代表真实效果。
- 预算评测责任核对：`FrozenCalibrationStudy.evaluate` 要求每个预分配事项都有可信观测，否则拒绝整项校准，能够保护校准许可；它的样本覆盖率**不是**详设中目标范围内全部报价请求的可报价覆盖率。后续先核对事前固定的请求名册、报价/弃权与缺真值原因的独立观察来源，统计未报价及缺真值分母；不放宽校准准入、不用有完整证据的子集代报总体指标。
- D206，落实详设“怎么避免只报告好看的误差”：核对 `TaskQuoteBatches.Key/Intent/Item/Result`、`IndependentTaskQuotes` 和 Web `useHallTaskBudget`；同幂等意图可能重试，候选不可报价可以有业务回执，整请求失败或传输未确认则不能靠查已提交批次发现。因此覆盖评测沿 `ops/performance` 离线责任区，以取价前冻结的意图/候选为全集；在查看真值前绑定观察截止点的 HTTP 结果，再独立登记每个候选取价的整事项真值引用或缺失原因。不要求报价服务同步写额外日志、不放宽 Economy 样本门槛、不把未收到响应解释为未入账。实现及输入契约见 `ops/performance/README.md`，控制面 `34d079ab0e46a6726a75fcc74b30c4fd637bbf1c`。从固定提交导出的评分器测试13项通过（4项预算、9项推荐）；混合批次、合法0文、HTTP失败、无响应均按原分母统计；重复意图、缺行、换件、无凭据的已测真值被拒绝。工具校验清单之间的绑定，不证明来源内容真实、人工独立或冻结时序；尚无可用的本轮独立真实三份工件，不报告实际覆盖率或预测误差。下一步需由非生产采集方交付并核对事前名册/观察原件、由 Economy 核对整事项及参考价；不能事后挑存量成功请求补名册。
- D207：继续核对 §4/§6 报价观察的独立冻结时点。D206 校验三份清单，但仅凭手工提取的 `data/httpStatus` 无法发现误用晚到回包或按网络尝试重复计数。原 `ops/performance/budget_holdout_coverage.py` 增加 `freeze` 命令，不读真值、不调用 API：在事前冻结的单主体请求范围、截止时间、requestId、幂等键摘要下，从私有传输导出的真实请求/响应文本提取预测，核对路径、输入、候选全集、信封和同批不可变结果；错误/未响应仍占同一意图分母。隐私与截止规则见 `ops/performance/README.md`。控制面 `c008c2b1751875bcadd4a2aa56b6b4451b032f91`，固定源码导出测试16项通过（预算7、推荐9），含跨意图、晚到成功、后续错误不能抹去已观察成功、同键变价、导出水位不足、0文和未看真值直接生成预测工件。当前只验证评分链的机械口径，不证明既有私有导出完备、未执行真实整事项留出；仍需受权非生产采集、独立真值及正负样本。未改报价路径、日志或生产环境。
- **D208：由真实签名 HTTP 报价响应生成截止预测工件，而非手填状态。** API `8a4220f80b6ebbc425e30fd89650357a89c3a7f3` 仅扩展既有 `AgentTaskBillingMySqlTransactionTest.signedMaterialQuoteWithoutDispatchConfigurationDistinguishesRetryStaleAndReplay`；指定 worker 的原 `:agent:jia-agent-service:taskQuoteRegression` 增加 `-PexportQuoteWireFixture=true` 才在本次独有测试结果目录下写入 `owned-quote-wire/{roster,capture}.json`，不接入应用日志，不保存 Authorization/Cookie。默认测试不等待、不导出。先落盘并固定三个意图名册及10秒观察截止，再走私有 MySQL、Tomcat 和签名客户端；三意图六次发送实际分别为 `[404]`、`[503,409,200,200]`、`[404]`。截止前读回的同键 200 是 `UNAVAILABLE/BILLING_ROUTE_MISSING`，没有金额；不是成功报价或0文。任务配置与编码器为夹具，无外部供应商调用或真实成本。截止后另外验证暂停、冲突与重放，不计入观察窗口。
- D208 plan-only 后验证/分层/fresh JAR/回传 77.720秒，97项通过、无失败/错误/跳过。核对 JUnit 内的事前名册及导出 SHA 与回传原件；使用固定 D207 `freeze`（不打开真值）导出三项预测，名册 SHA `d4732cdc6c8982ba821fdc3060815af288ce0447ecf9be426a0d61ec8c692919`，捕获 SHA `0eaa289dd81ec8623f471da735017e4ae367c849bef158f7261772680f42a7be`，预测工件 SHA `61010e4537a5a23055f55f90259231ad89f620605c7b934436d2ab6422518f41`。这是传输/幂等/分母证据，不把故障演练的三个意图当作业务抽样，不据此推断用户可报价率，也不造一份真值清单来出误差报告。未打发布包。
- **D209 开发计划与责任检查**：先让 Economy 离线读能证明观测属于预测所指的原报价、原承办，再对同一可报价事项按先预测后结局冻结，与固定参考价整件重算对账。若缺完整成员，保留该事项及缺失原因，不以邻居、冻结金额或部分阶段成本补真值。单组历史读取不是所有事项的结局来源：已报价后发生阶段偏离的事项如有独立整件真值，仍必须计误差；不可凭本读取不合格将其剔除。推荐质量另走独立盲标与冷网关计时；不将预算误差当推荐准确率。以上证据齐备后再判定是否具备发布条件；不提前进行生产演练。
- D209 核实现有 `selectedForCalibration` 已在数据库内关联确认扣款及原报价，但离线调用者只能按事项和修订读取，无法拒绝误拿同事项未确认的其他候选报价对账。新候选 `7d6ab72dd0158fef738b8d48aa50c884632f56ec` 从同一次只读事务中的原报价取 ID 和承办，二者均须命中；复用原完整投影、特征和修订校验，不加事务外查询。只扩展 Economy 内部离线读取，复用原冻结格式；不新增在线请求、模型调用、日志、表或对外接口。签名 HTTP 得到的 65 文属于另一事项，不能与训练事项的已确认样本拼接计算误差。
- D209 验证：原候选签名 HTTP/MySQL 路径及基线 97 项通过（91.084 秒）；同步 Economy 定价夹具后，最终固定候选指定 SSH worker 共 112 项通过（含 15 项原定价测试，0 失败/错误/跳过，68.565 秒）。正确报价可重放整件投影，错报价与错承办均拒绝；此为集成验证，不是用户准确率或接口时延。未制交付包、未部署。
- **D210：把已报价且证据完整的一件事变成可复核的预测／成本对。** Economy 原离线 `FrozenCalibrationStudy.confirmedPoint` 读取先行固定的预测及同一参考价册，比较整事项、兼容组、原始特征、已确认报价、承办和持久金额，再用 `MeasuredTaskRepricing` 按全部已证实操作重算。原 `TaskEstimateEvaluation` 仍唯一负责误差汇总。私有预测/价册 SHA 须在观察结局前由采集方保存；哈希本身不是时序证明。没有将此读取接进在线报价、预算激活或用户日志。当前只覆盖已确认且单组投影合格的事项，不可把该集合用作请求覆盖率分母，也不能用它排除有独立真值的跨阶段事项。
- D210 API `e2e1ae198490bf187bca88ecf91b10727f9ed9e1`：指定 worker、plan-only 后 96.328 秒，112 项通过，无失败/错误/跳过（15 项 Economy 定价测试）。隔离 MySQL 在原事项未确认、尚无样本时固定 25 文预测和参考价册，正式确认、验收后按 65 个夹具操作重算得 0.65 元（参考价），串改预测为 65 文被拒。这里使用原事项的 Economy 报价，不是另一个事项的 HTTP 65 文；计量输入是合成夹具，不作真实误差或实付证明。未打交付包。
- **需解决的采集问题**：`MeasuredHistoryEstimateEngine` 按选中历史邻居实际出现的操作种类请求价格；`DatabaseTaskPricingService.freeze` 只返回这些种类。线上报价保留贡献明细并不等于存有可覆盖未来实际操作的整个价册。正式留出应在事前按已授权路线独立固定评测价册，并核对线上报价实际用过的各项费率与评测价册一致，不能仅看路线版本同名；未固定或缺费率须保留失败原因，不能用事后现价补算。此问题不要求在在线请求中全量读价。
- **D211：离线价册与正式报价逐费率一致性。** Economy 沿既有 `TaskReferencePricing.freeze` 在同一次目录快照读取事前可信合同的全部操作种类；在线估价仍只读邻居实际用到的费率。生成留出点时，经原事项/承办/报价确认后，从原 `economy_task_quote_resolved` 的 LONGTEXT（含紧凑报价的原始准备字节）读取每个邻居每一条贡献，按操作种类和费用分项核对完整费率对象，不使用浮点数、四舍五入后的文价或路由版本名替代。不同价册不出误差点，保留请求分母；不更改正式价格与钱包。不因历史邻居没用到后续操作而事后补价。
- D211 API `ec0e696b1e686f9289d75204c6fd77473f4f62ee` 指定 worker 112 项通过、0 失败/错误/跳过。原工具费率 0.25 与 0.2500000000000000000000001 即使版本、舍入金额和实际阶段模型费率都相同，也不能混为同册；同册仍产出原事项的 25 文／0.65 元夹具对。原控制机回传 **失败**（复制可选生产 JAR 字节基底时 ENOSPC），不重标整批通过。比对仅为本次未完成基底副本后移除该副本；随后不重构、不复制基底，以原 SSH 固定身份重取同一 worker 原归档 829440 字节，SHA-256 `10d390a3197f7a6bafc9b522ad09f8aac319358df013e936dfd043fa405cffd0`，3.238 秒。回验 result、源码及 XML。未删除共享缓存或正式包；后续无制品的开发验证应跳过可选大基底。
- **推荐侧发现可消除的一次外部调用**：候选名单非空但全部没有可引用本领或技能时，当前 `AssigneeRecommendationService` 仍编码事项，`CapabilitySearch` 即使没有任何授权文档批次也打开 PIT。不能直接复用“无候选”短路：详设 §3 状态表、Web 解析及离线评分器目前都将 NOT_NEEDED 限于空名单。下一步需同步定义非空但无证据的免检索结果，保留完整手选名单、UNKNOWN、二次授权/版本核对；不能把漏读技能或索引失效伪装成授权证据确为空。
- **D212 已实现上述空证据短路**：详设 §3 增补 `NO_MATCH / NOT_NEEDED`，不新增状态或以 NO_CANDIDATES 代替。读取授权名册和可披露能力后，如果授权证据总数为零，Agent 仍以原 RRF 无命中顺序保留所有人，但不编码事项、不访问 ES。资料读取、最终授权及任务版本复核不放宽，复核时新增证据返回 409；技能来源缺失仍 503。Web 仅在非空全 UNKNOWN 且无引用时接受这个组合，手选能力不变；评测器不剔除这些任务。非空证据、索引或网关失败的路径不变。
- D212 指定 SSH worker：API `7b0b2e3c36c2e6754e52b710c6ff079e81c5e14f` 111 项通过，0 失败/错误/跳过，49.973 秒，原回传摘要校验通过，本次无发布包不复制 JAR 基底。Web `092a8f09d654f739040942ee426ad67cf55205d4` 原推荐组件套件 31 项通过、无跳过，含手选和拒收矛盾响应，依赖核验/测试/回传 13.814 秒；未打包。控制面 `469d23fe61e5f8f05efb4d0f0e08284c59d0e8e0` 固定版本评分器 10 项通过。上述测试证明分支内编码与检索均为零次，不等于测得线上 P95 或已完成独立盲标。未部署，未改变已有索引。
- **D213：有可引用证据但索引不能执行向量检索时，不编码查询。** Agent 保留规范化、作用域缓存和编码异常解释；检索适配器持有一个 PIT，先校验授权文档覆盖并完成全部词法批次，再按需索取一次查询向量。文档缺失仍为 UNAVAILABLE；文档齐但缺索引向量时只返回已核对的词法排名及 `CAPABILITY_VECTOR_INCOMPLETE`，不误报网关异常。混合、查询向量无效/不可用、二次授权与预算接口原语义不变。正常冷编码期间会占用 PIT；尚未验证网关慢时的 PIT 占用/P95，不以本批测试承诺线上容量或性能。
- D213 API `dba0b52386b097e7f1de5acc9e64249cba74bc93` 指定 worker 定向与基线 117 项通过、无失败/错误/跳过，57.042 秒，未打发布包。真实 ES Java 客户端接环回 HTTP 夹具：完整索引一次编码（在 PIT、覆盖、词法请求之后）；无向量及缺文档均零次编码，仍关闭最新视图。未接付费网关、未跑此候选的真实 ES 负载或生产回归。
- **D214 慢编码下的资源占用（指定 worker，未部署）**：API `7c882b99645d5042a93467809cac62636a9e28be` 定向与基线 97 项通过，零失败/错误/跳过，含回传 87.832 秒。签名 HTTP 经隔离 MySQL 和真实 ES 9.3.0，编码器为延迟 4 秒后失败的替身。1 人和 108 人两组，各 10 个同输入冷请求均只编码一次，均返回完整手选名单、UNKNOWN 和词法降级。两组 ES 打开搜索上下文均从 0 到采样峰值 10，再回到 0；请求 P95 分别为 4951 / 4439 ms。失败后冷重试恢复混合检索。热态 10 并发每组 30 次，P95 分别为 164 / 351 ms。隔离 ES 按本次启动身份停用；未发外网请求，未改既有索引，未打包。
- **开发计划据此调整**：① 推荐检索适配器负责单请求 PIT 生命周期，Agent 只合并编码；不共享跨请求授权视图、不据此抬高 ES 上限。下一步验证编码中途 PIT 失效时不混入新视图或伪造完整结果，并记录关闭行为。② 推荐效果另以独立盲标与获授权的真实冷网关延迟验收；本轮不是生产容量测试。③ Economy 在事前冻结的全量事项名册上逐项匹配原报价和完整结局；路径偏离但有可比真值仍计误差，无结局列缺失而非零，不删分母。独立报告 WAPE/P90 与可报价覆盖。④ 切换前另验多节点停收排空；未满足不发布。
- **D215：检索快照失效的两种边界已验证。** 指定 worker、API `7b64dd074aaca2126560325627710a455f38cb69`、119 项通过、零失败/错误/跳过，含回传 38.968 秒。真实 Java ES 客户端连接受控 HTTP 夹具，词法搜索返回上下文丢失时不编码、全名单无引用；词法完成后向量搜索返回同类错误时只保留原词法证据，一次编码。两者均未重开视图、未二次编码，向最后成功的 PIT ID 请求关闭；关闭也返回 404 时不覆盖既有结果。验证的是适配器协议行为，不是集群自然过期实测。未改产品接口、未打包、未发布。固定源码由 worker 本任务前批只读 Git 快照及 1.9 KiB API 增量在新目录重建，三个仓逐项核对 clean/commit/tree；不复用测试产物。
- **预算下一步的责任边界**：`freezeConfirmedQuote` 的同组样本筛选适合训练/校准，不应放宽来追求评测覆盖；`budget_holdout_coverage` 只核对结局摘要字段，不读取并核实其指向的计量正文，不能以 `quotedWithTruth` 代替误差样本数。下一步应在 Economy 离线侧绑定事前原报价与独立的全成员计量，测试同一事项报价后执行路径改变、跨事项错配和缺失计量三种结局；不改变线上报价、样本准入或钱包。
- **D216–217：正式报价后路径偏离的独立结局。** Economy 离线 `outcomePoint` 校对事前预测、原作用域的正式报价与金额、全参考价册及原报价贡献费率。读取器按原任务、确认报价、承办、初始特征及报价组绑定，复用原成员/响应的同一重复读事务；逐成员检验实际采集策略能覆盖操作和当前证据完整，不以实际路由等同预期路由作为离线误差的前置。证据缺失没有金额；按事前价册重算，输出绑定预测摘要和全部类型化操作来源的私有结局工件。线上训练/READY、报价、收费路径不采用此放宽。
- 首批 D216 `9b6377ca` 在 14.325 秒编译失败：离线评测误用重定价包私有异常构造器。保留失败；D217 在评测层区分缺计量与价格计算错误，未扩大定价 API。API `5befa3ad7aa5c352e41e6f611b8a190189ef1f03` 指定 worker 97 项通过，无失败/错误/跳过，含回传 75.357 秒。隔离 MySQL 的已验收事项原报价 25 文，65 个夹具成员中最后一个的路由偏离，整事项真值仍 0.65 元；训练投影仍排除。另一事项读不到该结局；最后成员的当前计量缺失时不出误差点。未部署、未发模型请求。这只验证单个确认结局，还要把到期 HTTP 预测与这些结局按事前名册逐项对账；不是已取得真实留出 WAPE/P90。
- **D218–219：把实际收到的报价绑定到事前预测。** Economy 离线 `publishedOffer` 只接受已观察且与对应意图原批次完全相符的响应；按原作用域核付款人、事项、候选、批次、报价、金额、特征、分组与价册，确认前即能冻结预测。相同金额的另一请求或缺响应均不能靠数据库事后补成当时收到过报价。D218 首次联验通过后发现私有名册只留幂等键 SHA，不能要求持有原键。D219 改为按作用域、付款人和名册摘要只读核对原批次，复用业务原输入摘要及响应解码，未增加表、Web 接口、令牌或原键日志，不替换在线重放/写入逻辑。
- D218 `25f2d347` 指定 worker 97 项通过（70.652 秒）；D219 `b74ac3fd3f6803330d203b2952e5225cf972ae1f` 98 项通过（84.309 秒），均无失败/错误/跳过。签名 HTTP 先后收到两个不同批次的 65 文报价，互换响应被拒；用首批原报价确认后该事项为 ACTIVE，没有整事项金额或误差点；原在线并发幂等及不可报价重放仍通过。不能把前一事项的 0.65 元夹具真值与这个 65 文预测拼在一起。仍需将截止窗口冻结的整个名册/观察和结局汇合，并用各自独立、已验收且完整计量的事项验误差。未打包、部署或调用公网模型。
- **D220–221：有价 HTTP 请求的完整截止窗口及逐项核对。** 发起请求前固定同一隔离事项的两笔意图、候选、分组、参考价册及 10 秒截止点；签名 HTTP 两次各收到 65 文、不同报价，封窗后才确认首笔。Economy 仍核对原批次和价册，控制面既有 `budget_holdout_coverage.py` 增 `offers` 只读入口：对照固定名册、到期观察和独立固定的对象清单，逐个读取并核验内容摘要、完整作用域、事项/承办/报价/金额/价册；未报价/失败位置保留，不接受缺项、多余报价或按金额配对。此步骤不从 DB 伪造截止时回复，不取代后续整事项误差计算。D220 发现测试标签与重试键同名；D221 有价夹具使用独立随机键，显式断言两份采集导出均无键原文。
- 指定 worker D220 API `a55dfbf1` 98 项通过（70.241 秒）；D221 `3acb5ec44b0c292a64c17ec8cb2e498bef77af5c` 98 项通过（84.719 秒），无失败/错误/跳过，保留无价导出用例。固定控制面 `07345ed1` 8 项覆盖/绑定测试通过，并消费 D221 回传的原始两份有价响应；2/2 绑定到各自预测，1 笔被确认，截至观察均未验收，2/2 缺结局，0 个误差点。两个请求不等于两个独立事项。下一步需把有正真值的独立事项结局与其自身已绑定预测汇合、按事项去重，并分别输出缺真值、零真值和有效误差；不能挪用训练事项的结局。无真实用户精度结论、无生产变更。
- **D222–223：独立结局按唯一事项计误差。** 控制面只拼接受信事前名册、观察、逐笔核过的预测与独立结局清单（含无回复/无报价/缺真值），不做定价。Economy 离线按原作用域与内容摘要读预测、确认结局及价册，核对操作成员数，复用逐操作重定价和既有 WAPE/P90 算法；重复观测不重复给事项加权，声称同一事项却绑定不同预测/结局的拒绝。请求、可报价、缺真值和已配对请求计数与唯一事项误差分别报告。用法见 `ops/performance/README.md` 末节。输入需由可信责任方独立固定，非上传自证。
- D222 首批 `ee387e94` 测试源码局部变量重名，50.577 秒编译失败，未冒充实测；D223 `f1d69415e4e11dc5efc624aab1788e7a094271d4` 指定 worker 98 项通过，零失败/错误/跳过，60.689 秒。原 25 文预测、65 成员且后续路由偏离的已验收**夹具**事项，经两行指向同一结局只计一次；按整事项重算真值 0.65 元，两个误差指标均为 0.40/0.65，一次低估。缺计量和已知零分别回归：前者不计误差，后者单报绝对误差。控制面 `3944edc3` 8 项通过；对 D221 原 HTTP 两请求重新组装实际名册，两个真实响应均有价但无结局，不与上述另一事项拼接。未打包、未部署。独立真实留出、分组置信区间及真实效果仍待取证。
- **D224：预算误差的分组与置信区间。** 如需区间，控制面在取价前的原私有名册固定随机种子及全部事项的任务族，不能因没有报价或缺真值而省略任务。没有计划时仍可报点指标，不事后分族。Economy 核对有价预测的族与冻结计划一致，再对去重后的事项按整族重采样，复用离线校准中的百分位算法；报告整体及已出价配置组的样本数、误差及区间，不把有真值子集的覆盖冒充业务覆盖。独立族不足两个不出区间；重采样中某指标分母缺失时不丢掉该次来生成置信界。不能证明族相互独立时不把区间作为上线证明。
- D224 API `72e8767062bcbaae01253dbced2cf6ec5a20233a` 指定 worker 定向及基线 105 项通过、0 失败/错误/跳过，90.428 秒含回传。隔离 MySQL 一事项两次观测只算一个族，配置组中仍有两笔有价请求、无区间；核心合成数据两族 1000 次重采样与同种子的原算法结果一致。控制面 `731ffcc8` 9 项通过。仅完成算法与职责验证；真实分族留出、推荐独立盲标和多节点停收排空仍缺。控制机本轮起始普通可用约 43 MiB，上批回传及接收两目录逻辑大小约 2 MB，本轮仍用增量、不复制制品基底；完成后普通可用约 39 MiB。不清缓存或历史证据，不打包或部署。
- D225 API `c55aa04b92592ebfa18b5ac1066e88fa9d762195` 已在指定 worker 定向验证，含基线 99 项通过（0失败/错误/跳过），56.132 秒含回传。开放实例提交一次，撤出后两个停收实例对新键均 503，对原键返回同一完整授权；独立读核余额 50 文、一次冻结、一条授权及一条 bootstrap outbox。两个 HTTP 实例是同 JVM、独立端口和 Spring 上下文，不是跨主机/LB 测试；outbox 条数只证明未重复创建，不证明已投递。未改业务程序或生产配置。
- **D225 后续开发、验证顺序（对照详设 §7.1，未执行项不算通过）：**
  1. Agent 先用不同启动配置、真实签名 HTTP 和同一隔离 MySQL 验直接指派：一个节点停收时另一节点仍可受理；撤出开放节点，两个停收实例仍能回读原授权且只冻结一次。此项不需要增加生产开关。
  2. 同一停收矩阵再覆盖推荐、独立预算、点将及启用准备探测时的初始动作。分别核对属主权限、拒收响应及无新增作用；有幂等合同的入口另核原键回放。然后按旧执行、已排探测、原设备会话待 ACK 修订三类逐一对账。任一旧入口或修订去向不明则不切换，不由钱包或推荐模块代做设备排空。
  3. 推荐与预算的业务效果单独验收（见下一项）。固定三端候选和数据格式，只有拿到业务证据、完整停收与排空证据及发布授权才进入安装；上线后按原 FULL 手册回归。
- D226 点将：API `e27c8f2b026efa1fb892ab27719c06e90ff857b2` 指定 worker 定向加基线 99 项通过，0失败/错误/跳过，57.854 秒含回传。独立监听的停收实例不能受理新键（503、指定错误码、private/no-store），开放实例可受理；撤出开放实例后两个停收实例均能以原键 POST 回放及 GET 原操作，结果一致。隔离库一次冻结/一条授权/一条 bootstrap；将该待办置为待重试后，经两实例依次取消仅释放一次，余额复原、授权撤销、待办终止。验证同 JVM 内两个受理实例，不代表真实消息投递、跨主机或设备 ACK 排空。仅改测试。下一项先核独立报价在两实例停收时的快照回读且不编码、不改钱包，再核推荐与初始动作。
- D227 独立预算：API `630d15a515a323b27ebf9b648d5ed886878737f3` 指定 worker 定向及基线 99 项通过，0失败/错误/跳过，61.077 秒含回传。开放报价实例签发 65 文报价后撤出；两个以停收配置启动、各有独立报价服务与空向量缓存的实例，分别验异主事项 404、新键 503、原键改版本 409、原键同意图 200；完整报价含价格、批次、报价标识、估算摘要和观察时间与原响应一致。编码、执行配置观察、批次、固定报价、交易及余额没有因停收或回放增加/变化。仅隔离库、同 JVM 独立监听与合成定价，不是价格精度、真实网关耗时或生产排空证明。未改业务模块或发布。
- D228–229 推荐：原实现先读需求快照、核版本再判断停收，属主的旧页面可能收到 409 或需求异常而不是约定的 503。将判断移至原属主共享锁回调内、读取业务快照之前；不增加授权查询，不改开放状态的版本检查和返回前复核。两个独立 HTTP 实例共享隔离 MySQL，对本人/异主/不存在事项与当前/旧版本组合共 12 次签名请求：本人均停收，异主与不存在均 404；无推荐行，no-store，候选、资料、技能、向量与搜索依赖均无调用，无钱包或授权副作用。D228 首批 45.432 秒、89 项中 1 失败：旧夹具以全库单事项查询断言，新增异主事项后实际两行；保留失败。D229 只修夹具，按两事项核初始状态。API `67a91da65bcef703b0b6768c53663bbcf5de9c88` 原 worker 基线及定向 112 项全部通过（0失败/错误/跳过），48.069 秒含回传；原 XML、日志与结果流式压缩 24440 字节，成员 SHA 与 worker 原件逐一一致。非跨主机/生产演练，无对外调用或上线。下一项为初始动作的双实例停收、原选择读回与已排探测收尾。
- D230 初始动作及已排比较：开放监听实例通过签名 PUT 提交真实选择事务，提交后事件将比较放入暂时占满的原串行执行器；撤出开放监听，保留原工作线程与会话证明。两个独立停收监听均能 GET 或按原键 PUT 回读，新增选择均 503。未放行时确认只排一项、未发送、隔离库无该目标的测量；放行原线程后一次发送，原通道协议与测试设备应答匹配，独立数据库连接读回一条已测量记录。版本变化后原键仍可读，改内容 409；没有新增准备或重复排队。API `773c72ddd5cbe6976b75d17c61805e3772979650` 指定 worker 基线和定向 112 项通过，0失败/错误/跳过，48.904 秒含回传，证据成员摘要核齐。仅测试修改；这是同 JVM、模拟设备应答的选定探测排空，不是 API 进程重启接管、生产全队列或 Runtime 用量修订 ACK。下一项以原会话存续和持久 ACK 为边界单独验用量排空。
- D231 原会话议事计量排空：在同一 Runtime 进程首次提交前固定一份已封口议事来源的 7 条原件（逐 receiptId 和原始文件 SHA）；未轮换原会话，逐请求核 generation 和实例。RESPONSE 在 MySQL 提交后丢答时，服务端 5 条回执、设备只有 4 条且不含该 RESPONSE；业务处理结束或已有账本修订均非排空。沿原键读回后七个本地持久 ACK 逐条等于对应数据库 ack_json，没有缺件、重复或额外项，原件未变、仅一条 attempt 和账本修订；模拟响应缺用量，成本仍未知。另一独立换代反例确认新会话不可接管。API `b5c6c1522604dc5eb78457f3f42841a2cc2b26fd`、Runtime `07124480`；D231 首次 SSH 在预检握手断开，未构建；确认 SSH 恢复后同源码新批 D231r 在指定 worker 完成，含回传47.709秒，基线及定向 98 项通过，无失败/错误/跳过。仅测试修改；loopback/API 适配器、隔离 MySQL 及真实 Runtime 客户端，不代表所有业务入口在同一窗口停收或生产来源名册完整。下一步按事项的服务端成员与原派发核对多来源名册，验证遗漏整份来源不能误报排空。
- D232/D232r/D232s（详设 §7.1，Runtime，仅开发验证）：在既有 `inspect-discussion-receipts` 加可选独立主体清单，同次扫描按已核封口的 captureId 比对完整集合，逐修订 ACK 核验仍独立执行。清单有两份、设备只有一份时即使该份全部 ACK 也失败；数量相同但身份被替换也失败。重复 ID、异主体拒绝。同一精确清单通过。未在业务请求路径添加扫描、存储或模型调用。原始两次失败分别为测试局部变量遮蔽、恢复已删除测试 ACK 时继承环境 umask，均修夹具，不放宽生产读权限。指定 SSH worker 固定 Runtime `48bc4e865af4bb27cd7e062cabc7b8e45d4f558c`，专项 Node 用例 1/1 通过；非打包、非发布。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d232s/test.tap`。
- D233/D234（§7.1，全议事事项隔离联测）：控制面只读 `api/ops/schema/discussion-source-inventory.sql` 以原成员为分母，返回成员版本/数量/摘要、逐成员原请求与派发映射和原安装/主机/实例/代际，不查当前会话或用量表。真实 MySQL 初跑遇 Agent 与 Chat 对应列排序规则不同；D234 在跨模块比较侧显式使用 Chat 的二进制排序规则，不改库或业务入口。两份已登记且 SENT 的独立来源、仅一份到原设备：该份 7 个修订 ACK 与服务端相符，独立集合核对仍为 expected=2、acknowledged=1、missing=1；混合归属及原映射消失都保留原成员行且为 UNVERIFIED。指定 SSH worker API `07f578b10a80de16161aab900b0eb5488e15fd6d`、Runtime `48bc4e865af4bb27cd7e062cabc7b8e45d4f558c`，98 项、0 失败/跳过，47.389 秒含回传；原始结果 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d234/worker-evidence.tar.gz`。非生产、非当前授权或自动发布门禁。
- D235/D236（详设 §7.1，全议事范围的离线核对）：原 SQL 直接返回四元事项身份，`api/ops/schema/discussion_source_roster.mjs` 对照独立事项范围按原安装生成 Runtime 可读清单，复用固定 Runtime 的主体键算法；不同安装即使同一主体也不合并。首次清单摘要须独立留存；已核实重新读取两份一致、但均非首轮的文件不能通过。未映射的旧执行不补零、不出部分清单。隔离 MySQL 的 2 事项/3 来源/2 原安装联测分别验证缺整事项、同主体不同安装、仅倒序仍通过、新增有效成员导致漂移、同时替换前后输入仍失败；另测新增未计量旧成员。两安装为原派发登记夹具，不声称两个真实设备均已排空。D235 指定 worker 98 项通过，47.454 秒；D236 固定 API `0519bcdfbf756a44f69a8b6925773a90e41376a4`、Runtime `48bc4e865af4bb27cd7e062cabc7b8e45d4f558c`，99 项通过、0 失败/错误/跳过，50.938 秒含回传；原始结果 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d236/worker-evidence.tar.gz`。未打包或发布。
- D237/D238（§4、§6，预算规模阻碍）：在已有 D171r 的 257 条分页证据之外，固定 1025 个同组整事项、每事项两份独立报价、每种写法预热一次/单并发五轮。使用 Economy 实际估算、MySQL READY 读取/数量与所选修订锁；特征、操作与参考价为夹具，不走真实网关，不模拟生产标注或实价。每轮 17 次分页、仅 3 次数量读取，3 个邻居、25 文与各自固定输入一致。D237 重复稀疏向量：内嵌/共享估算中位 1210.201/708.347ms；D238 1025 个不同的确定性稠密向量：1913.903/1266.488ms，其中读页含解码 1892.340/1244.835ms，服务端同一查询 digest 累计 1515.765/857.468ms（包含在读页内，非可加阶段），检查行数 2050/3075。选样及重算 15.936/15.549ms，已选样本锁 1.380/1.419ms，为无竞争时的锁调用而非生产锁等待。各批 98 项无失败/错误/跳过，含回传 65.996/76.051秒，未打包发布。D238 API `29c328a9cf515015b15292497ea98c6f362b45e1`；原证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d238/worker-evidence.tar.gz`。
- 结论与下一步：这一规模连估算中位都超过 500ms，不能用小组热报价替代；本批不报告 HTTP P95。优先在 Economy 验证只读取已绑定的历史特征、避免 MySQL 逐行重建/解析完整报价 JSON 的读路径，与原结果逐行校验、同一稠密数据复测。必须保留原件缺失/损坏不可出价、跨作用域隔离、全组合格样本精确选邻和确认时重验所选修订；不通过截断历史、降低维度或放松锁来追耗时。实际节点排空/推荐盲标/预算真实整事项留出仍是独立缺口。
- D239–D243（§4.3/§6，负向性能结论与实修分开）：D239 在指定 MySQL 8.0.21 不支持 INVISIBLE 而失败；D240 的 Gradle 因前次归因矩阵未退出被拒，未执行测试，并发现向七表加生成列违反精确 DDL 合同。走既有 remediation 后改只读视图；D241 夹具漏计既有无计量报价，D242 在已写入的两组各 2052 份 V1 报价（含 1 份早期报价）上实施视图变更，逐行比较完整金额快照和特征摘要。视图直读试验 100 项通过，但 1025 稠密历史的热估算中位内嵌/共享 2155.371/1276.887ms，未改善 D238 的 1913.903/1266.488ms，不部署该提速方案。各数字是单并发五轮中位而非生产 P95。
- D243 最终候选 API `5f2ff515ca1c5b9f500f5451f3277fa140a8f05d` 已撤回试验视图和 mapper 切换；只保留原 INVOKER 报价视图的完整性修复：唯一文本引用若只在嵌套同名字段而不在顶层 preparation，不能拼接或供历史读取。对错主体/损坏/关闭共享写后重放、原报价前后逐条 SHA（含无特征旧报价）及稠密估算再测，100 项通过，0 失败/错误/跳过，含回传 92.279 秒；最终内嵌/共享估算中位 1890.883/1294.035 ms，未达标。未改变七表、触发器、角色权限或线上数据，未发布。原始结果 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d243/worker-evidence.tar.gz`。

- D244/D245（§4.3、§7.1 维护兼容）：在隔离 MySQL 8.0.21 安装七表、V1/V2 后，写入实际可还原的共享报价，再显式复跑七表初始化器。D244 `a3e449ab` 断言旧实现精确报错 `ECO-V0 trigger trg_economy_quote_preparation_no_delete is incompatible`，97 项通过，46.100 秒。D245 `fe8b6a01246aa703b9434bfacfbe42a9e2964641` 在 Economy 显式维护校验器内辨认专表的完整触发器对（名称、所属表、事件、时机、语句均须匹配），不安装/修复专表触发器。基础六个触发器仍按原合同检查；专表缺保护、同名错表/错事件/空壳动作、未知保留前缀仍拒绝。已有授权范围内报价逐字不变，实际 UPDATE/DELETE 继续失败；98 项通过无跳过，含回传 52.272 秒。只改变维护校验逻辑，不改七表、DDL 或报价热路径，不需数据迁移，未发布。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d245/worker-evidence.tar.gz`。

- D246（§4.3/§6，成本分解而非加速声明）：API `008b4e8ef9c0ef260d154e197a21cce3a3912240` 在指定 worker 的隔离 MySQL 对 1025 个各异的 1024 维合成样本逐份核摘要/组/顺序。独立剖析每轮含 17 个非空页及末尾空页，特征 JSON 合计 15,599,725 字符（不是协议字节）；1 次预热、3 次热态阶段中位：内嵌/共享的 Mapper 取页 1541.765/921.552 ms，JVM JSON 解码 258.243/260.188 ms，承诺及分组校验 84.396/85.078 ms。取页包含 SQL、传输及映射，不是纯网络耗时；即使省去全部 JVM 解码也无法单独达标。原估算器单独 5 次热态中位 1900.764/1290.741 ms。100 项通过，0 失败/跳过，131.305 秒含回传。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d246/worker-evidence.tar.gz`。不改线上接口、样本或价目。

- D247（§4.3/§6，隔离数据库原型，非生产迁移）：`b74dda0920ecb94ea3fb6367e1e6aa80776449bd` 在临时自有库内从可还原原报价建立 1025 行的派生读表（float32 向量和非向量元数据），保留原资格 SQL、作用域、整组逐键分页、原报价/共享准备内容摘要检查、逐份特征承诺和组校验。内嵌/共享建表后的填充各耗 4879.260/2917.895 ms，不能放到在线报价事务；热全组读取中位 187.704/194.790 ms（3 轮、含末空页，**不含选样重定价/锁/HTTP**）。旧估算同批 1908.057/1276.317 ms，不作等范围提速比。修订失效不再入选，报价丢失不能被投影掩盖。100 项通过，0 失败/错误/跳过，116.199 秒。无应用 schema 或开关变动。不得直接采用测试中的整组建表事务；下一步核同一估算器完整逐贡献等价，缺/失配投影须回到权威来源而非凭缓存报错或漏掉候选。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d247/worker-evidence.tar.gz`。

- D248（§4.3/§6，从读页到同一估算器）：隔离实验只替换 `candidatePage` 的确认历史来源；沿真实 Economy 估算器、原选中修订用量、参考价重定价和金额舍入。对 1025 个全组候选逐项断言完整 Estimate（所选三项身份/修订/次序、权重及每项重定价、总权重、加权金额、最终 25 文）与原件路径相等。五轮热态估算中位数：内嵌原 1901.744 ms → 派生读 203.539 ms，共享原 1293.936 ms → 派生读 210.679 ms；单组向量及元数据载荷 4,677,075 字节（非含索引/副本的数据库占用）。派生行失配按页回权威源：原件只多合法空白仍得同一报价，原报价丢失则拒绝；修订变化不复活旧 READY。不是完整 HTTP、冷启动、并发 P95、基准混排或真实效果验收。API `7cb2ac48e3e7835e1ae8903a64f78c8a0dc9a844`，100 项通过，0 失败/错误/跳过，121.831 秒。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d248/worker-evidence.tar.gz`。本批不在生产写入投影。后续读表示归 Economy，不能新增第二个样本权威、绕基准授权或在 API/Runtime 重算。

- D249（§4.3/§6）：把派生特征的私有编解码移入 Economy Service，保持 float32 原始承诺，不让 Agent、Web 或 Runtime 计算/校验历史价格。隔离 MySQL 中额外注入截断 4095 字节、超长 4097 字节、全零、长度正确但内容篡改四种向量；逐一证明派生读拒绝、原件回读仍与完整原估算相等。API `869e630d05a011ba0f0c7d8a1cc556734eb97aa4` 100 项通过，0 失败/错误/跳过，138.014 秒；实验路径热估算中位 205.163/217.556 ms（内嵌/共享）。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d249/worker-evidence.tar.gz`。尚非 HTTP、并发或线上结果。

- D250（§4.3/§6，实装读取、不是上线）：Economy mapper 从原合格样本键集分页左联派生行，核原件、读私有字节、复验承诺；Economy catalog 在本页派生失配时整页重读原件，数据库故障和权威源丢失不吞错。未启用 `jia.economy.history-feature-projection` 不查新表。基准授权、撤回、锁和重定价未移给读优化；确认历史和获准基准仍按同一稳定键合并。新增独立派生表、属样本的外键级联（未改七表），只在隔离库应用。固定 API `04f95caa4515302faccaa1ac4da3cb0ae79491b3`，105 项通过（含全部 5 个基准授权/失效专项），0 失败/错误/跳过，154.734 秒；密集历史完整估算器热态中位原件内嵌/共享 1884.998/1267.326 ms，应用读路径 206.401/218.634 ms，金额和逐项证据相等。非 HTTP P95。测试填充不作生产写入方案；下一步按单个 READY 的既有 CAS 建立，验证竞态、重放和退役。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d250/worker-evidence.tar.gz`。

- D251（§4.2.4/§4.3/§6，应用增量写入）：Economy 从原件准备单条特征，在已有 `evidenceRevision` CAS 成功的同一事务中发布 READY 修订和派生行，转非 READY 时退役派生行；不在报价路径建库、不把特征塞进每个用量修订。隔离 MySQL 的当前成员专项覆盖 65 个成员、测量中证据变化（CAS 失败无修订/派生行）、重试只提交一次、4096 字节向量绑定当前修订、配置冲突变 EXCLUDED 后派生行删除及跨 Owner 拒读。同批基准授权/撤回和既有完整估算仍通过。API `d2a2b96adc23fa6190d1f7e6427460a943f790af`，106 项通过、无失败/错误/跳过，196.740 秒。单历史签名环回 HTTP 单选 30 个热样本 P95 41.929ms；108 候选批量（107 可报）30 个热样本 P95 74.771ms；各自的报价锁、提交、重放已断言，编码和设备配置为夹具。1025 稠密历史在该批只测到估算器（206.608/225.049ms 中位），不能把前述 HTTP 数字移用到这一规模。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d251/worker-evidence.tar.gz`。读写开关仍关闭，未发布。

- D252（§6，1025 条不同稠密历史＋签名环回 HTTP）：固定 API `4ab1dbe20722179f201d6a9369af19e178ab3a49`，106 项通过，0 失败/错误/跳过，191.598 秒。两种原件表示各 30 个热单选、30 个热批量新意图；内嵌/共享单选 P95 为 224.369/246.093 ms，108 候选批量 P95 为 256.468/267.221 ms。每批 107 可报 25 文、1 缺配置无金额，各组实写 3210 个不同报价，重放返回原批次且无资金流水；估算/锁选中修订/事务提交走应用代码，串行发送。首笔编码为本地确定性夹具（各组总计 1 次），不是公网冷请求或生产 P95。检查原 XML 中各历史模式的起止标记、HTTP、写入计数，不混入单历史专项数字。当前候选仍有共享原件付款主体失配且派生表形态同时损坏的完整性边界；已交下一候选验证，性能不凌驾于原件授权。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d252/worker-evidence.tar.gz`。

- D253（§4.3/§6，完整性优先）：候选 `e73c43e9abcfdeec777f6c1ee0cf24dbf1b770ea` 增加从原报价确认内嵌特征路径。在共享原件的付款人绑定被改变、且派生记录同时将 preparation_sha 置空并把 resolved_sha 改为 envelope_sha 的组合故障下，原件不可解析，单页和完整估算均拒绝；恢复原付款人和派生值后可读。没有取消其他完整性或选样核对。106 项通过，0 失败/错误/跳过，222.398 秒。1025 稠密历史、签名环回、每组 30 次串行热请求：内嵌/共享单选 P95 **444.207/250.926ms**，108 候选批量 P95 **468.482/267.146ms**；内嵌单选明显慢于 D252 的 224.369ms，仍保留检查，仅该夹具达到 500ms 热单选目标。首笔为确定性编码夹具，非生产冷网关。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d253/worker-evidence.tar.gz`。下批改用 1025 次应用 READY 增量发布替代测试批量填充，另验投影写故障后回滚再试；未发布。

- D254（§4.2.4/§4.3/§6，真实增量写通路）：移除稠密测试中整库填充派生表的专用 SQL；内嵌/共享两组各 1025 个样本逐个从 WAITING 走实际 Economy 刷新、源特征复核、CAS、修订与派生行共同提交；每件一笔事务，不在用户请求里回填。测量输入使用合成的单项工具操作，非真实用户或设备计量质量证据。总刷新 10.723/9.441 秒，单样本 P95 13.272/12.254 ms（包括等候及提交，并非额外写入的净成本）。在既有 65 成员专项注入数据库拒绝派生行写入，证明 CAS 和修订同时回滚、待办仍在，恢复写入后重试成功且不重记。以这些实际发布的特征行走签名 HTTP，各 30 次串行热样本：单选 P95 内嵌/共享 443.427/235.941 ms，108 候选批量 482.408/265.245 ms（内嵌批量最大 508.209 ms）；均保留来源组合故障拒绝、原金额和幂等回放。本候选 `394869f5aa2644ed7381b945bf890f36364ac30e` 106 项通过，0 失败/错误/跳过，221.661 秒。证据 `/home/isp/tasks/cyf-recommend-budget-1123/cyf-rb-1123-d254/worker-evidence.tar.gz`。不把环回单并发/合成编码器数字当生产保证；开关未启用。

- D255 → D256（§4.3/§6，预算观测）：D255 缺少 Economy 已有重定价异常类型的 import，15.772 秒编译失败，专项未执行；D256 只补引用，保留原失败和全部断言。候选 `cb9610326d44d51202dd754c889042910758ced6`，指定 worker 229.329 秒，106 项通过，无跳过。每次实际估算、每个实际派生读取页各一个观测；仅记录固定 outcome，不记录正文、向量、报价或用户标识。两种原件分别核对命中、末页、损坏、缺行与来源失配；回退权威源和异常传播不变。隔离签名 HTTP 串行热态，内嵌/共享单选 P95 445.140/237.486 ms，108 候选批量 461.878/272.683 ms；不等于冷网关、线上并发或准确性验收。

- B90-read（§6，Agent 候选读取）：固定 `a5ae538d30723dad11e8d877dd431d23edd71361`，指定 worker 61.922 秒，131 项通过，无跳过。候选首读与锁内复核分别计时；只带 phase/outcome，读取前版本拒绝不产生事件，空集合与权限读取失败有独立断言。不额外查库，不把返回前复核移出事务。此次是服务与检索契约定向回归，未跑真实 ES 或线上负载；下列第 1 项剩余词法/向量/融合观测与隔离 ES 验证。

- B91-search（§6）：Agent 在实际词法/向量检索批次分别计时，覆盖检查不算检索；对非空候选的实际融合单独计时。HTTP 客户端夹具核验覆盖不足、PIT 在两阶段分别失效、编码次数和标签；同一候选在独占 ES 9.3.0 验撤权、代次、中文检索和并发。固定 `b19506d59d94bee75ae76f9e1605c93be1f83f0c`，132 项通过，72.037 秒。每格 30 次，并发 1/5/10：1 候选检索 P95 33.807/41.331/44.744ms，108 候选 35.414/55.498/58.280ms，六格无降级或错误。ES 负载用例未配置生产指标导出器；不是整接口、冷网关或准确率数据。
- D257（§6）：Economy 对非空实测报价写入计时（冻结/序列化到 SQL 返回，每批一次），不计为外层事务已提交，不在 Agent 或 mapper 重复计时。固定 `bed5c3b5e0f7e486e07a3d970781cb91a8ec03d4`，100 项通过，75.422 秒。独立 MySQL 在第二段 INSERT 产生唯一冲突时只产生一次 error，先前分段报价和共享准备一同回滚；40 项重试只产生一次 written，空写没有事件。涵盖确认/重放/关闭共享写后的旧报价读取。不改变报价、幂等或钱包边界。

- B92（§6，完整推荐接口）：在原签名 HTTP + 独占 MySQL/ES 回归中使用实际 Agent 观测点，未改业务、未请求网关。每个冷请求有独立授权事项和不同需求文本，事先准备同一已选版本的附件链接；不清缓存，不把单次首读复制成多个并发样本。固定 API `fdc5e343c338176eae409781a8376d32d04882e5`，96.987 秒，97 项通过。温度只指查询向量缓存，冷编码为确定性夹具，不是冷 JVM 或真实外网。以下每格 30 个请求，错误与降级均为 0，热编码 0、冷每格编码 30；热窗口共享事项、冷窗口事项各异，不以两组相减推断单次编码开销。

| 完整推荐 P95（ms） | 并发1 | 并发5 | 并发10 |
|---|---:|---:|---:|
| 1 候选，热 | 89.352 | 104.187 | 149.894 |
| 1 候选，冷夹具 | 51.633 | 87.824 | 135.529 |
| 108 候选，热 | 122.635 | 224.249 | 331.950 |
| 108 候选，冷夹具 | 124.402 | 175.745 | 363.725 |

  108 候选并发 10 热态：首读/复核 P95 为 150.035/109.086ms，词法/向量/融合为 24.807/39.036/0.222ms；各阶段分位不可相加。两组各另注入 4s 编码失败，10 个同键请求共享 1 次失败编码并全部显式降级；完整 P95 为 4899.772/4577.490ms，超出 3s 冷目标；每组打开的 PIT 从 0 最高到 10，结束归零。不能以无延迟的冷夹具对外宣称真实网关满足目标，也不能移除授权复核来提速。

- D258（§4.3/§6，预算完整接口并发）：复用签名 HTTP/独占 MySQL、每组 1025 个不同稠密历史、同事项不同幂等意图，新增 opt-in 并发 5/10，与同批串行对照。固定 API `e6a7d487924290b8f2d7c9cd36e977aec233aeb7`，248.325 秒，106 项通过。单选用真实候选授权查询；108 名册、前瞻执行配置、编码与历史成本为夹具，估算、事务复核、报价写入、重放均真实。每格 30 个新意图；新增 8 格 240 个请求均 HTTP 200、热编码 0，按候选校验 25 文或无配置无金额、报价唯一和同键重放，未新增钱包流水。不同意图不是同一请求的重复重放。

| 完整热报价 P95（ms） | 并发1 | 并发5 | 并发10 |
|---|---:|---:|---:|
| 内嵌历史，单选 | 438.316 | 704.252 | 1349.696 |
| 共享历史，单选 | 254.182 | 479.632 | 832.896 |
| 内嵌历史，108 候选 | 455.788 | 748.780 | 1375.195 |
| 共享历史，108 候选 | 269.029 | 465.017 | 906.899 |

  **未达标**：500ms 是热单选目标；串行两种均达，但并发10两种均超，不以串行替代。并发10内嵌单选 30 次 prepare 累计 32.749s，lockSelected 0.093s，报价写入 0.073s；共享历史分别 18.958/0.069/0.076s。累计值会跨请求重叠，不是锁等待或单请求分位。先在 Economy 拆开并发窗口内权威源核验 SQL、行传输、向量解码及精确近邻的实际代价，再按瓶颈改；不跳过授予/修订检查、不截历史，不因同事项相同文本就跨请求复用已出报价。本轮未测真实冷网关与预测误差。

- D259（§4.3/§6，定界并发瓶颈）：固定 `8ed1e19c904b4ed83ee1e66382f3bbfcbeb08446`，246.530s，106 项通过。用单页独占探针绑定 MySQL digest，实际紧凑 mapper 和页/整次估算分别计时。每个 30 请求窗口均完成 510 次分页。并发10单选，内嵌/共享原件：DB digest 累计 18.626/2.440s，mapper 22.052/5.974s，页内恢复及校验（页计时减 mapper）11.175/12.474s，页外估算 1.403/1.310s。DB 时间与 mapper 重叠，mapper 中含传输、行映射、连接等待，不能把两者相减当纯网络；页外含精确近邻、选中证据取回与重定价，不是纯 kNN 时间。并发下 digest 返回行汇总偶有缺计，保留原结果，不用它替代客户端独立调用与业务断言。
- D260：Economy core 统一 V1 特征向量的字节编码；把原先 1024 次 float 写入摘要改为一次 4096B 大端写入，继续逐样本 SHA 校验。派生表仍写原格式，精确搜索、金额、回退、读写开关不变。独立固定摘要向量覆盖负零、最小次正规数、最大有限 float、Unicode、64 位文件长度及空/非空交付数；验证返回的字节数组被改动不会影响原特征。固定 `db5f101246985623e129f1bf238b861953b2507d`，275.803s，107 项通过；未部署或重编码。相同窗口的完整热单选 P95 如下（ms，每格 30 个不同意图）：

| 历史与并发 | D259 | D260 |
|---|---:|---:|
| 内嵌，5 | 636.393 | 684.766 |
| 内嵌，10 | 1304.021 | 1194.034 |
| 共享，5 | 454.491 | 424.590 |
| 共享，10 | 841.235 | 791.251 |

  D260 并发10单选的页内恢复与校验累计为 8.053/10.725s（内嵌/共享），均低于 D259；但完整接口并非每格变快，内嵌并发5本次更慢。两种并发10仍超 500ms。下一步分别处理内嵌原件分类的 SQL 成本和共享历史特征恢复成本；先验证减少重复解析是否与直接读取原件等价，包括原件丢失、付款人/引用变化、伪装成内嵌及派生损坏。不缓存权限、可用资格或金额，不缩短历史候选集。

- D261（§4.3/§6）固定 `d251fd685ac7f1178afaa27a1e94d216117a03b8`，262.598s，107 项通过。Economy 以独占的不可变 4096B 块恢复确认历史；精确近邻直接读 float，不经 1024 个 Float 对象构建列表再重新编码。保留原 List 相等/散列、SHA、大端格式，输入/输出字节不影响已恢复对象。非有限值、零向量、损坏原件仍不可用；不改外部 DTO/索引或训练数据。
- D262（§4.3/§6）固定 `fda1be84c66d05e68ff388be3001623f484b1bef`，227.169s，107 项通过。默认关闭的 Economy 页记忆只保存经原件确认的内嵌形态 SHA，不缓存报价、候选资格或权限；每次仍对当前原信封做 SHA。专项在同一页已记忆后，保持报价 ID 不变，将原件换为无有效准备依据的共享引用、同步更改派生摘要并冒充内嵌；分页与估算均拒绝。共享原件失去付款绑定、向量损坏、选中修订加锁与重放继续回归。未更动七表、旧索引或生产配置。

| 完整热单选 P95（ms） | D260 | D261 | D262（打开页记忆） |
|---|---:|---:|---:|
| 内嵌，5 | 684.766 | 656.406 | 380.089 |
| 内嵌，10 | 1194.034 | 1094.754 | 628.734 |
| 共享，5 | 424.590 | 354.552 | 357.691 |
| 共享，10 | 791.251 | 607.411 | 604.401 |

  每格 30 个意图，1025 条不同稠密合成历史，每次估算扫描 17 页。内嵌并发10单选，D261→D262 原件读页 SQL 的服务端累计 18.073→2.077s；共享并发10单选 D260→D261 页内恢复及校验累计 10.725→6.052s。累计不等于分位，不外推真实准确率或冷网关。是否达 500ms 看完整接口各格；默认不开新读策略。

- D263（§4.3/§6，精确近邻）：Economy core 对每次查询只展开一次查询分量、计算一次模长，保持每个样本原来的余弦累加顺序；逐条计算完整距离，堆仍按距离和样本 ID 排序，只在返回入选邻居时计算 DECIMAL128 权重。没有缓存金额或少看候选。独立全排序对照用 193 个输入（含相同距离及替换），在页边界与结束时逐项核 ID、修订、double 距离、十进制权重。固定 `ec7dc33499ce4208dd1203cc041c4e9f5bed3da0`，209.341s，115项通过，原件篡改、缺配置、重放及资金边界一同复验。相同 1025 样本夹具内嵌/共享单选 P95：并发5 395.375/346.651ms；并发10 622.887/656.637ms；108批量并发10 686.871/693.307ms。每格30，不省略失败；此次各格0错误。并发10单选页外估算累计 D262→D263 从2.027→1.568s / 2.163→1.446s，但共享单选整接口比 D262 慢，不视为并发10达标。下一步不要再以算权重为主要瓶颈；区分页内验证与数据映射，并用不同需求/文本摘要、不同文件元数据的合成历史复核收益，不能依赖现有夹具中相同非向量元数据的重复率或跳过权威校验。

- B93（§6.1，推荐效果验收）：离线报告在每个指标旁给出实际贡献分母的任务族数及最大单族分母占比，不输出族身份。避免把同族大量候选当作多个独立族；零分母输出 0 族、占比 null，不改变原 precision、Hit@3 或区间算法。离线定向 11 项通过，含同一留出集 HIGH 分母由两族按 3:1 贡献而 Hit@3 为三族均分的反例。此为评分工具验证，不是独立盲标结果。

- D264（§4.3/§6，异构密集历史）：原 D263 向量不同但文件/交付/文本元数据单一。仅改隔离夹具，使需求/输入/文本摘要按角色及事项独立生成，报价绑定和样本初始摘要均引用本事项特征。内嵌/共享各 1025 个真实 READY 写入事务，权威页逐行回读，每组 768 条有文件（用途、MIME、版本、大小变化），683 条交付数已知。独立全量估算与派生读结果一致；不改准入、校准、授权或计费规则。固定 API `5eab6bc6ee51c7455e8db33cec5109ed27255052`，SSH worker 211.542 秒、115 项通过，已核 XML/来源/摘要。签名 HTTP 每格 30 次、无错误；按内嵌/共享顺序，热单选并发5 P95 373.271/412.051ms，并发10 613.307/592.155ms；108 候选并发10 741.398/689.691ms。未达到并发10单选500ms目标。查询仍为无文件、交付数未知，非真实业务准确性；历史分布不同，不以跨批耗时差认定提速。后续定位页恢复与 mapper，以真实独立真值另验准确性，不在生产压测或重新编码。

- D265（§4.3/§6，带文件查询与阶段归因）：API `3de154041e89d54f40dedf3ecfe3b0057b165b34`，指定 worker 217.341 秒、115 项定向通过，已核 XML/来源/摘要。独立需求/输入/文本身份，使用一个历史向量和文件元数据构造已知最近邻，含明确交付数；训练尺度取独立首 64 条历史，目标样本在后页。两种存储均比对原件和派生估算，首选 ID、三条贡献（含修订、权重和重定价）及 25 文一致。这是 Economy 能力对照，不是留出质量或 Web 已知交付数。对 Agent 的 CurrentSnapshot 和 QuoteFeaturePreparation 核实：没有该结构化输入，正式入口维持 null。
- D265 串行单次全扫 1025 条、17 页，三轮热样本范围：内嵌 mapper 66–70ms、共享 69–71ms；元数据 JSON 解码约 10–14ms，向量恢复和全特征摘要复核约 61–63ms。分段不含测试断言等剩余工作，不等同并发请求墙钟或纯数据库 CPU。原签名 HTTP 热单选并发10 P95 内嵌/共享 616.538/590.535ms，仍超500ms；验证入口使用短时测试 JVM 配置，不改参数美化结果。后续优先查向量恢复/摘要两个子阶段，不优先缓存元数据；保持每页权威来源、完整校验及资金语义。

- D266（§4.3/§6，复核开销）：固定 `e497880470f5480f4fd9f834089c950895ecd977` 在指定 worker 218.411 秒，115 项通过。仅测试侧在真实 restore 之后按同一行重放构造/验证与完整 V1 SHA-256，逐行比对原件承诺；两个计时与原 restore 不叠加。每组 1025 条的三轮热全扫：内嵌/共享构造验证各为 17.5–18.8/17.0–17.6ms，摘要各为 42.7–45.3/42.3–43.3ms；原 restore 合计约 61–65ms。并发10单选 P95 614.179/593.526ms，仍未达标。选取低风险的 packed float32 验证热点做同夹具对照，保留原 SHA 完整性及金额选择；不把拆分阶段当纯 CPU 或生产测量。

- D267（§4.3/§6）：Economy core 仅对已拥有的不可变大端 float32 字节直接检查指数和带符号零，不再为验证逐分量解码；遇非零仍检查余下全部指数。未改 SHA、余弦、排序、元数据或 SQL，未跨请求保存向量。独立 Float oracle 覆盖双符号、256 个指数、4 类尾数及末位非有限值，原 golden / 异构查询 / 整页回退继续通过。API `7428d731d2e1fc57b9dcecd7ef998040ffe64e81` 指定 worker 228.105 秒，116 项通过。每组1025行三轮热构造/验证约 2.45–2.54ms（D266 约17–19ms），原 restore 合计约46–48ms（此前约61–65ms）。并发10热单选 P95 内嵌/共享 569.075/577.485ms，本次均较低但仍超500ms；不改短时测试 JVM，不把上述独立运行当生产性能承诺。

- W08 / W08r（§7，Web 集成）：同期 develop `28b514e5` 的工具栏及宽屏布局与推荐预算同改 BountyPanel/JuyiHall；Git 试合无文本冲突，两组件合成内容也与当前工作树一致。只在任务分支合并，未移动 develop、覆盖工作树或发布。合并候选 `94bd3fb6759755793bde4e4d782976d3ce4133ff` / tree `a36400df44962ecb3c28354947b4f756233f040f`。W08 增量传输因 worker 旧浅仓缺少共同祖先在取源阶段失败，未运行应用测试；W08r 用原 RemoteBuild.prepare 按同一固定提交取完整快照。指定 worker 四组推荐、工具栏、UX、组件行为测试 195/195，0 失败/跳过，22.190 秒（不含源码准备），报告 SHA `d09411bb1e0eec2c48375983c94c8abc612754b132eee0d84c78f4d0e47e64e6`。Vue 测试挂载有未解析 var-dialog 等组件警告，不替代浏览器验收或生产构建。

- D268（§6，失败记录）：原压测的应用数据源为 DriverManagerDataSource，不使用连接池；共同 starter 源码有 Hikari 5/15 配置，这不证明部署实参。候选 `c6ecbcecdf647de4e0c37a7ff74e40b9622746f1` 在同批保留直连和新池化对照，339.755 秒 **FAIL**；两条直连用例都在「每次 mapper 页查询必开物理连接」的新增测试假设失败。每格30个请求实际开150条，不是逐页510条；不把通过的池化用例算成整批通过，不据此调生产池。D269 改为在应用借用边界、真实新建边界分别实测，页数、选样、金额、落库和幂等断言保留。
- §6.1 离线预算覆盖报告现可区分无报价的两个来源：成功响应中的候选业务原因、未收到业务结果的 HTTP_ERROR/NO_RESPONSE（按该意图的候选数）。二者加上已报价数等于完整候选分母，独立于缺真值；未来未识别原因归 OTHER 不回显私有字符串。10 项既有离线入口定向测试通过，不改变报价或校准、未获得真实准确率。

- D269（§6，连接池口径）：API `1531e62345865086a5f1084c896984b36009c272`，指定 worker 336.866 秒（四套密集用例同批，超过300秒构建目标，未超600秒硬上限）；118 项通过，已核固定来源、XML及制品证据摘要。仅 opt-in 非生产比较，未更改应用数据源或参数。四组独立数据库、同样 1025 条异构历史，每格 30 次；直连/池化各格均保持510页、完整估算、唯一报价、无额外编码或账务。10并发热单选，内嵌直连/池化 P95 588.192/532.101ms，共享直连/池化 570.326/562.775ms。每格借用150次，直连各新建150条物理连接，池化仅新建3/5条；5并发热单选池化反比直连慢，不认定所有负载受益。连接建立次数已大幅降低但未过500ms。池化10并发单选累计 mapper 5.018/4.361s、页内恢复校验 5.280/4.443s（内嵌/共享，跨请求重叠）；不是单请求耗时。下一步保持同一源、热态和池口径，区分 JDBC 取回与结果映射、完整 V1 字节序列化与 SHA 本身，再决定是否值得改存取实现；不增大线上连接池，不绕过不可变报价核验。

- D270（§4.3/§6，池化样本同源对照）：API `a60821ca41145f4c2c33c6b38dadf7fd3ca0f4b3`，指定 worker 217.123 秒，116 项通过。对同一分页 mapper 的 BoundSql 与参数绑定，交替先后执行 JDBC / MyBatis，顺序、身份、元数据、向量字节、来源标志均逐行相同；另独立构造完整 V1 规范字节，单次整体 SHA-256 每行与权威承诺相同。串行1025行三轮热全扫：内嵌/共享 JDBC 总计约53–56/59–63ms，mapper 约62–65/68–71ms；JDBC executeQuery（含驱动缓冲/等待，非纯数据库时间）约40–43/47–49ms，取行 4–7ms。已备字节的一次 SHA 含实例取得与 hex 约46–48ms；原完整承诺约49ms，独立拼字节约3.6ms。两组计时是并列对照，不相加解释请求。池化并发10热单选 P95 579.838/555.105ms，未达500ms。没有证据支持为了几毫秒改掉全项目 MyBatis 或用较弱摘要；不改生产路径。

- D271（§4.3/§4.4，带附件的独立报价）：API `f87fdb711b389ae56d78958b947b469097cf35b5`，指定 worker 145.948 秒，115 项通过。本批只改测试。正式签名入口读取隔离 MySQL 的任务文件链接及版本，不读正文；首份冻结报价的需求/输入摘要、附件形态、未知交付数及完整估算与权威全页对照一致。重放不重复报价，不扣费。查询向量由夹具指定，非真实网关，不能据此推断预算误差。共享历史 1025 条、每格 30 次：单选/108 候选热串行 P95 为 179.649/206.987 ms，5 并发为 289.157/457.609 ms，10 并发为 710.176/774.766 ms（四个并发窗口均零 HTTP 错误）。高并发热单选仍超 500 ms；不能与不同输入的 D270 作附件开销的因果对比。

- **D272（独立服务进程基线，非负载结果）：** 在指定 worker 复核 D271 实物 JAR SHA-256 `0b6e1d0115d56250e971a20383b2fc90714f21b13a09f70021f16b6e10840e8e`，复用 D204 的断外网、私有挂载和 PID 隔离环境；实际启动自有 MySQL、Redis、LDAP、Rabbit 和该 JAR。使用独立 Java 进程、512 MiB 堆上限，未沿用定向测试的 C1 限制，健康 UP 用时 19.93 秒，匿名 POST `/agent/tasks/d272-absent/quotes` 返回 401，正常退出。此结果只证明能启动且拒绝匿名流量；不是可报价或时延验收。预检时 worker 有 4 个可见 CPU、约 6.2 GiB 可用内存（不是承诺配额）。原测试的 108 名批量授权名册与事前执行配置来源有替身，原隔离修复场景还暂停新准入；不能把同一 JAR 启动视为复现 D271 全路径。下一步用自有 OAuth 主体和任务验证正式权限及请求信封，再由正式授权/配置路径准备名册、固定价册和同组历史。带金额与落库逐一对照之后才测热 P95；不计匿名 401、不可报价或暂停响应为成功报价。

- **D273 / D273r（§4.4，服务进程内的用户授权和任务边界）：** 沿 D272 同一 JAR 和隔离环境，仅在测试实例打开新准入。首批因旧修复夹具的 `user_info` 只有四列、缺 `username`，准备私有账号时失败，未发报价。D273r 移除旧夹具的精简表和对应占位用户，按固定 API 源码建完整账号表，使用正式 OAuth 客户端登记、用户登录、授权码 + PKCE 和服务自身签发的 access token；不使用测试签名器、不注入登录态。实际换取令牌 HTTP 200，检查用户、owner、tenant 与 client 声明，再只带 Bearer（不携带登录 Cookie）调用报价。不存在事项、同租户同客户端的他人事项均返回 404 `QUOTE_NOT_FOUND`；自有事项提交过期任务版返回 409 `QUOTE_STALE`。三次均校验响应头及信封请求 ID；未以 404 单独证明鉴权成功。固定产物未重建、未改业务代码、未对外调用；本轮没有有效金额，不计出价覆盖或时延。接下来为同一授权用户准备当前需求、授权候选及输入目录，优先核对独立报价的正常业务信封；缺事前执行配置须确切不可报价，不手填价格或从事后结果补齐。

- **D274 / D275（§4.4，真实服务进程的独立预算、选择与重放）：** 沿 D273r 同一 JAR、OAuth/PKCE 和隔离 MySQL，夹具准备经正式代码校验的当前需求、自有身份绑定与空资料目录，未请求推荐。D274 未启用配置观测；D275 显式启用，使用固定源码的准备/观察/过期/准入/选择回执 DDL，通过 GET → PUT `LOCAL_ANSWER` → 同键 PUT → GET，验证只有一条选择回执、该事项准备行无测量、无首执行绑定。两批各自：未授权候选 404 且零次编码；首个有效取价经真实 Spring AI 传输访问隔离回环 `/v1/embeddings`（校验 model、1024 维请求与测试标题；向量为合成值）。没有设备配置来源时返回 HTTP 200、候选状态 `UNAVAILABLE/BILLING_ROUTE_MISSING`、无金额/quoteId，不是 0 文。相同幂等键再次请求时响应业务数据（含批次标识和时间）与库内唯一批次相同，累计只编码一次。未注入配置观测、未连外网或生产，未以失败/不可报价测热单选 P95。下一项：让同一受权候选经正式注册连接回传本次选择的配置比较，分辨来源有效而缺价册、来源与已校准组匹配且历史齐全两种结果，再复测实际金额与延迟。不把选择回执或事前比较当成执行计量。

- **D276–D278（§4.4、§6，在线配置探测和故障隔离）**：在同一事项上把自有 OAuth 用户、其已绑定承办人和一次性安装配对，API 实签设备会话，经正式 WebSocket 注册。首轮仅见注册 ACK，随后 `durable_session_ready` 监听器读不到夹具所需的命令/技能表而拒绝；没有把 ACK 当作可用通道。补齐原 DDL 后 D276r 的可选能力目录故障却在 `protocol.error` 中返回 `E0`。源码表明该分支直接采用异常消息，有将内部详情发给设备的风险（不宣称发生生产泄漏）。D277 仅在 Chat 的能力目录发送处固定错误码 `AGENT_CAPABILITY_INDEX_UNAVAILABLE`、公开消息及内容无关的诊断；不放松注册、不改全局错误编码或预算模块。API `b980833523a2c3486e5920830bce5784060c6094`：指定 worker 46.872 秒、104 项通过；定向注册回归验证消息不含私有异常文本、关联 ID 不变、注册未被撤销。
- D278 核对上批同一 JAR `6739cef850adda4580d78877eeb010b58f53a70eaae9480b7fe355674f371952`，在隔离服务进程实收上述独立错误后，同一连接仍收到选择 `LOCAL_ANSWER` 触发的配置探针。测试设备核对目标及会话代次、输出合同，按原请求/消息 ID 回**无配置**；核实探针绑定数据库冻结意图摘要，服务记录该设备的第 1 个不可用配置代次，无有效配置测量。独立报价仍为 `UNAVAILABLE/BILLING_ROUTE_MISSING`，重放和唯一批次一致、单次环回编码。不是实际 Runtime 配置测量、真实金额或性能达标。下一步复用 Runtime 已验证的只读配置比较，将实际比较器接到该在线探针；不得手填有效摘要或把“设备在线”当作有价册。

- **D279–D280（§4.4、§6，正向配置）**：沿 D277 API JAR 和 Runtime `48bc4e865af4bb27cd7e062cabc7b8e45d4f558c`。D279 在新隔离库捕获显式选择触发的真实探针原字节，分步回放到 Runtime 正式消息适配器与实际原生配置比较器。D280 使用新库、新安装会话，先用私有环回 TLS、真实 Codex 二进制及工具链完成 Runtime 就绪测量；再经同一已认证 WebSocket 实时收取新探针。测试传输桥只交接原帧和回包，正式比较器读取本次输出合同生成配置；未手填摘要。正式适配器回包与原请求/消息 ID 和意图一致；配置比较期间未调用模型 HTTP、未受理执行命令。数据库核对测量原件 SHA、配置字段、设备/会话四元组、代次与 profile SHA、非空票据及无首次执行 ID。该证据覆盖真实 API 和比较器，不是完整线上 Runtime 客户端或生产设备验收。
- D280 无私有参考路由时仍返回 `UNAVAILABLE/BILLING_ROUTE_MISSING`，无金额或 quoteId；未授权候选 404 且无编码；合法首报及重放共一次环回编码、同一冻结批次。源码核对：Economy 的 `PinnedReferenceRoutes` 启动时加载按 SHA 固定的私有清单，按 tenant/client/owner 和实测配置精确匹配；不是缺表，也不应在 Agent 或 Runtime 添加默认价格。下一批按同一实测配置准备私有路由，先区分缺基线，再加有效校准、价目和整事项历史，验证非零金额及重放无扣费；当前不宣称达标、切换或上线。

- **D281（§4.4，参考路由已命中但无基线）**：隔离 worker 复用 D277 JAR、D279 固定的 Runtime 源码，新库、新会话。以同一原生 Runtime 的就绪测量及已捕获的测试输出合同生成精确配置，在 API 启动前加载绑定租户、客户端、所有者的私有参考路由清单及其 SHA；在线探针独立计算的 group 与事先测量逐字段相等，未手填摘要。用候选 DDL 建立空校准目录并核当前指针行数为 0。合法首报及重放均为 `UNAVAILABLE/NO_BASELINE`，无金额或报价 ID，数据库只有一个批次；越权候选 404，合计一次环回编码。与 D280 的无路由对照，证明不是因底层缺表而猜出的业务原因。
- **D282（§4.4.1，断线与重放）**：另起隔离实例。在有效测量及 `NO_BASELINE` 首报后关闭测试设备连接，轮询实际数据库直至同代次配置序号为退役哨兵、profile SHA 为空。此后同 key 仍返回原批次完整结果；同任务同候选换 key 则返回 `BILLING_ROUTE_MISSING`，不再使用断开设备的配置。核对两条冻结响应，三次合法请求共一次环回编码。退役属于 Chat 通道通知和 Agent 代次核验；不需要 Economy 跟踪设备或 Web 缓存价格。仅证明正常断线通知路径，不证明网络分区或全部受理节点排空。后续正向金额必须同时核同组有效校准、整事项样本、现行 token 参考价及所选修订；不能把 D271 的工具单价夹具当本次模型路由的价格，也不能把合成校准当上线依据。

- **D283、D284（§4.3/4.4，隔离服务可报价）**：沿 D277 实物和 D281 实测配置，对精确私有组放入测试专用校准回执、合成 READY 整事项投影及价目。不是从真实工作量得到的校准或准确率证据。按历史一次操作的互斥 INPUT 10000、OUTPUT 5000，以每百万 5/20 元计得 0.15 元、15 文；历史报价 999 文不参与计算。验证新报价落库金额、邻居样本和修订 1、校准摘要、唯一冻结批次及原响应重放；账本无流水、无该任务资金预留。D284 只把当前输出价换成每百万 50 元：原 key 仍 15 文，新 key 独立冻结 30 文。核对两份报价 ID、同一样本和校准版本、各自引用的价目版本及单次编码，不需重新比较配置或调用生成式模型。这里是正式服务消费合成投影，不是现场采集或供应商真实价格。
- **D285（§6，性能未通过）**：在隔离 512 MiB 堆 API 上以 1025 条同组内嵌合成历史实测，独立 OAuth 请求、单候选、无附件、默认非紧凑读取；只有一个与查询完全一致的向量。控制报价核 15 文、确切邻居、幂等。随后每次新 key，热编码，并发 1、5 各 30 次均收到预期金额，端到端 P95 分别为 **712.54、1216.19 ms**，均未达 500ms 目标。10 并发 30 次含 **20 个客户端 12 秒超时和 10 个非预期业务结果**（含所有结果的 P95 12013.31ms，不是成功服务延迟）。本批整体失败，未验证 91 份入库，不将客户端超时当作服务器未提交。窗口内第二个探针触发一次性测试传输桥的旧 correlationId 断言；另在调度取连接栈见 Hikari 等待 30003ms 时 total=10、active=10、idle=0、waiting=31。两项均有记录，但谁持有连接、是否嵌套事务、各自造成多少超时尚未证实。修好测试桥后用相同池、时限、负载采集持有/等待栈及库端活动，核超时请求是否提交；不延长生产票、不放宽真实比较或只统计成功请求。

- **D286/D286r（§4.4/§6，修正传输夹具后复现）**：由一次性交接改为同一适配器会话逐帧核请求、关联、意图和输出，探针序号独立，不复用上帧测量。D286 测试对端初次等候不足，尚未收到有效配置；D286r 只延长测试对端等待启动的时间，API 票据、客户端请求时限及 Hikari 参数不变。D286r 在 10 并发的第 2/9 秒取两次线程快照，均有 **10 个 HTTP 线程在 `DatabaseTaskPricingService.freeze` 为独立参考价事务借连接**。第二次探针已成功关联，仍有 20 次 12 秒客户端超时、10 次 `BILLING_ROUTE_MISSING`。按原幂等键摘要在返回时及 35 秒后对库：20 个超时中最后有 10 个已冻结不可用批次、10 个在观察截止仍无批次，不是 20 个均未提交。无账本流水。
- **D288（Economy 修复）**：估算和邻居计算是编排方法，不应在读历史与取价事务间保留 JDBC 连接。两个入口改为显式拒绝实际事务，不用 `Propagation.NEVER` 给整个编排建立 Spring 同步上下文；各数据库读操作结束释放其连接，价格仍由原可重复读事务冻结，写入仍锁当前配置、校准头及入选样本。新定向回归经 Spring 事务代理和真实 JDBC 读，取价前检查无线程绑定连接，实事务调用两入口均拒绝。API `c1170ce0ac50952c001f13537954029f48f95b53`，指定 worker 138.189 秒，115 项 JUnit 通过（0 失败/错误/跳过），分层与 fresh JAR 通过；JAR `f38a20b960eb932bfc215b0fd2e16d16ca12bb8b4c817061f9d93a7c92939db7`。未扩池、未放宽票据或降级隔离级别。
- **D289/D289r（同负载验证）**：首次 SSH 握手未建立，核对无该批 worker 目录/进程，不记业务结果。复用核 SHA 的 D288 JAR，D289r 对同一合成历史分布（1025 条、单选、无附件）测真实签名 API。用各自新 key，热 1/5/10 并发各 30 次均收到 15 文，90 个 key 均落库 `AVAILABLE`；含控制请求总计一次环回编码、无账本流水。P95 **739.22/1174.62/2119.47 ms**。10 并发采样从取价借连接变为 MySQL 历史分页读取。本批解决了先前复现的取价连接饥饿，未解决热单选 500ms 目标，也不证明任何并发下都无饥饿。
- **D290（同一 JAR 的派生投影对照，不改默认配置）**：仅在新的隔离库准备同一批合成历史的紧凑特征表并打开既有读开关。仍核原件及完整特征 SHA、不改变授权、邻居、价目或连接池。热单选 1/5/10 并发各 30 次 P95 **276.48/496.25/904.07 ms**，90/90 预期金额且逐 key 核对已提交，整个实例一次环回编码、无账本流水。数据库摘要实际记录 1547 次紧凑分页读取（91 次估算 × 17 页），第 2 秒库内同时看到 7 个投影 SELECT；第 9 秒的诊断在服务收尾后读已关闭连接而失败，不能据此描述该时刻数据库负载。前两格本批低于 500ms（5 并发余量很小），10 并发仍超标。不是生产默认开启、真实附件/网关、108 候选或完整真实留出精度的证明。接下来用相同投影验证带附件、批选、源件更新/失效和 10 并发重复窗口；拆分数据库执行/传输与应用解码成本后再决定优化，不跳过原件校验或截断精确选邻。

- **D291（§4.3/4.4/6，附件单选）**：复用 D288 固定 JAR 和隔离环境紧凑读取，1025 条合成历史中仅精确邻居有同形态附件。使用真实文件版本与关联元数据，不创建或读取正文；编码输入未带存储 URI 或内容摘要，快照核到附件类型、长度、版本，未猜交付数。并发 1/5/10 各 30 次，P95 **285.67/531.25/992.06ms**；90 个新键均报价 15 文且已提交，全实例一次环回编码，无记账。带附件后，5 并发也未达标。
- **D292（批选授权与部分不可报价）**：同类附件和精确历史；108 名有权候选中 1 名有实测配置、107 名无可信路由。加入越权项时整批 404 且未编码；合法批次逐项核顺序、批次、1 份 15 文及 107 个 `BILLING_ROUTE_MISSING`（无报价 ID、无金额），同键回放原结果。并发 1/5/10 各 30 批，P95 **323.13/604.79/993.47ms**。90 个新键按批次及全部成员核对，零记账。这不是 108 条均可报价路由的性能，亦不是业务覆盖率。
- **D293/D294（同 JAR、分别新建隔离环境，各三个连续窗口）**：带附件单选，并发 10，每窗 30 个新键。仅 D294 打开 Economy 既有 `history-inline-shape-memo`；每窗仍查 510 页、返回 30750 行。关闭时三窗 P95 **1158.56/940.21/826.89ms**，打开时 **825.34/501.46/533.02ms**。对应分页 SQL 每窗累计执行时间由 **16.648/15.714/14.726s** 降到 **1.551/1.389/1.621s**；MySQL 进程 CPU 秒由 **5.40/5.34/5.32** 降至 **1.14/1.07/1.05**。每批 90/90 新键都冻结 15 文、无扣费。累计 SQL 时间不是单请求耗时；即使 SQL 成本降低，三个窗口端到端仍都超过 500ms，不能判性能验收通过。
- **D294 正确性与职责回读**：Economy 每页仍读当次资格、核原件摘要并验证派生特征；记忆只用于相同摘要的内联结构判定。隔离库损坏精确邻居的向量后，新键从权威报价恢复同一样本/修订和 15 文；只提升证据修订而不更新投影后，新键排除该样本并返回 `OUT_OF_DISTRIBUTION`（无金额、无报价 ID），旧键仍重放原批次，整个实例仅一次环回编码。未改生产开关、聊天索引或 Agent/Chat/Runtime 职责。下一轮在相同完整分页、资格与原件复核下定位剩余耗时；先区分结果传输、特征恢复、精确选邻和冻结写入，再决定是否改 Economy 实现，不跨请求复用资格或报价。

- **D295（隔离进程 CPU 定位，§4.3/6）**：沿 D294 的固定 JAR、开启相同结构记忆，附加只启用 `jdk.ExecutionSample` 的短时 JFR（只输出聚合类/方法计数，不保存原始记录）。三个 10 并发窗口共 90 个新键均冻结预期 15 文，修订撤回、损坏回退、旧键及零账本复核通过。572 个执行栈抽样中，566 在 HTTP 线程，453 带 Economy 栈；最深 Economy 帧分布含 `projectedPage` 164、特征摘要 55、余弦计算 53、打包向量有效性检查 40、打包分量读取 33、批次提交 31。不是 wall-clock 占比，也不能把 164 个分页外框样本全部归因到 SQL。带采样 P95 1518.61/590.76/591.74ms，不与无采样性能门槛混用。
- **D296（Economy core 变更，待实证）**：在特征已验证、游标和代次已校验且样本计数已增加后，若任一非负结构距离分项单独严格超过校准半径，完整距离数学上必超半径，故省去该样本的 1024 维余弦计算；其余样本维持原浮点加法顺序，不用近似索引，不少查资格/原件。新增回归分别覆盖无限和有限分项超限、入选边界相等、最小样本计数及权重；保留原全排序对照。源码候选 `c73d3894d6620b6b82751456cb826412203fa788`；从源码变化不能推导已达到 P95 目标，须正式构建及同负载无采样对照。

- **D296 验证及 D297 同口径对照**：固定源码和指定 worker 正式构建 89.051s；116 个 JUnit 零失败、错误及跳过（含新增结构分项半径边界、原全排序 oracle、MySQL 事务保护），`validateLayering` 和 fresh `bootJar` 成功；JAR `c92c69809811606d947f923a1e80b5f21aa205952f8965f5cc6d59becbb66c69`。用该 JAR 重跑 D294 带附件、1025 历史、单选、相同开关的三个连续 10 并发窗口，不启用采样；P95 **734.07/477.64/411.05ms**（D294：825.34/501.46/533.02ms）。每窗仍 510 页/30750 行，90/90 新键冻结 15 文，派生损坏仍从原件恢复；修订失效新键拒绝，旧键回放，不扣费，只一次环回编码。后两窗低于 500ms、首窗未达；这是大部分历史在结构上可排除的一种分布，不证明同形态历史、业务混合并发或真实网关达标。下一步区分无法提前排除的同形态路径与投影恢复成本，再判断后续优化。

- **D298（同形态排除上轮有利条件）**：同 D297 正式 JAR、1025 条历史，全部绑定与查询相同形态的附件和未知交付数，独立算每条承诺；1024 条干扰向量与查询正交。单选三个 10 并发窗口，各 30 个新键，P95 **799.78/567.40/544.73ms**，均未达标。损坏派生向量时仍恢复原件；唯一精确样本证据修订撤回后，新的请求转选余下等距样本中独立算出的最小 ID，旧键返回不变。与 D297 的不可报价不同，这是剩余样本仍在校准半径内时应有的行为。
- **D299（同形态稠密余弦、重定价对照）**：保持同一精确样本，使其余 1024 条特征各有 1024 个非零分量，以首分量区分更近/更远；较近组的实测 OUTPUT 单位数另设为 10000。并发 1/5/10 各 30 次 P95 **157.68/337.62/587.19ms**，每窗 510 页，全部新键核到 15 文。损坏派生向量仍按原件恢复；撤回精确样本后，新键按余弦及 ID 选中较近等距组中的预期样本，并按其不同用量重定价为 **25 文**，而非沿用原 15 文；旧键仍回放。无账务、全实例一次环回编码；合成分布不作为准确率或覆盖率。
- **D300（同形态稠密负载，定位分配）**：只在隔离服务附加 CPU 栈、抽样对象分配及 GC 暂停 JFR，不记录内容，输出聚合后删录制。10 并发三窗共 90 个新键均正确，撤回/回放及零账务再次验证。472 个执行样本中 469 在 HTTP 线程；最深 Economy 帧含分页 149、余弦 59、向量分量读取 31。565 个 HTTP 分配样本的加权估算约 2795MiB，byte[] 约 1846MiB；驱动读包约 723MiB、Blob.getBytes 约 339MiB、原生包取字节约 228MiB、不可变向量构造约 208MiB。34 次 GC 暂停累计 202.55ms、最长 29ms。这是跨线程抽样分配量而不是堆占用，不用它推断单请求 GC 耗时，带探针时延也非验收成绩。
- **D301（按 §4.3/6 改 Economy mapper，待正式验证）**：`compactHistory` 的固定小向量通过本查询显式构造器映射走 `ResultSet.getBytes`，避免默认 JDBC Blob 中转。资格和原件 SQL 谓词不变，仍交给同一恢复器核维数/有效性/承诺；不取消不可变副本，不改驱动全局类型注册、Actor、Agent 或 Runtime。固定候选 `a667970ee2bd20be61b16aa07a911432949bb7fe` 已提交指定 worker 构建，定向加入内嵌和共享历史逐行直接 JDBC 对照；还须在同负载实测是否真减少分配和时延，不能把 339MiB 抽样权重直接报作节省。

- **D301 验证 / D302 无探针对照**：指定 worker 固定源码构建 227.045s，118 个 JUnit 通过，含内嵌/共享紧凑页对 JDBC 行值及字节的对照、带附件报价和事务用例。JAR `53ab6be50d7cfff06df30a4add19f7acb8b8f41397822bc8a84f7d1051d4def5`。复用该 JAR 及 D299 同形态稠密夹具，单选并发 1/5/10 各 30 个新键，P95 **153.12/318.76/543.88ms**（D299：157.68/337.62/587.19ms）；仍每窗 510 页/30750 行。90/90 新键冻结 15 文，派生损坏能恢复、撤回精确样本后新键切到独立预期的次近样本并改报 25 文、旧键不变，仅一次环回编码且无记账。10 并发仍未到 500ms。
- **D303（同 D300 探针，不与无探针 P95 混用）**：HTTP 线程有 553 个分配样本，估算总权重 2411MiB（D300 为 2795），其中 byte[] 1404MiB（此前 1846）；`Blob.getBytes` 不再在前十，读网络包路径仍约 661MiB。GC 暂停 30 次、共 184.15ms、最长 25.99ms。三窗 90 个新键金额及故障回退/撤回/重放再验通过。抽样排行榜消失不等于该路径零分配，独立运行的 GC 次数与分配权重差也不是节省保证。本轮不扩大映射改动到其他 BLOB，也不以此调大生产堆或连接池。

- **W09 / W10（§4.4.1，核对报价不能换掉手选人）**：沿真实 Vue 挂载组件选择吴用（非默认推荐），模拟详情核对返回同 ID、同版本的新对象，并提供仍需显式重取的 STALE 状态。W09 仅加回归，worker 真实复现：预期“确认由吴用承办”，却变成“确认由林冲承办”。原因是 BountyPanel 的监听器返回新数组，同版本对象替换也触发清空手选。W10 只在该组件分别监听身份、授权代次、事项 ID 和版本四个标量，既不改变实际边界切换时的清理，也不把 UI 选择当作后台授权。回归同时断言：同版刷新不发新预算、旧价不可确认、点击重新取价才为吴用发 `renew`。固定 Web `a99c8d3b11b7af66d6ee618bd915214c99564cda`，指定 worker 四组 195/195 通过，0 跳过，12.730s，报告 SHA `2aeae7a70bb5d8bd992ec57839f21116ab73bc5b35686a6b30c41ed7347f67ac`。这是组件行为与相关定向回归，不替代真实 API 浏览器联验或生产 FULL。

- **D304（§4.3/4.4，两位可报价候选的测量来源）**：在同一隔离 API/私有 MySQL，使用两套一次性安装登记、不同候选/主机/运行实例和各自的会话。两次正式选择经 API 发出各自的探针；两套独立 NativeExecutionProfileRuntime、临时 home 和回环 TLS 上游，分别使用 medium/low 配置，由固定 Runtime 的比较器产生两个不同的执行配置摘要。逐个核对意图、回包、设备栅栏、配置代次、测量摘要及尚无执行事实，再以各自已测配置绑定两条 Economy 私有参考路由。两边都未发模型 HTTP 请求。这是两套独立隔离会话及测试传输桥，不是两台生产设备，也不是向 API 手填两份测量。
- **D305（两路均可报价，不将缺配置算作覆盖）**：同 D301 JAR `53ab6be50d7cfff06df30a4add19f7acb8b8f41397822bc8a84f7d1051d4def5`。两个配置各准备 1025 条本组 READY 合成历史、单独校准和价册，提交倒序候选。首批逐项比对各自的入选样本、修订和参考价；API 规范化排序，同批次 ID、不同报价 ID，金额分别 15 文与 35 文。并发 1/5/10 各 30 批的端到端 P95 **220.55/386.31/697.78ms**；各窗 1020 页、返回 61500 行。90 个新键的响应和落库两项均核验，未记账、全实例一次环回编码。仅损坏第一组派生向量可从原件恢复；撤回其精确邻居后，新键第一项按预期次近样本改为 25 文、第二项仍 35 文，旧键仍为 15/35。此为两组批选而非单选 500ms 判据，也不是 108 个不同有效配置或真实效果验证。
- **D306（§4.4/6，跨候选原子性与失败范围）**：相同两路的独立隔离库。在写第二候选的真实报价表时注入数据库异常：HTTP 503，按事项核对批次、报价行及共享依据数均未增加；不把全局写失败降格成第二项不可报价。移除故障后 5 个线程用刚才的同键、交替候选顺序同时请求，均得到完全相同的成功响应，只新增 1 批/2 份报价；同键改成单选为 409。再只移除第二组的校准头：新键第一项仍 15 文，第二项明确 `NO_BASELINE` 且无金额/报价 ID，只新增一份可用报价；两份先前完整批次均可原样回放。全实例一次环回编码，无账本流水。沿 Agent 授权/意图、Runtime 只读比较和 Economy 价目/事务职责完成；未改生产数据、开关或部署。

- **D307（§4.3/6，精确向量读取）**：D303 的 506 个执行样本中，最深 Economy 栈包含余弦 70、packed 分量读取 24。Economy core 让单次搜索独占一个 float[1024] 工作数组（4096 字节载荷），从已验证且拥有不可变副本的大端 float32 视图绝对批读；不是跨请求向量缓存。普通列表逐项拷入；仍按原顺序以 double 累加范数与点积，距离、相同距离排序、权重及提交校验不变。新增盒装/打包、负零/极值/次正规数、重复读、错误尺寸和不泄漏可变源的用例；与原逐行全排序 oracle 一起核验。API `868157e2d0a82931c9e71e7180fc40c058f616b2`，指定 worker 119 项通过（0 失败/错误/跳过），分层及 fresh JAR，SHA `b849ea180cee104429b8c90521e077d9f0308ef419baf88084c8c052ae0dcb52`。构建 314.138s，超 300s 目标未超 600s 上限；报价 MySQL 定向组 176.15s（D301 为 174.35s），另有 baseline 编译 28.59s、bootJar 27.16s 等，不归因为网络。构建内嵌/共享十并发场景与此前各有升降，不能把局部优化说成全面提速。
- **D308（同 D302 正式进程口径）**：同形态稠密历史、单选、热特征、同 JAR 配置、无性能采样，每格 30 个新键。1/5/10 并发 P95 **137.12/326.96/445.25ms**（D302：153.12/318.76/543.88ms）。90/90 报价正确且已提交；每窗仍 510 页，修订撤回切到预期次近样本、派生损坏按原件恢复、旧批次回放、一次环回编码及零账务均复验通过。三格本次均在 500ms 内，5 并发并未更快；不是生产默认路径、跨主体混合或所有窗口达标的证明。

- **D309/D309r/D309s（§3.2/4.3/4.4.1/6，真实认证的多主体混合）**：为同租户同 OAuth 客户端的两名不同 owner 单独登录、PKCE 换令牌，用各自事项、权限、附件 ID、设备会话和私有历史，保持编码文本、配置代次、参考路由/价册相同。首次两套回环 TLS 使用不同端口，实际本地路由摘要不同，夹具在准备前拒绝；改为同一隔离回环端点后，第二次发现夹具只按 group 点数，把两人的 2050 条计为同一人的 1025 条，未进入负载。D309s 修正测试计数按 tenant/client/owner/group，不改应用过滤，实证每人本组 1025 条。两项目标都是共享同一执行/参考分组，但私有实测用量不同。
- **D309s 结果**：首读分别用对方事项、对方未对外开放的候选均返回 404 且未触发编码；随后两人使用**相同幂等键**合法请求，环回编码文本摘要一致但各自实际编码一次，报价分别 15/25 文，冻结的样本 ID 和校准回执均属于本主体。交错发出 90 个新请求（各 45），两人继续成对共享键值，并发 1/5/10 每格共 30 次，热单选 P95 **133.17/301.94/466.04ms**。逐主体逐键核对数据库完整集合与预期金额，完成后再持对方已提交键访问异主事项仍为 404；本人旧键原样返回，全实例仅两次环回编码、无记账。三格本次达 500ms，不等于所有租户或长时间高峰都达标，也不证明真实语义准确性。

- **D310（§6.1，推荐效果验收）**：核对离线评分器：缺失留出请求已拒评，不需要新建采集服务。发现完整名册≤3人且有适配人时，即使全部 UNKNOWN，Hit@3 也必为 1；总体无法区分排名收益。原工具新增空名册、1–3人、4人以上三组，保留详设总体分母及族级区间。定向反例覆盖3/4人边界、空名册、无适配人，修前缺分组，修后总体 1/2、大名册 0/1。离线工具测试 50/50；未改应用链路，无付费调用或部署。正式盲标仍缺，不能用此合成夹具宣称达标。

- **D311–D311t（§4.4/4.4.1，报价页面状态与签名 API）**：指定 worker 复用 D307 JAR、W10 固定源码的 `useHallTaskBudget`、Vue 和隔离 PKCE/MySQL/Runtime。前两次 409 后真实详情 GET 500，依次定位报价夹具缺少详情依赖的成员表、资金表；第三次提取固定 grant DDL 时把 SQL 注释内分号当结尾，建表失败。只补隔离夹具，不改线上模式或放宽错误处理。D311t：客户端版本高于服务端时真实 409 → 仅一次详情 GET，按回读不得倒退判刷新未成，不自动发报价；另起正确版本意图，15文报价提交后在测试传输层丢弃首次成功响应，显式重试两头（requestId、幂等键）及 quoteId 完全一致；换同版本任务对象并再 select 不另发送，明确 renew 后两头和 quoteId 均更新且仍为同一人。数据库恰两批、零账务，全程一次回环编码。此项用 Node 运行真实预算组合函数，HTTP 适配、选择及详情回调为测试宿主，不覆盖浏览器、完整 useHttp/useHallData 或界面交互。下一步用原页面与 HTTP 客户端验证真实版本前进及同版本手选刷新，继续单列效果/发布门槛。

- **D312/D312r/D312s（§4.4.1，实际 Web 数据与 HTTP 客户端接入）**：同 W10 / D307，改由原 `useHallData` 和 `createApi/useHttp` 通过真实 OAuth 令牌读详情、授权候选、发起报价、解码 409 并重新读详情。非零环境的 D312 未取得候选，D312r 定位为名册读失败而非空名册：同身份的详情 GET 成功，但候选 GET 未成功。固定源码的 `AgentExternalServicePolicyController.scope` 强制租户为字面 `0`；它与环境租户合同及独立报价入口不一致。**非零环境的手选链路未通过**。影响不止推荐结果展示，不能靠 Web 放宽校验、吞错或把真实租户改为 0。下轮将候选 GET 与同控制器政策管理接口分开核对，仅在候选入口复用已认证环境上下文，保留跨环境、异 owner/client、未授权候选拒绝及已有管理范围；不展开已冻结的全项目租户迁移。
- D312s 单独用隔离租户 `0` 作对照：真实候选页返回已登记者，取价 15 文；相同版本详情回读后报价 ID 保持，再次 select 不发 POST。在隔离库将同一事项权威版本从 0 推进到 1 后，明确重新取价收到 409，客户端仅发一次详情 GET，接受版本 1 并清除旧价，不自动为新版本取价。最终数据库仅 1 个有效批次、0 笔账务、1 次回环编码。是 Node 中的实际 Vue 数据层和 HTTP 客户端；版本推进为夹具注入，不是通过真实页面编辑，未验证浏览器按钮/DOM。本次未改应用、未部署。

- **D313（§3.3/4.4.1，非零环境名册修复）**：仅改变 Agent 的事项候选 GET，沿既有 JWT 身份核验及进程 `FixedTenantAdmissionPolicy`，tenant/client 声明必须与环境准入一致，查询使用进程租户和已认证 client/owner。名册服务仍按事项所有者及授权绑定查询；不放宽政策管理读写，不改 Web、计价、数据库或索引。API `ed2d840ab450f2b130bb2cc9e24e2fc189829f03`，指定 worker 60.558 秒，110 项 JUnit 通过、0 跳过；含签名非零候选、异环境、错误限定客户端、冲突 tenant 别名及管理拒绝、异主名册不可枚举；分层与 fresh JAR 均实际执行，JAR SHA `f55cc25f2eb9dc745b977dff0ab24dc66ce7deb80bda543262896508e271d3ea`。
- **D314（D312 非零原场景复验）**：复用上述 JAR、W10、真实 PKCE 和隔离库，不再使用 D312s 的租户0对照。另一 owner 的事项读取名册 404，本人候选 GET 成功并包含已入网承办人；原 `useHallData`/`useHttp` 完成 15 文取价、同版本重读复用、权威版本推进后 409 → 一次 GET → 清除旧价且不自动取价。共一批、一回环编码、零账务。非零环境这条手选数据链路通过，未验证真实浏览器点击、不同数据集业务准确率或生产切换。

- **D315–D315s / D316（§4.4.1，真实浏览器）**：指定 worker 复用 D313 JAR、W10 源码、已安装 Chromium headless shell 156、Vue 和 Vite；在无默认网络路由的隔离实例中挂载原 `BountyPanel.vue`，由原 useHallData/useHttp 调用同源签名 API。浏览器仅拦截试验页及静态 JS/CSS，业务 HTTP 不替换。首次测件构建未指定库模式 CSS 名称而停止；修正后首次浏览器初始化因库包遗留 `process.env.NODE_ENV` 未启动，不计通过。将夹具构建固定 production 后成功，最终测件 JS SHA `5d01eba9c0c77c06e81a0bbc1b934983bd1f9b645fc772bbc10983f373ffd1a0`。未改产品配置或组件。
- **实测结果**：1280×900 桌面单候选，点击事项和手选按钮取得 15 文，同版本详情回读保留原价及人选，点击重新取价后获得新报价 ID；事项版本推进后再点收到 409，原价消失且确认不可用。报价 POST 依次 200/200/409，DB 仅两批。390×844 窄屏另建独立事项和两名授权候选：先选无路由者，不能确认、不显示零文，再换有价者取得15文；同版本回读、显式重新取价及版本冲突结果同上。POST 依次 200/200/200/409，仅三批。两轮各一次回环编码、零账务、页面无未捕获异常。详情的同版本回读由测试宿主触发，版本推进由隔离库夹具提供，非预算子组件留空；未覆盖完整应用登录导航、需求编辑、确认写入或生产 FULL。可重复的预置、操作和判据见[专题验收入口](acceptance.md)。

- **D317（§6.1，预算效果验收）**：Economy 的留出误差和区间只反映已有配对的事项，不能据此知道事前名册有多少事项族完全未被代表。原离线覆盖报告增加 `familySupport`：列事前总族数、有报价、有完整真值、有同意图同候选配对的族数，不输出族名；未固定分族则为 null，不事后划族。定向反例中，两个有配对的请求只代表三族中的一族；同族的报价和真值落在不同观测上仍不形成配对。修前无此报告项，修后全部 51 项离线工具测试通过。变更限于评估工具，不改请求路径/定价、误差算法或准入阈值，尚无真实留出结果。

- **D318 / D319（§7.1，独立 JVM 报价停收）**：指定 worker 的隔离网络内复用 D313 JAR，启动一个开放、两个独立停收进程（各自端口及调度节点 ID），共享实验数据库。D318 开放节点已提交报价，但原令牌到另一节点时测试把非 JSON 当业务信封解析失败，不能据此判断是否停收。D319 按 HTTP 状态先区分认证：三个进程的公钥 ID 不同，同一原令牌到两个停收进程均被拒（401）；固定候选 OAuth `ResourceServerConfig` 每 JVM 生成 RSA，解码器直接依赖本地 JWKSource，不因夹具配置 JWK URI 而跨节点互认。此问题归认证模块，不改变 Agent/Economy 的授权顺序。
- D319 在两个停收节点各自正常 PKCE 登录同一用户并核对 owner/client/环境，逐个读回开放节点的完整原批次（15 文）；新键均为 503 `TASK_ASSIGNEE_ADMISSION_PAUSED` 且 `private, no-store`；原键改输入 409 `QUOTE_IDEMPOTENCY_CONFLICT`；异主事项 404。相对受理前只增 1 批、1 报价，整个窗口只有原报价的 1 次回环编码，零流水/扣费。证明业务幂等不依赖同 JVM，**不证明原令牌可跨进程或所有路由已停止受理**。未测生产拓扑、推荐/初始选择跨进程及旧设备实际排空；未更改认证、部署、数据或模型索引。

- **D320 / D320r（§7.1，推荐与初始选择的跨进程停收）**：在 D319 的固定 API、三个独立 JVM、原设备通道与隔离 MySQL 上，开放受理节点先实际选择初始动作、取得设备比较结果及 15 文报价。两个停收节点分别正常 PKCE 登录同一主体：本人推荐返回 503 `TASK_ASSIGNEE_ADMISSION_PAUSED`，异主 404 `RECOMMENDATION_NOT_FOUND`，不返回推荐名单；初始选择的 GET 和原键同输入 PUT 都与原回执完全一致，新键 503，原键改选项 409 `INITIAL_ACTION_IDEMPOTENCY_CONFLICT`。逐项核对原 JSON 信封、请求 ID 和 `private, no-store`。每个节点之后库中均只有一份选择回执、一条原探测票据和原测量摘要、无初始执行 ID；整个窗口只有原批次一次编码、零账务。D320 首次在发重放 PUT 前夹具把循环复用的字典作为 HTTP header 值而中止，不是产品拒绝；D320r 固定原选择键/版本后重验。没有改变产品、认证或预先放宽错误断言。本批不证明流量已全局摘除或全部设备均已排空。
- **切换前置核实（2026-11-25，只读本机）**：本机 API 虚拟主机磁盘配置 `/agent` 指向回环 10018；实时监听为一个 Java PID，进程打开的 JAR 与安装路径同设备/inode。该 JAR SHA-256 `a360e3c3e8347f694e98a31783d49491f126ebbccdccc7cf4087a69712ab6001`，其中 Agent service SHA-256 `c6ce9be07c5d987e53899063426b2a91223b66a73723a153a6f80317046924b7`，含旧推荐控制器，不含候选的 `TaskAssigneeAdmission`，Agent service 的 class 中也无 `pause-new-admission` 配置字面值。故**不能只给当前安装包加候选开关来切换**。按 §7.1 先隔离实际受影响入口，或先装兼容停收能力；不要阻断原件投递，也不要将入口拦截等同于业务幂等可读。本机取证不代表公网路由全清单或运行中的代理配置与磁盘配置完全一致，切换当天仍须复核。未发生产业务请求、修改配置、重启或部署。

- **D321r（§4.4.1，真实客户端与传输的编码失败恢复）**：指定 worker 隔离网络复用 Web W10 的 `useHallData`/`useHttp`、签名 PKCE、D313 Boot JAR、真实 Spring AI 传输和 MySQL。首次选人网关返回 429 → 预算 503 `QUOTE_FEATURE_UNAVAILABLE`；用户再试，网关 HTTP 200 但分别给 1 维向量、错误模型名 → 两次 502 `QUOTE_FEATURE_INVALID`。三个错误窗口 Web 均保持当前候选、ERROR、无金额；同人 select 不重发。逐窗口核网关累计调用 1/2/3、全库批次/报价/交易/扣费相对于请求前均未增。第四次显式请求收到有效向量，返回该人 15 文；四次 POST 的 requestId、幂等键保持一致，网关合计 4 次，只新增一批一价，零新增账务。D321 首次误把历史训练夹具引用的已解析报价算成本次新写，停在第一个错误窗口；D321r 同时核对本事项起点为空和全库请求前后差量，没有删旧行或放宽失败语义。只验证故障合同/恢复，不证明生产错误率、耗时或真实预测精度；未启用线上告警或调用外网。

- **D322（§4.4/§4.4.1，在途切换人选）**：指定 worker 的隔离 Chromium（390×844），W10 原面板、`useHallData`、`useHttp`，D313 完整 API、真实 PKCE 与 MySQL。先点有价 A，等回环网关收到编码并挂起，再点无路由 B。观察浏览器两个实际 fetch 的取消信号：A 已取消、B 仍有效，按钮禁用。网关放行前，以 JVM 栈形计数证实两个请求均已在报价特征准备阶段等候编码，仅保留计数。最终网关共 1 次编码，数据库两批分别绑定 A 的 15 文与 B 的 UNAVAILABLE（无金额）。两批都落库之后页面仍是 B 不可报价、确认禁用，Web 未额外发起第三个报价请求；无流水/扣费。此结果区分了 Web 放弃旧响应、Agent 合并在途编码和 Economy 接受两个独立取价意图，不把浏览器取消解释为服务端事务回滚。未启动生成式模型、未打外网；非全应用回归、非性能测量。

- **D323（§3.2/§6.1，纠正离线精度的输入边界）**：核对 W10 实际解析器发现，真实页面会拒绝没有引用的 HIGH 等级，而原留出评分器会把该行计入 HIGH precision，甚至可能报告 100%。先以无引用/不可展示引用反例复现；现仅在原离线评分入口核对真实响应中的引用数组、可展示字段和可用标志。非 UNKNOWN 评级无引用时整次运行不可评分，不删失败行或事后改等级；UNKNOWN 可空，允许无害额外字段。Web/API 无改动，不记录引用正文、不另设上线阈值。52 项离线工具回归通过；这是消除误计分，不是已取得独立真实标注或精度达标。

- **D324（§4.4/§6.1，防止一次报价虚增预算覆盖率）**：Economy 为每次新意图保存独立批次，各候选绑定各自报价；原覆盖工具却可能将同一 quoteId 算作两名候选均有价，或把两个不同意图引用的一批结果重复计入覆盖。先测复现 4 个失败断言，再让观察冻结、独立覆盖报告及预测对账复用同一身份核对：仅在合并同意图的 HTTP 重放后登记批次和有价项，不按金额去重，不把多个无价项的空 ID 当作同一份报价。不同候选同额同样有效，重放仍只算一次。54 项离线工具回归通过；不改在线金额、样本、WAPE/P90 定义或任何账务，不据此声称真实覆盖率已达标。

- **D325/D326（§4.4.1，在途编辑与报价提交竞态）**：指定 worker 隔离 MySQL、固定 D313 完整 JAR 和 PKCE，使用有正常计划摘要的数字事项 ID、已固定附件和 V0 的设备比较。原版本冷报价到达回环编码网关后暂缓应答。同一 owner 通过真实需求编辑 GET/PUT 更改描述、保留资料；另以原编辑键 GET 回读与保存结果完全一致，事项版本和需求修订均 +1，此时旧报价仍在途。放行后旧取价 409 `QUOTE_STALE`，本事项零新批次、零可确认报价/扣费。D326 进一步显式为 V1 新键取价，核对第二次回环编码才出现新描述，未使用 V0 缓存或旧设备比较冒报费用，返回 `UNAVAILABLE/BILLING_ROUTE_MISSING`（无金额、无 quoteId）；同键再读完全相同，不再编码。最终仅 V1 的一份批次、无可确认报价和账务。此轮不是直接 SQL 推进版本、不是浏览器编辑器验收，也不是持锁耗时压测。无需改变需求、编码、授权或资金模块职责。

- **D327r（§4.4/4.4.1，无价后显式恢复）**：在 D326 场景的 V1 无价后，先读到未选，再为同一候选显式固定 `LOCAL_ANSWER`。同一 Runtime 会话返回新比较凭据及意图摘要；原选择键重放不触发第三次比较。测量绑定当前需求修订 2、内容摘要与新选择，未执行模型或派发。重放原报价键仍无价，显式新键才取得 15 文，同键再读相同；V0/V1 共两次编码，V1 仅两个批次、一条可确认报价，零账务。15 文是隔离夹具结果，不是价格准确性证明。首轮 D327 断言误从 features 读取修订而失败，保留原结果；修正为核 binding 的修订、features 与 binding 的摘要及外层初始意图后 D327r 退出 0。

- **W11（§4.4，无价后的页面指引）**：D327r 证明同一承办人也可能恢复，W10 仅建议换人或联系平台。先在聚义厅现行原型 `scenario=assignee-recommendation&budgetReason=BILLING_ROUTE_MISSING` 的无价态增加条件提示，Chromium 宽 1440/390/320 均核对提示、固定方式后仍不可确认。仅在 Web 报价原因展示层同步「核对首次交付方式 → 配置就绪后手动重新取价」，保留仍无价时的退路；不自动选择、不改交易状态，不向其他无价原因推荐该操作。Web 候选 `6281e695d6d881cf6192faa940b02fd3131a04c1`，指定 worker 四套定向测试 195/195，20.4 秒，报告 SHA-256 `afed04dba6cd767c25f3fc4c12319df616850310eb04beb2ec0579180b763d15`。原型视口验证不代表小程序环境验证；既有实页联验证据属于 W10，并非 W11 生产包。

- **D328（§7.1，实际 Runtime 主体清单，发现未闭合缺口）**：只读绑定本机统一服务 PID、启动参数中的现用配置、工作目录与安装回执，核对 CLI、handover、chat delivery、inbox 四个安装文件与现行清单 SHA 相符。安装来源 `e66a66a60e23c108c3f3f1e3631d08eb269ace78`（Runtime 1.3.118）没有 `inspect-discussion-receipts`；其旧议事 flush 只检查旧 usage-pending 两阶段，不校验逐修订 ACK。实际 host 静态 3 个；同 host 的 format 2 托管日志 7 个主体中 3 个是静态别名，另 4 个仅动态托管。按正式主体键、静态 profile 绑定及 HostingControl 的路径规则逐个定位；三静态和四动态的 inbox 都存在，本次观察两组分别均为 0 个旧 usage-pending 记录文件及 0 个新格式来源目录。前后 journal 字节、服务 PID 不变；目录计数不是冻结窗口、不代表无执行或无待 ACK。没有读取用量正文、启动新会话、重投或改动服务。
- **开发问题（Runtime，暂不允许以该工具作全量切换证明）**：固定候选 `48bc4e86` 的 CLI 只在 `config.agents` 查主体，因此即便装上候选也不覆盖上述 4 个托管主体。下一批沿现有 HostingControl 的主体解析扩展同一个只读检查入口：明确静态别名和动态持久身份，以受控 stateRoot 定位；禁止输入任意路径、启动托管控制器或把漏项记成零。加动态主体正例、身份冲突/未知/缺件负例，并保留原精确清单及无副作用断言。无需改推荐、钱包或登录。

- **D329–330r（§7.1，补齐 Runtime 仅动态托管主体的只读回执检查）**：CLI 保持原命令；主体定位归 HostingControl 模块，未启动控制器。只读使用原 host 配置、同 host 托管日志及已落盘主体标记与 manifest，按权威键推导原 stateRoot。静态别名冲突、未知主体、未完成落盘、标记不符/丢失均拒绝；不创建目录、接管会话或写回回执。原议事投递模块继续独占逐修订校验，不在推荐、预算或业务请求路径增加扫描。
- 指定 worker：D329 定向 7/7。D330 将实际托管准备和安装夹具接到正式 CLI，首次 7/8（动态配置沿用 `/bin/true` 别名，CLI 读严格 host 配置时返回 78，未到达回执断言）。仅将测试配置改为实体路径，D330r `eaf3462ed648bb73c5bd3f216929b53026a75af3` 定向 8/8，无跳过。静态、仅动态各自从原收件、编码出口回环和七份持久回执走同一 CLI：原清单吻合退出 0，缺少来源/身份被替换、另有未确认来源退出 2；已接管静态保持原目录，未知、冲突不认领。未修改生产服务、未全量打包，不能替代实际停收、所有节点/主体/旧来源清单及在途排空证明。

- **D331（§4.4.1，固定三端同场联验）**：沿 D313 JAR（`f55cc25f…`）、W11 `6281e695`、Runtime `eaf3462e`。指定 worker 从对应 Web tree 生成移动 Chromium 面板，保留真实 BountyPanel、首次交付方式组件与 HTTP 编解码；仅无关子面板和登录 store 用夹具，原主体凭真实 PKCE 令牌访问。Runtime 从本轮固定 tree 提取代码，真实配置比较经原会话边界返回（传输桥与模型/费率数据是隔离夹具）。V0 在途改需求后旧价 409，V1 手选先无价；同一页面按 W11 提示点击核对、固定本地答复，组件实际 GET、PUT、GET，选择后仍只有一次页面报价且禁确认。新比较和数据库落盘均到达后，原键重读仍无价；手动重新取价才出现 15 文，可确认但未确认。两种不可变批次、一条可确认价、零账务；未触发模型执行或派发。面板 JS SHA `b535b17c873cbde5c3f33466759e2b07ddcf5b8dab32d557047a0f902bd5bbd2`，非全站包、非生产演练。

- **D332（§7.1，停收与原配置比较同时发生）**：复用 D331 三端固定输入；同一隔离库上加一个启动时已停收的 API 进程，同一业务主体另做 PKCE。移动 Web 在开放节点固定选择，原设备收到第二次比较请求后暂缓处理；在未生成回复的窗口，停收节点按原键读无价批次、GET 读已固定选择均成功，新报价、新推荐、新键 PUT 均 503 `TASK_ASSIGNEE_ADMISSION_PAUSED`，本事项仍只有一批，设备没有第三次探测。放行后同一会话返回与原票据及意图吻合的测量；旧键仍无价。Web 主动在开放节点重新取价，停收节点可按该新批次的原键回读完全相同的 15 文响应；只有两次编码、无派发/模型执行/资金记录。两个节点并存用于区分行为，不是全局摘流，也未检验执行用量 ACK。

- **D333/D333r（§7.1，原议事用量分修订跨停收节点收尾）**：沿 D332 固定三端和共享隔离 MySQL，保留原 API 签发的设备会话，议事派发、历史执行授权、冻结成员及合成响应为独立夹具。在同一设备投递进程，开放节点先持久确认 PLAN、SOURCE 与两版 REQUEST。独立检查设备已有四份 ACK，在停收节点用正常登录的新报价键实得 503；不更换设备会话，将余下三个 POST 路由到该停收节点。RESPONSE 在真实接收端 200 提交后，回环代理丢弃回复；设备按原 receiptId GET 查回相同回执，继续 SOURCE_FINAL、CAPTURE_FINAL。七个已持久回复逐一与设备文件和 MySQL ACK 正文比对相同；账本增一 attempt、一 revision，`PENDING_USAGE` 且人民币成本 null，原报价重放不变、未重新编码。此次无设备重启、无供应商真值，设备会话由测试父进程交给原投递夹具，不宣称已清点生产来源。D333 首轮沿用旧夹具的 executorOwner，与此轮实际设备属主不符，PLAN 和 GET 均 404；D333r 仅把历史派发夹具的执行授权绑定到本轮原属主，未放宽鉴权。

**本批之后的开发顺序（按责任层收口）**

| 顺序 | 责任与交付 | 完成判据 |
| --- | --- | --- |
| 1. 明确切换时的登录边界（§7.1） | 认证模块与发布清单核对实际签发、验签和入口拓扑。若要求旧令牌跨进程继续有效，先在认证模块处理受控密钥来源、轮换和账号撤销，不改 Agent 或 Economy。 | 将原令牌跨节点和重新登录后的业务幂等分开验；不以粘性路由或改客户端重试绕过认证。 |
| 2. 验证实际受理面及投递排空（§7.1） | Agent 核推荐、初始选择及报价的全部受理节点；Runtime 按原会话、原派发、原修订核对持久 ACK。 | 清单内无开放入口，原动作可读，未 ACK 另计；缺节点或缺原件不进入不可兼容切换。 |
| 3. 取得效果与时延证据（§6.1，可与前两项并行） | 推荐使用冻结候选、独立盲标，预算使用整事项分族的真实完结留出集；Chat 单列真实网关冷耗时。 | 分报 HIGH precision、Hit@3、WAPE、P90、可报价覆盖率与冷延迟；无真实输入/授权的项标未验，不填合成成绩。 |

**下一步对照详设（不新增中间服务）**

1. Agent 推荐：分别量候选首读和最终授权复核；在原检索层量实际词法、向量检索和融合，不把覆盖不足或未调用编码计作向量检索。沿同一 PIT、同一候选集，以定向服务测试和隔离 ES 检查指标、调用次数及降级结果。
2. Economy 预算：核对报价落库计时与事务边界；避免把相同估算按承办人数重复计时。不改变金额、扣款和重放语义。
3. 效果验收：推荐用独立盲标的 HIGH precision、Hit@3；预算按完整事项留出，分族报告 WAPE、P90 和覆盖率。缺真实数据时单列未验，不以合成样本代替。另测授权环境并发与冷编码，未授权不请求外部网关或部署。

**D243 后续实施顺序（待验，不是发布结论）**

1. Economy 迁移维护：隔离 MySQL 在全新及已写报价库依次执行 V1/V2，再显式复跑七表初始化器。源码发现专表两个不可变触发器命中基础校验器的名称前缀；先复现并保留原失败，再定责修复。验收同时覆盖未知/错挂触发器仍拒绝、专表 UPDATE/DELETE 仍拒绝、报价字节不变；不通过禁用触发器或放宽基础七表达标。
2. Economy 估算：沿相同稠密历史夹具拆测原件校验、传输、解码和精确选样；仅在隔离环境试验紧凑特征投影，不预设引入持久缓存。与现有路径逐项比对候选、选中样本及金额；涵盖修订、撤权、缺失/损坏原件，并量测写入成本与内存。正确性等价且热态耗时有收益才推进；不缩小候选集换延迟。
3. 效果与切换：推荐单独核盲标 HIGH precision、Hit@3 和冷网关；预算单独核多族整事项留出的 WAPE、P90 和覆盖率。缺真实样本则记录不可验，不用合成数据替代。按 §7.1 核全部受理节点和旧设备排空，再决定是否具备申请发布的条件。

- 后续先在 Economy 已有 READY 样本投影责任内验证按样本修订冻结紧凑特征的方案，用实际页读取区分原件摘要/数据库传输/特征解码；原报价缺失或来源验证不通过必须拒绝，不允许缓存覆盖事实，不能截断精确选邻。另有维护问题待隔离复验：原 V1 两个共享依据防修改触发器名称匹配七表校验器的保留前缀，可能使后续显式复检失败。不能放宽七表列/索引/六条触发器校验，不能在生产停用保护。
- 业务效果仍分两轨：推荐负责人以独立盲标核 HIGH 精度及 Hit@3，并另测真实冷网关；预算负责人以独立整事项留出核 WAPE、P90 及可报价覆盖。样本、实际模型调用授权或多节点排空证据缺失时分别保留缺口，不以夹具、单节点健康或缺失用量的零值补齐。
- D189 开发候选：API `60ab77cb04bc0f853c630e747286850d8fb1d61e`，控制面 `75a0b2b63bae0387a870bcb8e05ee3fc1a9a28fb`。按§7.1在同一条已提交、设备未确认的修订上增加 API 故障窗口：关闭实际 loopback 接收端；原 LOCAL 安装器在隔离目录启动失败，保留候选、拒绝恢复旧 reader，等待父进程核实 TCP 连接被拒、原件字节和账本计数；仅修复成功后重绑原地址，再走既有 Web/Runtime 前修及原会话重投。安装器单项在私有挂载命名空间的磁盘 /tmp 独立实测 1.301 秒通过。这只验证故障握手；截至登记时整批仍运行，不提前记作联合通过。安装 JAR/启停脚本为夹具，接收器为接入真实授权和 MySQL 的 HTTP 测试宿主，**非生产 Boot JAR 进程换装**。固定旧 Runtime D179/W07 对端，不代表 D188 新端已参加三端联验。
- D185 **整批 FAIL**（328.013秒，306项中1失败、0错误/跳过；没有可发布制品）。另一条报价→议事用例 `sameDeviceDiscussionFinalStillDoesNotProveMeteredUsage` 在 `verifyDiscussionInbox` 等 Node 子进程20秒超时，没有得到业务断言失败证据。Gradle timing 显示两项重型跨进程测试任务分别在批内26.58–249.13秒及57.72–183.67秒重叠，不能据此断定 CPU 是唯一原因。D186 API `08ece9ce58d983154db22ff97f9ff53e6fdeac97` 仅在指定安装前修夹具时用现有 Gradle 顺序约束分开这两个套件，不增加进程超时，不删测试、不改业务；用独立候选及全新安装目录按原入口验证，不能从 D185 单个联合用例通过推导整批准入。
- **后续开发顺序及责任**：① 发布控制面在既有锁内把前修策略、宿主完整安装清单和持久许可绑定同一候选；统一实例先检查许可与程序，再执行原有 validate，不改业务模块。验证断点恢复、宿主依赖替换与其他已登记启动入口，另测完整清单冷启动开销；未验证不切换。② 用同一待确认修订联演该安装事务和 API/Web；验收标准是同键重投、一次账本效果且无旧 reader 启动，而非网络只发一次。③ 推荐排序由独立盲标验收；预算使用真实、整事项隔离留出验收；真实冷网关耗时单报。②③不以本轮构建/夹具代替；没有样本或调用授权时保留未验证状态。
- `cyf-rb-1123-d178`，API `aeed06756a49b8daf447fd4600bb234a1c159f5c`，指定worker 344.155秒，504项JUnit通过，0失败/错误/跳过，分层与fresh bootJar通过。仅开发验证，未打交付包或安装；worker JAR SHA `c807b573c37af9fa9ee3ddba339e946317dc0ce5fecb6026c6e65e404a02279b`。同一故障窗口而非独立用例拼接：固定控制面 6accb41e8fd8f2daf9bc362705e5f91301a512c2、Runtime 6d152d8697c82b93f542e9e5cdbc30b5198db034（新改动只在对端夹具）、Web W07 a1b857a54a8efbd0ed7dc5614d2d528dc594a339 原包 b1352304711b2c35b424a05f10d6e1d69d311b2975c61ed96000b3a483c273aa（105540299字节、626文件），未重建。实际回环HTTP/API持久化RESPONSE后，第一Node进程在写ACK前退出；源目录仅4个先前ACK，库中5份入账回执、1份修订。原Web事务安装到私有站点，新index生效后注入外部验收失败，还原前代文件与记录；同包再次安装，由回环HTTP逐一验证index和全部JS/CSS。不变量核对整个设备目录逐文件摘要及MySQL计数，随后启动另一Node进程、相同授权会话从原store投递相同请求原字节与幂等键，最终7份本地ACK/7份入账回执，1个attempt、1份revision，费用仍NULL。网络上确有两次RESPONSE投递，只有一次账本效果；无重复模型执行。总耗时超过300秒目标、低于600秒硬上限。此用例并非完整服务升级：API为真实接收器/事务测试进程，进程恢复用固定源码而非主机Runtime安装事务，前代Web为夹具；没有生产激活、跨节点排空、实机重启或准确率结论。
- D174 `a1dcb8cae74b560888450340a49638d8774bf593`，指定worker 313.054秒，整批 **FAIL**。已回传279项、1失败、0错误/跳过；新增暂停点将/重放/取消及扩展的签名推荐、报价三条 HTTP+MySQL 用例各自通过，不登记整体通过。失败在议事跨代失联：保留原件、四份ACK与pending断言已达，但服务端只观测到末尾GET，没有断言要求的最后一次RESPONSE。仅凭服务端轨迹不能断言底层丢包原因。D175 API `5552e33d7ddf0b12cc6f40d20c2485e7e5317549` 修订首选动作受理并覆盖 GET、重放、键冲突及后台设备发送计数；Runtime `e9966a96a17b7d3649770667c0b121aa149c9723` **仅测试对端改动**，换代负例在真实接收端已提交且返回后、交给投递组件前故意丢弃该回执；其他用例继续在服务器直接断开连接。保留原严格轨迹及单账本断言。
- Runtime 事务已按现服 `current.json`、11月21日交接与原 `publication/stage/installation-result.json` 定位到 `/home/isp/tasks/cyf-regression-repair-1121.WAlVrY/install.py`（SHA-256 `384d0ab31a1b311057d9a47794e540e92d0fedfc37cb350ac2a9a38816859fde`）。这是绑定 `e66a66a6…` 的历史入口，**不是**本候选发布命令。第111–121行异常分支在旧服务已停、新程序尚未尝试启动时可恢复并启动旧程序，只看本机阶段与PID，不验证其他端是否已写新 usage/quote。发现的是向新方案复用的风险，不是现网事故。先适配原事务并用隔离目录验证两个失败点（替换前、替换后启动前）均不会让未经格式证明的旧读取器恢复，再做三端联演；本次未修改或执行主机历史脚本。
- D177 / D177r：控制面 `1caa52feea99fe56a16d229b588d81578d240dd5`。对绑定 SHA 的原 Runtime 事务提供 `ops/orchestration/runtime-forward-only.patch`（仅供精确原件的工作副本；未改历史实物或现用程序）。指定worker从真实源码的**停止、备份完成后**的事务段执行，真实文件移动、失败报告及原件核对；systemctl 和验证进程为私有替身。三处注错：前代移动前、两次移动之间、替换后启动前校验。每处旧逻辑都尝试启动旧reader；修订均保持失败，不恢复/启动旧reader，不删除待发夹具，分别保留实际程序位置。首轮2通过1夹具错误（缺STDOUT常量），保留FAIL；D177r三组修订前后对照全通过。不是全事务、更不是实机/三端联演，无法约束其他systemd启动入口、重启或证明真实投递一次。实际发布前还需把修订绑定至确切可安装候选、补锁内前修/真实未确认修订联演。
- D173（§7.1 双端安装失败窗口，未发布）：控制面 `cda3649ceac7e6927e8839edddb3c2b3b8f7a679`。指定 SSH worker 在磁盘私有目录使用合成制品、原安装事务、模拟公网校验和服务生命周期，两套原生模块共 73 项 / 16.370 秒，0 失败、0 跳过。同一用例先装 forward-only API，确认新版 Web index 已写入再令公网校验失败：Web 还原旧入口、资源与原回执，新 lazy 资源移除；API 仍是同一候选、安装记录和启停调用不变。只重试同一 Web 包可完成。未运行真实业务 API、Runtime 或浏览器，不能证明旧页写入被拒绝，不能当作三端切换验收。
- 后续开发顺序与验收（§7.1）：① Agent 的报价入口在 `TaskQuoteIntentService.begin` 已授权任务根、原批次 replay 后、准备特征前区分新受理；授权入口在 `assignLocked` 已提交动作重放后、首次分配前区分。推荐同样保留原主体和任务权限，不在钱包、全站 Web 过滤器或 Runtime 实现业务冻结。以签名 HTTP、数据库及编码调用计数验证：暂停时新请求无新报价/授权/锁款，原请求仍可恢复，待投递修订和取消不受影响。② 固定实际运行版本及节点，在无法证明旧节点也已停收、在途执行与投递已排空时不切换；用原 Runtime 安装事务和同一待发修订做三端失败及前修重投演练。当前 Runtime 安装记录列有来源及回退策略，但记录不等同可运行的隔离安装入口。③ 独立盲评、真实整事项留出及外网冷延迟仍待独立证据，不从安装演练或合成邻居推断。以上三项未通过，不作为上线依据。
- D172 控制面 §7.1：核实组合发布器原来没有把 forward-only 交给 API 安装器。首版控制面 `42f7c76efcc46bb7526e67d615b77e52d75c2acf` 的隔离故障测试失败，发现仓库协调器第二份 LOCAL 定义覆盖第一份，主动拒绝合法策略。修订 `3a9c2021abf7367a4aec938993e880bf28d28281` 删除重复旧定义并保留原鉴权/摘要/回退检查；不覆盖控制机现用 helper。指定worker用固定候选包和磁盘私有/tmp，在离线夹具运行6项编排与31项原生安装事务测试，全通过：兼容策略保持原绑定；forward-only 的候选启动失败时不启动旧 JAR、记录绑定和停止状态，同源重试后恢复。只读核对控制机当前协调器仅一份生效定义，能识别该策略；未安装、未重启，不是生产实测。Web/Runtime与全部三端组合演练仍单列。

- D170 API `a8cb9fb0e134868e0e85394c6bb0178b87ec76a2`：仅批内重复的完整编码使用共享原件；计价单选、非重复和规则报价仍内嵌。首轮专用Economy MySQL的临时目录缺父目录，启动前失败，未执行应用测试或产生JAR；修正夹具创建后以同源码另批D170r验证，不把首轮计为产品通过。
- 独立回读 D162 API `taskQuoteRegression` 的签名 HTTP 证据（不是 D165r 重测）：108 候选，热缓存并发 1/5/10 各 30 请求，P95 133.105 / 242.483 / 341.550 ms，均无错误或降级；使用替身编码器，不代表外网冷延迟或推荐质量。单选预算两个热窗口 P95 47.946 / 41.671 ms；108 人批量 P95 736.163 / 629.452 ms（各窗口 107 可报价 / 1 不可报价），不能把单选目标或合成价格正确性套到整批。已知批写减少了 SQL 条数但每窗口 3210 份固定快照仍共 143836890 字节；后续若优化持久化应在 Economy 内保留独立逐人绑定、重放和历史还原，不转移到推荐或 Runtime。
- D161 Runtime 测试对端 `0cd4c6b0a045c8470d147773916df3c91ef03edc`，与本批 API 同次运行。D162 已补同安装换代时的真实拒绝及本地保留（见上方回执）。不以安装相同替代来源授权。已定位运行问题：拒绝后每 5 秒重试并重新验封；D163 在设备后台单来源退避，不能把减少重试解释为已恢复。下一项在自有非生产磁盘量测多来源排队、验封耗时及吞吐。

**D156 起：接收端分批实施；不以设备落盘代替服务端持久回执**

| 批次与责任层 | 交付及验收 | 当前状态 |
| --- | --- | --- |
| D156a · Agent 成员归属 | 复用成员唯一键，以任务所有者、原 turn/dispatch、原准入摘要（不是 contextHash）和 captureId 做一次存在性查询；无新表、无回填。原准入写接口不变。 | API 候选 `286f4660870b8124769827b103e8610d0307861d`；指定 worker MySQL 正例及错所有者、错摘要、尾空格别名和空 capture 反例已通过。 |
| D156b · Chat 接收授权 | 在设备认证事务内组合原发送围栏、单承办、冻结快照和 Agent 成员查询；发送前、换代、替换派发不能收件。`contextSnapshot.facts` 是 hostedWire 从冻结 `factsManifest` 构造的，不能要求数据库 outbox 另存一份 wire。 | 内部授权入口已实现并经 D156b 定向验证；D157r 在开发候选中接入 POST/GET，未部署。 |
| D157 · API 与 Runtime 交付 | 复用 journal 幂等写及提交后关联；设备后台按议事来源投递。提交成功后模拟断连，GET 须返回原 receipt；不得让回复等待外部回传。 | API 收件入口与 PLAN 重放、设备后台及移交投递分别已验证；D161 已验证原会话下实际跨端提交后断连及回读，非换代恢复。核对 Economy 的 `NATIVE_RESPONSE_USAGE`：Runtime 与服务端以同一渠道及 provider response 定义逐响应身份；旧 CHAT STARTED/TERMINAL 另有观测键。两类不能直接相加；需用同一响应回放验证不会重复计价，不能为接入而伪造 workspace execution。 |
| 效果验收 · 推荐 / 预算分别判定 | 推荐独立盲标及有负载 P95；预算按整事项留出验证 WAPE、P90 和覆盖率，未核实覆盖、无真值或未获付费授权则报告缺口。 | 不随上述任一批构建通过而通过。 |

**D151 起：议事出口与效果验收的开发计划**

| 责任方 | 交付顺序与可验证的完成条件 |
| --- | --- |
| Runtime · 引擎配置 | D151 只提供只读文本引擎的计量配置，不启用真实派发。测试不提供主机凭据，验证仅写临时令牌、只走本次出口，拒绝原生执行、文件工具和非受限网络。普通聊天保留热复用。 |
| Runtime · 请求隔离 | 下一批从原收件记录取得准确会话键和派发键；专属引擎不得注册到 profile 的共享 adapter。连续两条派发、取消、关闭失败、重启分别验证：拒绝复用前一引擎或令牌，先停止接收、排空在途写入并核实进程及出口均已关闭，再移交同一会话历史目录。缺证据保持不完整，不能静默直连。 |
| Chat / Agent → Economy · 持久回执 | 用原身份事务、冻结成员和派发授权接收逐调用记录。验证断连重发不重复入账、换代/换派发不认领、原 inbox 归档轮换后至持久 ACK 前仍有绑定；完整样本资格只由 Economy 判定。上述条件实测前不宣告设备能力、不打开开关。 |
| 推荐 / 预算 · 独立验收 | 推荐盲标和冷/热并发延迟可以独立推进；预算须先确定报价前冻结的混合阶段分组并准备整事项留出。分别记录样本来源、分母和不可估项，不能把接口回归计作准确率验收。 |

**实测预算的参考路由维护（开发候选，不是生产配置变更）**

- Economy 的 `jia.economy.task-budget.reference-routes-file` 与 `jia.economy.task-budget.reference-routes-sha256` 默认均空。启用时使用受控私有文件及独立固定的整文件 SHA-256，启动时一次性解析；不在请求内读文件，不提供 HTTP 写入。两者不符、格式不合法或同一键重复，整份映射不生效并记错误，不取第一条兜底。
- 文件为 `schema=prepared-reference-routes-v1`、`entries[]`。每项 `key={tenant,client,owner,configuration:{version,executionSha,localRouteSha,toolSha,capturePolicy}}`，加 `channel,model,tier`。owner 是事项所有者而非承办者；无通配和跨所有者回退。v1 仅对应当前有完整计量适配的原生本地文本配置，计量口径 `MODEL_RESPONSE/INFERENCE/RESPONSES_TEXT_TOKENS_V1`。不把网关别名、报价参考模型或租户配置宣称为实际消费身份。
- 参考路由版本由路由语义决定，渠道、模型或计价档改变后不得沿用旧兼容组；价格另外从现有价目冻结。清单通过不替代覆盖策略审核、用量完整性、真实基准或校准通过。后台读到的比较结果仍须能在报价写事务内复验稳定修订；只持有回执或内存 future 不能启用正式报价。

**后续开发顺序与验收（按责任方，并行准备数据，不等于发布批准）**

1. Chat 对准确注册会话发送一次只读配置比较。Agent 定义内部接口；Runtime 比较本机已准备工具链。D106 用固定 Runtime codec 核对双向报文；不以 codec 用例代替真实认证连接、断连与换代验收。
2. Agent 接真实业务创建方：只冻结业务已经选定的初始动作，对已授权候选分批准备，不从未来执行倒推、不在任务锁内访问网络。验证开放式任务保持不可估，事项/材料/服务绑定或会话修订变化令旧结果失效。确认前依靠服务端可重验的当前修订，不把日志或远端回执当报价许可。
3. Economy 沿已有所有者隔离与校准收据接入核定参考路由；以获授权的真实执行及独立留出集验证覆盖率、低估率、WAPE 和 P90，并列出各自分母。缺样本、计量或许可不完整不报金额。不得用技术夹具激活定价。
4. 推荐单独验收：按详设候选规模分档测冷/热、网关超时降级以及完整响应 P95；独立盲标评估等级和覆盖率。不以构建耗时、ES 热夹具或一次真实 Embedding 响应替代这两组结论。不新增本地模型、不动历史记忆索引。
5. 合并/发布前核对 API、Web 与 Runtime 的精确版本及交互，在隔离环境验证真实认证、选择、独立报价、确认和重放；生产安装及上线后 FULL 分别留证。

- `cyf-rb-1123-d31`，Runtime `e26f869980742090bad8744e2ded5fa211da2f94`，指定worker 106.484秒，798项：788通过、10跳过、0失败。派发和事前比较共用安装包/工具链/网络规则测量；事前不创建执行目录、不启动模型，输出仅三个摘要及版本。该本地组件不签发授权、不核准计量覆盖或价目。 包SHA256 `357cb01ccdca7386f37de1d737ef7105f5856f174fb1d4bd296ec40754be847c`，未安装。
- `cyf-rb-1123-d32`，Runtime `633ca7c00e00114b79a40d7c772b924bad56625d`，指定worker 102.414秒，799项：789通过、10跳过、0失败。事前方法从实际profile读取模型、effort、网关身份和目录；只读重查本进程已验证CLI身份，拒绝伪造/失效测量，不在取价路径发起握手。尚非Agent端已确认配置。 包SHA256 `09e3c05601dfa9d92dcf48acabaa9669e4564d243be908c38739237eb26d425c`，未安装。
- `cyf-rb-1123-d33`，Runtime `a95fc34bafedc7c56f817458459eb390da0c830c`，指定worker 102.598秒，800项：790通过、10跳过、0失败。事前TASK比较和实际派发共用系统指令、技能包选择与输出工具构造。不接受私聊工具或未明确选择；定向断言确实执行，未打通API事前配置生产链。 包SHA256 `66221b853dbf333175a67d90dc6bbac62a4ab52f6f027d2ba2e32ce24e436481`，未安装。
- `cyf-rb-1123-c34`，Runtime `077b53f8be2205138b024534d03f8d6b61468e60`，指定worker 100.981秒，789通过、1失败、10跳过，无可发布制品。新增隔离发送夹具缺少原执行快照摘要，执行存储器正确拒绝写入，尚未到达HTTP。新候选仅补固定测试命令绑定，不放宽生产校验，另批验证。
- `cyf-rb-1123-c34b`，Runtime `2b50ed5070fb9abd7017c905e46aa221b3dbcfb8`，指定worker 103.750秒，800项：790通过、10跳过、0失败。同一隔离HTTP夹具验证7份修订ACK、丢失RESPONSE回复后GET原回执、移除本地RESPONSE回执后按原身份重投；模拟接收端，不证明真实MySQL仅记一笔。 包SHA256 `4f82aedebc335e48b882444c60c7cf07f77e1d3dfe56fc54319cfd0652b32093`，未安装。
- `cyf-rb-1123-d28` / `cyf-rb-1123-d28-r1`，同一API候选 `ebf17cb38cdfd0fe22bc0bdcf6ebe7e1709439ed`。材料关系列表后续页访问丢失归一为工作区不可见，推荐/独立预算沿各自公开404，存储故障不折叠为空或404。新增后续页撤权/故障与双接口MockMvc断言。两次worker SSH密钥交换被远端关闭，分别在plan-only、准备阶段退出255，均未启动测试；不记通过。先诊断SSH再验同一候选，不改用控制机或付费Flow。
- 下一批材料性能：由工作区在既有owner/file/version联合键上批读确切关联版本元数据；不取正文或存储地址，不用只允许ACTIVE的下载读取器。推荐与预算复用投影；缺版本仍409，不用最新版本替代。验收：老版本跨百条未选历史不增加查询页数、同版本双用途、跨owner、回收站与锁内末次复核；单独实测热P95。已在D29固定候选中实现，验证结果另记；不等于已证明P95达标。
- Web原型 W03 `515b56bf8b1329001a68761193a2c24fed36e15a`：唯一详情原型与文字规格同步。离线 Chromium（1280/390px）验证推荐中手选、预算错误重试、可用后确认、换人不可估算和离页丢弃；无模型或资金操作。未验证真实Vue/API联调。下一步按同一状态机接入产品；当前缺可信事前配置与合格校准样本，保持不可报价，不以演示13文兜底。
- Web产品 W04 `bc35815638d354e14adf67f2e44ede916c7bbda8` 已固定：Hall数据层发起单选预算，保留重试关联与幂等键；事项详情选择状态独立于推荐，确认只传预算返回的报价及批次绑定。四套定向回归与构建已交指定worker，尚无通过结论。补查：详情已打开时不能拿“能否再开下一层”当预算权限；好汉名册的旧快捷点将没有独立报价，应回到所选事项核价，不能绕过确认。
- W04最终 FAIL：35.569秒，262通过、1失败、2 pending；旧测试要求推荐中禁手选。W05已按详设改为实际点击手选、无预算不可确认，未放宽金额校验。
- Web W05 `ee8899cfe6a3618dfef46984439ea6af6091d351`：名册先回详情核价，不再直接确认；导航层级仅管打开新页，不禁止已打开详情取价。1280/390px Chromium原型实际从名册选择吴用、进入预算不可用状态，未派发；产品候选指定worker六套业务回归加公共基线，34.033秒，328通过、1失败、2 pending。失败为末层测试夹具在身份重置后未恢复，新详情按导航规则正确拒绝打开。两次失败均无交付包。
- Web W06 `256ed263cbae470c792d990225326c204a7dcd5a`：仅收窄末层导航测试夹具作用域，保留身份切换后重新打开的独立断言，已按归因矩阵送指定worker核验；未部署。
- `cyf-rb-1123-w06` 最终：指定worker 194.580秒，公共基线及六套定向业务回归共331项，329通过、0失败、2 pending。Web生产包回传并核验 SHA-256 `53a630d3291f2ffdd1f730f472230f61d33e469b89725b8cfa05611246c06364`；此前两次FAIL保留。未安装，未用生产数据验证接口或准确率。
- `cyf-rb-1123-w07`：候选 `a1b857a54a8efbd0ed7dc5614d2d528dc594a339`。先更新唯一原型及规格，在 1280/390 像素 Chromium 验证显式选择、未知结果重试和无报价禁确认；再接 BountyPanel 的当前授权候选与按作用域、事项版本、候选隔离的 HallInitialAction。仅按需 GET、显式 PUT，使用相同业务键重试，回执后 GET 当前绑定；不启动执行或自动取价。指定 worker 214.964 秒，公共基线及六套定向回归共 330 通过、0 失败、2 pending，含真实 Vue 组件、替代 HTTP 的丢回执及当前绑定变化检查。Web 包 SHA `b1352304711b2c35b424a05f10d6e1d69d311b2975c61ed96000b3a483c273aa`；未安装。真实页面→后端→Runtime→首次执行联验及准确率/预算误差仍待完成。
- API后续DFX核对：同批多个候选可能对应相同执行组及报价路由，逐人调用历史估算会重复扫描同一私有样本组。工作区改为仅在当前任务/输入/报价意图按完整执行配置和全套路由共享prepare；最终逐候选复核授权/配置、保留独立报价绑定，不跨请求缓存。尚未运行该API候选回归。

**D05–06投递边界**：规则回查发现Task调度器允许按环境关闭，因此不能在验收/取消事务里要求调度器在线。沿原Task调度注册定时发现，按tenant/client、PENDING与fact游标最多读取64个工作，worker每次按冻结修订最多交付64个成员。Economy独占接收游标，事务检查终态头、数量、修订及集合SHA；Agent仅在整集合验证后确认送达。调度暂关仍保留可发现的PENDING；收到完整成员也不表示计量完整或构成可选报价样本。`cyf.task.scheduling.enabled`的实际部署配置及调度实跑需另验，不以手工调用handler替代线上验证。

**下一步：打通独立报价的首个事务边界（§4.4）**。从认证Actor取得payer并先核资源访问权限，按当前scope/owner/payer/task/key查整批已提交结果，不在重放前重查embedding或读取价目。新请求的资料绑定必须复用 `AgentTaskExecutionGrantService.snapshotTaskInputsWithinLockedTask` 返回的 `InputCatalogue.digest`；不能拿检索文本SHA冒充这个值，否则已有`billing.reserve`会拒绝确认。原需求修订/SHA也随原确认服务读取。只在这段短事务取权威观察；文本编码、样本准备和重算锁外执行。最终确认样本只接受该批报价保存的完整初始快照，旧静态报价不回填。该入口尚未实现，不把成员回执当成报价。

**D02接入顺序（按§4.3.1回查源码）**：`PersonalWorkspaceExecutionServiceImpl` 原生正式任务分支在 task-root 锁内先查幂等，再一并写 execution 和 READY skill，最后安排提交后唤醒；在原事务登记新成员，不能从 grant 预占、唤醒次数或 usage 反推。`claimConversationStart` 的首次租约、READY→RUNNING 与版本更新在同一事务；仅没有租约或账单不足以证明 NOT_DISPATCHED。先测试新建/重放/事务回滚和验收与注册竞态，再接正式验收、取消的成员集合冻结及持久投递；改稿不封闭。D02候选 `d8c3d5e4812043b13d38418b59bda1021e8920ee` 已在该原事务写不可变成员：run、授权请求摘要、可选capture ID、数据库分配的递增修订。修订用于排序，不以修订差求成员数；未开计量的正式执行也要登记，私聊不登记。原幂等读不新增成员，已完成事项拒绝新run，取消仍走原授权撤销。DDL只随源码交付，未在生产执行。此批尚未接验收/取消冻结及Economy投递。

**D04 已验证候选**：Agent在每次正式成员登记时按递增修订推进集合摘要和计数；`TaskMembershipDigest` 定义跨端可重算的编码，空摘要为SHA256空字节。正式验收/取消在原根事务按scope主键冻结现有修订、数量、摘要、终态事实及PENDING标记，不在结算锁内读取逐响应usage、扫描全体成员或调用Economy估价；改稿不冻结。PENDING表示待交付，绝非已通知/READY。旧事项缺原报价初始特征不因得到空集合摘要而成为样本。D05回查发现Economy骨架把capture ID放入成员主键并要求非空，会漏记未开启计量的正式成员，还允许同run换capture重复入集。已修订未发布的建表定义，唯一性回归已在D06通过：按sample/execution/run唯一、capture可空，不改现有生产库；跨模块收件的实际验证范围见D06。登记及终态DDL尚未部署；完整执行覆盖、NOT_DISPATCHED证明、实际调度环境及样本资格未验。

**接线发现（§4.2.4）**：`withNativeFence`是代理事务，且在回调内持安装、身份和runtime行锁。不能照搬旧Controller将整个V2账本及ACK编排塞进回调。原执行鉴权及证据登记需同一短事务提交，冲突隔离也必须先提交再映射409；之后从可信持久证据推进独立账本事务、最后另存不可变ACK。后续验证须覆盖并发撤权与账本提交后崩溃，不能只测DAO回滚。





- 运行日志、plan和精确transport在控制机 `/home/isp/tasks/cyf-recommend-budget-1123/<批次>/`，JUnit XML和result在 `/home/isp/tasks/cyf-local-build/<批次>/api/`；历史物理载荷按72小时退役，固定源码保留在API `codex/recommend-budget-1123`。

**接线前核对**：原技能接口缺少当前产品版本及授权关系，已在原责任层修正；公开序号只用于本次观察引用，不用作索引主键。独立能力索引的物理schema和应用代码是候选，不代表索引已经建立或有完整数据。当前未执行推荐质量、预算误差、端到端性能或线上回归。无合格标注或计量样本不得把UNKNOWN/UNAVAILABLE包装成准确结果。

<!-- CYF-CURRENT-CONTRACT-20261107 -->
### 接下来的落实顺序与阻断条件

1. **B（Agent/工作区/Skill）**：分页公开投影和按批自有能力已接入；继续测量实时会话readiness及工作区材料开销，保留canonical/绑定/所有者和系统Agent边界，外部不投影私有本领；资料仅取确切已关联版本。验证跨scope、撤权、多人/多文件SQL次数及最终事务持锁时间。不得为了少查询而绕开责任层。
2. **B（搜索/调度）**：用既有调度入口接独立能力索引增量与修复，不在推荐请求中写索引或逐人编码；用非生产真实ES验证缺索引、撤权和旧作业迟到。按冷热与并发1/5/10报告端到端P95，同时报告UNKNOWN率；没有留出集不启用高匹配等级。
3. **C（Runtime/API/Economy）**：在真实请求出口预写，按六类固定夹具复用现有执行用量投递、认证和账本；下一批先沿NativeExecutionUsageCostController及历史执行查询固定原身份，Economy分开证据提交、独立用量账本事务及不可变ACK；用同一夹具验收乱序、账本提交后崩溃、重复和丢ACK。正式命令启用前另验来源与工具覆盖、恢复epoch及全修订回执；不把HTTP成功或无待投递数当作完整费用。
4. **D（Agent/Economy/Web）**：Agent提供整事项成员与验收事实；Economy按逐响应和工具互斥计价、为完整事项重估，幂等报价先回放再编码；Web为选中人独立取价。缺合格样本不可报，不阻塞推荐，也不生成可确认的零价。
5. **E**：独立留出集评估、延迟/覆盖率/报价误差及资金事务验收后再讨论上线；本轮无生产变更、无收费采样。

**当前开发切片的验收顺序（不作为发布授权）**

| 切片 / 责任模块 | 完成证据与不通过时的处理 |
| --- | --- |
| B65：Agent 授权名册 mapper | 同一签名入口分别测 1/108 人、并发 1/5/10；另验四种排序规则下不能用大小写变体冒充 Runtime。首、续页都核对实际扫描行数、执行计划及端到端 P95。SQL 扫描减少不等于响应时间达标。 |
| D66：Economy 报价写入归因 | 测试专用计数区分估算准备、选样锁内复核和逐候选快照写入；与 MySQL INSERT 次数、行数和耗时、实际快照字节交叉核对。DB 时间包含在调用耗时内，不能相加。不采正文/向量，不增加生产日志。 |
| D 后续：按归因选择改动 | 若相同准备被重复序列化，优先在 Economy 同一批次复用不变部分；若逐条写入占主导，再测有界批写。均保留逐候选 quoteId、binding、已有读方的快照格式、整批事务与原样重放；以中途失败全回滚和相同规模前后对比验收。 |
| 开放事项：产品行为待定 | 点将时若配置尚未确定，继续允许推荐/手选，但预算返回不可估及原因，不给零价。若要求同时给可确认报价，需定义哪些技能、输出工具和路由此时固定、由派发层执行；提交新报价前须复核。正式报价依原任务/授权条件确认；不因随后 Runtime 配置变化撤价、重算或补扣，实际执行混用配置的整事项按 §4.3.1 排除出训练集。Economy 不替派发做此决定。 |

**D113 后的开发顺序（以此为本切片交接，不是启价计划）**

1. Agent / Chat：在独立数据库与认证会话上验证预留截止、迟到回执、断线退役和新会话恢复。按请求核实两次共享读取；数据库负载另报。失败批次原样保留，不用别批测试充作本次证据。
2. Agent / Economy：接 `ProspectiveTaskExecution.observe/current` 时用同一批精确绑定比较存在与缺失；锁外准备，锁内复核票据、会话代次及候选权限，不发网络请求。验收覆盖 A 可报/B 缺配置、准备期间由无变有、票到期、同 key 重放；Money 只由 Economy 写入，未接通前不开正式报价。
3. 派发 / Web：现有 `AgentTaskCreateDTO` 无明确的首动作与输出模式；`ChatActionExecutionService.prepareNative` 所用的授权及输出在承办后才确定。先区分开放事项和用户明确选择的首动作；仅后者允许派发责任层冻结，提交后后台比较，实际派发必须消费同一意图。开放事项继续推荐或手选，但没有依据时显示不可估，不从空技能、历史 PLAN 或标题补全。需覆盖冻结到实际派发的一致性及配置漂移后原价不变。
4. 效果验收独立于工程回归：真实冷热网关 P95、推荐盲标、预算独立留出集误差/覆盖率各自给出分母和弃权数；夹具通过不启用等级或金额，不迁移旧索引。

### §4.2.4 落账前的开发核对点（2026-11-24）

| 切片 | 责任与验收 | 不允许的捷径 |
| --- | --- | --- |
| 修订不可改绑 | Agent从已校验的wire提取固定字段；Economy在capture锁内比对已存版本，即便中间版本未到。结果或用量补证允许变化。冲突事务提交后回放409。 | 仅检查相邻哈希；把原始输入输出或凭据加入比对。 |
| 跨执行归属、原子性 | 原账本检查owner/task/source，不检查execution/run/capture。落账前须用可信PLAN/SOURCE及来源身份固定原归属；两个同owner/task执行争同一响应不得重复归属。用隔离MySQL验证锁等待后的当前读，不用H2替代并发验收。 | 在原执行鉴权锁内嵌套REQUIRES_NEW；把普通CAS失败当内容矛盾隔离。 |
| 丢ACK与预算准入 | 先注册、独立落账、最后存ACK。在后两步之间注入故障，同receipt重投只产生一笔；再接只读版本、Runtime投递与整事项READY样本。 | 将收件成功当成已计费；用当前费率重算已回执金额；计量不全时用零元报价。 |

## 旧实现实施记录（2026-11-07）

**本专题：单次模型推荐与用户显式确认承办。**

**实施目标：** 读取事项与最小候选证据→一次无工具模型调用→逐人等级/理由→页面展示→用户确认；报价扩展按文钱包合同。
**责任落点：** API提供授权候选/版本事实；模型做逐人评价；API校验引用并投影；Web保持推荐顺序和用户选择。

按当前获授权的变更范围执行，不自动重开后文历史未勾选任务或旧版本排程：

1. 核对当前合同及实际责任层调用链：不增规则评分/额外报价模型/业务自动重试/自动派单；旧候选子集不覆盖完整逐人评价；手选仍经原授权。
2. 复用现有任务/工作区和验证入口实现最小差异；被替代临时路径与对应过时测试同批收口，不新增Reviewer/审批/独立台账。
3. 运行实际受影响回归：候选遗漏/重复/跨候选证据、事项变化409、无候选与无匹配不同、无害字段兼容、页面请求合并/迟到结果隔离；模型效果与静态Prompt测试分开。
4. 记录精确源码/测试/未覆盖项；获部署授权才按当前本地来源工具发布，健康与业务验收分开。未获得新范围授权不重放历史任务、迁移或收费调用。

共用规则：[统一开发约束](../architecture-convergence/development-principles.md)。原任务ID、失败样本、未覆盖需求与历史证据保留；未核实的旧待办先对照后续交付，不直接重做。

**入口与阅读边界：** 文档状态、入口及阅读边界以[需求](spec.md)现行规格为准。

<!-- /CYF-CURRENT-CONTRACT-20261107 -->

## 本次文档补齐

- [x] 从既有spec补齐职责、任务和验收入口。
- [x] 保留推荐事实与文钱包估算的责任分离。
- [ ] 后续有产品变更时再按实际候选执行Service/Controller/Model及Web定向回归；本轮没有运行或重标应用测试。

## 未完成效果的处理

原交接中业务/性能未通过的样本继续保留；诊断候选输入、输出和页面链路后才能判定是否修复。安装健康或静态Prompt断言不能关闭模型语义问题。新模型联调/发布按相应实际授权，不因为补齐本文件而启动。


## 2026-11-28 用户审阅快照（未完成、未上线）

特性分支：`codex/recommend-budget-review-20261128`。保留历史，不合入develop、不部署。以下范围按11月23日零点前最后祖先划定，包含期间集成的其他改动，不代表本需求独占提交数量。

### api

基线 `e881e87137cf577924515f246cf6f7bede16b076` → HEAD `ee9ff4873cd1081fbed708b4ad6be0e3eacd0c4b`；祖先范围436个提交。

432 files changed, 27130 insertions(+), 2081 deletions(-)

<details><summary>提交列表（含集成历史）</summary>

```text
b23b55efe0 2026-11-23T22:36:03+08:00 Implement gateway task-feature adapter and candidate rank fusion
ecbdd48ccd 2026-11-23T22:40:23+08:00 Prepare scoped task retrieval text and coalesce bounded query vectors
0e4c65bb72 2026-11-23T22:43:33+08:00 Batch authorized recommendation installation observations in skill owner module
4fd5bee6e9 2026-11-23T22:47:18+08:00 Bind skill citations to authorized installation and current capability facts
99ba4bdeb4 2026-11-23T22:53:58+08:00 Add independent content-addressed capability documents and authorized PIT search
41209fa3ad 2026-11-23T22:56:15+08:00 Use canonical ES sort and filter forms verified on the wire
c80522cbf5 2026-11-23T23:06:02+08:00 切换承办推荐为授权检索并退役生成式判断
d62a99ac9f 2026-11-23T23:17:11+08:00 核对能力事实而非临时编号，复用单次观察的确切资料元信息
0717110c0c 2026-11-23T23:25:52+08:00 逐页投影授权候选公开状态，绑定不匹配时不披露运行信息
0f48257e1d 2026-11-23T23:31:44+08:00 按批读取自有承办能力，复用身份和审计别名校验
326c006572 2026-11-23T23:37:43+08:00 Observe authorized executor readiness in one session scan per candidate page
c1ff19a99c 2026-11-24T00:23:00+08:00 Persist scoped metered evidence, submissions and immutable ACKs in Economy
7bd6b18417 2026-11-24T00:25:39+08:00 Validate six metered source record shapes and verify canonical evidence against shared fixtures
6e5011e62a 2026-11-24T00:31:36+08:00 Freeze metering protocol on original execution admission and reject legacy turn totals
1e6750d185 2026-11-24T00:43:01+08:00 Register authenticated capture evidence under the original fence; replay immutable ACKs and invalidate linked samples
1e2424cac4 2026-11-24T00:48:41+08:00 Reject evidence rebinding across disjoint capture revisions
3b31ed1a89 2026-11-24T00:53:41+08:00 C15 bind provider response identity to original capture before ledger application
a9621d4b2b 2026-11-24T00:58:23+08:00 C16 independent cost ledger commit with durable response ACK and CAS recovery
a313be90af 2026-11-24T01:04:30+08:00 C17 linked response revisions, immutable source history and original-run record readback
f5780af059 2026-11-24T01:09:37+08:00 C18 preserve nonzero reconciled ledger price on evidence supplements and isolate conflicting quantities
77f5bcce57 2026-11-24T01:13:08+08:00 C19 verify immutable revision read/append distinction and real nonzero supplement recovery
71ca02e046 2026-11-24T01:29:43+08:00 C22 incremental bounded source lineage association before response settlement and complete quantity consistency
d7b599b086 2026-11-24T01:38:24+08:00 恢复原收件来源关联及独立账本投递
62b528787d 2026-11-24T01:40:37+08:00 显式依赖Task调度API，验证定向恢复
b89b77f2fd 2026-11-24T01:48:37+08:00 自有本领按原事实增量编码与分区分页修复，保留授权边界
f4d806c7cb 2026-11-24T01:57:59+08:00 按会话节点异步修复技能用途，复用权威可引用事实
15158a16d9 2026-11-24T02:00:50+08:00 修正准入调用并验证隔离MySQL安装/禁用后技能索引用途
ad316d9aac 2026-11-24T02:13:55+08:00 C25 verify Responses counter partitions before association and freeze closed source count
5190d29637 2026-11-24T02:19:32+08:00 C26 associate ordered metadata revisions and recover missing dependencies without mutating delivery ACKs
bb6c44b8e1 2026-11-24T02:26:21+08:00 C27 project exact capture closures from scoped paged heads with transactional invalidation and compare-and-set
c1ab40d985 2026-11-24T02:31:30+08:00 C28 skip evidence paging until the associated final exists and verify concurrent projection CAS on isolated MySQL
9ff1f6cfb5 2026-11-24T02:34:23+08:00 C29 run the concurrent capture and atomic wakeup tests on the existing owned MySQL fixture
669782f135 2026-11-24T02:41:46+08:00 B15 compile isolated Elasticsearch candidate recall regression; standalone cluster run remains separate
e16c6277b9 2026-11-24T02:47:01+08:00 D01 measure per-operation whole-task reference prices without aggregate tiering or inferred tool counts
d8c3d5e481 2026-11-24T03:05:37+08:00 Register formal native runs under task root before dispatch; fence closed membership
850fb2b5b3 2026-11-24T03:09:29+08:00 Exercise immutable native-run membership rollback and duplicate protection on owned MySQL
fbbfc3e712 2026-11-24T03:14:52+08:00 Freeze task execution set commitment and durable pending fact in terminal root transaction
ac95d7636f 2026-11-24T03:25:29+08:00 Deliver closed task membership in resumable verified pages without calling Economy during acceptance
7e8b601f4c 2026-11-24T03:27:19+08:00 Use explicit Task scheduler API types for membership discovery and delivery; verify exact dependency boundary
bb96e5fc75 2026-11-24T03:33:46+08:00 Persist scope-bound immutable quote intents under original task lock; replay before preparation
c767c2f654 2026-11-24T03:41:38+08:00 Authorize and replay quote intent before shared feature preparation
922b6f0097 2026-11-24T03:46:24+08:00 Reprice selected whole tasks under one reference and normalize weights before exact wen ceiling
7272fb71ea 2026-11-24T03:53:07+08:00 Persist measured fixed quotes and seed waiting samples only on atomic reservation
8c6f67726a 2026-11-24T03:58:20+08:00 Attach confirmed sample membership in bounded pages and exclude cancelled outcomes
345bda6ca2 2026-11-24T04:05:37+08:00 Validate immutable Runtime dispatch configuration commitments separately from per-run binding
2dcd81bc20 2026-11-24T04:14:18+08:00 Persist typed dispatch facts atomically with the capture revision without granting coverage
023a369527 2026-11-24T04:20:52+08:00 Compare confirmed configuration against every current capture in the verified task membership
b560f0673c 2026-11-24T04:26:39+08:00 Read complete whole-task measured response lines from immutable evidence without duplicating raw usage
c3b345a26c 2026-11-24T04:33:00+08:00 CAS publish whole-task sample revisions and invalidate old selections when coverage changes
c192338845 2026-11-24T04:38:57+08:00 接入既有Task调度按索引恢复整事项证据投影，不触发资金或业务状态修改
4aa35b6924 2026-11-24T04:41:37+08:00 修正Task公开契约的精确导入，复验整事项恢复及架构分层
4e54391bb6 2026-11-24T04:47:36+08:00 实现Economy按归属、配置和特征代次选择当前READY样本，原事务锁定所选修订
ee9f6db6e5 2026-11-24T04:52:20+08:00 在后台样本修订固化逐操作实测量，报价只读取选中的预汇总事实
0f8ddad0bb 2026-11-24T04:59:12+08:00 开发验证（非交付包）：同组流式近邻、冻结参考价重算及留出隔离判据；保留正式打包待后续候选
5ee7a87c8d 2026-11-24T05:04:40+08:00 验证训练尺度/校准集选参/留出一次评估，防止按留出结果换参，不注册生产分组
80072486da 2026-11-24T05:09:11+08:00 验证私有校准凭据、候选局部失败和锁内再验版本；不激活任何生产配置
e7f8ee0048 2026-11-24T05:15:12+08:00 按选定ID批量读取报价授权绑定与策略修订，在幂等赢家确定后重验需求/资料/授权
3e513ae472 2026-11-24T05:18:36+08:00 实现独立报价HTTP与原子批次组装；无可信事前配置如实不可用
928643a14b 2026-11-24T05:49:43+08:00 Deduplicate equivalent budget preparations per intent and observe cache/encoder stages without private labels
ebf17cb38c 2026-11-24T05:55:56+08:00 D28 区分材料关系撤权和服务故障，验证推荐及独立报价的私有错误信封
24ee831a03 2026-11-24T06:05:13+08:00 D29 工作区只按owner及显式关联版本读取元数据，不扫描版本历史或加载存储地址
ee702b7999 2026-11-24T06:09:01+08:00 D30 自有MySQL验证工作区材料观察读取量不随未选历史增长
720b2f898d 2026-11-24T06:40:10+08:00 Exercise fixed Runtime sender against Java native authentication and original-run MySQL ledger
073590d66a 2026-11-24T06:46:33+08:00 Distinguish pending from closed incomplete member coverage; verify recovery and sample decisions on owned MySQL
6187ea6090 2026-11-24T07:06:22+08:00 Bind Runtime PLAN to original Agent admission snapshot and verify source namespace before usage coverage
fe7c892f77 2026-11-24T07:33:00+08:00 Verify closed capture against an independently frozen original task profile
f9861e8151 2026-11-24T07:39:47+08:00 Exclude contradictory native request and response usage from complete task samples
9ebb60d6c2 2026-11-24T07:46:55+08:00 Verify isolated artifact turn across original API fence, MySQL settlement and coverage projection
88f4af4c33 2026-11-24T07:53:17+08:00 Verify accepted task repricing and exclusion of unobserved rework using real native capture
debfc0a34f 2026-11-24T08:00:07+08:00 Apply pinned, mode-specific suitability calibration to authorized candidate evidence
37dfef3e96 2026-11-24T08:01:58+08:00 Bind calibrated score floors to the concrete index serving the cited hits
b3c0a784a9 2026-11-24T08:06:34+08:00 Index validated calibration strata at startup and reject ambiguous policy JSON
5565215a6d 2026-11-24T08:10:42+08:00 Model the physical ES index in service test hits
8ce16f5af9 2026-11-24T08:15:56+08:00 Project verified recommendation evidence outside the task root lock
373d1f8eb7 2026-11-24T08:22:30+08:00 Measure authorized candidate retrieval under load on an explicitly owned ES fixture
782cfa82a8 2026-11-24T08:27:06+08:00 Use only the authoritative same-version requirement when preparing recommendation input
1e2bff0c5e 2026-11-24T08:34:12+08:00 Reuse the exact locked task root for authoritative quote observations
73415f7b8f 2026-11-24T08:38:40+08:00 Exercise authenticated hot and cold quotes from a ready whole-task history through MySQL
713a8fe649 2026-11-24T08:43:55+08:00 Use the already authorized task root for final recommendation requirement verification
79ccd742bd 2026-11-24T08:51:35+08:00 Measure signed recommendation through SQL candidate authority and isolated Elasticsearch
d64307fb0f 2026-11-24T08:57:27+08:00 Distinguish inaccessible task from broken candidate facts and measure isolated SQL work
e54adb2f0e 2026-11-24T09:03:00+08:00 Trace high row examination to SQL digest and access paths in isolated recommendation fixture
600f7e9258 2026-11-24T09:07:15+08:00 Bind recommendation page plans to observed server digests without reparsing parameter markers
cbb0e56c5a 2026-11-24T09:12:48+08:00 Measure mixed 108-candidate historical quote batches and replay without duplicating charges
0446925bef 2026-11-24T09:17:17+08:00 Compare candidate-page indexed lookup expressions with exact result parity on MySQL
4922711b53 2026-11-24T09:21:43+08:00 Use the indexed runtime ID lookup without changing byte-exact candidate authority
e89518967c 2026-11-24T09:26:13+08:00 Make the coarse runtime lookup collation explicit while preserving byte-exact authority
b10010544c 2026-11-24T09:32:13+08:00 Measure quote preparation versus immutable snapshot writes in the isolated mixed batch
1edf7bcd9b 2026-11-24T09:38:24+08:00 Persist independent measured quotes in bounded atomic writes with local preparation reuse
4e9d248c55 2026-11-24T09:55:38+08:00 Verify the real resumed Runtime peer against scoped Java MySQL ledger and lost ACK recovery
ee7656ecd2 2026-11-24T10:15:19+08:00 Batch exact owner-scoped selected metadata across linked files
515971d359 2026-11-24T10:23:13+08:00 Measure the real quote authority catalogue and exercise concurrent file revocation
9b28dbceb8 2026-11-24T10:27:18+08:00 Read only selected version metadata after unchanged grant child locks
e60d02c6c5 2026-11-24T10:33:53+08:00 Verify signed independent quotes against real scoped materials and candidate authority without a dispatch configuration
c42ce3e1da 2026-11-24T10:37:58+08:00 Resolve only referenced published skill labels and approved installed versions in bounded reads
dcdeb6a6b5 2026-11-24T10:46:31+08:00 Exercise signed multi-document recommendation against current SQL materials and withdrawn declarations
45102f0c9c 2026-11-24T10:54:20+08:00 Verify signed recommendations against live scoped skill installation rows and withdrawn public labels
54d98dd92e 2026-11-24T10:59:34+08:00 Batch current paid relationships for observed installed purposes without caching authority
eaee242415 2026-11-24T11:04:19+08:00 Verify paid retained skills and persistent session fences under signed recommendation load
730166ca39 2026-11-24T11:11:20+08:00 Revalidate the exact registered channel once per observation and profile physical proof reads
fed4ac5de1 2026-11-24T11:17:29+08:00 Exercise current execution routes for offline evidence without admitting retired endpoints
31f1fb32d5 2026-11-24T11:22:00+08:00 Batch scoped read-only registered runtime proof observations in their authority layer
7cbfd56415 2026-11-24T11:27:05+08:00 Exercise the Chat-owned live catalog through the existing test dependency and native current-binding predicate
b33a65248d 2026-11-24T11:33:14+08:00 Do not hold the Chat catalog monitor across native authority reads; fence by exact subject snapshot
4aaf31f29c 2026-11-24T11:39:34+08:00 Scope native recommendation channel observations to a synchronous exact-binding read
d846d6c989 2026-11-24T11:45:26+08:00 Reuse the exact native channel observation only for synchronous recommendation catalog reads
9c7ebf6b35 2026-11-24T11:50:17+08:00 Keep native binding verification in transport adapter behind Agent API observation port
17c7dc9721 2026-11-24T11:55:26+08:00 Serialize writers but not concurrent independent recommendation readers on the same task
590f307b5d 2026-11-24T12:01:14+08:00 Report held-out whole-task budget uncertainty by template family without changing quote admission
f5bc283ad2 2026-11-24T12:08:10+08:00 Read exact owner-scoped whole-task calibration observations without backdating revised truths
fb725c6f43 2026-11-24T12:15:53+08:00 Cross-check physical inventory reads and digest observations in signed concurrent recommendation test
0a98363fab 2026-11-24T12:21:00+08:00 Bind private calibration data and receipts to exact owner partition as well as technical group
932ca98726 2026-11-24T12:27:56+08:00 Freeze and replay revision-bound private Economy calibration observations without rereading current facts
d7b76963ca 2026-11-24T12:33:13+08:00 Verify both shared task root observations for each signed HTTP request independently of the database digest
a31d06f821 2026-11-24T12:39:49+08:00 Replay complete private calibration studies from pinned roster, dataset, policy and actual reference prices
e60584949e 2026-11-24T12:46:41+08:00 Enroll explicitly preapproved benchmark cases in the existing whole-task sample projection without quotes or dispatch
b3b1165776 2026-11-24T12:50:52+08:00 Keep benchmark approvals read-only and verify enrollment on an independent fresh task root
a1782cf6a1 2026-11-24T12:58:41+08:00 Reconcile admitted benchmark membership from the verified terminal inbox in bounded durable pages
0274c4fcb6 2026-11-24T13:05:13+08:00 Require independent benchmark review and measure the complete current member set with the shared evidence reader
dfa0c9e47d 2026-11-24T13:12:14+08:00 Freeze reviewed benchmark observations at one revision and bind their provenance to offline study assignments
489f487de6 2026-11-24T13:18:36+08:00 Pin benchmark approval before outcomes and exercise complete benchmark-only and mixed-source study replay
bb9ab75bca 2026-11-24T13:26:35+08:00 Commit replay-verified private training benchmark membership in calibration receipts
e90124c55a 2026-11-24T13:36:06+08:00 Materialize receipt-bound benchmark quantities only under an independent scoped use grant
c4d67de6f7 2026-11-24T13:44:20+08:00 Merge licensed benchmark candidates into measured estimates and serialize revocation against fixed quote checks
c2dc9ff0d3 2026-11-24T13:52:34+08:00 Fence terminal benchmark approvals and exercise mixed pages, revised usage and both fixed-quote lock orders
f3103f4f93 2026-11-24T14:01:09+08:00 Freeze explicit local-native initial task intent under existing dispatch authorities and share command output shape
f4df40cf68 2026-11-24T14:06:50+08:00 Install execution tables in isolated task preparation fixture for no-dispatch assertion
2f6e5f0a3d 2026-11-24T14:25:11+08:00 Bind prepared configuration measurements to a single authenticated runtime session
9d6fe21147 2026-11-24T14:34:51+08:00 Read only current authorized initial task decisions in bounded SQL batches
475044c75c 2026-11-24T14:42:57+08:00 Resolve authenticated prepared configurations against owner-scoped reference contracts
c16cd58081 2026-11-24T14:50:36+08:00 Fence background configuration measurements with durable superseding comparison tickets
bb85a1d00a 2026-11-24T14:59:58+08:00 Guard prepared task observations against concurrent replacement and persisted session rotation
19dab55178 2026-11-24T15:10:19+08:00 Fence recorded estimates against monotonic authenticated runtime profile observations
0469f487f3 2026-11-24T15:17:56+08:00 Expire prepared observations from reservation and retire disconnected runtime epochs
74d25da1f5 2026-11-24T15:24:39+08:00 Distinguish exact per-request shared reads from concurrent digest telemetry
deb71779b6 2026-11-24T15:31:36+08:00 Read and compare scoped prepared evidence for independent quotes
13d39e7258 2026-11-24T15:38:51+08:00 Verify signed mixed-candidate quotes against real prepared inputs and retired epoch
efd8ac455c 2026-11-24T15:47:00+08:00 Bind each available quote to its immutable initial action and read only the selected charge
9b6fe8d378 2026-11-24T15:55:40+08:00 Enforce quoted native initial decision once in the original task execution admission transaction
6a5d28c2eb 2026-11-24T16:04:22+08:00 Freeze an explicitly selected owner task deliverable against current authorized inputs
ec47250481 2026-11-24T16:11:47+08:00 Persist principal-scoped initial choice receipts and exercise signed HTTP replay
20d2ca9874 2026-11-24T16:19:32+08:00 Project the held initial deliverable inside the authorized native output capability
871be2b9fd 2026-11-24T16:28:38+08:00 Recover only expired exact task comparisons on newly authorized quote reads
a93c0b95ab 2026-11-24T16:29:01+08:00 Recover only expired exact task comparisons on newly authorized quote reads
dc660297fa 2026-11-24T16:51:27+08:00 Separate observed configuration from pricing and exercise committed selection and escrow
185a95bf4e 2026-11-24T16:54:02+08:00 Keep one transaction boundary on the background comparison
da44e96d63 2026-11-24T17:09:42+08:00 Capture the real signed-selection probe for isolated Runtime contract verification
228b2de2f9 2026-11-24T17:12:00+08:00 Scope websocket dependency to the signed selection test peer
28dbf18f73 2026-11-24T17:23:55+08:00 Confirm signed history quote and bind first action under the actual grant
4cdb859305 2026-11-24T17:39:16+08:00 Verify held quote through native creation, rejection and committed member replay
71df16a9f9 2026-11-24T17:43:44+08:00 Initialize real native schema and enable isolated first-action fixture
3426004088 2026-11-24T17:52:06+08:00 Poll and claim the confirmed quote through registered native authentication and MVC
abd9815d09 2026-11-24T18:00:37+08:00 Verify isolated native reply commits on the original quoted execution and lease
12add2934a 2026-11-24T18:05:56+08:00 Compare complete result envelopes canonically on MySQL replay; verify changed answer conflicts
1b887b2bfe 2026-11-24T18:16:15+08:00 Verify signed quoted assignment emits its exact scoped discussion claim
ee0027b3c5 2026-11-24T18:21:10+08:00 Consume historical fixture discussion in FIFO order before claiming newly quoted assignment
c7ddf27533 2026-11-24T18:27:08+08:00 Bind quoted execution to its real scoped Chat discussion and enforce conversation ACL
f8018d0e4c 2026-11-24T18:33:36+08:00 Verify quoted point enters real typed Chat admission and durable grant-bound dispatch once
48c8f2d848 2026-11-24T18:39:10+08:00 Register grant-bound discussion work before dispatch without inventing per-call coverage
c64a68b2fa 2026-11-24T18:44:46+08:00 Verify unmetered discussion excludes complete native work from whole-task budget truth
62852fcd91 2026-11-24T18:53:53+08:00 Prevent grant-bound CHAT fanout across ambiguous Runtime channels
14b9615545 2026-11-24T18:54:35+08:00 Use the canonical chat wire constant for the channel regression
99f0ea2a29 2026-11-24T18:57:59+08:00 Verify original grant and context are frozen on the actual quoted discussion claim
98b1f8c3f9 2026-11-24T19:03:53+08:00 Freeze original CHAT transport provenance before send under its durable outbox lease
9865334f5f 2026-11-24T19:07:39+08:00 Isolate discussion origin fixture assertions from the context service
8643e59463 2026-11-24T19:11:57+08:00 Exercise frozen quoted CHAT through Runtime disk acceptance, deduplication and original dispatch ACK
f74a3600b1 2026-11-24T19:22:18+08:00 Validate quoted discussion action against original grant and Runtime contract
61c9db573d 2026-11-24T19:29:51+08:00 Drive quoted action through durable Fast CHAT final and original action event transaction
5afc7cb465 2026-11-24T19:37:08+08:00 Consume quoted action under its original grant and enqueue exactly the priced execution
85affe222c 2026-11-24T19:45:44+08:00 Bind discussion configuration observation to the same quoted native task and executable
03a6d9aaf1 2026-11-24T19:54:53+08:00 Bind preliminary CHAT source attribution to original grant, immutable dispatch and authenticated device fence
e32680380b 2026-11-24T19:55:52+08:00 Keep origin store in Chat attribution owner and cover legacy observation consumer
e02d3fa1f9 2026-11-24T19:57:52+08:00 Keep device scope mapping in service, pass only storage identity to Chat mapper
79bd4041a9 2026-11-24T20:05:35+08:00 Verify absent executor authority before seeding original offline binding in Chat fixture
52345f713b 2026-11-24T20:07:44+08:00 Require explicit singleton bounty membership for task dispatch origin observations
84ca813af1 2026-11-24T20:19:49+08:00 Distinguish observed discussion transport from a final bound to the original dispatch and device
7f93d9d005 2026-11-24T20:43:12+08:00 Freeze optional supported text discussion capture in the original member and dispatch transaction
f45cfd81ae 2026-11-24T20:49:25+08:00 Restrict discussion enrollment to first request and verify the frozen API frame at Runtime intake
286f466087 2026-11-24T21:29:28+08:00 Resolve exact frozen discussion member capture inside owner transaction
1ff2de978c 2026-11-24T21:38:10+08:00 Bind discussion journal access to delivered snapshot original member and authenticated device
bdfa2608fd 2026-11-24T21:47:48+08:00 Receive discussion evidence through shared fenced V2 HTTP intake and journal readback
de5733dda8 2026-11-24T21:51:02+08:00 Route cross-domain capture intake through Agent public service contract with local HTTP views
71eb8b4822 2026-11-24T22:18:05+08:00 Verify committed discussion response loss on the original device and member without workspace execution
6d80f0623f 2026-11-24T22:25:37+08:00 Test exact device generation fence during committed discussion receipt loss
55736e316a 2026-11-24T22:49:55+08:00 Measure exact within-batch preparation duplication without mixing quote bindings or logging private payloads
1ff6f3b413 2026-11-24T22:55:42+08:00 Measure original stored UTF8 preparation slices instead of normalized SQL JSON lengths
a44d557133 2026-11-24T23:03:21+08:00 Resolve immutable batch-owned quote preparation without normalizing price evidence
6294d8f318 2026-11-24T23:07:09+08:00 Read scoped exact quote evidence throughout confirmation history and calibration
4a87688bcc 2026-11-24T23:10:51+08:00 Distinguish compact quote envelopes from rule prices without escaped SQL patterns
a8cb9fb0e1 2026-11-24T23:17:10+08:00 Share exact duplicate preparations only within the original measured quote batch
e9523aa5d3 2026-11-24T23:29:05+08:00 Verify scoped history page costs and preserve confirmation across compact writer rollback
e617a67235 2026-11-24T23:35:10+08:00 Attribute actual history page reads separately from connection-only SELECTs
a1dcb8cae7 2026-11-24T23:51:36+08:00 Pause new task assignee admission after scoped replay without suppressing original receipts
5552e33d7d 2026-11-25T00:00:35+08:00 Fence new selection warming while retaining reads and original committed decisions
40d637557d 2026-11-25T00:10:47+08:00 Exercise direct signed assignment with startup pause, replay, conflicts and one financial hold
aeed06756a 2026-11-25T00:22:17+08:00 Verify one ledger revision across actual Web rollback and restarted Runtime delivery
80c5fe2b59 2026-11-25T01:26:47+08:00 Resume a committed but unacknowledged receipt through installed candidate after forward repair
08ece9ce58 2026-11-25T01:33:35+08:00 Serialize heavyweight quote and full Runtime swap rehearsals in the combined fixture only
60ab77cb04 2026-11-25T01:54:45+08:00 Exercise actual receiver outage across failed forward-only install with a pending receipt
405c9ed8b2 2026-11-25T02:14:41+08:00 Locate discussion child timeouts without changing the bound or recording business input
dd7cee0f53 2026-11-25T03:12:57+08:00 Abort unavailable capture projection registration as retryable storage failure
af142e0cea 2026-11-25T03:23:08+08:00 Preserve structured usage acknowledgments through the standard response sanitizer
d3b673b238 2026-11-25T03:34:24+08:00 Only positive suitability may set READY or precede other candidate groups
8a4220f80b 2026-11-25T03:49:07+08:00 Export an opt-in predeclared quote observation window from the signed loopback MySQL fixture
a0e0196483 2026-11-25T03:54:47+08:00 Bind offline confirmed observations to the exact forecast quote and candidate
7d6ab72dd0 2026-11-25T03:55:08+08:00 Align frozen study fixtures with the confirmed quote projection
e2e1ae1984 2026-11-25T04:01:22+08:00 Reprice exact confirmed holdout against its pre-outcome reference and published amount
ec0e696b1e 2026-11-25T04:06:07+08:00 Freeze full evaluation contract offline and reject drift against actual quoted contribution rates
7b0b2e3c36 2026-11-25T04:10:47+08:00 Skip embedding and search for authoritative empty evidence without dropping eligible candidates
dba0b52386 2026-11-25T04:15:58+08:00 Defer private query embedding until the same PIT proves authorized index coverage
7c882b9964 2026-11-25T04:20:50+08:00 Measure signed recommendation with real PIT occupancy while concurrent requests join a slow failing encoder
7b64dd074a 2026-11-25T04:24:32+08:00 Verify lost recommendation snapshot before and after lexical completion
9b6377caec 2026-11-25T04:28:17+08:00 Bind held-out accepted outcomes to original offers independently of training group eligibility
5befa3ad7a 2026-11-25T04:29:21+08:00 Distinguish unavailable observed outcomes from repricing failures
25f2d34766 2026-11-25T04:33:37+08:00 Bind observed signed quote response to its original intent and immutable priced offer before opening outcomes
b74ac3fd3f 2026-11-25T04:35:27+08:00 Correlate frozen forecast with scoped intent digest without retaining the HTTP idempotency key
a55dfbf1a9 2026-11-25T04:39:02+08:00 Capture a predeclared priced HTTP roster through cutoff and retain distinct scoped offers and as-of lifecycle
3acb5ec44b 2026-11-25T04:41:00+08:00 Keep priced study intent labels independent of private retry keys
ee387e9463 2026-11-25T04:44:45+08:00 Score reconciled observed outcomes once per whole task using verified frozen measured quantities
f1d69415e4 2026-11-25T04:46:18+08:00 Exercise paired error, empty truth and zero truth without conflating their denominators
72e8767062 2026-11-25T04:51:16+08:00 Group measured forecast errors and resample predeclared whole task families without redefining coverage
c55aa04b92 2026-11-25T04:56:18+08:00 Exercise direct assignment across mixed and paused HTTP admission instances
e27c8f2b02 2026-11-25T04:59:11+08:00 Verify stopped point-and-deliberate listeners preserve recovery and single cancellation refund
630d15a515 2026-11-25T05:02:06+08:00 Verify independent stopped quote services replay priced snapshots without estimating or charging
f9b5dab7b7 2026-11-25T05:05:26+08:00 Reject stopped recommendation immediately after the owner-scoped root read
67a91da65b 2026-11-25T05:07:15+08:00 Check both task roots in recommendation admission negative-effect fixture
773c72ddd5 2026-11-25T05:10:17+08:00 Drain queued selected comparison on original worker after both selection listeners stop new intents
b5c6c15226 2026-11-25T05:16:33+08:00 Verify exact sealed discussion revision roster against every durable device and MySQL receipt before generation change
d6e5c712fe 2026-11-25T05:27:22+08:00 Inventory original task members before comparing sealed device discussion receipts
07f578b10a 2026-11-25T05:28:59+08:00 Compare Agent and Chat source identities using the indexed Chat collation and an exact requested scope
c0d645ac93 2026-11-25T05:32:51+08:00 Group fixed task inventories by original device and reject incomplete or changed snapshots
0519bcdfbf 2026-11-25T05:34:34+08:00 Pin the original export across multi-task multi-installation roster checks
0b185b764b 2026-11-25T05:39:04+08:00 Measure exact Economy estimator phases and selected revision locks at 1025 histories
29c328a9cf 2026-11-25T05:41:18+08:00 Measure distinct dense feature cohorts and correlate history cost with MySQL digest timers
44d29089f2 2026-11-25T05:45:52+08:00 Read verified historical features directly from the bound Economy source instead of rebuilding quote envelopes
e57f81ae52 2026-11-25T05:48:04+08:00 Verify feature migration against populated MySQL 8.0.21 V1 quotes without invisible columns
0da2bd372c 2026-11-25T05:51:18+08:00 Resolve history features with invoker views only and preserve exact Economy foundation schema
b8f0b39062 2026-11-25T05:53:33+08:00 Preserve the legacy setup quote alongside every measured row across the view migration
5f2ff515ca 2026-11-25T05:56:13+08:00 Retain top-level quote-reference integrity fix without adopting a slower historical read path
a3e449ab11 2026-11-25T06:00:49+08:00 Reproduce seven-table trigger reinspection failure on an existing compact quote
fe8b6a0124 2026-11-25T06:02:08+08:00 Recognize only the exact optional Economy quote guard pair during explicit foundation reinspection
008b4e8ef9 2026-11-25T06:03:31+08:00 Separate mapper fetch from dense vector decode and commitment verification on the exact SQL path
b74dda0920 2026-11-25T06:06:33+08:00 Prototype database-bound dense history projection in owned synthetic fixture only
7cb2ac48e3 2026-11-25T06:09:23+08:00 Verify compact page experiment through the real estimator and exact ordered pricing evidence
869e630d05 2026-11-25T06:11:44+08:00 Own compact feature representation in Economy and verify corrupt projection fallback without changing authoritative prices
04f95caa45 2026-11-25T06:14:47+08:00 Read verified compact history in Economy catalog with canonical fallback and unchanged benchmark authorization
d2a2b96adc 2026-11-25T06:17:41+08:00 Seal one Economy feature projection with the existing READY CAS transaction and retire it on exclusion
4ab1dbe207 2026-11-25T06:21:26+08:00 Measure signed single and batch quotes through actual Economy compact history on 1025 distinct dense sources
e73c43e9ab 2026-11-25T06:25:17+08:00 Require original inline feature path before accepting compact projection and reject lost scoped source even with damaged representation tags
394869f5aa 2026-11-25T06:29:23+08:00 Verify per-sample production READY writes and rollback recovery in dense signed quote scenarios
1c9c06fbb4 2026-11-25T06:33:32+08:00 Observe Economy estimate and compact page outcomes without sample identities, quote content or per-vector instrumentation
cb9610326d 2026-11-25T06:35:51+08:00 Resolve Economy pricing failure type in estimate observation
a5ae538d30 2026-11-25T06:40:12+08:00 Measure authorized candidate reads separately from embedding and budget
b19506d59d 2026-11-25T06:43:17+08:00 Measure actual lexical and vector batches and candidate fusion without observing coverage as retrieval
bed5c3b5e0 2026-11-25T06:45:45+08:00 Measure Economy quote write work once per persistence attempt, separate from commit and replay
fdc5e343c3 2026-11-25T06:50:07+08:00 Measure complete signed cold recommendation requests on distinct facts and observe real retrieval stages
e6a7d48792 2026-11-25T06:54:21+08:00 Measure concurrent full quote intents on dense histories with exact receipt and replay checks
8ed1e19c90 2026-11-25T07:00:20+08:00 Attribute dense concurrent quotes to exact source SQL, mapper, projection restore and remaining estimate work
db5f101246 2026-11-25T07:05:28+08:00 Hash the same V1 feature vector in a single canonical 4096-byte block rather than 1024 digest updates
d251fd685a 2026-11-25T07:11:45+08:00 Keep restored Economy features in isolated immutable packed storage through exact selection and identity checks
fda1be84c6 2026-11-25T07:16:22+08:00 Bound optional reuse to proven inline structural facts keyed by exact source SHA; revalidate current authority every page
ec7dc33499 2026-11-25T07:22:09+08:00 Preserve exact neighbors and weights while normalizing the query once and repricing only selected distances
5eab6bc6ee 2026-11-25T07:28:42+08:00 Exercise heterogeneous task metadata across authoritative and projected dense quote history
3de154041e 2026-11-25T07:34:22+08:00 Measure compact history restoration stages and verify a file-bearing budget query against canonical history
e497880470 2026-11-25T07:40:00+08:00 Isolate immutable vector validation from the full V1 quote feature commitment in dense history measurements
7428d731d2 2026-11-25T07:44:24+08:00 Validate immutable packed V1 vector components directly in canonical network order
c6ecbcecdf 2026-11-25T07:59:15+08:00 Compare pooled and unpooled signed budget requests and count actual physical connections
1531e62345 2026-11-25T08:06:23+08:00 Separate SQL page counts from logical borrows and actual physical opens in the history load comparison
a60821ca41 2026-11-25T08:14:10+08:00 Compare identical bound page SQL and verified canonical SHA controls without changing the quote path
f87fdb711b 2026-11-25T08:20:43+08:00 Exercise real task-linked file metadata through signed quote preparation, exact neighbor selection and frozen offer
b980833523 2026-11-25T08:47:09+08:00 Isolate capability index failures from authenticated registration and keep details off the wire
c1170ce0ac 2026-11-25T09:12:16+08:00 Release estimator read connections before opening the price snapshot transaction
c73d3894d6 2026-11-25T09:31:19+08:00 Skip cosine only when a verified structural distance already exceeds the calibrated radius
a667970ee2 2026-11-25T09:39:52+08:00 Read compact history vectors as JDBC bytes rather than materializing Blob handles
868157e2d0 2026-11-25T09:58:29+08:00 Bulk decode verified vector components into search-local scratch for exact cosine
ed2d840ab4 2026-11-25T10:31:24+08:00 Bind assignee picker reads to configured process scope without widening policy management
75005981fe 2026-11-25T11:56:34+08:00 Distribute the complete original device roster entry
fe1b947991 2026-11-25T11:59:54+08:00 Verify original database inventory directly with configured Runtime CLI
f3a362ede9 2026-11-25T12:12:09+08:00 Bind capability coverage and ranks to one physical index per PIT
fbda73e5f9 2026-11-25T12:14:11+08:00 Serialize isolated test mapping before building the ES request
749b888062 2026-11-25T12:22:23+08:00 Count unpriceable neighbor predictions as abstentions without weakening actual costs
dad7db1ca6 2026-11-25T12:23:27+08:00 Use admitted nonzero missing-feature penalties in calibration fixture
c433b5f859 2026-11-25T12:26:34+08:00 Version changed abstention semantics and isolate nonuniform price drift on the same held-out task
1a606da89a 2026-11-25T12:27:37+08:00 Declare the empty long-context rates map for non-tiered fixture
7c6119068e 2026-11-25T12:31:41+08:00 Support explicit pair-bound fee-free skill upgrades and multipart publication
21ac85c6d6 2026-11-25T12:31:43+08:00 Bind new budget forecasts to the complete calibrated tariff snapshot
48b4198794 2026-11-25T12:47:13+08:00 Merge commit '21ac85c6d67b3710fc44812facbfe55bf77bf9ea' into codex/develop-release-20261125-124421
c2a6f2e07f 2026-11-25T17:42:50+08:00 test: join quoted native result to same-task cancellation and refund
db3f187b9f 2026-11-25T17:43:09+08:00 test: scope joined native cancellation case to owned runtime fixture
d58a838422 2026-11-25T17:45:48+08:00 test: use real discussion cancellation and distinct replay counter
a14425f79e 2026-11-25T19:29:22+08:00 fix: keep read-only assignee recommendations available during admission pause
3ccda06a8b 2026-11-25T20:42:40+08:00 fix: distinguish uncalibrated matches from missing capability evidence
18cc623a9f 2026-11-25T21:10:28+08:00 feat(economy): add explicit benchmark sponsorship transaction primitive
ff07269857 2026-11-25T21:19:23+08:00 fix(economy): fence retrospective sponsor activation in case lock order
8dc1267ad9 2026-11-25T21:53:32+08:00 fix(agent): remove admission pause switch and preserve normal business guards
e39197b6f3 2026-11-26T09:07:29+08:00 Remove assignee ratings and preserve evidence-ranked manual selection
2d24751814 2026-11-26T09:36:17+08:00 Settle active benchmark funding on task acceptance and cancellation
9e9bc75b83 2026-11-26T09:47:43+08:00 Bind initial task delivery to the selected installed instruction package
5bfb4d68cc 2026-11-26T09:54:14+08:00 Offer only disclosed and currently installed skills via task-scoped option references
802bc7fa78 2026-11-26T10:09:21+08:00 Bind prepared Runtime measurements to the frozen task comparison policy
9f640a0e31 2026-11-26T10:16:39+08:00 Resolve independent text and image reference tariffs for pinned image actions; expose selected preparation without rollout flags
965be72c49 2026-11-26T10:47:23+08:00 Retain immutable image provider evidence references in capture finals
23831df99c 2026-11-26T10:59:37+08:00 Measure the bound image child once from original provider ledger receipts
e41a2b560f 2026-11-26T11:06:03+08:00 Bind image metering to the winning held quote and its first execution
56b57a72ad 2026-11-26T11:14:17+08:00 Validate image capture coverage against admitted composite route and child ledger
bf8c8e49f3 2026-11-26T15:04:24+08:00 Issue a bound one-wen fixed quote when estimation has no price
c657a08402 2026-11-26T15:08:03+08:00 Verify fixed price issuance once and no new writes on replay
65aa0f8b81 2026-11-26T16:42:36+08:00 Preserve declared optional wire fields through response redaction and specify metering contract
12af6074ae 2026-11-27T01:19:24+08:00 Implement canonical shared cost group key and exact whole-task mean in Economy core
ac3b4989aa 2026-11-27T01:25:23+08:00 Add empty shared budget projections and scoped batched baseline reads with transactional pin checks
1bdaceb420 2026-11-27T01:27:42+08:00 Persist fixed and mean offers in one chunked transaction and bind confirmed samples to the winning quote
bc823669b3 2026-11-27T01:29:33+08:00 Cover mixed baseline decisions, stale pins and corrupt published revisions
58ccaef2b6 2026-11-27T01:30:32+08:00 Match calibrated half-open cost buckets using only observed dimensions
e2f7042505 2026-11-27T01:32:41+08:00 Exercise 108 mixed offers, exact inline evidence, selected reserve and private sample replay in MySQL
08b83fd8c7 2026-11-27T01:33:56+08:00 Fence offline cost-baseline claims, retry transitions and publication by epoch and unexpired lease
179e22acb6 2026-11-27T01:35:45+08:00 Invalidate domain cost baselines atomically when current model or tool prices change
62d1627608 2026-11-27T01:37:03+08:00 Read and fingerprint one consistent full tariff snapshot per baseline calculation
ecb67827eb 2026-11-27T01:38:01+08:00 Reprice whole samples under one rate book and atomically publish the audited aggregate
9972351328 2026-11-27T01:39:10+08:00 Verify stale quote and worker rejection across a real concurrent price withdrawal
34c7286cbc 2026-11-27T01:43:00+08:00 Separate validated local input facts from encoding and keep quote observations runtime-passive
11c34fe120 2026-11-27T01:46:09+08:00 Quote ordinary tasks from local snapshot facts and atomically persist all authorized candidate offers
1a930643cc 2026-11-27T01:47:06+08:00 Account for independently issued HTTP offers in preparation isolation assertion
dc30cbaca0 2026-11-27T01:49:59+08:00 Prepare distinct shared cost keys and issue mixed per-candidate offers through the task transaction
11138d4c20 2026-11-27T01:51:42+08:00 Classify attested image operations with immutable policy bytes and verified route components
15da374a00 2026-11-27T01:58:45+08:00 Bind private runtime pricing projection to authenticated registration and installation epoch
dfe28c03e4 2026-11-27T02:02:30+08:00 Derive capture for authorized file-only image dispatch and rework without quote-time probes
f03648db26 2026-11-27T02:06:12+08:00 Withdraw shared baselines in the original benchmark review, case or evidence transaction
04502ba37f 2026-11-27T02:06:52+08:00 Document authenticated pricing registration, private output variants and deployment dependency
f0b04aac44 2026-11-27T02:08:04+08:00 Keep publication approvals separate and withdraw affected heads in the same transaction
54d8a19fa3 2026-11-27T02:13:26+08:00 Enroll only explicitly authorized training sources in unpublished budget groups
a01b6e88b0 2026-11-27T02:16:37+08:00 Prevent versioned rate rows changing behind a published group price
779d760935 2026-11-27T02:17:40+08:00 Freeze the complete registered roster under one offline snapshot before reading source evidence
d02cab7c9d 2026-11-27T02:21:11+08:00 Reclassify reviewed benchmark inputs and read complete parent and image receipts before repricing
02ffab83ba 2026-11-27T02:22:18+08:00 Keep the benchmark input contract independent of the JSON library
4398771edc 2026-11-27T02:26:05+08:00 Schedule bounded same-book group recomputation from approved holdout study and complete roster
6b1c716921 2026-11-27T02:28:58+08:00 Bind structured benchmark enrollment and retain the reviewed study in the published revision
a6f96ed9c8 2026-11-27T02:35:29+08:00 Connect scoped pre-execution experiment approvals and registered candidate profiles to the quote endpoint
ccae5899ac 2026-11-27T02:37:33+08:00 Verify scoped experiments against fixed reference routing and do not wait on concurrent source withdrawal
32d213a499 2026-11-27T02:38:53+08:00 Keep the membership-sweep fixture on its own scheduler contract
21a4e90fef 2026-11-27T02:41:22+08:00 Exercise 6 and 108 candidate shared quote groups through signed HTTP with database counters
8380909b2d 2026-11-27T02:45:00+08:00 Measure full 108-candidate mixed and all-fallback signed quote batches
c8f7f6c4d0 2026-11-27T02:46:50+08:00 Prove fourth-chunk failure rolls back mixed and fallback quotes before same-key retry
7fd59c449a 2026-11-27T02:50:46+08:00 Avoid holding the task root waiting for a busy reprice head; retry the whole unsigned intent
588cac9ae0 2026-11-27T02:52:32+08:00 Wire one-shot scope-bound enrollment of previously approved aggregate training cases
dd1df449eb 2026-11-27T02:53:28+08:00 Verify maintenance graph and reject raw authority on the enrollment CLI
d305b1497e 2026-11-27T02:54:41+08:00 Invalidate dependent means if the private source identity or initial basis changes without a revision bump
391bcfdeab 2026-11-27T03:25:50+08:00 Measure signed shared quotes under 5 and 10 concurrent clients
e0a46d63e7 2026-11-27T04:32:59+08:00 Verify signed shared quote reads do not scale with private roster history
9a50c63d7d 2026-11-27T04:47:37+08:00 Exercise real tariff withdrawal during asynchronous reviewed group repricing
24d4e44fb0 2026-11-27T04:51:36+08:00 Prove one frozen price book spans two distinct reviewed tasks at a real mid-calculation withdrawal
edeeb1eb74 2026-11-27T04:58:20+08:00 Verify insufficient support sleeps for ten polls and a new approved member wakes exactly one revision
ca74881840 2026-11-27T05:01:17+08:00 Exercise isolated scheduler retry without starving another due pricing group
2569b31082 2026-11-27T05:41:55+08:00 Attribute concurrent quote waits to observed database lock objects in isolated T8 load
b0e6481080 2026-11-27T06:38:21+08:00 Cover group quote, one rework and private image sample closure in real MySQL
4551963b71 2026-11-27T06:49:35+08:00 Exercise 108-group online baseline reads across real reviewed reprice publication
b4d1449e85 2026-11-27T06:54:16+08:00 Measure complete HTTP quote batches across real group reprice publication
e17c2d4d33 2026-11-27T06:57:45+08:00 Bind load request header to its prepared envelope request ID
691bd10b57 2026-11-27T07:10:51+08:00 Measure acquisition path, locked callback and return for both quote transactions
4db9b662a6 2026-11-27T07:19:51+08:00 Compute paired offline group forecasts before seeing a holdout outcome
d0f5cc7d28 2026-11-27T07:20:48+08:00 Tie-break holdout neighbors by frozen sample identity, not task name
18292c4afc 2026-11-27T07:25:21+08:00 Freeze paired group forecasts against preregistered benchmark inputs and tariff
aedd3433e5 2026-11-27T07:26:37+08:00 Compare frozen forecasts to reviewed whole tasks without dropping missing outcomes
fd51ba863e 2026-11-27T07:28:16+08:00 Provide private offline forecast and comparison commands with no-clobber evidence
fc37adb327 2026-11-27T08:09:45+08:00 Keep the other holdout prediction when one exceeds the WEN range
fa551efd4b 2026-11-27T08:15:13+08:00 Measure the four independent quote batch stages without candidate or identity tags
fb3761d879 2026-11-27T08:22:39+08:00 Separate fresh and accumulated all-fixed batch timings on isolated MySQL
1dbf129a80 2026-11-27T08:27:24+08:00 Verify exported phase timers once per real HTTP batch with metrics enabled
9a44b3b9dc 2026-11-27T08:31:15+08:00 test(agent): declare meter registry dependency for quote regression
5cf0a10d6c 2026-11-27T08:39:26+08:00 Correlate same-task HTTP latency with per-request locked signing components in isolated load test
0480895c17 2026-11-27T08:52:22+08:00 Select targeted signing contention test with supported measured-load flag
5e0769c01b 2026-11-27T09:02:22+08:00 Resolve identical verified pricing profiles once per quote intent without sharing candidate fences
dbd5f2b51f 2026-11-27T20:28:23+08:00 feat(agent): add immutable confirmed scope and canonical digest contract
641a86e7d5 2026-11-27T20:51:57+08:00 feat(agent): persist confirmed scopes in original requirement transaction
e4379f18c0 2026-11-27T21:05:41+08:00 fix(agent): adapt confirmation identity at security boundary before scope mutations
0fd7cb87c7 2026-11-27T21:08:35+08:00 test(agent): bind mixed SQL fixture values without Long inference
4f67f12ff0 2026-11-27T21:16:18+08:00 fix(agent): preflight scope migration and verify native MySQL confirmation transactions
fd0e3238f5 2026-11-27T21:20:26+08:00 test(agent): execute native migration using Spring SQL script parser
c37c3ea24d 2026-11-27T21:34:13+08:00 feat(agent): add generic capability specifications and deterministic cost classification
0f9d9d8caa 2026-11-27T21:48:31+08:00 feat(agent): add bounded strict capability declaration codec
039ff4a4ad 2026-11-27T22:06:29+08:00 feat(agent): bind capability cost specifications to authorized skill publication
685cad3528 2026-11-27T22:27:18+08:00 feat(quote): validate published scope specs and authorize semantic withdrawal
3d3692e577 2026-11-27T22:31:06+08:00 test(quote): isolate scope publication package fixture directory
6440a9c20f 2026-11-27T22:41:34+08:00 feat(quote): define measured generic cost profiles and strict registration wire codec
c8765269f2 2026-11-27T22:57:43+08:00 feat(skill): deliver published capability bindings through authorized installation targets
efb4005de0 2026-11-28T00:36:44+08:00 feat(economy): persist versioned measured cost route mappings
18e47cc088 2026-11-28T00:41:52+08:00 feat(economy): validate cost route schema through existing maintenance lifecycle
1a1712f35d 2026-11-28T00:59:02+08:00 feat(pricing): connect cost route maintenance to authorized execution receipts
818fb8430d 2026-11-28T01:20:13+08:00 refactor(economy): share typed cost routes in core across pricing and maintenance
85a03f3046 2026-11-28T01:31:50+08:00 feat(agent): separate measured cost references from batch resolved pricing profiles
2e462a5cba 2026-11-28T01:34:31+08:00 test(agent): correct resolver restubbing and batch interaction assertions
3c768c847f 2026-11-28T01:52:18+08:00 Share installed skill authority for measured cost bindings without package IO
9ccea7c393 2026-11-28T02:13:05+08:00 Batch approved installed capability bindings with exact version identity
233780ac31 2026-11-28T02:47:31+08:00 feat(agent): register measured cost reports against installed capability bindings
8948574378 2026-11-28T02:54:43+08:00 test(agent): compile measured registration epoch fixture with collection binding
f5b4245435 2026-11-28T03:21:36+08:00 feat(quote): classify confirmed scopes into generic whole-task cost identities
ca6e00c635 2026-11-28T03:27:39+08:00 feat(quote): batch selected scoped cost plans through existing route resolver
422dbd3f0f 2026-11-28T03:37:47+08:00 feat(billing): persist scoped fixed quotes and retain scope-bound wallet sample facts
780e89a831 2026-11-28T03:42:47+08:00 test(billing): cover scoped mean evidence consistency and decimal boundaries
1ab2c821b5 2026-11-28T03:46:23+08:00 fix(billing): preserve absent schema on authoritative historical quote snapshots
3c91702f0e 2026-11-28T03:55:06+08:00 fix(economy): reject scoped quote schema corruption before reservation
9b0448bf04 2026-11-28T04:00:48+08:00 feat(agent): carry confirmed scope through quote intent and finish
6834255172 2026-11-28T04:08:02+08:00 feat(agent): issue scoped batch offers through existing wallet port
80b0c1a817 2026-11-28T04:16:37+08:00 fix(agent): retain installed skill and capability locks in pricing recheck
e79d38ce42 2026-11-28T04:48:55+08:00 feat(pricing): separate installed capability evidence from cost reports
99a766c017 2026-11-28T04:53:10+08:00 feat(pricing): read registered capability identity without cost reports
488582fba5 2026-11-28T05:13:44+08:00 feat(economy): discover approved scoped policies before group construction
2790c253d6 2026-11-28T05:29:01+08:00 feat(agent): consume scoped costs in ordinary quote preparation and signing
b99a663211 2026-11-28T05:37:00+08:00 fix(requirement): accept confirmed scope at current read edge
03a28f2c63 2026-11-28T05:53:45+08:00 feat(economy): resume scoped study migration under maintenance lock
725e8d8566 2026-11-28T06:13:25+08:00 feat(economy): enroll approved scoped paid samples with wallet reservation
09f1afebdf 2026-11-28T06:23:49+08:00 feat(agent): admit scoped benchmarks inside actual task assignment transaction
dddd676ebe 2026-11-28T06:27:36+08:00 fix(agent): reject unsupported bootstrap starts before reserving task funds
0143f45106 2026-11-28T06:49:46+08:00 feat(usage): decode independently measured cost semantics in native PLAN
010c993146 2026-11-28T07:12:45+08:00 fix(agent): bind native dispatch to typed measured configuration
63b634a88e 2026-11-28T07:17:50+08:00 test(agent): include dispatch configuration cases in quote regression
5b5b4f6b48 2026-11-28T07:26:53+08:00 fix(usage): verify captured child resource against measured configuration and ledger
750baf3cef 2026-11-28T07:45:34+08:00 fix(economy): enroll scoped paid samples by original identity and revoke sources
a7ebd7b66d 2026-11-28T07:48:49+08:00 fix(economy): preserve legacy schema reads and additive source invalidation
41be93dc41 2026-11-28T08:10:48+08:00 feat(budget): read scoped whole-task usage from original native evidence
3682b83b8b 2026-11-28T08:14:17+08:00 fix(budget): compare scoped sample digest with binary identity
8e229bb679 2026-11-28T08:26:41+08:00 feat(budget): connect scoped evidence to resource-aware whole-task publication
d667ba8829 2026-11-28T08:33:48+08:00 test(budget): adapt reference-pricing fixtures to required scoped port
71640a2f97 2026-11-28T08:35:18+08:00 test(budget): distinguish reference port from retained tariff digest
5f43733d94 2026-11-28T08:44:46+08:00 feat(budget): enroll sponsored scope through actual assignment transaction
ccec2d7d88 2026-11-28T08:57:21+08:00 feat(budget): verify sponsored scope sources in whole-task publication
66ec975432 2026-11-28T09:15:46+08:00 Use immutable workspace byte metadata in scoped quotes and enrollment
23f74ef1e7 2026-11-28T09:38:07+08:00 test(budget): verify storage-scoped assignment through real SQL and HTTP
3d9e5f454c 2026-11-28T10:03:32+08:00 test(budget): exercise scoped HTTP quote through reserve and acceptance
89747987e6 2026-11-28T13:36:11+08:00 feat: select approved scoped pricing policies through existing maintenance entry
763856667b 2026-11-28T13:39:40+08:00 fix: read explicitly empty native skill snapshots for local cost capture
9f24556807 2026-11-28T20:08:52+08:00 feat(economy): import pinned scoped benchmark and approved study originals via maintenance
9013dc0b4c 2026-11-28T20:19:44+08:00 feat(economy): import exact sponsorship and reviewed closure originals without activation
a359284380 2026-11-28T20:37:46+08:00 feat(economy): export complete reviewed scoped benchmark observations
1b19db807e 2026-11-28T20:45:47+08:00 feat(economy): evaluate frozen whole-scope forecasts with exact resource tariffs
21895d7d66 2026-11-28T20:51:36+08:00 feat(economy): freeze scoped study tariffs from reviewed sources and database catalog
ee9ff4873c 2026-11-28T22:09:56+08:00 fix(chat): carry granted confirmed scope into private execution context
```

</details>

### web

基线 `7303d447886154b1b864be2e2dce44746997b632` → HEAD `89810f4a5056113e9c786efe9bf617f35b7d862c`；祖先范围24个提交。

26 files changed, 760 insertions(+), 253 deletions(-)

<details><summary>提交列表（含集成历史）</summary>

```text
1d343ad 2026-11-23T23:07:28+08:00 按检索状态展示全部授权候选，推荐不提供报价
4ec9c7a 2026-11-23T23:13:30+08:00 统一三处确认承办入口的报价前置条件
515b56b 2026-11-24T05:23:45+08:00 Separate selected-assignee budget intent in the offline hall prototype
bc35815 2026-11-24T05:28:25+08:00 Wire selected-assignee budget intents into hall data and confirmation
ee8899c 2026-11-24T05:36:01+08:00 Route roster selection through task budget review and preserve explicit confirmation
256ed26 2026-11-24T05:41:34+08:00 Scope final-layer budget fixture to the open-detail case
a1b857a 2026-11-24T16:38:13+08:00 Allow explicit candidate-bound initial delivery selection without starting execution
28b514e 2026-11-24T19:35:13+08:00 Polish the matters toolbar and wide list layout
092a8f0 2026-11-25T04:12:04+08:00 Keep manual shortlist when retrieval had no authorized evidence
94bd3fb 2026-11-25T07:46:33+08:00 Integrate verified recommendation and standalone budget UI with current matters toolbar
2cc2536 2026-11-25T09:44:44+08:00 Reproduce manual agent loss during same-version budget reconciliation
a99c8d3 2026-11-25T09:49:21+08:00 Preserve explicit assignee selection across same-version detail reconciliation
6281e69 2026-11-25T11:25:17+08:00 Explain explicit re-quotation after billing configuration is ready
35b6491 2026-11-26T09:07:29+08:00 Remove assignee ratings and preserve evidence-ranked manual selection
6573ddb 2026-11-26T09:55:35+08:00 Let owners choose an installed skill and requested artifact format before quoting
8c1133a 2026-11-26T11:36:04+08:00 Preselect the first eligible evidence-backed assignee in matter details
661c1c7 2026-11-26T15:04:25+08:00 Present issued fallback as a fixed task price
2f482d8 2026-11-27T01:21:57+08:00 Quote the authorized candidate set before selection and bind confirmation by agent
8b3c748 2026-11-27T01:26:54+08:00 Assert both eligible manual candidates receive a quote before selection
7b83e8d 2026-11-27T07:32:53+08:00 Upload multiple hall materials serially and recover uncertain files without replay
4daa0e3 2026-11-27T22:57:43+08:00 fix(skill): accept typed cost bindings without exposing them in the UI
a29a5e1 2026-11-28T04:28:44+08:00 fix(juyiting): present fixed quotes without internal cost diagnostics
f18ab8c 2026-11-28T04:32:58+08:00 fix(juyiting): default to an available server-priced recommendation
89810f4 2026-11-28T05:37:01+08:00 fix(hall): consume scoped requirement in point-and-start
```

</details>

### runtime

基线 `e66a66a60e23c108c3f3f1e3631d08eb269ace78` → HEAD `54c5e4dcb3c67c6de382607e3be229958b849c63`；祖先范围114个提交。

90 files changed, 8117 insertions(+), 283 deletions(-)

<details><summary>提交列表（含集成历史）</summary>

```text
6f34d6f 2026-11-21T12:58:10+08:00 Provide direct plain-text Chinese PDF generation in document workbench
63c0f3e 2026-11-23T23:46:39+08:00 Preserve metered root and request evidence before dispatch
4cba7fb 2026-11-23T23:47:54+08:00 Bind capture to admitted run and package source adapter
9094e71 2026-11-23T23:53:11+08:00 Forward authenticated Responses requests only after durable metering on restricted port
1453a91 2026-11-23T23:58:33+08:00 Stage only ephemeral credentials and attest metered native engine startup
ac0a7d1 2026-11-24T00:04:22+08:00 Meter per-response evidence and link durable request revisions without replaying dispatch
04150fd 2026-11-24T00:06:14+08:00 Close response observer factory
d696b46 2026-11-24T00:17:54+08:00 Seal stopped metered root against durable evidence, retain until acknowledged
3cecbd6 2026-11-24T00:36:16+08:00 Capture admitted fresh native runs at measured egress; preserve watermark during suspension
139ba58 2026-11-24T01:20:59+08:00 Deliver root capture revisions with correlated durable ACKs under live and stopped ownership
afd6f59 2026-11-24T01:24:44+08:00 Recover original metered receipt after lost HTTP response on authenticated native transport
760afa3 2026-11-24T04:07:25+08:00 Record comparable native dispatch configuration separately from per-run PLAN identity
baafdf3 2026-11-24T04:08:06+08:00 Verify measured native launch group on the real isolated engine with local TLS fixture
e26f869 2026-11-24T06:11:28+08:00 Measure prospective native configuration using the same installed profile as dispatch
633ca7c 2026-11-24T06:15:05+08:00 Bind prospective comparison to process-verified native installation and configured route
a95fc34 2026-11-24T06:17:04+08:00 Derive pre-dispatch task tools and instruction commitment from the native dispatch owners
077b53f 2026-11-24T06:28:56+08:00 Exercise metered receiver with reusable loopback Runtime peer and exact RESPONSE replay
2b50ed5 2026-11-24T06:31:23+08:00 Bind isolated metering peer checkpoint to its fixed execution snapshot
468f301 2026-11-24T06:54:36+08:00 Reject ambiguous metered response evidence without changing business transport
12da65d 2026-11-24T06:58:43+08:00 Project metered response JSON incrementally without retaining generated output
8dea4a3 2026-11-24T07:02:48+08:00 Bind the metered PLAN to the dispatched snapshot before launch
d3b00d1 2026-11-24T07:11:44+08:00 Observe cost-relevant structure at the actual streaming model upload
2727ea1 2026-11-24T07:14:31+08:00 Diagnose actual isolated test CLI tool and message schema without logging payload values
97cda5a 2026-11-24T07:17:06+08:00 Classify actual CLI tool namespaces recursively and exercise socket-level downgrade
8e33861 2026-11-24T07:19:40+08:00 Verify durable metering files and empty response claim directories after drain
659bc11 2026-11-24T07:24:04+08:00 Link outgoing tool history to completed execution-local artifact calls
2f00a11 2026-11-24T07:38:14+08:00 Measure restricted native task artifact turns at the actual HTTP boundary
85b2527 2026-11-24T07:44:03+08:00 Bind isolated two-request evidence to independent pre-execution task measurement
e06bcbb 2026-11-24T09:44:53+08:00 Recover linked stopped root epochs without dropping prior requests or conflating acknowledgements
ce7f20f 2026-11-24T09:50:42+08:00 Resume only stopped matching metered producers and isolate turn reconciliation from provider requests
ef764d5 2026-11-24T09:53:10+08:00 Verify reconciliation against original durable message and turn on the restarted native engine
999dfc9 2026-11-24T09:55:37+08:00 Exercise the resumed source and its lost acknowledgement with the Java integration peer
984585e 2026-11-24T10:02:05+08:00 Keep local-result recovery distinct from permission to start a native turn and probe empty-thread recovery
5f20377 2026-11-24T10:05:20+08:00 Admit resumed source only after exact original thread restoration; fail closed on missing rollout
26807ae 2026-11-24T14:15:47+08:00 Measure explicit local-task configuration on the fenced runtime transport without starting an execution
2330831 2026-11-24T15:07:35+08:00 Observe session-local prepared profile drift independently of task output tools
84ff581 2026-11-24T17:03:50+08:00 Verify prepared LOCAL_ANSWER against metered structured execution
7576b6d 2026-11-24T17:17:24+08:00 Replay signed Java selection on the registered Runtime adapter and verify measured answer
79c84b4 2026-11-24T17:30:20+08:00 Exercise real native text file delivery and conservative usage closure
2e771bf 2026-11-24T17:34:40+08:00 Mirror explicit file comparison contract in native delivery fixture
ba86421 2026-11-24T18:00:36+08:00 Execute the actual queued wire command with an isolated local Responses fixture
e544540 2026-11-24T18:05:55+08:00 Separate native fixture output from diagnostic stdout
80a4130 2026-11-24T19:45:42+08:00 Compare same-task discussion instructions with prospective native configuration before model traffic
416abc2 2026-11-24T20:31:50+08:00 Bind durable discussion source journaling and stopped recovery to the original inbox snapshot
6dc3908 2026-11-24T20:33:45+08:00 Exercise discussion recovery through the real metered TLS outlet without granting billable coverage
a86f4ea 2026-11-24T20:37:05+08:00 Join response observation writes before checking discussion capture evidence
326acff 2026-11-24T20:59:42+08:00 Separate metered text discussion bootstrap from native privileges
1eaf420 2026-11-24T21:05:43+08:00 Bind text discussion engine lifecycle to one durable source
1242f91 2026-11-24T21:10:24+08:00 Run enrolled discussion on its claimed route without splitting authorized history
9d3fa7d 2026-11-24T21:15:46+08:00 Exercise managed text discussion against a real isolated app server and local TLS fixture
b753631 2026-11-24T21:18:47+08:00 Feed captured-turn integration through the durable JSON ingress
f1d9f8a 2026-11-24T21:21:43+08:00 Retain minimal discussion source binding beyond business archive retirement
f8eaf23 2026-11-24T22:01:57+08:00 Deliver sealed discussion evidence on original background and stopped handover lanes
78103d8 2026-11-24T22:05:20+08:00 Seal discussion at verified writer shutdown and separate handover receipt from coverage
2c601df 2026-11-24T22:11:55+08:00 Separate discussion network allowance from local evidence verification
0cd4c6b 2026-11-24T22:17:02+08:00 Exercise frozen discussion delivery against authenticated loopback Java peer
0a8dec8 2026-11-24T22:25:36+08:00 Check original sealed source survives a device rotation during ambiguous delivery
4acb19d 2026-11-24T22:29:21+08:00 Back off only repeatedly denied discussion sources without losing original evidence
e652296 2026-11-24T22:35:33+08:00 Measure on-disk sealed discussion delivery across unequal queued sources
b692dbb 2026-11-24T22:38:35+08:00 Reuse current sealed audit expectations when checking previously delivered records
439e0ed 2026-11-24T22:39:53+08:00 Reject disappearance between a sealed audit and its delivery listing
ecb5934 2026-11-24T22:46:37+08:00 Compact per-pass discussion ACK expectations to three verified digests
e9966a9 2026-11-25T00:00:33+08:00 Make rotation fixture lose the real response after commit before receipt handoff
6d152d8 2026-11-25T00:21:26+08:00 Restart cutover peer against sealed discussion files without recreating an execution
1f5242f 2026-11-25T01:44:08+08:00 Inspect sealed discussion receipts without sending or repairing evidence
0712448 2026-11-25T01:49:16+08:00 Expose scoped discussion receipt counts without opening a session
539be7d 2026-11-25T05:23:32+08:00 Compare sealed discussion IDs with an independent scoped roster in the existing audit
4836e02 2026-11-25T05:24:23+08:00 Use the module writer throughout the independent roster fixture
48bc4e8 2026-11-25T05:24:49+08:00 Restore the removed test ACK with its required private mode
6423b08 2026-11-25T08:13:16+08:00 Reuse scoped chat gateway for authorized native image operations
8b93378 2026-11-25T11:32:51+08:00 Inspect original receipts for managed and adopted Runtime subjects
c9c9133 2026-11-25T11:34:21+08:00 Exercise hosted receipt inspection on the original dispatch through the CLI
7a1ca9a 2026-11-25T11:34:50+08:00 Decouple offline image processing from native provider execution
eaf3462 2026-11-25T11:35:44+08:00 Use canonical binary in the hosted CLI fixture and document inspection scope
e7ffc99 2026-11-25T11:56:11+08:00 Bind offline receipt inspection to original installation and host
b426a52 2026-11-25T11:59:53+08:00 Write live MySQL peer fixture receipts directly to configured inbox
a34f075 2026-11-25T12:47:13+08:00 Merge commit '6f34d6fb6b6354098603ec98945c08470537bb6a' into codex/develop-release-20261125-124421
d6330d8 2026-11-25T12:50:10+08:00 Merge commit 'b426a52574a1f7bde8ea9f125684b164ff108d30' into codex/develop-release-20261125-124421
f98bd15 2026-11-25T14:05:24+08:00 Merge commit '7a1ca9a4' into codex/develop-release-20261125-124421
7295832 2026-11-25T18:12:10+08:00 fix(metering): validate client discovery and zero-write usage breakdowns
5ebadd3 2026-11-25T18:27:28+08:00 fix(metering): preserve API usage projection after extension validation
9d1fda4 2026-11-26T09:51:43+08:00 Separate measured native image child routes from the parent text route
5d12512 2026-11-26T10:08:00+08:00 Measure the selected pinned image route on authenticated task probes without execution
4d28bf7 2026-11-26T10:20:24+08:00 Deliver the metered host image child alongside parent observations without replay or scratch discovery
f089a40 2026-11-26T10:47:22+08:00 Bind the sealed usage journal to the one reserved host image invocation
2f01afb 2026-11-26T10:51:27+08:00 Include image evidence reader in isolated engine payload
6206c21 2026-11-26T11:11:05+08:00 Deliver image capture final after both original provider ledger receipts
f9f096f 2026-11-26T11:13:39+08:00 Seal pinned image route only with a complete parent and the reserved child
d52bbea 2026-11-27T01:54:28+08:00 Publish premeasured image configuration on authenticated registration independently of task quotes
6f244a3 2026-11-27T02:00:00+08:00 Bind image capture to verified installation and exact file-output tool contract
3488288 2026-11-27T04:17:17+08:00 Bind image task parent effort from same-model operator readback at selection and launch
bfe1171 2026-11-27T05:13:50+08:00 Seal metered native success under its original writer fence before releasing the adapter
2f88aa8 2026-11-27T05:22:22+08:00 Classify the measured developer tool catalogue and all-turns context without accepting unknown costs
075ebb4 2026-11-27T06:27:41+08:00 Exercise pinned edit with a decodable original and assert its parent visual carrier
1ee93b1 2026-11-27T22:58:01+08:00 feat(runtime): preserve authenticated capability semantics in installed descriptors
fc461ef 2026-11-27T23:30:49+08:00 feat(runtime): encode generic measured cost profile reports with API canonical identity
1182839 2026-11-27T23:34:51+08:00 fix(runtime): include cost profile codec in controlled execution payload
34ce341 2026-11-27T23:46:46+08:00 refactor(runtime): share installed cost configuration projection without execution authority
22c391f 2026-11-28T00:59:02+08:00 feat(skills): expose versioned cost route maintenance through execution socket
c214e11 2026-11-28T01:32:11+08:00 fix(runtime): encode measured cost route references without tariff authority
78defc7 2026-11-28T02:17:42+08:00 Record measured provider references from actual resource adapters without tariff authority
3e4623b 2026-11-28T02:29:05+08:00 fix(runtime): ship measured resource route module in execution payload
03ea74c 2026-11-28T02:34:24+08:00 test(runtime): run shipped route import with engine dependencies
3f4c1d1 2026-11-28T03:11:56+08:00 feat(runtime): publish installed measured cost profiles through authenticated registration
ed94768 2026-11-28T06:39:25+08:00 refactor(runtime): measure cost semantics from actual launch independently
e5a069e 2026-11-28T06:49:46+08:00 feat(runtime): bind actual cost observations to immutable capture PLAN
bde95e8 2026-11-28T07:26:53+08:00 fix(capture): carry original reserved child resource into final reference
ed2951c 2026-11-28T13:36:48+08:00 feat: encode explicitly measured composite cost profiles
78720be 2026-11-28T13:53:02+08:00 test: characterize actual local shell source identity in metered execution
f3fcc38 2026-11-28T14:00:24+08:00 feat: bind actual local shell usage and measure installed local skill costs
e0e4fa4 2026-11-28T15:10:43+08:00 fix(usage): resume isolated text discussion captures on original thread
e3b6c48 2026-11-28T15:17:49+08:00 fix(usage): separate discussion token observation from cost coverage
dfe485c 2026-11-28T16:42:31+08:00 fix(runtime): share installed instruction cost observation with preparation
54c5e4d 2026-11-28T21:54:19+08:00 fix(pricing): measure installed adapters without inventing image outputs
```

</details>

最新状态：Runtime 54c5e4d实测1005通过、10跳过；API ee9ff4873c远端验证失败，未发布。主线仍缺真实组合配置生产、议事/原生完整计量关联、普通入口确认范围生产者、真实样本验证。1文是已有兜底，不是新算法完成。


## 2026-11-29 固定确认范围执行上下文验证

API `17e268d6975345bdfbfe272e5008a44165bdee00`完成原`ee9ff4873c`失败归因及复验，223实际测试0失败/错误，指定worker133.1秒含证据。新加入selector的旧private fixture不符合现行仅native私聊准入；改为真实bounty验证原历史读取，并增加private拒绝/无读取断言，不放宽生产边界。固定需求版本中的数量/单位/依赖/附件引用进入私有上下文，用户可见文本不加技术字段。证据 `cyf-rb-1123-scope-context-api-03`，原02失败保留；已推review分支，未部署、未验证生产FULL。C1实际组合配置及C2议事/原生异构成员完整计量仍未闭合，不宣称普通新均价已上线。

## 2026-11-29 议事/原生异构配置绑定（结构切片实测通过，整链未完成）

- API `8b20dcb7f649e0e2590fb3d9cdfd3972c08ca0b1`、tree `684a1ad12dcfd295d28039654b571103360047a6`：MeasuredCostProfile增加独立discussion配置；报价及研究解析全部阶段路由并集；整单读取由可信来源区分原生/议事，各自比较真实配置SHA，声明议事必须存在议事成员，同时必须存在原生执行成员。任何缺阶段/错配置返回空操作集，不遗漏费用。
- 指定worker批次`cyf-rb-1123-discussion-config-api-01`：243实际测试、0失败/错误，156.629秒含证据返回；包含跨JS/Java fixture、缺映射/撤回锁读、MySQL异构/缺阶段/冒用整单SHA及共享路由研究回归，分层及fresh JAR成功。仅worker包，没有部署。
- Runtime `9103151f16b684587b1e9a5d0c96a99089602b53`、tree `e8ee890672d6f87b506efa31c5285f7a4178cc32`：可选discussion严格编码、配置变动推进修订、两阶段去重路由≤128；显式null/false/undefined不能静默降级为未声明。`cyf-rb-1123-cost-config-runtime-05`实际1008通过、10跳过、0失败，205.452秒含证据返回，未部署。
- 详设§4.1.1a明确来源和失败范围。仍没有Runtime实际议事配置生产、Chat原始准入冻结/可信source适配和完整coverage；原CHAT_SOURCE_UNVERIFIED_V1不变。真实组合生产者、真实样本/独立留出、普通已确认范围上游及生产FULL仍缺；本轮不能算普通新报价上线。


## 2026-11-29 原始议事准入与显式组合实测（尚未上线）

- API `c138908030a2912b36601db96d94c3212e5184be`，tree `cd03cf70e02d208aa676140ccb115894361c6091`，`cyf-rb-1123-discussion-lifecycle-api-03`：276个实际用例，0失败/错误，141.318秒含证据回传。核实两个独立MySQL原始grant/bootstrap准入用例与缺真实策略不虚构capture用例确实运行；回执及selector见任务目录该批`verified-selectors.json`。包括真实Chat原始source适配、独立discussion策略冻结，去掉闲置rollout属性，缺策略保留原未计量成员。只有worker包，未安装。
- 保留lifecycle01失败：旧端到端fixture在进入本次准入前仍断言退休向量估价65文，现行未确认范围为1文；没有改写65断言或伪称其通过。新独立源准入MySQL测试不依赖旧估价前置；lifecycle02因既有agent-1错误标记OPAQUE被身份验证拒绝，03只修夹具为LEGACY_CANONICAL，未放宽生产身份校验。
- Runtime `e9dfe233e44923b0cf2f0097e71b3ebbe6df926c`，`cyf-rb-1123-cost-config-runtime-07`：1014通过、10跳过、0失败。主体自有`pricingScopes`解析真实已准备安装与版本绑定，一次测量明确的完整local多技能执行配置，不枚举笛卡尔积、不拼单技能价。真实CLI+TLS夹具多技能实跑通过，但provider用量为隔离合成输入，不是生产样本或精度验收。独立付费组合仍未证明。
- Runtime注册策略变更`10e4c6922b8021dead8bbcd89bec7232c8d41245`正在独立08批验证；新发现仅有discussion measurement且无materials/native声明时readiness不会刷新，已在`8d48caa`沿原注册通道修复并增加回归，尚待下一固定候选验证。旧08批不能证明8d48caa。
- 剩余主线仍是完整多轮/材料/替代dispatch的原始计量成员生命周期、生产实际profile/quoteSpec/绑定/价本初始化、真实完整基线及独立HOLDOUT、已确认范围入口、固定报价/接单/结算与上线FULL。普通1文不是新算法成功，不把当前结构用例升级为生产完成。


### 2026-11-29 注册测量刷新补验证
Runtime `8d48caa48a005cc226b788a8022dcde41216cddb`、tree `1e543e7e09db2fcf3db0e12901369d0b8bdaf6b3`，`cyf-rb-1123-cost-config-runtime-09`实测1026项、1016通过、10跳过、0失败，205.413秒含证据返回。新增“measured text discussion refreshes registration without declaring material readiness”实际执行；修复独立discussion测量不因材料声明缺失而漏发注册，仍尊重关闭/销毁及原注册确认。08原候选也独立通过。未部署；生产两个主体实际LOCAL_FILE仍被text-only策略拒绝、第三主体缺材料runtime，需独立真实文本执行owner而不是删除guard；真实样本和FULL尚未完成。API276项实测与Runtime本轮结果均非生产完成。


## 2026-11-29 纯文本议事执行owner已落实（真实隔离测试通过，未部署）
- Runtime `9889d2a2b3ca7f4079d6ed61077c02eef60de002`、tree `f89d2c23a2d6592d97816190d3baa8354b5eb42b`。此前生产两个LOCAL_FILE主体不能宣称无材料工具文本捕获、无inputCarriers主体不构建runtime的来源缺口，现改为独立`TextDiscussionProfileRuntime`，复用既有隔离实现、主体原provider及chat模型，不改/停材料能力，不删原usesChatFiles guard。
- 原启动串行gate、注册声明、pricingProfiles、runClaimedDiscussion、dispose统一引用同一`state.textDiscussionProfileRuntime`。纯文本HOME/probes放主体工作根`.discussion-runtime/<scope>`，不借旧材料/原生HOME。无新增开关，不在报价时调用Runtime/模型。empty supportedInputs仅在该纯文本owner合法，始终不产生材料声明或假carrier evidence。
- `cyf-rb-1123-cost-config-runtime-10`：1030项、1020通过、10跳过、0失败；207.090秒含证据，包仅worker。verified-summary.txt核对新增真实CLI+TLS测试确实执行：无材料证据完成隔离测量，真实openDiscussionAdapter无文件工具，原PLAN绑定实际配置，不复制后端伪期望配置；初始化0模型请求，不拿它冒充真实成本样本。另测主体私有路径、single-flight、材料失败独立及关闭抑制迟到ready。
- 当前没有运行中的build/deploy。API仍c138908030、已测试276项；Web未动。生产仍API763856667b，Runtime旧候选，未安装本轮owner，不声称真实注册已有非空profile。
- Q1后续实际配置仍缺技能quoteSpecs/安装绑定，C1显式local组合producer已实现；Q2/Q3需要真实自有确认范围、授权原件、执行/完整用量、复核、维护登记发布。多轮/材料/替代dispatch仍未覆盖，不伪造0或删成员。Q4是已澄清范围的消费者验证，按tasks明确边界不新增CLARIFY-01/普通自由文本生产者；不能把此上游延期反复当新待开发功能。
- 新定位Q3维护消费者边界：当前SharedBudgetEnrollment只有import-approved/register-approved/select-approved/export-reviewed/export-scoped-reference，不创建测试任务/确认scope/派发。confirmScope要求真实AgentTaskRequirementConfirmationActor，不能在维护进程mock用户或直接SQL填scope；assignSponsoredForDeliberation目前也只有领域实现，无main消费者。应核实/补足原授权维护调用链，使用实际自有明确测试任务，不再只扩展导出工具。原审批/复核事实不能凭fixture生成。普通入口仍合法1文兜底，不代表算法交付。


### 2026-11-29 已确认结果接入边界：需明确调整权限，未擅自开放
对API `c138908030a2912b36601db96d94c3212e5184be` main源码再次核实：`confirmScope`、`assignSponsoredForDeliberation`仍只有实现，没有生产调用者。现有requirements/current仅GET，requirements/edit写正文和附件；SharedBudgetEnrollment只导入/登记/选择/导出。`AuthenticatedRequirementConfirmationActor`必须验证真实JWT及同一EsContextHolder，不能在维护进程mock用户、直接填scope列或把自由文本当确认。详设§2.3当前明确内部结果命令、不新增公开绕过澄清HTTP；Q4又要求已确认结果真实联合验证，这两个约束之间缺获准接入路径。
没有擅自扩展为澄清UI或开放新接口；需要确认是否允许增加原登录用户授权的结构化结果确认接口（只消费完整已澄清数据、不推断、不调用模型），否则需指定获准的内部生产者。证据`confirmed-scope-production-entry-audit-20261129.json`。其它已测候选和原生产状态未改，不声称上线完成。本问题不是“没数据”等待用户提供样本，而是实际确认授权/入口边界。


### 2026-11-29 文本议事实执行闭合补验（非生产样本）

Runtime `282283d23807fb0affc729fbfbc3942d7fe21a5c`、tree `39a16a2c5626da0883994fd3e6582c289ec1f8d7`，指定worker批次`cyf-rb-1123-cost-config-runtime-11`，1031项/1021通过/10跳过/0失败，209.223秒含证据回传。实际读取test.log确认两条真实CLI隔离测试均未跳过：保留未测量owner的SEALED_INCOMPLETE负例，新增TextDiscussionProfileRuntime先测量再执行BOOTSTRAP与DELTA两轮；每轮独立capture、实际provider请求前持久化请求原件、准确记录夹具12输入/3输出token、均DRAINED，恢复只核验不重放模型；两轮复用原私有thread。PLAN使用独立测量的discussion配置，测量本身零模型请求。

此项补足先前仅启动未运行模型turn的测试缺口。provider仍为本地TLS合成SSE，不是生产费用样本或精度证明；Runtime私有DELTA通过也不代表API后续轮次/替代派发计量准入已经接通。本批只在worker打包，未安装，未改生产配置。已确认结果入口授权问题仍待用户明确，未新增确认HTTP、未伪造用户确认或批准基准。
