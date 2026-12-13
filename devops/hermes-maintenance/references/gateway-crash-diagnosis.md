# Gateway 掉线诊断完整流程

> 2026-08-04 实测：用户反馈"掉线"，诊断流程实录
> 2026-09-02 补充：macOS 系统重启导致的 SIGTERM 识别

---

## 场景

用户通过微信发送消息后断连，要求检查原因。

## 诊断步骤（按执行顺序）

### 1. 快速排查（并行执行）

```bash
# Gateway PID 文件
cat ~/.hermes/gateway.pid 2>/dev/null

# 系统日志
cat ~/.hermes/logs/system.log 2>/dev/null | tail -100

# 网络状态
ping -c 2 -W 3 8.8.8.8 2>&1

# 监听端口
netstat -ano | grep -E ':(8080|3000|9224|4040)'
```

### 2. 进程识别（关键步骤）

**不要只查进程名**，必须查命令行：

```bash
# 正确：按命令行过滤
powershell.exe -Command "Get-CimInstance Win32_Process -Filter \"CommandLine like '%hermes_cli%'\" | Select-Object ProcessId, Name, CreationDate, CommandLine | Format-List"

# 或：按名称 + 命令行匹配
powershell.exe -Command "Get-CimInstance Win32_Process | Where-Object { \$_.Name -match 'pythonw|python' -and \$_.CommandLine -match 'gateway' } | Select-Object ProcessId, CreationDate, CommandLine | Format-List"
```

### 3. 进程溯源（判断崩溃 vs 管理重启）

检查 Gateway 启动命令的父进程（bash.exe）是否带有 WorkBuddy 环境变量：

```bash
# 查看所有 bash 进程的完整命令行，找 CODEBUDDY_SESSION_ID
powershell.exe -Command "Get-CimInstance Win32_Process -Filter \"Name='bash.exe'\" | Select-Object ProcessId, CreationDate, CommandLine | Format-List"
```

**关键信号**：命令行中包含 `CODEBUDDY_SESSION_ID=...` 说明是 WorkBuddy 启动的，非用户手动启动。

### 4. 排除系统级原因

```bash
# 应用事件日志（1小时内）
powershell.exe -Command "\$start = (Get-Date).AddHours(-1); Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=\$start} -MaxEvents 20 | Select-Object TimeCreated, LevelDisplayName, Id, Message | Format-Table -AutoSize -Wrap"

# 系统事件日志（1小时内）
powershell.exe -Command "\$start = (Get-Date).AddHours(-1); Get-WinEvent -FilterHashtable @{LogName='System'; StartTime=\$start} -MaxEvents 20 | Select-Object TimeCreated, LevelDisplayName, Id, Message | Format-Table -AutoSize -Wrap"
```

### 5. 排查 cron 任务冲突

```bash
hermes cron list
# 对比掉线时间附近的 cron 执行记录
```

### 6. 检查重启脚本日志

```bash
cat ~/.hermes/logs/restart-all.log 2>/dev/null
```

## 诊断结论判断表

| 发现 | 结论 | 行动 |
|------|------|------|
| 系统事件日志有 Error/Critical + 无 WorkBuddy 环境变量 | **真崩溃** | 排查代码/配置/资源，检查内存和磁盘 |
| 无错误事件 + 命令行有 `CODEBUDDY_SESSION_ID` | **WorkBuddy 管理重启** | 告知用户这是正常行为，由 WorkBuddy 自动管理进程 |
| 无错误事件 + 无 WorkBuddy 变量 + 进程重启 | **Watchdog 或计划任务** | 检查 `schtasks` 和 `cron` 定时任务 |
| 有错误事件 + 同时有 WorkBuddy 变量 | **混合场景** | WorkBuddy 触发了重启，但旧进程可能因异常退出 |
| Gateway 进程存在且正常工作 | **网络/平台临时断连** | 检查微信平台侧连接状态 |

## macOS 特殊场景：系统重启导致的 SIGTERM

### 典型特征（2026-09-02 实测）

```log
# Gateway 日志中的关键信号
Received SIGTERM — initiating shutdown
Shutdown context: signal=SIGTERM under_systemd=yes parent_pid=1 parent_name=? loadavg_1m=37.84 parent_cmdline='(unknown)'
Previous gateway life exited UNCLEANLY (no exit path ran — SIGKILL / OOM / VM death)
```

### 判断要点

| 信号 | 含义 |
|------|------|
| `under_systemd=yes` + `parent_pid=1` | 进程被 init/systemd 杀死，非用户命令 |
| `parent_cmdline='(unknown)'` | 无法获取父进程命令行（macOS launchd 或 Linux systemd） |
| `loadavg_1m` 极高（>20） | 系统刚重启，Spotlight/索引服务正在高强度工作 |
| 时间吻合系统重启 | `kern.boottime` 或 `/var/log/system.log` 中的 reboot 记录 |

### macOS 诊断命令

```bash
# 1. 检查系统启动时间
sysctl kern.boottime

# 2. 检查最近的重启记录
log show --predicate 'eventMessage CONTAINS "reboot" OR eventMessage CONTAINS "SHUTDOWN_TIME"' --last 24h 2>/dev/null | grep -E '(reboot|SHUTDOWN)'

# 3. 检查 Spotlight 索引进程（高负载原因）
ps aux | grep -E '(mds|mdworker)' | grep -v grep

# 4. 检查当前负载
uptime
```

### 时间线还原示例（2026-09-02）

| 时间 | 事件 |
|------|------|
| 09:43:18 | MacBook Air 系统重启（可能是 macOS 更新） |
| 09:43:19 | Gateway 收到 SIGTERM，load avg 2.64 |
| 09:43:44 | 重启过程中再次收到 SIGTERM，load avg 37.84（Spotlight 索引爆发） |
| 09:48 | Gateway 重新启动，正常运行 |

### 结论

- **不是 Gateway 崩溃**，是系统重启导致的连带影响
- **Spotlight 索引**在重启后会导致高 CPU 负载，但通常在 1-2 小时内恢复
- **内存使用率 67% 是正常的**，macOS 会把空闲内存用于缓存

## 真实案例（2026-08-04）

**症状**：用户通过微信发送消息后掉线，再发消息时恢复正常。

**误判**：初始以为 `node.exe` PID 24928 在 13:24 启动是 Gateway 崩溃——实际 node.exe 是微信支付 MCP 插件（`weixinpay/1.5.111/dist/mcp-server.mjs`），与 Gateway 无关。

**真实原因**：`pythonw.exe -m hermes_cli.main gateway run` 进程在 13:27 被 WorkBuddy 重启（bash 进程命令行含 `CODEBUDDY_SESSION_ID=2198979b-...`）。旧 Gateway 被杀死 → 微信连接断 → 新 Gateway 启动 → 连接恢复。

**正确诊断流程**：
1. 发现 `ps aux` 无 node 进程 → 误判 Gateway 死了
2. 查系统事件日志 → 无错误 → 排除崩溃
3. 查进程命令行 → 发现 pythonw.exe 才是 Gateway
4. 查 bash 进程命令行 → 发现 `CODEBUDDY_SESSION_ID` → 确认是 WorkBuddy 管理重启
5. 结论：非崩溃，是受管理进程重启导致的短暂断连
