---
name: pretext
description: "Build creative browser demos with @chenglou/pretext — DOM-free text layout. 触发词：pretext, text layout, ascii geometry, kinetic typography"
---

# Pretext

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 创作前 | 确认文本几何概念明确 |
| **CHECKPOINT-2** | 创作前 | 确认 pretext 库已安装 |
| **CHECKPOINT-3** | 输出前 | 确认 HTML 可独立运行 |
| **STOP** | 库未安装 | 安装 pretext |

---

## 核心概念

DOM-free text layout — 用文本作为几何元素，无需 DOM 渲染。

**适用场景**：
- ASCII art 变体
- 文本绕排
- 动能排版
- 文本驱动生成艺术

---

## 安装

```bash
npm install @chenglou/pretext
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **库未安装** | 模块未找到 | 安装 pretext |
| **概念不明** | 输出混乱 | 先明确文本几何概念 |
| **HTML 不可运行** | 外部依赖 | 用 CDN 或内联 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不安装库** | 模块未找到 | 先安装 pretext |
| **概念模糊** | 输出混乱 | 先明确几何概念 |
| **依赖外部资源** | 不可运行 | 用 CDN 或内联 |

---

## 验证清单

- [ ] pretext 已安装
- [ ] 文本几何概念明确
- [ ] HTML 可独立运行

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |