# ECS 一次性构建交付收尾

`BUILT` 仅证明构建结束，不能证明没有后续安装者。不得在下载或生成 result.json 时清空任务目录。

* 组合 LOCAL SSH：`local_release.py` 保存最终证据后，只把本次存在的 `api-output.tar`、`web-output.tar` 提交给既有受控回收器。`submitted` 仅表示提交，实际删除看主机 `deployed-transports/<SHA>/removed.json`；缺失/失败/占用不冒充已删除。
* 独立 SSH 回传：仅限 `/home/isp/tasks/{cyf,jyt,workbench,hall}-*/[final/]<batch>/{api.tar,web.tgz}`（`final/` 可选），需要同批 worker-result.json + transport/transport.json（API）或 result.json + transport.json（Web）。如后续仍要部署、重试或作为增量传输输入，不要提前收尾。别把旧任务路径硬编码为下一次必需的 rsync basis。
* 一次性验证或放弃的候选，在最后一个消费者交付完毕后由 Owner 从批次目录外执行 `sudo /usr/bin/python3 -IB /usr/local/libexec/cyf/build_finish.py finish <绝对包路径> <原始构建回执中的整包SHA256>`。`plan` 只校验归档资格，不验证 dist 完整性。`register` 是明确声明消费完结但暂不移除，在下一次发布记录事件再校验；登记不是发布成功回执。
* ECS `cyf-build-finish.path` 在 API/Web 发布记录变化时唤起 `cyf-build-finish.service`，为受支持路径记下已安装整包；仅在后续已确认的版本替代且保护解除后回收。锁忙先在进程内有限退避，耗尽交给 systemd 延迟重试，其他保护在后续事件复查。初装手工启动一次 service；停用时同时停 path。无全盘扫描。未收到的历史事件不补造。
* 仅处理已核对来源、内容、占用和发布绑定的整包，以及清单逐项匹配的相邻 Web dist。保留测试、回执和包内证据；`/home/isp/state/cyf-host-cleanup/build-finish` 保存登记和删除记录。未知格式、current/rollback、.keep、挂载、额外文件和内容漂移不删。未覆盖 Runtime、worker、备份、未声明任务及任意其他文件。原 TTL 兜底独立存在，不是磁盘硬配额。

## ECS 事件驱动的其它收尾（2026-12-17）

以下是独立的主机策略，不需要业务接入 OSS。`systemctl is-active cyf-{build-finish,runtime-finish,runtime-state-tier,api-backup-tier,binlog-tier}.path` 查看监听，实际结果用同名 `.service` 的 journal、源文件及回执交叉核对。start 不是完成；首装不回放历史事件。停用先停对应 path，等待在途 service 自然完成。

- `cyf-runtime-finish.path`：安装记录变化后，只收尾已安装且被取代的 `stage-final/portable` 独占副本。保留 current 和前代验收依赖、候选、安装记录与清单。预查：`/usr/bin/python3 -IB /usr/local/libexec/cyf/runtime_stage_finish.py plan`。
- `cyf-api-backup-tier.path`：API 安装记录变化后校验在线 JAR 和回滚 SHA，在正常备份保留期内仅将符合规则的更旧单链接 JAR 转入 OSS；传输不持发布锁，删除前在锁内重新检查。`api_backup_tier.py plan` 仅预筛路径和属性，完整校验在实际归档时做。`/home/isp/baks/host-cleanup/oss-api/*.moved.json` 用于查询归档 ID，不等于永久恢复点。24h 备份到期规则独立生效。
- `cyf-binlog-tier.path`：监视 MySQL 索引变化，不监视每次事务。当前独立实例 `max_binlog_size=134217728`，单事务可能超出；原生到期 86400 秒不变。`mysql_closed_archive.py plan` 只读检查。只允许独立实例已闭合的最早文件，回读通过整文件 SHA 和 mysqlbinlog 校验、再验前缀后仅用 SQL PURGE。引入复制、订阅 binlog 或调整恢复策略前须先停用事件和夜间归档并重新评估。历史日志 ID 见 journal 的 archive-verified。
- OSS：共用单路锁，32 MiB 加密分块，经内网写入、只读挂载全量认证回读。超时或核验不符不主动删除本地原件，独立 TTL 仍生效。元数据和解密密钥仅在本机私有目录，不能作为丢失整机后的独立容灾。归档完成超过 24h 后在原夜间空闲窗口退役；中断后按已确认分块继续，`expiring` 不再视为可恢复。不新增轮询。限额、部署突发、活动数据和故障积压使 45 GiB 仅为运行目标，不是强制配额。

需要恢复时，在原机以 root 将仍为 verified 的备份还原到独立空目录，按 SHA 核对。不会自动安装、导入数据库或覆盖在线程序：

```sh
umask 077
d=$(mktemp -d /home/isp/tasks/restore.XXXXXX) || exit 1
/usr/bin/python3 -IB /usr/local/libexec/cyf/oss_cold_archive.py restore "$id" "$d/restored"
```

### 回传阶段减少写入

控制端 `RemoteBuild.collect` 通过 rsync `--compare-dest` 只读参考当前 API JAR 或 Web 包，在独立私有临时目录中按参考文件同名重建，并强制校验传输结果。不预复制参考文件，不原地修改它。无参考文件时仍正常传输。整包长度和 SHA-256 通过后才以不覆盖方式发布外层包，之后按原有规则解包、保存证据和收尾。减少的是接收阶段的写入，解包及安装时仍需独立空间。

### 发布事件与锁竞争（ECS 实际配置）

- API/Web 整包收尾、API 备份和 Runtime 状态归档三个服务以 `Type=simple` 运行。此主机 systemd 239 不允许 oneshot 配置 `RestartForceExitStatus`。事件到达才启动；仅临时争用退出 75 后由 systemd 等待 120 秒再查最新回执，成功后停止。无周期扫描、无后台常驻进程。持续冲突会继续退避，不抢锁、不解锁别的工作。不可用 `systemctl start` 成功代替处理结果。
- 构建包收尾仍先只对未完成的组件做进程内 3、12、30、60、90、120 秒重试。API 归档遇到 LOCAL v4 过渡状态不上传、不删除；仍受保护的包待下一次回执复核。匹配同一路径、大小、ctime 和 SHA 的未过期 verified OSS 副本在跨进程重试时完整认证回读，不重复上传。不以历史回执跳过校验。
- `cyf-runtime-state-tier.path` 监听 Runtime 的 current.json，只处理 LOCAL、通道验收通过、forward-only、full、已生成归档且与 `state-scope.json` 的提交、长度、摘要匹配的 `state.tar.gz`。不搬运行目录、程序、发布台账、待验收备份、可自动回退版本或其它格式。传输不持发布锁。回读后在原锁内复核发布、原件和占用，先写 intent 后仅删除已认证的单链接归档。索引在 `/home/isp/baks/host-cleanup/oss-runtime/<id>.moved.json`；恢复方法同上。遇到发布漂移、校验失败或传输错误保留原件，已有 24h 规则独立执行。需要补跑时用 `runtime_state_tier.py plan` 核实后启动同名 service。激活前的完整备份仍占本地空间。
- 夜间备份阶段采用 720 秒协作预算，在单元和条目边界检查，超预算留痕并让后续阶段继续。全流程 45 分钟和闲时准入不改。不新增白天清理。挂载表变更停止本次备份扫描。过期标记、意向先持久化，删除结果每 64 项或换批前刷盘；异常中断时未刷新的硬链接凭证缺失只会推迟任务区退役。保留全机占用 inode，路径匹配只取备份根；每批开始和每 1000 项或 2 秒（先到为准，条目边界）重新检查。已过期 Runtime `old-program` 下仅按原 inode 自底向上 rmdir 满足 24h 条件的空目录，不清空非空目录，不删除在用硬链接及其父目录。夜间总是优先尚未标记的备份。
