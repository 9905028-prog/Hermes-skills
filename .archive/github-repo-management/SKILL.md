---
name: github-repo-management
description: "Clone/create/fork repos; manage remotes, releases. Use for repo management. Triggers: 'github repo', 'clone repo', 'create repo', 'fork repo', 'github release'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: github
tags: [GitHub, Repositories, Git, Releases, Secrets, Configuration]
related_skills: [github-auth, github-pr-workflow, github-issues]
---

# GitHub Repository Management

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认已认证GitHub |
| **CHECKPOINT-2** | 克隆前 | 确认repo URL正确 |
| **CHECKPOINT-3** | 创建前 | 确认repo名不冲突 |
| **STOP** | 认证失败 | 运行 `gh auth login` |

---

## Prerequisites

### Setup

```bash
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH=***  AUTH=***  # 设置 GITHUB_TOKEN
fi

# 获取GitHub用户名
if [ "$AUTH" = "gh" ]; then
  GH_USER=$(gh api user --jq '.login')
else
  GH_USER=$(curl -s -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user | python3 -c "import sys,json; print(json.load(sys.stdin)['login'])")
fi
```

---

## 克隆仓库

```bash
# 使用gh
gh repo clone owner/repo

# 使用git
git clone https://github.com/owner/repo.git
```

---

## 创建仓库

```bash
gh repo create my-repo --public --description "My project"
gh repo create my-repo --private
```

---

## Fork仓库

```bash
gh repo fork owner/repo --clone
```

---

## 管理远程

```bash
# 添加远程
git remote add upstream https://github.com/owner/repo.git

# 列出远程
git remote -v

# 更新远程
git fetch upstream
```

---

## 发布Release

```bash
gh release create v1.0.0 --title "v1.0.0" --notes "Changes..."
gh release upload v1.0.0 ./dist/*.zip
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未认证GitHub** | auth失败 | 运行 `gh auth login` |
| **repo名冲突** | 422错误 | 更换repo名 |
| **权限不足** | 403错误 | 检查repo访问权限 |
| **URL格式错误** | 克隆失败 | 验证URL格式 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查认证** | 操作失败 | 先 `gh auth status` |
| **不检查repo名** | 创建失败 | 先检查是否已存在 |
| **在代码中硬编码token** | 安全风险 | 使用环境变量或gh auth |

---

## 验证清单

- [ ] `gh auth status` 显示authenticated
- [ ] repo名不冲突
- [ ] 有足够权限

---

## 参考资源

- `references/github-repo-commands.md` — 仓库命令参考
- `references/github-release-guide.md` — Release指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.1.0 | - | 添加curl fallback |
| 1.0.0 | - | 初始版本 |
