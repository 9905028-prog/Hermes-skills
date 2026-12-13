---
name: subagent-driven-development
description: "Execute plans via delegate_task subagents (2-stage review). Use for parallel development. Triggers: 'subagent', 'delegate', 'parallel development', 'multi-agent'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [subagent, delegate, parallel, development, multi-agent, review]
related_skills: [plan, writing-plans, delegate_task]
---

# Subagent-Driven Development

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 委派前 | 确认任务适合子代理（非交互式）|
| **CHECKPOINT-2** | 委派前 | 确认上下文完整传递 |
| **CHECKPOINT-3** | 审查前 | 确认子代理输出可验证 |
| **STOP** | 任务需交互 | 直接执行或改用其他模式 |

---

## 何时使用

### 适合的场景

- Reasoning-heavy subtasks（debugging, code review, research synthesis）
- 会淹没上下文的大型任务
- 需要条件分支逻辑
- 并行独立工作流

### 不适合的场景

- 需要用户交互的任务（subagents不能调用clarify）
- 需要持久内存的任务（subagents无memory访问）
- 需要发送消息的任务（subagents不能调用send_message）
- 简单机械性任务（直接用execute_code）

---

## 两阶段审查流程

### Stage 1: 执行

```python
delegate_task(
    tasks=[
        {
            "goal": "Implement feature X",
            "context": "File paths, constraints, requirements",
            "toolsets": ["terminal", "file", "web"]
        }
    ]
)
```

### Stage 2: 审查

```python
delegate_task(
    tasks=[
        {
            "goal": "Review implementation of feature X",
            "context": "Subagent output, requirements, constraints",
            "toolsets": ["file"]  # 仅审查，不修改
        }
    ]
)
```

---

## 委派模式

### 1. 单任务委派

```python
delegate_task(
    goal="Implement user authentication",
    context="Files: auth.py, config.py. Constraints: Use JWT, tests required.",
    toolsets=["terminal", "file", "web"]
)
```

### 2. 批量并行委派

```python
delegate_task(
    tasks=[
        {
            "goal": "Implement auth module",
            "context": "..."
        },
        {
            "goal": "Implement user model",
            "context": "..."
        },
        {
            "goal": "Write tests for auth",
            "context": "..."
        }
    ]
)
```

### 3. 两阶段审查

```python
# Stage 1: 执行
result1 = delegate_task(
    tasks=[{"goal": "Implement feature X", "context": "..."}]
)

# Stage 2: 审查
result2 = delegate_task(
    tasks=[{"goal": "Review implementation", "context": result1}]
)
```

---

## 上下文传递

### 必需信息

| 信息 | 说明 |
|------|------|
| **Goal** | 子代理的目标 |
| **Context** | 文件路径、错误信息、约束 |
| **Toolsets** | 启用的工具集 |

### 可选信息

| 信息 | 说明 |
|------|------|
| **Role** | leaf（默认）或 orchestrator |
| **Language** | 响应语言（如"respond in Chinese"）|

---

## 子代理限制

| 限制 | 说明 |
|------|------|
| **无memory** | 子代理无法访问memory工具 |
| **无clarify** | 不能询问用户澄清 |
| **无send_message** | 不能发送消息 |
| **无delegate_task** | leaf子代理不能委派 |
| **无session搜索** | 无法搜索会话历史 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **上下文不完整** | 子代理困惑 | 提供完整context |
| **任务需交互** | 子代理卡住 | 改用直接执行 |
| **工具集不足** | 功能受限 | 添加所需toolsets |
| **审查不严格** | 问题未检出 | 明确审查标准 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **上下文不完整** | 子代理困惑 | 提供完整context |
| **委派需交互的任务** | 子代理卡住 | 改用直接执行 |
| **不审查子代理输出** | 问题未检出 | 两阶段审查 |
| **忽略子代理限制** | 功能不可用 | 检查限制列表 |

---

## 验证清单

- [ ] 任务适合子代理（非交互式）
- [ ] 上下文完整传递
- [ ] 工具集适当
- [ ] 两阶段审查（如适用）

---

## 参考资源

- `references/subagent-patterns.md` — 子代理模式
- `references/delegate-task-reference.md` — delegate_task参考

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
