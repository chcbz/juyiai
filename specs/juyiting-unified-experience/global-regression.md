# 聚义厅全局回归测试用例

修订：2026-11-23-agent-v9。归属：聚义厅整体体验整合。**当前清单是用例定义，不是一次完整生产回归的结果。**

- **执行策略（2026-11-29用户更新）**：取消每次上线强制FULL，默认按变更及风险做必要定向/影响验证；FULL仅在明确要求全量验证时执行。用例定义及历史结果不因此改变，政策以根[AGENTS](../../AGENTS.md)为准。
- 权威用例数据：[global-regression-cases.json](global-regression-cases.json)；本文为同修订的人读操作目录，修改用例须同步两者。
- 生产 FULL：**12类、52项**（含 CORE 14 项）；另有 **42 项非生产专项**。本修订尚无整批执行结果，旧119项结果不换算为本修订的结果。
- 旧17项的历史通过只证明原固定候选和原范围；不代表本轮其他用例、当前版本、全部全局P0或全局回归已通过。
- 拍照、相册实际调用按用户要求排除，单列EXCLUDED，不包含在生产 FULL，不计PASS。普通文件上传仍须回归。
- 这是业务回归用例，不是单元测试清单，也不是已实现的自动化脚本；浏览器操作可人工或复用已有UI工具，断言可辅以只读API、日志、数据库事实和文件解析。**直接调API不能替代UI操作通过。**

本轮 Agent 不要求接入手机、麦克风、扬声器或第二台物理设备。排除 `ARCHIVE-03`（双设备续读）、`VOICE-01/02/03/05`（录音、转写、播放、实时打断），不以模拟设备计通过。保留浏览器视口、旋转/低高度、普通文件上传和预览布局。

选文引用起草仍属于生产 `TALK-11`。`ARCHIVE-05` 选文提问的控制器受 `archive.question.enabled` 控制；2026-11-22 只读核对生产 API `e881e871` 的制品 prod 配置为 `false`，生产进程及外置 prod 配置未覆盖该项，故自 v5 起列为非生产专项。浏览器按钮可见及旧轮 404 都不是启用或产品缺陷的充分证据。

## 1. 分类与优先级

P0：核心闭环、资金/权限/终态等高风险回归；P1：其余重要功能和边界。优先级不代表已经上线或已有测试资源。CORE 不等于全局全部 P0。

| 分类 | 范围 | 用例数 | P0 | 原核心历史映射数 |
| --- | --- | ---: | ---: | ---: |
| ENTRY | [入口、导航与响应式](#cases-entry) | 6 | 1 | 0 |
| TASK | [需求与事项生命周期](#cases-task) | 6 | 3 | 2 |
| ASSIGN | [推荐、承办与外部委派](#cases-assign) | 2 | 1 | 0 |
| TALK | [正式议事、密议与多轮上下文](#cases-talk) | 6 | 3 | 1 |
| MATERIAL | [资料选择、上传、固定版本与工作空间](#cases-material) | 7 | 3 | 0 |
| SKILL | [全部现有技能与产物质量](#cases-skill) | 9 | 8 | 8 |
| DELIVERY | [成果、预览、选版与验收](#cases-delivery) | 5 | 3 | 2 |
| ECON | [WEN钱包、报价与成本](#cases-econ) | 2 | 2 | 0 |
| AGENT | [好汉、技能管理、岗位与托管](#cases-agent) | 1 | 1 | 0 |
| ARCHIVE | [典籍、阅读器、手札与案卷](#cases-archive) | 4 | 1 | 1 |
| HELP | [我的、消息、帮助与反馈](#cases-help) | 3 | 0 | 0 |
| VOICE | [语音输入输出与实时会话](#cases-voice) | 0 | 0 | 0 |
| RELIABILITY | [异常恢复、隔离与系统稳定性](#cases-reliability) | 1 | 1 | 0 |
| COLLAB | [公共议事、团队与扩展协作](#cases-collab) | 0 | 0 | 0 |

## 2. 执行集与通过标准

生产只按 `executionSets.FULL.caseIds`（或其子集）选项。按单个用户正常节奏在真实 UI 操作，只写测试账号自有或测试成员专属资源。不得压测、批量造数、注入故障、改价、修改共享配置或重启服务。普通刷新、两页先后操作和业务输入校验不是演练；遇到自然故障，保留现场、如实判定，不在生产人为复现。缺正常前提只影响该项；专项缺环境不报生产 BLOCKED。

### CORE：当前核心冒烟（14项）

按 `executionSets.CORE.caseIds` 执行，是生产 FULL 的子集。原17项仅作冻结历史参考（见第6节），移出的3项不再执行，也不继承历史通过。按本轮真实 UI 证据判定；可以用符合前提的自有准备件，不重放历史终态，不靠补发或手工改数据制造通过。

**每项独立执行，不按技能链串联测试。** 每项按第3.1节准备自己的业务状态，再执行该项步骤、断言与收尾；例如生图自行准备正式文字，编辑自行准备原生成图，完成态读取自行准备验收前摘要和完成事项。不得要求先跑其他ID，也不借另一项正在变化的资源。

生产 FULL 的 `depends_on` 为空不是可执行性证明。每项的 `standalonePreparation`、`cleanup` 和 `evidence_requirements` 是单项计划的一部分；可变资源归本项，只读固定版可共享。通过正常UI准备或核验已有合法准备件，记录归属、状态、版本和SHA；准备动作不算目标断言。缺前置只影响本项，不批量造数、打开共享开关或重放历史终态补齐。

### FULL：全局回归

仅对生产清单中的52项逐项评估实际部署入口、功能开关、合同实现状态和资源前提，形成**完整选项及结果**；按当前启用合同执行适用项，允许复用同轮自然流程的原始证据，但每项断言分别给结论。不得省略高风险项或只跑 CORE 后报告全局通过。

SKILL-01仅验本次目录投影；技能执行由相应技能用例负责。“技能目录能列出”“模型说自己会”“原生识图成功”不等于所有技能都执行成功。SKILL-10内每种已启用格式单列实际结果，不能一种成功覆盖所有格式。所有复合用例须各子断言满足才能PASS。

### 单用例：准备、执行、收口

- `python3 ops/orchestration/jyt_regression_close.py --case JYT-SKILL-08` 输出固定清单 SHA、前置、独立准备、步骤、预期、收尾和证据要求；不会启动其他用例或发生产请求。下一步用真实 UI 按该计划执行，并绑定本项专属资源及证据。
- 单项结果只写该 ID，用 `python3 ops/orchestration/jyt_regression_close.py --case JYT-SKILL-08 --catalog "$batch/catalog.json" "$batch/case-results.json"` 渲染报告；不使用 `--case` 时仍严格要求完整 FULL。单项报告不代表全量结果。

### CHANGE_IMPACT：变更影响回归

仅从生产 FULL 中选：CORE加上实际变更责任层、合同及真实消费者涉及的用例，固定具体ID与理由。适合局部变更验证，**不能当作全局全量回归通过**。不要求向所有好汉广播相同请求；公共边界用代表样本及必要多主体隔离组合，技能能力按实际授权逐项覆盖。

### 结果状态

生产 FULL 的单项验收结果只有两种：

| 结果 | 判定 |
| --- | --- |
| 成功（PASS） | 全部必测步骤和断言有本轮证据支持。 |
| 失败（FAIL） | 至少一项断言不符，或尚未取得判定整项成功所需的证据。逐项写明哪条断言、实际观察和具体原因；未执行的步骤不可记为已测。 |

失败原因区分实际行为不符、依赖失败、缺测试数据、缺执行证据及入口未启用；这些是原因而不是第三种结果。只把实际观察到的不符作为产品问题，不因证据不足推断产品有缺陷。可执行步骤仍须继续，不以改判失败代替执行。明确排除或移出的项目不在52项分母内，不计通过；移出原因见 JSON 的 `excluded`。历史原始记录及目录初始化标记不是本轮结果，保持原样。

失败应记录UI现象→请求/执行关联→权威状态→责任层根因→修复→固定新候选复验；权限/状态冲突不应只暴露通用500。修复公共机制后覆盖真实影响范围，不做只针对单用户或单Agent的补丁。相同根因相同输入连续失败两次停止盲重试。重测另存结果，不覆写原FAIL。

## 3. 固定测试前提与资源

各用例F编号是准备要求，**不是已存在fixture或已授权执行的声明**。

| 前提 | 内容和准备方式 |
| --- | --- |
| F0 | 固定Web/API/Runtime/bridge完整commit、tree、版本、实际制品摘要与访问环境；记录授权测试账号及匿名化tenant/client/owner。确认是真实应用而非原型。UI负责业务操作，辅助读取只用合法身份。费用、资源归属和清理范围在执行前明确。 |
| F1 | 文件组：已有[红方蓝圆PNG](../juyiting-skill-execution/fixtures/core-ui-shapes.png)，640×480、18587B、SHA-256 `5261f79df8bec3de932682be9368d2d596d60328bba4398ba8a5a1741f7ba746`。文本/JSON/正常PDF/损坏PDF/加密PDF/DOCX/表格/PPTX及大图等其余样本由各项按第3.1节**在执行前准备并验证**，记录原字节SHA、版本、合法来源及预期，不能拿同一损坏样本解释所有错误。 |
| F2 | 按所选用例准备网页文档或图片事项和固定会话/请求；不重放历史终态。草稿/待承办/进行中/完成/取消等状态用独立专属数据准备。用例取证完成前保留原成果字节及关联ID。 |
| F3 | 核心固定输入沿旧手册：自控 `https://kit.chaoyoufan.cn/robots.txt`（200、空title、固定URL；历史文本SHA `efe979eaf2e1e3ceb544fd286d283b24e6b05fa58627b0e20522f29d3a029cca`，执行前核对变化）；IANA真实来源；活动方案120文/8人及24、28、48、12、8，图片800×600白底红方蓝圆→绿圆。输入中的“文”是文档业务内容，不是实际钱包扣费报价。 |
| F4 | 自有可读的PUBLISHED/active典籍维护job与READY书籍，新普通密议及专属手札。执行前记录workId/jobId/标题/实际章节数；固定核心样本按原预期，通用阅读按每本活动版的实际章节数核对，不硬编码所有书都是120章。 |
| F5 | 专用隔离环境/Runtime/普通测试技能包、岗位、托管实例及实际管理权限；准备资金、快照和可恢复方案。未准备不能执行故障注入、共享写、管理写、重启及破坏性场景，不触碰他人的服务/任务/状态。 |
| F6 | 两个明确授权测试账号（chcbz、ziyue，使用独立登录上下文）及必要的不同tenant/client隔离环境，资源属于指定测试Owner；不探测他人真实数据，不借另一用户凭据或HOME。跨租户需实际隔离环境，不让Web选择或覆盖业务tenant。 |
| F7（不用于生产 FULL） | 真机麦克风、无隐私音频样本、实际启用配置及真实语音Provider证据；未启用不自动打开，不用文字mock替代音频。 |
| F8 | 实际公共议事/团队入口、已落地协作合同、明确成员与权限。规划中的多成员能力列待实现，不把单承办闭环当高级协同通过。 |

**费用与授权：** 专用测试账号的正常业务调用按已授权范围执行并记录实际费用，不另设计扣费或退款演练。F5只供非生产专项；生产用例中的F6只用已授权测试账号及其自有资源，不要求跨租户造环境。

### 3.1 独立完成性审核与单项准备（2026-11-23）

**本次是定义审核，不是重新执行。** 52项均已逐项补齐自包含准备、目标动作及收尾；没有其他用例先通过才能执行的调度依赖。但不能据此声明52项当前均能跑通：账号资格、已部署能力、付费Provider、自然数据及取证入口仍须开跑前核实。旧批失败/未完成原件保留，不删失败项凑通过率。42项专项仅审核了生产边界，未承诺全部具备实现/隔离环境；现有排除项不恢复。

具体修正：TASK-05去掉无关的多候选前置；TASK-08不再为数量投影强制造状态变化；TALK-03不再同时要求“本轮新建”和借旧会话；TALK-10仅删除可删除的普通密议；SKILL-07不再依赖识图结果；DELIVERY-07允许合法幂等返回原结果，不强制一律报冲突；ARCHIVE-04在删除前验证B不可见，避免删完再看导致假通过；HELP-04只测当前版本和真实账号状态，不伪造旧版/首次状态。技能/交付用例准备简单真实产物，不以模型说明代替正式提交。

以下为权威JSON `standalonePreparation` 的同修订视图；每项 `cleanup` 及 `evidence_requirements` 可从单项计划读取。所有业务写均限定本项自有资源。准备步骤失败也必须留证，不用历史通过补洞；“可独立准备”不等于准备动作总会成功。

| 用例 | 本项独立准备 |
| --- | --- |
| JYT-ENTRY-01 | 使用专用未登录浏览器上下文和授权账号；先记录公开/受保护入口，正常登录、查看本人信息、退出；不退出其他用例的会话。 |
| JYT-ENTRY-02 | 独立登录，选本人一条可读事项和一份资料，记录来源入口、筛选和位置；没有详情样本时本项通过UI保存一条不承办草稿。 |
| JYT-ENTRY-03 | 本项上传专用PNG，建立自有待承办草稿并选择该文件，另选可读议事页面；记录未发送文字与固定引用，在同一浏览器依次切换320/390/1440宽及横竖/低高度，不接真机。 |
| JYT-ENTRY-05 | 独立登录，在本项专用草稿打开资料选择与预览两级弹层，记录触发元素；用真实键盘操作，不提交、不借其他用例的弹层状态。 |
| JYT-ENTRY-06 | 在本项专用草稿输入唯一标记，记录当前深层路由；独立执行返回、取消离开和明确离开，按现行草稿保存合同核对。 |
| JYT-ENTRY-07 | 读取当前有权可见好汉及地图/名册快照；只切本浏览器筛选和预览，不改变好汉状态，不为隐藏人数入口造数。 |
| JYT-TASK-01 | 独立准备空、文字、纯资料三份不同草稿；本项上传专用固定PNG并记录SHA，文字使用唯一标记；均不承办。 |
| JYT-TASK-03 | 独立准备两份唯一标记的新草稿，使用可交付短文字的已就绪自有好汉及当前报价；本项各确认一次，等待首轮正常终止，一份取消、一份正常验收并各自对账；不借其他用例完成这两条分支。 |
| JYT-TASK-04 | 使用本项专属仍可取消且无在途执行的事项及真实正式文件，或本项从草稿经正常承办生成简单文件；取消前固定成果ID/版本/长度/SHA及账本快照，不要求特定技能产物。 |
| JYT-TASK-05 | 本项保存一份不承办的草稿，上传两份不同专用PNG；修改标题、描述和资料后记录新版本，再原值保存。无需准备多候选或测试改选承办人。 |
| JYT-TASK-06 | 本项保存一份未承办草稿；在同一账号两个tab读同版，记录A/B草稿及版本；两页先后保存，不并发堆浏览器、不复用其他用例的事项。 |
| JYT-TASK-08 | 固定本人现有最近/待处理/归档记录及权威状态；至少一条可读目标，没有则本项正常保存一条不承办事项。按实际返回数量核对排序，不要求凑满上限或跨页。 |
| JYT-ASSIGN-01 | 独立保存一份需求，读取当前推荐并确认有至少两名合法可手选候选；记录候选ID/归属及原选择，不确认承办；缺第二候选记录资源不足，不改共享配置。 |
| JYT-ASSIGN-06 | 独立登录chcbz与ziyue；只读确认服务方本人已有公开接外单资格、能力和当前报价，委托方上传一份专属PNG；本项新建、委派、由服务方办理并由委托方验收。缺外单资格/候选不得自动开开关或借用其他任务。 |
| JYT-TALK-01 | 本项新建专属正式事项，正常承办并待首轮稳定；固定引用PNG和目标好汉，三轮依次要求提交带唯一标记的短文字、补一条约束、修改同一约束，逐轮等待终态，不要求复杂文件生成。 |
| JYT-TALK-02 | 选自有可密议好汉，本项新建历史话头并发送一条唯一标记短问，待回复后再新建空话头；记录两个ID，在新话头只留草稿，独立验证往返隔离。 |
| JYT-TALK-03 | 准备本项专属仍开放事项，先经正常UI请求提交含title/url/httpStatus三个确定值的合法JSON并下载留SHA；可核验现成自有准备件，但不得引用SKILL-02结果。本项显式选择该父成果后只读追问三个值。 |
| JYT-TALK-07 | 独立上传内容不同且含唯一标记的A/B两份文本；本项新建正式事项只绑定A，正常承办稳定后将B仅用于单条消息，下一轮不带B；固定请求引用、任务关联及实际可用资料，不要求模型主动拒绝其记得的文本。 |
| JYT-TALK-10 | 本项新建专用普通密议并留一条测试消息，另固定本人一条正式事项及成果只读基线；先取消、再确认删除该普通密议，核对基线未变；不删除不可删除的正式议事或他人话头。 |
| JYT-TALK-11 | 选择本人可读的活动书，固定版次/章节/段落及短选文；从阅读器选文起草和返回定位，本项记录草稿、出处及原文，其他来源仅在其现行入口支持时单列覆盖；不发送或承办。 |
| JYT-MATERIAL-01 | 本地准备专用PNG、UTF-8 JSON和正常单页PDF，记录各SHA/长度/MIME；从本项资料页一次选择多文件并逐项核对，不复用会被其他用例改名/升版的资源。 |
| JYT-MATERIAL-04 | 本项上传内容不同的A/B两份PNG，在专用草稿只选A；选择器改为B后取消，再重新打开选B并完成，记录每次本地草稿及持久关联。 |
| JYT-MATERIAL-05 | 本项通过当前合法上传/版本更新入口准备同一fileId的内容不同v1/v2；先将v1绑定专用事项再更新库到v2，记录两SHA；正常承办只读v1唯一标记。没有同文件更新入口/合法固定两版准备件时记录缺口，不用两个fileId冒充版本。 |
| JYT-MATERIAL-06 | 本项上传专属PNG，绑定专用事项并正常生成引用它的正式成果，待无在途执行后记录文件和成果ID/版本/SHA；本项改名及解除关系，不能复用其他项仍在使用的文件。 |
| JYT-MATERIAL-07 | 两授权账号独立登录，各自上传同名但不同字节的PNG并记录ID/版本/SHA；B在真实页面访问本项A的明确资源地址且对照自己的下载，不猜测第三人资源、不自动携A凭据。 |
| JYT-MATERIAL-08 | 本地准备正常小PPTX和不含可执行内容的自定义扩展名文本，各留SHA；本项上传、选择、查看不支持预览提示并从资料页下载；不需要先运行文档生成用例。 |
| JYT-MATERIAL-11 | 本项上传专属PNG用于文件起草；案卷分支使用合法自有固定案卷或本项正常生成、验收并归档一份短文件。记录两类来源，分别打开新草稿，不依赖ARCHIVE-07完成。 |
| JYT-SKILL-01 | 本项创建正常报价的专用事项并确认承办；在首次打开议事目录前开启采集，读取同事项权威技能目录；只读目录不等于技能执行，准备阶段的首轮另留事实。 |
| JYT-SKILL-02 | 本项独立新建网页操作事项，核对自有好汉实际就绪能力；预先只读确认受控robots.txt URL的状态、标题及内容基线，再请求真实浏览器截图和JSON，不能用curl或旧回执冒充浏览器。 |
| JYT-SKILL-03 | 本项独立新建检索事项，固定IANA来源URL及本次原文/取源时间；开启本项真实工具取源采集，再要求结论、两段短引文及sourceUrl JSON，不依赖网页操作用例。 |
| JYT-SKILL-04 | 本项独立新建文档事项；固定8人/总预算120文及24、28、48、12、8五项数据，预检本地PDF文本提取工具；一次生成中文单页PDF并正常预览下载。方案预算不是本项执行报价。 |
| JYT-SKILL-06 | 本项上传固定红方蓝圆PNG并记SHA；独立确认自有承办好汉具备该格式实际输入能力，新建正常报价事项，单次要求正式提交识别短文字，不借生图能力推断识图支持。 |
| JYT-SKILL-07 | 本项独立创建可生图的事项，经正常业务先正式提交一条明确的文字版本，固定父成果及文本；无在途执行后仅一次追加800×600白底红方蓝圆，不依赖SKILL-06的识别结果。 |
| JYT-SKILL-08 | 本项独立准备仍开放且有真实生成800×600白底红方蓝圆的事项；没有合格准备件则本项先经正常UI生成，固定父成果ID/版本/原图SHA及实际调用证据，然后单次编辑蓝圆为绿圆，不依赖SKILL-07执行。 |
| JYT-SKILL-09 | 离线选取有真实来源/父子关联且各自SHA固定的原生成图及编辑图，另准备固定RGB254背景负例，核对既有checker路径和Node工具；可使用合法历史原字节，不发线上生成，不继承旧checker结果；这只是产物检查而非新版生成链路验证。 |
| JYT-SKILL-10 | 本项按当前已启用合同分别准备DOCX、XLSX、PPTX三个独立事项和对应解析器；DOCX含唯一中文标题/两段正文，XLSX含2、3和合计5，PPTX两页含唯一标题；每个格式单次生成并解析内容/SHA，不一种格式覆盖全部、不要求PPTX在线预览。 |
| JYT-DELIVERY-01 | 本项专属事项内经正常业务交付合法JSON和PNG截图，或核验自有固定真实准备件；冻结ID/版本/长度/SHA，独立从UI预览下载，不要求先执行SKILL-02。 |
| JYT-DELIVERY-03 | 使用具有验收前两版本摘要和manifest的本人完成事项；无合格准备件则本项正常生成两版短文件、留摘要并验收，随后重认证核对历史并新建独立草稿；不重开旧终态，不依赖DELIVERY-07验收。 |
| JYT-DELIVERY-04 | 本项专属事项经正常业务生成至少两版短文字/文件且待验收，固定版本；分别从工具栏空选取消和固定消息选版入口核对，不借别的用例待验收事项。 |
| JYT-DELIVERY-07 | 本项专属待验收事项生成两版简单成果，两个tab先读同一权威版本并保留选择；A确认后B提交旧选择，接受服务端幂等返回原结果或明确冲突，均不得替换已接受manifest或重复结算。 |
| JYT-DELIVERY-08 | 本地独立准备坏PDF、已知密码PDF、正常多页PDF及大图，记录不同SHA/密码处理预期；本项上传后逐一预览，在浏览器窄宽/低高度检查；不注入服务故障，不要求物理设备。 |
| JYT-ECON-01 | 独立登录授权钱包，记录现有余额/流水及正常报价读取结果，按WEN整数合同核对UI和权威字段；无金额样本时本项保存一份需求读取报价但不承办，不改余额。 |
| JYT-ECON-05 | 本项独立新建可提交短文字的事项，固定当前报价与确认前账本；正常承办、两轮修订并验收一次，重新读同一结算；不依赖TASK-03资金分支，不以重新扣费测试幂等。 |
| JYT-AGENT-01 | 本项只读选两位有权查看的好汉，其中至少一位自有且已就绪；固定各自当前上报，不制造离线；依次查看并仅对自有好汉刷新技能一次，不变更安装或授权。 |
| JYT-ARCHIVE-01 | 本项只读选择本人有权读取的PUBLISHED/active维护job及READY书，固定jobId/workId/实际章节；确认好汉已具备任职和领域读取授权，再新建普通密议采集当轮读取证据；不得为测试导入/发布或改权限。 |
| JYT-ARCHIVE-02 | 独立选择现有两部READY活动书并记录各自版次及实际目录/章节，至少一部可前后翻章；只读核对，不导入新书、不借其他项修改后的版次。 |
| JYT-ARCHIVE-04 | 两个授权账号独立登录同一可读活动书；记录原书签/手札基线，A本项创建带唯一标记的私人记录；先在B核对不可见，再回A编辑/删除并对照共享正文，不删已有笔记。 |
| JYT-ARCHIVE-07 | 本项准备本人已完成且未归档的固定成果；无合格准备件则本项正常生成、验收短文件后留摘要，再收入案卷、重复操作及搜索重开；不复用其他项仍在修改的事项。 |
| JYT-HELP-02 | 只读选择本人自然已有、跨实际页大小的待处理列表，记录pageSize/游标/前两页ID及可打开目标；不足跨页则该断言缺前置，不能造几十条事项或把没有更多当分页通过。该数据条件须在开跑前确认。 |
| JYT-HELP-04 | 两账号各用独立浏览器上下文，记录当前引导版本和本人完成事实；通过现有帮助入口重看，依次稍后/跳过/完成，换身份核对不串；首次提示仅在本来未完成时核对，不重置服务端引导、不伪造旧版本。 |
| JYT-HELP-06 | 本项确认正常反馈入口及测试提交授权；使用不含隐私的唯一测试标记，先取消再提交一次；预开网络及回执取证，结果未知时按原意图核对，不补发。 |
| JYT-RELIABILITY-02 | 本项独立创建专属正式事项，准备未发送草稿和固定引用并开启采集；单次正常发送，刷新/重开原浏览器，再等待原请求终态并再次重开；不人为断网/杀进程，不依赖其他项留下的进行中请求。 |

**需优先核对的数据/资格条件：** ASSIGN-01两名合法候选；ASSIGN-06双方外单资格及就绪能力；MATERIAL-05同fileId的合法两版入口或固定准备件；ARCHIVE-01已发布job及领域读取授权；ARCHIVE-02两部可读活动书；HELP-02本人自然跨页待处理数据。其他项同样须核验自身能力/样本。本次未发请求重新确认这些资源，不把“已写准备方法”说成“现场前置已满足”。不足时保留该项具体失败原因，不改变全量分母、不批量造数。

## 4. 执行模式、证据与收尾

- `REAL_UI`：从真实页面触发，保留页面、网络请求与业务事实。文件checker/解析器是辅助断言，不能替代UI成功；UI拒绝/权限样本可辅以受控只读接口证据，明确区分。
- `ARTIFACT_CHECK`：直接核验具可追溯来源的固定原字节，保留样本 SHA 和本轮 checker 输出。本模式不触发线上操作，也不能证明生成或编辑业务链路通过。
- `ISOLATED_UI_FAULT`（仅专项）：仅专用隔离环境通过真实UI观察可控故障。模拟工具/响应、故障注入、合成事件只证明相应错误处理，**不替代真实Provider正常成功链路**。即使表中前提未重复写F5，带FAULT一律遵守隔离规则。
- 风险标签：READ只读、OWN_WRITE自有资源写、PAID可能计费、SHARED_WRITE共享资源变更、FAULT故障注入、BROWSER_UI为Agent可操作的浏览器/桌面交互；DEVICE限专项或排除项、TWO_ACCOUNT双账号。标签不是授权；未标PAID也须核对实际端到端调用是否收费。
- 可用性：VERIFY_DEPLOYED_ENTRY＝先核实部署入口，不承诺已上线；ISOLATED_AND_AUTHORIZED＝专用隔离资源和实际授权；CONTRACT_OR_IMPLEMENTATION_PENDING＝合同/实现待核实或未落地；FEATURE_FLAG_AND_REAL_DEVICE＝开关与真机；FEATURE_FLAG_AND_CONTRACT＝开关与已落地合同。不能仅因本地文件存在推断线上能力。
- 每个新执行批次绑定本目录修订及JSON SHA、实际部署摘要、工具版本、输入fixture SHA和完整执行范围。日志脱敏，不保存密钥、完整令牌或他人隐私。
- 回归单独计时，不受单次单元测试/构建发布10分钟上限限制；不向应用请求下传该deadline，不人为催促/中断以凑时间。性能先记录实际观测，不新增无依据阈值。
- 批次收尾不单列产品用例：按本轮事项ID核对金额、次数、归属及应释放预占，逐笔解释未释放原因，不要求整账号余额归零；钱包WEN与Provider用量分开记录，预算不重置，未知成本不填零。只关闭本轮自有browser/profile/collector，保留失败、SHA和必要恢复证据，不清生产身份/备份/他人缓存。

### FULL单批执行（仅明确要求全量时）：开跑前把夹具和证据接好

1. 固定本批 FULL 清单和部署身份，试登录两账号；按第3.1节逐项核对资源（跨页仅HELP-02需自然跨页待处理数据），核对可用候选、同fileId固定v1/v2、书与job、专属报价及取消/验收样本。检查实际执行环境中的解释器绝对路径、浏览器、解析器及证据目录可用性；shell可用不代表systemd的PATH也可用。系统原生文件选择器取消已移出生产 FULL，不以合成 `cancel` 替代。缺样本立即记录并继续独立用例，不为分页批量造数。
2. **先开采证再发一次性意图。** 预先验证能够从 UI 请求串到会话、父成果、实际工具/Provider 回执和固定文件字节；采集确认前事实、处理中状态、草稿、终态、账本。找不到采证入口时先查既有只读来源，不能用模型自述代替。原图和正式版本取证完成前，不取消、不验收、不归档。每次写入保留意图标识和权威结果，超时先对账再决定是否继续，不靠重放补证。
3. 同一个批次串行执行各独立用例，单浏览器按需使用双账号上下文或两个tab先后操作，不同时启动多条浏览器/业务队列；本项准备→执行→收尾完成后再下一项。某项失败不阻断其他用例，同项内走不下去的断言逐条记录。先尝试所有生产可执行步骤，再为不可执行/不可补证步骤记录具体原因。失败项仍保留原始证据，不用旧轮 PASS 补洞。
4. 在既有批次目录记录 `full-results.json`：`catalogSha256`、`scope`、`closingEvidence`（版本/对账相对路径）及按 FULL 顺序的 `cases`。每项含 `id`、`result`（成功/失败）、`finding`（实际观察、具体缺口或未执行原因）、`evidence`（本轮相对路径）；失败项另写 `failureKind`（行为不符、依赖失败、探针问题、缺前置、缺证据、入口未启用）。通过 `python3 ops/orchestration/jyt_regression_close.py "$batch/full-results.json" --catalog "$batch/catalog.json"` 收口。先重定向到批次内新临时文件，退出码为 0 才原子更名为 `REPORT.md` 并发布；不要直接重定向到既有报告。该工具检查清单、状态及证据引用，不执行 UI，也不判断证据是否足够；不能保证线上依赖必然成功。

### 功能上线后的按需验证（2026-11-29用户更新）

- **取消每次上线必须执行生产FULL的要求。** 发布Owner按实际变更及风险选择必要定向/CHANGE_IMPACT回归，保留相关身份/ACL、资金、幂等、事务与数据完整性测试，以及上线健康和制品核验；健康UP不替代必要业务验收。未执行FULL不再单独阻塞发布或收尾，也不自动补跑剩余全量用例。
- FULL目录继续用于明确要求的全量验证；单项及影响验证只报告所选范围，不强制使用上方要求完整FULL输入的收口模式。记录已测、未测及真实失败，不删除、改写历史结果，也不把未执行项或定向通过宣称为全量通过。
- 每次冻结当时目录及SHA、实际Web/API/Runtime版本和制品摘要、账号与本项输入；沿本节既有单项计划及收口工具，不另造runner/审批系统，不复用上次PASS。单项正常业务准备计入本项记录，失败不删除活动用例，重测另存原结果。
- 执行前核对现场健康、磁盘及负载现状，不凭历史健康判断；出现持续服务异常时停止新增业务写入，只读取证并明确剩余未执行原因，不通过制造故障、重启或无限重试完成回归。全量串行不承诺依赖永远成功，回归无10分钟限时。
- 42项专项不加入生产FULL；实际变更涉及这些风险时，在独立环境及授权范围另行验证。未实现、开关关闭、真机需求不冒称生产通过，本规则不授予部署/管理写权限。

### 单项执行记录模板（放当轮既有证据目录，不另建测试平台）

```text
批次 / 用例ID / 目录修订及SHA：
环境 / Web、API、Runtime、bridge版本及完整commit/tree/制品SHA：
测试Owner / 脱敏账号与tenant/client / 开关 / 权限及授权范围：
输入fixture、版本、SHA / 本项准备步骤、前置状态及核验结果：
实际UI入口与逐步操作 / 预期 / 实际：
状态及理由 / 起止时间 / 证据路径：
关联task/session/request/execution/tool/Provider ID（按实际可得）：
成果文件名、类型、长度、SHA / 权威终态 / 费用前后及累计预算：
失败现象 / 责任层根因 / 修复候选 / 重测记录（不覆盖原失败）：
收尾与残留副作用 / 缺失证据与未覆盖风险：
```

## 5. 生产 FULL 用例目录

下表“历史”只是旧核心编号引用；**本修订所有项仍NOT_RUN**。用例操作/断言均应逐条执行；JSON保留数组结构、独立准备、收尾与证据要求，分类规格链接为对应责任合同，不复制另一套权限或状态机规则。

<a id="cases-entry"></a>

### ENTRY · 入口、导航与响应式

责任合同：[juyiting-lightweight-workbench/spec.md](../juyiting-lightweight-workbench/spec.md) · [juyiting-ui-optimization/spec.md](../juyiting-ui-optimization/spec.md) · [juyiting-dual-orientation-experience/spec.md](../juyiting-dual-orientation-experience/spec.md) · [juyiting-live-map-preview/spec.md](../juyiting-live-map-preview/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-ENTRY-01<br>P0 · 登录、我的与退出 | F0；授权账号及未登录浏览器 | 1. 未登录进入聚义厅<br>2. 按实际认证入口登录并返回聚义厅<br>3. 打开我的及实际可用的账号入口<br>4. 从我的退出，再打开受保护入口 | 1. 未登录不展示私有数据<br>2. 登录后进入真实业务页而非原型；我的只展示真实账号能力<br>3. 退出后受保护操作不可继续；公开路由仍可访问，不改其他用户状态 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ENTRY-02<br>P1 · 四大工作台入口与返回 | F0；办事/事项/资料/我的均启用 | 1. 依次打开四入口<br>2. 进入一项详情<br>3. 返回来源列表 | 1. 入口和当前页一致<br>2. 保留来源筛选及合理滚动位置<br>3. 没有重复层或误创建事项 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ENTRY-03<br>P1 · 响应式布局与旋转切换 | F0；320/390/1440 浏览器视口，另准备未发送草稿与已选资料 | 1. 依次打开首页、事项、议事、资料，在三档视口检查可操作性<br>2. 保留有引用的草稿，打开预览并切换横竖屏和低高度，再关闭预览返回 | 1. 关键按钮及输入可操作，无遮挡、横向溢出或重复滚动<br>2. 不丢草稿和引用、不重复发送；地图与工作台状态不混用，预览可关闭 | READ, BROWSER_UI<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ENTRY-05<br>P1 · 弹层、键盘与焦点 | F0；键盘操作可用 | 1. 打开一级/子级弹层<br>2. Tab遍历<br>3. Esc逐层返回 | 1. 子级优先关闭<br>2. 焦点限制并恢复触发入口<br>3. 纯图标有无障碍名称<br>4. 不误提交 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ENTRY-06<br>P1 · 深层导航与未保存内容 | F0；详情内有草稿 | 1. 详情进入其他入口<br>2. 触发返回/未保存提示<br>3. 取消离开<br>4. 明确离开 | 1. 不静默丢失草稿<br>2. 按现有深度规则提示返回<br>3. 不残留背景锁或不可关闭面板 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ENTRY-07<br>P1 · 地图与名册互不污染 | F0；有实际可见好汉的地图与名册 | 1. 打开地图与名册<br>2. 切换名册状态筛选<br>3. 打开地图预览 | 1. 名册筛选不改地图人物事实<br>2. 只读预览不发起执行<br>3. 若实际出现隐藏人数入口，展开后与地图一致，不为触发入口造数 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-task"></a>

### TASK · 需求与事项生命周期

责任合同：[juyiting-unified-experience/spec.md](../juyiting-unified-experience/spec.md) · [juyiting-assignee-recommendation/spec.md](../juyiting-assignee-recommendation/spec.md) · [juyiting-ui-baseline-20261006/optimization/spec.md](../juyiting-ui-baseline-20261006/optimization/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-TASK-01<br>P0 · 文字、纯资料与空需求保存 | F0、F1；专用草稿和固定版本资料 | 1. 在空草稿上尝试提交<br>2. 输入有效文字，保存并查看待承办详情<br>3. 另用独立草稿只选固定版本资料，保存并查看详情 | 1. 空正文且无资料不创建事项<br>2. 文字及纯资料均可保存，标题兜底不截短正文，固定资料引用准确<br>3. 记录各事项ID和版本；保存不授权执行 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-TASK-03<br>P0 · 保存、报价、首轮与费用闭环 | F0、F2；取消和验收用不同自有事项，可复用符合条件的本轮业务流程 | 1. 从新草稿保存需求、查看推荐和报价，核对确认前事实<br>2. 确认承办一次，首轮出现后正常刷新一次<br>3. 分别追踪取消单和验收单至终态，按各自事项ID对账；不要求同时开单或指定技能 | 1. 保存和推荐不触发执行、预占或结算<br>2. 每单按当前确认报价冻结，不使用旧合成预览价<br>3. 无需额外开始按钮；只产生一次承办授权、首轮及预占，刷新读回同一首轮<br>4. 取消单足额退还，验收单只结算一次；两单均无剩余预占且未超授权 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-01 |
| JYT-TASK-04<br>P0 · 取消后保留历史成果 | F2；提前准备独立的自有可取消事项：至少一份正式提交的文件，有下载字节摘要，无在途操作；不依赖 PDF 或生图 | 1. 从该事项的真实界面取消并确认<br>2. 核对同一事项取消态及资金流水<br>3. 重新认证读取同一固定成果 | 1. 取消后关闭后续执行，原预占足额退回且不重复<br>2. 原文件下载 200，长度和 SHA 一致；不要求已开始的外部调用立即撤回 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-14 |
| JYT-TASK-05<br>P1 · 待承办编辑与无变化保存 | F0、F1；本项专用待承办事项及两份不同固定资料；无需多候选 | 1. 修改标题/描述/固定资料<br>2. 保存<br>3. 原值不变再次保存 | 1. 真实标题/描述/资料变化才推进需求版本并使旧推荐失效<br>2. 无变化不重复推荐或清空已有选择，不产生承办授权<br>3. 保存后的需求和资料与本次明确修改一致 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-TASK-06<br>P1 · 编辑并发与迟到保存 | F0；同一待承办事项两个自有tab | 1. 两tab读取同版<br>2. A保存<br>3. B保存旧版<br>4. 按页面冲突说明处理 | 1. 拒绝静默覆盖<br>2. 不丢新需求/资料<br>3. 保留可核对原操作与草稿<br>4. 不重复写入 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-TASK-08<br>P1 · 首页最近与待处理投影 | F0；本人实际最近/待处理记录及可打开目标，不要求凑满上限 | 1. 查看首页最近/待处理/归档，记录实际返回范围<br>2. 打开目标核对状态并正常返回<br>3. 重新读取首页投影 | 1. 按现行排序与数量投影真实记录<br>2. 重读与目标权威状态一致；若本项无状态变更则不强制制造变更<br>3. 首页摘要不替代完整列表，不多次全量加载 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-assign"></a>

### ASSIGN · 推荐、承办与外部委派

责任合同：[juyiting-assignee-recommendation/spec.md](../juyiting-assignee-recommendation/spec.md) · [juyiting-external-commission-mvp/spec.md](../juyiting-external-commission-mvp/spec.md) · [juyiting-agent-skill-display/spec.md](../juyiting-agent-skill-display/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-ASSIGN-01<br>P0 · 推荐解释与手动选择 | F0；至少两名合法候选 | 1. 保存需求<br>2. 查看真实推荐<br>3. 改选其他候选<br>4. 返回详情 | 1. 推荐是建议而非指派<br>2. 展示可解释的实际候选<br>3. 手动选择的候选与详情一致<br>4. 未确认无执行 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ASSIGN-06<br>P1 · 外单完整委派与验收 | F0、F1、F6；外部委派授权及预算 | 1. 委托方确认外部承办并带固定资料<br>2. 服务方办理<br>3. 委托方选版验收 | 1. 仅授予本事项资料<br>2. 不需服务方额外逐单审批<br>3. 正式交付可验收<br>4. 私聊与其他事项不泄漏 | TWO_ACCOUNT, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-talk"></a>

### TALK · 正式议事、密议与多轮上下文

责任合同：[juyiting-multimedia-deliberation/spec.md](../juyiting-multimedia-deliberation/spec.md) · [juyiting-conversation-sessions/spec.md](../juyiting-conversation-sessions/spec.md) · [juyiting-codex-fast-context-20260925/spec.md](../juyiting-codex-fast-context-20260925/spec.md) · [juyiting-ui-baseline-20261006/optimization/detailed-design.md](../juyiting-ui-baseline-20261006/optimization/detailed-design.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-TALK-01<br>P0 · 正式议事三轮与发送状态 | F0、F2；自有进行中事项，有草稿、引用及明确目标 | 1. 发送首问一次，观察处理中发送状态及已提交草稿<br>2. 正常终态后追问<br>3. 再修改一项约束，核对三轮关联 | 1. 请求、回合、消息绑定清晰，只面向授权目标<br>2. 处理中不能重复提交或自动并行排队；成功只清本轮提交的草稿<br>3. 终态解锁下一轮并消费前文，不重发首问 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-TALK-02<br>P1 · 普通密议新建、历史和草稿隔离 | F0；自有好汉的普通密议入口及有可识别消息的历史话头 | 1. 从好汉详情进入密议并新建话头，留下草稿不发送<br>2. 打开历史话头查看消息，再返回新话头 | 1. 目标明确，普通密议不绑定taskId、不自动创建正式事项<br>2. 两个话头的历史及草稿不串用；返回恢复原话头草稿，切换不发送消息 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-TALK-03<br>P0 · 跨轮读取旧JSON而非信封 | F2；本项自有未关闭事项中已提交的合法三字段JSON，记录父成果ID/版本/SHA | 1. 在本项自有未关闭事项显式关联原JSON所在成果版本，发送一次只读追问并核对父成果ID<br>2. 读取title/url/httpStatus并对照原字节<br>3. 对比本次操作前后执行及文件目录 | 1. 值与原文件一致<br>2. 无新EXECUTE/文件<br>3. 合法成果JSON不按接口响应信封误验 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-05 |
| JYT-TALK-07<br>P0 · 资料作用范围与临时引用 | F0、F1、F2；任务资料和仅本条资料各一份 | 1. 在议事选择本任务/仅本条/不带资料<br>2. 发送<br>3. 下一轮再核对 | 1. 仅发送声明范围的固定版本<br>2. 临时移除不删任务持久关联<br>3. 无资料不隐式授权整个文件库 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-TALK-10<br>P1 · 记录删除与关联资源 | F0；本项专用可删除普通密议；本人一条正式事项及成果只读基线 | 1. 打开本项普通密议记录并取消删除<br>2. 再确认删除该密议<br>3. 检查本人基线事项及正式成果未变 | 1. 取消不变更<br>2. 删除仅本话头合法范围<br>3. 不级联删除事项/正式成果<br>4. UI按当前能力如实处理 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-TALK-11<br>P1 · 选文保存与起草不发送 | F0；普通执行用自有回复、典籍或案卷的可选文字并记录原文和来源；覆盖典籍引用起草时使用本人可读活动版，记录版次、段落和选文 | 1. 选中文字保存片段或引入需求；典籍分支从阅读器引用起草<br>2. 核对草稿选文及出处；典籍分支返回并核对原版、原段<br>3. 退出并清理本轮专属草稿，不提交需求 | 1. 选文截取范围及来源准确；典籍引用返回原版原段<br>2. 摘录不冒充全文<br>3. 不发消息、不承办、不自动执行正式事项 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-material"></a>

### MATERIAL · 资料选择、上传、固定版本与工作空间

责任合同：[juyiting-creative-delivery-mvp/spec.md](../juyiting-creative-delivery-mvp/spec.md) · [juyiting-ui-baseline-20261006/optimization/spec.md](../juyiting-ui-baseline-20261006/optimization/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-MATERIAL-01<br>P0 · 工作空间上传、列表与原字节下载 | F0、F1；本人工作空间，使用可辨认的专用文件名；至少两份不同文件同批提交，样本覆盖PNG/JSON/PDF | 1. 从资料页选择并上传固定测试文件<br>2. 刷新列表并打开各文件详情<br>3. 逐项认证下载并对照原文件 | 1. 逐项显示成功，每项只产生一个固定版本；列表和详情的fileId及版本一致，文件名、大小及类型正确<br>2. 未预览时列表不读取整文件<br>3. 逐项下载字节及SHA均与原文件一致 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-MATERIAL-04<br>P1 · 资料弹层完成与取消 | F0、F1；已有选中资料 | 1. 打开选择器<br>2. 改选资料<br>3. 取消<br>4. 再打开并完成 | 1. 取消保留原选择且不提交关联<br>2. 完成才带入<br>3. 窄屏预览/关闭/焦点恢复正常<br>4. 不自动发送 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-MATERIAL-05<br>P0 · 固定版本而非最新文件 | F0、F1；同文件两个不同内容版本 | 1. 选择版本1绑定事项<br>2. 文件库新增版本2<br>3. 原事项执行读取 | 1. 原授权仍读版本1且摘要匹配<br>2. 不会静默读最新版本<br>3. 新选择需明确绑定新版本 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-MATERIAL-06<br>P1 · 重命名与解除事项关联 | F0、F1；固定版本已绑定专用事项 | 1. 重命名文件<br>2. 从事项解除关系<br>3. 读取原历史成果/库文件 | 1. 名称与内容身份分离<br>2. 解除关系不误删库文件/正式成果<br>3. 原已提交来源仍按权限可核对 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-MATERIAL-07<br>P0 · 跨用户文件越权 | F0、F6；各有私有同名文件 | 1. A选择文件<br>2. B通过真实页面尝试访问A私有固定资源<br>3. 查看拒绝 | 1. 页面及下载均无内容泄漏<br>2. 不能凭猜ID/URL取得权限<br>3. 相同文件名不串身份 | TWO_ACCOUNT<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-MATERIAL-08<br>P1 · 存储与预览能力分离 | F0、F1；PPTX和不支持在线预览格式 | 1. 上传/选择文件<br>2. 打开预览<br>3. 到资料页下载 | 1. 不支持在线预览如实说明<br>2. PPT/PPTX不恢复逐页渲染<br>3. 仍可存储、授权下载并校验原字节 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-MATERIAL-11<br>P1 · 从文件与案卷起草事项 | F0、F1；可读文件/案卷 | 1. 从文件详情或案卷选起草<br>2. 查看新需求<br>3. 返回 | 1. 固定fileId/version与出处保留<br>2. 不携私人sourceRef或他人targetAgentId<br>3. 不自动提交/承办 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-skill"></a>

### SKILL · 全部现有技能与产物质量

责任合同：[juyiting-skill-execution/spec.md](../juyiting-skill-execution/spec.md) · [juyiting-skill-execution/responsibility-boundaries.md](../juyiting-skill-execution/responsibility-boundaries.md) · [juyiting-skill-execution/core-ui-regression.md](../juyiting-skill-execution/core-ui-regression.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-SKILL-01<br>P0 · 首次技能目录一致性 | F0、F2；进行中事项首次进议事 | 1. 首次展开目录，不手动刷新<br>2. 按本事项同次权威目录逐项核对名称、版本、可调用状态与数量 | 1. 自动显示真实可调用项<br>2. 不出现假0项/须手动刷新才恢复<br>3. 安装不等于本任务授权 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-02 |
| JYT-SKILL-02<br>P0 · 网页操作：截图和JSON | F2、F3；可用browser-workbench | 1. 只读打开自控robots.txt<br>2. 交付截图及title/url/httpStatus JSON<br>3. 核对真实工具 | 1. selected action与技能绑定正确<br>2. 真实浏览器而非curl或伪造截图<br>3. 状态/标题/URL与本次受控页面基线一致；如基线变化先解释，不套用历史SHA<br>4. RESULT_COMMITTED | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-03 |
| JYT-SKILL-03<br>P0 · 信息检索真实取源 | F2、F3；可用web-research | 1. 实际读取IANA来源<br>2. 交付结论、两段短引文及sourceUrl的JSON | 1. 真实本轮取源且回执可追踪<br>2. 引文/日期与原文一致<br>3. 不得凭模型记忆或解释判成功 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-06 |
| JYT-SKILL-04<br>P0 · 中文PDF制作 | F2、F3；document-workbench就绪 | 1. 只执行一次生成120文8人活动方案PDF<br>2. UI预览<br>3. 下载提取文本 | 1. 一页中文可读<br>2. 24/28/48/12/8合计120<br>3. 预览非无限loading<br>4. 文件名/类型/字节真实 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-07 |
| JYT-SKILL-06<br>P0 · 图片识别提交文字 | F2、F3；固定红方蓝圆PNG，自有承办人具备可传入该格式的已就绪能力，不能仅凭生图技能或报价认定可识图 | 1. 仅要求识别并提交一句文字<br>2. 核对模型实际载体和提交成果 | 1. 输入摘要匹配<br>2. 红色正方形/蓝色圆形正确<br>3. 不生图<br>4. 文字正式待验收<br>5. 原生阅读不伪称独立执行技能 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-09 |
| JYT-SKILL-07<br>P0 · 修订子轮自动生图 | F2、F3；本项独立准备的原正式文字成果已提交，不要求先跑识图用例 | 1. 仅一次要求保留文字并追加800×600白底红方蓝圆<br>2. 等正常修订及执行 | 1. 一次修改自然触发修订子轮、真实生成并正式提交，无需催促<br>2. 保留原识别文字<br>3. 下载验证800×600纯白不透明底、左红方右蓝圆、无文字<br>4. 独立调用回执仅一次，不要求供应商参数恰用特定字段表达尺寸和背景 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-10 |
| JYT-SKILL-08<br>P0 · 图片编辑与原图保留 | F2、F3；专用未关闭事项中有真实生成且可读的固定PNG | 1. 在专用且未关闭的事项中显式关联原PNG所在成果版本，核对父成果ID，仅一次要求蓝圆改绿、保留红方白底/800×600<br>2. 预览下载<br>3. 读取原图 | 1. 来源真实为原生成图<br>2. 绿圆/红方/无文字符合视觉要求<br>3. 原图独立且SHA不变<br>4. 不宣称未编辑区逐像素相同 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-11 |
| JYT-SKILL-09<br>P0 · 严格背景与透明度 | F3；有可追溯来源的原生成图及对应编辑图原字节、254负例 | 1. 运行既有背景checker<br>2. 核对前景框/8px排除区<br>3. 验证254负例 | 1. 全图alpha255<br>2. 颜色定义前景框及8px外所有像素RGB255<br>3. 254负例失败<br>4. 不能把固定条带遇图形误判成背景<br>5. 不证明全语义背景 | READ<br>ARTIFACT_CHECK<br>VERIFY_DEPLOYED_ENTRY | JYT-17 |
| JYT-SKILL-10<br>P1 · DOCX/表格/PPTX按实际能力交付 | F0、F1；已启用document-workbench所支持格式 | 1. 分别提出明确格式输入/修改/生成请求<br>2. 下载<br>3. 用对应解析器或应用核对 | 1. 每种格式独立记录执行/内容/SHA<br>2. PPTX仅文件交付无在线渲染要求<br>3. 不支持能力明确说明不伪造成功 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-delivery"></a>

### DELIVERY · 成果、预览、选版与验收

责任合同：[juyiting-unified-experience/spec.md](../juyiting-unified-experience/spec.md) · [juyiting-creative-delivery-mvp/spec.md](../juyiting-creative-delivery-mvp/spec.md) · [juyiting-ui-baseline-20261006/optimization/spec.md](../juyiting-ui-baseline-20261006/optimization/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-DELIVERY-01<br>P0 · JSON和截图预览下载 | F2；网页输出已提交 | 1. 真实点JSON预览<br>2. 点截图预览<br>3. 认证下载同输出 | 1. 内容而非响应信封展示<br>2. 图片实际加载<br>3. 长度/SHA与目录相符<br>4. 议事预览不新增下载按钮 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-04 |
| JYT-DELIVERY-03<br>P0 · 完成态、历史成果与独立重新办理 | F0、F2；本人已完成事项，具有同一事项验收前留存的两个版本、字节摘要及验收绑定；可复用历史事项，不重开终态 | 1. 重新认证，打开已完成事项及原议事<br>2. 读取两个历史成果版本并对照验收前SHA<br>3. 查看完成态操作，明确新建另一需求，不承办 | 1. 两个历史版本可正常下载，长度及SHA一致，查看不扣费<br>2. 完成态不继续执行、催验收或再次验收<br>3. 新建需求独立于旧事项，不沿用旧执行或授权 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-13 |
| JYT-DELIVERY-04<br>P1 · 工具栏验收与空选择 | F0、F2；至少两版可验成果 | 1. 从工具栏打开验收<br>2. 保持空选<br>3. 取消<br>4. 再从某消息验收 | 1. 工具栏默认不选<br>2. 消息入口只预选固定版<br>3. 取消不提交<br>4. 空选不能错误结算 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-DELIVERY-07<br>P0 · 验收冲突与重复提交 | F0、F2；两个tab同一交付 | 1. A选版确认<br>2. B以旧版本确认<br>3. 刷新/核对原操作 | 1. 旧选择不能替换已接受manifest；允许明确冲突或幂等返回原已接受结果<br>2. 原操作可查且不重复结算或生成<br>3. 刷新后两页收敛到同一权威验收结果 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-DELIVERY-08<br>P1 · 损坏、加密PDF与大图布局 | F0、F1；坏PDF/密码PDF/长页/临界高度文件 | 1. 逐项打开预览<br>2. 输入密码或按错误返回<br>3. 分页/缩放/关闭 | 1. 坏文件明确失败<br>2. 密码不假成功<br>3. 经典滚动条/临界高度不反复重绘<br>4. 移动端contain与页码正确 | READ, BROWSER_UI<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-econ"></a>

### ECON · WEN钱包、报价与成本

责任合同：[agent-economy-marketplace/beta-wen-billing.md](../agent-economy-marketplace/beta-wen-billing.md) · [task-scheduling/spec.md](../task-scheduling/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-ECON-01<br>P0 · WEN金额和无SILVER兼容 | F0；授权测试钱包/明确币种样本 | 1. 打开钱包/报价/资金记录<br>2. 查看API权威字段及页面 | 1. 当前合同统一WEN及amountMinor整数<br>2. 不靠SILVER兼容兜底<br>3. 无误乘汇率或浮点精度损失 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ECON-05<br>P0 · 验收幂等及多轮固定报价 | F0；明确报价的一事项多轮修改 | 1. 确认报价<br>2. 多轮议事/修订<br>3. 验收一次<br>4. 重读结算 | 1. 按现行固定报价结算，不按Provider实际成本追补<br>2. 重新打开结算结果不新增扣费<br>3. 清晰区分费用与方案内预算 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-agent"></a>

### AGENT · 好汉、技能管理、岗位与托管

责任合同：[juyiting-agent-model-governance/spec.md](../juyiting-agent-model-governance/spec.md) · [juyiting-agent-skill-display/spec.md](../juyiting-agent-skill-display/spec.md) · [juyiting-skill-execution/management-contract.md](../juyiting-skill-execution/management-contract.md) · [runtime-self-host-onboarding/spec.md](../runtime-self-host-onboarding/spec.md) · [agent-economy-marketplace/beta-wen-billing.md](../agent-economy-marketplace/beta-wen-billing.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-AGENT-01<br>P0 · 名册、模型就绪与只读技能刷新 | F0；两名有权查看的好汉，其中一名为自有已就绪好汉；不人为制造离线或缺模型 | 1. 分别打开两位好汉详情，对照各自当前上报事实<br>2. 在自有已就绪好汉详情点击技能刷新一次，再返回并打开同一详情 | 1. 默认模型、安装和就绪按人独立展示；自然缺值不借上一位、不泄漏渠道或凭据，不把默认模型当实际调用模型<br>2. 刷新后仍是同一好汉，技能名称和版本与其权威目录一致；不安装、卸载或发起任务授权 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-archive"></a>

### ARCHIVE · 典籍、阅读器、手札与案卷

责任合同：[archive-agent-maintenance/spec.md](../archive-agent-maintenance/spec.md) · [archive-pavilion-reader-mvp/spec.md](../archive-pavilion-reader-mvp/spec.md) · [juyiting-lightweight-workbench/spec.md](../juyiting-lightweight-workbench/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-ARCHIVE-01<br>P0 · 普通密议查询典籍维护事实 | F0、F4；自有可读已发布job | 1. 新建普通密议<br>2. 由具备任职和安装授权的好汉通过本轮只读领域接口读取固定job，不要求名为archive_read的工具<br>3. 核对UI及工具回执 | 1. 真实当轮查询标题/workId/PUBLISHED/active/章节数<br>2. taskId为空<br>3. 无导入/发布/重试<br>4. 不是目录列举能力证明 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | JYT-15 |
| JYT-ARCHIVE-02<br>P1 · 书架、目录与逐章阅读 | F0、F4；两部可读活动书，按各自实际章节核对，无须章节数不同 | 1. 书架选书<br>2. 目录<br>3. 前后章<br>4. 切书 | 1. 按活动READY版/实际章节数读取<br>2. 不硬编码水浒传/120章/必需引首<br>3. 不混读两个版本 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ARCHIVE-04<br>P1 · 书签与私人手札 | F0、F4、F6；专用可清理笔记 | 1. A创建带本项标记的书签与私人手札并记录ID/锚点<br>2. B在同一可读书及位置核对看不到A私人记录<br>3. 回A编辑、删除本项记录并核对共享正文及原有记录 | 1. 固定选文锚点/版本正确<br>2. 仅A可见私人内容<br>3. 不误删共享正文 | OWN_WRITE, TWO_ACCOUNT<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-ARCHIVE-07<br>P1 · 成果入案卷与重复归档 | F0、F2；专用可归档成果 | 1. 已完成成果收入案卷<br>2. 重复点击<br>3. 搜索重开 | 1. 归档记录关联固定来源且幂等<br>2. 不是再次验收/生成<br>3. 下载内容与已提交版本一致 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-help"></a>

### HELP · 我的、消息、帮助与反馈

责任合同：[juyiting-lightweight-workbench/spec.md](../juyiting-lightweight-workbench/spec.md) · [juyiting-ui-optimization/spec.md](../juyiting-ui-optimization/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-HELP-02<br>P1 · 消息页：待处理事项分页和定位 | F0；自有待处理事项跨页，至少一项可打开 | 1. 从首页进入消息<br>2. 记录待处理列表，读取更多事项<br>3. 打开可进入的事项，核对目标<br>4. 返回消息页 | 1. 追加下一页，已显示的事项不丢失、不重复<br>2. 进入所选事项而非其他事项<br>3. 首页有限投影不限制独立消息页<br>4. 查看和返回不触发验收、归档或其他事项变更 | READ<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-HELP-04<br>P1 · 当前版本新手引导重看与账号隔离 | F0；当前已上线引导、帮助重看入口及两个授权账号，记录各自真实完成状态 | 1. 通过现有入口打开当前版本引导，首次提示仅核对自然未完成账号<br>2. 正常选择稍后/跳过/完成并从帮助重开<br>3. 切至另一个独立认证账号，读取其引导状态 | 1. 当前身份的选择不覆盖另一身份，引导版本按实际部署记录，不模拟历史升级<br>2. 引导本身不创建、发送或承办事项<br>3. 桌面及窄浏览器视口定位到真实可见入口，不要求真机 | OWN_WRITE, TWO_ACCOUNT<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |
| JYT-HELP-06<br>P1 · 反馈取消与正常提交 | F0；反馈入口允许测试账号提交，内容标明测试且不含隐私 | 1. 编辑反馈后取消，核对未提交<br>2. 重新填写并明确提交一次 | 1. 取消没有提交请求<br>2. 页面显示提交结果，本次只有一条有效提交记录 | OWN_WRITE<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-voice"></a>

### VOICE · 语音输入输出与实时会话

责任合同：[juyiting-voice-conversation/spec.md](../juyiting-voice-conversation/spec.md) · [juyiting-voice-realtime/spec.md](../juyiting-voice-realtime/spec.md)。

本分类的4项真实录放音/实时通话用例均不在 Agent FULL 中。

<a id="cases-reliability"></a>

### RELIABILITY · 异常恢复、隔离与系统稳定性

责任合同：[juyiting-execution-recovery/spec.md](../juyiting-execution-recovery/spec.md) · [account-security-foundation/spec.md](../account-security-foundation/spec.md) · [juyiting-skill-execution/responsibility-boundaries.md](../juyiting-skill-execution/responsibility-boundaries.md) · [api-performance-3s-slo/spec.md](../api-performance-3s-slo/spec.md)。

| ID / 优先级 / 场景 | 前提 | 操作 | 预期断言 | 风险 / 模式 / 可用性 | 历史 |
| --- | --- | --- | --- | --- | --- |
| JYT-RELIABILITY-02<br>P0 · 刷新与浏览器重开恢复 | F0、F2；进行中及已完成请求 | 1. 发送一次<br>2. 刷新/重开页面<br>3. 打开原事项/执行 | 1. 只恢复原请求/成果<br>2. 不重新发POST/Provider调用<br>3. 草稿/引用和终态按各自事实恢复 | OWN_WRITE, PAID<br>REAL_UI<br>VERIFY_DEPLOYED_ENTRY | 无 |

<a id="cases-collab"></a>

### COLLAB · 公共议事、团队与扩展协作

当前无生产回归用例；另行安排的协作专项见下表。移除回归用例不改变产品合同或缺陷结论。

### 非生产专项（SPECIAL_ONLY，不在上述生产目录）

以下原用例完整步骤保存在 JSON 的 `specialCases`，仅供另行安排；不进入 CORE、FULL、CHANGE_IMPACT 或生产通过率。

| ID | 场景 |
| --- | --- |
| JYT-ENTRY-08 | 加载、空态与失败态 |
| JYT-TASK-10 | 取消与执行/验收并发 |
| JYT-ASSIGN-02 | 推荐失败、重读及报价未知 |
| JYT-ASSIGN-04 | 离线或忙碌候选 |
| JYT-ASSIGN-05 | 外部好汉接单开关及资格 |
| JYT-ASSIGN-07 | 候选变更与旧授权失效 |
| JYT-TALK-05 | 话头切换与迟到消息 |
| JYT-TALK-09 | 停止回复与取消事项分离 |
| JYT-MATERIAL-02 | 多文件串行上传与中途失败 |
| JYT-MATERIAL-03 | 上传未知结果核对 |
| JYT-MATERIAL-10 | 预览切换与资源释放 |
| JYT-SKILL-11 | 合法工具故障与协议错误展示 |
| JYT-SKILL-12 | 新技能通用接入与隔离 |
| JYT-DELIVERY-09 | 成果来源未确认与读取失败 |
| JYT-ECON-02 | 余额不足原子拒绝 |
| JYT-ECON-04 | 失败或未知执行的资金收口 |
| JYT-ECON-06 | 人民币用量、迟到回执和未知成本 |
| JYT-ECON-07 | 赠送领取、刷新与重复领取 |
| JYT-ECON-08 | 报价变更、缺价与过期意图 |
| JYT-AGENT-02 | 刷新技能与能力代际 |
| JYT-AGENT-03 | 普通技能安装/升级/停用/卸载 |
| JYT-AGENT-04 | 安装升级失败、未知及保旧版 |
| JYT-AGENT-05 | 岗位技能与普通手动安装边界 |
| JYT-AGENT-06 | 技能管理密议写操作 |
| JYT-AGENT-07 | 邀请托管首期与续费 |
| JYT-AGENT-08 | 移除、收尾及跨用户重新邀请 |
| JYT-AGENT-09 | 免费重整/自托管重连 |
| JYT-ARCHIVE-05 | 典籍选文提问；生产 API 未启用，需另在获授权环境打开开关 |
| JYT-ARCHIVE-08 | 典籍草稿、校验及受控发布 |
| JYT-ARCHIVE-09 | 书籍版本切换及并发维护 |
| JYT-HELP-05 | 反馈提交未知结果与迟到回执 |
| JYT-VOICE-04 | 断网、解码及转写失败 |
| JYT-RELIABILITY-01 | 断网重连与漏事件补读 |
| JYT-RELIABILITY-03 | UNKNOWN与RECOVERY_REQUIRED |
| JYT-RELIABILITY-04 | Runtime/工具Owner重启恢复 |
| JYT-RELIABILITY-05 | 登录过期与换身份迟到响应 |
| JYT-RELIABILITY-06 | 跨事项、Agent和租户隔离 |
| JYT-RELIABILITY-07 | 业务拒绝与5xx可诊断性 |
| JYT-RELIABILITY-08 | 多tab事件乱序与重复回执 |
| JYT-RELIABILITY-09 | 性能与资源生命周期观测 |
| JYT-COLLAB-04 | 局部失败、退出与其他成员 |
| JYT-COLLAB-05 | 协调管理及资源权限 |

## 6. 旧17项映射与历史证据

- [旧核心手册](../juyiting-skill-execution/core-ui-regression.md)、[固定通过基线](../juyiting-skill-execution/core-ui-regression-baseline.json)、[背景checker](../juyiting-skill-execution/tools/check-flat-graphic-background.mjs)保留原字节及SHA，不以新全局目录覆盖。
- 历史R5报告：[report.md](/home/isp/state/juyiting-root-cause-20261109/full-r5/report.md)；[verification-summary.json](/home/isp/state/juyiting-root-cause-20261109/full-r5/verification-summary.json)。历史候选：Web1.16.136 `092962d10134970851159e6ae348597700b55d19`；API1.1.47-SNAPSHOT `cbeab0d8c51fc7fdabfb724a71bde35251dac955`；Runtime1.3.71 / bridge1.1.59 `01914a4f8b1777e0e7496548d240cb46d138efde`。
- R5历史结论为 `PASS_WITH_ORACLE_CORRECTION`：旧JYT-17固定条带碰到前景抗锯齿；保留原252/249非白计数，修正为饱和颜色定义前景框、排除框及8px后严格RGB255/全图alpha255，254负例失败。**不证明全语义背景或未编辑区逐像素不变。**旧R4失败不重标。

| 原ID | 全局ID | 场景 |
| --- | --- | --- |
| JYT-01 | JYT-TASK-03 | 新建、确认承办及费用闭环 |
| JYT-02 | JYT-SKILL-01 | 首次技能目录一致性 |
| JYT-03 | JYT-SKILL-02 | 网页操作：截图和JSON |
| JYT-04 | JYT-DELIVERY-01 | JSON和截图预览下载 |
| JYT-05 | JYT-TALK-03 | 跨轮读取旧JSON而非信封 |
| JYT-06 | JYT-SKILL-03 | 信息检索真实取源 |
| JYT-07 | JYT-SKILL-04 | 中文PDF制作 |
| JYT-08 | JYT-SKILL-05 | PDF多轮修订（仅历史，现行退役） |
| JYT-09 | JYT-SKILL-06 | 图片识别提交文字 |
| JYT-10 | JYT-SKILL-07 | 修订子轮自动生图 |
| JYT-11 | JYT-SKILL-08 | 图片编辑与原图保留 |
| JYT-12 | JYT-DELIVERY-02 | 原文字与编辑图两项选版验收（仅历史，现行退役） |
| JYT-13 | JYT-DELIVERY-03 | 完成后历史成果可读 |
| JYT-14 | JYT-TASK-04 | 取消后保留历史成果 |
| JYT-15 | JYT-ARCHIVE-01 | 普通密议查询典籍维护事实 |
| JYT-16 | JYT-TALK-04 | 密议续轮真实查询技能（仅历史，现行退役） |
| JYT-17 | JYT-SKILL-09 | 严格背景与透明度 |

## 7. 维护要求

本修订盘点原 75 项生产用例与 42 项专项，以步骤、可观察断言和执行边界判断重复：同一普通操作归一处，保留原有独立风险断言；不同权限、终态、负例或环境不按相似标题删除。

- **按要求退役（不转入专项）**：`COLLAB-01`、`SKILL-05`、`DELIVERY-06`、`TALK-04`、`DELIVERY-02`、`DELIVERY-05`、`ARCHIVE-06`、`ARCHIVE-10`。上轮原始失败结论不改写；`COLLAB-01` 的已确认问题不因退役而关闭。第6节仅保留原17项历史映射，其中 `SKILL-05`、`DELIVERY-02`、`TALK-04` 不在当前 CORE/FULL。
- **重复流程并入保留项**：

| 移除的独立用例 | 保留位置及覆盖 |
| --- | --- |
| ENTRY-04、HELP-01 | 分别并入 ENTRY-03 的视口/旋转检查和 ENTRY-01 的登录/我的/退出流程 |
| TASK-02 | TASK-01 覆盖文字、纯资料和空提交 |
| ASSIGN-03、ECON-03 | TASK-03 同一业务链路核对报价、确认、首轮刷新及资金终态 |
| TALK-08、TALK-12 | 分别并入 TALK-01 的发送状态和 TALK-02 的密议切换 |
| MATERIAL-12 | MATERIAL-01 一次多文件上传，逐项检查版本及原字节 |
| TASK-09 | DELIVERY-03 一次进入完成态，核对只读、历史下载及独立新办 |
| AGENT-10 | AGENT-01 在同一好汉详情检查只读刷新 |
| RELIABILITY-10 | 第4节批次收尾，继续核对资金和自有资源，不计产品用例 |

非生产专项保留 42 项：反馈未知回执、执行失败或未知的资金收口只测专项差异，不再重复正常反馈和取消账务的步骤。跨账号文件/手札隔离、完成态与取消态历史可读、业务重进与异常重连等验证的是不同边界，不互相替代。

新功能或合同变化直接更新责任分类中的具体步骤/断言、fixture和对应JSON；新增ID稳定递增，不复用已退役ID。变更目录修订和执行选集时保留旧执行记录绑定的原目录快照/SHA。目录完整性静态检查只证明定义可读和导航有效，不证明实现、线上可用或回归通过。本轮文件落盘不等于已Git提交、推送或合入。

## 8. 2026-11-14会话收口快照（非新的全量通过基线）

核对保留的`/home/isp/state/cyf-runtime-lease-separation-20261112/task-ui-20261113-224052/full-regression-status.json`：119项中**33 PASS、1 FAIL、85 NOT_RUN**。该文件按各用例记录当时组件版本/证据，不对应一个全部通过的新候选；本次只读汇总，未重跑UI或资金验收。

- 明确失败：`JYT-TALK-01`正式议事连续三轮。原事项678第二轮多行`reviewReason`被写入/历史读取/Web消费者按单行标识规则拒绝，事务回滚，未取得多轮→验收→结算闭环证据。API修复已到`377132f786`，Web修复已到`f64c127`并合入develop，但合入不等于安装或原事项复验通过。
- 单个事项创建→承办→执行→文字/文件选版验收→完成及归档已有分项证据；其中事项674首次只返回文件，补充文字轮后才完成两项验收，不记为“一次执行完整交付”。不能据此把更宽的`JYT-TASK-03`全部断言标通过。
- `JYT-ASSIGN-03`有真实确认发送中刷新、唯一grant/bootstrap/预占证据；它只证明该分支，不虚构重复POST覆盖。单元/组件测试数量不混入119项。
- 后续续做先读原状态文件和[handoff](../../docs/implementation/handoffs/RUNTIME-LEASE-SEPARATION-20261112.md)，核对实际安装源码与原事项资金状态，再完成失败案例及剩余断言；不重复创建/确认/扣款来掩盖原请求失败。

稳定回归原则：自然语言修改理由与身份/ID字段分开校验；一次核对入口、事务、DAO、历史读模型及真实消费者，保留身份、版本、幂等和事务约束。正常LF/CR/TAB不是非法身份；不可全局放宽ID校验。历史失败与中止构建原件保留，删除Codex聊天不删除业务/发布证据。

## 9. 2026-11-15原事项678续测快照（非全量通过）

在原活动与100文累计预算内接续原678，无重复创建/确认承办或补发失败修订。API55 `377132f786c6a38b1cb9d2cb90bda7dc3a96ff0b`、Web149 `f64c127a34fb9cb88d9b9223ef5ab1f0ff4f8847`下，原第二轮自然恢复；真实UI第三轮改方案预算150文并保留10人/J1，随后指定第三版预览、显式验收、完成及一次2文结算通过。第一/二轮输入保留自2026-11-14，不称三轮均为新候选从零执行。`JYT-TALK-01`复验PASS，旧FAIL不改写；119项活动状态为**34 PASS、0 FAIL、85 NOT_RUN**，不代表全部适用项或CORE17通过。

累计已捕获20/100文，所核对本轮自有事项占款均0；钱包其他既有1文占款不属于本轮、未操作。消息入口固定版预选、清空禁用确认及取消不提交取得补充证据，但工具栏默认空选等完整断言尚缺，`DELIVERY-04`等仍NOT_RUN。完整来源、混合版本边界及下一步见原[handoff](../../docs/implementation/handoffs/RUNTIME-LEASE-SEPARATION-20261112.md)末节；证据沿原批次`j1-revision-fix/continue-20261115/`与`browser-20261115/`，定义JSON状态不因活动结果批量修改。

安装与验收区分：API正式安装成功；Web文件已安装，原安装器线上校验因portable Python缺默认CA路径而FAIL，原回执保留。显式使用系统可信CA的独立只读核验已验证256份线上文件摘要匹配，安装record仍为实际`installed`，没有伪造`online_verified`回执。该环境问题不等同事项业务回归失败，也不能省略安装证据边界。

## 10. 2026-11-15 12:26 活动续测快照（非全量通过）

沿第9节同一活动继续：吴用普通密议新话头/草稿/历史隔离通过；新专属事项682三轮A/B/C，处理中及完成后刷新恢复原请求。发现Web149缺统一验收工具栏入口并保留FAIL，最小恢复到Web150后，桌面/手机工具栏默认空选、消息固定历史A预选、取消不提交、双击确认仅一次promotion/验收/2文结算通过，固定已验收A可在刷新后预览。

- 活动状态：**38 PASS / 0 FAIL / 81 NOT_RUN**。本次新增TALK02、DELIVERY04、ECON05、RELIABILITY02；其余未覆盖断言不补PASS。119项定义JSON仍保持NOT_RUN，活动结果单独保存。
- Web150：`2ee2349a1f727c1c712dd54b36e268075977300e` / tree `6d0474c094b073ecf699d11420e5b425b83b0733`；本地必要测试/构建/打包79.740秒，107PASS/2既有pending/0FAIL；受控安装34.990秒、256线上文件核验。API55及Runtime未变更。原149失败回执不改写。
- 累计费用22/100文，682仅reserve/capture各2，占款0，不处理其他事项资金。三轮跨149/150，旧38项各自保留原候选，**不是当前单一版本FULL119或CORE17全部通过**。
- CORE17真实工具/Provider及PDF修订证据仍待补，DELIVERY05/06等复合项仍未全覆盖，F5/F6/F7资源缺口不绕过。下一步沿既有活动证据补核/执行可用范围，不重放678/682终态。

来源：[同一handoff](../../docs/implementation/handoffs/RUNTIME-LEASE-SEPARATION-20261112.md)12:26段；私有证据根沿第9节，新增`K1-private-draft-assertions.json`、`K2-mainline-assertions.json`、`K2-flow-wire.json`及`browser-20261115/K2-*`。本节是执行快照，不改变用例定义、授权或资源前提。

## 11. 2026-11-15 新托管承办反例684（未修复上线，非全部通过）

用户chcbz的原事项684「推荐一款好的杯子」确认新托管花荣后未自动进入议事。只读核查显示任务assigned、原grant ACTIVE、原bootstrap RETRY/BOUNTY_ADMISSION_UNAVAILABLE，会话/请求均未建立。已在线的执行者缺正式议事声明及native执行配置；用安装中代码离线复现注册报文无typedDeliberation，不能构建原生执行能力。不是仅由前端跳转故障导致。

- 新反例覆盖原正常候选未覆盖的新托管分支：`JYT-ASSIGN-03`从PASS转FAIL（原PASS保留history），`JYT-TASK-03`从NOT_RUN转FAIL。活动现**37 PASS / 2 FAIL / 80 NOT_RUN**；第10节38/0/81保持当时快照，不改写历史。
- API候选在预占/承办前使用现有注册表的唯一、有效、native READY判断；候选/推荐复用同结果。外部委派按执行者归属查询，原幂等重试不重新准入或收费。Runtime候选补主体独立文件根及正式议事缺省值，新托管模板缺native配置时在创建安装候选前失败。禁止把在线或模板静态有效等同实测READY。
- Runtime候选1.3.112/bridge1.1.74 `b7a8183d3d99b53f7364b1cdf95e3455ca5b5c7d` 四组回归201 PASS/0 FAIL/0 skipped，464.107秒；含真实prepare→profile→registration接线的离线fixture，不是生产新接入验收。API56 `d6f03755ac524b7604495ed162943a5b30ec580f` 第03批必要基线/定向183项全部通过，layering及fresh JAR/打包成功，531.955秒；前两次FAIL完整保留。测试数量不混入119项，构建通过不等于部署或业务复验。
- 本轮只读原684，未重复交办、改资金/授权或重启其他Agent。原684仅预占1文、capture0、outstanding1，不归入原自有活动22/100文预算。修复候选尚未部署，存量配置尚未修正，原事项尚未恢复；两项FAIL保持，待受控发布后原意图恢复及真实新接入/页面验收才能复验。

证据沿原私有根`cup-navigation/`：`state.tsv`、`runtime.tsv`、`funding684.tsv`、`installed-registration-reproduction.json`、`runtime-final-result.json`及API逐次原始日志。详细来源、失败归因、源码与未完成项见[原handoff](../../docs/implementation/handoffs/RUNTIME-LEASE-SEPARATION-20261112.md)。

### 11.1 删除重复开关候选（2026-11-15，未部署）

按用户要求，Runtime1.3.113 / bridge1.1.75候选`af9f10ab84fef01def1083ac7da817a504abc617`删除正式议事、Fast CHAT、app-server启动及真实流式四个重复布尔配置开关；历史false只读忽略。旧磁盘profile恢复仅忽略废弃字段且不重写文件，身份/路径及其他有效配置差异仍拒绝。引擎选择、Provider/作用域授权和实测READY保护不变。

离线定向bridge396通过/1跳过、Runtime197通过/1跳过，零失败；两项分别缺文档工具链及既有M3跨端集成前提，不冒充全通过。原失败尝试及最终源码/selector/摘要保留在原证据根`cup-switch-removal/`。API沿第11节已验证候选不变。本轮未部署、未重放684、未收费，**37 PASS / 2 FAIL / 80 NOT_RUN**保持；ASSIGN03/TASK03须实际发布及原意图/真实新接入验收后才能复验。详情见原handoff同日开关删除段。
