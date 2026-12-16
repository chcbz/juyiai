# Runtime recovery payload retention (2026-10-26)

User-authorized host policy: existing `/etc/crontab` starts `cyf-host-cleanup.service` at 03:15 and 13:15 Asia/Shanghai (since 2026-11-13), running `/home/isp/bin/clear_disk.sh clean` in the half-CPU cleanup slice. Runtime retention runs before the low-space early return, even when free space exceeds 5 GiB; it is not a new app automation or Flow release. The clean entry uses a fast df before retention, not a recursive diagnostic du that could delay recovery while holding the lock. Detailed du remains in check/plan and the post-low-space diagnostic path.

- Only `/home/isp/baks/cyf-agent-runtime-v1/YYYYMMDD-<batch>/` known layouts: `state.tar`, `state.tar.gz`, `old-program.tar.gz`, files/symlink entries inside `old-program/`. Keep all directories, RECOVERY, version/manifest records and other evidence. Archived symlinks are unlinked, never followed.
- Keep newest **two payload-bearing batches**, plus `current.json`'s explicit `backup` pin, all newer-than-pin attempts, batches changed within one hour, `.keep` ancestors, active batches/inodes and unsafe batches. Unsafe batches reserve newest slots rather than evict valid recoveries. Missing pin/payload, unknown activation status or incomplete process scans fail closed.
- Current record must say `verified-active`; this is historical release verification, not an assertion of continuous health. Read only safe root-owned records. Legacy `/home/isp/apps` is isp-owned 0755: allow this exact ancestor only for reading the release record, verify all ancestor identities before/after; deletion ancestry remains root-owned and non-writable by others.
- Hold existing host cleanup and `/run/lock/cyf-wuyong-versioned-release.lock` locks, nonblocking. Busy is a no-op, not an excuse to unlink locks or cancel deployment. New releases must keep using the same release lock. Reboot recreation uses tmpfiles `f`, never `f+`.
- Resnapshot `/proc` before every 100-file mutation chunk; validate complete batch before any deletion and each file signature/anchored parent before unlink. Mounts, hardlinks, insecure ownership/modes, nested `.keep`, depth >20, >100000 entries per batch or >512 unretired batches or >10000 metadata entries are not deleted. Unknown formats are not guessed.
- Completed `PAYLOAD_RETIRED.json` tombstones are not rescanned or counted against the active-batch budget; do not reuse retired batch roots. Later files under a retired root are preserved rather than inferred disposable. Small historical records can therefore accumulate without exhausting the active 512-batch bound.
- Durable pre-delete audit and `PAYLOAD_RETIRED.json` mark partial/full retirement; these recovery points are no longer complete. Audit `/home/isp/baks/host-cleanup/runtime-backups/audit.jsonl` rotates at 8 MiB (5 rotations); ordinary status/syslog remains existing host logger. No external notification configured.
- Source mirrors: `clear_disk.host.sh` is the full host entry; `clear_disk.sh` remains the minimal existing repository compatibility entry with an independent Runtime stage. Runtime helper reuses shipped `rebuildable_cache_cleanup.py`, `host_cleanup_log.py`, `host_cleanup_processes.py`; deploy together under `/usr/local/libexec/cyf/`. No builds or service restarts needed for this maintenance change.

Read-only plan: `/usr/bin/python3 -I -B /usr/local/libexec/cyf/runtime_backup_cleanup.py plan`.
Isolated fixtures: `/usr/bin/python3 -I -B /home/isp/bin/tests/test_runtime_backup_cleanup.py`.
This policy does not guarantee sufficient disk for arbitrary future workloads; non-Runtime backups, databases, current program/state, task worktrees and Flow pins remain protected.

## 必要状态备份与程序瘦身（2026-11-09用户后续决定）

优先**减少重复程序文件及不必要的备份成员**，不以旧程序重压缩作为优化主线。下面的`compact-program`保持显式手工兼容，不加入cron或未来安装的默认链路；原保留数量、current pin、锁、身份与可恢复安装边界不变。

- `runtime_backup_scope.py`供现有维护helper及未来Owner受控安装事务复用。未知文件默认保留，原有两类排除保持：精确`unified/agents/<subject>/inspection-state/<hex>/measurement/.isolated-*|.execution-*`启动探测临时目录；`codex-home/logs_2.sqlite`经只读SQLite检查确认为仅含`logs/_sqlx_migrations/sqlite_sequence`及既有诊断列时，排除该库与其`-wal/-shm`。库无法读取、列/表有变化、名字相同但语义不符均保留。程序不删除任何源状态。
- **2026-11-12范围收窄（v2）**：另排除精确静态布局`unified/agents/<subject>/codex-home/.tmp/plugins`、托管布局`unified/<64hex>/home/.tmp/plugins`中可从本地Git恢复的干净工作副本。仅在该目录确为独立Git工作树、无已跟踪修改/未跟踪/忽略文件、无submodule和隐藏修改的index标志时生效；未知/脏目录整体保留。**完整`.git`目录、历史和版本仍打包**，排除记录绑定commit。恢复后在该缓存目录执行`git restore --source=<state-scope.json记录的commit> --worktree -- .`即可离线重建；不需拉取、不清源目录、不改已有备份。普通项目仓库以及其他`.tmp`内容不受影响。
- 技能`.cyf-skill-view-staging`含原子切换恢复意图，`inbox/.../skill-install`含journal及不可变技能包，不能仅以“暂存”命名排除；与`private-runs`一并保留。v2定向测试含干净/脏/忽略/隐藏文件、静态及托管布局、公共仓库和符号链接保护，以及压缩包真实恢复后离线重建缓存与业务状态保留。
- `inspection-state`的`requests/conversations`和`private-runs`不是通用垃圾。保留完整会话、请求绑定、身份/授权、队列、ACK、幂等、用户成果、HOME中的其他SQLite及未知临时文件。不按空闲/年龄推断任务完成；不恢复旧状态覆盖新事实。
- 依据：Runtime1.3.68/source92df9eb8，`isolated-engine-profile.mjs`的`_prepareEphemeralState`逐次mkdtemp生成启动探测状态；`_prepareRequestState`及`typed-inspection-profile.mjs`的持久请求/会话恢复仍依赖原目录。诊断库已核对真实表/列而未读取日志内容。变化后需核实对应生产者，不能把本清单扩成通配删除规则。
- 新备份显式枚举成员，tar使用`--no-recursion --null --verbatim-files-from`避免重新纳入排除子树；保留ACL/xattr、权限、链接与稀疏文件，tar compare及前后清单复核成功后写该批`state-scope.json`，绑定归档SHA和发布记录摘要。归档沿用既有tar/tar.gz格式，收益来自范围缩小，不转换/重压缩旧备份。API也支持普通`state.tar`，但不能把它的大小和历史gzip包直接比较。
- 主机已安装的显式入口：`runtime_backup_cleanup.py plan-state`只读清单；`backup-state --batch <NEW_BATCH>`只写新批次，取得host→release锁并要求指定Runtime单元已由Owner停止、LoadState正常、MainPID为0、cgroup无残留及状态根无其他进程占用。工具不会停服务、启动、激活或恢复数据。原pin/既有载荷不能覆盖，失败保留源状态及诊断。
- **已接入与复用边界（2026-11-09）：** Runtime1.3.69/source`fb9aafbd4c334efe7633f147d5b986de084f45df`已通过本批前瞻本地安装器真实启用，备份`20261109-runtime-footprint-local/state-scope.json`绑定必要状态选择；新安装器及prepared证据见`docs/implementation/evidence/runtime-footprint-20261109/release/install/`。历史prepared/一次性安装器继续保留原摘要，不原地改写，也不宣称所有未来发布自动接线。下一Owner在停止写入、原子切换前直接复用`runtime_backup_scope.write_state_archive(...)`，传同批`release_binding`与log，持host→release锁且确认状态无占用；不要调用CLI重抢自己的release锁，也不必重复实现函数内已有的tar compare。保留pre-start原程序rename恢复和后启动状态兼容判断。
- Python源入口：外仓`conf/cyf-agent-runtime-v1/lib/freeze-python.py`已在新私有stage冻结后、sandbox image/manifest之前合并字节/模式/uid/gid/xattr相同的Python别名。显式磁盘`CYF_PYTHON_DEBUG_OUTPUT`用于包外保存符号并对带`.debug_info`的Python ELF执行`strip --strip-debug`，不剥离动态符号、不删pip或功能包。无该变量时只去重。原`python-artifact.py`已适配内部硬链接的安全提取，旧普通文件包仍兼容；新硬链接包须配套新提取器，不能交给旧消费者猜测恢复。不能在sandbox链接已建立后或生产app内原地执行。

- **当前Python模式：** 1.3.69仅去重，保持Python/sandbox字节摘要及现有材料能力认证，实际app约837→686MiB。strip改变认证输入，不能默认开启或重标旧认证；约626MiB仅是前期隔离strip探测，不是本版实占。
- **回收实况：** 08:48后plan保留最近两批/current，无eligible批次，未额外删除。新归档old-program继承原基线runtime目录0775，被安全清理器保留；未来回收须单独对账原manifest/存储兼容，不改权限绕过保护。

验证、实测、实际1.3.69发布及历史未发布阶段边界见`docs/implementation/handoffs/RUNTIME-FOOTPRINT-20261109.md`。

## 程序无损压缩与隔离恢复（2026-11-09）

### 现行边界

- 保持最近两批＋current pin的保留数量和现行锁/状态保护；`clean`、cron不自动压缩或转换任何恢复点。状态包 `state.tar[.gz]`、身份/授权/会话/ACK、日志及历史RECOVERY/安装记录不改写。
- 显式 `compact-program` 只把指定备份内的 `old-program/` 转为该批的 `old-program.tar.gz`。**归档不排除工具链或任何程序文件**，保留程序字节、内部硬链接、软链接、uid/gid/mode、纳秒mtime及扩展属性/ACL；没有跨批依赖，因此每批仍可独立恢复。GNU tar gzip1用于控制成本，不承诺固定压缩率。
- 责任入口仍是 `runtime_backup_cleanup.py`，复用host→Runtime release锁、进程扫描和原逐文件删除；不新增发布runner/守护程序/台账。此操作不改current发布记录，不代表应用发布或状态回退。
- 必须绑定该批原始 `current.manifest.json` 的真实SHA-256；完整源程序须匹配现有安装manifest，外部硬链接、占用、挂载、`.keep`和源漂移均停止。先完成tar compare和**全新磁盘目录独立恢复**，对元数据/内容/链接闭包复核，再发布归档及 `program-archive.json`，最后移除已验证原目录；不先删除腾空间。
- 临时归档和隔离恢复位于该批普通磁盘，需要容纳压缩包＋一次完整展开的实际峰值；不使用内存盘、不设置无依据大小门槛。旧程序已停用后的备份压缩/恢复属于安装维护，不向应用下传600秒deadline；隔离测试仍遵循CYF测试构建批次预算。
- `program-archive.json`是该批载荷的存储/恢复事实，不是新全局台账。部分目录移除失败仍保留已验证完整归档，重入只接纳原事实的剩余子集，额外文件/篡改不自动采纳；未知预存归档或发布receipt失败后须Owner明确对账，不猜测补全。

### 调用与恢复

以下命令仅是入口说明，使用真实批次和原始manifest摘要；本次未转换任何既有实际备份：

```bash
/usr/bin/python3 -I -B /usr/local/libexec/cyf/runtime_backup_cleanup.py compact-program \
  --batch /home/isp/baks/cyf-agent-runtime-v1/REAL_BATCH \
  --manifest-sha256 FULL_ORIGINAL_MANIFEST_SHA256

/usr/bin/python3 -I -B /usr/local/libexec/cyf/runtime_backup_cleanup.py restore-program \
  --batch /home/isp/baks/cyf-agent-runtime-v1/REAL_BATCH \
  --manifest-sha256 FULL_ORIGINAL_MANIFEST_SHA256 \
  --destination /home/isp/state/cyf-local-build/tasks/cyf-runtime-restore-REAL_TASK
```

- `restore-program`只创建全新暂存根；允许普通磁盘`/var/tmp`或现行本地tasks下`cyf-runtime-restore-*`，已有目录/链接一律不覆盖。归档成员检查拒绝路径逃逸、特殊文件、重复成员、软链接子路径及外部硬链接；合法绝对venv软链接仅保留为叶子，不跟随写入。
- 恢复到暂存不激活程序，不启动备份，不恢复状态。Owner仍须沿原流程检查状态兼容、停写/锁/身份、把程序安装到固定实体app并验证，之后才启动；不得直接运行暂存或备份目录。原历史RECOVERY.md若仍描述old-program目录，以本批新增存储receipt识别压缩形式，不把历史说明改写成新交付证据。
- **未来安装接续点：** pre-start失败仍用原old-program原子rename恢复；只在新进程/通道验证完成、current为verified-active、该批不在使用时，退出原安装事务并释放原锁后，由Owner调用显式压缩命令，由维护helper重新取得host→release锁。不要在新服务启动前移除原程序目录，不延长停机窗口去压缩。受测并安装该维护helper不代表历史一次性安装脚本已自动接线：image-usage任务的prepared.json绑定原安装器摘要，不能原地修改。

验证与实际安装状态统一见 `docs/implementation/handoffs/RUNTIME-BACKUP-OPTIMIZATION-20261109.md`。该早期任务只解决程序压缩，不作为必要状态分类的当前实现说明；当前范围及1.3.69真实接入以上节和RUNTIME-FOOTPRINT handoff为准。完整HOME仍不能整体排除；跨批工具链共享未实现。

## New-layout recognition (2026-11-17)

Legacy RECOVERY.md/current.json remains supported unchanged. New batches require safe bounded state-scope.json with the exact runtime-essential-state-v2 receipt schema, release-records/current.json describing a recognized prior Runtime release, and one state.tar[.gz] whose size, SHA-256 and stable identity match the receipt. Incoming commit binding differs intentionally from the copied previous sourceCommit. currentRecordSha256 binding, when present instead, must match that copied record. Unknown schemas, partial legacy metadata, unsafe ancestors/files, ambiguous archives and invalid bindings fail closed. Roots and exclusion paths are declarations only and never traversed by retention.

Metadata signatures are revalidated before retirement and each mutation chunk. Durable intent includes layoutProof so interrupted removal can resume after state archive unlink only with unchanged protected metadata, original batch identity and prior archive digest/size proof. Missing/unsafe current pin stops the stage. Newest-two, current pin, age/occupancy/keep/mount guards, original locks and complete within-one-old-program hardlink closure remain required. No exceptions for links shared across batches or into the live app, including hardlinked symlinks.

69 isolated tests cover legacy and new layouts, binding/digest/byte/race failures, protection, payload-only deletion, internal vs external links, and interrupted retirement. Actual host preflight found nine batches sharing a lib64 symlink inode with the live app (10 links). Therefore no production payload cleanup was executed. Do not chmod, break links or selectively remove state archives to evade batch validation. Evidence: /home/isp/baks/host-cleanup/runtime-format-repair-20261117T0912/.

## 2026-12-16 独立状态归档（显式，非定时）

现行备份保存期按根 AGENTS 24 小时策略执行，以上旧保留例外不再作为定时入口。新增 `runtime_backup_cleanup.py backup-state-xz --batch <全新空批次>`，批次是 `/home/isp/baks/cyf-agent-runtime-v1/YYYYMMDD-<名称>` 下的 root:root 0700 实体目录。继续要求原锁及 Owner 已经停服、无写入者，不启动/停止服务、不把在线扫描当作一致性恢复点。仅独立备份支持读取已核验的 installed-channel-verified 现场记录，核对实体清单 SHA、启动 PID 和通道证明；不放宽清理或恢复入口的当前版本保护。保存对应 `release-records/current.json` 并绑定摘要。成功退出与 `state-scope.json` 均需要留存，失败残留禁止重用或视作恢复点。

选择范围与原归档相同；XZ 按文件大小聚集大文件，单线程、24 MiB 字典，仅利用压缩窗口，不改变现用包、不把相同文件改成硬链接、不丢弃成员。压缩子进程文件大小上限按归档开始时可用空间减 512 MiB 与现有软限制取小，不能保证其他写入者不占空间。旧 tar/gzip 仍可读，迁移发布不自动改用 XZ。还原演练先核验批次归档及对应记录 SHA，再在隔离空磁盘目录中用 `tar --acls --xattrs --delay-directory-restore -xJf <绝对归档路径> -C <隔离目录>` 验证。禁止直接覆盖生产状态。此归档不包含独立数据库备份，也不等同异机容灾。

### 2026-12-16：历史执行的只读工具副本（非备份清理）

`runtime_tool_copies.py` 是 Runtime 1.3.140 新执行即时回收之外的手工补清入口，不接入备份 TTL，不递归删除执行目录。只处理固定本机/托管 `skill-runs` 下的 `inputs/.tool-results/output_<sha>`。无参只读；逐项核实后用 `--apply-plan-sha256 <此次计划摘要>` 复算、匹配、再执行。使用主机→Runtime 发布锁，不停服；审计位于 `/home/isp/baks/host-cleanup/runtime-tool-copies/audit.jsonl`。遇到异常中止后重新预检，不复用旧摘要。

目标限于该执行已提交结果选中的同名副本；身份、命令、快照、结果、回执、正式输出和副本均须严格超过 72 小时。校验本地清单 SHA 和提交协议 V2 摘要，双文件长度及内容 SHA 相符，排除 pending/失败、占用、链接、挂载、.keep 和变化文件。未知格式或不能精确复算的 JSON 保留。提交不等于用户验收，不删除输入、草稿、正式输出、计量、会话和回执。该 72 小时是副本冷却期，不授权将任务区 TTL 套用到 Runtime state。

### 2026-12-16：技能升级交换和原生草稿

`runtime_skill_stages.py` 是独立的运维补清入口，依赖同目录的 `runtime_tool_copies.py`、`runtime_backup_cleanup.py`，不在启动、事项或技能安装的关键路径运行。无参仅计划；审查后 `--apply-plan-sha256 <计划摘要>` 在主机及 Runtime 发布锁内重新发现、核实并逐个回收。只认 v3 管理日志绑定且已收到 ACCEPTED 的 UPGRADE/ACTIVATE 交换旧视图；要求当前启用视图、旧安装包、交换源 inode、标记和目录树摘要吻合。禁用、卸载、不确定、缺回执、占用、.keep、挂载、链接和变化文件不处理。只逐个解除已核验的文件名，再移除空目录；中断时保留审计及残余，不按目录名强删。审计 `baks/host-cleanup/runtime-skill-stages/audit.jsonl`，不改管理日志，绝不以暂存目录存在与否替代安装事实。隔离测试：`tests/test_runtime_skill_stages.py`。

Runtime 1.3.141 沿用提交回执和适配器释放顺序，只跟踪本次进程从 `drafts/` 一级非隐藏文件捕获的来源。来源 fd、父目录、已发布文件的指纹只留在内存；不把沙箱路径或 BigInt 写入协议和检查点。只删除被最终清单选中的、不变的重复草稿，跳过嵌套、恢复时无法证明来源、变化、链接和 .keep。不会因为结果提交删除整个执行目录。`RESULT_COMMITTED/ARCHIVING` 不是后端 `markProjected`，后者也不等于计量已送达、用户已验收或允许删除正式成果。

历史草稿补清是 `runtime_tool_copies.py --drafts` 独立显式模式，默认仍只看只读工具副本。执行需同时指定 `--drafts --apply-plan-sha256 <本轮草稿计划摘要>`。除原有 72 小时冷却期和版本 6 提交校验外，按最终成果 ID 找到 `native-call-*` DONE 日志，用原 `/outputs/<一级文件名>`、展示名和 MIME 重算 `artifact_stage` 请求摘要，核对 SNAPSHOTTED 响应、选中关系和正式成果字节。只接受唯一匹配；不保存草稿文件名明文到审计。此入口不清理未选中、旧版本、子目录、输入资料、计量和恢复检查点。

### 已归档执行成果的 Runtime 本机副本（2026-12-16）

`runtime_tool_copies.py --archived-outputs` 单独手动预检；复核后以同模式加 `--apply-plan-sha256 <本轮摘要>` 执行。需同目录 `runtime_archive_proof.py`，不挂定时、不进业务请求链，不给 Runtime 增加数据库权限。审计复用上述目录，`archiveProof` 是服务端绑定行的摘要，不是恢复点。先清只读工具副本和草稿，再处理本模式；本机成果已回收时，其他两种模式不会凭空推断其来源。

* 只处理 `outputs/output_<64hex>`，不依据本机 ARCHIVING 或文件年龄推断完成。v6 本机命令、身份、提交清单、回执和选中成果逐项校验；本机证据、后端提交及投影均严格超过72小时。拒绝失败、取消、占用、链接、挂载、变更、未知/未确认计量；排除 RESPONSE_V2。非计量协议按 native/planner/provider 的发送证据核对持久化 ACK，不把 ACK 当作已定价或用户验收。
* 后端只读查询要求同租户、客户端、所有者、执行、run、会话及代次的唯一资产投影，RESULT_COMMITTED、COMPLETE、COMMITTED 及完整结果清单一致。CONVERSATION 的 publication_state 不是该投影的完成凭证。按 FileSystemPersonalWorkspaceStorage 的所有者作用域重算 URI，逐级锚定 API 私有目录、核对权限、文件长度与实际 SHA-256；逐文件操作前再查并重算，异常停止。没有跨数据库和文件系统的原子事务，依赖已提交对象不可变，不与恢复、迁移或资产退役并行执行。
* 只 unlink Runtime 本地重复字节。保留 API 原件、身份、命令、结果、所有回执、输入、scratch、未选中成果及整个执行目录。恢复以 `executeSkill` 的已提交 `resultManifest` 分支和 `validateCommittedSkillResult` 为准，不重新上传或运行模型。不能用该策略处理未提交的 `loadResult` 路径。定向测试见 `tests/test_runtime_tool_copies.py`。

### 技能包内容去重与按需恢复（2026-12-16，部分历史版本已迁移）

`runtime_skill_objects.py` 是离线只读源、单写者、临时目录内的恢复验证库，不是新发布器或正式备份格式。仅允许在本机 root 私有的一次性任务目录运行；工具不登记恢复点、不删除线上包、不将对象目录暴露给 Agent，也不自动接入 TTL 或 Runtime。`capture(paths, repo)` 需要一个不存在的目标；验证 v3 journal、scope、安装编号、独立 marker 和包树摘要，按 SHA-256 写单链接只读对象，marker 独立保存在索引里。没有返回 indexSha256 的半成品不可消费。不要从待恢复库自身读取可信 pin。

`materialize(paths, repo, pin, scope, key, destination)` 只用于在新的隔离路径还原整包。显式指定已核对的 scope 与十六进制安装键，逐对象检查、复制，重算 marker 与树摘要，完成后才移入目标。调用方应保持工作目录独占；使用完销毁本次临时目录。保留内容、文件与目录模式、空目录和安装标记，不具备原 ACL、扩展属性、inode、时间戳或主机完整恢复能力。不能直接用于线上授权或生产切换。

Runtime 1.3.142（候选 `8eb4980`）支持按安装 ID 恢复历史实体包，不改变当前技能的发现和挂载。仅在 journal 已激活、非当前、原目录不存在时，按本作用域 digest 和安装 ID 的十六进制键读取同一 `management-v2/retained-v1/index.json` 及 `objects/<sha256>`；每个 Agent 各自独立，不能把离线全集作为共享线上库。恢复校验对象摘要、安装标记和完整树，在 `staging` 下独立重建后原子发布，竞争者复核已发布目录。当前版本缺失、已有包损坏不走自动替换。恢复后的实体包保留，后续访问不再重建；指定全量历史核验会物化对应旧包，需预留磁盘。

代码部署与存量迁移是两项操作。离线 `capture` 仍要求所有源目录存在，不能在已有冷包缺失实体时直接重建或覆盖库。切换前应排除当前、未决管理操作、固定绑定与在途引用；锁住管理写入仍不能阻止无锁读者访问旧路径，需独立停写/停读窗口和可恢复备份。旧程序不认识此索引，切换到不具备恢复能力的程序前必须全部物化并逐包复核。仅支持前向修复的发布不因此变为可回滚。定向测试：`tests/test_runtime_skill_objects.py` 和 Runtime `test/skill-install-manager.test.mjs`。

2026-12-16 首次生产切换：在主机及 Runtime 发布锁内，复核无在途业务、未决命令和相关固定绑定后停止 Runtime，按两个独立作用域先发布 `retained-v1` 再将 13 个已校验的旧包同盘移入 24 小时备份。六份 journal 保持不变，重启六通道就绪，29 个当前包与视图核验通过；从线上对象库复制至隔离目录，逐一按安装 ID 恢复 13/13，与原件内容和模式相同。存量占用从 190.51 MiB 降至 36.79 MiB，差额不等于立即释放的根盘空间。备份到期后需等实际清理，旧包再次使用会重新占用空间。此次是状态维护，不改原安装记录；重启后的进程以实时 systemd 和心跳为准。审计：`/home/isp/baks/host-cleanup/retained-20261216-8eb4980/`。不要将仍要求所有实体包存在的旧 `capture` 用作线上完整性巡检。

### 2026-12-16 新增历史安装自动去重（不是定时重启）

- 主机夜间闲时入口 `idle_cleanup.py` 准入后，`clear_disk.host.sh` 的 `run_skill_compact prepare` 继承主机锁 9 并非阻塞获取 Runtime 发布锁。`runtime_skill_compact.py plan` 单独只读；prepare 在任务区隔离复制候选并调用 `runtime_skill_proof.mjs`，用已安装的 Runtime 按 ID 还原并比对字节和权限。只保存作用域、摘要、安装键和预计收益到 `baks/host-cleanup/runtime-skill-compact/pending.json`，不修改在线技能目录。无新增 cron，无在线服务停止权限。
- 只考虑已确认、结果与回执相关联的 UPGRADE/ACTIVATE 被替换源，排除当前（含禁用）、未决、已索引或重新物化的包、管理表/未终态执行及工具草稿/发布引用。只计算存在相同非空对象且预计净收益为正的集合；同 Agent 内复用，不共享 inode，不以索引授予权限。仅用于新增历史实体，不负责升级交换视图的独立补清。
- `skill-compact-stop.conf` 安装到统一 Runtime 的 `50-skill-compact.conf`。只有服务原本就正常停止，systemd stop-post 主进程已退出、仅剩本控制进程、两把锁可用、计划在 72 小时内、发布记录/程序/日志/对象/在途检查复核通过才执行。发布持锁、系统关机 MySQL 不可用、崩溃、到期、无计划时不会强制切换。不是每晚必定释放空间；服务长时间不停止时继续保留实体包。辅助动作 10 秒预算，失败不阻止服务启动。
- 先持久化对象，再原子发布保留旧条目的完整索引，最后逐包同盘移至 `baks/cyf-agent-runtime-v1/*-retained-*` 里保存 24 小时；部分中断仍有原包或已发布索引，已索引实体不自动二次移走。备份到期后由原闲时任务处理。不自动回退索引；停用时先撤销 drop-in 并 daemon-reload，保留已发布对象与索引和兼容的 Runtime。
- 定向测试：`tests/test_runtime_skill_compact.py`、`tests/test_unified_cleanup.py`、`tests/test_idle_cleanup.py`。独立 systemd 单元使用两份隔离作用域演练，不是线上业务切换；证据 `baks/host-cleanup/skill-compact-20261216/`。
