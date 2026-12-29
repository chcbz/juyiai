# 二次核查：哪些保留、哪些必须更改

2026-12-27，使用本机固定 Git 对象。根 `git ls-tree 7dcc9b13 api web runtime` 与三仓本地 `origin/develop` 引用吻合，完整 commit/tree 见 [integration.yaml](integration.yaml)。当前工作区为旧分支，非候选；远端只读查询 7 秒超时，不能证明是远端最新或生产版本。以下是可复查的静态约束；没有拿旧版评审作为 V2 签字。

| 核查点与源码位置（路径相对各仓） | V2 裁决 |
|---|---|
| Web `src/components/world/JuyiHall.vue:395,2801`、`src/components/juyiting/BountyPanel.vue:338–362`：嵌入入口和单目标拒绝仍在 | 单人路径原样保留，显式新方案动作，不把数组硬塞给 `assignTask` |
| Web `AGENTS.md:7–16`、`prototypes/juyiting/specs/prototype-spec.md:P01–P14` | 交互实现必须先在现有产品原型走通，UX 与 Web 源码有依赖，不算两个能立即并写的界面任务 |
| API `AgentServiceImpl:1193–1216,1519–1572`、`AgentLegacyTaskCompatibilityService:249–259,460–477` | 新单上限 1 不能拿来做团队预演；启用团队后只写计划项，不能再每人生成兼容默认项 |
| `AgentTaskExecutionGrantServiceImpl:308–340,1152`、`AgentTaskExecutionGrantSchemaInitializer:66–73`、`TaskBillingService:17–25` | 不循环点将。一个活动主授权＋收窄子授权；扩展报价绑定，不能重复预占 |
| `ChatBountyDiscussionAdmissionService:86–89`、`JuyitingConversationScopeService:82–107` | 原正式对话仍单主责。团队拒绝空目标推断、全员广播和隐式共享；非团队不改变 |
| `AgentTaskAggregationCalculator:16–65`、`AgentWorkItemDependencyServiceImpl:48,338–340` | 旧聚合按所有必需项统计。新代只计算生效映射；旧稿/替代项不能污染。物理项累计上限 500 也约束历史返工，预留取消可读空间 |
| `AgentSelectedOutputFinalizationServiceImpl:579–589`、`AgentTaskFormalDeliveryServiceImpl:123,165–180,251–262` | 前者查唯一必需项，后者查总共一项且必需；另有活租约 SQL CAS。团队需唯一收口项和专门封存消费 CAS，不能只去掉 size 判断 |
| `AgentWorkItemLeaseServiceImpl:432–457` | 过期不能用普通结果提交；服务端在租期内持久封存后才允许只补交，过期自报不算 |
| `AgentTaskFormalDeliveryDecisionServiceImpl:128–177`、`PersonalWorkspaceExecutionDaoImpl:132–136` | `closeTaskMembers` 冻结执行计量成员集合，不等同于将所有任务成员改成 done。前者每事项一次，后者对参与成员分别执行 |
| `PersonalWorkspaceConversationRuntimeController:39–204`、`PersonalWorkspaceExecutionServiceImpl:77`、Runtime `conf/codex-bridge/native-execution-runtime.mjs:51–87`、`schemas/execution-binding-v6.schema.json` | 已有原生领取、续租、输入、结果提交；不再另造整套运行时 HTTP。新团队上下文与执行合同 6 分层协商，不能给封闭 schema 塞字段 |
| 根 `specs/architecture-convergence/development-principles.md` §2–3、`specs/task-scheduling/spec.md` | 不再每 5 秒全量轮询。事件提示、版本快照、可恢复可靠唤醒；不让客户端决定执行事实 |
| V1 `contract.md:11,18,36,51` | 删公共层双人 ID、固定 A/B/F、按字母退改和 120 字限制；改参与者、依赖、输出端口、目标节点集合。字数和双资料属于模板规则 |
| 当前 `AGENTS.md` 与 `docs/implementation/MODEL_ROUTING.yaml`；目标根同名文件、`.codex/config.toml`、`ops/orchestration/README.md:58–63` | 当前仅 1 Writer；目标 3 Writer、1 只读、主控共 5 线程。编排器 `claim` 不是路径排他证明，`next` 仅状态展示。必须先核真实容量、授权与路径，再并发 |

API 位置按唯一类名检索：`git -C api ls-tree -r --name-only 3757b93b4 | grep /AgentTaskFormalDeliveryServiceImpl.java`，再 `git -C api show 3757b93b4:<路径>`。Web、Runtime 同理。旧 Web 定向基线 217 通过、4 失败为上轮记录，未复跑；三项源码字符串及一项 env 断言必须复核真实行为，见验收。没有把行业经验当成聚义 AI 的效果证据。

本轮外部资料查询未取得可核验正文，不复用未核实的行业数字。可检验的结论限于上述代码约束、静态合同与排程；“行业最优、好用、省钱、提速”均未被证明。

## V2.1 跨用户接单补查（同一 API 快照 `3757b93b4`）

- `AgentExternalServicePolicyController:50–52`、`AgentExternalServicePolicyServiceImpl:62–112`、`AgentExternalServicePolicyMapper:63–99`：已有事项候选、自有或外部开启接单、按真实执行归属判断就绪与报价目标的能力。应复用，不另建用户邀请池。自有目标报价版本为 0。
- `TaskAssigneeAuthorityServiceImpl:27–65`、`AgentTaskExecutionGrantServiceImpl:308–379`：当前单人链路已区分任务归属与执行归属，外部新签约检查开关，在办核冻结身份与绑定。自有锁定时策略版本可空。现有单目标授权不能代表整个团队，新增按槽位校验是必需改造。
- `TaskBillingServiceImpl:346–370`：现有普通任务验收从托管划入系统 TASK_FEE，取消退回付款人。不能从可接单推断已支持按提供者分账。

## V2.2 资金链路补查（API `3757b93b4`）

`economy` 的 `FundedBountyCaptureCommand` 只有一个 agentId。`FundedBountyCaptureServiceImpl:45–117` 有同一物理事务、全局账户锁序、托管版本和逐项核对的可复用模式，但它要求未动用的完整托管，向单一 AGENT/EARNINGS 付款，分录幂等种子按类型而非多人槽位区分。不能循环调用来做多人结算。普通 `TaskBillingServiceImpl` 的 TASK_FEE 路径也不能用于团队分配。V2.2 的团队收款器、限制余额继承、替换后原受益保护属于拟开发能力，非已具备。

## 2026-12-28 补核｜行业做法能支持什么决定

| 一手材料 | 可迁移的经验 | 聚义 AI 的决定与反证条件 |
|---|---|---|
| Anthropic，多 Agent 研究系统 <https://www.anthropic.com/research/multi-agent-research-system> | 主责拆分、独立上下文、并行后汇总；高依赖任务未必适合，额外用量需有足够价值 | 保留单人默认路径。两个可独立验收的交付件才值得比较分工；具体试验若未通过质量、时间和成本门槛，不提高入口权重。不套用研究任务的提速或成本倍数 |
| OpenAI Agents SDK，A2A 执行与审批恢复 <https://openai.github.io/openai-agents-python/a2a/executor/> | 审批与主体、任务及代次绑定，原子领取；结果不明先核对。关闭订阅不是取消工作 | 聊天内容不能代签，预览成功不等于可签约。丢响应查原；单独验撤回和竞签、断线和取消、资金解冻和成本核销 |
| LangGraph，函数式工作流 <https://docs.langchain.com/oss/python/langgraph/functional-api> | 可恢复流程须区分确定性计算和有外部影响的操作，重放不能重复触发副作用 | 分开验证采纳、模型消费、计量和扣款；在各提交点断开后对照数据库和受信回单，页面恢复不证明没有重调 |

这些资料提供设计对照，不要求引入对应框架。**跨所有者组队、逐岗分账、2–3 人默认规模、入口位置都是本产品的选择，不是外部资料证明的最优解。** 仍以[本地反例与配对试验](acceptance.md)为准。
