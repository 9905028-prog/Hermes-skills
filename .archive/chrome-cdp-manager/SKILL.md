---
name: chrome-cdp-manager
description: 管理 Chrome CDP 生命周期。启动时开浏览器，任务完成后自动杀进程，不留后台。
version: 1.0.0
category: devops
tags: [browser, cdp, chrome, process-management, cleanup]
author: Hermes Agent
license: MIT
---

# Chrome CDP 生命周期管理

> **核心原则**：用完即焚。每次浏览器任务完成后，自动关闭 Chrome 进程，不留后台残留。

---

## 工作流程

```
任务需要浏览器 → 启动 Chrome CDP → 执行浏览器操作 → 任务完成 → 自动杀 Chrome
```

---

## 启动 Chrome CDP

```bash
# 启动 Chrome（隐藏窗口，独立用户数据目录）
powershell.exe -Command "Start-Process -WindowStyle Hidden -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--remote-debugging-port=9224','--no-first-run','--no-default-browser-check','--disable-sync','--disable-extensions','--disable-background-networking','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-breakpad','--disable-component-update','--disable-notifications','--disable-prompt-on-repost','--disable-session-crashed-bubble','--mute-audio','--user-data-dir=C:\Users\Administrator\.hermes\chrome-cdp-data','--window-size=1,1','--window-position=-9999,-9999'"
```

## 关闭 Chrome CDP（在任务完成后自动执行）

```bash
# 通过端口 9224 查杀
powershell.exe -Command "$p = (netstat -ano | Select-String ':9224.*LISTENING'); if ($p) { $p.Line -match '\d+$' | Out-Null; $pid = $matches[0]; Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue }"

# 或运行关闭脚本
powershell.exe -File "C:\Users\Administrator\AppData\Local\hermes\scripts\chrome-cdp-kill.bat"
```

## 检查是否已运行

```bash
# 检查端口 9224 是否已被占用
curl -s -o /dev/null -w "%{http_code}" http://localhost:9224/json/version 2>/dev/null || echo "not_running"
```

---

## 任务模式

### 模式 A：单次任务（用完即杀）

```
1. 检查 Chrome CDP 是否已运行
2. 如果未运行 → 启动 Chrome CDP
3. 执行浏览器操作（browser_navigate / browser_click / browser_snapshot 等）
4. 任务完成后 → 立即关闭 Chrome CDP
```

### 模式 B：批量任务（复用后杀）

```
1. 启动 Chrome CDP
2. 执行多个浏览器操作
3. 全部完成后 → 关闭 Chrome CDP
```

---

## 强制清理（如果残留）

```bash
# 方法 1：按端口查杀（推荐，不影响正常 Chrome）
powershell.exe -Command "$p = (netstat -ano | Select-String ':9224.*LISTENING'); if ($p) { $p.Line -match '\d+$' | Out-Null; $pid = $matches[0]; Stop-Process -Id $pid -Force }"

# 方法 2：按 PID 文件杀
if exist "%USERPROFILE%\.hermes\chrome-cdp-data\chrome.pid" (
  set /p CDP_PID=<"%USERPROFILE%\.hermes\chrome-cdp-data\chrome.pid"
  taskkill /F /PID %CDP_PID% 2>nul
  del "%USERPROFILE%\.hermes\chrome-cdp-data\chrome.pid"
)
```

---

## 🔴 检查点

| 阶段 | 检查点 | STOP 条件 |
|------|--------|----------|
| 启动前 | CP-1: 端口 9224 未被占用 | 端口已被占用 → 说明已有 Chrome 运行，跳过启动 |
| 启动后 | CP-2: Chrome 已响应 | curl 返回非 200 → 重试或报错 |
| 任务中 | CP-3: 浏览器操作正常 | 连接断开 → 重启 Chrome |
| 任务完成 | **CP-4: 必须关闭 Chrome** | 遗漏关闭 → 后台残留进程 |

---

## 🔴 失败模式

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| Chrome 启动失败 | 端口 9224 无响应 | 重试 1 次，仍失败则报错 |
| 浏览器操作超时 | browser_navigate 卡住 | 超时后 kill Chrome 重开 |
| 忘记关闭 Chrome | 任务已完成但未杀进程 | 任务末尾强制执行关闭 |
| 启动时端口被占用 | 上一次的 Chrome 残留 | 先杀旧进程再启动 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 启动 Chrome 后不关闭 | 无论任务成功/失败，末尾必须杀进程 |
| 用 `taskkill /F /IM chrome.exe` 杀所有 Chrome | 只杀端口 9224 的进程（不影响正常 Chrome） |
| 每次都新建用户数据目录 | 复用 `chrome-cdp-data` 目录，避免重复创建 |
| 任务中手动关闭 Chrome | 让脚本自动管理生命周期 |

---

## 验证清单

- [ ] 启动后端口 9224 可连接
- [ ] 浏览器操作正常
- [ ] 任务完成后 Chrome 进程已关闭
- [ ] 端口 9224 不再被占用
- [ ] 正常 Chrome 不受影响

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-08-02 | 初始创建：Chrome CDP 生命周期管理，启动/关闭/检查流程 |