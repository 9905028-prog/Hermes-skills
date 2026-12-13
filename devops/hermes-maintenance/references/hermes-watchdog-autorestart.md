# Hermes Watchdog 自动重启 — 方案、部署与案例

## 背景

Hermes Gateway 频繁因**父进程死亡**（WorkBuddy 会话关闭）或**微信 iLink 限速断开**而掉线。人工重启频繁且不可靠，需要独立于任何会话的自动重启机制。

## 最终方案：Windows 计划任务 + HermesWatchdog.bat

### 架构

```
Windows schtasks（每 3 分钟）
  └─ HermesWatchdog.bat（三重检测）
      ├─ 检测 1：gateway.pid + tasklist 确认 python 进程存活
      ├─ 检测 2：netstat 检测端口 8648 LISTENING
      └─ 检测 3：wmic 检测 gateway 关键字 python 进程
      ├─ 任一存活 → 写日志 "OK - Gateway alive"
      └─ 全部失败 → 调用 restart-hermes-standalone.bat 重启 Gateway + WebUI
```

### 脚本清单

| 脚本 | 路径 | 作用 |
|------|------|------|
| `HermesWatchdog.bat` | `~/AppData/Local/hermes/scripts/` | 三重检测 + 触发重启 |
| `restart-hermes-standalone.bat` | 同上 | 杀旧进程 + 清理 PID/lock + 启动 Gateway + WebUI |
| `restart-hermes.ps1` | 同上 | 独立 PowerShell 重启脚本 |
| 日志 | `~/AppData/Local/hermes/logs/watchdog_schtasks.log` | watchdog 运行记录 |

### HermesWatchdog.bat 三重检测逻辑

```batch
REM 检测 1: gateway.pid + tasklist
if exist "%GW_PID_FILE%" (
  for /f "usebackq tokens=2 delims=:," %%p in ('findstr /c:""pid"" %GW_PID_FILE%') do (
    set PID=%%p
    set PID=!PID: =!
    tasklist /FI "PID eq !PID!" | findstr /i "python"
    if !errorlevel! neq 0 set GW_DEAD=1 else goto :DONE_CHECK
  )
) else set GW_DEAD=1

REM 检测 2: 端口 8648 LISTENING
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":8648" ^| findstr "LISTENING"') do (
  set GW_DEAD=0 & goto :DONE_CHECK
)

REM 检测 3: 命令行含 gateway 的 python 进程
for /f %%p in ('wmic process where "CommandLine like '%%gateway%%' and CommandLine like '%%python%%'" get ProcessId ^| findstr /r /c:"[0-9]"') do (
  set GW_DEAD=0 & goto :DONE_CHECK
)
set GW_DEAD=1
```

## 部署步骤

### 1. 确保脚本换行符为 CRLF

`write_file` 写入的文件默认是 LF。必须用 `sed` 转换：

```bash
sed -i 's/$/\r/' /c/Users/Administrator/AppData/Local/hermes/scripts/HermesWatchdog.bat
sed -i 's/$/\r/' /c/Users/Administrator/AppData/Local/hermes/scripts/restart-hermes-standalone.bat
```

验证：`file HermesWatchdog.bat` 输出 `DOS batch file, ... with CRLF line terminators`。

### 2. UAC 提权创建 schtasks

**关键坑**：`/ru SYSTEM /rl highest` 必须 UAC 提权，否则报错 `拒绝访问`。

```powershell
Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile -Command "schtasks /create /tn HermesWatchdog /tr ''C:\Users\Administrator\AppData\Local\hermes\scripts\HermesWatchdog.bat'' /sc minute /mo 3 /ru SYSTEM /rl highest /f"'
```

### 3. 验证（无需 UAC）

```powershell
Get-ScheduledTask -TaskName 'HermesWatchdog' | Select-Object TaskName, State, Actions, Triggers
# State 应为 Ready
```

### 4. 手动运行一次测试

```powershell
Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile -Command "schtasks /run /tn HermesWatchdog"'
```

## 关键坑

| 坑 | 现象 | 修复 |
|----|------|------|
| .bat 是 LF 换行 | `'REM' 不是内部或外部命令` | `sed -i 's/$/\r/' xxx.bat` |
| schtasks /ru SYSTEM 无权限 | `错误: 拒绝访问。` | 通过 `Start-Process -Verb RunAs` 提权 |
| 中文 schtasks 输出乱码 | 任务详情显示方块 | 用 `Get-ScheduledTask`（PowerShell）避开 |
| restart-hermes-standalone.bat 缺少参数 | 重启后日志显示 `No adapter created for weixin` | 补上 `--replace --external-supervisor --accept-hooks` |

## 微信 iLink 限速触发掉线的诊断

Gateway 日志中出现以下模式：
```
[Weixin] send chunk failed to=<chat> attempt=1/5, retrying in 1.00s
[Weixin] send failed to=<chat>: iLink sendmessage rate limited; cooldown active for 30.0s
```

→ 长任务（多次 tool 调用 + 长输出 >1300 chars）被拆成多条消息，触发 iLink `ret=-2` 限流，微信服务器关闭 TCP 连接。

**防护**：合并消息为一条发送；后台任务完成后一次性输出完整结果。

## 停用 watchdog

```powershell
Start-Process powershell.exe -Verb RunAs -ArgumentList '-NoProfile -Command "schtasks /delete /tn HermesWatchdog /f"'
```

## 2026-08-06 实施记录

- 用户要求用方案 A（Windows 计划任务）
- 三重检测 HermesWatchdog.bat 重写
- restart-hermes-standalone.bat 补回 `--replace --external-supervisor --accept-hooks` 参数
- UAC 提权创建 schtasks 任务（HermesWatchdog），每 3 分钟
- 手动运行一次验证成功：`OK - Gateway alive (port 8648)`
