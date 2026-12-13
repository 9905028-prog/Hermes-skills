---
name: airtable
description: "Airtable REST API via curl. Records CRUD, filters, upserts. Use for database operations. Triggers: 'airtable', 'airtable api', 'database records'."
version: 2.0.0
author: community (optimized via darwin-skill互优化)
license: MIT
category: productivity
tags: [Airtable, Productivity, Database, API, Records]
homepage: https://airtable.com/developers/web/api/introduction
related_skills: [notion, google-workspace]
---

# Airtable — Bases, Tables & Records

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认 `AIRTABLE_API_KEY` 已设置 |
| **CHECKPOINT-2** | 访问base前 | 确认token已授权该base |
| **CHECKPOINT-3** | 写入前 | 确认field名称/ID正确 |
| **STOP** | 403错误 | 检查token是否授权该base |

---

## Prerequisites

### 1. 创建Personal Access Token

访问：https://airtable.com/create/tokens

- Token格式：`pat...`
- 必需scopes：
  - `data.records:read` — 读取行
  - `data.records:write` — 创建/更新/删除行
  - `schema.bases:read` — 列出bases和tables

### 2. 授权Base访问

**重要：** 在token UI中，将需要访问的base添加到token的**Access**列表。

PAT是按base授权的 — 有效token访问未授权的base会返回 `403`。

### 3. 存储Token

```bash
# 添加到 ~/.hermes/.env
AIRTABLE_API_KEY=pat_yo...n> 注意：legacy `key...` API keys 已于2024年2月废弃。

---

## API Basics

| 参数 | 值 |
|------|-----|
| **Endpoint** | `https://api.airtable.com/v0` |
| **Auth header** | `Authorization: Bearer $AIRTA...KEY` |
| **Content-Type** | `application/json` |
| **Rate limit** | 5 requests/sec/base |

### ID格式

| 类型 | 格式 | 说明 |
|------|------|------|
| Base | `app...` | 不变 |
| Table | `tbl...` | 不变 |
| Record | `rec...` | 不变 |
| Field | `fld...` | 不变 |

**优先使用ID而非名称** — ID永不改变，名称可能改变。

---

## 常用操作

### 列出记录

```bash
curl -s "https://api.airtable.com/v0/$BASE_ID/$TABLE?maxRecords=5" \
  -H "Authorization: Bearer $AIRTA...EY" | python3 -m json.tool
```

### 创建记录

```bash
curl -s -X POST "https://api.airtable.com/v0/$BASE_ID/$TABLE" \
  -H "Authorization: Bearer $AIRTA...EY" \
  -H "Content-Type: application/json" \
  -d '{"fields": {"Name": "hello", "Done": true}}'
```

### 更新记录

```bash
curl -s -X PATCH "https://api.airtable.com/v0/$BASE_ID/$TABLE/$RECORD_ID" \
  -H "Authorization: Bearer $AIRTA...EY" \
  -H "Content-Type: application/json" \
  -d '{"fields": {"Done": false}}'
```

### 删除记录

```bash
curl -s -X DELETE "https://api.airtable.com/v0/$BASE_ID/$TABLE/$RECORD_ID" \
  -H "Authorization: Bearer $AIRTA...
## 字段类型

| 字段类型 | 写入格式 |
|---------|---------|
| Single line text | `"Name": "hello"` |
| Long text | `"Notes": "multi\nline"` |
| Number | `"Score": 42` |
| Checkbox | `"Done": true` |
| Single select | `"Status": "Todo"` (需typecast:true) |
| Date | `"Date": "2024-01-15"` |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未设置API Key** | 401 Unauthorized | 检查 `AIRTABLE_API_KEY` 是否已设置 |
| **Base未授权** | 403 Forbidden | 在token UI中添加base到Access列表 |
| **Rate limit** | 429 Too Many Requests | 等待1秒后重试，或降低请求频率 |
| **Field不存在** | 422 Unprocessable | 检查field名称/ID是否正确 |
| **Record不存在** | 404 Not Found | 确认record ID是否正确 |
| **Token过期/失效** | 401 Unauthorized | 重新生成token |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查base授权** | 403错误 | 先确认token已授权该base |
| **使用过期的token** | 401错误 | 重新生成token |
| **不处理429限流** | 请求失败 | 实现重试逻辑，等待1秒 |
| **使用名称而非ID** | 可能出错 | 优先使用ID（不变） |

### 禁止的认证方式

- ❌ 在代码中硬编码AIRTABLE_API_KEY
- ❌ 使用legacy `key...` API keys（已废弃）

---

## 验证清单

- [ ] `AIRTABLE_API_KEY` 已设置
- [ ] Token已授权目标base
- [ ] 使用ID而非名称引用base/table/record
- [ ] 实现了429限流处理

---

## 参考资源

- `references/airtable-api-cheatsheet.md` — Airtable API速查表
- `references/airtable-field-types.md` — 字段类型详解

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.1.0 | - | 添加Python helper脚本 |
| 1.0.0 | - | 初始版本 |
