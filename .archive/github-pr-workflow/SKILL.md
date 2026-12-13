---
name: github-pr-workflow
description: "GitHub PR lifecycle: branch, commit, open, CI, merge. Use for PR workflow. Triggers: 'github pr', 'create pr', 'pull request', 'open pr', 'merge pr'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: github
tags: [GitHub, Pull-Requests, Git, CI/CD, Workflow]
related_skills: [github-auth, github-code-review, github-issues]
---

# GitHub PR Workflow

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认已认证GitHub |
| **CHECKPOINT-2** | 创建PR前 | 确认代码已commit并push |
| **CHECKPOINT-3** | 合并前 | 确认CI通过且审查完成 |
| **STOP** | CI失败 | 修复问题后重试 |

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

## PR生命周期

### 1. 创建分支

```bash
# 从main创建新分支
git checkout -b feature/my-feature main

# 或从现有分支
git checkout -b fix/my-fix main
```

### 2. 提交更改

```bash
git add .
git commit -m "feat: add user authentication"
```

### 3. Push到远程

```bash
git push -u origin feature/my-feature
```

### 4. 创建PR

```bash
gh pr create \
  --title "feat: add user authentication" \
  --body "## Summary
- Add JWT authentication
- Add login/logout endpoints
- Add auth middleware

## Testing
- Unit tests for auth functions
- Integration tests for endpoints

## Checklist
- [ ] Tests pass
- [ ] Documentation updated" \
  --base main
```

### 5. CI检查

```bash
# 查看CI状态
gh pr view --check-status

# 等待CI完成
gh pr checks
```

### 6. 审查

```bash
# 请求审查
gh pr edit --add-reviewer @username

# 查看审查状态
gh pr view --reviews
```

### 7. 合并

```bash
# 合并PR
gh pr merge --merge

# 或变基合并
gh pr merge --rebase

# 或压缩合并
gh pr merge --squash
```

---

## PR模板

```markdown
## Summary
<Brief description of changes>

## Changes
- Change 1
- Change 2

## Testing
<How to test these changes>

## Screenshots (if applicable)
<Screenshots>

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] Tests pass
- [ ] No new warnings
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未认证GitHub** | auth失败 | 运行 `gh auth login` |
| **分支未push** | PR创建失败 | 先 `git push` |
| **CI失败** | CI状态失败 | 修复问题后重试 |
| **审查未通过** | 审查请求更改 | 修复后重新提交 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查CI状态** | 合并失败代码 | 确认CI通过 |
| **不请求审查** | 质量风险 | 请求至少1人审查 |
| **大PR一次性提交** | 审查困难 | 拆分为小PR |
| **不更新分支** | 冲突 | 定期rebase/main |

---

## 验证清单

- [ ] 分支从最新main创建
- [ ] 代码已commit并push
- [ ] PR描述清晰完整
- [ ] CI通过
- [ ] 审查通过
- [ ] 无冲突

---

## 参考资源

- `references/github-pr-best-practices.md` — PR最佳实践
- `references/github-ci-integration.md` — CI集成指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
