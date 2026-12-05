# 聚义生产主机冷启动（2026-12-05）

这四个 systemd unit 是当前主机 `/etc/systemd/system` 的维护副本，不是通用安装脚本。它们均启用在 `multi-user.target`。MySQL、Runtime、crond 复用原单元。旧 `cyf-reboot-recovery-20261114` 只执行一次并自行 disable，不承担常态开机职责。

- Redis 使用原配置和独立的 `/var/lib/cyf-redis` 数据目录，以 isp 前台运行；首次恢复从停机时落下的 `/dump.rdb` 经校验复制。**以后只用现行数据目录，禁止每次开机重拷初始快照。**
- Elasticsearch 保留原节点数据目录、isp 身份和原 256 MiB 堆；Nginx 用原配置、证书和 PID，启动前校验配置。RabbitMQ 使用原主机节点名、Mnesia 目录和 Erlang cookie 身份；新建的专用系统用户 `cyf-rabbitmq` 对 broker 原有 var 状态具有读写 ACL，私有 HOME `/var/lib/cyf-rabbitmq` 仅其本人可读，cookie 不进仓库。
- API 不设置第二个启动器：现有每分钟探针在连续故障达到阈值、MySQL 和 Redis 可达后，经已有锁、身份与制品校验启动已安装 JAR；维护状态、不安全的 PID、熔断等保护不能绕过。Runtime 随后重连。各依赖独立启动，入口与搜索故障不阻塞 Redis 或 MySQL。
- 重启后验收：`systemctl is-enabled` 与 `is-active` 覆盖上述四个 unit、`mysql`、`crond`、`cyf-agent-runtime-v1@unified`；核对本次 boot 的 journal 及 unit `NRestarts`。用 `/usr/local/sbin/cyf-api-kit status` 检查本机健康与 JAR 身份。检查公网首页及 `/agent/map` 的鉴权响应，检查监控实际 `agent_channels_ready`、ES 搜索、连续全健康及 incident 关闭。RabbitMQ 不在原七项监控内，单独用本机 Erlang 工具在同一私有 HOME 下核对 broker、节点和 alarms。仅端口打开或 unit 为 active 均不足以验收。
- 不重发订单、不清库、不改 CPU 模式。该方案不替代根盘扩容、云系统组件修复或真正的受控整机重启验收。
