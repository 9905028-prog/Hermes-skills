---
name: claude-design
description: "Design one-off HTML artifacts (landing, deck, prototype). Use for design work. Triggers: 'design', 'landing page', 'prototype', 'html design', 'ui design'."
version: 2.0.0
author: BadTechBandit (optimized via darwin-skill互优化)
license: MIT
category: creative
tags: [design, html, prototype, ux, ui, creative, artifact, deck, motion, design-system]
related_skills: [design-md, popular-web-designs, excalidraw, architecture-diagram]
---

# Claude Design for CLI/API Agents

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 设计前 | 确认用户想要什么类型的设计 |
| **CHECKPOINT-2** | 设计前 | 检查其他设计技能（popular-web-designs, design-md）|
| **CHECKPOINT-3** | 输出前 | 验证HTML可正常渲染 |
| **STOP** | 用户想要token spec | 改用 `design-md` |

---

## 何时使用

使用Claude Design的design behavior和taste，但运行在CLI/API环境而非hosted Claude Design web UI。

---

## 与其他设计技能的关系

| 技能 | 用途 | 使用场景 |
|------|------|---------|
| **claude-design** (本技能) | Design *process and taste* — scoping brief, variants, verification | 从零设计artifact（landing, prototype, deck），无特定品牌 |
| **popular-web-designs** | 54个现成设计系统 — Stripe, Linear, Vercel, Notion等 | "make it look like Stripe"，匹配已知品牌风格 |
| **design-md** | Google DESIGN.md spec格式 — author/validate/export design-token files | 输出是token spec文件而非渲染artifact |

### 组合使用

- **Process + taste, one-off artifact** → claude-design
- **Match a known brand's look** → popular-web-designs（让claude-design驱动流程）
- **Author the tokens spec itself** → design-md

---

## Runtime Mode

运行在 **CLI/API mode**，而非hosted Claude Design web UI。

### 忽略/映射的hosted-tool概念

| Hosted概念 | 处理 |
|-----------|------|
| `done()` | 忽略 |
| `fork_verifier_agent()` | 忽略 |
| `questions_v2()` | 忽略 |
| `copy_starter_component()` | 忽略 |
| `show_to_user()` | 用write_file保存 |
| `show_html()` | 用write_file保存 |
| `snip()` | 忽略 |
| `eval_js_user_view()` | 忽略 |
| hosted asset review panes | 忽略 |
| `/projects/<id>/...` | 忽略 |
| `window.claude.complete()` | 忽略 |

---

## 设计流程

### 1. Scoping

询问用户：
- 设计什么类型？（landing page, deck, prototype, component）
- 有无品牌参考？
- 有无特定要求？

### 2. Context Gathering

- 阅读相关文档/代码
- 了解目标用户/场景

### 3. Design Variants

生成2-3个设计方案供选择。

### 4. Implementation

用HTML/CSS实现选定方案。

### 5. Verification

- 用 `browser_vision` 检查渲染效果
- 检查响应式布局
- 检查可访问性

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未明确设计类型** | 输出不匹配需求 | 先询问澄清 |
| **忽略其他设计技能** | 重复造轮子 | 先检查popular-web-designs/design-md |
| **不验证渲染** | 输出可能有问题 | 用browser_vision验证 |
| **使用hosted-tool概念** | 命令不存在 | 忽略/映射到可用工具 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不询问设计类型** | 输出不匹配 | 先询问澄清 |
| **忽略popular-web-designs** | 重复造轮子 | 先检查是否有现成设计系统 |
| **使用hosted-only工具** | 命令不存在 | 忽略或映射 |
| **不验证渲染** | 可能有问题 | 用browser_vision验证 |

---

## 验证清单

- [ ] 明确设计类型和需求
- [ ] 检查其他设计技能
- [ ] 生成多个方案
- [ ] 用browser_vision验证渲染

---

## 参考资源

- `references/design-process.md` — 设计流程指南
- `references/design-verification.md` — 设计验证方法

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
