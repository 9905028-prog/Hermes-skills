---
name: kanban-worker
description: "Pitfalls, examples, and edge cases for Hermes Kanban workers. Use for multi-agent tasks. Triggers: 'kanban worker', 'kanban task', 'multi-agent', 'kanban handoff'."
version: 3.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: devops
tags: [kanban, multi-agent, collaboration, workflow, pitfalls]
related_skills: [kanban-orchestrator]
---

# Kanban Worker — Pitfalls and Examples

> **v3.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 工作前 | 确认workspace类型（scratch/dir/worktree）|
| **CHECKPOINT-2** | 写入前 | 确认tenant隔离（如设置了HERMES_TENANT）|
| **CHECKPOINT-3** | 完成前 | 确认handoff格式正确 |
| **STOP** | workspace类型不明 | 检查HERMES_KANBAN_WORKSPACE |

---

## Workspace处理

### 类型识别

| Kind | 说明 | 行为 |
|------|------|------|
| `scratch` | 新鲜tmp dir，独占 | 自由读写；任务归档后GC |
| `dir:<path>` | 共享持久目录 | 其他运行会读取你的写入；当作长期状态 |
| `worktree` | Git worktree | 如`.git`不存在，先 `git worktree add` |

### 确认workspace类型

```bash
echo $HERMES_KANBAN_WORKSPACE
# 检查路径是否存在.git
```

---

## Tenant隔离

如 `$HERMES_TENANT` 已设置，任务属于tenant命名空间。

**写入持久记忆时，添加tenant前缀：**

```python
# ✅ 正确
memory_add(target="user", content="business-a: Acme is our biggest customer")

# ❌ 错误（会泄漏）
memory_add(target="user", content="Acme is our biggest customer")
```

---

## Handoff格式

### 代码任务

```python
kanban_complete(
    summary="shipped rate limiter — token bucket, keys on user_id with IP fallback, 14 tests pass",
    metadata={
        "changed_files": ["rate_limiter.py", "tests/test_rate_limiter.py"],
        "tests_run": 14,
        "tests_passed": 14,
        "decisions": ["user_id primary, IP fallback for unauthenticated requests"],
    },
)
```

### 需要人工审查

```python
kanban_block(
    reason="review-required: changes need human approval before merge",
)
kanban_comment(
    body=json.dumps({
        "changed_files": [...],
        "tests_run": 14,
        "pr_url": "https://github.com/.../pull/42",
    })
)
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **workspace类型不明** | 无法确定行为 | 检查HERMES_KANBAN_WORKSPACE |
| **tenant泄漏** | 记忆跨tenant污染 | 添加tenant前缀 |
| **handoff格式错误** | 下游无法解析 | 使用标准metadata格式 |
| **未完成就标记完成** | 工作丢失 | 确认所有检查点通过 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查workspace类型** | 行为错误 | 先确认类型 |
| **忽略tenant前缀** | 数据泄漏 | 始终添加前缀 |
| **handoff缺少metadata** | 下游信息不足 | 提供完整metadata |

---

## 验证清单

- [ ] 确认workspace类型
- [ ] tenant前缀已添加（如适用）
- [ ] handoff格式正确
- [ ] 所有检查点通过

---

## 参考资源

- `references/kanban-lifecycle.md` — Kanban生命周期详解
- `references/kanban-handoff-patterns.md` — Handoff模式

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 3.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 2.0.0 | - | 添加tenant隔离 |
| 1.0.0 | - | 初始版本 |
