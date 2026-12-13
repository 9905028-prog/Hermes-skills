---
name: linear
description: "Linear: manage issues, projects, teams via GraphQL + curl. Use for project management. Triggers: 'linear', 'linear issue', 'create issue', 'linear api'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: productivity
tags: [Linear, Project Management, Issues, GraphQL, API, Productivity]
related_skills: [github-issues, airtable]
---

# Linear — Issue & Project Management

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认 `LINEAR_API_KEY` 已设置 |
| **CHECKPOINT-2** | 创建issue前 | 确认team ID正确 |
| **CHECKPOINT-3** | 查询前 | 确认GraphQL查询语法正确 |
| **STOP** | 401错误 | 检查API Key是否有效 |

---

## Setup

### 1. 获取API Key

访问：**Linear Settings > Account > Security & access > Personal API keys**

URL：https://linear.app/settings/account/security

> 注意：org-level Settings > API 页面只显示OAuth apps，个人API key在Account页面。

### 2. 设置环境变量

```bash
# 添加到 ~/.hermes/.env
LINEAR_API_KEY=lin_xx...
## API Basics

| 参数 | 值 |
|------|-----|
| **Endpoint** | `https://api.linear.app/graphql` (POST) |
| **Auth header** | `Authorization: $LINEAR_API_KEY` (无Bearer前缀) |
| **Content-Type** | `application/json` |
| **ID格式** | UUID 或短标识符（如 `ENG-123`） |

### 基础查询

```bash
curl -s -X POST https://api.linear.app/graphql \
  -H "Authorization: $LINEAR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "{ viewer { id name } }"}' | python3 -m json.tool
```

---

## Python Helper Script

零依赖Python CLI（`scripts/linear_api.py`）：

```bash
SCRIPT=$(dirname "$(find ~/.hermes -path '*skills/productivity/linear/scripts/linear_api.py' 2>/dev/null | head -1)")/linear_api.py

python3 "$SCRIPT" whoami
python3 "$SCRIPT" list-teams
python3 "$SCRIPT" get-issue ENG-42
python3 "$SCRIPT" create-issue --title "Fix bug" --team "ENG"
```

### 可用命令

`whoami`, `list-teams`, `list-projects`, `list-states`, `list-issues`, `get-issue`, `search-issues`, `create-issue`, `update-issue`, `update-status`, `add-comment`, `list-documents`, `get-document`, `search-documents`, `raw`

---

## Workflow States

Linear使用 `WorkflowState` 对象，有6种类型：

| 类型 | 说明 |
|------|------|
| `backlog` | 待办 |
| `unstarted` | 未开始 |
| `started` | 进行中 |
| `completed` | 已完成 |
| `canceled` | 已取消 |
| `archived` | 已归档 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未设置API Key** | 401 Unauthorized | 检查 `LINEAR_API_KEY` 是否已设置 |
| **Team不存在** | GraphQL返回null | 检查team ID或短标识符是否正确 |
| **GraphQL语法错误** | 400 Bad Request | 验证GraphQL查询语法 |
| **Rate limit** | 429 Too Many Requests | 等待后重试 |
| **Token过期/失效** | 401 Unauthorized | 重新生成API key |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查API Key** | 401错误 | 先验证 `LINEAR_API_KEY` |
| **使用错误的team ID** | 创建失败 | 先用 `list-teams` 确认team |
| **不处理429限流** | 请求失败 | 实现重试逻辑 |
| **在代码中硬编码key** | 安全风险 | 使用环境变量 |

### 禁止的认证方式

- ❌ 在代码中硬编码LINEAR_API_KEY
- ❌ 使用过期的API key

---

## 验证清单

- [ ] `LINEAR_API_KEY` 已设置
- [ ] 使用 `whoami` 验证认证
- [ ] 使用 `list-teams` 获取team ID
- [ ] 实现了429限流处理

---

## 参考资源

- `references/linear-graphql-queries.md` — 常用GraphQL查询
- `references/linear-issue-lifecycle.md` — Issue生命周期

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
