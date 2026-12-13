---
name: codex
description: "Delegate coding to OpenAI Codex CLI. Use for autonomous coding. Triggers: 'codex', 'openai codex', 'codex cli', 'autonomous coding codex'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: autonomous-ai-agents
tags: [Coding-Agent, Codex, Autonomous, OpenAI, CLI]
related_skills: [claude-code, opencode, hermes-agent]
---

# OpenAI Codex CLI

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 使用前 | 确认Codex CLI已安装 |
| **CHECKPOINT-2** | 运行前 | 确认OpenAI API密钥配置 |
| **CHECKPOINT-3** | 交互前 | 确认使用pty=true |
| **STOP** | 认证失败 | 配置OpenAI API密钥 |

---

## Prerequisites

### 安装

```bash
npm install -g @anthropic-ai/codex-cli
# 或
pip install codex-cli
```

### 认证

```bash
codex config set api-key YOUR_OPENAI_API_KEY
# 或设置环境变量
export OPENAI_API_KEY=sk-...
```

### 验证

```bash
codex --version
codex config get api-key  # 验证配置
```

---

## 使用模式

### 一次性任务

```bash
terminal(
    command="codex 'Add error handling to this function'",
    workdir="~/project"
)
```

### 交互式会话

```bash
terminal(
    command="codex",
    workdir="~/project",
    pty=true
)
```

### 带上下文文件

```bash
terminal(
    command="codex 'Refactor this module' -f src/module.py -f tests/test_module.py",
    workdir="~/project"
)
```

---

## 命令参考

| 命令 | 说明 |
|------|------|
| `codex 'prompt'` | 一次性执行 |
| `codex` | 交互式会话 |
| `codex config get <key>` | 获取配置 |
| `codex config set <key> <value>` | 设置配置 |
| `codex --help` | 帮助 |

---

## 最佳实践

### 1. 明确提示

**好：** "Add input validation to the `parse_user_input` function. Return a tuple of (success: bool, message: str)."

**坏：** "Fix this function."

### 2. 提供上下文

```bash
codex 'Add caching to improve performance' \
  -f src/api.py \
  -f src/cache.py \
  -f README.md
```

### 3. 审查输出

Codex输出应经过审查：
- 检查代码质量
- 运行测试
- 确认符合项目规范

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **CLI未安装** | `command not found` | 安装codex-cli |
| **API密钥缺失** | 认证错误 | 配置API密钥 |
| **提示不清晰** | 输出不符合预期 | 重写提示 |
| **输出未审查** | 代码质量问题 | 始终审查Codex输出 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证安装** | 命令失败 | 先 `codex --version` |
| **不检查API密钥** | 认证失败 | 先 `codex config get api-key` |
| **提示模糊** | 输出不符合预期 | 提供清晰明确的提示 |
| **不审查输出** | 代码质量问题 | 始终审查并测试 |

---

## 验证清单

- [ ] Codex CLI已安装
- [ ] OpenAI API密钥配置
- [ ] 提示清晰明确
- [ ] 输出已审查
- [ ] 测试通过

---

## 参考资源

- `references/codex-commands.md` — 命令参考
- `references/codex-prompt-guide.md` — 提示编写指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
