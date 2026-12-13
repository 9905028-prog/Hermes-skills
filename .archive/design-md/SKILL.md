---
name: design-md
description: "Author/validate/export Google's DESIGN.md token spec files. Use for design system specs. Triggers: 'design.md', 'design tokens', 'design system spec', 'google design'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: creative
tags: [design, design-system, tokens, ui, accessibility, wcag, tailwind, dtcg, google]
related_skills: [popular-web-designs, claude-design, excalidraw, architecture-diagram]
---

# DESIGN.md Skill

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 创建前 | 确认设计令牌值准确 |
| **CHECKPOINT-2** | 验证前 | 运行 `npx @google/design.md lint` |
| **CHECKPOINT-3** | 导出前 | 确认导出格式（Tailwind/DTCG）|
| **STOP** | WCAG对比失败 | 调整颜色值直到通过 |

---

## 什么是DESIGN.md

Google的开放规范（Apache-2.0），用于描述视觉身份：

```md
---
version: alpha
name: Heritage
description: Architectural minimalism meets journalistic gravitas.
colors:
  primary: "#1A1C1E"
  secondary: "#6C7278"
typography:
  h1:
    fontFamily: Public Sans
    fontSize: 3rem
    fontWeight: 700
---

# Rationale

## Colors
Primary color reflects...
```

### 文件结构

| 部分 | 说明 |
|------|------|
| **YAML Front Matter** | 机器可读的设计令牌（规范性值） |
| **Markdown Body** | 人类可读的理由，分标准章节 |

---

## CLI工具

```bash
# 安装
npx @google/design.md

# 验证结构 + WCAG对比
npx @google/design.md lint DESIGN.md

# 差异比较
npx @google/design.md diff v1.md v2.md

# 导出Tailwind
npx @google/design.md export --format tailwind DESIGN.md

# 导出W3C DTCG JSON
npx @google/design.md export --format dtcg DESIGN.md
```

---

## 何时使用

| 场景 | 使用此技能 |
|------|-----------|
| 用户要求DESIGN.md文件 | ✅ |
| 需要跨项目一致UI/品牌 | ✅ |
| 用户粘贴现有DESIGN.md要求验证 | ✅ |
| 需要对比度/WCAG验证 | ✅ |
| 纯视觉灵感/布局示例 | ❌ 用 `popular-web-designs` |
| 从头设计HTML artifact | ❌ 用 `claude-design` |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **令牌值错误** | 导出后UI异常 | 验证令牌值准确性 |
| **WCAG对比失败** | lint报错 | 调整颜色值直到通过 |
| **结构不符合规范** | lint报错 | 按规范章节重组 |
| **导出格式错误** | 生成无效代码 | 检查导出参数 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证WCAG对比** | 可访问性问题 | 运行 `lint` 检查 |
| **令牌值随意设定** | 风格不一致 | 基于品牌规范设定 |
| **不运行lint就导出** | 可能导出错误 | 先验证 |

---

## 验证清单

- [ ] DESIGN.md结构符合规范
- [ ] WCAG对比通过
- [ ] 令牌值准确
- [ ] 导出格式正确

---

## 参考资源

- `references/design-md-schema.md` — DESIGN.md Schema
- `references/wcag-contrast-ratios.md` — WCAG对比度要求

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
