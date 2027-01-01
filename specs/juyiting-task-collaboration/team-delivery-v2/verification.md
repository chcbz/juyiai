# V2.2 交付核验｜2027-01-01 汇总（北京时间）

**结论：隔离候选，未发布。** 未在 2026-12-28 08:00 前完成开发和全量灰度验收。下表为专题分支实测，不代表在共享灰度站或生产完成部署。[28 项放量前复验清单](release-gaps.md)逐项区分已覆盖行为和仍缺的验证。原工作区未被专题覆盖；精确版本见 [integration.yaml](integration.yaml)，设计基线不是最新集成提交。日志在本次隔离工作区 `cyf-team22/evidence/`，不同批次覆盖重叠，不合并计算通过数。

<a id="join-api152"></a>
## T22-JOIN · 2027-01-01 · 替补预览查原及换价

- 原确认入口已核原团队版次与报价，丢响应后查原和同键重放却只核资料及名单。现以原团队四个版次字段作内部证明，在原任务锁下核现行团队、HELD 和报价截止，不增加请求或响应字段，也不套用首签询价。旧预览无证明需重看，已完成换人回执仍能恢复。
- `TeamReplacementMySqlTest` 独立库真实运行记录、事务和回执编码；身份、策略、候选、签约、派发和经济域为受控替身。有效预览查原和重放仅询价一次；用复制回执单独构造过期及缺证明，另推进暂停、恢复、实际换代记录，旧预览均 `PLAN_STALE`，换人确认只调用一次重分配。160 文变为 159 或 161 文均须另签，手动确认及自动替补拒绝，自动试价探针回滚。新增读取人只列明对应原文件第 1 版 READ，不发授权；当前策略允许换人次数降为零时两条入口均不询价。未验证实际逐项授权、累计达限或真实资金释放。
- 控制器 `54f9530b`，API `cyf-team22-1231-152-api`，`6aa8c7f84a1182f5713c78b33b4b866274cb97ae` / tree `1a771899a16fb78e118680891d1ce9b2a0d67e43`。58 份 XML 684 项通过，覆盖 151 批，零失败、错误及跳过。分层、锁、fresh JAR、4 + 1 个进程退出及 ES 停止已核。替补套件 XML、JAR、包、构建证据 SHA-256：`bbaebbc91b2422fdfa6d23a7eb76387973929f09f26ed55d687b738ed31b79d6`、`085d1c7e03fc2fd22f1e7c7b5269308d80b5dd4ac767ed2247951f2dbeb7aaf8`、`524b7c42e1148e52a75bb7c856a786946bc5d0ae9e79e07056a5b5b2e374357a`、`2a6389a91f8fe4f4aee925046358e31bd87fed24fff2dff170138f6a8a0de95a`。普通新单三阶段业务字段与 Web 夹具一致（排除并另核动态编号和时间）；离线单人验收 4 文。两位外部团队发现仍 `PARTIAL`，非原包浏览器、实际分账或商业计量。28 项和同版 FULL 保留。

<a id="join-web106"></a>
## T22-JOIN · 2027-01-01 · 重荐中保存换版

- `handleRequirementSaved` 采用新版并请求重荐。`useHallData` 原先仅按身份和事项合并在途重荐，保存可能沿用旧版请求，旧响应被丢弃却没有发起新版推荐。现在按版本区分；详情主动读到更新版时，以该版合并后续读取。未改选择、计价、扣款或签约规则。
- 用 API 150 的普通新单响应分别挂起旧详情与旧推荐，保存换版后不等旧请求就绪，新版只发一次推荐；按版明确请求的报价只取两批，旧结果迟到不覆盖新版 7 文。另测详情推进版本后重复读取合并。Web 组件与数据层使用夹具，不代表在线供给。
- 原型 `web/prototypes/juyiting/index.html?reset=1&scenario=assignee-recommendation&shortRequest=1&recommendationState=NO_MATCH&retryState=ERROR#detail`。手选、重荐中改标题并保存。`proto106d` 非特权浏览器 320 / 390 / 1440 宽核旧价及旧选择撤下、加载不可确认、换版后展示新依据、确认按钮可达、无横向溢出，复跑同版手选及重荐异常。截图 SHA-256：`5b1a819993d3c8b943c75939fb1acfd18f1b63686bf05e0bb48c6e0df738c0b9`、`ef1d03c73f30d73f9370f1925ab4d31b12b0706060935e535e451568b2f48065`、`c9584aa7fd510405bd6a06972bed32533dc27fa33f5a4e5573d245f487ac00b9`。三个本批原型文件摘要匹配，仍有 102 批记录的六处既存差异。
- 控制器 `e361fc8d`，Web `cyf-team22-1231-106-web`，`dc1b5d41a2c0b04be4622bd9efe44b3c44a4ae36` / tree `22665e339af853a8aadd1e03a380348f9036d506`。974 项通过，覆盖 105 批，零失败、跳过或待执行，636 个构建文件已核验。报告、清单、包 SHA-256：`8995d4c884be5592162c566dd3bed3a78ed602285444347055c075561cac2ed6`、`92e763147b534a33be6b1734871b4c33fe5627fd60a1854162f348cdcdc0142d`、`36351a88c3b8984658fb367f8bf1b0a1e991eeac5a74a453452cfe094791880e`。未替代原包正例、团队履约、28 项与同版 FULL。

<a id="join-api151"></a>
## T22-JOIN · 2027-01-01 · 双失败换代与取消

- `TeamTasks` 原先对依赖受阻或换代超限也可能给出替补预览，后续检查必拒。现仅在满足失败换人的静态条件时给入口，不改变换人授权和取消规则。`TeamDispatchTest` 用合成图核两项失败和共用合稿：历史 497 条时只追加三条；498、499、500 条时不截断、不重办、不替补、不调用执行。`TeamCoreMySqlTest` 在独立库签约、初始化并受控推进到三类受阻，只有 FAILED 给替补，三者均有取消。取消服务以 500 条记录核只取消未结束的合稿及终态重放；团队关闭和结算为替身，另有 H2 事务用例，未证明同单实际释放。
- Web 按服务端操作清单显示进展，区分依赖、失败与重办上限，避免误报等待合稿。原型 `web/prototypes/juyiting/index.html?scenario=ready&reset=1#home` → 分工办理示例 → 新品推广文字包 → 提交 → 分工签约（离线） → 两项失败且达到重办上限。`proto105b` 非特权浏览器 320 / 390 / 1440 宽验证无重办换人、取消与确认无遮挡且高度至少 44px、返回不提交、明确取消后历史保留。320 上限、390 取消后、1440 上限截图 SHA-256：`127498fed2bcea2e42570d2a2e39624c1a84b0b7430b2a2de3eaf7d349231838`、`1bb9549ee22b0cf1b40781d15e4ea427c20d5006e8ef9bd17dccc033aa05bc4f`、`fdcf18aa2c6eca4ac05d264a6fdfec8c66a2a28a59e9505efd002d1d2990b006`。三个本批原型文件摘要一致，仍有 102 批记录的六处既存差异。组件消费合成快照，不是原包浏览器联验。
- 控制器 `4473d9c1`。API `cyf-team22-1231-151-api`，`f28eac6ae5ffcf069d471e96317c9e1ac5ef1020` / tree `cd7168f39c1552fe5c3f62cd66bf5988a8a3bc07`，58 份 XML 680 项通过，覆盖 150 批，零失败、错误或跳过。分层、锁、fresh JAR、4 + 1 个进程退出及 ES 停止已核。JAR、包、证据 SHA-256：`b9fda047a84799472fd4439fa576db71f9816dee4deec89cbf18eb04cf753393`、`18cdabb1fe76c7559d05ade12bfd47ec3457c0c91d6a8127251091a5b1c53df8`、`c96ca04e9d53508a50a849b3c972bd4a7f375d73fd6c9797a87e33248ad55484`。普通单三阶段响应与 Web 夹具排除请求号、观测时间、推荐号和报价号后业务字段一致，已另核编号存在性及批次关系，非逐字节相同。两位团队供给仍未就绪。
- Web `cyf-team22-1231-105-web`，`1641d7455a81df30ca9bc6797e2c8a0387d16892` / tree `f3be17428f5cf501a4369a2cb474c3ee0fb67d21`。971 项通过，覆盖 104 批，零失败、跳过或待执行，636 个构建文件已核。报告、清单、包 SHA-256：`1eb73229f83032c02b43f3bd1ed38fe354ef941fdd6ee55d2374a2a4b2dc6b82`、`3d8d0ba21bfd3bd2036735f6e6198134bbd839400002e33e2d5eaef632e17978`、`e8c9b9e5ce1fac377854e5692dbbb94ba3d747ad9b65537006af249eb2a734c9`。未关闭 28 项或同版 FULL。

<a id="join-web104"></a>
## T22-JOIN · 2027-01-01 · 无匹配手选后原地重荐

- `BountyPanel` 原逻辑只在未选人或报价要求复核名单时显示重荐。同单无匹配已有 1 文报价，手选后入口消失；公开供给恢复也不能在原处比较。现在保留重荐，点击时展开手选名单并撤下旧的范围读取提示。普通单推荐读取期间可手选、不可确认。用 API 150 三份同单响应逐字节复核，无手选和手选非命中人两条路径分别验证。手选时出现另一位有依据的候选，原人仍选中；主动改选后才切换。同名单沿用原批，主动重新取价换键，换版后只确认新版 7 文报价。没有新增调用、收费规则或自动派单。
- 原型 `web/prototypes/juyiting/index.html?reset=1&scenario=assignee-recommendation&shortRequest=1&recommendationState=NO_MATCH#detail`。`proto104a` 非特权回环浏览器 320 / 390 / 1440 宽验证手选后重荐、入口高度至少 44px、未遮挡、无横向溢出，另测失败与仍无匹配。320 手选、390 列表与 1440 手选截图 SHA-256：`97d92cfc01541b3dab926efdcae6f1b6e5e306c0c1a60daa3136b9e41e2335b3`、`3dd853a17ec8ccd10bdd8d767f352305f69bc7c8eece3c6bbca56926721d13f0`、`3e847b574ef795960607224e16f22d4e619d1ae562829243416312ee5d9191e8`。本批四个原型文件摘要匹配，全目录仍为 Web 102 记录的六处既存差异。
- 控制器 `79ca18a0`，Web `cyf-team22-1231-104-web`，`0fdba20d9780cd8436732ad5b8c6bb01b12d7645` / tree `7e0e1a1182fc504165027735bdabae2d43006cd6`。970 项通过，覆盖 103 批，零失败、跳过或待执行，636 个构建文件已核验。报告、清单、包 SHA-256：`8f329608cb3dc1d477206638672831b57f371e42d50e219108c6a8ff7b320d39`、`1cc21045b38cbb0890fa725157204631db715bfb1fb41246dd822b8ffb5ee05d`、`458a251edac0ccf10b7486f4170a953de2fd91816f998cef7fc15276f327baf2`。不代表原包页面、真实执行及团队闭环通过，28 项与同版 FULL 未关闭。

<a id="join-api150"></a>
## T22-JOIN · 2027-01-01 · 同一普通新单安装前后、范围与实算

- **现象与对照**：将外部提供者的技能发布安装从建单之前移到本人提交普通新单、两人开启接单之后。`COLD_HALL`：两名外部候选均可见但无可引用依据，`NO_MATCH / NOT_NEEDED`，未编码，范围选项 0，独立报价各 1 文 `FIXED_FALLBACK`，无授权、预占或扣款。输入为同一短描述与两份资料，不换单、不改写需求。此前无供给的页面症状在回环接口复现，不能推定历史站点全部原因。
- **分层原因**：候选是可接单人，不代表有公开能力。`AgentServiceImpl.listTaskAssigneeCandidates` 不把他人的登记本领当作公开依据。发布带计价规格的技能、提供者本人安装、同会话目录与成本注册并等待索引可见后，仍为任务版 0，名单不变，`READY`，一人有真实安装依据；此时尚未确认范围，两人仍各报价 1 文。`confirmAndPrice` 由本人明确保存范围至版 1；没有批准基准时仍是兜底。发布同范围的测试基准、发起新报价后匹配者 `GROUP_MEAN` 7 文，另一人无价。`WARM_HALL`：起初的 1 文报价用原键读回不变，不能替换新价，签约前无任务预占。之后仍验证同批其余四单、交付、验收回滚和单次结算。
- **页面与回归**：`useHallData` 与 `BountyPanel` 加载同单三阶段控制器响应。没有依据不默认选人；同版重荐不重报、不换原价，显式重新取价才生成新键。范围换版后不显示旧价、未取新价不能确认，用户点击后只传匹配者的 7 文新报价。未改业务算法、推荐文本或收费逻辑。`new-order-quote-01`、`before-confirm`、`after-baseline` 三份 JSON 分别与 XML、构建记录及 Web 夹具逐字节或摘要核对：`bdb39e626eaff2e8291a471e61b5d2974ac208a94cb5c5cc973fcafbf6463187`、`fec8f6a3ca1ecdc0107b7ac462cf883f5acc85ef8d5cc50ab8554349f2213136`、`8474dbf27c71853de6d0e8aed5a1c9880f1493750feaaf662519054b964bf328`。
- **版本**：控制器 `9d6e7b6d`，API `cyf-team22-1231-150-api`，`76b0ac813d5da057c34ee5fb923fd021a0b09c88` / tree `48a71adba2d04dad74f2ead1911942f5eaa63003`，49 份 XML、544 项通过，覆盖 149 批，零跳过、错误或失败。分层、锁、fresh JAR、4 + 1 个非特权进程退出及 ES 停止已核。普通单 XML、JAR、包、构建证据 SHA-256：`414be7363093ecc31f17c3fef0ff178aa96e4e8f0c1463dd56b39e2ef13bf5a9`、`164fdaeb4cea165f85e8b76b6201ab99bd85d3da03cb92979d56015bcae86793`、`6c6d2ea5717db31c21e455a414a31a59bf02ebca1900410683179419a3e872e9`、`cbe4eb568f0904adcea36633946f78134507b33271f4de6f600cd17eb79e1dcc`。Web `cyf-team22-1231-103-web`，`521765a0379672e7a45e8b65265fe0cbf8fee3f3` / tree `c17ea15f59d42aa03fdec1df112e7c8c8c9166ae`，969 项通过，零失败、跳过或待执行，覆盖 102 批，636 文件均与 102 批相同。报告、清单、包 SHA-256：`1d7074a11cb1cbf407dd4a3c386bdb8af2087bc7ff6ce2ee0fededa4b6d9e988`、`44264e52a7d84154704a00e3afcfc6d9e69db7eaa8acd69473bf6b4e9aeeba1a`、`344ca4f2abbb3cb1e82cc2ece115dbbf8d2d72ade38bac9dbe7c66f995862504`。
- **防止误判**：保留无供给、有效安装无范围、已确认无基准与有效报价的分段对照。原包须经已获准的完整技能生命周期核对公开供给与自然索引，不能扩大灰度路由、冒用私有能力或把兜底当作实算。隔离库、合成身份、受控向量、计价基准和离线引擎；原包页面、真实执行计量、两位外部团队和分账、28 项及同版 FULL 未验。两人混合发现仍为 `PARTIAL`，未签团队。

<a id="join-web102"></a>
## T22-JOIN · 2027-01-01 · 正式成果标题与版本

- 对照 API 149 同单回包发现，正式成果有展示标题“议事成果 1”，普通验收窗口与本次、历史列表却直接展示 `purpose`（`result`）。在已核对的本版次上共用展示函数，元数据不可用、空名或名称为内部标识时，按可见成果编号，不计入清单。历史状态显示中文；预览保留原对象，不额外查询议事，不改变验收权限、摘要、扣款或团队专用预览。
- 先行原型 `web/prototypes/juyiting/index.html?reset=1&scenario=projection-recovery&reviewNames=1#results`。`proto101a` 非特权回环 Chromium 核对标题与无名项、无横向溢出、预览按钮 44px、确认可点击、预览未提交。320/390/1440 宽截图 SHA-256：`8123c214ccb2eed8796d95e727e72bfd66bae85537a02c87cdfa87689fb8323d`、`4678e70ffc7236b9549abbe1bfd0729a66fab367b9e15180a923f62afe54e67e`、`54b8ed2022a9b3d85d4dca2abf3a9cd21e706327ee8f26c9100b11b647494135`。变更的五个原型文件与摘要一致。全目录摘要仍有六个既存差异（armory-draft.js、armory.js、made-tool-preview.js、pages.html、tool-sheet.css、workbench.js），对照 Web 100 文件与清单行均未变化，不更新无关摘要。
- 101 批 967/968：旧测试把名称写入用途且使用合同外的历史状态。102 改按 `display.title` 和 `CHANGES_REQUESTED`，保留零额外读取与预览、确认断言，另验历史无元数据不借用新版名称。新增四套现有回归，按名称和次数覆盖 100 批与 101 批；968 项通过，零失败、跳过或待执行，回环配置和 636 文件已核。控制器 `fd7bd1e4`，`cyf-team22-1231-102-web`，`77285359f9fedf31a17395ab2b1692402cfed071` / tree `f48a05208c50c040f6071cd1c1d54d8f5c3bb248`。101 报告、102 报告、清单、包 SHA-256：`b5e7b7d9846b29c24f147dd6f05ff05562595fae1dd93baf69ec6bb8d70a8bed`、`aade7203ba5e9dd771573e45ae273a38a589bab3c6a7c804e7f7e97a36d89d49`、`32433c6b6f35bfdeed70a713983360309d9148466017cd27413bef63a49355c1`、`c9187ba73496c58b2ba4c560e508ed3439d03ce0418e97e5d1d98c7f73ef987e`。仅原型浏览器与正式组件回归，非原包浏览器正例、团队执行或同版 FULL。

<a id="join-api149"></a>
## T22-JOIN · 2027-01-01 · 普通单验收数据与重开查回

- API 149 沿用 148 的独立第五单。验收故障回滚后按原操作查回，待核上下文仅允许查看与查询，恢复完成后按操作号读到同一回执。六段数据（待验收、命令、处理中、待核上下文、回执、完成）与 Web 夹具逐字节一致，SHA-256 `15eb9e276e8bafcff50bf402fb6e6cdf0a1dcaeac92dfd04faffa8c0cacf0f6d`。未导出用户正文或认证信息。
- Web 组件用这组数据核对单件成果预览不等于验收、不展示清单和来源标识、提交中禁用、首次失败后重开只查原键、用户显式恢复才按原键原批提交、完成重读后才可清除记录。98 批另有团队并发场景失败：重挂后测试额外刷新并让出一次事件循环，没有等原操作查询和批次核对结束，读到“正在核对原验收状态”。99 批改为观察两项都结束，但新增断言把尚无上下文时的空值当作布尔假。100 批改验实际确认入口拒绝打开、恢复入口不提交；保留最终只读、不能把另一页的成功当成本页回执、精确请求次数和原键断言。未改产品交互。98、99 失败报告 SHA-256：`ab32883c209a487622716f33e75dc519aaa79c6f1d636b66d9b61adabf2c3ab0`、`365781f56c48115e629771a13de7a3765bba90b22f6e9fcd99e2a46f5528d0c7`。
- 控制器 `b18f622d`。API `cyf-team22-1231-149-api`，`6c8d9068fe3257a3c207ead8ab7534715ec8d848` / tree `7541dccd6c518396ab700210ab1d01c0ba639fa1`，49 份 XML、544 项通过；普通单 XML、JAR、包、构建证据 SHA-256：`f65de24e691b8b9425b9f4eb2d559288b3504a7c2879a146dca2c95c4f5f961f`、`33db00137d9196de55053cb5164d4de4469780b14bfd8b6bbb2488721b627e4a`、`b847dd310213a09dfbab539a7ff071bf523dad1f64826336ecf75a0e31128dc1`、`6894ff23d26ee823d475016fe2a22200b7c673a346ef848f0b99311a3aa20846`。Web `cyf-team22-1231-100-web`，`5e9474a2aa02ccdcc4ff4ebd6cb4138d778fc591` / tree `33fa3f20e9b8301fb179d580de095b8a31bb1338`，879 项通过，零失败、待执行或跳过，按用例名和次数覆盖 97 批 836 项及 98 批全部用例。回环包 636 份文件与 97 批一致；报告、清单、包 SHA-256：`57ebffed26fa60dde1c2d19220c3d275f0b81d4340ad6851bffd7d21f1637153`、`083cfb20f7b2951a636efa76ae15fbb8cbe09aafc8daa1b4b434139de310b949`、`c85a6b49f6e49bae0c1061ac07ee60460466d9bdd85f9bc60b07f0e71cdcbe68`。
- 当前 Runtime `81e7932` 两位混合发现均为 `PARTIAL`，未声明模板。以本批发现进程的执行器源码核摘要，独立非特权身份只做相同参数的空输入握手，创建命名空间仍被拒，临时单元已停止。握手记录 SHA-256 `9a4264e0bcb390e403f374ed2cc42278355d44e05a62c74e262b301b63a38e67`。未改宿主、模板、灰度范围或授权。不是原包浏览器联验、真实模型计量或团队履约；92、213 批、28 项与同版 FULL 仍待验证。

<a id="join-api148"></a>
## T22-JOIN · 2027-01-01 · 普通新单文本交付、本人验收与测试钱包恢复

- **复现与修复**：144 在非零业务分区复现 Agent 成果准备入口 `validScope` 拒绝；正式提交及决策的同类零租户限制由静态核对发现。145 在三个入口沿用进程分区策略，保留客户端、本人、任务、授权版次、租约和角色校验；跨分区不得重放、占用租约或验收扣款。49 份 XML 544 项通过。144 失败 XML、145 普通单 XML SHA-256：`369a6f308f73934c080003c429794cd4e82451b9037c4963ddda86ebdf8b50e0`、`51ac50a9c384f5d9a74706715c809a0cc8c7284560c5927d03cc8fc027c5c2e0`。这是交付阶段的修复，不能解释 213 批页面无匹配。
- **独立新单**：146 第五笔纯文字单推荐 503。隔离编码器的查询断言只认三份既定文案，把新文本误判成双资料单。147 改用实际提交的无附件草稿核对标题，仍断言不混入文件名或私有标记；未改推荐算法。146 失败、147 通过的普通单 XML：`fa5b865678fd66aa4f9e6e4b8636a9ff6e97ebfb3a0fe7a4f7a42774873abb90`、`bdad45446193fe028e24dd66444210123135797ac5b35dd1b53a75cf4952fc5c`。同一安装与会话，原四单仍只答复、零交付，合计预占 19 文。第五单经回环大厅提交、确认范围、两名候选推荐、单人实算 4 文、签约与常驻派发，非特权 Runtime 从本轮用户文本生成排版结果，走原协议两投、持久化及迟到 ACK。`POINT_TEXT` 后自动提交但不自动验收，核单一正式批次、清单和成果、原消息与快照、原指派、摘要及任务本人读取的完整字节。`POINT_SUBMITTED` 时无验收记录。两位外部账号均不可代读、下载或验收，错误批次摘要拒绝且不扣款。
- **恢复**：148 在同一第五单实际写入扣款、决策及验收事件后注入存储故障，响应 503；原键 GET 仅返回 PROCESSING，任务和批次仍待验收，版本、工作项、事件数、五笔预占和七笔流水不变。异载荷拒绝，双请求同时以原键恢复，同一操作和回执、仅一次验收事件，重放与查回一致。`POINT_RECOVERY`、`POINT_ACCEPTED`：任务完成，原批已验收、只读；仅一笔 CAPTURED 4 文，其余四笔 HELD 19 文，可用余额 1977，八笔流水含独立技能安装。没有团队预占或分账。
- **版本**：控制器 `ef426d91`，Runtime `t22r146`，`81e7932770e95a0d43e5c370524c99ae4d6abd14` / tree `719027c88fd8affedcd9f7bfac02e0373afeb449`，1.3.157，37 文件，956 通过、10 跳过，零失败或取消。peer、包、清单、日志 SHA-256：`ba6193b504f0b04fe0452798a940a91bb4d88ef0550e8312d81c57cb8a5a7f16`、`6dcb6b88a1367fd12d1819070f8bbb69444ddf5dc278827137e9b3cb8e252fc6`、`798dd05f50acaced7a110913eb2c351ae6075f84dddd908a6396b258bcc0f593`、`5c60174b428e7213a713a7781de23e9b845b45f13a92d5f44968332206cd9c9e`。API `cyf-team22-1231-148-api`，`d643c03f8e765c22c47b3b4161bda212e0786611` / tree `2ce6cbea457f44396da734424281a40c602df6d2`，49 份 XML 共 544 项通过，无失败、错误或跳过；按用例与次数覆盖 147，未运行 `JuyitingWorkflowMySqlTest`。核验锁、分层、fresh JAR、4 + 1 个非特权进程退出 0、ES 停止。普通单 XML、JAR、包、构建证据 SHA-256：`287b2189b033ea81e312ef1fc5f7b0943da4a16ed33cfb406fc7b552222c0eaa`、`306cb2d2299092a79f05c397254cf4aa3f6686d94ce1f80792a5509c4ce462e3`、`7585e4bdc1457720cda02ca7ec6e56ee79ea923977c95db3d608b2244aa0c641`、`584e02e0865fcb0bd2218d5d2d6d7592051bb81cba1113cb0b1ae6ccfacfa622`。
- **限制**：独占空库、合成身份、受控向量和测试基准、离线排版引擎；签约及验收经带安全过滤链的 MockMvc，WS 容器受控，下载走本人内容服务。非浏览器原包正例，非真实模型、工具执行、计量或商业收费。两位团队发现仍为 PARTIAL，未增加灰度路由或放宽准入。保留 92、213 批、28 项及同版 FULL 缺口。

<a id="join-api143"></a>
## T22-JOIN · 2027-01-01 · 普通新单验收上下文与成果来源

- **复现**：140 在 139 的普通单流程中接入验收读取。首次创建议事请求时 `ChatTypedReviewContextService.freeze` 经 `AgentTaskFormalDeliveryReadServiceImpl.requireScope` 拒绝正确的非零分区；另测 `ChatDeliverySubmissionService.consume` 调了默认查零的三参会话锁，原会话无法匹配。普通单与提交测试失败 XML SHA-256：`ef494fc2abb45bfe1e1fc3a2da70ceb227376cff7008df8ba1a8d725bd6af1d2`、`1864b28ac6e50c067384f9c8235a7237913ad378edfa43a77b8fe08ee0d0b692`。这不是此前浏览器无匹配的原因。
- **修复与复验**：正式交付读取、完成消息来源和 Chat 固化操作按已有进程分区策略准入；提交使用四参锁，保留原授权、会话代次、来源、摘要和重放校验。141 验收读取已成功，测试误把指派版次固定成 1（实际 2），改为逐单比对原启动记录、当前授权和已存答复；补齐旧测试的有类型版次及构造参数。142 另有六项媒体回归夹具把任务号当成执行号，改为按接口核对本人、执行号、运行及输出，重开流比对字节。缺指派或授权版次按来源不可用拒绝，不当作临时内部错误。两批对应失败 XML：`19968a8f95fdc49286273bcd6afeb646ebe258be643b218b0fa878a94f9376d6`、`612dfa62c565e8a5c4e0a0cac052c297adec032a3797eae4f4cad7a049bb6edb`。
- **同单结果**：沿用 139 受控身份、安装、成本和离线引擎。独占空库加载三份已有 Chat 验收和固化建表脚本。原请求事务回滚不留冻结行，重放不增行。`POINT_REVIEW frozen=4 foreignDenied=8 promotionDenied=4 submissions=0 deliveries=0 decisions=0`。四份普通答复即便使用精确消息引用和摘要也不能转为成果。两名提供者不可代读，异分区取不到冻结记录。`POINT_REPLIES confirmed=4 duplicates=4 replayOnly=4 heldWen=19`，测试可用余额 1981。另有非零分区明确文本成果的控制器、读取及同键恢复专项，使用内存 JDBC 和替代 Agent 域，不是上述四单的成果，也不证明实际执行、交付、验收或分账。
- **构建**：控制器 `b9beb0ff`，Runtime 仍 `8d48543`，API `cyf-team22-1231-143-api`，`b9bbb0e89dfdda0f55c58f0fd82c9044ecd6c44e` / tree `911fd48cfe525ab8cb06d5590a759f61f9fb5c4d`，45 份 XML 共 498 项通过，无失败、错误和跳过，按用例名与次数覆盖 139；未执行 `JuyitingWorkflowMySqlTest`。已核分层、锁、fresh JAR、4 + 1 个非特权进程退出 0 和 ES 停止。普通单 XML、JAR、包、证据 SHA-256：`78bf49a5a41a6d1c78b5618556760259f97ed80805358284d4bb31a02c2790ce`、`42d720f12bd95b1c9ca5fe30510665bbd5060f1d191aa1912cc890fdd883c934`、`805eb21495d8594074c1328c852af4f6e909a4f42be337751f86cdd775068d54`、`e281bfcea1040a3693a35274fc5912dabccff40bf334fb82dab756d08ee3d96e`。两位团队仍 `PARTIAL`，未增加灰度路由或更改开关，92、213 批及同版 FULL 保留。

<a id="join-api139"></a>
## T22-JOIN · 2027-01-01 · 非零业务分区议事最终答复、确认与离线回放

- **复现与归因**：136 四个入箱轮次均带上下文交付计划，离线引擎未返回完成原因，进入不确定结果分支后缺少 `reconcileTurn`。测试驱动补全完成契约、区分协议输出与时序日志。137 四份最终回复均已准备，首条由真实 API 处理器返回 `CHAT_TURN_FINAL_REJECTED`。`ChatActionFinalValidator` 将服务端轮次租户写死为零，正常分区的答复也无法入库。两批普通单失败 XML SHA-256：`95c6ca05a4713c96bacb33c6b8053616e6eb8411bf31f596b695818775ad64c9`、`1af4755e3733d2aaa03b198377f9ef832011c54d30c86438b4872d9a5bb901c3`。这是签约后答复问题，不是浏览器无匹配的根因。
- **修复与预防**：138 仅在 v5 答复绑定校验中改为校验精确分区标识，不裁剪、不改摘要输入；仍由已认证会话、原派发归属和锁内快照决定分区。新增摘要分区敏感性、零租户重放、非法值拒绝测试通过。扩大回归发现旧 v6 测试反射调用失效的私有签名，XML `b4fad496fa32c7c746e8710cae8dda97afaca12baa46891bb86a5b4ecb9b16a3`；139 改由公开 `persistFinal` 进入，保留有无附件两种分支与原断言。
- **同单跨端**：沿用 135 隔离边界，测试空库加载已有任务线程表，发单人未订阅。先验证收件和去重，再显式恢复处理器。引擎为受控只读离线适配器，`runFastChat` 处理原派发上下文并将 `deliverable=false` 的 `ANSWER` 经原会话发回。API 收到每份原始回复两次，仅一次写入；实际 `chat.message.receipt` 原文回传，运行端逐笔从未确认到 `confirmed`，重放为 `duplicate`。四份延迟恢复通知未改变已保存结果。四个用户消息、四个答复、四个独立结果，原键回读、摘要复核和本人事件回放一致，外部两位不能代读，错误租户或客户端无法匹配派发。`POINT_REPLIES confirmed=4 duplicates=4 replayOnly=4 heldWen=19`，测试余额 1981；安装账独立。技能恢复本次 851 ms 观察到可检索。
- **构建与核验**：控制器 `2c5839a8`，Runtime `t22r137`，`8d48543f9ee01418ace0a70e4a54d037e5d79120` / tree `be0c4c48e7e059e8c3b142463bef89d9299c20e8`，1.3.157，37 文件，956 通过、10 跳过，零失败或取消。peer、包、清单、日志 SHA-256：`468bcb02ad1b9554a4e58bf1b7c1ba777d358ceba76c4ae3c3ef1040e67b08f9`、`a2d8010f8b03d231919fa2041dfaa39e212ac57154b05bad71d6407ed0a3fe2e`、`798dd05f50acaced7a110913eb2c351ae6075f84dddd908a6396b258bcc0f593`、`4c2e98ce8d9198126f1501c4c8b9a51736381506d4167bcad553ca3958143ce4`。API `cyf-team22-1231-139-api`，`b567a376ff67c1a49d311814411daab92e386a9b` / tree `3d6ef3b3e98062f84617c02feffaf8b4b33546ac`，38 份 XML 共 396 项通过，无失败、错误或跳过。按用例名和次数覆盖 135，新增答复、交付保留、退改、行动派发与 Runtime 身份 56 项。已核分层、锁、fresh JAR、4 + 1 个非特权进程退出 0 和 ES 停止。普通单 XML、JAR、包、证据 SHA-256：`9cdb8320ba611585b76201bccca56757a39404a36ad0a4d7d61fddc0f0560e3b`、`53cfefe04acb77231de2a47782997747bdf023cb56a72682c614ff986709f4e6`、`eec159f970a1468676a6a9ea661f00946e0eefb9941e722fa10b9cc81d05b4a5`、`1a1f12b307a9951453d035bc422962487453af8191bb5073a0ff38f448f3161c`。
- **边界**：未运行真实模型、工具或交付；没有公网 WS、原包浏览器、实际用户已读或收费证明。两位团队发现仍为 `PARTIAL`，未借用单人结果证明团队合格。92、213 批及同版 FULL 缺口保留。

<a id="join-api135"></a>
## T22-JOIN · 2027-01-01 · 原注册会话的跨端派发与持久收件

- **只改测试**。沿用 134 的四笔独立签约和测试钱包。在确认四笔建会后放行常驻 `ChatDeliberationOutboxRelay`，四行 `AWAITING_ACK`。同一技能安装、目录和成本注册的会话通过测试传输逐帧交给非特权 Runtime。原始字节各投两次，`AgentMessageProcessor` 暂不排空，真实收件箱落盘，ACK 由运行端生成，经 API 处理后传回控制帧。`POINT_INBOX sent=4 pending=4 received=4 duplicates=4 receipts=8`。四行 `SENT` 各尝试一次，四轮 `DISPATCHED`，派发来源、安装、会话代次及上下文摘要一致。四笔共 19 文仍为 `HELD`，测试余额 1981。技能恢复首查不可用，本次 594 ms 后观察到索引可见。
- **Runtime** `cyf-team22-1231` 的 `t22r135`，`0b3fc73543a7484bfe8a5add217567d55e9add2b` / tree `eb728e7846f20cea952a90dd6b0142bb85fa8d6b`，1.3.157，37 文件，956 通过，10 跳过，零失败或取消。peer、包、清单、日志 SHA-256：`089431c9f808b45701b3d1c6ccd48e7da42abba739215501488868cc0570e472`、`4865d8af8a35e32988a4503eb677fd0ae951117900d7bd9bcca619c93f50c931`、`798dd05f50acaced7a110913eb2c351ae6075f84dddd908a6396b258bcc0f593`、`e36605c961c2806dec47d70ef19abbda28b10ebb215cff0f95452497a43ddd56`。
- **API** `cyf-team22-1231-135-api`，控制器 `7dec3f54`，`3d77896dc9af89d03335df8bbaf65b655fa8d3d3` / tree `05d5a939d4c4c269e23cc684f86c0d4e70960718`，32 份 XML、340 项通过，零失败、错误或跳过，按用例名及次数覆盖 134。分层、锁、fresh JAR、4 + 1 个非特权进程退出 0 及 ES 停止已核。普通单 XML、JAR、包、证据 SHA-256：`6e18d56235013860c7e7e284b08ebe74576a1da92cd1150edf8618f96a7c7138`、`dd231880c45f1871bb7cf5f7fa806176221994bc5398cd339c15b14f7e62feff`、`853489b2cac4cb1c57827e64ea0ff9928f758021fcd4b8d08bc9178ec2403c7d`、`6cf078364aa8fa4c1be53782090fa3eb232192413aceef9ef3bcb1caa00ce8a9`。
- **边界**：两位团队发现仍为 `PARTIAL`。本批未跑模型或工具，未通过真实网络 WebSocket 和原包浏览器履约；不证明执行、成果、计量或分账。保留 92、213 批及同版 FULL 缺口。

<a id="join-api134"></a>
## T22-JOIN · 2027-01-01 · 签约后建会、外部派发权限与常驻队列

- **复现与修复**：131 测试局部变量重名，编译中止。132 修正后，前两笔确认成功，首次议事事务在 `ChatBountyBootstrapAdmissionService.admit` 拒绝正常非零租户，失败 XML SHA-256 `f236adbbf04e30c21f5459e462e6ca9b2141b42a01fdbce5df82e80de1c4e5a8`。启动、绑定、结构化议事均曾限定租户零，部分会话读锁还默认查零。133 改为按进程配置准入，显式传租户查询和加锁，保留任务根、本人、原授权、资料摘要和事务边界。没有开放新路由、启动站点服务或改默认 DAO。此问题发生在签约之后，不解释此前浏览器无匹配。
- **133 → 134**：同一独占 MySQL 及当前技能，沿用 130 的大厅 HTTP 与 MockMvc 签约边界。按真实启动记录领取双资料和零附件两单，错分区或客户端拒绝，另一人领不到。逐单回滚，八张 Chat 表计数不增加；提交后同一启动记录重放仍为同一会话、请求和用户消息，资料目录分别 2、0 项，原键查回 `ADMITTED`。待派发记录按原授权复核，外部承办人身份可匹配，发单人和另一位提供者均不能冒领。133 为 27 份 XML、304 项通过，普通单 XML `f8a904c67efdf9ec2172daf294ce919172ba72dcbe2e1005e0991210462965f8`。
- **常驻消费**：134 三张文字单均显式选择范围并用原文确认验收草稿。追加「核对读书会通知：改为周日下午」「核对通知：读书会改到二楼」各 4 文。仅在隔离调度测试上下文启用 `ChatBountyBootstrapRelay`。前一单在应用就绪前为 `PENDING`，就绪后由常驻调度恢复，后一单在就绪后签约；两单均无测试直接领取、调用处理器或代填回执。原键回读与确认重放一致。四笔分别 7、4、4、4 文，四份不同请求和预占，领取各一次，测试余额 2000 → 1981，安装账独立。四条 Chat 待派发，未发送。没有把在线消费归因于某一种唤醒机制。
- **构建**：`cyf-team22-1231-134-api`，控制器 `c7078065`，API `ceb9a183f2d11660b71acd5087c4839575d75e12` / tree `e8604128b3664ad0b7a1f4c7614217d89911b88c`。29 份 XML 共 324 项通过、零失败错误或跳过，按用例名及次数覆盖 133（含 130），新增恢复 19 项及调度事务 1 项。分层、锁、fresh JAR、4 + 1 个非特权进程退出 0 和 ES 停止已核。普通单 XML、JAR、包、构建证据 SHA-256 依次 `7abcf89123483fd20baca36cfe692ac751d1b43bc6f623d09a00e7e758a4d664`、`cec5e5e2be4488ab6d1e8161ec8fa51e6739d7e08f6fc349f4f972217d6d6d65`、`91050244c8cb368ad86d122ec0d91591132c466bdb08a81c39e9b45db89200c8`、`7fec9aba88e8b53d196b478b3185f3402a639bdef3548178ba30a458b657d3bf`。
- **未覆盖**：讨论就绪声明、向量、合成身份和测试基准仍受控。两位团队发现仍为 `PARTIAL`、无有效模板。不是原包浏览器、消息送达、实际执行、商业计量或测试分账。92、213 批及同版 FULL 缺口保留。

<a id="join-api130"></a>
## T22-JOIN · 2027-01-01 · 双单独立确认、停启重新取价与验收草稿

- **API 130** `ba3966fd5fa2bec29d95238282e919da12bd4f26` / tree `0c2c13fd5fa4cb7858dfb941ba87bfd66ca54c52`：沿用 129 批环境。两单停用后历史报价可读，但各自首次 POST 均 409 `TASK_QUOTE_UNAVAILABLE`，按拒绝键两种 GET 均 404，无授权预占。重启技能后首查 `UNAVAILABLE`，本次 604 ms 观察到索引可检索；无巡检推进。新键取价，双资料单先确认，纯文字单再确认。两种回执均核对授权，外部双方读原键拒绝，发单人在另一单查已用键也为 404。第二笔确认后第一单原键仍指向原授权。同键重复提交仅两份不同授权、两条启动记录、两笔不同预占（7、4 文），测试余额 2000 → 1993 → 1989；50 文安装账独立，零团队运行与分配。签约使用 MockMvc，非站点。两位外部探针仍 `PARTIAL`、审批 409，无团队价。
- **先原型后产品**：`web/prototypes/juyiting/index.html#home` → 一句话办事 → 确认交付范围。`proto97red` 复现选交付内容后验收要求仍为空。`proto97a` 首次带入原文，清空后改选不补填、缺项聚焦、编辑后须重勾、保存重开及空/失败恢复。320、390、599、601、844 横屏、1440 宽布局通过。390 前后截图 SHA-256 `9d1053351c64c93fa1484bcc3381115acf375ac9081662cfb20e7fa3c2421edb`、`8a3dd1a4d569f3179fb9e42d2f4484cd2e38d3ac0ed3fa30824f4e791f6d40d6`。改动三份原型内容摘要通过；全清单仍有与 71 批相同的六份无关旧摘要不符，未修改。
- **Web 97** `998db021e13726af3a8f6c20623af9627a6cb072` / tree `6c5a903a37bd9e9a5cd5426d0bcd9e25608248ba`：快捷入口只从当前读取的需求正文初始化未确认草稿，已有验收要求优先。正文为空或超长不猜、不截断，不自动选择内容、数量、资料或同意。用例覆盖用户只选无额外字段的规格、勾选、保存，不要求再次输入。六份 API 130 合成响应与同批 XML 及 Web 夹具逐一核对；两单从有价到主动重新取价后无金额、不可确认，恢复后同名单重荐不自动重询，主动取价换键，明确确认仅带新报价。组件回放不等于跨端联网；API 两单仍使用各自显式验收文本与测试基准，不是商业计量。
- **构建**：控制器 `fb261ce2`。`cyf-team22-1231-130-api` 24 份 XML、275 项通过，含 129 批全部用例；分层、锁、fresh JAR、4 + 1 个非特权进程退出 0、ES 停止已核。普通单 XML、JAR、包、构建证据 SHA-256 `6d3f28e452eeed1a320993510d35b1bc67d1d28572e96874379de01c4ac25881`、`f1b3e70c6395dd998ef25423f23cd2cfb0658fbea1f9e1415a87e10beeca024f`、`fd0c4b3538e7cd5fecdba1d29dc670d16cae79a92ad225b9f9cb10763725d111`、`fa31e24394233ec7e78e3c66abddff03b41533f305b914c6dab070abe34abd93`。`cyf-team22-1231-97-web` 88 套件 836 项通过（96 批 832 项及新增 4 项），零失败、跳过或待执行，636 份资源已核。报告、清单、包 SHA-256 `044632a0a4f1aa60c7ee4913689974649fc64425e4d8abc37052a72f85ae58ff`、`5917b01ab893bab74710db81f94023a341bbcd174c02c120b1170351bfe98787`、`192bb5750c7f52d0fbef1988efce307ca0eb4059cbe3766511db4d6a443895bf`。两包未安装。
- **后续边界**：普通 `DELIBERATE` 启动记录不代表已创建会话。静态核对 `ChatBountyBootstrapAdmissionService.admit`、`ChatBountyConversationService.ensure` 和 `ChatTypedDiscussionAdmissionService.admitInternal` 仍有限定租户零的条件；须按完整进程分区、任务归属及授权继续复现，未验证本批进入议事。92、213 批与同版 FULL 缺口不变。

<a id="join-api129"></a>
## T22-JOIN · 2027-01-01 · 事务触发索引与固定分区单人确认

- **127**：常驻队列先启动再安装，按事务提交发送技能变更，回滚不调度；停用提交后、Runtime 收到命令前旧价已拒首签。巡检延至约 30 分钟后，游标未推进，未手调修复或刷新。19 类 209 项通过。129 批仍为 `signals=15`（调度修订而非执行次数）、`sweepAdvanced=false rollbackSignal=false`。恢复首查 `UNAVAILABLE`，本次 852 ms 观察到当前文档可检索，不是生产时延。
- **128 → 129**：同一双资料普通新单读到范围版 2、任务版 1，签约前原键查回预期 404 却返回 401，服务校验也拒绝非零租户。失败 XML SHA-256 `f6ecf2a29fa02064c0d97f09e81553ae70fdffb271914745db304d340a64db77`。确认控制器与签约查回服务均限定租户零，改为校验 JWT 与受信业务分区、主体一致，沿用服务归属、授权及幂等校验。上下文不符或缺失拒绝，最小灰度不新增确认、查回或需求快照路由。此故障在推荐和报价之后，不解释 213 批无匹配。
- **正反例**：两张大厅新单、两个外部候选，其中一位有依据。显式确认范围后按测试基准取价，停用无金额，恢复新键取价；双资料 7 文、零附件一句话 4 文。核对同批 `owned-hall-wire` 六份响应与 XML 摘要。双资料单另用 MockMvc、同一安全链、签名测试身份和同一 MySQL 核对原键未签 404、本人确认及查回、两位提供者各 404、同键重放同一授权。两份输入、`DELIBERATE`，授权、启动记录、7 文预占各一；安装账独立。纯文字单未签。两位普通及团队发现均 200、未声明模板，审批各 409，手选、推荐均不合格，零团队预占。非原包浏览器、实际执行或商业计费，不替代 92、213 批及同版 FULL。
- **证据**：`cyf-team22-1231-129-api`，控制器 `90a850c1`，API `f9fea9ef00ae773144241c920e29dfd9c3d01f42` / tree `6e8c62d8504768c96d0bf36e4ed4efcdad18c54c`。24 份 XML 共 275 项通过，含 127 批全部 209 项，零失败、错误和跳过。已核分层、锁、fresh JAR、四个技能及一个发现进程非特权退出 0、ES 停止；worker 约 165 秒，未安装。普通单 XML、JAR、包、构建证据 SHA-256：`2b4d7d89a7df9fe2c92f5f60886bfca8a05e59dd41b17929d304aa4785b0ce09`、`3b94d4570108e92e5f993351e1aa7ca5e0d5176c99446e95775448cab1800dff`、`191a3e863fc6cca617b61632f841dc4221df5e354008948f677aa227d937dcce`、`321de171044d1fee1b6162b92b5fd4cfa365de090c154e04f83fdfe1a48f26d4`。

## T22-JOIN · 2027-01-01 · 同单双外部会话与两种任务发现

- **边界**：仅增强跨端测试。沿用 124 批两张普通单、同一真实技能安装和两名外部测试用户。在双资料单确认范围和计价后、签约前验证两种空队列。集成套件的登录、WS 连接、讨论就绪和价格仍有受控输入，不是浏览器上线验收、真实计量或团队执行成功。只对本批新建的独占空库加载 v6 执行结构；不修改站点配置、共享库、宿主隔离或路由。
- **Runtime 125** `045a9817ce277e1db78b27d8c2a705d096dcb9fb` / tree `0a10603d452b29f70665205d911f9cb84ce6a74a`：新只读驱动 `team-discovery-http.mjs` 保留 `teamCanary` 混合发现、真实非特权空输入隔离探针及会话凭据校验。仅允许两人各自向指定回环 `/internal/agent/executions/commands` 发普通与协商 GET，拒绝任何非空队列及其它请求。未改正向执行驱动或 `announceOnly`。1.3.157，37 文件，956 通过、10 跳过、零失败或取消；新驱动由 API 126 跨端覆盖。包、清单、测试日志 SHA-256：`2567a49655f64323726fadfcd3398107ff7b45d2bbe76530f5548423ba450779`、`798dd05f50acaced7a110913eb2c351ae6075f84dddd908a6396b258bcc0f593`、`e3041b40c16ec4279ad538afe2ac51a9c08838ed3b3fc3fed09ca24b0ed86adf`。未安装。
- **API 125 → 126**：125 原索引工装未给 API 配置私有网络，发现启动器要求仅回环，在子单元启动前退出 1（无发现进程回执，普通单失败 XML `b28bcf1874b49849c023a7da200567a3cc927d440ec0c32c6bd17d6e1a4a34d5`）。126 同源码改用本批独占 `PrivateNetwork`，空 ES 9.3.0、非特权预检、API 与发现单元共享该私有回环，分别核对网络标识及仅回环，未放松启动约束。
- **观察**：本单普通发现使用 `PersonalWorkspaceExecutionServiceImpl`、持久身份与 MySQL，两次 v6 查询完成。两位各自普通与团队 GET 均 200/E0、空列表，`advertised=false`、`PARTIAL`、零执行、零延后。API 按持有人、绑定、模板核对两位均无有效路由；供给审批分别 409，手选和推荐均 `NOT_ELIGIBLE`，没有团队报价、预占或执行。此批只证明执行器未就绪而普通发现仍可用，不由缺头反推底层错误；92 批命名空间拒绝的正向缺口保留。随后实际停启后首查暂缺索引，本次 2148 ms 观测到当前文档已可检索，双单 7、4 文恢复，第一单新价服务层同键仅一次预占。
- `cyf-team22-1231-126-api` 控制器 `e1db6131`，API `c928407a92206911566d150c229b6007b06a9dc0` / tree `153f7fff1e81cbb07f3ba717986f27bc32017786`，`indexedOrdinaryManagedInstallToSignedQuote` 24.130 秒。与 124 同一 19 类 209 项全过。锁、分层、fresh JAR、4 个技能及 1 个双会话发现非特权进程退出 0 和 ES 停止已核。普通单 XML、Node XML、JAR、包、构建证据 SHA-256：`8089c01e1d2f9fb0e28f3ba13cc6bd90f6967d2da2e525cba2199b24885d314d`、`392d45b376810345ab15f8c4a8d7fea895a392ab26f45c1877f3d3b65ee20295`、`81e01e05bda316d2b82d6c9dc0db15c254c408cb8002b98ad976ce54a376cb4b`、`caac10f79a8b00f64befdf5eb658b0ea28f947b2e7d5e8e3b9adbe4cc752da80`、`000719bd68eaa3ba5e9bd3bf06b30507ebde5f683212ea45bd3bef02d1e06d05`。

## T22-JOIN · 2027-01-01 · 同会话停启后双单推荐、报价与团队准入

- **范围**：仅跨端测试与验证记录，不改变业务准入、报价、调度或页面。沿用 API 121 的独立分区、空 MySQL、回环 Redis、ES 9.3.0、合成账号、离线引擎与固定向量。实际安装及目录经非特权 Runtime 和 API 注册处理器，WebSocket 传输为适配器。未接真实计量，非原包浏览器或团队原生履约。
- **Runtime 122** `bf1e6992b7eb0f721091f309f4a5ea781fa5b5cc` / tree `84ef3307c1dad439ee55939dbada3183da5fbf8b`：`skill-management-node-peer.mjs` 在原连接触发能力刷新，使用现有适配器和未改写的关联回执。1.3.157，37 文件，956 通过、10 跳过、零失败或取消。包、清单、测试日志 SHA-256：`e711d8ea349059c01eb1216ccc3e1573735b79d9566f243c81850ffce00e6f77`、`798dd05f50acaced7a110913eb2c351ae6075f84dddd908a6396b258bcc0f593`、`612245fac53e412fc23ac1e02e1faa0a3b7910d4111ad4015d75f42ecb34b932`。未安装。
- **API 122–123**：122 手选预览测试键仅 15 字符，`TeamOperations` 要求 16–100，实际 400 `TEAM_INVALID`。123 仅修测试键后，停启成功，但立即要求混合推荐得到 `DEGRADED`。能力事实摘要包含技能修订，原文和安装未变也不能用旧文档代替当前文档。两份失败 XML SHA-256：`d68c9447b32fb790d2626edff10e4ae8e852e97f34d5c4b85c572874433bc383`、`f0c2949fa0b78deb3c253c51c7e7087881b90798cb4fc9fe5ec90cef9238098d`。
- **API 124**：双资料、纯文字新单分别取到 7、4 文测试价。没有团队执行模板，两个提供者各自审批 409，双资料单手选及推荐预览均 `NOT_ELIGIBLE`，无团队报价和预占。通过管理服务提交停用、实际调度 `POLICY`；Runtime 收命令前原 7 文首次签约已拒绝，安装者无法继续提供推荐依据。停用完成两单均保留两名候选、无匹配证据，两个候选新询价都为能力不符、无金额及报价号；旧键可查原。启用未同步时仍无匹配。原连接空报告与实测序号依次 1、2、3、3、4；启用首查 `UNAVAILABLE / CAPABILITY_INDEX_INCOMPLETE`，两人均无依据。以首次查询前为起点，863 ms 观测到新修订带编码文档可搜索（测试巡检周期 2 秒，观察间隔 250 ms，非生产时延）；未强刷或手动修复。两单恢复混合推荐，独立新键重新取得 7、4 文且报价号更新。双资料单以新价服务层签约、同键重放仅一次预占 7 文，纯文字单未签，安装交易仍独立结清。
- `cyf-team22-1231-124-api` 控制器 `1bc109db`，API `28eb881865d2a6504645e5a897f72c61aaef145b` / tree `a3446a7b2732257a2a02ec7947f5deaf4c1168f9`。`indexedOrdinaryManagedInstallToSignedQuote` 20.433 秒；与 121 同一 19 类 209 项全过，无跳过。锁、分层、fresh JAR、四个非特权进程退出 0 和独立 ES 停止已核。普通单 XML、Node XML、JAR、包、构建证据 SHA-256：`17d5b25f9e2321b98a9f45b55dfeeb78973f6816cc7ccccef791672f8f739520`、`3ea77039732b780d32ce9c5c1bbe1a8722145770d5bc001b49d8d0fe64863cfa`、`0feaa816db36621667f85a4b6b92b5a2376789d981de931edf89bd4470cd8ced`、`f5d1fa915b824970af31bdff42680e59125e4215ed2d06e62b81bea26a0cdbf9`、`2b7e7a9c01a02522cfd6de59de3520a8906af121a5d6db741eb5ddc659d61d7b`。

## T22-JOIN · 2027-01-01 · 两类大厅新单的外部承办与页面取价

- **117 批** `9eae268de`：两份 v1 经个人资料上传，按大厅输入同时保存描述与引用，异主借用资料 422。两单均草稿 201、提交 202、原键查原、异主查原 404；服务端重复投递回同一结果，每次仅新增一个事项。确认时保留原文和版本，第二单提交后仍能查回第一单版本 1。19 类 209 项通过，普通单 XML SHA-256 `cf6ec89e9025cdb67cb3cab5d5d4ba29d59bf759227039b60d40159fad96da05`。
- **118–120 批**：118 测试客户端误给非团队第二单的普通详情附加团队协议，实际 403 `FIXED_TENANT_ROUTE_UNSUPPORTED`；失败 XML `2564c2b8bacf964dc39cb5a0ed89364d0455781de81d90ac23d6269a63005c08`。119 按普通详情路径区分协议，不改变服务端路由或名单。`cced4d199` 测试导出显示两笔订单的外部推荐均为 `boundToMe=false, canOperate=true`，普通单 XML `577844f670999adc6bb1d8f726d68e7281f82c4454e709457d4c55b2f9d94fb1`。119 的 `exportQuoteWireFixture` 不属于打包器接受的参数，`FAIL_PACKAGING / EVIDENCE_INVALID`，只用于定位，不采用制品。120 同源码以标准参数跑完 209 项和打包，普通单 XML `dc3b4f17d4ff77d378f8e44da50000768614371ad956fe53e09cca6ae29b6e05`。
- **API 121**：`AssigneeRecommendationService` 先前对所有人写死可操作，现使用候选摘要的本人归属；未改变排序、外部接单或授权。本人及外部混合排序、词法降级、两张普通单双外部复验，无私人能力披露。两单在确认后仍为 `open`，普通读取版本 1；同一次安装、独立测试基准，匹配者分别 7、4 文，另一人能力不符。仅第一单服务层签约，重放只预占一次。测试报告目录由团队专项声明，不修改打包器。双资料与纯文字响应文件 SHA-256 分别为 `f02124778883a39758d93b31e79080f9b54dbff589e2271d2270d3ac4fa05c40`、`3ab2f0fada52d65d4c1b7e73e49d656c88bdfa549d19e9ea9f02635ec4d973ff`，只含合成数据，不含请求头、资料与需求正文。
- `cyf-team22-1231-121-api`，控制器 `106c38dc`、Runtime `ed68708`、API `53d2f6a51cbb2c9bc78365739eb9b8c69b8aadb7` / tree `644165086099cce87ff020ace5ef70a039dfd915`。`indexedOrdinaryManagedInstallToSignedQuote` 21.338 秒；19 类 209 项，与 116 批同一用例集，零失败、错误、跳过。锁、分层、fresh JAR、4 个非特权进程退出 0 和 ES 停止已核。普通单 XML、Node XML、JAR、包、构建证据 SHA-256：`e1b4c2ad0d2d311a9f1affa17312495d7e00a72bc1ccc121fc6a2f74497485ca`、`f1523eb2ea5c05a78c420ec4b630d15c230d43f4a3bde12f474e22f028f53bcf`、`6dbc4b93f61b6aca1c291d6a011ef81e80e5fc71acaf01d37be72328dad5c84c`、`1a11dc3be3d08c05f168abea0a25bf5d52d00be77842a5fe1a3d8245990c4efc`、`1ac8711a02c4edc0d8877c8045130c86f326409fb085156966ab36c008d79147`。
- **Web 96** `75e0d83ae989f176b0038cce02c6f5123e716322` / tree `011ce9bceaab6413c2c95f47b0f5db24b07c6f87`：两份测试夹具与 API 121 报告逐字节相同。`useHallData`、`useHallTaskBudget`、`BountyPanel` 消费这两组响应；推荐与报价顺序不同，仍按 Agent ID 显示对应价格，未取价或选中不匹配者不能确认，切换不重询，明确点击才发一次携带原报价的 `assign-task`。原 830 项和新增 2 项通过，无失败、待执行和跳过；636 个页面资源与 Web 95 相同。报告、清单、包 SHA-256：`5fe3be14a1f115af22cad5687693bf73e11a435990243ebe4faab95153fc78a3`、`681f4fa38ef2872a4fdaedfc68ff9a0e67bb82f4224730b833ad325fda706f64`、`8d8e60e1cb1be311ff1ef65430c3459060d6ede9dc28ff6bb9ccf34997d7c22b`。仅组件回放和签名 HTTP，非浏览器在线联调、真实模型计量、商业定价或多 Agent 履约，未部署。

## T22-JOIN · 2027-01-01 · 同一安装，纯文字与两份资料分别计价

- **115 批**：`757a3298f` 直接建单只传标题，推荐可用，确认范围时正文及资料均空返回 400。失败 XML SHA-256 `5e8efe0cc6fed0115adb8a5b2ced2101a07aba8152b537d69e66becd233c4ca7`。`AgentTaskRequirementEditServiceImpl.validate` 和 `useHallRequirementEdit` 均要求保留描述或资料。与 `HallDraftEditor` 用户输入一句话后由原文生成标题、保留 instruction 的实际行为不同。修测试入口，保留清空正文及资料的拒绝断言，不要求用户另填标题或放宽校验。
- **116 批**：非默认分区、独立 MySQL、回环 Redis 和空 ES 9.3.0。`indexedOrdinaryManagedInstallToSignedQuote`（16.102 秒）同一提供者、相同安装实测配置，两份资料单已有 7 文测试报价时，再用“核对通知：读书会由周五改到周六”走 `POST /agent/hall/drafts` 201、`submit` 202、`GET /agent/hall/submissions/request` 原键查原，异主 404。第二单无附件关联，未列名团队入口 403；确认前推荐已返回两位外部候选，仅安装者有依据，词法与固定向量混合。清空文字编辑 400 后保留原文、显式确认范围和验收要求；不借用两份资料基准，缺对应基准仍兜底。独立零附件测试基准后为 4 文，另一人能力不符。新旧键均返回各自原价，第二单未签未预占；回到第一单仍按 7 文一次预占，安装费不变。
- **证据**：控制器 `3de10462`、Runtime `ed68708`，`cyf-team22-1231-116-api`，API `766c22f08d4da35a2125ef3fe222b1cec6f9ae2d` / tree `9c966730676ff46c1b2db8c9c7589a0cd7538264`，19 类 209 项通过，失败、错误、跳过 0。已核锁、分层、fresh JAR、4 个非特权进程退出 0 和 ES 停止。普通单 XML、Node XML、JAR、包、构建证据 SHA-256 依次 `b57591b21cddcc231b31fd218d6d5aa003a946d0142dd3b374e9c2d621e07693`、`a5e178846f0990c2bb75075c1529d3bec06be59551636a2e77694caf294cf072`、`15365ee77679c47d109d06a2317d8fcafa80da5c951b859db73c660a310f8817`、`a396a52b63cab8eaeb6ed3f1ebf76dc07189e57282b107129427c16873ff7cd3`、`9c6f182bbba19a8e669a9a3d2e38bb41707e70a855bc8f2b710ce38ee6abb7f5`。仅变更隔离测试，沿用 114 批受控输入；本次为签名 HTTP，非浏览器操作、真实向量、计量或生产售价。未关闭原包、团队及同版回归缺口。

## T22-JOIN · 2027-01-01 · 安装实测配置经注册进入同一普通新单

- **API 111 复现、112 对照**：非默认分区、持久身份、实际注册处理器及 MySQL。安装已 APPLIED、尚在 VERIFYING 时，首份非空报告与目录同时到达。事务内校验时安装仍待确认，序号 2 已消费但成本被撤回；目录随后 SUCCEEDED，原序重报仍不可读。`de73ad735` 失败 XML SHA-256 `cc0163023dd1e28a958fa77ac875a09f452e45bfd4c9aff5dbaac8e25817dab4`。`22393ed20` 按新时序验证空撤回、同序冲突、低序无效及高序恢复，另用实际 Node 两帧与 Java 原始回执核对读回。19 类 209 项通过，Node XML SHA-256 `c13aac3fa98c028f21aba7b299819d4d3f614ca587130cf64f60fda3e8934b1c`。该批普通订单测试仍用合成配置。
- **Runtime 113–115**：1.3.157 `3939149` 对未确认的新目录先撤旧成本，关联 ACK 后重读再报，过期回执不发布，断线重置。114 加测试辅助，115 接入控制入口；实际入口由跨端测试覆盖。`ed687085c7646a35a0f2f3f673820a04c361fe1b` / tree `900002268c0566bbffb9973e5b9edafbf74d8259`，37 文件 966 项，956 通过、10 跳过、失败及取消 0。包、清单、测试 SHA-256 分别 `0f68ae35647a3f48634e3202bf02a49a7a32c98ed5de38ca4eb54e33690cb99b`、`798dd05f50acaced7a110913eb2c351ae6075f84dddd908a6396b258bcc0f593`、`f4a880cb732bc9366cfe58115b4ec35d45c69ef2e6bfc6db282c0673f3b4e324`。未安装。
- **API 113–114**：113 `254c33228` 连接 `AgentServiceImpl.register`，测试桥误将能力索引也按仅允许非负整数的技能协议读取，失败 XML SHA-256 `9736c7d30ca50a28fc428cc861ced5e2e8bfcffadbfc15e048b32d64014ab7ac`。114 用通用协议校验两种回执的关联及成功码，只回传原始 `agent.registered`。未放宽业务校验。`indexedOrdinaryManagedInstallToSignedQuote`（15.601 秒）不预登记新目录、不代写成本：非特权 Node 安装、读取已安装指令与本机工具链，目录成功后再上报，逐帧对照报价主体读回值。核对规格、安装号、包、采集策略和模型路由。常驻队列、回环 Redis、独占空 ES 9.3.0 自动索引。普通签名 HTTP 新单“读书会通知核对”两份 v1、两名外部候选，确认范围后无基准仍兜底，有测试基准后仅匹配者 7 文，另一人能力不符。服务层同键两次签约一次预占，钱包 2000→1993，安装费 50 文结算不变，未发起团队执行。
- **证据**：控制器 `576afa12`，Node 入口 SHA-256 `553bb40d8231ba6be07034803b99968c074415fd0b506e0665a3ef8f779df18a`。`cyf-team22-1231-114-api`，API `ac8bd5ec0a4392be8278afeab693a458726a4c3e` / tree `725fa71650d09d8b71692aed206c720170781a02`，19 类 209 通过，失败、错误、跳过 0。已核锁、分层、fresh JAR、4 个非特权子进程正常退出及 ES 停止。普通单 XML、Node XML、JAR、包、构建证据 SHA-256 依次 `b516b4dc48656ca0f33cd5b72d7d9c76c2e2d869b9cb77a76d23a2dcd479c43e`、`47476c1b72107ccc90bf3e4bb0104d6f85fc258e1cafd012726d25c0a85b890c`、`40a921968b78c112b93f2f8e5aa02042d1bf907dc9560a23d077f60afaf21bdb`、`8ed5f9406d506f69e334848c15a45056787f51ffc31168b324e628bac14777f5`、`9a1610e7d335b027c655f27a929b7e8beab14817aa898265291eabb6abe5b514`。
- **边界**：账号、人设、岗位、套接字、离线引擎标识和模型路由、向量与批准基准受控；配置测量不是实际模型消耗或商业价格。不是原包浏览器、网络 WS 握手或多 Agent 履约。不能据此归因 213 批全部缺口。92 批沙箱、213 批原包正例、28 项与同版 FULL 保留。

## T22-JOIN · 2027-01-01 · 非特权 Node 安装到同一普通新单签约

- **109 批**：`51531dc67` 提取共用 Node 测试桥，移除新单手工安装结果与目录。唯一失败为 Chat 升级用例预期一次收费、实际两次，XML SHA-256 `5b13575466c4412df0d09460c446f807a42d799f72542015f7eef86adbc5a424`。按技能管理契约 §4.1，`COVERED` 有升级权益但不是 `COVERED_NO_FEE`。110 批逐笔核安装 50 文、升级 20 文，两次预占、两次结算，启停不改变付款，旧任务仍固定旧包。仅改专属测试及编译输入，不改收费规则。
- **110 批**：`indexedOrdinaryManagedInstallToSignedQuote`（13.908 秒），实际调度原始命令经 JSONL 送入 `SkillInstallManager`，下载替身仅提供 `writePackage` 的字节。两阶段 ACK、PREPARED、APPLIED、重复结果同一回执，回传后无待发结果。用 `SkillRegistry` 目录经 `SkillExecutionDeclaration.parse` 登记，核安装号、商品和摘要。独立 MySQL、回环 Redis、空 ES 9.3.0 常驻队列自然索引。同一普通新单“读书会通知核对”、两份 v1、外部两人，安装者有依据，确认范围和测试基准后实算 7 文，服务层同键签约只预占一次，独立安装费 50 文不变。账号、岗位、套接字、向量、成本和基准受控，未启动执行 runner；不代表原包网页、实际网络注册、真实成本或团队验收。92、213、28 项及同版 FULL 保留。
- **证据**：控制器 `6b0cc90e`，Runtime `37593b6`，Node 入口 SHA-256 `fc16273caad69d7f3da690519fa3d390ade9c1d9c77dbf8a8976f11000ee337b`。`cyf-team22-1231-110-api`，API `833db8d9846bccaad474b2e26a64f5d38e25ce84` / tree `4187ff3effcd4c6a53529b56bb3652ea73f7b1d4`。19 类 202 项通过，失败、错误、跳过均 0。已核编排锁、分层、fresh JAR、三次非特权隔离进程正常退出及独占 ES 停止。新单 XML、Chat XML、JAR、包、构建证据 SHA-256 依次 `9632d3dd0ebd7e207be9df4b7a8b23ea0964a258463620e35bd4b4168c62f1de`、`0ab8e4704ff2e9f0812ac0bb483435d80523bdd18b0e58ace4e70dc718d940ab`、`fc0443818a1e21034924705c25efac5618315adbdcb94c29378fbff9b0734f6c`、`ee84412ecc727d8acdcfed41a2d838572fa8923381627da1d0a83c910b8ff66b`、`c76a57da11722079c73da1f3a0f5746410fbde6972988a0dc853cf25a39caa82`。

## T22-JOIN · 2027-01-01 · 同一安装由常驻队列自然索引

- **108 批**：只改测试。`indexedOrdinaryManagedInstallToSignedQuote`（11.464 秒）在 107 批基础上移除直接索引修复及强制刷新。独立 MySQL、密码保护的回环 Redis 与空 ES 9.3.0；后台调度从本节点目录发现用途，等词法证据可见后推荐，确认范围后等向量可见。始终仅一份技能文档，离线技能编码一次，安装者两次排名第一。复验无基准兜底、有基准 7 文和同键签约仅一次预占，提供者已结算的 50 文安装费不变。`HostingRentOwnerResolver` 用运行认证同一份合成账号快照和用户目录解析主体；专项另验错登录名与另一持有人分别被拒、同一分区本人可写、无合格团队仍可单人签约。
- **证据**：控制器 `d3f8b34a`，Runtime `37593b6`，`cyf-team22-1231-108-api`，API `42c301f2a0dbe38a19d1a0a27391972d9d3fb9aa` / tree `1f02eb7691404d1a31a84652565277519e1db8e0`。17 类 199 项通过，失败、错误、跳过 0；核编排锁、分层、fresh JAR 与报告摘要，已核停独占 ES。新单 XML、JAR、包、构建证据 SHA-256 依次 `7deeb621b7e50b61d78f07e586dd2d75b63e60e0bd60476e5ac10469de30e042`、`8283fda2d5873de316644da65a03c056b073fa4e3b2ce8c41d0c8b96c51eaf22`、`2140e01cccf5b26bf59bb5ad3aabbd6eebf6fc81bf9ed2ccbc48efe00e6b81b1`、`b5090a240d3a43c7412902dd7e0d09c010edf8f87810d89b5effdb17a3dab879`。这不是原包浏览器或实际 Node 验收，测试队列缩短巡检周期，岗位、套接字、执行、向量与定价基准仍为测试输入，不代表实际运营延时或真实价格。

## T22-JOIN · 2027-01-01 · 同一次技能安装到普通新单实算与签约

- **105 批复现**：`2fa1d18f9`，隔离 MySQL，`ordinaryOrderSkillOwnerReadAndLockUseSameIdentity` 在 `t22grey` 读本人技能版本 1 成功，写锁却报该分区无身份。`SkillAgentVersions.requireOwned` 调用了三参 `AgentServiceImpl.requireApiKeyOwnedAgentForUpdate`，回落租户 0，再由 `lockActiveCanonicalAgentIdsInScope` 拒绝。103/104 批使用了 Agent 身份服务替身，不能排除此问题。失败 XML SHA-256 `55c0b99b187c361f45e7df35c02eea5f732409fdde03c9632b7a585b19e787aa`。
- **106 批修复**：技能写锁显式传受信租户、客户端、持有人和 Agent；版本观察按实例分区锁定。旧接口、路由及收费策略不变。实际 AgentService、身份注册、绑定和运行表验证本人读写一致、异主拒绝、仅本分区建版本。另验生命周期、换绑、技能事务和原生报文。API `db63328d95f2c8caaa40eb5ac817c079b80c581e`，tree `1bf8dd32f5f4f7efe5e9bdbee5691ff7695f20b8`，17 类 241 通过。新单 XML、JAR、包、构建证据 SHA-256 依次 `9854836503a3e02ffa747e82132264da1730d14aba6f9a414652c0bf7554fe48`、`1f36892ea0c00188969670e1311faa6e79ecd7776dfc7045de061a3e1213cd78`、`c24de68b0c421ba1b8180610df1fb307bc66de7dce88487ec22ca5367d32aa42`、`c8cd90c8fdcca9e2b39a63a9a69e9d56939eddcc0d7192729f0203056dabccc3`。
- **107 批同单**：`indexedOrdinaryManagedInstallToSignedQuote`（12.201 秒），独立 MySQL、ES 9.3.0。提供者发布带报价规格的文本包并询价安装。调度原始 PREPARE、校验下载字节、PREPARED 后核对 ACTIVATE、APPLIED 重放同回执；目录同步前无可引用用途，随后以同一安装号和包摘要注册目录与计价能力。未写库补技能安装、授权或结果。另一用户经签名 HTTP 新建“读书会通知核对”附两份 v1；两名外部候选，仅安装者有依据，词法降级到混合推荐。确认范围但无基准仍兜底；发布测试基准后该人 `GROUP_MEAN` 7 文，另一人能力不符。服务层同键确认两次同授权，仅一笔 7 文预占，发单钱包 2000→1993；提供者安装费 50 文仅一次，技能托管资金行未变化。
- **107 批证据**：API `638ce3af7538ebc3eb0703d42131918a38b03f24`，tree `ba2a6478326424397b19407e4c8fe9bfb829436e`，17 类 197 通过，已核停独占 ES。新单 XML、JAR、包、构建证据 SHA-256 依次 `c418e04323842424a6d0f84c85d347263cba25743e283257c674cba4ef988bd5`、`6c93d9db1177d9377acc0c5cd2916b59bc45f4b37950670c471d217ed5e450da`、`06a0da426950baffc581c9cbc8b78af84e75c4edf44124738547a9200d50e9fa`、`e0447a0a30c07b65c621f2e1d6e29cfeefeeab2d8b5a09b998a7a54438b94c70`。
- **边界**：控制器 `74121deb`，Runtime `37593b6`，工作单元 `cyf-team22-1231-106-api`、`cyf-team22-1231-107-api` 均核编排锁、分层、fresh JAR、源码和报告摘要，失败、错误、跳过均 0，不累加。账号与登录映射、发布岗位、套接字、执行端、向量、成本和批准基准为测试输入，107 批直接触发索引修复与刷新。未证明自然索引、原包浏览器、原生执行、真实计量或多 Agent 履约。92、213、28 项复验和同版 FULL 仍未关闭。

## T22-JOIN · 2027-01-01 · 当前分区技能从安装到推荐和计价资格

- **101 批双红**：`ffd980321`，隔离 MySQL，非零配置分区的管理发布和计价选项可见，但安装询价在 `SkillManagementService.enabled` 得到 `SKILL_STATE_UNAVAILABLE`；反向检查旧租户却能通过命令准入。`SkillInstallCommandWriter.allows` 写死原租户，未像调度恢复一样使用进程的租户和客户端策略。XML SHA-256 `b4febe9fe38a95d3afd2e3c5de2353212495b6f54ba92a40eff4a84da753446c`。
- **修复及证据更正**：现行生产端和恢复端复用 `FixedTenantAdmissionPolicy`，仅进程分区可用。旧订单报价、购买和旧命令不扩域，退役购买入口仍为 410。现行下载和结果分别从 `SkillPackageController`、`SkillManagementResultController` 到 `SkillManagementService.writePackage/result`，市场变更经 `ownedChange` 查原授权。早期记录把旧 `SkillInstallResultService` 的字面限制算在当前两个端点上，不能据此判断现行链路。未改交易准入、路由、数据表或支付策略。
- **102 批**：`1e45f8931` 已通过跨分区拒绝，正例在目录未同步时误期望内部记录为空（XML `c47ed75444d51d8abc118ccdd9a42df22ca263c890dcc2d30b31fb276378dff7`）。服务会保留不可用记录，`CapabilityDocuments.purposes` 跳过它。103 批明确断言 `OFFLINE` 且不可用、索引和可引用用途为空，无需改变推荐逻辑。
- **103 批**：API `f8f3a7c10ab7512561ca0b1d629698ba7f0fb03b` / tree `ac47d6fa9b1d667598ddc4db4a0d31dbb782c2fc`，14 类 252 通过（技能事务 87），失败、错误、跳过均 0。`configuredPartition*` 验证发布、规格选项、两轮命令调度、下载字节、重复结果同回执、一个技能订单及测试钱包金额；确认目录后外部用途与索引一致、可读计价能力，停用均撤下。错租户、客户端大小写不符及旧订单调用均被拒，业务快照不变。事务 XML、JAR、包、构建证据 SHA-256 依次 `24bb44568b07a3a210f6c9a0b081c8a1f5f1c2672de4208fc35232eba2f0d81c`、`d0bc98b80c6ac50209b029435ca0f7b984bab17e8f628a028e06ceb722c4ccf3`、`6a0cb80886cefd21a16364fee3f525741a21a74cfed65c732872427d42f31935`、`d11bc8d322673cbfd9820f27be05ac9f6f2801e49246f98fc29a7d833ef91841`。
- **104 批**：API `a229ca6016071403a23115f1bc71b0ddfd649285` / tree `896551977215bfd8adadda615a0fc3eba2cd527d`，14 类 134 通过，失败、错误、跳过均 0。`configuredPartitionPublishesAfterNativeHttpAndLiveCatalog` 以 MockMvc 和合成身份提交询价及变更，注册不声明旧命令类型。实际 WS 处理器发送两阶段管理信封，逐条比对命令；HTTP 下载字节一致，HTTP 结果重放同回执。未同步时 `VERIFYING` 无索引，注册精确目录后 `SUCCEEDED`、外部候选有可用用途和计价资格，断开后不可索引。`grey`、`minimal-grey` 解析各自包根，普通单及报价开关四种组合均不开放技能目录、安装、下载或结果路由。会话 XML、路由 XML、JAR、包、构建证据 SHA-256 依次 `a7a738050194491a62cc0221e4779f3dec79aede632298ed4058d4e30373e66b`、`1bf1c2150418bfe9dca75729b7857efe7d3c21f36f6bdc81206ce6b49f85ea56`、`98bb85a74998f449e20c44a603a1a10f9836fc865a6e379c5aa9ec2447a0d402`、`52ff45276e003af97e77c2e4cf97c44fcdae60b358463499be6f27798973fe9f`、`cc74b013990128c1fce812ecb051eeb6f1ddd7fec2b4fbd042117533f61df8fc`。
- **边界**：两批控制器 `4b66da15`、Runtime 固定 `37593b6`，工作单元 `cyf-team22-1231-103-api`、`cyf-team22-1231-104-api`，均核分层、编排锁、fresh JAR 和报告摘要。计数重叠不相加。应用服务、SQL 与 104 批 Java 目录真实，发布岗位权限、身份、套接字及 Runtime 对端为测试输入，未启动真实 Node 或共享站。两批另验 `ordinaryOrderNoTeamRouteStillAllowsExplicitSingleAfterPeerOptOut` 的 7 文实算和一次预占，**不是上面这次安装形成的报价**。尚未验证原包同单、真实沙箱组队或 FULL，92、213 及 28 项复验保留。

## T22-JOIN · 2027-01-01 · 团队探测与执行端容量不足

- **复现**：`t22r111`（Runtime `093b5bb`）两项新增测试均失败。创建空输入目录发生在握手错误处理之前，模拟 `ENOSPC` 时未发送团队撤回 GET；写入领取标记后建目录报 `EDQUOT` 时，仍保留原就绪缓存和下一次发现时间 120000，未立即请求重新发现。测试日志 SHA-256 `6297841a2c5533783c7fd3711fa2a222ce7b8a04255369532a699d716c2119a5`。
- **修复与边界**：探测目录容量不足进入未就绪路径，普通发现照常、团队 GET 不带模板、忽略过时命令，存储不安全仍拒绝。团队执行遇空间或配额不足，唤醒重新发现并在同会话缓存未就绪 120 秒；较早启动的空载握手不能覆盖新故障。原命令仍保留领取标记，回执查原不触发发现，重新就绪不再领取同一执行。这里是本地容量异常注入和内存 HTTP；未真的填满磁盘。撤回要等服务端收到请求，未验断网时效或真实非特权环境履约。
- **核验**：`t22r112`，控制器 `c0e9f448`，Runtime `37593b6d83030bb0deb51c253e283a75a5b2b22c` / tree `159793d2b222b00b6791473f9fb8447c646e2b4e`，版本 1.3.156。36 文件，947 项中 937 通过、10 跳过、失败及取消均 0。相对 `t22r110` 原用例均在，新增探测、领取后失效和并发握手三项通过。已核依赖锁、回传包及其中 `team-node.mjs`、Runtime 版本文件与源码字节一致；包、清单、测试日志 SHA-256 `10e12e2862700c0cd4d24658e36b7af9ddf090783d18d82b6b1273c23e9f5af6`、`a84c84169b70f22da2f6a3d54ea0bfff26a3d2bd0a14337698f75d2b2b592342`、`8d6c137cb472ab9db8c99f05fa128ddc2df34d9baac3f4f830f5148d9b3a1884`。未安装，不能替代 92 批、213 批及同版 FULL。

## T22-JOIN · 2027-01-01 · 同一提供者重新绑定后仍可撤销当前岗位

- **复现**：98 批测试代码 Jackson 类型引用错误，未执行；修正测试引用后，99 批 API `173b10525` 在隔离 MySQL 复现两处 `TEAM_NOT_FOUND`。同人同号复邀、新绑定已重新同意，目录回退到旧绑定后本人看不到撤销项。普通新单回环 HTTP 有真实身份查询、两个外部账号及两份资料，目录中的绑定不符时，本人的列表也返回 404。两份失败 XML SHA-256（供给、HTTP）`1ee04dcede18136cc36942294ff61c89af3dbe1890afa7b6d507eee026c5f868`、`ac29461b8e85ecb26fbf55bc8ea236d18ff6ab15d3db625f55e1545f1a66615d`。
- **原因与修复**：原列表仅在空目录时读当前绑定，有目录时信任首条配置的绑定再查身份，导致过期配置阻断整页。100 批改为在既有身份锁下向身份服务查询有效绑定，按绑定筛选已校验条款。仅从当前绑定的最新同意附加撤销入口。未放宽名单、条款读写、历史回执、供给声明或执行路由。
- **实测**：`ordinaryOrderStaleSupplyBindingHidesOnlyObsoleteTerms`：本人空列表 200、错绑单条读写及他人读列表 404，另一人条款正常，配置恢复后原内容一致，无报价供给、授权、运行及预占。`staleCatalogueAfterReinvitationCannotHideWithdrawalOrRevivePriorConsent`：身份与发布为替身，旧回执、重放、撤销、同意均不可借用，当前同意仍可查原；仅撤销项按摘要、版本提交并重放只追加一次，版本 1→2→3。另测同人复邀历史读权。三者不等于同一实例已真实换绑履约。
- **构建**：`cyf-team22-1231-100-api`，控制器 `715d77bb`，API `cb68ab533974a6d9dc28790ed7838729cc960369` / tree `2bc1a86206049afe394ea86780ce4f2eb1d867d1`，31 类 488 项，0 失败、错误、跳过（含 93 批全部 483 项及两项关键词回归、上述三项）。两次托管夹具均非特权正常退出，独立经济库已停。核对分层、依赖、fresh JAR、制品及回传 XML。供给、HTTP、JAR、包、构建证据 SHA-256 依次 `cc2ec2185d2e3dba19213cf0842c2a29a622429533e7a3600127bdd5c15159c3`、`37600d048b2c5b3088e3162ef6acb5bb9e07a1cd4e4ca34d8379a94ea59fcfc2`、`1c9e3a95cfcecc0a2b4e17fe1ce7d93f2a88aea42224d294245fa0f9c9910b10`、`6dac8ce1c2b83d7c1ea09f4e59ad35c6e5856a222d2b0d2961bacdfae3f0d175`、`16f42c9fb88a6b6b9139b2acff3ef82c58e1327556472fac159d406344e85ddc`。未安装，不关闭 92、213 批阻断及同版 FULL。

## T22-JOIN · 2027-01-01 · 关键词误引系统标签、报价对照与推荐性能

- **94 批复现**（API `e07cef59b`）：独立 MySQL、回环 HTTP、空 ES 9.3.0，两个外部候选中一人有公开测试技能“通知核对”，说明包含“变更事项”。同一普通新单使用两份资料，先后以“读书会通知核对”“整理事项”命中；改成“翻译菜单”后，仍有 1 人被标为有依据，预期 0。仅词法路径排除了向量影响。`TeamDeliveryCanaryTest` XML SHA-256 `34768eb6ba64531bb4738ee0f193630e9d7d26aefa2380e997b8619597233322`。
- **原因与修复**：关键词查询原样使用带“事项:”等字段名的编码文本。API `38d53442bc7c7bc3b25d1988ee98f242b1017fab` / tree `d15a783aa839d4308c7c0dffb15f92e06f585ce9` 在组装时只复制截断后仍存在的内容值，保留用户原词，字段名、角色和 MIME 只留在原特征文本；不按任务或技能定制过滤。排名版本改为 `candidate-rrf-k60-v2`，不改融合算法、报价与权限。95 批原用例现为 0 人误命中，两名候选仍在、两种真命中仍有依据，未编码、未授权或预占。另核 Unicode、截断在字段名中间、用户自写同名词、原模板摘要与报价共享缓存。
- **96 批**另起空索引，普通单从词法到混合推荐，显式确认范围后无基准为兜底；发布测试基准后匹配者 7 文 `GROUP_MEAN`，另一人不匹配。停用后无新范围价，旧价可查不可首次签，未预占。这里的安装、基准和向量均是隔离夹具，未走生产安装或真实付费模型。
- **Web 95 批** `6bad5a1e64afb9535bd043df0f329523f5b1db17`：只改共享夹具与组件测试。与 API 控制器信封 SHA-256 `4c494f8c426685fc21d280c1d8ca792659223a8e8d1a4cb858e584a478c6314d` 一致。组件在此基础上构造双外部、仅词法降级：两人有价，仅乙有依据时默认乙；刷新后均无依据则取消默认、保留两份报价和手选，点甲未派单。830 项通过，失败、跳过、待执行均 0；核对回环配置和 636 文件。报告、清单、包 SHA-256 `86cc5402b221eb5c1b0d170ff729f5ed5d447a9123873a4b0ce8c0f66b0453b2`、`a4d100997b2c9eef45fde18eb509f520dd10175257ba01d631f76b66aad96c5c`、`27562943bd9acd708d2e1ba0609a5471847ce36164462d9536dff5363374d84a`。未改界面或运行逻辑，未复验浏览器。

**97 批签名 HTTP 推荐**：真实候选权限读取、MySQL 和 ES，合成账户、安装和本地固定向量。每格按并发 1 / 5 / 10 列出 P95 毫秒，每组 30 次，冷热各 180 次，均无错误或降级。冷组逐请求不同事项与正文；热组复用已有编码。各组在本次隔离条件下低于 500 / 3000 毫秒目标，不包含真实模型、外网或报价。108 候选、10 并发热组，首次与复核候选读取分别为 150.883、118.081 毫秒，排序 0.189 毫秒（各阶段 P95，不相加）。不可删除权限复核换速度。

| 候选 | 热 | 不同事项冷请求 |
|---|---|---|
| 1 | 78.991 / 194.959 / 161.542 | 47.670 / 92.289 / 143.054 |
| 108 | 142.498 / 226.248 / 358.896 | 106.232 / 186.658 / 347.170 |

**构建与范围**：控制器 `d1d71a0d`，`cyf-team22-1231-95-api`、`96-api`、`97-api` 同源码各用单独空集群，已核停。每批均为 17 类 197 项通过，0 失败、错误或跳过，大量重叠不累加。各核分层、依赖、fresh JAR、包和回传报告；制品留 worker，未安装。各批 SHA-256 如下：

| 批 | 专项 XML | JAR | 包 | 构建证据 |
|---|---|---|---|---|
| 95 | `761ea1916fbfc67c3cc24feee6321d31802ea44ff23fcf4f085bb4c9f10cb4df` | `acb7e94b602debe95aebff97f631b9e8498dba54fa03326a3389c3eb7b9c65c1` | `97db2b5d47b24883347c7a331870c814fa7ca79cd1c5acbbbf2c017ec58013c5` | `c14a768dfb1644ea292d08775f09cbd3235db24147f4aa2555367d7638bf0187` |
| 96 | `ff9035844740f7c5ac081640d6d60239a11b524156e4458c83a5d47d33e5ada8` | `390bd54d14737a04b3cf4165eb93ea7d2f737d3496007742372fe73606965eea` | `090efae059fa17415b2191b2b9cccfcf4ce55ea0aac0a17d85dedda622f4b333` | `30163211ab96147ea2efce6630f16a6dbdab6c1d1203ad7d3cbbb091a628ef99` |
| 97 | `d45eaf9d9dbbcdf6587933f7e50ba01684376cb15453dd54b5ecf6a8aea5c74b` | `c31d388f9c212792b7914099266a8d61151349645fb88ab151ac048204ee4883` | `bd3f250d1d24b55433354db232a6349c52595eb929d01e4669962113abba68ce` | `187dfefedefc49d1adc2ad42511f17b7808809ea4dff1b442d28b485180c684a` |

**未关闭**：不将一次词法纠错视为真实推荐准确率、浏览器实算、团队履约或全量回归。213 批缺公开供给，92 批非特权隔离未就绪，仍须复验。

## T22-JOIN · 2027-01-01 · 四外部用户中一人停接，无合格团队时单人报价仍独立可签

- **93 批独立专项，不替代 92 批**。`ordinaryOrderNoTeamRouteStillAllowsExplicitSingleAfterPeerOptOut` 从普通 HTTP 新单、两份资料和范围确认开始。A 本人关闭接单，重新读取名单只剩 B、C、D。新批次中 B 的单人实算仍为 7 文（`GROUP_MEAN`，报价编号已换），C、D 单人均不覆盖范围，不能报价。未声明团队执行能力，B 尝试确认团队供给被拒 409；推荐团队无可用方案、无报价。此时无签约、团队供给记录、预占或交易。
- **只有用户明确选择 B 之后**，服务事务签约与同键重放回同一授权，测试钱包 2000→1993 文，7 文一次预占、一笔交易、无团队运行。独立 MySQL，技能、基准、会话及账户为集成夹具；不表示原包浏览器实算、单人已交付、团队候补履约或真实分账通过。92 批正例保持阻断。
- **证据**：`cyf-team22-1231-93-api`，控制器 `487067ee`，API `611691fb348ccd2aa6219c17dd16903fc9df7264` / tree `1c8733651ac9cdbec91f027de286dbc900639a6c`，Runtime `770026ab`。31 类 483 项通过（含 91 批全部 482 项），失败、错误、跳过均 0。分层、依赖校验、fresh JAR、打包及证据回传约 379 秒，包留 worker；91、93 批超过热目标，耗时主要在两个账务 MySQL 套件（本批各约 116、120 秒，非请求耗时）。普通新单 XML、账务 XML、JAR、包、构建证据 SHA-256：`93b19110d0641d5f7a7e3a4b49dfb7c22e1dbb4017565b3c4cb52aed24f8dcaf`、`4eba7597f7db2a8c82f1ff35b0f724f267bb8246f4fef60e4e88130d73249b16`、`7d04a87cf8d3a64a066a16d331c6fc1ed6c565ba9b9784fb28afc7a489800fab`、`99290717990872612a8164220d8763d6ed9d763a27d38ac1b7af6f891022b0a7`、`e73c99629907e1badf6d47473b04326c11bcb48426a31c4571393cf8509255c5`。

## T22-JOIN · 2027-01-01 · 四外部用户改选团队，非特权执行前置未通过

- **92 批失败**：新增 `ordinaryOrderOptOutRecommendsAnotherProviderAndPaysOnlySignedTeam`。目标是 A 停接后旧方案失效，用户主动重新推荐并确认 B、D，执行、裁决、交付、验收后仅 B、D 与平台获 96、57、7 文。四人用两对独立会话，第二对把变更读者 D 放在执行夹具的第一位，不改变线上排序或角色。此为签约前重新选择，不是签后自动替补。
- **实际**：`TeamDeliveryCanaryTest` 14 项中，1 项不依赖团队声明通过，13 项在首轮模板声明处失败，包括新用例、五种归属、退改及取消；未到新方案签约或分账。非特权临时账号只连接本批隔离回环，13 次子进程均退出 1。按同版 `team-node.mjs` 与 `team-node-synthetic.py` 摘要和相同沙箱参数另验空输入握手，非特权进程创建命名空间被拒，未就绪，验证单元已停。未关闭宿主保护、伪报模板或改为 root 执行。须在允许非特权隔离的获准环境重跑本批全部用例，不能引用旧批结果代替。
- **证据**：`cyf-team22-1231-92-api`，控制器 `487067ee`，API `1d074643d859af8b9072a5391b1689fccb9dafb3` / tree `2ac81a3584f913a5df8e04cfdca587a32225b94a`，Runtime `770026ab`。团队 XML、非特权运行入口、退出记录、空输入握手记录 SHA-256：`203bcc15b5d0cf4438a6bdd0311b23ccdcae5ef9a9eb6eb8360af960e029dc03`、`333bfc1ad41fde58a2eaf6c711ac719501fe06dd8b2d6251a7d56178966123dd`、`cdc564acd9b71c9be3742651ebcaf5f5c5747c5bb24830b8624e62e60e5d845a`、`1432278fb9e14e4c4800c8627fdba324870cdbe0f2ec1319e2fb97eab6209651`。

## T22-JOIN · 2027-01-01 · 普通报价确认时外部提供者仍在停接

- **90 批复现**（API `cc9eb9498`）：首签时外部接单开关关闭，预期 `409 TASK_QUOTE_UNAVAILABLE`，实得 `409 AGENT_GRANT_CONFLICT`。授权锁已拒绝写入，但普通冲突不能指示页面撤下旧报价；另一个锁冲突对照保持原码。账务 XML SHA-256 `a51223ff1461d8e4b48e91b4cfcf8de5cf4348dcae950478cefaa516ced99348`。
- **91 批修正**：外部身份锁中无当前接单许可时用有类型的拒绝，保留原服务冲突语义。仅普通点将确认的写入阶段映射为现有拒价信封。真实回环 HTTP、独立 MySQL、身份与开关端口替身：拒价响应与 Web 83 批同一夹具，原键查回 404，没有预占或授权。其他冲突不撤价；租期、换绑及成交后查原重放回归通过。另一普通新单用本人 HTTP 开关、实际授权锁和测试钱包核对 7 文报价：停接时拒绝、重开仍拒旧价，用户新取价并确认后只预占一次，签后停接可重放。不增加请求字段，未复验浏览器页面。
- **证据**：`cyf-team22-1231-91-api`，控制器 `487067ee`，API `21340fdf89d0eab1dd44653dbf16d3adc9048812` / tree `52a6c2d9d1bfb97035e349109f794ea36d5445b9`，Runtime `770026ab`。31 类 482 项通过（含 89 批全部 480 项），失败、错误、跳过均 0；含分层、依赖、fresh JAR、打包及证据回传约 408 秒。账务 XML、普通新单 XML、JAR、包及构建证据 SHA-256：`e8d5793a2362dd459e9910788649e4e48c5dd469290e28a1e3837a257a384305`、`b44aff28a7cbe2650d2e7f93fea7522ecf9fea8f14c205c5704b36d462011e9f`、`bc89a81031218af5c0cb6a3910507377fe89c7ca0f1405e58e043c46980c4b4e`、`48ee3018e4a8bda3d0791e37405ffff0021e0f2e09848c4ea2403560d3aae097`、`63d77863d2fe9bad8cafc683d43ef62029e62dae2f908e3330a6d80837265bca`。

## T22-JOIN · 2027-01-01 · 第三人同单跨托管交接，重取同价只授权新执行身份

- **89 批只扩展测试**。独立 MySQL，实际托管生命周期与非特权 Runtime，第三人以“核对活动通知”建立一个无附件的需求快照，原持有人接单后取得 `FIXED_FALLBACK` 1 文。收回托管、清理原私有会话、另一人复邀同号、绑定与安装均变化。新持有人自行开启接单，版本同为 1。原报价按键仍可查，首次确认拒绝 `TASK_QUOTE_UNAVAILABLE`；发单人钱包仍 100 文，事项收费、执行授权、工作项、引导和事件均无记录。
- **同单新价**：主动重取后报价编号已变，同为 1 文，确认和同键重放取得同一授权；授权记录为新持有人及新绑定、原发单人和同一 Agent。测试钱包 100→99 文，新报价对应一笔 HELD、一项引导，计入两笔租金后全账分录和为零。托管及自托管解除对照分别 20.194、5.338 秒，两个 Runtime 正常退出。报价和委派走业务服务；无附件、议事就绪、基准准入、账号目录等使用测试替身。不是原包浏览器、实际技能定价、团队换绑、工作领取、交付验收或收款分账。
- **证据**：`cyf-team22-1231-89-api`，控制器 `20f86134`，API `2772e4b75c94527631f7d069025e5338c82f1e2f` / tree `4570691365dd6c6bbd212e9a918d432040afa41e`，Runtime `770026ab`。31 类 480 项通过，按类和用例名与 88 批一致，失败、错误、跳过均 0。分层、依赖校验、fresh JAR、打包及证据回传约 370 秒，包留 worker。托管 XML、JAR、包及构建证据 SHA-256：`a70238efa07220c220e8d78bdc0d4bda89d71405a13438770c3877b630a3e58a`、`6dfbf3e2a77ddea759acde1f456b43469011e74096b8f3895516e543fbf354d6`、`36e67f82f1c4dba478aa5167d65979d61596a03c7b80f86589e62c43359e5b40`、`abf85154b366ae6fe4e7693ca7a7e7555010062fdac6a23dfa1b96fbd8326cc1`。

## T22-JOIN · 2027-01-01 · 单人首签不能沿用另一执行关系的报价

- **87 批复现**：API `c3bdf44f4`，同持有人、同号、同价，仅身份端口将绑定从 1 切换为 2。首签 HTTP 期望 409 实得 200；成交后再换绑及两个租期对照通过。账务 XML SHA-256 `bc4a3417e12c077567edfdade18b948d2362b7ebcedefb8a62ed2c827db4cf31`。签发时核过执行身份，存价只绑定需求版本与摘要、输入、Agent 号和推荐号，无法区分另一执行关系。
- **88 批修正**：由已复核的报价目标生成内部执行身份摘要（持有人、绑定、外部接单授权修订），普通价和工具价共用；首签按锁定身份比对，不加客户端字段、不重算价格。HTTP 旧价现为 `409 TASK_QUOTE_UNAVAILABLE`，原键查询 404，钱包仍 100 文，授权、预占、分录、工作项及引导均为零。先成交再换绑可查回及重放同一回执，仅一次 50 文预占。隔离账务分别只换持有人、绑定或接单修订，均拒绝；范围价历史五项快照可查原及退款，不能以缺失证明重新签发或预占。禁止新旧签约逻辑混跑或回写旧数据。
- **普通新单**：两名外部提供者，真实回环 HTTP 建单、范围确认、询价及本人关开接单，服务事务确认。第一人能力不匹配，第二人先签发 7 文；停接再开旧键查原不变、首签拒绝且无扣款或授权。主动新询价同为 7 文，签约后再停接仍可重放，测试钱包 2000→1993 文，仅一笔交易。仅撤计价依据但仍有覆盖的对照仍兑现原价。技能安装和基准由集成夹具提供，不是原包实际安装；托管换绑与上述订单分开。未验原包同单实际换绑、浏览器实算、原生执行、受信计量或同版 FULL。
- **证据**：`cyf-team22-1231-88-api`，控制器 `1fd70e55`，API `6294c787513d1a380280703f9530753f2d2d19e8` / tree `1bc2a1583e54c9425b6bf53dada4514e170637d7`，Runtime `770026ab`。独立 MySQL，31 类 480 项通过，含 86 批全部 359 项，零失败、错误、跳过；含分层、依赖校验、fresh JAR、打包及证据回传约 399 秒，包留 worker。HTTP 账务、普通新单、Economy 账务 XML、JAR、包及构建证据 SHA-256：`29f68d3014d3b452ff65e5794ba63cc96cc6aefd739141631eb3ff8c62dc7372`、`6feaedf392a9d2ea30bf9402a616fbdd934fe1f3d7edf840cd3140ea537cde14`、`7abd5bef6d0d130002a240bafa079c34c721226f0519165087037e2be7f575a5`、`a693fffb5f0cfc52654d458977d8bc0f5d57226393e1aa4cc4a32d5a26b3d693`、`6406ca8f0c547c258413369cec814e704fd06cbe00a4125ec52fa8485c47fb00`、`1633d58d11b1efdf0c173058070eb7a219425149cec32b24f99dcec9bc587dd6`。

## T22-JOIN · 2027-01-01 · 报价金额与公开名单相同也不能复用换绑前的团队预览

- **86 批**：独立 MySQL 团队核心套件。手选后原持有人取得新绑定，推荐后换另一持有人和新绑定。两例均保留同一 Agent 号、角色、策略版本、能力版本、路由、标价和可用性；保持旧价可用以排除因无价拒绝的假阳性。原预览查原、同键重放和首次确认均为 `PLAN_STALE`，没有授予执行权、工作项或预占调用。发布新预览后名单相同、总价仍 160 文、计划摘要已变；确认及同键重放返回同一结果，冻结新执行身份、三个工作项，仅一次模拟预占。耗时 1.043、1.105 秒。
- **边界**：真实候选筛选、计划、事务、回执及签约代码，身份、路由与账务端口为测试替身。另两例实际托管交接重跑通过，非同一订单，不替代原包同单换绑、单人已签发报价的首次确认、真实收款人或浏览器供给验证。
- **证据**：`cyf-team22-1231-86-api`，控制器 `6e45cefb`，API `d60db8d3d986f69e6ee3f27fd1b676d843cd4dc0` / tree `2a234a27d552d1793095dd816ca8c0213909878e`，Runtime `770026ab`。27 类 359 项通过，含 85 批 310 项，失败、错误和跳过均为 0。约 217 秒含分层、依赖校验、fresh JAR、打包及证据回传，包留 worker。团队核心 XML、托管 XML、JAR、包及构建证据 SHA-256：`b9bd88bda9c88f84ef518dbe108d9ed407745049072e0ab22a70f6cecb8dfc58`、`975dbc60224819b33661490626515cc517d0ae122ac4b43e63b9511095e27bbe`、`6b10344178632ecf3f5e8b701848da1f4966c644a3ba40872860d0d58fae4beb`、`eb89ecd85311af9c8b6f2e23b484080b0d9852b0ca6443bd9a186a8f0099a8cc`、`c563e4dbb3799ff90c25d029d79314f13773c68d15c1f15fd2f464f40f54fb4d`。

## T22-JOIN · 2027-01-01 · 同号 Agent 换持有人后，接单开关不继承

- **现象与原因**：84 批两个 Runtime 都已就绪，托管清理遇到 `EACCES`，两例子进程退出码均为 1（托管 XML SHA-256 `c30481142859f05d7330ff8502ac269000226a49aac4145ed9d6c81ac85619d3`）。Java 在另一账号的工作目录中建了技能与会话文件，非特权 Runtime 无法完整清理。仅调整测试：首次就绪由 Runtime 独占创建，重复观察及复邀不重建；Java 在移交前核对归属与内容。保持独立回环网络、非 root Runtime 及目录权限，不改线上交接、计费和准入逻辑。
- **85 批**：独立 MySQL、非零分区，Java 与 Runtime 通过本地套接字走托管流程。第三方发单，原持有人本人开启接单，收回时租期立即拒绝新工作；关闭后候选、推荐、报价目标均为空，首签锁定拒绝。另一账号复邀同一 Agent，安装及绑定变更，未开启仍排除，旧账号无权操作；新账号明确开启后才返回新身份，重放旧交接未解除新关系。旧安装吊销，原私有会话清除，公开文件保留；两笔测试租金入账，分录和为零。自托管离线解除保留本地文件，排除旧实例。两例耗时 18.987、4.001 秒，两个 Runtime 均正常退出。
- **固定输入与证据**：控制器 `43c40c86`，API `c9ee26601e375adf6433411943be237361694107` / tree `430a008ff4d7f048d9f0ef4a9c212a37c29c5954`，Runtime `770026ab613b565ee6392bb7807290a48631c66a` / tree `0540e272dfdb33fd344d238431c48aed3b720b70`。`cyf-team22-1231-85-api` 23 类 310 项通过，零失败、错误、跳过，含分层、依赖校验、fresh JAR、打包及证据回传约 164 秒，包留 worker。托管 XML、JAR、包、构建证据 SHA-256：`e18408345b03375cafdc0bd5a20ae96675d789be9e0dd2dcb50c5d3d2a46eb60`、`161c44eb24b61ac47f06bb164a47e0db82e6a1b695e0e16a2ecaf8c6a7b78615`、`79ba9305adc40ae94dad9c059fa7a7a01a3ea46678f58d3b3589b42a1ff9b8fb`、`1fb28131fac7636d9a4053074c504b00e118996d79c9f7651bcea782c62d5774`。
- **独立 Runtime**：`t22r110` 约 118 秒，934 通过、10 跳过、0 失败，跳过含原生隔离、实际工具链及跨端恢复；包、清单、测试日志 SHA-256：`e454d99d00f7ba6cb2ba43509268cc15aaa2e3d1589c92a92968e9523a1fb9f0`、`93254fc9b249ae237dd96642fd337810ceafada3eac2e21db7200750bf06456e`、`4ad5e4c94db19db817530d15675f961fd92ef1c15564521d1dc4f9dc0184b65c`。未安装。
- **边界**：账号目录、执行器注册、清理依赖仍含替身；保留的技能文件不是已授权的商品。只验证新单候选、报价目标和锁定准入，不代表旧团队预览与旧报价可安全重放、实际新签约、浏览器实算或完整履约。85 批未复跑 82 批 ES 全套；不跨版累计。

## T22-JOIN · 2027-01-01 · 取价与确认之间失格，区分未签约和回执暂不可读

- **复现**：81 批 API `4d104778e`，独立 MySQL、原有账务 HTTP 夹具、真实租期准入和正式控制器。原价签发后模拟进入 FINISHING，首次 POST 期望 409 实得 503；提交成功但回执读取失败的对照用例通过。账务 XML SHA-256 `390c14657f57c94fd2ab911a795c1b570297e11b110e9072b800f36a347ce3fe`。委派层已拒绝，接口未识别租期异常，页面会保留原意图。仅在写入调用内识别租期明确拒绝，改用现有拒价结果，不把读失败当未受理。
- **82 批复验**：FINISHING 和 ACTIVE 已过期各用独立键，均返回 409、原键 GET 404。钱包仍 100 文，事项 open 版本 0，原价保留，授权、引导、执行项、预占及分录均无新增。对照例先提交、注入一次读取不可用，返回 503 时已预占；到期后查询和同键重放回同一回执，仅一笔 50 文预占。跨节点重放与取消、余额不足、正常验收、独立索引外部候选 7 文实算、团队 160 文受控交付及一次测试分账 96、57、7 通过。身份和资料为原测试替身；租期条件不是实际续租或换绑。
- **API 证据**：worker `cyf-team22-1231-82-api`，控制器 `2b7e2186`，API `b012ea63d85149cbb20dd2ba6dcaf3993f76d34a` / tree `4f535282f652501e71642c38d4ad2466b179b580`，Runtime `67c8fae4`，34 类 472 项通过，包含 80 批 466 项，错误、失败和跳过均 0。含分层、依赖校验、fresh JAR、打包及证据回传约 571 秒，超过热目标，包留 worker，独立 ES 已核停。账务 XML、JAR、包及构建证据 SHA-256：`ac2685eac5e9aaf37fdfc990475fe61f6344ba2decc2af17a7b3ba24c62d0bc1`、`59c04ac437aca3331ff22205c4cb9f93a35345c0ad4a767c87247c4a329cc42e`、`074e70ee60d2296b446f7176bf7fc608122664eef85ace5cb8c6b7fad88920e1`、`b8ed77162ed0c99bca73c1294e4cab264641a580843ec36781265ed0bafa2a2a`。
- **Web 83 批**：`cyf-team22-1231-83-web`，同一控制器，Web `86439eca8a3c154317a77ccbb1ae9bf441722631` / tree `d6d1d6f60b19db303f1a6b6ec1a55a49fea0d2d9`。只改测试。共用 `billing/point-quote-rejected.json` SHA-256 `252b6d0ff2aa7f3156c4098baec281aaa2c99280a59fb1553bca3a3ccd530e3d`。模拟传输，实际请求适配器、确认和报价状态与选人组件逐段核对：乙失格后原批不可确认，仅点击才换键取价；新报价甲可接、乙无价时仍保留乙且不再派单。约 54 秒，829 通过（含 79 批 828 项），无失败、跳过或待执行。核对回环配置及 636 个文件。包、清单和报告 SHA-256：`ba0727aec9adee10fae6c4c5aada47414853273e2f30e4397f852c627afa08b6`、`1992c59d683100b0844b1683666a73a1697dbe35a7ef50453e6eadc11560ada5`、`4cb612ea4c22bb1ca42ee4b99be2164c3010bf157e55b5ca3792efe94b2b3172`。
- **未验**：不改变最小灰度可达范围，不能代替 213 批未通过的浏览器实算。仍缺实际公开技能安装、原生沙箱与受信计量、真实换绑、存量读端兼容及同版 FULL。

## T22-JOIN · 2027-01-01 · 单人新询价分别判断接单资格，不影响同批他人

- **现象与归因**：77 批 `290433d7c`，独立普通新单，外部 B 接单后添加仅用于拒绝的到期租期记录。未确认范围的固定价和已确认范围的组均价两例，新询价仍返回 `AVAILABLE`（团队集成 XML SHA-256 `2335b46c99ebaa512b4d169ac76286e704f9a3e722f9f649847ec27afb7305f3`）。单人首签有租约闸门，批价写入只核授权和计价条件。78 批 `141c4f7dc` 在写入前对拟出价者统一按分区批读，返回无价并保留同批其他人；两例结果正确后查询计数均为 0，观测器只在四人竞争用例安装，XML `1b5e644c4f54a08b1b7e71af669799982b80d7fa32ec71a38e36f119f7cb797e`。80 批仅将同一观测器接到普通新单，未放宽 SQL 断言。
- **复验**：双人固定与范围两例 7.663、7.631 秒，原 1、7 文回执可查，旧价首次签约均拒绝，测试钱包 2000 文不变；新批次 B 无金额、报价号及估价摘要，A 仍分别为 1 文、能力不匹配。每次新询价一次租期查询，同键不重复查租约；单测验证四人中有两人临时失格，一人能力不符，只写入可接单者 C 的 7 文报价。两例团队到期、并发批价、定时委托事务及 70 批独立索引同单用例通过。后者 19.418 秒，含外部接单变化、7 文实算、新团队 160 文，受控交付验收和一次测试分账 96、57、7。
- **API**：指定 worker `cyf-team22-1231-80-api`，控制器 `58018cdc`，API `0fa8038961ae9e9b85e406e34892e30d828334f8` / tree `ff1da2c50d8cf9896d74ad2eb5cc6c564e0bd3d5`，Runtime `67c8fae4`。分层、依赖、fresh JAR、打包与证据回传约 489 秒，超过 300 秒热目标，包留 worker。独立 ES 已核停。34 类 466 通过（按类与用例覆盖 70 批 421 项，不是 76 批全套），失败、错误、跳过均 0。JAR、包、构建证据、团队集成 XML SHA-256：`a3693cd8586f8f54735c8201b3abf4b6f7353c582ecd5a691edda41f9257c843`、`ecd167a3292ab2fda632650cb8c31c8ed739764756326ef35b05b3a8e4ba8395`、`9516d8a24e6e7b0eac11d01459afcfc502fd56baafe0409778e2ed2f754ad83c`、`0d6b014f428881bee83d1c04ab2f1e5196fe0aebf1200d8deb798d193c7565c1`。
- **Web 与契约**：指定 worker `cyf-team22-1231-79-web`，控制器同上，Web `0618ff9c9e687a8e2c379f1137584951a8686812` / tree `d2e5e539d53d22ab60fff0d368d25ed41c7bf59f`，仅测试及样例。API Controller 与 Web 共同信封 SHA-256 `3fdf0f3088f5a4d55a278d6e8827ed6644db466d87d2ab955cd8d158cc30b8c0`。使用实际 HTTP 适配器、预算状态及组件，模拟传输；有依据的甲暂时无价，乙可按 7 文承办，默认乙；手选甲保持甲、禁用确认且可主动重取价，未派单。约 54 秒 828 通过，无失败、待执行或跳过，回环配置及 636 文件核验。包、清单、报告 SHA-256：`69edb94392569de685951a2941ae90a48b0206633897d061031e19e6a30e27e9`、`d364716c6de62d5ef5c185d5e6c35347b4657fd374fbb578b5fc85b9964cf640`、`bc8865af6e4651a29b5e54324969637f507044acc523b691e3989ca5d30681e5`。
- **未验**：真实租赁续费/换绑、旧批次读端升级和回退、原包技能供给、同版浏览器履约、受信计量及 FULL。不能用测试安装、离线索引或组件结果替代 213 批的原包缺口。新增无价枚举必须先升级所有读端和回退版本，否则不能开放共享写入。

## T22-JOIN · 2027-01-01 · 团队预览排除托管租期已到的成员

- **现象**：75 批 `d4ce8f826` 从普通新单 HTTP 接单后施加隔离租期到期条件。两名外部好汉中一人到期，旧计划确认已拒绝且未占款，但新手选仍返回可用；四人时自动推荐仍含到期的 A。两例失败，团队 XML SHA-256 `9e198e6e21e7eecad818ccc74f1f20b9a33f7fa4d529725340a5772e9b0e7c2d`。旧预览查原和重放未在该批走到。
- **原因与处理**：接单和签约核对租期，期间的团队预览只看接单等条件，不能发现新近到期。团队候选去重后按租户和客户端批读最新租期，签约与预览共用判定，预览不锁租约，不把到期者送入排序和试价；签约仍锁定复核。130 人分两批的单测及跨租户、跨客户端同号隔离均通过。
- **复验**：76 批独立 MySQL，双人用例 6.928 秒，手选及推荐均不产生新报价，旧预览查原、重放、确认均 409，零预占。四人用例 7.911 秒，查询租期一次，保留 B/C/D，B 与 D 成交 160 文；签后 D 到期仍可读取派发、取消并全退。测试到期条件不代表真实租用、续费或换绑。未验证单人同类路径，未重跑独立索引、浏览器及原生执行。
- **证据**：指定 worker `cyf-team22-1231-76-api`，控制器 `90b3ca7a`，API `4d19bb3a4fa74d252f4720ea2ef9ace9c9badf61` / tree `8564b796c33abb5001a5915dfe4130b26747b64b`，Runtime `67c8fae4`。含分层、依赖、fresh JAR、打包及证据回传约 514 秒，超过 300 秒热目标；包留 worker。32 类 408 通过（含 74 批 400 项），失败、错误、跳过均 0。JAR、包、构建证据、团队集成 XML SHA-256：`9a2cfae9e60a35de18cca934471ebc02a151374b40f574f2ed718ef8a9eb233d`、`f53b79f8ad749765c2d8c713bab7381b4dd637a1a5d69d38c305b56e1046bdc0`、`8bbf93dcd4d1c5a53996d1e8ab0e69615ffa7d402ed0b394366134c735dc3606`、`a6151dd06b16c869e99e9641c1ab42ae97444dad9470989c09b4cee7b7bff5bd`。

## T22-JOIN · 2027-01-01 · 两张普通单反序抢相同成员的首签死锁

- **现象**：72 批 `69b746e4e` 从同一发单人、两份 v1 资料建两张不同的普通单，两个外部提供者各自经 HTTP 接受两个测试岗位。两份 160 文手选预览分别为 B 主 A 协、A 主 B 协。确认时首单拿到第一名成员锁后启动次单，等次单进入取锁才继续；提交及首单回滚两例均遇 MySQL 死锁。团队集成 XML SHA-256 `9be373a5b6f3962469f3d63638587e5e29f687727a3eefa995ab27bde8ecdb4d`。
- **根因与处理**：73 批 `2ed3fa2c3` 仅在独立测试库提取等待表和索引，确认 `agent_persona_binding.PRIMARY` 与 `agent_team_run.PRIMARY` 互等，另例次单提前结束；XML `8bd95ff550799820cb056b937c4a2ddb0ef45abe331fc2a16d2f3d99e0b8158d`。并非岗位改变了成员锁序。两个不同事项对尚不存在的 run 做 `FOR UPDATE`，次单等成员绑定时仍持有间隙锁，首单无法插入 run。74 批撤掉诊断，在共用首签路径以事项根锁保护存在性查询；既有 run 的更新锁、唯一主键、成员锁序及整单事务不变。未增加重放、全局互斥或隔离级别调整。
- **复验**：`ordinaryOrderReverseRolesBothCommitOnce` 6.812 秒，`ordinaryOrderReverseRolesFirstRollbackLeavesSecondIntact` 6.892 秒。服务层并发确认均按 A、B 顺序锁成员，按任务核对主责、两成员、三工作项、执行授权、报价与预占引用，同键查原和重放不再扣款。两单均提交余额 1680；首单标记回滚时无残余成员、工作、授权、运行、确认回执或预占，次单仍正常成交，余额 1840。均从测试钱包 2000 文开始。只对本用例的两个服务端任务号开放隔离测试，未改变灰度配置。未验真实换绑、浏览器并发、原生执行或同版 FULL。
- **版本与证据**：指定 worker `cyf-team22-1231-74-api`，控制器 `38d48b27`，API `4bd11fd3ebff95021aef9cd8d007789907d35a02` / tree `ffdd29e6b5892f2b246a61c249c215e7aff1f36a`，Runtime `67c8fae4`。含分层、依赖、fresh JAR、打包、证据与 XML 回传约 487 秒，高于 300 秒热目标。31 类 400 通过，失败、错误、跳过均 0；按类和用例名覆盖 68 批 398 项，新增上述两项。未选 70 批独立索引套件。JAR、包、构建证据、团队集成 XML SHA-256：`a127d1cbbfe0715e6630f6d70787154805584f5be3b749008a66e3d31470edca`、`3eefc908a344745cd5b38565bab0eeebcd068594a65334eed62cd56bf85186f3`、`30feaf1f58f3556e58311bc023346aefa579ed739833439599ad4131e96f3161`、`d2cc7bd374e04b2973481a982dcd4ca28b7aea1c5c8dda6905a8d73128a91bd4`。

## T22-JOIN · 2027-01-01 · 名单与取价之间退出接单，同单恢复

- 70 批仅加 API 集成回归。`indexedOrdinaryPricedTeam`（14.953 秒）在独立 MySQL、空 ES 9.3.0 上经 HTTP 创建普通新单。两份 v1 资料、外部两人，明确确认范围后任务版 1、需求版 2。使用测试安装、公开用途和三条计价样本，并非原包自然获得的技能。读名单后由有技能者本人关接单：仍有 1 份索引文档，但只余另一人，推荐 `NO_MATCH`、原名单新取价 404。单人旧价可查但此时首签 `CONFLICT`；推荐及手选均 `NOT_ELIGIBLE`。无新增报价、计划、预占或执行。
- 同一人重新接单，不改事项或索引即恢复混合检索。旧单人回执仍可查；换键取得新批次及新报价号，原人 7 文 `GROUP_MEAN`、另一人仍不匹配。旧团队查原、重放和确认在关停及重开后均 409，关停时的不可用预览重放仍不可用。主动生成新计划才按 160 文签约，受控交付验收与重放后仅一次预占和测试分账 96、57、7。不是实际换绑、技能重装、真实计量或原生履约。
- 指定 worker `cyf-team22-1231-70-api`，API `dcacabdcb56d62fb36a77d4e580751522d197bc8` / tree `826ea5fc33ea4d3e967a9a1632c078d40c53fc1d`，控制器 `dddb4425`，Runtime `67c8fae4`。分层、依赖、fresh JAR、打包、回传及逐份 XML 摘要核对约 407 秒，高于 300 秒热目标。30 类 421 通过，失败、错误和跳过 0，含 13 项团队集成。独立 ES 已核停。按此批选择器核实，未选替换套件，不复用早批替换结论。JAR、包、构建证据、团队集成 XML SHA-256：`527c2fd909621832be3bc63bd097ef2fd0fd745293034e6a1a54ca36d8f7b4d7`、`00633b17ef517f18139584b05ec04f1f1cc8b17e0d7193f6932453f0097d374a`、`80744d7dc5a57a4443e4c48d09cf8a4e6995baac7d053455e39b36fa3fb1bad2`、`c79fc9757443ef9c00fe81301cb054c2f13362dd1e3f91e2b604a29b23c64dd8`。
- 71 批 Web：此前报价 404 与 401/403 都停在无权状态；即使人员恢复，重新推荐后名单相同不会生成报价意图。现沿用「重新推荐」重读详情、核对完整名单；同一失败批次且名单一致，才可另行「重新取价」。不猜哪人退出，不自动重放、换人或确认。401/403、旧请求、核对失败和不完整名单不得解锁。唯一原型 `web/prototypes/juyiting/index.html?scenario=assignee-recommendation&budgetState=CHECK_CANDIDATES&shortRequest=1&reset=1#detail`。`proto71a` 沙箱 Chromium 320/390/1440 键盘和按钮命中、核对失败、无权对照通过。320 取价前截图 SHA-256 `bcadd45315f520b02ed62cf38a26cf94762afd7342f06b45cbf07deb8e1a03bf`。本次三个原型文件摘要匹配；整份原型清单仍有与父版相同的 6 个无关差异（armory-draft.js、armory.js、made-tool-preview.js、pages.html、tool-sheet.css、workbench.js），未改写。
- `cyf-team22-1231-71-web`，Web `4c8af900ff2d2bd69ac94056737f0b1520eb5b3d` / tree `90fa6564ce4b3d37b74b627ab0ff73425d51deb5`，控制器同上。约 57 秒，40 个选择器、827 通过（含 69 批 822 项），失败和待执行 0，4 条 TMX 预取警告。包含实际组件与 `useHallData` 模拟响应，手选不变、重复点击合并为一次新取价、核对在途才收到的 404 不解锁。回环配置和 636 文件核验。包、清单、报告 SHA-256：`03afc91cb2584d26b0aaea8a270beb8ebb08ada5c5e503df3688748191c9f3f8`、`aa91bac945b17b1a83671ddacf379dc0855c345f5cb6e61c5a0eb25456f7f345`、`592d02448febc063bb6c7707a72da999a9af70cba29b78a6347902c7d30825a4`。
- 原包 212 批工装未按 `JsonRequest.data` 取 `agentIds`，在实际报价返回 404 后 `run.py:456` 发生 `KeyError`，未验恢复。只修探针读信封并校验错误码。213 批用上述原包和 Runtime 新起独立回环环境，PKCE 登录传两份 v1，短描述建单一次，丢提交响应只查原。外部提供者以本人身份在浏览器取得名单后、首个报价请求到达前关闭接单，实际响应 `404 QUOTE_NOT_FOUND`，无报价批次、报价行、执行授权、预占或交易。390 宽，用户主动重荐时本人开回，重读详情、同名单两人、保留两份材料、焦点到「重新取价」，未提前发报价。点击后才换键成功。后续相同名单重荐未重复询价；另一人关闭及打开按名单变化取价。共 4 个不同报价键，状态 404/200/200/200，三批 2/1/2 共五份可查。推荐团队丢响应只查原，手选与推荐均无可用计划，外部读取拒绝，零执行、交易、分账。浏览器和 worker 退出 0，单元核停。
- 213 批仍 `NO_MATCH`、范围选项 0、仅 1 文 `FIXED_FALLBACK`；不代表已实算或能签约。未验地图、事件流、原生执行或同版 FULL。`site213.log`、`site213/events.json`、`second/race404.png`、`second/rechecked.png`、`second/available390.png` SHA-256：`0eb83b56a3a87f6215edbb0fe17f303abf697aff39dcdb590553fc68d0a117eb`、`1f6b70852940694d3983a1610461e1956633579d902e4f08d6abb47dd67f777b`、`f87d7d81f2d22cbb3bf96d73360ea162ce38a6bbb422894dfbb48cf2fd06fd8c`、`7539586136c5993f46cbd65b3e0f8d5e481fc7a8d980f931dd6ca4bfa382b80b`、`2295d3dd10b687212ba3aa851394392910b6eb7da1508bfd7f521553f30103ef`。

## T22-JOIN · 2027-01-01 · 改需求后撤下失效招募，两个阵容和本人签约互斥

- 67 批 API `5c5e5030c` 先加普通 HTTP 新单反例。只改描述、保留两份附件，任务版 0→1、需求版 1→2，`options` 仍返回旧 ID、详情仍 `ACTIVE`。原授权预览查原及同键重放均返回旧结果；招募直到选材料才报 `PLAN_STALE`，没有预占。另单等服务端实际截止后仍能查回和重放授权预览。两例失败，团队集成 XML SHA-256 `b15c0ead23a72db32eaecf646d617d92f094739fe9eea9a4632c063f13c3551a`。根因是只核截止或目录、附件和人员，未同步核对授权所绑定的版本及预览期限。
- 68 批在事项锁内读取当前任务版，旧授权不再展示为活动，招募在选人计价前拒绝 `MANDATE_STALE`。授权预览内部记录两版，缺任一证明、改版或过期查原及重放拒绝 `PLAN_STALE`；已提交授权仍可查。改版与到期均无报价、预占、授权执行及工作项。调度只终结当前待处理旧记录，再处理相同唤醒不影响新授权。用户可以直接按新版预览并重新授权。未改普通事项编辑事务、数据库结构或公开字段。
- 同批隔离 MySQL 以事项行锁协调两线程。四外部候选中仅授权 B 主责、A 或 D 协办。两个不同名单的提案：先提交则另一提案 `KEY_REUSED`，先回滚则另一提案胜；胜者重放返回同一成交。A 胜受控执行交付验收，160 文分 96、57、7；D 胜另单取消全退，未入选者无收益。另四单本人确认与招募两个锁序、各自提交和回滚，保留原直接预览，核对仅一笔成交、预占和执行授权。并发阶段走服务调用，非原包浏览器或真实计量。
- 指定 worker `cyf-team22-1231-68-api`，API `0cc546af9cb57e59be9daab9a40be2740ab6a7dd` / tree `0565b74933148eaad53a1670164c67483e3cbdb8`，控制器 `99417d85`，Runtime `67c8fae4`。含回传约 460 秒，高于 300 秒热目标。31 类 398 通过，失败、错误、跳过均 0。按类名与用例名覆盖 63 批全部 386 项，另有 8 个团队集成、1 个旧预览兼容和 3 个 HTTP 用例。JAR、包、构建证据、团队集成 XML、核心 MySQL XML SHA-256：`c636779acaafae2da9a8baccb818a4fec9e6bcdf8ebef1226c7f7afb2f0449a8`、`63d4e8ebb9826ceeab2675ae06895315f9d3de388ccfe1b9c7e55b465e3d7074`、`50bf1c2cea9fcfe47c11c47e93673825ab3068491273564b5700a746061d804e`、`058eae4c45c92c4b4e02f81bab590013b6ac79f06c88a7dacc948e863dc51410`、`51c6a99b909b7acf9d0b6beb0d68664b3f3d88509bf5d41932372787da92d4d7`。
- `cyf-team22-1231-69-web` 只加测试。挂载实际 `HallTeamDelivery`，模拟另一页修改后刷新返回 `SUPERSEDED`，清本地授权 ID、解除独占、不发撤回或重签；主动提交才发一份新版推荐预览。丢授权预览响应后只用原键查原，收到 `PLAN_STALE` 再读当前选项后释放。Web `bacdce26f2d397d7e3e895e81a150a9236c09301` / tree `e65b8f2bbbb487187d1ef4d7bfb4656087ff6d89`，控制器同上。约 56 秒，40 个选择器，822 通过（含 64 批 820 项），失败和待执行 0，仍有四条 TMX 预取警告。回环包核验 636 文件。包、清单、报告 SHA-256：`6d2aa5ffc25637c8175357e2706dced778d630250117d894db94f0d7798d65b5`、`740a46e9044cccc25df0275a85103f6502808cafc41775fc43378ddd9eae5a90`、`f17d0a96fb03dd87343460c1ef4b7a11c585ad18a86ee63a5f66561969e0fb59`。未进行原包双标签、有效供给或同版 FULL 验收。

## T22-JOIN · 2027-01-01 · 同一安装的用途、报价能力与首次签约覆盖

- 65 批 `c74d54135` 在 `SkillManagementTransactionTest:529` 失败，管理套件 XML SHA-256 `89ac9759aa31a96c4dae6e537d4d29ea5a14273a0260d7191232e30e8b5a1ae4`。断言混淆停用和启用待同步：前者无外部事实，后者可有不可用的内部事实。已查 `AssigneeRecommendationService` 经 `CapabilityDocuments.purposes` 跳过不可用记录，`indexableSkillPurposes` 也只保留可用记录。不是用户已被错误推荐的证据。
- 66 批保留停用空列表检查，另核启用后同一安装在旧目录下为 `VERSION_MISMATCH` 且 `available=false`；仅收到 `APPLIED` 仍 `VERIFYING`。这些阶段均无索引用途、有效计价能力或成本资料，首次签约单项覆盖不成立。新目录确认后恢复公开用途和覆盖，报价能力只恢复尚在发布的规格。管理服务在撤价前和撤价后分别走一轮停启，核对报价观察与事务锁读一致，钱包不变。两批只改管理测试，沿用隔离套件模拟目录和执行结果，不是原包安装、真实计量或浏览器验收。另三项普通单使用各自受控输入，不等于同单停启后取得新价。
- 指定 worker `cyf-team22-1231-66-api`，API `92b0f50db64fa5270b782e88e89cba9b5ac92733` / tree `6658581bf626555e7d857468acec1d321cc32b29`，控制器 `c5302c21`、Runtime `67c8fae4`。计划、预检、串行构建、分层和依赖检查、fresh JAR、打包与证据回传约 198 秒，两个批次独立 ES 均核停。23 类 296 通过，失败、错误、跳过均 0；含 54 批全部 295 项，管理服务两项、17 项 `scopedBenchmark*` 和三项普通单。JAR、包、构建证据、管理套件 XML SHA-256：`4ee70f4c7bce06b1382b6e1800ac5735599cb732f05e63c95e8de2ae5633663d`、`e2775fb6644d160386e7cf3f8917bac4eef505ce36ed36aa860715ed7dc3382b`、`29c88db0b317904f1f07ee749e216c677b50238ad1c39447e816bcc5bb3a34c9`、`40d96f4d6396eff9622c628e42b69dc1722da9376f4011be8bb516d5a39c234d`。

## T22-JOIN · 2027-01-01 · 普通新单同名单主动重新取价

- 64 批：旧原型 `proto64red` 两人均暂不能承办，确认禁用、重新取价入口为零。产品原先仅在已选人或出现其他不可报价原因时才有报价行；同版同名单重荐不会产生新报价。现将整批不能承办的提示合并到原报价栏，允许主动取新价；不把能力不匹配当网络失败，不自动换人或下单。唯一原型 `web/prototypes/juyiting/index.html?scenario=assignee-recommendation&budgetReason=CAPABILITY_MISMATCH&allUnavailable=true&recoverOnRenew=1&reset=1#detail`，`proto64a` 沙箱 Chromium 320/390/1440 键盘取价和按钮可达、仍无价及混合名单对照通过；320 首屏 SHA-256 `f603b0175575633f60afcec2a4aced8771bf351977f62145fbb632cff7c8a958`。离线示例不调用计价服务。
- 指定 worker `cyf-team22-1231-64-web`，Web `740c71f3a21e9899e22061e91dd9c297480be75d` / tree `461f1bb9885a685cc32582ec7cad0d9fdf9e51b7`，控制器 `46b13ee7`，约 56 秒，40 个选择器，820 通过，失败和待执行 0，仍有四条 TMX 预取警告。回环包 636 文件核验。包、清单、报告 SHA-256：`a6c3381849a08ef50cd9f5d2f0fc58397574835b868331b897837cbc4d5b8f37`、`a9a03c33e590e1d679ca346b8a30220a5551fa85e16b62ca52e96c91685c0ed4`、`610a9cfd02d503af322dd4393e46a1db67cdb726adbb9d45c5789d1b28b90cd3`。实际挂载 `BountyPanel` 配 `useHallTaskBudget`，模拟服务响应，验证同名单无匹配转为有依据未自动重询，主动取价请求体不变、换请求键，在途重复调用合并，新价仅允许本人确认。非真实供给、原包浏览器或同版 FULL。

## T22-JOIN · 2027-01-01 · 普通新单撤回授权与团队签约互斥

- `cyf-team22-1231-63-api`：API `20c5b267a220c544736a17c36e330e6ab496f1fb` / tree `93430d188549fdea15dc4f23bae1a132397aa09e`，控制器 `6d154fca`、Runtime `67c8fae4`。相对 62 批只改 `TeamDeliveryCanaryTest`。指定 worker 经计划、预检、串行构建、分层与依赖检查、fresh JAR、包及报告核验，约 369 秒，超过 300 秒热目标。30 类 386 项通过，失败、错误与跳过均 0。团队集成 17 项含新增 5 项与原有单人、团队两种价格各 4 项竞签回归。JAR、包、构建证据、团队 XML SHA-256：`b8b7b7a5197628c66b10094304b3f3f319e408342bf29be36ea4061032f2898f`、`65db72d7e6980b0d707da22ee1ac06ac504aa684f2ff494545f2b4864c2eaafa`、`61b6e62781f92d5c57d3214b0a326dbe666dbdad4e7052534965b1f728ab4f01`、`ddb85d402f530b4e93ddcf405d4b3e2bdf877ca23ee57f05dd5a8d77665716a3`。
- 普通 HTTP 新单和两名外部提供者，经授权预览、明确授权，余额仍为 2000 文。竞争阶段两线程调用服务，首事务持有事项行锁，第二个到达同一个 `SELECT FOR UPDATE` 入口后才允许首事务提交或回滚。撤回提交或消费回滚时最终 `REVOKED`，重试仍拒绝，零报价、计划、授权执行、预占及工作项。消费提交或撤回回滚时最终 `CONSUMED`，HTTP 再撤回指向原成交，重复招募只查回一次成交；1 份报价、1 笔 160 文预占、3 个工作项。消费先提交时继续受控执行、交付、验收，测试分账 96+57+7；撤回回滚后成交的另一单取消，余额恢复 2000 文，两人零收益。
- 独立验主责提案超预算 1 文、被新授权取代、扩大岗位和解除绑定后拒绝，均无报价、预占与派发。解除绑定用隔离夹具触发身份暂停和运行解绑，不是通过实际账户服务换绑。以上不代替原包验收、真实计量、同版 FULL，也不与 62 批叠加计数。

## T22-JOIN · 2027-01-01 · 普通团队推荐按当前绑定批读

- 仅计 `ordinaryOrderTiedTeamsPublishOnlyTheSelectedQuoteAndSettleOnce` 四个外部候选的第一次 `/previews`。统计 JdbcTemplate 读岗位、MyBatis 独立读运行资料和安装记录，不含游标、报价授权、账户、身份等其他 SQL；展示名由岗位查询关联同绑定的运行记录取得。59 批 `8e559b5b2` 实测 `5/8/4`，60 批 `6c609fd28` 合并岗位和展示名、批验原生路由后仍为 `1/5/5`。页面候选和讨论就绪仍触发单个会话校验。失败 XML SHA-256 依次 `dd6a2aa11e744c2d6074d56d473e02b82c878af60df350acf7f7eb1badbcfb73`、`88bf35f4a2a1c618d0c9c7b70c31a5e7a4f00f6182bf75deaa9625019cb08238`。
- 61、62 批 API `e7e36c62ef6732e4e29f32e7a3cae7ae11431c03` / tree `7ace1dca318dd342c8a808917b605563755813f6`，控制器 `64a77716`、Runtime `67c8fae4`。授权游标只返回 ID；批量观察内以注册回执对象和当前连接同步复核讨论就绪与模板声明。四名展示名一致，三类查询 `1/1/1`，仍只发布一份获选团队报价。另验错绑定、分区及大小写、重连未声明、原会话 ID 重用且旧讨论回执、重新注册恢复、移除提供者、停用模板、错误主机或协议、供给撤回后签约拒绝。公开名单与手选、查原及签约不采用预览结果代替各自复核。
- 两批均经指定 worker 计划、预检、串行构建、分层和依赖检查，核对源码、fresh JAR、回传包及测试摘要。`cyf-team22-1231-61-api` 约 271 秒，34 类 429 通过、0 失败及错误、1 跳过，含团队资金 MySQL 36 项。未传 `ownedMeteredRuntime`，WS 配置探针编解码跳过，不计通过。JAR、包、构建证据、团队 XML SHA-256：`eaa978fe69cebb63cf5ae7b8e44661e58586d7d1c811b9cee6465a8f9ef63746`、`1d24659a63f545765cfe162ace616a1c7b6be3854e7a6e121c77a10dff895597`、`723c97e91f3905e39bbba01dafb4fb3d804e66181c58185773f50cd291a621ce`、`6c33cf07eb0f85a6eeaa669f8a8a6f4c3ac8e90cd8f3c264e1470538a669ac5d`。
- `cyf-team22-1231-62-api` 约 504 秒，仍高于 300 秒热目标，独立 ES 已核停。指定同版 Runtime 后探针编解码通过，40 类 513 通过，失败、错误和跳过均 0。核对包含 58 批全部 453 个用例；团队集成 31 项含独立索引实算、第三页双外部、受控交付验收、测试分账、另单取消和退改。JAR、包、构建证据、团队 XML、WS 技能注册 XML SHA-256：`729077203055b6b1f61989f22f7a0407275ef01058816fe9b0ab4a30184edbdf`、`2468fca8779080ceccdef1436e90b8644174048d3246ae0b0dbe914c9d9e5704`、`f7214130d2e5dc56121b40fef42b58648e58103507fb1aea9cc82960ab898f3a`、`78f332c0bfe4c64f5693a5a0240add7307cd865587484dc71a7f87db61bccf9b`、`09526a2215e8dae43af7813085950935ccbeefa121e8fe65f2b0efe0cfc9f5ae`。不能据此推断端到端耗时改善、原包浏览器具备有效供给或已完成 FULL。

## T22-JOIN · 2027-01-01 · 普通新单比价只发布选中方案

- 55 批离线通知驱动要求一组两人，三会话在 `poll` 退出，未走到比价。56 批改为四个外部账号、两组双会话和独立运行目录。普通 HTTP 新单同一岗位 A、D 同质量同价且排队相同，C 更便宜但质量较低。`ordinaryOrderTiedTeamsPublishOnlyTheSelectedQuoteAndSettleOnce` 第 1970 行复现：查原及同键重放后，1 份团队方案，报价表预计 4 份单人加 1 份团队，实际 6 行。原实现逐组合 `prepare` 后立即 `publish`，结果只保存选中计划。不是重复扣款。55、56 批团队 XML SHA-256：`e7a47deca0c2709d35f819e16ed4dce3bba521c3a8a8d116ada9c21998faf41b`、`96b65a3008ff7a0d750f364ae4e3e316980ce5c0e45f94c61004c99ac241751c`。
- 修复：Agent 在整档试价前核对累计上限，经济域 `quoteBest` 按已锁定的真实测试供给完整比价，只发布一份胜者快照。56 组同档超过 32 次的独立试价上限，没有调用报价；授权招募整档超价才可换档。MySQL 验证同价保序、第二组降至 150 文后选中、超价不写、后续供给撤回拒绝、外层中断回滚。普通新单上例同键重放后正好 5 行，签约前无预占，双外部受控交付和验收后仅一笔 160 文测试结算，96+57+7，另两人零收益。未修改灰度路由、原生沙箱、已发布报价或浏览器。
- 以下两批 API 均为 `70bde1d2da818ae0d920ad0135e2a9698fcf55af` / tree `8637784bb17416af3a128c9c69dbaf913a7fc878`，控制器 `81d710cb`、Runtime `67c8fae4`，指定 worker 经计划、预检、串行 Gradle、分层、依赖、fresh JAR、打包与回传核验。不同选择器及制品，结果不相加，不作原包或 FULL 验收。
- `cyf-team22-1231-57-api`：约 252 秒，28 类 363 通过，失败、错误、跳过均 0；含团队资金 MySQL 36 项、替换 3 项和四人普通单。SHA-256：JAR `5061e3e420bba8d71365cd54ba80a12bf6bbe08cf06dc691ec864c97898f1e9b`、包 `6fd5932e4ccb2213a2506b6885c02818b8cf5d49b3ebc292bc115798c40ebeb9`、构建证据 `5fcd353e2033a4f502378e8e1db46064834bdf590434fa85a4c6f52bb0d6b195`、`TeamBillingMySqlTest` XML `dc7f6b787e714764886fe6de8a2d1f76d32c45ab6159bdf499b575dbc9a71389`。
- `cyf-team22-1231-58-api`：独立 ES 已核停。约 512 秒，超过热目标 300 秒；报价回归约 408 秒，其中团队集成 31 项约 335 秒。保留 51 批选择器，36 类 453 通过，失败、错误、跳过均 0。包括 `indexedOrdinaryPricedTeam`、第三页双外部及上述四人新单。SHA-256：JAR `2d7243a8ff029c197146a65aa65403d82cdaf40bc961db86abc006f47e54b2a6`、包 `ba4f504089ee5124d6ca2821bd6d8140e2772af2428d870e88960fdb6addd0fb`、构建证据 `5b11b1f7c2370043ff411fd3709fc42803df531bffc5bde7e5ad95c086b74046`、`TeamDeliveryCanaryTest` XML `93957b9ec561db21e6504fd0b175fe736d9b0057f7f4812121985596e67e7746`。

## T22-JOIN · 2027-01-01 · 技能升级后的推荐用途和签约覆盖分开复核

- 54 批相对 51 批仅改 `SkillManagementTransactionTest`。`managedPublicationCoversExistingEntitlementAndRollsBackInvalidSource` 在原有独立 MySQL、管理服务发布升级、安装和持久会话校验基础上，直接调用首签 `RegisteredPricingProfiles.coversAtAssignment`。无事务拒绝；单项在计价表尚未初始化时可覆盖。实际观察三个并发更新（停用、撤计价规格、撤商品版本审批）分别在首签覆盖读后等待行锁，写入回滚。不是并发真扣款。
- 仅撤计价规格时，外部可引用用途与旧价单项覆盖仍在，不能新报。经管理服务停用后，即使会话目录尚未更新，外部与索引用途即时撤下，旧价首签覆盖拒绝；请求重新启用但未生效仍拒绝；应用后更新目录恢复同一安装的用途和首签覆盖，计价规格不复活，钱包不变。账户、角色、授权发布主体和运行目录等仍有测试替身，非原包技能分发、受信计量或团队履约。
- 指定 worker `cyf-team22-1231-54-api`，API `e54ba6f6fbab1620f5aa515b723e3657d544bee7` / tree `92332ba910e7186a09653ac9c0af771806469d3a`，控制器 `2714ee37`、Runtime `67c8fae4`。计划、预检、串行 Gradle、分层、依赖、fresh JAR、打包及证据回传约 199 秒。独立 ES 已核停。23 类 295 通过，失败、错误、跳过均 0；按 XML 与 50 批比对无遗漏，含技能管理两项、17 项 `scopedBenchmark*` 和三项普通单。SHA-256：JAR `16f3e9ca82d4bda21cd2782833b334e9bb10d1380c9d7e5dff8ec28f96b5e278`、包 `1e1c21a57e8ef757b435d0d7c95ababe5207d93bc3f0d44d04ad9249cb398946`、构建证据 `20e697e58f9fc7fa9b1b5486ad340ba320eaead23cb651bb4ec2df6cf673aa57`、技能管理 XML `952bb71de9c781421f837223db582b86b03c7462291af5d39a0fedf3423eeeca`。JAR 摘要不同，未将 51 批团队集成或 199 批浏览器证据转记给 54 批。

## T22-JOIN · 2027-01-01 · 普通短需求和无匹配说明只展示一次

- 197 批截图复现标题与描述同文、两张卡片重复相同说明。先在 `web/prototypes/juyiting/index.html?scenario=assignee-recommendation&shortRequest=1&recommendationState=NO_MATCH&reset=1#detail` 调整。`proto53a` 检查表达式多调用一次布尔结果，`proto53b` 预览进程退出 143 后核实端口为空再恢复，`proto53c` 320、390、1440 宽键盘编辑、取消和保存标题后拆行通过。改动的四份原型文件摘要通过。产品仍独立编辑标题和描述，仅展示去重，不改提交内容或计价。非同因、有依据、单人时保留各自说明。
- Web `98c7566e4eead3a7be9d5c7132d5a47afd83e1ef` / tree `d4bbfec2c96c0af866f015625116fd348c8d46ca`，控制器 `eeb19096`，指定 worker `cyf-team22-1231-53-web` 约 57 秒，沿用 52 批 40 个选择器，819 通过，失败、待执行、跳过均 0，仍有四条 TMX 预取警告。回环包内 636 文件核对通过。包、清单、报告 SHA-256 依次 `33098fdad487c0c4bcb5ee0d93323cb938df7d35000d5e2ca6ad06f70e421b56`、`d5bdbb9c96662f08a8419f6285058efe50286de589514934a96a51c3bae34886`、`3bd817553143f53b4ffa844f4701d8875d6bf44d19b29d243c9787a5ea56e335`。
- 198 批探针 `run.py:442` 对标题读取的空值取长度失败。只修核验脚本，标题不请求范围时断言 null，描述和直接入口请求时断言空数组。199 批同一 API 51 原 JAR、Web 53、Runtime `67c8fae4` 独立空库重跑。普通登录上传两份 v1、提交和重进，三宽同文仅一次、按钮命中且两份报价独立；关闭一人后恢复另一人的单独理由。两入口各自聚焦输入，取消回原按钮；三次 GET、无编辑写入。接单开关 0→2→2→1→2，三批五份，重查未丢资料或代选。预览丢回执查原、外部隔离通过。仍 `NO_MATCH`、1 文固定兜底，无范围、供给 409、推荐与手选团队均不合格；无执行、预占及分账。浏览器与 worker 退出 0。未验证实算、原生履约、地图、事件流或同版 FULL。
- `cyf-team22-1231/` 下 `site198.log`、`site199.log`、`site199/events.json`、`site199/second/available390.png`、`site199/second/withdrawn.png` SHA-256 依次 `606aa5eaa91133ec726824abb78703178decf69b0ea12c18178710d6b57f7bc8`、`ff3486d3d8d1b6af2fa69d68e2d1053bdd41ecd9e17f2dc87991eae6b53f3517`、`4b9080b347b4c36eee5653d517c754342f070ceae77a89ce3e0be561e3def9c4`、`5e78f316e098b9ed291159ee344526e3033e9bfc02d0c77c35d5a7694c1f6579`、`e654ce80aab0cdc6163c9dcca9344b0f434abd5595cad95e8e07029d585544a7`。

## T22-JOIN · 2027-01-01 · 旧价首次签约复核与原位重新取价

- 48 批 API `b6862f962`：普通新单确认范围后实算 7 文，停用技能再询价已拒，原价首次签约却未抛出拒绝。`ordinaryOrderConfirmedScopeRepricesWithoutAssignment` 第 1854 行断言失败，未继续断言该次余额；XML SHA-256 `548e8372b1e9b7439ec178135e6af8d548a402f1e67b7f736a1ce3fb0d05b828`。无基准计划的普通预占只核对了报价绑定，没核对当前履约覆盖。修复复用原事务和身份、安装、权益及技能绑定，单项不要求成本报告；多项必须有同一份现行组合声明。查回、赞助和完整基准计划保持原判定。
- API `8648d5770dab7b9ab4d23b2e28eabeff65ff8653` / tree `95d21fafe0b1d1ddf891b0c79479aae3697b68ad`，控制器 `ba06b856`，Runtime `67c8fae4`。49 批两个测试共用 ES，第二项 `indexedOrdinaryPricedTeam` 在 `RecommendationHttpTestWiring:56` 要求空索引失败；600 秒停止，worker `STOPPED_BEFORE_COMPLETION`，无制品通过凭证。独立指定 worker 批次 50、51 重新各起空集群，均核停。原计划的选择器均有覆盖，不合计两批数量，不以此认定全站通过。
- 50 批 `cyf-team22-1231-50-api`：约 201 秒含回传，23 类 295 过，失败、错误、跳过均 0，含 17 项 `scopedBenchmark*`、57 项授权服务、3 项普通单。索引仍有旧文档时停用后不可新签，拒绝 `TASK_QUOTE_UNAVAILABLE`，零授权、预占、成本样本与启动消息；原报价回执仍可查。错依赖、错绑定、撤组合均不覆盖；仅撤计价报告和规格而保留单项履约时原价签约 7 文一次，停用后同键仍查回同一授权、余额 1993 文，仅一笔预占。SHA-256：JAR `b17cc2b55def2db310cea22b95348b42ef6b99c1e802931055161f2fcf493219`，包 `f542afa1a15fa4f32686b8e61b329c478deec6aaa1aaed52ce52675646603ec8`，构建证据 `7cebdaddfe75ec601130d3651c6547510660e1dad41644b161be325af7c1463d`，`TeamDeliveryCanaryTest` XML `ba02c91c3baaaf854974614b61aed8abe22cc4a104749748f09a817c63c5d467`。
- 51 批 `cyf-team22-1231-51-api`：控制机原观察进程退出 143，核实 worker 仍运行，接续原单元、原时限，未重启。worker `BUILT`、exitCode 0，含回传约 501 秒；报价回归 388 秒，其中团队集成 30 项约 319 秒，超 300 秒热目标。保留 47 批全部选择器，36 类 451 过，失败、错误、跳过均 0。两批均核对计划、预检、串行 Gradle、分层、依赖、fresh JAR、源与包摘要。51 批包含 `indexedOrdinaryPricedTeam` 和第三页双外部受控交付验收分账；不是原生执行正例。SHA-256：JAR `ddfafbfa85766cdd7127f15d3952adbea3f64eecbbfd83254bfc58ff35bbbd46`，包 `f17589813368987e3a01b462b3ac978f61a17700b88f15bb578589b4927c75f6`，构建证据 `ad4f30d969e5297bed1479890aaa7ca2dfde8db2dfcff8e18ccacafb60451303`，`TeamDeliveryCanaryTest` XML `943665f97c4cb2849e9b681fae8b25817c85adf91bd347e1efc81991b996a3c9`。
- Web：以往只刷新候选，同一推荐名单可能继续显示已被拒绝的旧价。先在 `web/prototypes/juyiting/index.html?scenario=assignee-recommendation&confirmState=QUOTE_UNAVAILABLE&reset=1#detail` 验证，移除原型页通用提示遮挡；`proto52c/d` 覆盖 320、390、1440 宽默认和手选、失效后重新取价及无候选重新推荐、失败。修改涉及的三份原型文件摘要通过；全清单仍有与 `ee23509f` 一致的六份无关工具原型摘要不符，未改其基线。产品仅对首次确认明确拒价且原意图成功解除的当前报价生效；不清除新报价或结果未明的请求。
- Web `6de744e7bcae492be595aee8f9f86661156f78a1` / tree `74a6e5902aeb60c2ca73f0bfbbbafb1f7955fa9d`，同控制器。指定 worker `cyf-team22-1231-52-web` 约 55 秒，保留 45 批 40 个选择器，818 过，失败、待执行、跳过均 0，四条 TMX 预取警告。回环包 636 文件通过，包、清单、报告 SHA-256 依次 `5ebab89d4a659224c43d5cc404b8e4a3b52ad0e985a37df52e633a2a0d83b649`、`3fa45d89ed8aac83bb0791e50983723ede0cf1ddf96c98dbb63b1095f28760b5`、`2d81b34200ff82df31f9920f565cc6f8521b41a22f0e1c288f01e1db9f1aa37f`。
- 197 批原包：51 批原 JAR + Web 52 + 同 Runtime，独立空库。普通用户 PKCE 登录，上传并固定两份 v1，普通新单 v0 重进，两个外部本人账号开关接单，0→2→2→1→2，三次报价五份，未改需求、未丢资料、未自动选人；推荐预览丢响应仅原键查回，外部两人查原拒绝。仍无已发布的可选范围，`NO_MATCH`、1 文固定兜底，供给 409，推荐和手选均无合格团队。授权、团队运行、预占、交易、分账、审计失败均 0；浏览器和 worker 均退出 0。未验证有供给时浏览器拒价恢复、真实履约、地图和事件流。`site197.log`、`events.json`、`second/available390.png`、`second/withdrawn.png` SHA-256 依次 `e1f10b48105ae89194ee8e2e96e9c3532d49a6f7451564c8b45d16c3a4a29f0f`、`2a947bdd48c41ac0e6d56b1402b6d9ae6a1c23898fe1ad301df795bd363ae9cb`、`14f26d904f39598032a3e55191247815fa86c0234d0b287536fc63cccfdfc13c`、`c3124ccf5a752ce0f29557c0b4c9b4bf0a65db3b1337c3b14681b0551cc31f30`。

## T22-JOIN · 2027-01-01 · 推荐只批读在线身份的岗位能力

- 47 批：原本对每位在线人选读展示名再逐岗查询。现在仅自动推荐初筛按完整执行身份、模板及岗位批读，条件仍为启用、隔离、未到期；没有匹配岗位不读展示名。团队执行路由、报价可用性、签约及领取复核不改。独立 MySQL `discoveryBatchesOnlineCandidatesButSigningLocksFreshCapabilities` 用三页候选及会话、计价替身，对真实岗位表 JDBC 查询计数：128 位在线无供给，另两人离线，一次查询、零次展示名读取；另两人上线共 130 位，初筛两次查询，只读两位有资格者的展示名，160 文。随后撤下一人，确认时重新 `FOR SHARE` 点查，返回 `PLAN_STALE`，零预占、零工作项。另验跨租户、大小写不同客户端、混绑、其他模板或岗位、到期、非隔离、停用、空批。次数仅指初筛，不是整请求 SQL 或端到端时延。
- 控制器 `bd79d09f`、Runtime `67c8fae4`，API `2ae47f5a31c57aa4d105bf352830c5a15429198c` / tree `8c9d086f85e662370182f645a232f44d45413697`。指定 worker `cyf-team22-1231-47-api` 计划、预检、串行 Gradle、依赖、分层、fresh JAR、打包、证据回传通过，509 秒，超过热目标 300 秒，未超过 600 秒。报价套件约 373 秒，其中团队集成 29 项约 304 秒。35 类 393 通过，失败、错误、跳过 0；同单实算及第三页双外部受控履约分账复验通过。独立 ES 已核停。
- SHA-256：JAR `b6285d15045120ba4e742f4153802421e1a15a78cf1708dfef1165f3baa79f16`，包 `53548090c1f469138fbc2b1c2bc2c977141935ecd226239655c6264f23ccfe63`，构建证据 `be8d8b1c936c694614728303722bf053f1d5c7f31a6c5b012cad3865da805b20`；`TeamCoreMySqlTest` XML `ff9e9ec566215573d95c1bfe4e22433bad18a0c03d360ffb2740ed65ceafbfa7`，`TeamDeliveryCanaryTest` XML `ee83682b824e51443b05fc84086a085cce1b83c6f69c9bf9088ca3f57b872d90`。
- 186 批：API 47 原 JAR、Web 45、同 Runtime 独立空库复测 183 批。两位外部账号本人操作，同一普通新单保持 v0 和两份 v1，0→2→2→1→2，三批五份 1 文固定兜底，未自动选人。仍无技能命中，供给 409、范围空、推荐及手选团队均不合格。预览丢回执查原、外部隔离通过；零授权、执行、交易、预占、分配，余额 2000 文，审计失败 0。浏览器与 worker 退出 0，未验地图、事件流或合格供给履约。`site186.log`、`events.json` SHA-256 `13657b1ca28645e3bdaf7401674ce364b8b77a20f19cc3e9f3097cb3696c6c6f`、`833741da7afc71740436f6ce9518b395bc04608fb4dac4b35ffb1b9eb42ffb26`；`second/available390.png` 与 `second/withdrawn.png` 分别和 180 批同名截图摘要相同。

## T22-JOIN · 2027-01-01 · 直接推荐保留最高质量档的全部比价机会

- 46 批：两岗各八人时，原搜索要访问 72 条边，预算 50 可能在找到最优组合后仍失败。直接推荐预览没有价格上限，现用剩余各岗的最高质量之和作为上界，仅跳过确定更差的组合。点名、替补保护、手选、委托、搜索与询价限额不变。180 组固定种子 2–4 岗与完整搜索最高档逐项一致，另验早期解非最优、质量和超过 int、完全并列 72 条边有 56 个合法组合。独立 MySQL 用候选与计价替身验证同档两组分别 160、150 文取后者；改为全员并列时预算 50 仍返回 `TEAM_LIMIT`，不试价、不预占。
- 控制器 `c7f7310a`、Runtime `67c8fae4`，API `9c928df95a81676c825c49281b3891af81e76f0c` / tree `00f5f7e667e9f1ed7a00293813d7e16b301e6a75`。指定 worker `cyf-team22-1231-46-api` 计划、预检、串行 Gradle、依赖、分层、fresh JAR、打包及证据回传通过，505 秒，超过热目标 300 秒，未超过 600 秒。报价套件约 372 秒，其中团队集成 29 项约 306 秒。35 类 391 通过，失败、错误、跳过 0，含 `indexedOrdinaryPricedTeam` 和第三页双外部受控交付、验收分账。独立 ES 已核停。
- SHA-256：JAR `fa3ddf4bf60f32434dd7458740a027e6d1c3d38be117ad3bf652687625eb9aa1`，包 `800edd393a98b9b7c9c3f0169045ab3bc00a952ffd5bcf87f5a100ee124ccda4`，构建证据 `1fa225eb204bfed40013aa31dec6eafea1f0775399386f1f32201ed52057f74d`；XML 依次为 `TeamContractsTest` `d1ffaa7da020a69b02c5c07a13ebc58059b4771d5c3cbb3d5b07897b9b8780fa`、`TeamCoreMySqlTest` `3202753000ccf2fecfe59a355b43486a079d42db089e465fde3afee39ff86f00`、`TeamDeliveryCanaryTest` `d90e37de0019fba3f09e08a0674d2ab85dfb48594d534196bee47f9e997898a7`。
- 183 批：API 46 原 JAR、Web 45、同 Runtime，独立空库复测 180 批。普通新单两份 v1 及摘要保持，外部两位提供者本人开关接单，候选 0→2→2→1→2，三次取价共五份，每份仍为 1 文 `FIXED_FALLBACK`，未改需求。范围为空，推荐 `NO_MATCH`，两位供给确认 409，推荐与手选预览均 `NOT_ELIGIBLE`，丢回执查原恢复、外部读取拒绝，授权、执行、预占、分账均 0，测试余额 2000 文，审计失败 0。浏览器和 worker 退出 0；不是有供给的剪枝或履约正例，未验地图及事件流。`site183.log`、`events.json` SHA-256 为 `80a87fe26fd87271e4b277aa19c28d657a121a1b302d09c9ba9a31f1763deab8`、`b01f97041090a7b82565a19aa6c1bbbc08c313548920794a77841db13b1195eb`；`second/available390.png` 与 `second/withdrawn.png` 分别和 180 批同名截图摘要相同。

## T22-JOIN · 2027-01-01 · 重新推荐保留资料摘要

- 179 批重读同版详情，父组件的数组返回值随对象替换而变化，误清已读摘要；子组件的身份、事项和版本未变，不会重新加载。先在下方 44 批同一原型补上资料摘要，`proto45a` 三宽重查前、中、后保持不变，另测重查失败；再让 `BountyPanel` 逐项监听与资料组件一致的身份、登录代次、事项和版本，换版或切号清空，不补发文件请求。
- 控制器 `bf1eae53`，Web `ee23509faefba36e3264acb8460092d39919c85c` / tree `339408c77003a9f29b3945efccc4f1fef23a672d`，指定 worker `cyf-team22-1231-45-web` 约 52 秒，同 44 批 40 个选择器，816 通过、失败/跳过/待执行 0，仍有四条 TMX 预取警告。回环构建，636 个包内文件核对通过，包、清单、报告 SHA-256 依次为 `f4efb773b70c2917968cf9a72a4fdffd7ab4e6ae57879424dff572608a94650a`、`f2b026ebf7d1f582cd8d1f282cf00229e7f32aae5ec1f417040c07ac233b61ea`、`c7c6611291230dc2973db7c17d25204c5adde66b8b28f8b56141f5bed6eabc1b`。
- 180 批：API 42 原 JAR、Web 45、Runtime `67c8fae4` 独立空库。沿用 179 批普通新单，提供者用各自账号操作接单开关，发单人于 390、320、1440 宽依次主动重查。任务版始终为 0，摘要始终为两份资料，重查未重复 GET 资料或写入需求。候选数 0→2→2→1→2；两人重开后首次取价，名单不变时没有重复取价；一人关闭（版 4）后其卡片消失、只给剩余者取价，重开（版 5）恢复两人重新批价。三批五个不同报价，应用视图可读，未代选。重查均先 GET 同单再推荐。仍无技能命中、均为 1 文兜底，团队供给 409，推荐和手选均不合格，预览丢回执查原与外部隔离通过。无授权、执行、预占、扣款或分配，测试余额 2000 文，审计失败 0，浏览器和 worker 退出 0。未验地图、事件流、真实计量和履约。`site180.log`、`events.json`、`second/available390.png`、`second/withdrawn.png` SHA-256 依次为 `e32874683b63a33ef29311a0be6221ed9dd1027a27742b03ae2ec5448cb2d0ff`、`31e0f401d69faac9231652568b3c75e324196d3e21d753a11d7f14f13ad58566`、`44f6c4d055968172fc0f7ed5b0a2b41d8f712ce40f91c6fb214e73b26b21181c`、`c3124ccf5a752ce0f29557c0b4c9b4bf0a65db3b1337c3b14681b0551cc31f30`。

## T22-JOIN · 2027-01-01 · 同版普通新单重查和独立批价

- 入口仍是事项详情，无新增表单。先在 `web/prototypes/juyiting/index.html?scenario=assignee-recommendation&recommendationState=NO_MATCH&reset=1#detail` 验证无匹配、无人、失败与重试（`proto43b`，320/390/1440），再改页面：仅未选人且无匹配或无人时显示「重新推荐」。同次打开合并重复请求，重进同版本不复用旧结果。完整结果取代已撤回的旧分页，取消迟到的读取；晚到的上次详情不解锁本次重查。报价仍须匹配身份、版本和候选批次。
- 43 批扩大到 40 个选择器，813 过、1 失败：外部接单测试仍把候选内嵌价当确认依据。44 批保留全部选择器，改验内嵌旧价禁止提交，独立批价到达仅按新价提交一次，另补同版切走再返回的并发重查。控制器 `eb2fe47e`，Web `ebee732764d3a186579538005d541fb3e41bc156` / tree `b7060fc7a9747b8ee94ed1fd044f150e713dabe4`，指定 worker `cyf-team22-1231-44-web` 约 49 秒，815 通过、失败/跳过/待执行 0，仍有 4 条 TMX 预取警告。回环包内 636 个文件已核对。包、清单、报告 SHA-256 依次为 `dbc274f4e96eafd346eae2ed676e6e04f017503e24057c1328a2737e31f1a65f`、`2efbc8f6a9e83e7a47a38bf9cbd5f470de8e780b47031761c4b1761850f0462a`、`0223d789755eff1a9592ce4117f70f045882ba8f47c3d9378bf071f41219845c`。
- 178 批：API 42 原 JAR、Web 44、Runtime `67c8fae4` 独立空库。两份 v1 上传同新单，重登后两位外部在线。320/390/1440 实测重查入口高至少 44 px，中心可点。320 点一次，先重读同单一次再推荐一次，前后均 `NO_MATCH`，两卡未选、各 1 文固定兜底，全程仅一次批价，无需求修改。供给 409、范围为空，推荐及手选预览均无资格，丢响应查原恢复，两位提供者查询发单人回执均 404。零授权、运行、扣款、托管和分配。浏览器及 worker 退出 0，审计失败 0。地图及事件流未验。`site178.log`、`events.json`、`second/retry320.png` SHA-256 依次为 `5ed3b2f647fd717655be9d08cd243dfa00ffb65f5cce834824fe3c320b9f684b`、`2795093723bea9aae94ad51f4f4ad2b21612b18bde9d3e29da4e58d9f8786add`、`bd76ad5ebaa91dea6c79dcd6054a770a085fcb894098a517de99dad63629e98b`。
- 179 批同版另起空库，两位提供者按本人登录先关闭外单（版 2），重进普通新单 `NO_CANDIDATES`，不询价。390 宽重查时两人各自重新开启（版 3，按原键核对），同单 `NO_MATCH`，出现两位在线外部候选，一次批价；320 宽再查不重取价，不自动选人。两次都先 GET 详情一次再 POST 推荐一次，任务版 0、两份资料不变。178 批的权限、预览、查原、零执行和资金断言仍过，浏览器和 worker 退出 0。**这证明候选随供给开关变化，不证明技能命中、实算或可签团队**。截图发现同版刷新后资料摘要由 2 份变成「见下方资料与成果」，待修；数据库关联未丢失。`site179.log`、`events.json`、`second/empty390.png`、`second/available390.png` SHA-256 依次为 `154715394aa0edc4aa60cbcdcd34f4a7e3d22fd8954896d673f42edac4869c38`、`d294095fad9abcfbbaefe60767ed4a734cc89b05f9d025397f1b6cbf9ff674e4`、`7bcb4951d0baf508b851ec84f597abc32b667b1c0682d6cb921c2467cc4b8a83`、`78fe456766c3aff48ee51a80f247ee2ee5e8edc7059a331c5fdcbc3993266828`。

## T22-JOIN · 2027-01-01 · 跨第三页的双外部推荐与测试分账

- API 42 相对 41 仅修改 `TeamDeliveryCanaryTest`。`ordinaryOrderThirdPageExternalTeamSurvivesLookupAndSettlesOnce`（15.882 秒）在独立 MySQL、HTTP 普通新单引入 128 个合成自有离线身份，未给它们会话、技能、团队资格或报价。真实候选接口按游标读到 50、50、30 人；逐项核对顺序，两个不同用户的外部人选位于第 129、130 位。测试配置预算 50 时提示 `TEAM_LIMIT`，无预占；仅在本测试将预算设成 130，穿过 128 人授权批读边界，自动组成两人，160 文。查原与同键重放相等，确认前无预占，确认重放后同单只扣一次。受控执行、交付、验收，钱包余 1840，分配 96、57、7，核对一个终态及四笔交易。未修改运行配置，不是 130 人同时在线压测、原包履约或真实计量。
- 控制器 `c226b032`，Runtime `67c8fae4`，API `b0342279025177e0811b7bff6540a3efd03241d9` / tree `c6801adda7c10657d8959773ac4900224fec6b1d`。指定 worker `cyf-team22-1231-42-api` 计划、预检、串行 Gradle、依赖、分层、fresh JAR、制包及证据回传通过，约 489 秒，超 300 秒热目标，未超 600 秒。35 类 388 通过，失败、错误、跳过均 0，含团队集成 29 项和 `indexedOrdinaryPricedTeam`；独立 ES 核停。SHA-256：JAR `4a16f68eec164c938f23b35ff706843554f03567f202cae65e915f966f1aa9b7`，包 `a355bb97c1794e8234b4537b214c1000127682dbee6b79bad4c34f92889eaff3`，构建证据 `bf62fc9f43c420aa3277128e782430775ff90d58fffc471d0b74603e089bf967`，DeliveryCanary XML `20c00051f4c8098d666fdf5651b2f469ba260cc2f6d3717bfac816975be983f8`。
- 177 批：API 42 原 JAR、Web 40、同 Runtime，独立空库复测 174 批。两份 v1 上传核对通过，原键恢复及外部隔离通过，两次预览加两次补充重放仅两条回执。两人在线但供给 409、范围选项为空，单人 `NO_MATCH`、两份固定兜底各 1 文，推荐与手选均无合格方案。授权、运行、托管、扣款、交易、分配均为 0；审计失败 0，浏览器与 worker 退出 0。原包仍缺合格技能与执行环境，未验地图和事件流。`site177.log` SHA-256 `191791379c7e6a466616a8185a630e5a43f7971e5279b06639eddae57a22fa14`，`events.json` `246791292e9364cb9872045ae034f652bc20cbf915a365a5dcc5b1a90ee6f790`，`second/recover.png` `e3c8a5c52d18326d02e29dcf1c6b6b73a0e7c44d599c39197c8727ef8a101dea`。

## T22-JOIN · 2027-01-01 · 团队候选分页与每岗推荐上限

- 之前推荐只读第一页，即使预算超过 50 也遗漏后页，合格名单未按职责限量，可能在组合搜索时耗尽预算。仅推荐发现按游标继续、批量观察会话，再按资格和价格筛选，每个未指定职责最多八名。手选、委托招募、锁定签约与替补范围不变。没有新增身份或按角色定价分支。
- `TeamCoreMySqlTest`（独立 MySQL、候选策略与计价为测试替身）：前 50 人均无能力，预算 50 只取一页并提示 `TEAM_LIMIT`；预算 52 仅再取两人，预览 160 文，手选不调分页，无预占或工作项。另一例先排除最高分离线和次高分无价者，剩余九名只取八名，低分榜外点名仍保留。`TeamContractsTest` 双岗各 12 人，每岗筛至 8 人，排同一执行绑定后 56 组，点名及替补均受保护。复跑 `indexedOrdinaryPricedTeam` 等受控案例不等于原包履约。
- 控制器 `aaa4caaf`，Runtime `67c8fae4`，API `46628cac335d5dbbce31ce4755ad40a3119abc5d` / tree `27c423ed95d9b72d9ce7db0ee79c6521b219f45a`，指定 worker `cyf-team22-1231-41-api` 计划、预检、串行 Gradle、依赖、分层、fresh JAR、制包及证据回传通过，约 483 秒，超 300 秒热目标，未超 600 秒。35 类 387 通过，失败、错误、跳过均 0；Contracts 8、CoreMySql 26、DeliveryCanary 28。独立 ES 核停。SHA-256：JAR `18be595cf9787a793112519dd6731ea7fae689338b8ee18864661829e6dc997a`，包 `3287e3819ec255f0c45fe2c0b4218525bea4aa304c00a65f04a2407b2be8eb06`，构建证据 `4ac06d6c2e839e8f862febf2581134ea2f5c0250dc404b193d440c88ed8b46ad`，CoreMySql XML `e83ef87fd3d647715bdb851cd9e5ab61e65682c442508fb0414d28f6d6ce9413`，DeliveryCanary XML `d0513cd38bf3299c313837a8a88cf5c4d6f54d4e79ccb79e89f8b06a136b65e3`。
- 174 批用 API 41 原 JAR、Web 40、同 Runtime 复测 169 批。独立空库，普通登录、两份资料、同单准入；两人在线但供给 409，交付范围为空，单人 `NO_MATCH`、两条 1 文固定兜底。推荐与手选预览均不合格，丢响应后同键查原一致；两个外部账号各查两键均 404，补充重放后仍只有两条预览回执。无执行授权、团队运行、扣款、托管、分配或交易。审计失败 0，浏览器与 worker 均退出 0。未验真实后页供给、可签团队、事件流或地图。`site174.log` SHA-256 `30d30d03e90a06f53e6b017c9c709333d6c3afe8829a140431d8e2900be01905`，`events.json` `987d850c7ac8c6a756d278faa6afb08dc5e7514e91c8c38f9b07995f3312f047`，`second/recover.png` `e3c8a5c52d18326d02e29dcf1c6b6b73a0e7c44d599c39197c8727ef8a101dea`。

## T22-JOIN · 2027-01-01 · 预览失效后恢复与原包回执隔离

- 168 批：API 38 批原 JAR、Web 36 批、Runtime `67c8fae4`，复跑 163 批。浏览器在同一普通新单先推荐后手选，各得一次 `NOT_ELIGIBLE`。另用同一发单人的独立登录，分别 GET 查原、POST 同键同内容重放，回执全等；两位外部提供者各查两把键均 404，无业务数据，发单人再查仍一致。按租户、客户端、事项核对仅两个不同 PREVIEW 回执。供给仍 409，`NO_MATCH`、两条 1 文固定兜底，零授权、运行、扣款、托管和交易。浏览器、worker 均退出 0，审计失败 0，未验事件流和地图。`site168.log` SHA-256 `cc1110587eccd8d80cbc61092b03f423090b4e51bdfe4c649e903a4fa253d587`，`events.json` `b7baca6b45c192c1dae36b4fca33fb9ad9f0ccf5c1b5f0ae2bf32d96d9ba4e23`。
- 页面原来把预览查原的明确失效也当作未知，需要手动放弃。先在唯一原型 `web/prototypes/juyiting/index.html?scenario=ready&reset=1#home` → 分工办理示例 → 通知 → 分工办理 → 离线演示 → 预览超时后失效，核对 320/390/1440 查原、放弃、主动重新预览、确认超时仍只查原（`proto39a`）。再改 `useHallTeamDelivery`：仅查原预览 409 `PLAN_STALE` 且重读当前分工成功才解除同一键的待核对状态，不重发、不给旧价；换键、刷新失败及未知签约/授权/换人仍锁定。
- 控制器 `cff8bfbc`，Web `e53dd4e3625916fc537d74293341fb496ab68ac9` / tree `8ccb3b3d0e626c97c60ffe47be5ef22724054b8b`。39 批 34 个选择器 680 项通过，但缺 36 批的草稿、组件、密议浮层和原型四套。40 批以同版完整恢复 36 批 38 个选择器，指定 worker `cyf-team22-1231-40-web` 约 53 秒，781 通过、失败及待执行 0，仍有四条 TMX 预取警告。回环配置、制品与 636 个包内文件核对通过。包 SHA-256 `6f35dd9b55b677138c160ec30713d9752366db2546b262e2629bf032595dfa5b`，清单 `f259f7f692bff7cb93b5d7cf95bd4e779c7b39d5ce92103ef5ef308df5e30a8b`，报告 `86a50ae548f12fae0e700004bf25b77ce007eccd2bf1fbb5c64e18302084b55d`。专项非 FULL，未安装。
- 169 批：API 38、Web 40、Runtime `67c8fae4` 独立空库重验 168 批。推荐预览已由服务端提交，回环代理丢弃响应；320 宽浏览器只能查询或放弃预览，手点查询仅一次同键 GET，返回原回执，恢复两个输入、未自动重提。随后主动手选另发一次。补充 HTTP 重放和外部隔离仍过；两次浏览器预览、两次补充重放，库中仅两条 PREVIEW 记录。报价仍仅一个批次，两人在线、供给 409，单人 `NO_MATCH`、固定兜底各 1 文，两个团队预览均不合格，无执行和资金变化。脚本异常与审计失败 0，浏览器、worker 退出 0，事件流仍拦截、未验地图。**原包只覆盖无可用报价的查原 200，不证明已定价预览失效 409 的完整浏览器链路或履约正例。** `site169.log` SHA-256 `3bd85eaa2b3c45aafde2f1d69570336cb34e2a619043a720289b0704b7bf10bf`，`events.json` `933b119bf2b512224ebfddac019b0f26300b7b5fcfa19d93618f8233046a49f4`，`second/recover.png` `e3c8a5c52d18326d02e29dcf1c6b6b73a0e7c44d599c39197c8727ef8a101dea`。

## T22-JOIN · 2027-01-01 · 同单实算竞签、预览失效和已签查原

- 37 批在 35 批四例之外，普通单经 HTTP 确认范围（任务版 0→1、需求版 1→2）后，以合成三样本组均价 7 文与团队 160 文再做四例服务层竞签。独立 MySQL 事务，先签已写入时另一方进入同一任务加锁方法。提交时另一方拒绝（团队 `PLAN_STALE`、单人 `BAD_REQUEST`）；回滚后另一方能签。重放胜者不重复预占、托管、授权。单人胜剩 1993 文，仅一条该报价的 `ACTIVE/WAITING_EVIDENCE` 样本；团队胜剩 1840 文，不留单人样本。复验 `indexedOrdinaryPricedTeam` 双外部受控交付及测试分账 96+57+7。非原包履约、真实计量或进程崩溃测试。
- 38 批审查发现 `TeamOperations.replay` 丢失任务版和需求版比对，文件、候选和价格未变时可能重显旧价；旧确认已有校验。仅对可报价 `PREVIEW` 复用现有资料事实补比对，无新增查询。集成用例改版前 GET 原键取回同价，改版后查原、同键重放和旧确认均 409。独立过期用例将有效期设为 3 秒，实际到期后同三项拒绝，零交易、零预占。新报价签约再到期，服务查原及 HTTP 同键确认返回原回执，余额 1840，仅一笔交易。另验撤回供给后重新批准不能复活旧预览。
- 两批控制器 `cff8bfbc`、Runtime `67c8fae4`，指定 worker 计划、预检、依赖与分层、串行构建、fresh JAR、制包与证据回传通过；两次均超热目标 300 秒，未超 600 秒。独立 ES 均已核停。下列哈希依次为 JAR、包、构建证据、`TeamDeliveryCanaryTest` XML（SHA-256）。
- `cyf-team22-1231-37-api` `25cd33d8ada2fba1229c99c793c489b917ef0be3` / tree `e89a3a2a8a171fe07c12249319236d7a6c8d5a73`，405 秒；报价套件约 287 秒，含团队 26 项约 263 秒。33 类 351 通过，失败、错误、跳过均 0。`62ab5d7f88e0083b6db95a3cd7b57fa190a3759a5cab6c2aa24f2f558b50b305`、`b8202bbd4db56358df3d1d546bc615c8febda16570c877f710c07a26c5415802`、`7599ab4e741e2c6705551a248d29d865f08c3b93c89c20ce0d9bf24799fd6614`、`a7ac8ddc9f880175f3fbef081dfa815f7c8cf6e976fcf2af1fadb55347f1ef9d`。
- `cyf-team22-1231-38-api` `b31acfd2f98282676ccb22fa1688231a1431c7d3` / tree `19939d9193f3bc5083b36427ea18d71a740a3337`，471 秒；报价套件约 339 秒，含团队 28 项约 285 秒、`TeamCoreMySqlTest` 24 项约 29 秒。34 类 377 通过，失败、错误、跳过均 0。`458c64844abcf5fcc1998b94351260d5a53ba8fe22198e4b5acc99d07e229dca`、`e8a30fa4df53a08bb8adf5026979fbbace9035cb2d1aa13510384478b07d6d04`、`755fb1ef5f39544ff7a69f6a829bd1c6e4dfa892fe81688bf064ae6589d21318`、`5e6bc17c16aa7af3e9a6b48e434aba6d64e4ee6b402dafd15179fed2e14e73ca`。

## T22-JOIN · 2027-01-01 · 交付范围空态与原包浏览器 163 批

- 155、162 批的普通新单有两份固定报价，但服务端返回的可选范围是空列表；旧快捷入口仍打开无法保存的弹层。现在仅在显式读取后区分空列表和暂不可读，就地提示，原入口可重读。无需补填，不以价格或推荐状态猜测规格，不改变已有选择和报价。普通描述可保存，待核实写入优先查原。唯一原型 `web/prototypes/juyiting/index.html?scopeState=empty&reset=1#home`（`error` 对照）→ 办事 → 输入需求 → 开始办事 → 确认交付范围。`proto36a` 320 截图有前一保存提示短暂覆盖，`proto36b` 等其消退后核对空态、失败、恢复和描述编辑；正常确认流程六种视口通过。仅验本次变更的三个原型摘要。
- 控制器 `cff8bfbc`，Web `ab6c56c6e63b00cbec4110f00e1db3e7d9502ba8` / tree `0f2691d96af87dc5e5f2e4bcd1a0c0f9800d47ed`，指定 worker `cyf-team22-1231-36-web` 约 54 秒，776 项通过、失败与待执行均 0，含加载为空、503 后恢复、普通编辑、焦点及版本/身份切换。仍有 4 条 TMX 预取警告。回环配置及包内 636 文件核对通过，未安装。包 SHA-256 `9211500d1d6e1feda0c92fef0098dad19d01f44fa6c3e8290b6c6f6ba12a8f57`、清单 `92da210d59695caecfc616d715b3050f362b103d96bcea009f9d59e160c57e93`、报告 `e3f2a242b05d9cf8a33dd4520bcc2d43b032a2b1a6fe8cfdaa5d79acd252b5d1`。
- 配 API 35 批原 JAR 和 Runtime `67c8fae4` 独立空库复跑 162 批的 PKCE、两份上传、丢回执原键查原、同单精确准入、两位外部上线、另单和非本人拒绝。浏览器只读一次范围、无修改请求、无弹层、焦点回原按钮；320/390/1440 提示均可见，保留未选中的两张报价卡，取价总计一次。供给仍拒绝 409，`NO_MATCH`、各 1 文兜底、推荐/手选预览均不合格，零执行授权、运行、扣款、托管和交易。浏览器与 worker 退出 0，审计失败 0；仍拦截事件流、未验地图，非履约正例或 FULL。`site163.log` SHA-256 `2d2faa950585ea7d0792ada5b64ce2d86755d4436d3de97945f44399572adb92`，`events.json` `f68c779abb3a295c49ffd60e76906d3465989c76822c6dc71551096bb92b92af`，`second/empty-scope320.png` `976e4ca90e3a8d56943902075fefc7392a5d736e039eba20e62d8ec46d0fbccd`。

## T22-JOIN · 2027-01-01 · 162 批预检缺项对照与原包浏览器

35 批 API 原 JAR、31 批回环 Web、Runtime `67c8fae4`，独立回环空库。用应用 DML 身份执行候选 `grey-preflight.sql`（SHA-256 `76704debeb5afe6e72337d2f8db57378f8cd71dab8ad7922b22de860fc34d983`）。先用 155 批同结构，恰好报准备表 `MISSING_OR_INVISIBLE`、解析视图 `MISSING_OR_INVISIBLE_VIEW` 两项；由独立库初始化工装接续原版准备表和 V2 视图脚本后 0 项，应用可读空视图。原包登录新单报价后，应用身份按本租户、客户端、事项从该视图查得两条不同报价，快照均非空。未开启任何新业务权限。

同批复跑 155 批的两份上传、丢提交回执后同键查原、同单精确准入、双外部上线和浏览器空范围回焦。仍是 `NO_MATCH`、一次批价两条 1 文兜底、供给确认 409、推荐与手选均 `NOT_ELIGIBLE`，钱包 2000、授权、运行、扣款、托管和交易均 0。浏览器与 worker 正常退出，审计失败 0。只证明报价读取与负例，不是原包签约、真实实算或 FULL。`site162.log` SHA-256 `9b6b48db8dccdc6e9b4feb07d29accc90c8585c75b96918ec16b29a6e39c8eb1`，`events.json` `3bcf4015082d8360138b162aa71c4816a2d1583581bfc25f2fb8ace634990f50`，`second/empty-scope.png` `6c727dfd5485811882b667990c91a945afa4a0174b11af5a2fedd82f16b6b6be`。

## T22-JOIN · 2027-01-01 · 普通事项单人与团队签约争用同一笔授权和预占

- 34 批 API `5c3a406be` 报价套件 129 项有 3 项失败。团队先提交时单人入口被拒；其余三例进入 `TaskBillingServiceImpl.reserve` 后 MySQL 1146。原隔离库只用基础报价表即可生成单人报价，预占与重放却须经 `EconomyTaskBillingMapper` 的 `economy_task_quote_resolved`，旧预检未覆盖。与推荐没有技能证据、交付规格为空是独立问题。35 批在新建测试库复用经济域 `economy-task-quote-preparation-v1.sql`、`economy-task-quote-features-v2.sql` 及 `economy-usage-capture.sql`，不改业务、路由或启动建库逻辑。
- 新增四例 `ordinaryOrder{Single,Team}{Commits,RollsBack}Before…`，各自在空库经 HTTP 建普通单、两份上传、双外部上线、单人取价及推荐预览。签约争用在服务层，不新增单人灰度 HTTP 授权。先签者已实际写入且事务未结束时，第二线程进入同一任务根加锁方法，仍调用实际 DAO。先签者提交则另一方拒绝（团队 `PLAN_STALE`，单人兼容适配器 `BAD_REQUEST`，不是两边均返回 409）；先签者整体回滚则另一方可签。重放赢家同键回同一授权或操作号。四例各只有一条扣款、一笔预占交易、一个托管和一条有效授权；单人兜底 1 文后余额 1999、一个启动意图，无团队运行和分配；团队 160 文后余额 1840、一个团队运行及分配，无单人启动意图。非进程崩溃、报价过期、实算单人竞签或浏览器完整验收。
- 控制器 `cff8bfbc`，API `874afb304379483c794678236b1c73bc68829cb5` / tree `dc77f5c5bf88cbd44b634da01facda8ab0559a33`、Runtime `67c8fae4`。指定 worker `cyf-team22-1231-35-api` 计划、预检、依赖及分层、串行构建、fresh JAR、打包与回传验真约 366 秒，超过热目标 300 秒，未超 600 秒。报价套件约 255 秒，含团队 22 项约 225 秒。33 类 347 项通过，失败、错误和跳过均 0，含 33 批同单实算转团队验收复验。独立 ES 已核停。JAR SHA-256 `fb6ed20c44826c13990fb13f6d33d9583bb579e60a4ca34ecda85c898c65a845`，包 `4c3e15829fca86a5fe633d600bab8c1e92dc7698828d46f80ca1c168fb849b36`，构建证据 `a6361f2ff7c72901f345104841c0957a49816916ebe34b3d383650b98d996868`，团队 XML `ec2b3e9c0d0b39208a77f057c6716d595b3d1d6133471305619b37fdf3ff0527`。本次构建使用当时固定的旧预检，新增预检另验。

## T22-JOIN · 2027-01-01 · 155 批原包浏览器核实空交付范围

API 33 批原 JAR 校验、Web 31 批回环包（保留其控制器 `7a62fb4b`）、Runtime `67c8fae4`。独立空库、两次 Chromium 登录 PKCE、同单精确准入，复验 146 批两次上传、提交丢回执查原一次、外部上线、另单和非本人拒绝。新增从未选人报价卡点「确认交付范围」：`GET /agent/tasks/{id}/requirements/edit?includeScopeOptions=true` 返回 200、任务版 0、两份附件、`scopeOptions: []`，无已确认范围。页面正确聚焦空状态，保存禁用，关闭回焦且两张报价卡仍未选中，无提交和二次取价。当前页面仍显示不可保存的按钮，不能指望用户通过补填描述生成规格。

两外部在线但无能力依据，`NO_MATCH`、两条各 1 文 `FIXED_FALLBACK`。供给确认 409，推荐与手选均未找到合格组合，零执行授权、团队运行、扣款、托管和交易，测试钱包仍 2000。浏览器与 worker 均退出 0，未见脚本异常和审计失败；事件流仍拦截，未验地图，非完整站点及履约正例。`site155.log` SHA-256 `db63eb31ef13c4135bb3113737854e2ebadd358a89d448876ca28f344aad6991`，`events.json` `5be9ad0f8e01e2da8e0c295fe543f7448e7de25ea6613b49f102f5e01bdf1513`，`second/empty-scope.png` `c33c1c017d1c5fa61b214a5f31648b9af378173488b037c63449323fe7656940`。

## T22-JOIN · 2027-01-01 · 同单从确认范围、单人实算到双外部团队验收分账

- 32 批 API `520464640` 失败：报价套件 125 项有 1 项失败（含团队 18 项中的 1 项），`chooseTeamAfterPricing` 末行预期 `economy_task_charge` 为 0，实际为 1。核对 `TeamBillingService.hold/close`：团队与单人共用扣款表，团队终态以预占交易号关联。不能把团队记录当成单人重复扣款。33 批仅修订集成测试，不改账务逻辑、数据库或准入。
- `indexedOrdinaryPricedTeam`：独立 MySQL、ES、两名不同外部提供者、合成安装与成本样本、离线向量和受控执行器。普通 HTTP 新单初版有手选预览，确认范围后任务版 0→1、需求版 1→2。词法降级和混合检索均命中公开技能，单人从固定兜底切换到已发布组三样本均价 7 文，另一人能力不符无报价。旧版确认和预览均 409，未签约零扣款记录；按新版本重新推荐团队并签约，同键重放仍仅一笔对应团队报价的 160 文预占。
- 两人执行、裁决、合稿、交付及验收重放后，同一预占号、报价和付款主体只有一笔扣款 `CAPTURED`，关联一个团队终态。钱包 2000→1840，两名执行者分别收 96、57 文，平台收 7 文，共 4 笔交易。并非实际供给、真实计量或并发竞签验证。
- 固定控制器 `035b1502`、API `e9cb5f43726aecbac49b54d35c5cd69a9f077c51` / tree `9ba668fe998308f5a16770d7a89b7272182092ca`、Runtime `67c8fae4`。指定 worker `cyf-team22-1231-33-api` 计划、预检、串行 Gradle、依赖及分层、fresh JAR、制包与回传验真约 331 秒（报价套件 218 秒，含团队 187 秒）；超过 300 秒热目标，未超 600 秒。33 类 343 项通过，无失败、错误或跳过；新用例 12.405 秒。独立 ES 已核停，本批不包含常驻索引专项。JAR SHA-256 `5358e31f31f7e5faa854ca7e18fdb2d73c98845bad8140a284da8504034235b9`，包 `d47e988b1ed770e12cf5034c49a66c3b6d1b4951f5790f7a7cc249c12168af1f`，构建证据 `b0c79add0d6109bf776d93c17370043552356be0f609f2bea475766dc3a66c09`，团队 XML `09b5bc90c13eff41e64080fbb27b1355648b4d52d45f5878502270d2c0932f79`。

## T22-JOIN · 2027-01-01 · 普通新单同单推荐和手选预览、移动端精简

- 144 批按 143 批隔离身份只读核对：`bwrap` 创建 namespace 返回 `Permission denied`；系统启用 AppArmor，非特权 userns 限制为 1、clone 开关为 1、最大数量 23821。证实执行前提不满足，不能单凭这些值归因于唯一策略。未调整安全策略。`cyf-team22-1231/status144.log` SHA-256 `a350cf56295cfe0aa52065b3a911a51dd422ce4c17d0bb38fd787692dcbf025b`。
- P05 原型 `web/prototypes/juyiting/index.html?scenario=ready&reset=1#home` → 分工办理示例 → 读书会 → 开始办事 → 分工办理 → 调整方案。`proto31c` 在 320、390、1440 核对收起、空格展开、手选、回推荐、授权和退出。原型入口、脚本、样式及规格摘要相符；完整旧清单另有六项既存差异（armory-draft.js、armory.js、made-tool-preview.js、pages.html、tool-sheet.css、workbench.js），未改写这些文件或为其背书。
- 固定控制器 `7a62fb4b`，API 27 批、Runtime `67c8fae4` 不变。Web `1df187c76c402173970dda63cd0739d9db43469d` / tree `a161343af640ee6b1a4195f7fd8e0eaa9a31575e`，指定 worker `cyf-team22-1231-31-web`，约 59 秒，774 通过、失败和待执行均 0，仍有 4 条 TMX 预取警告；回环配置验真，636 文件逐一核对。包 `ec0ff3911e7cf6eefff42063e48f9d1f5ced3ded3a60e9afa6791c13c480514b`、清单 `76d4b275b09078cdcebbb308c609af8cc9815ddba2cfe9b5eab73103a53534d9`、报告 `10d93b10340add598e1bf57fd2d3593ee2a35c7c99acf4d8e437659c3491aa41`。仅测试，不安装。
- 145 批手选断言用外层 fieldset 误计自动替补，未发第二次预览，保留失败；146 批只改工装，分别限定两个岗位锁和替补复选框。独立空库按 143 批双浏览器流程上传两份 v1、丢弃提交 202 后按原键查原一次、同单重启精确准入，另一单与两提供者仍拒绝。三宽度默认预览可点击、无横溢，键盘展开均为「请系统推荐」，授权预算和期限可见。两人在线但供给确认 409，推荐 `NO_MATCH`，单人仅一次批价、各 1 文兜底。团队推荐无指定、无锁，手选两位不同外部人选、各岗锁定；两次资料一致且未开自动替补。切回推荐保留并显示两人，无第三次预览。两次 HTTP 200 均为 `NOT_ELIGIBLE`，无方案与总价。钱包 2000，执行授权、运行、托管、交易、分配和要约均 0。浏览器与 worker 退出 0，审计失败 0。事件流仍由工装拦截，经济能力及日程 403，验收上下文 403/404，未验实景、合规供给、实际计量、履约正例及 FULL。

`site146.log` SHA-256 `ace6d8216eaa5dad44f81a072aa629fd33032be2f20a9e17c5600f6adf2b7d52`，`events.json` `7aa5a16919db6490a6863277014faf17ea2d4a3276bbbaf924042cf2a7618c70`，`second/default320.png` `3d19c37288804a67437cf847ca815e3ae3e343b22d9069ac62e994838a6a567b`，`second/manual-refused.png` `17fdfa7e4b1c8ff176749c3d5473000f77f8da7adbbf7c224440bfcdf15f85e2`。

## T22-JOIN · 2027-01-01 · 同一浏览器新单：未准入到精确准入、双外部与推荐分工负例

与下节 139 批相同构建输入，另起专属空库。140 批控制端中断（退出 143，worker 写管道失败），确认对应单元已退出；不计通过。143 批改为原句柄长等完整退出，两次全新 Chromium 上下文各走登录与 PKCE，未填充登录态。证据在 `cyf-team22-1231/site143`，测试代理只转发本批操作，不接外网。

1. 无提供者时，浏览器新上传活动初版、变更各 v1，经草稿提交“帮我核对活动通知”。服务端已返回 202 后工装模拟丢失，页面只查原一次，原键、原回执、任务 1 一致，未再 POST。空候选 `NO_CANDIDATES`，团队选项 403。核实两条 INPUT、唯一操作，无预占授权，未用接口预置该单。
2. 原库存储不变，私网实例只给刚核实的任务号启用团队名单。重开后查原回执一致，发单人读取 `team-2` 选项 200，任务版 0、需求版 1、两文件名、标识、版本和摘要逐一相同。对照单未入名单 403；两位提供者读原单选项与编辑 404、原件不可读。二人各自注册上线、开启外部接单，但离线隔离条件不足，分别确认供给均 409，条款未变。
3. 发单人重新登录，从最近事项打开**同一单**，选项 200、2 人在线，单人 `NO_MATCH`、一次批价均 1 文兜底。浏览器“比较分工办理”选择通知正文与依据、指定初版和变更单，推荐分工预览 200 但 `NOT_ELIGIBLE`，没有计划、总价、签约或授权招募。钱包 2000，执行授权、团队运行、分配、托管、交易、团队能力和要约均 0。两个浏览器阶段的事件流仍被工装拦截；经济能力、日程来源 403，验收上下文从 403 到 404，不算验收通过。浏览器及 worker 退出 0，审计失败 0。

`site143.log` SHA-256 `26b0cab4ae080b492d7f6ef148e47f6ee7c4ece12fe6e3edd14afc4a9b30aac0`，`events.json` `a1be69550a9557e3164b2e7009c9eaff1bf838e67e632cf9c3e34448d44bfde1`，`first/prepared.png` `8d4546902bf5ed7a0040eb41c438f47a98e6f803b035e2b9b99c233c16ae83d4`，`second/preview.png` `4b51dbd406fc08513489b8eb75c03f283c3233e61572a105364a7d9867b45548`。截图另见推荐模式空人选选择框、锁定与替补设置全部展开，待简化；未完成真实技能供给、计量或可执行团队正例。

## T22-JOIN · 2027-01-01 · 双份上传、提交查原和窄屏操作区

控制器 `ae2f2ee2`、API 27 批原 JAR、Runtime `67c8fae4` 不变。原型 `web/prototypes/juyiting/index.html?scenario=create-unknown&reset=1#create`，`proto29a` 先验 320、390、1440 的新单、密议开关、输入保留、核对及详情。29 批 Web `4372edf8` 测试通过，但 138 批浏览器在 390 的资料操作仍检出 1 处遮挡：普通新单打开的是嵌入详情自有标题栏，不是外层面板。保留失败；30 批改为详情动作插槽，仍只挂一个密议入口。

- Web `7767fff3f20b940d2185f79f4d8260e26ad42181`，tree `1983e239d4c6927870d62e2caec80ded54d0c797`，指定 worker `cyf-team22-1231-30-web` 约 55 秒，772 通过、失败和待执行 0，含草稿、密议及原办事协作选择集；测试仍有 4 条 TMX 预取警告。回环配置同 28 批，核验全部 636 文件。包 `df9fc3a458d0d6b730944e61530b81eb6970a01b073b43e5262565129625c8dc`，清单 `48c590bca0557b92d9fc545a5c50d88c165ddb2fe9461373a5acda9693d1f0e9`，测试报告 `a7769875b46fd10f0bc32ff9295c457487bb0a6678003878221c15bb75af833c`。不用于安装。
- 139 批非 root 沙箱 Chromium 回环登录并发“帮我核对活动通知”，用文件选择器添加两个不同文本。上传各 201、COMMITTED、v1，逐一验文件名和 SHA，核对草稿及该单两条 ACTIVE INPUT。草稿 201、提交 202 后工装丢弃此成功回执，给浏览器空 451（非业务拒绝）。只见待确认与核对操作；点击一次按原键 GET 200，回执完全一致，只提交一次，打开同一任务 3、版本 0。不是直接建单接口。2 人在线、推荐 NO_MATCH、仅一次批价，两人都是 FIXED_FALLBACK 各 1 文；手选换人未确认，钱包 2000、执行授权、团队运行、托管与交易均 0。团队名单只含准备单，浏览器新单选项 403；经济能力、日程、验收上下文仍拒绝，事件流仍为工装拦截。
- 139 批输入在 390、320、1440 切换后保留；已选详情 390 和 320 标题栏各一个 44×44 入口，中心命中，按钮重叠 0，无横溢，宽屏恢复浮标。截图人工复核；不含实景和 FULL。`cyf-team22-1231/site139.log` SHA-256 `e2780c04591d96daf7d087677cdb5312bcbf5c44cae602b4931c2b28f79d8283`，`site139/events.json` `16989636a37113ae475e71427e167c2647d2351b3ab4a17cd5133fb59a9e1967`，`result.png` `6551a5a4c5ec4e450e379f2c54520e72d077d5c4482698081c387bac2da9b906`，`narrow320.png` `9ff28c138a09ecb66d646e99bc2a6bee97a96370f316d4fc6a3d1dba6e4525fa`，`narrow390.png` `64768497745dbcfcc4071fc7566064d86e2e6e53bab4d7a0fa9b60af44813932`。

## T22-JOIN · 2027-01-01 · 原包浏览器登录、简短需求建单、双外部手选与批价

主仓 `ab81c760`，API 27 批原 JAR `2e59778eb681dc523546632f085e07960ef4db2318c3d55137834ad8c2756ab5`，Runtime `67c8fae4`。Web `0384ab6e` 固定 tree 与 26 批相同；28 批单独指定 `127.0.0.1:18142` 同源、测试 OAuth 客户端，指定 worker 重新测试 671 通过、生产模式构建、打包和回传验真约 51 秒。包 SHA-256 `14a8db1a09abd8ef151c15afbe498f382f89d234328d638ac48b2c182403f82a`，清单 `7e2f1e54305a637eed64d9ce895d8929f93f09711af534dfbd122dc5b9a00236`，测试配置 `6500152e9b5039259642593b5f929faef998b46f6423ab411680efa0451161b3`。核验全部 636 个文件（305 个 public 经固定 Git 对象逐项比对）；实际页面加载其中 24 个，未测实景地图。**测试专用，不安装。**

- 控制端非 root 沙箱 Chromium、新建浏览器上下文，固定同源回环静态站；仅指定测试操作经私有标准流到 worker 独立网络回环原 API，未注入登录态或伪造业务响应。登录表单、授权码 S256、换票、本人信息均核对。每轮独立空库、合成用户。`/economy/events` 被测试工装拦截（451，不是后端拒绝）。经济能力、日程来源、正式验收上下文、未入团队名单新单的团队选项各 403，不据此放开权限。136、137 的团队准备单与浏览器新单不是同一单。
- 134 批工装漏列草稿提交，命中工装 451，未建单，页面显示 `PROTOCOL_INVALID_RESPONSE`，待优化异常提示与查原。135 批只对本次创建的正式草稿开放测试提交。办事 → 提出需求 → 只填写“读书会通知核对” → 开始办事，草稿 201、提交 202、详情/候选/推荐 200；页面无可选承办人，`NO_CANDIDATES`。一份建单操作、一份元数据、一个任务，无资料、授权、团队运行、托管或交易。`site135.log` SHA-256 `2dc44aca99619d257cf2fe6ac5daa20ee4b252243c5ce62a7f5e730f15c530c4`。
- 136 批选人后列表按设计收起，脚本仍读取已卸载的卡片，断言失败。137 批改验收起、已选人、重开选择标记、再换人。两名外部提供者分别注册、接单；从浏览器另发“帮我核对活动通知”，未手填标题或选材料。草稿 201、同草稿提交 202、回执为 TASK、版本 0，无执行。新单候选 2 人在线，推荐 `NO_MATCH / NOT_NEEDED`，一次批价均 `AVAILABLE / FIXED_FALLBACK` 1 文，未默认选择。先后选两人，不触发第二次询价，未确认承办。新单无输入，测试钱包仍 2000 文，全库无执行授权、团队运行、托管或交易；灰度实例已退出，审计失败 0。1440 切换至 390 和 320 时页面与报价未横溢，但截图发现浮动入口压住 390 的资料操作、320 的取消按钮右侧，**不能报窄屏无遮挡或 FULL 通过**。未测真实技能供给、成本实算、浏览器签约或执行。
- `cyf-team22-1231/site137.log` SHA-256 `cbd8d6e4845dbe153f9ed7e8b848c8e54d9b21ea3c48d062d686ba9a126a6e1d`，`site137/events.json` `384d2de18ea57758e0f306f1b516a9bec84649a26903f042a6c31d4e4e748f5d`，`cards.png` `fa0c39dc8d8d5b866fe9e89ddf31ad719cefc927c2d158d9fa4aa120c2a0e41c`，`narrow390.png` `0e9e6bb0b758193971cf838f6e2b1632107582c78e7d3bfa51f4438f8002ef6d`，`narrow320.png` `91689dace8d21df2ce01c5376fa8153ef8235f0625d3ba53eaddeebb44953560`。

## T22-JOIN · 2027-01-01 · 从技能管理安装到外部候选、索引用途与独立报价资格

`cyf-team22-1231-27-api`：API `db503e05805ac8343038503276046305f756d01f` / tree `00dababa3458a505ff11d2f6a8b5d1fb514e9177`，Runtime `67c8fae4`，控制器 `2e5b1472`。仅加强两个技能事务用例，不修改灰度准入或生产实现。

- 专有 MySQL 夹具走安装、升级审批、变更与回执服务。第一版已安装可引用；升级第二版后，已登记成本和安装授权不能代替当前通道。绑定到持久身份校验服务后，外部候选与索引修复读到同一新安装及版本，证据键和摘要均更新；指令类用途可引用，不宣称是可执行工具。不同提供者主体读不到，断开后撤下。单独撤回报价规格会撤下新报价依据，已安装用途仍可引用；另例通过管理命令停用后，旧目录尚未刷新也不再可见。身份与岗位授权、目录和命令回执仍有测试替身，非灰度分区实际安装或设备注册。
- 同批另跑 18 个团队 HTTP 集成用例（约 189 秒），含常驻索引、普通新单双外部推荐到测试分账和取消；不与上项拼接成原包正例。指定 worker 计划、预检、串行 Gradle、分层、fresh JAR、制包与回传核验共约 333 秒，超过 300 秒热目标，未超 600 秒。33 类 343 项通过，失败、错误、跳过均 0，独立 ES 已核停。JAR SHA-256 `2e59778eb681dc523546632f085e07960ef4db2318c3d55137834ad8c2756ab5`，包 `d3fe22fab944ead543086c9ec025d18a6b20492e63672864645d369b13ee4674`，构建证据 `5aaaad13703266b9b2ae277fd249a4ecb74d7a489f4fab94ab19d8e3ee18feb9`，技能事务 XML `d71a1b8f9a315801f45f9834d42833bb514a26c2c08abacf9e78616335e87f68`，团队 XML `ab25a30208ed9c6fc78cdf49a831eb54b7716fc90bf27bc5f9ae77ac9c3b0a61`。

## T22-JOIN · 2027-01-01 · 新单返回、取消确认与草稿组件身份

Web `0384ab6e30e0a50bb705c8a82d59f44ad65ddb72` / tree `4081f208455b8da2365b8f7ef82ea7109b15f103`，控制器 `3486fc197a4d3f6814df3105741cba7d04f386dc`。23 批虽全绿，仍有 220 条 Vue 告警。24 批补齐挂载依赖并断言返回无告警，667 通过、4 失败（横竖布局 × 多媒体开关），同一草稿代次 0 与同层条件标题的编译器键 0 冲突；未据此推断丢稿。原型 `2f2f8555` 先验 390 直达起草后返回、1440 从列表进入后返回，无横向溢出，`draft24back.log` SHA-256 `caa775ffff2734c8b43734fde078c779fd8afe5bec452930787868c0cf57c45a`。

正式与私人草稿分别采用带前缀的代次键，不改交互。实组件检查返回原列表、保留搜索词且不派单；测试挂载用弹窗替身验证取消不提交、重开确认只发一次。25 批源码传输中断，未进入测试。`cyf-team22-1231-26-web` 从只读对象与差集重建独立干净快照，重核全对象集、commit/tree，指定 worker 重新测试、生产模式构建打包、回传核验约 50 秒。70 套 671 项，失败、待执行、跳过和 Vue 告警均 0；Node 相对 URL 地图预取仍有 4 条日志，不代表真实浏览器地图已验。包 SHA-256 `ad4e120793a37d09b8d9cb9ecf686fe8ab50f63c3ff5b7e48e29ec5b1faa5285`，清单 `bb759eef7c7c43ed9bd69d31145c1382a0b2e6fcad5a3c8489aecd52bf06dc2b`，报告 `a48152cb5fbf42ce6dfa493dad4ad11f1efc26327b78a7f37349f23dc4ec84f3`，测试日志 `dd48d2837b03251d76158a15bbff3b94879ebd7eb2058546158aee21a990fb0e`。未验整站或发布。

## T22-JOIN · 2027-01-01 · 原包索引对照与成本报告结构预检

主仓基线 `868cdb7d`；沿用 119 批 API 原 JAR、Runtime、三合成账号方案及独立回环隔离，不改分区准入。`team124.log` SHA-256 `a201761c582b7f48e11ec11f6fcbc0a7ff8cc18baab2cf3a8be4f7d15d0169a9`，`team126.log` SHA-256 `e522c7ab498df58f4b4af6b5d2a7ad2964b96a66d79a1de8ce8002ad2cff1090`。

- 两批均复核 ES 9.3.0 的 1350 项二进制清单、同一私网内的空索引和原映射读写别名，未调用模型。显式启用队列及索引、测试巡检周期 3 秒，两条巡检各观察到 3 个不同下次执行时间，声明和技能任务分别 2 行、观察时待唤醒均 0。ES 无 ERROR；每批 30 条权限异常均为未使用的 `repository-s3` 读取配置被拒，未放宽权限。两实例已核停。
- 126 批目录中 107 个非系统角色均返回空本领，无分区自定义角色。发单人带两份 v1，两个提供者各自另发同标题纯文本新单（只有本人名下 1 名和外部 1 名），三单均 2 人在线、`NO_MATCH / NOT_NEEDED`，无能力文档；发单人读两位提供者新单候选均 404。原单两人仍各 1 文兜底，手选和推荐团队签约前拒绝，无预占或执行授权，钱包 2000 文。审计 126 条，审计与调度失败 0。**证实空供给时的行为，不证明有证据时原包能写入或检索，更不证明实算。**
- 126 批复现同一空库原预检放过 `TEXT`，新[只读预检](grey-runtime-preflight.sql)（SHA-256 `89e8f73a311916e0f1b7b1610bbcd6e7e6b37669566383abd9588018de979803`）以应用身份查出注册前缺 7 列，旧 TEXT 单独报 `COST_REPORT_STORAGE_INCOMPATIBLE`，摘要与报告不可撤回报 2 项 `WITHDRAWAL_NOT_NULLABLE`，可空 LONGTEXT 不误拒。还原旧结构再按 API 原脚本扩列，62 份结构输入、`MEDIUMTEXT NULL` 容量 16777215 字节，三项预检均无阻断。仅操作独占空库；这项隐患会影响大报告，**不是空供给的成因**，未验证真实成本上报。

## T22-JOIN · 2027-01-01 · 手选人退出不自动代换，原包核查公开技能供给

Web `abee7fd639f1dc2f240227eddc6639e2d507e085` / tree `66eb474347aad08001daab1a370dea5387aef293`，控制器 `1a15a2b0468562c29140cac52b54e646a1cf0865`。22 批实组件 `roster23a.log`（SHA-256 `5156dc848d4054b2d7d8730ddb39c8d4d8bda8c0edf826ae9b19ad613b0a13e4`）复现手选 1 文的人退出后，新批次仅余另一位有依据的 13 文候选，自动切换姓名、金额并可确认，未派单。原因是有手选但未找到时继续走默认推荐。原型 `3d557d8f`（`web/prototypes/juyiting/index.html?scenario=assignee-recommendation&selectionLost=1#detail`，320、390、1440 宽）先验证，再改正式组件：同版手选或名册指定优先，失效时没有替代默认项，只保留当前人选供重选；当前名单恢复仍需新批次有效报价。沿原身份、权限代次和任务版次清理选择。

- `cyf-team22-1231-23-web` 指定 worker 构建、打包和回传核验约 54 秒，70 套 671 项、失败/待执行/跳过 0，含手选与名册指定退出及批价恢复。包 SHA-256 `fcb6600a4d1169be07fe5f43336b6c8eeefa1645713644d6e856c993724cd564`，清单 `86aad691fdfbd59969cf8c4ab568ea12f03949575b1fc4f41a226b0479f9ca0e`，报告 `c9fa3836142204754b01b606133df250b7784ff2e4b8b8c9debe4a8623cdfb9f`。`ui23b.log` SHA-256 `97dc3763582cefaab740f3e86fcd4610213fe7fcc44138f07f0bec9a4865140f`，同版 Chromium 复核：手选退出、原人恢复、再退出、用户重新选择，全程未派单；另重跑 22 批六屏报价恢复。外部子组件、候选和 HTTP 仍为替身，未验整站。
- `team119.log` SHA-256 `b4cf46c275593dbe1e0c59e58c8ac376bdfbe2cbb866a31569f1a14ca9db0cfa`：改用 21 批 API 原 JAR（`6f8ae23c44d07e5ef47c09ab8d42f9df8b4b7ac7527b19ea1ab77be1bbb80508`）及 109 批干净 Runtime，三合成用户、61 份结构输入、独立回环数据库，重跑 110 批负例。两位提供者分别用本人身份读取经济能力、技能目录及本人技能，6 次均 403 `FIXED_TENANT_ROUTE_UNSUPPORTED`。应用身份只读核对商品、版本、管理状态、安装授权、安装、权益、变更、报价规格绑定、技能订单九表均空，`agent.capability-skills` 启用巡检 0。两人接单后在线，推荐 `NO_MATCH / NOT_NEEDED`，各 1 文 `FIXED_FALLBACK`，非智能实算。团队隔离不可用，分别拒绝供给，手选和推荐均不可签，零预占、零执行授权、测试钱包保持 2000 文。118 条审计，两个阶段审计/调度失败数均 0，实例已退出。
- 只读归因：`MinimalGreyTenantRouteFilter` 未接入上述查询；`SkillMarketplaceService.available` 依赖 `SkillInstallCommandWriter.allows`，后者仅允许租户 0；`SkillInstallResultService` 还会复核包下载与结果的分区。`SkillCapabilityRepair` 需启用索引并从本节点目录取线索。当前没有公开安装事实，故推荐直接免检索；不能反推仅打开 ES 或更改需求描述即可命中。本批未放开技能市场、安装、真实计量或付费，不能代表线上供给、报价精度或原包履约正例。

## T22-JOIN · 2027-01-01 · 无匹配可手选，未选承办人也能恢复报价

Web `f1954453a82447ca9607365b1e8c21bf71c190ed` / tree `974c4dce355d8b2885bd00b9527ab0621c35f2f9`，控制器 `42a3d5af2b6645fbac614a4f6e46b1e61d6a02ef`。旧版批量取价失败时，所有卡重复报错，恢复按钮却依赖已经选人；默认推荐又要求已有有效报价。现在按原批次展示单个状态与操作，候选未选也可重试；已选仍核对该人固定价、预占与扣除时点。无依据不冒充推荐，权威空名单不展示空选择和确认。无新必填、无浏览器补价，不按金额猜测估算方式；未改接口、准入或授权。

- 先改 `web/prototypes/juyiting/index.html?scenario=assignee-recommendation&recommendationState=NO_MATCH&budgetState=ERROR#detail`（原型 `12915d72`），浏览器复验 320、390、1440 宽的重试，另验手选、空候选、无价、不可承办及默认推荐，原型变更的四份清单摘要已核对。`cyf-team22-1231/preview22b.log` SHA-256 `63345cedaa1de19d9487c531ff7c6740911b74423b79e16dfa87fc50047144cf`。
- `cyf-team22-1231-22-web`，指定 worker 34 文件、70 套 670 通过，失败、待执行、跳过 0，含未选人恢复批价组件断言。生产模式构建、打包、完整性及证据回传约 52 秒，制品留 worker。包 SHA-256 `986894534735f0b0e5f7f8f479e370a6190411b3521a067949ca77f484c6debd`，清单 `6054df70caec43eafee22a9962146c99ea0d1b6a0c7ba556a359b00102a60e91`，报告 `0b18f7cb80fc49d67db1be97e13fda41cfe80318ff5146582f9634d48f1fdd0e`。测试挂载未注册 var-dialog（正式 main.js 安装 Varlet），无效节点与重复键警告仍待整站复核。
- `ui22a` 末步误期望同版名单恢复后自动换成推荐人，实测手选保留。`ui22b.log` SHA-256 `62bcb67de0d06d29b5532e983f986f00d4d6063eb6dc0a8e6ca1ffa4a377c971`，同一版本区分原手选恢复与全新进入。Chromium 加载实际 BountyPanel、样式与 useHallTaskBudget，320、390、599、601、844 横屏、1440 像素分别检查未选失败和手选有价，按钮高 44 像素、中心可点击、卡片无横溢。验证失败原键重试、换人不重取、409 核对失败再核对和新意图、无价、能力不匹配、403、无人可选、手选恢复及新进入默认推荐，未触发指派。HTTP、候选数据、外部子组件和对话框是替身，不是原包、资金或整站验证。未合 develop、未发布。

## T22-JOIN · 2027-01-01 · 普通新单通过常驻队列自动建索引、报价与停用

API `7bf2764c7d27357ab513a8f0c1bfe117c4b31f71` / tree `f86ed337fd88578361f927629eeee3414ff3616d`（仅测试），控制器 `42019d04c922ae2e9a0fccc291a912d60239aee6`，Runtime `67c8fae4`。以往 ES 专项直接调 writer 并刷新，不能证明节点本地队列会自动发现公开技能。新增 `residentIndexedOrdinaryConfirmedScope` 复用双外部普通新单、合成公开安装及离线向量，用测试专有 MySQL、密码保护的回环 Redis、空 ES 9.3 及原映射。只在独立测试上下文启用 `jia.agent.capability-index.enabled=true` 并加快巡检；不改部署默认值。`SkillCapabilityRepair` 注册到现有调度，由节点本地技能目录给出线索，再查当前身份与安装权限。用例不直接调用处理器执行工作、不写搜索文档、不强刷、不改游标。

- 等自然可搜索后，版 0 短标题和两份 v1 资料走词法降级，唯一有公开技能的外部候选第一；确认范围后版 1 再等后台编码就绪，文档仍一份、离线技能编码一次、混合检索首位一致。未发布基准的固定兜底不变，三个合成样本的已发布组均价 7 文，另一位不可报价；停用后保留索引文档，实时重验撤回依据和新报价，旧键仍查原，未授权、未占款。不是实际商用定价验证。仅证明此测试装配的常驻巡检，非原包私网账号已安装或已启用索引。
- `cyf-team22-1231-21-api` 指定 worker 经 plan、Owner 预检、串行 Gradle、分层、fresh JAR、打包及回传验真约 329 秒，含 Agent 报价套件 217 秒（18 个团队集成约 186 秒）；超过 300 秒热目标，未超过 600 秒硬限。33 类 343 项通过，失败、错误和跳过均 0，独立 ES 已核停。与 20 批 ES 选择不同，不相加。JAR `6f8ae23c44d07e5ef47c09ab8d42f9df8b4b7ac7527b19ea1ab77be1bbb80508`，包 `5a2e3d72125aa59786a5b83bddecf073253201432a25c76726982a6a6a9251c5`，构建证据 `b2df05414f441c66e5ecbd59793ee6255e2e3db850c5b496ae26e024b4f700cd`，Canary XML `35e02257a4bacfaa44ce6ec3797ebd302e24a76c55fbf7144ab19870537c89f3`。

## T22-JOIN · 2027-01-01 · 团队供给前置就绪与签约前拒绝

Runtime `67c8fae4e53ae222d3931385d2e0206c68d96931` / tree `cc03d1451fd214a4e4783c14096adf87d909b563`，控制器 `c4fe922d6ce6c66bf2f7bfcd64e2dddd4a4e2450`。仅影响显式回环 `team-node-1`，不改变普通接单、服务端授权、收费、宿主权限或沙箱。原先在线且声明模板即可预占，实际子进程在领租约前就可能失败。现先用同一路径、空只读输入启动离线子进程，到就绪即关闭，未发 START、未领任务；同会话最多复用 120 秒，断开清除，执行遇隔离失败触发重新发现。失败的团队 GET 不带模板头，撤回当前声明；不把撤回后的空列表误报为可执行。传输夹具不再把非预期 PARTIAL 当成功。缓存期或网络中断仍可能有旧声明，探测不是履约担保，不替代执行前隔离、租约、准入和回执查原。

- 108 批：热通路多一次异步等待令普通页先返回，两个满队列的待办数为 15 而非 31；改为同步读取有效缓存，冷启动仍独立探测。另 5 个 UDS 测试因批次目录过长而 `listen EINVAL`，使用较短的独占输出目录，不改监听策略。
- `t22r109`：指定 worker 经 `runtime_build.py --plan-only`、原 34 文件及追加 team-node、skill-conversation 两文件、打包和回传核验，119 秒。944 项中 934 通过、失败与取消均 0、按既有条件跳过 10（非本次团队与混合发现用例，不计为通过）。含离线沙箱真实握手、同会话缓存、到期失败撤回、重连恢复、满槽续期、混合公平与恢复。Runtime 1.3.155 测试包未安装，包 SHA-256 `c6cb7e808ec546b0ec2635967e0532f56502215e9f88aec1e7a6a2a86e1848ba`，清单 `93254fc9b249ae237dd96642fd337810ceafada3eac2e21db7200750bf06456e`，TAP `420e8b4652251cc72d65c66df4d6d505baa6d9fc2a5425d43ab6658fcdf43a42`。
- `team110.log` SHA-256 `350117f6a2de784f2db14f55bece0eb7dc4b02d725a15d267655e0f1f24d3462`：14 批原 JAR + 109 批固定干净 Runtime 源码，沿用 105 批预检、61 份结构及独立私网动态用户。沙箱仍拒绝创建命名空间。普通 PKCE 新单、两位外部注册接单后，逐人核实普通队列 200、团队 GET 无模板头且 200 空队列、混合轮询 PARTIAL、单独轮询报告隔离不可用。两位分别接受供给均 409 `NOT_ELIGIBLE`，条款未变。手选、推荐均不可签，无计划号、无总价；无团队能力、供给、执行授权、尝试、分配、用量、收费、托管或交易，测试钱包保持 2000 文。普通候选仍为两名，单人无技能证据仍 `NO_MATCH`，各 1 文兜底。111 条审计，隔离实例退出。此批是负例，不是订单执行验收。
- 同一 Runtime 配 API `5973eb535`，`cyf-team22-1231-20-api` 在指定 worker 的受控集成环境经 plan、Owner 预检、串行 Gradle、分层、fresh JAR、打包及回传验真：33 类 343 项，失败、错误、跳过均 0。总计约 324 秒，高于 300 秒热构建目标、未超 600 秒；18 个团队 HTTP 用例约 188 秒，其中新增未声明拒绝、消费丢回执、暂停、委托替换四项共约 36 秒。独立 ES 9.3 已核停。JAR `12cc63048e68c64dc664f06c8c3055cb2e35731a359d9c59da722d67325e99b9`，包 `b2fe813eab13e557f90d7cf85a681748e6995b1b57c8e3e76e4eb53ffae365bd`，构建证据 `7fdc7861ff6043e490e801ac6a03d6438407147404993114c3ed8094fe31f42f`，Canary XML `78519c21a08971af418f659ea423bdc4142f81d9ae4633eac6b8f92bc5ec9923`。
- 20 批正例是 HTTP 集成，不是 110 批原包。`indexedOrdinaryExternalTeam` 复验普通新单词法及离线向量首位、下架后撤回、独立组队。`ordinaryOrderRecommendedExternalTeam` 的双外部新单走推荐签约、隔离执行、冲突裁决、合稿、交付、验收和 160＝96＋57＋7 测试账；另验五种归属、退改、取消、故障回滚和未决成本不重放。合成账号、供给与测试费率，非真实商用。原包动态账号仍须在有合规隔离条件的环境完成执行正例；未做整站 FULL、真实供给与计量，未部署。

## T22-JOIN · 2027-01-01 · 原包推荐签约、混合收件箱与取消

沿用下节双外部供给与 14 批原 JAR，固定 Runtime `1423a3f` 的 `team-node-1` 隔离测试器。各批空库、PKCE、两份 v1 资料、普通新单，仅放行该单与两名测试提供者。通过业务接口操作；不扩大灰度名单、不调整宿主权限、不移除执行标记。

- `team96.log`：按推荐方案确认，原键重取相同回执，测试余额 2000 → 1840，1 份有效授权、2 名已接受成员、1 份分配，常驻调度使两路 `CLAIMED`。混合发现四个 GET 中两个 503。`PersonalWorkspaceExecutionMapper.listQueuedConversationsByTarget` 的普通收件箱使用的 `conversation_provider_started_at`、`task_grant_id`、`task_grant_version`、`assignment_revision`、`business_scope` 均不在当时隔离库内；普通入口未预置待办也会执行查询。将这五列纳入运行预检，在新空库按固定 API 的 `v1_14-conversation-execution`、`v1_15-conversation-lease`、`v1_16-conversation-provider-start`、`native-v6` 补齐结构，不启用启动迁移。
- `team98.log`：四次发现均 200，但无 lease、两路仍为 `CLAIMED`。传输夹具退出 0 不等于执行成功。`TeamNode.attempt` 先等待离线子进程就绪，再申请租约。`team101.log`（SHA-256 `a9e953ae36c6168c0f2f730b6bb48c478951c9ed69dc4fd13e1c68522dbd80a5`）在相同私网动态账号用相同只读挂载与空输入启动沙箱，`bwrap: Creating new namespace failed: Permission denied`。该批仅复验签约、独立取消和重复取消，退款后余额 2000、两人收益 0、一个终态。不能把此环境当成可履约供给。
- `team103.log`：错误地断言取消后 `economy_task_charge` 应为空，末项失败。`TeamBillingService.hold/close` 共用这张表保存团队预占与终态，正确判据是只留一行对应推荐报价且状态 `RELEASED`，不额外收取单人费用。不得删除账务记录。
- **`team105.log` 负例及取消通过**，SHA-256 `2a25e4331cdd9818453b100d08f11f8164b278cd6072fd739a0a04f158feb0e3`。预检 `c98e996229ca6a56aff7ea2a3b0c7bb81ffe001beaae64457b80c06cf74ae8e3`，61 份结构 `2b9555b6f1fd801536a4a39115100f0488c4d7208df9654f39b9cce019a0d48a`，应用账号各阶段检出 30、27、12、11、8、7、5、0 个缺项。重走下节两人注册、接单和报价。66 秒 8 个游标推进，两名候选保持在线。发单人读他人接单策略 404；协办本人关闭接单，候选及推荐列表均从 2 变为 1，重开恢复 2。关闭及重开后尝试确认原团队预览均为 409 `PLAN_STALE`，余额未变、零执行授权和分配。重新预览后推荐签约，重发仍是一份授权与分配。
- 同批分别调用 `teamCanary.poll()`，逐人断言普通队列空、团队队列 1 条、都返回 200，结果均为 `PARTIAL`、处理数 0、`SKILL_TEAM_ISOLATION_UNAVAILABLE`，没有发起租约请求、没有用量，两路保持 `CLAIMED`。两位提供者代取消各 404。发单人取消两次同结果，两路均 `CANCELLED`，一条团队收费记录对应新推荐报价、160 文、`RELEASED`，两笔借贷平衡交易，一个释放终态，无 `TASK_FEE`，测试钱包恢复 2000、两人收益 0。132 条审计，服务及隔离单元已退出。
- **仍未通过正例**：模板声明和在线不能证明沙箱可用。需要在允许非特权用户命名空间的受控隔离环境验证 `bwrap`、执行、裁决、交付、验收与分账。不得关闭宿主保护或重放旧执行；浏览器 FULL 及真实供给、计量仍未验证。

## T22-JOIN · 2027-01-01 · 原包双外部提供者、新单候选与两种报价

沿用下节 14 批原 JAR 与隔离条件，Runtime `1423a3f`，不改注册、权限、计费或推荐逻辑。使用两个绑定到不同合成用户的离线测试身份（角色取本次目录）和测试钱包、测试费率、两岗审批；不代表购买、绑定或真实模型可用。没有直接写库设置在线状态、安装、接单、供给、任务或授权回执。每轮新空库，先走下节 PKCE 建单与非本人拒绝测试，第二阶段保留同一单、库和资料；只允许本单和这两位提供者。

- `team90.log` 缺 Runtime 的 WebAssembly 图像依赖，补齐原依赖并将导入预检前置；`team92.log` 两次安装、enroll、session 和注册回执成功，开启接单后虽有两名候选，却未通过在线断言。两次 `Agent registration unavailable at stage=durable_session_ready, failure=BadSqlGrammarException`。`AgentWebSocketHandler` 在回执之后才通知 `SkillInstallRecoveryService.sessionReady`；`AgentSkillInstallRecoveryMapper.pendingForAgent` 还依赖原隔离库没有的命令投递及发件箱。失败会撤销就绪并断开。按源码补两表并扩展[运行预检](grey-runtime-preflight.sql)，不跳过恢复回调。`team94.log` 测试器误将先于注册 ACK 的广播当注册后索引，改为核验关联 ACK 后再等索引和实际在线状态。
- `team95.log` SHA-256 `a4861aa54b9acd04364d2067278d37e86470524b4c345ebfc9c50b146d4b467e`。预检 `07e439b9d59ad61ea13d602e1a0cbefe94b08ab60dee4eb055ad847017147a55`，57 份结构输入 `8078e73f2d524683cd1f0da344650a6d9e753fb493cb27414155befdfd96e05e`。应用身份依次检出 25、22、7、6、3、2、0 项，原 146 表准确检出上述两项，148 表清零。两个提供者各自 PKCE 登录、创建安装并查原，Runtime v1 客户端独立 enroll、session，真实 WS 注册，核对接收方、会话及测试议事声明。注册后未开接单仍为空；分别开启、查原后恰有两名非本人在线候选。
- 同单普通推荐 `NO_MATCH / NOT_NEEDED`，列出两人但无公开技能匹配；两份独立报价 `AVAILABLE / FIXED_FALLBACK` 各 1 文，原键复查相等。两路 `team-node-1` 公布 `notice:1`、各自核对净额并确认后，手选和推荐预览均可签，分工相同、总价 160 文。此批不签约，测试钱包仍 2000 文，无授权、团队运行、分配、预占或交易。107 条审计，隔离单元退出。这里的 1 文不是成本估算，160 文来自两份测试审批，不是单人报价相加；不证明商业价格或单人技能推荐命中。

## T22-JOIN · 2027-01-01 · 14 批原包 PKCE、新单和精确名单组队入口

主仓 `cacf1890` 固定的 API `5973eb535`，使用 14 批原 JAR（SHA-256 `0e711f9e5d595e82d4e741fb3b1dda98737e7b0635902849e18f1b8bc2d3066b`），两份业务预检与控制器 `c9f70071` 逐字节相同。指定 worker，私网仅回环，独立 MySQL 8.0.21、Redis、私有存储，单个非零测试租户与客户端，应用仅 DML，测试发行关闭。每次从空业务库和三个合成账号开始。不插入事项、授权或回执。HTTP 表单和 PKCE，不是浏览器。

- `app65.log`：匿名请求 401，发单人授权码 + PKCE S256 登录，两份不同文本 v1 上传均 201/E0，逐份校验 SHA；只填“读书会通知核对”并引用两件，创建 201/E0。核对返回的 taskId、版本 0、需求版 1、两条有效 INPUT、唯一回执、无授权、预占或交易。零供给时空候选和 `NO_CANDIDATES`，不虚构价格。非本人候选 404，未入名单的团队选项 403。
- `app67.log` / `app71.log`：启动窗口可能先报 `OUT_OF_SERVICE`；等待健康 UP 后仍只有一个调度游标。`TaskSchedulingConfiguration.RuntimeEnabled` 独立要求 `CYF_LOCAL_QUEUE_ENABLED`，只覆盖调度属性不会启动固定租户消费者。仅第二阶段对本次私网进程明确启用队列，不改默认策略。审计写入缺 `CORE_LOG`，按实体名补齐隔离库结构。
- `app76.log` / `app78.log`：调度推进后暴露缺 `model_sync_installation`、议事发件箱等结构；补充运行时模型同步、议事、角色和办事结构。概览 HTTP 200 时“最近”也显示部分可用，查 `HallReadSql.privateItems` 还依赖个人执行表及 `execution_mode`。`app79.log`（SHA-256 `22e2d574c5461840336bcd35e00fad8fe0ac45879b1dbb496c67c1e48853a302`）补齐后原包复验：正式交付关闭时只剩待办任务 `FORMAL_REVIEW_UNAVAILABLE`；启用测试交付后最近和待办各三分区均 `complete`。本人资料、事项详情、交付范围选项读取 200/E0。角色目录 108 项不等于可接单供给。
- 同一单、同一数据库及文件根重启原包，仅将本次建单返回并核实的 ID 放行；不配置提供者名单。发单人重新登录、按原键确认回执，调度游标三次不同后 `team-2` 选项 200/E0，未签约，含 `notice:1`，两份资料名称、版本、ID、摘要完全相符。第二张普通新单选项 403，另两人各自登录后查首单选项均 404。
- 短时无异常不代表常驻正常。`app80.log` 跨分钟触发 `native.confirmed-sample` 后才发现成本样本表及议事步骤依赖不齐；`app82.log` 观察 66 秒，八个调度游标推进、通用任务失败数为零，但资产投影器另行报告 `execution_protocol_version` 缺列并停下。依据 `ControlledImageFollowupV3SchemaInitializer` 在新空库补该列，不打开应用启动迁移，不回填任何任务。将这些差异纳入[原包只读预检](grey-runtime-preflight.sql)；不能只看 HTTP 200、调度注册日志或通用失败计数。
- `observe84.log`：前述链路均可走通，但启动日志仍有微信缓存预热 SQL 告警，整次判失败。只为该空库补充 `wx_mp_info` 空表；不配置微信账号或外部调用，不作为团队准入条件。
- **原包复验 `cyf-team22-1231-grey-88` 通过**。工作区 `cyf-team22-1231/app88.log` SHA-256 `91335426dc246713e12f16dfb78bf137b9fdb6dba9534c4808f5f97ae1274a0c`；只读 SQL `361c70ea5c68777cc5274150bea2910d238fd7993dee8890e313f88c2d12a3de`，56 份结构输入 `4dbd474557081da0a83596082e4dac258501c6087932ca78a4408c1c8260ba8f`。应用账号在空库、最小业务库、缺执行模式等列、缺分钟任务依赖等、仅缺协议列、最终 146 表依次检出 23、20、5、4、1、0 个缺项。重走以上新单流程，另两账号均看不到原单详情中的编辑范围，概览六分区完整且无数据，原件四次下载均 404。私网队列再观察 66 秒，8 个调度游标推进（含组队、成本样本与资产投影），重新登录仍可查同单同版资料；65 条审计落库，未观察到此前审计、通用调度、SQL 和资产投影错误。应用、Redis、MySQL 及私网单元均已退出。
- **未验证**：该原包流程只有空供给，尚需两位提供者分别注册、接单、确认供给后验证非空推荐、报价到分账；不等于索引常驻、商业计量或 FULL 52。worker 隔离 Chromium 启动权限被拒，未关闭浏览器沙箱，组件证据不替代整站。

## T22-JOIN · 2027-01-01 · 普通需求按需填写、窄屏纠错与隔离库预检

Web `0524d1aa4845c995fb87ac90a7f3db7783a952b3` / tree `3920469f5a6ff6d05cf1f013e31b7d276fe9b3c8`，控制器 `c9f70071a90817e38a73ff8ce397b0d4c9d50396`。保持创建入口简短，选定交付项再显示声明字段；不预填数量或确认，不改变授权。名称只复用已有权限且文件、版本一致的资料。选项不可用（503）时仍可编辑普通正文，拒绝访问（403）不改路重取。

- 15 批发现旧空态断言及资料选择器缺失导入；16 批配对同版小程序，扩大回归后暴露资料页、成果预览、角色卡和认证壳旧断言；修正并补测托管确认，17 批 668 项通过。实际组件在 320px 缺填提示和超时提示不可见。先修原型再改组件：按交付项和字段定位，提示紧邻输入，聚焦并滚动显示；超时、重开提示核对原保存。18 批仅旧断言仍要求显示字段协议名，改验报错位置与明确的空文本。
- 19 批 `cyf-team22-1231-19-web`：指定 worker 34 文件、70 套 **669 项通过，失败、待执行和跳过均 0**。生产模式构建、打包、完整性核对及证据回传约 49 秒，制品留 worker。SHA-256：包 `6ea2c12d34d2fa24e7672f08c30f22779e097b182df3befe720269ba210d98f7`，清单 `25605edd1c871be9e43e2cd41f06497f3fc959ee9ea334883604b614c0c6d2f0`，测试报告 `eca19717a081effcbbabb1f546184ee34362e135e893388690d22ec4ec04b9f0`。覆盖历史失败相关套件，不等于复跑历史完整选择集。仍有 var-dialog 未注册、无效节点和重复键警告，须核对整站实际装配。
- 工作区 `cyf-team22-1231/prod-ui4.log`：Chromium 挂载本版 Vue 组件和样式，1440、390、320、599、601 和 844×390 通过，含缺填定位、超时原键原请求、重开、空态、503 与 403。HTTP 和外部资料选择器是替身；未验正式整站。发布规格仍可能显示技术标识，待核对可读名称来源，不按特定技能写映射。
- `grey53.log` / `grey55.log`：独立回环 MySQL 8.0.21 和 Redis，空库两预检分别阻断 11/77；按 API 14 批固定源码 40 份结构输入建立 118 表后均 0 阻断。应用账号仅 DML，任务、授权、预占、交易和身份基线为空，Redis PONG、DB 为空，退出已核。预检只核结构，不证明登录、新建、真实供给或 FULL。

## T22-JOIN · 2026-12-31 · 同一普通新单的推荐、安装资格和组均价

API `5973eb53514cd064ecc828c13d22a2b537556317` / tree `29892b0387c7b9adebddb92a7f317eff8751e75f`，固定控制器 `cc0e2c1fe358722af6053ba3b597b02935dc0fd0`，Runtime `1423a3f35c9aa7999561ae1d04591047317c860f`。没有变更业务开关、准入或计价策略。此前组均价例替换了安装资格服务，无法发现技能停用后继续采用旧报价的问题。现推荐和报价共用 `SkillManagementService`，以真实 SQL 读取完成的免费安装、交付绑定、权益、审批版本、变更结果及随包交付的计价声明。12 批合成购买记录把报价号当成幂等键，超过 36 字节；改成独立 UUID 后复验，不改表或业务约束。

- 13 批 `indexedOrdinaryConfirmedScope`：两个外部用户，短标题和两份资料。任务版 0 词法推荐首位命中；用户明确确认交付范围后，版 1 离线混合检索首位仍是同一位，缺基准时按固定兜底，有合成基准后为 7 文组均价，另一位不具备能力、无价。保留旧 ES 文档和注册报告，仅将安装状态置为停用；新版次不变，再推荐无证据，仍保留两名候选；停用者新询价 `UNAVAILABLE/CAPABILITY_MISMATCH`，原键仍可查原价。无执行授权、预占或扣费。无 ES 的 `ordinaryOrderConfirmedScopeRepricesWithoutAssignment` 亦覆盖停用前后报价。
- 14 批 `indexedOrdinaryExternalTeam`：同样安装查询装配，另一个独占空索引。未确认范围时不因命中技能而按组均价收费；商品下架即撤回推荐依据，独立团队资格仍能完成双外部组队、合成执行、合稿、验收及测试分账。不能把商品下架、停用安装、团队供给撤回当作同一事件。
- 环境：指定 worker、回环 HTTP、MySQL 8.0.21、独占 ES 9.3.0，固定离线向量。已完成的安装、上报、计价基准和测试身份均为隔离夹具，不是新发起安装，不证明真实供给、计量精度、常驻索引、用户页面或付款。各批含必要测试、分层、构建、打包与证据回传，包留 worker，未部署；用例重叠不相加。

- `cyf-team22-1231-13-api`：33 类 339 项通过，失败、错误及跳过均 0，约 287 秒，ES 已核停。SHA-256：JAR `532cd1615fd37c3a1469d63ca68aa9f882513528b377d246be74f4f467440918`，包 `0b9f763a842d44179a2410727b7650e83007a47d0dd6ae80be35ca171c057ef2`，构建证据 `6635a26f5c965a280083e89cf2e298021f8cce4a1adc00e7613a5adb43d9a605`，Canary XML `8315636726ffa9b28c1a3fdd08395cd668a688fc9296fca6131679fe70d2de50`。
- `cyf-team22-1231-14-api`：33 类 339 项通过，失败、错误及跳过均 0，约 285 秒，ES 已核停。SHA-256：JAR `0e711f9e5d595e82d4e741fb3b1dda98737e7b0635902849e18f1b8bc2d3066b`，包 `9b4d795219c521b1a0c7152386b988cef5a0937e0292fcbd18f455dadb332382`，构建证据 `afaaefeaf1250f7ca7c538f3bd4bb2b2ca0e8d257408574767e2769908d601e4`，Canary XML `ae25bcd4429cc13aec5607bef6e31077c76301e05c2e10563f8a2b34b7f9cc3f`。

## T22-JOIN · 2026-12-31 · 普通新单确认范围与独立组均价

`cyf-team22-1231-11-api`：API `8424b381700fbeafa6514d72b75bd324a469c4ae` / tree `2c5a45fbc83cf3866681b8a19c49aac8de4e03bf`，控制器 `6d9a774e3ad77581cd1cacb11a8aeb71bcf974ca`（含扩展预检），Runtime `1423a3f35c9aa7999561ae1d04591047317c860f`。指定 SSH worker 离线流程、分层、必要测试、fresh JAR、打包和证据回传约 297 秒，**33 类 338 项，失败、错误、跳过均 0**。包留构建机，未安装。包含 06 批七种普通新单流程，不与 08/09 的独占 ES 用例累加。

- 页面原有读写被普通灰度拒绝。10 批 `3bcfd5f72` 准入后，新单读选项可用、合法确认仍 400：确认服务写死租户 `0`，旧夹具未覆盖其他业务分区。现在用进程固定分区核对 JWT、请求上下文和事项所属三元组，普通和报价开关均开启才放行指定 GET、PUT。`MinimalGreyTenantRouteFilterTest`、`ConfirmedScopeTransactionTest` 等覆盖开关组合、参数、错误身份与跨租户，未开放单人签约、支付或资料写路由。
- `TeamDeliveryCanaryTest.ordinaryOrderConfirmedScopeRepricesWithoutAssignment`：独立 MySQL 8.0.21、真实回环 HTTP、非零租户，先过两份预检。上传两份 v1 建单，读已发布选项，按 Web 空描述提交。非本人 404、缺键 400；同次移除又引用该资料 400，关联回滚且无回执。有效确认从任务/需求版 0/1 到 1/2，原键查回、重放一致，异体或旧版 409。旧版重新推荐、取价均拒绝。
- 使用合成的已安装能力事实、成本报告、路由、审批原文及三笔合计 0.21 元的聚合夹具，实际读取注册投影、成本路由、批准策略与组均价并在签发前复核。缺基准返回固定兜底，加入基准后新键为 `GROUP_MEAN`、7 文且落到本人，另一位 `CAPABILITY_MISMATCH` 无价。再改标题清除原范围，旧编辑回执冲突；旧价原键可查、新键不能按旧版取价，新版回到固定兜底，零授权、预占和扣费。
- `SkillManagementTransactionTest.managedPublicationCoversExistingEntitlementAndRollsBackInvalidSource` 另测发布、升级安装、报告读取和撤回；不是上述双外部单的实际安装。同单真实供给与计量、估价误差、浏览器及常驻调度尚未验证。未增加必填项，未替用户确认范围。
- SHA-256：JAR `af8cb8b121cf980cfb4c91ba4df33e39e2685aa4e206747ce17e7d2a3668640c`，包 `c32213f09eb6f23e17c1270517b85935071db294a54a90b415a3f08f0ae0b132`，构建证据 `9cf9f0a09925fe2d1e8601b3152ae38e5187ca217b03037588f3277b0730cb97`，Canary XML `85bd14e3cfe3a276f98dbb94c486d0af6aae787522de705bd1c27609a41c6b57`。

## T22-JOIN · 2026-12-31 · 推荐 HTTP 性能复测

`cyf-team22-1231-09-api` 与 08 批同 API `b21d5f8db5da3728cb38219091079d12bcffa9b6`、tree、控制器与 Runtime，另启空 ES 9.3.0 实例，约 247 秒。27 类 **263 项，失败、错误、跳过均 0**。本批用 `AgentTaskBillingMySqlTransactionTest.signedRecommendationWithRealCandidateAuthorityAndIsolatedEs` 加 `-PownedCapabilityEsLoad=true` 替换 08 批的独占索引新单例，不合算两批条数。两实例均已核停。

每格 30 次，合计 360 次计时请求，异常结果和降级均 0。真实回环 HTTP、MySQL 与 ES；候选为合成自有身份，108 人含 14 份技能安装，使用离线固定向量。热请求复用查询向量，冷请求每次换单和文本。首个夹具请求另计，不含在这 360 次内。

| 候选 | 并发 | 重复需求热 P95（ms） | 不同需求冷 P95（ms） |
|---:|---:|---:|---:|
| 1 | 1 | 69.230 | 78.564 |
| 1 | 5 | 94.174 | 86.564 |
| 1 | 10 | 172.769 | 133.919 |
| 108 | 1 | 135.155 | 108.389 |
| 108 | 5 | 208.489 | 193.988 |
| 108 | 10 | 354.550 | 362.397 |

在上述边界内达到热 500 ms、冷 3 s 的优化目标；不含真实网关延迟、真实候选分布、用户端网络和页面时间。108 人并发 10 的冷请求中，候选初读、复核和排序各自 P95 分别为 240.475、119.551、0.302 ms，不能相加为端到端 P95。热窗口每 30 请求两次独立观察共 60 次安装批读，安装点查、独占事项根锁及行等待均 0。后续优先查候选读取成本，不省略授权复核。

JAR `8347ff0dd53baee2518c19933f71af521f31a46039f41792cc3ed9d2895d885e`，包 `5ed983dc76e1538137d54790bc0f2b51356e1744c443f8f804f87b032799a02e`，构建证据 `55d847fa4dd0c9cbaa54cb59c34f02e31a102bad18c64c4bdab0d52b5bae3f9f`，HTTP XML `446b38f0e7f39b64579b1600516473159730820197cb477f54afc85c54077ce2`。

## T22-JOIN · 2026-12-31 · 跨用户新单的公开技能命中与撤回

`cyf-team22-1231-08-api`：API `b21d5f8db5da3728cb38219091079d12bcffa9b6` / tree `26e93e37795054016e2136d9104bc1ef9c851f42`，控制器 `207ef736b7ee4793187eeec83b64fb272beac9df`，Runtime `1423a3f35c9aa7999561ae1d04591047317c860f`。指定 SSH worker 同 06 批离线流程，约 257 秒，27 类 **263 项，失败、错误、跳过均 0**。07 批 `7bef6b48a` 先证实混合命中；08 批加测文本索引修复后重跑，不累计。

- `TeamDeliveryCanaryTest.indexedOrdinaryExternalTeam` 使用独立回环 ES 9.3.0、临时 MySQL、真实 HTTP、合成身份和安装事实。上传两份不同 v1，建单只填“读书会通知核对”。两位外部提供者尚未同意时，已有索引也不泄露候选、不编码。接单后，仅字典序靠后的候选有可披露的“通知核对”技能；两次修复只发布文本，`DEGRADED/LEXICAL_ONLY` 的首位命中该技能，第二位保留且无依据。补齐离线固定向量后 `READY/HYBRID` 顺序相同；只编码一次，核对标题及原文件名，拒绝私有正文标记，非本人 404。
- 同单先取两份 1 文固定兜底报价，确认前无授权或预占。技能下架后保留旧索引，推荐即时回到 `NO_MATCH/NOT_NEEDED`，两个候选仍可手选。团队按独立资格推荐、签约、裁决、交付、验收，沿用 06 批分账断言。`CapabilitySearchTest` 另核批量读失败、暂时编码失败仍上抛；`SpringTaskFeatureEncoderTest` 核禁用时不访问模型。测试调用真实索引写入器，不证明常驻调度、浏览器或语义准确率。
- 复测在 `-PteamDeliveryRegression=true` 下另传 `-PownedCapabilityEsPort` 和 `-PownedCapabilityEsCluster`，只用新建的独占回环实例。不得与要求空索引的其他测试共用。JAR `63a9ef450fb548cb518d5b8c49e9b81fc3aff7d48cf911a7068cb0adbfa37d51`，包 `de9e540e12a31ab05bb1a35c9ebedff668a6d88be34e55f69dd778a642427b86`，构建证据 `d47d28982252e4d37bff7b2dfaaeaa4815fbb31227748d30724dedef2317ea49`，Canary XML `8e47264d2dd156af68ddaa0421f0732357b4b35b067b4bb07c69b822000049f2`。

## T22-JOIN · 2026-12-31 · 同单单人报价、推荐组队与测试分账

`cyf-team22-1231-06-api`：API `2901a8334d7c9da1f0eb96488f866ad5caab1e9e` / tree `83767264bb04c6be924c22a06b9cf400ef92b442`，控制器 `b620b79cd919b898e7f544a3199a5b6ef5f04109`，Runtime 与 04 批相同。指定 SSH worker 离线计划、预检、串行基线、分层、专项、fresh JAR、打包和回传核验约 230 秒。**27 类 262 项，失败、错误、跳过均 0**。不与旧批相加。

- 页面会独立请求报价，旧灰度过滤器拒绝该路径，推荐成功也无法取价。仅在普通开关和专用报价开关同时开启时准入，隔离启动校验精确经济预览范围，禁发币；`MinimalGreyTenantRouteFilterTest` 和 `GreyStartupSafetyConfigurationTest` 覆盖负例。未改报价策略，未开放单人执行或支付。
- `TeamDeliveryCanaryTest.ordinaryOrder*` 七例使用扩展后两份预检，均零行。新单从上传开始，未同意接单的外部好汉 404。供给后在同一任务版本 0 先取单人推荐再按完整候选集独立报价。无合格计价基准的旧文本单返回每位 1 文 `FIXED_FALLBACK`，核每份报价真实落库且对应发单主体，原键重放不增单，异体/旧版 409，无键 400，跨主体和夹带不可见候选 404。确认团队前无授权、单人扣费、团队预占或钱包变动。
- 五种归属均继续手选/推荐预览、推荐签约、分工、交付和验收，双外部另单退改和取消。测试账仍为 160 = 96 + 57 + 7，未叠加单人收费。并发终态第二笔分账故障回滚后最终扣款一次。另测 `ScopedGroupQuoteInputsTest` 和 `AgentTaskBillingMySqlTransactionTest` 的带资料报价、并发、范围基准及确认回放；合成上游不证明实际估价精度。未验 PKCE、浏览器 FULL、真实供给或收费，不合 develop、不发布。
- SHA-256：JAR `46fbf2a1dc76ef572eea4df51485c3c6ceb838df2f87b39678e6b9e2d689b586`，包 `f80917b54535abb6fbcb6593bdb3f2560e65b405f8ea1c3229e2370f9005cd9f`，构建证据 `b23c5802449e8ec9d5a72d3e75cf5c701fd4b7635de46542f9f897cbd3753c86`，Canary XML `5d53a4a3e1294935ddbad2304188a5513e07ea98902a8b0c861d59e052affde5`。

## T22-JOIN · 2026-12-31 · 有候选时的单人推荐

`cyf-team22-1231-05-api`：API `d1560cafe53390ff8b0fc4d9ac2d3e9f42acfbb9` / tree `a9a1462fbda9487ad63ae8bac14ab12094563e50`，控制器 `3912d3444107178ed53769cf87887028c9fe1c5f`。同 04 批 SSH、离线、锁、打包及 Runtime 条件，25 类 **244 项，失败、错误、跳过均 0**，约 221 秒。JAR `352a5768f5ff2d62bc1fb351bc3b2b0b062dda7e2e25ec4a6149f054b962390c`，包 `703418c689d31204654681b84f15fff777b8cb46c09f85e4b817c40142568e1a`，构建证据 `0b1d26b4b5a969426444c3f525daa886c91ba559ca362db9e848c732d571b8e0`。

- 空候选会跳过技能读取，早期验证未覆盖非空分支。非空时误要求安装通道可用，在灰度分区会报 503；索引修复又会漏掉公开用途。改由进程分区和已授权候选、实时绑定及可引用安装事实决定。原生准备、工具发布和技能管理仍按原权限。`SkillManagementRecommendationTest` 覆盖拒绝跨分区、正证据、失效和存储失败；`skillManagementContract` 实测原生技能安装和停用。
- 七张回环新单在供给前后均走推荐 HTTP，使用真实技能 SQL 与资料复核。无候选 `NO_CANDIDATES`，无依据 `NO_MATCH/NOT_NEEDED`，核候选集合与空证据、未触发编码；非本人 404，过期版 409。原团队链路通过。无独立 ES，未证明正向 `READY`。本批使用原两份预检；随后扩展的候选和报价表检查待下批运行。

## 服务器接续 · 2026-12-31 · T22-JOIN 普通新单与推荐报价

**同一候选的 HTTP 专项通过，不是 FULL。** `cyf-team22-1231-04-api` 使用 API `85ef2911499e5d0c05908b94a5e0f33621b347c6` / tree `150b6d68d47720ad8c35c8043ec063feecb7a89e`，控制器 `14d8db25563871d59fa290a6d89041dd4f0a7fb0`，Runtime `1423a3f35c9aa7999561ae1d04591047317c860f`。指定 SSH 构建机离线执行计划、预检、串行锁、Gradle 基线与定向回归、分层检查、新 JAR、打包，回传核验 23 类 **226 项，失败、错误、跳过均 0**，含取证约 210 秒。打包证据解析器另测 49 项，公开参数仅增 `-PteamDeliveryRegression=true`，不授权其它值或重复参数。

- 旧 403 原因分开处理：普通候选和单人推荐缺少独立入口；团队未列入名单的拒绝是预期行为。入口、归属、版次与隔离回归见 `MinimalGreyTenantRouteFilterTest`、`GreyStartupSafetyConfigurationTest`、`AssigneeRecommendationControllerTest`、`TeamDeliveryCanaryTest`。另合入推荐与报价共用的有界排队；`TaskQueryVectorsTest` 覆盖合并、取消、过载、失败唤醒和模型代次变化。没有线上性能结论。
- `ordinaryOrder*` 七例：各自私有库（MySQL 8.0.21），两份只读预检均零行；回环 Tomcat、合成 JWT、真实 multipart 上传两件不同文本，核 SHA-256、版本 1。V2 建单 201/E0，取服务器 ID，版次 0、需求版 1、两条 INPUT、一条回执，验证原键查询和重放。未放行时可读本人候选，无自有或外部供给时单人返回 `NO_CANDIDATES`，非本人 404、过期版 409，团队选项和预览 403。仅将本次 ID 加入名单并重建 HTTP 过滤器，不换库、不换文件；另建普通单的团队选项仍 403。
- 接单、离线 Runtime 能力上报和供给确认后，核对文件版本及摘要、候选归属和在线状态。手选与推荐（无指定人选）均有报价，确认前无授权和预占，使用推荐结果确认。双自有、自有主责、自有协办、同一外部提供者、两个不同外部提供者五种归属均交付和验收。双外部通知单按资料分别执行，地点冲突回议事裁决，核通知与依据及结果哈希。测试账 2000 → 1840，160 = 主责 96 + 协办 57 + 平台 7；重复确认和验收不重复入账。另两张双外部单分别核局部返工再验收、取消重复提交仍全退且无分账。并发终态用例另测第二笔入账故障回滚，本次最终释放。
- 复跑：沿用 `local_build.py` 的 `:agent:jia-agent-service:taskQuoteRegression`、上述精确属性和 `--tests cn.jia.agent.team.integration.TeamDeliveryCanaryTest.ordinaryOrder*`。`CYF_TEAM_SPEC_DIR` 指向固定控制器的本目录，`CYF_REVIEW_MYSQLD` 与短磁盘 socket 根供独占夹具，`CYF_GSS_NODE_BIN` 与 `CYF_GSS_RUNTIME_TEST_SOURCE` 指已核验的 Node 与固定 Runtime。02 批缺 `ajv`，6 例在 Runtime 能力上报前失败；按 `codex-bridge` 锁文件 SHA `7de5aea0fa09c9694af0bdd6140a9c33ec52d847b5e3689760a9e0dcc9a59b25` 在构建机离线 `npm ci`，与清单逐项核对后使用。03 批通过 216 项，04 批替换为 HTTP 上传并扩展归属与退改，不累计。
- 本次证据在任务区 `cyf-team22-1231/cyf-team22-1231-04-api`，制品在 worker 同批次；按任务留存规则退役。SHA-256：JAR `7ff587c8a06a9034f951908ca1ae338f4d249388d7bee918892aba0e4494fbf2`，包 `62dc677fd0ec950652734e40d9278450b8df78751799cf822e0dc40d22bd1b67`，`build/build-evidence.json` `4e746aad313903d450672e206cfa55821c7edd3a5e53a75377dcfb4c49b04573`，Canary XML `295f1eeb636ff0af8b05155d80f8803c43f1cb5338f49ecb0214fd2f17339471`。
- **不覆盖**：PKCE、浏览器、常驻 Redis 调度、单人有证据的 `READY` 与独立报价、真实供给/计量、生产政策和 FULL 52（含 CORE 14）。执行器为隔离合成执行，测试费率不是生产费率。仍不上线、不合 develop。

## 隔离灰度租户适配 · 2026-12-30–31

按`specs/full-tenant-gray/spec.md` 现行范围恢复普通事项。独立开关 `cyf.grey.ordinary-tasks.enabled` 默认关闭，不修改团队预置单名单。[建单只读预检](grey-creation-preflight.sql)从历史十表增加 `task_item`：长期计划也会写明细。旧 176 表零缺项仅对应当时十表，不代表事务可用。本批仅验证普通建单专项，不计为 FULL 全量复验。

`5ed84bffb` 定向 `q-intake43a`：冻结依赖、独立 javac/JUnit，5 个实现文件与 10 个测试类，89/89（含 HTTP 路由、建单查原、草稿、H2 事务回滚）。不是完整 Gradle 或 MySQL 验收。`intake42b` 等锁超时，`intake43a` 等锁 413 秒后在编译阶段达 600 秒上限；两次均无 Gradle 测试结果。

`full43osupa` 仅诊断：旧包覆盖 5 个变更实现，确认 176 表缺 `task_item`，临时补表后文字新建 201、详情 200、查原 503（MySQL 1792）。`boot43b` 构建达 600 秒上限，未取得新包。独立 MySQL 只读对照 `locks44.log`：`FOR UPDATE` 报 1792，`FOR SHARE` 正常。

`b91085b87` 改用共享锁并开启本人只读资料关联列表，`q-intake44a` 103/103。第三轮独立评审后 `1b5cb6de3` 拒绝拼接新旧版本，验证 V2 成功查原与重放的真实 Spring 事务属性；`q-intake45a` 独立编译 8 个实现、12 个测试类，240/240，零跳过。两批重叠，不计为整包或浏览器验证。

`full45osupa` 仍为旧包加本批实现的诊断，文字和仅资料新建均 201，查原与重放 200、异体 409，异账号访问 404，列表与计数匹配，未见 MySQL 1792。资料起草返回 400，查明 `HallRequestDraftDaoImpl` 仍限租户 0。`fca1b3b8e` 改用已有进程准入策略，覆盖预约写入及读写转换，未改私案入口。`q-intake46a` 独立编译 9 个实现、12 个测试类，241/241，零跳过。

### 普通建单专项 · 实测根 `0044657a` · API `fca1b3b8e`

- `boot46a` 分层检查与 bootJar 成功，`starter46.json` 4 类 67 项通过。JAR SHA-256 `d68251e2fe63ce957f48671a595481d8443aef6af5e60938e3fdfffdfcf79500`。`full46supa` 因证据缓存未提交在启动前停止。`full46supb` 未覆盖 class，独立回环 MySQL 8、Redis、生产模式 Web `047797f7`，Chromium 经 PKCE 登录。临时库按测试定义补 `task_item` 至 177 表，两项只读预检均零行。
- 界面空提交禁用且零请求，文字 71915 与纯 PNG v1 71916 均 201、待承办、版本 0、需求版 1。按键查原和同体重放 200，异体 409、空白 400、额外租户参数 403。本人搜索与计数均 3，详情及资料关联跨账号、租户或客户端均 404。
- 资料页起草，Esc 自动保存 201，返回原资料，切号不可见。后续由浏览器发 API 请求验证：更新 200，旧版更新及提交 412、未确认 400，均未额外占键建单。提交及重放 202 指向同一单 71918，异体 409，查原 200、他人 404。正文与 INPUT v1 匹配，草稿第 3 版已提交。最终 3 回执、3 新单，无执行授权、工作项、资金预占或交易。未见 MySQL 1792，健康检查 200，退出 0。
- 未通过的请求（403）：候选、推荐、组队选项、交付复核上下文、日程来源、经济能力与事件。尚不能以建单专项替代新单协作或全量回归。`full46supb.log` SHA-256 `fb93907702639d8a1f91f347160b2400bf480e952d779e5ce8f80e6bc993b5d7`。

### 新单跨用户组队 · 实测根 `e51771c3` · 未取得业务结果

`team47a` 使用同一 `boot46a` 整包，临时库只预置三张异范围对照单；仅为预期新单 ID 配置团队白名单，未插入该单、需求、资料或关联。177 表、两项只读预检零行，启动健康连续两次 200、匿名访问 401。最后一条记录是建单前确认目标单、需求、资料、关联、团队运行及建单回执不存在。**无浏览器建单结果、无签约或验收结果、无成功退出标记**，不能据此判定应用故障或通过。`team47a.log` SHA-256 `1aa5d8a984959a83b1bb0dbf28d1c46db2ddf499adb07486d67356721006959b`。下一步见[服务器接续](tasks.md#server-handoff)。

## 上一批候选 · API `16182aa01` · Web `047797f7` · Runtime `1423a3f35`

`full30supb` 三项修复：离开未完成或被拒的归档重新读取概览；列表与计数失败不直接显示协议错误；管理返回恢复已核对的文件选版。唯一原型 `web/prototypes/juyiting/index.html` P01/P02/P10 四宽验过（`ux31b`）。独立评审后补归档刷新未决、追加结果未知核对、历史跨页和计数独立重试。`green31c` 88、预览/工作区 195、聚义厅定向 543、录入 76 通过（范围重叠），生产模式构建、入口检查通过；`web-dist-31a.sha` 清单 SHA-256 `92e65be127653b1aae8641739ae9f98d5779e83bd9ecb3493864b49e2457f892`。不是全绿：22 个直接关联测试文件对比，旧版 512 过 6 失败，新版 516 过，仍有相同的 6 项失败（样式、文案、点将两项、角色卡、OAuth 壳）；此前更宽的 `web-hall-31a` 有失败且 450 秒超时，未取得完整统计。未改变灰度准入，未合并或部署。

**实测根 `44d740e1`，隔离 grey 未通过：FULL 52 项中 10 过、9 实测未满足、33 未执行；CORE 14 均未执行。** 2026-12-29 `full31supd` 两路归档 403 后返回最近，自动读取一次概览 200，恢复本人一条；搜索与计数重试均仍 403，提示不再暴露协议代号。追加 v2 返回管理后预览仅取一次正文；另单在上游 201 后断开，原键核对同一操作、相同版本，无 v3。早两次丢回执采证不完整，未计通过。`full31pdfa` 预览通过。两批 176 表结构预检通过，但文字及仅资料保存仍遭 `FIXED_TENANT_ROUTE_UNSUPPORTED`，回执为零。该批次当时冻结灰度租户改造，不能只开放路径。

`team31b` 核对地图和名册；预置单 `team31a/c` 离线交付、双标签验收及同浏览器四次切号分批核实；`team31k` 关闭再开启接单后旧报价失效，重签后重复取消仅释放一次。并非新单、稳定并行、真实调用或真实收付证明。仓外 `evidence/grey-full-31-20261229.md` SHA-256 `185d82f7d4b142af3879af7a8ca82ecadc79c50c908147bf1bc41d6aa92f0cd4`。仍不合并、不放量。

### 双外部通知核对 · 实测根 `67e1d06a` · 不计入 FULL

- `team41b/c`：预置单，两个提供者，独立回环 grey、175 表、合成执行、测试钱包。双击签约后关页，协办延迟时未提前合稿。原议事暂停中选 A 厅，另一标签迟到选 B 厅被拒，原键重发返回同一答复回执；三次观察仍暂停。恢复后合稿只取两卡及地点裁决。两批通知、依据与各自变更时间 15:30、16:10 一致，均保留 A 厅、纸质书及报名码。两件下载与预览一致，测试账每单只结算一次。所查输出和日志未见私有标记前缀，不推及执行环境全部内容。
- `team41a` 浏览器计数断言失败，不计通过。后两批调整测试器路由计数，审计计入每次执行随附的证据文件。未测删卡、换摘要、真实模型、实际收付。独立只读评审后收窄结论。本机 `evidence/grey-team-41-20261230.md` SHA-256 `9362bcf4d94cd116dccfc6058d5ea87e7b6bdc8bccf11f59a8c7cf54ae84df23`。
- `bash checks/reaudit31` 在 `cyf-team22` 以 `44d740e1` 版清单只读重核原证据，逐字节复现 52 项报告。复核时三模块未变，非重跑 UI。普通新建当时仍冻结，现行授权见本文首节，不能用预置单代替。

### 同一模块补测 · 实测根 `590109c2` · 不计入 FULL

- `team32a`：两名外部好汉，推荐方案双击只确认、预占一次。关掉全部页面后延迟协办取件，三次检查均未提前合稿；交付后重开验收，另一标签迟到被拒。
- `team32b`：原议事连续两次提修改。初批、仅改分镜、仅改统一措辞累计执行 3→5→6 次。第二批社群初稿工作项、采纳版本与社群成品原文保持不变，第三批仅重新合稿。两次旧批次验收均 409，最终原请求重放回同一回执，测试账仅一次结算。未选品牌限制文件。
- `team32d`：报价 160 文，上限 159 未成交且可撤回；重新授权 160 后按名单自动签约。两位提供者代取消被拒，发单人重复取消只释放一次。`team32c` 未展开费用明细即断言失败，不计通过。

原包、真实浏览器、预置单、合成执行与测试钱包。只补专项证据，不能证明正常新单、真实并行或商业放量。独立只读复核后归档 `evidence/grey-team-32-20261229.md`，SHA-256 `5bcb65d4a21caf9d4ddf54ea6542b2caed403fe82474f70af2fadfd406f428d3`。

### 三人协作补测 · 实测根 `5f716cb5` · 不计入 FULL

同一组三模块，独立回环灰度、空库加预置单、390×844 浏览器、合成执行和测试钱包。仅补第 21、24、26、28 项证据。普通新建、搜索计数等阻断未解除，不合并、不放量。

- `team33c/b` 分别启动限 2、限 3、并行度 2 的实例。前者明确拒绝三目标，另选双人成交；后者先 FAQ 与分镜，再社群，三稿采纳后才见合稿。两份资料固定 v1。签约后改测试费率 500→700 基点，验收仍按旧价：160＝96+57+7；200＝96+57+38+9，同账号的分镜和 FAQ 各自入账。不是在线热切换或真实模型提速证明。
- `team34e/f` 另一组四位好汉、两个外部账号，授权招募三人，预先指定一位同价分镜替补。独立取消单未取件，新请求 ID 重复取消只释放一次（撤销执行授权，不撤回已用招募授权）。验收单原分镜取输入前明确失败两次，自动换人一次，保留同一预占和议事；执行代和分配版 1→2，指派版 2→3。原人无入账，替补获 57，未重复执行社群和 FAQ。未覆盖消费后未知结果、本人收益界面及真实收付。
- 失败记录 `team33a`、`team34a/c/d/b` 均保留，不计通过。分别为清单计数、多候选报价计数、回环代理未转发授权预览、初始指派版、沿用错误费率预期。四个成功批次均从空库另起。

本机证据与复查命令（SHA-256）：

- `evidence/grey-team-33-20261229.md`：`c4605e70edec74ba31dae7dbe5577546de641588230ad6dc395c97af64f90435`。
- `evidence/grey-team-34-20261229.md`：`f75112f8c25576a4ed222dc9078e2db7c263cb4d95f9288303f201cf77956727`。

### 名册详情与关闭替补 · 实测根 `edd3c45d` · 不计入 FULL

两个独立临时库，同一组三模块。未改灰度准入，普通建单仍阻断。

- `team35b`：JYT-AGENT-01 仍失败。本人名册两位，查看 A、切到 C、刷新 C、返回重开 C，目标和回焦正确，四次详情均 403 `FIXED_TENANT_ROUTE_UNSUPPORTED`。无默认模型上报和技能安装记录，不能认定已就绪。静态核对：除灰度路由外，详情归属检查还调用固定租户 0 的 `requireApiKeyOwnedAgent`。`team35a` 注册阶段中止，结合重跑判断为同账号索引误判；按所有者范围修正测试后另起空库。
- `team36a`：延续四好汉三人招募场景。签约后、本单首次执行轮询前，页面关闭自动替补。原分镜两次明确未启动，社群、FAQ 已采纳；再轮询三轮，仍阻塞，未换人或合稿。发单人取消并重复请求，测试账只释放一次。不是关闭与换人竞态，也不是实际收付。

本机报告（SHA-256）：

- `evidence/grey-profile-35-20261229.md`：`d871509462f02a49ef66a09ec688b2b5d74eb16aec495c74a5ca53d4fa89f24f`。
- `evidence/grey-team-36-20261229.md`：`489aa806eba077a095849da636f201214e0bdc94f34a4d0ea8f9b2be64cdec0c`。

### 暂停竞争与执行断连 · 实测根 `f806fa99` · 不计入 FULL

同一组三模块，四个成功批次均为独立回环 grey、175 表临时库加预置单、390×844 浏览器、合成执行与测试钱包。首次评审后补核启动指令、取消前旧读取和两次取消间的账务。未改变租户准入或普通建单结论。

- `team37d/e`：租约、预算预留、消费各组织两个执行请求与一次页面暂停竞争，每组观察到三个事项行锁等待线程；按响应和库状态核对，未逐线程归因。未消费的预留作废；已消费分镜可采纳，已获消费许可的合稿在暂停后收尾并交付，无需再次恢复。双标签验收只结算一次。`team37e` 逐执行核对合成执行器：撤回 5 次均无 START，三份初稿及合稿各一次。两批各有主标签 44、第二标签 12 次旁路 403。
- `team38a/c`：授权同价替补，分镜已消费、首次上传前断连。暂停再恢复，另外两稿采纳，分镜只查原，不重发、不换人、不合稿。`team38c` 对账中尚未取消、授权有效时，旧上下文和一份输入读取均 409。首笔取消已全退和撤权；换请求 ID 重交取消返回 200，终态和版本不变。随后两次旧读和一次迟交均 409。重交和迟到测试后，五表逐行对比未变。用户退款不冲销平台成本，原执行用量仍待核 1000 微单位，实际值 NULL。两批各有 26 次旁路 403。
- `team37a/c` 取件组合假设或过早持锁导致探针超时，`team38b` 读取比对数据时解码中止，均不计过。`team37e` 原日志两线程输出交错，首次审计中断，按原文和独立回执复核。未验证受信计量、实际支付或换人后旧授权失效。

本机报告（SHA-256）：

- `evidence/grey-team-37-20261229.md`：`1dc739cd9532aa1fa7901a6b226ebf70df8ee6088940f9fbf62170258d90e91c`。
- `evidence/grey-team-38-20261229.md`：`6bc488e7f94fbcffbdb6ed97dc3234e88f508b0d528f51cb8349816a89f602bc`。

### 固定资料版本、旋转与替补后旧请求 · 实测根 `d5bbf1cb` · 不计入 FULL

12 月 29–30 日，独立回环 grey，显式配置预置单和提供者，175 表临时库、合成执行及测试钱包。原模块不变，普通建单仍阻断，未合并。

- `team39a/c` 各从预置单及简报 v1 开始，双外部推荐签约后通过页面追加同一文件 v2。两轮修改、三代交付，每批六次执行的简报字节均与 v1 一致；旧验收均 409，测试账各只结算一次。未证明普通新单或正式执行。
- `team39c` 十处控件各六次视口检查，未见横向溢出或报价弹窗滚动带动背景。专用 PNG 预览旋转前后图片字节一致，Esc 回焦，文字和引用保留。`team39b` 响应体断言失败；`team39c` 仍见采集值为空和额外 401，改核代理 200 响应摘要及实际图片 Blob。未验证待承办草稿持久化。
- `team40a` 原分镜两次读取首份资料后明确失败；实际替补已指派、尚未取件时，两次旧尝试的上下文、资料与续租共六次均 409，无业务数据。原人仍在线，未重复预占，替补入账 57 文，原分镜无分录。未逐 ID 核对授权状态。第二标签迟到 409，原键查原 404，重开只读。未证明单是换人导致拒绝。

独立只读评审后收窄证据范围。本机报告（SHA-256）：

- `evidence/grey-team-39-20261230.md`：`1f64ace9911b5e556a0e5b795adab1f3363545fd4913c15e086a556984abec1d`。
- `evidence/grey-team-40-20261230.md`：`5eab6f5a0857541fc16bc0262101f94a849a68d7ea078b1a6dc0f4d8cbe6fc3f`。

## 历史候选 · API `16182aa01` · Web `8dfa7de5` · Runtime `1423a3f35`

JYT-DELIVERY-08：已修正资料页 PDF 翻页失焦、忙时重复翻页和滚动条临界高度反复重绘。唯一原型 `web/prototypes/juyiting/index.html` 的 P10 在 1440、390、320、844 四种宽度完成翻页、移焦和 Esc 验证。独立只读评审未发现 P0/P1；按意见补上原型内层滚动区、底部读取提示和无预聚焦激活检查。`pdf30redi` 复现同步连点从 1 跳到 3，`pdf30a` 在阈值下 1px 仍有 54 次画布尺寸写入；`pdf30c` 真实 PDF.js 复验四次观察窗写入均为零。预览和工作区 188 项、输出预览检查、聚义厅 540 项、录入 76 项、生产模式构建和选项不可用入口检查通过，选择范围有重叠。清单 `web-dist-30a.sha` SHA-256 `ba6b4468bf91e016dd401232efa4e6939f08379febe34a88c043e26367c30c56`。尚未通过 FULL，不替换共享环境。

**固定根 `97e32608`，同一组模块的本机 grey 复验：FULL 52 项，10 通过、9 实测未满足、33 未执行。CORE 14 项均未执行。** 起点是同一份 Web 生产构建、API 原包和 Runtime 源码，批次间不共享数据库。未运行真实模型或真实计量。保持不合入。

- `full30sweepa`：128 表，真实表单登录。空白禁用，文字、纯资料各一次 403；草稿、搜索、计数、普通详情、归档、定时、书架及反馈也未准入。事项页还显示协议标识。跨用户同名异内容资料各自下载匹配，另一账号访问本人文件分别为 401（无认证）与 404（该账号身份）。
- `full30supa`：176 表，核对三文件上传回执、类型和原字节，两份不同图片验证取消与完成，消除初次选择器采证异常。两批归档均 403，最近项分别遇到等待超时、读取响应体失败，TASK-08 保留失败。资料库改名及追加版本后直接返回 1.2 秒未见图片，重开后 v1/v2 尺寸正确，5 个图片临时 URL 均已释放；不替代事项绑定核验。
- `full30pdfa`：JYT-DELIVERY-08 通过。手机触控模拟与桌面键盘翻页后 Esc 直接回列表，17 个观察点稳定后画布尺寸写入为零，实测 1024 宽、1214 高的滚动临界两侧。另一个浏览器从首页普通建单仍为 403，回执为零。启动禁止租户 0，普通建单与查原、草稿保存、草稿转事项各有限 0 检查，不可只改路由。
- `team30b`：JYT-ENTRY-07 触屏名册、地图互不污染。`team30a`：预置跨用户样例两分支并行后合稿，双标签同批不同键 A 成功、B 409 后保持只读，一次测试结算；两页旁路 403 各 22/12 次。不是两版择优，不抵扣正式协同放量项。

逐项报告 `evidence/grey-full-30-20261229.md`（SHA-256 `be96f54ca00b5cd91377b7b10e4ae86ba76aec252a6a4bf2cb084941070a4a43`）、专项 `evidence/grey-pdf-20261229.md`（`5b05d48bf5f4befecc5d8090a4250ed92f6e697da20e12ae9dd76b0594dcd732`）与只读归因 `evidence/grey-scope-30-20261229.md`（`dd7cbece64ed6fd1feaa1f160349c2f91b016bce69c39eb7eaabed18834398b2`）。

### 同一模块候选的补测 · 根 `6117c905`（与 `97e32608` 仅核验文档不同）

- `team30h/i/j/g/c`：按主责、协办顺序，甲甲、甲乙、乙甲、乙乙、两位不同外部提供者五种归属均在隔离灰度预置单从可接单列表完成推荐及手选预览，**仅签手选**，两件合成交付、下载、验收和测试分账。两人属于同一用户时仍分别入账。含 `team30e` 六次执行有五次分支时窗重叠，甲甲有一次相隔 3277 ms，不能保证同步并行。不是普通建单、关页自主执行或真实模型。
- `team30c`：结算后同浏览器发单人→两位接单人→发单人，首页核对及 28 次定向读取，10 次允许、18 次拒绝。`team30e`：签约后两位接单人关闭新单，在办交付不受影响。两人代验收及验收前后读取发单人对话均 404，发单人同键验收重放只返回原结果，无二次结算。未验证真正解绑、过程稿和同时争锁。
- `team30k`：一位提供者关闭再重开接单，原两份报价未过期也不能签，查原、重放及确认共 12 次 409。重新预览签约后，接单人代取消均 404，发单人取消及同版本重复请求均 200，预占 160 文只释放一次，余额回 1,000。`team30d` 采证路径误写，`team30f` 快速确认超时未见取消请求；K 延迟确认成功，不认定已修复快速操作。详见 `evidence/grey-team-matrix-20261229.md`（SHA-256 `68e7364c4db517a3e1f6708d51ea3503c7b8b3ef855402eca457bdfa691db719`）。
- `full30supb`：176 表原包复测。归档两次 403 后切回最近 1.5 秒仍为 0 条，刷新概览才重新显示原 1 条。事项搜索与计数 403 后仍直接显示协议标识。资料上传 v2 成功，管理返回 3 秒后下拉已选 v2，但提示“请选择固定版本预览。”，v2 正文请求 0 次；重开后第一次获取，显示 3072×2048，切回 v1 为 100×80，6 个图片临时 URL 均释放。未验证事项引用。日志 SHA-256 `991a9c266c8035c18a944fd707abe2e01b0f97b08fe4f075a170fe29140ad322`。**FULL 和 CORE 数量不变。**

## 历史候选 · API `16182aa01` · Web `b8bebaf2` · Runtime `1423a3f35`

双标签验收恢复：区分同批已验收与本页操作回执，未查到回执时保留原键及请求，只允许查询；恢复前再次验证批次及身份。原型四尺寸、验收相关 30 项、聚义厅 540 项、资料录入 76 项、隔离 Web 构建与团队选项不可用回归通过（选择器有重叠）。清单 `web-dist-29a.sha` SHA-256 `deba17cf630a0dc0010bd1f0c6bcf165e0d46dfb230e98458f32ad5e6a15dacb`。原包隔离灰度增量复验如下，FULL 未通过。不同候选的通过项不累加。

- `team29a`：两位外部提供者处理预置样例。A 验收 200，B 迟到 409，B 当场及重开均只允许查原，两次以自己的原键查原 404，没有冒认 A 回执。两页成果一致，唯一验收 ID 匹配、一次结算、四笔平衡。两位提供者读发单人的团队、成果和回执共 10 次拒绝。两页旁路 403 分别 24/12 次。不是双版本选版或数据库同时争锁。
- `team29b`：JYT-ENTRY-07 触屏 390×844 隔离复验通过。五次名册响应均为本人一位，失联/候命/全寨稳定显示 0/1/1，地图始终三位，预览可见、只读，未触发执行。
- `creation29a`：[普通建单只读预检（当时十表）](grey-creation-preflight.sql)独立于协同 51 表。128 表空结构缺五张，175 表仍缺 `agent_task_creation_operation`。仅在空副本追加到 176 表，重复两次原表定义不变。预检无缺表不表示允许建单。
- 128/176 表独立库都用表单登录从首页新建文字需求；空输入禁用，有效需求一次提交均返回 `403 FIXED_TENANT_ROUTE_UNSUPPORTED`。176 表库已通过两组结构预检，建单回执仍为零。灰度要求非 0，普通建单仍限 0，需先解除业务租户适配冻结，不能只改网关。`full29pdfa/b` 的资料预览部分失败，建单拒绝是独立收尾观察。
- `full29pdfc/d/e`：区分采证器重取原文与浏览器实际收到的 Blob。E 批四个原件五次读取字节核验一致，坏文件和密码提示、大图缩放、双端翻页和显式返回正常。翻页后焦点均落到 BODY，Esc 失效。桌面观察有 15px 滚动条时未持续重绘，未跨过滚动条消失临界点，JYT-DELIVERY-08 未整项通过。E 批另用独立浏览器重测首页建单仍 403，回执为零，健康检查 200 后销毁临时环境。

完整记录 `evidence/grey-recovery-20261229.md`，SHA-256 `25f17e47f59adf6fe992424089df27e2b5246dfac0c8cce97952fd27423cda05`。

## 历史候选 · API `16182aa01` · Web `b160d136` · Runtime `1423a3f35`

### 原包隔离灰度 · 全站未通过

- **全站**：`full26a/b` 逐项核对 `global-regression-cases.json` 的 52 个 FULL 编号，8 通过、10 实测不满足、34 未执行。CORE 14 项均在未执行之列。逐项事实见 `evidence/grey-full-20261229.md`（SHA-256 `4cabf21199b17790899f0d8cfe9afe698dd512dada64dd263748174d4a7437f4`）。灰度禁止租户 0，建单服务仍要求 0，文字和固定资料建单均 403。不可仅改网关；全业务租户迁移仍冻结。42 项非生产专项与 28 项协同复验不计入 FULL。
- **双提供者取消**：`team27e`，115 张临时表，390×844，真实表单登录、预置名单事项、独立测试钱包。运行宿主自检、持久状态健康、旧会话拒绝及新会话重声明后，两个外部好汉同时在线。错绑数字 ID 时预览 409，按登录主体配置后推荐与手选各 160 文，预览不占款。确认一次 1,000 → 840；取消 200/E0，全额释放至 1,000，两位收益为零、三项工作取消、两成员退出、授权撤销。`team27d` 曾取消 503，复跑补齐两张资金依赖表并按测试范围开启事件流。未修共享库。另有旁路 403 和浏览器策略拦截，清理时 JVM 超时强停。日志 SHA-256 `dd5c7ba8a162f6c8b83d95002165ab7a89d501b8838ac8def02cfe226f3b1c8d`。
- **普通简报未交付**：`team27f` 两路取得消费许可后报告失败并查原，等待 85 秒仍为 `RECONCILING`，没有重派或合稿，临时可用余额 840。输入不符合离线执行器 `campaign()` 的水杯样例要求；不代表通用模型履约。各批独立临时环境，不以另单退款冲抵本单。
- **消费回执双丢失**：`team27h2`（首次 `team27h` 外层中断不计），服务端两次提交消费许可，传输层丢弃响应；再次发现、浏览器刷新、取消、再发现，不重复消费。用户 160 文全退，两笔用量均 `STARTED` 且实际成本为空，合计 2,000 微单位仍待核；不等于实际调用后断网或真实成本为零。SHA-256 `a6bf5e9fade80c06039929b129d5c7f64c839a1f9dbb5835c5239e6f2f89f671`。
- **合稿提交受阻**：`team27i` 按支持的水杯样例，两个初稿采纳后合稿被暂存。三次 MySQL 1146 缺 `chat_team_message`，未生成正式批次。固定租户启动不运行建表初始化器；见[只读结构预检](grey-preflight.sql)，缺表或不可见需先核查独立灰度库，不能让应用自行提权建表。
- **双提供者交付与验收**：`team27j`，16:03 完成。隔离库预建消息锚点表，正式交付与事件流按测试范围开启。浏览器登录，手选两名外部好汉确认。两路消费许可至暂存成功的响应区间重叠 1,440 ms（离线合成，非模型推理），两稿采纳后单独合稿，一批正式提交。两份成果下载与页面原文一致，分镜连续 30 秒；下载后仍只预占。整批验收一次，测试余额 840、两位入账 57 和 96、平台 7，四笔借贷平衡，授权撤销。重开原文一致，未重复验收。另见 16 次旁路 403 和 6 次代理拦截。SHA-256 `9891909fc70e3c4671aca8edfda84b08764755e0423c142b436bf02228cd977a`。
- **预检范围**：`team27schema`，FULL 同摘要 128 表空结构副本中，所查 51 张表有 37 张缺失；在另一套 115 表专项库中仅缺交付消息锚点，按源定义补表后 116 表环境此查询返回零行。只核可见性和 InnoDB，不证明列、索引、授权或迁移完整。未向共享库执行 DDL。SHA-256 `54bba1f79fdd45372c9aded953829dec51df78a6dff096d2e50b0c35a620cddf`。复核报告 `evidence/grey-team-20261229.md`。
- **同源空结构复验**：`team28af/b/c` 用 FULL 的 128 表空结构追加 47 表至 175，连续应用两次，原 128 表定义未变。51 张预检表均可见，另含测试空表，不能当非空库迁移。`team28b` 离线水杯样例走通预置单，提交和验收后两位提供者读发单人的团队及正式结果共 8 次 404，无业务数据。首页新建仍 403；共 25 次页面旁路 403，脚本拦截 0。
- **双标签旧请求**：`team28c`，暂缓 B 请求直至 A 结算，同一载荷不同键。A 200，B 409 `PLAN_STALE`，按操作 ID 查到唯一验收，四笔交易平衡，两页重开原文一致。B 页查原 404，仍同时呈现未决提示和已结算结果，未通过恢复验收。详见 `evidence/grey-combined-20261229.md`（SHA-256 `9fd3545c01ece43a03548e8f2ee0d381c0608780388dd648fce64c37bddafa85`）。

### 此前的浏览器专项

**同一浏览器换号：隔离专项通过。** 12 月 29 日 12:51–12:54 `web25b`，原包、同源 Web 构建、仅回环、106 张临时表、390×844 Chromium。两个测试账号使用登录表单与 PKCE S256，未注入会话。修复前问题与三轮审查见[评审](review.md)。

1. 第一账号从本人最近事项进入分工，推荐和手选均没有可接单组合；两次预览响应逐笔对库，资金表空，余额、授权、分工和任务状态未变。刷新后保留人选。两个提供者的注册、会话轮换、报价确认和离线撤回通过；不是履约证明。
2. 在两个标签打开该账号，首次点击「退出当前设备」时故意中断注销请求。两页均清空四项本地身份及旧个人资料。刷新、直接进入聚义厅和首页站内跳转均不静默换票，回到个人中心要求重试。重试真实 `POST /logout` 收到 302，跟随至退出页 200。没有全设备撤权操作。
3. 再进聚义厅必须填表。用第二账号登录，核对用户、租户、客户端和唯一的本人事项；首页响应和页面监视均未发现前一事项标题。正常注销成功。空扫描 4 次，前后健康 UP，临时服务已退出。`web25b.json` SHA-256 `72e65e70397db916a3bfe84d900ffa7888d51afe1daa5eeec9f33a745fcebab3`。
4. **边界**：故障只注入首次退出请求，并非整站断网。代理另拦 9 次辅助 POST（不含退出故障），页面还观察到 10 次 403、1 次交付上下文 404。预览到返回期间无额外拦截。此例不验证所有旧页面、全部提供者权限、正式站建单、签约或真实扣费。

**Web 定向回归**：登录相关 127、聚义厅 535、资料录入 76 通过。相邻入口初跑 169 通过、2 项待测；指定检出内的 `MINIPROGRAM_PROJECT=$PWD/miniprogram/juyiting` 重跑同一选择器 171 通过，无跳过（`paired25b.log` SHA-256 `1f8b54cb3efd8953657e7bea55fdf07b4147ddeff318558cdfb4cf7df3dcccc1`）。不重复累加。`npm run build` 通过，构建清单 `web-dist-25b.sha` SHA-256 `66989f6b59d3088d3b70b7ab7cca5f03ec0cd689512dfdc0c01837e2d10272b8`，另存副本逐文件核对。团队选项不可用时的入口回归通过。日志有组件、地图预取与构建体积告警，非全站认证。

**合成履约回归 `ui25b`：11/11**（9 项路由、2 条流程，零跳过）。与上面的原包登录专项分开：测试会话、私有 MySQL、部分页面替身、合成执行与资金。双人 390px 组件验证手选、局部退改、分镜可读、两件下载、一次验收及回读。两支从消费许可到暂存结果的区间重叠 1394 毫秒，**不是模型推理重叠**。三人打包页面验证推荐不可用时授权招募、同价替补、四个提供者的 20 次拒绝、三件下载、一次验收、从首页重开回读。另以组件注入授权回包丢失及选项 503，查原后撤回未占款。观察到 1 次事件流提交后断连，无二次写异常；JVM 关闭时线程泄漏检测受模块访问限制，不代表长稳通过。

`ui25b-proof.log` SHA-256 `31c0563d04952b528755c9c7e4150f49123946a8f7ce937280342253445a7bc3`，含请求核验与截图摘要。`batch25b.json` SHA-256 `1476d46efc1caf0af4f193a2d7de907b4a9e0be578e042f3ff1240da81834230`，核对三仓提交、树、构建与两批测试，入口复跑另见上面的 `paired25b.log`。

## 前一版联测 · API `16182aa01` · Web `aea52e5d` · Runtime `1423a3f35`

**同版回归去重**：12 月 28 日 `bound23a`、`g1formal23a`、`store23a`、`cross23a`、`join23a` 的 XML 全部通过，按完整类名和 JUnit 用例名计，172 次执行、11 次重复，**161 个不同用例**。不加制品、Web、Runtime 或历史数字。12 月 29 日将版本、制品、选择器日志和 XML 摘要复核后导出 `verified-web24e.json`，SHA-256 `de510a312bf3adffca067bdf19f5a23b02d25a696baee9b4c7a19cd143077198`。测试名不能替代实际业务验收。

- 分层 `layer23a`、打包 `boot23a` 和制品验证通过（4 类 **67/67**）。核对包内灰度配置、安全类、Chat 按需仓库与事件流不可写处理，制品 253,996,822 字节，SHA-256 `9d4910aa2e90f29814b5cb8395efced8b34bcc071208f0f578f507d3d373fe64`。`starter23.json` 摘要 `ef3b9344230d937b395f35dc87d203ae28cf12e66be4b6e028cc2c378ade6a37`。
- `bound23a`：2 类 **43/43**，无失败、错误或跳过（`bound23a.json` 摘要 `42a082bb092712b1ed6e00a88f80bcd613e6b45a8235b30101391a357d89a5be`）。事件流 9 项，含 Spring MVC 异步错误分派、已提交字节不变、取消订阅、写入前一般 I/O 异常仍返回 JSON 503。MySQL 账务 34 项，含预占后只限制付款方、幂等退款且不解除限制，已签收款方改为另一有效账户、拒绝改付、恢复后正常结算。全部使用隔离账户及内部计量数据，并非真实收付。
- Web 相对 `c869f42b` 仅 `prototypes/juyiting/specs/prototype-spec.md` 一行路径展开，无运行代码变化；沿用该版本产物并核对完整字节清单。`docs23a.log` 仅验证文档入口，不是上线验收。
- `g1formal23a`：295.112 秒，按 18 个选择器核对 XML，16 类 **85/85**，零跳过，含 `onlyStoryboard` 局部退改与 `greyDefaultsDoNotOpenReviewOrTeamOrders`；与专项覆盖重叠。`default23a` 使用同一原包和全新隔离环境，登录、本人标题隔离、撤权 401 通过。默认团队选项、草稿和提交均 403，不能据此声称已建单。`formal23.json` 摘要 `3eecef99d7bd15c4aedaa937ec471c2c30bf4393c0797e2e869df67f26a17cb7`。
- `grey23a`：20:16–20:20，原包独立回环环境、88 张临时表。两名合成提供者通过安装、注册、会话轮换和重新声明后各自确认报价，随后离线撤回。预置事项的手选、推荐均只得到不可用回执，错版和代查被拒；未签约、未执行、余额不变。健康稳定后至少观察 65 秒，3 次空扫描成功。`grey23a.json` 摘要 `14d07cd2702c56806adf6c278ef099862be21768a4be4482059d042b3fb073ae`。
- `ui23a`：从本批 `g1formal23a` 的 JVM 类路径核对三份模块 jar，复跑同样 9 项路由和 2 条隔离浏览器流程 **11/11**。合成双分支重叠 925 毫秒，两件和三件均可下载、验收一次并读回。3 次事件流 HTTP 200；未见二次写异常，本轮观察器也未记录真实断连分派，**确定性断连证据来自上述 MVC 测试**。使用注入会话、部分页面替身与合成执行，非原包浏览器登录。`ui23a-verified.log` 摘要 `f99832bc8f75d1e4ec6790d9a92aabbac3ce8996b8f891891aeb42456bd472d4`。
- `store23a` 507.573 秒，6 类 **36/36**，零错误、失败和跳过。MySQL 核心 24、供给 5、替补 3、原生 1、聊天 1，另有调度图 2。`store23a.json` 摘要 `f0c6f8ddf145da23dfda644c93f17e838fa857c94b2637ce2303754f8365c941`。`TeamCoreMySqlTest` 部分服务使用替身：中断预占后回滚，同键重试只成交一次；委托与直签竞争只一方成功；超出预算 1 文或已撤销不预占；三件需求在两人限制下拒绝，恢复三人后预览为三人两槽。**不是在线调限演练或真实资金实测。**
- `cross23a` 合成集成 **4/4**。以甲为发单人，按主责、协办顺序：甲甲（未对外开放）、甲乙、乙甲均签约后取消、重复取消回原、预占释放；乙乙为同一外部用户的两个不同好汉，走交付验收。`cross23a.json` 摘要 `8590b20fdaac22a4e68f477f34fe829ca56cb624aa0fd4a9a138a0d495cae754`。乙丙由 `g1formal23a` 的 `onlyStoryboard` 覆盖。**五种归属不等于五种均交付，也不代表签约使用了真实供给。**
- `join23a` 合成集成 **4/4**。用两份通知材料分别核对 15:30 和 16:10，地点裁决为 A 厅，通知和依据随变更更新；另有双人手选取消和三人授权招募后取消，后者有一名候选在签约前撤回，限授权名单内改选。两例重复取消回原、合成预占释放。`join23a.json` 摘要 `d7022814498e708c8e67188a464f3727f51ba7aec50625095fb5664a34a57277`。不代表真实模型按材料推理或完整现场演示。
- `web24d` 20:29–20:33：同一原包，独立回环、93 表、390×844 Chromium，生产构建静态文件与原包同源转发。未注入会话或模拟返回，真实登录页和 S256 换票进入合成发单人首页，从预置事项进入分工；推荐不指定人，手选固定两位外部好汉。两次响应均为 `available=false` 和 `NOT_ELIGIBLE`；界面没有确认入口，显示未签约、未占款；刷新保留人选，返回回焦。累计 4 条预览记录（接口 2 + 浏览器 2），未见团队执行授权、计划或尝试，两组合成余额终值未变。4 次空扫描成功。`web24d.json` 摘要 `718a860fd4f99d0c6b8677b58373254f3f19c3b46add1fd6ddd1837e469f8981`。**范围限制**：辅助请求 3 次 403、交付上下文 404、工装阻止 4 个 POST，未逐笔对照资金流水，不证明整站、正常支付或建单成功。
- **`web24e`：12 月 28 日 20:51–20:55，原包双拒绝专项通过**。106 张临时表。两个独立浏览器环境分别从登录页换票，核对各自用户、租户、客户端、本人首页标题和事项标识，无对方条目。首个账号打开本人事项，核对详情标识、推荐和手选请求的用途及指定人选。首次预览前、推荐后、手选后三次快照中，新增回执依次 0、1、2，与浏览器完整响应逐项一致；13 张交易、分录、托管、报价、扣费、分配与计量表为空。两个合成账户余额和版本不变，事项未指派、版本未变，无授权、计划、成员、工作项或执行。从开始预览到刷新、返回没有新增被截写请求。健康启动曾 503，稳定后两次及结束时均 UP，4 次空扫描通过。`web24e.json` 摘要 `f8bb137f1fa962704b68ea73f2cddd13e43fa98c66c713b74e7ac3d234c5ec74`。
- **不外推**：两次登录不是同一浏览器切号。首个账号在预览前拦截经济域、名册、普通报价和推荐共 4 个 POST；第二个账号拦截前两类。另有经济域、定时来源和任务辅助请求共 3 次 403，交付上下文 404。独立站转发只允许登录、换票和本事项预览的 POST，不能证明未拦截时整站的行为。资料只有合成元数据，两个可报价者均未达可履约条件。没有真实建单、签约、计量或收付。
- `web24k`（12 月 29 日 12:08–12:12）手选预览丢包：`8e208d50` 与构建源 `c869f42b` 仅差原型和规格，核对旧构建全量摘要。真实表单、两个独立浏览器、106 表。推荐预览正常；手选预览在原包返回 200 后由代理断开连接。页面没有开放签约，点「查询原操作」只发一次 GET，原键及完整数据逐项相同，没有重发手选。0/1/2 次新增回执均对库，资金表空，刷新仍保留两位人选，返回事项恢复焦点；不等于签约超时或履约恢复。`web24k.json` SHA-256 `5ca26feaa527a9bc23d32ecb8f6da8c983dee65e6ed05842ed9adb1940c418eb`。
- `web24l`（12:15–12:19，同一旧构建）在相同丢包点重新加载聚义厅。该分工恢复项只保存操作类型和键，不含资料与人选。用 Enter 重开原事项，自动按原键读回一次，手选未重发；打开分工时没有恢复旧指令，Esc 关窗回焦。两次进入各拦截 4 个辅助 POST，第二账号另拦截 2 个。复核 `web24l.json` SHA-256 `606886f5ef4c45e63ef32edfdc92509aacebc2ae65a4c5972cc2e9c30fcd8d24`。
- [30 组盲评工作表](acceptance.md)可在仓外生成。`pilot22c.log` 6 个模拟边界用例通过，**没有真实评分、试点用户或 7 日结果**。分支未新增线上数据收集。

## 历史 API `d7fc424e9`｜记忆调度回归

- `chat22a.log`：`runtimeCapabilityRegression` 4 类 **48/48**，零错误、跳过、失败；Spring 线程隔离 17、调度 18、MySQL 调度 4、记忆仓库隔离 9。核对四份 XML，`chat22a.json` SHA-256 `faedcde4eb95d8bc676ed1a9968950d1c39feb56a6db360d80db7457e81d1493`。测试仓库缺失与真实灰度禁用 embedding 是不同条件，须单独验原包。

- **分层和原包**：`layer22a`、`boot22a` 通过，公共制品及 POI 4 类 67/67，核对内嵌 Chat 的 `ObjectProvider`、正式灰度配置与安全类，未引入测试配置。原包 SHA-256 `a810602574777121e2cbcb4c8cf79a5af11df8fa0d2642797f5d6bf854f85f46`；`starter22.json` 摘要 `51cafd64817a4f569fe9d11c689dceeb79fd68a139997a9deae0c63e05b6d2d4`。
- **原包调度复测通过，不是履约通过**：`grey22a` 19:11–19:15，独立网络仅回环，与 `grey20h` 同一合成用例和 88 张临时表；两个外部提供者在换代、声明模板后能各自确认并撤回报价。错版资料 409 不留回执，手选和推荐均无合格组合，代查 4 次全部拒绝，零授权、团队运行或扣款。开始两次和末次健康均 UP、审计已写入，观察至少 65 秒，**3 次记忆调度全部成功终结**，无遗留、缺依赖或上述 SQL 告警。`checks/audit22a.py` 结果 `grey22a.json` 摘要 `ab136b467509cd51284d87c6f1fc13efe699840dd35f40a00734aa84e0dfc923`。对比早期批次只作历史参考。
- **定向回归和默认开关**：`g1formal22a` 305.877 秒，16 类 83/83，XML 按 18 个选择器核对，零跳过。`default22a` 使用本批原包、全新命名空间和默认 grey 重新走登录、PKCE、标题隔离、撤权 401。团队选项、草稿、提交继续 403。`formal22.json` 摘要 `4f6385f2009ad5fa30cd300ef03027e9167ad0f983853575173633fed2e8a7e5`。
- **隔离浏览器**：`q-ui22a` 复用 Web `c869f42b` 及 Runtime `1423a3f35`，同版 Gradle 类路径，核对三份 jar。沿下述 `ui21b` 范围 11/11，合成执行窗口重叠 868 毫秒，`ui22a-verified.log` 摘要 `88677e5953a6c38d32c86735b5395e4b5c99140a813f5ad9b5020cb39434d98c`。只读异常观察器在事件流上捕获 `ASYNC / committed=true / disconnected=true / AsyncRequestNotUsableException`，随后出现二次写 JSON 的转换异常。这条未因浏览器通过而销项。
- **追加 4 项专项回归**：`join22a` 4/4，第二位入账失败后整单回滚，再并发验收、退改和取消，本次唯一终态 `RELEASED`。另验关闭重开只使未签报价过期、真实库模拟解绑后不可领取但可取消、委托三人同价替换后结算。仅一轮争抢，不代表所有胜者都已覆盖。`join22a.json` 摘要 `3b17f05dd299a0423cfad8d22089f4748f635747e415825028ea08b2fffa1dbe`。

## Web `c869f42b`｜没有可签组合时的恢复路径

- `web-entry-21.log` 21 套 534 项，`web-intake-21.log` 2 套 76 项通过；`web-prod-21.log` 测试客户端 `client` 下生产构建成功，`web-dist-21.sha` 清单摘要 `dd695ceec9079f9a9d23484e70a7a0728915a135166f282043e83c05dfef909c`。`web-shell-21.log` 确认选项不可用不展示入口。组件定向 71 项不另加。未向租户分发。
- 打包页在 320、390、1440 像素**注入**原包观察到的两种拒绝回执，分别核对手选、推荐预览、刷新保留有效选择、无签约、返回事项和回焦。详情、进入团队、刷新各读一次候选，不能漏计第一次。普通单人不可用不截断团队预览。320 像素下原生下拉的末尾状态有截断，另有独立提示。见 `denied21b-390-denied-1.png`，`denied21b.sha` 摘要 `437fb02423cc6d1a31e9abbe4b0840f9c851f2161d5a93fd35f3e72e633f4968`。

- `q-ui21b.log`：API `71b67a9d5`、Runtime `1423a3f35`、上述 Web，隔离 HTTP 夹具 11/11（9 路由 + 2 场景），零跳过。双人手选两位外部好汉、局部退改，合成分支重叠 895 毫秒。三人走 390px 首页，关闭推荐后明确授权，同价替换，4 位提供者共 20 次越权被拒绝。下载分别 2、3 件，各验收一次并重开查原。使用已有事项、测试会话、页面接口替身、合成执行与账目；桌面撤销及丢响应恢复是组件验证。`ui21b-verified.log` 摘要 `012a9f539e879d7af7496d927cbbb8f65366833ad517a46bfa066ed207382c41`。A 在 SQL 就绪前退出，不计入。
- **独立缺口**：`q-ui21b` 和 `q-ui18a` 都记录事件流异常处理试图在 `text/event-stream` 上写 JSON 的转换错误。浏览器操作断言通过不代表事件流重连正常。保留第 12 项阻断，须核实异步终止路径。

### 原包预览：未通过整体验收

`grey20a–h` 都不计通过。H 开本地团队调度、仅测试名单内预置事项，两个外部提供者确认报价后，发单人可以读选项；他人 404，资料错版 409 无回执。手选与推荐均为 HTTP 200、`COMMITTED`，但 `available=false`、`candidates=[]`、`NOT_ELIGIBLE`；能查原，同键异载荷 409，代查四次均拒绝，无计划、授权、执行或扣款。**不是建单或团队签约**。88 张临时表，Audit 有写入，健康检查前后 UP，但空记忆队列扫描没有成功记录，见[失败分析](review.md)。

## 上一版 API `71b67a9d5`｜原包隔离灰度

- **可构建**：`boot17a.log` 暴露 15 项分层违规，[修正依赖后](review.md) `layer17b.log`、`boot17b.log` 分别通过全工程分层校验和 Starter 打包；PDF 边界通过，公共制品安全与 POI 4 类 67/67。`starter17.json` 核对灰度配置、安全类、模块字节与无测试配置。原包 253,996,564 字节，SHA-256 `9e453660c78a770107d0c94670c823a6c048e5b04a09b75d3df587cf56a37805`。此批未运行完整仓库测试。
- **默认安全边界**：`grey17f.log` 16:34–16:36，独立网络仅回环、无外部路由，临时 MySQL 8（应用仅四种 DML 权限，13 张测试表）、需认证 Redis 8、独立文件空间。核对上述摘要后 `java -jar`，仅 `grey`，未切换团队开关。129 秒后端口打开；健康响应为 `status.code=UP`，不是仅凭 HTTP 200 判定。此前 `grey17d` 错按字符串判断、`grey17e` 启动超时，均不计通过。
- **登录和数据隔离**：合成用户在实际授权服务器走登录表单、授权码 + PKCE S256，清 Cookie 后 Bearer 查 `/user/my` 核对四项身份，匿名和提升 `auth_epoch` 后的旧令牌均返回 401。`/agent/hall/overview` 只返回本人同租户同客户端的一条预置中文标题，排除三种不匹配样本。最近三分区及待办的私事、草稿完整，待办任务按预期 `partial / FORMAL_REVIEW_UNAVAILABLE`；**不是六分区全就绪**。团队选项、草稿写入和提交均为 `403 FIXED_TENANT_ROUTE_UNSUPPORTED`，未验证建单。进程退出，临时数据销毁。
- **正式定向回归**：`g1formal17a.log` 367.616 秒，16 类 **83/83**，零失败、错误、跳过。实际执行 `taskQuoteRegression`，按完整类和方法核对 18 个选择器。含 JWT 及聊天、调度丢主短重试和普通退避、默认灰度拒绝、跨用户双人只改分镜后验收。后者使用隔离集成夹具，不是上一条的原包 HTTP 连续流程。`formal17.json` SHA-256 `4f5b7b8ba321228c13ce071fc096d9edca91764c26cd99eca9ef19d7954a07c5`。

### 同一原包，三账号复验（不同于默认灰度）

`grey18a.log`、`grey18b.log` 分别在全新隔离命名空间运行；26 张表，1 个预置事项在名单内，2 名不同提供者各有 1 位离线好汉。发单人无好汉。每次三人均使用独立授权码登录，未从测试夹具签发 JWT。两组验证均保留 `synthetic_only`，不用真实账户、模型或资金。

| 检查 | 观察与限制 |
|---|---|
| 个人接单许可 | 两人依次开再关，发单方**普通候选**按 `0→1→2→1→0` 更新，均标为非本人且不可用。每次同键重放、查原和读回一致，过期版本 409。许可不是在线证明，也不代表可以签团队单 |
| 账号边界 | 名单外或附加查询参数 403；发单人代改、代看报价、其他人查许可回执、代同意及提供者读发单方候选均 404。本人条款与列表相同，不含原始所有者与绑定字段 |
| 供给确认 | 测试报价 `59=57+2`、`101=96+5`。A 关闭签约派发时同意返回 `503 TEAM_UNAVAILABLE`；B 在私域配置团队和派发标志但不启工作队列，变更费率后旧摘要 `409 PLAN_STALE`，恢复费率但无已注册通道时 `409 NOT_ELIGIBLE`。B 两人合计 4 条接单策略记录，能力、报价和同意回执均零条，合成余额总和为零。本批仅做离线对照 |

核验摘要 `providers18.json` SHA-256 `e1e8ae7606767f5f5e9b740b892882e351a5b4bbda889260500876d14e236911`。复查见隔离工作区 `checks/audit17formal.py`、`checks/audit18.py`；入口 `checks/probe17f`、`checks/probe18a` 分别经 `net17f`、`net18a` 强制隔离，须按新标签留证。不得在宿主直接运行 `private*.py`，不得指向现有实例。

### 同一原包，两个不同提供者的在线确认和撤回

`grey19d`（17:14–17:18）、`grey19e`（17:19–17:23）独立运行。各从三个账号 PKCE 登录开始，40 张临时表，保持工作队列关闭、合成资金和精确名单。两个进程分别使用实际 `RuntimeV1Client`、消息编解码和 `RegistrationAckObserver`，通过本人安装、登记、心跳、建会话、WebSocket 注册和 GET 空队列声明模板。**只验证供给，未启动执行器。** 探针无领取、推理、提交能力，空命令类型、不声明持久执行健康，也没有 `typedDeliberation`；不把模板声明等同于讨论或执行就绪。

- D：两条通道同时在线时，两人依次以本人身份确认。分别核对安装与宿主对应的路由摘要、同键重放和查原，另一人查回执均 404。关闭通道后，同键改为撤回均 `409 KEY_REUSED`。改变测试费率后列表同时给出新条款及只可撤回的旧条款；按旧摘要撤回成功。重放历史确认仍返回历史回执，当前状态保持第 2 版、已撤回。离线重新发布均 `409 NOT_ELIGIBLE`，不落新回执。
- E：重复 D 前增加两次准入检查。通道已注册但未声明模板时两人均 409；先声明再重连，原会话请求各 401，新代际未重新声明模板时仍均 409。两轮能力、报价和同意回执均为零。重新声明后两份报价可确认；普通候选仍为两名 `unavailable` 的外部好汉。**新会话代际不是主体换绑**。两批结束时各四笔报价版本、四条确认或撤回回执；两个合成账户余额和版本均为零，团队计划、运行、尝试均为零。
- 审计：`checks/audit19d2.py grey19d` → `grey19d.json` SHA-256 `03a39b4ee35462ef977cdc487f81a2ae3da2f6defa546438f59bcb3c6914d71b`；`checks/audit19e.py grey19e` → `grey19e.json` SHA-256 `59570fb022219db4fd6313cfdd4b8935164129a9af057c85afa3236aa45cead9`。核对版本、原包、脚本、序列和进程退出，不叠加统计。只从隔离入口 `checks/probe19e` 使用新标签复验；失败的 A–C 不计通过。

### 历史三仓同版浏览器复验（独立于上述原包灰度）

`q-ui18a.log` 11/11，零跳过（9 路由、双人和三人各一例）。API `71b67a9d5` 取本次 Gradle 测试类路径，核对 Agent API、Agent 服务、Chat 服务三份 jar 与原包内摘要一致；Web `ef89aba8` 复用已核对的构建清单与组件包，Runtime `1423a3f35`。双人手选两名外部好汉、退改、两件下载，合成执行窗口重叠 867 毫秒；三人在 390px 首页进入，撤销未用授权后另行授权，同价换人后按新版分配验收，20 次越权拒绝，三件下载。两例均先读全文、只验一次、重开查原，无错误暂停提示。截图 `ui18a-results.png`、`ui18a-readback.png`；`ui18a-verified.log` SHA-256 `9b4008c27b1149bcee1fe056a91f9c0fa3fd45713e77d130c5721cda011d2135`。仍使用测试会话、已有事项、部分页面接口替身和合成执行及资金，不能把两批证据拼成「登录到收款」的整站实测。

## 上一版浏览器与 API 基准（历史）

**不可折算为当前 API 成绩**：API `9008ee9ca` 正式定向 225/225；Runtime `1423a3f35` 132/132；Web `ef89aba8` 入口与交互 529/529、需求与资料 76/76。以上不是全仓回归，API 回归时与本次浏览器验证使用的 Web 版本不同。[商业化前置项](commercial-readiness.md) 仍阻止真实放量。

- Web：`web-entry-16.log` 21 套、`web-intake-16.log` 2 套。`web-prod-16.log` 使用与测试令牌对应的客户端 `client`，`npm run build` 成功（1 分 32 秒）。`web-shell-16.log` 验证团队选项不可用不展示入口。`web-dist-16.sha` 的 SHA-256 为 `338e563db08faece83b654cec39a70a705cbd9b7115b6dc7906426ead4710031`。仍有测试组件及分块体积告警。该测试包不能下发给真实租户。
- 浏览器与接口：`q-ui16a.log` **11/11，未跳过**（9 路由、双人和三人各一例），不叠加到 225。双人走接单方与发单方组件，手选两位外部好汉，用私有 Redis 常驻调度，合成分支重叠 889 毫秒；三人走 390px 打包首页，关闭推荐后仍可明确授权主责，失败换人后核对第 2 版分配，四个提供者共 20 次越权全部拒绝。两例分别核对中文分镜、用键盘展开 JSON、逐字节核对 2 + 3 份下载，各验收一次，重新打开后都读回同一批原文和回执，不再显示暂停或第二个验收按钮。三人合成账本 200 = 96 + 38 + 57 + 9，原失败者 0。见 `ui16a-results.png`、`ui16a-readback.png`、`ui16a-verified.log`。
- 证据核对：`delivery-audit-ui16a.json` SHA-256 `9c4e23e8c7cb646ed606a0528cddf29411018d8abdf8db824dca168ac745c867`。核过三仓版本、API 日志及 XML、Runtime 与 Web 定向结果、打包文件清单和浏览器请求顺序。测试账号、已有事项、部分页面接口替身、三人作业由测试触发、合成模型与测试余额等边界不变。未从真实登录或建单开始，未启动正式灰度。私有测试库已关闭。

**上一轮固定版本（历史）**：API `3e5e9cf13` 80/80（48 定向 + 9 隔离贯通 + 23 事务和调度），Web `0c4184f1` 252/252 且生产构建成功，Runtime `68e14628` 121/121。另有浏览器组件验证，不叠加到上述数字。`T22-G0` 只验收隔离条件，`T22-JOIN` 仍待真实提供者核验，`T22-GREY` 不放量。

## 分镜与验收页复核（Web `bca22fef`）

- `web-pre14red.log`：原页面配新测试，5 过、2 失败，复现英文标题和缺少分镜排版。`cd6056d3` 实现后，合入树 `bcbf8ba2` 的 `web-entry-14.log` 为 523/523，`web-intake-14.log` 为 76/76。独立复核另发现纯零宽字幕；`d5b0ecc1` 增加双字段反例，`fb16c35b` 修复，见[验收页复核](review.md)。
- `bca22fef` 与 `fb16c35b` 源码树相同。`web-entry-15.log` 21 套 525/525，`web-intake-15.log` 2 套 76/76，保留测试替身的 Vue 警告。`437a9e0d` 之前的数字不累计。
- `web-prod-15.log` 测试客户端生产构建成功；`q-ui14a.log` 为 9 个路由、双人和三人两个浏览器场景，11/11 全过。两次 390px 页面都显示 0–15 秒、15–30 秒的画面和字幕，键盘展开原文，五件下载全部逐字节一致。双人合成窗口重叠 926 毫秒。`delivery-audit-ui14a.json` 摘要 `25ea34074c144cc461ae7ffe2f5c336f1d5f13a23275a1dc19e46931ed6aaaa2`。
- **反例**：`ui14a-readback.png` 已完成的进展仍带“已暂停新步骤”。`a8b2c304` 加入四个组合，原实现有两项失败。`ece92b14` 只在仍预占且暂停的在办任务显示该提示，不改变派发和收付状态。该组 13 项修复后通过。

## 固定 API 的正式定向回归（`9008ee9ca`）

以下是 Gradle 真实执行，不是快速编译探针。每组独立进程经同一把主机锁串行执行。取 `supply_<组>.log` 对照提交、树、成功退出与耗时，核对该组 `supply-<组>-result/` XML 并按类名和方法名去重。**11 组共 26 类、225 项，零跳过、错误、失败，覆盖该版全部 26 个 `TeamDeliveryCanaryTest` 方法**。后七组复用同一测试类，类数不可直接相加。证据 `api-junit-supply.json` SHA-256 `3ca67b609dd0acd6fbe214da013d0819e81516583783f0c190cfc0053e32f3fa`。当时 Web 固定在 `68b00da3`，Runtime `1423a3f35`；该回归不能证明后续 Web 的实际联调。单次目标 300 秒，超出目标仍保留耗时；硬限 600 秒。不是用户操作用时。

| 分组 | 类 | 通过 | 秒 |
|---|---:|---:|---:|
| `scheduler` | 4 | 57 | 245.562 |
| `routes` | 14 | 74 | 482.292 |
| `core` | 2 | 29 | 313.923 |
| `ledger` | 5 | 39 | 430.038 |
| `worker` | 1 | 3 | 506.315 |
| `dealsA` | 1 | 4 | 302.590 |
| `dealsB` | 1 | 4 | 284.623 |
| `identityA` | 1 | 5 | 230.202 |
| `identityB` | 1 | 4 | 229.825 |
| `resultsA` | 1 | 3 | 276.491 |
| `resultsB` | 1 | 3 | 255.229 |

- 调度组使用私有 MySQL。验出签约事务尚未提交时取消确实在 InnoDB 等共享锁，提交后才取消；较旧的可重复读快照仍显示启用，当前读拒绝；同事务改动后不沿用缓存；只读查询不阻断独立取消。
- 核心及供给组覆盖报价撤回再开、绑定变更、重复操作、短招募授权、单笔超额 1 文拒绝和直接/委托竞签。账本组覆盖同提供者逐岗入账、收款冲突回滚、受限账户、旧库更新与跨账期迟到成本；不证明真实资金划转或第三方计量。
- `worker` 使用私有 MySQL、Redis 和常驻消费者，覆盖短授权重启、主责重连与封存跨租期恢复；不是机器断电演练。`supply_deals.log` 运行 8 项时达到 600 秒硬限，退出 124，未计通过。日志确认私库自行关闭，保留失败尝试，按用例拆分后重跑，不复用残留 XML。

## Web 回归复现（独立源码快照）

- 旧实现 `68b00da3` + `638eecd8` 测试：`web-pre11-reg.log` 28 过、11 失败，包括委托使用推荐、刷新旧候选和已签仍提示尚未预占。`137d767f` + `48d61c45` 测试：`web-pre11-recovery.log` 45 过、15 失败，含查原失败恢复、过期 ID 遗漏与下述弹窗问题。`ee65a5f7` 同版源码与测试：`web-pre11-green.log` 实际 59 过、1 失败，未按文件名计成功。见[追加复核](review.md)。

- `web-pre11-scope.log` 补上原生关闭事件并对旧实现检验同 ID 更新，64 过、2 失败。`3b81126c` 的同一组测试 `web-pre11-last.log` 66/66。首次合入 `437a9e0d` 与此版本源码树相同，不累计为多组通过。

### 入口与构建（Web `437a9e0d`）

- `web-entry-11.log` 21 套 520/520、`web-intake-11.log` 2 套 76/76。仍有测试替身的 Vue 监听源、组件解析和 TMX 相对地址警告。`npm run build` 成功，保留大分块告警；两次声明文件生成差异均与旧版相同，未纳入代码。
- `web-prod-11.log` 默认配置构建成功，但**缺少 `VITE_OAUTH_CLIENT_ID` 无法形成身份范围**，即使收到测试用户资料也不读首页。用与测试 JWT 一致的 `VITE_OAUTH_CLIENT_ID=client` 重新构建 `web-prod-11c.log`，2 分 44 秒，`dist/index.html` SHA-256 `047f1b6f707ea1df407ebc83b75d3dfbf24376600df463d29a3b3272e23b06f9`。不能把该测试标识配置到真实租户。
- Chromium 390px：首轮 `web-shell-11c`、`q-ui11a` 能到列表，未打开详情。`web-shell-11d` 查出目录替身给了对象而非数组；改正角色目录及名册分页形状，`web-shell-11e` 可点进详情，团队选项接口 404 时无“比较分工办理”。这是本机打包页面的模拟入口检查，用户资料、登录奖励、非任务服务不作验收；未修改真实认证逻辑。

## 双人和三人浏览器复验（固定 API `9008ee9ca` · Web `437a9e0d` · Runtime `1423a3f35`）

以下是与 Gradle 分开的本地探针。浏览器操作实际 Web 代码，核心请求经回环 HTTP 进入 Java，使用私有 MySQL、测试 JWT、合成身份、账本和执行器；无真实登录、外部站点、商业费率或模型调用。两次三人实验复用业务样本，不能合计为两名用户。

- **双人，`q-ui12c.log`**：9 个路由测试及 1 个 390px 组件场景全过。接单方见报价 59 文、内含服务费 2 文、净得 57 文，确认成功后丢响应，以同键查原，撤销再确认。发单方从事项加载候选，手选分属不同用户的两位外部好汉，确认一次共 160 文。私有 Redis 常驻调度，两支合成执行从消费成功到封存响应窗口重叠 **935 毫秒**，不是模型推理加速率。Java 驱动只改合稿；页面核两件、下载首件逐字节比对、验收一次、刷新查原，另验结果篡改拒绝。`ui12c-verified.log` 及 `ui12c-inputs.txt` 保留证据。`q-ui12a` 私库进程丢失、`q-ui12b` 旧套接字误判就绪，两次均未跑成浏览器场景，不计通过；后改为同一进程组管理并核对本轮 PID、端口和就绪日志。
- **三人，`q-ui11b.log`**：桌面组件先预览推荐不签，再授权。服务端已提交但丢成功响应，刷新按原键查到成功，再注入选项 503，第二次查原仍用同键，未重复提交。撤回后余额 2000 文，无预占或派发。关闭推荐并验证服务端确实拒绝推荐，390px 打包页仍可从最近事项进入，键盘退出后焦点回到按钮；按授权名单试算，预览并授权各一次，不签试算。主责 b、分镜 a、问答 c，指定 d 作替补。测试触发招募，签后主责停接新单，a 失败换 d，沿用一次预占和原会话。四位提供者分别尝试读团队、待验、正式成果、代验收和取消，20 次全部 404。该轮验收在组件完成；首页缺时间戳时任务分区不可用，补测试时间后发单人可见、提供者不可见；个人分区缺表降级，非数字任务键无计划标题，不能计为完整首页。不把非核心接口替身或拒绝回包计作通过。详见 `ui11b-verified.log`。
- **三人打包页面，`q-ui13a.log`**：补齐个人工作区执行表后，断言最近事项的个人和任务分区均完整。用 390px Chromium 从 `/juyiting` 最近事项进入授权，再从首页打开待验事项。分工显示 b、c、d，第 2 版分配，总计 200 文含服务费 9 文。核对三件、下载首件比对字节后只确认一次；重新进首页再开已完成事项，读回原操作、同一成果地址和三件相同原文。发单余额 2000 → 1800，a/b/c/d 分别得 0/96/38/57 文，平台 9 文。与上轮一样，分工的手选试算不触发直接签约，四个提供者共 20 次越权均拒绝。核对 `ui13a-verified.log`、`ui13a-inputs.txt` 和 `web-dist-11c.sha`，后者 SHA-256 `3c0e78e89807c5aaa73c40a7954bb58e5c2912c5df8e44f83353129a678b975b`。授权撤回故障仍在桌面组件注入，任务作业由用例触发。用户资料、列表、名册等为替身，非团队报价、事件流等未接入。**不是从真实登录、创建事项开始的整站灰度。**
- **发现的可用性问题**：`ui13a-results.png` 中验收标题直接显示 `faq/shots/social`，分镜以 JSON 展示。能下载并不代表用户能快速核对时间与画面。这一版只认定链路可用，不认定交互验收完成。

## 接单与协商补验

- 在测试专用非零分区上，提供者通过 JWT HTTP 自行开启、关闭、重开、查回执；发单人用任务授权的候选列表，不按用户去重。`a34379eba` 起，隔离链路用实际策略、身份与绑定 DAO、安装表、资料快照和链接、私有文件、工作区输入、托管准入及资金来源查询。`q-access2/3/4`、`q-materials1`、`q-greyaccess1` 是分阶段探针，不累计。原预览后关单重开、断开资料链接或撤下外部目标均需拒绝旧签约；已经签订且仍有授权的任务可继续交付结算。
- 反例先于结论：`q-route-red` 与 `q-route-green` 中开关未覆盖高优先级配置，均不能作证。修正注入并断言实际值后，`q-route-red2` 的旧实现仍接受停用推广的订单，`q-route-green2` 拒绝。`q-boot-red`（`d08889166`）只登记议事和能力表、没有团队发现请求，预览竟可用。`q-boot-green`（`6a7ec966f` + `9cca79914`）通过协商、停接与继续结算、丢消费响应、三人替补共 4 项。快速探针用独立私库生命周期适配器，不代替 Gradle。
- 该阶段供给边界：测试仍注入 `agent_team_capability`、`economy_team_offer/eligibility/control/fee` 以及专用账户。真实供给发布、报价同意、资格背书、受信执行及账单链没有由这些测试证明。仍是测试 JWT、合成账号和本机适配器，议事注册与 job 由用例触发；禁止删除 `synthetic_only` 或生产拒绝条件以换取放量。

## 连接与收尾复测（API `2f8313bcb`、Runtime `1423a3f35`、Web `0c4184f1`）

- 同一凭据重连：`q-channel-red` 旧服务仍可预览；`q-channel-green` 重绑修复但固定临时库重名，改隔离库名后 `q-channel2` 3/3。`bridge-renew.log` Node v22.22.0，132/132，零跳过。测试覆盖续期和普通会话不空扫。
- `q-race1`：在同一事务第一笔已进入后令第二笔失败，503、查原 404、无部分入账。验收、取消和退改竞争只取消 200、另两项 409，全额释放。`q-orders1` 是人为控制顺序的另外两次探针：验收先成功只扣一次，退改先成功仍预占，不是无序竞争胜率。`q-channel2` 再次覆盖三竞取消获胜。
- `q-ui7a.log` 9/9（8 路由 + 390px 浏览器组件），`ui7-verified.log` 复核。使用实际详情与候选，手选两名外部成员，退改仅合稿，验收前查看两件、下载第一件、只扣一次、刷新查原及篡改拒绝。两路合成执行从 consume 至 stage 窗口重叠 894 毫秒。Java 用例穿插驱动，不是登录全站或真实推理。
- `access_routes.log` 进入测试后达到 600 秒上限，退出 124。未取旧 XML，后续两组没有启动。这一版没有完整 Gradle 通过结论。

## 本人供给与签后换人（API `86671aa59`、Web `7b2965b5`、Runtime `1423a3f35`）

- 供给改用测试目录 + 本人 HTTP 逐岗确认，不再直接写能力和报价。`q-supply01` 有两次 403：暂存探针仍按文件路径读旧开关。使用仓内测试配置后 `q-supply02` 三项全过：收款资格异常全回滚及同键再试、撤销再开拒绝旧签、无声明和重连失效。非测试配置没有放开。合成账户、资金资格、目录、费率、执行器仍由夹具提供。
- `q-swapred01`：签后主责停接新单，分镜失败不能自动换人。换人按原预占持有版本和摘要重报变化岗后，`q-frozen02` 5/5（3 事务测试、三人换人及外部策略关闭后原单收尾）。`q-frozen01` 类选择器有误，未计入。
- `web-supply01.log` 定向 266/266。`q-ui8a.log` 10/10（9 路由 + 1 浏览器场景）。390px 提供者组件见 59 文、2 文服务费和 57 文净收入，首次确认服务端 200 后在本地丢响应，刷新以同键查原，撤销后重新确认。发单人组件随后手选两位外部好汉，退改、查看、下载、验收和刷新。合成分支窗口重叠 2217 毫秒。浏览器由测试注入身份和本地会话，非整站登录或真实支付。不要把两侧组件测试表述为线上用户验证。

- `web-prod-6.log`：`npm run build` 成功，2 分 41 秒，`dist/index.html` SHA-256 `02fa7455aeff31cb35e194583d5af3f1f5772da8beb275e2bd5626543b674db2`。保留构建生成的声明差异证据，未纳入业务改动。

### 再审后供给边界（API `1999bf488`）

- `q-gates01.log` 9/9：6 项核心风险与 3 项隔离 HTTP 场景。停供给时预览和新签 503、旧预览查回 409；撤销重开不复活旧预览；授权内同岗改选后可取消；已签停接者仍可交付并结算。
- `q-gates02.log` 40/40：经济与核心私有 MySQL 回归。两组均零跳过，使用显式重编相关类的快速探针，不是全量 Gradle 结果，不能外推到其他版本。

## 常驻调度与账务复测

- API `70c66eee5` 的 `q-exact02.log`：36/36、零跳过。用单独 MySQL 和临时 Redis，加载调度与 Job 配置；验证同键继任租约仍在途时旧令牌三种操作均失败。停止调度、两支都在双租约内封存，等待真实截止后仅开恢复补采纳，再开派发完成合稿、验收和分账。这里重启的是调度上下文，不是整台主机宕机。`q-exact01` 是预集成检查，不能替代此证据。
- `q-res01` 至 `q-res04` 为前序分步探针，覆盖委托重连、恢复和合成迟到回单的不同实现；先前在队列行消失后验证旧令牌不作为并发证明。`q-meter01` 选择了错误包名，未启动测试，不计通过。

- `q-meter02.log`（`8e45bd8e3`）33/34：原生收件箱夹具启用灰度却没开供给；保留原拦截，不放宽服务端。`q-meter03.log`（`d38c838ae`）3/3：先验默认关闭仍可办已签任务，再显式开启。另验双人 160 文整批结算后三次执行仍保留 3000 微单位，回单核销为 903，重复不再计入；取消退清用户钱包后，一笔迟到 1100 触发熔断，另一笔 1000 保留未知，任务不复活。
- `q-gates03.log`（`9f2af0ffe`）19/19：调度 16 项、短委托中途失绪与普通故障退避 2 项，另有 25 秒授权的真实常驻冷启重签。20 秒失绪反例在确认下次重试时刻后手动提前 `recruit_at`，不可当作真实换主计时。
- `q-meter04.log`（`9008ee9ca`）3/3：保留旧库、重复应用脚本、合法回单重放，错误域、金额、状态、标识和摘要不回填。另用 JWT 暂停后两支均不能领取，恢复后正常执行；等 FINAL 已消费、第一份输出尚未上传时再暂停，原执行仍能封存、交付、验收，三次执行无重开。这里没有覆盖暂停与同一个消费请求争锁的全部时序。
- Web `web-entry02.log` 未启动测试，原因是旧父组件夹具不认识新增子组件。仅补测试夹具后 `2ea9222f` 的 `web-entry03.log` 480 项通过；`web-prod-8.log` 为业务源相同的 `a8a105ef` 构建，不能替代后续快捷提交修复的复验。

### 快捷提交与身份隔离（Web `68b00da3`）

- `web-entry04.log` 481 项通过，`web-intake04.log` 76 项通过。验证旧账号异步详情不能进入新账号，旧组件属性刷新前同步提交表单或直接发事件不为新用户建意图、不发 POST，新用户正常创建不受影响。另验需求及资料接入。仍有 Vue 测试夹具警告，不是整站登录与切号验收。
- `web-prod-9.log`：`npm run build` 成功，用时 1 分 47 秒，`dist/index.html` SHA-256 `b18eb2a345c69f65f966729af2e979704247b82c25f019359d5895a278918a2a`。分块体积和浏览器数据版本有警告。构建生成声明与前一轮差异逐字节相同，已单独留档，不混入源码。

- `q-ui9a.log` 10/10，零跳过，`ui9-verified.log` 复核。390px 提供者确认丢回包后同键查原、撤销再开；发单侧加载真实详情和候选、手选两名来自不同用户的好汉并确认一次。私有 Redis 常驻调度，合成两支 consume 至 stage 窗口重叠 2034 毫秒；Java 驱动定向退改，浏览器查看两件、下载第一件逐字节核对，整批验收一次，刷新查回同一回执和两件原文。采用注入测试会话，不代表真实登录、模型并发或正式灰度。

## 使用路径与决定

- 办事 → 普通事项详情 → **比较分工办理**。在可指派、已有合格资料和供给的场景展示分工方案；资料或人选不足时补齐再预览。单人路径保留，不加必选步骤；不把组队做成要求用户先维护队伍的一级入口。资金任务、定时来源不在本入口。签约后看**分工进展**，有待决问题先答，再决定退改、验收或取消。
- 默认推荐并由用户确认，也可手选，或明确指定主责和预算、候选、转交范围及期限后授权一次招募。不是普通聊天中的委托。按接单资格，不按所属用户去重；身份、租户、接单许可和材料范围仍须逐项验证。可关闭替补；原贡献、未知调用、涨价、扩权不能静默替换。
- 正式成果在进度中可读，验收弹窗先核对当前批次、逐件摘要和正文；不是通用文件浏览器。文本可复制、下载，整批确认后按已签清单分账。只改某件须有明确目标，不能从闲聊猜测。五人的图仅离线校验，未开放五人模板。

## 证据分层

| 区域 | 实际检查 | 局限 |
|---|---|---|
| 并行开发 | `agent-models`、`parallel-writing.json`。新派子任务使用 `gpt-6.3-astra` High；首批 CORE、BRIDGE、UX 在独立目录的有效编辑交集为 12 月 28 日 00:05:10–00:11:05，分别记录 10、7、7 次编辑 | 是开发并行，不是多模型调用并行；不以排程 19U 宣称实测速率 |
| Web | `web-joined3.log`，`0c4184f1`，相关用例 252/252，`web-prod-5.log` 生产构建成功（产物入口 SHA-256 `e55a6e19f7496f55da7a14682af61f6b55a1bd914d2945239058adffd432156f`），仅撤回此次生成的类型声明差异。覆盖原办理、团队操作、切号、验收与成果读取。前版行为回归 `web-behavior.log` 275 项 | 非全站回归；单测出现 Vue watch 警告 |
| Runtime | `bridge-joined2.log`，`68e14628`，121/121；普通和团队命令协商、隔离、租约、材料限制、断线恢复 | 联调时普通队列为空，团队执行为合成适配器，不是付费模型 |
| API 早期 | `g0_joined2.log` 与 `g0-joined2-result/`，`457c74021`，12 类 48/48，零跳过；`q-result1.log` 暂存成果接口与路由 8/8 | 前一提交与快速编译探针，不能代替最终树回归 |
| 数据与事务 | 早期定向 `q-linked1` 14、`q-swap-sql2` 7、`q-native-final` 4、`q-dispatchd1` 11、`q-mu-draft` 9。覆盖私有 MySQL、原键、授权、资金冲突、换人和租约等不同子集 | 分包证据；不等于在同一进程完成 [28 组注错](acceptance.md) |
| 浏览器 | `q-w2.log` 的甲甲、甲乙、乙甲、乙乙四组合通过；乙丙打包失败，修正探针后 `q-w3.log` 通过 390px 推荐签约、暂停、恢复和刷新 | Vue 组件和本机 JWT HTTP；前次候选请求未放行，不能作为手选证明 |

### 贯通与故障核对

1. 早期 `q-ec2.log` 在 `3a0c7fa0a` 加未提交改动上定向通过 12 项，其中 7 条集成路径；集成用例源码摘要与随后提交的 `75fd6dbd3` 相符。独立测试库、嵌入式 Tomcat、JWT、Runtime 会话、隔离目录与沙箱、实际任务/账本/会话 SQL；两路输入后单独合稿。调度测试显式触发 job，身份存储、详情数据、接单资格、工作区资料、时钟调度、部分旧下游为合成或替身。
2. 通知：两份资料各有私有标记，地点冲突要求裁决，选 A；分别检查 15:30、16:10 的传播和依据。推广：只改分镜不换社群成品摘要；只改措辞仅重做合稿；原批次失效。合成费率 500 基点，双人 `160=96+57+7`；另单取消释放预占。三人委托、两并发槽、原协办两次消费前失败，换人后原授权失效，代际及分配 1→2、指派 8→9，不换预占和主责线程，`200=96+57+38+9`，原协办不入账。另有委托取消重放。上述不是生产报价。
3. `q-ec3/4` 暴露缺少固定租户环境参数及消费后旧版本取消冲突；`q-ec5` 10/10、`q-ec6` 9/9 补入非零合成租户、旧版 409 后刷新、候选及脱敏 SSE 重连。丢失两次消费响应后只查原、不重新派发；取消释放用户预占，保留两笔合计 2000 micros 未知调用预留，不伪造已花或零成本。缺受信用量账单时不得清账。
4. 灰度用例加载 `api/starter/src/main/resources/application-grey.properties`，默认不启用；测试专用 `api/agent/jia-agent-service/src/test/resources/team-delivery-canary.properties` 显式指定租户/客户端范围与单任务、三个模板和两槽。验证 Spring 条件装配、准入、精确 JWT 详情权限与协议头；不是整套 Starter 启动。未改线上配置。`prod/production` 不能通过 `TeamPolicy.isolatedScope`。

### 手机端与构建记录

`q-ui2a.log`（7 条路由 + 1 条 Chromium 390×844 探针，8/8）：从详情 HTTP 读取任务，选两份独立材料、手选两名不同外部用户的好汉、预览并只确认一次。中间由 Java 驱动独立 Node 会话、生产、合稿与仅改统一措辞。重新打开进度，读取两件正式文本，下载第一件并核对字节；仅一次验收 POST，刷新后按操作 ID GET，确认 `COMMITTED/COMPLETED`、前后正文一致、金额守恒。数据库改坏一件正文后 GET 返回 409。签约前读团队验收上下文 404 符合预期。此轮使用合成详情、显式可指派属性、测试 JWT、有限事件流，分段挂载 Vue 组件，不是外部站点全流程。

复核发现合成详情返回 `pending`，而 `projectHallTask` 仅对 `open` 允许指派。`q-ui3a.log` 改用 `AgentServiceImpl` 实际 owner 范围查询、任务与成员 SQL，并用页面相同的 `projectHallTask` 决定入口，再次通过上述两段和篡改检查（8/8，含 7 路由）。验收后实际详情为 `completed`。这是 `e367aacab` 加暂存测试的独立探针，详情测试随后提交为 `3e5e9cf13`；输入摘要及响应顺序核对见 `ui3-check-inputs.txt`、`ui3-verified.log`。两条合成 Runtime 的 consume 响应至 stage 响应窗口重叠 1082 毫秒，不是实际模型推理时间。任务来源、用户会话与浏览器挂载仍是隔离夹具，不证明从真实登录首页可达。

**上一轮 API 定向回归**：`3e5e9cf13`，`g0_joined4.log` 与 `g0-joined4-result/`，12 类 48 项全过，零跳过，225.206 秒。API 与 Web/浏览器重任务错开，`compileTaskQuoteRegressionJava` 完成。

**上一轮隔离用例**：同一 API，Runtime `68e14628`，`g0_canary.log` 与 `g0-canary-result/`，`TeamDeliveryCanaryTest` 9/9，零跳过。私有临时 MySQL 自启停，不复用快速探针的服务。耗时 408.579 秒，未达到 300 秒目标，但未超 600 秒硬限。包括默认关闭、通知两种时间/地点裁决、仅改分镜、仅改措辞及成果篡改拒绝、丢消费响应、手选取消、委托取消、三人委托换人。共 19 次成功封存，不代表 19 个用户或 19 次实际模型调用。Tomcat 关闭时有 JVM 模块未开放导致泄漏检测受限的告警，早期探针另有 Reactor 线程清理告警，未做常驻进程长稳验证。

**上一轮事务与调度回归**：`join_sql.log` 和 `join-sql-result/`，6 类 23/23，零跳过，402.184 秒。核心 9、替换 3、原生 1、经济 7、会话 1、调度图 2。覆盖同键并发、委托与直接签约互斥、超额 1 文、第二笔分录键冲突时整单回滚、扣款/释放争抢、跨日未知、受益人冻结与拒绝挪用已采纳贡献。两批长测试均超过目标，非线上时延数据。

三次独立 Gradle 运行保留各自 XML。按类名 + 测试方法去重并核对 API HEAD，19 类共 80 项，零跳过、错误或失败。汇总 `api-junit-final.json` SHA-256 `d3c69df416d98dab6f6460b0875dc7ed364812273916c094d52777b00e5a0c18`。这不是全仓测试或正式发版构建。

`g0_joined3.log`（`e367aacab`）在编译期达到 600 秒上限，退出 124，未进入测试，不能复用残留旧 XML。锁等待 0.001 秒；同机当时也在构建 Web、运行浏览器，负载较高。后续验证应使用已核对输入、独立尝试及串行重任务，旧失败保留。

## 评审发现及处理

- 灰度路由、跨域头和详情身份：限定任务与租户，拒绝未协商路径、通用查询和旧身份兜底。原四项 Web 失败见 `web-baseline2.log`（217 过、4 失败）：OAuth 初始化旧字符串、点将旧 emit 形式、旧会话函数签名、假设环境文件字面含 false。改验登录先后、显式目标、会话行为、Vite 实际加载及显式开启；未通过修改生产开关消除失败。
- Runtime 队列、未知成本：分开协商新旧命令，消费丢回应不重发；旧计划不会因缺证据被当成成功。未接外部实际账单，未知必须继续阻断相应重试。
- 用户操作：补充定向退改示例，预览丢包可查原或显式放弃，真正写入结果不明不可换键。验收按操作 ID 读回时不得再附幂等键。原通用 outputs 在灰度拒绝，新增仅本人当前批正式结果接口和前端逐件核对，不以放宽通用读取权限解决。

## 验收差距与下一轮优先级

以下是按 [验收编号](acceptance.md) 排的复测表，不以组内个别测试通过代表整组通过。出现越权、重复扣款或未知调用重发，任何一项均停放量。

| 顺序 | 编号 | 已有观察 | 下一步必查 |
|---|---|---|---|
| P0 身份与权限 | 01–03、17–20 | 五种归属、四名提供者共 20 次越权拒绝、分源材料、旧指派失效 | 用真实接单许可和资料目录串联资格撤回、重绑、并发争抢与所有旧读取入口 |
| P0 执行 | 04–06、08、11、15–16 | 消费丢回包、旧租约拒绝、只改指定分支、真实队列换租与过期补采纳 | 进程崩溃并跨租期恢复、暂停竞态、长历史上限、受信计量迟到、保留件撤权 |
| P0 资金与决策 | 07、09–10、26–28 | 问题卡、退款、局部失败换人、同价沿用、账本冲突分项 | 在同一真实服务链验收/取消/退改三竞，第二收款失败全回滚，跨账期核销并对账 |
| P0 招募与替补 | 21–25 | 双人手选、三人打包页核授权、丢回应查原、撤回、同价替补后验收 | 补撤回竞速、越价、非授权候选、扩读、迟到和多次换人上限 |
| P1 入口及兼容 | 12–14 | 打包页从最近事项进入并取回成果，另验移动组件、事件流、旧 Web 定向、五人离线图 | 完整站点冷启动和登录、切号断网、旧端及正式单人对照、可读性与成本实测 |

## 重验与放量条件

- `python3 -B specs/juyiting-task-collaboration/team-delivery-v2/verify.py` 核图、策略、依赖、文档、gitlink 与本地 HEAD；`python3 -B ops/orchestration/cyf_orchestrator.py validate` 验台账。均不是运行态验证。
- API 只经编排器持 `/tmp/cyf-gradle.lock`，串行 `-PteamDeliveryRegression=true :agent:jia-agent-service:taskQuoteRegression`，按类传 `--tests`；集成选 `*.TeamDeliveryCanaryTest`。调度模块另用 `:task:jia-task-service:test`，含 `ScheduledWorkStoreMySqlTest`。设置 `CYF_REVIEW_MYSQLD`、`CYF_REVIEW_MYSQL_SOCKET_DIR` 和未创建的独立 `CYF_SCHEDULE_MYSQL_DIR`；常驻用例须提供 `CYF_REVIEW_REDIS_SERVER` 可执行绝对路径（自建随机回环端口，非 Redis URL），必要时设 `CYF_REVIEW_REDIS_LIBRARY_PATH`。`CYF_GSS_RUNTIME_TEST_SOURCE` 指向固定 runtime 检出，`CYF_GSS_NODE_BIN` 传 Node 可执行路径。仅限自有临时盘、私有 mysqld、固定 Runtime 和 Node 路径，不连接共享端口。Web 执行定向 Mocha、`npm run build`，浏览器持单独锁。Runtime 在 `runtime/conf/codex-bridge` 执行 `node --test --test-concurrency=1 test/skill-conversation.test.mjs test/team-node.test.mjs ../cyf-agent-runtime-v1/test/team-transport.test.mjs test/native-conversation-wakeup.test.mjs`。
- 尚不能放量：真实端到端用户身份与存储、多实例切主与进程级灾恢复验、全量反例、真实模型调用重叠及用量核销、完整灰度站部署均未验。没有正式费率与单位经济性结论。未完成 30 组盲评、10 位目标用户无指导操作、7 日复用；不能据自动化测试宣称易用性、行业最优或商业化达标。
- 下一道门：先在隔离条件下补齐高风险反例与真实提供者，保留停新、停派、查原、撤销、退款、对账通道。只有具备适当环境及权限才进入真实双人、三人、用户试点；不得用现有测试开关直接上线。
