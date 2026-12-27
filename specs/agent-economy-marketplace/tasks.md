# L1 组件改动

[业务规格](spec.md#closure) · [验收范围](acceptance.md#closure-evidence)

| 组件 | 相对本轮 develop 基线的改动 |
|---|---|
| Runtime | `skill-install-manager.mjs` 对激活和重新启用逐层创建 `0700` 目录，拒绝不安全链接，排他写入并在切换前后校验。新增 `umask 0002` 回归；更新 V6 回执、TLS 及议事丢响应测试。 |
| API | `UsageCostServiceMySqlTest` 精确校验 13 张账本与采集表，不接受钱包或事项生命周期表；`HostingRentRenewalMySqlTest` 按调度目标判断回调。未改生产计费逻辑或数据库结构。 |
| Web | 复用已有界面，未修改源码。 |

历史任务与旧合同按[主规格](spec.md)区分；生产迁移、实际收费、解绑及跨用户交接仍需单独授权和恢复措施。
