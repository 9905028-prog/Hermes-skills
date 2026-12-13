---
name: kanban-orchestrator
description: "Decomposition playbook for Kanban orchestrator. Use for routing multi-agent work. Triggers: 'kanban orchestrator', 'decompose task', 'kanban routing', 'multi-agent orchestration'."
version: 4.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: devops
tags: [kanban, multi-agent, orchestration, routing, decomposition]
related_skills: [kanban-worker]
---

# Kanban Orchestrator — Decomposition Playbook

> **v4.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 分解前 | 确认可用profiles列表 |
| **CHECKPOINT-2** | 分配前 | 确认assignee存在于profiles |
| **CHECKPOINT-3** | 创建前 | 确认任务适合Kanban（非小任务）|
| **STOP** | 无合适assignee | 询问用户创建新profile或选择现有 |

---

## Step 0: 发现可用Profiles

**必须在使用Kanban前确认profiles！**

```bash
hermes profile list
```

或询问用户："你有哪些profiles设置？"

> ⚠️ 分配给不存在的assignee会导致任务永远停留在`ready`状态。

---

## 何时使用Kanban（vs直接做）

| 条件 | 使用Kanban |
|------|-----------|
| 需要多个专家 | ✅ |
| 工作需持久化（崩溃恢复）| ✅ |
| 用户可能中途干预 | ✅ |
| 多个子任务可并行 | ✅ |
| 需要审查/迭代 | ✅ |
| 审计追踪重要 | ✅ |
| 以上都不满足 | ❌ 用 `delegate_task` 或直接回答 |

---

## 反诱惑规则

| 规则 | 说明 |
|------|------|
| **不要自己执行工作** | 你的工具集通常不包含terminal/file/web |
| **每个具体任务都创建Kanban任务** | 每次都要 |
| **先拆分多lane请求** | 提取独立工作流，每个lane一个card |
| **独立lane并行运行** | 不依赖的lane不链接 |
| **依赖任务必须指定parents** | 不要事后链接 |
| **无合适profile时询问用户** | 不要发明profile名 |

---

## 分解流程

### Step 1: 理解目标

- 用户想要什么？
- 有哪些独立工作流？
- 有哪些数据依赖？

### Step 2: 发现Profiles

```bash
hermes profile list
# 或
kanban_list(assignee="researcher")  # 验证单个assignee
```

### Step 3: 分解任务

将大任务拆分为独立子任务，每个子任务：
- 有明确目标
- 可独立执行
- 有明确的输入输出

### Step 4: 创建Kanban任务

```python
kanban_create(
    title="Research competitor pricing",
    body="...",
    assignee="researcher",
    parents=[]  # 依赖的任务ID列表
)
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **assignee不存在** | 任务永远在ready | 先 `hermes profile list` |
| **任务分解不当** | 子任务无法独立执行 | 重新分解，确保独立性 |
| **依赖关系错误** | 任务执行顺序错误 | 正确设置parents |
| **自己执行工作** | 违反规则 | 创建Kanban任务分配 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查profiles就分配** | 任务停滞 | 先 `hermes profile list` |
| **发明assignee名** | 任务被丢弃 | 只使用存在的profiles |
| **自己执行分配的任务** | 违反规则 | 创建Kanban任务 |
| **依赖任务不设置parents** | 执行顺序错误 | 正确设置parents |

---

## 验证清单

- [ ] 确认可用profiles
- [ ] 任务分解为独立子任务
- [ ] 依赖关系正确设置
- [ ] 每个子任务有明确目标

---

## 参考资源

- `references/kanban-decomposition-patterns.md` — 分解模式
- `references/kanban-dependency-management.md` — 依赖管理

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 4.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 3.0.0 | - | 添加profiles发现 |
| 2.0.0 | - | 添加反诱惑规则 |
| 1.0.0 | - | 初始版本 |
