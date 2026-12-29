# T22 · 工作接口冻结 1（非发布）

以当前目录 contract.md + team-policy.md + api/docs/interface-standard.md 1.4 为准。独立源根 `/home/chc/wsps/cyf-team22/src`，工作包的具体范围按 parallel-plan.yaml，以相对各组件根计算，草案旧模型全部由用户改为 gpt-6.3-astra high。子任务不操作编排台账、他人文件或进程，不用生产、真实钱包或付费执行，不自行启动 Gradle/重构建；所有 Gradle 由主控串行。为降低风险，G0 按依赖分拆验证，环境与接口验证可和独立原型、Runtime 受控开发并行，域内前置红测限各自写者；未验不接主链、不放开开关。只做隔离测试，禁止声称生产可用。

* team-2 协商头 `Team-Protocol: team-2`，所有新有体 JSON 走 JsonRequest(protocolVersion:1,requestId,data) / JsonResult；成功 E0。goals 为 FINAL 交付端口名排序集合：notice:1=[basis,notice]，campaign:1=[shots,social]，campaign-trio:1=[faq,shots,social]。slots、nodes、sources 以 fixtures/*.json 为准，业务 long/bytes 均为十进制字符串（plan 内部按 schema，byteLength 为整数）。直接预览总返回 replacementPolicy、pricing.feeRevision（可用时），委托按 options.feeRevision 核对费率：从授权内选不同且非替补的人选做 MANUAL 试算取 feeBps，绝不确认试算；授权预览仍提交完整名单。确认只用 assignments。错误以 code 为准，未知先查原；不能靠页面传入身份。新增无副作用 GET /agent/tasks/{taskId}/team/options（仅发单人，有协议头），data={schema,taskId,serverTimeMs,taskVersion,requirementRevision,templates:[{template,goals,slots,sourceSlots}],files:[{fileId,version,sha256,name}],feeRevision,maxMembers,activePlan:boolean}，可选 activeMandateId。未配置、不可用或旧版按无团队入口处理，已签必须能查。文件由合法任务快照提供。由 CORE 和 WEB 处理。
* TeamBilling 在 API 8d7e4916f 的 economy-api，CORE 仅调用；实现、报价来源、预算闸归 MONEY。服务默认停新，隔离验证显式开启，费率无默认值。所有变更同物理事务。CORE 独占 Agent 域接口和主表 DDL，先写红测及可编译的 T1/读模型 + 后继可用接口，给后续 DISPATCH、NATIVE、SWAP、CHAT、CLOSE 复用。主控串行合并后再开依赖包。缺少提供者明确不可用，禁止以空成功替代。
* Runtime 命令协商 `Team-Protocol: team-node-1`（命令 GET 也带，仍要服务端登记能力与主体）；独立命令外层对象 `{schema:"team-node-1",commandId,messageId,executionId,runId,actorAgentId}`，不改普通命令。旧 /lease 等信封字段保持。/team/context data={version,token}；/team/admission data={fence:{version,token},bindingDigest,inputDigest,mountedRefs,workEpoch,nativeEpoch}，mountedRefs 为已逐件核对的 inputManifest；限受控无付费 gateway，调用前另 POST /team/consume data={fence,admissionId,bindingDigest,workEpoch,nativeEpoch}，首次 200 data={admissionId,disposition:"STARTED"}，重复 409，未知不得再调用；/team/receipt data={bindingDigest,workEpoch,nativeEpoch}。context 增 template,kind，attemptNo 为小整数，workEpoch/nativeEpoch/generation 为正十进制字符串，outputPorts 为字符串数组。其余按 contract.md。输出仍走原生 staging/manifest，BRIDGE 负责给 NATIVE 交接完整实际 wire 样例并在隔离中跑通，不授予第三方任意 I/O。仅受信受控执行可见原始材料，不能把用户提供的内容拼到 shell 命令。

### G1 分层收敛（12-28，非并行改同一文件）

`4883a47e1` 之后由主控在 CORE 工作树一次迁移 Agent 内部引用。只有 `TeamJson`、`TeamFailure` 从 `service.impl.team.core` 迁到 `agent.team` 的引用变更可跨原包；精确文件集冻结在 `evidence/g1-imports17.json`，对旧基线逐个比对转换结果。期间相关包不开放写者。错误码、规范化及字段读取由 API 共享，短授权重试提示留在服务内部。Chat 只在自己的工作树接入；禁止分层豁免或改架构基线。调度只引用 task-api / task-core 的具名契约。候选须重过分层、定向回归及打包，不等于部署。

### P05 · 无合格组合的操作约束

普通候选的 `unavailable` 只标记单人承办状态，不据此禁用团队预览或替换人选。手选、推荐与招募试算均以本次团队预览为准：已完成的预览仍可能无组合，不能展示旧报价、授权或确认；只对明确拒绝的本次预览说明未签约和未占款。返回事项、刷新人选、调整后重新预览是不同操作。刷新从第一页重读，保留有效选择，不暗换、不自动预览；旧人选不在完整名单时按原防护阻止提交。操作结果未知或已有签约时仍查原，不用上述提示推断资金状态。

### 账号切换复验（12-29，验收 12 / 20）

`web24f` 已确认仅清理本地身份后，同一浏览器访问受保护事项会静默恢复前一位发单人。当前设备退出仍不撤销其他设备、不提高 `auth_epoch`；同时清理本浏览器登录会话是达成“下次必须重新登录”的必要条件。不把退出本设备改为全设备撤销。先修 P18 唯一原型（原有 `interaction-completion.js`），再由 WEB 沿用 `UserProfile.vue` 的忙碌和错误呈现，仅限 `api.js`、`useAccountSecuritySession.js`、必要的浏览器会话边界辅助函数及关联测试。第一轮只读审查后追加 `stores/util.js` 身份封装读写的代次校验和 `JuyiHall.vue` 初始化时退出未完成的重试指引，避免跨标签竞态与站内路由空白；不改无关存储、通用请求或路由。禁止改后端登录/灰度权限，禁止清除无关浏览器存储，旧回调不能重新写回退出的身份。失败时不宣称已成功，不继续静默换票。

### 双标签验收（12-29，验收 09 / 12 / 27）

`team28c` 中 A 验收后 B 的同批不同键晚到，409，B 查原 404。只读核对团队验收上下文：同任务、同指派、同计划和分配、已完成且当前交付已验收、交付版推进一版，按原提交版本重算完整条目摘要。相符时只允许查询本页原操作，保留原键、正文和未知状态；不把另一页成功当成本操作回执，不能凭 404、409 或网络错误清除记录。仅调整 `team-delivery.js` 原型和规格、`useHallDeliveryReview.js`、批次核对、`JuyiHall.vue` 恢复提示与相应测试。单人流程、后端和租户准入不改。

### 灰度文件预览复验（JYT-DELIVERY-08）

`full29pdfe` 在资料页可见返回键正常，但桌面和触屏翻页后焦点掉到 BODY，Esc 无效。先更新 P10 三页原型，再修复共用 PDF 预览的局部焦点、重复触发及读取占位，在百宝箱及选材的滚动容器含 PDF 时预留滚动条空间，验证资料页经典滚动条有无两侧。继续由宿主处理返回，不增加窗口级快捷键、延迟夺焦、代理读文件或对单一文件特判。仅隔离环境验证，不动建单、登录或租户准入。

### 灰度读取恢复（JYT-ENTRY-02 / TASK-08 / DELIVERY-08）

针对 full30supb：先按唯一原型 P01/P02/P10 验证桌面、窄屏、横屏。HallOverview 在归档未读完或拒绝后返回时重取概览，保留身份失效清空；BountyPanel 按列表、计数失败范围提示重试，不直出技术异常；PersonalWorkspace 按详情和选版核对结果恢复嵌入式预览，不回写引用、不重复上传。覆盖迟到响应、读取失败和恢复；不修改网关、租户、权限或共享环境。

复核补充：归档来源不阻塞下一次概览读取；翻页与计数重试分开。未知追加只核对原写入，核对成功与直接成功共用收尾；追加期间手选的旧版若已翻出首屏，禁止冒用最新版，允许加载历史后恢复。仅复用现有写意图、分页与预览能力。
