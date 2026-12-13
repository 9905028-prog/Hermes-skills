---
name: github-code-review
description: "Review PRs: diffs, inline comments via gh or REST. Use for code review. Triggers: 'code review', 'review pr', 'github review', 'review changes'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: github
tags: [GitHub, Code-Review, Pull-Requests, Git, Quality]
related_skills: [github-auth, github-pr-workflow]
---

# GitHub Code Review

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认已认证GitHub |
| **CHECKPOINT-2** | 审查前 | 确认在git repo中 |
| **CHECKPOINT-3** | PR审查前 | 确认PR存在且可访问 |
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

## 审查本地更改（推送前）

### 获取diff

```bash
# 暂存更改
git diff --staged

# vs main的更改
git diff main...HEAD

# 文件名
git diff --name-only
```

### 审查检查清单

- [ ] 代码风格一致
- [ ] 无硬编码秘密
- [ ] 错误处理适当
- [ ] 测试覆盖
- [ ] 文档更新

---

## 审查GitHub PR

### 列出PR

```bash
gh pr list
gh pr list --author @me
```

### 查看PR

```bash
gh pr view 42
gh pr view 42 --diff
```

### 添加评论

```bash
gh pr comment 42 --body "Consider adding error handling here"
```

### 提交审查

```bash
gh pr review 42 --approve --body "LGTM"
gh pr review 42 --request-changes --body "Please fix..."
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未认证GitHub** | auth失败 | 运行 `gh auth login` |
| **不在git repo** | 无法获取remote | 先 `git clone` |
| **PR不存在** | 404错误 | 确认PR编号正确 |
| **无PR权限** | 403错误 | 检查repo访问权限 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查认证** | 操作失败 | 先 `gh auth status` |
| **不在repo中审查** | 无法获取diff | 先 `git clone` |
| **审查不全面** | 遗漏问题 | 使用检查清单 |

---

## 验证清单

- [ ] `gh auth status` 显示authenticated
- [ ] 在git repo中
- [ ] PR可访问（如审查PR）

---

## 参考资源

- `references/github-review-checklist.md` — 审查检查清单
- `references/github-pr-commands.md` — PR命令参考

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.1.0 | - | 添加curl fallback |
| 1.0.0 | - | 初始版本 |
