---
name: powerpoint
description: "Create, read, edit .pptx decks, slides, notes, templates. 触发词：powerpoint, pptx, presentation, slides, deck"
---

# Powerpoint Skill

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 操作前 | 确认 .pptx 文件存在 |
| **CHECKPOINT-2** | 编辑前 | 备份原文件 |
| **CHECKPOINT-3** | 完成后 | 验证 PPTX 可打开 |
| **STOP** | 文件损坏 | 从备份恢复 |

---

## 何时使用

任何涉及 .pptx 文件的场景 — 创建、读取、编辑、提取内容、修改模板等。

---

## 快速参考

| 任务 | 方法 |
|------|------|
| 读取/分析内容 | `python -m markitdown presentation.pptx` |
| 从模板编辑 | 见 `editing.md` |
| 从零创建 | 见 `pptxgenjs.md` |

---

## 读取内容

```bash
# 文本提取
python -m markitdown presentation.pptx

# 视觉预览
python scripts/thumbnail.py presentation.pptx

# 原始 XML
python scripts/office/unpack.py presentation.pptx unpacked/
```

---

## 编辑流程

1. 用 `thumbnail.py` 分析模板
2. Unpack → 操作幻灯片 → 编辑内容 → 清理 → Pack

---

## 从零创建

当没有模板或参考演示文稿时使用。

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **文件损坏** | 无法打开 | 从备份恢复 |
| **格式丢失** | 布局错乱 | 用 markitdown 提取内容重新创建 |
| **模板不兼容** | 编辑失败 | 检查模板版本兼容性 |
| **图片丢失** | 图片空白 | 重新嵌入图片 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不备份直接编辑** | 数据丢失 | 先复制备份 |
| **用普通文本编辑器打开** | 文件损坏 | 用 python-pptx 或 markitdown |
| **忽略模板约束** | 格式混乱 | 遵循模板布局 |
| **不验证输出** | 损坏文件 | 编辑后检查可打开 |

### 设计规范

- 避免枯燥的幻灯片
- 纯项目符号 + 白底不会给人留下印象
- 每张幻灯片考虑视觉设计

---

## 验证清单

- [ ] 原文件已备份
- [ ] PPTX 文件可打开
- [ ] 内容正确编辑
- [ ] 格式保持完整

---

## 参考资源

- `editing.md` — 编辑详细指南
- `pptxgenjs.md` — 从零创建指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |