# 聚义厅智能推荐承办 R1

[名单待核实](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web150)：无可选人且无后页时不展示空名单切换。有候选才提示手选、展示确认区；临时失败可重试，未读完或失效不当作确认无人，不自动取价或招募。

[共用名单核对](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web148)：分工候选临时网络故障不影响已核过的单人报价。名单被拒、分页重复或格式无法核实时，撤下同单同版旧名单、推荐与报价，不能由迟到响应恢复。保留手选，允许主动重新推荐；不视为全部停接，不代换、代签。

[首次推荐读取](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web147)：概览或草稿已按当前身份读取正式详情，且直接打开该待承办事项时，本次推荐可用同一份有效详情。不得把摘要、回执或上次打开结果当作本次读取。主动重荐和版本待核仍重读，过期身份不进入。

[跨端版本核对](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web145)：确认有较新版本但详情未同步时，暂停展示旧资料、人选、价格及分工入口，不能用临时不可选推断无人接单。详情读取失败可主动重荐；核实新版后按新版取价，不自动确认。与同版网络重试、已提交操作查回区分。

[手选翻页中断](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web143)：后页网络错误、超时或 502/503/504 时，保留已核实前页、游标和有效选择，原按钮重试。等待期间不因重试而给前页再次询价。首批失败或后页被拒、游标失效、响应不可信时不使用旧页和旧价，主动重新加载从首批开始。重读后按新名单核对手选并取价；原人选不在其中时不代选，不允许用旧报价确认。不向用户展示内部协议码。

[推荐等待和失败时手选翻页](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web142)：普通单推荐中主动展开、失败或过期时也收起明确暂不能接单者。还有后页时可收起当前全部不可用卡片，显示已加载的暂不可用人数和「加载更多候选」，不误作全集或空名单；展开不重排、不触发取价。最后一页读完且全员不可用，或已选者暂不可用，仍保留整份名单。

[无匹配时首屏手选](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web141)：大厅普通单无匹配、有其他人选时收起明确暂不能接单者。「查看全部」仍按原顺序逐人展示，不改变报价范围、推荐或选择。已选者暂不可用或完整名单全员暂不可用时不折叠。原包已核前 50 位暂不可用、后两位在线的一次完整询价；不代表自然匹配。分工刷新已确认停接者，在[下一次新询价](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web140)中排除，同键重试不改原名单。

[推荐中分页询价](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web134)：普通单推荐中，手选名单仍有下一页且用户未展开、未指定人选时，暂缓为部分名单自动询价。完整一页、主动展开或指定人选不等待；推荐失败或过期仍可独立询价。同一身份、事项版本和名单复用原批；名单变化按新批核对，不拼接旧价或代替确认。

[首次议事签约](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api197)：预占前及本次事务结束前，按实际执行者核对同一就绪声明与连接。失效时回滚签约与预占，保留有效报价；重连须重新声明，恢复后由用户主动确认。已成交同键只查原，不要求重新在线或重复扣款。

[普通候选与推荐批查](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api196)：原生议事就绪只认可本轮持久认证通过、注册回执仍属于该连接且声明未被撤回或替换的候选。同号重连必须重新声明，不按会话号继承；就绪观察不跨请求缓存，不作为签约凭据。

[跨页候选就绪](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api194)：普通推荐的初读、复核各自读完本轮授权候选后统一检查议事就绪，不沿用前页观察。后页读取期间前页撤回，返回时仍保留该人供比较，但不按可用推荐。手选仅核请求页，签约仍独立检查。

[单签未就绪与报价分离](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web132)：首次确认明确未就绪被拒，保留本人确认的人选和有效报价，在报价下方说明本次未预占。允许换人或主动重荐。取价、重荐失败不解除拒绝；同版完整推荐更新后仍须本人确认。明确不可接单者不标为默认推荐，不阻止查看和比较。离线、忙碌不按不可用处理。未决不作资金承诺。

[普通候选可用性与单人签约](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api188)：整页候选返回前、单人签约检查时均核对当前议事声明。检查期间声明被替换或移除，不沿用旧状态，不影响其他有效人选。报价本身不是开工许可；恢复就绪后仍需本人确认并通过原报价校验。

[手选后主动重荐](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web127)：部分依据、过期或失败时也保留一个重荐入口；需求保存待核时不可重荐。手选后主动重荐展开比较，同版同名单不替换选择、不重取报价或默认签约。

[匹配人选暂无报价](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web126)：同版推荐有依据的人选均不可报价、仅其他人有价且未手选时，保留「重新取价」，不因有价自动选择未匹配者。重取不重发推荐、不替换手选、不代签。也可[直接重荐](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web146)，包括手选无价匹配者时。未手选且重荐后有价者获得依据时，按其本人报价参与默认选择；同版同名单不自动重新取价。

[分工无价与单人价分开](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web125)：只有当前已有可确认的单人报价，且团队预览明确无合格组合时，才允许直接回看。保持原人选与报价，不自动刷新、改派、预占或签约。

[推荐与报价同时失效](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web153)：已有取价提示时，承办人行提供「重新推荐」，不重复解释同一次变化。名单未核实仍要说明；重荐与取价继续独立。

[编辑冲突换版](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web158)：首次保存明确因换版或不再可编辑被拒，保留输入供复制，撤下旧人选、旧价及确认入口。本人主动重荐后先核对详情，换版时不得沿用滞后版本；读取失败不恢复旧价。未决写入的重试被拒不能证明原写入失败。[查原结果过时](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web159)：本人按原键查询，收到与本次查询对应的 `409 REQUIREMENT_CHANGED` 后停止重试，保留输入供复制并撤价，不宣称保存成功或失败。权限、查无结果、不可编辑及网络异常仍保留原操作。

[报价冲突换版](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web152)：取价冲突后只核对事项，核对失败允许重读。读回新版撤旧价，不以改选或重新推荐代替主动取价。此规则不改变当前页面明确保存范围后的正常取价。

[交付数量越界](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web151)：用户确认时按所选版本的整数或小数范围核对，含两端。越界不保存、不触发重荐，原位提示并保留输入；修改后须重新勾选。未确认范围时仍可正常编辑正文。

[交付范围单一选项](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web124)：当前只有一项可选时可直接点选或取消，不默认选择。旧版本不可用时须重新选，不能自动替换。选定不等于同意估价或指派。

[2027-01-02 · 交付范围保存与重读](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web115)：同单刷新详情不代表范围已保存。保存结果未明期间保持承办禁用，使用原操作核对结果；仅在核实成功且内容有变时按新版重荐和取价，不自动开始办理。

[2027-01-02 · 确认前换版](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web112)：确认只适用于用户点击时的事项版本和报价。预检发现新版即撤下旧价，不把旧价格与新需求拼接。按至少已观测到的版本核对详情，推荐与报价更新后仍须本人重新确认。

[2027-01-02 · 整批无价后恢复](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web109)：即使推荐成功，当前整批报价明确不可用时仍可重新推荐，不可确认。重荐恢复同名单后须主动取新价，不代替手选或签约。

[2027-01-01 · 普通新单首读恢复](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web107)：打开待承办事项时先核对详情，失败可从原页面主动重荐，不把初次读取失败当成无匹配，不重发已取得的同版同名单报价。

[2027-01-01 · 重荐中保存换版](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web106)：同身份、同事项的新版需求保存不得并入旧版重荐。按详情实际采用的版本合并重复读取；旧推荐或报价迟到不覆盖新版，不代替用户确认。

[2027-01-01 · 手选后恢复重荐](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web104)：普通新单无匹配时，手选后仍可重新推荐。主动重荐展开比较，不代换手选；读取期间可选人，不可确认。同版同名单不自动重新取价，实际资格仍由签约端复核。

[2027-01-01 · 同一普通新单供给与报价对照](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api150)：外部接单、公开依据、确认范围与计价基准是不同条件。无依据不默认选人；同版同名单主动重荐不替换报价，重新取价使用新键。确认范围换版后撤下旧价，按新版重读，不自动签约。受控测试基准非商业价格，组件回归不代表原包联验通过。

[2027-01-01 · 双单确认与重新取价](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api130)：双资料与零附件已分别完成隔离控制器确认、独立预占和跨单查原隔离。快捷入口首次确认可以直接核对正文作为验收草稿，不据此选能力或确认。技能停用后以明确拒价或主动新询价的结果为准，不因推荐依据变化自动改派、重签或重复取价。仍未证明原包浏览器实算、实际履约及商业定价。

[2027-01-01 · 普通新单验证](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api129)：同一分区双资料、纯文字两单验证了技能停启后的推荐和重新取价；只有双资料单通过控制器级确认、查回及幂等重放。价格来自显式确认的范围与测试基准，不能代替原包浏览器或商业定价验收。

## 2026-12-31 · V2.2 普通事项接续

沿用下方通用四稿，确认仍由用户发起，不从短文本、推荐顺序或参考价推断已同意。确认身份使用 `AgentTaskExecutionGrantService.Scope`，包含进程允许的租户、客户端及登录主体；JWT、请求上下文和事项所属须一致。替代旧的仅核对主体和客户端、写入限定租户零的实现。范围或正文变更后依据最新版本重新推荐和独立询价，不把旧键回放当作新报价。[隔离开关与撤销](../full-tenant-gray/spec.md) · [新单及估价验证边界](../juyiting-task-collaboration/team-delivery-v2/verification.md)。

推荐说明匹配依据，不授予计价或执行资格。单人报价按当前安装授权与随包发布的规格核对，即使索引和已登记成本报告未刷新，也不能凭其签发停用技能的范围报价。停用后新询价与原意图查回分开处理；团队按独立供给、角色与当前任务准入判断。隔离同单用例见上述验证记录第 13、14 批。

[部分匹配时的手选恢复](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web123)：已有其他人匹配，当前手选人无依据时可在原行重新推荐。出现新依据不等同于已有报价，同版同名单原先无价者仍须由用户重新取价、核对后才能确认。

[普通事项手选恢复](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-web122)：完整名单可手选而检索整体不可用时，不把空依据当成没有能力；保留个人报价和用户选择，仅按用户操作重新推荐。同版同名单不重复取价，部分可用的词法证据仍按原合同展示。

[推荐索引与恢复](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api176)：按本次授权的内容地址核对索引。后台修复只创建缺失文字，已有文字仅补缺失向量。覆盖检查、词法和向量命中必须来自同一物理索引；词法来源不符时保留手选名单、不发送查询编码，向量来源不符时仅保留完整词法结果。

**2027-01-01 · 关键词证据（API `38d53442b`，Web `6bad5a1e`）。** `candidate-rrf-k60-v2` 沿用候选级双路融合与稳定平分顺序。词法只用规范化标题、显式要求、说明、资料名、原始文件名和已有摘要在原 7500 字节模板预算中实际保留的内容。模板字段名、资料角色码和 MIME 仍是向量上下文，不作为词法依据；用户写下的同名词不删除。`task-metadata-v1` 特征文本、向量缓存键、报价摘要和索引代次不变，无需重建索引。仅词法降级时也须有当前证据和可用报价才可默认选择普通单人；有价无依据保留手选。不得据此推断混合检索的相关性已校准。

候选分页、推荐名单、当前承办人和报价目标由接单策略独立核对事项归属。仅确认归属时按进程租户、客户端、本人、事项 ID 精确查是否存在，不加载整行或跨请求复用授权。推荐初读和返回前仍分别锁定事项、核版本和重查候选；报价初选与签发前也各自核对，锁定复核不由存在性查询替代。见[普通单查询验证](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api161)。

不同提供者安装同一版本时，分别按当前安装与执行身份核对推荐证据和报价。即使同档同价，报价也不互换。一方停用不使另一方的有效报价失效；旧批次查回不代表停用方仍可首签。见[同单比价验证](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api165)。两位均有实算单价也不构成团队报价；组队预览未通过不应自动单签，单人仍需显式确认。见[同单双安装验证](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api177)。

事项详情按有效授权和登记身份核准原执行者，再以租户、客户端、Agent、提供者及绑定查询公开名称和状态。授权与当前身份不符时不返回承办人；身份仍有效但缺少匹配资料时只显示原 Agent ID 和不可用状态，不借用其他分区或新绑定的资料。见[承办人展示验证](../juyiting-task-collaboration/team-delivery-v2/verification.md#join-api163)。

普通推荐中的 `agent.boundToMe` 和 `agent.canOperate` 使用候选读取已核实的本人归属；外部接单者两者均为 `false`，仍可作为承办人参与推荐、手选及独立报价。页面根据本事项的可选名单判断能否选择，不按私人管理名册过滤；选择和管理都不以推荐结果代替业务授权。双方回归见上述验证记录 API 121、Web 96 批。

单人推荐保留完整授权名单和可披露的能力证据。新询价仍需单独核对当前接单资格：暂不可接单者无新价格，不以固定价代替，也不改判能力不匹配。其他候选独立出价；无价不默认选中，不替用户改选。见[单人批次签发](shared-budget-detailed-design.md#single-quote-admission)。

按[通用四稿 §7.3](shared-budget-detailed-design.md)，普通单人已确认范围在首次预占前核对现行履约资格；可回读已签发报价不表示现在可以签约。无基准准入计划时，单项以已启用、获准的当前安装及随包声明为准；多项要求同一个现行登记组合完整覆盖顺序、依赖和绑定，不拼接多份独立声明。首签须沿用报价时的持有人、绑定及接单授权修订；换绑或关闭接单再开启均需主动重新取价。普通点将首次确认时仍停接则明确拒价，保留手选，不自动改派或重签。仅撤回计价依据不重算已签金额；缺少执行覆盖拒绝预占。已成交同键查回不新增授权或扣款。验证见 48–52 批。

## 2026-11-27 用户最新决定：已澄清需求的通用固定报价

[取代：下文“首期生图”作为通用架构前提，以及普通入口永久固定1文作为最终交付目标]。需求澄清独立登记为[CLARIFY-01待办](tasks.md)，本轮只设计其已确认结果的报价消费者。各候选在选择前给出固定报价，确认后不因内部调用、重试或成本超出追加收费。技能与成本维度通过声明表达，不在核心按图片、业务名称或Agent ID分支。当前设计以[通用四稿§0–14](shared-budget-detailed-design.md#confirmed-scope-fixed-price)为准，原图片三稿不再作当前开发合同；设计复评与实现/上线状态分开。

**本轮修复后设计复评通过**：[附录B](shared-budget-detailed-design.md#confirmed-scope-rereview)，6项P1、1项P2已在设计层关闭；尚未开发或实测，不代表上线准入通过。初轮未通过记录原样保留于附录A，下述三稿评审仅属旧图片实现基线。

**2026-11-27 报价设计入口（通用四稿；历史三稿评审链接保留追溯）：** [4+1 架构](budget-architecture-4plus1.md) · [共享成本基准与候选报价详设](shared-budget-detailed-design.md)。[取代：旧详设中私有历史近邻作为唯一正式报价路径的目标]。同发布域共享获准运营基准，不按 owner 分组；事项、原始回执、报价与钱包仍私有。推荐和逐调用计量沿用下述合同；不据此认定已上线。

[2026-11-27 详设评审记录](../../docs/implementation/handoffs/SHARED-BUDGET-DETAIL-REVIEW-20261127.md)：4 项阻塞正式均价实现基线，2 项负载与调度问题；评审不改变现有受理。 [二稿复评](../../docs/implementation/handoffs/SHARED-BUDGET-DETAIL-REREVIEW-20261127.md)：可开发批次报价和隔离实验；普通自由文本入口无可信操作时固定 1 文，不询问用户，不宣称实算覆盖。 [三稿复评](../../docs/implementation/handoffs/SHARED-BUDGET-DETAIL-V3-REVIEW-20261127.md)：每批后台重算使用同版单价，与软件构建无关；维持二稿准入范围。

## 现行目标修订（2026-11-23，第二轮问题已修订回读，正在开发验证）

**推荐改为非生成式检索排序，费用预算改为独立接口及实测样本估算。** 推荐与原计量合同见[推荐与费用预算重设计](recommendation-budget-redesign-20261123.md)。[取代：下文同范围的单次模型评价、模型估计token、同步报价、禁止规则排序/索引/Runtime改动]。权限、完整候选呈现、用户显式确认与资金事务仍保留。

前轮U1可行性已关项；第二轮4项问题已在设计/文档层闭合，11月23日该轮结论见原重设计§11.7（Owner定向回读，非新增独立评审签字）。不恢复旧生成式方案，不将设计通过当作产品上线。

下文2026-11-07及各历史日期描述旧合同/既有实现，不代表新方案已上线；冲突以本节选定详设为准。不兼容旧客户端，不变更公共信封协议，不改旧聊天记忆索引。

<!-- CYF-CURRENT-CONTRACT-20261107 -->
## 既有实现基线（2026-11-07，新目标见上）

**本专题：单次模型推荐与用户显式确认承办。**
**文档与交付状态：** 本专题已有历次部署与候选记录，最后模型投影说明不等于业务/性能验收通过；不重复执行旧部署。

### 责任与业务流程
API提供授权候选/版本事实；模型做逐人评价；API校验引用并投影；Web保持推荐顺序和用户选择。

读取事项与最小候选证据→一次无工具模型调用→逐人等级/理由→页面展示→用户确认；报价扩展按文钱包合同。

### 明确边界
不增规则评分/额外报价模型/业务自动重试/自动派单；旧候选子集不覆盖完整逐人评价；手选仍经原授权。

通用开发/验证约束：[统一开发约束](../architecture-convergence/development-principles.md)。业务字段、状态、错误及测试细节仍由本专题下文和详设维护。

### 验收落点
候选遗漏/重复/跨候选证据、事项变化409、无候选与无匹配不同、无害字段兼容、页面请求合并/迟到结果隔离；模型效果与静态Prompt测试分开。

**入口：** [需求](spec.md) · [设计](design.md) · [实施](tasks.md) · [验收](acceptance.md)

### 108好汉差异化模型的相邻合同（2026-11-12）

[固定模型分配及托管价草案](../juyiting-agent-model-governance/hero-model-assignments.md)保留108角色分配及500文锚点。2026-11-13已撤回硬编码API候选，尚未接入生效配置；不改变当前费用、旧租约或Runtime模型。后续复用既有价格配置与套餐快照，缺口见该文第7节；不是生产改价授权。

<!-- /CYF-CURRENT-CONTRACT-20261107 -->

<!-- 阅读路径：现行目标以2026-11-23选定详设为准；下方旧合同、校验表和交付记录只说明原实现。身份/ACL、业务授权、资金事务等未被取代的保护继续生效；不得将旧模型推荐要求恢复为新方案。 -->
## 旧合同与交付记录（2026-11-07，新目标见上）

2026-10-28；任务 JYT-MODEL-RECOMMEND-20261028；实施合同；推荐已随后续API381/Web377上线，真实推荐503；2026-10-30已撤回鉴权401归因，定位参数类型ClassCastException，修复已合develop bb1b744956，轻量SDK HTTP smoke及共享Flow401推荐相关19项回归通过，401整轮SUCCESS；共享401已安装并健康；真实事项552返回502，同类诊断复现无证据候选被推荐。第二轮修复已合develop16a769bd72，Flow402完整构建及推荐相关32次测试执行通过，主机已安装1.1.4-SNAPSHOT且health UP/摘要MATCH；真实事项554一次请求200/READY，推荐吴用并显示图片生成经验依据及缺口，未指派/执行，验收事项已取消。历史构建/发布阻塞见handoff。

单轨升级 `POST /agent/tasks/{taskId}/recommend`，公共信封遵循API统一规范v1.4。无第二套推荐、无旧数组兼容。团队推荐/自动指派属于其他用例，本次不改变。

请求data：`expectedTaskVersion`（当前服务端任务版本字符串）。
响应data：`taskId, taskVersion, observedAt, state, requirementSummary, recommendations, questions, candidateSetComplete`。
**2026-11-01逐人评价合同（22:07已授权部署API423/Web392；安装、健康及线上资源摘要核验通过，真实模型语义效果未抽测）：**
state：READY至少一位HIGH/MEDIUM；NO_MATCH所有候选均为LOW/UNKNOWN，但仍返回逐人评价；NO_CANDIDATES只有候选集为空时返回，recommendations为空。questions固定空数组，不要求补充需求。
每个recommendation：`agent`（agentId/name/status/abilities/canOperate/boundToMe/providerDisplayName）、`recommendationLevel`（HIGH/MEDIUM/LOW/UNKNOWN）、`reason`（面向用户的简短理由）、`evidence`（服务端投影依据）、`gaps`。recommendations覆盖当前授权可选Agent，每人恰好一次，不再只返回模型认可的子集。全部候选及其允许披露的能力信息在单次请求交给模型；无公开依据的外部候选也评价为资料不足，不读私有能力。
推荐度由模型直接判断，不是概率或服务器打分：高=关键能力明确适配；中=基本适配但有局限；低=已有信息不匹配；资料不足=不能合理判断。离线/忙碌说明等待，不等同低能力。通用整理、归纳、一般分析、简单统计不拆成每步专用技能门槛；图片成绩统计应优先推荐有识图/图中文字读取用途的候选，不要求专用成绩统计技能，不能将仅生图用途虚构为识图。
证据：`id, kind, label, description, available`。本领是声明，技能是用途经验，不证明未报告的依赖或最终结果；普通的不保证提示不应机械否决全部候选。
模型返回agentId、recommendationLevel、reason、evidenceIds、gaps、questions、requirementSummary，不返回Agent完整对象。API从当前候选组装结果、据等级汇总state，不二次评分。现有候选权限/资料归属/快照409不变。
必要校验及失败边界：未知/重复候选、遗漏输入候选或未知评级会破坏完整评价语义，整次502；引用必须属于该候选且available=true，防止伪造/借用依据；HIGH/MEDIUM/LOW须有引用，UNKNOWN可空引用。无依据不强行填写正面评级。非空questions仍为502。回归入口ServiceTest/ControllerTest/ModelTest及Web recommendation/component-behavior/task-presentation；无新通用门禁。
Web每张卡展示等级和理由，高/中优先但不自动指派，低/未知可手选、不默认选中；地图只标记高/中。等待采用转环与普通文案，保留原请求合并与禁用操作；需求理解默认折叠，移除底部独立刷新图标，保留重新推荐及错误展示。正常议事澄清不变。

**2026-11-01 后续精简上线（API efcb87549d / Web 7b44dec766，23:12已部署API424/Web394，安装及线上技术核验通过）：**
- 待确认承办正常态移除推荐完成摘要、需求理解、能力依据、重新推荐区和通用交办说明；移除全部/我的/外部筛选，展示完整候选卡片及确认操作。LOADING保留动态提示和选择/确认禁用；ERROR/STALE保留简短提示和显式重试。其他费用/资金规则、候选加载分页与权威空态不变。
- 模型根据agent.boundToMe识别自有归属；在HIGH/MEDIUM均满足关键需求的候选中，自有优先于外部，各组内再按适配程度；LOW/UNKNOWN自有候选不得压过合适的外部候选。不因归属抬高评级，不漏外部候选。recommendations数组为模型推荐顺序，API沿用原顺序、Web删除评级二次排序并按返回顺序展示及默认选取首个HIGH/MEDIUM，不自动指派。
- wire字段与校验、ACL/快照保护不改，无额外模型调用或代码硬编码归属打分。ModelTest覆盖Prompt规则；Web recommendation/component-behavior覆盖顺序保留、自有MEDIUM先于外部HIGH、外部HIGH先于自有LOW、精简界面及加载/重试/手选/空态。真实模型语义效果另验，不将静态Prompt断言视为效果证明。

错误：400 BAD_REQUEST；401 UNAUTHENTICATED；404 RECOMMENDATION_NOT_FOUND；409 RECOMMENDATION_STALE（事项/候选变化）；503 RECOMMENDATION_UNAVAILABLE；502 RECOMMENDATION_INVALID_RESULT。无成功空数组伪装错误。
模型一次正常调用，无工具/记忆、无业务层自动重试、不执行/扣费/派单。provider传输沿现有无重试配置。不开新收费链路；真实模型联调费用归属待核验。
模型输入为任务标题/描述/本领要求、最小候选证据以及当前ACTIVE INPUT/REFERENCE关联资料元信息（2026-10-31用户增补）。资料包括名称、关联版本原文件名/MIME类型、版本、用途和文件状态；不以当前最新版本或文件mediaFamily替代关联版本。summary当前为null：权威工作空间模型尚无摘要字段，不编造摘要，也不宣称已支持摘要采集/存储。未来存在权威摘要来源时再接入，不能把文件名当摘要。
不读取正文/预览、不发送存储路径/下载URL/身份或哈希、不新增模型调用或历史成果查询。不限定资料类型，不设置类型/后缀到技能的映射。模型根据资料名称、原文件名（含后缀）、已有摘要和任务目标自行判断所需能力，MIME仅作辅助；不能声称已阅读附件内容，也不能把相关但不同的能力视为等价。按2026-11-01目标修订，利用原始文件名后缀/组合后缀（大小写无关）、名称和MIME推断格式，再结合任务目标判断操作并匹配技能用途；冲突/未知格式不伪装确定。简短描述主动结合资料线索判断，非关键未知在gaps说明但不变相要求补充；关键证据不足返回NO_MATCH，不强行推荐。
资料读取复用既有工作空间服务权限；分页完整读取关系及确切历史版本。关系解除、资料重命名、关联版本或元信息变化会使推荐过期（409 RECOMMENDATION_STALE），防止返回对旧输入的建议；缺失确切版本同样409，不用最新版本补齐。读取失败不当作无附件，模型不调用。回归入口RecommendationMaterialsTest、AssigneeRecommendationServiceTest、AssigneeRecommendationModelTest；未读取内容、不开放工具或执行权限，公共推荐HTTP合同不变。

Web按任务版本、身份隔离请求，合并同一在途调用，不自动轮询或失败重试。页面重新进入可重新推荐；缓存只保留当前页面观察结果。推荐失败与无候选区分；手选不依赖推荐成功、不冒充推荐。确认仍走原承办授权/幂等链路。

校验和回归见handoff。本特性不新增SLO拒绝、DAG、向量库、审批、DDL或Runtime协议。必要验证在本地固定候选执行，当前源码结果不等于上线。

离线/忙碌不作为普通事项推荐的硬淘汰条件；服务端附加等待提示，是否能受理仍由现有委派接口核验。外部提供方名称仅使用公开候选摘要。

## 必要校验与失败范围（2026-10-28）

| 风险/条件 | 处理范围 | 实现/回归入口 |
| --- | --- | --- |
| JWT、租户或Owner上下文不一致；事项不可访问 | 当前请求401/404，不读取候选/调用模型 | AssigneeRecommendationController / ControllerTest |
| 事项版本不匹配，推理期间事项或候选事实改变 | 当前推荐409；不据旧观察派单 | AssigneeRecommendationService / ServiceTest |
| 模型伪造候选、跨候选引用或引用不可用证据 | 当前结果502；不用规则评分替代 | Service.decode / ServiceTest |
| 评级未知、候选遗漏/重复、非空questions或非结构化JSON；Web状态与评级不一致 | 当前结果502；允许无害新增字段 | ServiceTest / juyiting-assignee-recommendation.test.js |
| 默认模型带工具，或输出工具调用 | 默认工具503、输出工具502；不接入ChatClient/工具Advisor | AssigneeRecommendationModel / ModelTest |
| 候选分页游标重复 | 当前请求失败，不将部分候选冒充全集 | AgentServiceImpl.listTaskAssigneeCandidates / AgentServiceImplTest |
| 浏览器身份/事项切换，旧响应晚到 | 取消本页旧请求并丢弃结果，不改新身份状态 | useHallData / juyiting-hall-data.test.js |
| 模型或传输失败 | 当前推荐明确不可用；无业务层自动重试；手选仍需明确确认 | ServiceTest / juyiting-flow-ui.test.js |

旧AgentTools.recommendTaskAssignees入口同步删除，不保留调用已删除Service方法的工具。旧DTO仍被团队推荐和自动指派使用，不为本次单人推荐改动删掉这些其他用例。

## 待确认承办详情纠偏（2026-10-31）
- 推荐刷新由Web先读取权威事项详情再发起一次推荐，连续点击合并；失败不自动再次调用模型。身份/事项切换取消原读取和推荐，服务端RECOMMENDATION_STALE保护不变。
- 手选候选与模型推荐是独立事实。无推荐、需补充、过期或模型失败不等于无人可选；只有当前事项候选成功读取、列表为空且无下一页才可显示招贤空态。读取失败/加载中不下无人结论，所属筛选空态不影响全集结论。
- 沿用唯一原型的内联候选卡与全部/我的/外部筛选。推荐读取/判断时展示动态状态并禁用改选与确认，避免结果切换导致误操作；筛选不清空显式选择。
- 回归入口：Web tests/juyiting-assignee-recommendation.test.js及tests/juyiting-component-behavior.test.js。不改API/Runtime契约、Prompt或模型配置。实现、Flow及上线结论以现有handoff证据为准。

## 2026-11-01 承办候选渐进展开

- 待确认承办：有合适推荐时默认显示「推荐承办」、姓名、所属/状态及推荐理由，候选列表默认收起。不恢复需求理解/证据面板/归属筛选。理由沿用模型原文，自然换行，不编造或截断关键信息。
- 「更换承办人」展开候选，展开入口改为「收起候选列表」。选择任意可承办候选后自动收起，焦点回到入口；上方改为「已选承办」。选择不发送请求，仅点击「确认由{姓名}承办」才确认。长姓名和理由可换行，移动端不溢出。
- 无HIGH/MEDIUM合适推荐时不预选，直接展开列表，显示「请选择承办人」；LOW/UNKNOWN仍可手选。无候选空态只采用权威查询结果，加载/错误不得当作空态。
- 等级文案：HIGH优先推荐，MEDIUM可以考虑，LOW匹配较低，UNKNOWN资料不足；接口枚举和模型排序不变。
- 加载初始收起，推荐到达后按是否有合适推荐决定默认状态；用户主动展开保持展开。加载/发送期间保留禁用与重试。身份、事项或版本变化清除选择与展开偏好，失效选择不指派。
- 离线原型入口index.html?scenario=assignee-recommendation#detail；覆盖READY/LOADING/NO_MATCH/NO_CANDIDATES/ERROR/STALE、390px与1440px。原型通过不等于产品上线。

状态（2026-11-02核对）：原型、规格与Web已实现并合develop 9a4e8b195b551af2b7e44797b29c8e7379c6f2e2（1.16.87），Flow4403172/396正式回归/构建通过；2026-11-02后续用户授权安装，同Run制品安装及612个文件/公网入口与聚义厅资源核验通过。证据：evidence/evidence-collapse-recommend-20261102.json；API/模型排序未改。
