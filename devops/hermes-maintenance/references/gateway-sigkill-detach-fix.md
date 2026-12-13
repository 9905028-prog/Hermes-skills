# Gateway SIGKILL 根因与 DETACHED 启动修复

> 会话：2026-08-04，根因诊断 + 重启脚本修复

## 背景

Gateway 频繁掉线，日志显示每次都是 `UNCLEANLY (SIGKILL)`，`suspected_oom=False`。8月2日前后分水岭：5-7月是 `Clean UNKNOWN shutdown`（优雅退出），8月2日起变成暴力 SIGKILL。

## 根因

**Gateway 是 WorkBuddy Bash 会话的子进程。WorkBuddy 会话空闲关闭时，连带 SIGKILL 整个进程树。**

### 进程树（实测）

```
Windows 登录会话 (Session 1)
├─ Hermes_Gateway.vbs 启动项 → pythonw.exe (DETACHED, PPID=0, 已孤立)
└─ WorkBuddy (hermes.exe, PID=24192)
   └─ bash.exe → hermes.exe → python.exe (Gateway PID=25208)
      └─ python.exe (multiprocessing 子进程)
```

关键：`restart-all.ps1` 用 `Start-Process "hermes" gateway run` 时，`hermes` 解析到 WorkBuddy 路径下的 `hermes.exe`，Gateway 变成 WorkBuddy 子进程。WorkBuddy 关闭时 Bash 会话被杀 → Gateway 连锁死亡。

### 进程树遍历诊断方法

```powershell
# 从 Gateway PID 沿 PPID 逐层回溯到根
$pid = 25208
for ($i=0; $i -lt 10; $i++) {
    $p = Get-CimInstance Win32_Process -Filter "ProcessId=$pid" 2>$null
    if (-not $p) { Write-Host "PID $pid NOT FOUND"; break }
    Write-Host "[LEVEL $i] PID=$pid PARENT=$($p.ParentProcessId) NAME=$($p.Name)"
    $pid = $p.ParentProcessId
    if ($pid -eq 0 -or $pid -eq 4) { break }
}
```

实测输出：25208 (python.exe) → 26528 (python.exe) → 24192 (hermes.exe WorkBuddy) → 25412 (dead)。**根在 WorkBuddy，不是独立系统进程。**

### 两种死亡模式

| 时期 | 死亡方式 | 原因 |
|------|----------|------|
| 5-7月 | Clean UNKNOWN shutdown | Gateway 能捕获父进程信号，跑完 teardown |
| 8月2日起 | UNCLEANLY SIGKILL | Bash 会话被杀，Gateway 无机会响应 |

### 存活时长规律

对话活跃时 Gateway 活着，离开后（Bash 空闲关闭）Gateway 死亡。6次死亡中5次发生在空闲时段，2次"刚启动就死"（1分钟、30秒）是 Bash 会话快速关闭导致的多进程连锁崩溃。

## 修复

### (A) 修复 Hermes_Gateway.cmd — `start /b`

```cmd
@echo off
cd /d "%~dp0.."
set "HERMES_GATEWAY_DETACHED=1"
start /b "" "venv\Scripts\python.exe" -m hermes_cli.main gateway run
exit /b 0
```

### (B) 修复 restart-all.ps1 — vbs DETACHED 替代 Start-Process

**坏代码**：`Start-Process "hermes" -ArgumentList "gateway","run" -WindowStyle Hidden`

**好代码**：
```powershell
$vbsPath = "$env:USERPROFILE\AppData\Local\hermes\gateway-service\Hermes_Gateway.vbs"
$shell = New-Object -ComObject WScript.Shell
$shell.Run("wscript.exe `"$vbsPath`"" , 0, $false)
```

### (C) 新增 restart-detached.ps1

路径：`~/AppData/Local/hermes/scripts/restart-detached.ps1`，Watchdog 专用完整重启脚本。

### (D) 修复 hermes-start-all.sh

改为 PowerShell DETACHED vbs 调用，不再 `hermes gateway run &`。

## 剩余风险

- **HermesAutoStart 计划任务**：`RunLevel=Highest + LogonType=Interactive`，Action 仍指向 `bash.exe → hermes-start-all.sh`，权限受限无法直接改 `ServiceInteractive`。需手动改为直接调用 `Hermes_Gateway.cmd`。
- **restart-hermes-external.sh**：二进制文件，需单独检查。

## 关键经验

1. **`Start-Process -WindowStyle Hidden` 不等于"脱离"**——进程仍在父进程树下。
2. **`wscript.exe Run(..., 0, False)` 才是真正的 DETACHED**——进程作为 Explorer 子进程运行。
3. **计划任务必须 `ServiceInteractive`** 才能脱离桌面会话，`Interactive` 绑定登录桌面。
