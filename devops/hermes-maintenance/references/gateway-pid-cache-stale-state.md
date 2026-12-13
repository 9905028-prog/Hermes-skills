# Gateway PID 缓存导致"假存活"陷阱

> 2026-07-26 实测：`hermes gateway start` 报告 `already running (PID 45872)`，但进程实际已死（端口无 LISTENING）

---

## 问题描述

当 Gateway 进程被 `taskkill` 或其他方式杀死后，`hermes gateway start` 仍然报告：
```
✓ Gateway already running (PID 45872)
```
但进程已不存在，端口 8647 无 LISTENING，Gateway 没有实际运行。

## 根因

Hermes Gateway 的状态检测依赖两个机制：
1. `gateway.pid` — 记录上次启动的 PID
2. `gateway_state.json` — 运行时状态文件，`gateway/status.py` 中的 `_GATEWAY_RUNNING_PID_CACHE_TTL_SECONDS = 1.0` 秒 PID 缓存
3. Windows 任务计划程序 `Hermes_Gateway` — 注册了 PID 45872 作为"运行中"

进程已死但状态文件残留，导致 Gateway 误判自身仍在运行。

## 诊断要点

**不要用 `ps -p <pid>`** — 它对已死 PID 返回非空表头（包含 PID/PPID/PGID 等字段），会造成"进程还在"的假象。

**正确诊断方式**：
```bash
# 方法1：grep 搜索 gateway 进程（无输出=进程不存在）
ps aux | grep -i gateway | grep -v grep

# 方法2：检查端口是否监听（无输出=进程不存在）
netstat -an | grep 8647

# 方法3：检查 PID 文件
cat ~/.hermes/gateway.pid 2>/dev/null
```

## 修复步骤

```bash
# 1. 强制清理状态文件
rm -f ~/.hermes/gateway.pid ~/.hermes/gateway_state.json ~/.hermes/gateway.lock

# 2. 删除任务计划程序（如已注册）
schtasks /delete /tn "Hermes_Gateway" /f

# 3. 重新启动
hermes gateway start
```

## 源码位置

状态检测代码在 `gateway/status.py`：
- `get_runtime_status_running_pid()` — PID 缓存 + 运行时状态读取
- `_looks_like_gateway_process()` — 进程身份验证
- `_GATEWAY_RUNNING_PID_CACHE_TTL_SECONDS = 1.0` — 缓存 TTL
