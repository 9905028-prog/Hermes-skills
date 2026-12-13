---
name: google-workspace
description: "Gmail, Calendar, Drive, Docs, Sheets via gws CLI or Python. Use for Google services. Triggers: 'gmail', 'google calendar', 'google drive', 'google workspace'."
version: 2.0.0
author: Nous Research (optimized via darwin-skill互优化)
license: MIT
category: productivity
tags: [Google, Gmail, Calendar, Drive, Sheets, Docs, Contacts, Email, OAuth]
homepage: https://github.com/NousResearch/hermes-agent
related_skills: [himalaya, notion]
---

# Google Workspace

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认 `google_token.json` 和 `google_client_secret.json` 已存在 |
| **CHECKPOINT-2** | 首次使用前 | 运行setup脚本完成OAuth授权 |
| **CHECKPOINT-3** | 选择工具前 | 确认 `gws` CLI是否已安装 |
| **STOP** | OAuth过期 | 重新运行setup脚本 |

---

## Prerequisites

### 必需凭证文件

| 文件 | 说明 |
|------|------|
| `google_token.json` | Google OAuth2 token（由setup脚本创建） |
| `google_client_secret.json` | Google OAuth2 client credentials（从Google Cloud Console下载） |

---

## First-Time Setup

### Step 0: 检查是否已设置

```bash
GSETUP="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/setup.py"
$GSETUP --check
```

如果输出 `AUTHENTICATED`，跳过设置。

### Step 1: 确认需求

**问用户：** "只需要邮件，还是需要Calendar/Drive/Sheets/Docs？"

- **仅邮件** → 使用 `himalaya` 技能（Gmail App Password）
- **需要Google服务** → 继续设置

### Step 2: 运行OAuth设置

```bash
$GSETUP
```

按提示完成OAuth授权流程。

---

## Usage

### 使用gws CLI（推荐）

```bash
gws gmail list          # 列出邮件
gws gmail search "from:alice"  # 搜索邮件
gws calendar list       # 列出日历事件
gws drive list          # 列出Drive文件
```

### 使用Python脚本

```bash
python3 scripts/google_api.py gmail-list
python3 scripts/google_api.py calendar-list
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未设置OAuth** | 401 Unauthorized | 运行setup脚本重新授权 |
| **token过期** | 401 Unauthorized | setup脚本会自动刷新，否则重新授权 |
| **gws未安装** | `command not found` | 降级到Python脚本 |
| **权限不足** | 403 Forbidden | 检查OAuth scope是否包含所需权限 |
| **client secret缺失** | 设置失败 | 从Google Cloud Console重新下载 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查认证状态** | 401错误 | 先运行 `$GSETUP --check` |
| **仅需要邮件却用Google OAuth** | 过度复杂 | 使用 `himalaya` + App Password |
| **在代码中硬编码token** | 安全风险 | 使用 `google_token.json` 文件 |
| **不处理token刷新** | token过期 | setup脚本自动处理，手动检查 |

### 禁止的认证方式

- ❌ 在代码中硬编码OAuth token
- ❌ 使用过期的token不刷新

---

## 验证清单

- [ ] `google_token.json` 存在
- [ ] `google_client_secret.json` 存在
- [ ] `$GSETUP --check` 返回 `AUTHENTICATED`
- [ ] 确认需要的Google服务scope

---

## 参考资源

- `references/gmail-search-syntax.md` — Gmail搜索语法
- `references/google-oauth-troubleshooting.md` — OAuth问题排查

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.1.0 | - | 添加gws CLI支持 |
| 1.0.0 | - | 初始版本 |
