---
name: arxiv
description: "Search arXiv papers by keyword, author, category. Use for academic research. Triggers: 'arxiv', 'arxiv search', 'research paper', 'academic paper', 'find paper'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: research
tags: [arxiv, research, academic, papers, literature-review]
homepage: https://arxiv.org
related_skills: [search, blogwatcher]
---

# arXiv Paper Search

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 搜索前 | 确认搜索关键词明确 |
| **CHECKPOINT-2** | 搜索前 | 确认选择正确分类 |
| **CHECKPOINT-3** | 获取前 | 确认PDF链接有效 |
| **STOP** | 搜索无结果 | 放宽搜索条件 |

---

## 触发条件

- 用户要求 "arxiv search", "find paper", "research paper on X"
- 需要查找学术文献
- 需要文献综述

---

## arXiv分类

| 分类 | 说明 |
|------|------|
| `cs.*` | 计算机科学 |
| `cs.AI` | 人工智能 |
| `cs.LG` | 机器学习 |
| `cs.CL` | 计算语言学 |
| `cs.CV` | 计算机视觉 |
| `cs.NE` | 神经网络 |
| `stat.ML` | 统计机器学习 |
| `q-bio.*` | 定量生物学 |
| `physics.*` | 物理学 |
| `math.*` | 数学 |

---

## 搜索API

### 基础搜索

```bash
curl -s "http://export.arxiv.org/api/query?search_query=all:transformer&start=0&max_results=5"
```

### 高级搜索

```bash
# 按分类搜索
curl -s "http://export.arxiv.org/api/query?search_query=cat:cs.LG+AND+all:attention&start=0&max_results=5"

# 按作者搜索
curl -s "http://export.arxiv.org/api/query?search_query=author:vaswani&start=0&max_results=5"

# 组合搜索
curl -s "http://export.arxiv.org/api/query?search_query=all:llm+AND+cat:cs.CL&start=0&max_results=10"
```

### 搜索操作符

| 操作符 | 说明 | 示例 |
|--------|------|------|
| `all:` | 搜索所有字段 | `all:transformer` |
| `ti:` | 标题 | `ti:attention` |
| `au:` | 作者 | `au:vaswani` |
| `cat:` | 分类 | `cat:cs.LG` |
| `AND` | 与 | `all:llm AND cat:cs.CL` |
| `OR` | 或 | `all:llm OR all:gpt` |
| `NOT` | 非 | `all:llm NOT all:gpt` |

---

## 解析结果

### XML响应结构

```xml
<entry>
  <id>http://arxiv.org/abs/2301.00001</id>
  <title>Paper Title</title>
  <summary>Abstract text...</summary>
  <author><name>Author Name</name></author>
  <published>2023-01-01</published>
  <link href="http://arxiv.org/pdf/2301.00001" type="application/pdf"/>
</entry>
```

### Python解析

```python
import xml.etree.ElementTree as ET

response = requests.get("http://export.arxiv.org/api/query?search_query=all:transformer&max_results=5")
root = ET.fromstring(response.content)

for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
    title = entry.find('{http://www.w3.org/2005/Atom}title').text
    summary = entry.find('{http://www.w3.org/2005/Atom}summary').text
    pdf_link = entry.find('{http://www.w3.org/2005/Atom}link[@type="application/pdf"]').get('href')
    print(f"{title}\n{summary}\n{pdf_link}\n")
```

---

## 下载PDF

```bash
# 直接下载
curl -O "http://arxiv.org/pdf/2301.00001"

# 或使用arxiv.py库
python -c "import arxiv; paper = arxiv.load(arxiv.Search(query='transformer').results()[0]); paper.download_pdf()"
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **搜索无结果** | 空结果 | 放宽搜索条件 |
| **API超时** | 请求超时 | 重试或减少max_results |
| **PDF下载失败** | 404/403 | 检查arxiv状态 |
| **XML解析错误** | 解析失败 | 检查响应格式 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **搜索词太宽泛** | 结果过多 | 使用分类和AND操作符 |
| **不限制结果数** | API超时 | 设置max_results |
| **不验证PDF链接** | 下载失败 | 先检查链接有效性 |
| **忽略arxiv状态** | 服务不可用 | 检查arxiv状态页 |

---

## 验证清单

- [ ] 搜索关键词明确
- [ ] 选择了正确分类
- [ ] 设置了合理的max_results
- [ ] PDF链接有效

---

## 参考资源

- `references/arxiv-api-reference.md` — API参考
- `references/arxiv-categories.md` — 分类列表

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
