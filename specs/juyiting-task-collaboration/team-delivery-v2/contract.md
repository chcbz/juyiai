# 交互与执行合同｜提议版本 team-2

[设计](design.md)中的 S 由服务端认证与任务还原；P/G 表示 planId/generation。下文是拟议增量，不是对线上能力的声明。[结构定义](plan.schema.json)仅覆盖 `plan` 对象，**不是**整套 HTTP 验证器。G0 必须补齐可供三仓共同运行的请求、响应、摘要与错误金样。

## 1. 用户端

新接口位于 `/agent/tasks/{taskId}`，沿用项目认证与 JsonResult，仅发单人可调用团队用户接口，提供者账号不继承发单人权限。UTF-8 JSON，字段默认必填，拒绝重复键、额外字段、隐式转换、null；可选用缺省。业务 ID 沿原约束且最长 100 字符、非空无控制符；局部键按 schema。版本、时间戳毫秒、文用规范无符号十进制字符串，最大有符号 long，不得多余前导零；总价与行报价正数，服务费可以为零。摘要为 64 位小写十六进制 SHA-256。除下表正式成果读取外，新团队操作成功响应 data 均含 `schema:"team-2",taskId,serverTimeMs`，新 POST 还含 `operationId,state:"COMMITTED"`（动作入库，非已执行），私有响应 no-store。

| 方法与路径 | 请求正文 | 业务返回 |
|---|---|---|
| POST `/team/previews` | `taskVersion,requirementRevision,goals[],sources[],mode,replacementPolicy`；可选 `template,preferences[]`。goals 是登记的交付种类集合，sources 是 `{slot,fileId,version,sha256}`，preferences 为 `{slot,agentId}`，slot 对应模板职责 | `available,reasons[],candidates[]`，可用才给 `planId,planDigest,plan,quoteId,pricing,totalWen,expiresAtMs,taskVersion,requirementRevision,assignments[]`。不签约、不启动。重选时重新预览，不用旧选择默签 |
| POST `/team/confirmations` | `taskVersion,requirementRevision,planId,planDigest,quoteId,assignments[]` | `planId,generation,taskVersion,controlVersion,holdState:HELD`。逐项比对原方案全体指派和目标，核价与资格；不允许传入自建图、总价或新文件 |
| GET `/team/operations/request` | 无正文。头 `Team-Operation: PREVIEW/CONFIRM/CONTROL/ANSWER/MANDATE/REVOKE/MANDATE_PREVIEW/SWAP_PREVIEW/SWAP_CONFIRM` 之一及原 `Idempotency-Key` | 在当前读权限内返回原回执；查不到不是确定未提交。候选/文件已失权则隐藏敏感载荷并返回 `PLAN_STALE`，不可恢复旧权 |
| GET `/team` | 无正文 | 成交后 `planId,plan,planDigest,generation,taskVersion,controlVersion,eventVersion,status,paused,mode,pricing,allocationRevision,assignmentRevision,replacementPolicy,totalWen,holdState,nodes[],allowedActions[]`；按情况附 `question,deliveryRef,blockedReason`。持有状态为 HELD/CAPTURED/RELEASED |
| GET `/team/deliveries/{deliveryId}/results` | `Team-Protocol: team-2`，无查询串、无正文 | 只读 `schema:"team-2",taskId,deliveryId,items:[{artifactId,artifactVersion:"1",contentHash,purpose,text}]`。仅当前正式 RESULT，每件 UTF-8 ≤32768 字节；不含清单、过程稿、路径和历史。提交待验或已验收才可读，下载不触发签约、验收或扣款 |
| POST `/team/controls` | `planId,generation,controlVersion,action`，PAUSE_NEW/RESUME/DISABLE_REPLACEMENT 不收其他字段；RECOVER_FAILED 另收 `targetNodeIds[]` | `generation,controlVersion`。仅所有失败项均已核清、无不明/在途、独立支线已完、预算有余时才允许恢复 |
| POST `/team/answers` | `planId,generation,controlVersion,questionId,basisDigest,choices[]`，每个待决字段恰一项 `{fieldId,optionId}` | `generation,controlVersion,decisionId`。待定只能用于允许省略的字段；需补新资料超出原许可时人工处理或取消 |

`assignments[]` 为 `{slot,agentId}`，与 plan.participants 的同名字段投影完全一致。`candidates[]` 为 `{agentId,name,ownedByMe,slots[],available,reasonCodes[]}`。更多候选从已有 `GET /agent/tasks/{taskId}/assignee-candidates?afterAgentId=…&pageSize=50` 授权分页（首屏省略游标），非地图、个人名册或全站用户搜索。按偏好重验。可用预览和成交快照另含 `participantsView[]`，每项 `{slot,agentId,name,ownedByMe,inputLabels[],handoffs[]}`，handoffs 项 `{fromNodeId,port,toNodeId}`，向发单人说明获准的转交；不返回提供者账号、内部绑定或接单策略明细。`nodes[]` 为 `{nodeId,workItemId,status}`，可附 `waitReason,adoptedVersion,reusedFromGeneration`。`question={questionId,basisDigest,fields:[{fieldId,label,options:[{optionId,label}]}],affectedNodeIds[]}`，一次至多一张活动卡，依据固定后出题。`deliveryRef={deliveryId,deliveryVersion,batchSha256}`。`allowedActions` 按权限与状态给 PAUSE_NEW、RESUME、DISABLE_REPLACEMENT、PREVIEW_REPLACEMENT、CONFIRM_REPLACEMENT、RECOVER_FAILED、ANSWER、REVISE、ACCEPT、CANCEL 的子集，非授权凭证。PREVIEW_REPLACEMENT 仅对已初始化、未暂停、因 FAILED 受阻、无待答及交付且供给未关闭的团队展示。预览不保证可以换人，仍按当前权限、策略和容量复核。TEAM_LIMIT 不给替补预览，取消独立判断。

例如对[推广样例](fixtures/campaign.json)确认；ID、摘要均为示意，不可用作金样：

```json
{"taskVersion":"7","requirementRevision":"3","planId":"p1","planDigest":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","quoteId":"q1","assignments":[{"slot":"copy","agentId":"u1"},{"slot":"story","agentId":"u2"}]}
```

**接单资格**。`ownedByMe` 为服务端布尔展示值，不能回传作为授权。公开图和确认指派仍只认 slot 与 agentId；`bindingSetDigest` 覆盖按 slot 排序的 E、接单策略版本、角色、材料和输出授权。自有与外部使用同一确认入口，跨用户无需第二次逐单邀请，确认仅消费现有接单许可。预览后任一成员关闭接单、换绑或版本变化返回 409 PLAN_STALE；不泄漏隐藏身份，不产生部分授权和预占。已签后的授权语义见[工程详设 §1.1](design.md)。

**隔离复核补充**。已有提供者本人 `GET/PUT /agent/{agentId}/external-service-policy` 与 `GET …/request` 不属于发单人团队接口，无 `Team-Protocol`，沿用 `Idempotency-Key` 与十进制 `expectedRevision`。非零固定分区只有在隔离灰度、给定任务且独立配置 `cyf.team.grey-policy-agent-ids` 精确匹配时才允许现有管理路径。无通配符、无请求参数授权；控制器再核同一目标、JWT 分区、客户端与实际所有者。隔离灰度中，新选入的外部好汉还须在该清单内，保证提供者本人可以关闭接单；未配置时不为非零租户开放管理。清单按 Agent ID 而非用户筛选，不限定组合关系，不要求发单人拥有好汉，不限制自有好汉自用。移出清单或关闭接新单不等于撤回在办授权；解绑则须重新判权。

**本人确认接单条件（仅隔离版）**。团队岗位不是外单开关。平台测试目录 `cyf.team.supply.approvals` 指定当前所有者、绑定、模板、岗位、有效期、价格与费率版本、招募资格和能力期限等；提供者只能同意或撤销，不能指定收款人、改价或自授能力。显示权限与 HTTP 权限分开；只有开发环境显式 `VITE_TEAM_SUPPLY_ENABLED=true` 才显示，服务端要求非生产 grey、双隔离、精确分区、任务和 Agent 名单以及 `cyf.team.supply.enabled=true`。提供者用本人 JWT，不带 `Team-Protocol`、无 query，仍用既有 JSON 信封。

- `GET /agent/{agentId}/team-supply` → `{agentId,items[]}`，`GET …/{approvalId}` 查当前条款。单项含 `agentId,approvalId,approvalDigest,template,slot,feeRevision,grossWen,feeBps,feeWen,netWen,validUntilMs,capabilityUntilMs,canRecruit,qualityScore,queueDepth,revision,accepted,withdrawOnly`，不返回提供者账号或绑定。旧同意与新条款可能同 ID，以摘要区分；已下架的旧同意可仅撤销。列表以本人当前有效绑定为准；同一人重新邀请同号 Agent 后，旧绑定的审批不展示、不继承。目录回退到旧绑定时，当前绑定的有效同意仍可按原摘要撤销，没有则返回空列表。金额、时间和版本是十进制字符串，费率为整数基点。
- 本人查账复用同一列表 GET，仅请求一次 `Team-Supply-View: recent-earnings` 选择只读摘要，不作身份或授权依据。省略时仍为原列表；未知、重复或在条款、查原、写操作上传此头均 400。列表和摘要均无 `Idempotency-Key`。沿用供给名单、本人认证和当前绑定，非本人或解绑 404，响应 `private, no-store`。不查当前岗位条款，不要求仍接新单。
- 摘要 `data={agentId,recentEarnings:[{postedAt,status,net:{amountMinor,currency}}]}`，当前好汉最多 5 笔，按入账毫秒及分录顺序倒序；`postedAt` 为安全整数毫秒，`status=POSTED`，`currency=WEN`，正整数十进制串 `amountMinor` 一单位一文。只读摘要，不返回分页游标、账户、付款人、同伴或任务。空数组才表示暂无记录；旧服务返回岗位列表、拒绝或格式异常都不得展示为空或已到账。见[跨端核验](verification.md#join-api203)。
- `PUT …/{approvalId}` 的 data 严格 `{approvalDigest,expectedRevision,accepted}`，`GET …/{approvalId}/request` 查原；同一 `Idempotency-Key`（16–100 个英数字、下划线或连字符）。回执 `{agentId,approvalId,approvalDigest,revision,accepted}` 只记录当次决定，不能当当前状态。刷新须另读列表。丢响应先查原；404 不等于未提交，条款、绑定与版本一致时才允许用户用原键原载荷续办。
- 在同一事务锁身份、核绑定、执行声明与资格，登记能力、追加不可变报价及回执。版本按同一分区、Agent、模板、岗位延续，不继承旧所有者的同意。撤销不要求仍能收款，阻断所有旧报价的新签；重开不复活旧预览。撤销不撤已有订单，普通调价不改已冻结报价。替换时按在途分配版本和摘要，只对变化岗重报，未变化岗原报价、金额与收款账户保持一致；变价只能另签，不挪用原预占。

- 灰度关闭 `cyf.team.supply.enabled` 后，供给管理与新单入口均不可用，旧预览不能用来确认；已签订单继续按原授权查询、收尾。单独撤销再开通后，旧预览按键重放与查原均拒绝（409），即使新价格相同。委托招募按锁下当前报价从授权集合内筛选；有人撤销时仍可使用原本允许的同岗人选，不能借此动用未授权替补。

**可执行性**。议事在线不代表可执行。预览与签约均按槽验证当前团队协议、已登记的安装及主机路由、绑定和对应模板执行开关。执行时仍要重验主体、资料、额度、代际及两份租约；候选阶段的就绪判定不是执行许可。隔离适配器只验证已发布的测试能力，不能为没有可信能力发布和计量的真实好汉签发凭证。

**一致性**。方案摘要由服务端对 `{schema,scopeRef,taskVersion,requirementRevision,requirementDigest,plan,bindingSetDigest,policyRevision,mode,authorityDigest}` 规范编码后计算，scopeRef 为受域不透明值，计划不含自身摘要、报价、临时句柄、展示名。报价另绑定该摘要、付款主体、币种、总额、各行分配摘要、有效期和费率版本，避免循环。预览不中止其他端的有效报价；变更需求/目录使旧报价失效；有效期内按所确认的那一份报价成交。集合去重并按稳定键升序（slot、nodeId、生产节点+port、port、字段 ID），时间轴等语义序列不重排；对象键按 UTF-8 字节序，字符串不做 Unicode 归一化，拒绝孤立代理项，除双引号、反斜杠及控制字符不转义，前二者用短转义、控制字符用小写 `\u00xx`，无空白，整数十进制。文件按原始字节。Java、JS 金样逐字节一致才冻结。

**预览有效性**。可用的 `PREVIEW` 回执仅限当前任务版、需求版和有效期。查原和同键同内容重放都须复核；版本不符或报价过期返回 409 `PLAN_STALE`，不能确认旧价。已签约的 `CONFIRM` 回执不因报价过期消失。查不到、连接失败均不等于签约失败，不得重发或另行扣款。

`MANDATE_PREVIEW` 同样只在当时的任务版、需求版和授权截止前有效。查原或同键同内容重放发现过时，或旧预览内部记录缺少任一版次证明，返回 409 `PLAN_STALE`，由用户按当前条件重新预览。版本证明只存服务端，不增加请求或响应字段。已经提交的 `MANDATE` 授权回执仍可查，不据此推断当前可招募。

`GET /team` 的 `allowedActions` 由服务端给出。满足原失败处理条件时，只有新单和派发开关允许、灰度供给未关闭且当前累计换人次数小于有效的平台上限才给 `PREVIEW_REPLACEMENT`。关闭自动替补不等于禁止本人重新预览。此提示不授予换人权；提交时重新校验。停新、达限或上限配置无效不阻断读取、取消及原有的失败恢复判定。

`SWAP_PREVIEW` 的查原和同键同内容重放，在任务根锁下按提议时的原计划、代际、控制版、指派版核对当前仍为 HELD 的团队，并核报价截止、资料与参与者绑定；缺少原团队版次证明、过期或已切换返回 409 `PLAN_STALE`。不因普通进度事件更新即失效。版本证明不下发，查原不重报价、不执行变更，已提交的 `SWAP_CONFIRM` 回执仍可查询。

**并发**。新增 POST 用 `Idempotency-Key`（16–100 可见 ASCII，无空格）；同 S+主体+动作+键同规范负载重放，先核人类读权再查原，异载荷 409 KEY_REUSED。并发首写同根串行，事务内再次查原；未知时保留受域意图，查原或同键同内容，不换键不转单人。`taskVersion` 守签约等根事实；`controlVersion` 在初始化完成、暂停/恢复、问题生成/裁决、切代、提交、终态和可控条件变化时提升；`eventVersion` 在任一可见变化时递增，普通兄弟进度不用作操作前置条件。问题、退改还需校验具体来源。400 TEAM_INVALID；404 TEAM_NOT_FOUND 合并无权限/不存在；409 PLAN_STALE、DECISION_STALE、TEAM_CAPABILITY_REQUIRED、NOT_ELIGIBLE、HOLD_UNAVAILABLE；429 TEAM_LIMIT；503 TEAM_UNAVAILABLE，网络故障和不能证明回滚一律按未知处理。

**成果核对**。锁定原任务，按租户、客户端、发单人和付款主体验权；限定 `reviewing/HELD` 或 `completed/CAPTURED`。重查当代计划与分配、最新提交、工作项、会话来源、清单顺序和逐件字节。验收将审核行从版本 1 推进到 2，不改签提交指针或成品。无权或旧批次不返回内容，证据不一致整批拒绝。验收弹窗另核对冻结批次 RESULT 的一一对应关系及正文 SHA-256，失败禁验；只允许原批整体验收。团队验收查原用原键 GET `/delivery-review-operations/request`，已有 operationId 则 GET `/delivery-review-operations/{operationId}` 且不再附幂等键。两者均须协商头。

**沿用**。取消仍走 `POST /cancel`，原状态幂等。验收沿用 `GET /delivery-review-context`、`POST /delivery-review-operations`、原查原及版本校验。仅新版议事动作 `TEAM_REVISION_V1` 携 `deliveryRef,planId,generation,controlVersion,targetNodeIds[],instruction`，按原消息键查原；非空不重复目标集合限当前图，说明 1–500 码点、不可扩大目标或读域。需把修改指令按授权拆分，不能安全拆分则拒绝。普通聊天不自动执行；旧写入口、无具体动作的选版不能替代上述路径。

### 1.1 组队、预授权及替换增量

`team-2` 是新提议的外层用户协议，`plan-1` 图及原生 v6 不变。未协商到新协议不能签新团队，原单人及历史已签单沿原版读取。直接预览 `mode=MANUAL|RECOMMENDED`；手选必须在 preferences 指定完整槽位。`replacementPolicy={enabled,lockedSlots[],alternates[],maxChanges,expiresAtMs}`；alternates 为 `{slot,agentId}` 集合，未启用时名单为空、次数为 0；次数与人数用安全小整数。服务端按冻结身份、输出及材料转交关系重建读域，预览回显替补名单、材料与授权上限，禁止浏览器上送身份、费率或付款主体。`authorityDigest` 覆盖此次锁人、替补、候选绑定、读域及招募授权（无委托时取空授权），在确认时由 planDigest 绑定，修改必须重新预览。

**委托与推荐解耦（隔离 Web）**。用户选定主责、各协办可选名单、替补、预算与截止时间后，页面从获准名单中为每个岗位选一个不同且非替补的好汉，以 `MANUAL` 预览核实费率。此调用会保存预览及操作记录，不是纯查询；不调用确认、不绑定实际阵容、不派单、不预占。费率版本须与 `options` 和授权预览相同，缺价、失效或不一致时停止。`mandate-previews` 仍传完整授权名单与替补策略，返回名单与二者合并的集合逐岗比对，不允许缺失、重复、扩员。用户另行确认的仅为该范围的一次授权。`ACTIVE` 回执不证明此刻尚未签约，按最新快照显示预占及撤回操作。

`pricing={feeRevision,feeBps,totalFeeWen,lines[]}`，每行 `{slot,agentId,offerId,grossWen,feeWen,netWen}`，按 slot 排序。feeBps 为整数；金额为文字符串，总价取外层 totalWen。新旧分配版、原预占和实际受益账户映射仅服务端写入。验收上下文团队扩展绑定 `planId,assignmentRevision,allocationRevision,allocationDigest` 至对应 deliveryRef，旧上下文与旧版请求都不能验收新批次。

| 路径（相对事项） | 输入 | 输出及边界 |
|---|---|---|
| POST `/team/mandates` | `taskVersion,requirementRevision,templateIds[],goals[],sources[],leadId,allowedCandidates[],maxMembers,maxTotalWen,expiresAtMs,feeRevision,replacementPolicy,scopeDigest` | `mandateId,mandateVersion,status:ACTIVE,expiresAtMs`。候选按 `{template,slot,agentId}` 指定。scopeDigest 来自下行授权预览；越界不存。只记录一次性授权，不预占 |
| POST `/team/mandate-previews` | 同上去掉 scopeDigest，查原动作 `MANDATE_PREVIEW` | `scopeDigest,policyRevision,feeRevision,candidateViews[],maxTotalWen,maxMembers,expiresAtMs`；候选视图为 participantsView 条目加 template，展示所选条件下所有可能转交边和接收人。明确主责只能是给定 leadId；集合按 template、slot、agentId 排序。无资格候选拒绝 |
| GET `/team/mandates/{mandateId}`；POST `/team/mandates/{mandateId}/revocations` | GET 无正文；撤回含 `mandateVersion` | `mandateId,mandateVersion,status`，已消费附 `planId,operationId` 指向 T1；撤回先赢不得消费，后到显示已签约。只读不恢复权限 |
| POST `/team/replacement-previews` | `planId,generation,controlVersion,assignmentRevision,targets[]`，targets 为 `{slot,agentId}` | `changeId,changeDigest,expiresAtMs,participantsView[],pricing,totalWen,disposition`；先拒绝不可转授的材料、越权访问和不合格候选，再判已有贡献冲突为 MANUAL_REVIEW；变价或新增职责、输入、目标为 NEW_ORDER_REQUIRED；同价同职责仅增加既有材料的合法接收者可为 CONFIRMABLE，须显示 `accessChanges[]` 每项 `{slot,agentId,refId,version,action:READ/RECEIVE}`，其余无授权变化的同价方案返回空数组。对比旧新方案，未同意不得授权读取 |
| POST `/team/replacement-confirmations` | `planId,generation,controlVersion,assignmentRevision,changeId,changeDigest` | 只接受 CONFIRMABLE；返回 `planId,generation,controlVersion,assignmentRevision,allocationRevision`。changeDigest 必须覆盖具体候选、accessChanges 全集和转交差异；只接受发单人对该清单的显式确认，重验可转授权限后与新计划、授权版和回执同事务生效，旧替补授权不得随新读域扩大。自动换人走同一领域事务但由服务端核已有授权，不冒用用户 HTTP |

新增 POST 沿用幂等键及作用域，依次对应 MANDATE、MANDATE_PREVIEW、REVOKE、SWAP_PREVIEW、SWAP_CONFIRM。`changeDigest` 绑定前版、受影响槽位、原持有、旧新分配摘要、新方案与材料边、截止和替补授权版。自动动作键分别为 S+mandateId+版本、S+指派版+失败集摘要+授权版；同动作重放先查原。主责按冻结策略通过内部 `ProposeTeam(mandateId,mandateVersion,template,assignments[])` 提案，调用主体绑定 E，非公开接口；不收金额与用户身份。授权、暂停、关闭替换、签约和换人互斥更新各自版本；换人增加 assignmentRevision、allocationRevision、generation 和 controlVersion，并发旧版本拒绝。409 MANDATE_STALE、BUDGET_EXCEEDED、REPLACEMENT_BLOCKED、ALLOCATION_STALE 分别提示重新授权、核对预算、查阻塞、刷新验收。仅新委托超出授权金额时提示调低报价。已签约后的退改、原人恢复和换人确认按操作区分：原生通道未就绪或计量不可用为 `NOT_ELIGIBLE`；单次、事项或当日执行额度确实超限才为 `BUDGET_EXCEEDED`，不表示用户余额或报价不足。两类明确拒绝均不切代、不改预占；结果不明仍只查原。详见[策略及资金合同](team-policy.md)。

## 2. 原生执行｜按能力启用，不改 v6 闭合对象

已有 `/internal/agent/executions/commands` 的查询主体须已获服务端登记的 `team-node-1` 能力且绑定当前指派。只有协商成功的命令外层携团队目的与上下文引用，**旧消费者在列表阶段即过滤**；不支持扩展外层则阻断上线，不能将团队伪装为普通 v6。隔离版在已认证的 `GET /internal/agent/executions/commands` 上带 `Team-Protocol: team-node-1` 和唯一 `Team-Templates` 头。仅接受 `notice:1` 或 `notice:1 campaign:1 campaign-trio:1` 两种精确值（单空格）。缺失、重复或不识别时清除该会话声明、返回空队列；普通 v6 和其他路径不带模板头。回环离线端须先以同一隔离执行器、空输入验证就绪，再声明模板；同会话可复用至多一个续期间隔，复用通过或失败结果时均不延后原复检时间。探测异步结束后、发送发现请求前以当前会话仍有效的就绪为准，过期或已撤回均不带模板头。发现返回后若已过期或撤回，不新建领取标记或请求租约，恢复后重新发现；已记录的未决回执仍可独立查原。每次新执行器启动只在空输入就绪握手阶段复用探测的 5 秒时限，不传给业务操作；握手后首次申请租约前复核就绪，过期或已撤回时不申请租约，保留已有领取标记交给服务端恢复。启动握手失败在一个续期窗口内保持未就绪。断开或执行隔离失败时作废，探测失败以无模板头的协商 GET 撤回，不用普通 v6 代替。探测输入目录空间或配额耗尽按未就绪处理；执行期间耗尽则触发重新发现并在本续期窗口保留未就绪，不清除领取标记、推断未执行或自动重放。声明是临时发现信息，服务端最多保留 4096 条，有效期 5 分钟。声明绑定本次连接，使用相同凭据重新连接也须重新声明；支持团队的端每 120 秒通过发现请求续期（满槽仍可续），普通事件模式不因此轮询。收件箱按冻结模板过滤后再限量。预览、新签、派发及消费前都要支持目标模板，不能因声明消失而要求重发已消费的调用。声明不能代替授权、能力发布、计量凭证或可信执行证明。

团队调用尚未消费时，当前连接必须继续声明目标模板才能续租、取上下文、列输入或取件。读取文件前与向执行端返回字节前均核验；中途撤回不登记已送达，恢复声明也不能代替送达。无模板不阻止在原授权内报失败或查原；已消费的调用仍可按原绑定、租约和授权完成收尾，不派第二次。见[撤回与封存复验](verification.md#join-api167)。恢复调度核对未消费的执行时，若当前会话已不再声明该模板，按撤回处理，不按一次技术失败处理。撤销原执行许可，释放已确认未调用的内部成本预留，在原指派下等待资格恢复；不释放用户订单预占，不因该撤回自动替补。见[原人恢复复验](verification.md#join-api169)。

以下路径相对 `/internal/agent/executions/{executionId}/runs/{runId}`。沿用既有执行主体认证；租约证明仅随原有受保护的 POST 载荷提交，不进 URL 或事件。禁止浏览器调用。

| 顺序 | 现有或新增动作 | 行为合同 |
|---|---|---|
| 1 | 原 POST `/lease`、`/lease/renew` | 同事务绑定/续工作项和原生租约，核同一执行、当前代、双方期号与绑定；任一失败全不续，截止取较早者。无法原子绑定须先改造，不允许先读后补 |
| 2 | 新 POST `/team/context` | 传原租约证明→`schema:team-node-1,workItemId,nodeId,actorAgentId,generation,attemptNo,workEpoch,nativeEpoch,bindingDigest,inputDigest,inputManifest[],outputPorts[],expiresAtMs`。清单 `{refId,kind,version,sha256,byteLength}`，只返回当前所需引用；原 `/inputs` 和 `/inputs/{inputRef}/content` 按同一白名单验权 |
| 3 | 新 POST `/team/admission` | 证明及 `bindingDigest,inputDigest,mountedRefs[],workEpoch,nativeEpoch`→ `admissionId,limits,expiresAtMs`。服务端比对完整挂载清单与受信物化证明，再做设计 T2 的最终检查和预算预留。**每 execution 仅许一次受控调用**，limits 限输入、输出、时限与成本。调用网关持久去重，消费许可前再验授权与截止；暂停和取消与消费争同根，已预留未消费可证明未调用才释放。消费后未明则查原，不复发 |
| 4 | 原 `/outputs/{outputId}/content`、`/result-commits/{manifestId}` | 固定字节上传，版本化团队证据作为约定输出文件，不改旧 manifest 结构。服务端验证 admission、双租约、输入、产物和证据，在确认收件前持久封存。原生结果成功**只代表 STAGED**，团队采纳/提交另走 T3/T4；原生终止不能清掉工作项封存依据 |
| 5 | 新 POST `/team/receipt` | 原执行认证与 `bindingDigest,workEpoch,nativeEpoch` 查原，返回 `disposition:RESERVED/STARTED/RECONCILING/STAGED/ADOPTED/SUBMITTED/REJECTED/LATE` 和已有 `receiptId`，无内容、无新许可；失权后仅服务端对账。原 `/failure` 也不能自行判定未花费 |

`bindingDigest` 绑定 [授权元组](design.md) 与两期号、输入摘要、允许动作和硬截止；可续租时刻不改变摘要。一次性写操作按完整执行域+动作+两期号收件，原生多文件另含输出 ID，心跳按原序号；异载荷冲突隔离，过期 409 STALE_EXECUTION。禁用团队的旧 resume 重新调用及任意 effects；模型实耗由受信计量通路按调用 ID 独立对账。仅能本地记一次、不能在调用网关阻止二次实际请求时，不开放付费验证。

**受限输入增量**。`/team/context` 同时返回 `retained[]` 与本执行 `decisionDigest`。保留条目 `{port,deliveryId,refId,version,sha256,byteLength}` 与 `inputManifest` 的 RETAINED 引用逐一相符；仅获准 FINAL 可读，其他项返回空集合。`outputPorts` 为本次执行须生成的端口，与保留端口互斥、并集等于节点所有输出；服务端 T4 合并、逐件核验及固定引用。字段裁决以 DECISION 类型引用挂载，只含本节点获准的 `{fieldId,value,sourceRefIds[]}` 投影，引用不得越出允许的派生资料；`decisionDigest` 只覆盖该投影的规范数组。保留件和裁决均纳入绑定与输入摘要。`affectedNodeIds` 是阻塞计算输入，不是读取许可。

**证据文件**：`{admissionId,bindingDigest,inputDigest,usedRefs[],decisionDigest,outputs[],fieldMap[]}`；每个输出 `{port,outputId,sha256,byteLength}`，集合与本次 outputPorts 相同；逐版对齐输入清单，最终必须覆盖全部上游。无获准投影取规范空数组摘要。`fieldMap` 每条 `{fieldId,sourceRefIds[],decision:KEEP/REPLACE/OMIT,reason}`；不得缺关键事实的去向。每件及证据各 ≤32768 字节，UTF-8。通知事实卡每份至多 32 条 `{fieldId,value,kind:BASE/CONFIRMED/ADDITION/TENTATIVE,refId,startByte,endByte}`，值至多 256 码点，偏移为可解码的半开字节区间。推广稿正文及分镜按端口验；分镜为 `{startMs,endMs,visual,caption}` 序列，整数毫秒从 0 连续正长至 30000。正文与依据分开存；禁止在事件或日志中转发内容。

### 2.1 隔离执行的恢复与计量边界

- **接新单与处理存量分开**。已注册 Cron 不等于可派单。新签要求当前分区的共享队列处于本进程持有期，同一 client 的 `agent.team-dispatch` 在本持有期内最近 30 秒确实完成并提交过共享工作，并有有效集群游标。备用节点、定向队列、其他客户端和其他处理器不能替代。`cyf.team.recovery-cron` 默认 `0/2 * * * * *`，只支持秒位 `*`、`0/N` 或 `*/N`（N=1–5）且其余五位均为 `*`。可写事务对该游标做共享锁当前读，直到提交才放行取消；只读探测不持此锁。冷启动先处理存量，首个已提交轮次后才可处理招募。临时失联按剩余期限的一半退避，限定 1–30 秒且不晚于过期时间；不换授权、价格、名单或幂等键。
- **恢复不等于重放**。租约被重新领取后，旧令牌不得续约、确认或重排。封存在两条截止前且证据仍有效的结果，恢复时即使已过期也只能按原执行补采纳，不得据此重新获取执行权限。停新、停派都不能关闭存量恢复所需的 `cyf.team.recovery-enabled`。
- **封存不是计量回单**。隔离 Spring 默认使用零成本模拟；测试可在服务端选择需要内部回单的模式，预留时同事务在 `economy_team_meter_required` 冻结，重试或重启不切换。重放 `economy-team-v2.sql` 只为匹配完整业务域、已有合法回单并已按同一正数结清的旧记录补标记，不能把旧的未知成本或模拟执行推断为真实计量。未消费且可证实时撤销；已消费未知仍保留原 UTC 日预留。`staged()` 不给需回单的执行结零，先到的回单也不阻塞合法封存。`TeamMeterReconciliation` 仅为内部事务接口，不接受浏览器或 Runtime 报价。按任务和执行归属、唯一调用、凭据摘要及正数实耗核销，完全相同可重查；冲突拒绝，超额熔断。迟到回单不得复活任务或修改用户文与岗位收益。测试摘要不构成可信来源，未接入真实计量方，不允许付费执行。

## 3. 状态刷新

首取、重入、恢复联网、操作结果不明、断档或结构不识别时查询权威快照；利用现有 `GET /agent/tasks/{taskId}/events` 和 Last-Event-ID 传授权变更提示，不向旧严格 reducer 注入新枚举。若新增协商投影，只发 `{eventId,eventVersion,taskId,planId,generation,kind,occurredAtMs}`，可附 `nodeId,reasonCode`；kind 为 CONFIRMED、READY、STARTED、ADOPTED、QUESTION、ANSWERED、CONTROL、BLOCKED、REBASED、REPLACED、SUBMITTED、CLOSED。订阅游标与投影版本分开；先建流缓存再读快照，丢旧版、越代重取、合并刷新。断流退避重连并标示陈旧，允许手动刷新，不固定间隔扫全量。切身份销毁订阅和缓存。任务恢复独立于客户端。
