---
name: nano-pdf
description: "Edit PDF text/typos/titles via nano-pdf CLI (NL prompts). 触发词：nano-pdf, edit pdf, pdf edit, modify pdf"
---

# nano-pdf

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

Edit PDFs using natural-language instructions. Point it at a page and describe what to change.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 编辑前 | 确认 nano-pdf 已安装 |
| **CHECKPOINT-2** | 编辑前 | 确认 PDF 文件存在 |
| **CHECKPOINT-3** | 编辑后 | 验证输出 PDF 正确 |
| **STOP** | API Key 缺失 | 配置 nano-pdf API key |

---

## Prerequisites

```bash
uv pip install nano-pdf
# 或
pip install nano-pdf
```

---

## Usage

```bash
nano-pdf edit <file.pdf> <page_number> "<instruction>"
```

---

## 示例

```bash
# 修改第 1 页标题
nano-pdf edit deck.pdf 1 "Change the title to 'Q3 Results' and fix the typo in the subtitle"

# 更新特定页面的日期
nano-pdf edit report.pdf 3 "Update the date from January to February 2026"

# 修复内容
nano-pdf edit contract.pdf 2 "Change the client name from 'Acme Corp' to 'Acme Industries'"
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **工具未安装** | `command not found` | 安装 nano-pdf |
| **页面编号错误** | 编辑错误页面 | 确认页面编号（0-based 或 1-based） |
| **API Key 缺失** | 认证失败 | 配置 API key |
| **编辑失败** | 工具返回错误 | 简化指令，重试 |
| **输出损坏** | PDF 无法打开 | 验证输出，回滚重试 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证页面编号** | 编辑错误页面 | 先确认页面编号格式 |
| **复杂布局修改** | 效果差 | 用专业 PDF 工具 |
| **不验证输出** | 损坏文件 | 编辑后检查 PDF |
| **忽略 API 配置** | 无法工作 | 先配置 API key |

### 注意事项

- 页面编号可能是 0-based 或 1-based — 如果编辑错误页面，用 ±1 重试
- 始终验证输出 PDF（检查文件大小或打开查看）
- 工具使用 LLM — 需要 API key
- 适合文本修改；复杂布局修改可能需要其他方法

---

## 验证清单

- [ ] nano-pdf 已安装
- [ ] PDF 文件存在
- [ ] 页面编号正确
- [ ] API key 已配置
- [ ] 输出 PDF 可打开

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |