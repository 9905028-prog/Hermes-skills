---
name: search
description: "Search the web using Tavily's LLM-optimized API. Use for web research. Triggers: 'search', 'web search', 'research', 'find information'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: research
tags: [search, web, research, information-retrieval, tavily]
related_skills: [web_search, web_extract]
---

# Web Search

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 搜索前 | 确认搜索查询明确 |
| **CHECKPOINT-2** | 搜索前 | 确认Tavily API密钥配置 |
| **CHECKPOINT-3** | 提取前 | 确认URL有效 |
| **STOP** | API密钥缺失 | 配置API密钥 |

---

## 触发条件

- 用户要求搜索信息
- 需要查找最新信息
- 需要验证事实
- 需要研究主题

---

## 搜索模式

### 1. 基本搜索

```python
web_search(query="your search query", limit=5)
```

### 2. 高级搜索

```python
# 使用搜索操作符
web_search(query="site:github.com hermes-agent", limit=5)
web_search(query="filetype:pdf machine learning", limit=5)
web_search(query="intitle:hermes-agent", limit=5)
web_search(query="-term", limit=5)  # 排除
web_search(query='"exact phrase"', limit=5)  # 精确匹配
```

### 3. 内容提取

```python
web_extract(urls=["https://example.com/page1", "https://example.com/page2"])
```

---

## 搜索操作符

| 操作符 | 说明 | 示例 |
|--------|------|------|
| `site:` | 限定域名 | `site:github.com hermes` |
| `filetype:` | 限定文件类型 | `filetype:pdf machine learning` |
| `intitle:` | 标题包含 | `intitle:hermes-agent` |
| `-term` | 排除关键词 | `hermes -python` |
| `"phrase"` | 精确短语 | `"exact phrase"` |

---

## 工作流程

### 1. 明确查询

- 用户想要什么信息？
- 有无特定来源偏好？
- 需要多少结果？

### 2. 执行搜索

```python
results = web_search(query="...", limit=5)
```

### 3. 筛选结果

- 检查结果相关性
- 选择最相关的URL

### 4. 提取内容

```python
content = web_extract(urls=[...])
```

### 5. 总结

- 整合提取的内容
- 给出清晰答案

---

## 云存储访问模式

### Quark网盘

Quark分享链接通常需要 `pwd_id` 或 `stoken` 参数，这些不在公开URL中可见。

**工作流程：**
1. 获取初始cookies
2. 尝试detail API
3. 如缺少pwd_id/stoken，通过POST到 `/sharepage/token` 获取token
4. 用token重试detail API

### 百度网盘

类似Quark，需要提取 `surl` 和 `pwd`（如果有密码）。

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **查询不明确** | 结果不相关 | 重新定义查询 |
| **API密钥缺失** | 认证失败 | 配置Tavily API密钥 |
| **URL提取失败** | 超时/错误 | 重试或使用browser工具 |
| **结果不足** | 空结果 | 放宽查询或增加limit |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证查询** | 结果不相关 | 先明确查询意图 |
| **不检查API状态** | 请求失败 | 先验证API密钥 |
| **不筛选结果** | 信息过载 | 选择最相关结果 |
| **忽略云存储限制** | 无法访问 | 按云存储模式处理 |

---

## 验证清单

- [ ] 搜索查询明确
- [ ] API密钥配置正确
- [ ] 结果相关
- [ ] 内容提取成功

---

## 参考资源

- `references/tavily-api-reference.md` — Tavily API参考
- `references/cloud-storage-access-patterns.md` — 云存储访问模式
- `references/skill-name-mappings.md` — 技能名称映射表（用户常用名 → 实际技能名）

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.1 | 2026-06-09 | 添加技能名称映射参考；用户期望名 `tavily-web-search` → 实际 `search` |
| 2.0.2 | 2026-06-09 | 确认 Tavily API key 配置流程：用户直接提供 key 时需手动写入 .env |
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单+云存储模式 |
| 1.0.0 | - | 初始版本 |
