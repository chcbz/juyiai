# 经济交易、技能市场与托管收费

<a id="closure"></a>
## L1 现行规格（2026-12-27）

本规格从用户确认已有金额开始，覆盖文钱包、事项结算、付费技能、租约、Runtime 归属和人民币成本账。推荐及报价算法不在本轮变更和验收范围。保存需求、推荐或试算不构成承办和扣款授权。

文钱包按整数文记录可用、预占与结算。事项单轮失败不等于取消；返工沿用原预占。用量回执只更新成本事实，不触发第二次扣款。实际费用未知时保留待核实状态，不把未知金额显示为免费。

| 项目 | 业务规则 | 合同与测试入口 |
|---|---|---|
| 钱包与活动 | 同一资格重复领取只有一笔；可用、预占及整数文流水一致，余额不足不写半笔交易 | [资金验收](acceptance.md)、`EconomyWalletHttpMySqlTest` |
| 事项结算 | 确认承办与预占原子提交；返工不加扣；验收与取消互斥且重放不再过账，异常全部回滚 | `AgentTaskBillingMySqlTransactionTest`、[全局资金用例](../juyiting-unified-experience/global-regression.md#cases-econ) |
| 技能交易 | 安装、升级按原订单预占；可信应用结果扣一次；明确未生效且终止才退；可重试或结果未知不误退，不重复执行 | [管理合同](../juyiting-skill-execution/management-contract.md)、`SkillManagementTransactionTest`、`skill-install-manager.test.mjs` |
| 租费与收尾 | 两种部署的首期、续租分离；未就绪不扣；欠费满15天按正式交付状态验收或取消，主动移除不得套用自动结算 | [租约调度](../task-scheduling/acceptance.md)、`HostingRentRenewalMySqlTest` |
| 归属隔离 | 托管旧执行停止、证据送达、私有清理后才交接；公共技能保留不继承私有授权；自部署复用主服务而非旧主体；旧回执不转给新用户 | [接入验收](../runtime-self-host-onboarding/acceptance.md)、`HostingRentFinishingHandlerTest` |
| 成本账 | 用量按原身份持久化，业务回执与成本回执独立，迟到/重试不重复；未知不补零，人民币成本不改文钱包 | [成本规则](beta-wen-billing.md)、`UsageCostServiceMySqlTest`、`native-usage-receipts.test.mjs` |

技能激活和重新启用时，Runtime 先在私有目录校验安装标记及内容摘要，再切换并复核。安装命令超时或结果未知时保留原订单，按原身份核对，不凭超时推断已扣或可退。修复不重放历史订单。

[实现边界](design.md) · [组件改动](tasks.md) · [验收与证据](acceptance.md#closure-evidence)

## 事项报价数据源修复（2026-11-14，已实施并部署）

本次用户确认：信任现有Runtime模型上报，不修改Runtime；报价复用`agent_runtime.execution_model`，由economy数据库维护模型／工具价目及每模型的事项报价选择。取消逐Agent／任务类型静态路由；原报价、预占、结算及成本快照不变。完整字段、调用链、迁移和回归见[事项报价修复详设](task-quote-database-design-20261114.md)。本详设取代文钱包中同范围的静态路由／启动价目规则。API `43feb23d914c2316dd6d7aa460e4a8599f4d67e4`（1.1.53-SNAPSHOT）已按用户授权迁移并安装；验收范围及限制见详设§13。开源JAR只含通用默认配置，私有部署配置与真实seed不进Git。

## 唯一专项合同与责任

当前业务细则由[内测文钱包与成本账](beta-wen-billing.md)维护：统一WEN/整数文、报价/预占/验收/取消、人民币成本与未知用量分别处理；不保留SILVER请求/读取兼容，不恢复旧充值/提现/分账/逐token设计。身份、业务权限、资金事务、幂等与恢复保护保留。

技能定义/安装/岗位权限归技能与岗位责任层，economy只负责对应交易/资金事实；见[技能与经济职责分离](../juyiting-skill-execution/skill-economy-responsibility-separation.md)。统一执行与边界遵循[根规则](../../AGENTS.md)和[开发约束](../architecture-convergence/development-principles.md)。

### 108好汉差异化模型的相邻合同（2026-11-12）

[固定模型分配及托管价草案](../juyiting-agent-model-governance/hero-model-assignments.md)保留108角色分配及500文锚点。2026-11-13已撤回硬编码API候选，尚未接入生效配置；不改变当前费用、旧租约或Runtime模型。后续复用既有价格配置与套餐快照，缺口见该文第7节；不是生产改价授权。

## 导航与历史

[主spec](spec.md) · [设计](design.md) · [组件改动](tasks.md) · [验收](acceptance.md) · [权威专项合同](beta-wen-billing.md)

被取代的旧主文档保留为[原字节快照](history/2026-11-10-documentation/spec.md.original)，相对引用按原文件位置解释。v0冻结合同、schema/fixture、integration pin和原receipt不改写；旧结果不升级为新业务通过。

## 旧只读预览承接

旧经济预览不再单列现行专题：只读查询/试算不得产生订单、资金、安装或托管副作用；未知金额/读取失败不能显示免费或零余额，权益不冒充已安装。新金额与报价统一按WEN专项合同，不读取/兼容SILVER。原要求及旧候选结果见[历史来源](../economy-readonly-preview-v1-7/spec.md)，不把旧预览结果升级为真实收费验收。
