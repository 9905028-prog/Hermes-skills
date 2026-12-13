---
name: github-issues
description: "Create, triage, label, assign GitHub issues via gh or REST. Use for issue management. Triggers: 'github issues', 'create issue', 'github issue', 'triage issues'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: github
tags: [GitHub, Issues, Project-Management, Bug-Tracking, Triage]
related_skills: [github-auth, github-pr-workflow]
---

# GitHub Issues Management

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认已认证GitHub（`gh auth status`）|
| **CHECKPOINT-2** | 创建issue前 | 确认repo信息正确 |
| **CHECKPOINT-3** | 操作前 | 确认 `gh` CLI已安装或 `GITHUB_TOKEN` 已设置 |
| **STOP** | 认证失败 | 运行 `gh auth login` |

---

## Prerequisites

### Setup

```bash
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH=***  AUTH=***  # 设置 GITHUB_TOKEN
fi

# 获取repo信息
REMOTE_URL=$(git remote get-url origin)
OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)
```

---

## 常用操作

### 列出issues

```bash
gh issue list
gh issue list --state open --label "bug"
gh issue list --assignee @me
gh issue list --search "authentication error" --state all
```

### 查看issue

```bash
gh issue view 42
gh issue view 42 --comments
```

### 创建issue

```bash
gh issue create --title "Fix authentication bug" --body "Description..."
```

### 更新issue

```bash
gh issue edit 42 --add-label "bug" --assignee @me
```

### 添加评论

```bash
gh issue comment 42 --body "Fixed in PR #50"
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未认证GitHub** | `gh: command not found` 或 auth失败 | 运行 `gh auth login` |
| **不在git repo** | 无法获取remote | 先 `git clone` 或指定repo |
| **gh未安装** | `command not found` | 降级到curl + GITHUB_TOKEN |
| **Token权限不足** | 403 Forbidden | 检查token scope |
| **Repo不存在** | 404 Not Found | 确认OWNER/REPO正确 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查认证** | 操作失败 | 先运行 `gh auth status` |
| **不在repo中操作** | 无法获取remote | 先 `git clone` 或指定repo |
| **不处理gh未安装** | 命令失败 | 降级到curl + GITHUB_TOKEN |
| **在代码中硬编码token** | 安全风险 | 使用环境变量或gh auth |

---

## 验证清单

- [ ] `gh auth status` 显示authenticated
- [ ] 在git repo中或指定了repo
- [ ] Token有足够scope（如使用curl）

---

## 参考资源

- `references/github-issues-graphql.md` — GraphQL查询参考
- `references/github-labels.md` — 常用labels

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.1.0 | - | 添加curl fallback |
| 1.0.0 | - | 初始版本 |
