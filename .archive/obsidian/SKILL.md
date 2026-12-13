---
name: obsidian
description: "Read, search, create, and edit notes in the Obsidian vault. Use for note management. Triggers: 'obsidian', 'obsidian note', 'vault', 'read note', 'create note'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: note-taking
tags: [obsidian, notes, knowledge-base, markdown, vault]
homepage: https://obsidian.md
related_skills: [search, memory]
---

# Obsidian Vault Management

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认Obsidian vault路径正确 |
| **CHECKPOINT-2** | 搜索前 | 确认搜索查询格式正确 |
| **CHECKPOINT-3** | 创建/编辑前 | 确认目标文件路径有效 |
| **STOP** | Vault路径错误 | 检查配置 |

---

## Prerequisites

### 1. 配置Vault路径

在 `~/.hermes/config.yaml` 中配置：

```yaml
obsidian:
  vault_path: "/path/to/your/vault"
```

或在环境变量中设置：

```bash
OBSIDIAN_VAULT_PATH=/path/to/your/vault
```

### 2. 验证Vault

```bash
ls "$OBSIDIAN_VAULT_PATH"
# 确认存在 .obsidian/ 目录
```

---

## 常用操作

### 读取笔记

```python
read_file(path="$OBSIDIAN_VAULT_PATH/note.md")
```

### 搜索笔记

```bash
# 使用ripgrep搜索
grep -r "search term" "$OBSIDIAN_VAULT_PATH" --include="*.md"

# 或使用Obsidian搜索语法
# 在Obsidian中打开搜索面板
```

### 创建笔记

```python
write_file(
    path="$OBSIDIAN_VAULT_PATH/new-note.md",
    content="# New Note\n\nContent here..."
)
```

### 编辑笔记

```python
# 读取现有内容
content = read_file(path="$OBSIDIAN_VAULT_PATH/note.md")

# 修改内容
modified_content = content.replace("old", "new")

# 写回
write_file(path="$OBSIDIAN_VAULT_PATH/note.md", content=modified_content)
```

### 搜索文件

```bash
search_files(pattern="*.md", path="$OBSIDIAN_VAULT_PATH")
```

---

## Obsidian特定功能

### 内部链接

```markdown
[[Another Note]]  # 链接到另一篇笔记
[[Note#Heading]]  # 链接到特定标题
```

### 标签

```markdown
#tag1 #tag2
```

### _frontmatter_

```yaml
---
tags: [tag1, tag2]
date: 2024-01-15
---
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **Vault路径错误** | 文件未找到 | 检查配置 |
| **笔记不存在** | 404错误 | 确认笔记名称正确 |
| **搜索无结果** | 空结果 | 检查搜索查询 |
| **权限错误** | 写入失败 | 检查文件权限 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证Vault路径** | 操作失败 | 先检查路径 |
| **直接修改.OBSIDIAN/目录** | 破坏vault | 只修改笔记文件 |
| **不处理内部链接** | 链接断裂 | 更新相关笔记 |

---

## 验证清单

- [ ] Vault路径配置正确
- [ ] .obsidian/目录存在
- [ ] 笔记文件可读写
- [ ] 内部链接有效

---

## 参考资源

- `references/obsidian-search-syntax.md` — Obsidian搜索语法
- `references/obsidian-link-format.md` — 链接格式指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
