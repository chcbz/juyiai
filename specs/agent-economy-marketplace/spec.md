# 内测文钱包与成本账

现行入口核对：2026-11-10。本专题负责真实资金与成本事实，不再以内文混列已被取代的SILVER实施方案。

[非推荐与报价交付清单](tasks.md#closure) · [分版本证据](delivery-status.md#closure-evidence)

## 目标与非目标

让用户明确事项报价、可用/预占/结算与取消结果，并让真实Provider成本可追溯；模型报价与实际成本不混算。保存需求/推荐不自动成为承办或资金授权。具体单位、金额、状态、错误与迁移合同只在专项维护，不在本页重复另一套数值规则。


### 事项报价数据源修复（2026-11-14，已实施并部署）

本次用户确认：信任现有Runtime模型上报，不修改Runtime；报价复用`agent_runtime.execution_model`，由economy数据库维护模型／工具价目及每模型的事项报价选择。取消逐Agent／任务类型静态路由；原报价、预占、结算及成本快照不变。完整字段、调用链、迁移和回归见[事项报价修复详设](task-quote-database-design-20261114.md)。本详设取代文钱包中同范围的静态路由／启动价目规则。API `43feb23d914c2316dd6d7aa460e4a8599f4d67e4`（1.1.53-SNAPSHOT）已按用户授权迁移并安装；验收范围及限制见详设§13。开源JAR只含通用默认配置，私有部署配置与真实seed不进Git。

## 唯一专项合同与责任

当前业务细则由[内测文钱包与成本账](beta-wen-billing.md)维护：统一WEN/整数文、报价/预占/验收/取消、人民币成本与未知用量分别处理；不保留SILVER请求/读取兼容，不恢复旧充值/提现/分账/逐token设计。身份、业务权限、资金事务、幂等与恢复保护保留。

技能定义/安装/岗位权限归技能与岗位责任层，economy只负责对应交易/资金事实；见[技能与经济职责分离](../juyiting-skill-execution/skill-economy-responsibility-separation.md)。统一执行与边界遵循[根规则](../../AGENTS.md)和[开发约束](../architecture-convergence/development-principles.md)。

**状态边界：** 专项合同中的设计、已授权迁移、源码、安装和验收按各节原日期/精确候选区分；2026-11-10文档导航整理不把未落地的移除/跨Owner交接或新操作标成已上线，不重放旧任务，也不新增生产资金迁移授权。

### 108好汉差异化模型的相邻合同（2026-11-12）

[固定模型分配及托管价草案](../juyiting-agent-model-governance/hero-model-assignments.md)保留108角色分配及500文锚点。2026-11-13已撤回硬编码API候选，尚未接入生效配置；不改变当前费用、旧租约或Runtime模型。后续复用既有价格配置与套餐快照，缺口见该文第7节；不是生产改价授权。

## 导航与历史

[主spec](spec.md) · [设计](design.md) · [实施](tasks.md) · [验收](acceptance.md) · [权威专项合同](beta-wen-billing.md)

被取代的旧主文档保留为[原字节快照](history/2026-11-10-documentation/spec.md.original)，相对引用按原文件位置解释。v0冻结合同、schema/fixture、integration pin和原receipt不改写；旧结果不升级为新业务通过。

## 旧只读预览承接

旧经济预览不再单列现行专题：只读查询/试算不得产生订单、资金、安装或托管副作用；未知金额/读取失败不能显示免费或零余额，权益不冒充已安装。新金额与报价统一按WEN专项合同，不读取/兼容SILVER。原要求及旧候选结果见[历史来源](../economy-readonly-preview-v1-7/spec.md)，不把旧预览结果升级为真实收费验收。
