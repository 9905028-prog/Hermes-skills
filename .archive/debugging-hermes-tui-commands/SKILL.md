---
name: debugging-hermes-tui-commands
description: "Debug Hermes TUI slash commands: Python, gateway, Ink UI. Use for TUI debugging. Triggers: 'debug tui', 'tui command', 'slash command', 'hermes tui'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [debugging, hermes-agent, tui, slash-commands, typescript, python]
related_skills: [python-debugpy, node-inspect-debugger, systematic-debugging]
---

# Debugging Hermes TUI Slash Commands

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 调试前 | 确认问题层级（Python/backend/gateway/frontend）|
| **CHECKPOINT-2** | 调试前 | 确认command在TUI frontend存在 |
| **CHECKPOINT-3** | 调试前 | 确认command在Python backend注册 |
| **STOP** | command不存在 | 检查注册流程 |

---

## 架构概览

```
Python backend (hermes_cli/commands.py)     <- canonical COMMAND_REGISTRY
       │
       ▼
TUI gateway (tui_gateway/server.py)         <- slash.exec / command.dispatch
       │
       ▼
TUI frontend (ui-tui/src/app/slash/)        <- local handlers + fallthrough
```

**Command definitions必须在Python和TypeScript中一致注册才能正常工作。**

---

## 何时使用

- Slash command在一个部分存在但无法完全工作
- 需要同时添加command到backend和frontend
- Command autocomplete不工作
- CLI和TUI行为不一致
- Command持久化config但TUI不实时应用

---

## 调查步骤

### 1. 检查TUI frontend

```bash
search_files --pattern "/commandname" --file_glob "*.ts" --path ui-tui/
search_files --pattern "/commandname" --file_glob "*.tsx" --path ui-tui/
```

### 2. 检查TUI command定义

```bash
read_file ui-tui/src/app/slash/commands/core.ts
# 如果不存在：
search_files --pattern "commandname" --path ui-tui/src/app/slash/commands --target files
```

### 3. 检查Python backend

```bash
grep -r "commandname" hermes_cli/commands.py
```

### 4. 检查gateway路由

```bash
grep -r "commandname" tui_gateway/
```

---

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| Command不在autocomplete | Python未注册 | 添加到COMMAND_REGISTRY |
| CLI工作但TUI不工作 | frontend未处理 | 添加frontend handler |
| Config持久化但TUI不更新 | gateway未推送 | 检查gateway事件推送 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **command未注册** | autocomplete无 | 检查COMMAND_REGISTRY |
| **frontend未处理** | TUI无响应 | 添加frontend handler |
| **gateway路由错误** | 404/500错误 | 检查gateway路由 |
| **前后端不一致** | 行为不一致 | 同步前后端定义 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **只修改一端** | 不一致 | 同步前后端 |
| **不检查注册** | 功能缺失 | 先验证注册 |
| **忽略gateway日志** | 问题难定位 | 检查gateway日志 |

---

## 验证清单

- [ ] command在Python backend注册
- [ ] command在TUI frontend处理
- [ ] gateway路由正确
- [ ] autocomplete显示command

---

## 参考资源

- `references/hermes-tui-architecture.md` — TUI架构详解
- `references/slash-command-registry.md` — Command注册指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
