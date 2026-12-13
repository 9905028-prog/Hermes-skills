---
name: llm-wiki
description: "Karpathy's LLM Wiki: build/query interlinked markdown KB. Use for knowledge base management. Triggers: 'llm wiki', 'knowledge base', 'karpathy wiki', 'markdown kb', 'wiki'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: research
tags: [llm-wiki, knowledge-base, markdown, karpathy, documentation]
related_skills: [obsidian, search]
---

# LLM Wiki (Karpathy)

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认wiki仓库已克隆 |
| **CHECKPOINT-2** | 查询前 | 确认搜索查询明确 |
| **CHECKPOINT-3** | 更新前 | 确认内容格式正确 |
| **STOP** | 仓库未克隆 | 克隆wiki仓库 |

---

## Prerequisites

### 克隆仓库

```bash
git clone https://github.com/karpathy/llm-wiki.git ~/llm-wiki
```

### 验证

```bash
ls ~/llm-wiki
# 确认存在 index.md 和其他markdown文件
```

---

## 结构

```
llm-wiki/
├── index.md          # 主索引
├── concepts/         # 概念文档
├── papers/           # 论文笔记
├── tutorials/        # 教程
└── references/       # 参考资料
```

---

## 常用操作

### 搜索内容

```bash
# 使用ripgrep
grep -r "transformer" ~/llm-wiki --include="*.md"

# 或使用find + grep
find ~/llm-wiki -name "*.md" -exec grep -l "attention" {} \;
```

### 读取文档

```python
read_file(path="~/llm-wiki/concepts/transformer.md")
```

### 添加内容

```python
# 创建新文档
write_file(
    path="~/llm-wiki/concepts/my-concept.md",
    content="# My Concept\n\nContent..."
)

# 更新index.md添加链接
patch(
    path="~/llm-wiki/index.md",
    old_string="- [Existing Concept](concepts/existing.md)",
    new_string="- [Existing Concept](concepts/existing.md)\n- [My Concept](concepts/my-concept.md)"
)
```

### 创建内部链接

```markdown
# My Document

See also: [[Transformer Architecture]] and [[Attention Mechanism]].
```

---

## 查询模式

### 1. 概念查询

```bash
grep -r "## " ~/llm-wiki/concepts --include="*.md" | head -20
```

### 2. 论文查询

```bash
grep -r "arxiv" ~/llm-wiki/papers --include="*.md"
```

### 3. 交叉引用

```bash
grep -r "\[\[" ~/llm-wiki --include="*.md"
```

---

## 维护

### 更新索引

```bash
# 重新生成index.md
find ~/llm-wiki/concepts -name "*.md" | sort | while read f; do
  title=$(grep "^# " "$f" | sed 's/^# //')
  echo "- [$title](${f#~/llm-wiki/})"
done
```

### 检查断链

```bash
# 查找不存在的链接
grep -o "\[\[.*\]\]" ~/llm-wiki/**/*.md | sed 's/\[\[//;s/\]\//' | while read link; do
  if [ ! -f "~/llm-wiki/$link.md" ]; then
    echo "Broken link: $link"
  fi
done
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **仓库未克隆** | 文件未找到 | 克隆wiki仓库 |
| **链接断裂** | 引用不存在 | 修复或移除链接 |
| **格式不一致** | 解析困难 | 统一markdown格式 |
| **索引过期** | 内容未更新 | 重新生成索引 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查仓库状态** | 操作失败 | 先确认仓库已克隆 |
| **创建断裂链接** | 引用无效 | 验证链接目标存在 |
| **不更新索引** | 内容不可发现 | 定期更新index.md |
| **格式混乱** | 难维护 | 统一markdown格式 |

---

## 验证清单

- [ ] wiki仓库已克隆
- [ ] 搜索查询明确
- [ ] 内容格式正确
- [ ] 内部链接有效

---

## 参考资源

- `references/llm-wiki-structure.md` — 仓库结构
- `references/markdown-link-format.md` — 链接格式

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
