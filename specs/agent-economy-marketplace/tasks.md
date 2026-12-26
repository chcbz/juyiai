# 文钱包实施与接续

<a id="closure"></a>
## 经济交易、技能与租约交付清单（2026-12-26）

从用户确认既有金额开始核对；不改推荐、估价、定价组或需求澄清。下表按业务结果列出验收条件，不用旧勾选项、代码存在或历史部署代替当前候选通过。验证结果见[交付记录](delivery-status.md#closure-evidence)。

| 项目 | 必须观察到的结果 | 合同与测试入口 |
|---|---|---|
| 钱包与活动 | 同一资格重复领取只有一笔；可用、预占及整数文流水一致，余额不足不写半笔交易 | [资金验收](acceptance.md)、`EconomyWalletHttpMySqlTest` |
| 事项结算 | 确认承办与预占原子提交；返工不加扣；验收与取消互斥且重放不再过账，异常全部回滚 | `AgentTaskBillingMySqlTransactionTest`、[全局资金用例](../juyiting-unified-experience/global-regression.md#cases-econ) |
| 技能交易 | 安装、升级按原订单预占；可信应用结果扣一次；明确未生效且终止才退；可重试或结果未知不误退，不重复执行 | [管理合同](../juyiting-skill-execution/management-contract.md)、`SkillManagementTransactionTest`、`skill-install-manager.test.mjs` |
| 租费与收尾 | 两种部署的首期、续租分离；未就绪不扣；欠费满15天按正式交付状态验收或取消，主动移除不得套用自动结算 | [租约调度](../task-scheduling/acceptance.md)、`HostingRentRenewalMySqlTest` |
| 归属隔离 | 托管旧执行停止、证据送达、私有清理后才交接；公共技能保留不继承私有授权；自部署复用主服务而非旧主体；旧回执不转给新用户 | [接入验收](../runtime-self-host-onboarding/acceptance.md)、`HostingRentFinishingHandlerTest` |
| 成本账 | 用量按原身份持久化，业务回执与成本回执独立，迟到/重试不重复；未知不补零，人民币成本不改文钱包 | [成本规则](beta-wen-billing.md)、`UsageCostServiceMySqlTest`、`native-usage-receipts.test.mjs` |

## 接续规则（2026-11-10）

1. 按专项合同及实际handoff核对已集成/已安装/未实现的具体切片，固定源码、Owner和授权。
2. 只实现真实未完成且已授权范围；资金事务/幂等/权限/恢复与相关回归不能省。不得照旧ISSUE_SILVER、分账或历史逐token任务重开开发。
3. 迁移/托管/移除/跨用户交接需实际授权和固定恢复措施；文档收口不授权生产写。
4. 使用现有本地工具及单次计时规则；源码、测试、制品、安装与业务验收分别取证，不从旧任务勾选或历史Run推定今天完成。

## 唯一专项合同与责任

当前业务细则由[内测文钱包与成本账](beta-wen-billing.md)维护：统一WEN/整数文、报价/预占/验收/取消、人民币成本与未知用量分别处理；不保留SILVER请求/读取兼容，不恢复旧充值/提现/分账/逐token设计。身份、业务权限、资金事务、幂等与恢复保护保留。

技能定义/安装/岗位权限归技能与岗位责任层，economy只负责对应交易/资金事实；见[技能与经济职责分离](../juyiting-skill-execution/skill-economy-responsibility-separation.md)。统一执行与边界遵循[根规则](../../AGENTS.md)和[开发约束](../architecture-convergence/development-principles.md)。

**状态边界：** 专项合同中的设计、已授权迁移、源码、安装和验收按各节原日期/精确候选区分；2026-11-10文档导航整理不把未落地的移除/跨Owner交接或新操作标成已上线，不重放旧任务，也不新增生产资金迁移授权。

## 导航与历史

[主spec](spec.md) · [设计](design.md) · [实施](tasks.md) · [验收](acceptance.md) · [权威专项合同](beta-wen-billing.md)

被取代的旧主文档保留为[原字节快照](history/2026-11-10-documentation/tasks.md.original)，相对引用按原文件位置解释。v0冻结合同、schema/fixture、integration pin和原receipt不改写；旧结果不升级为新业务通过。
