# WeChat 连接 TCP 状态监控

> 2026-08-04 实测：WeChat API 服务器 4 分钟 idle timeout 导致掉线，watchdog 脚本 + cron 防护

---

## 根因

WeChat API 服务器（`180.184.249.196`、`61.151.230.245`、`101.227.131.211` 等）有约 **4 分钟的 idle timeout**。Gateway 在无消息交互期间，服务器会主动关闭 TCP 连接（发 FIN 包）。如果 Gateway 的 socket 处理层未及时调用 `close()`，会在本地留下 **CloseWait** 态的死连接。

**CloseWait 的危害**：
- 死连接不释放，占用系统 socket 资源
- 积累过多时无法建立新连接
- 该 socket 端口被占用，新连接会使用不同端口

## 诊断流程

### 第一步：定位 Gateway PID

```bash
powershell.exe -Command "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe' AND CommandLine like '%hermes_cli.main gateway%'\" | Select-Object -ExpandProperty ProcessId"
```

### 第二步：检查 TCP 连接状态

```bash
powershell.exe -Command "Get-NetTCPConnection -OwningProcess <PID> -ErrorAction SilentlyContinue | Where-Object { \$_.RemoteAddress -ne '0.0.0.0' -and \$_.RemoteAddress -ne '127.0.0.1' } | Select-Object LocalAddress, RemoteAddress, RemotePort, State, CreationTime | Format-Table"
```

### 第三步：解析 State 枚举值

| State 数字 | 名称 | 含义 | 处理 |
|:---:|------|------|------|
| 4 | Established | 连接正常 | ✅ 无需处理 |
| 5 | FinWait1 | 本地已发起关闭 | ⚠️ 短暂出现正常，持续 >5 分钟异常 |
| 6 | FinWait2 | 本地等待远程关闭 | ⚠️ 同上 |
| 7 | CloseWait | 远程已关闭，本地未释放 | ❌ **需处理**，可能持续数十分钟 |
| 8 | Closing | 双方同时关闭 | ⚠️ 短暂出现正常 |
| 10 | TimeWait | 等待 socket 回收 | ⚠️ 短暂出现正常 |

## 自动化防护方案

### Watchdog 脚本

位置：`~/AppData/Local/hermes/scripts/watchdog_wechat.py`

核心逻辑：
1. 每 10 分钟通过 PowerShell 获取 Gateway 的 TCP 连接
2. 检测状态为 CloseWait（7）、FinWait（5/6）、Closing（8）的异常连接
3. 连续 2 次检测到异常 → 自动重启 Gateway
4. 状态持久化到 `~/.hermes/logs/watchdog_wechat_state.json`，避免误杀

### 部署

```bash
# cron 已创建（no_agent 模式，纯脚本，不消耗 token）
# 频率：每 10 分钟
# 交付：local（仅写日志，不推送消息）
```

### 日志

- 运行日志：`~/.hermes/logs/watchdog_wechat.log`
- 状态文件：`~/.hermes/logs/watchdog_wechat_state.json`

## 关于 PowerShell 枚举陷阱

当使用 `ConvertTo-Json` 序列化 `Get-NetTCPConnection` 结果时，`State` 属性输出的是枚举数字（如 `7` 表示 CloseWait），**不是字符串**。因此：

```python
# ❌ 错误：State 可能是数字，字符串比较不生效
if state == 'CloseWait':
    ...

# ✅ 正确：转为字符串后比较数字或字符串
state = str(conn.get('State', ''))
abnormal = {'7', '8', '9', '10', '5', '6', 'CloseWait', 'TimeWait', ...}
if state in abnormal:
    ...
```

## 真实案例（2026-08-04）

**症状**：用户 13:23 掉线，Gateway 在 13:27 自动重启，13:30 恢复。

**诊断发现**：
- Gateway 端口 5044 到 `180.184.249.196:443` 在 CloseWait 状态，创建于 13:31（重启后仅 4 分钟）
- 另外两个连接（`101.227.131.211:443`、`61.151.230.245:443`）也短暂处于 FinWait1
- 所有三个连接都在约 4 分钟内被服务器关闭
- 无系统错误日志、无内存/磁盘压力

**结论**：WeChat API 服务器 4 分钟 idle timeout 导致连接断开，Gateway 未及时清理 socket，留下 CloseWait 残留。重启后 4 分钟再次出现 CloseWait，确认是服务器端 timeout 行为。