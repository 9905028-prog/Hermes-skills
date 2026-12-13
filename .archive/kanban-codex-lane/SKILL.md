---
name: kanban-codex-lane
description: "Use Codex CLI as isolated implementation lane in Kanban. Use for Codex integration. Triggers: 'codex lane', 'kanban codex', 'codex worktree', 'codex implementation'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: autonomous-ai-agents
tags: [kanban, codex, worktrees, autonomous-agents]
related_skills: [kanban-worker, codex, hermes-agent]
---

# Kanban Codex Lane

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 使用前 | 确认任务适合Codex lane（编码/重构/文档/测试）|
| **CHECKPOINT-2** | 运行前 | 创建isolated worktree/branch |
| **CHECKPOINT-3** | 完成前 | Hermes独立审查+测试 |
| **STOP** | 任务不适合Codex | 改用直接实现或research |

---

## 何时使用Codex lane

### 适合的条件

- 编码/重构/文档/测试任务，有明确验收标准
- 可评估的bounded diff
- 可用isolated git worktree/branch
- Hermes可独立运行测试
- prompt可说明安全约束和禁止更改的文件

### 不适合的条件

- 需要人类判断（未在Kanban body中捕获）
- 缺少repo访问/Codex auth/时间
- 涉及秘密/凭证存储/私有用户数据/生产订单系统
- 小直接编辑更快更安全
- 纯research任务
- 仅基于Codex自报告就标记Done

---

## 所有权规则

| 规则 | 说明 |
|------|------|
| **Hermes拥有Kanban生命周期** | Codex不能调用kanban_complete/block/create |
| **Hermes拥有最终验收** | Codex commits/diffs视为untrusted patches |
| **Hermes拥有测试执行** | Codex运行测试仅作为建议 |
| **Hermes拥有安全** | 涉及安全边界时拒绝lane |
| **Hermes拥有清理** | 清理stuck Codex进程和临时worktrees |

---

## Worktree和Branch模式

**不要在共享dirty checkout中直接运行Codex。**

```bash
TASK_ID="${HERMES_KANBAN_TASK:-t_manual}"
REPO="/path/to/repo"
BASE="$(git -C "$REPO" rev-parse --abbrev-ref HEAD)"
SAFE_TASK="$(printf '%s' "$TASK_ID" | tr -cd '[:alnum:]_-')"
BRANCH="codex/${SAFE_TASK}/$(date -u +%Y%m%d%H%M%S)"
WORKTREE="/tmp/${SAFE_TASK}-codex-lane"

# 创建工作tree
git worktree add "$WORKTREE" "$BASE"
cd "$WORKTREE"
git checkout -b "$BRANCH"
```

---

## 执行流程

1. **Hermes** 创建isolated worktree
2. **Hermes** 启动Codex并传递prompt
3. **Codex** 执行任务并提交
4. **Hermes** 审查diff
5. **Hermes** 运行测试
6. **Hermes** 决定接受/拒绝
7. **Hermes** 清理worktree

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **任务不适合Codex** | 质量差/安全风险 | 改用直接实现 |
| **未创建工作tree** | 污染主repo | 始终创建工作tree |
| **Hermes不审查** | 接受错误代码 | 始终独立审查 |
| **不运行测试** | 未验证功能 | 始终运行测试 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **直接在主repo运行Codex** | 污染工作区 | 创建工作tree |
| **仅基于Codex报告标记Done** | 未验证 | Hermes独立审查+测试 |
| **Codex调用kanban_complete** | 违反所有权 | Hermes调用 |

---

## 验证清单

- [ ] 任务适合Codex lane
- [ ] 创建了isolated worktree
- [ ] Hermes独立审查了diff
- [ ] Hermes运行了测试
- [ ] 清理了临时worktree

---

## 参考资源

- `references/codex-lane-patterns.md` — Codex lane模式
- `references/worktree-management.md` — Worktree管理

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
