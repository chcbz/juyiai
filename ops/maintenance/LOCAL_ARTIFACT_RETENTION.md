## 2026-11-23 任务区72小时自动退役（用户明确覆盖此前任务保护）

## 2026-11-23 仅夜间闲时清理与严格资源预算（覆盖每小时统一调度）

- 唯一定时入口 `/etc/cron.d/cyf-host-cleanup` 改为每天北京时间 **03:15** 启动同一个 `cyf-host-cleanup.service`；无每小时/白天/低空间追加调度。下次计划2026-11-24 03:15，Cron依赖主机正常运行，不补跑错过的窗口。
- service先运行 `/usr/local/libexec/cyf/idle_cleanup.py`：仅03:00–05:00允许准入；MemAvailable至少1GiB、1分钟load不超过CPU数×0.70，并采样2秒确认CPU非idle/non-iowait忙碌比例不超过30%、iowait不超过10%。读取失败保守跳过。忙则当天不清理，下个夜间再试，不每小时重试。这里只是启动准入，不是运行中持续暂停器。
- `system-cyfcleanup.slice`：CPUQuota=20%（0.2个核）、MemoryMax=512MiB、TasksMax=64；本机cgroup-v1 blkio对/dev/vda限读5MiB/s、写2MiB/s。Nice19、idle IO继续；service超时45分钟、停止等待30秒，只终止清理cgroup，不杀生产或其他任务。块IO带宽限制不代表所有页缓存/元数据操作零影响；资源受限/超时可能中止本轮，原审计intent及安全重验仍保留，下个夜间重试。
- 备份24h、任务72h、历史产物6h等候选年龄及原删除范围不变。实际回收等闲时轮次，正常也可能晚近一天；连续忙/锁忙/中止会继续延后，不承诺严格24/72小时删净或保证45GiB。
- 当前仓库 `ops/orchestration/local_release.py` 的回传包即时清理钩子改为仅记录deferred，不启动helper/扫描/删除、不更改构建发布结果；由同一夜间入口补扫。旧历史脚本快照未重写，未新增定时任务。
- 系统tmpfiles/logrotate/journald/MySQL binlog不变；任务区外缓存继续保留。helper主逻辑与主机主清理流程不变。源码镜像与部署配置同步。
- 12项闲时准入、5项统一流程/调度、3项发布钩子测试通过；真实service白天启动验证正确SKIP、未清理载荷。用同slice内仅sleep的临时service核实CPU/内存/块IO实际内核限额，不执行压力测试或载荷清理。
- 审计：`/home/isp/baks/host-cleanup/idle-schedule-20261123/`。旧章节中的每小时调度与即时收尾仅为历史。

## 2026-11-23 自定义清理统一入口与调度（覆盖旧独立Cron）

- 唯一定时入口为 `/etc/cron.d/cyf-host-cleanup`：北京时间每小时 **:20** 启动 `cyf-host-cleanup.service` → `/home/isp/bin/clear_disk.sh clean`。移除原03:15/13:15、:45压力探测、独立备份:20和任务:35 Cron，以及两个独立TTL service；不是停用备份或任务清理。
- 主入口现有流程统一执行Flow下载/回滚包收敛、备份24h、历史构建产物6h、完成回传包、终态发布历史、任务72h；这些阶段不依赖磁盘压力。随后仅可用空间低于5GiB才执行原临时发布载荷/空Chromium目录/交付文件/轮转日志压力清理，恢复目标8GiB。保留各helper模块，不把所有代码拼成单文件，不扩大删除范围。
- 备份24h及任务72h的计时与例外不变；任务区内72h覆盖规则不变。锁/证据/摘要/路径边界及半核slice、Nice19、idle IO不变。service正在运行时合并触发，不并发另起；锁忙或变化下轮重试，执行时间无到秒保证。
- 构建/发布结束的即时回传包收尾钩子保留，仍调用同一helper，定时入口补扫；不是额外Cron。`cleanup_pressure_probe.py`仅留手动兼容，不再调度。仓库 `ops/maintenance/clear_disk.sh` 兼容入口改为委派主机主入口，不再调用旧Runtime两批保留器。
- 系统tmpfiles、logrotate、journald、MySQL binlog自身清理未修改。任务区外共享缓存继续保留；不增加审计TTL、不改45GiB目标为自动配额。
- 本次调度整合审计：`/home/isp/baks/host-cleanup/unified-schedule-20261123/`。旧章节中的调度时间是历史，不再是当前配置。

- 2026-11-23首次实跑：363个任务/批次、175627文件/链接及112942目录已删除，最终根盘已用43.075GiB、可用15.791GiB，45GiB目标已达。首轮14项因共享硬链接ctime变化停止且未强删；同轮跨单元误判已修复、30项隔离测试通过，复核service成功、0候选/0错误（91近期、1绑定源排除）。当前程序/6控制文件及生产进程不变、API健康UP。完整审计：/home/isp/baks/host-cleanup/tasks-ttl-run-20261123T1624/REPORT.md。

- 用户要求 `/home/isp/tasks` 内容只保留三天，并明确超过期限的未结束、仍被引用或含活跃缓存的任务也“不保留”。本节覆盖此前任务区不得按TTL整树删除、任务完成证明、引用/.keep/占用和任务内源码/测试数据库/证据/缓存保护；不扩展到任务区外。
- 按任务内全部条目的最近 `max(mtime, ctime)`（含目录及软链接自身、不含atime）计算，严格超过72小时成为候选；不是目录名日期、创建满三天，也不是每天零点。最近被继续写入或元数据更新的整个任务重新计时，持续更新者可能保留超过三天总寿命。
- 普通一级任务整树退役；`cyf-local-build`、`cyf-build`、`cyf-local-artifacts`、`cyf-build-evidence`、`cyf-local-mysql-sockets`按直接子批次/条目计算，防止新批次替旧批次续期。顶层AGENTS.md及集合容器是管理骨架而非任务载荷，不删除。
- 不要求Owner登记结束、不以FD/cwd/exe/mmap、跨任务引用、current/rollback、最新两批或.keep保留到期任务；源码副本、独立测试数据库、报告及任务内依赖一并删除，不做载荷备份，不补写任务完成/发布成功。会使其他任务的共享工具或历史路径失效；不杀进程、不重启/部署/迁移。
- 物理删除边界仍固定：不跟随符号链接，硬链接只unlink任务侧名字，不改共享inode内容/权限；不跨设备/子挂载，排除活动或fstab登记的绑定源。当前 `/home/isp/tasks/cyf-single-tenant-migration` 对应 `/var/lib/cyf-single-tenant-migration` 绑定，明确排除。任务区外现用程序、生产数据库、长期state及 `/home/isp/cache` 不在授权范围；旧state兼容链接/host-layout不改、不重建已删历史载荷。
- helper `/usr/local/libexec/cyf/tasks_ttl_cleanup.py`，源码镜像 `/home/isp/wsps/cyf/ops/maintenance/tasks_ttl_cleanup.py`；clear_disk在空间阈值前执行；另每小时北京时间 **:35** 由 `/etc/cron.d/cyf-tasks-ttl` 启动 `cyf-tasks-ttl.service`，不依赖空间压力，不替换原03:15/13:15或:45压力探测。半核slice、Nice19及idle IO保持。
- 原host→clear-disk→Flow→API→Web→Runtime→Gradle→orchestrator锁非阻塞复用，不删除/替换锁。锁忙下轮再试，不是永久活跃豁免；删除前元数据重验，新增/变化条目或异常会停止该单元并报告，不保证到秒删除。该独立TTL不受旧产物300文件/180秒预算限制。
- 元数据审计 `/home/isp/baks/host-cleanup/tasks-72h/audit.jsonl`，16MiB轮转留一份前代；不复制任务正文或制品。部署预检与测试证据 `/home/isp/baks/host-cleanup/tasks-ttl-20261123/`。策略安装阶段仅作只读预检（后续真实删除见本节实跑记录）；预检377个过期单元、77个近期单元、1个绑定源排除，采样不是静态删除白名单。

## 2026-11-22 Web历史构建包共享摘要误保护修复（整盘审计）

- 已修正rebuildable清理器：经校验的LOCAL Web schema2中，单个静态资源、共享依赖和测试报告的已知64hex摘要不再误作整包current pin；source commit/tree、整包SHA/path、backup、绝对路径/未知字段及真正current/rollback保护不变。API/Runtime和旧Web格式不放宽。
- 沿原显式发现根、最近两批/6小时、全部锁/占用/路径/挂载/.keep/权限/摘要/证据和每轮300文件/180秒删除预算自动清理；不登记任务完成，不动缓存/源码/数据库/会话/现用程序，不迁移、不部署或重启。主机helper及仓库镜像一致，既有定时任务自动生效。
- 本轮实删17个历史Web最终包，毛回收1.686GiB，34份非程序证据SHA复核通过；7个生产/台账文件及服务进程不变，API健康UP、MySQL/Runtime active。132项Python和92项Shell检查通过；4个非候选Web包保留。
- 完成整个根文件系统du与df对账（排除同盘绑定别名），差仅6.375MiB；删除但仍占用仅116KiB。结束根盘已用55.562GiB，45GiB目标仍未达到，不能宣称所有历史状态已清空。审计：`/home/isp/baks/host-cleanup/root-audit-20261122T1913/REPORT.md`。

## 2026-11-20 控制机任务分区已完成

普通产物显式发现根为 `/home/isp/tasks/cyf-local-build`、`/home/isp/tasks/cyf-build`、`/home/isp/tasks/cyf-local-artifacts`；保留legacy根并按已登记inode绑定转换/去重。完成登记支持 `/home/isp/tasks` 直接任务，兼容旧台账不改写；发布pin保留旧字符串并增加新路径，不能因目录改名失去current/rollback保护。API/Web外层回传发现覆盖新任务区。原格式、来源/年龄/pin/占用/锁/证据保护不变，不新增全任务TTL，不自动登记完成。`/home/isp/cache` 不在可清理根中，全部3份迁入缓存继续保留。

旧入口转换只接受root所有的 `/usr/local/libexec/cyf/host-layout.json` 中显式源/目标与inode/设备/权限绑定，再保留原严格物理路径校验；不是任意resolve。主机helper与仓库镜像一致。SSH worker无此主机清单时不转换、不改变其独立数据盘路径。最终审计：`/home/isp/baks/host-cleanup/state-separation-final-20261120T152015/REPORT.md`。

# 本地构建包与产物自动保留（核对：2026-11-19）

## 备份统一24小时过期（2026-11-20用户授权，覆盖旧备份保留规则）

- 用户要求所有备份只保留1天；统一按备份完成/文件创建时间的保守上界超过24小时退役，不再保留最近两批、current pin或固定回滚例外。失去对应恢复能力是该策略的明确结果；不伪造恢复点或改写生产安装成功记录。
- 范围为`/home/isp/baks`实体备份，包括Runtime状态/old-program、Flow/生产/旧API与Web回滚、配置/SQL备份及今后新增实体备份目录。`host-cleanup`是清理证据/审计，不作为备份删除；兼容根软链接不跟随、不删除。
- 新入口`/usr/local/libexec/cyf/backup_ttl_cleanup.py`，仓库镜像`ops/maintenance/backup_ttl_cleanup.py`。`clear_disk.sh`原Runtime备份阶段已改接新入口，在空闲阈值前执行；旧`runtime_backup_cleanup.py`保留其备份/恢复功能，不再作为定时备份保留入口。旧自动最近两批/current/shared-closure例外不覆盖本节。
- 每小时:20通过`/etc/cron.d/cyf-backup-ttl`启动`cyf-backup-ttl.service`，不依赖磁盘压力；原03:15/13:15全量清理和每小时:45低于5GiB探测保留。半核slice/Nice19/idle IO不变。24小时是候选年龄，实际在下一轮执行，锁忙或在途会延后，不能宣称到秒删除。
- 防误删仍保留：原host→Flow→API→Web→Runtime锁、路径/挂载/.keep/权限/在途及FD/cwd/exe/mmap检查。仅unlink备份侧条目，不跟随符号链接，不chmod/改写共享inode，不删现用路径、源码、数据库或活跃/未知缓存。共享链接不再要求完整闭包，但占用中的inode仍跳过；仅最后一个链接删除时计算释放块。
- 删除前记录`BACKUP_EXPIRED.json`（单文件为同名`.expired.json`）；这些标记明确不是恢复证明。审计`/home/isp/baks/host-cleanup/backup-24h/audit.jsonl`，按16MiB轮转并留一份前代。Flow清理仅接受路径/摘要/年龄绑定的显式过期记录来容忍已删除pin；未知缺失仍拒绝，生产安装/回滚工具安全检查不放宽。
- 11月20日09:25左右Runtime旧备份由用户确认的另一次操作清空，不计作本轮回收。本轮实删18个过期备份文件，毛回收507904字节；今日两批Runtime及两份不足24小时API JAR保留。29项helper隔离测试、6项过期回执测试、90项Shell测试通过；API健康UP/摘要MATCH、MySQL/Runtime active。审计：`/home/isp/baks/host-cleanup/backup-24h-20261120T092538/REPORT.md`。45GiB目标尚未达到。

## 构建回传包统一自动清理（2026-11-19用户后续授权，覆盖此前部署后规则）

- 2026-11-22修复任务名漏扫：发现与准入共同识别`cyf-`、`jyt-`、`workbench-`及`hall-`任务根，覆盖其受限深度内的重试/修复子目录；仅标准回执与包内result/source绑定的外层回传包适用。未放开任意目录、全任务TTL或缓存删除；完整摘要、证据、锁和占用保护不变。核验及实际清理结果见`/home/isp/baks/host-cleanup/hall-transports-20261122T1010/REPORT.md`；不代表其他历史状态已全部清空。

- 用户明确要求“不管有没有部署回执，统一自动清理”。识别为已完成回传的API/Web外层输出归档，无论BUILT/FAIL、已部署/未部署，均自动退役，不要求RELEASED/健康回执，不等待6/24小时或最新两批，不替Owner登记任务完成。
- 仅删除明确任务路径内的`api-output.tar`/`web-output.tar`外层包；必须能由transport下载SHA/字节数和包内真实result/source识别。早期collect回执没有单独sources字段时，以下载摘要绑定包内有效commit/tree；显式来源冲突仍拒绝。不把同名最终Web包、源码包、缓存、实际安装包或回滚备份当作外层回传包。
- 发布/构建原锁、完整进程FD/cwd/exe/mmap占用、路径/权限/单链接/.keep/挂载及摘要稳定性继续保护；在途、锁忙、来源/格式不明仍跳过自动重试。不迁移，不动现用程序、源码/Git、数据库、会话/身份、活跃或未知活跃缓存，不删除/替换锁或中断其他任务。
- 删除前把所有受限大小的非程序成员、日志/测试结果及嵌套API非JAR证据或Web构建清单压缩留存到`/home/isp/baks/host-cleanup/deployed-transports/<外层SHA>/`，保留原result/transport原文与intent/removed记录。流式校验嵌套包与构建摘要，不要求独立最终包副本，不伪造安装成功。
- 入口保留`/usr/local/libexec/cyf/deployed_transport_cleanup.py`（文件名沿用历史，不代表仍需部署）；仓库镜像`ops/maintenance/deployed_transport_cleanup.py`。`clear_disk.sh`在空闲量阈值前执行，03:15/13:15和每小时:45低于5GiB压力触发不变；现行`local_release.py`在最终证据保存后对成功和失败结果均尝试收尾，异常不改写原构建/部署结果。旧快照/自定义入口由定时发现补清，不宣称全部已即时接入。
- 本轮实现/测试/实际回收结果见`/home/isp/baks/host-cleanup/unified-transports-20261119T1730/REPORT.md`。前序部署回执限制与调查报告只表示当时策略，不覆盖本节。


## 历史前序：2026-11-19部署后退役（部署限制已被上节覆盖）

- 用户明确授权所有构建回传包部署完即删；仅在成功部署和健康验证有真实回执、源码/制品摘要匹配后退役，不再逐包询问、不等待6/24小时或最新两批。该豁免只针对识别的回传外层归档，不扩到最终安装包、源码传输包、备份、缓存、源码或数据库。
- 活跃缓存和活跃任务继续保护；无占用不代表已部署。未部署、失败、发布中、来源不明、锁忙、keep/挂载/链接异常及无最终验证证据的包保留，记录原因，不伪造完成回执。
- 已安装 `/usr/local/libexec/cyf/deployed_transport_cleanup.py`，目前严格识别API/Web的 `api-output.tar`、`web-output.tar`及原SSH transport receipt和同批最终RELEASED回执；其他命名/组件/格式仍保守跳过，不能称所有自定义入口已覆盖。
- 删除前保留全部受限大小的非包成员及摘要。API独立最终包已被原历史清理退役时，流式验证回传内包及application.jar与成功安装回执一致，并保存包内全部非JAR证据；不为清理重新生成大包。不改写原receipt、不动实际部署/回滚文件。
- 既有 `local_release.py` 已在RELEASED、健康验证和证据落盘后接入立即清理；清理异常不把成功部署改标失败，转既有定时入口重试。`clear_disk.sh` 在磁盘阈值判断前执行此阶段；03:15/13:15和每小时:45压力探测频率未改。旧快照/自定义发布脚本仍须在成功部署回执落盘后显式调用同helper，否则只由定时任务识别后补清，不能声称这些入口都已即时接入。
- 继续原host→组件release→build锁、进程FD/cwd/mmap、路径/权限/单链接/摘要/证据审计保护；不创建替代锁、不强杀任务。仅删外层回传归档，不迁移、不删活跃或未知活跃性的缓存。
- 本轮实际删除5个已核验回传包，文件块回收846802944字节（807.574MiB），根盘净可用增加814735360字节（777.00MiB，含证据留存和并发写入）；结束已用56.939GiB/可用1.928GiB，距45GiB仍差11.939GiB。32个未满足校验条件的归档保留。API健康UP/制品MATCH，API/MySQL/Runtime PID及生产制品/发布记录/共享程序链接签名不变。专项32、部署收尾/传输26、相关回归126、安装后Shell90测试通过；没有部署、重启、迁移或缓存清理。
- 审计：`/home/isp/baks/host-cleanup/deployed-transport-20261119T170250`。本轮未构建、发布、停机或修改数据库。

## 当前策略（2026-11-19用户授权加强自动清理）

**可复用构建缓存保留；未登记的历史构建输出也自动清理，需要时重新构建。** 本节覆盖此前“只清理完成登记包”及低磁盘时清理构建缓存的口径。不从产物年龄推定任务完成，不改写任务ledger或发布回执。

### 自动触发与保留

- 保留每天北京时间 **03:15、13:15** 的 `cyf-host-cleanup.service` → `/home/isp/bin/clear_disk.sh clean`；另在每小时 **:45** 运行 `cleanup_pressure_probe.py`，仅用statvfs检查根盘可用空间。可用不足5GiB才通过systemd非阻塞启动同一service，空间正常不扫描目录；在途服务合并触发，不并发另起清理器。构建包及明确中间输出在实际清理轮次中独立于空闲量执行，无收费Flow。
- 已登记包沿原 `completed-tasks.json`：完成满6小时、每组件最近两批、当前/回退/占用保护；明确退役声明仍只豁免时间与最近两批，不豁免安全保护。
- **未登记输出无需补登记或等待Owner宣告任务结束**。只在下述明确构建基目录发现；按同组件输出阶段最近修改时间保留最近两批，其余最后修改/状态变化满6小时才可回收。新文件、替换文件及新批次重新计时。此时间仅判断产物保留，不是任务完成事实。已登记路径不被重新解释成未登记输出，不绕过其既有保护。
- 两种来源的最近两批分别保守保留，当前/回退绑定额外保留；不会为了凑数量删除恢复输入。需要暂时保留某批可放置 `.keep`（含悬空链接）；开始复用已登记批次仍先 `mark-active`，正在运行的批次由构建/发布锁与进程占用保护，不能把撤销登记理解为未登记产物永久豁免。

- 6小时由service的 `COMPLETED_TASK_KEEP_HOURS=6` 设置，仅缩短最终包/已识别中间输出的等待期；CLI和直接shell默认仍24小时。只读核对生产策略须显式传 `--task-keep-hours 6`。不缩短任务依赖生命周期，也不登记其他任务完成。
- 大文件优先；每轮产物最多尝试300文件、删除阶段180秒（不含候选收集；单次安全复核不被强杀）。超出或构建锁忙留给后续自动轮次；`deferred_files`记录余量。继续每50文件让出构建锁，逐文件完整进程/摘要/证据检查不减少。其他阶段仍各有原保护，180秒不是整个service的总期限。

### 未登记发现范围

- 仅 `/home/isp/state/cyf-build`、`/home/isp/state/cyf-local-build/tasks`、`/home/isp/state/cyf-local-build/artifacts`，最多 `<batch>/<attempt或component>` 两层阶段根。不扫描整个state、worktree、生产安装、备份或任意tmp目录。
- 阶段根必须有现有生产者文档 `result.json`、`manifest.json`、`release.json` 或 `build-evidence.json`；不要求其宣告任务完成。缺失/无法读取时保留，不把未知目录或测试fixture当构建输出。
- 最终包只识别阶段根或其 `package/`、`packages/`、`artifacts/` 下的 `api`、`web`、`runtime`（可带数字版本后缀）的 `.tar/.tgz/.tar.gz`。API包还须能识别 `application.jar`；未知命名、未知格式、坏包保留并报告，不对任意压缩包兜底删除。
- API中间输出只处理该阶段 `build/jia/**` 下 `classes`、`libs` 路径内的 `.class/.jar`，且须有可读取的源码身份。源码、报告、测试XML、依赖目录和其他输出不随之删除；不递归删除阶段目录。

### 缓存与证据

- **无论空闲空间多少，都不删除可复用Gradle缓存、NPM缓存、Web共享依赖、已登记node_modules以及Node/TSX编译缓存。** 旧参数保持CLI兼容，不再授权缓存回收；包清理不调用旧缓存候选逻辑，底层unlink也拒绝缓存行。
- 未登记包删除前，把包顶层JSON/XML/log/Markdown及 `test-results/`、`evidence/`、`reports/` 文档按原字节保存到 `/home/isp/state/cyf-host-cleanup/retained-artifact-evidence/<package-sha256>/`，索引绑定原包路径、摘要、内部文档名与摘要。只流式读取，不按压缩包路径解压。单文档16MiB/总64MiB的读取保护沿本次受控证据保存约束，超限保留原包、不丢弃证据。
- 原有包外日志、测试、receipt/metadata/manifest、源码、状态和备份全部保留。已登记包仍由Owner在登记前保存唯一证据。未登记包解析/证据保存/核验失败就保留。

### 当前/回退与并发保护

- 原host清理锁、API coordinator/release、Web deploy、Runtime release锁不变；增加获取已有Gradle与orchestrator构建锁，全部非阻塞，不创建替代锁、不终止别人的任务。缺失/忙/不安全则跳过本轮构建输出。沿用既有50文件审计批次，每批结束释放构建锁并让出调度；若构建接手，不等待或抢回，余下产物留给下一次定时清理。逐文件占用/摘要/身份核验不减，避免成千class的小额回收长期阻塞后续构建。
- Runtime前一批记录兼容旧 `current.json` 以及新 `state-scope.json`（严格schema/policy/binding）+ `release-records/current.json`。不从残缺旧布局回退；新scope及前代record身份纳入逐文件复核。这只是构建产物的回退源码pin识别，不是备份归档SHA校验或完整可恢复性证明，不赋予删除state归档/old-program的新资格。
- 只读读取权威发布记录及Runtime前一批记录；源码commit/tree、外层包摘要、API实际application JAR摘要、显式路径引用与当前/回退绑定匹配时保护。未知/未确认发布状态保护相应组件，不伪造验收状态。
- 删除前复核文件/阶段身份、SHA-256、源码文档身份及完整进程快照；`.keep`、挂载、符号链接、外部硬链接、在用文件/阶段均保护。预删除审计仍用 `/home/isp/baks/host-cleanup/rebuildable-cache/audit.jsonl`。
- 数据库、生产程序、运行身份/会话、备份、源码、证据不是“可以重新构建”的输出，不在新增发现范围。

## 兼容入口与只读预案

`rebuildable_cache_cleanup.py plan --artifacts-only` 输出精确候选，无删除、无证据写入。`clean` 与 `clean --artifacts-only` 均只消费登记包及上述发现输出，不清缓存、不等待低磁盘。

既有 `mark-complete` / `mark-active` / `--retirement-reason` 保留兼容；完成登记不再是上述未登记发现范围的回收前置条件，不另建完成台账。`--node-modules` 的历史声明可读取，但不再触发依赖删除。

## 2026-11-19实施与验收

候选126项Python（含18项新增格式/预算/压力探测测试）、相邻Runtime69项Python、现行88项Shell隔离回归通过；安装文件SHA-256回读一致。旧主机Shell测试仍要求删除TSX缓存，与现行保留契约不符，本次同步仓库现行测试后通过，原失败日志保留。主机/仓库实现与测试同步；未改Runtime备份清理器、共享链接保护、最新两批/current pin或任何业务服务。本轮实跑3个历史包回收253.48MiB，结束可用1.227GiB，仍exit3/warning；45GiB目标未达，API健康及生产见证不变。真实执行回收及剩余告警见 `/home/isp/baks/host-cleanup/autocleanup-strengthen-20261119T154620/` 的审计，不把预案当收益。

## 2026-11-15实施与验收（历史）

已通过108项独立Python用例与88项Shell用例，并将候选安装到现有主机入口、逐文件回读摘要一致；原03:15/13:15计划不变。规则、源码、隔离测试、主机安装回读和真实执行分别记录。本轮私有证据目录为 `/home/isp/state/cyf-git-cleanup-20261115/automatic-output-retention/`；最终安装回执为其中 `lock-yield/installation.json`；后台实跑状态及回收量独立记录，不将启动或中止的执行重标为完整成功。此前回收41包、6.614GiB是上一轮结果，不冒充新增发现的收益。旧Flow缺失回退JAR及Runtime备份待验收可能仍令整个service报警；不绕过这些独立阶段的保护。

## 历史验证与目录变更（不覆盖上述当前策略）

## 回归与实施状态

隔离回归入口 `python3 -B ops/maintenance/tests/test_rebuildable_cache_cleanup.py`，覆盖旧依赖清理、本地最终包、每组件最近两批、当前/回退绑定、24h、busy/missing lock、未知记录、复用/身份变化、完整进程扫描、plan零删除、幂等和仅登记文件删除。只用临时 fixture，不删历史包。

源码基线：根 `136e0682c6436f7ad3122dfd9a5fffee7698c82e`；本次实际修改以 handoff 的文件 SHA-256 为准，不把未提交维护工具冒充该 commit 内的字节。主机安装/回读、自动任务是否实际消费及下一次真实发布600秒结果分别记在 `docs/implementation/handoffs/LOCAL-BUILD-RETENTION-10M-20261106.md`。旧本地准入仍已退役，见同目录 `ADMISSION_RETENTION.md`，本功能不恢复它。

2026-11-07补记：现行API schema4 LOCAL由原coordinator原生校验器确认，Web schema2 LOCAL由原Web helper及私有备份descriptor确认；保留旧Flow支持，未知schema仍fail-closed。安装文件摘要、注册与真实入口记录已保存。上述“源码基线”是历史起点，不代表本轮工具字节已存在于该旧commit。

## 2026-11-07目录归位更新

完成包显式基目录增加`/home/isp/pkgs/cyf`、`/home/isp/state/cyf-local-build/tasks`，移除`/home/isp/wsps/private-maintenance`；现有共享worktrees仅作历史兼容，不作为新工作树默认根。三个镜像的登记路径已随原子迁移更新，完成时间/摘要/身份不变。baks/private-maintenance是历史维护档案，不纳入最终包扫描。此为目录整理，不改变24h/最近两批/当前回退/进程/锁保护。详见`HOST_DIRECTORY_LAYOUT.md`。

## 后台调度优先级（2026-11-13）

完整主机入口 `clear_disk.host.sh` 在取得原cleanup锁后、启动任何清理阶段前，仅降低自身及后续子进程的CPU优先级（nice19）和I/O优先级（idle）。原因是两核主机低于既有5GiB触发线时，半小时清理会与构建及服务争用CPU。设置失败返回4，不伪报成功或继续高优先级扫描。目录/保留期限/身份/状态/摘要/全部锁及5→8GiB回收规则均不变，不扫描或修改其他进程优先级，不中止在途清理。繁忙主机上的回收会更慢；这是后台维护让出资源，不是磁盘空间充足或任意构建必在600秒内结束的保证。最小兼容入口与cron计划本次不变。

验证：`bash ops/maintenance/tests/test_clear_disk.sh ops/maintenance/clear_disk.host.sh`（仅隔离fixture）。主机安装与单独子进程优先级回读见 `RUNTIME-LEASE-SEPARATION-20261112` handoff；不能把对新入口的验证当作已改变旧进程。

本轮实测（2026-11-15）：现有service入口回收41份包、7,101,808,640字节（6.614GiB），根盘已用44.746GiB；1份API包因回退绑定保留，294份包外证据/当前文件摘要一致。定向及相邻维护回归245项Python、87项Shell通过，主机Python3.6兼容回归81项通过。包阶段再次执行为0删除；旧回退缺失及Runtime备份待验收保护令整项service仍返回4，不将其报告为全阶段成功。实际回读和日志见上述私有证据目录。


## 2026-11-20 已结束发布历史的清理口径（用户后续明确）

- “未结束”即活跃，空闲不等于结束；发布历史不因属于长期管理目录而永久保留。终态发布快照无年龄/最近两批豁免，已确认发布结束后可退役；不改写原状态、不把prepared或未知记录补成完成。
- 入口 `/usr/local/libexec/cyf/release_history_cleanup.py`，镜像 `ops/maintenance/release_history_cleanup.py`。识别API Flow schema1、LOCAL schema2的verified/failed+一致installer退出码，以及已明确完成post-hook的旧reconciliation记录。仅已结束记录及摘要绑定的旧incoming包；Web旧下载包须绑定已online_verified安装记录的真实包摘要。
- 当前API/Web `record.json`及API `approval.json`仍是部署器持续读取的安装/防重放控制文件，不当作可删历史快照；删除它们会破坏当前安装校验、下一次发布前置条件或现用产物保护。本次不删除/伪造/压缩这些控制文件，不更改生产安装器安全机制。
- 复用host→clear-disk→Flow→API→Web→Runtime→Gradle→orchestrator原锁及完整进程FD/cwd/exe/mmap、物理路径/挂载/.keep/单链接/权限/摘要复核；在途或未知来源保留。缓存、会话、源码、数据库与锁不清理。
- 已接入既有clear_disk的定时/低空间触发，在空闲阈值前执行；不新增cron，不等于发布瞬间删除，不保证到秒清理。仅保留删除元数据审计，不复制历史记录正文或制品载荷；日志16MiB轮转留一份前代。审计 `/home/isp/baks/host-cleanup/release-history/audit.jsonl`；本次执行报告 `/home/isp/baks/host-cleanup/release-history-20261120T2344/REPORT.md`。
- 本规则不表示Runtime历史会话、调度意图或所有旧下载均已判定完成；未结束/格式不明/当前有依赖的内容不能按目录名、mtime或无FD推断结束。

- 本轮实跑（跨2026-11-20/21）：删除117份终态历史记录与2个摘要绑定遗留包，共119文件、毛回收318.930MiB；当前安装/授权描述、生产JAR、完成任务登记及host-layout不变。25项helper与92项Shell测试通过；API健康UP，MySQL/Runtime active。prepared378及未取得结束证明的其他包/记录仍保留，不宣称整个state历史已全清。根盘已用约55.941GiB，45GiB未达。
