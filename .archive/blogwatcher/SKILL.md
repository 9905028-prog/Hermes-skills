---
name: blogwatcher
description: "Monitor blogs and RSS/Atom feeds via blogwatcher-cli tool. Use for content monitoring. Triggers: 'blogwatcher', 'rss feed', 'monitor blog', 'subscribe feed', 'blog monitoring'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: research
tags: [blogwatcher, rss, atom, monitoring, feeds, content]
related_skills: [search, arxiv]
---

# Blog & RSS Feed Monitoring

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 监控前 | 确认blogwatcher-cli已安装 |
| **CHECKPOINT-2** | 订阅前 | 确认RSS/Atom URL有效 |
| **CHECKPOINT-3** | 检查前 | 确认feed可访问 |
| **STOP** | CLI未安装 | 安装blogwatcher-cli |

---

## Prerequisites

### 安装

```bash
pip install blogwatcher-cli
# 或
uv pip install blogwatcher-cli
```

### 验证

```bash
blogwatcher --version
```

---

## 常用操作

### 添加订阅

```bash
blogwatcher add "https://example.com/feed.xml" --name "Example Blog"
```

### 列出订阅

```bash
blogwatcher list
```

### 检查新内容

```bash
blogwatcher check
blogwatcher check --since 1d  # 检查过去1天
blogwatcher check --since 1w  # 检查过去1周
```

### 查看条目

```bash
blogwatcher entries --limit 10
blogwatcher entries --feed "Example Blog" --limit 5
```

### 标记已读

```bash
blogwatcher mark-read --all
blogwatcher mark-read --entry ENTRY_ID
```

### 搜索条目

```bash
blogwatcher search "keyword"
blogwatcher search "keyword" --feed "Example Blog"
```

---

## 支持的Feed类型

| 类型 | 说明 |
|------|------|
| RSS 2.0 | 标准RSS格式 |
| Atom | Atom订阅格式 |
| JSON Feed | JSON格式订阅 |

---

## 配置

### 配置文件位置

```
~/.config/blogwatcher/config.yaml
```

### 配置示例

```yaml
feeds:
  - name: "Tech Blog"
    url: "https://example.com/feed.xml"
    category: "technology"
    enabled: true

  - name: "AI Research"
    url: "https://arxiv.org/rss/cs.LG"
    category: "research"
    enabled: true

settings:
  check_interval: 1h
  max_entries: 100
  auto_mark_read: false
```

---

## 自动化

### Cron定期检查

```bash
# 每小时检查一次
0 * * * * blogwatcher check --notify
```

### 与Hermes集成

```bash
# 检查新内容并通知
blogwatcher check --since 1h --format json | hermes process
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **CLI未安装** | `command not found` | 安装blogwatcher-cli |
| **Feed URL无效** | 解析失败 | 验证URL格式 |
| **Feed不可访问** | 网络错误 | 检查网络连接 |
| **格式不支持** | 解析错误 | 确认是RSS/Atom/JSON |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证CLI安装** | 命令失败 | 先 `blogwatcher --version` |
| **添加无效URL** | 解析失败 | 先测试URL可访问 |
| **不处理网络错误** | 检查失败 | 实现重试逻辑 |
| **忽略feed格式** | 解析错误 | 确认格式支持 |

---

## 验证清单

- [ ] blogwatcher-cli已安装
- [ ] Feed URL有效
- [ ] Feed可访问
- [ ] 配置正确

---

## 参考资源

- `references/blogwatcher-commands.md` — 命令参考
- `references/rss-feed-formats.md` — Feed格式说明

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
