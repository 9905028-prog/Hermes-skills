---
name: windows-memory-leak
description: Windows内存泄漏诊断。触发：内存不足、explorer.exe异常、系统卡顿。含排查shell扩展方案。
---

# Windows 内存泄漏诊断技能

## 适用场景
- 用户反馈系统内存几乎耗尽，但看不出哪个程序在吃内存
- 系统运行缓慢，任务管理器显示高内存占用
- explorer.exe 内存占用异常高（>1GB 甚至 >5GB）
- 怀疑某个第三方 shell 扩展导致内存泄漏

## 诊断流程

### 第一步：获取内存概况

```bash
# 方式1：/proc/meminfo（git-bash 可用）
cat /proc/meminfo

# 方式2：PowerShell 总体内存
powershell.exe -Command 'Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize, FreePhysicalMemory, @{N="UsedMB";E={[math]::Round(($_.TotalVisibleMemorySize - $_.FreePhysicalMemory)/1KB,1)}} | Format-List'

# 方式3：内存细分（缓存、池、提交量）
powershell.exe -Command 'Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory | Select-Object AvailableMBytes, @{N="CacheMB";E={[math]::Round($_.CacheBytes/1MB,1)}}, PoolNonPagedMB, PoolPagedMB, @{N="CommittedMB";E={[math]::Round($_.CommittedBytes/1MB,1)}} | Format-List'
```

### 第二步：列出 Top 内存进程

**关键命令**（注意 git-bash 下 `$` 需转义或用单引号包裹）：

```bash
# 按工作集排序（物理内存占用）
powershell.exe -Command 'Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 25 Name, @{N="MB";E={[math]::Round($_.WorkingSet64/1MB,1)}} | Format-Table -AutoSize'

# 按私有内存排序（真正泄漏的内存）
powershell.exe -Command 'Get-Process | Where-Object { $_.PrivateMemorySize64 -gt 100MB } | Sort-Object PrivateMemorySize64 -Descending | Select-Object Name, @{N="PM(MB)";E={[math]::Round($_.PrivateMemorySize64/1MB,1)}}, @{N="WS(MB)";E={[math]::Round($_.WorkingSet64/1MB,1)}}, Id | Format-Table -AutoSize'

# 全部进程总内存
powershell.exe -Command 'Get-Process | Measure-Object WorkingSet64 -Sum | Select-Object @{N="TotalMB";E={[math]::Round($_.Sum/1MB,1)}}'
```

### 第三步：检查 explorer.exe 的第三方 DLL

如果 explorer.exe 私有内存异常高（>1GB），检查其加载的第三方模块：

```bash
powershell.exe -Command '$exp = Get-Process explorer -ErrorAction SilentlyContinue; $modules = $exp.Modules | Where-Object { $_.FileName -notlike "C:\\Windows\\*" } | Sort-Object ModuleMemorySize -Descending; $modules | Select-Object @{N="Module";E={$_.ModuleName}}, @{N="Size(KB)";E={[math]::Round($_.ModuleMemorySize/1KB,1)}}, FileName | Format-Table -AutoSize -Wrap | Out-String -Width 200'
```

### 第四步：检查注册的 Shell 扩展

```bash
# 查看所有已批准的 shell 扩展
powershell.exe -Command 'Get-ItemProperty -Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Shell Extensions\Approved" | Get-Member -MemberType NoteProperty | Select-Object -ExpandProperty Name | ForEach-Object { $val = (Get-ItemProperty -Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Shell Extensions\Approved").$_; Write-Host "$_ = $val" }'

# 查看图标覆盖扩展
powershell.exe -Command 'Get-ChildItem -Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\ShellIconOverlayIdentifiers" | Select-Object @{N="Name";E={$_.PSChildName}}, @{N="CLSID";E={(Get-ItemProperty -Path $_.PSPath)."(default)"}} | Format-Table -AutoSize'
```

## 已知的高危第三方 Shell 扩展

| 组件 | DLL | 风险 | 说明 |
|------|-----|------|------|
| **IDM 下载器** | IDMNetMon64.DLL, IDMShellExt64.dll | 🔴 高 | 网络监控缓存泄漏，每次下载累积 |
| **QQ电脑管家** | QMTrayRocketStub64.dll | 🔴 高 | 右键扫描泄漏 |
| **微信输入法** | wetype_tip_core.dll | 🟡 中 | 输入法注入，偶有泄漏 |
| **WinRAR** | 右键菜单扩展 | 🟢 低 | 通常安全 |
| **PDF24** | PDF24 Shell Extension | 🟢 低 | 通常安全 |
| **Everything** | et.exe (独立进程) | 🟡 中 | 搜索索引占用大，但非 explorer 泄漏 |

## 解决方案

### 临时解决（立即释放内存）
```bash
taskkill /f /im explorer.exe && start explorer.exe
```
重启后可用内存会大幅回升（通常释放数 GB）。桌面图标和任务栏短暂刷新，不影响已打开的程序。

### 软件内关闭（推荐，不动注册表）
- **IDM → 设置 → 高级** → 取消勾选"在资源管理器显示下载状态图标"
- **QQ电脑管家 → 设置 → 右键菜单** → 关闭右键扫描
- 改完后重启 explorer

### 注册表禁用（彻底）
```bash
# 禁用 IDM Shell Extension
reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Shell Extensions\Approved" /v "{CDC95B92-E27C-4745-A8C5-64A52A78855D}" /f

# 禁用 QQ电脑管家右键扫描
reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Shell Extensions\Approved" /v "{63332668-8CE1-445D-A5EE-25929176714E}" /f
reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Shell Extensions\Approved" /v "{CBDECEF7-7A29-4cbf-A009-2673D82C7BF9}" /f
```

### 定时重启（预防）
```bash
schtasks /create /tn "RestartExplorerWeekly" /tr "taskkill /f /im explorer.exe && start explorer.exe" /sc weekly /d sun /st 03:00 /f
```

## 🔴 检查点

1. 进程内存排序后，确认 explorer.exe 私有内存是否 >1GB（正常值 ~30-200MB）
2. 检查第三方 DLL 是否加载到 explorer.exe 中（非 C:\Windows\ 路径的 DLL）
3. 确认注册表中的 shell 扩展 CLSID 对应的是已知软件
4. 重启 explorer 后验证内存是否恢复正常
5. 如果在软件设置中关闭了扩展，确认重启后不再加载对应 DLL

**STOP 条件：** 如果 explorer.exe 私有内存 <500MB，说明没有泄漏，无需进一步排查。

## 🔴 失败模式

| 失败模式 | 触发条件 | 处理方式 |
|---------|---------|---------|
| PowerShell 命令报错 ParseError | git-bash 将 `$` 解释为 shell 变量 | 用单引号 `'...'` 包裹 PowerShell 命令，不要在双引号内用 `$_` |
| taskkill 拒绝访问 | 权限不足 | 以管理员身份运行终端 |
| explorer.exe 不自动重启 | start 命令失败 | 手动运行 `start explorer.exe` 或用 `explorer.exe` 直接启动 |
| 注册表项不存在 | 对应软件已卸载 | 跳过，说明该软件已不是问题来源 |
| 重启后内存快速回升 | 泄漏源是系统服务而非 shell 扩展 | 检查 svchost.exe、SearchIndexer.exe 等 |

## 🚫 反例

- ❌ 不要一上来就禁用所有 shell 扩展——先定位再处理
- ❌ 不要混淆 WorkingSet（工作集）和 PrivateMemory（私有内存）——WS 包含共享内存，PM 才是真实的泄漏指标
- ❌ 不要直接重启电脑——用户可能有不保存的工作，先 taskkill explorer 即可
- ❌ 不要用 `taskkill /f /im explorer.exe` 多次执行——如果 explorer 已崩溃，重启一次即可
- ❌ 不要轻易删除注册表中的 shell 扩展 CLSID——先用软件内设置关闭，再考虑注册表

## 验证清单

- [ ] 重启 explorer 前后可用内存对比（应提升 >2GB）
- [ ] 新的 explorer.exe 工作集 <200MB，私有内存 <100MB
- [ ] 第三方 DLL 不再出现在 explorer 模块列表中（如果已禁用）
- [ ] 桌面图标、任务栏、文件资源管理器功能正常
- [ ] 注册表备份（修改前）已保存

## 版本历史

- v1.0 (2026-08-05): 创建，基于 Windows 10 explorer.exe 内存泄漏诊断实践。涵盖诊断流程、已知高危扩展、解决方案、检查点、失败模式。