---
name: opencode
description: "Delegate coding to OpenCode CLI. Use for autonomous coding. Triggers: 'opencode', 'open code', 'autonomous coding', 'opencode run'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: autonomous-ai-agents
tags: [Coding-Agent, OpenCode, Autonomous, Refactoring, Code-Review]
related_skills: [claude-code, codex, hermes-agent]
---

# OpenCode CLI

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 使用前 | 确认OpenCode已安装 |
| **CHECKPOINT-2** | 运行前 | 确认已认证provider |
| **CHECKPOINT-3** | 交互前 | 确认使用pty=true |
| **STOP** | 认证失败 | 运行 `opencode auth login` |

---

## Prerequisites

### 安装

```bash
npm i -g opencode-ai@latest
# 或
brew install anomalyco/tap/opencode
```

### 认证

```bash
opencode auth login
opencode auth list  # 验证
```

### 验证

```bash
opencode --version
```

---

## 使用模式

### 一次性任务

```bash
terminal(
    command="opencode run 'Add retry logic to API calls'",
    workdir="~/project"
)
```

### 带上下文文件

```bash
terminal(
    command="opencode run 'Review config' -f config.yaml -f .env.example",
    workdir="~/project"
)
```

### 交互式TUI

```bash
terminal(
    command="opencode",
    workdir="~/project",
    pty=true
)
```

---

## 二进制解析（重要）

Shell环境可能解析不同的OpenCode二进制。如果行为不一致：

```bash
which -a opencode
opencode --version
```

### 固定二进制路径

```bash
terminal(
    command="$HOME/.opencode/bin/opencode run '...'",
    workdir="~/project",
    pty=true
)
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未安装OpenCode** | `command not found` | 安装opencode-ai |
| **未认证provider** | auth失败 | 运行 `opencode auth login` |
| **二进制不一致** | 行为差异 | 固定二进制路径 |
| **非交互式任务失败** | 超时/错误 | 使用pty=true |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证安装** | 命令失败 | 先 `opencode --version` |
| **不检查认证** | 运行失败 | 先 `opencode auth list` |
| **非交互任务不用pty** | 可能失败 | 交互任务用pty=true |

---

## 验证清单

- [ ] `opencode --version` 显示版本
- [ ] `opencode auth list` 显示provider
- [ ] 项目是git repo（推荐）

---

## 参考资源

- `references/opencode-commands.md` — 命令参考
- `references/opencode-provider-setup.md` — Provider配置

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.2.0 | - | 添加二进制解析 |
| 1.0.0 | - | 初始版本 |
