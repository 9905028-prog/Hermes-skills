---
name: popular-web-designs
description: "54 real design systems (Stripe, Linear, Vercel) as HTML/CSS. Use for brand-matched UI. Triggers: 'stripe style', 'linear design', 'vercel look', 'design system'."
version: 2.0.0
author: Hermes Agent + Teknium (optimized via darwin-skill互优化)
license: MIT
category: creative
tags: [design, css, html, ui, web-development, design-systems, templates]
related_skills: [claude-design, design-md]
---

# Popular Web Designs

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 选择设计前 | 确认用户想要哪个品牌风格 |
| **CHECKPOINT-2** | 生成前 | 加载对应模板 `templates/<site>.md` |
| **CHECKPOINT-3** | 输出前 | 验证CDN字体链接正确 |
| **STOP** | 用户不明确品牌 | 询问具体品牌或提供选项 |

---

## 54个设计系统

| 品牌 | 特点 | 适用场景 |
|------|------|---------|
| Stripe | 渐变、卡片、精致 | SaaS landing page |
| Linear | 深色、极简、流畅 | 开发者工具 |
| Vercel | 黑白、几何、现代 | 技术产品 |
| Notion | 简洁、内容优先 | 文档/知识库 |
| ... | ... | ... |

---

## 如何使用

### 1. 选择设计

```
skill_view(name="popular-web-designs", file_path="templates/stripe.md")
```

### 2. 提取设计令牌

从模板获取：
- CDN字体链接
- CSS font-family堆栈
- 颜色变量
- 组件样式

### 3. 生成HTML

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">
  <style>
    :root {
      --primary: #635bff;  /* Stripe purple */
    }
  </style>
</head>
<body>
  <!-- 使用设计令牌构建UI -->
</body>
</html>
```

### 4. 验证

使用 `browser_vision` 检查输出是否符合品牌风格。

---

## 与其他设计技能的关系

| 技能 | 用途 |
|------|------|
| `claude-design` | 设计流程和品味（scoping, variants, verification） |
| `popular-web-designs` | 品牌视觉词汇（颜色、字体、组件） |
| `design-md` | 正式design token spec文件 |

**组合使用：** `claude-design` 驱动流程，`popular-web-designs` 提供视觉词汇。

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未选择具体设计** | 输出无品牌特征 | 先加载对应模板 |
| **字体链接错误** | 字体未加载 | 验证Google Fonts链接 |
| **颜色值错误** | 风格不匹配 | 从模板复制准确颜色值 |
| **组件样式缺失** | UI不完整 | 从模板获取完整组件样式 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不加载模板直接生成** | 风格不准确 | 先 `skill_view` 加载模板 |
| **手动猜测品牌颜色** | 风格偏差 | 从模板复制准确值 |
| **忽略字体链接** | 字体回退 | 使用模板提供的CDN链接 |

---

## 验证清单

- [ ] 确认用户想要的品牌
- [ ] 加载对应模板
- [ ] 使用模板中的字体链接
- [ ] 使用模板中的颜色值
- [ ] 用 `browser_vision` 验证风格

---

## 参考资源

- `templates/` — 54个品牌设计模板
- `references/design-token-extraction.md` — 设计令牌提取指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
