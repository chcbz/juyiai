# 兵工坊多工具与真实改稿验收 · 2026-12-18

任务 ARMFIN-1218，Owner codex-armfinish。原型 `web/prototypes/juyiting/armory.html?many=1&flow=live`，规格 `web/prototypes/juyiting/specs/prototype-spec.md`。已有未提交原型上增量迭代，不作为生产包来源。产品代码 Web develop `a9884bd9747ec7957729440c1fc24aaedb220b18`。

## 使用与边界

- 超过 5 个工具或还有后页时显示吸顶搜索和状态筛选。名称、简介忽略大小写；待完善指想法，未发布指尚未上线的成品，已发布含凭码访问，有改动指已发布且草稿不同。搜索与状态取交集。新建保存后回到列表首部，编辑、确认时锁定筛选；密议回读新版不覆盖编辑中的内容。
- 复用本人 `/agent/my-tools` 每页 50 条摘要；默认最多显示 20 项，查看更多逐批追加。只在当前结果不足时继续按原游标串行读取，已读摘要复用，单页失败可重试。未读完不当成全部数量；极少命中或无结果时仍可能读完整个作者目录，不是服务端全文索引。无跨端存储、全量正文预取或新数据表。
- 功能优化、预览、发布保留，基本信息、分享、下架等进入更多；想法保留密议完善和编辑。支持配置的工具将定时办理角色移入高级设置，默认不改变原角色、启用确认、发布或费用规则。角色配置不是定时计划。

## 发布及定向验证

- 从线上 1.16.183 `69cb6eb70870ac6cbc7c1e214c35e4b7fa8cf5d1` 固定 Web 1.16.184 `b0aa5dbcee60c359e31648663f46e30669ea1ec0` / `99f72decd7b0893c09450999e315c6460bb2e7d8`。仅变更 HallArmory、对应测试和版本。SSH 批次 `cyf-armfinish1218-w1` 177.71 秒含回传，438 通过、0 失败、2 pending；包 SHA256 `f745d201588a79863bed73fb3ed4eedfa54361c00edb27b5760f6c7b027efc4d`。LOCAL 安装检查前代及备份，39 文件变化、275 在线验证、632 现场摘要一致。未发布后端或 Runtime。
- 目录 global-regression-cases.json SHA256 `3c1ee097892e56e7c4e270aebd74a46dbba4c4fab46c97d167e0db4b2f6f952e`，取 JYT-TALK-02 草稿隔离相关断言和兵工坊专项，不算整项或 FULL。原型 Chromium 390/1440；候选及在线 Chromium 1440/390 串行检验草稿输入保留、普通密议、带稿优化和收起恢复。第二次加载用 105 条模拟摘要检验 20 项首屏、三页命中、状态交叉、空态、更多、清空恢复、无横向溢出。首次夹具缺协议版本与请求 ID 被客户端拒绝，改用正确响应外壳后通过。上线每个宽度核对 46 次资源响应，非 105 个线上真实工具，非微信真机。
- 多样例原型独立存储，末页样例 104 点击预览在 390/1440 复验可达。当前应用小目录（不超过 5 项且无后页）不显示筛选栏。

## 真实好汉制作、改稿、发布和清理

- 15:25:32 至 15:31:30，生产授权测试身份，独立新建纯本地计数器想法 v1。仅放行本人同一工具、目标好汉和明确需求的两次普通密议发送。由「密议完善」制作 v2，回列表「功能优化」对同一工具增加清零按钮成为 v3；同话头同好汉两个请求均 FINAL_PERSISTED，各有最终消息、对应执行 RESULT_COMMITTED，均无 task_id。每轮读回作者草稿，未自动发布。密议历史和正常计费审计保留。
- 草稿预览点击加一两次再清零，输出 0 → 1 → 2 → 0。仅一次确认凭码发布，v4 published=true、listed=false。匿名读取公开工具与已核验草稿三文件一致，实际访问凭码地址重复点击测试通过。下架后 v5，公开读取 404；删除测试工具后作者草稿 404、数据库本工具 0 行。首轮预览脚本未进入第二层沙箱，诊断确认按钮位于内层后修正；公开页首次整页比对被动态 SEO 差异阻断，第二次查明另有无脚本兜底正文，核对这些差异及 noindex、脚本和资源摘要后通过，未重复发送、发布或更改生产校验规则。
- 本工具订单 0。全站同期工具数 26 → 26、钱包交易 671 → 671、积分记录 6016 → 6016、计划 1 → 1；事项 646 → 647、收费记录 579 → 580、工具订单 269 → 270，不能宣称全站无变化。按两笔测试请求、执行和工具码核对，无绑定事项或订单。两笔模型用量证据 PENDING_USAGE、金额 NULL，不能推断免费或已结算。API HEALTH=UP、ARTIFACT_ATTESTATION=MATCH；收尾 Web/API/Runtime 绑定与回归目录摘要复核一致。
- 临时证据 `/home/isp/tasks/cyf-armfinish1218/` 下 `web.log`、`w1/{result,transport}.json`、`live/{pins,stage.log,pre-fixture1.log,prepass.log,install.log,post.log,postpins,make.log,publish*.log,clean*.log,before,after}`，按主机任务策略退役，不作为永久链接。

## 16:49 搜索栏吸顶与自动续载 · ARMSCROLL-1218

- Owner codex-armscroll，Web develop `dbcacb7185cc545103ad5826ba4a93c7b5c5360c`。基于生产 1.16.184 定向发布 1.16.185 `68c2b9235fa8ca46d6f59ea36b9ac5b1270c2b47` tree `69be44ed5c0b20c94256e0e58e62442895df00ae`。SSH 批次 `cyf-armscroll1218-w1` 构建至回传 187.445 秒，439 通过、2 pending、0 失败，非 FULL。包 SHA256 `6174676ae723f845a033113940a7b351a334d10a820a24e8001fdb7a915ff039`，安装器线上核验 275 文件，安装目录 632 文件摘要匹配。API 健康 UP、制品 MATCH，API/Runtime 和回归目录摘要未变。
- 1440、390 串行浏览器复现旧版吸顶空隙 16px、近底仍 20 条。预验及上线复验空隙 0、无横向溢出，真实测试账号 20 → 26 自动追加。另用浏览器模拟 105 条摘要：距底 200px 不加载，进入 120px 范围后按 40/60/80/100/105 逐批显示，3 页无重复，末页停止；搜索、状态筛选、清空回顶通过。只读验证，不发送密议、不修改工具。
- 临时证据 `/home/isp/tasks/cyf-armscroll1218/` 下 `web.log`、`w1/{result,transport}.json`、`live/{pins,baseline.log,stage.log,prepass.log,install.log,post.log,postpins}`，按任务策略退役。
