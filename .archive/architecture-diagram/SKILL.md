---
name: architecture-diagram
description: "Dark-themed SVG architecture/cloud/infra diagrams as HTML. Use for architecture visualization. Triggers: 'architecture diagram', 'draw architecture', 'system diagram', 'infra diagram'."
version: 2.0.0
author: Cocoon AI (optimized via darwin-skill互优化)
license: MIT
category: creative
tags: [architecture, diagrams, SVG, HTML, visualization, infrastructure, cloud]
related_skills: [excalidraw, claude-design]
---

# Architecture Diagram Skill

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 生成前 | 确认系统组件和连接关系明确 |
| **CHECKPOINT-2** | 生成前 | 确认主题适合dark tech风格 |
| **CHECKPOINT-3** | 保存前 | 确认输出路径有效 |
| **STOP** | 主题不适合 | 推荐改用excalidraw或其他技能 |

---

## Scope

### 适合的场景

- 软件系统架构（frontend/backend/database）
- 云基础设施（VPC, regions, subnets, managed services）
- 微服务/service-mesh拓扑
- 数据库+API映射，部署图

### 不适合的场景

- 物理/化学/数学/生物等科学主题 → 找专门技能
- 物理对象（车辆、硬件、解剖） → 找专门技能
- 平面图、叙事旅程 → 找专门技能
- 手绘白板草图 → 用 `excalidraw`
- 动画说明 → 用动画技能

---

## Workflow

### 1. 收集需求

询问用户：
- 系统组件有哪些？
- 组件间如何连接？
- 使用什么技术栈？

### 2. 生成HTML文件

遵循dark tech设计系统，生成 standalone HTML + inline SVG。

### 3. 保存

```python
write_file(
    path="./my-architecture.html",
    content=html_content
)
```

### 4. 预览

```bash
# macOS
open ./my-architecture.html
# Linux
xdg-open ./my-architecture.html
```

---

## 输出格式

```
./[project-name]-architecture.html
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **组件关系不明确** | 无法生成准确图表 | 先询问用户澄清 |
| **主题不适合dark风格** | 用户反馈不匹配 | 推荐改用excalidraw |
| **SVG渲染错误** | 浏览器显示异常 | 检查SVG语法 |
| **文件过大** | 浏览器加载慢 | 简化图表或分图 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不确认组件关系** | 图表不准确 | 先询问澄清 |
| **用于不适合的主题** | 风格不匹配 | 推荐改用其他技能 |
| **不验证输出** | 可能渲染错误 | 建议用户预览 |

---

## 验证清单

- [ ] 组件和连接关系明确
- [ ] 主题适合dark tech风格
- [ ] HTML文件可正常打开
- [ ] SVG渲染正确

---

## 参考资源

- `references/architecture-diagram-components.md` — 组件库
- `references/architecture-diagram-examples.md` — 示例

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单+scope明确 |
| 1.0.0 | - | 初始版本 |
