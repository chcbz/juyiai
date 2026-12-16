# Runtime 发布备份范围（2026-12-16）

默认使用原完整备份。`runtime_release_scope.code_only_scope` 是原 LOCAL 安装事务显式选择的纯程序范围校验，不提供部署权限，不根据文件名自动判断状态兼容性。没有核实迁移、持久化、认证、身份、存储及恢复格式影响的变更继续使用原完整备份；校验失败停止本次安装，不自动重试。

1. 对固定前后 commit/tree 和实际差异自检。适用条件：只替换程序、安装器不写业务状态、无需修改状态格式或迁移。记录 `mode=code-only`、`stateWritesByInstaller=false`、`previous`/`candidate` 完整提交、`beforeSha256`/`afterSha256` 安装清单及按字典序排列的 `changed`（包含重新签发的就绪材料）。不要自动批准任意 diff。
2. 使用原锁、当前 PID/CAS、工作清空、目录和文件级校验。在预检及正式安装内对已核验的前后程序清单调用 `code_only_scope`。仅适用于原程序目录内的普通文件更新。复制发布记录及原配置，核对摘要并保存返回值为备份侧 `program-scope.json`。同盘重命名保留原程序，保持原 forward-only 故障恢复语义。空间按实际复制量、新清单写入及原安全余量计，不再给未生成的状态包预留双倍空间。
3. 原业务状态原地保留；程序备份不是数据恢复点，不伪造状态归档或独立容灾记录。定期状态备份需独立安排。迁移仍走 `runtime_backup_scope.write_state_archive`。不自动清理历史会话、日志、输入、输出、技能包或凭证。备份继续按现有 TTL 处理。
4. 保留原发布健康、代码字节及通道复核；当前范围不替代业务验证。单测：在私有磁盘 TMPDIR 下 `python3.11 -B -m unittest ops/maintenance/tests/test_runtime_release_scope.py ops/maintenance/tests/test_runtime_backup_scope.py`。
