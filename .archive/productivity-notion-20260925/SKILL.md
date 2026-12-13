---
name: notion
description: "Notion API + ntn CLI: pages, databases, markdown. Use for Notion management. Triggers: 'notion', 'notion api', 'notion page', 'notion database', 'ntn cli'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: productivity
tags: [Notion, API, CLI, Productivity, Knowledge-Base]
homepage: https://developers.notion.com
related_skills: [airtable, google-workspace]
---

# Notion API & CLI

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认 `NOTION_API_TOKEN` 已设置 |
| **CHECKPOINT-2** | 操作前 | 确认integration已授权目标页面 |
| **CHECKPOINT-3** | 使用前 | 确认ntn CLI已安装（如使用CLI）|
| **STOP** | 认证失败 | 检查API token和integration授权 |

---

## Prerequisites

### 1. 创建Integration

访问：https://www.notion.so/my-integrations

1. 点击 "+ New integration"
2. 填写名称、关联workspace
3. 获取 **Internal Integration Token**

### 2. 授权页面

在Notion页面中：
1. 点击右上角 "..." 
2. 选择 "Connections" 
3. 添加你的integration

### 3. 设置Token

```bash
# 添加到 ~/.hermes/.env
NOTION_API_TOKEN=secret_......
```

---

## ntn CLI（推荐）

### 安装

```bash
npm install -g @notionhq/ntn
# 或
pip install notion-client
```

### 认证

```bash
ntn login
# 或设置环境变量
export NOTION_API_TOKEN=secret_......
```

### 常用命令

```bash
# 获取页面内容
ntn pages get <page_id>

# 创建页面
ntn pages create --parent <parent_id> --title "New Page"

# 更新页面
ntn pages update <page_id> --content "Updated content"

# 搜索页面
ntn search "query"

# 获取数据库
ntn databases get <db_id>

# 查询数据库
ntn databases query <db_id> --filter "status = done"

# 添加数据库行
ntn databases rows add <db_id> --properties '{"Name": "Task", "Status": "todo"}'
```

---

## API直接调用

### 基础请求

```bash
curl -s -X GET "https://api.notion.com/v1/pages/$PAGE_ID" \
  -H "Authorization: Bearer $NOTION_API_TOKEN" \
  -H "Notion-Version: 2022-06-28"
```

### 创建页面

```bash
curl -s -X POST "https://api.notion.com/v1/pages" \
  -H "Authorization: Bearer $NOTION_API_TOKEN" \
  -H "Notion-Version: 2022-06-28" \
  -H "Content-Type: application/json" \
  -d '{
    "parent": {"page_id": "PARENT_PAGE_ID"},
    "properties": {
      "Title": {"title": [{"text": {"content": "New Page"}}]}
    }
  }'
```

---

## 数据类型

| 类型 | 说明 |
|------|------|
| `title` | 标题文本 |
| `rich_text` | 富文本 |
| `number` | 数字 |
| `select` | 单选 |
| `multi_select` | 多选 |
| `date` | 日期 |
| `people` | 人员 |
| `checkbox` | 复选框 |
| `url` | URL |
| `files` | 文件 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **Token缺失** | 401 Unauthorized | 检查 `NOTION_API_TOKEN` |
| **Integration未授权页面** | 404/403错误 | 在页面中添加integration |
| **页面ID错误** | 404错误 | 验证页面ID |
| **属性格式错误** | 400错误 | 检查属性JSON格式 |
| **Rate limit** | 429错误 | 等待后重试 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证Token** | 认证失败 | 先测试API调用 |
| **不检查integration授权** | 404/403错误 | 在页面中添加integration |
| **在代码中硬编码token** | 安全风险 | 使用环境变量 |
| **不处理429限流** | 请求失败 | 实现重试逻辑 |

---

## 验证清单

- [ ] `NOTION_API_TOKEN` 已设置
- [ ] Integration已授权目标页面
- [ ] 页面/数据库ID正确
- [ ] 属性格式正确

---

## 参考资源

- `references/notion-api-reference.md` — API参考
- `references/notion-property-types.md` — 属性类型

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
