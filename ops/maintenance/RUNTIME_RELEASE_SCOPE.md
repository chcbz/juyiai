# Runtime 发布备份范围（2026-12-16）

默认使用原完整备份。`runtime_release_scope.code_only_scope` 是原 LOCAL 安装事务显式选择的纯程序范围校验，不提供部署权限，不根据文件名自动判断状态兼容性。没有核实迁移、持久化、认证、身份、存储及恢复格式影响的变更继续使用原完整备份；校验失败停止本次安装，不自动重试。

1. 对固定前后 commit/tree 和实际差异自检。适用条件：只替换程序、安装器不写业务状态、无需修改状态格式或迁移。记录 `mode=code-only`、`stateWritesByInstaller=false`、`previous`/`candidate` 完整提交、`beforeSha256`/`afterSha256` 安装清单及按字典序排列的 `changed`（包含重新签发的就绪材料）。不要自动批准任意 diff。
2. 使用原锁、当前 PID/CAS、工作清空、目录和文件级校验。在预检及正式安装内对已核验的前后程序清单调用 `code_only_scope`。仅适用于原程序目录内的普通文件更新。复制发布记录及原配置，核对摘要并保存返回值为备份侧 `program-scope.json`。同盘重命名保留原程序，保持原 forward-only 故障恢复语义。空间按实际复制量、新清单写入及原安全余量计，不再给未生成的状态包预留双倍空间。
3. 原业务状态原地保留；程序备份不是数据恢复点，不伪造状态归档或独立容灾记录。定期状态备份需独立安排。迁移仍走 `runtime_backup_scope.write_state_archive`。不自动清理历史会话、日志、输入、输出、技能包或凭证。备份继续按现有 TTL 处理。
4. 保留原发布健康、代码字节及通道复核；当前范围不替代业务验证。单测：在私有磁盘 TMPDIR 下 `python3.11 -B -m unittest ops/maintenance/tests/test_runtime_release_scope.py ops/maintenance/tests/test_runtime_backup_scope.py`。

## 可选：压缩发布记录中的历史清单

纯程序发布在生产锁内、停服前可用 `backup_release_records(RECORDS, BACK)` 代替整树复制，返回值写入 `program-scope.json` 的 `historicalManifests`。安装器仍按未压缩上界及安全余量检查可用空间。不改写任何现用文件，也不与生产目录建立硬链接。保留 `release-records/current.json`、`current.manifest.json`、current 指向的版本清单及其他非历史记录原路径；仅其余顶层 `*.manifest.json` 进入同批 `historical-manifests.tar.gz`。归档逐项与源对比、复核源目录文件摘要及直接保留文件，任何失败不得继续停服。无此字段的旧批次维持原布局。

若需要历史记录，在独立空目录中复制备份的 `release-records`，先核对归档 SHA-256 与 `historicalManifests.sha256`，再将本批归档用 `tar --acls --xattrs --keep-old-files -xzf <归档绝对路径> -C <副本目录>` 展开到该副本。只用于还原发布记录，不等同于恢复程序或状态，不直接覆盖生产目录。
