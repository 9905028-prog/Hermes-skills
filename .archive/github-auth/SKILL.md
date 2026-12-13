---
name: github-auth
description: "GitHub authentication setup: HTTPS tokens, SSH keys, gh CLI. Use for GitHub auth. Triggers: 'github auth', 'setup github', 'github token', 'github ssh'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: github
tags: [GitHub, Authentication, Security, SSH, Tokens, CLI]
related_skills: [github-pr-workflow, github-issues, github-code-review]
---

# GitHub Authentication

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认选择认证方式（gh/SSH/token）|
| **CHECKPOINT-2** | 配置前 | 确认GitHub账户可访问 |
| **CHECKPOINT-3** | 使用前 | 验证认证成功 |
| **STOP** | 认证失败 | 检查配置或重新认证 |

---

## 认证方式

| 方式 | 说明 | 适用场景 |
|------|------|---------|
| **gh CLI** | GitHub官方CLI，最推荐 | 日常使用，功能完整 |
| **SSH密钥** | 无密码push/pull | 长期开发，自动化 |
| **Personal Access Token** | HTTPS认证 | 脚本/CI，临时使用 |

---

## 方式1: gh CLI（推荐）

### 安装

```bash
# macOS
brew install gh

# Linux
sudo apt install gh  # Debian/Ubuntu
sudo yum install gh  # RHEL/CentOS

# Windows
choco install gh
```

### 认证

```bash
gh auth login
```

按提示选择：
1. GitHub.com 或 GitHub Enterprise
2. HTTPS 或 SSH
3. 浏览器认证 或 token

### 验证

```bash
gh auth status
```

### 常用命令

```bash
gh auth logout      # 注销
gh auth refresh     # 刷新token
gh auth setup-git   # 配置git使用gh
```

---

## 方式2: SSH密钥

### 生成密钥

```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
# 或
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"
```

### 添加SSH密钥到GitHub

```bash
# 显示公钥
cat ~/.ssh/id_ed25519.pub

# 复制输出，访问 https://github.com/settings/keys 添加
```

### 测试连接

```bash
ssh -T git@github.com
# 预期：Hi username! You've successfully authenticated...
```

### 配置git使用SSH

```bash
git remote set-url origin git@github.com:owner/repo.git
```

---

## 方式3: Personal Access Token

### 创建Token

访问：https://github.com/settings/tokens

选择scopes：
- `repo` — 完整仓库访问
- `workflow` — GitHub Actions
- `admin:org` — 组织管理（如需要）

### 使用Token

```bash
# HTTPS克隆
git clone https://<TOKEN>@github.com/owner/repo.git

# 配置git credential helper
git config --global credential.helper store
```

### 存储Token

```bash
# 添加到~/.hermes/.env
GITHUB_TOKEN=ghp_......n
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **gh未安装** | `command not found` | 安装gh |
| **认证过期** | 401错误 | 运行 `gh auth refresh` |
| **SSH密钥未添加** | 连接拒绝 | 添加公钥到GitHub |
| **Token权限不足** | 403错误 | 检查token scopes |
| **GitHub 下载超时** | `ConnectTimeoutError` / `ReadTimeoutError` | 使用 gh-proxy.com 镜像或 GitHub API 逐文件下载（见 `references/github-download-workaround.md`） |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证认证状态** | 操作失败 | 先 `gh auth status` |
| **在代码中硬编码token** | 安全风险 | 使用环境变量或gh |
| **使用过期token** | 认证失败 | 刷新或重新生成 |
| **SSH密钥权限错误** | 连接失败 | 检查文件权限（600）|

---

## 验证清单

- [ ] 选择合适认证方式
- [ ] 认证配置完成
- [ ] `gh auth status` 通过
- [ ] 或 `ssh -T git@github.com` 成功
- [ ] Token权限足够（如使用token）

---

## 参考资源

- `references/github-token-scopes.md` — Token scopes参考
- `references/github-ssh-troubleshooting.md` — SSH问题排查
- `references/github-download-workaround.md` — GitHub 下载超时变通方案

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.1.0 | 2026-06-08 | 添加 GitHub 下载超时变通方案、国内镜像源配置参考 |
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
