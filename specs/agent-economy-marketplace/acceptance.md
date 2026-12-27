# 经济交易、技能市场与托管收费验收

[六项业务判据和测试入口](spec.md#closure) · [组件改动](tasks.md) · [计费合同](beta-wen-billing.md)

<a id="closure-evidence"></a>
## L1 隔离验收（2026-12-27）

受测集成提交 `1f8fcfdb`：Runtime `a73d047`、API `4970daace`、Web `2a0f571d`。以下统计按复测后通过的用例去重，推荐、报价算法和供应商账单核销不计入。

| 范围 | 结果与验证方法 |
|---|---|
| API | 205 项。钱包与成本 31、租约与技能接口 133、事项与续租换主 23、技能交易与成本投影 14、跨端用量 4。MySQL 联测覆盖并发、回滚、迟到回执、欠费边界和交接。 |
| Runtime | 351 项。安装及协议 125、库存 6、回执与存储 36、计量 43、托管隔离 141。重启不重复下载，换主不继承私有授权。 |
| Web | 206 项；另用 Chromium 在 1440、390、320 三种宽度执行 30 组检查，使用实际组件、模拟 HTTP 和身份。 |

原生计量在断网 ARM64 KVM 内使用 Node 22.22.0、Codex CLI 0.167.0 与本地 TLS 服务，设置 `CYF_NATIVE_EXECUTION_ISOLATION_PROBE=1` 和 `CYF_CODEX_BIN` 运行 `metered-request-capture.test.mjs`，43 项全过，含此前跳过的 12 项。另运行 `hosting-lifecycle.test.mjs` 的 `private socket trusted-group`：UID 1001 / GID 1000 可通信，非信任组被拒。13 项补验已计入上表。

库存首次拒绝可组写的 CLI，改用受保护副本复测。议事用量联测曾因冷启动未到达丢响应注入点；测试端逐条确认前四份回执后，`MeteredPeerMySqlTest` 四项复测通过，生产超时未改。旧阶段记录可从集成提交 `1f8fcfdb` 的 `specs/agent-economy-marketplace/delivery-status.md` 追溯。

**发布边界：** 隔离验收不代表上线。发布前由用户确认价格、额度、时限、运营负责人及开关；真实扣款、解绑、迁移、部署与线上验收另行记录。

## 可观察范围

- WEN显示/金额语义和无SILVER兼容；报价未知不冒充免费。
- 需求保存、推荐、确认承办的资金时点正确；余额不足原子拒绝，无半成功。
- 多轮/重复点击/回执乱序下只预占、释放或结算一次；资金与事项终态一致。
- 验收/取消/失败恢复后核对账本及held，保留真实失败、重测与累计预算。
- 人民币成本的实际使用、未到达/未知回执与业务WEN分别记录。
- 托管/赠送/管理及双账号等场景须实际授权与隔离资源，未启用/未实现不得标PASS。

聚义厅长期用例统一引用[全局ECON分类及相关TASK/DELIVERY用例](../juyiting-unified-experience/global-regression.md#cases-econ)，不复制第二套状态台账。
