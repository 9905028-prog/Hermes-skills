# 技能名称映射表

> 用户常用描述 → 实际技能名称映射。当用户用自然语言描述技能时，按此表查找实际技能名。

## 联网搜索类

| 用户描述 | 实际技能名 | 说明 |
|----------|-----------|------|
| `tavily-web-search` | `search` | Tavily LLM-optimized web search |
| `web search` | `search` | 通用网络搜索 |
| `find information` | `search` | 信息检索 |

## 浏览器自动化类

| 用户描述 | 实际技能名 | 说明 |
|----------|-----------|------|
| `agent-browser` | `browser-automation` | 浏览器自动化（6引擎） |
| `browser automation` | `browser-automation` | 网页交互、爬虫、表单填写 |
| `web scraping` | `browser-automation` | 网页数据抓取 |

## 安全审查类

| 用户描述 | 实际技能名 | 说明 |
|----------|-----------|------|
| `skill-vetter` | `security-review` | 安全审查技能 |
| `security review` | `security-review` | 提交前安全检查 |
| `code security` | `security-review` | 代码安全审查 |

## 技能管理类

| 用户描述 | 实际技能名 | 说明 |
|----------|-----------|------|
| `find-skills` | `skills_list` + `skill_view` | 查找/查看技能（非独立技能） |
| `list skills` | `skills_list` | 列出可用技能 |
| `view skill` | `skill_view` | 查看技能详情 |
| `create skill` | `skill_manage` (action=create) | 创建新技能 |

## 使用说明

1. 用户输入自然语言描述时，先查此表映射到实际技能名
2. 若表中无匹配，用 `skills_list` 搜索关键词
3. 映射表应定期维护，新增常见用户描述

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-09 | 初始创建，基于用户期望技能名与实际技能名的差异 |