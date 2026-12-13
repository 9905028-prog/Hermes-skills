---
name: request-code-review
description: "Pre-commit review: security scan, quality gates, auto-fix. Use for code verification. Triggers: 'code review', 'pre-commit', 'verify code', 'security scan'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [code-review, security, verification, quality, pre-commit, auto-fix]
related_skills: [subagent-driven-development, writing-plans, test-driven-development, github-code-review]
---

# Pre-Commit Code Verification

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 审查前 | 确认有staged changes |
| **CHECKPOINT-2** | 审查前 | 运行安全扫描 |
| **CHECKPOINT-3** | 提交前 | 确认所有检查通过 |
| **STOP** | 安全扫描失败 | 修复问题后再提交 |

---

## 核心原则

**No agent should verify its own work. Fresh context finds what you miss.**

---

## 何时使用

- 实现功能/修复bug后，`git commit` 或 `git push` 前
- 用户说 "commit", "push", "ship", "done", "verify", "review before merge"
- 完成有2+文件编辑的任务后
- `subagent-driven-development` 每个任务后（两阶段审查）

### 跳过场景

- 仅文档更改
- 纯配置调整
- 用户说 "skip verification"

---

## 步骤1: 获取diff

```bash
git diff --cached
```

如果为空，尝试 `git diff` 或 `git diff HEAD~1 HEAD`。

如果 `git diff --cached` 为空但 `git diff` 有更改，提示用户 `git add <files>`。

如果diff超过15,000字符，按文件拆分：

```bash
git diff --name-only
git diff HEAD -- specific_file.py
```

---

## 步骤2: 静态安全扫描

仅扫描新增行。任何匹配都是安全问题。

```bash
# 硬编码秘密
git diff --cached | grep "^+" | grep -iE "(api_key|secret|password|token|passwd)\s*=\s*['\"][^'\"]{6,}['\"]"

# Shell注入
git diff --cached | grep "^+" | grep -E "os\.system\(|subprocess.*shell=True"

# SQL注入
git diff --cached | grep "^+" | grep -E "execute\s*\(\s*['\"][^'\"]*%s"
```

---

## 步骤3: 质量检查

- 代码风格一致性
- 错误处理适当
- 测试覆盖
- 文档更新

---

## 步骤4: Auto-fix（如适用）

```bash
# 自动修复格式
black .
isort .

# 自动修复lint
ruff check --fix .
```

---

## 步骤5: 最终确认

```bash
git diff --cached --stat
# 确认更改符合预期
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **无staged changes** | diff为空 | 提示用户 `git add` |
| **安全扫描失败** | 发现秘密/注入 | 修复后重新扫描 |
| **diff过大** | 超过15K字符 | 按文件拆分审查 |
| **auto-fix失败** | 工具报错 | 手动修复 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查staged changes** | 无内容可审查 | 先 `git diff --cached` |
| **跳过安全扫描** | 可能提交秘密 | 始终运行安全扫描 |
| **不验证auto-fix结果** | 可能引入问题 | 审查修复后的代码 |

---

## 验证清单

- [ ] 有staged changes
- [ ] 安全扫描通过
- [ ] 质量检查通过
- [ ] 确认更改符合预期

---

## 参考资源

- `references/security-scan-patterns.md` — 安全扫描模式
- `references/quality-gates.md` — 质量门禁

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 2.0.0 | - | 添加auto-fix |
| 1.0.0 | - | 初始版本 |
