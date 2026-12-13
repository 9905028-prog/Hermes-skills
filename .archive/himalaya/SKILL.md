---
name: himalaya
description: "Himalaya CLI: IMAP/SMTP email from terminal. Use for email management. Triggers: 'himalaya', 'email cli', 'imap smtp', 'read email'."
version: 2.0.0
author: community (optimized via darwin-skill互优化)
license: MIT
category: email
tags: [Email, IMAP, SMTP, CLI, Communication]
homepage: https://github.com/pimalaya/himalaya
related_skills: [google-workspace]
---

# Himalaya Email CLI

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 使用前 | 确认 `himalaya` CLI已安装 |
| **CHECKPOINT-2** | 操作前 | 确认config文件存在 |
| **CHECKPOINT-3** | 发送前 | 确认IMAP/SMTP凭证已配置 |
| **STOP** | 认证失败 | 运行 `himalaya account configure` |

---

## Prerequisites

### 1. 安装Himalaya

> ⚠️ **重要：`pip install himalaya` 安装的是 scikit-learn ML 包，不是邮件 CLI 工具！**

```bash
# 预编译二进制（Linux/macOS — 推荐）
curl -sSL https://raw.githubusercontent.com/pimalaya/himalaya/master/install.sh | PREFIX=~/.local sh

# macOS via Homebrew
brew install himalaya

# 或 via cargo
cargo install himalaya --locked

# Windows: 从 GitHub Releases 下载预编译二进制
# https://github.com/pimalaya/himalaya/releases
```

### 2. 配置文件

位置：`~/.config/himalaya/config.toml`

### 3. 凭证配置

IMAP/SMTP凭证（密码安全存储）。

---

## 安装验证

```bash
himalaya --version
```

---

## 配置设置

### 交互式配置

```bash
himalaya account configure
```

### 手动配置

```toml
[accounts.personal]
email = "you@example.com"
imap.host = "imap.example.com"
imap.port = 993
smtp.host = "smtp.example.com"
smtp.port = 587
```

---

## 常用操作

### 列出邮件

```bash
himalaya inbox
himalaya inbox --unread
```

### 阅读邮件

```bash
himalaya read <message-id>
```

### 发送邮件

```bash
himalaya send --to "recipient@example.com" \
  --subject "Subject" \
  --body "Body text"
```

### 搜索邮件

```bash
himalaya search "from:alice subject:meeting"
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **CLI未安装** | `command not found` | 安装himalaya |
| **config缺失** | 配置错误 | 运行 `account configure` |
| **凭证错误** | 认证失败 | 检查IMAP/SMTP设置 |
| **SSL/TLS问题** | 连接失败 | 检查端口和加密设置 |
| **pip误装** | `himalaya` 是ML包 | 卸载 pip 版本，用 cargo/GitHub 安装 CLI |
| **网络限制** | GitHub 不可达 | 使用国内镜像或预编译二进制 |
| **SMTP认证失败** | `Login denied` / `SMTPServerDisconnected` | 检查授权码是否有效、SMTP服务是否开启 |

### SMTP认证失败排查（QQ邮箱示例）

```bash
# 1. 验证端口连通性
curl -v smtps://smtp.qq.com:465 --max-time 10

# 2. 测试AUTH登录（使用curl）
curl -v smtps://smtp.qq.com:465 \
  --user "邮箱@qq.com:授权码" \
  --mail-from "邮箱@qq.com" \
  --mail-rcpt "收件人@example.com" \
  -T /dev/null

# 3. 如果返回 "Login denied" (curl: 67)，授权码无效
#    → 重新进入 QQ邮箱 → 设置 → 账户 → 生成新授权码

# 4. Python 测试（绕过证书验证）
python -c "
import smtplib, ssl
ctx = ssl._create_unverified_context()
s = smtplib.SMTP_SSL('smtp.qq.com', 465, context=ctx)
s.login('邮箱@qq.com', '授权码')
print('登录成功')
s.quit()
"
```

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证安装** | 命令失败 | 先 `himalaya --version` |
| **不检查config** | 认证失败 | 先 `himalaya account list` |
| **在代码中硬编码密码** | 安全风险 | 使用安全存储 |

---

## 验证清单

- [ ] `himalaya --version` 显示版本
- [ ] config文件存在
- [ ] 账户已配置
- [ ] 可以成功收发邮件

---

## 参考资源

- `references/himalaya-config.md` — 配置详解
- `references/himalaya-commands.md` — 命令参考

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.1.0 | - | 添加安装选项 |
| 1.0.0 | - | 初始版本 |
