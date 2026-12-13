---
name: markdown-viewer
description: "Create rich diagrams, data visualizations, technical architecture views, and editorial content cards directly in Markdown using the Markdown Viewer Agent Skills pack. Use for Mermaid-like diagram requests, PlantUML architecture diagrams, Vega charts, JSON Canvas maps, infographics, UML, cloud/network/security/data/IoT diagrams, and polished Markdown documentation visuals."
version: 1.0.0
author: Ekko
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    source: markdown-viewer/skills
    tags: [markdown-viewer, diagrams, visualization, plantuml, vega, infographic, documentation]
prerequisites:
  commands: [node, npx]
---

# Markdown Viewer

Use this skill when the user wants a diagram, visualization, architecture view, data chart, technical documentation graphic, infographic, mind map, or editorial-quality content card directly inside Markdown.

Markdown Viewer Agent Skills is an opinionated skill pack for AI coding agents. It covers diagram generation, data visualization, and technical documentation using multiple Markdown-rendered engines, including PlantUML, Vega/Vega-Lite, JSON Canvas, infographic blocks, and direct HTML/CSS embeds.

## Setup

If the upstream skill pack is not installed, install it first:

```bash
npx skills add markdown-viewer/skills
```

After installation, prefer reading the specific upstream skill for the requested output type before writing complex diagrams. The pack includes detailed syntax rules, examples, and common pitfalls for each renderer.

## Skill Selection

Choose the smallest renderer that fits the user's goal:

| User goal | Use |
| --- | --- |
| Bar, line, scatter, heatmap, area, radar, word cloud, or data-driven chart | `vega` / `vega-lite` |
| KPI card, roadmap, timeline, SWOT, funnel, org chart, or structured visual summary | `infographic` |
| Free-position mind map, concept map, knowledge graph, or planning board | `canvas` |
| System layers, microservices, app/data/infrastructure layers | `architecture` |
| Editorial knowledge card, event card, data highlight, or polished content tile | `infocard` |
| UML class, sequence, activity, state, component, deployment, package, or use-case diagram | `uml` |
| AWS, Azure, GCP, Alibaba Cloud, Kubernetes, serverless, or multi-cloud diagram | `cloud` |
| LAN/WAN, data center, enterprise network, or device topology | `network` |
| Threat model, zero-trust, IAM, firewall, encryption, or compliance view | `security` |
| Enterprise architecture with business/application/technology layers | `archimate` |
| BPMN workflow, swim lanes, integration pattern, or value stream map | `bpmn` |
| ETL/ELT, warehouse, lakehouse, ML pipeline, or analytics workflow | `data-analytics` |
| Sensors, edge computing, smart factory/home, fleet, or digital twin view | `iot` |
| Hierarchical brainstorm tree or study outline | `mindmap` |

## Output Rules

- Write the result in Markdown unless the user asks for a separate file.
- Use the correct code fence for the chosen renderer:
  - `vega-lite` or `vega` for data charts.
  - `infographic` for infographic YAML blocks.
  - `canvas` for JSON Canvas maps.
  - `plantuml` or `puml` for UML, cloud, network, security, ArchiMate, BPMN, data analytics, IoT, and PlantUML mind maps.
- For `architecture` and `infocard`, embed the HTML/CSS directly in Markdown when that renderer expects raw HTML instead of a code fence.
- Keep diagrams focused. Prefer a clear, accurate first version over decorative complexity.
- Label nodes and edges with domain language the user already used.
- For technical diagrams, include enough structure to be useful in docs: boundaries, data flow, dependencies, trust zones, layers, or ownership where relevant.
- For data visualizations, include explicit sample data or use the data the user supplied. Do not invent real metrics without marking them as placeholders.
- For security or compliance diagrams, avoid implying guarantees. Show controls, boundaries, and risks factually.

## Workflow

1. Identify the user's artifact type: chart, diagram, architecture, process, mind map, infographic, or card.
2. Select the renderer from the guide above.
3. If the pack is installed locally, read the corresponding upstream `SKILL.md` for exact syntax and pitfalls.
4. Draft the Markdown artifact with the correct code fence or raw HTML/CSS style.
5. Check syntax before delivery: matching fences, valid JSON/YAML where required, PlantUML starts and ends correctly, and labels are readable.
6. If the user needs a file, save it as `.md` and include only the final artifact plus concise notes.

## Delivery

When finished, tell the user:

- which renderer or sub-skill you used;
- where the Markdown file is, if one was created;
- any placeholder data or assumptions;
- any viewer requirement, such as needing a Markdown Viewer extension or compatible renderer.

Do not use static screenshots when the user asked for Markdown-native visuals. The value of this skill is that the output stays editable, reviewable, and renderable from Markdown.

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 识别用户所需图表类型完成 | 无法判断类型 → 询问用户 |
| Phase 2 | 选择正确渲染器完成 | 无合适渲染器 → 使用 infographic 兜底 |
| Phase 3 | 生成 Markdown 输出完成 | 语法错误 → 修复后重试 |
| Phase 4 | 验证输出可渲染 | 渲染失败 → 报告问题 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **npx 未安装** | `command not found: npx` | 安装 Node.js 后重试 |
| **渲染器语法错误** | PlantUML/Vega 解析失败 | 检查代码围栏格式，修复 JSON/YAML 语法 |
| **Markdown Viewer 未安装** | 渲染失败 | 使用 `npx skills add markdown-viewer/skills` 安装 |
| **输出不可编辑** | 用户要求静态截图 | 改用 Markdown 原生图表 |

## 🚫 反例与黑名单

| 禁止操作 | 问题 | 正确做法 |
|----------|------|---------|
| **使用静态截图** | 不可编辑、不可渲染 | 使用 Markdown 原生图表 |
| **不验证语法** | 渲染失败 | 检查 JSON/YAML/PlantUML 语法 |
| **忽略用户领域术语** | 图表不贴合需求 | 使用用户已有的领域语言标注 |

## 验证清单

- [ ] 选择了正确的渲染器
- [ ] 代码围栏格式正确
- [ ] JSON/YAML 语法有效
- [ ] PlantUML 正确开始和结束
- [ ] 标签可读、使用用户领域语言
- [ ] 输出可编辑、可渲染

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.1 | 2026-06-26 | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单 |
| 1.0.0 | 2026-06-03 | 初始版本 |
