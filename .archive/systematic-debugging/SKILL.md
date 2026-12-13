---
name: systematic-debugging
description: "4-phase root cause debugging: understand bugs before fixing. Use for debugging. Triggers: 'debug', 'debugging', 'find bug', 'root cause', 'why is this broken'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [debugging, troubleshooting, root-cause, analysis, problem-solving]
related_skills: [node-inspect-debugger, python-debugpy, debugging-hermes-tui-commands]
---

# Systematic Debugging

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 调试前 | 确认能复现问题 |
| **CHECKPOINT-2** | 分析前 | 确认理解问题表现 |
| **CHECKPOINT-3** | 修复前 | 确认根因已定位 |
| **STOP** | 无法复现 | 先收集更多信息 |

---

## 核心原则

**Understand bugs before fixing.**

盲目修复会导致：
- 修复表面症状而非根因
- 引入新问题
- 问题反复出现

---

## 四阶段调试流程

### Phase 1: 理解（Understand）

**目标：** 完全理解问题表现

**活动：**
- 重现问题（最小复现步骤）
- 收集错误信息（日志、堆栈跟踪）
- 确定问题范围（哪些功能受影响）
- 记录预期行为 vs 实际行为

**输出：**
```markdown
## Problem Statement
- **Expected:** ...
- **Actual:** ...
- **Steps to reproduce:**
  1. ...
  2. ...
- **Error message:** ...
- **Scope:** ...
```

### Phase 2: 分析（Analyze）

**目标：** 定位根因

**活动：**
- 审查相关代码
- 添加调试日志
- 使用调试器（node-inspect, debugpy）
- 二分查找（git bisect）
- 假设验证

**输出：**
```markdown
## Root Cause Analysis
- **Hypothesis:** ...
- **Evidence:** ...
- **Root cause:** ...
```

### Phase 3: 修复（Fix）

**目标：** 实施修复

**活动：**
- 设计修复方案
- 实施修复
- 添加回归测试
- 审查修复（requesting-code-review）

**输出：**
```markdown
## Fix
- **Change:** ...
- **Tests added:** ...
- **Verification:** ...
```

### Phase 4: 验证（Verify）

**目标：** 确认修复有效且无副作用

**活动：**
- 运行所有测试
- 手动验证
- 检查相关功能
- 文档更新

**输出：**
```markdown
## Verification
- [ ] All tests pass
- [ ] Manual verification complete
- [ ] No regressions
- [ ] Documentation updated
```

---

## 调试工具

| 工具 | 用途 | 技能 |
|------|------|------|
| `node inspect` | Node.js调试 | `node-inspect-debugger` |
| `debugpy` | Python调试 | `python-debugpy` |
| `git bisect` | 二分查找 | terminal |
| `logging` | 日志调试 | 直接添加 |

---

## 常见调试模式

### 1. 日志调试

```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug(f"Variable value: {variable}")
```

### 2. 条件断点

```bash
node inspect script.js
debug> sb('script.js', 42)  # 设置断点
debug> c  # 继续
```

### 3. Git Bisect

```bash
git bisect start
git bisect bad HEAD
git bisect good v1.0.0
# 测试当前版本，标记good/bad
git bisect reset
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **无法复现** | 问题间歇性 | 收集更多信息，扩大复现范围 |
| **盲目修复** | 问题反复 | 回到Phase 1重新理解 |
| **忽略副作用** | 新问题出现 | 完整验证所有相关功能 |
| **过早结论** | 根因错误 | 验证假设，收集更多证据 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不重现就修复** | 可能修复错误 | 先确认能复现 |
| **盲目尝试修复** | 引入新问题 | 按四阶段流程 |
| **不验证副作用** | 新问题 | 完整测试相关功能 |
| **跳过文档** | 知识丢失 | 更新文档 |

---

## 验证清单

- [ ] 问题可复现
- [ ] 问题表现完全理解
- [ ] 根因已定位
- [ ] 修复实施
- [ ] 测试通过
- [ ] 无副作用
- [ ] 文档更新

---

## 参考资源

- `references/debugging-patterns.md` — 调试模式库
- `references/root-cause-analysis-guide.md` — 根因分析指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
