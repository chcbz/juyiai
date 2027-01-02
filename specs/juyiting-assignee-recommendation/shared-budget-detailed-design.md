# 事项固定报价详设：已确认范围、通用成本规格与整单基准

2026-11-28｜通用修订四稿及实施修正；**设计目标，不是实现或上线证明**。原逐链核对基线为API `5e0769c01b5d334555b661ead814f42cec679378`；后续开发候选及验证以各节和tasks为准，不把原基线当作当前HEAD。配套[4+1架构](budget-architecture-4plus1.md)、[文钱包合同](../agent-economy-marketplace/beta-wen-billing.md)、[任务登记](tasks.md)。本稿整体替代旧图片专用三稿及“用量向量平均后重价”“待定风险/服务加价”等提议；旧评审结论保留在附录A，新结论见附录B。

实施状态：用户已恢复完整开发与部署目标。D1领域契约、内部确认持久化及迁移候选`fd0e3238f5`已在指定worker通过217项定向及必要基线测试、分层与fresh JAR，包含10项原生MySQL迁移/事务/并发用例。D2领域规格候选`c37c3ea24d`在指定worker通过234项测试（含17项新规格测试），分层与fresh JAR通过；后续严格声明codec候选`0f9d9d8caa`通过242项定向及必要基线测试（含8项codec测试）。后续发布候选`039ff4a4ad`已接入原技能事务及两条API入口，指定worker286项测试通过（含10项原生MySQL发布/迁移/回滚用例），未部署。已发布规格确认消费及授权撤回候选`3d3692e577`已在指定worker通过297项测试（含真实MySQL共享锁/撤回竞争、两条撤回入口与历史确认回放），分层和fresh JAR通过，未部署。能力语义安装交付候选API `c8765269f2`通过399项测试；Web `4daa0e3f6f`为151通过/2 pending；Runtime `1ee93b1018`经保留失败后短同盘路径复验904通过/10 skipped，真实包安装及重启绑定用例通过，均未部署。后续已实现通用配置登记及普通scope报价消费者切片，见§4与§7.2.3；真实范围生产者及D2–D5完整交付仍未完成。原失败与最新测试证据见[tasks实施记录](tasks.md)，下方评审当时的暂停状态仅属历史。

<a id="confirmed-scope-fixed-price"></a>
## 0. 范围与明确决策

**2026-11-28交付边界澄清**：沿用户原决定，CLARIFY-01不是本次新增需求；本次实现/发布已确认结果的消费者，不新增表单、不从文本捏造确认。范围生产者缺失必须作为普通文本入口尚未采用新均价的明确限制，不能用这项已排除功能无限拖延消费者交付。生产无真实批准基准时保留合法1文兜底，不能宣称此时已验证估算精度。代码、迁移、实际安装及FULL状态分别见tasks最新执行记录。

- 需求澄清CLARIFY-01只登记；本轮设计其**已确认结构化结果**的消费者、内部持久化契约与报价，不开发问答、模型抽取、澄清页面。不把现有普通文本表单说成已经能产生此结果。
- 同一确认范围，在选Agent前显示各候选固定金额；确认后正常修改、重新生成、内部重试或实际成本增加不追补。全新需求另建事项，报价不判断或强制终止正常修改。
- 唯一金额算法：**同类完整任务按当前价本逐调用重价→整单成本算术均值→乘100一次向上取整为文**。不增加利润、风险加价、Agent姓名系数、私有历史权重；没有待批准的商业参数阻塞计算。
- 数据驱动的通用规格，不在报价核心写图片/文档/文本业务分支；专业元数据、资源归一化在原责任模块。可新增声明覆盖已有计量机制的新技能；真正新增计费机制须扩展对应资源计价器，不宣称任意机制零代码。
- 在线不调用生成式模型、Embedding或Runtime；批量查已登记配置及已发布统计。不新建报价服务、规则执行引擎或工作流调度器。
- 保留合法可承办候选1文故障/缺基准兜底；无范围、无权限、不可承办、数据损坏不是低价候选。旧无澄清范围入口不在本轮冒充已接入，生产现状不因文档改变。

## 1. 模块职责与真实实现差异

| 责任模块 | 现有可复用入口 | 本轮拟修改 | 不承担 |
|---|---|---|---|
| Agent需求 | `AgentTaskRequirementSnapshotService` / `AgentTaskCurrentRequirementStore` | 保存/读取确认范围及其修订，沿任务根事务 | 估价、澄清对话 |
| 技能管理 | `SkillManagementService` / 已发布技能版本 | 发布版本化业务参数与成本分桶声明，能力语义映射 | 供应商单价、钱包 |
| 资料 | 原固定版本 `InputCatalogue` / `RecommendationMaterials` | 提供带版本的类型化元数据 | 猜交付数量 |
| Runtime配置生命周期 | 原认证注册、`NativePricingProfiles` | 登记通用成本配置及实际可执行能力组合，不新增报价RPC | 用户价、准许执行 |
| Agent应用 | `IndependentTaskQuotes`、`TaskQuoteIntentService`、`RegisteredPricingProfiles` | 已确认范围与候选能力/配置关联；复核原授权与版本 | 直接读Economy私表、风险定价 |
| Economy | `GroupMeanPricing`、`GroupBudgetQuotes`、`GroupBaselinePublisher`、`TaskBillingService` | 通用键、整单均值、已签快照、预占/结算 | 读用户正文、理解需求、发布技能 |
| Web | 原候选报价列表与确认 | 展示范围摘要、金额、业务不可承办状态 | 构造1文、展示内部协议/错误码 |

原核对基线的缺口包括需求快照无scope、登记只有图片操作、旧三值成本维度和基准准入supportsImage。后续候选已实现范围持久化、通用规格/登记、成本组、能力独立读取、候选scope快照及钱包/Web切片；这些不再作为当前“尚未编码”项。当前整链缺口为真实普通范围生产者、通用策略维护/后台基准准入与完整核算发布、实际SQL/HTTP闭环、精度/容量/生产FULL。§7.2.3普通scope报价消费者已接通并通过应用端口回归，不代表真实入口已贯通。所有局部验证以tasks固定源码证据为准，不等同普通入口已切换。

## 2. 已确认范围：字段、规范化及存储

### 2.1 内部契约（不增加浏览器直接提交“已确认”的接口）

领域值对象实现在Agent core的`cn.jia.agent.requirement.ConfirmedScope`，由Agent API确认/读取契约引用；不让core依赖service或数据库。其业务Payload及嵌套WorkItem/Scalar对应下列契约：

```java
record ConfirmedScope(long requirementRevision, String requirementSha256,
    String scopeSha256, String inputSnapshotDigest, String schemaVersion,
    long confirmedAt, List<WorkItem> workItems, String acceptanceText) {}
record WorkItem(String itemId, String capabilityId, String capabilityVersion,
    Map<String,Scalar> parameters, Map<String,Scalar> deliverables,
    List<String> inputRefs, List<String> dependsOn) {}
record Scalar(ValueType type, String unit, String value) {}
enum ValueType { INTEGER, DECIMAL, BOOLEAN, ENUM, TEXT }
```

| 字段 | 类型/边界/空值 | 权威来源 |
|---|---|---|
| schemaVersion | 固定`CONFIRMED_SCOPE_V1`；未知执行语义拒绝 | 需求契约 |
| requirementRevision | Java正long，HTTP投影字符串；与当前需求修订一致 | 原需求层 |
| requirementSha256/scopeSha256/inputSnapshotDigest | 64位小写hex，必填；不得复用向量摘要 | 服务端计算/原附件目录 |
| confirmedAt | 非负Unix毫秒；服务端产生，不参加成本组键 | 需求确认事务 |
| workItems | 非空、有序；itemId非空且单范围唯一；依赖仅指向前项，不允许环 | 已确认业务范围 |
| capabilityId/version | 非空规范ID、明确版本；独立于某Agent的安装版本 | 已发布能力语义规格 |
| parameters/deliverables | 唯一键→Scalar；必填性、单位、边界由能力规格给出；缺省与显式零不同，不接受JSON null | 已确认值，不允许报价补默认 |
| inputRefs | 原目录内已授权固定版本引用，去重；可为空 | 原附件冻结目录 |
| dependsOn | 前序itemId集合，去重；只是工作关系，不是执行授权/DAG runner | 已确认范围 |
| acceptanceText | 非空UTF-8，限制沿既有需求文本约束，进入私有范围摘要但不入成本组 | 已确认交付约定 |

Scalar：INTEGER为规范有符号十进制字符串，值范围取声明；计量数量不得为负。DECIMAL按数据库`DECIMAL(65,30)`精度约束，规范化为stripTrailingZeros().toPlainString()，不保留负零，不接受NaN/Infinity。BOOLEAN仅true/false；ENUM必须是规格枚举；TEXT不作价格数值。数字单位由字段声明精确匹配（如unit/items、unit/bytes），无隐式单位换算；专业单位转换由元数据生产者负责。所采用元数据必须带fileVersion/parserVersion及内容摘要；声明采用的同版本元数据不可原地改值，纠错发布新版本并使受影响未确认范围重取，不能同一digest下改变报价事实。发布规格必须限制列表数量/字符串长度/参数范围，沿原请求体限制，不在算法中追加图片专用限制。

**两个摘要分开**：scopeSha绑定私有业务原文、参数和资料引用；成本键只编码允许的结构、桶及配置，不含原文、文件ID、事项ID、用户或Agent身份。规范编码`E`：字符串=`0x73 + uint32be(UTF8字节长) + UTF8`；数组=`0x61 + uint32be(元素数) + E(各项)`；对象=`0x6f + uint32be(字段数) + 按键UTF8字节排序逐一E(key),E(value)`；允许为空上界的规格null=`0x6e`。业务数字、布尔均先按字段类型变成规范字符串（所以字符串自身不是无类型业务值，Scalar.type必须参与）；范围对象禁止null；原需求的可选description维持原null语义，仅在requirementSha编码该字段时使用0x6e，不将null合并为空字符串。无隐式Unicode改写，无重复JSON键。workItems保留业务顺序；集合先去重排序再编码，不能随意重排任务步骤。

`scopeSha=SHA256(E({schemaVersion,workItems,acceptanceText,inputSnapshotDigest}))`，不含自身摘要、时间、确认者或taskId；task/owner通过原权限和私有quote Binding绑定。`requirementSha`的新有scope形式为`SHA256(E({schema:"SCOPED_REQUIREMENT_V1",title,description,scopeSha256}))`。组键采用同一E对§4列明的完整规范对象编码，先规范依赖槽位/路由排序，所有版本/桶边界/单位参与声明SHA。hash一致不代表授权一致。


**规范编码互操作向量（合成）**：§11第一份文本payload补`inputSnapshotDigest`为64个ASCII `0`，按上述E编码为 **477字节**，SHA-256应为`9ec99a1d7941971d207e3744f9c4f00f2915eb2c035ca69c58d004ddd56ce274`。对象字段倒序不改变结果；改变words或依赖关系必须改变摘要。该向量仅证明编码契约，不是假造生产附件摘要。

### 2.2 存储与方法（复用原需求表，不建第二套需求系统）

在`agent_task_requirement_snapshot`及`agent_task_current_requirement`增加可空列：`scope_schema VARCHAR(48)`、`scope_json JSON`、`scope_sha256 CHAR(64)`、`scope_input_sha256 CHAR(64)`、`scope_confirmed_at BIGINT`。旧行全NULL，不能回填假确认；非空五列同时存在。历史snapshot只追加、current指向当前修订，沿原tenant/client/owner/task/revision约束。 显式schema-maintenance先只读检查两个已有表的原结构及已存在scope列，再执行扩列；原表字段宽度/字符集、JSON类型或scope列约束漂移时，在新增列前失败，防止先改变一表才发现另一表不兼容。MySQL两表DDL不承诺跨表事务原子性；中断后的合法部分扩列可继续，不能把scope列物理排列不同当作内容损坏。迁移仅新增可空列，不填历史确认事实；独立SQL迁移与初始化器均须以真实MySQL验证。

拟增`AgentTaskRequirementSnapshotService.confirmScope(scope, taskId, expectedTaskVersion, confirmationId, ConfirmScopeCommand)`及`readConfirmedWithinLockedTask(scope, taskId, lockedRoot)`。Command是经原身份授权的内部需求确认结果，不新增公开绕过澄清的HTTP。原文本创建/update不产生scope。未托管且未成交时，有scope的正文/资料修改须在原任务事务内撤销当前scope，追加需求修订并推进taskVersion；未来上游重新确认后写新范围。已托管/成交后，正常追加消息、资料和返工走§10执行事实路径，不调用本撤销逻辑，不覆盖成交范围、不触发重新收费；新事项另建任务。不得借直接update绕过原资金状态保护。

确认算法（以下顺序不可交换）：

1. 校验调用身份、当前任务访问权限和请求结构，进入原任务根锁；按原tenant/client/owner/task/confirmationId查不可变确认记录。
2. 已有记录时，先校验原`task_version_at_confirmation == expectedTaskVersion`、title/description及规范化业务payload与原记录一致，并且该revision仍为current；不一致返回409。相同则返回原结果，**不与已递增的当前taskVersion再次比较、不再要求当前未付费、不写入或恢复scope**。payload按原记录的固定资料摘要比较，不读取后来资料目录来改算历史范围；已失效或被新修订替代返回409。现有权限仍须有效，幂等不能绕过鉴权。
3. 无记录时才比较当前expectedTaskVersion、检查原资金状态允许确认，再取固定资料目录并验证字段、授权及引用，计算scopeSha/requirementSha。
4. 追加不可变snapshot，以原current修订作CAS更新current为**新revision及全套范围字段**，在同一事务将taskVersion恰好加一；任一写入失败全部回滚。不能仅调用旧`currentRequirements.replace(..., title, description)`而漏掉新revision/范围字段；固定源码的`AgentTaskMutationTransactionImpl.executeWithLockedTaskRootInOwnerScope`仅锁根并执行回调，不推进版本；因此由confirmScope在本回调中通过Agent mapper/dao拟增`advanceRequirementVersionInOwnerScope`唯一推进，不修改通用锁工具。其SQL仅更新`agent_task_meta.task_version=task_version+1`及update_time，WHERE精确绑定tenant/client/owner/task和expectedTaskVersion；沿`AgentTaskMetaMapper.updateStatusByVersionInOwnerScope`的BINARY/OCTET_LENGTH域绑定条件，但不修改reward_status或起止时间，不得借状态更新方法伪造状态迁移。写入必须影响1行；Long.MAX_VALUE在写入前拒绝，幂等回放不调用此方法。

requirementSha对新有scope记录编码标题/描述/scopeSha，旧记录继续按旧摘要规则读取，不修改历史。当前`reconfirm`已有“先查幂等、后查版本和资金”的顺序，但不完整承载新范围语义，须扩展该事务实现，不能旁路直接写表。

消费者读取不到确认范围：`409 REQUIREMENT_SCOPE_REQUIRED`，前端展示“请先确认交付内容”，不显示技术细节、不签1文。本错误属于尚未接通的上游边界，不能以新错误上线破坏未迁移普通入口；通用入口集成上线须有真实生产者，见§14。

## 3. 能力与成本规格：声明驱动而非业务分支

### 3.1 发布契约

由原技能发布事务新增不可变能力语义记录`agent_capability_quote_spec(capability_id VARCHAR(128), version VARCHAR(64), spec_sha CHAR(64), spec_json JSON, status VARCHAR(16), published_at TIMESTAMP(3))`，表必须沿原技能可见域保存tenant_id/client_id，主键(tenant_id,client_id,capability_id,version)，不能把自定义能力当全局可见。技能已发布版本通过关系表`agent_skill_quote_spec_binding(tenant_id, client_id, product_version_id, capability_id, capability_version, semantic_sha)`（同序主键，沿原版本外键/状态约束）绑定；沿原发布授权和域约束，不能由注册的Runtime自行创造能力语义。发布/撤回由技能管理负责，生效绑定沿原锁和修订更新。

发布实现落点：`SkillPackagePublicationService.Publish.quoteSpecs`为有界声明列表，无声明的技能使用空列表，不回填假规格。`prepare`在原授权检查后生成不可伪造的内部Prepared声明，`commitPrepared`在原授权复核/产品锁事务中新增技能版本、规格和绑定，再推进原产品版本。相同技能版本重放必须比较完整绑定集合，不能以省略quoteSpecs删除原绑定；同capability/version语义变化返回409，须发布新语义版本。不同技能版本可以绑定同一语义规格；被撤回规格不可通过再发布恢复，历史成功回放不改变状态。数据库损坏为503而不是合法缺价格。

两个既有生产入口同时消费`quoteSpecs`数组：维护multipart metadata及原生执行`skill-product-versions`的payload。原生入口将原声明一起纳入既有intent/receipt摘要，receipt-only不得触发发布；变更分桶等字段不能重放旧成功回执。单规格边界见下节，列表最多32项、规范存储声明合计最多1MiB，重复capability/version拒绝；不创建另一套发布/审批入口。HTTP最外层仍沿原公共信封、身份与请求限制；列表限额不冒称所有旧字段已经过全请求容量验收。

新增显式迁移资源`db/agent-capability-quote-spec-v1.sql`；`CapabilityQuoteSpecSchemaInitializer`仅由schema-maintenance装配，在原可选基础技能迁移之后执行。维护连接持有原式MySQL命名迁移锁，先核两张已有表的引擎/字符集/字段/主键/必要唯一键与外键，再增建缺表；合法部分创建可以续作，不宣称MySQL两表DDL原子提交。未部署迁移不能启用新二进制写入。规格与绑定不回填历史包；已签报价引用的语义原件不得删除。

**规格读取与撤回消费落点**：`PublishedCapabilityQuoteSpecs`按capability/version去重排序、每128项读取；仅采纳本域已批准技能版本绑定的规格，复算语义SHA并校验行与内容身份。新`confirmScope`在原任务事务、原幂等重放之后采用`FOR SHARE`读取规格并验证各工作项；缺失/撤回为409，存储损坏为503，业务字段不合规格为400，均不写新确认。历史同请求回放不重新要求规格ACTIVE，不撤销已确认事实。在线报价prepare可用非锁读，未来finish仍须单独锁读复核，不能将prepare结果当授权。

撤回由`SkillPackagePublicationService.withdrawQuoteSpec`沿原`withSkillManagementAuthority`事务执行，输入仅`capabilityId/capabilityVersion`；版本不可变，无需调用方另传expectedSHA。内部锁读、验摘要并以SHA条件更新ACTIVE→WITHDRAWN；重复返回RECORDED，不删除规格或绑定，不恢复状态。维护端`PUT /agent/skill-maintenance/capability-quote-spec-withdrawal`使用统一`JsonRequest`信封，data含上述两个字符串和原`positionAuthority`；原生执行端沿既有business通路提供`capability-quote-spec-withdrawals/commit`及`/receipt`，receipt-only不变更状态。撤回成本语义不等于撤销技能执行权限。该切片验证状态见tasks，不代表完整报价或Runtime配置生产者已接通。

规格字段：`schema=CAPABILITY_QUOTE_SPEC_V1`、参数/交付字段字典、`costDimensions[]`、声明适用的资料元数据版本、`buckets[]`、`specSha`。业务字段定义与分桶均不可原地编辑，改动发布新版本。specSha对不含自身specSha字段的规范内容计算，防止自指；外层发布时间/发布者不进入语义摘要。多个技能实现同一capability/version语义时允许绑定；不能把不同输出契约强行当作同一能力。

成本维度是一张有限声明表，不是代码表达式：

| source | selector | 得到的值 |
|---|---|---|
| PARAMETER | 当前项parameters中的确切字段键 | 已确认INTEGER/DECIMAL/ENUM/BOOLEAN |
| DELIVERABLE | 当前项deliverables中的确切字段键 | 同上 |
| INPUT_COUNT | 当前项inputRefs全部或声明的精确MIME集合 | 去重文件数 |
| INPUT_SUM | 元数据字段键、单位、metadataSchemaVersion及MIME集合 | 每个获授权引用的该项数值之和；任一缺失即UNKNOWN |

不支持自由路径、SQL、正则业务判断、脚本、由技能生成token估计公式。空引用集合求和为0；有文件但字段缺失不是0。业务范围完整、能力已证实而只缺成本元数据时，返回内部`COST_INPUT_MISSING`并签1文，不能将UNKNOWN送入桶；参数/交付必填值缺失仍是无效范围，不能套此兜底。TEXT不参与数值分桶。新的尺寸/页数/时长解析器属于资料模块，结果按文件版本与解析器版本固定；报价不打开文件解析。

每个bucket对**全部已声明成本维度**给出互斥的范围/枚举集合：数值闭开区间`[lo,hi)`，hi=null表示无穷上界，lo/hi与维度同单位；枚举集合不得相交，布尔按true/false。发布时拒绝任何多维交集非空的桶对。恰好一个命中才可用，零命中为分布外，多命中是损坏规格而非挑第一个。没有自动近邻桶、跨技能或省略维度匹配。

### 3.2前置：声明解析与资源边界

技能责任层`CapabilityQuoteSpecJson`负责发布请求及私有存储的同一声明解析；不让领域对象直接依赖Web/Jackson。发布授权仍由原技能管理事务承担，解析成功不代表发布或需求确认成功。

单规格UTF-8 JSON最多256KiB，字段最多128、成本维度最多32、桶最多128、每枚举/MIME集合最多128项；最大JSON深度12、单字符串4096字符。其依据是限制解析内存和发布时桶对交集检查：至多8128对×32维，不允许未经限制的O(B²K)输入进入领域构造。这是本轮通用声明的有界容量，不是性能达标证明；不能用于限制图片数量等特定业务值。总发布请求及多规格列表仍须在原接口边界整体限额，未接入前不能声称端到端有界。

严格拒绝重复JSON键、尾随JSON、未知语义字段、重复枚举项、隐式数字/布尔转换及非法Unicode。数值边界仍是十进制字符串；required为JSON boolean、maxLength为int。可选lo/hi等空值沿领域语义；values/mimeTypes可省略为空集合，但显式null不代表空数组。存储读取必须复算specSha；输入错误为`CAPABILITY_QUOTE_SPEC_INVALID`，存储损坏为`CAPABILITY_QUOTE_SPEC_CORRUPT`，均不回显用户内容；后续HTTP适配按原400/503规则映射，不以1文遮盖损坏。原件摘要若需保存须与语义specSha区分，不要求JSON对象字节序一致。

### 3.2 一个声明实例（价格、桶仅作验证fixture）

```json
{"schema":"CAPABILITY_QUOTE_SPEC_V1","capabilityId":"text.summary","version":"1",
 "fields":{"deliverables.words":{"type":"INTEGER","unit":"unit/words","required":true,"min":"1","max":"10000"}},
 "costDimensions":[{"key":"size","source":"DELIVERABLE","selector":"words","type":"INTEGER","unit":"unit/words"}],
 "buckets":[{"id":"short","ranges":{"size":{"lo":"1","hi":"1001"}}},
            {"id":"long","ranges":{"size":{"lo":"1001","hi":"10001"}}}]}
```

这不是全文含一个词就映射text.summary的规则；capability由已确认范围给出。图片/文档只需用同一声明结构定义交付数量、输入字节等维度，无图片开关。fixture桶不是已验证生产桶，部署不能自动发布为生产价格策略。

### 3.3 固定文件版本的基础元数据投影（2026-11-28开发候选）

已核实原资料`selectedVersionsBatch`返回真实`VersionView.byteLength/sha256/version`；原执行准入`AuthorizedInput`同样携带固定版本的byteLength/contentHash。不必请求Runtime、解析文件或新增存储字段。`PersonalWorkspaceInputMetadata.fixedVersion(fileId,version,mimeType,contentSha256,byteLength)`在Agent service提供单一纯投影，原资料模块继续负责权限、存储事实和固定版本读取；报价与基准准入只使用各自已授权观察，不直接读资料私表。

投影为`InputMetadata(reference=fileId+"@"+version,fileVersion,mimeType,contentSha256,metadataSchemaVersion="WORKSPACE_FILE_FACTS_V1",parserVersion="STORED_FILE_VERSION_V1",values={byteLength:Scalar(INTEGER,"unit/bytes",规范十进制值)})`。这里parserVersion沿现有字段表示生产者语义，明确是存储事实投影版本，不声称执行了文档或媒体解析。byteLength来自不可变上传版本，允许真实0及long上界，负数是存储事实损坏，不补零；领域原构造负责正版本、MIME和内容摘要校验。专业页数/时长/字符数仍不存在，不能据MIME、文件名或大小推导。

`RecommendationMaterials.quoteMetadata`与`ScopedBenchmarkEnrollment.observe`使用同一投影。同引用冲突继续分别作为报价过期/基准不准入，不能选择一个较小值；引用去重后由原`INPUT_SUM`实现求和，不新增业务类型分支。技能声明需明确selector=`byteLength`、unit=`unit/bytes`及上述metadataSchemaVersion；旧未知解析schema或缺少专业字段仍返回COST_INPUT_MISSING，不把新存储事实冒充另一种解析语义。规格语义变更必须新版本，不能改已有发布原件以便命中桶。

固定候选API `66ec9754320da63b4c4bcf15967d9b049d074c25`已接两处真实消费者，补充普通配置/分组、零与极值/损坏、相同引用一致性回归。远端验证批次`cyf-rb-1123-storage-metadata-api-01`原XML436项通过，0失败/错误/跳过；分层、fresh JAR、sourceUnchanged及传输摘要已核验，含回传247.465秒，未部署；专业元数据生产和普通已确认范围上游仍未完成。

## 4. 候选成本配置、能力组合与分组

### 4.1 登记结构

将`NativePricingProfiles`的活动登记协议替换为`COST_PROFILES_V1`；不新增旧客户端双轨，也不强制普通执行停止。未升级主体缺成本登记只影响新报价实算，旧价/资金保持可读。

Runtime每个测量profile为：`profileId, revision, measurementSha, scopePattern, selectionPriority, executionStrategyVersion, contextPolicyId/version, toolPolicyVersion, capturePolicyVersion, routeRefs[]`；解析后的`CostProfile`只在后端产生，不接收Runtime提供的计费channel/tier。scopePattern是**有序能力槽位**列表：slot序号、capability/version、前序依赖slot、实际已安装skillKey/skillVersion/packageSha/installId映射；非空slots精确覆盖全部workItems，无重复、无漏项。先筛选scopePattern精确匹配且安装/能力绑定有效的profile，再在匹配集合内选selectionPriority最小者；登记时优先级必须唯一，selectionPriority为非负int；只在不同报价条件下用户选择候选，不把“所有计划都试算取最低价”当执行计划。

私有安装配置读取复用`native-skill-config.mjs::resolvePreparedNativeSkillConfiguration(entries, subjectConfig)`；entries须来自当前session fence下的已安装descriptor，subjectConfig沿原文件权限/scope校验读取。真实执行的`resolveNativeSkillConfiguration`在原命令安装/包授权检查后使用同一投影，配置摘要、网络及搜索语义不另实现一份。提前测量不构造executionId/假命令；投影包含私有配置，仅在Runtime内部使用，不可直接发入成本报告。

Runtime报告来自当前真实启用执行适配器和安装配置，不能仅凭装了两个技能就声明支持其组合；Agent按原认证安装fence验证所有包和已发布规格、存入现有`agent_runtime.pricing_profiles_json`及代次字段。`RegisteredPricingProfiles.read`仍批量读取和复核hash/安装/绑定；配置更改提升revision。scopePattern是现有执行能力的描述，不创建执行权限，也不生成工作流。

routeRefs字段为真实测量引用：`kind,component,namespace,modelOrTool,normalizationBasis`。后端批量解析为TOKEN/UNIT/有合同ZERO；计费合同/上下文策略按语义版本匹配，未知归一化依据不采纳为完整配置。临时掉线不是自动撤回配置，安装失效/技能撤回才更新生效绑定。

**能力映射的真实生产与交付**：技能管理在原`SkillManagementService.describe`读取已批准productVersion绑定的规格，经`PublishedCapabilityQuoteSpecs.bindingsForVersion`复算语义SHA、检查行身份与状态后，将非空`quoteSpecBindings=[{capabilityId,capabilityVersion,specSha}]`放入原`PackageRef` target。绑定最多32项；没有声明或全部已撤回的技能省略该字段，仍可沿原技能执行权限安装，不制造报价能力。字段不放用户可编辑说明或价格文案，不改包字节及packageSha。

该target沿原报价、授权、安装PREPARE/ACTIVATE、不可变授权原件和command/prepared摘要传递；Runtime `SkillInstallManager`保存原target，向已安装descriptor提供独立副本，`SkillRegistry.preparedInstruction`所返回的原descriptor可供后续真实配置测量使用。变更binding会改变既有命令摘要，不接受篡改重放。成本语义撤回不删除历史安装原件；后端登记及新签价仍需按当前已发布规格状态和实际安装事实复核，旧target不是永久报价许可。旧已安装记录没有绑定时不推测、不靠技能名补映射，须沿真实安装/升级生命周期取得新原件。

API/Runtime活动管理schema仅增加PackageRef的有界可选字段；Web严格解析同一字段但不渲染技术内容。原跨端冻结schema/examples/behavior及来源锁保持原字节；活动schema与冻结schema的差异由测试精确限定为该字段与定义，不伪改历史摘要。

### 4.1.1 测量、解析对象与登记wire（代码级契约）

Agent core `MeasuredCostProfile`负责不可变槽位、完整范围匹配及Runtime测量身份；`CostProfileReport`负责单会话报告顺序。`CostProfile`为**后端解析结果**，包含原measurement及完整`Route(reference, CostPricingRoute pricing)`列表，不要求UNIT或ZERO填写token专属字段。`CostProfileReportJson`位于Agent service/security，只解析测量报告，不让core依赖Web/数据库或Economy API。实际认证登记与生产者切换状态以tasks为准，不能把codec通过当作上线。

根wire为`schema=COST_PROFILES_V1, sequence, sha256, profiles[]`；sequence为正long规范字符串。profile字段见§4.1，其中revision为正long字符串，selectionPriority为非负int字符串；传输摘要字段为`measurementSha`，不接受Runtime提交configSha、计费channel/tier或resolved routes。尚未上线的旧草稿wire整体替换，不增加客户端双轨。

slot、dependsOn序号为非负int字符串；slot从0连续递增，dependsOn去重排序且只指向前项。每槽位携带`capabilityId/capabilityVersion/specSha/skillKey/skillVersion/packageSha/installId`。contextPolicyVersion及toolPolicyVersion为真实测量语义的64位小写SHA，不接受任意标签代替配置；executionStrategyVersion及capturePolicyVersion最多64字符。routeRefs按kind/component/namespace/modelOrTool/normalizationBasis逐字段UTF8排序，重复完整引用拒绝。编码成功不证明真实来源、能力、安装授权或计量覆盖。

摘要分层：

- `measurementSha=SHA256(E(measurement.canonical()))`：绑定完整profile，包括安装映射，排除自身摘要。
- `measurementSemanticSha`：绑定执行/上下文/工具/采集语义、实际技能包内容及routeRefs，排除profileId/revision/priority/installId。仅表示测量语义，不冒充已解析成本配置。
- `CostProfile.configSemanticSha`：编码`{measurement: compatibleMeasurement, routes:[{reference,pricing}]}`，纳入后端真实映射语义。改渠道/档位会改变该摘要，Runtime测量摘要可保持不变。
- `CostProfile.configSha`：编码`{measurement: 完整测量canonical, routes:[{reference,pricing}]}`，用于私有配置追溯。具体采用的映射revision/sha作为prepare pin独立保留并在finish复核，不把发布代次混进公共成本分组。
- scopeShape仍独立绑定能力/规格SHA/有序槽位及依赖，不包含用户itemId。report.sha256编码`{schema,profiles:[含measurementSha的规范测量]}`，不含sequence；同配置重报不伪装配置变化。

`CostProfile`要求路线集合精确覆盖measurement.routeRefs，不能少一项、重复一项或添加未测量引用；TOKEN必须匹配normalizationBasis。排序复用测量引用顺序，不依赖SQL返回顺序。它不授予执行权限，也不构成实际供应商账单证明。

资源界限不变：UTF8报告最多1MiB、32 profiles、每profile128槽位/128引用、JSON深度12、单字符串4096；profile ID和优先级在同报告分别唯一。拒绝重复键、未知语义字段、强转、超界数字、非法Unicode、尾随JSON及摘要不一致。当前跨端合成fixture为API `src/test/resources/cost-profile-report.json`和Runtime `test/fixtures/cost-profile-report.json`，相同原字节SHA为`3419557500d09cf52e7b0ea8e3c1811b06e389baff612c981e36353ed3d60acb`；规范报告编码1042字节，measurementSha=`bb6aff8ed243ccf9e146640c6a10f37138af8c82f1014c1c7cdb24b255c2f220`，report.sha256=`729eff1e98d5f9fdbf2a0249d8b81a676da8a4936fefe47b1d718750b8fb6068`。原解析路由草稿向量保留在历史实施记录，不作为新wire证据。

Runtime `cost-profile-report.mjs`沿原模块路径，costProfileReport仅接受内部测量引用，costProfileReporter仅在测量报告变化时推进序列；非法输入不推进，空数组明确撤回。此模块仍须由真实适配器生产者调用，不能把fixture导入生产。

**批量解析消费者**：Agent service `ResolvedCostProfiles.prepare(domain, measurements)`按完整测量及引用去重排序，一次委托Economy `CostRouteBindings.read(..., false)`，由原store按128项分批SQL读取。缺任一引用的测量不生成完整CostProfile，但不撤销承办能力；只有完整解析的profile所采用映射进入Prepared。原始数据/摘要校验归Economy，损坏直接传播，不在Agent重复实现或转成缺数据。

`recheck(domain, prepared)`在原quote finish事务里只对已采用引用有序锁读，比较完整Binding修订/摘要/route；撤回或改版返回原`TaskQuoteIntentService.Stale`。完全兜底未采用映射，无需锁读；准备后新映射出现不追改已准备的1文。Prepared构造仅由prepare负责，私有绑定domain，不接收客户端pin；配置对象的公共语义不含owner，域隔离仍由原权限与store负责。此服务已接Economy port，普通scope报价调用见§7.2.3；真实上游和采集消费者仍须成套接入。

精确选择仍先筛完整scopePattern再取最小priority，不把两个单项profile拼成组合，也不取未执行计划的最低价。

**本节实现验证边界（2026-11-28）**：API修正后候选`2e462a5cbaf02ffeadca614f9adae77f3562e5f9`189项测试通过、无跳过，分层/fresh JAR通过；Runtime `c214e11811d5f32936d611c5e634cfb1eac5a6cd`969通过/10跳过、无失败。首轮API测试夹具失败保留并归因。批量resolver为mock port测试，原映射存储/事务仍真实MySQL验证；跨端fixture与真实包collate测试不是注册端到端证明。真实生产者、认证登记、普通报价与采集整链尚未切换、未部署，详见tasks。

### 4.1.1a 整单议事/原生配置的独立绑定（2026-11-29实现中）

**修正同构配置假设**：整单可以包含议事与原生执行两个异构来源；不能要求每个成员的真实配置SHA都等于完整整单SHA，也不能移除配置比较或忽略议事成本。

- `MeasuredCostProfile.discussion`为可选`CostConfigurationObservation`，其六字段与原生配置同型，但独立测量。已声明时采集策略为`TASK_DISCUSSION_TEXT_V1`，资源只允许一个`MODEL_RESPONSE/INFERENCE`；该策略已接候选适配器，尚未部署，不是现行生产CHAT已经完整采集的声明。原生`configuration()`不变，`compatibleMeasurement()`增加discussion且仍包含原生skillPackages；整个声明SHA和兼容组SHA均绑定议事配置。无该字段只表示没有证明议事覆盖，不能把真实议事当零成本。
- `allRouteRefs()`是两阶段资源引用的去重并集，上界128；同一资源两阶段共享价本映射，不共享/合并使用量。`ResolvedCostProfiles`一次批量解析并集，缺任一映射不生成完整profile；finish仍只按采用的映射锁读复核。`GroupStudyPolicy.scopedRoutes`对整单参考价本执行同样的并集完整性判断。
- `ConfirmedSampleEvidence.ScopedCapture.source`仅由后端原始来源适配器赋予`NATIVE`或`DISCUSSION`，不得接收Runtime自报类型作为授权。NATIVE实测SHA与整单measurement去掉discussion之后的规范值比较（保留真实技能包）；DISCUSSION与独立discussion规范值比较。实际配置从原始准入及采集证据读取，不反向复制报价配置。
- `ConfirmedSampleEvidenceReader.measureScopedReviewed`继续按封账成员总数、来源修订、COMPLETE、资金/审核/完成事实读取所有成员；必须存在原生执行成员，声明议事时还必须存在独立议事成员。任一来源缺失、未知或配置不符，整单不可用于均值，返回空操作集合，不保留局部低估结果。不能用相同SHA的原生成员冒充议事。
- JS/Java使用同一`cost-profile-discussion-report.json`合成互操作向量；涵盖原生配置不变、整单配置变化、严格字段、128并集边界、共享映射、缺失/撤回映射及异构/缺阶段/冒用整体SHA负例。向量和单元测试不是生产用量或准确性证据。

**已验证候选实现（未部署）**：API `bb4f60cd4a`沿原grant确定目标，通过Agent API `NativePricingProfiles.discussionAtAssignment`读取注册中唯一一致的独立议事配置；在原snapshot私有facts冻结`discussionCostConfiguration`，不写用户消息。Chat实现`TaskDiscussionCaptureOrigin`，复核原SENT派发、成员准入、请求摘要/上下文/授权身份，Agent只消费API端口；`NativeCaptureProjection`和`DiscussionScopedSampleCapture`用原件核验独立配置及完整闭合，不从当前价本或注册回填实际用量。维护CLI复用同一原始来源适配，未创建后台worker。`cyf-rb-1123-discussion-origin-api-03`273实际测试0失败，132.143秒；前两批分别因维护图依赖遗漏、G1通配导入失败，修正后通过，原失败保留。

Runtime `df83855`的`discussionCostConfiguration`读取实际CLI/策略代码/上下文配置/模型/工具/网络测量；注册与实际启动共用测量函数，实际PLAN不复制后端期望字段。文本隔离egress完整闭合才允许`TASK_DISCUSSION_TEXT_V1`，未知来源保留不可用。`cyf-rb-1123-cost-config-runtime-06`1010通过、10跳过、0失败，210.089秒。private配置字段不发给模型。这仍不是生产真实成本基准。

**生命周期接线修正（后续候选待验证）**：移除无用`text-bootstrap-capture-enabled`开关；Runtime仅在online且独立成本测量存在时发布原`SINGLE_BOUNTY_CHAT_TEXT_BOOTSTRAP_V1`能力，后端必须同时有原注册的唯一实际议事配置才登记capture。缺政策仍登记真实未计量成员，不能伪造完整覆盖；重放保留原准入。仍只支持无附件首轮、现有上下文准备，未放宽后续DELTA/资料/续办边界。

**剩余硬缺口**：多轮议事、资料及续办的完整计量尚未接完；当前普通LOCAL_FILE profile的文本专用适配资格必须由真实测量证明，不能只开启声明。真实TRAIN/HOLDOUT、计价配置初始化、已确认范围消费者联合验证及生产FULL尚未完成。`CHAT_SOURCE_UNVERIFIED_V1`仍不可作为完整整单样本；不以缺少来源或1文兜底宣称交付。

### 4.1.1b 显式组合的实际配置生产（2026-11-29候选，未部署）

- 沿现有客户自有 `native-skill-config` 文件增加可选 `pricingScopes`，不是另建JSON评分artifact或在线询价服务。它只声明需要实际测量的完整能力组合，不存样本、单价、评分或用户事项；实际成本仍来自闭合真实任务和数据库价本。无配置时不推断任意组合。
- 字段：`pricingScopes: [{slots: [{skillInstallationId, capabilityId, capabilityVersion, specSha, dependsOn}]}]`；最多32个组合，每个2–128个槽；`dependsOn`为前序槽序号的规范十进制字符串数组。每个安装在同一组合中只出现一次，数量继续由已确认范围表达，不通过复制槽伪造重复执行。格式/循环/重复错误拒绝该报告；未安装、禁用、撤回、规格绑定变化使整个受影响组合不发布，不能保留部分槽。
- `resolvePreparedPricingScopes`只消费同一当前SkillRegistry fence准备成功的真实安装描述符，严格匹配已签入包的`quoteSpecBindings`，不从自由文本猜技能、不枚举笛卡尔积、不赋予运行权限。
- `measureInstalledScopeConfiguration`把所有所选包及其原私有配置一次交给与真实执行共用的`compareProspectiveTaskConfiguration`/`prospectiveNativeGroup`；测量完整引擎、上下文、工具和实际资源来源。不是汇总单技能SHA或单价。报告沿`installedCostProfiles`已有`slots`编码和原认证生命周期传递，API无需新接口。
- 当前真实组合适配为多安装本地指令、受控本地工具和完整模型来源；包含独立付费单技能适配器的组合没有联合执行适配证明，明确返回无完整配置，不能把付费资源当本地免费。范围能力由实际适配器决定，不按图片/文本事项名称写特例。后续付费组合沿实际执行适配扩展，而非放宽报告校验。
- 验证：配置缺成员/规格变化/依赖冲突单测，联合测量与真实准备一致断言，以及真实CLI+隔离TLS夹具的双安装文件交付、完整用量与实际PLAN成本配置一致性。TLS夹具usage是测试数据，不当生产基准或精度证据。

### 4.1.1c 纯文本议事独立测量与执行owner（2026-11-29候选，实测未部署）

实际生产配置核对发现：吴用/林冲的`inputCarriers`同时包含LOCAL_FILE和LOCAL_IMAGE，卢俊义没有inputCarriers。已有材料runtime不能宣称自己是无材料工具的完整文本计量来源；直接删`usesChatFiles`拒绝条件不成立。

- `TextDiscussionProfileRuntime extends TypedInspectionProfileRuntime`复用已有隔离、真实CLI测量、私有HOME及capture协议；构造时派生纯文本profile（不修改原profile），关闭材料载体和carrier evidence消费。`measurementInputs()`返回空集合、`carrierEvidence()`/`declaration()`固定null；不伪造图片/文件实测，不接受材料`openAdapter/openWarmChatAdapter`。原材料类仍要求合法非空载体，原材料声明/工具保持。
- `createTextDiscussionRuntime`用主体已有原生provider归一化规则，显式provider字段不与部分旧配置混搭；要求app-server、受限provider及主体工作根。路径固定为`workspaceFileRootDir/.discussion-runtime/<scopeDirectory>/{probes,state}`，与原材料/原生HOME分开，禁止跨主体共用。类只接受Responses受限网络；仍沿原bwrap/CA/认证移除/空业务工具及精确CLI测量，不新增模型供应商、配置开关或报价RPC。
- `ensureTextDiscussionProfile`在已有主体启动串行gate内single-flight测量，无模型付费请求；材料失败不抑制它，也不因它失败关闭材料/原生能力。关闭中不发布迟到ready；退出由原profile生命周期dispose该owner。失败仅记录结构化code，不打印凭据。
- 注册`discussionCaptureRoute`、成本profile的独立discussion测量、`runClaimedDiscussion`实际捕获均引用`state.textDiscussionProfileRuntime`；不从材料runtime复制测量、不从API期望配置填写PLAN。CAPTURE_FINAL、持久inbox和原receipt传输不增加协议。在线注册可用不等于完整任务样本成立。
- 后端目前仍仅准入无材料首轮，DELTA替代dispatch/多轮材料完整覆盖尚欠；该候选不通过扩大文本声明来冒称解决。验证须包含两个材料主体/无载体主体的factory及生命周期、失败隔离，以及真实CLI+本地TLS的无carrier evidence测量与实际adapter/PLAN一致性，不能只mock declaration。

**实测证据**：Runtime `9889d2a2b3ca7f4079d6ed61077c02eef60de002`，指定worker批次`cyf-rb-1123-cost-config-runtime-10`，1030项/1020通过/10跳过/0失败，207.090秒含证据返回。新增真实CLI+TLS测试未跳过：独立文本owner无carrier evidence也能完成真实测量，实际派发PLAN与该测量相同、不同于伪造的API期望配置，实际adapter无file tools，零模型请求。只证明测量/启动/原件一致，不是付费执行样本、精度或生产FULL。

**实执行补验**：Runtime `282283d23807fb0affc729fbfbc3942d7fe21a5c`，批次`cyf-rb-1123-cost-config-runtime-11`实测1031项/1021通过/10跳过/0失败，209.223秒。真实CLI+本地TLS分别验证未测量owner仍SEALED_INCOMPLETE、独立已测量owner的BOOTSTRAP和DELTA各自DRAINED；请求原件先于provider发送、每轮token保留、恢复不重放，实际PLAN对应真实测量。provider用量仍是合成夹具，不是生产样本；不证明API多轮准入或FULL。未安装。

### 4.1.2 2026-11-28实际生产者核实：路由来源修正（全链路实现未完成）

**本节记录发现并修正“Runtime直接报告已解析计费channel/tier”的旧假设；§4.1/4.1.1正文已同步新模型。** 既有`CostProfile/CostProfileReport`及JS codec的摘要互操作测试，只证明给定规范配置可以同构编码，不证明真实Runtime能够生产其全部字段。不能将该测试升格为登记生产者已核实。

已查明的源码事实：

1. `native-execution-runtime.mjs::nativeMeteringRoute`只产生由providerId/baseUrl计算的`channelNamespace`、引擎版本和采集策略；这个namespace不是Economy价本channel。`agent-client.mjs::pricingProfiles`的旧父模型声明也只有model和namespace，没有后端价本tier。
2. `PinnedReferenceRoutes`仍从启动时私有JSON读取映射，并以tenant/client/**owner**/具体执行配置索引；这不能直接成为本轮无owner、通用且可维护的成本路由来源。
3. `economy_task_model_tariff`仅按tenant/client/model选择默认channel/tier；相同model经不同provider namespace执行时可能有不同计费渠道，因此不能仅按model把它当作已测量路由。
4. `metered-response-observation.mjs`输出`actualBillingIdentity:null`，实际回执不能凭模型名补成供应商计费事实。配置映射只提供报价/参考重价身份，不自动补写实际账单身份或解除完整计量要求。

**确定修正，不新增报价RPC或用户输入：**

- Runtime只报告真实测量的路由引用`{kind,component,namespace,modelOrTool,normalizationBasis}`；namespace由原实际资源适配器生成，不发baseUrl、密钥或用户正文。不能填默认tier或把namespace冒充channel。配置生产者仍须证明完整路线集合；不知道收费组成则成本配置不足。
- Economy负责将这些引用解析为原`TaskReferencePricing.Route`联合类型：`TokenRoute(channel,model,tier,basis)`、`UnitRoute(channel,tool,unit)`或有明确合同的`ZeroRoute(contractVersion)`。不得把单价表中“唯一的一行”或默认模型路由当作来源证明；ZeroRoute不能由缺价格生成。
- 路由对应关系是**域内计价数据**，按tenant/client及完整规范路由引用精确绑定，带不可变修订、状态和语义SHA；持久化归Economy映射层，不放本地JSON、不含owner/Agent/task。由原受控价目维护入口维护，不让Runtime或报价客户端写权威渠道/档位。不得从旧JSON自动忽略owner后合并；迁移须逐条证明来源/namespace并拒绝冲突。
- Runtime报告的测量摘要与后端已解析`configSha/configSemanticSha`分开：测量摘要绑定原scopePattern、真实上下文/工具/采集策略和routeRefs；后端配置摘要另外绑定采用的路由映射语义与解析结果。Runtime无须知道后端价本身份。`MeasuredCostProfile`与已解析`CostProfile`职责分开；登记codec只接前者，不将解析配置当未经解析的Runtime入口。尚未上线的新登记wire可整体修正，不加旧客户端双轨。
- 原认证注册事务只核验/保存真实测量报告、安装和规格绑定；没有路由映射不撤销合法执行能力。报价准备阶段按去重引用批量读取Economy解析结果并形成已解析成本配置；不能每候选逐条查价或请求Runtime。每128项一批，finish有序复核采用的映射修订及状态；变更导致未签结果409，已签价继续兑现。
- 映射缺失/撤回：合法可承办候选走1文`BILLING_ROUTE_MISSING`。映射损坏、同一有效键歧义或摘要不一致：503，不当作普通缺数据兜底。价格数值变化仍只更换价本、不改路由语义或已签价格。

**实施顺序及必验项**：先在原Economy责任层落实引用→路由的存储/批读/维护及版本复核，再改真实Runtime报告与认证登记，最后同时切换`RegisteredGroupQuoteInputs`与`DispatchCaptureBinding`；不能只替换parse使旧消费者全部失去价格/计量依据。至少覆盖同模型不同namespace不同渠道、不同owner同域同映射、缺映射1文、映射改版与签价竞争、单位工具/明确零价与token三种路线、实际身份仍未知时不伪造完整样本，以及在线0个Runtime请求。该修正的存储及显式迁移已有候选实现，下述切片证据不能宣称真实生产者或完整报价链已接通。


**存储/迁移代码落点（2026-11-28）**：Economy core `CostRouteReference`定义完整测量引用；Economy API `CostRouteBindings.read/publish/withdraw`提供域内批读、预期修订发布及撤回；mapper `CostRouteBindingMapper`读写`economy_cost_route_revision/head`。修订表主键为tenant/client/referenceSha/revision，head按域/referenceSha唯一并通过复合外键引用修订；route_json的SQL NULL仅表示撤回。`DatabaseCostRouteBindings`复算引用/绑定摘要，按128项去重批读；锁读及变更要求原调用方事务，维护授权仍须由原入口承担，不因内部port存在而获得权限。publish/withdraw持有head锁后核expectedRevision，重复同目标重放返回既有修订，冲突不覆盖赢家。

显式`CostRouteBindingSchemaInitializer`接入原`EconomyConfiguration`的schema-maintenance及既有usage-cost schema-enabled条件，未新增业务开关。先在同一MySQL命名锁下检查所有已存在表的类型/精确字符集/主键/必要外键和正修订约束，再增建缺表；合法部分创建可续作，结构漂移时在新增表前失败，不自动修损坏表或迁移旧JSON数据。MySQL DDL不声称跨表原子提交。

固定候选API `18e47cc08890951e79407e9d8fa29ea82fed9952`已取得12项原生MySQL存储/迁移用例通过的原XML，含真实锁等待、竞争发布、回滚、跨域/namespace区分、三种路由、129引用两批、损坏拒绝、重跑/部分迁移及漂移拒绝；该次构建因worker输出误落根盘导致bootJar/结果落盘失败，不能用于发布。修正worker输出目录后，原候选在`cyf-rb-1123-cost-routes-05`完整复验135测试通过（无失败/跳过）、分层与fresh JAR通过，含证据回传54.235秒；原失败保持FAIL。证据见tasks。**维护操作消费者的后续接入见下段；Runtime routeRefs生产/认证登记、报价prepare/finish和实际采集消费者尚未接通，也未生产迁移或部署。**


**类型归属及当前实现（2026-11-28）**：计费路由联合类型统一为Economy core的`CostPricingRoute`，包含`TokenRoute/UnitRoute/ZeroRoute`。`TaskReferencePricing`仅保留冻结参考价本的API职责，不再拥有领域类型。`CostRouteBindings`、真实参考重价、组价本/历史估价消费者以及维护入口均使用同一类型；`canonical/fromCanonical`统一三种机制的字段、标识边界和规范内容，维护端映射输入错误400，数据库端映射损坏503。其规范业务字段保持原字节语义，因此既有路由修订及维护回执摘要不因Java类型移动而改变，无需迁移存储JSON。UNIT不要求tier，ZERO只接受明确contractVersion，缺回执仍不能按免费计入完整样本。Agent core已有Economy core依赖，后续已解析成本配置可以直接复用此联合类型，不得反向依赖Economy API或复制另一套路由模型。

候选`818fb8430df50b343b9d8bf6398bf745506bd404`在指定worker验证167项通过、无失败/错误/跳过，分层与fresh JAR通过；原存储/HTTP/MySQL回执及参考重价消费者已编译、相关回归已实测。**这只完成共享类型及现有消费者收口；当时的`CostProfile.Route`平铺结构、Runtime测量wire和注册/报价/采集整链尚未切换；后续模型/codec修订见§4.1.1，实际生产者/认证登记/报价/采集整链仍未完成。**

**维护实际消费者（2026-11-28候选：API162项测试通过，Runtime968通过/10跳过，证据边界见tasks）**：新增资源`/internal/agent/executions/{execution}/runs/{run}/business/cost-route-bindings/{lookup|commit|receipt}`，均为POST及原JsonRequest信封，沿`ExecutionDomainController`的真实运行/fence/安装选择、`models:platform`职位和model-maintenance发布权限；commit禁止借其他事项所有者委托修改执行者账户。不是普通报价或Runtime登记可写端点。`CostRouteMaintenanceOperations`只适配维护请求，调用Economy port；不读取私表、不发供应商请求、不猜渠道。

- lookup的data包含`reference`及原transport注入的snapshotSha256/fence；返回reference、state及revision字符串。MISSING的revision为"0"；ACTIVE返回route及sha256；WITHDRAWN保留修订/sha256但没有route。新增`CostRouteBindings.inspect`专供授权维护读取撤回修订，普通报价`read`继续省略缺失/撤回映射，不把撤回当免费。
- commit/receipt的data另有`expectedRevision`规范非负long字符串、`action=PUBLISH|WITHDRAW`。PUBLISH必有route，TOKEN字段为type/channel/model/tier/basis，UNIT为type/channel/tool/unit，ZERO为type/contractVersion；WITHDRAW不得携带route。TOKEN basis必须等于引用normalizationBasis。没有默认channel/tier/合同版本；route未知语义字段、非字符串和不完整联合类型拒绝400。
- 原intent摘要包含完整reference、expectedRevision、action、规范route和原snapshot；`PrivateToolCallReceipts`与映射写入共用原执行事务。receipt-only没有原件返回404且不运行变更；成功重放返回原回执，不因之后映射撤回/改版再次写入。重放仍检查当前权限，冲突409、损坏503，不签1文。映射发布授权不构成实际供应商账单证据。
- Runtime原model-maintenance技能新增`route-lookup/route-commit/route-receipt REQUEST_JSON`，请求只经已有execution-bound business socket；无凭据读取、无后台自动映射、无直接数据库写入。技能版本升为1.2.0，必须沿原发布/安装升级取得新包，修改源码不更新已安装实例。请求JSON只是一次业务输入，不是本地权威价目文件。
- 跨端固定业务请求fixture为API `src/positionSkillsTest/resources/cost-route-maintenance.json`及Runtime `test/fixtures/cost-route-maintenance.json`，原字节SHA相同：`056156016f5888264063c85b5f59953ae90c547468084e3995842b5cf671a941`。HTTP鉴权/重放、实际MySQL回执失败回滚两张映射表，以及实际隔离socket CLI分别验证；不能以任一单项冒充生产链已完成。

### 4.1.3 安装能力绑定的原责任层读取（2026-11-28实现切片）

`SkillManagementService.costProfileBindings(scope, runtimeInstallationId, runtimeHostId, requestedSlots)`提供只读准备投影，返回通过核验的槽位集合，不接受Runtime声明替代安装原件。它与原`descriptors`共享`installedAuthorization`：沿原origin/retained/adoption解析核对owner/Agent、成功安装、entitlement及权限原件、批准版本、包SHA、真实delivery binding和订单状态；只有descriptor消费继续打开包/manifest，成本投影不读取包文件、不调用Runtime目录或在线探针。

成本投影还要求实际Runtime安装/host匹配、当前activeInstallation/desired状态有效且无pending change；原生INSTRUCTION不错误要求旧runner的admissionEnabled，EXECUTABLE仍要求该状态；职位来源沿原`currentPositionSource`。所请求的skillKey/version/packageSha/installId必须精确相等，capability/version/specSha必须同时出现在不可变已安装target.quoteSpecBindings和当前批准技能版本的有效规格中。旧安装没有声明不补猜，规格撤回仅使报价绑定失效，不撤销原执行权限；临时离线不改变该投影。

本投影只证明每个槽位的安装语义，**不证明组合执行、资源完整采集或当前会话fence**。它不授予执行权限、不签发价格、不自行开启事务；原认证登记与报价finish仍须沿调用方原fence/锁顺序复核。原认证登记的后续接入见§4.1.5；普通报价消费者尚未接入，不能把局部接入当链路贯通。同一调用按安装引用去重，先核对安装原件得到eligible槽位，再一次调用`PublishedCapabilityQuoteSpecs.bindingsForVersions`按唯一productVersion排序、每128项批读；规格对象只在当前页复用，避免按全部候选保留原始JSON。单版本安装发布入口`bindingsForVersion`委托同一实现，不保留两套读取规则。Mapper保留可用索引的版本IN条件并增加字节精确匹配，版本大小写或尾随空格不能匹配其他版本；缺失/未批准版本返回空集合，撤回记录仍先核摘要再省略，重复、跨页身份或超32绑定均按损坏处理。完整候选跨主体安装授权批量读取/锁复核及性能验收仍是后续集成工作，不将该局部读取宣称为整批SQL上界已达标。

本切片候选`3c768c847f76144d70eeb934bc1900b3561554b4`在指定worker通过362项测试（无失败/错误/跳过）、分层及fresh JAR；其中技能两实库类173项包含继承重复，不能当作173个不同新场景。含回传589.100秒，未达300秒目标，归因及摘要见tasks。未部署、未完成通用登记及报价整链。

**报价锁读补充（2026-11-28候选验证253项通过，未部署）**：`RegisteredPricingProfiles.read(..., true)`现调用技能原责任层`lockCostProfileBindings`，要求原调用方事务；按去重skillKey有序锁原managed-state根，再沿同一安装原件核验逻辑读取。采用的技能版本由`PublishedCapabilityQuoteSpecs.lockBindingsForVersions`按128项批量FOR SHARE读取原规格/绑定/已批准产品版本连接行，不再将prepare普通读取当作finish锁。普通注册及非锁prepare仍使用原非锁投影，不额外锁定。新方法不访问Runtime或包文件，不创造执行权限。当前task/relationship/Runtime身份锁仍由外层原事务负责；这不是整个普通报价finish已全部接通，也不证明跨候选授权查询数/时延已达标。实际MySQL竞争测试及固定候选证据见tasks。

### 4.1.4 实际资源引用来源（2026-11-28候选，登记wire尚未切换）

Runtime `metered-cost-route.mjs`统一`meteredProviderNamespace(providerId, baseUrl)`和`measuredCostRouteReference(...)`，后者只输出kind/component/namespace/modelOrTool/normalizationBasis。namespace保持既有`METERED_PROVIDER_NAMESPACE_V1`规范数组及URL尾斜杠归一化的原字节；不是Economy channel，不包含tier/priceVersion，也不推断真实账单身份或完整计量。原生执行和议事计量的真实启动入口已经复用同一namespace生产函数。

固定图片适配器在真实端点/配置检查之后、首次外部副作用之前，沿既有`native-image-start`预约一次性写入`costRouteReference`；仅适用于已绑定childRoute的RESPONSE_V2路径。kind为该适配器原`NATIVE_PROVIDER_CALL`，component取其真实动作，模型取实际请求模型，namespace取经原端点校验的provider id/baseUrl。该业务字段属于资源适配器，不在通用报价核心按图片分支。引用不从旧rate.channel/tier猜测；复用原预约写入，不增加请求或单独fsync。调用失败、重启和取消仍沿原一次性预约/未知结果规则。

该字段当前仅为私有执行来源事实；既有provider-usage外部报文/摘要和capture closure不随之改写。它**尚未接入通用配置报告、认证登记或整单参考重价**，不能把新增来源事实宣称为实际计量协议已泛化，更不能把未适配的脚本网络/托管工具按免费或完整处理。下一步实际报告和采集消费者需复用这一真实来源，不重复造namespace或把计价设置当测量事实。

交付验证修正：首轮真实载荷回归发现新`metered-cost-route.mjs`未进入原显式目录，12项因导入闭包失败；已补入`EXECUTION_PAYLOAD_FILES`，没有放宽闭包检查。第二轮原导入缺项消除，新增运行断言因无依赖夹具缺少ajv失败；已移至现有带依赖的collate引擎夹具，同时保留目录静态断言与私有状态保护。第三轮固定候选`03ea74c`在指定worker完成1021项：1011通过、0失败、10跳过，真实collate导入及完整打包通过，含回传213.931秒。各批失败保留；这只证明本切片交付闭包修复，不证明通用登记/报价/采集整链已完成或上线，证据见tasks。

### 4.1.5 认证登记消费者切换（2026-11-28候选，整链未交付）

API候选`233780ac31e8b890fbb3b3760e3a928720c5a031`将原`NativePricingProfiles`收口为注册port，删除API层图片字段/操作解析；原`AgentWebSocketHandler`的认证`withFence`事务仍调用同一observe入口。`RegisteredPricingProfiles`消费`CostProfileReportJson`的COST_PROFILES_V1，不新增旧wire双轨。报告所含全部槽位按集合去重后，通过原`SkillManagementService.costProfileBindings`核对本主体/安装/host与当前能力语义。一次报告原子接纳；任何槽位未获绑定，整份报告撤回成本证据，而不是过滤改写原报告SHA。该检查仍不证明组合执行或完整资源覆盖。

序列保护保持：旧序列直接忽略且不查安装原件；同序列异内容撤回并在该序列保持不可复活；格式错误不采用其声称的新序列；合法高序列但安装语义无效保留新序列、清空SHA/JSON，防止后来同序列补报复活；合法空profiles是明确空声明。正常相同报告会复核当前安装语义，撤回后只能更高序列恢复。异常数据库/规格损坏传播失败并回滚，不吞成缺价格。存储保存完整规范报告（含sequence），批读复算报告摘要并与行sequence/sha同时比较，旧的JSON文本SHA不用于新报告。

读取仍沿原授权候选、每128主体一批、原安装ACTIVE及会话/binding约束，临时offline不撤回；成本安装语义使用候选本人的owner而非询价用户。该投影会逐主体调用原安装责任层，尚不能宣称整请求已达批量SQL性能目标。`read(lock=true)`只锁原运行身份行，不将它冒充所有技能/规格的finish锁；新报价finish仍须完整实现采用规格与授权修订的有序锁复核。

容量核实：原`pricing_profiles_json TEXT`只能存约64KiB，不能承载codec允许的1MiB。新增显式`db/agent-runtime-cost-profiles-v1.sql`将其扩为MEDIUMTEXT，不新增存储表、不填造报告、不改资金或已签价。整链部署前必须经原维护流程执行并核实，不能假定普通启动自动扩列；旧协议私有配置缓存的明确退役也属于整链切换步骤，不能把旧数组按新报告读为有效。真实安装测试覆盖大于64KiB的有效合成报告落库、重复扩列不改原件及原授权撤回。

**当前边界**：仅API注册端已改为新报告，Runtime实际生产者/发送端、旧实验报价及旧DispatchCaptureBinding尚未成套迁移，原图片实验链的整体验收不能沿用。这是禁止发布的开发中候选，不是兼容性发布；不删除这些待迁移回归、不将注册实库测试说成跨端或普通报价已通过。本切片首批216项、补入原任务意图/注册epoch/HTTP回归后217项全部通过，无失败/错误/跳过，分层及fresh JAR通过；最终候选`8948574378`含回传162.122秒。该结果不含真实Runtime发送端、普通scope报价或新采集闭环，固定源码及证据见tasks。

### 4.1.6 Runtime生产者与原注册传输（2026-11-28开发候选）

候选`3f4c1d1fd2a7ea014907448dc6f38204cb5dd8fe`沿原`createExecutor.pricingProfiles(fence)`读取当前已启用、已安装且有真实`quoteSpecBindings`的descriptor。原资源适配器在端点/配置校验后提供`costResources`；`measureProspectiveNativeGroup`输出执行策略、上下文/工具语义摘要、采集策略与真实父/子资源引用，不再生产旧图片专用定价字段或四种输出模式的执行承诺。实际派发比较仍走原精确输出绑定，不用新成本报告冒充派发凭证。

`installedSingleSkillCostProfiles()`仅把每份实际单技能测量及其已交付能力绑定转成单slot报告；排序保证稳定优先级，变化提升会话内revision，移除/重新加入不复用旧revision，完整验证后才推进状态。不从安装技能的并集推导组合能力，不截断超额报告。原`execution-adapter`使用已有`costProfileReporter`写入`agent.register.pricingProfiles`，传输schema切为COST_PROFILES_V1；无有效测量时发布空报告，连接更换后重置报告序列。正常成本缺失不撤销执行权限；整体健康保护仍沿原传输规则。

**范围限制**：当前只有原已具备完整采集前提的资源适配器能生产完整测量；原图片适配器仍依赖既有childRoute采集前置，不宣称仅凭通用报告结构就支持任意技能、脚本网络或组合。原生其他资源的真实完整采集、普通报价消费与整单核算仍待接通。新增传输测试使用真实注册适配器和合成socket/HTTP/引擎测量，验证共用跨语言fixture、同内容稳定序列、变更/非法测量撤回、恢复、主体隔离及重连代次；不是已运行真实API与Runtime网络联验。验证结果独立记入tasks，不以此段设计描述宣称通过或上线。

**V2.2 目录与成本的登记顺序**：API 在注册事务内先校验成本绑定，发出关联回执后才登记目录并确认安装。对于当前连接尚未确认的 `catalogRevision`，若有非空测量，Runtime 先随目录发布合法空报告，避免用旧安装事实消费新成本序号。收到当前注册的关联回执后，按现有就绪条件重新读取当前目录和测量再登记；如绑定本身已触发目录刷新，沿该刷新继续。过期回执不得激活旧报告；空测量或已确认且未变的目录不因该规则增加往返。断线清除本连接的目录确认状态及报告序列。回执不是安装成功、定价授权或收费凭证；服务端仍按 §4.1.5 复核绑定，同序冲突不得复活。

### 4.1.7 实际启动的独立语义观察（2026-11-28实施切片，非完整采集）

Runtime `nativeCostConfiguration`从已验证配置或真实`prepareNativeExecutionLayout`产生同一通用成本语义。登记侧`measureProspectiveNativeGroup`与实际`_openNativeExecutionAdapter`共用该纯投影；实际侧使用本次binary、模型/effort、指令摘要、真实安装包/工具链和资源适配器引用，绝不复制报价pin或登记报告。资源引用提取仍由原适配器负责，规范化的输出工具由相同执行适配器提供。用户工作目录与executionId不入共享语义；网络、私有配置、web search或business socket无法被该测量覆盖时返回未知，不删除这些事实后假称兼容。

初始ed94768切片只把观察放入真实adapter的`nativeExecutionIsolation.costConfiguration`，`modelTurnMeasured`仍为false；它不是完成事实、用量证据、供应商收费身份或可供后台发布的样本。该初始切片当时尚未切换PLAN wire、API严格解析/coverage及DispatchCaptureBinding；后续PLAN切片见§4.1.8，不能仅凭本切片恢复通用COMPLETE，也不能部署中间版本。后续必须将该观察绑定原执行snapshot/PLAN摘要、在原API采集责任层验证、按实际资源回执核完整覆盖，再由样本消费者复核与预登记组一致。独立观察与注册一致仅是配置可比性，不替代该完整链。

### 4.1.8 实际配置进入原采集PLAN（2026-11-28候选，整链未完成）

原`METERED_CAPTURE_V2`的PLAN observation增加可选`costConfiguration`。只有实际启动所有者从本次验证layout、二进制、指令及实际资源适配器得到独立观察时写入；没有观察时省略，不写null、不从报价或登记补填。新增字段不改变executionId/runId/captureId、原schemaVersion或外层公共协议版本，也不增新的报价RPC。

其字段精确为`executionStrategyVersion`（非空≤64字符）、`contextPolicyId`（非空≤128字符）、`contextPolicyVersion/toolPolicyVersion`（64位小写SHA）、`capturePolicyVersion`（非空≤64字符）及非空最多128项`routeRefs`。每项精确包含kind/component/namespace/modelOrTool/normalizationBasis，均为非空规范字符串≤128字符，完整引用去重、UTF8字段序排序；不接受价格、计费档位、profileId、私有URL或额外字段。API的Agent core `CostConfigurationObservation`与原`MeasuredCostProfile`共用字段验证/规范编码；Runtime登记codec与PLAN共用`costConfigurationObservation`，不伪造scope槽位来复用登记解析器。

新字段必须同时带原`snapshotSha256`和`dispatchGroup`，且capturePolicyVersion与PLAN相同。真实producer在原root声明中核唯一MODEL_RESPONSE/INFERENCE引用及SOURCE命名空间/归一化协议。API wire责任层验证结构；原coverage折叠关联后的PLAN/SOURCE时复核实际父路线，不满足保持不完整。原PLAN的bindingSha和evidenceSha覆盖整个观察；恢复必须逐字义匹配原PLAN，新上下文摘要不能重开原capture。观察随原journal的evidence JSON保存，原PLAN binding/evidence摘要已覆盖该字段，不新增计量表/列；现有projection的旧dispatch字段不冒充新的通用组，后续样本读者必须回读该固定PLAN原件。配置自洽不等于完整用量：缺原准入、缺请求/响应/关闭事实、缺资源收费证据均不能因有costConfiguration变成COMPLETE。

完整跨端合成fixture为两仓`native-cost-plan.json`（API原usage测试目录、Runtime原fixtures目录），独立Python规范编码固定期望，Runtime真实`startMeteredRoot`输出与其比对，API原`NativeCaptureEvidence.parse`验证同一原件及摘要；这不是生产模型调用证据。API测试增加无snapshot/group、额外字段、空/重复/超限路线及父来源冲突负例；Runtime验证原PLAN恢复、漂移拒绝、无新发送及现有真实执行夹具中的PLAN生产。固定候选/实测结果见tasks。

**剩余边界**：本PLAN切片当时未实现的`DispatchCaptureBinding`后续见§4.1.9；新字段尚未被通用付费样本读者作为完整组来源消费，此切片不单独部署。不从costConfiguration单独推断scopeShape、安装授权、实际供应商账单、完整资源覆盖或发布资格。实际技能包身份仍沿原授权绑定，后续组核对须同时消费该原件，不从新的配置摘要猜包版本。

### 4.1.9 派发配置承诺与资源覆盖分离（2026-11-28开发候选）

`DispatchCaptureBinding`改用原严格`CostProfileReportJson`读取`COST_PROFILES_V1`，不再遍历旧图片数组或读取execution0..3/tools0..3。调用点仍位于原执行授权、任务/会话/安装锁之后；逐项核对本次已授权execution/agent/skillKey/skillVersion/packageSha/installId。选择的全部包集合必须与一个登记profile的全部包集合精确相等，不能匹配任意一个slot、拼接多个profile或只取最便宜配置。多个匹配profile的实际配置语义相同可去重，语义不同则返回未知；派发并无已确认scope计划依据可自行使用报价priority决策。没有图片MIME、输出数量或dataSchema要求，不扩充原执行权限。

新私有准入摘要为`SHA256(E(["ADMITTED_NATIVE_COST_CONFIG_V1", configuration.canonical()]))`，沿原execution.capture_profile_sha256保存。它只承诺预期配置，`NativeCaptureCoverage`必须与原关联PLAN中的独立`costConfiguration`完全匹配，并保留原snapshot、engine、唯一根SOURCE、请求/响应序列、关闭集合摘要及资源覆盖检查。新摘要与旧imageProfile不混用；原已存在首次动作资金承诺仍沿原入口核验，不因摘要不同忽略承诺。配置不匹配不删除用量，只不能作为完整合格样本。

本切片仅接通原Responses单资源适配的通用摘要判定：必须只有唯一MODEL_RESPONSE/INFERENCE引用，namespace/basis与独立根SOURCE相符，无额外子资源；额外资源、缺PLAN配置、错误namespace、未知请求原因都不能变成COMPLETE。**此初始派发切片未完成子供应商通用覆盖，后续实现与验证见§4.1.10，不能把局部能力当作完整派发/计量交付。** 当时已核实实际`native-image-start`预效果预留包含`costRouteReference`，但`metered-image-reference.mjs`尚未把它带入原CAPTURE_FINAL，API样本读取也未消费其独立来源；下一步沿原引用与provider ledger完成该关联，禁止拿PLAN自报route代替实际资源证据、推算namespace或额外新建采集协议。

候选API `010c9931461922a1b793b1230a2b5c692cbe3505`已提交；新增六项派发匹配测试，原真实MySQL登记用例新增非图片输出配置承诺断言，原关闭投影用例增加通用摘要、缺配置、额外资源/子资源、错误namespace及未知请求原因。首批`cyf-rb-1123-dispatch-config-api-01`构建成功、原XML377项通过，但逐类审计发现新增六项测试被加入了错误source set而未执行，不能算完整验证；保留原构建及coverage-gap记录。已将include移到原taskQuoteRegression并在原验证器增加必需测试类计数断言，修复候选`63b634a88e1ba0839da060dd7900596834f21f92`与新批次`cyf-rb-1123-dispatch-config-api-02`已复验：原XML383项全部通过、0失败/错误/跳过，包含6项新派发用例、14项采集用例及8项原实际Agent钱包MySQL用例；分层/fresh JAR/sourceUnchanged通过，含证据回传221.483秒。首批覆盖缺口不改写；不是通用子资源覆盖、HTTP整链或生产FULL证明，未部署。

### 4.1.10 原子工具引用携带实际资源来源（2026-11-28开发候选）

本节扩展原`CAPTURE_FINAL.observation.imageInvocation`，不是新的计量协议或图片报价分支。原专用资源适配器负责其独立用量证明，通用报价核心仍只消费资源引用及重价结果。

`imageInvocation`原有invocationId/operation/childRouteSha256/startedSha256/terminalSha256保持；新增可选`costRouteReference`，精确五字段`kind/component/namespace/modelOrTool/normalizationBasis`，每字段规范非空字符串≤128字符，不允许null、URL、价格或其他字段。旧原件可不含该字段；未知实际来源不补填。namespace是实际provider id/端点规范摘要，不是billing channel或价格身份。

**来源与时序**：`native-image-invocation.mjs`已在原真实调用前预留`native-image-start`，记录执行/run/snapshot、invocation及实际资源引用。`metered-image-reference.mjs`沿原关闭引用读取该预留与原binding/started/terminal，严格解析引用，要求kind=NATIVE_PROVIDER_CALL、component=实际operation、modelOrTool=原requestedModel、basis=openai-images-modalities-v1。不能从报价、PLAN或当前Runtime配置补填。合法引用进入原CAPTURE_FINAL；原最终记录的binding/evidence摘要覆盖整个引用。非法引用不生成可用子调用引用，保持不完整；不发起供应商重试。

**恢复不改历史事实**：未封存final采用原预留引用；已封存带引用的final仍核对该引用与阶段摘要，漂移拒绝。已封存不含引用的旧final继续按原字段集合复核，不能因新软件能看到附加字段就重写final、提高revision或重复效果；它不能借新通用准入变成已验证来源。该规则是原件回放，不是新增旧客户端双轨。

**API责任**：`NativeCaptureEvidence`在原入口校验可选字段结构并纳入原摘要。`NativeImageSampleOperation`仍必须读取同execution/invocation的原started和terminal账本（revision0/1）、核两份原件摘要及完整规范化用量；新引用必须与真实kind/operation/model/basis一致。`NativeCaptureCoverage`将该独立最终引用与PLAN完整配置比较：已获准配置必须恰有一个MODEL_RESPONSE/INFERENCE和一个此适配器实际NATIVE_PROVIDER_CALL；父SOURCE、父model、原组合route、childRoute和最终关闭集合均须成立。额外未知资源、缺引用、错误namespace、缺子账本或缺规范用量不能COMPLETE。实际namespace比对来自预留引用，而不是把PLAN自身声明当作旁证；真实供应商账单身份和后台价目映射仍是另一个责任，不因此宣称已核实际账单。

合成跨端fixture `native-child-cost-reference.json`在API `src/test/resources/usage`与Runtime `test/fixtures`同字节，SHA `8efd306949001df9be8837075c758038d8c5d6b276dfe48806784211bc5d8f39`。独立Python生成原阶段/最终摘要；Runtime原引用及停止恢复读取同fixture，API原parse与原用量解码消费同fixture。新增/扩展测试覆盖语义字段错配、陌生namespace、多余资源、缺子账本、恢复漂移、历史final原字节保持；这些是隔离fixture，不是线上闭环。

API候选`5b5b4f6b48aaeff20ab2890b584e39541a81d7d5`在指定worker批次`cyf-rb-1123-child-reference-api-01`原XML384项全部通过、0失败/错误/跳过，分层/fresh JAR/sourceUnchanged通过，含回传202.270秒；Runtime候选`bde95e8b2155745cc0fc53a326d230b1d8db15ec`串行批次`cyf-rb-1123-child-reference-runtime-01`原test.log1027项中1017通过、10跳过、0失败/取消，新引用及恢复测试ok454，含回传214.185秒，PACKAGED_NOT_INSTALLED。两端原摘要、日志和逐项审计见tasks。通用付费样本/实际配置归组/后台完整核算发布仍未完成；此切片不独立部署。

### 4.2 能力与价格不足分开

Agent应用先用原授权与技能事实判断候选能否覆盖范围，再关联成本profile：

- 已证实不能完成全部工作项：候选`UNAVAILABLE/CAPABILITY_MISMATCH`，无quoteId，无金额。
- 原能力路径能证明可承办，但未登记完整成本profile：候选可签1文`BILLING_ROUTE_MISSING`，不借成本缺失抹除真实能力。
- 组合能力未经证实：不得从单项技能并集推断支持；保持不可承办。若所有候选均不支持，则显示实际无可承办结果，不虚构可执行报价。

### 4.2.1 不依赖成本报告的已安装能力事实（2026-11-28开发候选）

原技能责任层新增`SkillManagementService.quoteCapabilities(scope, runtimeInstallationId, runtimeHostId)`及同事务`lockQuoteCapabilities`，返回`QuoteCapability(capabilityId, capabilityVersion, specSha, skillKey, skillVersion, packageSha, installId)`集合。它只读实际授权、安装、managed-state、批准产品版本和已发布规格，不读pricing_profiles_json、供应商价目、包文件或Runtime，不把成本报告缺失当能力消失。

原`costProfileBindings/lockCostProfileBindings`改为消费同一内部能力投影，再逐槽位精确匹配上述七字段；保留仅读取所请求安装集合的优化，不重建第二套授权判断。投影先按实际授权原件确定技能名，再有序锁managed-state，不能按报告中自称的技能名取得错误的锁。原installedAuthorization/validInstallation、关系、运行安装/host、启用与待变更状态、当前位置来源和已批准规格规则不变；安装原件必须已经携带对应quoteSpecBindings，不给旧安装追认新声明。

无成本报告/空报告/报告撤回不清除这些事实；技能停用、安装失效或能力规格撤回则不能继续提供对应新报价能力。此集合只证明各已安装语义，不能从两项并集推导组合执行能力，也不是新执行授权；完整组合仍需真实执行适配器声明。调用方仍须保留任务、关系和Runtime身份fence，不把技能锁当整链授权锁。

`RegisteredPricingProfiles.readCapabilities(tenant, client, authorizedTargets, lock)`沿原授权候选及每128项有序Runtime身份查询返回`CapabilityObserved(agent, provider, binding, installation, host, instance, generation, capabilities)`。能力分支SQL不引用任何pricing列，成本配置schema尚未迁移、报告为空或撤回均不改变这些身份事实；仍精确核候选provider/binding及ACTIVE本域安装。原成本报告读取与能力读取共用身份SQL构造，但前者保留报告代次、摘要和安装语义校验，不因能力读取成功忽略损坏成本JSON。锁读要求原事务，Runtime身份先有序锁定，再读取同一技能责任层锁定事实；空候选不查询，错误身份不读取对应技能。此方法由§7.2.3普通scope报价消费者采用；旧无scope路径暂留，不代表最终兼容方案。

`ResolvedCostProfiles.ScopedPrepared.configuration(candidate)`提供本次已采用、完整解析的`CostProfile`，与group使用同一个内部对象。用于之后写私有pricingProfilePin的configSha，不从measurementSha猜值，不在签价时重新解析当前配置。无测量/缺路线/未分类范围返回空，未知候选拒绝；共享语义摘要可相同，安装不同的私有配置摘要必须不同。此切片仍不等于通用策略发现、普通报价入口或基准发布已经接通，验证结论见tasks。

### 4.3 确定的公共组键

接口ID（capability/item/参数/维度/profile）最长128字符、版本64字符、unit64字符，与声明存储一致；费用profile和规格JSON大小沿原认证报文与接口上限，由对应边界校验，不能静默截断。

本轮没有独立“Agent自身样本优先”的混合公式，避免用待定权重。上下文/工具/执行策略不同即为不同兼容配置，同配置的不同Agent共享基准。真实数据证明额外策略影响成本时，由配置生产者修订语义版本，不按Agent姓名分组。

`groupKey=SHA256(canonical("scope-group-1", featureVersion, policySha, scopeShape, bucketIds[], compatibleConfig))`。

scopeShape按工作项顺序编码capability/version、规格SHA及依赖slot；**不含itemId、输入引用ID、原文**。每项桶由§3得出；compatibleConfig包含执行/上下文/工具/采集版本与排序后的路由，不含安装/owner/Agent ID。工具策略语义摘要须覆盖实际技能包内容摘要、工具链和可影响成本的启用配置，不得只采用人为命名相同的版本号；私有measurementSha绑定完整登记测量profile（排除自身摘要），包括安装映射；后端configSha再绑定解析出的路线，用于配置追溯，不能替代共享configSemanticSha。configSemanticSha按E对§4.1.1的compatibleConfiguration计算；测量/解析、私有/共享摘要不可混用。真实调用的固定上下文差异必须在策略语义摘要中体现；不发正文或密钥。价本版本不进组键，另存tariffSha。算法不将多个单项key加起来当组合key。

### 4.4 通用整单分组代码落点（2026-11-28开发候选）

Economy core `GroupMeanPricing.ScopeSlot`保存slot、capability/version、规格SHA及前序依赖；`ScopeGroup`采用规范对象`{schema:"scope-group-1",featureVersion,policySha,scopeShape,bucketIds,compatibleConfig}`计算key，同时保存scopeShapeSha/configSemanticSha。规范字段名在此冻结，不沿旧图片`Group`的拼接编码，避免新旧分组键混用。每项恰有一个bucket；空形状、不连续slot、前向依赖或缺配置不能构造有效组。构造时立即编码完整配置并固定摘要，不持有可被调用方改写的配置Map。原旧Group暂留原消费者与历史回归，不代表普通新报价应继续使用它。

Agent core `ScopedCostInputs.prepare`消费已确认`ConfirmedScope`、按能力版本读取的权威规格及固定元数据，逐项复用`CapabilityQuoteSpec.classify`；一个请求分类一次，不随候选重复读取文件/解析规格。遇到缺成本元数据不会提前返回，后续项的无效业务字段或损坏仍传播；成本不足与分布外分别返回原MatchStatus。`select`只在已获安装/规格授权的完整profile中按原selectionPriority选择，再复核所选profile的规格SHA/完整依赖形状，不用价格是否可用改变执行策略。`group`只接受覆盖完整形状的后端`CostProfile`，复用其compatibleConfiguration；缺分类依据返回无组，不自行签1文，也不将无profile解释为不可承办。

原Agent service `ResolvedCostProfiles.prepareScoped(domain, inputs, authorizedProfiles)`已增加批量消费：保留全部请求候选，先按每候选的精确范围与priority选择测量，再对选中路线去重读取一次；未选配置不进入读取/finish锁依赖。分布外或缺成本输入不读取无用路线，但保留测量事实；所选路线缺失时不得切到另一个有价配置。`ScopedPrepared.group`使用上述整单分类生成公共组，未知候选拒绝；`recheckScoped`复用原已采用路线锁复核。它仍不承担原身份/安装/规格锁、可承办判定、基准批准或钱包签发，现由§7.2.3普通报价编排接入，不能把无测量直接判成不可承办。

合成互操作向量：featureVersion=f1，policySha为64个a，单slot(text.summary/1，specSha为64个b、无依赖)，bucketIds=[short]，compatibleConfig={strategy:native-1,routes:[model,tool]}；规范E共461字节，key=`63a1c75d8e34fb65085f8463bf5d085ad2ae38a8a4d481d21301e892d5e0e5ac`。Python独立编码与Java回归使用同一预期，不是实际供应商配置或可发布基准。

本切片为领域计算，不授予访问权限、不读取数据库、不处理生产报价快照。普通`TaskQuoteIntentService.Fresh`按§7.2.1携带scope，后续§7.2.3已将`IndependentTaskQuotes`的有scope分支切至通用输入，不再依赖experimentSha；旧无scope分支暂留，不能把消费者实现说成普通表单已能生成确认范围。原策略发布/批准及finish锁责任保持不变；policySha由权威策略消费者提供，领域对象构造不是策略批准。

验证：固定候选`ca6e00c63595034082f872e730df70bfcceb180a`在指定worker完成227项、0失败/错误/跳过，分层与fresh JAR通过，含回传192.043秒。覆盖独立规范向量、三类声明/组合及108候选共享路线port读取；该批量用例是应用port交互断言，不是SQL容量/端到端性能验收。未部署，完整证据见tasks。

## 5. 唯一估价算法、初始数据与组合任务

### 5.1 样本及算法

已获准基准任务在执行前绑定确认范围、scopeShape、配置、分桶策略、实验TRAIN/HOLDOUT用途及批准引用。普通用户历史不自动共享。预先存在的批准不由接口自行生成；成本规格或本设计不等于支出授权。

每个合格样本是一整个事项生命周期，包含各轮、父模型、工具和正常返工。`GroupReviewedUsage`读取完整成员/回执，按实际调用及收费组成去重；缺一项保持WAITING或按明确终局排除，不能计0。实际路线/范围与预登记不一致的样本不混进原组。

```text
book = freezeGroupBook(domain, routes)   // 后台一次一致性读
sum = BigDecimal.ZERO; n = 0
for sample in admittedTrainingSamples(group, revision):
    calls = verifiedWholeTaskCalls(sample)  // 真实覆盖完成事实与全收费组成
    cost = sum(repriceOneCall(call, book) for call in deduplicate(calls))
    sum += cost; n += 1
publish(group, sum, n, tariffSha, evidenceSha) // 复核代次和资格后CAS
quoteWen = CnyAmounts.quoteWen(sum, BigDecimal.valueOf(n))
```

**不先平均token，不外推工作项数量，不做额外比例乘法**；数量已通过已确认参数分桶，桶内均值是一种待验证的估计而非精确成本。n=0、未达到已验证policy.minSupport、超出桶或无有效发布头时兜底1文。minSupport与桶属于事前冻结实验策略，不用历史随便一个样本自动启用。生产精度与覆盖门槛见§12；当前没有真实合格数据不能宣称达标。

均价依据是已重价`sumCostYuan/sampleCount`，继续复用已有统计表；撤销上稿“在线拿平均用量向量重价”的提议，避免增加第二套存储与非线性误算。若供应商单价调整，后台逐调用重价，前台不扫样本。

### 5.2 整单基准解决组合开销，不建立新的成本拆单引擎

组合采用**EXACT_WHOLE_SCOPE**模式：只有相同scopeShape、桶和兼容配置的完整组合样本能估价。没有组合基准但能执行可沿1文兜底，不把单项成本相加假装组合实算。固定上下文/共享文档处理等开销按实际唯一收费调用计入一次；调用真实发生两次就算两次，不能把内容相同的两次调用合并。

例如“文档摘要→文字报告”有自己的组合组；依赖结构变化、项数变化或顺序变化产生不同组。整单基准涵盖组合中跨项共享，不依赖无法验证的子项分摊。此选择会增加基准覆盖成本，必须在覆盖统计中体现，不能承诺任意新组合都能实算。

### 5.3 基准准入调用点，禁止仅留无消费者接口

扩展Economy API `TaskBenchmarkAdmission`为通用`ScopedManifest/ObservedScopeGroup`，移除新请求对`TaskEstimateFeatures.vector`和supportsImage的依赖。ScopedManifest包含schema=SCOPED_BENCHMARK_V1、原task/case/agent/approval/completionCriterion、TRAIN/HOLDOUT、scopePin、scopeShape、policySha、groupKey及实际兼容配置；ObservedScopeGroup由Agent的授权范围与实际配置读取独立生成，不是复读manifest。JSON原件仍保存`economy_task_benchmark_case.manifest_json`并校验原件SHA。

**复核出的现有冲突**：`TaskBenchmarkMapper.seed`要求不存在charge且quote_id为NULL样本；不能在正常reserve后直接调用旧enroll/sponsor，也不能在reserve前先建一份基准样本、reserve再建第二份。

因此明确两条通路，复用现有资金事务：

1. **普通付费获准基准**：在`AgentTaskExecutionGrantServiceImpl.assignAndGrant/assignForDeliberation`实际共用的assignment validator中，原身份/资格/输入已校验后、`billing.reserve`之前调用`TaskBenchmarkAdmission.prepareScopedPaid`。它在当前事务锁读批准原件、独立观察组与scope并返回内部`ScopedEnrollment`，不创建样本、不取得支出权限。扩展reserve内部重载接受可选enrollment，只有原钱包预占成功才在同事务创建**一条quote关联样本**，同时填写benchmark_case_id、scope/policy身份；一般普通样本的创建分支不得再执行一次。绑定不存在、迟到、已有执行证据或原charge不是当前新预占时拒绝新增登记。重复确认沿原charge/样本返回，不能事后把普通用户样本挂上基准身份。
2. **明确赞助获准基准**：同一原assignment授权事务消费准确task/agent/action/assignment/initialIntent的既有赞助原件，调用`sponsorScope`原子登记无quote基准样本并切ACTIVE；不调用billing.reserve、不造0元报价。无精确赞助授权不得绕开普通付款。授权、样本、ACTIVE、grant和bootstrap outbox必须同事务，任意失败全部回滚。

Agent `ScopedBenchmarkEnrollment`应用服务承接实际分配入口，付费路径实现见下节，赞助实际分配候选见§5.3.3。准入指针复用原`economy_task_benchmark_case`的任务唯一索引；实际查明任务根没有独立且权威的基准指针，因此每次新分配由Economy按tenant/client/owner/task执行一次索引锁读，不新增标志或把旧pricing_experiment_sha作为普通入口前置。无记录直接走普通预占，不读取范围成本、配置、规格、路线或基准样本；原成功分配回放连此查询也不执行。此处替代原“普通任务零基准准入开销”的不实假设，整体SQL/时延仍须容量验收。真正派发（原bootstrap消费和`PersonalWorkspaceExecutionServiceImpl.create`）只核已登记范围与当前精确执行配置并写执行关联，不再次登记。配置已漂移则不能继续作为原批准基准执行；普通非基准执行沿原权限与固定价规则。运营基准无法通过现有某一授权通道时必须在该通道补集成测试，不能只验证直接调用Economy方法。

为通用样本在既有`economy_task_cost_sample`增加可空`scope_sha256 CHAR(64), scope_shape_sha256 CHAR(64), scoped_group_sha256 CHAR(64), scoped_policy_sha256 CHAR(64)`；新scope样本四项完整，旧样本保留NULL。初始feature_sha按scope事实规范编码，不造向量；history_group_sha256保持NULL，避免进入私人近邻。`GroupReviewedUsage`对赞助quote_id=NULL与正常quote绑定两种获准manifest验证；都按同一整单样本唯一身份归集。

执行后沿原计量/验收生成整单证据；`GroupPublicationEnrollment.register`继续单独校验聚合发布授权，不能把付费或赞助授权当共享授权。上线前必须从真实入口证明消费者被调用，单测直接调用Economy接口不能当闭环完成。

### 5.3.1 付费准入与预占单样本实现（2026-11-28开发候选）

API `725e8d85661ef75fa950b49908b6ae937974ca5d`实现`ScopedBenchmarkManifest`，完整保存scopePin、ScopedPolicy、scopeShape、桶、兼容配置及组摘要，构造时复算组并验证策略绑定；TRAIN/HOLDOUT显式分离，配置深度不可变。`TaskBenchmarkAdmissionService.prepareScopedPaid`在原调用方事务锁读批准原件，校验原件SHA、严格JSON和独立观察范围/组；已有charge/sample/membership/capture拒绝事后登记。只返回内部ScopedEnrollment，不创建样本、不取得执行或支出权限。

ScopedEnrollment绑定原事务同步标记，不能跨事务使用；新`TaskBillingService.reserve`五参数重载先核实际存储的scope报价，再沿原预占路径成功后调用一次`recordPaidSample`，替代普通样本分支。SQL同时绑定实际HELD charge、quote、未撤回批准、scope及Agent，创建quote关联样本，不采用manifestSha充当sampleId；预占、样本与外层分配失败整体回滚。原四参数路径及既有charge回放保留，不重新查批准后追认样本。

`ScopedCostSampleSchemaInitializer`沿既有schema-maintenance/usage-cost配置，持同连接命名锁预检原样本身份字段和唯一索引，新增四个可空ASCII64范围字段；合法部分扩列可续作，漂移先失败，不回填或修改普通历史样本。测试进入原`TaskBillingServiceMySqlTest`，使用真实MySQL和钱包事务。指定worker批次`cyf-rb-1123-scoped-paid-01`已完成，原XML299项全部通过、0失败/错误/跳过，包含7项新增真实MySQL用例；分层、fresh JAR及sourceUnchanged通过，含证据回传176.184秒。该证据不包含实际Agent assignment消费者集成，完整摘要见tasks。

**此批边界**：上述725e8d批次测试直接调用Economy端口及模拟外层分配失败，不是实际Agent assignment集成验证。后续实际入口接入见§5.3.2；赞助scope、完整样本读者、真实派发配置和后台核算发布仍待成套接入。中间候选不部署。

### 5.3.2 实际分配入口与独立配置观察（2026-11-28开发候选）

API候选`09f1afebdfbd400e450ccfa8dab4a45a2423dcec`在`AgentTaskExecutionGrantServiceImpl.assignLocked`的实际共用AssignmentPrecommitValidator中，沿原权限/运行身份/租用准入/资料固定后、钱包预占前调用`ScopedBenchmarkEnrollment.prepare`。直接assignAndGrant和assignForDeliberation复用同一调用；成功grant回放保持原路径，不重新准入。新依赖为构造必需，不采用未注入时静默跳过的兼容分支。准入不符沿原任务状态异常回滚；无基准原件返回null，保留原四参数预占；有有效原件走五参数同事务单样本。

Economy `prepareScopedPaidIfPresent`在调用方任务根事务按原task唯一索引FOR SHARE读取原件，使用同一严格decode/原件SHA校验；撤回、错误任务或候选拒绝，不把已登记但无效的基准当普通任务执行。仅将已批准ScopedPolicy传给内部观察回调，不给其manifest.scope/config，不授予新批准。

Agent观察只使用实际传入的冻结需求Snapshot和本次已授权InputCatalogue，验证范围修订、摘要及资料摘要；按原`RegisteredPricingProfiles.atAssignment`锁读此授权Target的真实登记测量（共用原readSubjects/安装绑定校验，不伪造QuoteTarget修订、Fresh或执行fence）。在原技能责任层锁读已发布规格，复用ScopedCostInputs分类/选计划及ResolvedCostProfiles解析和有序锁复核，再依据批准policy形成独立ObservedScopeGroup。scopePin来自冻结需求，不从报价或manifest复制；通用资料投影只提供真实MIME/数量，专业元数据仍缺失不补猜。最终Economy比较批准组和真实观察组，差异在预占前失败。

新增原AgentTaskBillingMySqlTransactionTest的实际分配/钱包/样本/授权/outbox事务用例，包含两种分配入口、原grant回放、真实bootstrap写后异常回滚、配置缺失/路线变化/批准撤回、普通无case绕过成本观察。需求与登记/规格/路线端口使用明确合成fixture，实际分配及Economy/JDBC事务为真实实现；不称已验证真实Runtime登记网络或生产范围上游。首批`cyf-rb-1123-scoped-assignment-01`失败保留：4项断言错误来自合成fixture新增第二条不可变报价却复用旧一条报价计数；另1项暴露原直接分配接受GENERATE_TEXT_FILE首次动作，但原bootstrap读取及Chat消费者均不支持的问题。修复候选`dddd676ebeb82dc6a82dfd026036f01df50daddf`保留旧测试一条断言、新scope夹具明确两条；在原validateAssign复用bootstrap责任层的支持集合，显式或自动选择的不支持首次动作在任何预占前拒绝。GENERATE_TEXT_FILE/EXECUTE_SKILL作为后续grant权限不撤销，通用文本任务以现有DELIBERATE启动再选技能；不因放宽一个名单伪造消费者支持。直接入口回归改为真实支持的通用DELIBERATE，并新增不支持首次动作零资金/授权/outbox写入用例。复验批次`cyf-rb-1123-scoped-assignment-02`已终态BUILT，原XML363项全部通过、0失败/错误/跳过；其中原分配授权类57项，选中的实际Agent钱包MySQL类8项（7项新增scope场景及1项原任务意图回归）。分层、fresh JAR及sourceUnchanged通过，含证据回传210.847秒。原失败不改写；这不是实际Runtime派发/采集、HTTP全链路或生产FULL证明，未部署。

### 5.3.3 赞助范围的实际分配事务（2026-11-28开发候选）

原`AgentTaskExecutionGrantService`新增内部`assignSponsoredForDeliberation(scope,taskId,key,targetAgentId,expectedTaskVersion,requirementRevision)`，不新增浏览器路由、不接受客户端免费标志或伪quoteId。它与付费`assignForDeliberation`共用材料快照、需求修订、身份/安装/租用准入、Agent就绪、实际assignment validator、grant与bootstrap outbox事务。普通入口仍必须有Payment；赞助专用入口没有独立授权原件则零写失败。

`ScopedBenchmarkEnrollment.sponsor`消费当前真实范围与配置观察，并把本次action、原assignment hash和首次意图摘要交给Economy `TaskBenchmarkAdmission.sponsorScope`。首次意图为规范E编码对象`{schema:SCOPED_SPONSORED_INITIAL_INTENT_V1,assignmentSha,requirementSha,inputSnapshotDigest,operation:DELIBERATE}`的SHA，固定实际首动作、需求及输入，不使用未来随机grantId/outboxId，也不从赞助原件复制待校验值。此为私有批准承诺，不新增Runtime计量协议。

Economy在原任务根事务锁读现有赞助原件，复算其SHA，严格匹配task/agent/action/assignment/initialIntent，只有未撤回APPROVED可首次激活；锁读准确批准case并严格解析ScopedManifest，独立回调观察scope及组。已有charge、sample、membership或capture拒绝事后改为赞助。原样本表写一条quote_id=NULL记录，sampleId沿赞助原件manifest SHA，四个scope身份齐全，featureSha复用scope规范编码，history_group=NULL；同事务APPROVED→ACTIVE。失败不创建0文报价，不碰钱包，不派发供应商调用。

实际grant重放只核原赞助资金事实及本次原始assignment/首次意图，复核原bootstrap，不重新观察当前成本配置或将历史撤回变成新授权；与付费/另一action混用拒绝。原后续取消/验收继续调用既有settleSponsorship，不将ACTIVE当实际计量完整。测试须覆盖缺授权/错首次意图、配置漂移、撤回、原bootstrap写后失败整体回滚，以及无资金写入的幂等重放。

候选`5f43733d947eb6c9e0d7b573b3f7aa56affe411d`在指定worker批次`cyf-rb-1123-scoped-sponsor-api-01`通过427项，0失败/错误/跳过，含5项新实际分配MySQL场景及9项原赞助资金回归；分层/fresh JAR/sourceUnchanged通过，含回传295.503秒。原测试直接调用真实应用服务，需求/配置/赞助授权为合成fixture。上述分配切片当时不包含赞助source reader/聚合发布（后续候选见§8.2.4），最终维护HTTP调用入口仍未接通，也不证明原生执行/供应商采集/生产FULL。完整证据与未完成项见tasks，未部署。

## 6. 数值与非图片算例

下表全为**虚构验证费率和样本，不是生产价或准确性证据**；每行样本都与本行完整范围、配置、桶相同。所有金额先保持BigDecimal精度，只最终向上取整。

| 输入/样本 | 整单重价成本 | 固定报价 |
|---|---|---|
| 文本摘要500字，两单 | ¥0.012、¥0.018 | ceil(100×0.030/2)=2文 |
| 图片交付2项，两单，已含完整父/工具成本 | ¥0.24、¥0.35 | 30文，不再乘交付数量2 |
| 文档处理，一单0.04模型+0.02工具，另一单0.06+0.02 | ¥0.06、¥0.08 | 7文 |
| 两项组合，一个共享调用0.01及各0.02/0.03，另一单共享0.01及各0.03/0.04 | ¥0.06、¥0.08 | 7文，不按两个单项重复加共享0.01 |
| 同范围候选A上述组合；B完整组合两样本0.10/0.14 | A均值0.07、B均值0.12 | A7文/B12文；等价配置换Agent仍同价 |
| 真零，两单所有收费组成均有显式0依据 | ¥0、¥0 | 0文，仍确认并有原charge事实 |
| sum=0.020000000001，n=2 | 不中间取整 | 2文；sum=0.020000000000则1文 |

阶梯反例：假设每个调用≤1000 token按0.00001元/token，>1000整个调用按0.00002。两个样本分别900和1100 token：0.009与0.022，均价0.0155→**2文**；先平均1000再计价会错误得到1文。一个样本两次600则0.012→2文，不能合成1200再按长档得到3文。

缓存包含于总输入时按原归一化合同分离互斥数量后计价；token费用已覆盖图片时不再加“张”费用，只有供应商合同明确独立的工具收费组成才追加。负值、分母≤0、超DECIMAL(65,30)或超long金额拒绝发布/写报价，不截断、饱和或改为1文。

## 7. HTTP、事务、幂等与价格生命周期

### 7.1 请求不扩大公开计价控制面

保留`POST /agent/tasks/{taskId}/quotes`和统一信封、Idempotency-Key；data仍仅`expectedTaskVersion`规范十进制字符串与`agentIds`非空数组。不允许客户端提交scopeSha/单价/profile/基准身份作为权威依据。范围来自§2内部读取；每次范围确认/撤销**必推进taskVersion**，因此`TaskQuoteBatches.Intent`继续以taskVersion+去重排序候选集绑定幂等意图，不复制一个容易漂移的第二版本入口。

鉴权/同键异输入先按原批次规则：异输入409；已提交同意图返回原快照（即使后来范围已改变，该回放仅是历史读取，不能作为新范围确认权限）。Web按当前taskVersion丢弃旧响应，确认服务独立核范围绑定。尚无成功批的旧expectedTaskVersion返回409。未确认范围409 REQUIREMENT_SCOPE_REQUIRED；字段错误400；不可见身份/候选沿401/404；真实存储/规格损坏503；不同能力支持情况作为候选UNAVAILABLE，不签假低价。

### 7.2 签发的两个阶段

```text
begin: 原任务根事务读重放/确认范围/目录 → 锁外
read:  批量授权候选与能力映射、登记profile、规格、元数据
map:   每个候选选择唯一成本计划，求scopeShape和桶；无模型/RPC
prepare: 按distinct G个组读取有效基准与已存价目摘要，计算金额
finish: 原任务事务复核taskVersion/范围/资料/候选授权
        → 原安装/配置fence批量锁读并复核采用的profile/spec修订
        → 有序锁已采用基准头，复核epoch/generation/revision/tariff/policy
        → 同事务写候选快照与批次response，任一失败全回滚
```

不在任务锁内扫描历史、解析文件、计算基准或调用供应商。采用旧pin而后台先换价/撤回则409 QUOTE_STALE；固定价准备后新基准出现允许按原准备金额签1文，它没有消费旧实算依据。候选完全不可承办时无价格行，但批次仍完整返回全部请求候选。

### 7.2.1 普通报价范围传递（2026-11-28开发候选）

`TaskQuoteIntentService.Fresh`增加内部`ConfirmedScope`，直接取原任务锁内`CurrentSnapshot.confirmedScope`，`withFacts`保留同一不可变范围；不从正文、旧实验操作或候选配置反推确认范围，也不增加客户端字段。`QuoteFeaturePreparation.localFacts`在原本地事实读取点核对范围与需求修订/摘要一致，损坏抛错；固定资料目录摘要与确认范围不同按Stale处理。finish在原任务根事务、原批次幂等回放之后，比较当前范围与准备时范围，再进入报价writer；范围撤销或替换不得签旧准备结果。

此项只是普通入口到报价准备上下文的真实传递，不是新的费用算法已经启用。后续仍须替换`IndependentTaskQuotes`的旧实验输入选择、`RegisteredGroupQuoteInputs`、`CandidateGroupOffers`写入路径，并完成当前安装/规格/成本路由/发布头锁复核。缺scope的普通旧入口不在本切片凭空生成确认或新增阻断错误；完整切换前不得独立部署。验证证据见tasks。

### 7.2.2 通用候选报价写入（2026-11-28候选验证253项通过，未部署）

原`CandidateGroupOffers.Basis`增加内部`ScopedGroup(scopeGroup, pricingProfilePin)`与`Unavailable`。前者消费已完成授权和成本选择的整单组；后者表示Agent责任层已确认能力不匹配，不是成本数据缺失。prepare仍验证完整候选集合，scope组须与已确认工作项的能力版本及依赖槽位一致；同组键只向原`GroupBudgetQuotes.prepare`读取一次。已确认scope禁止使用旧图片`ComparableGroup`，不能为新范围悄悄签旧schema。

issue复用同一原批次writer：有scope的均价及Missing/发布统计兜底均写`ScopedWrite`，带不可变scopePin；均价依据通过`MeanEvidence.from`核组键、策略及最终金额。实际价格配置pin只作私有追溯，不生成initialIntent或executionBinding。仅锁采用的均价发布pin，随后一次调用原storeOffersBatch；内部原分块/事务保持。不可承办候选不写价格行、响应保持原顺序并返回UNAVAILABLE/CAPABILITY_MISMATCH且无quoteId/金额；全部不可承办时不读基准、不调用价格写入，原批次事务仍由finish保存结果。内部兜底原因不映射成不可承办。

此切片仍须由真实`ScopedGroupQuoteInputs`替换旧实验输入选择后才能在普通入口使用。它不自行证明承办能力、不授予安装权限、不发布研究策略，也不把测试构造的组/profile当成上线数据；上游finish授权/规格锁与基准批准继续待整体接入。新原因的前端业务文案与完整跨端验收也须在最终发布前完成。验证范围以tasks固定候选证据为准。

<a id="single-quote-admission"></a>
**V2.2 单人新接单资格（隔离候选）**。在原意图查回和授权、版本、材料及配置复核之后，仅新批次的获胜事务按当前租户、客户端对拟写价者批读最新托管租期（每批至多 128 人）。复用[托管新工作准入](../agent-economy-marketplace/v0-hosting-rent.md)，不加租约锁，不取代首次签约的加锁复核。明确的能力缺口仍为 `CAPABILITY_MISMATCH`；能计价但暂时不能接单则为 `UNAVAILABLE/CANDIDATE_UNAVAILABLE`，保留原顺序及批次号，金额、quoteId 和 estimateSummary 为 null，不写价格行、不锁未采用的均价。既不披露租约详情，也不因一人到期令整批变成 404。读取错误不是资格结论，事务失败不得部分签发。

同键仍返回当时整批结果，不因现时资格重算；恢复接单后另发新意图。旧价格可查但不能代替签约资格。批次响应以枚举持久化；既有读端不识别新值，向共享存储开放前须先使所有读端及回退版本支持该枚举，未满足不得混跑或回退至不识别版本。禁止重写历史回执。API 与 Web 使用同名完整响应 `billing/task-quote-availability.json` 对照；Web 沿用可重新取价的提示，不默认选无价候选，不替换手选。

**已出价、首次确认前失格**。`POST /agent/tasks/{taskId}/point-and-deliberate` 在签约事务因新工作租期不符或锁定的外部目标无现行接单许可而明确拒绝时，沿用 `409 TASK_QUOTE_UNAVAILABLE`（API 与 Web 对照 `billing/point-quote-rejected.json`），不披露托管或接单状态。外部停接由授权锁给出明确类型，其他入口沿用原冲突语义，不按异常文案识别。只转换写入阶段的明确拒绝，权限、其他冲突和读取故障不能推定为该结果。已提交后回执来源不可用仍按 503 查原，不因后续到期重做准入或预占。Web 仅在首次明确拒绝且原意图成功解除后撤下对应批次，保留手选，等待用户主动取价；未知、历史恢复和已替换批次不适用。

**单人签约的执行身份（V2.2 隔离候选）**。每份新报价按已复核的目标，在原五项报价绑定末尾加入执行身份摘要（规范编码 `E` 的 `SHA-256`，有序字符串数组 `TASK_QUOTE_EXECUTOR_V1`、持有人、绑定编号、接单授权修订；自有无外部授权记 `0`）。首签在既有身份及接单锁下由服务端重建；换持有人、换绑定或停接再开，即使同号同价也不得沿用旧价。仍有资格但与原报价不一致时，按上文 409 拒绝，不产生授权或占款，主动重新取价后方可确认。该摘要不含价格、成本或临时运行配置，不返回客户端，不替代现行资格核对。

旧快照缺此摘要，只能按原五项验证历史记录，不能新签。已成交按原付款人、报价和推荐查原，取消和结算不重做新单准入。先升级所有快照读端和回退版本，再统一切换签发与首签；未满足不得混跑、回退到旧签约逻辑或回填历史身份。无需改表或公开字段。

### 7.2.3 普通scope报价编排与签发复核（2026-11-28，275项通过，未部署）

`IndependentTaskQuotes`对真实`Fresh.confirmedScope`采用新`ScopedGroupQuoteInputs.read`：一次读取权威规格/固定资料元数据并分类，批量获取独立能力事实，再对相关候选读取和解析登记成本报告，选择完整范围profile、去重路线及policy-independent输入，批读已批准策略。单项能力不依赖成本报告；组合必须有完整实际测量，禁止单项并集。缺路线/元数据/桶/策略为成本不足，授权引用丢失、损坏或跨会话报告不兜底。所选策略minSupport传给`CandidateGroupOffers.ScopedGroup`，样本不足签1文而非直接用均价。

[普通范围报价的安装核验](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api199)：`RegisteredPricingProfiles.readScoped` 在准备和签发各自的观察内，以该次完整安装能力核对成本报告所有配置槽位，不为报告重复查询技能授权；先校验同一运行身份和报告原件，再使用通过核验的配置。不能只校验本单要求的槽位，也不能把准备阶段的安装结果用于签发、执行或其他请求。

原finish中先复核任务/范围/资料/授权，再调用`ScopedGroupQuoteInputs.recheck`：锁读相关能力和原生身份、仅采用的报告、ACTIVE规格、采用的路线和策略批准摘要；随后锁采用基准并签价。同次准备没有采用的成本报告/策略后来出现，不改变已准备的1文；相关能力丢失或采用事实变化则409。`FOR SHARE NOWAIT`锁忙映射原Changed/QUOTE_STALE，不无限重试。scope分支不比较无关experimentSha；无scope旧路径暂留，仅为未完成接入期间保留原行为，不是最终兼容方案。

资料目前提供真实fileId@version、MIME、内容摘要及版本，可用于INPUT_COUNT；专业parserVersion/metadataSchemaVersion和值尚无真实生产者，不虚构INPUT_SUM。仍需真实范围上游及SQL/HTTP→预占→派发整链。确认产生的source=SCOPED在当前需求HTTP及Web点将白名单遗漏已定位，API修复候选b99a663211已通过288项（含13项需求服务/HTTP测试），Web候选89810f4已完成worker构建和334通过/2既有pending的定向测试（完整回传及制品摘要已核）；不能用应用端口测试宣称真实普通流程已可用。

固定API候选`2790c253d6211f823c9a0e6cee12265344fbb736`在worker批次`cyf-rb-1123-ordinary-scoped-01`原XML275项通过，0失败/错误/跳过，含10项新真实应用/模拟权威port用例及第11项实际MySQL策略NOWAIT用例；覆盖7/12/1/不可承办、组合、108候选、能力与成本分离、签发复核及重放。分层/fresh JAR通过，含证据回传175.227秒。不是实际普通HTTP或生产FULL证据，未部署。

### 7.3 分阶段规则（必须按表实现）

| 变化 | 签发前 | 已签未确认 | 已确认后 |
|---|---|---|---|
| 需求/资料范围修订 | 旧版本409 | 旧报价不能确认新范围；新版本重报价 | 原成交范围保留，正常修改/重做不加价；全新需求另建事项 |
| 供应商价目、基准/研究统计修订 | pin变更409，新批按当前结果 | **兑现已签金额**，不重查当前均价决定价格 | 原金额结算 |
| 候选访问或执行权限撤回 | 原401/404等 | 禁止确认/执行，不变造授权 | 沿原取消/执行权限合同，不擅改金额 |
| 候选运行配置变更 | finish复核冲突409 | 若仍能覆盖同一范围且权限有效，原价可确认；不能覆盖则明确不可确认 | 新执行实际配置另记；与训练声明不符不入原组，不追补 |
| 临时离线 | 不等Runtime | 不以价格兜底冒充立即可执行，沿原承办就绪规则 | 沿原执行恢复规则 |

报价时的配置版本是定价证据，不是永不允许换配置的执行授权。确认时不为追价锁当前价本/组头；只锁原任务/报价/钱包及原资格记录。实际执行使用自己的精确fence，不将旧报价profile复制为新执行计量证据。

## 8. 数据表、发布/撤回与批量复杂度

### 8.1 Economy复用既有表

保留`economy_budget_group_head/revision/member`与价目epoch、发布批准/研究记录。通用组用新前缀scope-group-1规范摘要，不原地改旧组键。`revision.sum_cost_yuan DECIMAL(65,30), sample_count INT, tariff_sha, policy_sha, evidence_sha`仍足够存均价；**不另建平均用量向量表**。

扩展既有策略JSON：`featureVersion, schema=SCOPED_GROUP_POLICY_V1, specShas[], scopeShapeSha, configurationRuleVersion, bucketDefinitionsSha, minSupport`；minSupport正整数、策略Sha含全部分桶和准入参数。策略内specShas、bucketDefinitionsSha必须与技能发布原件完全一致；研究只验证该声明，不另写一套不同桶。审批/研究原件保留明确TRAIN/HOLDOUT，原始数据仍在受限核算域。新基准manifest使用scopeDigest及规范组事实替代旧向量，样本identity/全部回执不变。

基准训练样本过滤顺序：域及用途批准→事前scope/config一致→终局完整计量→规范化组键精确相等→唯一整单样本修订→同版价本重算。一个已验收事项只计一次n，返工是同一样本的调用增量。元数据改版影响成本维度时重分类新组，不使用不同解析版本混样。

### 8.1.1 通用策略发现与原研究选择复用（2026-11-28开发候选）

最终groupKey包含policySha，不能反过来只靠最终groupKey查询采用哪个policy。新增Economy core `GroupMeanPricing.ScopeInput(scopeShape,bucketIds,configSemanticSha)`，其key按规范E编码`{schema:"scope-input-1",scopeShape,bucketIds,configSemanticSha}`后取SHA256；不包含featureVersion/policySha、价本、owner、任务或安装身份。范围形状与桶沿原ScopeGroup约束，配置摘要来自本次真实完整解析配置；它只是索引身份，不是批准或能力证明。`ScopeGroup.input()`复用同一值；旧scope-group-1编码与461字节测试向量不变。Agent `ScopedCostInputs.input`及`ScopedPrepared.input(candidate)`只在范围分类和所选路线完整时提供该值，无需填伪policySha。

`GroupMeanPricing.ScopedPolicy`固定featureVersion、唯一排序specShas、scopeShapeSha、configurationRuleVersion、bucketDefinitionsSha及正minSupport。`bucketDefinitionsSha=SHA256(E({schema:"scope-bucket-definitions-1",specShas:排序唯一规格SHA集合}))`：每份不可变规格SHA已承诺全部业务声明和桶，因此该值承诺所采用的完整声明集合，不再接受任意独立桶摘要。策略SHA编码上述全部字段及schema=SCOPED_GROUP_POLICY_V1，minSupport规范为十进制字符串。采用时要求scopeShapeSha和规格集合与实际输入完全相等；不由报价器决定minSupport或生成批准。

原`economy_budget_group_study`显式迁移增加可空`scope_input_sha CHAR(64) CHARACTER SET ascii COLLATE ascii_bin`及唯一索引`study_by_scope_input(tenant_id,client_id,scope_input_sha)`。旧行保持NULL；不改历史groupSha、批准原件或原插入/删除/撤回触发器。迁移资源`db/economy-group-study-scope-v1.sql`保留一次性显式ALTER原文；新增`ScopedGroupStudySchemaInitializer`沿原EconomyConfiguration、`schema-maintenance`及既有`economy.usage-cost.schema-enabled`装配，不增加受理/报价开关。原批准/研究基础表必须先按现有维护步骤安装；缺少基础表明确失败，不凭空创建研究或批准。普通应用profile不执行该DDL。

维护在同一JDBC连接持有`cyf:scoped-group-study-v1`命名锁，先检查原表引擎、域与摘要字段、原主键/批准索引/FK，以及已存在scope列和新唯一索引；错误结构在新增任何列之前失败，不自动删除或改窄历史数据。域字符集与唯一索引检查防止同域多份选择或身份比较变化，FK检查防止批准引用被隐式级联改写；无关新增列不作为失败理由。合法部分迁移只有列时补唯一索引，完整状态重复运行不写数据；列的物理位置不参与判断。MySQL分步DDL不声称跨语句事务原子，异常释放命名锁、保留现场，下次重新预检续作。新字段全NULL，不回填group/批准、修改触发器或操作钱包。

候选`03a28f2c6319baae79a7a271e74b97bc740917c3`已在指定worker批次`cyf-rb-1123-study-schema-01`通过292项，0失败/错误/跳过，含15项真实MySQL策略测试：原策略MySQL夹具已改走实际初始化器，新增部分列续作/重复运行/原件与触发器不变、错误索引先拒绝、列及原结构漂移不破坏修复、两个实际连接等待同一命名锁后串行收敛。分层、fresh JAR及sourceUnchanged通过，含证据回传211.129秒。生产只读目录核验确认原三张研究/批准/组头表存在、scope列与索引尚未安装；未执行生产DDL或部署。完整证据见tasks。

Economy内部`ScopedGroupPolicies.read(domain,inputs,lock)`按输入key去重排序，每128项沿上述索引读取原选择与批准原件，空输入零SQL；不读成员或用量历史。缺选择或已撤回返回缺项，原件SHA/域/策略/组/输入不符、重复返回或损坏报SCOPED_GROUP_POLICY_CORRUPT，不能签1文掩盖。锁读要求调用方已有事务，使用FOR SHARE NOWAIT，供普通报价finish复核采用的批准身份；锁忙由上层按原事务冲突处理，不无限重试。

私有批准原件purpose=SCOPED_GROUP_HOLDOUT_RELEASE_V1，包含tenant/client、approvalRef、不同的protocolSha/evaluationSha、完整ScopedPolicy与policySha、inputSha/groupSha、scopeShape/bucketIds/compatibleConfig及holdoutCases/estimatedCases/actualSum/absoluteErrorSum/positiveCostP90RelativeError。最多1MiB，严格重复键/未知字段/缺失字段/null/隐式转换/尾随内容拒绝；验证完整覆盖、WAPE≤25%、P90≤50%。全零实际成本只允许绝对误差0，并以P90字段0明确表示没有正成本总体，不虚造相对误差分母。这里只核已经批准的原件，不执行拟合、不产生留出数据或发布授权。

内部维护`select(domain,input,approvalSha,expectedApprovalSha)`只消费现有未撤回批准，不增加HTTP或批准写接口。原授权维护事务先锁批准原件再锁scope selector：相同选择幂等返回，非相同必须匹配expectedApprovalSha（NULL表示原不存在）；替换沿原delete+insert，两次触发器使旧/新组失效，失败整事务回滚。原批准字节与历史修订保持。普通应用不能以调用该方法替代维护授权；普通报价finish已按§7.2.3采纳；正式维护消费者与通用后台重算仍未完成。

**2026-11-28维护消费者补齐（候选，未测试部署）**：复用隔离的`SharedBudgetEnrollment`，保留`--register-approved APPROVAL_SHA256`，增加`--select-approved APPROVAL_SHA256 --expected-approval NONE|PREVIOUS_SHA256`。参数只接受现有原件摘要；显式NONE表示预期未选择，拒绝省略预期值、任意JSON及force。固定tenant/client仍来自进程维护配置，不能从CLI覆盖。CLI只解析调用；`DatabaseScopedGroupPolicies.selectApproved`在Service层开启事务，按已验证批准原件推导ScopeInput，并与原select复用同一锁序、CAS、幂等和替换逻辑。原在线端口保持MANDATORY，不增加公开HTTP、批准导入、DDL、调度器或费用支出。风险与失败范围：防止误替换当前策略及把撤回/跨域/损坏原件投入报价；失败整事务回滚，原件和训练成员不变。测试入口为`SharedBudgetEnrollmentTest`的参数/隔离装配和`DatabaseScopedGroupPoliciesMySqlTest`的真实MySQL维护选择、幂等/CAS/回滚/撤回/跨域用例。这只补策略选择调用，不代表原件准备、基准数据和全链路已完成。

独立Python编码向量：§4.4相同形状/配置与short桶的scope-input-1 key=`630f84f7665f428d88d1ea249f9c473c5910f03b6a55e8174ff05bb0dd849c99`。候选测试覆盖真实MySQL选择/替换/回滚、撤回与锁等待、129项两批索引读取、历史NULL选择保留、严格原件及全零留出规则；候选`488582fba58dbe4a9f2803b5e30ac6da499c29c8`在指定worker原XML264项全部通过，含10项真实MySQL策略测试、分层与fresh JAR；完整证据见tasks。未迁移或部署生产，不等同正式维护入口、普通报价或后台发布已接通。

### 8.2 状态机与锁序

沿原`DIRTY→BUILDING→ACTIVE`，确定性缺依据转WAIT_INPUT；暂时故障RETRY，租约claim/generation防旧worker回写。源样本/授权撤回在原事务反查成员并推进组generation、清active_revision；价目变更锁域epoch并使受影响组DIRTY。发布短事务按域→组头顺序比epoch/generation/claim/租约并插入不可变修订，CAS不等于1整事务回滚。不在锁头后反向申请源样本锁。

签价原任务根→原安装身份fence/成本配置→有序基准头→私有报价/批次；后台只处理源/域/组，不反向锁任务或运行身份。确认沿原任务→报价/钱包，不重新争用基准头。采用原死锁/锁忙整事务重试语义，不新增无限重试。原样本注册与撤回交错必须真实双连接验证。

规格撤回使其成本映射不可新签，scope确认历史和已签价仍只读；撤回执行能力由原技能权限语义处理。不得删除旧报价引用的不可变规格/组修订，发布回退不得使旧worker重新发布旧代数据。

### 8.2.1 付费scope样本发布登记与撤回身份（2026-11-28开发候选）

`GroupPublicationEnrollment`不再把批准中的`sampleId`与`manifestSha`强制等同。原`GROUP_AGGREGATE/TRAIN`发布批准、原件SHA、域/所有者/任务/案例、review原件和确切evidenceRevision仍必需；这不是付款批准自动转共享批准。案例锁读返回原manifest，由`TaskBenchmarkAdmissionService.decodeScoped`同一严格codec解码`SCOPED_BENCHMARK_V1`，核真实TRAIN用途、scope组、策略及完整任务身份。HOLDOUT即使另有声称TRAIN的发布批准仍不得登记。

原`GroupBaselineMaintenanceMapper.lockScopedSample`按真实sampleId读取原ACCEPTED样本，绑定原quote及同付款人的HELD或CAPTURED charge；不要求结算后仍HELD，不接受退款后的RELEASED。要求样本scope/shape/group/policy、需求/资料/feature摘要、不可变报价scopePin和Agent与批准原件精确一致。报价仅证明原付费范围/候选绑定，不提供实际执行配置或用量。旧无scope基准继续使用原无quote身份关系，不用宽松新分支伪造通用样本。

登记仍只创建原组头与成员或标记为待重算，不发布均值；同批准、同证据重放不推进generation。实际闭合成员、完整用量、严格验收及组配置一致性仍由原后台读者核验，不能用登记通过宣称样本完整。

已发现旧案例撤回触发器只将manifestSha当sampleId反查，不能撤回新付费sampleId的组；新增显式迁移`economy-scoped-group-source-invalidation-v1.sql`通过附加FOLLOWS触发器按原域/任务/所有者/manifest引用失效新身份的组，旧触发器全程保留，不存在DROP/CREATE保护间隙；另覆盖四个scope样本字段变化。迁移只维护原失效体系，不写批准/样本/金额，不等同已执行生产DDL。原历史迁移保留，生产安装前须核实迁移前置和顺序；本切片未独立部署。

固定候选`a7ebd7b66d0a0508ebca14322cfdad80363e086e`在指定worker批次`cyf-rb-1123-scoped-publication-api-02`原XML390项全部通过、0失败/错误/跳过；含4项新增真实MySQL登记/撤回用例及2项原登记/撤回回归，分层/fresh JAR/sourceUnchanged通过，含回传211.584秒。首批2个失败（旧无schema原件的Jackson3缺省读取、合成ACTIVE夹具缺tariff）保留，修复后重新固定候选复验；新用例中的review/closure为合成fixture，不冒充真实验收。通用完整样本读者、策略维护/整单重价发布尚未接通，本节不能作为整体上线证明。

### 8.2.2 通用付费样本实际用量读取（2026-11-28开发候选）

`BenchmarkSampleEvidence.measureScopedReviewed(task,sampleId,caseId,manifestSha,terminalFact,reviewSha,decoder)`使用真实付费sampleId与独立manifestSha，不复用旧sampleId=manifestSha假设。`ConfirmedSampleEvidenceReader`要求调用方已有事务；后台实际消费者应在原`GroupReviewedUsage`的REPEATABLE_READ事务中调用，使原件、闭合成员及全部记录处于同一快照。此端口本身不批准共享、不发布均值，也不启动执行。

`reviewedScopedBenchmark`沿原case/review原件SHA、未撤回状态、ACCEPTED生命周期、completed closure、已验证membership及确切成员数/修订/集合摘要读取；同时核验原quote和同付款人HELD/CAPTURED charge。新ASCII scope摘要与JSON提取值按二进制字节比较，不依赖跨字符集隐式排序规则。Java消费原严格ScopedManifest codec，再核scope/shape/group/policy/需求/资料/feature及quote scopePin。报价仅用于原付费绑定，实际测量不从quote派生。

成员按原receipt membershipRevision、记录按recordId分别64条keyset分页；LEFT JOIN保留缺失执行/采集，不能INNER JOIN静默少算。记录只采纳原associated head，并携带完整revision前缀计数。此读取位于样本MVCC事务内，不调用原传播级别NEVER的在线projection.page。成员数不符、采集版本落后、不完整、实际配置混用时只返回非MATCHED及空操作列表，不返回已算出的部分成本。

Agent责任层新增`NativeScopedSampleCapture`，由原`NativeSampleResponseDecoder.openScoped`消费。它从原`PersonalWorkspaceExecutionDao`/`SkillExecutionDao`读取同owner/task/agent/execution/run的协议6准入、采集承诺、不可变技能snapshot及原执行binding；复算snapshot SHA，沿原SkillManagementCodec核binding与实际scope/grant/包身份。技能包语义采用原packageSha，不用当前installation状态或包树摘要冒充。逐原始记录复算evidence SHA，复用`NativeCaptureCoverage`核已关闭集合和实际配置；父调用复用原token decoder，子工具复用原来源适配器及started/terminal账本。图片专用回执解析只存在于原来源适配层，不进入Economy通用分组/价格算法。

`ScopedCapture`输出独立实际measurement SHA和`ScopedOperation(resource,operation)`；resource保留kind/component/namespace/modelOrTool/normalizationBasis完整身份，operation保留member/capture/record/source修订和真实计量。实际measurement由PLAN观察配置及原授权技能包集合计算，与批准manifest的compatible measurement比较。未使用当前价格、安装、quote配置或Runtime RPC拼造实际证据。

**议事逐回合观察与整单完整性分离（2026-11-28修正）**：`runClaimedDiscussion`/`TypedInspectionProfileRuntime.openDiscussionAdapter`接收原durable inbox已绑定的BOOTSTRAP或DELTA文本回合；DELTA必须存在同conversation私有HOME和binding，原`requireContextThread`在turn/start之前继续核验后端engineThreadId。缺少原生历史只返回原`CHAT_CONTEXT_BOOTSTRAP_REQUIRED`，不创建空会话执行增量输入。每轮使用其原turnId/dispatchId/contextHash生成独立capture，上一轮引擎退出、egress关闭及watermark封存后才释放conversation占用；不会复用前一轮usage记录、重放前一轮模型调用或从当前报价补写原件。仍不支持由此入口处理附件、多成员议事或替换dispatch；API准入/替换成员尚未整体接通，不能单独开启生产准入。

`textTokenProtocol`只表示固定引擎和Responses文本用量适配器可以解析**这一请求的数量**，不表示事项完整成本已成立。原`CHAT_SOURCE_UNVERIFIED_V1`议事保留该整体失败语义，但不应因此丢弃已经由实际请求/响应证明的文本token。`requestCostScope`对`text.format`仅支持明确的text/json_object/json_schema文本输出；JSON schema中的属性名称是输出约束而非工具调用或附件。未知输出类型、额外语义字段、真实图片/音频输入、供应商工具、没有来源绑定的工具历史仍拒绝数量归一化。没有账单身份仍保留`BILLING_IDENTITY_UNKNOWN`，不推断渠道/费率。`metered-capture-closure`和API整单资格**不随数量修复放宽**；当前议事仍SEALED_INCOMPLETE，不能当训练样本、完整成本或零成本。

代码验证入口沿既有`juyiting-typed-runtime.test.mjs`的真实固定引擎/本地TLS夹具：连续两轮使用同一个原生thread，各有一个独立请求预写和响应原件，关闭后仍明确不完整，恢复只封存不再调用模型；`typed-inspection-profile.test.mjs`覆盖DELTA缺状态、占用、来源watermark；`metered-gateway-compatibility.test.mjs`覆盖结构化文本及未知/多模态/工具历史拒绝。数量归一化候选e3b6c48已在指定worker独立验证：1034项中1024通过、0失败、10跳过，213.437秒；两轮真实引擎夹具各自归一化12输入/0缓存/3输出token并保留整体不完整。已普通fast-forward合入develop，未部署；精确状态沿tasks，不把观察级修复称为C2全部完成。


**验证及未完成边界**：首批`cyf-rb-1123-scoped-reader-api-01`保留失败，4项原生适配测试通过，3项新MySQL读者测试因JSON utf8mb4_bin与scope列ascii_bin比较触发1267失败。修正候选`3682b83b8b6578d6205cb62503a786a7b4c5d301`在原远端批次`cyf-rb-1123-scoped-reader-api-02`完成，原XML397项通过、0失败/错误/跳过；4项新原生适配测试、3项新真实MySQL读者测试均执行，分层/fresh JAR/sourceUnchanged通过，含回传239.331秒。原失败不改写，完整证据见tasks。新MySQL夹具使用真实付费sample/quote/charge/SQL/事务和两执行各65记录验证分页，review/closure及decoder输入仍为显式合成fixture，不代表真实HTTP执行或生产验收。

上述397项读者切片当时尚未把`GroupReviewedUsage/SharedGroupMaintenanceService`切至该新端口；后续消费者见§8.2.3。集成必须保持完整资源键：旧`MeasuredTaskRepricing.Reference.byKind`只按kind/component选费率，不能表示同类不同模型/工具；不得丢掉namespace/model、覆盖映射或选择最低价。需沿现有计价器扩展资源键费率快照、通用研究批准消费及整单发布消费者，再用真实数据库事务证明闭环。当前读者仅支持付费scope源，赞助scope消费仍待其真实授权执行通路一并补齐；不把本切片称为整个后台已接通或可单独上线。

### 8.2.3 完整资源身份的后台整单核算消费者（2026-11-28开发候选）

原`SharedGroupMaintenanceService`按已批准研究原件purpose选择通用scope消费，沿原worker、租约、重试、发布事务及表，不创建新调度器。`GroupStudyPolicy.readScoped`复用严格批准原件解码，核对policy/group，提取compatibleConfig内measurement与后端routes；实际引用集合必须精确一致，TOKEN归一化依据必须相同。批准原件读取有1MiB边界，不由worker生成批准或降低minSupport。

`GroupReviewedUsage.readScoped`在独立REPEATABLE_READ只读事务内核批准、固定成员及原manifest/review，调用§8.2.2的`measureScopedReviewed`，保持付费sampleId与manifestSha分离。只采纳MATCHED且成员/修订/终局身份一致的整单结果；完整资源引用及调用来源修订进入usage摘要。通用消费者不再要求必须存在图片父子调用；原专用资源适配器仍负责实际来源证明。

`MeasuredTaskRepricing.ResourceReference`按完整`CostRouteReference`保存费率，`ResourceFact`保留资源及原Fact。真实operation归组后，逐资源复用原完整收费组成与TOKEN/UNIT/ZERO算法；同类不同模型/工具不得覆盖映射，相同实际operation发生资源冲突或收费组成缺失则拒绝。相同回执去重，两次真实调用独立定阶梯。`GroupTariffSnapshot.Scoped`按完整资源身份排序编码价本并生成摘要，原费率字段、单位及阶梯全部保留。

`TaskReferencePricing.freezeScoped`由原`DatabaseTaskPricingService`实现；原`GroupTariffReader.freezeScopedBook`一次一致性事务核域epoch并冻结整组价本。所有样本共用这份快照。`GroupBaselinePublisher.calculateScoped`逐整单重价后累加，核样本唯一性、minSupport及DECIMAL/文金额边界；保存scope-group-roster-1证据，沿原publish事务复核epoch/generation/claim并发布，不修改已签报价或钱包金额。

本切片的真实MySQL回归使用实际付费样本、原查询、事务、核算、发布和撤回；研究/复核/关闭原件为合成fixture，仅原生decoder被替代。两种模型同kind/component的费率隔离测试不证明实际原生执行已支持任意多模型组合。赞助源、真实HTTP/原生采集联合闭环、独立精度和生产FULL仍未完成。候选验证结果以tasks固定批次原XML为准；本节不作为已部署证明。

候选`71640a2f97858319161412468f6a7197598fb1e2`已在指定worker批次`cyf-rb-1123-scoped-worker-api-03`通过413项、0失败/错误/跳过，分层与fresh JAR通过，含回传211.155秒。原两次测试夹具编译失败保留，未部署。精确来源、原XML审计及覆盖限制见tasks本轮记录。

### 8.2.4 赞助样本的资金原件、实际用量与聚合发布（2026-11-28开发候选）

`ConfirmedSampleMapper.reviewedScopedBenchmark`及`GroupBaselineMaintenanceMapper.lockScopedSample`分别沿原MVCC读者/发布登记事务支持两种原始资金来源：有quote必须匹配同付款人HELD/CAPTURED charge；无quote必须匹配本域/owner/task的**ACCEPTED**赞助记录，且不存在任何普通charge。ACTIVE或APPROVED不算已验收赞助来源；取消不进入整单训练。NULL quote自身不能证明免费或已赞助。原manifest/review/closure/membership和scope修订检查保持。

同一`ScopedSampleFunding`负责两处的原件绑定：统一复算scope feature摘要；付费核不可变quote的scope/agent；赞助核sampleId=manifestSha、赞助原件SHA、严格原件解码及task/case/manifest/agent。赞助SHA/JSON解码复用`TaskBenchmarkAdmissionService.decodeSponsorship`，与实际激活/结算读取共用，未知字段/缺字段/隐式强转/重复键及超过1MiB拒绝，不从当前报价或Runtime补证据。原件损坏与合法缺来源分开，不改写原资金记录。

资金来源成立后，两种样本走同一个`measureScopedReviewed`成员/记录分页、原生证据适配、完整资源核算及GroupReviewedUsage/后台发布。不新建赞助算法或价目表。聚合仍须独立TRAIN及发布批准；赞助支付资格不授予共享历史权限。

显式增量迁移`db/economy-scoped-sponsor-source-invalidation-v1.sql`在已有赞助/组表及原source失效迁移之后执行，新增group_member_source_task反查索引和赞助update/delete触发器。原资金authority字节/SHA/域/任务/状态改变或删除，在同一数据库事务清对应组active_revision并推进generation；正在计算的旧worker不能发布。触发器不解析可能损坏的原件JSON，不DROP旧触发器。withdrawn单独改变仅阻止将来激活，**不抹除已验收历史支出**；禁止共享依旧撤回原聚合批准或review，不能混用两种撤回语义。迁移不创建批准或回填样本，尚未在生产执行。

新夹具通过真实sponsorScope创建无quote样本，再沿真实settleSponsorship验收；不把付费行事后改名成赞助。SQL/核算/发布/失效为真实实现，review/关闭集合/实际decoder仍是明确合成数据。Agent侧追加实际验收/取消服务回归，验证原赞助结算与幂等无钱包流水；测试定义和实测结果分别记录在tasks，不作为外部供应商HTTP或生产FULL证明。

实现验证：固定API `ccec2d7d885d971819a6b2e1ea6c2b517c455328`，指定worker批次`cyf-rb-1123-sponsored-source-api-01`原XML433通过、0失败/错误/跳过；含Economy MySQL40项及Agent资金事务24项。归档摘要、源码身份、fresh分层/bootJar和sourceUnchanged已核验，含回传275.359秒。准确范围及证据见tasks；无生产DDL/部署，不将合成decoder夹具当真实HTTP闭环。

### 8.2.5 原基准维护入口的原件导入（2026-11-28，开发验证中）

`cn.jia.maintenance.SharedBudgetEnrollment`增加 `--import-approved <SHA256> --objects <绝对私有目录>`。仍是原维护入口的单次操作，不新增HTTP、worker、自动审批或配置开关。`--select-approved`、`--register-approved`保持独立显式操作；导入成功不等于选择策略、登记样本或发布价格。生产原件必须已有真实授权/复核与来源，不得把合成夹具当已执行基准、把缺失用量当零或伪造研究结果。

代码责任：`starter`只解析命令、读取已固定文件和环境固定tenant/client；`economy-service/BudgetOriginalImport`拥有单事务的原件类型验证与重放判断；`economy-mapper/BudgetOriginalImportMapper`写既有原件表。导入服务不标`@Service`、不进入正常应用扫描，只由已有隔离维护Context显式装配。无远端请求、无模型调用、无在线历史扫描、无DDL或调度器。

文件输入采用目录0700、固定64hex文件名、普通文件/不跟随符号链接、严格UTF-8及1MiB读取上限，先核字节SHA再开维护Context。保存原始JSON字节，不先重新序列化再伪装原件；重复键/未知字段/尾随值/缺失字段/隐式类型转换拒绝。失败不打印原件正文或数据库异常中的私有输入，只返回失败类型。文件存在及摘要正确仅证明字节一致，**不证明外部批准或实测真实**。

| 原件 | 输入判别/必要绑定 | 目标与状态 | 不发生的动作 |
| --- | --- | --- | --- |
| case | `schema=SCOPED_BENCHMARK_V1`；沿`TaskBenchmarkAdmissionService.decodeScoped`复算scope/group；环境域与task/case唯一；新导入不得已有charge/sample/member receipt/capture | 原`economy_task_benchmark_case`原文/SHA；双唯一键冲突拒绝 | 不调用confirmScope，不产生样本/报价/派发 |
| sponsorship | `schema=benchmark-sponsorship-v1`；严格原件解码；引用的未退役case原文/SHA、task、caseId、agent一致；无旧活动 | 原`economy_task_benchmark_sponsorship`，仅新建APPROVED | 不激活资金、不消费额度、不生成初始intent/assignment；实际激活仍由原task根事务核真实scope/config/action/intent和活动 |
| review | `schema=benchmark-review-v1`，`decision=ACCEPTED`；有效case原件，真实ACCEPTED样本、已闭合closure、已验证terminal membership的fact/count/revision/setDigest全匹配；样本ID由后端关联获得 | 原`economy_task_benchmark_review`原文/SHA | 不改变sample_state/coverage、不自动判成本完整；原证据读者仍核全部成员与用量 |
| study | `purpose=SCOPED_GROUP_HOLDOUT_RELEASE_V1`；沿原`DatabaseScopedGroupPolicies.decodeOriginal`核域、组/策略/输入、完整留出覆盖及原误差门槛 | 原`economy_budget_publish_approval`原文/SHA | 不生成protocol/evaluation，不调整门槛、不自动select |
| aggregate | `purpose=GROUP_AGGREGATE`、`split=TRAIN`；严格字段解析并复用原`GroupPublicationEnrollment.decode`；固定环境域 | 同原approval表 | 不登记组、不读取/补造成本；register仍核原case/review/sample/funding |

所有类型只INSERT，不提供UPDATE/DELETE/force。相同原文/SHA可以幂等重放；退役/撤回或同case/task不同原件冲突拒绝，不复活历史授权。资金已ACTIVE/终态时相同原件重放不重置state。唯一键竞态只在实际原件相同且未撤回时认重放；死锁等瞬态错误向调用者返回，不能无界内部重试。导入case/资金时的无活动读取不是派发授权；真正准入仍在原task-root锁下独立复核，不能借维护导入绕开。

验证入口：原`:starter:hostingRentMaintenance --tests '*SharedBudgetEnrollmentTest'`与原`:economy:jia-economy-service:taskQuoteRegression --tests '*BudgetOriginalImportMySqlTest'`，覆盖私有文件/损坏摘要/超限/非法UTF-8/软链接、固定域、原文重放、双键冲突、撤回、事务回滚、并发、不得补录已启动任务、资金不激活/不重置、review来源缺失/成员变更/关闭不完整。测试中的原件和终态是隔离MySQL夹具，不进入生产，也不算真实留出精度。其余既有策略选择、登记/撤回测试随候选执行。

**仍需实际完成**：真实confirmed scope来源、能力安装/路由配置、真实计量闭合、实际case执行与复核、独立study原件生成及真实原件导入/选择/发布。此入口补齐原件维护写入，不代表C1/C2或C3整个初始化、普通事项新算法、生产FULL已完成。

### 8.3 在线规模约束（N候选、M工作项、G去重组、H历史样本）

- 请求内规范范围一次；规格按唯一版本批读，已验证不可变规格可按SHA缓存。元数据按唯一文件版本批读。设P为每候选profile上限、B为每规格桶上限、K为每桶维度上限、F为全部工作项输入引用数，采用有界线性匹配时成本分类上界为O(N×P×M + M×B×K + F)，范围分桶跨候选复用；基准批读行数O(G)，不得O(H)。仅当P/B/K和输入规模固定时才可简写候选映射O(N×M)。规格初次发布的桶对重叠检查O(B²×K)，不在每候选重做；不可变规格缓存未命中加载成本单独报告。P/B/K沿发布/登记报文界限限制并纳入容量测试，不假定任意规模恒定耗时。
- 配置/规格/基准按原128项批读，组准备及finish复核各至多ceil(G/128)批查询；不在在线路径读member或逐调用回执。其他授权SQL沿原批量路径，不将上述局部界限冒称全请求SQL数。
- 快照保存范围引用/摘要及成本依据，不复制整份范围/规格JSON到每候选。原32行/1MiB分块写报价，小快照108候选至多4次报价INSERT；批次与其他写另计。
- 仅复用请求内去重及不可变SHA缓存，不跨用户缓存私有response；变更先更新权威状态，缓存不是授权来源。


### 8.2.6 通用实测观察导出与离线整单研究（2026-11-28开发验证，不代表初始化完成）

为消除原`FrozenCalibrationStudy`只能消费旧图片实验结构的问题，在**既有维护进程和离线研究命令**内扩展，不增加HTTP、调度器、运行时调用或审批系统。原图片研究仍按原格式读取，不将历史图片结果转换成通用结果。

- `BenchmarkSampleEvidence.freezeScopedReviewed(Task, Revision, Pin, Decoder)`由`ConfirmedSampleEvidenceReader`实现，独立REPEATABLE_READ只读事务复用真实资金、case/review、terminal、完整membership、实际配置和逐来源采集读者。固定sampleId/证据revision及manifest/review/fact；失效、撤回、缺成员、混合配置、未闭合成本均不导出部分结果。它不创建批准、用户确认或可收费事实。
- `FrozenScopedBenchmarkObservation`的schema为`scoped-benchmark-observation-v1`，保留`source{sampleId,revision}`、`pin{caseId,manifestSha,fact,reviewSha}`、数据库`featuresAt/observedBy`、逐字manifest/review、MATCHED assessment和完整`operations[]`。每行包含完整`CostRouteReference`与`ProjectedTaskOperation`的成员/capture/record/修订/真实operation及精确数量；不输出供应商正文、不存预测token或历史报价。UNIT数量沿原十进制字符串投影，不经过binary64。TRAIN/HOLDOUT、范围和配置保留在原manifest中，不由导出命令改选。
- 既有`SharedBudgetEnrollment --export-reviewed REQUEST_SHA --objects PRIVATE_DIRECTORY`读取摘要固定的`{task,source,pin}`请求，域必须等于进程固定tenant/client。原私有目录/字节SHA/有界UTF-8读取规则继续适用；仅显式装配现有原生decoder、workspace/skill DAO及Economy读者，无扫描worker/DDL。结果0600临时文件fsync后以不可覆盖的摘要文件名发布，完整相同回放允许，不覆盖冲突或跟随目标软链接。输出仅摘要；错误不打印私有请求/原件内容。
- `TaskTariffBook.ScopedBook{version,rates[]}`保留完整资源键和TOKEN/UNIT/EXPLICIT_ZERO有类型费率。`encodeScoped/scoped`供离线研究冻结/重放，拒绝重复资源，`GroupTariffSnapshot.capture(ResourceReference)`复核整本实际费率摘要；所有TRAIN/HOLDOUT用同一价本，不能各自取当前价后混算。
- 真实价本生产者复用`SharedBudgetEnrollment --export-scoped-reference REQUEST_SHA --objects PRIVATE_DIRECTORY`，请求与观察导出相同。`ScopedBenchmarkReferenceExport`先取得真实已复核观察，然后复用`GroupStudyPolicy.scopedRoutes`（从原readScoped抽出，规则不变）核对manifest兼容配置的测量引用与完整路由一一对应；在一个REPEATABLE_READ只读事务读取原domain book_epoch和当前价格表，调用既有`TaskReferencePricing.freezeScoped`。输出观察、`ScopedBook`及`Provenance{schema=scoped-reference-source-v1,scope,groupSha,observationSha,bookEpoch,referenceSha,tariffSha}`三个摘要固定文件。研究只使用一次选定的价本，不为每个样本重新取价；首次研究允许尚未登记任何组的域没有epoch：此时只读价本version为`scoped-reference-unpublished`，`Provenance.bookEpoch`为真实`null`（Long），不猜0、不提前写domain/组/发布批准。已登记域仍绑定其真实epoch；路由/当前费率缺失继续拒绝，不接受调用方填充值。域epoch只影响发布，不得反向成为事前研究的注册前置。源资格冻结与价本冻结分别留证，不宣称导出后资格永远有效，也不创建发布批准。此扩展候选`21895d7d66`在worker `cyf-rb-1123-scoped-reference-01`181项实际通过，0失败，含证据返回130.227秒；包含真实MySQL当前费率/原始路由/读者/完整资源核算以及隔离维护装配，执行来源decoder仍是明确测试替身。已fast-forward合入远端develop，完整包只在worker，未安装，不代表实际Runtime采集或生产报价通过。
- `FrozenScopedGroupStudy.Plan{schema= scoped-group-plan-v1,scope,operator,referenceSha,tariffSha,groupSha,train[],held[]}`：TRAIN行为`{observationSha,family}`；HOLDOUT行为`{manifestSha,family,featuresAt}`。原`GroupBudgetStudyCommand`增加`scoped-forecast`（与forecast相同位置参数），只读TRAIN观察和HOLDOUT预登记manifest，不读HOLDOUT结果。核同域、完整相同组、任务/sample唯一、minSupport、跨集合family独立、全部TRAIN观察早于HOLDOUT特征，逐完整事项重价并复用`GroupMeanPricing.amountWen(sum,n)`生成固定报价。
- `scoped-compare`复用compare位置参数，读取独立保留的forecast及`Outcomes{schema=scoped-group-outcomes-v1,forecastSha,members[{manifestSha,observationSha}]}`；完整连接预登记HOLDOUT roster，不允许漏项、重复、错manifest、错特征时间、用TRAIN冒充HOLDOUT或替换预测。重放一致仅为内容佐证，**不能证明预测真实生成时间**。`Report{schema,planSha,forecastSha,outcomesSha,eligible,measured,actualSum,absoluteErrorSum,errors}`复用原精确配对误差；零成本分母明确为null，不补造相对误差。
- 该报告是描述性验证材料，不自动生成`SCOPED_GROUP_HOLDOUT_RELEASE_V1`批准、降低误差门槛、选择策略、登记共享样本或发布价格。实际运行仍需要真实原件、足量已闭合实测、独立预登记/留出及经过核对的真实价本。输入内容摘要不是审批签名，也不能把手写或测试fixture成本变成真实执行证据。

验证状态：导出候选`a359284380`在指定worker批次`cyf-rb-1123-scoped-export-02`156项通过、0失败，含证据回传130.184秒；包仍在worker，未回传安装/未部署。其前一批因转错任务ledger导致源码pin不匹配，在编译前拒绝，原失败保留。后续通用研究候选`1b19db807e`在指定worker批次`cyf-rb-1123-scoped-study-01`180项通过、0失败，含证据回传126.991秒；合成非图片/组合/小数/零成本用例只验证实现，不能称真实预测精度或普通事项报价通过。


## 9. 代码级改动清单与边界

源码根为上述固定API工作区；以下拟新增类型放所属模块，不让API/mapper反向依赖service。

| 入口 | 具体改动 |
|---|---|
| Agent API `AgentTaskRequirementSnapshotService` / service impl / current store / schema initializer | 加§2内部Command/Record、confirmScope/readConfirmedWithinLockedTask；扩列；taskVersion同事务递增；旧摘要只读支持 |
| 技能service/mapper | capability规格与skill版本绑定的发布/读/撤回；声明结构验证只在发布/装载责任层实现；候选适配读取其结果 |
| Agent API `NativePricingProfiles`、`PreparedRuntimeEpochFence.report`、Runtime注册生产者 | 通用COST_PROFILES_V1，scopePattern、安装映射及实际策略；移除新读路径edit/generate及两行上限的业务特判；认证/序列保护保留 |
| `RegisteredPricingProfiles` | 同一表批读通用配置，保留已授权主体过滤、摘要、epoch/seq复核；不移入Economy |
| `QuoteFeaturePreparation` / `RegisteredGroupQuoteInputs` | 前者读取确认范围和现有元数据；后者改为`ScopedGroupQuoteInputs`（Agent service），不再以运营experiment指针作为普通报价唯一输入；实验仍保留隔离入口 |
| `GroupMeanPricing`（Economy core） | 新增`ScopeGroup/CostDimension/BucketMatch`纯函数；移除新算法对三值Dimension/supportsImage的依赖；单一整数文换算继续用CnyAmounts |
| `CandidateGroupOffers` / `IndependentTaskQuotes` | 每候选一完整scope组；区分能力不支持和成本不足；批量prepare/finish不破坏默认推荐排序 |
| `TaskBenchmarkAdmission` / service、Agent `ScopedBenchmarkEnrollment`（拟增） | §5通用manifest、prepareScopedPaid/sponsorScope、reserve同一样本及首执行复核消费者/事务回归；不可仅新增API没有调用点 |
| `GroupStudyPolicy/GroupReviewedUsage/GroupRosterSnapshot/GroupBaselinePublisher` | 通用scope归组，完整整单逐调用重价；原授权/租约/CAS/撤回复用 |
| `TaskBillingService` / impl / `EconomyTaskBillingMapper` | 新scope quote schema、保存范围pin、reserve校验、批量写；不依赖某前缀生成执行承诺 |
| `ConfirmedSampleMapper` / evidence reader / projection | 识别新快照，实际配置与价格配置分离；完成状态不依赖charge一直HELD；scope样本不强造向量 |
| `AgentTaskExecutionGrantServiceImpl`、原bootstrap消费、`PersonalWorkspaceExecutionServiceImpl.create` / `DispatchCaptureBinding` | 读取已付费绑定范围；真实执行配置产生采集依据，不再将图片profile作为通用计量入口；资源专用回执解析仍在原适配模块 |
| Web `useTaskDetail` / `BountyPanel.vue` / `useHallData` | 批次保持完整候选；scope缺失的业务提示、不支持候选无金额；只根据返回价确认；不在报价页面实现澄清 |

不重复新增另一套运行时身份、任务审批、资金表、调度器。具体消费必须经过现有接口规范的跨端fixture及分层验证。

## 10. 快照、确认、执行与实际成本

### 10.1 新私有报价schema

新写入`SCOPED_FIXED_TASK_QUOTE_V1`（此名字表示固定成交价，不意味着所有行都是兜底），新ID前缀`tq_s1_`。沿既有Binding字段并新增`scopePin`：`requirementRevision, requirementSha256, scopeSha256, inputSnapshotDigest`。不可变范围snapshot由pin引用；不存在或hash不符为损坏，不回退current描述。

`basis`为显式联合类型：

- `GROUP_MEAN`：scopeShapeSha、bucketIds、configSemanticSha、specShas、policySha、groupSha、generation、revision、tariffSha、sampleCount、sumCostYuan；都来自本批锁定的发布修订。
- `FIXED_FALLBACK`：内部原因（NO_BASELINE/OUT_OF_DISTRIBUTION/BILLING_ROUTE_MISSING/PRICE_MISSING/COST_INPUT_MISSING），amountWen=1；同样绑定scopePin，不能借兜底跳过范围。

`pricingProfilePin`保存原安装/配置修订与SHA作为私有追溯，不是未来执行许可；`initialIntentSha256`可选，只能来自原同任务候选已授权决定。无承诺不填默认，不用groupSha冒充。新scope schema不假造`preparation.group`或近邻contributions。

### 10.2 消费者规则

`storeOffersBatch`统一为以上两种basis写同schema，原钱包amount_wen是结算唯一金额。`reserve`按存储schema而非客户端ID前缀选择解码，核scopePin、候选、付款人及原幂等Binding；真实0文仍按原charge语义记录。CONFIRMED样本新结构保存定价事实及实际执行事实分离的字段；完整实际配置不符合原组时保留账务/用量但不进入该组训练。

`heldInitialCommitment`对新schema仅在真实initialIntent和独立executionBinding均存在且匹配时返回；没有这些字段返回无承诺。`ConfirmedSampleMapper.confirmed`加新schema解码，不从旧`preparation.group`强读新记录；`economy_task_quote_resolved`应原样返回内联新JSON，需实库验证。旧schema只读处理资金及在途任务，不为旧客户端增加新接口。

后续正常修改作为原事项追加消息/附件与执行事实，不覆盖已签原范围；原授权过程仍须批准新资料与动作。`quoteId/charge`→原scopePin用于解释成交范围，实际轮次计划独立记录，二者不能互相替代。取消释放、验收扣取沿原资金事务，不等成本核算完整才结算。

### 10.2.1 已落代码的scope快照/钱包消费切片（2026-11-28，240项通过，未部署）

Economy API `ScopedTaskQuoteSnapshot`定义完整私有记录：schema、binding、scopePin、basis、pricingProfilePin、可选initialIntentSha256/executionBinding及amountWen。`Basis`以method区分GROUP_MEAN（仅mean非空）和FIXED_FALLBACK（仅reason非空），禁止两者混填；兜底只允许NO_BASELINE/OUT_OF_DISTRIBUTION/BILLING_ROUTE_MISSING/PRICE_MISSING/COST_INPUT_MISSING。`MeanEvidence`保存shape/bucket/config/spec与完整发布pin、sampleCount/sumCostYuan，`from(ScopeGroup, Mean)`核对组键/策略及精确最终整数文；数值不得超DECIMAL(65,30)，负值/溢出不兜底。金额、binding与scopePin的修订/需求/资料摘要必须一致。group mean必须有真实测量追溯pin；initialIntent与独立executionBinding必须同时存在或同时省略，不能用pricingProfilePin充当执行证明。

追溯pin字段固定为installationId、runtimeInstanceId、sessionGeneration、reportSequence/reportSha、profileId/profileRevision、measurementSha、configSha，不包含原文/密钥或用户身份价格系数。这些是原注册事实的引用，不是新的Runtime查询协议。快照私有JSON的basis为`{method,mean,reason}`，mean中的成本依据与§10.1列明内容一致，非适用分支为null，不影响公共Money协议。

原`TaskBillingService.OfferWrite`新增`ScopedWrite(snapshot)`，原`storeOffersBatch`直接沿32行/1MiB分块保存新schema和`tq_s1_`编号，不新增写表或钱包入口。预占先按存储schema解码/校验快照金额与binding摘要，再沿原付款人/候选/修订、幂等charge和钱包事务执行；旧快照继续按原事实读取。样本创建改按已存schema选择，不再依据用户传入编号前缀决定新计量语义。

`confirmScopedSample`与钱包HELD在同事务创建一条原TASK_LIFECYCLE_V1样本（含1文和真0文），其initial_feature_sha采用`SCOPED_QUOTE_FEATURE_V1`与scopePin四字段的规范E，不造向量，history_group=NULL，不自动授予基准/共享资格。此切片scope事实引用原不可变quote；§5.3基准准入所需的scope专用列与批准绑定仍待后续显式迁移及登记消费者，不能把本样本创建说成通用训练准入完成。

`heldInitialCommitment`和`ConfirmedSampleMapper.confirmed`识别新schema的独立executionBinding。无独立执行证明返回无承诺/未知配置，不从mean或pricingProfilePin拼造旧图片preparation.group；有真实独立证明才提供原读者消费，已结算后样本事实仍可读。当前仍待实际执行配置与通用采集成员的完整核算消费者，不把读到Header等同完整计量或READY。普通scope报价已按§7.2.3切入，但真实确认范围上游及整链仍未完成，本切片不得独立部署。

实现验证：候选`3c91702f0e7608c60e8b50ea4ff2d1595bfd50ad`在指定worker批次`cyf-rb-1123-scoped-wallet-04`完成240项、0失败/错误/跳过，含13项真实MySQL钱包回归、分层与fresh JAR；含证据回传148.889秒。新已存tq_s1身份丢失或改变schema视为损坏，在资金操作前拒绝；历史无schema原快照仍按原事实读取。前批扩大回归发现的Jackson3缺省读取错误保留失败并已修复，不删除旧资金回归掩盖问题。证据与明确未完成边界见tasks；本切片不得独立部署。

### 10.3 公共响应

沿现有`taskId/taskVersion/observedAt/quotes[]`及统一信封。AVAILABLE含真实quoteId、recommendationId、`Money{amountMinor:规范字符串,currency:WEN}`；UNAVAILABLE/CAPABILITY_MISMATCH不含金额/quoteId。内部scope/config/基准/计量缺项不作为面向用户文案；现有estimateSummary如保留仅为协议事实，不在界面渲染技术分类。用户看到服务端范围摘要和固定价，不看到token或算法风险标签。

### 10.4 Web固定价展示与默认选择（2026-11-28候选）

`hallAssigneeRecommendation.taskQuoteText`统一展示服务端有效报价为“本次固定报价 X文”，不根据GROUP_MEAN/FIXED_FALLBACK区分面向用户文案。CAPABILITY_MISMATCH显示“暂不能承办此事项”；其他无价原因及未知原因使用可重新取价/换人的业务提示，不透出模型、token、样本、配置或首次交付方式。不修改有效报价校验，不由浏览器签发1文。

`BountyPanel.matterAgent`在无手选时，只有当前任务版本的推荐以及身份/授权代次/候选集合均匹配、READY的批次中，才默认选取第一位有检索依据且有有效服务端报价的推荐候选。完整候选仍保留；无价候选可以查看/手选，但不能确认。已有手选或从名册指定的人选不因名单、报价刷新改为另一推荐人；如不再可选，撤下所选报价、禁用确认并显示当前名单供重新选择；身份、权限代次或任务版本变化沿原watch清空手选。资金历史路径仍沿原授权，不重新取价。

原`budgetIds`仍独立于选择、由全部候选计算，避免“先选人才取价”的依赖循环；选择观察器在预算computed初始化后注册。报价不改变推荐排序、不触发分配。组件回归覆盖首位不可承办改选下一位、全无价不默认、手选保持、旧版本价格隔离和换选不增加请求；固定候选和实测边界见tasks。此项不是普通报价后端已切通或生产FULL通过。

**V2.2 普通新单的报价恢复**：未选人时，`NO_MATCH` 仍可手选，完整空名单才显示招募；同批报价的加载或失败不在每张卡重复。网络失败可直接按原键重试报价；版本冲突核对失败时只重新核对事项，核对完成再由用户明确重新取价。无权限不显示重试。报价 404 不区分不可见的事项或人选，不重放；可用「重新推荐」重读本人事项与完整候选。仅在该次用户主动核对前已收到 404、同一身份和事项版本、原批次仍是当前批次且核对成功返回同一非空集合时，展示「重新取价」，由用户明确换键发起；不得据名单推断已有报价权限。名单变化沿用新集合逻辑，空名单清价；401/403 不开放此恢复路径。有效批次内若有可重新取价的无价项，未选人也可重新取价；能力不匹配不作为失败重试理由。未选人且当前非空批次全部为 `CAPABILITY_MISMATCH` 时，统一提示暂不能承办，允许用户在原报价栏明确发起新意图（重新取价），不因同名单重荐自动取价，不复用旧键；收到新的有效报价前仍禁用确认。选中时仍以该人当前有效报价为准。保留原推荐、报价、确认三个独立意图，恢复报价不派单。仅当首次确认的 POST 明确返回 `409 TASK_QUOTE_UNAVAILABLE` 并已解除该次未受理的意图时，撤下仍对应这次确认的整批旧价，保留原手选，提示重新取价。不得用旧响应撤下新批次；读取失败、超时和历史请求恢复不套用此分支。

## 11. 完整结构化fixture与算例绑定

以下JSON是**测试数据**，confirmedAt等不授予真实确认资格，集成测试须通过§2内部确认服务落库而非绕过身份校验。包络task/owner由测试事务生成，digest由规范编码计算，不写假hex常量充作期望值。

```json
{"schemaVersion":"CONFIRMED_SCOPE_V1","workItems":[{"itemId":"w1","capabilityId":"text.summary","capabilityVersion":"1","parameters":{},"deliverables":{"words":{"type":"INTEGER","unit":"unit/words","value":"500"}},"inputRefs":["f-text@1"],"dependsOn":[]}],"acceptanceText":"交付一份约定长度的中文摘要"}
```

```json
{"schemaVersion":"CONFIRMED_SCOPE_V1","workItems":[{"itemId":"w1","capabilityId":"visual.asset","capabilityVersion":"1","parameters":{"format":{"type":"ENUM","unit":"unit/code","value":"PNG"}},"deliverables":{"count":{"type":"INTEGER","unit":"unit/items","value":"2"}},"inputRefs":[],"dependsOn":[]}],"acceptanceText":"交付两份符合已确认用途的视觉素材"}
```

```json
{"schemaVersion":"CONFIRMED_SCOPE_V1","workItems":[{"itemId":"w1","capabilityId":"document.extract","capabilityVersion":"1","parameters":{"format":{"type":"ENUM","unit":"unit/code","value":"CSV"}},"deliverables":{"count":{"type":"INTEGER","unit":"unit/items","value":"1"}},"inputRefs":["f-doc@3"],"dependsOn":[]}],"acceptanceText":"从指定版本资料提取约定字段并交付CSV"}
```

这三份为ConfirmScopeCommand的完整业务payload；`requirementRevision/confirmedAt/hash`由服务补齐，原title/description和expectedTaskVersion/confirmationId沿既有Command外层提供。测试目录：f-text@1为已授权text/plain，1000bytes；f-doc@3为已授权application/pdf，2000bytes。视觉规格声明format枚举及count分桶[1,3)，文档规格声明format、交付count及INPUT_SUM byteLength分桶[0,4096)，text规格见§3；规格parameters/deliverables中未知的业务参数拒绝，防止用户以为其约束已被接受；公共信封中的合同允许无害扩展仍沿原规范，不能悄悄作为成本字段。

组合fixture：复制文档工作项为w1，添加w2(text.summary、words=500、inputRefs=[]、dependsOn=[w1])；该组合需要两个slot的实际可执行profile与独立整单基准，报价对应§6组合7文。只给两份单项基准→1文NO_BASELINE而不是9文；profile只覆盖w1→UNAVAILABLE而不是1文；原收费调用重复回执→7文不变。

## 12. 验收矩阵与DFX准则

### 12.1 映射到原测试入口（待开发执行，非已通过）

| 编号 / 落点 | 固定输入与必须结果 |
|---|---|
| S1 `AgentTaskRequirementSnapshotServiceImplTest` | §11三类确认落库并读回；同confirmationId以原expectedTaskVersion重试返回原结果且不加版本，托管后同请求仍可回放；异内容/已被替代修订409；附件越权404；未成交范围/资料改变taskVersion+1，旧scope失效；成交后正常追加资料保留原scope/价格；current必须指向新revision且字段齐全；无确认不签价 |
| S2 `GroupMeanPricingTest` | §6所有金额、零值、边界、溢出；map顺序等价、工作项依赖不同不等价；不同owner/安装同配置同key；不包含任何业务类型switch |
| S3 技能管理既有测试类 | 重叠桶/不匹配单位/未知来源操作拒绝发布；三类声明及新audio.duration声明使用已有计量机制不改报价核心；仅改变声明不得增加执行权限 |
| S4 `TaskQueryVectorsTest` / Agent报价事务测试 | 缺成本元数据为COST_INPUT_MISSING且1文，业务必填值缺失不兜底；无关profile的更小priority不抢占匹配profile；向量、生成模型、Runtime调用次数均0；同范围A7/B12/C缺成本1/D不支持无价；候选权限非法整批404零写 |
| S5 `MeasuredTaskRepricingTest` | §6阶梯900/1100得2文而非1；两次600不合并；缓存不重复；缺一个收费组成不入完整样本 |
| S6 `AgentTaskBillingMySqlTransactionTest` | 组合只计整单一次，单项组不代组合；108小报价4个INSERT，第4块故障全回滚；同键重放完整原批 |
| S7 同上双连接夹具 | scope改版与签价/确认竞争；不同expectedTaskVersion同键409；已有赢家重放返回原价但新范围不能确认旧价 |
| S8 同上及`TaskBillingServiceMySqlTest` | 签前换价409；已签30文后价目翻倍仍可确认30、验收扣30；配置变但能力仍支持原价；权限撤回拒绝；正常返工不追加charge |
| S9 基准/发布原实库测试 | 真实授权入口→prepareScopedPaid→reserve同一样本→首工作入队同事务；赞助未批准0派发；中途失败样本/ACTIVE/队列全部回滚；缺回执不发布；两次返工只一个样本 |
| S10 `ConfirmedSampleEvidenceReader`相关回归 | 新scope schema无向量/旧preparation也能核实际全单；配置混用不进入原组；固定1文不是实际成本标签 |
| S11 Web既有候选测试 | 完整候选批价、默认选中、换选零新询价、范围变更丢旧响应；无scope业务提示、不支持无价；不显示内部技术摘要 |
| S12 原配置/Runtime fixture测试 | 同一通用wire两端读写；错误序列不能复活旧配置；无成本profile仍保持原执行权限边界；已授权多项组合与只安装单项区别 |

### 12.2 性能、覆盖与准确性

复用已有6/108候选、G=1/N、并发1/5/10矩阵，增加M=1/3/10工作项的三类业务/组合、H=100/10000历史样本，以及后台换价/重算交叠。先冻结源码/配置/样本/请求序列再执行；无生产压测。每档分开报告首次、至少30次热请求P50/P95/max、锁等候、SQL扫描/写次数，冷热不能混成一个最好数字。热单候选P95≤500ms沿原目标；整批多工作项暂无已验证SLO，记录实测并在上线前冻结适用容量，不能以文档批准声称吞吐达标或新增任意资源门禁。

结构准则：在线member/调用回执SELECT必须0；同G、规格规模固定时H增长不得增加在线历史扫描；批读/INSERT满足§8，锁内没有外部I/O。错误身份和错误范围零写；正常故障不能产生部分价格。无全局停受理开关。

精度研究沿既有目标WAPE≤25%、P90正成本相对误差≤50%；零成本单独报绝对误差，不丢弃分母。TRAIN/HOLDOUT按任务模板族与时间预先分离，前置冻结策略/桶/minSupport，留出不得调参后再报同一次通过。冻结覆盖域中的完整有效留出应全部有估价，任何兜底单列为覆盖失败，不把其1文当实算准确率；真实全流量覆盖另报（含域外/无scope），不虚构全局100%。真实少样本置信不足不能宣布准确，初始基准不足属于上线未达成而不是算法分支未定义。

报告总成本误差和成交价误差分开：WAPE成本使用未取整预测与实际重价成本；固定成交价差额使用实际原账单成本与已确认文价，不用当前价本改写历史账务。按类型/组合分别输出低估率及亏损幅度，不增加R/S修饰结果。

### 12.3 运维、隔离与恢复

复用原批次stage/outcome观察，新增有限reason/基准方法分类；不以taskId/owner/任意capabilityId为高基数指标标签，不记录正文。范围/规格引用只进原私有审计。数据损坏告警并停止相关错误批次，不静默变1文。

生产安装沿固定候选、既有SSH构建及受控安装，不在本轮文档中执行。结构迁移先扩列/表、校验读写，再切写新schema；不批量回填旧确认、重算已签金额或删资金。保留历史schema读能力是历史事实读取，不是旧客户端兼容。新scope报价写入后，不能回退到不认识新schema的旧二进制；需已验证可读的修复版本前向恢复。规格或基准可撤回新使用，旧报价兑现与已签事实保留。安装后必须固定版本执行原生产FULL，不以S1–S12代替。

## 13. 开发顺序与交付证据

1. **D1需求读取契约**：扩原快照存储/内部确认方法与只读consumer；三类fixture和版本回归。不开发CLARIFY-01，不能给普通入口虚构数据。
2. **D2声明及登记**：技能规格、真实配置生产者和认证登记、通用组键；跨类型/组合样例，不修改推荐排序。
3. **D3基准消费与统计**：接入真实授权执行点，通用manifest、完整回执核算、同价本整单重算与发布；获准实测数据和隔离fixture分别记。
4. **D4在线报价与资金**：范围与候选匹配、批签、scope快照、幂等和锁价、确认/执行/样本消费者。三类业务与组合完整流程验证。
5. **D5性能及发布**：独立留出、负载、迁移/快照恢复；真实上游供给条件满足后发布，生产FULL。基准/真实上游缺失不写成“全完成”。

## 14. 交付边界与停止条件

本轮允许开发和验证“已澄清需求→固定报价”的消费能力，不以开发需求澄清为前提；但要在普通入口真实启用新能力，必须存在真实确认范围生产者。CLARIFY-01未实施时，不将fixture导入生产、不把普通1文兜底叫已上线实算，也不发布新接口错误阻断原普通流程。

设计通过只证明字段/算法/职责/事务可落实，不证明数据充足、性能/精度达标、实现通过、资金安全实测或发布完成。以下仍须真实证据：三类及组合基准、配置生产者与执行准入消费者、全部新旧快照读写/资金回归、适用容量实测、独立留出、实际上游接入和上线FULL。任何缺项均标未完成，不缩小成“测试绿色就完成”。


## 附录A：初轮未通过评审原文（历史，修复状态见附录B）

以下保留初轮文字与当时章节号，不作为现行算法；OPEN是当时状态。

<a id="confirmed-scope-review"></a>
### 0.4 本轮详设评审：不通过，尚不能作为开发基线（2026-11-27）

**范围/方法**：Owner按本轮用户要求定向评审§0、旧§1–14、文钱包合同及现有API源码；未创建独立Reviewer，未调用模型/供应商、未测试或部署应用。源码固定为API `5e0769c01b5d334555b661ead814f42cec679378`，工作区 `/home/isp/tasks/cyf-recommend-budget-1123/develop-release-20261125-124421/api`，核查时干净。以下是设计缺陷，不把“未实现”本身当作缺陷；需求澄清不纳入本轮，缺的是消费者可实现的输入契约。

结论：**6项P1开发阻塞、1项P2验收设计缺口，均OPEN，未因写出修正建议关闭。**旧三稿评审不适用于新增§0；文档导航通过也不代表本轮评审通过。

#### FP-01 / P1：定价公式新增未获确定的收费策略，并与现行钱包规则冲突

位置：§0.2第5项、旧§4/§12.1；`beta-wen-billing.md`费用规则1/3/12/13/16。现行规则明确1人民币元=100文、只最终取整、不得擅加风险费，正常修改/重做含在原价中。§0新增R/S虽标待确定，却又规定“缺策略不能猜”，会使正常基准齐全仍不能形成正式价格；固定报价并不自动授权利润或风险加价。

修正要求：复用现行换算与无新增加价规则，先冻结可执行的本轮公式；R/S移出本轮，若未来改变商业政策再显式修订。补全真实零价、溢出、一次取整算例。保留正常修改不加价、全新需求另建事项的边界，不能由模型认定重做是新增范围。关闭证据：唯一无冲突公式及数字算例，而非一个包含未定参数的公式。

#### FP-02 / P1：已澄清输入只有字段名，没有可实现的持久化与读取契约

位置：§0.1；源码`AgentTaskRequirementSnapshotService`第5–18行仅有标题/描述及原确认方法，`QuoteFeaturePreparation.localFacts`返回的数量/操作为null。新字段没有明确归属现有实体还是新投影，参数值类型/单位/空值/界限、规范化摘要、确认修订和附件版本一致性、查询方法均未给出。

修正要求：需求模块提供确定的只读确认范围接口，明确复用/扩展的类、实体、存储字段和事务；由上游将来负责生产，当前报价只开发消费者，不要求同时做澄清UI。至少提供文本、图片、文档三份同一协议的完整输入及异常fixture；缺确认范围返回明确结果，不用固定1文冒充已确认。关闭证据：字段字典、读写责任和消费者调用点完整，不仅是schemaVersion/confirmedAt名称。

#### FP-03 / P1：通用技能成本声明缺少协议及替换图片专用实现的路径

位置：§0.1/§0.2、旧§9–11。源码`NativePricingProfiles.parse`第12–18行限制最多两个profile、仅edit/generate及图片采集依据；`GroupMeanPricing.Dimension`第26行固定三维，`Configuration.supportsImage`第82–85行为图片分支。§0声明通用，但未说明技能规格存在哪里、谁发布、怎样映射候选版本及如何被这些消费者读取。

修正要求：补充技能规格/成本规格的数据模型、版本和来源，选择一个明确责任层维护映射，列出上述接口以及`RegisteredGroupQuoteInputs`的替换点。给出可支持的声明操作与单位，而不是“受控声明”四字；不引入任意脚本或新的通用执行引擎。升级不引入无需求的旧客户端双轨，仍保留已签报价/资金快照可读。关闭证据：非图片完整配置实例、生产者→登记→报价的逐方法路径，以及新增同机制技能不改核心的验例。

#### FP-04 / P1：预测成本C尚未定义到可重复计算的算法

位置：§0.2第1–4项；旧§4/§11/§12按已重价整单成本均值存sumCost，而新节改用用量向量，未给新存储及重算方式。基准的桶边界/匹配顺序、等价配置规则、自身统计覆盖同类统计的条件均未定；若先平均用量再应用阶梯价，将与逐任务计价后求平均不等价。

修正要求：选定本轮唯一估计路径，完整给出基准选择、参数、单位、样本聚合与再定价顺序、缺样本/分布外处理及可复算例。明确初始获准基准的登记消费者，不复用未经授权的普通历史。线上只读发布统计，复杂重价后台进行。关闭证据：相同输入得相同成本的伪代码、匹配表/字段及跨阶梯样例；实际精度验证另列，不把合成样例当真实误差证据。

#### FP-05 / P1：组合工作项的成本与可执行性缺少共同依据

位置：§0.1 workItems、§0.2第3项。既要求报价全部工作项，又禁止简单相加单项基准，但没有定义哪个现有执行能力承办组合、共享开销归属与组合基准查找规则。例如“读资料→写报告→制作演示文稿”可能重用文本和上下文；各项的单独基准无法证明整单费用与执行覆盖。

修正要求：由Agent责任层给出候选实际可覆盖的能力组合和版本化成本计划，Economy只消费成本项；复用现有执行能力，不为报价新建工作流调度器。定义仅整单/仅各项/共享成本的互斥归属与组合覆盖标记。可执行但缺组合基准可按既定策略兜底；不可执行不能冒充低价可承办。关闭证据：一个跨类型组合完整算例及重复开销、漏项、不支持组合三类反例。

#### FP-06 / P1：新范围版本尚未进入完整幂等、锁价与执行绑定

位置：§0.3与旧§5/§13。源码`TaskQuoteBatches.Intent`仅有expectedTaskVersion与候选集合；新设计未选择“每次确认范围变更推进taskVersion”或显式绑定独立scope修订，可能同键返回旧范围价。§0的“复核基准/定价版本”与旧文“已签报价兑现”也缺少阶段界定，可能把供应商调价误用为拒绝确认已签价格的理由。

修正要求：明确范围变更推进/绑定策略以及规范化digest；分别定义签发前、已签未确认、确认后对范围/权限/候选配置/基准/价目变化的行为。原范围不变时价格表更新不重算已签报价；权限撤回与范围变化仍按原规则处理。执行读取同一已确认范围而非最新描述，列明报价/确认/派发/计量消费者及锁序，不机械新增层层校验。关闭证据：状态表、同键不同范围与价格更新交错测试期望，不能只写“沿用原事务”。

#### FP-07 / P2：验收只列主题，缺少新契约的通过标准与DFX边界

位置：§0.3最后段、旧§8/§14。旧T1–T11主要覆盖图片及旧快照，无法证明声明驱动通用报价；新节未给批量候选×工作项的容量、SQL上界、缺/错成本规格的失败范围、发布/回退与已签快照保留、新维度观测方法及误差验收标准。

修正要求：在既有测试/观测入口补三类业务与组合矩阵，给每项固定输入和预期金额/错误；沿已定性能指标明确具体场景、采样口径及基准数据量，不虚构通过率。观察实算/兜底分母与原因，不输出原始正文或高基数身份标签。风险/覆盖阈值待样本支持时明示未定，不能由测试结果事后挑门槛。关闭证据：映射到原测试类/方法的可执行验收表，纯文档检查不替代实测。

**保留的设计边界**：需求澄清独立待办；报价不调用模型/Runtime；工作范围统一后逐候选固定报价；Agent管权限与能力、Economy管计价及资金、资料模块管元数据；未知不当零；确认后不因实际成本追补。

**修订顺序**：FP-01收敛收费规则 → FP-02/03冻结输入及声明 → FP-04/05给完整算例及存储/消费者 → FP-06明确事务 → FP-07验收矩阵。应直接重写对应§1–14，使之成为唯一当前详设，旧评审和历史回执保持原样；不要再叠加一份同义“最新方案”。本次只记录评审，未将任何问题标为已修复。


<a id="confirmed-scope-rereview"></a>
## 附录B：修复后的Owner复评（2026-11-27）

**结论：7项原设计问题已在文档层关闭，通用固定报价消费者详设可作为后续开发基线；不代表代码、真实数据、性能或上线验收通过。**需求澄清仍为CLARIFY-01独立待办，应用开发/部署保持暂停。本次只修订文档、核对固定源码、运行独立算例/编码检查；没有组织新的常设审批或独立Reviewer。

| 问题 | 修复及回读证据 | 复评 |
|---|---|---|
| FP-01 收费策略冲突 | §0/5/6唯一均价公式复用CnyAmounts，去掉R/S；§7正常修改与全新事项边界；13个金额/异常独立检查 | CLOSED-DESIGN |
| FP-02 输入契约 | §2字段/类型/单位/存储/方法/版本；§11三类完整业务payload；477字节编码向量；明确内部消费者不要求做澄清UI | CLOSED-DESIGN |
| FP-03 通用声明 | §3有界声明操作/发布表/域隔离/桶；§4通用配置与多项计划；§9逐类替换图片分支；新资源机制仍在对应模块扩展 | CLOSED-DESIGN |
| FP-04 成本算法 | §5整单精确归组与同版逐调用重价，复用sum/n存储；§6阶梯反例与唯一舍入；移除未定义的自身加权和平均用量向量路径 | CLOSED-DESIGN |
| FP-05 组合任务 | §4能力覆盖及§5 EXACT_WHOLE_SCOPE，§6/11组合7文和单项不足/不支持反例；不创建调度器，不夸称任意组合有基准 | CLOSED-DESIGN |
| FP-06 幂等锁价 | §2范围变更taskVersion+1；§7分阶段变更表；§10新schema/旧快照读、reserve及实际执行事实区分 | CLOSED-DESIGN |
| FP-07 验收DFX | §8查询/事务/批写边界，§12 S1–S12与负载/留出/运维矩阵，§13–14区分消费开发与普通入口上线条件 | CLOSED-DESIGN |

**复评发现并在本轮追加修复**：①`TaskBenchmarkMapper.seed`禁止有charge的旧逻辑，故付费基准须prepareScopedPaid→reserve一次建样本，赞助独立同事务准入，不照抄旧enroll；②规格表加入tenant/client域，避免把用户发布能力当全局共享；③specSha排除自身、scope摘要给出确定E编码与独立向量；④技能规格与研究policy的桶摘要必须一致，不能线上/后台两套分类。

**实际做过的检查**：固定API commit及上述方法/SQL只读核对；独立Python Decimal复算10个正例、3个拒绝边界；解析4个文档JSON块并核三种范围payload字段；按定义编码生成477字节/`9ec99a1d7941971d207e3744f9c4f00f2915eb2c035ca69c58d004ddd56ce274`互操作向量，对象键倒序等价。记录`/home/isp/tasks/cyf-recommend-budget-1123/fixed-scope-rereview-20261127.json`（任务区按既有72小时策略退役）。这些不是Java/MySQL/生产用例通过。

**仍未实现/未实测**：新接口/迁移/Runtime与技能登记、实际执行准入消费者、真实基准数据、通用样本全链路、容量与精度、普通入口确认范围生产者和生产FULL。S1–S12均为待执行验收定义，不沿用旧图片用例结果。只批准设计作为开发依据，不自动恢复此前暂停的应用开发或部署。


文档检查：本专题`./sddw check-docs juyiting-assignee-recommendation`通过导航检查；`--all-docs`未通过，错误为未修改的全局回归文档引用两份缺失历史任务证据（`/home/isp/state/juyiting-root-cause-20261109/full-r5/report.md`与`verification-summary.json`）。不删改该历史链接掩盖失败，不把本专题通过说成全库通过。完整输出保存在任务区`fixed-scope-doccheck-20261127.json`。

### B.1 开发可执行性追加核对（2026-11-27）

上一轮关闭结论遗漏两处事务语义，本轮明确修正，不将前一轮结论当作实现证据：

- **FP-08：确认重试顺序**。旧§2.2先比当前版本再回放会使成功后重试失败。对照固定API提交`AgentTaskRequirementSnapshotServiceImpl.reconfirm`的真实顺序，修订为鉴权/任务锁→历史幂等→新请求版本与资金检查→原子写入。补充current修订及范围字段必须同时更新，S1覆盖原版本重试、托管后回放、替代修订拒绝与零重复写。状态：CLOSED-DESIGN，Java/MySQL回归待执行。
- **FP-09：成交后资料追加边界**。旧§2.2无条件撤销scope与§10成交后保留范围冲突。现仅未托管/未成交修改可撤销；成交后正常追加资料归执行事实、不改价。S1/S8验证，不以描述替代资金实测。状态：CLOSED-DESIGN。

当前结论限于**已确认结构化需求的报价消费者**可据此开展D1–D4开发；不声称整个普通入口已具备上线条件。真实范围生产者、配置登记和基准数据尚未完成，准确性/容量仍须D5实测。本文档检查只检查导航；本轮没有运行应用测试或部署。

### B.2 固定源码逐链核实收口（2026-11-27）

本轮只读核对的任务候选：API `5e0769c01b5d334555b661ead814f42cec679378`、Runtime `075ebb43278ae6a23d1de6dd06e73e1aff2e68f5`，两者工作区均干净；不是生产版本声明。下表是代码事实及待开发落点，不是应用测试结果。

| 核实项 | 实际代码事实 | 开发边界/结论 |
|---|---|---|
| 需求来源 | `QuoteFeaturePreparation.localFacts`返回requestedDeliverables/operation均为null；新ConfirmedScope/confirmScope尚不存在 | D1持久化与消费待开发；不能宣称普通入口已供给结构化范围 |
| 需求事务 | `reconfirm`先幂等后版本/资金；current store旧replace已推进revision，但只写旧字段；根锁工具不自动推进taskVersion | 按§2扩范围字段和显式版本CAS，不改通用锁工具、不误称旧replace不递增revision |
| 配置生产→登记 | Runtime `conf/codex-bridge/native-execution-profile.mjs`仅生成图片成本事实；`conf/cyf-agent-runtime-v1/lib/execution-adapter.mjs`发NATIVE_PRICING_PROFILES_V1；API parse仅edit/generate及最多两行；RegisteredPricingProfiles已有认证fence/序列/批读 | D2须同时改真实生产者和消费者；只改API解析不算接通；保留旧序列冲突撤回语义 |
| 普通报价来源 | `RegisteredGroupQuoteInputs.read`无实验批准直接fixed，有批准才取登记配置并按图片路由分类 | D4替换普通输入路径；普通询价不新增实验审批，基准发布批准与普通询价分开 |
| 成本分组 | `GroupMeanPricing`只有三种Dimension，supportsImage为专用逻辑 | D2/D3通用声明和组键确属新开发，不能说已有通用代码；补齐元数据缺失原因及profile筛选顺序 |
| 基准准入 | `TaskBenchmarkMapper.seed`排除已有charge/capture且样本读取要求quote_id NULL | 按§5.3付费/赞助分流，不直接套旧seed；真实样本和共享批准未由本核实产生 |
| 资金/样本 | `TaskBillingServiceImpl.reserve`先校验不可变报价/payer/binding，预占后仅tq_g1_/tq_m1_创建样本 | 新tq_s1_须加入解码、scope校验及一次建样本；保留原预占/结算事务。需MySQL回归，不能用算例证明资金正确 |
| 返回契约 | `TaskQuoteBatches.Reason`尚无CAPABILITY_MISMATCH/COST_INPUT_MISSING；Item已区分AVAILABLE有价与UNAVAILABLE无价 | D4扩内部原因和新快照解码；1文是AVAILABLE，内部原因保存在私有报价，不塞unavailableReason破坏Item不变量 |
| 性能 | 现有登记按128候选批读；真实新profile/桶逻辑不存在 | 已修正文档复杂度，D5必须覆盖P/B/K及冷缓存；500ms仍是目标，不是实测承诺 |

**本轮补齐的设计项**：版本CAS责任、缺成本元数据的兜底域、匹配profile后选优先级、私有配置摘要与共享成本语义摘要分离、含配置/桶规模的复杂度。源码核实范围已收口；剩余均归D1–D5开发及真实验收，不再将缺实现重复描述为待澄清产品需求。

**未能以静态核实证明的事项**：普通入口真实供给、合格基准覆盖、算法实际误差、容量、跨端和数据库事务正确性、生产FULL。没有执行这些测试，也没有读取生产数据来虚构其通过。继续开发不需新增产品确认；涉及真实支出/生产操作沿原实际授权。


### 2026-11-28 C2无技能本地成员读取修正（已验证并部署，非C2全部完成）

`NativeScopedSampleCapture.open`不再把原始技能快照中明确的空skills拒为缺失。协议6的既有create入口本来会为无技能本地执行写入SkillExecution原始snapshot及空`taskSkillBindingJson=[]`；读取端同时核准入/task/run/agent/profile、原始snapshot摘要、scope和空绑定的一致性。快照或绑定缺失仍拒绝，不把缺数据当空包。`finish`仍核PLAN快照、全部关闭记录与实测资源，空包只接受`NATIVE_LOCAL_ARTIFACT_TEXT_V1`；不放开未知Provider覆盖，不合并局部计量，不改变钱包或整单成员完整性校验。`NativeScopedSampleCaptureTest`增加无技能两次模型请求及缺失/矛盾原件、空包Provider拒绝测试。此项不代表议事成员、异构整单配置或通用技能计量已经接通。


### 2026-11-28 C1/C2本地工具来源关联（已验证并部署，非完整组合/整单计量）

真实固定Codex引擎夹具已观察到`commandExecution`的`item.id=file_call_1`与后续Responses的`function_call(call_id=file_call_1,name=exec_command)`及对应output一致；此前file用例完整执行4次模型请求，但后3次因未绑定shell来源而无法归一化。这是实测字段对应，不从模型宣称/技能名称/文本意图判定。

`runNativeExecution`复用原`onToolEvent`和`native-tool-*`持久检查点。只有已有RESPONSE_V2 localArtifactCall能力、合法callId、`item/completed + commandExecution + completed`且thread/turn与原native-turn的executionId绑定全部一致，才登记本次内存`callId→exec_command`。原Responses请求解析器继续逐项验证真实调用名与来源，不放开未知函数/MCP/Provider/多模态输入；命令与已有artifact回调发生同ID冲突时不采纳。注册记录上限沿既有256项回调观察口径，淘汰后历史无法确认则不标完整，不能当零成本。缓存不跨任务/进程/恢复共享。

此变更只覆盖现行无外网资源的本地适配器实际工具来源，不授予shell执行权限，不解除技能/网络/配置覆盖限制。来源匹配是常数时间内存查找；不记录命令正文/输出/密钥，不加逐token写入、不新增fsync；只在完成事件读取已冻结turn绑定。Engine/工具/网络声明仍由原计量配置与完整关闭集合核验。测试在`native-execution.test.mjs`覆盖外来thread/turn、启动/未完成/MCP/未观察ID拒绝及原artifact保持；真实`metered-request-capture.test.mjs`file用例要求四次请求均归一化并以DRAINED关闭，仍保留未知工具反例。

**同批扩展：本地已安装技能**。成本准备与实际运行复用原`compareProspectiveTaskConfiguration`、`nativeCostConfiguration`和`runNativeExecution`，将`NATIVE_SKILL_SCRIPT_V1 + 已选安装包 + 无技能私有配置/外网源/webSearch/businessApi`的本地适配器纳入原LOCAL覆盖策略。保留真实安装包树/工具链/模型/上下文摘要，不把无图片子路由当作所有技能不可计量的理由。Agent注册先走已有专用Provider适配器；不适用时按真实选中安装包及`resolvePreparedNativeSkillConfiguration`测量本地配置。真实外网或私有配置仍返回无完整测量，不伪造免费Provider路线。注册不启动引擎、不访问Provider，也不在线报价RPC。额外的pricingDescriptor参数只选择输出通用语义，不改变原准备承诺结构。

验收增加真实固定引擎的已安装`local-summary`夹具：挂载原包、执行本地文件生成、四次模型调用与原工具来源闭合，要求注册前测量与实际PLAN配置逐字段相同。该夹具没有真实外网调用，不作为生产事项验收。登记与现有指令准备的资源观察统一委托`comparePreparedInstructionConfiguration`，本地安装包不再仅登记成功却在准备时被图片专用适配器拒绝。已识别的付费图片适配器不因输出不匹配或存在私有配置而降为本地零外部资源；原执行授权及完整来源资格不变。该复用不增加报价时Runtime RPC，也不将观察结果变成组合计划授权。此批仍只发布各单技能已测配置；真实多技能组合计划的生产登记和异构议事成员整单对应仍未完成，不能从本地适配器可运行多个包推导任意组合报价。
