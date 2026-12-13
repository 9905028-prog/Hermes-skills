---
name: codebase-inspection
description: "Inspect codebases w/ pygount: LOC, languages, ratios. 触发词：codebase, loc, lines of code, code analysis, repo size"
---

# Codebase Inspection with pygount

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

Analyze repositories for lines of code, language breakdown, file counts, and code-vs-comment ratios using `pygount`.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 分析前 | 确认 pygount 已安装 |
| **CHECKPOINT-2** | 分析前 | 确认仓库路径正确 |
| **CHECKPOINT-3** | 分析后 | 验证输出合理 |
| **STOP** | 分析超时 | 增加排除目录 |

---

## Prerequisites

```bash
pip install pygount
```

---

## 1. 基本摘要（最常用）

获取完整语言分解，包含文件数、代码行数、注释行数：

```bash
cd /path/to/repo
pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

**重要：** 始终使用 `--folders-to-skip` 排除依赖/构建目录，否则 pygount 会遍历它们并花费很长时间或挂起。

---

## 2. 常见文件夹排除

```bash
# Python 项目
--folders-to-skip=".git,venv,.venv,__pycache__,.cache,dist,build,.tox,.eggs,.mypy_cache"

# JavaScript/TypeScript 项目
--folders-to-skip=".git,node_modules,dist,build,.next,.cache,.turbo,coverage"

# 通用
--folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,vendor,third_party"
```

---

## 3. 其他格式

```bash
# 详细列表
pygount --format=detailed .

# 仅代码行
pygount --format=summary --no-duplicates .
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **工具未安装** | `command not found` | 安装 pygount |
| **分析超时** | 长时间无输出 | 增加排除目录 |
| **输出为空** | 无结果 | 检查仓库路径 |
| **编码错误** | 解析失败 | 添加 `--encoding` 参数 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不设置排除目录** | 分析极慢 | 始终用 `--folders-to-skip` |
| **分析大仓库不限制** | 内存溢出 | 分批分析或使用 `--no-duplicates` |
| **不验证输出** | 错误数据 | 检查输出合理性 |

---

## 验证清单

- [ ] pygount 已安装
- [ ] 仓库路径正确
- [ ] 排除目录已设置
- [ ] 输出合理

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |